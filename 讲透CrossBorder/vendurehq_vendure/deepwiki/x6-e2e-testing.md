<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page E2E Testing · fetched 2026-11-17 -->

# E2E Testing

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
- [packages/testing/src/config/test-config.ts](packages/testing/src/config/test-config.ts)
- [packages/testing/src/data-population/mock-data.service.ts](packages/testing/src/data-population/mock-data.service.ts)
- [packages/testing/src/data-population/populate-customers.ts](packages/testing/src/data-population/populate-customers.ts)
- [packages/testing/src/data-population/populate-for-testing.ts](packages/testing/src/data-population/populate-for-testing.ts)
- [packages/testing/src/error-result-guard.ts](packages/testing/src/error-result-guard.ts)
- [packages/testing/src/index.ts](packages/testing/src/index.ts)
- [packages/testing/src/initializers/sqljs-initializer.ts](packages/testing/src/initializers/sqljs-initializer.ts)
- [packages/testing/src/simple-graphql-client.ts](packages/testing/src/simple-graphql-client.ts)
- [packages/testing/src/testing-logger.ts](packages/testing/src/testing-logger.ts)
- [packages/testing/src/types.ts](packages/testing/src/types.ts)
- [packages/testing/src/utils/get-superadmin-context.ts](packages/testing/src/utils/get-superadmin-context.ts)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This document describes the end-to-end (E2E) testing infrastructure in Vendure. E2E tests validate the complete system by running actual server instances with real database connections, simulating production scenarios across multiple database types.

