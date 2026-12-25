# Balanced security headers, CSP and hardening follow-up TODOs

Security headers are part of post-upgrade hardening, never an excuse to break editorial embeds,
forms, captchas, consent banners or the TYPO3 backend. Ship a **balanced, verified baseline** that
passes real-browser checks with zero violations after the upgrade, then hand over a concrete
**Hardening TODO checklist** so follow-up work can tighten the site toward a strict Level 3 CSP
without risking go-live regressions.

## Contents

- [Non-negotiable rules](#non-negotiable-rules)
- [Balanced default policy (works after upgrade)](#balanced-default-policy-works-after-upgrade)
- [Apache `.htaccess` baseline template](#apache-htaccess-baseline-template)
- [Common fleet breakages and how to avoid them](#common-fleet-breakages-and-how-to-avoid-them)
- [Verification before enforcing](#verification-before-enforcing)
- [Post-upgrade hardening TODO checklist](#post-upgrade-hardening-todo-checklist)

## Non-negotiable rules

1. **Never apply frontend `.htaccess` CSP to `/typo3`.** TYPO3 Core manages backend CSP via its own
   middleware and per-request nonces. Applying a frontend `.htaccess` CSP to `/typo3` breaks
   inline scripts, image selection and file uploads. Match the decoded request path
   (`expr=%{THE_REQUEST} !~ m#\s/+typo3(?:/|[?\s])#`, or `unescape(%{THE_REQUEST})`) so rewrites
   and frontend query strings containing `/typo3/` cannot misfire.
2. **Unset before setting.** Clear both the normal (`onsuccess`) and `always` Apache header tables
   (plus any `Content-Security-Policy-Report-Only`) before setting headers, so PHP-FPM, TYPO3
   middleware, StaticFileCache, Plesk/Nginx or Cloudflare cannot emit duplicate headers.
3. **Scope HSTS to verified live HTTPS hosts only.** Never emit HSTS on DDEV, plain HTTP or
   staging hosts, and never trust an unverified client `X-Forwarded-Proto` header unless the TLS
   proxy strips and sets it. Move HSTS to the TLS-terminating proxy when hosting sits behind one.
4. **Preserve WebMCP and active browser features.** If the site implements native WebMCP tools,
   keep `tools=(self)` in `Permissions-Policy`. Only deny features (`geolocation=()`, `microphone=()`,
   `camera=()`) the site does not use.
5. **Never carry `'unsafe-eval'` blindly.** Only keep it temporarily if a verified legacy script
   requires it, and list removing that script as a high-priority TODO.

## Balanced default policy (works after upgrade)

Use this **Tier 1 Balanced Policy** right after a TYPO3 upgrade once Report-Only verification on
staging shows zero unexpected violations:

| Header | Balanced default | Why this balance works |
| --- | --- | --- |
| `X-Content-Type-Options` | `nosniff` | Prevents MIME sniffing everywhere without breaking assets |
| `X-Frame-Options` | `SAMEORIGIN` | Blocks clickjacking while preserving same-origin framing/previews |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Protects paths across origins without breaking analytics |
| `Permissions-Policy` | `geolocation=(), microphone=(), camera=()` (add `, tools=(self)` if WebMCP is active) | Disables unused sensors without breaking WebMCP or site features |
| `Strict-Transport-Security` | `max-age=31536000` (start at `2592000` if unsure; live HTTPS host regex only, no `preload` until verified) | Enforces HTTPS on production without bricking staging/subdomains |
| `Content-Security-Policy` (frontend only) | `default-src 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'self'; form-action 'self' <verified-form-hosts>; script-src 'self' 'unsafe-inline' <verified-script-hosts>; style-src 'self' 'unsafe-inline' <verified-style-hosts>; img-src 'self' data: https:; font-src 'self' data: <verified-font-hosts>; connect-src 'self' <verified-api-and-analytics-hosts>; frame-src 'self' <verified-embed-hosts-or-https:>; worker-src 'self' blob:; upgrade-insecure-requests` | Enforces strong structural defenses (`object-src 'none'`, `base-uri 'self'`, `frame-ancestors 'self'`, no `'unsafe-eval'`) while keeping legacy inline CSS/JS, editorial embeds, forms, FriendlyCaptcha (`blob:` worker) and analytics functional |

**When to choose `frame-src 'self' https:` vs an explicit allowlist:**
- Editorial/news portals where editors regularly embed arbitrary external iframes (surveys, maps,
  social widgets, government portals): start with `frame-src 'self' https:` (never `http:`), log
  tightening as a TODO, and avoid breaking newly published articles after go-live.
- Corporate/brochure sites with a known fixed set of embeds (e.g. only `youtube-nocookie.com`):
  use an explicit allowlist right away.

**When a site embeds arbitrary external HTTPS widgets in editorial HTML:**
- Prefer enumerating the exact hosts in `script-src`. Only add `script-src-elem 'self' 'unsafe-inline' https:`
  as a documented temporary bridge if live editorial content embeds varied HTTPS script snippets
  that cannot be migrated during the upgrade window, and record it as a priority-1 hardening TODO.

## Apache `.htaccess` baseline template

Place inside `# T3OPS_SECURITY_HEADERS_BEGIN` / `# T3OPS_SECURITY_HEADERS_END` near the top of
`public/.htaccess` (comment out any lower boilerplate `X-Content-Type-Options` to prevent
duplicates; prefer TYPO3 native `config/sites/<id>/csp.yaml` when the site is ready for nonces):

```apache
# T3OPS_SECURITY_HEADERS_BEGIN
<IfModule mod_headers.c>
    Header unset X-Powered-By
    Header always unset X-Powered-By

    Header unset X-Content-Type-Options
    Header always set X-Content-Type-Options "nosniff"
    Header unset X-Frame-Options
    Header always set X-Frame-Options "SAMEORIGIN"
    Header unset Referrer-Policy
    Header always set Referrer-Policy "strict-origin-when-cross-origin"
    Header unset Permissions-Policy
    Header always set Permissions-Policy "geolocation=(), microphone=(), camera=()"

    # Production HTTPS host only — adjust regex to exact live host(s)
    Header always set Strict-Transport-Security "max-age=31536000" \
        "expr=(%{HTTPS} == 'on' || %{HTTP:X-Forwarded-Proto} == 'https') && %{HTTP_HOST} =~ /^(?:www\.)?example\.org$/i"

    # Frontend-only CSP — exclude /typo3 backend completely
    Header unset Content-Security-Policy-Report-Only "expr=%{THE_REQUEST} !~ m#\s/+typo3(?:/|[?\s])#"
    Header always unset Content-Security-Policy-Report-Only "expr=%{THE_REQUEST} !~ m#\s/+typo3(?:/|[?\s])#"
    Header unset Content-Security-Policy "expr=%{THE_REQUEST} !~ m#\s/+typo3(?:/|[?\s])#"
    Header always unset Content-Security-Policy "expr=%{THE_REQUEST} !~ m#\s/+typo3(?:/|[?\s])#"
    Header always set Content-Security-Policy "default-src 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'self'; form-action 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self' data:; connect-src 'self'; frame-src 'self' https:; worker-src 'self' blob:; upgrade-insecure-requests" \
        "expr=%{THE_REQUEST} !~ m#\s/+typo3(?:/|[?\s])#"
</IfModule>
# T3OPS_SECURITY_HEADERS_END
```

Check `StaticFileCache` and hosting-panel (Plesk/Nginx) response headers separately: static cached
HTML files can bypass PHP middleware headers, and Plesk Nginx can inject its own `X-Powered-By`
or shorter HSTS header above Apache.

## Common fleet breakages and how to avoid them

Every failure below occurred on real TYPO3 14 fleet sites right after enforcing CSP:

| Symptom after enforcing CSP | Root cause | Balanced fix |
| --- | --- | --- |
| Reporting/contact form fails silently on submit | External API endpoint missing from `connect-src` or newsletter endpoint (Brevo `*.sibforms.com`, Campaign Monitor `*.createsend.com`, CleverReach) missing from `form-action` | Audit every form action and JS `fetch`/`XHR` target before enforcing; add exact origins to `form-action` and `connect-src` |
| FriendlyCaptcha puzzle never finishes | `worker-src` fell back to `script-src` without `blob:` | Include `worker-src 'self' blob:` |
| Editorial iframes or external check widgets turn blank | Narrow `frame-src` only allowed YouTube | Inventory `tt_content` / `tx_news` `<iframe` rows first; allow explicit hosts or `frame-src 'self' https:` on editorial portals |
| Embedded third-party article scripts fail | `script-src` omitted embedded HTTPS widget hosts | Inventory external `<script src=` across DB and templates; migrate or allowlist verified hosts |
| TYPO3 backend file upload / image picker breaks | Frontend `.htaccess` CSP matched `/typo3/` | Exclude `/typo3` with `expr=%{THE_REQUEST} !~ m#\s/+typo3(?:/|[?\s])#` and test backend login + file browser |
| `'unsafe-eval'` stuck in CSP forever | Ancient IE6/legacy helper (e.g. `ie-hover-ns-pack.js`) | Delete obsolete browser shims during cleanup so `'unsafe-eval'` drops cleanly |
| `img-src` breaks YouTube thumbnails | Only `i.ytimg.com` listed while templates used `img.youtube.com` | Include both or allow `img-src 'self' data: https:` in the balanced baseline |

## Verification before enforcing

1. Start in `Content-Security-Policy-Report-Only` when the site has rich third-party embeds or
   untested forms, unless a clean browser crawl already exists.
2. Run a headless Chromium crawl across sitemap pages **plus** every interactive sentinel (contact
   and reporting forms, newsletter, search/suggestions, cookie consent accept/reject, PDF/media,
   embedded video/iframe pages) and assert **0 `securitypolicyviolation` events**, 0 newly blocked
   network requests, and no duplicate headers.
3. Verify `/typo3/login` and an authenticated backend edit + file-picker flow return no frontend
   `.htaccess` CSP override.
4. Check `StaticFileCache`-served responses and error pages (`404`/`403`) carry the intended headers.

## Post-upgrade hardening TODO checklist

Include this checklist in `report/handover-deployment.md` (populated with the site's actual
inventory counts) so follow-up sprints can move from the **Balanced Baseline** to a **Strict CSP**
without guesswork:

- [ ] **Inline CSS (`style-src 'unsafe-inline'`):** Crawl rendered pages, Fluid templates,
  TypoScript (`cssInline`, `headerData`) and `sys_template` database records for `<style>` blocks
  and `style="..."` attributes. Move them into Vite/Sass classes, narrow first to
  `style-src 'self'; style-src-attr 'unsafe-inline'`, then remove `style-src-attr 'unsafe-inline'`
  once inline attributes are gone.
- [ ] **Inline JS (`script-src 'unsafe-inline'`):** Inventory inline `<script>` tags, `headerData`/
  `footerData` snippets and inline event handlers (`onclick=`, `onchange=`, `onsubmit=`). Move logic
  into bundled Vite ES modules with `addEventListener`, remove obsolete shims (`'unsafe-eval'`),
  and migrate to TYPO3 native `config/sites/<id>/csp.yaml` with per-request nonces.
- [ ] **External iframes (`frame-src https:` / `*`):** Query `tt_content`, `tx_news_domain_model_news`
  and custom tables for `<iframe` and `media` embed hosts. Replace `https:` wildcard with an
  explicit allowlist (prefer `https://www.youtube-nocookie.com`) and wrap tracking embeds in a
  two-click consent gate.
- [ ] **External scripts & web fonts (`script-src-elem https:`, CDN fonts):** Self-host Google
  Fonts / MyFonts / icon libraries inside the Vite bundle, remove `script-src-elem https:`, and pin
  any remaining third-party scripts to explicit origins (with SRI where static).
- [ ] **Forms, captchas & API endpoints (`form-action`, `connect-src`, `worker-src`):** Review all
  external form/reporting/analytics endpoints annually; remove decommissioned origins.
- [ ] **Server, proxy & HSTS tightening:** Strip `X-Powered-By` / `Server` banners at Nginx/Plesk
  level, confirm `StaticFileCache` and CDN edge rules preserve headers, and evaluate
  `includeSubDomains` on HSTS only after confirming every subdomain supports HTTPS.
