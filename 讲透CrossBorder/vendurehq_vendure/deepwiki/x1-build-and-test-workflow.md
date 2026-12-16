<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Build and Test Workflow · fetched 2026-11-17 -->

# Build and Test Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/codegen.yml](.github/workflows/codegen.yml)
- [.github/workflows/publish_and_install.yml](.github/workflows/publish_and_install.yml)
- [.github/workflows/publish_to_npm.yml](.github/workflows/publish_to_npm.yml)
- [.github/workflows/scripts/dashboard-tests.js](.github/workflows/scripts/dashboard-tests.js)
- [.github/workflows/scripts/setup-test-plugin.js](.github/workflows/scripts/setup-test-plugin.js)
- [.github/workflows/scripts/smoke-tests.js](.github/workflows/scripts/smoke-tests.js)
- [.github/workflows/scripts/test-plugin/dashboard/index.tsx](.github/workflows/scripts/test-plugin/dashboard/index.tsx)
- [.github/workflows/scripts/test-plugin/test.plugin.ts](.github/workflows/scripts/test-plugin/test.plugin.ts)
- [.github/workflows/verdaccio/config.yaml](.github/workflows/verdaccio/config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/inputrules.ts](packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/inputrules.ts)
- [packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/keymap.ts](packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/keymap.ts)
- [packages/core/e2e/default-scheduler-plugin.e2e-spec.ts](packages/core/e2e/default-scheduler-plugin.e2e-spec.ts)
- [packages/core/e2e/default-search-plugin-uuids.e2e-spec.ts](packages/core/e2e/default-search-plugin-uuids.e2e-spec.ts)
- [packages/core/src/common/generate-public-id.ts](packages/core/src/common/generate-public-id.ts)
- [packages/core/src/config/catalog/default-collection-filters.ts](packages/core/src/config/catalog/default-collection-filters.ts)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dev-server/test-plugins/reviews/package.json](packages/dev-server/test-plugins/reviews/package.json)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



## Purpose and Scope

This document describes the automated build and test workflow that runs on GitHub Actions for every push and pull request to the Vendure repository. This workflow validates code changes across multiple Node.js versions, operating systems, and database systems to ensure compatibility and correctness.

