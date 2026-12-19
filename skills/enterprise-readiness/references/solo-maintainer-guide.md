<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: Lufox Digital GmbH -->

# Solo Maintainer Guide for OpenSSF Badge Certification

> Practical guidance for solo maintainers pursuing Silver and Gold level badges.

## Overview

Many OpenSSF Best Practices Badge criteria assume multi-person teams. This guide helps solo
maintainers understand which criteria apply, which have to be answered Unmet with a justification
(several of them do not accept N/A), and how to implement compensating controls.

## Criteria Assessment Matrix

### Passing Level (68 criteria)

**Good news:** All Passing level criteria can be met by solo maintainers. Focus on:
- Documentation (SECURITY.md, README, LICENSE)
- CI/CD pipeline setup
- Basic security practices

### Silver Level (55 criteria)

| Criterion | Solo Feasibility | Recommendation |
|-----------|------------------|----------------|
| `dco` | ✅ Easy | Sign your own commits |
| `governance` | ✅ Easy | Document decision-making process |
| `bus_factor` | ⚠️ SHOULD | Met needs a second active author; otherwise Unmet with a justification (N/A is not accepted) |
| `access_continuity` | ⚠️ MUST | A second person with access, or keys in a lockbox plus a will (N/A is not accepted) |
| `signed_releases` | ✅ Easy | Use Cosign keyless signing |
| `version_tags_signed` | ✅ Easy | Use GPG or SSH signing |
| `test_statement_coverage80` | ✅ Achievable | Invest in comprehensive tests |
| `automated_integration_testing` | ✅ Achievable | Add integration tests |

### Gold Level (24 criteria)

| Criterion | Solo Feasibility | Recommendation |
|-----------|------------------|----------------|
| `two_person_review` | ❌ Structural blocker | Needs a second human reviewer; compensating controls never make it Met — answer Unmet |
| `security_review` | ❌ Structural blocker | Requires formal external audit within last 5 years |
| `contributors_unassociated` | ⚠️ MUST | Met needs contributors from unassociated organisations; otherwise Unmet (N/A is not accepted) |
| `bus_factor` | ⚠️ MUST | Needs a second active author; N/A is not accepted |
| `require_2FA` | ⚠️ Depends | Enable on personal account |
| `test_statement_coverage90` | ⚠️ Hard | Significant test investment |
| `test_branch_coverage80` | ⚠️ Hard | Advanced coverage analysis |
| `build_reproducible` | ✅ or N/A | N/A for source-distributed libraries (PHP, Python, npm). Must meet for compiled binaries (Go, Rust). |
| `security_review` | ✅ Achievable | Self-audit with methodology |

### OSPS Baseline Level 3

| Criterion | Solo Feasibility | Recommendation |
|-----------|------------------|----------------|
| `OSPS-QA-07.01` | ❌ Structural blocker | Same as `two_person_review` — requires two-person review |
| All other Level 3 | ✅ Achievable | SLSA provenance, signed releases, threat model are all solo-achievable |

**Structural Gold Blockers** (cannot be resolved by a solo maintainer alone):
1. `two_person_review` — needs a second active human reviewer
2. `security_review` — needs a formal external security audit
3. `OSPS-QA-07.01` — same requirement as `two_person_review`

These represent the ceiling for solo maintainer projects (~91% Gold, ~95% Baseline 3).

---

## Compensating Controls

### For `two_person_review`

Since self-approval isn't possible, implement these controls:

```yaml
# .github/workflows/pr-quality.yml
name: PR Quality Gates
on: pull_request

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      # Testing lowers the risk; it does not replace human review, and the answer stays Unmet
      - uses: actions/checkout@v4
      - name: Run full test suite
        run: go test -race -coverprofile=coverage.out ./...

      # Static analysis catches issues
      - name: Security scan
        uses: securego/gosec@master

      - name: CodeQL analysis
        uses: github/codeql-action/analyze@v3

      # PR aging requirement
      - name: Check PR age
        run: |
          CREATED=$(gh pr view ${{ github.event.number }} --json createdAt -q .createdAt)
          AGE_HOURS=$(( ($(date +%s) - $(date -d "$CREATED" +%s)) / 3600 ))
          if [ $AGE_HOURS -lt 24 ]; then
            echo "PR must be at least 24 hours old before merging"
            exit 1
          fi
```

### For `bus_factor`

Document your succession plan:

```markdown
# Succession Plan

## Immediate Access
- GitHub repository: Transfer ownership or add backup admin
- Package registries: Document credentials location (secure)
- Domain/hosting: Document access procedures

## Knowledge Transfer
- All decisions documented in ADRs
- Architecture fully documented
- No tribal knowledge required
- Standard tooling used throughout

## Backup Maintainers
Primary: [Name] <email> (confirmed)
Secondary: Community via GitHub Issues

## Trigger Conditions
- 90 days of inactivity → Warning to community
- 180 days of inactivity → Backup maintainer takes over
```

