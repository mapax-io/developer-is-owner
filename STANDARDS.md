# Standards behind Developer is Owner

Developer is Owner (DIO) borrows specific practices from ten established standards and maps each one to a gate, an artifact and a piece of evidence, so a project run under DIO can show an auditor or client where every control lives.

**What this does and does not mean.** Following DIO makes a project *aligned with* these standards and *audit-ready*. It does not make it certified or attested: ISO/IEC 27001 and ISO/IEC 42001 certification need an accredited certification body to audit a whole management system, and a SOC 2 report needs an independent CPA firm. DIO covers the development lifecycle slice of those systems, not the whole organisation (HR, physical security, finance and so on).

## At a glance

| Standard | What DIO takes from it | Where it lands in DIO |
| --- | --- | --- |
| ISO/IEC 27001:2022 | Risk-based security controls for development (Annex A 8.25–8.33), asset inventory, supplier control | Gates G1, G4, G6, G7; `docs/security/` |
| SOC 2 (Trust Services Criteria) | Evidence that every change was authorised, reviewed, tested and approved; access reviews; incident response | Update method, pull requests, evidence pack |
| OWASP ASVS 5.0 | Testable security requirements, at Level 1, 2 or 3 | Phase 1 (REQ type Security), Phase 8 tests |
| OWASP Top 10:2025 | The ten most common web risks as a checklist for threat models and tests | Phase 6 threat models, G4 |
| OWASP SAMM | A maturity score for the team's security practice, reviewed yearly | Yearly self-assessment |
| NIST SSDF (SP 800-218) | A complete list of secure development practices to check DIO against | Whole lifecycle (mapping below) |
| SLSA (Build track) | Provenance for builds, so a release can be traced to its source commit | Phase 10, G7 |
| SBOM (SPDX or CycloneDX) and OpenSSF Scorecard | A bill of materials per release; an automatic score of repo hygiene | CI, evidence pack |
| ISO/IEC 42001:2023 | Governance of AI use: a register of AI tools, human oversight, impact review | Roles, supplier register, G6 review |
| DORA metrics and ITIL change enablement | Delivery performance numbers and a standard change process | DevOps profile, release notes |

Each project tracks its own status in `docs/security/compliance-matrix.md` (template in `templates/docs/security/`).

## ISO/IEC 27001:2022

DIO adopts these Annex A controls. The 15 controls in the handbook (§16) are the day-to-day form of this table.

| Annex A control | DIO practice | Gate | Evidence |
| --- | --- | --- | --- |
| 5.8 Information security in project management | Security REQs and threat models are required artifacts of every project | G1, G4 | requirements.md, threat models |
| 5.9 Inventory of information and assets | Data design lists every entity, store and its classification | G4 | data-design.md |
| 5.12 Classification of information | Each entity is public, internal, confidential or PII | G4 | data-design.md |
| 5.15, 8.2, 8.5 Access control, privileged access, authentication | MFA, least privilege, quarterly access review | G7 | Access review record |
| 5.19–5.23 Supplier relationships, cloud services | Supplier and AI tool register | G1, G7 | suppliers.md |
| 5.24–5.28 Incident management | Incident log; every incident ends in a BUG or CR | Ongoing | incidents.md |
| 5.34 Privacy and protection of PII | PII columns marked, masked in non-production | G4 | data-design.md |
| 8.4 Access to source code | Protected main branch, reviewed pull requests | G6 | Branch protection, PRs |
| 8.8 Management of technical vulnerabilities | Dependency and image scans, SBOM, yearly pen test | G6, G7 | Scan reports |
| 8.9 Configuration management | Infrastructure and config as code, set up in `[INFRA]` commits and changed only through the update method | G5, G6 | HISTORY.md |
| 8.13 Information backup | Tested restore before each release | G7 | Restore test record |
| 8.15, 8.16 Logging, monitoring | Audit log for auth and admin actions, alerts | G4, G6 | Log and alert config |
| 8.24 Use of cryptography | Encryption in transit and at rest; secrets in a secret store | G4 | data-design.md, secret scan |
| 8.25 Secure development life cycle | DIO itself | All | This repo |
| 8.26 Application security requirements | ASVS-based REQs | G1 | asvs-map.md |
| 8.27 Secure system architecture | Threat model per use case; interfaces and factories | G4 | Threat models, class diagram |
| 8.28 Secure coding | SAST, type checks, code review | G6 | CI report |
| 8.29 Security testing in development and acceptance | Security tests per security REQ; DAST on staging | G5, G7 | Test and DAST reports |
| 8.31 Separation of environments | Separate dev, staging and production | G7 | Environment register |
| 8.32 Change management | Update method, change requests with an impact list from `tools/dio_knowledge.py` | Every change | HISTORY.md, change-requests.md |
| 8.33 Test information | No production data in tests | G5 | Test fixtures |

