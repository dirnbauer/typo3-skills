# Recent-run lessons: fast, secure, representative proof

This is the mandatory correction sheet for the current fleet. Read it with the P00 playbook. It
records repeatable failure modes, not customer names or one-off inventories. A symptom still needs
to be confirmed on the project in front of you.

At intake, also apply the [September 16 feature contracts](fleet-regression-contracts.md). They
cover later mail/DOI/CAPTCHA, tracking/CSP, patch-level backend, cache, route and data regressions
without adding global states or nested workflows. Their plan/result accounting is enforced for
new graphs through [feature evidence](feature-evidence.md); older sealed runs remain historical.
The [September 17 delta](run-retrospective-2026-09-17.md) adds effective RTE/save-load contracts and
the user's verified push-destination boundary. Apply [native tools first](native-tools-first.md)
before new scripts/dependencies; this does not add phases or global browser states. Run the intake
detections of the [TYPO3 14 fix pack](typo3-14-fix-pack.md) and put the approvals it needs into the
[intake question round](overnight-controller.md#batch-the-owner-decisions).

## Contents

- [Where a day and a half went](#where-a-day-and-a-half-went) · [Small shop site minutes](#where-the-minutes-went-on-a-small-shop-site-2026-10-07) · [Why a small site took so long](#why-a-small-site-took-so-long-2026-10-08)
- [Sentinel opened the mail client](#a-component-sentinel-opened-the-operators-mail-client-2026-10-09) · [Composer in a subdirectory](#composer-in-a-subdirectory-discovery-read-the-wrong-configsites-2026-10-09) · [Processed images darker](#processed-images-darker-locally-than-live-2026-10-07)
- [Bootstrap 5 review rejected](#a-bootstrap-5-review-rejected-renames-are-not-a-migration-2026-10-07) · [Closure, deploy and backend-proof traps](#closure-deploy-and-backend-proof-traps-from-a-fleet-run-2026-10-07) · [What failed](#what-failed-and-what-now-prevents-a-repeat)
- [Closure deadlocks, crashing previews and search drift](#closure-deadlocks-crashing-previews-and-search-drift-2026-10-11) · [Environment context, shared hosting and a shared Solr core](#environment-context-shared-hosting-and-a-shared-solr-core-2026-10-12) · [Inline styles and scripts outside the bundle](#inline-styles-and-scripts-outside-the-vite-bundle-2026-10-12) · [Fleet rollout lessons (Nov–Dec 2026)](#fleet-rollout-lessons-novdec-2026)
- [Fast representative matrix](#the-fast-representative-matrix) · [Secure dependency diagnosis](#secure-dependency-diagnosis) · [Safe Solr mutation](#safe-solr-mutation) · [Quality profile](#vite-html-lighthouse-and-axe-quality-profile)

## Where a day and a half went

On one fleet site the TYPO3 migration itself (13.4 rung to 14.3 rung) took about three hours and
the whole run about a day and a half. Five causes took the rest:

| Cause | Cost | Counter-measure |
|---|---|---|
| Scope added mid-run: jQuery removal and Bootstrap 5, proven pixel-identical | Correct work, but it pushed the run past its window | Decide Bootstrap and jQuery at intake ([migration intake](bootstrap-5-migration.md#intake-inventory-estimate-ask)). A mid-run addition is weighed against the deadline first: re-forecast with its estimate, state the cost to the owner, and prefer a separately authorized follow-up run when it does not fit before the migration cutoff |
| Baseline A captured from a dev-server render, unstyled | A whole run lost: a sealed baseline cannot be repaired | [Fix pack item 9](typo3-14-fix-pack.md#9-dev-server-render-before-baseline-a) before `deterministic-baseline`: production build, manifest mode, no `/@vite/client` in the DOM, one look at a pilot screenshot |
| Over-detailed worker evidence: more than 100 files and 20–40 minutes per node | Hours across the graph for proof that ten files gave | The [lean evidence profile](graph-runner.md#evidence-file): about 120 lines, hashed proof artifacts only, earlier artifacts cited, one probe artifact, stop at the [time box](graph-runner.md#trivial-nodes-run-in-the-controller) |
| Nodes run one after another although `graph-next` offered them together | Intake and final proof took their serial sum | [Dispatch every offered set at once](parallel-execution.md#dispatch-what-the-graph-offers); in the final proof one full capture first, then the comparisons together |
| Known TYPO3 14 problems, solved on an earlier fleet site, rediscovered node by node | One diagnosis round per problem per node | The [TYPO3 14 fix pack](typo3-14-fix-pack.md) applied at the start of the rung, its approvals asked at intake |

The closure of a later fleet run added five lessons, each now in its reference:

| Cause | Cost | Counter-measure |
|---|---|---|
| A monitoring module rewrote `settings.php` on every open | Every admin sweep dirtied the epoch's worktree | Back it up and restore it around admin steps; commit the synced file before staging ([known problem](known-problems.md#a-backend-module-is-gone-for-admins-or-fails-on-a-protected-method)) |
| The target was sealed against the last stage's ledger, and `_processed_` grew between seals | One review round-trip | [One cumulative ledger](closure-currentness.md#target-content-epoch-one-cumulative-ledger) with derived files |
| `keyboard-focus` and `nav-open` silently equalled `default` | The open menu was never in the pixel proof | [Check that the states differ](visual-regression.md) at intake |
| A fleet-wide answer could not be recorded for another project | An owner round-trip during the closure | [Ask every fleet decision per project](../rules/40-approval-matrix.md#404-scope-of-an-approval) at intake |
| The staging host existed only in `.hosts.yaml` | No staging deploy after acceptance | [Check the host at intake](live-dataset-and-staging.md#publishing-to-staging) |

Planning anchors for the next run are in [runtime sizing](runtime-sizing.md#measured-fleet-durations).

## Where the minutes went on a small shop site (2026-10-07)

A 60-URL shop site on 12.4 reached the 14.3 rung with four parallel workers approved. The TYPO3
work was quick (`rung-13` 35 min, `manual-migration` with Mask → Content Blocks 45 min); the node
overhead was not. The owner, mid-run: "timelimit MUST be much faster!! whats going on here?"
Measured from the run's journal:

| Cause | Measured cost | Counter-measure |
|---|---|---|
| Every node, trivial ones included, went to a fresh full worker that loaded its skill, re-measured and wrote 58–124 lines of evidence | 14–23 min per small intake node; `solr-search` on a site without any search extension 15 min against a 1-min forecast | [Trivial nodes run in the controller](graph-runner.md#trivial-nodes-run-in-the-controller); a node forecast at 15 min or less stops at 1× its forecast |
| Each `not-applicable` and **R** node got a full fresh reviewer, 25–63-line reviews | 4–7 min per `not-applicable` review, about 14 min per **R** review | The [short review](graph-runner.md#trivial-nodes-run-in-the-controller) for trivial nodes: hash plus three spot checks, 30 lines at most, a smaller model is acceptable |
| All P10 nodes hold `project-write` | One chain: `solr-search` alone took 15 min of it before `vite-assets` could start | [Serialized P10 nodes](parallel-execution.md#dispatch-what-the-graph-offers): trivial ones back to back, `vite-assets` last |
| Two predictable approvals asked mid-run: the asset-bundle URLs after Breaking #108055 (listed for round 1, not asked) and the DDEV throwaway admin (two earlier fleet runs asked the same) | `rung-14` held `project-write` 64 min waiting for the first answer | [Round 1 must include them](overnight-controller.md#batch-the-owner-decisions) |
| A worker was stopped in the middle of a capture | Orphaned harness browsers and a capture without an index: 17 min to a usable capture instead of 6.5 | Below |

**After an interrupted capture** the stopped capture has no `capture-index.json`, so no comparison
can use it. Kill the orphaned browsers of the pinned harness first, and only those: its own
Playwright build, matched by path. Playwright's Chromium runs as "Google Chrome for Testing", so a
match by name can hit the user's Chrome. Then recapture under a new label (`<label>-r2`); the
harness reclaims the dead process's visual lock itself. On macOS, from the pinned harness's
`scripts/` directory:

```bash
rev=$(node -p "require('./node_modules/playwright-core/browsers.json').browsers.find(b => b.name === 'chromium').revision")
ps -A -o pid=,ppid=,args= | awk -v p="ms-playwright/chromium-$rev/" '$2 == 1 && index($0, p)'   # orphans only; read them first
pids=$(ps -A -o pid=,ppid=,args= | awk -v p="ms-playwright/chromium-$rev/" '$2 == 1 && index($0, p) { print $1 }')
[ -n "$pids" ] && kill $pids
```

## Why a small site took so long (2026-10-08)

A 33-URL fleet site with one real migration (Mask → Content Blocks, 40 rows) was sealed huge and
forecast at 18 hours. The owner: "why it takes soooo long". Six causes, each with its counter-measure:

| Cause | Counter-measure |
|---|---|
| Dev-only packages, unused extensions and a wrapper swap counted as compatibility blockers | Only used blockers that need a fork, a local or a data migration count ([blocker rule](runtime-sizing.md#compatibility-blockers)) |
| The forecast copied measured minutes from earlier runs whose nodes were dominated by rework and recoveries | Copy the work, not the wall clock: drop recovery attempts, rework and owner waits from a [measured node](runtime-sizing.md#measured-fleet-durations) before using its minutes |
| Proof scripts written anew per site | Reuse the previous fleet run's component sentinels, backend operations, cache journey and closure-manifest builder, adapted per site (selectors, accounts, routes) |
| Predictable decisions asked mid-run | [Round 1](overnight-controller.md#batch-the-owner-decisions) asks every decision the inventory already predicts |
| Full captures after every intermediate step | Intermediate checks on affected routes plus a stable sample ([feasibility](runtime-sizing.md#feasibility-before-mutation)); one full capture per rung end |
| Composer, Rector and code work waited for browser captures | Run them beside the capture: the capture reads the running site, the code work happens in [isolated preparation](parallel-execution.md#independent-implementation-preparation) and lands after the capture index is complete |

Before the first stateful proof, mark the DDEV-generated tracked files skip-worktree
([closure trap 1](#closure-deploy-and-backend-proof-traps-from-a-fleet-run-2026-10-07)); doing it
only at `closure-start` is too late when an earlier snapshot restore already dirtied the tree.

## A component sentinel opened the operator's mail client (2026-10-09)

A closure sentinel clicked every spam-protected address (`a[data-mailto-token]`, TYPO3 core decoder)
to prove it still decoded: 23 clicks, 23 compose windows in the developer's desktop mail client.
Headless Chromium hands `mailto:`/`tel:`/`sms:`/`callto:` navigations to the operating system, and
`page.route()` cannot intercept them. The owner: "don't open so many new emails". Never click such
links; prove the decoder statically and keep the click guard in every context, as the
[Playwright rule](../../typo3-playwright/references/external-scheme-links.md) describes. The
harness installs the guard in all its capture, sweep, axe and backend contexts
(`scripts/lib/browser/external-guard.mjs`); self-written journey scripts must install it too.

## Composer in a subdirectory: discovery read the wrong config/sites (2026-10-09)

A fleet project keeps Composer in `app/` (DDEV `composer_root: app/`, webroot `app/web`) with
Composer `bin-dir: "."`, so the CLI is `app/typo3`, not `vendor/bin/typo3`. `t3u discover-urls` read
`config/sites` from the project root, found nothing, guessed `/<lang>/sitemap.xml`, got a 404 and
exited 4; `--from-pages` built URLs without the site's trailing-slash PageType suffix. The harness
now resolves the [project layout](harness-contract.md#project-layout-composer-in-a-subdirectory)
from `.ddev/config.yaml` and composer.json and records it at `init`. At intake, check the
`Project layout` line of `t3u init` or `t3u doctor`: it must name the real Composer root, sites
directory and CLI. When detection cannot know (no DDEV, several composer.json), pass
`--composer-root app` or set run.yml `project.composer_root`. Hand-written commands use the same
path: `ddev exec app/typo3 …`, not `ddev typo3` or `vendor/bin/typo3`.

## Processed images darker locally than live (2026-10-07)

On a two-language shop-check site DDEV ran ImageMagick where live runs GraphicsMagick, with TYPO3
12.4's default `processor_colorspace` `RGB`, which ImageMagick reads as linear: the same 64×64 PNG
icons were 28–44 % darker locally (`identify` means: red 129 → 92, green 100 → 56, a grey icon
104 → 61, saved as Gray). Baseline A came from that render, so before and after were equally dark;
the stale derivatives survived both rungs (a processed file's name ignores the processor). With
GraphicsMagick in DDEV and the files regenerated, `scripts/gfx-colour-parity.mjs` passed (12 pairs,
at most 0.8 L* apart). Run it at [intake item 12](../../typo3-upgrade-intake/SKILL.md#evidence-checklist),
before Baseline A; item 12 also covers a run whose baseline is already sealed.

## A Bootstrap 5 review rejected: renames are not a migration (2026-10-07)

A Bootstrap 4.6 → 5.3 migration went to the owner as pixel-identical screenshots plus a list of class
renames. He rejected it: "are you sure that changing the classes is enough?" Stored content, untouched
templates, scripts, behaviour and components outside the sample were unproven. The review now waits for
the [migration checklist](bootstrap-5-migration.md#renaming-classes-is-not-enough--the-migration-checklist):
leftover audit over sources and database, behaviour matrix, fixture page, Contract A identity for JS.

## Closure, deploy and backend-proof traps from a fleet run (2026-10-07)

Eight traps from one fleet run's closure and deploy preparation. Each cost a stale epoch, a false
finding or a lost hour; each counter-measure below is cheap when applied before the trap.

1. **A DDEV snapshot restore rewrites tracked DDEV-generated files.** `ddev snapshot restore`
   (through the restart it triggers) regenerates `.ddev/traefik/certs/<project>.crt` and `.key`
   and reorders the routers in `.ddev/traefik/config/<project>.yaml`. When the project tracks them,
   the first stateful proof makes the working tree dirty and the closure epoch goes **STALE**.
   Before `closure-start`, mark the certificate files local-only and restore the router file after
   every restore:

   ```bash
   git update-index --skip-worktree .ddev/traefik/certs/<project>.crt .ddev/traefik/certs/<project>.key
   git checkout -- .ddev/traefik/config/<project>.yaml   # after every snapshot restore
   ```

   Recommend untracking these generated files in the project; that is an owner decision, recorded
   in the handover, not a change the run makes on its own.
2. **`t3u content-fingerprint --assert` needs the real fileadmin path.** Pass
   `--fileadmin public/fileadmin` (and `--ddev-project <name>`). Without it the harness resolved
   `fileadmin` relative to the working directory, found nothing, hashed an empty file tree (the
   empty-string hash) and reported content drift that did not exist. The default is now the
   [project layout's](harness-contract.md#project-layout-composer-in-a-subdirectory)
   `<web dir>/fileadmin`; a sealed fingerprint keeps its recorded root. Check the file count in the
   fingerprint before believing a drift report.
3. **Redirects sharing host and path: the lowest uid wins.** EXT:redirects serves the first match:
   `RedirectCacheService` orders by `respect_query_parameters` descending, then `uid` ascending, and
   `matchRedirect()` returns the first hit. 12.4 and 14.3 behave identically, so a shadowed row is
   not an upgrade regression. Redirect sentinels must expect the winning row's target for every
   shadowed row; report the duplicates to the owner as data cleanup.
4. **Deployer 8 changes the shared files, and deploys run no upgrade wizards.** The Deployer 8
   `typo3` recipe shares `config/system/settings.php` by default (Deployer 7 shared
   `public/.htaccess`), and a project's `add('shared_files', ['.env'])` keeps that default. When
   `settings.php` is tracked, restore the 12.4 behaviour explicitly with
   `set('shared_files', ['public/.htaccess', '.env'])`. Deploy recipes usually run no upgrade
   wizards: add a task after `typo3:extension:setup` that runs the explicit list of wizard
   identifiers the DDEV run executed (the scheduler wizard needs `extension:setup` first). Never a
   blanket `upgrade:run`: on CLI it marks every wizard whose `updateNecessary()` is false as done,
   and `formFileFormsToDatabaseMigration` reports "No file-based form definitions found" on CLI
   (ConfigurationManager not initialised, "No request given") even when file-based forms exist,
   so a blanket run marks it done without migrating anything. After the first deploy, the
   deploying party runs `upgrade:list` on the server ([deployment handover](deployment-handover.md)).
5. **EXT:form on 14.3 loses the editors' Forms module.** `web_FormFormbuilder` is now a container
   with the submodules `form_manager` and `form_editor` (access `user`), and the core
   `UserPermissionsForRenamedModulesMigration` grants neither, so an editor's "Forms" entry
   redirects to the page module. Fix it with an idempotent project upgrade wizard (DataHandler, admin
   CLI context) that adds both identifiers to the group's `groupMods`, after the owner's approval
   (the same class as [fix pack item 8](typo3-14-fix-pack.md#8-renamed-modules-and-editor-rights)).
6. **Backend proof scripts on 14.3.**
   - The Install Tool modules (`system_maintenance`, `system_settings`, `system_upgrade`,
     `system_environment`) answer **303** to
     `<siteUrl>?__typo3_install&install[controller]=…&install[context]=backend`. Accept exactly that
     hand-over, nothing broader. Each needs about 18 s.
   - A Playwright step time limit must **abort** the step. An overrun step that kept running raced
     the later steps and looked like a lost session.
   - The element browser (`wizard/record/browse?mode=file`) opens with no folder selected for a fresh
     editor: choose the mount in the folder tree first.
   - A FormEngine field on a non-default tab needs that tab activated before the click.
   - CKEditor 47's `getData()` differs from the stored field (attribute order, entities,
     whitespace). Compare text strictly and markup with documented normalisations; record both
     hashes and the first difference ([RTE round-trip proof](measurement-recipes.md#rte-round-trip-proof)).
7. **Measure the cache journey with an unrelated content edit.** A page-title change invalidates
   every cached page whose menu renders that page (`pageId_<uid>` tags), so "no full purge" cannot be
   proven after a title change. Edit a content element on an unrelated page instead. DDEV puts the
   core caches on `NullBackend` ([fix pack item 14](typo3-14-fix-pack.md#14-caches-on-nullbackend-in-ddev)):
   inside a snapshot, enable `Typo3DatabaseBackend` temporarily (an `additional.php` block plus
   `ddev typo3 database:updateschema '*.add'`) when the journey needs database cache tags, then
   restore the snapshot and the file byte-identically.
8. **axe verify mode without a 12.4 axe baseline reports every serious cluster.** Prove a cluster
   pre-existing rather than accepting it on sight: compare the computed colours with the source CSS
   from Git and with the Baseline A DOM markup. Matching values on both sides make it
   `pre-existing`; any difference is classified like every other finding.

## Closure deadlocks, crashing previews and search drift (2026-10-11)

Ten lessons from the closure of one fleet run (12.4 → 14.3, Mask → Content Blocks, EXT:solr). Each
gives the problem, how to detect it and how to fix it; the detail lives in the linked reference.

1. **Migrated Content Blocks backend previews crash on 14.3.**
   - *Problem.* The page module throws `#1775553111 Record property "X" is not available` from
     `typo3/cms-fluid` `Render/TextViewHelper`. The Mask importer
     (`nhovratov/mask-to-content-blocks`) generates previews that render every collection with the
     Content Blocks partial `PageLayout/Grid`. For a child table defined inside a block (`tx_mask_*`),
     Content Blocks then renders the child row through the **parent** block's `backend-preview.html`,
     and `{data -> f:render.text(field: 'header')}` throws. In that run 721 child rows across 11
     child tables failed; others rendered silently with nonsense. `ctrl.hideTable` is not the cause.
   - *Detect.* A page-module probe that renders every page with Content Block elements, child rows
     included (328 pages, 522 elements there), must report 0 exceptions. Run it on a clone only:
     previews with `f:image` let `plan2net/webp` write sidecars into the main `fileadmin`, which
     broke a sealed fingerprint. A frontend proof never catches this.
   - *Fix.* Where 12.4 had a Mask backend template, restore it as the `Content` section with the
     children in a plain `f:for` loop; where it had none, delete the generated `backend-preview.html`
     so the TYPO3 standard preview applies; use `f:sanitize.html`, not `f:format.html`
     (`#1686813703`). Detail: [backend previews that crash on 14.3](mask-to-content-blocks.md#backend-previews-that-crash-on-143).
2. **`closure-harness-recovery` has one shared attempt budget across all causes.**
   - *Problem.* `max_node_attempts` (3) counts every visit, whatever edge brought it. Three kit
     repairs (a slider transition timing, a `robots.txt` DOM count, a missing approved-redirect rule)
     used it up. A later approved code fix made the closure epoch stale, the `reproof` route needed a
     fourth visit of the same node, and the graph deadlocked.
   - *Detect.* `t3u graph-status` shows the node with all attempts spent while a proof still routes
     to it; `graph-next` offers nothing.
   - *Fix.* Dry-run the whole closure kit before `closure-start`
     ([closure kit dry run](measurement-recipes.md#closure-kit-dry-run-before-the-epoch)), so kit bugs
     are fixed outside the epoch. After a code fix inside the closure, route the reproof through
     `closure-join` → `contract-a-gate` → `closure-reconcile` → `reproof`, not through
     `closure-harness-recovery` ([shared attempt budget](graph-runner.md#the-shared-attempt-budget)).
3. **An arrival into a failed node was lost.**
   - *Problem.* When an edge reached a failed node whose `requires` were not yet met, older harness
     versions dropped the arrival. The node stayed failed and `graph-status` printed `Ready: —`.
   - *Detect.* A deadlock with an incoming edge whose `last_at` is later than the failed node's
     `completed_at`.
   - *Fix.* The deferred reactivation of harness PR #40 (commit `78414ac`); see
     [harness pins](fleet-profile.md#harness-pins-across-a-fleet).
4. **The controller closed a node before the worker finished its evidence.**
   - *Problem.* `node-close` binds the evidence SHA-256. The worker was still writing `evidence.md`
     seconds after the close, and `graph-validate` then refused the changed file.
   - *Detect.* `graph-validate` names an evidence hash mismatch on a closed node.
   - *Fix.* The worker writes the evidence completely, then reports its SHA-256; the controller checks
     the hash before `node-close`. A later attempt never overwrites a bound evidence file: it writes
     `evidence.<attempt>.md` and closes with that path ([evidence file](graph-runner.md#close-only-a-finished-evidence-file)).
5. **The owner's backend use during the proof drifted the content.**
   - *Problem.* Opening pages in the backend is enough: Yoast (`tx_yoastseo_*`) and backend thumbnails
     (`sys_file_processedfile`, `_processed_`) write, and the content fingerprint drifts mid-epoch.
   - *Detect.* `t3u content-fingerprint --assert` reports drift in those tables or in the file tree
     while no proof node wrote anything.
   - *Fix.* Tell the owner before `closure-start`: no backend use until the closure is done. To
     recover, restore the verified snapshot, remove the stray `_processed_` files and assert again
     ([epoch order](closure-currentness.md#epoch-order-what-makes-a-new-epoch-stale)).
6. **Agents cannot run the backend login journeys on `*.ddev.site`.**
   - *Problem.* An agent's safety rules allow test-password logins only on `localhost` and `*.test`
     hosts, so the login journeys on a `*.ddev.site` host need the owner. In one run the long run
     command was repeated in a later message, the owner started it twice, and the overlapping runs
     wrote the same output directory and database.
   - *Detect.* Plan it at intake: every journey that logs in is an owner step.
   - *Fix.* Four owner commands (snapshot, run, restore, `--cleanup`), exactly one command per step,
     and the run command shown only once ([who runs the login journeys](overnight-controller.md#who-runs-the-backend-login-journeys)).
7. **`ddev pause` no longer exists.**
   - *Problem.* Current DDEV has no `pause` command, so the Lighthouse quiet-lane step failed.
   - *Detect.* `ddev pause` answers with an unknown-command error.
   - *Fix.* `ddev stop <project>` for every other project before the quiet lane, `ddev start <project>`
     afterwards ([load across projects](parallel-execution.md#load-across-projects)).
8. **The `_processed_` file count is part of the content-fingerprint body.**
   - *Problem.* `content-fingerprint --assert` compares tables and the file tree hash only, but the
     fingerprint body (and its `fingerprintHash`) also carries `imageProcessingWarm.processedFileCount`.
     Backend journeys add derivatives, so a target sealed before them no longer matches its own hash.
   - *Detect.* The assert passes while the target epoch's recorded hash differs from a fresh
     fingerprint; the body diff is `processedFileCount`.
   - *Fix.* Run the backend journeys of the kit dry run first, then re-seal the target epoch with the
     extended cumulative ledger, before `closure-start` ([target content epoch](closure-currentness.md#target-content-epoch-one-cumulative-ledger)).
9. **Solr 10 (Lucene 10) changed the German analysis.**
   - *Problem.* `DictionaryCompoundWordTokenFilter` now defaults to
     `onlyLongestMatchIgnoreSubwords=true`, and the German stemmer keeps `system`. Token counts and
     search ranking change.
   - *Detect.* The search sentinel's seeded query order differs; the Solr Analysis screen shows fewer
     compound parts and `system` unstemmed.
   - *Fix.* A configset overlay `german/schema.xml` with `onlyLongestMatchIgnoreSubwords="false"` and a
     `PatternReplaceFilter` `system$` → `syst` before the stemmers, deployed on the target Solr 10
     before the full reindex ([Solr upgrade parity](../../typo3-solr/references/v14-only-solr-changes.md#search-parity-across-the-solr-upgrade)).
10. **EXT:solr 13 indexes the page title from the SEO title, and `lastSearches` is off.**
    - *Problem.* Since EXT:solr 13 the page title comes from `PageTitleProviderManager`, so pages
      with an SEO title index that instead of `pages.title`. EXT:solr 13 also disabled `lastSearches`
      by default, which drops the `fe_typo_user` cookie.
    - *Detect.* Result titles differ from the baseline; the HTTP/cookie proof misses `fe_typo_user`
      after a search.
    - *Fix.* `fields.title = title` in the page index configuration and `lastSearches.mode = user`
      ([Solr upgrade parity](../../typo3-solr/references/v14-only-solr-changes.md#search-parity-across-the-solr-upgrade)).

## Environment context, shared hosting and a shared Solr core (2026-10-12)

Four lessons from publishing a fleet site to staging next to its live installation. Each gives the
problem, how to detect it and how to fix it.

1. **The backend login did not say which environment it was.**
   - *Problem.* The login footnote printed the raw context string (`Development/Docker - by …`),
     and nothing told a staging login from a live one. A label derived from the hostname, or set
     by hand per server, can call a staging release Live.
   - *Detect.* Open `/typo3/` (no login needed) on DDEV, staging and live, in the light and the
     dark colour scheme; read the footnote and sitename.
   - *Fix.* One mapping of the real `Environment::getContext()` in `config/system/additional.php`
     sets label and highlight colour for every environment: `Development/Docker` →
     `Entwicklung (DDEV)`, `Production/Staging` → `Staging`, `Production` or `Production/Live` →
     `Live`, anything else → the readable context name. It fails closed: the staging release path
     is labelled Staging whatever the context claims. The same label goes into `loginFootnote`
     (`Website by webconsulting.at · <label>`) and the sitename; logo, background and backend logo
     work in both schemes. Evaluate the mapping with each simulated context. Recipe:
     [backend branding](../../typo3-backend-rights/references/backend-branding.md); checklist:
     [environment context per host](deployment-handover.md#environment-context-per-host).
2. **Staging and live share one hosting account, and the web PHP version is account-wide.**
   - *Problem.* On a Hetzner konsoleH managed server the panel's PHP version is stored in
     `~/.phpversion` for the whole account, so raising it for the 14.3 staging would raise it for
     live too.
   - *Detect.* The staging frontend answers with Composer's platform check: `Your Composer
     dependencies require a PHP version ">= …"`. The CLI passed because the deploy used its own
     `/usr/bin/phpXX` binary.
   - *Fix.* Run staging on the newer PHP per directory: one line in staging's shared
     `web/.htaccess`, `FcgidWrapper "/home/httpd/cgi-bin/php85-fcgi-starter.fcgi" .php` (Hetzner's
     per-directory PHP version), and leave the account version alone. The deploy guard keeps that
     line in the shared `.htaccess` ([shared hosting account](live-dataset-and-staging.md#one-hosting-account-for-staging-and-live)).
3. **A staging site indexed into the production Solr core.**
   - *Problem.* EXT:solr 14 computes the siteHash from the application context, the site
     identifier and the `encryptionKey`, not from the domain as EXT:solr 12 did. A staging copy
     with the same `encryptionKey` stays apart from live only because its context differs. The
     site configuration pointed at the production Solr in every context, so a staging host running
     as `Production` would have deleted live documents in its garbage collection and re-index
     cleanup. An old staging site had also left orphaned documents under its own hash. The core
     ran Solr 8.11, which EXT:solr 14 does not support but still writes to (unknown fields are
     dropped).
   - *Detect.* Read-only: compute the staging hash, facet `siteHash` on the core, compare, and
     count the live documents before and after indexing staging.
   - *Fix.* Disable Solr per context until the comparison passed. Remove orphans with exactly one
     delete-by-query on their siteHash and verify every other count. The clean target is a
     dedicated Solr 10 core ([siteHash and shared cores](../../typo3-solr/references/v14-only-solr-changes.md#application-context-sitehash-and-shared-cores)).
4. **A worker agent refused the owner's approval relayed by the controller.**
   - *Problem.* The orphan delete on the shared production core was approved by the owner in chat.
     The controller passed the approval on to a worker, and the worker refused: for an
     irreversible delete on shared infrastructure an agent may not accept an approval that reaches
     it through another agent.
   - *Detect.* The worker answers with a refusal that names the relayed approval.
   - *Fix.* Do not re-word the relay or try another worker. When the owner approved that exact
     step in chat, the controller runs it itself, with before/after verification in the evidence
     ([scope of an approval](../rules/40-approval-matrix.md#404-scope-of-an-approval)).

## Inline styles and scripts outside the Vite bundle (2026-10-12)

After the upgrade, the owner found CSS and JavaScript that bypassed the theme bundle. Each item
gives the problem, how to detect it and how to fix it.

1. **Inline `<style>` and `<script>` blocks in every page head.**
   - *Problem.* A one-rule `<style>` (`margin-left: .25rem !important` on navbar togglers) sat in
     the `config` field of the root `sys_template` **database record**, and an inline `<script>`
     with legacy e-mail obfuscation helpers (`obscureAddMid()`/`obscureAddEnd()` doing
     `document.write('@')`) sat in `page.headerData` of the theme's TypoScript file. Neither is
     visible in the Vite sources, and a database record survives every code deploy.
   - *Detect.* Crawl every sitemap route and list each inline `<style>` block, inline `<script>`
     without `src`, `<link rel="stylesheet">` and static `style="…"` attribute with the pages it
     appears on. Search the TypoScript files **and** `sys_template.config`/`constants` (all
     records, also `+ext` templates on sub-pages) for `<style`, `<script`, `<link`, `headerData`,
     `footerData`, `includeCSS` and `cssInline`.
   - *Fix.* Move the CSS into the Sass/CSS sources and rebuild once. Drop `!important` when no
     competing rule exists, and give the new rule enough specificity to win where the inline style
     used to. Empty the database field (back up the old value, repeat on staging; the live database
     changes only at go-live). Before moving a script, search the database and the rendered HTML
     for calls: helpers nobody calls (here `spamProtectEmailAddresses = 0`) move into the bundle as
     `window` globals or are deleted with the owner's OK. A helper that inline content calls while
     the page is parsed must load before that content, never from the footer bundle.
2. **Static `style="…"` attributes in Fluid templates.**
   - *Problem.* Templates carried `display`, padding and colour values inline. The values bypassed
     the design tokens, and an inline colour silently overrode the component's variant rules.
   - *Fix.* Replace each with a class rule in the component's Sass partial. Use a modifier class
     when the shared class serves other templates too. Remove arguments that pass a field the
     record does not have (a content-element field such as `tx_mask_header_style` passed from a
     page template); they always render empty.
   - *Proof.* Computed styles (display, padding, margin, colour, box) of every affected element
     before and after on representative pages at mobile and desktop width; full-page screenshots;
     and the whitespace-normalised HTML of every route, which may differ only by the removed
     block. Separate animation timing, such as a typewriter hero, from real differences.
   - Third-party form apps that load their own CSS and JS from `fileadmin` via `+ext` templates
     belong to those apps; list them in the handover, do not merge them into the theme bundle.

## Fleet rollout lessons (Nov–Dec 2026)

Eight operational failure modes observed across fifteen live TYPO3 14.3 / PHP 8.5 fleet sites in
November and December 2026. Check each applicable condition before closure and deployment:

| Problem / symptom | Root cause | Durable control |
| --- | --- | --- |
| Emoji URL (`/%F0%9F%A7%90`) throws `Illegal mix of collations for operation 'in'` | Connection uses `utf8mb4` while legacy `pages.slug` / text columns remained `utf8mb3` (`defaultTableOptions` only changes table defaults, not existing columns) | Detect `utf8`/`utf8mb3` columns via `information_schema.COLUMNS`; convert with dry-run, unique-key duplicate preflight, binary/ASCII preservation and emoji-404 proof ([utf8mb4 conversion](utf8mb4-conversion.md)) |
| Enforcing strict CSP broke reporting forms, editorial iframes, third-party widgets, FriendlyCaptcha or backend uploads | Narrow `connect-src`/`form-action`/`frame-src`/`script-src`, missing `worker-src blob:`, or `.htaccess` CSP applied to `/typo3` | Ship the **Balanced default policy** (exclude `/typo3`, unset duplicates, allow verified form/captcha/embed flows, preserve WebMCP `tools=(self)`) and emit a concrete **Hardening TODO checklist** for iframes, inline CSS, inline JS and third-party scripts ([security headers policy](security-headers-policy.md)) |
| `in2code/powermail_cleaner` 14.0.1 threw fatal PHP 8.5 `E_WARNING` on forms when TypoScript/Site Set was not included | XCLASS `FormController` read undefined `$this->settings['powermail_cleaner_enabled']` on sites with `E_WARNING` in `SYS.exceptionalErrors` | Guard array accesses and test form rendering under PHP 8.5; keep `forceCleanup`/`cleanup` Scheduler tasks strictly `disable = 1` with `informReceiversBeforeDeletion = 0` until the customer confirms retention and data exports |
| Staging `cache:flush` died on `commit-files` on Plesk/shared hosts | Shared CLI PHP hit a `128 MiB` memory limit during TYPO3 14 cache flush | Set explicit staging CLI memory (`cacheFlushMemoryMiB: 512`) and verify `cache:flush` on the host binary before cutover |
| Host Scheduler cron silently failed after upgrading web to PHP 8.5 | Crontab still called `/usr/bin/php81`, `/usr/bin/php82` or `/opt/plesk/php/8.4` | Audit every host cron entry (Scheduler, linkchecker, Solr) and record the updated PHP 8.5 binary path + backup in handover |
| Clean staging refresh flagged 1 px page-height diffs on image-heavy pages | Regenerated FAL derivatives differed by 1 px from cached live derivatives (e.g. `540×365` vs `540×366` or `1493×1096` vs `1492×1096`) | Compare original file bytes and `GFX` config first; refresh only affected derivatives with a hash-verified backup rather than raising global pixel thresholds |
| Minor update batch tried to pull Powermail 14.3 with unreviewed schema changes or dropped a patch silently | Core+extension scope changed minor/major schema and drifted patch context on clean Linux install | Keep unreviewed extension schema changes out of routine Core patches; verify patches from a clean vendor install |
| Legacy `fe_users` plaintext passwords survived from pre-v10 imports, or an upgraded staging redesign risked being overwritten by a 1:1 live upgrade | Unhashed historical user rows and two parallel upgrade tracks (1:1 live vs staging redesign) | Migrate legacy plaintext `fe_users` passwords via an idempotent upgrade wizard on `upgrade:run`; isolate 1:1 live upgrade branches and DDEV projects from independent staging redesigns |
| Distributed crawlers flooded Solr faceted filter URLs and overloaded PHP/Solr | Arbitrary multi-parameter filter permutations bypassed caching and hit Solr directly | Rate-limit or reject external multi-filter crawl permutations before PHP/Solr and pair with automated TYPO3/web/Solr log checks |

## What failed and what now prevents a repeat

| Failure mode | Cost or risk | Mandatory correction |
|---|---|---|
| A Composer solver sentence was reported as a confirmed TYPO3 security blocker | The update stopped for a false reason and the target release was misrepresented | A blocker needs `composer audit --locked --format=json`, advisory identifiers and affected constraints, the project policy source, `why-not`, and the official TYPO3 release/advisory evidence. Resolver prose alone is not a diagnosis. |
| A generic Solr endpoint cleared another DDEV project's `core_de` | Cross-project data loss; the intended project was unharmed only by chance | Resolve and record DDEV project, container/service, Solr origin, site/language core and document count. Back up that exact core. Refuse mutation when any identity is generic, ambiguous or belongs to another project. |
| Schema, wizard, GFX and generated-image changes invalidated the same fingerprint used for editorial freeze | Technically healthy upgrades became formally unjudgeable | Keep the source editorial fingerprint immutable, record every stateful migration in a content-transition ledger, then seal a target editorial epoch. Schema/GFX/generated derivatives are migration subjects or rendering outputs, not silent editor input. |
| A selected browser carried a production backend session and injected the Admin Panel | Every page appeared structurally different | Every proof uses a new isolated context. Refuse frontend evidence containing a TYPO3 Admin Panel/debug toolbar or a backend-session cookie. Never reuse the operator's interactive browser profile. |
| Consent was hidden from ordinary screenshots and therefore not really tested | A broken or restyled first-visit dialog could ship behind green page captures | Seed accepted consent only for ordinary page parity. Add a fresh-context consent sentinel that captures first visit and details, exercises reject/accept, and proves tracking is blocked before consent. |
| A lazy Owl/slider image had no intrinsic height, so the library measured the wrong viewport | Cropped or collapsed hero despite apparently stable CSS | Wait for load, fonts, image decode and two stable layout frames; refresh the component; capture its settled first item; operate next/previous once; assert intrinsic dimensions and no image-caused shift. |
| Search rendered and indexed, but ordering changed on tied results | Functional regression escaped status, DOM and screenshot sampling | Test a seeded query with expected first-page identity/order, empty results and pagination. Record live-content drift separately from code ordering. |
| A missing sitemap or wrong local site base was discovered after capture started | Baseline work was repeated | Validate every local origin/site variant and sitemap at P00. Use the declared page-tree fallback before sealing, with dynamic routes named as uncovered. |
| Two exhaustive proofs queued behind the same machine-wide browser lock | Hours were spent waiting, then repeating equivalent work | Inspect the lock owner and planned release time before starting. While occupied, do renderer-free fetch, comparison or migration work. Run one diagnostic, one exhaustive double-shoot that becomes Baseline A, and one final proof—no duplicate exhaustive capture. |
| One ticket was created per affected URL although hundreds shared a template cause | Reporting took longer than diagnosis and obscured root causes | Cluster findings by cause, template signature, component, state and viewport. Create one parent finding/ticket with representative URLs and a machine-readable affected-URL list. |
| A sync/import helper embedded credentials and a later database import cleared the freshly synchronized `fileadmin` | Secret exposure plus destructive loss of the intended source dataset | Credentials have one explicit origin and are never committed or printed. Split DB and files into staged artifacts; checksum both; snapshot the current local target; import to a temporary/staged location; verify project/database/file counts; switch only after both pass. Route any mismatch to `data-recovery`. |
| An upgrade began against a fresh/empty database rather than the project's imported content | Healthy routes were “proved” against the wrong site | `project-identity` and `dataset-freshness` must pass independently before baseline or mutation. Record database identity, row/content timestamps, fileadmin count/hash and one known content sentinel. |
| The run state said P09/P11 open while Git and later tasks showed newer completed work | Resumption from stale status could repeat destructive work or misreport completion | Reconcile graph state, repository HEAD, installed core, run artifacts and last successful commands before resuming. Stale state routes to retrospective/reconciliation; Git history alone cannot create a closure certificate. |
| A completed upgrade branch had no `.typo3-update` graph or Codex task evidence | The implementation existed, but its invariance and operational claims could not be audited | Run `typo3-upgrade-retrospective`, reconstruct only verifiable facts, mark missing proof as an evidence gap, and execute `typo3-upgrade-closure` before merge/release. Never infer green from an upgrade commit message. |
| A task changed destination or destructive scope mid-conversation | A safe local/push request could drift toward live deployment or broader deletion | Destination and exact target ids are sealed node preconditions. A changed environment, UID/file list, or customer message invalidates the prior approval and opens a new decision node. Re-check identity immediately before action. |
| Modern Bootstrap SCSS changed every screenshot although the new JS/runtime was correct | Rebuilding styles threatened Contract A and consumed the closure budget | Separate runtime modernization from visual redesign. Prove the TYPO3 update invariant with a full loop first; then move Bootstrap to the latest 5.x with old-look variables and an audited compatibility layer, and declare only differences the owner accepted from a before/after review ([Bootstrap 5 migration](bootstrap-5-migration.md)). A redesign stays approved Contract B work. |
| Removing a large theme/package was attempted as a normal dependency update | Hidden templates, CType registrations and behavior made the blast radius unclear | Route to an extraction node: inventory rendered dependencies, create the smallest local sitepackage/theme that reproduces them, move data/registration in fixed-point steps, then remove the package and prove all representative routes. |
| Visual comparison reported thousands of stale or superseded findings | Review time and client reports were dominated by already-explained noise | Every rerun supersedes prior artifacts by node/attempt. Reports show current open root causes first and retain historical counts separately; never sum attempts into “current regressions.” |

After the final stateful migration reaches a fixed point, copy and complete
`config/content-transition.example.json`, then run:

```bash
t3u content-fingerprint --write-target --transition .typo3-update/config/content-transition.json
```

This activates the target epoch for live freeze checks without rewriting the source fingerprint
bound to Baseline A. It is not re-baselining: HTTP, normalized DOM and pixels still compare against
the untouched source rendering.

## The fast representative matrix

The global visual product stays fixed at three authoritative states: `default`,
`keyboard-focus`, and `nav-open`. Do not multiply every sitemap URL by every widget state.

At P00, create `config/interactions.yml` from inventory and name one or two representative URLs for
each component actually present:

| Component | Required sentinel journey |
|---|---|
| Consent | Fresh context: initial banner, details/settings, reject, tracker remains blocked; second fresh context: accept, expected local interception fires. Never contact the third party. |
| Carousel/slider/rotator | Settled first item at all three viewports; next once; previous/return once; keyboard control where exposed; no crop, missing intrinsic dimensions or layout shift. |
| Navigation/dropdown/accordion | Open, focus through exposed controls, close with Escape, restore focus. Global `nav-open` covers only the primary navigation. |
| Search | Seeded normal query with stable ordering, zero results and pagination. Solr/indexed_search must contain documents before the journey starts. |
| Form/newsletter | Empty validation plus one successful Mailpit submission. External APIs are intercepted locally; a missing credential is a named coverage gap, never a simulated pass. |
| Modal/filter/quiz/embed | Open or activate the project's real high-value interaction, assert visible content/state, close and restore focus. |

Run the sentinel journeys before sealing Baseline A and after the target is stable. A component found
by the capture settle report but absent from `interactions.yml` blocks closure: stabilising a widget
is not the same as testing it.

## Secure dependency diagnosis

Use the exact application environment and preserve the output:

```bash
ddev composer audit --locked --format=json
ddev composer show --all typo3/cms-core
ddev composer why-not typo3/cms-core "^14.3"
ddev composer config --list --source
```

Classify a release as affected only when the audit or official TYPO3 advisory names the package and
constraint. Record the advisory ID, installed/candidate version, source and command exit code. Do
not disable Composer policy, add an ignore, use `--no-blocking`, or hard-pin an old patch to make the
solver move. The root requirement remains `^14.3`; `composer.lock` records the tested patch.

## Safe Solr mutation

Before clear, delete, reload, configset replacement or full reindex:

1. Record `ddev describe -j`, the DDEV project name and the exact Solr origin reached from that
   project. A host port or generic `localhost` endpoint is not identity.
2. Read the TYPO3 site/language Solr configuration and list cores from that origin. Require an exact
   core match and record its current document count.
3. Create and checksum a rollback archive for that exact core/configset. A database snapshot is not
   a Solr backup.
4. Re-resolve identity immediately before the destructive request. Any mismatch is exit 5,
   `BLOCKED_BY_POLICY`.
5. Reindex, then prove queue errors are zero, expected document classes/counts exist, and real
   search ordering, empty results and pagination work.

## Vite, HTML, Lighthouse and axe quality profile

When the user requests the secure/fast/modern outcome, Contract B is explicitly in scope after A:

1. Plain Vite owns every project CSS/JS entry, bundling and minification. Run a clean production
   build and `scripts/vite-production-check.mjs`; then crawl the representative matrix with zero
   missing assets, failed requests, dev/HMR clients, stale legacy bundles or severe console errors.
   Inline `<style>`/`<script>` blocks and static template `style="…"` attributes move into the
   bundle; check `sys_template` records as well as TypoScript files ([inline assets](#inline-styles-and-scripts-outside-the-vite-bundle-2026-10-12)).
2. Validate generated HTML and run axe in each representative **visible state**, not only on the
   closed/default document. Target zero serious/critical findings; triage every moderate/minor and
   every `incomplete` result. Automated green is not WCAG conformance.
3. Run Lighthouse three times per fixed URL in mobile and desktop modes and report medians plus
   min–max. Target 100 accessibility, SEO and best-practices; target at least 95 mobile and 100
   desktop performance. A miss remains a measured finding, never a rounded-up success.
4. Re-run Contract A after each approved visual improvement. Brand colour or layout changes need
   their own B baseline; an accessibility goal does not silently override the visual contract.

The goal is perfect evidence and explicit residuals. Never translate a local lab score into field
performance, an axe run into WCAG conformance, or a justified miss into a pass.
