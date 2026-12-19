---
name: typo3-playwright
description: >-
  Builds and repairs Playwright browser tests for TYPO3, turning a component inventory
  into executable assertions with isolated fixtures, coverage accounting and failure
  traces. Use when building or repairing tests for TYPO3 visitor journeys, AJAX widgets,
  CKEditor dialogs, backend previews, editor save/reopen flows, and consent or local
  form submissions. Does not orchestrate a CMS upgrade, implement application fixes,
  choose a pixel tolerance, run a WCAG programme, or deploy.
metadata:
  skill_type: capability
  origin: "webconsulting"
  author: "webconsulting.at / Kurt Dirnbauer"
---

# TYPO3 browser journeys

> Source: https://github.com/dirnbauer/typo3-skills

## Workflow

1. Read the project's existing Playwright configuration and canonical test command. Reuse them;
   do not install a second browser framework or download browsers on every node.
2. Map every present component, critical route/language and distinct editor role to a named test
   in the coverage registry. Record absent features with inventory evidence, not a skipped test.
3. Use locator roles/labels and web-first assertions. Wait for a visible outcome or a specific
   response, not arbitrary sleeps or permanent `networkidle` on an analytics-heavy page.
4. Isolate each test's browser context and test data. Use local disposable users and fixtures;
   authenticate on the exact approved origin. Keep storage state, traces and screenshots private.
   Never commit auth state, passwords, tokens or a trace containing customer data.
5. Test the real UI consequence. Mock third-party delivery/tracking, not the local TYPO3 handler
   whose behavior is under test. Mailpit success proves local delivery, not production SMTP.
6. Preserve the first failure and its trace. Retry only a classified infrastructure failure,
   at most twice, with identical inputs; a flaky pass is not an unconditional green result.
7. Emit command, exit code, expected/executed/failed/skipped counts, tool/browser versions,
   role/URL coverage, artifact hashes and proof epoch. Missing assertions or unexpected skips fail.

For a reported regression or a review of an existing journey suite, read
[QA review patterns](references/qa-review-patterns.md): minimize the reproduction, distinguish
missing requirements from weak assertions, and prioritize checks without waiving planned coverage.

For maps, lazy media, on-demand CSS/JS or a changed asset build, read
[dynamic-component proof](references/dynamic-component-proof.md). Keep deterministic pixel fixtures
separate from real widget journeys and verify rendered asset hashes before expensive captures.

For paired staging/live captures, large screenshot sets or lossless AVIF evidence, read
[reliable regression captures](references/reliable-regression-captures.md). An image-loading warning
does not satisfy a requirement that every selected page has finished loading its images.

## Hard rules

- **Never activate an external-scheme link.** A click, Enter or `goto` on `mailto:`, `tel:`, `sms:`,
  `callto:` or a TYPO3 spam-protected `a[data-mailto-token]` hands the URL to the operating system,
  even headless: real compose windows open on the operator's machine. `page.route()` cannot intercept
  external schemes. Verify such links statically, and install the click guard in every context
  before its first page ([external-scheme links](references/external-scheme-links.md)).

## Required journeys when the feature exists

| Surface | Assertions |
|---|---|
| Consent | Fresh visit → reject; second fresh visit → accept; reopen settings; tracker interception respects the choice |
| Slider/navigation | Next/previous, keyboard and focus restoration; resize across the real mobile breakpoint |
| AJAX search | Apply facet → replace results → operate filter again; empty/pagination/reset; multilingual query and suggest endpoint |
| Forms | Invalid input → errors; valid local submit → persisted record and Mailpit message; restore test data |
| Editor | Non-admin login → create/edit → save → reopen → frontend preview; original markup, links and media survive |
| RTE | Open real link browser, choose page/record/file link, save/reopen; toolbar, effective presets and observed stored formatting survive |
| Backend preview | Real plugin record, raw FlexForm-backed and Record API-backed previews, category selection, media/video |
| Hidden content | Authorized group exposes Admin Panel/Preview; editor chooses hidden-page/content visibility; public visitor still cannot see it |
| Delegated user management | Named non-admin manager creates/edits only allowed fixture accounts; direct privilege changes and administrator targets are denied |

For affected integration, cache or patch-update work, read the
[fleet regression contracts](../typo3-upgrade-run/references/fleet-regression-contracts.md):
test promised mail recipients and partial failure, DOI states and CAPTCHA protocol, tracking under
actual context/CSP, authenticated layout/image dialogs, and warm-cache edit consequences. Include
touch-capable desktop input when code branches on pointer capability. Test only present features.
Under the upgrade graph, emit [feature results](../typo3-upgrade-run/references/feature-evidence.md)
against the sealed intake assertions and current final epoch. These are representative journeys,
not more global screenshot states. Standalone browser work does not require initializing an upgrade.

For migrated rich text, use the [field round-trip contract](../typo3-content-blocks/references/rich-text-roundtrip.md).
Group fixtures by effective preset/processing/renderer. Record standalone editor, actual authenticated
backend and frontend results separately; missing login is a coverage gap, not a pass.
For migrated Link fields or CType restrictions, use the
[typed-link and no-change-save contract](../typo3-content-blocks/references/typed-link-migration.md).

For save/upload/delete operations, get exact local fixture scope and a snapshot first. Teardown
through supported APIs, verify no test records/files/users remain, including after failure.
Never force-execute real imports, payments, newsletter sends or scheduler jobs to obtain coverage.

## Bounded coverage

For independent tests, use the installed Playwright runner's `fullyParallel`, bounded `workers`,
and official `--shard` / blob-report merging when separate runners are authorized. Do not add
another framework. Keep state-dependent steps inside one test; give concurrent write journeys
separate users **and records/databases**, with verified teardown. Start with four workers and
calibrate; more workers are not necessarily faster. Preserve every shard's failures and verify
expected assertion IDs/counts before accepting the merged result; a missing shard is not green.
Under the upgrade graph, read [parallel execution](../typo3-upgrade-run/references/parallel-execution.md)
and wrap the canonical command in `t3u resource-run --browsers N -- …`, with the same N in the
runner. Keep final pixel capture and Lighthouse's quiet window outside competing browser jobs.
Prepare test fixtures in an isolated worktree only when that parallel work is authorized;
never run write journeys against the frozen canonical dataset while its readers are active.

Under `typo3-upgrade-run`, use at most three global visual states: default, keyboard focus and
navigation open. Extra widget states belong only to their representative journey, never to the
URL × viewport × every-widget Cartesian product. Intermediate checks prioritize affected pages,
critical routes and a reproducible seeded sample. Final HTTP/DOM coverage remains exhaustive.

Use `typo3-upgrade-baseline` for immutable pixel evidence and `typo3-upgrade-closure` for the
upgrade verdict. Use `typo3-testing` for PHP/test infrastructure, `typo3-ckeditor5` for RTE fixes,
and `typo3-backend-rights` for role changes. A screenshot alone is not interaction proof.

## Sources

Apply Playwright's [best practices](https://playwright.dev/docs/best-practices) and
[authentication isolation](https://playwright.dev/docs/auth). Recheck installed package APIs
before using configuration options. Fleet-derived cases are recorded in the
[September](../typo3-upgrade-run/references/run-retrospective-2026-09.md) and
[October reviews](../typo3-upgrade-run/references/run-retrospective-2026-10-21.md).
