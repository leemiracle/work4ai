# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Herebyfile.mjs](Herebyfile.mjs)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ng-schematics/package.json](packages/ng-schematics/package.json)
- [packages/puppeteer-core/package.json](packages/puppeteer-core/package.json)
- [packages/puppeteer-core/src/revisions.ts](packages/puppeteer-core/src/revisions.ts)
- [packages/puppeteer/package.json](packages/puppeteer/package.json)
- [packages/testserver/package.json](packages/testserver/package.json)
- [test/CanaryTestExpectations.json](test/CanaryTestExpectations.json)
- [test/TestExpectations.json](test/TestExpectations.json)
- [test/installation/package.json](test/installation/package.json)
- [test/package.json](test/package.json)
- [tools/build_daily_comment.mjs](tools/build_daily_comment.mjs)
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/download_chrome_canary.mjs](tools/download_chrome_canary.mjs)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/get_deprecated_version_range.mjs](tools/get_deprecated_version_range.mjs)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [tools/update_browser_revision.mjs](tools/update_browser_revision.mjs)
- [versions.json](versions.json)

</details>



This document provides a high-level introduction to the Puppeteer project, its purpose, architecture, and core components. Puppeteer is a JavaScript library that provides a high-level API to control Chrome or Firefox over the [DevTools Protocol](https://chromedevtools.github.io/devtools-protocol/) or [WebDriver BiDi](https://pptr.dev/webdriver-bidi) [README.md:8-10](). 

For detailed information about core terminology and abstractions (`Browser`, `Page`, `Frame`, `Target`, `ExecutionContext`), see [Key Concepts](#1.1). For details on the monorepo layout, package organization, workspace dependencies, and root-level configuration files, see [Repository Structure](#1.2).

## High-Level Architecture and Purpose

Puppeteer abstracts low-level automation protocols into intuitive JavaScript classes. By default, it runs browsers in headless mode [README.md:11](), but it can also be configured for headful operation. 

The repository is structured as a monorepo containing publishable libraries (`puppeteer`, `puppeteer-core`, `@puppeteer/browsers`, `@puppeteer/ng-schematics`) as well as internal tooling and tests [package.json:206-213]().

### Monorepo Layout and Code Entities

Title: Monorepo Workspace and Package Entities
```mermaid
graph TD
    Root["RootWorkspace<br/>package.json"] --> PuppeteerPkg["PuppeteerPackage<br/>packages/puppeteer"]
    Root --> CorePkg["PuppeteerCorePackage<br/>packages/puppeteer-core"]
    Root --> BrowsersPkg["BrowsersPackage<br/>packages/browsers"]
    Root --> SchematicsPkg["NgSchematicsPackage<br/>packages/ng-schematics"]
    Root --> TestServer["TestServer<br/>packages/testserver"]
    
    PuppeteerPkg -.-> CorePkg
    PuppeteerPkg -.-> BrowsersPkg
    CorePkg -.-> BrowsersPkg
```
Sources: [package.json:206-213](), [packages/puppeteer/package.json:139-141](), [packages/puppeteer-core/package.json:151-151]()

## Key Features and Protocols

Puppeteer supports dual protocol execution across multiple browser engines:
- **Chrome DevTools Protocol (CDP)**: Used for deep Chromium-specific automation and debugging.
- **WebDriver BiDi**: Used for cross-browser support, including Firefox and modern Chrome engines.

### Protocol and Browser Management Mapping

Title: Protocol and Browser Management Code Entities
```mermaid
graph TB
    subgraph "Core Modules"
    Revisions["RevisionsConfig<br/>packages/puppeteer-core/src/revisions.ts"]
    Versions["VersionHistory<br/>versions.json"]
    Config["RootPackageConfig<br/>package.json"]
    end

    subgraph "Execution Protocols"
    CDPImpl["CDP Protocol Handler<br/>packages/puppeteer-core"]
    BiDiImpl["WebDriver BiDi Handler<br/>packages/puppeteer-core"]
    end

    Versions --> Revisions
    Config --> CDPImpl
    Config --> BiDiImpl
    Revisions --> CDPImpl
    Revisions --> BiDiImpl
```
Sources: [packages/puppeteer-core/src/revisions.ts:10-14](), [versions.json:1-10](), [package.json:43-146]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/index.md](docs/api/index.md)
- [docs/api/puppeteer.browser.md](docs/api/puppeteer.browser.md)
- [docs/api/puppeteer.browsercontext.md](docs/api/puppeteer.browsercontext.md)
- [docs/api/puppeteer.elementhandle.md](docs/api/puppeteer.elementhandle.md)
- [docs/api/puppeteer.frame.md](docs/api/puppeteer.frame.md)
- [docs/api/puppeteer.jshandle.md](docs/api/puppeteer.jshandle.md)
- [docs/api/puppeteer.jshandle.remoteobject.md](docs/api/puppeteer.jshandle.remoteobject.md)
- [docs/api/puppeteer.page.md](docs/api/puppeteer.page.md)
- [packages/puppeteer-core/src/api/Browser.ts](packages/puppeteer-core/src/api/Browser.ts)
- [packages/puppeteer-core/src/api/BrowserContext.ts](packages/puppeteer-core/src/api/BrowserContext.ts)
- [packages/puppeteer-core/src/api/ElementHandle.ts](packages/puppeteer-core/src/api/ElementHandle.ts)
- [packages/puppeteer-core/src/api/Frame.ts](packages/puppeteer-core/src/api/Frame.ts)
- [packages/puppeteer-core/src/api/JSHandle.ts](packages/puppeteer-core/src/api/JSHandle.ts)
- [packages/puppeteer-core/src/api/Page.ts](packages/puppeteer-core/src/api/Page.ts)
- [packages/puppeteer-core/src/bidi/Browser.ts](packages/puppeteer-core/src/bidi/Browser.ts)
- [packages/puppeteer-core/src/bidi/BrowserContext.ts](packages/puppeteer-core/src/bidi/BrowserContext.ts)
- [packages/puppeteer-core/src/bidi/Frame.ts](packages/puppeteer-core/src/bidi/Frame.ts)
- [packages/puppeteer-core/src/bidi/Page.ts](packages/puppeteer-core/src/bidi/Page.ts)
- [packages/puppeteer-core/src/cdp/Browser.ts](packages/puppeteer-core/src/cdp/Browser.ts)
- [packages/puppeteer-core/src/cdp/BrowserContext.ts](packages/puppeteer-core/src/cdp/BrowserContext.ts)
- [packages/puppeteer-core/src/cdp/Page.ts](packages/puppeteer-core/src/cdp/Page.ts)
- [packages/puppeteer-core/src/common/EventEmitter.ts](packages/puppeteer-core/src/common/EventEmitter.ts)
- [packages/puppeteer-core/src/common/util.ts](packages/puppeteer-core/src/common/util.ts)
- [packages/puppeteer-core/src/node/PipeTransport.ts](packages/puppeteer-core/src/node/PipeTransport.ts)

</details>



This document explains the core terminology and architectural abstractions in Puppeteer: `Browser`, `BrowserContext`, `Target`, `Page`, `Frame`, and `ExecutionContext` (or `Realm`). It details their relationships, responsibilities, and how they bridge the gap between high-level browser automation commands and low-level protocol events.

## Core Abstraction Hierarchy

Puppeteer models browser automation as a strict containment hierarchy. At the top sits the `Browser` instance, which encapsulates user data separation via `BrowserContext` objects. Each context contains multiple `Target` entities (such as pages, workers, or extensions), which in turn correspond to `Page` instances containing tree-structured `Frame` objects and JavaScript `Realm` / `ExecutionContext` environments.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Browser["Browser<br/>(CdpBrowser / BidiBrowser)"]
        BrowserContext["BrowserContext<br/>(CdpBrowserContext / BidiBrowserContext)"]
        Target["Target<br/>(PageTarget / WorkerTarget)"]
        Page["Page<br/>(CdpPage / BidiPage)"]
        Frame["Frame<br/>(CdpFrame / BidiFrame)"]
        Realm["Realm / ExecutionContext<br/>(IsolatedWorld / BidiFrameRealm)"]
    end
    
    Browser -->|"contains"| BrowserContext
    BrowserContext -->|"manages"| Target
    Target -->|"exposes"| Page
    Page -->|"contains root"| Frame
    Frame -->|"has subframes"| Frame
    Frame -->|"hosts"| Realm
```

Sources: [packages/puppeteer-core/src/api/Browser.ts:34-37](), [packages/puppeteer-core/src/api/Page.ts:86-125](), [packages/puppeteer-core/src/api/Frame.ts:9-44]()

---

## Browser and BrowserContext

### `Browser`
The `Browser` class (`CdpBrowser` or `BidiBrowser`) represents a running browser instance connected via CDP or WebDriver BiDi. It is responsible for launching or connecting to the browser process, managing global browser events (such as target creation or disconnection), and provisioning `BrowserContext` instances.

- **Definition:** [packages/puppeteer-core/src/api/Browser.ts:163-221]()
- **CDP Implementation:** [packages/puppeteer-core/src/cdp/Browser.ts:71-126]()
- **BiDi Implementation:** [packages/puppeteer-core/src/bidi/Browser.ts:62-147]()

### `BrowserContext`
A `BrowserContext` (`CdpBrowserContext` or `BidiBrowserContext`) represents an individual user session or incognito profile within a `Browser`. Each context maintains completely isolated storage (cookies, `localStorage`, cache). When a browser launches, a default context is automatically created, and additional isolated contexts can be spawned via `browser.createBrowserContext()`.

- **Definition:** [docs/api/index.md:56-74]()
- **CDP Context Management:** [packages/puppeteer-core/src/cdp/Browser.ts:189-201]()

```mermaid
graph LR
    subgraph "Browser Abstraction"
        B["Browser"]
        BC1["Default BrowserContext"]
        BC2["Incognito BrowserContext"]
        T1["Target 1 (Page)"]
        T2["Target 2 (Page)"]
        T3["Target 3 (Incognito Page)"]
    end
    
    B --> BC1
    B --> BC2
    BC1 --> T1
    BC1 --> T2
    BC2 --> T3
```

Sources: [packages/puppeteer-core/src/api/Browser.ts:34-37](), [packages/puppeteer-core/src/cdp/Browser.ts:189-201](), [docs/api/index.md:56-74]()

---

## Target

A `Target` represents a distinct automation target within the browser, such as a tab, an iframe, a background page, a service worker, or a WebWorker. Targets receive events when their inspection state changes (`TargetCreated`, `TargetDestroyed`, `TargetChanged`).

Depending on the underlying entity, Puppeteer instantiates specific target subclasses (`PageTarget`, `WorkerTarget`, `DevToolsTarget`, or `OtherTarget`). The `Target` abstraction acts as the bridge that maps raw protocol target information into high-level Puppeteer objects like `Page` or `WebWorker`.

```mermaid
graph TD
    subgraph "Target Subclasses"
        BaseTarget["Target (Abstract)"]
        PageTarget["PageTarget<br/>(Tabs/Windows)"]
        WorkerTarget["WorkerTarget<br/>(ServiceWorkers/WebWorkers)"]
        OtherTarget["OtherTarget<br/>(Extensions/Oopifs)"]
    end
    
    BaseTarget --> PageTarget
    BaseTarget --> WorkerTarget
    BaseTarget --> OtherTarget
```

Sources: [packages/puppeteer-core/src/api/Target.ts](), [packages/puppeteer-core/src/cdp/Target.ts:50-57]()

---

## Page

The `Page` class (`CdpPage` or `BidiPage`) provides methods to interact with a single tab or extension background page. A single `Browser` instance can manage multiple `Page` instances across one or more `BrowserContext` instances.

### Key Responsibilities
- **Navigation:** Managing `page.goto()`, history, and lifecycle events (`load`, `DOMContentLoaded`).
- **Input Simulation:** Exposing `page.keyboard`, `page.mouse`, and `page.touchscreen`.
- **Emulation:** Overriding viewports, user agents, geolocation, network conditions, and device metrics.
- **Event Dispatching:** Emitting events for console logs, dialogs, web workers, and request lifecycles.

```mermaid
graph TD
    subgraph "Page Composition"
        Page["CdpPage / BidiPage"]
        Keyboard["Keyboard"]
        Mouse["Mouse"]
        Touchscreen["Touchscreen"]
        Coverage["Coverage"]
        Tracing["Tracing"]
        MainFrame["BidiFrame / CdpFrame (Main)"]
    end
    
    Page --> Keyboard
    Page --> Mouse
    Page --> Touchscreen
    Page --> Coverage
    Page --> Tracing
    Page --> MainFrame
```

Sources: [packages/puppeteer-core/src/api/Page.ts:129-183](), [packages/puppeteer-core/src/cdp/Page.ts:119-140](), [packages/puppeteer-core/src/bidi/Page.ts:84-93]()

---

## Frame

Every `Page` contains at least one root `Frame` and may contain child frames corresponding to HTML `<iframe>` elements or nested browsing contexts. The `Frame` class (`CdpFrame` or `BidiFrame`) encapsulates DOM manipulation, script injection, and navigation within a specific frame context.

```mermaid
graph TD
    subgraph "Frame Tree Structure"
        RootFrame["CdpFrame / BidiFrame (Main Frame)"]
        Child1["CdpFrame / BidiFrame (iframe 1)"]
        Child2["CdpFrame / BidiFrame (iframe 2)"]
        SubChild["CdpFrame / BidiFrame (nested iframe)"]
    end
    
    RootFrame --> Child1
    RootFrame --> Child2
    Child1 --> SubChild
```

Sources: [packages/puppeteer-core/src/api/Frame.ts:1-44](), [packages/puppeteer-core/src/bidi/Frame.ts:62-114]()

---

## ExecutionContext and Realm

JavaScript execution in Puppeteer takes place inside an `ExecutionContext` (CDP) or `Realm` (`BidiFrameRealm` / `IsolatedWorld`). 

### Isolated Worlds
To prevent page scripts from interfering with Puppeteer's automation scripts (and vice versa), Puppeteer evaluates automation helpers inside an *isolated world* (or isolated realm). 
- **Main World:** The execution environment shared by the page's own scripts.
- **Isolated World:** A separate JavaScript global environment scoped to the frame where Puppeteer injects internal utility scripts, query selectors, and evaluation expressions.

```mermaid
graph TD
    subgraph "Realm / ExecutionContext Architecture"
        Frame["BidiFrame / CdpFrame"]
        MainWorld["Main Realm / World<br/>(Page scripts execute here)"]
        IsolatedWorld["Isolated Realm / World<br/>(Puppeteer automation scripts execute here)"]
    end
    
    Frame --> MainWorld
    Frame --> IsolatedWorld
```

Sources: [packages/puppeteer-core/src/bidi/Frame.ts:95-108](), [packages/puppeteer-core/src/cdp/IsolatedWorld.ts](), [packages/puppeteer-core/src/api/ElementHandle.ts:132-150]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mocharc.js](.mocharc.js)
- [.npmrc](.npmrc)
- [.prettierignore](.prettierignore)
- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/browsers/.mocharc.js](packages/browsers/.mocharc.js)
- [packages/ng-schematics/.mocharc.js](packages/ng-schematics/.mocharc.js)
- [packages/ng-schematics/package.json](packages/ng-schematics/package.json)
- [packages/puppeteer-core/package.json](packages/puppeteer-core/package.json)
- [packages/puppeteer-core/src/revisions.ts](packages/puppeteer-core/src/revisions.ts)
- [packages/puppeteer/package.json](packages/puppeteer/package.json)
- [packages/testserver/package.json](packages/testserver/package.json)
- [test/CanaryTestExpectations.json](test/CanaryTestExpectations.json)
- [test/TestExpectations.json](test/TestExpectations.json)
- [test/installation/.mocharc.js](test/installation/.mocharc.js)
- [test/installation/package.json](test/installation/package.json)
- [test/package.json](test/package.json)
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [tsconfig.base.json](tsconfig.base.json)
- [versions.json](versions.json)
- [website/src/css/custom.css](website/src/css/custom.css)

</details>



This page describes the monorepo layout, package organization, workspace dependencies, and root-level configuration files (`tsconfig.base.json`, `eslint.config.mjs`, `.npmrc`, package configuration) that govern the Puppeteer codebase.

## Monorepo Layout & Package Organization

Puppeteer is organized as a monorepo managed via npm workspaces [package.json:206-213](). The repository contains publishable core/utility packages, development tools, testing utilities, and documentation components.

```mermaid
graph TD
    Root["puppeteer-repo<br/>package.json"] --> Pkg["packages/*"]
    Root --> Test["test/<br/>test/installation/"]
    Root --> Tools["tools/*"]
    
    Pkg --> Puppeteer["puppeteer<br/>packages/puppeteer"]
    Pkg --> PuppeteerCore["puppeteer-core<br/>packages/puppeteer-core"]
    Pkg --> Browsers["@puppeteer/browsers<br/>packages/browsers"]
    Pkg --> NgSchematics["@puppeteer/ng-schematics<br/>packages/ng-schematics"]
    Pkg --> TestServer["@pptr/testserver<br/>packages/testserver"]
    
    Tools --> Docgen["@puppeteer/docgen<br/>tools/docgen"]
    Tools --> MochaRunner["mocha-runner<br/>tools/mocha-runner"]
    Tools --> Eslint["eslint<br/>tools/eslint"]

    PuppeteerCore -->|"depends on"| Browsers
    Puppeteer -->|"depends on"| PuppeteerCore
    Puppeteer -->|"depends on"| Browsers
```

Sources: [package.json:206-213](), [packages/puppeteer-core/package.json:1-167](), [packages/puppeteer/package.json:1-145]()

### Package Responsibilities and Entry Points

| Package | Purpose | Main Entry Point |
|---------|---------|------------------|
| `puppeteer` | High-level API with automatic browser installation and CLI tools | `packages/puppeteer/lib/puppeteer/puppeteer.js` [packages/puppeteer/package.json:13]() |
| `puppeteer-core` | Core automation API without automatic browser downloading | `packages/puppeteer-core/lib/puppeteer/puppeteer-core.js` [packages/puppeteer-core/package.json:12]() |
| `@puppeteer/browsers` | Browser download, installation, cache management, and launch utilities | `packages/browsers/lib/main.js` |
| `@puppeteer/ng-schematics` | Angular schematics and integration tools for Puppeteer | `packages/ng-schematics/lib/schematics/collection.json` [packages/ng-schematics/package.json:71]() |
| `@pptr/testserver` | Local HTTP/HTTPS test server for suite integration | `packages/testserver/lib/index.js` [packages/testserver/package.json:6]() |

Sources: [packages/puppeteer/package.json:12-21](), [packages/puppeteer-core/package.json:12-21](), [packages/ng-schematics/package.json:71-72]()

## Workspace Dependencies

Workspace dependencies are orchestrated via root npm workspaces, linking packages together [package.json:206-213](). Each package defines its own internal and external dependencies in its respective `package.json`.

```mermaid
graph TD
    WorkspaceRoot["package.json<br/>workspaces"] --> PkgPuppeteer["packages/puppeteer<br/>package.json"]
    WorkspaceRoot --> PkgCore["packages/puppeteer-core<br/>package.json"]
    WorkspaceRoot --> PkgBrowsers["packages/browsers<br/>package.json"]
    
    PkgPuppeteer -->|"depends on"| PkgCore
    PkgPuppeteer -->|"depends on"| PkgBrowsers
    PkgCore -->|"depends on"| PkgBrowsers
    PkgCore -->|"uses"| Protocol["devtools-protocol<br/>chromium-bidi"]
```

Sources: [package.json:206-213](), [packages/puppeteer/package.json:134-141](), [packages/puppeteer-core/package.json:150-157]()

Sources: [package.json:206-213](), [packages/puppeteer/package.json:134-141](), [packages/puppeteer-core/package.json:150-157]()

## Root-Level Configuration Files

The repository root houses several critical configuration files governing TypeScript compilation, linting, formatting, and package resolution.

### Configuration Overview

```mermaid
graph TD
    RootConfig["Root Directory"] --> TS["tsconfig.base.json<br/>Shared TypeScript Options"]
    RootConfig --> ESLint["eslint.config.mjs<br/>Flat ESLint Rules"]
    RootConfig --> NPMrc[".npmrc<br/>Workspace & Registry Config"]
    RootConfig --> PkgJson["package.json<br/>Wireit Tasks & Workspaces"]
```

Sources: [package.json:1-214]()

### TypeScript Configuration (`tsconfig.base.json`)
The root TypeScript setup establishes strict compilation boundaries, target ECMAScript versions, module resolution rules (`NodeNext`), and shared compiler options extended by each package's individual `tsconfig.json`.

Sources: [package.json:1-214]()

### Linting & Formatting (`eslint.config.mjs`, `.prettierignore`)
ESLint 9 flat configuration (`eslint.config.mjs`) coordinates lint rules across all workspace packages, integrating TypeScript ESLint (`typescript-eslint`) and custom rules defined in `tools/eslint/`. Prettier handles formatting constraints enforced via root scripts `npm run lint` and `npm run format`.

Sources: [package.json:16-23](), [package.json:171]()

### Package Management (`.npmrc`)
The `.npmrc` configuration file ensures correct hoist settings, strict peer dependency resolution, and workspace linking behaviors across npm installations.

Sources: [package.json:1-214]()

## Build System & Wireit Orchestration

Task execution and incremental builds across the monorepo are orchestrated using **Wireit**, configured directly inside the root and package `package.json` files [package.json:44-153]().

```mermaid
graph TD
    RootBuild["npm run build<br/>package.json wireit.build"] --> BrowsersBuild["packages/browsers:build"]
    RootBuild --> CoreBuild["packages/puppeteer-core:build"]
    RootBuild --> PuppeteerBuild["packages/puppeteer:build"]
    RootBuild --> TestServerBuild["packages/testserver:build"]
    RootBuild --> ToolsBuild["build:tools"]
    
    ToolsBuild --> DocgenBuild["tools/docgen:build"]
    ToolsBuild --> MochaRunnerBuild["tools/mocha-runner:build"]
    ToolsBuild --> EslintBuild["tools/eslint:build"]
```

Sources: [package.json:44-64]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/index.md](docs/api/index.md)
- [docs/api/puppeteer.elementhandle.md](docs/api/puppeteer.elementhandle.md)
- [docs/api/puppeteer.frame.md](docs/api/puppeteer.frame.md)
- [docs/api/puppeteer.page.md](docs/api/puppeteer.page.md)
- [packages/puppeteer-core/src/api/ElementHandle.ts](packages/puppeteer-core/src/api/ElementHandle.ts)
- [packages/puppeteer-core/src/api/Frame.ts](packages/puppeteer-core/src/api/Frame.ts)
- [packages/puppeteer-core/src/api/Page.ts](packages/puppeteer-core/src/api/Page.ts)
- [packages/puppeteer-core/src/api/api.ts](packages/puppeteer-core/src/api/api.ts)
- [packages/puppeteer-core/src/bidi/Frame.ts](packages/puppeteer-core/src/bidi/Frame.ts)
- [packages/puppeteer-core/src/bidi/Page.ts](packages/puppeteer-core/src/bidi/Page.ts)
- [packages/puppeteer-core/src/cdp/Page.ts](packages/puppeteer-core/src/cdp/Page.ts)
- [packages/puppeteer-core/src/common/util.ts](packages/puppeteer-core/src/common/util.ts)

</details>



This document provides an overview of Puppeteer's architectural layers, focusing on the dual-protocol design that enables browser automation through both Chrome DevTools Protocol (CDP) and WebDriver BiDi. It covers the abstract API layer, protocol implementations, and core architectural patterns.

For details on specific subsystems, see:
- [Page and Frame APIs](#2.1) for navigation and frame management
- [Browser and Context Management](#2.2) for browser lifecycle, contexts, and targets
- [Element Interaction](#2.3) for DOM element handles, locators, and input simulation
- [Network and Request Handling](#2.4) for request interception and monitoring
- [Protocol Implementations](#2.5) for CDP vs WebDriver BiDi differences and transport layers
- [JavaScript Execution and Realms](#2.6) for code evaluation and isolated worlds
- [Instrumentation: Coverage, Tracing, and Accessibility](#2.7) for code coverage, performance tracing, and accessibility trees
- [Utilities and Internal Infrastructure](#2.8) for event emitters, deferred promises, and decorators

## Layered Architecture

Puppeteer's architecture is organized into distinct layers that enable protocol-independent browser automation:

Title: "Puppeteer Layered Architecture"
```mermaid
graph TB
    subgraph "Layer 1: Public API"
        Browser["Browser<br/>packages/puppeteer-core/src/api/Browser.ts"]
        BrowserContext["BrowserContext<br/>packages/puppeteer-core/src/api/BrowserContext.ts"]
        Page["Page<br/>packages/puppeteer-core/src/api/Page.ts"]
        Frame["Frame<br/>packages/puppeteer-core/src/api/Frame.ts"]
        ElementHandle["ElementHandle<br/>packages/puppeteer-core/src/api/ElementHandle.ts"]
    end
    
    subgraph "Layer 2: Protocol Implementations"
        CdpBrowser["CdpBrowser<br/>packages/puppeteer-core/src/cdp/Browser.ts"]
        CdpPage["CdpPage<br/>packages/puppeteer-core/src/cdp/Page.ts"]
        CdpFrame["CdpFrame<br/>packages/puppeteer-core/src/cdp/Frame.ts"]
        BidiBrowser["BidiBrowser<br/>packages/puppeteer-core/src/bidi/Browser.ts"]
        BidiPage["BidiPage<br/>packages/puppeteer-core/src/bidi/Page.ts"]
        BidiFrame["BidiFrame<br/>packages/puppeteer-core/src/bidi/Frame.ts"]
    end
    
    subgraph "Layer 3: Protocol Communication"
        CDPSession["CDPSession<br/>packages/puppeteer-core/src/api/CDPSession.ts"]
        BidiConnection["BiDi Connection<br/>packages/puppeteer-core/src/bidi/Core"]
    end
    
    Browser --> CdpBrowser
    Browser --> BidiBrowser
    Page --> CdpPage
    Page --> BidiPage
    Frame --> CdpFrame
    Frame --> BidiFrame
    
    CdpBrowser --> CDPSession
    CdpPage --> CDPSession
    BidiBrowser --> BidiConnection
    BidiPage --> BidiConnection
```

**Sources:** [packages/puppeteer-core/src/api/Page.ts:709-2456](), [packages/puppeteer-core/src/cdp/Page.ts:123-1283](), [packages/puppeteer-core/src/bidi/Page.ts:76-1097](), [packages/puppeteer-core/src/api/Browser.ts:239-631]()

## Dual-Protocol Architecture

Puppeteer supports two primary protocols simultaneously, allowing users to choose based on target browser requirements and feature sets.

Title: "Protocol Selection and Routing"
```mermaid
graph TB
    UserCode["User Code<br/>packages/puppeteer-core/src/api/Page.ts"]
    
    subgraph "Protocol Routing"
        AbstractPage["Page"]
        Decision{{"Protocol"}}
    end
    
    subgraph "CDP Backend"
        CdpPage["CdpPage<br/>packages/puppeteer-core/src/cdp/Page.ts"]
        CdpSession["CDPSession<br/>packages/puppeteer-core/src/api/CDPSession.ts"]
    end
    
    subgraph "BiDi Backend"
        BidiPage["BidiPage<br/>packages/puppeteer-core/src/bidi/Page.ts"]
        BidiCore["BrowsingContext<br/>packages/puppeteer-core/src/bidi/core/BrowsingContext.ts"]
    end
    
    UserCode --> AbstractPage
    AbstractPage --> Decision
    Decision -->|"CDP"| CdpPage
    Decision -->|"BiDi"| BidiPage
    
    CdpPage --> CdpSession
    BidiPage --> BidiCore
```

**Sources:** [packages/puppeteer-core/src/cdp/Page.ts:123-170](), [packages/puppeteer-core/src/bidi/Page.ts:76-136](), [packages/puppeteer-core/src/api/Page.ts:709-800]()

---

## Subsystem Overviews

### 2.1 Page and Frame APIs
The Page and Frame abstractions manage single tabs, window backgrounds, and document frame trees (`<iframe>` hierarchies). They coordinate navigation lifecycles, event dispatching, and protocol-specific message translations.
For details, see [Page and Frame APIs](#2.1).

**Sources:** [packages/puppeteer-core/src/api/Page.ts:709-850](), [packages/puppeteer-core/src/api/Frame.ts:273-350](), [packages/puppeteer-core/src/bidi/Frame.ts:62-114]()

### 2.2 Browser and Context Management
This subsystem handles `Browser` and `BrowserContext` instances, maintaining isolation boundaries for cookies, local storage, permissions, and background targets. It also governs target discovery and window management.
For details, see [Browser and Context Management](#2.2).

**Sources:** [packages/puppeteer-core/src/api/Browser.ts:239-300](), [packages/puppeteer-core/src/api/BrowserContext.ts:79-150]()

### 2.3 Element Interaction
Element handles, high-level `Locator` APIs, selector engines (including P-selectors and ARIA selectors), input simulation (mouse, keyboard, touchscreen), and intelligent waiting strategies are managed here.
For details, see [Element Interaction](#2.3).

**Sources:** [packages/puppeteer-core/src/api/ElementHandle.ts:214-300](), [packages/puppeteer-core/src/api/Frame.ts:120-170]()

### 2.4 Network and Request Handling
Provides `HTTPRequest` and `HTTPResponse` abstractions, enabling network interception, request modification, emulated network conditions (throttling, offline mode), and tracking of request lifecycles.
For details, see [Network and Request Handling](#2.4).

**Sources:** [packages/puppeteer-core/src/api/Page.ts:1800-1950](), [packages/puppeteer-core/src/bidi/Frame.ts:133-150]()

### 2.5 Protocol Implementations
Manages the differences between Chrome DevTools Protocol (CDP) and WebDriver BiDi. It encompasses connection handling, web socket transports, session multiplexing, and argument/result serialization.
For details, see [Protocol Implementations](#2.5).

**Sources:** [packages/puppeteer-core/src/cdp/Page.ts:123-180](), [packages/puppeteer-core/src/bidi/Page.ts:76-138]()

### 2.6 JavaScript Execution and Realms
Handles `ExecutionContext`, `IsolatedWorld`, and `Realm` abstractions across frames and WebWorkers. It also supports exposed functions, `WaitTask` routines, and script evaluation utilities.
For details, see [JavaScript Execution and Realms](#2.6).

**Sources:** [packages/puppeteer-core/src/api/Realm.ts](), [packages/puppeteer-core/src/cdp/IsolatedWorld.ts:1-100](), [packages/puppeteer-core/src/bidi/Realm.ts]()

### 2.7 Instrumentation: Coverage, Tracing, and Accessibility
Encapsulates code coverage (`JSCoverage`/`CSSCoverage`), performance tracing, screencasting/screen recording tools, and the accessibility tree APIs used by assistive technologies.
For details, see [Instrumentation: Coverage, Tracing, and Accessibility](#2.7).

**Sources:** [packages/puppeteer-core/src/cdp/Coverage.ts](), [packages/puppeteer-core/src/cdp/Tracing.ts](), [packages/puppeteer-core/src/cdp/Accessibility.ts]()

### 2.8 Utilities and Internal Infrastructure
Provides foundational internal infrastructure such as `EventEmitter`, `Deferred`, `AsyncDisposableStack`, custom error types, debug logging utilities, and wrapped third-party dependencies.
For details, see [Utilities and Internal Infrastructure](#2.8).

**Sources:** [packages/puppeteer-core/src/common/EventEmitter.ts](), [packages/puppeteer-core/src/common/Errors.ts](), [packages/puppeteer-core/src/common/Debug.ts]()

---

# Page: Page and Frame APIs

# Page and Frame APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/index.md](docs/api/index.md)
- [docs/api/puppeteer.coverage.startjscoverage.md](docs/api/puppeteer.coverage.startjscoverage.md)
- [docs/api/puppeteer.elementhandle.md](docs/api/puppeteer.elementhandle.md)
- [docs/api/puppeteer.frame.goto.md](docs/api/puppeteer.frame.goto.md)
- [docs/api/puppeteer.frame.md](docs/api/puppeteer.frame.md)
- [docs/api/puppeteer.frame.page.md](docs/api/puppeteer.frame.page.md)
- [docs/api/puppeteer.frame.setcontent.md](docs/api/puppeteer.frame.setcontent.md)
- [docs/api/puppeteer.frame.waitfornavigation.md](docs/api/puppeteer.frame.waitfornavigation.md)
- [docs/api/puppeteer.gotooptions.md](docs/api/puppeteer.gotooptions.md)
- [docs/api/puppeteer.jscoverage.start.md](docs/api/puppeteer.jscoverage.start.md)
- [docs/api/puppeteer.jscoverageoptions.md](docs/api/puppeteer.jscoverageoptions.md)
- [docs/api/puppeteer.page.goto.md](docs/api/puppeteer.page.goto.md)
- [docs/api/puppeteer.page.md](docs/api/puppeteer.page.md)
- [docs/api/puppeteer.page.setcontent.md](docs/api/puppeteer.page.setcontent.md)
- [docs/api/puppeteer.puppeteerlifecycleevent.md](docs/api/puppeteer.puppeteerlifecycleevent.md)
- [docs/api/puppeteer.setcontentwaitforoptions.md](docs/api/puppeteer.setcontentwaitforoptions.md)
- [docs/api/puppeteer.waitforoptions.md](docs/api/puppeteer.waitforoptions.md)
- [packages/puppeteer-core/src/api/ElementHandle.ts](packages/puppeteer-core/src/api/ElementHandle.ts)
- [packages/puppeteer-core/src/api/Frame.ts](packages/puppeteer-core/src/api/Frame.ts)
- [packages/puppeteer-core/src/api/Page.ts](packages/puppeteer-core/src/api/Page.ts)
- [packages/puppeteer-core/src/bidi/Frame.ts](packages/puppeteer-core/src/bidi/Frame.ts)
- [packages/puppeteer-core/src/bidi/Page.ts](packages/puppeteer-core/src/bidi/Page.ts)
- [packages/puppeteer-core/src/cdp/Coverage.ts](packages/puppeteer-core/src/cdp/Coverage.ts)
- [packages/puppeteer-core/src/cdp/ExecutionContext.ts](packages/puppeteer-core/src/cdp/ExecutionContext.ts)
- [packages/puppeteer-core/src/cdp/Frame.ts](packages/puppeteer-core/src/cdp/Frame.ts)
- [packages/puppeteer-core/src/cdp/FrameManager.ts](packages/puppeteer-core/src/cdp/FrameManager.ts)
- [packages/puppeteer-core/src/cdp/IsolatedWorld.ts](packages/puppeteer-core/src/cdp/IsolatedWorld.ts)
- [packages/puppeteer-core/src/cdp/JSHandle.ts](packages/puppeteer-core/src/cdp/JSHandle.ts)
- [packages/puppeteer-core/src/cdp/LifecycleWatcher.ts](packages/puppeteer-core/src/cdp/LifecycleWatcher.ts)
- [packages/puppeteer-core/src/cdp/Page.ts](packages/puppeteer-core/src/cdp/Page.ts)
- [packages/puppeteer-core/src/common/util.ts](packages/puppeteer-core/src/common/util.ts)

</details>



## Purpose and Scope

This document describes the Page and Frame APIs, which provide the primary interfaces for interacting with browser tabs and their document content in Puppeteer. `Page` represents a single browser tab or extension background page [docs/api/puppeteer.page.md:7](), while `Frame` represents individual documents within that tab (such as iframes). Together, they form the foundation for navigation, content manipulation, and event handling.

For information about browser-level operations and context isolation, see [Browser and Context Management](#2.2). For details on executing JavaScript within pages and frames, see [JavaScript Execution and Realms](#2.6).

## Core Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract API Layer"
        Page["Page"]
        Frame["Frame"]
        EventEmitter["EventEmitter"]
    end
    
    subgraph "CDP Implementation"
        CdpPage["CdpPage"]
        CdpFrame["CdpFrame"]
        FrameManager["FrameManager"]
        IsolatedWorld["IsolatedWorld"]
    end
    
    subgraph "BiDi Implementation"
        BidiPage["BidiPage"]
        BidiFrame["BidiFrame"]
        BrowsingContext["BrowsingContext"]
        BidiFrameRealm["BidiFrameRealm"]
    end
    
    EventEmitter --> Page
    EventEmitter --> Frame
    
    Page --> CdpPage
    Page --> BidiPage
    Frame --> CdpFrame
    Frame --> BidiFrame
    
    CdpPage --> FrameManager
    CdpFrame --> IsolatedWorld
    
    BidiPage --> BidiFrame
    BidiFrame --> BrowsingContext
    BidiFrame --> BidiFrameRealm
```

Sources: [docs/api/puppeteer.page.md:18-22](), [packages/puppeteer-core/src/bidi/Page.ts:84-138](), [packages/puppeteer-core/src/cdp/Page.ts:119-192](), [packages/puppeteer-core/src/bidi/Frame.ts:62-114]()

## Page Abstraction

The `Page` class extends `EventEmitter` and represents a single browser tab or extension background page [docs/api/puppeteer.page.md:7](). It serves as the entry point for most user interactions with web content.

### Key Responsibilities

| Responsibility | Description | Key Methods |
|----------------|-------------|-------------|
| Frame Management | Maintains frame tree hierarchy | `mainFrame()`, `frames()` |
| Navigation | Controls page navigation and lifecycle | `goto()`, `reload()`, `goBack()`, `goForward()` |
| Input Devices | Provides keyboard, mouse, touchscreen | `keyboard`, `mouse`, `touchscreen` properties |
| Event Emission | Emits lifecycle and interaction events | Implements `EventEmitter<PageEvents>` [docs/api/puppeteer.page.md:21]() |
| Content Access | Queries and manipulates page content | `$()`, `$$()`, `evaluate()`, `content()` |
| Viewport | Controls viewport and emulation | `setViewport()`, `viewport()` |

Sources: [docs/api/puppeteer.page.md:7-41](), [packages/puppeteer-core/src/api/Page.ts:1-228]()

### Page Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Page as CdpPage
    participant FrameManager
    participant MainFrame as CdpFrame
    participant NetworkManager
    
    User->>Page: "_create()"
    Page->>FrameManager: "new FrameManager()"
    FrameManager->>NetworkManager: "new NetworkManager()"
    FrameManager->>MainFrame: create main frame
    Page->>Page: "#initialize()"
    Page-->>User: page ready
```

Sources: [packages/puppeteer-core/src/cdp/Page.ts:120-140](), [packages/puppeteer-core/src/cdp/FrameManager.ts:82-104]()

## Frame Abstraction

The `Frame` class represents a document frame within a page. Frames can be nested (like `<iframe>` elements) and form a tree structure.

### Frame Tree Structure

```mermaid
graph TB
    Page["Page"]
    MainFrame["Main Frame"]
    IFrame1["Child Frame 1"]
    IFrame2["Child Frame 2"]
    IFrame1_1["Nested Frame 1.1"]
    
    Page -->|"owns"| MainFrame
    MainFrame -->|"childFrames()"| IFrame1
    MainFrame -->|"childFrames()"| IFrame2
    IFrame1 -->|"childFrames()"| IFrame1_1
    
    IFrame1 -.->|"parentFrame()"| MainFrame
    IFrame2 -.->|"parentFrame()"| MainFrame
    IFrame1_1 -.->|"parentFrame()"| IFrame1
```

Sources: [packages/puppeteer-core/src/api/Frame.ts:1-100](), [packages/puppeteer-core/src/cdp/Frame.ts:42-104]()

### Frame Methods & Options

The `Frame` class provides methods for navigation, evaluation, and lifecycle handling. Common options are structured via interfaces like `WaitForOptions` and `GoToOptions`:

```typescript
export interface WaitForOptions {
  timeout?: number;
  waitUntil?: PuppeteerLifeCycleEvent | PuppeteerLifeCycleEvent[];
  ignoreSameDocumentNavigation?: boolean;
  signal?: AbortSignal;
}
```

Sources: [packages/puppeteer-core/src/api/Frame.ts:48-74]()

## Page Event System

Pages emit events throughout their lifecycle using the `EventEmitter` pattern [docs/api/puppeteer.page.md:41](). Events are handled via subscriptions like `page.on(...)` or `page.once(...)` [docs/api/puppeteer.page.md:48-57]().

### Core Page Events

```mermaid
stateDiagram-v2
    [*] --> PageCreated
    PageCreated --> DOMContentLoaded: "document parsed"
    DOMContentLoaded --> Load: "resources loaded"
    Load --> Close: "page closed"
    
    PageCreated --> FrameAttached: "iframe added"
    FrameAttached --> FrameNavigated: "iframe navigates"
    FrameNavigated --> FrameDetached: "iframe removed"
    
    PageCreated --> Request: "network request"
    Request --> Response: "response received"
    Request --> RequestFailed: "request failed"
    Response --> RequestFinished: "complete"
    
    PageCreated --> Console: "console.log called"
    PageCreated --> Dialog: "alert/confirm/prompt"
    Close --> [*]
```

Sources: [packages/puppeteer-core/src/api/Page.ts:38-53](), [packages/puppeteer-core/src/bidi/Frame.ts:130-170]()

## Navigation and Lifecycle

### Navigation Flow

```mermaid
graph LR
    User["User Code"]
    Page["Page"]
    Frame["Frame"]
    CdpFrame["CdpFrame"]
    Protocol["CDP Session"]
    Browser["Browser Process"]
    
    User -->|"page.goto(url)"| Page
    Page -->|"delegates to"| Frame
    Frame -->|"goto()"| CdpFrame
    CdpFrame -->|"client.send('Page.navigate')"| Protocol
    Protocol -->|"navigate command"| Browser
    Browser -.->|"events"| Protocol
    Protocol -.->|"navigation events"| CdpFrame
    CdpFrame -.->|"LifecycleWatcher"| User
```

Sources: [packages/puppeteer-core/src/cdp/Frame.ts:148-205](), [packages/puppeteer-core/src/cdp/LifecycleWatcher.ts]()

### Lifecycle Events

Navigation triggers a sequence of lifecycle events that applications can wait for via `waitUntil`:

| Lifecycle State | Description |
|----------------|-------------|
| `domcontentloaded` | DOM parsed, `DOMContentLoaded` event fired |
| `load` | Page load event fired, all resources loaded |
| `networkidle0` | No more than 0 network connections for 500ms |
| `networkidle2` | No more than 2 network connections for 500ms |

Sources: [packages/puppeteer-core/src/api/Frame.ts:48-74](), [packages/puppeteer-core/src/cdp/LifecycleWatcher.ts]()

## Protocol Implementation Details

### CDP Implementation Architecture

```mermaid
graph TB
    CdpPage["CdpPage"]
    FrameManager["FrameManager"]
    CdpFrame["CdpFrame"]
    CDPSession["CdpCDPSession"]
    NetworkManager["NetworkManager"]
    IsolatedWorld["IsolatedWorld"]
    ExecutionContext["ExecutionContext"]
    
    CdpPage -->|"owns"| FrameManager
    CdpPage -->|"client"| CDPSession
    FrameManager -->|"manages"| CdpFrame
    FrameManager -->|"owns"| NetworkManager
    CdpFrame -->|"worlds[MAIN_WORLD]"| IsolatedWorld
    IsolatedWorld -->|"context"| ExecutionContext
    CdpFrame -->|"client"| CDPSession
```

Sources: [packages/puppeteer-core/src/cdp/Page.ts:167-192](), [packages/puppeteer-core/src/cdp/FrameManager.ts:82-104](), [packages/puppeteer-core/src/cdp/Frame.ts:59-104]()

### BiDi Implementation Architecture

```mermaid
graph TB
    BidiPage["BidiPage"]
    BidiFrame["BidiFrame"]
    BrowsingContext["BrowsingContext"]
    BidiFrameRealm["BidiFrameRealm"]
    BidiCdpSession["BidiCdpSession"]
    
    BidiPage -->|"#frame"| BidiFrame
    BidiFrame -->|"browsingContext"| BrowsingContext
    BidiFrame -->|"realms.default"| BidiFrameRealm
    BidiFrame -->|"client"| BidiCdpSession
    BrowsingContext -->|"children"| BrowsingContext
```

Sources: [packages/puppeteer-core/src/bidi/Page.ts:84-138](), [packages/puppeteer-core/src/bidi/Frame.ts:62-114]()

## Summary

The Page and Frame APIs provide a flexible abstraction layer over underlying protocols (CDP and BiDi), managing frame trees, lifecycle events, execution worlds, and user input simulations.

Sources: [packages/puppeteer-core/src/api/Page.ts:1-100](), [packages/puppeteer-core/src/api/Frame.ts:1-100]()

---

# Page: Browser and Context Management

# Browser and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.browser.md](docs/api/puppeteer.browser.md)
- [docs/api/puppeteer.browsercontext.md](docs/api/puppeteer.browsercontext.md)
- [docs/api/puppeteer.browsercontext.setcookie.md](docs/api/puppeteer.browsercontext.setcookie.md)
- [docs/api/puppeteer.cookie.md](docs/api/puppeteer.cookie.md)
- [docs/api/puppeteer.cookiedata.md](docs/api/puppeteer.cookiedata.md)
- [docs/api/puppeteer.cookieparam.md](docs/api/puppeteer.cookieparam.md)
- [docs/api/puppeteer.deletecookiesrequest.md](docs/api/puppeteer.deletecookiesrequest.md)
- [docs/api/puppeteer.jshandle.md](docs/api/puppeteer.jshandle.md)
- [docs/api/puppeteer.jshandle.remoteobject.md](docs/api/puppeteer.jshandle.remoteobject.md)
- [docs/api/puppeteer.target.md](docs/api/puppeteer.target.md)
- [packages/puppeteer-core/src/api/Browser.ts](packages/puppeteer-core/src/api/Browser.ts)
- [packages/puppeteer-core/src/api/BrowserContext.ts](packages/puppeteer-core/src/api/BrowserContext.ts)
- [packages/puppeteer-core/src/api/JSHandle.ts](packages/puppeteer-core/src/api/JSHandle.ts)
- [packages/puppeteer-core/src/api/Target.ts](packages/puppeteer-core/src/api/Target.ts)
- [packages/puppeteer-core/src/bidi/Browser.ts](packages/puppeteer-core/src/bidi/Browser.ts)
- [packages/puppeteer-core/src/bidi/BrowserContext.ts](packages/puppeteer-core/src/bidi/BrowserContext.ts)
- [packages/puppeteer-core/src/bidi/Target.ts](packages/puppeteer-core/src/bidi/Target.ts)
- [packages/puppeteer-core/src/cdp/Browser.ts](packages/puppeteer-core/src/cdp/Browser.ts)
- [packages/puppeteer-core/src/cdp/BrowserContext.ts](packages/puppeteer-core/src/cdp/BrowserContext.ts)
- [packages/puppeteer-core/src/cdp/Target.ts](packages/puppeteer-core/src/cdp/Target.ts)
- [packages/puppeteer-core/src/cdp/TargetManager.ts](packages/puppeteer-core/src/cdp/TargetManager.ts)
- [packages/puppeteer-core/src/common/Cookie.ts](packages/puppeteer-core/src/common/Cookie.ts)
- [packages/puppeteer-core/src/common/EventEmitter.ts](packages/puppeteer-core/src/common/EventEmitter.ts)
- [packages/puppeteer-core/src/node/PipeTransport.ts](packages/puppeteer-core/src/node/PipeTransport.ts)
- [test/assets/serviceworkers/fetch-on-install/allowed.json](test/assets/serviceworkers/fetch-on-install/allowed.json)
- [test/assets/serviceworkers/fetch-on-install/blocked.json](test/assets/serviceworkers/fetch-on-install/blocked.json)
- [test/assets/serviceworkers/fetch-on-install/sw.html](test/assets/serviceworkers/fetch-on-install/sw.html)
- [test/assets/serviceworkers/fetch-on-install/sw.js](test/assets/serviceworkers/fetch-on-install/sw.js)
- [test/src/cdp/network_restrictions.test.ts](test/src/cdp/network_restrictions.test.ts)

</details>



This document covers the `Browser` and `BrowserContext` abstractions in Puppeteer, which form the foundation of the browser automation system. These classes manage browser processes, isolated execution contexts, and the lifecycle of browser targets like pages and workers.

For information about browser launching and installation, see [Browser Launching and Configuration](#4.1). For details about page and frame interactions, see [Page and Frame APIs](#2.1).

## Architecture Overview

Puppeteer's browser management follows a hierarchical structure where a single `Browser` instance manages multiple `BrowserContext` instances, each providing isolated execution environments. The system supports both Chrome DevTools Protocol (CDP) and WebDriver BiDi protocols.

**Browser and Context Hierarchy**

```mermaid
graph TD
    Browser["Browser"]
    
    subgraph ProtocolImplementations["Protocol Implementations"]
        CdpBrowser["CdpBrowser"]
        BidiBrowser["BidiBrowser"]
    end
    
    DefaultContext["defaultBrowserContext()"]
    CustomContext1["BrowserContext"]
    CustomContext2["BrowserContext"]
    
    Page1["Page"]
    Page2["Page"]
    Page3["Page"]
    
    Browser --> CdpBrowser
    Browser --> BidiBrowser
    
    Browser --> DefaultContext
    Browser --> CustomContext1
    Browser --> CustomContext2
    
    DefaultContext --> Page1
    CustomContext1 --> Page2
    CustomContext2 --> Page3
```

Sources: [packages/puppeteer-core/src/api/Browser.ts:1-271](), [packages/puppeteer-core/src/api/BrowserContext.ts:1-120](), [packages/puppeteer-core/src/cdp/Browser.ts:1-210](), [packages/puppeteer-core/src/bidi/Browser.ts:1-147]()

## Browser Class Design

The `Browser` class serves as the top-level abstraction for browser process management and provides factory methods for creating isolated contexts. It is implemented by both `CdpBrowser` and `BidiBrowser`.

**Browser API Structure**

```mermaid
graph TB
    subgraph AbstractBrowserAPI["Abstract Browser API"]
        BrowserAPI["Browser"]
        BrowserEvents["BrowserEvents"]
    end
    
    subgraph CdpImpl["CDP Implementation"]
        CdpBrowser["CdpBrowser"]
        Connection["Connection"]
        TargetManager["TargetManager"]
    end
    
    subgraph BidiImpl["BiDi Implementation"]
        BidiBrowser["BidiBrowser"]
        BrowserCore["Browser Core"]
    end
    
    subgraph CoreOperations["Core Operations"]
        CreateContext["createBrowserContext()"]
        NewPage["newPage()"]
        GetContexts["browserContexts()"]
        LifecycleMgmt["close() / disconnect()"]
    end
    
    BrowserAPI --> CdpBrowser
    BrowserAPI --> BidiBrowser
    CdpBrowser --> Connection
    CdpBrowser --> TargetManager
    BidiBrowser --> BrowserCore
    BrowserAPI --> BrowserEvents
    
    BrowserAPI --> CreateContext
    BrowserAPI --> NewPage
    BrowserAPI --> GetContexts
    BrowserAPI --> LifecycleMgmt
```

Sources: [packages/puppeteer-core/src/api/Browser.ts:163-221](), [packages/puppeteer-core/src/cdp/Browser.ts:71-210](), [packages/puppeteer-core/src/bidi/Browser.ts:62-147]()

### Browser Lifecycle Management

The `Browser` class provides methods for managing the browser process lifecycle and connection state:

| Method | Purpose | CDP Implementation | BiDi Implementation |
|--------|---------|-------------------|---------------------|
| `close()` | Terminates browser process and all contexts | [packages/puppeteer-core/src/cdp/Browser.ts:71-210]() | [packages/puppeteer-core/src/bidi/Browser.ts:62-195]() |
| `disconnect()` | Disconnects from browser but leaves process running | [packages/puppeteer-core/src/cdp/Browser.ts:71-210]() | [packages/puppeteer-core/src/bidi/Browser.ts:62-195]() |
| `connected` | Returns connection state | [packages/puppeteer-core/src/api/Browser.ts:1-271]() | [packages/puppeteer-core/src/bidi/Browser.ts:62-195]() |
| `process()` | Returns ChildProcess handle if launched locally | [packages/puppeteer-core/src/cdp/Browser.ts:71-210]() | [packages/puppeteer-core/src/bidi/Browser.ts:62-195]() |

Sources: [packages/puppeteer-core/src/api/Browser.ts:1-271](), [packages/puppeteer-core/src/cdp/Browser.ts:71-210](), [packages/puppeteer-core/src/bidi/Browser.ts:62-195]()

### Browser Event System

The `Browser` class emits events for target lifecycle management across all browser contexts:

```mermaid
graph LR
    subgraph BrowserEventsGroup["Browser Events"]
        TargetCreated["BrowserEvent.TargetCreated"]
        TargetDestroyed["BrowserEvent.TargetDestroyed"]
        TargetChanged["BrowserEvent.TargetChanged"]
        Disconnected["BrowserEvent.Disconnected"]
    end
    
    subgraph EventSources["Event Sources"]
        TargetManager["TargetManager"]
        Connection["Connection"]
    end
    
    TargetManager --> TargetCreated
    TargetManager --> TargetDestroyed
    TargetManager --> TargetChanged
    Connection --> Disconnected
```

Sources: [packages/puppeteer-core/src/api/Browser.ts:163-221](), [packages/puppeteer-core/src/cdp/Browser.ts:203-210]()

## BrowserContext Design

`BrowserContext` provides isolated execution environments within a browser process, including separate cookie stores, localStorage, and permission settings. Each context is implemented differently for CDP and BiDi protocols.

**BrowserContext Implementation Structure**

```mermaid
graph TB
    subgraph AbstractContextAPI["Abstract BrowserContext API"]
        BrowserContextAPI["BrowserContext"]
        ContextEvents["BrowserContextEvents"]
    end
    
    subgraph CdpContextImpl["CDP Implementation"]
        CdpBrowserContext["CdpBrowserContext"]
        CdpId["browserContextId"]
    end
    
    subgraph BidiContextImpl["BiDi Implementation"]
        BidiBrowserContext["BidiBrowserContext"]
        UserContext["UserContext"]
    end
    
    subgraph ContextOps["Context Operations"]
        NewPage["newPage()"]
        Permissions["overridePermissions()"]
        Cookies["cookies() / setCookie()"]
        Pages["pages()"]
    end
    
    BrowserContextAPI --> CdpBrowserContext
    BrowserContextAPI --> BidiBrowserContext
    BrowserContextAPI --> ContextEvents
    
    CdpBrowserContext --> CdpId
    BidiBrowserContext --> UserContext
    
    BrowserContextAPI --> NewPage
    BrowserContextAPI --> Permissions
    BrowserContextAPI --> Cookies
    BrowserContextAPI --> Pages
```

Sources: [packages/puppeteer-core/src/api/BrowserContext.ts:38-144](), [packages/puppeteer-core/src/cdp/BrowserContext.ts:34-145](), [packages/puppeteer-core/src/bidi/BrowserContext.ts:54-127]()

### Context Isolation Mechanisms

`BrowserContext` implements isolation through several mechanisms:
- **Cookie Isolation**: Separate cookie jars per context (`Storage.getCookies`, `Storage.setCookies`) [packages/puppeteer-core/src/cdp/BrowserContext.ts:146-176]().
- **Permission Management**: Context-specific permission grants (`Browser.grantPermissions`, `Browser.setPermission`) [packages/puppeteer-core/src/cdp/BrowserContext.ts:80-124]().
- **Storage Isolation**: Separate localStorage and sessionStorage per context.
- **Proxy Configuration**: Per-context proxy settings via `BrowserContextOptions` [packages/puppeteer-core/src/api/Browser.ts:41-58]().

Sources: [packages/puppeteer-core/src/api/Browser.ts:41-58](), [packages/puppeteer-core/src/api/BrowserContext.ts:1-390](), [packages/puppeteer-core/src/cdp/BrowserContext.ts:34-187]()

## Permission Management System

Puppeteer maps web permissions to browser protocol permissions via the `WEB_PERMISSION_TO_PROTOCOL_PERMISSION` map [packages/puppeteer-core/src/api/Browser.ts:78-102]().

**Permission Mapping Architecture**

```mermaid
graph TB
    subgraph WebPermsGroup["Web Permissions"]
        WebPerms["Permission"]
    end
    
    subgraph ProtocolMapping["Protocol Mapping"]
        PermissionMap["WEB_PERMISSION_TO_PROTOCOL_PERMISSION"]
    end
    
    subgraph CdpProtocol["CDP Protocol"]
        ProtocolPerms["Protocol.Browser.PermissionType"]
    end
    
    WebPerms --> PermissionMap
    PermissionMap --> ProtocolPerms
```

Sources: [packages/puppeteer-core/src/api/Browser.ts:78-143](), [packages/puppeteer-core/src/cdp/BrowserContext.ts:80-130]()

## Protocol Implementation Details

### CDP Implementation
The CDP implementation relies heavily on `TargetManager` [packages/puppeteer-core/src/cdp/TargetManager.ts:54-169]() to intercept targets via `Target.setAutoAttach` and manage lifecycle events across sessions.

**CDP Target Manager Flow**

```mermaid
graph TD
    subgraph TargetManagement["Target Management"]
        TargetManager["TargetManager"]
        Connection["Connection"]
        CdpTarget["CdpTarget"]
    end
    
    Connection --> TargetManager
    TargetManager --> CdpTarget
```

Sources: [packages/puppeteer-core/src/cdp/TargetManager.ts:54-169](), [packages/puppeteer-core/src/cdp/Target.ts:33-133]()

### BiDi Implementation
The WebDriver BiDi implementation uses `UserContext` and `BrowsingContext` abstractions from `webdriver-bidi-protocol` to manage isolated contexts and pages.

Sources: [packages/puppeteer-core/src/bidi/Browser.ts:62-147](), [packages/puppeteer-core/src/bidi/BrowserContext.ts:54-127]()

---

# Page: Element Interaction

# Element Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.awaitablepredicate.md](docs/api/puppeteer.awaitablepredicate.md)
- [docs/api/puppeteer.elementhandle.waitforselector.md](docs/api/puppeteer.elementhandle.waitforselector.md)
- [docs/api/puppeteer.frame.waitforfunction.md](docs/api/puppeteer.frame.waitforfunction.md)
- [docs/api/puppeteer.locator.click.md](docs/api/puppeteer.locator.click.md)
- [docs/api/puppeteer.locator.fill.md](docs/api/puppeteer.locator.fill.md)
- [docs/api/puppeteer.locator.hover.md](docs/api/puppeteer.locator.hover.md)
- [docs/api/puppeteer.locator.md](docs/api/puppeteer.locator.md)
- [docs/api/puppeteer.locator.race.md](docs/api/puppeteer.locator.race.md)
- [docs/api/puppeteer.locator.scroll.md](docs/api/puppeteer.locator.scroll.md)
- [docs/api/puppeteer.mouseoptions.md](docs/api/puppeteer.mouseoptions.md)
- [docs/api/puppeteer.page.waitforfunction.md](docs/api/puppeteer.page.waitforfunction.md)
- [docs/api/puppeteer.page.waitforrequest.md](docs/api/puppeteer.page.waitforrequest.md)
- [docs/api/puppeteer.page.waitforresponse.md](docs/api/puppeteer.page.waitforresponse.md)
- [docs/api/puppeteer.page.waitforselector.md](docs/api/puppeteer.page.waitforselector.md)
- [docs/api/puppeteer.touchscreen.md](docs/api/puppeteer.touchscreen.md)
- [docs/api/puppeteer.touchscreen.touchend.md](docs/api/puppeteer.touchscreen.touchend.md)
- [docs/api/puppeteer.touchscreen.touchmove.md](docs/api/puppeteer.touchscreen.touchmove.md)
- [docs/api/puppeteer.touchscreen.touchstart.md](docs/api/puppeteer.touchscreen.touchstart.md)
- [docs/api/puppeteer.waitforselectoroptions.md](docs/api/puppeteer.waitforselectoroptions.md)
- [packages/puppeteer-core/src/api/Input.ts](packages/puppeteer-core/src/api/Input.ts)
- [packages/puppeteer-core/src/api/locators/locators.ts](packages/puppeteer-core/src/api/locators/locators.ts)
- [packages/puppeteer-core/src/bidi/Input.ts](packages/puppeteer-core/src/bidi/Input.ts)
- [packages/puppeteer-core/src/cdp/Input.ts](packages/puppeteer-core/src/cdp/Input.ts)
- [packages/puppeteer-core/src/common/AriaQueryHandler.ts](packages/puppeteer-core/src/common/AriaQueryHandler.ts)
- [packages/puppeteer-core/src/common/CSSQueryHandler.ts](packages/puppeteer-core/src/common/CSSQueryHandler.ts)
- [packages/puppeteer-core/src/common/GetQueryHandler.ts](packages/puppeteer-core/src/common/GetQueryHandler.ts)
- [packages/puppeteer-core/src/common/LazyArg.ts](packages/puppeteer-core/src/common/LazyArg.ts)
- [packages/puppeteer-core/src/common/PSelectorParser.test.ts](packages/puppeteer-core/src/common/PSelectorParser.test.ts)
- [packages/puppeteer-core/src/common/PSelectorParser.ts](packages/puppeteer-core/src/common/PSelectorParser.ts)
- [packages/puppeteer-core/src/common/QueryHandler.ts](packages/puppeteer-core/src/common/QueryHandler.ts)
- [packages/puppeteer-core/src/common/WaitTask.ts](packages/puppeteer-core/src/common/WaitTask.ts)
- [packages/puppeteer-core/src/injected/ARIAQuerySelector.ts](packages/puppeteer-core/src/injected/ARIAQuerySelector.ts)
- [packages/puppeteer-core/src/injected/CSSSelector.ts](packages/puppeteer-core/src/injected/CSSSelector.ts)
- [packages/puppeteer-core/src/injected/CustomQuerySelector.ts](packages/puppeteer-core/src/injected/CustomQuerySelector.ts)
- [packages/puppeteer-core/src/injected/PQuerySelector.ts](packages/puppeteer-core/src/injected/PQuerySelector.ts)
- [packages/puppeteer-core/src/injected/injected.ts](packages/puppeteer-core/src/injected/injected.ts)
- [packages/puppeteer-core/src/injected/util.ts](packages/puppeteer-core/src/injected/util.ts)
- [packages/puppeteer-core/src/util/AsyncIterableUtil.ts](packages/puppeteer-core/src/util/AsyncIterableUtil.ts)
- [packages/puppeteer-core/third_party/parsel-js/package.json](packages/puppeteer-core/third_party/parsel-js/package.json)
- [packages/puppeteer-core/third_party/parsel-js/parsel-js.ts](packages/puppeteer-core/third_party/parsel-js/parsel-js.ts)
- [test/assets/input/touchscreen.html](test/assets/input/touchscreen.html)
- [test/assets/p-selectors.html](test/assets/p-selectors.html)
- [test/src/elementhandle.test.ts](test/src/elementhandle.test.ts)

</details>



## Purpose and Scope

This document describes Puppeteer's element interaction system, covering:
- **ElementHandle API**: Direct references to DOM elements for querying, interaction, and state inspection
- **Locator API**: High-level, retry-capable element interaction with automatic waiting
- **Input simulation**: Keyboard, mouse, and touchscreen event generation
- **Waiting strategies**: Polling mechanisms for element availability and state changes

For page-level navigation and lifecycle management, see [puppeteer](#3.1). For JavaScript execution in page contexts, see [JavaScript Execution and Realms](#3.6).

Sources: [packages/puppeteer-core/src/api/ElementHandle.ts:1-50](), [packages/puppeteer-core/src/api/Page.ts:1-120](), [packages/puppeteer-core/src/api/locators/locators.ts:1-100]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "UserAPI"
        Page["Page"]
        Frame["Frame"]
    end
    
    subgraph "ElementInteraction"
        EH["ElementHandle<T>"]
        Locator["Locator<T>"]
    end
    
    subgraph "InputDevices"
        Keyboard["Keyboard"]
        Mouse["Mouse"]
        Touchscreen["Touchscreen"]
    end
    
    subgraph "QuerySystem"
        QH["QueryHandler"]
        GetQueryHandler["getQueryHandlerAndSelector()"]
        WaitTask["WaitTask"]
    end
    
    subgraph "ProtocolImpl"
        CdpKeyboard["CdpKeyboard"]
        CdpMouse["CdpMouse"]
        BidiKeyboard["BidiKeyboard"]
        BidiMouse["BidiMouse"]
    end
    
    Page --> Frame
    Page --> Keyboard
    Page --> Mouse
    Page --> Touchscreen
    
    Frame -->|"$(selector)"| EH
    Frame -->|"locator(selector)"| Locator
    
    Locator --> WaitTask
    EH --> QH
    Frame --> GetQueryHandler
    GetQueryHandler --> QH
    
    Keyboard -.implements.-> CdpKeyboard
    Keyboard -.implements.-> BidiKeyboard
    Mouse -.implements.-> CdpMouse
    Mouse -.implements.-> BidiMouse
    
    EH -->|"click(), type()"| Mouse
    EH -->|"type()"| Keyboard
```

**Diagram: Element Interaction Architecture**

The system provides two primary approaches for element interaction:
1. **Direct approach**: Query elements with `$()` to get `ElementHandle`, then call interaction methods
2. **Locator approach**: Use `locator()` to get a `Locator` that automatically waits and retries

Sources: [packages/puppeteer-core/src/api/ElementHandle.ts:1-50](), [packages/puppeteer-core/src/api/Page.ts:1-120](), [packages/puppeteer-core/src/api/locators/locators.ts:1-100]()

---

## Element Selection and Handles

### ElementHandle: Direct Element References

`ElementHandle` represents a reference to a DOM element in the page. It extends `JSHandle` and provides DOM-specific functionality.

**Creation and Lifecycle:**

| Method | Description | Return Type |
|--------|-------------|-------------|
| `Page.$()` | Query single element | `Promise<ElementHandle \| null>` |
| `Page.$$()` | Query all matching elements | `Promise<ElementHandle[]>` |
| `Frame.$()` | Query in specific frame | `Promise<ElementHandle \| null>` |
| `ElementHandle.$()` | Query within element | `Promise<ElementHandle \| null>` |

```mermaid
graph LR
    Page["Page"]
    Frame["Frame"]
    EH1["ElementHandle"]
    EH2["ElementHandle"]
    EH3["ElementHandle"]
    
    Page -->|"$('selector')"| EH1
    Frame -->|"$('selector')"| EH2
    EH1 -->|"$('child')"| EH3
    
    EH1 -.auto-dispose on navigation.-> X1[" "]
    EH2 -.auto-dispose on frame detach.-> X2[" "]
```

**Diagram: ElementHandle Creation and Disposal**

ElementHandles are automatically disposed when their associated frame navigates or gets destroyed, preventing memory leaks.

Sources: [packages/puppeteer-core/src/api/ElementHandle.ts:183-232]()

### Core Interaction Methods

**Click and Input:**

```mermaid
graph TB
    subgraph "ElementHandleInteraction"
        EH["ElementHandle"]
        click["click(options)"]
        type["type(text, options)"]
        hover["hover()"]
        tap["tap()"]
        
        subgraph "InternalSteps"
            scroll["scrollIntoViewIfNeeded()"]
            clickablePoint["clickablePoint()"]
            mouse["Mouse.click()"]
            keyboard["Keyboard.type()"]
        end
    end
    
    EH --> click
    EH --> type
    EH --> hover
    EH --> tap
    
    click --> scroll
    scroll --> clickablePoint
    clickablePoint --> mouse
    
    type --> scroll
    type --> click
    click --> keyboard
```

**Diagram: ElementHandle Interaction Methods**

The interaction methods automatically handle scrolling and waiting for the element to be actionable.

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `click(options?)` | Click element center or offset | `offset`, `button`, `clickCount`, `delay` |
| `type(text, options?)` | Type text into input element | `delay` between keystrokes |
| `press(key, options?)` | Press single key | `delay`, `text` |
| `hover()` | Move mouse over element | None |
| `tap()` | Touch tap on element | None |
| `select(...values)` | Select options in `<select>` | Option values to select |
| `uploadFile(...paths)` | Upload files to `<input type="file">` | File paths |
| `drag(target)` | Drag element to target | Target `ElementHandle` or `Point` |
| `drop(data?)` | Drop dragged element | Optional drag data |

Sources: [packages/puppeteer-core/src/api/ElementHandle.ts:600-800]()

### Element State Inspection

ElementHandle provides methods to inspect element state and geometry:

| Method | Returns | Description |
|--------|---------|-------------|
| `boundingBox()` | `BoundingBox \| null` | Element position and size relative to viewport |
| `boxModel()` | `BoxModel \| null` | CSS box model (content, padding, border, margin) |
| `clickablePoint(offset?)` | `Point` | Coordinates for clicking, considering scroll |
| `isVisible()` | `boolean` | Whether element has non-empty bounding box |
| `isHidden()` | `boolean` | Inverse of `isVisible()` |
| `isIntersectingViewport(threshold?)` | `boolean` | Whether element intersects viewport |

**Visibility Detection Logic:**

```mermaid
graph TD
    isVisible["isVisible()"]
    bbox["boundingBox()"]
    check1{"bbox !== null?"}
    check2{"width > 0 && height > 0?"}
    
    isVisible --> bbox
    bbox --> check1
    check1 -->|No| False["return false"]
    check1 -->|Yes| check2
    check2 -->|No| False
    check2 -->|Yes| True["return true"]
```

**Diagram: Element Visibility Check**

An element is considered visible if it has a non-empty bounding box in the layout tree.

Sources: [packages/puppeteer-core/src/api/ElementHandle.ts:450-550]()

---

## Locator API: Reliable Element Interaction

The `Locator` API provides a higher-level abstraction that automatically handles waiting and retries, making it more reliable for dynamic content.

### Locator Architecture

```mermaid
graph TB
    subgraph "LocatorTypes"
        Locator["Locator<T>"]
    end
    
    subgraph "CreationMethods"
        PageLocator["Page.locator(selector)"]
        FrameLocator["Frame.locator(selector)"]
    end
    
    subgraph "InternalComponents"
        WaitTask["WaitTask"]
        QueryHandler["QueryHandler"]
    end
    
    PageLocator --> Locator
    FrameLocator --> Locator
    Locator --> WaitTask
    WaitTask --> QueryHandler
```

**Diagram: Locator Type Hierarchy**

Locators delegate element location and validation to `WaitTask` and `QueryHandler` instances.

Sources: [packages/puppeteer-core/src/api/locators/locators.ts:1-100](), [packages/puppeteer-core/src/common/WaitTask.ts:1-50]()

### Locator Action Methods

Locators support the same actions as ElementHandle, but with built-in waiting:

| Method | Behavior | Automatic Waiting |
|--------|----------|-------------------|
| `click()` | Click element | Waits for element to exist, be visible, and stable |
| `fill(value)` | Clear and type value | Waits for element to be interactable |
| `hover()` | Hover over element | Waits for element position to stabilize |
| `scroll(options)` | Scroll element into view | Waits for element to exist |
| `wait()` | Explicitly wait for element | Returns `ElementHandle` when ready |
| `waitHandle()` | Wait and get handle | Returns `JSHandle` or `ElementHandle` |
| `map(fn)` | Transform locator result | Creates derived locator |
| `filter(predicate)` | Filter elements | Creates filtered locator |

**Locator Action Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Locator
    participant WaitTask
    participant QueryHandler
    participant ElementHandle
    participant Mouse
    
    User->>Locator: click()
    Locator->>WaitTask: wait for element
    
    loop Polling until timeout or success
        WaitTask->>QueryHandler: query selector
        QueryHandler-->>WaitTask: element or null
        
        alt Element found
            WaitTask->>WaitTask: check visibility
            alt Visible and stable
                WaitTask-->>Locator: ElementHandle
            else Not ready
                WaitTask->>WaitTask: continue polling
            end
        else Element not found
            WaitTask->>WaitTask: continue polling
        end
    end
    
    Locator->>ElementHandle: scrollIntoViewIfNeeded()
    ElementHandle->>ElementHandle: clickablePoint()
    ElementHandle->>Mouse: click(x, y)
    Mouse-->>Locator: success
    Locator-->>User: void
```

**Diagram: Locator Click Action with Automatic Waiting**

The locator automatically retries the query and action until the element is ready or a timeout occurs.

Sources: [packages/puppeteer-core/src/api/locators/locators.ts:200-500]()

---

## Input Simulation

### Input Device Architecture

Puppeteer provides three input device classes, each with protocol-specific implementations:

```mermaid
graph TB
    subgraph "AbstractInput"
        Keyboard["Keyboard"]
        Mouse["Mouse"]
        Touchscreen["Touchscreen"]
    end
    
    subgraph "CDPImpl"
        CdpKeyboard["CdpKeyboard"]
        CdpMouse["CdpMouse"]
        CdpSession["CDPSession"]
    end
    
    subgraph "BiDiImpl"
        BidiKeyboard["BidiKeyboard"]
        BidiMouse["BidiMouse"]
    end
    
    Keyboard -.implements.-> CdpKeyboard
    Mouse -.implements.-> CdpMouse
    Keyboard -.implements.-> BidiKeyboard
    Mouse -.implements.-> BidiMouse
    
    CdpKeyboard --> CdpSession
    CdpMouse --> CdpSession
```

**Diagram: Input Device Implementation Hierarchy**

Each input device has an abstract base class with protocol-specific implementations that send appropriate CDP or BiDi commands.

Sources: [packages/puppeteer-core/src/api/Input.ts:1-50](), [packages/puppeteer-core/src/cdp/Input.ts:1-100](), [packages/puppeteer-core/src/bidi/Input.ts:1-100]()

### Keyboard Input

The `Keyboard` class simulates keyboard events (`down`, `up`, `press`, `type`, `sendCharacter`).

Sources: [packages/puppeteer-core/src/api/Input.ts:200-400](), [packages/puppeteer-core/src/cdp/Input.ts:100-300]()

### Mouse Input

The `Mouse` class simulates mouse movements, clicks, and wheel operations (`move`, `click`, `down`, `up`, `wheel`, `drag`).

Sources: [packages/puppeteer-core/src/api/Input.ts:500-568](), [packages/puppeteer-core/src/cdp/Input.ts:400-600]()

### Touchscreen Input

The `Touchscreen` class simulates touch interactions (`tap`, `touchStart`, `touchMove`, `touchEnd`).

Sources: [packages/puppeteer-core/src/api/Input.ts:568](), [packages/puppeteer-core/src/cdp/Input.ts:653]()

---

## Waiting Strategies

### WaitTask: The Core Waiting Mechanism

`WaitTask` implements the polling logic used by `waitForSelector`, `waitForFunction`, and Locators:

```mermaid
graph TB
    subgraph "WaitTaskComponents"
        WT["WaitTask<T>"]
        Realm["Realm"]
        Poller["Poller<T>"]
        Result["Deferred<HandleFor<T>>"]
    end
    
    WT --> Realm
    WT --> Result
    Realm -->|"evaluateHandle()"| Poller
```

**Diagram: WaitTask Architecture**

`WaitTask` creates a `Poller` in the page context that repeatedly evaluates the predicate function using the selected polling strategy.

Sources: [packages/puppeteer-core/src/common/WaitTask.ts:1-150]()

### Polling Strategies

| Strategy | Description | When to Use |
|----------|-------------|-------------|
| `raf` | Polls on `requestAnimationFrame` | Observing style/layout changes (default) |
| `mutation` | Polls on DOM mutations via `MutationObserver` | Waiting for DOM structure changes |
| `number` (ms) | Polls at fixed interval | Custom timing requirements |

Sources: [packages/puppeteer-core/src/common/WaitTask.ts:90-140]()

---

## Query Handler System

### QueryHandler Registry

Puppeteer supports multiple selector syntaxes through the `QueryHandler` system:

| Prefix | Handler | Example | Description |
|--------|---------|---------|-------------|
| (none) | CSS | `div.class` | Standard CSS selector |
| `xpath/` | XPath | `xpath//div[@class]` | XPath expression |
| `text/` | Text | `text/Submit` | Match element text content |
| `aria/` | ARIA | `aria/Button[name="Submit"]` | Match by ARIA role and name |
| `pierce/` | Pierce | `pierce/div` | Pierce shadow DOM boundaries |

Sources: [packages/puppeteer-core/src/common/QueryHandler.ts:1-150](), [packages/puppeteer-core/src/common/GetQueryHandler.ts:1-50]()

### P-Selectors and Shadow DOM Piercing

Complex P-selectors (`PQueryEngine`) enable traversal across shadow DOM boundaries using combinators like `>>>` and `>>>>`, while delegating specific queries to built-in handlers (text, aria, xpath).

Sources: [packages/puppeteer-core/src/injected/PQuerySelector.ts:1-180](), [packages/puppeteer-core/src/injected/util.ts:1-79]()

---

## Key Takeaways

1. **Two Interaction Models**: ElementHandle for direct access, Locator for reliability with automatic waiting.
2. **Input Simulation**: Protocol-agnostic Keyboard, Mouse, and Touchscreen classes with CDP and BiDi implementations.
3. **Waiting Strategies**: `WaitTask` implements polling strategies (`raf`, `mutation`, interval) for robust wait tasks.
4. **Query Handler System**: Extensible selector engine supporting CSS, XPath, text, ARIA, and shadow-piercing P-selectors.

Sources: [packages/puppeteer-core/src/api/ElementHandle.ts](), [packages/puppeteer-core/src/api/locators/locators.ts](), [packages/puppeteer-core/src/api/Input.ts](), [packages/puppeteer-core/src/common/WaitTask.ts](), [packages/puppeteer-core/src/common/QueryHandler.ts]()

---

# Page: Network and Request Handling

# Network and Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.httprequest.asfetchrequest.md](docs/api/puppeteer.httprequest.asfetchrequest.md)
- [docs/api/puppeteer.httprequest.md](docs/api/puppeteer.httprequest.md)
- [docs/api/puppeteer.httprequest.postdata.md](docs/api/puppeteer.httprequest.postdata.md)
- [docs/api/puppeteer.httpresponse.asfetchresponse.md](docs/api/puppeteer.httpresponse.asfetchresponse.md)
- [docs/api/puppeteer.httpresponse.buffer.md](docs/api/puppeteer.httpresponse.buffer.md)
- [docs/api/puppeteer.httpresponse.content.md](docs/api/puppeteer.httpresponse.content.md)
- [docs/api/puppeteer.httpresponse.headers.md](docs/api/puppeteer.httpresponse.headers.md)
- [docs/api/puppeteer.httpresponse.md](docs/api/puppeteer.httpresponse.md)
- [docs/api/puppeteer.httpresponse.text.md](docs/api/puppeteer.httpresponse.text.md)
- [docs/api/puppeteer.internalnetworkconditions.md](docs/api/puppeteer.internalnetworkconditions.md)
- [docs/api/puppeteer.networkconditions.md](docs/api/puppeteer.networkconditions.md)
- [docs/api/puppeteer.page.emulatemediafeatures.md](docs/api/puppeteer.page.emulatemediafeatures.md)
- [docs/api/puppeteer.page.emulatenetworkconditions.md](docs/api/puppeteer.page.emulatenetworkconditions.md)
- [docs/api/puppeteer.page.setofflinemode.md](docs/api/puppeteer.page.setofflinemode.md)
- [docs/api/puppeteer.predefinednetworkconditions.md](docs/api/puppeteer.predefinednetworkconditions.md)
- [docs/api/puppeteer.tracing.stop.md](docs/api/puppeteer.tracing.stop.md)
- [packages/puppeteer-core/src/api/HTTPRequest.ts](packages/puppeteer-core/src/api/HTTPRequest.ts)
- [packages/puppeteer-core/src/api/HTTPResponse.test.ts](packages/puppeteer-core/src/api/HTTPResponse.test.ts)
- [packages/puppeteer-core/src/api/HTTPResponse.ts](packages/puppeteer-core/src/api/HTTPResponse.ts)
- [packages/puppeteer-core/src/bidi/HTTPRequest.ts](packages/puppeteer-core/src/bidi/HTTPRequest.ts)
- [packages/puppeteer-core/src/bidi/HTTPResponse.test.ts](packages/puppeteer-core/src/bidi/HTTPResponse.test.ts)
- [packages/puppeteer-core/src/bidi/HTTPResponse.ts](packages/puppeteer-core/src/bidi/HTTPResponse.ts)
- [packages/puppeteer-core/src/cdp/EmulationManager.ts](packages/puppeteer-core/src/cdp/EmulationManager.ts)
- [packages/puppeteer-core/src/cdp/HTTPRequest.ts](packages/puppeteer-core/src/cdp/HTTPRequest.ts)
- [packages/puppeteer-core/src/cdp/HTTPResponse.test.ts](packages/puppeteer-core/src/cdp/HTTPResponse.test.ts)
- [packages/puppeteer-core/src/cdp/HTTPResponse.ts](packages/puppeteer-core/src/cdp/HTTPResponse.ts)
- [packages/puppeteer-core/src/cdp/NetworkManager.test.ts](packages/puppeteer-core/src/cdp/NetworkManager.test.ts)
- [packages/puppeteer-core/src/cdp/NetworkManager.ts](packages/puppeteer-core/src/cdp/NetworkManager.ts)
- [packages/puppeteer-core/src/cdp/PredefinedNetworkConditions.ts](packages/puppeteer-core/src/cdp/PredefinedNetworkConditions.ts)
- [packages/puppeteer-core/src/util/httpUtils.test.ts](packages/puppeteer-core/src/util/httpUtils.test.ts)
- [packages/puppeteer-core/src/util/httpUtils.ts](packages/puppeteer-core/src/util/httpUtils.ts)
- [test/src/emulation.test.ts](test/src/emulation.test.ts)

</details>



This document covers Puppeteer's network and request handling system, which provides comprehensive control over HTTP traffic between the browser and web servers. The system enables request interception, response modification, network condition emulation, and detailed monitoring of network activity during page automation.

For information about page navigation specifically, see [puppeteer](#3.1). For browser protocol implementations, see [Browser-side and Extension Targets](#3.5).

## Core Architecture and Abstractions

The network handling system is built around two primary abstract base classes: `HTTPRequest` and `HTTPResponse`. These classes provide a unified interface for working with network traffic across both Chrome DevTools Protocol (CDP) and WebDriver BiDi, supporting advanced features like request interception, header normalization, and payload retrieval.

```mermaid
graph TD
    subgraph "Abstract API Layer [packages/puppeteer-core/src/api/]"
        HTTPRequest["HTTPRequest<br/>packages/puppeteer-core/src/api/HTTPRequest.ts"]
        HTTPResponse["HTTPResponse<br/>packages/puppeteer-core/src/api/HTTPResponse.ts"]
    end
    
    subgraph "CDP Implementation [packages/puppeteer-core/src/cdp/]"
        CdpHTTPRequest["CdpHTTPRequest<br/>packages/puppeteer-core/src/cdp/HTTPRequest.ts"]
        CdpHTTPResponse["CdpHTTPResponse<br/>packages/puppeteer-core/src/cdp/HTTPResponse.ts"]
        NetworkManager["NetworkManager<br/>packages/puppeteer-core/src/cdp/NetworkManager.ts"]
    end
    
    subgraph "BiDi Implementation [packages/puppeteer-core/src/bidi/]"
        BidiHTTPRequest["BidiHTTPRequest<br/>packages/puppeteer-core/src/bidi/HTTPRequest.ts"]
        BidiHTTPResponse["BidiHTTPResponse<br/>packages/puppeteer-core/src/bidi/HTTPResponse.ts"]
        BidiRequest["Request<br/>packages/puppeteer-core/src/bidi/core/Request.ts"]
    end
    
    HTTPRequest --> CdpHTTPRequest
    HTTPRequest --> BidiHTTPRequest
    HTTPResponse --> CdpHTTPResponse
    HTTPResponse --> BidiHTTPResponse
    
    CdpHTTPRequest --> NetworkManager
    CdpHTTPRequest --> CdpHTTPResponse
    BidiHTTPRequest --> BidiRequest
    BidiHTTPRequest --> BidiHTTPResponse
```

Sources: [packages/puppeteer-core/src/api/HTTPRequest.ts:180-874](), [packages/puppeteer-core/src/api/HTTPResponse.ts:28-190](), [packages/puppeteer-core/src/cdp/HTTPRequest.ts:31-306](), [packages/puppeteer-core/src/cdp/HTTPResponse.ts:21-172](), [packages/puppeteer-core/src/bidi/HTTPRequest.ts:36-372](), [packages/puppeteer-core/src/bidi/HTTPResponse.ts:22-168]()

## HTTPRequest and HTTPResponse Interfaces

The `HTTPRequest` class represents an HTTP request sent by a page, exposing properties for URL, method, headers, post data, and resource type. The `HTTPResponse` class encapsulates the corresponding response data, providing methods to inspect status codes, headers, and asynchronously retrieve the response body as text, JSON, or binary buffers.

| Method / Property | Purpose | Returns |
|-------------------|---------|---------|
| `HTTPRequest.url()` | Request URL | `string` |
| `HTTPRequest.method()` | HTTP method (GET, POST, etc.) | `string` |
| `HTTPRequest.headers()` | Normalized lowercase request headers | `Record<string, string>` |
| `HTTPRequest.postData()` | Decoded POST body data | `string \| undefined` |
| `HTTPRequest.fetchPostData()` | Fetches POST data asynchronously from browser | `Promise<string \| undefined>` |
| `HTTPResponse.status()` | Response status code | `number` |
| `HTTPResponse.ok()` | Status in range 200-299 or 0 | `boolean` |
| `HTTPResponse.headers()` | Response headers (with lowercased keys) | `Record<string, string>` |
| `HTTPResponse.content()` | Response body buffer | `Promise<Uint8Array>` |
| `HTTPResponse.text()` | UTF-8 decoded response body text | `Promise<string>` |
| `HTTPResponse.json()` | JSON-parsed response body | `Promise<any>` |

Sources: [packages/puppeteer-core/src/api/HTTPRequest.ts:180-874](), [packages/puppeteer-core/src/api/HTTPResponse.ts:28-190]()

## Request Interception System

Request interception allows modification, mocking, or aborting of network requests before they reach the remote server.

### Interception Lifecycle and Flow

```mermaid
graph TD
    PageRequest["Page initiates network request"] --> InterceptionCheck{{"Request interception enabled?"}}
    
    InterceptionCheck -->|"No"| DirectSend["Direct network transmission"]
    InterceptionCheck -->|"Yes"| EmitRequest["Emit PageEvent.Request / Fetch.requestPaused"]
    
    EmitRequest --> QueueHandlers["Queue intercept actions via enqueueInterceptAction()"]
    QueueHandlers --> Finalize["finalizeInterceptions()"]
    
    Finalize --> ActionContinue["_continue() / Fetch.continueRequest"]
    Finalize --> ActionRespond["_respond() / Fetch.fulfillRequest"]
    Finalize --> ActionAbort["_abort() / Fetch.failRequest"]
    
    ActionContinue --> ModifiedNetwork["Modified network request"]
    ActionRespond --> MockedResponse["Mocked response returned to page"]
    ActionAbort --> FailedRequest["PageEvent.RequestFailed"]
```

Sources: [packages/puppeteer-core/src/api/HTTPRequest.ts:180-874](), [packages/puppeteer-core/src/cdp/HTTPRequest.ts:31-306](), [packages/puppeteer-core/src/cdp/NetworkManager.ts:81-501]()

### Interception Methods

- `HTTPRequest._continue(overrides)`: Resumes the request with optional overrides for `url`, `method`, `postData`, and `headers` [packages/puppeteer-core/src/api/HTTPRequest.ts:419-453](), [packages/puppeteer-core/src/cdp/HTTPRequest.ts:209-236]().
- `HTTPRequest._respond(response)`: Fulfills the request with a mock response containing a specified `status`, `headers`, `contentType`, and `body` [packages/puppeteer-core/src/api/HTTPRequest.ts:487-517](), [packages/puppeteer-core/src/cdp/HTTPRequest.ts:238-270]().
- `HTTPRequest.abort(errorCode)`: Aborts the request with an error code like `failed` or `internetdisconnected` [packages/puppeteer-core/src/api/HTTPRequest.ts:533-558]().

Sources: [packages/puppeteer-core/src/api/HTTPRequest.ts:392-558](), [packages/puppeteer-core/src/cdp/HTTPRequest.ts:209-270]()

## Network Event Lifecycle and NetworkManager

In CDP mode, `NetworkManager` [packages/puppeteer-core/src/cdp/NetworkManager.ts:81-501]() coordinates all network-related CDP events (`Network.requestWillBeSent`, `Network.responseReceived`, `Network.loadingFinished`, `Network.loadingFailed`, and `Fetch.requestPaused`). It works alongside `NetworkEventManager` to track in-flight requests and associate extra info events (such as cookies and security headers).

```mermaid
graph LR
    CDPSession["CDPSession"] -->|"Network.requestWillBeSent"| NetworkManager["NetworkManager"]
    NetworkManager --> NetworkEventManager["NetworkEventManager"]
    NetworkEventManager --> CdpHTTPRequest["CdpHTTPRequest"]
    CdpHTTPRequest --> EmitRequest["PageEvent.Request"]
    
    CDPSession -->|"Network.responseReceived"| NetworkManager
    NetworkManager --> CdpHTTPResponse["CdpHTTPResponse"]
    CdpHTTPResponse --> EmitResponse["PageEvent.Response"]
    
    CDPSession -->|"Network.loadingFinished"| NetworkManager
    NetworkManager --> EmitFinished["PageEvent.RequestFinished"]
```

Sources: [packages/puppeteer-core/src/cdp/NetworkManager.ts:81-123](), [packages/puppeteer-core/src/cdp/HTTPRequest.ts:31-128](), [packages/puppeteer-core/src/cdp/HTTPResponse.ts:21-65]()

## Emulated Network Conditions

Puppeteer supports emulating various network profiles through `NetworkConditions` [packages/puppeteer-core/src/cdp/NetworkManager.ts:35-58]() and `Page.emulateNetworkConditions()`. Throttling and offline modes are managed via CDP emulation commands dispatched by `NetworkManager`.

```typescript
export interface NetworkConditions {
  offline?: boolean;
  download?: number; // bytes/s
  upload?: number;   // bytes/s
  latency?: number;  // ms
}
```

When network conditions are applied, `NetworkManager` configures the underlying `CDPSession` with network emulation parameters to simulate bandwidth limits, packet latency, and offline states.

Sources: [packages/puppeteer-core/src/cdp/NetworkManager.ts:35-68](), [docs/api/puppeteer.networkconditions.md:5-116]()

Sources: [packages/puppeteer-core/src/cdp/NetworkManager.ts:35-68](), [docs/api/puppeteer.networkconditions.md:5-116]()

---

# Page: Protocol Implementations

# Protocol Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.browser.process.md](docs/api/puppeteer.browser.process.md)
- [docs/api/puppeteer.browser.useragent.md](docs/api/puppeteer.browser.useragent.md)
- [docs/api/puppeteer.cdpsession.connection.md](docs/api/puppeteer.cdpsession.connection.md)
- [docs/api/puppeteer.cdpsession.detach.md](docs/api/puppeteer.cdpsession.detach.md)
- [docs/api/puppeteer.cdpsession.id.md](docs/api/puppeteer.cdpsession.id.md)
- [docs/api/puppeteer.cdpsession.md](docs/api/puppeteer.cdpsession.md)
- [docs/api/puppeteer.cdpsession.send.md](docs/api/puppeteer.cdpsession.send.md)
- [docs/api/puppeteer.commandoptions.md](docs/api/puppeteer.commandoptions.md)
- [docs/api/puppeteer.connection.send.md](docs/api/puppeteer.connection.send.md)
- [docs/api/puppeteer.wsoptions.md](docs/api/puppeteer.wsoptions.md)
- [docs/browsers-api/browsers.computesystemexecutablepath.md](docs/browsers-api/browsers.computesystemexecutablepath.md)
- [docs/guides/browser-management.md](docs/guides/browser-management.md)
- [docs/guides/cookies.md](docs/guides/cookies.md)
- [docs/guides/files.md](docs/guides/files.md)
- [docs/guides/installation.md](docs/guides/installation.md)
- [docs/guides/page-interactions.md](docs/guides/page-interactions.md)
- [docs/webdriver-bidi.md](docs/webdriver-bidi.md)
- [packages/puppeteer-core/src/api/CDPSession.ts](packages/puppeteer-core/src/api/CDPSession.ts)
- [packages/puppeteer-core/src/bidi/BidiOverCdp.ts](packages/puppeteer-core/src/bidi/BidiOverCdp.ts)
- [packages/puppeteer-core/src/bidi/CDPSession.ts](packages/puppeteer-core/src/bidi/CDPSession.ts)
- [packages/puppeteer-core/src/bidi/Connection.ts](packages/puppeteer-core/src/bidi/Connection.ts)
- [packages/puppeteer-core/src/bidi/Deserializer.ts](packages/puppeteer-core/src/bidi/Deserializer.ts)
- [packages/puppeteer-core/src/bidi/Serializer.ts](packages/puppeteer-core/src/bidi/Serializer.ts)
- [packages/puppeteer-core/src/bidi/core/Browser.ts](packages/puppeteer-core/src/bidi/core/Browser.ts)
- [packages/puppeteer-core/src/bidi/core/BrowsingContext.ts](packages/puppeteer-core/src/bidi/core/BrowsingContext.ts)
- [packages/puppeteer-core/src/bidi/core/Connection.ts](packages/puppeteer-core/src/bidi/core/Connection.ts)
- [packages/puppeteer-core/src/bidi/core/Navigation.ts](packages/puppeteer-core/src/bidi/core/Navigation.ts)
- [packages/puppeteer-core/src/bidi/core/Realm.ts](packages/puppeteer-core/src/bidi/core/Realm.ts)
- [packages/puppeteer-core/src/bidi/core/Request.ts](packages/puppeteer-core/src/bidi/core/Request.ts)
- [packages/puppeteer-core/src/bidi/core/Session.ts](packages/puppeteer-core/src/bidi/core/Session.ts)
- [packages/puppeteer-core/src/bidi/core/UserContext.ts](packages/puppeteer-core/src/bidi/core/UserContext.ts)
- [packages/puppeteer-core/src/bidi/core/UserPrompt.ts](packages/puppeteer-core/src/bidi/core/UserPrompt.ts)
- [packages/puppeteer-core/src/cdp/CdpSession.ts](packages/puppeteer-core/src/cdp/CdpSession.ts)
- [packages/puppeteer-core/src/cdp/Connection.ts](packages/puppeteer-core/src/cdp/Connection.ts)
- [packages/puppeteer-core/src/common/BrowserWebSocketTransport.ts](packages/puppeteer-core/src/common/BrowserWebSocketTransport.ts)
- [packages/puppeteer-core/src/common/CallbackRegistry.ts](packages/puppeteer-core/src/common/CallbackRegistry.ts)
- [packages/puppeteer-core/src/node/NodeWebSocketTransport.test.ts](packages/puppeteer-core/src/node/NodeWebSocketTransport.test.ts)
- [packages/puppeteer-core/src/node/NodeWebSocketTransport.ts](packages/puppeteer-core/src/node/NodeWebSocketTransport.ts)
- [packages/puppeteer-core/src/node/ScreenRecorder.test.ts](packages/puppeteer-core/src/node/ScreenRecorder.test.ts)
- [packages/puppeteer-core/src/node/ScreenRecorder.ts](packages/puppeteer-core/src/node/ScreenRecorder.ts)
- [packages/puppeteer-core/src/util/incremental-id-generator.ts](packages/puppeteer-core/src/util/incremental-id-generator.ts)

</details>



This document covers Puppeteer's dual-protocol architecture, which natively supports both the Chrome DevTools Protocol (CDP) and the W3C WebDriver BiDi protocol. It details low-level connection transports, message serialization, command correlation registries, core protocol abstraction layers, and the bridge mechanism that allows WebDriver BiDi to run on top of CDP.

---

## 1. Connection Transports and WebSocket Management

Puppeteer communicates with browser instances via transport layers implementing the `ConnectionTransport` interface. In Node.js environments, WebSocket communication is handled by `NodeWebSocketTransport` [packages/puppeteer-core/src/node/NodeWebSocketTransport.ts:53-158]().

### Transport Architecture

```mermaid
graph TB
    subgraph "Transport Layer"
        NodeWS["NodeWebSocketTransport<br/>packages/puppeteer-core/src/node/NodeWebSocketTransport.ts"]
        WSClient["NodeWebSocket (ws)<br/>WebSocket Client"]
    end
    
    subgraph "Connection Layer"
        BidiConn["BidiConnection<br/>packages/puppeteer-core/src/bidi/Connection.ts"]
        CdpConn["Connection (CDP)<br/>packages/puppeteer-core/src/cdp/Connection.ts"]
    end
    
    NodeWS --> WSClient
    BidiConn --> NodeWS
    CdpConn --> NodeWS
```

Sources: [packages/puppeteer-core/src/node/NodeWebSocketTransport.ts:53-158](), [packages/puppeteer-core/src/bidi/Connection.ts:48-83](), [packages/puppeteer-core/src/cdp/Connection.ts:32-74]()

### Keep-Alive and Payload Handling
`NodeWebSocketTransport` implements connection resilience features:
- **Keep-Alive Ping/Pong**: To detect silent socket drops (e.g., terminated browser processes or load balancers dropping idle connections), `NodeWebSocketTransport` periodically sends ping frames and expects pongs (`DEFAULT_KEEP_ALIVE_INTERVAL_MS` defaults to `30,000` ms) [packages/puppeteer-core/src/node/NodeWebSocketTransport.ts:18-141](). If a pong is missing, it invokes `#ws.terminate()` to trigger local close handlers.
- **Payload Limits**: Limits inbound message sizes via `DEFAULT_MAX_PAYLOAD_BYTES` (`256 MB`) unless configured otherwise [packages/puppeteer-core/src/node/NodeWebSocketTransport.ts:25-66]().

Sources: [packages/puppeteer-core/src/node/NodeWebSocketTransport.ts:18-158]()

---

## 2. WebDriver BiDi Implementation

The WebDriver BiDi implementation is structured into core protocol entities (`core/Session`, `core/Browser`, `core/UserContext`, `core/BrowsingContext`) and high-level wrappers.

### BiDi Core Entity Flow

```mermaid
graph LR
    subgraph "Code Entity Space"
        Session["Session<br/>packages/puppeteer-core/src/bidi/core/Session.ts"]
        Browser["Browser<br/>packages/puppeteer-core/src/bidi/core/Browser.ts"]
        UserContext["UserContext<br/>packages/puppeteer-core/src/bidi/core/UserContext.ts"]
        BrowsingContext["BrowsingContext<br/>packages/puppeteer-core/src/bidi/core/BrowsingContext.ts"]
        Request["Request<br/>packages/puppeteer-core/src/bidi/core/Request.ts"]
    end
    
    Session --> Browser
    Browser --> UserContext
    UserContext --> BrowsingContext
    BrowsingContext --> Request
```

Sources: [packages/puppeteer-core/src/bidi/core/Session.ts:23-162](), [packages/puppeteer-core/src/bidi/core/Browser.ts:33-188](), [packages/puppeteer-core/src/bidi/core/UserContext.ts:32-238](), [packages/puppeteer-core/src/bidi/core/BrowsingContext.ts:100-238](), [packages/puppeteer-core/src/bidi/core/Request.ts:20-154]()

### Session Initialization and Command Dispatch
- **`Session`**: Created via `Session.from()`, negotiating capabilities using `session.new` and maintaining an event emitter mapping for protocol events [packages/puppeteer-core/src/bidi/core/Session.ts:27-75]().
- **`BidiConnection`**: Manages outbound command serialization and callback correlation using `CallbackRegistry`. When `send()` is invoked, it serializes commands with an incremental ID and registers a pending promise handler [packages/puppeteer-core/src/bidi/Connection.ts:123-140](). Inbound messages are routed based on `type` (`success`, `error`, or `event`) [packages/puppeteer-core/src/bidi/Connection.ts:145-191]().

Sources: [packages/puppeteer-core/src/bidi/core/Session.ts:23-75](), [packages/puppeteer-core/src/bidi/Connection.ts:48-191]()

---

## 3. Chrome DevTools Protocol (CDP) Integration

For Chromium-based browsers where full feature parity over BiDi is still evolving, Puppeteer relies heavily on CDP.

### CDP Connection & Session Routing
- **`Connection`**: The primary CDP communication manager (`packages/puppeteer-core/src/cdp/Connection.ts:32-228`). It handles raw JSON serialization of methods (`Target.attachToTarget`, `Page.navigate`, etc.) and dispatches incoming messages.
- **Session Multiplexing**: Sub-targets (like OOPIFs, workers, or extensions) are managed via `CdpCDPSession` instances created upon receiving `Target.attachedToTarget` events [packages/puppeteer-core/src/cdp/Connection.ts:209-224]().

Sources: [packages/puppeteer-core/src/cdp/Connection.ts:32-228](), [packages/puppeteer-core/src/cdp/CdpSession.ts:1-100]()

---

## 4. BiDi-over-CDP Bridge (`connectBidiOverCdp`)

When running BiDi-dependent features against browsers that only expose a CDP endpoint, Puppeteer embeds `chromium-bidi` via `connectBidiOverCdp` [packages/puppeteer-core/src/bidi/BidiOverCdp.ts:21-68]().

### Bridge Component Relationships

```mermaid
graph TB
    subgraph "Puppeteer BiDi Client"
        BidiConn["BidiConnection<br/>packages/puppeteer-core/src/bidi/Connection.ts"]
    end
    
    subgraph "Bridge Adapters"
        NoOpTransport["NoOpTransport<br/>packages/puppeteer-core/src/bidi/BidiOverCdp.ts"]
        BidiServer["BidiServer<br/>(chromium-bidi)"]
        CdpAdapter["CdpConnectionAdapter<br/>packages/puppeteer-core/src/bidi/BidiOverCdp.ts"]
        ClientAdapter["CDPClientAdapter<br/>packages/puppeteer-core/src/bidi/BidiOverCdp.ts"]
    end
    
    subgraph "CDP Core"
        CdpConnection["Connection (CDP)<br/>packages/puppeteer-core/src/cdp/Connection.ts"]
    end
    
    BidiConn --> NoOpTransport
    NoOpTransport --> BidiServer
    BidiServer --> CdpAdapter
    CdpAdapter --> ClientAdapter
    ClientAdapter --> CdpConnection
```

### Bridge Execution Flow
1. `connectBidiOverCdp` initializes a `NoOpTransport` and wraps the CDP connection with `CdpConnectionAdapter` [packages/puppeteer-core/src/bidi/BidiOverCdp.ts:31-46]().
2. `BidiServer.createAndStart()` starts a local BiDi server instance that accepts WebDriver BiDi commands from Puppeteer's `BidiConnection` and translates them into CDP commands [packages/puppeteer-core/src/bidi/BidiOverCdp.ts:59-66]().
3. `CDPClientAdapter` proxies commands (`sendCommand`) between `chromium-bidi` and Puppeteer's underlying `CDPSession` or `CdpConnection` [packages/puppeteer-core/src/bidi/BidiOverCdp.ts:119-176]().

Sources: [packages/puppeteer-core/src/bidi/BidiOverCdp.ts:21-212]()

---

# Page: JavaScript Execution and Realms

# JavaScript Execution and Realms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.consolemessage.frame.md](docs/api/puppeteer.consolemessage.frame.md)
- [docs/api/puppeteer.consolemessage.md](docs/api/puppeteer.consolemessage.md)
- [docs/api/puppeteer.consolemessage.page.md](docs/api/puppeteer.consolemessage.page.md)
- [docs/api/puppeteer.consolemessage.worker.md](docs/api/puppeteer.consolemessage.worker.md)
- [docs/api/puppeteer.webworker.md](docs/api/puppeteer.webworker.md)
- [docs/api/puppeteer.webworker.waitforfunction.md](docs/api/puppeteer.webworker.waitforfunction.md)
- [docs/guides/javascript-execution.md](docs/guides/javascript-execution.md)
- [docs/guides/network-interception.md](docs/guides/network-interception.md)
- [docs/guides/screen-configuration.md](docs/guides/screen-configuration.md)
- [docs/guides/window-management.md](docs/guides/window-management.md)
- [packages/puppeteer-core/function-fixture.mjs](packages/puppeteer-core/function-fixture.mjs)
- [packages/puppeteer-core/src/api/WebWorker.ts](packages/puppeteer-core/src/api/WebWorker.ts)
- [packages/puppeteer-core/src/bidi/ExposedFunction.ts](packages/puppeteer-core/src/bidi/ExposedFunction.ts)
- [packages/puppeteer-core/src/bidi/Realm.ts](packages/puppeteer-core/src/bidi/Realm.ts)
- [packages/puppeteer-core/src/bidi/util.ts](packages/puppeteer-core/src/bidi/util.ts)
- [packages/puppeteer-core/src/cdp/ExecutionContext.ts](packages/puppeteer-core/src/cdp/ExecutionContext.ts)
- [packages/puppeteer-core/src/cdp/Frame.ts](packages/puppeteer-core/src/cdp/Frame.ts)
- [packages/puppeteer-core/src/cdp/FrameManager.ts](packages/puppeteer-core/src/cdp/FrameManager.ts)
- [packages/puppeteer-core/src/cdp/IsolatedWorld.ts](packages/puppeteer-core/src/cdp/IsolatedWorld.ts)
- [packages/puppeteer-core/src/cdp/JSHandle.ts](packages/puppeteer-core/src/cdp/JSHandle.ts)
- [packages/puppeteer-core/src/cdp/WebWorker.ts](packages/puppeteer-core/src/cdp/WebWorker.ts)
- [packages/puppeteer-core/src/cdp/utils.ts](packages/puppeteer-core/src/cdp/utils.ts)
- [packages/puppeteer-core/src/common/ConsoleMessage.ts](packages/puppeteer-core/src/common/ConsoleMessage.ts)
- [packages/puppeteer-core/src/injected/TextContent.ts](packages/puppeteer-core/src/injected/TextContent.ts)
- [packages/puppeteer-core/src/util/Function.test.ts](packages/puppeteer-core/src/util/Function.test.ts)
- [packages/puppeteer-core/src/util/Function.ts](packages/puppeteer-core/src/util/Function.ts)
- [test/src/console.test.ts](test/src/console.test.ts)
- [test/src/worker.test.ts](test/src/worker.test.ts)

</details>



This page documents the system for executing JavaScript code in browser contexts, including the abstraction layers, isolated execution environments (realms), and waiting mechanisms. For information about Page and Frame navigation, see [packages/puppeteer-core/src/cdp/Frame.ts:148-235](). For protocol-level differences between CDP and BiDi, see [packages/puppeteer-core/src/bidi/Realm.ts:53-125]().

## Overview

JavaScript execution in Puppeteer operates through **realms**, which represent isolated JavaScript execution contexts within frames or workers. The system provides:

- **Abstract Realm API**: Protocol-agnostic interface for code evaluation (`Realm`)
- **CDP ExecutionContext**: Low-level Chrome DevTools Protocol execution context (`ExecutionContext`)
- **CDP IsolatedWorld**: Wrapper around `ExecutionContext` with lifecycle management (`IsolatedWorld`)
- **BiDi Realm**: WebDriver BiDi implementation of realms (`BidiRealm`)
- **WaitTask**: Mechanism for polling conditions within realms
- **Utility Injection**: Automatic injection of helper functions via `scriptInjector`

Sources: [packages/puppeteer-core/src/api/Realm.js:1-200](), [packages/puppeteer-core/src/cdp/IsolatedWorld.ts:69-88]()

---

## Realm Abstraction Layer

The `Realm` class provides a protocol-agnostic interface for JavaScript execution. Both CDP (`IsolatedWorld`) and BiDi (`BidiRealm`) implement this abstraction.

**Key Responsibilities:**
- Evaluate JavaScript code and return results
- Evaluate JavaScript and return handles to remote objects
- Manage task scheduling for wait operations (`TaskManager`)
- Adopt/transfer handles between realms

Sources: [packages/puppeteer-core/src/cdp/IsolatedWorld.ts:69-186](), [packages/puppeteer-core/src/bidi/Realm.ts:53-125]()

---

## Architecture Overview

Title: "Puppeteer Realm and Execution Subsystem Architecture"
```mermaid
graph TB
    subgraph "Abstract Layer"
        Realm["Realm<br/>evaluate(), evaluateHandle(),<br/>waitForFunction()"]
    end
    
    subgraph "CDP Implementation"
        IsolatedWorld["IsolatedWorld<br/>Lifecycle management<br/>Context tracking"]
        ExecutionContext["ExecutionContext<br/>CDP protocol calls<br/>Runtime.evaluate"]
        MAIN_WORLD["MAIN_WORLD<br/>Page's default context"]
        PUPPETEER_WORLD["PUPPETEER_WORLD<br/>Isolated utility context"]
    end
    
    subgraph "BiDi Implementation"
        BidiRealm["BidiRealm<br/>WebDriver BiDi calls"]
    end
    
    subgraph "Supporting Systems"
        WaitTask["WaitTask<br/>Polling mechanism"]
        LazyArg["LazyArg<br/>Deferred arguments"]
    end
    
    Realm -.implements.-> IsolatedWorld
    Realm -.implements.-> BidiRealm
    IsolatedWorld --> ExecutionContext
    IsolatedWorld --> MAIN_WORLD
    IsolatedWorld --> PUPPETEER_WORLD
    WaitTask --> LazyArg
```
Sources: [packages/puppeteer-core/src/cdp/IsolatedWorld.ts:69-90](), [packages/puppeteer-core/src/cdp/ExecutionContext.ts:94-122](), [packages/puppeteer-core/src/bidi/Realm.ts:53-65]()

---

## CDP ExecutionContext

The `ExecutionContext` class represents a single JavaScript execution context in the Chrome DevTools Protocol. Each context has a unique numeric ID and can execute JavaScript code.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `#id` | `number` | CDP execution context ID |
| `#client` | `CDPSession` | CDP session for protocol communication |
| `#world` | `IsolatedWorld` | Parent isolated world |
| `#bindings` | `Map<string, Binding>` | Installed function bindings |

Sources: [packages/puppeteer-core/src/cdp/ExecutionContext.ts:86-122]()

### Key Methods

- `evaluate(pageFunction, ...args)`: Evaluates JavaScript and returns the result value.
- `evaluateHandle(pageFunction, ...args)`: Evaluates JavaScript and returns a `JSHandle` to the remote object.

Sources: [packages/puppeteer-core/src/cdp/ExecutionContext.ts:286-353]()

### Evaluation Flow

Title: "CDP ExecutionContext Evaluation Flow"
```mermaid
graph TB
    UserCode["CdpFrame / IsolatedWorld<br/>evaluate(fn, ...args)"]
    ExecutionContext["ExecutionContext<br/>Protocol implementation"]
    
    subgraph "Evaluation Types"
        StringEval["String Evaluation<br/>Runtime.evaluate"]
        FunctionEval["Function Evaluation<br/>Runtime.callFunctionOn"]
    end
    
    subgraph "CDP Protocol"
        CDPSession["CDPSession.send()<br/>Runtime.evaluate or<br/>Runtime.callFunctionOn"]
    end
    
    subgraph "Result Processing"
        CheckException["Check exceptionDetails"]
        DeserializeValue["valueFromPrimitiveRemoteObject()"]
        CreateHandle["world.createCdpHandle()"]
    end
    
    UserCode --> ExecutionContext
    ExecutionContext --> StringEval
    ExecutionContext --> FunctionEval
    StringEval --> CDPSession
    FunctionEval --> CDPSession
    CDPSession --> CheckException
    CheckException --> DeserializeValue
    CheckException --> CreateHandle
```
Sources: [packages/puppeteer-core/src/cdp/ExecutionContext.ts:355-524]()

### Bindings System

`ExecutionContext` supports exposing Node.js functions to the page context via bindings (`Runtime.addBinding`).

Sources: [packages/puppeteer-core/src/cdp/ExecutionContext.ts:130-174](), [packages/puppeteer-core/src/cdp/ExecutionContext.ts:176-207]()

---

## CDP IsolatedWorld

`IsolatedWorld` wraps `ExecutionContext` and provides lifecycle management. Each frame has two isolated worlds: `MAIN_WORLD` and `PUPPETEER_WORLD`.

Sources: [packages/puppeteer-core/src/cdp/IsolatedWorld.ts:69-110](), [packages/puppeteer-core/src/cdp/Frame.ts:76-89]()

### Context Synchronization

`IsolatedWorld` listens for context creation and destruction events to keep its reference valid.

Sources: [packages/puppeteer-core/src/cdp/IsolatedWorld.ts:102-117]()

---

## Isolated World Types

Puppeteer uses constants to identify the isolated worlds:

| Constant | Value | Usage |
|----------|-------|-------|
| `MAIN_WORLD` | `'__main__'` | Frame's main JavaScript context |
| `PUPPETEER_WORLD` | `'__puppeteer_utility_world__'` | Isolated context for Puppeteer operations |

Sources: [packages/puppeteer-core/src/cdp/IsolatedWorlds.ts:1-20]()

---

## BiDi Realm Implementation

WebDriver BiDi provides native support for realms through the `script` domain, wrapped by `BidiRealm` classes.

Sources: [packages/puppeteer-core/src/bidi/Realm.ts:53-83]()

---

## JavaScript Evaluation Details

Puppeteer supports `evaluate()` for serialized return values and `evaluateHandle()` for references to non-serializable objects (DOM nodes, functions).

Sources: [packages/puppeteer-core/src/api/Realm.js:1-200](), [packages/puppeteer-core/src/bidi/Realm.ts:107-125]()

---

## WaitTask System

`WaitTask` polls for conditions within a realm, supporting strategies like `requestAnimationFrame` (`raf`), `MutationObserver` (`mutation`), or fixed intervals (`setInterval`).

Sources: [packages/puppeteer-core/src/cdp/IsolatedWorld.ts:109]()

---

## LazyArg and PuppeteerUtil

`LazyArg` delays argument evaluation until the execution context is ready, facilitating clean injection of `PuppeteerUtil` helpers.

Sources: [packages/puppeteer-core/src/common/LazyArg.ts:1-37](), [packages/puppeteer-core/src/cdp/ExecutionContext.ts:210-234]()

---

## Console Message Handling

Console messages originating from realms or `CdpWebWorker` targets are captured and forwarded as `ConsoleMessage` objects.

Title: "WebWorker and ConsoleMessage Event Flow"
```mermaid
graph TB
    Worker["CdpWebWorker<br/>#world.emitter.on('consoleapicalled')"]
    CreateMsg["createConsoleMessage()"]
    EmitWorker["WebWorkerEmitter<br/>WebWorkerEvent.Console"]
    PageEmit["PageEvent.Console"]
    
    Worker --> CreateMsg
    CreateMsg --> EmitWorker
    EmitWorker --> PageEmit
```
Sources: [packages/puppeteer-core/src/cdp/WebWorker.ts:84-120](), [packages/puppeteer-core/src/common/ConsoleMessage.ts:61-115]()

---

## Cross-Realm Handle Management

Handles can be adopted or transferred across realms using `adoptBackendNode()` and related routines.

Sources: [packages/puppeteer-core/src/cdp/IsolatedWorld.ts:209-228]()

---

## Error Handling in Evaluation

Exceptions thrown during evaluation are parsed via protocol utilities (`createEvaluationError`, `rewriteEvaluationError`) and annotated with Puppeteer source URLs (`PuppeteerURL`).

Sources: [packages/puppeteer-core/src/cdp/utils.ts:16-91](), [packages/puppeteer-core/src/bidi/util.ts:114-164]()

---

# Page: Instrumentation: Coverage, Tracing, and Accessibility

# Instrumentation: Coverage, Tracing, and Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.coverage.startjscoverage.md](docs/api/puppeteer.coverage.startjscoverage.md)
- [docs/api/puppeteer.imageformat.md](docs/api/puppeteer.imageformat.md)
- [docs/api/puppeteer.jscoverage.start.md](docs/api/puppeteer.jscoverage.start.md)
- [docs/api/puppeteer.jscoverageoptions.md](docs/api/puppeteer.jscoverageoptions.md)
- [docs/api/puppeteer.page.screencast.md](docs/api/puppeteer.page.screencast.md)
- [docs/api/puppeteer.screencastoptions.md](docs/api/puppeteer.screencastoptions.md)
- [docs/api/puppeteer.screenrecorder.md](docs/api/puppeteer.screenrecorder.md)
- [docs/api/puppeteer.screenrecorder.stop.md](docs/api/puppeteer.screenrecorder.stop.md)
- [docs/api/puppeteer.screenshotclip.md](docs/api/puppeteer.screenshotclip.md)
- [docs/api/puppeteer.serializedaxnode.elementhandle.md](docs/api/puppeteer.serializedaxnode.elementhandle.md)
- [docs/api/puppeteer.serializedaxnode.md](docs/api/puppeteer.serializedaxnode.md)
- [docs/api/puppeteer.tracingoptions.md](docs/api/puppeteer.tracingoptions.md)
- [docs/api/puppeteer.videoformat.md](docs/api/puppeteer.videoformat.md)
- [packages/puppeteer-core/src/cdp/Accessibility.ts](packages/puppeteer-core/src/cdp/Accessibility.ts)
- [packages/puppeteer-core/src/cdp/Coverage.ts](packages/puppeteer-core/src/cdp/Coverage.ts)
- [packages/puppeteer-core/src/cdp/LifecycleWatcher.ts](packages/puppeteer-core/src/cdp/LifecycleWatcher.ts)
- [packages/puppeteer-core/src/cdp/Tracing.ts](packages/puppeteer-core/src/cdp/Tracing.ts)
- [test/src/accessibility.test.ts](test/src/accessibility.test.ts)
- [test/src/tracing.test.ts](test/src/tracing.test.ts)

</details>



## Purpose and Scope

The instrumentation subsystem in Puppeteer provides specialized APIs for deep inspection, analysis, and recording of a browser page's execution state, performance, and accessibility tree. These capabilities are primarily exposed via CDP-backed classes and methods attached to `Page`:

- **Code Coverage (`Coverage`, `JSCoverage`, `CSSCoverage`)**: Tracks JavaScript and CSS resource usage during page execution.
- **Tracing (`Tracing`)**: Captures high-detail performance traces via Chromium's tracing infrastructure.
- **Screencasting / Screen Recording (`Page.screencast`, `ScreenRecorder`)**: Records page interactions into video files (such as WebM) using `ffmpeg`.
- **Accessibility (`Accessibility`, `SerializedAXNode`)**: Inspects and queries the browser's accessibility tree (Blink AX Tree) for assistive technologies.

This page covers the architectural design, API surface, configuration options, and protocol integration for each of these instrumentation components.

Sources: [packages/puppeteer-core/src/cdp/Coverage.ts:126-195](), [packages/puppeteer-core/src/cdp/Tracing.ts:64-176](), [packages/puppeteer-core/src/cdp/Accessibility.ts:188-245](), [docs/api/puppeteer.page.screencast.md:5-19]()

---

## Code Coverage System

The Code Coverage System exposes two independent tracking mechanisms through `page.coverage`: `JSCoverage` and `CSSCoverage` [packages/puppeteer-core/src/cdp/Coverage.ts:126-136]().

```mermaid
graph TB
    Page["Page"]
    Coverage["Coverage<br/>packages/puppeteer-core/src/cdp/Coverage.ts:126"]
    JSCov["JSCoverage<br/>packages/puppeteer-core/src/cdp/Coverage.ts:200"]
    CSSCov["CSSCoverage<br/>packages/puppeteer-core/src/cdp/Coverage.ts"]
    
    Page -->|"coverage property"| Coverage
    Coverage -->|"startJSCoverage / stopJSCoverage"| JSCov
    Coverage -->|"startCSSCoverage / stopCSSCoverage"| CSSCov
    
    JSCov -->|returns| JSEntries["JSCoverageEntry[]"]
    CSSCov -->|returns| CSSEntries["CoverageEntry[]"]
```
Sources: [packages/puppeteer-core/src/cdp/Coverage.ts:126-195]()

### JSCoverage and CSSCoverage Options

- **`JSCoverageOptions`**: Configures `resetOnNavigation`, `reportAnonymousScripts`, `includeRawScriptCoverage`, and `useBlockCoverage` [packages/puppeteer-core/src/cdp/Coverage.ts:51-76]().
- **`CSSCoverageOptions`**: Configures `resetOnNavigation` [packages/puppeteer-core/src/cdp/Coverage.ts:82-87]().

Sources: [packages/puppeteer-core/src/cdp/Coverage.ts:51-87]()

---

## Tracing System

The `Tracing` class exposes performance tracing audit interfaces [packages/puppeteer-core/src/cdp/Tracing.ts:49-64](). Tracing allows developers to generate trace files that can be loaded into Chrome DevTools or the timeline viewer [packages/puppeteer-core/src/cdp/Tracing.ts:49-53]().

```mermaid
graph LR
    Start["Tracing.start(options)<br/>packages/puppeteer-core/src/cdp/Tracing.ts:92"] --> Navigate["Page Navigation & Execution"]
    Navigate --> Stop["Tracing.stop()<br/>packages/puppeteer-core/src/cdp/Tracing.ts:149"]
    Stop --> Output["Uint8Array / File Output"]

    subgraph "TracingOptions"
        Opts["path, screenshots, categories, bufferSize<br/>packages/puppeteer-core/src/cdp/Tracing.ts:19"]
    end
    Opts -.-> Start
```
Sources: [packages/puppeteer-core/src/cdp/Tracing.ts:19-46](), [packages/puppeteer-core/src/cdp/Tracing.ts:92-175]()

### Tracing Configuration (`TracingOptions`)

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `path` | `string` | `undefined` | File path to write the trace JSON to disk. |
| `screenshots` | `boolean` | `false` | Whether to capture screenshots in the trace via `disabled-by-default-devtools.screenshot`. |
| `categories` | `string[]` | Default categories list | Custom trace categories to include/exclude (prefix with `-` to exclude). |
| `bufferSize` | `number` | Chromium default (200MB) | Size of the trace buffer in kilobytes. |

Sources: [packages/puppeteer-core/src/cdp/Tracing.ts:19-46]()

---

## Screencasting and Screen Recording

Puppeteer supports capturing a video recording or screencast of a page via `Page.screencast()` (and modern equivalents like `Page.record()`) [docs/api/puppeteer.page.screencast.md:7-17]().

```mermaid
graph TB
    PageAPI["Page.screencast(options)<br/>docs/api/puppeteer.page.screencast.md:17"] --> Recorder["ScreenRecorder<br/>docs/api/puppeteer.page.screencast.md:53"]
    Recorder --> Interact["Page Interactions"]
    Interact --> Stop["ScreenRecorder.stop()"]
    Stop --> VideoFile["WebM / Video Output"]

    subgraph "ScreencastOptions"
        SOpts["format, fps, quality, scale, speed, ffmpegPath<br/>docs/api/puppeteer.screencastoptions.md"]
    end
    SOpts -.-> PageAPI
```
Sources: [docs/api/puppeteer.page.screencast.md:5-84](), [docs/api/puppeteer.screencastoptions.md:5-290]()

---

## Accessibility Tree API

The `Accessibility` class provides methods to inspect Blink's accessibility tree [packages/puppeteer-core/src/cdp/Accessibility.ts:167-188](). The primary method `snapshot()` returns a `SerializedAXNode` representing the accessible nodes of the page [packages/puppeteer-core/src/cdp/Accessibility.ts:241-245]().

```mermaid
graph TB
    PageObj["Page"] --> A11y["Accessibility<br/>packages/puppeteer-core/src/cdp/Accessibility.ts:188"]
    A11y --> Snapshot["Accessibility.snapshot(options)<br/>packages/puppeteer-core/src/cdp/Accessibility.ts:241"]
    Snapshot --> AXNode["SerializedAXNode<br/>packages/puppeteer-core/src/cdp/Accessibility.ts:18"]

    subgraph "SnapshotOptions"
        SO["interestingOnly<br/>includeIframes<br/>root<br/>packages/puppeteer-core/src/cdp/Accessibility.ts:146"]
    end
    SO -.-> Snapshot
```
Sources: [packages/puppeteer-core/src/cdp/Accessibility.ts:18-141](), [packages/puppeteer-core/src/cdp/Accessibility.ts:146-164](), [packages/puppeteer-core/src/cdp/Accessibility.ts:188-245]()

### SerializedAXNode Structure

`SerializedAXNode` captures semantic roles, names, values, and states matching WAI-ARIA specifications [packages/puppeteer-core/src/cdp/Accessibility.ts:18-141]():

- **`role`**: WAI-ARIA role (e.g., `RootWebArea`, `textbox`, `button`, `heading`) [packages/puppeteer-core/src/cdp/Accessibility.ts:22]()
- **`name`**: Human-readable accessible name [packages/puppeteer-core/src/cdp/Accessibility.ts:26]()
- **`value`**: Current value for input elements [packages/puppeteer-core/src/cdp/Accessibility.ts:30]()
- **`children`**: Nested child `SerializedAXNode` entries [packages/puppeteer-core/src/cdp/Accessibility.ts:118]()
- **`focused`, `disabled`, `readonly`, `required`, `checked`**: Interactive states [packages/puppeteer-core/src/cdp/Accessibility.ts:47-67]()

Sources: [packages/puppeteer-core/src/cdp/Accessibility.ts:18-141](), [docs/api/puppeteer.serializedaxnode.md:5-494]()

---

# Page: Utilities and Internal Infrastructure

# Utilities and Internal Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.connection.md](docs/api/puppeteer.connection.md)
- [docs/api/puppeteer.debug_prefixes.md](docs/api/puppeteer.debug_prefixes.md)
- [docs/api/puppeteer.debugprefix.md](docs/api/puppeteer.debugprefix.md)
- [docs/api/puppeteer.elementfor.md](docs/api/puppeteer.elementfor.md)
- [docs/api/puppeteer.elementhandle.screenshot.md](docs/api/puppeteer.elementhandle.screenshot.md)
- [docs/api/puppeteer.frame.addstyletag.md](docs/api/puppeteer.frame.addstyletag.md)
- [docs/api/puppeteer.logger.md](docs/api/puppeteer.logger.md)
- [docs/api/puppeteer.loggerfunction.md](docs/api/puppeteer.loggerfunction.md)
- [docs/api/puppeteer.nodefor.md](docs/api/puppeteer.nodefor.md)
- [docs/api/puppeteer.page.addstyletag.md](docs/api/puppeteer.page.addstyletag.md)
- [docs/api/puppeteer.page.screenshot.md](docs/api/puppeteer.page.screenshot.md)
- [docs/api/puppeteer.page.waitfornetworkidle.md](docs/api/puppeteer.page.waitfornetworkidle.md)
- [docs/api/puppeteer.protocolerror.md](docs/api/puppeteer.protocolerror.md)
- [docs/api/puppeteer.puppeteererror.md](docs/api/puppeteer.puppeteererror.md)
- [docs/api/puppeteer.timeouterror.md](docs/api/puppeteer.timeouterror.md)
- [docs/api/puppeteer.unsupportedoperation.md](docs/api/puppeteer.unsupportedoperation.md)
- [docs/api/puppeteer.waitfornetworkidleoptions.md](docs/api/puppeteer.waitfornetworkidleoptions.md)
- [packages/puppeteer-core/src/common/Debug.ts](packages/puppeteer-core/src/common/Debug.ts)
- [packages/puppeteer-core/src/common/Errors.ts](packages/puppeteer-core/src/common/Errors.ts)
- [packages/puppeteer-core/src/common/types.ts](packages/puppeteer-core/src/common/types.ts)
- [packages/puppeteer-core/src/util/Deferred.ts](packages/puppeteer-core/src/util/Deferred.ts)
- [packages/puppeteer-core/src/util/decorators.test.ts](packages/puppeteer-core/src/util/decorators.test.ts)
- [packages/puppeteer-core/src/util/decorators.ts](packages/puppeteer-core/src/util/decorators.ts)
- [packages/puppeteer-core/src/util/disposable.test.ts](packages/puppeteer-core/src/util/disposable.test.ts)
- [packages/puppeteer-core/src/util/disposable.ts](packages/puppeteer-core/src/util/disposable.ts)
- [packages/puppeteer-core/src/util/util.ts](packages/puppeteer-core/src/util/util.ts)
- [packages/puppeteer-core/third_party/rxjs/rxjs.ts](packages/puppeteer-core/third_party/rxjs/rxjs.ts)
- [test-d/CommonEventEmitter.test-d.ts](test-d/CommonEventEmitter.test-d.ts)
- [test-d/ElementHandle.test-d.ts](test-d/ElementHandle.test-d.ts)
- [test-d/JSHandle.test-d.ts](test-d/JSHandle.test-d.ts)
- [test-d/NodeFor.test-d.ts](test-d/NodeFor.test-d.ts)
- [test-d/puppeteer.test-d.ts](test-d/puppeteer.test-d.ts)
- [test/src/golden-utils.ts](test/src/golden-utils.ts)

</details>



## Purpose and Scope

The `packages/puppeteer-core/src/util/` and shared infrastructure modules provide foundational primitives, error definitions, asynchronous helpers, explicit resource management wrappers, decorators, and diagnostic logging utilities. These utilities power Puppeteer's core architecture—including Chrome DevTools Protocol (CDP) and WebDriver BiDi protocol clients, execution contexts, element locators, page navigation lifecycles, and frame trees.

Sources: `[packages/puppeteer-core/src/util/util.ts:1-14]()`

---

## Error Hierarchy

Puppeteer implements a structured error hierarchy rooted at `PuppeteerError`, extending the native JavaScript `Error` class. Each custom error type automatically sets its constructor name as its `.name` property and `[Symbol.toStringTag]` tag.

| Error Class | File Location | Description |
| :--- | :--- | :--- |
| `PuppeteerError` | `[packages/puppeteer-core/src/common/Errors.ts:12-27]()` | Base class for all Puppeteer-specific errors. |
| `TimeoutError` | `[packages/puppeteer-core/src/common/Errors.ts:39-39]()` | Emitted when operations (e.g. `page.waitForSelector`, `puppeteer.launch`) time out. |
| `TouchError` | `[packages/puppeteer-core/src/common/Errors.ts:46-46]()` | Thrown when attempting to move or end a touch point that does not exist. |
| `ProtocolError` | `[packages/puppeteer-core/src/common/Errors.ts:53-78]()` | Emitted on protocol-level failures; includes `.code` and `.originalMessage`. |
| `UnsupportedOperation` | `[packages/puppeteer-core/src/common/Errors.ts:86-86]()` | Thrown when a method is unsupported by the active protocol implementation. |
| `TargetCloseError` | `[packages/puppeteer-core/src/common/Errors.ts:91-91]()` | Internal specialized error for closed targets. |
| `ConnectionClosedError` | `[packages/puppeteer-core/src/common/Errors.ts:98-98]()` | Thrown if the underlying protocol connection has been closed. |

### Error Hierarchy Diagram

Diagram: Error Class Hierarchy bridging natural language error concepts to `[packages/puppeteer-core/src/common/Errors.ts]()` classes.

```mermaid
graph TD
  Error["Error (Native JS)"] --> PuppeteerError["PuppeteerError\n[packages/puppeteer-core/src/common/Errors.ts:12]"]
  PuppeteerError --> TimeoutError["TimeoutError\n[packages/puppeteer-core/src/common/Errors.ts:39]"]
  PuppeteerError --> TouchError["TouchError\n[packages/puppeteer-core/src/common/Errors.ts:46]"]
  PuppeteerError --> ProtocolError["ProtocolError\n[packages/puppeteer-core/src/common/Errors.ts:53]"]
  PuppeteerError --> UnsupportedOperation["UnsupportedOperation\n[packages/puppeteer-core/src/common/Errors.ts:86]"]
  ProtocolError --> TargetCloseError["TargetCloseError\n[packages/puppeteer-core/src/common/Errors.ts:91]"]
  ProtocolError --> ConnectionClosedError["ConnectionClosedError\n[packages/puppeteer-core/src/common/Errors.ts:98]"]
```

Sources: `[packages/puppeteer-core/src/common/Errors.ts:1-98]()`

---

## Asynchronous Deferred Promises (`Deferred.ts`)

The `Deferred<T, V>` class encapsulates a JavaScript `Promise` alongside external `resolve` and `reject` handles, providing optional timeout handling and racing utilities `[packages/puppeteer-core/src/util/Deferred.ts:25-58]()`.

### Key Features
- **Timeouts**: When initialized with `DeferredOptions` (`{ message, timeout }`), a `setTimeout` hook automatically rejects the deferred with a `TimeoutError` if not settled in time `[packages/puppeteer-core/src/util/Deferred.ts:72-78]()`.
- **Event Loop Safety**: `Deferred.race()` tracks active timeouts and cleans them up upon completion to prevent Node.js from hanging on pending timers `[packages/puppeteer-core/src/util/Deferred.ts:32-58]()`.
- **Value Access**: `.valueOrThrow()` caches the underlying promise and resolves or rejects accordingly `[packages/puppeteer-core/src/util/Deferred.ts:116-127]()`.

Sources: `[packages/puppeteer-core/src/util/Deferred.ts:1-128]()`

---

## Resource Management and Disposables (`disposable.ts`)

Puppeteer implements explicit resource management polyfills aligned with the ECMAScript Explicit Resource Management proposal (`using` and `await using` statements) `[packages/puppeteer-core/src/util/disposable.ts:7-29]()`.

- **Symbols**: Defines and exports `disposeSymbol` (`Symbol.dispose`) and `asyncDisposeSymbol` (`Symbol.asyncDispose`) `[packages/puppeteer-core/src/util/disposable.ts:37-43]().`
- **`DisposableStackPolyfill` & `AsyncDisposableStackPolyfill`**: Containers that manage LIFO disposal of resources, callback functions (`.defer()`, `.adopt()`), and resource nesting (`.use()`, `.move()`) `[packages/puppeteer-core/src/util/disposable.ts:48-186]()`.

Sources: `[packages/puppeteer-core/src/util/disposable.ts:1-245]()`

---

## TypeScript Decorators (`decorators.ts`)

Puppeteer utilizes Stage 3 TypeScript decorators for class methods, accessors, and classes to enforce lifecycles, concurrency control, and event propagation.

| Decorator | File Location | Purpose |
| :--- | :--- | :--- |
| `moveable` | `[packages/puppeteer-core/src/util/decorators.ts:16-51]()` | Implements resource transfer semantics for `Moveable` instances. |
| `throwIfDisposed` | `[packages/puppeteer-core/src/util/decorators.ts:53-66]()` | Throws an error if a method is called on a disposed instance (`Disposed`). |
| `inertIfDisposed` | `[packages/puppeteer-core/src/util/decorators.ts:68-78]()` | Silently returns without execution if called on a disposed instance. |
| `invokeAtMostOnceForArguments` | `[packages/puppeteer-core/src/util/decorators.ts:88-119]()` | Memoizes/restricts execution based on unique argument combinations. |
| `guarded` | `[packages/puppeteer-core/src/util/decorators.ts:121-142]()` | Serializes async method invocations using an internal `Mutex` instance per key. |
| `bubble` | `[packages/puppeteer-core/src/util/decorators.ts:173-210]()` | Forwards/bubbles events from child `EventEmitter` fields up to the parent instance. |

### Decorator and Guard Pipeline Diagram

Diagram: Execution flow showing how decorators validate and guard method calls.

```mermaid
graph TD
  Caller["Client Code Calls Method"] --> CheckDisposed["@throwIfDisposed\n[packages/puppeteer-core/src/util/decorators.ts:53]"]
  CheckDisposed --> Guarded["@guarded (Mutex Acquisition)\n[packages/puppeteer-core/src/util/decorators.ts:121]"]
  Guarded --> Once["@invokeAtMostOnceForArguments\n[packages/puppeteer-core/src/util/decorators.ts:88]"]
  Once --> MethodBody["Target Class Method Execution"]
  
  subgraph EventBubbling
    ChildEmitter["Child EventEmitter Field"] -->|bubble handler| ParentEmitter["Parent EventEmitter\n[packages/puppeteer-core/src/util/decorators.ts:144]"]
  end
```

Sources: `[packages/puppeteer-core/src/util/decorators.ts:1-210]()`, `[packages/puppeteer-core/src/util/decorators.test.ts:1-144]()`

---

Cross-referencing decorator tests confirms behavior under edge cases such as duplicate arguments and event reassignment `[packages/puppeteer-core/src/util/decorators.test.ts:18-143]()`.

Sources: `[packages/puppeteer-core/src/util/decorators.test.ts:1-144]()`

---

## Debug Logging and Diagnostics (`Debug.ts`)

Puppeteer provides environment-agnostic debug logging supporting Node.js (`util.debuglog`) and browser environments (`window.__PUPPETEER_DEBUG`) `[packages/puppeteer-core/src/common/Debug.ts:67-114]()`.

### Debug Prefixes
`DEBUG_PREFIXES` defines standard channels for tracing protocol traffic and errors `[packages/puppeteer-core/src/common/Debug.ts:16-23]()`:
- `puppeteer:protocol:SEND ►` (`cdpSend`)
- `puppeteer:protocol:RECV ◀` (`cdpReceive`)
- `puppeteer:webDriverBiDi:SEND ►` (`bidiSend`)
- `puppeteer:webDriverBiDi:RECV ◀` (`bidiReceive`)
- `puppeteer:error` (`error`)
- `puppeteer:ffmpeg` (`ffmpeg`)

Sources: `[packages/puppeteer-core/src/common/Debug.ts:1-141]()`

---

## Bundled Third-Party Dependencies

To guarantee deterministic behavior and avoid consumer version conflicts, Puppeteer bundles and re-exports selected operators and classes from reactive and pub/sub libraries:

- **RxJS (`rxjs.ts`)**: Re-exports operators (`filter`, `map`, `switchMap`, `firstValueFrom`, `takeUntil`, etc.) used extensively in waiting strategies, query locators, and event stream processing `[packages/puppeteer-core/third_party/rxjs/rxjs.ts:2-45]()`.
- **Mitt**: Used internally for lightweight, zero-dependency event emitter mechanics.

Sources: `[packages/puppeteer-core/third_party/rxjs/rxjs.ts:1-47]()`

---

# Page: Packages

# Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ng-schematics/package.json](packages/ng-schematics/package.json)
- [packages/puppeteer-core/package.json](packages/puppeteer-core/package.json)
- [packages/puppeteer-core/src/revisions.ts](packages/puppeteer-core/src/revisions.ts)
- [packages/puppeteer/package.json](packages/puppeteer/package.json)
- [packages/testserver/package.json](packages/testserver/package.json)
- [test/CanaryTestExpectations.json](test/CanaryTestExpectations.json)
- [test/TestExpectations.json](test/TestExpectations.json)
- [test/installation/package.json](test/installation/package.json)
- [test/package.json](test/package.json)
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [versions.json](versions.json)

</details>



This page provides an overview of the publishable packages and internal monorepo tooling within the Puppeteer codebase. Puppeteer is organized as a monorepo managed via npm workspaces, separating user-facing automation APIs, browser management utilities, and framework integrations into distinct packages. For deep technical details on specific packages, consult the designated child pages.

Sources: [package.json:206-213]()

## Monorepo Package Architecture

The following diagram illustrates the relationship between the core packages, integration packages, and internal development tools within the monorepo workspaces.

```mermaid
graph TD
    subgraph "Core Packages"
        A["puppeteer"] --> B["puppeteer-core"]
        A --> C["@puppeteer/browsers"]
        B -.-> C
    end
    
    subgraph "Integration Packages"
        D["@puppeteer/ng-schematics"]
    end
    
    subgraph "Internal Tools"
        E["@pptr/testserver"]
        F["@puppeteer/docgen"]
        G["@puppeteer/mocha-runner"]
    end
    
    A --> D
```

Sources: [package.json:197-205](), [packages/puppeteer/package.json:1-145](), [packages/puppeteer-core/package.json:1-167]()

---

## 3.1 puppeteer

The `puppeteer` package is the full-featured, standard distribution designed for most end users. It bundles core automation capabilities with automatic browser downloading, installation scripts, CLI tools, and configuration resolution.

- **Automatic Browser Management:** Automatically installs compatible browser binaries during post-install execution [packages/puppeteer/package.json:42]().
- **CLI and Configuration:** Resolves user configurations via `lilconfig` [packages/puppeteer/package.json:138]() and provides command-line utilities.

For details, see [puppeteer](#3.1).

Sources: [packages/puppeteer/package.json:1-145]()

---

## 3.2 puppeteer-core

The `puppeteer-core` package provides the core Puppeteer API without any browser bundling or automatic downloads. It is lightweight and intended for scenarios where you manage existing browser installations manually or target remote/embedded browser environments.

- **API Surface & Exports:** Defines explicit ESM, CommonJS, and browser entrypoints [packages/puppeteer-core/package.json:12-30]().
- **Protocols:** Integrates directly with `devtools-protocol` and `chromium-bidi` [packages/puppeteer-core/package.json:152-153]().

For details, see [puppeteer-core](#3.2).

Sources: [packages/puppeteer-core/package.json:1-167]()

---

## 3.3 @puppeteer/browsers

The `@puppeteer/browsers` package is a standalone library and CLI utility responsible for browser download, installation, cache management, and launching utilities across Chrome, Chrome for Testing, Chrome Headless Shell, and Firefox.

- **Cache Management:** Manages local storage caches for browser binaries.
- **Launch Utilities:** Provides low-level programmatic launch helpers used across test suites and packages.

For details, see [@puppeteer/browsers](#3.3).

Sources: [packages/puppeteer-core/package.json:151](), [packages/puppeteer/package.json:135]()

---

## 3.4 @puppeteer/ng-schematics

The `@puppeteer/ng-schematics` package provides Angular schematics and custom builders to simplify integrating Puppeteer-based end-to-end testing into Angular CLI workspaces.

- **Integration:** Adds configuration templates, builders, and smoke tests to Angular applications [packages/ng-schematics/package.json:1-73]().

For details, see [@puppeteer/ng-schematics](#3.4).

Sources: [packages/ng-schematics/package.json:1-73]()

---

## 3.5 Browser-side and Extension Targets

Puppeteer supports running `puppeteer-core` inside alternative runtime environments such as web browsers or Chrome extensions.

- **Entrypoints & Transport:** Utilizes specialized entrypoints like `puppeteer-core-browser.js` [packages/puppeteer-core/package.json:13]() and `ExtensionTransport` to communicate with extension background scripts or web APIs.

For details, see [Browser-side and Extension Targets](#3.5).

Sources: [packages/puppeteer-core/package.json:13]()

---

## Internal Development Tools

In addition to publishable packages, the monorepo includes several internal workspace packages dedicated to building, testing, and documentation generation:

| Package | Purpose | Sources |
|---|---|---|
| `@pptr/testserver` | Local HTTP/WebSocket test server used in test suites | [packages/testserver/package.json:1-37]() |
| `@puppeteer/docgen` | API documentation generator leveraging `api-extractor` | [tools/docgen/package.json:1-32]() |
| `@puppeteer-test/installation` | Verifies published package tarballs and installation flows | [test/installation/package.json:1-62]() |

Sources: [package.json:206-213](), [packages/testserver/package.json:1-37](), [tools/docgen/package.json:1-32](), [test/installation/package.json:1-62]()

---

# Page: puppeteer

# puppeteer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.configuration.md](docs/api/puppeteer.configuration.md)
- [docs/api/puppeteer.puppeteer.md](docs/api/puppeteer.puppeteer.md)
- [docs/api/puppeteer.puppeteernode.md](docs/api/puppeteer.puppeteernode.md)
- [docs/browsers-api/browsers.cli._constructor_.md](docs/browsers-api/browsers.cli._constructor_.md)
- [docs/browsers-api/browsers.cli.md](docs/browsers-api/browsers.cli.md)
- [docs/guides/configuration.md](docs/guides/configuration.md)
- [packages/browsers/test/src/CLI.test.ts](packages/browsers/test/src/CLI.test.ts)
- [packages/browsers/test/src/chrome/install.test.ts](packages/browsers/test/src/chrome/install.test.ts)
- [packages/puppeteer-core/src/bidi/ElementHandle.ts](packages/puppeteer-core/src/bidi/ElementHandle.ts)
- [packages/puppeteer-core/src/bidi/JSHandle.ts](packages/puppeteer-core/src/bidi/JSHandle.ts)
- [packages/puppeteer-core/src/cdp/ElementHandle.ts](packages/puppeteer-core/src/cdp/ElementHandle.ts)
- [packages/puppeteer-core/src/common/Configuration.ts](packages/puppeteer-core/src/common/Configuration.ts)
- [packages/puppeteer-core/src/environment.ts](packages/puppeteer-core/src/environment.ts)
- [packages/puppeteer-core/src/node-env-setup.ts](packages/puppeteer-core/src/node-env-setup.ts)
- [packages/puppeteer-core/src/node/PuppeteerNode.ts](packages/puppeteer-core/src/node/PuppeteerNode.ts)
- [packages/puppeteer-core/src/puppeteer-core.ts](packages/puppeteer-core/src/puppeteer-core.ts)
- [packages/puppeteer/install.mjs](packages/puppeteer/install.mjs)
- [packages/puppeteer/src/getConfiguration.ts](packages/puppeteer/src/getConfiguration.ts)
- [packages/puppeteer/src/node/cli.ts](packages/puppeteer/src/node/cli.ts)
- [packages/puppeteer/src/node/install.ts](packages/puppeteer/src/node/install.ts)
- [packages/puppeteer/src/puppeteer.ts](packages/puppeteer/src/puppeteer.ts)
- [test/src/followSymlinks.test.ts](test/src/followSymlinks.test.ts)

</details>



## Purpose and Scope

This document describes the `puppeteer` package, the full-featured distribution of Puppeteer that includes automatic browser download and management capabilities, configuration resolution via `lilconfig`, CLI tooling, and Node-specific browser automation classes (`PuppeteerNode`). For information about the core Puppeteer API without browser bundling, see [puppeteer-core](#3.2). For details on the underlying browser management utilities, see [@puppeteer/browsers](#3.3).

Sources: [packages/puppeteer/src/puppeteer.ts:1-49](), [packages/puppeteer-core/src/node/PuppeteerNode.ts:29-62]()

## Architecture and Code Entity Mapping

The following diagram bridges the high-level concepts of browser installation, configuration resolution, and runtime launching to their concrete TypeScript code entities.

Title: "Puppeteer Architecture and Code Entity Mapping"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ConfigLoading["Configuration Discovery"]
        BrowserDownload["Postinstall Browser Download"]
        CLIExecution["CLI Tooling"]
        RuntimeLaunch["Browser Launching"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GetConfig["getConfiguration() in packages/puppeteer/src/getConfiguration.ts"]
        DownloadBrowsers["downloadBrowsers() in packages/puppeteer/src/node/install.ts"]
        CLIClass["CLI in packages/puppeteer/src/node/cli.ts"]
        PuppeteerNodeClass["PuppeteerNode in packages/puppeteer-core/src/node/PuppeteerNode.ts"]
    end

    ConfigLoading -->|"implemented by"| GetConfig
    BrowserDownload -->|"implemented by"| DownloadBrowsers
    CLIExecution -->|"implemented by"| CLIClass
    RuntimeLaunch -->|"implemented by"| PuppeteerNodeClass
```

Sources: [packages/puppeteer/src/getConfiguration.ts:111-173](), [packages/puppeteer/src/node/install.ts:67-148](), [packages/puppeteer/src/node/cli.ts:1-46](), [packages/puppeteer-core/src/node/PuppeteerNode.ts:62-148]()

## Configuration Resolution System

The `puppeteer` package discovers and merges configuration from multiple sources using `lilconfig` [packages/puppeteer/src/getConfiguration.ts:111-128](). It inspects package files, configuration files (`.puppeteerrc.cjs`, `puppeteer.config.js`, etc.), and environment variables (such as `PUPPETEER_CACHE_DIR`, `PUPPETEER_SKIP_DOWNLOAD`, and `PUPPETEER_EXECUTABLE_PATH`) [packages/puppeteer/src/getConfiguration.ts:111-173]().

The `Configuration` interface defines the structure for runtime and installation options [packages/puppeteer-core/src/common/Configuration.ts:26-82]().

Title: "Configuration Resolution Data Flow"
```mermaid
graph TB
    subgraph Sources["Configuration Sources"]
        RCFile["rc files / package.json"]
        EnvVars["Environment Variables (PUPPETEER_*)"]
    end

    subgraph CodeEntities["Code Entities"]
        GetConfig["getConfiguration() in packages/puppeteer/src/getConfiguration.ts"]
        GetBrowserSetting["getBrowserSetting() in packages/puppeteer/src/getConfiguration.ts"]
        ConfigInterface["Configuration in packages/puppeteer-core/src/common/Configuration.ts"]
    end

    RCFile -->|"read by lilconfig"| GetConfig
    EnvVars -->|"overrides"| GetConfig
    GetConfig -->|"invokes"| GetBrowserSetting
    GetConfig -->|"returns"| ConfigInterface
```

Sources: [packages/puppeteer/src/getConfiguration.ts:78-173](), [packages/puppeteer-core/src/common/Configuration.ts:26-82]()

## Browser Installation and Download Script

During installation (`npm install`), the postinstall script executes `downloadBrowsers()` [packages/puppeteer/src/node/install.ts:67-148](). This function inspects configuration settings via `getConfiguration()` [packages/puppeteer/src/getConfiguration.ts:111-173](), detects the current platform via `detectBrowserPlatform()` [packages/puppeteer/src/node/install.ts:76-79](), and downloads the appropriate pinned browser binaries (Chrome, Chrome Headless Shell, and Firefox) using `@puppeteer/browsers` [packages/puppeteer/src/node/install.ts:83-125]().

Sources: [packages/puppeteer/src/node/install.ts:23-148]()

## Command-Line Interface (CLI)

The package exposes a command-line interface entry point at `packages/puppeteer/src/node/cli.ts` [packages/puppeteer/src/node/cli.ts:1-46](). It initializes the `@puppeteer/browsers` `CLI` class [packages/puppeteer/src/node/cli.ts:18-46](), binding it to the cache directory resolved by `puppeteer.configuration()` [packages/puppeteer/src/node/cli.ts:16-19]() and pinning browser build IDs from `PUPPETEER_REVISIONS` [packages/puppeteer-core/src/revisions.ts]().

Sources: [packages/puppeteer/src/node/cli.ts:1-46]()

## PuppeteerNode Class and Entry Point

The main entry point `packages/puppeteer/src/puppeteer.ts` instantiates the `PuppeteerNode` class [packages/puppeteer-core/src/node/PuppeteerNode.ts:62-191](), passing `getConfiguration` as part of its configuration settings [packages/puppeteer/src/puppeteer.ts:9-20](). `PuppeteerNode` extends the base `Puppeteer` class with Node-specific behaviors such as `launch()`, `executablePath()`, and `connect()` [packages/puppeteer-core/src/node/PuppeteerNode.ts:62-191]().

Sources: [packages/puppeteer-core/src/node/PuppeteerNode.ts:62-191](), [packages/puppeteer/src/puppeteer.ts:9-49]()

---

# Page: puppeteer-core

# puppeteer-core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.puppeteer.md](docs/api/puppeteer.puppeteer.md)
- [docs/api/puppeteer.puppeteernode.md](docs/api/puppeteer.puppeteernode.md)
- [packages/puppeteer-core/src/api/api.ts](packages/puppeteer-core/src/api/api.ts)
- [packages/puppeteer-core/src/bidi/ElementHandle.ts](packages/puppeteer-core/src/bidi/ElementHandle.ts)
- [packages/puppeteer-core/src/bidi/JSHandle.ts](packages/puppeteer-core/src/bidi/JSHandle.ts)
- [packages/puppeteer-core/src/cdp/ElementHandle.ts](packages/puppeteer-core/src/cdp/ElementHandle.ts)
- [packages/puppeteer-core/src/cdp/cdp.ts](packages/puppeteer-core/src/cdp/cdp.ts)
- [packages/puppeteer-core/src/common/common.ts](packages/puppeteer-core/src/common/common.ts)
- [packages/puppeteer-core/src/environment.ts](packages/puppeteer-core/src/environment.ts)
- [packages/puppeteer-core/src/node-env-setup.ts](packages/puppeteer-core/src/node-env-setup.ts)
- [packages/puppeteer-core/src/node/PuppeteerNode.ts](packages/puppeteer-core/src/node/PuppeteerNode.ts)
- [packages/puppeteer-core/src/puppeteer-core.ts](packages/puppeteer-core/src/puppeteer-core.ts)
- [packages/puppeteer/src/puppeteer.ts](packages/puppeteer/src/puppeteer.ts)
- [test/src/followSymlinks.test.ts](test/src/followSymlinks.test.ts)

</details>



puppeteer-core is the core browser automation library that provides the foundational API for Puppeteer without bundling any browser binaries. It exports all automation capabilities through a protocol-agnostic API layer.

The package is designed for:
- Users who manage their own browser installations
- Environments where minimal package size is required (e.g., Docker, serverless)
- Applications that need the Puppeteer API without automatic browser downloads

For the convenience wrapper that includes automatic browser downloads, see [Browser Launching and Configuration](#4.1).

Sources:
- [packages/puppeteer-core/src/puppeteer-core.ts:1-44]()
- [packages/puppeteer-core/src/node/PuppeteerNode.ts:29-61]()

## Overview

puppeteer-core provides the complete browser automation API that works with Chrome DevTools Protocol (CDP) and WebDriver BiDi. The package contains:

**Core API Classes:**
- `Browser`, `BrowserContext`, `Page` - Browser instance management
- `Frame`, `ElementHandle`, `JSHandle` - DOM interaction
- `Keyboard`, `Mouse`, `Touchscreen` - Input simulation
- `HTTPRequest`, `HTTPResponse` - Network monitoring
- `Coverage`, `Tracing`, `Accessibility` - DevTools features

**Key Characteristics:**
- No browser binaries bundled or downloaded during installation
- Requires explicit `executablePath` or `channel` when launching browsers via `PuppeteerNode.launch`
- Identical API surface to the main `puppeteer` package (which wraps `PuppeteerNode` with config resolution and automatic installation)
- Supports both CommonJS and ESM module formats

Sources:
- [packages/puppeteer-core/src/node/PuppeteerNode.ts:98-148]()
- [packages/puppeteer/src/puppeteer.ts:1-20]()

## API Architecture and Code Entities

puppeteer-core implements a layered architecture where abstract API classes are implemented by protocol-specific classes (`CdpElementHandle`, `BidiElementHandle`, etc.).

### Diagram: Architecture to Code Entity Mapping

```mermaid
flowchart TB
    subgraph NaturalLanguage["Natural Language Space"]
        CoreAPI["Core Automation API"]
        NodeLauncher["Node Browser Launcher"]
        CDPImpl["CDP Protocol Implementation"]
        BiDiImpl["WebDriver BiDi Implementation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        PuppeteerNodeCls["PuppeteerNode<br/>packages/puppeteer-core/src/node/PuppeteerNode.ts"]
        PuppeteerCoreEntry["puppeteer-core<br/>packages/puppeteer-core/src/puppeteer-core.ts"]
        CdpElementHandleCls["CdpElementHandle<br/>packages/puppeteer-core/src/cdp/ElementHandle.ts"]
        BidiElementHandleCls["BidiElementHandle<br/>packages/puppeteer-core/src/bidi/ElementHandle.ts"]
        EnvDeps["environment<br/>packages/puppeteer-core/src/environment.ts"]
    end

    CoreAPI --> PuppeteerCoreEntry
    NodeLauncher --> PuppeteerNodeCls
    CDPImpl --> CdpElementHandleCls
    BiDiImpl --> BidiElementHandleCls
    NodeLauncher --> EnvDeps
```
Sources:
- [packages/puppeteer-core/src/node/PuppeteerNode.ts:62-148]()
- [packages/puppeteer-core/src/puppeteer-core.ts:18-24]()
- [packages/puppeteer-core/src/cdp/ElementHandle.ts:36-50]()
- [packages/puppeteer-core/src/bidi/ElementHandle.ts:27-44]()
- [packages/puppeteer-core/src/environment.ts:44-52]()

### Diagram: Execution Environment Setup Mapping

```mermaid
flowchart LR
    subgraph NaturalLanguage["Environment Setup"]
        NodeSetup["Node Environment Bootstrapping"]
        FileOperations["Secure File Operations"]
    end

    subgraph CodeSpace["Code Entity Space"]
        NodeEnvSetup["node-env-setup.ts<br/>packages/puppeteer-core/src/node-env-setup.ts"]
        EnvObj["environment.value<br/>packages/puppeteer-core/src/environment.ts"]
        PuppeteerNodeInit["PuppeteerNode constructor<br/>packages/puppeteer-core/src/node/PuppeteerNode.ts"]
    end

    NodeSetup --> NodeEnvSetup
    FileOperations --> EnvObj
    NodeEnvSetup --> EnvObj
    PuppeteerNodeInit --> EnvObj
```
Sources:
- [packages/puppeteer-core/src/node-env-setup.ts:1-114]()
- [packages/puppeteer-core/src/environment.ts:44-72]()
- [packages/puppeteer-core/src/node/PuppeteerNode.ts:70-90]()

## API Surface and Exports

puppeteer-core exports a comprehensive set of classes and interfaces organized across `api`, `cdp`, `bidi`, and `common` entry points.

### Core Export Modules

The package re-exports modules via several internal and public entry points:
- `api`: Abstract classes (`Browser`, `BrowserContext`, `Page`, `Frame`, `ElementHandle`, `JSHandle`, `CDPSession`) [packages/puppeteer-core/src/api/api.ts:1-27]()
- `cdp`: Chrome DevTools Protocol specific subclasses (`CdpBrowser`, `CdpPage`, `CdpElementHandle`) [packages/puppeteer-core/src/cdp/cdp.ts:1-45]()
- `common`: Shared utilities, query handlers (`AriaQueryHandler`, `PQueryHandler`, `Debug`, `Errors`, `EventEmitter`) [packages/puppeteer-core/src/common/common.ts:1-43]()

### PuppeteerNode Class Methods

`PuppeteerNode` extends the base `Puppeteer` class [docs/api/puppeteer.puppeteernode.md:7-15]() with Node-specific process capabilities such as launching local browsers and managing the binary cache:

| Method / Property | Description |
|-------------------|-------------|
| `launch(options)` | Launches a browser instance using `ChromeLauncher` or `FirefoxLauncher` [packages/puppeteer-core/src/node/PuppeteerNode.ts:139-148]() |
| `connect(options)` | Attaches Puppeteer to an existing browser instance via WebSocket or pipe [packages/puppeteer-core/src/node/PuppeteerNode.ts:98-101]() |
| `executablePath(options)` | Resolves the default executable path for the requested browser or channel [packages/puppeteer-core/src/node/PuppeteerNode.ts:176-191]() |
| `configuration()` | Asynchronously resolves the Puppeteer configuration object [docs/api/puppeteer.puppeteernode.md:64-75]() |

Sources:
- [packages/puppeteer-core/src/node/PuppeteerNode.ts:62-191]()
- [docs/api/puppeteer.puppeteernode.md:1-210]()

## Protocol Support

puppeteer-core supports two communication protocols: Chrome DevTools Protocol (CDP) and WebDriver BiDi. Concrete implementations like `CdpElementHandle` and `BidiElementHandle` interact with their respective backend realms (`IsolatedWorld` or `BidiFrameRealm`) to perform actions such as file uploads, accessibility tree queries, and node evaluation.

Sources:
- [packages/puppeteer-core/src/cdp/ElementHandle.ts:36-220]()
- [packages/puppeteer-core/src/bidi/ElementHandle.ts:27-153]()

## Usage Examples

### Launching with puppeteer-core

When using `puppeteer-core`, you must explicitly supply an `executablePath` or release `channel`:

```ts
import puppeteer from 'puppeteer-core';

const browser = await puppeteer.launch({
  executablePath: '/path/to/chrome',
});
const page = await browser.newPage();
await page.goto('https://www.google.com');
await browser.close();
```

Sources:
- [packages/puppeteer-core/src/node/PuppeteerNode.ts:43-55]()
- [docs/api/puppeteer.puppeteernode.md:27-40]()

---

# Page: @puppeteer/browsers

# @puppeteer/browsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [docs/browsers-api/browsers.browserplatform.md](docs/browsers-api/browsers.browserplatform.md)
- [docs/browsers-api/browsers.browsertag.md](docs/browsers-api/browsers.browsertag.md)
- [docs/browsers-api/browsers.computeexecutablepath.md](docs/browsers-api/browsers.computeexecutablepath.md)
- [docs/browsers-api/browsers.getdownloadurl.md](docs/browsers-api/browsers.getdownloadurl.md)
- [docs/browsers-api/browsers.install.md](docs/browsers-api/browsers.install.md)
- [docs/browsers-api/browsers.installedbrowser.md](docs/browsers-api/browsers.installedbrowser.md)
- [docs/browsers-api/browsers.installoptions.md](docs/browsers-api/browsers.installoptions.md)
- [docs/browsers-api/browsers.launch.md](docs/browsers-api/browsers.launch.md)
- [docs/browsers-api/browsers.launchoptions.md](docs/browsers-api/browsers.launchoptions.md)
- [docs/browsers-api/browsers.options.md](docs/browsers-api/browsers.options.md)
- [docs/browsers-api/browsers.process._constructor_.md](docs/browsers-api/browsers.process._constructor_.md)
- [docs/browsers-api/browsers.process.close.md](docs/browsers-api/browsers.process.close.md)
- [docs/browsers-api/browsers.process.getrecentlogs.md](docs/browsers-api/browsers.process.getrecentlogs.md)
- [docs/browsers-api/browsers.process.hasclosed.md](docs/browsers-api/browsers.process.hasclosed.md)
- [docs/browsers-api/browsers.process.kill.md](docs/browsers-api/browsers.process.kill.md)
- [docs/browsers-api/browsers.process.md](docs/browsers-api/browsers.process.md)
- [docs/browsers-api/browsers.process.waitforlineoutput.md](docs/browsers-api/browsers.process.waitforlineoutput.md)
- [docs/browsers-api/browsers.resolvebuildid.md](docs/browsers-api/browsers.resolvebuildid.md)
- [docs/browsers-api/index.md](docs/browsers-api/index.md)
- [docs/guides/system-requirements.md](docs/guides/system-requirements.md)
- [docs/supported-browsers.md](docs/supported-browsers.md)
- [packages/browsers/CHANGELOG.md](packages/browsers/CHANGELOG.md)
- [packages/browsers/README.md](packages/browsers/README.md)
- [packages/browsers/package.json](packages/browsers/package.json)
- [packages/browsers/src/CLI.ts](packages/browsers/src/CLI.ts)
- [packages/browsers/src/Cache.ts](packages/browsers/src/Cache.ts)
- [packages/browsers/src/browser-data/browser-data.ts](packages/browsers/src/browser-data/browser-data.ts)
- [packages/browsers/src/browser-data/chrome-headless-shell.ts](packages/browsers/src/browser-data/chrome-headless-shell.ts)
- [packages/browsers/src/browser-data/chrome.ts](packages/browsers/src/browser-data/chrome.ts)
- [packages/browsers/src/browser-data/chromedriver.ts](packages/browsers/src/browser-data/chromedriver.ts)
- [packages/browsers/src/browser-data/chromium.ts](packages/browsers/src/browser-data/chromium.ts)
- [packages/browsers/src/browser-data/firefox.ts](packages/browsers/src/browser-data/firefox.ts)
- [packages/browsers/src/browser-data/types.ts](packages/browsers/src/browser-data/types.ts)
- [packages/browsers/src/debug.ts](packages/browsers/src/debug.ts)
- [packages/browsers/src/detectPlatform.ts](packages/browsers/src/detectPlatform.ts)
- [packages/browsers/src/fileUtil.ts](packages/browsers/src/fileUtil.ts)
- [packages/browsers/src/httpUtil.ts](packages/browsers/src/httpUtil.ts)
- [packages/browsers/src/install.ts](packages/browsers/src/install.ts)
- [packages/browsers/src/launch.ts](packages/browsers/src/launch.ts)
- [packages/browsers/src/main.ts](packages/browsers/src/main.ts)
- [packages/browsers/test/src/Cache.test.ts](packages/browsers/test/src/Cache.test.ts)
- [packages/browsers/test/src/chrome-headless-shell/chrome-headless-shell-data.test.ts](packages/browsers/test/src/chrome-headless-shell/chrome-headless-shell-data.test.ts)
- [packages/browsers/test/src/chrome/chrome-data.test.ts](packages/browsers/test/src/chrome/chrome-data.test.ts)
- [packages/browsers/test/src/chrome/launch.test.ts](packages/browsers/test/src/chrome/launch.test.ts)
- [packages/browsers/test/src/chromedriver/chromedriver-data.test.ts](packages/browsers/test/src/chromedriver/chromedriver-data.test.ts)
- [packages/browsers/test/src/chromium/launch.test.ts](packages/browsers/test/src/chromium/launch.test.ts)
- [packages/browsers/test/src/fileUtil.test.ts](packages/browsers/test/src/fileUtil.test.ts)
- [packages/browsers/test/src/httpUtil.test.ts](packages/browsers/test/src/httpUtil.test.ts)
- [packages/browsers/test/src/uninstall.test.ts](packages/browsers/test/src/uninstall.test.ts)
- [packages/browsers/test/src/utils.ts](packages/browsers/test/src/utils.ts)
- [packages/browsers/test/src/versions.ts](packages/browsers/test/src/versions.ts)
- [packages/browsers/tools/downloadTestBrowsers.mjs](packages/browsers/tools/downloadTestBrowsers.mjs)
- [packages/ng-schematics/CHANGELOG.md](packages/ng-schematics/CHANGELOG.md)
- [packages/puppeteer-core/CHANGELOG.md](packages/puppeteer-core/CHANGELOG.md)
- [packages/puppeteer-core/Herebyfile.mjs](packages/puppeteer-core/Herebyfile.mjs)
- [packages/puppeteer-core/src/util/version.ts](packages/puppeteer-core/src/util/version.ts)
- [packages/puppeteer/CHANGELOG.md](packages/puppeteer/CHANGELOG.md)

</details>



## Purpose and Scope

The `@puppeteer/browsers` package provides low-level utilities for downloading, installing, launching, and managing browser binaries (`chrome`, `chromium`, `firefox`, `chromedriver`, `chrome-headless-shell`) and their respective driver processes. It serves as a standalone foundation independent of the high-level Puppeteer automation API, operating across multiple platforms (Linux, macOS, Windows).

For details on the high-level Puppeteer libraries that consume this package, see [puppeteer](#3.1) and [puppeteer-core](#3.2). For browser version pinning and updates, see [Browser Version Management](#4.2).

**Sources:** [packages/browsers/package.json:1-107](), [packages/browsers/src/CLI.ts:17-30]()

---

## Package Structure and CLI

Published as a dual CommonJS/ESM package (`"type": "module"` in `package.json`), the package exposes programmatic modules alongside a command-line interface executable via `lib/main-cli.js`.

```mermaid
graph TB
    CLIEntry["CLI Entry (lib/main-cli.js)"] --> CLIClass["CLI class (packages/browsers/src/CLI.ts)"]
    CLIClass --> InstallCmd["install command"]
    CLIClass --> LaunchCmd["launch command"]
    CLIClass --> ClearCmd["clear command"]
    CLIClass --> ListCmd["list command"]
    
    InstallCmd --> InstallFn["install() (packages/browsers/src/install.ts)"]
    LaunchCmd --> LaunchFn["launch() (packages/browsers/src/launch.ts)"]
    ClearCmd --> CacheClass["Cache.clear() (packages/browsers/src/Cache.ts)"]
```

**Diagram: CLI and Core Entrypoints**

The `CLI` class parses arguments using `yargs` [packages/browsers/src/CLI.ts:176-198] and coordinates path options, platforms, and browser parameters:
- `#defineBrowserParameter`: Parses browser name and build ID/alias [packages/browsers/src/CLI.ts:115-142].
- `#definePlatformParameter`: Auto-detects or validates target platforms against `BrowserPlatform` [packages/browsers/src/CLI.ts:144-160].
- `#definePathParameter`: Controls target installation root [packages/browsers/src/CLI.ts:161-173].

**Sources:** [packages/browsers/package.json:12-15](), [packages/browsers/src/CLI.ts:60-198]()

---

## Installation and Provider Architecture

The installation subsystem (`install.ts`) handles downloading archives, verifying SHA-256 hashes, unpacking files, and resolving downloads across custom providers.

```mermaid
graph LR
    InstallOpts["InstallOptions"] --> InstallWithProviders["installWithProviders()"]
    InstallWithProviders --> CustomProviders["Custom Providers (providers[])"]
    InstallWithProviders --> DefaultProv["DefaultProvider (DefaultProvider.ts)"]
    DefaultProv --> HttpUtil["downloadFile() (httpUtil.ts)"]
    HttpUtil --> HashVerify["HashVerifier (SHA-256)"]
    HashVerify --> Unpack["unpackArchive() (fileUtil.ts)"]
    Unpack --> CacheMeta["Write Cache & Metadata"]
```

**Diagram: Installation Data Flow**

### Install Options and Custom Providers

The `InstallOptions` interface defines parameters required to pull binaries:
- `cacheDir`: Destination storage root [packages/browsers/src/install.ts:47-51].
- `browser`: Target browser enum [packages/browsers/src/install.ts:59-61].
- `buildId`: Unique revision or version identifier [packages/browsers/src/install.ts:63-66].
- `expectedHash`: Optional lowercase hex SHA-256 string for integrity verification [packages/browsers/src/install.ts:114-118].
- `providers`: Optional custom `BrowserProvider[]` array tried sequentially before falling back to the default provider [packages/browsers/src/install.ts:121-156].

**Sources:** [packages/browsers/src/install.ts:47-198](), [packages/browsers/src/httpUtil.ts:84-105]()

---

## Cache Management and Metadata

The `Cache` class maintains structured tracking of installation roots, executable paths, and aliases [packages/browsers/src/Cache.ts:117-124].

```mermaid
graph TB
    Cache["Cache class"] --> RootDir["rootDir/<browser>/"]
    RootDir --> InstallDir["<platform>-<buildId>/"]
    InstallDir --> Executable["Binary Executable Path"]
    RootDir --> MetadataFile[".metadata JSON"]
    MetadataFile --> Aliases["aliases map (canary/latest/etc)"]
    MetadataFile --> ExecPaths["executablePaths map"]
```

**Diagram: Cache Directory Layout**

### Key Cache Methods
- `browserRoot(browser)`: Resolves absolute path to a given browser directory [packages/browsers/src/Cache.ts:133-143].
- `readMetadata(browser)` / `writeMetadata(browser, metadata)`: Manages `.metadata` JSON tracking files [packages/browsers/src/Cache.ts:149-166].
- `resolveAlias(browser, alias)`: Resolves special keywords like `latest` using version comparators [packages/browsers/src/Cache.ts:193-201].
- `uninstall(browser, platform, buildId)`: Cleans up specific builds and unlinks associated metadata entries [packages/browsers/src/Cache.ts:232-247].

**Sources:** [packages/browsers/src/Cache.ts:117-247]()

---

## Browser Launching and Process Management

The `launch()` utility spawns and monitors browser child processes using configuration defined in `LaunchOptions` [packages/browsers/src/launch.ts:142-221].

```mermaid
graph TB
    Launch["launch(LaunchOptions)"] --> ComputePath["computeExecutablePath() / computeSystemExecutablePath()"]
    ComputePath --> Spawn["ChildProcess.spawn()"]
    Spawn --> Stdio["Configure stdio (pipe / dumpio)"]
    Spawn --> Listeners["Process Exit / Signal Handlers (SIGINT, SIGTERM, SIGHUP)"]
    Spawn --> Endpoints["CDP / BiDi WebSocket Endpoint Parsers"]
```

**Diagram: Browser Launch Architecture**

### Executable Resolution
- `computeExecutablePath`: Computes path via `Cache` or fallback paths when `cacheDir` is `null` [packages/browsers/src/launch.ts:57-74].
- `computeSystemExecutablePath`: Resolves system-wide installations against standard platform paths given a `ChromeReleaseChannel` [packages/browsers/src/launch.ts:104-137].

**Sources:** [packages/browsers/src/launch.ts:29-221]()

---

## Network Utilities and Proxies

Network requests in `httpUtil.ts` utilize Node's native `http` and `https` modules while supporting enterprise web proxies via the `proxy-agent` peer dependency [packages/browsers/src/httpUtil.ts:36-59].

- `httpRequest`: Sets up requests, parses HTTP 3xx redirect chains recursively, and respects `ProxyAgent` when available [packages/browsers/src/httpUtil.ts:36-82].
- `HashVerifier`: Validates chunked streams against SHA-256 expected hashes and unlinks corrupted downloads automatically [packages/browsers/src/httpUtil.ts:84-105].
- `downloadFile`: Streams target archives into destination paths with progress updates [packages/browsers/src/httpUtil.ts:110-207].

**Sources:** [packages/browsers/package.json:90-96](), [packages/browsers/src/httpUtil.ts:36-207]()

---

## Firefox-Specific Configuration and Profiles

Firefox integration (`firefox.ts`) handles channel parsing (`stable`, `esr`, `devedition`, `beta`, `nightly`), archive formats (switching from `.tar.bz2` to `.tar.xz` for major versions $\ge 135$), and automation preference profile generation [packages/browsers/src/browser-data/firefox.ts:14-210].

- `resolveDownloadUrl`: Determines base URLs across Mozilla release archives [packages/browsers/src/browser-data/firefox.ts:74-95].
- `createProfile`: Initializes directories and writes automation-safe preferences (`app.normandy.api_url` clearing, background check disablers) into profile structures [packages/browsers/src/browser-data/firefox.ts:197-210].

**Sources:** [packages/browsers/src/browser-data/firefox.ts:1-210]()

---

# Page: @puppeteer/ng-schematics

# @puppeteer/ng-schematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ng-schematics/README.md](packages/ng-schematics/README.md)
- [packages/ng-schematics/src/builders/puppeteer/index.ts](packages/ng-schematics/src/builders/puppeteer/index.ts)
- [packages/ng-schematics/src/builders/puppeteer/schema.json](packages/ng-schematics/src/builders/puppeteer/schema.json)
- [packages/ng-schematics/src/builders/puppeteer/types.ts](packages/ng-schematics/src/builders/puppeteer/types.ts)
- [packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tests/app.__ext@dasherize__.ts.template](packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tests/app.__ext@dasherize__.ts.template)
- [packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tests/utils.ts.template](packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tests/utils.ts.template)
- [packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tsconfig.json.template](packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tsconfig.json.template)
- [packages/ng-schematics/src/schematics/ng-add/files/jest/e2e/jest.config.js](packages/ng-schematics/src/schematics/ng-add/files/jest/e2e/jest.config.js)
- [packages/ng-schematics/src/schematics/ng-add/files/mocha/e2e/.mocharc.cjs](packages/ng-schematics/src/schematics/ng-add/files/mocha/e2e/.mocharc.cjs)
- [packages/ng-schematics/src/schematics/ng-add/index.ts](packages/ng-schematics/src/schematics/ng-add/index.ts)
- [packages/ng-schematics/src/schematics/ng-add/schema.json](packages/ng-schematics/src/schematics/ng-add/schema.json)
- [packages/ng-schematics/src/schematics/utils/files.ts](packages/ng-schematics/src/schematics/utils/files.ts)
- [packages/ng-schematics/src/schematics/utils/json.ts](packages/ng-schematics/src/schematics/utils/json.ts)
- [packages/ng-schematics/src/schematics/utils/packages.ts](packages/ng-schematics/src/schematics/utils/packages.ts)
- [packages/ng-schematics/src/schematics/utils/types.ts](packages/ng-schematics/src/schematics/utils/types.ts)
- [packages/ng-schematics/test/src/config.test.ts](packages/ng-schematics/test/src/config.test.ts)
- [packages/ng-schematics/test/src/e2e.test.ts](packages/ng-schematics/test/src/e2e.test.ts)
- [packages/ng-schematics/test/src/ng-add.test.ts](packages/ng-schematics/test/src/ng-add.test.ts)
- [packages/ng-schematics/test/src/utils.ts](packages/ng-schematics/test/src/utils.ts)
- [packages/ng-schematics/tools/projects.mjs](packages/ng-schematics/tools/projects.mjs)
- [packages/ng-schematics/tools/smoke.mjs](packages/ng-schematics/tools/smoke.mjs)

</details>



## Purpose and Scope

The `@puppeteer/ng-schematics` package integrates Puppeteer into Angular projects through Angular Schematics (code generators) and Angular Builders (task executors). It provides:

- **Schematics**: Code generators that set up E2E test infrastructure, configuration files, and test templates via `ng add` and `ng generate` [packages/ng-schematics/README.md:12-44]()
- **Builders**: Task executors that run Puppeteer-based E2E tests as part of the Angular CLI workflow [packages/ng-schematics/src/builders/puppeteer/index.ts:244-244]()
- **Test Runner Support**: Configurations for Jest, Mocha, Jasmine, and Node.js built-in test runner [packages/ng-schematics/README.md:17-23]()

The package defines its schematics in collection configurations and builders in builder manifests, exposing them through Angular CLI commands [packages/ng-schematics/test/src/utils.ts:93-96]().

For core Puppeteer API usage in generated tests, see [Browser Version Management](#4.2). For browser management, see [Configuration System](#4.3).

Sources: [packages/ng-schematics/package.json](), [packages/ng-schematics/src/builders/puppeteer/index.ts:244-244](), [packages/ng-schematics/README.md:12-44]()

## Architecture Overview

The package implements both Angular Schematics (code generators) and Angular Builders (task runners) to provide a complete E2E testing workflow [packages/ng-schematics/src/builders/puppeteer/index.ts:201-244](), [packages/ng-schematics/src/schematics/ng-add/index.ts:39-49]().

### Package Structure

```mermaid
graph TD
    Package[""@puppeteer/ng-schematics""] --> Schematics["collection.json"]
    Package --> Builders["builders.json"]
    
    Schematics --> NgAddSchematic["ngAdd() in index.ts"]
    Schematics --> E2ESchematic["e2e schematic"]
    Schematics --> ConfigSchematic["config schematic"]
    
    Builders --> PuppeteerBuilder["executeE2ETest() in index.ts"]
    PuppeteerBuilder --> BuilderImpl["createBuilder()"]
    
    NgAddSchematic --> AddCommonFiles["addCommonFiles() in files.ts"]
    NgAddSchematic --> UpdateAngularJson["updateAngularJsonScripts() in packages.ts"]
    NgAddSchematic --> UpdatePackageJson["addPackageJsonDependencies() in packages.ts"]
```
Sources: [packages/ng-schematics/src/builders/puppeteer/index.ts:244-244](), [packages/ng-schematics/src/schematics/ng-add/index.ts:39-49](), [packages/ng-schematics/src/schematics/utils/files.ts:36-45]()

### CLI Command Flow

```mermaid
graph LR
    NgAdd["ng add @puppeteer/ng-schematics"] --> NgAddRule["ngAdd()"]
    NgGenerate["ng generate @puppeteer/ng-schematics:e2e"] --> E2ERule["e2eSchematic()"]
    NgE2E["ng e2e"] --> AngularJson["angular.json architect.e2e"]
    
    NgAddRule --> ChainRules["chain()"]
    ChainRules --> AddFiles["addCommonFilesHelper()"]
    ChainRules --> UpdateJson["updateAngularJsonScripts()"]
    ChainRules --> UpdatePkg["addPackageJsonDependencies()"]
    
    AddFiles --> TestRunnerTemplates["TestRunner templates"]
    TestRunnerTemplates --> JestFiles["jest/config.js"]
    TestRunnerTemplates --> MochaFiles[".mocharc.cjs"]
    TestRunnerTemplates --> JasmineFiles["jasmine.json"]
    TestRunnerTemplates --> NodeFiles["node:test"]
    
    AngularJson --> PuppeteerBuilder["executeE2ETest()"]
    PuppeteerBuilder --> LaunchDevServer["startServer()"]
    PuppeteerBuilder --> RunTests["executeCommand()"]
```
Sources: [packages/ng-schematics/src/builders/puppeteer/index.ts:154-228](), [packages/ng-schematics/src/schematics/ng-add/index.ts:39-49](), [packages/ng-schematics/src/schematics/utils/packages.ts:82-188]()

## Schematic Implementations

### ng-add Schematic

The `ng-add` schematic initializes Puppeteer testing infrastructure when running `ng add @puppeteer/ng-schematics` [packages/ng-schematics/README.md:11-13](). It is defined in the schematics collection and invoked by the Angular CLI [packages/ng-schematics/test/src/utils.ts:93-96]().

#### ng-add Execution Flow

```mermaid
graph TD
    NgAddEntry["ngAdd(options: SchematicsOptions)"] --> AddDeps["addDependencies(options)"]
    AddDeps --> GetDeps["getDependenciesFromOptions()"]
    GetDeps --> FetchVersion["getPackageLatestNpmVersion()"]
    FetchVersion --> AddPkgDeps["addPackageJsonDependencies()"]
    
    NgAddEntry --> AddCommon["addCommonFiles(options)"]
    AddCommon --> AddCommonHelper["addCommonFilesHelper()"]
    
    NgAddEntry --> AddOther["addOtherFiles(options)"]
    AddOther --> AddFramework["addFrameworkFiles()"]
    
    NgAddEntry --> UpdScripts["updateScripts()"]
    UpdScripts --> AddPkgScripts["addPackageJsonScripts()"]
    
    NgAddEntry --> UpdAngular["updateAngularConfig(options)"]
    UpdAngular --> UpdateAngularJson["updateAngularJsonScripts()"]
```

The schematic performs these operations:
- **File Generation**: Copies templates from `src/schematics/ng-add/files/` based on the selected test runner [packages/ng-schematics/src/schematics/ng-add/index.ts:100-127]()
- **Configuration Updates**: Modifies `angular.json` to register `@puppeteer/ng-schematics:puppeteer` builder [packages/ng-schematics/src/schematics/utils/packages.ts:150-189]()
- **Dependency Installation**: Adds `puppeteer` and test runner packages to `package.json` [packages/ng-schematics/src/schematics/utils/packages.ts:82-103]()
- **TypeScript Configuration**: Creates `tsconfig.json` with appropriate module resolution settings [packages/ng-schematics/test/src/ng-add.test.ts:104-117]()

Sources: [packages/ng-schematics/src/schematics/ng-add/index.ts:39-135](), [packages/ng-schematics/src/schematics/utils/packages.ts:82-189]()

### e2e Schematic

The `e2e` schematic generates individual test files via `ng generate @puppeteer/ng-schematics:e2e <name>` [packages/ng-schematics/README.md:38-44](). It creates test files in the project's E2E directory with templates corresponding to the test runner [packages/ng-schematics/src/schematics/utils/files.ts:123-135]().

#### Generated Test File Structure

The schematic generates test files with these characteristics:
- **File Name Pattern**: `<name>.<ext>.ts` where `ext` is `e2e` for Jest/Jasmine/Mocha or `test` for Node [packages/ng-schematics/src/schematics/ng-add/index.ts:109-109]()
- **Template Source**: `src/schematics/ng-add/files/common/e2e/tests/app.__ext@dasherize__.ts.template`
- **Location**: Project's E2E directory [packages/ng-schematics/src/schematics/utils/files.ts:63-76]()
- **Content**: Test boilerplate with `setupBrowserHooks()`, navigation to route, and basic assertions [packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tests/utils.ts.template:10-39]()

Sources: [packages/ng-schematics/src/schematics/utils/files.ts:47-77](), [packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tests/utils.ts.template:1-39]()

## Test Runner Support

The package supports four test runners, each with distinct configuration files and template structures. The test runner is selected during `ng add` via the `--test-runner` option [packages/ng-schematics/README.md:17-36]().

### Test Runner Configuration Matrix

| Test Runner | Config File | Lifecycle Hooks | Test Extension | Template Directory |
|-------------|-------------|----------------|----------------|-------------------|
| `jest` | `jest.config.js` | `beforeAll`, `afterAll` | `.e2e.ts` | `files/jest/` [packages/ng-schematics/src/schematics/ng-add/files/jest/e2e/jest.config.js:1-11]() |
| `mocha` | `.mocharc.cjs` | `before`, `after` | `.e2e.ts` | `files/mocha/` [packages/ng-schematics/src/builders/puppeteer/index.ts:37-38]() |
| `jasmine` | `jasmine.json` | `beforeAll`, `afterAll` | `.e2e.ts` | `files/jasmine/` [packages/ng-schematics/src/builders/puppeteer/index.ts:33-34]() |
| `node` | None (built-in) | `before`, `after` | `.test.ts` | `files/node/` [packages/ng-schematics/src/builders/puppeteer/index.ts:39-46]() |

### Template Conditional Logic

The schematics use EJS-style template syntax to generate runner-specific code [packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tests/utils.ts.template:1-39]():

```mermaid
graph TD
    TemplateEngine["Template Processing"] --> ConditionalBlocks["<% if(testRunner == '...') { %>"]
    
    ConditionalBlocks --> JestBlock["testRunner == 'jest'"]
    ConditionalBlocks --> MochaBlock["testRunner == 'mocha'"]
    ConditionalBlocks --> JasmineBlock["testRunner == 'jasmine'"]
    ConditionalBlocks --> NodeBlock["testRunner == 'node'"]
    
    JestBlock --> JestHooks["beforeAll/afterAll hooks"]
    JestBlock --> JestConfig["jest.config.js with testMatch"]
    
    MochaBlock --> MochaHooks["before/after hooks"]
    MochaBlock --> MochaConfig[".mocharc.cjs config"]
    
    JasmineBlock --> JasmineHooks["beforeAll/afterAll hooks"]
    JasmineBlock --> JasmineConfig["jasmine.json config"]
    
    NodeBlock --> NodeImports["import {before, after} from 'node:test'"]
    NodeBlock --> NodeHooks["before/after hooks"]
```
Sources: [packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tests/utils.ts.template:1-39](), [packages/ng-schematics/src/schematics/ng-add/files/jest/e2e/jest.config.js:1-11]()

### utils.ts Template Structure

The generated `utils.ts` file implements test runner-specific browser lifecycle management [packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tests/utils.ts.template:10-39]():

```mermaid
graph LR
    UtilsModule["setupBrowserHooks()"] --> Imports["Test runner imports"]
    UtilsModule --> State["Browser state variables"]
    UtilsModule --> Hooks["setupBrowserHooks()"]
    UtilsModule --> Getter["getBrowserState()"]
    
    State --> BrowserVar["let browser: puppeteer.Browser"]
    State --> PageVar["let page: puppeteer.Page"]
    
    Hooks --> BeforeHook["before/beforeAll"]
    BeforeHook --> LaunchBrowser["puppeteer.launch()"]
    BeforeHook --> NewPage["browser.newPage()"]
    
    Hooks --> AfterHook["after/afterAll"]
    AfterHook --> CloseBrowser["browser.close()"]
    
    Getter --> ReturnState["return {browser, page, baseUrl}"]
```
Sources: [packages/ng-schematics/src/schematics/ng-add/files/common/e2e/tests/utils.ts.template:10-56]()

## File Generation System

The schematics use Angular's template system (`addFilesToProjects`, `addFilesSingle`, `mergeWith`) to generate files based on the selected test runner and project configuration [packages/ng-schematics/src/schematics/utils/files.ts:36-77]().

### Template Processing

```mermaid
graph LR
    TemplateFiles["FilesOptions"] --> CommonTemplates["addCommonFiles()"]
    TemplateFiles --> RunnerTemplates["addFrameworkFiles()"]
    
    CommonTemplates --> UtilsTemplate["utils.ts.template"]
    CommonTemplates --> AppTestTemplate["app.__ext@dasherize__.ts.template"]
    
    RunnerTemplates --> JestDir["files/jest"]
    RunnerTemplates --> MochaDir["files/mocha"]
    RunnerTemplates --> JasmineDir["files/jasmine"]
    
    Engine["applyTemplates()"] --> VariableSubstitution["baseUrl, tsConfigPath, project"]
    Engine --> Dasherization["strings.dasherize"]
```
Sources: [packages/ng-schematics/src/schematics/utils/files.ts:36-135]()

## Development and Testing Infrastructure

### Smoke Testing System

The package includes comprehensive smoke testing via `tools/smoke.mjs` to validate schematic functionality across different test runners and project types [packages/ng-schematics/tools/smoke.mjs:62-117]().

```mermaid
graph TD
    SmokeTest["smoke.mjs"] --> VerifyAngularCli["verifyAngularCliInstalled()"]
    SmokeTest --> TestRunners["['node', 'jest', 'jasmine', 'mocha']"]
    
    TestRunners --> ProjectTypes["Project Type Generation"]
    ProjectTypes --> AngularProjectSingle["AngularProjectSingle"]
    ProjectTypes --> AngularProjectMulti["AngularProjectMulti"]
    
    AngularProjectSingle --> SingleAppProject["ng new (single)"]
    AngularProjectMulti --> MultiAppWorkspace["ng new --create-application=false"]
    MultiAppWorkspace --> GenerateApps["ng generate application"]
    
    ProjectTypes --> CreateProjects["project.create()"]
    CreateProjects --> RunNgAdd["project.runNgAdd()"]
    RunNgAdd --> RunSmoke["project.runSmoke()"]
    
    RunSmoke --> E2EExecution["ng e2e command"]
```
Sources: [packages/ng-schematics/tools/smoke.mjs:62-117](), [packages/ng-schematics/tools/projects.mjs:164-209]()

### Project Management Classes

```mermaid
graph LR
    AngularProject["AngularProject class"] --> StaticMethods["AngularProject.port()"]
    AngularProject --> InstanceMethods["executeCommand()"]
    
    StaticMethods --> RandomPort["AngularProject.randomPort()"]
    StaticMethods --> PortAllocation["Set of ports"]
    
    AngularProject --> SingleProject["AngularProjectSingle"]
    AngularProject --> MultiProject["AngularProjectMulti"]
    
    SingleProject --> SingleCreate["createProject() single"]
    MultiProject --> MultiCreate["createProject() multi"]
```
Sources: [packages/ng-schematics/tools/projects.mjs:13-209]()

---

# Page: Browser-side and Extension Targets

# Browser-side and Extension Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.browser.installextension.md](docs/api/puppeteer.browser.installextension.md)
- [docs/api/puppeteer.browser.uninstallextension.md](docs/api/puppeteer.browser.uninstallextension.md)
- [docs/api/puppeteer.extensioninstalloptions.md](docs/api/puppeteer.extensioninstalloptions.md)
- [docs/api/puppeteer.launchoptions.md](docs/api/puppeteer.launchoptions.md)
- [docs/api/puppeteer.supportedwebdrivercapabilities.md](docs/api/puppeteer.supportedwebdrivercapabilities.md)
- [docs/api/puppeteer.supportedwebdrivercapability.md](docs/api/puppeteer.supportedwebdrivercapability.md)
- [docs/guides/chrome-extensions.md](docs/guides/chrome-extensions.md)
- [docs/guides/running-puppeteer-in-extensions.md](docs/guides/running-puppeteer-in-extensions.md)
- [docs/guides/running-puppeteer-in-the-browser.md](docs/guides/running-puppeteer-in-the-browser.md)
- [examples/puppeteer-in-browser/rollup.config.mjs](examples/puppeteer-in-browser/rollup.config.mjs)
- [examples/puppeteer-in-extension/.gitignore](examples/puppeteer-in-extension/.gitignore)
- [examples/puppeteer-in-extension/background.js](examples/puppeteer-in-extension/background.js)
- [examples/puppeteer-in-extension/iframe.html](examples/puppeteer-in-extension/iframe.html)
- [examples/puppeteer-in-extension/manifest.json](examples/puppeteer-in-extension/manifest.json)
- [examples/puppeteer-in-extension/package-lock.json](examples/puppeteer-in-extension/package-lock.json)
- [examples/puppeteer-in-extension/package.json](examples/puppeteer-in-extension/package.json)
- [examples/puppeteer-in-extension/playground.html](examples/puppeteer-in-extension/playground.html)
- [examples/puppeteer-in-extension/rollup.config.mjs](examples/puppeteer-in-extension/rollup.config.mjs)
- [packages/puppeteer-core/src/cdp/Extension.ts](packages/puppeteer-core/src/cdp/Extension.ts)
- [packages/puppeteer-core/src/cdp/ExtensionTransport.test.ts](packages/puppeteer-core/src/cdp/ExtensionTransport.test.ts)
- [packages/puppeteer-core/src/cdp/ExtensionTransport.ts](packages/puppeteer-core/src/cdp/ExtensionTransport.ts)
- [packages/puppeteer-core/src/index-browser.ts](packages/puppeteer-core/src/index-browser.ts)
- [packages/puppeteer-core/src/node/LaunchOptions.ts](packages/puppeteer-core/src/node/LaunchOptions.ts)
- [test/installation/assets/puppeteer/puppeteer-in-extension.js](test/installation/assets/puppeteer/puppeteer-in-extension.js)
- [test/src/cdp/extensions.test.ts](test/src/cdp/extensions.test.ts)

</details>



## Purpose and Scope
This page details how `puppeteer-core` can be executed outside of a traditional Node.js environment—specifically inside client-side web pages and Chrome extensions. It covers the browser-specific entrypoint (`index-browser.ts`), the `ExtensionTransport` implementation for the `chrome.debugger` API, and extension management primitives like `CdpExtension`.

Sources: `docs/guides/running-puppeteer-in-the-browser.md()`, `docs/guides/running-puppeteer-in-extensions.md()`

---

## 1. Browser Entrypoint and Client-Side Execution

When running Puppeteer inside a web browser page rather than Node.js, Node-specific modules (`fs`, `child_process`, `net`, etc.) are unavailable. To support this, `puppeteer-core` provides a dedicated browser-compatible entrypoint (`packages/puppeteer-core/src/index-browser.ts`) that excludes local process launching utilities (`puppeteer.launch()`) and retains connection-only features (`puppeteer.connect()`).

### Capabilities and Limitations
* **Supported:** Connecting to remote browser instances via WebSockets (`connect`), evaluating scripts, generating PDFs/screenshots, page navigation, cookie management, and network interception.
* **Not Supported:** Local browser installation or downloading (`@puppeteer/browsers`), spawning browser processes via `child_process`, or pipe-based transports.

### Bundler Configuration
Because browsers cannot natively resolve Node.js package exports or external modules out-of-the-box, client applications must bundle `puppeteer-core` using bundlers like Rollup or Webpack.

```ts
import puppeteer from 'puppeteer-core/lib/puppeteer/puppeteer-core-browser.js';

const browser = await puppeteer.connect({
  browserWSEndpoint: wsUrl,
});

const pages = await browser.pages();
browser.disconnect();
```

Sources: `docs/guides/running-puppeteer-in-the-browser.md:32-44()`, `packages/puppeteer-core/src/index-browser.ts()`

---

## 2. Chrome Extensions and `ExtensionTransport`

Running Puppeteer inside a Chrome Extension requires interacting with the Chrome DevTools Protocol (CDP) through the restricted `chrome.debugger` extension API. Because `chrome.debugger` imposes limitations (such as attaching to one tab/target at a time and lacking a full browser-level CDP socket), Puppeteer uses `ExtensionTransport` (`packages/puppeteer-core/src/cdp/ExtensionTransport.ts`) to bridge CDP message formatting with `chrome.debugger` commands.

### `ExtensionTransport` Implementation
`ExtensionTransport` implements the `ConnectionTransport` interface. It manages tab attachment, event forwarding, and synthetic responses for browser-level commands that are not natively supported by `chrome.debugger`.

```typescript
export class ExtensionTransport implements ConnectionTransport {
  static async connectTab(tabId: number): Promise<ExtensionTransport> {
    await chrome.debugger.attach({tabId}, '1.3');
    return new ExtensionTransport(tabId);
  }
  // ...
}
```

Key behaviors handled by `ExtensionTransport` include:
* **Tab Attachment:** Attaches the debugger to a specific target tab ID using `chrome.debugger.attach` [packages/puppeteer-core/src/cdp/ExtensionTransport.ts:36-39]().
* **Event Dispatching:** Listens to `chrome.debugger.onEvent` and maps debuggee events into JSON-serialized CDP responses [packages/puppeteer-core/src/cdp/ExtensionTransport.ts:51-68]().
* **Synthetic Protocol Responses:** Intercepts global/browser commands like `Browser.getVersion`, `Target.getBrowserContexts`, and `Target.setDiscoverTargets` to return mock/dummy structures compatible with Puppeteer's initialization handshake [packages/puppeteer-core/src/cdp/ExtensionTransport.ts:79-126]().
* **Session ID Rewriting:** Translates and rewrites session identifiers (`pageTargetSessionId`) when routing commands to sub-targets via `chrome.debugger.sendCommand` [packages/puppeteer-core/src/cdp/ExtensionTransport.ts:162-191]().

Sources: `packages/puppeteer-core/src/cdp/ExtensionTransport.ts:35-197()`, `docs/guides/running-puppeteer-in-extensions.md:10-48()`

---

## 3. Extension Management and API Integration

Puppeteer provides built-in mechanisms to load, query, inspect, and interact with unpacked Chrome extensions during testing or extension development.

### Launching with Extensions
Extensions can be loaded statically via `LaunchOptions` or dynamically at runtime using `browser.installExtension()`:

```ts
const browser = await puppeteer.launch({
  enableExtensions: [pathToExtension],
});
```

The underlying configuration properties are defined in `LaunchOptions` (`packages/puppeteer-core/src/node/LaunchOptions.ts`), which supports enabling extensions, configuring incognito profile access, and passing command-line flags.

Sources: `packages/puppeteer-core/src/node/LaunchOptions.ts:67-72()`, `docs/guides/chrome-extensions.md:7-31()`

### The `CdpExtension` Class
The `CdpExtension` class (`packages/puppeteer-core/src/cdp/Extension.ts`) extends the abstract `Extension` base class to provide concrete introspection for extension targets:
* `workers()`: Filters browser targets to locate extension service workers running under `chrome-extension://<id>` [packages/puppeteer-core/src/cdp/Extension.ts:36-64]().
* `pages()`: Discovers background pages and extension UI pages associated with the extension ID [packages/puppeteer-core/src/cdp/Extension.ts:66-94]().
* `triggerAction()`: Dispatches the `Extensions.triggerAction` CDP command to simulate a user clicking the extension's toolbar icon [packages/puppeteer-core/src/cdp/Extension.ts:96-101]().

Sources: `packages/puppeteer-core/src/cdp/Extension.ts:14-110()`

---

## 4. Architecture and Data Flow Diagrams

### Diagram 1: Browser-Side Client Connection Architecture
This diagram maps high-level browser automation actors to their corresponding codebase entities when running `puppeteer-core` in a web page.

```mermaid
graph TD
  subgraph "Client Webpage"
    A["User Script"] -->|Imports| B["index-browser.ts"]
    B -->|Calls| C["WebSocketTransport"]
  end

  subgraph "Remote Browser Instance"
    C -->|WebSocket Connection| D["CDP / BiDi Server"]
    D -->|Manages| E["Target / Page / ExecutionContext"]
  end

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `packages/puppeteer-core/src/index-browser.ts()`, `docs/guides/running-puppeteer-in-the-browser.md()`

### Diagram 2: `ExtensionTransport` Message Routing & Protocol Bridging
This diagram illustrates how Puppeteer commands flow through `ExtensionTransport` to the `chrome.debugger` API inside a Chrome extension environment.

```mermaid
graph TD
  subgraph "Puppeteer Core"
    P["CdpBrowser / Page"] -->|Sends CDP Command| T["ExtensionTransport.send()"]
  end

  subgraph "Extension Transport Layer"
    T -->|Parses Method| S{"Method Type"}
    S -->|Browser.getVersion| R1["Synthetic Response"]
    S -->|Target.setDiscoverTargets| R2["Mock Tab/Page Targets"]
    S -->|Runtime.evaluate / etc| CMD["chrome.debugger.sendCommand()"]
  end

  subgraph "Chrome Extension API"
    CMD -->|Interacts with Tab| DBG["chrome.debugger API"]
    DBG -->|Fires Events| EVT["ExtensionTransport.#debuggerEventHandler"]
    EVT -->|Dispatches| P
  end

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `packages/puppeteer-core/src/cdp/ExtensionTransport.ts:35-197()`, `packages/puppeteer-core/src/cdp/Extension.ts:14-110()`

---

# Page: Browser Management

# Browser Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.connectoptions.md](docs/api/puppeteer.connectoptions.md)
- [packages/puppeteer-core/src/bidi/BrowserConnector.ts](packages/puppeteer-core/src/bidi/BrowserConnector.ts)
- [packages/puppeteer-core/src/cdp/BrowserConnector.ts](packages/puppeteer-core/src/cdp/BrowserConnector.ts)
- [packages/puppeteer-core/src/common/BrowserConnector.test.ts](packages/puppeteer-core/src/common/BrowserConnector.test.ts)
- [packages/puppeteer-core/src/common/BrowserConnector.ts](packages/puppeteer-core/src/common/BrowserConnector.ts)
- [packages/puppeteer-core/src/common/ConnectOptions.ts](packages/puppeteer-core/src/common/ConnectOptions.ts)
- [packages/puppeteer-core/src/common/Puppeteer.ts](packages/puppeteer-core/src/common/Puppeteer.ts)
- [packages/puppeteer-core/src/node/BrowserLauncher.ts](packages/puppeteer-core/src/node/BrowserLauncher.ts)
- [packages/puppeteer-core/src/node/FirefoxLauncher.test.ts](packages/puppeteer-core/src/node/FirefoxLauncher.test.ts)

</details>



Browser Management in Puppeteer encompasses browser installation, versioning, launching, configuration, and connection workflows across the `puppeteer`, `puppeteer-core`, and `@puppeteer/browsers` packages [packages/puppeteer-core/src/node/BrowserLauncher.ts:1-18](). This subsystem ensures that compatible browser binaries are correctly discovered, cached, configured, and spawned for automation tasks.

**Title: Browser Management Architecture**
```mermaid
graph TB
    subgraph "Puppeteer Core"
        BL["BrowserLauncher<br/>packages/puppeteer-core/src/node/BrowserLauncher.ts"]
        BC["_connectToBrowser<br/>packages/puppeteer-core/src/common/BrowserConnector.ts"]
        CO["ConnectOptions<br/>packages/puppeteer-core/src/common/ConnectOptions.ts"]
    end
    
    subgraph "Browsers Package"
        IB["InstalledBrowser<br/>@puppeteer/browsers"]
        L["launch<br/>@puppeteer/browsers"]
        EP["computeExecutablePath<br/>@puppeteer/browsers"]
    end
    
    BL -->|invokes| L
    BL -->|uses| EP
    BC -->|handles| CO
    BL -->|parses| CO
```
Sources: [packages/puppeteer-core/src/node/BrowserLauncher.ts:10-45](), [packages/puppeteer-core/src/common/BrowserConnector.ts:63-87]()

---

## 4.1. Browser Launching and Configuration

The launching and configuration subsystem is responsible for spawning browser instances, validating launch arguments, managing temporary or persistent user data directories, and establishing CDP or WebDriver BiDi connections. 

The base `BrowserLauncher` abstract class handles common launch lifecycles, including environment variable handling, signal interception (`SIGINT`, `SIGTERM`), slow motion (`slowMo`), and viewport defaults [packages/puppeteer-core/src/node/BrowserLauncher.ts:91-150](). Connection options (`ConnectOptions`) define parameters for attaching to existing browser endpoints via `_connectToBrowser`, supporting options such as `browserWSEndpoint`, `browserURL`, release channels, and URL filtering (`blocklist` and `allowlist`) [packages/puppeteer-core/src/common/ConnectOptions.ts:105-182](), [packages/puppeteer-core/src/common/BrowserConnector.ts:63-87]().

For details, see [Browser Launching and Configuration](#4.1).

Sources: [packages/puppeteer-core/src/node/BrowserLauncher.ts:91-241](), [packages/puppeteer-core/src/common/ConnectOptions.ts:105-239](), [packages/puppeteer-core/src/common/BrowserConnector.ts:63-195]()

---

## 4.2. Browser Version Management

Puppeteer maintains strict synchronization between library releases and browser versions to guarantee stability and prevent breaking changes from unverified upstream releases. Version metadata is tracked via version mapping tables and revision lists.

Browser channels (such as `chrome`, `chrome-beta`, `chrome-dev`, and `chrome-canary`) are mapped to corresponding automation targets [packages/puppeteer-core/src/common/ConnectOptions.ts:45-47](). Automated GitHub Actions workflows routinely check for upstream browser updates, executing tests against canary builds and generating automated pull requests to update version pins.

For details, see [Browser Version Management](#4.2).

Sources: [packages/puppeteer-core/src/common/ConnectOptions.ts:45-47]()

---

## 4.3. Configuration System

The configuration subsystem provides a unified mechanism for customizing Puppeteer's behavior through configuration files (such as `puppeteer.config.js` or `.puppeteerrc.cjs`), environment variables (`PUPPETEER_CACHE_DIR`, `PUPPETEER_SKIP_DOWNLOAD`), and programmatic options.

Cache directory resolution determines where downloaded browser binaries are stored across different operating systems (Linux, macOS, Windows), preventing redundant downloads during package installation.

For details, see [Configuration System](#4.3).

Sources: [packages/puppeteer-core/src/node/BrowserLauncher.ts:1-18](), [packages/puppeteer-core/src/common/BrowserConnector.ts:140-155]()

---

# Page: Browser Launching and Configuration

# Browser Launching and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.browser.installextension.md](docs/api/puppeteer.browser.installextension.md)
- [docs/api/puppeteer.browser.uninstallextension.md](docs/api/puppeteer.browser.uninstallextension.md)
- [docs/api/puppeteer.browserlauncher.executablepath.md](docs/api/puppeteer.browserlauncher.executablepath.md)
- [docs/api/puppeteer.connect.md](docs/api/puppeteer.connect.md)
- [docs/api/puppeteer.connectoptions.md](docs/api/puppeteer.connectoptions.md)
- [docs/api/puppeteer.defaultargs.md](docs/api/puppeteer.defaultargs.md)
- [docs/api/puppeteer.executablepath.md](docs/api/puppeteer.executablepath.md)
- [docs/api/puppeteer.extensioninstalloptions.md](docs/api/puppeteer.extensioninstalloptions.md)
- [docs/api/puppeteer.launch.md](docs/api/puppeteer.launch.md)
- [docs/api/puppeteer.launchoptions.md](docs/api/puppeteer.launchoptions.md)
- [docs/api/puppeteer.puppeteernode.defaultargs.md](docs/api/puppeteer.puppeteernode.defaultargs.md)
- [docs/api/puppeteer.puppeteernode.executablepath.md](docs/api/puppeteer.puppeteernode.executablepath.md)
- [docs/guides/chrome-extensions.md](docs/guides/chrome-extensions.md)
- [packages/puppeteer-core/src/bidi/BrowserConnector.ts](packages/puppeteer-core/src/bidi/BrowserConnector.ts)
- [packages/puppeteer-core/src/bidi/Connection.test.ts](packages/puppeteer-core/src/bidi/Connection.test.ts)
- [packages/puppeteer-core/src/cdp/Browser.test.ts](packages/puppeteer-core/src/cdp/Browser.test.ts)
- [packages/puppeteer-core/src/cdp/BrowserConnector.ts](packages/puppeteer-core/src/cdp/BrowserConnector.ts)
- [packages/puppeteer-core/src/common/BrowserConnector.test.ts](packages/puppeteer-core/src/common/BrowserConnector.test.ts)
- [packages/puppeteer-core/src/common/BrowserConnector.ts](packages/puppeteer-core/src/common/BrowserConnector.ts)
- [packages/puppeteer-core/src/common/ConnectOptions.ts](packages/puppeteer-core/src/common/ConnectOptions.ts)
- [packages/puppeteer-core/src/common/Puppeteer.ts](packages/puppeteer-core/src/common/Puppeteer.ts)
- [packages/puppeteer-core/src/node/BrowserLauncher.ts](packages/puppeteer-core/src/node/BrowserLauncher.ts)
- [packages/puppeteer-core/src/node/ChromeLauncher.test.ts](packages/puppeteer-core/src/node/ChromeLauncher.test.ts)
- [packages/puppeteer-core/src/node/ChromeLauncher.ts](packages/puppeteer-core/src/node/ChromeLauncher.ts)
- [packages/puppeteer-core/src/node/FirefoxLauncher.test.ts](packages/puppeteer-core/src/node/FirefoxLauncher.test.ts)
- [packages/puppeteer-core/src/node/FirefoxLauncher.ts](packages/puppeteer-core/src/node/FirefoxLauncher.ts)
- [packages/puppeteer-core/src/node/LaunchOptions.ts](packages/puppeteer-core/src/node/LaunchOptions.ts)
- [packages/puppeteer-core/src/node/PuppeteerNode.test.ts](packages/puppeteer-core/src/node/PuppeteerNode.test.ts)
- [test/src/cdp/extensions.test.ts](test/src/cdp/extensions.test.ts)
- [test/src/mocha-utils.ts](test/src/mocha-utils.ts)

</details>



## Purpose and Scope

This document details the browser launching and connection architecture in Puppeteer, focusing on how `BrowserLauncher` [packages/puppeteer-core/src/node/BrowserLauncher.ts:91-91](), `ChromeLauncher` [packages/puppeteer-core/src/node/ChromeLauncher.ts:32-32](), and `FirefoxLauncher` [packages/puppeteer-core/src/node/FirefoxLauncher.ts:25-25]() manage process creation, command-line argument composition, user data directories, and the `puppeteer.connect` flow.

---

## Launch Architecture and Classes

Puppeteer abstracts browser process management using base and subclass launchers located in `packages/puppeteer-core/src/node/`. The abstract class `BrowserLauncher` defines the template method for launching, validating executables, handling cleanups, and spawning processes.

### Launch Flow Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language"
        A["Launch Request"] --> B["Resolve Executable"]
        B --> C["Compute Arguments"]
        C --> D["Spawn Process"]
        D --> E["Establish Connection"]
    end

    subgraph "Code Entity Space"
        F["PuppeteerNode.launch()"] --> G["ChromeLauncher.launch() / FirefoxLauncher.launch()"]
        G --> H["BrowserLauncher.computeLaunchArguments()"]
        H --> I["packages/@puppeteer/browsers launch()"]
        I --> J["Connection / WebSocketTransport"]
    end

    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
**Sources:** `[packages/puppeteer-core/src/node/BrowserLauncher.ts:127-241]`, `[packages/puppeteer-core/src/node/ChromeLauncher.ts:37-60]`, `[packages/puppeteer-core/src/node/FirefoxLauncher.ts:45-131]`

---

## Core Launch Options (`LaunchOptions` and `ConnectOptions`)

The `LaunchOptions` interface extends `ConnectOptions` to govern executable binaries, argument overrides, debugging ports, signals, and timeouts [packages/puppeteer-core/src/node/LaunchOptions.ts:39-39]().

### Configuration Properties Overview

| Property | Type | Description | File Citation |
|----------|------|-------------|---|
| `executablePath` | `string` | Custom path to browser binary | `[packages/puppeteer-core/src/node/LaunchOptions.ts:54-54]()` |
| `channel` | `ChromeReleaseChannel` | Release channel (`chrome`, `chrome-beta`, etc.) | `[packages/puppeteer-core/src/node/LaunchOptions.ts:44-44]()` |
| `ignoreDefaultArgs` | `boolean \| string[]` | Omits or filters default flags | `[packages/puppeteer-core/src/node/LaunchOptions.ts:61-61]()` |
| `pipe` | `boolean` | Communicates over stdin/stdout pipes instead of WebSocket | `[packages/puppeteer-core/src/node/LaunchOptions.ts:111-111]()` |
| `debuggingPort` | `number` | Explicit remote debugging port | `[packages/puppeteer-core/src/node/LaunchOptions.ts:158-158]()` |
| `userDataDir` | `string` | Profile directory path | `[packages/puppeteer-core/src/node/LaunchOptions.ts:148-148]()` |
| `extraPrefsFirefox` | `Record<string, unknown>` | Firefox-specific profile preferences | `[packages/puppeteer-core/src/node/LaunchOptions.ts:120-120]()` |

**Sources:** `[packages/puppeteer-core/src/node/LaunchOptions.ts:39-167]`, `[packages/puppeteer-core/src/common/ConnectOptions.ts:105-239]`

---

## Command-Line Arguments & Default Arguments

Both `ChromeLauncher` and `FirefoxLauncher` compile argument vectors by merging default flags with user-supplied arrays.

### Argument Computation Flow

```mermaid
graph LR
    subgraph "Code Entity Space"
    UA["LaunchOptions.args"] --> CL["ChromeLauncher.computeLaunchArguments()"]
    DA["ChromeLauncher.defaultArgs()"] --> CL
    IDA["LaunchOptions.ignoreDefaultArgs"] --> CL
    CL --> RLA["ResolvedLaunchArgs"]
    end
```
**Sources:** `[packages/puppeteer-core/src/node/ChromeLauncher.ts:65-149]`, `[packages/puppeteer-core/src/node/BrowserLauncher.ts:49-54]`

`ChromeLauncher.defaultArgs()` populates base flags like `--disable-features=Translate,AcceptCHFrame,MediaRouter` and adds debugging pipes or ports (`--remote-debugging-pipe` or `--remote-debugging-port=0`) if not explicitly specified `[packages/puppeteer-core/src/node/ChromeLauncher.ts:90-104]`, `[packages/puppeteer-core/src/node/ChromeLauncher.ts:167-220]`.

---

## User Data Directory Management

Puppeteer isolates user profiles using temporary or persistent user data directories. 

- **Temporary Directories:** Generated using `node:fs/promises` `mkdtemp` inside a profile path via `ChromeLauncher` `[packages/puppeteer-core/src/node/ChromeLauncher.ts:115-120]` or `FirefoxLauncher` `[packages/puppeteer-core/src/node/FirefoxLauncher.ts:102-107]`.
- **Cleanup:** Managed upon process termination through `BrowserLauncher.cleanUserDataDir` and exit signal handlers `[packages/puppeteer-core/src/node/BrowserLauncher.ts:187-238]`, `[packages/puppeteer-core/src/node/ChromeLauncher.ts:154-165]`.

**Sources:** `[packages/puppeteer-core/src/node/ChromeLauncher.ts:106-130]`, `[packages/puppeteer-core/src/node/BrowserLauncher.ts:175-239]`

---

## Connect Flow (`puppeteer.connect`)

When attaching to an already running browser instance via `puppeteer.connect()`, Puppeteer resolves the endpoint using `_connectToBrowser()` `[packages/puppeteer-core/src/common/BrowserConnector.ts:63-87]`.

### Connect Flow Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language"
        L1["Connect to browserURL or browserWSEndpoint"] --> L2["Establish Transport Connection"]
        L2 --> L3["Detect Protocol (CDP vs BiDi)"]
    end

    subgraph "Code Entity Space"
        S1["Puppeteer.connect()"] --> S2["_connectToBrowser()"]
        S2 --> S3["getConnectionTransport()"]
        S3 --> S4["_connectToBiDiBrowser() / _connectToCdpBrowser()"]
    end

    L1 -.-> S1
    L2 -.-> S3
    L3 -.-> S4
```
**Sources:** `[packages/puppeteer-core/src/common/Puppeteer.ts:123-129]`, `[packages/puppeteer-core/src/common/BrowserConnector.ts:63-87]`, `[packages/puppeteer-core/src/cdp/BrowserConnector.ts:22-82]`, `[packages/puppeteer-core/src/bidi/BrowserConnector.ts:27-56]`

---

## Troubleshooting Launch Failures

Common launch failures stem from missing system dependencies, sandboxing constraints on Linux, file lock issues on user data directories, or mismatching CPU architectures (e.g., running x64 Node on Apple Silicon arm64 `[packages/puppeteer-core/src/node/ChromeLauncher.ts:39-57]`).

**Sources:** `[packages/puppeteer-core/src/node/ChromeLauncher.ts:37-60]`, `[packages/puppeteer-core/src/node/BrowserLauncher.ts:174-184]`

---

# Page: Browser Version Management

# Browser Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Herebyfile.mjs](Herebyfile.mjs)
- [README.md](README.md)
- [docs/browsers-api/browsers.browserplatform.md](docs/browsers-api/browsers.browserplatform.md)
- [docs/index.md](docs/index.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/browsers/src/browser-data/browser-data.ts](packages/browsers/src/browser-data/browser-data.ts)
- [packages/browsers/src/browser-data/chrome-headless-shell.ts](packages/browsers/src/browser-data/chrome-headless-shell.ts)
- [packages/browsers/src/browser-data/chrome.ts](packages/browsers/src/browser-data/chrome.ts)
- [packages/browsers/src/browser-data/chromedriver.ts](packages/browsers/src/browser-data/chromedriver.ts)
- [packages/browsers/src/browser-data/chromium.ts](packages/browsers/src/browser-data/chromium.ts)
- [packages/browsers/src/browser-data/firefox.ts](packages/browsers/src/browser-data/firefox.ts)
- [packages/browsers/src/browser-data/types.ts](packages/browsers/src/browser-data/types.ts)
- [packages/browsers/src/detectPlatform.ts](packages/browsers/src/detectPlatform.ts)
- [packages/browsers/test/src/chrome-headless-shell/chrome-headless-shell-data.test.ts](packages/browsers/test/src/chrome-headless-shell/chrome-headless-shell-data.test.ts)
- [packages/browsers/test/src/chrome/chrome-data.test.ts](packages/browsers/test/src/chrome/chrome-data.test.ts)
- [packages/browsers/test/src/chromedriver/chromedriver-data.test.ts](packages/browsers/test/src/chromedriver/chromedriver-data.test.ts)
- [packages/browsers/test/src/utils.ts](packages/browsers/test/src/utils.ts)
- [packages/browsers/test/src/versions.ts](packages/browsers/test/src/versions.ts)
- [packages/browsers/tools/downloadTestBrowsers.mjs](packages/browsers/tools/downloadTestBrowsers.mjs)
- [packages/ng-schematics/package.json](packages/ng-schematics/package.json)
- [packages/puppeteer-core/package.json](packages/puppeteer-core/package.json)
- [packages/puppeteer-core/src/revisions.ts](packages/puppeteer-core/src/revisions.ts)
- [packages/puppeteer/package.json](packages/puppeteer/package.json)
- [packages/testserver/package.json](packages/testserver/package.json)
- [test/CanaryTestExpectations.json](test/CanaryTestExpectations.json)
- [test/TestExpectations.json](test/TestExpectations.json)
- [test/installation/package.json](test/installation/package.json)
- [test/package.json](test/package.json)
- [tools/build_daily_comment.mjs](tools/build_daily_comment.mjs)
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/download_chrome_canary.mjs](tools/download_chrome_canary.mjs)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/get_deprecated_version_range.mjs](tools/get_deprecated_version_range.mjs)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [tools/update_browser_revision.mjs](tools/update_browser_revision.mjs)
- [versions.json](versions.json)

</details>



This document describes how Puppeteer tracks, pins, and manages browser versions across releases. It covers the version tracking system (`PUPPETEER_REVISIONS` and `versions.json`), browser channel support, automated version updates, and how users can specify which browser versions to install and use.

For information about launching browsers with specific configurations, see [Browser Launching and Configuration](#4.1). For details about the browser installation and download system, see [@puppeteer/browsers](#3.3).

## Version Tracking System

Puppeteer maintains a dual-layer version tracking system that separates current "known good" versions from historical version mappings.

### PUPPETEER_REVISIONS

The `PUPPETEER_REVISIONS` constant in `packages/puppeteer-core/src/revisions.ts` defines the current browser versions that Puppeteer is tested against and recommends for use. This is the single source of truth for default browser versions.

```typescript
// packages/puppeteer-core/src/revisions.ts:10-14
export const PUPPETEER_REVISIONS = Object.freeze({
  chrome: '155.0.8059.79',
  'chrome-headless-shell': '155.0.8059.79',
  firefox: 'stable_158.0',
});
```

This object specifies:
- **chrome**: The Chrome for Testing version
- **chrome-headless-shell**: The Chrome Headless Shell version (matches Chrome version)
- **firefox**: The Firefox version, using the `stable_` prefix convention

These versions are used by:
- The `puppeteer` package's postinstall script to download browsers automatically
- The `@puppeteer/browsers` package when no explicit version is provided
- Test infrastructure to ensure consistent testing across CI

Sources: `[packages/puppeteer-core/src/revisions.ts:1-14]()`

### versions.json Structure

The `versions.json` file at the repository root maintains a historical record of which browser versions were tested with each Puppeteer release. This enables users running older Puppeteer versions to know which browser versions are compatible.

```json
// versions.json structure
{
  "lastMaintainedChromeVersion": "152.0.7977.75",
  "versions": [
    ["v25.14.0", {"chrome": "155.0.8059.79", "firefox": "stable_158.0"}],
    ["v25.13.0", {"chrome": "155.0.8059.39", "firefox": "stable_157.0.1"}],
    // ... historical entries
  ]
}
```

Key fields:
- **lastMaintainedChromeVersion**: The last Chrome version before switching to Chrome for Testing (used for legacy Chromium downloads)
- **versions**: Array of `[puppeteerVersion, browserVersions]` tuples, ordered newest to oldest

The versions array allows the system to:
- Look up compatible browser versions for any Puppeteer release
- Support `npx puppeteer browsers install` for specific Puppeteer versions
- Provide version history for documentation

Sources: `[versions.json:1-40]()`

### Version Tracking Flow

```mermaid
graph TB
    DEV["DeveloperOrCI"]
    
    subgraph "Version Sources"
        REV["PUPPETEER_REVISIONS<br/>packages/puppeteer-core/src/revisions.ts"]
        VERS["versions.json<br/>Repository root"]
    end
    
    subgraph "Consumers"
        INSTALL["puppeteerPostInstall<br/>packages/puppeteer/install.mjs"]
        BROWSERS["BrowsersPackage<br/>@puppeteer/browsers install()"]
        TEST["TestInfrastructure"]
        DOCS["Documentation"]
    end
    
    subgraph "Automated Maintenance"
        UPDATE["UpdateBrowserPinsWorkflow<br/>.github/workflows"]
        DAILY["DailyWorkflow<br/>Canary Testing"]
    end
    
    DEV -->|"reads current versions"| REV
    REV -->|"default versions"| INSTALL
    REV -->|"default versions"| BROWSERS
    REV -->|"test against"| TEST
    VERS -->|"historical lookup"| BROWSERS
    VERS -->|"version history"| DOCS
    
    UPDATE -->|"updates daily"| REV
    UPDATE -->|"appends entries"| VERS
    DAILY -->|"tests canary builds"| TEST
    
    style REV fill:#f9f9f9
    style VERS fill:#f9f9f9
```

Diagram: Version Tracking and Code Entity Binding
Sources: `[packages/puppeteer-core/src/revisions.ts:1-15]`, `[versions.json:1-40]()`

---

## Browser Channels

Puppeteer supports multiple browser release channels, allowing users to test against stable, beta, and pre-release browser versions.

### Chrome Channels

Chrome for Testing provides these channels:
- **stable**: The current stable release (default)
- **beta**: Beta preview builds
- **dev**: Developer preview builds  
- **canary**: Nightly/canary builds with latest features

The `@puppeteer/browsers` package supports installing any channel:

```typescript
import {install} from '@puppeteer/browsers';

await install({
  browser: 'chrome',
  buildId: 'canary', // or 'stable', 'beta', 'dev'
  cacheDir: './browsers',
});
```

Chrome Headless Shell follows the same channel structure.

Sources: `[packages/puppeteer-core/package.json:151-157]()`

### Firefox Channels

Firefox uses a different channel naming convention:
- **stable_VERSION**: Stable release (e.g., `stable_158.0`)
- **beta_VERSION**: Beta builds
- **nightly**: Nightly builds (no version suffix)

Firefox versions in `PUPPETEER_REVISIONS` always use the `stable_` prefix with a full version number.

Sources: `[packages/puppeteer-core/src/revisions.ts:10-14]()`

### Channel Usage Table

| Browser | Channel | Example BuildId | Description |
|---------|---------|-----------------|-------------|
| Chrome | `stable` | `stable` or `155.0.8059.79` | Current stable release |
| Chrome | `beta` | `beta` | Beta preview |
| Chrome | `dev` | `dev` | Developer preview |
| Chrome | `canary` | `canary` | Daily builds |
| Firefox | stable | `stable_158.0` | Stable release with version |
| Firefox | nightly | `nightly` | Nightly builds |
| Firefox | beta | `beta_158.0` | Beta builds with version |

Sources: `[packages/puppeteer-core/src/revisions.ts:10-14]()`

---

## Version Resolution in @puppeteer/browsers

The `@puppeteer/browsers` package implements flexible version resolution to convert user-provided version strings into downloadable browser artifacts.

### BuildId Resolution Flow

```mermaid
graph TB
    USER["UserProvidesBuildId"]
    
    subgraph "Resolution Process"
        RESOLVE["resolveBuildId()<br/>@puppeteer/browsers"]
        
        CHANNEL{"IsChannelKeyword?"}
        VERSION{"IsVersionNumber?"}
        PREFIX{"HasPrefix<br/>(stable_, beta_)?"}
        
        FETCH_LATEST["fetchLatestForChannel()<br/>Query CDN"]
        USE_VERSION["UseAsIs"]
        PARSE_PREFIX["ParsePrefixAndVersion"]
    end
    
    subgraph "Browser CDN"
        CHROME_CDN["ChromeForTestingEndpoint"]
        FIREFOX_CDN["FirefoxArchiveEndpoint"]
    end
    
    DOWNLOAD["download()<br/>FetchArchive"]
    INSTALL["InstallationMetadata"]
    
    USER --> RESOLVE
    RESOLVE --> CHANNEL
    CHANNEL -->|"Yes"| FETCH_LATEST
    CHANNEL -->|"No"| VERSION
    VERSION -->|"Yes"| USE_VERSION
    VERSION -->|"No"| PREFIX
    PREFIX -->|"Yes"| PARSE_PREFIX
    
    FETCH_LATEST --> CHROME_CDN
    FETCH_LATEST --> FIREFOX_CDN
    
    CHROME_CDN --> DOWNLOAD
    FIREFOX_CDN --> DOWNLOAD
    USE_VERSION --> DOWNLOAD
    PARSE_PREFIX --> DOWNLOAD
    
    DOWNLOAD --> INSTALL
    
    style RESOLVE fill:#f9f9f9
    style CHANNEL fill:#f9f9f9
```

Diagram: BuildId Resolution Flow
Sources: `[packages/puppeteer-core/package.json:151-157]()`

### Resolution Examples

The resolution logic handles multiple input formats:

| Input | Browser | Resolves To | Method |
|-------|---------|-------------|--------|
| `"stable"` | Chrome | Latest stable version | Query Chrome for Testing API |
| `"canary"` | Chrome | Latest canary version | Query Chrome for Testing API |
| `"155.0.8059.79"` | Chrome | Exact version | Direct download |
| `"stable_158.0"` | Firefox | Firefox 158.0 stable | Parse prefix and version |
| `"nightly"` | Firefox | Latest nightly | Query Firefox archive |

Sources: `[packages/puppeteer-core/src/revisions.ts:10-14]()`, `[packages/puppeteer-core/package.json:151-157]()`

---

## Automated Version Updates

Puppeteer uses GitHub Actions workflows to automatically check for new browser releases and update version pins.

### Daily Update Workflow

The update workflow runs periodically to query browser release channels, modify `PUPPETEER_REVISIONS`, and append entries to `versions.json`.

```mermaid
graph TB
    SCHEDULE["CronTrigger<br/>DailyWorkflow"]
    
    subgraph "Update Process"
        CHECK_CHROME["CheckChromeForTesting<br/>LatestStableVersion"]
        CHECK_FIREFOX["CheckFirefoxArchive<br/>LatestStableVersion"]
        
        COMPARE{"NewVersionAvailable?"}
        
        UPDATE_REV["UpdateRevisionsFile<br/>packages/puppeteer-core/src/revisions.ts"]
        UPDATE_VERS["AppendVersionsJson<br/>versions.json"]
        
        CREATE_PR["CreatePullRequest<br/>AutomatedCommit"]
    end
    
    subgraph "Validation"
        CI["CIWorkflow<br/>TestRunner"]
        CANARY["CanaryTests<br/>CanaryTestExpectations.json"]
    end
    
    MERGE["MergeToMain"]
    
    SCHEDULE --> CHECK_CHROME
    SCHEDULE --> CHECK_FIREFOX
    
    CHECK_CHROME --> COMPARE
    CHECK_FIREFOX --> COMPARE
    
    COMPARE -->|"Yes"| UPDATE_REV
    COMPARE -->|"No"| SCHEDULE
    
    UPDATE_REV --> UPDATE_VERS
    UPDATE_VERS --> CREATE_PR
    
    CREATE_PR --> CI
    CI --> CANARY
    CANARY --> MERGE
    
    style UPDATE_REV fill:#f9f9f9
    style UPDATE_VERS fill:#f9f9f9
```

Diagram: Automated Version Update Flow and Code Entities
Sources: `[packages/puppeteer-core/src/revisions.ts:1-15]`, `[versions.json:1-40]()`

### Canary Testing

Before merging browser updates, workflows test against pre-release browser versions:
- **Chrome canary**: Tests against `canary` channel
- **Chrome dev**: Tests against `dev` channel  
- **Firefox nightly**: Tests against `nightly` builds

Test results are tracked in `test/CanaryTestExpectations.json`, which documents known failures in pre-release browsers. When a stable browser is released, canary expectations are merged into `test/TestExpectations.json` via `tools/merge-canary-test-expectations.mjs`.

Sources: `[test/TestExpectations.json:1-25]()`

---

## User-Facing Version Selection

Users can specify browser versions through multiple interfaces.

### Configuration File

The `puppeteer` package reads configuration from `.puppeteerrc.cjs`, `puppeteer.config.js`, or `package.json`:

```javascript
// .puppeteerrc.cjs
module.exports = {
  chrome: {
    skipDownload: false,
    version: 'stable',
  },
  firefox: {
    skipDownload: true,
    version: 'nightly',
  },
};
```

Sources: `[docs/troubleshooting.md:36-48]()`

### Environment Variables

Environment variables override configuration files:

| Variable | Purpose | Example |
|----------|---------|---------|
| `PUPPETEER_SKIP_DOWNLOAD` | Skip automatic browser download | `true` |
| `PUPPETEER_EXECUTABLE_PATH` | Use specific browser binary | `/usr/bin/google-chrome` |
| `PUPPETEER_CHROME_VERSION` | Specify Chrome version to install | `stable` or `155.0.8059.79` |

Sources: `[docs/troubleshooting.md:21-27]()`

### Programmatic Installation

The `@puppeteer/browsers` package provides programmatic installation:

```typescript
import {install, Browser} from '@puppeteer/browsers';

// Install specific version
await install({
  browser: Browser.CHROME,
  buildId: '155.0.8059.79',
  cacheDir: './browsers',
});

// Install channel
await install({
  browser: Browser.CHROME,
  buildId: 'canary',
  cacheDir: './browsers',
});
```

Sources: `[packages/puppeteer-core/package.json:151-157]()`

### CLI Usage

The `@puppeteer/browsers` CLI supports version specification:

```bash
# Install specific version
npx @puppeteer/browsers install chrome@155.0.8059.79

# Install channel
npx @puppeteer/browsers install chrome@stable
npx @puppeteer/browsers install chrome@canary
```

Sources: `[README.md:28-30]()`

---

## Version Compatibility Matrix

| Puppeteer Version | Chrome Version | Firefox Version | Notes |
|-------------------|----------------|-----------------|-------|
| v25.14.0 | 155.0.8059.79 | stable_158.0 | Current |
| v25.10.0 | 152.0.7977.75 | stable_155.0 | Last maintained Chrome |

The `lastMaintainedChromeVersion` field in `versions.json` marks the last version before Puppeteer switched from Chromium to Chrome for Testing.

Sources: `[versions.json:1-38]()`, `[packages/puppeteer-core/package.json:1-37]()`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.configuration.md](docs/api/puppeteer.configuration.md)
- [docs/browsers-api/browsers.cli._constructor_.md](docs/browsers-api/browsers.cli._constructor_.md)
- [docs/browsers-api/browsers.cli.md](docs/browsers-api/browsers.cli.md)
- [docs/guides/configuration.md](docs/guides/configuration.md)
- [packages/puppeteer-core/src/common/Configuration.ts](packages/puppeteer-core/src/common/Configuration.ts)
- [packages/puppeteer/src/getConfiguration.ts](packages/puppeteer/src/getConfiguration.ts)
- [packages/puppeteer/src/node/cli.ts](packages/puppeteer/src/node/cli.ts)
- [packages/puppeteer/src/node/install.ts](packages/puppeteer/src/node/install.ts)

</details>



### Purpose and Scope
The Configuration System in Puppeteer governs how runtime and installation options are resolved, structured, and prioritized. It provides a unified mechanism to ingest settings from configuration files across multiple standard naming conventions and formats, override them with environment variables, and supply them to browser installation routines [packages/puppeteer/src/getConfiguration.ts:111-173]() and CLI utilities [packages/puppeteer/src/node/cli.ts:16-46](). 

Note that configuration file lookups and environment variable expansions are handled by the full `puppeteer` package; `puppeteer-core` does not automatically read environment variables or configuration files [docs/guides/configuration.md:30-32]().

---

## 1. Configuration Resolution and Loading Flow

Puppeteer uses the `lilconfig` library to search the file system upwards from the current working directory for configuration files [packages/puppeteer/src/getConfiguration.ts:110-128](). 

The supported search places evaluated by `getConfiguration()` include:
- `package.json` [packages/puppeteer/src/getConfiguration.ts:114]()
- `.config/puppeteer.config.cjs`, `.config/puppeteer.config.js` [packages/puppeteer/src/getConfiguration.ts:115-116]()
- `.config/puppeteerrc.cjs`, `.config/puppeteerrc.js`, `.config/puppeteerrc.json`, `.config/puppeteerrc` [packages/puppeteer/src/getConfiguration.ts:117-120]()
- `.puppeteerrc.cjs`, `.puppeteerrc.js`, `.puppeteerrc.json`, `.puppeteerrc` [packages/puppeteer/src/getConfiguration.ts:121-124]()
- `puppeteer.config.cjs`, `puppeteer.config.js` [packages/puppeteer/src/getConfiguration.ts:125-126]()

```mermaid
graph TD
    A["File System Search"] -->|lilconfig.search| B["packages/puppeteer/src/getConfiguration.ts:getConfiguration()"]
    B -->|Check package.json or rc files| C["Raw Config Object"]
    C --> D["Merge Environment Variables"]
    D --> E["Resolved Configuration"]

    subgraph "Code Entity Space"
        B
        D
    end

    subgraph "Natural Language Space"
        A
        C
        E
    end
```
*Diagram 1: Configuration Discovery Flow bridging natural language search places to `getConfiguration()`.*

Sources: [packages/puppeteer/src/getConfiguration.ts:110-128]()

---

## 2. The `Configuration` Type and Settings Structure

The schema of the configuration object is defined by the `Configuration` interface and its associated browser setting sub-interfaces [packages/puppeteer-core/src/common/Configuration.ts:26-201]().

| Property | Type | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `cacheDirectory` | `string` | `path.join(os.homedir(), '.cache', 'puppeteer')` [packages/puppeteer-core/src/common/Configuration.ts:32]() | Directory used for caching downloaded browsers. |
| `executablePath` | `string` | Auto-computed [packages/puppeteer-core/src/common/Configuration.ts:41]() | Specific browser binary path for `puppeteer.launch`. |
| `defaultBrowser` | `SupportedBrowser` | `chrome` [packages/puppeteer-core/src/common/Configuration.ts:49]() | Default target browser (`chrome` or `firefox`). |
| `temporaryDirectory` | `string` | `os.tmpdir()` [packages/puppeteer-core/src/common/Configuration.ts:57]() | Directory used for creating temporary files. |
| `skipDownload` | `boolean` | `undefined` | Disables automatic browser downloading during installation. |
| `logLevel` | `'silent' \| 'error' \| 'warn'` | `warn` [packages/puppeteer-core/src/common/Configuration.ts:71]() | Logging verbosity level. |
| `chrome` | `ChromeSettings` | `undefined` | Chrome-specific download and version settings. |
| `chrome-headless-shell` | `ChromeHeadlessShellSettings` | `undefined` | Headless-shell-specific download settings. |
| `firefox` | `FirefoxSettings` | `undefined` | Firefox-specific download settings. |

Sources: [packages/puppeteer-core/src/common/Configuration.ts:26-201](), [docs/api/puppeteer.configuration.md:14-243]()

---

## 3. Environment Variable Precedence

Environment variables take precedence over any configuration file settings [docs/guides/configuration.md:120-123](). The resolution logic in `getConfiguration()` and `getBrowserSetting()` maps specific environment variable patterns to configuration fields [packages/puppeteer/src/getConfiguration.ts:78-173]().

### Mapped Environment Variables
- **Browser Selection**: `PUPPETEER_BROWSER` overrides `defaultBrowser` [packages/puppeteer/src/getConfiguration.ts:136-138]().
- **Executable Path**: `PUPPETEER_EXECUTABLE_PATH` overrides `executablePath` [packages/puppeteer/src/getConfiguration.ts:140-141](). Setting an executable path automatically toggles `skipDownload` to `true` [packages/puppeteer/src/getConfiguration.ts:143-146]().
- **Cache Directory**: `PUPPETEER_CACHE_DIR` overrides `cacheDirectory` [packages/puppeteer/src/getConfiguration.ts:162-165]().
- **Temporary Directory**: `PUPPETEER_TMP_DIR` overrides `temporaryDirectory` [packages/puppeteer/src/getConfiguration.ts:167-168]().
- **Log Level**: `PUPPETEER_LOGLEVEL` overrides `logLevel` [packages/puppeteer/src/getConfiguration.ts:131-133]().
- **Global Skip Download**: `PUPPETEER_SKIP_DOWNLOAD` overrides `skipDownload` [packages/puppeteer/src/getConfiguration.ts:149-150]().
- **Browser-Specific Settings**: Variables matching `PUPPETEER_{BROWSER}_VERSION`, `PUPPETEER_{BROWSER}_DOWNLOAD_BASE_URL`, and `PUPPETEER_{BROWSER}_SKIP_DOWNLOAD` (or `PUPPETEER_SKIP_{BROWSER}_DOWNLOAD`) configure individual browser engines (`chrome`, `chrome_headless_shell`, `firefox`) [packages/puppeteer/src/getConfiguration.ts:78-106]().
- **Proxy Configuration**: `HTTPS_PROXY`, `HTTP_PROXY`, and `NO_PROXY` can be overridden via `npm_config_` equivalents during post-install or download phases [packages/puppeteer/src/node/install.ts:165-182]().

Sources: [packages/puppeteer/src/getConfiguration.ts:78-173](), [packages/puppeteer/src/node/install.ts:165-182](), [docs/guides/configuration.md:118-138]()

---

## 4. Cache Directory and Browser Download Integration

The configuration output directly feeds browser installation and execution tasks. Functions like `downloadBrowsers()` consume the resolved `cacheDirectory` and individual browser skip/version flags to execute installation jobs via `@puppeteer/browsers` [packages/puppeteer/src/node/install.ts:67-125](). Similarly, the package CLI initializes the `@puppeteer/browsers` `CLI` class using options extracted from `puppeteer.configuration()` [packages/puppeteer/src/node/cli.ts:16-46]().

```mermaid
graph TD
    A["packages/puppeteer/src/getConfiguration.ts:getConfiguration()"] -->|Returns Configuration| B["packages/puppeteer/src/node/install.ts:downloadBrowsers()"]
    A -->|Returns Configuration| C["packages/puppeteer/src/node/cli.ts:CLI"]
    B -->|Uses cacheDirectory & version| D["npm install / postinstall hook"]
    C -->|Instantiates with pinnedBrowsers| E["@puppeteer/browsers CLI runner"]

    subgraph "Code Entity Space"
        A
        B
        C
    end

    subgraph "Execution Space"
        D
        E
    end
```
*Diagram 2: Data flow from configuration resolution to browser installation and CLI execution.*

Sources: [packages/puppeteer/src/node/install.ts:67-125](), [packages/puppeteer/src/node/cli.ts:16-46]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ng-schematics/package.json](packages/ng-schematics/package.json)
- [packages/puppeteer-core/package.json](packages/puppeteer-core/package.json)
- [packages/puppeteer-core/src/revisions.ts](packages/puppeteer-core/src/revisions.ts)
- [packages/puppeteer/package.json](packages/puppeteer/package.json)
- [packages/testserver/package.json](packages/testserver/package.json)
- [test/CanaryTestExpectations.json](test/CanaryTestExpectations.json)
- [test/TestExpectations.json](test/TestExpectations.json)
- [test/installation/package.json](test/installation/package.json)
- [test/package.json](test/package.json)
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [versions.json](versions.json)

</details>



## Purpose and Scope

This document describes the monorepo build system used by Puppeteer, which orchestrates compilation, task dependencies, and bundling across multiple packages. The build system ensures correct execution order, incremental builds, and multi-format output generation.

This is a parent page. For detailed technical information, refer to the following child pages:
- [Wireit Task Orchestration](#5.1) — Covers Wireit configuration, task dependencies, Herebyfile tasks, and incremental builds.
- [Package Build Pipelines](#5.2) — Covers TypeScript compilation, API extraction, injected-script bundling, ES5 rollup builds, and type generation.

Sources: [package.json:1-214](), [packages/puppeteer-core/package.json:1-167]()

## Build Technologies Overview

Puppeteer's build architecture relies on a combination of workspace orchestration tools and standard compilers to manage a multi-package monorepo:

| Technology | Purpose | Used In |
|------------|---------|---------|
| **Wireit** | Task orchestration and incremental builds | Root and all packages [package.json:44-153](), [packages/puppeteer-core/package.json:47-136]() |
| **TypeScript** | Source compilation (`tsc -b`) | All packages [packages/puppeteer-core/package.json:81](), [packages/puppeteer/package.json:74]() |
| **API Extractor** | Type definition bundling (`api-extractor`) | `puppeteer`, `puppeteer-core` [packages/puppeteer-core/package.json:70,110](), [packages/puppeteer/package.json:64,89]() |
| **Rollup** | ES5 IIFE bundling for browsers | `puppeteer-core` [packages/puppeteer-core/package.json:97-108]() |
| **Hereby** | Build task runner for core tasks | `puppeteer-core` [packages/puppeteer-core/package.json:81-92]() |
| **npm Workspaces** | Monorepo package management | Root [package.json:206-213]() |

Sources: [package.json:1-214](), [packages/puppeteer-core/package.json:1-167]()

## Monorepo Build Orchestration

The root build orchestration relies on Wireit to link package-level scripts and ensure tasks execute in the correct dependency order. Cross-package dependencies (such as `puppeteer` depending on `puppeteer-core` and `@puppeteer/browsers`) are automatically resolved, enabling parallel execution where safe.

```mermaid
graph TB
    ROOT["npm run build"]
    BROWSERS_BUILD["@puppeteer/browsers:build"]
    CORE_BUILD["puppeteer-core:build"]
    PUPPETEER_BUILD["puppeteer:build"]
    TESTSERVER_BUILD["testserver:build"]
    TEST_BUILD["test:build"]
    INSTALL_BUILD["test/installation:build"]
    
    ROOT --> BROWSERS_BUILD
    ROOT --> CORE_BUILD
    ROOT --> PUPPETEER_BUILD
    ROOT --> TESTSERVER_BUILD
    ROOT --> TEST_BUILD
    ROOT --> INSTALL_BUILD
    
    CORE_BUILD --> BROWSERS_BUILD
    PUPPETEER_BUILD --> CORE_BUILD
    PUPPETEER_BUILD --> BROWSERS_BUILD
    TEST_BUILD --> PUPPETEER_BUILD
    TEST_BUILD --> TESTSERVER_BUILD
```

Sources: [package.json:46-64](), [packages/puppeteer/package.json:57-62](), [packages/puppeteer-core/package.json:63-69]()

For details on how Wireit coordinates these task graphs, handles incremental file tracking, and executes `Herebyfile` scripts, see [Wireit Task Orchestration](#5.1).

## Package Build Pipelines

Each package implements its own build pipeline tailored to its output requirements—ranging from simple TypeScript compilation for schematics and test servers to multi-stage pipelines involving API extraction, Rollup bundling, and script injection for `puppeteer-core`.

```mermaid
graph LR
    SRC["src/**/*.ts"] --> TSC["TypeScript Compilation"]
    TSC --> OUT_CJS["CommonJS and ESM Outputs"]
    TSC --> API_EXT["API Extractor"]
    API_EXT --> TYPES["lib/types.d.ts"]
    TYPES --> ROLLUP["Rollup Bundling"]
    ROLLUP --> ES5["ES5 IIFE Browser Bundle"]
```

Sources: [packages/puppeteer-core/package.json:63-123](), [packages/puppeteer/package.json:57-102]()

For details on individual package build pipelines, type generation, API extraction, and script bundling, see [Package Build Pipelines](#5.2).

---

# Page: Wireit Task Orchestration

# Wireit Task Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Herebyfile.mjs](Herebyfile.mjs)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/supported-browsers.md](docs/supported-browsers.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/browsers/CHANGELOG.md](packages/browsers/CHANGELOG.md)
- [packages/browsers/package.json](packages/browsers/package.json)
- [packages/browsers/src/CLI.ts](packages/browsers/src/CLI.ts)
- [packages/ng-schematics/CHANGELOG.md](packages/ng-schematics/CHANGELOG.md)
- [packages/ng-schematics/package.json](packages/ng-schematics/package.json)
- [packages/puppeteer-core/CHANGELOG.md](packages/puppeteer-core/CHANGELOG.md)
- [packages/puppeteer-core/Herebyfile.mjs](packages/puppeteer-core/Herebyfile.mjs)
- [packages/puppeteer-core/package.json](packages/puppeteer-core/package.json)
- [packages/puppeteer-core/src/revisions.ts](packages/puppeteer-core/src/revisions.ts)
- [packages/puppeteer-core/src/util/version.ts](packages/puppeteer-core/src/util/version.ts)
- [packages/puppeteer/CHANGELOG.md](packages/puppeteer/CHANGELOG.md)
- [packages/puppeteer/package.json](packages/puppeteer/package.json)
- [packages/testserver/package.json](packages/testserver/package.json)
- [test/CanaryTestExpectations.json](test/CanaryTestExpectations.json)
- [test/TestExpectations.json](test/TestExpectations.json)
- [test/installation/package.json](test/installation/package.json)
- [test/package.json](test/package.json)
- [tools/build_daily_comment.mjs](tools/build_daily_comment.mjs)
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/download_chrome_canary.mjs](tools/download_chrome_canary.mjs)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/get_deprecated_version_range.mjs](tools/get_deprecated_version_range.mjs)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [tools/update_browser_revision.mjs](tools/update_browser_revision.mjs)
- [versions.json](versions.json)

</details>



This document details the Wireit-based build system that orchestrates development tasks across the Puppeteer monorepo. Wireit is a dependency-aware task runner that enables parallel execution, incremental builds, and cross-package task coordination.

For information about the overall monorepo structure, see [Repository Structure](#1.2). For details about individual package build pipelines, see [Package Build Pipelines](#5.2).

## Overview

Wireit serves as the primary build orchestration tool, defined as a devDependency in `[package.json:195]`. The repository uses npm workspaces `[package.json:206-213]` combined with Wireit's dependency tracking to coordinate builds across workspace packages.

**Core Wireit Features Used**

The configuration leverages several key Wireit capabilities:

| Feature | Usage in Puppeteer | Example |
|---------|-------------------|---------|
| **Cross-package dependencies** | Tasks can depend on tasks in other workspaces using `./path:task` syntax | `"dependencies": ["./packages/puppeteer-core:build"]` `[package.json:49]()` |
| **Incremental builds** | `clean: "if-file-deleted"` enables skipping unchanged builds | `[packages/puppeteer-core/package.json:83]()` |
| **File tracking** | `files` and `output` arrays define task inputs/outputs for caching | `[packages/puppeteer-core/package.json:87-95]()` |
| **Parallel execution** | Independent tasks run concurrently; Wireit handles scheduling | Multiple test suites execute in parallel |
| **Command composition** | Tasks can depend on other tasks without running commands | `build` aggregates multiple sub-tasks `[package.json:44-56]()` |

**Root-Level Task Organization**

The monorepo's Wireit configuration in `[package.json:44-153]` defines top-level tasks that orchestrate cross-package builds. The `wireit` object contains task definitions keyed by script name, with each task specifying its dependencies, command, files, and outputs.

Sources: `[package.json:44-153]()`

## Dependency Graph and Execution Flow

Wireit builds a directed acyclic graph (DAG) of task dependencies and executes tasks in topological order. Cross-package dependencies use the `./workspace:task` syntax to reference tasks in other workspace packages.

### Root Build Task Dependencies

The root `build` task `[package.json:44-56]` aggregates all package and tool builds:

Title: "Root Build Task Orchestration Graph"
```mermaid
graph TD
    build["build"]
    
    browsersBuild["./packages/browsers:build"]
    ngSchematicsBuild["./packages/ng-schematics:build"]
    puppeteerCoreBuild["./packages/puppeteer-core:build"]
    puppeteerBuild["./packages/puppeteer:build"]
    testserverBuild["./packages/testserver:build"]
    testBuild["./test:build"]
    testInstallBuild["./test/installation:build"]
    buildTools["build:tools"]
    
    docgenBuild["./tools/docgen:build"]
    mochaRunnerBuild["./tools/mocha-runner:build"]
    eslintBuild["./tools/eslint:build"]
    
    build --> browsersBuild
    build --> ngSchematicsBuild
    build --> puppeteerCoreBuild
    build --> puppeteerBuild
    build --> testserverBuild
    build --> testBuild
    build --> testInstallBuild
    build --> buildTools
    
    buildTools --> docgenBuild
    buildTools --> mochaRunnerBuild
    buildTools --> eslintBuild
    buildTools --> testserverBuild
```

The `build` task has no `command` property—it's a pure aggregator that ensures all dependencies complete. Wireit executes the dependency graph in parallel where possible, respecting inter-package dependencies.

Sources: `[package.json:44-64]()`, `[packages/puppeteer-core/package.json:63-69]()`

### Package Build Dependency Chain

The following diagram maps natural language workspace concepts directly to code entities (`package.json` task identifiers):

Title: "Package Task Dependency Mapping"
```mermaid
graph TD
    CoreBuild["packages/puppeteer-core:build"] --> CoreTsc["packages/puppeteer-core:build:tsc"]
    CoreBuild --> CoreTypes["packages/puppeteer-core:build:types"]
    CoreBuild --> CoreEs5["packages/puppeteer-core:build:es5"]
    
    CoreTypes --> CoreTsc
    CoreEs5 --> CoreTsc
    CoreEs5 --> CoreTypes
    
    CoreTsc --> BrowsersBuild["packages/browsers:build"]
    
    PuppeteerBuild["packages/puppeteer:build"] --> PuppeteerTsc["packages/puppeteer:build:tsc"]
    PuppeteerBuild --> PuppeteerTypes["packages/puppeteer:build:types"]
    
    PuppeteerTsc --> CoreBuild
    PuppeteerTsc --> BrowsersBuild
    PuppeteerTypes --> PuppeteerTsc
```

Key dependency examples:
- `puppeteer:build:tsc` depends on both `puppeteer-core:build` and `browsers:build` `[packages/puppeteer/package.json:77-80]()`
- `puppeteer-core:build:types` depends on `build:tsc` to ensure compiled `.d.ts` files exist `[packages/puppeteer-core/package.json:110-123]()`
- `browsers:build` compiles TypeScript using `tsc -b` and adjusts executable permissions `[packages/browsers/package.json:17-27]()`

Sources: `[packages/puppeteer-core/package.json:63-123]`, `[packages/puppeteer/package.json:57-102]`, `[packages/browsers/package.json:17-27]()`

## Test Suite Orchestration

The test system uses Wireit to manage multiple test configurations that run against different browsers and protocols. Test tasks use the custom `mocha-runner` tool `[tools/mocha-runner/package.json:6]()` instead of vanilla Mocha.

### Test Task Hierarchy

The root `test` task `[package.json:139-146]` executes `node ./tools/mocha-runner/bin/mocha-runner.js` and depends on build completion:

Title: "Test Suite Execution Flow"
```mermaid
graph TD
    test["test"]
    testChrome["test:chrome"]
    testFirefox["test:firefox"]
    
    chromeBidi["test:chrome:bidi"]
    chromeBidiOnly["test:chrome:bidi-only"]
    chromeHeadful["test:chrome:headful"]
    chromeHeadless["test:chrome:headless"]
    chromeShell["test:chrome:shell"]
    chromePipe["test:chrome:pipe"]
    
    firefoxHeadful["test:firefox:headful"]
    firefoxHeadless["test:firefox:headless"]
    
    buildTools["build:tools"]
    testBuild["./test:build"]
    mochaRunnerBuild["./tools/mocha-runner:build"]
    
    testChrome --> chromeBidi
    testChrome --> chromeHeadful
    testChrome --> chromeHeadless
    testChrome --> chromeShell
    testChrome --> chromePipe
    
    testFirefox --> firefoxHeadful
    testFirefox --> firefoxHeadless
    
    test --> buildTools
    test --> testBuild
    test --> mochaRunnerBuild
```

Each test variant task (e.g., `test:chrome:bidi`) runs `npm test` with a `--test-suite` argument `[package.json:109-126]`. The `test-types` task `[package.json:147-152]` runs `tsd` to validate TypeScript declaration files and depends on `./packages/puppeteer:build`.

Sources: `[package.json:100-152]()`

## Documentation Generation Pipeline

Documentation generation uses a two-phase process: API extraction via `api-extractor` `[packages/puppeteer-core/package.json:70-80]`, followed by custom documentation generation via the `docgen` tool `[tools/docgen/package.json:10-24]()`.

### Documentation Task Dependencies

Title: "Documentation Task Dependency Graph"
```mermaid
graph TD
    docs["docs"]
    
    browsersDocs["./packages/browsers:build:docs"]
    puppeteerDocs["./packages/puppeteer:build:docs"]
    coreDocs["./packages/puppeteer-core:build:docs"]
    
    docgenBuild["./tools/docgen:build"]
    
    docs --> browsersDocs
    docs --> puppeteerDocs
    docs --> coreDocs
    docs --> docgenBuild
    
    browsersDocs --> browsersBuild["./packages/browsers:build"]
    puppeteerDocs --> puppeteerTsc["./packages/puppeteer:build:tsc"]
    coreDocs --> coreTsc["./packages/puppeteer-core:build:tsc"]
```

The `docs` task `[package.json:65-73]` runs `hereby docs`, which depends on each package's `build:docs` task completing.

Sources: `[package.json:65-73]`, `[packages/puppeteer-core/package.json:70-80]`, `[packages/browsers/package.json:28-38]`, `[tools/docgen/package.json:10-24]()`

## Linting and Formatting Tasks

Code quality tasks are organized as aggregators with no commands of their own. The `lint` and `format` tasks combine multiple quality checks.

### Lint Task Structure

Title: "Lint and Format Task Orchestration"
```mermaid
graph TD
    lint["lint"]
    lintEslint["lint:eslint"]
    lintPrettier["lint:prettier"]
    lintExpectations["lint:expectations"]
    
    format["format"]
    formatEslint["format:eslint"]
    formatPrettier["format:prettier"]
    formatExpectations["format:expectations"]
    
    buildTools["build:tools"]
    
    lint --> lintEslint
    lint --> lintPrettier
    lint --> lintExpectations
    
    format --> formatEslint
    format --> formatPrettier
    format --> formatExpectations
    
    lintEslint --> buildTools
    formatEslint --> buildTools
```

The `lint` task `[package.json:74-80]` aggregates three linting operations:
- **lint:eslint** `[package.json:81-86]`: Runs `eslint --cache .` and depends on `build:tools`
- **lint:prettier**: Executes via `prettier --check --cache .` `[package.json:22]()`
- **lint:expectations**: Validates test expectations file sorting via `node tools/sort-test-expectations.mjs --lint` `[package.json:23]()`

Similarly, `format` `[package.json:87-93]` runs the fixing counterparts.

### Development Tool Builds

The `build:tools` task `[package.json:57-64]` compiles development tools:

| Tool | Package | Build Command | Purpose |
|------|---------|---------------|---------|
| **docgen** | `[tools/docgen]` | `tsc -b` `[tools/docgen/package.json:15]()` | Generates API documentation from extracted types |
| **mocha-runner** | `[tools/mocha-runner]` | custom test runner | Custom test runner with Puppeteer-specific features |
| **eslint** | `[tools/eslint]` | custom rules | Custom ESLint plugin with Puppeteer-specific rules |

Sources: `[package.json:57-99]`, `[tools/docgen/package.json:10-24]()`

## File and Output Management

Wireit configurations specify input files and output directories to enable incremental builds and proper caching. Each task defines its dependencies, input files, and expected outputs.

**Build Caching Strategy**

Key file patterns used across the monorepo:
- **Source files**: `src/**`, `{src,third_party}/**` for compilation tasks
- **Configuration files**: `tsconfig.json`, `api-extractor.json` for build configuration
- **Output directories**: `lib/**`, `build/**` for compiled artifacts
- **Clean policies**: `clean: "if-file-deleted"` for most build tasks to enable incremental builds `[packages/puppeteer-core/package.json:83]`, `[packages/puppeteer/package.json:76]`, `[packages/browsers/package.json:23]()`

Sources: `[packages/puppeteer-core/package.json:79-96]`, `[packages/puppeteer/package.json:74-88]`, `[packages/browsers/package.json:17-27]()`

---

# Page: Package Build Pipelines

# Package Build Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/browsers-api/browsers.resolvedefaultuserdatadir.md](docs/browsers-api/browsers.resolvedefaultuserdatadir.md)
- [packages/browsers/api-extractor.docs.json](packages/browsers/api-extractor.docs.json)
- [packages/browsers/api-extractor.json](packages/browsers/api-extractor.json)
- [packages/browsers/test/src/tsconfig.json](packages/browsers/test/src/tsconfig.json)
- [packages/browsers/tsconfig.json](packages/browsers/tsconfig.json)
- [packages/ng-schematics/tsconfig.json](packages/ng-schematics/tsconfig.json)
- [packages/puppeteer-core/api-extractor.docs.json](packages/puppeteer-core/api-extractor.docs.json)
- [packages/puppeteer-core/api-extractor.json](packages/puppeteer-core/api-extractor.json)
- [packages/puppeteer-core/rollup.config.mjs](packages/puppeteer-core/rollup.config.mjs)
- [packages/puppeteer-core/tsconfig.json](packages/puppeteer-core/tsconfig.json)
- [packages/puppeteer/api-extractor.docs.json](packages/puppeteer/api-extractor.docs.json)
- [packages/puppeteer/api-extractor.json](packages/puppeteer/api-extractor.json)
- [packages/puppeteer/src/puppeteer.docs.ts](packages/puppeteer/src/puppeteer.docs.ts)
- [packages/puppeteer/tsconfig.json](packages/puppeteer/tsconfig.json)
- [packages/testserver/tsconfig.json](packages/testserver/tsconfig.json)
- [test-d/puppeteer-core.test-d.ts](test-d/puppeteer-core.test-d.ts)
- [test/assets/frames/frame.html](test/assets/frames/frame.html)
- [test/assets/frames/nested-frames.html](test/assets/frames/nested-frames.html)
- [test/assets/frames/two-frames.html](test/assets/frames/two-frames.html)
- [test/assets/grid.html](test/assets/grid.html)
- [test/assets/input/keyboard.html](test/assets/input/keyboard.html)
- [test/assets/title.html](test/assets/title.html)
- [test/assets/wrappedlink.html](test/assets/wrappedlink.html)
- [test/installation/tsconfig.json](test/installation/tsconfig.json)
- [test/tsconfig.json](test/tsconfig.json)
- [tools/mocha-runner/tsconfig.json](tools/mocha-runner/tsconfig.json)
- [tools/patch.mjs](tools/patch.mjs)
- [tools/sort-test-expectations.mjs](tools/sort-test-expectations.mjs)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This page documents the build pipelines for each package in the Puppeteer monorepo (`https://github.com/puppeteer/puppeteer`). It covers TypeScript compilation, API extraction for type definitions, injected-script bundling, ES5 rollup builds for browser compatibility, and various post-processing steps. For information about how these build tasks are orchestrated across packages using Wireit, see `Wireit Task Orchestration` [tsconfig.base.json:1-38]().

## Overview

Each package in the monorepo has a multi-stage build pipeline that transforms TypeScript source code into distributable JavaScript with type definitions. The pipelines vary by package type but generally include:

- **TypeScript Compilation**: Dual ESM/CJS output generation using `tsc` or `hereby` [tsconfig.base.json:1-38]()
- **API Extraction**: Type definition rollup via `@microsoft/api-extractor` [packages/puppeteer-core/api-extractor.json:1-47]()
- **Post-processing**: Package.json generation, executable permissions, file copying
- **Special Cases**: ES5 IIFE bundling for browser compatibility via Rollup and Babel [packages/puppeteer-core/rollup.config.mjs:1-58](), schema file copying for Angular schematics [packages/ng-schematics/tsconfig.json:1-16]()

## Build Pipeline Stages

```mermaid
graph TB
    subgraph "Source Code"
        TS["TypeScript Source<br/>(src/*)"]
        TSCONFIG["tsconfig.base.json"]
    end
    
    subgraph "Stage 1: TypeScript Compilation"
        TSC["tsc -b<br/>or<br/>hereby build"]
        ESM_OUT["lib/esm/**/*.js<br/>lib/esm/**/*.d.ts"]
        CJS_OUT["lib/cjs/**/*.js<br/>lib/cjs/**/*.d.ts"]
    end
    
    subgraph "Stage 2: API Extraction"
        API_EXTRACTOR["@microsoft/api-extractor"]
        TYPES_DTS["lib/types.d.ts"]
        DOCS_API["docs/*.api.json"]
    end
    
    subgraph "Stage 3: Post-Processing"
        PKG_GEN["generate:package-json"]
        ESM_PKG["lib/esm/package.json"]
        CHMOD["chmod 755"]
        EXECUTABLES["CLI binaries"]
    end
    
    subgraph "Stage 4: Special Builds"
        ROLLUP["rollup -c"]
        ES5_BUNDLE["lib/es5-iife/<br/>puppeteer-core-browser.js"]
        SCHEMA_COPY["copySchemaFiles.mjs"]
    end
    
    TS --> TSC
    TSCONFIG --> TSC
    TSC --> ESM_OUT
    TSC --> CJS_OUT
    
    ESM_OUT --> API_EXTRACTOR
    API_EXTRACTOR --> TYPES_DTS
    API_EXTRACTOR --> DOCS_API
    
    ESM_OUT --> PKG_GEN
    PKG_GEN --> ESM_PKG
    
    CJS_OUT --> CHMOD
    ESM_OUT --> CHMOD
    CHMOD --> EXECUTABLES
    
    ESM_OUT --> ROLLUP
    TYPES_DTS --> ROLLUP
    ROLLUP --> ES5_BUNDLE
    
    TS --> SCHEMA_COPY
```

**Sources**: [tsconfig.base.json:1-38](), [packages/puppeteer-core/api-extractor.json:1-47](), [packages/puppeteer-core/rollup.config.mjs:1-58]()

## TypeScript Compilation Stage

All packages compile TypeScript source to JavaScript using either the TypeScript compiler (`tsc`) or the `hereby` build tool, adhering to shared base options defined in `tsconfig.base.json` [tsconfig.base.json:1-38]().

### Dual Output Format

Most packages generate both ESM and CJS outputs for compatibility:

| Output Format | Directory | Target Consumers |
|---------------|-----------|------------------|
| ESM (ECMAScript Modules) | `lib/esm/**` | Modern Node.js, bundlers |
| CJS (CommonJS) | `lib/cjs/**` | Legacy Node.js, `require()` |

### Compilation Commands

```mermaid
graph LR
    subgraph "puppeteer-core"
        HEREBY["hereby build"]
        HEREBY_OUT["lib/cjs/**<br/>lib/esm/**"]
    end
    
    subgraph "puppeteer"
        TSC1["tsc -b"]
        TSC1_OUT["lib/cjs/**<br/>lib/esm/**"]
    end
    
    subgraph "browsers"
        TSC2["tsc -b"]
        TSC2_OUT["lib/cjs/**<br/>lib/esm/**"]
    end
    
    subgraph "ng-schematics"
        TSC3["tsc -b"]
        TSC3_OUT["lib/**"]
    end
    
    HEREBY --> HEREBY_OUT
    TSC1 --> TSC1_OUT
    TSC2 --> TSC2_OUT
    TSC3 --> TSC3_OUT
```

**Sources**: [packages/puppeteer-core/rollup.config.mjs:1-58](), [packages/ng-schematics/tsconfig.json:1-16](), [packages/browsers/tsconfig.json:1-9]()

## API Extraction Stage

API Extractor (`@microsoft/api-extractor`) processes TypeScript declarations to generate rolled-up type definitions (`lib/types.d.ts`) [packages/puppeteer-core/api-extractor.json:1-47]().

```mermaid
graph TB
    subgraph "Input"
        ESM_TYPES["lib/esm/puppeteer/types.d.ts"]
        API_CONFIG["packages/puppeteer-core/api-extractor.json"]
    end
    
    subgraph "API Extractor Processing"
        EXTRACTOR["@microsoft/api-extractor"]
        ANALYSIS["Analyze @public exports<br/>Resolve type references<br/>Bundle declarations"]
    end
    
    subgraph "Output"
        TYPES_DTS["lib/types.d.ts"]
        ESLINT_FIX["eslint --fix lib/types.d.ts"]
    end
    
    ESM_TYPES --> EXTRACTOR
    API_CONFIG --> EXTRACTOR
    EXTRACTOR --> ANALYSIS
    ANALYSIS --> TYPES_DTS
    TYPES_DTS --> ESLINT_FIX
```

**Sources**: [packages/puppeteer-core/api-extractor.json:1-47]()

### API Extractor Configuration

The extraction process relies on configuration templates such as `packages/puppeteer-core/api-extractor.json` which specifies the main entry point file path (`lib/puppeteer/puppeteer-core.d.ts`) and alpha/untrimmed rollup targets [packages/puppeteer-core/api-extractor.json:1-47]().

## ES5 Bundling and Rollup (`puppeteer-core`)

The `puppeteer-core` package includes an additional Rollup pipeline to create a browser-compatible ES5 IIFE bundle (`lib/es5-iife/puppeteer-core-browser.js`) [packages/puppeteer-core/rollup.config.mjs:1-58]().

```mermaid
graph TB
    subgraph "Input"
        ESM_SRC["lib/puppeteer/puppeteer-core-browser.js"]
        ROLLUP_CONFIG["packages/puppeteer-core/rollup.config.mjs"]
    end
    
    subgraph "Rollup Bundling"
        ROLLUP["rollup -c"]
        RESOLVE["@rollup/plugin-node-resolve"]
        BABEL["@rollup/plugin-babel<br/>Transform to ES5"]
    end
    
    subgraph "Output"
        ES5_BUNDLE["lib/es5-iife/<br/>puppeteer-core-browser.js"]
    end
    
    ESM_SRC --> ROLLUP
    ROLLUP_CONFIG --> ROLLUP
    ROLLUP --> RESOLVE
    RESOLVE --> BABEL
    BABEL --> ES5_BUNDLE
```

**Sources**: [packages/puppeteer-core/rollup.config.mjs:1-58]()

### Rollup Configuration Details

As defined in `packages/puppeteer-core/rollup.config.mjs`, the rollup input points to `lib/puppeteer/puppeteer-core-browser.js` and outputs an IIFE bundle named `Puppeteer` [packages/puppeteer-core/rollup.config.mjs:13-19](). It preserves specific connectors and transports while externalizing node modules and browser dependencies, and applies Babel transforms for private methods, static blocks, and dynamic imports [packages/puppeteer-core/rollup.config.mjs:20-57]().

## Package-Specific Build Configurations

- **`puppeteer-core`**: Compiles source via `hereby`, runs API Extractor, and executes Rollup with Babel for ES5 compatibility [packages/puppeteer-core/rollup.config.mjs:1-58](), [packages/puppeteer-core/api-extractor.json:1-47]().
- **`@puppeteer/browsers`**: Built using `tsc -b` with root configuration extensions from `tsconfig.base.json` [packages/browsers/tsconfig.json:1-9]().
- **`@puppeteer/ng-schematics`**: Built with `tsc -b` targeting `lib/` and excluding schema template files during initial compilation [packages/ng-schematics/tsconfig.json:1-16]().

**Sources**: [tsconfig.base.json:1-38](), [packages/puppeteer-core/rollup.config.mjs:1-58](), [packages/puppeteer-core/api-extractor.json:1-47](), [packages/browsers/tsconfig.json:1-9](), [packages/ng-schematics/tsconfig.json:1-16]()

---

# Page: Testing Infrastructure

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

# Page: Test Expectations System

# Test Expectations System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.template.json](.vscode/launch.template.json)
- [docs/browsers-api/browsers.resolvedefaultuserdatadir.md](docs/browsers-api/browsers.resolvedefaultuserdatadir.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ng-schematics/package.json](packages/ng-schematics/package.json)
- [packages/puppeteer-core/package.json](packages/puppeteer-core/package.json)
- [packages/puppeteer-core/rollup.config.mjs](packages/puppeteer-core/rollup.config.mjs)
- [packages/puppeteer-core/src/revisions.ts](packages/puppeteer-core/src/revisions.ts)
- [packages/puppeteer/package.json](packages/puppeteer/package.json)
- [packages/testserver/package.json](packages/testserver/package.json)
- [test/CanaryTestExpectations.json](test/CanaryTestExpectations.json)
- [test/TestExpectations.json](test/TestExpectations.json)
- [test/TestSuites.json](test/TestSuites.json)
- [test/assets/frames/frame.html](test/assets/frames/frame.html)
- [test/assets/frames/nested-frames.html](test/assets/frames/nested-frames.html)
- [test/assets/frames/two-frames.html](test/assets/frames/two-frames.html)
- [test/assets/grid.html](test/assets/grid.html)
- [test/assets/input/keyboard.html](test/assets/input/keyboard.html)
- [test/assets/title.html](test/assets/title.html)
- [test/assets/wrappedlink.html](test/assets/wrappedlink.html)
- [test/installation/package.json](test/installation/package.json)
- [test/package.json](test/package.json)
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [tools/patch.mjs](tools/patch.mjs)
- [tools/sort-test-expectations.mjs](tools/sort-test-expectations.mjs)
- [versions.json](versions.json)

</details>



The Test Expectations System is a declarative mechanism for documenting known test outcomes across Puppeteer's complex testing matrix. It allows the test suite to differentiate between expected failures (known issues, platform limitations, protocol incompatibilities) and unexpected failures (actual regressions), enabling continuous testing across 30+ configurations without blocking CI on known issues.

For information about the test execution framework itself, see [Test Framework and Utilities](#6.2). For information about CI workflows that consume these expectations, see [Main CI Workflow](#7.1) and [Daily and Canary Testing](#7.3).

## Overview

Puppeteer must support multiple browsers (Chrome, Firefox), multiple protocols (CDP, WebDriver BiDi), multiple Chrome modes (headless, headful, headless-shell, pipe), and multiple platforms (macOS, Linux, Windows). This creates a test matrix with over 30 distinct configurations. The Test Expectations System provides a single source of truth for documenting which tests fail, pass, or should be skipped in specific configurations.

The system is implemented through two JSON files:
- `test/TestExpectations.json` - The main expectations file containing test expectations entries [test/TestExpectations.json:1-2143]()
- `test/CanaryTestExpectations.json` - Temporary expectations for pre-release browsers that get merged into the main file [test/CanaryTestExpectations.json:1-54]()

Sources: `[test/TestExpectations.json:1-2143]()`, `[test/CanaryTestExpectations.json:1-54]()`

## Test Expectation Entry Structure

Each test expectation is a JSON object with five fields that define when and how a test should behave:

```mermaid
graph LR
    Entry["Test Expectation Entry"]
    Entry --> testIdPattern[""testIdPattern (string)""]
    Entry --> platforms[""platforms (array)""]
    Entry --> parameters[""parameters (array)""]
    Entry --> expectations[""expectations (array)""]
    Entry --> comment[""comment (string)""]
    
    testIdPattern --> PatternEx["""[bfcache.test] *"""]
    platforms --> PlatformEx["""['darwin', 'linux', 'win32']"""]
    parameters --> ParamEx["""['firefox'], ['webDriverBiDi']"""]
    expectations --> ExpectEx["""['FAIL'], ['SKIP'], ['PASS']"""]
    comment --> CommentEx["""'Chrome-only feature'"""]
```

**Field Descriptions:**

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `testIdPattern` | string | Glob pattern matching test IDs | `"[bfcache.test] *"` matches all tests in bfcache.test |
| `platforms` | string[] | Platforms where expectation applies | `["darwin", "linux", "win32"]` |
| `parameters` | string[] | Test parameters/configurations | `["firefox", "webDriverBiDi"]` |
| `expectations` | string[] | Expected test outcomes | `["FAIL"]`, `["SKIP"]`, `["PASS"]` |
| `comment` | string | Human-readable explanation with issue links | `"Chrome-only feature blocked on https://..."` |

Sources: `[test/TestExpectations.json:1-50]()`

## Configuration Matrix Dimensions and Code Entity Space

The test expectations system operates across three primary dimensions that define the testing matrix. The following diagram maps the natural language configuration dimensions to the underlying file and runner code entities:

```mermaid
graph TB
    subgraph "Platform Dimension"
        P1[""darwin"""]
        P2[""linux"""]
        P3[""win32"""]
    end
    
    subgraph "Parameter Dimension"
        B1[""chrome"""]
        B2[""firefox"""]
        B3[""webDriverBiDi"""]
        B4[""chrome-headless-shell"""]
    end
    
    subgraph "Code Entity Space"
        TE[""test/TestExpectations.json""]
        CE[""test/CanaryTestExpectations.json""]
        MR[""tools/mocha-runner/bin/mocha-runner.js""]
    end
    
    P1 --> MR
    P2 --> MR
    P3 --> MR
    B1 --> MR
    B2 --> MR
    B3 --> MR
    B4 --> MR
    
    TE --> MR
    CE --> MR
    
    MR --> Result[""Expected Outcome: PASS, FAIL, SKIP""]
```

### Platform Values

- **`darwin`** - macOS systems [test/TestExpectations.json:4]()
- **`linux`** - Linux systems [test/TestExpectations.json:4]()
- **`win32`** - Windows systems [test/TestExpectations.json:4]()

### Parameter Values

Parameters define the browser, protocol, and execution mode:

| Parameter | Description | Use Case |
|-----------|-------------|----------|
| `firefox` | Firefox browser via WebDriver BiDi [test/TestExpectations.json:5]() | Cross-browser compatibility |
| `chrome` | Chrome browser via CDP [test/CanaryTestExpectations.json:5]() | Primary Chrome support |
| `webDriverBiDi` | Chrome using WebDriver BiDi protocol [test/TestExpectations.json:12-13]() | Protocol compatibility |
| `cdp` | Chrome DevTools Protocol explicitly [test/CanaryTestExpectations.json:12]() | CDP-specific features |
| `chrome-headless-shell` | Chrome's minimal headless mode [test/TestExpectations.json:19-21]() | Lightweight automation |
| `headless` | Headless browser mode [test/TestExpectations.json:103-105]() | CI environments |
| `headful` | Browser with UI [test/CanaryTestExpectations.json:19]() | Desktop automation |
| `pipe` | Communication via stdio pipes [test/TestExpectations.json:124-126]() | Isolated environments |

Sources: `[test/TestExpectations.json:4-27]`, `[test/CanaryTestExpectations.json:1-20]()`

## Expectation Values

The system supports three expectation values that define the intended test outcome:

```mermaid
graph LR
    Test[""Test Execution""]
    
    Test --> PASS[""PASS (Expected to pass)""]
    Test --> FAIL[""FAIL (Expected to fail, non-blocking)""]
    Test --> SKIP[""SKIP (Test not executed)""]
    
    PASS --> PassDesc["""CI: Success (overrides broad rules)"""]
    FAIL --> FailDesc["""CI: Success (known bug/limitation)"""]
    SKIP --> SkipDesc["""CI: Success (omitted from run)"""]
```

### PASS
Explicitly marks a test as expected to pass. Primarily used to override broader patterns. For example, if a broad spec pattern is marked `FAIL`, a specific test can be marked `PASS` to narrow the expectation.

### FAIL
The test is known to fail in this configuration. The test runs and is allowed to fail without blocking CI. This is used for known browser limitations, protocol incompatibilities, or unimplemented features [test/TestExpectations.json:28-36]().

### SKIP  
The test should not be executed at all in this configuration. Used when the test would hang, or when the feature is entirely absent in the target environment [test/TestExpectations.json:59-64]().

Sources: `[test/TestExpectations.json:1-50]()`

## Canary Test Expectations and Merge Tool Architecture

The canary expectations system handles pre-release browser behavior and merges into the main test suite configurations:

```mermaid
graph TB
    subgraph "Canary Inputs"
        CanaryFile[""test/CanaryTestExpectations.json""]
        MainFile[""test/TestExpectations.json""]
    end
    
    subgraph "Merge Implementation"
        Tool[""tools/merge-canary-test-expectations.mjs""]
    end
    
    subgraph "Execution Pipeline"
        Runner[""tools/mocha-runner/bin/mocha-runner.js""]
        CI["".github/workflows/ci.yml""]
    end
    
    CanaryFile --> Tool
    MainFile --> Tool
    Tool --> MainFile
    MainFile --> Runner
    Runner --> CI
```

**Workflow:**
1. **Daily Testing** - Tests run against canary/nightly browser builds.
2. **Document in Canary** - Known canary issues are tracked in `test/CanaryTestExpectations.json` [test/CanaryTestExpectations.json:1-54]().
3. **Merge Expectations** - The script `tools/merge-canary-test-expectations.mjs` combines canary exceptions into `test/TestExpectations.json`.

Sources: `[test/CanaryTestExpectations.json:1-54]()`, `[tools/merge-canary-test-expectations.mjs:1-20]()`

## Managing Test Expectations

When adding or removing test expectations, developers must target the narrowest `testIdPattern` possible and provide a valid issue link (Chromium bug, Mozilla bug, or GitHub issue) inside the `comment` field [test/TestExpectations.json:7]() to ensure transparency and eventual cleanup.

Sources: `[test/TestExpectations.json:1-50]()`

---

# Page: Test Framework and Utilities

# Test Framework and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.elementfor.md](docs/api/puppeteer.elementfor.md)
- [docs/api/puppeteer.nodefor.md](docs/api/puppeteer.nodefor.md)
- [packages/puppeteer-core/src/bidi/Connection.test.ts](packages/puppeteer-core/src/bidi/Connection.test.ts)
- [packages/puppeteer-core/src/cdp/Browser.test.ts](packages/puppeteer-core/src/cdp/Browser.test.ts)
- [packages/puppeteer-core/src/common/types.ts](packages/puppeteer-core/src/common/types.ts)
- [packages/puppeteer-core/src/node/ChromeLauncher.test.ts](packages/puppeteer-core/src/node/ChromeLauncher.test.ts)
- [packages/puppeteer-core/src/node/ChromeLauncher.ts](packages/puppeteer-core/src/node/ChromeLauncher.ts)
- [packages/puppeteer-core/src/node/FirefoxLauncher.ts](packages/puppeteer-core/src/node/FirefoxLauncher.ts)
- [packages/testserver/src/index.ts](packages/testserver/src/index.ts)
- [test-d/CommonEventEmitter.test-d.ts](test-d/CommonEventEmitter.test-d.ts)
- [test-d/ElementHandle.test-d.ts](test-d/ElementHandle.test-d.ts)
- [test-d/JSHandle.test-d.ts](test-d/JSHandle.test-d.ts)
- [test-d/NodeFor.test-d.ts](test-d/NodeFor.test-d.ts)
- [test-d/puppeteer.test-d.ts](test-d/puppeteer.test-d.ts)
- [test/installation/src/util.ts](test/installation/src/util.ts)
- [test/src/golden-utils.ts](test/src/golden-utils.ts)
- [test/src/mocha-utils.ts](test/src/mocha-utils.ts)
- [test/src/utils.ts](test/src/utils.ts)
- [tools/mocha-runner/src/interface.ts](tools/mocha-runner/src/interface.ts)
- [tools/mocha-runner/src/mocha-runner.ts](tools/mocha-runner/src/mocha-runner.ts)
- [tools/mocha-runner/src/reporter.ts](tools/mocha-runner/src/reporter.ts)
- [tools/mocha-runner/src/test.ts](tools/mocha-runner/src/test.ts)
- [tools/mocha-runner/src/utils.ts](tools/mocha-runner/src/utils.ts)

</details>



## Purpose and Scope

This document covers the test framework architecture, test fixtures, browser launch utilities, and test organization patterns used in the Puppeteer test suite. For information about test expectations and how the test matrix handles known failures across different configurations, see [Main CI Workflow](#7.1).

## Overview

The Puppeteer test suite uses Mocha as the test runner with custom utilities to manage browser instances, test servers, and test state across 2000+ tests. The framework provides fixtures for browser lifecycle management, server setup, and state isolation between tests.

Sources: [test/src/mocha-utils.ts:1-634]()

---

## Test Utilities Architecture

```mermaid
graph TB
    subgraph "Test File"
        TEST_SPEC["test/src/*.spec.ts<br/>Individual test suites"]
        DESCRIBE["describe() blocks"]
        IT["it() test cases"]
    end
    
    subgraph "Mocha Utilities (mocha-utils.ts)"
        GET_STATE["getTestState()<br/>Access test state"]
        LAUNCH["launch()<br/>Launch browser instance"]
        SETUP_BROWSER["setupTestBrowserHooks()<br/>Shared browser hooks"]
        SETUP_SEPARATE["setupSeparateTestBrowserHooks()<br/>Isolated browser hooks"]
        MOCHA_HOOKS["mochaHooks<br/>Root-level setup/teardown"]
    end
    
    subgraph "Test State"
        STATE["PuppeteerTestState"]
        BROWSER["Browser instance"]
        CONTEXT["BrowserContext"]
        PAGE["Page"]
        SERVERS["TestServer<br/>HTTP/HTTPS servers"]
        CONFIG["defaultBrowserOptions<br/>Launch configuration"]
    end
    
    subgraph "Test Infrastructure"
        TESTSERVER["@pptr/testserver<br/>HTTP/HTTPS test servers"]
        EXPECT["expect<br/>Assertion library"]
        GOLDEN["Golden image comparison<br/>extendExpectWithToBeGolden()"]
    end
    
    TEST_SPEC --> DESCRIBE
    DESCRIBE --> IT
    IT --> GET_STATE
    IT --> LAUNCH
    DESCRIBE --> SETUP_BROWSER
    DESCRIBE --> SETUP_SEPARATE
    
    GET_STATE --> STATE
    LAUNCH --> STATE
    SETUP_BROWSER --> MOCHA_HOOKS
    SETUP_SEPARATE --> MOCHA_HOOKS
    
    STATE --> BROWSER
    STATE --> CONTEXT
    STATE --> PAGE
    STATE --> SERVERS
    STATE --> CONFIG
    
    MOCHA_HOOKS --> TESTSERVER
    MOCHA_HOOKS --> SERVERS
    
    IT --> EXPECT
    IT --> GOLDEN
```

Sources: [test/src/mocha-utils.ts:1-634](), [test/src/utils.ts:1-48]()

---

## Test State Management

### PuppeteerTestState Interface

The `PuppeteerTestState` interface provides access to all test resources:

```mermaid
graph LR
    subgraph "PuppeteerTestState"
        BROWSER["browser: Browser"]
        CONTEXT["context: BrowserContext"]
        PAGE["page: Page"]
        PUPPETEER["puppeteer: PuppeteerNode"]
        SERVER["server: TestServer"]
        HTTPS["httpsServer: TestServer"]
        OPTIONS["defaultBrowserOptions"]
        FLAGS["isFirefox, isChrome<br/>isHeadless, headless"]
    end
    
    BROWSER --> CONTEXT
    CONTEXT --> PAGE
```

Sources: [test/src/mocha-utils.ts:1-634]()

### getTestState Function

The `getTestState()` function retrieves the current test state, with optional control over browser and context creation:

| Parameter | Type | Description |
|-----------|------|-------------|
| `skipLaunch` | `boolean` | Skip browser launch checks (for tests that don't need a browser) |
| `skipContextCreation` | `boolean` | Skip creating a new context and page |

**Usage pattern:**
```typescript
// Standard test setup
const {browser, page, server} = await getTestState();

// For tests that don't launch browsers
const {puppeteer, defaultBrowserOptions} = await getTestState({skipLaunch: true});

// For tests that manage their own context
const {browser, server} = await getTestState({skipContextCreation: true});
```

Sources: [test/src/mocha-utils.ts:1-634]()

---

## Browser Lifecycle Management

### Setup Hooks

The framework provides two primary patterns for browser lifecycle management:

#### setupTestBrowserHooks()

Establishes a shared browser instance across all tests in a suite. The browser is launched once before all tests and reused:

```mermaid
graph TD
    BEFORE["before()<br/>Launch shared browser"]
    AFTEREACH["afterEach()<br/>Close context if exists"]
    AFTER["after()<br/>Close browser<br/>Print memory stats"]
    
    BEFORE --> TEST1["Test 1"]
    TEST1 --> AFTEREACH
    AFTEREACH --> TEST2["Test 2"]
    TEST2 --> AFTEREACH
    AFTEREACH --> TEST3["Test 3"]
    TEST3 --> AFTER
```

**Usage:**
```typescript
describe('My test suite', function() {
  setupTestBrowserHooks();
  
  it('test case', async () => {
    const {page} = await getTestState();
    // Tests share the same browser instance
  });
});
```

Sources: [test/src/mocha-utils.ts:188-243]()

#### setupSeparateTestBrowserHooks()

Creates an isolated browser instance specifically for a test suite with custom launch options:

```mermaid
graph TD
    BEFORE["before()<br/>Launch isolated browser<br/>with custom options"]
    BEFOREACH["beforeEach()<br/>Create context & page"]
    AFTEREACH["afterEach()<br/>Close context"]
    AFTER["after()<br/>Close browser"]
    
    BEFORE --> BEFOREACH
    BEFOREACH --> TEST1["Test 1"]
    TEST1 --> AFTEREACH
    AFTEREACH --> BEFOREACH
    BEFOREACH --> TEST2["Test 2"]
    TEST2 --> AFTEREACH
    AFTEREACH --> AFTER
```

**Usage:**
```typescript
const state = setupSeparateTestBrowserHooks(
  {args: ['--site-per-process']},
  {createContext: true, createPage: true}
);

it('test case', async () => {
  const {page, server} = state;
  // This suite has its own browser with custom args
});
```

Sources: [test/src/mocha-utils.ts:245-298]()

### launch() Function

The `launch()` function provides fine-grained control over browser instantiation for individual tests:

| Parameter | Description |
|-----------|-------------|
| `launchOptions` | Browser launch configuration (merged with `defaultBrowserOptions`) |
| `after` | When to cleanup: `'each'` (default) or `'all'` |
| `createContext` | Whether to create a BrowserContext |
| `createPage` | Whether to create a Page (requires `createContext`) |

Returns an object containing the test state plus a `close()` function for manual cleanup.

Sources: [test/src/mocha-utils.ts:1-634]()

---

## Test Configuration

### Environment Variables

Tests are configured via environment variables parsed at module load time:

| Variable | Values | Default | Description |
|----------|--------|---------|-------------|
| `PRODUCT` / `PUPPETEER_BROWSER` | `chrome`, `firefox` | `chrome` | Browser to test |
| `HEADLESS` | `true`, `false`, `shell` | `true` | Headless mode |
| `PUPPETEER_PROTOCOL` | `cdp`, `webDriverBiDi` | `cdp` | Protocol to use |
| `PUPPETEER_PIPE` | `true`, `false` | `false` | Use pipe transport |
| `EXTRA_LAUNCH_OPTIONS` | JSON string | `{}` | Additional launch options |
| `BINARY` | Path | (auto) | Browser executable path |
| `DUMPIO` | `true`, `false` | `false` | Dump browser stdio |

Sources: [test/src/mocha-utils.ts:64-101]()

### defaultBrowserOptions

The `defaultBrowserOptions` object contains the base configuration for browser launches [test/src/mocha-utils.ts:89-101]():

```typescript
{
  handleSIGINT: true,
  executablePath: process.env['BINARY'],
  headless: 'shell' | true | false,
  dumpio: boolean,
  protocol: 'cdp' | 'webDriverBiDi',
  args: [...],
  extraPrefsFirefox: {...},
  pipe: boolean
}
```

**Required test-specific settings:**
- `network.dns.localDomains`: Maps test domains (`domain1.test`, `domain2.test`, `domain3.test`) [test/src/mocha-utils.ts:104-105]()
- `--host-resolver-rules`: DNS resolution for cross-origin tests [test/src/mocha-utils.ts:106-108]()
- `--force-device-scale-factor=1`: Consistent rendering for screenshots [test/src/mocha-utils.ts:109-109]()

Sources: [test/src/mocha-utils.ts:89-110]()

---

## Test Servers

### TestServer Setup

The framework provides HTTP and HTTPS test servers using `@pptr/testserver` [packages/testserver/src/index.ts:36-92]():

```mermaid
graph TB
    SETUP["setupServer()"]
    HTTP["server: TestServer<br/>HTTP on random port"]
    HTTPS["httpsServer: TestServer<br/>HTTPS on random port"]
    ASSETS["Assets: test/assets/"]
    CACHED["Cached responses:<br/>test/assets/cached/"]
    
    SETUP --> HTTP
    SETUP --> HTTPS
    HTTP --> ASSETS
    HTTP --> CACHED
    HTTPS --> ASSETS
    HTTPS --> CACHED
```

**Server URLs provided in test state:**
- `server.PREFIX`: `http://localhost:<port>` [packages/testserver/src/index.ts:97-97]()
- `server.EMPTY_PAGE`: `http://localhost:<port>/empty.html` [packages/testserver/src/index.ts:99-99]()
- `server.CROSS_PROCESS_PREFIX`: `http://127.0.0.1:<port>` (for OOPIF tests) [packages/testserver/src/index.ts:98-98]()
- `httpsServer.PREFIX`, `httpsServer.EMPTY_PAGE`: HTTPS equivalents

**Server methods:**
- `server.setRoute(path, handler)`: Custom route handler [packages/testserver/src/index.ts:173-178]()
- `server.waitForRequest(path)`: Wait for specific request [packages/testserver/src/index.ts:187-200]()
- `server.reset()`: Reset route handlers [packages/testserver/src/index.ts:202-218]()

Sources: [test/src/mocha-utils.ts:155-166](), [packages/testserver/src/index.ts:36-92]()

---

## Test Lifecycle Hooks

### Root Hooks (mochaHooks)

The `mochaHooks` object defines root-level test lifecycle management:

```mermaid
graph TB
    BEFOREALL["beforeAll()<br/>Setup test servers<br/>Initialize state"]
    AFTEREACH["afterEach()<br/>Close leaked browsers<br/>Restore sinon"]
    AFTERALL["afterAll()<br/>Stop servers<br/>Close browser<br/>Verify cleanup"]
    
    BEFOREALL --> TESTS["Test Execution"]
    TESTS --> AFTEREACH
    AFTEREACH --> TESTS
    TESTS --> AFTERALL
    
    AFTERALL --> CHECK["Check browserCleanupsAfterAll<br/>Throw if resources leaked"]
```

Sources: [test/src/mocha-utils.ts:1-634]()

### Timeout Management

The framework adjusts timeouts based on browser type and test requirements:

```typescript
function adjustBrowserLaunchTimeout(context: Mocha.Context) {
  let defaultTimeout = context.timeout() || 10_000;
  if (isFirefox) {
    defaultTimeout += 5_000;  // Firefox needs more time
  }
  context.timeout(defaultTimeout + 1_000);  // Mocha timeout buffer
  return {
    timeout: defaultTimeout,
    protocolTimeout: defaultTimeout - 1_000  // Fail before Mocha
  };
}
```

Sources: [test/src/mocha-utils.ts:171-186]()

---

## Custom Utilities and Matchers

### Custom Expect Matchers

#### toBeGolden

Compares screenshots against golden images stored in the golden directory via `extendExpectWithToBeGolden`:

```typescript
expect(screenshot).toBeGolden('screenshot-sanity.png');
```

Sources: [test/src/utils.ts:25-60]()

### Helper Functions

| Function | Purpose |
|----------|---------|
| `attachFrame(pageOrFrame, frameId, url)` | Injects an iframe into the target page/frame [test/src/utils.ts:62-82]() |
| `detachFrame(pageOrFrame, frameId)` | Removes an iframe element from the page [test/src/utils.ts:88-96]() |
| `navigateFrame(pageOrFrame, frameId, url)` | Changes an iframe's source URL [test/src/utils.ts:98-114]() |
| `dumpFrames(frame, indentation)` | Recursively dumps the frame structure hierarchy [test/src/utils.ts:116-135]() |
| `waitEvent(emitter, eventName, predicate)` | Waits for a specific event to be emitted with timeout [test/src/utils.ts:137-160]() |

Sources: [test/src/utils.ts:1-247]()

---

## Debugging and Development

### Debug Logs

Use `describe.withDebugLogs()` to capture logs only on failure:

```typescript
describe.withDebugLogs('Feature with detailed logging', () => {
  it('complex test', async () => {
    // Logs only printed if test fails
  });
});
```

Sources: [test/src/mocha-utils.ts:37-41](), [tools/mocha-runner/src/interface.ts:138-151]()

### Deflake Tests

Use `it.deflake()` to rerun flaky tests and capture logs [tools/mocha-runner/src/mocha-runner.ts:1-363](), [tools/mocha-runner/src/interface.ts:203-216]():

```typescript
it.deflake(5, 'sometimes flaky test', async () => {
  // Run up to 5 times, logs only from failures
});
```

Sources: [test/src/mocha-utils.ts:42-60](), [tools/mocha-runner/src/interface.ts:203-216]()

Sources: [packages/puppeteer-core/src/node/ChromeLauncher.ts:1-221](), [test/src/mocha-utils.ts:1-634](), [packages/puppeteer-core/src/node/FirefoxLauncher.ts:1-220](), [tools/mocha-runner/src/mocha-runner.ts:1-363](), [packages/testserver/src/index.ts:1-338](), [test/src/utils.ts:1-247](), [packages/puppeteer-core/src/common/types.ts:1-114](), [tools/mocha-runner/src/interface.ts:1-230](), [packages/puppeteer-core/src/node/ChromeLauncher.test.ts:1-85](), [test-d/NodeFor.test-d.ts:1-181](), [tools/mocha-runner/src/utils.ts:1-302](), [tools/mocha-runner/src/test.ts:1-412]()

---

# Page: Installation and Smoke Tests

# Installation and Smoke Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/test/smoke-test.js](docker/test/smoke-test.js)
- [docs/api/puppeteer.puppeteernode.launch.md](docs/api/puppeteer.puppeteernode.launch.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/debugging.md](docs/guides/debugging.md)
- [docs/guides/docker.md](docs/guides/docker.md)
- [docs/guides/getting-started.md](docs/guides/getting-started.md)
- [docs/guides/headless-modes.md](docs/guides/headless-modes.md)
- [packages/browsers/test/src/CLI.test.ts](packages/browsers/test/src/CLI.test.ts)
- [packages/browsers/test/src/chrome/install.test.ts](packages/browsers/test/src/chrome/install.test.ts)
- [packages/puppeteer/install.mjs](packages/puppeteer/install.mjs)
- [test/installation/assets/puppeteer/basic.js](test/installation/assets/puppeteer/basic.js)
- [test/installation/assets/puppeteer/basic.ts](test/installation/assets/puppeteer/basic.ts)
- [test/installation/assets/puppeteer/bidi.js](test/installation/assets/puppeteer/bidi.js)
- [test/installation/assets/puppeteer/cdp.js](test/installation/assets/puppeteer/cdp.js)
- [test/installation/assets/puppeteer/tsconfig.json](test/installation/assets/puppeteer/tsconfig.json)

</details>



This section covers the technical architecture and execution flow of Puppeteer's installation verification suites and Docker smoke tests. The suite ensures that published packages (`puppeteer` and `puppeteer-core`), post-install download scripts, browser management CLI utilities, and containerized deployments operate correctly across different protocol implementations (Chrome DevTools Protocol and WebDriver BiDi).

---

## 1. Post-Install Scripts and Package Verification

The primary entry point for automated package verification is the test installation suite located under `test/installation/` and the post-installation script executed during `npm install` of the `puppeteer` package (`packages/puppeteer/install.mjs`).

When the `puppeteer` package is installed, `packages/puppeteer/install.mjs` executes as a lifecycle script [packages/puppeteer/install.mjs:1-17](). It dynamically attempts to load the internal installation module and invoke `downloadBrowsers()` [packages/puppeteer/install.mjs:22-40](). If the build is unavailable or fails, it emits a warning instead of failing non-interactive CI pipelines ungracefully [packages/puppeteer/install.mjs:28-35]().

```
flowchart TD
    subgraph NaturalLanguage["Installation Phase"]
        A["NPM Package Install"] --> B["Run Post-Install Hook"]
    end

    subgraph CodeEntitySpace["Code Entity Mapping"]
        B --> C["packages/puppeteer/install.mjs:importInstaller()"]
        C --> D["puppeteer/internal/node/install.js:downloadBrowsers()"]
        D --> E["packages/browsers:install()"]
    end
```
*Sources: [packages/puppeteer/install.mjs:1-43](), [docs/faq.md:128-131]()*

The integration test suite validates real-world usage across multiple assets:
- **Basic TypeScript Integration:** Verifies that importing `puppeteer`, launching a browser, and using ARIA selectors functions correctly [test/installation/assets/puppeteer/basic.ts:1-15]().
- **WebDriver BiDi Protocol:** Verifies that launching with `{protocol: 'webDriverBiDi'}` successfully initializes a BiDi-backed browser session [test/installation/assets/puppeteer/bidi.js:1-17]().
- **Chrome DevTools Protocol (CDP):** Verifies CDP-specific launch parameters (`{protocol: 'cdp'}`) [test/installation/assets/puppeteer/cdp.js:1-17]().

---

## 2. Browser Management and CLI Testing

The underlying browser binary fetching, caching, and CLI command execution are tested extensively within `@puppeteer/browsers` test files, such as `packages/browsers/test/src/CLI.test.ts` and `packages/browsers/test/src/chrome/install.test.ts`.

```
flowchart TD
    subgraph NaturalLanguage["CLI and Browser Verification"]
        F["CLI Arguments Execution"] --> G["Cache Validation"]
        G --> H["Executable Path Resolution"]
    end

    subgraph CodeEntitySpace["Code Entity Mapping"]
        F --> I["packages/browsers/test/src/CLI.test.ts:CLI.run()"]
        G --> J["packages/browsers/test/src/chrome/install.test.ts:install()"]
        H --> K["packages/browsers/lib/install.js:IncompleteInstallationError"]
    end
```
*Sources: [packages/browsers/test/src/CLI.test.ts:11-39](), [packages/browsers/test/src/chrome/install.test.ts:14-112]() *

The test suite explicitly validates:
- Rejection of invalid system browser channels via `CLI.run()` [packages/browsers/test/src/CLI.test.ts:41-68]()
- Forwarding of custom arguments to the underlying browser binary (`--version`) [packages/browsers/test/src/CLI.test.ts:70-123]()
- Detection of incomplete installations throwing `IncompleteInstallationError` when expected binary executables are missing from expected directory structures [packages/browsers/test/src/chrome/install.test.ts:68-112]()

---

## 3. Docker Smoke Tests

To guarantee containerized compatibility, Puppeteer maintains a Docker smoke test workflow utilizing `docker/test/smoke-test.js` alongside official container images [docker/test/smoke-test.js:1-17]().

```
flowchart TD
    subgraph NaturalLanguage["Docker Container Execution"]
        L["Container Initialization"] --> M["Launch Browser with DumpIO"]
        M --> N["Navigate and Capture Screenshot"]
    end

    subgraph CodeEntitySpace["Code Entity Mapping"]
        L --> O["docker/test/smoke-test.js:puppeteer.launch()"]
        M --> P["packages/puppeteer-core/src/node/BrowserRunner.ts:BrowserRunner"]
        N --> Q["puppeteer.page.screenshot()"]
    end
```
*Sources: [docker/test/smoke-test.js:1-17](), [docs/guides/docker.md:1-29]() *

The Docker smoke test executes the following sequence:
1. Launches Puppeteer with `dumpio: true` to pipe browser process logs directly to standard I/O [docker/test/smoke-test.js:8-10]().
2. Opens a blank page (`browser.newPage()`) and navigates to `https://example.com` [docker/test/smoke-test.js:11-12]().
3. Performs a full page screenshot check (`page.screenshot({path: 'test.png'})`) to confirm headless rendering and graphic subsystem connectivity [docker/test/smoke-test.js:13-16]().

Running these containers requires the `SYS_ADMIN` capability due to Chromium sandbox constraints, and utilizes `--init` flag process management [docs/guides/docker.md:15-38]().

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bisect.yml](.github/workflows/bisect.yml)
- [.github/workflows/changed-packages.yml](.github/workflows/changed-packages.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/daily.yml](.github/workflows/daily.yml)
- [.github/workflows/deflake.yml](.github/workflows/deflake.yml)
- [.github/workflows/devtools.yml](.github/workflows/devtools.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scorecards-analysis.yml](.github/workflows/scorecards-analysis.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/update-browser-pins.yml](.github/workflows/update-browser-pins.yml)

</details>



This document covers the comprehensive CI/CD pipeline infrastructure that powers the Puppeteer project's automated testing, building, and release processes. The pipeline system ensures code quality, cross-platform compatibility, and reliable releases across multiple packages in the monorepo using GitHub Actions workflows.

For details on the main pipeline structure and quality gates, see [Main CI Workflow](#7.1). For information about release automation and publishing, see [Release and Publishing](#7.2). For details regarding pre-release browser testing and canary automation, see [Daily and Canary Testing](#7.3).

## Pipeline Architecture Overview

The Puppeteer CI/CD system consists of specialized GitHub Actions workflows that handle different aspects of the development lifecycle, from pull request quality checks to scheduled canary testing and automated releases.

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        Push["Push to main"]
        Tag["Tag Push"]
        Schedule["Scheduled"]
        Manual["Manual Dispatch"]
    end
    
    subgraph "Core Workflows"
        CI[".github/workflows/ci.yml<br/>Main CI Pipeline"]
        Publish[".github/workflows/publish.yml<br/>Release Publishing"]
        PreRelease[".github/workflows/pre-release.yml<br/>Pre-release Preparation"]
        Daily[".github/workflows/daily.yml<br/>Canary Testing"]
    end
    
    subgraph "Support Workflows"
        Changes[".github/workflows/changed-packages.yml<br/>Package Change Detection"]
        Security[".github/workflows/scorecards-analysis.yml<br/>Security Analysis"]
        BrowserUpdate[".github/workflows/update-browser-pins.yml<br/>Browser Version Updates"]
        DevTools[".github/workflows/devtools.yml<br/>DevTools Integration"]
        Deflake[".github/workflows/deflake.yml<br/>Test Deflaking"]
    end
    
    PR --> CI
    Push --> CI
    Push --> PreRelease
    Tag --> Publish
    Schedule --> Daily
    Schedule --> BrowserUpdate
    Schedule --> Security
    Manual --> Deflake
    Manual --> DevTools
    
    CI --> Changes
    Publish --> NPM[NPM Registry]
    Publish --> Docker[GitHub Container Registry]
    
    style CI fill:#e1f5fe
    style Publish fill:#e8f5e8
    style Changes fill:#fff3e0
```

Sources: [.github/workflows/ci.yml:1-520](), [.github/workflows/publish.yml:1-98](), [.github/workflows/pre-release.yml:1-55](), [.github/workflows/daily.yml:1-209](), [.github/workflows/changed-packages.yml:1-90]()

## Main CI Workflow

The primary CI workflow defined in [.github/workflows/ci.yml]() coordinates testing, linting, formatting, and quality gates across the repository. It relies on changed-package detection to optimize execution and avoid redundant work.

For deep technical details on pipeline structure, sharding, and quality gates, see [Main CI Workflow](#7.1).

Sources: [.github/workflows/ci.yml:1-520](), [.github/workflows/changed-packages.yml:1-90]()

## Release and Publishing

The release infrastructure handles npm package publishing with provenance, Docker container image builds and deployments to the GitHub Container Registry, version deprecations, and release-please automation.

For full details on release automation, npm publishing, and provenance, see [Release and Publishing](#7.2).

Sources: [.github/workflows/publish.yml:1-98](), [.github/workflows/pre-release.yml:1-55]()

## Daily and Canary Testing

To catch upstream regressions early, Puppeteer runs scheduled daily workflows against cutting-edge browser versions (Chrome Canary and Firefox Nightly), along with automated browser pin update tools and test deflaking utilities.

For details on pre-release browser testing, bisect/deflake flows, and automated pin updates, see [Daily and Canary Testing](#7.3).

Sources: [.github/workflows/daily.yml:1-209](), [.github/workflows/deflake.yml:1-132](), [.github/workflows/bisect.yml:1-89](), [.github/workflows/update-browser-pins.yml:1-83]()

---

# Page: Main CI Workflow

# Main CI Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01-bug.yml](.github/ISSUE_TEMPLATE/01-bug.yml)
- [.github/ISSUE_TEMPLATE/02-feature.yml](.github/ISSUE_TEMPLATE/02-feature.yml)
- [.github/ISSUE_TEMPLATE/03-issue-browsers.yml](.github/ISSUE_TEMPLATE/03-issue-browsers.yml)
- [.github/ISSUE_TEMPLATE/04-issue-ng-schematics.yml](.github/ISSUE_TEMPLATE/04-issue-ng-schematics.yml)
- [.github/ISSUE_TEMPLATE/05-task.yml](.github/ISSUE_TEMPLATE/05-task.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/bisect.yml](.github/workflows/bisect.yml)
- [.github/workflows/changed-packages.yml](.github/workflows/changed-packages.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/daily.yml](.github/workflows/daily.yml)
- [.github/workflows/deflake.yml](.github/workflows/deflake.yml)
- [.github/workflows/devtools.yml](.github/workflows/devtools.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scorecards-analysis.yml](.github/workflows/scorecards-analysis.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/update-browser-pins.yml](.github/workflows/update-browser-pins.yml)

</details>



## Purpose and Scope

The Main CI Workflow defined in [.github/workflows/ci.yml]() is the primary continuous integration pipeline that validates all changes to the Puppeteer codebase. It runs on every pull request and push to the `main` branch, executing a comprehensive test matrix across multiple browsers, operating systems, and test configurations. The workflow includes quality gates, package validation, and specialized tests for packages across the monorepo.

For information about daily canary testing, see [Daily and Canary Testing](#7.3). For release automation, see [Release and Publishing](#7.2).

Sources: [.github/workflows/ci.yml:1-25]()

## Workflow Triggers and Concurrency

The CI workflow is triggered by:
- **Push events** to the `main` branch [.github/workflows/ci.yml:7-10]()
- **Pull request events** including `opened`, `reopened`, and `synchronize` types [.github/workflows/ci.yml:11-20]()

The workflow implements concurrency control to optimize resource usage [.github/workflows/ci.yml:21-24]():

```yaml
concurrency:
  group: ci-${{ github.head_ref || github.run_id }}
  cancel-in-progress: true
```

This ensures that when new commits are pushed to a pull request, the previous CI run is cancelled, preventing wasted compute resources.

Sources: [.github/workflows/ci.yml:7-24]()

## Job Dependency Graph and Code Entities

The workflow orchestrates multiple jobs with dependencies through the `check-changes` reusable workflow defined in [.github/workflows/changed-packages.yml](), which determines which packages have been modified [.github/workflows/ci.yml:71-75]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Trigger["CI Trigger<br/>.github/workflows/ci.yml"]
    end
    
    subgraph "CodeEntitySpace"
        InspectCode["inspect-code<br/>.github/workflows/ci.yml:26"]
        CheckChanges["check-changes<br/>.github/workflows/changed-packages.yml:1"]
        ChromeTests["chrome-tests<br/>.github/workflows/ci.yml:76"]
        FirefoxTests["firefox-tests<br/>.github/workflows/ci.yml:165"]
        ChromeRequired["chrome-tests-required<br/>.github/workflows/ci.yml:155"]
    end
    
    Trigger --> InspectCode
    Trigger --> CheckChanges
    CheckChanges --> ChromeTests
    CheckChanges --> FirefoxTests
    CheckChanges --> ChromeRequired
    ChromeTests --> ChromeRequired
```

Sources: [.github/workflows/ci.yml:26-79](), [.github/workflows/changed-packages.yml:1-22]()

## Quality Gates: inspect-code Job

The `inspect-code` job executes a suite of checks defined in [.github/workflows/ci.yml:26-70]() that must pass before any code can be merged:

| Check | Command | Purpose |
|-------|---------|---------|
| Code formatting | `npm run check` | Verifies code formatting standards [.github/workflows/ci.yml:45-46]() |
| License validation | `npm run validate-licenses` | Ensures dependency license compliance [.github/workflows/ci.yml:47-48]() |
| Build | `npm run build` | Confirms all monorepo packages compile [.github/workflows/ci.yml:49-50]() |
| Type checking | `npm run test-types` | Validates TypeScript definitions [.github/workflows/ci.yml:51-52]() |
| Dependency sync | `npm run validate-deps` | Verifies package dependency consistency [.github/workflows/ci.yml:53-54]() |
| Linting | `npm run lint` | Runs ESLint rules [.github/workflows/ci.yml:55-56]() |
| Documentation | `npm run docs` | Generates and verifies documentation sync [.github/workflows/ci.yml:57-69]() |

Sources: [.github/workflows/ci.yml:26-70]()

## Change Detection System

The `check-changes` job uses the `dorny/paths-filter` action to map modified files to logical monorepo packages [.github/workflows/changed-packages.yml:48-52]().

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        GitDiff["git diff<br/>.github/workflows/changed-packages.yml:30"]
        PathsFilter["paths-filter<br/>dorny/paths-filter"]
        FilterConfig["filters<br/>.github/workflows/changed-packages.yml:53"]
    end
    
    subgraph "NaturalLanguageSpace"
        PuppeteerPkg["puppeteer group"]
        WebsitePkg["website group"]
        NgSchematicsPkg["ng-schematics group"]
        BrowsersPkg["browsers group"]
    end
    
    GitDiff --> PathsFilter
    PathsFilter --> FilterConfig
    FilterConfig --> PuppeteerPkg
    FilterConfig --> WebsitePkg
    FilterConfig --> NgSchematicsPkg
    FilterConfig --> BrowsersPkg
```

Sources: [.github/workflows/changed-packages.yml:23-90]()

## Test Matrices: Chrome and Firefox

Test execution is parallelized using GitHub Actions matrix strategies for Chrome [.github/workflows/ci.yml:81-110]() and Firefox [.github/workflows/ci.yml:170-188](). Tests are sharded across operating systems (`ubuntu-latest`, `windows-latest`, `macos-15`) and shard indices (`1-2`, `2-2` for Chrome; `1-4` through `4-4` for Firefox) [.github/workflows/ci.yml:92-98](), [.github/workflows/ci.yml:178-186]().

On Linux runners, AppArmor restrictions are adjusted to allow unprivileged user namespaces [.github/workflows/ci.yml:119-121]():
```bash
echo 0 | sudo tee /proc/sys/kernel/apparmor_restrict_unprivileged_userns
```
And tests execute using `xvfb-run` to supply a virtual display server for headful suites [.github/workflows/ci.yml:143-145]().

Sources: [.github/workflows/ci.yml:76-188]()

## Required Jobs Pattern

To simplify branch protection configurations, the workflow implements required aggregate jobs such as `chrome-tests-required` [.github/workflows/ci.yml:155-164]() which evaluate the results of conditional test shards and pass gracefully if the corresponding package was not modified.

Sources: [.github/workflows/ci.yml:155-164]()

---

# Page: Release and Publishing

# Release and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/bisect.yml](.github/workflows/bisect.yml)
- [.github/workflows/changed-packages.yml](.github/workflows/changed-packages.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/convetional-commit.yml](.github/workflows/convetional-commit.yml)
- [.github/workflows/daily.yml](.github/workflows/daily.yml)
- [.github/workflows/deflake.yml](.github/workflows/deflake.yml)
- [.github/workflows/devtools.yml](.github/workflows/devtools.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/scorecards-analysis.yml](.github/workflows/scorecards-analysis.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/update-browser-pins.yml](.github/workflows/update-browser-pins.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/pack.sh](docker/pack.sh)
- [release-please-config.json](release-please-config.json)

</details>



This page covers the automated release and publishing pipeline for Puppeteer packages. It details the `release-please` configuration (`release-please-config.json`), pre-release documentation versioning, npm package publishing with cryptographic provenance attestations, Docker image distribution via GitHub Actions and `docker/Dockerfile`, and supply-chain security monitoring.

For information about daily browser testing and automated browser pin updates, see [Daily and Canary Testing](#7.3). For details about the main CI workflow that runs before releases, see [Main CI Workflow](#7.1).

## Overview

The Puppeteer project uses an automated release pipeline orchestrating version management, changelog generation, documentation synchronization, and publishing for multiple monorepo packages. 

```mermaid
graph TB
    subgraph "Code-Entity Space"
        COMMITS["Conventional Commits"]
        RPC["release-please-config.json"]
        PRE_WF[".github/workflows/pre-release.yml"]
        PUB_WF[".github/workflows/publish.yml"]
        DOCKERFILE["docker/Dockerfile"]
    end

    subgraph "Release Automation Pipeline"
        RP_BOT["release-please[bot]"]
        CREATE_PR["Create/Update Release PR"]
        MERGE["Merge Release PR & Tag"]
        NPM_PUB["npm publish --provenance"]
        DOCKER_BUILD["docker/pack.sh & Build"]
    end

    COMMITS --> RP_BOT
    RPC --> RP_BOT
    RP_BOT --> CREATE_PR
    CREATE_PR --> PRE_WF
    CREATE_PR --> MERGE
    MERGE --> PUB_WF
    PUB_WF --> NPM_PUB
    PUB_WF --> DOCKER_BUILD
    DOCKERFILE --> DOCKER_BUILD
```

Sources: [release-please-config.json:1-61](), [.github/workflows/pre-release.yml:1-55](), [.github/workflows/publish.yml:1-98]()

## Release-Please Configuration

Version management and changelog generation are automated using Google's `release-please` utility, controlled via `release-please-config.json`.

### Configuration Structure

The configuration file defines monorepo components, custom files that need version bumping, and linked version groups:

```json
{
  "packages": {
    "packages/puppeteer": { "component": "puppeteer" },
    "packages/puppeteer-core": {
      "component": "puppeteer-core",
      "extra-files": [
        { "type": "generic", "path": "src/util/version.ts" },
        { "type": "generic", "path": "Herebyfile.mjs" }
      ]
    }
  },
  "plugins": [
    { "type": "node-workspace", "merge": false },
    { "type": "linked-versions", "group-name": "puppeteer", "components": ["puppeteer", "puppeteer-core"] }
  ]
}
```

Sources: [release-please-config.json:19-60]()

### Conventional Commits Integration

The release tool parses commit history using conventional commit types to calculate version bumps:

```mermaid
graph TB
    subgraph "Commit Types"
        FEAT["feat: Minor bump"]
        FIX["fix: Patch bump"]
        BREAK["feat!: Major bump"]
        CHORE["chore: Ignored / Hidden"]
    end

    subgraph "Changelog Sections"
        FEAT_SEC["🎉 Features"]
        FIX_SEC["🛠️ Fixes"]
        PERF_SEC["⚡ Performance"]
    end

    FEAT --> FEAT_SEC
    FIX --> FIX_SEC
    BREAK --> FEAT_SEC
    CHORE -.-> HIDDEN["Hidden from Changelog"]
```

Sources: [release-please-config.json:5-17]()

## Pre-Release Workflow

When `release-please` opens or updates a release pull request on branches matching `release-please-*`, `.github/workflows/pre-release.yml` executes preparation steps.

### Execution Flow

```mermaid
graph LR
    SUB["push to release-please-*"] --> CHECK["check-changes.yml"]
    CHECK --> RUN_PRE[".github/workflows/pre-release.yml"]
    RUN_PRE --> BUILD["npm run build (PUBLISH=1)"]
    BUILD --> DOCS["npm run docs"]
    DOCS --> FORMAT["npm run format"]
    FORMAT --> INSTALL["npm install (refresh lockfile)"]
    INSTALL --> COMMIT["Commit updates to branch"]
```

Sources: [.github/workflows/pre-release.yml:1-55]()

## Publishing Workflow

Once a release pull request is merged, tags such as `puppeteer-v*` trigger the publishing workflow defined in `.github/workflows/publish.yml`.

### npm Publishing and Provenance

The `npm-publish` job extracts the package name from the git reference and publishes it to the public registry with cryptographic provenance:

```bash
npm publish --provenance --access public --workspace packages/${GITHUB_REF_NAME%-v*}
```

```mermaid
graph TB
    subgraph "Publishing Pipeline"
        TAG["Tag pushed: puppeteer-v*"] --> CHECKOUT["actions/checkout@v7"]
        CHECKOUT --> SETUP["actions/setup-node@v7"]
        SETUP --> BUILD_PKG["npm run build"]
        BUILD_PKG --> PUB["npm publish --provenance --access public"]
        PUB --> DEPR["npm deprecate (old versions)"]
    end
```

Sources: [.github/workflows/publish.yml:13-48]()

## Docker Image Publishing

The `docker-publish` job builds and publishes container images to GitHub Container Registry (`ghcr.io`) whenever a release tag is pushed or via workflow dispatch.

### Docker Build Architecture

```mermaid
graph TB
    subgraph "Docker Pipeline"
        TRIGGER["publish.yml / docker-publish"] --> BUILD_JS["npm run build"]
        BUILD_JS --> PACK["docker/pack.sh"]
        PACK --> LOGIN["docker/login-action"]
        LOGIN --> META["docker/metadata-action"]
        META --> PUSH["docker/build-push-action"]
        PUSH --> GHCR["ghcr.io/puppeteer/puppeteer"]
    end
```

The container is built using `docker/Dockerfile`, utilizing a multi-stage non-root user setup (`pptruser`), pulling pre-packed tarballs (`puppeteer-browsers-latest.tgz`, `puppeteer-core-latest.tgz`, `puppeteer-latest.tgz`), and generating credit notices via `chrome --credits`.

Sources: [.github/workflows/publish.yml:49-98](), [docker/Dockerfile:1-48]()

## Supply Chain Security and OSSF Scorecard

To maintain high supply chain security standards, the project runs regular scorecard analysis via `.github/workflows/scorecards-analysis.yml`.

```mermaid
graph TB
    subgraph "Security Monitoring"
        CRON["Schedule: Weekly / Push / Branch Protection"] --> SCORECARD["ossf/scorecard-action"]
        SCORECARD --> SARIF["Generate results.sarif"]
        SARIF --> UPLOAD["github/codeql-action/upload-sarif"]
        UPLOAD --> DASHBOARD["GitHub Security Dashboard"]
    end
```

Sources: [.github/workflows/scorecards-analysis.yml:1-55]()

---

# Page: Daily and Canary Testing

# Daily and Canary Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bisect.yml](.github/workflows/bisect.yml)
- [.github/workflows/changed-packages.yml](.github/workflows/changed-packages.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/daily.yml](.github/workflows/daily.yml)
- [.github/workflows/deflake.yml](.github/workflows/deflake.yml)
- [.github/workflows/devtools.yml](.github/workflows/devtools.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scorecards-analysis.yml](.github/workflows/scorecards-analysis.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/update-browser-pins.yml](.github/workflows/update-browser-pins.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Herebyfile.mjs](Herebyfile.mjs)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [tools/build_daily_comment.mjs](tools/build_daily_comment.mjs)
- [tools/download_chrome_canary.mjs](tools/download_chrome_canary.mjs)
- [tools/get_deprecated_version_range.mjs](tools/get_deprecated_version_range.mjs)
- [tools/update_browser_revision.mjs](tools/update_browser_revision.mjs)

</details>



This document describes Puppeteer's automated system for testing against pre-release browser versions (Chrome Canary and Firefox Nightly). This ensures early detection of breaking changes and maintains compatibility as browsers evolve. 

For information about the main CI testing infrastructure, see [Main CI Workflow](#7.1). For browser version management in general, see [Browser Version Management](#4.2).

## Overview

The daily testing system performs three primary functions:

1. **Automated Browser Pin Updates**: Daily checks for new stable Chrome and Firefox versions, automatically creating PRs to update version pins
2. **Canary/Nightly Testing**: Scheduled tests against pre-release browsers to identify regressions before they reach stable
3. **Result Reporting**: Aggregates test results and posts them to a tracking issue for visibility

This system enables Puppeteer to maintain compatibility with upcoming browser changes while keeping the default browser versions stable.

Sources: [.github/workflows/daily.yml:1-209](), [.github/workflows/update-browser-pins.yml:1-83]()

## System Architecture

```mermaid
graph TB
    subgraph "ScheduledWorkflows [.github/workflows]"
        UPDATE_CHROME["update-chrome job\n.github/workflows/update-browser-pins.yml\nRuns daily at 6:00 UTC"]
        UPDATE_FIREFOX["update-firefox job\n.github/workflows/update-browser-pins.yml\nRuns daily at 6:00 UTC"]
        DAILY_TESTS["chrome-canary-tests job\n.github/workflows/daily.yml\nRuns weekdays at 7:00 UTC"]
    end
    
    subgraph "BrowserUpdateProcess [tools/]"
        UPDATE_SCRIPT["update_browser_revision.mjs\nChecks latest stable version"]
        REVISIONS["packages/puppeteer-core/src/revisions.ts\nPUPPETEER_REVISIONS"]
        VERSIONS["versions.json\nHistorical version mappings"]
        CREATE_PR["peter-evans/create-pull-request\nCreates update PR"]
    end
    
    subgraph "TestExecution [tools/]"
        CHROME_CANARY["chrome-canary-tests job\nTests chrome-headless, chrome-headful,\nchrome-headless-shell, chrome-bidi\nwith PUPPETEER_CHROME_VERSION=canary"]
        FIREFOX_NIGHTLY["firefox-nightly-tests job\nTests firefox-headful, firefox-headless\nwith PUPPETEER_FIREFOX_VERSION=nightly"]
        MERGE_EXPECTATIONS["merge-canary-test-expectations.mjs\nMerges CanaryTestExpectations.json"]
        TEST_EXP["test/TestExpectations.json"]
        CANARY_EXP["test/CanaryTestExpectations.json"]
    end
    
    subgraph "ResultReporting [tools/]"
        ARTIFACTS["Test result artifacts\n/tmp/artifacts/*.json"]
        BUILD_COMMENT["build_daily_comment.mjs\nGenerates markdown report"]
        TRACKING_ISSUE["GitHub Issue\nDaily test results"]
    end
    
    UPDATE_CHROME --> UPDATE_SCRIPT
    UPDATE_FIREFOX --> UPDATE_SCRIPT
    UPDATE_SCRIPT --> REVISIONS
    UPDATE_SCRIPT --> VERSIONS
    REVISIONS --> CREATE_PR
    VERSIONS --> CREATE_PR
    CREATE_PR -->|"labeled: full-ci"| DAILY_TESTS
    
    DAILY_TESTS --> CHROME_CANARY
    DAILY_TESTS --> FIREFOX_NIGHTLY
    
    CHROME_CANARY --> MERGE_EXPECTATIONS
    FIREFOX_NIGHTLY --> MERGE_EXPECTATIONS
    MERGE_EXPECTATIONS --> CANARY_EXP
    MERGE_EXPECTATIONS --> TEST_EXP
    
    CHROME_CANARY --> ARTIFACTS
    FIREFOX_NIGHTLY --> ARTIFACTS
    ARTIFACTS --> BUILD_COMMENT
    BUILD_COMMENT --> TRACKING_ISSUE
```

Sources: [.github/workflows/daily.yml:1-209](), [.github/workflows/update-browser-pins.yml:1-83](), [tools/merge-canary-test-expectations.mjs:1-20]()

## Automated Browser Pin Updates

The repository maintains pinned browser versions in `PUPPETEER_REVISIONS` to ensure reproducible testing. Two workflows automatically check for new stable releases daily:

### Update Workflow Structure

| Workflow | Schedule | Target Browser | Environment Variable | PR Branch |
|----------|----------|----------------|---------------------|-----------|
| `update-chrome` | Daily at 6:00 UTC | Chrome stable | `BROWSER_TO_UPDATE=chrome` | `browser-automation-bot/update-browser-version-chrome` |
| `update-firefox` | Daily at 6:00 UTC | Firefox stable | `BROWSER_TO_UPDATE=firefox` | `browser-automation-bot/update-browser-version-firefox` |

Sources: [.github/workflows/update-browser-pins.yml:14-48](), [.github/workflows/update-browser-pins.yml:50-83]()

### Version Update Process

The update process modifies two files:

1. **`packages/puppeteer-core/src/revisions.ts`**: Contains the current pinned versions
2. **`versions.json`**: Historical mapping of Puppeteer versions to browser versions

The update script (`tools/update_browser_revision.mjs`) executes with an environment variable (`BROWSER_TO_UPDATE`) specifying which browser to update. Upon detecting a new stable version, it updates `PUPPETEER_REVISIONS`, appends the version mapping to `versions.json`, creates a pull request via `peter-evans/create-pull-request`, and labels the PR with `full-ci` to trigger comprehensive testing.

Sources: [versions.json:1-10](), [.github/workflows/update-browser-pins.yml:29-45](), [tools/update_browser_revision.mjs:1-50]()

### Version Metadata Structure

The `versions.json` file maintains compatibility information:

```json
{
  "lastMaintainedChromeVersion": "142.0.7444.175",
  "versions": [
    ["v24.37.3", {"chrome": "145.0.7632.67", "firefox": "stable_147.0.3"}],
    ["v24.37.1", {"chrome": "145.0.7632.46", "firefox": "stable_147.0.3"}]
  ]
}
```

The `lastMaintainedChromeVersion` field indicates the oldest Chrome version that receives maintenance support.

Sources: [versions.json:1-10]()

## Canary Test Expectations

The canary testing system uses a separate expectations file to document known issues specific to pre-release browsers.

### Expectations Flow Architecture

```mermaid
graph LR
    CANARY_EXP["CanaryTestExpectations.json\nKnown canary/nightly failures"]
    MAIN_EXP["TestExpectations.json\nStable browser expectations"]
    MERGE_SCRIPT["merge-canary-test-expectations.mjs"]
    MERGED["Combined expectations\nUsed by test runner"]
    
    CANARY_EXP --> MERGE_SCRIPT
    MAIN_EXP --> MERGE_SCRIPT
    MERGE_SCRIPT --> MERGED
```

The `test/CanaryTestExpectations.json` file follows the same structure as the main test expectations, mapping test identifiers, platforms, and parameters to expected outcomes.

Sources: [test/CanaryTestExpectations.json:1-30]()

### Merge Process

Before running canary tests, the workflow executes `tools/merge-canary-test-expectations.mjs`:

1. Reads `test/TestExpectations.json`
2. Reads `test/CanaryTestExpectations.json`
3. Concatenates both arrays
4. Writes the combined expectations back to `test/TestExpectations.json`

This allows canary-specific expectations to override or supplement stable expectations during test execution.

Sources: [tools/merge-canary-test-expectations.mjs:1-20](), [.github/workflows/daily.yml:64-68](), [.github/workflows/daily.yml:143-144]()

## Daily Workflow Execution

The `daily.yml` workflow runs on weekdays at 7:00 UTC and can be manually triggered via `workflow_dispatch` [.github/workflows/daily.yml:7-11]().

### Test Matrix Configuration

```mermaid
graph TB
    subgraph "Chrome Canary Tests"
        CHROME_SUITES["Test Suites\n- chrome-headless\n- chrome-headful\n- chrome-headless-shell\n- chrome-bidi"]
        CHROME_OS["Operating Systems\n- ubuntu-latest\n- ubuntu-24.04-arm\n- windows-latest\n- macos-15"]
        CHROME_SHARDS["Shards\n- 1-2\n- 2-2"]
        CHROME_MATRIX["Matrix combinations\nExcludes:\n- windows-latest × chrome-bidi\n- macos-15 × chrome-headful"]
    end
    
    subgraph "Firefox Nightly Tests"
        FIREFOX_SUITES["Test Suites\n- firefox-headful\n- firefox-headless"]
        FIREFOX_OS["Operating Systems\n- ubuntu-latest\n- macos-15\n- windows-latest"]
        FIREFOX_SHARDS["Shards\n- 1-4 through 4-4"]
        FIREFOX_MATRIX["Matrix combinations\nNo exclusions"]
    end
    
    CHROME_SUITES --> CHROME_MATRIX
    CHROME_OS --> CHROME_MATRIX
    CHROME_SHARDS --> CHROME_MATRIX
    
    FIREFOX_SUITES --> FIREFOX_MATRIX
    FIREFOX_OS --> FIREFOX_MATRIX
    FIREFOX_SHARDS --> FIREFOX_MATRIX
```

Sources: [.github/workflows/daily.yml:14-41](), [.github/workflows/daily.yml:99-117]()

### Browser Installation and Execution

The workflow installs canary/nightly browsers by setting environment variables (`PUPPETEER_CHROME_VERSION=canary` or `PUPPETEER_FIREFOX_VERSION=nightly`) before running `npm run postinstall` [.github/workflows/daily.yml:61-66](), [.github/workflows/daily.yml:137-142]().

Tests run with the `--ignore-unexpectedly-passing` flag, allowing tests that were expected to fail but pass to continue without marking the run as failed:
```bash
npm run test -- --ignore-unexpectedly-passing --shard '${{ matrix.shard }}' --test-suite ${{ matrix.suite }} --save-stats-to /tmp/artifacts/${{ github.event_name }}_INSERTID.json
```

Sources: [.github/workflows/daily.yml:69-92](), [.github/workflows/daily.yml:145-160]()

## Result Reporting

### Reporting Architecture

```mermaid
graph TB
    CHROME_RESULTS["chrome-canary-tests job\nUploads artifacts"]
    FIREFOX_RESULTS["firefox-nightly-tests job\nUploads artifacts"]
    
    REPORT_JOB["Report results step\nDownloads artifacts\nAggregates results"]
    
    BUILD_SCRIPT["build_daily_comment.mjs\nGenerates markdown report"]
    
    CHROME_RESULTS --> REPORT_JOB
    FIREFOX_RESULTS --> REPORT_JOB
    REPORT_JOB --> BUILD_SCRIPT
```

Test results are saved as JSON artifacts for aggregation and reporting into issue tracking.

Sources: [.github/workflows/daily.yml:93-97](), [.github/workflows/daily.yml:160-165]()

## Deflake and Bisect Workflows

In addition to scheduled canary testing, Puppeteer provides workflows for investigating flaky tests and identifying regression commits:

- **`deflake.yml`**: Runs a specified test pattern repeatedly (default 100 retries) on a chosen suite and OS to isolate non-deterministic failures [.github/workflows/deflake.yml:1-132]().
- **`bisect.yml`**: Assists in bisecting issues across browser or codebase revisions.

Sources: [.github/workflows/deflake.yml:1-132]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.browser.wsendpoint.md](docs/api/puppeteer.browser.wsendpoint.md)
- [docs/contributing.md](docs/contributing.md)
- [tools/docgen/src/custom_markdown_documenter.ts](tools/docgen/src/custom_markdown_documenter.ts)
- [tools/docgen/src/docgen.ts](tools/docgen/src/docgen.ts)
- [tools/merge-changelogs.ts](tools/merge-changelogs.ts)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/materialize-docs.ts](website/materialize-docs.ts)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/theme/SearchBar/index.js](website/src/theme/SearchBar/index.js)
- [website/src/theme/SearchBar/styles.css](website/src/theme/SearchBar/styles.css)
- [website/src/theme/SearchMetadata/index.js](website/src/theme/SearchMetadata/index.js)
- [website/src/theme/SearchPage/index.js](website/src/theme/SearchPage/index.js)

</details>



## Purpose and Scope

This page provides a high-level overview of the Puppeteer documentation system, which encompasses documentation generation, website architecture, version management, and publishing to [pptr.dev](https://pptr.dev). The documentation pipeline combines manually authored guides with automated API reference extraction from source code TSDoc comments.

This is a PARENT page. For comprehensive technical details, refer to the following child pages:
- [Docusaurus Website](#8.1) — Covers Docusaurus configuration, Algolia search theme components, materialization scripts, version management, and deployment.
- [API Documentation Generation](#8.2) — Covers API Extractor, the `docgen` tool, generated markdown docs, JSDoc examples, and validation workflows.

Sources: [website/package.json:1-53](), [docs/contributing.md:193-200]()

---

## Overview of the Documentation Architecture

The Puppeteer documentation system bridges human-authored markdown guides and machine-readable TSDoc comments into a unified static website. The architecture relies on Docusaurus as the static site generator, alongside custom tooling like `tools/docgen` and `website/materialize-docs.ts` to orchestrate multi-version releases and API extraction.

Title: DocSystemOverview
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Guides[""ManualGuidesAndTutorials""]
        APIComments[""TSDocSourceComments""]
        SearchUI[""AlgoliaDocSearchUI""]
    end

    subgraph "CodeEntitySpace"
        Config[""website/docusaurus.config.js""]
        Materialize[""website/materialize-docs.ts""]
        Docgen[""tools/docgen/src/docgen.ts""]
        SearchTheme[""website/src/theme/SearchBar/index.js""]
    end

    Guides --> Config
    APIComments --> Docgen
    SearchUI --> SearchTheme
    Config --> Materialize
```

Sources: [website/docusaurus.config.js:77-117](), [website/materialize-docs.ts:203-245](), [tools/docgen/src/docgen.ts:11-22](), [website/src/theme/SearchBar/index.js:55-73]()

---

## 8.1 Docusaurus Website

The website frontend is built using Docusaurus 3, configured in `website/docusaurus.config.js`. It includes custom theme components for Algolia search integration, version-aware facet filters, and automated release materialization scripts that pull documentation and changelogs from tagged releases.

For details, see [Docusaurus Website](#8.1).

Sources: [website/package.json:1-35](), [website/docusaurus.config.js:77-160](), [website/materialize-docs.ts:1-50]()

---

## 8.2 API Documentation Generation

Puppeteer's API documentation is automatically generated from TypeScript source code. Using `@microsoft/api-extractor` and a custom markdown documenter located in `tools/docgen`, TSDoc annotations (such as `@public`, `@internal`, and `@example`) are parsed into structured markdown files under `docs/api/` and `docs/browsers-api/`.

For details, see [API Documentation Generation](#8.2).

Sources: [docs/contributing.md:193-221](), [tools/docgen/src/docgen.ts:11-22](), [tools/docgen/src/custom_markdown_documenter.ts:88-109]()

---

## Documentation Pipeline Summary

The build and generation workflow coordinates wireit tasks, documentation generators, and Docusaurus compilation steps to produce the final site assets.

Title: DocBuildPipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawTSDoc[""SourceCodeTSDocComments""]
        ManualMarkdown[""MarkdownFilesInDocsDir""]
    end

    subgraph "CodeEntitySpace"
        Extractor[""packages/puppeteer-core""]
        GenScript[""tools/docgen/src/docgen.ts""]
        ConfigScript[""website/docusaurus.config.js""]
        BuildOutput[""website/build""]
    end

    RawTSDoc --> Extractor
    Extractor --> GenScript
    ManualMarkdown --> ConfigScript
    GenScript --> ConfigScript
    ConfigScript --> BuildOutput
```

Sources: [website/package.json:5-16](), [tools/docgen/src/docgen.ts:11-22](), [website/docusaurus.config.js:77-117]()

---

# Page: Docusaurus Website

# Docusaurus Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [docs/api/puppeteer.browser.wsendpoint.md](docs/api/puppeteer.browser.wsendpoint.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/examples.md](docs/examples.md)
- [docs/guides/ng-schematics.md](docs/guides/ng-schematics.md)
- [examples/README.md](examples/README.md)
- [tools/docgen/src/custom_markdown_documenter.ts](tools/docgen/src/custom_markdown_documenter.ts)
- [tools/docgen/src/docgen.ts](tools/docgen/src/docgen.ts)
- [tools/merge-changelogs.ts](tools/merge-changelogs.ts)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/materialize-docs.ts](website/materialize-docs.ts)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/sidebars.js](website/sidebars.js)
- [website/src/css/custom.css](website/src/css/custom.css)
- [website/src/theme/SearchBar/index.js](website/src/theme/SearchBar/index.js)
- [website/src/theme/SearchBar/styles.css](website/src/theme/SearchBar/styles.css)
- [website/src/theme/SearchMetadata/index.js](website/src/theme/SearchMetadata/index.js)
- [website/src/theme/SearchPage/index.js](website/src/theme/SearchPage/index.js)

</details>



## Purpose and Scope

This document describes the Docusaurus-based documentation website for Puppeteer, hosted at `https://pptr.dev`. It covers static site configuration, Algolia search integration, doc materialization via `materialize-docs.ts`, version management, dynamic sidebar generation, and theme customization. For information about API documentation generation from source code, see [API Documentation Generation](#8.2). For the overall documentation system architecture, see [Documentation System](#8).

---

## Architecture Overview

The website is built using Docusaurus 3.10.2, a React-based static site generator. It consumes Markdown documentation from generated sources (`.generated-docs/next`) or the repository's `docs/` directory via the materialization pipeline (`website/materialize-docs.ts`) and generates a static site featuring versioning, full-text search, and sidebar navigation.

```mermaid
graph TB
    subgraph "Source Content Space"
        DOCS["docs/ and packages/*/CHANGELOG.md"]
        MAT["website/materialize-docs.ts"]
        CONFIG["website/docusaurus.config.js"]
        SIDEBAR["website/sidebars.js"]
    end
    
    subgraph "Docusaurus Core Space"
        CORE["@docusaurus/core"]
        PRESET["@docusaurus/preset-classic"]
        PLUGIN_DOCS["@docusaurus/plugin-content-docs"]
        PLUGIN_REDIRECTS["@docusaurus/plugin-client-redirects"]
    end
    
    subgraph "Custom Theme Space"
        SEARCHBAR["website/src/theme/SearchBar/index.js"]
        SEARCHPAGE["website/src/theme/SearchPage/index.js"]
        ROOT["website/src/theme/Root.js"]
    end
    
    subgraph "Build & Output Space"
        BUILD["build/"]
        ALGOLIA["Algolia DocSearch API"]
        GHPAGES["GitHub Pages (pptr.dev)"]
    end
    
    DOCS --> MAT
    MAT --> PLUGIN_DOCS
    CONFIG --> CORE
    SIDEBAR --> PLUGIN_DOCS
    
    PLUGIN_DOCS --> CORE
    PLUGIN_REDIRECTS --> CORE
    PRESET --> CORE
    
    SEARCHBAR --> CORE
    SEARCHPAGE --> CORE
    ROOT --> CORE
    
    CORE --> BUILD
    BUILD --> GHPAGES
    SEARCHBAR --> ALGOLIA
    SEARCHPAGE --> ALGOLIA
```

Sources: `[website/docusaurus.config.js:1-35]`, `[website/package.json:1-53]`, `[website/materialize-docs.ts:1-246]`

---

## Docusaurus Configuration

The main site configuration is located in `website/docusaurus.config.js`, which sets site metadata, markdown hooks, redirects, and preset parameters.

### Site Metadata

| Property | Value | Purpose |
|----------|-------|---------|
| `title` | `"Puppeteer"` | Site title |
| `tagline` | `"Headless Chrome Node.js API"` | Site description |
| `url` | `"https://pptr.dev"` | Production URL |
| `baseUrl` | `"/"` | Root path |
| `organizationName` | `"puppeteer"` | GitHub organization |
| `projectName` | `"puppeteer"` | GitHub repository |

Sources: `[website/docusaurus.config.js:77-98]`

### Navigation Bar & Markdown Hooks

The configuration defines custom remark plugins such as `remarkChangelogRawHtmlAsText` to strip raw HTML from changelogs to prevent script injection [website/docusaurus.config.js:56-75](). Client-side redirects map legacy paths to current documentation URLs via `@docusaurus/plugin-client-redirects` [website/docusaurus.config.js:118-160]().

```mermaid
graph LR
    CFG["website/docusaurus.config.js"]
    REMARK["remarkChangelogRawHtmlAsText()"]
    REDIRECTS["client-redirects Plugin"]
    SIDEBAR_GEN["sidebarItemsGenerator()"]
    
    CFG --> REMARK
    CFG --> REDIRECTS
    CFG --> SIDEBAR_GEN
    
    REMARK -->|"Sanitizes"| CHANGELOG["CHANGELOG.md"]
    REDIRECTS -->|"Maps /guides/locators"| MIGRATED["/guides/page-interactions"]
    SIDEBAR_GEN -->|"Builds tree"| API_NAV["API Categories"]
```

Sources: `[website/docusaurus.config.js:56-160]`, `[website/docusaurus.config.js:168-214]`

---

## Materialization & Version Management

Before building or serving docs, `website/materialize-docs.ts` runs automatically (`npm run materialize`) [website/package.json:7-15](). It handles fetching release tags, generating combined changelogs via `mergeChangelogs`, updating supported browsers tables, and invoking Docusaurus versioning commands.

```mermaid
graph TB
    CLI["npm run materialize / materialize-docs.ts"]
    GET_REL["getRelease()"]
    EXPORT["exportRelease(ref)"]
    MERGE["writeCombinedChangelog()"]
    BROWSERS["updateSupportedBrowsers()"]
    VERSIONING["runDocusaurusVersioning()"]
    
    CLI --> GET_REL
    GET_REL --> EXPORT
    EXPORT --> MERGE
    MERGE --> BROWSERS
    BROWSERS --> VERSIONING
```

Sources: `[website/materialize-docs.ts:1-246]`, `[website/package.json:1-16]`

### Archived Version URLs

For historical versions, `getApiUrl(version)` computes GitHub blob URLs depending on the semver range, accounting for changes in API documentation file structures (`docs/api/index.md` vs `docs/api.md`) [website/docusaurus.config.js:34-42]().

Sources: `[website/docusaurus.config.js:34-42]`

---

## Algolia Search Integration

The website integrates Algolia DocSearch for full-text search across documentation pages and version tabs.

### Search Component Architecture

```mermaid
graph TB
    USER["User Input"]
    SEARCHBAR["website/src/theme/SearchBar/index.js"]
    SEARCHPAGE["website/src/theme/SearchPage/index.js"]
    ALGOLIA_CLIENT["liteClient / algoliaSearchHelper"]
    INDEX["Algolia Index (pptr)"]
    
    USER --> SEARCHBAR
    USER --> SEARCHPAGE
    SEARCHBAR --> ALGOLIA_CLIENT
    SEARCHPAGE --> ALGOLIA_CLIENT
    ALGOLIA_CLIENT --> INDEX
```

Sources: `[website/src/theme/SearchBar/index.js:1-222]`, `[website/src/theme/SearchPage/index.js:1-512]`

- **`SearchBar` (`website/src/theme/SearchBar/index.js`)**: Renders the DocSearch button, lazy-loads the modal chunk, and injects contextual language facet filters (`language:${locale}`) [website/src/theme/SearchBar/index.js:49-114]().
- **`SearchPage` (`website/src/theme/SearchPage/index.js`)**: Implements a dedicated search route using `algoliasearch-helper` and `liteClient` with support for version select lists and infinite pagination [website/src/theme/SearchPage/index.js:44-183]().

Sources: `[website/src/theme/SearchBar/index.js:49-114]`, `[website/src/theme/SearchPage/index.js:44-183]`

---

## Dynamic Sidebar Generation

Docusaurus sidebars are managed via `website/sidebars.js` [website/sidebars.js:1-113]() and dynamically organized through `sidebarItemsGenerator` in `website/docusaurus.config.js` [website/docusaurus.config.js:168-274]().

### Namespace Grouping Algorithm

```mermaid
graph TB
    ITEMS["defaultSidebarItemsGenerator()"]
    PARSE["Extract Namespace from item.label"]
    MAP["Group into Map<namespace, items[]>"]
    SORT["Sort alphabetically & isolate main item"]
    CAT["Create Category Node with Doc Link"]
    
    ITEMS --> PARSE
    PARSE --> MAP
    MAP --> SORT
    SORT --> CAT
```

Sources: `[website/docusaurus.config.js:168-214]`

The generator maps flat API items by splitting on dots (`item.label.split('.')`), grouping methods under their respective parent class or namespace (e.g., `Browser`, `BrowserContext`, `Page`, `Locator`), and sorting them logically [website/docusaurus.config.js:175-213]().

Sources: `[website/docusaurus.config.js:168-214]`, `[website/sidebars.js:1-114]`

---

## Build System and Commands

The website package utilizes SWC (`@swc/core`) and standard Docusaurus CLI scripts defined in `website/package.json` [website/package.json:1-53]().

### Available Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `npm run materialize && docusaurus start` | Runs materialization and starts local dev server |
| `build` | `npm run materialize && docusaurus build` | Materializes docs and creates production build |
| `swizzle` | `docusaurus swizzle` | Customizes theme components |
| `deploy` | `docusaurus deploy` | Deploys static build to hosting target |
| `materialize` | `node materialize-docs.ts` | Executes release extraction and doc prep |

Sources: `[website/package.json:5-16]`

---

## Key Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@docusaurus/core` | `3.10.2` | Static site generator engine |
| `@docusaurus/preset-classic` | `3.10.2` | Classic documentation preset |
| `@docsearch/react` | `5.1.1` | Algolia search UI bindings |
| `algoliasearch-helper` | `3.30.0` | Algolia query and facet helper |
| `react` / `react-dom` | `19.3.0` | UI framework |
| `@swc/core` | `1.16.13` | Speedy Web Compiler for TS/JSX |
| `semver` | `7.8.5` | Semantic version utilities |

Sources: `[website/package.json:17-40]`

---

# Page: API Documentation Generation

# API Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.browser.wsendpoint.md](docs/api/puppeteer.browser.wsendpoint.md)
- [docs/api/puppeteer.elementhandle._.md](docs/api/puppeteer.elementhandle._.md)
- [docs/api/puppeteer.elementhandle.__eval.md](docs/api/puppeteer.elementhandle.__eval.md)
- [docs/api/puppeteer.elementhandle._eval.md](docs/api/puppeteer.elementhandle._eval.md)
- [docs/api/puppeteer.elementscreenshotoptions.md](docs/api/puppeteer.elementscreenshotoptions.md)
- [docs/api/puppeteer.frame.__eval.md](docs/api/puppeteer.frame.__eval.md)
- [docs/api/puppeteer.frame._eval.md](docs/api/puppeteer.frame._eval.md)
- [docs/api/puppeteer.page.__eval.md](docs/api/puppeteer.page.__eval.md)
- [docs/api/puppeteer.page._eval.md](docs/api/puppeteer.page._eval.md)
- [docs/api/puppeteer.screenshotoptions.md](docs/api/puppeteer.screenshotoptions.md)
- [docs/contributing.md](docs/contributing.md)
- [packages/browsers/api-extractor.docs.json](packages/browsers/api-extractor.docs.json)
- [packages/browsers/api-extractor.json](packages/browsers/api-extractor.json)
- [packages/puppeteer-core/api-extractor.docs.json](packages/puppeteer-core/api-extractor.docs.json)
- [packages/puppeteer-core/api-extractor.json](packages/puppeteer-core/api-extractor.json)
- [packages/puppeteer/api-extractor.docs.json](packages/puppeteer/api-extractor.docs.json)
- [packages/puppeteer/api-extractor.json](packages/puppeteer/api-extractor.json)
- [packages/puppeteer/src/puppeteer.docs.ts](packages/puppeteer/src/puppeteer.docs.ts)
- [test-d/puppeteer-core.test-d.ts](test-d/puppeteer-core.test-d.ts)
- [test/golden-chrome/screenshot-offscreen-clip.png](test/golden-chrome/screenshot-offscreen-clip.png)
- [test/golden-firefox/screenshot-offscreen-clip.png](test/golden-firefox/screenshot-offscreen-clip.png)
- [tools/docgen/src/custom_markdown_documenter.ts](tools/docgen/src/custom_markdown_documenter.ts)
- [tools/docgen/src/docgen.ts](tools/docgen/src/docgen.ts)
- [tools/merge-changelogs.ts](tools/merge-changelogs.ts)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/materialize-docs.ts](website/materialize-docs.ts)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/theme/SearchBar/index.js](website/src/theme/SearchBar/index.js)
- [website/src/theme/SearchBar/styles.css](website/src/theme/SearchBar/styles.css)
- [website/src/theme/SearchMetadata/index.js](website/src/theme/SearchMetadata/index.js)
- [website/src/theme/SearchPage/index.js](website/src/theme/SearchPage/index.js)

</details>



## Purpose and Scope

This page documents the automated API documentation generation system that transforms TypeScript source code with JSDoc annotations into Markdown-based API reference documentation. The system extracts type information using Microsoft's API Extractor, processes it through custom Markdown documenters (`tools/docgen`), materializes docs for website hosting, and validates code examples (`tools/doctest`).

For information about the Docusaurus-based documentation website that hosts the generated API documentation, see [Docusaurus Website](#8.1). For general documentation system overview, see [Documentation System](#8).

**Sources:** [docs/contributing.md:193-199](), [tools/docgen/src/docgen.ts:11-21]()

---

## Documentation Generation Pipeline

The API documentation generation follows a multi-stage pipeline that processes TypeScript source code into versioned Markdown documentation, orchestrated by build tasks and custom tool modules.

```mermaid
graph TB
    subgraph "Source Code Space"
        TS["TypeScript Source Files<br/>packages/puppeteer-core/src/**/*.ts"]
        JSDOC["JSDoc Comments<br/>@public, @example, @deprecated"]
    end
    
    subgraph "Extraction & Docgen Code Space"
        API_EXTRACTOR["@microsoft/api-extractor"]
        DOCGEN_TS["docgen()<br/>tools/docgen/src/docgen.ts"]
        EMITTER_TS["CustomMarkdownEmitter<br/>tools/docgen/src/custom_markdown_documenter.ts"]
    end
    
    subgraph "Output Space"
        API_MODEL["temp/puppeteer-core.api.json"]
        MD_FILES["docs/api/*.md"]
    end
    
    TS --> API_EXTRACTOR
    JSDOC --> API_EXTRACTOR
    API_EXTRACTOR --> API_MODEL
    API_MODEL --> DOCGEN_TS
    DOCGEN_TS --> EMITTER_TS
    EMITTER_TS --> MD_FILES

    style TS fill:#none
    style DOCGEN_TS fill:#none
    style EMITTER_TS fill:#none
```

**Sources:** [tools/docgen/src/docgen.ts:11-21](), [tools/docgen/src/custom_markdown_documenter.ts:94-199]()

---

## Source Annotations with JSDoc

Documentation is authored directly in TypeScript source files using TSDoc/JSDoc comments. The `@public` tag determines API surface visibility, while additional tags provide metadata and executable examples.

### Key JSDoc Tags

| Tag | Purpose | Example Usage |
|-----|---------|---------------|
| `@public` | Marks API as publicly documented | Required for inclusion in docs |
| `@example` | Provides executable code examples | Validated by doctest |
| `@deprecated` | Marks deprecated APIs | Generates deprecation notices |
| `@remarks` | Additional explanatory content | Extended documentation |

**Sources:** [docs/contributing.md:200-208]()

---

## API Extractor Phase

Microsoft's API Extractor processes compiled TypeScript definitions to create a normalized API model (`.api.json`). This phase consolidates type information and enforces public API boundaries across packages like `puppeteer` and `puppeteer-core`.

**Sources:** [tools/docgen/src/docgen.ts:11-14](), [docs/contributing.md:193-199]()

---

## Custom Docgen Tool and Markdown Emitter

The `tools/docgen` package transforms API Extractor's output into Markdown files organized by namespace. It uses a customized Markdown emitter (`CustomMarkdownEmitter`) defined in `tools/docgen/src/custom_markdown_documenter.ts` to tailor outputs for Docusaurus.

```mermaid
graph LR
    subgraph "Code Entity Space"
        MODEL["ApiModel<br/>tools/docgen/src/docgen.ts"]
        DOCER["MarkdownDocumenter<br/>tools/docgen/src/custom_markdown_documenter.ts"]
        EMITTER["CustomMarkdownEmitter<br/>tools/docgen/src/custom_markdown_documenter.ts"]
    end

    subgraph "Data Transformation"
        LOAD["loadPackage(jsonPath)"]
        GEN["generateFiles()"]
        WRITE["writeNode() / writePlainText()"]
    end

    MODEL --> LOAD
    LOAD --> DOCER
    DOCER --> GEN
    GEN --> EMITTER
    EMITTER --> WRITE

    style MODEL fill:#none
    style DOCER fill:#none
    style EMITTER fill:#none
```

### Core Emitter Implementation

The `CustomMarkdownEmitter` overrides text escaping and node writing behavior to ensure markdown safety and Docusaurus compatibility:
- `getEscapedText(text: string)` escapes special characters like asterisks, backslashes, angle brackets, and curly braces [tools/docgen/src/custom_markdown_documenter.ts:95-109]().
- `writeNode(...)` handles custom node kinds such as `CustomDocNodeKind.Heading` and HTML tag formatting [tools/docgen/src/custom_markdown_documenter.ts:138-198]().

**Sources:** [tools/docgen/src/docgen.ts:11-22](), [tools/docgen/src/custom_markdown_documenter.ts:94-199]()

---

## Website Materialization and Documentation Sync

The website build pipeline materializes documentation from external sources or release tags prior to building the Docusaurus site (`website/materialize-docs.ts`). It handles changelog merging, versioning, and sanitizing Markdown comments.

### Changelog Merging

Changelogs from `puppeteer` and `puppeteer-core` are programmatically merged into a unified changelog using `mergeChangelogs` before rendering:

```typescript
export function mergeChangelogs(
  puppeteerChangelogContent: string,
  puppeteerCoreChangelogContent: string,
): string
```

**Sources:** [website/materialize-docs.ts:1-31](), [tools/merge-changelogs.ts:97-122]()

---

## Documentation Output Structure and Configuration

Generated Markdown files follow a consistent naming convention (`{package}.{class}.{member}.md`) and include Docusaurus frontmatter metadata (such as `sidebar_label`).

Docusaurus organizes these files using custom sidebar generators defined in `website/docusaurus.config.js`, grouping items by namespace (e.g., `Puppeteer`, `Browser`, `Page`, `ElementHandle`) and sorting them according to a predefined priority array.

**Sources:** [website/docusaurus.config.js:169-214](), [docs/api/puppeteer.screenshotoptions.md:1-12]()

---

## Summary

The API documentation generation system integrates TypeScript source annotations, Microsoft API Extractor, the custom `tools/docgen` package (`tools/docgen/src/docgen.ts`, `tools/docgen/src/custom_markdown_documenter.ts`), and Docusaurus website tooling (`website/materialize-docs.ts`, `website/docusaurus.config.js`) to produce accurate, versioned, and searchable API documentation.

**Sources:** [tools/docgen/src/docgen.ts:1-45](), [tools/docgen/src/custom_markdown_documenter.ts:1-209](), [website/docusaurus.config.js:1-221](), [website/materialize-docs.ts:1-216]()

---

# Page: Guides, Examples, and Operations

# Guides, Examples, and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/test/smoke-test.js](docker/test/smoke-test.js)
- [docs/api/puppeteer.puppeteernode.launch.md](docs/api/puppeteer.puppeteernode.launch.md)
- [docs/examples.md](docs/examples.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/debugging.md](docs/guides/debugging.md)
- [docs/guides/docker.md](docs/guides/docker.md)
- [docs/guides/getting-started.md](docs/guides/getting-started.md)
- [docs/guides/headless-modes.md](docs/guides/headless-modes.md)
- [docs/guides/ng-schematics.md](docs/guides/ng-schematics.md)
- [examples/README.md](examples/README.md)
- [website/sidebars.js](website/sidebars.js)

</details>



This section serves as the central hub for user-facing documentation, practical examples, operational deployment targets, and the contribution process for Puppeteer. It bridges core architectural abstractions with real-world application, offering guidance on debugging, containerization, scripting samples, and AI/WebMCP integrations. 

As a parent page, this document provides a high-level overview of operational workflows and directs users to detailed child pages for step-by-step instructions.

---

## 9.1 Troubleshooting and Deployment

Operating browser automation in production environments—such as continuous integration pipelines, cloud functions, or container clusters—requires careful handling of system dependencies, process sandboxing, and resource limits. Puppeteer provides pre-configured container images and detailed diagnostics to resolve common failures such as missing shared libraries, protocol timeouts, or crashed browser processes.

For diagnostics, developers can inspect browser stdio via configuration flags or trace pending protocol errors using internal debug interfaces [`docs/guides/debugging.md:155-166`](). For containerized deployments, official Docker images bundle Chrome for Testing alongside required system dependencies [`docs/guides/docker.md:1-7`]().

```mermaid
---
title: "Deployment and Diagnostics Flow"
---
graph TD
    A["User Request / CI Pipeline"] --> B["Docker Container Runtime"]
    B --> C["Puppeteer Launch Handler"]
    C --> D["Browser Process (Chrome/Firefox)"]
    D -- "Dump IO enabled" --> E["Node stdio console.log docs/guides/debugging.md:161-166"]
    C -- "Pending Protocol Calls" --> F["debugInfo.pendingProtocolErrors docs/guides/debugging.md:143-148"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```

Sources: `docs/guides/debugging.md:143-166`, `docs/guides/docker.md:1-7`

For details on platform-specific issues, sandboxing, and deployment targets like AWS, GCP, and Docker, see [Troubleshooting and Deployment](#9.1).

---

## 9.2 Contributing Guide

Contributing to the Puppeteer codebase involves understanding the monorepo workspace layout, TypeScript build pipelines, linting rules, and the test expectation system. Developers can utilize containerized development environments (`devcontainers`) or local npm workflows to set up, test, and submit patches.

Contributions require adherence to strict code conventions, passing quality gates in CI workflows, and updating test expectations when protocol changes affect cross-browser behavior.

Sources: `website/sidebars.js:94-94`, `docs/faq.md:3-8`

For details on setting up a development environment, code conventions, pull request processes, and review guidelines, see [Contributing Guide](#9.2).

---

## 9.3 Examples

The Puppeteer repository includes a curated set of runnable examples demonstrating core automation capabilities such as capturing screenshots, generating PDFs, configuring network proxies, and executing cross-browser scripts. Additionally, integrations like `@puppeteer/ng-schematics` provide end-to-end testing scaffolding for frameworks like Angular [`docs/guides/ng-schematics.md:1-13`].

```mermaid
---
title: "Example Execution Architecture"
---
graph LR
    A["Repository Root examples/README.md:1-25"] --> B["npm install & npm run build"]
    B --> C["Node Environment setup NODE_PATH=../"]
    C --> D["Execute Script node examples/search.js"]
    D --> E["Browser Automation Workflow"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```

Sources: `examples/README.md:1-25`, `docs/guides/ng-schematics.md:1-13`

For the complete collection of scripts covering screenshots, PDFs, proxies, and browser/extension demos, see [Examples](#9.3).

---

## 9.4 WebMCP and AI Integrations

Modern automation workflows increasingly intersect with AI assistants and standardized web tool discovery protocols. Puppeteer exposes APIs that enable Large Language Models and agents to discover, inspect, and execute browser-based tools dynamically via WebMCP and Model Context Protocol (MCP) integrations.

These capabilities allow AI agents to safely invoke browser commands, query accessibility trees, and interact with web pages using structured tool interfaces.

```mermaid
---
title: "AI and WebMCP Integration Pipeline"
---
graph TD
    A["AI Model / MCP Client"] --> B["WebMCP Protocol Layer"]
    B --> C["Tool Discovery API website/sidebars.js:61-61"]
    C --> D["Puppeteer Automation Execution"]
    D --> E["Target Browser Page docs/guides/getting-started.md:17-25"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```

Sources: `website/sidebars.js:61-61`, `docs/guides/getting-started.md:17-25`

For implementation guides, tool discovery APIs, and Model Context Protocol details, see [WebMCP and AI Integrations](#9.4).

---

# Page: Troubleshooting and Deployment

# Troubleshooting and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Herebyfile.mjs](Herebyfile.mjs)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/pack.sh](docker/pack.sh)
- [docker/test/smoke-test.js](docker/test/smoke-test.js)
- [docs/api/puppeteer.puppeteernode.launch.md](docs/api/puppeteer.puppeteernode.launch.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/debugging.md](docs/guides/debugging.md)
- [docs/guides/docker.md](docs/guides/docker.md)
- [docs/guides/getting-started.md](docs/guides/getting-started.md)
- [docs/guides/headless-modes.md](docs/guides/headless-modes.md)
- [docs/index.md](docs/index.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [tools/build_daily_comment.mjs](tools/build_daily_comment.mjs)
- [tools/download_chrome_canary.mjs](tools/download_chrome_canary.mjs)
- [tools/get_deprecated_version_range.mjs](tools/get_deprecated_version_range.mjs)
- [tools/update_browser_revision.mjs](tools/update_browser_revision.mjs)

</details>



This section covers platform-specific troubleshooting, sandboxing configurations, deployment targets such as Docker, and common runtime issues encountered when operating Puppeteer in production environments.

## Overview

Puppeteer interacts closely with native browser binaries (`chrome-headless-shell`, Chrome, or Firefox) via the Chrome DevTools Protocol (CDP) or WebDriver BiDi [README.md:8-10](). Because of this low-level interaction across distinct system processes (Node.js server code, browser client code, and browser internals), environment mismatches, missing system libraries, or restricted sandbox permissions can cause launch or runtime failures.

Sources: [docs/guides/debugging.md:9-20](), [README.md:8-10]()

## Common Problems and Troubleshooting

### Module Resolution and Cache Errors

- **`Cannot find module 'puppeteer-core/internal/...'`**: This occurs if your Node.js version is unsupported (below v14) or if you use a custom resolver such as `jest-resolve` [docs/troubleshooting.md:10-17](). Upgrading the resolver or parent tool resolves the issue.
- **`Could not find expected browser locally`**: Puppeteer downloads browsers into `~/.cache/puppeteer` using `os.homedir()` [docs/troubleshooting.md:21-24](). If the home directory is unavailable, configure `PUPPETEER_CACHE_DIR` or set `cacheDirectory` in a configuration file like `puppeteer.config.js` [docs/troubleshooting.md:25-48]().
- **Blocked Install Scripts**: Modern package managers (npm, pnpm, Yarn Berry, Bun, Deno) block dependency install scripts by default [README.md:22-24](). To fix this, run `npx puppeteer browsers install` manually or allow scripts in your package manager config [docs/troubleshooting.md:54-73]().

```mermaid
graph TD
    subgraph "Install Lifecycle"
        PackageInstall["npm install puppeteer"] --> CheckScript{"Install script allowed?"}
        CheckScript -- "No (Blocked)" --> ManualInstall["npx puppeteer browsers install"]
        CheckScript -- "Yes" --> PostInstall["Automated browser download"]
        ManualInstall --> CacheResolution["Resolve PUPPETEER_CACHE_DIR"]
        PostInstall --> CacheResolution
        CacheResolution --> LaunchBrowser["puppeteer.launch()"]
    end
```
Sources: [docs/troubleshooting.md:10-73](), [README.md:22-24]()

### Navigation and Platform Execution Failures

- **`net::ERR_BLOCKED_BY_CLIENT`**: Caused by Chrome's `HttpsFirstBalancedModeAutoEnable` security feature on remote HTTP URLs [docs/troubleshooting.md:74-86](). Disable it via launch arguments: `--disable-features=HttpsFirstBalancedModeAutoEnable` [docs/troubleshooting.md:88-96]().
- **Windows Launch and Sandbox Errors**: Windows Chrome policies or strict filesystem permissions can trigger access denied errors (`Access is denied. (0x5)`) in `sandbox_win.cc` [docs/troubleshooting.md:98-129](). Use `icacls` to grant appropriate AppContainer privileges or set `enableExtensions: true` if corporate policies enforce extensions [docs/troubleshooting.md:100-145]().
- **Linux Missing Dependencies**: Running headless Chrome on Linux distributions (Debian, Ubuntu, CentOS) frequently fails due to missing shared libraries. Verify missing dependencies using `ldd chrome | grep not` and install required packages like `libnss3`, `libgbm1`, and `libasound2` [docs/troubleshooting.md:147-232]().

Sources: [docs/troubleshooting.md:74-232]()

## Debugging Techniques

Debugging Puppeteer requires isolating whether an error originates in the Node.js server script, browser client evaluation context, or the browser executable itself [docs/guides/debugging.md:9-20]().

```mermaid
graph LR
    subgraph "Debugging Domains"
        Server["Server Code (Node.js)<br/>--inspect-brk / node"]
        Client["Client Code (Browser)<br/>page.evaluate / debugger"]
        Internal["Internal Browser Process<br/>dumpio: true / NODE_DEBUG"]
    end
```

### Diagnostic Options

- **Headless Mode Toggle**: Set `headless: false` to visually inspect what the browser renders [docs/guides/debugging.md:26-37]().
- **Slow-Mo**: Use `slowMo: 250` in `puppeteer.launch()` to slow down operations by milliseconds [docs/guides/debugging.md:39-50]().
- **Console and DevTools Interception**: Listen to `page.on('console', ...)` or set `devtools: true` combined with `debugger` statements inside `page.evaluate` [docs/guides/debugging.md:52-86]().
- **Protocol Traffic Logging**: Set `NODE_DEBUG="puppeteer:*"` to log internal protocol traffic using Node's built-in `util.debuglog` [docs/guides/debugging.md:122-138]().
- **Pending Protocol Calls**: Inspect `browser.debugInfo.pendingProtocolErrors` to track hanging asynchronous protocol requests [docs/guides/debugging.md:140-151]().
- **Browser Stdio Forwarding**: Set `dumpio: true` in `puppeteer.launch()` to stream browser process logs directly to the Node.js `stdio` [docs/guides/debugging.md:153-166]().

Sources: [docs/guides/debugging.md:9-166]()

---

## Docker Deployment Target

Deploying Puppeteer within containerized environments (such as Docker, AWS ECS, Google Cloud Run, or Kubernetes) requires packaging the correct Node.js runtime, non-root user permissions, international fonts, and system libraries required by Chrome for Testing.

### Docker Image Architecture

The official Puppeteer Docker setup uses Node.js 24 on Debian Bookworm, configures a non-root user (`pptruser`), installs localized fonts, and caches browser binaries [docker/Dockerfile:1-41]().

```mermaid
graph TB
    subgraph "Base Layer"
        NodeBase["node:24-bookworm@sha256:64af3819f9275802414d7cdc38c27e9d82bd564dec4d4da87d008255d36c63b4"]
    end
    
    subgraph "System Dependencies"
        Fonts["fonts-ipafont-gothic<br/>fonts-wqy-zenhei<br/>fonts-thai-tlwg<br/>fonts-khmeros<br/>fonts-kacst<br/>fonts-freefont-ttf"]
        SystemPackages["dbus<br/>dbus-x11"]
    end
    
    subgraph "User Setup"
        PPTRUser["pptruser<br/>UID: 10042<br/>Groups: audio,video"]
        WorkDir["/home/pptruser"]
    end
    
    subgraph "Puppeteer Packages"
        PuppeteerBrowsers["puppeteer-browsers-latest.tgz"]
        PuppeteerCore["puppeteer-core-latest.tgz"] 
        Puppeteer["puppeteer-latest.tgz"]
    end
    
    subgraph "Browser Installation"
        ChromeInstall["npx puppeteer browsers install chrome --install-deps"]
        CacheDir["PUPPETEER_CACHE_DIR=/home/pptruser/.cache/puppeteer"]
    end
    
    NodeBase --> Fonts
    NodeBase --> SystemPackages
    NodeBase --> PPTRUser
    PPTRUser --> WorkDir
    WorkDir --> PuppeteerBrowsers
    WorkDir --> PuppeteerCore
    WorkDir --> Puppeteer
    PuppeteerBrowsers --> ChromeInstall
    CacheDir --> ChromeInstall
```

Sources: [docker/Dockerfile:1-41]()

### Container Configuration Settings

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Base Image | `node:24-bookworm@sha256:64af3819f9275802414d7cdc38c27e9d82bd564dec4d4da87d008255d36c63b4` | Pinned Node.js runtime environment |
| Locale | `LANG=en_US.UTF-8` | Ensures correct character rendering in `chrome-headless-shell` |
| User UID | `PPTRUSER_UID=10042` | Runs processes under non-root security constraints |
| D-Bus Address | `DBUS_SESSION_BUS_ADDRESS=autolaunch:` | Automates D-Bus session initialization for system services |

Sources: [docker/Dockerfile:1-8]()

### Security Models and Container Runtime Flags

Containers executing Chromium require careful handling of the browser sandbox:

1. **Sandboxed Execution (Recommended)**: Run the container with the `--cap-add=SYS_ADMIN` capability to enable Chrome's kernel-level sandbox securely.
2. **No-Sandbox Mode**: If kernel capabilities cannot be elevated, launch Puppeteer with `--no-sandbox` (though less secure).

**Container Execution Example:**
```bash
docker run -i --init --rm --cap-add=SYS_ADMIN --name puppeteer-chrome puppeteer-chrome-linux node -e "`cat docker/test/smoke-test.js`"
```

Sources: [docker/test/smoke-test.js:1-17]()

---

## AWS and GCP Cloud Deployment Considerations

When deploying Puppeteer to serverless or managed cloud services (such as AWS Lambda, AWS ECS/Fargate, Google Cloud Run, or GCP Functions), specific constraints must be addressed:

- **Filesystem Read-Only Restrictions**: Serverless runtimes often feature read-only filesystems except for `/tmp`. Configure `PUPPETEER_CACHE_DIR=/tmp/.cache` so browser downloads succeed during cold starts or build phases.
- **Memory and CPU Allocation**: Headless browsers are memory-intensive. Allocate at least 1GB to 2GB of RAM per concurrent browser instance to prevent out-of-memory (OOM) crashes or abrupt tab termination (`SIGKILL`).
- **Shared Memory (`/dev/shm`)**: In Docker or ECS deployments, configure adequate shared memory (e.g., `--shm-size=2gb` or configuring ECS ephemeral storage) to prevent Chromium crash loops caused by exhaustion of shared memory buffers.

Sources: [docker/Dockerfile:35-38](), [docker/README.md:16-19]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.nvmrc](.nvmrc)
- [docs/api/puppeteer.browser.wsendpoint.md](docs/api/puppeteer.browser.wsendpoint.md)
- [docs/contributing.md](docs/contributing.md)
- [eslint.config.mjs](eslint.config.mjs)
- [tools/docgen/src/custom_markdown_documenter.ts](tools/docgen/src/custom_markdown_documenter.ts)
- [tools/docgen/src/docgen.ts](tools/docgen/src/docgen.ts)
- [tools/merge-changelogs.ts](tools/merge-changelogs.ts)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/materialize-docs.ts](website/materialize-docs.ts)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/theme/SearchBar/index.js](website/src/theme/SearchBar/index.js)
- [website/src/theme/SearchBar/styles.css](website/src/theme/SearchBar/styles.css)
- [website/src/theme/SearchMetadata/index.js](website/src/theme/SearchMetadata/index.js)
- [website/src/theme/SearchPage/index.js](website/src/theme/SearchPage/index.js)

</details>



This guide provides essential technical information for developers who want to contribute to the Puppeteer project. It covers development environment setup, devcontainer configuration, code conventions, linting standards, testing procedures, documentation generation, and the pull request workflow within the monorepo architecture.

## Development Environment Setup

### Prerequisites and Node Version

Puppeteer development requires Node.js (version 24 as specified in `[.nvmrc:1-1]()`), Git, and an environment capable of running modern TypeScript build pipelines. 

### Initial Setup and Devcontainer

You can clone the repository manually or use the provided GitHub Codespaces configuration in `[.devcontainer/devcontainer.json:1-12]()`:

```bash
git clone https://github.com/puppeteer/puppeteer.git
cd puppeteer
npm install
```

The `npm install` command automatically resolves monorepo workspace dependencies via npm workspaces.

Sources: `[.nvmrc:1-1]()`, `[.devcontainer/devcontainer.json:1-12]`, `[docs/contributing.md:18-50]()`

### Monorepo Structure and Build System

The monorepo contains multiple packages managed with [wireit](https://github.com/google/wireit) task orchestration.

```mermaid
graph TD
    RootBuild["npm run build"] --> WireitConfig["Wireit Task Graph"]
    WireitConfig --> PuppeteerCore["packages/puppeteer-core"]
    WireitConfig --> Puppeteer["packages/puppeteer"]
    WireitConfig --> Browsers["packages/browsers"]
    WireitConfig --> NgSchematics["packages/ng-schematics"]
    WireitConfig --> Docgen["tools/docgen"]
    Puppeteer --> PuppeteerCore
    Puppeteer --> Browsers
```
*Figure 1: Wireit dependency orchestration for monorepo packages.*

Sources: `[docs/contributing.md:51-88]`, `[website/package.json:1-53]()`

## Code Conventions and Standards

### Linting and Code Style

Code style is strictly enforced via ESLint and Prettier. The root configuration is defined in `[eslint.config.mjs:1-79]()`. You can run checks and formatting locally:

```bash
npm run lint
npm run format
```

```mermaid
graph TD
    SourceFiles["*.ts Source Files"] --> ESLintParser["typescript-eslint.parser"]
    ESLintParser --> FlatConfig["eslint.config.mjs"]
    FlatConfig --> PrettierCheck["eslint-plugin-prettier"]
    FlatConfig --> ImportCheck["eslint-plugin-import"]
    FlatConfig --> PuppeteerChecks["@puppeteer/eslint plugin"]
    PuppeteerChecks --> License["@puppeteer/check-license"]
    PuppeteerChecks --> Extensions["@puppeteer/extensions"]
```
*Figure 2: ESLint configuration and validation pipeline via `eslint.config.mjs`.*

Sources: `[eslint.config.mjs:1-79]`, `[docs/contributing.md:128-148]()`

## Testing Guidelines

Puppeteer uses a custom test runner built on top of Mocha, along with integration and type tests (`tsd`).

- **Unit Tests**: Run via `npm run unit` [docs/contributing.md:112-120]().
- **Integration Tests**: Run via `npm test` [docs/contributing.md:45-50]().
- **Installation Tests**: Run via `npm run test-install` [docs/contributing.md:95-96]().

```mermaid
graph TD
    TestRunner["Custom Mocha Test Runner"] --> TestFiles["test/src/*.test.ts"]
    TestFiles --> TestExpectations["test/TestExpectations.json"]
    TestFiles --> BrowserHooks["mocha-utils.ts setupTestBrowserHooks"]
    BrowserHooks --> CDPProtocol["CDP Implementation"]
    BrowserHooks --> BiDiProtocol["WebDriver BiDi Implementation"]
```
*Figure 3: Test execution architecture mapping test suites to protocol backends.*

Sources: `[docs/contributing.md:89-120]()`

## Pull Request Workflow and CI

All contributions require code review via GitHub pull requests [docs/contributing.md:121-127](). Commit messages must adhere to the Conventional Commits specification [docs/contributing.md:173-191]().

```mermaid
graph TD
    PR["GitHub Pull Request"] --> CIChecks["GitHub Actions CI"]
    CIChecks --> Lint["npm run lint"]
    CIChecks --> Build["npm run build"]
    CIChecks --> Tests["npm test"]
    CIChecks --> DocTest["npm run doctest"]
    DocTest --> Materialize["materialize-docs.ts"]
    Materialize --> Docusaurus["Docusaurus Website Build"]
```
*Figure 4: CI validation pipeline and documentation generation integration.*

Sources: `[docs/contributing.md:121-192]`, `[website/materialize-docs.ts:1-216]()`

## Documentation System

Documentation is generated from TSDoc comments using API Extractor and a custom markdown documenter [tools/docgen/src/custom_markdown_documenter.ts:1-209]().

```mermaid
graph LR
    TSFiles["TypeScript Source Files"] --> ApiExtractor["API Extractor"]
    ApiExtractor --> CustomDocgen["CustomMarkdownEmitter"]
    CustomDocgen --> MarkdownOut["docs/api/*.md"]
    MarkdownOut --> Materializer["website/materialize-docs.ts"]
    Materializer --> DocusaurusSite["Docusaurus Website"]
```
*Figure 5: Data flow for API documentation generation and materialization.*

Sources: `[tools/docgen/src/custom_markdown_documenter.ts:1-209]`, `[website/materialize-docs.ts:1-216]`

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [docs/guides/ng-schematics.md](docs/guides/ng-schematics.md)
- [examples/README.md](examples/README.md)
- [examples/block-images.js](examples/block-images.js)
- [examples/cross-browser.js](examples/cross-browser.js)
- [examples/custom-event.js](examples/custom-event.js)
- [examples/detect-sniff.js](examples/detect-sniff.js)
- [examples/pdf.js](examples/pdf.js)
- [examples/proxy.js](examples/proxy.js)
- [examples/puppeteer-in-browser/.gitignore](examples/puppeteer-in-browser/.gitignore)
- [examples/puppeteer-in-browser/index.html](examples/puppeteer-in-browser/index.html)
- [examples/puppeteer-in-browser/main.mjs](examples/puppeteer-in-browser/main.mjs)
- [examples/puppeteer-in-browser/package-lock.json](examples/puppeteer-in-browser/package-lock.json)
- [examples/puppeteer-in-browser/package.json](examples/puppeteer-in-browser/package.json)
- [examples/screenshot-fullpage.js](examples/screenshot-fullpage.js)
- [examples/screenshot.js](examples/screenshot.js)
- [examples/search.js](examples/search.js)
- [examples/webdriver-bidi.mjs](examples/webdriver-bidi.mjs)
- [packages/puppeteer-core/src/index.ts](packages/puppeteer-core/src/index.ts)
- [packages/puppeteer-core/src/puppeteer-core-browser.ts](packages/puppeteer-core/src/puppeteer-core-browser.ts)
- [website/sidebars.js](website/sidebars.js)

</details>



## Purpose and Scope

This page documents the official Puppeteer examples located in the `examples/` directory of the monorepo `[examples/README.md:1-5]()`. These examples demonstrate core capabilities including screen capturing, PDF generation, proxy routing, network interception, cross-browser automation, event bridging, and browser-side execution `[examples/README.md:3-4]`. This section provides a technical breakdown of how these examples leverage Puppeteer's APIs, detailing their implementation patterns, data flow, and underlying code entities.

---

## 1. Running Examples and Setup

Before executing any script in the `examples/` directory, dependencies must be installed and Puppeteer must be built locally so that the scripts resolve against the workspace packages rather than stale external versions `[examples/README.md:8-18]()`.

The setup procedure requires:
1. Installing workspace node modules via package manager `[examples/README.md:8-11]()`.
2. Building the project packages `[examples/README.md:14-18]()`.
3. Running individual scripts while setting the `NODE_PATH` environment variable `[examples/README.md:20-24]()`.

```bash
npm install
npm run build
NODE_PATH=../ node examples/search.js
```

```
Sources: [examples/README.md:1-24]()
```

---

## Diagram: Example Execution and Module Resolution Flow

The following diagram bridges natural language execution steps to the codebase entities involved in launching and running examples.

```mermaid
graph TD
    A["UserCommand"] -->|Runs| B["NodeRuntime"]
    B -->|ResolvesPackage| C["PuppeteerPackageNodeJS"]
    C -->|InvokesLauncher| D["PuppeteerNode"]
    D -->|SpawnsProcess| E["BrowserProcess"]
    E -->|EstablishesCDPConnection| F["CDPConnection"]
    F -->|DrivesAutomation| G["Page"]

    subgraph "Natural Language Space"
        A
    end

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
        G
    end
```

```
Sources: [examples/README.md:20-24](), [examples/search.js:12-15]()
```

---

## 2. Basic Automation and Media Generation

### Screenshots and Viewport Emulation
Basic rendering and capture tasks are demonstrated in scripts like `examples/screenshot.js` and `examples/screenshot-fullpage.js`. They utilize `puppeteer.launch()` to initialize a `Browser` instance, create a `Page` via `browser.newPage()`, navigate using `page.goto()`, and capture raster representations via `page.screenshot()` `[examples/screenshot.js:9-13]()`.

In `examples/screenshot-fullpage.js`, device emulation is applied prior to navigation by calling `page.emulate()` with predefined device descriptors from `puppeteer.devices` (e.g., `iPhone 6`), adjusting viewports, user agents, and touch behaviors dynamically `[examples/screenshot-fullpage.js:9-14]()`.

### PDF Generation
PDF exports are handled via `page.pdf()` as shown in `examples/pdf.js` `[examples/pdf.js:14-17]()`. The script configures page load completion thresholds using `waitUntil: 'networkidle2'` to ensure asynchronous resources are fully fetched before rendering the document stream `[examples/pdf.js:11-13]`.

```
Sources: [examples/screenshot.js:7-13](), [examples/screenshot-fullpage.js:7-14](), [examples/pdf.js:7-19]()
```

---

## 3. Advanced Page Interaction and Scraping

The search and extraction example in `examples/search.js` showcases sophisticated user input simulation and DOM evaluation `[examples/search.js:8-42]()`.

### Key Implementation Flow
1. **Launch & Navigation**: Initializes a `Browser` and `Page`, navigating to the target documentation portal `[examples/search.js:14-17]()`.
2. **Keyboard Simulation**: Triggers key combinations such as pressing `/` to focus search components via `page.keyboard.press()` `[examples/search.js:19-20]()`.
3. **Typing & Waiting**: Simulates typing text into input fields using `page.type()` and blocks execution until autocomplete overlays render via `page.waitForSelector()` `[examples/search.js:22-27]()`.
4. **DOM Extraction**: Executes client-side JavaScript via `page.evaluate()`, querying anchor tags and mapping text structures back to the Node.js context `[examples/search.js:35-41]()`.

```
Sources: [examples/search.js:1-44]()
```

---

## Diagram: Advanced Interaction and Evaluation Pipeline

```mermaid
graph TD
    A["UserScript"] -->|CallsPageMethod| B["Page"]
    B -->|DispatchesInputEvent| C["Keyboard"]
    C -->|SendsCDPCommand| D["CDPConnection"]
    D -->|ExecutesInTarget| E["ExecutionContext"]
    E -->|EvaluatesScript| F["DOMQuerySelector"]
    F -->|SerializesResult| G["NodeJSRuntime"]

    subgraph "Natural Language Space"
        A
    end

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
        G
    end
```

```
Sources: [examples/search.js:12-42]()
```

---

## 4. Network Control and Proxies

### Network Interception and Resource Blocking
`examples/block-images.js` demonstrates granular network manipulation by enabling request interception on a `Page` instance `[examples/block-images.js:21-28]`.

- **Interception Toggle**: `page.setRequestInterception(true)` switches the page to interception mode `[examples/block-images.js:21]()`.
- **Event Hooking**: Subscribes to the `'request'` event on the `Page` event emitter `[examples/block-images.js:22]()`.
- **Filtering**: Inspects `request.resourceType()`. If it matches `'image'`, it terminates the request via `request.abort()`; otherwise, it allows execution to proceed via `request.continue()` `[examples/block-images.js:23-27]`.

### Proxy Server Configuration
`examples/proxy.js` configures CLI arguments passed to the underlying browser executable during launch (`puppeteer.launch`) to route traffic through external proxies `[examples/proxy.js:9-18]()`.

- `--proxy-server`: Routes all HTTP/HTTPS traffic through the designated proxy endpoint `[examples/proxy.js:14]()`.
- `--proxy-bypass-list`: Configures exceptions for local loopback or specific domains `[examples/proxy.js:16]()`.

```
Sources: [examples/block-images.js:17-32](), [examples/proxy.js:7-21]()
```

---

## 5. Context Modification and Event Bridging

### Script Injection on New Documents
`examples/detect-sniff.js` injects scripts into every newly created frame before any page scripts execute by calling `page.evaluateOnNewDocument()` `[examples/detect-sniff.js:34-36]`. The helper function `sniffDetector()` defines custom getters on `window.navigator` properties (`userAgent` and `platform`) to track feature probing by client scripts `[examples/detect-sniff.js:19-32]`.

### Exposing Node Functions to the Page
`examples/custom-event.js` demonstrates bidirectional communication between the browser context and Node.js using `page.exposeFunction()` `[examples/custom-event.js:13-15]`:
- Exposes a Node.js function (`window.onCustomEvent`) inside the browser context `[examples/custom-event.js:13-15]`.
- Combines `page.evaluateOnNewDocument()` with DOM event listeners to capture custom browser events (`app-ready`) and forward their payloads back to the Node.js terminal `[examples/custom-event.js:17-30]`.

```
Sources: [examples/detect-sniff.js:17-45](), [examples/custom-event.js:7-36]()
```

---

## 6. Cross-Browser and In-Browser Demos

### Cross-Browser Execution
`examples/cross-browser.js` illustrates running automation against alternative browser runtimes such as Firefox `[examples/cross-browser.js:6-31]`. By specifying configuration options like `{ browser: 'firefox', dumpio: true }`, Puppeteer routes commands through the WebDriver BiDi or CDP protocol implementations supported by the target browser binary `[examples/cross-browser.js:21-29]`.

### In-Browser Execution
The `examples/puppeteer-in-browser/` directory contains configuration and bundling sources (`index.html`, `main.mjs`, `package.json`) demonstrating how `puppeteer-core` can be bundled with tools like Rollup to execute automation workflows directly inside web applications or Chrome extensions using browser-native WebSocket transports rather than a local Node.js process `[examples/puppeteer-in-browser/package-lock.json:1-15]()`.

```
Sources: [examples/cross-browser.js:6-31](), [examples/puppeteer-in-browser/package-lock.json:1-16]()
```

---

# Page: WebMCP and AI Integrations

# WebMCP and AI Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Herebyfile.mjs](Herebyfile.mjs)
- [README.md](README.md)
- [docs/api/puppeteer.webmcp.md](docs/api/puppeteer.webmcp.md)
- [docs/api/puppeteer.webmcp.tools.md](docs/api/puppeteer.webmcp.tools.md)
- [docs/api/puppeteer.webmcptool.execute.md](docs/api/puppeteer.webmcptool.execute.md)
- [docs/api/puppeteer.webmcptool.md](docs/api/puppeteer.webmcptool.md)
- [docs/api/puppeteer.webmcptoolcall.md](docs/api/puppeteer.webmcptoolcall.md)
- [docs/api/puppeteer.webmcptoolcallresult.md](docs/api/puppeteer.webmcptoolcallresult.md)
- [docs/api/puppeteer.webmcptoolexecuteoptions.md](docs/api/puppeteer.webmcptoolexecuteoptions.md)
- [docs/api/puppeteer.webmcptoolsaddedevent.md](docs/api/puppeteer.webmcptoolsaddedevent.md)
- [docs/api/puppeteer.webmcptoolsremovedevent.md](docs/api/puppeteer.webmcptoolsremovedevent.md)
- [docs/guides/webmcp.md](docs/guides/webmcp.md)
- [docs/index.md](docs/index.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [packages/puppeteer-core/src/cdp/WebMCP.ts](packages/puppeteer-core/src/cdp/WebMCP.ts)
- [test/src/cdp/webmcp.test.ts](test/src/cdp/webmcp.test.ts)
- [tools/build_daily_comment.mjs](tools/build_daily_comment.mjs)
- [tools/download_chrome_canary.mjs](tools/download_chrome_canary.mjs)
- [tools/get_deprecated_version_range.mjs](tools/get_deprecated_version_range.mjs)
- [tools/update_browser_revision.mjs](tools/update_browser_revision.mjs)

</details>



## Purpose and Scope

This page covers Puppeteer's integration with AI-driven browser standards and protocols, specifically focusing on the experimental **WebMCP** (Model Context Protocol for the Web) APIs and **Model Context Protocol (MCP)** server ecosystems like `chrome-devtools-mcp`. It details the internal classes, event streams, tool discovery mechanisms, execution flows, and registration patterns that bridge web pages with external AI agents and language models.

---

## 1. WebMCP Architecture and Core Abstractions

Puppeteer provides programmatic access to WebMCP-enabled pages via the `WebMCP` class attached to the `Page` object (`packages/puppeteer-core/src/cdp/WebMCP.ts:235-262`). The subsystem revolves around a few primary classes:

* **`WebMCP`**: Extends `EventEmitter` to manage tool discovery, lifecycle events (`toolsadded`, `toolsremoved`), and tool invocation interception (`toolinvoked`, `toolresponded`) [packages/puppeteer-core/src/cdp/WebMCP.ts:255-262]().
* **`WebMCPTool`**: Represents a single tool registered on a page, exposing its schema, description, location stack traces, and underlying form elements [packages/puppeteer-core/src/cdp/WebMCP.ts:26-132]().
* **`WebMCPToolCall`**: Represents an active invocation payload with a unique ID and parsed input object [packages/puppeteer-core/src/cdp/WebMCP.ts:167-202]().
* **`WebMCPToolCallResult`**: Captures execution outcomes, including completion status (`Completed`, `Canceled`), error text, outputs, or thrown exceptions [packages/puppeteer-core/src/cdp/WebMCP.ts:207-233]().

### Key Code Entities and Methods

```ts
// Example discovering and executing a WebMCP tool via page.webmcp
const tools = page.webmcp.tools();
for (const tool of tools) {
  if (tool.name === 'calculate_sum') {
    const result = await tool.execute({a: 5, b: 10}, {signal: AbortSignal.timeout(5000)});
    console.log(result.output);
  }
}
```

Sources: 
- `packages/puppeteer-core/src/cdp/WebMCP.ts:26-262` [packages/puppeteer-core/src/cdp/WebMCP.ts:26-262]()
- `docs/guides/webmcp.md:35-77` [docs/guides/webmcp.md:35-77]()

---

## 2. Tool Discovery and Registration Flow

Web pages can register tools either **imperatively** via JavaScript (`document.modelContext?.registerTool`) or **declaratively** via HTML `<form>` attributes (`toolname`, `tooldescription`, `toolautosubmit`) [test/src/cdp/webmcp.test.ts:42-67]().

### Diagram: WebMCP Tool Discovery & Execution Space Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLM/Agent Prompt"] --> B["External Model Action Request"]
    end

    subgraph "CodeEntitySpace"
        B -->|Invokes| C["WebMCPTool.execute(input, options)"]
        C -->|Calls| D["WebMCP.invokeTool(tool, input)"]
        D -->|Protocol Message| E["CDPSession"]
        E -->|CDP Command| F["Chrome Browser Runtime / WebMCP Domain"]
        F -->|Fires Event| G["WebMCP.on('toolresponded')"]
        G -->|Resolves Promise| C
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```

Sources: 
- `packages/puppeteer-core/src/cdp/WebMCP.ts:108-131` [packages/puppeteer-core/src/cdp/WebMCP.ts:108-131]()
- `test/src/cdp/webmcp.test.ts:26-102` [test/src/cdp/webmcp.test.ts:26-102]()

---

## 3. Model Context Protocol (MCP) Integration

Beyond experimental in-page WebMCP domains, Puppeteer integrates natively with the broader Model Context Protocol ecosystem via projects like [`chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) [README.md:36-40](). 

### Diagram: MCP Server Architecture

```mermaid
graph TD
    subgraph "AIClientSpace"
        H["AI Client / Claude Desktop"] -->|JSON-RPC over STDIO/HTTP| I["chrome-devtools-mcp Server"]
    end

    subgraph "PuppeteerCoreSpace"
        I -->|puppeteer.launch()| J["Browser Instance"]
        J -->|CDP / BiDi Sessions| K["CDPSession & Target Management"]
        K -->|DOM / Accessibility / WebMCP| L["Page & Frame Contexts"]
    end

    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
```

Sources: 
- `README.md:36-42` [README.md:36-42]()
- `docs/guides/webmcp.md:1-173` [docs/guides/webmcp.md:1-172]()

---

## 4. Practical Usage and Testing Patterns

To enable and verify WebMCP features in test suites or local scripts, Chrome must be launched with the appropriate feature flags [docs/guides/webmcp.md:11-18]():

```ts
const browser = await puppeteer.launch({
  args: ['--enable-features=WebMCP'],
});
const page = await browser.newPage();
```

Integration tests validate tool registration, removal events, and declarative form handle mapping (`tool.formElement`) [test/src/cdp/webmcp.test.ts:20-102](). When a tool is declared via HTML forms, `tool.formElement` resolves to an `ElementHandle<HTMLFormElement>` linked to the underlying DOM node via its `#backendNodeId` [packages/puppeteer-core/src/cdp/WebMCP.ts:88-103]().

Sources: 
- `docs/guides/webmcp.md:11-34` [docs/guides/webmcp.md:11-34]()
- `test/src/cdp/webmcp.test.ts:20-102` [test/src/cdp/webmcp.test.ts:20-102]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [docs/api/index.md](docs/api/index.md)
- [docs/api/puppeteer.elementhandle.md](docs/api/puppeteer.elementhandle.md)
- [docs/api/puppeteer.frame.md](docs/api/puppeteer.frame.md)
- [docs/api/puppeteer.page.md](docs/api/puppeteer.page.md)
- [docs/browsers-api/browsers.computesystemexecutablepath.md](docs/browsers-api/browsers.computesystemexecutablepath.md)
- [docs/guides/browser-management.md](docs/guides/browser-management.md)
- [docs/guides/cookies.md](docs/guides/cookies.md)
- [docs/guides/files.md](docs/guides/files.md)
- [docs/guides/installation.md](docs/guides/installation.md)
- [docs/guides/page-interactions.md](docs/guides/page-interactions.md)
- [docs/supported-browsers.md](docs/supported-browsers.md)
- [docs/webdriver-bidi.md](docs/webdriver-bidi.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/browsers/CHANGELOG.md](packages/browsers/CHANGELOG.md)
- [packages/browsers/package.json](packages/browsers/package.json)
- [packages/browsers/src/CLI.ts](packages/browsers/src/CLI.ts)
- [packages/ng-schematics/CHANGELOG.md](packages/ng-schematics/CHANGELOG.md)
- [packages/ng-schematics/package.json](packages/ng-schematics/package.json)
- [packages/puppeteer-core/CHANGELOG.md](packages/puppeteer-core/CHANGELOG.md)
- [packages/puppeteer-core/Herebyfile.mjs](packages/puppeteer-core/Herebyfile.mjs)
- [packages/puppeteer-core/package.json](packages/puppeteer-core/package.json)
- [packages/puppeteer-core/src/api/ElementHandle.ts](packages/puppeteer-core/src/api/ElementHandle.ts)
- [packages/puppeteer-core/src/api/Frame.ts](packages/puppeteer-core/src/api/Frame.ts)
- [packages/puppeteer-core/src/api/Page.ts](packages/puppeteer-core/src/api/Page.ts)
- [packages/puppeteer-core/src/bidi/Frame.ts](packages/puppeteer-core/src/bidi/Frame.ts)
- [packages/puppeteer-core/src/bidi/Page.ts](packages/puppeteer-core/src/bidi/Page.ts)
- [packages/puppeteer-core/src/cdp/Page.ts](packages/puppeteer-core/src/cdp/Page.ts)
- [packages/puppeteer-core/src/common/util.ts](packages/puppeteer-core/src/common/util.ts)
- [packages/puppeteer-core/src/revisions.ts](packages/puppeteer-core/src/revisions.ts)
- [packages/puppeteer-core/src/util/version.ts](packages/puppeteer-core/src/util/version.ts)
- [packages/puppeteer/CHANGELOG.md](packages/puppeteer/CHANGELOG.md)
- [packages/puppeteer/package.json](packages/puppeteer/package.json)
- [packages/testserver/package.json](packages/testserver/package.json)
- [test/CanaryTestExpectations.json](test/CanaryTestExpectations.json)
- [test/TestExpectations.json](test/TestExpectations.json)
- [test/installation/package.json](test/installation/package.json)
- [test/package.json](test/package.json)
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [versions.json](versions.json)

</details>



This wiki page provides definitions, technical explanations, architectural context, and code pointers for codebase-specific terms, jargon, abbreviations, and domain concepts used across the Puppeteer repository.

---

## 1. Protocols and Runtimes

### CDP (Chrome DevTools Protocol)
* **Definition**: The low-level protocol used by Chromium-based browsers to inspect, debug, and automate web pages.
* **Implementation**: Puppeteer communicates with CDP via JSON-over-WebSockets using `CDPSession` and protocol definitions from `devtools-protocol`.
* **Code Pointers**:
  - `packages/puppeteer-core/src/api/CDPSession.ts`
  - `packages/puppeteer-core/src/cdp/Connection.ts`
  - `packages/puppeteer-core/package.json:153-153`

### BiDi (WebDriver BiDi)
* **Definition**: The W3C standard cross-browser automation protocol combining bidirectional events with command-response capabilities. BiDi serves as Puppeteer's primary protocol layer for non-Chromium browsers (like Firefox) and modern Chromium automation.
* **Implementation**: Managed via `webdriver-bidi-protocol` and `chromium-bidi` packages, mapping Puppeteer core APIs to BiDi browsing contexts and modules.
* **Code Pointers**:
  - `packages/puppeteer-core/src/bidi/Page.ts:80-118`
  - `packages/puppeteer-core/package.json:152-155`

### CfT (Chrome for Testing)
* **Definition**: A dedicated browser channel and build of Google Chrome tailored specifically for web testing and automation use cases, shipped with predictable versioning independent of consumer auto-updates.
* **Implementation**: Downloaded, verified, and launched via the `@puppeteer/browsers` package and managed through revision mappings.
* **Code Pointers**:
  - `packages/puppeteer-core/src/revisions.ts:10-14`
  - `packages/browsers/package.json:2-4`

```mermaid
graph TD
    A["Puppeteer API User Code"] --> B["Puppeteer Core Layer"]
    B --> C["CdpPage (CDP Protocol)"]
    B --> D["BidiPage (WebDriver BiDi Protocol)"]
    C --> E["Chromium / Chrome for Testing (CfT)"]
    D --> F["Firefox / Chromium BiDi"]

    sub-graph Sources
        style A fill:none
        style B fill:none
        style C fill:none
        style D fill:none
    end
```
*Sources: `packages/puppeteer-core/src/api/Page.ts`, `packages/puppeteer-core/src/bidi/Page.ts`, `packages/puppeteer-core/src/cdp/Page.ts`*

---

## 2. Execution and Isolation

### Realm / ExecutionContext / IsolatedWorld
* **Definition**: 
  - `Realm`: An abstract representation of a global execution environment where JavaScript evaluates.
  - `ExecutionContext`: Puppeteer's high-level wrapper around a JavaScript context within a frame or worker.
  - `IsolatedWorld`: CDP-specific implementation of an isolated context (e.g., world `main` or extension content script worlds) preventing script conflicts with page code.
* **Code Pointers**:
  - `packages/puppeteer-core/src/api/Realm.ts`
  - `packages/puppeteer-core/src/cdp/IsolatedWorld.ts`
  - `packages/puppeteer-core/src/cdp/IsolatedWorlds.ts:83-83`

---

## 3. Targets and Hierarchy

### Target & TargetManager
* **Definition**: A `Target` represents a debuggable entity such as a `page`, `service_worker`, `shared_worker`, or `browser`. `TargetManager` tracks the creation, destruction, and lifecycle of targets across the browser instance.
* **Code Pointers**:
  - `packages/puppeteer-core/src/api/Target.ts`
  - `packages/puppeteer-core/src/cdp/TargetManager.ts`

```mermaid
graph TD
    A["CdpBrowser"] --> B["CdpBrowserContext"]
    B --> C["TargetManager"]
    C --> D["CdpTarget (Page)"]
    C --> E["CdpTarget (ServiceWorker)"]
    D --> F["CdpPage"]
    D --> G["CdpFrame"]

    sub-graph Sources
        style A fill:none
        style B fill:none
        style C fill:none
        style D fill:none
    end
```
*Sources: `packages/puppeteer-core/src/api/Target.ts`, `packages/puppeteer-core/src/cdp/Page.ts`*

---

## 4. Selectors and Interaction

### Locator
* **Definition**: A high-level abstraction representing a query paired with automated retry behavior, actionability checks (visibility, enabled state), and self-healing wait strategies.
* **Implementation**: Locators automatically re-query DOM elements when interactions fail due to DOM mutations or state changes.
* **Code Pointers**:
  - `packages/puppeteer-core/src/api/locators/locators.js`
  - `packages/puppeteer-core/src/api/Page.ts:115-120`

### P-selector (Puppeteer Selector)
* **Definition**: Puppeteer's custom selector engine syntax that supports querying via pseudo-classes, ARIA attributes, and custom registered query handlers (e.g., `::-puppeteer-aria(...)`).
* **Code Pointers**:
  - `packages/puppeteer-core/package.json:140-141`
  - `packages/puppeteer-core/src/common/util.ts`

---

## 5. Build and Test Infrastructure

### Wireit
* **Definition**: The task orchestration and build dependency manager used across the monorepo workspace. Wireit manages incremental builds, caching, and execution ordering in `package.json` scripts.
* **Code Pointers**:
  - `package.json:44-153`
  - `packages/puppeteer-core/package.json:47-136`

### Test Expectations
* **Definition**: Declarative configuration specifying expected test outcomes (`PASS`, `FAIL`, `SKIP`) across different operating systems, runtime parameters, and protocols (CDP vs WebDriver BiDi).
* **Implementation**: Stored in JSON format and parsed by the test runner to filter or mark known platform incompatibilities.
* **Code Pointers**:
  - `test/TestExpectations.json:1-43`
  - `test/CanaryTestExpectations.json`

```mermaid
graph TD
    A["npm run test"] --> B["Wireit Task Orchestration"]
    B --> C["Mocha Test Runner"]
    C --> D["TestExpectations.json Validation"]
    D --> E["Platform Matrix Execution (darwin/linux/win32)"]
    E --> F["Protocol Filtering (CDP / BiDi)"]

    sub-graph Sources
        style A fill:none
        style B fill:none
        style C fill:none
        style D fill:none
    end
```
*Sources: `package.json:44-153`, `test/TestExpectations.json:1-43`*