<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · page 1 Playwright Overview · fetched 2026-11-19 -->

# Playwright Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/src/intro-csharp.md](docs/src/intro-csharp.md)
- [docs/src/intro-java.md](docs/src/intro-java.md)
- [docs/src/intro-js.md](docs/src/intro-js.md)
- [docs/src/intro-python.md](docs/src/intro-python.md)
- [docs/src/languages.md](docs/src/languages.md)
- [docs/src/library-csharp.md](docs/src/library-csharp.md)
- [docs/src/locators.md](docs/src/locators.md)
- [docs/src/other-locators.md](docs/src/other-locators.md)
- [docs/src/release-notes-csharp.md](docs/src/release-notes-csharp.md)
- [docs/src/release-notes-java.md](docs/src/release-notes-java.md)
- [docs/src/release-notes-js.md](docs/src/release-notes-js.md)
- [docs/src/release-notes-python.md](docs/src/release-notes-python.md)
- [docs/src/running-tests-csharp.md](docs/src/running-tests-csharp.md)
- [docs/src/running-tests-js.md](docs/src/running-tests-js.md)
- [docs/src/running-tests-python.md](docs/src/running-tests-python.md)
- [docs/src/test-runners-csharp.md](docs/src/test-runners-csharp.md)
- [docs/src/test-ui-mode-js.md](docs/src/test-ui-mode-js.md)
- [docs/src/trace-viewer-intro-csharp.md](docs/src/trace-viewer-intro-csharp.md)
- [docs/src/trace-viewer-intro-java-python.md](docs/src/trace-viewer-intro-java-python.md)
- [docs/src/trace-viewer-intro-js.md](docs/src/trace-viewer-intro-js.md)
- [docs/src/trace-viewer.md](docs/src/trace-viewer.md)
- [docs/src/writing-tests-csharp.md](docs/src/writing-tests-csharp.md)
- [docs/src/writing-tests-java.md](docs/src/writing-tests-java.md)
- [docs/src/writing-tests-js.md](docs/src/writing-tests-js.md)
- [docs/src/writing-tests-python.md](docs/src/writing-tests-python.md)
- [packages/isomorphic/deviceDescriptorsSource.json](packages/isomorphic/deviceDescriptorsSource.json)
- [packages/playwright-core/ThirdPartyNotices.txt](packages/playwright-core/ThirdPartyNotices.txt)
- [packages/playwright-core/browsers.json](packages/playwright-core/browsers.json)
- [packages/playwright-core/src/server/chromium/protocol.d.ts](packages/playwright-core/src/server/chromium/protocol.d.ts)
- [packages/playwright-core/src/server/firefox/protocol.d.ts](packages/playwright-core/src/server/firefox/protocol.d.ts)
- [packages/playwright-core/src/server/webkit/protocol.d.ts](packages/playwright-core/src/server/webkit/protocol.d.ts)
- [packages/playwright-core/src/utilsBundle.ts](packages/playwright-core/src/utilsBundle.ts)
- [packages/playwright-core/types/protocol.d.ts](packages/playwright-core/types/protocol.d.ts)
- [tests/library/browsercontext-device.spec.ts](tests/library/browsercontext-device.spec.ts)
- [tests/library/browsercontext-pages.spec.ts](tests/library/browsercontext-pages.spec.ts)
- [tests/library/inspector/console-api.spec.ts](tests/library/inspector/console-api.spec.ts)
- [tests/library/modernizr.spec.ts](tests/library/modernizr.spec.ts)
- [utils/build/utilsBundleMapping.js](utils/build/utilsBundleMapping.js)
- [utils/protocol-types-generator/index.js](utils/protocol-types-generator/index.js)

</details>





## What Is Playwright

Playwright is a cross-browser web automation and testing framework developed by Microsoft. It provides a single, unified API for controlling Chromium, Firefox, and WebKit browsers, enabling end-to-end test automation, scripted browser interactions, network interception, component testing, and developer tooling [docs/src/intro-js.md:8]().

The project is managed as a monorepo containing multiple npm packages. The current development version is `1.64.0-next` [package.json:4]().

Key properties of the framework:

