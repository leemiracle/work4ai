<!-- source: DeepWiki mcp.deepwiki.com · repo superjack2050/1688-cli · page 6 Testing Infrastructure · fetched 2026-11-17 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/generated/test-index.md](docs/generated/test-index.md)
- [package.json](package.json)

</details>



The `1688-cli` testing infrastructure is designed to ensure the reliability of browser automation, MTOP (Mobile Taobao Open Platform) response parsing, and CLI output consistency. Given the volatile nature of e-commerce web interfaces, the suite combines fast unit tests, fixture-based replay tests for complex parsers, and live diagnostic tests.

The infrastructure is orchestrated primarily through `vitest` [package.json:62-64](), with a strict "agent-verify" pipeline used to gate releases.

### Test Suite Architecture

The test suite is categorized by its interaction with the environment and the browser.

| Test Category | Tooling | Focus |
|---|---|---|
| **Unit Tests** | `Vitest` | Logic, configuration, path resolution, and CLI output formatting. |
| **Fixture/Replay** | `Vitest` + Local JSON/HTML | Validation of MTOP parsers and DOM scrapers using static snapshots. |
| **Live Diagnostics** | `doctor` command | Real-time health checks of the browser environment and network connectivity. |
| **Verification Pipeline** | `pnpm agent-verify` | Integrated check including types, unit tests, and documentation sync. |

### Component Interaction Map

The following diagram illustrates how the testing infrastructure interacts with the various layers of the codebase, from filesystem sandboxing to parser validation.

**Testing Entity Space Map**
```mermaid
graph TD
    subgraph "Testing Infrastructure"
        AVP["agent-verify pipeline"]
        VT["Vitest Runner"]
        FIX["tests/fixtures/"]
    end

    subgraph "Code Entities"
        DOC["doctor-live.test.ts"]
        REP["replay-fixtures.test.ts"]
        OUT["output.test.ts"]
        CAP["search-capture.test.ts"]
    end

    subgraph "System Targets"
        MTOP["MTOP Parsers"]
        DOM["DOM Locators"]
        CLI["CLI Output (emit)"]
        ENV["BB1688_HOME"]
    end

    AVP --> VT
    VT --> DOC
    VT --> REP
    VT --> OUT
    VT --> CAP

    REP --> FIX
    REP --> MTOP
    CAP --> DOM
    OUT --> CLI
    DOC --> ENV
```
Sources: [package.json:70](), [docs/generated/test-index.md:1-36]()

### Core Testing Pillars

#### 1. Unit Test Patterns
Most tests utilize a sandboxed environment by creating a temporary directory for `BB1688_HOME` using `mkdtemp`. This prevents tests from interfering with the user's actual configuration or session data. Key areas covered include:
*   **CLI Output:** Validating that `--json` and `--get` flags produce the expected schema [docs/generated/test-index.md:21]().
*   **State Management:** Testing recovery logic and session persistence [docs/generated/test-index.md:25,33]().
*   **Navigation Guards:** Ensuring the system correctly identifies risk-control or login redirects [docs/generated/test-index.md:19]().

For details, see [Unit Test Patterns](#6.1).

#### 2. Fixture and Replay System
Because live 1688 pages are dynamic and often gated by anti-bot measures, the system relies heavily on a fixture-based approach for parser development. 
*   **MTOP Fixtures:** JSONP responses from 1688's internal APIs (cart, search, order) are stored as fixtures.
*   **Replay Tests:** The `replay-fixtures.test.ts` file feeds these static files into the system's parsers to ensure data extraction remains accurate without requiring a live browser [docs/generated/test-index.md:26]().

For details, see [Fixture and Replay Tests](#6.2).

#### 3. The Agent-Verify Pipeline
The `agent-verify` script is the primary quality gate for the project. It ensures that the CLI remains compatible with AI agent consumers (like Claude Code) by running a comprehensive battery of checks [package.json:70]():
1.  **Typecheck:** `tsc --noEmit` to ensure type safety.
2.  **Unit Tests:** Execution of all non-live tests.
3.  **Docs Check:** Ensures generated documentation (like the Test Index) is up to date.
4.  **Release Check:** Validates versioning and changelog consistency.

**Pipeline Flow**
```mermaid
graph LR
    "pnpm agent-verify" --> "typecheck"
    "typecheck" --> "test:unit"
    "test:unit" --> "docs-check"
    "docs-check" --> "agent-map-check"
    "agent-map-check" --> "release-check"
```
Sources: [package.json:70]()

### Test Index Reference
The project maintains a generated index of all test files and their focus areas in `docs/generated/test-index.md`. This allows developers to quickly identify which tests cover specific subsystems like `mtop`, `page-state`, or `artifacts` [docs/generated/test-index.md:5-36]().

Sources: [docs/generated/test-index.md:1-36](), [package.json:59-73]()

---

