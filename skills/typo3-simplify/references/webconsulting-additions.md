# webconsulting Additions for `typo3-simplify`

> Local overlay for the vendored `typo3-simplify` skill. The upstream `SKILL.md` remains
> untouched; this file adds TYPO3 v14 simplification and structural-security practices adopted
> from Boris Cherny and Katelyn Lesse (Lex Fridman Podcast #507, 2026-12-20).

## What this overlay adds

### 1. Simplest code & single security choke points

Beautiful, maintainable code is the **simplest code** that handles every edge case cleanly.
During Pass 1 (Reuse) and Pass 2 (Quality), check whether critical invariants are scattered
across controllers or services:

- **Centralize persistence, authorization and sanitization into one choke point** (e.g. one
  repository/service gate or shared controller guard) rather than duplicating permission checks,
  error sanitization, or DataHandler error formatting across six actions.
- **Delete unnecessary abstraction layers and scaffolding** (The Bitter Lesson): remove pass-through
  wrappers, unused helper methods, stale migration shims, and custom classes that duplicate TYPO3
  v14 Core APIs.

### 2. Turn repeated review comments into deterministic checks

If the same simplification finding appears more than once across a branch or extension portfolio:

- Add a PHPStan rule/config path, PHP-CS-Fixer rule, Rector rule, or regression test instead of
  relying on prose review notes.
- Prune low-value "mirror" unit tests (e.g. raw source-string regex checks or getter/setter
  round-trips that never catch real regressions) while keeping behavioral and security tests.

### 3. Bounded cross-model verification

For non-trivial refactors, separate **execution** from **verification** ("tokens should have
jobs"): run an independent reviewer pass (ideally a second model) checking soundness and
simplicity, and cap fix/re-review iterations (at most 5 loops) to prevent churn.

## What this overlay does not change

All three passes (TYPO3 API Reuse, Code Quality, Efficiency) and every TYPO3 v14 checklist item
in the upstream `SKILL.md` remain in full force.

## Credits & Attribution

This skill is based on the excellent work by Anthropic and Boris Cherny (`code-simplifier`).
Original repository: https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-simplifier
Special thanks to Anthropic for publishing `code-simplifier` under Apache-2.0.
Adapted by webconsulting.at for this skill collection.
