# Vendored skills

These skills are **not** authored by webconsulting. They are vendored here **byte-identical** to
their upstream state so they stay re-syncable and their licences and attribution remain intact.

## The rule

**Vendored `SKILL.md` and reference files are never edited.** Every webconsulting improvement lives
in a separate overlay file inside the skill directory:

```
skills/<skill>/references/webconsulting-additions.md
```

An overlay states what it adds, why, and what it does **not** change. Nothing in an overlay
overrides upstream behaviour silently — where this collection deviates, the deviation is named.

This keeps three things true at once: CC-BY-SA share-alike is honoured, upstream can be re-synced
without a merge conflict, and a reader can always tell whose words they are reading.

## Re-syncing

The 16 selected Lufox repositories (Lufox Digital GmbH, formerly Netresearch DTT GmbH,
`github.com/lufox-digital`) are pinned in `vendor-lock.json`: repository commit,
source directory, licences and SHA-256 per file. The marketplace is discovery evidence, not
authorization to import every plugin. Fetch the selected repository heads into a dedicated
temporary cache, inspect them, then run `python3 scripts/sync_lufox.py --cache PATH --write`.
Run `./install.sh --generate-only` and `./scripts/check.sh` afterwards. Ordinary installation
never refreshes upstream or runs plugin hooks. Local overlays survive. Broken upstream symlinks
are explicitly recorded in the lock; safe internal symlinks are materialized as identical content.
Each approved repository must still contain exactly its already-selected skill. A new sibling
skill or rename fails preflight; expanding the collection requires a separate explicit decision.

## Inventory

| Skill | Upstream | Source | Commit | Synced |
|---|---|---|---|---|
| `enterprise-readiness` | Lufox | https://github.com/lufox-digital/enterprise-readiness-skill | `b032b91af164f50e53712781f17cdbe5e5fd59b2` | 2026-12-19 |
| `php-modernization` | Lufox | https://github.com/lufox-digital/php-modernization-skill | `dcc4c9077ac14216363c96c93d912d036497b33d` | 2026-12-19 |
| `postgres-best-practices` | Supabase | https://github.com/supabase/agent-skills | `—` | 2026-07-27 |
| `security-audit` | Lufox | https://github.com/lufox-digital/security-audit-skill | `fed0875e6dc40e48f314364e50309679a919ec2a` | 2026-12-19 |
| `typo3-a11y` | Lufox | https://github.com/lufox-digital/typo3-a11y-skill | `d9f75a8dd313114849a73fb98360ea2e772d70f4` | 2026-12-19 |
| `typo3-ckeditor5` | Lufox | https://github.com/lufox-digital/typo3-ckeditor5-skill | `c7ec7edafc7f1c866fedc6192987b6a4a6c105ec` | 2026-12-19 |
| `typo3-conformance` | Lufox | https://github.com/lufox-digital/typo3-conformance-skill | `0a5ec4a2b10114b29153bc420497ba0028a10b9a` | 2026-12-19 |
| `typo3-core-contributions` | Lufox | https://github.com/lufox-digital/typo3-core-contributions-skill | `28dbaf7b1d2d5fcb7ac8acc1757019ae48935bb6` | 2026-12-19 |
| `typo3-ddev` | Lufox | https://github.com/lufox-digital/typo3-ddev-skill | `2de770b71eaf8a4bfd8fcedc0f1469ad81a5b21a` | 2026-12-19 |
| `typo3-docs` | Lufox | https://github.com/lufox-digital/typo3-docs-skill | `169de92b86304582f376956b4a73a9d731af0d44` | 2026-12-19 |
| `typo3-extension-upgrade` | Lufox | https://github.com/lufox-digital/typo3-extension-upgrade-skill | `de9a056a27f0aa68d81fb0bcdcd2298599681e86` | 2026-12-19 |
| `typo3-project-upgrade` | Lufox | https://github.com/lufox-digital/typo3-project-upgrade-skill | `bbd9884cf1dc990d645eec92c3377a92ce0335c6` | 2026-12-19 |
| `typo3-simplify` | Anthropic | (bundled with the collection) | `—` | — |
| `typo3-site-conformance` | Lufox | https://github.com/lufox-digital/typo3-site-conformance-skill | `80f425eeaa15f484a51f52aba516941749bc71fd` | 2026-12-19 |
| `typo3-testing` | Lufox | https://github.com/lufox-digital/typo3-testing-skill | `303d5336e4391667b035038f723322a51ad426a6` | 2026-12-19 |
| `typo3-typoscript-ref` | Lufox | https://github.com/lufox-digital/typo3-typoscript-ref-skill | `7402ea29c92f2bd36b3d480676a83df4b93af450` | 2026-12-19 |
| `typo3-upgrade-effort-model` | Lufox | https://github.com/lufox-digital/typo3-upgrade-effort-model-skill | `c8bad2f7dc3c9715a0927887b8fa15c8fd28548a` | 2026-12-19 |
| `typo3-vite` | Lufox | https://github.com/lufox-digital/typo3-vite-skill | `f1aecdf3d16055abeb4169f371d5cb43640dfe9b` | 2026-12-19 |
| `web-design-guidelines` | Vercel | https://github.com/vercel-labs/agent-skills | `—` | 2026-07-27 |
| `web-platform-design` | ehmo | https://github.com/ehmo/platform-design-skills | `—` | 2026-07-27 |

20 vendored skills · 49 collection-maintained skills · 69 total.

## Attribution

Special thanks to the team at **Lufox Digital GmbH** (formerly Netresearch DTT GmbH) for generously sharing the practical
TYPO3 and PHP expertise behind the 16 selected skills, and for the continuing care they put
into their documentation, examples and maintenance. Their work gives this collection a
foundation we are genuinely grateful to build on. Their original
licences and upstream text are preserved; explicit collection credits/thanks live in the overlay,
not appended to the upstream SKILL.md. `typo3-simplify` originates from Anthropic's collection. Run
`python3 scripts/check_attribution_guardrails.py` to verify no attribution block was lost.
