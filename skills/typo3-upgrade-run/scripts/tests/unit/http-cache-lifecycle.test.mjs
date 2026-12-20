import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { compareRecords, extractRecord } from '../../lib/compare/http-meta.mjs';
import { cachePolicy, loadCacheLifecycle } from '../../lib/compare/http-cache-lifecycle.mjs';
import { selftestHttpProblems } from '../../lib/actions/compare.mjs';
const date = (seconds) => new Date(1794000000000 + seconds * 1000).toUTCString();
function record(start = 0, ttl = 86400, mode = 'countdown') {
  const fresh = { date: date(start), expires: date(start + ttl), age: null, cacheControl: `public, max-age=${ttl}`, status: 200, url: 'https://a.ddev.site/' };
  const warm = { ...fresh, date: date(start + 2), cacheControl: `public, max-age=${mode === 'countdown' ? ttl - 2 : ttl}`, expires: date(start + ttl + (mode === 'constant' ? 2 : 0)) };
  return { status: warm.status, url: warm.url, requestedUrl: warm.url, headers: { 'cache-control': warm.cacheControl }, responseTiming: { date: warm.date, expires: warm.expires, age: null }, cacheLifecycle: { schema: 'typo3-page-cache@1', adapterHash: 'a'.repeat(64), reset: { command: ['ddev','exec','--','vendor/bin/typo3','cache:flush','--group','pages'], exitCode: 0, outputHash: 'b'.repeat(64) }, fresh, warm } };
}
test('independently reset countdowns compare by exact fresh TTL, not absolute expiry', () => {
  assert.equal(compareRecords(record(), record(200)).identical, true);
  assert.equal(compareRecords(record(), record(200, 3600)).identical, false);
  assert.notDeepEqual(cachePolicy(record()), cachePolicy(record(0, 86400, 'constant')));
});
test('constant TTL stays exact and distinct from cached countdown', () => {
  assert.equal(compareRecords(record(0, 60, 'constant'), record(200, 60, 'constant')).identical, true);
  assert.equal(compareRecords(record(), record(0, 86400, 'constant')).identical, false);
});
test('missing, malformed, inconsistent or unreset evidence fails closed', () => {
  for (const mutate of [
    (r) => delete r.cacheLifecycle.fresh.date,
    (r) => r.cacheLifecycle.warm.expires = date(100),
    (r) => r.cacheLifecycle.warm.date = r.cacheLifecycle.fresh.date,
    (r) => r.cacheLifecycle.fresh.age = '1',
    (r) => r.cacheLifecycle.reset.exitCode = 1,
    (r) => r.headers['cache-control'] = 'max-age=100',
    (r) => r.cacheLifecycle.fresh.cacheControl += ', max-age=1',
    (r) => delete r.responseTiming,
    (r) => delete r.cacheLifecycle.reset.outputHash,
    (r) => r.cacheLifecycle.reset.command.splice(3, 0, 'extra'),
    (r) => delete r.status,
    (r) => r.cacheLifecycle.reset.command[3] = 'untrusted-command',
    (r) => r.cacheLifecycle.fresh.cacheControl += ', max-age=broken',
    (r) => r.cacheLifecycle.fresh.cacheControl = 'max-age=-1',
  ]) {
    const r = record(); mutate(r);
    assert.equal(compareRecords(r, r).identical, false);
  }
  assert.equal(compareRecords(record(), { headers: record().headers }).identical, false);
});
test('all other cache directives and HTTP fields remain significant', () => {
  const r = record(200); r.headers.vary = 'Cookie';
  assert.equal(compareRecords(record(), r).identical, false);
  const a = record(200); a.cacheLifecycle.fresh.cacheControl = a.cacheLifecycle.fresh.cacheControl.replace('public', 'private');
  assert.equal(compareRecords(record(), a).identical, false);
  assert.equal(compareRecords({ headers: { 'cache-control': 'max-age=100' } }, { headers: { 'cache-control': 'max-age=99' } }).identical, false);
});
test('raw Date/Expires/Age are retained without backfilling', () => {
  const r = extractRecord({ url: 'https://a.ddev.site/', status: 200, body: '', headers: new Headers({ date: date(0), expires: date(50), age: '2' }) });
  assert.deepEqual(r.responseTiming, { date: date(0), expires: date(50), age: '2' });
});
test('selftest catches old countdowns, missing records and empty HTTP sets', async () => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'http-selftest-'));
  try {
    const a = path.join(root, 'a'), b = path.join(root, 'b'); await mkdir(a); await mkdir(b);
    assert.equal((await selftestHttpProblems(a,b)).length, 1);
    await writeFile(path.join(a,'x.json'), JSON.stringify({...extractRecord({url:'https://a.ddev.site/',status:200,headers:{},body:''}),headers:{'cache-control':'max-age=100'}}));
    await writeFile(path.join(b,'x.json'), JSON.stringify({...extractRecord({url:'https://a.ddev.site/',status:200,headers:{},body:''}),headers:{'cache-control':'max-age=99'}}));
    assert.equal((await selftestHttpProblems(a,b))[0].reason, 'http-differs');
    await writeFile(path.join(a,'x.json'),JSON.stringify(record())); await writeFile(path.join(b,'x.json'),JSON.stringify(record()));
    assert.equal((await selftestHttpProblems(a,b,{expectedUrls:['https://other.ddev.site/']}))[0].reason,'http-evidence-invalid');
    assert.equal((await selftestHttpProblems(a,b,{adapterHash:'required'}))[0].reason,'http-evidence-invalid');
    await writeFile(path.join(a,'x.json'),'{}'); await writeFile(path.join(b,'x.json'),'{}');
    assert.equal((await selftestHttpProblems(a,b))[0].reason, 'http-evidence-invalid');
    await rm(path.join(b,'x.json'));
    assert.equal((await selftestHttpProblems(a,b)).some((p) => p.reason === 'http-set-differs'), true);
  } finally { await rm(root,{recursive:true,force:true}); }
});
test('native adapter resets before each pair and never fetches after failed reset', async () => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'http-cache-native-'));
  try {
    const configDir = path.join(root,'config'); await mkdir(configDir); await mkdir(path.join(root,'.ddev')); await mkdir(path.join(root,'vendor/bin'),{recursive:true});
    await writeFile(path.join(root,'.ddev/config.yaml'),'name: fixture\n'); await writeFile(path.join(root,'vendor/bin/typo3'),'');
    await writeFile(path.join(configDir,'http-cache-lifecycle.json'),JSON.stringify({schema:'typo3-page-cache@1',adr:'ADR-fixture'}));
    const calls = []; const guard = { assertUrl: async () => calls.push('guard') };
    const fetch = async () => { calls.push('fetch'); return {headers:new Headers(),status:200,url:'https://a.ddev.site/'}; };
    const run = async (cmd,args,opts) => { assert.equal(cmd,'ddev'); assert.deepEqual(args,['exec','--','vendor/bin/typo3','cache:flush','--group','pages']); assert.equal(opts.cwd,root); calls.push('reset'); return {stdout:'done'}; };
    const adapter = await loadCacheLifecycle({project:root,configDir},{run,fetch,delay:async () => calls.push('delay')});
    await adapter.capture(guard,'https://a.ddev.site/');
    assert.deepEqual(calls,['guard','reset','fetch','delay','fetch']);
    const failed = await loadCacheLifecycle({project:root,configDir},{run:async () => { throw new Error('native flush failed'); },fetch});
    calls.length=0; await assert.rejects(failed.capture(guard,'https://a.ddev.site/'),/native flush failed/);
    assert.deepEqual(calls,['guard']);
    await assert.rejects(adapter.capture(guard,'https://live.example/'),/local/);
  } finally { await rm(root,{recursive:true,force:true}); }
});

test('uncached denial responses stay literal and still require native reset proof', () => {
  const r = record(); r.status = 403;
  for (const s of [r.cacheLifecycle.fresh,r.cacheLifecycle.warm]) Object.assign(s,{status:403,cacheControl:null,expires:null});
  r.headers = {}; r.responseTiming.expires = null;
  assert.equal(compareRecords(r,r).identical,true);
  delete r.cacheLifecycle.reset.outputHash; assert.equal(compareRecords(r,r).identical,false);
});
