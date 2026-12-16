<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [README.md](README.md)
- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)

</details>



Rod is a high-level browser automation library for Go built directly on the Chrome DevTools Protocol (CDP). It provides programmatic control of Chrome/Chromium browsers for web automation, scraping, and testing through direct WebSocket communication with the browser, eliminating intermediary layers like Selenium.

Sources: [README.md:1-10](), [browser.go:1-8]()

## Architecture

Rod follows a layered architecture where ergonomic high-level APIs are built on top of low-level CDP primitives. Users can work at any abstraction level depending on their needs.

### Layered Architecture

```mermaid
graph TB
    subgraph "User_API_Layer"
        MustAPI["Must* Methods<br/>must.go<br/>Panic on error"]
        StandardAPI["Standard Methods<br/>Return (result, error)"]
    end
    
    subgraph "Core_Objects"
        Browser["Browser<br/>browser.go<br/>BrowserContextID<br/>client CDPClient"]
        Page["Page<br/>page.go<br/>TargetID, SessionID<br/>Mouse, Keyboard, Touch"]
        Element["Element<br/>element.go<br/>Object *proto.RuntimeRemoteObject"]
    end
    
    subgraph "Advanced_Features"
        Query["Query System<br/>query.go<br/>Element(), ElementX(), ElementR()"]
        Hijack["Request Hijacking<br/>hijack.go<br/>HijackRouter"]
        Eval["JavaScript Eval<br/>eval.go<br/>Eval(), Evaluate()"]
        Wait["Smart Waiting<br/>WaitStable(), WaitRequestIdle()"]
    end
    
    subgraph "Protocol_Layer"
        CDP["lib/cdp<br/>Client.Call()<br/>WebSocket"]
        Proto["lib/proto<br/>Type definitions<br/>Generated from CDP spec"]
    end
    
    subgraph "Browser_Management"
        Launcher["lib/launcher<br/>Launcher.Launch()<br/>Download & start browser"]
        Devices["lib/devices<br/>Device emulation profiles"]
    end
    
    MustAPI --> Browser
    StandardAPI --> Browser
    Browser --> Page
    Page --> Element
    Page --> Query
    Page --> Hijack
    Page --> Eval
    Page --> Wait
    Browser --> CDP
    Page --> CDP
    Element --> CDP
    CDP --> Proto
    Browser --> Launcher
    Page --> Devices
```

**Description**: Rod's architecture consists of layers. The **User API Layer** provides both panic-based (`Must*`) and error-returning methods. The **Core Objects** (`Browser`, `Page`, `Element`) form the primary abstraction over CDP. **Advanced Features** enhance automation capabilities. The **Protocol Layer** handles CDP communication via WebSocket. **Browser Management** handles browser binaries and device emulation.

Sources: [browser.go:32-63](), [page.go:30-73](), [element.go:16-37](), [must.go:1-8](), [lib/cdp/client.go](), [lib/launcher/launcher.go]()

### Core Object Model

```mermaid
graph TB
    Launcher["launcher.Launcher<br/>launcher.go:Launch()"]
    
    Browser["Browser<br/>browser.go<br/>• BrowserContextID<br/>• client CDPClient<br/>• event *goob.Observable"]
    
    Page["Page<br/>page.go<br/>• TargetID proto.TargetTargetID<br/>• FrameID proto.PageFrameID<br/>• SessionID proto.TargetSessionID<br/>• browser *Browser"]
    
    Element["Element<br/>element.go<br/>• page *Page<br/>• Object *proto.RuntimeRemoteObject"]
    
    Mouse["Mouse<br/>input.go<br/>• page *Page<br/>• pos *proto.Point"]
    
    Keyboard["Keyboard<br/>input.go<br/>• page *Page"]
    
    Touch["Touch<br/>input.go<br/>• page *Page"]
    
    CDPClient["cdp.Client<br/>lib/cdp/client.go<br/>• Call(ctx, sessionID, method, params)<br/>• Event() <-chan"]
    
    Launcher -->|"Launch()"| Browser
    Browser -->|"Page()"| Page
    Browser -->|"Incognito()"| Browser
    Page -->|"Element()"| Element
    Page -->|"has"| Mouse
    Page -->|"has"| Keyboard
    Page -->|"has"| Touch
    Browser -.->|"uses"| CDPClient
    Page -.->|"uses"| CDPClient
    Element -.->|"uses"| CDPClient
```

