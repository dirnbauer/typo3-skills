# TYPO3 fleet standardization

Use this reference when a fleet request combines a Core upgrade with repeatable backend,
monitoring, hosting or extension changes. Keep one fleet inventory and evidence per site.
The single-site upgrade graph governs a Core release-line migration. Use the existing T3 Ops
release workflow for reviewed site changes and keep configuration changes separate from
Contract A unless the migration requires them.

## Contents

- [Intake and decisions](#intake-and-decisions)
- [Branch and environment migration](#branch-and-environment-migration)
- [Stage a reviewed commit](#stage-a-reviewed-commit)
- [Qualification by feature](#qualification-by-feature)
- [Observed during fleet intake](#observed-during-fleet-intake)
- [Observed in the first implementation pass](#observed-in-the-first-implementation-pass)

## Intake and decisions

- For each site and environment record the origin, reported deployed commit, Core/PHP and
  Composer root, source refs, environment context, release mechanism, pause state and planned
  scope. Read source at the commit the environment actually serves. Record separately what is
  installed, configured and verified by an operator or runtime check.
- Resolve in one round: which environments can change, existing staging copies to preserve,
  branch migration and rollback refs, desired roles and recovery login, authorized retention
  and task side effects, analytics scope, and who supplies missing credentials. Identify which
  forms, search, integrations and hosting features are actually used. Record a separate
  production gate and any owner-approved changes to visitor behavior.
- Use normal DDEV and staging candidates for standalone fleet changes. If a site crosses from
  12.4 or 13.4 to 14.3, use its own approved source dataset and major graph. When the owner
  approves a major upgrade for staging only, keep the older live release and preserve the
  existing upgraded staging copy. A routine staging refresh from live would overwrite that work.
- Begin with one representative pilot and a simpler control if available. Reuse their verified
  recipes for later sites, with environment-specific configuration. Revalidate source, lockfile,
  routing, roles and compatibility on every site before carrying a result forward.

## Branch and environment migration

- Inspect both `main` and `master`, open merge requests, protected rules and the deployment
  pipeline before touching refs. Compare commit ancestry against the live receipt and approved
  staging revision. An existing `main` can diverge even if the repository default is still
  `master`. Preserve unique commits and previous deployment refs. Close only redundant MRs
  with a recorded equivalence comparison. Avoid force-updating shared refs.
- Where the fleet standard is `main` and `staging`, reconcile GitLab default/protection, target
  jobs, deployment configuration, T3 Ops project mappings and profile references together.
  Prove an ordinary branch push or default-branch change cannot trigger a production deploy.
  Record the old values and exact live SHA for restoration.
- Set `TYPO3_CONTEXT` before TYPO3 bootstraps, using `Development/DDEV`, `Production/Staging`
  and `Production` unless the project has an approved exception. Find exact string comparisons
  and context matchers in PHP, site YAML, TypoScript, login branding, mail and deployment config.
  Read effective context in web and CLI. Test staging's own origin, database, file storage,
  search index and outbound mail behavior. Staging can fall back to `Production` if the
  variable is missing, so prove the staging safeguards independently of the context string.

## Stage a reviewed commit

- Use **Stage reviewed commit** for an already reviewed configuration or extension change
  with one central live/staging pair. Both environments must serve the same starting SHA.
  Verify the full candidate hash at the head of a protected non-default `t3ops/` branch,
  its ancestry from the served SHA, the Composer root and the locked TYPO3 version.
- Verify the dashboard serves the expected build revision and its hosted executor includes
  the new action. A green MR or a merge establishes source readiness. The protected
  branch deployment also needs its image builds, executor promotion and dashboard
  health check. Record the deployment link and use its actual timing in forecasts.
- Open the action using the current signed-in Updates manager session. Enter the protected
  branch, candidate SHA and served baseline SHA. A read-only GitLab integration can
  verify the ref and checks. A GitLab write or a T3 Ops dispatch needs the respective
  authenticated session. Keep project branch settings and protections in place.
- Record the run ID before waiting. Check the retained staging backup, candidate and
  baseline receipts, Full page and journey verification, and the resulting staging
  status. A deployed candidate with incomplete verification remains open. This action
  has no production promotion. Preserve independent staging via its existing workflow.
- If the PHP runtime probe returns the FastCGI missing-script response through its
  deadline, confirm rollback and the served baseline before another attempt. Inspect the
  active document root, release link and PHP runtime if the error repeats. A successful
  Deployer command alone does not establish that the web server serves the candidate.
- Use the staging origin for both screenshot captures. Give the consent journey the
  configured live-to-staging mapping so it can check the same page and consent decision
  on live. Report an existing missing control as a finding when both environments lack it.
  A control that works on live and fails after staging remains a verification failure.

## Qualification by feature

| Change | Evidence to retain |
| --- | --- |
| Monitoring packages and Prometheus | Installed lockfile and active TYPO3 package, correct environment identity, successful authenticated collection and rejection without credentials. Treat customized local packages as site code and merge their changes explicitly. Avoid exposing secrets, users or form contents in reports or metrics. |
| Analytics | Expected origin and Matomo site ID, consent behavior, tracker availability and scoped reporting access. A working tracker request alone does not prove visits reached Matomo. Keep no-traffic and API errors distinct. |
| Passkeys and rights | Test direct group assignment, password and emergency recovery behavior, per-environment RP IDs, MFA coexistence, and admin/editor permissions. Netresearch Required refuses ordinary password login for enrolled users after grace. Confirm whether the owner means ordinary fallback or recovery before enabling enforcement. |
| Dashboard, branding and schema | Verify widget grants and preset with an editor. Verify per-environment image selection, readability and representative viewports. Compare rendered JSON-LD entities, language and URLs with the original output before removing overlapping generators. |
| Powermail and Scheduler | Inspect existing cleanup jobs and per-form expiry settings. Test the approved retention boundary, linked upload deletion, and disabled reminders on disposable staging data. Prove forms still submit when replacing a fork. Keep scheduling a deletion and approving production cleanup in the release scope. |
| Solr and headers | Keep backend style and indexing fixes separate. Compare indexed contents, search results and list ordering after an indexing patch. Start CSP in reporting mode where appropriate and prove the relevant form, consent, search and embed journeys before enforcing. Verify response headers on representative page types. |
| Admin hardening report | Reuse effective Core configuration and existing evidence. Separate local checks from source, hosting or operator evidence. A missing observation never passes, and the module never changes configuration. |

## Observed during fleet intake

- Live release receipts provided exact source commits for both pilots. GitLab's default
  branch alone would have selected the wrong source. One pilot already had a `main` ref
  while its GitLab default remained `master`; the other had a `master` tip different from
  the deployed receipt. Compare both refs and the live SHA before proposing cutover.
- Local pilot checkouts held unrelated modifications and stopped DDEV projects. Preserve
  those worktrees and use an isolated checkout and independently verified DDEV identity.
  A successful checkout does not establish a restored database or eligible staging target.
- Earlier rollout notes disagreed about Linkchecker deployment. Check live and staging
  separately. The protected package registry exposed compatible Powermail Cleaner releases
  that the public listing did not establish. Solely resolving the package still leaves fork
  compatibility and effective deletion behavior unverified.
- The passkey documentation resolved the conflict between a registration requirement
  and routine password fallback. Include recovery semantics in the intake decision before
  scheduling enforcement.

## Observed in the first implementation pass

- The deployed revisions were the right starting point for inspection. One live SHA was an
  ancestor of the default branch and the other was ahead of both divergent branch tips. Record
  the left and right commit counts and inspect unique changes. Confirm the configured release
  base currently matches the live receipt before preparing a deployment.
- A second DDEV service override shadowed the main DDEV context in one checkout. The other
  checkout used exact context comparisons underneath site URLs and editor preview links.
  Removing the duplicate and updating dependent conditions gave both isolated projects
  `Development/DDEV`. Verify context and behavior at runtime. Stage only intended files
  because DDEV may rewrite tracked scaffolding and generate checkout-specific certificates.
- Updating an exact, known monitoring bundle worked on both pilots. Compare the full owned
  file set and preserve a site-customized bundle. In a synthetic database, a browser proved the
  security report rendered for an admin and rejected the editor and anonymous sessions. The
  first editor fixture had no module rights, which caused a Core error instead of a normal
  access-denial redirect. Give the test editor one ordinary module so the test exercises
  the real denial path. Keep fixture credentials in the isolated runtime and use approved,
  representative data for visitor and editor journeys.
- A private registry returned 401 while Composer still completed the targeted update with
  cached metadata. A successful cached install establishes reproducibility only from that
  cache. A clean authenticated resolution is separate evidence. Composer also exited zero
  after skipping an existing patch. Reapply patches from a fresh vendor tree and check the
  affected files. Generate a patch against the exact locked package when context has drifted.
  A mirrored Composer path package can keep the same lock reference after only source files
  change. Compare the installed files with the candidate and reinstall the locked package or
  rebuild vendor before accepting the run. Recheck the project lock after editing a patch
  declaration and the patch lock after editing patch content.
- A real scrape found an exporter crash when Scheduler had no run history. Test the
  missing-data case with a fixture credential and verify rejection without the credential.
  Omit an unknown run type instead of assigning it a value that represents a real run.
  Verify Extension Manager serves patched icon files. It renders them via an image element
  that needs a standalone color fallback.
- A release hook still expected older vendor metadata although the package versions matched
  the live lock. Composer validation and a working DDEV backend did not run this hook.
  Qualify the exact release hooks against the candidate vendor tree before staging. Review
  unreleased branch changes for an existing fix. When the metadata fix is independent,
  carry it forward without changing unrelated locked packages.
- An HTTP 401 on the staging receipt still permits verification over an existing authorized,
  host-key-verified SSH connection. Read the receipt from the active release and compare it
  to live. Verify separate database and fileadmin identities and the effective staging mail
  transport. A source-text search for the mail setting is weaker than the effective configuration.
  Report only the result or digests, without credentials or raw database names.
- Read the actual target project's CI rules before publishing a staging candidate. An existing
  protected branch pattern may already admit it. Use a new ref pointing to the tested commit,
  confirm GitLab classifies it as protected, and verify whether a normal push can deploy.
  In the signed-in Update staging dialog, Re-check staging uses the configured source and
  does not select an arbitrary candidate. Independent staging requires that its pinned
  source already matches the served staging installation. The ordinary reviewed-repair
  workflow accepts a narrow Composer/patch diff. For a broader source change on the same
  locked Core, use [Stage reviewed commit](#stage-a-reviewed-commit).

Keep the implementation outcome separate from this intake evidence. Report what passed,
failed or is unverified for each environment, with the source revision, commands and release
receipts. Add only evidence-backed lessons after staging or release. A successful pilot never
marks the remaining sites complete.

Sources: [Netresearch passkey enforcement](https://docs.typo3.org/p/netresearch/nr-passkeys-be/main/en-us/Administration/Enforcement.html),
[TYPO3 application context](https://docs.typo3.org/m/typo3/reference-coreapi/14.3/en-us/ApiOverview/RequestLifeCycle/Bootstrapping.html).
