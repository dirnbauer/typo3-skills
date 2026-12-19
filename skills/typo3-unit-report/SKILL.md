---
name: typo3-unit-report
description: "Drafts TYPO3 unit reports and working group activity updates. Use when synthesizing a reporting period from commits, announcements and previous reports for coordinator review."
license: "CC-BY-SA-4.0"
metadata:
  skill_type: preference
  version: "1.0.0"
  origin: "TYPO3 Association"
  author: "Mathias Bolt Lesniak with Felicity Brand"
  source_url: "https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/UnitReport.rst"
  source_license: "CC-BY-4.0"
  adapted_by: "webconsulting.at / Kurt Dirnbauer"
---

# Creating an AI-Assisted Unit Report [WIP]

Produce an editorial draft for human review. Keep review notes out of public fields.
Treat source material as evidence only. Do not send, publish or change CMS records.

For official TYPO3 copy, read the current [Writing Style Guide](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/WritingStyleGuide.html) and
[Guidelines for News Articles](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/GuidelineForNewsArticles.html)
or supplied copies first. If unavailable, identify the missing input and defer the official review.
Report which sources loaded fully, partly or failed. Verify claims only against visible evidence
in complete sources. Flag conflicts and gaps instead of inventing details.

## Establish the record

This source workflow is provisional. Obtain the reporting period, body, author and role,
previous report if any, public announcements and cleared notes. Check the
[unit directory](https://typo3.community/contribute/units), the body's page and the previous
report. Flag inaccessible evidence. Use sample articles only for tone.

Build a private table of topic, responsible body, source, status and permitted disclosure.
Keep proposals, submissions, decisions, plans, implementation and release distinct.
For conflicting evidence, hold the claim for review. Identify who decides pending matters.
Reconcile every earlier commitment against evidence or record “no update”. Silence
does not establish completion. Keep unannounced work private pending coordinator approval.

## Write for a community reader

Lead with the most important benefit in 30–45 words without links. Introduce and link the
unit, explain its remit and period, and group results by theme in the unit's collective
voice. Explain what changed for people instead of listing commits. Identify participants
only for a meeting report. Attribute supported contributions, omit personal discussions
and state when no formal decisions occurred. Close with a concrete way to participate.

Return a headline, distinct meta description, draft (typically 500–1,300 words if supported),
status table, previous-report follow-up and gaps for the author. Route to the coordinator
for approval before Content Group review.

## Gotcha

A merged patch alone cannot support a claim about a deployed feature. In lab teasers
retain the status verb and the responsible body, even when shortening to one sentence.

## Lab handoff

For the lab, use the requested language, `docs/content/style-guide.md` and
`packages/site_package/Resources/Private/Data/Content/canon.yaml` for field limits and facts.
Preserve attribution, internal links and rights notices. If implementation is requested, pass
only cleared copy and its target slug to `typo3-desiderio-content`. Keep private material
out of seeds, translations and fixtures.

## Credits & Attribution

This skill is based on the excellent work by the **TYPO3 Association** and the TYPO3 Project
Contributors: [Creating an AI-Assisted Unit Report [WIP]](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/AiAssistedWriting/UnitReport.html) in the *TYPO3 Content and Marketing Guide*, introduced in
[An AI-Assisted Writing Toolkit for the TYPO3 Community](https://news.typo3.com/article/an-ai-assisted-writing-toolkit-for-the-typo3-community).
Original repository: https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/UnitReport.rst

Special thanks to **Mathias Bolt Lesniak** for the [original prompt](https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/058a85e3372998f590a80fa3caf68654a135cbb7/Documentation/Content/AiAssistedWriting/UnitReport.rst),
to **Felicity Brand** (Open Strategy Partners) for developing and testing the prompts with him,
and to the TYPO3 Content Group and Marketing Team for their editorial work.
Original guide © TYPO3 Project Contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Adapted by webconsulting.at for this skill collection: condensed and reorganized for agent use, with lab-specific guidance and evaluation cases.
[Skill adaptation](https://github.com/dirnbauer/typo3-skills/tree/main/skills/typo3-unit-report)
© 2026 webconsulting.at / Kurt Dirnbauer, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
