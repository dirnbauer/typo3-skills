<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: Lufox Digital GmbH -->

# SonarCloud Integration

> Enterprise-grade continuous code quality and security analysis platform

## Overview

SonarCloud is the cloud-hosted version of SonarQube, providing:
- **Static code analysis** with 5,000+ rules across 30+ languages
- **Security vulnerability detection** (OWASP Top 10, CWE, SANS Top 25)
- **Code smell and maintainability tracking**
- **Test coverage visualization**
- **Quality gates** for automated enforcement
- **PR decoration** for immediate feedback

## Pricing

| Tier | Cost | Scope |
|------|------|-------|
| **Free** | $0 | Unlimited public repos, full features |
| **Team** | From $14/mo | Private repos, based on LOC |
| **Enterprise** | Custom | Advanced features, SSO, support |

**Key**: Free tier provides **full enterprise features** for open-source projects.

## Enterprise Value

### Security Analysis

SonarCloud detects:
- SQL injection, XSS, command injection
- Insecure cryptography and hashing
- Authentication/authorization flaws
- Sensitive data exposure
- Security misconfigurations
- Known vulnerable dependencies

### Compliance Support

Aligns with:
- **OWASP Top 10** - Web application security
- **CWE/SANS Top 25** - Most dangerous software weaknesses
- **PCI DSS** - Payment card security
- **HIPAA** - Healthcare data protection

### Quality Metrics

| Metric | Description | Enterprise Relevance |
|--------|-------------|---------------------|
| Reliability | Bug count and severity | System stability |
| Security | Vulnerabilities and hotspots | Risk management |
| Maintainability | Code smells and tech debt | Long-term costs |
| Coverage | Test coverage percentage | Quality assurance |
| Duplications | Code duplication percentage | Maintainability |

## Setup

### 1. Connect Repository

