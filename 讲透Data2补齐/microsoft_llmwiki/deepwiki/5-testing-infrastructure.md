<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/llmwiki · page 5 Testing Infrastructure · fetched 2026-11-22 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/shared/index.test.ts](tests/shared/index.test.ts)
- [tests/shared/log.test.ts](tests/shared/log.test.ts)
- [tests/shared/wiki.test.ts](tests/shared/wiki.test.ts)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



The LLM Wiki project utilizes a multi-layered testing strategy to ensure the reliability of both the core library (`@llmwiki/core`) and the VS Code extension (`packages/vscode`). The testing infrastructure relies on **Vitest** for unit and integration execution, **v8** for code coverage analysis, and GitHub Actions for continuous integration.

## Testing Strategy Overview

The codebase separates tests into shared core logic and platform-specific VS Code functionality [package.json:22-25](), [vitest.config.ts:5-6](). 

### Test-to-Entity Mapping

The following diagram bridges high-level verification requirements (Natural Language Space) to specific code functions and test suites (Code Entity Space).

**Diagram: Test-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        R1["Verify Wiki Parsing and Indexing"]
        R2["Ensure Linting and Fix Rules"]
        R3["Validate UI Tree Providers"]
    end

    subgraph "Code Entity Space (@llmwiki/core)"
        E1["readIndex() / writeIndex()"]
        E2["lintWiki() / lintFix()"]
        E3["readPage() / writePage()"]
    end

    subgraph "Code Entity Space (packages/vscode)"
        V1["WikiPagesTreeDataProvider"]
        V2["RawSourcesTreeDataProvider"]
    end

    subgraph "Test Suites"
        T1["tests/shared/index.test.ts"]
        T2["tests/shared/wiki.test.ts"]
        T3["tests/vscode/unit/"]
    end

    R1 --> T1
    T1 --> E1
    T1 --> E3
    R2 --> T2
    T2 --> E2
    R3 --> T3
    T3 --> V1
    T3 --> V2
```

Sources: [tests/shared/index.test.ts:1-8](), [tests/shared/wiki.test.ts:1-2](), [vitest.config.ts:4-6]()

## Unit Testing with Vitest and Coverage

Vitest acts as the primary test runner [package.json:22-25](). The global configuration file `vitest.config.ts` targets all files matching `tests/**/*.test.ts`, explicitly excluding the live VS Code integration tests which require a running editor host [vitest.config.ts:5-6]().

### Coverage Thresholds

Code coverage is evaluated using the `v8` provider [vitest.config.ts:8](). Strict thresholds are enforced to maintain quality across core modules:
*   **Lines**: `60%` [vitest.config.ts:33]()
*   **Functions**: `60%` [vitest.config.ts:34]()
*   **Statements**: `60%` [vitest.config.ts:36]()
*   **Branches**: `50%` [vitest.config.ts:35]()

Re-export barrels, CLI bin entry points, and VS Code extension glue files (`packages/vscode/src/extension.ts`) are excluded from unit coverage calculations because they are validated via integration flows [vitest.config.ts:17-31]().

### Coverage and Execution Mapping

The following diagram links validation objectives to test configuration parameters and execution targets.

**Diagram: Test Execution Pipeline and Code Coverage Scope**
Code Entity Space: `vitest.config.ts`, `packages/core/src/`, `tests/shared/`

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Enforce Core Test Quality"]
        N2["Isolate Integration Suites"]
    end

    subgraph "Code Entity Space"
        C1["vitest.config.ts (thresholds)"]
        C2["tests/shared/*.test.ts"]
        C3["packages/core/src/*.ts"]
    end

    N1 --> C1
    C1 --> C2
    C2 --> C3
```

Sources: [vitest.config.ts:1-40]()

## Continuous Integration (CI) Pipeline

Automated workflows defined in `.github/workflows/ci.yml` execute validation checks on every pull request and push to the main branch [.github/workflows/ci.yml:3-7]().

**Diagram: CI Workflow Execution**
```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant B as Build Job
    participant V as Vitest Unit Suite
    participant C as Coverage Reporter

    GH->>B: npm ci
    B->>B: npm run build --workspace=packages/core
    B->>B: npm run lint
    B->>V: npm run coverage
    V->>C: Generate coverage-summary.json
    C->>GH: Post $GITHUB_STEP_SUMMARY
```

Sources: [.github/workflows/ci.yml:9-58]()

## Sub-Package Testing

The testing suite is separated into shared core unit tests and workspace-specific VS Code integration tests.

### Core Unit Tests

The shared test suite resides under `tests/shared/` and verifies `@llmwiki/core` primitives including page I/O (`tests/shared/wiki.test.ts`), index management (`tests/shared/index.test.ts`), and append-only logging (`tests/shared/log.test.ts`). 

For details, see [Core Unit Tests](#5.1).

### VS Code Extension Tests and Fixtures

The `packages/vscode` package relies on unit tests with mocked hosts as well as an integration test runner (`runTest.ts`) executing inside a real VS Code instance, supported by markdown fixtures under `tests/fixtures/`.

For details, see [VS Code Extension Tests and Fixtures](#5.2).

Sources: [vitest.config.ts:5-6](), [tests/shared/wiki.test.ts:1-15](), [tests/shared/index.test.ts:1-18]()

---

