<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · page 10 Glossary · fetched 2026-11-19 -->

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