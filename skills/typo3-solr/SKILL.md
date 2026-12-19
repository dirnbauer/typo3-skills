---
name: "typo3-solr"
description: "Runs and debugs the site's own search with Apache Solr in TYPO3 (EXT:solr): what gets indexed and why results come back empty after adding a new page type, facets for category or year on the results page, autocomplete and suggest, PDF and file indexing through Tika, and an indexing queue that is stuck. Use when searching the site returns nothing or the wrong things, or when configuring configsets, custom indexers, routing, solrfal or vector search. Visibility in external search engines is typo3-seo."
compatibility: "TYPO3 14.x"
metadata:
  skill_type: preference
  version: "1.0.0"
  related_skills: "typo3-content-blocks, typo3-datahandler, typo3-scheduler-jobs, typo3-seo"
  origin: "webconsulting"
  author: "webconsulting.at / Kurt Dirnbauer"
license: "MIT / CC-BY-SA-4.0"
---
# Apache Solr for TYPO3

> Source: https://github.com/dirnbauer/typo3-skills

> **Compatibility:** Target **TYPO3 14.3** and match EXT:solr, server and configset using the [official Version Matrix](https://docs.typo3.org/p/apache-solr-for-typo3/solr/main/en-us/Appendix/VersionMatrix.html) and actual package metadata. Stable EXT:solr 14 is available; recheck compatible stable releases at execution time.
> All custom PHP examples use TYPO3 14.3 conventions and run on PHP 8.4 (constructor promotion, `#[AsEventListener]` where shown). EXT:solr 14 declares `php ^8.2` and `typo3/cms-core ^v14.3.0`.

> **TYPO3 API first:** use TYPO3's built-in APIs and EXT:solr's TypoScript and PSR-14 events before writing a custom implementation.

## Rules that matter most

- Match EXT:solr, Apache Solr server, configset and Tika as one stack from the Version Matrix and
  the installed package; for TYPO3 14.3 that is EXT:solr 14.0.x, `ext_solr_14_0_0` and Solr 10.0.0
  (the `version-matrix` in the installed 14.0.2 `composer.json`). An older server that accepts
  documents still drops unknown fields: accepting writes is not compatibility.
- Never publish the Solr administrative API to the internet; reach it over a private network.
- Before a staging copy indexes into a shared core, compare siteHashes: EXT:solr 14 derives them
  from context, site identifier and `encryptionKey` ([details](references/v14-only-solr-changes.md#application-context-sitehash-and-shared-cores)).
- After an EXT:solr 12 to 14 upgrade, check German analysis, SEO-title page titles and
  `lastSearches` for silent result changes ([search parity](references/v14-only-solr-changes.md#search-parity-across-the-solr-upgrade)).
- Install EXT:tika and EXT:solrfal only when files (PDF, DOCX) must be searchable.
- Empty or missing results: debug the Index Queue, indexing configuration and Solr response before
  touching templates ([how to get debug data](references/12-0-how-to-get-debug-data.md)).
- Scheduler workers per Site root and their cadence belong to `typo3-scheduler-jobs`; sitemaps and
  external search visibility to `typo3-seo`.

## 1. Architecture Overview

EXT:solr connects TYPO3 CMS to an Apache Solr search server for full-text search, facets and
autocomplete. Treat vector/semantic features as a separate version- and configuration-specific
integration; server support alone does not mean the TYPO3 plugin enables them.

```mermaid
graph LR
    subgraph typo3 [TYPO3 CMS]
        Editor[Editor creates/edits content]
        Monitor[Monitoring detects changes]
        Queue[Index Queue]
        Scheduler[Scheduler Worker]
        Plugin[Search Plugin]
    end
    subgraph solr [Apache Solr Server]
        Core[Solr Core]
        Schema[Schema / Configset]
    end
    Editor --> Monitor
    Monitor --> Queue
    Queue --> Scheduler
    Scheduler -->|HTTP POST documents| Core
    Plugin -->|HTTP GET query| Core
    Core --> Plugin
```

### Document Lifecycle

```mermaid
sequenceDiagram
    participant E as Editor
    participant T as TYPO3
    participant M as Monitor
    participant Q as Index Queue
    participant S as Scheduler
    participant Solr as Solr Server

    E->>T: Create/edit record
    T->>M: DataHandler triggers PSR-14 event
    M->>Q: Add/update queue item
    Note over Q: tx_solr_indexqueue_item
    S->>Q: Poll for pending items
    Q->>S: Return items to index
    S->>Solr: POST document (JSON)
    Solr-->>S: 200 OK
    S->>Q: Mark item as indexed
```

### Component Overview

| Component | Package | Purpose | Required? |
|-----------|---------|---------|-----------|
| **EXT:solr** | `apache-solr-for-typo3/solr` | Core search integration | Yes |
| **EXT:tika** | `apache-solr-for-typo3/tika` | Text/metadata extraction from files | Only for file indexing |
| **EXT:solrfal** | Funding extension | FAL file indexing into Solr | Only for file indexing |
| **EXT:solrconsole** | Funding extension | Backend management console | Optional |
| **EXT:solrdebugtools** | Funding extension | Query debugging, score analysis | Optional (recommended for dev) |

<!-- SCREENSHOT: backend-module-overview.png - EXT:solr backend module main view -->

## 2. Version compatibility matrix (upstream)

**Target for this skill:** TYPO3 **14.3+** with the **EXT:solr** release row that matches your Core on the [official Version Matrix](https://docs.typo3.org/p/apache-solr-for-typo3/solr/main/en-us/Appendix/VersionMatrix.html). Older rows are **reference only** for legacy sites.

| EXT:solr | TYPO3 | Apache Solr | Configset | PHP | EXT:tika | EXT:solrfal |
|----------|-------|-------------|-----------|-----|----------|-------------|
| **14.0.x** (see matrix / Packagist) | **14.3+** (`^v14.3.0`) | per matrix | `ext_solr_14_0_0` (when used) | `^8.2` declared; run 8.4 | per matrix | per matrix |
| 13.1.x | *(not a target for this collection)* | 9.10.1 | `ext_solr_13_1_0` | ^8.2 | 13.1 | 13.0 |

Latest stable **14.0.2** (2026-09-16) requires Core `^v14.3.0` and PHP `^8.2` (Packagist,
verified 2026-10-31; the installed 14.0.2 ships only the `ext_solr_14_0_0` configset and lists
Apache Solr 10.0.0 in its `info:solr-versions` script). Use compatible stable constraints; the old
beta-only guidance is retired.

### TYPO3 v14 Readiness

The [Version Matrix](https://docs.typo3.org/p/apache-solr-for-typo3/solr/main/en-us/Appendix/VersionMatrix.html) targets **TYPO3 14.3 + EXT:solr 14.0 + Apache Solr 10.0.0 + `ext_solr_14_0_0`** (Solr 9.10.1 belongs to EXT:solr 13.1/12.1). Upstream development is on [`main`](https://github.com/TYPO3-Solr/ext-solr/tree/main):

- `main` requires `typo3/cms-core: ^v14.3.0` (see `composer.json` on `main`)
- branch alias **`dev-main` -> `14.0.x-dev`**
- **Composer reality check:** [Packagist](https://packagist.org/packages/apache-solr-for-typo3/solr)
  lists stable `14.0.0` to `14.0.2` (verified 2026-10-31). Prefer stable; a development fork/branch needs a specific reason
  and explicit approval, not a stale assumption that v14 is unreleased.

**Resolve against the selected local project's lock:**

```bash
ddev composer require apache-solr-for-typo3/solr:^14.0
```

Verify the chosen lock, server, Java and configset together. Do not infer Docker-image availability
from a Composer release, and do not move an incompatible v14 project back to EXT:solr 13.1.

Upgrading a site from EXT:solr 12 changes results silently three ways: the Lucene 10 German
analysis, the page title taken from the SEO title, and `lastSearches` off by default. Detection and
fixes: [search parity across the Solr upgrade](references/v14-only-solr-changes.md#search-parity-across-the-solr-upgrade).

EXT:solr 14 computes the siteHash from the application context, site identifier and
`encryptionKey`, not the domain. A staging copy shares a production core safely only while its
context differs; compare the hashes before indexing staging there, and disable Solr per context
until that is verified: [siteHash and shared cores](references/v14-only-solr-changes.md#application-context-sitehash-and-shared-cores).

### CVE-2025-24814 Migration

Apache Solr 9.8.0+ disables loading `jar` files via `lib` directive in configsets. **CVE-2025-24814** is a remote-code-execution class issue: if an attacker can replace or supply a configset file that Solr treats as trusted, Solr may load attacker-controlled JARs from that configset (including via the `lib` directive), which can lead to arbitrary code execution. The stricter default blocks that classpath loading from configsets. The `solr-typo3-plugin` must be moved from `/configsets/ext_solr_*/typo3lib/` to `/typo3lib/` at the Solr server root. Docker users: use the **EXT:solr** container image **13.0.1+** (image tag, not TYPO3 Core) so this migration runs automatically.

## 3. Installation & Setup

### Composer

```bash
composer require apache-solr-for-typo3/solr
```

### DDEV Setup

The recommended local development setup uses the [ddev-typo3-solr](https://github.com/ddev/ddev-typo3-solr) addon:

```bash
ddev add-on get ddev/ddev-typo3-solr
ddev restart
```

> **Solr image version:** inspect the installed add-on's `SOLR_BASE_IMAGE`; its default is not
> proof of compatibility. The matrix checked on 2026-09-26 pairs EXT:solr 14.0 and
> `ext_solr_14_0_0` with Apache Solr 10.0.0. Check the selected EXT:solr release's
> `composer.json` / `info:solr-versions` script for its full supported range. Set the matching
> image via `.ddev/.env.typo3-solr`, then rebuild and verify the running version. Do not retain
> a Solr 9 image just because it was the old add-on default.

Configure `.ddev/typo3-solr/config.yaml`:

```yaml
config: 'vendor/apache-solr-for-typo3/solr/Resources/Private/Solr/solr.xml'
typo3lib: 'vendor/apache-solr-for-typo3/solr/Resources/Private/Solr/typo3lib'
configsets:
  - name: 'ext_solr_14_0_0'
    path: 'vendor/apache-solr-for-typo3/solr/Resources/Private/Solr/configsets/ext_solr_14_0_0'
    cores:
      - name: 'core_en'
        schema: 'english/schema.xml'
      - name: 'core_de'
        schema: 'german/schema.xml'
```

Auto-initialize cores on boot in `.ddev/config.yaml`:

```yaml
hooks:
  post-start:
    - exec-host: ddev solrctl apply
```

**Useful DDEV commands:**

| Command | Description |
|---------|-------------|
| `ddev solrctl apply` | Create cores from config |
| `ddev solrctl wipe` | Delete all cores |
| `ddev exec -s typo3-solr solr --version` | Check Solr version inside the Solr service |
| `ddev launch :8984` | Open Solr Admin UI |
| `ddev logs -s typo3-solr` | View Solr logs |

<!-- SCREENSHOT: ddev-solr-admin.png - DDEV Solr Admin at :8984 -->

### Docker (Production)

```yaml
services:
  solr:
    # Resolve the matching stable server/configset image and record its digest first.
    image: ${SOLR_IMAGE:?Set a reviewed compatible image tag or digest}
    # Reach from the application over a private Docker network; no public host port.
    expose:
      - "8983"
    volumes:
      - solr-data:/var/solr
    restart: unless-stopped

volumes:
  solr-data:
    driver: local
```

`expose` does not implement authentication or a firewall. Restrict network membership and
configure the selected server's authentication/authorization and TLS where needed. Never
publish the administrative API to the internet. Confirm UID, storage path and core provisioning
against the selected image; generic Solr images do not supply TYPO3 language cores automatically.

### Standalone Solr

Deploy the matching configset and TYPO3 plugin using the installed EXT:solr release's server
instructions. Do not recursively copy the entire resource tree over an existing installation:
Solr majors differ in plugin loading and directory layout. Back up configuration and indexes first.

Create cores via `core.properties` files, `solrctl`, or the Solr Admin API. **Payload shape differs by Solr major** (Solr 10.0.0, the matrix target, prefers the v2 API; the legacy `admin/cores` endpoint still answers) — treat any one-liner `curl` as illustrative and follow the Solr version you run.

```bash
# Illustrative only — confirm against your Solr admin API docs / use bin/solr or ddev solrctl for local setups
curl -sS -X POST "http://localhost:8983/solr/admin/cores?action=CREATE&name=core_en&configSet=ext_solr_14_0_0"
```

### Managed Hosting: Mittwald

Check [Mittwald's current Solr service documentation](https://developer.mittwald.de/docs/v2/platform/databases/solr/)
and verify server/configset support before provisioning. An old Solr 9 deployment example is
not a validated EXT:solr 14 stack. Keep administrative access on a restricted management path.

### Managed Hosting: hosted-solr.com

[hosted-solr.com](https://hosted-solr.com/en/) provides hosted Solr services for EXT:solr.
Verify current supported versions, capacity, pricing and access restrictions directly with the
provider before ordering. Configure TYPO3 with the actual provisioned host, port and core path.

### TYPO3 Site Configuration

In `config/sites/<identifier>/config.yaml`:

```yaml
solr_enabled_read: true
solr_host_read: solr
solr_port_read: '8983'
solr_scheme_read: http
solr_path_read: /
solr_core_read: core_en
```

For DDEV, use the DDEV hostname and HTTPS port:

```yaml
solr_host_read: <project>.ddev.site
solr_port_read: '8984'
solr_scheme_read: https
```

<!-- SCREENSHOT: reports-module-solr.png - TYPO3 Reports module Solr status -->

### Environment Configuration (helhum/dotenv-connector)

Never hardcode Solr connection details. Use [helhum/dotenv-connector](https://github.com/helhum/dotenv-connector) for per-environment configuration:

```bash
composer require helhum/dotenv-connector
```

`.env` (gitignored):

```env
SOLR_HOST=solr
SOLR_PORT=8983
SOLR_SCHEME=http
SOLR_PATH=/
SOLR_CORE_EN=core_en
SOLR_CORE_DE=core_de
```

`.env.example` (committed to VCS):

```env
SOLR_HOST=solr
SOLR_PORT=8983
SOLR_SCHEME=http
SOLR_PATH=/
SOLR_CORE_EN=core_en
SOLR_CORE_DE=core_de
```

In `config/system/additional.php`, override site config values programmatically or use a post-processing approach. For simple setups, keep `.env` values and reference them in deployment scripts that generate site config YAML per environment.

## 4. EXT:tika -- When You Need It (and When Not)

EXT:tika integrates Apache Tika for metadata extraction, language detection, and text extraction from over 1,000 file formats.

```mermaid
graph TD
    Question{"Do you index files?<br/>(PDF, DOCX, XLSX)"}
    Question -->|Yes| NeedTika[Install EXT:tika + EXT:solrfal]
    Question -->|No| SkipTika[Skip -- EXT:solr handles<br/>pages and records natively]
    NeedTika --> TikaServer["Run Tika Server 3.2.3 or newer<br/>(Docker recommended)"]
```

**Three backends (choose one):**

| Backend | Recommended? | Setup |
|---------|-------------|-------|
| **Tika Server** | Yes | Standalone Docker container, newest Tika version |
| **Solr Cell** | Acceptable | Uses Tika built into Solr, no extra service needed |
| **Tika App** | Deprecated | Requires Java on webserver, do not use |

**When EXT:tika is needed:**
- File indexing via EXT:solrfal (search inside PDFs, Word documents, etc.)
- Automatic FAL metadata enrichment (EXIF, XMP, document properties)
- Language detection on uploaded files

**When it is not needed:**
- Only indexing pages and structured records (news, events, products) via Index Queue
- EXT:solr handles page content and record fields natively without Tika

**Version:** The official matrix lists **EXT:tika 14.0** and **EXT:solrfal 14.0** for TYPO3 14.3 /
EXT:solr 14.0; EXT:tika 14.0.0 is on Packagist since 2026-08-21 (verified 2026-10-31). Tika Server:
EXT:tika documents Tika 3.2 or newer, this skill pins `apache/tika:3.2.3` as the floor; the newest
3.x image on Docker Hub is 3.3.3.0 (a 4.x line exists, verified 2026-10-31). Resolve the packages
and the server image together; an old 13.1 example is not a target pin. Check
[Apache Solr security](https://solr.apache.org/security.html) and Apache Tika advisories before
deploying the server images.

Read [SKILL-SOLRFAL.md](SKILL-SOLRFAL.md) when PDFs or other files must be indexed (EXT:solrfal and Tika).
Read [SKILL-FRONTEND.md](SKILL-FRONTEND.md) when the results page, suggest/autocomplete or facets need
custom JavaScript or AJAX endpoints instead of the default Fluid output.


## Sources

This skill is based on the following authoritative sources:

1. [EXT:solr Documentation](https://docs.typo3.org/p/apache-solr-for-typo3/solr/main/en-us/)
2. [EXT:tika Documentation](https://docs.typo3.org/p/apache-solr-for-typo3/tika/main/en-us/)
3. [Version Matrix](https://docs.typo3.org/p/apache-solr-for-typo3/solr/main/en-us/Appendix/VersionMatrix.html)
4. [GitHub: TYPO3-Solr/ext-solr](https://github.com/TYPO3-Solr/ext-solr)
5. [GitHub: main branch (14.0.x-dev)](https://github.com/TYPO3-Solr/ext-solr/tree/main)
6. [Apache Solr Reference Guide](https://solr.apache.org/guide/solr/latest/)
7. [Solr Dense Vector Search](https://solr.apache.org/guide/solr/latest/query-guide/dense-vector-search.html)
8. [Solr Text to Vector (LLM)](https://solr.apache.org/guide/solr/latest/query-guide/text-to-vector.html)
9. [typo3-solr.com](https://www.typo3-solr.com/)
10. [hosted-solr.com](https://hosted-solr.com/en/)
11. [ddev-typo3-solr](https://github.com/ddev/ddev-typo3-solr)
12. [Mittwald Solr Docs](https://developer.mittwald.de/docs/v2/platform/databases/solr/)
13. [helhum/dotenv-connector](https://github.com/helhum/dotenv-connector)

## References: when to load

[full-guide.md](references/full-guide.md) is the index. Load one file for the situation at hand:

- [05 Configset & schema](references/05-configset-and-schema.md): deploying `ext_solr_14_0_0`, dynamic field suffixes, site hash and shared cores.
- [06 Index Queue configuration](references/06-index-queue-configuration.md): `plugin.tx_solr.index.queue.<table>` for a new record table, `additionalPageIds`, records outside the site root.
- [07 Search configuration](references/07-search-configuration.md): facets, suggest TypoScript, sorting, highlighting, spellcheck and facet route enhancers.
- [08 Fluid templates & frontend](references/08-fluid-templates-and-frontend.md): overriding the shipped result, facet and pagination partials.
- [09 PSR-14 events](references/09-psr-14-events-reference.md): changing documents before indexing or the query before it is sent.
- [10 Independent indexer](references/10-independent-indexer-custom-data.md): pushing documents from a source that is not a TYPO3 table.
- [11 Vector search](references/11-llm-and-vector-search-solr-server-native.md): KNN/dense-vector fields on the Solr server.
- [12 Debugging & troubleshooting](references/12-debugging-and-troubleshooting.md): the step-by-step walk from connection check to log file when results are empty.
- [12.0 How to get debug data](references/12-0-how-to-get-debug-data.md): the exact backend tabs, SQL and log settings to collect before asking for help.
- [12.7 Database-level debugging](references/12-7-database-level-debugging.md): symptom table and queries against `tx_solr_indexqueue_item`.
- [13 Testing](references/13-testing.md): unit tests for listeners and functional tests against a Solr core.
- [14 Best practices](references/14-best-practices.md): go-live checklist, security and performance.
- [15 Database structure](references/15-database-structure.md): what each `tx_solr_*` table holds.
- [FAQ / common recipes](references/faq-common-recipes.md): short answers to recurring questions.
- [Related skills](references/related-skills.md) and [References](references/references.md): sibling skills and upstream links.
- [v14-only Solr changes](references/v14-only-solr-changes.md): what changed between EXT:solr 12/13 and 14 (site hash, analysis, Fluid 5).

Keep this file unloaded for narrow tasks so the skill follows progressive disclosure.
