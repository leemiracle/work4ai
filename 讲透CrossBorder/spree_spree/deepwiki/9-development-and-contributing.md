<!-- source: DeepWiki mcp.deepwiki.com · repo spree/spree · page 9 Development and Contributing · fetched 2026-11-17 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [.github/CLA.md](.github/CLA.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/signatures/version1/cla.json](.github/signatures/version1/cla.json)
- [docs/api-reference/storefront.yaml](docs/api-reference/storefront.yaml)
- [docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx)
- [docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/developer/agentic/agent-skills.mdx](docs/developer/agentic/agent-skills.mdx)
- [docs/developer/agentic/llm-docs.mdx](docs/developer/agentic/llm-docs.mdx)
- [docs/developer/agentic/overview.mdx](docs/developer/agentic/overview.mdx)
- [docs/developer/cli/quickstart.mdx](docs/developer/cli/quickstart.mdx)
- [docs/developer/contributing/developing-spree.mdx](docs/developer/contributing/developing-spree.mdx)
- [docs/developer/create-spree-app/quickstart.mdx](docs/developer/create-spree-app/quickstart.mdx)
- [docs/developer/getting-started/quickstart.mdx](docs/developer/getting-started/quickstart.mdx)
- [docs/developer/sdk/quickstart.mdx](docs/developer/sdk/quickstart.mdx)
- [docs/developer/tutorial/introduction.mdx](docs/developer/tutorial/introduction.mdx)
- [docs/developer/upgrades/quickstart.mdx](docs/developer/upgrades/quickstart.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/style.css](docs/style.css)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/commands/upgrade.ts](packages/cli/src/commands/upgrade.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/tests/upgrade.test.ts](packages/cli/tests/upgrade.test.ts)
- [scripts/docker-compose.edge.yml](scripts/docker-compose.edge.yml)
- [scripts/server-setup.sh](scripts/server-setup.sh)

</details>



## Purpose and Scope
This page serves as a high-level overview for developers contributing to Spree Commerce or building advanced custom integrations. It summarizes the local environment bootstrapping, testing strategies, CI/CD pipelines, release management, and platform upgrade procedures. 

Spree is structured as a monorepo containing Ruby engines under `spree/`, TypeScript packages under `packages/`, and a local Rails development server containerized via Docker.

---

## Development Environment Setup

Spree provides automated setup scripts to bootstrap a local environment without requiring direct host installations of PostgreSQL, Redis, or Meilisearch [docs/developer/contributing/developing-spree.mdx:32-33](). The bootstrapping logic is driven by `scripts/server-setup.sh`, which configures `spree-starter` inside `./server/` and mounts local Ruby gems via edge mode Docker overlays (`scripts/docker-compose.edge.yml`) [docs/developer/contributing/developing-spree.mdx:38-39]().

```mermaid
graph TD
    subgraph "Host Environment"
        Pnpm["pnpm install"] --> ServerSetup["pnpm server:setup"]
    end
    
    subgraph "Docker Stack"
        ServerSetup --> Script["scripts/server-setup.sh"]
        Script --> Starter["server/ (spree-starter)"]
        Script --> Compose["scripts/docker-compose.edge.yml"]
        Compose --> Web["web (Rails Container)"]
        Compose --> DB["Postgres Container"]
        Web --> BindMount["Bind-mount spree/* gems"]
    end
```
Sources: [docs/developer/contributing/developing-spree.mdx:32-39](), [scripts/server-setup.sh:1-50]()

For detailed documentation on workspace pnpm scripts, sandbox configuration, and worktree setups, see [Development Environment Setup](#9.1).

Sources: [docs/developer/contributing/developing-spree.mdx:1-118]()

---

## Testing

Spree utilizes a multi-layered testing architecture tailored to its hybrid Ruby and TypeScript codebase:
- **Ruby Engines**: Each engine under `spree/` (`spree_core`, `spree_api`, etc.) maintains an independent RSpec suite operating against a generated test application (`test_app`) [.github/CONTRIBUTING.md:128-131]().
- **TypeScript Packages**: Packages under `packages/` use Vitest for unit validation and integration testing against active API endpoints [packages/cli/tests/upgrade.test.ts:1-15]() [packages/sdk/tests/integration/setup.ts:1-33]().
- **Dashboard E2E**: End-to-end browser workflows for the admin panel and dashboard packages are validated via Playwright [.github/CONTRIBUTING.md:182-184]().

For detailed instructions on running engine test matrices and factories, see [Testing](#9.2).

Sources: [.github/CONTRIBUTING.md:128-184](), [packages/cli/tests/upgrade.test.ts:1-60]()

---

## CI/CD, Releases and Changelogs

Continuous integration and automated deployments are managed via GitHub Actions workflows [ .github/workflows/tests.yml:1-124]() [.github/workflows/packages.yml:1-131](). Key pipelines include test matrices for Ruby engines across multiple database engines, package typechecking/build runs, security audits, and automated changesets-based versioning for `@spree/*` packages. Contributor licensing agreements (CLA) are verified automatically and recorded under `.github/signatures/version1/cla.json` [.github/signatures/version1/cla.json:1-10]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        CIWorkflow[".github/workflows/tests.yml"]
        PkgWorkflow[".github/workflows/packages.yml"]
        CLAStore[".github/signatures/version1/cla.json"]
        UpgradeCmd["packages/cli/src/commands/upgrade.ts"]
    end

    subgraph "Operations"
        CIWorkflow -->|Runs RSpec Matrix| RubyEngines["spree/* engines"]
        PkgWorkflow -->|Runs Vitest/Turbo| TSPkgs["packages/*"]
        CLAStore -->|Validates PRs| Contributors["Contributor PRs"]
        UpgradeCmd -->|Drives Migration| SpreeUpgrade["spree:upgrade rake task"]
    end
```
Sources: [.github/signatures/version1/cla.json:1-15](), [.github/workflows/tests.yml:1-50](), [packages/cli/src/commands/upgrade.ts:43-75]()

For comprehensive details on publishing workflows, changeset rules, and CLA enforcement, see [CI/CD, Releases and Changelogs](#9.3).

Sources: [.github/signatures/version1/cla.json:1-15](), [packages/cli/src/commands/upgrade.ts:43-110]()

---

## Upgrading to Spree 6.0

Upgrading instances to Spree 6.0 involves handling major architectural shifts, including the cart and order data model split, typed adjustments, inventory stock movements, category renamings (`taxon` to `category`), and customer domain migrations [packages/cli/src/commands/upgrade.ts:43-112](). The CLI command `spree upgrade` automates image updates, gem bumping, database migrations, and manifest-driven data backfills [packages/cli/src/commands/upgrade.ts:76-108]().

For step-by-step migration guides covering the 5.6 to 6.0 transition, see [Upgrading to Spree 6.0](#9.4).

Sources: [packages/cli/src/commands/upgrade.ts:43-112](), [docs/developer/cli/quickstart.mdx:95-120]()

---

## Documentation Site and Plans

Spree's documentation site is built on Mintlify, configured via `docs/docs.json` [docs/docs.json:1-10](). It aggregates developer guides, user manuals, API reference schemas (such as `docs/api-reference/storefront.yaml`), and design documents located under `docs/plans/`.

For more information on OpenAPI generation, snippet patterns, and the design document workflow, see [Documentation Site and Plans](#9.5).

Sources: [docs/docs.json:1-25](), [docs/api-reference/storefront.yaml:1-20]()

---

