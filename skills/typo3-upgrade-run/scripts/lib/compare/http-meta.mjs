/**
 * Stage 1: HTTP and metadata comparison, 100% of URLs, no exception.
 *
 * The cheapest stage and the one that catches most routing and SEO regressions. If it
 * cannot cover every URL the run is INVALID, not "sampled" — a partial stage 1 undermines
 * every claim the later stages make.
 *
 * Header handling is deliberate: values that legitimately vary per response are ignored,
 * but Set-Cookie NAMES are compared, because a new cookie appearing after an update is a
 * finding (privacy, caching, and consent all change) even though its value is noise.
 */

import { cachePolicy, responseTiming } from './http-cache-lifecycle.mjs';
import { sha256 } from '../run/paths.mjs';
import { RULES as DOM_RULES } from './dom-normalize.mjs';

export const COMPARED_FIELDS = Object.freeze([
  'status', 'requestedUrl', 'finalUrl', 'redirectChain', 'contentType', 'documentKind', 'bodyHash', 'contentLanguage',
  'canonical', 'hreflang', 'title', 'metaDescription', 'robots',
  'openGraph', 'twitter', 'jsonLd', 'htmlLang', 'headers', 'cookieNames',
]);

export const HEADER_ALLOWLIST = Object.freeze([
  'content-type', 'content-language', 'cache-control', 'x-robots-tag', 'link', 'vary',
  'content-security-policy', 'x-frame-options', 'x-content-type-options',
  'referrer-policy', 'permissions-policy', 'strict-transport-security',
]);

export const VOLATILE_HEADERS = Object.freeze([
  'date', 'etag', 'last-modified', 'age', 'x-request-id', 'server-timing', 'set-cookie',
]);

/**
 * Metadata fields that name an image file.
 *
 * TYPO3 names a processed file after a hash of its processing configuration (`csm_<name>_<hash>.png`,
 * GIFBUILDER `…_<hash>.png`), so a core patch that only changes how that configuration serialises
 * renames every og:image while the file stays byte-identical. The DOM stage folds that hash with its
 * asset-hash rule; this stage folds it the same way, but accepts the rename only when the capture
 * recorded identical image content on both sides. An og:image is never drawn on the page, so no
 * screenshot would notice a changed image: the content digest is the only proof there is.
 */
export const META_IMAGE_FIELDS = Object.freeze([
  ['openGraph', 'image'], ['openGraph', 'image:url'], ['openGraph', 'image:secure_url'],
  ['twitter', 'image'], ['twitter', 'image:src'],
]);

const ASSET_HASH = DOM_RULES.find((rule) => rule.id === 'asset-hash');

/** The DOM stage's asset-hash fold, applied to one metadata image URL. */
export function foldImageHash(value) {
  return typeof value === 'string' ? value.replace(ASSET_HASH.re, ASSET_HASH.to) : value;
}

/** The image URLs a record's metadata names, keyed `group.key` as `metaImages` stores them. */
export function metaImageUrls(record) {
  const out = [];
  for (const [group, key] of META_IMAGE_FIELDS) {
    const value = record?.[group]?.[key];
    if (typeof value === 'string' && value.trim()) out.push({ field: `${group}.${key}`, url: value });
  }
  return out;
}

/**
 * Whether two recorded image digests prove the same image.
 *
 * Bytes first. A PNG that differs only in its text and time chunks (ImageMagick 7 stamps
 * `date:timestamp` into every file it writes) carries a pixel digest, which covers the dimensions,
 * the decoded RGBA data and the colour chunks; equal pixel digests prove the same picture.
 */
