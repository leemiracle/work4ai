<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · page 7 Release & CI/CD Pipeline · fetched 2026-11-13 -->

# Release & CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/pre.json](.changeset/pre.json)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [RELEASING.md](RELEASING.md)
- [package.json](package.json)
- [scripts/check-migration-order.sh](scripts/check-migration-order.sh)

</details>



This section provides a high-level overview of the automated processes that ensure code quality and handle the distribution of TrueForge artifacts. The pipeline manages everything from pull request validation in `ci.yml` to the multi-stage release of npm packages, Docker images, and Helm charts via `release.yml` [.github/workflows/ci.yml:1-15](), [.github/workflows/release.yml:1-16]().

For full details on versioning and release mechanisms, see [Release Workflow & Changesets](#7.1). For details on PR validation and quality checks, see [CI Pipeline & Code Quality](#7.2).

---

## CI Pipeline & Code Quality

The Continuous Integration pipeline validates monorepo code health using path-based change detection and strict execution order checks [.github/workflows/ci.yml:17-91]().

*   **Change Detection**: `dorny/paths-filter` evaluates modified paths to selectively trigger checks for `packages/trueforge-core`, `packages/trueforge`, `packages/frontend`, `packages/trueforge-ui`, or database stores [.github/workflows/ci.yml:33-90]().
*   **Pipeline Stages**: Executes formatting (`pnpm format:check`), type-checking (`pnpm typecheck`), type-aware linting (`pnpm lint:ci`), and building (`pnpm build`) in a deterministic sequence [.github/workflows/ci.yml:112-174]().
*   **Store Contracts**: Tests database compatibility across both SQLite and Postgres backends. The `store` filter in `ci.yml` specifically targets changes in `packages/trueforge/src/db/**`, `packages/trueforge/tests/db/**`, and related core models and schemas to trigger these tests [.github/workflows/ci.yml:69-84]().
*   **Migration Ordering**: Scripts such as `scripts/check-migration-order.sh` guarantee that new database migrations strictly sort after existing ones on `origin/main` [scripts/check-migration-order.sh:1-49]().

For comprehensive documentation, refer to [CI Pipeline & Code Quality](#7.2).

### CI Workflow to Code Entity Mapping
The following diagram bridges natural language CI phases to their underlying workflow definitions and package scripts.

**CI Workflow Mapping**
```mermaid
graph TD
    subgraph "GitHub Actions"
        CI_WORKFLOW[".github/workflows/ci.yml"]
        MIG_CHECK["migration-order job"]
        TYPECHECK_BUILD["typecheck-and-build job"]
    end

    subgraph "Root package.json Scripts"
        FORMAT_CHECK["pnpm format:check"]
        TYPECHECK["pnpm typecheck"]
        LINT_CI["pnpm lint:ci"]
        BUILD["pnpm build"]
        CHECK_MIGRATION_ORDER["scripts/check-migration-order.sh"]
    end

    subgraph "Code Entities"
        TRUEFORGE_CORE["packages/trueforge-core"]
        TRUEFORGE["packages/trueforge"]
        FRONTEND["packages/frontend"]
        TRUEFORGE_UI["packages/trueforge-ui"]
        TRUEFORGE_SDK["packages/trueforge-sdk"]
        DB_MIGRATIONS["packages/trueforge/src/db/*/migrations"]
    end

    CI_WORKFLOW --> TYPECHECK_BUILD
    TYPECHECK_BUILD --> FORMAT_CHECK
    TYPECHECK_BUILD --> TYPECHECK
    TYPECHECK_BUILD --> LINT_CI
    TYPECHECK_BUILD --> BUILD

    CI_WORKFLOW --> MIG_CHECK
    MIG_CHECK --> CHECK_MIGRATION_ORDER

    TYPECHECK --> TRUEFORGE_CORE & TRUEFORGE_UI & TRUEFORGE & FRONTEND
    LINT_CI --> TRUEFORGE_CORE & TRUEFORGE_UI & TRUEFORGE & FRONTEND
    BUILD --> TRUEFORGE_CORE & TRUEFORGE_SDK & TRUEFORGE_UI & FRONTEND & TRUEFORGE

    CHECK_MIGRATION_ORDER --> DB_MIGRATIONS
```
Sources: [.github/workflows/ci.yml:1-196](), [package.json:22-26](), [package.json:54](), [package.json:9](), [scripts/check-migration-order.sh:1-49]()

---

## Release Workflow & Changesets

TrueForge implements a changesets-based release flow for version control and publishing across four public packages: `@truefoundry/trueforge-core`, `@truefoundry/trueforge`, `@truefoundry/trueforge-sdk`, and `@truefoundry/trueforge-ui` [RELEASING.md:36-41]().

*   **Versioning**: Changesets collect intent-driven version intents via `.changeset/*.md` files [RELEASING.md:51-53](). The `release.yml` workflow automates the version bumping and changelog generation process, creating a "Version Packages" PR when changesets are pending [.github/workflows/release.yml:60-97]().
*   **Trusted Publishing**: Public packages utilize GitHub OIDC token exchange (`id-token: write`) for secure publishing to npm without stored long-lived tokens [RELEASING.md:78-88](). The `publish` job in `release.yml` is configured with `id-token: write` permissions [.github/workflows/release.yml:175-176]().
*   **Promotion Chain**: Successful npm publication of `@truefoundry/trueforge` triggers downstream container image builds via `Dockerfile` and Helm chart release preparation [RELEASING.md:3-12](). This is handled by a reusable workflow `build-and-prepare-chart-release.yml` called after `@truefoundry/trueforge` is published [RELEASING.md:8-9]().
*   **Prerelease Mode**: The repository supports a prerelease mode, managed by the presence of `.changeset/pre.json`. This file, when present, configures versions to include a `rc` dist-tag, allowing for release candidate builds [RELEASING.md:67-74](), [.changeset/pre.json:1-4]().

For details on the publishing pipeline, RC modes, and OIDC setup, see [Release Workflow & Changesets](#7.1).

### Artifact Release Chain Mapping
This diagram maps the release pipeline stages to the physical configuration files and package directories.

**Artifact Release Chain**
```mermaid
graph LR
    subgraph "Source Control"
        CHANGESETS_DIR[".changeset/"]
        PRE_JSON[".changeset/pre.json"]
        DOCKERFILE["Dockerfile"]
        HELM_CHART_DIR["charts/trueforge/"]
    end

    subgraph "GitHub Actions Workflows"
        RELEASE_WFLOW[".github/workflows/release.yml"]
        BUILD_CHART_WFLOW["build-and-prepare-chart-release.yml"]
        RELEASE_CHART_WFLOW["release-chart.yml"]
    end

    subgraph "Published Artifacts"
        NPM_CORE["@truefoundry/trueforge-core (npm)"]
        NPM_TRUEFORGE["@truefoundry/trueforge (npm)"]
        NPM_SDK["@truefoundry/trueforge-sdk (npm)"]
        NPM_UI["@truefoundry/trueforge-ui (npm)"]
        PROD_IMAGE["trueforge:prod (Docker Image)"]
        HELM_CHART["trueforge (Helm Chart)"]
    end

    CHANGESETS_DIR -- "Version Packages PR" --> RELEASE_WFLOW
    PRE_JSON -- "Controls RC/latest" --> RELEASE_WFLOW
    RELEASE_WFLOW -- "pack job" --> NPM_CORE & NPM_TRUEFORGE & NPM_SDK & NPM_UI
    RELEASE_WFLOW -- "publish job (OIDC)" --> NPM_CORE & NPM_TRUEFORGE & NPM_SDK & NPM_UI
    NPM_TRUEFORGE -- "Published event" --> BUILD_CHART_WFLOW
    BUILD_CHART_WFLOW -- "Builds image" --> DOCKERFILE
    DOCKERFILE -- "Tagged with appVersion" --> PROD_IMAGE
    BUILD_CHART_WFLOW -- "Prepares chart release PR" --> HELM_CHART_DIR
    HELM_CHART_DIR -- "Merge PR / Push tag" --> RELEASE_CHART_WFLOW
    RELEASE_CHART_WFLOW -- "Packages & Pushes" --> HELM_CHART
```
Sources: [RELEASING.md:1-12](), [RELEASING.md:46-58](), [RELEASING.md:67-74](), [.github/workflows/release.yml:30-216](), [.changeset/pre.json:1-4]()

---

## SDK & Sandbox Automation

In addition to core application packages, dedicated pipelines maintain specialized components:

*   **SDK Generation**: The `sdk:generate` script, typically triggered by changes in the OpenAPI specification, uses Fern to generate the TypeScript SDK. This ensures `packages/trueforge-sdk` remains synchronized with the server's API [package.json:31](). The `changeset:sdk-regen` script also adds a changeset for the SDK when it's regenerated [package.json:15]().
*   **Sandbox Images**: Isolated execution runtimes are built using `packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile` and pushed via automated maintenance workflows [RELEASING.md:23](). The `push-sandbox-image.yml` workflow handles this process [RELEASING.md:11]().

For more information on client generation, see [SDK Generation Pipeline (Fern)](./4.2.md).

### Release & CI Summary Table

| Stage | Trigger | Tooling | Primary Artifacts |
| :--- | :--- | :--- | :--- |
| **Validation** | PR Push | `pnpm`, `jest`, `eslint` | Test reports, Lint results [.github/workflows/ci.yml:1-196]() |
| **SDK Regen** | Code Change | `Fern`, `openapi:write` | `packages/trueforge-sdk` [package.json:27](), [package.json:31]() |
| **Versioning** | Merge to Main | `Changesets` | `CHANGELOG.md`, `package.json` updates [RELEASING.md:51-55]() |
| **Publishing** | Merge Version PR | GitHub OIDC, `npm` | npm packages [.github/workflows/release.yml:167-216]() |
| **Promotion** | Post-npm Publish | `Docker`, `Helm` | Docker Image, Helm Chart [RELEASING.md:8-10]() |

Sources: [.github/workflows/ci.yml:1-196](), [RELEASING.md:1-25](), [package.json:27](), [package.json:31]()

---