For information about the publish and installation testing workflow, see [Publish and Install Workflow](#7.6.2). For general development and testing practices, see [Testing](#7.4).

---

## Workflow Overview

The Build and Test workflow is defined in [.github/workflows/build_and_test.yml:1-22]() and executes automatically on:

- Pushes to `master`, `minor`, or `major` branches [.github/workflows/build_and_test.yml:4-8]()
- Pull requests targeting `master`, `minor`, or `major` branches [.github/workflows/build_and_test.yml:13-17]()
- Changes affecting `packages/**`, `package.json`, or `package-lock.json` [.github/workflows/build_and_test.yml:9-12,18-21]()

The workflow uses GitHub Actions concurrency control to cancel in-progress runs when new commits are pushed to the same branch [.github/workflows/build_and_test.yml:26-28]().

**Workflow Execution**

```mermaid
graph TB
    Trigger["Trigger Event<br/>(Push or PR)"]
    Codegen["codegen job<br/>(reusable workflow)"]
    Build["build job<br/>(ubuntu-latest)"]
    Unit["unit-tests job<br/>(Node 20, 22, 24)"]
    DashboardI18n["dashboard-i18n job<br/>(Sync Check)"]
    DashboardE2E["dashboard-e2e job<br/>(Playwright Shards)"]
    E2E_SQLJS["e2e-sqljs<br/>(Node 20, 22, 24)"]
    E2E_DB["e2e-mariadb/mysql/postgres<br/>(Node 22)"]
    
    Trigger --> Codegen
    Trigger --> Build
    Trigger --> Unit
    Trigger --> DashboardI18n
    Trigger --> DashboardE2E
    Trigger --> E2E_SQLJS
    Trigger --> E2E_DB
```

Sources: [.github/workflows/build_and_test.yml:1-34]()

---

## Job Structure

### Codegen Job
The `codegen` job ensures all generated TypeScript types from GraphQL schemas are valid. It uses a reusable workflow [.github/workflows/build_and_test.yml:35-36]().

The codegen process executes [package.json:22]():
```bash
tsc -p scripts/codegen/plugins && ts-node scripts/codegen/generate-graphql-types.ts
```
Sources: [.github/workflows/build_and_test.yml:35-36](), [package.json:22]()

### Build Job
The `build` job validates that the entire monorepo compiles on `ubuntu-latest` [.github/workflows/build_and_test.yml:37-46](). It executes `npm run build`, which triggers `lerna run build` to compile all packages in dependency order [package.json:26]().

### Unit Tests Job
The `unit-tests` job runs the suite across Node 20.x, 22.x, and 24.x [.github/workflows/build_and_test.yml:47-64]().
1. **Setup**: Uses the local setup action [.github/workflows/build_and_test.yml:58-60]().
2. **Lerna CI**: Runs `npx lerna run ci` to prepare packages [.github/workflows/build_and_test.yml:61-62]().
3. **Test**: Executes `npm run test`, which runs `lerna run test --stream --no-bail` [package.json:24]().

### Dashboard Jobs
The workflow includes specialized jobs for the React-based dashboard:
- **Change Detection**: Checks if files in `packages/dashboard/` were modified [.github/workflows/build_and_test.yml:65-86]().
- **i18n Sync**: Validates that translation catalogs are synchronized using `check-i18n-sync.sh` [.github/workflows/build_and_test.yml:87-99]().
- **E2E (Playwright)**: Runs Playwright tests sharded across 4 parallel runners [.github/workflows/build_and_test.yml:100-133]().

---

## E2E Tests Job

The E2E tests validate the full framework against multiple database systems.

### Service Containers
The workflow provisions database and infrastructure containers [.github/workflows/build_and_test.yml:148-245]():

| Service | Image | Role |
|---------|-------|------|
| **Redis** | `redis:7.4.1` | Job queue and caching [.github/workflows/build_and_test.yml:154-157]() |
| **MariaDB** | `mariadb:11.5` | Relational DB testing [.github/workflows/build_and_test.yml:183]() |
| **MySQL** | `vendure/mysql-8-native-auth` | Relational DB testing [.github/workflows/build_and_test.yml:211]() |
| **Postgres** | `postgres:16` | Relational DB testing [.github/workflows/build_and_test.yml:234]() |

### Test Matrix
- **e2e-sqljs**: Runs on Node 20, 22, and 24 (on PR, only Node 22) [.github/workflows/build_and_test.yml:160-161]().
- **e2e-database**: Other databases (MariaDB, MySQL, Postgres) run on Node 22 [.github/workflows/build_and_test.yml:196, 221, 244]().

**Database Connection Mapping**

```mermaid
graph LR
    subgraph "CI Environment"
        DB_VAR["process.env.DB"]
        PORT_VAR["process.env.E2E_POSTGRES_PORT"]
    end

    subgraph "e2e-common/test-config.ts"
        GetConfig["getDbConfig()"]
        SqljsInit["SqljsInitializer"]
        PostgresInit["PostgresInitializer"]
    end

    DB_VAR -->|"postgres"| GetConfig
    PORT_VAR --> GetConfig
    GetConfig --> PostgresInit
    DB_VAR -->|"sqljs"| GetConfig
    GetConfig --> SqljsInit
```

Sources: [.github/workflows/build_and_test.yml:148-245](), [e2e-common/test-config.ts:32-35, 105-139]()

---

## Test Configuration

### Port Allocation Logic
To prevent collisions when Lerna runs tests in parallel, Vendure uses a dynamic port allocation strategy in `e2e-common/test-config.ts`.

1. **Base Port**: Packages are assigned a base offset (Core: 3010, Plugins: 3220+) [e2e-common/test-config.ts:55-64]().
2. **File Index**: The system inspects the file system to find the index of the current test file within its directory [e2e-common/test-config.ts:71-77]().
3. **Final Port**: `BasePort + FileIndex` [e2e-common/test-config.ts:41]().

### Timeout Settings
E2E tests use a significantly higher timeout (`120s`) compared to standard unit tests because the first run involves database generation and data population [e2e-common/test-config.ts:28]().

Sources: [e2e-common/test-config.ts:28, 37-77]()

---

## Publish and Install Validation

Beyond standard builds, Vendure validates the installation process using a local **Verdaccio** registry.

**Installation Smoke Test Flow**

```mermaid
sequenceDiagram
    participant CI as GH Actions
    participant Verdaccio as Local Registry
    participant Create as @vendure/create
    participant App as Test App

    CI->>Verdaccio: Start & Publish all packages
    CI->>Create: npx @vendure/create@ci test-app
    Create->>Verdaccio: Fetch packages
    CI->>App: npm run dev
    CI->>App: Run smoke-tests.js
    App-->>CI: Success/Failure
```

1. **build_and_publish**: Compiles all packages and publishes them to a local Verdaccio instance at `http://localhost:4873` [.github/workflows/publish_and_install.yml:33-66]().
2. **test**: Executes a matrix of OS (Ubuntu, Windows, macOS) and Node versions [.github/workflows/publish_and_install.yml:85-88]().
3. **@vendure/create**: Uses the newly published packages to scaffold a real application [.github/workflows/publish_and_install.yml:131]().
4. **Smoke Tests**: Runs `node .github/workflows/scripts/smoke-tests` against the running dev server [.github/workflows/publish_and_install.yml:136]().

Sources: [.github/workflows/publish_and_install.yml:33-136](), [scripts/publish-to-verdaccio.sh:17-32]()

---

