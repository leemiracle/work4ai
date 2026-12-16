<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · page 7 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/publish_and_install.yml](.github/workflows/publish_and_install.yml)
- [.github/workflows/scripts/dashboard-tests.js](.github/workflows/scripts/dashboard-tests.js)
- [.github/workflows/scripts/setup-test-plugin.js](.github/workflows/scripts/setup-test-plugin.js)
- [.github/workflows/scripts/smoke-tests.js](.github/workflows/scripts/smoke-tests.js)
- [.github/workflows/scripts/test-plugin/dashboard/index.tsx](.github/workflows/scripts/test-plugin/dashboard/index.tsx)
- [.github/workflows/scripts/test-plugin/test.plugin.ts](.github/workflows/scripts/test-plugin/test.plugin.ts)
- [.github/workflows/verdaccio/config.yaml](.github/workflows/verdaccio/config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/docs/reference/dashboard/components/facet-value-faceted-filter.mdx](docs/docs/reference/dashboard/components/facet-value-faceted-filter.mdx)
- [docs/docs/reference/dashboard/components/facet-value-selector.mdx](docs/docs/reference/dashboard/components/facet-value-selector.mdx)
- [docs/docs/reference/dashboard/hooks/use-facet-value-browser.mdx](docs/docs/reference/dashboard/hooks/use-facet-value-browser.mdx)
- [docs/docs/reference/dashboard/list-views/data-table.mdx](docs/docs/reference/dashboard/list-views/data-table.mdx)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/.gitignore](packages/dashboard/.gitignore)
- [packages/dashboard/e2e/fixtures/custom-history-entry-plugin.ts](packages/dashboard/e2e/fixtures/custom-history-entry-plugin.ts)
- [packages/dashboard/e2e/global-setup.ts](packages/dashboard/e2e/global-setup.ts)
- [packages/dashboard/e2e/playwright.config.ts](packages/dashboard/e2e/playwright.config.ts)
- [packages/dashboard/e2e/tests/catalog/custom-fields.spec.ts](packages/dashboard/e2e/tests/catalog/custom-fields.spec.ts)
- [packages/dashboard/e2e/tests/catalog/product-list.spec.ts](packages/dashboard/e2e/tests/catalog/product-list.spec.ts)
- [packages/dashboard/e2e/tests/sales/orders.spec.ts](packages/dashboard/e2e/tests/sales/orders.spec.ts)
- [packages/dashboard/e2e/utils/vendure-admin-client.ts](packages/dashboard/e2e/utils/vendure-admin-client.ts)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dashboard/src/app/routes/_authenticated/_product-variants/product-variants.tsx](packages/dashboard/src/app/routes/_authenticated/_product-variants/product-variants.tsx)
- [packages/dashboard/src/app/routes/_authenticated/_products/products.tsx](packages/dashboard/src/app/routes/_authenticated/_products/products.tsx)
- [packages/dashboard/src/lib/components/data-table/data-table-facet-value-faceted-filter.tsx](packages/dashboard/src/lib/components/data-table/data-table-facet-value-faceted-filter.tsx)
- [packages/dashboard/src/lib/components/shared/facet-value-selector.tsx](packages/dashboard/src/lib/components/shared/facet-value-selector.tsx)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This guide provides comprehensive instructions for developers who want to contribute to the Vendure core framework and its official plugins. It covers the complete development workflow from initial setup through testing, building, and contributing changes back to the project.

For instructions on building a project *using* Vendure (rather than developing Vendure itself), see the Getting Started documentation at https://docs.vendure.io. For specific development tasks like setting up your environment or running tests, see the child sections: [Getting Started](#7.1), [Project Structure](#7.2), [Building and Compilation](#7.3), [Testing](#7.4), [Code Generation](#7.5), [CI/CD Pipeline](#7.6), [Contributing](#7.7), and [Vendure CLI](#7.8).

## Development Environment Overview

Vendure is organized as a Lerna-managed monorepo containing multiple packages that must be built and tested together. The development workflow involves working across these packages simultaneously using workspace-aware tooling.

### Monorepo Architecture

