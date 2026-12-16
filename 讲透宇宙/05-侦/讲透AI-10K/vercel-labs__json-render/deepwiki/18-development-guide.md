<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 18 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.node-version](.node-version)
- [AGENTS.md](AGENTS.md)
- [package.json](package.json)
- [scripts/check-version-sync.js](scripts/check-version-sync.js)
- [scripts/sync-version.js](scripts/sync-version.js)

</details>



This guide provides an overview for contributors and maintainers of the `json-render` monorepo. It outlines the workspace layout, build and test orchestration, automated CI/CD release pipelines, code quality standards, and developer workflows.

For detailed information on specific topics, refer to the child pages:
- [Monorepo Structure](#18.1) — Explain workspace organization, pnpm workspaces, internal packages (`typescript-config`, `eslint-config`, `ui`, `react-state`), and conventions.
- [Build and Testing](#18.2) — Document Turborepo orchestration, tsup package builds, Vitest tests, and the tests/e2e suite (`state-store`, `ink`).
- [CI/CD and Release Pipeline](#18.3) — Document version sync scripts, npm publishing with provenance, GitHub release note extraction, and `ci.yml`/`release.yml` workflows.
- [Environment Configuration](#18.4) — Document environment variables (`AI_GATEWAY_*`, `KV_REST_API_*`, `RATE_LIMIT_*`), portless dev setup, and `.env.example` files.
- [Code Quality and Git Workflow](#18.5) — Document ESLint, Prettier, TypeScript configs, Husky hooks, lint-staged, commit conventions, and `AGENTS.md` constraints.
- [Skills System](#18.6) — Document the `skills/` directory: AI agent instruction files per package, installation via `npx`, `remotion-best-practices` rules, and skill-creator tooling.

---

## Monorepo Architecture

The `json-render` repository is structured as a `pnpm` workspace-based monorepo, orchestrated via Turborepo [package.json:14, 61-67](). Internal package dependencies use workspace protocol references.

**System Layer to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Core Logic"
        core["@json-render/core<br/>(packages/core)"]
        yaml["@json-render/yaml<br/>(packages/yaml)"]
    end
    
    subgraph "Renderers & UI"
        react["@json-render/react<br/>(packages/react)"]
        shad["@json-render/shadcn<br/>(packages/shadcn)"]
        vue["@json-render/vue<br/>(packages/vue)"]
        ink["@json-render/ink<br/>(packages/ink)"]
        devtools["@json-render/devtools<br/>(packages/devtools)"]
    end
    
    subgraph "Applications & Examples"
        web["apps/web<br/>(Next.js App)"]
        demo["examples/dashboard"]
        mcp["examples/mcp"]
        dt_ex["examples/devtools"]
    end
    
    core --> react
    core --> vue
    core --> yaml
    core --> ink
    core --> devtools
    react --> shad
    
    shad --> web
    core --> web
    yaml --> web
    devtools --> dt_ex
```
Sources: [package.json:61-67]()

For comprehensive details on workspace organization and internal configuration packages, see [Monorepo Structure](#18.1).

---

## Build System and Testing

Task orchestration is handled by `turbo` [package.json:14-20](), while individual package bundling leverages `tsup`. Testing across packages and end-to-end suites uses `vitest` [package.json:21-24]().

**Task Execution Flow**
```mermaid
graph LR
    subgraph "pnpm-scripts"
        build["'pnpm build'<br/>(turbo run build)"]
        lint["'pnpm lint'<br/>(turbo run lint)"]
        check["'pnpm type-check'<br/>(turbo run check-types)"]
        test["'pnpm test'<br/>(vitest run)"]
    end

    subgraph "Internal-Tools"
        tsup["'tsup'<br/>(Library Bundling)"]
        nextBuild["'next build'<br/>(App Compilation)"]
        vitest_runner["'vitest'<br/>(Unit Testing)"]
    end

    build --> tsup
    build --> nextBuild
    lint --> check
    test --> vitest_runner
```
Sources: [package.json:13-21]()

For more details on Turborepo pipelines, package compilation, and test execution, see [Build and Testing](#18.2).

---

## CI/CD and Release Pipeline

Releases and continuous integration are managed via GitHub Actions workflows [.github/workflows/ci.yml:1-88](), [.github/workflows/release.yml:1-166](). Version synchronization across all packages is enforced by canonical version checks against `@json-render/core` [scripts/check-version-sync.js:7-12]().

**Release Process Diagram**
```mermaid
graph TD
    A["Maintainer Bumps Version in packages/core/package.json"] --> B["Run pnpm run version:sync"];
    B --> C["All @json-render/* packages updated via scripts/sync-version.js"];
    C --> D["Push to main"];
    D --> E["CI Workflow check-release in .github/workflows/release.yml"];
    E -- "Version changed" --> F["CI Workflow publish to npm"];
    E -- "Version unchanged, GitHub release missing" --> G["CI Workflow github-release"];
    F --> H["Packages published to npm with provenance"];
    H --> G;
    G --> I["GitHub Release created from CHANGELOG.md"];
```
Sources: [.github/workflows/release.yml:1-166](), [scripts/sync-version.js:1-35](), [scripts/check-version-sync.js:1-38]()

For details on automated publishing, provenance flags, and workflow configuration, see [CI/CD and Release Pipeline](#18.3).

---

## Environment Configuration and Development Setup

Local development relies on `portless` to manage `.localhost` routing for applications and examples without hardcoded ports [AGENTS.md:46-52](). Node.js `24+` and `pnpm@11.1.3` are strictly required [package.json:53-55](), [.node-version:1]().

For details on required environment variables (`AI_GATEWAY_*`, `KV_REST_API_*`, etc.) and portless setup, see [Environment Configuration](#18.4).

---

## Code Quality and Git Workflow

Code quality is enforced through ESLint, Prettier, TypeScript configurations [package.json:18-20, 41-49](), Husky hooks, and `lint-staged` [package.json:25, 39, 58-60](). AI coding assistants and contributors must strictly adhere to constraints outlined in `AGENTS.md` [AGENTS.md:1-132]().

For details on linting rules, commit hooks, and agent instructions, see [Code Quality and Git Workflow](#18.5).

---

## Skills System

The repository includes a dedicated `skills/` directory containing AI agent instruction files for each package, installation utilities via `npx`, Remotion best practices, and tooling for skill creation.

For details on leveraging and authoring AI skills, see [Skills System](#18.6).

Sources: [AGENTS.md:75](), [package.json:1-68]()

---

