# Profile: Software

Use for applications, APIs, services and libraries.

## Artifacts

- **Use cases:** user-visible behaviour, one per goal an actor has.
- **Data design:** relational tables, document or vector collections, caches, queues; migrations per change (e.g. Alembic, Prisma, Flyway).
- **Sequence diagrams:** participants are layers and interfaces (router, service interface, repository interface, external API client).
- **Class extraction:** a router participant becomes a class; a service, repository or API client participant becomes an interface. Each message gives a relation from the sender to the receiver's interface. Data models come from the data design, implementations and factories from the module structure, and any other class (configuration, helper, base class) from any reason the developer justifies.
- **Class diagram:** interfaces, implementations, a factory per module, DTOs, data models, full method signatures.
- **Architecture rule (recommended):** each concern (auth, database, storage, search, payments...) is a module behind an interface, created by a factory; services depend only on interfaces.

## Infrastructure commits

Before the skeleton, tagged `[INFRA]`: repository layout, toolchain and lock files, linter and type checker, container files, CI, configuration and secret wiring, environments, an empty database with the migration tool installed. `Fills:` and `Changes:` then list class methods, such as `ISearchService.search`.

## Skeleton

Every method raises `NotImplementedError` (Python), `throw new Error("not implemented")` (TypeScript), `unimplemented!()` (Rust), `panic("not implemented")` (Go).

## Tests

| Level | Tool examples | Tag by use case |
| --- | --- | --- |
| Unit | pytest, Jest, Vitest, JUnit, go test | `@pytest.mark.uc("UC-001")`, `describe("UC-001", ...)` |
| Use case | pytest, Playwright, Cypress | one test per main/alternate/error flow |

## Project knowledge

`tools/dio_knowledge.py` reads the same tables for every project type. Methods and tests in the trace and traceability tables are written as `ISearchService.search` and `test_search__normal`.

## CI checks

Tests, lint, type check, migration check, `tools/dio_check.py`, `tools/dio_knowledge.py gaps`, SAST (Semgrep, Bandit, ESLint security), dependency audit (pip-audit, npm audit), image scan (Trivy), secret scan (gitleaks), SBOM (Syft), DAST on staging (OWASP ZAP).
