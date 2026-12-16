<!-- source: DeepWiki mcp.deepwiki.com · repo puppeteer/puppeteer · page 2 Core Architecture · fetched 2026-11-19 -->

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

