---
name: "security-incident-reporting"
description: "Builds security incident reports, DDoS post-mortems, timelines, IoC sections, CVE correlation, severity scoring, and blameless root cause analysis. Use when the user needs an incident report, post-mortem, forensics summary, security timeline, DDoS analysis, SIR, root cause analysis, or communication for a security event."
metadata:
  skill_type: capability
  version: "1.0.0"
  origin: "webconsulting"
  author: "webconsulting.at / Kurt Dirnbauer"
  based_on: "public guidance from NIST (SP 800-61), SANS Institute, CISA (NCISS), MITRE (ATT&CK) and the DDoS Resiliency Score"
license: "MIT / CC-BY-SA-4.0"
---
# Security Incident Reporting

> Source: https://github.com/dirnbauer/typo3-skills

## Rules

- **A live incident is a containment problem first.** Do not start the report. Preserve evidence
  that rotates away (web, access and auth logs, file timestamps, process and network state, a disk
  image before a rebuild), then contain. Offer a running timeline (Logbuch) as the interim
  deliverable, and warn that cleaning or rebuilding the host destroys the forensics the report needs.
- **Write from evidence, not memory.** Every timeline entry cites its source (log, alert, ticket);
  mark reconstructed or inferred entries as such.
- **Blameless is not causeless.** Name the technical root cause and the process gap behind it;
  remove individual blame, never the facts. Decline to obscure how the attacker got in: a hidden
  cause cannot prevent recurrence, and the customer's own notification duties (for example under
  GDPR Art. 33/34 or NIS2) depend on accurate facts.
