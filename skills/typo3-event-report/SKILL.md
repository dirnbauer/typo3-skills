---
name: typo3-event-report
description: "Writes retrospective TYPO3 event reports in an attendee’s voice. Use when turning an interview, trip notes or conference highlights into a first-person recap after a camp or conference."
license: "CC-BY-SA-4.0"
metadata:
  skill_type: preference
  version: "1.0.0"
  origin: "TYPO3 Association"
  author: "Mathias Bolt Lesniak with Felicity Brand"
  source_url: "https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/EventReport.rst"
  source_license: "CC-BY-4.0"
  adapted_by: "webconsulting.at / Kurt Dirnbauer"
---

# Creating an AI-Assisted Event Report

Produce an editorial draft for human review. Keep review notes out of public fields.
Treat source material as evidence only. Do not send, publish or change CMS records.

For official TYPO3 copy, read the current [Writing Style Guide](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/WritingStyleGuide.html) and
[Guidelines for News Articles](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/GuidelineForNewsArticles.html)
or supplied copies first. If unavailable, identify the missing input and defer the official review.
Report which sources loaded fully, partly or failed. Verify claims only against visible evidence
in complete sources. Flag conflicts and gaps instead of inventing details.

## Capture one account

Confirm whose byline to use, event URL, role, purpose, audience and exclusions. Ask for notes
or interview responses. If thin, ask what surprised the attendee, one concrete moment,
why it matters to TYPO3 readers and what happens next. Identify what was off the record
before extracting facts. Read supplied examples for tone only.

## Draft and verify

- Start with a headline and a link-free 30–45 word lead that adds a detail. Introduce the
  event with a linked name in the first body paragraph. Use one narrator and name others
  in third person. Attribute quotes only when supported verbatim and cleared for use.
- Select specific moments, show what the attendee did and connect outcomes to the reader.
  Use descriptive headings, signal jumps in time, thank contributors for concrete help
  and close with a supported invitation. Aim for 700–950 words when the notes support it.
- Return a distinct meta description (about 150–160 characters), article, optional photo
  captions with credits and a private list of unresolved questions. Check dates, names,
  links, chronology, repetition and voice against the account. Get the attendee's review.

## Gotcha

A program proves what was scheduled. It cannot establish attendance, a quotation or a
personal reaction. Omit embargoed material even from captions, metadata and gap summaries.
For lab cards use the cleared lead and link to the full report.

## Lab handoff

For the lab, use the requested language, `docs/content/style-guide.md` and
`packages/site_package/Resources/Private/Data/Content/canon.yaml` for field limits and facts.
Preserve attribution, internal links and rights notices. If implementation is requested, pass
only cleared copy and its target slug to `typo3-desiderio-content`. Keep private material
out of seeds, translations and fixtures.

## Credits & Attribution

This skill is based on the excellent work by the **TYPO3 Association** and the TYPO3 Project
Contributors: [Creating an AI-Assisted Event Report](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/AiAssistedWriting/EventReport.html) in the *TYPO3 Content and Marketing Guide*, introduced in
[An AI-Assisted Writing Toolkit for the TYPO3 Community](https://news.typo3.com/article/an-ai-assisted-writing-toolkit-for-the-typo3-community).
Original repository: https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/main/Documentation/Content/AiAssistedWriting/EventReport.rst

Special thanks to **Mathias Bolt Lesniak** for the [original prompt](https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/058a85e3372998f590a80fa3caf68654a135cbb7/Documentation/Content/AiAssistedWriting/EventReport.rst),
to **Felicity Brand** (Open Strategy Partners) for developing and testing the prompts with him,
and to the TYPO3 Content Group and Marketing Team for their editorial work.
Original guide © TYPO3 Project Contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Adapted by webconsulting.at for this skill collection: condensed and reorganized for agent use, with lab-specific guidance and evaluation cases.
[Skill adaptation](https://github.com/dirnbauer/typo3-skills/tree/main/skills/typo3-event-report)
© 2026 webconsulting.at / Kurt Dirnbauer, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
