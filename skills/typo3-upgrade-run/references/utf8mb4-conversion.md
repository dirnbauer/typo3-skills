# Legacy `utf8mb3` to `utf8mb4` database conversion

Older TYPO3 databases migrated from TYPO3 8–12 often still have `utf8mb3` (`utf8`) text columns
while TYPO3 14 connects with `charset: utf8mb4`. When a visitor or crawler requests a URL
containing a 4-byte UTF-8 character (such as an emoji `/%F0%9F%A7%90`) or an editor saves an emoji,
MariaDB/MySQL fails with:

```text
Illegal mix of collations (utf8mb3_unicode_ci,IMPLICIT) and (utf8mb4_unicode_ci,COERCIBLE) for operation 'in'
```

## Contents

- [Why `defaultTableOptions` alone does not fix this](#why-defaulttableoptions-alone-does-not-fix-this)
- [Detection at intake or migration](#detection-at-intake-or-migration)
- [Safe conversion rules](#safe-conversion-rules)
- [Staging and production procedure](#staging-and-production-procedure)
- [Verification and rollback](#verification-and-rollback)

## Why `defaultTableOptions` alone does not fix this

Setting `DB.Connections.Default.defaultTableOptions` to `utf8mb4` / `utf8mb4_unicode_ci` in
`config/system/settings.php` only changes the **table default** for newly created columns. Existing
`utf8mb3` columns stay `utf8mb3` during `database:updateschema`, and the emoji URL crash remains.
Convert affected columns explicitly. Prefer column-level `MODIFY` with the original type,
nullability, default and comment. A blanket `CONVERT TO CHARACTER SET` can widen `TEXT`
and change deliberate binary or ASCII collations. Compare the resulting definitions.

## Detection at intake or migration

Run this read-only SQL check inside DDEV (and on staging during readiness review) to detect any
legacy `utf8`/`utf8mb3` tables or columns:

```sql
SELECT TABLE_NAME, COLUMN_NAME, CHARACTER_SET_NAME, COLLATION_NAME
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = DATABASE()
  AND CHARACTER_SET_NAME IN ('utf8', 'utf8mb3')
ORDER BY TABLE_NAME, ORDINAL_POSITION;
```

Also check table defaults (`information_schema.TABLES` where `TABLE_COLLATION LIKE 'utf8\_%' OR
TABLE_COLLATION LIKE 'utf8mb3\_%'`) and `DB.Connections.Default.charset` in
`config/system/settings.php`. Verify `SELECT @@character_set_connection` through the actual
TYPO3 connection in each environment. A three-byte staging connection can mask a live failure.

## Safe conversion rules

Build or run an idempotent TYPO3 CLI command (with dry-run default and `--execute` opt-in) that
enforces all five safety invariants:

1. **Dry-run by default:** Preview affected tables/columns (and print SQL under `-v`) without
   mutating anything unless `--execute` is passed.
2. **Duplicate unique-key preflight:** Changing collation (for example `utf8mb3_general_ci` →
   `utf8mb4_unicode_ci`, where `ss`/`ß` or accented characters can fold equal) can collide on
   `UNIQUE` indexes. Check every unique index across affected tables **before** altering any table
   and abort cleanly if any duplicate key would arise.
3. **Preserve binary and ASCII hash columns:** Leave `JSON` / `utf8mb4_bin` columns and `ascii_bin`
   hash columns untouched — never blindly overwrite binary collations with `utf8mb4_unicode_ci`.
4. **Index key length.** Rehearse the full schema on the same engine version and row format.
   Check composite and prefix indexes against the actual byte limit after conversion.
5. **Resumable conversion.** Check table defaults and column definitions independently.
   Change only a legacy default when all columns already match. If only the columns are
   legacy, convert them even when the default is correct. A second preview should be empty.

## Staging and production procedure

Always rehearse on DDEV first, then staging, and only on live after staging approval:

1. **Check disk headroom and flush large disposable caches:** Table rebuilds copy table data on disk
   and take metadata locks. Avoid concurrent edits and truncate disposable `cache_*` tables on large
   installations first.
2. **Take a verified backup before executing:**
   ```bash
   set -euo pipefail
   umask 077
   mkdir -p ~/db-backups
   BACKUP=~/db-backups/before-utf8mb4-$(date +%Y%m%d-%H%M).sql.gz
   vendor/bin/typo3 database:export -c Default -- --single-transaction --quick --hex-blob | gzip > "$BACKUP" \
     && gzip -t "$BACKUP" && zcat "$BACKUP" | tail -1
   ```
   Confirm the last line is `-- Dump completed on …`.
3. **Preview:** run the conversion command without `--execute` and verify the table/column list.
4. **Convert:** run with `--execute`, update `DB.Connections.Default.charset` to `utf8mb4` in
   `settings.php` if not already set, and run `vendor/bin/typo3 cache:flush`.
5. **Re-run preview:** confirm zero tables/columns remain to convert.

## Verification and rollback

- **Emoji URL probe.** Confirm a known article returns `200`, then append a single
  `/%F0%9F%A7%90` suffix after trimming any trailing slash. Expect `404` and zero new
  `Illegal mix of collations` entries. A preview bot can request this path even when the
  stored slug is clean. Check the stored value before suggesting an editorial correction.
- **Frontend & search smoke:** Verify homepage, detail page, list/pagination and search.
- **Backend round-trip.** Save 🧐 in the body of a hidden disposable record on DDEV or staging.
  Reopen it in the backend, verify the same character and remove the fixture. Report this check
  as pending if access is missing. A URL probe alone cannot verify editor saves.
- **Rollback:** Stop writes, verify `gzip -t "$BACKUP"`, re-import the backup, restore the prior
  connection charset if changed, and flush caches.
