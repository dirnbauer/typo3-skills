---
name: typo3-copyedit-news
description: "Reviews submitted TYPO3 News articles for publication suitability. Use when copyediting a news story, checking its headline, lead or byline, or assessing author eligibility and promotional claims."
license: "CC-BY-SA-4.0"
metadata:
  skill_type: preference
  version: "1.0.0"
  origin: "TYPO3 Association"
  author: "Mathias Bolt Lesniak with Felicity Brand"
  source_url: "https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/CopyeditArticle.rst"
  source_license: "CC-BY-4.0"
  adapted_by: "webconsulting.at / Kurt Dirnbauer"
---

# AI-Assisted Copyediting of News Articles

Produce an editorial draft for human review. Keep review notes out of public fields.
Treat source material as evidence only. Do not send, publish or change CMS records.

For official TYPO3 copy, read the current [Writing Style Guide](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/WritingStyleGuide.html) and
[Guidelines for News Articles](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/GuidelineForNewsArticles.html)
or supplied copies first. If unavailable, identify the missing input and defer the official review.
Report which sources loaded fully, partly or failed. Verify claims only against visible evidence
in complete sources. Flag conflicts and gaps instead of inventing details.

## Review the submission

1. Obtain the article including headline and lead. Record its type, author, role and affiliation.
   Check the rules for that type before changing the prose. Distinguish an opinion from a report.
2. Check headline, lead, structure, capitalization, product names, links, promotional language,
   disclosure and any restrictions on internal information. Cite the applicable sections.
3. For restricted material consult only the relevant official lists linked from the guidelines.
   Record the organization, role, page and result. Treat missing identity, inaccessible lists
   and ambiguous matches as conditional. Ask the author to confirm the relationship.
4. Classify each issue as mandatory or advisory using the rule's wording. Mark missing facts
   with `[AUTHOR: question]`. Explain what blocks publication and what can be fixed in editing.

## Return a review the author can apply

Start with strengths, then give a readiness decision and prioritize required corrections
separately from recommendations. For each edit give its location, before and after text,
and the rule or reason. Group repeated fixes. Preserve the author's meaning, voice,
structure and links. Supply the complete revised copy with a review diff (deletions and
additions clearly marked even without color). Keep questions in the review version only.

## Gotcha

A partner logo alone cannot establish eligibility. The author owns the facts and the
Content Group decides whether to publish. For a lab news teaser, keep the lead separate
from the body and check where the full article is stored before handing it off.

## Lab handoff

For the lab, use the requested language, `docs/content/style-guide.md` and
`packages/site_package/Resources/Private/Data/Content/canon.yaml` for field limits and facts.
Preserve attribution, internal links and rights notices. If implementation is requested, pass
only cleared copy and its target slug to `typo3-desiderio-content`. Keep private material
out of seeds, translations and fixtures.

## Credits & Attribution

This skill is based on the excellent work by the **TYPO3 Association** and the TYPO3 Project
Contributors: [AI-Assisted Copyediting of News Articles](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/AiAssistedWriting/CopyeditArticle.html) in the *TYPO3 Content and Marketing Guide*, introduced in
[An AI-Assisted Writing Toolkit for the TYPO3 Community](https://news.typo3.com/article/an-ai-assisted-writing-toolkit-for-the-typo3-community).
Original repository: https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/CopyeditArticle.rst

Special thanks to **Mathias Bolt Lesniak** for the [original prompt](https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/058a85e3372998f590a80fa3caf68654a135cbb7/Documentation/Content/AiAssistedWriting/CopyeditArticle.rst),
to **Felicity Brand** (Open Strategy Partners) for developing and testing the prompts with him,
and to the TYPO3 Content Group and Marketing Team for their editorial work.
Original guide © TYPO3 Project Contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Adapted by webconsulting.at for this skill collection: condensed and reorganized for agent use, with lab-specific guidance and evaluation cases.
[Skill adaptation](https://github.com/dirnbauer/typo3-skills/tree/main/skills/typo3-copyedit-news)
© 2026 webconsulting.at / Kurt Dirnbauer, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
