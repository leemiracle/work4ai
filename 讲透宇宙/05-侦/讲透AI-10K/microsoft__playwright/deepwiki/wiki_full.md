# Page: Playwright Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/injected/src/injectedScript.ts](packages/injected/src/injectedScript.ts)
- [packages/isomorphic/protocolMetainfo.ts](packages/isomorphic/protocolMetainfo.ts)
- [packages/playwright-core/src/client/browserContext.ts](packages/playwright-core/src/client/browserContext.ts)
- [packages/playwright-core/src/client/channels.d.ts](packages/playwright-core/src/client/channels.d.ts)
- [packages/playwright-core/src/client/frame.ts](packages/playwright-core/src/client/frame.ts)
- [packages/playwright-core/src/client/locator.ts](packages/playwright-core/src/client/locator.ts)
- [packages/playwright-core/src/client/page.ts](packages/playwright-core/src/client/page.ts)
- [packages/playwright-core/src/server/browserContext.ts](packages/playwright-core/src/server/browserContext.ts)
- [packages/playwright-core/src/server/channels.d.ts](packages/playwright-core/src/server/channels.d.ts)
- [packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts](packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/frameDispatcher.ts](packages/playwright-core/src/server/dispatchers/frameDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/pageDispatcher.ts](packages/playwright-core/src/server/dispatchers/pageDispatcher.ts)
- [packages/playwright-core/src/server/dom.ts](packages/playwright-core/src/server/dom.ts)
- [packages/playwright-core/src/server/frames.ts](packages/playwright-core/src/server/frames.ts)
- [packages/playwright-core/src/server/page.ts](packages/playwright-core/src/server/page.ts)
- [packages/playwright-core/src/server/types.ts](packages/playwright-core/src/server/types.ts)
- [packages/protocol/spec/browserContext.yml](packages/protocol/spec/browserContext.yml)
- [packages/protocol/spec/frame.yml](packages/protocol/spec/frame.yml)
- [packages/protocol/spec/page.yml](packages/protocol/spec/page.yml)
- [packages/protocol/src/validator.ts](packages/protocol/src/validator.ts)

</details>



## Purpose and Scope

This document explains Playwright's layered architecture and how the major system components interact. It covers the four primary architectural layers: user-facing APIs, the internal channel protocol, the core server engine, and browser-specific implementations. This page serves as a technical deep-dive into the implementation of these layers and their communication flow.

## Overview

Playwright employs a **client-server architecture** that separates the user-facing API from the browser automation logic. The architecture consists of four distinct layers that enable cross-browser automation through a unified API. Each layer corresponds to distinct responsibilities and communicates with adjacent layers through clearly defined interfaces and protocols.

### High-Level Layered Architecture

```mermaid
graph TB
    subgraph "Layer 1: User-Facing APIs (Client)"
        ClientPage["Page (client)"]
        ClientContext["BrowserContext (client)"]
        ClientLocator["Locator"]
        ClientFrame["Frame (client)"]
    end
    
    subgraph "Layer 2: Protocol Abstraction (IPC)"
        ChannelProtocol["Channel Protocol (protocol.yml)"]
        Validator["Validator (validator.ts)"]
        PageDispatcher["PageDispatcher (server)"]
        BrowserContextDispatcher["BrowserContextDispatcher (server)"]
        FrameDispatcher["FrameDispatcher (server)"]
    end
    
    subgraph "Layer 3: Core Engine (Server)"
        ServerPage["Page (server/page.ts)"]
        ServerBrowserContext["BrowserContext (server/browserContext.ts)"]
        FrameManager["FrameManager (server/frames.ts)"]
        ServerFrame["Frame (server/frames.ts)"]
        DOM["dom.ts (DOM API)"]
        InjectedScript["injectedScript.ts (browser-side JS)"]
    end
    
    subgraph "Layer 4: Browser Implementations"
        PageDelegate["PageDelegate (interface in server/page.ts)"]
        CRPage["CRPage (Chromium)"]
        FFPage["FFPage (Firefox)"]
        WKPage["WKPage (WebKit)"]
    end
    
    ClientPage -->|calls methods| ChannelProtocol
    ClientContext -->|calls methods| ChannelProtocol
    ClientLocator -->|calls methods| ChannelProtocol
    ClientFrame -->|calls methods| ChannelProtocol

    ChannelProtocol -->|serializes/deserializes messages| Validator
    Validator -->|validates messages for| PageDispatcher
    Validator -->|validates messages for| BrowserContextDispatcher
    Validator -->|validates messages for| FrameDispatcher

    PageDispatcher -->|invokes methods on| ServerPage
    BrowserContextDispatcher -->|invokes methods on| ServerBrowserContext
    FrameDispatcher -->|invokes methods on| ServerFrame

    ServerBrowserContext -->|manages| ServerPage
    ServerPage -->|manages frame tree via| FrameManager
    FrameManager -->|manages| ServerFrame
    ServerPage -->|delegates browser-specific ops to| PageDelegate
    ServerFrame -->|interacts with DOM via| DOM
    DOM -->|injects and uses| InjectedScript

    PageDelegate -->|implemented by| CRPage
    PageDelegate -->|implemented by| FFPage
    PageDelegate -->|implemented by| WKPage
```

**Sources:**  
[packages/playwright-core/src/client/page.ts:64-82](), [packages/playwright-core/src/client/browserContext.ts:64-82](), [packages/playwright-core/src/client/frame.ts:64-82](), [packages/playwright-core/src/server/page.ts:119-182](), [packages/playwright-core/src/server/frames.ts:119-190](), [packages/playwright-core/src/server/browserContext.ts:90-140](), [packages/playwright-core/src/server/dom.ts:51-60](), [packages/injected/src/injectedScript.ts:130-142]()

---

## Layer 1: User-Facing APIs

The user-facing API layer provides the public interface for test authors. These are classes exposed in supported languages (JavaScript, Python, Java, C#) and present a natural programming model.

### Client Classes

| Class            | Location                                               | Purpose                                      |
|------------------|--------------------------------------------------------|----------------------------------------------|
| `Page`           | [src/client/page.ts:64-157]()                          | Represents a browser tab                       |
| `BrowserContext` | [src/client/browserContext.ts:64-150]()                | Manages isolated browser sessions and state  |
| `Frame`          | [src/client/frame.ts:56-150]()                         | Represents a frame or iframe inside a `Page` |
| `Locator`        | [src/client/locator.ts:48-153]()                       | Selector abstraction with auto-wait           |

These client classes derive from `ChannelOwner` ([src/client/channelOwner.ts]()), which manages asynchronous communication over a `Connection` channel. Each method invocation on a client side object is serialized into a protocol message and sent to the server, where it is dispatched and executed.

The client has no internal automation logic. Instead, it acts as a stub that forwards method calls and receives event notifications and results asynchronously.

**Sources:**  
[packages/playwright-core/src/client/page.ts:64-157](), [packages/playwright-core/src/client/browserContext.ts:64-150](), [packages/playwright-core/src/client/frame.ts:56-150](), [packages/playwright-core/src/client/locator.ts:48-153]()

---

## Layer 2: Protocol Abstraction (IPC)

This layer defines and manages the communication protocol between the client API and the server engine. It handles serialization, deserialization, validation, and dispatching of messages.

### Protocol Definition and Code Generation

- The protocol commands, events, and types are specified in YAML files (e.g. `page.yml`, `browserContext.yml`, `frame.yml` in [packages/protocol/spec]()).
- These YAML specs are used to generate TypeScript channel declaration files, defining:
  - Channels like `PageChannel`, `BrowserContextChannel`.
  - Commands such as `Page.goto`, `BrowserContext.newPage`.
  - Event types like `PageEvents.close`, `BrowserContextEvents.page`.
  - Initializers for newly created protocol objects.
- The `validator.ts` ([packages/protocol/src/validator.ts]()) checks incoming message structure and types to enforce correctness before dispatching.

### Server-Side Dispatchers

Dispatchers receive and validate client messages and invoke the corresponding method on core server objects. They also listen to internal events on server objects and propagate them back to clients.

| Dispatcher                  | Handles                                           | Location                                                   |
|----------------------------|-------------------------------------------------|------------------------------------------------------------|
| `BrowserContextDispatcher` | Context-level commands and events                | [src/server/dispatchers/browserContextDispatcher.ts:53-140]() |
| `PageDispatcher`           | Page commands and events                          | [src/server/dispatchers/pageDispatcher.ts:56-139]()         |
| `FrameDispatcher`          | Frame navigation, evaluation, selector commands | [src/server/dispatchers/frameDispatcher.ts:31-120]()        |

Dispatchers wrap underlying server objects and serialize server-side state into channel protocol messages. They also map incoming commands to server object method calls, handling promises and error serialization.

**Sources:**  
[packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts:53-140](), [packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:56-139](), [packages/playwright-core/src/server/dispatchers/frameDispatcher.ts:31-120](), [packages/protocol/src/validator.ts:1-22]()

---

## Layer 3: Core Engine (Server)

This Node.js layer executes browser automation logic in a browser-agnostic way. It manages state, lifecycle, and interactions with frames, pages, contexts, and delegates browser-specific operations to the appropriate implementation.

### Server Object Model

```mermaid
graph LR
    ServerBrowserContext["BrowserContext<br/>(server/browserContext.ts)"]
    ServerPage["Page<br/>(server/page.ts)"]
    FrameManager["FrameManager<br/>(server/frames.ts)"]
    ServerFrame["Frame<br/>(server/frames.ts)"]
    DOMExecutionContext["FrameExecutionContext<br/>(server/dom.ts)"]
    InjectedScriptHandle["InjectedScript JSHandle<br/>(server/dom.ts)"]
    PageDelegate["PageDelegate Interface<br/>(server/page.ts)"]
    
    ServerBrowserContext --> ServerPage
    ServerPage --> FrameManager
    FrameManager --> ServerFrame
    ServerFrame --> DOMExecutionContext
    DOMExecutionContext --> InjectedScriptHandle
    ServerPage --> PageDelegate
```

- A `BrowserContext` ([server/browserContext.ts:90-140]()) manages an isolated browser session with pages, routing, and permissions.
- A `Page` ([server/page.ts:119-182]()) represents a browser tab, managing frames via the `FrameManager`.
- `FrameManager` ([server/frames.ts:119-190]()) tracks all frames and their lifecycle events; each `Frame` represents a DOM subframe.
- `FrameExecutionContext` ([server/dom.ts:62-132]()) manages script execution contexts inside frames including the injected utility script `InjectedScript`.
- The `PageDelegate` interface ([server/page.ts:59-112]()) abstracts browser-specific operations.

### Core Server Classes

#### `BrowserContext`

- Manages multiple `Page` instances within the context.
- Handles request interception, network routing, dialogs, tracing, credentials, and lifecycle.
- Contains APIs to add initialization scripts and manage storage.
  
#### `Page`

- Coordinates a tree of `Frame` objects via `FrameManager`.
- Tracks page events like `close`, `crash`, `download`.
- Delegates specific browser interactions to the `PageDelegate`.
- Manages input devices (`keyboard`, `mouse`, `touchscreen`) and features like video/screencast.

#### `FrameManager` and `Frame`

- `FrameManager` maintains the frame tree, handles frame attachments/detachments.
- `Frame` represents a single frame, supporting navigation, script evaluation, and selector queries.

#### `FrameExecutionContext`

- Encapsulates execution context for JavaScript evaluation on a frame in a particular world.
- Holds a handle to injected helper script (`InjectedScript`).
- Provides evaluation APIs and adapts handles across contexts.

#### Injected Script

- The `InjectedScript` ([injected/injectedScript.ts]) runs in the browser environment.
- Provides DOM utilities, selectors, accessibility snapshotting, and more.
- Injected per frame to power element interaction and querying.

**Sources:**  
[packages/playwright-core/src/server/browserContext.ts:90-140](), [packages/playwright-core/src/server/page.ts:119-182](), [packages/playwright-core/src/server/frames.ts:119-190](), [packages/playwright-core/src/server/dom.ts:51-132](), [packages/injected/src/injectedScript.ts:130-142]()

---

## Layer 4: Browser-Specific Implementations

Playwright uses the `PageDelegate` interface ([server/page.ts:59-112]()) to abstract away browser-specific differences. The core engine delegates certain commands to this interface, whose concrete implementations handle communication with the browser protocol.

| Browser   | Protocol                      | Implementation Class            | Location                         |
|-----------|-------------------------------|---------------------------------|---------------------------------|
| Chromium  | Chrome DevTools Protocol (CDP) | `CRPage`                      | [server/chromium/crPage.ts]()   |
| Firefox   | Firefox Juggler Protocol       | `FFPage`                      | [server/firefox/ffPage.ts]()    |
| WebKit    | WebKit Inspector Protocol      | `WKPage`                      | [server/webkit/wkPage.ts]()     |

### `PageDelegate` Responsibilities

- Expose raw input devices: `rawMouse`, `rawKeyboard`, `rawTouchscreen`.
- Control navigation commands: `navigateFrame()`, `reload()`, `goBack()`, `goForward()`.
- Perform rendering and screenshot capture: `takeScreenshot()`, `updateEmulatedViewportSize()`.
- Manage DOM bridge operations: `adoptElementHandle()`, `getContentFrame()`, `getOwnerFrame()`.
- Handle browser-specific protocol intricacies.

Each implementation translates these abstract operations into browser protocol commands.

**Sources:**  
[packages/playwright-core/src/server/page.ts:59-112](), [packages/playwright-core/src/server/chromium/crPage.ts](), [packages/playwright-core/src/server/firefox/ffPage.ts](), [packages/playwright-core/src/server/webkit/wkPage.ts]()

---

## Request Flow Example: `page.goto(url)`

The following sequence diagram shows the internal call flow when a client calls `page.goto(url)`:

```mermaid
sequenceDiagram
    participant ClientAPI as Client Page API
    participant ChannelOwner as Client ChannelOwner
    participant Connection as Client-Server Connection
    participant ServerDispatcher as PageDispatcher
    participant ServerPage as Server Page
    participant FrameManager as FrameManager
    participant Frame as Frame
    participant PageDelegate as PageDelegate (CRPage/FFPage/WKPage)
    participant BrowserProtocol as Browser Protocol (CDP/Juggler/WKProtocol)

    ClientAPI->>ChannelOwner: call goto(url, options)
    ChannelOwner->>Connection: serialize and send method call
    Connection->>ServerDispatcher: receive Page.goto message
    ServerDispatcher->>ServerPage: invoke goto(url, options) method
    ServerPage->>FrameManager: get main frame
    FrameManager->>Frame: main frame.goto(url, options)
    Frame->>PageDelegate: navigateFrame(frame, url, referrer)
    PageDelegate->>BrowserProtocol: send browser-specific navigation command
    BrowserProtocol-->>PageDelegate: navigation completed
    PageDelegate-->>Frame: navigation completed notification
    Frame-->>FrameManager: navigation completed
    FrameManager-->>ServerPage: navigation completed
    ServerPage-->>ServerDispatcher: navigation result
    ServerDispatcher-->>Connection: serialize and send result to client
    Connection-->>ChannelOwner: deliver result
    ChannelOwner-->>ClientAPI: resolve promise with navigation result
```

This flow highlights asynchronous message serialization, dispatching, invocation of core objects, delegation to browser protocol implementations, and response propagation back to the user.

**Sources:**  
[packages/playwright-core/src/client/page.ts:290](), [packages/playwright-core/src/client/channelOwner.ts:34](), [packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:56-139](), [packages/protocol/src/validator.ts:1-22](), [packages/playwright-core/src/server/page.ts:72-182](), [packages/playwright-core/src/server/frames.ts:286-288]()

---

# Summary

The Playwright core architecture separates concerns into four layers:

1. **User-facing Client APIs** offer ergonomic automation interfaces in multiple languages.  
2. **Protocol Abstraction** serializes and validates API calls, and dispatches them to server-side objects.  
3. **Core Engine (Server)** implements browser-agnostic automation logic managing pages, frames, and DOM interaction.  
4. **Browser-Specific Implementations** provide concrete browser protocol integration via the `PageDelegate` abstraction.  

This layered design enables maintainable, cross-browser support and extensible automation capabilities.

---

# References

- User Client APIs: [src/client/page.ts](), [src/client/browserContext.ts](), [src/client/frame.ts](), [src/client/locator.ts]()
- Protocol and Dispatchers: [packages/protocol/spec](), [src/server/dispatchers/browserContextDispatcher.ts](), [src/server/dispatchers/pageDispatcher.ts](), [src/server/dispatchers/frameDispatcher.ts](), [packages/protocol/src/validator.ts]()
- Core Engine: [src/server/browserContext.ts](), [src/server/page.ts](), [src/server/frames.ts](), [src/server/dom.ts](), [injected/injectedScript.ts]()
- Browser Implementations: [src/server/chromium/crPage.ts](), [src/server/firefox/ffPage.ts](), [src/server/webkit/wkPage.ts]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/playwright-browser-chromium/package.json](packages/playwright-browser-chromium/package.json)
- [packages/playwright-browser-firefox/package.json](packages/playwright-browser-firefox/package.json)
- [packages/playwright-browser-webkit/package.json](packages/playwright-browser-webkit/package.json)
- [packages/playwright-chromium/package.json](packages/playwright-chromium/package.json)
- [packages/playwright-core/package.json](packages/playwright-core/package.json)
- [packages/playwright-firefox/package.json](packages/playwright-firefox/package.json)
- [packages/playwright-test/package.json](packages/playwright-test/package.json)
- [packages/playwright-webkit/package.json](packages/playwright-webkit/package.json)
- [packages/playwright/package.json](packages/playwright/package.json)

</details>



This page describes the monorepo layout of the Playwright repository, the individual npm packages it contains, and their dependency relationships. It focuses on the _published npm package boundaries_ and what each package is responsible for. For details on the internal layer architecture within those packages (client API, channel protocol, server layer), see [Core Architecture](#1.1). For details on browser binary download and management, see [Browser Management](#2).

---

## Repository Layout

The Playwright repository is organized as a single npm workspace monorepo. The root `package.json` configures the workspace to include all packages under the `packages/*` folder:

```json
"workspaces": [
  "packages/*"
]
```
[package.json:53-55]()

The root workspace is named `playwright-internal` and is a private package that centralizes shared development dependencies, such as build tools, linting utilities, and test frameworks. It enforces Node.js 20 or later across the monorepo.

Major top-level directories:

| Directory  | Purpose                              |
|------------|------------------------------------|
| `packages/`| All npm packages, both published and internal |
| `tests/`   | Comprehensive test suites (library, android, electron, bidi, etc.) |
| `utils/`   | Build scripts, code generators, doc linting tools |
| `.github/` | GitHub Actions workflows for CI/CD and releases |
| `docs/`    | Documentation source files          |

Sources: [package.json:1-166](), [package-lock.json:11-13]()

---

## Package Inventory

The monorepo contains several npm packages serving distinct roles in the Playwright ecosystem, including core automation primitives, test runner, browser bindings, and component testing libraries.

| npm Package Name                   | Directory                          | Published | Description                                        |
|----------------------------------|-----------------------------------|-----------|----------------------------------------------------|
| `playwright-core`                | `packages/playwright-core/`       | Yes       | Core browser automation primitives; does not bundle or download browsers |
| `playwright`                    | `packages/playwright/`            | Yes       | Wrapper over `playwright-core` that downloads all browsers on install |
| `@playwright/test`              | `packages/playwright-test/`       | Yes       | Official test runner and assertion library; depends on `playwright` |
| `playwright-chromium`           | `packages/playwright-chromium/`   | Yes       | Single-browser package for Chromium only           |
| `playwright-firefox`            | `packages/playwright-firefox/`    | Yes       | Single-browser package for Firefox only             |
| `playwright-webkit`             | `packages/playwright-webkit/`     | Yes       | Single-browser package for WebKit only              |
| `@playwright/browser-chromium`  | `packages/playwright-browser-chromium/` | Yes | Automatic Chromium browser binary installer        |
| `@playwright/browser-firefox`   | `packages/playwright-browser-firefox/`  | Yes | Automatic Firefox browser binary installer          |
| `@playwright/browser-webkit`    | `packages/playwright-browser-webkit/`   | Yes | Automatic WebKit browser binary installer           |
| `@playwright/experimental-ct-core` | `packages/playwright-ct-core/` | Yes       | Framework-agnostic component testing infrastructure |
| `@playwright/experimental-ct-react` | `packages/playwright-ct-react/` | Yes       | Component testing support for React (18+)           |
| `@playwright/experimental-ct-react17` | `packages/playwright-ct-react17/` | Yes    | Component testing support for React 17               |
| `@playwright/experimental-ct-vue` | `packages/playwright-ct-vue/`     | Yes       | Component testing support for Vue                     |

Sources:  
[packages/playwright-core/package.json:1-34](),  
[packages/playwright/package.json:1-50](),  
[packages/playwright-test/package.json:1-35](),  
[packages/playwright-chromium/package.json:1-35](),  
[packages/playwright-firefox/package.json:1-35](),  
[packages/playwright-webkit/package.json:1-35](),  
[packages/playwright-browser-chromium/package.json:1-32](),  
[packages/playwright-browser-firefox/package.json:1-32](),  
[packages/playwright-browser-webkit/package.json:1-32](),  
[packages/playwright-ct-core/package.json:1-32](),  
[packages/playwright-ct-react/package.json:1-35](),  
[packages/playwright-ct-vue/package.json:1-34]()

---

## Dependency Graph

### Published Package Dependencies

The following diagram shows the dependency relationships between the key published npm packages in this monorepo.

```mermaid
graph TD
  PW_CORE["playwright-core\n(packages/playwright-core)"]
  PW["playwright\n(packages/playwright)"]
  PW_TEST["@playwright/test\n(packages/playwright-test)"]
  PW_CHROMIUM["playwright-chromium\n(packages/playwright-chromium)"]
  PW_FIREFOX["playwright-firefox\n(packages/playwright-firefox)"]
  PW_WEBKIT["playwright-webkit\n(packages/playwright-webkit)"]
  BR_CHROMIUM["@playwright/browser-chromium\n(packages/playwright-browser-chromium)"]
  BR_FIREFOX["@playwright/browser-firefox\n(packages/playwright-browser-firefox)"]
  BR_WEBKIT["@playwright/browser-webkit\n(packages/playwright-browser-webkit)"]
  CT_CORE["@playwright/experimental-ct-core\n(packages/playwright-ct-core)"]
  CT_REACT["@playwright/experimental-ct-react\n(packages/playwright-ct-react)"]
  CT_VUE["@playwright/experimental-ct-vue\n(packages/playwright-ct-vue)"]

  PW --> PW_CORE
  PW_TEST --> PW
  PW_CHROMIUM --> PW_CORE
  PW_FIREFOX --> PW_CORE
  PW_WEBKIT --> PW_CORE
  BR_CHROMIUM --> PW_CORE
  BR_FIREFOX --> PW_CORE
  BR_WEBKIT --> PW_CORE
  CT_CORE --> PW
  CT_CORE --> PW_CORE
  CT_REACT --> CT_CORE
  CT_VUE --> CT_CORE
```

Sources:  
[packages/playwright/package.json:48-49](),  
[packages/playwright-test/package.json:32-34](),  
[packages/playwright-chromium/package.json:32-34](),  
[packages/playwright-firefox/package.json:32-34](),  
[packages/playwright-webkit/package.json:32-34](),  
[packages/playwright-browser-chromium/package.json:29-31](),  
[packages/playwright-browser-firefox/package.json:29-31](),  
[packages/playwright-browser-webkit/package.json:29-31](),  
[packages/playwright-ct-core/package.json:28-32](),  
[packages/playwright-ct-react/package.json:32-35](),  
[packages/playwright-ct-vue/package.json:32-34]()

---

## Core Package Details

### `playwright-core`

- **Location:** `packages/playwright-core/`
- **npm command:** `playwright-core`
- **Purpose:** Implements the fundamental browser automation primitives and APIs such as Browser, Context, Page, Frame, and element interaction.
- **Browser binaries:** Does NOT bundle or download browser binaries; only the automation protocol implementations.
- **Use cases:** Ideal for running in environments with pre-installed browsers, such as CI systems, or embedding in Electron apps or custom CDP clients.

Key features and exports:

| Export path           | Description                                  |
|---------------------|----------------------------------------------|
| `.`                 | Entrypoint for main API in `index.js`        |
| `./lib/bootstrap`   | Bootstrap initialization logic                |
| `./lib/coreBundle`  | Core server-side automation logic bundled      |
| `./lib/utilsBundle` | Utility functions bundled                      |
| `./lib/tools/cli-client/program` | CLI client for advanced control       |

TypeScript types are declared in `types/types.d.ts`.  
[packages/playwright-core/package.json:17-33]()

---

### `playwright`

- **Location:** `packages/playwright/`
- **npm command:** `playwright`
- **Depends on:** `playwright-core`
- **Purpose:** Supplies a convenient wrapper over `playwright-core` and downloads the latest Chromium, Firefox, and WebKit browser binaries automatically on install.
- **Additional functionality:** Includes test runner internal utilities and code transformation pipelines; however, the official test runner is provided separately as `@playwright/test`.

Key exported modules include:

| Export path           | Module file                                   | Purpose                              |
|---------------------|------------------------------------------------|------------------------------------|
| `.`                 | `index.js` (main API surface)                    | Exposes standard Playwright API     |
| `./lib/common`      | `lib/common/index.js`                            | Test runner shared helpers           |
| `./lib/runner`      | `lib/runner/index.js`                            | Core test task orchestration         |
| `./lib/transform/babelBundle` | `lib/transform/babelBundle.js`          | Babel and TypeScript transforms      |
| `./test`            | `test.js`                                        | Public test API for `test` and `expect` |

It optionally uses `fsevents` for enhanced file watching on macOS.  
[packages/playwright/package.json:14-44](), [package-lock.json:129-138]()

---

### `@playwright/test`

- **Location:** `packages/playwright-test/`
- **npm command:** `playwright` (CLI)
- **Depends on:** `playwright`
- **Purpose:** Playwright's official test runner package offering the fixture system, lifecycle hooks, built-in assertions, reporters, test parallelism, and CLI interface centered on end-to-end testing.

Exports:

| Export path  | Description                           |
|------------|---------------------------------------|
| `.`        | Main test API (`test`, `expect`), with associated typings |
| `./cli`    | CLI entrypoint executable              |
| `./reporter` | Reporter interfaces and implementations |

[packages/playwright-test/package.json:17-27]()

---

## Browser-Specific Packages

To provide modularity and reduce installation size for projects requiring only one or two browsers, Playwright also offers single-browser packages.

### Single-Browser Npm Packages

| Package Name           | Description                      | Notes                        |
|-----------------------|---------------------------------|------------------------------|
| `playwright-chromium` | APIs to automate Chromium only   | Installs Chromium binaries on `npm install` |
| `playwright-firefox`  | APIs to automate Firefox only    | Installs Firefox binaries on `npm install`  |
| `playwright-webkit`   | APIs to automate WebKit only     | Installs WebKit binaries on `npm install`   |

Each of these packages depends only on `playwright-core` and runs an `install.js` script during installation to fetch and prepare the browser binaries.

### Browser-Binary-Installer Packages (@playwright namespace)

| Package Name                  | Description                       |
|------------------------------|---------------------------------|
| `@playwright/browser-chromium` | Automatically installs Chromium |
| `@playwright/browser-firefox`  | Automatically installs Firefox  |
| `@playwright/browser-webkit`   | Automatically installs WebKit   |

These packages also depend on `playwright-core` and provide browser binary installation with zero-configuration.

### Diagram: Browser Packages and Their Relationship to `playwright-core`

```mermaid
graph LR
  CHR_PKG["playwright-chromium\npackages/playwright-chromium\n(scripts.install:node install.js)"]
  FFX_PKG["playwright-firefox\npackages/playwright-firefox\n(scripts.install:node install.js)"]
  WK_PKG["playwright-webkit\npackages/playwright-webkit\n(scripts.install:node install.js)"]

  BR_CHR_PKG["@playwright/browser-chromium\npackages/playwright-browser-chromium\n(scripts.install:node install.js)"]
  BR_FFX_PKG["@playwright/browser-firefox\npackages/playwright-browser-firefox\n(scripts.install:node install.js)"]
  BR_WK_PKG["@playwright/browser-webkit\npackages/playwright-browser-webkit\n(scripts.install:node install.js)"]

  PW_CORE["playwright-core\npackages/playwright-core"]
  
  CHR_PKG --> PW_CORE
  FFX_PKG --> PW_CORE
  WK_PKG --> PW_CORE
  BR_CHR_PKG --> PW_CORE
  BR_FFX_PKG --> PW_CORE
  BR_WK_PKG --> PW_CORE
```

Sources:  
[packages/playwright-chromium/package.json:1-35](),  
[packages/playwright-firefox/package.json:1-35](),  
[packages/playwright-webkit/package.json:1-35](),  
[packages/playwright-browser-chromium/package.json:1-32](),  
[packages/playwright-browser-firefox/package.json:1-32](),  
[packages/playwright-browser-webkit/package.json:1-32]()

---

## Component Testing Packages

Playwright includes specialized packages for component testing that enable mounting UI components into browsers and running tests on them in isolation.

### `@playwright/experimental-ct-core`

- **Directory:** `packages/playwright-ct-core/`
- **Published npm package name:** `@playwright/experimental-ct-core`
- **Description:** Framework-agnostic core infrastructure for component testing, providing reusable mounting and interaction logic.
- **Dependencies:** Depends on `playwright-core` and `playwright`, and also uses `vite` internally to bundle components and test harnesses.

Key exposed modules:

| Export path        | Description                                  |
|--------------------|----------------------------------------------|
| `./lib/mount`      | Provides `mount` function to mount components|
| `./lib/program`    | CLI program to run component tests            |
| `./types/component`| TypeScript typings for component tests        |

### Framework-Specific Component Testing Packages

| Package Name                            | Framework     | Notes                                    |
|----------------------------------------|---------------|------------------------------------------|
| `@playwright/experimental-ct-react`   | React 18+     | React integration wrapping the core CT package |
| `@playwright/experimental-ct-react17` | React 17      | React 17 compatibility layer               |
| `@playwright/experimental-ct-vue`     | Vue           | Vue.js integration                          |

They wrap and extend the core CT infrastructure with framework-specific Vite plugins and mounts.

### Diagram: Bridging Component Testing Concepts to Code Entities

This diagram connects natural language concepts related to component testing to actual code entities in the core component testing package.

```mermaid
graph TD
  subgraph "Natural Language Concepts"
    TEST_DEF["Test Definition / Component Spec"]
    MOUNT_OP["Mounting a Component (mount())"]
    INTERACTION["Interaction Handle / Locator"]
  end

  subgraph "Code Entities (packages/playwright-ct-core/lib/mount.js)"
    MOUNT_FN["function mount(component, options)"]
  end

  subgraph "Code Entities (packages/playwright-ct-core/types/component.d.ts)"
    MOUNT_RESULT["interface MountResult extends Locator"]
  end

  TEST_DEF -.-> MOUNT_FN
  MOUNT_OP -.-> MOUNT_FN
  INTERACTION -.-> MOUNT_RESULT
  MOUNT_FN --> MOUNT_RESULT
```

Sources:  
[packages/playwright-ct-core/package.json:17-32](),  
[packages/playwright-ct-react/package.json:32-35](),  
[packages/playwright-ct-vue/package.json:32-34]()

---

## Root Monorepo Configuration

The root package named `playwright-internal` is private and primarily holds shared dev dependencies and scripts that coordinate build, lint, test, and release workflows across the monorepo.

Significant configurations and features include:

- **Npm workspaces** configured to include `packages/*` [package.json:53-55]()
- **Shared developer dependencies** such as `typescript`, `vite`, react typings, testing utilities, eslint plugins [package.json:56-166]()
- **Scripts** for building (`utils/build/build.js`), testing, linting, generating protocol channels and types, and rolling browser versions [package.json:18-52]()
- Enforces Node.js 20 or later runtime across the repository [package.json:11-13]()

The build system is centralized under `utils/build/` and primarily uses `esbuild` and the TypeScript compiler.

Sources: [package.json:1-166](), [package-lock.json:1-129](), [utils/build/build.js:1-112]()

---

# Summary Diagram: Playwright Package Landscape and Key Code Entities

This diagram gives an overview of the monorepo layout, showing main packages and pertinent code locations bridging conceptual layers to code modules.

```mermaid
graph LR
  subgraph "Monorepo Root"
    ROOT_PKG["playwright-internal (root)"]
    UTILS["utils/\n(build scripts, codegen)"]
  end

  subgraph "Core Packages"
    PW_CORE["playwright-core\nindex.js, lib/bootstrap.js"]
    PW["playwright\nindex.js, lib/runner/index.js"]
    PW_TEST["@playwright/test\nindex.js, cli.js"]
  end

  subgraph "Browser Packages"
    CHROMIUM["playwright-chromium\ninstall.js"]
    FIREFOX["playwright-firefox\ninstall.js"]
    WEBKIT["playwright-webkit\ninstall.js"]
    B_CHROMIUM["@playwright/browser-chromium\ninstall.js"]
    B_FIREFOX["@playwright/browser-firefox\ninstall.js"]
    B_WEBKIT["@playwright/browser-webkit\ninstall.js"]
  end

  subgraph "Component Testing"
    CT_CORE["@playwright/experimental-ct-core\nlib/mount.js"]
    CT_REACT["@playwright/experimental-ct-react"]
    CT_VUE["@playwright/experimental-ct-vue"]
  end

  ROOT_PKG --> UTILS
  PW --> PW_CORE
  PW_TEST --> PW
  CHROMIUM --> PW_CORE
  FIREFOX --> PW_CORE
  WEBKIT --> PW_CORE
  B_CHROMIUM --> PW_CORE
  B_FIREFOX --> PW_CORE
  B_WEBKIT --> PW_CORE
  CT_CORE --> PW_CORE
  CT_CORE --> PW
  CT_REACT --> CT_CORE
  CT_VUE --> CT_CORE
```

---

# References

- Root package.json and workspace configuration: [package.json:1-166]()
- Locked package versions and workspace layout: [package-lock.json:1-178]()
- `playwright-core` package: [packages/playwright-core/package.json:1-34]()
- `playwright` package: [packages/playwright/package.json:1-50]()
- `@playwright/test` package: [packages/playwright-test/package.json:1-35]()
- Browser packages:  
  [packages/playwright-chromium/package.json:1-35](),  
  [packages/playwright-firefox/package.json:1-35](),  
  [packages/playwright-webkit/package.json:1-35]()
- Browser binary installer packages:  
  [packages/playwright-browser-chromium/package.json:1-32](),  
  [packages/playwright-browser-firefox/package.json:1-32](),  
  [packages/playwright-browser-webkit/package.json:1-32]()
- Component testing core and framework packages:  
  [packages/playwright-ct-core/package.json:1-32](),  
  [packages/playwright-ct-react/package.json:1-35](),  
  [packages/playwright-ct-vue/package.json:1-34]()

---

# Page: Browser Management

# Browser Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/src/browsers.md](docs/src/browsers.md)
- [docs/src/codegen-intro.md](docs/src/codegen-intro.md)
- [docs/src/codegen.md](docs/src/codegen.md)
- [docs/src/debug.md](docs/src/debug.md)
- [docs/src/getting-started-vscode-js.md](docs/src/getting-started-vscode-js.md)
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
- [tests/library/modernizr.spec.ts](tests/library/modernizr.spec.ts)
- [utils/build/utilsBundleMapping.js](utils/build/utilsBundleMapping.js)
- [utils/protocol-types-generator/index.js](utils/protocol-types-generator/index.js)

</details>



## Overview

Playwright manages browser binaries and communication protocols for three primary browser engines: **Chromium**, **Firefox**, and **WebKit**. This management includes versioning and distribution of browser binaries, providing device emulation profiles, defining engine-specific protocol types, and patching Firefox and WebKit to expose additional automation APIs absent in standard browser builds.

This page gives a high-level introduction to the browser management system and its key components. For technical details, refer to the child pages:

- [Browser Configuration and Protocols](#2.1) — Covers the `browsers.json` manifest, device descriptors for emulation, and the TypeScript protocol definitions for browser engines.

- [Browser Installation and Registry](#2.2) — Details the `Registry` class's role in downloading, verifying, and managing browser binaries, CDN mirror usage, platform detection, and system dependencies installation.

- [Browser Patching System](#2.3) — Describes how Playwright patches Firefox and WebKit browsers to add advanced automation APIs.

- [Browser Engine Implementations](#2.4) — Documents per-engine server implementations handling protocol connections, browser context, page, input, and networking features.


## Browser Management Architecture

Playwright’s browser management is structured around configuration data, browser binary handling, protocol layers, and server-side runtime code. Below is a diagram illustrating the major components and their relationships.

### High-Level Browser Management Flow

```mermaid
graph TB
    subgraph "Configuration Layer"
        BrowsersJSON["browsers.json<br/>Browser Registry with metadata"]
        DeviceDesc["deviceDescriptorsSource.json<br/>Device Profiles for Emulation"]
    end
    
    subgraph "Browser Binaries"
        ChromiumBin["Chromium Binary<br/>(Chrome for Testing)"]
        FirefoxBin["Firefox Binary<br/>Patched Build with Juggler"]
        WebKitBin["WebKit Binary<br/>Patched Build with Playwright Embedder"]
    end
    
    subgraph "Protocol Layer"
        CDP["Chrome DevTools Protocol<br/>chromium/protocol.d.ts"]
        JugglerProto["Juggler Protocol<br/>firefox/protocol.d.ts"]
        InspectorProto["WebKit Inspector Protocol<br/>webkit/protocol.d.ts"]
    end
    
    subgraph "Runtime Code"
        Registry["Registry Class<br/>(src/server/registry/index.ts)"]
        BrowserType["BrowserType Classes<br/>Handles browser launching & protocol"]
    end
    
    BrowsersJSON --> Registry
    Registry -->|manages download, verification| ChromiumBin
    Registry -->|manages download, verification| FirefoxBin
    Registry -->|manages download, verification| WebKitBin
    
    ChromiumBin -->|uses| CDP
    FirefoxBin -->|uses| JugglerProto
    WebKitBin -->|uses| InspectorProto
    
    DeviceDesc -->|provides emulation configs| BrowserType
    BrowserType -->|launches and drives browser| ChromiumBin
    BrowserType -->|launches and drives browser| FirefoxBin
    BrowserType -->|launches and drives browser| WebKitBin
```

Sources: [packages/playwright-core/browsers.json:1-51](), [packages/playwright-core/src/server/registry/index.ts:47-113]()


## Browser Version Registry

Playwright maintains an authoritative manifest file, `browsers.json`, that lists supported browsers along with their versioning and installation metadata. This manifest governs which browsers Playwright installs and supports across platforms.

### Example Entries from `browsers.json`

| Browser Name            | Revision | Browser Version | Title                 | Install By Default |
|------------------------|----------|-----------------|-----------------------|--------------------|
| `chromium`             | 1249     | 156.0.8078.12   | Chrome for Testing    | true               |
| `chromium-headless-shell` | 1249  | 156.0.8078.12   | Chrome Headless Shell | true               |
| `firefox`              | 1560     | 157.0           | Firefox               | true               |
| `webkit`               | 2376     | 27.2            | WebKit                | true               |
| `ffmpeg`               | 1013     | (video tools)   | FFmpeg                | true               |
| `winldd`               | 1007     | (debug tool)    | winldd                | false              |
| `android`              | 1001     | (platform tool) | android               | false              |

Some browsers like WebKit have platform-specific revision overrides, e.g. for macOS 14 or ARM64 Macs, reflecting different binary builds per platform.

Sources: [packages/playwright-core/browsers.json:3-51]()


## Device Emulation

Playwright supports emulating various desktop and mobile devices by using predefined device descriptors. These profiles specify viewport sizes, user-agent strings, device scale factors, input types (touch support), and the default browser engine to use for the device profile.

These device descriptors live in the JSON file `deviceDescriptorsSource.json` and are consumed by `BrowserContext` implementations to create consistent emulation environments aligned with real devices.

### Device Emulation Flow

```mermaid
graph LR
    DeviceConfig["deviceDescriptorsSource.json"] --> DeviceDescriptor["DeviceDescriptor JSON Object"]
    DeviceDescriptor -->|configures| BrowserContext["BrowserContext Implementation"]
    BrowserContext -->|sets viewport, userAgent, input properties| BrowserInstance["Browser Binary"]
```

Sources: [packages/isomorphic/deviceDescriptorsSource.json:1-12]()


## Browser Installation and Registry

Playwright includes a centralized `Registry` class responsible for managing the lifecycle of browser binaries. This class:

- Detects current platform (Linux, Windows, Mac - Intel or ARM64) and locates browser executables accordingly.

- Downloads missing or updated browser binaries from Playwright's CDN mirror system, with fallback URLs for high availability.

- Verifies downloaded binaries for integrity and manages uninstallations.

- Supports asynchronous, out-of-process downloads to maintain responsiveness of the main process.

- Manages installation of OS-native system dependencies required by supported browsers using the `install-deps` command. This maps OS package manager dependencies (e.g., apt, yum) to specific browser engines and ensures environments are ready for browser execution.

This system enables automatic browser binary management across diverse environments such as CI pipelines, developer machines, and containers.

For full technical details on the `Registry` class and installation process, see [Browser Installation and Registry](#2.2).

Sources: [packages/playwright-core/src/server/registry/index.ts:47-113](), [packages/playwright-core/src/cli/program.ts:110-111](), [packages/playwright-core/src/server/registry/nativeDeps.ts:21-148]()


## Browser Patching System

Playwright requires special patches to Firefox and WebKit binaries to expose advanced automation control that standard browsers do not offer.

### Firefox — Juggler Patch

A custom Firefox build is shipped with Playwright including the **Juggler** automation component. This structural patch involves:

- Modifications to Firefox preferences (in `playwright.cfg`) enabling automation-related settings.

- Addition of protocol handlers defined in files like `BrowserHandler.js` and `PageHandler.js` to transform Juggler protocol commands into Firefox internal operations.

This XPCOM-based approach is crucial to provide fine-grained browser automation beyond the capabilities of the default Marionette protocol.

### WebKit — Playwright Embedder

Playwright distributes a specialized WebKit build patched with embedded Playwright protocol extensions. These patches:

- Extend the WebKit Inspector protocol with custom domains such as `Dialog`, `Emulation`, `Input`, and a `Playwright` domain.

- Allow Playwright to intercept dialogs, override device metrics, simulate input events, and control browser internals with higher precision.

The patch applies both at the level of the embedder and the protocol, requiring modifications in WebKit's build and runtime environment.

For detailed descriptions and patch implementation details, see the [Browser Patching System](#2.3).

Sources: [browser_patches/firefox/preferences/playwright.cfg:1-10](), [browser_patches/firefox/juggler/protocol/BrowserHandler.js:1-20](), [browser_patches/firefox/juggler/protocol/PageHandler.js:1-20](), [browser_patches/webkit/patches/bootstrap.diff:9-24]()


## Protocol Definitions

Playwright uses auto-generated TypeScript protocol definition files to precisely describe each browser engine's automation API surface. These files provide type safety and serve as documentation for the supported commands and events.

| Browser Engine | Protocol File                           |
|----------------|---------------------------------------|
| Chromium       | `src/server/chromium/protocol.d.ts`   |
| Firefox       | `src/server/firefox/protocol.d.ts`     |
| WebKit        | `src/server/webkit/protocol.d.ts`      |
| Shared Types  | `types/protocol.d.ts`                   |

These definitions cover accessibility nodes, input events, page lifecycle methods, and browser-specific command sets tailored to each engine.

Sources: [packages/playwright-core/src/server/chromium/protocol.d.ts:1-10](), [packages/playwright-core/src/server/firefox/protocol.d.ts:1-10](), [packages/playwright-core/src/server/webkit/protocol.d.ts:1-14](), [packages/playwright-core/types/protocol.d.ts:1-12]()


---

By integrating these layers—browser binary management, device emulation, patched automation protocols, and engine-specific implementations—Playwright provides a unified, cross-browser automation framework capable of supporting modern web testing and scripting needs.

For deeper technical insight, please explore the linked child pages dedicated to each subsystem.

---

# Page: Browser Configuration and Protocols

# Browser Configuration and Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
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
- [tests/library/modernizr.spec.ts](tests/library/modernizr.spec.ts)
- [utils/build/utilsBundleMapping.js](utils/build/utilsBundleMapping.js)
- [utils/protocol-types-generator/index.js](utils/protocol-types-generator/index.js)

</details>



This document describes the browser configuration system and protocol definitions in Playwright. It covers how Playwright specifies supported browser versions (`browsers.json`), defines device emulation profiles (`deviceDescriptorsSource.json`), and maintains the TypeScript protocol definition files that describe each browser engine's automation API surface.

## Browser Registry (`browsers.json`)

The `browsers.json` file is the authoritative source for browser versions, revisions, and installation metadata. It is used internally by Playwright's `Registry` class to manage downloading, verifying, and installing browser binaries across different platforms.

### Structure and Key Fields

`browsers.json` is a JSON object containing a `browsers` array. Each element in the array is an object that defines the metadata for a browser or related tooling.

| Field                | Type                        | Description                                                                                             |
|----------------------|-----------------------------|-------------------------------------------------------------------------------------------------------|
| `name`               | `string`                    | Unique identifier of the browser or tool, e.g., `"chromium"`, `"firefox"`, `"webkit"`.                   |
| `revision`           | `string`                    | The build revision number used to download the browser binary.                                         |
| `browserVersion`      | `string`                    | Human-readable version string reported for the browser engine.                                         |
| `installByDefault`    | `boolean`                   | Whether the browser is installed by default when running `npx playwright install`.                      |
| `revisionOverrides`   | `Record<string, string>`    | Platform-specific revision overrides to address compatibility differences on various OS/architectures. |
| `title`              | `string`                    | User-friendly display name for the browser.                                                           |

#### Example Entry

```json
{
  "name": "chromium",
  "revision": "1249",
  "installByDefault": true,
  "browserVersion": "156.0.8078.12",
  "title": "Chrome for Testing"
}
```

### Supported Browsers and Tools

The file contains entries for:

- **Chromium:**  
  - `"chromium"`: Standard Chrome for Testing browser.  
  - `"chromium-headless-shell"`: Headless Chromium shell with the same revision.  
- **Firefox:**  
  - `"firefox"`: Standard Firefox browser.  
- **WebKit:**  
  - `"webkit"`: WebKit browser with revision overrides for different macOS variants (e.g., `"mac14"`, `"mac14-arm64"`).  
- **Others:**  
  - `"ffmpeg"`: The FFmpeg tool used for recording and video encoding.  
  - `"winldd"`: A Windows dependency checker tool (`installByDefault: false`).  
  - `"android"`: Android instrumentation support (`installByDefault: false`).  

### Usage and Data Flow

Internally, the Playwright `Registry` class reads `browsers.json` to determine which browsers to download and install, based on platform and user options. It uses the `name`, `revision`, and `installByDefault` flags to drive installation logic and to maintain version consistency.

```mermaid
graph TD
    browsers_json["browsers.json (packages/playwright-core/browsers.json)"]
    RegistryClass["Registry Class<br/>(src/server/registry.ts)"]
    ExecutableObject["Executable Object<br/>- name<br/>- revision<br/>- installByDefault"]

    browsers_json -->|Parses JSON| RegistryClass
    RegistryClass -->|Creates instances for each browser| ExecutableObject
```

Sources: [packages/playwright-core/browsers.json:1-51]()

---

## Device Descriptors (Device Emulation Profiles)

Playwright provides emulation of numerous real-world devices through device descriptor profiles. These profiles capture device-specific user agent strings, viewport sizes, pixel densities, and other parameters that allow the browser contexts to simulate these devices.

### Location and Format

Device descriptors are stored in the `packages/isomorphic/deviceDescriptorsSource.json` file as a JSON object. Each key is a device name string mapping to its profile properties.

### Key Descriptor Properties

| Property            | Description                                                                                                           |
|---------------------|-----------------------------------------------------------------------------------------------------------------------|
| `userAgent`         | The user agent string that the device reports to websites.                                                             |
| `viewport`          | Object specifying viewport dimensions `{ width: number, height: number }`.                                             |
| `deviceScaleFactor` | The device pixel ratio (e.g., `2` for Retina displays).                                                                |
| `isMobile`          | Boolean indicating if the device is mobile (affects touch behaviors and viewport meta tag handling).                   |
| `hasTouch`          | Boolean indicating whether touch event support is enabled in the emulated context.                                     |
| `defaultBrowserType`| The default Playwright browser engine for this device (`chromium`, `webkit`, `firefox`).                                |

#### Example Device Profile excerpt (Galaxy S24)

```json
"Galaxy S24": {
  "userAgent": "Mozilla/5.0 (Linux; Android 14; SM-S921U) AppleWebKit/537.36 ... Mobile Safari/537.36",
  "viewport": { "width": 360, "height": 780 },
  "deviceScaleFactor": 3,
  "isMobile": true,
  "hasTouch": true,
  "defaultBrowserType": "chromium"
}
```

### Usage Example

When creating a new browser context, Playwright can accept the device descriptor by spreading the properties into the context options:

```typescript
import { devices } from '@playwright/test';

const iPhone13 = devices['iPhone 13'];

const context = await browser.newContext({
  ...iPhone13,
});
```

This configures viewport size, user agent, touch support, and other characteristics automatically.

### Emulation Configuration Mapping

```mermaid
graph LR
    DD["deviceDescriptorsSource.json"]
    iPhone13["'iPhone 13'"]
    GalaxyS24["'Galaxy S24'"]

    iPhone13 --> userAgentUA["userAgent"]
    iPhone13 --> viewportSize["viewport"]
    iPhone13 --> deviceScale["deviceScaleFactor"]
    iPhone13 --> isMobileFlag["isMobile"]
    iPhone13 --> hasTouchFlag["hasTouch"]
    iPhone13 --> defaultBrowser["defaultBrowserType"]

    GalaxyS24 --> userAgentUA
    GalaxyS24 --> viewportSize
    GalaxyS24 --> deviceScale
    GalaxyS24 --> isMobileFlag
    GalaxyS24 --> hasTouchFlag
    GalaxyS24 --> defaultBrowser
```

Sources: [packages/isomorphic/deviceDescriptorsSource.json]()

---

## Automation Protocol Definitions (TypeScript)

Playwright translates automation commands into browser-specific protocol messages. Each supported browser engine exposes automation APIs through distinct protocols. Playwright maintains precise TypeScript type definitions to describe these protocols, enabling type-safe message creation and comprehensive code completion within the codebase.

### TypeScript Protocol Files and Browser Engines

| Browser Engine | Protocol Description                       | Location                                      | Notes                                                    |
|----------------|------------------------------------------|-----------------------------------------------|----------------------------------------------------------|
| Chromium       | Chrome DevTools Protocol (CDP)            | `src/server/chromium/protocol.d.ts`           | Defines commands, events, and types for Chromium CDP.    |
| Firefox        | Juggler Protocol                          | `src/server/firefox/protocol.d.ts`             | Mozilla-specific automation domain definitions.          |
| WebKit         | WebKit Inspector Protocol                 | `src/server/webkit/protocol.d.ts`              | Includes domains like Animation, DOM, Audit, etc.        |
| WebDriver BiDi | WebDriver BiDi protocol (W3C compliant)  | `src/server/bidi/` (e.g., `bidiBrowser.ts`)    | Implements bi-directional WebDriver protocol support.    |
| Common         | Shared protocol types                      | `types/protocol.d.ts`                           | Defines common/reusable types like Accessibility etc.    |

### Example: WebKit Protocol Domain Structure

A sample snippet from the WebKit protocol TypeScript file declares the `Animation` domain with types and commands:

```typescript
export namespace Protocol {
  export namespace Animation {
    export type AnimationId = string;
    export type AnimationState = "ready" | "delayed" | "active" | "canceled" | "done";

    export interface Effect {
      startDelay?: number;
      endDelay?: number;
      iterationCount?: number;  // -1 for Infinity
      timingFunction?: string;
      playbackDirection?: PlaybackDirection;
      fillMode?: FillMode;
      keyframes?: Keyframe[];
    }

    export type requestEffectParameters = { animationId: AnimationId };
    export type requestEffectReturnValue = { effect?: Effect };
  }
}
```

These definitions strictly type the protocol commands, their parameters, events, and return values, helping maintain protocol correctness.

### Protocol Communication Flow

Below is a simplified mermaid diagram illustrating how Playwright's client API interacts with browser automation servers using the WebDriver BiDi protocol as an example:

```mermaid
graph TD
    ClientAPI["BrowserType.launch (src/server/browserType.ts)"]
    BidiBrowser["BidiBrowser.connect (src/server/bidi/bidiBrowser.ts)"]
    BidiSession["BidiSession (src/server/bidi/bidiConnection.ts)"]
    BrowserBinary["Browser Binary (e.g., Chromium)"]

    ClientAPI -->|calls connect| BidiBrowser
    BidiBrowser -->|creates session| BidiSession
    BidiSession -->|sends 'session.new' command| BrowserBinary
    BidiSession -->|subscribes to events| BrowserBinary
    BrowserBinary -->|emits events| BidiSession
    BidiSession -->|dispatches events to| BidiBrowser
```

- `BidiBrowser` manages high-level state and browser context associations.
- `BidiSession` handles low-level message transport, event dispatch, and command routing.
- The browser binary executes and responds to protocol commands/events.

### Protocol File Generation

All TypeScript protocol files are generated programmatically from raw protocol descriptions provided by the browsers or defined in JSON specs. This is done by a utility script in `/utils/protocol-types-generator/index.js`. It fetches protocol JSON (e.g., CDP JSON from Chromium, or bundled Juggler protocol), parses it, and outputs the strongly typed `.d.ts` files.

Sources:

- [packages/playwright-core/src/server/chromium/protocol.d.ts:1-203]()
- [packages/playwright-core/src/server/firefox/protocol.d.ts:1-223]()
- [packages/playwright-core/src/server/webkit/protocol.d.ts:1-214]()
- [packages/playwright-core/types/protocol.d.ts:1-203]()
- [packages/playwright-core/src/server/bidi/bidiBrowser.ts:48-51]()  
- [packages/playwright-core/src/server/bidi/bidiBrowser.ts:70-76]()  
- [packages/playwright-core/src/server/bidi/bidiConnection.ts]()  
- [packages/playwright-core/src/server/bidi/bidiPage.ts:78-95]()  
- [utils/protocol-types-generator/index.js:8-170]()

---

## Summary Diagram: From Natural Language to Code Entities

This diagram bridges user-facing system names and concepts to their actual code artifacts and files.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
      NL_BrowserConfig["Browser Configuration"]
      NL_Emulation["Device Emulation"]
      NL_Protocols["Browser Automation Protocols"]
    end

    subgraph "Code Entities & Files"
      BrowsersJSON["browsers.json<br/>packages/playwright-core"]
      RegistryTS["Registry Class<br/>src/server/registry.ts"]
      DeviceDescriptorsJSON["deviceDescriptorsSource.json<br/>packages/isomorphic"]
      DevicesAPI["devices Property<br/>(@playwright/test)"]
      ProtocolCDP["Chromium Protocol Types<br/>src/server/chromium/protocol.d.ts"]
      ProtocolFF["Firefox Protocol Types<br/>src/server/firefox/protocol.d.ts"]
      ProtocolWK["WebKit Protocol Types<br/>src/server/webkit/protocol.d.ts"]
      ProtocolBiDi["BiDi Protocol Classes<br/>src/server/bidi"]
    end

    NL_BrowserConfig --> BrowsersJSON
    BrowsersJSON --> RegistryTS
    NL_Emulation --> DeviceDescriptorsJSON
    DeviceDescriptorsJSON --> DevicesAPI
    NL_Protocols --> ProtocolCDP
    NL_Protocols --> ProtocolFF
    NL_Protocols --> ProtocolWK
    NL_Protocols --> ProtocolBiDi
```

---

This page documents the static configuration of browsers, device emulation profiles, and the formal protocol schemas forming the language of browser automation within Playwright.

---

Sources:  
[packages/playwright-core/browsers.json:1-51]()  
[packages/isomorphic/deviceDescriptorsSource.json]()  
[packages/playwright-core/src/server/chromium/protocol.d.ts:1-203]()  
[packages/playwright-core/src/server/firefox/protocol.d.ts:1-223]()  
[packages/playwright-core/src/server/webkit/protocol.d.ts:1-214]()  
[packages/playwright-core/types/protocol.d.ts:1-203]()  
[packages/playwright-core/src/server/bidi/bidiBrowser.ts:48-51]()  
[packages/playwright-core/src/server/bidi/bidiBrowser.ts:70-76]()  
[packages/playwright-core/src/server/bidi/bidiConnection.ts]()  
[packages/playwright-core/src/server/bidi/bidiPage.ts:78-95]()  
[utils/protocol-types-generator/index.js:8-170]()

---

# Page: Browser Installation and Registry

# Browser Installation and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/playwright-core/src/cli/installActions.ts](packages/playwright-core/src/cli/installActions.ts)
- [packages/playwright-core/src/cli/program.ts](packages/playwright-core/src/cli/program.ts)
- [packages/playwright-core/src/server/registry/browserFetcher.ts](packages/playwright-core/src/server/registry/browserFetcher.ts)
- [packages/playwright-core/src/server/registry/index.ts](packages/playwright-core/src/server/registry/index.ts)
- [packages/playwright-core/src/server/registry/nativeDeps.ts](packages/playwright-core/src/server/registry/nativeDeps.ts)
- [packages/playwright-core/src/server/registry/oopDownloadBrowserMain.ts](packages/playwright-core/src/server/registry/oopDownloadBrowserMain.ts)
- [packages/utils/hostPlatform.ts](packages/utils/hostPlatform.ts)
- [tests/installation/concurrent-download.spec.ts](tests/installation/concurrent-download.spec.ts)
- [tests/installation/globalSetup.ts](tests/installation/globalSetup.ts)
- [tests/installation/npmTest.ts](tests/installation/npmTest.ts)
- [tests/installation/npx-global.spec.ts](tests/installation/npx-global.spec.ts)
- [tests/installation/playwright-cdn.spec.ts](tests/installation/playwright-cdn.spec.ts)
- [tests/installation/playwright-cli-install-should-work.spec.ts](tests/installation/playwright-cli-install-should-work.spec.ts)
- [tests/installation/playwright-packages-install-behavior.spec.ts](tests/installation/playwright-packages-install-behavior.spec.ts)
- [tests/installation/playwright-test-package-managers.spec.ts](tests/installation/playwright-test-package-managers.spec.ts)
- [tests/installation/playwright-test-plugin.spec.ts](tests/installation/playwright-test-plugin.spec.ts)
- [tests/installation/registry.ts](tests/installation/registry.ts)
- [tests/installation/skip-browser-download.spec.ts](tests/installation/skip-browser-download.spec.ts)
- [tests/installation/typescript-types.spec.ts](tests/installation/typescript-types.spec.ts)
- [tests/installation/validate-dependencies.spec.ts](tests/installation/validate-dependencies.spec.ts)

</details>





This page documents the browser binary management system in `playwright-core`: how browsers are located, downloaded from CDN mirrors, verified, uninstalled, and how system-level dependencies are installed. For configuration of supported browsers and protocol definitions that feed into this system, see [Browser Configuration and Protocols](#2.1). For details on Firefox and WebKit patches exposing automation APIs, see [Browser Patching System](#2.3).

---

## Overview

The browser registry subsystem resides primarily in `packages/playwright-core/src/server/registry/`. Its central class, `Registry`, manages browser lifecycle operations — reading `browsers.json`, creating executable descriptors per browser variant, downloading, verifying, and uninstalling browser binaries, and orchestrating installation of system dependencies.

The CLI commands `playwright install`, `playwright uninstall`, and `playwright install-deps` are thin wrappers around corresponding `Registry` methods, enabling user interaction with browser management.

---

## The Registry Class

The `Registry` class, defined in [packages/playwright-core/src/server/registry/index.ts:554-854](), encapsulates logic for managing browser binaries and related tooling. A singleton instance, `registry`, is exported from the same module [packages/playwright-core/src/server/registry/index.ts:856]().

### Construction and Data Flow

- The constructor accepts a `BrowsersJSON` object (loaded from `browsers.json`).
- It initializes platform detection via utility methods (`hostPlatform`, `shortPlatform`).
- Then it calls `_readDescriptors()` [packages/playwright-core/src/server/registry/index.ts:629-800]() which:
  - Iterates over each browser entry, processing platform-specific revision overrides.
  - Resolves the absolute installation directory, executable paths, download URLs from CDN mirrors.
  - Instantiates an `ExecutableImpl` object for each variant, collecting them in `_executables` array.

### Executable Interface

`Executable` describes a browser variant with the following key properties and methods ([definition lines 554-565]):

| Property / Method       | Type                      | Description                                                                                         |
|------------------------|---------------------------|-------------------------------------------------------------------------------------------------|
| `name`                 | `string`                  | Variant name, e.g. `chromium-headless-shell`                                                    |
| `browserName`          | `BrowserName \| undefined`| Base engine like `chromium`, `firefox`, or `webkit`                                             |
| `installType`          | `string`                  | Installation mode (`download-by-default`, `download-on-demand`, `install-script`, or `none`)    |
| `directory`            | `string \| undefined`     | Full path to extracted browser on disk                                                          |
| `revision`             | `string`                  | Pinned revision number from `browsers.json`                                                     |
| `browserVersion`       | `string`                  | Human-readable browser version string                                                           |
| `downloadURLs`         | `string[]`                | CDN URLs (mirrors) to try downloading from                                                      |
| `executablePathOrDie()`| `string`                  | Returns executable path or throws with install instructions                                     |
| `executablePath()`     | `string \| undefined`     | Returns executable path or undefined if missing                                                 |

This abstraction allows Playwright to manage each supported browser variant independently.

---
### Registry Class Key Methods (Simplified)
- `install(executables, options)`  
  Downloads and installs the given executables, optionally forcing re-download and performing garbage collection.
- `uninstall(all)`  
  Removes browser installations, optionally removing all browsers across installations.
- `installDeps(executables, dryRun)`  
  Installs necessary system dependencies for browsers, supports dry-run mode.
- `calculateDownloadTitle(executable)`  
  Produces user-friendly browser title for logs.
- `resolveBrowsers(...)`  
  Resolves browser CLI args into executable descriptors.

Sources: [packages/playwright-core/src/server/registry/index.ts:554-854](), [packages/playwright-core/src/server/registry/index.ts:856-890]()

---

## Browser Variants

Playwright manages multiple browser variants beyond the three core browsers (`chromium`, `firefox`, `webkit`). The registry tracks:

### Downloadable Variants (Managed by Playwright)

| Variant Name                  | Engine       | Default Install |
|------------------------------|--------------|-----------------|
| `chromium`                   | chromium     | Yes             |
| `chromium-headless-shell`    | chromium     | Yes             |
| `chromium-tip-of-tree`       | chromium     | No              |
| `chromium-tip-of-tree-headless-shell` | chromium | No             |
| `firefox`                   | firefox      | Yes             |
| `firefox-beta`              | firefox      | No              |
| `webkit`                    | webkit       | Yes             |
| `ffmpeg`                    | -            | Yes             |
| `winldd`                    | -            | Windows only    |

### System Channel Variants (Looked up by executable path, may have install scripts)

| Variant                    | Installation Type           |
|----------------------------|----------------------------|
| `chrome`, `chrome-beta`, `chrome-dev`, `chrome-canary` | `install-script` or `none` |
| `msedge`, `msedge-beta`, `msedge-dev`, `msedge-canary` | `install-script` or `none` |
| `moz-firefox`, `moz-firefox-beta`                      | `none`                     |

These variants allow Playwright to optionally run against system-installed browsers or different release channels beyond the bundled distributions.

Sources: [packages/playwright-core/src/server/registry/index.ts:61-126](), [packages/playwright-core/src/server/registry/index.ts:629-800]()

---

## Registry Directory Resolution

Playwright stores all installed browser binaries in a well-defined registry directory, resolved once at module load:

```mermaid
flowchart TD
    A["Check PLAYWRIGHT_BROWSERS_PATH environment variable"] --> B{"Value is '0'?"}
    B -- "Yes" --> C["Use .local-browsers folder\ninside playwright-core package"]
    B -- "No" --> D{"Value is set?"}
    D -- "Yes" --> E["Use the environment variable as directory"]
    D -- "No" --> F{"Detect platform"}
    F -- "linux" --> G["Use $XDG_CACHE_HOME or\n~/.cache/ms-playwright"]
    F -- "darwin" --> H["Use ~/Library/Caches/ms-playwright"]
    F -- "win32" --> I["Use %LOCALAPPDATA%/ms-playwright"]
    C --> J["Path resolved to absolute"]
    E --> J
    G --> J
    H --> J
    I --> J
    J --> K["registryDirectory"]
```

- The environment variable `PLAYWRIGHT_BROWSERS_PATH` allows overriding the default browser storage location.
- If set to the string `"0"`, Playwright stores browsers locally inside the package directory (`.local-browsers`).
- Otherwise, platform defaults are used (XDG_CACHE_HOME on Linux, Library Caches on macOS, LOCALAPPDATA on Windows).

Sources: [packages/playwright-core/src/server/registry/index.ts:455-485]()

---

## CDN Mirror System

Playwright downloads browser binaries from a set of three CDN mirrors defined by the constant `PLAYWRIGHT_CDN_MIRRORS`:

| Mirror Priority | URL                                                                            |
|-----------------|--------------------------------------------------------------------------------|
| Primary         | `https://cdn.playwright.dev/dbazure/download/playwright` (Microsoft ESRP CDN)  |
| Fallback        | `https://playwright.download.prss.microsoft.com/dbazure/download/playwright` (Direct ESRP mirror) |
| Direct          | `https://cdn.playwright.dev` (Public storage bucket)                          |

During browser download, Playwright attempts to fetch from mirrors in a rotating fashion, retrying up to 5 times [packages/playwright-core/src/server/registry/browserFetcher.ts:50-51](). Upon a failed attempt, the partial zip and extraction folders are cleaned up before the next try [packages/playwright-core/src/server/registry/browserFetcher.ts:60-63]().

Notably, Chrome-based browsers employ a Chrome for Testing (CfT) URL prefix via the helper `cftUrl()` that resolves the download path under `https://cdn.playwright.dev/builds/cft/...` [packages/playwright-core/src/server/registry/index.ts:117-142]().

### CDN Override & Timeout Environment Variables

- `PLAYWRIGHT_DOWNLOAD_HOST` can override the entire CDN prefix URL.
- `PLAYWRIGHT_DOWNLOAD_CONNECTION_TIMEOUT` (milliseconds) controls the socket idle timeout during download.

These are respected during download requests [packages/playwright-core/src/server/registry/index.ts:466-469]().

Sources: [packages/playwright-core/src/server/registry/index.ts:44-62](), [packages/playwright-core/src/server/registry/index.ts:117-453](), [packages/playwright-core/src/server/registry/browserFetcher.ts:50-68]()

---

## Download Flow and Out-of-Process Mechanism

The browser download workflow is implemented primarily in `browserFetcher.ts` and `oopDownloadBrowserMain.ts`. The key steps are:

```mermaid
sequenceDiagram
    participant CLI as "playwright install CLI"
    participant REG as "Registry.install()"
    participant BF as "downloadBrowserWithProgressBar()"
    participant OOP as "Out-Of-Process Downloader\n(oopBrowserDownload.js fork)"
    participant CDN as "CDN Mirror Servers"
    participant DISK as "Local Disk"

    CLI->>REG: install(executables, options)
    REG->>BF: downloadBrowserWithProgressBar(title, dir, etc.)
    BF->>DISK: Check INSTALLATION_COMPLETE marker; skip if present and not forced
    alt Need to download
        BF->>DISK: Create unique temp directory
        loop Up to 5 attempts
            BF->>OOP: fork child, send download params
            OOP->>CDN: HTTP GET browser zip archive
            CDN-->>OOP: Response stream
            OOP-->>BF: Send progress messages via IPC
            OOP->>DISK: Write zip, extract archive
            OOP->>DISK: Set executable permissions
            OOP->>DISK: Write INSTALLATION_COMPLETE marker file
            OOP-->>BF: Exit with code 0 on success
            BF-->>REG: success
        end
        BF->>DISK: Remove temp directory
    else Already installed
        DISK-->>BF: Skip download
    end
```

### Out-of-Process Download Rationale

Node.js has a known bug where an uncaught exception in the download process can cause the process to exit with code 0 (success) falsely. To work around this, the actual download, extraction, and marker file creation happen in a child process forked by Playwright, communicating via IPC [packages/playwright-core/src/server/registry/browserFetcher.ts:80-84]().

On child exit, the parent process verifies the presence of the `INSTALLATION_COMPLETE` marker file to ascertain success [packages/playwright-core/src/server/registry/browserFetcher.ts:100-103]().

### The INSTALLATION_COMPLETE Marker

This is an empty file written atomically after a successful download and extraction to signal the browser directory is fully installed and ready for use [packages/playwright-core/src/server/registry/oopDownloadBrowserMain.ts:45-47](), [packages/playwright-core/src/server/registry/oopDownloadBrowserMain.ts:125-129]().

Sources: [packages/playwright-core/src/server/registry/browserFetcher.ts:35-78](), [packages/playwright-core/src/server/registry/browserFetcher.ts:85-123](), [packages/playwright-core/src/server/registry/oopDownloadBrowserMain.ts:43-47](), [packages/playwright-core/src/server/registry/oopDownloadBrowserMain.ts:117-130]()

---

## Platform Detection and Executable Paths

To correctly locate browser executables after extraction, Playwright uses two key mappings:

- **EXECUTABLE_PATHS** — A dictionary keyed by browser variant and `shortPlatform` (e.g., `linux-x64`, `mac-arm64`) that provides the relative path to the executable inside the browser directory [packages/playwright-core/src/server/registry/index.ts:64-129]().
- **DOWNLOAD_PATHS** — Maps browser variant and `hostPlatform` (e.g., `ubuntu22.04-x64`) to the relative path of the zip archive on the CDN [packages/playwright-core/src/server/registry/index.ts:129-453]().

The `Registry` class combines these with its `registryDirectory` setting to resolve:

- The absolute browser installation directory.
- The full path to the browser executable.
- The URLs to attempt for downloading the browser zip file.

These mappings are key during installation lookup, and they enable platform-specific tailored downloads and resolution.

```mermaid
flowchart LR
    BJSON["browsers.json"] -->|"_readDescriptors() processes"| DESC["BrowsersJSONDescriptor\n{name, revision, dir, ...}"]
    HP["hostPlatform\n(e.g., ubuntu22.04-x64)"] --> DPATHS["DOWNLOAD_PATHS\n[browser][hostPlatform]"]
    SP["shortPlatform\n(e.g., linux-x64)"] --> EPATHS["EXECUTABLE_PATHS\n[browser][shortPlatform]"]
    DESC --> REG["Registry._executables[]\n(ExecutableImpl)"]
    DPATHS --> REG
    EPATHS --> REG
    REGDIR["registryDirectory setting"] --> DESC
```

Sources: [packages/playwright-core/src/server/registry/index.ts:525-548](), [packages/playwright-core/src/server/registry/index.ts:578-626]()

---

## System Dependency Installation (`install-deps`)

Running browsers requires certain system-level dependencies. Playwright provides an `install-deps` command (`playwright install-deps`), and a `--with-deps` flag to install these dependencies automatically.

### Linux Dependencies

Linux dependencies are mapped in the static JSON-like object `deps` in [packages/playwright-core/src/server/registry/nativeDeps.ts:21-215]().

- Each supported Linux platform lists packages required for `chromium`, `firefox`, `webkit`, and common `tools`.
- The installation function `installDependenciesLinux()` [packages/playwright-core/src/server/registry/dependencies.ts:92-124]():
  - Consults `deps` for the current `hostPlatform`.
  - Aggregates packages for requested browsers.
  - Runs `apt-get update` and `apt-get install -y` with deduplicated package lists.

Validation logic runs simulated installation via `apt-get install -s` to detect missing dependencies [packages/playwright-core/src/server/registry/dependencies.ts:126-140]().

### Windows Dependencies

Windows dependency installation [`installDependenciesWindows()`]([packages/playwright-core/src/server/registry/dependencies.ts:78-90]()) involves:

- For Chromium, running a bundled PowerShell script `install_media_pack.ps1` in `bin/`.
- Validation checks for installed media packs and necessary system libraries.

### Summary

| Platform | Implementation             | Dependency Source              |
|----------|----------------------------|-------------------------------|
| Linux    | Runs APT commands           | `nativeDeps.ts` static mapping |
| Windows  | Runs PowerShell script      | `nativeDeps.ts` mappings       |
| macOS    | Typically no extra deps installed explicitly | N/A                   |

Sources: [packages/playwright-core/src/server/registry/dependencies.ts:78-274](), [packages/playwright-core/src/server/registry/nativeDeps.ts:21-215]()

---

## CLI Commands and Integration

The user-facing CLI integrates with the `Registry` class for browser management in `packages/playwright-core/src/cli/program.ts`.

| CLI Command                  | Registry Method                    | Key Options / Description                                                    |
|-----------------------------|----------------------------------|------------------------------------------------------------------------------|
| `playwright install [browser...]` | `registry.install()`               | `--with-deps` for system deps, `--force` reinstall, `--dry-run`, `--only-shell`, `--no-shell` flags |
| `playwright uninstall [--all]` | `registry.uninstall()`              | `--all` removes all Playwright browsers on system                            |
| `playwright install-deps [browser...]` | `registry.installDeps()`            | installs OS packages for specified browsers, supports `--dry-run`            |

Browser argument resolution uses `registry.resolveBrowsers()` which maps CLI arguments to internal `Executable` instances including auxiliary variants [packages/playwright-core/src/server/registry/index.ts:802-819](). The `shell` option toggles inclusion of `chromium-headless-shell`.

Sources: [packages/playwright-core/src/server/registry/index.ts:802-819](), [packages/playwright-core/src/cli/program.ts:75-130]()

---

## Environment Variables Affecting Installation

| Variable                      | Effect                              | Details                                                                                  |
|-------------------------------|-----------------------------------|------------------------------------------------------------------------------------------|
| `PLAYWRIGHT_BROWSERS_PATH`     | Overrides browser installation directory | `0` means local `.local-browsers` inside package [packages/playwright-core/src/server/registry/index.ts:457-460]() |
| `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` | Skip all browser downloads            | Set to `1` to skip browser downloading completely [packages/playwright-core/src/server/registry/index.ts:464]()  |
| `PLAYWRIGHT_DOWNLOAD_HOST`     | Overrides the CDN base URL          | Used to fully replace CDN mirrors [packages/playwright-core/src/server/registry/index.ts:466]()                |
| `PLAYWRIGHT_DOWNLOAD_CONNECTION_TIMEOUT` | Socket idle timeout in ms for downloads | Controls download socket timeout [packages/playwright-core/src/server/registry/index.ts:468]()                 |

These environment variables allow users and developers to customize browser download location, skip downloads, or redirect download sources.

Sources: [packages/playwright-core/src/server/registry/index.ts:455-485](), [packages/playwright-core/src/server/registry/browserFetcher.ts:50-68]()

---

## Key Relationships Summary

Below is a high-level mapping of core system components involved in browser installation and registry management:

```mermaid
flowchart TD
    BJSON["browsers.json\n(version & revision table)"] -->|"_readDescriptors()"| RD["BrowsersJSONDescriptor Instances"]
    RD --> REG["Registry Singleton\n(packages/playwright-core/src/server/registry/index.ts)"]
    REG -->|"Creates"| EXE["ExecutableImpl Instances\n(one per variant)"]
    EXE -->|"Downloads via"| BF["downloadBrowserWithProgressBar()\n(packages/playwright-core/src/server/registry/browserFetcher.ts)"]
    BF -->|"Forks"| OOP["oopBrowserDownload.js child process\n(packages/playwright-core/src/server/registry/oopDownloadBrowserMain.ts)"]
    OOP -->|"Writes"| MARKER["INSTALLATION_COMPLETE Marker File"]
    OOP -->|"Downloads from"| CDN["CDN Mirrors\n(PLAYWRIGHT_CDN_MIRRORS)"]
    REG -->|"Installs dependencies via"| DEP["dependencies.ts / nativeDeps.ts"]
    DEP -->|"Reads package lists"| NDEP["nativeDeps.ts deps object"]
```

This diagram captures the core browser binary lifecycle from reading configuration, spawning downloads out-of-process, to dependency installation.

Sources: [packages/playwright-core/src/server/registry/index.ts](), [packages/playwright-core/src/server/registry/browserFetcher.ts](), [packages/playwright-core/src/server/registry/oopDownloadBrowserMain.ts](), [packages/playwright-core/src/server/registry/dependencies.ts](), [packages/playwright-core/src/server/registry/nativeDeps.ts]()

---

This completes the detailed technical description of Playwright's browser installation and registry system, including the core `Registry` class, CDN mirror download mechanism, out-of-process download strategy, platform-based executable resolution, and system dependency management.

---

# Page: Browser Patching System

# Browser Patching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser_patches/firefox/UPSTREAM_CONFIG.sh](browser_patches/firefox/UPSTREAM_CONFIG.sh)
- [browser_patches/firefox/juggler/NetworkObserver.js](browser_patches/firefox/juggler/NetworkObserver.js)
- [browser_patches/firefox/juggler/TargetRegistry.js](browser_patches/firefox/juggler/TargetRegistry.js)
- [browser_patches/firefox/juggler/components/Juggler.js](browser_patches/firefox/juggler/components/Juggler.js)
- [browser_patches/firefox/juggler/content/FrameTree.js](browser_patches/firefox/juggler/content/FrameTree.js)
- [browser_patches/firefox/juggler/content/PageAgent.js](browser_patches/firefox/juggler/content/PageAgent.js)
- [browser_patches/firefox/juggler/content/Runtime.js](browser_patches/firefox/juggler/content/Runtime.js)
- [browser_patches/firefox/juggler/content/WorkerMain.js](browser_patches/firefox/juggler/content/WorkerMain.js)
- [browser_patches/firefox/juggler/content/main.js](browser_patches/firefox/juggler/content/main.js)
- [browser_patches/firefox/juggler/protocol/BrowserHandler.js](browser_patches/firefox/juggler/protocol/BrowserHandler.js)
- [browser_patches/firefox/juggler/protocol/PageHandler.js](browser_patches/firefox/juggler/protocol/PageHandler.js)
- [browser_patches/firefox/juggler/protocol/Protocol.js](browser_patches/firefox/juggler/protocol/Protocol.js)
- [browser_patches/firefox/patches/bootstrap.diff](browser_patches/firefox/patches/bootstrap.diff)
- [browser_patches/firefox/preferences/playwright.cfg](browser_patches/firefox/preferences/playwright.cfg)
- [browser_patches/webkit/UPSTREAM_CONFIG.sh](browser_patches/webkit/UPSTREAM_CONFIG.sh)
- [browser_patches/webkit/patches/bootstrap.diff](browser_patches/webkit/patches/bootstrap.diff)

</details>



This page describes how Playwright modifies Firefox and WebKit to expose automation capabilities that are absent from their stock, unmodified builds. The modifications live under `browser_patches/firefox/` and `browser_patches/webkit/` in the repository root.

For information about how patched browser binaries are versioned and downloaded at runtime, see [Browser Installation and Registry (2.2)](). For information about the TypeScript protocol types that model the resulting automation surface, see [Browser Configuration and Protocols (2.1)]().

---

## Why Patching Is Necessary

Chromium exposes the [Chrome DevTools Protocol (CDP)](https://chromedevtools.github.io/devtools-protocol/) natively, so Playwright can automate it without modifying any browser code. Firefox and WebKit do not expose equivalent automation protocols out of the box. Playwright ships custom builds of both that include embedded protocol servers.

---

## Repository Layout

```
browser_patches/
├── firefox/
│   ├── UPSTREAM_CONFIG.sh          # base commit (mozilla-firefox/firefox)
│   ├── patches/
│   │   └── bootstrap.diff          # C++/IDL patches to Firefox itself
│   ├── preferences/
│   │   └── playwright.cfg          # runtime preferences injected at startup
│   └── juggler/                    # the Juggler automation layer (JS)
│       ├── components/
│       │   └── Juggler.js          # XPCOM entry point
│       ├── content/
│       │   ├── main.js             # content-process initializer
│       │   └── PageAgent.js        # in-page automation agent
│       ├── NetworkObserver.js      # network interception
│       ├── TargetRegistry.js       # target/context lifecycle
│       └── protocol/
│           ├── Protocol.js         # Juggler protocol type definitions
│           ├── BrowserHandler.js   # browser-domain command handler
│           └── PageHandler.js      # page-domain command handler
└── webkit/
    ├── UPSTREAM_CONFIG.sh          # base commit (WebKit/WebKit)
    ├── patches/
    │   └── bootstrap.diff          # C++ patches to JavaScriptCore/WebKit
    └── embedder/
        └── Playwright/
            └── mac/
                ├── AppDelegate.m           # macOS app entry point
                └── BrowserWindowController.m
```

Sources: [browser_patches/firefox/patches/bootstrap.diff:1-161](), [browser_patches/webkit/patches/bootstrap.diff:1-135]()

---

## Firefox: The Juggler System

Juggler is an automation layer integrated into Playwright’s Firefox builds providing a bidirectional automation protocol over OS pipes.

### C++ and IDL Patches (`bootstrap.diff`)

The main Firefox patch file modifies browser internals to support automation:

- Extends `BrowsingContext` with new fields such as `PrefersContrastOverride`. Changes trigger repaint or layout updates dynamically to reflect media queries ([browser_patches/firefox/patches/bootstrap.diff:110-161]()).
- Patches the Windows launcher (`LauncherProcessWin.cpp`) to inherit handles for the `--juggler-pipe` based IPC channels, enabling protocol communication ([browser_patches/firefox/patches/bootstrap.diff:1-29]()).
- Registers the Juggler XPCOM component and additional resources in package manifests and allows certain file duplicates required for the patch ([browser_patches/firefox/patches/bootstrap.diff:33-60]()).

### Firefox Preferences (`playwright.cfg`)

Injected preferences at Firefox startup optimize the browser for automation:

| Category             | Notable Preferences                                | Description                                                               |
|----------------------|---------------------------------------------------|---------------------------------------------------------------------------|
| Input event handling  | `dom.input_events.security.minNumTicks=0`        | Reduces security restrictions on input timestamps                         |
| Frame & process model | `dom.ipc.processCount=60000`                       | Maximizes content processes for strict page isolation                     |
| Back-forward cache    | `fission.bfcacheInParent=false`                    | Disables BFCache in parent to avoid caching issues                        |
| Cookie/storage        | `network.cookie.cookieBehavior=4`, `permissions.isolateBy.userContext=true` | Prevents third-party cookie issues and isolates permissions               |
| File uploads          | `dom.file.createInChild=true`                       | Allows file creation in content processes                                 |
| User & UI behavior    | `focusmanager.testmode=true`, `browser.tabs.warnOnClose=false` | Ensures focused state and suppresses warning dialogs                     |
| Telemetry/Security   | `datareporting.policy.dataSubmissionEnabled=false`, `security.enterprise_roots.enabled=true` | Disables telemetry, enable enterprise roots                              |

These settings collectively create a stable environment for remote automation ([browser_patches/firefox/preferences/playwright.cfg:1-162]()).

### Juggler Protocol (`Protocol.js`)

The Juggler protocol defines JSON-RPC style command and event schemas implemented in JS:

- **Browser domain commands** like `enable`, `createBrowserContext`, `newPage`, `close`, `setExtraHTTPHeaders`, `grantPermissions` control browser and context lifecycle ([browser_patches/firefox/juggler/protocol/Protocol.js:179-290]()).
- **Page domain events** in `PageHandler.js` track frame navigations, workers, network activity, console, dialog events, and input ([browser_patches/firefox/juggler/protocol/PageHandler.js:68-145]()).

This protocol forms the automation interface operated by Playwright clients on Firefox.

### TargetRegistry and PageTarget: Managing Page Lifecycle

The `TargetRegistry` JS class maintains lifecycle and context isolation for pages:

```mermaid
classDiagram
    class TargetRegistry {
        +_browserContextIdToBrowserContext Map
        +_browserToTarget Map
        +_browserIdToTarget Map
        +createBrowserContext(removeOnDetach)
        +newPage(browserContextId)
        +targets()
        +targetForBrowserId(browserId)
    }

    class BrowserContext {
        +browserContextId String
        +userContextId Number
        +extraHTTPHeaders
        +downloadOptions
        +grantPermissions(origin, permissions)
    }

    class PageTarget {
        +_targetId String
        +_linkedBrowser nsIElement
        +_browserContext BrowserContext
        +dispose()
        +updateViewportSize()
        +updateOverridesForBrowsingContext(bc)
    }

    class DownloadInterceptor {
        +interceptDownloadRequest(handler, request, bc, outFile)
        +onDownloadComplete(handler, canceled, errorName)
    }

    TargetRegistry "1" --> "*" BrowserContext : manages
    BrowserContext "1" --> "*" PageTarget : hosts
    TargetRegistry "1" --> "1" DownloadInterceptor : downloadInterceptor
```

- `TargetRegistry` maps Firefox internals like browser IDs to automation targets ([browser_patches/firefox/juggler/TargetRegistry.js:1-180]()).
- `DownloadInterceptor` hooks into Firefox download requests, relaying events to Playwright and enabling download management ([browser_patches/firefox/juggler/TargetRegistry.js:30-105]()).

### NetworkObserver: Request Interception and Response Buffering

Network interception in Firefox involves observing network requests at the nsITraceableChannel layer:

```mermaid
sequenceDiagram
    participant FFNet as "Firefox Network"
    participant NR as "NetworkRequest"
    participant PN as "PageNetwork"
    participant PW as "Playwright Server"

    FFNet->>NR: onStartRequest()
    NR->>PN: emit(Network.Request)
    PN-->>PW: Protocol Event Network.requestWillBeSent
    alt request interception enabled
        PW-->>PN: Protocol Command resumeInterceptedRequest
        PN->>NR: resume(url, method, headers, postData)
    end
    NR->>FFNet: _originalListener.onStartRequest()
```

- `PageNetwork` manages intercepted requests and response bodies with capped memory storage ([browser_patches/firefox/juggler/NetworkObserver.js:26-55, 48-75]()).
- `NetworkRequest` overrides headers, performs redirects, and listens to network phases throwing events to the automation backend ([browser_patches/firefox/juggler/NetworkObserver.js:160-175]()).

### Content Process Automation: `PageAgent` and `main.js`

The Firefox content process loads the Juggler automation hooks via `main.js`:

- Applies bridgeable settings such as geolocation, CSP bypass, JS disabling, and file chooser interception ([browser_patches/firefox/juggler/content/main.js:18-66]()).
- Creates a `FrameTree` for frame hierarchy tracking and binding injection ([browser_patches/firefox/juggler/content/main.js:56-65]()).
- Sets docShell flags to enforce focused state and disable BFCache ([browser_patches/firefox/juggler/content/main.js:53-55]()).
- Establishes a `SimpleChannel` for IPC between content and browser ([browser_patches/firefox/juggler/content/main.js:63-65]()).
- Instantiates `PageAgent`, a key class which reports page lifecycle, frame navigation, workers, runtime errors, console messages, input events, and WebSocket activity ([browser_patches/firefox/juggler/content/PageAgent.js:54-143]()).

---

## WebKit: Inspector Protocol Extensions

Playwright automates WebKit by embedding extensions into the WebKit Inspector Protocol with a custom embedder.

### Inspector Protocol Extensions (`bootstrap.diff`)

- Adds new protocol domains such as `Dialog`, `Emulation`, `Input`, `Playwright`, and `Screencast` to JavaScriptCore’s inspector protocol.
- Modifies build files to register these domains in `Source/JavaScriptCore/CMakeLists.txt` ([browser_patches/webkit/patches/bootstrap.diff:5-31]()).
- Patches `IdentifiersFactory` to prefix inspector IDs with the process ID for uniqueness in a multi-process environment ([browser_patches/webkit/patches/bootstrap.diff:97-115]()).

This infrastructure enables Playwright to utilize new inspector commands and events unavailable in unmodified WebKit builds.

### WebKit Embedder Application (macOS)

Playwright provides a minimal macOS application to host the patched WebKit environment:

- **`AppDelegate.m`** configures the WebKit process pool, user preferences, command-line flags like `--headless` and `--inspector-pipe` to enable remote debugging ([browser_patches/webkit/embedder/Playwright/mac/AppDelegate.m:82-131]()).
- **`BrowserWindowController.m`** manages `WKWebView` lifecycle, navigation delegates, dialog handling protocols, and integrates Playwright’s input and media emulation extensions ([browser_patches/webkit/embedder/Playwright/mac/BrowserWindowController.m:90-116]()).

Together, these form the embedding layer to run and automate the Playwright WebKit build.

---

## WebKit Automation in iOS Simulator (WebView)

Playwright automates iOS Safari WebView through WebKit Remote Debugging protocol:

- The `WVBrowser` class connects to iOS WebKit remote debugging proxy, maintaining multiple `WVPage` objects representing remote pages ([packages/playwright-core/src/server/webkit/webview/wvBrowser.ts:1-195]()).
- `WVPage` controls page domains and input event forwarding and manages emulation commands using extended `Page` and `Runtime` domains ([packages/playwright-core/src/server/webkit/webview/wvPage.ts:1-140]()).
- `WVSession` implements protocol session management for JSON-RPC commands over WebSocket ([packages/playwright-core/src/server/webkit/webview/wvConnection.ts:1-100]()).
- Request interception via `WVInterceptableRequest` and `WVRouteImpl` enables network modification ([packages/playwright-core/src/server/webkit/webview/wvInterceptableRequest.ts]()).

**Limitations:** iOS WebKit protocol lacks some emulation features (e.g., viewport resizing) supported in desktop WebKit ([tests/webview/expectations/webkit-webview-page.txt:10-15]()).

---

## Upstream Tracking

| Browser | Remote URL                           | Base Revision                           |
|---------|------------------------------------|---------------------------------------|
| Firefox | `https://github.com/mozilla-firefox/firefox` | `fdd757a2e09c9471cddf383e64e631e4ce178499` ([firefox/UPSTREAM_CONFIG.sh:1-3]()) |
| WebKit  | `https://github.com/WebKit/WebKit.git`        | `5b391e6d3b14d549908dad2c6695999291313f30` ([webkit/UPSTREAM_CONFIG.sh:1-3]()) |

---

# Diagrams bridging Natural Language to Code Entities

### Diagram 1: Firefox Juggler System - Natural Language to Code Entities

```mermaid
graph TD
  A[Playwright Client API]
  B[Juggler Protocol Client]
  C[Firefox Process]

  A -->|Uses| B
  B -->|Sends commands / receives events| C

  subgraph Firefox Juggler Layer
    D[TargetRegistry_JS_class]
    E[PageTarget_JS_class]
    F[NetworkObserver_JS_class]
    G[PageAgent_content-process_JS]
    H[Juggler_XPCOM_Component_(Juggler.js)]
  end

  C -->|Pipes| H
  H --> D
  D --> E
  E --> F
  C --> G

  style A fill:none,stroke:none
  style B fill:none,stroke:#333,stroke-width:1px
  style C fill:none,stroke:#333,stroke-width:1px
```

Sources:  
[browser_patches/firefox/juggler/TargetRegistry.js:1-180](),  
[browser_patches/firefox/juggler/NetworkObserver.js:1-186](),  
[browser_patches/firefox/juggler/content/PageAgent.js:54-143](),  
[browser_patches/firefox/juggler/components/Juggler.js:1-50]() (not shown)

---

### Diagram 2: WebKit Automation Stack - Natural Language to Code Entities

```mermaid
graph TD
  A[Playwright Client API]
  B[WebKit Inspector Protocol Extensions]
  C[Playwright WebKit Embedder (macOS App)]
  D[WebKit Inspector Server]
  E[WebKit Browser Engine]

  A -->|Uses extended protocol| B
  B -->|Communicates| D
  C --> D
  E --> D

  subgraph Playwright_WebKit_Patch
    F[patches/bootstrap.diff_(registers_protocol_domains)]
    G[IdentifiersFactory_class_in_JavaScriptCore]
  end

  C -->|Uses| F
  F --> G

  style A fill:none,stroke:none
  style B fill:none,stroke:#333,stroke-width:1px
  style C fill:none,stroke:#333,stroke-width:1px
  style D fill:none,stroke:#333,stroke-width:1px
  style E fill:none,stroke:#333,stroke-width:1px
```

Sources:  
[browser_patches/webkit/patches/bootstrap.diff:1-135](),  
[browser_patches/webkit/embedder/Playwright/mac/AppDelegate.m:82-131](),  
[browser_patches/webkit/embedder/Playwright/mac/BrowserWindowController.m:90-116]()

---

This concludes the detailed technical overview of Playwright’s browser patching system for Firefox and WebKit.

---

# Page: Browser Engine Implementations

# Browser Engine Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/isomorphic/urlMatch.ts](packages/isomorphic/urlMatch.ts)
- [packages/playwright-core/src/client/browser.ts](packages/playwright-core/src/client/browser.ts)
- [packages/playwright-core/src/client/browserType.ts](packages/playwright-core/src/client/browserType.ts)
- [packages/playwright-core/src/server/android/android.ts](packages/playwright-core/src/server/android/android.ts)
- [packages/playwright-core/src/server/bidi/DEPS.list](packages/playwright-core/src/server/bidi/DEPS.list)
- [packages/playwright-core/src/server/bidi/bidiBrowser.ts](packages/playwright-core/src/server/bidi/bidiBrowser.ts)
- [packages/playwright-core/src/server/bidi/bidiChromium.ts](packages/playwright-core/src/server/bidi/bidiChromium.ts)
- [packages/playwright-core/src/server/bidi/bidiExecutionContext.ts](packages/playwright-core/src/server/bidi/bidiExecutionContext.ts)
- [packages/playwright-core/src/server/bidi/bidiFirefox.ts](packages/playwright-core/src/server/bidi/bidiFirefox.ts)
- [packages/playwright-core/src/server/bidi/bidiPage.ts](packages/playwright-core/src/server/bidi/bidiPage.ts)
- [packages/playwright-core/src/server/bidi/third_party/bidiCommands.d.ts](packages/playwright-core/src/server/bidi/third_party/bidiCommands.d.ts)
- [packages/playwright-core/src/server/bidi/third_party/bidiKeyboard.ts](packages/playwright-core/src/server/bidi/third_party/bidiKeyboard.ts)
- [packages/playwright-core/src/server/bidi/third_party/bidiProtocol.ts](packages/playwright-core/src/server/bidi/third_party/bidiProtocol.ts)
- [packages/playwright-core/src/server/bidi/third_party/bidiProtocolCore.ts](packages/playwright-core/src/server/bidi/third_party/bidiProtocolCore.ts)
- [packages/playwright-core/src/server/bidi/third_party/bidiProtocolPermissions.ts](packages/playwright-core/src/server/bidi/third_party/bidiProtocolPermissions.ts)
- [packages/playwright-core/src/server/bidi/third_party/bidiSerializer.ts](packages/playwright-core/src/server/bidi/third_party/bidiSerializer.ts)
- [packages/playwright-core/src/server/bidi/third_party/firefoxPrefs.ts](packages/playwright-core/src/server/bidi/third_party/firefoxPrefs.ts)
- [packages/playwright-core/src/server/browser.ts](packages/playwright-core/src/server/browser.ts)
- [packages/playwright-core/src/server/browserType.ts](packages/playwright-core/src/server/browserType.ts)
- [packages/playwright-core/src/server/chromium/chromium.ts](packages/playwright-core/src/server/chromium/chromium.ts)
- [packages/playwright-core/src/server/chromium/chromiumSwitches.ts](packages/playwright-core/src/server/chromium/chromiumSwitches.ts)
- [packages/playwright-core/src/server/chromium/crBrowser.ts](packages/playwright-core/src/server/chromium/crBrowser.ts)
- [packages/playwright-core/src/server/chromium/crConnection.ts](packages/playwright-core/src/server/chromium/crConnection.ts)
- [packages/playwright-core/src/server/chromium/crCoverage.ts](packages/playwright-core/src/server/chromium/crCoverage.ts)
- [packages/playwright-core/src/server/chromium/crExecutionContext.ts](packages/playwright-core/src/server/chromium/crExecutionContext.ts)
- [packages/playwright-core/src/server/chromium/crPage.ts](packages/playwright-core/src/server/chromium/crPage.ts)
- [packages/playwright-core/src/server/firefox/ffBrowser.ts](packages/playwright-core/src/server/firefox/ffBrowser.ts)
- [packages/playwright-core/src/server/firefox/ffConnection.ts](packages/playwright-core/src/server/firefox/ffConnection.ts)
- [packages/playwright-core/src/server/firefox/ffExecutionContext.ts](packages/playwright-core/src/server/firefox/ffExecutionContext.ts)
- [packages/playwright-core/src/server/firefox/ffPage.ts](packages/playwright-core/src/server/firefox/ffPage.ts)
- [packages/playwright-core/src/server/firefox/firefox.ts](packages/playwright-core/src/server/firefox/firefox.ts)
- [packages/playwright-core/src/server/javascript.ts](packages/playwright-core/src/server/javascript.ts)
- [packages/playwright-core/src/server/webkit/webkit.ts](packages/playwright-core/src/server/webkit/webkit.ts)
- [packages/playwright-core/src/server/webkit/wkBrowser.ts](packages/playwright-core/src/server/webkit/wkBrowser.ts)
- [packages/playwright-core/src/server/webkit/wkConnection.ts](packages/playwright-core/src/server/webkit/wkConnection.ts)
- [packages/playwright-core/src/server/webkit/wkExecutionContext.ts](packages/playwright-core/src/server/webkit/wkExecutionContext.ts)
- [packages/playwright-core/src/server/webkit/wkPage.ts](packages/playwright-core/src/server/webkit/wkPage.ts)
- [packages/trace-viewer/snapshot.html](packages/trace-viewer/snapshot.html)
- [packages/trace-viewer/src/DEPS.list](packages/trace-viewer/src/DEPS.list)
- [packages/trace-viewer/src/snapshotMain.ts](packages/trace-viewer/src/snapshotMain.ts)
- [tests/bidi/expectationReporter.ts](tests/bidi/expectationReporter.ts)
- [tests/bidi/expectations/bidi-chromium-page.txt](tests/bidi/expectations/bidi-chromium-page.txt)
- [tests/bidi/expectations/moz-firefox-nightly-library.txt](tests/bidi/expectations/moz-firefox-nightly-library.txt)
- [tests/bidi/expectations/moz-firefox-nightly-page.txt](tests/bidi/expectations/moz-firefox-nightly-page.txt)
- [tests/library/browsercontext-basic.spec.ts](tests/library/browsercontext-basic.spec.ts)
- [tests/library/chromium/chromium.spec.ts](tests/library/chromium/chromium.spec.ts)
- [tests/library/chromium/connect-over-cdp.spec.ts](tests/library/chromium/connect-over-cdp.spec.ts)
- [tests/library/defaultbrowsercontext-2.spec.ts](tests/library/defaultbrowsercontext-2.spec.ts)
- [tests/library/page-event-crash.spec.ts](tests/library/page-event-crash.spec.ts)
- [tests/page/interception.spec.ts](tests/page/interception.spec.ts)
- [tests/page/workers.spec.ts](tests/page/workers.spec.ts)

</details>



This page documents the server-side implementations of Playwright's core browser engines—Chromium, Firefox, and WebKit—as well as the WebDriver BiDirectional (BiDi) backend. It explains the internal architecture of each engine's server components handling browser communication, pages, execution contexts, input, and networking. The coverage includes detailed discussions of classes, data flows, and protocol interactions within the Playwright core codebase.

---

## 1. Overview

Playwright achieves cross-browser automation by embedding browser-engine-specific server implementations. These implementations directly communicate with browser instances using different protocols:

- **Chromium** — Utilizes the Chrome DevTools Protocol (CDP) over WebSocket.
- **Firefox** — Uses Firefox's Juggler remote debugging protocol, conceptually similar to CDP but with Firefox-specific extensions.
- **WebKit** — Employs a custom protocol adapted from the WebKit Inspector protocol.
- **WebDriver BiDi** — Supports the W3C standardized WebDriver BiDirectional protocol, primarily targeting Chromium browsers that implement this standard.

Each browser engine server implements abstractions encapsulating:

- **Browser** — Representing the global browser process and its control connection.
- **Page** — Representing individual tabs or windows.
- **Execution Context** — JavaScript execution realms residing in frames or isolated worlds.
- **Input Handling** — Keyboard, mouse, and touchscreen input management.
- **Networking** — Network request interception, header manipulation, caching policies, and authentication.

This architecture permits the Playwright server to expose a unified automation API to the user-facing client libraries, abstracting away engine-specific protocol details.

Sources:  
`packages/playwright-core/src/server/chromium/chromium.ts:1-150`  
`packages/playwright-core/src/server/bidi/bidiBrowser.ts:1-163`  
`packages/playwright-core/src/server/bidi/bidiPage.ts:1-136`  
`packages/playwright-core/src/server/firefox/ffPage.ts:1-115`  
`packages/playwright-core/src/server/webkit/wkPage.ts:1-131`  

---

## 2. Chromium Implementation

### 2.1. Core Classes and Protocol

The Chromium implementation centers around the `Chromium` class (extending `BrowserType`), responsible for launching Chromium browsers, managing browser contexts, and connecting via the Chrome DevTools Protocol (CDP).

Key components:

- **`CRBrowser`**: Represents a Chromium browser instance managing the CDP connection, browser contexts (`CRBrowserContext`), pages (`CRPage`), and service workers.
- **`CRPage`**: Represents an individual browser tab or page, managing multiple frame sessions (`FrameSession` objects) for each frame or subframe.
- **`CRConnection`**: Abstracts the WebSocket transport connection to the Chromium remote debugging endpoint.
- **`chromiumSwitches`**: Defines default Chromium command-line flags that disable features that interfere with automation (e.g., background networking, popup blocking, translation), applied on browser launch.

Chromium pages maintain a "utility world" for running Playwright-injected scripts, offering isolated execution contexts for script evaluation.

The connection lifecycle includes establishing auto-attachment to new Targets (pages or workers), synchronizing browser context configurations, and applying offline modes or HTTP credentials.

### 2.2. Launching and Connecting

- **Launching**: The browser is launched with configured command-line switches (`chromiumSwitches`), environment variables, and optionally a user data directory for persistent contexts.
- **Connecting Over CDP**: Playwright can connect to existing Chromium instances over CDP endpoints, discovering WebSocket URLs, negotiating protocols, and attaching to all existing pages and targets.
- The connection handles reconnection, session management, and event multiplexing across frame sessions.

Chromium input is delivered via `RawKeyboardImpl`, `RawMouseImpl`, and `RawTouchscreenImpl`, forwarding commands as CDP input events.

The network manager (`CRNetworkManager`) integrates with Chromium's network domain for request interception and modification.

### 2.3. Class-Level Diagram

```mermaid
classDiagram
  class Chromium {
    +launch(progress, options)
    +launchPersistentContext(progress, userDataDir, options)
    +connectOverCDP(progress, params)
  }
  class CRBrowser
  class CRPage
  class CRConnection {
    +on(event, handler)
  }
  class WebSocketTransport

  Chromium --> CRBrowser : manages
  CRBrowser --> CRPage : creates pages
  CRBrowser ..> CRConnection : owns connection
  CRConnection ..> WebSocketTransport : uses transport
```

Sources:  
`packages/playwright-core/src/server/chromium/chromium.ts:1-150`  
`packages/playwright-core/src/server/chromium/crBrowser.ts:1-171`  
`packages/playwright-core/src/server/chromium/crPage.ts:1-154`  
`packages/playwright-core/src/server/chromium/chromiumSwitches.ts:1-104`  

---

## 3. Firefox Implementation

### 3.1. FFBrowser/FFPage and Protocol

The Firefox backend uses the `FFBrowser` and `FFPage` classes, utilizing the Juggler protocol, a Firefox-specific remote protocol resembling CDP but tailored to Firefox internals.

- Connection is established over a WebSocket-like transport (`FFSession`).
- Multiple browser contexts and pages are managed similarly to Chromium.
- Each page manages execution contexts (`FFExecutionContext`) tied to frames.
- Worker lifecycle events are tracked via `Page.workerCreated` and related events.

### 3.2. Execution Contexts and Event Handling

- Firefox supports multiple isolated script execution contexts.
- Internal event handlers manage frame lifecycle events (attachment, detachment, navigation start/commit/abort).
- Console messages, dialogs, and bindings are forwarded to the client-facing `Page` object.
- Input is mapped to Firefox protocol commands.

### 3.3. Networking and Input

- Network interception is implemented in `FFNetworkManager`, mapping Firefox-specific network events to Playwright abstractions.
- Input is handled by `RawKeyboardImpl`, `RawMouseImpl`, and `RawTouchscreenImpl` specific to the Firefox protocol.

Sources:  
`packages/playwright-core/src/server/firefox/ffPage.ts:1-115` (partial)  
`packages/playwright-core/src/server/firefox/ffBrowser.ts` (implied)  

---

## 4. WebKit Implementation

### 4.1. WKBrowser/WKPage and Connection

WebKit support is provided by `WKBrowser` and `WKPage` classes connecting over a WebKit-specific protocol variant (`WKSession`).

- Pages use a `_pageProxySession` to coordinate page proxy commands.
- Frame sessions correspond to page frames, enabling isolated execution in frames.
- Input (`RawKeyboardImpl`, `RawMouseImpl`, `RawTouchscreenImpl`) is routed through the WebKit session to appropriate protocol commands.
- WebKit-specific quirks are handled during page initialization, viewport emulation, and navigation.

### 4.2. Execution Context

- `WKExecutionContext` provides JavaScript evaluation realms per frame or utility world.
- Utility worlds enable playwright scripts and bindings isolated from page scripts.

### 4.3. Network and Downloads

- Network interception and manipulation occur via the browser session protocol extensions.
- Download events and lifecycle are tracked via `Playwright.downloadCreated` and related events.

Sources:  
`packages/playwright-core/src/server/webkit/wkBrowser.ts:1-147`  
`packages/playwright-core/src/server/webkit/wkPage.ts:1-131`  

---

## 5. WebDriver BiDi Backend

### 5.1. Architecture

The WebDriver BiDi backend provides a standardized browser automation interface per the W3C WebDriver BiDi spec, primarily targeting Chromium browsers implementing this protocol.

- `BidiBrowser` represents the browser instance and manages BiDi sessions (`BidiSession`).
- `BidiPage` represents browsing contexts or tabs.
- The BiDi connection is established over WebSocket (`BidiConnection`), multiplexing protocol messages asynchronously.
- Execution contexts (`BidiExecutionContext`) represent JS realms in frames, mapped closely to BiDi script realms.

### 5.2. BidiPage Implementation

`BidiPage` implements the `PageDelegate` interface, managing:

- Input routing via `RawKeyboardImpl`, `RawMouseImpl`, and `RawTouchscreenImpl` implementations that translate Playwright input to BiDi input commands.
- Network interception and state management via `BidiNetworkManager`.
- Execution contexts tracking per browsing context and realm ID.
- Event listeners subscribing to BiDi browsing context lifecycle, navigation events, console logs, dialog events, downloads, and script messaging.
- Initialization scripts are managed with IDs for injection into utility worlds.

The page listens and reacts to detailed navigation, context creation and destruction, and failure events to keep state consistent.

### 5.3. BidiBrowserContext and Network

Each BiDi browsing context is tracked via `BidiBrowserContext`, which maintains state and interacts with the BiDi `network` domain to set cache behavior and handle authentication according to configured proxy settings.

### 5.4. Data Flow Diagram

```mermaid
graph TD
  BidiBrowser["BidiBrowser"]
  BidiSession["BidiSession (WebSocketTransport)"]
  BidiPage["BidiPage"]
  BidiExecutionContext["BidiExecutionContext"]
  BidiNetworkManager["BidiNetworkManager"]
  RawInput["RawKeyboard/RawMouse/RawTouchscreen"]
  PageInternal["Page (Playwright)"]

  BidiBrowser --> BidiSession
  BidiSession --> BidiPage
  BidiPage --> BidiExecutionContext
  BidiPage --> BidiNetworkManager
  BidiPage --> RawInput
  BidiPage --> PageInternal
```

Sources:  
`packages/playwright-core/src/server/bidi/bidiBrowser.ts:1-163`  
`packages/playwright-core/src/server/bidi/bidiPage.ts:1-136`  

---

## 6. Execution Contexts Across Engines

Execution contexts represent JavaScript evaluation environments in frames or isolated worlds.

- **Chromium:** `CRExecutionContext` provides script evaluation over CDP commands.
- **Firefox:** `FFExecutionContext` implements a similar role over Firefox's protocol.
- **WebKit:** `WKExecutionContext` supports script execution in WebKit pages.
- **BiDi:** `BidiExecutionContext` maps to BiDi script realms corresponding to script contexts.

All contexts provide APIs for:

- Evaluating JavaScript expressions and functions asynchronously.
- Managing JS handles and references ensuring safe, cross-context usage.
- Injecting initialization scripts to adapt or enhance the page environment.

This abstraction ensures consistent scripting capabilities across engines despite protocol variations.

Sources:  
`packages/playwright-core/src/server/javascript.ts:17-123`  
`packages/playwright-core/src/server/chromium/crExecutionContext.ts` (implied)  
`packages/playwright-core/src/server/firefox/ffExecutionContext.ts` (implied)  
`packages/playwright-core/src/server/webkit/wkExecutionContext.ts` (implied)  
`packages/playwright-core/src/server/bidi/bidiExecutionContext.ts` (implied)  

---

## 7. Input Handling Implementations

### 7.1. Chromium Input

- Implemented through `RawKeyboardImpl`, `RawMouseImpl`, `RawTouchscreenImpl` in the Chromium server layer.
- Input commands are translated into CDP input domain commands.
- Attached to `CRPage` instances which route input events to the appropriate frame session.

### 7.2. Firefox Input

- Firefox implementation provides raw input via `RawKeyboardImpl`, `RawMouseImpl`, and `RawTouchscreenImpl` classes.
- Encapsulates Firefox protocol messaging to implement input dispatch on pages.

### 7.3. WebKit Input

- `WKPage` uses the corresponding raw input implementation to send input events via WebKit Inspector Protocol commands.

### 7.4. BiDi Input

- Raw input handlers in the BiDi backend (`RawKeyboardImpl`, `RawMouseImpl`, `RawTouchscreenImpl`) convert Playwright input requests into WebDriver BiDi protocol commands delivered over the BiDi session.

Sources:  
`packages/playwright-core/src/server/bidi/bidiPage.ts:45-132`  
`packages/playwright-core/src/server/chromium/crPage.ts:68-154` (input references)  
`packages/playwright-core/src/server/firefox/ffPage.ts:43-115` (implied)  
`packages/playwright-core/src/server/webkit/wkPage.ts:56-131` (implied)

---

## 8. Networking Implementations

Networking in Playwright is adapted for each engine protocol due to inherent differences:

- **Chromium**: Uses CDP `Network` domain messages for request interception, header modification, authentication, and cache behavior control through `CRNetworkManager`.
- **Firefox**: Implements network interception and event handling via the Firefox remote protocol inside `FFNetworkManager`.
- **WebKit**: Handles interception and download events through Playwright-specific protocol extensions, integrated inside the `WKPage` and networking layers.
- **BiDi**: Uses the BiDi protocol network domain commands (`network.addIntercept`, `network.setCacheBehavior`) to intercept and control requests, handled by `BidiNetworkManager`.

Each implementation emits network lifecycle events (request, response, redirect, authentication needed) to the outer Playwright API and supports fulfilling, modifying, or continuing intercepted requests.

Sources:  
`packages/playwright-core/src/server/bidi/bidiNetworkManager.ts` (implied)  
`packages/playwright-core/src/server/chromium/crNetworkManager.ts` (implied)  
`packages/playwright-core/src/server/firefox/ffNetworkManager.ts` (implied)  
`packages/playwright-core/src/server/webkit/wkPage.ts:20-50` (network imports and handlers)  

---

## 9. Natural Language to Code Entity Mapping

### 9.1. Browser Engine Abstraction and Classes Mapping

```mermaid
graph LR
  BrowserEngine["Browser Engine (Natural Concept)"]
  ChromiumCode["Chromium (class Chromium)"]
  FirefoxCode["Firefox (class FFBrowser)"]
  WebKitCode["WebKit (class WKBrowser)"]
  BiDiCode["WebDriver BiDi (class BidiBrowser)"]
  BrowserAPI["Playwright Browser API (abstract Browser)"]

  BrowserEngine --> BrowserAPI
  BrowserAPI --> ChromiumCode
  BrowserAPI --> FirefoxCode
  BrowserAPI --> WebKitCode
  BrowserAPI --> BiDiCode
```

### 9.2. Page, Execution Context, Input, and Network Mapping

```mermaid
graph TD
  Page["Page (Natural Tab/Window)"]
  CRPage["CRPage (Chromium)"]
  FFPage["FFPage (Firefox)"]
  WKPage["WKPage (WebKit)"]
  BidiPage["BidiPage (BiDi)"]

  ExecutionContext["ExecutionContext (JS Environment)"]
  RawInput["RawMouse/Keyboard/Touchscreen (Input Handlers)"]
  NetworkManager["NetworkManager (Request Interception)"]

  Page --> CRPage --> ExecutionContext
  Page --> FFPage --> ExecutionContext
  Page --> WKPage --> ExecutionContext
  Page --> BidiPage --> ExecutionContext

  CRPage --> RawInput
  FFPage --> RawInput
  WKPage --> RawInput
  BidiPage --> RawInput

  CRPage --> NetworkManager
  FFPage --> NetworkManager
  WKPage --> NetworkManager
  BidiPage --> NetworkManager
```

---

## Summary

Playwright implements browser engine support via distinct server-side components tailored to each engine's automation protocol:

- **Chromium** relies on CDP, orchestrated through classes such as `Chromium`, `CRBrowser`, and `CRPage`.
- **Firefox** communicates using Juggler protocol with classes `FFBrowser` and `FFPage`.
- **WebKit** uses WebKit Inspector Protocol extensions with `WKBrowser` and `WKPage`.
- **WebDriver BiDi** backend implements the W3C BiDi protocol specification with classes like `BidiBrowser` and `BidiPage`.

Each engine implementation encapsulates its protocol specifics while exposing uniform abstractions for execution contexts, input handling, and network interception, enabling Playwright's cross-browser automation capabilities.

---

# References

- `packages/playwright-core/src/server/chromium/chromium.ts:1-150`
- `packages/playwright-core/src/server/chromium/crPage.ts:1-154`
- `packages/playwright-core/src/server/chromium/crBrowser.ts:1-171`
- `packages/playwright-core/src/server/chromium/chromiumSwitches.ts:1-104`
- `packages/playwright-core/src/server/firefox/ffPage.ts:1-115`
- `packages/playwright-core/src/server/firefox/ffBrowser.ts` (implied)
- `packages/playwright-core/src/server/webkit/wkBrowser.ts:1-147`
- `packages/playwright-core/src/server/webkit/wkPage.ts:1-131`
- `packages/playwright-core/src/server/bidi/bidiBrowser.ts:1-163`
- `packages/playwright-core/src/server/bidi/bidiPage.ts:1-136`
- `packages/playwright-core/src/server/bidi/bidiNetworkManager.ts` (implied)
- `packages/playwright-core/src/server/javascript.ts:17-123`
- `packages/playwright-core/src/server/chromium/crExecutionContext.ts` (implied)
- `packages/playwright-core/src/server/firefox/ffExecutionContext.ts` (implied)
- `packages/playwright-core/src/server/webkit/wkExecutionContext.ts` (implied)
- `packages/playwright-core/src/server/bidi/bidiExecutionContext.ts` (implied)

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api/class-browsercontext.md](docs/src/api/class-browsercontext.md)
- [docs/src/api/class-elementhandle.md](docs/src/api/class-elementhandle.md)
- [docs/src/api/class-frame.md](docs/src/api/class-frame.md)
- [docs/src/api/class-framelocator.md](docs/src/api/class-framelocator.md)
- [docs/src/api/class-locator.md](docs/src/api/class-locator.md)
- [docs/src/api/class-page.md](docs/src/api/class-page.md)
- [docs/src/api/class-playwright.md](docs/src/api/class-playwright.md)
- [docs/src/api/class-selectors.md](docs/src/api/class-selectors.md)
- [docs/src/api/class-websocketroute.md](docs/src/api/class-websocketroute.md)
- [docs/src/api/params.md](docs/src/api/params.md)
- [docs/src/emulation.md](docs/src/emulation.md)
- [docs/src/extensibility.md](docs/src/extensibility.md)
- [docs/src/mock.md](docs/src/mock.md)
- [docs/src/navigations.md](docs/src/navigations.md)
- [docs/src/network.md](docs/src/network.md)
- [packages/playwright-client/types/types.d.ts](packages/playwright-client/types/types.d.ts)
- [packages/playwright-core/types/types.d.ts](packages/playwright-core/types/types.d.ts)
- [tests/page/locator-frame.spec.ts](tests/page/locator-frame.spec.ts)
- [tests/page/page-check.spec.ts](tests/page/page-check.spec.ts)
- [utils/doclint/cli.js](utils/doclint/cli.js)

</details>



This page introduces the public automation API surface of Playwright: the major objects users interact with to control browsers, create isolated contexts, navigate pages, access frames, work with locators and elements, intercept network traffic, and issue HTTP requests. It outlines how these objects relate and the client-server split that enables Playwright’s cross-platform communication with browsers.

For detailed technical descriptions and examples, see the child pages dedicated to each subsystem:  
- Browser lifecycle and contexts: [Browser and Context Management](#3.1)  
- Page and frame control: [Page and Frame Management](#3.2)  
- Element locating and interactions: [Locator and Element Interactions](#3.3)  
- Network interception: [Network Interception](#3.4)  
- HTTP request API context: [API Request Context](#3.5)  
- Internal protocol layer bridging client and server: [Protocol Communication Architecture](#8.2)  

---

## API Object Hierarchy

Playwright’s public API follows a strict ownership hierarchy reflecting browser automation’s containment model. Each object is created and scoped by its parent object, which governs its lifetime.

```mermaid
graph TD
  BT["BrowserType\n(chromium / firefox / webkit)"]
  B["Browser"]
  BC["BrowserContext"]
  P["Page"]
  F["Frame"]
  L["Locator"]
  EH["ElementHandle"]
  Req["Request"]
  Res["Response"]
  Route["Route"]
  ARC["APIRequestContext"]
  WS["WebSocket"]

  BT --> B
  B --> BC
  BC --> P
  BC --> ARC
  P --> F
  F --> L
  F --> EH
  P --> Req
  Req --> Res
  Req --> Route
  P --> WS
```

- `BrowserType` creates `Browser` instances.  
- `Browser` creates isolated `BrowserContext`s.  
- `BrowserContext` creates `Page`s (tabs).  
- Each `Page` contains a tree of `Frame`s.  
- `Frame`s create `Locator`s (robust selectors) and `ElementHandle`s (direct element references).  
- `Page`s track network `Request`, `Response`, and `Route` objects for interceptions.  
- `APIRequestContext` exists outside browser contexts as an HTTP client.  
- `WebSocket` objects represent browser-initiated WebSocket connections.

Sources: [packages/playwright-core/types/types.d.ts:41-83]()

---

## Client–Server Split

The Playwright API surface is split into client-side and server-side layers communicating over an internal protocol:

| API Object           | Client Class (User API Surface)             | Server Class (Execution & Browser Control)         |
|---------------------|---------------------------------------------|----------------------------------------------------|
| `BrowserType`       | `client/browserType.ts`                      | `server/browserType.ts`                             |
| `Browser`           | `client/browser.ts`                          | `server/browser.ts`                                 |
| `BrowserContext`    | `client/browserContext.ts`                   | `server/browserContext.ts`                          |
| `Page`              | `client/page.ts`                            | `server/page.ts`                                    |
| `Frame`             | `client/frame.ts`                           | `server/frames.ts`                                  |
| `Request` / `Response` / `Route` | `client/network.ts`                         | `server/network.ts`                                 |
| `Locator`           | `client/locator.ts`                          | — (implemented via browser-injected script)         |
| `ElementHandle`     | `client/elementHandle.ts`                    | `server/dom.ts`                                     |
| `APIRequestContext` | `client/fetch.ts`                           | `server/fetch.ts`                                   |

Users write code against client-side classes, which forward commands using `ChannelOwner` wrappers to server-side dispatchers managing browser interaction.

Sources:  
[packages/playwright-core/src/client/page.ts:90-130](),  
[packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:1-20](),  
[packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts:1-20]()  

---

## Internal Protocol Bridge

All client objects extend `ChannelOwner`, which wraps communication channels to corresponding server-side dispatcher objects. Client API calls serialize arguments, send them over channels, and receive asynchronous responses.

This enables the Playwright API to support:

- Remote browsers across machines  
- Multiple language bindings via protocol translation layers  
- Parallel and out-of-process execution  

```mermaid
graph LR
  subgraph "Client Process (ChannelOwner classes)"
    PageClient["Page (client/page.ts)"]
    BCClient["BrowserContext (client/browserContext.ts)"]
    FrameClient["Frame (client/frame.ts)"]
  end

  subgraph "Server Process (Dispatcher classes)"
    PageDisp["PageDispatcher (server/dispatchers/pageDispatcher.ts)"]
    BCDisp["BrowserContextDispatcher (server/dispatchers/browserContextDispatcher.ts)"]
    PageServer["Page (server/page.ts)"]
    BCServer["BrowserContext (server/browserContext.ts)"]
  end
  
  PageClient -- "channel calls" --> PageDisp
  BCClient -- "channel calls" --> BCDisp
  PageDisp --> PageServer
  BCDisp --> BCServer
```

The message schema and validation are auto-generated from `protocol.yml`.

Sources:  
[packages/playwright-core/src/client/page.ts:90-90](),  
[packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:1-20](),  
[packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts:1-20]()  

---

## Major API Objects Overview

### BrowserType

The `BrowserType` is the entry point for launching or connecting to browsers. Playwright exposes `chromium`, `firefox`, and `webkit` instances for their respective browser engines.

Key capabilities:  
- `launch` to start new browser process  
- `launchPersistentContext` to launch with persistent storage  
- `connect` for WebSocket connections to running browsers  
- `connectOverCDP` for Chromium-based browser connections via DevTools protocol

See [Browser and Context Management](#3.1) for details.

Sources:  
[packages/playwright-core/types/types.d.ts:42-45](),  
[packages/playwright-core/src/client/browserType.ts:1-50]()  

---

### Browser

A `Browser` instance represents a running browser process. It can manage multiple `BrowserContext`s which provide session isolation.

Important methods include:  
- `newContext(options)` to create a fresh context  
- `contexts()` to list active contexts  
- `close()` to shut down the browser  
- `version()` to get browser version string

See [Browser and Context Management](#3.1) for details.

Sources:  
[packages/playwright-core/types/types.d.ts:42-45]()  

---

### BrowserContext

`BrowserContext` models an isolated browser session with separate cookies, storage, and cache, enabling multiple parallel sessions within one browser.

Key features:  
- Isolated browsing environment for pages  
- Permissions management and geolocation emulation  
- WebAuthn credential management (`credentials` property)  
- Network interception with route handlers (`route`, `unroute`)  
- Cookie and storage state export/import  
- Clock mocking for time-sensitive tests (`clock` property)  
- Supports creating pages (`newPage()`) and enumerating pages

See [Browser and Context Management](#3.1) for details.

Sources:  
[packages/playwright-core/src/server/browserContext.ts:125-140](),  
[docs/src/api/class-browsercontext.md:1-20]()  

---

### Page

A `Page` corresponds to a single browser tab or view. Pages are owned by a `BrowserContext` and contain a single root `Frame`.

The `Page` class manages:  
- Input abstractions: keyboard, mouse, touchscreen  
- Navigation and lifecycle management  
- JavaScript evaluation and execution context injection  
- Frames access and management  
- Locator creation (`locator()`, `getByRole()`, etc.)  
- Network events (`request`, `response`) and interception  
- Clock control (`clock` property)  
- Media capture and screenshots  
- WebSocket communication

Example structure:

```mermaid
graph TD
  PageClient["Page (client/page.ts)"]
  Keyboard["Keyboard (client/input.ts)"]
  Mouse["Mouse (client/input.ts)"]
  Clock["Clock (client/clock.ts)"]
  WebStorage["WebStorage (client/webStorage.ts)"]

  PageClient --> Keyboard
  PageClient --> Mouse
  PageClient --> Clock
  PageClient --> WebStorage
```

See [Page and Frame Management](#3.2) for details.

Sources:  
[packages/playwright-core/src/client/page.ts:133-149](),  
[docs/src/api/class-page.md:1-20]()  

---

### Frame

`Frame` represents a `<frame>` or `<iframe>` inside a page. Pages maintain a tree of frames with one main frame.

Frames support:  
- Navigation and waiting for lifecycle events  
- JavaScript evaluation scoped to the frame  
- Creating locators scoped to elements within the frame  
- Access to child frames and frame hierarchy

Frames lifecycle events (attached, navigated, detached) are tracked by the server-side `FrameManager`.

See [Page and Frame Management](#3.2) for details.

Sources:  
[packages/playwright-core/src/client/page.ts:141-143](),  
[packages/playwright-core/src/client/frame.ts:38-38](),  
[docs/src/api/class-frame.md:1-208]()  

---

### Locator

Locators provide a resilient selector mechanism that allows auto-waiting, retrying, and built-in actionability checks for robust element interaction.

Key points:  
- Created from `Page` or `Frame` via selector methods (`locator`, `getByRole`, `getByText`, etc.)  
- Represent selector queries resolved at action time (lazy evaluation)  
- Enable retryable actions like `click()`, `fill()`, `hover()`  
- Powered by injected JavaScript execution in the browser context  
- Preferred over `ElementHandle` for interactability and stability

See [Locator and Element Interactions](#3.3) for details.

Sources:  
[docs/src/api/class-locator.md:4-8](),  
[packages/playwright-core/src/client/locator.ts:1-50]()  

---

### Network Primitives: Request, Response, Route

Playwright offers rich network APIs to monitor and modify HTTP traffic:

| API Object | Description                                   |
|------------|-----------------------------------------------|
| `Request`  | Immutable outgoing HTTP request snapshot      |
| `Response` | Received HTTP response with body access       |
| `Route`    | Allows interception: continue, fulfill, abort |

Network interception is available at the `Page` and `BrowserContext` levels with `route()` handlers.

Browser-specific implementations handle underlying protocol differences.

See [Network Interception](#3.4) for details.

Sources:  
[packages/playwright-core/src/client/page.ts:43-43](),  
[packages/playwright-core/src/client/network.ts:1-50](),  
[docs/src/network.md:1-249]()  

---

### APIRequestContext

`APIRequestContext` provides an independent HTTP request client usable outside the browser automation. It supports cookie management, client certificates, multipart form data uploads, and response parsing.

Offerings:  
- RESTful HTTP methods: `get()`, `post()`, `put()`, `delete()`, etc.  
- Can share state with browser contexts or operate standalone  
- Enables external API testing or setup/teardown scripts outside of page automation

See [API Request Context](#3.5) for details.

Sources:  
[packages/playwright-core/src/client/page.ts:101-101](),  
[packages/playwright-core/src/server/browserContext.ts:135-135]()  

---

## Navigation Lifecycle Events

Playwright monitors page navigation lifecycle with granular readiness states expressed as the `WaitUntilState` enum. These can be used to await specific milestones during navigation:

| State             | Description                                      |
|-------------------|------------------------------------------------|
| `commit`          | Network response received, document started loading |
| `domcontentloaded` | DOMContentLoaded event fired                    |
| `load` (default)  | Load event fired                                |
| `networkidle`     | **DISCOURAGED** No network connections for 500ms |

Navigation methods such as `page.goto()` accept this `waitUntil` option to allow precise control of navigation readiness.

Sources:  
[docs/src/api/params.md:1-9](),  
[packages/playwright-core/src/client/frame.ts:56-59]()  

---

# Summary

This page provided a high-level orientation of Playwright's core public automation API, highlighting the main objects: `BrowserType`, `Browser`, `BrowserContext`, `Page`, `Frame`, `Locator`, network primitives, and `APIRequestContext`. It outlined their relationships, client-server architecture, and linked to more detailed subsystem pages.

For comprehensive understanding and code-level details, consult the following pages:  
- [Browser and Context Management](#3.1)  
- [Page and Frame Management](#3.2)  
- [Locator and Element Interactions](#3.3)  
- [Network Interception](#3.4)  
- [API Request Context](#3.5)  
- [Protocol Communication Architecture](#8.2)  

---

### Sources

- [packages/playwright-core/types/types.d.ts:41-84]()  
- [packages/playwright-core/src/client/page.ts:90-157]()  
- [packages/playwright-core/src/client/browserType.ts:1-50]()  
- [packages/playwright-core/src/server/browserContext.ts:125-140]()  
- [docs/src/api/class-browsercontext.md:1-50]()  
- [docs/src/api/class-page.md:1-246]()  
- [docs/src/api/class-frame.md:1-208]()  
- [docs/src/api/class-locator.md:1-238]()  
- [packages/playwright-core/src/client/locator.ts:1-50]()  
- [packages/playwright-core/src/client/network.ts:1-50]()  
- [docs/src/api/params.md:1-47]()  
- [packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:1-20]()  
- [packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts:1-20]()

---

# Page: Browser and Context Management

# Browser and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api/class-browser.md](docs/src/api/class-browser.md)
- [docs/src/api/class-cdpsession.md](docs/src/api/class-cdpsession.md)
- [docs/src/api/class-cdpsessionevent.md](docs/src/api/class-cdpsessionevent.md)
- [docs/src/api/class-credentials.md](docs/src/api/class-credentials.md)
- [docs/src/auth.md](docs/src/auth.md)
- [examples/webauthn/register-and-login.mjs](examples/webauthn/register-and-login.mjs)
- [examples/webauthn/seed-credential.mjs](examples/webauthn/seed-credential.mjs)
- [packages/injected/src/storageScript.ts](packages/injected/src/storageScript.ts)
- [packages/injected/src/webAuthn.ts](packages/injected/src/webAuthn.ts)
- [packages/isomorphic/utilityScriptSerializers.ts](packages/isomorphic/utilityScriptSerializers.ts)
- [packages/playwright-core/src/client/browser.ts](packages/playwright-core/src/client/browser.ts)
- [packages/playwright-core/src/client/browserType.ts](packages/playwright-core/src/client/browserType.ts)
- [packages/playwright-core/src/client/cdpSession.ts](packages/playwright-core/src/client/cdpSession.ts)
- [packages/playwright-core/src/client/errors.ts](packages/playwright-core/src/client/errors.ts)
- [packages/playwright-core/src/client/jsHandle.ts](packages/playwright-core/src/client/jsHandle.ts)
- [packages/playwright-core/src/server/android/android.ts](packages/playwright-core/src/server/android/android.ts)
- [packages/playwright-core/src/server/bidi/DEPS.list](packages/playwright-core/src/server/bidi/DEPS.list)
- [packages/playwright-core/src/server/bidi/bidiChromium.ts](packages/playwright-core/src/server/bidi/bidiChromium.ts)
- [packages/playwright-core/src/server/bidi/bidiFirefox.ts](packages/playwright-core/src/server/bidi/bidiFirefox.ts)
- [packages/playwright-core/src/server/browser.ts](packages/playwright-core/src/server/browser.ts)
- [packages/playwright-core/src/server/browserType.ts](packages/playwright-core/src/server/browserType.ts)
- [packages/playwright-core/src/server/chromium/chromium.ts](packages/playwright-core/src/server/chromium/chromium.ts)
- [packages/playwright-core/src/server/chromium/crConnection.ts](packages/playwright-core/src/server/chromium/crConnection.ts)
- [packages/playwright-core/src/server/cookieStore.ts](packages/playwright-core/src/server/cookieStore.ts)
- [packages/playwright-core/src/server/credentials.ts](packages/playwright-core/src/server/credentials.ts)
- [packages/playwright-core/src/server/errors.ts](packages/playwright-core/src/server/errors.ts)
- [packages/playwright-core/src/server/firefox/ffConnection.ts](packages/playwright-core/src/server/firefox/ffConnection.ts)
- [packages/playwright-core/src/server/firefox/firefox.ts](packages/playwright-core/src/server/firefox/firefox.ts)
- [packages/playwright-core/src/server/webkit/webkit.ts](packages/playwright-core/src/server/webkit/webkit.ts)
- [packages/playwright-core/src/server/webkit/wkConnection.ts](packages/playwright-core/src/server/webkit/wkConnection.ts)
- [packages/protocol/spec/browser.yml](packages/protocol/spec/browser.yml)
- [packages/protocol/spec/serialized.yml](packages/protocol/spec/serialized.yml)
- [packages/protocol/spec/structs.yml](packages/protocol/spec/structs.yml)
- [packages/protocol/src/serializers.ts](packages/protocol/src/serializers.ts)
- [packages/protocol/src/structs.d.ts](packages/protocol/src/structs.d.ts)
- [tests/assets/csp.html](tests/assets/csp.html)
- [tests/library/browsercontext-add-cookies.spec.ts](tests/library/browsercontext-add-cookies.spec.ts)
- [tests/library/browsercontext-cookies-third-party.spec.ts](tests/library/browsercontext-cookies-third-party.spec.ts)
- [tests/library/browsercontext-cookies.spec.ts](tests/library/browsercontext-cookies.spec.ts)
- [tests/library/browsercontext-csp.spec.ts](tests/library/browsercontext-csp.spec.ts)
- [tests/library/browsercontext-storage-state.spec.ts](tests/library/browsercontext-storage-state.spec.ts)
- [tests/library/browsercontext-webauthn.spec.ts](tests/library/browsercontext-webauthn.spec.ts)
- [tests/library/chromium/chromium.spec.ts](tests/library/chromium/chromium.spec.ts)
- [tests/library/chromium/connect-over-cdp.spec.ts](tests/library/chromium/connect-over-cdp.spec.ts)
- [tests/library/chromium/session.spec.ts](tests/library/chromium/session.spec.ts)
- [tests/library/defaultbrowsercontext-1.spec.ts](tests/library/defaultbrowsercontext-1.spec.ts)
- [tests/library/global-fetch-cookie.spec.ts](tests/library/global-fetch-cookie.spec.ts)

</details>



## Purpose and Scope

This document explains the `BrowserType` APIs for launching and connecting to browsers, the `Browser` object that manages browser-level sessions, and the `BrowserContext` API focused on isolated session management. It covers connection methods including `connect` and `connectOverCDP`, and the context-level management of permissions, cookies, storage state, geolocation, and proxy configuration.

---

## Architecture Overview

Playwright employs a layered and hierarchical model for browser management:

- **`BrowserType`**: Represents a specific browser engine (Chromium, Firefox, WebKit) and exposes methods to launch or connect to browser instances.
- **`Browser`**: Represents a running browser instance, managing a set of isolated `BrowserContext`s.
- **`BrowserContext`**: Provides complete session isolation including cookies, cache, permissions, and other state.
- **`Page`**: Represents a single tab or page within a `BrowserContext`.

Below is an overview of the major types and their relationships.

```mermaid
graph TD
    BT["BrowserType<br/>(chromium/firefox/webkit)"]
    B["Browser<br/>Browser instance"]
    BC1["BrowserContext<br/>Isolated context 1"]
    BC2["BrowserContext<br/>Isolated context 2"]
    P1["Page 1"]
    P2["Page 2"]
    P3["Page 3"]
    
    BT -->|"launch()"| B
    B -->|"newContext()"| BC1
    B -->|"newContext()"| BC2
    BC1 -->|"newPage()"| P1
    BC1 -->|"newPage()"| P2
    BC2 -->|"newPage()"| P3
```

**Sources:**  
[packages/playwright-core/src/client/browserType.ts:66-84](),  
[packages/playwright-core/src/client/browser.ts:62-64](),  
[packages/playwright-core/src/client/browser.ts:143-151]()

---

## Browser Management

### BrowserType: Launch and Connect APIs

The `BrowserType` class is the primary interface for launching and connecting to browser instances. It abstracts the browser engine and exposes the following key methods:

- **`launch(options)`**: Launches a new browser process with flexible options like headless mode, args, proxy, etc.
- **`launchPersistentContext(userDataDir, options)`**: Launches a browser with a persistent user data directory backing the default context, enabling disc persistence.
- **`launchServer(options)`**: (Experimental) Launches the browser as a server listening on a WebSocket endpoint.
- **`connect(endpointOrOptions)`**: Connect to a remote browser instance over the Playwright bi-directional WebSocket protocol.
- **`connectOverCDP(endpointURL, options)`**: Connects to a Chromium-based browser via the Chrome DevTools Protocol.

#### Class and Methods Diagram

```mermaid
classDiagram
    class BrowserType {
        +launch(options)
        +launchPersistentContext(userDataDir, options)
        +launchServer(options)
        +connect(endpointOrOptions)
        +connectOverCDP(endpointURL, options)
    }

    class Browser {
        +newContext(options)
        +newPage(options)
        +version()
        +isConnected()
        +close()
    }

    BrowserType "1" --> "many" Browser : manages
    Browser "1" --> "many" BrowserContext : owns
```

Internally:

- `launch()` communicates with the server-side `BrowserType.launch()` channel to spawn a browser process.
- `launchPersistentContext()` starts the browser with a given profile directory and returns its default persistent context.
- `connect()` calls `connectToBrowser()` establishing a WebSocket connection to a remote browser server and associates the client objects.
- `connectOverCDP()` establishes a CDP connection for Chromium and returns a `Browser` object with limited protocol features.

**Connection Nuances:**

- `connect()` requires version compatibility with the Playwright server.
- `connectOverCDP()` is Chromium-only and offers limited API mapping since CDP does not expose all Playwright abstractions.

**Sources:**  
[packages/playwright-core/src/client/browserType.ts:47-144](),  
[packages/playwright-core/src/server/chromium/chromium.ts:60-150](),  
[docs/src/api/class-browsertype.md:89-191]()

---

### Browser Class Implementation

The `Browser` class extends `ChannelOwner` and represents an individual running browser process.

**Key responsibilities:**

- Maintains a collection of active `BrowserContext` instances in `_contexts`.
- Handles events signaling the creation of new browser contexts (`context` event from the server).
- Exposes methods for:

  - `newContext(options)`: Create a new isolated browser context.
  - `newPage(options)`: Convenience method creating a new page in a fresh context.
  - `version()`: Queries the browser version.
  - `isConnected()`: Checks if the browser connection is still alive.
  - `newBrowserCDPSession()`: Create a Chrome DevTools Protocol session scoped to the browser.
  - `startTracing()` / `stopTracing()`: Start and stop browser-level tracing for diagnostics.

**Internal lifecycle details:**

- The browser tracks downloads and manages their lifecycle.
- When a new context is created (via server event or API call), it is linked to the browser object.
- Supports server binding and unbinding for remote control.

```mermaid
class Browser {
    -_contexts: Set<BrowserContext>
    -_isConnected: boolean
    -_browserType: BrowserType
    +newContext(options): Promise<BrowserContext>
    +newPage(options): Promise<Page>
    +version(): string
    +isConnected(): boolean
    +newBrowserCDPSession(): Promise<CDPSession>
    +startTracing(options)
    +stopTracing(): Promise<Buffer>
}
```

**Reference Implementation Detail:**  
The browser instance receives `context` events from the server channel and dynamically creates associated `BrowserContext` instances that it tracks [packages/playwright-core/src/client/browser.ts:34-153](). It supports disconnection and proper cleanup on close events.

**Sources:**  
[packages/playwright-core/src/client/browser.ts:34-153](),  
[docs/src/api/class-browser.md:50-90]()

---

## BrowserContext and Isolation

A `BrowserContext` represents an isolated session within a browser. It provides complete separation of cookies, cache, permissions, geolocation, and storage, enabling parallel, independent testing and automation scenarios.

### Core Capabilities of BrowserContext

- **Isolated Session Environment**: A separate profile on top of the browser process.
- **Permissions Management**: Grant or reset permissions on a per-origin basis.
- **Cookies Management**: Read cookies, add cookies programmatically, and clear cookies.
- **Storage State**: Export raw context state (cookies, localStorage, IndexedDB) with `storageState()`, and restore via `setStorageState()`.
- **Geolocation Emulation**: Set or clear geolocation data affecting all pages in the context.
- **Proxy Configuration**: Per-context proxy configuration through validated settings.
- **Tracing and HAR Recording**: Start/stop system tracing and HAR (HTTP Archive) capture scoped to the context.
- **Chrome DevTools Protocol Sessions**: Create CDP sessions for deeper low-level protocol control (Chromium only).

### BrowserContext - State Management Overview

```mermaid
graph TB
    BC["BrowserContext (Class)"]

    BC --> Cookies["cookies() / addCookies()"]
    BC --> StorageState["storageState() / setStorageState()"]
    BC --> Permissions["grantPermissions() / clearPermissions()"]
    BC --> Geolocation["setGeolocation() / clearGeolocation()"]
    BC --> Proxy["proxy configuration"]
    BC --> Tracing["Tracing integration"]
    BC --> HAR["_initializeHarFromOptions()"]
    BC --> CDPSession["newCDPSession()"]
```

### Detailed Notes

- **Cookies API**:  
  `cookies()` returns all cookies within the context scope; `addCookies()` sets cookies scoped to this context allowing isolation from other contexts. The implementation tracks cookies through the browser channel and synthesizes results using server support.  
  [tests/library/browsercontext-cookies.spec.ts:20-41]()

- **Storage State API**:  
  `storageState()` gathers context state including cookies, localStorage, and IndexedDB, optionally writing it to disk. `setStorageState()` initializes the context state by setting the storage directly, useful for loading authenticated sessions or scripted setups.  
  Supports read and set from file paths or passed objects.  
  [tests/library/browsercontext-storage-state.spec.ts:24-192](), [docs/src/auth.md:59-77]()

- **Permissions**:  
  Use `grantPermissions()` to allow specified permissions like notifications or geolocation for origins within the context, and `clearPermissions()` to reset these permissions.

- **Geolocation**:  
  Provides emulation support by overriding the geolocation coordinates that pages will see. Can be enabled or cleared through the context interface.

- **Proxy Configuration**:  
  Proxy settings can be specified per context during launch or creation. The server side performs validation and normalization of HTTP and SOCKS proxies. This applies to all browser network requests from pages in the context.  
  [packages/playwright-core/src/server/browserContext.ts:28]().

- **Tracing and HAR**:  
  Context exposes `_initializeHarFromOptions()` internally to support HAR recording based on user options. Tracing APIs integrate with the BrowserContext to record screenshots, console logs, network details, and CPU profile data.

- **CDP Sessions**:  
  On Chromium, `newCDPSession()` can attach low-level Chrome DevTools Protocol sessions to the context or individual targets (e.g., pages).

**Sources:**  
[packages/playwright-core/src/client/browser.ts:81-94](),  
[docs/src/auth.md](),  
[tests/library/browsercontext-cookies.spec.ts:20-41](),  
[tests/library/browsercontext-storage-state.spec.ts:24-192](),  
[packages/playwright-core/src/client/browserContext.ts:290-340](),  
[packages/playwright-core/src/server/browserContext.ts:28-28]()

---

### Persistent Contexts (User Data Directory)

Persistent contexts provide a way to launch a browser with a pre-populated user profile directory that persists across browser launches.

- Created with `BrowserType.launchPersistentContext(userDataDir, options)`.
- Unlike normal contexts, persistent contexts are the default context attached to the browser process.
- All context options supported in standard contexts apply, with additional control over profile persistence.
- Used extensively for authentication workflows or stateful testing.

```mermaid
flowchart LR
    User["User Call: launchPersistentContext(userDataDir, options)"] --> BT_LaunchPersistentContext["BrowserType.launchPersistentContext()"]
    BT_LaunchPersistentContext --> ServerLaunch["Server: launchPersistentContext implementation"]
    ServerLaunch --> Browser["Browser instance"]
    Browser --> Context["BrowserContext (persistent)"]
```

The persistent context manages local disk storage of cache, cookies, and other storage APIs transparently, and it is integrated as part of the `Browser` lifecycle.

**Sources:**  
[packages/playwright-core/src/client/browserType.ts:92-120](),  
[packages/playwright-core/src/server/browserType.ts:75-93]()

---

## Remote Connection Implementation

Playwright supports remote browser control through a WebSocket-based server protocol, enabling remote clients to connect and issue commands.

### Key Components for Remote Server Connection

- **PlaywrightServer**:  
  Runs a WebSocket server accepting connections from clients, validating URL paths, and managing concurrent connections, supporting up to a configurable maximum clients.  
  It provides a Playwright dispatcher hierarchy for message routing.  
  [packages/playwright-core/src/remote/playwrightServer.ts:48-163]()

- **WSServer**:  
  Wraps the Node.js HTTP server upgrade event, performing validation of WebSocket handshake URLs and cookie configuration for secure connections.  
  [packages/playwright-core/src/remote/playwrightServer.ts:69-85]()

- **PlaywrightConnection**:  
  Represents a single client connection to the server, routing messages to appropriate dispatchers and managing lifecycle events including cleanup on disconnect or errors.  
  [packages/playwright-core/src/remote/playwrightConnection.ts:33-153]()

- **DispatcherConnection** and **PlaywrightDispatcher**:  
  Internal dispatcher classes that transform protocol messages to method calls on Playwright server objects like `Browser`, `BrowserContext`, etc.

### Remote Connection Architecture Diagram

```mermaid
graph TD
    Client["Playwright Client"]
    WS["WebSocket connection"]
    PS["PlaywrightServer"]
    PC["PlaywrightConnection"]
    DC["DispatcherConnection"]
    PD["PlaywrightDispatcher"]
    B["Browser"]
    BC["BrowserContext"]
    
    Client -- "Sends JSON RPC" --> WS
    WS -- "forwards messages" --> PC
    PC -- "dispatches messages" --> DC
    DC -- "routes calls" --> PD
    PD -- "manages" --> B
    B -- "owns" --> BC
```

This layered protocol abstraction enables clients to control remote browsers seamlessly as if they were local.

**Connection Lifecycle Highlights:**

- On a new WebSocket connection, the `PlaywrightServer` validates the request.
- Creates a `PlaywrightConnection` and the root `PlaywrightDispatcher`.
- All client API commands are routed through these dispatchers.
- Proper handling of errors, connection close, and cleanup is enforced to avoid resource leaks.

**Sources:**  
[packages/playwright-core/src/remote/playwrightServer.ts:48-163](),  
[packages/playwright-core/src/remote/playwrightConnection.ts:33-152]()

---

# Summary Table of Key Classes and Methods

| Class           | Key Methods / Properties                            | Purpose                                            | Source File / Lines                         |
|-----------------|---------------------------------------------------|----------------------------------------------------|---------------------------------------------|
| BrowserType     | `launch()`, `launchPersistentContext()`, `connect()`, `connectOverCDP()` | Launch and connect to browser instances            | `client/browserType.ts:47-144`              |
| Browser         | `newContext()`, `newPage()`, `version()`, `isConnected()` | Browser instance, manages contexts                  | `client/browser.ts:34-153`                   |
| BrowserContext  | `cookies()`, `addCookies()`, `storageState()`, `grantPermissions()`, `setGeolocation()`, proxy config | Isolated browser session with storage and permissions | `client/browserContext.ts` (various lines)  |
| PlaywrightServer| WebSocket server that manages client connections   | Supports remote control via WebSocket               | `remote/playwrightServer.ts:48-163`          |
| PlaywrightConnection | Manages message dispatch and connection lifecycle | Handles protocol communication for clients        | `remote/playwrightConnection.ts:33-152`     |

---

# Concluding Notes

Browser and context management form the core foundation of Playwright's automation model. Through provisioned APIs on `BrowserType`, users can launch, connect to, and orchestrate browser instances programmatically. The `Browser` object manages session lifecycles while isolating state in `BrowserContext`s. Playwright's remote server infrastructure enables these operations across process and machine boundaries seamlessly.

---

**Sources:**  
- [packages/playwright-core/src/client/browserType.ts:47-144]()  
- [packages/playwright-core/src/client/browser.ts:34-153]()  
- [docs/src/api/class-browsertype.md]()  
- [docs/src/api/class-browser.md]()  
- [tests/library/browsercontext-cookies.spec.ts:20-41]()  
- [tests/library/browsercontext-storage-state.spec.ts:24-192]()  
- [packages/playwright-core/src/client/browserContext.ts:290-340]()  
- [packages/playwright-core/src/server/browserContext.ts:28-28]()  
- [packages/playwright-core/src/remote/playwrightServer.ts:48-163]()  
- [packages/playwright-core/src/remote/playwrightConnection.ts:33-152]()

---

# Page: Page and Frame Management

# Page and Frame Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api/class-route.md](docs/src/api/class-route.md)
- [docs/src/api/class-webmcp.md](docs/src/api/class-webmcp.md)
- [packages/injected/src/injectedScript.ts](packages/injected/src/injectedScript.ts)
- [packages/playwright-core/src/client/browserContext.ts](packages/playwright-core/src/client/browserContext.ts)
- [packages/playwright-core/src/client/frame.ts](packages/playwright-core/src/client/frame.ts)
- [packages/playwright-core/src/client/locator.ts](packages/playwright-core/src/client/locator.ts)
- [packages/playwright-core/src/client/page.ts](packages/playwright-core/src/client/page.ts)
- [packages/playwright-core/src/client/webmcp.ts](packages/playwright-core/src/client/webmcp.ts)
- [packages/playwright-core/src/server/browserContext.ts](packages/playwright-core/src/server/browserContext.ts)
- [packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts](packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/frameDispatcher.ts](packages/playwright-core/src/server/dispatchers/frameDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/pageDispatcher.ts](packages/playwright-core/src/server/dispatchers/pageDispatcher.ts)
- [packages/playwright-core/src/server/dom.ts](packages/playwright-core/src/server/dom.ts)
- [packages/playwright-core/src/server/frames.ts](packages/playwright-core/src/server/frames.ts)
- [packages/playwright-core/src/server/page.ts](packages/playwright-core/src/server/page.ts)
- [packages/playwright-core/src/server/types.ts](packages/playwright-core/src/server/types.ts)
- [packages/playwright-core/src/server/webmcp.ts](packages/playwright-core/src/server/webmcp.ts)
- [tests/library/browsercontext-expose-function.spec.ts](tests/library/browsercontext-expose-function.spec.ts)
- [tests/library/browsercontext-locale.spec.ts](tests/library/browsercontext-locale.spec.ts)
- [tests/library/browsercontext-timezone-id.spec.ts](tests/library/browsercontext-timezone-id.spec.ts)
- [tests/library/browsertype-launch.spec.ts](tests/library/browsertype-launch.spec.ts)
- [tests/library/channels.spec.ts](tests/library/channels.spec.ts)
- [tests/library/popup.spec.ts](tests/library/popup.spec.ts)
- [tests/library/web-socket.spec.ts](tests/library/web-socket.spec.ts)
- [tests/page/frame-goto.spec.ts](tests/page/frame-goto.spec.ts)
- [tests/page/page-expose-function.spec.ts](tests/page/page-expose-function.spec.ts)
- [tests/page/page-goto.spec.ts](tests/page/page-goto.spec.ts)
- [tests/page/page-request-fulfill.spec.ts](tests/page/page-request-fulfill.spec.ts)
- [tests/page/page-request-intercept.spec.ts](tests/page/page-request-intercept.spec.ts)
- [tests/page/page-wait-for-load-state.spec.ts](tests/page/page-wait-for-load-state.spec.ts)
- [tests/page/page-wait-for-navigation.spec.ts](tests/page/page-wait-for-navigation.spec.ts)
- [tests/page/page-wait-for-url.spec.ts](tests/page/page-wait-for-url.spec.ts)
- [utils/doclint/api_parser.js](utils/doclint/api_parser.js)
- [utils/doclint/documentation.js](utils/doclint/documentation.js)
- [utils/doclint/dotnetXmlDocumentation.js](utils/doclint/dotnetXmlDocumentation.js)
- [utils/doclint/generateDotnetApi.js](utils/doclint/generateDotnetApi.js)
- [utils/generate_types/index.js](utils/generate_types/index.js)
- [utils/markdown.js](utils/markdown.js)

</details>



This document details Playwright's Page and Frame APIs, the server-side `FrameManager` implementation, navigation handling, JavaScript evaluation, initialization scripts, and event mechanics around console messages, dialogs, requests, and popups. It covers the internal architecture and data flow coordinating these components to facilitate multi-frame web automation.

For context on Browser and Context management, see page 3.1. For element interaction with locators, see page 3.3. For network interception, see page 3.4.

## Architecture Overview

Playwright adopts a layered client-server architecture for managing pages and frames:

- **Client API Layer** (`client/page.ts`): Exposes `Page` and `Frame` objects with rich automation APIs.
- **Protocol Layer**: Communicates using channels and dispatchers. The client-side `Page` maps to a server-side `PageDispatcher`, which bridges to the server's `Page` object.
- **Server Layer** (`server/page.ts`, `server/frames.ts`): The `Page` encapsulates a browser tab/window, and a `FrameManager` handles the hierarchical frame tree. `PageDelegate` implementations abstract browser engine specifics.
- **Browser Engine Implementations**: Concrete `PageDelegate` implementations such as `CRPage`, `WKPage`, and `FFPage` provide engine-specific operation logic.

```mermaid
graph TB
    subgraph "Client API (playwright-core/src/client)"
        ClientPage["Page"]
        ClientFrame["Frame"]
        ClientMainFrame["page.mainFrame()"]
        ClientChildFrames["frame.childFrames()"]
    end
    
    subgraph "Protocol Communication"
        PageChannel["PageChannel"]
        FrameChannel["FrameChannel"]
        PageDispatcher["PageDispatcher"]
        FrameDispatcher["FrameDispatcher"]
    end
    
    subgraph "Server Layer (playwright-core/src/server)"
        ServerPage["Page"]
        FrameManager["FrameManager"]
        MainFrame["_mainFrame: Frame"]
        ChildFrame1["Frame (iframe)"]
        ChildFrame2["Frame (iframe)"]
        PageDelegate["PageDelegate Interface"]
    end
    
    subgraph "Browser Implementations"
        CRPage["CRPage"]
        WKPage["WKPage"]
        FFPage["FFPage"]
    end
    
    ClientPage --> PageChannel
    ClientFrame --> FrameChannel
    PageChannel --> PageDispatcher
    FrameChannel --> FrameDispatcher
    
    PageDispatcher --> ServerPage
    FrameDispatcher --> MainFrame
    FrameDispatcher --> ChildFrame1
    FrameDispatcher --> ChildFrame2
    
    ServerPage --> FrameManager
    ServerPage --> PageDelegate
    
    FrameManager --> MainFrame
    MainFrame --> ChildFrame1
    MainFrame --> ChildFrame2
    
    PageDelegate --> CRPage
    PageDelegate --> WKPage
    PageDelegate --> FFPage
    
    ClientMainFrame -.-> ClientFrame
    ClientChildFrames -.-> ClientFrame
```

Sources: [packages/playwright-core/src/server/page.ts:166-180](), [packages/playwright-core/src/server/frames.ts:103-115](), [packages/playwright-core/src/server/page.ts:58-109]()

---

## Frame Tree Structure

The frame architecture supports a tree of frames within each page, reflecting the main document and its iframes.

```mermaid
graph TB
    FrameManager["FrameManager<br/>_page: Page<br/>_frames: Map&lt;frameId, Frame&gt;<br/>_mainFrame: Frame"]
    
    MainFrame["Frame (Main)<br/>_id: 'mainFrameId'<br/>_parentFrame: null<br/>_childFrames: Set&lt;Frame&gt;<br/>_url: 'https://example.com'"]
    
    IFrame1["Frame (IFrame 1)<br/>_id: 'iframe1Id'<br/>_parentFrame: MainFrame<br/>_childFrames: Set&lt;Frame&gt;<br/>_url: 'https://widget.com'"]
    
    IFrame2["Frame (IFrame 2)<br/>_id: 'iframe2Id'<br/>_parentFrame: MainFrame<br/>_childFrames: Set&lt;Frame&gt;<br/>_url: 'https://ads.com'"]
    
    NestedIFrame["Frame (Nested IFrame)<br/>_id: 'nestedId'<br/>_parentFrame: IFrame1<br/>_childFrames: Set&lt;Frame&gt;<br/>_url: 'https://nested.com'"]
    
    FrameManager --> MainFrame
    MainFrame --> IFrame1
    MainFrame --> IFrame2
    IFrame1 --> NestedIFrame
```

The `FrameManager` in the server [`frames.ts`](packages/playwright-core/src/server/frames.ts) maintains the mapping between frame IDs and `Frame` objects, and tracks the main and child frames, their lifecycles, navigation states, and execution contexts.

Sources: [packages/playwright-core/src/server/frames.ts:103-152](), [packages/playwright-core/src/server/frames.ts:456-495]()

---

## Page Lifecycle Overview

Each `Page` instance represents a browser tab or window. The page lifecycle involves construction, initializing the `FrameManager`, creating event listeners, and coordination with the `PageDelegate`.

```mermaid
sequenceDiagram
    participant BC as "BrowserContext"
    participant P as "Page constructor"
    participant FM as "FrameManager"
    participant PD as "PageDelegate"
    participant BrowserImpl as "CRPage/WKPage/FFPage"
    
    BC->>P: new Page(delegate, browserContext)
    activate P
    P->>P: Initialize internal state, helpers, create FrameManager
    activate FM
    FM->>FM: Initialize frame map and main frame reference
    deactivate FM
    P->>P: Setup event listeners and UI components
    deactivate P
    
    Note over BC,BrowserImpl: Browser triggers main frame creation
    BrowserImpl->>FM: frameAttached(mainFrameId, null)
    activate FM
    FM->>FM: Create mainFrame and update frame map
    deactivate FM
    
    P->>P: _markInitialized()
    P->>BC: Emit BrowserContext.Events.Page
```

Sources: [packages/playwright-core/src/server/page.ts:166-210](), [packages/playwright-core/src/server/frames.ts:112-115](), [packages/playwright-core/src/server/frames.ts:153-173]()

---

## Page Methods and Delegate Coordination

The `Page` class methods largely delegate actual browser operations to the `PageDelegate` interface implementation. This abstraction supports different engines and platforms.

| Page Method           | Delegates To                       | Purpose                                      |
|-----------------------|----------------------------------|----------------------------------------------|
| `page.goto(url, options)` | Calls `frame.goto()` → `PageDelegate.navigateFrame()` | Navigate page to a new URL                    |
| `page.reload()`       | `PageDelegate.reload()`           | Reload the current page                       |
| `page.goBack()`       | `PageDelegate.goBack()`           | Navigate backwards in history                 |
| `page.goForward()`    | `PageDelegate.goForward()`        | Navigate forwards in history                  |
| `page.screenshot()`   | `Screenshotter.screenshotPage()` → `PageDelegate.takeScreenshot()` | Capture a screenshot of the page              |
| `page.setViewportSize()` | `PageDelegate.updateEmulatedViewportSize()` | Update viewport size emulation                 |
| `page.close()`        | `PageDelegate.closePage()`        | Close the page/tab                            |
| `page.mainFrame()`    | `FrameManager.mainFrame()`        | Return the main frame of the page             |

Sources: [packages/playwright-core/src/server/page.ts:58-109](), [packages/playwright-core/src/server/frames.ts:133-135]()

---

## Frame Management and Hierarchy

The core frame management logic resides in the server-side `FrameManager` class, defined in [`frames.ts`](packages/playwright-core/src/server/frames.ts).

### FrameManager Core Structure

The `FrameManager` tracks frames in a map keyed by frameId, maintains references to the main frame, console message tags, signal barriers, and active WebSockets, and manages frame sequence numbers for uniqueness.

```mermaid
graph TB
    subgraph "FrameManager State"
        FrameManager["FrameManager"]
        Page["_page: Page"]
        FramesMap["_frames: Map&lt;frameId, Frame&gt;"]
        MainFrameRef["_mainFrame: Frame"]
        SignalBarriers["_signalBarriers: Set&lt;SignalBarrier&gt;"]
        ConsoleTags["_consoleMessageTags: Map&lt;tag, handler&gt;"]
        WebSocketsMap["_webSockets: Map&lt;requestId, WebSocket&gt;"]
        NextFrameSeq["_nextFrameSeq: number"]
    end
    
    FrameManager --> Page
    FrameManager --> FramesMap
    FrameManager --> MainFrameRef
    FrameManager --> SignalBarriers
    FrameManager --> ConsoleTags
    FrameManager --> WebSocketsMap
    FrameManager --> NextFrameSeq
```

Each managed frame holds a unique identifier, maintains a reference to its parent and child frames, tracks URL, name, document readiness and lifecycle states, inflight requests, and execution contexts.

Sources: [packages/playwright-core/src/server/frames.ts:119-190](), [packages/playwright-core/src/server/frames.ts:456-495]()

### Frame Attachment

Frame attachment is triggered by browser events passed to `FrameManager.frameAttached(frameId, parentFrameId)`. If `parentFrameId` is null, a main frame is created or updated; otherwise, a child `Frame` is created and linked in the frame hierarchy.

```mermaid
sequenceDiagram
    participant Browser as "Browser Protocol"
    participant FM as "FrameManager"
    participant MainFrame as "Main Frame"
    participant ChildFrame as "Child Frame"
    participant Page as "Page"
    
    Note over Browser,Page: Main frame creation
    Browser->>FM: frameAttached(mainFrameId, null)
    activate FM
    
    alt Main frame doesn't exist
        FM->>MainFrame: new Frame(page, mainFrameId, null)
        FM->>FM: this._mainFrame = mainFrame
        FM->>FM: this._frames.set(mainFrameId, mainFrame)
    else Main frame exists (cross-process navigation)
        FM->>FM: Update _mainFrame._id = mainFrameId
        FM->>FM: this._frames.delete(oldMainFrameId)
        FM->>FM: this._frames.set(mainFrameId, _mainFrame)
    end
    
    deactivate FM
    
    Note over Browser,Page: Child frame (iframe) creation
    Browser->>FM: frameAttached(iframeId, mainFrameId)
    activate FM
    
    FM->>FM: parentFrame = _frames.get(mainFrameId)
    FM->>ChildFrame: new Frame(page, iframeId, parentFrame)
    FM->>FM: this._frames.set(iframeId, childFrame)
    FM->>MainFrame: parentFrame._childFrames.add(childFrame)
    FM->>Page: emit FrameAttached event
    
    deactivate FM
```

Sources: [packages/playwright-core/src/server/frames.ts:153-190](), [packages/playwright-core/src/server/frames.ts:479-495]()

### Frame Navigation and Document Management

Frame navigation manages lifecycle from requested navigation to commit or abort, handling both same-document and cross-document navigations.

- `frameRequestedNavigation(frameId, documentId, request)`: Marks a pending document navigation with associated network request.
- `frameCommittedNewDocumentNavigation(frameId, url, name, documentId, init)`: Commits a cross-document navigation, updating the current document, URL, name, and clears child frames.
- `frameCommittedSameDocumentNavigation(frameId, url, name)`: Handles navigations like hash changes or `history.pushState`.
- `frameAbortedNavigation(frameId, error)`: Handles navigation failures and restores previous state.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Frame as "Frame"
    participant FM as "FrameManager"
    participant PD as "PageDelegate"
    participant Proto as "Browser Protocol"
    
    User->>Frame: frame.goto(url, options)
    
    Frame->>PD: navigateFrame(frame, url, referer)
    activate PD
    PD->>Proto: Browser navigation command
    Proto-->>PD: GotoResult with documentId
    deactivate PD
    
    Proto->>FM: frameRequestedNavigation(frameId, documentId)
    activate FM
    FM->>Frame: setPendingDocument(request)
    deactivate FM
    
    Proto->>FM: frameCommittedNewDocumentNavigation(frameId, url, name, documentId, initial)
    activate FM
    FM->>Frame: update _currentDocument, clear pending
    FM->>Frame: clear lifecycle events, remove child frames
    deactivate FM
    
    Proto->>FM: frameLifecycleEvent(frameId, 'load')
    FM->>Frame: _onLifecycleEvent('load')
    
    Frame-->>User: Return navigation response
```

Sources: [packages/playwright-core/src/server/frames.ts:196-284](), [packages/playwright-core/src/server/frames.ts:623-683]()

### Frame Lifecycle States

Frames track lifecycle events such as `'domcontentloaded'`, `'load'`, and network idle status in a set `_firedLifecycleEvents`. This state machine is used for navigation waiting and state management.

```mermaid
stateDiagram-v2
    [*] --> Attached: frameAttached()
    Attached --> Commit: Navigation starts
    
    Commit --> DOMContentLoaded: _onLifecycleEvent('domcontentloaded')
    Commit --> Load: _onLifecycleEvent('load')
    
    DOMContentLoaded --> Load: load event fires
    Load --> NetworkIdleCheck: Check network idle
    
    NetworkIdleCheck --> NetworkIdle: _recalculateNetworkIdle()
    
    Commit --> SameDocumentNav: frameCommittedSameDocumentNavigation()
    SameDocumentNav --> Load
```

Sources: [packages/playwright-core/src/server/frames.ts:498-519](), [packages/playwright-core/src/server/frames.ts:575-595]()

---

## Execution Contexts in Frames

Frames expose execution contexts per world: the `'main'` world for page scripts, and the `'utility'` world for Playwright’s injected helper scripts and locators.

The structure for context management per frame:

```mermaid
graph TB
    Frame["Frame"]
    
    subgraph "Execution Contexts"
        ContextDataMap["_contextData: Map&lt;World, ContextData&gt;"]
        MainWorld["'main' world (page scripts)"]
        UtilityWorld["'utility' world (Playwright injected)"]
    end
    
    subgraph "ContextData Struct"
        ContextPromise["contextPromise: ManualPromise"]
        Context["context: dom.FrameExecutionContext | null"]
    end
    
    Frame --> ContextDataMap
    ContextDataMap --> MainWorld
    ContextDataMap --> UtilityWorld
    
    MainWorld --> ContextPromise
    MainWorld --> Context
    UtilityWorld --> ContextPromise
    UtilityWorld --> Context
```

`FrameExecutionContext` (`dom.ts`) manages the actual JS execution context corresponding to each frame world, supporting evaluation of scripts and handles for JS objects.

Sources: [packages/playwright-core/src/server/frames.ts:460-484](), [packages/playwright-core/src/server/dom.ts:62-130]()

---

## Page Delegate Pattern

The `PageDelegate` interface defines the platform/browser-specific operations that `Page` relies on internally. Implementations (`CRPage`, `WKPage`, `FFPage`) handle the low-level protocol calls to drive Chromium, WebKit, or Firefox.

Key `PageDelegate` methods include:

| Method                           | Purpose                         | Source                              |
|---------------------------------|--------------------------------|-----------------------------------|
| `navigateFrame(frame, url, referrer)` | Initiate navigation on frame  | [packages/playwright-core/src/server/page.ts:72-72]()   |
| `takeScreenshot(progress, ...)`  | Capture page screenshot        | [packages/playwright-core/src/server/page.ts:81-81]()   |
| `updateExtraHTTPHeaders()`       | Sync custom HTTP headers       | [packages/playwright-core/src/server/page.ts:73-73]()   |
| `closePage(runBeforeUnload: boolean)` | Close the browser tab        | [packages/playwright-core/src/server/page.ts:70-70]()   |
| `reload()`, `goBack()`, `goForward()` | Control browser navigation   | [packages/playwright-core/src/server/page.ts:64-67]()   |

This delegation allows the shared `Page` code to operate uniformly regardless of browser engine differences.

Sources: [packages/playwright-core/src/server/page.ts:58-112]()

---

## Page State Management

The `Page` class maintains internal state fields governing lifecycle, emulated viewport and media, extra headers, initialization scripts, and frame management.

| Property           | Type                                   | Purpose                               |
|--------------------|--------------------------------------|-------------------------------------|
| `_lifecycle`        | `'open' | 'crashed' | 'closed'`      | Tracks page lifecycle state          |
| `_emulatedSize`     | `EmulatedSize | undefined`           | Emulated viewport and screen sizes  |
| `_extraHTTPHeaders` | `HeadersArray | undefined`            | Custom HTTP headers for requests    |
| `initScripts`       | `InitScript[]`                       | Scripts injected into all documents  |
| `frameManager`      | `FrameManager`                      | Manages frames and their states     |

These are used to control page interactions, navigate reloads, apply emulation settings, and coordinate frame lifecycle updates.

Sources: [packages/playwright-core/src/server/page.ts:169-193]()

### WaitUntil Lifecycle Options

Navigation and wait methods honor standard lifecycle states usable as 'waitUntil' options in navigation APIs:

| Option         | Description                                    |
|----------------|------------------------------------------------|
| `'load'`       | Wait for the page `load` event to fire          |
| `'domcontentloaded'` | Wait for DOMContentLoaded event                 |
| `'networkidle'` | **Deprecated** - wait until no network connections for 500ms |
| `'commit'`     | Wait until network response is received and document started loading |

These control navigation methods like `page.goto()`, influencing when promises resolve.

Sources: [docs/src/api/params.md:1-8]()

---

## JavaScript Evaluation and Initialization Scripts

### JavaScript Evaluation

Playwright supports evaluating JavaScript expressions or functions on frames, either returning raw values or handles to JS objects.

**Evaluation Flow:**

```mermaid
sequenceDiagram
    participant Client as "Client Page"
    participant Dispatcher as "PageDispatcher"
    participant Server as "Server Page"
    participant JS as "JavaScript Engine"
    
    Client->>Dispatcher: evaluate(expression, arg)
    Dispatcher->>Server: mainFrame().evaluate(expression, arg)
    Server->>JS: evaluateInContext(context, expression, arg)
    JS-->>Server: Result (Serializable)
    Server-->>Dispatcher: Result
    Dispatcher-->>Client: Result
```

Evaluation can be done in different `world`s — the main page context or the isolated utility context, which injects Playwright scripts to support locators, strict mode errors, and helpers.

### Initialization Scripts (InitScript)

Initialization scripts are JavaScript snippets injected into every frame before page scripts run. This mechanism is used to set up global utilities, bindings, or monitoring scripts.

- `BrowserContext` tracks a list of registered `InitScript`s.
- `Page` applies these scripts on new document load via the `PageDelegate`.
- Scripts are injected early to ensure robust instrumentation and API exposure.

Sources: [packages/playwright-core/src/server/browserContext.ts:112-113](), [packages/playwright-core/src/server/page.ts:68-69](), [packages/playwright-core/src/server/frames.ts:462-481]()

---

## Event Handling

`Page` and `BrowserContext` provide extensive event infrastructure for observing browser behavior, user interactions, navigation, and network activity.

### Important Events and Their Description

| Event          | Description                                          | Source                                   |
|----------------|------------------------------------------------------|------------------------------------------|
| `console`      | Console API messages emitted by the page or workers | [packages/playwright-core/src/server/page.ts:131-157]() |
| `dialog`       | JavaScript dialogs (alert, confirm, prompt) fired    | [packages/playwright-core/src/server/browserContext.ts:123-123]() |
| `request`      | Network request initiated                            | [packages/playwright-core/src/server/browserContext.ts:58-58]() |
| `popup`        | New popup window/tab opened                          | [packages/playwright-core/src/client/page.ts:150-151]() |

Events originating from workers, frames, and network are propagated with appropriate bubbling to the relevant page and context event emitters, enabling reactive scripting and automation workflows.

Sources: [packages/playwright-core/src/server/page.ts:131-157](), [packages/playwright-core/src/server/browserContext.ts:51-91]()

---

This page consolidates the detailed technical mechanics of Playwright's Page and Frame management systems, providing the foundational understanding required to work with multitask browsing pages and their complex frame hierarchies. It outlines key classes and coordination between client APIs, dispatchers, and server implementations facilitating cross-browser automation.

---

# Sources

- packages/playwright-core/src/server/frames.ts:1-191  
- packages/playwright-core/src/server/page.ts:1-154  
- packages/playwright-core/src/server/browserContext.ts:1-159  
- packages/playwright-core/src/server/dom.ts:1-130  
- packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:1-139  
- packages/playwright-core/src/client/page.ts:48-153

---

# Page: Locator and Element Interactions

# Locator and Element Interactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/actionability.md](docs/src/actionability.md)
- [docs/src/aria-snapshots.md](docs/src/aria-snapshots.md)
- [packages/injected/src/ariaSnapshot.ts](packages/injected/src/ariaSnapshot.ts)
- [packages/injected/src/domUtils.ts](packages/injected/src/domUtils.ts)
- [packages/injected/src/roleSelectorEngine.ts](packages/injected/src/roleSelectorEngine.ts)
- [packages/injected/src/roleUtils.ts](packages/injected/src/roleUtils.ts)
- [packages/injected/src/selectorGenerator.ts](packages/injected/src/selectorGenerator.ts)
- [packages/isomorphic/locatorGenerators.ts](packages/isomorphic/locatorGenerators.ts)
- [packages/isomorphic/locatorParser.ts](packages/isomorphic/locatorParser.ts)
- [packages/isomorphic/locatorUtils.ts](packages/isomorphic/locatorUtils.ts)
- [packages/isomorphic/selectorParser.ts](packages/isomorphic/selectorParser.ts)
- [packages/playwright-core/src/DEPS.list](packages/playwright-core/src/DEPS.list)
- [packages/playwright-core/src/server/bidi/bidiInput.ts](packages/playwright-core/src/server/bidi/bidiInput.ts)
- [packages/playwright-core/src/server/chromium/crDragDrop.ts](packages/playwright-core/src/server/chromium/crDragDrop.ts)
- [packages/playwright-core/src/server/chromium/crInput.ts](packages/playwright-core/src/server/chromium/crInput.ts)
- [packages/playwright-core/src/server/firefox/ffInput.ts](packages/playwright-core/src/server/firefox/ffInput.ts)
- [packages/playwright-core/src/server/input.ts](packages/playwright-core/src/server/input.ts)
- [packages/playwright-core/src/server/usKeyboardLayout.ts](packages/playwright-core/src/server/usKeyboardLayout.ts)
- [packages/playwright-core/src/server/webkit/wkInput.ts](packages/playwright-core/src/server/webkit/wkInput.ts)
- [packages/playwright/src/matchers/toMatchAriaSnapshot.ts](packages/playwright/src/matchers/toMatchAriaSnapshot.ts)
- [packages/playwright/src/runner/rebase.ts](packages/playwright/src/runner/rebase.ts)
- [tests/assets/axe-core/accessible-text.js](tests/assets/axe-core/accessible-text.js)
- [tests/assets/drag-n-drop.html](tests/assets/drag-n-drop.html)
- [tests/library/browsertype-launch-server.spec.ts](tests/library/browsertype-launch-server.spec.ts)
- [tests/library/hit-target.spec.ts](tests/library/hit-target.spec.ts)
- [tests/library/locator-generator.spec.ts](tests/library/locator-generator.spec.ts)
- [tests/library/locator-parser.spec.ts](tests/library/locator-parser.spec.ts)
- [tests/library/role-utils.spec.ts](tests/library/role-utils.spec.ts)
- [tests/library/selector-generator.spec.ts](tests/library/selector-generator.spec.ts)
- [tests/page/elementhandle-convenience.spec.ts](tests/page/elementhandle-convenience.spec.ts)
- [tests/page/elementhandle-scroll-into-view.spec.ts](tests/page/elementhandle-scroll-into-view.spec.ts)
- [tests/page/elementhandle-wait-for-element-state.spec.ts](tests/page/elementhandle-wait-for-element-state.spec.ts)
- [tests/page/page-add-locator-handler.spec.ts](tests/page/page-add-locator-handler.spec.ts)
- [tests/page/page-aria-snapshot-ai.spec.ts](tests/page/page-aria-snapshot-ai.spec.ts)
- [tests/page/page-aria-snapshot.spec.ts](tests/page/page-aria-snapshot.spec.ts)
- [tests/page/page-click-scroll.spec.ts](tests/page/page-click-scroll.spec.ts)
- [tests/page/page-click-timeout-1.spec.ts](tests/page/page-click-timeout-1.spec.ts)
- [tests/page/page-click-timeout-4.spec.ts](tests/page/page-click-timeout-4.spec.ts)
- [tests/page/page-click.spec.ts](tests/page/page-click.spec.ts)
- [tests/page/page-drag.spec.ts](tests/page/page-drag.spec.ts)
- [tests/page/page-event-load.spec.ts](tests/page/page-event-load.spec.ts)
- [tests/page/page-fill.spec.ts](tests/page/page-fill.spec.ts)
- [tests/page/page-keyboard.spec.ts](tests/page/page-keyboard.spec.ts)
- [tests/page/page-mouse.spec.ts](tests/page/page-mouse.spec.ts)
- [tests/page/page-strict.spec.ts](tests/page/page-strict.spec.ts)
- [tests/page/page-wait-for-request.spec.ts](tests/page/page-wait-for-request.spec.ts)
- [tests/page/page-wait-for-selector-1.spec.ts](tests/page/page-wait-for-selector-1.spec.ts)
- [tests/page/page-wait-for-selector-2.spec.ts](tests/page/page-wait-for-selector-2.spec.ts)
- [tests/page/selectors-frame.spec.ts](tests/page/selectors-frame.spec.ts)
- [tests/page/selectors-role.spec.ts](tests/page/selectors-role.spec.ts)
- [tests/page/to-match-aria-snapshot.spec.ts](tests/page/to-match-aria-snapshot.spec.ts)
- [tests/page/wheel.spec.ts](tests/page/wheel.spec.ts)
- [tests/playwright-test/aria-snapshot-file.spec.ts](tests/playwright-test/aria-snapshot-file.spec.ts)
- [tests/playwright-test/update-aria-snapshot.spec.ts](tests/playwright-test/update-aria-snapshot.spec.ts)

</details>



This page covers the `Locator` and `FrameLocator` client APIs, the internal selector syntax, cross-language locator code generation, the injected script powering in-page element resolution, the `ElementHandle` API, input interactions, and Playwright’s actionability checks.

For related topics, see [3.2. Page and Frame Management]() for navigation/lifecycle, and [4.4. Assertions and Expectations]() for locator assertions. The recorded test code and selectors usage is described in [5.1. Recorder and Code Generation]().

---

## The Locator API

`Locator` ([packages/playwright-core/src/client/locator.ts:49-469]()) is the primary abstraction for finding and interacting with elements. It is lazy and stateless—holding a serialized selector string and a `Frame` reference, but not resolving elements immediately. Each user action triggers resolution fresh from the DOM, enabling robust auto-waiting and resilience against dynamic page changes.

### Key Properties and Methods

- `_frame`: The `Frame` in which the locator resolves ([packages/playwright-core/src/client/locator.ts:50-50]()).
- `_selector`: The serialized selector string, built from multiple selector parts separated by `>>` ([packages/playwright-core/src/client/locator.ts:51-51]()).

| Method                    | Description                                                            |
|---------------------------|------------------------------------------------------------------------|
| `click(options)`           | Click the element found by this locator.                               |
| `fill(value, options)`     | Fill a form control element matching this locator.                     |
| `getByRole(role, options)`| Return locator filtered by ARIA role and accessible name/description. |
| `locator(selectorOrLocator)` | Refine to nested elements matching specified selector or locator.    |
| `filter(options)`          | Filter by text content, visibility, or presence of other locators.    |
| `nth(index)`               | Select the nth matching element.                                       |
| `and(locator)`             | Combine with another locator using boolean AND.                        |
| `or(locator)`              | Combine with another locator using boolean OR.                         |
| `frameLocator(selector)`  | Create a `FrameLocator` scoped inside an iframe matching selector.      |
| `elementHandle(options)`  | Return a direct handle to the DOM element found by this locator.        |
| `evaluate(fn)`            | Evaluate a function in page context on the located element(s).          |
| `screenshot(options)`     | Capture a screenshot of the element.                                    |
| `ariaSnapshot(options)`  | Generate an accessibility snapshot of the element subtree.              |
| `drop(payload)`           | Simulate drag-and-drop of data onto the element.                        |

### Locator and FrameLocator Relationship Diagram

```mermaid
classDiagram
    class Locator {
        +_frame: Frame
        +_selector: string
        +click(options)
        +fill(value, options)
        +getByRole(role, options) Locator
        +locator(selectorOrLocator) Locator
        +filter(options) Locator
        +nth(index) Locator
        +and(locator) Locator
        +or(locator) Locator
        +frameLocator(selector) FrameLocator
        +elementHandle(options) ElementHandle
        +evaluate(fn) any
        +screenshot(options) Buffer
        +ariaSnapshot(options) string
        +drop(payload)
        -_withElement(task, options)
    }
    class FrameLocator {
        -_frame: Frame
        -_frameSelector: string
        +locator(selectorOrLocator) Locator
        +getByRole(role, options) Locator
        +owner() Locator
        +frameLocator(selector) FrameLocator
        +nth(index) FrameLocator
    }
    class ElementHandle {
        +click(options)
        +fill(value, options)
        +screenshot(options) Buffer
        +evaluate(fn) any
        +boundingBox() Rect
        +ownerFrame() Frame
    }
    Locator --> FrameLocator : "frameLocator()"
    FrameLocator --> Locator : "locator()"
    Locator --> ElementHandle : "elementHandle()"
```

Sources:  
[packages/playwright-core/src/client/locator.ts:49-469](),  
[packages/playwright-core/src/client/elementHandle.ts:35-300](),  
[docs/src/locators.md:8-121]()

---

## Built-in Locator Factory Methods

These are methods available on `Page`, `Frame`, and `Locator`, constructed as user-friendly, descriptive selectors to make tests readable and resilient:

| Factory Method             | Internal Selector Engine              | Matches By                          |
|---------------------------|-------------------------------------|-----------------------------------|
| `getByRole(role, options)`| `internal:role`                     | ARIA role + accessible name       |
| `getByText(text, options)`| `internal:text`                     | Visible text content               |
| `getByLabel(text, options)`| `internal:label`                   | Associated `<label>` element text |
| `getByPlaceholder(text, options)`| `internal:attr[placeholder]`  | Placeholder attribute             |
| `getByAltText(text, options)`| `internal:attr[alt]`              | Alternate text attribute          |
| `getByTitle(text, options)`| `internal:attr[title]`             | Title attribute                   |
| `getByTestId(id)`          | `internal:testid`                   | Configurable test id attribute    |
| `locator(selector)`        | CSS, XPath, or custom engine string| Raw selector string               |

Sources:  
[packages/playwright-core/src/client/locator.ts:168-198](),  
[packages/playwright-core/src/server/frameSelectors.ts:32-48](),  
[docs/src/locators.md:13-31]()

---

## Locator Composition and Filtering

The internal selector string syntax supports composing locators via filter clauses and logical expressions, appended using the `>>` separator.

| Method                | Selector Suffix Added                        |
|-----------------------|---------------------------------------------|
| `filter({ hasText })` | `>> internal:has-text=...`                   |
| `filter({ hasNotText })`| `>> internal:has-not-text=...`              |
| `filter({ has: locator })` | `>> internal:has=...`                      |
| `filter({ hasNot: locator })`| `>> internal:has-not=...`                |
| `filter({ visible: true })`| `>> visible=true`                         |
| `nth(n)`              | `>> nth=n`                                   |
| `first()`             | `>> nth=0`                                   |
| `last()`              | `>> nth=-1`                                  |
| `and(locator)`        | `>> internal:and=...`                         |
| `or(locator)`         | `>> internal:or=...`                          |
| `locator(otherLocator)`| `>> internal:chain=...`                        |

These refinements are chainable and support complex querying with logical combinations and visibility filters.

Sources:  
[packages/playwright-core/src/client/locator.ts:58-79](),  
[packages/playwright-core/src/client/locator.ts:160-245](),  
[docs/src/locators.md:152-188]()

---

## FrameLocator

The `FrameLocator` abstraction ([packages/playwright-core/src/client/locator.ts:405-469]()) scopes operations inside an iframe’s document. It achieves iframe entry with the `internal:control=enter-frame` selector engine.

Usage example:

```js
page.frameLocator('#my-frame').getByRole('button', { name: 'Sign in' });
```

This corresponds to the selector:

```
#my-frame >> internal:control=enter-frame >> internal:role=button[name="Sign in"]
```

`FrameLocator.owner()` returns a `Locator` targeting the iframe element itself (not inside its document). You can nest multiple `frameLocator()` calls to target nested frames.

Sources:  
[packages/playwright-core/src/client/locator.ts:405-469](),  
[docs/src/locators.md:154-188]()

---

## Internal Selector Syntax and Parsing

Selectors are strings composed of multiple selector parts separated by `>>`. Each part has an engine name and a body string describing the criteria.

### Common Built-in Selector Engines

The server-side `Selectors` class manages registered selector engines ([packages/playwright-core/src/server/frameSelectors.ts:23-96]()):

| Engine Name           | Description                                             |
|-----------------------|---------------------------------------------------------|
| `css` / `xpath`       | Standard CSS or XPath selectors                          |
| `text`                | Case-insensitive, loose text matching                    |
| `internal:role`       | Matches elements by ARIA role and accessible name        |
| `internal:attr`       | Matches by attributes like placeholder, alt, title      |
| `internal:testid`     | Matches configurable test id attributes                   |
| `internal:has` / `has-not`| Filters by presence or absence of descendant elements  |
| `internal:control`    | Frame control like `enter-frame`                          |
| `internal:and` / `or` | Boolean composition selectors                             |

### Selector Parser and Stringifier

The isomorphic utility in [packages/isomorphic/selectorParser.ts]() provides:

- `parseSelector(selector: string): ParsedSelector`
- `stringifySelector(parsed: ParsedSelector): string`
- `visitAllSelectorParts(parsed: ParsedSelector, visitorFunc)`

This parser operates identically in Node.js and the injected browser script, enabling consistent selector handling at all layers.

Sources:  
[packages/playwright-core/src/server/frameSelectors.ts:23-96](),  
[packages/injected/src/injectedScript.ts:27-32](),  
[packages/isomorphic/selectorParser.ts:1-100]()

---

## Cross-Language Locator Code Generation

To make test scripts idiomatic in JavaScript, Python, Java, and C#, Playwright provides a cross-language locator code generator.

The core function is:

```ts
asLocator(language: string, selector: string): string
```

from [packages/isomorphic/locatorGenerators.ts](), which converts internal selectors into user-friendly, language-specific API calls.

Example generated code for a locator matching a button by ARIA role and name:

| Language  | Generated Locator Code                                  |
|-----------|--------------------------------------------------------|
| JavaScript| `getByRole('button', { name: 'Sign in' })`              |
| Python    | `get_by_role('button', name='Sign in')`                 |
| Java      | `getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Sign in"))` |
| C#        | `GetByRole(AriaRole.Button, new() { Name = "Sign in" })` |

### Locator Generation Flow Diagram

```mermaid
flowchart TD
    subgraph "Natural Language / User Input Space"
        UserAction["User records action in browser"]
        SelectorStr["Internal Selector: 'internal:role=button[name=\"Sign in\"]'"]
    end

    subgraph "Code Entity Space (packages/isomorphic/locatorGenerators.ts)"
        Generator["asLocator(language, selector)"]
        JSFactory["JavaScript Output"]
        PYFactory["Python Output"]
        JavaFactory["Java Output"]
        CSFactory["CSharp Output"]
    end

    UserAction --> SelectorStr
    SelectorStr --> Generator
    Generator --> JSFactory --> JSOutput["getByRole('button', { name: 'Sign in' })"]
    Generator --> PYFactory --> PYOutput["get_by_role('button', name='Sign in')"]
    Generator --> JavaFactory --> JavaOutput["getByRole(AriaRole.BUTTON, ...)"]
    Generator --> CSFactory --> CSOutput["GetByRole(AriaRole.Button, ...)"]
```

Sources:  
[tests/library/locator-generator.spec.ts:25-48](),  
[packages/isomorphic/locatorGenerators.ts:1-100](),  
[tests/library/locator-generator.spec.ts:50-168]()

---

## In-Page Element Resolution (Injected Script)

Element resolution, accessibility snapshotting, selector matching, and actionability checks happen inside the browser via an injected script instance.

### InjectedScript Core

The `InjectedScript` class ([packages/injected/src/injectedScript.ts:90-147]()) runs inside the page's main or isolated realm. It manages:

- Selector engines registry.
- Selector evaluator (`SelectorEvaluatorImpl`) performing DOM element matches.
- Accessibility snapshot generation (ARIA tree).
- Actionability checks (e.g., whether an element is visible, stable, enabled).
- Hit target interception for reliable clicking.
- Text normalization and DOM utilities.

### Accessibility (ARIA) Snapshots

- The function `generateAriaTree(rootElement: Element, options)` ([packages/injected/src/ariaSnapshot.ts:81-162]()) walks the DOM subtree generating a tree of ARIA nodes with roles, names, states, and computed bounding boxes.
- It supports modes like `ai`, `default`, `codegen`, and `autoexpect` to tune output for different purposes.
- Each element can be assigned a unique `aria-ref` to support references in locators and assertions.
- Snapshots can include bounding box info and visibility filters based on ARIA or computed styles.

### Role and Accessible Name Detection

- The file [packages/injected/src/roleUtils.ts]() implements W3C ARIA naming and role detection algorithms.
- Functions like `getElementAccessibleNameText` and `getAriaRole` read ARIA attributes and heuristics to determine the accessible name and role of elements.
- These are used by internal selector engines (e.g., `internal:role`) and aria snapshot generators.

### Selector Generation

- [packages/injected/src/selectorGenerator.ts]() produces selectors that uniquely identify elements, preferring ARIA roles and names, text, and attributes.
- This supports the Recorder and locator code generation pipeline.

### Resolution Flow Diagram

```mermaid
flowchart LR
    subgraph "Server Space (Node.js)"
        ServerFrame["packages/playwright-core/src/client/frame.ts"]
        SelectorQuery["frame._channel.waitForSelector()"]
    end

    subgraph "Browser Space (Injected Script)"
        InjectedScript["packages/injected/src/injectedScript.ts"]
        Evaluator["SelectorEvaluatorImpl"]
        RoleUtils["packages/injected/src/roleUtils.ts"]
        DOM["DOM Elements"]
    end

    ServerFrame -- "Calls waitForSelector" --> SelectorQuery
    SelectorQuery -- "IPC Protocol Request" --> InjectedScript
    InjectedScript --> Evaluator
    Evaluator --> RoleUtils
    RoleUtils --> DOM
```

Sources:  
[packages/injected/src/injectedScript.ts:90-147](),  
[packages/injected/src/ariaSnapshot.ts:81-162](),  
[packages/injected/src/roleUtils.ts:23-120](),  
[packages/injected/src/selectorGenerator.ts:1-150]()

---

## Element Interactions

### Screenshot Capture

- `ElementHandle.screenshot()` ([packages/playwright-core/src/client/elementHandle.ts:233-255]()) captures an image of the element.
- The implementation hides blinking carets and disables animations prior to capture to ensure stable screenshots.
- Screenshots can be clipped to the element's bounding box or user-defined rectangles.

### Keyboard and Mouse Input

- `Locator.fill(value)` fills input, textarea, or editable elements. It clears existing content, focuses the element, then types the new value ([packages/playwright-core/src/client/locator.ts:153-155]()).
- Keyboard input is dispatched using the Input API in the server per browser binding ([packages/playwright-core/src/server/input.ts] and chrom*, ff*, wk* input files).
- Mouse actions, clicks, drags dispatch via the input pipelines with actionability checks ensuring the element is visible, enabled, and stable.

### Drag and Drop

- `Locator.drop(payload)` simulates drag-and-drop of complex data, including files ([packages/playwright-core/src/client/locator.ts:137-139]()).
- Drag-and-drop uses a synthetic `DataTransfer` object compatible with the browser’s event model.

### File Inputs and Select Options

- `Locator.setInputFiles(files)` sets files on `<input type="file">` controls; supports string paths and `FilePayload` objects ([packages/playwright-core/src/client/locator.ts:290-292]()).
- `Locator.selectOption(values)` selects options in `<select>` by value, label, or index ([packages/playwright-core/src/client/locator.ts:282-284]()).

Sources:  
[packages/playwright-core/src/client/elementHandle.ts:233-255](),  
[packages/playwright-core/src/client/locator.ts:137-139](),  
[packages/playwright-core/src/client/locator.ts:153-155](),  
[packages/playwright-core/src/client/locator.ts:282-292](),  
[docs/src/api/params.md:137-156]()

---

# Summary

The Locator and Element Interactions subsystem in Playwright encompasses:

- Rich, composable selector syntax with filtering and boolean logic.
- Lazy resolution powered by an injected browser script providing accessibility-aware matching and stable selection.
- Cross-language locator code generation for test writing and Recorder integration.
- Accessibility snapshots to facilitate ARIA role/name-based testing and snapshot assertions.
- Comprehensive interaction APIs for click, fill, drag-and-drop, keyboard/mouse input, file uploads, and screenshots.
- Deep integration between the client, server, and injected script layers through IPC and selector engines.

These components work together to provide a powerful, fluent, and robust interface for automated web interactions and testing.

Sources:  
[packages/playwright-core/src/client/locator.ts](),  
[packages/playwright-core/src/client/elementHandle.ts](),  
[packages/injected/src/injectedScript.ts](),  
[packages/injected/src/ariaSnapshot.ts](),  
[packages/injected/src/roleUtils.ts](),  
[packages/injected/src/selectorGenerator.ts](),  
[packages/playwright-core/src/server/frameSelectors.ts](),  
[packages/isomorphic/selectorParser.ts](),  
[packages/isomorphic/locatorGenerators.ts](),  
[tests/library/locator-generator.spec.ts:25-168](),  
[tests/page/page-aria-snapshot-ai.spec.ts](),  
[docs/src/locators.md]()

---

# Page: Network Interception

# Network Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api/class-worker.md](docs/src/api/class-worker.md)
- [packages/isomorphic/cssTokenizer.ts](packages/isomorphic/cssTokenizer.ts)
- [packages/isomorphic/imageUtils.ts](packages/isomorphic/imageUtils.ts)
- [packages/playwright-core/src/client/android.ts](packages/playwright-core/src/client/android.ts)
- [packages/playwright-core/src/client/dialog.ts](packages/playwright-core/src/client/dialog.ts)
- [packages/playwright-core/src/client/electron.ts](packages/playwright-core/src/client/electron.ts)
- [packages/playwright-core/src/client/network.ts](packages/playwright-core/src/client/network.ts)
- [packages/playwright-core/src/client/waiter.ts](packages/playwright-core/src/client/waiter.ts)
- [packages/playwright-core/src/client/worker.ts](packages/playwright-core/src/client/worker.ts)
- [packages/playwright-core/src/server/bidi/bidiNetworkManager.ts](packages/playwright-core/src/server/bidi/bidiNetworkManager.ts)
- [packages/playwright-core/src/server/chromium/crNetworkManager.ts](packages/playwright-core/src/server/chromium/crNetworkManager.ts)
- [packages/playwright-core/src/server/chromium/crServiceWorker.ts](packages/playwright-core/src/server/chromium/crServiceWorker.ts)
- [packages/playwright-core/src/server/dispatchers/webSocketRouteDispatcher.ts](packages/playwright-core/src/server/dispatchers/webSocketRouteDispatcher.ts)
- [packages/playwright-core/src/server/firefox/ffNetworkManager.ts](packages/playwright-core/src/server/firefox/ffNetworkManager.ts)
- [packages/playwright-core/src/server/network.ts](packages/playwright-core/src/server/network.ts)
- [packages/playwright-core/src/server/webkit/wkInterceptableRequest.ts](packages/playwright-core/src/server/webkit/wkInterceptableRequest.ts)
- [packages/playwright-core/src/server/webkit/wkProvisionalPage.ts](packages/playwright-core/src/server/webkit/wkProvisionalPage.ts)
- [packages/utils/image_tools/compare.ts](packages/utils/image_tools/compare.ts)
- [tests/bidi/expectations/bidi-chromium-library.txt](tests/bidi/expectations/bidi-chromium-library.txt)
- [tests/config/proxy.ts](tests/config/proxy.ts)
- [tests/config/testserver/index.ts](tests/config/testserver/index.ts)
- [tests/image_tools/unit.spec.ts](tests/image_tools/unit.spec.ts)
- [tests/library/browsercontext-network-event.spec.ts](tests/library/browsercontext-network-event.spec.ts)
- [tests/library/browsercontext-proxy.spec.ts](tests/library/browsercontext-proxy.spec.ts)
- [tests/library/browsercontext-route.spec.ts](tests/library/browsercontext-route.spec.ts)
- [tests/library/favicon.spec.ts](tests/library/favicon.spec.ts)
- [tests/library/fetch-proxy.spec.ts](tests/library/fetch-proxy.spec.ts)
- [tests/library/page-close.spec.ts](tests/library/page-close.spec.ts)
- [tests/library/proxy.spec.ts](tests/library/proxy.spec.ts)
- [tests/library/route-web-socket.spec.ts](tests/library/route-web-socket.spec.ts)
- [tests/page/page-autowaiting-basic.spec.ts](tests/page/page-autowaiting-basic.spec.ts)
- [tests/page/page-basic.spec.ts](tests/page/page-basic.spec.ts)
- [tests/page/page-event-network.spec.ts](tests/page/page-event-network.spec.ts)
- [tests/page/page-event-request.spec.ts](tests/page/page-event-request.spec.ts)
- [tests/page/page-filechooser.spec.ts](tests/page/page-filechooser.spec.ts)
- [tests/page/page-network-idle.spec.ts](tests/page/page-network-idle.spec.ts)
- [tests/page/page-network-request.spec.ts](tests/page/page-network-request.spec.ts)
- [tests/page/page-network-response.spec.ts](tests/page/page-network-response.spec.ts)
- [tests/page/page-request-continue.spec.ts](tests/page/page-request-continue.spec.ts)
- [tests/page/page-route.spec.ts](tests/page/page-route.spec.ts)
- [tests/page/page-set-extra-http-headers.spec.ts](tests/page/page-set-extra-http-headers.spec.ts)
- [tests/third_party/proxy/LICENSE](tests/third_party/proxy/LICENSE)
- [tests/third_party/proxy/README.md](tests/third_party/proxy/README.md)
- [tests/third_party/proxy/index.ts](tests/third_party/proxy/index.ts)

</details>



## Purpose and Scope

This document describes Playwright's network interception subsystem that enables monitoring and modification of browser network traffic including HTTP(S) and WebSocket communications. It covers the `Route`, `Request`, and `Response` APIs used to intercept and modify requests and responses, including the `page.route()` and `browserContext.route()` methods. The document details the browser-specific `NetworkManager` implementations for Chromium, Firefox, WebKit, and BiDi, WebSocket routing mechanisms, HAR (HTTP Archive) recording and replay capabilities, and interception of requests originating from service workers.

---

## Network Request Routing

Network request routing allows interception of navigations, fetches, and other network activities to perform actions such as aborting, continuing with overrides, or fulfilling with custom responses.

### Route Handler Registration

Users register route handlers through `page.route(url, handler)` or `browserContext.route(url, handler)`. These handlers maintain URL matching patterns and user-defined callbacks to act upon intercepted network requests.

Internally, these handlers are maintained as `RouteHandler` instances on the page or browser context and are used to match and intercept requests.

```mermaid
graph TB
    UserCode["User Test Code"]
    PageRoute["page.route(url, handler)"]
    ContextRoute["browserContext.route(url, handler)"]
    
    UserCode --> PageRoute
    UserCode --> ContextRoute
    
    PageRoute --> PageRoutes["page._routes[] (RouteHandler instances)"]
    ContextRoute --> ContextInterceptors["browserContext._routes[] (RouteHandler instances)"]
    
    RouteHandlerClass["RouteHandler (client/network.ts)"]
    PageRoutes --> RouteHandlerClass
    ContextInterceptors --> RouteHandlerClass
    
    RouteHandlerClass --> URLMatcher["urlMatches() from @isomorphic/urlMatch"]
    RouteHandlerClass --> Callback["handler(route, request)"]
```

**Details:**  
- Each `RouteHandler` stores the URL pattern and callback function.
- Requests are matched against patterns using `urlMatches` and glob-to-regex conversion.
- Matching executes the handler callback with a `Route` and `Request` object.

**Sources:**  
[packages/playwright-core/src/client/page.ts:238-277](),  
[packages/playwright-core/src/client/browserContext.ts:139-178](),  
[packages/playwright-core/src/client/network.ts:85-100]()

### URL Pattern Matching

Patterns can be:

| Pattern Type | Description                             | Example                      |
|--------------|---------------------------------------|------------------------------|
| String       | Exact or glob-like pattern             | `'**/*.png'`                 |
| Glob pattern | Wildcard matching                      | `'**/*.{png,jpg}'`           |
| RegExp       | Regular expressions                    | `/api\/users\/\d+/`          |
| Function     | Custom predicate function              | `url => url.startsWith('https')` |

Playwright uses `resolveGlobToRegexPattern` internally to convert globs into regex for matching.

**Sources:**  
[packages/playwright-core/src/client/network.ts:20-45](),  
[tests/page/page-route.spec.ts:74-99]()

### Request Interception Flow

When a browser initiates a network request, underlying browser-specific protocol implementations (e.g., Chromium's CDP) emit events like `Fetch.requestPaused` or `Network.requestWillBeSent`. Playwright's `NetworkManager` implementation (e.g., `CRNetworkManager` for Chromium) creates internal server-side `Request` objects and emits `request` events on the `Page` or `BrowserContext`.

On the client side, the `Request` object finds a matching registered `RouteHandler` and invokes the user’s callback with a `Route` and `Request`. The user handler can then decide to continue, abort, or fulfill the request. This action propagates back through the Playwright internals to the browser protocol.

```mermaid
sequenceDiagram
    participant Browser as "Browser Protocol (CDP/Juggler)"
    participant NM as "CRNetworkManager / FFNetworkManager / WKNetworkManager"
    participant ServerReq as "Request (server/network.ts)"
    participant ClientReq as "Request (client/network.ts)"
    participant User as "User Handler Callback"
    
    Browser->>NM: "Fetch.requestPaused / Network.requestWillBeSent"
    NM->>ServerReq: "Create Request object"
    ServerReq->>ClientReq: "Create Client-side Request"
    NM->>ClientReq: "Emit 'request' event"
    
    ClientReq->>ClientReq: "Find matching route handler"
    
    alt Matching handler found
        ClientReq->>User: "Invoke handler(route, request)"
        User->>ClientReq: "Call route.continue() / fulfill() / abort()"
        ClientReq->>NM: "Perform route action on server"
        NM->>Browser: "Protocol Command (continue/fulfill/abort)"
    else No handler matches
        NM->>Browser: "Continue request by default"
    end
```

**Sources:**  
[packages/playwright-core/src/server/chromium/crNetworkManager.ts:65-76](),  
[packages/playwright-core/src/server/network.ts:120-179](),  
[packages/playwright-core/src/client/network.ts:104-160]()

---

## Request and Response Modification

### Request Modification with `route.continue`

Users can modify intercepted network requests by calling `route.continue(overrides)`, specifying overrides such as:

| Override  | Type          | Description                              |
|-----------|---------------|------------------------------------------|
| `url`     | string        | Override the request URL                  |
| `method`  | string        | Override the HTTP method                  |
| `headers` | Headers       | Replace or modify headers                 |
| `postData`| string/Buffer | Override POST data                        |

Playwright filters out forbidden or unsafe headers (per MDN's forbidden request headers list) to avoid protocol errors.

Important details:

- The overridden URL must share the protocol with the original request.
- Header names are filtered by `isForbiddenHeader()`, which blocks headers like `host`, `cookie`, `content-length`.
- These changes are applied asynchronously through Playwright internals to the browser protocol.

A representative snippet for header filtering:

```ts
function isForbiddenHeader(name: string, value?: string): boolean {
  const forbiddenHeaders = new Set([
    'accept-charset', 'accept-encoding', 'connection', 'content-length', 
    'cookie', 'date', 'dnt', 'expect', 'host', 'keep-alive', 'origin', 
    'referer', 'set-cookie', 'te', 'trailer', 'transfer-encoding', 'upgrade', 'via'
  ]);
  if (forbiddenHeaders.has(name.toLowerCase()))
    return true;
  if (name.toLowerCase().startsWith('proxy-'))
    return true;
  if (name.toLowerCase().startsWith('sec-'))
    return true;
  // Additional checks for method override headers
  return false;
}
```

**Sources:**  
[packages/playwright-core/src/server/network.ts:63-115](),  
[packages/playwright-core/src/client/network.ts:135-175](),  
[tests/page/page-request-continue.spec.ts:27-110]()

### Response Fulfillment with `route.fulfill`

`route.fulfill(options)` allows mocking server responses, optionally serving content directly without forwarding the request to the server.

Options include:

| Option       | Description                                   |
|--------------|-----------------------------------------------|
| `status`     | HTTP status code for the response              |
| `headers`    | Custom headers to include                       |
| `contentType`| Sets `Content-Type` header                      |
| `body`       | Response body as a string or buffer             |
| `path`       | Path to a local file serving as the response body|

If `path` is used, Playwright infers the MIME type using `getMimeTypeForPath` to set as `Content-Type`.

Fulfilling sends a protocol command (e.g., `Fetch.fulfillRequest`) to the browser to supply the custom response.

```mermaid
graph LR
    Fulfill["route.fulfill(options)"]
    Options["{ status, headers, contentType, body, path }"]
    Mime["getMimeTypeForPath(path) @isomorphic/mimeType"]
    Channel["_channel.fulfill(params)"]
    Protocol["Browser Protocol (Fetch.fulfillRequest)"]
    
    Fulfill --> Options
    Options -->|if path| Mime
    Options --> Channel
    Channel --> Protocol
```

**Sources:**  
[packages/playwright-core/src/client/network.ts:935-969](),  
[tests/page/page-request-continue.spec.ts:120-130]()

---

## Browser-Specific NetworkManager Implementations

Playwright implements network management per browser engine, integrating with the respective automation protocols.

### Chromium (`CRNetworkManager`)

- Holds multiple sessions (`CRSession`) for the main page and worker contexts.
- Listens for Chromium DevTools Protocol (CDP) `Network` and `Fetch` domain events.
- Enables network domains and sets request interception when needed.
- Tracks request lifecycle using events like `Network.requestWillBeSent`, `Network.responseReceived`, and WebSocket events.
- Manages authentication challenges and extra HTTP headers.
- Relays WebSocket lifecycle events to the page frame manager.
- Cleans up on session removal.

```mermaid
graph LR
    CRNetworkManager["CRNetworkManager (crNetworkManager.ts)"]
    CRSession["CRSession (crConnection.ts)"]
    NetworkEvents["CDP Network & Fetch events:<br/>Fetch.requestPaused, Network.requestWillBeSent, etc."]
    InterceptedRequests["InterceptableRequest instances"]
    PageObject["Page (page.ts)"]
    
    CRNetworkManager --> CRSession
    CRSession --> NetworkEvents
    NetworkEvents --> CRNetworkManager
    CRNetworkManager --> InterceptedRequests
    CRNetworkManager --> PageObject
```

**Sources:**  
[packages/playwright-core/src/server/chromium/crNetworkManager.ts:1-133]()  

### Firefox (`FFNetworkManager`)

- Uses the Juggler protocol to communicate with Firefox.
- Intercepts via Juggler network events.
- Tracks request states and manages interception similarly to Chromium but adapted to Firefox specifics.
- Processes authentication and request lifecycle events.

**Sources:**  
[packages/playwright-core/src/server/firefox/ffNetworkManager.ts:1-50]()  

### WebKit (`WKInterceptableRequest`)

- Uses a custom inspector protocol extension for network interception.
- The `WKInterceptableRequest` class manages paused requests.
- Takes care of continuation, fulfillment, and aborting at the protocol layer.

**Sources:**  
[packages/playwright-core/src/server/webkit/wkInterceptableRequest.ts:1-40]()  

### BiDi (WebDriver BiDi)

- Implements network interception conforming to the WebDriver BiDi protocol.
- Listens for BiDi network events (`network.beforeRequestSent`, `network.responseStarted`, etc.).
- Creates `BidiRequest` objects and forwards request lifecycle events.
- Manages interception similarly with continuation and fulfillment.

**Sources:**  
[packages/playwright-core/src/server/bidi/bidiNetworkManager.ts:1-144]()  

---

## WebSocket Routing

Playwright supports WebSocket routing and monitoring at the browser protocol level.

- Chromium's `CRNetworkManager` listens to WebSocket lifecycle events such as `webSocketCreated`, `webSocketWillSendHandshakeRequest`, `webSocketFrameSent`, `webSocketFrameReceived`, `webSocketClosed`, and `webSocketFrameError`.
- Events are forwarded to the page's `frameManager` for tracking.
- WebSocket frames can be inspected or monitored via Playwright event hooks.

**Sources:**  
[packages/playwright-core/src/server/chromium/crNetworkManager.ts:79-93]()  

---

## Service Worker Interception

Playwright intercepts requests initiated by Service Workers:

- The `Request.serviceWorker()` method returns the Worker handling the request or `null`.
- Service worker network interception uses the browser context rather than individual pages.
- Chromium `CRNetworkManager` manages service worker network requests by associating sessions to them.
- Allows interception, monitoring, and modification of service worker network requests similarly to page-originated requests.

**Sources:**  
[packages/playwright-core/src/client/network.ts:215-230](),  
[packages/playwright-core/src/server/chromium/crNetworkManager.ts:64-76](),  
[tests/page/page-event-request.spec.ts:57-120]()

---

## HAR Recording and Replay

Playwright supports recording and replaying network traffic using HTTP Archive (HAR) files.

### HarTracer

- Listens to `Request` and `Response` events on the `BrowserContext` or `APIRequestContext`.
- Captures rich metadata: headers, cookies, timings, body content.
- Supports "slim" mode for minimal metadata.
- Delivers completed entries via a delegate callback.
- Can write out HAR files or ZIP archives for analysis or replay.

```mermaid
graph TD
    Context["BrowserContext / APIRequestContext"]
    HarTracer["HarTracer (harTracer.ts)"]
    Delegate["HarTracerDelegate"]
    HarEntry["har.Entry (trace/har.ts)"]
    
    Context -->|Events.Request| HarTracer
    Context -->|Events.Response| HarTracer
    HarTracer -->|onContentBlob| Delegate
    HarTracer -->|onEntryFinished| Delegate
    Delegate --> FileSystem["HAR File / ZIP Output"]
```

### HAR Replay and Routing

- Playwright supports request routing from HAR files to replay recorded sessions.
- The HAR replay route matches incoming requests against HAR entries and returns recorded responses.
- Enables offline or deterministic test runs using previously recorded network data.

**Sources:**  
[packages/playwright-core/src/server/har/harTracer.ts:10-130](),  
[tests/library/har.spec.ts:29-45](),  
[packages/playwright-core/src/client/harRouter.ts:1-50]()

---

# Summary

Playwright’s network interception system spans client and server layers with comprehensive APIs to route, modify, abort, and fulfill network requests for HTTP(S) and WebSocket protocols across different browser engines. Browser-specific `NetworkManager` implementations integrate deeply with browser protocols enabling advanced features like service worker interception and WebSocket frame monitoring. Additionally, Playwright supports HAR recording and replay to facilitate network state persistence and mock testing scenarios.

---

## Overall System Diagram: Mapping Key Concepts to Code Entities

```mermaid
graph TD
    subgraph "User API Layer"
        Page["Page Class (page.ts)"]
        BrowserContext["BrowserContext Class (browserContext.ts)"]
        RouteAPI["Route API (page.route(), context.route())"]
        RequestsUser["Request/Response API (request, response objects)"]
    end

    subgraph "Client Network Layer"
        ClientRequest["Request Class (client/network.ts)"]
        RouteHandler["RouteHandler Class (client/network.ts)"]
    end

    subgraph "Server Network Layer"
        ServerRequest["Request Class (server/network.ts)"]
        RouteObject["Route Class (server/network.ts)"]
        CRNetwork["CRNetworkManager (chromium/crNetworkManager.ts)"]
        FFNetwork["FFNetworkManager (firefox/ffNetworkManager.ts)"]
        WKNetwork["WKInterceptableRequest (webkit/wkInterceptableRequest.ts)"]
        BiDiNetwork["BiDi NetworkManager (bidi/bidiNetworkManager.ts)"]

        WebSocketMgr["WebSocket Event Handling (crNetworkManager.ts)"]
        ServiceWorkerMgr["Service Worker Network Interception (crNetworkManager.ts)"]
        HarTracerObj["HarTracer (server/har/harTracer.ts)"]
    end

    Page --> RouteAPI
    BrowserContext --> RouteAPI
    RouteAPI --> RouteHandler
    RouteHandler --> ClientRequest
    ClientRequest --> ServerRequest
    ServerRequest --> RouteObject
    ServerRequest --> CRNetwork
    ServerRequest --> FFNetwork
    ServerRequest --> WKNetwork
    ServerRequest --> BiDiNetwork
    CRNetwork --> WebSocketMgr
    CRNetwork --> ServiceWorkerMgr
    BrowserContext --> HarTracerObj

    ClientRequest --> RequestsUser
```

---

**Sources:** Aggregated from actual code references:  
- [packages/playwright-core/src/client/network.ts](),  
- [packages/playwright-core/src/server/network.ts](),  
- [packages/playwright-core/src/server/chromium/crNetworkManager.ts](),  
- [packages/playwright-core/src/server/firefox/ffNetworkManager.ts](),  
- [packages/playwright-core/src/server/webkit/wkInterceptableRequest.ts](),  
- [packages/playwright-core/src/server/har/harTracer.ts](),  
- [tests/page/page-route.spec.ts](),  
- [tests/library/har.spec.ts]()

---

# Page: API Request Context

# API Request Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api/class-apirequest.md](docs/src/api/class-apirequest.md)
- [docs/src/api/class-apirequestcontext.md](docs/src/api/class-apirequestcontext.md)
- [packages/playwright-core/src/client/fetch.ts](packages/playwright-core/src/client/fetch.ts)
- [packages/playwright-core/src/server/fetch.ts](packages/playwright-core/src/server/fetch.ts)
- [packages/playwright-core/src/server/har/harRecorder.ts](packages/playwright-core/src/server/har/harRecorder.ts)
- [packages/playwright-core/src/server/har/harTracer.ts](packages/playwright-core/src/server/har/harTracer.ts)
- [packages/playwright-core/src/server/socksClientCertificatesInterceptor.ts](packages/playwright-core/src/server/socksClientCertificatesInterceptor.ts)
- [packages/utils/serializedFS.ts](packages/utils/serializedFS.ts)
- [tests/library/browsercontext-fetch.spec.ts](tests/library/browsercontext-fetch.spec.ts)
- [tests/library/client-certificates.spec.ts](tests/library/client-certificates.spec.ts)
- [tests/library/global-fetch.spec.ts](tests/library/global-fetch.spec.ts)
- [tests/library/har-websocket.spec.ts](tests/library/har-websocket.spec.ts)
- [tests/library/har.spec.ts](tests/library/har.spec.ts)

</details>



This page documents the `APIRequest` and `APIRequestContext` APIs, which provide a robust HTTP client infrastructure for sending HTTP requests outside the browser rendering process. It covers both the global (standalone) variant created via `playwright.request.newContext()` and the browser-context-integrated variant accessible via `context.request` or `page.request`.

For browser-level network traffic interception, see Network Interception ([3.4]()). For the `request` fixture exposed in Playwright Test, see Fixtures and Lifecycle ([4.2]()).

---

## Overview

`APIRequestContext` is Playwright's built-in HTTP client designed primarily for Web API testing scenarios. Unlike network interception APIs that operate inside the browser, `APIRequestContext` sends HTTP requests directly from Node.js, relying on standard Node.js `http`/`https` primitives.

Use cases include:
- Setting up or tearing down test environments without needing a browser.
- Sharing authenticated state between HTTP API calls and browser contexts using shared cookies.
- Validating REST API responses along with end-to-end tests.

### Variants

| Variant                    | Server-Side Class                | Access                                              | Cookie Store                       |
|----------------------------|---------------------------------|----------------------------------------------------|----------------------------------|
| Browser-context-integrated | `BrowserContextAPIRequestContext` | `context.request` or `page.request` (same instance) | Shared with the `BrowserContext` |
| Global / standalone         | `GlobalAPIRequestContext`        | `playwright.request.newContext()`                   | Isolated `CookieStore`            |

Shared cookie storage allows API requests and browser contexts to seamlessly share authentication cookies, keeping login states consistent.

Sources: [packages/playwright-core/src/server/fetch.ts:577-679](), [docs/src/api/class-apirequestcontext.md:7-25]()

---

## Class Hierarchy and Data Flow

This diagram illustrates the flow from the client API layer down to the Node.js HTTP machinery, showing key class relationships and system components involved in API requests.

```mermaid
flowchart TD
  PW["APIRequest\n(packages/playwright-core/src/client/fetch.ts)"]
  CTX_CLIENT["APIRequestContext\n(packages/playwright-core/src/client/fetch.ts)"]
  CTX_SERVER_ABSTRACT["APIRequestContext (abstract)\n(packages/playwright-core/src/server/fetch.ts)"]
  CTX_GLOBAL["GlobalAPIRequestContext\n(packages/playwright-core/src/server/fetch.ts)"]
  CTX_BROWSER["BrowserContextAPIRequestContext\n(packages/playwright-core/src/server/fetch.ts)"]
  BC["BrowserContext\n(packages/playwright-core/src/server/browserContext.ts)"]
  COOKIESTORE["CookieStore\n(packages/playwright-core/src/server/cookieStore.ts)"]
  HTTP["Node.js http/https module"]
  RESP_CLIENT["APIResponse\n(packages/playwright-core/src/client/fetch.ts)"]

  PW -->|"newContext()"| CTX_CLIENT
  CTX_CLIENT -->|"_channel.newRequest()"| CTX_SERVER_ABSTRACT
  CTX_SERVER_ABSTRACT --> CTX_GLOBAL
  CTX_SERVER_ABSTRACT --> CTX_BROWSER
  CTX_GLOBAL --> COOKIESTORE
  CTX_BROWSER --> BC
  CTX_SERVER_ABSTRACT -->|"_sendRequest()"| HTTP
  CTX_CLIENT -->|"new APIResponse(...)"| RESP_CLIENT
```

Sources: [packages/playwright-core/src/client/fetch.ts:61-89](), [packages/playwright-core/src/server/fetch.ts:103-151](), [packages/playwright-core/src/server/fetch.ts:577-679]()

---

## Client-Side API

### `APIRequest`

Exposed as `playwright.request`, this class is the factory for creating isolated API request contexts.

- **Method:** `newContext(options: NewContextOptions): Promise<APIRequestContext>`

This method sends an RPC to the server to create a new isolated API request context with specified options including `baseURL`, headers, credentials, client certificates, and more.

Example excerpt of options:

- `baseURL`: A base URL to resolve relative request URLs.
- `extraHTTPHeaders`: Headers included in all requests.
- `httpCredentials`: HTTP Basic authentication credentials.
- `ignoreHTTPSErrors`: Whether to ignore HTTPS certificate errors.
- `clientCertificates`: List of client certificates for mTLS.
- `storageState`: Initial cookies and localStorage state.
- `timeout`, `maxRedirects`, `failOnStatusCode`: request control options.

Sources: [packages/playwright-core/src/client/fetch.ts:65-94]()

### `APIRequestContext`

Represents an HTTP client context instance and provides HTTP verb convenience methods, all routed through a general asynchronous `fetch()` method.

Key methods include:

```typescript
get(url: string, options?): Promise<APIResponse>
post(url: string, options?): Promise<APIResponse>
put(url: string, options?): Promise<APIResponse>
patch(url: string, options?): Promise<APIResponse>
delete(url: string, options?): Promise<APIResponse>
head(url: string, options?): Promise<APIResponse>
fetch(urlOrRequest, options?): Promise<APIResponse>
```

The `fetch()` method additionally supports replaying a browser-initiated `Request` object outside the browser for testing.

### `APIResponse`

The return type from request methods encapsulates the HTTP response and provides rich interface:

| Method           | Return Type           | Description                                |
|------------------|----------------------|--------------------------------------------|
| `status()`       | `number`             | HTTP status code                           |
| `statusText()`   | `string`             | HTTP status text message                   |
| `ok()`           | `boolean`            | True if status is 2xx                      |
| `url()`          | `string`             | Final response URL after redirects        |
| `headers()`      | `{ [key: string]: string }` | Headers map with normalized lowercase keys |
| `headersArray()` | `HeadersArray`       | Raw headers preserving duplicates          |
| `body()`         | `Promise<Buffer>`    | Full response body buffer                   |
| `text()`         | `Promise<string>`    | UTF-8 decoded response body as string      |
| `json()`         | `Promise<any>`       | Parsed JSON response                         |

Response bodies and other data are cached server-side and fetched lazily using the `fetchUid`.

Sources: [packages/playwright-core/src/client/fetch.ts:295-390](), [packages/playwright-core/src/server/fetch.ts:111-147]()

---

## Server-Side APIRequestContext

### Abstract `APIRequestContext`

This abstract class implements core HTTP request handling, response caching, event emission, cookie and client certificate management.

**Key state fields include:**

| Field                   | Type                                 | Description                                         |
|-------------------------|------------------------------------|-----------------------------------------------------|
| `fetchResponses`        | `Map<string, Buffer>`               | Response bodies keyed by unique fetch UID           |
| `fetchLog`              | `Map<string, string[]>`             | Logs accumulated per fetch UID                        |
| `_closeReason`          | `string | undefined`               | Optional reason for disposal                          |
| `_certificateDetails`   | `Map<string, har.SecurityDetails>` | Cached TLS certificate details per endpoint          |
| `_agentForProtocol`     | `Map<string, http.Agent>`           | Reusable custom http/https agents for connections    |

All live instances are tracked globally to provide static access to cached response bodies by GUID.

Sources: [packages/playwright-core/src/server/fetch.ts:103-185]()

### `BrowserContextAPIRequestContext`

- Integrates tightly with a `BrowserContext`.
- Shares the cookie jar with the `BrowserContext`.
- Cookie-related operations delegate to the parent `BrowserContext`.
- Automatically disposed when the browser context closes.
- Enables seamless cookie synchronization such that cookies set by API request responses are available to pages and vice versa.

Example benefits:

- API requests automatically send browser cookies.
- API response `Set-Cookie` headers update browser cookies.
- Logging in via API authenticates the browser context.
- The same `APIRequestContext` instance is used at `context.request` and `page.request`.

Sources: [packages/playwright-core/src/server/fetch.ts:577-619](), [docs/src/api/class-apirequestcontext.md:14-21]()

### `GlobalAPIRequestContext`

- Created independently via `playwright.request.newContext()`.
- Has its own isolated `CookieStore`.
- Does not share cookies or local storage with any browser context.
- Enables fully isolated API testing scenarios without starting a browser.

Sources: [packages/playwright-core/src/server/fetch.ts:622-679](), [docs/src/api/class-apirequestcontext.md:23-25]()

---

## Cookie Management

Cookie management differs between the two variants:

- **Browser-context-integrated variant:** Uses the browser context's shared cookie storage.
- **Global variant:** Has an isolated cookie store internal to the APIRequestContext.

### Automatic cookie synchronization flow

```mermaid
sequenceDiagram
  participant Client as "APIRequestContext (client/fetch.ts)"
  participant Server as "APIRequestContext (server/fetch.ts)"
  participant Store as "CookieStore (server/cookieStore.ts)"
  participant Remote as "Remote Server"

  Client->>Server: "fetch(params)"
  Server->>Store: "get cookies matching URL"
  Store-->>Server: "matching cookies"
  Server->>Server: "inject Cookie header"
  Server->>Remote: "HTTP request with Cookie"
  Remote-->>Server: "HTTP response with Set-Cookie headers"
  Server->>Store: "add cookies from response"
  Server-->>Client: "APIResponse"
```

This automatic cookie sending and updating ensures API requests and browser pages maintain consistent authentication state.

Sources: [packages/playwright-core/src/server/fetch.ts:150-151](), [packages/playwright-core/src/server/cookieStore.ts]()

---

## Client Certificates (mTLS)

Playwright supports client-side TLS certificates for mutual TLS authentication. This is implemented via a custom internal SOCKS5 proxy that intercepts TLS handshakes and injects client certificates.

### Architecture and flow overview

```mermaid
flowchart TD
    subgraph Proxy ["SocksProxyConnection (server/socksClientCertificatesInterceptor.ts)"]
        Detect["Detect first byte 0x16 (TLS Handshake)"]
        ALPN["Parse ALPN protocols"]
        DualTLS["Create dual TLS connections"]
        Inject["Inject client certificate into TLS handshake"]
    end
    
    Browser["API Client / Browser"] -->|"SOCKS5 Connect"| Proxy
    Proxy -->|"TCP Connect"| Server["Target Server"]
    Browser -->|"TLS ClientHello"| Detect
    Detect --> ALPN
    ALPN --> DualTLS
    DualTLS -->|"TLS ClientHello plus Cert"| Server
```

- When the SOCKS proxy observes TLS handshake initiation (first byte 0x16), it creates two TLS connections:
  - One TLS connection to the browser side with client certificates injected.
  - One TLS connection to the remote server.
- This approach bypasses modifying browsers and enables transparent client certificate usage.

Sources: [packages/playwright-core/src/server/socksClientCertificatesInterceptor.ts:44-156]()

---

## Authentication and Redirect Handling

### HTTP Basic Authentication

- When `httpCredentials` are provided:
  - Playwright sends `Authorization: Basic` headers on demand.
  - On receiving 401 Unauthorized, it retries with credentials.
  - If `send == 'always'`, credentials are sent proactively.

### HTTP Redirects

- Automatic redirect following up to `maxRedirects` (default 20).
- Status codes 301, 302, 303 change method to GET and drop body on redirection.
- Status codes 307, 308 preserve method and body.
- Authorization headers are stripped on cross-origin redirects for security.

Sources: [packages/playwright-core/src/server/fetch.ts:58-63](), [packages/playwright-core/src/server/fetch.ts:202-225](), [docs/src/api/class-apirequestcontext.md:138-140]()

---

## Multipart Form Data Support

`APIRequestContext` supports sending multipart/form-data for file uploads and complex request bodies.

### Implementation details

- Uses `MultipartFormData` class to encode form data.
- The `multipart` option accepts a map of field names to values, including strings, numbers, booleans, file streams (`fs.ReadStream`), or file payload objects.
- `MultipartFormData` generates appropriate boundaries and `Content-Type` headers.

### Request flow with multipart

```mermaid
sequenceDiagram
    participant Client as "APIRequestContext (client/fetch.ts)"
    participant Server as "APIRequestContext (server/fetch.ts)"
    participant FormData as "MultipartFormData (server/formData.ts)"
    participant Remote as "Remote Server"

    Client->>Server: "fetch(url, { multipart: {...} })"
    Server->>FormData: "new MultipartFormData()"
    FormData->>FormData: "append(name, value, filename?, contentType?)"
    FormData-->>Server: "serialized buffer and headers"
    Server->>Remote: "HTTP request with multipart/form-data"
    Remote-->>Server: "HTTP response"
    Server-->>Client: "APIResponse"
```

Sources: [packages/playwright-core/src/client/fetch.ts:46](), [packages/playwright-core/src/server/formData.ts](), [packages/playwright-core/src/server/fetch.ts:300-302]()

---

## Response Handling and Tracing Integration

- `APIRequestContext` emits events for request lifecycle:

  - `APIRequestContext.Events.Request` on request start.
  - `APIRequestContext.Events.RequestFinished` on request end.

- The `APIRequestFinishedEvent` includes detailed response metadata:
  - HTTP version, status, status message
  - Headers and raw headers
  - Cookies from response
  - Response body buffer (cached by `fetchUid`)
  - HAR timings of various request phases
  - Server IP address and port
  - TLS security details if available

- The global API request context manages its own `Tracing` instance which exports HAR files and integrates with Playwright's tracing infrastructure.

Sources: [packages/playwright-core/src/server/fetch.ts:75-90](), [packages/playwright-core/src/server/fetch.ts:112-146]()

---

## Summary

This leaf page documents Playwright’s `APIRequest` and `APIRequestContext` functionality enabling robust HTTP interactions outside the browser rendering context. Key features include:

- Creation of standalone or browser-context-shared HTTP clients.
- Automatic cookie sharing and synchronization with browser contexts.
- Support for client certificates via an internal SOCKS5 proxy.
- Convenient HTTP verb methods and multipart form data support.
- Integration with Playwright’s tracing and HAR recording.
- Secure handling of HTTP authentication and redirects.

These APIs allow end-to-end tests to mix API calls and browser interactions with shared or segregated state as needed.

---

# References and Key Source Files

- `packages/playwright-core/src/client/fetch.ts` (lines 1-174, 295-390)
- `packages/playwright-core/src/server/fetch.ts` (lines 1-185, 577-679)
- `packages/playwright-core/src/server/socksClientCertificatesInterceptor.ts` (lines 44-156)
- `packages/playwright-core/src/server/formData.ts` (MultipartFormData implementation)
- `docs/src/api/class-apirequestcontext.md`

---

# Definitions

| Term                           | Definition                                                                                 |
|--------------------------------|--------------------------------------------------------------------------------------------|
| `APIRequest`                   | Client API entry to create new APIRequestContext instances.                                |
| `APIRequestContext`            | HTTP client context instance, standalone or integrated with browser context.               |
| `BrowserContextAPIRequestContext` | APIRequestContext variant sharing cookies with a `BrowserContext`.                      |
| `GlobalAPIRequestContext`      | Isolated APIRequestContext variant created via `playwright.request.newContext()`.          |
| `CookieStore`                  | Internal cookie storage shared between browser contexts and API request contexts.          |
| `Tracing`                     | Subsystem that tracks and exports trace and HAR data for browser and API network events.    |
| `MultipartFormData`            | Helper class that encodes multipart/form-data request bodies, including file uploads.      |

---

# Additional Diagrams

### Mapping APIRequest System Names to Server Code Entities

```mermaid
flowchart LR
  APREQ[APIRequest(client/fetch.ts)]
  APCTX_CLIENT[APIRequestContext(client/fetch.ts)]
  APCTX_SERVER[APIRequestContext(server/fetch.ts) - Abstract]
  APCTX_GL[GlobalAPIRequestContext(server/fetch.ts)]
  APCTX_BC[BrowserContextAPIRequestContext(server/fetch.ts)]
  BROWSER_CTX[BrowserContext(server/browserContext.ts)]
  COOKIE_STORE[CookieStore(server/cookieStore.ts)]

  APREQ --> APCTX_CLIENT
  APCTX_CLIENT --> APCTX_SERVER
  APCTX_SERVER --> APCTX_GL
  APCTX_SERVER --> APCTX_BC
  APCTX_BC --> BROWSER_CTX
  APCTX_GL --> COOKIE_STORE
```

### Cookie Synchronization Between Browser and APIRequestContext Variants

```mermaid
flowchart TD
  subgraph Browser-Integrated
    BC[BrowserContext]
    BC_CTX[BrowserContextAPIRequestContext]
    COOKIE_JAR((Cookies Shared))
  end
  subgraph Global-Context
    GLOBAL_CTX[GlobalAPIRequestContext]
    GLOBAL_COOKIE_JAR((Isolated Cookies))
  end

  BC --> COOKIE_JAR
  BC_CTX --> COOKIE_JAR
  GLOBAL_CTX --> GLOBAL_COOKIE_JAR
```

Sources: [packages/playwright-core/src/client/fetch.ts:59-90](), [packages/playwright-core/src/server/fetch.ts:104-146, 577-679](), [docs/src/api/class-apirequestcontext.md]()

---

End of page.

---

# Page: Media Capture: Screenshots, Video and Screencast

# 3.6 Media Capture: Screenshots, Video and Screencast

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api/class-apiresponse.md](docs/src/api/class-apiresponse.md)
- [docs/src/api/class-debugger.md](docs/src/api/class-debugger.md)
- [docs/src/api/class-formdata.md](docs/src/api/class-formdata.md)
- [docs/src/api/class-request.md](docs/src/api/class-request.md)
- [docs/src/api/class-response.md](docs/src/api/class-response.md)
- [docs/src/api/class-screencast.md](docs/src/api/class-screencast.md)
- [docs/src/api/class-video.md](docs/src/api/class-video.md)
- [packages/playwright-core/src/client/screencast.ts](packages/playwright-core/src/client/screencast.ts)
- [packages/playwright-core/src/client/video.ts](packages/playwright-core/src/client/video.ts)
- [packages/playwright-core/src/server/ebml.ts](packages/playwright-core/src/server/ebml.ts)
- [packages/playwright-core/src/server/frameSelectors.ts](packages/playwright-core/src/server/frameSelectors.ts)
- [packages/playwright-core/src/server/screencast.ts](packages/playwright-core/src/server/screencast.ts)
- [packages/playwright-core/src/server/screenshotter.ts](packages/playwright-core/src/server/screenshotter.ts)
- [packages/playwright-core/src/server/videoRecorder.ts](packages/playwright-core/src/server/videoRecorder.ts)
- [packages/utils/webp/webp.ts](packages/utils/webp/webp.ts)
- [tests/library/browsercontext-credentials.spec.ts](tests/library/browsercontext-credentials.spec.ts)
- [tests/library/browsercontext-viewport.spec.ts](tests/library/browsercontext-viewport.spec.ts)
- [tests/library/capabilities.spec.ts](tests/library/capabilities.spec.ts)
- [tests/library/download.spec.ts](tests/library/download.spec.ts)
- [tests/library/emulation-focus.spec.ts](tests/library/emulation-focus.spec.ts)
- [tests/library/permissions.spec.ts](tests/library/permissions.spec.ts)
- [tests/library/screencast.spec.ts](tests/library/screencast.spec.ts)
- [tests/library/screenshot.spec.ts](tests/library/screenshot.spec.ts)
- [tests/library/video.spec.ts](tests/library/video.spec.ts)
- [tests/page/elementhandle-screenshot.spec.ts](tests/page/elementhandle-screenshot.spec.ts)
- [tests/page/page-screenshot.spec.ts](tests/page/page-screenshot.spec.ts)
- [tests/page/page-screenshot.spec.ts-snapshots/red-bidi-chromium.webp](tests/page/page-screenshot.spec.ts-snapshots/red-bidi-chromium.webp)
- [tests/page/page-screenshot.spec.ts-snapshots/red-moz-firefox-nightly.webp](tests/page/page-screenshot.spec.ts-snapshots/red-moz-firefox-nightly.webp)
- [tests/page/page-select-option.spec.ts](tests/page/page-select-option.spec.ts)
- [tests/page/page-set-input-files.spec.ts](tests/page/page-set-input-files.spec.ts)

</details>



This section covers Playwright's media capture capabilities, including screenshot capture of pages and elements, video recording of browser contexts, the Screencast API for live frame streaming, the internal video recorder pipeline utilizing ffmpeg, and handling of downloads and file chooser interactions.

---

## 3.6.1 Screenshot Capture

### Overview

Playwright provides powerful and flexible screenshot capturing APIs with support for:

- Full page screenshots using the `fullPage` option.
- Element-specific screenshots capturing individual DOM elements.
- Clipping to rectangular regions.
- Image format selection (`png`, `jpeg`, `webp`) with quality control.
- Options to omit background (useful for transparent screenshots).
- Advanced options to mask elements, disable animations, hide blinking caret, and inject custom styles during capture.

### Key Implementation Components

- **`Screenshotter` class** encapsulates screenshot logic, located in `packages/playwright-core/src/server/screenshotter.ts`.
- Uses a **`TaskQueue`** to serialize concurrent screenshot operations.
- Prepares the DOM before capturing by injecting styles and scripts in page context to:
  - Apply custom CSS styles.
  - Hide the blinking caret by setting `caret-color` to transparent.
  - Disable or synchronize animations for consistency.
- Calculates clipping areas or full-page sizes by querying DOM properties like `scrollWidth` and `scrollHeight`.
- Supports masking elements by injecting CSS to cover sensitive or dynamic content.

### Data Flow and Behavior

1. **Preparation in Page Context**

   The `inPagePrepareForScreenshots` function runs inside the page and:

   - Collects all documents and shadow roots in the tree.
   - Injects user-supplied CSS styles.
   - For hiding caret, sets `caret-color: transparent !important` on input, textarea, and contenteditable elements, tracking old styles for restoration.
   - Disables CSS animations and transitions by finishing or canceling animations.
   - Provides a cleanup callback to restore original styles after screenshot.

2. **Size & Clipping Calculation**

   - The `_fullPageSize()` method measures the page content size by retrieving maximal width and height among body and documentElement properties.
   - The `_originalViewportSize()` fetches current viewport dimensions if no full page screenshot requested.
   - Clipping rectangles are applied if specified; otherwise defaults to full viewport or full page.

3. **Screenshot Capture**

   - After preparation, `pageDelegate.screenshot()` triggers browser-specific screenshot capture.
   - The captured image buffer is returned.
   - Cleanup restores styles and undoes changes made for caret hiding and animation stopping.

4. **Caret Handling**

   - By default, blinking caret is hidden to avoid flickering across screenshots.
   - `caret: 'initial'` option forces capturing the caret.
   - Works recursively including shadow DOM roots.

### API Usage Example

```ts
await page.screenshot({
  fullPage: true,
  type: 'png',
  omitBackground: true,
  clip: { x: 0, y: 0, width: 100, height: 100 },
  animations: 'disabled',
  caret: 'hide',
  mask: [{ frame, selector: 'input.password' }],
  maskColor: '#FF0000',
  quality: 80,
});
```

### Diagram: Screenshot Capture Flow and Key Classes

```mermaid
flowchart TB
  subgraph UserAPI
    A["Page.screenshot(options)"]
  end

  subgraph Screenshotter
    B["Screenshotter.screenshot()"]
    C["Calculate fullPageSize or clip in mainFrame()"]
    D["Inject inPagePrepareForScreenshots in page context"]
  end

  subgraph BrowserDelegate
    E["pageDelegate.screenshot(browser-specific)"]
  end

  subgraph Result
    F["Image Buffer"]
    G["Cleanup page state"]
  end

  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> A
```

**Sources:**  
`packages/playwright-core/src/server/screenshotter.ts:1-192`,  
`tests/page/page-screenshot.spec.ts:1-174`

---

## 3.6.2 Video Recording of Contexts

### Overview

Playwright can record videos of all page activity within a browser context. Key features include:

- Video recording enabled at context creation (`recordVideo` option).
- Configurable recording directory and resolution.
- Automatic preservation of recordings for popup pages.
- Frames captured as MJPEG buffers streamed and encoded into `.webm` files.
- Access to recorded video file paths via `page.video().path()`.
- Supports frame rate control and size constraints (defaults to 25fps).

### Key Components

- **`VideoRecorder`** (in `packages/playwright-core/src/server/videoRecorder.ts`) orchestrates video frame handling and recording lifecycle.
- **`FfmpegVideoRecorder`** manages the child `ffmpeg` process that encodes MJPEG frames into VP9-encoded WebM video.
- The **Screencast** API serves as frame source, sending frames to `VideoRecorder`.
- The recording pipeline converts raw frames to Matroska container fragments via EBML encoding, which ffmpeg ingests over stdin.
- Video files saved in temporary output directories within the test output folder.

### Data Flow and Behavior

1. **Context Initialization**

   - When context is created with `recordVideo` set, a `VideoRecorder` is associated with the page’s Screencast instance.
   - The `VideoRecorder` spawns a `FfmpegVideoRecorder` process with specified encoding options.

2. **Frame Delivery**

   - Screencast sends page frames (JPEG buffers with timestamps) to `VideoRecorder`.
   - `VideoRecorder` writes frames into `FfmpegVideoRecorder` which wraps them in EBML clusters and pipelines to ffmpeg stdin.

3. **FFmpeg Encoding**

   - Uses VP9 codec with tuned parameters for real-time encoding:
     - Constant quality CRF 8, no frame lookahead.
     - Bitrate scales with resolution and frame rate.
     - Video filters apply padding and cropping to correct dimensions.
   - Output is a WebM video file.

4. **Stopping and Finalization**

   - On context close or explicit stop, ffmpeg input stream is closed.
   - Waits for ffmpeg process to exit cleanly.
   - Video artifact is finalized and reported.

5. **Error Handling**

   - Errors thrown during ffmpeg startup or encoding are logged without breaking user scripts.
   - The system ensures partial outputs aren't corrupted.

### Diagram: Video Recorder Pipeline Using ffmpeg

```mermaid
flowchart TB
  Screencast["Screencast Frame (MJPEG + Timestamp)"]
  VideoRecorder["VideoRecorder.onFrame()"]
  FfmpegRecorder["FfmpegVideoRecorder.writeFrame()"]
  EBMLEncoder["EBML container (writeHeader, writeClusterHeader)"]
  FfmpegProcess["ffmpeg process stdin"]
  OutputFile["Video File (.webm)"]
  Artifact["Artifact Management"]

  Screencast --> VideoRecorder
  VideoRecorder --> FfmpegRecorder
  FfmpegRecorder --> EBMLEncoder
  EBMLEncoder --> FfmpegProcess
  FfmpegProcess --> OutputFile
  OutputFile --> Artifact
```

### Test Coverage

- Verifies video file existence and path retrieval.
- Checks recorded video resolution matches requested size.
- Verifies pixel data colors (e.g., red backgrounds).
- Confirms video recording handles popup closings and context disposal.

**Sources:**  
`packages/playwright-core/src/server/videoRecorder.ts:1-155`,  
`tests/library/video.spec.ts:1-192`

---

## 3.6.3 Screencast API

### Overview

The Screencast API provides a live frame streaming mechanism to capture JPEG-encoded page viewport frames in real-time. It supports use cases such as:

- Real-time previews.
- Streaming frames to video encoders.
- Multiple clients subscribing to receive frames simultaneously.
- Cursor position restoration and action annotations overlayed on frames.

### Key Components

- `Screencast` class (`packages/playwright-core/src/server/screencast.ts`) is an instrumentation listener attached to a `Page`.
- Maintains a `Map` of active `ScreencastClient` objects, each with callbacks for frame events.
- Controls starting and stopping the browser screencast via delegate methods.
- Manages frame buffering, acknowledgement to avoid backpressure, and client grace periods.
- Supports showing/hiding annotations on interactions and cursor rendering adjustments.

### Data Flow

1. **Instrumentation Listener**

   - `Screencast` listens to page events and browser screencast frames.
   - When a new frame arrives (`onScreencastFrame`), it caches the frame and distributes it to all clients.

2. **Client Management**

   - Clients register via `addClient(client)` to receive frames.
   - The first client starts the screencast with specified size and quality.
   - New clients get the last cached frame immediately.
   - Removing all clients stops the screencast.

3. **Frame Delivery and Acknowledgement**

   - For each frame, `onFrame` is called on clients asynchronously.
   - An acknowledgment (promise resolution) from at least one client releases the frame to allow the next frame to proceed (mitigates slow clients).

4. **Annotations and Cursor**

   - `showActions()` configures visual annotations (styled circles and highlights) for interactions.
   - Cursor display can be hidden or restored programmatically.
   - Cursor restoration occurs when main frame navigates to maintain visual continuity.

### Diagram: Screencast and Client Interaction

```mermaid
classDiagram
  class Screencast {
    - Map~ScreencastClient,LongStandingScope~ _clients
    + addClient(client: ScreencastClient): { size: Size }
    + removeClient(client: ScreencastClient)
    + onScreencastFrame(frame: ScreencastFrame)
    + showActions(options: ActionOptions)
    + hideActions()
  }

  class ScreencastClient {
    <<interface>>
    + onFrame(frame: ScreencastFrame): Promise<void> | void
    + gracefulClose(): Promise<void> | void
    + dispose(): void
    + size?: Size
    + quality?: number
    + fps?: number
  }

  Screencast "1" --> "*" ScreencastClient : manages
```

**Sources:**  
`packages/playwright-core/src/server/screencast.ts:1-185`

---

## 3.6.4 Video Recorder Pipeline and ffmpeg Integration

### ffmpeg Encoding Details

- Video input format: MJPEG frames from `Screencast`.
- Output: VP9-encoded WebM videos.
- Encoding parameters:
  - Quality between `-qmin 0` and `-qmax 50`.
  - Constant quality mode (`-crf 8`).
  - Real-time mode: `-deadline realtime -cpu-used 8`.
  - No frame lookahead: `-lag-in-frames 0`.
  - Adaptive bitrate calculated based on resolution and frame rate.
- Video filters ensure dimensions are even (required by YUV420p) using `pad` and `crop`.
- Uses EBML writing helpers (`writeHeader`, `writeClusterHeader`) from internal `ebml.ts`.
- Video frames are wrapped into clusters with explicit timecodes reflecting frame timestamps.
- The ffmpeg process is spawned with stdin piped for streaming video data.
- Exits cleanly after input stream closes.

### Diagram: ffmpeg Video Recorder Workflow

```mermaid
sequenceDiagram
  participant Screencast as "Screencast API"
  participant VideoRecorder as "VideoRecorder"
  participant FfmpegProcess as "ffmpeg Child Process"
  participant EBMLWriter as "EBML Encoding"

  Screencast->>VideoRecorder: onFrame(frameBuffer, timestamp)
  VideoRecorder->>EBMLWriter: writeHeader if needed
  VideoRecorder->>EBMLWriter: writeClusterHeader(timestamp)
  VideoRecorder->>EBMLWriter: write frameBuffer data
  EBMLWriter->>FfmpegProcess: stream Matroska data to stdin
  FfmpegProcess-->>VideoRecorder: encodes to .webm file
  VideoRecorder->>VideoRecorder: on stop, close stdin and await exit
```

**Sources:**  
`packages/playwright-core/src/server/videoRecorder.ts:1-155`

---

## 3.6.5 Downloads and File Chooser Handling

### Download Handling

- Playwright listens for download events triggered by navigations or element actions.
- `Download` objects expose:
  - URL of the downloaded resource.
  - Suggested filename from headers or `download` attributes.
  - Saved file path on disk.
- Downloads are saved in context-default or user-specified directories.
- Supports downloads even if `acceptDownloads` is disabled; in that case, the actual saving is prevented but event is still reported.
- Supports secure download handling with Cross-Origin-Opener-Policy (COOP).
- Handles errors gracefully and exposes failure reasons to the user.

### File Chooser Handling

- Supports file input control uploads with advanced capabilities:
  - Setting single or multiple files.
  - Uploading directories if the input element has `webkitdirectory` attribute.
- Validates file/directory input combinations, throwing errors if:
  - Multiple directories are provided in unsupported inputs.
  - Mixing files and directories given an input expecting only one kind.
- Detects and rejects inappropriate input (e.g., uploading a directory for a normal file input).
- Handles interactions with file picker dialogs and supports automated file uploads.
- Test coverage includes edge cases such as:
  - File uploads after popup windows.
  - Label-based upload interaction.
  - Error scenarios for directory uploads in normal inputs.

### Test Coverage

- Download notifications for navigations turning into downloads.
- Correctness of saved files and filenames.
- Errors when `acceptDownloads` is false and user tries to access path.
- File chooser behavior with various file/directory sets.

**Sources:**  
`tests/library/download.spec.ts:1-153`,  
`tests/page/page-set-input-files.spec.ts:1-159`

---

# Summary Table of Core Classes and Concepts

| System / Component      | Role / Responsibility                                | File / Key Lines                         |
|------------------------|-----------------------------------------------------|-----------------------------------------|
| `Screenshotter`        | Handles page and element screenshot capture: prep, execution, and cleanup | `src/server/screenshotter.ts:165-375`    |
| `Screencast`           | Live streaming of page viewport frames; client management and annotations    | `src/server/screencast.ts:47-185`        |
| `VideoRecorder`        | Manages video recording lifecycle; connects screencast frames to ffmpeg pipeline | `src/server/videoRecorder.ts:37-84`      |
| `FfmpegVideoRecorder`  | Child process wrapper that encodes MJPEG frames using ffmpeg to produce WebM     | `src/server/videoRecorder.ts:100-280`    |
| Download handling      | Monitors and handles download events; saves files with proper paths and errors | `tests/library/download.spec.ts`          |
| File Chooser handling  | Supports file and directory uploads; validates input types and sets input values | `tests/page/page-set-input-files.spec.ts` |

---

# Additional Notes

- Screenshots attempt to minimize visual noise (caret blinking, animations) for reliable visual testing.
- Video recording depends on bundled ffmpeg executable resolved per browser environment.
- Screencast API forms the foundation for real-time video capture and preview, flexible to multiple consumers.
- Downloads and file chooser support handle complex user interaction workflows and security policies.

---

# References

- Screenshotter implementation: `packages/playwright-core/src/server/screenshotter.ts:1-192`  
- Video recording and ffmpeg pipeline: `packages/playwright-core/src/server/videoRecorder.ts:1-155`  
- Screencast API: `packages/playwright-core/src/server/screencast.ts:1-185`  
- Download event tests and handling: `tests/library/download.spec.ts:1-153`  
- File chooser and setInputFiles tests: `tests/page/page-set-input-files.spec.ts:1-159`  
- Screenshot tests: `tests/page/page-screenshot.spec.ts:1-174`  
- Video tests: `tests/library/video.spec.ts:1-192`

---

# End of Section 3.6

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/browser-contexts.md](docs/src/browser-contexts.md)
- [docs/src/test-annotations-js.md](docs/src/test-annotations-js.md)
- [docs/src/test-api/class-fullconfig.md](docs/src/test-api/class-fullconfig.md)
- [docs/src/test-api/class-test.md](docs/src/test-api/class-test.md)
- [docs/src/test-api/class-testconfig.md](docs/src/test-api/class-testconfig.md)
- [docs/src/test-api/class-testoptions.md](docs/src/test-api/class-testoptions.md)
- [docs/src/test-api/class-testproject.md](docs/src/test-api/class-testproject.md)
- [docs/src/test-configuration-js.md](docs/src/test-configuration-js.md)
- [docs/src/test-fixtures-js.md](docs/src/test-fixtures-js.md)
- [docs/src/test-global-setup-teardown-js.md](docs/src/test-global-setup-teardown-js.md)
- [docs/src/test-parameterize-js.md](docs/src/test-parameterize-js.md)
- [docs/src/test-projects-js.md](docs/src/test-projects-js.md)
- [docs/src/test-reporters-js.md](docs/src/test-reporters-js.md)
- [docs/src/test-retries-js.md](docs/src/test-retries-js.md)
- [docs/src/test-timeouts-js.md](docs/src/test-timeouts-js.md)
- [docs/src/test-use-options-js.md](docs/src/test-use-options-js.md)
- [docs/src/videos.md](docs/src/videos.md)
- [packages/playwright/src/common/configLoader.ts](packages/playwright/src/common/configLoader.ts)
- [packages/playwright/src/common/testType.ts](packages/playwright/src/common/testType.ts)
- [packages/playwright/types/test.d.ts](packages/playwright/types/test.d.ts)
- [tests/playwright-test/config.spec.ts](tests/playwright-test/config.spec.ts)
- [utils/generate_types/overrides-test.d.ts](utils/generate_types/overrides-test.d.ts)

</details>



This page covers the `@playwright/test` package, the integrated test runner bundled within the Playwright monorepo. It introduces the core subsystems that form the comprehensive end-to-end testing solution: the configuration model, the fixture system for setup and teardown, the test execution pipeline, and the built-in assertion library. These parts work in tandem to provide a robust environment for writing, running, and validating tests alongside browser automation capabilities discussed in [Core API](#3).

For additional context on reporting and developer tooling tightly integrated with the test framework, see [Reporting System](#6) and [Developer Tools](#5). Component testing atop these foundations is documented in [Component Testing](#8.1).

---

## Package Entry Point

The main Playwright test framework source lies in `packages/playwright`. The public API is exported from [packages/playwright/src/index.ts]() with TypeScript typings available in [packages/playwright/types/test.d.ts]().

| Export                 | Description                                                        |
|------------------------|--------------------------------------------------------------------|
| `test`                 | A preconfigured `TestType` instance including Playwright’s fixtures, used as the main interface for declaring tests ([packages/playwright/src/index.ts:46-46]()) |
| `expect`               | The assertion library tightly integrated with Playwright for expressive test validation ([packages/playwright/src/index.ts:45-45]()) |
| `defineConfig`         | Utility to type and construct test configuration files, supporting merging and validation |
| `mergeTests` and `mergeExpects` | Advanced utilities for extending and combining test and expect behavior |
| `_baseTest`            | Base `TestType` without any predefined fixtures, for custom extensions |

---

## Configuration Model

Playwright tests are configured through a JavaScript or TypeScript file, conventionally named `playwright.config.ts`, that exports a `TestConfig` object wrapped in `defineConfig()`. This hierarchical configuration supports declaring global defaults and multiple test projects, each customizing or overriding specific options — for example to run against different browsers or environments.

### Configuration Relationships

```mermaid
graph TD
  defineConfig["defineConfig(config)"]
  TestConfig["TestConfig (global defaults)"]
  TestProjects["TestProject[] (per-project overrides)"]
  FullConfig["FullConfig (resolved runtime config)"]
  FullProjects["FullProject[] (resolved runtime projects)"]

  defineConfig --> TestConfig
  TestConfig --> TestProjects
  TestConfig --> FullConfig
  TestProjects --> FullProjects
```

- The top-level `TestConfig` specifies global options such as `timeout`, `reporter`, and `webServer`, along with an array of `TestProject` configurations.
- Each `TestProject` customizes options for running tests under different contexts or browsers.
- Runtime resolution produces `FullConfig` and `FullProject` types that represent finalized values accessible by the test runner and plugins.

### Key Configuration Fields

| Field                  | Type                                             | Default           | Description                                           |
|------------------------|-------------------------------------------------|-------------------|-------------------------------------------------------|
| `testDir`              | `string`                                        | Directory of config file | Directory where tests are located                    |
| `timeout`              | `number` (milliseconds)                         | `30000` ms        | Default timeout per test                                |
| `reporter`             | `string` or `ReporterDescription[]`             | `'list'`          | Reporter(s) that consume test results                  |
| `use`                  | `UseOptions` (fixture option overrides)         | `{}`              | Global options for fixtures per test                   |
| `projects`             | `Project[]`                                     | `[]`              | List of projects with specific overrides               |
| `webServer`            | `ServerConfig` or array                          | `null`            | Web server(s) to start before running tests           |
| `expect`               | Assertion config object                           | `{}`              | Global options configuring the assertion library      |

### Key Project Fields

| Field                  | Description                                                                                 |
|------------------------|---------------------------------------------------------------------------------------------|
| `name`                 | Identifier shown in test reports                                                         |
| `dependencies`         | Projects that must complete before this project starts running                            |
| `teardown`             | Project that runs after this project finishes                                            |
| `grep` / `grepInvert`  | Regex or glob filters for selecting or excluding tests                                   |
| `fullyParallel`        | Enables running all tests within the project concurrently                                 |
| `snapshotPathTemplate` | Template string controlling the location of snapshot files                               |

Sources:  
[packages/playwright/types/test.d.ts:18-171](), [docs/src/test-api/class-testconfig.md:1-136](), [utils/generate_types/overrides-test.d.ts:20-84](), [tests/playwright-test/config.spec.ts:21-150]()

For comprehensive details, see [Test Configuration and Projects](#4.1).

---

## Fixture System

Fixtures power flexible and composable test setup and teardown through dependency injection. They provide exactly the environment each test needs, no more and no less, with isolation between test runs.

### Fixture Scopes

| Scope   | Instantiated Per                         | Shared Across                           |
|---------|----------------------------------------|---------------------------------------|
| `worker` | Once per worker process startup        | All tests executing within that process |
| `test`   | Before each individual test            | Only active for the duration of the test |

Workers create and maintain resources reusable by multiple tests, while test-scoped fixtures isolate state per test.

### Defining Fixtures

Fixtures are declared via `test.extend()`, defining parameter keys, setup functions, and teardown guarantees. Each fixture function receives:

1. An object of resolved dependencies,
2. A `use` callback to provide the fixture's value to the test,
3. Optionally, a `TestInfo` object for metadata and control.

Example snippet (fixture definitions):

```js
// [packages/playwright/src/index.ts:78-155]
const utilityFixtures = {
  playwright: [async ({}, use) => {
    await use(require('playwright-core'));
  }, { scope: 'worker', box: true }],
  // Other fixtures omitted for brevity...
};
```

### Built-in Playwright Fixtures

Core fixtures delivered with `@playwright/test` include:

```mermaid
graph TD
  playwright["playwright (worker scope)"]
  browser["browser (worker scope)"]
  screenshot["screenshot (worker option)"]
  trace["trace (worker option)"]
  combinedContextOptions["_combinedContextOptions (test scope)"]
  setupArtifacts["_setupArtifacts (test scope, auto)"]
  context["context (test scope)"]
  page["page (test scope)"]
  request["request (test scope)"]

  playwright --> browser
  browser --> context
  context --> page
  playwright --> request
  combinedContextOptions --> setupArtifacts
  screenshot --> setupArtifacts
  playwright --> setupArtifacts
```

- `playwright` provides the Playwright library instance.
- `browser` enables launching or connecting to a browser instance.
- `context` creates isolated browser contexts per test.
- `page` creates a new page within the browser context.
- `request` provides an APIRequestContext for making HTTP requests.
- `screenshot` and `trace` are optional configurations influencing artifact capture.

Sources:  
[packages/playwright/src/index.ts:78-155](), [docs/src/test-fixtures-js.md]()

For a full explanation, see [Fixtures and Lifecycle](#4.2).

---

## Test Execution Architecture

The test runner splits test orchestration and execution between a main runner process and multiple worker processes which isolate test execution.

### High-Level Components

```mermaid
graph LR
  subgraph RunnerProcess
    Dispatcher["Dispatcher\n(packages/playwright/src/runner/dispatcher.ts)"]
    WorkerHost["WorkerHost\n(packages/playwright/src/runner/workerHost.ts)"]
  end

  subgraph WorkerProcess
    WorkerMain["WorkerMain\n(packages/playwright/src/worker/workerMain.ts)"]
    FixtureRunner["FixtureRunner\n(packages/playwright/src/worker/fixtureRunner.ts)"]
    TestInfoImpl["TestInfoImpl\n(packages/playwright/src/worker/testInfo.ts)"]
    TimeoutManager["TimeoutManager\n(packages/playwright/src/worker/timeoutManager.ts)"]
  end

  Dispatcher --> WorkerHost
  WorkerHost -->|"IPC"| WorkerMain
  WorkerMain --> FixtureRunner
  WorkerMain --> TestInfoImpl
  TestInfoImpl --> TimeoutManager
```

- **Dispatcher**: Runs in the main process, manages test queuing and worker assignment.
- **WorkerHost**: Manages communication and manages worker lifecycle.
- **WorkerMain**: Runs inside worker processes, manages test invocation and lifecycle.
- **FixtureRunner**: Applies fixture orchestration, resolving dependencies for each test.
- **TestInfoImpl**: Tracks test metadata, status, retry info, and reporting attachments.
- **TimeoutManager**: Enforces test and hook timeouts, aborting slow or stuck tests.

Inter-process communication (IPC) between runner and workers synchronizes execution status, console output, and artifacts such as screenshots or logs.

Sources:  
[packages/playwright/src/worker/testInfo.ts:50-130](), [packages/playwright/src/worker/timeoutManager.ts:1-60]()

For full architecture and internals, see [Test Execution Architecture](#4.3).

---

## Assertions and Expectations

Playwright Test provides a powerful, asynchronous assertion library via the `expect` function, which integrates deeply with the browser automation context.

### Global `expect` Configuration

Options defined in `TestConfig.expect` allow fine-tuning assertion behavior:

| Feature                      | Configuration Option                                |
|------------------------------|----------------------------------------------------|
| Async wait timeout           | `timeout` in milliseconds (default 5000 ms)        |
| Screenshot comparison settings | Nested options under `toHaveScreenshot`            |
| Accessibility snapshot settings | Nested options under `toMatchAriaSnapshot`          |
| Polling intervals for async tests | Nested options under `toPass`                        |

Example easing screenshot comparison tolerances or timeouts:

```js
expect: {
  timeout: 10000,
  toHaveScreenshot: {
    maxDiffPixels: 10,
  },
  toMatchSnapshot: {
    maxDiffPixelRatio: 0.1,
  },
},
```

### Common Matcher Types

- **Locator Assertions**: e.g., `toBeVisible()`, `toHaveText()`, `toBeEnabled()`
- **Page Assertions**: e.g., `toHaveTitle()`
- **API Response Assertions**: e.g., `toHaveStatus()`, `toHaveJSON()`
- **Snapshot-based Matchers**: `toHaveScreenshot()`, `toMatchAriaSnapshot()`, and more

The assertion library automatically retries until the conditions are met or a timeout occurs, improving stability and reducing flaky tests.

Sources:  
[docs/src/test-api/class-testconfig.md:71-111](), [packages/playwright/src/matchers/expect.ts:179-211](), [packages/playwright/src/index.ts:45-45]()

For exhaustive details, see [Assertions and Expectations](#4.4).

---

This overview illustrates how Playwright Test combines configuration, fixtures, a robust isolated execution pipeline, and a powerful assertion library into a unified framework, enabling reliable end-to-end testing tightly integrated with Playwright's browser automation capabilities.

For detailed subsystems, visit the respective child pages:

- [Test Configuration and Projects](#4.1)
- [Fixtures and Lifecycle](#4.2)
- [Test Execution Architecture](#4.3)
- [Assertions and Expectations](#4.4)

---

# Diagrams connecting Natural Language Concepts to Code Entities

### Diagram 1: Configuration Concepts to Code Types

```mermaid
graph TD
  ConfigFile["playwright.config.ts"] -->|exports| DefineConfig["defineConfig()"]
  DefineConfig --> TestConfigType["TestConfig (interface)"]
  TestConfigType --> ProjectsArray["TestProject[]"]
  ProjectsArray --> ProjectType["TestProject (interface)"]
  TestConfigType --> FullConfigImplementation["FullConfigInternal (class)"]
  TestProject --> FullProjectImplementation["FullProject (interface)"]
```

### Diagram 2: Runtime Test API Entity Mapping

```mermaid
graph TD
  TestSymbol["test (exported)"] --> TestTypeImplClass["TestTypeImpl (packages/playwright/src/common/testType.ts)"]
  TestTypeImplClass --> TestFunctionality["test(), describe(), hooks, modifiers"]
  TestFunctionality --> Fixtures["Fixtures (worker & test scoped)"]
  TestFunctionality --> Expect["expect (assertion library)"]
  Fixtures --> BrowserFixture["browser (worker fixture)"]
  Fixtures --> ContextFixture["context (test fixture)"]
  Fixtures --> PageFixture["page (test fixture)"]
```

---

Sources:  
[packages/playwright/types/test.d.ts:1-171](),  
[utils/generate_types/overrides-test.d.ts:1-84](),  
[docs/src/test-api/class-testconfig.md:1-136](),  
[docs/src/test-fixtures-js.md:1-197](),  
[packages/playwright/src/index.ts:40-160](),  
[packages/playwright/src/common/testType.ts:34-124](),  
[packages/playwright/src/worker/testInfo.ts:50-130](),  
[packages/playwright/src/worker/timeoutManager.ts:1-60](),  
[docs/src/test-api/class-testproject.md:1-142](),  
[docs/src/test-api/class-test.md:1-232](),  
[packages/playwright/src/matchers/expect.ts:179-211]()

---

# Page: Test Configuration and Projects

# Test Configuration and Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/ci-intro.md](docs/src/ci-intro.md)
- [docs/src/ci.md](docs/src/ci.md)
- [docs/src/docker.md](docs/src/docker.md)
- [docs/src/test-api/class-fullconfig.md](docs/src/test-api/class-fullconfig.md)
- [docs/src/test-api/class-test.md](docs/src/test-api/class-test.md)
- [docs/src/test-api/class-testconfig.md](docs/src/test-api/class-testconfig.md)
- [docs/src/test-api/class-testoptions.md](docs/src/test-api/class-testoptions.md)
- [docs/src/test-api/class-testproject.md](docs/src/test-api/class-testproject.md)
- [docs/src/test-reporters-js.md](docs/src/test-reporters-js.md)
- [docs/src/test-sharding-js.md](docs/src/test-sharding-js.md)
- [docs/src/test-snapshots-js.md](docs/src/test-snapshots-js.md)
- [docs/src/test-webserver-js.md](docs/src/test-webserver-js.md)
- [packages/playwright-core/src/server/registry/dependencies.ts](packages/playwright-core/src/server/registry/dependencies.ts)
- [packages/playwright/src/common/configLoader.ts](packages/playwright/src/common/configLoader.ts)
- [packages/playwright/src/common/suiteUtils.ts](packages/playwright/src/common/suiteUtils.ts)
- [packages/playwright/src/common/testType.ts](packages/playwright/src/common/testType.ts)
- [packages/playwright/src/plugins/webServerPlugin.ts](packages/playwright/src/plugins/webServerPlugin.ts)
- [packages/playwright/src/runner/testGroups.ts](packages/playwright/src/runner/testGroups.ts)
- [packages/playwright/types/test.d.ts](packages/playwright/types/test.d.ts)
- [packages/utils/index.ts](packages/utils/index.ts)
- [packages/utils/processLauncher.ts](packages/utils/processLauncher.ts)
- [tests/playwright-test/config.spec.ts](tests/playwright-test/config.spec.ts)
- [tests/playwright-test/reporter-preprocess.spec.ts](tests/playwright-test/reporter-preprocess.spec.ts)
- [tests/playwright-test/shard.spec.ts](tests/playwright-test/shard.spec.ts)
- [tests/playwright-test/shuffle.spec.ts](tests/playwright-test/shuffle.spec.ts)
- [tests/playwright-test/web-server.spec.ts](tests/playwright-test/web-server.spec.ts)
- [utils/generate_types/overrides-test.d.ts](utils/generate_types/overrides-test.d.ts)

</details>



This document describes Playwright Test's configuration system, including the structure of configuration files, the `TestConfig` and `TestProject` interfaces, configuration inheritance, and project management.

---

## Overview

Playwright Test uses a configuration file (typically named `playwright.config.ts`) to define how tests are executed, including environment settings, per-project variations, and test lifecycle orchestration. The configuration system revolves around these main interfaces:

- **`TestConfig`**: The top-level configuration interface that represents the user-defined configuration exported from the config file.
- **`TestProject`**: Represents an individual project configuration within the `projects` array of `TestConfig`.

At runtime, Playwright fully resolves these configurations, merging user settings with defaults and CLI overrides into:

- **`FullConfig`**: The finalized, immutable test runner configuration.
- **`FullProject`**: The fully resolved project configuration with inheritance from global options applied.

The system enables advanced features such as:

- Defining multiple test projects with independent or dependent execution order
- Configuring teardown ordering between projects
- Fine-grained control over parallelism, sharding, and worker processes
- Filtering tests by grep patterns and tags
- Configuring TypeScript compilation with custom `tsconfig`
- Managing web server lifecycle during tests
- Flexible snapshot naming conventions through the `snapshotPathTemplate` system

Understanding these configuration abstractions and options is essential for fine-tuning test runs and organizing complex suites.

Sources: [packages/playwright/types/test.d.ts:109-252](), [docs/src/test-api/class-testconfig.md:1-18]()

---

## Configuration File Structure

### Exporting Configuration

A typical Playwright config file exports a configuration object via the `defineConfig()` helper function, which provides type hints and validation:

```typescript
// playwright.config.ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  timeout: 30000,
  reporter: 'list',
  use: {
    ignoreHTTPSErrors: true,
  },
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } },
    { name: 'firefox', use: { browserName: 'firefox' } },
  ],
});
```

This config defines global options (`timeout`, `reporter`, `use` options), and individual test projects with specific browser usage. The config file is parsed and type-checked as a `TestConfig` object.

---

### Diagram: Configuration File and Type Mapping

```mermaid
graph TB
    ConfigFile["playwright.config.ts"]
    DefineConfig["defineConfig() (packages/playwright/types/test.d.ts:278)"]
    TestConfigInterface["TestConfig<TestArgs, WorkerArgs> (packages/playwright/types/test.d.ts:210)"]
    
    ConfigFile -->|"exports default"| DefineConfig
    DefineConfig -->|"returns"| TestConfigInterface
    
    TestConfigInterface --> GlobalProps["Global Properties"]
    TestConfigInterface --> ProjectsProp["projects: Project[]"]
    
    GlobalProps --> Timeout["timeout: number"]
    GlobalProps --> Retries["retries: number"]
    GlobalProps --> UseOptions["use: UseOptions"]
    GlobalProps --> Reporter["reporter: ReporterDescription[]"]
    GlobalProps --> Workers["workers: number | string"]
    
    ProjectsProp --> TestProjectInterface["TestProject<TestArgs, WorkerArgs> (packages/playwright/types/test.d.ts:109)"]
    
    TestProjectInterface --> ProjName["name: string"]
    TestProjectInterface --> ProjUse["use: UseOptions"]
    TestProjectInterface --> ProjTestDir["testDir: string"]
    TestProjectInterface --> ProjDependencies["dependencies: string[]"]
    TestProjectInterface --> ProjTeardown["teardown: string"]
    
    GlobalProps -.inherits to.-> TestProjectInterface
```

Sources: [packages/playwright/types/test.d.ts:109-278](), [docs/src/test-api/class-testconfig.md:9-18]()

---

## TestConfig Interface

The `TestConfig` interface represents the global configuration for the test runner, including shared options and the array of projects.

### Core Test Properties

| Property         | Type               | Default              | Description                                                                                         |
|------------------|--------------------|----------------------|-----------------------------------------------------------------------------------------------------|
| `testDir`        | `string`           | Directory of config file | Root directory to scan for tests recursively                                                       |
| `timeout`        | `number`           | 30000 (30 seconds)   | Maximum timeout per test including all hooks                                                       |
| `tsconfig`       | `string?`          | `undefined`          | Path to a TypeScript configuration file for compiling tests                                        |
| `metadata`       | `Metadata`         | `{}`                 | Custom metadata accessible to reporters and plugins                                                |
| `captureGitInfo` | `object?`          | Environment dependent | Enables capturing of Git commit and diff metadata for better reporting                             |

### Execution Control Properties

| Property           | Type                     | Description                                                                          |
|--------------------|--------------------------|--------------------------------------------------------------------------------------|
| `workers`          | `number \| string`       | Number of parallel test workers or percentage of CPU to use                         |
| `fullyParallel`    | `boolean`                | Whether to run all tests fully parallel, including tests in the same file            |
| `globalTimeout`    | `number`                 | Maximum overall timeout for the entire test suite run                               |
| `maxFailures`      | `number`                 | Stop testing after the specified number of failed tests                            |
| `failOnFlakyTests` | `boolean?`               | Fail the run if any tests are marked as flaky (especially useful on CI)           |
| `forbidOnly`       | `boolean?`               | Fail if `test.only` is present in the test suite, useful to avoid accidental exclusives |

### Filtering and Matching

| Property     | Type                   | Description                                                                           |
|--------------|------------------------|---------------------------------------------------------------------------------------|
| `grep`       | `RegExp \| RegExp[]`   | Run only tests matching the provided regular expression(s)                           |
| `grepInvert` | `RegExp \| RegExp[]`   | Exclude tests matching the provided regular expression(s)                           |
| `tag`        | `string \| string[]`   | Tests must be tagged with these (tags start with `@` symbol)                        |
| `shard`      | `{ total: number; current: number }` | Runs a fraction (shard) of tests distributed across multiple machines                      |

### Implementation Notes

The `TestConfig` interface supports many additional options such as `retries`, `timeout`, reporter configuration, and `use` for per-test environment options. Global properties can be overridden per project.

Sources: [docs/src/test-api/class-testconfig.md:71-110](), [packages/playwright/types/test.d.ts:192-252]()

---

## TestProject Interface and Project Management

### Purpose

A `TestProject` configuration defines customization for a single test project. Projects allow running tests in multiple configurations simultaneously or in sequence, e.g., browsers, devices, or environments.

### Core Project Options

| Property       | Type                                   | Default               | Description                                                     |
|----------------|--------------------------------------|-----------------------|-----------------------------------------------------------------|
| `name`         | `string`                             | **Required**          | Unique name of the project                                      |
| `testDir`      | `string?`                           | Inherited             | Directory to find tests for this project                         |
| `use`          | `UseOptions<TestArgs, WorkerArgs>?` | Inherited from top-level | Browser and context options overrides for this project           |
| `dependencies` | `string[]?`                         | `[]`                  | List of project names this project depends on                    |
| `teardown`     | `string?`                           | `undefined`           | A project name that runs after this project's tests and teardown phases |

### Project Dependencies and Teardown

Projects can declare dependencies that must complete successfully before a dependent project runs. This allows multi-step orchestration such as global setup, environment preparation, and subsequent test execution.

A `teardown` project runs after the project and all projects depending on it have finished, useful for cleanup or reporting.

#### Example Project Dependency Setup

```typescript
projects: [
  {
    name: 'setup',
    testMatch: /global.setup.ts/,
    teardown: 'cleanup',
  },
  {
    name: 'chromium',
    use: devices['Desktop Chrome'],
    dependencies: ['setup'],
  },
  {
    name: 'firefox',
    use: devices['Desktop Firefox'],
    dependencies: ['setup'],
  },
  {
    name: 'cleanup',
    testMatch: /global.cleanup.ts/,
  },
]
```

---

### Diagram: Project Dependencies and Teardown Flow

```mermaid
graph LR
    TestConfig["TestConfig"]
    ProjectsArray["projects: Project[]"]
    
    TestConfig --> ProjectsArray
    
    ProjectsArray --> Setup["Project: setup<br/>teardown: 'cleanup'"]
    ProjectsArray --> Cleanup["Project: cleanup"]
    ProjectsArray --> P1["Project: chromium<br/>dependencies: ['setup']"]
    ProjectsArray --> P2["Project: firefox<br/>dependencies: ['setup']"]
    
    Setup -.runs before.-> P1
    Setup -.runs before.-> P2
    P1 -.runs after.-> Setup
    P2 -.runs after.-> Setup
    Setup -.triggers at end.-> Cleanup
```

### Default Projects

Projects may specify `default: true|false`. Projects with `default: false` run only when explicitly selected on the command line with `--project`. Projects with `default: false` but referenced as dependencies or for teardown still run automatically.

---

## Configuration Resolution and Merging

Playwright loads and resolves configuration files and merges them with command line overrides to produce the fully-resolved `FullConfig` and `FullProject` objects.

Key flow:

- The configuration file is parsed and optionally compiled (e.g., via TS).
- CLI options override config file values.
- Top-level `use` settings are merged with per-project `use` overrides.
- Dependency and teardown relations between projects are resolved and validated.

---

### Diagram: Internal Configuration Resolution

```mermaid
graph TB
    CLI["CLI Options (packages/playwright/src/program.ts)"]
    UserConfig["User Config (TestConfig) (playwright.config.ts)"]
    
    ConfigLoader["ConfigLoader (packages/playwright/src/common/configLoader.ts)"]
    
    FullConfig["FullConfig Object (packages/playwright/types/test.d.ts)"]
    FullProject["FullProject Object (packages/playwright/types/test.d.ts)"]
    
    CLI -->|"overrides"| FullConfig
    UserConfig -->|"base"| FullConfig
    ConfigLoader -->|"loads"| UserConfig
    
    FullConfig -->|"contains projects"| FullProject
```

Sources: [packages/playwright/types/test.d.ts:192-252](), [packages/playwright/src/common/configLoader.ts:1-50]()

---

## Sharding and Parallelism

Playwright supports sharding tests across multiple test runners or machines and controls parallel execution with the following primary config options:

- **Sharding (`shard`):** defined as `{ total: number; current: number }` to split tests into shards, e.g., `--shard=1/4`
- **Workers (`workers`):** number of concurrent worker processes; can be a count or a percentage like `'50%'`
- **Fully Parallel (`fullyParallel`):** boolean to run tests within the same file in parallel rather than serially

Sharding enables distributing tests across CI jobs or machines; workers control local concurrency.

Sources: [packages/playwright/types/test.d.ts:230-245](), [docs/src/test-api/class-testconfig.md:112-160]()

---

## Grep Filters

The system supports `grep` and `grepInvert` options for filtering tests by their titles or locations using RegExp patterns:

- `grep`: Runs only tests matching one or more regex patterns
- `grepInvert`: Excludes tests matching given regex patterns

Filters help focus runs on subsets of tests quickly.

Sources: [packages/playwright/types/test.d.ts:210-250](), [docs/src/test-api/class-testconfig.md:150-165]()

---

## `tsconfig` and TypeScript Support

Playwright supports specifying a `tsconfig` path in the config to guide TypeScript compilation for tests and config files.

Features:

- When provided, tests are compiled using the given tsconfig, respecting paths and compiler options.
- If omitted, Playwright falls back to default rules.
- Internally, `singleTSConfigPath` enforces a single tsconfig for consistent compilation.

Sources: [packages/playwright/src/common/config.ts:60-70]()

---

## Web Server Configuration (`webServer`)

Users can configure Playwright to automatically manage web servers required for tests. The configuration allows specifying how to start and monitor the web server.

| Property            | Type                           | Description                                                    |
|---------------------|--------------------------------|----------------------------------------------------------------|
| `command`           | `string`                      | The shell command used to start the web server                |
| `url`               | `string?`                     | URL to poll to verify the server is ready                     |
| `port`              | `number?`                     | TCP port to wait for the server to open before proceeding     |
| `reuseExistingServer`| `boolean?`                    | Skip launching if an existing server is detected at the port  |
| `env`               | `{ [key: string]: string }?` | Environment variables to pass to the server process           |

The web server starts before tests and will be automatically shut down afterwards, integrated into the test runner lifecycle.

Sources: [packages/playwright/types/test.d.ts:156-168](), [packages/playwright/src/plugins/webServerPlugin.ts:1-30](), [tests/playwright-test/web-server.spec.ts:20-150]()

---

## `snapshotPathTemplate` System

Playwright supports a flexible snapshot path naming system configured via `snapshotPathTemplate`. This controls where screenshots, DOM snapshots, and ARIA snapshots are stored and how they are organized on disk.

### Supported Template Variables

| Variable        | Description                                                                        |
|-----------------|------------------------------------------------------------------------------------|
| `{testDir}`     | The root directory for tests                                                      |
| `{projectName}` | The name of the current Playwright project                                        |
| `{testFilePath}`| The relative path to the test file within the test directory                      |
| `{arg}`         | Additional argument to the snapshot, e.g., parameter or custom variation label    |
| `{ext}`         | File extension appropriate for the snapshot type (e.g., `.png`, `.yml`)            |

### Example Configuration

```typescript
expect: {
  toHaveScreenshot: {
    pathTemplate: '{testDir}/__screenshots__/{projectName}/{testFilePath}/{arg}{ext}',
  },
  toMatchAriaSnapshot: {
    pathTemplate: '{testDir}/__aria__/{testFilePath}/{arg}.yml',
  },
}
```

This template allows snapshot files to be stored in structured directories per project and test file, improving organization and traceability.

Sources: [docs/src/test-api/class-testconfig.md:70-110](), [packages/playwright/types/test.d.ts:195-208]()

---

## Example Composite Configuration File

```ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  timeout: 30000,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : '50%',
  reporter: [
    ['list'],
    ['json', { outputFile: 'results.json' }],
    ['html', { open: 'on-failure' }],
  ],
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  globalTimeout: 30 * 60 * 1000, // 30 minutes
  shard: { total: 3, current: 1 },
  expect: {
    timeout: 10000,
    toHaveScreenshot: {
      pathTemplate: '{testDir}/__screenshots__/{projectName}/{testFilePath}/{arg}{ext}',
    },
    toMatchAriaSnapshot: {
      pathTemplate: '{testDir}/__aria__/{testFilePath}/{arg}.yml',
    },
  },
  use: {
    headless: true,
    viewport: { width: 1280, height: 720 },
    ignoreHTTPSErrors: true,
    baseURL: 'http://localhost:3000',
  },
  projects: [
    {
      name: 'chromium',
      use: {
        ...devices['Desktop Chrome'],
      },
      dependencies: ['setup'],
    },
    {
      name: 'firefox',
      use: {
        ...devices['Desktop Firefox'],
      },
      dependencies: ['setup'],
    },
    {
      name: 'setup',
      testMatch: /.*\.setup\.ts/,
      teardown: 'cleanup',
    },
    {
      name: 'cleanup',
      testMatch: /.*\.cleanup\.ts/,
    },
  ],
  webServer: {
    command: 'npm run start',
    port: 3000,
    reuseExistingServer: !process.env.CI,
  },
});
```

---

## Summary

Playwright Test's configuration system is centered on the `TestConfig` and `TestProject` types, enhanced by fully-resolved runtime equivalents. It supports:

- Per-project overrides and an inheritance hierarchy
- Explicit project dependencies and teardown ordering for multi-stage orchestration
- Parallelism and sharding controls for efficient test execution across machines
- Regex-based test filtering via grep and tag selectors
- Custom TypeScript compilation setups through `tsconfig`
- Integrated web server management
- A flexible snapshot path templating system for artifacts

Careful configuration unlocks powerful test orchestration and scalable automated testing workflows.

---

# Appendix: Code Entities Mapping

### Configuration Types and Helper Functions

```mermaid
graph LR
    TestConfig["TestConfig interface<br/>packages/playwright/types/test.d.ts:210"]
    TestProject["TestProject interface<br/>packages/playwright/types/test.d.ts:109"]
    FullConfig["FullConfig interface<br/>packages/playwright/types/test.d.ts:252"]
    FullProject["FullProject interface<br/>packages/playwright/types/test.d.ts:192"]
    defineConfig["defineConfig() helper<br/>packages/playwright/types/test.d.ts:278"]

    playwrightConfig["playwright.config.ts<br/>(User code)"]

    playwrightConfig --> defineConfig
    defineConfig --> TestConfig
    TestConfig --> TestProject
    TestConfig --> FullConfig
    TestProject --> FullProject
```

### Internal Configuration Management

```mermaid
graph TB
    FullConfigInternal["FullConfigInternal class<br/>packages/playwright/src/common/config.ts"]
    FullProjectInternal["FullProjectInternal class<br/>packages/playwright/src/common/config.ts"]
    ConfigLoader["ConfigLoader module<br/>packages/playwright/src/common/configLoader.ts"]
    CLIOptions["CLI Options<br/>packages/playwright/src/program.ts"]

    CLIOptions --> FullConfigInternal
    ConfigLoader --> FullConfigInternal
    FullConfigInternal --> FullProjectInternal
```

Sources: [packages/playwright/types/test.d.ts:90-278](), [packages/playwright/src/common/config.ts:40-150](), [packages/playwright/src/common/configLoader.ts]()

---

# Page: Fixtures and Lifecycle

# Fixtures and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/playwright/src/common/fixtures.ts](packages/playwright/src/common/fixtures.ts)
- [packages/playwright/src/common/ipc.ts](packages/playwright/src/common/ipc.ts)
- [packages/playwright/src/common/poolBuilder.ts](packages/playwright/src/common/poolBuilder.ts)
- [packages/playwright/src/index.ts](packages/playwright/src/index.ts)
- [packages/playwright/src/matchers/expect.ts](packages/playwright/src/matchers/expect.ts)
- [packages/playwright/src/runner/dispatcher.ts](packages/playwright/src/runner/dispatcher.ts)
- [packages/playwright/src/worker/fixtureRunner.ts](packages/playwright/src/worker/fixtureRunner.ts)
- [packages/playwright/src/worker/testInfo.ts](packages/playwright/src/worker/testInfo.ts)
- [packages/playwright/src/worker/testTracing.ts](packages/playwright/src/worker/testTracing.ts)
- [packages/playwright/src/worker/timeoutManager.ts](packages/playwright/src/worker/timeoutManager.ts)
- [packages/playwright/src/worker/workerMain.ts](packages/playwright/src/worker/workerMain.ts)
- [tests/playwright-test/fixture-errors.spec.ts](tests/playwright-test/fixture-errors.spec.ts)
- [tests/playwright-test/fixtures.spec.ts](tests/playwright-test/fixtures.spec.ts)
- [tests/playwright-test/playwright.artifacts.spec.ts](tests/playwright-test/playwright.artifacts.spec.ts)
- [tests/playwright-test/playwright.connect.spec.ts](tests/playwright-test/playwright.connect.spec.ts)
- [tests/playwright-test/playwright.fetch.spec.ts](tests/playwright-test/playwright.fetch.spec.ts)
- [tests/playwright-test/playwright.spec.ts](tests/playwright-test/playwright.spec.ts)
- [tests/playwright-test/playwright.trace.spec.ts](tests/playwright-test/playwright.trace.spec.ts)
- [tests/playwright-test/reporter-dot.spec.ts](tests/playwright-test/reporter-dot.spec.ts)
- [tests/playwright-test/reporter-github.spec.ts](tests/playwright-test/reporter-github.spec.ts)
- [tests/playwright-test/test-extend.spec.ts](tests/playwright-test/test-extend.spec.ts)
- [tests/playwright-test/test-ignore.spec.ts](tests/playwright-test/test-ignore.spec.ts)
- [tests/playwright-test/test-output-dir.spec.ts](tests/playwright-test/test-output-dir.spec.ts)
- [tests/playwright-test/test-parallel.spec.ts](tests/playwright-test/test-parallel.spec.ts)
- [tests/playwright-test/test-step.spec.ts](tests/playwright-test/test-step.spec.ts)
- [tests/playwright-test/test-use.spec.ts](tests/playwright-test/test-use.spec.ts)
- [tests/playwright-test/timeout.spec.ts](tests/playwright-test/timeout.spec.ts)
- [tests/playwright-test/types-2.spec.ts](tests/playwright-test/types-2.spec.ts)

</details>



## Purpose and Scope

This page provides an in-depth explanation of the fixture system used in `@playwright/test`. It covers how fixtures are defined and scoped (`worker` vs `test`), shows the dependency injection mechanics orchestrated by `FixtureRunner`, explains lifecycle hooks and test modifiers, and details teardown guarantees that ensure cleanup despite failures or timeouts. The page also documents the core built-in Playwright fixtures—`browser`, `context`, `page`, and `request`—and how users can extend them to create custom test environments.

For broader context, see related pages on test configuration ([4.1 Test Configuration and Projects]()), test execution ([4.3 Test Execution Architecture]()), and assertions ([4.4 Assertions and Expectations]()).

---

## What is a Fixture?

A **fixture** represents a resource or value that can be injected into tests and hooks. It abstracts setup and teardown logic to manage resources efficiently and declaratively.

Fixtures are defined as asynchronous setup functions with three parameters:
- The first is an object containing any **dependent fixtures**.
- The second is a `use` callback, invoked exactly once per setup to provide the fixture value.
- The third is optionally `TestInfo`, which contains metadata about the currently running test.

Example fixture structure:
```typescript
async ({ dep1, dep2 }, use, testInfo) => {
  // Setup: perform resource initialization.
  const resource = await createResource();

  // Yield fixture value to the consumer test/hook.
  await use(resource);

  // Teardown: runs after the test finishes.
  await resource.close();
}
```

The Playwright fixture system resolves and injects dependencies automatically based on parameter names, enforcing correct order of setup and teardown.

Fixtures can be defined and extended via:
```typescript
const test = baseTest.extend({
  myFixture: async ({ dep1 }, use) => { ... },
});
```
which returns a new `TestTypeImpl` test object embodying the extended fixtures [packages/playwright/src/worker/fixtureRunner.ts:86-104](), [packages/playwright/src/common/testType.ts:34-76]().

---

## Fixture Scopes

Fixtures have scoped lifetimes which dictate when they are initialized and torn down:

| Scope      | Lifetime Description                                    | Shared Across         |
|------------|----------------------------------------------------------|----------------------|
| `'test'`   | Setup before each test, teardown after test finishes     | Only that individual test |
| `'worker'` | Setup once per test worker process, teardown on worker exit  | All tests in that worker process |

### Scope constraints:

- `'worker'` fixtures **cannot** depend on `'test'` fixtures because test-scoped fixtures are recreated each test while worker-scoped fixtures are shared [packages/playwright/src/common/fixtures.ts:40-42]().

- Worker fixtures receive a lightweight `WorkerInfo` object instead of full `TestInfo` to avoid leaking test-specific details [packages/playwright/src/worker/fixtureRunner.ts:118-121]().

---

## Fixture Options

Fixtures can be defined as a function or with additional options in a tuple `[fn, options]`. The available options include:

| Option       | Type                                | Description                                                         |
|--------------|-----------------------------------|---------------------------------------------------------------------|
| `scope`      | `'test' | 'worker'`                 | Defines fixture scope                                              |
| `auto`       | `boolean | 'all-hooks-included'`    | Auto-setup fixture even if not explicitly requested               |
| `option`     | `boolean`                         | Marks fixture overridable by `test.use()`                          |
| `box`        | `boolean`                         | Enables hiding of internal stack frames in errors for clarity     |
| `timeout`    | `number`                         | Per-fixture independent timeout in milliseconds                   |

The `box` option helps to omit noisy internal frames from stack traces to improve diagnostics [packages/playwright/src/worker/fixtureRunner.ts:50-55,58-63]().

---

## Built-in Playwright Fixtures

The core Playwright test package provides baseline fixtures that form the foundation for browser automation testing. These fixtures are declared in `packages/playwright/src/index.ts` and arranged by scope.

### Worker-Scoped Fixtures

- **`playwright`**: The core Playwright API instance (from `playwright-core`), used to launch browsers, control contexts, etc. This fixture is created once per worker process and shared by all tests running there [packages/playwright/src/index.ts:77-80]().

- **`browser`**: A browser instance launched per worker. It respects configuration such as `browserName`, launch options, etc. This browser is reused across tests within the worker [packages/playwright/src/index.ts:66-72]().

### Test-Scoped Fixtures

- **`context`**: A fresh `BrowserContext` created for each test, to isolate storage, cookies, and permission grants per test [packages/playwright/src/index.ts:59-63]().

- **`page`**: A new `Page` created in the test's `context` to operate on a browser tab or window [packages/playwright/src/index.ts:40-41]().

- **`request`**: An `APIRequestContext` for HTTP API testing, either tied to the browser context for shared state or standalone for pure API tests [packages/playwright/src/index.ts:74-75]().

### Internal Artifact Management Fixture

- **`_setupArtifacts`**: An internal auto-run fixture that manages screenshot, video, tracing, and other test artifacts throughout the test execution lifecycle. It initializes an `ArtifactsRecorder` which handles creating and saving these artifacts to the output directory. This fixture ensures critical artifact collection even if other fixtures or hooks time out [packages/playwright/src/index.ts:84-93]().

---

## Fixture Lifecycle and Timeout Management

Fixture setup and teardown are orchestrated by the `FixtureRunner` and governed by timeouts managed via `TimeoutManager` through the `TestInfoImpl` API.

When a fixture is set up, the call flow is:

1. `FixtureRunner` calls `fixture.setup(testInfo, runnable)`.

2. The fixture calls `testInfo._runWithTimeout(runnable, fn)`, which sets up test-timeout enforcement.

3. `TimeoutManager` starts counting down allocated time for the runnable (setup/teardown/test).

4. The fixture function runs until it reaches the `await use()` call, yielding the fixture value.

5. After yielding, the test function runs.

6. Finally, teardown proceeds via `fixture.teardown(testInfo, runnable)` within the remaining timeout.

Each runnable (fixture setup/teardown, test body) has a timeout slot managed by `TimeoutManager`. This ensures the system does not hang indefinitely and cleans up appropriately [packages/playwright/src/worker/timeoutManager.ts:70-122](), [packages/playwright/src/worker/fixtureRunner.ts:108-116]().

### Diagram: Fixture Setup and Teardown with Timeout Enforcement

```mermaid
sequenceDiagram
    participant FR as "FixtureRunner"
    participant F as "FixtureInstance"
    participant TI as "TestInfoImpl"
    participant TM as "TimeoutManager"

    FR->>F: setup(testInfo, runnable)
    F->>TI: _runWithTimeout(runnable, setupFn)
    TI->>TM: withRunnable(runnable, callback)
    TM->>TM: start timer for runnable
    TM->>F: execute fixture function up to 'await use()'

    Note over F,TM: Test function executes here

    FR->>F: teardown(testInfo, runnable)
    F->>TI: _runWithTimeout(runnable, teardownFn)
    TI->>TM: withRunnable(runnable, callback)
    TM->>TM: start timer for teardown
    TM->>F: execute fixture teardown
```

---

### Teardown Guarantees and Failure Handling

- All fixture teardown functions are guaranteed to run if there is remaining time in the teardown timeout slot.

- If a fixture fails during setup (throws or does not call `use()`), the `failed` flag is set.

- Fixtures depending on a failed fixture abort their own setup early to avoid inconsistent states, but teardown proceeds for all that were created.

- Fixture teardown order respects dependency graph: teardown proceeds from root fixtures to leaves, recursively.

- Timeouts or errors in teardown do not prevent other fixtures from cleaning up; usage sets are cleared forcefully to preserve fixture integrity [packages/playwright/src/worker/fixtureRunner.ts:100-105,138-172]().

---

## FixtureRunner Internals

The `FixtureRunner` class is the engine that manages fixture lifecycles during test or worker execution.

Key responsibilities:

- Holds a map `instanceForId` from fixture registration IDs to current active `Fixture` instances.

- Maintains a `FixturePool` that resolves fixtures according to dependencies and configuration.

- Creates fixture instances in dependency order, managing their setup and caching the values.

- Provides selective teardown for either `'test'` or `'worker'` scopes, ensuring proper order and dependency cleanup.

- Works with `TestInfoImpl` to enforce timeouts and integrates with step instrumentation for reporting [packages/playwright/src/worker/fixtureRunner.ts:30-160]().

### Class Diagram: Key Fixture System Entities

```mermaid
classDiagram
    class FixtureRunner {
        +instanceForId: Map~string, Fixture~
        +pool: FixturePool
        +resolveFixtures(pool, names, testInfo)
        +teardownScope(scope, testInfo)
    }

    class Fixture {
        +registration: FixtureRegistration
        +value: any
        -_useFuncFinished: ManualPromise
        +setup(testInfo, runnable)
        +teardown(testInfo, runnable)
    }

    class TimeoutManager {
        -_defaultSlot: TimeSlot
        +withRunnable(runnable, cb)
        +setTimeout(timeout)
    }

    class TestTypeImpl {
        +fixtures: FixturesWithLocation[]
        +extend(fixtures)
        +beforeEach(fn)
    }

    FixtureRunner "1" --> "*" Fixture : manages
    Fixture "*" --> "1" FixtureRunner : belongsTo
    Fixture "1" --> "1" TimeoutManager : notifies via TestInfo
    TestTypeImpl "1" --> "*" FixtureRunner : configures pool for
```

---

## Lifecycle Hooks

`@playwright/test` exposes lifecycle hooks that can consume fixtures and integrate with the fixture system:

- **`test.beforeEach(fn)` / `test.afterEach(fn)`**: Called before/after every test. These can consume any fixture, including test-scoped ones [docs/src/test-api/class-test.md:180-236]().

- **`test.beforeAll(fn)` / `test.afterAll(fn)`**: Executed once per worker (per suite). These can only consume worker-scoped fixtures due to lifetime constraints [docs/src/test-api/class-test.md:130-178]().

Hooks are registered internally via `TestTypeImpl._hook` and linked to suites to run in the proper order [packages/playwright/src/common/testType.ts:184-199]().

### Hook and Fixture Execution Order Summary

1. Worker-scoped `beforeAll` hooks and fixtures (lazy setup on first use).
2. Test-scoped `beforeEach` hooks and fixtures (lazy setup per test).
3. Test function execution.
4. Test-scoped `afterEach` hooks and fixtures teardown.
5. Worker-scoped `afterAll` hooks and fixtures teardown (on worker exit).

---

## TestInfo and Step Instrumentation

The `TestInfoImpl` class manages metadata and runtime state of the active test and provides integration points for fixtures and lifecycle:

- Tracks test annotations, status, errors, retries, attachments, and step hierarchy [packages/playwright/src/worker/testInfo.ts:54-174]().

- Supports adding hierarchical `TestStepInternal` for every API call or user-defined `test.step()` with IPC events sent to the runner process, enabling detailed reporting and trace visualization.

### Step Lifecycle Diagram

```mermaid
graph TD
    A["TestInfoImpl._addStep"] --> B["onStepBegin IPC event"]
    B --> C["Execute Step Body"]
    C --> D["Step.complete()"]
    D --> E["onStepEnd IPC event"]
    E --> F["Update Test Report and Trace"]
```

### Tracing Integration

The `TestTracing` class manages recording Playwright API events during the test run based on configured trace modes (`on`, `on-first-retry`, etc.).

- Decides when to start live tracing and when to save or discard trace ZIP files.

- Integrates closely with fixture lifecycle for artifact collection [packages/playwright/src/worker/testTracing.ts:73-93,173-187]().

---

## Summary

The `@playwright/test` fixture system provides a robust, extensible mechanism for setting up and tearing down test environment components with precise lifecycle control.

- Fixtures declare resource dependencies via async setup functions with support for `worker` and `test` lifetimes.

- `FixtureRunner` orchestrates dependency resolution, setup, teardown, and integrates timeout management ensuring proper cleanup even in failure scenarios.

- Built-in fixtures provide powerful automation primitives (browser, context, page, request) which can be extended to customize test environments.

- Lifecycle hooks operate with fixtures enabling complex orchestrations around tests.

- `TestInfoImpl` and instrumentation emit rich data on steps and test execution, supported by tracing and artifact management.

This infrastructure underpins Playwright's ability to deliver scalable, reliable, and reproducible test runs.

---

# References

Sources:  
- [packages/playwright/src/worker/fixtureRunner.ts:30-172]()  
- [packages/playwright/src/common/testType.ts:34-76,180-199]()  
- [packages/playwright/src/common/fixtures.ts:35-42]()  
- [packages/playwright/src/index.ts:59-96]()  
- [packages/playwright/src/worker/timeoutManager.ts:70-122]()  
- [packages/playwright/src/worker/testInfo.ts:54-174]()  
- [packages/playwright/src/worker/testTracing.ts:73-93,173-187]()  
- [docs/src/test-api/class-test.md:130-243]()

---

# Page: Test Execution Architecture

# Test Execution Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/test-api/class-testinfoerror.md](docs/src/test-api/class-testinfoerror.md)
- [docs/src/test-cli-js.md](docs/src/test-cli-js.md)
- [docs/src/test-reporter-api/class-testerror.md](docs/src/test-reporter-api/class-testerror.md)
- [packages/playwright/src/cli/testActions.ts](packages/playwright/src/cli/testActions.ts)
- [packages/playwright/src/common/config.ts](packages/playwright/src/common/config.ts)
- [packages/playwright/src/common/fixtures.ts](packages/playwright/src/common/fixtures.ts)
- [packages/playwright/src/common/index.ts](packages/playwright/src/common/index.ts)
- [packages/playwright/src/common/ipc.ts](packages/playwright/src/common/ipc.ts)
- [packages/playwright/src/common/poolBuilder.ts](packages/playwright/src/common/poolBuilder.ts)
- [packages/playwright/src/common/process.ts](packages/playwright/src/common/process.ts)
- [packages/playwright/src/common/testLoader.ts](packages/playwright/src/common/testLoader.ts)
- [packages/playwright/src/index.ts](packages/playwright/src/index.ts)
- [packages/playwright/src/loader/loaderMain.ts](packages/playwright/src/loader/loaderMain.ts)
- [packages/playwright/src/matchers/expect.ts](packages/playwright/src/matchers/expect.ts)
- [packages/playwright/src/program.ts](packages/playwright/src/program.ts)
- [packages/playwright/src/runner/dispatcher.ts](packages/playwright/src/runner/dispatcher.ts)
- [packages/playwright/src/runner/lastRun.ts](packages/playwright/src/runner/lastRun.ts)
- [packages/playwright/src/runner/loadUtils.ts](packages/playwright/src/runner/loadUtils.ts)
- [packages/playwright/src/runner/loaderHost.ts](packages/playwright/src/runner/loaderHost.ts)
- [packages/playwright/src/runner/processHost.ts](packages/playwright/src/runner/processHost.ts)
- [packages/playwright/src/runner/tasks.ts](packages/playwright/src/runner/tasks.ts)
- [packages/playwright/src/runner/testRunner.ts](packages/playwright/src/runner/testRunner.ts)
- [packages/playwright/src/runner/workerHost.ts](packages/playwright/src/runner/workerHost.ts)
- [packages/playwright/src/worker/fixtureRunner.ts](packages/playwright/src/worker/fixtureRunner.ts)
- [packages/playwright/src/worker/testInfo.ts](packages/playwright/src/worker/testInfo.ts)
- [packages/playwright/src/worker/testTracing.ts](packages/playwright/src/worker/testTracing.ts)
- [packages/playwright/src/worker/timeoutManager.ts](packages/playwright/src/worker/timeoutManager.ts)
- [packages/playwright/src/worker/util.ts](packages/playwright/src/worker/util.ts)
- [packages/playwright/src/worker/workerMain.ts](packages/playwright/src/worker/workerMain.ts)
- [tests/playwright-test/cache.spec.ts](tests/playwright-test/cache.spec.ts)
- [tests/playwright-test/current-test-runner/.gitignore](tests/playwright-test/current-test-runner/.gitignore)
- [tests/playwright-test/current-test-runner/README.md](tests/playwright-test/current-test-runner/README.md)
- [tests/playwright-test/current-test-runner/globalSetup.ts](tests/playwright-test/current-test-runner/globalSetup.ts)
- [tests/playwright-test/current-test-runner/package.json](tests/playwright-test/current-test-runner/package.json)
- [tests/playwright-test/fixture-errors.spec.ts](tests/playwright-test/fixture-errors.spec.ts)
- [tests/playwright-test/playwright.artifacts.spec.ts](tests/playwright-test/playwright.artifacts.spec.ts)
- [tests/playwright-test/playwright.connect.spec.ts](tests/playwright-test/playwright.connect.spec.ts)
- [tests/playwright-test/playwright.spec.ts](tests/playwright-test/playwright.spec.ts)
- [tests/playwright-test/playwright.trace.spec.ts](tests/playwright-test/playwright.trace.spec.ts)
- [tests/playwright-test/runner.spec.ts](tests/playwright-test/runner.spec.ts)
- [tests/playwright-test/stdio.spec.ts](tests/playwright-test/stdio.spec.ts)
- [tests/playwright-test/test-list.spec.ts](tests/playwright-test/test-list.spec.ts)
- [tests/playwright-test/test-step.spec.ts](tests/playwright-test/test-step.spec.ts)
- [tests/playwright-test/timeout.spec.ts](tests/playwright-test/timeout.spec.ts)

</details>



## Purpose and Scope

This page gives a high-level overview of the internal architecture of Playwright Test's execution pipeline. It covers how test runs are started via the CLI, how tests are discovered and grouped, how they are dispatched to worker processes, how those workers execute tests, and how communication occurs between runner and workers. Key classes and modules introduced include the CLI program, `TestRun`/tasks, `Dispatcher`, `WorkerHost`, `WorkerMain`, `TestInfoImpl`, `TimeoutManager`, the watch mode infrastructure, and the IPC protocol between runner and workers.

This is a parent page linking to detailed child pages such as module loading and TypeScript transform. For configuration and fixtures, see [Test Configuration and Projects](#4.1) and [Fixtures and Lifecycle](#4.2). For assertion details, see [Assertions and Expectations](#4.4).

---

## Test Runner Architecture

Playwright Test executes tests via a robust, parallelized pipeline involving a main process coordinating work and multiple worker subprocesses performing test execution. The main process handles discovery, scheduling, and result aggregation, while workers run tests sequentially.

### Components Overview and Relationships

```mermaid
graph TB
    subgraph MainProcess ["Main Process (Runner)"]
        Runner["TestRun class (runner/tasks.ts)"]
        Loader["loadFileSuites() (runner/loadUtils.ts)\nbindFileSuiteToProject() (common/suiteUtils.ts)"]
        Dispatcher["Dispatcher class (runner/dispatcher.ts)\n_scheduleJob() / _runJobInWorker()"]
        JobDispatcher["JobDispatcher (runner/dispatcher.ts)\nrunInWorker()"]
    end

    subgraph WorkerProcess1 ["Worker Process 1"]
        WH1["WorkerHost (runner/workerHost.ts)\nSpawns child process"]
        WM1["WorkerMain (worker/workerMain.ts)\nrunTestGroup()"]
        WH1 -- "IPC(RunPayload)" --> WM1
    end

    subgraph WorkerProcessN ["Worker Process N"]
        WHN["WorkerHost"]
        WMN["WorkerMain\nrunTestGroup()"]
        WHN -- "IPC(RunPayload)" --> WMN
    end

    Config["FullConfigInternal (common/config.ts)"]
    TestFiles["Test files (*.spec.ts)"]

    Config --> Runner
    Runner --> Loader
    TestFiles --> Loader
    Loader -->|Suite tree| Dispatcher
    Dispatcher -->|Manages| JobDispatcher
    JobDispatcher -->|RunPayload| WH1
    JobDispatcher -->|RunPayload| WHN
    WM1 -- "TestBeginPayload / TestEndPayload" --> Dispatcher
    WMN -- "TestBeginPayload / TestEndPayload" --> Dispatcher
```

- **Runner (TestRun):** Coordinates the test run lifecycle, manages phases like setup, test execution, and reporting.
- **Loader:** Discovers test files, compiles them, and constructs a suite tree; binds suites to projects.
- **Dispatcher:** Controls scheduling of test groups across worker slots, ensuring balanced load and respecting test grouping (per file).
- **JobDispatcher:** Manages individual test group execution in a dedicated worker.
- **WorkerHost:** Spawns worker process and manages IPC.
- **WorkerMain:** Runs inside each worker process executing test groups, running tests sequentially, and reporting progress.

Sources: [packages/playwright/src/runner/dispatcher.ts:35-59](), [packages/playwright/src/worker/workerMain.ts:36-64](), [packages/playwright/src/common/ipc.ts:73-157]()

---

### Test Loading Process

Test loading is a multi-step procedure that discovers and compiles test files into reusable suite structures:

| Phase           | Description                                   | Key Functions                                   |
|-----------------|----------------------------------------------|------------------------------------------------|
| Discovery       | Find all test files matching config and CLI | `collectProjectsAndTestFiles()`                 |
| Compilation     | Compile and transform TypeScript/JS files   | `loadFileSuites()`                              |
| Suite Binding   | Attach suites to projects                     | `bindFileSuiteToProject()`                       |
| Grouping        | Cluster tests into independent test groups   | `createTestGroups()`                            |

Filtering test cases by grep patterns, locations, or list files is applied during this phase.

Sources: [packages/playwright/src/common/suiteUtils.ts:1-20](), [packages/playwright/src/runner/dispatcher.ts:38-41]()

---

### Test Dispatching and Worker Scheduling

The **Dispatcher** handles job scheduling:

- Maintains slots representing worker processes.
- Manages a queue of `TestGroup` objects; each group is a set of tests that run on the same worker.
- Attempts aggressive scheduling to keep workers busy.
- Enforces grouping by `workerHash` to preserve fixture and hook scoping in a file.

Individual jobs are run by `JobDispatcher`, which oversees IPC with the worker for the test group.

```mermaid
graph LR
    Dispatcher["Dispatcher"]
    JobDispatcher["JobDispatcher"]
    WorkerHost1["WorkerHost (Worker Process 1)"]
    WorkerHostN["WorkerHost (Worker Process N)"]

    Dispatcher --> JobDispatcher
    JobDispatcher --> WorkerHost1
    JobDispatcher --> WorkerHostN
```

Sources: [packages/playwright/src/runner/dispatcher.ts:95-186](), [packages/playwright/src/runner/dispatcher.ts:109-122]()

---

## Worker Process Architecture

Workers are isolated Node.js processes that run test groups sequentially and send results back.

### WorkerMain: Core Worker Execution Class

`WorkerMain` coordinates all worker activities:

```mermaid
graph TB
    WM["WorkerMain (worker/workerMain.ts)"]

    subgraph CoreComponents
        C["_config: FullConfigInternal"]
        P["_project: FullProjectInternal"]
        PB["_poolBuilder: PoolBuilder"]
        FR["_fixtureRunner: FixtureRunner"]
    end

    subgraph ExecutionState
        CT["_currentTest: TestInfoImpl | null"]
        AS["_activeSuites: Map<Suite, TestAnnotation[]>"]
        FE["_fatalErrors: TestInfoError[]"]
        RF["_runFinished: ManualPromise<void>"]
        IS["_isStopped: boolean"]
    end

    WM --> C
    WM --> P
    WM --> PB
    WM --> FR
    WM --> CT
    WM --> AS
    WM --> FE
    WM --> RF
    WM --> IS
```

- `FixtureRunner` handles fixture injection and lifecycle.
- Tracks current executing test (`_currentTest`).
- Maintains suites with active hooks.
- Uses a `ManualPromise` for asynchronous completion tracking.
- Handles graceful shutdown and error reporting.

Sources: [packages/playwright/src/worker/workerMain.ts:36-64]()

---

### Worker Lifecycle

The lifecycle of a worker includes:

1. **Initialization**: Sets worker environment variables and flags with worker index and parallel index. Notes itself as a worker process.
2. **Stdio hooking**: Overrides `stdout.write` and `stderr.write` to forward output events to the runner and append to active test trace logs.
3. **Test Group Execution**: Upon receiving a `RunPayload` via IPC, loads test files, resolves suites, builds test pools, and runs tests sequentially with fixture and timeout management.
4. **Graceful Shutdown**: On stop requests or run completion, performs fixture teardown, closes all browser instances, and reports any fatal errors.

Sources: [packages/playwright/src/worker/workerMain.ts:66-137](), [packages/playwright/src/common/ipc.ts:62-71]()

---

## Test Execution Flow

### Running a Test Group in WorkerMain

When a worker receives a `RunPayload` instructing to run a test group:

```mermaid
graph TB
    Start["WorkerMain.runTestGroup(RunPayload)"]
    Load["testLoader.loadTestFile()"]
    Bind["suiteUtils.bindFileSuiteToProject()"]
    BuildPools["poolBuilder.buildPools(suite)"]

    subgraph TestExecutionLoop
        RunTest["WorkerMain._runTest(test, retry)"]
        TestInfo["TestInfoImpl constructor"]
        Timeout["TestInfoImpl._runWithTimeout()"]
        Fixtures["FixtureRunner.resolveParametersForFunction()"]
    end

    Done["dispatchEvent('done', DonePayload)"]

    Start --> Load
    Load --> Bind
    Bind --> BuildPools
    BuildPools --> RunTest
    RunTest --> TestInfo
    TestInfo --> Timeout
    Timeout --> Fixtures
    Fixtures --> Done
```

Each test runs with full setup of fixtures and timeout guards, and completion is reported back.

Sources: [packages/playwright/src/worker/workerMain.ts:23-28](), [packages/playwright/src/worker/testInfo.ts:167-190]()

---

### TestInfoImpl: Managing Individual Test Lifecycle

`TestInfoImpl` is the central class managing a single test execution:

- Maintains status, errors, attachments, annotations, and duration.
- Supports hierarchical test step tracking (`TestStepInternal`).
- Provides APIs to mark conditions such as skip, fixme, fail, slow.
- Integrates timeout management via `TimeoutManager`.
- Coordinates fixture lifecycle through `FixtureRunner`.
- Handles user-defined steps, assertion steps, and internal API calls steps.
- Tracks retry attempts and supports custom messages and pausing.

Key responsibilities include running hooks, setting up fixtures, managing nested steps, and final teardown.

Sources: [packages/playwright/src/worker/testInfo.ts:86-166](), [packages/playwright/src/worker/workerMain.ts:110-137]()

---

### Test Step Hierarchy and Categories

Tests can organize work into steps, held as a hierarchical tree. Categories indicate the nature of each step:

| Category     | Meaning                                     |
|--------------|---------------------------------------------|
| `hook`       | Lifecycle hooks such as `beforeEach`, `afterAll` |
| `fixture`    | Setup or teardown steps for fixtures        |
| `pw:api`     | Playwright internal API calls                |
| `test.step`  | User-defined steps via `test.step()` blocks |
| `expect`     | Assertions                                   |
| `test.attach`| Attaching artifacts or logs                   |

The hierarchy aids detailed reporting and trace visualization.

Sources: [packages/playwright/src/worker/testInfo.ts:40-65](), [packages/playwright/src/index.ts:90-135]()

---

## Timeout Management with TimeoutManager

Timeouts are tracked by the `TimeoutManager` class which manages multiple overlapping timeout slots corresponding to different test phases (e.g., hooks, tests).

- `TestInfoImpl` delegates to `TimeoutManager` for current timeout and deadlines.
- Supports layered timeouts with correct preemption and extension semantics.
- Provides handling for timeout errors and propagates them to tests.

Relevant members:

| Method/Field        | Description                                      |
|---------------------|-------------------------------------------------|
| `timeout`           | Gets the current slot timeout (setter ignored). |
| `_deadline()`       | Returns absolute deadline and timeout in ms.     |
| `setTimeout()`      | Adjusts current test timeout slot.                |

Sources: [packages/playwright/src/worker/testInfo.ts:28-28](), [packages/playwright/src/worker/testInfo.ts:157-164]()

---

## IPC Protocol between Runner and Workers

The communication between the main runner process and worker processes is done via structured IPC messages defined in `common/ipc.ts`. These messages carry payloads representing commands, test status, steps, and attachments.

### Key IPC Payload Types

| Payload Type       | Role                                      | Important Fields/Description                     |
|--------------------|-------------------------------------------|-------------------------------------------------|
| `RunPayload`        | Runs a test group (list of tests)         | Test file, entries containing specific test retries and IDs |
| `TestBeginPayload`  | Signals test start                        | Contains `testId`, start times                   |
| `TestEndPayload`    | Signals test end                          | Includes test status, duration, errors           |
| `StepBeginPayload`  | Signals start of a test step               | Step id, parent id, category                      |
| `StepEndPayload`    | Signals end of a test step                 | Step id, error, attachments                        |
| `AttachmentPayload` | Signals adding an artifact attachment      | Name, path, body, contentType                      |

### Worker Initialization Parameters

Workers receive `WorkerInitParams` on startup containing:

```typescript
export type WorkerInitParams = {
  workerIndex: number;         // Worker slot index 
  parallelIndex: number;       // Parallel execution index 
  repeatEachIndex: number;     // Retry iteration number 
  projectId: string;           // Associated project ID
  config: SerializedConfig;    // Serialized full config
  artifactsDir: string;        // Directory for test artifacts
};
```

Sources: [packages/playwright/src/common/ipc.ts:62-71](), [packages/playwright/src/common/ipc.ts:73-157]()

---

## Watch Mode

Playwright Test supports a watch mode enabling continuous test execution triggered by file changes. The watch mode integrates deeply with the runner and dispatcher:

- Watches file system events for test files and source changes.
- Cancel and restart running tests or test groups as needed.
- Utilizes the same IPC and worker management mechanisms to restart tests efficiently.

Detailed implementation is covered in a separate watch mode page.

Sources: [packages/playwright/src/runner/watchMode.ts]()

---

## Summary of Key Classes and Modules

| Name             | Location                                         | Role                                             |
|------------------|-------------------------------------------------|--------------------------------------------------|
| **CLI Program**  | `packages/playwright/src/program.ts`             | Entrypoint parsing CLI options and starting test runs via `runTests()` |
| **TestRun**      | `runner/tasks.ts`                                 | Coordinates the overall test execution and phases |
| **Dispatcher**   | `runner/dispatcher.ts`                            | Manages scheduling test groups across worker slots |
| **WorkerHost**   | `runner/workerHost.ts`                            | Spawns and controls worker Node.js processes       |
| **WorkerMain**   | `worker/workerMain.ts`                            | Runs tests sequentially inside a worker process    |
| **TestInfoImpl** | `worker/testInfo.ts`                              | Tracks individual test state, steps, and results  |
| **TimeoutManager** | `worker/timeoutManager.ts`                       | Tracks layered test/hook timeouts                   |
| **IPC Protocol** | `common/ipc.ts`                                   | Defines structured messages for runner-worker communication |
| **Watch Mode**   | `runner/watchMode.ts`                             | Implements continuous test run re-execution on file changes |

---

## Additional Resources

- For details on module loading and runtime compilation: see [Module Loading and TypeScript Transform](#4.3.1).
- For configuration and test project model: see [Test Configuration and Projects](#4.1).
- For fixture system and lifecycle management: see [Fixtures and Lifecycle](#4.2).
- For assertion and expectation framework: see [Assertions and Expectations](#4.4).
- For deeper protocol communication architecture: see [Protocol Communication Architecture](#8.2).

---

# End of Test Execution Architecture

Sources:  
- [packages/playwright/src/runner/tasks.ts:35-173]()  
- [packages/playwright/src/runner/dispatcher.ts:35-186]()  
- [packages/playwright/src/worker/workerMain.ts:36-137]()  
- [packages/playwright/src/worker/testInfo.ts:40-179]()  
- [packages/playwright/src/common/ipc.ts:60-157]()  
- [packages/playwright/src/runner/watchMode.ts]()  
- [packages/playwright/src/program.ts:17-155]()

---

# Page: Module Loading and TypeScript Transform

# Module Loading and TypeScript Transform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/test-typescript-js.md](docs/src/test-typescript-js.md)
- [packages/playwright/src/runner/watchMode.ts](packages/playwright/src/runner/watchMode.ts)
- [packages/playwright/src/transform/babelBundle.ts](packages/playwright/src/transform/babelBundle.ts)
- [packages/playwright/src/transform/esmLoader.ts](packages/playwright/src/transform/esmLoader.ts)
- [packages/playwright/src/transform/esmLoaderSync.ts](packages/playwright/src/transform/esmLoaderSync.ts)
- [packages/playwright/src/transform/transform.ts](packages/playwright/src/transform/transform.ts)
- [packages/playwright/src/transform/tsconfig-loader.ts](packages/playwright/src/transform/tsconfig-loader.ts)
- [tests/config/commonFixtures.ts](tests/config/commonFixtures.ts)
- [tests/playwright-test/babel.spec.ts](tests/playwright-test/babel.spec.ts)
- [tests/playwright-test/esm.spec.ts](tests/playwright-test/esm.spec.ts)
- [tests/playwright-test/exit-code.spec.ts](tests/playwright-test/exit-code.spec.ts)
- [tests/playwright-test/global-setup.spec.ts](tests/playwright-test/global-setup.spec.ts)
- [tests/playwright-test/loader.spec.ts](tests/playwright-test/loader.spec.ts)
- [tests/playwright-test/playwright-test-fixtures.ts](tests/playwright-test/playwright-test-fixtures.ts)
- [tests/playwright-test/resolver.spec.ts](tests/playwright-test/resolver.spec.ts)
- [tests/playwright-test/watch.spec.ts](tests/playwright-test/watch.spec.ts)

</details>



This section documents the module loading pipeline in Playwright Test, focusing on how test files and configuration files written in TypeScript and JavaScript are compiled and loaded at runtime. It covers the key components and their interactions: configuration loader, Babel-based source transformation, compilation cache, ES Module loader hooks, TypeScript configuration (tsconfig) path resolution, and the runtime compilation system for test and config files.

---

## Overview

Playwright supports running tests and configuration files written in TypeScript and modern JavaScript by employing a custom loader and transformation pipeline. This pipeline compiles source files on the fly using Babel, enabling features such as:

- TypeScript syntax removal without typechecking
- JSX transformation respecting `tsconfig.json` options
- Source map support for better stack traces
- Compilation caching to improve performance on repeated runs
- Path aliasing based on `tsconfig.json` `baseUrl` and `paths`
- Custom ESM loader hooks to seamlessly integrate with Node.js module resolution

At runtime, Playwright dynamically loads the relevant TypeScript configuration per source file, applies path mappings, and transforms files accordingly. The system supports both CommonJS and ES modules, as well as importing JSON modules with import assertions.

---

## Key Components and Their Roles

| Component                  | Responsibilities                                                                                       | Main File(s)                     |
|----------------------------|----------------------------------------------------------------------------------------------------|---------------------------------|
| **Config Loader**           | Loads and validates Playwright configuration files, merges project configs, applies schema checks | `src/common/configLoader.ts`    |
| **Babel-based Transform**   | Uses Babel to transform TS/JS sources: strips types, transforms JSX, applies plugins, emits source maps | `src/transform/babelBundle.ts` |
| **Compilation Cache**       | Caches compiled JS and source maps both in-memory and on disk for reuse                              | `src/transform/compilationCache.ts` |
| **ES Module Loader Hooks**  | Custom Node.js ESM loader hooks for resolve and load to apply transformation during module loading   | `src/transform/esmLoader.ts`   |
| **Tsconfig Loader & Resolver** | Loads `tsconfig.json` and handles path alias resolution, baseUrl, and config inheritance         | `src/transform/tsconfig-loader.ts` |
| **Utilities**               | Helpers for matching files for transform, resolving import specifiers with respect to `tsconfig`    | `src/transform/transform.ts` and related utils |

---

## Data Flow and Execution Pipeline

This diagram summarizes the runtime flow from test/config import to module execution with transformation and caching:

```mermaid
sequenceDiagram
  participant RunnerProcess as "Main Runner Process"
  participant WorkerProcess as "Worker Process"
  participant NodeLoader as "Node.js ESM Loader"
  participant FSCache as "Filesystem + Compilation Cache"

  RunnerProcess->>NodeLoader: import `playwright.config.ts` or test file
  NodeLoader->>WorkerProcess: ESM loader hook triggers (`resolve`/`load`)
  WorkerProcess->>NodeLoader: run `resolveHook` to resolve specifier using tsconfig paths
  alt File needs transform
    WorkerProcess->>FSCache: check Compilation Cache for cached output
    alt cache miss
      WorkerProcess->>WorkerProcess: run `transformHook` (Babel + tsconfig)
      WorkerProcess->>FSCache: write compiled output & source map to cache
    end
    WorkerProcess->>NodeLoader: return transformed code and source maps to load
  else No transform needed
    WorkerProcess->>NodeLoader: provide source as-is
  end
  NodeLoader->>RunnerProcess: module loaded and executed
```

### Explanation:

- The main Playwright runner starts loading configuration or test files.
- Node.js ESM loader intercepts imports using `resolve` and `load` hooks overridden by Playwright.
- `resolveHook` applies tsconfig path mappings, resolving aliases to physical files.
- If the file matches transform conditions (TypeScript/JS, not in node_modules excluded), `transformHook` runs Babel-based transform.
- Transformed code and source maps are cached and returned to Node.js loader.
- Source map support is installed to display original sources on stack traces.
- The loaded module executes in Node.js with transformations applied transparently.

Sources:  
`packages/playwright/src/transform/esmLoader.ts:17-97`  
`packages/playwright/src/transform/transform.ts:37-177`  
`packages/playwright/src/transform/compilationCache.ts:1-176`  
`packages/playwright/src/common/configLoader.ts:75-125`  

---

## Config Loader Pipeline

Playwright uses a dedicated **config loader** responsible for:

- Importing and resolving the Playwright configuration file (`playwright.config.ts` or `.js`).
- Validating configuration schema and options, emitting errors for invalid settings.
- Merging multiple configurations and projects via `defineConfig`.
- Setting initial transform configuration, notably specifying external modules not to transform.
- Optionally setting a single TypeScript config to use for all transformations, overriding per-file resolution.

This loader bridges between the user config file and the runtime environment, loading config files with support for TypeScript and ES Modules while applying validation and merges.

Internally, config loading triggers the loader pipeline that runs Babel transforms and respects tsconfig path mapping, ensuring seamless usage of aliases and TS features in the config.

Sources:  
`packages/playwright/src/common/configLoader.ts:89-125`  
`packages/playwright/src/common/configLoader.ts:31-87`  

---

## Babel-based Transform with TypeScript Support

The core transform occurs in `babelBundle.ts`, implementing:

- TypeScript support by stripping types via Babel preset-typescript without full typechecking.
- Removal of `declare` class properties and uninitialized fields when `useDefineForClassFields` is false.
- JSX transform that respects `jsx`, `jsxFactory`, `jsxFragmentFactory`, and `jsxImportSource` options configured in tsconfig.
- Plugins supporting modern JavaScript features such as:
  - Decorators (2023 syntax)
  - Class properties and private methods
  - Optional chaining, nullish coalescing
  - Numeric separators, logical assignment operators
  - Export namespace from
- Source maps are included inline in the transformed output to enable accurate stack traces.
- Transforming CommonJS imports for interop when files are loaded in non-ESM contexts.
- Special handling for TS export assignments (`export =`) rewritten as `module.exports =`.

The transform pipeline is carefully designed to avoid cyclic transformations and to handle legacy and modern JavaScript features uniformly.

In particular, it supports `.ts`, `.tsx`, `.mts`, `.cts` for TypeScript, and `.js`, `.jsx` for JavaScript/JSX files.

Sources:  
`packages/playwright/src/transform/babelBundle.ts:1-175`  

---

## Compilation Cache

Playwright uses a **compilation cache** to speed up repeated transformations and test runs by:

- Caching both JavaScript output and source maps in memory and on disk
- Hashing file contents with SHA-1 and file paths to identify unique cache keys
- Prefixing cached files with hashes to detect incomplete writes
- Supporting cache sharing and incremental builds among multiple worker processes
- Collecting file dependencies during transform for tracking module imports and watch mode
- Installing source map support (`source-map-support`) for runtime mapping errors to original sources
- Writing cache files only from main runner to avoid races; workers read from cache

The cache reduces overhead on initial and repeated runs, and also provides file dependency data for watch mode and test reruns upon file changes.

Sources:  
`packages/playwright/src/transform/compilationCache.ts:1-176`  

---

## ES Module Loader Hooks (Custom ESM Loader)

Playwright implements a custom Node.js ESM loader (used with `--loader`) that overrides two major hooks:

### 1. `resolve` Hook

- Removes Playwright’s internal `.esm.preflight` extension used for dependency tracking.
- Applies path remapping based on loaded tsconfig paths using `resolveHook`.
- Uses Node’s default resolve for fallback.
- Collects loaded file dependencies during resolution for watch mode and compilation cache.

### 2. `load` Hook

- Filters out unsupported file formats, style files, and files that should not be transformed.
- For transformable files:
  - Reads file contents.
  - Applies `transformHook` (Babel transform + tsconfig options).
  - Sends serialized cache information back to main process.
  - Returns transformed source and source maps with appropriate format (`commonjs` or `module`).
- For `.esm.preflight` requests returns empty source (used internally).

### Communication

- Uses `PortTransport` abstraction over `MessagePort` for inter-process communication to coordinate:
  - Configuring transform options (`setSingleTSConfig`, `setTransformConfig`)
  - Adding to and requesting compilation cache
  - Start/stop dependency collection

This integration ensures the test runner transparently compiles and loads all relevant test and config files as ES modules, respecting all transform and resolution logic.

Sources:  
`packages/playwright/src/transform/esmLoader.ts:1-139`  

---

## TypeScript Configuration and Path Resolution

Playwright supports detailed TypeScript configuration awareness by loading and interpreting tsconfig files on demand:

- Uses recursive loading and merging of `tsconfig.json` and `jsconfig.json` using `loadTsConfig`.
- Extracts and validates relevant compiler options:
  - `baseUrl`: base path for module resolution
  - `paths`: alias definitions and wildcards for import remapping
  - `allowJs`: whether JS files should be transformed
  - `jsx`, `jsxFactory`, `jsxFragmentFactory`, `jsxImportSource`
  - `useDefineForClassFields` and `target` to govern class field transforms
- Maintains cache of parsed tsconfig data keyed by folder path for efficiency.
- Supports nested and extended configs for fine-grained control.
- Implements longest prefix matching on import specifier to resolve alias according to TS semantics.
- During `resolveHook` in the loader, uses this information to rewrite import specifiers into resolved file URLs.

Playwright picks up closest tsconfig for each file unless a single tsconfig is specified forcibly via CLI options or via config.

Sources:  
`packages/playwright/src/transform/tsconfig-loader.ts:24-161`  
`packages/playwright/src/transform/transform.ts:73-177`  

---

## Integration: Test Files and Configs Runtime Compilation

At runtime, Playwright compiles and loads test files and config files as follows:

- Test files with extensions `.ts`, `.tsx`, `.js`, `.jsx`, `.mjs` (including ESM and CommonJS) are imported via the Playwright-provided Node.js ESM loader.
- Source is transformed using Babel:
  - TypeScript syntax is stripped.
  - JSX is transpiled respecting tsconfig JSX options.
  - Modern JS features and class fields are handled correctly.
- Transformed code is cached and source maps embedded.
- Imports honor `tsconfig.json` path aliases, enabling convenient module imports.
- Playwright’s configuration files (e.g. `playwright.config.ts`) are loaded similarly, allowing TS and ES Modules usage.
- Source map support and error handling provide precise diagnostics showing original source lines and columns.
- The system supports import assertions and experimental import attributes.
- Unit tests inside the repository verify correctness of syntax error reporting, proper module resolution, and transformation correctness.

Example test cases exercise scenarios such as:

- Handling syntax errors with clear location reporting
- Importing ESM files from TypeScript sources with path mapping
- Validating config object structures at runtime
- Using import attributes with JSON modules
- Supporting mixed CJS/ESM file extensions
- Verifying source map correctness in stack traces

Sources:  
`tests/playwright-test/loader.spec.ts`  
`tests/playwright-test/esm.spec.ts`  

---

## Summary Diagram of Module Loading Pipeline with Code Entities

```mermaid
graph TD
  A["playwright.config.ts / test file import"] --> B[Node.js ESM Loader Hooks]
  B -->|resolve| C["resolveHook(filename, specifier)"]
  C --> D[loadTsConfig + tsconfig paths mapping]
  B -->|load| E["transformHook(code, filename, moduleUrl)"]
  E --> F[Babel-based transform (babelTransform) with TS Plugins]
  F --> G[Compilation Cache: memory + disk cache]
  G --> H["source-map-support installed for stack traces"]
  H --> I["Module executes with mapped source locations"]

  subgraph Config Loader
    J[configLoader.loadConfig()]
    J --> A
    J --> D
    J --> G
  end

  subgraph Compilation Cache
    G --> K[read/write cached JS & source maps]
  end
```

---

## Detailed Function/Class References

| Name                         | Description                                                       | File and Lines                          |
|------------------------------|------------------------------------------------------------------|---------------------------------------|
| `loadConfig()`               | Loads, validates and merges Playwright config, sets initial tsconfig | `src/common/configLoader.ts:102-125` |
| `defineConfig()`             | Merges config objects and projects                              | `src/common/configLoader.ts:31-87`    |
| `transformHook()`            | Runs Babel transform to compile TS/JS with JSX and TS features  | `src/transform/transform.ts:37-177`   |
| `resolveHook(filename, specifier)` | Resolves imports applying tsconfig path mapping and aliases   | `src/transform/transform.ts:139-177`  |
| `babelTransform()`           | Babel transform function with plugins handling TypeScript and JSX | `src/transform/babelBundle.ts:160-179`|
| `esmLoader.resolve()`        | ESM loader hook for module specifier resolution                 | `src/transform/esmLoader.ts:31-48`    |
| `esmLoader.load()`           | ESM loader hook for source loading and transformation            | `src/transform/esmLoader.ts:64-97`    |
| `loadTsConfig()`             | Loads and merges tsconfig.json files recursively                 | `src/transform/tsconfig-loader.ts:64-146` |
| `getFromCompilationCache()`  | Retrieves cached compiled code based on content hash             | `src/transform/compilationCache.ts:127-167` |
| `installSourceMapSupport()`  | Sets up source map support for runtime error stack mapping       | `src/transform/compilationCache.ts:67-87` |

---

## Summary

Playwright implements a robust, runtime module loading and TypeScript transform pipeline that seamlessly supports:

- Config files and test files written in TypeScript and modern JavaScript
- Babel transform pipeline respecting user tsconfig and JSX configuration
- Powerful caching of compiled output for performance acceleration
- Custom Node.js ESM loader hooks to intercept module resolution and loading
- Accurate path alias mapping according to tsconfig `baseUrl` and `paths`
- Integrated source map support for detailed error reporting
- Support for ESM interop, import assertions, and latest language features

This infrastructure allows developers to work naturally with TypeScript and advanced JavaScript features in Playwright tests and configs without external build steps, with performant incremental recompilation and excellent debugging experience.

---

**Sources:**

- `tests/playwright-test/loader.spec.ts`  
- `tests/playwright-test/esm.spec.ts`  
- `packages/playwright/src/common/configLoader.ts` (lines 20-125)  
- `packages/playwright/src/transform/transform.ts` (lines 37-177)  
- `packages/playwright/src/transform/babelBundle.ts` (lines 1-175)  
- `packages/playwright/src/transform/compilationCache.ts` (lines 1-176)  
- `packages/playwright/src/transform/esmLoader.ts` (lines 1-139)  
- `packages/playwright/src/transform/tsconfig-loader.ts` (lines 24-161)

---

# Page: Assertions and Expectations

# Assertions and Expectations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api-testing-csharp.md](docs/src/api-testing-csharp.md)
- [docs/src/api/class-apiresponseassertions.md](docs/src/api/class-apiresponseassertions.md)
- [docs/src/api/class-locatorassertions.md](docs/src/api/class-locatorassertions.md)
- [docs/src/api/class-pageassertions.md](docs/src/api/class-pageassertions.md)
- [docs/src/api/class-playwrightassertions.md](docs/src/api/class-playwrightassertions.md)
- [docs/src/api/class-snapshotassertions.md](docs/src/api/class-snapshotassertions.md)
- [docs/src/aria-snapshots.md](docs/src/aria-snapshots.md)
- [docs/src/test-assertions-csharp-java-python.md](docs/src/test-assertions-csharp-java-python.md)
- [docs/src/test-assertions-js.md](docs/src/test-assertions-js.md)
- [docs/src/webview2.md](docs/src/webview2.md)
- [packages/injected/src/ariaSnapshot.ts](packages/injected/src/ariaSnapshot.ts)
- [packages/playwright/src/matchers/matcherHint.ts](packages/playwright/src/matchers/matcherHint.ts)
- [packages/playwright/src/matchers/matchers.ts](packages/playwright/src/matchers/matchers.ts)
- [packages/playwright/src/matchers/toBeTruthy.ts](packages/playwright/src/matchers/toBeTruthy.ts)
- [packages/playwright/src/matchers/toEqual.ts](packages/playwright/src/matchers/toEqual.ts)
- [packages/playwright/src/matchers/toHaveURL.ts](packages/playwright/src/matchers/toHaveURL.ts)
- [packages/playwright/src/matchers/toMatchAriaSnapshot.ts](packages/playwright/src/matchers/toMatchAriaSnapshot.ts)
- [packages/playwright/src/matchers/toMatchSnapshot.ts](packages/playwright/src/matchers/toMatchSnapshot.ts)
- [packages/playwright/src/matchers/toMatchText.ts](packages/playwright/src/matchers/toMatchText.ts)
- [packages/playwright/src/runner/rebase.ts](packages/playwright/src/runner/rebase.ts)
- [packages/utils/comparators.ts](packages/utils/comparators.ts)
- [tests/page/expect-boolean.spec.ts](tests/page/expect-boolean.spec.ts)
- [tests/page/expect-matcher-result.spec.ts](tests/page/expect-matcher-result.spec.ts)
- [tests/page/expect-misc.spec.ts](tests/page/expect-misc.spec.ts)
- [tests/page/expect-to-have-text.spec.ts](tests/page/expect-to-have-text.spec.ts)
- [tests/page/page-aria-snapshot-ai.spec.ts](tests/page/page-aria-snapshot-ai.spec.ts)
- [tests/page/page-aria-snapshot.spec.ts](tests/page/page-aria-snapshot.spec.ts)
- [tests/page/to-match-aria-snapshot.spec.ts](tests/page/to-match-aria-snapshot.spec.ts)
- [tests/playwright-test/aria-snapshot-file.spec.ts](tests/playwright-test/aria-snapshot-file.spec.ts)
- [tests/playwright-test/expect.spec.ts](tests/playwright-test/expect.spec.ts)
- [tests/playwright-test/golden.spec.ts](tests/playwright-test/golden.spec.ts)
- [tests/playwright-test/to-have-screenshot.spec.ts](tests/playwright-test/to-have-screenshot.spec.ts)
- [tests/playwright-test/update-aria-snapshot.spec.ts](tests/playwright-test/update-aria-snapshot.spec.ts)

</details>





This page documents the `expect` assertion API in `@playwright/test`: how it dispatches to assertion classes, what each assertion class provides, how snapshot-based matchers work, and how the system is configured. For details about how test fixtures (`page`, `context`, etc.) are set up before assertions run, see [Fixtures and Lifecycle](#4.2). For how assertion failures are surfaced in the runner pipeline, see [Test Execution Architecture](#4.3).

## Overview

The `expect` function exported from `@playwright/test` is the central entry point for all assertions. It inspects the type of its argument at the TypeScript level and dispatches to specialized assertion interfaces: `LocatorAssertions`, `PageAssertions`, `APIResponseAssertions`, or `GenericAssertions`.

Playwright-specific assertions (`LocatorAssertions`, `PageAssertions`) are *web-first*: they automatically retry until the condition is met or a timeout expires, leveraging Playwright's smart waiting mechanisms to reduce flakiness [docs/src/test-assertions-js.md:25-28](). Generic assertions are synchronous and fail immediately [docs/src/test-assertions-js.md:64-69]().

## The `expect` Entry Point

The `expect` function is created via `createExpect` [packages/playwright/src/matchers/expect.ts:229-270](). It returns a proxy of matchers that include both standard generic matchers and Playwright's custom asynchronous matchers [packages/playwright/src/matchers/expect.ts:182-227]().

### Assertion Dispatch Flow

```mermaid
flowchart TD
    call["expect(value)"]
    call --> dispatch{"SpecificMatchers\ndispatch on T"}
    dispatch -->|"T extends Page"| PA["PageAssertions\n+ AllowedGenericMatchers"]
    dispatch -->|"T extends Locator"| LA["LocatorAssertions\n+ AllowedGenericMatchers"]
    dispatch -->|"T extends APIResponse"| AA["APIResponseAssertions\n+ AllowedGenericMatchers"]
    dispatch -->|"T extends Function"| FA["GenericAssertions\n+ SnapshotAssertions\n+ FunctionAssertions"]
    dispatch -->|"other T"| GA["GenericAssertions\n+ SnapshotAssertions"]

    LA --> not1["not\n(negated)"]
    PA --> not2["not\n(negated)"]
    GA --> not3["not\n(negated)"]
    GA --> resolves["resolves\n(unwrap Promise)"]
    GA --> rejects["rejects\n(unwrap rejection)"]
```

This dispatch mechanism not only routes assertions to the proper specialized classes but also provides fluent modifiers like `.not` for negation, `.resolves` / `.rejects` for Promises, supporting complex assertion expressions.

### Class and Type Relationships

```mermaid
classDiagram
    class Expect {
        +call(value T) MakeMatchers
        +soft(value T) MakeMatchers
        +poll(fn) PollMatchers
        +extend(matchers) Expect
        +configure(config) Expect
        +not AsymmetricMatchers
    }
    class MakeMatchers {
        +not MakeMatchers
        +resolves MakeMatchers
        +rejects MakeMatchers
    }
    class LocatorAssertions {
        +toBeVisible()
        +toBeHidden()
        +toHaveText()
        +toHaveAttribute()
        +toMatchAriaSnapshot()
        +toHaveScreenshot()
    }
    class PageAssertions {
        +toHaveURL()
        +toHaveTitle()
        +toHaveScreenshot()
    }
    class APIResponseAssertions {
        +toBeOK()
    }
    class GenericAssertions {
        +toBe()
        +toEqual()
        +toContain()
        +toMatch()
        +toThrow()
        +toMatchSnapshot()
    }

    Expect --> MakeMatchers : "returns"
    MakeMatchers --> LocatorAssertions : "when T=Locator"
    MakeMatchers --> PageAssertions : "when T=Page"
    MakeMatchers --> APIResponseAssertions : "when T=APIResponse"
    MakeMatchers --> GenericAssertions : "otherwise"
```

This class hierarchy clearly partitions assertion types by the kind of subject they handle, helping to maintain typed safety, discoverability, and specialized implementations for each category.

Sources: [packages/playwright/src/matchers/expect.ts:182-305](), [docs/src/api/class-locatorassertions.md:1-4](), [docs/src/api/class-pageassertions.md:1-4]()

## LocatorAssertions

`LocatorAssertions` provide assertion methods focused on the state and properties of `Locator` objects, which represent element handles or element queries in the page. These methods often internally instruct the browser-side injected script to poll or inspect element state until the expected condition is met or a configurable timeout expires, enabling stable assertions even with dynamic content changes [docs/src/api/class-locatorassertions.md:1-239]().

### Visibility and Attachment Assertions

| Method              | Description                                     | Reference                            |
|---------------------|------------------------------------------------|------------------------------------|
| `toBeVisible(options?)`    | Expect element to be attached to DOM and visible | [docs/src/api/class-locatorassertions.md:191-195]() |
| `toBeHidden(options?)`     | Expect element to either be hidden or detached      | [docs/src/api/class-locatorassertions.md:167-171]() |
| `toBeAttached(options?)`   | Expect element to be attached in the DOM            | [docs/src/api/class-locatorassertions.md:91-95]()   |
| `toBeInViewport(options?)` | Expect element to be at least partially in viewport | [docs/src/api/class-locatorassertions.md:176-180]() |

### State Assertions

| Method              | Description                                | Reference                            |
|---------------------|--------------------------------------------|------------------------------------|
| `toBeChecked(options?)`    | Checkbox or radio element is checked      | [docs/src/api/class-locatorassertions.md:105-109]() |
| `toBeDisabled(options?)`   | Element is disabled                        | [docs/src/api/class-locatorassertions.md:114-118]() |
| `toBeEnabled(options?)`    | Element is enabled                         | [docs/src/api/class-locatorassertions.md:145-149]() |
| `toBeEditable(options?)`   | Element is editable                        | [docs/src/api/class-locatorassertions.md:123-127]() |
| `toBeFocused(options?)`    | Element currently has keyboard focus      | [docs/src/api/class-locatorassertions.md:158-162]() |
| `toBeEmpty(options?)`      | Element’s content or value is empty       | [docs/src/api/class-locatorassertions.md:136-140]() |

### Content and Attribute Assertions

| Method                 | Description                                      | Reference                            |
|------------------------|------------------------------------------------|------------------------------------|
| `toHaveText(expected, options?)`      | Text content matches string or regular expression | [docs/src/api/class-locatorassertions.md:12-13]()  |
| `toContainText(expected, options?)`   | Text content contains substring                     | [docs/src/api/class-locatorassertions.md:79-81]()  |
| `toHaveAttribute(name, value?, options?)` | Attribute exists and optionally matches value       | [docs/src/test-assertions-js.md:46]()              |
| `toHaveClass(expected, options?)`     | Class attribute contains expected classes           | [docs/src/test-assertions-js.md:47]()              |
| `toHaveCount(count, options?)`        | Locator resolves to exactly N elements               | [tests/page/expect-misc.spec.ts:20-30]()           |

### ARIA Snapshot Matching

- `toMatchAriaSnapshot(expected?, options?)` allows asserting that the accessible ARIA tree or a portion of it matches an expected serialized snapshot, supporting robust accessibility testing [docs/src/api/class-locatorassertions.md:57]().

- This matcher integrates with Playwright's injected ARIA snapshot generation and uses the internal serialization as YAML, with ability to specify snapshot mode (`'ai'`, `'default'`, `'codegen'`, etc.) and depth.

- Internally, it leverages the injected script to create ARIA snapshots of element subtrees, enabling assertions on both element attributes/states and accessibility tree contents.

Sources: [docs/src/api/class-locatorassertions.md:1-250](), [docs/src/test-assertions-js.md:30-62](), [tests/page/page-aria-snapshot.spec.ts:21-25]()

## PageAssertions

`PageAssertions` apply to `Page` objects and are focused on asserting global page properties or page-level state.

| Method               | Description                                  | Reference                            |
|----------------------|----------------------------------------------|------------------------------------|
| `toHaveURL(url, options?)`     | Page URL matches expected string or pattern | [docs/src/api/class-pageassertions.md:12]() |
| `toHaveTitle(title, options?)` | Page title matches expected string or pattern | [docs/src/api/class-pageassertions.md:97]() |
| `toHaveScreenshot(name?, options?)` | Page screenshot matches a baseline snapshot     | [docs/src/api/class-pageassertions.md:238]() |
| `toMatchAriaSnapshot(expected?, options?)` | ARIA snapshot of the page's body                     | [docs/src/api/class-pageassertions.md:141]() |

- The ARIA snapshot matcher on `Page` works similarly to the one on `Locator` but captures the root accessible tree of the entire page or a specified subset.

- `toHaveScreenshot` for `Page` integrates tightly with Playwright's screenshot system and snapshot comparison logic.

Sources: [docs/src/api/class-pageassertions.md:1-263](), [docs/src/test-assertions-js.md:58-61]()

## APIResponseAssertions

API response-specific assertions, like `toBeOK()`, assert on HTTP response statuses or qualities.

Sources: [docs/src/api/class-apiresponseassertions.md]()

## GenericAssertions

These are standard synchronous assert matchers that work with generic JavaScript values, allowing simple value comparisons and error checking.

| Method                 | Description                               | Reference                            |
|------------------------|-------------------------------------------|------------------------------------|
| `toBe(expected)`            | Strict equality                          | [docs/src/test-assertions-js.md:72]() |
| `toEqual(expected)`         | Deep equality                            | [docs/src/test-assertions-js.md:88]() |
| `toContain(expected)`       | Collection contains element              | [docs/src/test-assertions-js.md:85]() |
| `toMatch(expected)`         | String matches RegExp                    | [docs/src/test-assertions-js.md:92]() |
| `toThrow(expected)`         | Function throws error                    | [docs/src/test-assertions-js.md:110]() |
| `toMatchSnapshot(name?, options?)` | File snapshot matching                 | [packages/playwright/src/matchers/toMatchSnapshot.ts:91-93]() |

Sources: [docs/src/test-assertions-js.md:70-110](), [packages/playwright/src/matchers/expect.ts:24-49]()

## Snapshot-Based Matchers

Snapshot matchers verify test outputs against stored baselines (snapshots) on disk, enabling visual regression and accessibility regression testing.

### `toHaveScreenshot(name?, options?)`

- This matcher compares the current screenshot of a page or locator against a stored baseline image file.

- The core logic is encapsulated in the `SnapshotHelper` class, which calculates snapshot file paths (expected, actual, diff) relative to the test output directory, manages image comparison, and updates snapshots based on user configuration [packages/playwright/src/matchers/toMatchSnapshot.ts:72-165]().

- It supports options like masking elements, clipping regions, disabling animations, and selecting scale or image formats (`png`, `webp`) [docs/src/release-notes-js.md:45-52]().

- On mismatch, it saves an actual screenshot and a diff image, aiding debugging.

**Screenshot Logic Flow**

```mermaid
flowchart TD
    assertion["expect(page).toHaveScreenshot()"]
    assertion --> helper["SnapshotHelper initialization"]
    helper --> paths["_resolveSnapshotPaths()"]
    paths --> capture["page.screenshot()"]
    capture --> compare["Comparator (getComparator)"]
    compare --> diff{"Is match?"}
    diff -->|"Yes"| pass["Pass"]
    diff -->|"No"| fail["Fail + Save -actual.png, -diff.png"]
```

### `toMatchAriaSnapshot(expected?, options?)`

- This matcher captures an ARIA accessibility tree snapshot of a `Locator` or the `Page`.

- The ARIA snapshot is generated in the browser via the injected script [`generateAriaTree`], which constructs a role-based tree of accessible nodes, optionally including references (`ref`) to support persistent handle lookups [packages/injected/src/ariaSnapshot.ts:81-160]().

- Snapshots are serialized to YAML, allowing precise structural matching and visual inspection.

- The matcher supports modes such as `'ai'` (adding persistent refs), `'default'`, `'codegen'` (convert strings to regex), and `'autoexpect'` (full visible ARIA tree) for fine control [packages/injected/src/ariaSnapshot.ts:41-79]().

- It supports stitching snapshots across iframe boundaries, ensuring complete page accessibility capture [tests/page/page-aria-snapshot-ai.spec.ts:26-115]().

**ARIA Snapshot Generation Flow**

```mermaid
flowchart LR
    DOM["DOM Tree"] --> roleUtils["roleUtils (Role & Name Calculations)"]
    roleUtils --> ariaTree["generateAriaTree (Injected Script)"]
    ariaTree --> serialize["Serialize to YAML"]
    serialize --> match["toMatchAriaSnapshot Comparison Logic"]
```

Sources: [packages/injected/src/ariaSnapshot.ts:81-160](), [tests/page/page-aria-snapshot.spec.ts:21-25](), [tests/page/page-aria-snapshot-ai.spec.ts:26-115]()

## Summary: Entity to Implementation Mapping

```mermaid
flowchart LR
    subgraph "Expect API Entities"
        LA["LocatorAssertions"]
        PA["PageAssertions"]
        AA["APIResponseAssertions"]
        GA["GenericAssertions"]
    end

    subgraph "Implementation Source Files"
        F1["docs/src/api/class-locatorassertions.md"]
        F2["docs/src/api/class-pageassertions.md"]
        F3["packages/playwright/src/matchers/toMatchSnapshot.ts"]
        F4["packages/playwright/src/matchers/toMatchAriaSnapshot.ts"]
    end

    F1 --> LA
    F2 --> PA
    F3 --> GA
    F4 --> LA
    F4 --> PA
```

This diagram shows how the different assertion classes correspond to documentation and implementation files, highlighting the modular design.

---

This detailed documentation maps Playwright's assertion API from the user-facing `expect` function through its class-based dispatching mechanism down to specialized browser-aware assertions and snapshot-based utilities. The use of injected scripts for ARIA tree generation and careful file management for screenshots enables comprehensive and reliable testing capabilities.

Sources:  
- [packages/playwright/src/matchers/expect.ts:182-305]()  
- [docs/src/api/class-locatorassertions.md:1-239]()  
- [docs/src/api/class-pageassertions.md:1-263]()  
- [docs/src/test-assertions-js.md:25-69]()  
- [tests/page/expect-misc.spec.ts:20-30]()  
- [packages/playwright/src/matchers/toMatchSnapshot.ts:72-175]()  
- [docs/src/release-notes-js.md:45-52]()  
- [packages/injected/src/ariaSnapshot.ts:81-160]()  
- [tests/page/page-aria-snapshot-ai.spec.ts:26-115]()  
- [tests/page/page-aria-snapshot.spec.ts:21-25]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/browsers.md](docs/src/browsers.md)
- [docs/src/codegen-intro.md](docs/src/codegen-intro.md)
- [docs/src/codegen.md](docs/src/codegen.md)
- [docs/src/debug.md](docs/src/debug.md)
- [docs/src/getting-started-vscode-js.md](docs/src/getting-started-vscode-js.md)
- [packages/playwright-core/src/server/trace/viewer/traceViewer.ts](packages/playwright-core/src/server/trace/viewer/traceViewer.ts)
- [packages/playwright/src/isomorphic/testServerConnection.ts](packages/playwright/src/isomorphic/testServerConnection.ts)
- [packages/playwright/src/isomorphic/testServerInterface.ts](packages/playwright/src/isomorphic/testServerInterface.ts)
- [packages/playwright/src/runner/testServer.ts](packages/playwright/src/runner/testServer.ts)
- [packages/trace-viewer/src/sw/main.ts](packages/trace-viewer/src/sw/main.ts)
- [packages/trace-viewer/src/ui/sourceTab.tsx](packages/trace-viewer/src/ui/sourceTab.tsx)
- [packages/trace-viewer/src/ui/timeline.css](packages/trace-viewer/src/ui/timeline.css)
- [packages/trace-viewer/src/ui/timeline.tsx](packages/trace-viewer/src/ui/timeline.tsx)
- [packages/trace-viewer/src/ui/uiModeTraceView.tsx](packages/trace-viewer/src/ui/uiModeTraceView.tsx)
- [packages/trace-viewer/src/ui/uiModeView.tsx](packages/trace-viewer/src/ui/uiModeView.tsx)
- [packages/trace-viewer/src/ui/workbench.tsx](packages/trace-viewer/src/ui/workbench.tsx)
- [packages/trace-viewer/src/ui/workbenchLoader.css](packages/trace-viewer/src/ui/workbenchLoader.css)
- [packages/trace-viewer/src/ui/workbenchLoader.tsx](packages/trace-viewer/src/ui/workbenchLoader.tsx)
- [packages/trace-viewer/src/vite-env.d.ts](packages/trace-viewer/src/vite-env.d.ts)

</details>



Playwright provides a comprehensive suite of developer tools to assist developers in debugging, analyzing, and interacting with tests throughout the development process. These tools enable interactive test generation by recording browser actions, inspect test execution live, explore detailed trace analysis post-run, and manage test execution via a powerful UI. 

This page introduces Playwright’s interactive developer tooling at a high level and links to detailed child pages dedicated to each tool.

## Overview

Playwright’s developer tools include:

1. **Inspector/Recorder** — An interactive debugging window linked to a `BrowserContext`. It records user interactions in the browser and automatically generates corresponding Playwright test code in multiple supported languages. It enables stepping through test scripts, live locator picking, and editing during test execution. Activated via the `--debug` CLI flag, the `PWDEBUG=1` environment variable, or programmatic `page.pause()` calls.  
   For detailed documentation, see [Recorder and Code Generation](#5.1).

2. **UI Mode** — A browser-based interactive test runner launched with `npx playwright test --ui`. It provides a tree view of test files and cases, advanced filtering by test status and tags, and live previews of traces with time-travel capabilities. UI Mode facilitates iterative test development with integrated trace data, DOM snapshots, and source navigation.  
   For further information, see [UI Mode](#5.2).

3. **Trace Viewer** — A standalone diagnostic tool for analyzing recorded Playwright trace archives (`trace.zip`). It renders the full test execution timeline, including network requests, console logs, errors, and interactive DOM snapshots, allowing deep root-cause analysis especially useful in CI environments.  
   Launched via `npx playwright show-trace` or browsed online.  
   For exhaustive details, see [Trace Viewer](#5.3).

4. **Playwright CLI and Dashboard** — The CLI provides a unified command interface for running tests, controlling browsers, managing traces, and invoking developer tools. The background daemon multiplexes multiple clients for session management. The Dashboard web app presents a live, session-oriented UI for managing browser sessions and traces.  
   See [Playwright CLI, Daemon and Dashboard](#5.4) for architectural and usage details.

5. **Shared Web UI Components** — A shared React component library used by Recorder, UI Mode, Trace Viewer, and Dashboard. It supplies UI building blocks such as `TreeView`, `TabbedPane`, `SplitView`, and UI wrappers around editors and terminals, ensuring consistency and accessibility across developer tools.  
   Documented in [Shared Web UI Components](#5.5).

---

### Developer Tools Architecture

The following diagram maps user entry points through server-side logic to frontend UI systems:

```mermaid
graph LR
    subgraph "Entry_Points"
        PWDEBUG["--debug / PWDEBUG=1<br/>page.pause()"]
        UI["npx playwright test --ui"]
        SHOWTRACE["npx playwright show-trace"]
    end

    subgraph "Server_Side_Logic"
        Recorder["Recorder<br/>(playwright-core/src/server/recorder.ts)"]
        RecorderApp["RecorderApp<br/>(playwright-core/src/server/recorder/recorderApp.ts)"]
        TestServer["TestServerDispatcher<br/>(playwright/src/runner/testServer.ts)"]
        TraceServer["TraceViewerServer<br/>(playwright-core/src/server/trace/viewer/traceViewer.ts)"]
    end

    subgraph "Frontend_UI"
        RecorderUI["Recorder React UI<br/>(recorder/src/recorder.tsx)"]
        UIMode["UIModeView<br/>(trace-viewer/src/ui/uiModeView.tsx)"]
        Workbench["Workbench<br/>(trace-viewer/src/ui/workbench.tsx)"]
    end

    PWDEBUG --> Recorder
    Recorder --> RecorderApp
    RecorderApp --> RecorderUI
    UI --> TestServer
    TestServer --> TraceServer
    TraceServer --> UIMode
    SHOWTRACE --> TraceServer
    TraceServer --> Workbench
```

This architecture shows how enabling debugging (e.g., `PWDEBUG=1`) connects the user through server components to the interactive Inspector UI; how UI Mode leverages the TestServerDispatcher coupled with the TraceViewerServer for live test iteration; and how Trace Viewer accesses the TraceViewerServer for standalone trace analysis.

**Sources:**  
[packages/playwright-core/src/server/recorder.ts:76-118](), [packages/playwright-core/src/server/recorder/recorderApp.ts:49-66](),  
[packages/playwright/src/runner/testServer.ts:113-135](), [packages/playwright-core/src/server/trace/viewer/traceViewer.ts:90-124](),  
[packages/trace-viewer/src/ui/uiModeView.tsx:97-129](), [packages/trace-viewer/src/ui/workbench.tsx:67-75]()

---

## Inspector and Recorder

Playwright’s **Inspector and Recorder** system enables interactive test generation and debugging:

- The **Inspector** is a debugging window attached to a running `BrowserContext` that allows stepping through test commands, live editing of locators, and pausing/resuming test execution.
- The **Recorder** tracks user interactions in the browser and translates them into resilient Playwright test code, supporting multiple programming languages.
- Key components include the `Recorder` class managing event capture and processing, `RecorderApp` coordinating UI and code generation, and `DebugController` handling multiple debug sessions.
- It injects scripts into test pages to listen for DOM events and user actions actively; the captured actions are displayed and can be edited in the inspector UI.
- The Recorder and Inspector activate when tests are run with debugging flags or when `page.pause()` is invoked.

This tool is essential to quickly create tests without manual scripting and to troubleshoot locator or action issues live.

For an in-depth technical guide, visit [Recorder and Code Generation](#5.1).

**Sources:**  
[packages/playwright-core/src/server/recorder.ts:76-160](), [packages/playwright-core/src/server/recorder/recorderApp.ts:135-175](),  
[packages/recorder/src/recorder.tsx:37-101](), [packages/playwright-core/src/server/debugController.ts:30-50]()

---

## UI Mode

**UI Mode** offers a rich, browser-based interface for iterative test development and execution:

- Launched via `npx playwright test --ui`, it runs a local server exposing a React frontend (`UIModeView`) that connects to the Playwright test backend (`TestServerDispatcher`).
- Displays a navigable test tree with files and test cases, featuring filters by status (passed, failed, skipped), tags, and projects.
- Supports running individual tests or full suites with configurable concurrency and updates the UI with test progress in real time.
- Provides integrated trace previews with time-travel, displaying DOM snapshots, action call details, console and network logs.
- Allows DOM element locator picking directly in the snapshots, facilitating test refinement.
- UI components also include detailed tabs for call stack, errors, attachments, and logs.
- Supports pop-out windows for DOM snapshots and integration with browser DevTools for inspection.

This environment promotes quick feedback during test writing, debugging, and visual inspection of test results.

See [UI Mode](#5.2) for comprehensive component and protocol details.

**Sources:**  
[packages/playwright/src/runner/testServer.ts:113-157](), [packages/trace-viewer/src/ui/uiModeView.tsx:37-129](), [packages/playwright/src/runner/testServer.ts:62-70]()

---

## Trace Viewer

The **Trace Viewer** is a powerful UI for post-run analysis of detailed Playwright traces:

- It visualizes the entire timeline of test execution, with breakdowns of browser events and user actions.
- Renders DOM snapshots before and after each action with interactive highlighting and locator picking.
- Shows detailed network requests and responses, console logs, errors, and other diagnostic data to assist root-cause analysis.
- Features fully-fledged tabs including `ActionList`, `Timeline`, `SnapshotTabsView`, `SourceTab`, `CallTab`, `ErrorsTab`, and `AttachmentsTab`.
- Runs as a dedicated Electron or browser-based app served by the `TraceViewerServer` Node.js HTTP server.
- The server handles requests for trace files, synthesizes JSON views of trace archives, and serves static frontend resources.
- Often used in CI to diagnose flaky failures or verify test outcomes visually.

You can launch the Trace Viewer with:

```bash
npx playwright show-trace path/to/trace.zip
```

or upload traces at [trace.playwright.dev](https://trace.playwright.dev).

For full technical insight, see [Trace Viewer](#5.3).

**Sources:**  
[packages/playwright-core/src/server/trace/viewer/traceViewer.ts:90-124](), [packages/trace-viewer/src/ui/workbench.tsx:67-93](), [packages/trace-viewer/src/ui/snapshotTab.tsx:45-104]()

---

## Playwright CLI, Daemon and Dashboard

Playwright’s CLI and background daemon system enables command-oriented control over tests and development tooling:

- The **Playwright CLI** (`@playwright/cli`) manages commands for running tests, controlling browsers, recording traces, and launching developer tools.
- The **CLI daemon** runs as a background process managing browser sessions, multiplexing clients to share resources effectively.
- The **Dashboard** is a browser-based web app served by the daemon to present active sessions, browse open pages, and navigate traces in an integrated environment.
- Terminal output formatting and trace command line functionality ensure consistent user experience.
- This infrastructure supports seamless developer workflows linking local development and automated CI runs.

Refer to [Playwright CLI, Daemon and Dashboard](#5.4) for architectural specifics.

---

## Shared Web UI Components

Developer tools share a common React component library (`packages/web`):

- Provides UI primitives like `TreeView`, `ListView`, `TabbedPane`, `SplitView` for building consistent user interfaces.
- Includes wrappers around popular editors and terminals such as `CodeMirror` for code display/editing and `xterm` for terminal emulation.
- Supports theming, accessibility, and ansi terminal sequence rendering via `ansi2html`.
- Used across Trace Viewer, UI Mode, Recorder, Dashboard, and HTML Reporter to maintain UI consistency and reuse.

See [Shared Web UI Components](#5.5) for detailed component documentation and usage.

---

## Developer Tools Summary

| Tool                      | Frontend UI Component                 | Backend / Server-Side Component                           | Purpose                                              |
|---------------------------|-------------------------------------|----------------------------------------------------------|------------------------------------------------------|
| Inspector / Recorder       | `Recorder` ([recorder.tsx])         | `Recorder` ([recorder.ts])                                | Interactive debugging and test code generation        |
| UI Mode                   | `UIModeView` ([uiModeView.tsx])    | `TestServerDispatcher` ([testServer.ts])                  | Live test running and incremental development         |
| Trace Viewer              | `Workbench` ([workbench.tsx])       | `TraceViewerServer` ([traceViewer.ts])                    | Post-run trace visualization and diagnostics           |
| Playwright CLI & Dashboard| CLI/Daemon + Dashboard Web UI       | CLI client + CLI daemon (packages/cli)                     | Command-line control and live session dashboard         |
| Shared Web UI Components  | React component library (packages/web) | N/A                                                      | UI primitives shared by all developer tools             |

---

By integrating these developer tools, Playwright streamlines the testing development lifecycle — from recording and debugging tests to viewing detailed traces and managing test execution — enabling efficient and effective test creation and maintenance.

For full technical details and step-by-step developer documentation for each tool, see the dedicated child pages:

- [Recorder and Code Generation](#5.1)  
- [UI Mode](#5.2)  
- [Trace Viewer](#5.3)  
- [Playwright CLI, Daemon and Dashboard](#5.4)  
- [Shared Web UI Components](#5.5)

---

**Sources:**  
- [packages/playwright-core/src/server/recorder.ts:76-160]()  
- [packages/playwright-core/src/server/recorder/recorderApp.ts:49-84]()  
- [packages/recorder/src/recorder.tsx:37-101]()  
- [packages/playwright-core/src/server/debugController.ts:30-50]()  
- [packages/playwright/src/runner/testServer.ts:113-157]()  
- [packages/trace-viewer/src/ui/uiModeView.tsx:37-129]()  
- [packages/playwright-core/src/server/trace/viewer/traceViewer.ts:90-124]()  
- [packages/trace-viewer/src/ui/workbench.tsx:67-93]()  
- [packages/trace-viewer/src/ui/snapshotTab.tsx:45-104]()

---

# Page: Recorder and Code Generation

# Recorder and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/injected/src/recorder/pollingRecorder.ts](packages/injected/src/recorder/pollingRecorder.ts)
- [packages/injected/src/recorder/recorder.ts](packages/injected/src/recorder/recorder.ts)
- [packages/playwright-core/src/server/debugController.ts](packages/playwright-core/src/server/debugController.ts)
- [packages/playwright-core/src/server/dispatchers/debugControllerDispatcher.ts](packages/playwright-core/src/server/dispatchers/debugControllerDispatcher.ts)
- [packages/playwright-core/src/server/recorder.ts](packages/playwright-core/src/server/recorder.ts)
- [packages/playwright-core/src/server/recorder/recorderApp.ts](packages/playwright-core/src/server/recorder/recorderApp.ts)
- [packages/playwright-core/src/server/recorder/recorderRunner.ts](packages/playwright-core/src/server/recorder/recorderRunner.ts)
- [packages/playwright-core/src/server/recorder/recorderUtils.ts](packages/playwright-core/src/server/recorder/recorderUtils.ts)
- [packages/recorder/src/recorder.tsx](packages/recorder/src/recorder.tsx)
- [tests/config/debugControllerBackend.ts](tests/config/debugControllerBackend.ts)
- [tests/library/debug-controller.spec.ts](tests/library/debug-controller.spec.ts)
- [tests/library/inspector/cli-codegen-1.spec.ts](tests/library/inspector/cli-codegen-1.spec.ts)
- [tests/library/inspector/cli-codegen-2.spec.ts](tests/library/inspector/cli-codegen-2.spec.ts)
- [tests/library/inspector/cli-codegen-3.spec.ts](tests/library/inspector/cli-codegen-3.spec.ts)
- [tests/library/inspector/inspectorTest.ts](tests/library/inspector/inspectorTest.ts)
- [tests/library/inspector/pause.spec.ts](tests/library/inspector/pause.spec.ts)

</details>



This page documents Playwright's Inspector and code generation system, detailing the internal components that capture user interactions, synchronize state, and generate language-specific test code. It covers the in-page injected Recorder script, the server-side `Recorder` and `RecorderApp` entities, the `DebugController` orchestrating recorder lifecycle and inspection, the Inspector React UI, and the language-specific code generators.

---

## Overview

Playwright's Recorder system enables interactive test creation by capturing user actions on live browser pages and translating them into source code for multiple languages in real time. It supports two main usage modes:

- **Code generation (`playwright codegen`)**: Records user steps as executable test scripts with multi-language output.
- **Pause and inspect (`page.pause()`)**: Halts test execution for DOM inspection, element highlighting, stepping, and resuming.

This system operates across three different runtime environments:

- **Browser page**: An injected script captures and tags user actions at the DOM level.
- **Node.js server**: Acts as the core event processor managing state, code generation, and orchestration.
- **Inspector window**: A React-based UI running in a Chromium instance displays recorded actions and generated code, and manages user interaction like pausing and stepping.

---

## Architecture

The following diagram maps system components to their code artifacts and shows communication channels:

```mermaid
graph TD
    subgraph "BrowserPageInjected"
        PR["PollingRecorder\n(packages/injected/src/recorder/pollingRecorder.ts)"]
        IR["Recorder\n(packages/injected/src/recorder/recorder.ts)"]
        RAT["RecordActionTool"]
        IT["InspectTool"]
        NT["NoneTool"]
        PR --> IR
        IR --> RAT
        IR --> IT
        IR --> NT
    end

    subgraph "BindingsPageToServer"
        B1["__pw_recorderState"]
        B2["__pw_recorderPerformAction"]
        B3["__pw_recorderRecordAction"]
        B4["__pw_recorderElementPicked"]
        B5["__pw_recorderSetMode"]
        B6["__pw_resume"]
    end

    subgraph "ServerProcess"
        REC["Recorder\n(packages/playwright-core/src/server/recorder.ts)"]
        RSP["RecorderSignalProcessor"]
        DBG["Debugger"]
        RAPP["RecorderApp\n(packages/playwright-core/src/server/recorder/recorderApp.ts)"]
        DC["DebugController\n(packages/playwright-core/src/server/debugController.ts)"]
        GEN["generateCode\n(packages/isomorphic/codegen/language.ts)"]
        TF["ThrottledFile"]
    end

    subgraph "InspectorWindow"
        RREACT["RecorderComponent\n(packages/recorder/src/recorder.tsx)"]
        CM["CodeMirrorWrapper UI"]
        FE["RecorderFrontendProxy"]
        RREACT --> CM
    end

    PR -->|"polls"| B1
    RAT -->|"navigating actions"| B2
    RAT -->|"non-navigating actions"| B3
    IT -->|"element picked"| B4
    IR -->|"mode change"| B5
    IR -->|"resume"| B6

    B1 -->|"exposeBinding"| REC
    B2 -->|"exposeBinding"| REC
    B3 -->|"exposeBinding"| REC
    B4 -->|"exposeBinding"| REC
    B5 -->|"exposeBinding"| REC
    B6 -->|"exposeBinding"| REC

    REC --> RSP
    REC --> DBG
    REC -->|"RecorderEvent"| RAPP
    REC -->|"RecorderEvent"| DC

    RAPP --> GEN
    RAPP --> TF
    RAPP --> FE
    FE -->|"window.dispatch"| RREACT

    RREACT -->|"window.sendCommand"| RAPP
```

---

## In-Page Injected Script

Each page created in a `BrowserContext` is injected with the Recorder script, installed via the `Recorder._install()` method on the server side. Injection is done through Playwright's `context.extendInjectedScript`.

### PollingRecorder

- Implemented in `packages/injected/src/recorder/pollingRecorder.ts`.
- Maintains the in-page Recorder instance and periodically polls the server-exposed binding `__pw_recorderState` to retrieve current UI state such as mode, highlights, and overlay information.
- Enables asynchronous synchronization of client-side highlight overlays and mode state with the server Recorder to maintain UI consistency.

### Recorder and RecorderTools

- The injected `Recorder` (`packages/injected/src/recorder/recorder.ts`) maintains overlay elements (highlight boxes, tooltips, toolbar) and handles user interaction.
- It delegates input event handling to one of several `RecorderTool` classes depending on current mode:

| Tool Class         | Active Modes                                                      |
|--------------------|------------------------------------------------------------------|
| `NoneTool`         | `none`                                                           |
| `InspectTool`      | `inspecting`, `recording-inspecting`                            |
| `InspectTool` (assert visibility variant)| `assertingVisibility`                               |
| `RecordActionTool` | `recording`, `assertingText`, `assertingValue`, `assertingSnapshot` |

- Tools intercept DOM events like clicks, key presses, scrolls, and produce Playwright actions.
- For navigational or popup-inducing actions, `RecordActionTool` invokes `__pw_recorderPerformAction` binding for reliable server execution.
- For immediate record-only actions (e.g., text fills), it invokes `__pw_recorderRecordAction` binding.
- The `InspectTool` tracks hovered elements, computes CSS selectors and locators using injected utilities, and manages element picking events.
- This design cleanly separates recording and inspection responsibilities on the client page.

---

## Server-Side Recorder

The server-side `Recorder` class in `packages/playwright-core/src/server/recorder.ts` manages the core logic for state, event handling, and coordination.

### Class and Lifecycle

- Each `BrowserContext` holds a single `Recorder` instance under a symbol property; accessed via:

```ts
static forContext(context: BrowserContext, params: RecorderParams): Promise<Recorder>
```

- On creation (`_create` and `_install`), it:
  - Exposes page bindings (`__pw_recorderState`, `__pw_recorderPerformAction`, etc.) as RPC channels for the injected script.
  - Injects the Recorder script into all existing and new pages via `context.extendInjectedScript`.
  - Listens to page lifecycle events: open, close, navigations, downloads, dialogs.
  - Creates and manages a `Debugger` instance for pause/resume and stepping.
  - Registers as an `InstrumentationListener` to listen to Playwright API calls, collecting calls metadata for the call log UI.
  - Initializes replayable signals and merges redundant calls for cleaner code generation.

### Key Properties

- `_mode`: Current recorder mode (`recording`, `inspecting`, `none`, etc.).
- `_callLogs`: Array of call logs representing recorded API calls.
- `_actionPoints`: Tracks points in the page corresponding to user actions.
- `_signalProcessor`: Processes navigation, dialog, and download signals.
- `_debugger`: Controls pause/resume stepping.
- `_userSources`: Source code generated from user edits and recorded steps.
- `_currentLanguage`: The language currently selected for code generation.
- `_overlayState`: Stores overlay UI parameters for highlights and offsets.

### Events

`Recorder` emits the following events to signal state changes and UI updates:

| Event              | Payload                      | Description                              |
|--------------------|------------------------------|------------------------------------------|
| `ActionAdded`      | `ActionInContext`              | New recorded user action                 |
| `SignalAdded`      | `SignalInContext`              | Signals (navigation, dialog, downloads) |
| `ModeChanged`      | `Mode`                        | Recording/inspection mode changed        |
| `PausedStateChanged`| `boolean`                     | Debugger paused or resumed               |
| `ElementPicked`    | `ElementInfo`                 | User picked an element in inspection     |
| `CallLogsUpdated`  | `CallLog[]`                   | API calls log updated                     |
| `PageNavigated`    | `string` (URL)                | Page navigation                          |
| `ContextClosed`    | None                         | BrowserContext was closed                |

### Integration with Instrumentation

- Implements methods like `onBeforeCall`, `onAfterCall`, and `onCallLog` from `InstrumentationListener`.
- Tracks Playwright API call lifecycle for call logs, durations, and errors.
- Uses `_currentCallsMetadata` map to correlate active calls with instrumentation data.
- Enables pause on breakpoint and stepping through API calls in the Inspector UI.

---

## `RecorderApp` and Inspector Window

The `RecorderApp` class (`packages/playwright-core/src/server/recorder/recorderApp.ts`) manages the lifecycle of the Inspector UI window and coordinates the full Recorder experience.

### Responsibilities

- Launches a Chromium browser instance that loads the Recorder React-based Inspector UI page (`https://playwright/index.html`).
- Intercepts network requests to serve static assets for the app from disk using the `vite/recorder` directory.
- Listens to `Recorder` events and forwards them to the UI through a frontend proxy interface (`RecorderFrontend`).
- Implements the `RecorderBackend` API that receives commands from the UI such as mode changes, action clearing, pause/resume, stepping, and highlight requests.
- Maintains action history, user sources, and manages code generation state.
- Uses `generateCode()` from isomorphic codegen to produce current source code text in all supported languages on every action update.
- Optionally writes generated code to disk with throttled writes (`ThrottledFile`).

### Communication Model

| Direction          | Path                                                  | Mechanism                                      |
|--------------------|-------------------------------------------------------|------------------------------------------------|
| Server → UI        | `RecorderApp` calls `frontend` proxy methods          | Injected `window.dispatch({ method, params })`|
| UI → Server        | UI calls exposed `_sendRecorderCommand` binding       | Routed to `RecorderBackend` dispatcher          |

### Code Generation

- On action or signal addition, recorded actions (_actions) are collapsed and passed to all language generators.
- Each generator produces action texts, header, footer, and full text.
- These code sources are sent to UI and optionally saved on disk.
- Supports dynamic language switching and customizing generation options.

---

## DebugController

The `DebugController` class (`packages/playwright-core/src/server/debugController.ts`) acts as a global manager of recorder sessions, used by tools like IDE extensions and the VS Code plugin.

### Features

| Method                  | Description                                        |
|-------------------------|--------------------------------------------------|
| `setRecorderMode`       | Enables/disables recorder `mode` across all contexts, launching a browser if none exist. |
| `highlight`             | Requests recorders highlight elements matching selectors or ARIA templates. |
| `hideHighlight`         | Clears all highlights globally.                   |
| `resume`                | Resumes all paused recorders.                      |
| `setReportStateChanged` | Toggles page lifecycle event tracking for status reporting. |

### Events Emitted

| Event          | Payload                                   | Description                            |
|----------------|-------------------------------------------|--------------------------------------|
| `StateChanged` | `{ pageCount }`                           | Number of open pages                  |
| `InspectRequested` | `{ selector, locator, ariaSnapshot }` | User requests element inspection     |
| `SourceChanged` | `{ text, header, footer, actions }`     | Generated source code changed         |
| `Paused`       | `{ paused }`                             | Debugger pause state state change    |

### Internal Behavior

- Listens on Playwright API instrumentation to wire recorder instances for all active browser contexts.
- Ensures a browser and at least one page exists before starting recording.
- Coordinates multi-context and multi-page recorder instances for consistent state.

---

## Language Code Generators

Playwright supports test code generation in multiple languages via pluggable generators declared in `packages/isomorphic/codegen/languages.ts`.

### Supported Languages and Generator Classes

| Generators                      | Identifiers                                                             | Code Location                                    |
|--------------------------------|-------------------------------------------------------------------------|-------------------------------------------------|
| JavaScriptLanguageGenerator     | `playwright-test`, `javascript`                                        | `packages/isomorphic/codegen/javascript.ts`      |
| PythonLanguageGenerator         | `python`, `python-pytest`, `python-async`                             | `packages/isomorphic/codegen/python.ts`          |
| JavaLanguageGenerator           | `java`, `java-junit`                                                   | `packages/isomorphic/codegen/java.ts`            |
| CSharpLanguageGenerator         | `csharp`, `csharp-nunit`, `csharp-mstest`, `csharp-xunit`              | `packages/isomorphic/codegen/csharp.ts`          |
| JsonlLanguageGenerator          | `jsonl`                                                               | `packages/isomorphic/codegen/jsonl.ts`           |

### Interface

Each generator accepts an array of user actions (`ActionInContext`) and generator options and produces code output comprising:

- `header`: Setup/import statements.
- `footer`: Cleanup or helper functions.
- `actionTexts`: Array of individual action code snippets.
- `text`: Complete test source code.

`generateCode()` is the central dispatch function (`packages/isomorphic/codegen/language.ts`) that runs all generators for the current actions and aggregate code output.

---

## Inspector React UI

The Inspector user interface is a React application (`packages/recorder/src/recorder.tsx`) that displays and controls the recorded test script.

### Component Hierarchy

```mermaid
graph TD
    R["RecorderRoot"]
    TB["Toolbar"]
    SV["SplitView"]
    CM_MAIN["CodeMirrorGeneratedCode"]
    TP["TabbedPane"]
    TAB_LOC["Locator Tab"]
    TAB_LOG["Call Log Tab"]
    TAB_ARIA["Aria Snapshot Tab"]

    R --> TB
    R --> SV
    SV --> CM_MAIN
    SV --> TP
    TP --> TAB_LOC
    TP --> TAB_LOG
    TP --> TAB_ARIA
```

- **Toolbar**: Controls recording (start/stop), pause/resume, and settings toggles.
- **SplitView**: Divides the main panel into generated code display and tabs.
- **CodeMirrorGeneratedCode**: Shows current generated source code with syntax highlighting.
- **TabbedPane**: Contains:
  - **Locator Tab**: Editable selectors with live highlighting.
  - **Aria Snapshot Tab**: YAML editor for accessibility snapshot templates with error reporting.
  - **Call Log Tab**: Shows Playwright API call logs with debugging controls.

### Interaction

- Frontend listens to server events via `RecorderFrontend` proxy, updates UI state.
- UI sends commands back through the exposed `_sendRecorderCommand` binding to the `RecorderBackend`.
- Supports keyboard shortcuts for stepping and resuming (F8, F10).

---

## End-to-End Action Flow

The high-level user interaction and data flow from DOM event to generated code are:

```mermaid
sequenceDiagram
    participant USER as "User Browser (page)"
    participant RAT as "RecordActionTool (injected)"
    participant BIND as "Binding (__pw_recorderPerformAction)"
    participant REC as "Recorder (server)"
    participant RAPP as "RecorderApp (server)"
    participant GEN as "Code Generator"
    participant UI as "Recorder UI (Inspector window)"

    USER->>RAT: User clicks element (DOM event)
    RAT->>BIND: Calls __pw_recorderPerformAction(action)
    BIND->>REC: Server receives performAction
    REC->>RAPP: Emits ActionAdded event
    RAPP->>GEN: Invokes generateCode with actions
    GEN-->>RAPP: Returns generated source text
    RAPP->>UI: Sends sourcesUpdated event
    UI-->>UI: Updates CodeMirror editor with new code
```

This pipeline ensures reliable action execution, simultaneous multi-language source output, and an interactive UI for editing and stepping through the recorded test.

---

# Summary

The Recorder and Code Generation system in Playwright converts live user interactions on webpages into fully formed, multi-language test scripts with tooling support for pause/resume debugging, element inspection, assert generation, and action collapsing. It leverages:

- An injected page script (`Recorder`, `PollingRecorder`) capturing user events.
- Server-side `Recorder` managing state, instrumentation, and bindings.
- `RecorderApp` launching an Inspector Chromium instance with React UI.
- `DebugController` coordinating recorder state globally.
- Pluggable language generators producing idiomatic code.
- A React frontend showing recorded calls, selectors, and generated code.

Together, these components enable a seamless user experience for test creation, iteration, and debugging.

---

# References

- `Recorder` implementation: [packages/playwright-core/src/server/recorder.ts:1-167]()  
- `RecorderApp` implementation: [packages/playwright-core/src/server/recorder/recorderApp.ts:1-167]()  
- In-page Recorder script: [packages/injected/src/recorder/recorder.ts:16-188]()  
- DebugController: [packages/playwright-core/src/server/debugController.ts:1-169]()  
- Inspector React UI: [packages/recorder/src/recorder.tsx:1-164]()  
- Language code generators and orchestrator: [packages/isomorphic/codegen/language.ts:18-45]()

---

# Page: UI Mode

# UI Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/playwright-core/src/server/trace/viewer/traceViewer.ts](packages/playwright-core/src/server/trace/viewer/traceViewer.ts)
- [packages/playwright/src/isomorphic/testServerConnection.ts](packages/playwright/src/isomorphic/testServerConnection.ts)
- [packages/playwright/src/isomorphic/testServerInterface.ts](packages/playwright/src/isomorphic/testServerInterface.ts)
- [packages/playwright/src/isomorphic/testTree.ts](packages/playwright/src/isomorphic/testTree.ts)
- [packages/playwright/src/runner/testServer.ts](packages/playwright/src/runner/testServer.ts)
- [packages/trace-viewer/src/sw/main.ts](packages/trace-viewer/src/sw/main.ts)
- [packages/trace-viewer/src/ui/sourceTab.tsx](packages/trace-viewer/src/ui/sourceTab.tsx)
- [packages/trace-viewer/src/ui/timeline.css](packages/trace-viewer/src/ui/timeline.css)
- [packages/trace-viewer/src/ui/timeline.tsx](packages/trace-viewer/src/ui/timeline.tsx)
- [packages/trace-viewer/src/ui/uiModeTraceView.tsx](packages/trace-viewer/src/ui/uiModeTraceView.tsx)
- [packages/trace-viewer/src/ui/uiModeView.tsx](packages/trace-viewer/src/ui/uiModeView.tsx)
- [packages/trace-viewer/src/ui/workbench.tsx](packages/trace-viewer/src/ui/workbench.tsx)
- [packages/trace-viewer/src/ui/workbenchLoader.css](packages/trace-viewer/src/ui/workbenchLoader.css)
- [packages/trace-viewer/src/ui/workbenchLoader.tsx](packages/trace-viewer/src/ui/workbenchLoader.tsx)
- [packages/trace-viewer/src/vite-env.d.ts](packages/trace-viewer/src/vite-env.d.ts)
- [tests/playwright-test/playwright.reuse.spec.ts](tests/playwright-test/playwright.reuse.spec.ts)
- [tests/playwright-test/ui-mode-fixtures.ts](tests/playwright-test/ui-mode-fixtures.ts)
- [tests/playwright-test/ui-mode-test-filters.spec.ts](tests/playwright-test/ui-mode-test-filters.spec.ts)
- [tests/playwright-test/ui-mode-test-progress.spec.ts](tests/playwright-test/ui-mode-test-progress.spec.ts)
- [tests/playwright-test/ui-mode-test-run.spec.ts](tests/playwright-test/ui-mode-test-run.spec.ts)
- [tests/playwright-test/ui-mode-test-setup.spec.ts](tests/playwright-test/ui-mode-test-setup.spec.ts)
- [tests/playwright-test/ui-mode-test-tree.spec.ts](tests/playwright-test/ui-mode-test-tree.spec.ts)
- [tests/playwright-test/ui-mode-test-update.spec.ts](tests/playwright-test/ui-mode-test-update.spec.ts)
- [tests/playwright-test/ui-mode-test-watch.spec.ts](tests/playwright-test/ui-mode-test-watch.spec.ts)

</details>



UI Mode is Playwright's interactive test runner interface. It provides a browser-based GUI for listing, filtering, and running tests, alongside integrated live trace display and watch mode. This mode is launched via the command:

```bash
npx playwright test --ui
```

This page documents the core implementation of UI Mode: the React frontend component `UIModeView`, the backend `TestServer` and `TestServerDispatcher` classes, and their communication protocol `TestServerInterface`. It explains how tests are enumerated, filtered, run, and how live trace data is visualized during and after execution.

For related interactive tools, refer to the [Recorder and Code Generation](#5.1) page and the [Trace Viewer](#5.3) page.

---

## Overview and Launch

UI Mode activation occurs when running `playwright test` with flags `--ui`, `--ui-host`, or `--ui-port`. The launch path is managed in `packages/playwright/src/program.ts` (lines 40-78), invoking `runTests`. Detection of the UI flag delegates execution to `runUIMode` within the test server implementation ([testServer.ts:311-329]()).

Typical launch commands:

```bash
npx playwright test --ui
npx playwright test --ui-host=localhost --ui-port=8080
```

If `--ui-host` or `--ui-port` are provided, the UI opens in the system browser at that address. Otherwise, UI Mode starts a dedicated Chromium window running `uiMode.html` served by an internal HTTP server.

**Launch sequence:**

```mermaid
sequenceDiagram
    participant CLI as "program.ts (runTests)"
    participant TSS as "testServer.runUIMode"
    participant Server as "startTraceViewerServer"
    participant Disp as "TestServerDispatcher"
    participant Browser as "Chromium (uiMode.html)"

    CLI->>TSS: "runUIMode(configFile, cliOverrides, options)"
    TSS->>Server: "startTraceViewerServer({ transport: dispatcher.transport })"
    TSS->>Disp: "new TestServerDispatcher(configLocation, configCLIOverrides)"
    TSS->>Server: "installRootRedirect(server, undefined, { webApp: 'uiMode.html' })"
    TSS->>Browser: "openTraceViewerApp(url, 'chromium', ...)"
    Browser-->>TSS: "page.on('close') → cancelPromise.resolve()"
```

Sources:  
[packages/playwright/src/program.ts:40-78](),  
[packages/playwright/src/runner/testServer.ts:311-329](),  
[packages/playwright-core/src/server/trace/viewer/traceViewer.ts:155-162]()

---

## System Architecture

UI Mode is a client-server system split between:

- **Backend Node.js process:** runs test logic, config loading, file watching, and test execution; serves HTTP and WebSocket connections.
- **Frontend React app inside a Chromium window:** presents an interactive interface for test management and trace visualization.

Communication uses a WebSocket transport layer over JSON-RPC between `TestServerDispatcher` (backend) and `TestServerConnection` (frontend). The transported protocol is defined by `TestServerInterface`.

**Component architecture:**

```mermaid
graph TD
    subgraph Node_Process ["Node.js Process"]
        TSDisp["TestServerDispatcher\n(packages/playwright/src/runner/testServer.ts)"]
        TR["TestRunner\n(packages/playwright/src/runner/testRunner.ts)"]
        TVS["startTraceViewerServer\n(packages/playwright-core/src/server/trace/viewer/traceViewer.ts)"]
        WS["WebSocket Transport\n(HttpServer)"]
        TSDisp --> TR
        TSDisp --> WS
        TVS --> WS
    end

    subgraph Browser_Window ["Chromium Browser Window"]
        UMV["UIModeView React\n(packages/trace-viewer/src/ui/uiModeView.tsx)"]
        FV["FiltersView\n(packages/trace-viewer/src/ui/uiModeFiltersView.tsx)"]
        TLV["TestListView\n(packages/trace-viewer/src/ui/uiModeTestListView.tsx)"]
        TV["TraceView\n(packages/trace-viewer/src/ui/uiModeTraceView.tsx)"]
        XW["XtermWrapper\n(packages/trace-viewer/src/ui/xtermWrapper.tsx)"]
        TSC["TestServerConnection\n(packages/playwright/src/isomorphic/testServerConnection.ts)"]
        TSU["TeleSuiteUpdater\n(packages/trace-viewer/src/ui/teleSuiteUpdater.ts)"]

        UMV --> FV
        UMV --> TLV
        UMV --> TV
        UMV --> XW
        UMV --> TSC
        UMV --> TSU
    end

    WS <-->|"WebSocket / JSON-RPC"| TSC
```

Sources:  
[packages/playwright/src/runner/testServer.ts:52-70](),  
[packages/trace-viewer/src/ui/uiModeView.tsx:123-146](),  
[packages/playwright/src/isomorphic/testServerConnection.ts:72-112]()

---

## Backend: TestServer and TestServerDispatcher

The backend entrypoint for UI Mode is the `TestServer` class (lines 52-87 in `[testServer.ts]`), which wraps the HTTP/WebSocket server and instantiates a `TestServerDispatcher` (lines 113-309). This dispatcher implements `TestServerInterface` to handle RPC calls from the frontend, and coordinates with `TestRunner` for test lifecycle management.

| Class / Entity | Definition Location | Responsibility |
|---|---|---|
| `TestServer` | [testServer.ts:52-87]() | Owns and manages HTTP server startup, dispatcher lifecycle |
| `TestServerDispatcher` | [testServer.ts:113-309]() | Implements `TestServerInterface`, routes calls to `TestRunner` |
| `TestRunner` | [testRunner.ts:89-115]() | Loads config, watches files, lists and runs tests |

### Key points of `TestServerDispatcher`:

- The `transport` field is a WebSocket handler registered with the HTTP server `[testServer.ts:68-70]()`.
- `initialize()` sets up test runner initialization and optionally intercepts stdio to push console output to UI via `stdio` events `[testServer.ts:149-157]()`.
- Invokes `runTests()` which sets up a reporter pipeline that streams tele-reporter events to frontend `[testServer.ts:203-213]()`.
- Listens to `TestRunner` events such as `testFilesChanged` and `testPaused`, forwarding them as UI events `[testServer.ts:132-135]()`.
- Provides `checkBrowsers()` to answer whether browsers are installed `[testServer.ts:172-174]()`.
- Manages stdio interception by overriding `process.stdout.write` and restoring original functions `[testServer.ts:273-308]()`. Intercepted output is sent to UI.

Sources:  
[packages/playwright/src/runner/testServer.ts:52-87](),  
[packages/playwright/src/runner/testServer.ts:113-309](),  
[packages/playwright/src/runner/testServer.ts:273-308]()

---

## Protocol: TestServerInterface

`TestServerInterface` defines the RPC contract between backend and frontend. It is a TypeScript interface declared in [packages/playwright/src/isomorphic/testServerInterface.ts]() shared isomorphically for type safety.

### Client-initiated RPC methods (frontend → backend):

| Method | Description |
|---|---|
| `initialize(params)` | Setup dispatcher, optionally intercept stdio, start watchers |
| `ping()` | Keepalive ping (sent every 30s from UI) |
| `listTests(params)` | Request test enumeration, filtered by projects, grep, or changed files |
| `runTests(params)` | Execute tests matching IDs or locations; streaming report events |
| `stopTests()` | Stop currently running tests |
| `runGlobalSetup()` | Run global setup hooks |
| `runGlobalTeardown()` | Run global teardown hooks |
| `checkBrowsers()` | Query presence of browser binaries |
| `installBrowsers()` | Run playwright install to download browsers |
| `watch(params)` | Register files to watch for UI reload |
| `open(params)` | Open a source location externally (e.g., VS Code) |
| `resizeTerminal(params)` | Resize pseudo-terminal for stdio output display |
| `clearCache()` | Clear caches including build or test caches |

### Server-pushed events (backend → frontend):

| Event | Payload | Purpose |
|---|---|---|
| `report` | Tele-reporter JSON event | Stream test result and progress information |
| `stdio` | `{ type, text?, buffer? }` | Stream console output intercepted from test runner |
| `testFilesChanged` | `{ testFiles: string[] }` | Notify UI of file changes to trigger refresh |
| `testPaused` | `{ errors: TestError[] }` | Notify UI when a test is paused on errors |

These events drive UI updates including test tree and trace visualization.

Sources:  
[packages/playwright/src/isomorphic/testServerInterface.ts:25-127]()

---

## Frontend: TestServerConnection

`TestServerConnection` is a class that implements `TestServerInterface` from the frontend side, found in [packages/playwright/src/isomorphic/testServerConnection.ts](). It wraps a WebSocket client transport and exposes:

- Typed client calls corresponding to all RPC methods using `_sendMessage`.
- Event emitters for events (`onReport`, `onStdio`, `onTestFilesChanged`, etc.).
- Automatic keepalive pings every 30 seconds.
- Connection URL initialized from URL query parameters `ws` and `server` ([uiModeView.tsx:49-52]()).

This abstraction enables the UI React components to call backend methods and listen for events seamlessly.

Sources:  
[packages/playwright/src/isomorphic/testServerConnection.ts:72-112](),  
[packages/trace-viewer/src/ui/uiModeView.tsx:49-52]()

---

## Frontend: UIModeView React Component

The `UIModeView` component is the top-level React UI defined in [packages/trace-viewer/src/ui/uiModeView.tsx:97-553](). It manages all UI state, establishes the backend connection, lists tests, controls filtering, executes runs, and displays live trace data.

### Main UI layout

`UIModeView` renders a `SplitView` horizontally between:

- **Left Sidebar (`ui-mode-sidebar`)**: toolbar, filters, test list, and settings panels.
- **Right Main Area**: switches between trace display (`TraceView`) and raw terminal output (`XtermWrapper`).

```mermaid
graph TD
    UMV["UIModeView (uiModeView.tsx)"]
    SV["SplitView (horizontal)"]
    Sidebar["Left Sidebar (ui-mode-sidebar)"]
    Main["Right Main Area"]
    Toolbar["Toolbar (logo, reload, terminal toggle)"]
    FV["FiltersView (uiModeFiltersView.tsx)"]
    TLV["TestListView (uiModeTestListView.tsx)"]
    SettingsView["SettingsView (settingsView.tsx)"]
    TraceView["TraceView (uiModeTraceView.tsx)"]
    XtermWrapper["XtermWrapper (xtermWrapper.tsx)"]

    UMV --> SV
    SV --> Sidebar
    SV --> Main
    Sidebar --> Toolbar
    Sidebar --> FV
    Sidebar --> TLV
    Sidebar --> SettingsView
    Main --> TraceView
    Main --> XtermWrapper
```

Sources:  
[packages/trace-viewer/src/ui/uiModeView.tsx:423-553]()

---

### Key State Variables in `UIModeView`

| State Variable | Type | Purpose |
|---|---|---|
| `testServerConnection` | `TestServerConnection \| undefined` | Active backend WebSocket connection |
| `teleSuiteUpdater` | `TeleSuiteUpdater \| undefined` | Processes tele-report events into a test model |
| `testModel` | `TeleSuiteUpdaterTestModel \| undefined` | Current hierarchical test suite and results model |
| `filterText` | `string` | User input text for filtering test names |
| `statusFilters` | `Map<string, boolean>` | Toggles for passed/failed/skipped test visibility |
| `projectFilters` | `Map<string, boolean>` | Toggles for filtering tests by project name |
| `runningState` | `{ testIds: Set<string>, itemSelectedByUser?: boolean, completed?: boolean } \| undefined` | Tracks currently running test IDs and run status |
| `selectedItem` | `{ treeItem?: TreeItem, testFile?: SourceLocation, testCase?: reporterTypes.TestCase }` | Currently selected test or suite for detailed view |
| `watchAll` | `boolean` | Whether all test files are under watch mode (auto-rerun) |

This state drives test listing, filtering, execution, and trace display.

Sources:  
[packages/trace-viewer/src/ui/uiModeView.tsx:99-135]()

---

## Startup and Initialization Flow

On mounting or when `testServerConnection` changes (e.g., after a UI reload), `UIModeView` performs the following sequence:

```mermaid
sequenceDiagram
    participant UMV as "UIModeView"
    participant TSC as "TestServerConnection"
    participant TSU as "TeleSuiteUpdater"
    participant Server as "TestServerDispatcher (backend)"

    UMV->>TSC: Create WebSocket connection (using URL from query params)
    UMV->>Server: initialize({ interceptStdio: true, watchTestDirs: true })
    Server-->>UMV: Ack
    UMV->>Server: runGlobalSetup({})
    Server-->>UMV: { status, report }
    UMV->>TSU: processGlobalReport(report)
    UMV->>Server: listTests({ projects, locations, grep, grepInvert })
    Server-->>UMV: { report: ReportEntry[] }
    UMV->>TSU: processListReport(report)
    UMV->>Server: checkBrowsers({})
    Server-->>UMV: { hasBrowsers }
```

The UI initializes a connection streaming tele-reporter data and file watch events, then populates the test tree view.

Sources:  
[packages/trace-viewer/src/ui/uiModeView.tsx:160-216]()

---

## Test Tree Construction and Filtering

After receiving test enumeration (`listTests`), the test data is processed into a hierarchical tree for UI rendering:

- Uses `TestTree` class (`packages/playwright/src/isomorphic/testTree.ts`) to build a nested structure of folders, test files, suites, and individual test cases.
- Applies filters: text search, status toggles (passed/failed/skipped), project filters, and running state filters.
- Sorts and propagates test statuses in the tree for correct display.

The filtering pipeline is:

```text
TestTree(filterText, rootSuite, loadErrors, projectFilters, pathSeparator, mergeFiles)
  .filterTree(filterText, statusFilters, runningState?.testIds)
  .sortAndPropagateStatus()
```

Sources:  
[packages/trace-viewer/src/ui/uiModeView.tsx:249-258](),  
[packages/playwright/src/isomorphic/testTree.ts:1-50]()

---

## Running Tests

Test runs are triggered interactively (e.g., clicking run buttons or shortcuts). `UIModeView` uses a serial `commandQueue` (a chained Promise) to serialize run commands and prevent concurrency.

**Run Test Process:**

1. Mark tests as `scheduled` in the internal model to reflect pending state.
2. Update `runningState` with the set of target `testIds`.
3. Perform RPC call `testServerConnection.runTests()` with filtering, tracing, and update snapshot options.
4. During execution, tele-reporter events stream from backend, processed incrementally via `teleSuiteUpdater` to update the UI.
5. On completion, the `runningState` marks `completed: true`.

Trace collection is always enabled for UI Mode runs (`trace: 'on'`) forcing the backend to record traces [testServer.ts:203-213]() enabling live trace display.

Sources:  
[packages/trace-viewer/src/ui/uiModeView.tsx:260-312](),  
[packages/playwright/src/runner/testServer.ts:203-212]()

---

## Live Trace Display

The `TraceView` component (in `uiModeTraceView.tsx`) is embedded in the main panel of `UIModeView` and shows the trace and action details for the selected test case.

The component loads traces either from:

- Completed tests: uses attached trace ZIP files loaded once.
- Running tests: live polls trace files from disk every 500ms and updates display accordingly.

Key logic follows this flow:

```mermaid
flowchart TD
    A["Is result available for selected testCase?"]
    A -- No --> B["Clear model: setModel(undefined)"]
    A -- Yes, attachment 'trace' found --> C["Load trace file once\nsetModel({ model, isLive: false })"]
    A -- Yes, test running (no attachment) --> D["Construct trace path"]
    D --> E["Poll every 500ms:\nload trace JSON\nsetModel({ model, isLive: true })"]
```

Trace paths are constructed from project output directories, worker artifact folders, and test IDs.

`TraceView` renders the `Workbench` UI element that includes tabs for the snapshot DOM, action list, source code, errors, network resources, and attachments like screenshots.

Sources:  
[packages/trace-viewer/src/ui/uiModeTraceView.tsx:44-89]()

---

## Watch Mode

The UI supports watch mode to automatically rerun tests on source file changes.

When the backend detects file changes via `TestRunner`'s `FSWatcher`, it emits a `testFilesChanged` event to the frontend. Then the frontend:

1. Calls `listTests` again to refresh the test enumeration.
2. Identifies tests affected by changed files.
3. Calls `runTests` to rerun those tests automatically.

File watching is enabled in initialization (`watchTestDirs: true` in `initialize`) on the backend.

Sources:  
[packages/trace-viewer/src/ui/uiModeView.tsx:316-378](),  
[packages/playwright/src/runner/testServer.ts:133](),  
[packages/playwright/src/runner/testRunner.ts:93-96]()

---

## Output Panel: Stdout and Stderr Display

The right main area can show raw terminal output using the `XtermWrapper` component (`xtermWrapper.tsx`). This panel receives intercepted stdout and stderr streams from the backend dispatcher.

- `process.stdout.write` and `process.stderr.write` are hijacked when `initialize({ interceptStdio: true })` is called.
- Each written chunk is sent as a `stdio` event to the frontend.
- `UIModeView` writes the incoming data to an `xterm`-backed buffer (`xtermDataSource`) for display.
- `stderr` output triggers a UI indicator (red badge on the terminal button).

Sources:  
[packages/trace-viewer/src/ui/uiModeView.tsx:42-47](),  
[packages/trace-viewer/src/ui/uiModeView.tsx:136-146]()

---

## Settings and Query Parameters

UI Mode behavior can be customized through URL parameters parsed at page load:

| URL Parameter | Description |
|---------------|-------------|
| `ws` | WebSocket GUID connecting to the TestServer backend |
| `server` | Base HTTP URL of the test server (for relative resource loading) |
| `arg` | Positional arguments for test file filtering (file path globs or names) |
| `grep` | Regex string to filter test titles |
| `grepInvert` | Regex string to exclude tests by title |
| `project` | One or more project names to restrict tests |
| `workers` | Number of parallel workers to use |
| `headed` | Whether to run tests in headed browser mode |
| `updateSnapshots` | Strategy for snapshot updates |
| `reporter` | Reporter types |
| `pathSeparator` | Path separator to correctly parse test file paths (important on Windows) |

Additionally, persistent UI settings are saved in `localStorage` via `useSetting()` hooks and include:

- `single-worker` — run tests using a single worker 
- `updateSnapshots` — snapshot update policy
- `mergeFiles` — UI option to merge test files in tree
- `watch-all` — watch all test files for live reruns

Sources:  
[packages/trace-viewer/src/ui/uiModeView.tsx:49-65](),  
[packages/trace-viewer/src/ui/uiModeView.tsx:115-135]()

---

# Summary Diagram: Naming and Implementation Mapping

```mermaid
graph TD
    UIMode["UI Mode"]
    TSDisp["TestServerDispatcher\n(packages/playwright/src/runner/testServer.ts)"]
    TRunner["TestRunner\n(packages/playwright/src/runner/testRunner.ts)"]
    TSCn["TestServerConnection\n(packages/playwright/src/isomorphic/testServerConnection.ts)"]
    UMV["UIModeView React\n(packages/trace-viewer/src/ui/uiModeView.tsx)"]
    TV["TraceView React\n(packages/trace-viewer/src/ui/uiModeTraceView.tsx)"]
    TLF["TestListView React\n(packages/trace-viewer/src/ui/uiModeTestListView.tsx)"]
    FV["FiltersView React\n(packages/trace-viewer/src/ui/uiModeFiltersView.tsx)"]
    XTW["XtermWrapper React\n(packages/trace-viewer/src/ui/xtermWrapper.tsx)"]

    UIMode --> TSDisp
    TSDisp --> TRunner
    UIMode --> TSCn
    TSCn --> UMV
    UMV --> FV
    UMV --> TLF
    UMV --> TV
    UMV --> XTW
```

---

# Summary

UI Mode integrates backend test running and trace management with a React-based frontend UI. The backend `TestServerDispatcher` exposes a WebSocket RPC interface defined by `TestServerInterface`, which the frontend `TestServerConnection` implements as a typed RPC client. The `UIModeView` component provides filtering and test tree views, controls test execution, and shows live trace and console output. This architecture enables interactive running, debugging, and inspection of Playwright tests within a real browser environment.

---

# References

- `UIModeView` and related React components: [packages/trace-viewer/src/ui/uiModeView.tsx:1-576]()
- Backend test server and dispatcher: [packages/playwright/src/runner/testServer.ts:1-356]()
- TestServerInterface protocol: [packages/playwright/src/isomorphic/testServerInterface.ts:1-127]()
- TestServerConnection (frontend RPC client): [packages/playwright/src/isomorphic/testServerConnection.ts]()
- Trace live update in UI: [packages/trace-viewer/src/ui/uiModeTraceView.tsx:1-125]()
- Tests exercising UI Mode behavior: [tests/playwright-test/ui-mode-test-run.spec.ts](), [tests/playwright-test/ui-mode-test-tree.spec.ts]()

# End of UI Mode documentation page.

---

# Page: Trace Viewer

# Trace Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/html-reporter/package.json](packages/html-reporter/package.json)
- [packages/html-reporter/src/testErrorView.css](packages/html-reporter/src/testErrorView.css)
- [packages/html-reporter/src/testErrorView.tsx](packages/html-reporter/src/testErrorView.tsx)
- [packages/playwright-core/src/server/index.ts](packages/playwright-core/src/server/index.ts)
- [packages/playwright-core/src/server/trace/recorder/snapshotter.ts](packages/playwright-core/src/server/trace/recorder/snapshotter.ts)
- [packages/playwright-core/src/server/trace/recorder/snapshotterInjected.ts](packages/playwright-core/src/server/trace/recorder/snapshotterInjected.ts)
- [packages/recorder/package.json](packages/recorder/package.json)
- [packages/trace-viewer/package.json](packages/trace-viewer/package.json)
- [packages/trace-viewer/src/ui/actionList.css](packages/trace-viewer/src/ui/actionList.css)
- [packages/trace-viewer/src/ui/actionList.tsx](packages/trace-viewer/src/ui/actionList.tsx)
- [packages/trace-viewer/src/ui/ariaModeView.css](packages/trace-viewer/src/ui/ariaModeView.css)
- [packages/trace-viewer/src/ui/ariaModeView.tsx](packages/trace-viewer/src/ui/ariaModeView.tsx)
- [packages/trace-viewer/src/ui/attachmentsTab.css](packages/trace-viewer/src/ui/attachmentsTab.css)
- [packages/trace-viewer/src/ui/attachmentsTab.tsx](packages/trace-viewer/src/ui/attachmentsTab.tsx)
- [packages/trace-viewer/src/ui/callTab.css](packages/trace-viewer/src/ui/callTab.css)
- [packages/trace-viewer/src/ui/callTab.tsx](packages/trace-viewer/src/ui/callTab.tsx)
- [packages/trace-viewer/src/ui/copyToClipboard.css](packages/trace-viewer/src/ui/copyToClipboard.css)
- [packages/trace-viewer/src/ui/copyToClipboard.tsx](packages/trace-viewer/src/ui/copyToClipboard.tsx)
- [packages/trace-viewer/src/ui/errorsTab.tsx](packages/trace-viewer/src/ui/errorsTab.tsx)
- [packages/trace-viewer/src/ui/filmStrip.css](packages/trace-viewer/src/ui/filmStrip.css)
- [packages/trace-viewer/src/ui/filmStrip.tsx](packages/trace-viewer/src/ui/filmStrip.tsx)
- [packages/trace-viewer/src/ui/networkResourceDetails.css](packages/trace-viewer/src/ui/networkResourceDetails.css)
- [packages/trace-viewer/src/ui/networkResourceDetails.tsx](packages/trace-viewer/src/ui/networkResourceDetails.tsx)
- [packages/trace-viewer/src/ui/networkTab.css](packages/trace-viewer/src/ui/networkTab.css)
- [packages/trace-viewer/src/ui/networkTab.tsx](packages/trace-viewer/src/ui/networkTab.tsx)
- [packages/trace-viewer/src/ui/playbackControl.tsx](packages/trace-viewer/src/ui/playbackControl.tsx)
- [packages/trace-viewer/src/ui/snapshotTab.css](packages/trace-viewer/src/ui/snapshotTab.css)
- [packages/trace-viewer/src/ui/snapshotTab.tsx](packages/trace-viewer/src/ui/snapshotTab.tsx)
- [packages/trace-viewer/src/ui/sourceTab.css](packages/trace-viewer/src/ui/sourceTab.css)
- [packages/trace-viewer/src/ui/videoFrame.tsx](packages/trace-viewer/src/ui/videoFrame.tsx)
- [packages/trace-viewer/src/ui/videoThumbnails.ts](packages/trace-viewer/src/ui/videoThumbnails.ts)
- [packages/web/src/ansi2html.ts](packages/web/src/ansi2html.ts)
- [packages/web/src/components/errorMessage.tsx](packages/web/src/components/errorMessage.tsx)
- [packages/web/src/components/gridView.css](packages/web/src/components/gridView.css)
- [packages/web/src/components/gridView.tsx](packages/web/src/components/gridView.tsx)
- [packages/web/src/components/listView.css](packages/web/src/components/listView.css)
- [packages/web/src/components/listView.tsx](packages/web/src/components/listView.tsx)
- [packages/web/src/components/treeView.tsx](packages/web/src/components/treeView.tsx)
- [packages/web/src/shared/glassPane.tsx](packages/web/src/shared/glassPane.tsx)
- [packages/web/src/shared/imageDiffView.css](packages/web/src/shared/imageDiffView.css)
- [packages/web/src/shared/imageDiffView.spec.ts](packages/web/src/shared/imageDiffView.spec.ts)
- [packages/web/src/shared/imageDiffView.tsx](packages/web/src/shared/imageDiffView.tsx)
- [packages/web/src/shared/resizeView.tsx](packages/web/src/shared/resizeView.tsx)
- [tests/assets/frames/frame.html](tests/assets/frames/frame.html)
- [tests/assets/synthetic-shadow.html](tests/assets/synthetic-shadow.html)
- [tests/config/traceViewerFixtures.ts](tests/config/traceViewerFixtures.ts)
- [tests/library/trace-viewer.spec.ts](tests/library/trace-viewer.spec.ts)
- [tests/playwright-test/ui-mode-test-attachments.spec.ts](tests/playwright-test/ui-mode-test-attachments.spec.ts)
- [tests/playwright-test/ui-mode-test-network-tab.spec.ts](tests/playwright-test/ui-mode-test-network-tab.spec.ts)
- [tests/playwright-test/ui-mode-trace.spec.ts](tests/playwright-test/ui-mode-trace.spec.ts)

</details>





The Trace Viewer is a browser-based application designed to inspect `.zip` trace archives generated by Playwright's tracing API. It facilitates post-mortem debugging by allowing users to interactively analyze recorded browser actions, DOM snapshots, screenshots, network requests, source code, console logs, and errors. These `.zip` archives consolidate detailed trace data from automated test sessions for offline exploration.

---

## High-Level Architecture

The Trace Viewer architecture comprises:

- A **Node.js backend**, launched via the Playwright CLI (`show-trace`), acts as an HTTP server serving static assets (React UI bundle) and dynamic trace data endpoints.
- A **React frontend** loaded in the user's browser, which renders an interactive UI for browsing and analyzing the trace contents.
- The frontend includes a `WorkbenchLoader` component that bootstraps the model loading and initializes the main `Workbench` UI.
- The UI state is partitioned by trace URI, enabling multiple distinct traces to be opened with isolated state retention.

```mermaid
graph TD
    ["cli.js"] -- "show-trace command" --> ["TraceServer"]
    ["TraceServer"] -- "serves assets and trace data" --> ["ReactBundle"]
    ["Browser"] -- "loads ReactBundle" --> ["WorkbenchLoader"]
    ["WorkbenchLoader"] -- "creates" --> ["TraceModel"]
    ["WorkbenchLoader"] -- "renders" --> ["Workbench"]
    ["Workbench"] -- "fetches resources (/sha1/ endpoints)" --> ["TraceServer"]
```

_Sources: packages/playwright-core/cli.js:1-20(), packages/trace-viewer/src/ui/workbench.tsx:68-73()_

---

## Trace Server Infrastructure

The Trace Viewer server is responsible for:

- **Serving the UI**: Delivering the bundled React application and static resources.
- **Content-addressable data serving**: Serving trace-related resources (DOM snapshots, screenshots, source files, network request bodies) via hashed URL endpoints (`/sha1/<hash>`), enabling efficient caching and lookup.
- **Local file access management**: Accepting drag-and-drop of `.zip` trace files and handling permission prompts for secure local content access.
- **WebSocket connections** (in server mode): Supporting live trace streaming from a `TestServer` for in-progress test execution debugging.

The `WorkbenchLoader` UI component handles loading traces from dropped files or remote connections, engaging the server infrastructure to request needed resources seamlessly.

_Sources: tests/config/traceViewerFixtures.ts:155-184(), packages/trace-viewer/src/ui/workbench.tsx:68-73()_

---

## UI Component Hierarchy and Workbench Layout

At the core of the Trace Viewer UI is the `Workbench` React component which orchestrates the main panels and tabs:

- Uses the `SplitView` component to create a resizable horizontal layout.
- Left side hosts the **Navigator Pane**, primarily the `ActionList` showing hierarchical test actions.
- Right side is the **Properties Pane**, a `TabbedPane` with these tabs:
  - `CallTab`: Detailed RPC call information.
  - `SourceTab`: Displays the test source code with stack trace navigation.
  - `NetworkTab`: Grid view of all network requests captured.
  - `SnapshotTabsView`: Shows DOM snapshots corresponding to actions.
  - Other tabs including `ErrorsTab`, `AttachmentsTab`, `AnnotationsTab`, `ConsoleTab`, and `InspectorTab`.

The workbench state (selected tabs, highlighted action, etc.) is partitioned by trace URI, allowing persistent, isolated UI state per trace.

```mermaid
graph TD
    ["Workbench"]
    --> ["Timeline"]
    --> ["SplitView Outer"]
    ["SplitView Outer"]
    --> ["NavigatorPane"]
    ["NavigatorPane"]
    --> ["ActionList"]
    ["SplitView Outer"]
    --> ["PropertiesPane"]
    ["PropertiesPane"]
    --> ["TabbedPane"]
    ["TabbedPane"]
    --> ["CallTab"]
    ["TabbedPane"]
    --> ["SourceTab"]
    ["TabbedPane"]
    --> ["NetworkTab"]
    ["TabbedPane"]
    --> ["SnapshotTabsView"]
    ["TabbedPane"]
    --> ["ErrorsTab"]
    ["TabbedPane"]
    --> ["AttachmentsTab"]
    ["TabbedPane"]
    --> ["AnnotationsTab"]
    ["TabbedPane"]
    --> ["ConsoleTab"]
    ["TabbedPane"]
    --> ["InspectorTab"]
```

_Sources: packages/trace-viewer/src/ui/workbench.tsx:53-146(), packages/trace-viewer/src/ui/workbench.tsx:180-240()_

---

## ActionList: Hierarchical Action Explorer

The `ActionList` component displays the trace's recorded actions in a tree hierarchy:

- It organizes actions using `buildActionTree`, grouping logical test steps and nested action sequences.
- Each entry shows:
  - Method name and parameters (with SDK-language formatted locators).
  - Duration, errors, warnings badges, and attachments icons.
- Supports live filtering by text and time boundaries.
- Selection and highlight callbacks enable syncing with other panels.

```mermaid
graph TD
    ["TraceModel.actions[]"]
    --> ["buildActionTree()"]
    --> ["ActionTreeItem[]"]
    --> ["ActionList React UI"]
    --> [interactive selection/filtering]
```

_Sources: packages/trace-viewer/src/ui/actionList.tsx:53-130()_

---

## SnapshotTabsView: DOM Snapshot Renderer

The `SnapshotTabsView` visualizes DOM snapshots captured around each action. It provides three snapshot perspectives:

- **Action tab**: Snapshot at the action's execution time.
- **Before tab**: Snapshot before the action.
- **After tab**: Snapshot after the action.

Key technical details:

- Uses a double-`iframe` approach (`SnapshotView`) to avoid flickering while switching snapshots.
- Constructs URLs referencing snapshot HTML and metadata served from the server's `/sha1` endpoints.
- Injects an `InjectedScript` to enable "element picker" mode, allowing element selector extraction interactively.
- Supports "Aria Mode" for accessibility-related snapshot rendering.

```mermaid
graph LR
    ["TraceModel.snapshots"] --> ["SnapshotTabsView"]
    ["SnapshotTabsView"] --> ["SnapshotView"]
    ["SnapshotView"] --> ["iframe(s) with snapshot HTML"]

    subgraph Injection & Interaction
    "InjectedScript (SDK locator generation)" --> "Element picking / Hover"
    end
```

_Sources: packages/trace-viewer/src/ui/snapshotTab.tsx:48-127(), packages/playwright-core/src/server/trace/recorder/snapshotterInjected.ts:17-160()_

---

## Timeline and FilmStrip

The `Timeline` component is displayed below the navigator pane:

- Shows a visual timeline of test execution start-to-end.
- Supports selecting time ranges that filter visible actions and resources.
- Interactions include drag-to-select and move/resize selection windows.

The `FilmStrip` component displays a horizontal scroll view of screenshots:

- Renders key screenshots captured during the trace.
- Provides hover preview for frames.
- Complements timeline to visually relate action timing with screenshots.

_Sources: packages/trace-viewer/src/ui/timeline.tsx:29-153(), packages/trace-viewer/src/ui/filmStrip.tsx:1-100()_

---

## Specialized Tabs

### SourceTab

Shows the test source code corresponding to the selected action's stack frames:

- Fetches source contents by SHA-1 hashes.
- Uses `CodeMirrorWrapper` for syntax highlighting, line highlighting, and annotations (errors, currently executing line).
- Includes a sidebar `StackTraceView` for navigating frames.
- Supports external editor integration to open files (e.g., VSCode).

### NetworkTab

Shows all network requests captured during test execution:

- Presents requests in a sortable and filterable grid.
- Filter by resource types such as JS, CSS, Images, XHR, Fetch, Font, and more.
- Supports text filtering by URL substrings.
- Selecting a request shows detailed headers, payload, and response data.
- Supports JSON/XML pretty printing and codegen for cURL, Fetch, and Playwright HTTP API.
- Special handling for WebSocket requests, including message details.

### ErrorsTab

Aggregates all errors encountered during the trace:

- Lists distinct error messages with stack traces.
- Provides navigation to the failure context in the source tab.
- Supports copying error context prompts for issue reporting.

### AttachmentsTab

Displays various captured artifacts attached to actions:

- Screenshots and visual diffs.
- Logs, text dumps, video captures.
- Loads content on demand with expandable sections.
- Provides download links for attachments.

_Sources: packages/trace-viewer/src/ui/sourceTab.tsx:83-134(), packages/trace-viewer/src/ui/networkTab.tsx:65-130(), packages/trace-viewer/src/ui/errorsTab.tsx:22-117(), packages/trace-viewer/src/ui/attachmentsTab.tsx:20-154(), packages/trace-viewer/src/ui/networkResourceDetails.tsx:44-90()_

---

## HTTP Server and Trace Data API

The Trace Viewer server uses a content-addressable storage approach keyed by SHA-1 hashes to store and serve trace data files. The front-end requests these via endpoints such as `/sha1/<hash>` for:

- Source code files
- Network request and response bodies
- Snapshot HTML files and resources
- Attachments like screenshots and logs

This design supports efficient and incremental data loading without transferring entire trace archives upfront.

---

## Putting It All Together: Trace Data Flow

The data flow from recording a test to viewing it in the Trace Viewer is:

```mermaid
sequenceDiagram
    participant Browser as Browser Instance
    participant Tracer as Tracing (Server)
    participant Zip as trace.zip archive
    participant Viewer as Trace Viewer Frontend

    Browser->>Tracer: Emits ActionTraceEvent, Network HAR entries
    Tracer->>Zip: Writes .trace, .network files into ZIP
    Note over Zip: User opens trace ZIP via Trace Viewer CLI
    Viewer->>TraceServer: Loads index and trace metadata
    Viewer->>TraceServer: Requests snapshot/network/source data by SHA-1
    Viewer->>Zip: Streams data via local server or service worker
    Viewer->>Viewer: Builds TraceModel, renders Workbench UI
```

_Sources: packages/playwright-core/src/server/trace/recorder/tracing.ts:152-182(), packages/trace-viewer/src/ui/workbench.tsx:68-72()_

---

## Further Details

For a deep technical dive into the tracing format, snapshot capture, and server-side instrumentation, see the child page:

- [Tracing and Snapshot Capture](#5.3.1)

---

# Summary

The Trace Viewer is a sophisticated front-end and back-end UI system for interactive trace inspection after Playwright tests run. It combines content-addressable trace data storage with a React-based workbench UI composed of various specialized tabs and lists, enabling rich insights into every aspect of the test execution — from detailed action call stacks and source code, to DOM snapshots and full network traces.

---

# References

- `packages/trace-viewer/src/ui/workbench.tsx` (Workbench, UI State)
- `packages/trace-viewer/src/ui/actionList.tsx` (ActionList component)
- `packages/trace-viewer/src/ui/snapshotTab.tsx` (Snapshot rendering)
- `packages/trace-viewer/src/ui/timeline.tsx` (Timeline and FilmStrip)
- `packages/trace-viewer/src/ui/sourceTab.tsx` (SourceTab)
- `packages/trace-viewer/src/ui/networkTab.tsx` (NetworkTab)
- `packages/trace-viewer/src/ui/networkResourceDetails.tsx` (Network resource details)
- `packages/playwright-core/src/server/trace/recorder/snapshotterInjected.ts` (Snapshot injection)
- `tests/config/traceViewerFixtures.ts` (Test fixtures for Trace Viewer)
- `packages/playwright-core/cli.js` (CLI entry for trace viewer server)
- `packages/playwright-core/src/server/trace/recorder/tracing.ts` (Tracing server instrumentation)

---

End of Trace Viewer page.

---

# Page: Tracing and Snapshot Capture

# Tracing and Snapshot Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api/class-tracing.md](docs/src/api/class-tracing.md)
- [packages/isomorphic/stringUtils.ts](packages/isomorphic/stringUtils.ts)
- [packages/isomorphic/trace/snapshotRenderer.ts](packages/isomorphic/trace/snapshotRenderer.ts)
- [packages/isomorphic/trace/snapshotServer.ts](packages/isomorphic/trace/snapshotServer.ts)
- [packages/isomorphic/trace/snapshotStorage.ts](packages/isomorphic/trace/snapshotStorage.ts)
- [packages/isomorphic/trace/trace.ts](packages/isomorphic/trace/trace.ts)
- [packages/isomorphic/trace/traceUtils.ts](packages/isomorphic/trace/traceUtils.ts)
- [packages/isomorphic/trace/versions/traceV10.ts](packages/isomorphic/trace/versions/traceV10.ts)
- [packages/isomorphic/trace/versions/traceV9.ts](packages/isomorphic/trace/versions/traceV9.ts)
- [packages/playwright-core/src/client/channelOwner.ts](packages/playwright-core/src/client/channelOwner.ts)
- [packages/playwright-core/src/client/clientInstrumentation.ts](packages/playwright-core/src/client/clientInstrumentation.ts)
- [packages/playwright-core/src/client/connection.ts](packages/playwright-core/src/client/connection.ts)
- [packages/playwright-core/src/client/tracing.ts](packages/playwright-core/src/client/tracing.ts)
- [packages/playwright-core/src/server/dispatchers/dispatcher.ts](packages/playwright-core/src/server/dispatchers/dispatcher.ts)
- [packages/playwright-core/src/server/instrumentation.ts](packages/playwright-core/src/server/instrumentation.ts)
- [packages/playwright-core/src/server/progress.ts](packages/playwright-core/src/server/progress.ts)
- [packages/playwright-core/src/server/trace/recorder/tracing.ts](packages/playwright-core/src/server/trace/recorder/tracing.ts)
- [packages/playwright-core/src/tools/backend/emulation.ts](packages/playwright-core/src/tools/backend/emulation.ts)
- [packages/playwright-core/src/tools/backend/tools.ts](packages/playwright-core/src/tools/backend/tools.ts)
- [packages/playwright-core/src/tools/cli-daemon/command.ts](packages/playwright-core/src/tools/cli-daemon/command.ts)
- [packages/playwright-core/src/tools/cli-daemon/helpGenerator.ts](packages/playwright-core/src/tools/cli-daemon/helpGenerator.ts)
- [tests/config/utils.ts](tests/config/utils.ts)
- [tests/library/snapshot-renderer.spec.ts](tests/library/snapshot-renderer.spec.ts)
- [tests/library/tracing.spec.ts](tests/library/tracing.spec.ts)
- [tests/mcp/cli-emulation.spec.ts](tests/mcp/cli-emulation.spec.ts)
- [tests/mcp/cli-help.spec.ts](tests/mcp/cli-help.spec.ts)

</details>



This page documents the server-side tracing and snapshot capture system within Playwright. It covers the implementation details of how Playwright records structured trace events during browser automation, captures DOM and accessibility snapshots, records screenshots and screencast frames, and manages trace event versions. We describe the key classes and modules involved in recording and saving traces, the snapshot capture and streaming mechanism, and how tracing integrates with the test runner to support per-test trace collection.

---

## Overview and Purpose

Tracing in Playwright enables capturing a detailed timeline of browser automation activity, including user actions, network requests, DOM snapshots, accessibility (ARIA) snapshots, screenshots, and video frames. The traces are stored as structured events along with associated resource files (such as screenshots and network responses) and can be later consumed by the Trace Viewer to aid debugging and test analysis.

Key components handle:

- **Recording**: The server-side `Tracing` class orchestrates recording trace events, snapshots, network activity, and manages trace files.
- **Trace Event Model and Versions**: Trace data format is versioned, with Playwright currently at version 10.
- **Snapshot Capture and Streaming**: The `Snapshotter` captures DOM, resource, and accessibility snapshots and streams them via an injected snapshot streamer script into the browser.
- **Replay Support**: `snapshotRenderer` and `snapshotServer` read and render snapshots for trace replay.
- **Test Runner Integration**: Per-test tracing is enabled in the test runner for automatic trace start/stop around test execution.

This page focuses on the **recording side** of tracing: how trace events and snapshots are captured and packaged during a run.

---

## 1. Server-Side Tracing Architecture

### 1.1 The `Tracing` Class

The core server-side tracing logic lives in the `Tracing` class, implemented in:

- File: `packages/playwright-core/src/server/trace/recorder/tracing.ts` [16-170]()

The `Tracing` class is instantiated per `BrowserContext` or `APIRequestContext`. It acts as an instrumentation listener, capturing lifecycle events and API calls, bundling them into a trace format.

#### Key Responsibilities

- **Start and stop trace recording** with options such as:
  - Whether to capture DOM snapshots (`snapshotDom`).
  - Accessibility (ARIA) snapshots (`snapshotAria`).
  - Screenshots for every action (`snapshotScreen`).
  - Video screencasts (`screencast`).
  - Code coverage (`coverage`).
  - Live mode for real-time access (`live`).

- **Manage trace files and directories**:
  - Organizes trace data into chunks to avoid large monolithic files.
  - Maintains sets of referenced resource files for deduplication.
  - Writes trace events and resource blobs into specialized files (e.g., `.trace`, `.network`).

- **Capture snapshots** delegated to the `Snapshotter`.
- **Record network activity and HAR data** with `HarTracer`.
- **Coordinate instrumentation listeners** to capture API calls, screenshots, dialogs, navigation events.
- **Maintain state** of in-progress API calls, groups of actions, and pending HAR entries.
- **Support resuming and resetting snapshotter state** for browser context reuse.

#### Construction and Initialization

When constructed, if tied to a `BrowserContext`, it creates a `Snapshotter` instance and sets up a trace context event with metadata including Playwright version, platform, browser name, and context options.

#### Lifecycle Methods

- `start(progress: Progress, options: TracerOptions)`: Initializes tracing state and begins capturing data.
- `stop(progress: Progress, options)`: Finalizes the trace by closing streams and optionally packaging the trace into a ZIP file.
- `startChunk(options)`, `stopChunk(path)`: Support writing trace data in chunks for performance.
- `resetForReuse(progress)`: Clears snapshotter state, allowing the context to be reused cleanly.

#### Event Capture and Writing

The `Tracing` class implements several interfaces:

- **InstrumentationListener**: Hooks into SDK API calls (`onBeforeCall`, `onAfterCall`), input actions, and pages lifecycle.
- **SnapshotterDelegate**: Receives snapshot blobs and writes them.
- **HarTracerDelegate**: Manages HAR entries and resources.

It writes timestamped trace events with monotonic time for ordering and wall clock time for real time reference.

#### Internal State Overview

The internal `RecordingState` contains:

- Current options and trace file paths.
- Sets of files referenced across chunks (`crossChunkFiles`) and per chunk (`chunkFiles`).
- Flags for recording state and tracking current call IDs.
- Stack for grouping related API calls.

```mermaid
flowchart TD
  Tracing["Tracing (tracing.ts)"]
  Snapshotter["Snapshotter (snapshotter.ts)"]
  HarTracer["HarTracer (harTracer.ts)"]
  SerializedFS["SerializedFS (fileUtils/serializedFS.ts)"]
  Page["Page (instrumentation target)"]
  Screencast["Screencast listeners"]

  Tracing --> Snapshotter
  Tracing --> HarTracer
  Tracing --> SerializedFS
  Tracing --> Screencast
  Tracing --> Page
```

Sources: `packages/playwright-core/src/server/trace/recorder/tracing.ts` [16-170]()

---

### 1.2 Trace Event Model and Versions

Tracing produces line-delimited JSON trace files that capture a variety of event types describing actions and the browser state over time.

#### Event Types Include:

| Event Type          | Description                                              |
|---------------------|----------------------------------------------------------|
| `context-options`   | Metadata about browser context options and environment.  |
| `before`            | Signal start of an API call (e.g., navigation, click).   |
| `input`             | Input events associated with an action.                  |
| `after`             | Signal end of an API call, with results or error info.   |
| `resource-snapshot` | Serialized network resource snapshots (response bodies). |
| `frame-snapshot`    | Serialized frame DOM snapshot capturing page state.      |
| `aria-snapshot`     | Accessibility tree snapshot.                              |
| `screenshot`        | Screenshots captured during tracing.                      |
| `screencast-frame`  | Video screencast frame capture events.                    |

Each event records both **monotonic time** (for event ordering) and **wall clock time** (real-world timestamp).

#### Trace Versioning

The trace format is versioned to allow schema evolution. Playwright currently writes version 10 trace files.

```typescript
const version: trace.VERSION = 10;
```

Backward compatibility and parsing logic accommodates previous versions.

#### Trace Chunking

To improve performance and manage trace sizes, trace data is split into chunks that produce multiple `.trace` and `.network` files per session. This design also supports incremental upload or real-time trace consumption.

Sources: `packages/playwright-core/src/server/trace/recorder/tracing.ts` [16-170]()  
`packages/isomorphic/trace/trace.ts`

---

## 2. Snapshot Capture and Streaming

### 2.1 The `Snapshotter`

The `Snapshotter` class is created and managed by the `Tracing` class to handle snapshot-related data capture.

- Constructed for each `BrowserContext` in `Tracing` ([tracing.ts: 132-133]())
- Implements the `SnapshotterDelegate` interface to receive snapshot blobs from the browser
- Coordinates injection of snapshot streaming script into the browser for incremental data capture.

#### Snapshot Data Types Captured

- **DOM snapshot** of frames, serialized to compact format
- **Network resource snapshots** (html, css, scripts, images)
- **ARIA (accessibility) snapshots** capturing the accessibility tree state
- **Screenshots** (optional per action screen grab)
- **Screencast frames** captured as video frames if enabled

The snapshotter requests data from the browser via an injected **snapshot streamer** client script that observes DOM mutations and streams incremental snapshot blobs to the server.

### 2.2 Injected Snapshot Streamer

The injected snapshot streamer runs inside the browser page context and:

- Collects DOM nodes, attributes, resources incrementally
- Sends snapshot blobs via Playwright's internal channels to the `Snapshotter` on the server
- Enables efficient, incremental snapshotting without blocking user interactions
- Strips out unsafe or irrelevant elements (e.g. `<script>` tags)

This design offloads the expensive work of snapshotting from the server, and compresses data transmitted.

### 2.3 Snapshot Rendering and Server for Replay

On the replay side (read-only), two important modules allow playback and visualization of snapshots:

- **snapshotRenderer**: Transforms serialized snapshots into HTML views with support for safe rendering, incremental DOM reconstruction, and matching closest screenshots.

- **snapshotServer**: HTTP server that serves snapshot resources such as images, scripts, and trace data for the Trace Viewer UI.

Together they enable interactive replay of traces in the browser.

Sources: `packages/isomorphic/trace/snapshotRenderer.ts` and `packages/isomorphic/trace/snapshotServer.ts`

---

## 3. Tracing in the Test Runner

### 3.1 Per-Test Tracing

Playwright Test integrates tracing on a per-test basis by:

- Automatically starting tracing before each test runs.
- Stopping and saving traced data after test completion.
- Emitting trace files named per test, e.g., `trace.zip`.

This isolation helps users analyze failures with exact trace slices.

The system records actions, snapshots, screenshots, and network data relevant only for that particular test run.

### Example from test `tracing.spec.ts`:

```ts
await context.tracing.start({ screenshots: true, snapshots: true });
await page.goto(server.PREFIX + '/frames/frame.html');
await page.click('"Click"');
await context.tracing.stop({ path: testInfo.outputPath('trace.zip') });
```

Test assertions verify that:

- Trace contains expected event types (`frame-snapshot`, `screencast-frame`)
- Resources like stylesheets are archived correctly
- Sensitive data (e.g., passwords, cookies) is not captured in trace

Sources: `tests/library/tracing.spec.ts` [28-149]()

---

## 4. Data Flow and Class Interaction Diagram

```mermaid
flowchart TD
  ClientAPI["BrowserContext.tracing API (client-side)"] -->|calls| TracingServer["Tracing class (server-side)"]
  TracingServer -->|creates| Snapshotter["Snapshotter"]
  TracingServer -->|records| HarTracer["HarTracer (network tracing)"]
  TracingServer -->|subscribes to| Instrumentation["Instrumentation listeners"]
  Snapshotter -->|injects| SnapshotStreamer["Injected snapshot streamer (in browser)"]
  SnapshotStreamer -->|streams| Snapshotter
  TracingServer -->|writes| TraceFiles["Trace event files (.trace, .network, .zip)"]
  TracingServer -->|captures| ScreencastFrames["Screencast frames"]
  TestRunner["@playwright/test runner"] -->|controls| TracingServer
  TraceFiles -->|consumed by| TraceViewer["Trace Viewer UI"]
  TraceViewer -->|uses| SnapshotRenderer["SnapshotRenderer"]
  TraceViewer -->|served by| SnapshotServer["SnapshotServer"]
```

**Legend:**

- `Tracing` class orchestrates trace recording.
- `Snapshotter` handles snapshot data capture.
- `SnapshotStreamer` is client code that sends snapshots to server.
- `HarTracer` collects network HAR data.
- Trace files stored as `.trace`, `.network`, and optional `.zip`.
- Test runner controls tracing lifecycle.
- Trace Viewer loads and renders trace using snapshotRenderer/snapshotServer.

Sources: `tracing.ts`, `tracing.spec.ts`, `snapshotRenderer.ts`, `snapshotServer.ts`

---

## 5. Key Functions and Methods

### Tracing Class Highlights (`tracing.ts`)

| Method                 | Description                                      |
|------------------------|------------------------------------------------|
| `start(progress, options)` | Initializes tracing state and starts recording. |
| `stop(progress, options)`  | Stops recording and packages the trace archive. |
| `startChunk(options)`       | Starts a trace chunk for chunked trace writing. |
| `stopChunk(path)`           | Stops the current chunk, optionally saving to path. |
| `resetForReuse(progress)`   | Resets internal Snapshotter for reuse after context reset. |
| `onBeforeCall(...)`         | Handles API call starts for trace event capture. |
| `onAfterCall(...)`          | Handles API call ends for trace event capture. |
| `onSnapshot(...)`           | Receives DOM/accessibility snapshot blobs.     |

The class also maintains file sets to avoid duplicate resource archival and tracks open API calls and groups.

### Snapshotter

- Injects script into the browser that streams snapshot incremental data.
- Captures DOM tree, attributes, styles, ARIA trees, resource bodies.
- Called by `Tracing` during trace start and actions.
- Reset for context reuse to avoid stale data carryover.

---

## 6. Trace Event Example (Partial)

Below is an illustrative snippet of JSON trace events:

```json
{"type":"context-options","version":10,"wallTime":1650000000,"browserName":"chromium", ...}
{"type":"before","method":"goto","callId":"abc123","startTime":1234}
{"type":"resource-snapshot","snapshot":{"request":{"url":"style.css", ...},"response":{"status":200, "content":{}}}}
{"type":"frame-snapshot","snapshot":{...}}
{"type":"aria-snapshot","snapshot":{...}}
{"type":"screenshot","file":"screenshots/abc123-before.png"}
{"type":"after","method":"goto","callId":"abc123","endTime":1240}
```

- Events indicate API calls (before/after), snapshots of frames and resources, and screenshots.
- Resource snapshots embed network request and response metadata plus bodies.
- Events reference disk files (screenshots, resources) by filename for space efficiency.

---

## 7. Summary of Key Source Files

| Module                          | Role                                               | Main Classes / Concepts         |
|--------------------------------|---------------------------------------------------|--------------------------------|
| `trace/recorder/tracing.ts`    | Server-side trace recording controller             | `Tracing`                      |
| `trace/recorder/snapshotter.ts`| Captures DOM and resource snapshots, streams data | `Snapshotter`, `SnapshotterDelegate` |
| `trace/snapshotRenderer.ts`    | Renders snapshot HTML for trace replay             | `SnapshotRenderer`             |
| `trace/snapshotServer.ts`      | HTTP server for serving snapshots for Trace Viewer | Snapshot HTTP serving          |
| `client/tracing.ts`             | Client tracing API wrapping server calls           | Client `Tracing` class         |
| `tests/library/tracing.spec.ts` | Functional tests covering trace capture and events | Trace capture test cases       |

Sources: Various above, including test coverage in `tests/library/tracing.spec.ts` [28-149]()

---

# Summary

Tracing and snapshot capture are critical developer tooling components in Playwright that provide rich diagnostic data by recording detailed browser automation activity. The server-side `Tracing` class coordinates capture of trace events, DOM and accessibility snapshots, screenshots, and network information, with incremental streaming from the browser via injected snapshotter scripts. The test runner leverages this to enable per-test tracing for systematic debugging. The trace events are versioned and structured to enable efficient storage and playback in the Trace Viewer.

This page has detailed the internal recording architecture, data flow, and key entities involved in Playwright's tracing implementation.

---

# Mermaid Diagrams Recap

### 1. Tracing Class Composition and Collaborators

```mermaid
flowchart TD
  Tracing["Tracing class (packages/playwright-core/src/server/trace/recorder/tracing.ts)"]
  Snapshotter["Snapshotter (trace/recorder/snapshotter.ts)"]
  HarTracer["HarTracer (trace/recorder/harTracer.ts)"]
  SerializedFS["SerializedFS (utils/serializedFS.ts)"]
  Page["Page (instrumentation target)"]
  Screencast["ScreencastRecorder"]

  Tracing --> Snapshotter
  Tracing --> HarTracer
  Tracing --> SerializedFS
  Tracing --> Screencast
  Tracing --> Page
```

### 2. Tracing End-to-End Data Flow from Client API to Trace Viewer

```mermaid
flowchart TD
  ClientAPI["BrowserContext.tracing start/stop (client)"]
  TracingServer["Tracing class (server, tracing.ts)"]
  Snapshotter["Snapshotter (snapshotter.ts)"]
  SnapshotStreamer["Injected snapshot streamer (in-browser script)"]
  FileSystem["Trace files (.trace, .network, .zip)"]
  TraceViewer["Trace Viewer UI"]
  SnapshotRenderer["SnapshotRenderer"]
  SnapshotServer["SnapshotServer"]

  ClientAPI --> TracingServer
  TracingServer --> Snapshotter
  Snapshotter --> SnapshotStreamer
  SnapshotStreamer --> Snapshotter
  TracingServer --> FileSystem
  FileSystem --> TraceViewer
  TraceViewer --> SnapshotRenderer
  TraceViewer --> SnapshotServer
```

---

# Sources

- `packages/playwright-core/src/server/trace/recorder/tracing.ts` [16-170]()
- `tests/library/tracing.spec.ts` [28-149]()
- `packages/playwright-core/src/client/tracing.ts` [27-132]()
- `packages/isomorphic/trace/snapshotRenderer.ts`
- `packages/isomorphic/trace/snapshotServer.ts`
- `packages/playwright-core/src/server/instrumentation.ts`

---

# Page: Playwright CLI, Daemon and Dashboard

# Playwright CLI, Daemon and Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/getting-started-cli.md](docs/src/getting-started-cli.md)
- [docs/src/getting-started-mcp.md](docs/src/getting-started-mcp.md)
- [packages/dashboard/src/annotateView.tsx](packages/dashboard/src/annotateView.tsx)
- [packages/dashboard/src/annotationImage.ts](packages/dashboard/src/annotationImage.ts)
- [packages/dashboard/src/annotationZip.ts](packages/dashboard/src/annotationZip.ts)
- [packages/dashboard/src/annotations.css](packages/dashboard/src/annotations.css)
- [packages/dashboard/src/annotations.tsx](packages/dashboard/src/annotations.tsx)
- [packages/dashboard/src/dashboard.css](packages/dashboard/src/dashboard.css)
- [packages/dashboard/src/dashboard.tsx](packages/dashboard/src/dashboard.tsx)
- [packages/dashboard/src/dashboardChannel.ts](packages/dashboard/src/dashboardChannel.ts)
- [packages/dashboard/src/dashboardModel.ts](packages/dashboard/src/dashboardModel.ts)
- [packages/dashboard/src/debuggerPanel.css](packages/dashboard/src/debuggerPanel.css)
- [packages/dashboard/src/debuggerPanel.tsx](packages/dashboard/src/debuggerPanel.tsx)
- [packages/dashboard/src/index.tsx](packages/dashboard/src/index.tsx)
- [packages/dashboard/src/sessionSidebar.css](packages/dashboard/src/sessionSidebar.css)
- [packages/dashboard/src/sessionSidebar.tsx](packages/dashboard/src/sessionSidebar.tsx)
- [packages/isomorphic/rtti.ts](packages/isomorphic/rtti.ts)
- [packages/playwright-core/src/tools/backend/devtools.ts](packages/playwright-core/src/tools/backend/devtools.ts)
- [packages/playwright-core/src/tools/backend/snapshot.ts](packages/playwright-core/src/tools/backend/snapshot.ts)
- [packages/playwright-core/src/tools/backend/webmcp.ts](packages/playwright-core/src/tools/backend/webmcp.ts)
- [packages/playwright-core/src/tools/cli-client/minimist.ts](packages/playwright-core/src/tools/cli-client/minimist.ts)
- [packages/playwright-core/src/tools/cli-client/program.ts](packages/playwright-core/src/tools/cli-client/program.ts)
- [packages/playwright-core/src/tools/cli-client/registry.ts](packages/playwright-core/src/tools/cli-client/registry.ts)
- [packages/playwright-core/src/tools/cli-client/session.ts](packages/playwright-core/src/tools/cli-client/session.ts)
- [packages/playwright-core/src/tools/cli-daemon/commands.ts](packages/playwright-core/src/tools/cli-daemon/commands.ts)
- [packages/playwright-core/src/tools/cli-daemon/daemon.ts](packages/playwright-core/src/tools/cli-daemon/daemon.ts)
- [packages/playwright-core/src/tools/cli-daemon/program.ts](packages/playwright-core/src/tools/cli-daemon/program.ts)
- [packages/playwright-core/src/tools/dashboard/dashboardApp.ts](packages/playwright-core/src/tools/dashboard/dashboardApp.ts)
- [packages/playwright-core/src/tools/dashboard/dashboardController.ts](packages/playwright-core/src/tools/dashboard/dashboardController.ts)
- [packages/playwright-core/src/tools/skills/playwright-cli/SKILL.md](packages/playwright-core/src/tools/skills/playwright-cli/SKILL.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/element-attributes.md](packages/playwright-core/src/tools/skills/playwright-cli/references/element-attributes.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/playwright-tests.md](packages/playwright-core/src/tools/skills/playwright-cli/references/playwright-tests.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/pr-attachments.md](packages/playwright-core/src/tools/skills/playwright-cli/references/pr-attachments.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/request-mocking.md](packages/playwright-core/src/tools/skills/playwright-cli/references/request-mocking.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/video-recording.md](packages/playwright-core/src/tools/skills/playwright-cli/references/video-recording.md)
- [packages/playwright-core/src/tools/skills/playwright-trace/SKILL.md](packages/playwright-core/src/tools/skills/playwright-trace/SKILL.md)
- [packages/playwright-core/src/tools/trace/DEPS.list](packages/playwright-core/src/tools/trace/DEPS.list)
- [packages/playwright-core/src/tools/trace/traceActions.ts](packages/playwright-core/src/tools/trace/traceActions.ts)
- [packages/playwright-core/src/tools/trace/traceAttachments.ts](packages/playwright-core/src/tools/trace/traceAttachments.ts)
- [packages/playwright-core/src/tools/trace/traceCli.ts](packages/playwright-core/src/tools/trace/traceCli.ts)
- [packages/playwright-core/src/tools/trace/traceConsole.ts](packages/playwright-core/src/tools/trace/traceConsole.ts)
- [packages/playwright-core/src/tools/trace/traceErrors.ts](packages/playwright-core/src/tools/trace/traceErrors.ts)
- [packages/playwright-core/src/tools/trace/traceOpen.ts](packages/playwright-core/src/tools/trace/traceOpen.ts)
- [packages/playwright-core/src/tools/trace/traceParser.ts](packages/playwright-core/src/tools/trace/traceParser.ts)
- [packages/playwright-core/src/tools/trace/traceRequests.ts](packages/playwright-core/src/tools/trace/traceRequests.ts)
- [packages/playwright-core/src/tools/trace/traceScreenshot.ts](packages/playwright-core/src/tools/trace/traceScreenshot.ts)
- [packages/playwright-core/src/tools/trace/traceSnapshot.ts](packages/playwright-core/src/tools/trace/traceSnapshot.ts)
- [packages/playwright-core/src/tools/trace/traceUtils.ts](packages/playwright-core/src/tools/trace/traceUtils.ts)
- [packages/playwright/src/agents/DEPS.list](packages/playwright/src/agents/DEPS.list)
- [tests/mcp/annotate.spec.ts](tests/mcp/annotate.spec.ts)
- [tests/mcp/capabilities.spec.ts](tests/mcp/capabilities.spec.ts)
- [tests/mcp/cli-core.spec.ts](tests/mcp/cli-core.spec.ts)
- [tests/mcp/cli-devtools.spec.ts](tests/mcp/cli-devtools.spec.ts)
- [tests/mcp/cli-fixtures.ts](tests/mcp/cli-fixtures.ts)
- [tests/mcp/cli-isolated.spec.ts](tests/mcp/cli-isolated.spec.ts)
- [tests/mcp/cli-json.spec.ts](tests/mcp/cli-json.spec.ts)
- [tests/mcp/cli-keyboard.spec.ts](tests/mcp/cli-keyboard.spec.ts)
- [tests/mcp/cli-killall.spec.ts](tests/mcp/cli-killall.spec.ts)
- [tests/mcp/cli-misc.spec.ts](tests/mcp/cli-misc.spec.ts)
- [tests/mcp/cli-mouse.spec.ts](tests/mcp/cli-mouse.spec.ts)
- [tests/mcp/cli-parsing.spec.ts](tests/mcp/cli-parsing.spec.ts)
- [tests/mcp/cli-session.spec.ts](tests/mcp/cli-session.spec.ts)
- [tests/mcp/cli-webmcp.spec.ts](tests/mcp/cli-webmcp.spec.ts)
- [tests/mcp/dashboard.spec.ts](tests/mcp/dashboard.spec.ts)
- [tests/mcp/devtools.spec.ts](tests/mcp/devtools.spec.ts)
- [tests/mcp/init-agents.spec.ts](tests/mcp/init-agents.spec.ts)
- [tests/mcp/network.spec.ts](tests/mcp/network.spec.ts)
- [tests/mcp/trace-cli-fixtures.ts](tests/mcp/trace-cli-fixtures.ts)
- [tests/mcp/trace-cli.spec.ts](tests/mcp/trace-cli.spec.ts)
- [tests/mcp/webmcp.spec.ts](tests/mcp/webmcp.spec.ts)

</details>



This page provides an in-depth technical overview of the agent-oriented Playwright CLI system implemented in `@playwright/cli`. It describes the internal design and interaction of the Playwright CLI client (`cli-client`), the CLI daemon server (`cli-daemon`) responsible for session management, terminal output formatting, the trace CLI for trace analysis, and the web-based browser session Dashboard application. This agent-oriented CLI system enables concise, token-efficient browser automation and inspection workflows ideal for coding agents and power users.

---

## Overview

The Playwright CLI and its daemon and dashboard form a multi-component system that provides:

- **A command-line client program** (`cli-client/program.ts`): This is the main CLI entrypoint exposing a rich command registry to open browsers, navigate pages, run interactions, list sessions, and more. It parses arguments, manages user sessions, and communicates with the daemon.

- **A daemon server** (`cli-daemon/program.ts` and `cli-daemon/daemon.ts`): Long-running background process that manages browser lifecycle, session state, and multiplexes commands. It hosts browser sessions, manages lifetimes (e.g., idle timeouts), and runs tools on behalf of clients.

- **Terminal output formatting** with JSON or rich text (`cli-client/output.ts`) and command validation using JSON schemas (`cli-daemon/commands.ts`).

- **A trace command-line interface** that aids in browser action trace analysis (covered in other pages, closely related).

- **Dashboard web application** (`dashboard/` packages and `dashboardApp.ts`, `dashboardController.ts`): A React-based live web UI providing interactive inspection and control of active browser sessions exposed by the daemon. It uses a WebSocket connection to the daemon to display tabs, pages, snapshots, network requests, console, debugger UI, annotations, and user interactions.

---

## 1. Playwright CLI Client (`cli-client`)

The Playwright CLI client program provides the user-facing command-line interface.

### 1.1 CLI Program Entry (`packages/playwright-core/src/tools/cli-client/program.ts`)

The main async function `program` is the CLI entrypoint. It:

- Parses command-line arguments using a custom `minimist` variant that supports both boolean and string options.

- Supports global flags such as `--json` for JSON output, `--raw` for raw output, `--session` to select session, and special commands like `open`, `list`, `close`, `attach`, `delete-data`, and `kill-all`.

- Loads a static help manifest (`help.json`) containing all command metadata.

- Normalizes aliases (e.g. `-s` to `--session`).

- Loads a session `Registry` from disk that tracks active daemon sessions and configurations.

- Resolves the session name to a canonical form.

- Validates commands and flags against the manifest.

- For commands which act on sessions (like `open` or `attach`), invokes `startSession` to ensure the daemon is running and connected; otherwise operates standalone.

- Routes commands to appropriate handlers:

  - `list` queries all active sessions and prints to terminal or JSON.

  - `open` spawns or connects to a daemon, then sends a tool command to open a browser or page.

  - `close`, `close-all`, `delete-data`, `kill-all` manage browser lifecycle and daemon management.

  - `attach` connects to existing browser endpoints (CDP, extension).

- Outputs are either pretty-printed text or structured JSON via the corresponding `Output` classes.

This component acts as a stateless CLI front end that manages user command input, validates and routes commands, session resolution, daemon connection, and output formatting.

### 1.2 Command Registry and Validation (`packages/playwright-core/src/tools/cli-daemon/commands.ts`)

- Defines all CLI commands using `zod` schemas for argument and option validation.

- Declares commands such as `open`, `attach`, `close`, `goto`, `press`, `mousedown`, `mouseup`, `mousemove`, `tab-new`, `tab-close`, `cookie-set`, `state-save`, and many more.

- Each command specifies its name, description, argument types, option flags, and which "tool" it uses in the backend.

- This typed registry is the authoritative source for valid commands, used by both CLI client and daemon for consistent validation and dispatch.

- Command arguments are strictly typed, for example:

```ts
const open = declareCommand({
  name: 'open',
  description: 'Open the browser',
  category: 'core',
  args: z.object({
    url: z.string().optional().describe('The URL to navigate to'),
  }),
  options: z.object({
    browser: z.string().optional(),
    config: z.string().optional(),
    device: z.string().optional(),
    headed: z.boolean().optional(),
    ['idle-timeout']: numberArg.optional(),
    mobile: z.boolean().optional(),
    persistent: z.boolean().optional(),
    profile: z.string().optional(),
  }),
  toolName: '',
  toolParams: () => ({}),
});
```

### 1.3 Session Handling and Registry (`cli-client/registry.ts` and `cli-client/session.ts`)

- The `Registry` is a persistent JSON storage managing daemon session metadata, binding names, socket paths, and configuration states.

- Provides functions to list entries, add new sessions, load individual entries, and clean up stale sessions.

- The `Session` class abstracts lifecycle management of daemon sessions: launching the daemon process, connecting sockets, stopping, and deleting user data directories.

- Sessions support both ephemeral and persistent contexts, including user data profile directories.

### 1.4 Terminal Output Formatting (`cli-client/output.ts`)

- `TextOutput` formats command responses into readable terminal output with user-friendly messages.

- `JsonOutput` emits structured JSON result objects for consumption by external tooling or agents.

- Both output formats support session listing, browser tab listings, command success/failure responses, and snapshot summaries.

- Error and validation feedback is formatted consistently.

### 1.5 Natural Language to CLI Command Mapping Example

```mermaid
flowchart LR
  A["User CLI Input: `playwright-cli open https://example.com`"] --> B["cli-client/program.ts: parse & validate command"]
  B --> C["Command 'open' found in help.json command registry"]
  C --> D["Registry.load(): load or create session entry"]
  D --> E["startSession(): spawn/connect to cli-daemon for session"]
  E --> F["Run browser open tool inside daemon session"]
  F --> G["Output formatted in TextOutput or JsonOutput"]
  G --> H["User sees terminal output or JSON"]
```

Sources:  
- `packages/playwright-core/src/tools/cli-client/program.ts:1-192`  
- `packages/playwright-core/src/tools/cli-daemon/commands.ts:1-194`  
- `packages/playwright-core/src/tools/cli-client/registry.ts` (implicit)  
- `packages/playwright-core/src/tools/cli-client/output.ts` (implicit)  

---

## 2. CLI Daemon: Long-Running Browser Session Manager

### 2.1 Daemon Entrypoint and Session Lifecycle (`packages/playwright-core/src/tools/cli-daemon/program.ts`)

- Implements a `commander`-based CLI for the daemon process.

- Accepts options such as session name, browser selection, headed mode, device or mobile emulation, extension mode, CDP or endpoint attachment, persistent profile usage, idle timeout, and initialization flags.

- On launch, loads MCP-compatible CLI config (`resolveCLIConfigForCLI`) based on session.

- Creates or attaches browser using `createBrowserWithInfo`, factoring user options and config.

- Starts an IPC daemon server (`startCliDaemonServer`) listening on socket or named pipe to serve CLI commands from clients.

- Sets up an idle timeout watchdog to shutdown headless sessions with inactivity.

- Supports installing skills or initializing workspace for agent workflows.

### 2.2 Daemon Server (`cli-daemon/daemon.ts`)

- The daemon server accepts local IPC client socket connections from CLI client processes.

- Handles multiplexed sessions and commands routed through the socket.

- Dispatches validated commands to MCP browser control tools.

- Manages browser lifecycle: launching, contexts, idle cleanup.

- Supports session shutdown, resource cleanup, and stop requests.

- Uses event handlers and async command dispatch model for concurrency.

### 2.3 Session Management and Cleanup

- Tracks session metadata in the `Registry`.

- Idle timeouts cause automatic shutdown if the session is headless and idle (default one hour).

- Supports explicit deletion of user data directories (`delete-data` command).

- Detects socket directory disappearance and exits gracefully.

- Daemon exits cleanly on browser context close or all clients disconnected.

### 2.4 Daemon Command Dispatch Model

```mermaid
flowchart LR
  A["cli-daemon/program.ts: parse options & config"] --> B["createBrowserWithInfo: launch/connect browser"]
  B --> C["startCliDaemonServer: start IPC daemon server"]
  C --> D["Listening on Unix socket or named pipe"]
  D --> E["cli-client connects & sends CLI command"]
  E --> F["Daemon parses & validates command schema"]
  F --> G["Dispatch to MCP tool backend for browser automation"]
  G --> H["Execute browser automation command"]
  H --> I["Return results and updates via IPC"]
  I --> E
```

Sources:  
- `packages/playwright-core/src/tools/cli-daemon/program.ts:1-79`  
- `packages/playwright-core/src/tools/cli-daemon/daemon.ts` (referenced)  

---

## 3. Trace CLI

The trace command-line interface is a Playwright tool for analyzing browser action trace files created by Playwright runs.

- Supports inspecting, querying, filtering trace files via CLI.

- Extracts snapshots, network logs, and timeline events.

- Implements output formatting adaptable to JSON or terminal.

- Integrates naturally with the cli-client system for trace debugging.

- Full trace CLI details covered in [5.3 Trace Viewer](5.3) page.

---

## 4. Browser Session Dashboard Web Application

### 4.1 Overview (`packages/playwright-core/src/tools/dashboard/`)

The Dashboard is a live, interactive web UI connecting to the Playwright daemon, visualizing active browser sessions, tabs, pages, network requests, console logs, debugger states, and user-triggered annotations.

It supports:

- Listing all active browser sessions grouped by workspace directories.

- Per-session tabs representing browser contexts and pages.

- Real-time screenshots and DOM snapshots of selected pages.

- Navigation controls: back, forward, reload.

- Keyboard and mouse input forwarding.

- Debugger interface for breakpoints, stepping, and call stacks.

- User annotation capabilities with feedback collection.

- Running multiple dashboards connected concurrently to one daemon.

### 4.2 Dashboard Server (`packages/playwright-core/src/tools/dashboard/dashboardApp.ts`)

- Creates an HTTP(S) server that serves the static dashboard UI assets or embeds a Vite development server when running in watch mode.

- Hosts WebSocket connections that instantiate `DashboardConnection` instances to communicate session and tab state and receive user commands.

- Provides REST endpoints with redirection to the standard dashboard index.

- Supports dashboard-level commands: revealing pages/sessions, triggering annotation mode, and clean shutdown.

- Manages multiple concurrent WebSocket clients.

### 4.3 Dashboard Connection Controller (`packages/playwright-core/src/tools/dashboard/dashboardController.ts`)

- Implements the WebSocket message transport handling for dashboard client sessions.

- Subscribes to `SessionProvider` events that broadcast session and tab changes.

- Creates and manages MCP `ContextDebugger` instances per browser context for debugger control.

- Tracks the active "attached page" for live user input and image streaming.

- Responds to UI commands such as:

  - Tab selection, creation, closure.

  - Browser session closure.

  - Navigation commands (`goto`, `back`, `forward`, `reload`).

  - Input commands: mouse and keyboard events.

  - Debugger control: resume, step, pause.

  - Annotation submission and feedback.

- Manages recording streams and cleans up resources on disconnect.

### 4.4 React Dashboard UI (`packages/dashboard/src/dashboard.tsx`)

- Implements the main React UI components for the Dashboard.

- Renders session and workspace lists, tab bars, page previews with screenshots and annotations.

- Provides UI for navigation buttons, keyboard/mouse interaction, recording controls, and annotation overlays.

- Manages viewport resizing and aspect ratio preservation.

- Supports interactive mode to forward user input live, and annotate mode with visual callouts.

- Provides functions to convert client coordinates to page viewport coordinates.

- Integrates with browser APIs like save file picker for exporting recordings.

### 4.5 Data Flow Summary

```mermaid
flowchart LR
  A["Playwright CLI Client"] -->|IPC over socket| B["CLI Daemon Socket Server"]
  B -->|Controls browser instances/session| C["Browser & MCP Tools"]
  B -->|Sends session/tab state updates| D["Dashboard Server (HttpServer + WebSocket)"]
  D -->|WebSocket connection| E["Dashboard Web App (React)"]
  E -->|User interaction commands| D
  D -->|Dispatch commands| B/MCP tools
```

### 4.6 Session Provider Integration

- `DashboardConnection` implements a bridge between WebSocket clients and the underlying session model via the `SessionProvider` interface.

- Supports instant UI reflection of browser session changes, tab updates, and page navigations.

- The daemon manages session lifecycle; the dashboard displays live state and issues commands.

Sources:  
- `packages/playwright-core/src/tools/dashboard/dashboardApp.ts:1-171`  
- `packages/playwright-core/src/tools/dashboard/dashboardController.ts:1-187`  
- `packages/dashboard/src/dashboard.tsx:1-188`  
- `tests/mcp/cli-fixtures.ts:1-168`  
- `tests/mcp/dashboard.spec.ts:1-168`  

---

## 5. Interaction Between Components: Natural Language to Code Entity Mapping

### 5.1 Mapping Agent Input Through CLI and Daemon to Browser Backend

```mermaid
flowchart TB
  NL["Natural Language: \"Open a browser and navigate to example.com\""] --> CLI["@playwright/cli: cli-client/program.ts"]
  CLI --> CMD_REG["Command Registry: cli-daemon/commands.ts defines 'open' command"]
  CLI --> REG["Session Registry: cli-client/registry.ts resolves session name"]
  CLI --> DAEMON_CONN["Start/connect to daemon: cli-client/session.ts & cli-daemon/program.ts"]
  DAEMON_CONN --> DAEMON_SRV["Daemon IPC Server: cli-daemon/daemon.ts"]
  DAEMON_SRV --> MCP_TOOLS["MCP Tools: browser_navigate, browser_open, etc."]
  MCP_TOOLS --> BROWSER["Browser Automation Layer"]
```

### 5.2 Dashboard and Session Interaction

```mermaid
flowchart TB
  DASHBOARD_UI["Dashboard React UI (dashboard.tsx)"] --> WS_CONN["WebSocket connection"]
  WS_CONN --> DASHBOARD_CONN["DashboardConnection (dashboardController.ts)"]
  DASHBOARD_CONN --> SESSION_PROVIDER["SessionProvider Interface"]
  SESSION_PROVIDER --> DAEMON["Playwright Daemon managing browser sessions"]
  DASHBOARD_CONN --> MCP_TOOLS["MCP Debugger Tools & Browser Control"]
```

---

## Summary

The Playwright CLI and its associated daemon and dashboard provide an integrated system designed for scalable, session-oriented browser automation and inspection:

- The **CLI client** (`cli-client`) offers a rich, schema-validated command set, manages user sessions, and connects to daemon instances.

- The **daemon** (`cli-daemon`) is a long-lived server managing browser lifecycle, multiplexing client commands, and executing automation.

- The **Dashboard web app** delivers a live view of browser sessions and exposes UI-driven interaction, debugging, and annotation functionality.

- The trace CLI component integrates with this system for advanced trace analysis.

This modular architecture supports use cases from manual user debugging to agent-driven automation with fine-grained control and observability, enabling efficient development, testing, and automated control of browsers using Playwright at scale.

---

# References

- `packages/playwright-core/src/tools/cli-client/program.ts:1-192`  
- `packages/playwright-core/src/tools/cli-daemon/commands.ts:1-194`  
- `packages/playwright-core/src/tools/cli-daemon/program.ts:1-79`  
- `packages/playwright-core/src/tools/dashboard/dashboardApp.ts:1-171`  
- `packages/playwright-core/src/tools/dashboard/dashboardController.ts:1-187`  
- `packages/dashboard/src/dashboard.tsx:1-188`  
- `tests/mcp/cli-fixtures.ts:1-168`  
- `tests/mcp/dashboard.spec.ts:1-168`

---

# Page: Shared Web UI Components

# Shared Web UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/html-reporter/bundle.ts](packages/html-reporter/bundle.ts)
- [packages/html-reporter/src/colors.css](packages/html-reporter/src/colors.css)
- [packages/html-reporter/src/index.tsx](packages/html-reporter/src/index.tsx)
- [packages/html-reporter/src/labels.css](packages/html-reporter/src/labels.css)
- [packages/html-reporter/src/tabbedPane.css](packages/html-reporter/src/tabbedPane.css)
- [packages/html-reporter/src/tabbedPane.tsx](packages/html-reporter/src/tabbedPane.tsx)
- [packages/recorder/src/recorder.css](packages/recorder/src/recorder.css)
- [packages/trace-viewer/bundle.ts](packages/trace-viewer/bundle.ts)
- [packages/trace-viewer/src/ui/DEPS.list](packages/trace-viewer/src/ui/DEPS.list)
- [packages/trace-viewer/src/ui/networkFilters.tsx](packages/trace-viewer/src/ui/networkFilters.tsx)
- [packages/trace-viewer/src/ui/workbench.css](packages/trace-viewer/src/ui/workbench.css)
- [packages/web/src/assets/playwright-logo.svg](packages/web/src/assets/playwright-logo.svg)
- [packages/web/src/common.css](packages/web/src/common.css)
- [packages/web/src/components/codeMirrorModule.tsx](packages/web/src/components/codeMirrorModule.tsx)
- [packages/web/src/components/codeMirrorWrapper.css](packages/web/src/components/codeMirrorWrapper.css)
- [packages/web/src/components/codeMirrorWrapper.tsx](packages/web/src/components/codeMirrorWrapper.tsx)
- [packages/web/src/components/splitView.tsx](packages/web/src/components/splitView.tsx)
- [packages/web/src/components/tabbedPane.css](packages/web/src/components/tabbedPane.css)
- [packages/web/src/components/tabbedPane.tsx](packages/web/src/components/tabbedPane.tsx)
- [packages/web/src/components/toolbar.css](packages/web/src/components/toolbar.css)
- [packages/web/src/components/toolbarButton.css](packages/web/src/components/toolbarButton.css)
- [packages/web/src/components/toolbarButton.tsx](packages/web/src/components/toolbarButton.tsx)
- [packages/web/src/theme.ts](packages/web/src/theme.ts)
- [packages/web/src/uiUtils.ts](packages/web/src/uiUtils.ts)
- [tests/library/inspector/cli-codegen-aria.spec.ts](tests/library/inspector/cli-codegen-aria.spec.ts)
- [tests/library/inspector/cli-codegen-pick-locator.spec.ts](tests/library/inspector/cli-codegen-pick-locator.spec.ts)

</details>



This page documents the shared React component library located in the `packages/web` package, which provides reusable web UI components utilized by key Playwright developer tools, including the Trace Viewer, UI Mode, Recorder, Dashboard, and HTML Reporter. The library includes components such as `TreeView`, `ListView`, `TabbedPane`, `SplitView`, wrappers around `CodeMirror` and `xterm` terminals, as well as theming utilities and ANSI to HTML converters (`ansi2html`). These shared components ensure consistent UI behavior and appearance across multiple Playwright user interfaces and enable rich interactive experiences.

---

## Overview and Purpose

The shared web UI component library (`packages/web`) consolidates common user interface elements as React components that can be composed and extended by higher-level tools. This approach promotes maintainability, reduces code duplication, and enforces a unified look and feel across different parts of Playwright’s developer toolset. The components cover a range of interaction patterns, including:

- Hierarchical and list views (`TreeView`, `ListView`)
- Tab panels (`TabbedPane`)
- Resizable split views (`SplitView`)
- Rich code editors and viewers (`CodeMirrorWrapper`) with syntax highlighting and error annotation
- Terminal emulation (`XtermWrapper`) for command line interfaces
- Theming support compatible with Visual Studio Code themes
- Parsing and rendering terminal ANSI escape codes as HTML (`ansi2html`)

These components also integrate with Playwright-specific data flows and abstractions, such as trace models and language-specific code generators.

---

## Component Library Architecture

The component library provides React Functional Components structured for flexible use with hooks, external data sources, and customizable rendering strategies. Many components support theming responsive to VSCode-like UI themes by consuming theme events from `../theme`.

The following diagram shows how the main shared UI components relate to Playwright developer tools:

```mermaid
graph LR
  UI_Mode["UI Mode"]
  Trace_Viewer["Trace Viewer"]
  Recorder["Recorder"]
  Dashboard["Dashboard"]
  HTML_Reporter["HTML Reporter"]

  TreeView["TreeView"]
  ListView["ListView"]
  TabbedPane["TabbedPane"]
  SplitView["SplitView"]
  CodeMirrorWrapper["CodeMirrorWrapper"]
  XtermWrapper["XtermWrapper"]
  Theme["Theming & ansi2html"]

  UI_Mode -->|uses| TreeView
  UI_Mode -->|uses| ListView
  UI_Mode -->|uses| TabbedPane
  UI_Mode -->|uses| SplitView
  UI_Mode -->|uses| CodeMirrorWrapper
  UI_Mode -->|uses| XtermWrapper
  UI_Mode -->|uses| Theme

  Trace_Viewer -->|uses| TreeView
  Trace_Viewer -->|uses| ListView
  Trace_Viewer -->|uses| TabbedPane
  Trace_Viewer -->|uses| SplitView
  Trace_Viewer -->|uses| CodeMirrorWrapper
  Trace_Viewer -->|uses| Theme

  Recorder -->|uses| TreeView
  Recorder -->|uses| ListView
  Recorder -->|uses| TabbedPane
  Recorder -->|uses| SplitView
  Recorder -->|uses| CodeMirrorWrapper
  Recorder -->|uses| Theme

  Dashboard -->|uses| TreeView
  Dashboard -->|uses| ListView
  Dashboard -->|uses| TabbedPane
  Dashboard -->|uses| SplitView
  Dashboard -->|uses| Theme

  HTML_Reporter -->|uses| TabbedPane
  HTML_Reporter -->|uses| CodeMirrorWrapper
  HTML_Reporter -->|uses| Theme
```

Sources: `packages/web/src/components/tabbedPane.tsx`, `packages/web/src/components/codeMirrorWrapper.tsx`, `packages/web/src/components/xtermWrapper.tsx`, and usage references in `packages/trace-viewer/src/ui/networkResourceDetails.tsx` and others.

---

## Core UI Components

### 1. TreeView and ListView

These components provide generic hierarchical (`TreeView`) and flat (`ListView`) listing UIs with support for selection, expansion, and custom rendering. They are utilized to visualize structured information such as test hierarchies, trace events, and file listings.

- **ListView** implements virtualized rendering optimized for large data sets.
- **TreeView** extends ListView with tree-specific behaviors like node expansion and keyboard navigation.

These components accept:
- An array or tree of data items.
- Configuration callbacks for selection and rendering.

Their internal state management includes:
- Maintaining expanded nodes state.
- Supporting keyboard interaction and focus management.

Sources: Refer to `packages/trace-viewer/src/ui/networkTab.tsx` for `ListView` usage, and various imports from `@web/components/listView`.

---

### 2. TabbedPane

The `TabbedPane` component provides a reusable tab view UI with optional left and right toolbars and supports two modes:

- **Default mode**: Renders tabs as buttons for desktop-like tab switching.
- **Select mode**: Renders a `<select>` dropdown for constrained UI scenarios.

**Key Properties:**

- `tabs`: Array of tab models specifying `id`, `title`, optional `count`, `errorCount`, and content renderers/components.
- `selectedTab` & `setSelectedTab`: Controlled tab selection state.
- `leftToolbar` & `rightToolbar`: Optional toolbar items rendered on either side.
- `mode`: UI mode choice (`default` or `select`).

**Implementation Details:**

- Uses React hooks and `useId()` for accessibility attributes.
- Renders tab buttons with ARIA roles for tablists and tab panels.
- Supports error badges and counters on tabs displayed as small labels.
- Wrapping design with CSS module `tabbedPane.css` for consistent styling.

The component is leveraged by network panels, inspectors, and detail viewers to organize complex UI content with multiple tabs.

Sources: `packages/web/src/components/tabbedPane.tsx:1-117`.

---

### 3. SplitView

`SplitView` allows creation of panes separated by draggable dividers, supporting both horizontal and vertical splits.

**Features:**

- Configurable orientation (`horizontal` or `vertical`).
- Adjustable sidebar size persisted in settings storage.
- Resizable panes with mouse interaction using grab-and-drag.
- Enforces minimum sidebar size constraints.

This component is foundational for layouts such as sidebars with detail panels or code viewers.

Sources: `packages/web/src/components/splitView.tsx:1-105`.

---

### 4. CodeMirrorWrapper

`CodeMirrorWrapper` is a React wrapper around the CodeMirror code editor providing a rich-text editing experience optimized for Playwright use cases including log viewing, code snippets, and snapshot inspections.

**Implementation details:**

- Dynamically lazy-loads the `CodeMirror` module asynchronously.
- Supports several syntax highlighters (JavaScript, Python, Java, C#, JSONL, HTML, CSS, Markdown, YAML).
- Uses MIME types or language hints to select the editor mode, with a fallback plain text mode.
- Supports line highlighting state with types `'running'`, `'paused'`, `'error'`, and `'subtle-error'`.
- Adds error underline markers and inline error widgets with ANSI color support via `ansi2html`.
- Manages editor size adaptively using the custom `useMeasure` hook that tracks container dimensions.
- Provides options for line numbers, line wrap, read-only mode, placeholder text, and auto-focus.
- Implements fine-grained React effect hooks to synchronize prop changes with the underlying CodeMirror editor instance.
- Automatically reveals a specified line number on render.
- Emits change events to external handlers when user edits occur (if not read-only).

**Data Flow:**

- Receives code content and highlight metadata via props.
- Creates or reconfigures CodeMirror editor instance when relevant props or container size change.
- Applies decorations and widgets based on line highlight props.
- Reactively updates editor content and layout on prop or container size changes.
- Integrates with globally managed themes for editor styling consistent with VSCode.

This component is widely used in Trace Viewer, Recorder, and HTML Reporter for viewing source code, network payloads, and inspection outputs with syntax and error annotations.

Sources: `packages/web/src/components/codeMirrorWrapper.tsx:1-193`.

---

### 5. XtermWrapper

`XtermWrapper` embeds and manages an `xterm.js` terminal emulator instance inside React components, facilitating terminal output display in developer tools.

**Key Features:**

- Lazily loads the `xterm.js` and `FitAddon` modules asynchronously on mount.
- Configures terminal options to use VSCode-compatible font, theme colors, and cursor style.
- Uses `FitAddon` to automatically resize the terminal to fit its container on window resize or container size changes.
- Maintains an internal text buffer that can be fed to the terminal instance for output rendering.
- Supports theme switching between VSCode dark and light themes, updating terminal colors dynamically.
- React refs hold the terminal and addon instances.
- Handles container measurement using `useMeasure` hook to trigger fits.
- Exposes methods to write text, clear terminal, and dispose terminal instance on unmount.

This component is primarily used in Console or CLI-oriented UIs in Recorder, Dashboard, and Trace Viewer to display interactive terminal output and handle command line interaction.

Sources: `packages/web/src/components/xtermWrapper.tsx:1-153`.

---

### 6. Theming and ansi2html

The shared UI supports Visual Studio Code-compatible theming conventions that dynamically update colors and styles based on light and dark themes.

- The *theming system* makes use of CSS variables (e.g., `--vscode-foreground`, `--vscode-panel-background`) defined globally in style sheets (`common.css`) and updated at runtime through `applyTheme()` in entry points.
- Components listen for theme changes and adapt styles accordingly.
- The `ansi2html` utility converts ANSI terminal escape codes embedded in logs or error messages into HTML spans with color classes that render terminal colors faithfully in web UI.

This blend of theming and ANSI processing provides consistent terminal and editor experiences across all Playwright developer UI components.

Sources: `packages/web/src/theme.ts`, `packages/web/src/components/codeMirrorWrapper.tsx` (line handling `ansi2html`), and `packages/web/src/common.css`.

---

## Example Data Flow: Network Resource Details UI

The `NetworkResourceDetails` React component (from Trace Viewer) demonstrates how multiple shared components work together:

- Manages selected tab state and asynchronous fetching of request/response bodies.
- Uses `TabbedPane` to switch between "Headers", "Payload", and "Response" views.
- Displays payload and source code using `CodeMirrorWrapper` with syntax highlighting and pretty-printing controls.
- Toolbar buttons leverage the shared `ToolbarButton` component.
- Supports copy-to-clipboard functionality for network requests using code generators (Playwright, cURL, Fetch).
- CSS styling for network details across these components is imported from shared styles.

This example illustrates the integration of `TabbedPane`, `CodeMirrorWrapper`, and other UI components shared across Playwright tools.

Sources: `packages/trace-viewer/src/ui/networkResourceDetails.tsx:1-168`.

---

## Integration with Developer Tools

The shared components form a common foundation enabling rapid development and consistent user experience for:

- **Trace Viewer** — rich trace inspection with network tabs, source code viewers, and terminal logs.
- **UI Mode** — test development UI featuring lists, trees, tabs and split views.
- **Recorder** — interactive record/playback UI with code generation and highlighting.
- **Dashboard** — overview UI with navigation trees and tabbed panels.
- **HTML Reporter** — detailed report viewer using code views and tabbed navigation.

The React components are designed with extensibility to support tool-specific behaviors while sharing logic, styles, and accessibility features.

---

## Summary Table of Key Shared Components

| Component           | Purpose                                               | Notable Features                                       | Major Usage Tools                  |
|---------------------|-------------------------------------------------------|--------------------------------------------------------|-----------------------------------|
| `TreeView`          | Hierarchical tree lists                               | Node expansion, keyboard navigation                    | Trace Viewer, UI Mode, Recorder   |
| `ListView`          | Virtualized list of items                             | Efficient rendering, selection                         | Trace Viewer, UI Mode             |
| `TabbedPane`        | Tabbed interface panels                               | Button and select dropdown modes                        | Trace Viewer, Recorder, Reporter  |
| `SplitView`         | Resizable split panels                                | Vertical/horizontal, persistent sizes                   | Trace Viewer, Recorder, Dashboard |
| `CodeMirrorWrapper` | Rich code editor/viewer                               | Syntax highlighting, error widgets, line decorations    | Trace Viewer, Recorder, Reporter  |
| `XtermWrapper`      | Terminal emulation                                    | Themed terminal UI, automatic fitting                   | Recorder, Dashboard, Trace Viewer |
| `ansi2html`         | ANSI codes to HTML color rendering                    | Converts terminal ANSI styles to HTML                   | CodeMirrorWrapper error popup     |
| Theming system      | VSCode-compatible light/dark theme management        | Theme event listener hooks, CSS variable support        | All sharing components            |

---

## Conclusion

The `packages/web` shared React component library is a critical infrastructure layer for Playwright’s frontend developer tools. By abstracting common UI patterns like trees, lists, tabs, code editors, and terminals into reusable components with theming and performance optimizations, it enables consistent, maintainable, and extensible user interfaces across multiple applications including Trace Viewer, UI Mode, Recorder, Dashboard, and the HTML Reporter.

---

# Appendix: Diagram Bridging Natural Language UI Concepts to Code Entities

```mermaid
graph TD
  subgraph NaturalLanguageSpace
    UI["User Interface"]
    TabbedInterface["Tabbed Interface (Tabs)"]
    CodeEditor["Code Editor"]
    TerminalUI["Terminal UI"]
    ListDisplay["List/Tree Display"]
  end

  subgraph CodeEntitySpace
    TabbedPane["TabbedPane (web/src/components/tabbedPane.tsx)"]
    CodeMirrorWrapper["CodeMirrorWrapper (web/src/components/codeMirrorWrapper.tsx)"]
    XtermWrapper["XtermWrapper (web/src/components/xtermWrapper.tsx)"]
    TreeView["TreeView / ListView (web/src/components/listView.tsx)"]
  end

  UI --> TabbedInterface
  UI --> CodeEditor
  UI --> TerminalUI
  UI --> ListDisplay

  TabbedInterface --> TabbedPane
  CodeEditor --> CodeMirrorWrapper
  TerminalUI --> XtermWrapper
  ListDisplay --> TreeView
```

---

# Appendix: Data Flow Example for `CodeMirrorWrapper`

```mermaid
flowchart LR
  TextProp["Prop: text"] --> CodeMirrorWrapper["CodeMirrorWrapper Component"]
  HighlightProp["Prop: highlight[]"] --> CodeMirrorWrapper
  CodeMirrorWrapper --> CodeMirrorInstance["CodeMirror Editor Instance"]
  CodeMirrorWrapper --> ErrorWidgets["Error Widgets & Markers"]
  ThemeChange["Theme Change Event"] --> CodeMirrorWrapper
  ContainerResize["Container Resize Event"] --> CodeMirrorWrapper
  UserEdit["User text edit"] --> CodeMirrorWrapper
  CodeMirrorWrapper --> OnChangeCallback["onChange Callback"]
```

---

Sources:

- `packages/web/src/components/tabbedPane.tsx:1-117`  
- `packages/web/src/components/codeMirrorWrapper.tsx:1-193`  
- `packages/web/src/components/xtermWrapper.tsx:1-153`  
- `packages/trace-viewer/src/ui/networkResourceDetails.tsx:1-168`  
- `packages/web/src/uiUtils.ts:1-207`  
- `packages/web/src/components/toolbarButton.tsx:1-79`  
- `packages/web/src/common.css:1-204`

---

# Page: Reporting System

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/test-api/class-testinfo.md](docs/src/test-api/class-testinfo.md)
- [docs/src/test-reporter-api/class-reporter.md](docs/src/test-reporter-api/class-reporter.md)
- [docs/src/test-reporter-api/class-suite.md](docs/src/test-reporter-api/class-suite.md)
- [docs/src/test-reporter-api/class-testcase.md](docs/src/test-reporter-api/class-testcase.md)
- [docs/src/test-reporter-api/class-testresult.md](docs/src/test-reporter-api/class-testresult.md)
- [docs/src/test-reporter-api/class-teststep.md](docs/src/test-reporter-api/class-teststep.md)
- [packages/playwright/src/common/test.ts](packages/playwright/src/common/test.ts)
- [packages/playwright/src/reporters/internalReporter.ts](packages/playwright/src/reporters/internalReporter.ts)
- [packages/playwright/src/reporters/json.ts](packages/playwright/src/reporters/json.ts)
- [packages/playwright/src/reporters/multiplexer.ts](packages/playwright/src/reporters/multiplexer.ts)
- [packages/playwright/src/reporters/reporterV2.ts](packages/playwright/src/reporters/reporterV2.ts)
- [packages/playwright/types/testReporter.d.ts](packages/playwright/types/testReporter.d.ts)
- [tests/playwright-test/reporter-json.spec.ts](tests/playwright-test/reporter-json.spec.ts)
- [utils/generate_types/overrides-testReporter.d.ts](utils/generate_types/overrides-testReporter.d.ts)

</details>



This page describes Playwright's reporting infrastructure, presenting the core `ReporterV2` interface that defines the reporting contract, the `Multiplexer` that fans out events to multiple reporters, and the key reporter subsystems. We offer a high-level overview of the main reporter types including built-in terminal/file reporters, the HTML reporter application, and the blob report system for aggregating distributed test run results.

For detailed documentation, consult the corresponding child pages:

- [HTML Reporter](#6.1) — Explains the `HtmlReporter` backend, `HtmlBuilder`, report HTTP server, and the React-based interactive UI.
- [Built-in Reporters](#6.2) — Covers terminal and file reporters like `TerminalReporter`, `ListReporter`, `LineReporter`, `DotReporter`, `JSONReporter`, `JUnitReporter`, and `GitHubReporter`.
- [Blob Reporter and Report Merging](#6.3) — Details the `BlobReporter`, `TeleReporterEmitter`, `TeleReporterReceiver`, and the `createMergedReport` function for consolidating shard results.

---

## ReporterV2 Interface

At the heart of Playwright's reporting system is the `ReporterV2` interface, which defines a lifecycle of reporting callbacks invoked by the test runner to deliver information about test discovery, execution, and completion.

This interface (defined in [packages/playwright/src/reporters/reporterV2.ts]()) includes the following optional methods:

| Method                                   | Description                                                                                                        |
|------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| `version()`                              | Returns the string `'v2'` denoting the reporter API version.                                                      |
| `onConfigure(config: FullConfig)`       | Called before tests start running, delivering the fully resolved test configuration.                               |
| `onBegin(suite: Suite)`                  | Called once when all test suites and tests are discovered, providing the root `Suite`.                            |
| `onTestBegin(test: TestCase, result: TestResult)` | Called at the start of a test attempt, with an initially empty `TestResult`.                                      |
| `onStepBegin(test, result, step)` and `onStepEnd(test, result, step)` | Called around each individual test step execution, for detailed reporting progress.                   |
| `onStdOut(chunk, test?, result?)` and `onStdErr(chunk, test?, result?)` | Called to stream stdout/stderr output from test execution.                                           |
| `onError(error: TestError, workerInfo?)`| Reports global errors encountered outside normal test execution.                                                 |
| `onTestEnd(test: TestCase, result: TestResult)` | Signifies a test attempt completion with a populated `TestResult`.                                               |
| `onEnd(result: FullResult)`              | Called once after all tests ran or the run was interrupted, providing a summary result.                           |
| `onExit()`                              | Called immediately before the test runner exits, after `onEnd`.                                                  |
| `printsToStdio()`                       | Returns a boolean indicating whether the reporter writes output to the terminal (affects output suppression).     |

Additional methods such as `onReportConfigure(params)` and `onReportEnd(params)` are used during report merging scenarios involving blob report aggregation.

Custom reporters implement this interface to handle test events and generate output in user-desired formats. The interface methods allow receiving test suites, test cases, results, errors, and step-level details for comprehensive reporting [packages/playwright/types/testReporter.d.ts:17-147](), [docs/src/test-reporter-api/class-reporter.md:1-174]().

---

## Multiplexer

The `Multiplexer` class implements `ReporterV2` and serves as the core dispatcher that fan-outs reporting calls to an ordered list of configured child reporters. The Playwright test runner sets up a single `Multiplexer` that wraps all user-selected reporters for a given run.

Key characteristics of the `Multiplexer` ([packages/playwright/src/reporters/multiplexer.ts:23-148]()) include:

- Forwards all lifecycle and test event calls (`onTestBegin`, `onTestEnd`, `onError`, etc.) to all child reporters ensuring each reporter receives the full event stream.
- Wraps calls with error handling so reporter failures do not disrupt the test run or other reporters.
- Returns `true` from `printsToStdio()` if any underlying reporter writes to terminal output.
- Supports blob report merging lifecycle methods (`onReportConfigure`, `onReportEnd`).

This design pattern enables combining multiple reporters simultaneously in a single test run, like a terminal progress reporter alongside JSON or HTML output.

---

## Reporter Architecture and Class Hierarchy

The reporting infrastucture centers around the `ReporterV2` interface and a hierarchy of key reporter classes:

```mermaid
classDiagram
    class ReporterV2 {
        <<interface>>
        +version() string
        +onConfigure(FullConfig)
        +onBegin(Suite)
        +onTestBegin(TestCase, TestResult)
        +onStepBegin(TestCase, TestResult, TestStep)
        +onStepEnd(TestCase, TestResult, TestStep)
        +onTestEnd(TestCase, TestResult)
        +onEnd(FullResult)
        +onExit()
        +onError(TestError, WorkerInfo)
        +printsToStdio() bool
    }
    class Multiplexer {
        -_reporters ReporterV2[]
        +onReportConfigure(params)
        +onReportEnd(params)
    }
    class TerminalReporter {
        <<abstract>>
        +onTestEnd(TestCase, TestResult)
        +onStdOut(chunk, TestCase?, TestResult?)
        +onStdErr(chunk, TestCase?, TestResult?)
    }
    class HtmlReporter {
        -_outputFolder string
        -_attachmentsBaseURL string
        -_machines []
        +onEnd(FullResult)
        +onExit()
    }
    class TeleReporterEmitter {
        -_messageSink function
    }
    class BlobReporter {
        -_messages []
        +onExit()
    }
    class JSONReporter
    class JUnitReporter
    class ListReporter
    class LineReporter
    class DotReporter
    class GitHubReporter

    ReporterV2 <|.. Multiplexer
    ReporterV2 <|.. TerminalReporter
    ReporterV2 <|.. HtmlReporter
    ReporterV2 <|.. TeleReporterEmitter
    TeleReporterEmitter <|-- BlobReporter
    ReporterV2 <|.. JSONReporter
    ReporterV2 <|.. JUnitReporter
    TerminalReporter <|-- ListReporter
    TerminalReporter <|-- LineReporter
    TerminalReporter <|-- DotReporter
    TerminalReporter <|-- GitHubReporter
```

- `TerminalReporter` is an abstract base class providing standard terminal output helpers and event implementations.
- `HtmlReporter` produces a rich, interactive offline HTML report with embedded assets and serves it via a local HTTP server.
- `BlobReporter` serializes the stream of reporter events into a zipped JSON blob usable in distributed testing and merged reports.
- Other concrete reporters include `JSONReporter` (full JSON output), `JUnitReporter` (JUnit XML), and `GitHubReporter` (GitHub Actions annotations).
- `Multiplexer` aggregates all reporter calls for parallel event handling.

This modular architecture allows users to choose multiple reporting formats per run and supports advanced scenarios like UI Mode and shard report merging.

---

## Built-in Terminal and File Reporters

Playwright provides several built-in standard reporters configured via the `reporter` option. These include both terminal and file-output reporters:

| Name        | Class          | Description                                             |
|-------------|----------------|---------------------------------------------------------|
| `list`      | `ListReporter` | Lists tests with detailed lines: status, duration, etc.|
| `line`      | `LineReporter` | Dynamic single line with compact progress for CLI/CI    |
| `dot`       | `DotReporter`  | Prints one dot or character per test result              |
| `json`      | `JSONReporter` | Generates a comprehensive JSON report file               |
| `junit`     | `JUnitReporter`| Exports test results in JUnit XML format for CI          |
| `github`    | `GitHubReporter`| Provides annotations for GitHub Actions with file links |

All terminal reporters inherit from the abstract `TerminalReporter` base class which provides utilities for colored output, timing, and terminal behavior ([packages/playwright/src/reporters/base.ts:168-182]()).

For detailed info on each, see the [Built-in Reporters](#6.2) child page.

---

## HTML Reporter

Invoked by specifying `reporter: 'html'`, the HTML Reporter produces an interactive, offline-viewable report in a single folder, suitable for visualizing test results in browsers.

### Backend: HtmlReporter and HtmlBuilder

- The `HtmlReporter` class manages lifecycle hooks and reporter options ([packages/playwright/src/reporters/html.ts:68-183]()).
- When the test run finishes, it triggers the `HtmlBuilder` which serializes the entire suite of tests, results, and metadata into:

  1. Individual JSON files per test file, containing all test results.
  2. A summary `report.json` with aggregated statistics and machine info.
  3. Copies of all binary attachments into the output directory.
  4. A ZIP archive of all report data compressed, base64-encoded, and injected into the report's `index.html` inside a `<script id="playwrightReportBase64">` tag.

- An HTTP server serves this output folder for live report exploration.

**HTML Report Build Flow**

```mermaid
flowchart LR
    A["HtmlReporter.onEnd()"] --> B["HtmlBuilder.build()"]
    B --> C["Serialize Suites & Tests"]
    C --> D["Serialize Attachments"]
    D --> E["Zip Report Data"]
    E --> F["Inject base64 ZIP into index.html"]
    F --> G["playwright-report/index.html"]
    G --> H["HttpServer serves directory"]
    H --> I["Browser loads React ReportView"]
```

### Frontend: React UI Components

The frontend is a React single-page application embedded in the `index.html`, which:

- Reads the base64 ZIP data, decompresses and loads it.
- Displays test suites, tests, retry data, errors, logs, and attachments interactively.

Key React components are:

| Component        | Role                                            |
|------------------|-------------------------------------------------|
| `ReportView`     | Root UI controller, handles routing and views  |
| `GlobalFilterView`| Controls filters by test status and search     |
| `TestFilesView`  | Collapsible file-based test tree                |
| `TestCaseView`   | Detailed single test case info and retries     |
| `TestResultView` | Shows errors, steps, screenshots, attachments  |
| `Speedboard`     | Visual heatmap of test durations                |
| `MetadataView`   | Displays Git commit hashes, CI and environment metadata |

This architecture enables offline, shareable HTML reports with rich interaction.

For implementation details, see the [HTML Reporter](#6.1) child page.

---

## Blob Reporter and Report Merging

Playwright supports large-scale CI test runs split across shards. Each shard runs tests independently and produces a serialized blob report. These blobs can subsequently be merged to yield a consolidated report.

### TeleProtocol: Serialization and Replay

- `TeleReporterEmitter` wraps the `ReporterV2` interface and serializes reporter calls into JSON events ([packages/playwright/src/reporters/teleEmitter.ts:33-183]()). It is used by `BlobReporter` to produce zipped JSON event streams.
- `TeleReporterReceiver` accepts these JSON events and replays them to reconstruct the original reporter calls on a target `ReporterV2` ([packages/playwright/src/isomorphic/teleReceiver.ts:259-266]()).

### Report Merging via `createMergedReport()`

- The merging function extracts multiple shard ZIP blobs.
- It applies patchers to fix shard-specific data (e.g., adjust worker indices, attachment paths).
- The patched events are fed to a `TeleReporterReceiver` attached to a `Multiplexer` that fans out to all configured reporters.
  
**Blob Merge Flow**

```mermaid
flowchart TD
    ShardBlobs["Shard Blob Reports (.zip)"] --> MergeFunction["createMergedReport()"]
    MergeFunction --> Patchers["Patch JSON Events\n(WorkerIndexPatcher, AttachmentPathPatcher)"]
    Patchers --> Receiver["TeleReporterReceiver"]
    Receiver --> Multiplexer["Multiplexer (fanout)"]
    Multiplexer --> FinalReporters["Final Reporters (HTML/JSON/JUnit)"]
```

This enables seamless parallel test execution with centralized report generation post-run.

For further details, see the [Blob Reporter and Report Merging](#6.3) page.

---

**Sources:**  
- [packages/playwright/types/testReporter.d.ts:1-147]()  
- [docs/src/test-reporter-api/class-reporter.md:1-174]()  
- [packages/playwright/src/reporters/reporterv2.ts:1-159]()  
- [packages/playwright/src/reporters/multiplexer.ts:1-148]()  
- [packages/playwright/src/reporters/internalReporter.ts:1-156]()  
- [packages/playwright/src/reporters/html.ts:68-183]()  
- [packages/html-reporter/src/reportView.tsx]()  
- [packages/html-reporter/src/testCaseView.tsx:20-91]()  
- [packages/html-reporter/src/testResultView.tsx:50-155]()  
- [packages/html-reporter/src/headerView.tsx:40-86]()  
- [packages/playwright/src/reporters/teleEmitter.ts:33-183]()  
- [packages/playwright/src/isomorphic/teleReceiver.ts:259-266]()  
- [packages/playwright/src/reporters/merge.ts:47-113]()

---

# Page: HTML Reporter

# HTML Reporter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/html-reporter/src/common.css](packages/html-reporter/src/common.css)
- [packages/html-reporter/src/filter.ts](packages/html-reporter/src/filter.ts)
- [packages/html-reporter/src/headerView.css](packages/html-reporter/src/headerView.css)
- [packages/html-reporter/src/headerView.tsx](packages/html-reporter/src/headerView.tsx)
- [packages/html-reporter/src/icons.tsx](packages/html-reporter/src/icons.tsx)
- [packages/html-reporter/src/labels.tsx](packages/html-reporter/src/labels.tsx)
- [packages/html-reporter/src/links.css](packages/html-reporter/src/links.css)
- [packages/html-reporter/src/links.tsx](packages/html-reporter/src/links.tsx)
- [packages/html-reporter/src/metadataView.css](packages/html-reporter/src/metadataView.css)
- [packages/html-reporter/src/metadataView.tsx](packages/html-reporter/src/metadataView.tsx)
- [packages/html-reporter/src/reportView.tsx](packages/html-reporter/src/reportView.tsx)
- [packages/html-reporter/src/testCaseView.css](packages/html-reporter/src/testCaseView.css)
- [packages/html-reporter/src/testCaseView.tsx](packages/html-reporter/src/testCaseView.tsx)
- [packages/html-reporter/src/testFileView.css](packages/html-reporter/src/testFileView.css)
- [packages/html-reporter/src/testFileView.tsx](packages/html-reporter/src/testFileView.tsx)
- [packages/html-reporter/src/testFilesView.tsx](packages/html-reporter/src/testFilesView.tsx)
- [packages/html-reporter/src/testResultView.css](packages/html-reporter/src/testResultView.css)
- [packages/html-reporter/src/testResultView.tsx](packages/html-reporter/src/testResultView.tsx)
- [packages/html-reporter/src/treeItem.css](packages/html-reporter/src/treeItem.css)
- [packages/html-reporter/src/treeItem.tsx](packages/html-reporter/src/treeItem.tsx)
- [packages/html-reporter/src/types.d.ts](packages/html-reporter/src/types.d.ts)
- [packages/playwright/src/isomorphic/types.d.ts](packages/playwright/src/isomorphic/types.d.ts)
- [packages/playwright/src/plugins/gitCommitInfoPlugin.ts](packages/playwright/src/plugins/gitCommitInfoPlugin.ts)
- [packages/playwright/src/reporters/html.ts](packages/playwright/src/reporters/html.ts)
- [tests/playwright-test/reporter-html.spec.ts](tests/playwright-test/reporter-html.spec.ts)
- [tests/playwright-test/ui-mode-metadata.spec.ts](tests/playwright-test/ui-mode-metadata.spec.ts)

</details>



This page covers the HTML reporter system in `@playwright/test`: the Node.js backend that collects test results and writes the report to disk, the static HTTP server used to serve it, and the React frontend application that renders the report in a browser. For the base reporter interface and terminal reporters, see [Built-in Reporters](#6.2). For blob-based sharded report merging, see [Blob Reporter and Report Merging](#6.3).

---

## Overview

The HTML reporter produces a self-contained directory (`playwright-report/` by default) containing an `index.html`, a zip-encoded data bundle embedded within it, and a `data/` folder of attachment files. When served over HTTP, the React frontend decodes the data bundle and renders an interactive test results browser.

The system consists of two parts:

| Part                        | Location                                              | Role                                                                                |
|-----------------------------|-------------------------------------------------------|-------------------------------------------------------------------------------------|
| `HtmlReporter`              | [packages/playwright/src/reporters/html.ts:69-171]() | `ReporterV2` implementation; orchestrates report building and lifecycle             |
| `HtmlBuilder`               | [packages/playwright/src/reporters/html.ts:311-404]()| Serializes test data, copies static app assets, produces zipped embedded data       |
| `startHtmlReportServer`     | [packages/playwright/src/reporters/html.ts:270-309]()| Serves the generated report folder over HTTP, supports trace file serving           |
| React frontend              | `packages/html-reporter/src/`                         | Renders the interactive report UI components in-browser                             |
| `gitCommitInfoPlugin`       | [packages/playwright/src/plugins/gitCommitInfoPlugin.ts:44-73]() | Captures Git and CI metadata, injects into test run metadata       |


Sources: [packages/playwright/src/reporters/html.ts:69-171](), [packages/playwright/src/reporters/html.ts:311-404](), [packages/playwright/src/reporters/html.ts:270-309](), [packages/playwright/src/plugins/gitCommitInfoPlugin.ts:44-73]()

---

## Backend

### HtmlReporter Lifecycle

`HtmlReporter` implements the `ReporterV2` interface. The lifecycle methods correspond to test runner events:

- `onConfigure(config)`: captures the full test run config with metadata.
- `onBegin(suite)`: stores the test suite hierarchy and extracts reporter options such as output folder, open mode, attachments base URL, host, and port.
- `onReportConfigure(params)` and `onReportEnd(params)`: used for multi-shard runs to collect per-machine shard results.
- `onError(error)`: collects top-level errors that happen outside tests.
- `onEnd(result)`: the main trigger to build the HTML report via `HtmlBuilder`.

The report output structure includes:

- `report.json`: a comprehensive summary aggregating test stats, metadata, file summaries, and errors.
- `<fileId>.json` files: per-test file detailed results with tests, steps, and attachments.
- `data/` folder: contains test attachments like screenshots and traces, deduplicated by SHA1 hash.
- Static frontend assets copied from a pre-built React application (`index.html` plus JS/CSS).
- Embedding of zipped JSON and attachment data as a base64 string appended to `index.html`.

After writing the report, optionally open it in the browser depending on configuration.

#### Lifecycle flow diagram

```mermaid
sequenceDiagram
    participant Runner
    participant HtmlReporter
    participant HtmlBuilder
    participant Disk

    Runner->>HtmlReporter: onConfigure(config)
    Runner->>HtmlReporter: onBegin(suite)
    Note over HtmlReporter: Resolve options (outputFolder, open, attachmentsBaseURL, host, port)
    Runner->>HtmlReporter: onReportConfigure / onReportEnd (collect shards)
    Runner->>HtmlReporter: onEnd(result)
    HtmlReporter->>HtmlBuilder: instantiate
    HtmlBuilder->>Disk: prepare output folder
    HtmlReporter->>HtmlBuilder: build report JSONs + copy assets + write zipped data
    HtmlBuilder->>Disk: write report.json and per-file JSONs into archive
    HtmlBuilder->>Disk: copy index.html & assets
    HtmlBuilder->>Disk: embed base64 zip in index.html
    Runner->>HtmlReporter: onExit()
    HtmlReporter->>Runner: optionally open report in browser
```

Sources: [packages/playwright/src/reporters/html.ts:69-154](), [packages/playwright/src/reporters/html.ts:166-171](), [packages/playwright/src/reporters/html.ts:311-404]()

---

### Configuration and Environment Variables

`HtmlReporter._resolveOptions()` merges configuration from user options and environment variables to determine the report setup:

| Option              | Env Variable                            | Default             | Notes                                      |
|---------------------|---------------------------------------|---------------------|--------------------------------------------|
| `outputFolder`       | `PLAYWRIGHT_HTML_OUTPUT_DIR`           | `playwright-report` | Directory where report files will be written |
| `open`              | `PLAYWRIGHT_HTML_OPEN`                 | `on-failure`        | When to open report automatically: `always`, `never`, `on-failure` |
| `attachmentsBaseURL` | `PLAYWRIGHT_HTML_ATTACHMENTS_BASE_URL` | `data/`            | Base URL prefix for attachment files        |
| `host`              | `PLAYWRIGHT_HTML_HOST`                 | undefined           | HTTP server host for serving report        |
| `port`              | `PLAYWRIGHT_HTML_PORT`                 | undefined           | HTTP server port for serving report        |
| `noSnippets`        | `PLAYWRIGHT_HTML_NO_SNIPPETS`          | false               | Disable showing code snippets               |
| `noCopyPrompt`      | `PLAYWRIGHT_HTML_NO_COPY_PROMPT`       | false               | Suppress "Copy prompt" button in UI        |
| `doNotInlineAssets` | `PLAYWRIGHT_HTML_DO_NOT_INLINE_ASSETS` | false               | Do not inline assets; keep separate files  |
| `mergeFiles`        | `PLAYWRIGHT_HTML_MERGE_FILES`          | false               | Merge multiple test files into one report file |

The open option controls if or when to launch the report browser automatically after the run.

Sources: [packages/playwright/src/reporters/html.ts:56-61](), [packages/playwright/src/reporters/html.ts:124-133](), [packages/playwright/src/reporters/html.ts:157-165]()

---

### HtmlBuilder: Data Serialization and Asset Packaging

`HtmlBuilder` carries out the core report build process after test completion:

1. **Building report.json**  
   A top-level file aggregating test suite statistics, metadata (including Git and CI info), errors, and file summaries.

2. **Generating per-test-file JSON files**  
   Each test file produces a `<fileId>.json` file containing all tests, test runs (results), steps, attachments, and error messages.

3. **Attachment management**  
   - Attachments with file paths are copied into `data/` folder with filenames based on SHA1 hashes.
   - Buffer attachments are hashed and written similarly.
   - Duplicate attachments with identical content share the same copy to reduce redundancy.
   - Certain text attachments (e.g., stdout/stderr) are consolidated by stripping ANSI escape sequences and merging repeated content.
   - Attachments missing content are annotated with a special missing content type placeholder.

4. **Copying static frontend assets**  
   Copies React app files including HTML, JS, and CSS files into the output folder.

5. **Embedding zipped data**  
   Zips all JSON files and attachments into a single archive, encodes it to base64, and appends it into the `index.html` for a fully self-contained report.

---

### Data Model Diagram

```mermaid
graph TD
    HTMLReport["HTMLReport<br/>(report.json)"]
    HTMLReport --> TestFileSummary["TestFileSummary[] (per test file)"]
    HTMLReport --> Stats["Stats (total, expected, unexpected, flaky, skipped)"]
    HTMLReport --> MachineData["machines[] (shard timing info)"]
    HTMLReport --> Options["HTMLReportOptions (title, noSnippets, noCopyPrompt)"]

    TestFile["TestFile (<fileId>.json)"]
    TestFile --> TestCase["TestCase[]"]
    TestCase --> TestResult["TestResult[]"]
    TestResult --> TestStep["TestStep[]"]
    TestResult --> TestAttachment["TestAttachment[]"]
    TestResult --> Errors["errors[] (message + code frame)"]

    TestFileSummary --> TestCaseSummary["TestCaseSummary[]"]
    TestCaseSummary --> TestResultSummary["TestResultSummary[] (attachment paths only)"]
```

---

### Attachment Handling Details

- Attachments are identified by computing a SHA1 hash of their contents.
- Files are copied into the `data/` folder using their SHA1 hash as the filename with an extension according to MIME type.
- Buffer attachments (binary blobs in memory) are written similarly.
- Textual attachments such as stdout and stderr have their ANSI escape codes removed and are merged if adjacent, to reduce redundancy.
- Missing attachments have a special content type `"application/vnd.playwright.missing"` to indicate absence.
- The `HtmlBuilder` maintains a map from hash to attachment path to avoid duplicate writes.

Sources: [packages/playwright/src/reporters/html.ts:311-404](), [packages/playwright/src/reporters/html.ts:522-592]()

---

### HTTP Server for Serving Report

The function `startHtmlReportServer(folder: string)` creates an HTTP server that:

- Serves all files under the specified report `folder`, including `index.html` and the `data/` attachments folder.
- Supports on-demand serving of specific trace files with a request path `/trace/file`.
- Automatically compresses responses and sets appropriate cache headers.
- Allows local hosting of the report which is convenient for collaborative viewing or in CI environments.

Sources: [packages/playwright/src/reporters/html.ts:270-309]()

---

## Frontend React Application

The HTML reporter frontend is implemented as a React single-page application under `packages/html-reporter/src/`, built with Vite.

---

### Report Data Loading

At runtime, the frontend accesses the report data through a base64-encoded zip archive embedded in a global variable `window.playwrightReportBase64` by the backend. This archive is decoded and parsed into a `LoadedReport` data abstraction, exposing all test files, tests, results, attachments, and metadata for the React components to consume.

---

### Routing and Navigation

The frontend uses hash-based routing (`window.location.hash`) that switches views using the `Route` component and predicates:

| Route Predicate           | URL Condition                              | React View Component       |
|--------------------------|--------------------------------------------|---------------------------|
| `testFilesRoutePredicate` | No `testId` parameter, no `speedboard`     | `TestFilesView`            |
| `testCaseRoutePredicate`  | `testId` parameter present                  | `TestCaseView`             |
| `speedboardRoutePredicate`| `speedboard` parameter present, no `testId`| `Speedboard`               |

This allows easy navigation between the overall test files view, individual test case view, and the speedboard timeline.

Sources: [packages/html-reporter/src/reportView.tsx:39-41](), [packages/html-reporter/src/reportView.tsx:143-170]()

---

### Frontend Component Hierarchy

```mermaid
graph TD
    ReportView["ReportView<br/>(reportView.tsx)"]
    ReportView --> GlobalFilterView["GlobalFilterView<br/>(headerView.tsx)"]
    ReportView --> TestFilesHeader["TestFilesHeader<br/>(testFilesView.tsx)"]
    ReportView --> TestFilesView["TestFilesView<br/>(testFilesView.tsx)"]
    ReportView --> Speedboard["Speedboard<br/>(speedboard.tsx)"]
    ReportView --> TestCaseViewLoader["TestCaseViewLoader<br/>(reportView.tsx)"]

    GlobalFilterView --> StatsNavView["StatsNavView<br/>(headerView.tsx)"]
    TestFilesHeader --> HeaderView["HeaderView<br/>(headerView.tsx)"]
    TestFilesHeader --> MetadataView["MetadataView<br/>(metadataView.tsx)"]

    TestFilesView --> TestFileView["TestFileView<br/>(testFileView.tsx)"]
    TestFileView --> TestCaseListView["TestCaseListView<br/>(testFileView.tsx)"]

    TestCaseViewLoader --> TestCaseView["TestCaseView<br/>(testCaseView.tsx)"]
    TestCaseView --> TabbedPane["TabbedPane"]
    TestCaseView --> TestResultView["TestResultView<br/>(testResultView.tsx)"]

    TestResultView --> StepTreeItem["StepTreeItem<br/>(testResultView.tsx)"]
    TestResultView --> ImageDiffView["ImageDiffView"]
    TestResultView --> AutoChip["AutoChip<br/>(chip.tsx)"]
```

Sources: [packages/html-reporter/src/reportView.tsx:48-173](), [packages/html-reporter/src/testFilesView.tsx:30-67](), [packages/html-reporter/src/testCaseView.tsx:35-92]()

---

### Header and Global Filter

- `GlobalFilterView` renders the global test outcome navigation tabs—All, Passed, Failed, Flaky, Skipped—and a search input.
- It synchronizes its state with the URL query parameter `q` for programmable filtering.
- `StatsNavView` renders each filter tab with associated counts and highlights the active filter.
- The `SettingsButton` opens a dialog to switch UI themes (light/dark).

Sources: [packages/html-reporter/src/headerView.tsx:45-168]()

---

### TestFilesView and TestFilesHeader

- `TestFilesHeader` displays the report title, overall start time and total duration, and toggles for metadata visibility and error list.
- `TestFilesView` shows test files as collapsible `Chip` components, expanding files by default if fewer than 200 tests are visible.
- Each `TestFileView` chip lists tests with status icons, source locations, duration, and badges for attachments like video, image diffs, or trace links.

Sources: [packages/html-reporter/src/testFilesView.tsx:30-108]()

---

### TestCaseView

- `TestCaseView` displays detailed information about one test case.
- It includes navigation breadcrumbs showing test path.
- File location with copy-to-clipboard functionality.
- Navigation buttons for previous and next test cases.
- A tabbed pane to switch between multiple runs (retries) of the test.
- Annotations are displayed and filtered to exclude internal types.

Sources: [packages/html-reporter/src/testCaseView.tsx:35-92]()

---

### TestResultView

- Displays comprehensive view of a single test result (run).
- Separates attachments by type: screenshots, videos, traces, and others.
- Groups images with matching snapshot diffs to visualize expected vs actual screenshots.
- Shows error messages with code snippets.
- Provides a "Copy prompt" feature that compiles a debug prompt combining error context, stdout/stderr, and git diffs.
- Step filtering and a waterfall timeline visualize test execution steps.

Sources: [packages/html-reporter/src/testResultView.tsx:40-73](), [packages/html-reporter/src/testResultView.tsx:75-155]()

---

### Speedboard

The `Speedboard` provides a high-level timeline visualization showing test execution durations and identifying bottlenecks. It is accessed by specifying the URL parameter `speedboard` without a `testId`. It displays a list of slowest tests with timing charts.

Sources: [packages/html-reporter/src/reportView.tsx:56](), [packages/html-reporter/src/reportView.tsx:158-167](), [packages/html-reporter/src/speedboard.tsx:1-50]()

---

## Metadata and CI Integration

The `gitCommitInfoPlugin` automatically captures Git commit information and Continuous Integration (CI) metadata and injects it into the test run metadata. It interfaces with environment variables from CI platforms (GitHub Actions, GitLab CI, Jenkins) and runs Git commands to gather commit and diff data.

Metadata captured includes:

| Key           | Type             | Description                                 |
|---------------|------------------|---------------------------------------------|
| `ci`          | `CIInfo`         | CI system data: commit links, PR links, build URL, branch       |
| `gitCommit`   | `GitCommitInfo`  | Commit hash, author, committer, branch from `git log`            |
| `gitDiff`     | `string`         | Diff output restricted to 100,000 characters against PR base or HEAD|

This metadata is merged into the HTML report JSON and displayed via the `MetadataView` React component on the report page.

---

### GitCommitInfoPlugin Data Flow Diagram

```mermaid
flowchart LR
    env["CI env vars (GITHUB_ACTIONS, GITLAB_CI, JENKINS_URL)"]
    git["Git subprocess (git log, git diff)"]
    plugin["gitCommitInfoPlugin (gitCommitInfoPlugin.ts)"]
    metadata["config.metadata (MetadataWithCommitInfo)"]
    builder["HtmlBuilder.build() → HTMLReport.metadata"]
    view["MetadataView (metadataView.tsx)"]

    env --> plugin
    git --> plugin
    plugin --> metadata
    metadata --> builder
    builder --> view
```

Sources: [packages/playwright/src/plugins/gitCommitInfoPlugin.ts:1-125](), [packages/html-reporter/src/metadataView.tsx:55-86]()

---

## Anchor and Deep-Link System

The frontend supports deep linking and anchors for navigating test results down to attachments:

- Attachments in `TestResultView` have anchors like `attachment-0`, derived from their index.
- `AttachmentLink` highlights the link when the URL contains the corresponding anchor, triggering a flash effect for visibility.
- Trace files referenced by test results open in the Trace Viewer app via links generated by `generateTraceUrl()`.

These features facilitate sharing and quick navigation to specific failure contexts or outputs in large reports.

Sources: [packages/html-reporter/src/links.tsx:81-83](), [packages/html-reporter/src/links.tsx:184-186]()

---

# Summary

The HTML Reporter in Playwright provides a full-stack reporting system:

- **Backend**: Captures test results, Git and CI metadata, serializes into JSON, writes a comprehensive self-contained report directory.
- **Static HTTP server**: Allows hosting the report locally for convenient access.
- **Frontend React app**: Renders interactive report UI supporting filters, search, file and test navigation, and detailed result inspection.
- **Metadata integration**: Enriches reports with Git commit info, diffs, and CI build data for context.
- **Attachment consolidation**: Efficiently bundles screenshots, videos, traces, and logs into the report with deduplication.

This cohesive reporting solution aids teams in understanding test results, debugging failures, and sharing data across developers and CI environments.

---

# Sources

- [packages/playwright/src/reporters/html.ts:1-171]()
- [packages/playwright/src/reporters/html.ts:270-404]()
- [packages/playwright/src/plugins/gitCommitInfoPlugin.ts:1-125]()
- [packages/html-reporter/src/reportView.tsx:1-173]()
- [packages/html-reporter/src/headerView.tsx:1-174]()
- [packages/html-reporter/src/testFilesView.tsx:1-108]()
- [packages/html-reporter/src/testCaseView.tsx:1-92]()
- [packages/html-reporter/src/testResultView.tsx:1-155]()
- [packages/html-reporter/src/metadataView.tsx:55-86]()
- [packages/html-reporter/src/links.tsx:1-180]()
- [packages/html-reporter/src/speedboard.tsx:1-50]()

---

# Page: Built-in Reporters

# Built-in Reporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/test-api/class-testinfo.md](docs/src/test-api/class-testinfo.md)
- [docs/src/test-reporter-api/class-reporter.md](docs/src/test-reporter-api/class-reporter.md)
- [docs/src/test-reporter-api/class-suite.md](docs/src/test-reporter-api/class-suite.md)
- [docs/src/test-reporter-api/class-testcase.md](docs/src/test-reporter-api/class-testcase.md)
- [docs/src/test-reporter-api/class-testresult.md](docs/src/test-reporter-api/class-testresult.md)
- [docs/src/test-reporter-api/class-teststep.md](docs/src/test-reporter-api/class-teststep.md)
- [packages/playwright/src/common/test.ts](packages/playwright/src/common/test.ts)
- [packages/playwright/src/errorContext.ts](packages/playwright/src/errorContext.ts)
- [packages/playwright/src/reporters/base.ts](packages/playwright/src/reporters/base.ts)
- [packages/playwright/src/reporters/dot.ts](packages/playwright/src/reporters/dot.ts)
- [packages/playwright/src/reporters/github.ts](packages/playwright/src/reporters/github.ts)
- [packages/playwright/src/reporters/internalReporter.ts](packages/playwright/src/reporters/internalReporter.ts)
- [packages/playwright/src/reporters/json.ts](packages/playwright/src/reporters/json.ts)
- [packages/playwright/src/reporters/junit.ts](packages/playwright/src/reporters/junit.ts)
- [packages/playwright/src/reporters/line.ts](packages/playwright/src/reporters/line.ts)
- [packages/playwright/src/reporters/list.ts](packages/playwright/src/reporters/list.ts)
- [packages/playwright/src/reporters/multiplexer.ts](packages/playwright/src/reporters/multiplexer.ts)
- [packages/playwright/src/reporters/reporterV2.ts](packages/playwright/src/reporters/reporterV2.ts)
- [packages/playwright/src/util.ts](packages/playwright/src/util.ts)
- [packages/playwright/types/testReporter.d.ts](packages/playwright/types/testReporter.d.ts)
- [tests/playwright-test/basic.spec.ts](tests/playwright-test/basic.spec.ts)
- [tests/playwright-test/deps.spec.ts](tests/playwright-test/deps.spec.ts)
- [tests/playwright-test/hooks.spec.ts](tests/playwright-test/hooks.spec.ts)
- [tests/playwright-test/reporter-base.spec.ts](tests/playwright-test/reporter-base.spec.ts)
- [tests/playwright-test/reporter-json.spec.ts](tests/playwright-test/reporter-json.spec.ts)
- [tests/playwright-test/reporter-junit.spec.ts](tests/playwright-test/reporter-junit.spec.ts)
- [tests/playwright-test/reporter-line.spec.ts](tests/playwright-test/reporter-line.spec.ts)
- [tests/playwright-test/reporter-list.spec.ts](tests/playwright-test/reporter-list.spec.ts)
- [tests/playwright-test/reporter.spec.ts](tests/playwright-test/reporter.spec.ts)
- [tests/playwright-test/test-modifiers.spec.ts](tests/playwright-test/test-modifiers.spec.ts)
- [utils/generate_types/overrides-testReporter.d.ts](utils/generate_types/overrides-testReporter.d.ts)

</details>



This page documents the standard reporter implementations shipped with `@playwright/test`: the `ReporterV2` interface contract, the `TerminalReporter` base class, and each concrete reporter (`ListReporter`, `LineReporter`, `DotReporter`, `JSONReporter`, `JUnitReporter`, `GitHubReporter`). For the HTML reporter specifically, see [6.1](). For the blob reporter and multi-shard report merging, see [6.3]().

---

## ReporterV2 Interface

All reporters — built-in and custom — implement the `ReporterV2` interface. This interface defines the lifecycle of event callbacks invoked by the Playwright test runner during a test run. The `version()` method must return the string `'v2'`.

The lifecycle methods and their call order are:

```mermaid
sequenceDiagram
    participant Runner as "Runner (Dispatcher/WorkerHost)"
    participant Reporter as "ReporterV2 Implementation"
    
    Note over Runner, Reporter: Setup Phase
    Runner->>Reporter: "onConfigure(config: FullConfig)"
    Runner->>Reporter: "onBegin(suite: Suite)"
    
    Note over Runner, Reporter: Execution Phase
    loop "For each TestCase"
        Runner->>Reporter: "onTestBegin(test: TestCase, result: TestResult)"
        loop "For each TestStep"
            Runner->>Reporter: "onStepBegin(test, result, step: TestStep)"
            Runner->>Reporter: "onStepEnd(test, result, step)"
        end
        Runner->>Reporter: "onTestEnd(test, result)"
    end
    
    Note over Runner, Reporter: Global Events
    Runner->>Reporter: "onStdOut(chunk, test?, result?)"
    Runner->>Reporter: "onStdErr(chunk, test?, result?)"
    Runner->>Reporter: "onError(error: TestError)"
    
    Note over Runner, Reporter: Teardown Phase
    Runner->>Reporter: "onEnd(result: FullResult)"
    Runner->>Reporter: "onExit()"
```

| Method                   | Description                                                                                             |
|--------------------------|-----------------------------------------------------------------------------------------------------|
| `onConfigure(config)`    | Called after configuration is resolved but before tests run.                                         |
| `onBegin(suite)`         | Called with the root test suite before any test starts; all tests have been discovered.              |
| `onTestBegin(test, result)` | Called when a test attempt begins; `TestResult` is mostly empty initially.                           |
| `onStepBegin(test, result, step)` | Called when a test step starts during test execution.                                            |
| `onStepEnd(test, result, step)` | Called when a test step finishes.                                                                  |
| `onTestEnd(test, result)`| Called when a test attempt ends with a complete `TestResult`.                                        |
| `onStdOut(chunk, test?, result?)` | Invoked on stdout chunks during test execution.                                                   |
| `onStdErr(chunk, test?, result?)` | Invoked on stderr chunks during test execution.                                                   |
| `onError(error)`         | Called on global fatal errors outside test execution.                                                |
| `onEnd(result)`          | Called once after all tests complete or execution is interrupted.                                    |
| `onExit()`               | Called immediately before the test runner exits, after all reports are finalized.                    |

If a reporter implements `printsToStdio()` and returns `false`, Playwright adds a default terminal reporter alongside it to ensure terminal feedback is visible.

---

## Class Hierarchy

The built-in reporters relate as follows:

```mermaid
classDiagram
    class ReporterV2 {
        <<interface>>
        +version() string
        +onConfigure(config)
        +onBegin(suite)
        +onTestBegin(test, result)
        +onStepBegin(test, result, step)
        +onStepEnd(test, result, step)
        +onTestEnd(test, result)
        +onError(error)
        +onEnd(result)
        +onExit()
        +printsToStdio() bool
    }
    class TerminalReporter {
        +screen TerminalScreen
        +config FullConfig
        +suite Suite
        +totalTestCount int
        +epilogue(full)
        +formatFailure(test, index)
        +formatTestTitle(test, step)
        +formatTestHeader(test, options)
        +generateSummary()
        +generateSummaryMessage(summary)
        +generateStartingMessage()
        +getSlowTests()
    }
    class ListReporter {
        -_printSteps bool
        +onTestBegin(test, result)
        +onStepBegin(test, result, step)
        +onStepEnd(test, result, step)
        +onTestEnd(test, result)
    }
    class LineReporter {
        -_current int
        -_failures int
        +onTestBegin(test, result)
        +onTestEnd(test, result)
    }
    class DotReporter {
        -_counter int
        +onTestEnd(test, result)
    }
    class GitHubReporter {
        +onEnd(result)
        +onError(error)
    }
    class JSONReporter {
        +onEnd(result)
    }
    class JUnitReporter {
        +onEnd(result)
    }
    ReporterV2 <|.. TerminalReporter
    ReporterV2 <|.. JSONReporter
    ReporterV2 <|.. JUnitReporter
    TerminalReporter <|-- ListReporter
    TerminalReporter <|-- LineReporter
    TerminalReporter <|-- DotReporter
    TerminalReporter <|-- GitHubReporter
```

---

## TerminalReporter Base Class

The `TerminalReporter` (defined in [packages/playwright/src/reporters/base.ts:171-230]()) implements the `ReporterV2` interface and serves as the foundational base for all reporters that output to the terminal.

### Key responsibilities and design:

- **Screen abstraction:**  
  The reporter outputs through a `TerminalScreen` object describing terminal capabilities and streams. It detects terminal width, height, color support, and controls whether ANSI color escapes are emitted, based on environment variables such as `PLAYWRIGHT_FORCE_TTY` and `FORCE_COLOR`.  
  Three screen abstractions exist:  
  - `terminalScreen`: Current terminal with color and TTY awareness.  
  - `nonTerminalScreen`: Non-TTY streaming, colors controlled but no cursor control.  
  - `internalScreen`: Always colored, non-TTY, for internal pipeline use.

- **Error and failure formatting:**  
  Methods provide detailed error messages enriched with code frames and stack traces filtered to hide Playwright internals and user-unfriendly lines. Failures are associated with tests and printed consistently.

- **Summary generation:**  
  Summarizes the test run—counting, classifying test results into passed, failed, flaky, skipped categories—and provides formatted terminal summaries, covering slow tests as well.

- **Tracking test durations and workers:**  
  Maintains durations per file with tracking of worker contributions to identify slow-running tests.

- **Capturing stdio:**  
  The base class captures and buffers stdout and stderr chunks emitted during test execution, optionally forwarding them to terminal streams.

---

## Terminal Reporters

### ListReporter

- **File:** [packages/playwright/src/reporters/list.ts]()  
- **Identifier:** `'list'`

`ListReporter` is the default terminal reporter for local runs on interactive terminals. It renders each test as a numbered line with colored indicators and supports detailed step printing.

| Character | Meaning        |
|-----------|----------------|
| `✓` or `ok`     | Passed test    |
| `✘` or `x`      | Failed test    |
| `-`           | Skipped test  |

It updates test lines in place using terminal cursor control, and supports optional printing of test steps inline or as indented entries beneath tests. Failures can be printed inline as soon as they occur or deferred until the end of the run.

**Key features:**

- Interactive updates line-by-line with test numbering.  
- Step details can be printed inline or as updates to the test line.  
- Supports environment variable overrides for behavior customization (`PLAYWRIGHT_LIST_PRINT_STEPS`, `PLAYWRIGHT_LIST_PRINT_FAILURES_INLINE`, `PLAYWRIGHT_LIST_OMIT_TAGS`, `PLAYWRIGHT_LIST_PRINT_WORKER_INDEX`).

---

### LineReporter

- **File:** [packages/playwright/src/reporters/line.ts]()  
- **Identifier:** `'line'`

`LineReporter` provides a concise single-line live update showing the current test progress. It prints the current test as:

```
[N / total] file:line › test title
```

This reporter is suitable for large test suites where verbose logs may be overwhelming. It prints failure summaries inline as soon as they occur.

---

### DotReporter

- **File:** [packages/playwright/src/reporters/dot.ts]()  
- **Identifier:** `'dot'`

`DotReporter` is a minimal output reporter designed for continuous integration environments. It prints a single character per completed test, using the following convention:

| Character | Meaning                      |
|-----------|------------------------------|
| `·`       | Passed test                  |
| `F`       | Failed test                  |
| `×`       | Failed or timed out, will retry |
| `±`       | Passed on retry (flaky)      |
| `T`       | Timed out                   |
| `°`       | Skipped                    |

This provides a compact real-time view of test progress without elaborate details.

---

### GitHubReporter

- **File:** [packages/playwright/src/reporters/github.ts]()  
- **Identifier:** `'github'`

`GitHubReporter` enhances CI runs in GitHub Actions by emitting special workflow commands that annotate source files directly with test failure locations. It detects GitHub Actions environment variables and inserts annotations using the `::error` command syntax.

This reporter enables developers to see test failures highlighted inline in pull request diffs and CI logs, thereby improving developer feedback loops in GitHub hosted projects.

---

## File-based Reporters

### JSONReporter

- **File:** [packages/playwright/src/reporters/json.ts]()  
- **Identifier:** `'json'`

`JSONReporter` outputs the entire test run results in structured JSON format, following the `JSONReport` interface. It reflects the suite and spec hierarchies, tests with their retries, attachments, stdout/stderr captures, and annotations.

This JSON output is suitable for downstream integration, such as custom dashboards or further processing with other tools.

---

### JUnitReporter

- **File:** [packages/playwright/src/reporters/junit.ts]()  
- **Identifier:** `'junit'`

`JUnitReporter` produces a JUnit XML file compatible with many CI dashboards and tools. It details test suites and test cases, with failure elements for assertions, error elements for exceptions, and includes test output in `<system-out>` and `<system-err>` tags. It optionally supports retry annotations.

This enables integration with tools expecting JUnit format, widely supported by CI systems.

---

## Reporter Configuration

### Specifying Reporters

You can configure reporters using CLI flags or via the Playwright configuration file.

**Via CLI:**

```bash
npx playwright test --reporter=line
```

**Via Playwright Config:**

```js
import { defineConfig } from '@playwright/test';

export default defineConfig({
  reporter: 'line',
});
```

### Multiple Reporters

Playwright supports multiple concurrent reporters, allowing terminal output combined with file reports:

```js
export default defineConfig({
  reporter: [
    ['list'],
    ['json', { outputFile: 'test-results.json' }]
  ],
});
```

### Default Reporter Choices

By default, `dot` is used in CI environments for minimal output, while `list` is used on local development terminals. You can explicitly define your preferences:

```js
export default defineConfig({
  reporter: process.env.CI ? 'dot' : 'list',
});
```

---

## Reporter Name to Class Mapping

The following diagram links reporter names to their implemented classes and source filenames:

```mermaid
flowchart LR
    listname["'list'"] --> ListReporter["ListReporter\n(packages/playwright/src/reporters/list.ts)"]
    linename["'line'"] --> LineReporter["LineReporter\n(packages/playwright/src/reporters/line.ts)"]
    dotname["'dot'"] --> DotReporter["DotReporter\n(packages/playwright/src/reporters/dot.ts)"]
    githubname["'github'"] --> GitHubReporter["GitHubReporter\n(packages/playwright/src/reporters/github.ts)"]
    jsonname["'json'"] --> JSONReporter["JSONReporter\n(packages/playwright/src/reporters/json.ts)"]
    junitname["'junit'"] --> JUnitReporter["JUnitReporter\n(packages/playwright/src/reporters/junit.ts)"]

    ListReporter --> base["TerminalReporter\n(packages/playwright/src/reporters/base.ts)"]
    LineReporter --> base
    DotReporter --> base
    GitHubReporter --> base
```

---

# Summary

Playwright provides a flexible and extensible set of built-in reporters suitable for terminal output formatting and file-based result serialization:

- The `TerminalReporter` base class encapsulates common logic and terminal interaction.
- Interactive detailed reporters (`ListReporter`, `LineReporter`) enable rich terminal feedback.
- Minimal reporters (`DotReporter`) optimize CI output.
- Integrations such as `GitHubReporter` enable enhanced annotation for GitHub Actions workflows.
- File reports with `JSONReporter` and `JUnitReporter` facilitate downstream tooling and CI dashboards.
- The `ReporterV2` interface defines a structured lifecycle for all reporter implementations.

These reporters can be selected individually or combined to meet various developer and CI/CD needs with consistent event-driven synchronization to test execution.

---

**Sources:**  
- [packages/playwright/src/reporters/base.ts:1-230]()  
- [packages/playwright/src/reporters/list.ts:15-176]()  
- [packages/playwright/src/reporters/line.ts:1-25]()  
- [packages/playwright/src/reporters/dot.ts:1-25]()  
- [packages/playwright/src/reporters/github.ts:1-70]()  
- [packages/playwright/src/reporters/json.ts:1-35]()  
- [packages/playwright/src/reporters/junit.ts:1-100]()  
- [packages/playwright/types/testReporter.d.ts:44-147]()  
- [docs/src/test-reporters-js.md:1-186]()  
- [docs/src/test-reporter-api/class-reporter.md:1-174]()

---

# Page: Blob Reporter and Report Merging

# Blob Reporter and Report Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/playwright/src/isomorphic/teleReceiver.ts](packages/playwright/src/isomorphic/teleReceiver.ts)
- [packages/playwright/src/reporters/blob.ts](packages/playwright/src/reporters/blob.ts)
- [packages/playwright/src/reporters/merge.ts](packages/playwright/src/reporters/merge.ts)
- [packages/playwright/src/reporters/teleEmitter.ts](packages/playwright/src/reporters/teleEmitter.ts)
- [packages/playwright/src/runner/reporters.ts](packages/playwright/src/runner/reporters.ts)
- [tests/playwright-test/reporter-blob.spec.ts](tests/playwright-test/reporter-blob.spec.ts)

</details>



This page documents Playwright's advanced reporting infrastructure focused on:

- The **BlobReporter** which produces ZIP archives containing serialized test execution events and their attachments.
- The **TeleReporterEmitter** and **TeleReporterReceiver** for JSON event serialization and replay.
- The **createMergedReport** function and its patchers which merge blob reports produced by multiple distributed shards into unified reports.

For context on standard reporters, see [6.2 Built-in Reporters](), and for the popular HTML output see [6.1 HTML Reporter]().

---

## Purpose

Modern CI systems often shard test suites across multiple machines or processes to reduce total runtime. Each shard runs a subset of tests producing an independent **blob report**. This blob is a `.zip` archive with compressed, newline-delimited JSON event logs plus attachments like screenshots or traces.

Later, these blob reports are merged to reconstruct a coherent global test run report, suitable for downstream reporters like HTML or JSON formats. This page explains the internal machinery enabling this:

- How **BlobReporter** captures and archives event streams.
- How **TeleReporterEmitter** generates JSON events during a test run.
- How **TeleReporterReceiver** replays JSON events to replay the run.
- How **createMergedReport** merges multiple blobs and applies event patchers to create a unified report.

---

## High-Level Data Flow

```mermaid
flowchart TD
    subgraph "Shard 1"
        S1_TEST["Test runner process"]
        S1_BLOB["BlobReporter\n(blob.ts)"]
        S1_EMITTER["TeleReporterEmitter\n(teleEmitter.ts)"]
        S1_ZIP["report-1.zip\n(report.jsonl + resources/)"]
        S1_TEST --> S1_BLOB
        S1_BLOB -->|"extends"| S1_EMITTER
        S1_EMITTER -->|"JsonEvent[] events"| S1_BLOB
        S1_BLOB --> S1_ZIP
    end

    subgraph "Shard N"
        SN_TEST["Test runner process"]
        SN_BLOB["BlobReporter"]
        SN_ZIP["report-N.zip"]
        SN_TEST --> SN_BLOB
        SN_BLOB --> SN_ZIP
    end

    subgraph "merge-reports CLI"
        MERGE["createMergedReport()\n(merge.ts)"]
        RECV["TeleReporterReceiver\n(teleReceiver.ts)"]
        MUX["Multiplexer\n(multiplexer.ts)"]
        REPORTER["Downstream reporters\n(HTML / JSON / List / Blob)"]
        S1_ZIP --> MERGE
        SN_ZIP --> MERGE
        MERGE -->|"patched JsonEvent stream"| RECV
        RECV --> MUX
        MUX --> REPORTER
    end
```

**Explanation:**  
- During test execution on each shard, a `BlobReporter` collects events via the `TeleReporterEmitter` interface and stores them in memory. On test end, it writes a `.zip` containing a `report.jsonl` (stream of JSON events) and attachments under `resources/` into a shard-specific file like `report-1.zip`.  
- Later, the merging CLI unzips all shard reports, processes events through the `TeleReporterReceiver`, applies patchers to avoid collisions, and fans out events to any configured downstream reporters via a `Multiplexer`.

Sources: [packages/playwright/src/reporters/blob.ts:38-144](), [packages/playwright/src/reporters/teleEmitter.ts:33-183](), [packages/playwright/src/isomorphic/teleReceiver.ts:243-249,259-567](), [packages/playwright/src/reporters/merge.ts:49-118]()

---

## BlobReporter

**File location:** [packages/playwright/src/reporters/blob.ts]()

`BlobReporter` extends the `TeleReporterEmitter` class to produce a self-contained ZIP archive containing the full test report stream and attachments.

### Overview

- Acts as a buffered sink for all lifecycle events serialized to JSON.
- On `onEnd`, flushes buffered JSON events and the referenced attachments to a `.zip` file.
- Supports sharded runs by naming output files like `report-{shardNumber}.zip`.
- Adds metadata about the user agent, shard info, and serialization format version.

### Key Responsibilities

| Responsibility                       | Implementation Details                                                                                      |
|------------------------------------|-------------------------------------------------------------------------------------------------------------|
| Buffer lifecycle events in memory  | Constructor passes an in-memory array as the event sink to `TeleReporterEmitter` [blob.ts:38-46]()           |
| Emit blob metadata event first      | Pushes `onBlobReportMetadata` event in `onConfigure` before delegating [blob.ts:53-69]()                    |
| Rewrite attachment paths            | `_serializeAttachments` replaces original file paths with stable `resources/<sha1>.<ext>` names [blob.ts:131-143]() |
| Avoid file path collisions across shards | Uses a per-instance `_salt` GUID to compute unique sha1 suffixes for attachments [blob.ts:50](), [blob.ts:134-136]() |
| No support for `onTestPaused`       | Override `onTestPaused` as a no-op—it’s only meaningful for interactive reporters [blob.ts:71-74]()          |
| Output file naming scheme           | Generates file names `report.zip` or `report-<shard>.zip`, with shard number zero-padded [blob.ts:120-128]()  |

### Output ZIP archive structure

```
report-1.zip
├── report.jsonl          ← newline-delimited JSON events stream
└── resources/
    ├── <sha1>.png        ← screenshot, trace, and other attachment files
    └── <sha1>.zip
```

The `report.jsonl` contains newline-delimited JSON lines (`JsonEvent` objects) representing all lifecycle and test events.

### Blob Report Metadata

The first event emitted in `report.jsonl` is an `onBlobReportMetadata` event signaling the format and shard context:

| Field       | Description                                                                                     |
|-------------|------------------------------------------------------------------------------------------------|
| `version`   | Blob report format version (currently 2)                                                      |
| `userAgent` | String identifying Playwright version and environment for diagnostics                          |
| `name`      | Optional bot or agent name (from `PWTEST_BOT_NAME` env variable)                               |
| `shard`     | Object describing current shard `{ current: number, total: number }` if sharding is enabled    |
| `pathSeparator` | The filesystem path separator character (`/` or `\`) from the shard machine                   |

Sources: [packages/playwright/src/reporters/blob.ts:36-65](), [packages/playwright/src/isomorphic/teleReceiver.ts:245-251]()

---

## TeleReporterEmitter

**File location:** [packages/playwright/src/reporters/teleEmitter.ts]()

`TeleReporterEmitter` is a `ReporterV2` implementation that serializes test runner lifecycle calls to a stream of structured JSON events (`JsonEvent[]`) and sends them to a provided message sink function.

It is the base class used by `BlobReporter` for event serialization, and also by UI modes streaming over WebSocket.

### Behavior

- Converts all reporter lifecycle callbacks (`onBegin`, `onTestStart`, `onStepEnd`, etc.) to a corresponding `JsonEvent` object.
- Relativizes file paths in emitted events to the root directory (`config.rootDir`) before emission.
- Supports options to omit outputs or buffers for optimized streams (e.g., UI mode).

### Lifecycle Event → JSON Event Mapping

| Method name       | JsonEvent method emitted      |
|-------------------|-------------------------------|
| `onConfigure`     | `onConfigure`                 |
| `onBegin`         | multiple `onProject` + `onBegin` |
| `onTestBegin`     | `onTestBegin`                 |
| `onStepBegin`     | `onStepBegin`                 |
| `onStepEnd`       | `onStepEnd` + incremental attachments |
| `onTestEnd`       | `onTestEnd` + incremental attachments |
| `onStdOut` / `onStdErr` | `onStdIO`                |
| `onError`         | `onError`                    |
| `onEnd`           | `onEnd`                      |

### File paths relativization

- Paths of attachments and config file references are made relative to `config.rootDir`.
- `TeleReporterReceiver` will re-apply absolute paths when replaying events.

Sources: [packages/playwright/src/reporters/teleEmitter.ts:33-183]()

---

## JsonEvent Format

**File location:** [packages/playwright/src/isomorphic/teleReceiver.ts:136-241]()

All reporter lifecycle events are serialized as `JsonEvent` objects with this general structure:

```ts
{
  method: string,
  params: object | undefined
}
```

The type union `JsonEvent` covers all possible event kinds:

- `onBlobReportMetadata`
- `onConfigure`
- `onProject`
- `onBegin`
- `onTestBegin`
- `onStepBegin`
- `onStepEnd`
- `onTestEnd`
- `onAttach`
- `onStdIO`
- `onError`
- `onEnd`
- `onExit`

### Diagram: JsonEvent type hierarchy

```mermaid
graph LR
    JsonEvent["JsonEvent (union)"]
    JsonEvent --> E1["JsonOnBlobReportMetadataEvent\nmethod: onBlobReportMetadata"]
    JsonEvent --> E2["JsonOnConfigureEvent\nmethod: onConfigure\nparams: JsonConfig"]
    JsonEvent --> E3["JsonOnProjectEvent\nmethod: onProject\nparams: JsonProject"]
    JsonEvent --> E4["JsonOnBeginEvent\nmethod: onBegin"]
    JsonEvent --> E5["JsonOnTestBeginEvent\nmethod: onTestBegin\nparams: testId + JsonTestResultStart"]
    JsonEvent --> E6["JsonOnTestEndEvent\nmethod: onTestEnd\nparams: JsonTestEnd + JsonTestResultEnd"]
    JsonEvent --> E7["JsonOnStepBeginEvent\nmethod: onStepBegin"]
    JsonEvent --> E8["JsonOnStepEndEvent\nmethod: onStepEnd"]
    JsonEvent --> E9["JsonOnAttachEvent\nmethod: onAttach\nparams: JsonTestResultOnAttach"]
    JsonEvent --> E10["JsonOnStdIOEvent\nmethod: onStdIO"]
    JsonEvent --> E11["JsonOnErrorEvent\nmethod: onError"]
    JsonEvent --> E12["JsonOnEndEvent\nmethod: onEnd\nparams: JsonFullResult"]
    JsonEvent --> E13["JsonOnExitEvent\nmethod: onExit"]
```

Sources: [packages/playwright/src/isomorphic/teleReceiver.ts:136-241]()

---

## TeleReporterReceiver

**File location:** [packages/playwright/src/isomorphic/teleReceiver.ts:259-567]()

`TeleReporterReceiver` is the dual to `TeleReporterEmitter`. It receives a **stream** of `JsonEvent` objects (via `dispatch(event)`) and replays them by calling the corresponding methods on a downstream `ReporterV2` instance.

### Main responsibilities

- Reconstructs the full suite and test case tree from `onProject` and `onBegin` events.
- Keeps internal maps for tests by `testId`.
- Converts relative paths in attachments and config back to absolute using a `resolvePath` callback.
- Supports options to merge multiple shards' projects/tests by name (`mergeProjects`, `mergeTestCases`).
- Applies optional overrides for config to unify sharded runs.
- Supports "watch mode" semantics clearing prior runs when tests restart.

### Internal state (selected)

| Field        | Purpose                                   |
|--------------|-------------------------------------------|
| `_rootSuite` | Root TeleSuite object representing all suites |
| `_tests`     | Map from `testId` to TeleTestCase for fast lookup |
| `_config`    | The reconstructed full test config object |

### Construction options

| Option                        | Behavior                                                  |
|-------------------------------|-----------------------------------------------------------|
| `mergeProjects`                | Merge project suites by name, avoiding duplicates         |
| `mergeTestCases`               | Merge tests within suites by title                         |
| `resolvePath`                 | Callback to convert relative paths to absolute on the merge side |
| `configOverrides`             | Override config fields for merged run                      |
| `clearPreviousResultsWhenTestBegins` | Clear previous test results on rerun (useful for watch mode) |

Sources: [packages/playwright/src/isomorphic/teleReceiver.ts:251-567]()

---

## createMergedReport

**File location:** [packages/playwright/src/reporters/merge.ts:49-118]()

The `createMergedReport` function is the main bridge for the `merge-reports` CLI command to consolidate multiple shard blob reports into one unified report.

### Workflow Steps

1. **Discover shard report files** in the specified directory by scanning for `.zip` files [merge.ts:60]().

2. **Create downstream reporters** configured by the user (e.g., HTML, JSON) and wrap them in a `Multiplexer` [merge.ts:49-76]().

3. **Extract and parse JSON event streams** from each shard's `report.jsonl` inside its `.zip` using `extractAndParseReports` (internal to `merge.ts`) [merge.ts:63]().

4. **Apply event patchers** to modify events, fixing attachments paths, prefixing error messages, and offsetting worker indices to avoid collisions [merge.ts:91-108]().

5. **Dispatch events** through a `TeleReporterReceiver` instance in the proper order:
   - `prologue` (common events)
   - per-shard events (patched)
   - `epilogue` (final events)
   
   This triggers all downstream reporters to react as if one unified test run had occurred.

6. **Return a summary status string** ('passed' or 'failed') based on reporter errors, not test failure status [merge.ts:49-118]().

### Execution Flow Diagram for `createMergedReport`

```mermaid
sequenceDiagram
    participant CLI as "merge-reports CLI"
    participant CMR as "createMergedReport()"
    participant ME as "mergeEvents()"
    participant RECV as "TeleReporterReceiver"
    participant MUX as "Multiplexer"

    CLI->>CMR: createMergedReport(config, dir, reporters)
    CMR->>ME: mergeEvents(dir, shardFiles, stringPool)
    ME-->>CMR: prologue / reports[] / epilogue
    CMR->>RECV: dispatch(prologue events)
    loop "for each shard report"
        CMR->>RECV: dispatch(test events with patches applied)
    end
    CMR->>RECV: dispatch(epilogue events)
    RECV->>MUX: onBegin / onTestBegin / ... / onEnd
    MUX->>MUX: fan-out to each downstream reporter
```

Sources: [packages/playwright/src/reporters/merge.ts:49-118]()

---

## Event Patchers

Before passing events from each shard into the `TeleReporterReceiver`, `createMergedReport` applies a chain of `JsonEventPatchers` to adjust paths, error messages, and worker indexes.

```mermaid
flowchart LR
    RAW["raw JsonEvent[]"]
    P1["AttachmentPathPatcher\n(resolve resource paths)"]
    P2["GlobalErrorPatcher\n(prefix onError messages)"]
    P3["WorkerIndexPatcher\n(offset workerIndex)"]
    PATCHED["patched JsonEvent[]"]

    RAW --> P1 --> P2 --> P3 --> PATCHED
```

### Patchers Overview

| Class                   | Purpose                                                                           |
|-------------------------|-----------------------------------------------------------------------------------|
| `AttachmentPathPatcher` | Fixes attachment paths prefixing the extracted resource directory                |
| `GlobalErrorPatcher`    | Prefixes `onError` message text with shard name or test tags for easier diagnosis |
| `WorkerIndexPatcher`    | Offsets `workerIndex` values by shard so indices are globally unique across shards |

Sources: [packages/playwright/src/reporters/merge.ts:91-107]()

---

## String Interning

To optimize memory usage during merging especially for large reports with many repeated strings, `createMergedReport` uses:

- A `StringInternPool` that manages interned string references.
- `JsonStringInternalizer` that walks the event JSON tree replacing string duplicates with shared references.

This reduces overhead and speeds up JSON event processing.

Sources: [packages/playwright/src/reporters/merge.ts:52-98]()

---

## Relationship to Other Components

```mermaid
graph TD
    BR["BlobReporter\n(blob.ts)"]
    TRE["TeleReporterEmitter\n(teleEmitter.ts)"]
    TRR["TeleReporterReceiver\n(teleReceiver.ts)"]
    CMR["createMergedReport()\n(merge.ts)"]
    MUX["Multiplexer\n(multiplexer.ts)"]
    RV2["ReporterV2 interface"]
    DOWNSTREAM["Downstream reporters\n(HtmlReporter / JSONReporter / etc.)"]

    BR -->|"extends"| TRE
    TRE -->|"implements"| RV2
    TRR -->|"calls"| RV2 downstream
    CMR -->|"creates"| TRR
    CMR -->|"creates"| MUX
    MUX -->|"implements"| RV2
    MUX -->|"fans out to"| DOWNSTREAM
```

This diagram shows the architectural coupling of the blob reporting and merging components with the reporter interface and multiplexing.

Sources: [packages/playwright/src/reporters/blob.ts:38-38](), [packages/playwright/src/reporters/teleEmitter.ts:33-33](), [packages/playwright/src/isomorphic/teleReceiver.ts:259-259](), [packages/playwright/src/reporters/merge.ts:49-52]()

---

# Summary

The **BlobReporter** subsystem in Playwright enables robust aggregation of test results across distributed or sharded test runs using a newline-delimited JSON event stream inside ZIP archives. The **TeleReporterEmitter** serializes reporter lifecycle calls into these events, which are stored alongside binary attachments. The **merge-reports** command drives **createMergedReport** to extract all shard blobs, apply event patchers to resolve collisions, and replay the combined event stream via a **TeleReporterReceiver** backed by a **Multiplexer** of downstream reporters.

This design ensures that Playwright can scale test runs across machines and produce coherent merged reports in formats familiar to users, like HTML or JUnit XML.

---

# References for Further Reading

- BlobReporter implementation: [packages/playwright/src/reporters/blob.ts]()
- TeleReporterEmitter implementation: [packages/playwright/src/reporters/teleEmitter.ts]()
- TeleReporterReceiver and JsonEvent types: [packages/playwright/src/isomorphic/teleReceiver.ts]()
- Report merging and patchers: [packages/playwright/src/reporters/merge.ts]()
- Multiplexer and ReporterV2 interface: [packages/playwright/src/reporters/multiplexer.ts]()

---

# End of Page 6.3: Blob Reporter and Report Merging

---

# Page: CI/CD and Release Management

# CI/CD and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/download-artifact/action.yml](.github/actions/download-artifact/action.yml)
- [.github/actions/run-test/action.yml](.github/actions/run-test/action.yml)
- [.github/actions/upload-blob-report/action.yml](.github/actions/upload-blob-report/action.yml)
- [.github/workflows/create_test_report.yml](.github/workflows/create_test_report.yml)
- [.github/workflows/infra.yml](.github/workflows/infra.yml)
- [.github/workflows/pr-ci-triage.yml](.github/workflows/pr-ci-triage.yml)
- [.github/workflows/tests_bidi.yml](.github/workflows/tests_bidi.yml)
- [.github/workflows/tests_mcp.yml](.github/workflows/tests_mcp.yml)
- [.github/workflows/tests_primary.yml](.github/workflows/tests_primary.yml)
- [.github/workflows/tests_secondary.yml](.github/workflows/tests_secondary.yml)
- [.github/workflows/triage_linux.yml](.github/workflows/triage_linux.yml)
- [.github/workflows/triage_mac.yml](.github/workflows/triage_mac.yml)
- [.github/workflows/triage_win.yml](.github/workflows/triage_win.yml)
- [tests/android/playwright.config.ts](tests/android/playwright.config.ts)
- [tests/bidi/csvReporter.ts](tests/bidi/csvReporter.ts)
- [tests/bidi/playwright.config.ts](tests/bidi/playwright.config.ts)
- [tests/config/testMode.ts](tests/config/testMode.ts)
- [tests/config/testModeFixtures.ts](tests/config/testModeFixtures.ts)
- [tests/electron/playwright.config.ts](tests/electron/playwright.config.ts)
- [tests/installation/playwright.config.ts](tests/installation/playwright.config.ts)
- [tests/library/playwright.config.ts](tests/library/playwright.config.ts)
- [tests/mcp/playwright.config.ts](tests/mcp/playwright.config.ts)
- [tests/playwright-test/playwright.config.ts](tests/playwright-test/playwright.config.ts)
- [tests/webview/playwright.config.ts](tests/webview/playwright.config.ts)

</details>



This document provides an overview of Playwright's continuous integration (CI), testing infrastructure, and release management processes. It introduces the key GitHub Actions workflows that sustain code quality, orchestrate multi-platform browser testing, automate browser dependency rolling, and publish Playwright releases across npm, Docker registries, and language binding repositories.

For detailed descriptions of test execution, release publishing, and cross-language coordination, see the following linked child pages:
- [Test Workflows](#7.1)
- [Release and Distribution](#7.2)
- [Cross-Language Synchronization](#7.3)

---

## Overview

Playwright’s CI/CD infrastructure is implemented entirely using GitHub Actions workflows and reusable composite actions. The system spans multiple coordinated domains:

- **Automated Testing**: Runs comprehensive tests across a broad matrix of operating systems, browsers, and Node.js versions.
- **Release Management**: Publishes npm packages, Docker images, Trace Viewer deployments, and browser driver artifacts.
- **Browser Dependency Rolling**: Automates updating bundled browser revisions via dedicated workflows.
- **MCP Validation**: Executes dedicated tests for the Model Context Protocol backend.
- **Automated Maintenance**: Includes test flake fixing and issue triage workflows.

### High-Level Workflow Architecture

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        TestsPrimary["tests_primary.yml"]
        TestsSecondary["tests_secondary.yml"]
        TestsMCP["tests_mcp.yml"]
        CreateReport["create_test_report.yml"]
        Triages["triage workflows"]
    end
    
    subgraph "Reusable Composite Actions"
        RunTest["run-test (composite)"]
        UploadBlob["upload-blob-report (action)"]
        DownloadArtifact["download-artifact (action)"]
    end
    
    subgraph "Post-Processing Tools"
        MergeReports["playwright merge-reports"]
        PostComment["postReportComment (tests/config/postReportComment.ts)"]
    end

    TestsPrimary -- "uses" --> RunTest
    TestsSecondary -- "uses" --> RunTest
    TestsMCP -- "uses" --> RunTest

    RunTest -- "triggers" --> UploadBlob
    UploadBlob -- "uploads" --> Artifacts["blob-report-* GitHub Artifacts"]
    
    Artifacts -- "consumed by" --> CreateReport
    CreateReport -- "downloads via" --> DownloadArtifact
    CreateReport -- "executes" --> MergeReports
    CreateReport -- "calls" --> PostComment
    PostComment -- "updates" --> PR["GitHub Pull Request Comment"]
    
    CreateReport -- "signals" --> Triages
```

This diagram maps major workflows to code-centric entities such as the reusable `run-test` composite action ([.github/actions/run-test/action.yml](#)), the `upload-blob-report` action, blob report artifacts produced by test jobs, and the aggregate reporting workflow `create_test_report.yml` that runs merging and PR status updating ([.github/workflows/create_test_report.yml](#), [tests/config/postReportComment.js](#)).

---

## Test Execution Strategy

Playwright’s test workflows target a comprehensive coverage matrix across operating systems, browser engines, and Node.js versions ensuring stability and quality for diverse user environments. The tests exercise both the core API and extended features including tracing, driver mode, Android support, and web component tests.

**Primary Characteristics:**

- **Primary Test Workflow (`tests_primary.yml`)**:  
  Executes on Linux Ubuntu 22.04 (including ARM variants) with Chromium, Firefox, and WebKit browsers. Tests run on Node.js versions 20, 22, 24, and 26. Includes VSCode extension test suite and sharded test runs for parallelism. Utilizes the reusable `run-test` composite action to install browsers and execute commands like `npm run test` and `npm run ttest` ([.github/workflows/tests_primary.yml:33-183]()).

- **Secondary Test Workflow (`tests_secondary.yml`)**:  
  Runs on macOS (Intel and ARM) and Windows for Chromium, Firefox, and WebKit. Covers scenarios such as tracing features (`PWTEST_TRACE=1`), driver mode tests, Android tests, and package installation testing on various Node.js versions. Also employs the `run-test` action ([.github/workflows/tests_secondary.yml:22-131]()).

- **Test Sharding and Report Uploads**:  
  Tests are sharded using the `--shard` parameter, with shard weights balancing test execution time across shards. Each shard produces a "blob" report serialized format containing detailed test results and artifacts. The reusable `run-test` composite action uploads these reports as GitHub artifacts for downstream aggregation ([.github/actions/run-test/action.yml:1-84]()).

- **Blob Reports**:  
  Blob reports enable decoupled parallel test execution and later unified result merging for consistent reporting and failure detection ([.github/workflows/create_test_report.yml](#)).

### Test Matrix and Commands Illustration

```mermaid
graph TB
    subgraph OperatingSystems
        Ubuntu["Ubuntu 22.04 / 24.04"]
        MacOS["macOS 14 / 15 (Intel & ARM)"]
        Windows["Windows Latest"]
    end
    
    subgraph Browsers
        Chromium["chromium"]
        Firefox["firefox"]
        WebKit["webkit"]
    end

    subgraph NodeVersions
        Node20["Node 20"]
        Node22["Node 22"]
        Node24["Node 24"]
        Node26["Node 26"]
    end

    subgraph TestCommands
        TestCmd["npm run test"]
        ShardedTests["npm run ttest -- --shard=x/y"]
        CompiledTests["npm run ctest"]
        MCPTests["npm run test-mcp"]
    end

    Ubuntu --> Chromium & Firefox & WebKit
    MacOS --> Chromium & Firefox & WebKit
    Windows --> Chromium & Firefox & WebKit

    Chromium --> Node20 & Node22 & Node24 & Node26
    Firefox --> Node20
    WebKit --> Node20

    MacOS --> TestCmd & ShardedTests
    Ubuntu --> TestCmd
    Windows --> CompiledTests
```

For a deep dive into test run configuration, shard balancing, the reusable test action, and blob report aggregation, see [Test Workflows](#7.1).

---

## Release and Distribution

Playwright's release automation handles publishing artifacts across several channels and distribution formats.

- **NPM Package Publishing**: Automated workflows build and publish Playwright packages to npm under various tags (`@next`, `@beta`, `@latest`). These workflows execute version management, changelog updates, and package publishing.

- **Docker Image Creation and Publishing**: Official Docker images for supported Linux distros and languages are built and published to Microsoft Artifact Registry. Several Dockerfiles manage specific environments and browser dependencies ([docs/src/docker.md](#)).

- **Browser Revision Rolling**: The `roll_browser_into_playwright.yml` workflow automatically updates the bundled browser revisions in the repository by creating PRs when new upstream versions are available ([.github/workflows/roll_browser_into_playwright.yml](#)).

- **Trace Viewer Deployment**: The Trace Viewer web app is deployed to a dedicated subdomain with continuous delivery pipelines managed via actions.

- **Playwright Driver and Internal Packages**: Specialized workflows build, test, and publish the Playwright Driver and other foundational components.

Details on workflow configurations, Dockerfiles, rolling updates automation, and publishing mechanics are documented in [Release and Distribution](#7.2).

---

## Blob Report Aggregation

Playwright tests produce detailed "blob" reports for each shard and environment. These reports are uploaded as GitHub Artifacts after each test job.

The `create_test_report.yml` workflow triggers upon completion of test workflows (`tests 1`, `tests 2`, MCP, etc.). It downloads all blob report artifacts using a dedicated download action, merges them using the `playwright merge-reports` CLI, and generates a unified HTML report viewable in the browser. This workflow also posts status updates and comments on the pull request if test failures are detected and triage is allowed.

This mechanism ensures comprehensive test results aggregation despite extensive parallelization.

```mermaid
sequenceDiagram
    participant TestJobs as RunTest jobs
    participant Upload as upload-blob-report
    participant GitHub as GitHub Actions Artifacts
    participant CreateReportWF as create_test_report.yml
    participant MergeCmd as npx playwright merge-reports
    participant PostComment as postReportComment
    participant PR as GitHub Pull Request

    TestJobs->>Upload: upload blob-report-*
    Upload->>GitHub: publish artifacts
    GitHub->>CreateReportWF: trigger on workflow_run completion
    CreateReportWF->>GitHub: download all artifacts
    CreateReportWF->>MergeCmd: merge reports
    CreateReportWF->>PostComment: post report comment
    PostComment->>PR: update PR with test results
```

Sources: [.github/workflows/create_test_report.yml:1-121](), [.github/actions/upload-blob-report/action.yml:1-28](), [.github/actions/run-test/action.yml:30-84]()

---

## Cross-Language Synchronization

Playwright maintains consistent API surfaces across JavaScript, Python, Java, and .NET language bindings.

- The `pr_check_client_side_changes` workflow detects changes to client-side TypeScript API files or documentation.
- Upon detection, it automatically creates tracking issues or updates them in the Python, Java, and .NET binding repositories to ensure language ports remain in sync.
- Maintains multi-language documentation and release notes consistency.

For an in-depth explanation of this workflow and associated documentation practices, refer to [Cross-Language Synchronization](#7.3).

---

## Summary

Playwright’s CI/CD encompasses:

- Extensive, parallelized cross-browser, cross-platform testing with detailed shard management and artifact reporting.
- Automated, multi-channel release management including npm packages, Docker images, and browser revision updates.
- Structured aggregation of distributed test results into unified reports and PR feedback.
- Cross-language API change detection and synchronization workflows to maintain coherent SDKs and docs.

---

## Navigation to Related Topics

For detailed technical descriptions on these subjects, please visit:

- [Test Workflows](#7.1)  
  Deep dive into primary and secondary test workflows, reusable testing actions, configuration files per suite, sharding strategy, flakiness dashboard, and blob report aggregation.

- [Release and Distribution](#7.2)  
  Documentation of publishing workflows for npm, Docker, trace viewer deployment, the driver, and browser revision rolling automation with Dockerfile details.

- [Cross-Language Synchronization](#7.3)  
  Details on API change detection workflows, issue creation in language binding repos, and management of multi-language documentation and release notes.

---

Sources:  
[.github/workflows/tests_primary.yml:33-183](),  
[.github/workflows/tests_secondary.yml:22-131](),  
[.github/actions/run-test/action.yml:1-84](),  
[.github/workflows/create_test_report.yml:1-121](),  
[tests/config/postReportComment.js:1-120](),  
[.github/workflows/tests_mcp.yml:1-55](),  
[.github/workflows/infra.yml:1-58]()

---

# Page: Test Workflows

# Test Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/download-artifact/action.yml](.github/actions/download-artifact/action.yml)
- [.github/actions/run-test/action.yml](.github/actions/run-test/action.yml)
- [.github/actions/upload-blob-report/action.yml](.github/actions/upload-blob-report/action.yml)
- [.github/workflows/create_test_report.yml](.github/workflows/create_test_report.yml)
- [.github/workflows/infra.yml](.github/workflows/infra.yml)
- [.github/workflows/tests_bidi.yml](.github/workflows/tests_bidi.yml)
- [.github/workflows/tests_mcp.yml](.github/workflows/tests_mcp.yml)
- [.github/workflows/tests_primary.yml](.github/workflows/tests_primary.yml)
- [.github/workflows/tests_secondary.yml](.github/workflows/tests_secondary.yml)
- [docs/src/ci-intro.md](docs/src/ci-intro.md)
- [docs/src/ci.md](docs/src/ci.md)
- [docs/src/docker.md](docs/src/docker.md)
- [docs/src/test-sharding-js.md](docs/src/test-sharding-js.md)
- [docs/src/test-snapshots-js.md](docs/src/test-snapshots-js.md)
- [packages/playwright/src/common/suiteUtils.ts](packages/playwright/src/common/suiteUtils.ts)
- [packages/playwright/src/runner/testGroups.ts](packages/playwright/src/runner/testGroups.ts)
- [tests/android/playwright.config.ts](tests/android/playwright.config.ts)
- [tests/bidi/csvReporter.ts](tests/bidi/csvReporter.ts)
- [tests/bidi/playwright.config.ts](tests/bidi/playwright.config.ts)
- [tests/config/testMode.ts](tests/config/testMode.ts)
- [tests/config/testModeFixtures.ts](tests/config/testModeFixtures.ts)
- [tests/electron/playwright.config.ts](tests/electron/playwright.config.ts)
- [tests/installation/playwright.config.ts](tests/installation/playwright.config.ts)
- [tests/library/playwright.config.ts](tests/library/playwright.config.ts)
- [tests/mcp/playwright.config.ts](tests/mcp/playwright.config.ts)
- [tests/playwright-test/playwright.config.ts](tests/playwright-test/playwright.config.ts)
- [tests/playwright-test/reporter-preprocess.spec.ts](tests/playwright-test/reporter-preprocess.spec.ts)
- [tests/playwright-test/shard.spec.ts](tests/playwright-test/shard.spec.ts)
- [tests/playwright-test/shuffle.spec.ts](tests/playwright-test/shuffle.spec.ts)
- [tests/webview/playwright.config.ts](tests/webview/playwright.config.ts)

</details>





This page documents the GitHub Actions workflows that run Playwright's automated test suite on every push and pull request. It covers the primary test workflows (`tests_primary.yml`, `tests_secondary.yml`, `tests_mcp.yml`, `tests_bidi.yml`), the reusable `run-test` composite action, the per-suite `playwright.config.ts` files under `tests/`, how tests are sharded across operating systems and browser engines, flakiness dashboard uploads, and the `create_test_report` workflow that aggregates blob reports from all shards into a single HTML report.

---

## Workflow Trigger Model

The primary test workflows share similar trigger logic: they fire on `push` to `main` or `release-*` branches, and on `pull_request` against those branches with specific path filters.

- **tests 1** (`tests_primary.yml`): Excludes pull request paths under `browser_patches/`, `docs/`, `packages/extension/`, `packages/playwright-core/src/server/bidi/`, `packages/playwright-core/src/tools/`, `tests/bidi/`, `tests/extension/`, and `tests/mcp/` [[.github/workflows/tests_primary.yml:1-21]]().
- **tests 2** (`tests_secondary.yml`): Triggers on push and labeled pull requests (specifically `CQ1`) [[.github/workflows/tests_secondary.yml:1-13]](), [[.github/workflows/tests_secondary.yml:25-37]]().
- **MCP** (`tests_mcp.yml`): Targets the Model Context Protocol implementation, excluding unrelated paths like `browser_patches/` or `docs/` [[.github/workflows/tests_mcp.yml:1-24]]().
- **tests BiDi** (`tests_bidi.yml`): Triggers on `workflow_dispatch`, `schedule` (midnight daily), or PRs affecting the BiDi server or tests [[.github/workflows/tests_bidi.yml:1-19]]().

For pull requests, concurrency groups keyed on `github.workflow` + `github.head_ref` (or `run_id` for pushes) with `cancel-in-progress: true` ensure runner efficiency [[.github/workflows/tests_primary.yml:22-26]](), [[.github/workflows/tests_mcp.yml:20-24]]().

Sources: [[.github/workflows/tests_primary.yml:1-26]](), [[.github/workflows/tests_secondary.yml:1-37]](), [[.github/workflows/tests_mcp.yml:1-24]](), [[.github/workflows/tests_bidi.yml:1-19]]()

---

## The `run-test` Composite Action

All test jobs delegate to the reusable composite action defined at `.github/actions/run-test/action.yml`. This action standardizes Node.js environment setup, browser installation, test execution, and result reporting across workflows and jobs.

### Action Inputs

| Input               | Required | Default | Description                                                            |
|---------------------|----------|---------|------------------------------------------------------------------------|
| `command`           | yes      | —       | Full shell command to execute the tests [[.github/actions/run-test/action.yml:7-9]]() |
| `node-version`      | no       | `22`    | Node.js version to install for tests [[.github/actions/run-test/action.yml:10-13]]()    |
| `browsers-to-install` | no       | `''`    | Space-separated list passed to `npx playwright install --with-deps` [[.github/actions/run-test/action.yml:14-17]]() |
| `bot-name`          | yes      | —       | Unique identifier for the job instance, used as `PW_TAG` env var [[.github/actions/run-test/action.yml:18-20]]() |
| `shard-index`       | no       | `0`     | Numeric shard index for use in blob report naming [[.github/actions/run-test/action.yml:21-24]]() |
| `setup-command`     | no       | —       | Extra shell command to run before tests [[.github/actions/run-test/action.yml:4-6]]() |
| `shell`             | no       | `bash`  | Shell program to run the tests ([[.github/actions/run-test/action.yml:25-28]]())       |

### Execution Flow

The action performs the following sequence:

```mermaid
flowchart TD
    A["actions/setup-node@v6\n(inputs.node-version)"]
    C["npm ci"]
    D["npm run build"]
    E["npx playwright install --with-deps\n(inputs.browsers-to-install)"]
    F{"inputs.shell == bash?"}
    G["xvfb-run --auto-servernum --server-args=\"-screen 0 1280x960x24\"\n$inputs.command (Linux) OR $inputs.command (non-Linux)"]
    H["$inputs.command\n(run with specified shell)"]
    I["azure/login\n(only on push to microsoft/playwright)"]
    J["./utils/upload_flakiness_dashboard.sh\nupload ./test-results/report.json"]
    K["upload-blob-report action\nartifact: blob-report-$bot-name-$shard-index"]
    
    A --> C --> D --> E --> F
    F -- "true" --> G --> I
    F -- "false" --> H --> I
    I --> J --> K
```

The Linux test command runs inside `xvfb-run` to provide a virtual framebuffer for headed browsers. The Azure login and flakiness dashboard upload happen only on `push` events to the main Playwright repository [[.github/actions/run-test/action.yml:33-102]]().

Sources: [[.github/actions/run-test/action.yml:1-102]]()

---

## Tests Sharding and Projects via Per-suite `playwright.config.ts`

Each test suite under `tests/` defines its own `playwright.config.ts` file that configures the test runner behavior, test directories, projects, and reporter setup. This enables tailored configurations per test domain and efficient sharding.

### Key Examples

#### `tests/library/playwright.config.ts`

- Defines projects for each browser engine (`chromium`, `firefox`, `webkit`), split into test directories `library` and `page`.
- Sets environment variables and reporters including `dot`, `blob`, and a custom `parquetReporter` on CI runs.
- Supports video and trace recording toggled via environment variables.
- Uses browser-specific executable paths optionally from environment variables (e.g., `CRPATH`, `FFPATH`) [[tests/library/playwright.config.ts:18-126]]().

#### `tests/bidi/playwright.config.ts`

- Focused on Browser BiDirectional (BiDi) protocol tests.
- Supports different browser channels, such as `bidi-chromium` and Firefox nightlies.
- Uses reporters including `blob`, `json`, `csv`, and a custom `expectationReporter`.
- Explicitly sets Firefox user preferences required for BiDi [[tests/bidi/playwright.config.ts:17-136]]().

#### Other Suites

- `tests/mcp/playwright.config.ts` for MCP tests, defining projects for multiple browsers and including additional `blob` reporters.
- `tests/playwright-test/playwright.config.ts` for core Playwright Test self-tests.
- Other test directories similarly maintain their own configs to specify tests and projects.

---

### Test Projects and Sharding Mechanics

Each `playwright.config.ts` specifies an array of projects with:

- **Name**: e.g., `${browserName}-library`, `${channel}-page`.
- **Test Directory**: points to specific folder like `tests/library` or `tests/page`.
- **Test Ignore Patterns**: to skip other browser tests in single-browser runs.
- **Use Block**: configures Playwright test options like `browserName`, `channel`, `headless`, and trace/video capture.
- **Metadata**: enriches test reports with platform, browser, and mode information.

This configuration enables:

- Running tests in parallel across browsers.
- Running subsets of tests per project, reducing duplicate execution.
- Using environment variables and Node.js CLI args to shard tests within the matrix jobs.

Sources: [[tests/library/playwright.config.ts:1-126]](), [[tests/bidi/playwright.config.ts:1-136]](), [[tests/mcp/playwright.config.ts:1-66]](), [[tests/playwright-test/playwright.config.ts:1-63]]()

---

## Workflow: tests_primary.yml ("tests 1")

This workflow runs core cross-browser, cross-Node.js, and test runner shard matrix tests:

- Runs on `playwright-x64-ubuntu24-64-core` and `playwright-x64-server2025-64-core` runners supporting Ubuntu and Windows.
- Executes tests for all three browsers: Chromium, Firefox, and WebKit.
- Includes a special `test_test_runner` job which shards tests by splitting them into multiple subruns using the `--shard` CLI argument to Playwright Test.
- Uses shard weight balancing via the `PWTEST_SHARD_WEIGHTS` environment variable with ratios like `58:42` or `44:33:23`.
- Runs VSCode extension tests in a special job cloning `playwright-vscode` repository [[.github/workflows/tests_primary.yml:33-210]]().

### Job Matrix Overview

```mermaid
graph TD
    subgraph "test_linux"
        L1["ubuntu-22.04 / chromium / node22"]
        L2["ubuntu-22.04 / firefox / node22"]
        L3["ubuntu-22.04 / webkit / node22"]
        L4["ubuntu-22.04-arm / chromium / node22"]
    end

    subgraph "test_test_runner"
        TRU1["ubuntu-latest / node22 / shard 1 of 2"]
        TRU2["ubuntu-latest / node22 / shard 2 of 2"]
        TRM1["macos-latest / node22 / shard 1 of 2"]
        TRM2["macos-latest / node22 / shard 2 of 2"]
        TRW1["windows-latest / node22 / shard 1 of 3"]
        TRW2["windows-latest / node22 / shard 2 of 3"]
        TRW3["windows-latest / node22 / shard 3 of 3"]
    end

    subgraph "test_vscode_extension"
        VSC["ubuntu-latest / chromium\n(clone playwright-vscode, build + test)"]
    end
```

Sources: [[.github/workflows/tests_primary.yml:33-210]](), [[tests/library/playwright.config.ts:1-126]](), [[tests/bidi/playwright.config.ts:1-136]]()

---

## Workflow: tests_secondary.yml ("tests 2")

This workflow extends platform coverage and adds special-purpose test jobs:

| Job                              | Platforms                       | Command                                                                                   |
|---------------------------------|--------------------------------|-------------------------------------------------------------------------------------------|
| `test_mac`                      | `macos-15-{large, xlarge}` × browsers | `npm run test -- --project=${browser}-*` [[.github/workflows/tests_secondary.yml:23-47]]()        |
| `test_win`                      | `windows-latest` × browsers    | `npm run test -- --project=${browser}-*` (single worker for Firefox) [[.github/workflows/tests_secondary.yml:48-66]]()         |
| `test-package-installations-other-node-versions` | ubuntu-latest × node 20, 24, 26  | `npm run itest` for installation tests [[.github/workflows/tests_secondary.yml:67-101]]()                                |
| `driver_linux`                  | ubuntu-22.04                   | `npm run ctest` with `PWTEST_MODE=driver` for driver tests [[.github/workflows/tests_secondary.yml:102-120]]()      |
| `tracing_linux`                | Ubuntu & browsers               | `npm run test -- --project=${browser}-*` (with `PWTEST_TRACE=1`) [[.github/workflows/tests_secondary.yml:121-148]]() |
| `test_chromium_channels`       | Various OS and Chromium channels| `npm run ctest` with `PWTEST_CHANNEL` env var for channel testing [[.github/workflows/tests_secondary.yml:149-181]]() |

Sources: [[.github/workflows/tests_secondary.yml:23-181]]()

---

## MCP and BiDi Specialized Tests

### MCP Test Workflow (`tests_mcp.yml`)

- Focuses on Model Context Protocol-related tests.
- Runs on Ubuntu, macOS, and Windows for browsers: Chrome, Chromium, Firefox, WebKit, and optionally MS Edge on Windows.
- Runs `npm run test-mcp` with per-project configurations.
- Uses a `blob` reporter to produce reports compatible with blob report aggregation [[.github/workflows/tests_mcp.yml:32-66]](), [[tests/mcp/playwright.config.ts:1-66]]().

### BiDi Test Workflow (`tests_bidi.yml`)

- Tests the BiDi protocol implementation.
- Executes on Ubuntu 24.04 using latest `bidi-chromium` and `moz-firefox-nightly` channels.
- Uses CSV and expectation reporters for test output analysis.
- Uploads CSV and JSON reports as job artifacts for downstream access [[.github/workflows/tests_bidi.yml:25-103]](), [[tests/bidi/playwright.config.ts:44-58]]().

Sources: [[.github/workflows/tests_mcp.yml:32-66]](), [[tests/mcp/playwright.config.ts:1-66]](), [[.github/workflows/tests_bidi.yml:25-103]](), [[tests/bidi/playwright.config.ts:44-58]]()

---

## Flakiness Dashboard Integration

Each job that runs tests via `run-test` may upload results to an Azure-hosted flakiness dashboard. This is conditioned on:

- The workflow event being a `push` on the official microsoft/playwright repository.
- Successful Azure authentication via OIDC (handled by the `azure/login` action with `id-token: write` permission).
- Uploading `./test-results/report.json` produced by `@playwright/test` runners using `./utils/upload_flakiness_dashboard.sh`.

This mechanism helps track flaky tests over time [[.github/actions/run-test/action.yml:83-95]](), [[.github/workflows/tests_primary.yml:53-54]]().

---

## Blob Report Generation and Aggregation

Test suites generate blob reports as compressed archives of test event telemetry. These are uploaded as GitHub artifacts per test job, named by bot name and shard index.

### Blob Report Flow

```mermaid
flowchart LR
    subgraph "Test Job using run-test action"
        T1["Test Execution\n(npm run test, etc.)"]
        T2["blob-report/\nPer shard zip archive"]
        T3["GitHub Artifact Upload\nName: blob-report-BOT_NAME-SHARD_INDEX"]
        T1 --> T2 --> T3
    end

    subgraph "create_test_report.yml workflow"
        D1["Download all blob-report artifacts\n(namePrefix: 'blob-report')"]
        D2["Run merge via\n`npx playwright merge-reports` with merge.config.ts"]
        D3["Generate merged HTML report\n(playwright-report/)"]
        D4["Upload merged report artifact\n(actions/upload-artifact archive: false)"]
        D5["Post results to PR, set commit status\n(via GitHub Script)"]
        D1 --> D2 --> D3 --> D4 --> D5
    end

    T3 -->|"On workflow_run completed"| D1
```

### `create_test_report.yml` Workflow Details

- Triggered on `workflow_run` complete events for `tests 1`, `tests 2`, `tests others`, or `MCP` workflows [[.github/workflows/create_test_report.yml:1-6]]().
- Downloads all per-shard blob reports into a single directory.
- Invokes `npx playwright merge-reports` with `.github/workflows/merge.config.ts` to merge reports and generate a unified HTML dashboard [[.github/workflows/create_test_report.yml:39-41]]().
- Detects failures by scanning the generated markdown report output for failures.
- Uploads the merged HTML report as a non-archived artifact, making it browser-accessible.
- Comments on related pull requests with links to the report and sets GitHub commit statuses accordingly [[.github/workflows/create_test_report.yml:46-121]]().

Sources: [[.github/workflows/create_test_report.yml:1-121]](), [[.github/actions/run-test/action.yml:74-102]]()

---

## Workflow and Action Dependency Overview

The following diagram shows relationships among workflows and the shared `run-test` action and report artifacts.

```mermaid
graph TD
    subgraph "Primary Test Workflows"
        TP[".github/workflows/tests_primary.yml"]
        TS[".github/workflows/tests_secondary.yml"]
        TM[".github/workflows/tests_mcp.yml"]
    end

    RTA[".github/actions/run-test/action.yml"]
    UBR[".github/actions/upload-blob-report/action.yml"]
    CTR[".github/workflows/create_test_report.yml"]
    FD["Azure Flakiness Dashboard"]

    TP --> RTA
    TS --> RTA
    TM --> RTA
    RTA --> UBR
    RTA --> FD
    UBR -->|"workflow_run: completed"| CTR
```

Each test workflow invokes the composite `run-test` action which:

- Installs Node.js and browsers,
- Runs the tests,
- Uploads blob reports,
- Optionally pushes data to the flakiness dashboard.

The blob report upload triggers the downstream `create_test_report` workflow for merging and publishing test results to GitHub [[.github/workflows/tests_primary.yml:58]](), [[.github/workflows/tests_secondary.yml:40]](), [[.github/workflows/tests_mcp.yml:58]](), [[.github/actions/run-test/action.yml:96-102]](), [[.github/workflows/create_test_report.yml:1-121]]()

Sources: [[.github/workflows/tests_primary.yml:33-210]](), [[.github/workflows/tests_secondary.yml:23-181]](), [[.github/workflows/tests_mcp.yml:32-66]](), [[.github/workflows/tests_bidi.yml:25-103]](), [[.github/actions/run-test/action.yml:33-102]](), [[.github/workflows/create_test_report.yml:1-121]]()

---

# Summary

- Playwright employs multiple GitHub workflows to run its automated tests across combinations of operating systems, browsers, Node.js versions, and shards.
- The `run-test` composite action centralizes setup, browser install, test command execution, and artifact uploading.
- Each test suite directory contains a custom `playwright.config.ts` that defines projects, test directories, reporters, and browser configurations, supporting browser-specific sharding.
- Test parallelism and sharding are managed by configuring multiple workflow matrix jobs and shard indices, coordinated by environment variables such as `PWTEST_SHARD_WEIGHTS`.
- Flakiness dashboard integration enables tracking test stability over time via Azure.
- Blob reports from all shards are uploaded per job, then merged by the `create_test_report` workflow into a unified HTML report, which gets uploaded and posted back to the PR as feedback.

This design maximizes test coverage, platform diversity, and observability in the Playwright CI system.

---

# Diagrams Summary Table

| Diagram | Description                                                                        |
|---------|------------------------------------------------------------------------------------|
| Diagram 1 | Step sequence inside the `run-test` composite action reflecting test job lifecycle. |
| Diagram 2 | Job matrix in the `tests_primary.yml` workflow showing OS, browser, Node, and shard splits. |
| Diagram 3 | Blob reports flow from test jobs through artifact upload to merging in `create_test_report`. |
| Diagram 4 | Workflow and action invocation relationship graph for tests and reporting pipelines. |

---

# Code References

This documentation relies on the following files and line ranges to inform its descriptions:

- `.github/workflows/tests_primary.yml:1-210`  
- `.github/workflows/tests_secondary.yml:1-181`  
- `.github/workflows/tests_mcp.yml:1-66`  
- `.github/workflows/tests_bidi.yml:1-103`  
- `.github/actions/run-test/action.yml:1-102`  
- `.github/workflows/create_test_report.yml:1-121`  
- `tests/library/playwright.config.ts:1-126`  
- `tests/bidi/playwright.config.ts:1-136`  
- `tests/mcp/playwright.config.ts:1-66`  
- `tests/playwright-test/playwright.config.ts:1-63`  

Sources:  
[[.github/workflows/tests_primary.yml:1-210]](), [[.github/workflows/tests_secondary.yml:1-181]](), [[.github/workflows/tests_mcp.yml:1-66]](), [[.github/workflows/tests_bidi.yml:1-103]](), [[.github/actions/run-test/action.yml:1-102]](), [[.github/workflows/create_test_report.yml:1-121]](), [[tests/library/playwright.config.ts:1-126]](), [[tests/bidi/playwright.config.ts:1-136]](), [[tests/mcp/playwright.config.ts:1-66]](), [[tests/playwright-test/playwright.config.ts:1-63]]()

---

# Page: Release and Distribution

# Release and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/publish-docker.yml](.azure-pipelines/publish-docker.yml)
- [.azure-pipelines/publish.yml](.azure-pipelines/publish.yml)
- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/publish_extension.yml](.github/workflows/publish_extension.yml)
- [.github/workflows/publish_release.yml](.github/workflows/publish_release.yml)
- [.github/workflows/roll_nodejs.yml](.github/workflows/roll_nodejs.yml)
- [.github/workflows/tests_extension.yml](.github/workflows/tests_extension.yml)
- [.github/workflows/tests_webview_simulator.yml](.github/workflows/tests_webview_simulator.yml)
- [.github/workflows/update_test_results_db.yml](.github/workflows/update_test_results_db.yml)
- [docs/src/chrome-extensions-js-python.md](docs/src/chrome-extensions-js-python.md)
- [tests/library/chromium/launcher.spec.ts](tests/library/chromium/launcher.spec.ts)
- [tests/library/headful.spec.ts](tests/library/headful.spec.ts)
- [tests/library/launcher.spec.ts](tests/library/launcher.spec.ts)
- [utils/build/update-playwright-node.mjs](utils/build/update-playwright-node.mjs)
- [utils/docker/Dockerfile.jammy](utils/docker/Dockerfile.jammy)
- [utils/docker/Dockerfile.noble](utils/docker/Dockerfile.noble)
- [utils/docker/Dockerfile.resolute](utils/docker/Dockerfile.resolute)
- [utils/docker/build.sh](utils/docker/build.sh)
- [utils/docker/publish_docker.sh](utils/docker/publish_docker.sh)
- [utils/linux-browser-dependencies/inside_docker/list_dependencies.js](utils/linux-browser-dependencies/inside_docker/list_dependencies.js)
- [utils/linux-browser-dependencies/inside_docker/process.sh](utils/linux-browser-dependencies/inside_docker/process.sh)
- [utils/roll_browser.js](utils/roll_browser.js)

</details>



This page documents the technical implementation of Playwright's release and distribution pipeline, focusing on the automation workflows that manage browser revision updates, package publishing to npm, Docker image publishing to Azure Container Registry (ACR), distribution of the Trace Viewer web app, and the standalone Playwright driver builds. Additionally, it covers the Dockerfiles for supported Linux distributions and the `roll_browser` utility that automates browser revision updates via pull requests.

---

## Browser Roll Automation

Playwright pins specific revisions of the browsers Chromium, Firefox, and WebKit to ensure consistent and reproducible browser behavior across environments. The updates to these pinned browser revisions are automated via the GitHub Actions workflow that leverages the `utils/roll_browser.js` script.

### Workflow Overview and Data Flow

The main automation responsibility lies in the `roll_browser.js` script, which receives a browser name (`chromium`, `firefox`, `webkit`, or `ffmpeg`), the new revision number, and optionally the browser version (required for Chromium-based browsers). It updates the `browsers.json` manifest in `packages/playwright-core`, then downloads and verifies the new browser binaries.

Key steps of the roll browser script (`utils/roll_browser.js`):

1. **Input Parsing**  
   The script reads CLI parameters for the browser name, revision, and optional version. It validates supported values and normalizes aliases.  
   It also checks for a local `playwright-browsers` checkout for Firefox patches.  
   (Lines 47-95)

2. **Update `browsers.json`**  
   Modifies the revision (and browserVersion if provided) for all descriptors matching the target browser. Persists changes with pretty JSON formatting.  
   (Lines 97-104)

3. **Download New Browser**  
   Uses the internal `Registry` class to find executables and installs dependencies. Downloads all default executables plus the specified browser executable.  
   (Lines 108-111)

4. **Verify Version**  
   Launches the new browser executable with Playwright, extracts the actual version, and confirms it matches the provided version if specified. Otherwise, it updates the `browsers.json` browserVersion accordingly.  
   (Lines 113-134)

5. **Roll Firefox Browser Patches**  
   If rolling Firefox, invoke an upstream shell script to roll patches from the local `playwright-browsers` repo checkout.  
   (Lines 136-141)

6. **Generate Protocol Types and Docs**  
   Calls protocol types generator and documentation update on the newly rolled browser, useful especially for default installByDefault browsers.  
   (Lines 143-152)

7. **Exit Status**  
   Logs completion and exits.

---

### Deduplication and PR Creation Workflow (Concept)

The automated rollout of browser revisions also integrates with a GitHub workflow (called e.g. `roll_browser_into_playwright.yml`) that:

- Receives browser revision update triggers via repository dispatch events.
- Executes `utils/roll_browser.js` to update `browsers.json`.
- Builds Playwright packages to validate integration.
- Checks if a branch exists for the roll; if so, skips to avoid duplicate PRs.
- Creates a new branch and commits the updated `browsers.json`.
- Opens a pull request targeting `main` with the appropriate labels and reviewers.

This workflow ensures browser roll PRs are created automatically and reduces manual maintenance.

---

## Standalone Driver Distribution

The Playwright driver is a self-contained bundle intended for language bindings (Python, Java, .NET) to interface with Playwright without requiring a separate Node.js runtime installation.

### Driver Build Script

- **`utils/build/build-playwright-driver.sh`** is the primary script that builds the standalone Playwright driver zip packages for Linux, macOS, and Windows target platforms. It performs the following:

  - Packs the `playwright-core` npm package into a tarball.
  - Generates an API JSON schema (`api.json`).
  - Downloads the appropriate Node.js binary for the target platform.
  - Extracts the packed `playwright-core` package to a dedicated driver directory.
  - Copies the Node.js binary into this directory.
  - Runs `npm install` inside to restore `node_modules` without downloading browsers (suppressed via environment variable).
  - Fixes file modification times in the directory to ensure deterministic zip hashes.
  - Compresses the directory into a zip file named `playwright-VERSION-SUFFIX.zip`.

### Driver Build Data Flow Diagram

```mermaid
graph TD
  A["Start: build-playwright-driver.sh"] --> B["Pack playwright-core npm package"]
  B --> C["Generate API JSON schema"]
  C --> D["Loop over target platforms (linux, mac, win)"]

  subgraph DriverBuild["build(NODE_DIR, SUFFIX, ARCHIVE)"]
    D1["Download Node.js binary"]
    D2["Extract playwright-core package"]
    D3["Copy Node.js executable to driver directory"]
    D4["Run npm install (skip browser downloads)"]
    D5["Fix file modification timestamps for deterministic zips"]
    D6["Zip directory into platform-specific archive"]
  end

  D --> D1
  D1 --> D2
  D2 --> D3
  D3 --> D4
  D4 --> D5
  D5 --> D6
```

### Driver Testing

Driver correctness is verified in CI jobs that run low-level tests in a `PWTEST_MODE=driver` environment using the test runner `npm run ctest` for the relevant platforms.

---

## Docker Distribution

Playwright publishes official Docker images to Azure Container Registry (ACR), mirroring them to Microsoft Container Registry (MCR). These images provide a ready-to-use environment with Playwright, Node.js, browsers, and all system dependencies.

### Supported Linux Distros and Dockerfiles

Playwright maintains Dockerfiles for multiple Ubuntu-based flavors supporting different Linux versions:

| Flavor   | Base Image        | Dockerfile             | Ubuntu Version     |
| -------- | ----------------- | ---------------------- | ------------------ |
| jammy    | ubuntu:jammy      | `utils/docker/Dockerfile.jammy`  | Ubuntu 22.04 LTS   |
| noble    | ubuntu:noble      | `utils/docker/Dockerfile.noble`  | Ubuntu 24.04       |
| resolute | ubuntu:resolute   | `utils/docker/Dockerfile.resolute` | Ubuntu 26.04 (future LTS) |

### Dockerfile Structure and Implementation Details

Each Dockerfile follows a consistent layered approach:

1. **Node.js Installation**  
   Installs a pinned Node.js LTS version (v24 as set in `NODE_VERSION`) via NodeSource repositories with GPG signature verification. It replaces default Ubuntu archives with a mirror prefix for efficiency (mirroring configurable by `UBUNTU_MIRROR_PREFIX`).  
   (`utils/docker/Dockerfile.jammy:7-24`)  

2. **Playwright Core and Dependencies**  
   Copies prebuilt `playwright-core.tar.gz` package to `/tmp/` in the image. Installs this package in a temporary npm project directory `/ms-playwright-agent`. Runs:  
   - `playwright-core mark-docker-image` to mark image metadata.  
   - `playwright-core install-deps` to install Linux system dependencies required by browsers (e.g. libraries and codecs).  
   Performs some known fixes, such as removing conflicting GStreamer plugins on `aarch64` (ARM64).  
   Permissions are relaxed on `/ms-playwright` directories for multi-user container compatibility.  
   (`utils/docker/Dockerfile.jammy:40-59`)

3. **Browser Binary Installation**  
   Each browser distribution (Chromium, Firefox, WebKit) is installed in a separate Docker layer, installed via `playwright-core install <browser>`. This enables efficient caching and parallel image pulls on client systems since the browser binaries are large.  
   Executables and cache directories are world-readable/writable (`chmod -R 777`).  
   (`utils/docker/Dockerfile.jammy:60-76`)

4. **Environment Variables**  
   Defines `PLAYWRIGHT_BROWSERS_PATH=/ms-playwright` to indicate where browser binaries are baked in the Docker image.

---

### Docker Image Release Channel and Tagging

The script `utils/docker/publish_docker.sh` handles multi-architecture Docker image builds and publishing for various release channels.

- **Release Channels** supported:  
  - `stable` (official release)  
  - `canary` (nightly/pre-release with timestamp suffixes)

- **Image Tags**:  
  Based on Playwright version `vX.Y.Z` with channel suffixes and Ubuntu flavor suffixes, e.g. `vX.Y.Z-jammy`, `vX.Y.Z-noble`, `vX.Y.Z-resolute`.

- **Architectures**: `amd64` and `arm64`; built separately and combined into Docker manifest lists.

- **Build Flow**:  
  1. Prune docker images for a clean state.  
  2. Build image per architecture and Ubuntu flavor using `utils/docker/build.sh` which wraps Docker build commands with platform specification.  
  3. Tag images appropriately and push to Azure Container Registry (`playwright.azurecr.io/public/playwright`).  
  4. Attach End-of-Life lifecycle metadata to images using `oras` tooling.  
  5. Create and push Docker manifest lists aggregating multi-architecture images under unified tags.

- **Flavors and Tags Arrays**: The script defines arrays of tags per flavor for each channel to systematically apply tagging and pushing.  
  (`utils/docker/publish_docker.sh:9-151`)

---

## Trace Viewer Distribution

Playwright's Trace Viewer, a React-based web app for inspecting Playwright traces, is distributed as a standalone deployment hosted at `trace.playwright.dev`.

### Publishing Workflow: `publish_release.yml`

The GitHub Actions workflow (`.github/workflows/publish_release.yml`) manages publishing of the npm packages and the Trace Viewer.

Key aspects include:

- Triggered manually (`workflow_dispatch`), on schedule, on push to `release-*` branches, or on official GitHub release publishes.
- **NPM Publishing:**  
  Runs on Ubuntu with Node.js LTS, performs a clean checkout, installs dependencies, builds the repository, and calls `utils/publish_all_packages.sh` with different flags:  
  - `--alpha` for canary releases, versioned either by commit timestamp or today's date.  
  - `--beta` for pre-release versions tied to release branches.  
  - `--release` for official release tags.  
  Authentication is done with OIDC tokens for npm publishing.
- **Trace Viewer Publishing:**  
  Uses GitHub App tokens to authenticate with the deployment repo. Runs `utils/build/deploy-trace-viewer.sh` with flags to deploy canary, beta, or stable versions based on the event's branch or release state.
  
The workflow integrates these two pipelines via independent jobs `publish-npm` and `publish-trace-viewer`.  
(`.github/workflows/publish_release.yml:1-84`)

---

## NPM Package Publishing

Playwright's npm publishing pipeline is implemented in both GitHub Actions and Azure DevOps:

### GitHub Actions Publishing

- Uses the `publish_release.yml` workflow described above.
- Supports automated publishing on scheduled runs or release events.
- Invokes the shell script `utils/publish_all_packages.sh` for publishing all npm packages atomically to the npm registry.
- Alpha and beta versions are versioned dynamically based on commit timestamps or date-based tags.

### Azure DevOps ESRP Pipeline

- ESRP pipeline `.azure-pipelines/publish.yml` supports manual start for special or controlled publishing runs.
- Ensures branch and version conformance (main, release-* branches or v* tags).
- Sets up private npm registry authentication.
- Packages all Playwright npm packages and publishes them via Microsoft internal ESRP release mechanism.
- Runs on Ubuntu and Windows agents where required.
- Carries out validation and authorization steps for secure publishing.  
(`.azure-pipelines/publish.yml:1-170`)

---

## Summary Diagram: Release and Distribution Systems and Entities

```mermaid
graph TD
  subgraph GitHub_Workflows
    ROLL["roll_browser.js (CLI)"]
    PRW["roll_browser_into_playwright.yml (Workflow)"]
    NPUB["publish_release.yml (NPM + Trace Viewer)"]
    DOCKER_PUB["publish_docker.sh (Docker publish script)"]
    DRIVER_BUILD["build-playwright-driver.sh (Driver build)"]
  end

  subgraph Docker
    DBJ["Dockerfile.jammy"]
    DBN["Dockerfile.noble"]
    DBR["Dockerfile.resolute"]
    BINARY_LAYER["Browser binaries baked in layers"]
  end

  subgraph NPM_PUBLISHING
    PUBALL["utils/publish_all_packages.sh"]
    ESRP["Azure DevOps ESRP pipeline"]
  end

  subgraph Driver
    DRIVER_PACK["Standalone playwright-core + Node.js packaged"]
    DRIVER_ZIPS["Platform-specific zips"]
    DRIVER_TESTS["driver_linux tests_secondary.yml"]
  end

  subgraph TraceViewer
    DEPLOY_TRACE["utils/build/deploy-trace-viewer.sh"]
    TRACE_HOST["trace.playwright.dev"]
  end

  PRW --> |"calls"| ROLL
  ROLL --> browsersJSON[/"browsers.json"/]
  PRW --> |"creates PR on branch with updated browsers.json"| GitHub_PR["GitHub Pull Request"]

  NPUB --> |"runs"| PUBALL
  NPUB --> |"runs"| DEPLOY_TRACE
  DEPLOY_TRACE --> TRACE_HOST

  DOCKER_PUB --> |"builds images using"| DBJ & DBN & DBR
  DBJ --> BINARY_LAYER
  DBN --> BINARY_LAYER
  DBR --> BINARY_LAYER

  ESRP --> PUBALL
  PUBALL --> NPM_Registry["npmjs.org Registry"]

  DRIVER_BUILD --> DRIVER_PACK
  DRIVER_PACK --> DRIVER_ZIPS
  DRIVER_ZIPS --> DRIVER_TESTS

  classDef sys fill:#eeeeee,stroke:#333,stroke-width:1px;
  class ROLL,PRW,NPUB,DOCKER_PUB,DRIVER_BUILD,DBJ,DBN,DBR,PUBALL,DEPLOY_TRACE,ESRP sys;
```

---

## References

- Browser roll automation: `.github/workflows/roll_browser_into_playwright.yml`, `utils/roll_browser.js`, `packages/playwright-core/browsers.json`  
  [[.github/workflows/roll_browser_into_playwright.yml:1-82]](), [[utils/roll_browser.js]](), [[packages/playwright-core/browsers.json:1-52]]()

- Standalone Driver build and test: `utils/build/build-playwright-driver.sh`, `tests_secondary.yml`  
  [[.github/workflows/tests_secondary.yml:105-123]]()

- Dockerfiles and publish script for supported Linux distros:  
  `utils/docker/Dockerfile.jammy`, `utils/docker/Dockerfile.noble`, `utils/docker/Dockerfile.resolute`, `utils/docker/publish_docker.sh`  
  [[utils/docker/Dockerfile.jammy:1-76]](), [[utils/docker/Dockerfile.noble:1-68]](), [[utils/docker/Dockerfile.resolute:1-69]](), [[utils/docker/publish_docker.sh:1-148]]()

- Release publish workflow for npm and trace viewer: `.github/workflows/publish_release.yml`  
  [[.github/workflows/publish_release.yml:1-84]]()

- Azure DevOps pipeline for ESRP npm publishing: `.azure-pipelines/publish.yml`  
  [[.azure-pipelines/publish.yml:1-170]]()

Sources:  
[[.github/workflows/roll_browser_into_playwright.yml:1-82]](), [[utils/roll_browser.js]](), [[packages/playwright-core/browsers.json:1-52]](), [[.github/workflows/tests_secondary.yml:105-123]](), [[utils/docker/Dockerfile.jammy:1-76]](), [[utils/docker/Dockerfile.noble:1-68]](), [[utils/docker/Dockerfile.resolute:1-69]](), [[utils/docker/publish_docker.sh:1-148]](), [[.github/workflows/publish_release.yml:1-84]](), [[.azure-pipelines/publish.yml:1-170]]()

---

# Page: Cross-Language Synchronization

# Cross-Language Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/library-js.md](docs/src/library-js.md)
- [docs/src/library-python.md](docs/src/library-python.md)
- [docs/src/locators.md](docs/src/locators.md)
- [docs/src/other-locators.md](docs/src/other-locators.md)
- [docs/src/protractor-js.md](docs/src/protractor-js.md)
- [docs/src/puppeteer-js.md](docs/src/puppeteer-js.md)
- [docs/src/release-notes-csharp.md](docs/src/release-notes-csharp.md)
- [docs/src/release-notes-java.md](docs/src/release-notes-java.md)
- [docs/src/release-notes-js.md](docs/src/release-notes-js.md)
- [docs/src/release-notes-python.md](docs/src/release-notes-python.md)
- [docs/src/test-runners-python.md](docs/src/test-runners-python.md)
- [docs/src/testing-library-js.md](docs/src/testing-library-js.md)
- [tests/library/inspector/console-api.spec.ts](tests/library/inspector/console-api.spec.ts)

</details>



## Purpose and Scope

This document details Playwright's automated system that detects client API or documentation changes within the main Node.js/TypeScript codebase and synchronizes those changes across the Python, Java, and .NET language binding repositories. The synchronization mechanism facilitates maintaining API consistency and coordinated release notes, while reducing manual maintenance effort. It also outlines the multi-language documentation and release notes structure aligned with this workflow.

For related CI/CD orchestration, see section 7.2, and for the protocol enabling cross-language compatibility, see section 8.2.

---

## Overview of Language Ports

Playwright maintains multiple official language bindings:

| Repository                     | Language       | Maintainer       |
|-------------------------------|----------------|------------------|
| `microsoft/playwright`         | Node.js/TS     | Core Playwright team |
| `microsoft/playwright-python` | Python         | Microsoft team    |
| `microsoft/playwright-java`   | Java           | Microsoft team    |
| `microsoft/playwright-dotnet` | .NET / C#      | Microsoft team    |

The TypeScript client API in the main repo is the source of truth for client-side APIs. These APIs include classes like `Browser`, `Page`, `Locator`, and their public methods. All ports aim to keep feature parity and API compatibility with the Node.js version.

The automation detects updates in this canonical code or documentation and creates tracking issues for backporting these changes into the respective language port repos.

Sources: `[docs/src/intro-js.md:8-8]()`, `[docs/src/intro-python.md:7-9]()`, `[docs/src/intro-java.md:8-10]()`, `[docs/src/intro-csharp.md:8-10]()`

---

## Automated Change Detection

The key mechanism for cross-language synchronization is a GitHub Actions workflow named `pr_check_client_side_changes`. It triggers upon pushes to the `main` branch, but only when files relevant to the client API change.

### Monitored Paths

The workflow tracks changes in these critical source locations:

| File Path                                      | Description                          |
|------------------------------------------------|------------------------------------|
| `docs/src/api/**/*`                             | Public API Markdown documentation  |
| `packages/playwright-core/src/client/**/*`     | Client-layer TypeScript API classes |
| `packages/isomorphic/**/*`                      | Shared isomorphic client code      |
| `packages/playwright/src/matchers/matchers.ts` | Assertion matcher implementations (e.g., `expect`) |
| `packages/protocol/spec/**/*.yml`               | Protocol specification files       |

Changes in these paths indicate modifications to the public API interface or its documentation, triggering the synchronization.

Sources: `[.github/workflows/tests_primary.yml:9-17]()`, `[.github/workflows/tests_mcp.yml:9-15]()`

---

### Workflow Execution Flow

The workflow runs a GitHub Action using `actions/github-script@v9` that programmatically orchestrates the following:

1. **Version Retrieval**: Reads the package `version` from `package.json`, then extracts the major and minor parts (e.g., `1.64`) to group changes.

2. **Commit Information Fetch**: Fetches commit details via GitHub REST API (`github.rest.git.getCommit(sha)`) using the pushed commit SHA.

3. **PR Reference Detection**: Parses the commit message to detect if a Pull Request (PR) number is present (e.g., "Fixes #1234").  
   - If a PR number is found, formats the issue body referencing the PR link `/pull/{PR_NUMBER}`.  
   - Otherwise, references the commit SHA directly.

4. **Issue Search and Update**:  
   For each language port repository (`playwright-python`, `playwright-java`, `playwright-dotnet`):  
   - Searches for an open issue titled `[Ports]: Backport client side changes for {major}.{minor}`.  
   - If found, appends the new commit reference to the issue body.  
   - Otherwise, creates a new issue with the standard title and initial commit details.

The process ensures grouping of multiple patches for the same minor release version into one issue per language port.

#### Mermaid Diagram - Synchronization Workflow

```mermaid
flowchart TB
    Push["push to main\n(paths filter matched)"]
    Checkout["actions/checkout@v7"]
    GetToken["actions/create-github-app-token@v3\n(scoped to repos: playwright, python, java, dotnet)"]
    
    subgraph GithubScript ["actions/github-script@v9"]
        ExtractVersion["Read package.json version\nextract major.minor"]
        GetCommit["Get commit info via\ngithub.rest.git.getCommit(sha)"]
        FormatCommit{"Does commit message\nreference a PR #?"}
        LinkPR["Format link to PR /pull/{PR_NUMBER}"]
        LinkCommit["Format link to commit /commit/{SHA}"]
        
        subgraph RepoLoop ["For each repo in [playwright-python, playwright-java, playwright-dotnet]"]
            Search["Search open issues with title\nusing `is:issue is:open {title}`"]
            Found{"Issue found?"}
            Create["Create issue with title\nand initial body describing commits"]
            Update["Update existing issue body\nappending new commit info"]
        end
    end

    Push --> Checkout --> GetToken --> GithubScript
    ExtractVersion --> GetCommit --> FormatCommit
    FormatCommit -->|"yes"| LinkPR --> Search
    FormatCommit -->|"no"| LinkCommit --> Search
    Search --> Found
    Found -->|"yes"| Update
    Found -->|"no"| Create --> Update
```

Sources: `[.github/workflows/create_test_report.yml:63-89]()`, `[.github/workflows/publish_release.yml:25-30]()`

---

## Issue Creation and Management

### GitHub App Authentication

The workflow uses the `actions/create-github-app-token@v3` action to generate an authenticated token scoped to update issues in the main and port repositories. This token is provisioned with credentials stored securely as secrets and repository variables (`PLAYWRIGHT_APP_CLIENT_ID`, `PLAYWRIGHT_PRIVATE_KEY`).

This authentication enables the workflow to create and update GitHub issues autonomously.

Sources: `[.github/workflows/publish_release.yml:25-30]()`

### Version-Grouped Issue Titles

To consolidate backport requests, issues are titled uniformly:

```
[Ports]: Backport client side changes for {major}.{minor}
```

`{major}.{minor}` corresponds to the major and minor parts of the Playwright version, e.g., "1.64".

This approach groups multiple client API changes within a single version cycle under one issue per language port repo, easing tracking and review.

### Commit Reference Linking Strategy

The workflow intelligently distinguishes whether the change is associated with a PR number or just a commit SHA by analyzing the commit message content.

If a PR is referenced, the issue body links to the PR URL; if not, it links to the raw commit SHA.

This precision aids maintainers in port repos to understand the context and correlate changes back to original PR discussions.

Sources: `[.github/workflows/create_test_report.yml:63-74]()`

---

## Cross-Repository Data Flow

This diagram depicts how API or documentation changes in the source repo trigger issue creation or updates in the port repos.

```mermaid
graph LR
    subgraph Source ["microsoft/playwright (Source)"]
        DOCS["docs/src/api/**/*.md"]
        CLIENT["packages/playwright-core/src/client/**/*"]
    end

    subgraph Workflow ["pr_check_client_side_changes workflow"]
        Script["actions/github-script@v9"]
    end

    subgraph API ["GitHub REST API"]
        CommitStatus["Create Commit Status"]
        IssueAPI["Create or Update Issues"]
    end

    subgraph Ports ["Port Repositories"]
        Python["playwright-python"]
        Java["playwright-java"]
        DotNet["playwright-dotnet"]
    end

    DOCS -->|Push event| Workflow
    CLIENT -->|Push event| Workflow
    Workflow --> Script
    Script -->|update status| CommitStatus
    Script -->|create/update issues| IssueAPI
    IssueAPI --> Python
    IssueAPI --> Java
    IssueAPI --> DotNet
```

This automated process significantly reduces manual syncing effort while ensuring prompt and consistent propagation of API changes.

Sources: `[.github/workflows/create_test_report.yml:91-121]()`, `[.github/workflows/publish_release.yml:25-30]()`

---

## Multi-Language Documentation and Release Notes Structure

Playwright also maintains extensive, synchronized release notes for all major language bindings: JavaScript, Python, Java, and C#.

Each language has its own markdown release notes file documenting new APIs, features, fixes, and breaking changes related to that language's binding. The release notes are authored largely in parallel to ensure uniform communication.

Key release notes files include:

- `docs/src/release-notes-js.md`  
- `docs/src/release-notes-python.md`  
- `docs/src/release-notes-java.md`  
- `docs/src/release-notes-csharp.md`  

These documents detail comparable API additions such as locator improvements, new Page methods, and enhancements in language-specific idioms. They cross-reference Playwright's multi-language feature set cohesively.

This documentation approach parallels the automated issue tracking system for language ports, together establishing a robust cross-language synchronization infrastructure for both code and documentation.

Sources: `[docs/src/release-notes-js.md:1-156]()`, `[docs/src/release-notes-python.md:1-181]()`, `[docs/src/release-notes-java.md:1-169]()`, `[docs/src/release-notes-csharp.md:1-180]()`

---

## Summary

- The `pr_check_client_side_changes` workflow automatically detects pushes to the Node.js Playwright client API or docs and generates/update tracking issues in Python, Java, and .NET port repos.
- It groups changes by the major.minor version and includes relevant commit or PR references for traceability.
- Authentication is handled securely via a GitHub App token with scoped permissions.
- Release notes across all major language bindings are maintained separately but synchronized to the API changes, completing the cross-language ecosystem.
- This system enforces API surface consistency and smooth adoption of new features across Playwright's multi-language user base.

---

## Appendix: Terminology and Key Code Artifacts

| Concept                         | Reference Files/Workflow Locations                               |
|--------------------------------|-----------------------------------------------------------------|
| `pr_check_client_side_changes` workflow | `.github/workflows/create_test_report.yml:63-89`, `.github/workflows/publish_release.yml:25-30` |
| Version extraction              | `package.json` handled inside GitHub script                     |
| Client API source files         | `packages/playwright-core/src/client/**/*`                      |
| API documentation sources      | `docs/src/api/**/*`                                             |
| Protocol specifications        | `packages/protocol/spec/**/*.yml`                               |
| Language ports GitHub repos    | `microsoft/playwright-python`, `microsoft/playwright-java`, `microsoft/playwright-dotnet` |
| GitHub API for issue handling  | `github.rest.issues.create()` / `.update()`                     |
| GitHub API for commit fetching | `github.rest.git.getCommit()`                                   |

---

This completes the detailed documentation of Playwright's cross-language synchronization system, integral to the continuous integration and release ecosystem.

Sources:  
`[.github/workflows/create_test_report.yml:63-89]()`,  
`[.github/workflows/publish_release.yml:25-30]()`,  
`[.github/workflows/tests_primary.yml:9-17]()`,  
`[.github/workflows/tests_mcp.yml:9-15]()`,  
`[docs/src/intro-js.md:8-8]()`,  
`[docs/src/intro-python.md:7-9]()`,  
`[docs/src/intro-java.md:8-10]()`,  
`[docs/src/intro-csharp.md:8-10]()`,  
`[docs/src/release-notes-js.md:1-156]()`,  
`[docs/src/release-notes-python.md:1-181]()`,  
`[docs/src/release-notes-java.md:1-169]()`,  
`[docs/src/release-notes-csharp.md:1-180]()`.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/accessibility-testing-java.md](docs/src/accessibility-testing-java.md)
- [docs/src/accessibility-testing-js.md](docs/src/accessibility-testing-js.md)
- [docs/src/api-testing-java.md](docs/src/api-testing-java.md)
- [docs/src/api-testing-python.md](docs/src/api-testing-python.md)
- [docs/src/best-practices-js.md](docs/src/best-practices-js.md)
- [docs/src/junit-java.md](docs/src/junit-java.md)
- [docs/src/pom.md](docs/src/pom.md)
- [docs/src/running-tests-java.md](docs/src/running-tests-java.md)
- [docs/src/screenshots.md](docs/src/screenshots.md)
- [docs/src/test-components-js.md](docs/src/test-components-js.md)
- [docs/src/test-runners-java.md](docs/src/test-runners-java.md)

</details>



## Purpose and Scope

This section covers specialized subsystems and advanced architectural patterns in Playwright that extend beyond standard browser automation. Topics include component testing for UI frameworks, the internal channel protocol communication system, the Model Context Protocol (MCP) browser automation server (including its CLI, Chrome Extension, Dashboard UI, and AI agent scaffolding), and support for non-standard targets such as Electron, Android, and WebView2. Additionally, auxiliary emulation utilities like Clock and Storage are documented on a child page.

For standard browser automation features, see [Core API](#3). For test framework capabilities, see [Test Framework](#4). For debugging tools, see [Developer Tools](#5).

---

## Component Testing Architecture

Playwright Test supports testing UI components in isolation by running them against a **story gallery** page served by the user's dev server. This model eliminates the complexity and brittleness of earlier experimental packages by making the user responsible for the component build and serving pipeline, thus enabling framework-agnostic and stable component testing.

### Component Testing Model Overview

The component testing flow involves three main layers:

- **Node.js Test Runner:** Hosts test files using the built-in `mount` fixture from `@playwright/test`.
- **Browser Gallery Page:** A dedicated page served by the user's dev server exposing `window.mount(params)` to render component stories.
- **UI Components / Stories:** Framework components wrapped in story modules that define usage scenarios.

```mermaid
graph TD
    subgraph "Node.js (Test Runner)"
        Test["component.spec.ts"]
        MountFix["Fixtures.mount"]
    end

    subgraph "Browser (Gallery Page)"
        Gallery["window.mount(params)"]
        Story["Button.story.tsx"]
        Component["UI Component"]
    end

    Test -- "calls" --> MountFix
    MountFix -- "navigates to baseURL" --> Gallery
    Gallery -- "resolves story" --> Story
    Story -- "renders" --> Component
    MountFix -- "returns" --> Locator["Locator"]
```

The `mount` fixture navigates to a configured story gallery (`baseURL`) and mounts the requested story, returning a `Locator` scoped to the root element. This allows interaction and assertions on the mounted component as part of standard Playwright tests, leveraging full browser execution including real events and layout.

Reuse of browser context between tests (`reuseContext: true`) optimizes performance for component test suites. The gallery page is framework-agnostic, supporting React, Vue, Svelte, Solid, and more.

For details, see [Component Testing](#8.1).

**Sources:** [docs/src/test-components-js.md:6-50](), [docs/src/test-components-js.md:67-74]()

---

## Protocol Communication Architecture

Playwright’s internal communication between client-side language bindings and the server automation layer is built on a sophisticated channel protocol. This protocol enables the language-agnostic, type-safe, asynchronous JSON-RPC messaging modeling Playwright objects and commands.

### Protocol Definition and Code Generation

- The core protocol is defined declaratively in `protocol.yml`, describing objects (like `Page`, `BrowserContext`), command signatures, events, and type schemas.
- Code generation (`generate_channels.js`) produces:
  - `validator.ts` — runtime type validation for messages.
  - `channels.d.ts` (client and server) — strict TypeScript interfaces for channel dispatch.
- Client-side proxy types (`ChannelOwner`) send commands, while the server dispatchers implement handlers on `SdkObject` instances.

### Dispatcher Pattern and Messaging Flow

```mermaid
graph TD
    subgraph "Client Space"
        CO["ChannelOwner (Proxy Object)"]
        ConnClient["Connection (Multiplexer)"]
    end

    subgraph "Transport"
        Pipe["JSON-RPC over Pipe/WebSocket"]
    end

    subgraph "Server Space"
        DispConn["DispatcherConnection"]
        Disp["Dispatcher (Object Handler)"]
        SDKObj["SdkObject (Server Implementation)"]
    end

    CO -- "send message" --> ConnClient
    ConnClient -- "JSON RPC" --> Pipe
    Pipe -- "dispatch message" --> DispConn
    DispConn -- "lookup handler" --> Disp
    Disp -- "execute command" --> SDKObj
```

This design supports remote PlaywrightServer instances connected over untrusted channels, transparent serialization of JS handles, and bridging to browser-native protocols (Chromium CDP, Firefox Juggler, WebKit Inspector).

For details, see [Protocol Communication Architecture](#8.2).

**Sources:**  
[packages/playwright-core/src/client/channels.d.ts:24-59](),  
[packages/playwright-core/src/server/channels.d.ts:25-60](),  
[packages/protocol/src/validator.ts:17-120]()

---

## MCP Browser Automation Server

The Model Context Protocol (MCP) browser automation server is designed for AI-driven, multi-session browser automation enabled by LLMs. It extends Playwright’s capabilities with richer observability, multi-user session management, and extensible AI agents for automation scaffolding.

### MCP System Components

```mermaid
graph TD
    subgraph "MCP Client (AI Agent / CLI)"
        LLM["AI Agent / Claude / Copilot"]
        CLI["CLI Entrypoint (cli.js)"]
    end

    subgraph "MCP Server (Node.js)"
        DashboardApp["dashboardApp.ts (Dashboard UI)"]
        DashboardController["DashboardConnection (WebSocket)"]
        SessionProvider["RegistrySessionProvider"]
        Backend["BrowserServerBackend (MCP Core)"]
    end

    subgraph "Browser Automation Engine"
        PlaywrightCore["playwright-core"]
        Browsers["Chromium / Firefox / WebKit"]
    end

    LLM -- "MCP Protocol" --> CLI
    CLI -- "configuration & lifecycle" --> DashboardApp
    DashboardApp -- "WebSocket" --> DashboardController
    DashboardController --> SessionProvider
    SessionProvider --> Backend
    Backend --> PlaywrightCore
    PlaywrightCore --> Browsers
```

- The CLI entrypoint parses arguments, resolves full config, and manages MCP lifecycle.
- Variants of `BrowserContextFactory` support isolated contexts, persistent profiles, remote CDP connections, and extension-based sessions.
- `BrowserServerBackend` provides the interface for tools (e.g., test runners, debuggers) interacting with the MCP server.
- HTTP/SSE transports stream automation data and support real-time dashboards.
- AI agent scaffolding enables incremental generation, planning, and scripted healing of Playwright automation.

For details, see [MCP Browser Automation Server](#8.3).

**Sources:**  
[packages/playwright-core/src/tools/dashboard/dashboardApp.ts:50-69](),  
[packages/playwright-core/src/tools/dashboard/dashboardController.ts:64-87](),  
[tests/mcp/cli-fixtures.ts:134-147]()

---

## Chrome Extension and CDP Relay

To enable MCP-driven automation on real Chrome tabs, Playwright provides a Chrome Extension that acts as a relay between browser tabs and the MCP server.

- The extension’s background service worker maintains a connection to the CLI/MCP server.
- Manages connected tab groups and provides a UI for connection management.
- Uses `cdpRelay` to proxy CDP messages from browser tabs to Playwright, translating between Chrome DevTools Protocol and Playwright’s internal channel protocol.

This mechanism enables live, interactive control and debugging of tabs as part of MCP workflows.

For details, see [Chrome Extension and CDP Relay](#8.3.1).

---

## Electron, Android, and WebView2 Support

Playwright extends browser automation to non-standard browsers and platforms through target-specific automation layers.

### Electron Integration

- `ElectronApplication` controls Electron apps, allowing launching, communication with main & renderer processes, event listening, and lifecycle management.
- Supports evaluation within different Electron contexts and integrates with Playwright testing.

### Android Automation

- Uses the `AndroidDevice` abstraction and channels for automating Android devices.
- Employs ADB tooling (`DeviceBackend`) and helper scripts to control Chrome and WebView on Android.
- Supports gestures like tap, swipe, text input, and browser launching on devices.

### WebView2 Support (Windows)

- Automates Microsoft Edge's WebView2 control embedded in native Windows applications.
- Provides consistent Playwright APIs to test web content hosted inside WebView2.

```mermaid
graph TD
    subgraph "Android Automation"
        Android["Android Platform"]
        AndroidDevice["AndroidDevice (Channel)"]
        AndroidBackend["DeviceBackend (ADB)"]
    end

    subgraph "Electron Integration"
        Electron["Electron Platform"]
        ElectronApp["ElectronApplication"]
        MainProcess["Electron Main Process"]
    end

    Android --> AndroidDevice
    AndroidDevice --> AndroidBackend
    Electron --> ElectronApp
    ElectronApp --> MainProcess
```

These extensions allow Playwright to support hybrid desktop applications and mobile environments seamlessly.

For details, see [Electron, Android, and WebView2](#8.4).

**Sources:**  
[packages/playwright-core/src/server/electron/electron.ts:55-88](),  
[packages/protocol/src/validator.ts:24-53](),  
[tests/electron/electron-app.spec.ts:120-130]()

---

## Clock, Storage and Other Emulation Utilities

Playwright provides auxiliary emulation subsystems to enhance test control and determinism:

- A **Clock API** with an injectable implementation allows tests to manipulate perceived time, enabling time travel and fast-forwarding scenarios.
- Scripts for managing browser storage such as `localStorage` and `sessionStorage` state.
- Fine-grained cookie behavior emulation.
- Locale and timezone spoofing for geographical and cultural emulation.
- Modernizr-based dynamic capability detection to verify browser feature support during tests.

These components improve fidelity and reliability in complex testing environments.

For details, see [Clock, Storage and Other Emulation Utilities](#8.5).

---

## Summary of Advanced Subsystems

| Subsystem                         | Key Entities                                  | Role                                                         |
|----------------------------------|-----------------------------------------------|--------------------------------------------------------------|
| **Component Testing**             | `mount` fixture, `window.mount()`, story files | Isolated UI component testing via user dev server             |
| **Channel Protocol**              | `protocol.yml`, `validator.ts`, Dispatcher    | Type-safe internal RPC linking client-side proxies to server  |
| **MCP Browser Automation Server**| `DashboardApp`, `DashboardConnection`, AI Agents | AI-enhanced browser automation with multi-session Dashboard   |
| **Chrome Extension and CDP Relay**| Background service worker, `cdpRelay`          | Bridges Chrome tabs to MCP automation via CDP proxy           |
| **Electron, Android, WebView2**  | `ElectronApplication`, `AndroidDevice`, `DeviceBackend` | Automation support for desktop apps, mobile devices, and embedded webviews |
| **Emulation Utilities**           | Clock API, storage scripts, cookie/localization emulation | Advanced environment controls for time, storage, and locale    |

---

This high-level overview introduces advanced Playwright subsystems providing specialized capabilities beyond generic browser automation. For comprehensive technical detail, please consult the respective child pages linked in each section.

**Sources:**  
[docs/src/test-components-js.md](),  
[packages/protocol/src/validator.ts](),  
[packages/playwright-core/src/client/channels.d.ts](),  
[packages/playwright-core/src/server/channels.d.ts](),  
[packages/playwright-core/src/tools/dashboard/dashboardApp.ts](),  
[packages/playwright-core/src/tools/dashboard/dashboardController.ts](),  
[packages/playwright-core/src/server/electron/electron.ts](),  
[tests/mcp/cli-fixtures.ts](),  
[tests/electron/electron-app.spec.ts]()

---

# Page: Component Testing

# Component Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/accessibility-testing-java.md](docs/src/accessibility-testing-java.md)
- [docs/src/accessibility-testing-js.md](docs/src/accessibility-testing-js.md)
- [docs/src/api-testing-java.md](docs/src/api-testing-java.md)
- [docs/src/api-testing-python.md](docs/src/api-testing-python.md)
- [docs/src/best-practices-js.md](docs/src/best-practices-js.md)
- [docs/src/junit-java.md](docs/src/junit-java.md)
- [docs/src/pom.md](docs/src/pom.md)
- [docs/src/running-tests-java.md](docs/src/running-tests-java.md)
- [docs/src/screenshots.md](docs/src/screenshots.md)
- [docs/src/test-components-js.md](docs/src/test-components-js.md)
- [docs/src/test-runners-java.md](docs/src/test-runners-java.md)

</details>



## Purpose and Scope

Playwright's Component Testing enables testing UI components in isolation within real browser environments (Chromium, Firefox, WebKit). Unlike traditional unit tests using simulated DOMs (e.g., JSDOM), Playwright runs components in real browsers, allowing authentic user interactions, layout calculations, and visual rendering. Testing occurs through Playwright Test harness, which runs in Node.js, controlling the browser via automation.

Originally, Playwright offered framework-specific experimental packages—namely `@playwright/experimental-ct-react`, `-ct-react17`, `-ct-vue`, `-ct-svelte`, and `-ct-solid`—that tightly integrated component testing via bundled Vite compilers and custom dev servers. These packages supported inline JSX in tests by controlling compilation and serving pipelines but imposed complexity and limited customer build setups compatibility.

Since version 1.62, Playwright consolidated component testing into a framework-agnostic approach as part of the main `@playwright/test` package. This approach delegates building and serving components to the user's own dev server hosting a minimal **story gallery** SPA. The test runner uses a built-in `mount` fixture to load the gallery site and invoke its mounting APIs inside the browser. This simplifies configuration, improves stability, and supports any UI framework renderable by the dev server.

This page documents the legacy experimental packages, the ct-core infrastructure's role, the architecture and data flow of modern component testing, and how component testing differs from end-to-end testing.

---

## Supported Frameworks and Packages

Historically, Playwright shipped experimental packages to enable JSX-powered component testing per framework:

| Package Name                     | Framework       | Status                            |
|---------------------------------|-----------------|---------------------------------|
| `@playwright/experimental-ct-react`   | React           | Deprecated and removed after v1.62 |
| `@playwright/experimental-ct-react17` | React 17        | Deprecated                     |
| `@playwright/experimental-ct-vue`     | Vue             | Deprecated                     |
| `@playwright/experimental-ct-svelte`  | Svelte          | Deprecated                     |
| `@playwright/experimental-ct-solid`   | Solid           | Deprecated                     |

These packages embedded a full build toolchain with their own copy of Vite and configured bundlers, and served component stories via an internal server. This allowed test files to mount raw JSX components inline, but imposed strict requirements on build config compatibility and path alias mirroring. Projects using Webpack, Next.js, or other custom build pipelines were incompatible or required extensive manual configuration.

Playwright now encourages users to adopt the integrated, framework-agnostic `mount` fixture that relies on a user-owned dev server and gallery page instead. The experimental packages are no longer published.

---

## The ct-core Infrastructure

`ct-core` was the foundational library and runtime environment underlying the experimental component testing packages. It provided:

- Abstractions for story discovery, story resolution, and props marshalling.
- Utilities to translate test-time JSX into consumable bundles.
- A lightweight runtime to orchestrate mounting/unmounting of components inside a controlled browser environment.
- Propagating callbacks and events between Node.js test contexts and browser pages.

While the modern approach decouples from `ct-core` internals, it shaped the early implementation. Some internal components or legacy tooling might still leverage `ct-core`.

---

## Component Testing Architecture and Data Flow

### Key Concepts

1. **Story**  
   A *story* is a small wrapper component that loads the component under test with fixed props, mocks, or providers. It defines a scenario of usage or state.  
   Stories are authored alongside components in files like `ComponentName.story.tsx` or `.jsx`, with each named export representing one story.

2. **Gallery**  
   The *gallery* is a framework-specific single-page application that your dev server hosts, typically under `/playwright/gallery/index.html`.  
   It exposes:

   - `window.mount({ story, props })` — mounts a story into a single root DOM element (`#root`) in the browser, allowing props updates that reuse the root to preserve internal component state.  
   - `window.unmount()` — unmounts the current story, cleaning up the DOM.

   This contract is minimal and intentionally kept simple. The gallery imports your `.story` files and global CSS, and acts as the render host in the browser.

3. **Mount Fixture (`mount`)**  
   Playwright Test exposes a built-in `mount` fixture that:

   - Navigates the Playwright `page` to the gallery URL.  
   - Calls `window.mount()` with story identifier and props.  
   - Returns a `Locator` scoped to the gallery root for querying and interaction in tests.

All component testing logic executes inside the browser's real rendering engine, driven by Playwright's automation scripts running in Node.js. The separation allows the test runner to exercise browser-native behaviors (paint, layout, events) without bundler or compilation restrictions.

---

### Sequence Diagram: Component Mounting Flow

```mermaid
sequenceDiagram
    participant "Test Runner (Node.js)" as NR
    participant "Playwright Config" as PC
    participant "Dev Server" as DS
    participant "Browser Page" as BP
    participant "Gallery SPA (Browser)" as GA

    Note over NR, PC: 1. Setup
    NR->>PC: Reads baseURL pointing to gallery URL
    NR->>DS: Starts or ensures dev server running

    Note over NR, BP: 2. Browser Navigation
    NR->>BP: Navigate to baseURL (gallery)
    BP->>GA: Load gallery SPA bundle

    Note over NR, BP: 3. Story Mounting
    NR->>BP: Call window.mount({ storyId, props })
    BP->>GA: Resolves story module
    GA->>GA: Render story inside #root element
    BP-->>NR: Returns Locator scoped to #root
```

This flow illustrates how the Node.js test process drives the browser to render a chosen story through the gallery.

---

### Entity Mapping: Natural Language Concepts ↔ Code Entities

```mermaid
graph TD
    subgraph "Node.js Test Environment"
        T["@playwright/test (test runner)"]
        C["playwright.config.ts"]
        M["mount('ComponentStory/Default')"]
        L["Locator (#root)"]
    end

    subgraph "Browser Gallery Environment"
        G["playwright/gallery/main.tsx (Gallery SPA)"]
        W["window.mount({ story, props })"]
        S["ComponentStory.story.tsx (Stories)"]
        R["#root DOM Element"]
    end

    subgraph "Component Source"
        CS["Component.tsx / .vue / .svelte"]
    end

    T -->|uses| M
    C -->|baseURL points to gallery| G
    M -->|calls| W
    W -->|resolves| S
    S -->|imports| CS
    W -->|renders into| R
    L -->|scopes queries to| R
```

This diagram clarifies how test code in Node.js invokes browser gallery functions to mount component stories, connecting all relevant entities.

---

## How Component Tests Differ From End-to-End Tests

| Feature                     | End-to-End (E2E) Testing                                  | Component Testing (CT)                                          |
|-----------------------------|-----------------------------------------------------------|----------------------------------------------------------------|
| **Test Scope**              | Whole application running on real backends or mocks       | Individual UI components in isolation                           |
| **Entry URL**               | App's main URL                                            | Story gallery page served by dev server                         |
| **Navigation**              | Manual use of `page.goto()`                               | `mount()` fixture internally navigates to gallery              |
| **Context Usage**           | Usually fresh browser context per test                    | Use `reuseContext: true` to speed up by context reuse          |
| **Mocking**                 | Network or backend mocks applied globally                 | Scoped mocks or prop-level mocks embedded in stories            |
| **Build & Serve**           | Uses the app's full dev/build pipeline                    | Uses user-controlled dev server with framework-specific gallery|
| **State Setup**             | Manual (hooks, API calls, database state)                 | Story functions encapsulate data and UI state                   |
| **Test Isolation**          | Tests isolated via browser contexts and state reset       | Shares browser contexts optionally for performance              |
| **Test API**                | Typical Playwright page and locator methods                | Additional `mount` fixture to drive component mounting          |
| **Visual/UI Fidelity**      | Full app UI with backends and routing                     | Single component with controlled props and mock environment    |

---

### Example Playwright Configuration for Component Testing

```typescript
// playwright.config.ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  projects: [
    {
      name: 'components',
      testDir: './tests/components',
      use: {
        ...devices['Desktop Chrome'],
        baseURL: 'http://localhost:5173/playwright/gallery/index.html', // Gallery URL
        serviceWorkers: 'block',          // Block app service workers cache
        reuseContext: true,               // Reuse context for faster tests
      },
    },
  ],

  webServer: {
    command: 'npm run dev',              // Starts user dev server
    url: 'http://localhost:5173/playwright/gallery/index.html',
    reuseExistingServer: !process.env.CI,
  },
});
```

- `baseURL` must point to the gallery page, as `mount` navigates to it internally.
- `serviceWorkers: 'block'` disables service worker cache interference.
- `reuseContext: true` shares the browser context between tests in the worker process for improved speed, mimicking the prior experimental packages' optimization.
- The `webServer` config ensures the dev server auto-startup and URL availability on CI or local runs.

---

## Summary

- Playwright originally provided distinct, framework-specific experimental packages for component testing (`@playwright/experimental-ct-*`).
- Those packages tightly controlled build and serve pipelines with bundled Vite and JSX compilation but limited compatibility.
- Modern component testing uses a framework-agnostic approach: your dev server hosts a story gallery page implementing simple mounting APIs.
- Playwright Test's built-in `mount` fixture calls into the gallery to mount components using your existing build and serve tooling.
- This approach supports React, React 17, Vue, Svelte, Solid, or any UI framework renderable by the gallery.
- Component testing differs from end-to-end testing by focusing on isolated UI pieces, faster execution via shared contexts, and scenario-focused stories.
- The `ct-core` infrastructure was foundational historically but is replaced by the simpler, user-owned gallery model.

---

## References

- Experimental ct-core infrastructure and packages [docs/src/test-components-js.md:22-40]()
- Story gallery mounting lifecycle and `mount` fixture [docs/src/test-components-js.md:43-50]()
- Gallery contract, story structure, and examples [docs/src/test-components-js.md:45-75]()
- Playwright config example and dev server [docs/src/test-components-js.md:80-105]()

---

**Sources:**  
[docs/src/test-components-js.md:6-112]()

---

# Page: Protocol Communication Architecture

# Protocol Communication Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/isomorphic/protocolMetainfo.ts](packages/isomorphic/protocolMetainfo.ts)
- [packages/playwright-core/src/browserServerImpl.ts](packages/playwright-core/src/browserServerImpl.ts)
- [packages/playwright-core/src/cli/browserActions.ts](packages/playwright-core/src/cli/browserActions.ts)
- [packages/playwright-core/src/cli/driver.ts](packages/playwright-core/src/cli/driver.ts)
- [packages/playwright-core/src/client/channels.d.ts](packages/playwright-core/src/client/channels.d.ts)
- [packages/playwright-core/src/client/playwright.ts](packages/playwright-core/src/client/playwright.ts)
- [packages/playwright-core/src/remote/playwrightConnection.ts](packages/playwright-core/src/remote/playwrightConnection.ts)
- [packages/playwright-core/src/remote/playwrightServer.ts](packages/playwright-core/src/remote/playwrightServer.ts)
- [packages/playwright-core/src/server/artifact.ts](packages/playwright-core/src/server/artifact.ts)
- [packages/playwright-core/src/server/channels.d.ts](packages/playwright-core/src/server/channels.d.ts)
- [packages/playwright-core/src/server/dispatchers/androidDispatcher.ts](packages/playwright-core/src/server/dispatchers/androidDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/artifactDispatcher.ts](packages/playwright-core/src/server/dispatchers/artifactDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/cdpSessionDispatcher.ts](packages/playwright-core/src/server/dispatchers/cdpSessionDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/electronDispatcher.ts](packages/playwright-core/src/server/dispatchers/electronDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/elementHandlerDispatcher.ts](packages/playwright-core/src/server/dispatchers/elementHandlerDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/jsHandleDispatcher.ts](packages/playwright-core/src/server/dispatchers/jsHandleDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/localUtilsDispatcher.ts](packages/playwright-core/src/server/dispatchers/localUtilsDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/playwrightDispatcher.ts](packages/playwright-core/src/server/dispatchers/playwrightDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/tracingDispatcher.ts](packages/playwright-core/src/server/dispatchers/tracingDispatcher.ts)
- [packages/playwright-core/src/server/download.ts](packages/playwright-core/src/server/download.ts)
- [packages/playwright-core/src/server/playwright.ts](packages/playwright-core/src/server/playwright.ts)
- [packages/playwright-core/src/server/transport.ts](packages/playwright-core/src/server/transport.ts)
- [packages/protocol/spec/browserContext.yml](packages/protocol/spec/browserContext.yml)
- [packages/protocol/spec/frame.yml](packages/protocol/spec/frame.yml)
- [packages/protocol/spec/page.yml](packages/protocol/spec/page.yml)
- [packages/protocol/src/validator.ts](packages/protocol/src/validator.ts)
- [packages/utils/network.ts](packages/utils/network.ts)
- [tests/config/browserTest.ts](tests/config/browserTest.ts)
- [tests/config/remote-server-impl.js](tests/config/remote-server-impl.js)
- [tests/config/remoteServer.ts](tests/config/remoteServer.ts)
- [tests/library/browsertype-connect.spec.ts](tests/library/browsertype-connect.spec.ts)
- [tests/library/network-timeout.spec.ts](tests/library/network-timeout.spec.ts)
- [tests/library/signals.spec.ts](tests/library/signals.spec.ts)

</details>



This page provides an in-depth technical explanation of the internal Playwright channel protocol architecture — the declarative protocol defined in `protocol.yml`, the generation of strongly-typed client/server communication code, the runtime dispatcher pattern on the server side, JS handle serialization, remote server connection management via `PlaywrightServer`, and how this internal protocol interrelates with browser-level protocols like CDP, Juggler, and WebKit Inspector Protocol.

---

## Two-Layer Protocol Design

Playwright splits communication into two distinct layered protocols to isolate concerns:

| Layer                      | Scope                                              | Protocol                                         |
|----------------------------|---------------------------------------------------|-------------------------------------------------|
| **Internal channel protocol** | Client API ↔ Playwright server process           | Custom JSON-RPC-based protocol defined by `protocol.yml`, transported over WebSocket or pipes |
| **Browser protocol**         | Playwright server ↔ Connected browser engine      | Native browser automation protocols: CDP (Chromium), Juggler (Firefox), WebKit Inspector Protocol, WebDriver BiDi |

This arrangement cleanly separates browser-agnostic automation logic from browser-specific control details.

### Architecture Overview

```mermaid
flowchart LR
    subgraph "User Process (Natural Language Space)"
        CA["Client API\n(Page, BrowserContext, ...)"]
        CO["ChannelOwner (client proxy)\nGeneric wrapper"]
        CA --> CO
    end
    subgraph "Code Entity Space"
        TP["Pipe / WebSocket Transport\n(JSON messages)"]
        D["Dispatcher\nbase class"]
        SD["Specific Dispatchers\n(PageDispatcher, BrowserContextDispatcher, etc.)"]
        SO["Server Objects\n(Page, Context, ...)"]
        D --> SD
        SD --> SO
    end
    subgraph "Browser Process"
        BP["Browser Protocol\n(CDP / Juggler / WKI / BiDi)"]
        B["Browser Engine"]
        BP --> B
    end
    CO <--> TP <--> D
    SO <--> BP
```

This diagram shows how the client-facing natural language domain API maps through channel proxies (`ChannelOwner`) communicating over serialized messages to server-side dispatchers that mediate native browser protocols.

Sources:  
[packages/playwright-core/src/client/connection.ts:73-136](),  
[packages/playwright-core/src/server/dispatchers/dispatcher.ts:52-85]()

---

## The Internal Channel Protocol

### Protocol Definition: `protocol.yml`

Playwright protocol is defined as a YAML document that specifies:

- **Channels**: Represent remote objects (e.g., Browser, Page, Frame).
- **Commands**: Methods clients invoke remotely.
- **Events**: Server-initiated asynchronous notifications.
- **Initializers**: Object construction parameters.
- **Shared types and primitives**: Typed constructs for parameters/results.

This structured definition allows automatic generation of strongly typed protocol bindings and validators.

### Code Generation Pipeline

The protocol specification drives a codegen tool `generate_channels.js` producing several files:

| Output                 | Description                                                                                          |
|------------------------|--------------------------------------------------------------------------------------------------|
| `channels.d.ts` (client and server copies) | TypeScript declarations for all channel interfaces, command signatures, events, and initializers ([src/client/channels.d.ts](), [src/server/channels.d.ts]()) |
| `validator.ts`         | Runtime validators for command/event payloads using primitive validators to guarantee correct shapes ([packages/protocol/src/validator.ts]()) |
| `protocolMetainfo.ts`  | Metadata such as method titles, visibility, and groupings used for diagnostics and tracing ([packages/isomorphic/protocolMetainfo.ts]()) |

### Channel Object Hierarchy

Channels expose a hierarchical structure of remotely accessible objects, identified by a unique `guid`. Example of channel tree:

```mermaid
graph TD
    Root["Root\n(initialize → Playwright)"]
    PW["Playwright\n(chromium, firefox, webkit, android)"]
    BT["BrowserType\n(launch, connect)"]
    BR["Browser\n(newContext, close)"]
    BC["BrowserContext\n(newPage, tracing, etc.)"]
    PG["Page\n(navigate, click, evaluate)"]
    FR["Frame\n(goto, fill, locator)"]
    REQ["Request / Response / Route"]
    WS["WebSocket / WebSocketRoute"]
    EH["ElementHandle / JSHandle"]
    TR["Tracing"]
    ART["Artifact"]
    ARC["APIRequestContext"]
    LU["LocalUtils"]

    Root --> PW
    PW --> BT
    BT --> BR
    BR --> BC
    BC --> PG
    BC --> TR
    BC --> ARC
    PG --> FR
    PG --> REQ
    PG --> WS
    FR --> EH
    PW --> LU
```

Each node represents a "channel" object type that clients interact with.

Sources:  
[packages/playwright-core/src/client/connection.ts:91-136](),  
[packages/playwright-core/src/server/dispatchers/dispatcher.ts:167-183](),  
[packages/playwright-core/src/client/connection.ts:56-66]()

---

## Message Types and Data Flow

Playwright communication consists of JSON messages serialized over WebSocket or Pipe transports. There are three core message types:

| Message Type   | Direction        | Key Fields                                       | Description                                                        |
|----------------|------------------|-------------------------------------------------|--------------------------------------------------------------------|
| **Command**    | Client → Server  | `id`, `guid`, `method`, `params`, `metadata`    | Remote procedure call targeting a specific server-side channel.    |
| **Command reply** | Server → Client | `id`, `result` or `error`                        | Response or error result corresponding to a previously sent command.|
| **Event**      | Server → Client  | `guid`, `method`, `params`                        | Asynchronous event emitted by a server-side channel instance.     |

- `guid` identifies the remote object instance.
- `id` links request/reply pairs for method calls.
- `params` carries method-specific arguments.

This protocol supports multiplexing multiple channel instances simultaneously.

Sources:  
[packages/playwright-core/src/client/connection.ts:73-80](),  
[packages/playwright-core/src/server/dispatchers/dispatcher.ts:109-117](),  
[packages/playwright-core/src/server/dispatchers/dispatcher.ts:186-187]()

---

## Client-Side: `ChannelOwner` Proxy

On the client, `ChannelOwner<T>` serves as the proxy shell for a remote server-side channel of type `T`.

Key features:

- Maintains `guid`, channel transport handle, initial state.
- Methods mirror remote channel commands, sending JSON-RPC requests through `Connection`.
- Uses JavaScript Proxy to trap method calls and property accesses:
  - Validates parameters against protocol validators.
  - Dispatches calls asynchronously.
- Receives events emitted from the server asynchronously and triggers listeners.
- Registers itself within the client's `Connection` object map by `guid`.
- Implements subscription management (`updateSubscription`) to optimize event flow.

### Client-Side Class Schematic

```mermaid
classDiagram
    class ChannelOwner {
        +_channel: T
        +_connection: Connection
        +_guid: string
        +_type: string
        +_initializer: InitializerTraits
        +_createChannel(base)
    }
    class Page {
        +goto(url)
        +click(selector)
    }
    class BrowserContext {
        +newPage()
        +tracing: Tracing
    }
    class Connection {
        +_objects: Map~string, ChannelOwner~
        +sendMessageToServer(guid, method, params)
    }
    ChannelOwner <|-- Page
    ChannelOwner <|-- BrowserContext
    ChannelOwner o-- Connection
```

This layer offers type-safe idiomatic Playwright client APIs mapped to underlying RPC calls.

Sources:  
[packages/playwright-core/src/client/channelOwner.ts:34-147](),  
[packages/playwright-core/src/client/connection.ts:73-136]()

---

## Server-Side: Dispatcher Pattern

On the server, every remote channel is represented by a `Dispatcher` instance that bridges the channel protocol messages and internal `SdkObject` domain implementations.

### Key Dispatcher Characteristics

- Each `Dispatcher` wraps a corresponding internal object.
- It registers itself with the `DispatcherConnection` by a unique `guid`.
- Implements protocol commands as class methods following protocol declarations.
- Receives incoming commands, invokes internal logic on objects.
- Sends back command replies or emits events.
- Manages lifecycle and disposal of nested child dispatchers.
- Supports instrumentation for tracing, metadata, and error handling.

### Dispatcher Architecture Diagram

```mermaid
classDiagram
    class Dispatcher {
        +_object: SdkObject
        +_guid: string
        +_type: string
        +_connection: DispatcherConnection
        +_dispatchEvent(method, params)
        +_dispose()
    }
    class PlaywrightDispatcher {
        +initialize(params)
    }
    class DispatcherConnection {
        +_dispatcherByGuid: Map~string, Dispatcher~
        +sendEvent(dispatcher, method, params)
    }
    Dispatcher <|-- PlaywrightDispatcher
    Dispatcher o-- DispatcherConnection
```

This layer receives incoming JSON commands and dispatches them synchronously or asynchronously to internal implementations.

Sources:  
[packages/playwright-core/src/server/dispatchers/dispatcher.ts:52-163](),  
[packages/playwright-core/src/server/instrumentation.ts:49-74]()

---

## Serialization of JS Handles

JavaScript handles (`JSHandle` and `ElementHandle`) represent references to in-page JavaScript objects or DOM elements.

- JSHandles are serialized as protocol references (channels) rather than cloned values.
- The protocol supports embedding `SerializedValue` types, which can include remote channel references to handles.
- Support for passing JSHandles as command parameters or return values enables dynamic remote evaluation and interaction with page contexts.
- The internal serialization facilitates efficient handling without deep cloning or data loss.

This serialization is essential for Playwright's powerful remote script execution and element interaction capabilities.

Sources:  
[packages/protocol/src/validator.ts:1-185](),  
[packages/playwright-core/src/client/channels.d.ts:24-97]()

---

## Remote `PlaywrightServer` Connections

Playwright server exposes a WebSocket-based automation server implemented by the `PlaywrightServer` class (`src/remote/playwrightServer.ts`):

- Listens on a TCP port and upgrades connections to WebSocket.
- For each connected client, wraps the connection in a `PlaywrightConnection`, which owns a `DispatcherConnection`.
- Manages the lifecycle of dispatchers and internal Playwright instances.
- Supports connection concurrency controls via semaphores.
- Handles specialized modes e.g. reuse controller, extension mode.
- Performs JSON message parsing, validation, logging.
- On disconnects cleans up resources and triggers graceful teardown.

### Connection Lifecycle Sequence

```mermaid
sequenceDiagram
    participant Client
    participant PlaywrightServer
    participant PlaywrightConnection
    participant DispatcherConnection
    participant Dispatcher
    participant SdkObject

    Client->>PlaywrightServer: open WebSocket connection
    PlaywrightServer->>PlaywrightConnection: wrap transport in PlaywrightConnection
    PlaywrightConnection->>DispatcherConnection: create root and channel dispatchers
    Client->>PlaywrightConnection: send channel command/event JSON
    PlaywrightConnection->>DispatcherConnection: dispatch message to dispatcher
    DispatcherConnection->>Dispatcher: invoke method on server object
    Dispatcher->>SdkObject: execute internal logic
    SdkObject-->>Dispatcher: result or error
    Dispatcher->>DispatcherConnection: send reply or event
    DispatcherConnection->>PlaywrightConnection: serialize and send JSON response/event
    PlaywrightConnection->>Client: receive and handle JSON message
```

Sources:  
[packages/playwright-core/src/remote/playwrightServer.ts:33-153](),  
[packages/playwright-core/src/remote/playwrightConnection.ts:33-153]()

---

## Relation to Browser-Level Protocols

Underneath Playwright server dispatchers are native connections to browser engines that employ their own specialized protocols:

| Browser   | Native Protocol                      | Description                         |
|-----------|------------------------------------|-----------------------------------|
| Chromium  | Chrome DevTools Protocol (CDP)     | JSON RPC over WebSocket standard  |
| Firefox   | Juggler                            | XPCOM-based custom protocol       |
| WebKit    | WebKit Inspector Protocol (WKI)    | Protocol extended by Playwright   |
| BiDi      | WebDriver BiDi Protocol            | Emerging WebDriver standard       |

The server-side dispatchers translate high-level channel commands to browser-specific protocol messages, maintaining abstraction and uniform semantics.

This layered approach abstracts browser intricacies from the user and client API.

Sources:  
[packages/playwright-core/src/server/trace/recorder/tracing.ts:131-137](),  
[packages/playwright-core/src/server/instrumentation.ts:36-44]()

---

# Summary

- Playwright's internal channel protocol is declaratively specified in `protocol.yml`.
- Code generation builds TypeScript interfaces and validation code for strict and type-safe client/server RPC.
- Client `ChannelOwner` proxies provide typed remote object APIs over JSON messaging.
- Server `Dispatcher` classes invoke internal logic and relay events/replies.
- JSHandles are serialized as remote channel references for remote script manipulation.
- `PlaywrightServer` hosts a multiplexed WebSocket-based protocol server managing many client sessions.
- This channel protocol decouples the user API surface from native browser automation protocols (CDP, Juggler, WKI).

This clean architecture underpins Playwright’s robustness, flexibility, and multi-language client bindings.

---

# Additional Diagram: Mapping Natural Language Concepts to Code Entities

```mermaid
flowchart LR
    UserAPI[/"Client API (e.g. Page, BrowserContext)"/]
    ChannelOwner["ChannelOwner<T> (client proxy, generated)"]
    Connection["Connection (manages channels, dispatch)"]
    Transport["Transport (WebSocket/Pipe)"]
    PlaywrightConnection["PlaywrightConnection (server connection handler)"]
    DispatcherConnection["DispatcherConnection (server message dispatcher)"]
    Dispatcher["Dispatcher<T> (server channel handler)"]
    SdkObject["SdkObject (internal domain object)"]
    BrowserProtocol["Browser Protocol (CDP, Juggler, WKI, BiDi)"]
    Browser["Browser Engine Process"]

    UserAPI -->|method call| ChannelOwner
    ChannelOwner -->|JSON RPC message| Connection
    Connection -->|serialized JSON message| Transport
    Transport <--> PlaywrightConnection
    PlaywrightConnection --> DispatcherConnection
    DispatcherConnection --> Dispatcher
    Dispatcher --> SdkObject
    SdkObject --> BrowserProtocol
    BrowserProtocol --> Browser
```

Sources:  
[packages/playwright-core/src/client/channelOwner.ts:34-147](),  
[packages/playwright-core/src/remote/playwrightConnection.ts:33-153](),  
[packages/playwright-core/src/server/dispatchers/dispatcher.ts:52-163]()

---

# Additional Diagram: Protocol Code Generation Pipeline

```mermaid
flowchart TD
    ProtocolYAML["protocol.yml (protocol definition)"]
    GenerateCmd["generate_channels.js"]
    ChannelsClient["channels.d.ts (client)"]
    ChannelsServer["channels.d.ts (server)"]
    ValidatorTS["validator.ts (runtime validation)"]
    ProtocolMeta["protocolMetainfo.ts (metadata)"]

    ProtocolYAML --> GenerateCmd
    GenerateCmd --> ChannelsClient
    GenerateCmd --> ChannelsServer
    GenerateCmd --> ValidatorTS
    GenerateCmd --> ProtocolMeta

    ChannelsClient -->|used by| ClientCode["Client API Code (ChannelOwner, Connection)"]
    ChannelsServer -->|used by| ServerCode["Server Dispatchers"]
    ValidatorTS -->|runtime checking| ClientCode & ServerCode
    ProtocolMeta -->|provides| DiagnosticsAndTracing["Tracing, diagnostics tooling"]
```

Sources:  
[packages/protocol/src/validator.ts:1-185](),  
[packages/isomorphic/protocolMetainfo.ts:17-21](),  
[packages/playwright-core/src/client/channels.d.ts:1-120](),  
[packages/playwright-core/src/server/channels.d.ts:1-121]()

---

# Sources

- [packages/playwright-core/src/client/connection.ts:73-136]()
- [packages/playwright-core/src/server/dispatchers/dispatcher.ts:52-163]()
- [packages/playwright-core/src/client/channelOwner.ts:34-147]()
- [packages/playwright-core/src/remote/playwrightServer.ts:33-153]()
- [packages/playwright-core/src/remote/playwrightConnection.ts:33-153]()
- [packages/protocol/src/validator.ts:1-185]()
- [packages/playwright-core/src/client/channels.d.ts:1-120]()
- [packages/playwright-core/src/server/channels.d.ts:1-121]()
- [packages/isomorphic/protocolMetainfo.ts:17-21]()
- [packages/playwright-core/src/server/instrumentation.ts:36-74]()
- [packages/playwright-core/src/server/trace/recorder/tracing.ts:131-137]()

---

# Page: MCP Browser Automation Server

# MCP Browser Automation Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/playwright-dev/tools.md](.claude/skills/playwright-dev/tools.md)
- [.gitignore](.gitignore)
- [examples/todomvc/.claude/agents/playwright-test-generator.md](examples/todomvc/.claude/agents/playwright-test-generator.md)
- [examples/todomvc/.claude/agents/playwright-test-healer.md](examples/todomvc/.claude/agents/playwright-test-healer.md)
- [examples/todomvc/.claude/agents/playwright-test-planner.md](examples/todomvc/.claude/agents/playwright-test-planner.md)
- [examples/todomvc/.claude/prompts/playwright-test-coverage.md](examples/todomvc/.claude/prompts/playwright-test-coverage.md)
- [examples/todomvc/.claude/prompts/playwright-test-heal.md](examples/todomvc/.claude/prompts/playwright-test-heal.md)
- [examples/todomvc/.github/agents/playwright-test-generator.agent.md](examples/todomvc/.github/agents/playwright-test-generator.agent.md)
- [examples/todomvc/.github/agents/playwright-test-healer.agent.md](examples/todomvc/.github/agents/playwright-test-healer.agent.md)
- [examples/todomvc/.github/agents/playwright-test-planner.agent.md](examples/todomvc/.github/agents/playwright-test-planner.agent.md)
- [examples/todomvc/.github/prompts/playwright-test-coverage.prompt.md](examples/todomvc/.github/prompts/playwright-test-coverage.prompt.md)
- [examples/todomvc/.vscode/mcp.json](examples/todomvc/.vscode/mcp.json)
- [packages/isomorphic/manualPromise.ts](packages/isomorphic/manualPromise.ts)
- [packages/isomorphic/mimeType.ts](packages/isomorphic/mimeType.ts)
- [packages/playwright-core/src/remote/playwrightWebSocketServer.ts](packages/playwright-core/src/remote/playwrightWebSocketServer.ts)
- [packages/playwright-core/src/tools/backend/browserBackend.ts](packages/playwright-core/src/tools/backend/browserBackend.ts)
- [packages/playwright-core/src/tools/backend/console.ts](packages/playwright-core/src/tools/backend/console.ts)
- [packages/playwright-core/src/tools/backend/context.ts](packages/playwright-core/src/tools/backend/context.ts)
- [packages/playwright-core/src/tools/backend/cookies.ts](packages/playwright-core/src/tools/backend/cookies.ts)
- [packages/playwright-core/src/tools/backend/evaluate.ts](packages/playwright-core/src/tools/backend/evaluate.ts)
- [packages/playwright-core/src/tools/backend/files.ts](packages/playwright-core/src/tools/backend/files.ts)
- [packages/playwright-core/src/tools/backend/form.ts](packages/playwright-core/src/tools/backend/form.ts)
- [packages/playwright-core/src/tools/backend/idleTimer.ts](packages/playwright-core/src/tools/backend/idleTimer.ts)
- [packages/playwright-core/src/tools/backend/keyboard.ts](packages/playwright-core/src/tools/backend/keyboard.ts)
- [packages/playwright-core/src/tools/backend/logFile.ts](packages/playwright-core/src/tools/backend/logFile.ts)
- [packages/playwright-core/src/tools/backend/mouse.ts](packages/playwright-core/src/tools/backend/mouse.ts)
- [packages/playwright-core/src/tools/backend/navigate.ts](packages/playwright-core/src/tools/backend/navigate.ts)
- [packages/playwright-core/src/tools/backend/network.ts](packages/playwright-core/src/tools/backend/network.ts)
- [packages/playwright-core/src/tools/backend/pdf.ts](packages/playwright-core/src/tools/backend/pdf.ts)
- [packages/playwright-core/src/tools/backend/response.ts](packages/playwright-core/src/tools/backend/response.ts)
- [packages/playwright-core/src/tools/backend/route.ts](packages/playwright-core/src/tools/backend/route.ts)
- [packages/playwright-core/src/tools/backend/screenshot.ts](packages/playwright-core/src/tools/backend/screenshot.ts)
- [packages/playwright-core/src/tools/backend/storage.ts](packages/playwright-core/src/tools/backend/storage.ts)
- [packages/playwright-core/src/tools/backend/tab.ts](packages/playwright-core/src/tools/backend/tab.ts)
- [packages/playwright-core/src/tools/backend/tabs.ts](packages/playwright-core/src/tools/backend/tabs.ts)
- [packages/playwright-core/src/tools/backend/tracing.ts](packages/playwright-core/src/tools/backend/tracing.ts)
- [packages/playwright-core/src/tools/backend/verify.ts](packages/playwright-core/src/tools/backend/verify.ts)
- [packages/playwright-core/src/tools/backend/video.ts](packages/playwright-core/src/tools/backend/video.ts)
- [packages/playwright-core/src/tools/backend/webstorage.ts](packages/playwright-core/src/tools/backend/webstorage.ts)
- [packages/playwright-core/src/tools/mcp/config.d.ts](packages/playwright-core/src/tools/mcp/config.d.ts)
- [packages/playwright-core/src/tools/mcp/config.ts](packages/playwright-core/src/tools/mcp/config.ts)
- [packages/playwright-core/src/tools/mcp/configIni.ts](packages/playwright-core/src/tools/mcp/configIni.ts)
- [packages/playwright-core/src/tools/mcp/index.ts](packages/playwright-core/src/tools/mcp/index.ts)
- [packages/playwright-core/src/tools/mcp/program.ts](packages/playwright-core/src/tools/mcp/program.ts)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/storage-state.md](packages/playwright-core/src/tools/skills/playwright-cli/references/storage-state.md)
- [packages/playwright-core/src/tools/utils/connect.ts](packages/playwright-core/src/tools/utils/connect.ts)
- [packages/playwright-core/src/tools/utils/mcp/DEPS.list](packages/playwright-core/src/tools/utils/mcp/DEPS.list)
- [packages/playwright-core/src/tools/utils/mcp/http.ts](packages/playwright-core/src/tools/utils/mcp/http.ts)
- [packages/playwright-core/src/tools/utils/mcp/server.ts](packages/playwright-core/src/tools/utils/mcp/server.ts)
- [packages/playwright/src/agents/generateAgents.ts](packages/playwright/src/agents/generateAgents.ts)
- [packages/playwright/src/agents/playwright-test-healer.agent.md](packages/playwright/src/agents/playwright-test-healer.agent.md)
- [packages/playwright/src/agents/playwright-test-planner.agent.md](packages/playwright/src/agents/playwright-test-planner.agent.md)
- [packages/playwright/src/mcp/test/browserBackend.ts](packages/playwright/src/mcp/test/browserBackend.ts)
- [packages/playwright/src/mcp/test/generatorTools.ts](packages/playwright/src/mcp/test/generatorTools.ts)
- [packages/playwright/src/mcp/test/plannerTools.ts](packages/playwright/src/mcp/test/plannerTools.ts)
- [packages/playwright/src/mcp/test/streams.ts](packages/playwright/src/mcp/test/streams.ts)
- [packages/playwright/src/mcp/test/testBackend.ts](packages/playwright/src/mcp/test/testBackend.ts)
- [packages/playwright/src/mcp/test/testContext.ts](packages/playwright/src/mcp/test/testContext.ts)
- [packages/playwright/src/mcp/test/testTool.ts](packages/playwright/src/mcp/test/testTool.ts)
- [packages/playwright/src/mcp/test/testTools.ts](packages/playwright/src/mcp/test/testTools.ts)
- [packages/utils/fileUtils.ts](packages/utils/fileUtils.ts)
- [packages/utils/httpServer.ts](packages/utils/httpServer.ts)
- [packages/utils/wsServer.ts](packages/utils/wsServer.ts)
- [tests/library/browser-server.spec.ts](tests/library/browser-server.spec.ts)
- [tests/mcp/cdp.spec.ts](tests/mcp/cdp.spec.ts)
- [tests/mcp/cli-config.spec.ts](tests/mcp/cli-config.spec.ts)
- [tests/mcp/cli-navigation.spec.ts](tests/mcp/cli-navigation.spec.ts)
- [tests/mcp/cli-test.spec.ts](tests/mcp/cli-test.spec.ts)
- [tests/mcp/config-resolve.spec.ts](tests/mcp/config-resolve.spec.ts)
- [tests/mcp/config.ini.spec.ts](tests/mcp/config.ini.spec.ts)
- [tests/mcp/config.spec.ts](tests/mcp/config.spec.ts)
- [tests/mcp/cookies.spec.ts](tests/mcp/cookies.spec.ts)
- [tests/mcp/dialogs.spec.ts](tests/mcp/dialogs.spec.ts)
- [tests/mcp/evaluate.spec.ts](tests/mcp/evaluate.spec.ts)
- [tests/mcp/file-paths.spec.ts](tests/mcp/file-paths.spec.ts)
- [tests/mcp/files.spec.ts](tests/mcp/files.spec.ts)
- [tests/mcp/fixtures.ts](tests/mcp/fixtures.ts)
- [tests/mcp/form.spec.ts](tests/mcp/form.spec.ts)
- [tests/mcp/generator.spec.ts](tests/mcp/generator.spec.ts)
- [tests/mcp/http.spec.ts](tests/mcp/http.spec.ts)
- [tests/mcp/idle-timeout.spec.ts](tests/mcp/idle-timeout.spec.ts)
- [tests/mcp/launch.spec.ts](tests/mcp/launch.spec.ts)
- [tests/mcp/library.spec.ts](tests/mcp/library.spec.ts)
- [tests/mcp/planner.spec.ts](tests/mcp/planner.spec.ts)
- [tests/mcp/route.spec.ts](tests/mcp/route.spec.ts)
- [tests/mcp/screenshot.spec.ts](tests/mcp/screenshot.spec.ts)
- [tests/mcp/secrets.spec.ts](tests/mcp/secrets.spec.ts)
- [tests/mcp/sse.spec.ts](tests/mcp/sse.spec.ts)
- [tests/mcp/tabs.spec.ts](tests/mcp/tabs.spec.ts)
- [tests/mcp/tracing.spec.ts](tests/mcp/tracing.spec.ts)
- [tests/mcp/verify.spec.ts](tests/mcp/verify.spec.ts)
- [tests/mcp/video.spec.ts](tests/mcp/video.spec.ts)

</details>



This page documents the Model Context Protocol (MCP) browser automation server embedded in the Playwright codebase. It provides a high-level overview of its core components and workflows including the CLI entrypoint, configuration resolution, browser context factory variants, the `BrowserServerBackend` tool system, HTTP/SSE transports, the `@playwright/test` MCP backend, and the AI agent scaffolding system.

For detailed technical deep-dives on specific parts like the Chrome Extension and CDP Relay, see [Chrome Extension and CDP Relay](#8.3.1).

---

## CLI Entry Point and Command Processing

The MCP server is primarily run as a CLI tool that manages browser automation sessions and executes client requests. The main program logic is implemented in `packages/playwright-core/src/tools/mcp/program.ts`.

- The CLI parses command-line options and resolves them into a runtime `FullConfig`.
- It manages lifecycle of browser sessions either by creating new browser daemons or connecting to existing endpoints.
- The MCP server exposes a set of tools mapped to commands which clients invoke.
  
### Command Execution Flow Overview

```mermaid
graph TD
    subgraph "CLI Client Space [program.ts]"
        A["decorateMCPCommand(command)"]
        A --> B["resolveCLIConfigForMCP(cliOptions)"]
        B --> C["createBrowserWithInfo(config, clientInfo)"]
        C --> D["BrowserContextFactory creates Browser instance"]
        D --> E["BrowserServerBackend (tool framework) initialized"]
    end
    
    subgraph "Tool Invocation [browserBackend.ts]"
        E --> F["callTool(toolName, args)"]
        F --> G["Tool logic (e.g., navigate, evaluate, snapshot)"]
    end
```

The CLI options are merged into a full configuration guiding browser launching and context creation before tools are executed.

Sources: [packages/playwright-core/src/tools/mcp/program.ts:1-110](), [packages/playwright-core/src/tools/mcp/config.ts:120-150](), [packages/playwright-core/src/tools/mcp/browserFactory.ts:40-90]()

---

## Configuration Resolution: From CLIOptions to FullConfig

Configuration resolution in MCP follows a layered merge of defaults, config files, environment variables, and CLI flags to produce a usable runtime `FullConfig`.

```mermaid
flowchart TD
    CLIOptions["CLI Options"]
    EnvVars["Environment Variables (PLAYWRIGHT_MCP_*)"]
    FileConfig["Config File (.playwright/cli.config.json)"]

    CLIOptions --> Merge["mergeConfig(...)"]
    EnvVars --> Merge
    FileConfig --> Merge
    Merge --> Validate["validateBrowserConfig(...)"]
    Validate --> FullConfig["FullConfig Object"]
```

Key points include:

- Default settings provide sensible base values.
- Config files can be per-project or global.
- Environment variables offer overrides for CI or environment-specific customization.
- Browser-specific validation enforces correct options and sets headless defaults.
- Output directory paths are validated to avoid system directories.

Sources: [packages/playwright-core/src/tools/mcp/config.ts:120-150](), [tests/mcp/cli-config.spec.ts:15-50]()

---

## BrowserContextFactory Variants

MCP supports multiple browser context creation strategies through distinct `BrowserContextFactory` implementations. The factory responsible is selected in `createBrowserWithInfo`, which encapsulates choice based on config.

| Factory Variant | Implementation Details | Behavior Description |
|-----------------|------------------------|----------------------|
| **Isolated Browser** | `createIsolatedBrowser` launches a new browser instance per client with an ephemeral profile. | Fresh browser with in-memory profile ensuring session isolation. [packages/playwright-core/src/tools/mcp/browserFactory.ts:110-130]() |
| **Persistent Context** | `createPersistentBrowser` uses `launchPersistentContext` for durable browser profiles with user data directories. | Enables session persistence: cookies, storage, settings. [packages/playwright-core/src/tools/mcp/browserFactory.ts:150-190]() |
| **CDP Browser** | `createCDPBrowser` connects to an existing browser via Chrome DevTools Protocol. | Attaches remotely to Chromium-family browsers (chrome, msedge). [packages/playwright-core/src/tools/mcp/browserFactory.ts:130-140]() |
| **Remote Browser** | `createRemoteBrowser` connects via WebSocket to a remote Playwright server endpoint. | Connects to remote MCP or Playwright servers. [packages/playwright-core/src/tools/mcp/browserFactory.ts:140-160]() |
| **Extension Browser** | Connects through the Playwright Chrome Extension that relays to MCP. | Allows automation via installed browser extensions (Chrome, Edge). [packages/playwright-core/src/tools/mcp/extensionContextFactory.ts:20-38]() |

### Workspace Isolation

To isolate concurrent users or workspaces, MCP hashes workspace paths and associates them with context instances, preventing data leakage or cross-session interference.

Sources: [packages/playwright-core/src/tools/mcp/browserFactory.ts:40-90](), [packages/playwright-core/src/tools/mcp/extensionContextFactory.ts:20-38](), [tests/mcp/cli-fixtures.ts:120-140]()

---

## BrowserServerBackend and Tool Invocation Framework

At the core of MCP's browser automation is the `BrowserServerBackend` class, implementing the server backend tool interface. It manages browser contexts, tabs, and delegates tool calls for automation commands.

### Tool Invocation Model

- Each tool is defined with a Zod schema specifying input validation.
- Tools expose a `handle` method implementing their logic, acting on context, tabs, or pages.
- Clients call `callTool()` on the backend by specifying tool name and parameters.
- Tabs and browser contexts are tracked and operated on within backend classes like `Tab` and `Context`.

```mermaid
classDiagram
    class BrowserServerBackend {
      +initialize(clientInfo)
      +callTool(toolName, params)
      +dispose()
    }
    class Tool {
      +schema: ZodSchema
      +handle(context, params)
    }
    class Tab {
      +page: Page
      +context: Context
    }

    BrowserServerBackend --> Tool : "Invokes tools via callTool()"
    Tool --> Tab : "Operates on browser tabs"
    BrowserServerBackend --> Context : "Manages Context & Tabs lifecycle"
```

This modular design simplifies adding new capabilities and isolates browser lifecycle concerns.

Sources: [packages/playwright-core/src/tools/backend/browserBackend.ts:30-110](), [packages/playwright-core/src/tools/backend/tab.ts:70-150]()

---

## HTTP and SSE Transport Layers

MCP supports multiple communication transports between clients and the server:

- **HTTP Transport:** Provides a RESTful HTTP interface for MCP tool calls, supporting sessions and JSON-RPC style semantics.
  
- **SSE (Server-Sent Events) Transport:** Enables streaming server events and logs to clients efficiently.

The robustness of these protocols is validated in automated tests, checking scenarios with multiple clients, session lifecycle (creation/deletion), and graceful handling of browser lifecycle events.

Sources: [tests/mcp/http.spec.ts:60-140](), [packages/playwright-core/src/tools/utils/mcp/server.ts:20-65]()

---

## The `@playwright/test` MCP Backend Tools

Playwright's test runner provides an MCP backend exposing specialized test-related tools. These tools enable running, listing, and debugging tests over MCP.

| MCP Tool Name | Description | Implementation Location |
|---------------|-------------|-------------------------|
| `test_list` | Lists tests discovered by the test runner | packages/playwright/src/mcp/test/testTools.ts |
| `test_run` | Runs tests or specified test suites | packages/playwright/src/mcp/test/testTools.ts |
| `test_debug` | Runs individual tests with inspector attached for debugging | packages/playwright/src/mcp/test/testTools.ts |

These tools interface tightly with the test runner's internal APIs and report results over MCP.

Sources: [packages/playwright/src/mcp/test/testTools.ts:20-88](), [packages/playwright/src/mcp/test/testBackend.ts:20-70]()

---

## AI Agent Scaffolding System

Playwright includes an AI agent scaffolding system to automate test generation, healing, and planning using modern LLMs (Large Language Models).

### Agent Generators

- **ClaudeGenerator:** Generates agent definitions for the Anthropic Claude agent via `.claude/agents/*.md`.
- **CodexGenerator:** Outputs snake_case toml config files for the OpenAI Codex environment.
- **OpencodeGenerator:** Builds scaffolding and prompt templates for an OpenCode LLM environment.

These generators parse `.agent.md` specifications describing tools, instructions, and examples and create tooling configuration files.

### Typical AI Agents Scaffolded

- **Planner Agent:** Strategizes the test plan based on user input and context.
- **Generator Agent:** Converts plans into executable Playwright test code.
- **Healer Agent:** Addresses test failures through intelligent fixes.

```mermaid
flowchart TB
    subgraph "AI Agent Scaffolding System [generateAgents.ts]"
        A[".agent.md specs"] --> B["AgentSpec parser"]
        B --> C["ClaudeGenerator (.claude/agents/*.md)"]
        B --> D["CodexGenerator (.codex/*.toml)"]
        B --> E["OpencodeGenerator (opencode.json, prompts)"]
        C --> F["AI agents: Planner, Generator, Healer"]
    end
```

This structure allows Playwright to integrate AI-powered workflows directly into the MCP-based automation infrastructure.

Sources: [packages/playwright/src/agents/generateAgents.ts:30-150](), [packages/playwright/src/agents/generateAgents.ts:150-200]()

---

# Summary Diagram: MCP Server Logical Architecture and Key Code Entities

```mermaid
graph LR
  subgraph "CLI Layer"
    CLI["program.ts (decorateMCPCommand)"]
    Config["config.ts (resolveCLIConfigForMCP)"]
  end

  subgraph "Browser Factory Layer"
    BrowserFactory["browserFactory.ts (createBrowserWithInfo)"]
    IsolatedBrowser["createIsolatedBrowser()"]
    PersistentBrowser["createPersistentBrowser()"]
    CDPBrowser["createCDPBrowser()"]
    RemoteBrowser["createRemoteBrowser()"]
    ExtensionBrowser["createExtensionBrowser()"]
  end

  subgraph "Backend Tool Layer"
    BrowserBackend["browserBackend.ts (BrowserServerBackend)"]
    Tools["tools defined via defineTool()"]
    Tabs["tab.ts (Tab abstraction)"]
    Contexts["context.ts (Context abstraction)"]
  end

  subgraph "Test MCP Backend"
    TestTools["testTools.ts (test_list, test_run, test_debug)"]
  end

  subgraph "AI Agent Scaffolding"
    Agents["generateAgents.ts (ClaudeGenerator, CodexGenerator, OpencodeGenerator)"]
  end

  CLI --> Config --> BrowserFactory --> BrowserBackend --> Tools
  BrowserBackend --> Tabs
  BrowserBackend --> Contexts
  TestTools --> BrowserBackend
  Agents -.-> TestTools
```

---

# Further Reading

- For details on the Chrome Extension and CDP Relay used to bridge browser tabs to MCP, see [Chrome Extension and CDP Relay](#8.3.1).
- For deep dives into MCP Tool definitions and the backend, see `packages/playwright-core/src/tools/backend/`.
- To understand test integration and the test runner backend tools, see `packages/playwright/src/mcp/test/`.
- Learn about the internal MCP transport implementations in `packages/playwright-core/src/tools/utils/mcp/`.

---

Sources:

- [packages/playwright-core/src/tools/mcp/program.ts:1-110]()
- [packages/playwright-core/src/tools/mcp/config.ts:120-150]()
- [packages/playwright-core/src/tools/mcp/browserFactory.ts:40-90]()
- [packages/playwright-core/src/tools/backend/browserBackend.ts:30-110]()
- [packages/playwright-core/src/tools/backend/tab.ts:70-150]()
- [tests/mcp/http.spec.ts:60-140]()
- [packages/playwright/src/mcp/test/testTools.ts:20-88]()
- [packages/playwright/src/agents/generateAgents.ts:30-150]()

---

# Page: Chrome Extension and CDP Relay

# 8.3.1 Chrome Extension and CDP Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/README.md](packages/extension/README.md)
- [packages/extension/src/background.ts](packages/extension/src/background.ts)
- [packages/extension/src/connectedTabGroup.ts](packages/extension/src/connectedTabGroup.ts)
- [packages/extension/src/pendingConnection.ts](packages/extension/src/pendingConnection.ts)
- [packages/extension/src/relayConnection.ts](packages/extension/src/relayConnection.ts)
- [packages/extension/src/ui/connect.css](packages/extension/src/ui/connect.css)
- [packages/extension/src/ui/connect.tsx](packages/extension/src/ui/connect.tsx)
- [packages/extension/src/ui/status.tsx](packages/extension/src/ui/status.tsx)
- [packages/extension/src/ui/tabItem.tsx](packages/extension/src/ui/tabItem.tsx)
- [packages/playwright-core/src/tools/index.ts](packages/playwright-core/src/tools/index.ts)
- [packages/playwright-core/src/tools/mcp/browserFactory.ts](packages/playwright-core/src/tools/mcp/browserFactory.ts)
- [packages/playwright-core/src/tools/mcp/browserModel.ts](packages/playwright-core/src/tools/mcp/browserModel.ts)
- [packages/playwright-core/src/tools/mcp/cdpRelay.ts](packages/playwright-core/src/tools/mcp/cdpRelay.ts)
- [packages/playwright-core/src/tools/mcp/cdpRelayV2.ts](packages/playwright-core/src/tools/mcp/cdpRelayV2.ts)
- [packages/playwright-core/src/tools/mcp/extensionContextFactory.ts](packages/playwright-core/src/tools/mcp/extensionContextFactory.ts)
- [packages/playwright-core/src/tools/mcp/protocol.ts](packages/playwright-core/src/tools/mcp/protocol.ts)
- [packages/playwright-core/src/tools/utils/extension.ts](packages/playwright-core/src/tools/utils/extension.ts)
- [packages/utils/chromiumChannels.ts](packages/utils/chromiumChannels.ts)
- [tests/extension/cli.spec.ts](tests/extension/cli.spec.ts)
- [tests/extension/extension-fixtures.ts](tests/extension/extension-fixtures.ts)
- [tests/extension/extension.spec.ts](tests/extension/extension.spec.ts)
- [tests/extension/multi-connection.spec.ts](tests/extension/multi-connection.spec.ts)
- [tests/extension/playwright.config.ts](tests/extension/playwright.config.ts)
- [tests/extension/tab-grouping.spec.ts](tests/extension/tab-grouping.spec.ts)
- [tests/extension/tab-management.spec.ts](tests/extension/tab-management.spec.ts)
- [tests/mcp/remote-endpoint.spec.ts](tests/mcp/remote-endpoint.spec.ts)

</details>



This page documents the Playwright Chrome Extension and the associated CDP (Chrome DevTools Protocol) Relay that bridges the extension tabs to Playwright over CDP. It covers the core implementation details of the `packages/extension` components, including the background service worker, the relay connection to the CLI/MCP server, management of connected tab groups, the connection UI, and the `cdpRelay` server that facilitates browser automation connections. This leaf page provides a comprehensive technical overview of key components, data flows, class responsibilities, and important functions/classes.

---

## Overview and Purpose

Playwright uses a specialized Chromium extension to enable deep browser automation functionalities in MCP (Model Context Protocol) mode. The extension consists of a background service worker and UI pages that manage tab connections, user permissions, and debugging attachments. It connects over WebSocket to a local CDP relay server, which then connects to Playwright's MCP backend. This design enables Playwright to control browser tabs remotely via CDP while integrating tightly with the Chrome extension to mimic native DevTools debugging communication.

The CDP Relay server acts as a bridge, forwarding Chrome DevTools Protocol commands and events bidirectionally between the Playwright MCP server and the Chrome extension. It provides distinct WebSocket endpoints for both the Playwright CLI/MCP server (`/cdp/{uuid}`) and the extension WebSocket (`/extension/{uuid}`). The extension UI (connect page) allows users to select and authorize tabs for automation and manages connection status.

---

## Core Components and Their Responsibilities

### 1. Background Service Worker (`packages/extension/src/background.ts`)

- **Role:** The core persistent part of the Chrome extension that manages all active connections and communication with Playwright clients.
- **Responsibilities:**
  - Listening to inbound messages from UI pages and tabs.
  - Maintaining connection state and managing `ConnectedTabGroup` instances representing connected tab groups.
  - Handling messages for:
    - `connectionRequested` — storing pending connections for user approval.
    - `getTabs` — enumerating all tabs eligible for debugging (excluding non-debuggable ones and already connected tabs).
    - `connectToTab` — authorizing and creating an active connected tab group for a specific tab.
    - `getConnectionStatus` — reporting all active connections and their tabs.
    - `disconnect` — terminating active connections.
    - `keepalive` — keeping the background service worker alive in Manifest v3.
  - Managing tab grouping under a uniquely styled Chrome tab group to visually cluster tabs connected by Playwright.
  - Enforcing one-client-per-tab exclusivity and closing the selection tab after connecting a real tab.
  - Opening a status tab when the extension icon is clicked.
- **Key Class:** `PlaywrightExtension`

### 2. CDP Relay Server (`packages/playwright-core/src/tools/mcp/cdpRelay.ts`)

- **Role:** A WebSocket server that bridges Playwright MCP and the Chrome extension, forwarding CDP messages and Firefox DevTools-like communication transparently.
- **Key Class:** `CDPRelayServer`
- **Functionality:**
  - Serves two WebSocket endpoints:
    - `/cdp/{uuid}`: Full CDP interface exposed to Playwright MCP.
    - `/extension/{uuid}`: Extension WebSocket connection to the relay.
  - Generates unique endpoint paths with UUIDs on each run.
  - Exposes methods to:
    - Start listening on an ephemeral port.
    - Open the extension connect page inside the browser with relay URL, client info, and protocol version query parameters.
    - Await extension connection with a timeout, optionally secured with a token.
    - Forward messages bidirectionally between the MCP server and the extension.
    - Handle protocol version compatibility and connection errors gracefully.
  - Uses environment variables to override protocol version and extension connection timeout for testing.
  - Invokes Playwright to connect to the Chromium extension via CDP through the relay.
- **Message Flow:** Relays CDP commands/events from MCP server to extension, which uses Chrome debugger APIs to control tabs.
  
### 3. Extension Browser Factory (`packages/playwright-core/src/tools/mcp/extensionContextFactory.ts`)

- **Role:** Factory function to create a Playwright `Browser` instance connected to the browser via extension relay.
- **Function:** `createExtensionBrowser(channel, executablePath, customUserDataDir, profileDirName, clientName)`
- **Process:**
  - Determines the user-data directory and profile containing the extension, either from environment or defaults.
  - Validates the extension is installed in the profile directory using `findPlaywrightExtensionProfile` and `isExtensionInstalledInProfile`.
  - Instantiates `CDPRelayServer` and starts the relay.
  - Waits for the extension to connect to the relay server, opening the extension's connect page automatically.
  - Connects Playwright to the relay's CDP endpoint using `chromium.connectOverCDP`.
  - Attaches `disconnected` event to clean up the relay server on browser closure.
- **Errors:** Throws if the extension is not installed or executable is not found.

### 4. Extension UI (Connect Page) (`packages/extension/src/ui/connect.tsx`)

- **Role:** React-based user interface for the extension's connection page (`connect.html`) where users authorize Playwright connections.
- **Functionality:**
  - Parses query parameters for relay URL (`mcpRelayUrl`), protocol version, and optional token.
  - Validates that the relay URL points to localhost to ensure security.
  - Checks protocol version compatibility, displaying an error UI if the client asks for an unsupported version.
  - Sends a `connectionRequested` message to the background service worker to register the connection attempt.
  - Displays a tab selector UI where users can see available tabs.
  - Presents warnings and security notices explaining the risks of allowing full browser access.
  - Allows user to "Allow & select" a tab to authorize its connection to Playwright.
  - Automatically tries to connect if a valid auth token is provided in URL (token-bypass).
  - Sends periodic keepalive pings to keep the MV3 service worker from being suspended during user interaction.
- **UI States:** Connecting, Connected, Error (including version mismatch), and tab selection.
- **Security:** Prevents unauthorized connections with token and hostname checks.

### 5. Relay Connection (`packages/extension/src/relayConnection.ts`)

- **Role:** Manages the in-extension WebSocket connection to the CDP relay server and forwarding of CDP commands/events.
- **Responsibilities:**
  - Opens WebSocket connection to the relay server's extension WebSocket endpoint.
  - Maintains a registry of tabs with active debugger attachments.
  - Handles attaching/detaching Chrome debugger to tabs using the Chrome `debugger` API.
  - Forwards predetermined allowed Chrome commands (`chrome.debugger.attach`, `chrome.debugger.detach`, `chrome.debugger.sendCommand`, `chrome.tabs.create`, `chrome.tabs.remove`) from the relay to Chrome APIs.
  - Listens to Chrome debugger events (`onEvent`, `onDetach`) and Chrome tabs events (`onCreated`, `onRemoved`) and forwards them back to the relay.
  - Implements automatic reattach logic for detached tabs with cooldowns to provide reliability.
  - Provides `ontabattached`, `ontabdetached`, and `onclose` callbacks for higher-level management.
  - Supports a handshake with Playwright indicating initialization completed to enable replaying buffered CDP traffic.

---

## Data Flow and Interactions

```mermaid
flowchart TD
  subgraph Playwright_MCP_Server
    MCP[Playwright MCP CLI/Server]
    CDPRelay["CDPRelayServer (cdpRelay.ts)"]
    ExtFactory["createExtensionBrowser() (extensionContextFactory.ts)"]
  end

  subgraph Chromium_Browser
    Browser[Chromium Browser with Playwright Extension]
    ConnectPage["Extension Connect Page UI (ui/connect.tsx)"]
    Background["Extension Background SW (background.ts)"]
    RelayConn["RelayConnection (relayConnection.ts)"]
    ConnectedGroup["ConnectedTabGroup (connectedTabGroup.ts)"]
    Tabs["Chrome Tabs (via chrome.debugger API)"]
  end

  MCP -- WebSocket CDP connection --> CDPRelay
  CDPRelay -- WebSocket relay --> RelayConn
  RelayConn -- chrome.debugger API --> Tabs
  Background -- manages --> ConnectedGroup
  ConnectPage <-- Messaging --> Background
  ConnectPage -- connects --> RelayConn
  ExtFactory -- launches --> Browser
  Browser -- hosts --> ConnectPage & Background & Tabs
```

- Playwright MCP launches a browser connected over CDP via `createExtensionBrowser`.
- `CDPRelayServer` exposes WebSocket endpoints and manages relay of CDP messages.
- Extension UI (`connect.html`) connects to the relay's extension endpoint to establish communication.
- The background service worker manages connection states and user interactions.
- `RelayConnection` inside the extension handles all Chrome debugger API forwarding.
- Connected tabs are grouped visually using `ConnectedTabGroup`.
- Chrome tabs are controlled via the debugger APIs exposed by the extension.

---

## Detailed Technical Explanation

### CDP Relay Server (`CDPRelayServer`)

- Instantiated with browser channel, executable path, user data directory, and profile directory parameters.
- Generates unique WebSocket paths for CDP (`/cdp/{uuid}`) and extension WebSocket (`/extension/{uuid}`).
- Uses `WSServer` to listen on an ephemeral port, only allowing upgrade requests to these paths.
- Incoming `/cdp/{uuid}` connections are accepted as MCP CLI clients; `/extension/{uuid}` are accepted as extension clients.
- Upon start, launches a Chromium browser process and opens the extension's connect page with parameters including:
  - `mcpRelayUrl` (WebSocket URL of the relay)
  - `client` JSON-encoded client info (client name)
  - Requested `protocolVersion`
  - Optional authorization `token`
- Awaits extension WebSocket connection, enforcing a timeout (default 30 seconds).
- Upon connection:
  - Establishes a `chromium.connectOverCDP` connection to the relay's CDP endpoint.
  - Returns the Playwright `Browser` instance for automation.
- Failure to connect yields informative errors including instructions to verify extension installation or token correctness.
- Supports protocol version overriding via the `PWTEST_EXTENSION_PROTOCOL` environment variable.

### Background Service Worker (`PlaywrightExtension`)

- Holds sets of active connections (`_connections`) and pending connections awaiting user approval (`_pendingConnections`).
- Assigns unique increasing IDs to connection groups.
- Listens on the Chrome runtime message bus for commands such as:
  - `connectionRequested`: Adds a new pending connection keyed by the selector tab.
  - `getTabs`: Returns tabs excluding:
    - Non-debuggable URLs (e.g., `chrome:`, `edge:`, `devtools:` schemes).
    - Tabs already connected to other clients.
  - `connectToTab`: Converts a pending connection into an active `ConnectedTabGroup`.
    - Creates a new `ConnectedTabGroup` that manages tab grouping and RelayConnection lifecycle.
    - Moves the selected tab into a uniquely styled Playwright group for that client.
    - Removes the connect page tab to clean up UI.
  - `getConnectionStatus`: Returns current clients and connected tabs for status UI.
  - `disconnect`: Closes a connected tab group by ID.
  - `keepalive`: Used by the connect page to keep the service worker alive.
- Listens on the extension icon click to open a status page (`status.html`) listing connection statuses.
- Handles tab grouping, attaching/detaching tabs, and lifecycle events through `ConnectedTabGroup`.

### Extension UI (`ConnectApp` React Component)

- On load, parses URL parameters:
  - Checks `mcpRelayUrl` for relay WebSocket URL; enforces localhost access.
  - Reads requested `protocolVersion` and validates compatibility (supports version 2).
  - Obtains optional `token` for auto-authorization.
- Sends `connectionRequested` message to background script to start handshake.
- If token matches expected value, automatically connects; otherwise, displays list of tabs.
- Queries tabs via background messaging for user selection.
- Allows user to authorize connection by clicking "Allow & select" on a tab item.
- Presents connection status banners:
  - Warnings about exposure of browser data.
  - Errors for invalid token or protocol mismatch.
- Issues `keepalive` messages every 20 seconds to prevent MV3 background worker suspension.

### Relay Connection (`RelayConnection`)

- Manages a WebSocket connection to the relay server's extension endpoint.
- Maintains a set of attached tab IDs for which the debugger is attached.
- Forwards chrome.* API commands coming from the relay only if they belong to the allow-list:
  - `chrome.debugger.attach`
  - `chrome.debugger.detach`
  - `chrome.debugger.sendCommand`
  - `chrome.tabs.create`
  - `chrome.tabs.remove`
- Receives Chrome debugger API events and forwards them to the relay:
  - Debugger events such as `onEvent`, `onDetach`
  - Tab events such as `onCreated`, `onRemoved`
- Implements logic to automatically re-attach debugger after unexpected detach events with back-off cooldown.
- Provides methods to attach/detach tabs explicitly from the connected tab group.
- Signals relay client once initialization completes by sending `extension.initialized` event.

---

## Mapping System Names to Code Entities

```mermaid
flowchart TD
  subgraph MCP_Server
    MCP[Model Context Protocol (MCP) CLI/Server]
    CDPRelay["CDPRelayServer\n(packages/playwright-core/src/tools/mcp/cdpRelay.ts)"]
    ExtFactory["createExtensionBrowser()\n(packages/playwright-core/src/tools/mcp/extensionContextFactory.ts)"]

    MCP --> CDPRelay
    CDPRelay --> ExtFactory
  end

  subgraph Chrome_Extension
    ExtBackground["PlaywrightExtension (background.ts)\n(packages/extension/src/background.ts)"]
    ExtRelayConn["RelayConnection (relayConnection.ts)\n(packages/extension/src/relayConnection.ts)"]
    ExtUI["ConnectApp React UI (ui/connect.tsx)\n(packages/extension/src/ui/connect.tsx)"]
    ConnectedTabGroup["ConnectedTabGroup\n(packages/extension/src/connectedTabGroup.ts)"]

    ExtUI --> ExtBackground
    ExtBackground --> ConnectedTabGroup
    ExtBackground --> ExtRelayConn
    ExtRelayConn --> ConnectedTabGroup
  end

  CDPRelayServer <--> RelayConnection
```

- The Playwright MCP CLI/Server communicates with the `CDPRelayServer`.
- `createExtensionBrowser` bootstraps the browser and relay connection.
- The Chrome extension background worker `PlaywrightExtension` manages active connections.
- `RelayConnection` bridges WebSocket messages and the Chrome Debugger API.
- The `ConnectApp` React component provides the tab connection UI.
- `ConnectedTabGroup` manages tabs grouped for a specific client.

---

## Summary Table of Key Components

| Component                      | Location                                                         | Role                                                    |
|-------------------------------|------------------------------------------------------------------|---------------------------------------------------------|
| `CDPRelayServer`               | `packages/playwright-core/src/tools/mcp/cdpRelay.ts`           | WebSocket server relaying CDP between MCP and extension.|
| `createExtensionBrowser()`    | `packages/playwright-core/src/tools/mcp/extensionContextFactory.ts` | Initializes browser connection over extension relay.    |
| `PlaywrightExtension`          | `packages/extension/src/background.ts`                         | Background service worker managing tab connections.      |
| `RelayConnection`              | `packages/extension/src/relayConnection.ts`                     | Forwards CDP commands and manages Chrome debugger API.   |
| `ConnectApp React component`   | `packages/extension/src/ui/connect.tsx`                         | UI for selecting and authorizing tabs for Playwright.   |
| `ConnectedTabGroup`            | `packages/extension/src/connectedTabGroup.ts`                   | Tracks and manages tab groups connected to Playwright.  |

---

## Additional Details and Notes

- **Extension Installation Validation:** The relay and extension browser factory validate that the Playwright extension is installed in the browser profile by inspecting expected directories and Preferences files (`findPlaywrightExtensionProfile`, `isExtensionInstalledInProfile`).
- **Manifest V3:** The Chrome extension uses Manifest V3 service workers in the background, requiring keepalive pings to avoid suspension.
- **Security:** Connections may be token-protected using `PLAYWRIGHT_MCP_EXTENSION_TOKEN`. Connect page ensures the relay URL is local loopback only.
- **Protocol Versioning:** Relay supports protocol version control. The connect page checks requested version compatibility, rejecting unsupported clients.
- **Tab Grouping:** Tabs authorized for Playwright are grouped under uniquely colored and titled Chrome tab groups (e.g., "Playwright · clientName") to visually distinguish automation-controlled tabs.
- **Tests and Coverage:** The `tests/extension` directory contains extensive test scenarios validating tab connection, navigation, worker evaluation, snapshotting, and group behavior.

---

# References

- `packages/playwright-core/src/tools/mcp/cdpRelay.ts:64-146`  
- `packages/playwright-core/src/tools/mcp/extensionContextFactory.ts:29-50`  
- `packages/extension/src/background.ts:41-161`  
- `packages/extension/src/ui/connect.tsx:17-192`  
- `packages/extension/src/relayConnection.ts:61-197`  
- `packages/extension/src/connectedTabGroup.ts:72-130`  
- `packages/playwright-core/src/tools/utils/extension.ts:17-101`

---

This detailed documentation provides an in-depth understanding of Playwright's Chrome extension-based automation architecture, how it connects and manages browser tabs via the CDP relay, and enables secure and robust browser automation within Chromium-based browsers.

---

# Page: Electron, Android, and WebView2

# Electron, Android, and WebView2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/playwright-dev/webview.md](.claude/skills/playwright-dev/webview.md)
- [packages/injected/src/webview/webViewInput.ts](packages/injected/src/webview/webViewInput.ts)
- [packages/playwright-core/src/androidServerImpl.ts](packages/playwright-core/src/androidServerImpl.ts)
- [packages/playwright-core/src/server/electron/electron.ts](packages/playwright-core/src/server/electron/electron.ts)
- [packages/playwright-core/src/server/electron/loader.ts](packages/playwright-core/src/server/electron/loader.ts)
- [packages/playwright-core/src/server/webkit/DEPS.list](packages/playwright-core/src/server/webkit/DEPS.list)
- [packages/playwright-core/src/server/webkit/webview/protocol.d.ts](packages/playwright-core/src/server/webkit/webview/protocol.d.ts)
- [packages/playwright-core/src/server/webkit/webview/syncServer.ts](packages/playwright-core/src/server/webkit/webview/syncServer.ts)
- [packages/playwright-core/src/server/webkit/webview/wvBrowser.ts](packages/playwright-core/src/server/webkit/webview/wvBrowser.ts)
- [packages/playwright-core/src/server/webkit/webview/wvConnection.ts](packages/playwright-core/src/server/webkit/webview/wvConnection.ts)
- [packages/playwright-core/src/server/webkit/webview/wvExecutionContext.ts](packages/playwright-core/src/server/webkit/webview/wvExecutionContext.ts)
- [packages/playwright-core/src/server/webkit/webview/wvInput.ts](packages/playwright-core/src/server/webkit/webview/wvInput.ts)
- [packages/playwright-core/src/server/webkit/webview/wvInterceptableRequest.ts](packages/playwright-core/src/server/webkit/webview/wvInterceptableRequest.ts)
- [packages/playwright-core/src/server/webkit/webview/wvPage.ts](packages/playwright-core/src/server/webkit/webview/wvPage.ts)
- [packages/playwright-core/src/server/webkit/webview/wvProvisionalPage.ts](packages/playwright-core/src/server/webkit/webview/wvProvisionalPage.ts)
- [packages/playwright-core/src/server/webkit/webview/wvWorkers.ts](packages/playwright-core/src/server/webkit/webview/wvWorkers.ts)
- [tests/android/android.spec.ts](tests/android/android.spec.ts)
- [tests/android/androidTest.ts](tests/android/androidTest.ts)
- [tests/android/browser.spec.ts](tests/android/browser.spec.ts)
- [tests/android/device.spec.ts](tests/android/device.spec.ts)
- [tests/android/launch-server.spec.ts](tests/android/launch-server.spec.ts)
- [tests/android/webview.spec.ts](tests/android/webview.spec.ts)
- [tests/electron/electron-app-ready-event.js](tests/electron/electron-app-ready-event.js)
- [tests/electron/electron-app.js](tests/electron/electron-app.js)
- [tests/electron/electron-app.spec.ts](tests/electron/electron-app.spec.ts)
- [tests/electron/electron-print-chromium-version.js](tests/electron/electron-print-chromium-version.js)
- [tests/electron/electron-tracing.spec.ts](tests/electron/electron-tracing.spec.ts)
- [tests/electron/electron-window.spec.ts](tests/electron/electron-window.spec.ts)
- [tests/electron/electronTest.ts](tests/electron/electronTest.ts)
- [tests/electron/globalSetup.ts](tests/electron/globalSetup.ts)
- [tests/page/locator-is-visible.spec.ts](tests/page/locator-is-visible.spec.ts)
- [tests/page/page-request-fulfill.spec.ts-snapshots/mock-svg-webkit-webview.png](tests/page/page-request-fulfill.spec.ts-snapshots/mock-svg-webkit-webview.png)
- [tests/page/pageTestApi.ts](tests/page/pageTestApi.ts)
- [tests/webview/expectations/webkit-webview-page.txt](tests/webview/expectations/webkit-webview-page.txt)
- [tests/webview/webviewTest.ts](tests/webview/webviewTest.ts)
- [utils/avd_install.sh](utils/avd_install.sh)
- [utils/avd_recreate.sh](utils/avd_recreate.sh)
- [utils/avd_start.sh](utils/avd_start.sh)
- [utils/avd_stop.sh](utils/avd_stop.sh)

</details>



Playwright extends its automation capabilities beyond standard desktop browsers to support specialized environments: **Electron** applications, **Android** devices (via Chromium-based browsers and WebViews), and **WebView2** controls on Windows. These integrations leverage the Chrome DevTools Protocol (CDP) or the WebKit Inspector Protocol but require unique server-side orchestration to manage process lifecycles and device communication.

---

## Electron Integration

Playwright enables automation of Electron applications, providing control over both the Chromium-based renderer windows and the Electron main process running Node.js. This dual interaction allows users to script web pages as well as the underlying Electron API.

### Architecture and Data Flow

- **Electron launch**: Playwright launches the Electron executable as a child process with carefully curated Chromium command-line arguments that optimize debugging and automation support. These arguments are set inside the Electron loader (`loader.ts`) which also defers the Electron `ready` event until Playwright is ready, preventing races during initialization.

- **Loader script**: The `loader.ts` script manipulates the Electron command line to remove `--remote-debugging-port=0` from `process.argv` and appends essential switches from `chromiumSwitches()`. It defers the `ready` event by overriding `app.emit` to delay readiness until Playwright triggers continuation, ensuring page instrumentation hooks and auto-attach mechanics are in place before the app starts running its code.

- **ElectronApplication class**: This core server-side abstraction manages the Electron app instance lifecycle, including its Chromium-based default browser context, Node.js main process connection, and event forwarding. It listens for the creation of the main Node.js execution context (via the `Runtime.executionContextCreated` CDP event flagged as the default context) and remotely evaluates `require('electron')` to acquire a handle representing the Electron module within the main process. This handle is exposed to client code, enabling direct scripting of the Electron API (e.g., quitting the app).

- **Page management**: Renderer windows (Electron BrowserWindows) are proxied as Playwright `Page` objects via the default Chromium `BrowserContext`. Playwright listens for page events and applies custom close handling to avoid hangs during window close operations by calling Electron's `webContents.close()` directly.

### ElectronApplication Close Handling

Electron windows use a custom close handler that closes the renderer processes through Electron's API instead of the usual Chromium-based `Target.close`. This is necessary because of potential race conditions with navigation commits that can cause hangs when closing Electron targets via CDP.

### Diagram: Playwright Electron Architecture and Core Components

```mermaid
graph TD
  subgraph "Client Side"
    ClientElectron["Electron (Client API)"] -->|launch()| ElectronApplicationClient["ElectronApplication (Client)"]
  end

  subgraph "Server Side"
    ElectronServer["Electron (Server)"]
    ElectronApplicationServer["ElectronApplication (Server)"]
    ChildProcess["Electron ChildProcess"]

    ClientElectron -->|Channel Protocol| ElectronServer
    ElectronServer -->|launchProcess()| ChildProcess
    ElectronServer -->|instantiate app| ElectronApplicationServer
    ElectronApplicationServer -->|CDP Runtime.evaluate| ChildProcess

    ElectronApplicationServer --- NodeElectronHandle["_nodeElectronHandlePromise (JSHandle)"]
    ChildProcess --- Loader["loader.ts (defers 'ready' event)"]
  end
```

### Key Classes and Roles

| Class / Module             | Responsibility                                                                                                 |
|---------------------------|--------------------------------------------------------------------------------------------------------------|
| `Electron` (Server)       | Launches Electron with customized Chromium switches, manages lifecycle and connections to Electron processes |
| `ElectronApplication`     | Represents Electron app instance; manages main process communication, pages, events, and lifecycle           |
| `loader.ts`               | Injected startup script deferring Electron's `ready` event until Playwright readiness                         |

---

## Android Automation

Playwright supports automation of Chromium-based browsers and WebViews on Android devices and emulators using ADB (Android Debug Bridge) and a specialized helper driver APK.

### Implementation and Data Flow

- **Device discovery**: Playwright lists connected Android devices using `adb devices` and queries devices' properties (e.g., `getprop`) to obtain model and version information.

- **Helper driver installation**: A dedicated helper Android driver APK (`com.microsoft.playwright.androiddriver`) is installed onto the device. This driver provides functionality for advanced input simulation, WebView detection, and screenshot capture.

- **Browser launch and management**: Playwright can launch browsers on Android devices by passing appropriate command-line arguments and proxy settings to Chromium-based browsers or WebView shells.

- **Shell access**: The Android device interface exposes a shell method to execute arbitrary adb shell commands, enabling flexible device management and scripting.

- **WebSocket server mode**: Playwright can launch a WebSocket server (`launchServer`) to allow remote connections to the device automation backend, managing device reconnections and multiple client sessions.

### Diagram: Android Device Automation Flow

```mermaid
sequenceDiagram
    participant Client as Android (Playwright Client)
    participant Server as AndroidDevice (Server)
    participant ADB as ADB CLI
    participant Device as Android Device / Emulator

    Client->>Server: devices()
    Server->>ADB: run "adb devices" + "getprop" commands
    ADB->>Device: adb shell commands
    Device-->>Server: device properties, model info
    Server->>Device: install android driver APK
    Server-->>Client: AndroidDevice object (launchBrowser, shell, webViews, etc)
```

### Android Features Overview

- Launches Chromium-based browsers and WebViews with configurable args and proxy settings.
- Supports device shell command execution for advanced workflows.
- Helper driver APK supports input simulation and enhanced WebView control.
- Manages WebSocket servers for remote device automation connections.
- Supports reconnecting devices without losing session state.

---

## WebView2 (Windows) and WebKit WebView (iOS)

Playwright supports two primary WebView targets which require specialized protocol handling beyond standalone browsers:

### WebView2 (Windows)

- WebView2 is a Windows control embedding Chromium-based WebView.
- Playwright connects using the standard Chromium DevTools Protocol (CDP) endpoint exposed by the WebView2 runtime.
- The Chromium backend (`CRBrowser`) manages the connection, providing a standard Chromium `Browser` facade for automation.
  
#### Diagram: WebView2 Automation Connection

```mermaid
graph LR
  subgraph Playwright Server
    CRBrowser["CRBrowser (Chromium backend)"]
    CRConnection["CRConnection"]
    WebSocketTransport["WebSocketTransport"]
  end

  subgraph Windows Host App
    NativeApp["Native App (.exe)"]
    WebView2Runtime["WebView2 Runtime"]
    CDPEndpoint["CDP WebSocket Endpoint"]
  end

  CRBrowser --- CRConnection
  CRConnection --- WebSocketTransport
  WebSocketTransport --- CDPEndpoint
  NativeApp --> WebView2Runtime
  WebView2Runtime --- CDPEndpoint
```

### WebKit WebView Backend (iOS Simulator)

- Implements automation over the iOS Simulator’s WebKit web inspector protocol.
- Uses a specialized backend with custom session and frame management (`WVPage`, `WVBrowser`, `WVSession`).
- Handles multiple nested sessions for complex app structures.
- Supports input event handling, dialogs, console message forwarding.
- Viewport emulation and certain screenshot features are unavailable due to limitations in the iOS Web Inspector and Simulator environment.

---

# Summary

Playwright's support for non-browser targets broadens its automation reach to embedded and platform-specific environments:

- **Electron**: Launches Electron apps with tailored Chromium flags; exposes both Electron's Node.js main process and Chromium renderer processes; manages app lifecycle robustly.
- **Android**: Interfaces via ADB with real or emulated devices; installs helper drivers; supports launching browsers and WebViews with flexible args and proxies; provides shell command access and device connection management.
- **WebView2 (Windows)**: Leverages Chromium CDP connection to automate WebView2 controls embedded in native Windows apps.
- **iOS WebKit WebView**: Uses a custom dedicated backend implementing the WebKit Inspector Protocol to automate iOS Simulator WebViews, with input and dialog forwarding.

These integrations produce uniform Playwright APIs for complex use cases beyond standalone browsers.

---

**Sources:**

- `packages/playwright-core/src/server/electron/electron.ts:1-149`  
- `packages/playwright-core/src/server/electron/loader.ts:1-54`  
- `tests/electron/electron-app.spec.ts:23-112,139-143`  
- `packages/playwright-core/src/server/android/android.ts:70-190`  
- `tests/android/launch-server.spec.ts:24-153`  
- `packages/playwright-core/src/server/chromium/crBrowser.ts:29-34`  
- `packages/playwright-core/src/server/transport.ts:78-80`  
- `packages/playwright-core/src/server/webkit/webview/wvPage.ts:54-105`  
- `tests/webview/expectations/webkit-webview-page.txt:10-15`

---

# Page: Clock, Storage and Other Emulation Utilities

# Clock, Storage and Other Emulation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api-testing-js.md](docs/src/api-testing-js.md)
- [docs/src/api/class-clock.md](docs/src/api/class-clock.md)
- [docs/src/api/class-download.md](docs/src/api/class-download.md)
- [docs/src/api/class-filechooser.md](docs/src/api/class-filechooser.md)
- [docs/src/api/class-jshandle.md](docs/src/api/class-jshandle.md)
- [docs/src/api/class-playwright.md](docs/src/api/class-playwright.md)
- [docs/src/api/class-selectors.md](docs/src/api/class-selectors.md)
- [docs/src/api/class-websocketroute.md](docs/src/api/class-websocketroute.md)
- [docs/src/clock.md](docs/src/clock.md)
- [docs/src/dialogs.md](docs/src/dialogs.md)
- [docs/src/downloads.md](docs/src/downloads.md)
- [docs/src/emulation.md](docs/src/emulation.md)
- [docs/src/events.md](docs/src/events.md)
- [docs/src/extensibility.md](docs/src/extensibility.md)
- [docs/src/handles.md](docs/src/handles.md)
- [docs/src/input.md](docs/src/input.md)
- [docs/src/mock.md](docs/src/mock.md)
- [docs/src/navigations.md](docs/src/navigations.md)
- [docs/src/network.md](docs/src/network.md)
- [docs/src/pages.md](docs/src/pages.md)
- [docs/src/test-parallel-js.md](docs/src/test-parallel-js.md)
- [eslint.config.mjs](eslint.config.mjs)
- [packages/injected/src/bindingsController.ts](packages/injected/src/bindingsController.ts)
- [packages/injected/src/clock.ts](packages/injected/src/clock.ts)
- [packages/injected/src/storageScript.ts](packages/injected/src/storageScript.ts)
- [packages/injected/src/utilityScript.ts](packages/injected/src/utilityScript.ts)
- [packages/isomorphic/utilityScriptSerializers.ts](packages/isomorphic/utilityScriptSerializers.ts)
- [packages/playwright-core/src/client/clock.ts](packages/playwright-core/src/client/clock.ts)
- [packages/playwright-core/src/client/errors.ts](packages/playwright-core/src/client/errors.ts)
- [packages/playwright-core/src/client/jsHandle.ts](packages/playwright-core/src/client/jsHandle.ts)
- [packages/playwright-core/src/server/clock.ts](packages/playwright-core/src/server/clock.ts)
- [packages/playwright-core/src/server/errors.ts](packages/playwright-core/src/server/errors.ts)
- [packages/protocol/spec/serialized.yml](packages/protocol/spec/serialized.yml)
- [packages/protocol/src/serializers.ts](packages/protocol/src/serializers.ts)
- [packages/protocol/src/structs.d.ts](packages/protocol/src/structs.d.ts)
- [tests/library/browsercontext-storage-state.spec.ts](tests/library/browsercontext-storage-state.spec.ts)
- [tests/library/page-clock.spec.ts](tests/library/page-clock.spec.ts)
- [tests/library/unit/clock.spec.ts](tests/library/unit/clock.spec.ts)
- [tests/page/page-check.spec.ts](tests/page/page-check.spec.ts)
- [tests/playwright-test/test-locks.spec.ts](tests/playwright-test/test-locks.spec.ts)
- [utils/doclint/cli.js](utils/doclint/cli.js)

</details>



This section documents the auxiliary emulation mechanisms within Playwright that assist in simulating time-dependent behaviors, managing browser storage (localStorage, sessionStorage, cookies), locale and timezone emulation, as well as verifying platform capabilities using Modernizr. These utilities extend Playwright's core browser automation facilities to enable precise control and inspection of the browser environment in a manner critical for complex testing scenarios.

---

## 1. Clock Emulation API

### Purpose

Clock emulation allows tests to manipulate and control the perceived time within the browser context. This includes setting fixed times, fast forwarding, pausing, resuming, and running timers programmatically to simulate time-dependent behaviors without waiting in real time.

### Architecture and Implementation

- The core class **`Clock`** is instantiated per `BrowserContext`, meaning the clock manipulations affect all pages and iframes within the same context.

- To implement clock control, Playwright injects a JavaScript initialization script into every frame in the browser context. This script defines global objects and monkeypatches native timing APIs such as:
  - `Date`, `Temporal.Now`
  - `setTimeout`, `clearTimeout`, `setInterval`, `clearInterval`
  - Animation frame callbacks (`requestAnimationFrame` and `cancelAnimationFrame`)
  - Idle callbacks (`requestIdleCallback` and `cancelIdleCallback`)
  - `performance` object
  - The timestamp of any event (`Event.timeStamp`)

- The injected clock controller script is sourced from the internal `clockSource` module ([packages/playwright-core/src/generated/clockSource.ts]) and is injected lazily the first time a Clock operation is invoked.

- Key methods exposed by `Clock` include:
  - `install(time?)`: Installs the fake clock initialized at a given time or current system time.
  - `setFixedTime(time)`: Freezes `Date.now()` and `new Date()` at a fixed timestamp.
  - `fastForward(ticks)`: Advances clock forward by a number of milliseconds or time string (like `'30:00'` for 30 minutes).
  - `pauseAt(ticks)`: Advances and then pauses time at a given timestamp.
  - `resume()`: Resumes normal clock progression.
  - `runFor(ticks)`: Runs timers for a specified duration, firing all callbacks.
  - `setSystemTime(time)`: Sets the clock time to the given system time.
  - `uninstall()`: Removes the fake clock scripts to restore native clock behavior.

- All these operations are executed by sending scripted commands to each frame in the browsing context.

- Playwright provides comprehensive type-safe bindings and usage patterns across JavaScript, Python, Java, and C#, enabling consistent time emulation across supported languages.

### Data Flow for Clock Emulation

```mermaid
flowchart TB
  BrowserContext["BrowserContext"] --> Clock["Clock instance"]
  Clock --> InjectInitScript["Add Initialization Script to Frames"]
  InjectInitScript --> Frame["Frame Execution Context"]
  Frame --> ClockControllerJS["Injected global __pwClock controller"]
  ClockControllerJS -->|Monkeypatches| NativeTimers["Native Timing API"]
  Clock -->|Control Methods| ClockControllerJS
```

### Notes

- The clock installation must occur before any other clock-based method calls to avoid conflicts.

- The clock overrides guarantee synchronized behavior across all pages and iframes in the same context to prevent timing inconsistencies.

- Human-readable time strings are accepted and parsed for convenience.

### References

- Core `Clock` class implementation: [packages/playwright-core/src/server/clock.ts:24-112]()
- Clock API documentation: [docs/src/clock.md:1-163]()
- Clock class API: [docs/src/api/class-clock.md:1-223]()

---

## 2. Storage Emulation: LocalStorage, SessionStorage, IndexedDB, and Cookies

### StorageState API

Playwright exposes APIs on `BrowserContext` for capturing (`storageState()`) and restoring (`setStorageState()`) the entire storage state of a browser context. This includes:

- Cookies: All HTTP cookies, including session cookies, httpOnly flags, secure flags, and SameSite attributes.
- LocalStorage: Key-value pairs scoped by origin.
- IndexedDB: IndexedDB databases, stores, and records.

This enables tests to snapshot and restore user state consistently.

### Implementation Details

- **LocalStorage and SessionStorage**:
  - When capturing storage, Playwright collects the `localStorage` key-value pairs from each origin.
  - When restoring, Playwright injects an initialization script that writes the stored pairs into the correct origin's `localStorage`.

- **IndexedDB**:
  - IndexedDB databases and their stores' records are serialized to a structured JSON-like format.
  - Restoration involves an injected script that programmatically recreates the IndexedDB schema and records.

- **Cookies**:
  - Playwright uses the `BrowserContext` network layer to add, get, and clear cookies.
  - Supports cookie expiry, httpOnly, secure attributes, and domain/path scoping.
  - Special handling exists for cookies with very long expiry (>400 days), to abide by browser caps.

- **Cross-Origin Concerns**:
  - Storage is saved and restored per-origin, ensuring domain isolation and consistency.
  - Invalid or malformed URLs in storage raise descriptive errors during context creation.

- The storage state can optionally be saved to and loaded from JSON files, supporting persistent storage snapshots for recovery or sharing.

### Data Flow for Storage State Capturing and Loading

```mermaid
flowchart TB
  Context["BrowserContext"] --> Pages["All Pages in Context"]
  Pages --> EvaluateStorage["Evaluate localStorage/sessionStorage/IndexedDB"]
  EvaluateStorage --> Serialize["Serialize Storage Data"]
  Serialize --> StorageState["StorageState"]
  StorageState --> SaveToFile["Write to JSON file (optional)"]

  RestoreStorageState["Restore StorageState"] --> InjectScript["Inject Script into Context"]
  InjectScript --> Pages
  Pages --> ApplyStorage["Apply localStorage & IndexedDB & Cookies"]
```

### Cookies Emulation

- The `BrowserContext` exposes methods to:
  - `addCookies()`: Add cookies programmatically.
  - `clearCookies()`: Clear all cookies.
  - `cookies()`: Retrieve current cookies.
- Test files verify correct behavior for session cookies, expiration, domain/path restrictions, and secure/httpOnly flags.
- Also support for adding cookies with empty values and multiple cookies across different URLs in isolation between contexts.

### References and Tests

- Storage state tests (localStorage, cookies, IndexedDB): [tests/library/browsercontext-storage-state.spec.ts:24-192]()
- Cookie handling tests: [tests/library/browsercontext-cookies.spec.ts:20-198]()
- Cookie addition tests: [tests/library/browsercontext-add-cookies.spec.ts:22-181]()
- Storage script injection and utility: [packages/injected/src/storageScript.ts]()

---

## 3. Locale and Timezone Emulation (Brief Overview)

While the detailed code is not shown here, Playwright supports locale and timezone configuration as part of browser context options, enabling tests to simulate various regional settings and timezone offsets. This impacts how dates, times, and data formats are rendered inside pages.

---

## 4. Modernizr-based Capability Verification

### Purpose

Playwright employs Modernizr test pages and scripts to verify features and capabilities exposed by different browser engines and platforms. This helps to:

- Confirm the presence or absence of Web APIs and CSS features.
- Validate expected browser behavior across platforms (e.g., Safari Desktop, Mobile Safari).
- Ensure consistency of emulation parameters in device descriptors.

### Tests

- The [modernizr.spec.ts] test loads a specialized Modernizr test page (`/modernizr/index.html`) and compares the collected feature report on various platforms and configurations.
- The test selectively disables or adjusts expected flags depending on platform, browser versions, or known quirks (e.g., Linux, Windows, WebKit frozen builds).
- This verification is an essential integration test validating that Playwright emulation matches the real browser feature set.

### Data Flow for Modernizr Feature Verification

```mermaid
sequenceDiagram
  participant TestRunner
  participant BrowserContext
  participant Page
  participant ModernizrPage

  TestRunner->>BrowserContext: create new context with emulation settings
  BrowserContext->>Page: open new page
  Page->>ModernizrPage: navigate to /modernizr/index.html
  Page->>ModernizrPage: evaluate window.report (feature set)
  Page--)TestRunner: return actual features
  TestRunner->>FileSystem: read expected features from JSON
  TestRunner->>TestRunner: compare actual vs expected, apply platform overrides
  alt match
    TestRunner->>TestRunner: test passes
  else mismatch
    TestRunner->>TestRunner: test fails
  end
```

### References

- Modernizr feature tests: [tests/library/modernizr.spec.ts:23-157]()

---

## Summary Diagram: Clock and Storage Emulation Architecture in Playwright

```mermaid
graph TD
  subgraph BrowserContextLayer
    BrowserContext["BrowserContext"]
  end

  subgraph ClockEmulation
    Clock["Clock"]
    ClockInitScript["Injected Clock Init Script (__pwClock)"]
  end

  subgraph StorageEmulation
    StorageStateAPI["StorageState API (localStorage, IndexedDB, Cookies)"]
    StorageInitScript["Injected Storage Scripts"]
  end

  subgraph TestRunner
    Tests["Test Suite (browsercontext-storage-state.spec.ts, page-clock.spec.ts, modernizr.spec.ts)"]
  end

  Tests -->|uses| BrowserContext
  BrowserContext --> Clock
  BrowserContext --> StorageStateAPI
  Clock --> ClockInitScript
  StorageStateAPI --> StorageInitScript
  ClockInitScript --> BrowserContext
  StorageInitScript --> BrowserContext
```

---

## Detailed Reference to Code Entities

| Natural Language Component                     | Code Class/Function/File                                                        |
|-----------------------------------------------|--------------------------------------------------------------------------------|
| Clock controller managing virtual time        | `Clock` class ([packages/playwright-core/src/server/clock.ts:24-112])          |
| Injected Clock script source                   | `rawClockSource` imported in `clock.ts` ([packages/playwright-core/src/generated/clockSource.ts]) |
| Clock installation & control methods           | `Clock.install()`, `.fastForward()`, `.pauseAt()`, etc. ([clock.ts:37-93])       |
| StorageState management (capture & restoration) | `BrowserContext.storageState()`, `BrowserContext.setStorageState()` ([tests/library/browsercontext-storage-state.spec.ts]) |
| Cookie management APIs                         | `context.addCookies()`, `context.cookies()` ([tests/library/browsercontext-cookies.spec.ts]) |
| Modernizr feature verification tests          | `modernizr.spec.ts` test ([tests/library/modernizr.spec.ts])                    |

---

## Summary

The clock, storage, and auxiliary emulation utilities in Playwright form a powerful set of tools to ensure controlled, precise, and verifiable browser behavior during testing. The Clock API allows deterministic control over time, crucial for testing timeout and animation scenarios. Storage scripts enable snapshot and restoration of complex browser storage mechanisms to simulate user sessions accurately. Combined with Modernizr-based capability verification, these subsystems guarantee that Playwright tests run with fidelity to real browser platform features.

---

### Sources

- [packages/playwright-core/src/server/clock.ts:1-155]()
- [docs/src/clock.md:1-163]()
- [docs/src/api/class-clock.md:1-223]()
- [tests/library/browsercontext-storage-state.spec.ts:24-192]()
- [tests/library/browsercontext-cookies.spec.ts:20-198]()
- [tests/library/browsercontext-add-cookies.spec.ts:22-181]()
- [tests/library/modernizr.spec.ts:23-157]()

---

# Page: Contributing to Playwright

# Contributing to Playwright

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/html-reporter/playwright.config.ts](packages/html-reporter/playwright.config.ts)
- [packages/html-reporter/src/DEPS.list](packages/html-reporter/src/DEPS.list)
- [packages/html-reporter/src/headerView.story.tsx](packages/html-reporter/src/headerView.story.tsx)
- [packages/html-reporter/src/sampleReport.ts](packages/html-reporter/src/sampleReport.ts)
- [packages/html-reporter/src/testCaseView.story.tsx](packages/html-reporter/src/testCaseView.story.tsx)
- [packages/html-reporter/src/testFileView.spec.ts](packages/html-reporter/src/testFileView.spec.ts)
- [packages/html-reporter/src/testFileView.story.tsx](packages/html-reporter/src/testFileView.story.tsx)
- [packages/recorder/src/index.tsx](packages/recorder/src/index.tsx)
- [packages/trace-viewer/src/ui/consoleTab.css](packages/trace-viewer/src/ui/consoleTab.css)
- [packages/trace-viewer/src/ui/consoleTab.tsx](packages/trace-viewer/src/ui/consoleTab.tsx)
- [packages/web/playwright.config.ts](packages/web/playwright.config.ts)
- [packages/web/src/third_party/vscode/codicon.css](packages/web/src/third_party/vscode/codicon.css)
- [packages/web/src/third_party/vscode/codicon.ttf](packages/web/src/third_party/vscode/codicon.ttf)
- [tests/page/page-evaluate-callback.spec.ts](tests/page/page-evaluate-callback.spec.ts)
- [tests/page/page-evaluate.spec.ts](tests/page/page-evaluate.spec.ts)
- [tests/playwright-test/list-mode.spec.ts](tests/playwright-test/list-mode.spec.ts)
- [tests/playwright-test/snapshot-path-template.spec.ts](tests/playwright-test/snapshot-path-template.spec.ts)
- [tests/playwright-test/test-server.spec.ts](tests/playwright-test/test-server.spec.ts)
- [tests/playwright-test/ui-mode-test-output.spec.ts](tests/playwright-test/ui-mode-test-output.spec.ts)
- [tests/playwright-test/ui-mode-test-source.spec.ts](tests/playwright-test/ui-mode-test-source.spec.ts)
- [tsconfig.json](tsconfig.json)
- [utils/build/build.js](utils/build/build.js)
- [utils/check_deps.js](utils/check_deps.js)

</details>



This page provides a high-level guide for developers contributing to the Playwright codebase. It covers the essential workflows for extending the framework's capabilities, from adding public APIs to implementing developer tools and managing the build system.

Playwright is a monorepo containing multiple packages, including `playwright-core`, `playwright`, and `@playwright/test`. The development workflow often involves synchronized changes across documentation, protocol definitions, client and server implementations, and testing.

---

## Adding APIs and Protocol Changes

To add a new feature or modify an existing one in Playwright, contributors start by defining the public API and updating the internal communication protocol.

Playwright uses a Channel protocol architecture where client-side API objects (such as `Page`) communicate with server-side Dispatchers over a message protocol described in the `playwright.yml` specification ([packages/protocol/spec/playwright.yml:1-20]()). The common development steps include:

1. **Document the API**: Author or modify the API interfaces in Markdown files under `docs/src/api/`. These Markdown files serve as the authoritative API spec and drive code and docs generation.

2. **Define Protocol Messages**: Update the `playwright.yml` file to describe new protocol commands, events, and types. The `generate_channels.js` script processes this spec to generate TypeScript channel type definitions and runtime validators ([utils/generate_channels.js:141-163]()).

3. **Implement Client and Server**: Add the client-side channel owners that mirror the API objects and forward calls through channels, along with server-side Dispatchers that implement the command handling logic.

4. **Generate Types**: Run the auto-generation scripts to produce `types.d.ts` that define the public TypeScript API surface based on the docs ([utils/generate_types/index.js:80-121]()).

5. **Tests and DocLint**: Create tests verifying functionality and run doclint tools to validate the API documentation and protocol correctness.

For detailed, step-by-step instructions, see the child page [Adding APIs and Protocol Changes](#9.1).

### Diagram: API Definition Pipeline to Code Entities

```mermaid
graph TD
    DOC["docs/src/api/class-page.md"] -- "Parsed by" --> PARSER["ApiParser"]
    SPEC["playwright.yml"] -- "Processed by" --> GENC["generate_channels.js"]
    PARSER -- "Metadata" --> TYPES["TypesGenerator"]
    GENC -- "Generates" --> CHANS["channels.d.ts"]
    GENC -- "Generates" --> VAL["validator.ts"]
    TYPES -- "Produces" --> DT["playwright-core/types/types.d.ts"]
    
    subgraph "Natural Language & Spec Space"
    DOC
    SPEC
    end
    
    subgraph "Code Entity Space"
    PARSER["utils/doclint/api_parser.js"]
    TYPES["utils/generate_types/index.js"]
    GENC["utils/generate_channels.js"]
    VAL["packages/playwright-core/src/server/common/validator.ts"]
    end
```

---

## Adding MCP Tools and CLI Commands

Playwright's Model Context Protocol (MCP) server facilitates AI-driven browser automation agents and CLI tooling. Contributors can extend the MCP ecosystem by adding new tools or CLI commands.

- **MCP Tools**: Created via `defineTool` or `defineTabTool`, these tools implement structured browser automation capabilities exposed through strongly typed request and response schemas. They cover operations like element clicking, navigation, input simulation, and network mocking.

- **CLI Commands**: Declared using `declareCommand`, these provide user-facing command-line functionality that maps internally to MCP tools. Commands support argument parsing, categorization, and parameter conversion.

- **AI Agent Scaffolding**: Playwright supports advanced AI agents (e.g., Claude, Copilot) by generating agent skills and configurations from Markdown specifications (`SKILL.md` files). The `generateAgents.ts` script coordinates this generation process ([packages/playwright-core/src/server/debugger.ts:59-85]()).

See the dedicated page [Adding MCP Tools and CLI Commands](#9.2) for a comprehensive guide.

### Diagram: AI Agent Generation Flow

```mermaid
graph LR
    subgraph "Spec Space"
    MD["Agent .md Specs"]
    end
    
    subgraph "Generator Space"
    GEN["generateAgents.ts"]
    CLAUDE["ClaudeGenerator"]
    COPILOT["CopilotGenerator"]
    end
    
    MD -- "Parsed" --> GEN
    GEN -- "Invokes" --> CLAUDE
    GEN -- "Invokes" --> COPILOT
    
    CLAUDE -- "Writes" --> CLAUDE_SKILLS[".claude/skills/"]
```

---

## Build System and Tooling

Playwright’s monorepo uses a sophisticated build setup mixing `esbuild` and `Vite` for compiling TypeScript, bundling frontend assets, and generating code from protocol definitions and API docs.

Key components include:

- **build.js**: The main build orchestration script that runs concurrent build steps with watch mode support for incremental development ([utils/build/build.js:152-193]()).

- **Vite Configurations**: Used for frontend-focused packages like Trace Viewer and Recorder UI, supporting multiple entry points and complex outputs ([packages/trace-viewer/vite.config.ts:25-63]()).

- **Code Generation Tools**: Scripts such as `generate_channels.js` parse the protocol spec into channel typings and runtime validators, while `generate_types` produces TypeScript API declarations based on the documented API.

- **DocLint**: Validates the API docs for correctness and consistency, including browser version tags and contract annotations.

- **Dependency Enforcement**: The `check_deps.js` script ensures package dependencies are declared correctly, imports obey workspace boundaries, and no unauthorized usage occurs ([utils/check_deps.js:43-133]()).

A detailed overview is available in the child page [Build System and Tooling](#9.3).

### Build Workflow Summary Table

| Tool                 | Purpose                                          | Location                                        |
|----------------------|-------------------------------------------------|------------------------------------------------|
| build.js             | Coordinates concurrent builds & watch mode       | [utils/build/build.js:19-193]()                  |
| generate_channels.js | Parses `playwright.yml`, generates typings       | [utils/generate_channels.js:1-25]()              |
| generate_types       | Generates TypeScript API declaration files       | [utils/generate_types/index.js:80-121]()         |
| Vite Config          | Bundles frontend UI packages (trace-viewer, etc) | [packages/trace-viewer/vite.config.ts:25-63]()   |

---

## Test Suite Organization

The Playwright test suite is organized into subdirectories focusing on different components and platforms:

- **tests/page, tests/library**: Core API tests for pages and libraries.
- **tests/playwright-test**: Tests validating the Playwright test runner itself.
- **tests/mcp**: Tests for the MCP protocol server, CLI commands, and tools.
- **tests/installation, tests/electron, tests/android, tests/bidi, tests/webview, tests/image_tools**: Specialized tests for platform integrations and features.

Common fixtures and utilities reside in `tests/config`, providing a shared local HTTP server, snapshot expectation support, and testing helpers.

Tests can be run selectively or in groups, with support for snapshotting, parallelism, and sharding. For detailed test guidelines, see [Test Suite Organization](#9.4).

---

## Examples Directory

The `examples/` directory at the repository root offers runnable sample projects that demonstrate practical usage scenarios of Playwright APIs and integrations. Contributors are encouraged to refer to and augment these as they develop new features.

---

## Additional Contributor Resources

- The `.claude/skills/playwright-dev` directory contains local skills helpful for AI agent development and Playwright feature exploration.

- The Playwright CLI and MCP tools provide interactive and programmatic interfaces to exercise Playwright's core and extended capabilities.

- Running `playwright-cli install --skills` installs command skills enabling AI coding agents to operate Playwright commands ([docs/src/getting-started-cli.md:1-197]()).

---

# Summary Diagram: Contribution Workflow Landscape

```mermaid
graph LR
    API_DOC["API Docs (docs/src/api/)"]
    PROTOCOL["Protocol Spec (playwright.yml)"]
    CHANNELS_GEN["generate_channels.js"]
    TYPES_GEN["generate_types/index.js"]
    CLIENT_IMPL["Client ChannelOwners"]
    SERVER_IMPL["Server Dispatchers"]
    TESTS["Test Suites"]

    CLI_DEF["declareCommand (CLI commands)"]
    MCP_DEF["defineTool / defineTabTool (MCP tools)"]
    AI_SPEC["Agent .md Specs"]
    AGENT_GEN["generateAgents.ts"]
    CLAUDE_SKILLS[".claude/skills/"]

    BUILD_SYS["build.js, Vite configs"]
    DEP_CHECK["check_deps.js, doclint"]

    API_DOC --> TYPES_GEN
    PROTOCOL --> CHANNELS_GEN
    CHANNELS_GEN --> CLIENT_IMPL & SERVER_IMPL
    TYPES_GEN --> CLIENT_IMPL
    CLIENT_IMPL & SERVER_IMPL --> TESTS
    CLI_DEF & MCP_DEF --> TESTS
    AI_SPEC --> AGENT_GEN --> CLAUDE_SKILLS
    BUILD_SYS --> DEP_CHECK
```

---

For in-depth procedural instructions and guidance, please consult these child pages:

- [Adding APIs and Protocol Changes](#9.1)  
- [Adding MCP Tools and CLI Commands](#9.2)  
- [Build System and Tooling](#9.3)  
- [Test Suite Organization](#9.4)  

---

Sources:  
[utils/build/build.js:19-193](),  
[utils/generate_channels.js:141-163](),  
[utils/generate_types/index.js:80-121](),  
[packages/playwright-core/src/tools/cli-daemon/commands.ts:1-194](),  
[packages/playwright-core/src/server/debugger.ts:59-85](),  
[utils/check_deps.js:43-133](),  
[docs/src/getting-started-cli.md:1-197](),  
[packages/playwright-core/src/tools/skills/playwright-cli/SKILL.md:1-214](),  
[packages/trace-viewer/vite.config.ts:25-63](),  
[utils/doclint/api_parser.js:29-64]()

---

# Page: Adding APIs and Protocol Changes

# Adding APIs and Protocol Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api/class-route.md](docs/src/api/class-route.md)
- [docs/src/api/class-webmcp.md](docs/src/api/class-webmcp.md)
- [packages/isomorphic/protocolMetainfo.ts](packages/isomorphic/protocolMetainfo.ts)
- [packages/playwright-core/src/client/channels.d.ts](packages/playwright-core/src/client/channels.d.ts)
- [packages/playwright-core/src/client/webmcp.ts](packages/playwright-core/src/client/webmcp.ts)
- [packages/playwright-core/src/server/channels.d.ts](packages/playwright-core/src/server/channels.d.ts)
- [packages/playwright-core/src/server/webmcp.ts](packages/playwright-core/src/server/webmcp.ts)
- [packages/playwright-core/types/structs.d.ts](packages/playwright-core/types/structs.d.ts)
- [packages/protocol/spec/browserContext.yml](packages/protocol/spec/browserContext.yml)
- [packages/protocol/spec/frame.yml](packages/protocol/spec/frame.yml)
- [packages/protocol/spec/page.yml](packages/protocol/spec/page.yml)
- [packages/protocol/src/validator.ts](packages/protocol/src/validator.ts)
- [tests/library/browsertype-launch.spec.ts](tests/library/browsertype-launch.spec.ts)
- [tests/page/frame-goto.spec.ts](tests/page/frame-goto.spec.ts)
- [tests/page/page-goto.spec.ts](tests/page/page-goto.spec.ts)
- [tests/page/page-request-fulfill.spec.ts](tests/page/page-request-fulfill.spec.ts)
- [tests/page/page-request-intercept.spec.ts](tests/page/page-request-intercept.spec.ts)
- [tests/page/page-wait-for-navigation.spec.ts](tests/page/page-wait-for-navigation.spec.ts)
- [tests/page/page-wait-for-url.spec.ts](tests/page/page-wait-for-url.spec.ts)
- [utils/doclint/api_parser.js](utils/doclint/api_parser.js)
- [utils/doclint/documentation.js](utils/doclint/documentation.js)
- [utils/doclint/dotnetXmlDocumentation.js](utils/doclint/dotnetXmlDocumentation.js)
- [utils/doclint/generateDotnetApi.js](utils/doclint/generateDotnetApi.js)
- [utils/generate_types/index.js](utils/generate_types/index.js)
- [utils/generate_types/overrides.d.ts](utils/generate_types/overrides.d.ts)
- [utils/generate_types/test/test.ts](utils/generate_types/test/test.ts)
- [utils/markdown.js](utils/markdown.js)

</details>



This page provides a technical guide for contributors adding or modifying public Playwright APIs. Because Playwright operates across a client-server boundary (even when used locally), adding or changing an API involves updating the documentation, the internal RPC protocol, the client-side channel proxies, the server-side dispatchers, and writing thorough tests. This guide covers the full step-by-step pipeline, including the automated generation of TypeScript types and protocol validation code, as well as documentation linting.

---

## Overview of the API Pipeline

Playwright follows a documentation-first approach: all public APIs start as Markdown documentation which serves as the authoritative source driving code generation and validation.

The following schematic depicts the main pipeline stages:

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space (Docs)"]
        DOC["docs/src/api/*.md (e.g. class-route.md)"]
        PARSER["utils/doclint/api_parser.js"]
        MD["utils/markdown.js"]
    end

    subgraph TypeSpace ["Type Space (Generated)"]
        TYPES["utils/generate_types/index.js\n→ types.d.ts"]
        CHANNELS["utils/generate_channels.js\n→ channels.d.ts"]
        VALIDATOR["utils/generate_channels.js\n→ validator.ts"]
        OVERRIDES["utils/generate_types/overrides.d.ts"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (Implementation)"]
        CLIENT["packages/playwright-core/src/client/*.ts\n(e.g. channelOwner.ts)"]
        OWNER["ChannelOwner classes"]
        CONN["Connection in client/connection.ts"]
        DISPATCHER["dispatchers in server/dispatchers"]
        SERVER["Server classes in packages/playwright-core/src/server/"]
    end

    DOC -->|Parsed by| PARSER
    PARSER -->|Uses| MD
    PARSER -->|Produces| TYPES
    TYPES -->|Uses| OVERRIDES
    TYPES -->|Generates| CHANNELS
    CHANNELS -->|Generates| VALIDATOR
    VALIDATOR -->|Used by| OWNER
    CLIENT -->|Extends| OWNER
    CONN -->|Registers owner factories| OWNER
    OWNER -->|Validated by| VALIDATOR
    VALIDATOR -->|Used in| DISPATCHER
    DISPATCHER -->|Implements RPC| SERVER
```

This pipeline ensures strong consistency of APIs across documentation, client typings, protocol messages, and server implementations.

Sources:  
[utils/doclint/api_parser.js:29-141](), [utils/generate_types/index.js:31-144](), [utils/generate_types/overrides.d.ts:1-85](), [utils/generate_channels.js:23-82](), [packages/playwright-core/src/client/channelOwner.ts:157-187](), [packages/playwright-core/src/client/connection.ts:73-90](), [packages/playwright-core/src/server/debugger.ts:59-85]()

---

## Step 1: Defining the Public API Documentation

### Location and Format

All new or modified public APIs must be defined first in Markdown files located under:

```
docs/src/api/
```

For example, the `Route` class API is documented in `class-route.md`.

API elements are documented using specific Markdown header conventions:

- Classes: `# class: ClassName`
- Methods: `method: ClassName.methodName`
- Async Methods: `async method: ClassName.methodName`
- Events: `event: ClassName.eventName`

Each API entry includes metadata such as version (`since`), descriptions, parameters, return types, and examples.

### Parsing

The `utils/doclint/api_parser.js` module parses these Markdown files by:

- Reading all `.md` files in `docs/src/api/` except `params.md` (which holds reusable parameters),
- Parsing to AST via `utils/markdown.js`,
- Extracting classes, members (methods/events), their signatures, and metadata into structured `Documentation` objects,
- Handling inherited documentation, versioning, and deprecations,
- Supporting language-specific type overrides.

This parsed model is the source of truth for the rest of the tooling.

### Conventions

- Return types and parameter types must be clearly specified.
- Methods may be marked `async` to indicate promises.
- Language-specific aliasing and overrides are maintained separately in `utils/generate_types/overrides.d.ts`.
- Internal-only APIs can be marked to exclude from generated docs and types.

Sources:  
[utils/doclint/api_parser.js:34-141](), [utils/doclint/documentation.js:75-85](), [utils/generate_types/overrides.d.ts:1-85]()

---

## Step 2: Updating the Protocol (protocol.yml)

Playwright uses a precise RPC protocol to communicate between client and server. This protocol is defined declaratively in:

```
packages/protocol/src/protocol.yml
```

This YAML file defines:

- Channels (roughly corresponding to classes) — e.g., `BrowserContext`, `Page`, etc.
- Methods with parameters and return types.
- Events and initial state (initializer objects).
- Types for complex structures, arrays, enums, and primitives.

### Modifying protocol.yml

When adding or modifying an API:

- Add or update the appropriate channel with methods or events,
- Specify parameters precisely, including nested structures,
- Mark internal or experimental methods accordingly.

### Autogeneration of Protocol Artifacts

After changes to `protocol.yml`, regenerate supporting files by running:

```bash
node utils/generate_channels.js
```

This generates:

- `packages/protocol/src/channels.d.ts` — Typescript formal channel interfaces for client and server,
- `packages/playwright-core/src/protocol/validator.ts` — Runtime validators for method arguments, ensuring type safety during IPC,
- `packages/isomorphic/protocolMetainfo.ts` — Metadata on API uniqueness flags (auto-wait, pause, etc).

These generated files are crucial for consistent client-server interaction.

Sources:  
[utils/generate_channels.js:23-82](), [utils/generate_channels.js:130-163]()

---

## Step 3: Client-Side ChannelOwner Implementation

On the client side, each public API class is implemented as a subclass of `ChannelOwner` which acts as a proxy to the remote server object.

### ChannelOwner Class

- Wraps a `_channel` connecting to the server-side object,
- Provides methods that send RPC calls through `_channel`,
- Supports event subscription and automatic subscription management based on active event listeners,
- Validates outgoing parameters using generated validators.

### Connection Management

- The `Connection` maintains mapping from channel types to `ChannelOwner` subclasses,
- On receiving new server-side objects via channel messages, `Connection` creates the appropriate `ChannelOwner` instance [packages/playwright-core/src/client/connection.ts:73-90]().

### API Call Instrumentation

- Calls on the `_channel` are wrapped in `_wrapApiCall` to support debugging, hooks, and logging [packages/playwright-core/src/client/channelOwner.ts:165-179]().

### Implementation Pattern

- Implement methods in the client-side `ChannelOwner` subclass by forwarding calls to `_channel.methodName(params)`,
- Use generated types for method signatures,
- Implement event forwarding as necessary.

Sources:  
[packages/playwright-core/src/client/channelOwner.ts:34-66](), [packages/playwright-core/src/client/connection.ts:73-90](), [packages/playwright-core/src/client/clientInstrumentation.ts:32-47]()

---

## Step 4: Server-Side Dispatcher Implementation

On the server, the `Dispatcher` classes receive RPC calls from the client and map them to internal Playwright server instances.

### Dispatcher Classes

- Each channel has a corresponding dispatcher implementing protocol methods in:

```
packages/playwright-core/src/server/dispatchers/
```

- Dispatchers perform:

  - Parameter validation using runtime validators from `validator.ts`,
  - Calls to internal logic objects,
  - Sending events back to client.

### Validation on Server

- Validation catches invalid RPC calls early,
- Dispatchers reject malformed messages before any processing.

### Debugger Integration

- Some dispatchers like `Debugger` utilize API call hooks to implement breakpoint handling and tracing [packages/playwright-core/src/server/debugger.ts:120-167]().

---

## RPC Request Lifecycle Diagram

```mermaid
sequenceDiagram
    participant Client as Client (src/client/)
    participant Owner as ChannelOwner
    participant Validator as Validator (validator.ts)
    participant Conn as Connection
    participant Dispatcher as Dispatcher (dispatcher.ts)
    participant Server as Server (src/server/)

    Client->>Owner: Call API method on `_channel`
    Owner->>Validator: Validate parameters
    Validator-->>Owner: Validation success/failure
    Owner->>Conn: Send RPC message
    Conn->>Dispatcher: Dispatch RPC message
    Dispatcher->>Server: Invoke internal server object method
    Server-->>Dispatcher: Return result
    Dispatcher-->>Client: Send response
```

Sources:  
[packages/playwright-core/src/client/channelOwner.ts:157-187](),  
[packages/playwright-core/src/client/connection.ts:73-90](),  
[packages/playwright-core/src/server/debugger.ts:59-85]()

---

## Step 5: Testing and Type Validation

### TypeScript Types Generation

- The `TypesGenerator` class in `utils/generate_types/index.js` converts parsed documentation into strict TypeScript declaration files (`types.d.ts`) that power editor autocompletion and bind method signatures [utils/generate_types/index.js:31-144]().
- This includes injecting async disposal symbols to support `Symbol.asyncDispose`,
- It supports ignoring internal or undesired classes/methods via filters and overrides in `overrides.d.ts`.

### Cross-language Documentation

- Documentation is rendered for multiple languages (JS, Python, Java, C#) using syntactic helpers and link rewriting [utils/doclint/linkUtils.js](),
- The doclint suite verifies markdown structure and consistency.

### Automated Tests

- New or changed APIs must have corresponding tests in the `tests/` directory,
- Use fixtures and utilities to mock servers, intercept network requests, and validate end-to-end flows,
- Example tests: `tests/page/page-request-fulfill.spec.ts` showcases request fulfilling API tests,
- Type assertion tests for generated typings are found under `utils/generate_types/test/test.ts` [utils/generate_types/test/test.ts:19-24]().

Sources:  
[utils/generate_types/index.js:31-144](),  
[utils/generate_types/overrides.d.ts:1-85](),  
[utils/generate_types/test/test.ts:1-24](),  
[tests/page/page-request-fulfill.spec.ts:1-121]().

---

# Summary

**Adding or changing Playwright’s public API involves the following steps:**

1. **Define or modify the API in Markdown documentation** under `docs/src/api/` following strict syntax and typing conventions.
2. **Update the RPC protocol in** `packages/protocol/src/protocol.yml` with new or modified channels, methods, and events.
3. **Regenerate protocol code** (`channels.d.ts`, `validator.ts`) using `utils/generate_channels.js`.
4. **Implement the new API on the client side** as extensions of `ChannelOwner` classes that forward calls over the channel.
5. **Implement the corresponding server-side dispatcher** in `packages/playwright-core/src/server/dispatchers/` that handles RPC invocation.
6. **Write comprehensive tests** for the new API features.
7. **Run type generation and doclint validation** to ensure typings accuracy and document quality.

This pipeline ensures a synchronized, well-documented, and typesafe Playwright API surface across languages, from natural-language specifications to executable client-server RPC implementations.

---

**End of "Adding APIs and Protocol Changes" (Section 9.1)**

---

# Page: Adding MCP Tools and CLI Commands

# Adding MCP Tools and CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/playwright-dev/tools.md](.claude/skills/playwright-dev/tools.md)
- [.gitignore](.gitignore)
- [docs/src/getting-started-cli.md](docs/src/getting-started-cli.md)
- [docs/src/getting-started-mcp.md](docs/src/getting-started-mcp.md)
- [examples/todomvc/.claude/agents/playwright-test-generator.md](examples/todomvc/.claude/agents/playwright-test-generator.md)
- [examples/todomvc/.claude/agents/playwright-test-healer.md](examples/todomvc/.claude/agents/playwright-test-healer.md)
- [examples/todomvc/.claude/agents/playwright-test-planner.md](examples/todomvc/.claude/agents/playwright-test-planner.md)
- [examples/todomvc/.claude/prompts/playwright-test-coverage.md](examples/todomvc/.claude/prompts/playwright-test-coverage.md)
- [examples/todomvc/.claude/prompts/playwright-test-heal.md](examples/todomvc/.claude/prompts/playwright-test-heal.md)
- [examples/todomvc/.github/agents/playwright-test-generator.agent.md](examples/todomvc/.github/agents/playwright-test-generator.agent.md)
- [examples/todomvc/.github/agents/playwright-test-healer.agent.md](examples/todomvc/.github/agents/playwright-test-healer.agent.md)
- [examples/todomvc/.github/agents/playwright-test-planner.agent.md](examples/todomvc/.github/agents/playwright-test-planner.agent.md)
- [examples/todomvc/.github/prompts/playwright-test-coverage.prompt.md](examples/todomvc/.github/prompts/playwright-test-coverage.prompt.md)
- [examples/todomvc/.vscode/mcp.json](examples/todomvc/.vscode/mcp.json)
- [packages/isomorphic/mimeType.ts](packages/isomorphic/mimeType.ts)
- [packages/isomorphic/rtti.ts](packages/isomorphic/rtti.ts)
- [packages/playwright-core/src/tools/backend/console.ts](packages/playwright-core/src/tools/backend/console.ts)
- [packages/playwright-core/src/tools/backend/cookies.ts](packages/playwright-core/src/tools/backend/cookies.ts)
- [packages/playwright-core/src/tools/backend/evaluate.ts](packages/playwright-core/src/tools/backend/evaluate.ts)
- [packages/playwright-core/src/tools/backend/network.ts](packages/playwright-core/src/tools/backend/network.ts)
- [packages/playwright-core/src/tools/backend/pdf.ts](packages/playwright-core/src/tools/backend/pdf.ts)
- [packages/playwright-core/src/tools/backend/screenshot.ts](packages/playwright-core/src/tools/backend/screenshot.ts)
- [packages/playwright-core/src/tools/backend/snapshot.ts](packages/playwright-core/src/tools/backend/snapshot.ts)
- [packages/playwright-core/src/tools/backend/storage.ts](packages/playwright-core/src/tools/backend/storage.ts)
- [packages/playwright-core/src/tools/backend/video.ts](packages/playwright-core/src/tools/backend/video.ts)
- [packages/playwright-core/src/tools/backend/webmcp.ts](packages/playwright-core/src/tools/backend/webmcp.ts)
- [packages/playwright-core/src/tools/cli-daemon/commands.ts](packages/playwright-core/src/tools/cli-daemon/commands.ts)
- [packages/playwright-core/src/tools/skills/playwright-cli/SKILL.md](packages/playwright-core/src/tools/skills/playwright-cli/SKILL.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/element-attributes.md](packages/playwright-core/src/tools/skills/playwright-cli/references/element-attributes.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/playwright-tests.md](packages/playwright-core/src/tools/skills/playwright-cli/references/playwright-tests.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/pr-attachments.md](packages/playwright-core/src/tools/skills/playwright-cli/references/pr-attachments.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/request-mocking.md](packages/playwright-core/src/tools/skills/playwright-cli/references/request-mocking.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/storage-state.md](packages/playwright-core/src/tools/skills/playwright-cli/references/storage-state.md)
- [packages/playwright-core/src/tools/skills/playwright-cli/references/video-recording.md](packages/playwright-core/src/tools/skills/playwright-cli/references/video-recording.md)
- [packages/playwright/src/agents/generateAgents.ts](packages/playwright/src/agents/generateAgents.ts)
- [packages/playwright/src/agents/playwright-test-healer.agent.md](packages/playwright/src/agents/playwright-test-healer.agent.md)
- [packages/playwright/src/agents/playwright-test-planner.agent.md](packages/playwright/src/agents/playwright-test-planner.agent.md)
- [tests/mcp/annotate.spec.ts](tests/mcp/annotate.spec.ts)
- [tests/mcp/capabilities.spec.ts](tests/mcp/capabilities.spec.ts)
- [tests/mcp/cli-devtools.spec.ts](tests/mcp/cli-devtools.spec.ts)
- [tests/mcp/cli-json.spec.ts](tests/mcp/cli-json.spec.ts)
- [tests/mcp/cli-killall.spec.ts](tests/mcp/cli-killall.spec.ts)
- [tests/mcp/cli-webmcp.spec.ts](tests/mcp/cli-webmcp.spec.ts)
- [tests/mcp/cookies.spec.ts](tests/mcp/cookies.spec.ts)
- [tests/mcp/evaluate.spec.ts](tests/mcp/evaluate.spec.ts)
- [tests/mcp/network.spec.ts](tests/mcp/network.spec.ts)
- [tests/mcp/screenshot.spec.ts](tests/mcp/screenshot.spec.ts)
- [tests/mcp/webmcp.spec.ts](tests/mcp/webmcp.spec.ts)

</details>



This page provides a detailed technical guide for extending Playwright's Model Context Protocol (MCP) tools and CLI commands. It explains how to define new MCP tools using the `defineTool` and `defineTabTool` APIs, how to map CLI commands via the command declaration system, organizes the tools directory and skill documentation, describes testing approaches for MCP and CLI, and details the AI agent scaffolding system including the use of `.agent.md` spec files and generators like `ClaudeGenerator` and `CodexGenerator`.

---

## Overview of MCP and CLI Architecture

Playwright exposes browser automation to both interactive command line usage and AI agents through two related but distinct interfaces:

- **MCP Server** — Model Context Protocol-based automation server designed for AI agents and specialized workflows. It exposes a rich set of tools representing browser actions and queries through schema-bound interfaces.

- **CLI Daemon / playwright-cli** — A persistent command-line client/server architecture enabling interactive commands and scripting via declarative CLI commands mapped to MCP tools.

Both systems share backend infrastructure, including tool definitions and browser control logic, modularized inside the `packages/playwright-core/src/tools/` directory.

### Key Components

- **BrowserBackend**: Central class coordinating browser and context management, handling calls from MCP tools to perform browser automation actions on contexts and pages. It manages active browser contexts, tabs, sessions, and routes CLI commands or MCP tool calls to the corresponding handlers. [packages/playwright-core/src/tools/backend/browserBackend.ts:30-90]()

- **MCP Tool Definition Helpers**: `defineTool` and `defineTabTool` functions to create new tool modules with schema validation and handlers. Tools specify capabilities and implement asynchronous handlers operating on `BrowserContext` or `Tab` instances. These are decorators that register tool definitions with associated metadata and handling logic. [packages/playwright-core/src/tools/backend/tool.ts:15-45]()

- **CLI Command Declaration System**: Uses `declareCommand` to define CLI commands mapped to corresponding MCP tools by name, with argument and option validation via `zod`. Commands include optional arguments, options (flags) and metadata like category. The `toolParams` function maps CLI inputs to MCP tool call parameters. Category grouping supports organized help documentation. [packages/playwright-core/src/tools/cli-daemon/commands.ts:18-185]()

- **Response API**: Encapsulated in the `Response` class, this API helps MCP tools build multi-modal results, including text, code snippets, images, attachments, and snapshots. It facilitates streamed and batched delivery of results to agents. This abstraction enables consistent conversation outputs including visuals, snapshots, and scripted code. [packages/playwright-core/src/tools/backend/response.ts:50-170]()

- **Skill Documentation (SKILL.md)**: Markdown files describing CLI commands and skills serve as the "source of truth" documentation for how skills are invoked by agents, best placed under tools skills directories like `packages/playwright-core/src/tools/skills/playwright-cli/SKILL.md`. These docs capture both human-readable usage instructions and the enumeration of available commands.

- **AI Agent Scaffolding System**: Specification-driven system that generates agent configuration and prompt files for Claude, OpenAI Codex, and other AI frameworks from `.agent.md` spec files. This scaffolding aids in integrating Playwright tooling into agent pipelines, producing consistent skill manifests and enabling tool discovery in AI assistants. [packages/playwright/src/agents/generateAgents.ts:1-171]()

---

### Command to Tool Mapping Flow

The following flowchart illustrates the operational path from a CLI command entered by a user or agent, through the CLI daemon, translating into an MCP tool call executed on a browser context.

```mermaid
graph TD
    subgraph "CLI Client Process"
        A["program.ts (CLI parsing)"] -->|parse and handle| B["Session.run()"]
    end

    subgraph "CLI Daemon Process"
        B -->|Socket communication| C["daemon.ts (listens for commands)"]
        C -->|Parse CLI command| D["commands.ts (declareCommand mapping)"]
        D --> E["BrowserBackend.callTool()"]
        E --> F["BrowserContext and Tab interaction"]
        F --> G["Playwright internal APIs (page, context)"]
    end

    subgraph "Natural Language Space"
        NL["Agent prompt / Terminal command"] -.-> E
    end
```

This diagram shows how a user or agent's natural language request or terminal command maps through the CLI parser and daemon to invoke an MCP tool call processed through browser context and tab abstractions, finally utilizing Playwright page and context APIs.

Sources:  
- [packages/playwright-core/src/tools/cli-daemon/commands.ts:18-185]()  
- [packages/playwright-core/src/tools/backend/browserBackend.ts:30-90]()  
- [packages/playwright-core/src/tools/cli-daemon/daemon.ts:30-90]()  
- [packages/playwright-core/src/tools/cli-daemon/program.ts:20-78]()  

---

## Adding New MCP Tools

MCP tools encapsulate specific automation or query capabilities exposed to agents. They are structured as schema-validated modules that operate on a browsing context or a tab within the context.

### 1. Tool Definition

- Use `defineTabTool` to create tab-level interactive tools that operate on a single page or tab (e.g., clicking, typing, navigation).
- Use `defineTool` for context-level tools that operate on the broader browser context or environment (e.g., cookie management, storage).
- Assign the tool a **capability name** (like `"core"`, `"storage"`, `"network"`) to support capability-based access control.
- Define the tool schema containing:
  - `name`: unique tool identifier, typically prefixed with `browser_` for clarity.
  - `title` and `description`: metadata used for cataloging and discovery by agents.
  - `inputSchema`: a `zod` schema validating the input parameters.
  - `type`: categorizes the tool as `"readOnly"` or `"action"`, affecting how agents treat tool usage.
- Implement an asynchronous `handle` function with signature `(context, params, response)` or `(tab, params, response)` where:
  - `context` or `tab` provides access to Playwright BrowserContext or Page objects.
  - `params` is the validated input from the schema.
  - `response` is an instance of the `Response` API to build the tool invocation result.

### Example: Cookie List Tool

A context-level tool to list cookies optionally filtered by domain and path:

```typescript
const cookieList = defineTool({
  capability: 'storage',
  schema: {
    name: 'browser_cookie_list',
    title: 'List cookies',
    description: 'List all cookies (optionally filtered by domain/path)',
    inputSchema: z.object({
      domain: z.string().optional().describe('Filter cookies by domain'),
      path: z.string().optional().describe('Filter cookies by path'),
    }),
    type: 'readOnly',
  },
  handle: async (context, params, response) => {
    const browserContext = await context.currentBrowserContext();
    let cookies = await browserContext.cookies();

    if (params.domain) {
      const domain = normalizeDomain(params.domain);
      cookies = cookies.filter(c => {
        const cookieDomain = normalizeDomain(c.domain);
        return cookieDomain === domain || cookieDomain.endsWith('.' + domain);
      });
    }
    if (params.path)
      cookies = cookies.filter(c => pathMatches(c.path, params.path));

    if (cookies.length === 0)
      response.addTextResult('No cookies found');
    else
      response.addTextResult(cookies.map(c => `${c.name}=${c.value} (domain: ${c.domain}, path: ${c.path})`).join('\n'));
    response.addCode(`await page.context().cookies();`);
  },
});
```

This pattern ensures input validation, capability control, and multi-mode response with textual output and code snippet.

Sources:  
- [packages/playwright-core/src/tools/backend/cookies.ts:20-190]()  
- [packages/playwright-core/src/tools/backend/tool.ts:15-45]()  
- [packages/playwright-core/src/tools/backend/response.ts:50-170]()  

### 2. Using the Response API

The `response` object enables flexible, multi-modal tool results with methods:

| Method                     | Description                                              |
|----------------------------|----------------------------------------------------------|
| `addTextResult(text: string)` | Adds plain text to the response output                  |
| `addCode(script: string)`       | Adds a code snippet to the output for demo or debug     |
| `registerImageResult(data, mimeType)` | Adds an image or binary data (screenshot, video frame) |
| `setIncludeFullSnapshot(boolean)` | Requests the backend to include a fresh accessibility snapshot for the page or tab |

The handler usually uses these methods to provide rich context back to AI agents or CLI users, including element snapshots, screenshots, and runnable Playwright code.

---

## Adding CLI Commands

Playwright CLI commands bind user terminal input or coding agent requests to the corresponding MCP tools.

### Command Declaration

Commands are declared via the `declareCommand` function, which associates a CLI command with an MCP tool invocation. The command metadata defines parsing and validation as well as the tool invocation parameters.

Each `declareCommand` call accepts:

| Property     | Description                                                  |
|--------------|--------------------------------------------------------------|
| `name`       | CLI command name (e.g., `'goto'`)                           |
| `description`| Command usage description                                     |
| `category`   | Command grouping category for help and organization          |
| `args`       | `zod` schema for positional command arguments                |
| `options`    | Optional `zod` schema for flags and other named options      |
| `toolName`   | MCP tool command string to invoke on the backend             |
| `toolParams` | Function that maps CLI arguments/options to MCP tool inputs  |

### Example: The `press` Command

Mapping the CLI `press` command to the `browser_press_key` MCP tool accepts a key name argument:

```typescript
const pressKey = declareCommand({
  name: 'press',
  description: 'Press a key on the keyboard, `a`, `ArrowLeft`',
  category: 'keyboard',
  args: z.object({
    key: z.string().describe('Name of the key to press or a character to generate, such as `ArrowLeft` or `a`'),
  }),
  toolName: 'browser_press_key',
  toolParams: ({ key }) => ({ key }),
});
```

The `toolParams` function extracts CLI arguments and returns an object matching the MCP tool's input schema, enabling seamless command-to-tool translation.

More CLI commands like `open`, `goto`, `click`, `reload`, and mouse commands follow similar patterns and can provide options such as `--headed`, `--device`, or `--submit`.

### CLI Command Categories

Commands are organized by category (e.g., `"core"`, `"navigation"`, `"keyboard"`, `"mouse"`) to generate structured help and documentation. These categories help users discover appropriate commands and their usages within the CLI tools.

---

## Directory Structure and Documentation with SKILL.md

### tools/ Directory Organization

- **Backend tools** reside in `packages/playwright-core/src/tools/backend/`. Each tool is implemented as a standalone module exporting a tool definition.
- **CLI commands** are centrally declared in `packages/playwright-core/src/tools/cli-daemon/commands.ts`.
- **Skill documentation and references** for CLI skills live in `packages/playwright-core/src/tools/skills/` subfolders, e.g., `playwright-cli`.

This separation modularizes the system: tools define capability implementations, CLI commands map user input to tools, and skill documentation describes the user/agent interface.

### The SKILL.md File

- SKILL.md serves as a canonical skill documentation file for a given CLI or MCP skillset.
- It includes descriptive markdown with examples, usage instructions, and commands listing.
- Typically found under `packages/playwright-core/src/tools/skills/playwright-cli/SKILL.md`.
- The file is used for:
  - Displaying help in interactive environments.
  - Being installable to AI coding assistants to enable command discovery.
  - Providing human operators with a quick guide to the CLI commands.

---

## Testing MCP and CLI Changes

Testing ensures that newly added MCP tools and CLI commands work correctly, handle arguments properly, and produce expected browser interactions and outputs.

### Test Types and Structure

- **CLI Command Flow Tests:** Verify the full pipeline from CLI input to daemon dispatch and tool execution with expected textual or snapshot outputs. Examples include navigation, console logging, and network request commands. [tests/mcp/cli-devtools.spec.ts:20-158](), [tests/mcp/cli-navigation.spec.ts:15-71]()

- **Tool Capability Tests:** Confirm tools register correctly, respect capability gating, and provide valid responses. [tests/mcp/capabilities.spec.ts:15-89]()

- **Browser Interaction Tests:** Verify the correctness of commands that interact with browser elements, file uploads, screenshots, dialog handling. [tests/mcp/files.spec.ts:15-218](), [tests/mcp/screenshot.spec.ts:10-220]()

- **Session and State Tests:** Ensure persistent browser profile handling and command isolation operate correctly through MCP commands. [tests/mcp/cli-session.spec.ts:1-180]()

### Testing Entity Relationship Diagram

```mermaid
graph LR
  subgraph "Test Space"
    T["Test Suite (e.g., cli-session.spec.ts)"] -->|uses| F["cli-fixtures"]
  end

  subgraph "Code Entity Space"
    F -->|spawns| D["daemon.ts (Daemon Process)"]
    D -->|runs| P["program.ts (CLI command dispatch)"]
    P -->|creates| B["BrowserBackend"]
    B -->|manages| C["BrowserContext"]
    C -->|manages| TB["Tab (Page)"]
  end
```

The testing framework injects CLI commands via fixtures into the daemon, which exercises the `BrowserBackend`, including contexts and tabs, validating integration correctness end-to-end.

Sources:  
- [tests/mcp/cli-session.spec.ts:1-180]()  
- [packages/playwright-core/src/tools/cli-daemon/program.ts:20-78]()  
- [packages/playwright-core/src/tools/backend/context.ts:80-140]()  

---

## AI Agent Scaffolding System

Playwright supports generating AI assistant integration files for major LLM-based assistant frameworks to enable seamless usage of MCP tools and CLI commands.

### Agent Spec Files `.agent.md`

- Each agent is described by a Markdown file ending with `.agent.md` containing:
  - YAML front matter with agent metadata (`name`, `description`, `tools`, `model`, `color`).
  - Detailed instructions and usage examples.
- These files are parsed by the `parseAgentSpec` function to create internal `AgentSpec` objects required for generation.

### Generators

- **ClaudeGenerator**: Produces `.claude/agents/*.md` files consumable by Claude Desktop and similar agents, alongside `.mcp.json` config for MCP server startup. It supports prompts folder injection for enhanced agent prompt engineering. [packages/playwright/src/agents/generateAgents.ts:38-92]()

- **CodexGenerator**: Generates `.codex/agents/*.toml` files for OpenAI Codex subagent integrations, converting agent names to snake_case to conform with Codex naming conventions. Embeds MCP server commands, enabled tools, and sandbox modes. [packages/playwright/src/agents/generateAgents.ts:94-150]()

- **OpencodeGenerator**: Outputs `.opencode/prompts/*.md` files and a central `opencode.json` configuration for OpenCode platform integration, consolidating agent instructions and examples for multi-agent workflows. [packages/playwright/src/agents/generateAgents.ts:152-171]()

### Initialization Flow

Each generator:

1. Loads all `.agent.md` files from the agent directory.
2. Converts these to platform-specific agent spec files.
3. Writes necessary configuration files to integrate MCP servers.
4. Handles cross-platform nuances such as Windows command shell usage.

---

## Summary

Adding MCP tools and CLI commands in Playwright requires:

- Defining strongly typed MCP tools with `defineTool` and `defineTabTool` inside `tools/backend/`, specifying capabilities, input schemas, and async handlers producing detailed multi-modal responses.

- Declaring CLI commands centrally in `tools/cli-daemon/commands.ts` using `declareCommand`, mapping CLI syntax to MCP tool invocations with argument and option validation.

- Documenting commands and usage in `SKILL.md` files under `tools/skills/` to serve as authoritative skill documentation for agents and users.

- Writing comprehensive tests to verify command parsing, tool execution, browser interaction, response formatting, and capability gating.

- Using the agent scaffolding system and `.agent.md` specification files, along with generators such as `ClaudeGenerator` and `CodexGenerator`, to produce integration artifacts enabling AI coding assistants and agents to discover and invoke Playwright tooling seamlessly.

This modular architecture bridges natural language and CLI commands to rich structured Playwright automation calls, supporting interactive usage and advanced AI-driven workflows.

---

# Diagrams Bridging Natural Language to Code Entities

## Mapping Natural Language Commands to Code Entities

```mermaid
graph TB
  subgraph "Natural Language Space"
    NL1["'Open browser and navigate'"]
    NL2["'Take screenshot of element e5'"]
    NL3["'Press Enter key'"]
  end

  subgraph "CLI Command Space"
    CMD_open[declareCommand(name='open')]
    CMD_screenshot[declareCommand(name='screenshot')]
    CMD_press[declareCommand(name='press')]
  end

  subgraph "MCP Tool Space"
    TOOL_open[defineTool name='browser_navigate']
    TOOL_screenshot[defineTabTool name='browser_take_screenshot']
    TOOL_press[defineTool name='browser_press_key']
  end

  subgraph "Backend Execution Space"
    BE_callTool["BrowserBackend.callTool(toolName)"]
    BE_browserContext["BrowserContext instance"]
    BE_tab["Tab (Page) instance"]
    BE_PlaywrightAPI["Playwright page.goto / page.screenshot / page.keyboard.press"]
  end

  NL1 --> CMD_open
  NL2 --> CMD_screenshot
  NL3 --> CMD_press

  CMD_open --> TOOL_open
  CMD_screenshot --> TOOL_screenshot
  CMD_press --> TOOL_press

  TOOL_open --> BE_callTool
  TOOL_screenshot --> BE_callTool
  TOOL_press --> BE_callTool

  BE_callTool --> BE_browserContext
  BE_browserContext --> BE_tab
  BE_tab --> BE_PlaywrightAPI
```

This diagram illustrates how end-user natural language intents or terminal commands are mapped first to CLI commands, which are then translated to MCP tools. The `BrowserBackend` orchestrates tool execution on the right Playwright objects.

---

## AI Agent Spec to Agent Generator to Agent Platform Mapping

```mermaid
graph LR
  AgentSpec[".agent.md files (AgentSpec)"]
  parse["parseAgentSpec()"]
  ClaudeGen["ClaudeGenerator (generates .claude/agents/*.md)"]
  CodexGen["CodexGenerator (generates .codex/agents/*.toml)"]
  OpencodeGen["OpencodeGenerator (generates .opencode/prompts/*.md)"]

  ClaudePlatform["Claude Desktop, VS Code Claude"]
  CodexPlatform["OpenAI Codex Subagents"]
  OpencodePlatform["OpenCode Platform"]

  AgentSpec --> parse
  parse --> ClaudeGen --> ClaudePlatform
  parse --> CodexGen --> CodexPlatform
  parse --> OpencodeGen --> OpencodePlatform
```

This flow shows how markdown agent spec files feed into platform-specific generators, which produce integration artifacts for AI assistants and coding agents to invoke Playwright MCP tools effectively.

---

Sources:  
- [packages/playwright-core/src/tools/cli-daemon/commands.ts:1-185]()  
- [packages/playwright-core/src/tools/backend/response.ts:50-170]()  
- [packages/playwright-core/src/tools/backend/tool.ts:15-61]()  
- [packages/playwright-core/src/tools/backend/browserBackend.ts:20-90]()  
- [packages/playwright-core/src/tools/cli-daemon/daemon.ts:30-90]()  
- [packages/playwright-core/src/tools/cli-daemon/program.ts:20-78]()  
- [tests/mcp/cli-navigation.spec.ts:15-71]()  
- [tests/mcp/cli-devtools.spec.ts:12-158]()  
- [tests/mcp/capabilities.spec.ts:15-89]()  
- [tests/mcp/files.spec.ts:12-218]()  
- [tests/mcp/screenshot.spec.ts:10-220]()  
- [tests/mcp/cli-session.spec.ts:1-180]()  
- [packages/playwright/src/agents/generateAgents.ts:1-171]()  
- [packages/playwright-core/src/tools/skills/playwright-cli/SKILL.md:1-215]()

---

# Page: Build System and Tooling

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/html-reporter/playwright.config.ts](packages/html-reporter/playwright.config.ts)
- [packages/html-reporter/src/DEPS.list](packages/html-reporter/src/DEPS.list)
- [packages/html-reporter/src/headerView.story.tsx](packages/html-reporter/src/headerView.story.tsx)
- [packages/html-reporter/src/sampleReport.ts](packages/html-reporter/src/sampleReport.ts)
- [packages/html-reporter/src/testCaseView.story.tsx](packages/html-reporter/src/testCaseView.story.tsx)
- [packages/html-reporter/src/testFileView.spec.ts](packages/html-reporter/src/testFileView.spec.ts)
- [packages/html-reporter/src/testFileView.story.tsx](packages/html-reporter/src/testFileView.story.tsx)
- [packages/playwright-chromium/package.json](packages/playwright-chromium/package.json)
- [packages/playwright-core/package.json](packages/playwright-core/package.json)
- [packages/playwright-firefox/package.json](packages/playwright-firefox/package.json)
- [packages/playwright-test/package.json](packages/playwright-test/package.json)
- [packages/playwright-webkit/package.json](packages/playwright-webkit/package.json)
- [packages/playwright/package.json](packages/playwright/package.json)
- [packages/recorder/src/index.tsx](packages/recorder/src/index.tsx)
- [packages/trace-viewer/.gitignore](packages/trace-viewer/.gitignore)
- [packages/trace-viewer/src/index.tsx](packages/trace-viewer/src/index.tsx)
- [packages/trace-viewer/src/ui/consoleTab.css](packages/trace-viewer/src/ui/consoleTab.css)
- [packages/trace-viewer/src/ui/consoleTab.tsx](packages/trace-viewer/src/ui/consoleTab.tsx)
- [packages/trace-viewer/src/uiMode.tsx](packages/trace-viewer/src/uiMode.tsx)
- [packages/trace-viewer/vite.config.ts](packages/trace-viewer/vite.config.ts)
- [packages/web/playwright.config.ts](packages/web/playwright.config.ts)
- [packages/web/src/third_party/vscode/codicon.css](packages/web/src/third_party/vscode/codicon.css)
- [packages/web/src/third_party/vscode/codicon.ttf](packages/web/src/third_party/vscode/codicon.ttf)
- [tests/page/page-evaluate-callback.spec.ts](tests/page/page-evaluate-callback.spec.ts)
- [tests/page/page-evaluate.spec.ts](tests/page/page-evaluate.spec.ts)
- [tests/playwright-test/list-mode.spec.ts](tests/playwright-test/list-mode.spec.ts)
- [tests/playwright-test/snapshot-path-template.spec.ts](tests/playwright-test/snapshot-path-template.spec.ts)
- [tests/playwright-test/test-server.spec.ts](tests/playwright-test/test-server.spec.ts)
- [tests/playwright-test/ui-mode-test-output.spec.ts](tests/playwright-test/ui-mode-test-output.spec.ts)
- [tests/playwright-test/ui-mode-test-source.spec.ts](tests/playwright-test/ui-mode-test-source.spec.ts)
- [tsconfig.json](tsconfig.json)
- [utils/build/build.js](utils/build/build.js)
- [utils/check_deps.js](utils/check_deps.js)

</details>



This page documents the monorepo build system and internal tooling used to maintain the Playwright codebase. The system manages cross-package dependencies, generates type definitions from documentation, validates code consistency, and bundles complex interactive tools like the Trace Viewer and Recorder.

---

## Monorepo Build Orchestration

The primary entry point for building Playwright is the `build.js` script. It coordinates `esbuild` for TypeScript compilation, triggers code generation scripts, and integrates tooling like Vite builds in a step-based pipeline. The build supports both one-time builds and a watch mode with incremental rebuilds upon file changes.

### The `build.js` Script

Located at `utils/build/build.js`, this script orchestrates the entire build process for the repository [utils/build/build.js:1-266]().

- **Step-based Build Tasks:** The build process is composed of discrete steps, each encapsulated as an instance of the abstract `Step` class [utils/build/build.js:137-150](). Such steps implement an asynchronous `run()` method to perform their individual tasks.

- **ProgramStep:** The main concrete subclass for build steps that run external programs or node scripts. For instance, it runs the TypeScript compiler (`tsc`) or the Vite bundler for frontend packages [utils/build/build.js:152-194]().

- **Watch Mode:** When invoked with `--watch`, the script uses `chokidar` to watch file changes and trigger appropriate rebuild steps with throttling, enabling incremental and responsive builds [utils/build/build.js:206-250]().

- **CLI Tools Resolution:** The `resolveNodeBin(pkg, binName)` utility resolves the executable path of CLI tools shipped by node modules (like `vite` and `tsc`) bypassing slower `npx` or `npm exec` invocations [utils/build/build.js:128-133]().

### Build Pipeline Data Flow

The following diagram illustrates the relationship between inputs, build orchestration steps, and outputs in the monorepo:

```mermaid
graph TD
    subgraph "Input Space"
        SRC["src/*.ts (source code)"]
        DOCS["docs/src/api/*.md (API docs)"]
        PROTO["protocol/protocol.yml (Protocol definitions)"]
    end

    subgraph "build.js Orchestration"
        GEN_TYPES["generate_types/index.js (Types generation)"]
        GEN_CHANNELS["generate_channels.js (Channel generation)"]
        ESBUILD["esbuild (TypeScript compilation)"]
        VITE["Vite (Trace Viewer/Recorder)"]
    end

    subgraph "Output Space (packages/)"
        CORE_LIB["playwright-core/lib/ (compiled library)"]
        CORE_TYPES["playwright-core/types/protocol.d.ts (generated types)"]
        WEB_ASSETS["playwright-core/lib/vite/ (bundled web assets)"]
    end

    SRC --> ESBUILD
    DOCS --> GEN_TYPES
    PROTO --> GEN_CHANNELS
    GEN_TYPES --> CORE_TYPES
    ESBUILD --> CORE_LIB
    VITE --> WEB_ASSETS
```

Sources: [utils/build/build.js:1-266]()

---

## Tooling Bundles (Vite)

Playwright builds complex interactive web UI tools, notably the **Trace Viewer** and **Recorder**, using Vite, a modern frontend build tool optimized for speed and hot module replacement.

### Trace Viewer Build Configuration

The Trace Viewer Vite config is in `packages/trace-viewer/vite.config.ts` [packages/trace-viewer/vite.config.ts:1-83]().

Key features:

- **Multi-HTML Entry Points:** Defines multiple entry points for the main UI (`index.html`), UI Mode (`uiMode.html`), and snapshot rendering (`snapshot.html`) [packages/trace-viewer/vite.config.ts:51-56]().

- **Path Aliases:** Aliases like `@injected`, `@isomorphic`, `@testIsomorphic`, and `@web` are mapped to source directories within the monorepo, enabling cross-package imports resolved at bundle time [packages/trace-viewer/vite.config.ts:37-43]().

- **Service Worker:** Packs `sw-main.ts` as `sw.bundle.js`, a service worker to provide caching and offline functionality within the Trace Viewer application [packages/trace-viewer/vite.config.ts:65-81]().

- **Version Injection:** The current npm package version is injected into the bundle as the global `__APP_VERSION__` constant for runtime version awareness [packages/trace-viewer/vite.config.ts:33-36]().

### Recorder Build

Similarly, the Recorder package (`packages/recorder/src/index.tsx`) uses Vite to build its React-based recording UI. This build also integrates into the monorepo build pipeline, managed via `build.js`.

### Trace Viewer and Recorder Entity Mapping

The diagram below bridges natural language tool names with their corresponding code entities and build config files:

```mermaid
graph LR
    subgraph "Natural Language Space"
        TV["Trace Viewer App"]
        UM["UI Mode (Trace Viewer)"]
        REC["Recorder App"]
        SW["Service Worker"]
    end

    subgraph "Code Entity Space"
        TV_VITE["packages/trace-viewer/vite.config.ts"]
        TV_UI["packages/trace-viewer/src/index.tsx"]
        UM_UI["packages/trace-viewer/src/uiMode.tsx"]
        SW_MAIN["packages/trace-viewer/src/sw-main.ts"]
        REC_UI["packages/recorder/src/index.tsx"]
    end

    TV --- TV_VITE
    UM --- UM_UI
    REC --- REC_UI
    TV_VITE --- TV_UI
    TV_VITE --- UM_UI
    TV_VITE --- SW_MAIN
```

Sources: [packages/trace-viewer/vite.config.ts:1-83](), [packages/trace-viewer/src/index.tsx:20-46](), [packages/trace-viewer/src/uiMode.tsx:1-20]()

---

## Code Generation Scripts

Playwright uses several code generation scripts to maintain consistency between API documentation, TypeScript typings, and protocol channel definitions.

### Type Definition Generation (`generate_types`)

The `utils/generate_types/index.js` script parses API documentation Markdown files and generates TypeScript declaration files representing the Playwright API surface [utils/generate_types/index.js:25-74]().

- **Markdown API Parsing:** It leverages the internal doclint API parser to extract class, method, and property definitions from Markdown files.

- **Override Files:** Applies manual TypeScript overrides from `generate_types/overrides.d.ts` for complex cases, e.g., special typings for `evaluate` methods which cannot be simply inferred from docs [utils/generate_types/overrides.d.ts:40-85]().

- **Async Disposal Injection:** Automatically injects `[Symbol.asyncDispose]` method declarations into API classes having `close` or `dispose` functions to aid resource cleanup in typings [utils/generate_types/index.js:56-74]().

- **Generated Output:** Writes the resulting types to `playwright-core/types/protocol.d.ts` which client packages consume for accurate typings.

### Protocol Channel Generation (`generate_channels`)

The `utils/generate_channels.js` script processes `protocol/protocol.yml`—the canonical protocol schema for Playwright's internal channel IPC. It produces generated code defining channel classes, dispatchers, and validators used to communicate between client and server layers, ensuring tight protocol correctness.

### Build Integration

Both generators are invoked as part of the `build.js` orchestration, ensuring regenerated channels and typings before compiling source code.

Sources: [utils/generate_types/index.js:25-74](), [utils/generate_types/overrides.d.ts:40-85](), [utils/generate_channels.js]()

---

## Documentation Validation (`doclint`)

Playwright incorporates a custom doclint system to maintain documentation quality, coherence, and API correctness.

### Documentation Model

The `Documentation` class in `utils/doclint/documentation.js` represents a parsed API docs model. It holds:

- **Classes and Members:** Parsed API classes and their members (methods, properties) with detailed metadata [utils/doclint/documentation.js:75-85]().

- **Link Resolution:** Supports validating internal Markdown links that reference API items, ensuring all cross-references resolve uniquely and correctly [utils/doclint/documentation.js:140-161]().

### Markdown Processing

The doclint process uses a specialized Markdown parser (`utils/markdown.js`) that supports headers, code blocks, and grouping, enabling rich structured reading of Playwright docs [utils/markdown.js:116-164]().

The linting process helps detect broken links, incomplete API docs, and documentation errors early in the development cycle.

Sources: [utils/doclint/cli.js:1-155](), [utils/doclint/documentation.js:75-161](), [utils/markdown.js:116-164]()

---

## Dependency Enforcement (`check_deps.js`)

`utils/check_deps.js` enforces strict dependency boundaries between packages and modules within the monorepo. It validates that:

- Packages only depend on allowed dependencies per the package manifest.

- No circular dependencies exist.

- Internal and private APIs are not mistakenly imported across package boundaries.

This script helps maintain the modularity and architectural integrity of Playwright's codebase [utils/check_deps.js:1-25]().

---

## Workspace Consistency Tooling

The build utilizes a `workspace` abstraction (`utils/build/workspace.js`) that represents the monorepo structure, including:

- Package locations.

- Dependency graphs.

- Path resolution helpers.

This uniform interface is used by `build.js` and other tooling to coordinate builds across packages and source trees consistently.

---

## Summary Diagram: Bridging Natural Language Systems to Code Entities

This diagram relates major build system components and tooling by common system names (natural language) to concrete source files and scripts (code entities) within the Playwright repository:

```mermaid
graph TD
    subgraph "Natural Language System"
        BLD["Monorepo Build System (build.js)"]
        VITE["Vite Bundles (Trace Viewer, Recorder)"]
        GEN_TYPES["Type Generation (generate_types)"]
        GEN_CHANNELS["Protocol Channels (generate_channels)"]
        DOC_LINT["Documentation Linting (doclint)"]
        DEP_CHECK["Dependency Checker (check_deps)"]
        WORKSPACE["Workspace Utilities"]
    end

    subgraph "Code Entities"
        BLD_JS["utils/build/build.js"]
        TV_VITE_CFG["packages/trace-viewer/vite.config.ts"]
        REC_IDX["packages/recorder/src/index.tsx"]
        GEN_TYPES_IDX["utils/generate_types/index.js"]
        GEN_CHANNELS_JS["utils/generate_channels.js"]
        DOC_LINT_CLI["utils/doclint/cli.js"]
        DEP_CHECK_JS["utils/check_deps.js"]
        WORKSPACE_JS["utils/build/workspace.js"]
    end

    BLD --- BLD_JS
    VITE --- TV_VITE_CFG
    VITE --- REC_IDX
    GEN_TYPES --- GEN_TYPES_IDX
    GEN_CHANNELS --- GEN_CHANNELS_JS
    DOC_LINT --- DOC_LINT_CLI
    DEP_CHECK --- DEP_CHECK_JS
    WORKSPACE --- WORKSPACE_JS
```

Sources:  
[utils/build/build.js:1-266](),  
[packages/trace-viewer/vite.config.ts:1-83](),  
[packages/recorder/src/index.tsx:1-20](),  
[utils/generate_types/index.js:25-74](),  
[utils/generate_channels.js](),  
[utils/check_deps.js:1-25](),  
[utils/doclint/cli.js:1-155](),  
[utils/build/workspace.js]()

---

This comprehensive build system and tooling setup enables Playwright developers to coordinate incremental compilation, bundle sophisticated UI tools, ensure API and protocol consistency, validate documentation integrity, and enforce codebase architectural rules—critical capabilities in a large multi-package monorepo project.

---

# Page: Test Suite Organization

# Test Suite Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/download-artifact/action.yml](.github/actions/download-artifact/action.yml)
- [.github/actions/run-test/action.yml](.github/actions/run-test/action.yml)
- [.github/actions/upload-blob-report/action.yml](.github/actions/upload-blob-report/action.yml)
- [.github/workflows/create_test_report.yml](.github/workflows/create_test_report.yml)
- [.github/workflows/infra.yml](.github/workflows/infra.yml)
- [.github/workflows/tests_bidi.yml](.github/workflows/tests_bidi.yml)
- [.github/workflows/tests_mcp.yml](.github/workflows/tests_mcp.yml)
- [.github/workflows/tests_primary.yml](.github/workflows/tests_primary.yml)
- [.github/workflows/tests_secondary.yml](.github/workflows/tests_secondary.yml)
- [docs/src/test-typescript-js.md](docs/src/test-typescript-js.md)
- [packages/playwright/src/runner/watchMode.ts](packages/playwright/src/runner/watchMode.ts)
- [packages/playwright/src/transform/babelBundle.ts](packages/playwright/src/transform/babelBundle.ts)
- [packages/playwright/src/transform/esmLoader.ts](packages/playwright/src/transform/esmLoader.ts)
- [packages/playwright/src/transform/esmLoaderSync.ts](packages/playwright/src/transform/esmLoaderSync.ts)
- [packages/playwright/src/transform/transform.ts](packages/playwright/src/transform/transform.ts)
- [packages/playwright/src/transform/tsconfig-loader.ts](packages/playwright/src/transform/tsconfig-loader.ts)
- [tests/android/playwright.config.ts](tests/android/playwright.config.ts)
- [tests/bidi/csvReporter.ts](tests/bidi/csvReporter.ts)
- [tests/bidi/playwright.config.ts](tests/bidi/playwright.config.ts)
- [tests/config/commonFixtures.ts](tests/config/commonFixtures.ts)
- [tests/config/testMode.ts](tests/config/testMode.ts)
- [tests/config/testModeFixtures.ts](tests/config/testModeFixtures.ts)
- [tests/electron/playwright.config.ts](tests/electron/playwright.config.ts)
- [tests/installation/playwright.config.ts](tests/installation/playwright.config.ts)
- [tests/library/playwright.config.ts](tests/library/playwright.config.ts)
- [tests/mcp/playwright.config.ts](tests/mcp/playwright.config.ts)
- [tests/playwright-test/babel.spec.ts](tests/playwright-test/babel.spec.ts)
- [tests/playwright-test/esm.spec.ts](tests/playwright-test/esm.spec.ts)
- [tests/playwright-test/exit-code.spec.ts](tests/playwright-test/exit-code.spec.ts)
- [tests/playwright-test/global-setup.spec.ts](tests/playwright-test/global-setup.spec.ts)
- [tests/playwright-test/loader.spec.ts](tests/playwright-test/loader.spec.ts)
- [tests/playwright-test/playwright-test-fixtures.ts](tests/playwright-test/playwright-test-fixtures.ts)
- [tests/playwright-test/playwright.config.ts](tests/playwright-test/playwright.config.ts)
- [tests/playwright-test/resolver.spec.ts](tests/playwright-test/resolver.spec.ts)
- [tests/playwright-test/stable-test-runner/package-lock.json](tests/playwright-test/stable-test-runner/package-lock.json)
- [tests/playwright-test/stable-test-runner/package.json](tests/playwright-test/stable-test-runner/package.json)
- [tests/playwright-test/watch.spec.ts](tests/playwright-test/watch.spec.ts)
- [tests/webview/playwright.config.ts](tests/webview/playwright.config.ts)

</details>



This page describes the organizational structure and internal mechanics of the Playwright test suites located under the `tests/` directory. It covers how different subdirectories correspond to different testing targets or features, the shared fixtures system provided by `tests/config`, the local test server used by tests, snapshot expectations and management, and how to execute specific test suites. This documentation is intended for contributors and maintainers to understand and navigate the Playwright test infrastructure in detail.

---

## 1. Overview of `tests/` Directory Structure

The Playwright repository organizes its comprehensive tests inside the top-level `tests/` directory, which contains multiple subdirectories, each targeting a distinct subsystem or feature of Playwright. The main test suite folders are:

- `page/`  
  Tests covering the core `Page` APIs and page-related scenarios.

- `library/`  
  Tests verifying Playwright library internals and various browser context and network features.

- `playwright-test/`  
  Tests for the Playwright Test runner itself, including test runner features, fixtures, and test execution.

- `mcp/`  
  Tests related to the Model Context Protocol (MCP) browser automation server subsystem.

- `installation/`  
  Tests checking the Playwright binary installation and setup mechanisms.

- `electron/`  
  Tests dedicated to Electron app automation support in Playwright.

- `android/`  
  Tests focusing on Playwright's Android automation support.

- `bidi/`  
  Tests validating the BiDi (WebDriver BiDi) protocol integration layer.

- `webview/`  
  Tests targeting WebView2 on Windows and the WebKit WebView backend.

- `image_tools/`  
  Unit tests for image processing and comparison utilities used by Playwright.

Each of these directories contains tests written using `@playwright/test` or internal harnesses for specialized testing.

### Directory Layout Mermaid Diagram

```mermaid
graph TD
  T[tests/]
  T --> PAGE[page/]
  T --> LIB[ library/]
  T --> PWTEST[playwright-test/]
  T --> MCP[mcp/]
  T --> INSTALLATION[installation/]
  T --> ELECTRON[electron/]
  T --> ANDROID[android/]
  T --> BIDI[bidi/]
  T --> WEBVIEW[webview/]
  T --> IMAGE_TOOLS[image_tools/]
```

Sources: `tests/playwright-test/playwright.config.ts:36-62`, presence of directories `tests/library`, `tests/page`, `tests/mcp`, `tests/installation`, `tests/electron`, `tests/android`, `tests/bidi`, `tests/webview`, `tests/image_tools/`.

---

## 2. Shared Fixtures in `tests/config`

To promote reuse and consistency, Playwright tests heavily utilize shared fixtures defined under the `tests/config/` directory. The fixtures provide preconfigured environments, helpers, and common utilities for individual tests or test workers:

- **`commonFixtures.ts`**  
  Offers general purpose fixtures widely used across tests. This includes management of child processes, environment manipulation, and utility helpers.

- **`serverFixtures.ts`**  
  Defines fixtures to start and configure a local HTTP test server that serves test pages and resources dynamically during test runs.

- **`testModeFixtures.ts`**  
  Provides fixtures related to different test execution modes, allowing tests to specify environmental or behavioral variants.

- **`proxy.ts`**  
  Contains fixtures to launch and control proxy servers for testing networking and proxy-related features.

These fixtures are combined via the `test` instance exported from `tests/playwright-test/playwright-test-fixtures.ts`, which merges multiple fixture modules to provide a uniform interface for tests.

### Fixture Composition Mermaid Diagram

```mermaid
graph LR
  CF[commonFixtures.ts]
  SF[serverFixtures.ts]
  TMF[testModeFixtures.ts]
  PXF[proxy.ts]
  
  TestFixtures[playwright-test-fixtures.ts]
  
  TestFixtures --> CF
  TestFixtures --> SF
  TestFixtures --> TMF
  TestFixtures --> PXF
```

This composition structure provides shared setup and utilities consistently for test suites in various subdirectories.

Sources: `tests/playwright-test/playwright-test-fixtures.ts:1-184`, `tests/config/commonFixtures.ts`, `tests/config/serverFixtures.ts`, `tests/config/testModeFixtures.ts`, `tests/config/proxy.ts`.

---

## 3. Local Test Server

Most Playwright tests rely on a local HTTP test server fixture provided by `serverFixtures.ts`. This server enables tests to:

- Serve static and dynamic content including HTML pages, JavaScript files, images, and other assets.
- Register route handlers dynamically during the test execution to simulate different network conditions.
- Respond with custom HTTP response codes, redirects, or simulate latency.
- Support WebSocket endpoints for socket communication tests.

The test server runs locally during test execution, and tests access it via URLs provided by the server fixture. For example, the `library/proxy.spec.ts` test uses this server for proxy validation and content delivery.

### Local Server Interaction Flow

```mermaid
sequenceDiagram
  participant Test as Test Suite
  participant Server as Local Test Server
  Test->>Server: Register route handlers dynamically
  Server-->>Test: Serve content for requests during test runs
  Test->>Server: Send HTTP/WebSocket requests
  Server-->>Test: Return responses based on test logic
```

Sources: `tests/config/serverFixtures.ts`, `tests/library/proxy.spec.ts:19-170`.

---

## 4. Snapshot Expectations

Snapshot testing is fundamental in Playwright's tests to validate visual and textual outputs consistently across runs and browsers. Key points about snapshot management:

- Snapshots are saved in `-snapshots/` subdirectories adjacent to test files.
- The filenames use a `snapshotPathTemplate` pattern, which can include dynamic placeholders like `{testDir}`, `{testFileDir}`, `{testFileName}`, `{arg}` (test argument), `{browserName}`, or `{channel}`, all enabling precise matching.
- This path template mechanism supports per-browser and per-channel snapshot isolation, e.g. allowing different snapshots for `chromium` and `firefox`.
- During tests, assertions like `expect(page).toHaveScreenshot()` compare current output with stored snapshots and fail if mismatched.
- Snapshots are version-controlled and can be rebased when changes are intended.

Examples:

- The `library` and `page` suites save snapshots embedding the browser name, e.g., `-snapshots/{arg}-${browserName}{ext}` for stability across browser variants.
- The BiDi tests similarly customize snapshot paths with channel names.

Sources: `tests/library/playwright.config.ts:85`, `tests/bidi/playwright.config.ts:111`, `tests/playwright-test/playwright.config.ts:44`.

---

## 5. Running Specific Test Suites and Test Projects

Each main test directory contains a `playwright.config.ts` configuration file defining how tests are executed, including the test directories, projects, browser configurations, reporters, and test filtering.

### Playwright Test Project Configuration

These configurations can define multiple projects representing browser targets (`chromium`, `firefox`, `webkit`). Each project sets:

- `name`: typically `<browser>-<suite>` pattern, e.g., `chromium-library`.
- `testDir`: points to the folder containing tests for that project.
- `testIgnore`: regex-based patterns excluding irrelevant tests for that browser.
- `snapshotPathTemplate`: controls where snapshots are stored, customized with browser/channel identifiers.
- `use`: defaults and overrides for test options like `browserName`, `headless`, `channel`, `executablePath`, `video`, and `trace`.
- `reporter`: which formats and outputs test results.

Example snippet from `tests/library/playwright.config.ts` configuring projects for all three browsers and two test folders:

```ts
for (const browserName of ['chromium', 'webkit', 'firefox']) {
  const projectTemplate = {
    testIgnore: browserNames.filter(b => b !== browserName).map(b => new RegExp(b)),
    snapshotPathTemplate: `{testDir}/{testFileDir}/{testFileName}-snapshots/{arg}-${browserName}{ext}`,
    use: {
      browserName,
      headless: !headed,
      video: video ? 'on' : undefined,
      trace: trace ? 'on' : undefined,
      launchOptions: { executablePath: getExecutablePath(browserName) },
    }
  };

  config.projects.push({
    name: `${browserName}-library`,
    testDir: path.join(testDir, 'library'),
    ...projectTemplate,
  });
  config.projects.push({
    name: `${browserName}-page`,
    testDir: path.join(testDir, 'page'),
    ...projectTemplate,
  });
}
```

### Executing Tests

Tests can be run using the Playwright Test CLI by specifying projects or test filters, for example:

```bash
npx playwright test --project=chromium-library
npx playwright test --project=firefox-page
npx playwright test --grep @focus
```

BiDi and MCP-specific tests have their own configurations and CI workflows that run their test sets with appropriate browsers and environments.

Sources: `tests/library/playwright.config.ts:1-126`, `tests/bidi/playwright.config.ts:1-137`, `tests/playwright-test/playwright.config.ts:1-63`, GitHub workflows `.github/workflows/tests_primary.yml`, `.github/workflows/tests_secondary.yml`, `.github/workflows/tests_bidi.yml`.

---

## 6. Test Execution Flow and Snapshot Validation

Playwright's test execution harness extends `@playwright/test` through custom fixtures and helpers exported from `tests/playwright-test/playwright-test-fixtures.ts`. Important components and data flow during test runs include:

- `writeFiles(testInfo, files, initial)`  
  Writes a set of test files to disk during inline or programmatic testing scenarios, ensuring required files are present (like `package.json`, `tsconfig.json`). This supports dynamic test code generation and isolation in test runs [tests/playwright-test/playwright-test-fixtures.ts:65-91].

- `startPlaywrightTest()` and `runPlaywrightTest()`  
  Functions to launch the Playwright Test CLI process with specific parameters and environment variables, collect outputs, parse test run results, and optionally merge JSON or blob reports for consolidated results [tests/playwright-test/playwright-test-fixtures.ts:124-184].

- The test runner's configuration coordinates snapshots, retries, reporters, and output directories as specified in the loaded config files like `playwright.config.ts`.

- Snapshot failures during assertions cause detailed output showing mismatches and enable rebase via CLI options.

---

## 7. Interactions Between Test Components: Natural Language to Code Entities

The diagram below bridges conceptual test suite components to their relevant code modules, showing how the test suite directories map to configuration files and shared fixtures:

### Test Suite Components to Code Modules

```mermaid
graph LR
  subgraph Tests_Directory
    PAGE["tests/page"]
    LIBRARY["tests/library"]
    PWTEST["tests/playwright-test"]
    MCP["tests/mcp"]
    INSTALL["tests/installation"]
    ELECTRON["tests/electron"]
    ANDROID["tests/android"]
    BIDI["tests/bidi"]
    WEBVIEW["tests/webview"]
    IMAGE["tests/image_tools"]
  end
  
  subgraph Shared_Fixtures
    COMMON_FIX["tests/config/commonFixtures.ts"]
    SERVER_FIX["tests/config/serverFixtures.ts"]
    PROXY_FIX["tests/config/proxy.ts"]
    TM_FIX["tests/config/testModeFixtures.ts"]
  end
  
  subgraph Configurations
    LIB_CONFIG["tests/library/playwright.config.ts"]
    BIDI_CONFIG["tests/bidi/playwright.config.ts"]
    PWTEST_CONFIG["tests/playwright-test/playwright.config.ts"]
    MCP_CONFIG["tests/mcp/playwright.config.ts"]
  end
  
  PAGE -->|Uses fixtures| COMMON_FIX
  LIBRARY -->|Uses fixtures| COMMON_FIX
  LIBRARY --> SERVER_FIX
  LIBRARY --> PROXY_FIX
  BIDI -->|Config| BIDI_CONFIG
  PWTEST -->|Config| PWTEST_CONFIG
  MCP -->|Config| MCP_CONFIG
  PAGE -->|Runs tests| PWTEST
  LIBRARY --> LIB_CONFIG
  PWTEST --> PWTEST_CONFIG
  
  COMMON_FIX -. Provides fixtures .-> PWTEST
  SERVER_FIX -. Provides test server .-> LIBRARY
  PROXY_FIX -. Provides proxy fixture .-> LIBRARY
  TM_FIX -. Provides test modes .-> PWTEST
```

Sources: 
- `tests/playwright-test/playwright-test-fixtures.ts:1-184`
- `tests/library/playwright.config.ts:1-126`
- `tests/bidi/playwright.config.ts:1-137`
- `tests/playwright-test/playwright.config.ts:1-63`
- `tests/config/commonFixtures.ts`
- `tests/config/serverFixtures.ts`
- `tests/config/testModeFixtures.ts`
- `tests/config/proxy.ts`

---

# Summary

- The Playwright test suite is segmented into specialized folders under `tests/` isolating distinct domains such as page APIs, library internals, test runner features, MCP server automation, BiDi protocol integration, platform-specific environments (Electron, Android, WebView), and image processing utilities.
- Shared fixtures housed in `tests/config` provide reusable setups like the local HTTP server, proxy infrastructure, and test mode variants, injected consistently across these test directories.
- Each test suite defines Playwright Test projects in `playwright.config.ts` files that specify the test directories, browser targets, snapshot pathing strategies, and test inclusion/exclusion rules.
- Snapshot testing applies a flexible path template system embedding browser or channel names to maintain per-browser snapshot fidelity.
- Tests in these suites can be run individually or collectively using the Playwright Test CLI with project filtering, facilitating CI integration and targeted validation.
- Core helper functions for inline test execution and subprocess launches are provided in fixtures like `playwright-test-fixtures.ts`.

This architecture ensures consistent, isolated, and cross-browser test coverage aligned with Playwright's diverse features and subsystems.

---

*End of 9.4 Test Suite Organization*

---

# References for further reading

- `tests/playwright-test/playwright-test-fixtures.ts` [1-184]()
- `tests/library/playwright.config.ts` [1-126]()
- `tests/bidi/playwright.config.ts` [1-137]()
- `tests/playwright-test/playwright.config.ts` [1-63]()
- `tests/config/commonFixtures.ts`
- `tests/config/serverFixtures.ts`
- `tests/config/testModeFixtures.ts`
- `tests/config/proxy.ts`
- `tests/library/proxy.spec.ts`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/src/test-api/class-fullconfig.md](docs/src/test-api/class-fullconfig.md)
- [docs/src/test-api/class-test.md](docs/src/test-api/class-test.md)
- [docs/src/test-api/class-testconfig.md](docs/src/test-api/class-testconfig.md)
- [docs/src/test-api/class-testoptions.md](docs/src/test-api/class-testoptions.md)
- [docs/src/test-api/class-testproject.md](docs/src/test-api/class-testproject.md)
- [docs/src/test-reporters-js.md](docs/src/test-reporters-js.md)
- [packages/injected/src/injectedScript.ts](packages/injected/src/injectedScript.ts)
- [packages/isomorphic/deviceDescriptorsSource.json](packages/isomorphic/deviceDescriptorsSource.json)
- [packages/playwright-core/ThirdPartyNotices.txt](packages/playwright-core/ThirdPartyNotices.txt)
- [packages/playwright-core/browsers.json](packages/playwright-core/browsers.json)
- [packages/playwright-core/src/client/browserContext.ts](packages/playwright-core/src/client/browserContext.ts)
- [packages/playwright-core/src/client/frame.ts](packages/playwright-core/src/client/frame.ts)
- [packages/playwright-core/src/client/locator.ts](packages/playwright-core/src/client/locator.ts)
- [packages/playwright-core/src/client/page.ts](packages/playwright-core/src/client/page.ts)
- [packages/playwright-core/src/server/browserContext.ts](packages/playwright-core/src/server/browserContext.ts)
- [packages/playwright-core/src/server/chromium/protocol.d.ts](packages/playwright-core/src/server/chromium/protocol.d.ts)
- [packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts](packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/frameDispatcher.ts](packages/playwright-core/src/server/dispatchers/frameDispatcher.ts)
- [packages/playwright-core/src/server/dispatchers/pageDispatcher.ts](packages/playwright-core/src/server/dispatchers/pageDispatcher.ts)
- [packages/playwright-core/src/server/dom.ts](packages/playwright-core/src/server/dom.ts)
- [packages/playwright-core/src/server/firefox/protocol.d.ts](packages/playwright-core/src/server/firefox/protocol.d.ts)
- [packages/playwright-core/src/server/frames.ts](packages/playwright-core/src/server/frames.ts)
- [packages/playwright-core/src/server/page.ts](packages/playwright-core/src/server/page.ts)
- [packages/playwright-core/src/server/types.ts](packages/playwright-core/src/server/types.ts)
- [packages/playwright-core/src/server/webkit/protocol.d.ts](packages/playwright-core/src/server/webkit/protocol.d.ts)
- [packages/playwright-core/src/utilsBundle.ts](packages/playwright-core/src/utilsBundle.ts)
- [packages/playwright-core/types/protocol.d.ts](packages/playwright-core/types/protocol.d.ts)
- [packages/playwright/src/common/configLoader.ts](packages/playwright/src/common/configLoader.ts)
- [packages/playwright/src/common/testType.ts](packages/playwright/src/common/testType.ts)
- [packages/playwright/types/test.d.ts](packages/playwright/types/test.d.ts)
- [tests/library/browsercontext-device.spec.ts](tests/library/browsercontext-device.spec.ts)
- [tests/library/browsercontext-pages.spec.ts](tests/library/browsercontext-pages.spec.ts)
- [tests/library/modernizr.spec.ts](tests/library/modernizr.spec.ts)
- [tests/playwright-test/config.spec.ts](tests/playwright-test/config.spec.ts)
- [utils/build/utilsBundleMapping.js](utils/build/utilsBundleMapping.js)
- [utils/generate_types/overrides-test.d.ts](utils/generate_types/overrides-test.d.ts)
- [utils/protocol-types-generator/index.js](utils/protocol-types-generator/index.js)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Playwright repository (`https://github.com/microsoft/playwright`). It serves as a technical reference for onboarding engineers to understand the implementation details, data flows, and major subsystems of the codebase.

---

## Protocol Layer

The protocol layer is the backbone of Playwright's client-server architecture. It defines the communication between the high-level SDK (client) and the browser automation engine (server).

### Channel

An abstract communication link between a `ChannelOwner` on the client side and a `Dispatcher` on the server side. It represents objects that can receive commands and emit events, enabling asynchronous and structured message passing.

- **Implementation:** `Channel` types and definitions are generated and found in files like `channels.d.ts` [packages/playwright-core/src/protocol/validator.ts:1-20]().
- **Details:** Channels validate messages against schemas and encapsulate RPC-like communication between front-end SDK instances and back-end implementations [packages/playwright-core/src/protocol/validator.ts:1-50]().

### Dispatcher

A server-side class that receives JSON-RPC-like commands over a channel, performs requested operations on the server side (e.g., on `Page` or `BrowserContext` objects), and returns results or emits events back.

- **Key classes:**  
  - `PageDispatcher` handles commands for `Page` objects and translates them into internal calls [packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:1-50]().  
  - `BrowserContextDispatcher` manages `BrowserContext` operations over the protocol [packages/playwright-core/src/server/dispatchers/browserContextDispatcher.ts:1-50]().  
  - `FrameDispatcher` manages operations on frame objects [packages/playwright-core/src/server/dispatchers/frameDispatcher.ts:1-50]().

### Validator

Generated code that ensures that incoming messages to the server strictly follow the protocol schema defined in `protocol.yml`. It performs type checking, validates enums, required fields, and array/object shapes to maintain contract integrity between client and server [packages/playwright-core/src/protocol/validator.ts:1-239]().

### SerializedValue

A serialization format used to transfer complex JavaScript objects, including `NaN`, `Infinity`, `BigInt`, `Error`, and circular references across client-server boundaries in Playwright [packages/playwright-core/src/server/page.ts:20-20]().

### Diagram: Protocol Entity Mapping

Illustrates how protocol definitions relate to generated code entities on client and server sides:

```mermaid
graph TD
    subgraph "DefinitionSpace"
        ProtocolYML["protocol.yml"]
    end

    subgraph "CodeEntitySpaceServer"
        PageDispatcher["PageDispatcher"]
        BrowserContextDispatcher["BrowserContextDispatcher"]
        FrameDispatcher["FrameDispatcher"]
    end

    subgraph "CodeEntitySpaceClient"
        PageChannelOwner["PageChannelOwner"]
        BrowserContextChannelOwner["BrowserContextChannelOwner"]
        FrameChannelOwner["FrameChannelOwner"]
        PageAPI["Page API"]
    end

    ProtocolYML -->|Defines methods and events| PageDispatcher
    ProtocolYML -->|Defines methods and events| BrowserContextDispatcher
    ProtocolYML -->|Defines methods and events| FrameDispatcher

    PageDispatcher -->|Implements server-side logic| PageAPI
    BrowserContextDispatcher -->|Implements server-side logic| BrowserContextChannelOwner
    FrameDispatcher -->|Implements server-side logic| FrameChannelOwner

    ProtocolYML -->|Generates| PageChannelOwner
    ProtocolYML -->|Generates| BrowserContextChannelOwner
    ProtocolYML -->|Generates| FrameChannelOwner

    PageChannelOwner -->|Implements| PageAPI
```

**Sources:** [packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:1-50](), [packages/playwright-core/src/protocol/validator.ts:1-239]()

---

## Core Automation Concepts

### BrowserContext

An isolated browsing session within a `Browser` instance. It maintains separate cookies, caches, local storage, permissions, and other state. Each `BrowserContext` includes an event system to track pages, requests, responses, dialogs, etc. [packages/playwright-core/src/server/browserContext.ts:90-159]().

- **Server class:** `BrowserContext` — a subclass of `SdkObject` that orchestrates network routing, tracing, request interception, and dialog management [packages/playwright-core/src/server/browserContext.ts:90-138]().
- **Client class:** `BrowserContext` managing event emitters and remote communication [packages/playwright-core/src/client/browserContext.ts:64-110]().

### FrameManager

Server-side manager tracking the hierarchy and lifecycle of frames in a page. It handles frame attachment, detachment, navigation events, and maintains a map (`_frames`) of all frames currently active [packages/playwright-core/src/server/frames.ts:119-191]().

- **Key class:** `FrameManager` [packages/playwright-core/src/server/frames.ts:119-131]()
- **Responsibilities:**  
  - Allocates frame sequence numbers [packages/playwright-core/src/server/frames.ts:133-135]().  
  - Manages main frame dummy creation [packages/playwright-core/src/server/frames.ts:137-140]().  
  - Tracks frame events and propagates them to `Page` and `BrowserContext` [packages/playwright-core/src/server/frames.ts:186-187]().

### Actionability Checks

Before performing any action (such as `click`, `fill`, `hover`), Playwright runs a series of checks via `dom.ts` to ensure the element is actionable (visible, enabled, stable, not obscured, attached to DOM, and hit-testable) using `ProgressController` and retry logic [packages/playwright-core/src/server/dom.ts:41-53]().

### Locator

A robust selector abstraction representing queries for elements. Unlike `ElementHandle`, which refers to a concrete element at a point in time, a `Locator` re-evaluates the selector before every action, enabling auto-wait and resilient element targeting [packages/playwright/types/test.d.ts:18-19]().

**Sources:** [packages/playwright-core/src/server/browserContext.ts:90-159](), [packages/playwright-core/src/server/frames.ts:119-191](), [packages/playwright-core/src/server/dom.ts:41-53](), [packages/playwright/types/test.d.ts:18-19]()

---

## Test Runner (Playwright Test)

### Fixture

Defines a test environment resource (e.g., `browser`, `context`, `page`, or `request`) injected into tests via dependency injection. Fixtures can be test-scoped or worker-scoped [packages/playwright/types/test.d.ts:60-70]().

### Project

Logical grouping of tests sharing configuration such as browser type, device emulation, or environment settings (`TestProject` interface) [packages/playwright/types/test.d.ts:115-171]().

### Reporter

Plugin interface receiving detailed test lifecycle event streams, used for output formatting (terminal, JSON, HTML, Blob) [packages/playwright/types/test.d.ts:21-58]().

**Sources:** [packages/playwright/types/test.d.ts:21-171]()

---

## Browser Patching & Protocols

### Juggler Protocol

Playwright's custom automation protocol for Firefox builds patched by Playwright, exposing automation APIs missing from unmodified Firefox [packages/playwright-core/src/server/firefox/protocol.d.ts:1-50]().

### Playwright WebKit Protocol

An extended version of the WebKit Inspector Protocol that supports Playwright-specific needs such as accessibility tree extraction, network interception, and detailed page control [packages/playwright-core/src/server/webkit/protocol.d.ts:1-214]().

### Browser Registry

Central configuration (`browsers.json`) describing supported browsers, revisions, versions, and install behavior used by the Registry class to download and manage binaries [packages/playwright-core/browsers.json:1-52]().

**Sources:** [packages/playwright-core/browsers.json:1-52](), [packages/playwright-core/src/server/firefox/protocol.d.ts:1-50](), [packages/playwright-core/src/server/webkit/protocol.d.ts:1-214]()

---

## Data Flow: Interaction Lifecycle

Diagram detailing the flow of a typical user interaction (e.g., `page.click('button')`) from test code through client SDK, protocol, dispatcher, and browser delegate.

```mermaid
sequenceDiagram
    participant User as "Test Code"
    participant Client as "Page (Client API)"
    participant Connection as "Protocol (JSON-RPC)"
    participant Dispatcher as "PageDispatcher (Server)"
    participant ServerPage as "Page (Server Object)"
    participant FrameMgr as "FrameManager"
    participant Delegate as "PageDelegate"

    User->>Client: page.click('button')
    Client->>Connection: sendMessage('click', {selector: 'button'})
    Connection->>Dispatcher: onMessage('click', ...)
    Dispatcher->>ServerPage: click('button')
    ServerPage->>FrameMgr: waitForSignalsFromAction(progress, action)
    FrameMgr->>Delegate: inputActionEpilogue()
    Delegate-->>User: Action Done
```

**Sources:** [packages/playwright-core/src/server/dispatchers/pageDispatcher.ts:1-50](), [packages/playwright-core/src/server/frames.ts:119-191](), [packages/playwright-core/src/server/page.ts:59-112]()

---

## Abbreviations & Jargon

| Term | Definition | Code Pointer |
|---|---|---|
| **CDP** | Chrome DevTools Protocol, used by Chromium-based browsers for automation. | [packages/playwright-core/src/server/chromium/protocol.d.ts:1-50]() |
| **MCP** | Model Context Protocol: an AI-agent friendly protocol server exposing structured accessibility snapshots. | [README.md:159-180]() |
| **HAR** | HTTP Archive format: Playwright supports recording and replay of network traffic as HAR files. | [packages/playwright-core/src/client/harRouter.ts:1-40]() |
| **Artifacts** | Generated files during a test run, including traces, videos, screenshots, logs. | [packages/playwright-core/src/server/artifact.ts:1-30]() |
| **Injected Script** | JavaScript code dynamically injected into the browser page to enable internal operations. | [packages/playwright-core/src/server/dom.ts:25-26]() |
| **Aria Snapshot** | YAML-based accessibility tree representation used for accessibility assertions and snapshots. | [packages/playwright-core/src/server/frames.ts:19-20]() |
| **Trace Viewer** | Interactive UI tool to analyze collected traces post-test execution. | [README.md:88-90]() |
| **UI Mode** | Interactive test development mode with live trace data and diagnostics display. | [README.md:145-151]() |
| **BrowserContext** | Isolated browser session with individual state and network control. | [packages/playwright-core/src/server/browserContext.ts:90-140]() |
| **FrameManager** | Manages frames and navigation lifecycle inside a page. | [packages/playwright-core/src/server/frames.ts:119-191]() |
| **Locator** | Selector abstraction supporting auto-wait and re-evaluation on every action. | [packages/playwright/types/test.d.ts:18-18]() |
| **Fixture** | Test environment setup resources injected into test scopes, e.g., context, page, request. | [packages/playwright/types/test.d.ts:60-70]() |
| **Project** | Configuration grouping in Playwright Test controlling different test setups. | [packages/playwright/types/test.d.ts:115-171]() |

**Sources:** [README.md:88-180](), [packages/playwright-core/src/server/browserContext.ts:90-140](), [packages/playwright-core/src/server/frames.ts:119-191](), [packages/playwright/types/test.d.ts:18-171]()

---

## Diagram: Mapping Natural Language Terms to Code Entities

```mermaid
graph LR
    BrowserContextTerm["BrowserContext"] -->|server| BrowserContextClass[BrowserContext class]
    BrowserContextTerm -->|dispatcher| BrowserContextDispatcher[BrowserContextDispatcher]
    BrowserContextClass -->|file| browserContextTS[server/browserContext.ts]

    PageTerm["Page"] -->|server| PageClass[Page class]
    PageTerm -->|dispatcher| PageDispatcher[PageDispatcher]
    PageClass -->|file| pageTS[server/page.ts]

    FrameManagerTerm["FrameManager"] --> FrameManagerClass[FrameManager class]
    FrameManagerClass -->|file| framesTS[server/frames.ts]

    LocatorTerm["Locator"] --> LocatorType[Locator type alias]
    LocatorType -->|file| testTypesDTS[types/test.d.ts]

    TestProjectTerm["TestProject"] --> TestProjectDef[TestProject Interface]
    TestProjectDef -->|file| testTypesDTS

    ReporterTerm["Reporter"] --> ReporterTypes[Reporter types and implementations]
    ReporterTypes -->|file| testTypesDTS

    ChannelTerm["Channel"] --> ChannelTypes[Channel types generated]
    ChannelTypes -->|file| protocolValidatorTS[protocol/validator.ts]

    DispatcherTerm["Dispatcher"] --> DispatcherClasses[Dispatcher classes]
    DispatcherClasses -->|files| serverDispatchersFolder[server/dispatchers/]

    JugglerTerm["Juggler"] --> JugglerProtocol[Firefox Juggler protocol types]
    JugglerProtocol -->|file| firefoxProtocolDTS[server/firefox/protocol.d.ts]

    WebKitProtocolTerm["WebKit Protocol"] --> WebKitProtocol[WebKit Inspector and Playwright extensions]
    WebKitProtocol -->|file| webkitProtocolDTS[server/webkit/protocol.d.ts]

    BrowserRegistryTerm["Browser Registry"] --> BrowsersJson[browsers.json]
```

**Sources:** [packages/playwright-core/browsers.json:1-52](), [packages/playwright-core/src/server/browserContext.ts:90-159](), [packages/playwright-core/src/server/frames.ts:119-191](), [packages/playwright-core/src/server/page.ts:59-154](), [packages/playwright-core/src/protocol/validator.ts:1-239](), [packages/playwright/types/test.d.ts:18-171]()