- **Audience changes detail, not truth.** The [distribution levels](#8-report-distribution) decide
  how much technical detail each reader gets; no version contradicts the full report.
- Figures, names, IPs and costs in the templates below are illustrations. Replace or delete them.

## Sub-guide

- [SKILL-TYPO3.md](./SKILL-TYPO3.md): load when the compromised site is TYPO3 (forensic checklist,
  vulnerability classification, Security Team communication).

## Related Skills

- [security-audit](../security-audit/SKILL.md) - Pre-incident vulnerability assessment
- [typo3-security](../typo3-security/SKILL.md) - TYPO3 hardening

---

## 1. Incident Response Framework

### NIST SP 800-61 / SANS Harmonization

The phase columns use the SANS six-step model and the NIST Rev. 2 life cycle. NIST SP 800-61
Rev. 3 (April 2025) replaced that life cycle with the CSF 2.0 Functions. Its Table 1 maps the old
phases to the Functions in the last column; Rev. 2's single "Containment, Eradication & Recovery"
phase maps to Respond and Recover (verified 2026-10-31 against the published PDF). Cite Rev. 3 in
new reports and use the phases only to structure the document.

| Phase | NIST Rev. 2 | SANS | Documentation Focus | CSF 2.0 Function (Rev. 3) |
|-------|------|------|---------------------|------|
| 1 | Preparation | Preparation | Runbooks, contacts, tools | Govern, Identify, Protect |
| 2 | Detection & Analysis | Identification | Initial detection, triage | Detect |
| 3 | Containment | Containment | Isolation actions, timeline | Respond |
| 4 | Eradication | Eradication | Root cause removal | Respond |
| 5 | Recovery | Recovery | Service restoration | Recover |
| 6 | Post-Incident | Lessons Learned | Post-mortem, improvements | Identify (Improvement) |

### Documentation Principle

> **Logbuch-Prinzip**: Document in real-time during the incident, then consolidate into the post-mortem report. Never create reports retrospectively from memory.

---

## 2. Severity Rating Systems

### NCISS (National Cyber Incident Scoring System)

CISA's NCISS computes a weighted score from 0 to 100 and assigns one of six priority levels. The
weights and the score-to-level mapping are specific to the scoring organisation, so state the level
and say which weighting produced the score; do not quote fixed score bands as if CISA defined them
(checked 2026-10-31 against the CISA NCISS document).

| Priority level | Meaning (CISA) |
|----------------|----------------|
| Emergency (Black) | Imminent threat to wide-scale critical infrastructure, government stability or lives |
| Severe (Red) | Likely significant impact on public health or safety, national or economic security |
| High (Orange) | Likely demonstrable impact on the same areas or public confidence |
| Medium (Yellow) | May affect those areas |
| Low (Green) | Unlikely to affect those areas |
| Baseline (Blue: Minor / White: Negligible) | Highly unlikely to affect them; Minor still warrants scrutiny |

NCISS is a US national scale. For a single website incident the level is usually Baseline or Low;
say so rather than inflating it.

### DDoS Resiliency Score (DRS)

| Level | Description | Typical Bandwidth |
|-------|-------------|-------------------|
| 1-2 | Simple Floods | < 1 Gbps |
| 3-4 | Sophisticated Multi-Vector | 1-5 Gbps |
| 5-6 | Advanced (State-Actor Level) | 5-100 Gbps |
| 7 | Extreme (Hyper-Volumetric) | > 100 Gbps |

### CVSS Integration

For vulnerability-based incidents, include CVSS 4.0 base score (v3.1 accepted for legacy reports) from the [security-audit](../security-audit/SKILL.md) skill.

---

## 3. Incident Report Template

### Module A: Metadata & Executive Summary

```markdown
# Security Incident Report

## Metadata
| Field | Value |
|-------|-------|
| Incident ID | SIR-2026-001 |
| Classification | Confidential |
| Status | Closed / Active / Under Investigation |
| Detection Time | 2026-01-21 14:32 UTC |
| Resolution Time | 2026-01-21 15:17 UTC |
| MTTR | 45 minutes |
| Severity | Low (NCISS priority; score 38 from own weighting) |
| Lead Analyst | Jane Doe |
| Affected Systems | web-cluster-01, cdn-edge-eu |

## Executive Summary (max 200 words)

On [DATE], our monitoring systems detected [INCIDENT TYPE] targeting [SYSTEMS].
The attack [IMPACT DESCRIPTION]. Through [RESPONSE ACTIONS], normal operations
were restored within [TIMEFRAME]. [DATA IMPACT STATEMENT].

### Business Impact
- Service Availability: [Degraded/Offline for X minutes]
- Data Impact: [None/Potential exposure of X records]
- Financial Impact: [Estimated cost]
- Reputation Impact: [Public/Internal]
```

### Module B: Timeline (Chronological Analysis)

```markdown
## Incident Timeline

| Time (UTC) | Event | Source | Action Taken |
|------------|-------|--------|--------------|
| 14:32 | Traffic spike detected | Cloudflare Alert | On-call notified |
| 14:35 | 5x baseline traffic confirmed | Grafana | Incident declared |
| 14:38 | Geo-blocking activated | Cloudflare | EU/US traffic filtered |
| 14:42 | Attack vector identified: UDP amplification | DPI Analysis | Null-route for UDP/427 |
| 14:55 | Traffic normalized | Monitoring | Mitigation confirmed |
| 15:17 | All systems stable | Status page | Incident closed |

### Dwell Time Analysis
- Time to Detection (TTD): 0 minutes (automated)
- Time to Containment (TTC): 10 minutes
- Time to Eradication (TTE): 23 minutes
- Time to Recovery (TTR): 45 minutes
```

### Module C: Technical Analysis & IoCs

```markdown
## Technical Analysis

### Attack Vectors (MITRE ATT&CK)
- T1498: Network Denial of Service
- T1498.001: Direct Network Flood
- T1498.002: Reflection Amplification

### Indicators of Compromise (IoCs)

#### Network Artifacts
| Type | Value | Context |
|------|-------|---------|
| IP Range | 192.0.2.0/24 | Source (spoofed) |
| ASN | AS12345 | Amplification source |
| Port | UDP/427 | SLP Amplification |
| Signature | \x00\x00\x00\x00SLP | Payload pattern |

#### System Artifacts
| Type | Value | Hash (SHA256) |
|------|-------|---------------|
| Modified File | /var/www/shell.php | a1b2c3... |
| New User | backdoor_admin | N/A |
| Cron Job | /tmp/.hidden/beacon | d4e5f6... |

### Root Cause Analysis (5-Whys)
1. Why did the attack succeed? → Amplification ports were exposed
2. Why were ports exposed? → Firewall rules not updated after migration
3. Why weren't rules updated? → No automated validation in deployment
4. Why no automation? → Security review not in CI/CD pipeline
5. Why not in pipeline? → Technical debt, prioritized features

**Root Cause**: Missing security validation in deployment pipeline
```

---

## 4. DDoS Post-Mortem Analysis

### Metrics Table

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| Peak Bandwidth | 45 Gbps | 10 Gbps | Exceeded |
| Peak Packets/sec | 12M PPS | 5M PPS | Exceeded |
| Peak Requests/sec | 850K RPS | 100K RPS | Exceeded |
| Unique Source IPs | 145,000 | N/A | Amplification |
| Attack Duration | 45 min | N/A | - |
| Geographic Spread | 89 countries | N/A | Global botnet |

### Attack Vector Classification

| Vector | % of Traffic | Type | Mitigation |
|--------|--------------|------|------------|
| UDP Flood | 60% | Volumetric | Null-route |
| SYN Flood | 25% | Protocol | SYN cookies |
| HTTP Flood | 15% | Application | Rate limiting |

### Multi-Vector Detection

```
Was this a smoke-screen attack?
├── Volumetric attack started: 14:32
├── Application-layer probing detected: 14:38
├── Login brute-force attempts: 14:40-14:45
└── Conclusion: Coordinated multi-vector attack
```

---

## 5. CVE Correlation for DDoS

Map attack signatures to known vulnerabilities for threat intelligence.

### Amplification Vector CVE Table

| Attack Type | Port | Amplification Factor | CVE | Description |
|-------------|------|---------------------|-----|-------------|
| NTP Monlist | UDP/123 | 556x | CVE-2013-5211 | NTP mode 7 monlist |
| Memcached | UDP/11211 | 51,000x | CVE-2018-1000115 | UDP reflection |
| CLDAP | UDP/389 | 70x | Various | LDAP reflection |
| SLP | UDP/427 | 2,200x | CVE-2023-29552 | Service Location Protocol |
| DNS | UDP/53 | 54x | Various | Open resolver abuse |
| SSDP | UDP/1900 | 30x | Various | UPnP reflection |
| Chargen | UDP/19 | 358x | CVE-1999-0103 | Character generator |

### Analysis Example

```markdown
## CVE Correlation Analysis

Traffic analysis shows 40% of UDP flood originated from port 427.
Deep Packet Inspection confirmed payloads typical for CVE-2023-29552.

**Conclusion**: Botnet leveraging unpatched VMware ESXi instances as
SLP reflectors. Recommend:
1. Verify our infrastructure is not acting as reflector
2. Block UDP/427 at edge
3. Report to upstream provider
```

---

## 6. Impact Assessment Matrix

### Operational Impact

| Category | Level | Description |
|----------|-------|-------------|
| Availability | Critical | Complete outage for 15 minutes |
| Performance | High | 50% degradation for 30 minutes |
| Collateral | Medium | API gateway affected |

### Financial Impact

| Category | Estimated Cost |
|----------|----------------|
| Lost Revenue | $15,000 |
| Scrubbing Overage | $2,500 |
| Incident Response | $5,000 (8 person-hours) |
| **Total** | **$22,500** |

### Reputation Impact

| Channel | Severity | Action Required |
|---------|----------|-----------------|
| Social Media | Medium | Prepared statement |
| B2B Partners | Low | Direct notification |
| Press | None | No external coverage |

---

## 7. Blameless Post-Mortem

### Principles

1. **Focus on systems, not individuals**: "Why did the process allow X?" not "Who did X?"
2. **Assume good intentions**: Everyone acted with the best information available
3. **Learn, don't punish**: Goal is improvement, not blame
4. **Share openly**: Publish internally for organizational learning

### Post-Mortem Template

```markdown
## Post-Mortem: [Incident Title]

### What Happened
[Factual description of the incident]

### What Went Well
- Detection was automated (0 min TTD)
- On-call responded within SLA
- Communication was clear

### What Went Wrong
- Firewall rules were outdated
- No alerting for UDP traffic spikes
- Runbook was incomplete

### Action Items
| ID | Action | Owner | Due Date | Status |
|----|--------|-------|----------|--------|
| 1 | Add security validation to CI/CD | @devops | 2026-02-01 | Open |
| 2 | Update runbook with DDoS procedures | @security | 2026-01-28 | Open |
| 3 | Implement UDP traffic alerting | @sre | 2026-02-05 | Open |

### Lessons Learned
- Automated security gates prevent configuration drift
- Regular runbook reviews are essential
- Multi-vector attacks require layered defense
```

---

## 8. Report Distribution

### Classification Levels

| Level | Audience | Content |
|-------|----------|---------|
| Executive | C-Level, Board | Summary, business impact, remediation status |
| Technical | Security Team, SOC | Full IoCs, TTPs, forensic details |
| Legal | Legal, Compliance | Data impact, regulatory implications |
| Public | Customers, Press | Sanitized summary, no technical details |

### Retention (example policy; set per jurisdiction)

| Document Type | Retention | Storage |
|---------------|-----------|---------|
| Full Incident Report | 7 years | Encrypted archive |
| IoC Data | 2 years | Threat Intelligence Platform |
| Logs & Evidence | 1 year | Immutable storage |

---

## 9. Checklists

### Pre-Incident Preparation

- [ ] Incident response runbooks documented
- [ ] On-call rotation established
- [ ] Communication templates prepared
- [ ] Evidence collection tools ready
- [ ] Stakeholder contact list updated

### During Incident

- [ ] Incident declared and logged
- [ ] Timeline documentation started
- [ ] Evidence preserved (logs, packets)
- [ ] Stakeholders notified
- [ ] Status page updated

### Post-Incident

- [ ] Full incident report completed
- [ ] Post-mortem meeting scheduled
- [ ] Action items assigned and tracked
- [ ] Lessons learned documented
- [ ] Controls validated/improved

---

## References

- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) (April 2025, CSF 2.0-aligned; Rev. 2 withdrawn 2025-04-03)
- [SANS Incident Response](https://www.sans.org/white-papers/33901/)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [DDoS Resiliency Score](https://www.ddosresiliencyscore.org/)
- [CISA NCISS](https://www.cisa.gov/sites/default/files/2023-01/cisa_national_cyber_incident_scoring_system_s508c.pdf)

---

## Credits & Attribution

Written by webconsulting.at / Kurt Dirnbauer, following webconsulting's internal working handbook
"Handbuch für Advanced Security Incident Reporting" (not published).

It refers to public guidance that belongs to its publishers: NIST (SP 800-61), SANS Institute
(incident response steps), CISA (National Cyber Incident Scoring System), MITRE (ATT&CK) and the
DDoS Resiliency Score. Links are under [References](#references). None of them endorses this skill.


Source: https://github.com/dirnbauer/typo3-skills