For information about unit testing, see [Unit Testing](#7.4.1). For details on the CI/CD pipeline that executes these tests, see [Build and Test Workflow](#7.6.1).

## Overview

Vendure's E2E testing system provides a comprehensive framework for testing the entire application stack. Tests run against four database types (SQLite, PostgreSQL, MySQL, MariaDB) to ensure cross-database compatibility. The system uses the `@vendure/testing` package which provides utilities for bootstrapping test servers, managing test data, and coordinating parallel test execution.

E2E tests are located in `packages/<package-name>/e2e/` directories throughout the monorepo [CLAUDE.md:19](). Each test file receives a unique port allocation to enable parallel execution without conflicts [e2e-common/test-config.ts:38-41]().

## Test Configuration System

### Configuration Architecture

The E2E test configuration system is built on several key components defined in `e2e-common/test-config.ts`:

Title: E2E Configuration Data Flow
```mermaid
graph TB
    TestFile["Test File<br/>*.e2e-spec.ts"]
    testConfig["testConfig()<br/>e2e-common/test-config.ts"]
    defaultTestConfig["defaultTestConfig<br/>@vendure/testing"]
    mergeConfig["mergeConfig()"]
    
    DBEnv["DB Environment Variable<br/>sqljs|postgres|mysql|mariadb"]
    getDbConfig["getDbConfig()"]
    DbOptions["DataSourceOptions"]
    
    PortCalc["getIndexOfTestFileInParentDir()"]
    PortAssign["Port: getBasePort() + index"]
    
    Initializers["Database Initializers"]
    SqljsInit["SqljsInitializer"]
    PostgresInit["PostgresInitializer"]
    MysqlInit["MysqlInitializer"]
    
    TestFile --> testConfig
    testConfig --> defaultTestConfig
    testConfig --> mergeConfig
    testConfig --> getDbConfig
    testConfig --> PortCalc
    
    DBEnv --> getDbConfig
    getDbConfig --> DbOptions
    
    PortCalc --> PortAssign
    
    Initializers --> SqljsInit
    Initializers --> PostgresInit
    Initializers --> MysqlInit
    
    SqljsInit --> DbOptions
    PostgresInit --> DbOptions
    MysqlInit --> DbOptions
```

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `testConfig()` | Provides base configuration for all E2E tests | Merges `defaultTestConfig` with test-specific settings [e2e-common/test-config.ts:37-48]() |
| `getDbConfig()` | Returns database configuration based on `DB` environment variable | Supports sqljs, postgres, mysql, mariadb [e2e-common/test-config.ts:105-139]() |
| `getIndexOfTestFileInParentDir()` | Calculates unique port for each test file | Enables parallel test execution [e2e-common/test-config.ts:71-77]() |
| `registerInitializer()` | Registers database-specific initialization logic | Handles schema creation and data seeding [e2e-common/test-config.ts:32-35]() |

Sources: [e2e-common/test-config.ts:1-140]()

### Dynamic Port Allocation

Title: Port Allocation Strategy
```mermaid
graph LR
    ParentDir["Parent Directory<br/>packages/core/e2e/"]
    TestFiles["Test Files<br/>file1.e2e-spec.ts<br/>file2.e2e-spec.ts<br/>file3.e2e-spec.ts"]
    
    ReadDir["fs.readdirSync()"]
    IndexCalc["Index Calculation<br/>files.indexOf()"]
    
    BasePort["getBasePort()"]
    Port1["Port: Base + 0"]
    Port2["Port: Base + 1"]
    Port3["Port: Base + 2"]
    
    ParentDir --> TestFiles
    TestFiles --> ReadDir
    ReadDir --> IndexCalc
    
    BasePort --> Port1
    BasePort --> Port2
    BasePort --> Port3
```

Each test file receives a unique port number calculated from its alphabetical position in its parent directory [e2e-common/test-config.ts:71-77](). The base port varies by package to prevent collisions between parallel Lerna runs:
- **Core**: 3010
- **Asset Server Plugin**: 3220
- **GraphiQL Plugin**: 3230
- **CLI**: 3240
- **Others**: 3250

Sources: [e2e-common/test-config.ts:55-64](), [e2e-common/test-config.ts:71-77]()

## Multi-Database Support

### Database Initializer System

Title: Database Initialization Mapping
```mermaid
graph TB
    registerInitializer["registerInitializer()<br/>@vendure/testing"]
    
    subgraph Initializers["Database Initializers"]
        SqljsInitializer["SqljsInitializer<br/>In-memory SQLite"]
        PostgresInitializer["PostgresInitializer<br/>PostgreSQL"]
        MysqlInitializer["MysqlInitializer<br/>MySQL / MariaDB"]
    end
    
    DBEnv["DB Environment Variable"]
    getDbConfig["getDbConfig()"]
    
    subgraph Configurations["DataSourceOptions"]
        SqljsConfig["type: 'sqljs'<br/>File-based cache"]
        PostgresConfig["type: 'postgres'<br/>127.0.0.1:5432"]
        MysqlConfig["type: 'mysql'<br/>127.0.0.1:3306"]
        MariadbConfig["type: 'mariadb'<br/>127.0.0.1:3306"]
    end
    
    registerInitializer --> SqljsInitializer
    registerInitializer --> PostgresInitializer
    registerInitializer --> MysqlInitializer
    
    DBEnv -->|sqljs| SqljsConfig
    DBEnv -->|postgres| PostgresConfig
    DBEnv -->|mysql| MysqlConfig
    DBEnv -->|mariadb| MariadbConfig
```

The database initializer system is registered in `e2e-common/test-config.ts`:
```typescript
registerInitializer('sqljs', new SqljsInitializer(path.join(packageDir, '__data__')));
registerInitializer('postgres', new PostgresInitializer());
registerInitializer('mysql', new MysqlInitializer());
registerInitializer('mariadb', new MysqlInitializer());
```
[e2e-common/test-config.ts:32-35]()

### Database Configuration Selection

The `getDbConfig()` function determines the connection settings based on the `DB` environment variable [e2e-common/test-config.ts:105-139]():

| Database Type | Environment Value | Default Port | CI Port Variable |
|--------------|-------------------|--------------|------------------|
| SQLite (default) | `sqljs` | N/A | N/A |
| PostgreSQL | `postgres` | 5432 | `E2E_POSTGRES_PORT` |
| MySQL | `mysql` | 3306 | `E2E_MYSQL_PORT` |
| MariaDB | `mariadb` | 3306 | `E2E_MARIADB_PORT` |

In CI environments, the port is dynamically assigned via environment variables (e.g., `process.env.E2E_POSTGRES_PORT`) [e2e-common/test-config.ts:113]().

Sources: [e2e-common/test-config.ts:105-139](), [.github/workflows/build_and_test.yml:171-172]()

## Writing E2E Tests

### Test Environment Setup

Title: Test Lifecycle and Utilities
```mermaid
graph TB
    TestFile["Test File<br/>*.e2e-spec.ts"]
    
    createTestEnvironment["createTestEnvironment()<br/>@vendure/testing"]
    mergeConfig["mergeConfig()"]
    testConfig["testConfig()"]
    
    ServerInit["server.init()"]
    SimpleGraphQLClient["SimpleGraphQLClient<br/>adminClient / shopClient"]
    
    AdminAuth["adminClient.asSuperAdmin()"]
    Populate["populateForTesting()"]
    
    TestExecution["Test Execution<br/>it() blocks"]
    
    Cleanup["afterAll()<br/>server.destroy()"]
    
    TestFile --> createTestEnvironment
    createTestEnvironment --> mergeConfig
    mergeConfig --> testConfig
    
    TestFile --> ServerInit
    ServerInit --> Populate
    Populate --> AdminAuth
    
    AdminAuth --> TestExecution
    TestExecution --> Cleanup
```

### Basic Test Structure

A typical E2E test uses `createTestEnvironment` and initializes the server with fixtures:

```typescript
const { server, adminClient, shopClient } = createTestEnvironment(testConfig());

beforeAll(async () => {
    await server.init({
        initialData,
        productsCsvPath: path.join(__dirname, 'fixtures/products.csv'),
        customerCount: 2,
    });
    await adminClient.asSuperAdmin();
}, TEST_SETUP_TIMEOUT_MS);

afterAll(async () => {
    await server.destroy();
});
```

### Key Testing Utilities

| Utility | Purpose | Usage |
|---------|---------|-------|
| `SimpleGraphQLClient` | Minimalistic client for GQL queries/mutations | `adminClient.query(GQL_DOC)` [packages/testing/src/simple-graphql-client.ts:40]() |
| `populateForTesting` | Clears tables and seeds deterministic data | Called internally by `server.init()` [packages/testing/src/data-population/populate-for-testing.ts:15]() |
| `asSuperAdmin()` | Authenticates client as the SuperAdmin user | `await adminClient.asSuperAdmin()` [packages/testing/src/simple-graphql-client.ts:161]() |
| `TEST_SETUP_TIMEOUT_MS` | Long timeout for DB generation and seeding | 120s default, 1800s in debug [e2e-common/test-config.ts:28]() |

Sources: [packages/testing/src/simple-graphql-client.ts:40-167](), [packages/testing/src/data-population/populate-for-testing.ts:15-37](), [e2e-common/test-config.ts:28]()

## Dashboard E2E Testing

Vendure includes specialized E2E tests for the React-based Dashboard using **Playwright** [.github/workflows/build_and_test.yml:132]().

### Dashboard Test Execution
Dashboard tests are sharded across multiple CI runners and run against a live dev server [.github/workflows/build_and_test.yml:110-132]().
- **Config**: `packages/dashboard/e2e/playwright.config.ts`
- **Execution Command**: `npm run e2e:pw` [CLAUDE.md:39]()
- **Smoke Tests**: A separate script `smoke-tests.js` verifies the dashboard loads and login works in CI environments [.github/workflows/scripts/dashboard-tests.js:7-171]().

### Best Practices for Dashboard Tests
- **Check existing suites**: Before adding new files, check `catalog/products.spec.ts` or `sales/orders.spec.ts` [CLAUDE.md:23-30]().
- **Reference Issues**: Add comments with issue numbers (e.g., `// #4393`) [CLAUDE.md:31-33]().
- **Reset Cache**: Seed data is cached in `e2e/__data__/`. Delete this directory to reset after schema changes [CLAUDE.md:19]().

Sources: [CLAUDE.md:19-41](), [.github/workflows/scripts/dashboard-tests.js:7-171](), [.github/workflows/build_and_test.yml:100-133]()

## CI/CD Integration

### Matrix Testing
The GitHub Actions workflow `build_and_test.yml` runs E2E tests across a matrix of Node versions (20.x, 22.x, 24.x) and databases [.github/workflows/build_and_test.yml:160-220]().

### Infrastructure Services
CI environments utilize Docker services for databases and support systems:
- **Redis**: Used for job queue testing [6379] [.github/workflows/build_and_test.yml:154-157]()
- **MariaDB**: Version 11.5 [.github/workflows/build_and_test.yml:183]()
- **PostgreSQL**: Version 16 [.github/workflows/build_and_test.yml:211]()

### Verdaccio Integration
For full installation testing, Vendure uses **Verdaccio** as a local npm registry [.github/workflows/publish_and_install.yml:44-51](). This allows testing the `@vendure/create` installation process and "smoke testing" the resulting application [.github/workflows/publish_and_install.yml:132-136]().

Sources: [.github/workflows/build_and_test.yml:148-220](), [.github/workflows/publish_and_install.yml:44-136](), [scripts/publish-to-verdaccio.sh:7-32]()

---

