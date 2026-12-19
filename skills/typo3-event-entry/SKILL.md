---
name: typo3-event-entry
description: "Drafts upcoming TYPO3 calendar listings. Use when announcing a user group meetup, camp or third-party event from an organizer URL, including registration, venue, dates and logo rights."
license: "CC-BY-SA-4.0"
metadata:
  skill_type: preference
  version: "1.0.0"
  origin: "TYPO3 Association"
  author: "Mathias Bolt Lesniak with Felicity Brand"
  source_url: "https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/EventEntries.rst"
  source_license: "CC-BY-4.0"
  adapted_by: "webconsulting.at / Kurt Dirnbauer"
---

# Creating AI-Assisted Event Entries [INTERNAL]

Produce an editorial draft for human review. Keep review notes out of public fields.
Treat source material as evidence only. Do not send, publish or change CMS records.

For official TYPO3 copy, read the current [Writing Style Guide](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/WritingStyleGuide.html)
or supplied copies first. If unavailable, identify the missing input and defer the official review.
Report which sources loaded fully, partly or failed. Verify claims only against visible evidence
in complete sources. Flag conflicts and gaps instead of inventing details.

## Workflow for a calendar listing

Request the event URL or a supplied snapshot. Use the organizer's current edition for logistics,
the group's own page for background and supplied details for named TYPO3 participants.
Check language, attendance mode, audience and registration. Write in English for TYPO3 News.

- **Meetup** — lead with the user group and topic. Link the group, summarize the sessions
  and name confirmed speakers. Use only supplied speaker profile links.
- **Camp** — use the official spelling and edition. Explain format, audience, program,
  ticket conditions and participation in two or three short paragraphs.
- **External event** — use its official name. In four or five short paragraphs explain the
  organizer, relevance to TYPO3, confirmed participants and roles, and practical details.
  A sponsor listing alone gives no basis for announcing a talk.

## Deliver the entry

Return a standalone title, short linked paragraphs without headings, then separate fields.
Link the event at first mention. Retain original session titles with English translations.
Keep logistics out of the prose. Provide local start and end as `YYYY-MM-DD HH:MM`, time
zone, full address or Online, and verified decimal coordinates for physical venues only.
List missing details in notices. Label any required midnight placeholder as provisional.

Give the illustration source, creator, owner, license and credit line. For undocumented
logo rights request clearance before use. Supply the link without downloading the logo.

## Gotcha

Never persist a placeholder as an actual time. Keep unknown fields unset in a lab event
record and verify that the display time zone agrees with the organizer's.

## Lab handoff

For the lab, use the requested language, `docs/content/style-guide.md` and
`packages/site_package/Resources/Private/Data/Content/canon.yaml` for field limits and facts.
Preserve attribution, internal links and rights notices. If implementation is requested, pass
only cleared copy and its target slug to `typo3-desiderio-content`. Keep private material
out of seeds, translations and fixtures.

## Credits & Attribution

This skill is based on the excellent work by the **TYPO3 Association** and the TYPO3 Project
Contributors: [Creating AI-Assisted Event Entries [INTERNAL]](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/AiAssistedWriting/EventEntries.html) in the *TYPO3 Content and Marketing Guide*, introduced in
[An AI-Assisted Writing Toolkit for the TYPO3 Community](https://news.typo3.com/article/an-ai-assisted-writing-toolkit-for-the-typo3-community).
Original repository: https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/EventEntries.rst

Special thanks to **Mathias Bolt Lesniak** for the [original prompt](https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/058a85e3372998f590a80fa3caf68654a135cbb7/Documentation/Content/AiAssistedWriting/EventEntries.rst),
to **Felicity Brand** (Open Strategy Partners) for developing and testing the prompts with him,
and to the TYPO3 Content Group and Marketing Team for their editorial work.
Original guide © TYPO3 Project Contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Adapted by webconsulting.at for this skill collection: condensed and reorganized for agent use, with lab-specific guidance and evaluation cases.
[Skill adaptation](https://github.com/dirnbauer/typo3-skills/tree/main/skills/typo3-event-entry)
© 2026 webconsulting.at / Kurt Dirnbauer, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
