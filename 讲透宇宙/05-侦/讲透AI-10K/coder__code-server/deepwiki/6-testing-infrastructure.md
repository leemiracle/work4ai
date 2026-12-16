<!-- source: DeepWiki mcp.deepwiki.com · repo coder/code-server · page 6 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/dev/postinstall.sh](ci/dev/postinstall.sh)
- [ci/dev/test-e2e.sh](ci/dev/test-e2e.sh)
- [ci/dev/test-integration.sh](ci/dev/test-integration.sh)
- [ci/dev/test-unit.sh](ci/dev/test-unit.sh)
- [test/e2e/baseFixture.ts](test/e2e/baseFixture.ts)
- [test/e2e/codeServer.test.ts](test/e2e/codeServer.test.ts)
- [test/e2e/models/CodeServer.ts](test/e2e/models/CodeServer.ts)
- [test/e2e/terminal.test.ts](test/e2e/terminal.test.ts)
- [test/package-lock.json](test/package-lock.json)
- [test/package.json](test/package.json)
- [test/playwright.config.ts](test/playwright.config.ts)
- [test/utils/constants.ts](test/utils/constants.ts)

</details>



This document covers the comprehensive testing infrastructure for code-server, including unit tests, integration tests, end-to-end tests, and security testing. The testing system ensures code quality, validates functionality across different scenarios, and provides automated validation in the CI/CD pipeline.