**Risk assessment (clause 6.1).** `docs/security/risk-register.md` is extended from accepted findings to a full register: each risk has likelihood, impact, owner, treatment and review date, and it is reviewed at G1, G4 and G7.

## SOC 2 Trust Services Criteria

SOC 2 auditors test that controls *operated* over a period, so DIO's evidence is produced as a side effect of normal work.

| Criteria | What an auditor asks | DIO evidence |
| --- | --- | --- |
| CC3.2 Risk identification | How are risks found and assessed? | Risk register, threat models |
| CC6.1–CC6.3 Logical access | Who can change code and production, and is it reviewed? | Branch protection, access review record |
| CC6.6–CC6.8 Boundaries, transmission, malicious software | Is data protected in transit; are dependencies checked? | data-design.md, scan reports, SBOM |
| CC7.1 Vulnerability detection | Are vulnerabilities found continuously? | CI scans, Dependabot |
| CC7.2 Monitoring | Are anomalies detected? | Alerts configuration |
| CC7.3–CC7.5 Incident response | Are incidents handled and learned from? | incidents.md, BUG and CR links |
| CC8.1 Change management | Was each change authorised, tested and approved before production? | Numbered commit + HISTORY entry + reviewed PR + G7 approval |
| CC9.2 Vendor management | Are suppliers assessed? | suppliers.md |
| A1.2 Recovery | Are backups tested? | Restore test record |

**Separation of duties.** SOC 2 expects the person who writes a change not to be the only one who approves it. In DIO the AI writes and the developer approves; a team of two or more should also require a second reviewer on pull requests to `main`.

## OWASP ASVS 5.0

Choose a level at G1: Level 1 for low-risk internal tools, Level 2 for most applications (the default), Level 3 for high-value or regulated systems. Each applicable ASVS requirement becomes a REQ of type Security, a row in `asvs-map.md` and at least one test.

## OWASP Top 10:2025

Every threat model (Phase 6) checks its use case against each category, and G4 confirms a mitigation and a test exist where one applies.

| Category | Where DIO handles it |
| --- | --- |
| A01 Broken Access Control | Access rules per use case in sequence diagrams; authorization tests per error flow |
| A02 Security Misconfiguration | Config as code, policy checks, secure defaults, environment separation |
| A03 Software Supply Chain Failures | Dependency scans, SBOM, pinned dependencies, SLSA provenance |
| A04 Cryptographic Failures | Data classification, encryption rules in data design |
| A05 Injection | Typed interfaces, parameterised queries, SAST, tests with hostile input |
| A06 Insecure Design | Use cases with error flows and threat models before any code |
| A07 Authentication Failures | ASVS authentication requirements as REQs and tests |
| A08 Software or Data Integrity Failures | Signed releases and provenance, reviewed changes only |
| A09 Security Logging and Alerting Failures | Audit log and alerts designed in Phase 6 |
| A10 Mishandling of Exceptional Conditions | Every error flow in the use case has a sequence branch and a test |

## OWASP SAMM

Once a year, and at the first production release, score the team on SAMM's five business functions and record the result in `docs/evidence/`. DIO already covers most practices; the score shows where to improve next.

| SAMM business function | DIO coverage |
| --- | --- |
| Governance | Roles, gates, this standards map |
| Design | Requirements, threat models, design freeze at G4 |
| Implementation | Secure build in CI, dependency management, skeleton-first coding |
| Verification | Tests first, SAST, DAST, review at G6 |
| Operations | Incident log, environment separation, restore tests |

## NIST SSDF (SP 800-218)

The SSDF is the most complete checklist of secure development practices, so DIO maps every practice group to a phase.

| SSDF practice | DIO |
| --- | --- |
| PO.1 Define security requirements | Phase 1, ASVS REQs |
| PO.2 Roles and responsibilities | Roles table, gates |
| PO.3 Supporting toolchains | CI workflow, `tools/dio_check.py`, `tools/dio_knowledge.py` |
| PO.4 Criteria for security checks | Gate rules (no open critical/high at G6) |
| PO.5 Secure environments | Environment separation, access control |
| PS.1 Protect code from unauthorized access | Protected main, reviewed PRs |
| PS.2 Verify release integrity | Signed tags and SLSA provenance |
| PS.3 Archive and protect each release | Evidence pack, SBOM per release |
| PW.1 Design to meet security requirements | Threat models, design freeze |
| PW.2 Review the design | Gate G4 |
| PW.4 Reuse well-secured software | Supplier register, dependency scans |
| PW.5 Secure coding practices | Secure coding standard, SAST |
| PW.6 Secure build configuration | CI as code |
| PW.7 Review and analyse code | G6 review, SAST |
| PW.8 Test executable code | Tests first, DAST |
| PW.9 Secure defaults | Policy checks, config as code |
| RV.1 Identify vulnerabilities continuously | Scheduled scans, Dependabot |
| RV.2 Assess and remediate | Risk register with expiry dates, BUG method |
| RV.3 Analyse root causes | Incident follow-up into BUG or CR |

