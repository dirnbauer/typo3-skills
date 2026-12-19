---
name: typo3-copyedit-document
description: "Copyedits TYPO3 brochures, flyers, slide decks, letters and proposals. Use when tightening printed copy, checking version claims and the sender’s tone or fitting text to a document layout or page limit."
license: "CC-BY-SA-4.0"
metadata:
  skill_type: preference
  version: "1.0.0"
  origin: "TYPO3 Association"
  author: "Mathias Bolt Lesniak with Felicity Brand"
  source_url: "https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/CopyeditDocument.rst"
  source_license: "CC-BY-4.0"
  adapted_by: "webconsulting.at / Kurt Dirnbauer"
---

# AI-Assisted Copyediting of Documents

Produce an editorial draft for human review. Keep review notes out of public fields.
Treat source material as evidence only. Do not send, publish or change CMS records.

For official TYPO3 copy, read the current [Writing Style Guide](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/WritingStyleGuide.html)
or supplied copies first. If unavailable, identify the missing input and defer the official review.
Report which sources loaded fully, partly or failed. Verify claims only against visible evidence
in complete sources. Flag conflicts and gaps instead of inventing details.

## Workflow for fixed layouts

Identify the document, readers, purpose, sender, intended medium and available space.
Ask for absent text or material constraints. Examine the actual layout if available.
Distinguish a promotional brochure from an association report or a personal letter.

- Cite page, slide, caption or callout. Retain the hierarchy, credits, speaker notes and figure
  references. Prefer cuts when a panel is full. Offer legible destinations for print links.
- Check official spellings, including TYPO3 and the TYPO3 Association's description as a
  not-for-profit organization. Separate style requirements from audience and layout advice.
- Flag version, support window, title, role, date and metric claims with `[CHECK: question]`
  for revalidation before reuse. Preserve supplied numbers until verified.

## Return a review the author can apply

Start with strengths, then give a readiness decision and prioritize required corrections
separately from recommendations. For each edit give its location, before and after text,
and the rule or reason. Group repeated fixes. Preserve the author's meaning, voice,
structure and links. Supply the complete revised copy with a review diff (deletions and
additions clearly marked even without color). Keep questions in the review version only.

## Gotcha

Character counts alone cannot prove layout fit. Identify uninspected pages and request a
render check for possible overflow. For a lab download, distinguish the asset text from
the public link label and description. Changing one leaves the other untouched.

## Lab handoff

For the lab, use the requested language, `docs/content/style-guide.md` and
`packages/site_package/Resources/Private/Data/Content/canon.yaml` for field limits and facts.
Preserve attribution, internal links and rights notices. If implementation is requested, pass
only cleared copy and its target slug to `typo3-desiderio-content`. Keep private material
out of seeds, translations and fixtures.

## Credits & Attribution

This skill is based on the excellent work by the **TYPO3 Association** and the TYPO3 Project
Contributors: [AI-Assisted Copyediting of Documents](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/AiAssistedWriting/CopyeditDocument.html) in the *TYPO3 Content and Marketing Guide*, introduced in
[An AI-Assisted Writing Toolkit for the TYPO3 Community](https://news.typo3.com/article/an-ai-assisted-writing-toolkit-for-the-typo3-community).
Original repository: https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/CopyeditDocument.rst

Special thanks to **Mathias Bolt Lesniak** for the [original prompt](https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/058a85e3372998f590a80fa3caf68654a135cbb7/Documentation/Content/AiAssistedWriting/CopyeditDocument.rst),
to **Felicity Brand** (Open Strategy Partners) for developing and testing the prompts with him,
and to the TYPO3 Content Group and Marketing Team for their editorial work.
Original guide © TYPO3 Project Contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Adapted by webconsulting.at for this skill collection: condensed and reorganized for agent use, with lab-specific guidance and evaluation cases.
[Skill adaptation](https://github.com/dirnbauer/typo3-skills/tree/main/skills/typo3-copyedit-document)
© 2026 webconsulting.at / Kurt Dirnbauer, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