For information about the CI/CD pipeline orchestration, see [Build Pipeline Overview](#4.1). For security-specific testing procedures, see [Security Testing](#6.3).

## Testing Strategy Overview

The code-server testing infrastructure implements a multi-layered testing strategy that validates functionality from individual units to complete user workflows:

```mermaid
graph TB
    subgraph "Test Types"
        A["Unit Tests"] --> B["Jest Framework"]
        C["Integration Tests"] --> D["Standalone Binary Testing"]  
        E["End-to-End Tests"] --> F["Playwright Browser Automation"]
        G["Security Tests"] --> H["Automated Scanning"]
    end
    
    subgraph "Test Infrastructure"
        I["test/package.json"] --> J["Test Dependencies"]
        K["baseFixture.ts"] --> L["Test Setup & Teardown"]
        M["CodeServer Model"] --> N["Test Instance Management"]
        O["CodeServerPage Model"] --> P["Page Object Pattern"]
    end
    
    subgraph "Execution Environment"
        Q["ci/dev/test-unit.sh"] --> R["Jest Test Runner"]
        S["ci/dev/test-e2e.sh"] --> T["Playwright Test Runner"] 
        U["ci/dev/test-integration.sh"] --> V["Binary Validation"]
    end
    
    B --> R
    F --> T
    D --> V
    
    J --> R
    J --> T
    L --> R
    L --> T
    M --> T
    O --> T
```

**Test Framework Architecture**
```mermaid
graph LR
    subgraph "Test Dependencies"
        A["@playwright/test"] --> B["Browser Automation"]
        C["jest"] --> D["Unit Test Runner"]
        E["@jest-mock/express"] --> F["Express Route Mocking"]
        G["@types/jest"] --> H["TypeScript Support"]
        I["ts-jest"] --> J["TypeScript Integration"]
    end
    
    subgraph "Test Models"
        K["CodeServer class"] --> L["Process Management"]
        M["CodeServerPage class"] --> N["Page Interactions"]
    end
    
    subgraph "Test Execution"
        Q["test-unit.sh"] --> R["./test/node_modules/.bin/jest"]
        S["test-e2e.sh"] --> T["./test/node_modules/.bin/playwright"]
        U["test-integration.sh"] --> V["Binary Validation"]
    end
    
    B --> N
    D --> R
    F --> R
    L --> T
    N --> T
```

Sources: [test/package.json:4-20](), [ci/dev/test-unit.sh:1-15](), [ci/dev/test-e2e.sh:1-50](), [test/e2e/models/CodeServer.ts:37-37](), [test/e2e/baseFixture.ts:49-61]()

## Test Framework Configuration

The testing infrastructure uses a dedicated package.json configuration located in the `test/` directory to isolate test dependencies and prevent conflicts with the VS Code submodule, which uses Mocha [test/package.json:3-4]().

| Framework | Purpose | Key Dependencies |
|-----------|---------|------------------|
| Jest | Unit testing | `jest@^27.3.1`, `ts-jest@^27.0.7` |
| Playwright | E2E testing | `@playwright/test@^1.61.0`, `playwright@^1.61.0` |
| JSDOM | DOM simulation | `jsdom@^16.4.0` |

### Playwright Configuration

The Playwright configuration in [test/playwright.config.ts:12-43]() defines browser test execution:

**Test Execution Settings**
| Setting | Value | Purpose |
|---------|-------|---------|
| `testDir` | `path.join(__dirname, "e2e")` | E2E test directory [test/playwright.config.ts:13]() |
| `timeout` | `60000` | 60 second timeout per test [test/playwright.config.ts:14]() |
| `retries` | `process.env.CI ? 2 : 1` | Retry flaky tests in CI [test/playwright.config.ts:15]() |
| `globalSetup` | `require.resolve("./utils/globalE2eSetup.ts")` | E2E initialization [test/playwright.config.ts:18]() |
| `use.headless` | `true` | Run browsers headless [test/playwright.config.ts:22]() |
| `use.video` | `"retain-on-failure"` | Record failed test videos [test/playwright.config.ts:23]() |

**Browser Projects**
Only Chromium is currently enabled for E2E tests [test/playwright.config.ts:28-30](). Firefox is disabled due to context menu bugs in the file tree [test/playwright.config.ts:31-35]().

Sources: [test/package.json:1-28](), [test/playwright.config.ts:1-45]()

## Test Execution Scripts

The testing infrastructure provides shell scripts in `ci/dev/` for different test types:

| Script | Purpose |
|--------|---------|
| `test-unit.sh` | Runs Jest unit tests targeting `./test/unit/.*ts` [ci/dev/test-unit.sh:12]() |
| `test-integration.sh` | Validates the built binary functionality using Jest [ci/dev/test-integration.sh:36]() |
| `test-e2e.sh` | Orchestrates Playwright E2E tests [ci/dev/test-e2e.sh:47]() |

### End-to-End Test Runner (ci/dev/test-e2e.sh)

The E2E runner ensures the environment is prepared before starting Playwright:
1.  Builds the `test-extension` used for validating extension loading [ci/dev/test-e2e.sh:16-19]().
2.  Verifies the presence of `code-server` build artifacts in `out/` [ci/dev/test-e2e.sh:34-38]().
3.  Verifies the VS Code submodule build in `lib/vscode/out/` [ci/dev/test-e2e.sh:40-44]().
4.  Invokes `playwright test` within the `test/` directory [ci/dev/test-e2e.sh:46-47]().

Sources: [ci/dev/test-e2e.sh:1-50](), [ci/dev/test-unit.sh:1-15](), [ci/dev/test-integration.sh:1-39]()

## Test Utilities and Models

The E2E infrastructure relies on abstraction models to manage the `code-server` process and the browser page.

**Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        A["Server Process"]
        B["Browser Page"]
        C["Test Fixture"]
        D["Temporary Workspace"]
    end
    
    subgraph "Code Entities"
        A --> E["CodeServer class"]
        B --> F["CodeServerPage class"]
        C --> G["baseFixture.ts"]
        D --> H["tmpdir()"]
    end
    
    subgraph "Source Files"
        E --> I["test/e2e/models/CodeServer.ts"]
        F --> I
        G --> J["test/e2e/baseFixture.ts"]
        H --> K["test/utils/helpers.ts"]
    end
```

**Key Test Components**
| Component | Purpose |
|-----------|---------|
| `CodeServer` | Spawns and manages the `code-server` child process, extracting the listening address from stdout [test/e2e/models/CodeServer.ts:37-203](). |
| `CodeServerPage` | Provides high-level abstractions for interacting with the VS Code UI (e.g., `focusTerminal`, `openFile`) [test/e2e/baseFixture.ts:51-60](). |
| `describe` | A wrapper for `test.describe` that handles automatic spawning and cleanup of `CodeServer` instances [test/e2e/baseFixture.ts:11-38](). |
| `test.extend` | Extends Playwright's base test with `codeServer` and `codeServerPage` fixtures [test/e2e/baseFixture.ts:49-61](). |

Sources: [test/e2e/models/CodeServer.ts:1-226](), [test/e2e/baseFixture.ts:1-64](), [test/utils/helpers.ts:10-10]()

## Child Pages

For detailed documentation on specific testing domains, see the following pages:

- [Unit and Integration Tests](#6.1) — Details on Jest configuration, coverage requirements, and testing individual Node.js components and built binaries.
- [End-to-End Testing](#6.2) — Deep dive into the Playwright framework, the `CodeServer` process model, and automated browser testing patterns.
- [Security Testing](#6.3) — Documentation on security scanning with CodeQL and Trivy, vulnerability management, and automated SARIF reporting.

---

