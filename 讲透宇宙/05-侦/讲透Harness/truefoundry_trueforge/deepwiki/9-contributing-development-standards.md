<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · page 9 Contributing & Development Standards · fetched 2026-11-13 -->

# Contributing & Development Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/generate-sdk.yaml](.github/workflows/generate-sdk.yaml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [packages/frontend/README.md](packages/frontend/README.md)
- [packages/frontend/src/publicPath.ts](packages/frontend/src/publicPath.ts)
- [packages/frontend/tests/publicPath.test.ts](packages/frontend/tests/publicPath.test.ts)
- [packages/frontend/vite.config.ts](packages/frontend/vite.config.ts)
- [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentMetricsServer.test.ts](packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentMetricsServer.test.ts)
- [packages/trueforge/.cursor/BUGBOT.md](packages/trueforge/.cursor/BUGBOT.md)
- [packages/trueforge/AGENTS.md](packages/trueforge/AGENTS.md)
- [packages/trueforge/src/apis/sessionMetrics.ts](packages/trueforge/src/apis/sessionMetrics.ts)
- [packages/trueforge/src/routes/sessionMetricsRoutes.ts](packages/trueforge/src/routes/sessionMetricsRoutes.ts)
- [scripts/generate-sdk.sh](scripts/generate-sdk.sh)

</details>



This page outlines the engineering principles, coding standards, and synchronization rules required for contributing to the TrueForge monorepo. TrueForge is a high-integrity agent harness where consistency between the core execution loop, the HTTP server, and the generated SDKs is strictly enforced through automated checks, strict TypeScript patterns, and rigorous workspace validation rules [CONTRIBUTING.md:1-4](), [AGENTS.md:1-22]().

## Core Coding & TypeScript Standards

TrueForge enforces strict architectural rules codified in `AGENTS.md` and repository review rules to ensure that the agent runtime remains predictable and maintainable. Codebases rely heavily on sound TypeScript types, Zod validation, and robust error handling [AGENTS.md:7-12]().

*   **No Type Assertions:** The use of `as T`, `as unknown`, non-null assertions (`!`), or `as never` to bypass type errors is strictly prohibited [AGENTS.md:7-7]().
*   **Zod-First Types:** All runtime types must be derived using named `z.infer<typeof Schema>` aliases. Hand-written interfaces or duplicate schemas are not allowed [AGENTS.md:11-11]().
*   **Discriminated Unions:** `z.discriminatedUnion` must be used whenever every member carries a shared literal discriminator field [AGENTS.md:19-19]().
*   **Options Objects:** Functions with more than one parameter of the same type must take a single options object instead of positional parameters [AGENTS.md:18-18]().
*   **Error Preservation:** When catching an error and throwing another, the new error must preserve the original failure via `{ cause: caught }` [AGENTS.md:8-8]().
*   **Wire Format & Environment:** All HTTP parameters, JSON request/response fields, and database identifiers must use `snake_case` [AGENTS.md:20-20](). Server code must read environment variables via `packages/trueforge/src/config.ts` rather than `process.env` directly [AGENTS.md:21-21]().

