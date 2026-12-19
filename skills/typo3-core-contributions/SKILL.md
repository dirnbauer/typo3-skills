---
# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: Lufox Digital GmbH
name: typo3-core-contributions
description: "Use when contributing to TYPO3 Core — Forge issues, Gerrit patches, cherry-picks, CI debugging — or when working on **git.typo3.org**, the t3o site GitLab (`services/t3o-sites/**`: extensions.typo3.org/ter, common/t3olayout, anubis): merge requests, issues, work items, labels, pipelines. Also use it to report a vulnerability in TYPO3 or a TYPO3 extension to the TYPO3 Security Team (security.txt). Core `main` is v15-in-progress (PHP 8.4/8.5); v14.3 LTS fixes land on branch `14.3` via cherry-pick. Triggers on: forge.typo3.org, review.typo3.org, git.typo3.org, t3o-sites, core patch, Gerrit review, TYPO3 Core contribution, TER website, t3olayout, security report, vulnerability report, security@typo3.org, TYPO3-EXT-SA."
compatibility: "Requires uv (runs the Python scripts on Python 3.11 or later), git, ssh, curl, jq; GNU timeout for verify-prerequisites.sh and setup-typo3-coredev.sh; DDEV and Docker for setup-typo3-coredev.sh."
---

# TYPO3 Core Contributions

## When to Use — route by host

`review.typo3.org` (Gerrit), `forge.typo3.org` (Redmine), `git.typo3.org/typo3/CI/cms` (CI logs) are **Core**: Forge issues, patches, review, commit format, cherry-picks, rebasing — everything below. `git.typo3.org/services/t3o-sites/**` is plain GitLab for the t3o **sites**: no Gerrit, `refs/for/main` means nothing. Read `references/t3o-gitlab-workflow.md` first. A **vulnerability report** goes to the TYPO3 Security Team by e-mail, never into Gerrit, Forge or GitLab: read `references/security-report.md` before building anything.

## Prerequisites

Run `${CLAUDE_SKILL_DIR}/scripts/verify-prerequisites.sh`: TYPO3.org account, Gerrit SSH (`ssh -p 29418 <user>@review.typo3.org`), Git email matching Gerrit.

## Workflow

1. **Setup**: `${CLAUDE_SKILL_DIR}/scripts/setup-typo3-coredev.sh`
2. **Branch**: `git checkout -b feature/<issue>-description`
3. **Analyze**: root cause, reproduction, affected versions first
4. **Develop**: fix + tests, validate with typo3-conformance-skill. Prove each test fails without the fix — `references/proving-a-test.md`
5. **Commit**: format below, `Resolves: #<issue>` + `Releases:`
6. **Push**: `git push origin HEAD:refs/for/main%wip` — a plain push is **not** WIP; reviewers vote and amending outdates their votes
7. **CI**: wait for all jobs, read the actual logs at `git.typo3.org/typo3/CI/cms/-/jobs/<id>`, fix ALL failures in one amend+push
8. **Ready**: Gerrit UI "Start Review", or `git push origin HEAD:refs/for/main%ready` with a new patch set — pushing the commit Gerrit already has is rejected with "(no new changes)"
9. **Review**: amend, preserve Change-Id. Fetch the reviewer's patchset first: `git fetch origin refs/changes/XX/NNNNN/N && git reset --soft FETCH_HEAD`
10. **Update**: `git commit --amend && git push origin HEAD:refs/for/main`

## Commit Format

```
[TYPE] Subject (imperative mood, max 52 chars)

How and why (not what). Wrap at 72 chars.

Resolves: #12345
Releases: main, 13.4, 12.4
```

`[BUGFIX]` `[FEATURE]` (main only) `[TASK]` `[DOCS]` `[SECURITY]`; breaking: `[!!!]`, `Releases: main` only. Every commit MUST carry `Resolves:`, not `Related:`. No `Signed-off-by:` (no `git commit -s`) and no `Assisted-by:`/`Co-authored-by:` — the Core `AGENTS.md` forbids both; see `references/commit-message-format.md`.

## CI Debugging

Read ALL failing job logs, never guess; fix everything in one patchset. Locally:

```bash
./Build/Scripts/runTests.sh -s unit && ./Build/Scripts/runTests.sh -s functional
./Build/Scripts/cglFixMyCommit.sh && ./Build/Scripts/runTests.sh -s phpstan
```

## Key Operations

| Task | Command |
|------|---------|
| Push to Gerrit | `git push origin HEAD:refs/for/main%wip` |
| Mark ready | Gerrit UI "Start Review", or `git push origin HEAD:refs/for/main%ready` on a new patch set |
| Rebase | `git fetch origin && git rebase origin/main` |
| Cherry-pick patch | `git fetch origin refs/changes/XX/NNNNN/N && git cherry-pick FETCH_HEAD` |
| Review another's change | findings as `comments` (file + line, or `/PATCHSET_LEVEL`) with `unresolved: true`, never `message` alone; `references/gerrit-workflow.md` § Reviewing Someone Else's Change |
| Install hook | `cp Build/git-hooks/commit-msg .git/hooks/ && chmod +x .git/hooks/commit-msg` |
| Fix email mismatch | `GIT_COMMITTER_EMAIL="registered@email" git commit --amend --no-edit` |
| Forge API | `${CLAUDE_SKILL_DIR}/scripts/create-forge-issue.sh`, `references/forge-api.md` |
| t3o GitLab | `PY=$(env -u VIRTUAL_ENV -u CONDA_PREFIX uv python find --system --directory "${CLAUDE_SKILL_DIR}" ">=3.11") && env -u VIRTUAL_ENV -u CONDA_PREFIX uv run --python "$PY" "${CLAUDE_SKILL_DIR}/scripts/t3o-gitlab.py" access\|issue\|note\|mr create\|mr update\|mr show\|mr list\|mr discussions\|pipeline status\|pipeline wait\|pipeline failures\|link\|probe` |
| ter gates locally, no Docker | `references/t3o-gitlab-workflow.md` § Reproducing the gates locally (ter) |

## References

| Topic | File |
|-------|------|
| Account setup | `references/account-setup.md` |
| Commit format | `references/commit-message-format.md` |
| Gerrit workflow | `references/gerrit-workflow.md` |
| Review patterns | `references/gerrit-review-patterns.md` |
| Modern patterns | `references/modern-typo3-patterns.md` |
| DDEV setup | `references/ddev-setup-workflow.md` |
| Forge API | `references/forge-api.md` |
| t3o sites on git.typo3.org | `references/t3o-gitlab-workflow.md` |
| Commit hook | `references/commit-msg-hook.md` |
| Proving a test | `references/proving-a-test.md` |
| Reporting a vulnerability | `references/security-report.md` |
| Proving a finding without a site | `references/security-proof-harness.md` |
| Troubleshooting | `references/troubleshooting.md` |
