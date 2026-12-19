<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: Lufox Digital GmbH -->

# Functional Testing in TYPO3

Functional tests verify components that interact with external systems like databases, using a full TYPO3 instance.

## When to Use Functional Tests

- Testing database operations (repositories, queries)
- Controller and plugin functionality
- Hook and event implementations
- DataHandler operations
- File and folder operations
- Extension configuration behavior

For transaction rollback, worker termination and overlapping requests, use
[crash-and-concurrency-testing.md](crash-and-concurrency-testing.md). A mock
expectation on `beginTransaction()` or `rollBack()` does not establish what the
database actually persisted.

## Base Class

All functional tests extend `TYPO3\TestingFramework\Core\Functional\FunctionalTestCase`:

```php
<?php

declare(strict_types=1);

namespace Vendor\Extension\Tests\Functional\Domain\Repository;

use TYPO3\TestingFramework\Core\Functional\FunctionalTestCase;
use Vendor\Extension\Domain\Model\Product;
use Vendor\Extension\Domain\Repository\ProductRepository;

final class ProductRepositoryTest extends FunctionalTestCase
{
    protected ProductRepository $subject;

    protected array $testExtensionsToLoad = [
        'typo3conf/ext/my_extension',
    ];

    protected function setUp(): void
    {
        parent::setUp();
        $this->subject = $this->get(ProductRepository::class);
    }

    /**
     * @test
     */
    public function findsProductsByCategory(): void
    {
        $this->importCSVDataSet(__DIR__ . '/../Fixtures/Products.csv');

        $products = $this->subject->findByCategory(1);

        self::assertCount(3, $products);
    }
}
```

## Gotcha: a green functional suite can prove nothing

A passing functional run is not proof the tests ran. Three ways CI stays green while nothing is verified — check for all three:

1. **A wrapped `setUp` swallows a broken environment into a skip.** A base class that guards `parent::setUp()` like this:

   ```php
   protected function setUp(): void
   {
       try {
           parent::setUp();
       } catch (\Throwable $e) {
           self::markTestSkipped('Failed to initialize functional test: ' . $e->getMessage());
       }
   }
   ```

   turns an **unreachable database** — or a broken fixture, or a TCA error — into `OK, Tests: 25, Assertions: 0, Skipped: 25`, exit 0. The suite tested nothing and CI is green. Proven: pointing the run at a not-yet-ready MariaDB produced exactly that. Prefer letting the environment failure fail the test (keep only a deliberate "no database configured" skip, and put that check *before* `parent::setUp()`), and **gate the run on assertion count, not exit code** — `Assertions: 0` across the suite means it proved nothing.

2. **A coverage flag that never reaches the runner.** `composer ci:test:php:functional -- --coverage-clover=cov.xml` silently produces no file if the composer script wraps its command in `sh -c '… runTests.sh …'` — composer appends the args *after* the quoted string, so they become `$0`/`$@` of the wrapper and never reach `runTests.sh` (nor the PHPUnit it drives). Forward them: `sh -c '… runTests.sh … "$@"' --`. (One extension uploaded no coverage for three months this way.)

3. **A coverage config with no `<source>`.** Even with the flag, PHPUnit answers `No filter is configured, code coverage will not be processed` and writes nothing unless `FunctionalTests.xml` has a `<source>` block. And because the Codecov step runs with `fail_ci_if_error: false`, uploading a file that was never written never fails. **Verify coverage actually lands** (the Codecov commit/flag updates), don't assume a green upload step means it worked.

The through-line: **success reported ≠ behaviour proven.** Gate on a produced artifact (assertions, a non-empty clover), not on exit 0.

## Test Database

Functional tests use an isolated test database:

- Created before test execution
- Populated with fixtures
- Destroyed after test completion
- Supports: MySQL, MariaDB, PostgreSQL, SQLite

### Database Configuration

Set via environment or `FunctionalTests.xml`:

```xml
<php>
    <env name="typo3DatabaseDriver" value="mysqli"/>
    <env name="typo3DatabaseHost" value="localhost"/>
    <env name="typo3DatabasePort" value="3306"/>
    <env name="typo3DatabaseUsername" value="root"/>
    <env name="typo3DatabasePassword" value=""/>
    <env name="typo3DatabaseName" value="typo3_test"/>
</php>
```

### One driver cannot prove driver-dependent code

A suite pinned to one `typo3DatabaseDriver` passes code that only works on that driver. `Connection::executeStatement('SELECT …')` returns a row count on `mysqli` and nothing usable elsewhere — `pdo_mysql` returns `0` and blocks the connection, `pdo_sqlite` returns the previous write's change count — so `isRegistered()`-style lookups built on it stay green under `mysqli` before *and* after the fix (TER !932). When a change hinges on driver behaviour, run the real method against each driver once. It does not need the testing framework; three settings get TYPO3's `ConnectionPool` going in a plain script:

```php
require 'vendor/autoload.php';
use TYPO3\CMS\Core\Database\{ConnectionPool, DriverMiddlewareService};
use TYPO3\CMS\Core\Service\DependencyOrderingService;
use TYPO3\CMS\Core\Utility\GeneralUtility;

$GLOBALS['TYPO3_CONF_VARS']['DB']['Connections']['Default'] = $config; // ['driver' => 'pdo_sqlite', 'path' => '/tmp/p.sqlite'], …
$GLOBALS['TYPO3_CONF_VARS']['DB']['globalDriverMiddlewares'] = [];
GeneralUtility::addInstance(DriverMiddlewareService::class, new DriverMiddlewareService(new DependencyOrderingService()));

$conn = GeneralUtility::makeInstance(ConnectionPool::class)->getConnectionByName('Default');
$conn->executeStatement('CREATE TABLE …');
$conn->executeStatement("INSERT INTO … VALUES (…)"); // not $conn->insert(): it needs the CacheManager
var_dump((new \Vendor\Ext\Api\Subject('key'))->methodUnderTest());
```

Run it per driver in a `php:<version>-cli` container, once with the old class (`require` a `git show <base>:<file>` copy before the autoloader can load the new one) and once with the new. A table of key × driver × old/new is the evidence the single-driver suite cannot give. What each driver needs in that image:

| Driver | Extension | Database |
|---|---|---|
| `mysqli`, `pdo_mysql` | `docker-php-ext-install mysqli pdo_mysql` | a throwaway `mariadb` container on the same network |
| `pdo_sqlite` | built into the official image | none — `'path' => '/tmp/x.sqlite'` |
| `pdo_pgsql` | `apt-get install -y libpq-dev && docker-php-ext-install pdo_pgsql` | a throwaway `postgres` container |

