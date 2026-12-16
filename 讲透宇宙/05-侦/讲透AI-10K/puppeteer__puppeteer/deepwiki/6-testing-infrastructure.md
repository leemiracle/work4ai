<!-- source: DeepWiki mcp.deepwiki.com · repo puppeteer/puppeteer · page 6 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.template.json](.vscode/launch.template.json)
- [test/README.md](test/README.md)
- [test/TestSuites.json](test/TestSuites.json)

</details>



This document provides a high-level overview of Puppeteer's testing infrastructure, including the testing strategy, configuration matrix, and execution flow. The testing system validates browser automation functionality across multiple configurations—encompassing different browsers, execution modes, and communication protocols—using Mocha as the test runner with custom orchestration tools.

As a PARENT page, this document outlines the high-level architecture and refers to child pages for granular details:
- For test expectations, platform/protocol matrix, and known issues, see [Test Expectations System](#6.1).
- For test fixtures, test server, browser launch helpers, type tests, and test organization, see [Test Framework and Utilities](#6.2).
- For published package installation verification and Docker smoke tests, see [Installation and Smoke Tests](#6.3).

## Overview and Test Configuration Matrix

Puppeteer's test suite validates browser automation across a multi-dimensional configuration matrix defined in `test/TestSuites.json` and executed via CI workflows. Each test run targets specific browser binaries, operating systems, and communication protocols (CDP vs WebDriver BiDi).

```mermaid
graph TB
    subgraph "Test Suite Definition"
        TestSuites["test/TestSuites.json<br/>Suite definitions & parameters"]
        CiWorkflow[".github/workflows/ci.yml<br/>CI pipeline & sharding"]
    end
    
    subgraph "Test Orchestration"
        MochaRunner["tools/mocha-runner<br/>Custom test orchestrator"]
        TestExpectations["test/TestExpectations.json<br/>Platform/protocol expectations"]
    end
    
    subgraph "Execution Environment"
        MochaUtils["test/src/mocha-utils.ts<br/>getTestState() & lifecycle hooks"]
        TestServer["packages/testserver<br/>Dummy HTTP/HTTPS test server"]
        Browser["Browser Binary<br/>Chrome / Firefox"]
    end
    
    TestSuites --> MochaRunner
    CiWorkflow --> MochaRunner
    MochaRunner --> TestExpectations
    MochaRunner --> MochaUtils
    MochaUtils --> TestServer
    MochaUtils --> Browser
```

**Testing Infrastructure Architecture**

Sources: [test/TestSuites.json:1-35](), [test/README.md:1-25]()

### Test Suite Configurations

The test suite definitions specify parameters like product, headless mode, and protocol (`[test/TestSuites.json:1-64]()`):

| Suite ID | Parameters | Description |
|----------|------------|-------------|
| `chrome-headless` | `chrome`, `headless`, `cdp` | Headless Chrome using CDP |
| `chrome-headful` | `chrome`, `headful`, `cdp` | Headful Chrome using CDP |
| `chrome-headless-shell` | `chrome`, `chrome-headless-shell`, `cdp` | Chrome Headless Shell using CDP |
| `firefox-headless` | `firefox`, `headless`, `webDriverBiDi` | Headless Firefox using WebDriver BiDi |
| `firefox-headful` | `firefox`, `headful`, `webDriverBiDi` | Headful Firefox using WebDriver BiDi |
| `chrome-bidi` | `chrome`, `headless`, `webDriverBiDi` | Headless Chrome using WebDriver BiDi |
| `chrome-bidi-only` | `chrome`, `headless`, `webDriverBiDiOnly` | Headless Chrome using WebDriver BiDi exclusively |
| `chrome-pipe` | `chrome`, `headless`, `cdp`, `pipe` | Headless Chrome using CDP over Unix pipe |

Sources: [test/TestSuites.json:1-64]()

---

## 6.1 Test Expectations System

The test expectations system manages known test outcomes, flaky tests, and platform-specific skips across the test suite. Instead of hardcoding conditional skips inside test files, expectations are maintained centrally in `test/TestExpectations.json`.

For details on the `TestExpectations.json` structure, platform and protocol matching rules, canary expectations, and handling known issues, see [Test Expectations System](#6.1).

Sources: [test/README.md:26-29]()

---

## 6.2 Test Framework and Utilities

Puppeteer tests are written using Mocha as the test runner and Expect as the assertions library (`[test/README.md:1-3]`). Common setup and teardown are handled by utilities in `mocha-utils.js` or `mocha-utils.ts`, which manage browser instances, test servers, and state isolation via hooks like `setupTestBrowserHooks()` and `getTestState()` (`[test/README.md:7-23]()`).

For details on the Mocha-runner, test fixtures, test server (`packages/testserver`), browser launch helpers, type tests (`test-d/`), and test organization, see [Test Framework and Utilities](#6.2).

Sources: [test/README.md:1-95]()

---

## 6.3 Installation and Smoke Tests

In addition to core integration tests under `test/src/`, Puppeteer maintains dedicated suites to verify package consumption and containerized execution. These include installation tests verifying published package installs across package managers (`test/installation/`), as well as Docker-based smoke tests.

For details on the installation test suite, smoke test execution, and container validation, see [Installation and Smoke Tests](#6.3).

Sources: [test/README.md:1-95]()

---

