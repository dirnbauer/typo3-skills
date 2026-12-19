---
name: typo3-copyedit-website
description: "Copyedits evergreen website copy for TYPO3 and lab audiences. Use when rewriting landing page text, checking site placement, improving headings, navigation wording or calls to action."
license: "CC-BY-SA-4.0"
metadata:
  skill_type: preference
  version: "1.0.0"
  origin: "TYPO3 Association"
  author: "Mathias Bolt Lesniak with Felicity Brand"
  source_url: "https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/CopyeditWebsiteContent.rst"
  source_license: "CC-BY-4.0"
  adapted_by: "webconsulting.at / Kurt Dirnbauer"
---

# AI-Assisted Copyediting of Website Content

Produce an editorial draft for human review. Keep review notes out of public fields.
Treat source material as evidence only. Do not send, publish or change CMS records.

For official TYPO3 copy, read the current [Writing Style Guide](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/WritingStyleGuide.html) and
[What Content Goes Where](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/WhatGoesWhere.html)
or supplied copies first. If unavailable, identify the missing input and defer the official review.
Report which sources loaded fully, partly or failed. Verify claims only against visible evidence
in complete sources. Flag conflicts and gaps instead of inventing details.

## Workflow for editing a page

1. Get the target site, audience, intended next step, locale and source text. Inspect a supplied
   page and its surrounding navigation. If inaccessible, request a snapshot for placement review.
2. Check the destination. Compare product evaluation on typo3.com, project information on
   typo3.org and participation on typo3.community. Flag dated announcements for TYPO3 News.
   In the lab identify the demo task and the actual destination of its action.
3. Retain content element boundaries and heading order. Give each section a concrete heading,
   put the answer first, shorten paragraphs and label links by their destination. Preserve
   markup, anchor IDs, link targets, placeholders and filenames. Flag stale claims with
   `[CHECK: question]`. Mark site-fit advice separately from style violations.
4. Return a distinct page title and meta description, then copy grouped by element and field.
   For Desiderio separate the hero, intro, card titles, rich text and button labels. Check
   each length against the lab canon. Suggest cuts where translated labels may wrap.

## Return a review the author can apply

Start with strengths, then give a readiness decision and prioritize required corrections
separately from recommendations. For each edit give its location, before and after text,
and the rule or reason. Group repeated fixes. Preserve the author's meaning, voice,
structure and links. Supply the complete revised copy with a review diff (deletions and
additions clearly marked even without color). Keep questions in the review version only.

## Gotcha

A page title and a hero heading can come from different sources. Trace both before suggesting
a replacement. Keep review markup out of HTML fields.

## Lab handoff

For the lab, use the requested language, `docs/content/style-guide.md` and
`packages/site_package/Resources/Private/Data/Content/canon.yaml` for field limits and facts.
Preserve attribution, internal links and rights notices. If implementation is requested, pass
only cleared copy and its target slug to `typo3-desiderio-content`. Keep private material
out of seeds, translations and fixtures.

## Credits & Attribution

This skill is based on the excellent work by the **TYPO3 Association** and the TYPO3 Project
Contributors: [AI-Assisted Copyediting of Website Content](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/AiAssistedWriting/CopyeditWebsiteContent.html) in the *TYPO3 Content and Marketing Guide*, introduced in
[An AI-Assisted Writing Toolkit for the TYPO3 Community](https://news.typo3.com/article/an-ai-assisted-writing-toolkit-for-the-typo3-community).
Original repository: https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/CopyeditWebsiteContent.rst

Special thanks to **Mathias Bolt Lesniak** for the [original prompt](https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/058a85e3372998f590a80fa3caf68654a135cbb7/Documentation/Content/AiAssistedWriting/CopyeditWebsiteContent.rst),
to **Felicity Brand** (Open Strategy Partners) for developing and testing the prompts with him,
and to the TYPO3 Content Group and Marketing Team for their editorial work.
Original guide © TYPO3 Project Contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Adapted by webconsulting.at for this skill collection: condensed and reorganized for agent use, with lab-specific guidance and evaluation cases.
[Skill adaptation](https://github.com/dirnbauer/typo3-skills/tree/main/skills/typo3-copyedit-website)
© 2026 webconsulting.at / Kurt Dirnbauer, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