```mermaid
graph TB
    subgraph "Root Workspace"
        Root["package.json<br/>version: 0.0.0<br/>private: true"]
        Lerna["lerna.json<br/>version: 3.5.2<br/>npmClient: npm"]
    end
    
    subgraph "Core Packages"
        Common["@vendure/common<br/>packages/common"]
        Core["@vendure/core<br/>packages/core"]
    end
    
    subgraph "UI Packages"
        AdminUI["@vendure/admin-ui<br/>packages/admin-ui"]
        Dashboard["@vendure/dashboard<br/>packages/dashboard"]
        UIDevkit["@vendure/ui-devkit<br/>packages/ui-devkit"]
    end
    
    subgraph "Plugin Packages"
        AdminUIPlugin["@vendure/admin-ui-plugin<br/>packages/admin-ui-plugin"]
        AssetServer["@vendure/asset-server-plugin<br/>packages/asset-server-plugin"]
        Email["@vendure/email-plugin<br/>packages/email-plugin"]
        Elasticsearch["@vendure/elasticsearch-plugin<br/>packages/elasticsearch-plugin"]
    end
    
    subgraph "Development Tools"
        DevServer["dev-server<br/>packages/dev-server<br/>private: true"]
        Create["@vendure/create<br/>packages/create"]
        Testing["@vendure/testing<br/>packages/testing"]
    end
    
    Root -->|manages| Lerna
    Lerna -->|version sync| Common
    Lerna -->|version sync| Core
    Lerna -->|version sync| AdminUI
    Lerna -->|version sync| Dashboard
    
    Core -.depends on.-> Common
    AdminUI -.depends on.-> Core
    AdminUI -.depends on.-> Common
    AdminUIPlugin -.depends on.-> AdminUI
    AssetServer -.depends on.-> Core
    DevServer -.depends on.-> Core
    DevServer -.depends on.-> AdminUIPlugin
```

**Sources:** [package.json:1-118](), [README.md:33-43](), [CLAUDE.md:1-4]()

The root `package.json` defines a workspace with `"private": true` and contains development dependencies for the entire monorepo. Individual packages have their own `package.json` files defining build scripts, dependencies, and publish configurations.

## Development Workflow

### Watch Mode Development

```mermaid
graph LR
    subgraph "Developer Actions"
        Edit["Edit Source Files<br/>*.ts, *.graphql"]
    end
    
    subgraph "Compilation Layer"
        TSC["tsc --watch<br/>TypeScript Compiler"]
        CopyStatic["copy-static.ts<br/>Asset Copying"]
    end
    
    subgraph "Development Server"
        DevServerMain["dev-server/index.ts<br/>Main Server Process"]
        DevServerWorker["dev-server/index-worker.ts<br/>Worker Process"]
    end
    
    subgraph "Runtime"
        API["GraphQL API<br/>localhost:3000"]
        AdminUI["Admin UI<br/>localhost:3000/admin"]
    end
    
    Edit -->|triggers| TSC
    Edit -->|triggers| CopyStatic
    TSC -->|dist/ output| DevServerMain
    TSC -->|dist/ output| DevServerWorker
    CopyStatic -->|assets| DevServerMain
    DevServerMain --> API
    DevServerMain --> AdminUI
```

**Sources:** [CLAUDE.md:5-16](), [CONTRIBUTING.md:184-248]()

For active development, the typical workflow uses two terminal windows:

**Terminal 1** - Watch the package being modified:
```bash
cd packages/<package-name>
npm run watch
```

The `watch` script in most packages runs `tsc --watch`, which continuously compiles TypeScript as you make changes. When editing `@vendure/core`, it is often necessary to watch `@vendure/common` simultaneously using `npm run watch:core-common`.

**Terminal 2** - Run the development server:
```bash
cd packages/dev-server
npm run dev
```

The dev-server imports packages via TypeScript paths, meaning rebuilds are picked up upon restarting the server process.

**Sources:** [CLAUDE.md:5-16](), [CONTRIBUTING.md:209-248]()

### Build Process

Building all packages from the root:
```bash
npm run build
```

This executes `lerna run build` which runs the `build` script in each package's `package.json`. Most packages follow a pattern of cleaning the `dist` or `lib` directory, compiling TypeScript via `tsconfig.build.json`, and copying static assets like GraphQL schemas or i18n files.

**Sources:** [CONTRIBUTING.md:106-113](), [CLAUDE.md:7-8]()

## Testing Infrastructure

### Testing Strategy Overview

| Test Type | Tool | Scope | Location | Execution |
|-----------|------|-------|----------|-----------|
| Unit Tests | Vitest | Individual functions/classes | `**/*.spec.ts` | `npm run test` |
| E2E Tests | Vitest + @vendure/testing | Full API integration | `packages/*/e2e/*.e2e-spec.ts` | `npm run e2e` |
| Dashboard E2E | Playwright | UI interaction tests | `packages/dashboard/e2e/` | `npm run e2e:pw` |
| Smoke Tests | Custom Node Script | Post-install validation | `.github/workflows/scripts/smoke-tests.js` | CI workflow |

**Sources:** [CONTRIBUTING.md:19-20](), [CLAUDE.md:17-41](), [.github/workflows/build_and_test.yml:47-64](), [.github/workflows/scripts/smoke-tests.js:1-10]()

### E2E Test Configuration

