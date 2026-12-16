<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 11 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/config/action.yaml](.github/actions/config/action.yaml)
- [.github/actions/install-wheel/action.yaml](.github/actions/install-wheel/action.yaml)
- [tools/scripts/repack_wheel.mjs](tools/scripts/repack_wheel.mjs)
- [tools/scripts/test_js.mjs](tools/scripts/test_js.mjs)
- [tools/test/package.json](tools/test/package.json)
- [tools/test/playwright.config.ts](tools/test/playwright.config.ts)

</details>



## Purpose and Scope

This document describes Perspective's testing infrastructure, including the test frameworks, continuous integration workflows, test execution patterns, and platform coverage. The testing system validates functionality across multiple languages (JavaScript/TypeScript, Python, Rust), execution environments (browser, Node.js, Python interpreter), and platforms (Linux, macOS, Windows, with x86_64 and aarch64 architectures).

Perspective utilizes a monorepo structure where testing is orchestrated through a unified `pnpm` interface, while the underlying execution relies on language-specific runners like Playwright, pytest, and cargo test.

For details on specific test suites, see the following child pages:
- [Test Framework and Runners](#11.1) — Details on Playwright, pytest, and `tools/test/` utilities.
- [JavaScript Test Suites](#11.2) — Coverage of JS/TS organization and snapshot testing.
- [Python Test Suites](#11.3) — Details on native Python, Pyodide, and JupyterLab tests.
- [Benchmarking](#11.4) — Analysis of testing goals and performance measurement.

---

## 11.1 Test Framework and Runners

Perspective uses **Playwright** as its primary test framework for JavaScript/TypeScript components and browser-based integration tests. Additional test runners are employed for language-specific unit testing and server-side logic.

### Test Framework Components

```mermaid
graph TB
    subgraph "Test_Orchestration"
        PNPM["pnpm_Workspace<br/>Test_Scripts"]
        MJS["test_js.mjs<br/>tools/scripts/test_js.mjs"]
    end
    
    subgraph "Test_Frameworks"
        PW["Playwright<br/>@playwright/test"]
        PW_CT["Playwright_CT<br/>@playwright/experimental-ct-react"]
        PYTEST["pytest<br/>(Python_tests)"]
        CARGO["cargo_test<br/>(Rust_tests)"]
    end
    
    subgraph "Test_Config"
        PWC["playwright.config.ts<br/>tools/test/playwright.config.ts"]
        TPKG["@perspective-dev/test<br/>tools/test/package.json"]
    end
    
    subgraph "Test_Targets"
        JS_TESTS["JS/WASM_Tests<br/>Browser_+_Node.js"]
        PY_TESTS["Python_Tests<br/>Native_+_Pyodide"]
        RUST_TESTS["Rust_Tests<br/>Unit_+_Integration"]
        JLAB_TESTS["JupyterLab_Tests<br/>Widget_Integration"]
    end
    
    PNPM --> MJS
    MJS --> PW
    MJS --> PYTEST
    MJS --> CARGO
    PW --> PWC
    PWC --> TPKG
    PW --> JS_TESTS
    PW_CT --> JS_TESTS
    PW --> JLAB_TESTS
    PYTEST --> PY_TESTS
    CARGO --> RUST_TESTS
```

**Sources:** [tools/test/package.json:22-31](), [tools/test/playwright.config.ts:13-20](), [tools/scripts/test_js.mjs:13-166]()

### Test Execution Interface

Tests are executed through the monorepo's unified script interface. The `tools/scripts/test_js.mjs` script orchestrates execution based on the `PACKAGE` environment variable and command-line arguments. It detects the scope of the test run using `get_scope()` and determines whether to run Playwright, Python, or Rust test suites. [tools/scripts/test_js.mjs:14-45]()

| Component | Runner | Configuration / Script |
|-----------|--------|------------------------|
| **JavaScript** | Playwright | `tools/test/playwright.config.ts` [tools/test/playwright.config.ts:91]() |
| **Python** | pytest | `pnpm run --filter @perspective-dev/python test` [tools/scripts/test_js.mjs:125]() |
| **Rust** | cargo | `cargo test -p perspective -p perspective-client` [tools/scripts/test_js.mjs:161]() |

The Playwright configuration defines specific device options for "Desktop Chrome", locking the `deviceScaleFactor` to 1 and using `swiftshader` for WebGL rendering to ensure consistent pixel snapshots across different hardware. [tools/test/playwright.config.ts:65-92]()

**Sources:** [tools/scripts/test_js.mjs:114-164](), [tools/test/playwright.config.ts:65-92]()

---

## 11.2 JavaScript Test Suites

JavaScript tests target the `@perspective-dev/client`, `@perspective-dev/viewer`, and various plugin packages. These tests ensure that the WebAssembly core interacts correctly with the DOM and frontend frameworks. The `tools/test` package provides the foundational utilities and configuration for these suites. [tools/test/package.json:1-8]()

The test suite organization is defined in `playwright.config.ts`, which maps packages to their respective test directories:
- **viewer**: `rust/perspective-viewer/test/js` [tools/test/playwright.config.ts:98]()
- **react**: `packages/react/test/js` [tools/test/playwright.config.ts:102]()
- **viewer-datagrid**: `packages/viewer-datagrid/test/js` [tools/test/playwright.config.ts:106]()
- **viewer-charts**: `packages/viewer-charts/test/ts` [tools/test/playwright.config.ts:110]()

Snapshot testing is critical for UI components. The infrastructure supports updating and fetching snapshots via environment variables like `PSP_FETCH_SNAPSHOTS` and `PSP_UPDATE_SNAPSHOTS`, which are passed through the `playwright()` function in the test runner script. [tools/scripts/test_js.mjs:71-77]()

For details, see [JavaScript Test Suites](#11.2).

**Sources:** [tools/test/playwright.config.ts:95-116](), [tools/scripts/test_js.mjs:71-77]()

---

## 11.3 Python Test Suites

The Python testing infrastructure covers native bindings and integration with Jupyter environments.

1.  **Native CPython:** Tests the `perspective-python` bindings. The CI pipeline often involves installing the built wheel using the `install-wheel` action before running tests. [.github/actions/install-wheel/action.yaml:27-45]()
2.  **JupyterLab:** Integration tests for the Jupyter widget. The `test_js.mjs` script includes specific logic to handle JupyterLab tests, setting `PSP_JUPYTERLAB_TESTS=1` and defining a specific port for the Jupyter server. [tools/scripts/test_js.mjs:66-69]()
3.  **Wheel Verification:** After building, wheels are repacked using `tools/scripts/repack_wheel.mjs` to inject assets like the `anywidget` bundle and static labextension files, ensuring the distributed package contains all necessary UI components for testing and production. [tools/scripts/repack_wheel.mjs:1-56]()

For details, see [Python Test Suites](#11.3).

**Sources:** [.github/actions/install-wheel/action.yaml:1-45](), [tools/scripts/test_js.mjs:66-69](), [tools/scripts/repack_wheel.mjs:40-52]()

---

## 11.4 Benchmarking

Perspective includes benchmarking infrastructure to track performance regressions in the engine and UI components. The `@perspective-dev/test` package includes a `bench` script that executes `bench/versions.js`. [tools/test/package.json:18]()

The benchmarking strategy involves:
- **Version Comparison:** Comparing performance across different versions of the library.
- **Automated Execution:** Benchmarks can be triggered via the `pnpm bench` command. [tools/test/package.json:18]()
- **CI Integration:** Build configurations in `.github/actions/config/action.yaml` allow for "Full Runs" which may include performance validation. [.github/actions/config/action.yaml:68]()

For details, see [Benchmarking](#11.4).

**Sources:** [tools/test/package.json:16-19](), [.github/actions/config/action.yaml:60-68]()

---