For detailed implementation patterns, options-object requirements, and schema design, see **[TypeScript & Schema Conventions](#9.1)**.

**Development Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        API["API Definition"]
        ENV["Environment Config"]
        LOG["Error Logging"]
        UI_STYLES["UI Styling"]
    end

    subgraph "Code Entity Space"
        API --> ZOD["z.infer<typeof Schema>"]
        API --> OPENAPI[".github/fern/openapi/openapi.json"]
        ENV --> CONFIG["packages/trueforge/src/config.ts"]
        ENV --> DOTENV["packages/trueforge/.env.example"]
        LOG --> CAUSE["{ cause: caught }"]
        UI_STYLES --> REM["rem units"]
        UI_STYLES --> TAILWIND["Tailwind utilities"]
    end

    ZOD -- "derives types from" --> SCHEMA_DEFS["Zod Schemas"]
    OPENAPI -- "generates" --> SDK["packages/trueforge-sdk"]
    CONFIG -- "reads from" --> PROCESS_ENV["process.env"]
    CAUSE -- "used in" --> ERROR_HANDLING["Error constructors"]
    REM -- "used for" --> CSS_LENGTHS["CSS lengths"]
    TAILWIND -- "used for" --> STYLING_SYSTEM["Styling system"]
```
Sources: [AGENTS.md:6-22](), [CONTRIBUTING.md:64-73](), [.github/workflows/generate-sdk.yaml:11-24](), [AGENTS.md:22-22]()

Sources: [AGENTS.md:7-21](), [packages/trueforge/.cursor/BUGBOT.md:1-66]()

## Workspace Synchronization & Pipelines

TrueForge is a `pnpm` workspace (`packages/trueforge`, `packages/trueforge-core`, `packages/trueforge-ui`, `packages/trueforge-sdk`, `packages/frontend`) where changes in shared packages or route definitions necessitate automatic synchronization across OpenAPI specs, SDKs, and environment configurations [CONTRIBUTING.md:64-73](), [AGENTS.md:2-16]().

*   **OpenAPI & SDK Generation:** OpenAPI specs under `.github/fern/openapi/openapi.json` and `docs/openapi.json` are autogenerated in CI via scripts like `openapi:write` and must not be edited manually [AGENTS.md:15-15](). Similarly, SDK code under `packages/trueforge-sdk` is autogenerated via Fern and must remain unedited by hand [AGENTS.md:16-16](), [scripts/generate-sdk.sh:1-29]().
*   **Infrastructure Settings:** Shared Postgres and Redis settings across `docker-compose.yml` and `docker-compose.dev.yml` (image versions, health checks, environment files) must stay synchronized [AGENTS.md:5-5]().
*   **Changesets:** Any modifications to published package code or the bundled frontend app require a new `.changeset/*.md` file generated via `pnpm changeset` [AGENTS.md:4-4]().

**Infrastructure & Pipeline Mapping**
```mermaid
graph LR
    subgraph "Source Changes"
        ROUTES["packages/trueforge/src/routes/*.ts"]
        CORE["packages/trueforge-core/src/**"]
        FERN_CONFIG[".github/fern/generators.yml"]
    end

    subgraph "Generation Pipelines"
        OPENAPI_WRITE["pnpm openapi:write"]
        SDK_GENERATE["pnpm sdk:generate"]
    end

    subgraph "Synchronized Outputs"
        SPEC[".github/fern/openapi/openapi.json"]
        DOCSPEC["docs/openapi.json"]
        SDK_PACKAGE["packages/trueforge-sdk"]
        PNPM_LOCK["pnpm-lock.yaml"]
        CHANGESET[".changeset/*.md"]
    end

    ROUTES -- "defines API" --> OPENAPI_WRITE
    CORE -- "defines types" --> OPENAPI_WRITE
    OPENAPI_WRITE --> SPEC
    OPENAPI_WRITE --> DOCSPEC
    SPEC -- "input to" --> SDK_GENERATE
    FERN_CONFIG -- "configures" --> SDK_GENERATE
    SDK_GENERATE --> SDK_PACKAGE
    SDK_GENERATE --> PNPM_LOCK
    SDK_GENERATE --> CHANGESET
```
Sources: [AGENTS.md:2-16](), [.github/workflows/generate-sdk.yaml:8-97](), [scripts/generate-sdk.sh:20-29](), [.github/workflows/generate-sdk.yaml:100-115](), [.github/workflows/generate-sdk.yaml:155-157]()

Sources: [CONTRIBUTING.md:64-73](), [AGENTS.md:2-16](), [.github/workflows/generate-sdk.yaml:1-160]()

## Pull Request Lifecycle & Local Workflow

Contributions follow a structured lifecycle from issue discussion to pull request review, testing, and merging [CONTRIBUTING.md:9-15]().

*   **PR Approvals:** Pull requests for non-trivial changes or new features require prior maintainer approval on an associated issue [CONTRIBUTING.md:9-11]().
*   **PR Checklist & Testing:** PRs must include passing local checks (`pnpm build`, `pnpm test`, `pnpm typecheck`, `pnpm lint:ci`, `pnpm format:check`) and mirror test layouts under package-top-level directories [.github/PULL_REQUEST_TEMPLATE.md:15-21](), [AGENTS.md:17-17]().
*   **Development Topologies:** Local execution supports zero-infra Standalone SQLite mode (`pnpm standalone:dev`) and multi-replica Postgres + Redis mode (`pnpm dev:infra` and `pnpm dev`) [CONTRIBUTING.md:85-107]().

For a step-by-step setup guide, script reference, and lint/prettier configuration, see **[Local Development Workflow](#9.2)**.

Sources: [CONTRIBUTING.md:9-107](), [.github/PULL_REQUEST_TEMPLATE.md:1-21](), [AGENTS.md:17-17]()

## Security Policy

Security vulnerabilities must never be reported via public GitHub issues. All security disclosures and vulnerability reports should be directed through private communication channels or GitHub's private vulnerability reporting mechanism [CONTRIBUTING.md:17-17]().

Sources: [CONTRIBUTING.md:17-17]()

***

### Child Pages
*   **[TypeScript & Schema Conventions](#9.1)** — Detailed guide on Zod patterns, discriminated unions, cause-preserving errors, options-object parameters, and snake_case wire shapes.
*   **[Local Development Workflow](#9.2)** — Environment setup, `pnpm` script reference, dev modes, and Docker infrastructure configurations.

---