```mermaid
graph TB
    subgraph "Test Configuration"
        EnvVar["Environment Variable<br/>DB=sqljs|postgres|mysql|mariadb"]
        TestConfig["e2e-common/test-config.ts<br/>testConfig function"]
        Initializers["Database Initializers<br/>SqljsInitializer<br/>PostgresInitializer<br/>MysqlInitializer"]
    end
    
    subgraph "Test Databases"
        SQLite["SQLite in-memory<br/>sql.js"]
        Postgres["PostgreSQL<br/>localhost:5432"]
        MySQL["MySQL<br/>localhost:3306"]
        MariaDB["MariaDB<br/>localhost:3306"]
    end
    
    subgraph "Test Execution"
        VitestConfig["vitest.config.mts<br/>Test Runner Config"]
        CreateEnv["createTestEnvironment<br/>@vendure/testing"]
        TestSpec["*.e2e-spec.ts<br/>Test Files"]
    end
    
    EnvVar --> TestConfig
    TestConfig --> Initializers
    Initializers --> SQLite
    Initializers --> Postgres
    Initializers --> MySQL
    Initializers --> MariaDB
    
    TestConfig --> CreateEnv
    VitestConfig --> CreateEnv
    CreateEnv --> TestSpec
```

**Sources:** [e2e-common/test-config.ts:1-139](), [.github/workflows/build_and_test.yml:148-230]()

The E2E testing infrastructure is configured in `e2e-common/test-config.ts` which merges `defaultTestConfig` from `@vendure/testing` with database-specific connection options. The database type is controlled by the `DB` environment variable. Port allocation for parallel test execution is handled by `getBasePort()` and `getIndexOfTestFileInParentDir()` to ensure unique ports for concurrent package tests.

**Sources:** [e2e-common/test-config.ts:37-64](), [e2e-common/test-config.ts:105-139]()

## CI/CD Pipeline Architecture

### GitHub Actions Workflow Overview

The Vendure CI/CD pipeline consists of several key workflows that ensure code quality and installation reliability.

**1. Build & Test Workflow** ([.github/workflows/build_and_test.yml:1-34]()):
- **Codegen**: Runs GraphQL type generation.
- **Unit Tests**: Executes the unit test suite across Node 20.x, 22.x, and 24.x.
- **E2E Tests**: Matrix testing across multiple databases (SQLjs, MariaDB, MySQL, Postgres) and Node versions.
- **Dashboard E2E**: Sharded Playwright tests for the React-based dashboard.

**2. Publish & Install Workflow** ([.github/workflows/publish_and_install.yml:1-33]()):
- **Build & Publish**: Builds all packages and publishes them to a local **Verdaccio** registry.
- **Test Installation**: Validates `@vendure/create` by installing the published packages into a fresh app and running smoke tests.
- **Dashboard Smoke Test**: Uses Playwright to verify the dashboard loads and login works in the newly installed application.

**Sources:** [.github/workflows/build_and_test.yml:34-174](), [.github/workflows/publish_and_install.yml:31-137](), [.github/workflows/scripts/dashboard-tests.js:7-171]()

## Development Tools and Scripts

### Local Publishing with Verdaccio

For testing the complete installation process locally without publishing to npm, Vendure uses Verdaccio:

```bash
# In one terminal
npx verdaccio --config .github/workflows/verdaccio/config.yaml

# In another terminal
./scripts/publish-to-verdaccio.sh
```

The `publish-to-verdaccio.sh` script iterates through all core packages and publishes them to the local registry at `http://localhost:4873/`.

**Sources:** [scripts/publish-to-verdaccio.sh:1-33](), [.github/workflows/verdaccio/config.yaml:1-78]()

### AI-Assisted Development

Vendure includes a `CLAUDE.md` file that provides rules and context for AI assistants like Claude. It covers development workflows, testing patterns (specifically for the Dashboard), and common "gotchas" like stale Vite builds.

**Sources:** [CLAUDE.md:1-53]()

## Contribution Workflow

### Branch Strategy

- `master`: Bug fixes (default PR target).
- `minor`: New features.
- `major`: Breaking changes.

**Sources:** [CLAUDE.md:42-48](), [CONTRIBUTING.md:313-322]()

### Pull Request Process

1. **Fork and Clone**: Create a fork and clone it locally.
2. **Setup**: Run `npm install` and `npm run build`.
3. **Infrastructure**: Start required services via `docker-compose up -d`.
4. **Populate**: Run `npm run populate` in `packages/dev-server`.
5. **Develop**: Make changes and verify with tests.
6. **Submit**: Ensure commit messages follow the conventional format and link to relevant issues.

**Sources:** [CONTRIBUTING.md:29-173](), [README.md:56-62]()

---