### For `contributors_unassociated`

Actively encourage external contributions:

```markdown
# In CONTRIBUTING.md

## We Welcome All Contributors!

This project has no organizational restrictions on contributions. We especially
welcome contributions from developers at different organizations to ensure
diverse perspectives in the project's development.

### Good First Issues

We maintain a list of "good first issue" tasks to help new contributors get started.
See: [Good First Issues](https://github.com/org/repo/labels/good%20first%20issue)

### Contribution Recognition

All contributors are recognized in our CONTRIBUTORS.md file and release notes.
```

---

## Self-Audit Process for `security_review`

Solo maintainers can conduct credible security reviews:

### Step 1: Preparation

```bash
# Run all security tools
gosec ./...
go install golang.org/x/vuln/cmd/govulncheck@latest
govulncheck ./...
trivy fs --security-checks vuln,config .
gitleaks detect --source=.
```

### Step 2: Manual Review Checklist

- [ ] Authentication/authorization flows
- [ ] Input validation at boundaries
- [ ] Error handling (no info leakage)
- [ ] Cryptographic usage (if any)
- [ ] Secrets management
- [ ] Logging (no sensitive data)
- [ ] Dependencies (known vulnerabilities)

### Step 3: Document Findings

Use the `SECURITY_AUDIT.md` template to document your review, including:
- Methodology used
- Tools run
- Findings (even if none)
- Remediation actions
- Date and "auditor" (yourself)

### Step 4: Schedule Regular Reviews

```yaml
# .github/workflows/security-review-reminder.yml
name: Security Review Reminder
on:
  schedule:
    - cron: '0 0 1 */6 *'  # Every 6 months

jobs:
  remind:
    runs-on: ubuntu-latest
    steps:
      - name: Create issue
        uses: actions/github-script@v7
        with:
          script: |
            github.rest.issues.create({
              owner: context.repo.owner,
              repo: context.repo.repo,
              title: 'Scheduled Security Review Due',
              body: 'Time for the bi-annual security review. See SECURITY_AUDIT.md template.',
              labels: ['security', 'maintenance']
            })
```

---

## Achievable Goals

### 90% Statement Coverage

While challenging, 90% coverage is achievable for solo maintainers:

1. **Start with critical paths** - Ensure main functionality is fully tested
2. **Test error conditions** - Often missed but easy to add
3. **Use table-driven tests** - Efficient way to cover many cases
4. **Mock external dependencies** - Isolate your code for testing
5. **Review uncovered lines** - Use `go tool cover -html` regularly

### 80% Branch Coverage

Requires more sophisticated testing:

```go
// Table-driven tests covering all branches
func TestProcess(t *testing.T) {
    tests := []struct {
        name    string
        input   string
        wantErr bool
    }{
        {"valid input", "good", false},
        {"empty input", "", true},       // Error branch
        {"invalid chars", "bad!", true}, // Validation branch
        {"too long", strings.Repeat("x", 1000), true}, // Length check
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            err := Process(tt.input)
            if (err != nil) != tt.wantErr {
                t.Errorf("Process() error = %v, wantErr %v", err, tt.wantErr)
            }
        })
    }
}
```

---

## Unmet and N/A Justification Template

`two_person_review`, `contributors_unassociated`, `bus_factor` and `access_continuity` do not accept N/A; answer them Unmet when they are not met. N/A is only for criteria that allow it and genuinely do not apply. Compensating controls belong in the justification, but they do not change the status. Format:

```markdown
## Criterion: [criterion_name]

**Status:** Unmet (or N/A where the criterion allows it)

**Reason:** [One sentence explanation]

**Compensating Controls:**
1. [Control 1]
2. [Control 2]
3. [Control 3]

**Evidence:** [Link to documentation/code demonstrating controls]
```

---

## Timeline Expectations

### Passing Level
- Solo maintainer: 1-2 weeks of focused effort
- Mostly documentation and basic CI/CD setup

### Silver Level
- Solo maintainer: 1-2 months
- Significant testing investment required
- Documentation formalization needed

### Gold Level
- Solo maintainer: 3-6 months (or longer)
- May require community building
- Some criteria may remain Unmet with a justification
- Consider if Gold is necessary for your project

---

## Resources

- [OpenSSF Best Practices Badge](https://www.bestpractices.dev/)
- [Badge Criteria Details](https://www.bestpractices.dev/en/criteria)
- [OpenSSF Scorecard](https://securityscorecards.dev/)
- [Solo Maintainer Support](https://github.com/solo-maintainers)