**Description**: The core object hierarchy starts with `launcher.Launcher` which starts browser processes. `Browser` represents the browser instance and creates `Page` objects. Each `Page` owns input controllers (`Mouse`, `Keyboard`, `Touch`) and queries for `Element` objects. All three main objects (`Browser`, `Page`, `Element`) communicate with Chrome via `cdp.Client`.

Sources: [browser.go:32-63](), [page.go:30-73](), [element.go:16-37](), [input.go:10-40](), [lib/launcher/launcher.go](), [lib/cdp/client.go]()

## Browser Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: "rod.New()"
    Created --> Launching: "Connect() or ControlURL()"
    Launching --> Connected: "CDPClient established"
    Connected --> PageCreated: "Page()"
    PageCreated --> ElementQuery: "Element(selector)"
    ElementQuery --> Interaction: "Click(), Input(), etc."
    Interaction --> PageCreated: "Continue automation"
    PageCreated --> Closed: "Page.Close()"
    Connected --> Disposed: "Browser.Close()"
    Disposed --> [*]
    
    note right of Launching
        launcher.Launcher handles:
        - Binary discovery
        - Download from CDN
        - Process start
        - URL extraction
    end note
    
    note right of Connected
        browser.go:148-175
        WebSocket connection
        Event stream initialized
    end note
    
    note right of PageCreated
        page.go:186-316
        Creates new tab
        Attaches CDP session
    end note
```

**Description**: The browser lifecycle starts with `rod.New()` creating a `Browser` struct. `Connect()` triggers `launcher.Launcher` to find/start the browser and extract the WebSocket URL. `cdp.Client` establishes the connection. `Page()` creates tabs via CDP commands. Pages query for elements and perform interactions. Cleanup involves closing pages and disposing the browser context.

Sources: [browser.go:65-82](), [browser.go:148-175](), [page.go:186-316](), [lib/launcher/launcher.go]()

## CDP Communication Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Page as "page.Page"
    participant Client as "cdp.Client"
    participant Proto as "proto types"
    participant Chrome as "Chrome Process"
    
    User->>Page: "Element(\"button\")"
    Page->>Page: "Eval(js.Element, selector)"
    Page->>Proto: "proto.RuntimeCallFunctionOn{}"
    Proto->>Client: "Call(ctx, sessionID, method, params)"
    Client->>Chrome: "JSON-RPC over WebSocket"
    Chrome-->>Client: "Result with ObjectID"
    Client-->>Proto: "Parse response"
    Proto-->>Page: "RuntimeRemoteObject"
    Page->>Page: "ElementFromObject(obj)"
    Page-->>User: "*Element"
```

**Description**: Rod translates high-level operations into CDP protocol calls. When `Page.Element()` is called, it evaluates JavaScript to find the element, which becomes a `proto.RuntimeCallFunctionOn` command. The `cdp.Client` sends this as JSON-RPC over WebSocket. Chrome returns a `RuntimeRemoteObject` with an `ObjectID`, which Rod wraps in an `Element` struct.

Sources: [page.go:928-954](), [eval.go:30-80](), [lib/cdp/client.go](), [lib/proto/]()

## Key Design Principles