## Database Fixtures

> **Migration note (`typo3/testing-framework` v9):** the legacy XML loader `importDataSet()` was removed and replaced by `importCSVDataSet()`. Convert XML fixtures to CSV: one row per record, a leading `,"uid","pid",...` header line per table, and a quoted table-name row above each table. The CSV loader is stricter about column order and quoting -- see the rules below. Extensions on `typo3/testing-framework: ^8.2 || ^9.0` should standardise on CSV so the same fixtures work on TYPO3 v12, v13 and v14.

### CSV Format

Create fixtures in `Tests/Functional/Fixtures/`:

```csv
"pages"
,"uid","pid","title","doktype"
,1,0,"Root",1
,2,1,"Products",1
,3,1,"Services",1
```

```csv
"tx_myext_domain_model_product"
,"uid","pid","title","price","category"
,1,2,"Product A",10.00,1
,2,2,"Product B",20.00,1
,3,2,"Product C",15.00,2
```

**CSV fixture format rules:**

1. **First row is the table name** (quoted): `"pages"`, `"tx_myext_domain_model_product"`
2. **Second row is the column header** (leading comma, quoted column names): `,"uid","pid","title"`
3. **Data rows** start with a leading comma: `,1,0,"Root",1`
4. **Foreign key references must be consistent**: if a product references `pid=2`, a pages fixture must contain `uid=2`. Inconsistent references cause silent test failures where records appear missing.
5. **Multiple tables can share a single CSV file** by repeating the table-name + header pattern

### Import Fixtures

```php
/**
 * @test
 */
public function findsProducts(): void
{
    // Import fixture
    $this->importCSVDataSet(__DIR__ . '/../Fixtures/Products.csv');

    // Test repository
    $products = $this->subject->findAll();

    self::assertCount(3, $products);
}
```

### Multiple Fixtures

```php
protected function setUp(): void
{
    parent::setUp();

    // Import common fixtures
    $this->importCSVDataSet(__DIR__ . '/../Fixtures/pages.csv');
    $this->importCSVDataSet(__DIR__ . '/../Fixtures/be_users.csv');

    $this->subject = $this->get(ProductRepository::class);
}
```

## Dependency Injection

Use `$this->get()` to retrieve services:

```php
protected function setUp(): void
{
    parent::setUp();

    // Get service from container
    $this->subject = $this->get(ProductRepository::class);
    $this->dataMapper = $this->get(DataMapper::class);
}
```

## Testing Extensions

### Load Test Extensions

```php
// Composer package name format — use 'vendor/extension-name' from composer.json
protected array $testExtensionsToLoad = [
    'vendor/my-extension',
    'vendor/dependency-extension',
];
```

**Important:** Always use the `vendor/extension-name` pattern matching the `name` field in the extension's `composer.json`. This is the only format that works reliably across all testing setups (local, CI, DDEV). The legacy `typo3conf/ext/my_extension` path format is deprecated and should not be used in new tests.

### Core Extensions

```php
protected array $coreExtensionsToLoad = [
    'form',
    'workspaces',
];
```

### Load ALL hard dependencies (or the bootstrap fails cryptically)

