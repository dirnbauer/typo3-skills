<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: Lufox Digital GmbH -->

# TYPO3 v13 → v14.3 LTS — Project (Instance) Upgrade Playbook

**Release:** v14.3 LTS, 2026-04-21. **Free support:** bugfix until 2027-12-31, security until 2029-06-30.

**Scope:** deployed instance migration — site config, TypoScript, templates, Docker, DB. For extension code migration, see `typo3-extension-upgrade` skill.

Landing page with the full v14 reference: <https://lufox-digital.github.io/typo3-conformance-skill/>

---

## 0. Preflight

- **PHP**: 8.2 floor, 8.5 ceiling. If host runtime is < 8.2, bump the base image first.
- **Database**: MariaDB ≥ 10.4.3, MySQL ≥ 8.0.17, PostgreSQL ≥ 10, SQLite ≥ 3.8.3.
- **Composer**: ≥ 2.1.
- **Disk**: tear-down and rebuild `_processed_/` after upgrade; budget a few GB free.
- Snapshot the instance (DB + `fileadmin/` + config) before proceeding.

## 1. Docker / infrastructure bumps

| Component | v13 → v14 |
|---|---|
| PHP runtime image | bump to PHP 8.2+ (recommend 8.4) |
| ImageMagick | still required — re-verify in new image |
| OS base (Alpine/Debian) | refresh to current security release |
| nginx/Apache | no v14-specific changes |

If you use Lufox's `support-typo3-14-t3re` runtime image, rebuild it against the 14.3 release.

## 2. composer upgrade

```bash
# 1. Group every typo3/cms-* (and typo3/minimal) constraint by its current value
jq -r '(.require // {}), (."require-dev" // {}) | to_entries[]
  | select(.key | startswith("typo3/cms-") or . == "typo3/minimal") | "\(.value) \(.key)"' composer.json | sort

# 2. Raise every package on the old core line in one go
old='^13.4'; new='^14.3'
jq -r --arg old "$old" '.require // {} | to_entries[]
  | select((.key | startswith("typo3/cms-") or . == "typo3/minimal") and .value == $old) | .key' composer.json \
  | sed "s/\$/:$new/" | xargs -r composer require --no-update
jq -r --arg old "$old" '."require-dev" // {} | to_entries[]
  | select((.key | startswith("typo3/cms-") or . == "typo3/minimal") and .value == $old) | .key' composer.json \
  | sed "s/\$/:$new/" | xargs -r composer require --dev --no-update

# 3. Resolve
composer update -W --with-all-dependencies
```

- Raise **all** `typo3/cms-*` constraints that follow the core line, not `typo3/cms-core` alone; a project requires 20 to 30 of them. The metapackage `typo3/minimal` follows the core line too, and a project that requires only it would otherwise stay on v13. Every core-line package requires `typo3/cms-core` at exactly its own version (`typo3/cms-backend` 13.4.20 requires `typo3/cms-core` 13.4.20), so one package left on `^13.4` makes step 3 fail with a dependency conflict. On a later minor raise (`^14.0` to `^14.3`) the leftovers still resolve, but the file then states a floor the project no longer supports.
- Step 2 selects by the **current value**, not by the name, so packages with their own version line stay untouched: `typo3/cms-introduction`, `typo3/cms-cli`, `typo3/cms-composer-installers`. If step 1 shows core-line packages on a different value (`^13.4.10`, `13.4.*`), run step 2 again with that value as `old`.
- Run step 1 again before committing: no package that follows the core line may still show the old value.