| Principle | Implementation | Code Reference |
|-----------|---------------|----------------|
| **Direct CDP** | No intermediary like Selenium | [browser.go:239-248]() `Call()` |
| **Context Propagation** | Context flows through method chains | [page.go:33-50]() `ctx context.Context` |
| **Auto-Wait** | Elements automatically retry until ready | [query.go]() with `sleeper()` |
| **Thread-Safe** | All operations safe for concurrency | [utils.go:80-131]() `Pool[T]` |
| **Must Pattern** | Panic-based API for rapid prototyping | [must.go:1-50]() |
| **Type Safety** | Generated types from CDP spec | [lib/proto/generate]() |

Sources: [browser.go:239-248](), [page.go:33-50](), [query.go](), [utils.go:80-131](), [must.go:1-50](), [lib/proto/]()

## Main Features

### Browser Management
- **Auto-download**: Multi-host racing (Google/NPM/Playwright) for browser binaries
- **Process control**: Zombie process prevention via leakless
- **Incognito contexts**: Isolated browsing sessions

Sources: [lib/launcher/](), [browser.go:84-95]()

### Element Querying
- **CSS selectors**: `Element(selector string)`
- **XPath**: `ElementX(xpath string)`
- **Regex text matching**: `ElementR(selector, regex string)`
- **Custom JavaScript**: `ElementByJS(opts *EvalOptions)`
- **Race conditions**: `Race()` for handling multiple outcomes

Sources: [query.go](), [page.go]()

### Smart Waiting
- `WaitLoad()`: Window onload event
- `WaitStable()`: Network + DOM + Load stability
- `WaitRequestIdle()`: No active network requests
- `WaitDOMStable()`: DOM mutation detection via LCS
- `WaitInteractable()`: Element shape and coverage checks

Sources: [page.go:820-860](), [page.go:713-778](), [page.go:780-818]()

### Network Control
- **Request hijacking**: Intercept and modify HTTP requests/responses
- **Authentication**: `HandleAuth()` for HTTP basic auth
- **Cookie management**: `SetCookies()`, `GetCookies()`
- **User agent**: `SetUserAgent()` for device emulation

Sources: [hijack.go](), [browser.go:474-498](), [page.go:113-157]()

### JavaScript Evaluation
- `Eval()`: Simple evaluation with auto-await
- `Evaluate()`: Advanced options (context, promises, by-value/reference)
- `Expose()`: Expose Go functions to JavaScript
- `EvalOnNewDocument()`: Scripts that persist across navigations

Sources: [eval.go](), [page.go:879-892]()

## Entry Points

For users getting started with Rod:

1. **Basic automation**: See examples in [examples_test.go:24-63]() `Example_basic`
2. **Browser/Page/Element**: See Page 3: Core Concepts
3. **Element interaction**: See Page 3.3: Element Object
4. **Network interception**: See Page 5.1: Request Hijacking
5. **Browser setup**: See Page 7.1: Launching Browsers
6. **Error handling**: See Page 9.2: Error Handling

For API reference: https://pkg.go.dev/github.com/go-rod/rod

Sources: [README.md:1-6](), [examples_test.go]()




## Development and Testing

Rod maintains 100% code coverage through a sophisticated testing infrastructure. The test system uses a `TesterPool` to manage reusable browser instances across parallel tests, with `MockClient` for intercepting CDP calls. All CDP traffic is logged to `tmp/cdp-log/` and uploaded as CI artifacts for debugging.

For contributors, see [Development and Testing](#9) and the [contributor guide](.github/CONTRIBUTING.md).

Sources: [.github/CONTRIBUTING.md:37-122](), [README.md:25]()

## Resource Management

Rod provides `Pool[T]` helpers for managing concurrent browser and page instances:

- `NewBrowserPool(limit)`: Limits concurrent browser instances
- `NewPagePool(limit)`: Limits concurrent page instances
- `Pool.Get(create)`: Retrieves or creates an instance
- `Pool.Put(elem)`: Returns instance for reuse
- `Pool.Cleanup(fn)`: Cleanup all pooled resources

This pattern enables efficient parallel automation while controlling resource consumption.

Sources: [utils.go:80-131](), [examples_test.go:570-654]()

---