export function imageProof(before, after, { beforeUrl, afterUrl } = {}) {
  const digest = { before: before?.sha256 ?? null, after: after?.sha256 ?? null };
  if (!before || !after) return { proven: false, reason: 'no image digest recorded', digest };
  if ((beforeUrl !== undefined && before.url !== beforeUrl) || (afterUrl !== undefined && after.url !== afterUrl)) {
    return { proven: false, reason: 'the image digest names a different URL', digest };
  }
  if (before.status !== 200 || after.status !== 200 || !before.sha256 || !after.sha256) {
    return {
      proven: false,
      reason: `image not fetched (${before.error ?? before.status ?? 'no status'} / ${after.error ?? after.status ?? 'no status'})`,
      digest,
    };
  }
  if (before.sha256 === after.sha256) return { proven: true, kind: 'bytes-identical', sha256: before.sha256 };
  if (before.pixelSha256 && before.pixelSha256 === after.pixelSha256) {
    return { proven: true, kind: 'pixels-identical', sha256: digest, pixelSha256: before.pixelSha256 };
  }
  return { proven: false, reason: 'the image content differs', digest };
}

/** Extract the comparable record from a fetched response + body. Pure, so it is testable. */
export function extractRecord({ requestedUrl = null, url, status, headers, body, redirects = [] }) {
  const h = normaliseHeaders(headers);
  const contentType = (h['content-type'] ?? '').split(';')[0].trim() || null;
  const documentKind = isHtml(contentType) ? 'html'
    : isXml(contentType, body) ? 'xml'
      : 'other';
  const html = documentKind === 'html' ? body : '';
  return {
    url,
    responseTiming: responseTiming(headers),
    requestedUrl: requestedUrl ?? url,
    status,
    finalUrl: url,
    redirectChain: redirects,
    contentType,
    documentKind,
    bodyHash: documentKind === 'html' ? null : `sha256:${sha256(String(body ?? ''))}`,
    contentLanguage: h['content-language'] ?? null,
    canonical: matchAttr(html, /<link[^>]+rel=["']canonical["'][^>]*>/i, /href=["']([^"']+)["']/i),
    hreflang: matchAll(html, /<link[^>]+rel=["']alternate["'][^>]*>/gi)
      .map((tag) => ({
        lang: pick(tag, /hreflang=["']([^"']+)["']/i),
        href: pick(tag, /href=["']([^"']+)["']/i),
      }))
      .filter((x) => x.lang)
      .sort((a, b) => String(a.lang).localeCompare(String(b.lang))),
    title: decode(pick(html, /<title[^>]*>([\s\S]*?)<\/title>/i)),
    metaDescription: metaContent(html, 'description'),
    robots: metaContent(html, 'robots'),
    openGraph: metaProps(html, /property=["']og:([^"']+)["']/i),
    twitter: metaProps(html, /name=["']twitter:([^"']+)["']/i),
    jsonLd: matchAll(html, /<script[^>]+application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi)
      .map((block) => {
        const inner = block.replace(/^[\s\S]*?>/, '').replace(/<\/script>$/i, '');
        try {
          const parsed = JSON.parse(inner);
          return { valid: true, types: jsonLdTypes(parsed) };
        } catch (err) {
          return { valid: false, error: String(err.message).slice(0, 120) };
        }
      }),
    htmlLang: pick(html, /<html[^>]+lang=["']([^"']+)["']/i),
    headers: Object.fromEntries(HEADER_ALLOWLIST.filter((k) => k in h).map((k) => [k, normalizeHeaderValue(k, h[k])])),
    cookieNames: cookieNames(headers),
  };
}

/**
 * @returns {{identical:boolean, differences:Array<{field:string,before:*,after:*}>,
 *            metaImageRenames:Array<{field:string,before:string,after:string,proof:string}>}}
 */
export function compareRecords(before, after) {
  const differences = [];
  const metaImageRenames = [];
  const diff = (field, b, a) => {
    if (JSON.stringify(b ?? null) !== JSON.stringify(a ?? null)) {
      differences.push({ field, before: b ?? null, after: a ?? null });
    }
  };

  diff('status', before.status, after.status);
  diff('requestedUrl', before.requestedUrl, after.requestedUrl);
  diff('finalUrl', before.finalUrl, after.finalUrl);
  diff('redirectChain', before.redirectChain, after.redirectChain);
  diff('contentType', before.contentType, after.contentType);
  diff('documentKind', before.documentKind, after.documentKind);
  diff('bodyHash', before.bodyHash, after.bodyHash);
  diff('contentLanguage', before.contentLanguage, after.contentLanguage);
  diff('canonical', before.canonical, after.canonical);
  diff('hreflang', before.hreflang, after.hreflang);
  diff('title', before.title, after.title);
  diff('metaDescription', before.metaDescription, after.metaDescription);
  diff('robots', before.robots, after.robots);
  diffMetaGroup('openGraph', before, after, differences, metaImageRenames);
  diffMetaGroup('twitter', before, after, differences, metaImageRenames);
  diff('jsonLd', before.jsonLd, after.jsonLd);
  diff('htmlLang', before.htmlLang, after.htmlLang);
  let cacheBefore = null, cacheAfter = null;
  if (before.cacheLifecycle || after.cacheLifecycle) {
    try {
      cacheBefore = cachePolicy(before); cacheAfter = cachePolicy(after);
      if (!cacheBefore || !cacheAfter) throw new Error('Lifecycle evidence missing on one side');
      diff('http-cache-lifecycle', cacheBefore, cacheAfter);
    } catch (error) {
      differences.push({ field: 'http-cache-lifecycle-evidence', error: error.message });
    }
  }
  const headerNames = new Set([
    ...Object.keys(before.headers ?? {}),
    ...Object.keys(after.headers ?? {}),
  ]);
  for (const name of [...headerNames].sort()) {
    diff(
      `header:${name}`,
      normalizeHeaderValue(name, name === 'cache-control' && cacheBefore ? cacheBefore.warm : before.headers?.[name]),
      normalizeHeaderValue(name, name === 'cache-control' && cacheAfter ? cacheAfter.warm : after.headers?.[name]),
    );
  }
  diff('cookieNames', comparableCookieNames(before.cookieNames), comparableCookieNames(after.cookieNames));

  return { identical: differences.length === 0, differences, metaImageRenames };
}

const META_IMAGE_KEYS = Object.freeze({
  openGraph: new Set(META_IMAGE_FIELDS.filter(([g]) => g === 'openGraph').map(([, k]) => k)),
  twitter: new Set(META_IMAGE_FIELDS.filter(([g]) => g === 'twitter').map(([, k]) => k)),
});

/**
 * One metadata group (openGraph, twitter). A difference that remains after folding the processed-file
 * hash in image URLs is reported as before. A difference that the fold removes is accepted per image
 * only with a content proof; an unproven rename stays a difference of the group, with the reason.
 */
function diffMetaGroup(group, before, after, differences, renames) {
  const b = before[group] ?? null;
  const a = after[group] ?? null;
  if (JSON.stringify(b) === JSON.stringify(a)) return;
  const keys = META_IMAGE_KEYS[group];
  const fold = (meta) => (meta && Object.fromEntries(
    Object.entries(meta).map(([key, value]) => [key, keys.has(key) ? foldImageHash(value) : value]),
  ));
  if (!b || !a || JSON.stringify(fold(b)) !== JSON.stringify(fold(a))) {
    differences.push({ field: group, before: b, after: a });
    return;
  }
  const unproven = [];
  for (const key of Object.keys(b)) {
    if (b[key] === a[key]) continue;
    const field = `${group}.${key}`;
    const proof = imageProof(before.metaImages?.[field], after.metaImages?.[field], { beforeUrl: b[key], afterUrl: a[key] });
    if (proof.proven) renames.push({ field, before: b[key], after: a[key], proof: proof.kind });
    else unproven.push({ field, before: b[key], after: a[key], reason: proof.reason, digest: proof.digest });
  }
  if (unproven.length) differences.push({ field: group, before: b, after: a, metaImages: unproven });
}

/**
 * Cookie names as compared.
 *
 * TYPO3's RequestTokenMiddleware (verified against 14.3.6) names one cookie per nonce
 * `typo3nonce_` + base64url(md5(random bytes)), prefixed `__Secure-` under HTTPS, and emits or
 * revokes them per response. The suffix and the count are request noise; the family is not.
 * The prefix stays significant: losing `__Secure-` after an update means TYPO3 no longer
 * detects HTTPS behind the proxy.
 */
export function comparableCookieNames(names) {
  const out = [];
  const families = new Set();
  for (const name of names ?? []) {
    const nonce = /^(__Secure-)?typo3nonce_[A-Za-z0-9_-]+$/.exec(name);
    if (!nonce) { out.push(name); continue; }
    const family = `${nonce[1] ?? ''}typo3nonce_*`;
    if (!families.has(family)) { families.add(family); out.push(family); }
  }
  return out.sort();
}

/* ---------------------------------------------------------------- helpers */

function normaliseHeaders(headers) {
  const out = {};
  const entries = headers instanceof Headers ? [...headers.entries()] : Object.entries(headers ?? {});
  for (const [k, v] of entries) {
    const key = k.toLowerCase();
    if (VOLATILE_HEADERS.includes(key) && key !== 'set-cookie') continue;
    out[key] = v;
  }
  return out;
}

function normalizeHeaderValue(name, value) {
  if (value === null || value === undefined) return null;
  let out = String(value).replace(/\s+/g, ' ').trim();
  if (name === 'content-security-policy' || name === 'content-security-policy-report-only') {
    out = out
      .replace(/'nonce-[^']+'/gi, "'nonce-<NONCE>'")
      .replace(/([?&][A-Za-z0-9_.~-]+)=([^&\s;]+)/g, '$1=<DYNAMIC>');
  }
  return out;
}

function cookieNames(headers) {
  const raw = headers instanceof Headers
    ? (headers.getSetCookie?.() ?? [headers.get('set-cookie')].filter(Boolean))
    : [].concat(headers?.['set-cookie'] ?? []);
  return raw
    .map((c) => String(c).split('=')[0].trim())
    .filter(Boolean)
    .sort();
}

function pick(text, re) { const m = String(text ?? '').match(re); return m ? m[1] : null; }
function matchAll(text, re) { return String(text ?? '').match(re) ?? []; }
function matchAttr(text, tagRe, attrRe) { const tag = String(text ?? '').match(tagRe); return tag ? pick(tag[0], attrRe) : null; }

function metaContent(body, name) {
  const tag = matchAll(body, /<meta[^>]*>/gi).find((t) => new RegExp(`name=["']${name}["']`, 'i').test(t));
  return tag ? decode(pick(tag, /content=["']([^"']*)["']/i)) : null;
}

function metaProps(body, keyRe) {
  const out = {};
  for (const tag of matchAll(body, /<meta[^>]*>/gi)) {
    const key = pick(tag, keyRe);
    if (key) out[key] = decode(pick(tag, /content=["']([^"']*)["']/i));
  }
  return Object.fromEntries(Object.entries(out).sort(([a], [b]) => a.localeCompare(b)));
}

function jsonLdTypes(node, acc = []) {
  if (Array.isArray(node)) { for (const n of node) jsonLdTypes(n, acc); return acc.sort(); }
  if (node && typeof node === 'object') {
    if (node['@type']) acc.push(...[].concat(node['@type']));
    for (const v of Object.values(node)) if (v && typeof v === 'object') jsonLdTypes(v, acc);
  }
  return acc.sort();
}

function decode(s) {
  if (s === null || s === undefined) return null;
  return String(s)
    .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"').replace(/&#0?39;|&apos;/g, "'")
    .replace(/\s+/g, ' ')
    .trim();
}

function isHtml(contentType) {
  return contentType === 'text/html' || contentType === 'application/xhtml+xml';
}

function isXml(contentType, body) {
  return contentType === 'application/xml'
    || contentType === 'text/xml'
    || /^\s*<\?xml\b|^\s*<(?:urlset|sitemapindex)\b/i.test(String(body ?? ''));
}
