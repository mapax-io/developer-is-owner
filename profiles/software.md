# Profile: Software

Use for applications, APIs, services and libraries.

## Artifacts

- **Use cases:** user-visible behaviour, one per goal an actor has.
- **Data design:** relational tables, document or vector collections, caches, queues; migrations per change (e.g. Alembic, Prisma, Flyway).
- **Sequence diagrams:** participants are layers and interfaces (router, service interface, repository interface, external API client).
- **Class diagram:** interfaces, implementations, a factory per module, DTOs, data models, full method signatures.
- **Architecture rule (recommended):** each concern (auth, database, storage, search, payments...) is a module behind an interface, created by a factory; services depend only on interfaces.

## Skeleton

Every method raises `NotImplementedError` (Python), `throw new Error("not implemented")` (TypeScript), `unimplemented!()` (Rust), `panic("not implemented")` (Go).

## Tests

| Level | Tool examples | Tag by use case |
| --- | --- | --- |
| Unit | pytest, Jest, Vitest, JUnit, go test | `@pytest.mark.uc("UC-001")`, `describe("UC-001", ...)` |
| Use case | pytest, Playwright, Cypress | one test per main/alternate/error flow |

## CI checks

Tests, lint, type check, migration check, `tools/dio_check.py`, SAST (Semgrep, Bandit, ESLint security), dependency audit (pip-audit, npm audit), image scan (Trivy), secret scan (gitleaks), SBOM (Syft), DAST on staging (OWASP ZAP).
