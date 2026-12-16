<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 10 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [package.json](package.json)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/src/index.ts](packages/db/src/index.ts)

</details>



This page serves as a high-level overview of development practices, workflows, and architecture for contributors to the OneCLI codebase. For detailed information, consult the child pages:
- Monorepo Structure: See [Monorepo Structure](#10.1).
- Build System: See [Build System](#10.2).
- CI/CD Pipeline: See [CI/CD Pipeline](#10.3).
- Database Migrations: See [Database Migrations](#10.4).
- Testing Strategy: See [Testing Strategy](#10.5).

Sources: [package.json:1-54](), [CONTRIBUTING.md:1-103]()

---

## Monorepo Structure

OneCLI is organized as a pnpm workspace monorepo [package.json:38]() separating core applications under `apps/` and shared packages under `packages/`. It enforces shared linting, TypeScript configurations, and dependency conventions across all internal modules.

For details on the workspace layout, app-to-package relationships, and dependency conventions, see [Monorepo Structure](#10.1).

Sources: [package.json:1-54]()

---

## Build System

The project uses a Turbo task graph [package.json:5]() to orchestrate builds, linting, type-checking, and tests. Setup helpers like `scripts/setup/index.mjs` [package.json:7]() and custom launcher scripts like `scripts/dev.mjs` [package.json:6]() simplify local development workflows. Cargo release profiles govern Rust binaries.

For details on task graphs, caching, build helpers, and common commands, see [Build System](#10.2).

Sources: [package.json:4-27]()

---

## CI/CD Pipeline

GitHub Actions workflows execute continuous integration tasks including linting, building, TypeScript unit tests, Rust cargo tests, and end-to-end suites. Automated guards enforce client-bundle integrity, migration drift checks, and enterprise boundary compliance via tests such as `ee-boundary.test.ts` [packages/api/src/licensing/ee-boundary.test.ts:1-22](). Release-please handles versioning, and multi-architecture images are published to GHCR. Husky manages pre-push hooks [package.json:26]().

### CI and Boundary Enforcement Architecture

```mermaid
graph TD
    subgraph "Code Entities"
        BoundaryTest["packages/api/src/licensing/ee-boundary.test.ts"]
        PackageJson["package.json"]
        GitHubWorkflow[".github/workflows/ci.yml"]
    end

    subgraph "System Operations"
        PrePush["husky pre-push"] -- "Runs" --> Check["pnpm run check"]
        Check -- "Executes" --> LicensingTest["test:licensing"]
        LicensingTest -- "Invokes" --> BoundaryTest
        GitHubWorkflow -- "Triggers" --> CIBuild["pnpm build & test"]
    end

    BoundaryTest -.-> EELicense["LICENSE-ENTERPRISE"]
```

Sources: [package.json:13-15](), [packages/api/src/licensing/ee-boundary.test.ts:1-35]()

For details on workflow jobs, branch protections, guards, and release automation, see [CI/CD Pipeline](#10.3).

Sources: [package.json:13-26](), [packages/api/src/licensing/ee-boundary.test.ts:1-35]()

---

## Database Migrations

Database schema changes are managed via Prisma ORM (`packages/db/prisma/schema.prisma`). Developers use commands like `pnpm db:migrate` [package.json:23]() and `pnpm db:push` [package.json:22]() to apply schema changes, following conventions such as pluralization, snake_case constraints, and UUID denormalization.

For details on migration workflows, history conventions, and drift detection, see [Database Migrations](#10.4).

Sources: [package.json:21-24]()

---

## Testing Strategy

OneCLI employs a multi-tier testing strategy ranging from Vitest unit suites, `.pg.test.ts` Postgres proof suites with hermetic environment isolation, Rust `cargo test` suites, to gateway-e2e and hosted-e2e integration environments.

### Testing Harness Topology

```mermaid
graph TD
    subgraph "Test Harnesses"
        VitestUnit["Vitest Unit Tests"]
        PGTest["Postgres Proof Suites (.pg.test.ts)"]
        CargoTest["Rust Cargo Tests"]
        E2ESuites["Gateway & Hosted E2E Suites"]
    end

    subgraph "Code Entities & Scripts"
        TurboTest["turbo run test"]
        PackageScript["package.json test scripts"]
        LicensingTestTarget["pnpm --filter @onecli/api test:licensing"]
    end

    PackageScript -- "Invokes" --> TurboTest
    PackageScript -- "Invokes" --> LicensingTestTarget
    TurboTest -- "Executes" --> VitestUnit
    TurboTest -- "Executes" --> CargoTest
    PGTest -.-> DBClient["packages/db"]
    E2ESuites -.-> GatewayApp["apps/gateway"]
```

Sources: [package.json:13-25]()

For details on test tiers, environment isolation, proof suites, and execution harnesses, see [Testing Strategy](#10.5).

Sources: [package.json:13-25]()

---

