<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Unit Testing · fetched 2026-11-17 -->

# Unit Testing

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
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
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



## Purpose and Scope

This document explains how to write and run unit tests in the Vendure codebase using Vitest. Unit tests focus on testing individual functions, classes, and modules in isolation, typically without requiring database connections or external services.

Unit tests in Vendure verify:
- Business logic in services and utilities
- Data transformations and calculations
- Validation logic
- Pure functions and helpers
- Class method behavior in isolation

For information about end-to-end testing that validates full application workflows across multiple databases, see [7.4.2 E2E Testing]().

**Sources:** [CONTRIBUTING.md:17-20](), [package.json:24]()

---

## Test Framework Architecture

Vendure uses **Vitest** as its unit testing framework. Vitest provides native TypeScript support and compatibility with Jest's API, integrated into the monorepo structure managed by Lerna.

### Testing Infrastructure

The following diagram bridges the high-level testing concepts to the specific code entities and tools used in the Vendure repository.

**Diagram: Unit Testing Infrastructure**

```mermaid
graph TB
    subgraph "Monorepo Orchestration"
        RootPkg["package.json (root)"]
        Lerna["Lerna Exec"]
    end
    
    subgraph "Package Layer"
        CorePkg["packages/core"]
        CommonPkg["packages/common"]
        TestingPkg["packages/testing"]
    end
    
    subgraph "Test Execution (Code Space)"
        Vitest["Vitest Runner"]
        SWC["@swc/core (Transpiler)"]
        UnpluginSWC["unplugin-swc"]
    end
    
    subgraph "CI Pipeline (GitHub Actions)"
        Workflow["build_and_test.yml"]
        Job["unit-tests job"]
    end
    
    RootPkg -- "scripts.test" --> Lerna
    Lerna -- "run test" --> CorePkg
    Lerna -- "run test" --> CommonPkg
    
    CorePkg -- "npm run test" --> Vitest
    CommonPkg -- "npm run test" --> Vitest
    
    Vitest -- "uses" --> UnpluginSWC
    UnpluginSWC -- "calls" --> SWC
    
    Workflow -- "defines" --> Job
    Job -- "executes" --> RootPkg
```

**Sources:** [package.json:24](), [.github/workflows/build_and_test.yml:47-64](), [CONTRIBUTING.md:106-113]()

---

## Test File Organization

Unit tests in Vendure follow a co-location pattern where test files are placed alongside the source files they test.

### File Naming Convention

| File Type | Naming Pattern | Example |
|-----------|---------------|---------|
| Source File | `*.ts` | `product.service.ts` |
| Unit Test | `*.spec.ts` | `product.service.spec.ts` |
| E2E Test | `*.e2e-spec.ts` | `product.e2e-spec.ts` |

The `.spec.ts` suffix distinguishes unit tests from production source files and `.e2e-spec.ts` files, which are typically located in separate `/e2e/` directories within a package.

**Sources:** [CONTRIBUTING.md:18-20](), [e2e-common/test-config.ts:71-77]()

---

## Running Unit Tests

### Running All Tests

From the repository root, run all unit tests across all packages:

```bash
npm run test
```

This command executes `lerna run test --stream --no-bail`, which streams output from all packages and continues testing even if a specific package fails.

**Sources:** [package.json:24]()

### Running Tests for a Specific Package

Navigate to a specific package directory and run tests locally for faster feedback:

```bash
cd packages/core
npm run test
```

### Running Specific Test Files

Vitest supports filtering tests by file path or pattern. This is often handled by passing arguments through the npm script:

```bash
# Example of running a specific file (depending on local shell)
npm run test -- product.service.spec.ts
```

**Sources:** [CONTRIBUTING.md:213-220]()

---

## Test Compilation and Performance

Vendure uses **SWC (Speedy Web Compiler)** for fast TypeScript-to-JavaScript transpilation during testing.

### Compilation Stack

The following diagram illustrates the data flow from TypeScript source to executed JavaScript.

**Diagram: Test Compilation Pipeline**

```mermaid
graph LR
    TS["TypeScript Source<br/>(*.spec.ts)"]
    Vite["Vitest / Vite"]
    USWC["unplugin-swc"]
    SWCCore["@swc/core<br/>(Rust Transpiler)"]
    JS["JavaScript Output"]
    
    TS --> Vite
    Vite --> USWC
    USWC --> SWCCore
    SWCCore --> JS
    JS --> Vite
```

Key compilation dependencies include `@swc/core` and `unplugin-swc`. If developers encounter binary compatibility issues (e.g., "Bindings not found"), they should rebuild the native modules.

**Sources:** [package.json:45-74](), [CONTRIBUTING.md:96-105]()

---

## CI Integration

Unit tests run automatically in the GitHub Actions CI pipeline on every pull request and push to major branches.

### CI Job Configuration

The `unit-tests` job in `.github/workflows/build_and_test.yml` performs the following steps:

1.  **Matrix Strategy**: Tests are run across Node versions `20.x`, `22.x`, and `24.x`.
2.  **Setup**: Uses a shared action `.github/actions/setup` to prepare the environment.
3.  **Build**: Executes `npx lerna run ci` to prepare all packages.
4.  **Test**: Executes `npm run test` at the root.

**Sources:** [.github/workflows/build_and_test.yml:47-64]()

---

## Mocking and Testing Utilities

The `@vendure/testing` package provides utilities to assist in testing, though many are geared towards E2E tests. For unit tests, standard Vitest mocking is preferred.

### SimpleGraphQLClient

While primarily used in E2E contexts, the `SimpleGraphQLClient` in `packages/testing/src/simple-graphql-client.ts` can be used to query a running test server if a unit test requires integration-like behavior.

**Key Methods:**
- `query()`: Performs GQL queries/mutations [[packages/testing/src/simple-graphql-client.ts:84-101]()]
- `asSuperAdmin()`: Authenticates as the default superadmin [[packages/testing/src/simple-graphql-client.ts:161-167]()]
- `setAuthToken()`: Manually sets the bearer token [[packages/testing/src/simple-graphql-client.ts:56-59]()]

### Test Configuration

The `testConfig` utility in `e2e-common/test-config.ts` provides a standardized `VendureConfig` for testing environments, ensuring unique ports and database settings to prevent collisions during parallel execution.

**Sources:** [e2e-common/test-config.ts:37-48](), [packages/testing/src/simple-graphql-client.ts:40-50]()

---

## Development Workflow Summary

| Task | Command |
| :--- | :--- |
| **Run all unit tests** | `npm run test` (root) |
| **Run package tests** | `npm run test` (package dir) |
| **Watch mode** | `npx vitest` (package dir) |
| **Rebuild SWC** | `npm rebuild @swc/core` |

**Sources:** [package.json:24](), [CONTRIBUTING.md:213-220]()

---

