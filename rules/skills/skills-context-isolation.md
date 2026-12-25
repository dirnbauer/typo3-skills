---
id: skills-context-isolation
title: "Use skills as domain context packages, one agent by default, and give tokens clear jobs"
category: skills
severity: warning
appliesTo: ["skills/**/SKILL.md", "skills/**/references/*.md"]
typo3: ">=14.0"
php: ">=8.2"
trigger: "Use when designing multi-step or multi-agent skill workflows, or deciding whether to split work across sub-agents."
---
# Use skills as domain context packages, one agent by default, and give tokens clear jobs

Default to **one agent** for sequential or small tasks. Throwing multiple agents at a simple
problem adds coordination overhead and often lowers quality.

Split work across agents only for two proven gains:
1. **Parallel throughput** — independent files, extensions, or checks that run concurrently.
2. **Isolated context windows** — distinct domains that each load only their own focused
   skills, references and tools without polluting a single shared context.

When spending extra tokens on quality, assign distinct **jobs** rather than brute-force retries:

```text
Executor  -> builds the change against explicit invariants
Grader    -> independently verifies diffs, tests and edge cases (bounded loops)
Advisor   -> stronger or second model consulted when stuck or for cross-model review
```

Keep each skill scoped to **one** domain capability or house policy so an isolated agent can
load only what its slice needs.

> Why: multi-agent systems win through isolated context windows and parallel execution, not
> from adding more agents to sequential work. Separating execution from verification yields
> higher reliability within the same token budget.
> Sources: Katelyn Lesse & Boris Cherny, Lex Fridman Podcast #507 (2026-12-20);
> `references/anthropic-skills-update-2026-12.md`.
