---
name: "typo3-security"
description: "Hardens TYPO3 v14 installations and extensions: secure configuration, trusted hosts, file permissions, locking down the Install Tool, backend user accounts and two-factor authentication, CSP, and safe database access. Use when user input is concatenated straight into an SQL query and should be written with QueryBuilder instead, when output needs escaping against XSS, when CSRF checks are missing, when the Install Tool may be reachable from outside, or when asking what must be locked down before an installation goes live."
compatibility: "TYPO3 14.x"
metadata:
  skill_type: preference
  version: "2.1.0"
  origin: "webconsulting"
  author: "webconsulting.at / Kurt Dirnbauer"
license: "MIT / CC-BY-SA-4.0"
---
# TYPO3 Security Hardening

> Source: https://github.com/dirnbauer/typo3-skills

> **Compatibility:** TYPO3 v14.x. Configuration keys and defaults below were checked against the
> installed TYPO3 14.3.9 source (`DefaultConfiguration.php`, `DefaultConfigurationDescription.yaml`)
> on 2026-10-31. The November security release is covered in the appendix. Adapt the
> examples to the deployment's trust and proxy model.

For an assessment, inspect and report without changing configuration, accounts or permissions.
Implement hardening only when requested. Inside an upgrade graph, address the assigned finding and
return evidence; unrelated hardening belongs to separately authorized scope, not an automatic loop.

> **TYPO3 API first:** use TYPO3's built-in APIs, Core features and conventions before writing a custom implementation. Verify every class, method and configuration key you use against the installed v14 source; v14 removed and renamed enough that memory is often wrong.

