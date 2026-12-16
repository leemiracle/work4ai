<!-- source: DeepWiki mcp.deepwiki.com · repo jo-inc/camofox-browser · page 8 Development & Testing · fetched 2026-11-19 -->

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [jest.config.cjs](jest.config.cjs)
- [release.sh](release.sh)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the testing infrastructure and development workflow for contributors to camofox-browser. It details the Jest-based test suite, test helper utilities, server management during tests, and the patterns used to verify browser automation functionality.

## Purpose and Scope

The testing system provides:
- **E2E test coverage** for all REST API endpoints and browser automation workflows.
- **Unit testing** for internal logic and plugin integration.
- **CI/CD integration** via GitHub Actions to ensure code quality across Node.js versions.
- **Test helper utilities** (`BrowserClient`, `startServer`) for consistent test setup.
- **Multiple test modes** for local development, live site testing, and debugging.

For details, see [Testing Overview](#8.1).

Sources: [.github/workflows/ci.yml:1-91](), [jest.config.cjs:1-45]()

---

## Testing Architecture

The test infrastructure uses a layered architecture where Jest orchestrates test execution, helper utilities manage server lifecycle, and a client wrapper simplifies API interactions.

```mermaid
graph TB
    subgraph "Test Execution Layer"
        Jest["Jest Test Runner<br/>--experimental-vm-modules<br/>maxWorkers: 1"]
        TestSuites["Test Suites<br/>tests/**/*.test.js<br/>plugins/**/*.test.js"]
    end
    
    subgraph "CI Environment"
        GH_Actions["GitHub Actions<br/>ubuntu-latest<br/>Node 24"]
        Xvfb["xvfb-run<br/>Virtual Display"]
    end
    
    subgraph "Test Helper Layer"
        StartServer["startServer.js<br/>Server Lifecycle<br/>waitForServer()"]
        BrowserClient["BrowserClient<br/>client.js<br/>API Wrapper"]
    end
    
    subgraph "Server Under Test"
        ServerJS["server.js<br/>Express REST API"]
        Camoufox["Camoufox Browser<br/>C++ Anti-Detection"]
    end
    
    Jest --> TestSuites
    TestSuites --> GH_Actions
    GH_Actions --> Xvfb
    TestSuites --> StartServer
    StartServer --> ServerJS
    TestSuites --> BrowserClient
    BrowserClient --> ServerJS
    ServerJS --> Camoufox
```

**Key Design Decisions:**
- **Native ESM Support**: Tests run with `--experimental-vm-modules` to support modern JavaScript without heavy transpilation [jest.config.cjs:2-3]().
- **Sequential Execution**: `maxWorkers: 1` prevents browser resource conflicts and race conditions during automation [jest.config.cjs:8]().
- **CI Specialization**: Separate workflows for unit tests and browser-dependent tests (E2E) to optimize runner time and caching [.github/workflows/ci.yml:10-91]().

Sources: [jest.config.cjs:1-45](), [.github/workflows/ci.yml:31-36](), [.github/workflows/ci.yml:76-79]()

---

## Test Infrastructure & Scripts

The project utilizes Jest as the primary test runner, configured to handle the asynchronous nature of browser automation.

| Script | Purpose |
|--------|---------|
| `npm test` | Runs the full test suite including unit and plugin tests. |
| `npm run build` | Compiles TypeScript plugins to JavaScript for testing [tsconfig.json:1-13](). |
| `npm run test:e2e` | Executes end-to-end tests using `jest.config.e2e.cjs` [.github/workflows/ci.yml:78](). |

### Continuous Integration (CI)
The CI pipeline in `.github/workflows/ci.yml` is split into two main jobs:
1. **Unit**: Runs lightweight logic tests and plugin tests [.github/workflows/ci.yml:10-39]().
2. **E2E**: Runs browser-dependent tests using `xvfb-run` to provide a virtual display for the Firefox-based Camoufox engine [.github/workflows/ci.yml:40-91]().

For details, see [Testing Overview](#8.1).

Sources: [.github/workflows/ci.yml:1-91](), [jest.config.cjs:1-45]()

---

## E2E Test Suite

The E2E suite is the most critical part of the testing infrastructure, ensuring that the REST API correctly controls the underlying Camoufox browser.

**Coverage includes:**
- **Tab Lifecycle**: Creating, recycling, and closing tabs.
- **Interaction**: Clicking, typing (with `clear` and `pressEnter` options), and scrolling.
- **Anti-Detection**: Verifying that the browser correctly spoofs fingerprints.
- **Concurrency**: Handling multiple user sessions and tab locks.

For details, see [E2E Test Suite](#8.2).

Sources: [.github/workflows/ci.yml:74-82](), [.github/workflows/publish.yml:50-58]()

---

## Test Helpers

To simplify writing tests, the codebase provides several internal utilities that abstract away the complexity of managing server processes and HTTP requests.

### BrowserClient
A specialized HTTP client for tests that handles:
- Automatic `userId` and `sessionKey` management.
- Polling for snapshots and specific URL patterns.
- Binary data handling for screenshots.

### Server Management
Utilities like `startServer.js` handle the lifecycle of the API server during test runs, including:
- Spawning the `server.js` process.
- Health check polling to ensure the server is ready before tests begin.
- Graceful shutdown of the server and browser processes.

For details, see [Test Helpers](#8.3).

Sources: [.github/workflows/ci.yml:76-79](), [jest.config.cjs:22-24]()

---

## Release & Deployment Workflow

The project includes a `release.sh` script to automate the versioning and publishing process.

```mermaid
graph LR
    subgraph "Local Developer"
        RelScript["release.sh"]
        Check["Pre-flight Checks<br/>(Master branch, Clean tree)"]
        TestLocal["Run Local Tests"]
        Bump["npm version bump"]
    end
    
    subgraph "GitHub / CI"
        Push["git push --follow-tags"]
        PubWF["publish.yml"]
        NPM["npm publish --provenance"]
    end
    
    RelScript --> Check
    Check --> TestLocal
    TestLocal --> Bump
    Bump --> Push
    Push --> PubWF
    PubWF --> NPM
```

**Release Steps:**
1. **Pre-flight**: Verifies the user is on `master` and the working tree is clean [release.sh:27-50]().
2. **Testing**: Runs `npx jest --testPathPattern='tests/unit'` to ensure no regressions [release.sh:53-59]().
3. **Versioning**: Bumps version in `package.json` and syncs `openclaw.plugin.json` [release.sh:62-74]().
4. **Publishing**: Pushes tags to GitHub, which triggers the `.github/workflows/publish.yml` workflow to publish to npm with provenance [release.sh:77-85](), [.github/workflows/publish.yml:97-98]().

Sources: [release.sh:1-86](), [.github/workflows/publish.yml:1-100]()

---