`coreExtensionsToLoad` / `testExtensionsToLoad` must include **every** TYPO3
extension your extension hard-depends on — both the `ext_emconf.php`
`constraints.depends` AND every `typo3/cms-*` in the composer `require`
(composer-only extensions on v14.3 derive their dependencies from `require`; see
the typo3-conformance skill's ext_emconf migration notes).

If a declared dependency is not loaded, the package graph is unsatisfiable, the
DI container falls back to the **failsafe container**, and the real cause is
hidden behind a misleading error:

```
TYPO3\CMS\Core\DependencyInjection\NotFoundException:
  Container entry "TYPO3\CMS\Core\Configuration\Extension\ExtTablesFactory" is not available.
```

When you see that `ExtTablesFactory` / failsafe-container error, the fix is almost
always "a declared dependency is not loaded" — add it to `coreExtensionsToLoad`.
(Example: an extension that requires `typo3/cms-reports` for a Reports status
provider must list `'reports'` in **every** functional test's `coreExtensionsToLoad`,
not just one.)

## Site Configuration

Create site configuration for frontend tests:

```php
protected function setUp(): void
{
    parent::setUp();

    $this->importCSVDataSet(__DIR__ . '/../Fixtures/pages.csv');

    $this->writeSiteConfiguration(
        'test',
        [
            'rootPageId' => 1,
            'base' => 'http://localhost/',
        ]
    );
}
```

## Frontend Requests

Test frontend rendering:

```php
use TYPO3\TestingFramework\Core\Functional\Framework\Frontend\InternalRequest;

/**
 * @test
 */
public function rendersProductList(): void
{
    $this->importCSVDataSet(__DIR__ . '/../Fixtures/pages.csv');
    $this->importCSVDataSet(__DIR__ . '/../Fixtures/Products.csv');

    $this->writeSiteConfiguration('test', ['rootPageId' => 1]);

    $response = $this->executeFrontendSubRequest(
        new InternalRequest('http://localhost/products')
    );

    self::assertStringContainsString('Product A', (string)$response->getBody());
}
```

## Testing DataHandler Hooks (SC_OPTIONS)

Test DataHandler SC_OPTIONS hook integration with real framework:

```php
<?php

declare(strict_types=1);

namespace Vendor\Extension\Tests\Functional\Database;

use TYPO3\CMS\Core\DataHandling\DataHandler;
use TYPO3\TestingFramework\Core\Functional\FunctionalTestCase;
use Vendor\Extension\Database\MyDataHandlerHook;

final class MyDataHandlerHookTest extends FunctionalTestCase
{
    protected array $testExtensionsToLoad = [
        'typo3conf/ext/my_extension',
    ];

    protected array $coreExtensionsToLoad = [
        'typo3/cms-rte-ckeditor', // If testing RTE-related hooks
    ];

    protected function setUp(): void
    {
        parent::setUp();

        $this->importCSVDataSet(__DIR__ . '/Fixtures/pages.csv');
        $this->importCSVDataSet(__DIR__ . '/Fixtures/tt_content.csv');
    }

    private function createSubject(): MyDataHandlerHook
    {
        // Get services from container with proper DI
        return new MyDataHandlerHook(
            $this->get(ExtensionConfiguration::class),
            $this->get(LogManager::class),
            $this->get(ResourceFactory::class),
        );
    }

    /**
     * @test
     */
    public function processDatamapPostProcessFieldArrayHandlesRteField(): void
    {
        $subject = $this->createSubject();

        $status     = 'update';
        $table      = 'tt_content';
        $id         = '1';
        $fieldArray = [
            'bodytext' => '<p>Test content with <img src="image.jpg" /></p>',
        ];

        /** @var DataHandler $dataHandler */
        $dataHandler = $this->get(DataHandler::class);

        // Configure TCA for RTE field
        /** @var array<string, mixed> $tcaConfig */
        $tcaConfig = [
            'type'           => 'text',
            'enableRichtext' => true,
        ];
        // @phpstan-ignore-next-line offsetAccess.nonOffsetAccessible
        $GLOBALS['TCA']['tt_content']['columns']['bodytext']['config'] = $tcaConfig;

        $subject->processDatamap_postProcessFieldArray(
            $status,
            $table,
            $id,
            $fieldArray,
            $dataHandler,
        );

        // Field should be processed by hook
        self::assertArrayHasKey('bodytext', $fieldArray);
        self::assertIsString($fieldArray['bodytext']);
        self::assertNotEmpty($fieldArray['bodytext']);
        self::assertStringContainsString('Test content', $fieldArray['bodytext']);
    }

    /**
     * @test
     */
    public function hookIsRegisteredInGlobals(): void
    {
        // Verify hook is properly registered in TYPO3_CONF_VARS
        self::assertIsArray($GLOBALS['TYPO3_CONF_VARS']);
        self::assertArrayHasKey('SC_OPTIONS', $GLOBALS['TYPO3_CONF_VARS']);

        $scOptions = $GLOBALS['TYPO3_CONF_VARS']['SC_OPTIONS'];
        self::assertIsArray($scOptions);
        self::assertArrayHasKey('t3lib/class.t3lib_tcemain.php', $scOptions);

        $tcemainOptions = $scOptions['t3lib/class.t3lib_tcemain.php'];
        self::assertIsArray($tcemainOptions);
        self::assertArrayHasKey('processDatamapClass', $tcemainOptions);

        $registeredHooks = $tcemainOptions['processDatamapClass'];
        self::assertIsArray($registeredHooks);

        // Hook class should be registered
        self::assertContains(MyDataHandlerHook::class, $registeredHooks);
    }
}
```

### Key Patterns for DataHandler Hook Testing

1. **Use Factory Method Pattern**: Create `createSubject()` method to avoid uninitialized property PHPStan errors
2. **Test Real Framework Integration**: Don't mock DataHandler, test actual hook execution
3. **Configure TCA Dynamically**: Set up `$GLOBALS['TCA']` in tests for field configuration
4. **Verify Hook Registration**: Test that hooks are properly registered in `$GLOBALS['TYPO3_CONF_VARS']`
5. **Test Multiple Scenarios**: new vs update, single vs multiple fields, RTE vs non-RTE

### A DataHandler probe needs the environment production guarantees

A test or throwaway probe that drives `DataHandler` in an incomplete backend environment does not fail. It succeeds with wrong numbers, and those numbers look like a core defect worth designing around. Observed case: an inline `sys_file_reference` written on `tt_content.assets` came back with the parent counter one short (`'NEW_1'` → 0, `'<uid>,NEW_2'` → 1) and the new reference sorted first. The probe had no `$GLOBALS['LANG']`. In a complete environment one datamap carrying the parent list and the `NEW_` placeholder gets counter and sorting right, so a "second pass" built on the probe's numbers was dead code — found only because disabling it changed no test.

Before trusting a probe's surprise, set up what the production entry point guarantees, at minimum (in a functional test; a standalone probe without `$this` uses `GeneralUtility::makeInstance(LanguageServiceFactory::class)`, as core does):

```php
$GLOBALS['LANG'] = $this->get(LanguageServiceFactory::class)->create('default');
$GLOBALS['TYPO3_REQUEST'] = (new ServerRequest('https://example.test/typo3/'))
    ->withAttribute('applicationType', SystemEnvironmentBuilder::REQUESTTYPE_BE);
```

and give the records and the user what the access checks read:

- `sys_language_uid` (the table's language field) on every payload row of a language-aware table — for a non-admin, `BackendUserAuthentication::checkRecordEditAccess()` refuses with *The "languageField" field named "…" was not found in testing record!* when it is missing (cms-core 14.3.10).
- `explicit_allowdeny` on the group for an `authMode` select such as `tt_content.CType` (see `datahandler-silent-rewrites.md`).
- For a non-admin: `perms_userid`, `perms_groupid` and the full `perms_user` / `perms_group` / `perms_everybody` triple on the page, a user that is a member of at least one group, and `db_mountpoints` covering the page (see `backend-user-access-testing.md`). `BackendUserAuthentication::calcPerms()` grants nothing when any of the five fields is missing or the user has no group (cms-core 14.3.10).

If the code under test refuses to run without a backend environment, the probe must satisfy that same guard, not bypass it — a result measured outside the guard describes a path production never takes.

### Data linked to a workspace version: the version uid does not survive publishing

This concerns data that your code links to a record uid outside TCA relations, for example a row in
its own table or an entry in an external store. Publishing a changed record copies the version onto
the live row and then deletes the version row from the database (`DataHandlerHook::version_swap()` in
EXT:workspaces). Data keyed by the version uid then points at nothing.

**Key:** store `(int)$row['t3ver_oid'] ?: (int)$row['uid']` together with `t3ver_wsid`. A record that is new
in the workspace has `t3ver_oid` 0 and keeps its uid when it is published, so `t3ver_oid` alone
stores 0 for it. Without the workspace id, a discard in one workspace also hits another
workspace's version of the same record.

**Publish:** listen to `AfterRecordPublishedEvent` (EXT:workspaces). `getTable()`, `getRecordId()` (the live
uid) and `getWorkspaceId()` give the workspace key; the live key is the same with workspace 0. The event
is dispatched for every published record, also for one without linked data and for a deletion:

- The live record is gone (`BackendUtility::getRecord()` returns `null`): delete the data of both keys.
- Data exists for the workspace key: replace the live data with it and delete the workspace entry.
- No data exists for the workspace key: keep the live data. Store a removal made in the workspace as an
  explicit entry, because a missing entry means "not changed".

**Discard:** DataHandler calls `processCmdmap_discardAction($table, $uid, $record, &$recordWasDiscarded)`
on the classes in `SC_OPTIONS['t3lib/class.t3lib_tcemain.php']['processCmdmapClass']`. Publishing a changed or
new record does not call it. Publishing a deletion does, with `t3ver_wsid` already 0, so the class below
skips it and the listener cleans up. Do not delete inside this method:

- It runs before the permission checks. A discard that DataHandler then refuses has already called it.
- `$uid` and `$record` are the live row when the command names the live uid.

Resolve the version there, remember it, and clean up in `processCmdmap_afterFinish()` when the row is
gone. The class needs `SingletonInterface`, because DataHandler fetches it anew for each call:

```php
final class LinkedDataCleanup implements SingletonInterface
{
    /** @var list<array{string, int, int, int}> */
    private array $candidates = [];

    public function processCmdmap_discardAction(string $table, int $uid, array $record, bool &$recordWasDiscarded): void
    {
        $version = (int)($record['t3ver_wsid'] ?? 0) > 0
            ? $record
            : BackendUtility::getWorkspaceVersionOfRecord($GLOBALS['BE_USER']->workspace, $table, $uid);
        if (is_array($version)) {
            $versionUid = (int)$version['uid'];
            $this->candidates[] = [$table, $versionUid, (int)$version['t3ver_oid'] ?: $versionUid, (int)$version['t3ver_wsid']];
        }
    }

    public function processCmdmap_afterFinish(DataHandler $dataHandler): void
    {
        foreach ($this->candidates as [$table, $versionUid, $recordUid, $workspaceId]) {
            if (BackendUtility::getRecord($table, $versionUid, 'uid', '', false) === null) {
                // delete the data stored for $table, $recordUid, $workspaceId
            }
        }
        $this->candidates = [];
    }
}
```

**Test it** with `typo3/cms-workspaces` in `require-dev` and `'workspaces'` in `$coreExtensionsToLoad`:

- publish a changed record with linked data, without linked data (the live data stays) and with a removal
- publish a new record, and publish a deletion (no data is left for either key)
- discard by version uid and by live uid
- discard from another workspace: it is refused and the data stays

```php
// publish; for a new record both uids are the record's own uid
$cmd['tt_content'][$liveUid]['version'] = ['action' => 'publish', 'swapWith' => $versionUid];
// discard, TYPO3 13.4 and 14.3
$cmd['tt_content'][$versionUid]['version'] = ['action' => 'clearWSID'];
// discard, TYPO3 14.0 and later
$cmd['tt_content'][$versionUid]['discard'] = true;
```

On 13.4 the `discard` command does nothing and logs no error, so a test for both versions uses
`clearWSID`.

Measured on 13.4.42 and 14.3.14; the hook's signature and its place before the checks are the same in
both. The hook exists since 10.4.9 and 11.0. From 14.3.13 on, deleting a page in live also discards the
versions on it in workspaces the user cannot access; before, such a discard was refused
([#85099](https://forge.typo3.org/issues/85099)).

## Testing File Abstraction Layer (FAL)

Test ResourceFactory and FAL storage integration:

```php
<?php

declare(strict_types=1);

namespace Vendor\Extension\Tests\Functional\Controller;

use TYPO3\CMS\Core\Resource\File;
use TYPO3\CMS\Core\Resource\Folder;
use TYPO3\CMS\Core\Resource\ResourceFactory;
use TYPO3\CMS\Core\Resource\ResourceStorage;
use TYPO3\TestingFramework\Core\Functional\FunctionalTestCase;
use Vendor\Extension\Controller\ImageRenderingController;

final class ImageRenderingControllerTest extends FunctionalTestCase
{
    protected array $testExtensionsToLoad = [
        'typo3conf/ext/my_extension',
    ];

    protected function setUp(): void
    {
        parent::setUp();

        $this->importCSVDataSet(__DIR__ . '/Fixtures/sys_file_storage.csv');
        $this->importCSVDataSet(__DIR__ . '/Fixtures/sys_file.csv');
    }

    /**
     * @test
     */
    public function storageIsAccessible(): void
    {
        /** @var ResourceFactory $resourceFactory */
        $resourceFactory = $this->get(ResourceFactory::class);
        $storage         = $resourceFactory->getStorageObject(1);

        self::assertInstanceOf(ResourceStorage::class, $storage);
        self::assertTrue($storage->isOnline());
    }

    /**
     * @test
     */
    public function canRetrieveFileFromStorage(): void
    {
        /** @var ResourceFactory $resourceFactory */
        $resourceFactory = $this->get(ResourceFactory::class);

        // Get file from test data
        $file = $resourceFactory->getFileObject(1);

        self::assertInstanceOf(File::class, $file);
        self::assertSame('test-image.jpg', $file->getName());
    }

    /**
     * @test
     */
    public function canAccessStorageRootFolder(): void
    {
        /** @var ResourceFactory $resourceFactory */
        $resourceFactory = $this->get(ResourceFactory::class);
        $storage         = $resourceFactory->getStorageObject(1);

        $rootFolder = $storage->getRootLevelFolder();

        self::assertInstanceOf(Folder::class, $rootFolder);
        self::assertSame('/', $rootFolder->getIdentifier());
    }
}
```

### FAL Test Fixtures

**sys_file_storage.csv:**
```csv
uid,pid,name,driver,configuration,is_default,is_browsable,is_public,is_writable,is_online
1,0,"fileadmin","Local","<?xml version=""1.0"" encoding=""utf-8"" standalone=""yes"" ?><T3FlexForms><data><sheet index=""sDEF""><language index=""lDEF""><field index=""basePath""><value index=""vDEF"">fileadmin/</value></field><field index=""pathType""><value index=""vDEF"">relative</value></field><field index=""caseSensitive""><value index=""vDEF"">1</value></field></language></sheet></data></T3FlexForms>",1,1,1,1,1
```

**sys_file.csv:**
```csv
uid,pid,storage,identifier,name,type,mime_type,size,sha1,extension
1,0,1,"/test-image.jpg","test-image.jpg",2,"image/jpeg",12345,"da39a3ee5e6b4b0d3255bfef95601890afd80709","jpg"
```

### Key Patterns for FAL Testing

1. **Test Storage Configuration**: Verify storage is properly configured and online
2. **Test File Retrieval**: Use `getFileObject()` to retrieve files from sys_file
3. **Test Folder Operations**: Verify folder access and structure
4. **Use CSV Fixtures**: Import sys_file_storage and sys_file test data
5. **Test Real Services**: Use container's ResourceFactory, don't mock

## PHPStan Type Safety in Functional Tests

### Handling $GLOBALS['TCA'] with PHPStan Level 9

PHPStan cannot infer types for runtime-configured `$GLOBALS` arrays. Use ignore annotations:

```php
// Configure TCA for RTE field
/** @var array<string, mixed> $tcaConfig */
$tcaConfig = [
    'type'           => 'text',
    'enableRichtext' => true,
];
// @phpstan-ignore-next-line offsetAccess.nonOffsetAccessible
$GLOBALS['TCA']['tt_content']['columns']['bodytext']['config'] = $tcaConfig;
```

### Type Assertions for Dynamic Arrays

When testing field arrays that are modified by reference:

```php
// ❌ PHPStan cannot verify this is still an array
self::assertStringContainsString('Test', $fieldArray['bodytext']);

// ✅ Add type assertions
self::assertArrayHasKey('bodytext', $fieldArray);
self::assertIsString($fieldArray['bodytext']);
self::assertStringContainsString('Test', $fieldArray['bodytext']);
```

### Avoiding Uninitialized Property Errors

Use factory methods instead of properties initialized in setUp():

```php
// ❌ PHPStan warns about uninitialized property
private MyService $subject;

protected function setUp(): void
{
    $this->subject = $this->get(MyService::class);
}

// ✅ Use factory method
private function createSubject(): MyService
{
    return $this->get(MyService::class);
}

public function testSomething(): void
{
    $subject = $this->createSubject();
    // Use $subject
}
```

### PHPStan Annotations for Functional Tests

Common patterns:

```php
// Ignore $GLOBALS access
// @phpstan-ignore-next-line offsetAccess.nonOffsetAccessible
$GLOBALS['TCA']['table']['columns']['field']['config'] = $config;

// Type hint service retrieval
/** @var DataHandler $dataHandler */
$dataHandler = $this->get(DataHandler::class);

// Type hint config arrays
/** @var array<string, mixed> $tcaConfig */
$tcaConfig = ['type' => 'text'];
```

## Backend User Context

Test with backend user:

```php
use TYPO3\TestingFramework\Core\Functional\Framework\Frontend\InternalRequest;

/**
 * @test
 */
public function editorCanEditRecord(): void
{
    $this->importCSVDataSet(__DIR__ . '/../Fixtures/be_users.csv');
    $this->importCSVDataSet(__DIR__ . '/../Fixtures/Products.csv');

    $this->setUpBackendUser(1); // uid from be_users.csv

    $dataHandler = $this->get(DataHandler::class);
    $dataHandler->start(
        [
            'tx_myext_domain_model_product' => [
                1 => ['title' => 'Updated Product']
            ]
        ],
        []
    );
    $dataHandler->process_datamap();

    self::assertEmpty($dataHandler->errorLog);
}
```

## File Operations

Test file handling:

```php
/**
 * @test
 */
public function uploadsFile(): void
{
    $fileStorage = $this->get(StorageRepository::class)->getDefaultStorage();

    $file = $fileStorage->addFile(
        __DIR__ . '/../Fixtures/Files/test.jpg',
        $fileStorage->getDefaultFolder(),
        'test.jpg'
    );

    self::assertFileExists($file->getForLocalProcessing(false));
}
```

## Configuration

### PHPUnit XML (Build/phpunit/FunctionalTests.xml)

```xml
<phpunit
    bootstrap="FunctionalTestsBootstrap.php"
    cacheResult="false"
    beStrictAboutTestsThatDoNotTestAnything="true"
    beStrictAboutOutputDuringTests="false"
    failOnDeprecation="true"
    failOnNotice="true"
    failOnWarning="true">
    <testsuites>
        <testsuite name="Functional tests">
            <directory>../../Tests/Functional/</directory>
        </testsuite>
    </testsuites>
    <php>
        <const name="TYPO3_TESTING_FUNCTIONAL_REMOVE_ERROR_HANDLER" value="true" />
        <env name="TYPO3_CONTEXT" value="Testing"/>
        <env name="typo3DatabaseDriver" value="pdo_sqlite"/>
    </php>
</phpunit>
```

**Key configuration notes:**

- **`bootstrap="FunctionalTestsBootstrap.php"`**: Always use `FunctionalTestsBootstrap.php` (not the vendor autoload). This bootstrap initializes the TYPO3 testing framework, creates temp directories, and sets up the test instance environment.
- **`beStrictAboutOutputDuringTests="false"`**: Required when testing ViewHelpers via `StandaloneView`, since rendering output triggers PHPUnit's output-during-tests strictness check. Without this, ViewHelper E2E tests will fail as risky.
- **`typo3DatabaseDriver` env var**: Use `pdo_sqlite` for fast local/CI testing without requiring a database server. SQLite is sufficient for most functional tests and eliminates external service dependencies. Use `mysqli` or `pdo_mysql` only when testing database-specific behavior.

> **⚠️ SQLite hides MySQL/MariaDB strict-mode bugs — don't claim "cross-DBMS green" from an SQLite-only run.** SQLite is permissive where a production MySQL/MariaDB in strict mode rejects. A functional/E2E suite that passes on SQLite can fail on MySQL for bugs SQLite never surfaces:
> - **Overlong values**: SQLite silently truncates a value longer than a `varchar(N)` column; MySQL strict mode rejects the insert (error → often a 500 on an AJAX-persist path that bypasses FormEngine's `max` eval). The test only fails on MySQL.
> - **`decimal(p,s)` scale**: SQLite stores the full float; MySQL rounds to the column scale, so the same entity round-trips a *different* value per DBMS (`0.123456789` → `0.12`). Assertions pinned to the full value pass on SQLite, fail on MySQL.
> - **Error-path coverage**: an insert that *only* fails under strict mode runs an error branch SQLite never reaches — where an uninitialized property (e.g. a reflection-constructed controller's injected logger) then fatals. The bug is real in production but invisible to SQLite tests.
>
> For any code with DB-specific behavior (length limits, decimal columns, strict-mode-sensitive inserts), run the **full functional + e2e suite on MariaDB** locally — `runTests.sh -s functional -d mariadb` — before asserting it's cross-DBMS clean, and add a MariaDB leg to CI (see `ci-workflows-meta-package.md`). A suite that has *only ever* run on SQLite silently rots for MySQL.

### Bootstrap (Build/phpunit/FunctionalTestsBootstrap.php)

```php
<?php

declare(strict_types=1);

call_user_func(static function () {
    $testbase = new \TYPO3\TestingFramework\Core\Testbase();
    $testbase->defineOriginalRootPath();
    $testbase->createDirectory(ORIGINAL_ROOT . 'typo3temp/var/tests');
    $testbase->createDirectory(ORIGINAL_ROOT . 'typo3temp/var/transient');
});
```

## Running Functional Tests with DDEV

Functional tests require the mysqli extension which is typically not available on the host system. Run tests inside the DDEV container:

```bash
# ❌ Wrong - mysqli not available on host PHP
./vendor/bin/phpunit -c Build/phpunit/FunctionalTests.xml

# ✅ Correct - Run inside DDEV with database credentials
ddev exec typo3DatabaseHost=db typo3DatabaseUsername=db typo3DatabasePassword=db typo3DatabaseName=db \
    ./vendor/bin/phpunit -c Build/phpunit/FunctionalTests.xml
```

### DDEV Database Configuration

When using DDEV, the database credentials are:
- **Host**: `db`
- **Username**: `db`
- **Password**: `db`
- **Database**: `db`

## Handling cHash Validation Errors

Frontend tests with query parameters may fail with "cHash empty" errors. Exclude test parameters from cHash validation:

```php
final class MyFunctionalTest extends FunctionalTestCase
{
    /**
     * Exclude test parameters from cHash validation to avoid errors.
     */
    protected array $configurationToUseInTestInstance = [
        'FE' => [
            'cacheHash' => [
                'excludedParameters' => ['test', 'myTestParam'],
            ],
        ],
    ];
}
```

## InternalRequest Query Parameters

`InternalRequest` does not parse URL-embedded query strings. Always use `withQueryParameters()`:

```php
// ❌ Wrong - Query string not parsed by InternalRequest
$request = new InternalRequest('http://localhost/?id=1&test=1');

// ✅ Correct - Use withQueryParameters()
$request = (new InternalRequest('http://localhost/'))
    ->withQueryParameters(['id' => 1, 'test' => 1]);

$response = $this->executeFrontendSubRequest($request);
```

## Singleton Reset for Test Isolation

Singleton classes must provide a `reset()` method to ensure fresh state between tests:

```php
// Singleton class with reset capability
final class Container
{
    private static ?self $instance = null;

    public static function get(): self
    {
        return self::$instance ??= new self();
    }

    public static function reset(): void
    {
        self::$instance = null;
    }
}

// In test setUp()
protected function setUp(): void
{
    parent::setUp();
    Container::reset(); // Ensure fresh state between tests
}
```

## Session State Isolation in Fixtures

When testing contexts or features that use session storage, disable sessions in test fixtures to prevent test pollution:

```csv
# tx_contexts_contexts.csv
# Column: use_session - Set to 0 to prevent session state from persisting between tests
"tx_contexts_contexts"
,"uid","pid","title","alias","type","type_conf","invert","use_session","disabled","hide_in_backend"
,1,1,"test get","testget","getparam","...",0,0,0,0
```

**Why this matters**: Session-based contexts can cause flaky tests when session state persists between test runs. Always set `use_session=0` in fixtures unless specifically testing session functionality.

## Safe tearDown Pattern

When `setUp()` might fail (e.g., database connection issues), `tearDown()` should handle incomplete initialization:

```php
protected function tearDown(): void
{
    // Clean up test-specific globals
    unset($_GET['test']);

    // Handle cases where setUp() didn't complete
    try {
        parent::tearDown();
    } catch (Error) {
        // Setup didn't complete, nothing to tear down
    }
}
```

## Site Configuration (TYPO3 v12+)

Use `SiteWriter` instead of the deprecated `writeSiteConfiguration()`:

```php
use TYPO3\CMS\Core\Configuration\SiteWriter;

protected function setUp(): void
{
    parent::setUp();

    $this->importCSVDataSet(__DIR__ . '/Fixtures/pages.csv');

    // ❌ Deprecated in TYPO3 v12
    // $this->writeSiteConfiguration('test', ['rootPageId' => 1, 'base' => '/']);

    // ✅ TYPO3 v12+ with SiteWriter
    $siteWriter = $this->get(SiteWriter::class);
    $siteWriter->createNewBasicSite('website-local', 1, 'http://localhost/');

    // Set up TypoScript for frontend rendering
    $this->setUpFrontendRootPage(1, [
        'EXT:my_extension/Tests/Functional/Fixtures/TypoScript/Basic.typoscript',
    ]);
}
```

## Running Functional Tests

```bash
# Via runTests.sh
Build/Scripts/runTests.sh -s functional

# Via PHPUnit directly (on host with mysqli)
vendor/bin/phpunit -c Build/phpunit/FunctionalTests.xml

# Via DDEV (recommended)
ddev exec typo3DatabaseHost=db typo3DatabaseUsername=db typo3DatabasePassword=db typo3DatabaseName=db \
    vendor/bin/phpunit -c Build/phpunit/FunctionalTests.xml

# Via Composer
composer ci:test:php:functional

# With specific database driver
typo3DatabaseDriver=pdo_mysql vendor/bin/phpunit -c Build/phpunit/FunctionalTests.xml

# Single test
vendor/bin/phpunit Tests/Functional/Domain/Repository/ProductRepositoryTest.php
```

## Functional Test Limitations

The functional test framework provides a database and DI container but does **NOT** provide a full TYPO3 frontend (TSFE) context. This means certain operations are unavailable or require extra setup:

### What Does NOT Work

| Operation | Error (v13) | Error (v14) | Alternative |
|-----------|-------------|-------------|-------------|
| `$cObj->parseFunc($html, null, '< lib.parseFunc_RTE')` | `parseFunc without any configuration` | `No valid attribute "applicationType"` | Unit test with mocked cObj + E2E test |
| TypoScript reference resolution (`< lib.*`) | LogicException | LogicException | Provide inline TS config array instead of reference |
| `typoLink_URL()` with page UIDs | Missing site config | Missing TSFE | Write YAML site config to filesystem in setUp |
| `$GLOBALS['TSFE']` access | null | null | Use `FrontendRequestHandler` for full rendering |

### Setting `$GLOBALS['TYPO3_REQUEST']`

**Caution:** Setting `$GLOBALS['TYPO3_REQUEST']` in `setUp()` affects ALL tests in the class and can cause unexpected side effects:
- The request needs an `applicationType` attribute, and its value is the **int bitmask** `SystemEnvironmentBuilder::REQUESTTYPE_FE` (or `_BE`) — **not** the `ApplicationType` enum case. `ApplicationType::fromRequest()` guards with `is_int($type)`, so passing `ApplicationType::FRONTEND` throws `RuntimeException` 1606222812, *No valid attribute "applicationType" found in request object*. Verified identical on 12.4, 13.4, 14.3 and main.
- Existing tests may break because TYPO3 enables additional processing paths when the global is present
- **Best practice:** Set the global only in specific test methods that need it, with `try/finally` cleanup:

```php
public function testThatNeedsRequest(): void
{
    $GLOBALS['TYPO3_REQUEST'] = $this->request
        ->withAttribute('applicationType', SystemEnvironmentBuilder::REQUESTTYPE_FE);

    try {
        // test code
    } finally {
        unset($GLOBALS['TYPO3_REQUEST']);
    }
}
```

### When to Use Unit Tests Instead

If your code calls `parseFunc()`, `typoLink()`, or any method that requires the full TypoScript/TSFE pipeline, write:
1. **Unit test** with a mocked `ContentObjectRenderer` to verify your code calls the right method with the right arguments
2. **E2E test** to verify the actual rendered output in a real TYPO3 frontend

This split gives you fast feedback (unit) plus real-world confidence (E2E) without fighting the functional test framework.

## Mocking ExtensionConfiguration with GeneralUtility::addInstance()

In functional tests, `ExtensionConfiguration` is resolved from the DI container. To substitute it with a mock (e.g., to control configuration values without a real `ext_conf_template.txt`), use `GeneralUtility::addInstance()`:

```php
use TYPO3\CMS\Core\Configuration\ExtensionConfiguration;
use TYPO3\CMS\Core\Utility\GeneralUtility;

protected function setUp(): void
{
    parent::setUp();

    $extensionConfigurationMock = $this->createMock(ExtensionConfiguration::class);
    $extensionConfigurationMock
        ->method('get')
        ->willReturnCallback(function (string $extension, string $key): mixed {
            return match ($key) {
                'enableFeature' => true,
                'timeout' => 30,
                default => null,
            };
        });

    // Register the mock so TYPO3's DI resolves it instead of the real instance
    GeneralUtility::addInstance(ExtensionConfiguration::class, $extensionConfigurationMock);
}
```

**Why this is needed:** Functional tests bootstrap a real TYPO3 instance, so `$this->get(ExtensionConfiguration::class)` returns the actual service. `GeneralUtility::addInstance()` queues a replacement that is consumed on the next `makeInstance()` call for that class.

## Repository Instance Cache Pattern

When a repository maintains an internal object cache (non-static), each test gets a fresh repository instance via `$this->get()`, which means the cache is empty at the start of each test. This eliminates the need for reflection-based cache resets between tests:

```php
final class TranslationRepository
{
    /** @var array<string, Translation> */
    private array $cache = [];

    public function findByKey(string $key): ?Translation
    {
        if (isset($this->cache[$key])) {
            return $this->cache[$key];
        }

        // ... query database ...
        $this->cache[$key] = $result;
        return $result;
    }
}
```

```php
// In functional tests — no cache reset needed
protected function setUp(): void
{
    parent::setUp();
    // Each call to $this->get() returns a fresh instance with empty cache
    $this->subject = $this->get(TranslationRepository::class);
}
```

**Key insight:** Use instance (non-static) properties for repository caches. Static caches persist across tests and require reflection hacks (`ReflectionProperty::setValue(null, [])`) to reset, making tests fragile and coupled to implementation details.

## Extbase `findByUid()`: Fresh Query, Session First

Two properties of `Repository::findByUid()` (→ `findByIdentifier()` →
`Generic\Backend::getObjectByIdentifier()`) decide what a functional test
actually measures. Both are visible in `typo3/cms-extbase`, neither in the
method name.

1. **It ignores the repository's default query settings.**
   `Repository::createQuery()` applies `defaultQuerySettings` and
   `defaultOrderings`; `getObjectByIdentifier()` does not call it. It builds its
   own query through `PersistenceManager::createQueryForType()`, which starts
   from fresh `QuerySettings`, and then sets three of them itself — the language
   aspect, `setRespectStoragePage(false)` and `setRespectSysLanguage(false)`.
   `setIgnoreEnableFields()` is not among them, so it keeps the default: enable
   fields are respected, whatever `initializeObject()` asked for.

   The practical consequence is one-sided, and the asymmetry is the point. A uid
   lookup ignores the storage page whether you configured that or not, because
   the backend forces it. A hidden row it will not return, because the one
   setting that would allow it is the one the backend never touches — so with an
   empty persistence session, a hidden row that `findAll()` returns comes back
   `null` from `findByUid()`. (Not with a populated one; see point 2.) When a
   lookup by uid must honour the repository's own settings, write it as a query:

```php
public function findOneByUid(int $uid): ?Model
{
    $query = $this->createQuery(); // carries the default query settings
    $query->matching($query->equals('uid', $uid));
    $result = $query->execute()->getFirst();

    return $result instanceof Model ? $result : null;
}
```

2. **It answers from the persistence session before it queries.** If any
   earlier lookup in the same test loaded the row, `getObjectByIdentifier()`
   returns the object from the identity map and never builds a query. An
   assertion on `findByUid()` placed *after* another lookup of the same uid
   therefore measures the session, not the database.

```php
// Wrong order: findOneByUid() puts uid 803 into the session, and
// findByUid() then returns it from there. The assertion fails for the
// wrong reason; with the opposite expectation it would pass for one.
$found = $this->subject->findOneByUid(803);
self::assertNull($this->subject->findByUid(803));

// Right order: the Extbase lookup runs against an empty session.
self::assertNull($this->subject->findByUid(803));
$found = $this->subject->findOneByUid(803);
self::assertInstanceOf(Model::class, $found);
```

Put the lookup whose behaviour is under test first, or empty the session in
between with `$this->get(PersistenceManagerInterface::class)->clearState()`.

## ViewHelper E2E Tests with StandaloneView

> **v13 only.** `typo3/sysext/fluid/Classes/View/StandaloneView.php` is present on
> branch `13.4` and **gone on `14.3` and `main`**. A test written this way compiles
> out of the matrix the moment v14 is added. `ViewFactoryInterface` and
> `ViewFactoryData` (`typo3/sysext/core/Classes/View/`) exist on 13.4, 14.3 and
> main, so a test that resolves the view through the factory runs on the whole
> matrix — prefer it for anything new.

Test Fluid ViewHelpers end-to-end by rendering templates through `StandaloneView`. This verifies the full rendering pipeline including namespace registration, argument handling, and output:

```php
use TYPO3\CMS\Fluid\View\StandaloneView;

final class MyViewHelperTest extends FunctionalTestCase
{
    protected array $testExtensionsToLoad = [
        'vendor/my-extension',
    ];

    #[Test]
    public function viewHelperRendersExpectedOutput(): void
    {
        $view = $this->get(StandaloneView::class);
        $view->setTemplateSource(
            '{namespace myext=Vendor\MyExtension\ViewHelpers}'
            . '<myext:myViewHelper argument="value" />'
        );

        $result = $view->render();

        self::assertStringContainsString('expected output', $result);
    }

    #[Test]
    public function viewHelperHandlesEmptyArgument(): void
    {
        $view = $this->get(StandaloneView::class);
        $view->setTemplateSource(
            '{namespace myext=Vendor\MyExtension\ViewHelpers}'
            . '<myext:myViewHelper argument="" />'
        );

        $result = $view->render();

        self::assertSame('', trim($result));
    }
}
```

**Key patterns:**

1. **`setTemplateSource()`**: Inline template string avoids file dependencies. Register the ViewHelper namespace with `{namespace myext=...}` at the start of the template.
2. **`beStrictAboutOutputDuringTests="false"`**: Required in `FunctionalTests.xml` because `StandaloneView::render()` produces output that PHPUnit's strict mode would flag as risky.
3. **Test both success and edge cases**: Verify expected output, empty arguments, missing arguments, and invalid input.

## Resources

- [TYPO3 Functional Testing Documentation](https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/Testing/FunctionalTests.html)
- [Testing Framework](https://github.com/typo3/testing-framework)
- [CSV Fixture Format](https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/Testing/FunctionalTests.html#importing-data)

## `FunctionalTestCase::get()` resolves PRIVATE services — don't make services public for tests

The testing-framework's `private_container` fixture extension registers every private service and private alias into a public locator (`typo3.testing-framework.private-container`); `get()` falls back to it. So `$this->get(SomeConcrete::class)` works with `public: false` — never add `public: true` in `Services.yaml` just for a functional/E2E test. Genuine `public: true` reasons: a documented downstream consumer resolved by class name, or resolution outside DI via `GeneralUtility::makeInstance()` (TCA itemsProcFunc, DataHandler hooks). Verified at scale: 45→27 public services in one extension with zero test changes, all green — refuting the common "repositories must be public for `get()`" claim.

## Coverage of mock-exercised classes: measure per test file, not combined

A combined PHPUnit run can report 0% / heavily under-counted coverage for classes exercised through partial mocks (`createPartialMock`, `onlyMethods()`) — a cross-file attribution artifact, not missing coverage. Before any test-architecture decision based on a 0%, measure the file in isolation (`php -d xdebug.mode=coverage … --coverage-clover /tmp/cov.xml tests/…/OneTest.php`) and read that clover. One measured case: combined run 0/12 and 0/9, isolated runs 11/12 and 8/9.

## Measuring a change to typo3/testing-framework inside TYPO3 Core

A change to the testing-framework needs a run against Core, and the default Core install cannot give one. `composer install` in a Core checkout downloads testing-framework as the GitHub zip archive, without a `.git` directory. The framework's `.gitattributes` marks `/Tests/` as `export-ignore`, so the archive also has no `Tests/` directory.

The framework's `CONTRIBUTING.rst` replaces the installed copy with a git clone and then runs Core's own test suites. The steps below add a check of the clone and a run without the fix:

1. Copy the installed `vendor/typo3/testing-framework` aside. You need it to restore the checkout and as a reference.
2. Remove the directory and `git clone` the framework into its place. Check out the base commit of the pull request.
3. Run `diff -rq <copy>/Classes vendor/typo3/testing-framework/Classes`. No file may differ. A difference means that the base of the pull request is not the version in Core's lock file. Then check out the pull request head.
4. Run Core's suites for the area that the change touches, for example `-s unit`, and `-s functional` once for each database:

   ```bash
   CI=true ./Build/Scripts/runTests.sh -b docker -s functional -d postgres -i 15
   ```

   On the branches `main` and `9`, the framework has unit tests only. Run them in a separate checkout of the framework with its own runner, `Build/Scripts/runTests.sh -s unit`. When the pull request adds functional tests under `Tests/Functional/`, run them through Core's runner as well:

   ```bash
   CI=true ./Build/Scripts/runTests.sh -b docker -s functional -d postgres -i 15 -- vendor/typo3/testing-framework/Tests/Functional/
   ```

5. For the run without the fix, put every production file that the pull request changes back to its base version, and keep the tests:
   - For a file that exists in the base, run `git -C vendor/typo3/testing-framework show <base>:<path> > vendor/typo3/testing-framework/<path>`. The redirect resolves against the current directory, not against the clone.
   - Remove a file that the pull request adds.

   Afterward, restore the files with `git -C vendor/typo3/testing-framework checkout -- <paths>`, and check that `git status --short` in the clone is empty.

When you measure in a standalone checkout of the framework instead, do not link a second worktree to the `.Build/` directory of the first one. Composer's autoloader computes `$baseDir` from its own location, and PHP resolves a symlink to its target. The second worktree then loads the classes of the first one. While reviewing [TYPO3/testing-framework#756](https://github.com/TYPO3/testing-framework/pull/756) locally, a worktree with a linked `.Build` was green with and without the fix. A real copy of `.Build` made the run without the fix fail as expected. If both arms of an A/B run come out the same, first check which file PHP loads for the changed class. The autoloader files do not show it, because they compute the path at run time. Ask PHP instead, from the checkout root:

```bash
php -r 'require ".Build/vendor/autoload.php"; echo (new ReflectionClass(<Class>::class))->getFileName(), PHP_EOL;'
```

In a Core checkout, require `vendor/autoload.php` instead.