1. Go to [sonarcloud.io](https://sonarcloud.io)
2. Sign in with GitHub/GitLab/Bitbucket
3. Create organization (matches your GitHub org)
4. Import repository

### 2. Generate Token

1. Account → Security → Generate Token
2. Save as `SONAR_TOKEN` repository secret

A token from Account → Security is a personal user token: CI runs as that
person, and the token stops working when the person loses access or revokes
it. Scoped Organization Tokens (prefix `sqco_`) belong to the organization
instead, but SonarQube Cloud offers them only on the Team and Enterprise
plans, and only an organization admin can create them. On the free plan a
personal token is the only option; record whose it is next to the secret.

### When a project stops getting analyses

The project page shows the date of the last analysis
(`api/project_analyses/search?project=<key>&ps=1`, readable without a token
for a public project). If it is weeks old while the repository has commits,
check two things before anything else:

1. **Is there still a scan?** A CI workflow that calls the scanner, or
   Automatic Analysis switched on. Replacing CI files from a template removes
   a per-repository Sonar job without any check failing: the last analysis
   simply stops. `git log -S sonar -- .github/workflows/` finds the commit
   that removed it.
2. **Is the token valid?** A scanner run with an invalid or revoked token ends
   early with `Failed to query JRE metadata: GET https://api.sonarcloud.io/analysis/jres?... failed with HTTP 403 Forbidden`.
   GitHub shows when a secret was last set, not whether its value still
   works. A repository secret overrides an organization secret of the same
   name, so read the repository one first
   (`gh api repos/OWNER/REPO/actions/secrets/SONAR_TOKEN --jq .updated_at`),
   then the organization one
   (`gh api orgs/ORG/actions/secrets/SONAR_TOKEN --jq .updated_at`). A token
   you hold can be checked with `api/authentication/validate`.

Seen on `netresearch/t3x-rte_ckeditor_image`: a template adoption on
2026-06-16 removed the inline Sonar job, the last analysis dated from
2026-06-18, and once the job was back the organization secret from 2026-05-02
answered 403. A new token restored the analysis.

### 3. Add Configuration

Create `sonar-project.properties` in repository root:

```properties
sonar.projectKey=org_repo-name
sonar.organization=your-org

# Source configuration
sonar.sources=src,Classes
sonar.tests=tests,Tests
sonar.exclusions=**/vendor/**,**/node_modules/**,**/*.min.js

# Language-specific
sonar.php.coverage.reportPaths=coverage.xml
sonar.php.phpstan.reportPaths=phpstan-report.json
sonar.javascript.lcov.reportPaths=coverage/lcov.info
sonar.go.coverage.reportPaths=coverage.out

# Quality settings
sonar.qualitygate.wait=true
```

**SonarCloud Automatic Analysis ignores `sonar-project.properties`.** That file
is read by scanner-based analysis (CI workflows, local SonarScanner runs) —
but repos on **Automatic Analysis** (the default when no scan workflow exists;
the check appears as "SonarCloud Code Analysis") read
**`.sonarcloud.properties`** instead, which supports a reduced key set (`sonar.sources`, `sonar.tests`,
`sonar.exclusions`, `sonar.test.exclusions`, `sonar.inclusions`,
`sonar.test.inclusions`). An exclusion added to `sonar-project.properties`
under Automatic Analysis silently does nothing — e.g. a `fixtures/**` exclusion
that never took effect and kept flagging synthetic test fixtures for a missing
`composer.lock` (`text:S8567`). Keep both files in sync when a repo might
switch modes.

### 4. GitHub Actions Workflow

```yaml
name: SonarCloud

on:
  push:
    branches: [main]
  pull_request:
    types: [opened, synchronize, reopened]

jobs:
  sonarcloud:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0  # Full history for accurate blame

      - name: Run tests with coverage
        run: |
          # PHP example
          vendor/bin/phpunit --coverage-clover coverage.xml
          # Or Go example
          # go test -coverprofile=coverage.out ./...

      - name: SonarCloud Scan
        uses: SonarSource/sonarcloud-github-action@master
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```

## Quality Gates

### Default "Sonar Way" Gate

| Condition | Threshold | Applies To |
|-----------|-----------|------------|
| New bugs | 0 | New code |
| New vulnerabilities | 0 | New code |
| New security hotspots reviewed | 100% | New code |
| New code coverage | ≥80% | New code |
| New duplicated lines | ≤3% | New code |
| Maintainability rating | A | New code |
| Reliability rating | A | New code |
| Security rating | A | New code |

### Enterprise Custom Gate

For stricter enterprise requirements:

```
Conditions on New Code:
- Coverage ≥ 90%
- Duplicated Lines ≤ 1%
- Maintainability Rating = A
- Reliability Rating = A
- Security Rating = A
- Security Hotspots Reviewed = 100%
- New Bugs = 0
- New Vulnerabilities = 0
- New Code Smells ≤ 5

Conditions on Overall Code:
- Coverage ≥ 80%
- Duplicated Lines ≤ 3%
- Technical Debt Ratio ≤ 5%
```

## PR Decoration

SonarCloud automatically comments on PRs:

```
┌────────────────────────────────────────────────────┐
│ Quality Gate passed                                │
├────────────────────────────────────────────────────┤
│ Coverage: 87.3% (+2.1%)                           │
│                                                    │
│ 0 Bugs (0 new)                                    │
│ 0 Vulnerabilities (0 new)                         │
│ 2 Security Hotspots (1 to review)                 │
│ 5 Code Smells (2 new)                             │
│ 0.5% Duplication (0.0% new)                       │
└────────────────────────────────────────────────────┘
```

## Security Hotspots

Security-sensitive code requiring manual review:

| Category | Examples |
|----------|----------|
| **Authentication** | Password handling, session management |
| **Cryptography** | Encryption, hashing, random number generation |
| **Injection** | SQL, command, LDAP injection risks |
| **File handling** | Path traversal, file uploads |
| **Networking** | HTTP requests, SSL/TLS configuration |

### Hotspot Review Workflow

1. SonarCloud flags security-sensitive code
2. Developer reviews in SonarCloud UI
3. Mark as **Safe**, **Fixed**, or **To Review**
4. Document rationale for **Safe** decisions

## Operational Patterns

Day-to-day workflows for triaging issues, wiring CI, and keeping the project list clean. Token lives in env (`$SONAR_TOKEN`), passed as `Authorization: Bearer $SONAR_TOKEN` (Basic-auth `-u "$SONAR_TOKEN:"` also works, but Bearer keeps secrets out of the URL credential slot and avoids tripping secret-scanners on `-u` patterns).

### Detector quirks: fix for the analyzer you have, not the rule title

Two closed-source-analyzer behaviors verified in a live remediation
(2026-08-03, 4 CI round-trips — read this before iterating blind):

- **`githubactions:S8544`** ("dependencies without locking resolved versions")
  flags **every** `uv run --with <tool>` execution of an ad-hoc tool, no matter
  how it is pinned — plain, quoted pin (`--with 'bandit==1.9.4'`), unquoted
  pin, and `--with-requirements <hash-locked file>` were all rejected. The form
  it accepts is the canonical hash-checked pip install into a venv:

  ```bash
  python3 -m venv "$RUNNER_TEMP/tool-env"
  "$RUNNER_TEMP/tool-env/bin/pip" install --require-hashes --only-binary :all: \
    -r requirements/tool.txt   # compiled with: uv pip compile --universal --generate-hashes
  "$RUNNER_TEMP/tool-env/bin/tool" ...
  ```

  (`--only-binary :all:` also satisfies the sibling `S8541` no-sdist-scripts
  rule.) `uv run --with pkg python3 -c ...` where the *executed* binary is not
  the fetched package was not flagged — but relying on that blind spot games
  the rule instead of satisfying it.
- **`python:S5850` vs `python:S6395` can contradict each other on one regex.**
  S5850 demands explicit grouping for an anchored alternation inside a
  lookahead (`(?=^key:|\Z)`); adding the group (`(?=(?:^key:)|\Z)`) then trips
  S6395 "unwrap this unnecessarily grouped subpattern". Don't ping-pong:
  restructure so the alternation disappears — e.g. capture greedily to end of
  input and truncate at the boundary with a second, simple regex in code.
  Verify byte-identical behavior against samples before shipping.

Three more, from a 56-alert remediation (2026-10-28):

- **`shell:S6506`** ("HTTPS should be enforced on HTTP clients following
  redirects") is satisfied by `curl --proto '=https'` alone. `--proto`
  already restricts every redirect hop: with curl 8.18.0, an https→http
  redirect stopped at the 302 with `--proto '=https'`, exactly as with
  `--proto-redir '=https'` added. Adding the second flag doubles the
  `'=https'` literal, and a script with two such calls then trips
  `shell:S1192` (duplicated literal). Where one file has three or more calls,
  name the flag once (`CURL_HTTPS_ONLY=(--proto '=https')`, then
  `curl "${CURL_HTTPS_ONLY[@]}" …`).
- **`pythonsecurity:S2083` / `S6549` do not count a regex `fullmatch` as
  validation.** A value checked with `re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", v)`
  before it enters a path keeps the finding open after the fix. Read the
  flow (`api/issues/search?issues=<key>&additionalFields=_all` →
  `.flows[].locations`), confirm the guard sits between source and sink on
  the merged code, then mark the issue a false positive with the guard's file
  and line in the comment. Do not contort the code to a form the engine
  models.
- **A PR decoration's "new issues" count can include old issues in touched
  files.** A PR that changed six lines of a shell script was reported with 65
  new `shell:S7688` issues, all created months earlier on lines the PR did
  not touch, while `api/qualitygates/project_status?pullRequest=<n>` was OK.
  Before treating the count as introduced, compare each issue's
  `creationDate` and `line` with the PR's changed hunks
  (`git diff -U0 "origin/$BASE...HEAD" -- <file>`, with `BASE` from
  `gh pr view <n> --json baseRefName --jq .baseRefName`).

A fix that follows a rule's own remediation hint is still unverified until
the analyzer says so. Push it, wait for the pull request analysis, and read the
result back before calling it fixed. A finding the PR introduced is read from
the PR's new issues
(`api/issues/search?componentKeys=$PROJECT&pullRequest=<n>&rules=<rule>`); a
finding that already exists on the target branch never appears there, so read
it on that branch after its next analysis
(`api/issues/search?componentKeys=$PROJECT&branch=<branch>&rules=<rule>`); a
security hotspot is not an issue at all and is read from
`api/hotspots/search?projectKey=$PROJECT&pullRequest=<n>` or the Security
Hotspots view. A plausible fix can leave the finding open, trip a different rule, or
break behavior the rule does not model. Two cases to read back that way:

- **`php:S2003`** ("use `require_once` instead of `require`") breaks a file
  that *returns* a value, such as a config array. `require_once` returns the
  array on the first inclusion and `true` on every later one in the same
  request (PHP 8.5), so a second caller gets `true` instead of its config.
  Keep `require` there and mark the issue won't fix with that reason.
- **`S5443`** (publicly writable directories) is raised on a `/tmp` path
  literal, also where the path is harmless. Replace the literal with the
  platform's temp API and a securely created file or directory
  (`tempnam(sys_get_temp_dir(), ...)`, `tempfile.mkstemp()`,
  `fs.mkdtempSync(path.join(os.tmpdir(), 'app-'))` with `node:fs` and
  `node:path`), or review the hotspot with the reason the path is safe, and
  confirm in the next analysis that the hotspot is gone or reviewed.

### Quality Gate vs Annotations vs Required Check

These three concepts are independent — confusing them leads to wrong merge decisions:

- **Quality Gate** (e.g. *0% Coverage on New Code*) — contributes to the `SonarCloud Code Analysis` check status (pass/fail)
- **Two check contexts, and the names invite the wrong reading** — `SonarCloud Code Analysis` is the quality gate; the plain `SonarCloud` context is the code-scanning feed and its title counts alerts ("1 new alert including 1 medium severity security vulnerability"). A green `SonarCloud` beside a red `SonarCloud Code Analysis` means the gate failed, not the scan. Read `.output.title` of each check-run rather than the context name: `gh api repos/OWNER/REPO/commits/$SHA/check-runs --jq '.check_runs[] | "\(.name) | \(.conclusion) | \(.output.title)"'`
- **Annotations** — individual issues flagged on PR-touched lines, shown inline; do **not** affect the QG by themselves
- **Required check** — repository ruleset entry (`gh api repos/OWNER/REPO/rulesets/$ID`); only required checks block merge

A PR can sit at `mergeStateStatus: UNSTABLE` (advisory checks failing, still mergeable) versus `BLOCKED` (a required check failing, not mergeable). Verify which checks actually gate merges:

```bash
# Which checks are required to merge?
gh api repos/OWNER/REPO/rulesets --jq '.[] | select(.name == "default") | .id' \
  | xargs -I{} gh api repos/OWNER/REPO/rulesets/{} \
      --jq '.rules[] | select(.type=="required_status_checks") | .parameters.required_status_checks[].context'
# Is "SonarCloud Code Analysis" in the output? Usually NOT — it is advisory.
```

Refactor-PR gotcha: *0% Coverage on New Code* is **structurally unfixable** when the refactored file cannot be loaded by the test runner (e.g. a JS module with CKEditor top-level imports under vitest). Treat the QG fail as advisory rather than chasing coverage on untestable code.

### Bulk Issue Transitions via API

**An issue raised on a pull request is invisible without `pullRequest=<n>`.** Every call below — `search`, `do_transition`, `add_comment` — answers for the main branch by default, so a PR finding comes back as "no such issue" and the analysis looks clean while the gate is red. Same trap one layer up on the GitHub side: `repos/OWNER/REPO/code-scanning/alerts` without `ref=refs/pull/<n>/head` lists only the alerts on `main`.

```bash
# the issues Sonar raised on PR 106, not the ones on main
curl -s -H "Authorization: Bearer $SONAR_TOKEN" \
  "https://sonarcloud.io/api/issues/search?componentKeys=$PROJECT&pullRequest=106&statuses=OPEN,CONFIRMED"
gh api "repos/OWNER/REPO/code-scanning/alerts?ref=refs/pull/106/head&state=open"
```

**Marking re-opens the gate without a new analysis, and the mark survives the next one.** SonarCloud re-evaluates the quality gate on the transition, so the `SonarCloud Code Analysis` check flips to pass within a minute — no push, no re-run. Pushing afterwards re-analyses the PR and the issue stays resolved as long as the code at that location is unchanged. Do not push an empty commit to "refresh" the gate.

**A refactor can mint new issue keys, and the mark does not follow them.** The mark binds to the issue key. Tracking across analyses survives shifted lines, but a refactor that moves flagged lines into a new function can make the next analysis raise the same finding under new keys: the accepted status stays with the old keys, and the gate goes red again. On a PR that both refactors and carries intentional findings, land the final code shape first, then mark whatever the fresh analysis reports. Re-query `api/issues/search?...&pullRequest=<n>&resolved=false` after every push that touches the flagged files — a gate that passed can re-redden without any new finding.

Single transition (issues):

```bash
curl -s -H "Authorization: Bearer $SONAR_TOKEN" -X POST \
  "https://sonarcloud.io/api/issues/do_transition" \
  --data-urlencode "issue=$KEY" \
  --data-urlencode "transition=wontfix" \
  --data-urlencode "pullRequest=106"      # omit for a main-branch issue
```

The response carries the new state — read it back rather than trusting the 200: `.issue.issueStatus` answers `FALSE_POSITIVE` or `ACCEPTED`.

Add a comment (separate call — `do_transition` does not accept `comment`):

```bash
curl -s -H "Authorization: Bearer $SONAR_TOKEN" -X POST \
  "https://sonarcloud.io/api/issues/add_comment" \
  --data-urlencode "issue=$KEY" \
  --data-urlencode "text=Reason: ..." \
  --data-urlencode "pullRequest=106"      # omit for a main-branch issue
```

Available issue transitions: `falsepositive`, `wontfix`, `confirm`, `unconfirm`, `resolve`, `reopen`; SonarQube Cloud also offers `accept` (status `ACCEPTED`). Read the transitions an issue allows instead of guessing: `api/issues/search?issues=<key>&additionalFields=transitions`, plus `&pullRequest=<n>` for an issue found only on a pull request. Hotspots use a different endpoint:

```bash
curl -s -H "Authorization: Bearer $SONAR_TOKEN" -X POST \
  "https://sonarcloud.io/api/hotspots/change_status" \
  --data-urlencode "hotspot=$KEY" \
  --data-urlencode "status=REVIEWED" \
  --data-urlencode "resolution=SAFE" \
  --data-urlencode "pullRequest=106"      # omit for a main-branch hotspot
```

Bulk fetch issue keys for a rule (append `&pullRequest=106` on a pull request, or this lists the main-branch issues):

```bash
curl -s "https://sonarcloud.io/api/issues/search?componentKeys=$PROJECT&rules=$RULE&issueStatuses=OPEN,CONFIRMED&ps=500" \
  | jq -r '.issues[].key'
```

Sequential loops (one transition + one comment per issue) handle ~120 calls without rate-limit pushback — no client-side throttling needed for typical batch sizes.

### Hotspot Triage — Common False-Positive Classes

Patterns that appear repeatedly and can be marked Safe / False Positive without code changes:

| Rule | Pattern | Decision |
|------|---------|----------|
| `php:S4790` "weak hash" | `substr(md5($url), 0, N)` for cache keys / temp filenames | **Safe** — not crypto, just an identifier |
| `php:S1313` "hardcoded IP" | `'169.254.169.254'` (AWS IMDS) in an SSRF deny-list | **False Positive** — the literal IS the security control |
| `javascript:S3516` "always returns same value" | Returning the same `Promise` object across error and success paths | **False Positive** — Sonar does not model Promise resolution as state change |

Triage flow: read the use-site once, decide, apply via API with an explanatory comment so future reviewers see the rationale.

### Domain-Specific False-Positive Classes

**CKEditor 5 view elements (`javascript:S7761`)** — `getAttribute('data-*')` inside CKE5 upcast/downcast converter callbacks operates on **view elements**, not DOM elements. View elements expose `getAttribute(key)` mirroring the DOM API by name only — they read from an internal attribute map and have **no `.dataset` property**. Refactoring to `.dataset.foo` silently returns `undefined` and drops every `data-*` attribute on upcast. Identify via sibling calls in the same callback: `consumable.consume(viewElement, ...)`, `child.is('element', 'img')`, `figureElement.getChildren()`. Mark all such instances won't-fix in bulk.

**TYPO3 framework signatures (`php:S1172` "unused parameter")** — required by TYPO3 contracts even when params are unused; mark won't-fix, do **not** drop:

- `#[AsAllowedCallable]` methods: `(?string $content, array $conf, ServerRequestInterface $request)` — TypoScript USER callback contract
- DataHandler hooks, e.g. `processDatamap_postProcessFieldArray(string $status, string $table, string $id, array &$fieldArray, DataHandler &$dataHandler)`
- Other documented hook signatures from TYPO3 core

Private methods with unused params are real cleanup — drop the params and update callers (in-file only since they are private).

### Project Hygiene — Archived Repositories

SonarCloud does not auto-prune projects when their GitHub repo is archived. Cross-reference and bulk-delete:

```bash
# All Sonar projects in the org
curl -s "https://sonarcloud.io/api/components/search_projects?organization=$ORG&ps=500" \
  | jq -r '.components[].name' | sort > /tmp/sonar.txt

# All archived GitHub repos (paginate as needed)
gh api "orgs/$ORG/repos?type=all&per_page=100&page=1" \
  --jq '.[] | select(.archived) | .name' \
  | sort > /tmp/archived.txt

# Delete each archived-but-still-in-Sonar project; expect HTTP 204 per delete
comm -12 /tmp/sonar.txt /tmp/archived.txt \
  | while read -r repo; do
      curl -s -H "Authorization: Bearer $SONAR_TOKEN" -X POST \
        "https://sonarcloud.io/api/projects/delete?project=${ORG}_${repo}" \
        -w "$repo: %{http_code}\n"
    done
```

Real-world result on the `netresearch` org (2026-05): 270 → 198 projects after pruning 72 archived entries.

### CI Wiring Gotchas

**Language-agnostic shared workflows cannot carry coverage.** A reusable workflow such as `org/.github/.github/workflows/sonarqube.yml` is intentionally generic — checkout + scan only, no test step. Repos that want coverage must inline the scan in their own workflow:

```yaml
sonarqube:
  steps:
    - uses: actions/checkout@v4
      with:
        fetch-depth: 0
    - name: Setup runtime + run tests with coverage
      run: |
        # PHP example
        vendor/bin/phpunit --coverage-clover .Build/logs/clover-unit.xml
        # JS example
        npm ci --ignore-scripts && npm run test:coverage
    - uses: SonarSource/sonarqube-scan-action@59db25f34e16620e48ab4bb9e4a5dce155cb5432  # v8.0.0 — pin to 40-char SHA, comment with version; or use sonarcloud-github-action
```

Wire the resulting reports in `sonar-project.properties`:

```properties
sonar.php.coverage.reportPaths=.Build/logs/clover-unit.xml
sonar.javascript.lcov.reportPaths=Tests/JavaScript/coverage/lcov.info
```

**Vitest cross-directory coverage requires `allowExternal`.** Production code at `../../Resources/...` from `Tests/JavaScript/` produces an empty `lcov.info` despite tests passing, because v8 silently drops files outside the workspace boundary regardless of include globs:

```js
// vitest.config.js
export default {
  test: {
    coverage: {
      provider: 'v8',
      allowExternal: true,            // required for cross-dir source under test
      include: ['../../Resources/Public/JavaScript/**'],
      reportsDirectory: './coverage',
      reporter: ['lcov', 'text'],
    },
  },
}
```

**Test fixtures duplicating production trigger CPD false positives.** When test files mirror inline production callbacks (e.g. CKE5 upcast/downcast lambdas that cannot be imported in isolation), Sonar's CPD flags the mirrors as duplication. Mitigate with a targeted exclusion:

```properties
sonar.cpd.exclusions=Tests/JavaScript/tests/**
```

This is a legitimate exclusion — the duplication is a testing-pattern necessity, not maintenance debt.

## Integration with Existing Tools

### PHPStan Integration

Export PHPStan results to SonarCloud:

```bash
vendor/bin/phpstan analyze --error-format=json > phpstan-report.json
```

```properties
# sonar-project.properties
sonar.php.phpstan.reportPaths=phpstan-report.json
```

### ESLint Integration

```bash
npx eslint --format json --output-file eslint-report.json .
```

```properties
sonar.eslint.reportPaths=eslint-report.json
```

### Coverage Integration

| Language | Coverage Tool | Property |
|----------|--------------|----------|
| PHP | PHPUnit | `sonar.php.coverage.reportPaths` |
| JavaScript | Istanbul/NYC | `sonar.javascript.lcov.reportPaths` |
| Go | go test | `sonar.go.coverage.reportPaths` |
| Python | Coverage.py | `sonar.python.coverage.reportPaths` |
| Java | JaCoCo | `sonar.coverage.jacoco.xmlReportPaths` |

## Badges

Add to README for visibility:

```markdown
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=org_repo&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=org_repo)
[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=org_repo&metric=coverage)](https://sonarcloud.io/summary/new_code?id=org_repo)
[![Security Rating](https://sonarcloud.io/api/project_badges/measure?project=org_repo&metric=security_rating)](https://sonarcloud.io/summary/new_code?id=org_repo)
[![Maintainability Rating](https://sonarcloud.io/api/project_badges/measure?project=org_repo&metric=sqale_rating)](https://sonarcloud.io/summary/new_code?id=org_repo)
[![Reliability Rating](https://sonarcloud.io/api/project_badges/measure?project=org_repo&metric=reliability_rating)](https://sonarcloud.io/summary/new_code?id=org_repo)
```

## OpenSSF Badge Alignment

SonarCloud helps satisfy OpenSSF Best Practices criteria:

| Criterion | SonarCloud Feature |
|-----------|-------------------|
| `static_analysis` | ✅ Core feature |
| `static_analysis_fixed` | ✅ Quality Gate enforcement |
| `dynamic_analysis` | ⚠️ Partial (security hotspots) |
| `test_statement_coverage80` | ✅ Coverage tracking |
| `test_branch_coverage80` | ✅ Branch coverage (Gold) |
| `warnings_fixed` | ✅ Code smell tracking |

## Enterprise Best Practices

### 1. Baseline for Legacy Code

For existing projects with technical debt:

```properties
# Focus quality gate on new code only
sonar.leak.period=previous_version
```

### 2. Branch Analysis

```properties
# Analyze feature branches
sonar.branch.name=${BRANCH_NAME}
sonar.branch.target=main
```

### 3. Monorepo Support

```properties
# Multiple projects in one repo
sonar.projectKey=org_monorepo_service-a
sonar.projectBaseDir=services/service-a
```

### 4. Pull Request Analysis

```yaml
# Only analyze PRs to main/develop
on:
  pull_request:
    branches: [main, develop]
```

### 5. Scheduled Full Analysis

```yaml
# Weekly full analysis
on:
  schedule:
    - cron: '0 2 * * 0'  # Sunday 2 AM
```

## Comparison with Alternatives

| Feature | SonarCloud | CodeClimate | Codacy | GitHub CodeQL |
|---------|------------|-------------|--------|---------------|
| Free for OSS | ✅ Full | ✅ Full | ⚠️ Limited | ✅ Full |
| Security rules | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| PHP support | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| Coverage | ✅ | ✅ | ✅ | ❌ |
| Quality gates | ✅ | ✅ | ✅ | ❌ |
| PR decoration | ✅ | ✅ | ✅ | ✅ |
| Self-hosted | SonarQube | ❌ | ❌ | ✅ |

## Resources

- [SonarCloud Documentation](https://docs.sonarcloud.io/)
- [Security Rules](https://rules.sonarsource.com/)
- [Quality Gates](https://docs.sonarcloud.io/improving/quality-gates/)
- [GitHub Actions Integration](https://docs.sonarcloud.io/advanced-setup/ci-based-analysis/github-actions-for-sonarcloud/)
- [SonarQube (Self-hosted)](https://www.sonarqube.org/)