- **Cross-browser**: One API for Chromium (Chrome, Edge), Firefox, and WebKit (Safari engine) [docs/src/intro-js.md:8]().
- **Cross-language**: Official bindings for JavaScript/TypeScript, Python, Java, and .NET (C#) [docs/src/intro-python.md:1-10](), [docs/src/intro-java.md:1-10](), [docs/src/intro-csharp.md:8-10]().
- **Cross-platform**: Runs on Windows, macOS, and Linux; Docker images are published for CI environments [docs/src/intro-js.md:306-308]().
- **Automation + Testing**: The core library can be used standalone; `@playwright/test` adds a full test runner with fixtures, assertions, sharding, and reporting [README.md:23-25]().
- **Developer tooling**: Ships an Inspector/Recorder, UI Mode for interactive development, and a Trace Viewer for post-run analysis [README.md:88-90]().
- **AI Integration**: Provides a Model Context Protocol (MCP) server and specialized CLI for AI agents and LLM-driven automation [README.md:7-7]().

For a deeper view of how the layers communicate internally, see the [Core Architecture](#1.1) page. For the monorepo layout, see [Package Structure](#1.2).

Sources: [docs/src/intro-js.md:8](), [package.json:4](), [docs/src/intro-python.md:1-10](), [docs/src/intro-java.md:1-10](), [docs/src/intro-csharp.md:8-10](), [docs/src/intro-js.md:306-308](), [README.md:23-25](), [README.md:88-90](), [README.md:7-7]()

---

## Key Capabilities

| Capability             | Description                                                              | Primary API / Package                  |
|------------------------|--------------------------------------------------------------------------|--------------------------------------|
| Browser automation      | Launch/connect to browsers, navigate pages, interact with elements       | `playwright`, `playwright-core`      |
| End-to-end testing     | Test runner with fixtures, parallelism, sharding, retries                | `@playwright/test`                    |
| Network interception   | Intercept, modify, mock HTTP and WebSocket traffic                       | `Page.route`, `BrowserContext.route` |
| API testing            | Send HTTP requests outside the browser with cookie sharing               | `APIRequestContext`                   |
| Component testing      | Mount and test UI components in isolation via Vite                       | `@playwright/experimental-ct-*`      |
| Code generation        | Record user actions and generate test code                               | `playwright codegen`                  |
| Trace recording        | Capture full execution traces (DOM snapshots, network, console)          | `BrowserContext.tracing`              |
| UI Mode               | Interactive test development with live trace display                      | `playwright test --ui`                |
| MCP server            | Browser automation server for AI agent integrations                        | `npx @playwright/mcp@latest`          |

Sources: [README.md:11-19](), [README.md:65-76](), [README.md:78-87](), [README.md:88-90]()

---

## Supported Languages

Playwright's JavaScript/TypeScript implementation lives in this repository. Bindings for other languages are maintained in separate repositories but share the same browser protocol layer and release cycle.

| Language           | Package / Module                      | Notes                                |
|--------------------|-------------------------------------|-------------------------------------|
| JavaScript / TypeScript | `playwright`, `@playwright/test` (npm)  | Primary implementation; this repository [package.json:2-4]() |
| Python             | `playwright` (PyPI)                  | Supports sync and async APIs [docs/src/intro-python.md:1-10]() |
| Java               | `com.microsoft.playwright` (Maven)  | Uses CLI class for browser management [docs/src/intro-java.md:1-10]() |
| C# (.NET)          | `Microsoft.Playwright` (NuGet)       | Supports MSTest, NUnit, and xUnit [docs/src/intro-csharp.md:8-10]() |

Sources: [package.json:2-4](), [docs/src/intro-python.md:1-10](), [docs/src/intro-java.md:1-10](), [docs/src/intro-csharp.md:8-10]()

---

## Repository Organization

Playwright is organized as an npm workspace monorepo. The workspace is declared in [package.json:55-57]() and contains all packages under the `packages/` directory.

### Monorepo Package Dependency Graph

```mermaid
graph TD
    PCore["playwright-core\n(packages/playwright-core)\nBrowser automation primitives"]
    PMain["playwright\n(packages/playwright)\nMain package"]
    PTest["@playwright/test\n(packages/playwright-test)\nTest runner"]
    PChromium["playwright-chromium\n(packages/playwright-chromium)"]
    PFirefox["playwright-firefox\n(packages/playwright-firefox)"]
    PWebKit["playwright-webkit\n(packages/playwright-webkit)"]
    CTCore["@playwright/experimental-ct-core\n(packages/playwright-ct-core)"]
    CTReact["@playwright/experimental-ct-react\n(packages/playwright-ct-react)"]
    CTVue["@playwright/experimental-ct-vue\n(packages/playwright-ct-vue)"]

    PCore --> PMain
    PCore --> PChromium
    PCore --> PFirefox
    PCore --> PWebKit
    PMain --> PTest
    PCore --> CTCore
    PMain --> CTCore
    CTCore --> CTReact
    CTCore --> CTVue
```

### Package Summary

| Package                      | npm Name                | Purpose                                                            |
|------------------------------|------------------------|--------------------------------------------------------------------|
| `packages/playwright-core`    | `playwright-core`       | All browser automation primitives; no browser binaries included.   |
| `packages/playwright-test`    | `@playwright/test`      | Full test runner; depends on `playwright`.                         |
| `packages/playwright`         | `playwright`            | Main library that depends on `playwright-core`.                    |
| `packages/playwright-chromium`| `playwright-chromium`   | Chromium browser binaries and engine-specific code.                |
| `packages/playwright-firefox` | `playwright-firefox`    | Firefox browser binaries and engine-specific code.                 |
| `packages/playwright-webkit`  | `playwright-webkit`     | WebKit browser binaries and engine-specific code.                  |

Sources: [packages/playwright-core/package.json:4-32](), [packages/playwright-test/package.json:32-34](), [packages/playwright/package.json:50](), [packages/playwright-chromium/package.json:1-3](), [packages/playwright-firefox/package.json:1-3](), [packages/playwright-webkit/package.json:1-3](), [package.json:55-57]()

---

## Browser Support

Playwright targets three major browser engines. Browser binaries are managed and installed to ensure compatibility with the specific Playwright release [packages/playwright-core/browsers.json:3-52]().

| Browser               | Engine     | Notes                                                             |
|-----------------------|------------|-------------------------------------------------------------------|
| Chromium              | Blink      | Supports Chrome, Edge, and Chrome Headless Shell modes.          |
| Firefox               | Gecko      | A patched Firefox build enabling deep automation support.        |
| WebKit                | WebCore    | Safari engine, including Mac and ARM-specific patches.            |
| Others (ffmpeg, winldd, android) | Various | Additional tools and platform dependencies managed in the repo. |

Playwright includes an `examples/` directory containing runnable sample projects demonstrating usage across supported browsers and scenarios.

Sources: [packages/playwright-core/browsers.json:3-52](), [package.json:19-21]()

---

## High-Level Architecture

Playwright's architecture is layered to support multiple languages, remote execution, browser-specific implementations, and extensible tooling.

### System Layers and Code Locations

```mermaid
graph TD
    UserCode["User test / script code"]
    ClientAPI["Client API\n(packages/playwright-core/src/client/)\n(e.g., Browser, Page, Locator classes)"]
    ChannelProtocol["Internal Channel Protocol\n(protocol.yml & validator.ts)"]
    ServerLayer["Server Layer\n(packages/playwright-core/src/server/)\n(FrameManager, NetworkManager, etc.)"]
    BrowserImpl["Browser-Specific Implementations\n(chromium/, firefox/, webkit/)"]

    UserCode --> ClientAPI
    ClientAPI --> ChannelProtocol
    ChannelProtocol --> ServerLayer
    ServerLayer --> BrowserImpl
```

This layered approach abstracts browser control and enables robust automation across browser engines and languages.

For detailed documentation of each architectural layer see:
- [Core Architecture](#1.1): Client API, Channel Protocol, Server Dispatcher, and Browser Integration.
- [Package Structure](#1.2): Monorepo layout, package dependencies.

Sources: [packages/playwright-core/types/protocol.d.ts:1-3](), [packages/playwright-core/src/server/chromium/protocol.d.ts:1-3](), [packages/playwright-core/src/server/firefox/protocol.d.ts:1-3](), [packages/playwright-core/src/server/webkit/protocol.d.ts:1-3]()

---

## Major Subsystems Overview

This map outlines the key subsystems present in the repository for orientation:

```mermaid
graph LR
    subgraph "Browser Management"
        BM["Registry class\ninstall-deps\nbrowsers.json"]
    end
    subgraph "Core API"
        CA["Browser\nBrowserContext\nPage\nLocator"]
    end
    subgraph "Test Framework"
        TF["Runner\nDispatcher\nWorkerHost\nAssertions"]
    end
    subgraph "Developer Tools"
        DT["Inspector\nRecorder\nTrace Viewer\nUI Mode"]
    end
    subgraph "Advanced Topics"
        AT["Component Testing\nMCP Server\nElectron/Android Support"]
    end
```

Sources: [package.json:18-51](), [README.md:11-19]()

---

## Build and Development Scripts

The root `package.json` defines scripts for building, testing, linting, version rolling, and running the CLI.

### Key npm Scripts

| Script           | Purpose                                                      | Implementation Reference               |
|------------------|--------------------------------------------------------------|---------------------------------------|
| `build`          | Compile TypeScript and bundle packages                       | `node utils/build/build.js` [package.json:43]() |
| `lint`           | Lint code, run type checks, validate documentation & deps   | Composite script [package.json:37-38]() |
| `test`           | Run library tests                                            | `playwright test --config=tests/library/playwright.config.ts` [package.json:31]() |
| `roll`           | Roll (update) browser engine versions                        | `node utils/roll_browser.js` [package.json:46]() |
| `playwright-cli` | Launch token-efficient CLI for AI agent automation           | `node packages/playwright-core/lib/tools/cli-client/cli.js` [package.json:51]() |

Sources: [package.json:43](), [package.json:37-38](), [package.json:31](), [package.json:46](), [package.json:51]()

---

## Version Management

All npm packages in the monorepo share a synchronized version number, currently `1.64.0-next`.

- The root `package.json` defines the version at line 4.
- `package-lock.json` locks dependencies for consistency [package-lock.json:3]().
- Node.js version requirement is 20 or higher [package.json:12]().

Key development dependencies include TypeScript (`6.0.3`), Vite (`8.1.0`), and `@modelcontextprotocol/sdk` (`1.29.0`) to support build, protocol generation, and tooling [package.json:115-117]().

Sources: [package.json:4](), [package-lock.json:3](), [package.json:12](), [package.json:115-117](), [package.json:88]()

---

This page serves as a high-level orientation to the Playwright repository, highlighting its purpose, major systems, supported languages, browser targets, and core architecture. For detailed internal design, see [Core Architecture](#1.1) and for package layout and dependencies, see [Package Structure](#1.2).

The `examples/` directory contains runnable sample projects demonstrating typical automation scenarios to help new contributors and users quickly understand usage.

Sources: Aggregated from all above references.

---

