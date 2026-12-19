---
name: typo3-desiderio-content
description: "Creates and updates Desiderio lab pages from durable content sources. Use when adding showcase sections, seeding a TYPO3 v14.3 demo page, editing a content payload or restoring multilingual lab copy after a scoped reseed."
license: "CC-BY-SA-4.0"
metadata:
  skill_type: preference
  version: "1.0.0"
  origin: "webconsulting"
  author: "webconsulting.at / Kurt Dirnbauer"
  based_on: "TYPO3 AI-assisted writing workflows by Mathias Bolt Lesniak with Felicity Brand (TYPO3 Association, CC BY 4.0)"
---

# Create content in the TYPO3 lab with Desiderio

Start at the lab root. Confirm the site identifier, slug, parent, language, audience and
requested change. For draft-only work return field values and a source map without writing.
For implementation, inspect local changes in the lab and the separate Desiderio checkout.
Keep unrelated changes intact. The commands below target local DDEV (TYPO3 14.3.14,
PHP 8.5.13, checked 2026-12-18). Check command help against the installed checkout.

## Find the source that survives a rebuild

Read `docs/content/seeding.md` and search the slug or a distinctive sentence in
`packages/desiderio` and `packages/site_package`. Check for a later step that replaces it.

- **Showcase** — follow `packages/desiderio/Classes/Data/StyleguideShowcasePages.php`
  into `Classes/Data/Showcase/`. For the skills hub inspect `ShowcaseFeatureDefinitions`,
  `ShowcaseSkillGroups` and `ShowcaseSkillPages`. For a component demo inspect its
  `ContentBlocks/ContentElements/<folder>/fixture.json`.
- **Lab-specific page or overlay** — use the matching site package command and its data
  under `packages/site_package/Resources/Private/Data/Content/`. Trace the home overlay,
  films, forms and custom subpages before choosing a seeder.
- **Database-owned content** — follow `docs/content/payload-brief.md`. Export with
  `sitepackage:content:export`. Preserve `expect` and edit only intended `set` fields.
  For new records use a unique `NEW_…` key, scoped stable `match`, correct parent and
  `@NEW_…` references. Preview `sitepackage:content:apply` with `--dry-run` and resolve
  mismatches against a fresh export. Use DataHandler via the command. Repeat the preview
  after applying to verify zero changes. Never fix a seed by editing only its database rows.

## Compose a showcase page

Use `docs/content/style-guide.md` and the site package's `Data/Content/canon.yaml`.
Use the appropriate editorial workflow for news, events, minutes or reports. Put the reader's
task first. Check facts and image credits. Keep review notes out of all public fields.
In English limit page titles to 50 characters, headings to 60 characters and eight words,
button labels to 24 characters and three words, and sentences to 25 words.

Follow a neighboring page's `ShowcasePage` shape. Supply title, navTitle, slug, parentSlug,
abstract, description and ordered content. Register the page after its parent in the
subpages sequence, add a discoverable link and include any changed referring page in scope.
Check the block's `config.yaml`, fixture and Fluid template for typeName, required fields,
collections and rich text. Reuse an existing block. For example, inside the content array:

```php
ShowcaseBlocks::block('desiderio_benefitcards', [
    'header' => 'Choose a writing task',
    'columns' => '2',
    'items' => [[
        'title' => 'Find a skill',
        'description' => '<p>Search by the task you want to complete.</p>',
        'link' => '{{page:ai/agentic-skills/find}}',
    ]],
]),
```

Use the seeder's slug placeholders for links in showcase sources. Preserve existing
`t3://` links in exported payloads. Keep identifiers, placeholders and HTML intact in
`Resources/Private/Data/Translations/desiderio/{de,zh,hu}.d/<topic>.json` in the site
package. Match exact English source strings, including markup.

## Prove the scoped change

1. Lint PHP with `ddev exec php -l`. Pass JSON fixtures or payloads to
   `ddev exec php packages/site_package/Build/Scripts/lint-copy.php --site=desiderio`.
   For PHP seed data use a static method and preserve namespace separators. For example,
   `ddev exec --raw php packages/site_package/Build/Scripts/lint-copy.php --site=desiderio '--php=Webconsulting\Desiderio\Data\Showcase\ShowcaseSkillGroups::writingSkills'`.
   Confirm root 505 against the current site. For example,
   preview only the skills hub with
   `ddev exec vendor/bin/typo3 desiderio:styleguide:seed --parent=505 --pages=/ai/agentic-skills --dry-run`.
2. A reseed replaces content including translations. Verify the matched pages, protect any
   local edits and ensure the restore sources exist. Run one seed at a time. Only for a
   requested local content write repeat the scoped command without `--dry-run`. Record
   the actual UIDs printed under `Reseeded pages`. Restore affected overlays and films in
   the order in `seeding.md`, scoped to the changed pages.
3. Substitute those UIDs in
   `ddev exec vendor/bin/typo3 sitepackage:content:translate --site=desiderio --pages=<uids> --dry-run --fail-on-missing`.
   Resolve missing strings, run the scoped translation without `--dry-run`, then repeat
   the preview. Check each locale for missing or duplicated blocks and broken destinations.
4. Run `ddev exec vendor/bin/typo3 sitepackage:content:audit --site=desiderio --details`.
   Compare findings with the baseline. Report source files by repo, affected pages, locales,
   commands, observed results and unresolved gaps. Distinguish a preview from applied work.

## Gotchas

A scoped seed skips menu placement. Verify the parent and navigation separately. Avoid
a full seed to fix one page. Never run the blog demo seeder without an explicit root.
For a translation-only fix, update the memory and run scoped translation directly.

## Credits and copyright

This webconsulting workflow builds on [AI-Assisted Writing](https://docs.typo3.org/m/typo3/guide-contentandmarketing/main/en-us/Content/AiAssistedWriting/Index.html)
in the *TYPO3 Content and Marketing Guide*. Thank you to **Mathias Bolt Lesniak**
for the [original writing workflows](https://github.com/TYPO3-Documentation/TYPO3CMS-Guide-ContentAndMarketing/blob/058a85e3372998f590a80fa3caf68654a135cbb7/Documentation/Content/AiAssistedWriting/Index.rst),
to **Felicity Brand** (Open Strategy Partners) for developing and testing them with him,
and to the TYPO3 Content Group and Marketing Team for their editorial work.
Original guide © TYPO3 Project Contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The original lab workflow above connects the guide’s editorial review to Desiderio seeds and translations.
Original repository: https://github.com/dirnbauer/typo3-skills
[Skill source](https://github.com/dirnbauer/typo3-skills/tree/main/skills/typo3-desiderio-content)
© 2026 webconsulting.at / Kurt Dirnbauer, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
