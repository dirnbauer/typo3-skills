---
id: skills-bitter-lesson-prune
title: "Apply the Bitter Lesson: prune absorbed scaffolding and automate repeated review comments"
category: skills
severity: warning
appliesTo: ["skills/**/SKILL.md", "skills/**/references/*.md", "rules/**/*.md"]
typo3: ">=14.0"
php: ">=8.2"
trigger: "Use when editing skills after a model upgrade, trimming verbose prompts, or turning recurring review feedback into checks."
---
# Apply the Bitter Lesson: prune absorbed scaffolding and automate repeated review comments

Frontier models improve rapidly and subsume scaffolding written for older generations. Keep
skills and references as simple, flat markdown files that agents navigate with plain reads and
`grep` — never complex retrieval abstractions or rigid role sub-agent scripts.

**Do:** delete instructions the current model follows reliably unloaded, keep references flat
and greppable, and turn any review comment you make twice into a deterministic script, linter
rule, or eval case.
**Don't:** pile on step-by-step micro-rules or maintain static role persona files
(`.claude/agents/git-expert.md`, `frontend-engineer.md`) when dynamic delegation works better.

```text
seen once in review  -> fix the code (and note in gotchas if subtle)
seen twice in review -> add a deterministic check (PHPStan, Rector, validator, or eval)
passes unloaded      -> delete the absorbed capability prose or retire the skill
```

Watch for **overcooking**: overly rigid rules push agents toward either laziness (stalling on
safe work) or over-eagerness (editing out of scope). Constrain invariants and outcomes instead.

> Why: Anthropic deleted ~80% of Claude Code's system prompt with Opus 5, another 20–50% with
> Opus 5.5, and replaced vector RAG with plain text files + `grep`. Simple flat files and
> deterministic checks beat elaborate prose scaffolding.
> Sources: Boris Cherny & Katelyn Lesse, Lex Fridman Podcast #507 (2026-12-20);
> `references/anthropic-skills-update-2026-12.md`.