- v14 requires a `composer.json` in classic mode (#108310). Composer projects already have one.
- `ext_emconf.php` is deprecated for extension metadata (#108345) — not your concern here, but any local extension with only `ext_emconf.php` should be flagged to the extension team.

### Deploying an extension change to the running instance

**A DI change is never hot-fixed by copying vendor files.** Copying changed files into `vendor/` and running `typo3 cache:flush` is survivable for a code-only change (a method body, a constant). It is not for a change that adds a service definition or a constructor argument (`Configuration/Services.yaml` plus a class constructor): the compiled container no longer matches the code, every request returns a tiny error body, and `typo3 cache:flush` prints its usage instead of running, because the console cannot build the container either. Recovery is copying the original files back (from the extension's repository, `git show <installed ref>:<file>`, or from the released package of the installed version) and flushing again. Deploy such a change the regular way: merge it, `composer update <package>` on the instance, then `typo3 extension:setup` and `typo3 cache:flush`. `extension:setup` boots the full container, so a broken definition fails there instead of in the frontend. Prove the change before the merge with the extension's test suite, not on the instance.

**Running composer when the runtime image has none.** Use a build image with composer and git against the same app volume, run as root with the entrypoint overridden when the image's entrypoint drops to the web user:

```bash
docker run --rm -u 0 --entrypoint composer \
  -v <app-volume>:/var/www -w /var/www \
  -e COMPOSER_HOME=/tmp/composer -e COMPOSER_ALLOW_SUPERUSER=1 \
  -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0='*' \
  <build-image> update <vendor/package> --with-all-dependencies --no-interaction --dry-run
```

- Do not mount an SSH agent socket, a key or a token into that container to reach private VCS repositories: whatever runs in it, package code included, can use the credential. Resolve private dependencies where the credential already lives, in the CI or build pipeline that produces `composer.lock` and `vendor/`, and deploy that result.
- `--dry-run` first, then the same command without it: the dry run changes neither `vendor/` nor `composer.lock`. Add `--ignore-platform-req=ext-…` only for extensions the build image lacks but the runtime image has.
- `safe.directory` avoids git's "dubious ownership" refusal on vendor checkouts owned by the app user.
- Composer as root writes root-owned files: afterwards `find /var/www -user 0 -exec chown <app-uid>:<app-gid> {} +`, then run `extension:setup`, `database:updateschema` and `cache:flush` as the web user.
- A source-installed package with an earlier on-instance hotfix blocks the update (`VcsDownloader … Source directory … has uncommitted changes`). Diff the hotfix against the target ref first; only when the target already contains it, discard it with `git checkout -- <file>` inside that vendor directory, in the same container run as the update.
- Check the result over the canonical HTTPS URL; an HTTP alias that redirects answers 301 and proves nothing about the page.

### nr-image-optimize: check what is left before you upgrade it

Most of what this extension was installed for became core during the v14 cycle. Verified against the 14.3 source, not against release notes:

| What it was installed for | Core 14 |
|---|---|
| WebP/AVIF output for processed images | `GFX/imageFileConversionFormats`, core since **14.0** (`GraphicalFunctions::…`) |
| Responsive `srcset` with width descriptors (`400w`) | `f:image.srcset`, core since **14.2** (Feature #102215) |
| Retina / high-DPI variants (`2x`) | same ViewHelper — the density descriptor is what "Retina" means |
| `<source srcset=…>` inside `<picture>` | shown as an intended use in that feature's own changelog |

What core still does **not** have, and the only reasons to keep the extension:

- **lossless post-optimisation** — optipng, jpegoptim, gifsicle. No equivalent anywhere in core.
- **on-demand generation through a `/processed/` middleware** — core generates variants while rendering, not on request. If a project depends on that delivery architecture, it is an architecture decision, not an image-format one.

Convenience, not capability: the extension's `SourceSetViewHelper` emits the whole `<picture>` block in one tag. With core you assemble `<picture>` in Fluid around `f:image.srcset`. That is markup you write once, not a feature you lose.

Note that "we need it for Retina and WebP" was a correct argument under v12/v13 and stopped being one in 14.2. Expect to meet it in existing project plans written before that release — check the version the argument was made against.

Set the format conversion in `additional.php`:

```php
$GLOBALS['TYPO3_CONF_VARS']['GFX']['imageFileConversionFormats'] = ['svg' => 'svg', 'default' => 'webp'];
```

The encoders still have to exist in the image: imagick and GD both built with WebP and AVIF, and AVIF needs ImageMagick's HEIF coder. Without a working AVIF delegate ImageMagick writes an empty `.avif` instead of failing, so assert real bytes rather than capability flags.

## 3. Site Sets (v13+ — unchanged in v14)

If the v13 site already uses Site Sets, no changes needed. Site configurations are now included in `site:show` import/export (Feature #109340 lands in v14.2). Route enhancers can now ship inside Site Sets (Feature #107837 in v14.1).

## 4. Install Tool / setup

- **`typo3/install.php` removed** — integrated into backend routing (#107536). Existing bookmarks pointing at `/typo3/install.php` need updating to the new backend path. BC is maintained via redirect for most setups.
- **`install:password:set`** CLI (Feature #104058) — unattended install admin password rotation.

## 5. Post-upgrade wizards

### Important #109585 — serialized credential data

**Applies to any site that ran v14.2 (at any point)**. Password changes during v14.2 runtime may have persisted serialized plaintext into `be_users.uc` / `user_settings`.

- Install Tool → Upgrade → Upgrade Wizards
- Wizard auto-appears when applicable
- It unserializes, strips password fields, re-serializes

**Skip**: sites upgrading v13 → v14.3 directly.

### HMAC rotation (#106307)

HMAC algorithm strengthened SHA1 → SHA256 family. Invalidates any HMACs persisted before the upgrade:

- One-time tokens (e.g. password-reset tokens, form tokens)
- Signed serialized payloads in custom extensions

Action: force regeneration at next use (or flush proactively if safe).

### EXT:form: file-based forms move to the database (#108653)

Since 14.2 EXT:form stores forms in the database, and file mount storage is deprecated. The upgrade wizard `formFileFormsToDatabaseMigration` moves the YAML forms from the file mounts into the database and rewrites the `tt_content` references.

**The wizard is invisible on the command line.** `vendor/bin/typo3 upgrade:list` does not list it, and `upgrade:run` finds nothing to do. The backend still shows it as pending: Reports says the upgrade is incomplete, and Install Tool → Upgrade Wizards lists it. A scripted upgrade therefore leaves the forms in the file mounts without any error.

Cause, read in 14.3.10: listing the forms goes through the Extbase ConfigurationManager, which needs a server request. The CLI has none, so the ConfigurationManager throws `NoServerRequestGivenException`. `FileFormsToDatabaseUpgradeWizard::getFileBasedForms()` catches every exception, logs the warning "Could not list file-based forms" and returns an empty list, so `updateNecessary()` returns false. `TransferFormDefinitionCommand::execute()` builds a request itself for exactly this reason (see its `@todo`).

Before you migrate, check whether file mounts separate forms by backend user group. Database storage does not keep that isolation: it relies on table permissions, so every backend user with access to `form_definition` sees all database-stored forms. The changelog of #108653 recommends not migrating such an installation until a dedicated access control exists.

Fix: run the wizard from the backend, or migrate with the transfer command, which works on the CLI:

```bash
# list what would move
vendor/bin/typo3 form:definition:transfer --source=filemount --target=database --dry-run
# move one form; repeat per identifier
vendor/bin/typo3 form:definition:transfer --source=filemount --target=database --move -f <identifier>
```

Run the move once per identifier. The wizard skips a form whose identifier already exists in the database. The transfer command does not skip it: it stores a second copy as `<identifier>_1`. The command rewrites the form references in `tt_content` only; it updates no other table. Before `--move` deletes the YAML files, search your own tables and extensions for stored persistence identifiers (`1:/forms/…`). Check the Reports module afterward. It shows the upgrade as complete once no file-based form is left.

## 6. Frontend theme migration (optional)

v14.1 introduced **Camino** as a self-contained default theme (#108539). Four color schemes, configurable nav/footer. Alternative to `bootstrap-package`:

- Opt-in per site: add Camino dependency in `Configuration/Sites/<id>/config.yaml`.
- Camino will move to TER / Packagist in v15, not bundled with core forever.
- Existing bootstrap-package sites stay on bootstrap-package (no forced migration).

## 7. Backend UI changes (operator awareness)

- Redesigned DocHeader (breadcrumb + unified lang selector).
- Modal migrated to native `<dialog>` (#107443) — accessibility improvement.
- Bookmark manager replaces shortcuts (#108796).
- QR Code module (#107756) and Short URL module (#108826) via redirect system.
- Bootstrap Modal → native dialog breaks any custom JS that invoked `Modal.advanced` — verify extension vendors.
- Dark/Light mode in CKEditor RTE enabled by default (#106964).

## 8. TypoScript cleanups (deprecations → removals)

Removed in v14.0 (fix before cutover):

- `<INCLUDE_TYPOSCRIPT: ...>` → `@import`
- `TypoScript condition getTSFE()` removed (#107473)
- `config.tx_extbase.persistence.updateReferenceIndex` (#106041) — remove
- TSconfig `options.pageTree.backgroundColor` — use CSS custom properties
- `$GLOBALS['TYPO3_CONF_VARS']['BE']['defaultPageTSconfig']` + `defaultUserTSconfig` — use site-level TSconfig
- Plugin subtypes: `tt_content.list_type` is gone, `list_type` plugin registrations must become CType-only

New opt-in required:

- TypoScript/TSconfig callables (`userFunc`) require explicit allow-listing (#108054)

## 9. v15-preparation (fix in v14 cycle before v15)

`ext_tables.php` deprecated in v14.3 (#109438). Even for project-level configurations that live in a "sitepackage" extension, split `ext_tables.php` into:

- `Configuration/Backend/Modules.php`
- `Configuration/Backend/Routes.php`
- `ext_localconf.php` (`ExtensionManagementUtility::addUserSetting()` — the Setup module API, not a TCA override)
- `Configuration/TCA/Overrides/pages.php` (`allowedRecordTypes`)

## 10. Smoke tests after cutover

```bash
# FE render: assert a marker only your sitepackage emits, not status + <title>
curl -fsS https://site/ | grep -c 'class="page-content"'
# BE login
curl -si https://site/typo3/ | head -5
# Processed images exist
ls public/fileadmin/_processed_/ | wc -l
# No deprecations in log
grep -ic deprecat var/log/typo3_*.log

# DB: no leftover sys_template root=1 records
ddev mysql -e "SELECT uid, pid, title FROM sys_template WHERE root=1 AND deleted=0"
# without DDEV: read user and password from an option file, not from -p on the
# command line, where the process list and the shell history expose them
mysql --defaults-extra-file=/path/to/client.cnf ${DB_NAME} -e '...'
```

"HTTP 200 + a non-empty `<title>`" does not prove the sitepackage rendered.
The TYPO3 installer (`typo3 setup` or the web installer) creates a site with
default rendering that answers 200 with the page title and a welcome message:
a root `sys_template` "Main TypoScript Rendering" (`clear=3`, its own
`page = PAGE`) on 13.4 and 14.0, a
`config/sites/<identifier>/setup.typoscript` with `page = PAGE` on 14.3. If
the installer ever ran against the instance, check both places before
trusting the render. Replace `page-content` above with a class, id or skip
link from your own layout.

A database kept in a bind-mounted host directory survives
`docker compose down -v`: the flag removes named and anonymous volumes, not
bind mounts. A stray `sys_template` record therefore survives such a "reset";
run the `sys_template` query again instead of assuming a clean database.

## 11. LTS support window (operational)

| Version | Bugfix end | Security end |
|---|---|---|
| **v14.3 LTS** (today's cutover target) | 2027-12-31 | 2029-06-30 |
| v13 LTS | 2027-10-31 (approx.) | +ELTS |
| v12 LTS | 2026-04-30 (ended) | +ELTS |
| v11.5 | 2024-10 (ended) | +ELTS 2028-10-31 |

**Do not upgrade a production site to v14.0/14.1/14.2 in the sprint window** — those releases lost support when 14.3 shipped.

---

## Sources

- [TYPO3 Core Changelog 14.x](https://docs.typo3.org/c/typo3/cms-core/main/en-us/Changelog-14.html)
- [Important #109585 — Serialized credential data](https://docs.typo3.org/c/typo3/cms-core/main/en-us/Changelog/14.3/Important-109585-SerializedCredentialDataInBeUsersDatabaseTable.html)
- [Feature #108653 — Database storage for EXT:form](https://docs.typo3.org/c/typo3/cms-core/main/en-us/Changelog/14.2/Feature-108653-DatabaseStorageForFormExtension.html)
- [Deprecation #109438 — ext_tables.php](https://docs.typo3.org/c/typo3/cms-core/main/en-us/Changelog/14.3/Deprecation-109438-ExtTablesPhpInExtensions.html)
- [Feature #108539 — Camino default theme](https://docs.typo3.org/c/typo3/cms-core/main/en-us/Changelog/14.1/Feature-108539-Default-Theme-Camino.html)
- [Important #107536 — Install Tool backend routing](https://docs.typo3.org/c/typo3/cms-core/main/en-us/Changelog/14.0/Important-107536-InstallToolNowAdaptsToBackendLoginRouting.html)
- [TYPO3 Maintenance Release Schedule](https://typo3.com/typo3-cms/development-roadmap/maintenance-releases)
