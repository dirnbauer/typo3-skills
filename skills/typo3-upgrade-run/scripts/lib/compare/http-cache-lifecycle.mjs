/** Opt-in, native pages-cache lifecycle. No site configuration or arbitrary shell adapter. */
import { readFile, access } from 'node:fs/promises';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import path from 'node:path';
import { resolveProjectLayout } from '../run/project-layout.mjs';
import { sha256 } from '../run/paths.mjs';
import { safeFetch } from '../net/safe-fetch.mjs';
const exec = promisify(execFile);
const SCHEMA = 'typo3-page-cache@1';
export function responseTiming(headers) {
  const h = headers instanceof Headers ? headers : new Headers(headers ?? {});
  return Object.fromEntries(['date', 'expires', 'age'].map((key) => [key, h.get(key)]));
}
const snapshot = (res) => ({ ...responseTiming(res.headers), cacheControl: res.headers.get('cache-control'), status: res.status, url: res.url });
export async function loadCacheLifecycle(paths, { run = exec, fetch = safeFetch, delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms)) } = {}) {
  let raw;
  try { raw = await readFile(path.join(paths.configDir, 'http-cache-lifecycle.json'), 'utf8'); }
  catch (err) { if (err.code === 'ENOENT') return null; throw err; }
  const config = JSON.parse(raw);
  if (config.schema !== SCHEMA || typeof config.adr !== 'string' || !config.adr.trim()
      || Object.keys(config).some((key) => !['schema', 'adr'].includes(key))) throw new Error('Invalid HTTP cache lifecycle config');
  await access(path.join(paths.project, '.ddev/config.yaml'));
  const layout = resolveProjectLayout(paths.project);
  if (!layout.typo3CliExists) throw new Error('Native TYPO3 CLI missing for cache lifecycle');
  const args = ['exec', '--', layout.ddevTypo3, 'cache:flush', '--group', 'pages'];
  return { hash: sha256(raw), async capture(guard, url) {
    // This adapter is only for an isolated local DDEV instance, never a live origin.
    if (!new URL(url).hostname.endsWith('.ddev.site')) throw new Error('Cache lifecycle requires a local .ddev.site origin');
    await guard.assertUrl(url, { purpose: 'cache-lifecycle' });
    const reset = await run('ddev', args, { cwd: paths.project, timeout: 30000 });
    const fresh = await fetch(guard, url, { purpose: 'capture-http-fresh', accept: 'any' });
    await delay(1100); // Distinguish a fixed TTL from a cached countdown using actual server Date.
    const warm = await fetch(guard, url, { purpose: 'capture-http', accept: 'any' });
    const evidence = { schema: SCHEMA, adapterHash: sha256(raw), reset: { command: ['ddev', ...args], exitCode: 0,
      outputHash: sha256(String(reset.stdout ?? '')) }, fresh: snapshot(fresh), warm: snapshot(warm) };
    return { res: warm, evidence };
  } };
}
/** Validate every sample independently, including samples compared to themselves. */
export function cachePolicy(record) {
  const e = record.cacheLifecycle;
  if (!e) return null;
  const fail = () => { throw new Error('Missing or inconsistent native HTTP cache lifecycle evidence'); };
  if (e.schema !== SCHEMA || !/^[a-f0-9]{64}$/.test(e.adapterHash ?? '') || e.reset?.exitCode !== 0
      || !/^[a-f0-9]{64}$/.test(e.reset?.outputHash ?? '') || e.reset?.command?.length !== 7
      || !/^(?:[A-Za-z0-9_-][A-Za-z0-9_.-]*\/)*(?:vendor\/bin\/)?typo3$/.test(e.reset.command[3])
      || e.reset?.command?.[0] !== 'ddev' || e.reset?.command?.[1] !== 'exec' || e.reset?.command?.[2] !== '--'
      || JSON.stringify(e.reset.command.slice(-3)) !== JSON.stringify(['cache:flush', '--group', 'pages'])) fail();
  const { fresh: f, warm: w } = e;
  if (!f || !w || !record.responseTiming || f.status !== w.status || f.url !== w.url
      || !Number.isInteger(f.status) || f.status < 100 || f.status > 599 || typeof f.url !== 'string'
      || record.status !== w.status || record.url !== w.url || !record.headers || typeof record.headers !== 'object'
      || JSON.stringify(record.responseTiming) !== JSON.stringify({ date: w.date, expires: w.expires, age: w.age })
      || (record.headers?.['cache-control'] ?? null) !== w.cacheControl) fail();
  const seconds = (value) => {
    const ms = Date.parse(value);
    if (!Number.isFinite(ms) || new Date(ms).toUTCString() !== value) fail();
    return ms / 1000;
  };
  const elapsed = seconds(w.date) - seconds(f.date);
  if (elapsed <= 0 || ![f.age, w.age].every((age) => age === null || age === '0')) fail();
  const ttl = (cc) => {
    const matches = [...String(cc ?? '').matchAll(/(?:^|,)\s*max-age\s*=\s*(\d+)\s*(?=,|$)/gi)];
    const named = [...String(cc ?? '').matchAll(/(?:^|,)\s*max-age\b/gi)].length;
    if (named !== matches.length || named > 1) fail();
    return matches.length ? Number(matches[0][1]) : null;
  };
  if (![f, w].every((sample) => sample.cacheControl === null || typeof sample.cacheControl === 'string')
      || ![f, w].every((sample) => sample.expires === null || typeof sample.expires === 'string')) fail();
  const initial = ttl(f.cacheControl), remaining = ttl(w.cacheControl);
  if ((initial === null) !== (remaining === null)) fail();
  if (initial === null) return { adapterHash: e.adapterHash, mode: 'literal', fresh: f.cacheControl, warm: w.cacheControl, freshExpires: f.expires, warmExpires: w.expires };
  if (!Number.isSafeInteger(initial) || !Number.isSafeInteger(remaining)
      || seconds(f.expires) - seconds(f.date) !== initial || seconds(w.expires) - seconds(w.date) !== remaining) fail();
  let mode;
  if (w.expires === f.expires && remaining === initial - elapsed) mode = 'countdown';
  else if (remaining === initial && seconds(w.expires) - seconds(f.expires) === elapsed) mode = 'constant';
  else fail();
  const policy = (cc) => cc.replace(/(^|,\s*)(max-age\s*=\s*)\d+/i, '$1$2<TTL>');
  if (policy(f.cacheControl) !== policy(w.cacheControl)) fail();
  return { adapterHash: e.adapterHash, mode, initialTtl: initial, fresh: f.cacheControl, warm: policy(w.cacheControl) };
}