## SLSA (Build track)

SLSA rates how much you can trust that a release was built from the reviewed source.

- **Target Build Level 2 at the first production release:** builds run only in hosted CI (for example GitHub Actions), and CI produces signed provenance for each release artifact (for example with GitHub artifact attestations).
- **Build Level 3 later** for high-assurance projects: hardened, isolated build runners.
- Provenance files go into the release's evidence pack.

## SBOM and OpenSSF Scorecard

- **SBOM:** every release ships an SBOM in SPDX or CycloneDX format (the template CI produces SPDX with Syft), stored in the evidence pack.
- **OpenSSF Scorecard:** run it on the repository in CI or monthly. Its checks (branch protection, code review, pinned dependencies, token permissions, dependency update tool, SAST, security policy, signed releases) match DIO's gates, so a low score is an early warning that a gate is being skipped.

## ISO/IEC 42001:2023 (AI management)

DIO is built around an AI assistant, so it borrows the parts of ISO/IEC 42001 that govern AI use in development:

- **Inventory of AI systems:** every AI model and tool used is in `suppliers.md`, with what data it sees and its terms.
- **Human oversight:** the developer approves every gate and every AI-drawn sketchnote; the AI never merges, deploys or approves.
- **Impact and risk review:** risks from AI use (leaked secrets in prompts, licence issues in generated code, wrong code) are in the risk register.
- **Records:** every AI-written change is traceable through its commit, history entry and review.

## DORA metrics and ITIL change enablement (DevOps profile)

- **DORA metrics,** recorded per release in `releases.md`: deployment frequency, lead time for changes, change failure rate, and failed deployment recovery time.
- **ITIL change enablement:** DIO's change request method is the "normal change" path; routine, pre-approved operations (for example a documented secret rotation) can be listed as routine changes in a DevOps project's `docs/runbooks.md` so they still get a numbered update but no new CR.

## Where DevOps projects keep the evidence

A DevOps project has [its own ten steps](profiles/devops.md) and different documents. The controls and gates above stay the same; the evidence is in these places.

| Controls above | DevOps step | Evidence |
| --- | --- | --- |
| ISO 27001 5.9, 5.12; supplier control | 1 Discovery | discovery.md, suppliers.md |
| ISO 27001 5.23, 8.24, 8.27, 8.31; SOC 2 CC6.6, CC6.7 | 4 Solution architecture, G3 | decisions.md, architecture.md |
| ISO 27001 8.2, 8.5, 8.8; SOC 2 CC6.1 to CC6.8; Top 10 A02, A03 | 5 Security design, G4 | security/measures.md, threat models |
| ISO 27001 8.15, 8.16; SOC 2 CC7.2; Top 10 A09 | 6 Monitoring and reporting design, G4 | monitoring.md |
| ISO 27001 8.9, 8.32; SOC 2 CC8.1 | 8 and 9, G5 and G6 | Pipeline runs, agreed plans, HISTORY.md |
| ISO 27001 5.24 to 5.28, 8.13; SOC 2 A1.2, CC7.3 to CC7.5 | 10 Readiness, G7, and operation | runbooks.md, operation log, incidents.md |

OWASP ASVS applies only to a web interface or API the project exposes; other security requirements come from discovery and the chosen platform's hardening guide. DevOps projects also record the fifth DORA metric, deployment rework rate.

## Adding or dropping a standard

The standards map itself changes only through a change request on this repo, with a history entry, so every project can see when DIO's control set changed.

## Sources

- [ISO/IEC 27001:2022 Annex A 8.25](https://www.isms.online/iso-27001/annex-a-2022/8-25-secure-development-life-cycle-2022/) and [Annex A 8.28](https://advisera.com/iso27001/control-8-28-secure-coding/)
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/)
- [NIST SP 800-218 SSDF](https://csrc.nist.gov/pubs/sp/800/218/final)
- [SLSA security levels](https://slsa.dev/spec/v1.1/levels)