For a TYPO3 backend report, use an administrator-only module with an access check on the route
and in the controller. Reuse effective values of Core configuration after bootstrap. Show which
observations came from the running application and which need edge, repository or operator
evidence. Return an unverified result when a required input is absent. Keep source checks for
bound parameters, escaping and CSRF in the review workflow. An administrator module can link
to their evidence without declaring those checks passed. See the
[report evidence checklist](references/checklists.md#read-only-report-evidence).

## 1. Critical Configuration Settings

### `config/system/settings.php`

```php
<?php
return [
    'BE' => [
        // Disable debug in production
        'debug' => false,
        
        // Session security (example hardening values — tune for proxies/load balancers)
        'lockIP' => 4,                    // Example: bind backend sessions to the full IPv4 address
        'lockIPv6' => 8,                  // Lock to IPv6 prefix
        'sessionTimeout' => 3600,         // 1 hour session timeout
        'lockSSL' => true,                // Example: require HTTPS for backend requests
        
        // Password hashing (the policy itself is configured in section 5)
        'passwordHashing' => [
            'className' => \TYPO3\CMS\Core\Crypto\PasswordHashing\Argon2idPasswordHash::class,
            'options' => [],
        ],
    ],
    
    'FE' => [
        'debug' => false,
        'lockIP' => 0,                    // Common for frontend sessions; mobile users / proxies often change IPs
        'sessionTimeout' => 86400,
        // `lockSSL` is BE-only (there is no `FE.lockSSL`) — enforce HTTPS for the frontend at the **web server / proxy** and send **HSTS** (`Strict-Transport-Security: max-age=31536000; includeSubDomains`) for production hosts
        'passwordHashing' => [
            'className' => \TYPO3\CMS\Core\Crypto\PasswordHashing\Argon2idPasswordHash::class,
            'options' => [],
        ],
    ],
    
    'SYS' => [
        // No error output in production: stack traces leak paths and configuration
        'displayErrors' => 0,
        'devIPmask' => '',                // No dev IPs in production
        'errorHandlerErrors' => E_ALL & ~E_NOTICE & ~E_DEPRECATED,
        'exceptionalErrors' => E_ALL & ~E_NOTICE & ~E_WARNING & ~E_DEPRECATED,
        
        // Encryption key (generate unique per installation)
        'encryptionKey' => 'generate-unique-key-per-installation',
        
        // Trusted hosts pattern (required; Core default 'SERVER_NAME') — Core wraps the pattern in `/^...$/`; omit `^` and `$`. Avoid `.*example\\.com` (without `\\.` before `example` — matches `evil-example.com`). Note: `.*\\.example\\.com` requires a subdomain and won't match bare `example.com`.
        'trustedHostsPattern' => '(www\\.)?example\\.com',
        
        // File handling: 'textfile_ext', 'mediafile_ext' and 'miscfile_ext' replace Core's lists
        // when set. Start from the 14.3 defaults and remove only what the project must refuse;
        // they become an upload allow-list once 'security.system.enforceAllowedFileExtensions'
        // is enabled (Core default false).

        // Security feature toggles (names as in 14.3.9 DefaultConfiguration.php)
        'features' => [
            'security.system.enforceAllowedFileExtensions' => true,
            'security.backend.enforceReferrer' => true,
            // Frontend CSP toggles
            'security.frontend.enforceContentSecurityPolicy' => false,
            'security.frontend.reportContentSecurityPolicy' => false,
        ],
    ],
    
    'LOG' => [
        'writerConfiguration' => [
            \Psr\Log\LogLevel::WARNING => [
                \TYPO3\CMS\Core\Log\Writer\FileWriter::class => [
                    'logFile' => 'var/log/typo3-warning.log',
                ],
            ],
            \Psr\Log\LogLevel::ERROR => [
                \TYPO3\CMS\Core\Log\Writer\FileWriter::class => [
                    'logFile' => 'var/log/typo3-error.log',
                ],
                \TYPO3\CMS\Core\Log\Writer\SyslogWriter::class => [],
            ],
        ],
    ],
];
```

## 2. Trusted Hosts Pattern

Always configure `trustedHostsPattern`: a permissive pattern lets a forged `Host` header reach
generated links, password-reset mails and caches (host header injection).

```php
// Unsafe: Allows any host
'trustedHostsPattern' => '.*',

// Safe: Explicit host list (Core adds `/^...$/` around the pattern)
'trustedHostsPattern' => '(?:example\\.com|www\\.example\\.com)',

// Safe: Regex for subdomains (tie to your registrable domain)
'trustedHostsPattern' => '(.*\\.)?example\\.com',

// Development with DDEV
'trustedHostsPattern' => '(?:(?:.*\\.)?example\\.com|.*\\.ddev\\.site)',
```

## 3. File System Security

### `fileDenyPattern` (upload / public file access)

Keep Core’s deny list strict — extend only when you understand the risk:

> **Warning:** setting `fileDenyPattern` **replaces** Core’s default pattern entirely. Always start from the v14 default (`\\.(php[3-8]?|phpsh|phtml|pht|phar|shtml|cgi)(\\..*)?$|\\.pl$|^\\.htaccess$`) and append — never drop `pht`, `phpsh`, `shtml`, or `^\.htaccess$`.

```php
// Example: keep Core's v14 default and append extra executable extensions (adjust to your policy)
$GLOBALS['TYPO3_CONF_VARS']['BE']['fileDenyPattern'] = '\\.(php[3-8]?|phpsh|phtml|pht|phar|shtml|cgi|sh|bash|py|asp|aspx|jsp)(\\..*)?$|\\.pl$|^\\.htaccess$';
```

### Directory Permissions

Keep application code and Composer dependencies owned by the deployment identity, readable
but not writable by PHP. Give the runtime write access only to inspected cache/log/upload
paths such as `var/`, `public/fileadmin/` and `public/typo3temp/`. Account for the deployment's
shared directories, ACLs and symlinks before changing ownership or modes.

Choose separate modes for directories and files: for a private shared runtime group,
`2770` directories and `0660` files are possible choices, not universal defaults. `2` is
the setgid bit, not the sticky bit. Do not recursively mark ordinary files executable or
make the whole application writable by the web user. Configuration containing secrets
needs runtime read access but only the intended configuration-management process may write it.
Verify as the actual runtime user and test upload, cache rebuild and deployment afterward.

### Critical Files to Protect

Never expose these in `public/`:

```
- var/log/ (must not be reachable)
- config/ (must not be reachable)
- .env (must not be reachable)
- composer.json (must not be reachable)
- composer.lock (must not be reachable)
- .git/ (must not be reachable)
- vendor/ (belongs outside the web root)
```

### Web server rules and security headers

Apache `.htaccess` and Nginx blocks that deny hidden files, sensitive file types, and PHP execution
under `fileadmin`, plus the standard security headers, are in
[references/web-server-hardening.md](references/web-server-hardening.md) — with the rule that matters
most: set each header at **one** layer only, and verify with `curl -I` rather than trusting the
config. `.htaccess` does not control Nginx; check which server serves the site first.

## 4. Install Tool Security

### Disable Install Tool

```bash
# Remove enable file after installation
# Composer-based TYPO3 v14: file is in var/transient/
rm var/transient/ENABLE_INSTALL_TOOL
```

### Secure Install Tool Password

Generate strong password and store securely:

```bash
# Generate random password
openssl rand -base64 32
```

Set the hashed password via the Install Tool or an environment-specific `config/system/additional.php`; never commit a placeholder or empty string.

### IP Restriction for Install Tool

Restrict the Install Tool entry point (`/typo3/install.php` on Composer-based v14) to trusted IPs at the web-server level:

```apacheconf
# Apache: server / virtual-host configuration only, not .htaccess
<LocationMatch "^/typo3/install\.php">
    Require ip 203.0.113.0/24
    Require ip 198.51.100.42
</LocationMatch>
```

Apache's [LocationMatch context](https://httpd.apache.org/docs/2.4/mod/core.html#locationmatch)
excludes `.htaccess`. Run the server's configuration test before an authorized reload.

```nginx
# Nginx
location = /typo3/install.php {
    allow 203.0.113.0/24;
    allow 198.51.100.42;
    deny  all;
    # ...existing fastcgi_pass / include snippet...
}
```

> Note: `$GLOBALS['TYPO3_CONF_VARS']['SYS']['devIPmask']` only governs exposure of dev/debug tooling (e.g. the admin panel and debug output) — it does **not** restrict or authenticate the Install Tool. Lock the Install Tool down at the web server (above) in addition to setting a strong `installToolPassword`.

## 5. Backend User Security

### Strong Password Policy

Password policies exist since v12.0 (#97388). Configure them in `config/system/additional.php`,
like every other `TYPO3_CONF_VARS` override in this skill:

```php
<?php
// config/system/additional.php
$GLOBALS['TYPO3_CONF_VARS']['BE']['passwordPolicy'] = 'default'; // policy *name* only
$GLOBALS['TYPO3_CONF_VARS']['SYS']['passwordPolicies']['default'] = [
    'validators' => [
        \TYPO3\CMS\Core\PasswordPolicy\Validator\CorePasswordValidator::class => [
            'options' => [
                'minimumLength' => 12,
                'upperCaseCharacterRequired' => true,
                'lowerCaseCharacterRequired' => true,
                'digitCharacterRequired' => true,
                'specialCharacterRequired' => true,
            ],
        ],
        \TYPO3\CMS\Core\PasswordPolicy\Validator\NotCurrentPasswordValidator::class => [],
    ],
];
```

### Multi-Factor Authentication

MFA is part of Core since v11.1 (#93526); v14 adds notifications on failed verification attempts
(see [v14 notes](references/v14-notes.md)). Users configure it in
**User Settings > Account Security**.

Supported providers:
- TOTP (Time-based One-Time Password)
- Recovery Codes

Configure MFA enforcement in **`config/system/settings.php`** via [`$GLOBALS['TYPO3_CONF_VARS']['BE']['requireMfa']`](https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/Configuration/Typo3ConfVars/BE.html#typo3confvars-be-requiremfa): `0` disabled (Core default), `1` all users, `2` non-admins, `3` admins only, `4` system maintainers only (allowed values in 14.3.9 `DefaultConfigurationDescription.yaml`). `recommendedMfaProvider` defaults to `totp`. Or require it per user/group with **user TSconfig** [`auth.mfa.required`](https://docs.typo3.org/m/typo3/reference-typoscript/main/en-us/UserTsconfig/Auth.html):

```typoscript
# User or group TSconfig — require MFA for those accounts (overrides global when set)
auth.mfa.required = 1
```

See [Multi-factor authentication](https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/ApiOverview/Authentication/MultiFactorAuthentication/Index.html).

### Backend Access Logging

```php
// Log all backend logins
$GLOBALS['TYPO3_CONF_VARS']['LOG']['TYPO3']['CMS']['Backend']['Authentication']['writerConfiguration'] = [
    \Psr\Log\LogLevel::INFO => [
        \TYPO3\CMS\Core\Log\Writer\FileWriter::class => [
            'logFile' => 'var/log/backend-auth.log',
        ],
    ],
];
```

## 6. Content Security Policy (CSP)

### Built-in CSP

Core handles CSP since v12.3 (#99499); let it own the header rather than sending a second one
from TypoScript or the web server. Enable CSP through `config/system/settings.php` / Install Tool with the frontend feature toggles
`$GLOBALS['TYPO3_CONF_VARS']['SYS']['features']['security.frontend.enforceContentSecurityPolicy']`
and `security.frontend.reportContentSecurityPolicy` (both `false` by default in 14.3.9). Backend CSP
is enforced by default since v13; there is no equivalent toggle for the backend.

### CSP Configuration via Events

```php
<?php
declare(strict_types=1);

namespace Vendor\Extension\EventListener;

use TYPO3\CMS\Core\Attribute\AsEventListener;
use TYPO3\CMS\Core\Security\ContentSecurityPolicy\Directive;
use TYPO3\CMS\Core\Security\ContentSecurityPolicy\Event\PolicyMutatedEvent;
use TYPO3\CMS\Core\Security\ContentSecurityPolicy\UriValue;

#[AsEventListener(identifier: 'vendor-extension/csp-modification')]
final class ContentSecurityPolicyListener
{
    public function __invoke(PolicyMutatedEvent $event): void
    {
        if (!$event->scope->type->isFrontend()) {
            return;
        }

        $policy = $event->getCurrentPolicy()
            ->extend(Directive::ScriptSrc, new UriValue('https://cdn.example.com'))
            ->extend(Directive::StyleSrc, new UriValue('https://fonts.googleapis.com'));

        $event->setCurrentPolicy($policy);
    }
}
```

### Old pattern: TypoScript CSP header (sites older than v12.3 only)

Do not combine this with the Core CSP above: two `Content-Security-Policy` headers are both
enforced, and `'unsafe-inline'` undoes the nonce-based protection Core applies. Keep it only on
installations that have no Core CSP handling yet.

```typoscript
config.additionalHeaders {
    10.header = Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline' https://www.googletagmanager.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: https:; frame-ancestors 'self';
}
```

## 7. SQL Injection Prevention

### Use QueryBuilder with bound parameters

```php
<?php
declare(strict_types=1);

// Unsafe: user input concatenated into SQL
$result = $connection->executeQuery(
    "SELECT * FROM pages WHERE uid = " . $_GET['id']
);

// Safe: Use QueryBuilder with prepared statements
$queryBuilder = $this->connectionPool->getQueryBuilderForTable('pages');
$result = $queryBuilder
    ->select('*')
    ->from('pages')
    ->where(
        $queryBuilder->expr()->eq(
            'uid',
            $queryBuilder->createNamedParameter($id, \TYPO3\CMS\Core\Database\Connection::PARAM_INT)
        )
    )
    ->executeQuery();
```

### Extbase Repository Safety

```php
<?php
declare(strict_types=1);

// Extbase automatically escapes parameters
$query = $this->createQuery();
$query->matching(
    $query->equals('uid', $id)  // Safe - auto-escaped
);
```

## 8. XSS Prevention

Fluid escapes `{variable}` output by default. The rule for a review is therefore short: every
`f:format.raw()` and every `escapeOutput = false` in a ViewHelper is a finding until the value is
shown to be trusted, and editor HTML goes through `<f:format.html>` (RTE-configured sanitising),
never through `raw`. TCA `max` on an `input` field is a length limit, not escaping: output of the
stored value still relies on Fluid or `htmlspecialchars()` at render time.

## 9. CSRF Protection

### Backend Requests

TYPO3 backend automatically includes CSRF tokens. For custom AJAX:

```php
<?php
declare(strict_types=1);

use TYPO3\CMS\Core\FormProtection\FormProtectionFactory;
use Psr\Http\Message\ServerRequestInterface;

final class MyController
{
    public function __construct(
        private readonly FormProtectionFactory $formProtectionFactory,
    ) {}

    public function generateToken(ServerRequestInterface $request): string
    {
        $formProtection = $this->formProtectionFactory->createFromRequest($request);
        return $formProtection->generateToken('myFormIdentifier');
    }

    public function validateToken(ServerRequestInterface $request, string $token): bool
    {
        $formProtection = $this->formProtectionFactory->createFromRequest($request);
        return $formProtection->validateToken($token, 'myFormIdentifier');
    }
}
```

### Frontend Forms (Extbase)

```html
<!-- Fluid generates its own reserved property-mapping fields. -->
<f:form action="submit" controller="Contact" method="post">
    <f:form.textfield name="message" />
</f:form>
```

`__trustedProperties` protects Extbase property mapping; it is not a session-bound CSRF
token. Do not inject that reserved field manually or claim `<f:form>` alone protects an
anonymous endpoint. The handler must reject missing/invalid CSRF tokens before side effects.
Core's [FormProtectionFactory](https://docs.typo3.org/m/typo3/reference-coreapi/14.3/en-us/ApiOverview/FormProtection/Index.html)
uses a dummy implementation without an authenticated frontend/backend user. For anonymous
forms, use the application's supported session-bound protection and prove rejection with
a forged cross-origin submission; do not present `dummyToken` as protection.

## Architectural Invariant: Single Choke Points & Defense in Depth

Do not rely on scattered Whac-A-Mole checks across controllers or templates:

- **Single choke point:** route every privileged write, authorization decision, file persistence
  step, and error sanitization through one central service or guard so security invariants are
  enforced once and audited in one place.
- **Defense in depth:** never depend on a single layer (prompts, client validation, or one route
  flag). Combine route access (`inheritAccessFromModule`), controller/record permission checks,
  parameterized queries, output escaping, strict upload boundaries, and runtime monitoring.
- **Automate recurring findings:** whenever a security review catches the same flaw twice, add
  a deterministic PHPStan/Rector rule, unit/functional regression test, or CI gate.

## Appendix

Everything that changed in v14 (MFA failure notifications, Install Tool password CLI, Redis Install Tool sessions, the stronger HMAC algorithm, `CipherService`, the `be_users` credential residue) and the related-skill links are in [references/v14-notes.md](references/v14-notes.md). The go-live and maintenance checklists and login rate limiting are in [references/checklists.md](references/checklists.md).

---

## Credits & Attribution


Source: https://github.com/dirnbauer/typo3-skills
