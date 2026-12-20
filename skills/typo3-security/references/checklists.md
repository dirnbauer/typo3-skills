# TYPO3 Security Checklists

## Login Rate Limiting

Core limits failed logins since v11.3 (#93825); v14 changed nothing here:

```php
// config/system/additional.php
// Login rate limits exist for BE (default 5) and FE (default 10) per `loginRateLimitInterval`,
// with `loginRateLimitIpExcludeList`; there is no `security.backend.rateLimiter` feature toggle (14.3.9)

// Configure rate limits
$GLOBALS['TYPO3_CONF_VARS']['BE']['loginRateLimit'] = 5;  // max attempts per `loginRateLimitInterval` (Core default '15 minutes' in 14.3.9), not per minute
```

## Security Audit Checklist

### Before Go-Live

- [ ] `displayErrors` = 0
- [ ] `debug` = false (BE and FE)
- [ ] `trustedHostsPattern` configured
- [ ] Install Tool disabled
- [ ] HTTPS enforced at the edge (web server / proxy); `BE.lockSSL` set for the backend (`lockSSL` is BE-only)
- [ ] Strong backend passwords (12+ chars)
- [ ] MFA enabled for admins
- [ ] File permissions correct
- [ ] Sensitive directories protected
- [ ] Error logs to files, not screen
- [ ] Encryption key unique
- [ ] CSP enabled
- [ ] Rate limiting enabled

### Regular Maintenance

- [ ] Update TYPO3 core monthly
- [ ] Update extensions monthly
- [ ] Review [security bulletins](https://news.typo3.com/security) as they are published
- [ ] Audit backend user accounts
- [ ] Review access logs
- [ ] Test backup restoration

### Monitoring

- [ ] Set up uptime monitoring
- [ ] Configure error alerting
- [ ] Monitor authentication failures
- [ ] Track file integrity (optional)

## Read-only report evidence

| Skill section | An application report can inspect | Additional evidence |
| --- | --- | --- |
| 1. Critical configuration | Effective debug and error settings, key length and proxy policy class | Key uniqueness, trust chain, environment identity and log delivery |
| 2. Trusted hosts | Effective policy and representative matching through Core | Expected origins from the site's inventory and how the proxy forwards the host |
| 3. Files and permissions | Public-root inventory, writable paths as PHP and upload policy flags | Effective access rules, ownership across deployments and safe upload and cache workflows |
| 4. Install Tool | Enable markers, configured password hash presence and relevant settings | Edge access policy, approved maintainers and shared session storage where applicable |
| 5. Backend accounts | Aggregate MFA, rate limit, hashing, password policy and inactive-account observations | Passkey and recovery behavior, least privilege and notification delivery |
| 6. CSP | Core feature flags and rollout state | Exact headers and representative page, form, consent, embed and backend journeys |
| 7–9. SQL, escaping and CSRF | References to retained source-review results | Review supported APIs and the current code at the deployed revision |
| Appendix and maintenance | Core version, relevant settings and aggregate credential migration evidence when available | Current advisories, successful restore, uptime, alert delivery and operator confirmations |

Verify the authenticated admin can render the report and that an editor and an unauthenticated
client cannot access it. Keep the response private and uncached. Return categories and counts
without secret values or raw account data. On 12.4/13.4, leave v14-only criteria unverified
unless another version-specific check supplies equivalent evidence.

## Security Resources

- **TYPO3 Security**: https://typo3.org/security (advisories, team contact, coordinated releases)
- **Security Guide**: https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/Security/Index.html
- **v14 changelog index**: https://docs.typo3.org/c/typo3/cms-core/main/en-us/Changelog-14.html

The v14-only security changes (HMAC algorithm, `CipherService`, MFA notifications, Install Tool
CLI and sessions, credential residue) are collected in [v14-notes.md](v14-notes.md).
