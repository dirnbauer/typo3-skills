# Agent Skills: lessons from Boris Cherny & Katelyn Lesse (Lex Fridman #507) — 2026-12-25

This note distils the skill- and harness-engineering lessons from **Lex Fridman Podcast #507**
(*Anthropic, Claude, Claude Code, AI Agents & the Future of Programming*, 20 December 2026,
[youtube.com/watch?v=Ghu6Od2nCuA](https://www.youtube.com/watch?v=Ghu6Od2nCuA)) with **Boris Cherny**
(creator and lead of Claude Code) and **Katelyn Lesse** (lead of Claude Platform Engineering),
and records what this collection adopted. The standing rules live in [SKILL-SPEC.md](../SKILL-SPEC.md)
and [skill-update-rules.md](skill-update-rules.md).

## Contents

- [Summary of findings](#summary-of-findings)
- [Implications for Agent Skills](#implications-for-agent-skills)
- [What this collection changed](#what-this-collection-changed)
- [Deliberately not adopted](#deliberately-not-adopted)

## Summary of findings

| Timestamp | Principle (speaker) | Concrete evidence from episode |
|---|---|---|
| `1:07:31`, `2:04:20` | **The Bitter Lesson for harnesses & prompts** (Boris) | With Opus 5 Anthropic deleted ~80% of Claude Code's system prompt; with Opus 5.5 another 20–50% plus special-purpose tools. Delete scaffolding as soon as models no longer need it. |
| `1:07:00` | **Retire static role sub-agents** (Boris) | Pre-baked `.claude/agents` personas (`frontend-engineer`, `git-expert`, `debugger`) were *"bitter lessoned"*. Let the agent spin up sub-agents dynamically when needed. |
| `2:10:10`, `2:11:24` | **Simple flat files + `grep` win** (Boris) | Anthropic dropped vector DB / RAG search in Claude Code. Memory and code search run on plain text files + `grep`. *"The model likes simple things. It doesn't like complicated things."* |
| `55:52`, `58:47`, `1:01:45` | **Tokens should have jobs; isolate skill contexts** (Katelyn & Boris) | Default to **one agent**. Spend extra tokens on distinct jobs (**Executor**, **Grader/Verifier**, **Advisor**, **Dreaming**). Use multi-agent only for parallel throughput or **separate context windows carrying distinct domain skills**. |
| `1:14:33`, `2:20:00` | **Invariants & single security choke points** (Katelyn & Boris) | Move up from line-by-line micromanagement to specifying properties/invariants. Beautiful, secure code is the simplest code that routes writes/auth through **one choke point** instead of scattered checks. |
| `1:46:38` | **Defense in depth** (Katelyn) | Four layers around agents: alignment, online classifiers, infrastructure/sandbox/network guardrails, and offline monitoring + kill switches. Never trust prompts alone. |
| `1:53:17` | **Automate repeated review comments** (Boris) | Tally recurring review comments; once an issue repeats, turn it into a deterministic lint rule or validator instead of repeating prose. |
| `1:40:30`, `1:51:53` | **Empirical evals without overcooking** (Katelyn & Boris) | Models behave like organisms, not equations. Convert vibes into real usage evals, and watch for over-constraining rules that cause laziness or over-eagerness. |

## Implications for Agent Skills

1. **Skills are focused domain context packages, not static role personas.**
   Katelyn's explanation at `1:01:45` pinpoints why skills still matter even under the Bitter Lesson:
   every agent has a finite context window. Loading one concise domain skill (conventions, gotchas,
   validators) into a focused agent prevents context pollution across unrelated domains.
2. **Prune aggressively on every model generation.**
   `SKILL-SPEC.md` S10 already classifies `capability` vs. `preference` skills. Apply the same
   Bitter Lesson discipline inside `preference` skills: strip generic PHP/TYPO3 tutorials and
   verbose step-by-step scaffolding that frontier models already handle reliably, keeping only house
   policy, verified v14 API differences, gotchas, and deterministic gates.
3. **Keep references flat, plain markdown, and greppable.**
   Do not introduce multi-hop reference trees, custom retrieval indexes, or ornate templates. One
   topic per flat file under `references/`, with a `## Contents` TOC over 100 lines, lets any agent
   navigate with plain file reads and `grep`.
4. **Promote recurring review findings into scripts or evals.**
   When the same defect shows up twice in reviews or upgrade runs, add a deterministic check
   (`scripts/audit_skills.py`, `validate_structure.py`, PHPStan/Rector/CGL rule, or an `evals.json`
   case) rather than adding another paragraph of prose.
5. **Specify invariants and single choke points.**
   Workflow and security skills should lead with what must always hold, what must never happen,
   and where critical writes/permissions are centralized.
6. **Avoid overcooking instructions.**
   Over-prescriptive micro-rules push models toward either laziness (refusing/stalling on harmless
   edge cases) or over-eagerness (touching out-of-scope files). Constrain outcomes and safety
   boundaries cleanly, then verify empirically.

## What this collection changed

- **Added [SKILL-SPEC.md](../SKILL-SPEC.md) S14** codifying the Bitter Lesson, flat greppable
  references, context-isolated skill boundaries, and promoting repeated review comments to
  deterministic checks.
- **Updated [skill-update-rules.md](skill-update-rules.md)** (§5, §6, §11 and the checklist) to
  include Bitter Lesson scaffolding pruning, single-agent-by-default guidance, and repeated-comment
  automation.
- **Added two atomic rules** under `rules/skills/`:
  - `rules/skills/skills-bitter-lesson-prune.md`
  - `rules/skills/skills-context-isolation.md`
- **Added `skills/typo3-simplify/references/webconsulting-additions.md`** (without touching vendored
  `SKILL.md`) bringing Katelyn Lesse's single-choke-point simplicity standard and Boris Cherny's
  repeated-review-to-linter habit to TYPO3 v14 code simplification.
- **Updated `skills/typo3-security/SKILL.md`** with an explicit *Single Choke Point & Defense in
  Depth* design invariant.

## Deliberately not adopted

- **"Stop reading code" as a blanket default for client projects.** Anthropic backs that practice
  with massive automated incident-trained bug/security/privacy verification infrastructure. In client
  TYPO3 repositories without equivalent automated coverage, human review and deterministic checks
  remain mandatory (`AGENTS.md` Non-negotiables).
- **Splitting `typo3-upgrade-run/SKILL.md` below its safety gates.** Even though the body sits around
  30k characters, its prohibitions, gates and done conditions stay at the top so they survive context
  compaction inside the first ~5,000 tokens.
