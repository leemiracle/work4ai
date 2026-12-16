# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cspell.json](cspell.json)
- [examples_test.go](examples_test.go)
- [lib/launcher/browser.go](lib/launcher/browser.go)
- [lib/launcher/launcher.go](lib/launcher/launcher.go)
- [lib/launcher/launcher_test.go](lib/launcher/launcher_test.go)
- [lib/launcher/private_test.go](lib/launcher/private_test.go)
- [lib/launcher/url_parser.go](lib/launcher/url_parser.go)
- [lib/launcher/utils.go](lib/launcher/utils.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)
- [utils.go](utils.go)

</details>



This page provides a quick start guide for using Rod to automate browser interactions. It covers the essential operations: launching a browser, creating pages, navigating to URLs, finding elements, and performing basic interactions. For detailed information about core concepts and object relationships, see [Core Concepts](#3). For advanced features like network interception and custom wait strategies, see [Network Control](#5) and [Wait Strategies](#9.3).

## Installation

Rod is a Go library distributed as a standard Go module:

```bash
go get -u github.com/go-rod/rod
```

Rod automatically manages browser binaries. On first launch, it downloads a compatible Chromium browser to a local cache directory. No additional browser installation is required.

Sources: [lib/launcher/launcher.go:1-567](), [lib/launcher/browser.go:1-281]()

## Basic Workflow

The typical Rod automation workflow follows this pattern:

```mermaid
graph TB
    Start["Import rod package"]
    Launch["Create Launcher<br/>launcher.New()"]
    Browser["Create Browser<br/>rod.New().MustConnect()"]
    Page["Create Page<br/>browser.MustPage(url)"]
    Element["Find Element<br/>page.MustElement(selector)"]
    Interact["Interact<br/>element.MustClick()"]
    Close["Close Browser<br/>browser.MustClose()"]
    
    Start --> Launch
    Launch --> Browser
    Browser --> Page
    Page --> Element
    Element --> Interact
    Interact --> Close
```

**Workflow: Basic Rod automation flow from initialization to cleanup**

Sources: [examples_test.go:24-63](), [lib/launcher/launcher.go:46-122]()

## Launching a Browser

Rod provides two approaches to browser management: automatic and manual.

### Automatic Browser Management

The simplest approach uses default settings:

```go
browser := rod.New().MustConnect()
defer browser.MustClose()
```

This automatically:
1. Downloads a Chromium binary to `$HOME/.cache/rod/browser` (Unix) or `%APPDATA%\rod\browser` (Windows)
2. Launches the browser in headless mode
3. Establishes a CDP connection
4. Returns a connected `Browser` instance

Sources: [examples_test.go:24-29](), [must.go:49-53](), [lib/launcher/browser.go:68-74]()

### Manual Browser Configuration

For custom browser settings, use the `Launcher`:

```go
l := launcher.New().
    Headless(false).
    Devtools(true).
    Set("window-size", "1920,1080")

url := l.MustLaunch()
browser := rod.New().ControlURL(url).MustConnect()
defer browser.MustClose()
```

**Key Launcher Methods:**

| Method | Purpose | Example |
|--------|---------|---------|
| `Headless(bool)` | Toggle headless mode | `Headless(false)` |
| `RemoteDebuggingPort(int)` | Set debug port | `RemoteDebuggingPort(9222)` |
| `UserDataDir(string)` | Set profile directory | `UserDataDir("/path/to/profile")` |
| `Bin(string)` | Specify browser binary | `Bin("/usr/bin/chrome")` |
| `Set(flag, ...values)` | Set Chrome flags | `Set("proxy-server", "localhost:8080")` |

Sources: [lib/launcher/launcher.go:46-413](), [examples_test.go:68-104](), [lib/launcher/launcher_test.go:62-146]()

### Browser Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> LauncherCreated: launcher.New()
    LauncherCreated --> BinaryCheck: Launch()
    BinaryCheck --> Download: Binary missing
    BinaryCheck --> ProcessStart: Binary exists
    Download --> ProcessStart: Download complete
    ProcessStart --> URLExtract: Parse stdout
    URLExtract --> BrowserConnect: rod.New().ControlURL(url)
    BrowserConnect --> CDPHandshake: Connect()
    CDPHandshake --> BrowserReady: WebSocket established
    BrowserReady --> PageCreation: browser.Page()
    PageCreation --> InUse: Page ready
    InUse --> Cleanup: browser.Close()
    Cleanup --> [*]
```

**Diagram: Browser lifecycle from launcher initialization to cleanup**

Sources: [lib/launcher/launcher.go:420-479](), [browser.go:1-50]()

## Creating and Navigating Pages

### Page Creation

Create a new page (browser tab):

```go
page := browser.MustPage("https://github.com")
```

The URL is optional. Omitting it or passing an empty string navigates to `about:blank`:

```go
page := browser.MustPage()  // Opens about:blank
```

Sources: [must.go:67-73](), [page.go:170-191]()

### Navigation Methods

| Method | Description | Wait Behavior |
|--------|-------------|---------------|
| `MustNavigate(url)` | Navigate to URL | Returns after HTTP header received |
| `MustWaitLoad()` | Wait for window.onload | Waits for full page load |
| `MustWaitStable()` | Wait for page stability | Waits for network idle + DOM stable |
| `MustNavigateBack()` | History back | Immediate |
| `MustNavigateForward()` | History forward | Immediate |
| `MustReload()` | Reload page | Waits for navigation |

Common pattern:

```go
page.MustNavigate("https://github.com").MustWaitLoad()
```

Sources: [must.go:230-264](), [page.go:170-238](), [examples_test.go:32-33]()

### Page State Management

```mermaid
graph LR
    Blank["about:blank<br/>Empty page"]
    Loading["Loading<br/>HTTP request sent"]
    DOMContentLoaded["DOMContentLoaded<br/>DOM parsed"]
    Load["Load<br/>window.onload fired"]
    Stable["Stable<br/>Network idle + DOM stable"]
    
    Blank -->|"MustNavigate(url)"| Loading
    Loading -->|"DOMContentLoaded event"| DOMContentLoaded
    DOMContentLoaded -->|"Load event"| Load
    Load -->|"WaitRequestIdle + WaitDOMStable"| Stable
```

**Diagram: Page lifecycle states during navigation**

Sources: [page.go:708-860](), [must.go:427-453]()

## Finding Elements

Rod provides multiple selector strategies to locate elements on a page.

### CSS Selectors

The most common method uses CSS selectors via `MustElement`:

```go
// Find single element
element := page.MustElement("#username")

// Find multiple elements
elements := page.MustElements(".item")
```

Sources: [must.go:580-613](), [query.go:1-50]()

### XPath Selectors

Use `MustElementX` for XPath queries:

```go
element := page.MustElementX("//button[@type='submit']")
```

Sources: [must.go:594-599](), [query.go:100-150]()

### Text Content Matching

Use `MustElementR` to find elements by text content with regex:

```go
// Find element containing "Submit"
element := page.MustElementR("button", "Submit")

// Case-insensitive regex
element := page.MustElementR("a", "(?i)sign in")
```

Sources: [must.go:587-592](), [examples_test.go:41]()

### JavaScript Evaluation

Use `MustElementByJS` for custom JavaScript logic:

```go
element := page.MustElementByJS(`() => document.querySelector('.custom')`)
```

Sources: [must.go:601-606]()

### Selector Methods Comparison

```mermaid
graph TB
    Page["Page Object"]
    
    subgraph "Selector Methods"
        CSS["MustElement(selector)<br/>CSS selector"]
        XPath["MustElementX(xpath)<br/>XPath query"]
        Regex["MustElementR(selector, regex)<br/>Text matching"]
        JS["MustElementByJS(js)<br/>Custom JavaScript"]
    end
    
    Element["Element Object"]
    NotFound["ElementNotFoundError"]
    
    Page --> CSS
    Page --> XPath
    Page --> Regex
    Page --> JS
    
    CSS --> Element
    XPath --> Element
    Regex --> Element
    JS --> Element
    
    CSS -.timeout.-> NotFound
    XPath -.timeout.-> NotFound
    Regex -.timeout.-> NotFound
    JS -.timeout.-> NotFound
```

**Diagram: Element query methods and their outcomes**

Sources: [query.go:1-200](), [must.go:580-627]()

## Interacting with Elements

Once an element is found, Rod provides methods for common interactions.

### Basic Interactions

| Method | Description | Use Case |
|--------|-------------|----------|
| `MustClick()` | Click element | Buttons, links |
| `MustInput(text)` | Type text | Text inputs |
| `MustSelect(values)` | Select options | Dropdowns |
| `MustCheck()` | Check checkbox | Checkboxes |
| `MustUncheck()` | Uncheck checkbox | Checkboxes |

Example interaction flow:

```go
page.MustElement("#username").MustInput("user123")
page.MustElement("#password").MustInput("pass456").MustType(input.Enter)
page.MustElement("#remember-me").MustCheck()
page.MustElement("button[type='submit']").MustClick()
```

Sources: [must.go:679-760](), [element.go:1-500]()

### Keyboard and Mouse Control

For advanced input simulation:

```go
// Keyboard shortcuts
page.Keyboard.MustType(input.Slash)  // Trigger search
page.Keyboard.MustType(input.Enter)  // Submit

// Mouse operations
page.Mouse.MustMoveTo(100, 200)
page.Mouse.MustClick(proto.InputMouseButtonLeft)
page.Mouse.MustScroll(0, 100)  // Scroll down
```

Sources: [examples_test.go:34-38](), [must.go:649-697](), [input.go:1-200]()

### Element State Methods

```go
// Get element properties
text := element.MustText()
html := element.MustHTML()
visible := element.MustVisible()
enabled := element.MustInteractable()

// Get attributes
href := element.MustAttribute("href")
value := element.MustProperty("value")
```

Sources: [must.go:761-836](), [element.go:200-400]()

### Interaction Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Page as "Page Object"
    participant Element as "Element Object"
    participant CDP as "CDP Protocol"
    participant Browser as "Browser Process"
    
    User->>Page: MustElement("#btn")
    Page->>CDP: DOM.querySelector
    CDP->>Browser: Find element
    Browser-->>CDP: NodeId/ObjectId
    CDP-->>Page: RemoteObject
    Page-->>User: Element
    
    User->>Element: MustClick()
    Element->>Element: WaitInteractable()
    Element->>CDP: Input.dispatchMouseEvent
    CDP->>Browser: Simulate click
    Browser-->>CDP: Success
    CDP-->>Element: Response
    Element-->>User: Return
```

**Diagram: Interaction flow from element query to click execution**

Sources: [element.go:1-600](), [page.go:1007-1061](), [query.go:1-300]()

## Evaluating JavaScript

Rod allows executing JavaScript in the page context.

### Basic Evaluation

```go
// Execute JavaScript
result := page.MustEval(`() => document.title`)
title := result.String()

// With parameters
sum := page.MustEval(`(a, b) => a + b`, 1, 2).Int()
fmt.Println(sum)  // 3
```

Sources: [examples_test.go:49-53](), [must.go:486-491]()

### Element Context Evaluation

When evaluating on an element, `this` refers to that element:

```go
element := page.MustElement("button")
text := element.MustEval(`() => this.innerText`).String()
```

Sources: [examples_test.go:55-56]()

### Evaluation Options

```go
// Return by value (default)
result := page.MustEval(`() => ({key: "value"})`)
json := result.Get("key").String()

// Return by object reference
obj := page.MustEvaluate(rod.Eval(`() => Math.random`).ByObject())
random := page.MustEval(`f => f()`, obj).Num()
```

Sources: [eval.go:1-200](), [examples_test.go:538-547]()

## Error Handling

Rod provides two error handling patterns: panic-based (Must*) and error-return.

### Must* Pattern (Panic on Error)

The `Must*` methods panic on error, enabling fluent chaining:

```go
page.
    MustNavigate("https://github.com").
    MustWaitLoad().
    MustElement("input").
    MustInput("search").
    MustClick()
```

Use `rod.Try` to catch panics:

```go
err := rod.Try(func() {
    page.MustElement("button").MustClick()
})
if err != nil {
    log.Println("Error:", err)
}
```

Sources: [examples_test.go:186-214](), [must.go:1-40](), [utils.go:184-194]()

### Error Return Pattern

For production code, use error-returning variants:

```go
element, err := page.Element("button")
if err != nil {
    return err
}

err = element.Click(proto.InputMouseButtonLeft, 1)
if err != nil {
    return err
}
```

Sources: [examples_test.go:201-213]()

### Common Error Types

| Error Type | Trigger | Recovery |
|------------|---------|----------|
| `ElementNotFoundError` | Element not found within timeout | Check selector, increase timeout |
| `EvalError` | JavaScript evaluation failed | Check JS syntax |
| `NavigationError` | Navigation failed (404, 500, etc.) | Check URL, handle status codes |
| `context.DeadlineExceeded` | Operation timeout | Increase timeout with `Timeout()` |

Sources: [error.go:1-100](), [examples_test.go:171-184]()

## Timeouts and Context

Control operation timeouts using context:

```go
// Set 5-second timeout for all chained operations
page.Timeout(5 * time.Second).
    MustNavigate("https://github.com").
    MustElement("input")

// Cancel timeout for subsequent operations
page.CancelTimeout().MustElement("button")
```

Sources: [examples_test.go:112-145](), [page.go:199-204]()

## Complete Example

```go
package main

import (
    "github.com/go-rod/rod"
    "github.com/go-rod/rod/lib/input"
)

func main() {
    // Launch browser
    browser := rod.New().MustConnect()
    defer browser.MustClose()
    
    // Create page and navigate
    page := browser.MustPage("https://github.com").MustWaitStable()
    
    // Trigger search with hotkey
    page.Keyboard.MustType(input.Slash)
    
    // Input search query
    page.MustElement("#query-builder-test").
        MustInput("git").
        MustType(input.Enter)
    
    // Get result text
    text := page.MustElementR("span", "most widely used").MustText()
    println(text)
}
```

Sources: [examples_test.go:24-63]()

## Browser Object Lifecycle

```mermaid
graph TB
    NewBrowser["rod.New()<br/>Create Browser struct"]
    Connect["MustConnect()<br/>Establish CDP connection"]
    CreatePage["MustPage(url)<br/>Create new tab"]
    Operations["Page operations<br/>Navigate, interact"]
    ClosePage["page.MustClose()<br/>Close tab"]
    CloseBrowser["browser.MustClose()<br/>Terminate process"]
    
    NewBrowser --> Connect
    Connect --> CreatePage
    CreatePage --> Operations
    Operations --> ClosePage
    ClosePage --> CreatePage
    Operations --> CloseBrowser
    ClosePage --> CloseBrowser
```

**Diagram: Browser object lifecycle showing creation, usage, and cleanup phases**

Sources: [browser.go:1-200](), [must.go:49-58]()

## Next Steps

After mastering basic operations, explore:

- **[Core Concepts](#3)**: Deep dive into Browser, Page, and Element object models
- **[User Input Simulation](#4)**: Advanced keyboard, mouse, and touch interactions
- **[Network Control](#5)**: Request hijacking and response mocking
- **[Wait Strategies](#9.3)**: Custom waiting logic for complex page states
- **[Development Helpers](#9.4)**: Debugging tools and tracing features

For production deployments, see:

- **[Browser Management](#7)**: Browser binary management and configuration
- **[Resource Pooling](#9.5)**: Managing concurrent browser/page instances
- **[Error Handling](#9.2)**: Comprehensive error handling strategies

Sources: [examples_test.go:1-691]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [element.go](element.go)
- [element_test.go](element_test.go)
- [error.go](error.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)

</details>



This page explains the fundamental object model of Rod and the relationships between the three core objects: `Browser`, `Page`, and `Element`. These objects form the primary abstraction layer for browser automation.

For detailed information about specific operations on each object type, see:
- Browser lifecycle and configuration: [Browser Object](#3.1)
- Page navigation and interaction: [Page Object](#3.2)
- DOM element manipulation: [Element Object](#3.3)
- JavaScript execution contexts: [JavaScript Evaluation](#3.4)
- Element selection mechanisms: [Query System](#3.5)

## Object Model Overview

Rod's architecture is built around three primary object types that form a hierarchical relationship:

```mermaid
graph TB
    Browser["Browser<br/>BrowserContextID<br/>client: CDPClient<br/>states: sync.Map"]
    Page["Page<br/>TargetID<br/>FrameID<br/>SessionID<br/>browser: *Browser"]
    Element["Element<br/>Object: RuntimeRemoteObject<br/>page: *Page"]
    
    Browser -->|"creates via<br/>Page()"| Page
    Page -->|"queries via<br/>Element()"| Element
    
    Element -->|"belongs to"| Page
    Page -->|"belongs to"| Browser
    
    subgraph "Input Controllers"
        Mouse["Mouse"]
        Keyboard["Keyboard"]
        Touch["Touch"]
    end
    
    Page -->|"contains"| Mouse
    Page -->|"contains"| Keyboard
    Page -->|"contains"| Touch
    
    CDPClient["CDP Client<br/>WebSocket"]
    Proto["proto.Event<br/>proto.Request"]
    
    Browser -.->|"calls"| CDPClient
    Page -.->|"calls"| CDPClient
    Element -.->|"calls"| CDPClient
    
    CDPClient -.->|"uses"| Proto
```

**Diagram 1: Core Object Hierarchy and Dependencies**

Sources: [browser.go:32-63](), [page.go:30-73](), [element.go:26-37]()

## Browser Object Fundamentals

The `Browser` object is the root of the automation hierarchy and represents a browser instance connected via the Chrome DevTools Protocol.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Connection Management | Establishes and maintains WebSocket connection to browser |
| Page Creation | Creates new tabs/windows via `Page()` method |
| Browser-wide State | Stores CDP call history in `states` field |
| Event Distribution | Publishes events to all pages via `event` observable |
| Incognito Contexts | Creates isolated browser contexts via `Incognito()` |

### Core Fields

```
type Browser struct {
    BrowserContextID  proto.BrowserBrowserContextID  // Incognito context ID
    client            CDPClient                       // WebSocket client
    event             *goob.Observable                // Event stream
    states            *sync.Map                       // CDP call cache
    targetsLock       *sync.Mutex                     // Page creation lock
    ctx               context.Context                 // Cancellation context
    sleeper           func() utils.Sleeper            // Retry strategy
}
```

Sources: [browser.go:32-63](), [browser.go:146-175]()

### Browser Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: rod.New()
    Created --> Connected: Connect()
    Connected --> Ready: TargetSetDiscoverTargets
    Ready --> Creating: Page()
    Creating --> Ready: Page created
    Ready --> Closed: Close()
    Closed --> [*]
    
    note right of Created
        Browser{
            controlURL: ""
            client: nil
        }
    end note
    
    note right of Connected
        client: CDPClient
        event: Observable
    end note
```

**Diagram 2: Browser State Transitions**

Sources: [browser.go:146-175](), [browser.go:177-183]()

## Page Object Fundamentals

The `Page` object represents a single browser tab, window, or iframe. It maintains session-specific state and provides the primary interface for page interactions.

### Identity Triplet

Each page is uniquely identified by three IDs:

| ID Type | Purpose | Scope |
|---------|---------|-------|
| `TargetID` | Identifies the remote page | Browser-wide, stable |
| `FrameID` | Identifies JavaScript execution context | Page-specific, changes on navigation |
| `SessionID` | Identifies CDP attachment session | Session-specific, for event filtering |

### Core Components

```mermaid
graph TB
    Page["Page<br/>TargetID, FrameID, SessionID"]
    
    subgraph "Input Systems"
        Mouse["Mouse<br/>position tracking<br/>button state"]
        Keyboard["Keyboard<br/>key state<br/>modifiers"]
        Touch["Touch<br/>touch points"]
    end
    
    subgraph "Execution Context"
        JSCtx["jsCtxID<br/>RuntimeExecutionContextId<br/>cached per frame"]
        Helpers["helpers map<br/>cached helper functions"]
    end
    
    subgraph "Page State"
        Event["event: Observable<br/>filtered by SessionID"]
        Root["root: *Page<br/>top-level page"]
        Element["element: *Element<br/>iframe only"]
    end
    
    Page --> Mouse
    Page --> Keyboard
    Page --> Touch
    Page --> JSCtx
    Page --> Helpers
    Page --> Event
    Page --> Root
    Page --> Element
```

**Diagram 3: Page Internal Structure**

Sources: [page.go:30-73](), [page.go:75-97]()

### Page vs Iframe

Pages can represent either top-level tabs or iframe contexts:

```
Top-level Page:
  - element == nil
  - root == self
  - FrameID == TargetID

Iframe Page:
  - element != nil (parent frame element)
  - root == top-level page
  - FrameID != TargetID
```

Sources: [page.go:84-87](), [element.go:458-471]()

## Element Object Fundamentals

The `Element` object is a lightweight wrapper around a Chrome DevTools Protocol `RuntimeRemoteObject`, representing a DOM node.

### Core Structure

```
type Element struct {
    Object   *proto.RuntimeRemoteObject  // CDP remote object reference
    page     *Page                       // Owning page
    ctx      context.Context             // Cancellation context
    sleeper  func() utils.Sleeper        // Retry strategy
}
```

### Remote Object Identity

Elements are identified by `ObjectID` in the CDP protocol:

```
RuntimeRemoteObject {
    ObjectID: "1234567890.1.2"  // Unique object reference
    Description: "<button>"      // Human-readable description
}
```

**Important:** `ObjectID` becomes invalid when:
- Page is navigated
- Page is reloaded
- Element is removed from DOM
- Object is explicitly released via `Release()`

Sources: [element.go:26-37](), [element.go:743-745]()

### Element Lifecycle and Validity

```mermaid
stateDiagram-v2
    [*] --> Created: page.Element()
    Created --> Valid: ObjectID assigned
    Valid --> Invalid: Page navigation
    Valid --> Invalid: Element.Remove()
    Valid --> Invalid: Page.Release()
    Invalid --> [*]
    
    note right of Valid
        Can call methods:
        - Click(), Text()
        - Attribute(), Property()
    end note
    
    note right of Invalid
        Method calls fail with:
        - cdp.ErrObjNotFound
        - context.Canceled
    end note
```

**Diagram 4: Element Validity States**

Sources: [element.go:794-805](), [page.go:999-1005]()

## Object Relationships and Communication

### Hierarchical Ownership

```mermaid
graph TB
    B[Browser]
    P1[Page 1]
    P2[Page 2]
    E1[Element A]
    E2[Element B]
    E3[Element C]
    
    B -->|owns| P1
    B -->|owns| P2
    P1 -->|owns| E1
    P1 -->|owns| E2
    P2 -->|owns| E3
    
    E1 -.->|"references via<br/>page field"| P1
    E2 -.->|"references via<br/>page field"| P1
    E3 -.->|"references via<br/>page field"| P2
    
    P1 -.->|"references via<br/>browser field"| B
    P2 -.->|"references via<br/>browser field"| B
```

**Diagram 5: Object Ownership Hierarchy**

Sources: [browser.go:263-316](), [page.go:94-97](), [element.go:49-52]()

### CDP Communication Path

All three core objects implement the `proto.Client` interface to send CDP commands:

```mermaid
sequenceDiagram
    participant Element
    participant Page
    participant Browser
    participant CDPClient
    participant Chrome
    
    Element->>Page: Call(ctx, sessionID, method, params)
    Page->>Browser: Call(ctx, sessionID, method, params)
    Browser->>CDPClient: Call(ctx, sessionID, method, params)
    CDPClient->>Chrome: WebSocket JSON-RPC
    Chrome-->>CDPClient: Response
    CDPClient-->>Browser: []byte
    Browser->>Browser: states.Store(method, params)
    Browser-->>Page: []byte
    Page-->>Element: []byte
```

**Diagram 6: CDP Communication Flow**

Sources: [browser.go:239-248](), [page.go:1007-1010](), [element.go:722-725]()

### State Caching Strategy

The `Browser.states` field stores CDP command history because the protocol lacks query APIs for certain states:

```
Example: Mouse Position
  - CDP has Input.dispatchMouseEvent to SET position
  - CDP has NO command to GET current position
  - Solution: Browser.states caches last dispatchMouseEvent params
  
LoadState() checks if a command was previously called:
  if states.Load(sessionID + method) -> params exist
```

Sources: [browser.go:62-63](), [states.go:1-52]()

## Shared Patterns Across Objects

### Context Propagation

All three objects support context-based cancellation and timeouts:

| Method | Purpose |
|--------|---------|
| `Context(ctx)` | Returns clone with new context |
| `Timeout(d)` | Returns clone with timeout context |
| `WithCancel()` | Returns clone with cancellable context |
| `CancelTimeout()` | Returns clone without timeout |

The context chain flows: `Browser.ctx` → `Page.ctx` → `Element.ctx`

Sources: [context.go:1-107]()

### Error Handling via Must Pattern

Each object has dual API patterns:

```
Standard API (returns error):
  page.Navigate(url) error
  element.Click(button, count) error

Must API (panics on error):
  page.MustNavigate(url) *Page
  element.MustClick() *Element
```

The panic function is customizable via `WithPanic(fail)`:

```go
browser.WithPanic(func(v interface{}) {
    // Custom panic handler
    log.Fatal(v)
})
```

Sources: [must.go:27-48](), [must.go:172-178](), [must.go:726-732]()

### Sleeper Pattern for Retries

All objects support configurable retry strategies via the `Sleeper` interface:

```
type Sleeper func(context.Context) error

DefaultSleeper = utils.BackoffSleeper(100ms, 30s, nil)

Common patterns:
  page.Sleeper(rod.NotFoundSleeper)  // Fail immediately
  page.Sleeper(utils.NewCountSleeper(3))  // Retry 3 times
```

Sources: [browser.go:44](), [page.go:57](), [element.go:34](), [sleeper.go:1-43]()

## Event System Architecture

### Event Flow and Filtering

Events flow from the browser through pages based on `SessionID`:

```mermaid
graph LR
    Chrome["Chrome Browser"]
    CDPClient["CDP Client"]
    BrowserEvent["Browser.event<br/>Observable"]
    PageEvent1["Page1.event<br/>Observable"]
    PageEvent2["Page2.event<br/>Observable"]
    
    Chrome -->|"WebSocket<br/>events"| CDPClient
    CDPClient -->|"publish<br/>all events"| BrowserEvent
    BrowserEvent -->|"filter by<br/>SessionID==P1"| PageEvent1
    BrowserEvent -->|"filter by<br/>SessionID==P2"| PageEvent2
```

**Diagram 7: Event Distribution**

Sources: [browser.go:438-454](), [page.go:1039-1061]()

### Event Subscription

Each object provides event subscription methods:

```
Browser.EachEvent(callbacks...)  // All browser events
Page.EachEvent(callbacks...)     // Events for this page only
Page.WaitEvent(event)            // Wait for specific event once
```

Example callback signature:
```go
func(e *proto.PageFrameNavigated) bool {
    // Return true to stop waiting
}
```

Sources: [browser.go:319-411](), [page.go:683-691]()

## Object Lifecycle Cleanup

### Cleanup Responsibilities

| Object | Cleanup Trigger | Actions |
|--------|----------------|---------|
| `Browser` | `Close()` | Close all pages, disconnect CDP |
| `Page` | `Close()` | Cancel context, fire `TargetDetachedFromTarget` |
| `Element` | `Release()` | Free CDP remote object reference |

### Page Cleanup Sequence

```mermaid
sequenceDiagram
    participant User
    participant Page
    participant Browser
    participant Chrome
    
    User->>Page: Close()
    Page->>Browser: PageClose CDP command
    Chrome-->>Browser: PageJavascriptDialogClosed (if beforeunload)
    alt Dialog accepted
        Chrome-->>Browser: TargetTargetDestroyed
        Page->>Page: cleanupStates()<br/>sessionCancel()
        Page-->>User: nil
    else Dialog rejected
        Page-->>User: PageCloseCanceledError
    end
```

**Diagram 8: Page Close with beforeunload Hook**

Sources: [page.go:316-363]()

## Protocol Interface Implementation

All three objects implement `proto.Client`, `proto.Contextable`, and (for Page/Element) `proto.Sessionable`:

```
proto.Client interface:
  Call(ctx, sessionID, method, params) ([]byte, error)

proto.Contextable interface:
  GetContext() context.Context

proto.Sessionable interface:
  GetSessionID() proto.TargetSessionID
```

This allows CDP commands to be called directly on any object:

```go
proto.PageNavigate{URL: "https://example.com"}.Call(page)
proto.DOMGetContentQuads{ObjectID: el.id()}.Call(element)
proto.BrowserGetVersion{}.Call(browser)
```

Sources: [browser.go:26-30](), [page.go:23-28](), [element.go:19-24]()

---

**Summary**

Rod's core object model consists of three hierarchical objects:
- **Browser**: Connection manager and page factory
- **Page**: Tab/iframe representation with input controllers
- **Element**: DOM node wrapper with CDP remote object reference

These objects share common patterns for context management, error handling, and retry logic while providing a clean abstraction over the Chrome DevTools Protocol.

---

# Page: Browser Object

# Browser Object

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [cspell.json](cspell.json)
- [lib/launcher/browser.go](lib/launcher/browser.go)
- [lib/launcher/launcher.go](lib/launcher/launcher.go)
- [lib/launcher/launcher_test.go](lib/launcher/launcher_test.go)
- [lib/launcher/private_test.go](lib/launcher/private_test.go)
- [lib/launcher/url_parser.go](lib/launcher/url_parser.go)
- [lib/launcher/utils.go](lib/launcher/utils.go)

</details>



## Purpose and Scope

The `Browser` object is the root object in Rod's automation hierarchy. It represents a connection to a browser instance (Chrome/Chromium) via the Chrome DevTools Protocol (CDP). The Browser manages browser-level operations including creating and tracking pages (tabs), handling incognito contexts, subscribing to browser-wide events, managing cookies, and controlling downloads.

For information about individual pages/tabs, see [Page Object](#2.2). For browser launch and process management, see [Launching Browsers](#6.1). For low-level CDP communication details, see [CDP Communication](#7).

---

## Browser Lifecycle

### Creating a Browser Instance

The `rod.New()` function creates a new Browser instance with default configuration:

```go
browser := rod.New()
```

**Default Configuration:**
- Context: `context.Background()`
- Sleeper: `DefaultSleeper` for retry logic
- Default device emulation: `devices.LaptopWithMDPIScreen.Landscape()`
- Logger: `DefaultLogger`
- Slow motion: Configured via `defaults.Slow`
- Trace mode: Configured via `defaults.Trace`

The Browser instance is initially disconnected and must call `Connect()` to establish a connection.

**Sources:** [browser.go:69-82]()

### Connecting to a Browser

The `Connect()` method establishes a WebSocket connection to the browser:

```go
err := browser.Connect()
```

**Connection Behavior:**

| Scenario | Behavior |
|----------|----------|
| No `ControlURL` set | Auto-launches local browser using launcher |
| `ControlURL` set | Connects to existing browser at that URL |
| `Client` already set | Uses the provided CDP client directly |

The connection process:
1. If no client exists, either launches a new browser or connects to `controlURL`
2. Creates CDP client via `cdp.StartWithURL()`
3. Initializes browser event stream
4. Enables target discovery via `TargetSetDiscoverTargets`
5. Optionally starts monitor UI if configured

**Sources:** [browser.go:148-175]()

---

## Browser Architecture

### Browser Object Structure

```mermaid
graph TB
    Browser["Browser
    • BrowserContextID
    • ctx (context)
    • client (CDPClient)
    • event (Observable)
    • states (sync.Map)
    • defaultDevice"]
    
    CDPClient["CDPClient
    WebSocket Connection
    to Browser Process"]
    
    EventStream["Event Observable
    Browser-level events
    from CDP"]
    
    Pages["Pages (Tabs)
    • page1: *Page
    • page2: *Page
    • pageN: *Page"]
    
    StateMap["States Map
    Tracks CDP call history
    (mouse position, etc)"]
    
    Browser --> CDPClient
    Browser --> EventStream
    Browser --> Pages
    Browser --> StateMap
    
    CDPClient --> ChromeProcess["Chrome/Chromium Process"]
    EventStream --> CDPClient
    Pages --> CDPClient
```

**Browser struct fields:**

- `BrowserContextID`: Identifies incognito context (empty for default)
- `ctx`: Context for cancellation and timeouts
- `client`: CDP client for protocol communication
- `event`: Observable stream of browser events
- `states`: Map storing previous CDP call states
- `defaultDevice`: Default device emulation for new pages
- `logger`: Custom logger for tracing
- `slowMotion`: Delay for human-like input simulation
- `trace`: Enable visual input tracing
- `monitor`: Address for debug monitor UI

**Sources:** [browser.go:32-63](), [browser.go:26-30]()

### Connection Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Browser as "Browser"
    participant Launcher as "launcher.Launcher"
    participant CDPClient as "cdp.Client"
    participant Chrome as "Chrome Process"
    
    User->>Browser: rod.New()
    activate Browser
    Browser-->>User: *Browser
    deactivate Browser
    
    User->>Browser: Connect()
    activate Browser
    
    alt No controlURL set
        Browser->>Launcher: New().Launch()
        activate Launcher
        Launcher->>Chrome: Start process
        Chrome-->>Launcher: WebSocket URL
        Launcher-->>Browser: WS URL
        deactivate Launcher
    end
    
    Browser->>CDPClient: StartWithURL(url)
    activate CDPClient
    CDPClient->>Chrome: WebSocket Handshake
    Chrome-->>CDPClient: Connected
    CDPClient-->>Browser: *Client
    deactivate CDPClient
    
    Browser->>Browser: initEvents()
    Browser->>Chrome: Target.setDiscoverTargets
    
    Browser-->>User: nil (success)
    deactivate Browser
```

**Sources:** [browser.go:148-175](), [browser.go:438-454]()

---

## Page Management

### Creating Pages

The `Page()` method creates a new browser tab:

```go
page, err := browser.Page(proto.TargetCreateTarget{URL: "https://example.com"})
```

**Creation Process:**
1. Calls `Target.createTarget` CDP command with `BrowserContextID`
2. Defaults to "about:blank" if no URL specified
3. Attaches to the new target via `PageFromTarget()`
4. Navigates to the specified URL if provided
5. Returns error and closes target if navigation fails

**Sources:** [browser.go:186-214]()

### Retrieving All Pages

The `Pages()` method returns all visible page tabs:

```go
pages, err := browser.Pages()
```

**Retrieval Process:**
1. Calls `Target.getTargets` to list all targets
2. Filters for targets with type `"page"`
3. Converts each target to a `*Page` via `PageFromTarget()`
4. Returns slice of `Pages`

**Sources:** [browser.go:217-237]()

### PageFromTarget Internal Method

The `PageFromTarget()` method creates or retrieves a Page instance:

```mermaid
graph TB
    Start["PageFromTarget(targetID)"]
    Lock["Acquire targetsLock"]
    CheckCache{"Page in cache?"}
    ReturnCached["Return cached *Page"]
    
    Attach["Target.attachToTarget
    with Flatten: true"]
    CreatePage["Create new Page
    • SessionID
    • TargetID
    • FrameID
    • Context"]
    
    InitDevices["Initialize input devices
    • Keyboard
    • Mouse
    • Touch"]
    
    Emulate["Emulate defaultDevice
    (if not Clear)"]
    
    CachePage["Store in cache"]
    InitEvents["Initialize page events"]
    EnableDomain["Page.enable domain"]
    
    Start --> Lock
    Lock --> CheckCache
    CheckCache -->|Yes| ReturnCached
    CheckCache -->|No| Attach
    Attach --> CreatePage
    CreatePage --> InitDevices
    InitDevices --> Emulate
    Emulate --> CachePage
    CachePage --> InitEvents
    InitEvents --> EnableDomain
    EnableDomain --> ReturnCached
```

**Key aspects:**
- Uses `targetsLock` to prevent race conditions
- Caches pages by `TargetID` to avoid duplicate instances
- Sets `Flatten: true` for proper CDP session handling
- Initializes input devices (Keyboard, Mouse, Touch)
- Applies `defaultDevice` emulation automatically
- Enables `Page` domain which is required for many operations

**Sources:** [browser.go:264-316]()

---

## Incognito Contexts

### Creating Incognito Browsers

The `Incognito()` method creates an isolated browser context:

```go
incognito, err := browser.Incognito()
```

**Incognito Context Properties:**

| Property | Behavior |
|----------|----------|
| Cookies | Isolated from main browser |
| LocalStorage | Separate storage |
| Cache | Independent cache |
| BrowserContextID | Unique identifier |
| CDP Connection | Shares same WebSocket |

**Implementation:**
1. Calls `Target.createBrowserContext` CDP command
2. Creates copy of Browser with new `BrowserContextID`
3. Returns new Browser instance pointing to incognito context
4. Pages created from incognito browser use its context

**Closing Incognito:**
```go
err := incognito.Close() // Disposes browser context
```

This calls `Target.disposeBrowserContext` instead of `Browser.close`.

**Sources:** [browser.go:85-95](), [browser.go:178-183]()

---

## Event Handling

### Browser Event System

The Browser provides three methods for event handling:

```mermaid
graph LR
    Browser["Browser"]
    
    EachEvent["EachEvent()
    Subscribe to events
    with callbacks"]
    
    WaitEvent["WaitEvent()
    Wait for next occurrence
    of specific event"]
    
    Event["Event()
    Channel of all events"]
    
    Browser --> EachEvent
    Browser --> WaitEvent
    Browser --> Event
    
    EachEvent --> EventStream["goob.Observable
    Event Stream"]
    WaitEvent --> EventStream
    Event --> EventStream
```

### EachEvent Pattern

Subscribe to browser-wide events with callbacks:

```go
wait := browser.EachEvent(
    func(e *proto.TargetTargetCreated) {
        fmt.Println("New target:", e.TargetInfo.TargetID)
    },
    func(e *proto.TargetTargetDestroyed) bool {
        fmt.Println("Target closed:", e.TargetID)
        return true // Stop listening
    },
)
wait() // Block until callback returns true
```

**Behavior:**
- Automatically enables required CDP domains
- Restores domain states after wait ends
- Can handle multiple event types simultaneously
- Callback returning `true` stops the wait
- Can accept `(event, sessionID)` signature for session filtering

**Sources:** [browser.go:319-321](), [browser.go:354-411]()

### WaitEvent Pattern

Wait for a single event occurrence:

```go
e := proto.TargetTargetCreated{}
wait := browser.WaitEvent(&e)
// Trigger action that causes event...
wait() // Blocks until event fires
fmt.Println(e.TargetInfo.URL) // Event data populated
```

**Behavior:**
- Passes event pointer to be populated
- Uses reflection to create dynamic callback
- Returns after first matching event
- Automatically enables/disables required domain

**Sources:** [browser.go:324-326](), [browser.go:329-350]()

### Event Channel

Direct access to event stream:

```go
messages := browser.Event()
for msg := range messages {
    var e proto.TargetAttachedToTarget
    if msg.Load(&e) {
        // Handle event
    }
}
```

**Message Structure:**
- `SessionID`: CDP session identifier
- `Method`: Event name (e.g., "Target.targetCreated")
- `Load()`: Deserializes event data

**Sources:** [browser.go:414-436]()

---

## Browser Configuration

### Control URL

Set the WebSocket URL for remote browser:

```go
browser := rod.New().ControlURL("ws://remote-host:9222/devtools/browser/...")
```

**Sources:** [browser.go:98-101]()

### Default Device Emulation

Configure device emulation for all new pages:

```go
browser := rod.New().DefaultDevice(devices.IPhoneX)
```

To disable default emulation:
```go
browser := rod.New().NoDefaultDevice()
```

**Sources:** [browser.go:133-144]()

### Slow Motion Mode

Add delay between actions for visual debugging:

```go
browser := rod.New().SlowMotion(500 * time.Millisecond)
```

**Sources:** [browser.go:104-107]()

### Visual Tracing

Enable visual overlays for input actions:

```go
browser := rod.New().Trace(true)
```

**Sources:** [browser.go:110-113]()

### Monitor UI

Enable debugging web interface:

```go
browser := rod.New().Monitor("localhost:8080")
```

The monitor automatically opens when `Connect()` is called.

**Sources:** [browser.go:116-119](), [browser.go:170-172]()

### Custom Logger

Override default logging:

```go
browser := rod.New().Logger(customLogger)
```

**Sources:** [browser.go:122-125]()

### Custom CDP Client

Provide your own CDP client implementation:

```go
browser := rod.New().Client(customClient)
```

**Note:** Cannot set both `Client()` and `ControlURL()` - they are mutually exclusive.

**Sources:** [browser.go:128-131](), [browser.go:164-166]()

---

## Cookie Management

### Getting Cookies

Retrieve all cookies in the browser context:

```go
cookies, err := browser.GetCookies()
for _, cookie := range cookies {
    fmt.Println(cookie.Name, cookie.Value)
}
```

**Sources:** [browser.go:480-486]()

### Setting Cookies

Set cookies in the browser context:

```go
err := browser.SetCookies([]*proto.NetworkCookieParam{
    {Name: "session", Value: "abc123", Domain: "example.com"},
})
```

Clear all cookies:
```go
err := browser.SetCookies(nil)
```

**Sources:** [browser.go:489-498]()

---

## Download Handling

### WaitDownload Pattern

The `WaitDownload()` method returns a function to capture download files:

```go
wait := browser.WaitDownload("/path/to/downloads")
// Trigger download action (e.g., click download link)
info := wait() // Blocks until download completes
filePath := filepath.Join("/path/to/downloads", info.GUID)
```

**Download Process:**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Browser as "Browser"
    participant Chrome as "Chrome"
    
    User->>Browser: WaitDownload(dir)
    Browser->>Browser: Save old download behavior
    Browser->>Chrome: Browser.setDownloadBehavior
    Note right of Chrome: behavior=allowAndName
    Browser-->>User: wait function
    
    User->>User: Trigger download
    Chrome->>Browser: Page.downloadWillBegin
    Note right of Browser: Store info
    Chrome->>Browser: Page.downloadProgress
    Note right of Browser: state=completed
    
    User->>Browser: wait()
    Browser-->>User: *PageDownloadWillBegin
    Browser->>Chrome: Restore old behavior
```

**Key Points:**
- Automatically configures browser to allow downloads
- Waits for `Page.downloadWillBegin` and `Page.downloadProgress` events
- Returns download info with GUID filename
- Restores previous download behavior when done
- File path: `filepath.Join(dir, info.GUID)`

**Sources:** [browser.go:504-538]()

---

## Advanced Operations

### Certificate Error Handling

Ignore certificate errors:

```go
err := browser.IgnoreCertErrors(true)
```

**Sources:** [browser.go:475-477]()

### Browser Version

Get browser version information:

```go
version, err := browser.Version()
fmt.Println(version.Product)      // "Chrome/96.0.4664.45"
fmt.Println(version.ProtocolVersion) // "1.3"
```

**Sources:** [browser.go:541-543]()

### Closing the Browser

Close the browser instance:

```go
err := browser.Close()
```

**Behavior:**
- If default browser context: calls `Browser.close` (shuts down entire browser)
- If incognito context: calls `Target.disposeBrowserContext` (removes only that context)

**Sources:** [browser.go:178-183]()

---

## CDP Protocol Integration

### Direct CDP Calls

The Browser implements `proto.Client` interface for raw CDP access:

```go
res, err := browser.Call(ctx, sessionID, methodName, params)
```

Example:
```go
res, err := proto.BrowserGetVersion{}.Call(browser)
```

**Call Process:**
1. Forwards call to underlying CDP client
2. Stores call state in `states` map for stateful operations
3. Returns raw JSON response

**Sources:** [browser.go:240-248]()

### State Management

The Browser maintains a state map for CDP operations that lack query APIs:

```go
// Example: Mouse position is stored since CDP can't retrieve it
browser.states.Store(key, value)
```

The `LoadState()` method retrieves stored states:
```go
var state proto.BrowserSetDownloadBehavior
hasState := browser.LoadState(sessionID, &state)
```

**Sources:** [browser.go:62](), [browser.go:505-506]()

---

## Browser Launching

While the Browser object itself represents a connection, the launcher package handles browser process management. See [Launching Browsers](#6.1) for details on:

- Auto-downloading browser binaries
- Configuring browser flags
- Different launch modes (headless, user mode, app mode)
- Process lifecycle management

**Quick Example:**

```mermaid
graph LR
    New["rod.New()"]
    Connect["Connect()"]
    
    LauncherNew["launcher.New()"]
    Launch["Launch()"]
    
    ChromeProcess["Chrome Process"]
    WSURL["WebSocket URL"]
    
    CDPClient["CDP Client"]
    Browser["Connected Browser"]
    
    New --> Connect
    Connect -->|No ControlURL| LauncherNew
    LauncherNew --> Launch
    Launch --> ChromeProcess
    ChromeProcess --> WSURL
    WSURL --> CDPClient
    CDPClient --> Browser
```

**Sources:** [browser.go:148-175](), [lib/launcher/launcher.go:46-122]()

---

## Implementation Details

### Thread Safety

The Browser uses locks for thread-safe operations:

- `targetsLock`: Protects page cache during `PageFromTarget()`
- `states`: sync.Map for concurrent state access
- Event system: goroutine-safe via goob.Observable

**Sources:** [browser.go:57](), [browser.go:62](), [browser.go:265-266]()

### Context Cancellation

The Browser supports context cancellation:

```go
ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
browser := rod.New().Context(ctx)
defer cancel()

err := browser.Connect() // Will timeout after 30s
```

Context is inherited by:
- Page instances created from the browser
- CDP client operations
- Event subscriptions

**Sources:** [browser.go:42]()

### Error Handling Pattern

Browser methods return errors for failed operations:

```go
browser := rod.New()
if err := browser.Connect(); err != nil {
    // Handle connection failure
}

page, err := browser.Page(proto.TargetCreateTarget{URL: "..."})
if err != nil {
    // Handle page creation failure
}
```

For panic-based error handling, see [Must API Pattern](#8.1).

---

## Common Patterns

### Browser Pool

For concurrent automation, use a browser pool:

```go
pool := rod.NewBrowserPool(3)
browser := pool.MustGet(func() *rod.Browser {
    return rod.New().MustConnect()
})
defer pool.Put(browser)

// Use browser...
```

See [Resource Pooling](#8.5) for details.

**Sources:** [browser_test.go:443-461]()

### Reusing Browser Instance

Connect to existing browser for debugging:

```go
// Launch browser separately
launcher := launcher.NewUserMode()
url := launcher.MustLaunch()

// Connect to it
browser := rod.New().ControlURL(url).MustConnect()
```

**Sources:** [browser_test.go:475-488]()

### Monitoring Browser State

Subscribe to all browser activity:

```go
go func() {
    for msg := range browser.Event() {
        log.Printf("[%s] %s", msg.SessionID, msg.Method)
    }
}()
```

**Sources:** [browser.go:414-436]()

---

# Page: Page Object

# Page Object

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_test.go](examples_test.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)
- [utils.go](utils.go)

</details>



## Overview

The `Page` object represents a single browser tab or iframe in Rod. It provides methods for navigation, content manipulation, event handling, and interaction with page elements. A `Page` instance encapsulates all operations within a specific browsing context, including JavaScript execution, DOM queries, and user input simulation.

For information about the parent Browser container, see [Browser Object](#3.1). For element-level interactions within a page, see [Element Object](#3.3). For JavaScript execution details, see [JavaScript Evaluation](#3.4).

## Page Structure

The `Page` struct maintains minimal state, relying on the browser's native state management through CDP (Chrome DevTools Protocol). Each page has unique identifiers for targeting and session management.

**Core Page Identifiers:**

```mermaid
graph TB
    Page["Page<br/>Instance"]
    
    TargetID["TargetID<br/>proto.TargetTargetID<br/>Unique ID for remote page"]
    FrameID["FrameID<br/>proto.PageFrameID<br/>Browsing context ID"]
    SessionID["SessionID<br/>proto.TargetSessionID<br/>Attachment ID"]
    
    Browser["browser *Browser<br/>Parent browser"]
    Event["event *goob.Observable<br/>Event stream"]
    
    Mouse["Mouse *Mouse"]
    Keyboard["Keyboard *Keyboard"]
    Touch["Touch *Touch"]
    
    Page --> TargetID
    Page --> FrameID
    Page --> SessionID
    Page --> Browser
    Page --> Event
    Page --> Mouse
    Page --> Keyboard
    Page --> Touch
    
    note1["Different TargetID =<br/>Different tabs/windows"]
    note2["Different FrameID =<br/>Different execution contexts<br/>(iframes)"]
    note3["SessionID for CDP<br/>communication routing"]
    
    TargetID -.-> note1
    FrameID -.-> note2
    SessionID -.-> note3
```

Sources: [page.go:23-73]()

The three identifier fields serve distinct purposes:
- `TargetID`: Identifies the page in browser-level operations (shared by main frame and all iframes)
- `FrameID`: Identifies the JavaScript execution context (different for each iframe)
- `SessionID`: Routes CDP messages to the correct page attachment

**Additional Page Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `ctx` | `context.Context` | Cancellation and timeout control |
| `sessionCancel` | `func()` | Aborts all operations when page closes |
| `root` | `*Page` | Points to main frame (nil if this is main frame) |
| `sleeper` | `func() utils.Sleeper` | Retry strategy for queries |
| `element` | `*Element` | Set only for iframe pages, points to the iframe element |
| `jsCtxID` | `*proto.RuntimeRemoteObjectID` | Cached JavaScript context ID |
| `helpers` | `map[...]` | Cache of injected helper functions |

Sources: [page.go:30-73]()

## Page Lifecycle

**Page Creation and Closure:**

```mermaid
stateDiagram-v2
    [*] --> BrowserCreatesTarget: browser.Page()/MustPage()
    BrowserCreatesTarget --> CDPTargetCreate: proto.TargetCreateTarget
    CDPTargetCreate --> CDPAttachSession: proto.TargetAttachToTarget
    CDPAttachSession --> InitializeEvents: browser.PageFromTarget()
    InitializeEvents --> InitializeDevices: Setup Mouse/Keyboard/Touch
    InitializeDevices --> PageReady: Page operational
    
    PageReady --> PageOperations: Navigate, interact, query
    PageOperations --> PageReady: Continue operations
    
    PageReady --> BeforeUnload: page.Close()
    BeforeUnload --> DialogCheck: Check for beforeunload dialog
    DialogCheck --> Cancelled: User cancels
    DialogCheck --> CloseTarget: Dialog accepted/none
    CloseTarget --> SessionDetached: proto.TargetDetachedFromTarget
    SessionDetached --> Cleanup: sessionCancel() called
    Cleanup --> [*]
    
    Cancelled --> PageReady: Return error
    
    note right of BeforeUnload
        Page may show dialog
        Blocks until resolved
    end note
    
    note right of SessionDetached
        All ongoing operations
        receive context.Canceled
    end note
```

Sources: [page.go:316-363](), [page_test.go:170-185]()

**Example: Creating and Closing Pages:**

```go
// Create page from browser
page := browser.MustPage("https://example.com")

// Close page (respects beforeunload)
err := page.Close()
if errors.Is(err, &rod.PageCloseCanceledError{}) {
    // User cancelled the close operation
}

// Force close (for iframe/navigation context)
page.MustClose()
```

Sources: [must.go:67-73](), [page.go:316-363]()

## Navigation Operations

The `Page` provides comprehensive navigation control, handling both programmatic navigation and history manipulation.

**Navigation Methods:**

```mermaid
graph TB
    Navigate["Navigate(url)<br/>Navigate to URL<br/>Returns after HTTP headers"]
    NavigateBack["NavigateBack()<br/>history.back()"]
    NavigateForward["NavigateForward()<br/>history.forward()"]
    Reload["Reload()<br/>location.reload()"]
    StopLoading["StopLoading()<br/>Stop pending navigation"]
    
    NavHistory["ResetNavigationHistory()<br/>GetNavigationHistory()"]
    
    WaitLoad["WaitLoad()<br/>Wait for window.onload"]
    WaitNav["WaitNavigation(name)<br/>Wait for lifecycle event"]
    
    Navigate --> WaitLoad
    Navigate --> WaitNav
    NavigateBack --> WaitNav
    NavigateForward --> WaitNav
    Reload --> WaitNav
    
    note1["Navigate handles:<br/>- Empty URL → about:blank<br/>- StopLoading before nav<br/>- Error checking<br/>- JS context reset"]
    note2["History methods use<br/>JS evaluation, work<br/>with iframes"]
    
    Navigate -.-> note1
    NavigateBack -.-> note2
```

Sources: [page.go:170-238](), [must.go:230-264]()

**Navigation Error Handling:**

When navigation fails, `Navigate` returns a `*NavigationError`:

```go
err := page.Navigate("http://invalid-url")
if navErr, ok := err.(*rod.NavigationError); ok {
    // navErr.Error() returns: "navigation failed: net::ERR_NAME_NOT_RESOLVED"
}
```

Sources: [page.go:172-191](), [page_test.go:906-938]()

**History Management:**

```go
// Navigate through history
page.MustNavigateBack()
page.MustNavigateForward()

// Reset navigation history to single current entry
page.MustResetNavigationHistory()

// Get full history
history, err := page.GetNavigationHistory()
// history.Entries contains all navigation entries
```

Sources: [page.go:193-209](), [page_test.go:1089-1147]()

## Page State and Information

**Information Retrieval:**

```mermaid
graph LR
    Info["Info()<br/>*proto.TargetTargetInfo"]
    HTML["HTML()<br/>string"]
    Cookies["Cookies(urls)<br/>[]*proto.NetworkCookie"]
    
    InfoFields["• URL<br/>• Title<br/>• TargetID<br/>• Type"]
    
    Info --> InfoFields
    
    HTML --> Element["Get html element<br/>Return HTML()"]
    Cookies --> CDP["proto.NetworkGetCookies"]
```

Sources: [page.go:99-129]()

| Method | Return Type | Description |
|--------|-------------|-------------|
| `Info()` | `*proto.TargetTargetInfo` | Page URL, title, and metadata |
| `HTML()` | `string` | Full document HTML via root element |
| `Cookies(urls)` | `[]*proto.NetworkCookie` | Cookies for specified URLs (defaults to current URL) |
| `SetCookies(cookies)` | `error` | Set or clear cookies |

Sources: [page.go:99-137](), [page_test.go:34-78]()

**Cookie Management Example:**

```go
// Set cookies
page.MustSetCookies(
    &proto.NetworkCookieParam{
        Name:  "session",
        Value: "abc123",
        URL:   "https://example.com",
    },
    &proto.NetworkCookieParam{
        Name:  "preference",
        Value: "dark-mode",
        URL:   "https://example.com",
    },
)

// Get cookies
cookies := page.MustCookies()

// Clear all cookies
page.MustSetCookies()
```

Sources: [page_test.go:41-78](), [must.go:194-209]()

## Content Capture

The `Page` object provides multiple methods for capturing page content in different formats.

**Screenshot Capabilities:**

```mermaid
graph TB
    Screenshot["Screenshot(fullPage, req)<br/>[]byte"]
    ScreenshotFull["MustScreenshotFullPage(toFile)<br/>Captures entire page"]
    ScrollScreenshot["ScrollScreenshot(opts)<br/>Vertical stitching"]
    
    Screenshot --> Viewport["Captures current viewport"]
    ScreenshotFull --> Resize["Temporarily resize viewport<br/>to content size"]
    ScrollScreenshot --> Loop["Loop: Scroll + Capture<br/>Stitch images vertically"]
    
    Resize --> Restore["Restore original viewport"]
    
    Options["Screenshot Options:<br/>• Format (png/jpeg/webp)<br/>• Quality (jpeg only)<br/>• Clip viewport<br/>• FromSurface"]
    
    ScrollOpts["Scroll Screenshot Options:<br/>• FixedTop (skip header)<br/>• FixedBottom (skip footer)<br/>• WaitPerScroll duration<br/>• Format/Quality"]
    
    Screenshot -.-> Options
    ScrollScreenshot -.-> ScrollOpts
```

Sources: [page.go:436-591](), [must.go:365-403]()

**Screenshot Examples:**

```go
// Basic viewport screenshot
data := page.MustScreenshot("output.png")

// Full page screenshot (resizes viewport)
data = page.MustScreenshotFullPage("full-page.png")

// Scroll screenshot (no viewport resize)
data, err = page.ScrollScreenshot(&rod.ScrollScreenshotOptions{
    Format:        proto.PageCaptureScreenshotFormatJpeg,
    Quality:       gson.Int(90),
    FixedTop:      60,  // Skip 60px fixed header
    FixedBottom:   40,  // Skip 40px fixed footer
    WaitPerScroll: 300 * time.Millisecond,
})

// Custom viewport screenshot
data, err = page.Screenshot(false, &proto.PageCaptureScreenshot{
    Format:  proto.PageCaptureScreenshotFormatJpeg,
    Quality: gson.Int(90),
    Clip: &proto.PageViewport{
        X:      100,
        Y:      100,
        Width:  800,
        Height: 600,
        Scale:  1,
    },
})
```

Sources: [page_test.go:715-854](), [examples_test.go:232-267]()

**PDF Generation:**

```go
// Simple PDF
page.MustPDF("output.pdf")

// Customized PDF
pdfStream, err := page.PDF(&proto.PagePrintToPDF{
    PaperWidth:       gson.Num(8.5),
    PaperHeight:      gson.Num(11),
    MarginTop:        gson.Num(0.5),
    MarginBottom:     gson.Num(0.5),
    PrintBackground:  true,
    PageRanges:       "1-5",
})
defer pdfStream.Close()
data, _ := io.ReadAll(pdfStream)
```

Sources: [page.go:616-625](), [examples_test.go:269-282]()

**DOM Snapshot:**

The `CaptureDOMSnapshot` method provides a flattened representation of the entire DOM tree, including iframes and shadow DOM:

```go
snapshot, err := page.CaptureDOMSnapshot()
// snapshot.Documents - DOM node tree
// snapshot.Strings - String table for all text content
```

Sources: [page.go:593-614](), [page_test.go:511-523]()

## Configuration and Emulation

**Page Configuration Methods:**

```mermaid
graph TB
    SetViewport["SetViewport(params)<br/>Override screen dimensions"]
    Emulate["Emulate(device)<br/>Full device emulation"]
    SetUserAgent["SetUserAgent(req)<br/>UA and language"]
    SetExtraHeaders["SetExtraHeaders(dict)<br/>Custom HTTP headers"]
    SetBlockedURLs["SetBlockedURLs(urls)<br/>Block URL patterns"]
    
    Emulate --> SetViewport
    Emulate --> Touch["SetTouchEmulation"]
    Emulate --> SetUserAgent
    
    Device["devices.Device<br/>Predefined profiles:<br/>• IPhone6or7or8<br/>• IPad<br/>• LaptopWithMDPIScreen"]
    
    Emulate -.-> Device
    
    note1["SetViewport params:<br/>• Width, Height<br/>• DeviceScaleFactor<br/>• Mobile flag"]
    note2["SetExtraHeaders returns<br/>cleanup function"]
    
    SetViewport -.-> note1
    SetExtraHeaders -.-> note2
```

Sources: [page.go:139-309](), [page_test.go:96-150](), [page_test.go:323-348]()

**Device Emulation Example:**

```go
// Use predefined device
page.MustEmulate(devices.IPhone6or7or8)

// Custom viewport
page.MustSetViewport(375, 667, 2.0, true)

// Set user agent
page.MustSetUserAgent(&proto.NetworkSetUserAgentOverride{
    UserAgent:      "Custom Browser/1.0",
    AcceptLanguage: "en-US",
    Platform:       "Linux",
})
```

Sources: [page_test.go:323-348](), [must.go:318-332]()

**Extra Headers and URL Blocking:**

```go
// Add custom headers (returns cleanup function)
cleanup := page.MustSetExtraHeaders("Authorization", "Bearer token", "X-Custom", "value")
defer cleanup()

// Block URLs by pattern
page.MustSetBlockedURLs("*.js", "*.css", "*/analytics/*")
```

Sources: [page_test.go:96-126](), [page.go:139-168]()

## Event System

The `Page` provides multiple patterns for handling events from the browser.

**Event Handling Patterns:**

```mermaid
graph TB
    EachEvent["EachEvent(callbacks...)<br/>Subscribe with callbacks"]
    WaitEvent["WaitEvent(e)<br/>Wait for single event"]
    Event["Event()<br/>←chan *Message<br/>Raw event channel"]
    
    EachEvent --> Filter["Filters by SessionID<br/>Calls matching callbacks"]
    WaitEvent --> LoadData["Loads data into event struct"]
    Event --> Stream["Direct message stream"]
    
    Filter --> Return["Returns wait() func<br/>Blocks until callback returns true"]
    
    Callbacks["Callback signatures:<br/>func(*proto.Event) bool?<br/>func(*proto.Event, SessionID) bool?"]
    
    EachEvent -.-> Callbacks
    
    note1["Events filtered by<br/>page's SessionID<br/>automatically"]
    note2["wait() blocks until<br/>context cancelled or<br/>callback returns true"]
    
    Filter -.-> note1
    Return -.-> note2
```

Sources: [page.go:683-707](), [page.go:1012-1061]()

**Event Examples:**

```go
// Handle console logs
go page.EachEvent(func(e *proto.RuntimeConsoleAPICalled) {
    fmt.Println(page.MustObjectsToJSON(e.Args))
})()

// Wait for navigation
wait := page.WaitEvent(&proto.PageFrameNavigated{})
page.MustNavigate("https://example.com")
wait()

// Wait for specific lifecycle
wait = page.WaitNavigation(proto.PageLifecycleEventNameNetworkAlmostIdle)
page.MustNavigate("https://example.com")
wait()

// Raw event channel
for msg := range page.Event() {
    if msg.Load(&proto.PageLoadEventFired{}) {
        break
    }
}
```

Sources: [examples_test.go:435-484](), [page_test.go:620-672]()

**Event Initialization:**

When a `Page` is created, it initializes an event observable that filters browser events by `SessionID`:

```mermaid
sequenceDiagram
    participant Browser
    participant Page
    participant Observable
    
    Browser->>Page: PageFromTarget(targetID)
    Page->>Observable: goob.New(ctx)
    Page->>Browser: Subscribe to browser.Event()
    
    loop Event Processing
        Browser->>Page: Event with SessionID
        Page->>Page: Filter by SessionID
        alt SessionID matches
            Page->>Observable: Publish(event)
        end
        alt TargetDetached/Destroyed
            Page->>Page: sessionCancel()
            Page->>Observable: Context cancelled
        end
    end
```

Sources: [page.go:1039-1061]()

## Wait Strategies

The `Page` provides several sophisticated waiting mechanisms for different stability conditions.

**Wait Method Comparison:**

| Method | When to Use | Default Timeout |
|--------|-------------|-----------------|
| `WaitLoad()` | Wait for `window.onload` | Context timeout |
| `WaitIdle(timeout)` | Wait for `requestIdleCallback` | Specified timeout |
| `WaitRepaint()` | Wait for next `requestAnimationFrame` | Context timeout |
| `WaitRequestIdle(d, includes, excludes, types)` | No network requests for duration | Duration + context |
| `WaitDOMStable(d, diff)` | DOM changes ≤ diff% for duration | Duration + context |
| `WaitStable(d)` | Combines Load + RequestIdle + DOMStable | Duration + context |
| `Wait(opts)` | Custom JS predicate returns true | Context timeout |

Sources: [page.go:709-909](), [must.go:427-510]()

**WaitStable Implementation:**

```mermaid
graph TB
    WaitStable["WaitStable(duration)"]
    
    WaitLoad["WaitLoad()<br/>window.onload event"]
    WaitRequestIdle["WaitRequestIdle(duration)<br/>No active requests"]
    WaitDOMStable["WaitDOMStable(duration)<br/>DOM not changing"]
    
    WaitStable -->|Parallel| WaitLoad
    WaitStable -->|Parallel| WaitRequestIdle
    WaitStable -->|Parallel| WaitDOMStable
    
    All["utils.All()<br/>Wait for all to complete"]
    
    WaitLoad --> All
    WaitRequestIdle --> All
    WaitDOMStable --> All
    
    note1["Returns first error<br/>from any wait"]
    
    All -.-> note1
```

Sources: [page.go:820-839]()

**Wait Examples:**

```go
// Wait for page load
page.MustNavigate("https://example.com").MustWaitLoad()

// Wait until no requests for 500ms
wait := page.WaitRequestIdle(500*time.Millisecond, nil, []string{"/api/polling"}, nil)
// Trigger action
wait()

// Wait for DOM stability (1% change threshold for 1 second)
err := page.WaitDOMStable(time.Second, 0.01)

// Wait for complete stability
page.MustWaitStable()

// Custom wait condition
page.MustWait(`() => document.querySelector('#loaded') !== null`)
```

Sources: [page_test.go:447-509](), [page_test.go:525-594](), [examples_test.go:311-327]()

**WaitRequestIdle Details:**

```go
// Exclude certain resource types by default
excludeTypes := []proto.NetworkResourceType{
    proto.NetworkResourceTypeWebSocket,
    proto.NetworkResourceTypeEventSource,
    proto.NetworkResourceTypeMedia,
    proto.NetworkResourceTypeImage,
    proto.NetworkResourceTypeFont,
}

// Wait with custom patterns
wait := page.WaitRequestIdle(
    300*time.Millisecond,
    []string{"/api/.*"},      // Include patterns
    []string{"/api/polling"}, // Exclude patterns
    excludeTypes,
)
```

Sources: [page.go:709-778]()

## Input Devices

Each `Page` instance owns three input device controllers that simulate user interactions.

**Input Device Structure:**

```mermaid
graph LR
    Page["Page"]
    
    Mouse["Mouse<br/>• Position tracking<br/>• Click/Down/Up<br/>• Scroll<br/>• Move"]
    Keyboard["Keyboard<br/>• Press/Release<br/>• Type (text input)<br/>• Key sequences<br/>• Modifier tracking"]
    Touch["Touch<br/>• Start/Move/End<br/>• Multi-touch points<br/>• Tap gesture<br/>• Cancel"]
    
    Page --> Mouse
    Page --> Keyboard
    Page --> Touch
    
    Mouse --> CDP1["proto.InputDispatchMouseEvent"]
    Keyboard --> CDP2["proto.InputDispatchKeyEvent"]
    Touch --> CDP3["proto.InputDispatchTouchEvent"]
```

Sources: [page.go:62-66]()

These devices are covered in detail in:
- [Keyboard Input](#4.1)
- [Mouse Input](#4.2)  
- [Touch Input](#4.3)

**Quick Examples:**

```go
// Mouse operations
page.Mouse.MustMoveTo(100, 200).MustClick(proto.InputMouseButtonLeft)
page.Mouse.MustScroll(0, -500)

// Keyboard operations
page.Keyboard.MustType(input.Enter, input.Tab)

// Touch operations
page.Touch.MustTap(150, 300)
```

Sources: [must.go:649-724]()

## Context and Timeout Management

The `Page` uses Go's `context.Context` for cancellation and timeout control. Context is inherited through method chaining.

**Context Propagation:**

```mermaid
graph TB
    Page["Page with context.Background"]
    
    Timeout["page.Timeout(5*time.Second)<br/>Returns new Page"]
    WithCancel["page.WithCancel()<br/>Returns (Page, cancel func)"]
    Context["page.Context(ctx)<br/>Returns new Page"]
    CancelTimeout["page.CancelTimeout()<br/>Returns new Page"]
    
    Page --> Timeout
    Page --> WithCancel
    Page --> Context
    
    Timeout --> Operations["Operations inherit timeout"]
    WithCancel --> Operations
    Context --> Operations
    
    Operations --> CancelTimeout
    CancelTimeout --> NoTimeout["Subsequent operations<br/>use parent context"]
    
    note1["Creates page clone<br/>with wrapped context"]
    note2["All clones share<br/>same underlying page state"]
    
    Timeout -.-> note1
    Context -.-> note1
    Page -.-> note2
```

Sources: [examples_test.go:106-145]()

**Context Examples:**

```go
// Set 5-second timeout for all chained operations
element := page.
    Timeout(5 * time.Second).
    MustElement("button").
    CancelTimeout().  // Remove timeout for subsequent calls
    MustClick()

// Custom cancellation
page, cancel := page.WithCancel()
go func() {
    time.Sleep(time.Second)
    cancel()
}()
err := page.WaitLoad() // Will be cancelled after 1 second

// Direct context usage
ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
defer cancel()
page = page.Context(ctx)
```

Sources: [examples_test.go:112-145](), [page_test.go:199-204]()

## Advanced Page Operations

**Dialog Handling:**

```go
// Handle JavaScript dialogs (alert, confirm, prompt)
wait, handle := page.MustHandleDialog()

go page.MustElement("button").MustClick() // Triggers dialog

dialog := wait() // Block until dialog appears
fmt.Println(dialog.Message)

handle(true, "user input") // Accept with optional prompt text
```

Sources: [page.go:384-408](), [page_test.go:674-686]()

**File Dialog Handling:**

```go
// Intercept file chooser dialogs
setFiles := page.MustHandleFileDialog()

page.MustElement(`input[type="file"]`).MustClick()

setFiles("file1.txt", "file2.txt") // Set selected files
```

Sources: [page.go:410-434](), [page_test.go:688-713]()

**Page-to-Page Operations:**

```mermaid
graph TB
    WaitOpen["WaitOpen()<br/>Returns wait function"]
    
    Trigger["Trigger action that opens new page<br/>(e.g., click target='_blank' link)"]
    
    Wait["wait()<br/>Blocks until new page created"]
    
    NewPage["Returns *Page<br/>for new tab/window"]
    
    WaitOpen --> Trigger
    Trigger --> Wait
    Wait --> NewPage
    
    Events["Listens for:<br/>proto.TargetTargetCreated<br/>with matching OpenerID"]
    
    WaitOpen -.-> Events
```

Sources: [page.go:651-666]()

```go
// Wait for new page to open
wait := page.MustWaitOpen()
page.MustElement("a[target='_blank']").MustClick()
newPage := wait()
defer newPage.MustClose()
```

Sources: [page_test.go:405-418](), [must.go:417-425]()

**Script and Style Injection:**

```go
// Add external script
page.MustAddScriptTag("https://cdn.example.com/library.js")

// Add inline script
page.AddScriptTag("", `console.log('injected')`)

// Add external stylesheet
page.MustAddStyleTag("https://cdn.example.com/styles.css")

// Add inline styles
page.AddStyleTag("", "body { background: red; }")
```

Sources: [page.go:862-876](), [page_test.go:372-403]()

**EvalOnNewDocument:**

Execute JavaScript on every frame creation before any other scripts:

```go
// Set up global variable before page scripts run
remove, err := page.EvalOnNewDocument(`window.customFlag = true;`)
defer remove() // Clean up when done

page.MustNavigate("https://example.com")
// customFlag is available immediately
```

Sources: [page.go:878-892]()

**Content Manipulation:**

```go
// Replace entire document HTML
page.MustSetDocumentContent(`<!DOCTYPE html>
<html>
  <head><title>New Page</title></head>
  <body><h1>Hello</h1></body>
</html>`)

// Get resource by URL
cssData, err := page.GetResource("https://example.com/styles.css")
```

Sources: [page.go:288-294](), [page.go:627-649](), [page_test.go:268-321]()

## Window Management

The `Page` can control the browser window state and position:

**Window Operations:**

```mermaid
graph LR
    GetWindow["GetWindow()<br/>*proto.BrowserBounds"]
    SetWindow["SetWindow(bounds)<br/>Set position/size"]
    
    Maximize["WindowMaximize()"]
    Minimize["WindowMinimize()"]
    Fullscreen["WindowFullscreen()"]
    Normal["WindowNormal()"]
    
    Maximize --> SetWindow
    Minimize --> SetWindow
    Fullscreen --> SetWindow
    Normal --> SetWindow
    
    Bounds["BrowserBounds:<br/>• Left, Top<br/>• Width, Height<br/>• WindowState"]
    
    SetWindow -.-> Bounds
```

Sources: [page.go:245-278](), [must.go:266-315]()

```go
// Get current window bounds
bounds := page.MustGetWindow()

// Set window position and size
page.MustSetWindow(100, 100, 1280, 720)

// Window state changes
page.MustWindowMaximize()
page.MustWindowFullscreen()
page.MustWindowMinimize()
page.MustWindowNormal()
```

Sources: [page_test.go:212-252]()

## Page Activation and Focus

```go
// Bring page to foreground (focuses the tab)
page.MustActivate()

// Trigger favicon request (headless mode only)
page.MustTriggerFavicon()
```

Sources: [page.go:240-244](), [page.go:365-382](), [page_test.go:1022-1063]()

## Object and State Management

**Remote Object Handling:**

```mermaid
graph TB
    ObjectToJSON["ObjectToJSON(obj)<br/>Convert remote object to JSON"]
    ElementFromObject["ElementFromObject(obj)<br/>Create Element from object"]
    ElementFromNode["ElementFromNode(node)<br/>Create Element from DOM node"]
    ElementFromPoint["ElementFromPoint(x, y)<br/>Create Element from coordinates"]
    Release["Release(obj)<br/>Free remote object"]
    
    Remote["Remote Object<br/>proto.RuntimeRemoteObject"]
    
    Remote --> ObjectToJSON
    Remote --> ElementFromObject
    Remote --> Release
    
    DOMNode["proto.DOMNode"] --> ElementFromNode
    Point["x, y coordinates"] --> ElementFromPoint
    
    note1["Release usually not needed<br/>Objects freed on navigation/reload"]
    
    Release -.-> note1
```

Sources: [page.go:911-1005]()

**State Loading:**

```go
// Check if a domain is enabled
enabled := page.LoadState(&proto.NetworkEnable{})

// Enable a domain
page.EnableDomain(&proto.NetworkEnable{})

// Disable a domain (returns cleanup function)
cleanup := page.DisableDomain(&proto.PageEnable{})
defer cleanup()
```

Sources: [page_test.go:187-197](), [examples_test.go:551-568]()

## Must API Pattern

Most `Page` methods have `Must*` variants that panic on error, enabling fluent chaining. These are documented in [Must API Pattern](#9.1).

```go
// Error handling
html, err := page.HTML()
if err != nil {
    return err
}

// Fluent Must* API (panics on error)
html := page.MustNavigate("https://example.com").
    MustWaitLoad().
    MustHTML()
```

Sources: [must.go:172-510]()

## Integration with Query System

The `Page` serves as the entry point for element queries, which are detailed in [Query System](#3.5).

```go
// CSS selectors
element := page.MustElement("button.primary")
elements := page.MustElements("div.card")

// XPath
element = page.MustElementX("//button[@type='submit']")

// Regex text matching
element = page.MustElementR("button", "Submit Form")

// Custom JavaScript
element = page.MustElementByJS(`() => document.querySelector('button')`)
```

Sources: [examples_test.go:22-63]()

## CDP Protocol Client

The `Page` implements `proto.Client`, `proto.Contextable`, and `proto.Sessionable` interfaces, allowing direct CDP calls:

```go
// Call CDP methods directly
_, err := proto.PageSetAdBlockingEnabled{Enabled: true}.Call(page)

// Low-level CDP call
data, err := page.Call(ctx, sessionID, "Page.navigate", map[string]string{
    "url": "https://example.com",
})
```

Sources: [page.go:23-28](), [page.go:1007-1010](), [examples_test.go:410-432]()

---

# Page: Element Object

# Element Object

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [element.go](element.go)
- [element_test.go](element_test.go)
- [error.go](error.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)

</details>



The `Element` object represents a DOM node in the page and provides methods to interact with it, query its state, and navigate its relationships. Elements are created through query methods on `Page` or other `Element` objects and remain valid until the page is closed, reloaded, or the element is explicitly released.

For information about querying elements, see [Query System](#3.5). For information about JavaScript evaluation on elements, see [JavaScript Evaluation](#3.4).

## Element Structure

The `Element` type wraps a Chrome DevTools Protocol remote object reference and maintains context for operations:

```mermaid
graph TB
    Element["Element<br/>(element.go)"]
    Object["Object<br/>*proto.RuntimeRemoteObject"]
    Page["page<br/>*Page"]
    Context["ctx<br/>context.Context"]
    Sleeper["sleeper<br/>func() utils.Sleeper"]
    EFunc["e<br/>eFunc (panic handler)"]
    
    Element --> Object
    Element --> Page
    Element --> Context
    Element --> Sleeper
    Element --> EFunc
    
    Object --> ObjectID["ObjectID<br/>RuntimeRemoteObjectID"]
    Object --> Description["Description<br/>string"]
    
    note1["Remote reference to<br/>DOM node in browser"]
    note2["Parent page containing<br/>the element"]
    note3["Cancellation context<br/>for operations"]
    note4["Retry strategy for<br/>waiting operations"]
    note5["Error handler for<br/>Must* methods"]
    
    Object -.-> note1
    Page -.-> note2
    Context -.-> note3
    Sleeper -.-> note4
    EFunc -.-> note5
```

**Sources:** [element.go:19-37]()

The `Element` struct contains:
- `Object`: A `proto.RuntimeRemoteObject` containing the remote object ID and type information
- `page`: Reference to the parent `Page` object for CDP communication
- `ctx`: Context for cancellation and timeouts
- `sleeper`: Function returning a retry sleeper for waiting operations
- `e`: Error handler function used by Must* methods

## Element Creation

Elements are created through query methods that search the DOM and return remote object references:

```mermaid
graph LR
    subgraph "Query Methods"
        PageElement["page.Element(selector)"]
        PageElementX["page.ElementX(xpath)"]
        PageElementByJS["page.ElementByJS(js)"]
        ElElement["el.Element(selector)"]
    end
    
    subgraph "Internal Creation"
        Query["Query DOM via CDP"]
        ResolveNode["proto.DOMResolveNode"]
        CreateElement["page.ElementFromObject()"]
    end
    
    subgraph "Element Object"
        RemoteObject["proto.RuntimeRemoteObject"]
        Element["Element instance"]
    end
    
    PageElement --> Query
    PageElementX --> Query
    PageElementByJS --> Query
    ElElement --> Query
    
    Query --> ResolveNode
    ResolveNode --> RemoteObject
    RemoteObject --> CreateElement
    CreateElement --> Element
```

**Sources:** [page.go:928-954](), [query.go:multiple]()

Elements can also be created from:
- **DOM Nodes**: `page.ElementFromNode(node)` converts a `proto.DOMNode` to an `Element` [page.go:956-984]()
- **Screen Points**: `page.ElementFromPoint(x, y)` finds the element at coordinates [page.go:986-997]()
- **Remote Objects**: `page.ElementFromObject(obj)` wraps a `RuntimeRemoteObject` [page.go:928-954]()

## Element Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: Query method returns element
    Created --> Active: Element methods work
    Active --> Active: Interactions, queries, evaluations
    Active --> Released: Release() or page reload
    Active --> Detached: Element removed from DOM
    Released --> [*]
    Detached --> [*]: Operations fail
    
    note right of Active
        Valid operations:
        - Click, Type, Input
        - Attribute, Property, Text
        - Element queries
        - Wait methods
    end note
    
    note right of Released
        Remote object released
        from browser memory
        ID becomes invalid
    end note
    
    note right of Detached
        Element no longer in DOM
        Operations return errors
        Page reload detaches all
    end note
```

**Sources:** [element.go:709-711](), [element.go:713-720](), [page.go:999-1005]()

Element lifecycle states:
- **Created**: Element returned from query, remote object ID is valid
- **Active**: Element is in the DOM and operations succeed
- **Released**: `Release()` called, remote object freed in browser [element.go:709-711]()
- **Detached**: Element removed from DOM or page reloaded, operations fail

## User Interaction Methods

### Click Operations

```mermaid
graph TB
    Click["el.Click(button, count)"]
    MustClick["el.MustClick()"]
    
    subgraph "Click Flow"
        ScrollIntoView["ScrollIntoView()"]
        WaitStableRAF["WaitStableRAF()"]
        WaitInteractable["WaitInteractable()"]
        WaitEnabled["WaitEnabled()"]
        HoverPoint["Mouse.MoveTo(point)"]
        ClickMouse["Mouse.Click(button, count)"]
    end
    
    Click --> ScrollIntoView
    MustClick --> ScrollIntoView
    
    ScrollIntoView --> WaitStableRAF
    WaitStableRAF --> WaitInteractable
    WaitInteractable --> WaitEnabled
    WaitEnabled --> HoverPoint
    HoverPoint --> ClickMouse
    
    WaitInteractable -.checks.-> Shape["Shape(): element bounds"]
    WaitInteractable -.checks.-> ElementAtPoint["ElementFromPoint()"]
    WaitInteractable -.checks.-> PointerEvents["getComputedStyle().pointerEvents"]
```

**Sources:** [element.go:101-118](), [element.go:80-89](), [element.go:56-64]()

Click operations follow this sequence:
1. **ScrollIntoView**: Ensures element is in viewport [element.go:66-78]()
2. **WaitStableRAF**: Waits for 2 animation frames with no shape change [element.go:553-583]()
3. **WaitInteractable**: Verifies element is clickable, not covered [element.go:585-605]()
4. **WaitEnabled**: Checks `disabled` property is false [element.go:618-623]()
5. **Hover**: Moves mouse to center point
6. **Click**: Dispatches mouse down/up events

### Input Operations

| Method | Purpose | Pre-conditions | File Reference |
|--------|---------|----------------|----------------|
| `Type(keys)` | Send keyboard events | Focus element | [element.go:205-213]() |
| `Input(text)` | Insert text content | Focus, enabled, writable | [element.go:256-280]() |
| `InputTime(time)` | Set time input value | Focus, enabled, writable | [element.go:282-305]() |
| `InputColor(color)` | Set color input value | Focus, enabled, writable | [element.go:307-329]() |
| `SelectText(regex)` | Select matching text | Focus | [element.go:226-239]() |
| `SelectAllText()` | Select all text | Focus | [element.go:241-254]() |

**Sources:** [element.go:205-329]()

All input methods call `Focus()` first, which:
1. Scrolls element into view [element.go:57-60]()
2. Calls `this.focus()` via JavaScript [element.go:62]()

`Input()`, `InputTime()`, and `InputColor()` additionally check:
- `WaitEnabled()`: Element not disabled [element.go:267-270](), [element.go:291-294](), [element.go:315-318]()
- `WaitWritable()`: Element not readonly [element.go:272-275](), [element.go:296-299](), [element.go:320-323]()

### Touch and Hover Operations

```mermaid
graph LR
    subgraph "Hover Operations"
        Hover["el.Hover()"]
        MoveMouseOut["el.MoveMouseOut()"]
    end
    
    subgraph "Touch Operations"
        Tap["el.Tap()"]
    end
    
    Hover --> WaitInteract1["WaitInteractable()"]
    WaitInteract1 --> MouseMove["Mouse.MoveTo(point)"]
    
    MoveMouseOut --> GetShape["Shape()"]
    GetShape --> MouseMoveOut["Mouse.MoveTo(outside)"]
    
    Tap --> ScrollIntoView2["ScrollIntoView()"]
    ScrollIntoView2 --> WaitEnabled2["WaitEnabled()"]
    WaitEnabled2 --> WaitInteract2["WaitInteractable()"]
    WaitInteract2 --> TouchTap["Touch.Tap(x, y)"]
```

**Sources:** [element.go:80-99](), [element.go:120-141]()

- **Hover**: Waits for element to be interactable, then moves mouse to center [element.go:80-89]()
- **MoveMouseOut**: Calculates element boundary and moves mouse outside [element.go:91-99]()
- **Tap**: Mobile touch equivalent of click, dispatches touch events [element.go:120-141]()

## Element State Checks

### Interactability

```mermaid
graph TB
    Interactable["el.Interactable()"]
    
    CheckPointerEvents["Check pointer-events CSS"]
    PointerNone{{"pointer-events<br/>== 'none'?"}}
    
    GetShape["Get element Shape()"]
    CheckInside["OnePointInside()"]
    HasPoint{{"Has visible<br/>point?"}}
    
    GetScroll["Get window scroll offset"]
    GetElementAtPoint["ElementFromPoint(x, y)"]
    CheckParent["ContainsElement(found)"]
    IsParent{{"Element contains<br/>found element?"}}
    
    ReturnPoint["Return point"]
    
    Interactable --> CheckPointerEvents
    CheckPointerEvents --> PointerNone
    PointerNone -->|Yes| ErrNoPointerEvents["NoPointerEventsError"]
    PointerNone -->|No| GetShape
    
    GetShape --> CheckInside
    CheckInside --> HasPoint
    HasPoint -->|No| ErrInvisible["InvisibleShapeError"]
    HasPoint -->|Yes| GetScroll
    
    GetScroll --> GetElementAtPoint
    GetElementAtPoint --> CheckParent
    CheckParent --> IsParent
    IsParent -->|No| ErrCovered["CoveredError"]
    IsParent -->|Yes| ReturnPoint
```

**Sources:** [element.go:143-192]()

The `Interactable()` method performs comprehensive checks:
1. **Pointer Events**: CSS `pointer-events` must not be `none` [element.go:147-154]()
2. **Visible Shape**: Element must have a visible bounding box [element.go:156-165]()
3. **Not Covered**: Element at the center point must be the element itself or a child [element.go:172-191]()

Returns a clickable point or one of these errors:
- `NoPointerEventsError`: Element has `pointer-events: none`
- `InvisibleShapeError`: Element has no visible shape or is outside viewport
- `CoveredError`: Element is covered by another element

All three error types wrap `NotInteractableError` [error.go:114-174]()

### State Query Methods

| Method | Returns | Description | File Reference |
|--------|---------|-------------|----------------|
| `Visible()` | `bool` | Element has visible dimensions | [element.go:500-507]() |
| `Disabled()` | `bool` | `disabled` property is true | [element.go:397-404]() |
| `Attribute(name)` | `*string` | HTML attribute value | [element.go:368-383]() |
| `Property(name)` | `gson.JSON` | JavaScript property value | [element.go:385-395]() |
| `Text()` | `string` | Visible text content | [element.go:482-489]() |
| `HTML()` | `string` | Outer HTML | [element.go:491-498]() |
| `Matches(selector)` | `bool` | Matches CSS selector | [element.go:359-366]() |

**Sources:** [element.go:359-507]()

### Wait Methods

Wait methods retry until a condition is met or context times out:

```mermaid
graph TB
    subgraph "Wait Methods"
        WaitVisible["WaitVisible()"]
        WaitInvisible["WaitInvisible()"]
        WaitEnabled["WaitEnabled()"]
        WaitWritable["WaitWritable()"]
        WaitInteractable["WaitInteractable()"]
        WaitStable["WaitStable(duration)"]
        WaitStableRAF["WaitStableRAF()"]
        WaitLoad["WaitLoad()"]
    end
    
    subgraph "Retry Logic"
        Wait["el.Wait(jsCondition)"]
        PageWait["page.Wait(opts)"]
        UtilsRetry["utils.Retry(ctx, sleeper, fn)"]
    end
    
    WaitVisible --> Wait
    WaitInvisible --> Wait
    WaitEnabled --> Wait
    WaitWritable --> Wait
    
    WaitInteractable --> UtilsRetry
    WaitInteractable --> ScrollIntoView
    WaitInteractable --> Interactable
    
    WaitStable --> CheckShape1["Get Shape()"]
    WaitStable --> Sleep["time.Sleep(duration)"]
    WaitStable --> CheckShape2["Get Shape() again"]
    WaitStable --> Compare["DeepEqual shapes"]
    
    WaitStableRAF --> CheckShape3["Get Shape()"]
    WaitStableRAF --> WaitRepaint["WaitRepaint()"]
    WaitStableRAF --> CheckShape4["Get Shape() again"]
    
    Wait --> PageWait
    PageWait --> UtilsRetry
```

**Sources:** [element.go:509-636]()

Wait method categories:

**JavaScript-based waits** (retry until JS returns true):
- `WaitVisible()`: Checks element visibility via helper JS [element.go:612-616]()
- `WaitInvisible()`: Waits for element to be hidden [element.go:632-636]()
- `WaitEnabled()`: Checks `!this.disabled` [element.go:618-623]()
- `WaitWritable()`: Checks `!this.readonly` [element.go:625-630]()
- `WaitLoad()`: For images/media, waits for load event [element.go:509-514]()

**Shape-based waits**:
- `WaitStable(duration)`: Polls shape until unchanged for duration [element.go:516-551]()
- `WaitStableRAF()`: Waits for 2 animation frames with same shape [element.go:553-583]()

**Interaction-based waits**:
- `WaitInteractable()`: Retries `Interactable()` check with scrolling [element.go:585-605]()

## Element Querying

Elements can query for child elements using the same methods as `Page`:

```mermaid
graph TB
    subgraph "Query Methods on Element"
        Element["el.Element(selector)"]
        ElementX["el.ElementX(xpath)"]
        ElementR["el.ElementR(selector, regex)"]
        ElementByJS["el.ElementByJS(js)"]
        Elements["el.Elements(selector)"]
        ElementsX["el.ElementsX(xpath)"]
        ElementsByJS["el.ElementsByJS(js)"]
    end
    
    subgraph "Traversal Methods"
        Parent["el.Parent()"]
        Parents["el.Parents(selector)"]
        Next["el.Next()"]
        Previous["el.Previous()"]
    end
    
    subgraph "Special Queries"
        ShadowRoot["el.ShadowRoot()"]
        Frame["el.Frame()"]
    end
    
    Element --> SearchResult["SearchResult object"]
    Elements --> ElementList["Elements slice"]
    
    Parent --> ElementByJS2["ElementByJS('() => this.parentElement')"]
    Next --> ElementByJS3["ElementByJS('() => this.nextElementSibling')"]
    Previous --> ElementByJS4["ElementByJS('() => this.previousElementSibling')"]
    
    ShadowRoot --> Describe["Describe(depth=1)"]
    Describe --> ResolveNode["DOMResolveNode(backendNodeID)"]
    
    Frame --> Describe2["Describe(depth=1)"]
    Frame --> FrameID["Extract node.FrameID"]
    Frame --> CreatePage["Create Page with FrameID"]
```

**Sources:** [query.go:multiple](), [element.go:437-471]()

Query methods on elements work identically to page-level queries but search within the element's subtree. See [Query System](#3.5) for detailed documentation.

Special navigation methods:
- `Parent()`: Returns parent element [query.go:line]()
- `Parents(selector)`: Returns all ancestor elements matching selector [query.go:line]()
- `Next()`: Returns next sibling element [query.go:line]()
- `Previous()`: Returns previous sibling element [query.go:line]()

## Advanced Element Features

### Element Shape and Bounds

```mermaid
graph LR
    Shape["el.Shape()"]
    GetContentQuads["proto.DOMGetContentQuads"]
    QuadsResult["DOMGetContentQuadsResult"]
    
    Shape --> GetContentQuads
    GetContentQuads --> QuadsResult
    
    QuadsResult --> Quads["Quads: []Quad"]
    Quads --> Polygon1["Quad 1: [4]float64"]
    Quads --> Polygon2["Quad 2: [4]float64"]
    Quads --> PolygonN["Quad N: [4]float64"]
    
    QuadsResult --> Methods["Helper Methods"]
    Methods --> Box["Box(): x, y, width, height"]
    Methods --> OnePointInside["OnePointInside(): *Point"]
    
    Note["Each Quad is 4 points<br/>(x1,y1, x2,y2, x3,y3, x4,y4)<br/>defining a polygon"]
    Polygon1 -.-> Note
```

**Sources:** [element.go:194-203](), [lib/proto/dom.go]()

The `Shape()` method returns the element's content quads, which can represent:
- Simple rectangles for most elements
- Multiple polygons for wrapped inline elements
- Transformed shapes for CSS-transformed elements

Useful for:
- Computing click points with `OnePointInside()`
- Checking element bounds with `Box()`
- Detecting when element moves or resizes

### Shadow DOM Navigation

```mermaid
graph TB
    Element["Element<br/>(host element)"]
    ShadowRoot["el.ShadowRoot()"]
    
    ShadowRoot --> Describe["Describe(depth=1, pierce=false)"]
    Describe --> DOMNode["proto.DOMNode"]
    DOMNode --> CheckShadowRoots["Check node.ShadowRoots"]
    
    CheckShadowRoots --> HasShadow{{"Has shadow<br/>root?"}}
    HasShadow -->|No| ErrNoShadow["NoShadowRootError"]
    HasShadow -->|Yes| GetBackendID["Get BackendNodeID"]
    
    GetBackendID --> ResolveNode["DOMResolveNode"]
    ResolveNode --> RemoteObject["RuntimeRemoteObject"]
    RemoteObject --> ElementFromObject["ElementFromObject()"]
    ElementFromObject --> ShadowElement["Element<br/>(shadow root)"]
    
    ShadowElement --> QueryInShadow["Can query elements<br/>inside shadow DOM"]
```

**Sources:** [element.go:436-455]()

Shadow DOM allows encapsulated DOM trees. The `ShadowRoot()` method:
1. Describes the element to get DOM node info [element.go:438]()
2. Extracts the shadow root's `BackendNodeID` [element.go:443-447]()
3. Resolves it to a remote object [element.go:449-452]()
4. Returns an `Element` representing the shadow root [element.go:454]()

Once you have the shadow root element, you can query within it like any other element.

### Iframe Navigation

```mermaid
graph TB
    IframeElement["Element<br/>(iframe element)"]
    Frame["el.Frame()"]
    
    Frame --> Describe["Describe(depth=1)"]
    Describe --> ExtractFrameID["Extract node.FrameID"]
    
    ExtractFrameID --> ClonePage["Clone parent Page"]
    ClonePage --> SetFrameID["Set FrameID on clone"]
    SetFrameID --> ResetJSCtx["Reset jsCtxID"]
    SetFrameID --> LinkElement["Set element field"]
    
    SetFrameID --> FramePage["Page instance<br/>(for iframe)"]
    
    FramePage --> CanUse["Can use all Page methods:<br/>Navigate, Eval, Element, etc."]
    
    Note["The returned Page represents<br/>the iframe's browsing context<br/>Same TargetID, different FrameID"]
    FramePage -.-> Note
```

**Sources:** [element.go:457-471]()

The `Frame()` method creates a `Page` instance for an iframe:
1. Describes the element to get its `FrameID` [element.go:459-462]()
2. Clones the parent page [element.go:464]()
3. Sets the iframe's `FrameID` [element.go:465]()
4. Initializes a new JavaScript context ID [element.go:466]()
5. Links back to the iframe element [element.go:467]()

The returned `Page` has:
- Same `TargetID` as parent (same browser tab)
- Different `FrameID` (different JavaScript execution context)
- Same `SessionID` (same CDP session)

### Element Description

```mermaid
graph LR
    Describe["el.Describe(depth, pierce)"]
    DOMDescribe["proto.DOMDescribeNode"]
    
    Describe --> DOMDescribe
    DOMDescribe --> DOMNode["proto.DOMNode"]
    
    DOMNode --> BasicInfo["Basic Info"]
    BasicInfo --> NodeName["NodeName: 'div'"]
    BasicInfo --> LocalName["LocalName: 'div'"]
    BasicInfo --> NodeType["NodeType: 1"]
    BasicInfo --> BackendNodeID["BackendNodeID: stable ID"]
    
    DOMNode --> Children["Children: []DOMNode<br/>(if depth > 0)"]
    DOMNode --> Attributes["Attributes: []string"]
    DOMNode --> ShadowRoots["ShadowRoots: []DOMNode"]
    DOMNode --> FrameID["FrameID: PageFrameID"]
    
    DepthParam["depth parameter:<br/>1 = immediate children<br/>-1 = entire subtree"]
    PierceParam["pierce parameter:<br/>true = traverse iframes<br/>and shadow DOM"]
    
    Describe -.-> DepthParam
    Describe -.-> PierceParam
```

**Sources:** [element.go:421-434]()

The `Describe()` method returns detailed DOM node information:
- `depth`: How deep to traverse (1 for immediate children, -1 for full subtree) [element.go:429]()
- `pierce`: Whether to traverse iframe and shadow DOM boundaries [element.go:429]()

Returns `proto.DOMNode` with:
- Node metadata (name, type, attributes)
- **BackendNodeID**: Stable identifier that persists across document updates [element.go:424-427]()
- Children array if depth > 0
- Shadow roots array
- FrameID if element is an iframe

Note: `NodeID` is always empty because it's unstable and reassigned on DOM updates [element.go:424-427]()

## Element Content and Resources

### Text and HTML Extraction

| Method | Returns | Behavior | File Reference |
|--------|---------|----------|----------------|
| `Text()` | `string` | Visible text content (innerText) | [element.go:482-489]() |
| `HTML()` | `string` | Outer HTML including element tag | [element.go:491-498]() |
| `CanvasToImage()` | `[]byte` | Canvas element as PNG/JPEG | [element.go:638-650]() |
| `Resource()` | `[]byte` | Resource content (e.g., image data) | [element.go:652-660]() |
| `BackgroundImage()` | `[]byte` | CSS background image data | [element.go:662-672]() |
| `Screenshot()` | `[]byte` | Element screenshot | [element.go:674-706]() |

**Sources:** [element.go:482-706]()

**Text vs HTML**:
- `Text()` uses JavaScript helper to get `innerText`, which reflects visible text only [element.go:484]()
- `HTML()` uses `proto.DOMGetOuterHTML` to get the complete markup [element.go:493]()

**Resource methods**:
- `Resource()`: Evaluates JS to get element's `src` URL, then fetches via `page.GetResource()` [element.go:654-659]()
- `BackgroundImage()`: Extracts URL from `backgroundImage` CSS property, then fetches [element.go:664-671]()
- `CanvasToImage()`: Calls canvas `toDataURL()` method [element.go:643]()

**Screenshot**:
1. Scrolls element into view [element.go:676-679]()
2. Captures full page screenshot [element.go:686-689]()
3. Gets element shape/bounds [element.go:692-695]()
4. Crops screenshot to element bounds [element.go:700-705]()

## Element Evaluation and JavaScript

Elements can execute JavaScript with `this` bound to the element:

```mermaid
graph TB
    subgraph "Element Evaluation Methods"
        Eval["el.Eval(js, params)"]
        Evaluate["el.Evaluate(opts)"]
    end
    
    subgraph "Evaluation Flow"
        SetThis["opts.This(el.Object)"]
        PageEvaluate["page.Evaluate(opts)"]
        CallFunctionOn["proto.RuntimeCallFunctionOn"]
    end
    
    Eval --> EvalOpts["Create EvalOptions<br/>ByPromise=true"]
    EvalOpts --> SetThis
    Evaluate --> SetThis
    
    SetThis --> PageEvaluate
    PageEvaluate --> CallFunctionOn
    
    CallFunctionOn --> ObjectID["ObjectID: el.Object.ObjectID"]
    CallFunctionOn --> Function["FunctionDeclaration: js"]
    CallFunctionOn --> AwaitPromise["AwaitPromise: true"]
    
    ObjectID --> ThisBinding["'this' bound to element"]
```

**Sources:** [element.go:727-735](), [eval.go:multiple]()

Element evaluation methods:
- `Eval(js, params)`: Shortcut for `Evaluate(Eval(js, params).ByPromise())` [element.go:728-730]()
- `Evaluate(opts)`: Evaluates with `this` bound to element [element.go:732-735]()

The evaluation automatically:
1. Sets `This(el.Object)` to bind the element [element.go:609-610](), [element.go:734]()
2. Uses the element's page context for CDP calls [element.go:734]()
3. Handles promise resolution if `ByPromise` is true

For general JavaScript evaluation details, see [JavaScript Evaluation](#3.4).

## Select Element Operations

Special methods for `<select>` elements:

```mermaid
graph TB
    Select["el.Select(selectors, selected, type)"]
    
    TypeCheck{{"Selector<br/>Type?"}}
    
    Select --> TypeCheck
    
    TypeCheck -->|Text| FindByText["Find options by text content"]
    TypeCheck -->|CSS| FindBySelector["Find options by CSS selector"]
    TypeCheck -->|Regex| FindByRegex["Find options by regex match"]
    
    FindByText --> EvalSelect["Evaluate js.Select helper"]
    FindBySelector --> EvalSelect
    FindByRegex --> EvalSelect
    
    EvalSelect --> SetSelected["Set option.selected = true/false"]
    SetSelected --> TriggerChange["Trigger change event"]
    
    TriggerChange --> CheckResult{{"Found options?"}}
    CheckResult -->|No| ErrNotFound["ElementNotFoundError"]
    CheckResult -->|Yes| Success["Return success"]
```

**Sources:** [element.go:337-357]()

The `Select()` method:
1. Takes array of selectors and whether to select/deselect [element.go:340]()
2. Supports three selector types: Text, CSS, Regex [element.go:340]()
3. Evaluates helper JS to find and toggle options [element.go:349]()
4. Returns `ElementNotFoundError` if no options match [element.go:353-355]()

Example usage:
```go
// Select by text content
el.Select([]string{"Option 1", "Option 2"}, true, rod.SelectorTypeText)

// Select by CSS selector  
el.Select([]string{"[value='opt1']"}, true, rod.SelectorTypeCSSSector)

// Deselect by regex
el.Select([]string{"^Option.*"}, false, rod.SelectorTypeRegex)
```

## File Upload

For file input elements:

```mermaid
graph LR
    SetFiles["el.SetFiles(paths)"]
    AbsolutePaths["utils.AbsolutePaths(paths)"]
    SetFileInputFiles["proto.DOMSetFileInputFiles"]
    
    SetFiles --> AbsolutePaths
    AbsolutePaths --> Resolved["Absolute file paths"]
    Resolved --> SetFileInputFiles
    
    SetFileInputFiles --> ObjectID["ObjectID: el.Object.ObjectID"]
    SetFileInputFiles --> Files["Files: []string<br/>(absolute paths)"]
    
    Files --> BrowserFS["Browser uses paths<br/>to populate file input"]
```

**Sources:** [element.go:406-419]()

The `SetFiles()` method:
1. Converts paths to absolute paths [element.go:408]()
2. Calls `proto.DOMSetFileInputFiles` with element's ObjectID [element.go:413-416]()
3. Browser populates the file input with the specified files

The files must be accessible to the browser process. For remote browsers, you may need to use a different approach.

## Error Handling

Element operations can fail with specific error types:

| Error Type | Cause | Unwraps To | File Reference |
|------------|-------|------------|----------------|
| `NotInteractableError` | Element cannot be clicked | - | [error.go:114-119]() |
| `InvisibleShapeError` | Element has no visible shape | `NotInteractableError` | [error.go:121-137]() |
| `CoveredError` | Element covered by another | `NotInteractableError` | [error.go:139-155]() |
| `NoPointerEventsError` | CSS pointer-events: none | `NotInteractableError` | [error.go:157-173]() |
| `NoShadowRootError` | Element has no shadow root | - | [error.go:182-193]() |
| `ElementNotFoundError` | Query found no elements | - | [error.go:56-61]() |
| `EvalError` | JavaScript error | - | [error.go:82-93]() |

**Sources:** [error.go:56-193]()

Error checking pattern:
```go
pt, err := el.Interactable()
if errors.Is(err, &rod.NotInteractableError{}) {
    // Handle not interactable
}

_, err = el.ShadowRoot()
if errors.Is(err, &rod.NoShadowRootError{}) {
    // Element has no shadow root
}
```

## Must API Pattern

Every element method has a `Must*` variant that panics on error:

```mermaid
graph LR
    subgraph "Error-returning Methods"
        Click["Click(button, count) error"]
        Text["Text() (string, error)"]
        Visible["Visible() (bool, error)"]
    end
    
    subgraph "Must Methods"
        MustClick["MustClick() *Element"]
        MustText["MustText() string"]
        MustVisible["MustVisible() bool"]
    end
    
    subgraph "Error Handler"
        EFunc["el.e(err)"]
        CheckErr{{"err != nil?"}}
        Panic["panic(err)"]
    end
    
    MustClick --> Click
    Click --> EFunc
    
    MustText --> Text
    Text --> EFunc
    
    MustVisible --> Visible  
    Visible --> EFunc
    
    EFunc --> CheckErr
    CheckErr -->|Yes| Panic
    CheckErr -->|No| Return["Return value"]
```

**Sources:** [must.go:726-1173](), [must.go:28-39]()

The `Must*` methods:
- Enable fluent chaining: `el.MustClick().MustType(keys).MustText()`
- Use the `e` field (type `eFunc`) to handle errors [element.go:30]()
- Default behavior is to panic, but customizable via `WithPanic()` [must.go:728-732]()

Common Must methods:
- `MustClick()`, `MustDoubleClick()`, `MustTap()` [must.go:774-789]()
- `MustInput(text)`, `MustType(keys)` [must.go:808-811]()
- `MustText()`, `MustHTML()` [must.go:909-921]()
- `MustVisible()`, `MustWaitVisible()` [must.go:923-952]()
- `MustElement(selector)`, `MustElements(selector)` [must.go:1046-1114]()

For error handling details, see [Error Handling](#9.2).

## Context and Timeouts

Elements inherit context from their parent page but can override it:

```mermaid
graph TB
    PageContext["page.ctx<br/>(from Page)"]
    ElementContext["el.ctx<br/>(inherited)"]
    
    PageContext --> ElementContext
    
    subgraph "Context Methods"
        Context["el.Context(ctx)"]
        Timeout["el.Timeout(duration)"]
        WithCancel["el.WithCancel()"]
        CancelTimeout["el.CancelTimeout()"]
        Sleeper["el.Sleeper(sleeper)"]
    end
    
    Context --> NewCtx["Returns Element clone<br/>with new context"]
    Timeout --> NewCtx2["Returns Element clone<br/>with timeout context"]
    WithCancel --> NewCtxCancel["Returns (Element, cancel)"]
    CancelTimeout --> NewCtx3["Returns Element clone<br/>with background context"]
    Sleeper --> NewCtx4["Returns Element clone<br/>with custom sleeper"]
    
    Operations["All element operations<br/>check el.ctx.Done()"]
    ElementContext --> Operations
```

**Sources:** [context.go:multiple]()

Context control methods:
- `Context(ctx)`: Clone element with custom context
- `Timeout(duration)`: Clone with timeout added to context
- `WithCancel()`: Clone with cancelable context, returns cancel function
- `CancelTimeout()`: Clone with background context (no timeout)
- `Sleeper(sleeper)`: Clone with custom retry sleeper

All element operations respect the context:
- Wait methods check `el.ctx.Done()` in retry loops
- CDP calls include context for cancellation
- Operations return `context.Canceled` or `context.DeadlineExceeded` when context ends

For more on context usage, see [Error Handling](#9.2).

## Performance Considerations

### Element Reuse vs. Re-query

```mermaid
graph TB
    subgraph "Approach 1: Store Element"
        Store1["el := page.Element(selector)"]
        Use1["el.Click()"]
        Use2["el.Input(text)"]
        Issue{{"Element becomes<br/>stale if DOM changes"}}
    end
    
    subgraph "Approach 2: Re-query"
        Query1["page.Element(selector).Click()"]
        Query2["page.Element(selector).Input(text)"]
        Safe["Always gets fresh element"]
    end
    
    Store1 --> Use1 --> Use2 --> Issue
    Query1 --> Safe
    Query2 --> Safe
    
    Issue -.-> DOMChange["If element removed/re-added:<br/>Operations may fail"]
    Safe -.-> Cost["Cost: Extra query for each operation"]
```

**Trade-offs:**

**Storing Elements**:
- Pro: Faster, no repeated queries
- Con: Can become stale if DOM changes
- Use case: Element won't be removed/replaced

**Re-querying**:
- Pro: Always fresh, handles dynamic DOM
- Con: Slower due to repeated queries
- Use case: Dynamic pages with frequent DOM changes

### Release and Memory

Elements hold remote object references in the browser:

```mermaid
graph LR
    subgraph "Browser Memory"
        RemoteObj1["RemoteObject 1"]
        RemoteObj2["RemoteObject 2"]
        RemoteObjN["RemoteObject N"]
    end
    
    subgraph "Automatic Release"
        PageReload["Page Reload"]
        PageClose["Page Close"]
    end
    
    subgraph "Manual Release"
        ElRelease["el.Release()"]
    end
    
    RemoteObj1 -.kept alive.-> GodotElement["Rod Element reference"]
    
    PageReload --> ReleaseAll["All remote objects released"]
    PageClose --> ReleaseAll
    
    ElRelease --> ReleaseOne["Single remote object released"]
    
    LongRunning["Long-running page<br/>that never reloads"]
    LongRunning -.should use.-> ElRelease
```

**Sources:** [element.go:709-711](), [page.go:999-1005]()

Remote objects are automatically released when:
- Page is closed [page.go:316-363]()
- Page is reloaded [page.go:218-238]()

Manual release with `el.Release()` is useful when:
- Page runs for a long time without reload
- Creating many temporary elements (e.g., in loops)
- Memory pressure is a concern

After release, the element's ObjectID becomes invalid and operations will fail.

---

# Page: JavaScript Evaluation

# JavaScript Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [input.go](input.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_eval.go](page_eval.go)
- [page_eval_test.go](page_eval_test.go)
- [page_test.go](page_test.go)

</details>



This page documents Rod's JavaScript evaluation system, which enables execution of JavaScript code in the browser context from Go. The evaluation system provides synchronous and asynchronous execution, remote object references, Go-to-JavaScript function binding, and automatic context management with helper function caching.

For element-level JavaScript execution, see [Element Object](#3.3). For injecting scripts into all frames, see `Page.AddScriptTag` and `Page.AddStyleTag` methods.

## Overview

Rod provides two primary methods for JavaScript evaluation:

| Method | Return Type | Use Case |
|--------|-------------|----------|
| `Page.Eval()` | `gson.JSON` | Quick evaluation with value return |
| `Page.Evaluate()` | `*proto.RuntimeRemoteObject` | Advanced evaluation with full control |

Both methods accept JavaScript functions or expressions and optional arguments. The underlying CDP communication happens through `proto.RuntimeCallFunctionOn` which executes code in the page's JavaScript context.

**Evaluation Flow Diagram**

```mermaid
graph TB
    UserCode["User Code<br/>page.Eval(js, args)"]
    
    EvalHelper["Eval()<br/>Creates EvalOptions"]
    
    Evaluate["Page.Evaluate()<br/>page_eval.go:123-147"]
    
    FormatArgs["formatArgs()<br/>page_eval.go:228-245<br/>Convert Go → JS args"]
    
    GetCtx["getJSCtxID()<br/>page_eval.go:324-361<br/>Get window object"]
    
    EnsureHelper["ensureJSHelper()<br/>page_eval.go:248-296<br/>Cache helper functions"]
    
    CallFn["proto.RuntimeCallFunctionOn<br/>Execute in browser"]
    
    Result["Return Result<br/>Value or RemoteObject"]
    
    UserCode --> EvalHelper
    EvalHelper --> Evaluate
    Evaluate --> FormatArgs
    Evaluate --> GetCtx
    FormatArgs --> EnsureHelper
    GetCtx --> CallFn
    FormatArgs --> CallFn
    CallFn --> Result
    
    subgraph "Retry Logic"
        Evaluate
        Retry["Retry on ErrCtxNotFound<br/>page_eval.go:130-143"]
        Evaluate --> Retry
        Retry --> GetCtx
    end
```

Sources: [page_eval.go:1-381](), [page.go:1-1062]()

## Basic JavaScript Evaluation

### The Eval Helper Function

The `Eval()` function creates an `EvalOptions` instance with sensible defaults for common use cases:

```go
// Creates EvalOptions with ByValue=true, AwaitPromise=false
opts := rod.Eval(`(a, b) => a + b`, 1, 2)
```

**Default Configuration:**
- `ByValue`: `true` - Returns plain JSON value instead of remote object reference
- `AwaitPromise`: `false` - Does not wait for promises
- `ThisObj`: `nil` - Uses page's window object as `this`
- `UserGesture`: `false` - Not treated as user-initiated

Sources: [page_eval.go:46-55]()

### Page.Eval() - Shortcut Method

`Page.Eval()` is a convenience wrapper that automatically enables promise awaiting:

```go
// Evaluates and awaits the promise, returns value by default
result, err := page.Eval(`() => fetch('/api').then(r => r.json())`)
value := result.Value  // gson.JSON
```

This method is equivalent to calling `page.Evaluate(Eval(js, args...).ByPromise())`.

Sources: [page_eval.go:118-120](), [page_eval_test.go:32-59]()

### Page.Evaluate() - Full Control

`Page.Evaluate()` provides complete control over evaluation options:

```go
// Return a remote object reference instead of value
obj, err := page.Evaluate(Eval(`() => document`).ByObject())

// Evaluate with custom this context
result, err := page.Evaluate(Eval(`function() { return this.tagName }`).This(element.Object))

// Mark as user gesture (affects APIs like clipboard)
result, err := page.Evaluate(Eval(`() => navigator.clipboard.writeText('text')`).ByUser())
```

The method automatically retries on `cdp.ErrCtxNotFound`, which occurs when a frame reloads or the JavaScript context becomes invalid.

Sources: [page_eval.go:123-147](), [page_eval_test.go:61-73]()

## EvalOptions Configuration

**EvalOptions Structure and Modifiers**

```mermaid
graph LR
    subgraph "EvalOptions Fields"
        ByValue["ByValue: bool<br/>Return JSON vs RemoteObject"]
        AwaitPromise["AwaitPromise: bool<br/>Wait for promises"]
        ThisObj["ThisObj: *RemoteObject<br/>Execution context"]
        JS["JS: string<br/>Function definition"]
        JSArgs["JSArgs: []interface{}<br/>Function arguments"]
        UserGesture["UserGesture: bool<br/>User-initiated flag"]
    end
    
    subgraph "Modifier Methods"
        ByObject[".ByObject()<br/>Sets ByValue=false"]
        ByPromise[".ByPromise()<br/>Sets AwaitPromise=true"]
        ByUser[".ByUser()<br/>Sets UserGesture=true"]
        This[".This(obj)<br/>Sets ThisObj"]
    end
    
    EvalOpts["EvalOptions Instance"]
    
    EvalOpts --> ByValue
    EvalOpts --> AwaitPromise
    EvalOpts --> ThisObj
    EvalOpts --> JS
    EvalOpts --> JSArgs
    EvalOpts --> UserGesture
    
    ByObject -.modifies.-> ByValue
    ByPromise -.modifies.-> AwaitPromise
    ByUser -.modifies.-> UserGesture
    This -.modifies.-> ThisObj
```

Sources: [page_eval.go:18-110]()

### Configuration Options

| Field | Type | Purpose | Default |
|-------|------|---------|---------|
| `ByValue` | `bool` | Return plain JSON instead of remote object | `true` (Eval), `false` (manual) |
| `AwaitPromise` | `bool` | Wait for promise resolution | `false` (Eval), `true` (Page.Eval) |
| `ThisObj` | `*proto.RuntimeRemoteObject` | The `this` binding in JavaScript | `nil` (window object) |
| `JS` | `string` | JavaScript function definition | Required |
| `JSArgs` | `[]interface{}` | Arguments passed to function | `[]` |
| `UserGesture` | `bool` | Treat as user-initiated action | `false` |

**Argument Type Handling:**

When passing arguments in `JSArgs`, the system handles different types:
- `*proto.RuntimeRemoteObject`: Passed as remote object reference
- `*js.Function`: Cached helper function (see Helper Caching section)
- Other types: Serialized as plain JSON values

Sources: [page_eval.go:228-245]()

### Remote Objects vs Values

```go
// Return value directly (ByValue=true, default for Eval)
value := page.MustEval(`() => ({a: 1, b: 2})`)
fmt.Println(value.Get("a").Int())  // 1

// Return remote object reference (ByValue=false)
obj := page.MustEvaluate(Eval(`() => document.body`).ByObject())
// Reuse object in subsequent calls
result := page.MustEval(`el => el.tagName`, obj)
fmt.Println(result.Str())  // "BODY"

// Release remote object when done
page.MustRelease(obj)
```

Remote object references remain valid until the page navigates or reloads. Use `Page.Release()` to explicitly free them when working with long-lived pages.

Sources: [page_eval.go:94-98](), [page_eval_test.go:141-147]()

## Exposing Go Functions to JavaScript

The `Page.Expose()` method creates bidirectional Go-JavaScript function bindings that survive page reloads.

**Expose Mechanism Flow**

```mermaid
graph TB
    ExposeCall["page.Expose(name, fn)"]
    
    AddBinding["proto.RuntimeAddBinding<br/>Register CDP binding<br/>page_eval.go:189"]
    
    InjectJS["Inject ExposeFunc helper<br/>Creates window.name<br/>page_eval.go:194"]
    
    AddScript["EvalOnNewDocument<br/>Persist across reloads<br/>page_eval.go:200"]
    
    EventLoop["EachEvent listener<br/>RuntimeBindingCalled<br/>page_eval.go:216-223"]
    
    JSCall["JavaScript calls<br/>window.exposedFunc(data)"]
    
    BindingEvent["RuntimeBindingCalled event<br/>Contains payload"]
    
    GoCallback["Go function fn()<br/>Executes in goroutine"]
    
    JSCallback["JavaScript callback<br/>Receives result/error"]
    
    ExposeCall --> AddBinding
    AddBinding --> InjectJS
    InjectJS --> AddScript
    ExposeCall --> EventLoop
    
    JSCall --> BindingEvent
    BindingEvent --> EventLoop
    EventLoop --> GoCallback
    GoCallback --> JSCallback
    
    subgraph "Browser Context"
        JSCall
        BindingEvent
        JSCallback
    end
    
    subgraph "Go Runtime"
        GoCallback
    end
```

Sources: [page_eval.go:186-226]()

### Usage Example

```go
page := browser.MustPage(url).MustWaitLoad()

// Expose Go function to JavaScript
stop, err := page.Expose("computeHash", func(data gson.JSON) (interface{}, error) {
    input := data.Get("text").Str()
    hash := md5.Sum([]byte(input))
    return hex.EncodeToString(hash[:]), nil
})
if err != nil {
    panic(err)
}
defer stop()  // Cleanup when done

// Call from JavaScript
result := page.MustEval(`() => computeHash({text: 'hello'})`)
fmt.Println(result.Str())  // "5d41402abc4b2a76b9719d911017c592"

// Survives reload
page.MustReload().MustWaitLoad()
result = page.MustEval(`() => computeHash({text: 'world'})`)  // Still works
```

**Implementation Details:**

1. **Binding Registration**: Creates a unique binding name (e.g., `_XyZ12345`) via `proto.RuntimeAddBinding`
2. **Function Injection**: Injects `js.ExposeFunc` helper that wraps the binding in a promise-based API
3. **Persistence**: Uses `EvalOnNewDocument` to re-inject on every navigation
4. **Event Handling**: Goroutine listens for `proto.RuntimeBindingCalled` events
5. **Callback Execution**: Executes Go function and returns result to JavaScript via another eval

Sources: [page_eval.go:186-226](), [page_eval_test.go:97-139]()

## Persistent Script Injection

### EvalOnNewDocument

`Page.EvalOnNewDocument()` registers JavaScript that executes before any page script runs, in every frame:

```go
// Inject into all frames before page scripts
remove, err := page.EvalOnNewDocument(`
    Object.defineProperty(navigator, 'webdriver', {
        get: () => false
    });
`)

// Navigate - script executes automatically
page.MustNavigate(url)

// Cleanup when done
err = remove()
```

This uses `proto.PageAddScriptToEvaluateOnNewDocument` which ensures the script runs:
- Before any page JavaScript
- In every frame (main and iframes)
- After every navigation

Sources: [page.go:879-892](), [page_eval_test.go:14-30]()

## JavaScript Context Management

Rod maintains a JavaScript execution context (window object) for each page/iframe and caches helper functions for performance.

**Context Management System**

```mermaid
graph TB
    subgraph "Page Fields"
        jsCtxID["jsCtxID: *proto.RuntimeRemoteObjectID<br/>Cached window object ID"]
        jsCtxLock["jsCtxLock: *sync.Mutex<br/>Context access lock"]
        helpers["helpers: map[jsCtxID]map[name]fnID<br/>Helper function cache"]
        helpersLock["helpersLock: *sync.Mutex<br/>Cache access lock"]
    end
    
    GetCtx["getJSCtxID()<br/>page_eval.go:324-361"]
    UnsetCtx["unsetJSCtxID()<br/>page_eval.go:363-368"]
    
    MainFrame["Main Frame<br/>RuntimeEvaluate window"]
    IFrame["Iframe<br/>DOMResolveNode + jsCtxIDByObjectID"]
    
    EnsureHelper["ensureJSHelper()<br/>page_eval.go:248-296"]
    GetHelper["getHelper()<br/>page_eval.go:298-314"]
    SetHelper["setHelper()<br/>page_eval.go:316-321"]
    
    Navigate["Navigate / Reload"]
    
    GetCtx --> jsCtxLock
    GetCtx --> MainFrame
    GetCtx --> IFrame
    
    Navigate --> UnsetCtx
    UnsetCtx --> jsCtxID
    
    EnsureHelper --> GetHelper
    EnsureHelper --> SetHelper
    GetHelper --> helpers
    SetHelper --> helpers
```

Sources: [page_eval.go:324-380](), [page.go:69-72]()

### Context Lifecycle

1. **Initialization**: Context ID is `nil` on page creation
2. **First Evaluation**: `getJSCtxID()` obtains window object reference
   - Main frame: `proto.RuntimeEvaluate{Expression: "window"}`
   - Iframe: Uses `DOMResolveNode` on iframe's content document
3. **Caching**: ID stored in `*jsCtxID` (pointer shared across page clones)
4. **Invalidation**: Set to empty string on navigation/reload
5. **Retry**: Evaluation automatically retries on `cdp.ErrCtxNotFound`

**Context Retry Logic:**

```go
// Automatic retry on context invalidation
for {
    res, err = p.evaluate(opts)
    if err != nil && errors.Is(err, cdp.ErrCtxNotFound) {
        // Context became invalid (e.g., page reloaded)
        if opts.ThisObj != nil {
            return nil, &ObjectNotFoundError{opts.ThisObj}
        }
        // Exponential backoff: 30ms → 3s
        backoff(p.ctx)
        p.unsetJSCtxID()  // Clear cache
        continue  // Retry
    }
    return
}
```

This handles race conditions where the page reloads during evaluation.

Sources: [page_eval.go:128-146]()

### Helper Function Caching

Rod caches JavaScript helper functions (from `lib/js` package) to avoid repeatedly sending function definitions:

**Helper Caching Flow**

```mermaid
graph TB
    EnsureHelper["ensureJSHelper(fn *js.Function)<br/>page_eval.go:248-296"]
    
    GetCtxID["getJSCtxID()<br/>Get window object"]
    
    CheckFns["Check js.Functions cache<br/>getHelper(jsCtxID, 'Functions')"]
    
    InjectFns["Inject js.Functions object<br/>RuntimeCallFunctionOn"]
    
    CheckFn["Check specific helper<br/>getHelper(jsCtxID, fn.Name)"]
    
    InjectDeps["Inject dependencies<br/>Recursive ensureJSHelper"]
    
    InjectFn["Inject helper function<br/>functions.fnName = definition"]
    
    CacheID["Cache RemoteObjectID<br/>setHelper(jsCtxID, fn.Name, id)"]
    
    ReturnID["Return cached ID"]
    
    EnsureHelper --> GetCtxID
    GetCtxID --> CheckFns
    
    CheckFns -->|Not Found| InjectFns
    CheckFns -->|Found| CheckFn
    InjectFns --> CheckFn
    
    CheckFn -->|Not Found| InjectDeps
    CheckFn -->|Found| ReturnID
    InjectDeps --> InjectFn
    InjectFn --> CacheID
    CacheID --> ReturnID
```

Sources: [page_eval.go:248-321]()

**Example: Using Cached Helpers**

```go
// First call: Injects js.WaitIdle helper and caches it
page.MustWaitIdle()

// Second call: Reuses cached helper (faster)
page.MustWaitIdle()

// After navigation: Cache cleared, helper re-injected
page.MustNavigate(url)
page.MustWaitIdle()  // Re-injects helper
```

The `helpers` map structure:
```
helpers[jsCtxID] = {
    "Functions": <remoteObjectID>,  // Container object
    "WaitIdle": <remoteObjectID>,   // Specific helper
    "Elements": <remoteObjectID>,   // Another helper
    ...
}
```

When a context becomes invalid (navigation/reload), the entire cache for that `jsCtxID` is discarded.

Sources: [page_eval.go:298-321](), [page.go:69-72]()

## Error Handling

### EvalError

Occurs when JavaScript code throws an exception:

```go
_, err := page.Eval(`() => notExist()`)
if evalErr, ok := err.(*rod.EvalError); ok {
    fmt.Println(evalErr.Error())
    // "eval js error: ReferenceError: notExist is not defined"
}
```

The error contains full exception details from `proto.RuntimeExceptionDetails`.

Sources: [page_eval.go:177-179](), [page_eval_test.go:53-58](), [errors.go:1-381]()

### ObjectNotFoundError

Occurs when evaluating with a `ThisObj` that no longer exists (e.g., after navigation):

```go
obj := page.MustEvaluate(Eval(`() => ({})`).ByObject())
page.MustNavigate(url)  // Invalidates obj

_, err := page.Evaluate(Eval(`() => 1`).This(obj))
// err is *rod.ObjectNotFoundError
```

Sources: [page_eval.go:131-133](), [page_eval_test.go:254-265](), [errors.go:1-381]()

### Context Destroyed Error

When a page closes or navigates during a long-running evaluation:

```go
// Start slow operation
go func() {
    _, err := page.Eval(`() => new Promise(r => setTimeout(r, 10000))`)
    // err is cdp.ErrCtxDestroyed
}()

// Navigate immediately
time.Sleep(100 * time.Millisecond)
page.MustNavigate(url)
```

Sources: [page_eval_test.go:149-166]()

## Advanced Patterns

### Reusing Remote Objects

Remote objects can be passed between evaluations for efficiency:

```go
// Get a helper function as an object
counter := page.MustEvaluate(Eval(`() => {
    let count = 0;
    return () => ++count;
}`).ByObject())

// Reuse the object multiple times
fmt.Println(page.MustEval(`f => f()`, counter).Int())  // 1
fmt.Println(page.MustEval(`f => f()`, counter).Int())  // 2
fmt.Println(page.MustEval(`f => f()`, counter).Int())  // 3

// Release when done
page.MustRelease(counter)
```

Sources: [page_eval_test.go:49-51](), [page.go:999-1005]()

### Concurrent Evaluations

Multiple goroutines can evaluate JavaScript concurrently on the same page:

```go
start := time.Now()
utils.All(func() {
    result := page.MustEval(`() => new Promise(r => setTimeout(r, 2500, 2))`)
}, func() {
    result := page.MustEval(`() => new Promise(r => setTimeout(r, 1500, 1))`)
})()
duration := time.Since(start)
// duration ≈ 2500ms (parallel execution)
```

Rod handles concurrent CDP calls safely through the browser's connection pool.

Sources: [page_eval_test.go:213-230]()

### Converting Objects to JSON

Use `Page.ObjectToJSON()` to extract values from remote objects:

```go
obj := page.MustEvaluate(Eval(`() => ({a: 1, b: [2, 3]})`).ByObject())
json := page.MustObjectToJSON(obj)
fmt.Println(json.Get("a").Int())      // 1
fmt.Println(json.Get("b.0").Int())    // 2

// For arrays of objects
objects := []*proto.RuntimeRemoteObject{obj1, obj2, obj3}
jsonArray := page.MustObjectsToJSON(objects)
```

Sources: [page.go:911-926](), [must.go:512-528](), [page_eval_test.go:869-874]()

## Performance Considerations

1. **Helper Caching**: Frequently-used helpers (from `lib/js`) are cached per context
2. **Remote Objects**: Reusing objects avoids re-evaluation and serialization overhead
3. **Concurrent Execution**: Multiple evals can run in parallel (CDP handles multiplexing)
4. **Context Invalidation**: Navigation/reload clears caches and invalidates objects
5. **Promise Awaiting**: Use `.ByPromise()` only when needed; polling is more expensive than direct calls

**Optimization Example:**

```go
// Inefficient: Re-injects helper every time
for i := 0; i < 1000; i++ {
    page.MustEval(`() => document.querySelectorAll('div').length`)
}

// Efficient: Helper cached after first call
for i := 0; i < 1000; i++ {
    page.MustElements("div")  // Uses cached js.Elements helper
}
```

Sources: [page_eval.go:248-296](), [page_eval_test.go:202-211]()

---

# Page: Query System

# Query System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_helpers.go](dev_helpers.go)
- [element.go](element.go)
- [element_test.go](element_test.go)
- [error.go](error.go)
- [query.go](query.go)
- [query_test.go](query_test.go)

</details>



## Purpose and Scope

The Query System provides mechanisms for locating elements within web pages using various selector strategies. This includes CSS selectors, XPath expressions, regex text matching, and custom JavaScript evaluation. The system handles retries, supports cross-boundary searching (iframes and shadow DOM), and provides race conditions for unpredictable page states.

For JavaScript execution within element contexts, see [JavaScript Evaluation](#3.4). For waiting strategies that complement querying, see [Wait Strategies](#9.3).

**Sources:** [query.go:1-544]()

---

## Overview

The query system is implemented primarily in [query.go]() and provides two levels of querying:
- **Page-level queries** - search from the page root
- **Element-level queries** - search from a specific element as root

All query methods support automatic retries using the configured sleeper until the element is found or a timeout occurs. Methods with the `Must` prefix panic on error, while standard methods return errors.

**Sources:** [query.go:1-544](), [element.go:1-755]()

---

## Selector Types

The query system supports four primary selector strategies, defined by the `SelectorType` enum:

| Selector Type | Purpose | Example |
|--------------|---------|---------|
| `SelectorTypeCSSSector` | Standard CSS selectors | `"button.submit"` |
| XPath (no enum) | XPath expressions | `"//button[@class='submit']"` |
| `SelectorTypeText` | Text content matching | `"Submit"` |
| `SelectorTypeRegex` | Regex pattern matching | `"^Submit.*"` |

**Sources:** [query.go:15-25]()

### Selector Type Architecture

```mermaid
graph TB
    User["User Code"]
    
    subgraph "Query Methods"
        Element["page.Element(selector)"]
        ElementX["page.ElementX(xpath)"]
        ElementR["page.ElementR(selector, regex)"]
        ElementByJS["page.ElementByJS(opts)"]
    end
    
    subgraph "JavaScript Helpers"
        JSElement["js.Element"]
        JSElementX["js.ElementX"]
        JSElementR["js.ElementR"]
    end
    
    subgraph "CDP Layer"
        RuntimeCallFunctionOn["proto.RuntimeCallFunctionOn"]
        RuntimeRemoteObject["proto.RuntimeRemoteObject"]
    end
    
    User --> Element
    User --> ElementX
    User --> ElementR
    User --> ElementByJS
    
    Element --> JSElement
    ElementX --> JSElementX
    ElementR --> JSElementR
    
    JSElement --> RuntimeCallFunctionOn
    JSElementX --> RuntimeCallFunctionOn
    JSElementR --> RuntimeCallFunctionOn
    ElementByJS --> RuntimeCallFunctionOn
    
    RuntimeCallFunctionOn --> RuntimeRemoteObject
```

**Sources:** [query.go:140-157](), [query.go:486-499]()

---

## Page-Level Query Methods

### Basic Query Methods

The `Page` type provides several query methods, each designed for different selector types:

#### CSS Selector Queries

```go
// Single element
func (p *Page) Element(selector string) (*Element, error)
func (p *Page) Has(selector string) (bool, *Element, error)

// Multiple elements
func (p *Page) Elements(selector string) (Elements, error)
```

**Implementation:** The `Element` method internally calls `ElementByJS` with the `js.Element` helper function:

**Sources:** [query.go:140-144](), [query.go:195-198](), [query.go:104-114]()

#### XPath Queries

```go
// Single element
func (p *Page) ElementX(xPath string) (*Element, error)
func (p *Page) HasX(selector string) (bool, *Element, error)

// Multiple elements
func (p *Page) ElementsX(xpath string) (Elements, error)
```

**Sources:** [query.go:152-156](), [query.go:200-203](), [query.go:116-126]()

#### Regex Text Matching

```go
// Find element by CSS selector + text content regex
func (p *Page) ElementR(selector, jsRegex string) (*Element, error)
func (p *Page) HasR(selector, jsRegex string) (bool, *Element, error)
```

The `jsRegex` parameter is a JavaScript regex pattern that matches against the element's display text.

**Sources:** [query.go:146-150](), [query.go:128-138]()

### Has Methods vs Query Methods

The `Has` family of methods differs from standard query methods:

| Aspect | Query Methods | Has Methods |
|--------|--------------|-------------|
| Not Found | Returns `ElementNotFoundError` | Returns `(false, nil, nil)` |
| Retry Behavior | Uses page's sleeper | Uses `NotFoundSleeper` (no retry) |
| Use Case | When element must exist | When checking existence conditionally |

**Sources:** [query.go:104-138]()

---

## Custom JavaScript Queries

### ElementByJS

The `ElementByJS` method provides the most flexible querying mechanism by accepting custom JavaScript code:

```go
func (p *Page) ElementByJS(opts *EvalOptions) (*Element, error)
```

**Retry Mechanism:**
1. Executes JavaScript with `ByObject()` flag set
2. If result is `null`, retries using the configured sleeper
3. Validates result is a DOM node (subtype must be `RuntimeRemoteObjectSubtypeNode`)
4. Returns `ExpectElementError` if result is not an element

**Sources:** [query.go:158-193]()

### ElementsByJS

For queries returning multiple elements:

```go
func (p *Page) ElementsByJS(opts *EvalOptions) (Elements, error)
```

**Process:**
1. Executes JavaScript, expecting an array result
2. Validates result subtype is `RuntimeRemoteObjectSubtypeArray`
3. Calls `RuntimeGetProperties` to get array elements
4. Filters out `__proto__` and `length` properties
5. Validates each element is a DOM node
6. Converts to `Element` objects via `ElementFromObject`

**Sources:** [query.go:205-246]()

### Query Execution Flow

```mermaid
graph TB
    Start["Page.ElementByJS(opts)"]
    Retry["utils.Retry loop"]
    Eval["Page.Evaluate(opts.ByObject())"]
    CheckNull{"Result == null?"}
    CheckNode{"Result subtype<br/>== node?"}
    CreateElement["Page.ElementFromObject(res)"]
    ReturnElement["Return Element"]
    ReturnError["Return<br/>ExpectElementError"]
    ContinueRetry["Continue retry"]
    
    Start --> Retry
    Retry --> Eval
    Eval --> CheckNull
    CheckNull -->|Yes| ContinueRetry
    CheckNull -->|No| CheckNode
    CheckNode -->|No| ReturnError
    CheckNode -->|Yes| CreateElement
    CreateElement --> ReturnElement
    ContinueRetry --> Retry
```

**Sources:** [query.go:158-193]()

---

## Search System

The `Search` method provides advanced cross-boundary element searching that traverses iframes and shadow DOM trees:

```go
func (p *Page) Search(query string) (*SearchResult, error)
```

### Search Capabilities

The `query` parameter accepts:
- Plain text strings
- CSS selectors
- XPath expressions

The method automatically searches:
- Main document
- Nested iframes (including cross-domain iframes)
- Shadow DOM trees (with `IncludeUserAgentShadowDOM: true`)

**Sources:** [query.go:248-317]()

### SearchResult Type

```go
type SearchResult struct {
    *proto.DOMPerformSearchResult
    page    *Page
    restore func()
    First   *Element  // First matched element
}
```

**Methods:**
- `Get(i, l int) (Elements, error)` - Retrieve elements at specific indices
- `All() (Elements, error)` - Retrieve all matched elements
- `Release()` - Clean up search resources

**Sources:** [query.go:319-363]()

### Search Implementation Details

```mermaid
sequenceDiagram
    participant User
    participant Page
    participant CDP as Chrome DevTools
    participant SearchResult
    
    User->>Page: Search(query)
    Page->>Page: EnableDomain(DOMEnable)
    
    loop Retry until found
        Page->>CDP: DOMPerformSearch
        CDP-->>Page: SearchID, ResultCount
        
        alt ResultCount > 0
            Page->>CDP: DOMGetSearchResults(0, 1)
            CDP-->>Page: NodeIDs[0]
            
            alt NodeID == 0
                Page->>CDP: DOMGetDocument (reset)
                Note over Page: Continue retry
            else NodeID valid
                Page->>Page: ElementFromNode(NodeID)
                Page-->>SearchResult: Create with First element
            end
        else ResultCount == 0
            Note over Page: Continue retry
        end
    end
    
    SearchResult-->>User: Return SearchResult
    User->>SearchResult: Get(i, l)
    SearchResult->>CDP: DOMGetSearchResults(i, i+l)
    CDP-->>SearchResult: NodeIDs
    SearchResult-->>User: Elements
    User->>SearchResult: Release()
    SearchResult->>CDP: DOMDiscardSearchResults
```

**Sources:** [query.go:248-363]()

### Search vs Standard Queries

| Feature | Standard Queries | Search |
|---------|-----------------|--------|
| Scope | Single frame/document | Cross-frame, cross-shadow-DOM |
| Input Types | Specific (CSS/XPath/Text) | Flexible (all types) |
| Result Access | Immediate | Paginated via SearchResult |
| DOM Enable | Not required | Enables `proto.DOMEnable` |
| Resource Cleanup | Automatic | Manual via `Release()` |

**Sources:** [query.go:248-363](), [query.go:140-246]()

---

## Race Context

The `RaceContext` allows racing multiple query conditions, returning when the first one succeeds:

```go
rc := page.Race().
    Element("button.submit").Handle(func(el *Element) error {
        // Handle submit button
        return nil
    }).
    Element("button.cancel").Handle(func(el *Element) error {
        // Handle cancel button
        return nil
    }).
    Do()
```

**Sources:** [query.go:370-457]()

### RaceContext Architecture

```mermaid
graph TB
    subgraph "RaceContext Structure"
        RaceContext["RaceContext"]
        Page["page *Page"]
        Branches["branches []*raceBranch"]
        
        RaceContext --> Page
        RaceContext --> Branches
    end
    
    subgraph "raceBranch Structure"
        Branch["raceBranch"]
        Condition["condition func(*Page) (*Element, error)"]
        Callback["callback func(*Element) error"]
        
        Branch --> Condition
        Branch --> Callback
    end
    
    subgraph "Builder Methods"
        Element["Element(selector)"]
        ElementX["ElementX(selector)"]
        ElementR["ElementR(selector, regex)"]
        ElementByJS["ElementByJS(opts)"]
        Search["Search(query)"]
        ElementFunc["ElementFunc(fn)"]
        Handle["Handle(callback)"]
    end
    
    Branches --> Branch
    Element --> Branch
    ElementX --> Branch
    ElementR --> Branch
    ElementByJS --> Branch
    Search --> Branch
    ElementFunc --> Branch
    Handle --> Callback
```

**Sources:** [query.go:365-374]()

### RaceContext Methods

**Branch Builders:**
```go
func (rc *RaceContext) Element(selector string) *RaceContext
func (rc *RaceContext) ElementX(selector string) *RaceContext
func (rc *RaceContext) ElementR(selector, regex string) *RaceContext
func (rc *RaceContext) ElementByJS(opts *EvalOptions) *RaceContext
func (rc *RaceContext) Search(query string) *RaceContext
func (rc *RaceContext) ElementFunc(fn func(*Page) (*Element, error)) *RaceContext
```

**Handler and Execution:**
```go
func (rc *RaceContext) Handle(callback func(*Element) error) *RaceContext
func (rc *RaceContext) Do() (*Element, error)
```

**Sources:** [query.go:381-457]()

### Race Execution Flow

The `Do()` method implements the race logic:

1. Enters retry loop using page's sleeper
2. For each branch, attempts to find element using `NotFoundSleeper` (no retry)
3. If element found:
   - Executes branch callback (if present)
   - Returns element immediately
4. If no branch succeeds, retries entire process

**Sources:** [query.go:437-457]()

```mermaid
graph TB
    Start["RaceContext.Do()"]
    RetryLoop["Retry loop<br/>(page sleeper)"]
    IterateBranches["Iterate branches"]
    TryCondition["Execute branch.condition<br/>(with NotFoundSleeper)"]
    CheckFound{"Element found?"}
    CheckCallback{"Has callback?"}
    ExecuteCallback["Execute callback"]
    ReturnElement["Return element"]
    NextBranch["Next branch"]
    CheckMoreBranches{"More branches?"}
    ContinueRetry["Continue retry"]
    
    Start --> RetryLoop
    RetryLoop --> IterateBranches
    IterateBranches --> TryCondition
    TryCondition --> CheckFound
    CheckFound -->|Yes| CheckCallback
    CheckFound -->|No| NextBranch
    CheckCallback -->|Yes| ExecuteCallback
    CheckCallback -->|No| ReturnElement
    ExecuteCallback --> ReturnElement
    NextBranch --> CheckMoreBranches
    CheckMoreBranches -->|Yes| TryCondition
    CheckMoreBranches -->|No| ContinueRetry
    ContinueRetry --> RetryLoop
```

**Sources:** [query.go:437-457]()

---

## Element-Level Queries

Elements themselves can be queried to find child elements:

```go
func (el *Element) Element(selector string) (*Element, error)
func (el *Element) ElementX(xPath string) (*Element, error)
func (el *Element) ElementR(selector, jsRegex string) (*Element, error)
func (el *Element) ElementByJS(opts *EvalOptions) (*Element, error)
func (el *Element) Elements(selector string) (Elements, error)
func (el *Element) ElementsX(xpath string) (Elements, error)
func (el *Element) ElementsByJS(opts *EvalOptions) (Elements, error)
```

**Key Difference:** Element queries use `opts.This(el.Object)` to set the JavaScript `this` context to the element, scoping the search to descendants.

**Sources:** [query.go:486-543]()

### Element Navigation Methods

Additional methods for DOM tree navigation:

```go
func (el *Element) Parent() (*Element, error)           // Parent element
func (el *Element) Parents(selector string) (Elements, error)  // Ancestor elements matching selector
func (el *Element) Next() (*Element, error)              // Next sibling
func (el *Element) Previous() (*Element, error)          // Previous sibling
```

**Sources:** [query.go:510-528]()

### Element Query Implementation

Element queries delegate to page-level queries with modified context:

```go
func (el *Element) ElementByJS(opts *EvalOptions) (*Element, error) {
    e, err := el.page.Context(el.ctx).Sleeper(NotFoundSleeper).ElementByJS(opts.This(el.Object))
    if err != nil {
        return nil, err
    }
    return e.Sleeper(el.sleeper), nil
}
```

**Process:**
1. Uses element's context (`el.ctx`) for timeout/cancellation
2. Uses `NotFoundSleeper` initially (no retry during search)
3. Sets `This(el.Object)` to scope JavaScript to element
4. Restores element's sleeper to result

**Sources:** [query.go:501-508]()

---

## Helper Types

### Elements Type

The `Elements` type is a slice of `*Element` with convenience methods:

```go
type Elements []*Element

func (els Elements) First() *Element  // Returns first or nil
func (els Elements) Last() *Element   // Returns last or nil
func (els Elements) Empty() bool      // True if empty
```

**Sources:** [query.go:27-49]()

### Pages Type

Similar helper type for page collections:

```go
type Pages []*Page

func (ps Pages) First() *Page
func (ps Pages) Last() *Page
func (ps Pages) Empty() bool
func (ps Pages) Find(selector string) (*Page, error)
func (ps Pages) FindByURL(jsRegex string) (*Page, error)
```

The `Find` and `FindByURL` methods search for pages containing specific elements or matching URL patterns.

**Sources:** [query.go:51-102]()

---

## Retry and Sleeper Mechanism

### Default Retry Behavior

All query methods (except `Has*` variants) use the configured sleeper for retries:

```go
// Default: retries until found or timeout
element, err := page.Element("button")

// Custom sleeper: max 5 attempts
element, err := page.Sleeper(func() utils.Sleeper {
    return utils.CountSleeper(5)
}).Element("button")

// No retry: immediate failure
element, err := page.Sleeper(NotFoundSleeper).Element("button")
```

**Sources:** [query.go:162-182]()

### NotFoundSleeper

The `NotFoundSleeper` returns `ElementNotFoundError` on the first call, disabling retry:

```go
func NotFoundSleeper() utils.Sleeper {
    return func(context.Context) error {
        return &ElementNotFoundError{}
    }
}
```

Used internally by:
- `Has*` methods
- Race branch conditions
- Element-level queries (before restoring element's sleeper)

**Sources:** [error.go:63-68](), [query.go:106-107](), [query.go:442](), [query.go:503]()

### Retry Implementation Pattern

```mermaid
graph TB
    Start["Query method called"]
    UtilsRetry["utils.Retry(ctx, sleeper, fn)"]
    ExecuteFn["Execute query function"]
    CheckResult{"Result found?"}
    CheckError{"Has error?"}
    ReturnTrue["Return (true, nil)"]
    ReturnFalse["Return (false, nil)"]
    ReturnError["Return (true, err)"]
    Sleep["Sleep using sleeper"]
    CheckTimeout{"Context<br/>timeout?"}
    TimeoutError["Return timeout error"]
    
    Start --> UtilsRetry
    UtilsRetry --> ExecuteFn
    ExecuteFn --> CheckResult
    CheckResult -->|Found| ReturnTrue
    CheckResult -->|Not found| CheckError
    CheckError -->|Yes| ReturnError
    CheckError -->|No| ReturnFalse
    ReturnFalse --> Sleep
    Sleep --> CheckTimeout
    CheckTimeout -->|No| ExecuteFn
    CheckTimeout -->|Yes| TimeoutError
```

**Sources:** [query.go:167-182](), [query.go:440-455](), [query.go:257-311]()

---

## Error Types

### ElementNotFoundError

Returned when an element cannot be found:

```go
type ElementNotFoundError struct{}

func (e *ElementNotFoundError) Error() string {
    return "cannot find element"
}
```

**Sources:** [error.go:56-61]()

### ExpectElementError

Returned when JavaScript returns a non-element value:

```go
type ExpectElementError struct {
    *proto.RuntimeRemoteObject
}
```

**Sources:** [error.go:32-42](), [query.go:189]()

### ExpectElementsError

Returned when JavaScript doesn't return an array of elements:

```go
type ExpectElementsError struct {
    *proto.RuntimeRemoteObject
}
```

**Sources:** [error.go:44-54](), [query.go:213-214](), [query.go:233-235]()

### PageNotFoundError

Returned by `Pages.Find` and `Pages.FindByURL`:

```go
type PageNotFoundError struct{}
```

**Sources:** [error.go:175-180](), [query.go:86](), [query.go:101]()

---

## Query Method Taxonomy

```mermaid
graph TB
    subgraph "Page Query Methods"
        PageElement["Element(selector)"]
        PageElementX["ElementX(xpath)"]
        PageElementR["ElementR(selector, regex)"]
        PageElementByJS["ElementByJS(opts)"]
        PageElements["Elements(selector)"]
        PageElementsX["ElementsX(xpath)"]
        PageElementsByJS["ElementsByJS(opts)"]
        PageSearch["Search(query)"]
        PageHas["Has(selector)"]
        PageHasX["HasX(selector)"]
        PageHasR["HasR(selector, regex)"]
    end
    
    subgraph "Element Query Methods"
        ElElement["Element(selector)"]
        ElElementX["ElementX(xpath)"]
        ElElementR["ElementR(selector, regex)"]
        ElElementByJS["ElementByJS(opts)"]
        ElElements["Elements(selector)"]
        ElElementsX["ElementsX(xpath)"]
        ElElementsByJS["ElementsByJS(opts)"]
        ElHas["Has(selector)"]
        ElHasX["HasX(selector)"]
        ElHasR["HasR(selector, regex)"]
        ElParent["Parent()"]
        ElParents["Parents(selector)"]
        ElNext["Next()"]
        ElPrevious["Previous()"]
    end
    
    subgraph "Race Methods"
        RaceElement["Race().Element()"]
        RaceElementX["Race().ElementX()"]
        RaceElementR["Race().ElementR()"]
        RaceElementByJS["Race().ElementByJS()"]
        RaceSearch["Race().Search()"]
        RaceElementFunc["Race().ElementFunc()"]
        RaceHandle["Race().Handle()"]
        RaceDo["Race().Do()"]
    end
    
    subgraph "Search Methods"
        SearchGet["SearchResult.Get()"]
        SearchAll["SearchResult.All()"]
        SearchRelease["SearchResult.Release()"]
    end
    
    subgraph "Helper Types"
        ElementsFirst["Elements.First()"]
        ElementsLast["Elements.Last()"]
        ElementsEmpty["Elements.Empty()"]
        PagesFind["Pages.Find()"]
        PagesFindByURL["Pages.FindByURL()"]
    end
```

**Sources:** [query.go:1-544]()

---

## Code Entity Reference

### Key Types and Their Locations

| Type | File | Purpose |
|------|------|---------|
| `SelectorType` | [query.go:16]() | Enum for selector types |
| `Elements` | [query.go:28]() | Slice of Element pointers with helpers |
| `Pages` | [query.go:52]() | Slice of Page pointers with helpers |
| `RaceContext` | [query.go:371]() | Context for racing multiple conditions |
| `raceBranch` | [query.go:365]() | Individual branch in race |
| `SearchResult` | [query.go:320]() | Handler for DOM search results |

### Key Functions by Feature

**Basic CSS Queries:**
- [query.go:142-144]() - `Page.Element`
- [query.go:195-198]() - `Page.Elements`
- [query.go:486-489]() - `Element.Element`
- [query.go:530-533]() - `Element.Elements`

**XPath Queries:**
- [query.go:154-156]() - `Page.ElementX`
- [query.go:200-203]() - `Page.ElementsX`
- [query.go:496-499]() - `Element.ElementX`
- [query.go:535-538]() - `Element.ElementsX`

**Regex Text Queries:**
- [query.go:148-150]() - `Page.ElementR`
- [query.go:491-494]() - `Element.ElementR`

**JavaScript Queries:**
- [query.go:162-193]() - `Page.ElementByJS`
- [query.go:206-246]() - `Page.ElementsByJS`
- [query.go:502-508]() - `Element.ElementByJS`
- [query.go:540-543]() - `Element.ElementsByJS`

**Search System:**
- [query.go:251-317]() - `Page.Search`
- [query.go:331-352]() - `SearchResult.Get`
- [query.go:355-357]() - `SearchResult.All`
- [query.go:360-363]() - `SearchResult.Release`

**Race Context:**
- [query.go:377-379]() - `Page.Race`
- [query.go:390-394]() - `RaceContext.Element`
- [query.go:396-401]() - `RaceContext.ElementX`
- [query.go:403-408]() - `RaceContext.ElementR`
- [query.go:410-415]() - `RaceContext.ElementByJS`
- [query.go:417-427]() - `RaceContext.Search`
- [query.go:381-387]() - `RaceContext.ElementFunc`
- [query.go:432-435]() - `RaceContext.Handle`
- [query.go:438-457]() - `RaceContext.Do`

**Sources:** [query.go:1-544]()

---

# Page: User Input Simulation

# User Input Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_test.go](examples_test.go)
- [input.go](input.go)
- [page_eval.go](page_eval.go)
- [page_eval_test.go](page_eval_test.go)
- [utils.go](utils.go)

</details>



## Purpose and Scope

This document provides an overview of Rod's input simulation capabilities, which enable programmatic control of keyboard, mouse, and touch interactions with web pages. Input simulation is essential for browser automation, allowing scripts to interact with web applications as if a real user were controlling them.

Rod provides three distinct input simulation systems, each accessible through the `Page` object:
- **Keyboard** - For typing text, pressing keys, and simulating keyboard shortcuts
- **Mouse** - For moving the cursor, clicking, scrolling, and drag operations
- **Touch** - For simulating touch screen interactions on mobile devices

For detailed documentation on each input type, see:
- [Keyboard Input](#4.1) - Key presses, text input, and keyboard shortcuts
- [Mouse Input](#4.2) - Cursor movement, clicks, and scrolling
- [Touch Input](#4.3) - Touch points, gestures, and taps

For information about injecting text without simulating keystrokes, see [Page Object](#3.2).

## Architecture Overview

All input simulation objects are initialized as properties of the `Page` object and remain bound to that page's main frame throughout their lifecycle. Each input type maintains its own state and communicates with the browser through the Chrome DevTools Protocol (CDP).

**Diagram: Input Simulation Architecture**

```mermaid
graph TB
    subgraph "Page Object"
        Page["Page<br/>page.go"]
        Keyboard["Keyboard<br/>page.Keyboard"]
        Mouse["Mouse<br/>page.Mouse"]
        Touch["Touch<br/>page.Touch"]
    end
    
    subgraph "State Management"
        KBState["Pressed Keys Map<br/>map[input.Key]struct{}"]
        MouseState["Mouse Position<br/>proto.Point<br/>Buttons Pressed<br/>[]InputMouseButton"]
        TouchState["Stateless<br/>Points tracked by CDP"]
    end
    
    subgraph "CDP Protocol Layer"
        InputDispatch["proto.InputDispatch*"]
        KeyEvent["InputDispatchKeyEvent"]
        MouseEvent["InputDispatchMouseEvent"]
        TouchEvent["InputDispatchTouchEvent"]
        InsertText["InputInsertText"]
    end
    
    subgraph "Browser Process"
        CDPEndpoint["Chrome DevTools Protocol"]
        BrowserInput["Browser Input System"]
    end
    
    Page --> Keyboard
    Page --> Mouse
    Page --> Touch
    
    Keyboard --> KBState
    Mouse --> MouseState
    Touch --> TouchState
    
    Keyboard --> KeyEvent
    Keyboard --> InsertText
    Mouse --> MouseEvent
    Touch --> TouchEvent
    
    KeyEvent --> InputDispatch
    MouseEvent --> InputDispatch
    TouchEvent --> InputDispatch
    InsertText --> InputDispatch
    
    InputDispatch --> CDPEndpoint
    CDPEndpoint --> BrowserInput
    
    style Page fill:#e1f5ff
    style Keyboard fill:#ffe1e1
    style Mouse fill:#e1ffe1
    style Touch fill:#fff5e1
```

Sources: [input.go:1-458](), [examples_test.go:24-63]()

### Initialization

Each input controller is initialized when a `Page` object is created. The initialization establishes the necessary state tracking structures:

| Input Type | Initialization Method | State Initialized |
|------------|----------------------|-------------------|
| Keyboard | `newKeyboard()` | Empty pressed keys map |
| Mouse | `newMouse()` | Position (0,0), empty buttons array, random trace ID |
| Touch | `newTouch()` | No state (stateless) |

Sources: [input.go:23-26](), [input.go:207-210](), [input.go:398-401]()

## Input Processing Flow

All input operations follow a consistent pattern: state validation, CDP command construction, execution, and state update. The flow includes integration with browser features like slow motion and tracing.

**Diagram: Input Action Processing Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Input as "Input Controller<br/>(Keyboard/Mouse/Touch)"
    participant State as "State Manager"
    participant Browser as "Browser"
    participant CDP as "CDP Client"
    participant Chrome as "Chrome Browser"
    
    User->>Input: Call input method<br/>(e.g., Press, Click, Tap)
    Input->>State: Lock state
    Input->>Input: Validate operation
    Input->>Browser: trySlowMotion()
    Browser-->>Input: Wait if enabled
    Input->>Input: Build CDP command
    Note over Input: Include modifiers<br/>from Keyboard state
    Input->>CDP: Call CDP method<br/>(proto.InputDispatch*)
    CDP->>Chrome: Send JSON-RPC
    Chrome-->>CDP: Response
    CDP-->>Input: Result
    Input->>State: Update state<br/>(position, pressed keys, etc)
    Input->>State: Unlock state
    Input->>Input: tryTrace() if enabled
    Input-->>User: Return error or nil
```

Sources: [input.go:45-86](), [input.go:220-251](), [input.go:404-457]()

### Modifier Keys and State Synchronization

The keyboard maintains a map of currently pressed modifier keys (Ctrl, Alt, Shift, Meta) which is consulted by all input types when dispatching events. This ensures that keyboard modifiers correctly affect mouse and touch events.

**Example Flow: Mouse Click with Ctrl Held**

```mermaid
graph LR
    A["User Code<br/>Keyboard.Press(Ctrl)"] --> B["Keyboard State<br/>pressed[Ctrl] = true"]
    B --> C["User Code<br/>Mouse.Click(Left, 1)"]
    C --> D["Mouse.Click reads<br/>Keyboard.getModifiers()"]
    D --> E["CDP Command<br/>Modifiers: Ctrl bit set"]
    E --> F["Browser receives<br/>Ctrl+Click event"]
    
    style B fill:#ffe1e1
    style D fill:#ffe1e1
```

Sources: [input.go:28-40](), [input.go:381-390](), [input.go:228-238]()

## State Management

### Keyboard State

The keyboard tracks which keys are currently pressed to prevent double-press errors and correctly calculate modifier bits. The `pressed` map is consulted on every keyboard operation.

**Key State Transitions:**

| Operation | State Change | CDP Event Type |
|-----------|--------------|----------------|
| `Press(key)` | Add key to `pressed` map | `KeyDown` |
| `Release(key)` | Remove key from `pressed` map | `KeyUp` |
| `Type(key)` | Press then immediately release | `KeyDown` + `KeyUp` |

Sources: [input.go:45-86]()

### Mouse State

The mouse tracks its current position and which buttons are pressed. Position is stored as a `proto.Point` and updated only after successful CDP calls to maintain consistency.

**Mouse State Fields:**

```
pos: proto.Point         // Current cursor position (x, y)
buttons: []proto.InputMouseButton  // Currently pressed buttons in press order
id: string              // Random ID for trace visualization
```

Sources: [input.go:194-205](), [input.go:213-217]()

### Touch State

Touch events are stateless in Rod's implementation. Each touch point is identified by its `proto.InputTouchPoint.ID` field, and the browser maintains the association between IDs and touch state across Start/Move/End events.

Sources: [input.go:392-443]()

## Integration with Browser Features

### Slow Motion

When `Browser.SlowMotion()` is enabled, each input action pauses before execution. This is implemented through `trySlowMotion()` calls at the beginning of input operations.

Sources: [input.go:47](), [input.go:226](), [input.go:294](), [input.go:382](), [input.go:447]()

### Visual Tracing

Input operations can be traced for debugging. The mouse controller includes special logic to render a visual cursor on the page when tracing is enabled.

Sources: [input.go:46](), [input.go:59](), [input.go:186](), [input.go:243-248](), [input.go:293](), [input.go:446]()

## Common Usage Patterns

### Basic Keyboard Input

The most common pattern is to use `Type()` for individual keys or `InsertText()` for longer text:

```
// Type individual keys
page.Keyboard.Type(input.Enter)

// Insert text (like paste)
page.InsertText("Hello, World!")
```

Sources: [input.go:73-86](), [input.go:185-191](), [examples_test.go:35-38]()

### Keyboard Shortcuts

For complex key combinations, use `KeyActions` to build sequences:

```
// Ctrl+Enter
page.KeyActions().Press(input.ControlLeft).Type(input.Enter).Do()
```

Sources: [input.go:105-182](), [examples_test.go:295]()

### Mouse Movement and Clicking

Mouse operations typically involve moving to a position then clicking:

```
// Move to position
mouse.MoveTo(proto.Point{X: 100, Y: 200})

// Click left button
mouse.Click(proto.InputMouseButtonLeft, 1)

// Scroll
mouse.Scroll(0, -100, 3)  // Scroll up 100 pixels in 3 steps
```

Sources: [input.go:220-322](), [input.go:381-390]()

### Touch Gestures

Touch interactions use explicit Start/Move/End sequences:

```
// Simple tap
touch.Tap(100, 200)

// Custom gesture
touch.Start(&proto.InputTouchPoint{X: 100, Y: 100, ID: 1})
touch.Move(&proto.InputTouchPoint{X: 100, Y: 200, ID: 1})
touch.End()
```

Sources: [input.go:404-457]()

## Input Types Comparison

| Feature | Keyboard | Mouse | Touch |
|---------|----------|-------|-------|
| State Tracking | Pressed keys map | Position + buttons | None (CDP managed) |
| Main Frame Only | Yes | Yes | Yes |
| Modifier Support | Provides to others | Consumes from Keyboard | Consumes from Keyboard |
| Click Count | N/A | Supported | N/A |
| Multi-point | N/A | Single cursor | Multiple touch points |
| CDP Domain | Input | Input | Input |

Sources: [input.go:1-458]()

## Relationship to Element Input

While this page covers low-level input simulation through the `Page` object, most user code interacts with elements through higher-level methods like `Element.Input()`, `Element.Click()`, and `Element.Tap()`. These methods internally use the same input controllers but add element-specific logic like scrolling into view and waiting for interactability.

For element-level input operations, see [Element Object](#3.3).

Sources: [examples_test.go:38](), [examples_test.go:97](), [examples_test.go:294-295]()

## See Also

- [Keyboard Input](#4.1) - Detailed documentation on keyboard simulation
- [Mouse Input](#4.2) - Detailed documentation on mouse simulation  
- [Touch Input](#4.3) - Detailed documentation on touch simulation
- [Page Object](#3.2) - Page-level operations including `InsertText`
- [Element Object](#3.3) - Element-specific input methods
- [CDP Communication](#8) - Understanding the underlying protocol layer

---

# Page: Keyboard Input

# Keyboard Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [element.go](element.go)
- [element_test.go](element_test.go)
- [error.go](error.go)
- [input.go](input.go)
- [page_eval.go](page_eval.go)
- [page_eval_test.go](page_eval_test.go)

</details>



## Purpose and Scope

This document covers keyboard input simulation in Rod, including pressing and releasing individual keys, typing sequences, handling modifier keys (Ctrl, Alt, Shift), and building complex keyboard action sequences. Keyboard input is always associated with a page's main frame and can be triggered either at the page level or through focused elements.

For mouse interactions, see [Mouse Input](#4.2). For touch events, see [Touch Input](#4.3). For text insertion without simulating individual keystrokes, see the `InsertText()` method described below.

## Core Architecture

The keyboard input system consists of three main components that work together to simulate realistic keyboard interactions:

```mermaid
graph TB
    Page["Page"]
    Keyboard["Keyboard<br/>input.go:14-21"]
    Element["Element"]
    KeyActions["KeyActions<br/>input.go:105-109"]
    
    Page -->|"owns"| Keyboard
    Page -->|"provides"| KeyActions
    Element -->|"delegates to"| Keyboard
    Element -->|"can create"| KeyActions
    
    Keyboard -->|"tracks"| PressedKeys["pressed map[input.Key]struct{}<br/>State of currently pressed keys"]
    Keyboard -->|"calculates"| Modifiers["modifiers()<br/>Returns int bitmask"]
    
    Keyboard -->|"sends CDP commands"| CDP["proto.InputDispatchKeyEvent"]
    
    Page -->|"also has"| InsertText["InsertText()<br/>Paste text without keystrokes"]
    
    style Keyboard fill:#f9f9f9
    style KeyActions fill:#f9f9f9
```

**Sources:** [input.go:14-21](), [input.go:105-109](), [element.go:205-224]()

The `Keyboard` object maintains state about which keys are currently pressed, ensuring that modifiers (Ctrl, Shift, Alt, Meta) are correctly applied to subsequent key events. This state is tracked in the `pressed` map field.

## Keyboard Object

The `Keyboard` struct is created automatically when a `Page` is initialized and is always associated with the page's main frame:

```mermaid
graph LR
    K["Keyboard struct"]
    
    K --> Field1["sync.Mutex<br/>Thread-safe operations"]
    K --> Field2["page *Page<br/>Parent page reference"]
    K --> Field3["pressed map[input.Key]struct{}<br/>Currently held keys"]
    
    Field3 --> Usage["Used to:<br/>1. Prevent double-press<br/>2. Calculate modifier bitmask<br/>3. Ensure proper release"]
```

**Sources:** [input.go:14-21](), [input.go:23-26]()

### State Management

The keyboard tracks which keys are currently pressed to:
1. Calculate the correct modifier bitmask for each event
2. Prevent pressing a key that's already down
3. Ensure keys can only be released if they were pressed first

The `modifiers()` method combines all currently pressed modifier keys into a single integer bitmask:

**Sources:** [input.go:34-40]()

## Basic Key Operations

### Press

The `Press()` method holds a key down without releasing it. This is useful for modifier keys or when you need precise control over timing:

```mermaid
stateDiagram-v2
    [*] --> Locked: Acquire mutex
    Locked --> AddToPressed: Add key to pressed map
    AddToPressed --> CalcModifiers: Calculate modifier bitmask
    CalcModifiers --> SendCDP: Send InputDispatchKeyEvent<br/>Type: KeyDown
    SendCDP --> Unlocked: Release mutex
    Unlocked --> [*]
    
    note right of AddToPressed
        pressed[key] = struct{}{}
    end note
    
    note right of CalcModifiers
        Combines all pressed keys
        with Modifier() bit flags
    end note
```

**Sources:** [input.go:45-55]()

### Release

The `Release()` method releases a previously pressed key. If the key wasn't pressed, the operation is a no-op:

**Sources:** [input.go:58-71]()

### Type

The `Type()` method is a convenience that presses and immediately releases each key in sequence. This simulates normal typing:

**Sources:** [input.go:74-86]()

Each key press/release cycle triggers slow motion delays if enabled on the browser, and trace events for debugging.

## Key Type

Keys are represented by the `input.Key` type from `lib/input`. Each key has:
- A code (e.g., "Enter", "ShiftLeft", "KeyA")
- Information about whether it's a modifier
- An `Encode()` method that creates CDP events with proper modifiers

Common keys include `input.Enter`, `input.Tab`, `input.Escape`, and character keys. Modifier keys include `input.ShiftLeft`, `input.ControlLeft`, `input.AltLeft`, `input.MetaLeft`.

**Sources:** [element.go:207](), [element.go:616]()

## KeyActions Builder

For complex keyboard sequences like shortcuts (Ctrl+Enter) or multi-key combinations, the `KeyActions` builder provides a fluent API:

```mermaid
graph TD
    Start["Page.KeyActions()"]
    Start --> Builder["KeyActions builder"]
    
    Builder --> Press["Press(keys...)<br/>Hold keys down"]
    Builder --> Release["Release(keys...)<br/>Release keys"]
    Builder --> Type["Type(keys...)<br/>Press and immediate release"]
    
    Press --> Builder
    Release --> Builder
    Type --> Builder
    
    Builder --> Do["Do()<br/>Execute all actions"]
    
    Do --> Balance["balance()<br/>Ensure all pressed keys are released"]
    Balance --> Execute["Execute actions in order"]
    Execute --> Result["Return error or nil"]
    
    note right of Balance
        Adds release actions for any
        keys left in pressed state
    end note
```

**Sources:** [input.go:105-182]()

### KeyAction Types

The builder supports three action types:

| Type | Enum | Behavior |
|------|------|----------|
| Press | `KeyActionPress` | Hold key down |
| Release | `KeyActionRelease` | Release key |
| Type | `KeyActionTypeKey` | Press then immediately release |

**Sources:** [input.go:88-102]()

### Auto-Balancing

The `balance()` method ensures that every pressed key is eventually released, preventing stuck modifier keys:

```mermaid
graph LR
    Actions["Input Actions"]
    Actions --> Track["Track each key state"]
    Track --> Check["Check final state"]
    Check -->|"Key still pressed"| AddRelease["Append release action"]
    Check -->|"Key released"| Done["Done"]
    AddRelease --> Done
```

**Sources:** [input.go:159-182]()

Example: If you press Ctrl and Shift but only release Ctrl, the system automatically adds a Shift release at the end.

## Element-Level Keyboard Input

Elements provide convenience methods that automatically focus the element before keyboard input:

### Element.Type()

Types keys into an element after focusing it:

**Sources:** [element.go:205-213]()

The implementation:
1. Calls `Focus()` to scroll to and focus the element
2. Delegates to `Keyboard.Type()` with the provided keys

### Element.KeyActions()

Creates a `KeyActions` builder after focusing the element:

**Sources:** [element.go:216-224]()

### Element.Input()

For text input (not individual keystrokes), `Input()` focuses the element, waits for it to be enabled and writable, then uses `Page.InsertText()`:

**Sources:** [element.go:256-280]()

This method:
1. Focuses the element
2. Waits until enabled (`WaitEnabled()`)
3. Waits until writable (`WaitWritable()`)
4. Inserts text via CDP's `InputInsertText` command
5. Dispatches an input event for JavaScript listeners

## Page-Level Text Insertion

For inserting text without simulating individual keystrokes (useful for non-keyboard characters like Chinese or Japanese), use `Page.InsertText()`:

```mermaid
sequenceDiagram
    participant User
    participant Page
    participant Browser
    participant CDP
    
    User->>Page: InsertText(text)
    Page->>Page: tryTrace()
    Page->>Browser: trySlowMotion()
    Page->>CDP: proto.InputInsertText{Text: text}
    CDP-->>Page: Success/Error
    Page-->>User: Return error
```

**Sources:** [input.go:184-191]()

This method bypasses the keyboard entirely and is equivalent to pasting text. It's faster than typing individual keys and supports any Unicode characters.

## Modifier Key Handling

Modifier keys (Ctrl, Shift, Alt, Meta) are tracked specially to ensure correct event encoding:

```mermaid
graph TB
    PressedMap["pressed map[input.Key]struct{}"]
    
    PressedMap --> Iterate["Iterate all pressed keys"]
    Iterate --> Check["Check key.Modifier()"]
    Check -->|"Returns 1"| Alt["InputAlt = 1"]
    Check -->|"Returns 2"| Ctrl["InputCtrl = 2"]
    Check -->|"Returns 4"| Meta["InputMeta = 4"]
    Check -->|"Returns 8"| Shift["InputShift = 8"]
    
    Alt --> Combine["Bitwise OR all modifiers"]
    Ctrl --> Combine
    Meta --> Combine
    Shift --> Combine
    
    Combine --> Result["Final modifier int"]
    Result --> CDPEvent["Include in CDP key event"]
```

**Sources:** [input.go:34-40]()

Each CDP keyboard event includes the current modifier state, ensuring that browser events correctly reflect which modifier keys are held down.

## Common Usage Patterns

### Simple Text Entry

```
// Type individual keys
page.MustKeyboard().Type(input.KeyA, input.KeyB, input.KeyC)

// Or on an element
element.MustType(input.Enter)
```

**Sources:** [element_test.go:611-619]()

### Keyboard Shortcuts

```
// Ctrl+Enter using KeyActions
page.KeyActions().
    Press(input.ControlLeft).
    Type(input.Enter).
    Do()
// KeyActions automatically releases Ctrl
```

**Sources:** [input.go:111-157]()

### Text Input (Non-English Characters)

```
// For characters not on keyboard
page.MustInsertText("你好")  // Chinese
element.MustInput("こんにちは")  // Japanese
```

**Sources:** [element.go:256-280](), [input.go:184-191]()

### Hold Modifier Key

```
kb := page.Keyboard
kb.MustPress(input.ShiftLeft)
// ... do other operations with Shift held ...
kb.MustRelease(input.ShiftLeft)
```

**Sources:** [input.go:45-71]()

## CDP Integration

All keyboard operations are translated to Chrome DevTools Protocol commands:

```mermaid
graph LR
    RodAPI["Rod Keyboard API"]
    RodAPI --> Encode["input.Key.Encode()<br/>Create CDP event"]
    
    Encode --> Type["Set event type<br/>KeyDown or KeyUp"]
    Encode --> Modifiers["Add modifier bitmask"]
    Encode --> Code["Add key code"]
    
    Type --> CDP["proto.InputDispatchKeyEvent"]
    Modifiers --> CDP
    Code --> CDP
    
    CDP --> Call["Call(page)"]
    Call --> Browser["Browser receives event"]
```

**Sources:** [input.go:54](), [input.go:70]()

The CDP command fields include:
- `Type`: Either `KeyDown` or `KeyUp`
- `Modifiers`: Integer bitmask of held modifiers
- `Key`: The key value
- `Code`: The physical key code
- `Text`: For character keys, the resulting character

## Thread Safety

The `Keyboard` struct uses a `sync.Mutex` to ensure thread-safe operations. Both the `pressed` map and the `modifiers()` calculation are protected by the lock:

**Sources:** [input.go:15](), [input.go:28-40](), [input.go:49-51](), [input.go:61-63]()

This allows multiple goroutines to safely interact with the keyboard, though in practice keyboard events should typically be serialized.

## Error Handling

Keyboard methods return errors when:
- The CDP command fails to send
- The page context is cancelled
- The browser disconnects

The Must* variants (`MustPress`, `MustType`, etc.) panic on error for fluent API usage. See [Must API Pattern](#9.1) for details.

**Sources:** [input.go:45-86]()

## Testing Considerations

When testing keyboard input:
- Use `MockClient` to stub CDP responses
- Tests should verify both the `InputDispatchKeyEvent` calls and modifier calculations
- The `pressed` map state should be verified after operations

**Sources:** [element_test.go:611-619]()

## Tracing and Debugging

Keyboard operations support tracing when `browser.Trace(true)` is enabled:
- Each `Press()` traces "press key: {code}"
- Each `Release()` traces "release key: {code}"
- `InsertText()` traces "insert text {text}"

Slow motion delays can be added with `browser.SlowMotion()` to observe keyboard interactions visually.

**Sources:** [input.go:46](), [input.go:59](), [input.go:186]()

---

# Page: Mouse Input

# Mouse Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [element.go](element.go)
- [element_test.go](element_test.go)
- [error.go](error.go)
- [input.go](input.go)
- [page_eval.go](page_eval.go)
- [page_eval_test.go](page_eval_test.go)

</details>



## Purpose and Scope

This document covers mouse input simulation in Rod, including mouse movement, clicking, scrolling, and integration with element interactions. For keyboard input, see [Keyboard Input](#3.1). For touch-based input, see [Touch Input](#3.3).

The mouse simulation system provides programmatic control over cursor position, button states, and scroll actions to automate user interactions with web pages.

## The Mouse Object

The `Mouse` struct represents a mouse device associated with a page's main frame. Each `Page` instance has its own `Mouse` instance created during page initialization.

```mermaid
graph TB
    Page["Page"]
    Mouse["Mouse struct<br/>[input.go:194-205]"]
    Position["pos: proto.Point<br/>Current cursor position"]
    Buttons["buttons: []InputMouseButton<br/>Currently pressed buttons"]
    PageRef["page: *Page<br/>Parent page reference"]
    ID["id: string<br/>SVG tracer element ID"]
    
    Page -->|"newMouse()"| Mouse
    Mouse --> Position
    Mouse --> Buttons
    Mouse --> PageRef
    Mouse --> ID
    
    style Mouse fill:#f9f9f9
```

**Sources:** [input.go:193-210]()

The `Mouse` struct maintains:
- **pos**: Current absolute cursor position on the page
- **buttons**: Slice of currently pressed buttons in press order
- **page**: Reference to the parent `Page` for dispatching CDP events
- **id**: Random identifier for the visual mouse tracer element

## Mouse Movement

### Basic Movement

The `MoveTo` method moves the cursor to an absolute position on the page.

```mermaid
graph LR
    Start["Current Position<br/>(m.pos)"]
    MoveTo["Mouse.MoveTo(p)<br/>[input.go:220-251]"]
    CDP["proto.InputDispatchMouseEvent<br/>Type: MouseMoved"]
    Update["Update m.pos"]
    Tracer["Update Mouse Tracer<br/>(if trace enabled)"]
    
    Start --> MoveTo
    MoveTo --> CDP
    CDP --> Update
    Update --> Tracer
    
    style MoveTo fill:#f9f9f9
```

**Sources:** [input.go:220-251]()

The `MoveTo` method:
1. Locks the mouse to prevent concurrent operations
2. Encodes currently pressed buttons
3. Applies slow motion if enabled via `page.browser.trySlowMotion()`
4. Dispatches `InputDispatchMouseEvent` with type `MouseMoved`
5. Updates internal position only after successful CDP call
6. Updates visual tracer if tracing is enabled

### Linear Movement

For smooth animations, `MoveLinear` moves the cursor in equal steps between two points:

```mermaid
graph TB
    Current["Current Position: (0, 0)"]
    Target["Target Position: (6, 6)"]
    Steps["Steps: 3"]
    
    Calc["Calculate step vector<br/>step = (to - from) / steps"]
    
    Step1["Move to (2, 2)"]
    Step2["Move to (4, 4)"]
    Step3["Move to (6, 6)"]
    
    Current --> Calc
    Target --> Calc
    Steps --> Calc
    
    Calc --> Step1
    Step1 --> Step2
    Step2 --> Step3
    
    style Calc fill:#f9f9f9
```

**Implementation:** [input.go:272-286]()

```
MoveLinear(to proto.Point, steps int)
  - Calculates step vector: (to - current) / steps
  - Calls MoveAlong with a guide function
  - Each iteration moves by one step vector
  - Final iteration moves exactly to target
```

**Sources:** [input.go:272-286]()

### Custom Movement Paths

The `MoveAlong` method enables custom movement paths via a guide function:

| Method | Use Case | Guide Function Returns |
|--------|----------|------------------------|
| `MoveAlong` | Custom paths (curves, etc.) | `(proto.Point, bool)` - next position and stop flag |
| `MoveLinear` | Straight lines | Built-in linear interpolation |

**Sources:** [input.go:253-268]()

## Mouse Buttons

### Button State Management

The `Mouse` tracks pressed buttons in a slice that reflects the order buttons were pressed. This maintains correct button state across operations.

```mermaid
stateDiagram-v2
    [*] --> NoButtons: Initial state
    NoButtons --> LeftPressed: Down(Left, 1)
    LeftPressed --> LeftAndRight: Down(Right, 1)
    LeftAndRight --> LeftPressed: Up(Right, 1)
    LeftPressed --> NoButtons: Up(Left, 1)
    NoButtons --> [*]
    
    note right of LeftAndRight: buttons = [Left, Right]<br/>Order preserved for encoding
```

**Sources:** [input.go:203-204](), [input.go:325-347](), [input.go:350-378]()

### Button Operations

| Method | CDP Event Type | Description |
|--------|----------------|-------------|
| `Down(button, clickCount)` | `MousePressed` | Holds button down, adds to buttons slice |
| `Up(button, clickCount)` | `MouseReleased` | Releases button, removes from buttons slice |
| `Click(button, clickCount)` | Down + Up | Convenience method for press-and-release |

**Sources:** [input.go:325-390]()

### Click Implementation

```mermaid
sequenceDiagram
    participant Client as "User Code"
    participant Mouse as "Mouse.Click()<br/>[input.go:381-390]"
    participant Down as "Mouse.Down()"
    participant Up as "Mouse.Up()"
    participant CDP as "CDP Protocol"
    
    Client->>Mouse: Click(Left, 1)
    Mouse->>Mouse: trySlowMotion()
    Mouse->>Down: Down(Left, 1)
    Down->>CDP: MousePressed event
    Note over Down: buttons = [Left]
    Mouse->>Up: Up(Left, 1)
    Up->>CDP: MouseReleased event
    Note over Up: buttons = []
    Mouse-->>Client: Success
```

**Sources:** [input.go:381-390]()

The `Down` and `Up` methods:
- Encode button states using `input.EncodeMouseButton()`
- Include keyboard modifiers via `page.Keyboard.getModifiers()`
- Dispatch events at current cursor position (`m.pos`)
- Update internal `buttons` slice to track state

## Mouse Scrolling

The `Scroll` method dispatches wheel events to simulate scrolling:

```mermaid
graph TB
    Input["Scroll(offsetX, offsetY, steps)"]
    Validate["Ensure steps >= 1"]
    Calculate["stepX = offsetX / steps<br/>stepY = offsetY / steps"]
    
    Loop["For each step i"]
    Dispatch["proto.InputDispatchMouseEvent<br/>Type: MouseWheel<br/>DeltaX: stepX<br/>DeltaY: stepY"]
    
    Input --> Validate
    Validate --> Calculate
    Calculate --> Loop
    Loop --> Dispatch
    Dispatch -->|"i < steps"| Loop
    
    style Calculate fill:#f9f9f9
```

**Sources:** [input.go:289-322]()

**Key Parameters:**
- **offsetX, offsetY**: Total scroll distances (positive = down/right, negative = up/left)
- **steps**: Number of wheel events to dispatch (minimum 1)
- Each step scrolls by `offset / steps` to create smooth scrolling

The scroll operation:
1. Locks the mouse mutex
2. Applies slow motion delay
3. Calculates per-step deltas
4. Dispatches multiple `MouseWheel` events at current position
5. Includes current button states and keyboard modifiers

## Element-Level Mouse Operations

Elements provide high-level mouse operations that combine mouse actions with element preparation and validation.

```mermaid
graph TB
    subgraph "Element.Click() Flow"
        ClickStart["Element.Click(button, count)<br/>[element.go:104-118]"]
        Hover["Element.Hover()"]
        WaitEnabled["Element.WaitEnabled()"]
        MouseClick["page.Mouse.Click()"]
    end
    
    subgraph "Element.Hover() Flow"
        HoverStart["Element.Hover()<br/>[element.go:82-89]"]
        WaitInteractable["Element.WaitInteractable()"]
        MouseMove["page.Mouse.MoveTo(pt)"]
    end
    
    subgraph "Preparation Steps"
        ScrollIntoView["ScrollIntoView()"]
        WaitStableRAF["WaitStableRAF()"]
        Interactable["Interactable()"]
    end
    
    ClickStart --> Hover
    Hover --> WaitEnabled
    WaitEnabled --> MouseClick
    
    HoverStart --> WaitInteractable
    WaitInteractable --> MouseMove
    
    WaitInteractable --> ScrollIntoView
    ScrollIntoView --> WaitStableRAF
    WaitStableRAF --> Interactable
    
    style ClickStart fill:#f9f9f9
    style HoverStart fill:#f9f9f9
```

**Sources:** [element.go:80-118]()

### Element.Hover()

The `Hover` method ensures the element is interactable before moving the mouse to its center:

1. **WaitInteractable()**: Scrolls element into view, waits for stable position, checks interactability
2. **Returns point inside element shape**: Uses `Shape().OnePointInside()`
3. **Moves mouse to point**: Calls `page.Mouse.MoveTo(pt)`

**Sources:** [element.go:80-89](), [element.go:585-605]()

### Element.Click()

The `Click` method performs a complete click sequence with validation:

1. **Hover over element**: Ensures cursor is positioned correctly
2. **WaitEnabled()**: Verifies element is not disabled
3. **Trace action**: Records "click" action if tracing enabled
4. **Dispatch click**: Calls `page.Mouse.Click(button, clickCount)`

**Sources:** [element.go:101-118]()

### Element.MoveMouseOut()

Moves the mouse outside the element's bounding box:

```mermaid
graph LR
    GetShape["Element.Shape()<br/>Get element quads"]
    CalcBox["shape.Box()<br/>Calculate bounding box"]
    CalcTarget["Target: (box.X + box.Width, box.Y)<br/>Right edge of box"]
    MoveMouse["page.Mouse.MoveTo(target)"]
    
    GetShape --> CalcBox
    CalcBox --> CalcTarget
    CalcTarget --> MoveMouse
    
    style CalcBox fill:#f9f9f9
```

**Sources:** [element.go:91-99]()

## Interactability Validation

Before mouse operations, elements validate interactability to ensure actions will succeed:

```mermaid
graph TB
    Start["Element.Interactable()<br/>[element.go:143-192]"]
    
    CheckPointer["Check pointer-events CSS<br/>Return NoPointerEventsError if 'none'"]
    
    GetShape["Get element shape<br/>DOMGetContentQuads"]
    
    FindPoint["Find point inside shape<br/>shape.OnePointInside()"]
    
    CheckVisible["Point inside viewport?<br/>Return InvisibleShapeError if not"]
    
    GetElementAt["Get element at point<br/>page.ElementFromPoint()"]
    
    CheckContains["Element contains point element?<br/>ContainsElement()"]
    
    ReturnError["Return CoveredError<br/>if not contained"]
    
    ReturnPoint["Return interactable point"]
    
    Start --> CheckPointer
    CheckPointer --> GetShape
    GetShape --> FindPoint
    FindPoint --> CheckVisible
    CheckVisible --> GetElementAt
    GetElementAt --> CheckContains
    CheckContains -->|"Not parent"| ReturnError
    CheckContains -->|"Is parent/same"| ReturnPoint
    
    style Start fill:#f9f9f9
```

**Sources:** [element.go:143-192]()

**Interactability Requirements:**
1. **pointer-events** CSS property is not `'none'`
2. Element has a **visible shape** (quads with area)
3. Shape has at least **one point inside viewport**
4. Element at that point **contains or is the target element** (not covered)

## Mouse and Keyboard Integration

Mouse operations include keyboard modifier states in their CDP events:

```mermaid
graph LR
    MouseOp["Mouse Operation<br/>(MoveTo/Down/Up/Scroll)"]
    GetMods["page.Keyboard.getModifiers()<br/>[input.go:28-40]"]
    CheckPressed["Check Keyboard.pressed map"]
    CalcMods["Calculate modifier bitfield<br/>Alt=1, Ctrl=2, Meta=4, Shift=8"]
    IncludeInEvent["Include in CDP event<br/>Modifiers field"]
    
    MouseOp --> GetMods
    GetMods --> CheckPressed
    CheckPressed --> CalcMods
    CalcMods --> IncludeInEvent
    
    style GetMods fill:#f9f9f9
```

**Sources:** [input.go:234](), [input.go:310](), [input.go:338](), [input.go:369]()

This allows mouse operations to correctly simulate actions like Ctrl+Click or Shift+Click, where keyboard modifiers affect mouse behavior.

## Mouse Tracing

When browser tracing is enabled, Rod displays a visual cursor on the page:

| Feature | Implementation |
|---------|----------------|
| **SVG Cursor** | Creates an SVG element with unique ID |
| **Position Updates** | Updates transform on each MoveTo |
| **Initialization** | `initMouseTracer()` creates SVG if missing |
| **Updates** | `updateMouseTracer()` moves existing SVG |
| **Purpose** | Visual debugging of mouse actions |

**Sources:** [input.go:243-248]()

The tracer methods are not shown in the provided code snippets but are referenced in the `MoveTo` implementation. The tracer uses the `m.id` field to identify the SVG element on the page.

## CDP Protocol Mapping

All mouse operations map to Chrome DevTools Protocol events:

| Rod Method | CDP Command | Event Type | Key Fields |
|------------|-------------|------------|------------|
| `MoveTo` | `Input.dispatchMouseEvent` | `mouseMoved` | x, y, buttons |
| `Down` | `Input.dispatchMouseEvent` | `mousePressed` | button, clickCount, x, y |
| `Up` | `Input.dispatchMouseEvent` | `mouseReleased` | button, clickCount, x, y |
| `Scroll` | `Input.dispatchMouseEvent` | `mouseWheel` | deltaX, deltaY, x, y |

**Sources:** [input.go:228-235](), [input.go:333-341](), [input.go:364-372](), [input.go:306-315]()

All CDP events include:
- **Button/Buttons**: Encoded button state
- **Modifiers**: Keyboard modifier bitfield
- **X, Y**: Cursor position (current position for most operations)

## Usage Examples

### Example: Element Click with Custom Button

```
// Click with right mouse button
page.MustElement("#menu").MustClick(proto.InputMouseButtonRight, 1)
```

### Example: Smooth Movement

```
// Move cursor smoothly to (500, 300) in 20 steps
mouse := page.Mouse
mouse.MoveLinear(proto.Point{X: 500, Y: 300}, 20)
```

### Example: Scroll in Element

```
// Hover over scrollable div, then scroll down
el := page.MustElement("#scrollable")
el.MustHover()
page.Mouse.Scroll(0, 100, 5)  // Scroll down 100px in 5 steps
```

### Example: Drag and Drop

```
// Manual drag implementation using Down/MoveTo/Up
mouse := page.Mouse
source := page.MustElement("#draggable")
target := page.MustElement("#dropzone")

// Get positions
sourcePt := source.MustShape().OnePointInside()
targetPt := target.MustShape().OnePointInside()

// Perform drag
mouse.MoveTo(*sourcePt)
mouse.Down(proto.InputMouseButtonLeft, 1)
mouse.MoveLinear(*targetPt, 10)
mouse.Up(proto.InputMouseButtonLeft, 1)
```

**Sources:** [input.go:193-390](), [element.go:80-118]()

## Error Handling

Mouse operations can fail in several scenarios:

| Error Type | Cause | Related Method |
|------------|-------|----------------|
| `NotInteractableError` | Element cannot receive mouse events | `Element.Interactable()` |
| `InvisibleShapeError` | Element has no visible shape | `Element.Interactable()` |
| `CoveredError` | Element covered by another element | `Element.Interactable()` |
| `NoPointerEventsError` | CSS `pointer-events: none` | `Element.Interactable()` |
| CDP errors | Network or browser errors | All CDP calls |

**Sources:** [error.go:114-174](), [element.go:143-192]()

Element-level mouse methods (`Hover`, `Click`) automatically retry interactability checks, scrolling the element into view on each attempt until timeout.

---

# Page: Touch Input

# Touch Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_test.go](examples_test.go)
- [input.go](input.go)
- [page_eval.go](page_eval.go)
- [page_eval_test.go](page_eval_test.go)
- [utils.go](utils.go)

</details>



## Purpose and Scope

This document explains how to simulate touch input events in Rod for mobile device emulation and touch-screen automation. Touch input in Rod operates through the `Touch` object, which simulates finger gestures on a touch screen by dispatching touch events through the Chrome DevTools Protocol.

For keyboard input simulation, see page 4.1. For mouse input simulation, see page 4.2. For an overview of user input simulation, see page 4.

---

## Touch Object

The `Touch` struct represents a touch input device, conceptually modeling a hand with one or more fingers. Each finger is represented by a `proto.InputTouchPoint` object that tracks position and movement.

```mermaid
graph TB
    Page["Page"]
    Touch["Touch<br/>(input.go:392-396)"]
    TouchStart["Start()<br/>(input.go:404-414)"]
    TouchMove["Move()<br/>(input.go:418-424)"]
    TouchEnd["End()<br/>(input.go:427-433)"]
    TouchCancel["Cancel()<br/>(input.go:436-442)"]
    TouchTap["Tap()<br/>(input.go:445-457)"]
    
    CDP["proto.InputDispatchTouchEvent"]
    TouchPoint["proto.InputTouchPoint"]
    Keyboard["Keyboard<br/>(for modifiers)"]
    
    Page -->|"has"| Touch
    Touch -->|"dispatches"| TouchStart
    Touch -->|"dispatches"| TouchMove
    Touch -->|"dispatches"| TouchEnd
    Touch -->|"dispatches"| TouchCancel
    Touch -->|"convenience method"| TouchTap
    
    TouchStart -->|"uses"| CDP
    TouchMove -->|"uses"| CDP
    TouchEnd -->|"uses"| CDP
    TouchCancel -->|"uses"| CDP
    
    TouchStart -->|"requires"| TouchPoint
    TouchMove -->|"requires"| TouchPoint
    
    Touch -->|"accesses"| Keyboard
    
    style Touch fill:#ffe1e1
    style CDP fill:#fff4e1
```

**Sources:** [input.go:392-442]()

The `Touch` object is stateless, unlike `Mouse` which maintains position state. This design reflects the nature of touch events in browsers, where each touch action is independent and complete.

### Initialization

Each `Page` gets its own `Touch` object during page creation:

```mermaid
graph LR
    Page["Page"]
    newTouch["Page.newTouch()<br/>(input.go:398-401)"]
    Touch["Touch struct"]
    
    Page -->|"calls during init"| newTouch
    newTouch -->|"creates and assigns"| Touch
    Touch -->|"stores reference to"| Page
```

**Sources:** [input.go:398-401]()

---

## Touch Event Lifecycle

Touch events follow a specific lifecycle pattern: **Start → Move (optional, repeatable) → End/Cancel**. This mirrors the standard DOM touch event model.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Touch as "Touch Object"
    participant CDP as "proto.InputDispatchTouchEvent"
    participant Browser as "Chrome Browser"
    
    User->>Touch: Start([point1, point2])
    Touch->>Touch: WaitRepaint (twice)
    Touch->>CDP: Type=TouchStart
    CDP->>Browser: Dispatch touch event
    
    Note over User,Browser: Optional: move touch points
    
    User->>Touch: Move([point1_moved, point2_moved])
    Touch->>CDP: Type=TouchMove
    CDP->>Browser: Dispatch touch event
    
    User->>Touch: Move([point1_moved2, point2_moved2])
    Touch->>CDP: Type=TouchMove
    CDP->>Browser: Dispatch touch event
    
    Note over User,Browser: Complete the gesture
    
    User->>Touch: End()
    Touch->>CDP: Type=TouchEnd, TouchPoints=[]
    CDP->>Browser: Dispatch touch event
```

**Sources:** [input.go:404-433]()

### Start Method

The `Start()` method initiates a touch gesture with one or more touch points:

| Parameter | Type | Description |
|-----------|------|-------------|
| `points` | `...*proto.InputTouchPoint` | Variable number of touch points representing fingers |

**Key behaviors:**
- Calls `WaitRepaint()` twice before dispatching events ([input.go:405-407]()). This workaround addresses Chrome bug [#613219](https://crbug.com/613219) ensuring the page is ready to receive touch events.
- Sends `proto.InputDispatchTouchEventTypeTouchStart` event ([input.go:409-413]())
- Includes keyboard modifiers from the page's `Keyboard` object ([input.go:412]())

**Sources:** [input.go:404-414]()

### Move Method

The `Move()` method updates the position of active touch points during a gesture:

| Parameter | Type | Description |
|-----------|------|-------------|
| `points` | `...*proto.InputTouchPoint` | Touch points with updated positions |

Touch points are tracked by their `ID` field (`Touch.identifier` in DOM terminology). To move a specific finger, pass a `proto.InputTouchPoint` with the same `ID` but different `X` and `Y` coordinates.

**Sources:** [input.go:418-424]()

### End Method

The `End()` method completes a touch gesture, lifting all fingers from the screen:

- Sends `proto.InputDispatchTouchEventTypeTouchEnd` event
- Passes an empty `TouchPoints` array ([input.go:430]())
- Does not require specifying which points to lift; all active points are ended

**Sources:** [input.go:427-433]()

### Cancel Method

The `Cancel()` method aborts a touch gesture in progress:

- Sends `proto.InputDispatchTouchEventTypeTouchCancel` event
- Passes an empty `TouchPoints` array ([input.go:439]())
- Used when a gesture should be interrupted (e.g., by a system notification)

**Sources:** [input.go:436-442]()

---

## Touch Points

Touch points are represented by `proto.InputTouchPoint` structures. Each point corresponds to a single finger or touch contact.

```mermaid
graph TB
    TouchPoint["proto.InputTouchPoint"]
    
    ID["ID: int<br/>(Touch.identifier)"]
    X["X: float64<br/>(horizontal position)"]
    Y["Y: float64<br/>(vertical position)"]
    RadiusX["RadiusX: float64<br/>(touch area width)"]
    RadiusY["RadiusY: float64<br/>(touch area height)"]
    RotationAngle["RotationAngle: float64<br/>(ellipse rotation)"]
    Force["Force: float64<br/>(pressure)"]
    
    TouchPoint --> ID
    TouchPoint --> X
    TouchPoint --> Y
    TouchPoint --> RadiusX
    TouchPoint --> RadiusY
    TouchPoint --> RotationAngle
    TouchPoint --> Force
```

**Sources:** Referenced from [input.go:404-424](), defined in proto package

### Touch Point Tracking

The `ID` field is crucial for multi-touch gestures. It uniquely identifies each finger throughout a gesture sequence:

| Scenario | ID Usage |
|----------|----------|
| Single tap | Single touch point with any ID (e.g., 0) |
| Two-finger pinch | Two touch points with distinct IDs (e.g., 0 and 1) maintained across Start → Move → End |
| Drag gesture | Single touch point with consistent ID across Start → Move(s) → End |

**Example touch point tracking:**

```
Start:  [TouchPoint{ID:0, X:100, Y:100}, TouchPoint{ID:1, X:200, Y:200}]
Move:   [TouchPoint{ID:0, X:110, Y:110}, TouchPoint{ID:1, X:190, Y:190}]  // pinch in
Move:   [TouchPoint{ID:0, X:120, Y:120}, TouchPoint{ID:1, X:180, Y:180}]  // continue pinch
End:    [] // lift all fingers
```

**Sources:** [input.go:416-417](), [input.go:418-424]()

---

## Tap Gesture

The `Tap()` method provides a convenient way to perform a simple tap (touch and immediately release) at a specific coordinate:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Tap as "Touch.Tap(x, y)"
    participant Start as "Touch.Start()"
    participant End as "Touch.End()"
    participant Browser as "Browser"
    
    User->>Tap: Tap(150.0, 300.0)
    Tap->>Tap: tryTrace(TraceTypeInput)
    Tap->>Tap: browser.trySlowMotion()
    Tap->>Start: Start(&InputTouchPoint{X:150, Y:300})
    Start->>Browser: TouchStart event
    Tap->>End: End()
    End->>Browser: TouchEnd event
```

**Sources:** [input.go:445-457]()

### Tap Method Signature

| Parameter | Type | Description |
|-----------|------|-------------|
| `x` | `float64` | Horizontal coordinate in viewport pixels |
| `y` | `float64` | Vertical coordinate in viewport pixels |
| Returns | `error` | Error if touch dispatch fails |

**Implementation details:**
- Creates a single `proto.InputTouchPoint` with the specified coordinates ([input.go:449]())
- Calls `Start()` followed immediately by `End()` ([input.go:451-456]())
- Integrates with tracing system via `tryTrace(TraceTypeInput, "touch")` ([input.go:446]())
- Respects slow motion mode via `browser.trySlowMotion()` ([input.go:447]())

**Sources:** [input.go:445-457]()

---

## Multi-Touch Gestures

Multi-touch gestures involve coordinating multiple touch points (fingers) simultaneously. Common examples include pinch-to-zoom, two-finger scroll, and multi-finger tap.

### Pinch Gesture Pattern

```mermaid
graph TB
    Init["Define two initial points<br/>far apart"]
    Start["Touch.Start([point0, point1])"]
    Loop["For each step:<br/>Move points closer"]
    Move["Touch.Move([point0_new, point1_new])"]
    End["Touch.End()"]
    
    Init --> Start
    Start --> Loop
    Loop --> Move
    Move -->|"more steps"| Loop
    Move -->|"gesture complete"| End
```

**Example pinch-in gesture pattern:**

```
Initial:  point0 = {ID: 0, X: 100, Y: 200}
          point1 = {ID: 1, X: 300, Y: 200}

Start:    [point0, point1]

Move 1:   [{ID: 0, X: 130, Y: 200}, {ID: 1, X: 270, Y: 200}]  // 30px closer
Move 2:   [{ID: 0, X: 160, Y: 200}, {ID: 1, X: 240, Y: 200}]  // 30px closer
Move 3:   [{ID: 0, X: 190, Y: 200}, {ID: 1, X: 210, Y: 200}]  // 30px closer

End:      []
```

**Sources:** [input.go:404-433]()

### Rotation Gesture Pattern

Rotation gestures simulate two fingers moving in a circular motion:

```
Initial:  point0 = {ID: 0, X: 200, Y: 150}  // top
          point1 = {ID: 1, X: 200, Y: 250}  // bottom

Start:    [point0, point1]

Move 1:   [{ID: 0, X: 250, Y: 200}, {ID: 1, X: 150, Y: 200}]  // 90° clockwise
Move 2:   [{ID: 0, X: 200, Y: 250}, {ID: 1, X: 200, Y: 150}]  // 180° clockwise
Move 3:   [{ID: 0, X: 150, Y: 200}, {ID: 1, X: 250, Y: 200}]  // 270° clockwise

End:      []
```

**Sources:** [input.go:418-424]()

---

## Integration with Page and Keyboard

The `Touch` object integrates with other input systems to provide complete event context:

```mermaid
graph TB
    Touch["Touch"]
    Page["Page"]
    Keyboard["Keyboard"]
    Browser["Browser (slow motion)"]
    Trace["Trace System"]
    
    Touch -->|"accesses via page"| Keyboard
    Touch -->|"calls getModifiers()"| Keyboard
    Touch -->|"accesses via page"| Browser
    Touch -->|"calls trySlowMotion()"| Browser
    Touch -->|"accesses via page"| Trace
    Touch -->|"calls tryTrace()"| Trace
    
    Modifiers["Modifier Keys<br/>(Ctrl, Shift, Alt, Meta)"]
    Keyboard -->|"provides"| Modifiers
    Modifiers -->|"included in"| TouchEvents["Touch Events"]
    Touch -->|"dispatches"| TouchEvents
```

**Sources:** [input.go:392-457]()

### Keyboard Modifiers

All touch events include the current keyboard modifier state ([input.go:412](), [input.go:422](), [input.go:431](), [input.go:440]()). This allows simulating touches with:
- **Ctrl+Tap**: Control-click equivalent on touch devices
- **Shift+Touch**: Multi-select touches
- **Alt+Touch**: Alternative touch actions

The modifiers are retrieved from `t.page.Keyboard.getModifiers()`, which returns an integer bitmask of currently pressed modifier keys.

**Sources:** [input.go:412](), [input.go:28-40]()

### Slow Motion and Tracing

Touch operations integrate with Rod's development features:

| Feature | Method | Purpose |
|---------|--------|---------|
| Slow Motion | `page.browser.trySlowMotion()` | Adds delay between actions for visual debugging |
| Tracing | `page.tryTrace(TraceTypeInput, "touch")` | Logs touch actions with visual overlays |

The `Tap()` method explicitly enables both features ([input.go:446-447]()), making taps visible during development and debugging.

**Sources:** [input.go:446-447]()

---

## CDP Protocol Layer

Touch input translates to Chrome DevTools Protocol's `Input` domain. The `proto.InputDispatchTouchEvent` command dispatches touch events to the browser.

```mermaid
graph TB
    TouchMethods["Touch Methods"]
    
    Start["Start()"]
    Move["Move()"]
    End["End()"]
    Cancel["Cancel()"]
    Tap["Tap()"]
    
    TouchMethods --> Start
    TouchMethods --> Move
    TouchMethods --> End
    TouchMethods --> Cancel
    TouchMethods --> Tap
    
    CDP["proto.InputDispatchTouchEvent"]
    
    Start -->|"Type=TouchStart"| CDP
    Move -->|"Type=TouchMove"| CDP
    End -->|"Type=TouchEnd"| CDP
    Cancel -->|"Type=TouchCancel"| CDP
    Tap -->|"TouchStart + TouchEnd"| CDP
    
    CDPFields["CDP Fields:<br/>- Type (event type)<br/>- TouchPoints (array)<br/>- Modifiers (int)"]
    
    CDP --> CDPFields
    
    Browser["Chrome Browser<br/>Touch Event Handler"]
    CDP -->|".Call(page)"| Browser
```

**Sources:** [input.go:409-413](), [input.go:419-423](), [input.go:429-432](), [input.go:437-441]()

### Event Type Mapping

| Touch Method | CDP Event Type | Touch Points Required |
|--------------|----------------|-----------------------|
| `Start()` | `proto.InputDispatchTouchEventTypeTouchStart` | Yes (≥1) |
| `Move()` | `proto.InputDispatchTouchEventTypeTouchMove` | Yes (≥1) |
| `End()` | `proto.InputDispatchTouchEventTypeTouchEnd` | No (empty array) |
| `Cancel()` | `proto.InputDispatchTouchEventTypeTouchCancel` | No (empty array) |

**Sources:** [input.go:410](), [input.go:420](), [input.go:429](), [input.go:438]()

---

## Common Usage Patterns

### Simple Tap

```
page.Touch.Tap(150, 300)
```

**Sources:** [input.go:445-457]()

### Swipe Gesture

```
start := &proto.InputTouchPoint{ID: 0, X: 100, Y: 300}
mid := &proto.InputTouchPoint{ID: 0, X: 150, Y: 300}
end := &proto.InputTouchPoint{ID: 0, X: 300, Y: 300}

touch.Start(start)
touch.Move(mid)
touch.Move(end)
touch.End()
```

### Pinch-to-Zoom

```
// Two fingers start far apart
point0 := &proto.InputTouchPoint{ID: 0, X: 100, Y: 200}
point1 := &proto.InputTouchPoint{ID: 1, X: 300, Y: 200}
touch.Start(point0, point1)

// Move fingers closer (pinch in)
point0Close := &proto.InputTouchPoint{ID: 0, X: 150, Y: 200}
point1Close := &proto.InputTouchPoint{ID: 1, X: 250, Y: 200}
touch.Move(point0Close, point1Close)

// Complete gesture
touch.End()
```

### Long Press

```
point := &proto.InputTouchPoint{ID: 0, X: 200, Y: 200}

touch.Start(point)
time.Sleep(1 * time.Second)  // Hold for 1 second
touch.End()
```

**Sources:** [input.go:404-457]()

---

## Stateless Design

Unlike `Mouse` ([input.go:194-206]()), which maintains position state and button state, `Touch` is stateless ([input.go:392-396]()). This design reflects the fundamental difference between mouse and touch interaction models:

| Mouse | Touch |
|-------|-------|
| Has persistent cursor position | No cursor concept |
| Buttons can be held down across actions | Each touch gesture is complete |
| State tracked: `pos`, `buttons` | No state tracked |

This statelessness means:
- Touch points must be fully specified in each `Start()` and `Move()` call
- No implicit tracking of "current touch state"
- Each gesture is independent and explicit

**Sources:** [input.go:194-206](), [input.go:392-396]()

---

## Error Handling

Touch methods return `error` values that should be checked:

| Error Source | Description |
|--------------|-------------|
| CDP communication failure | Network or protocol errors when sending commands |
| Context cancellation | Page context cancelled during touch operation |
| Invalid touch points | Malformed or out-of-bounds coordinates |

All touch methods call `proto.InputDispatchTouchEvent.Call(t.page)`, which can fail if:
- The page has been closed or navigated away
- The browser connection is lost
- The coordinates are invalid for the viewport

**Sources:** [input.go:404-442]()

---

# Page: Network Control

# Network Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [hijack.go](hijack.go)
- [hijack_test.go](hijack_test.go)

</details>



## Purpose and Scope

Network Control in Rod provides capabilities to observe, intercept, modify, and mock network traffic between the browser and remote servers. This enables testing scenarios that require simulating network conditions, mocking API responses, injecting authentication credentials, and managing browser state like cookies.

This page covers the high-level architecture and core network control features. For detailed information on specific subsystems:
- Request interception and modification: see [Request Hijacking](#5.1)
- HTTP authentication handling: see [Authentication Handling](#5.2)

## Network Control Capabilities

Rod provides several network control mechanisms that operate at different layers:

| Capability | Scope | Use Cases |
|------------|-------|-----------|
| Request Hijacking | Browser or Page | Mock responses, modify requests/responses, simulate failures |
| Authentication Handling | Browser | Programmatic HTTP Basic Auth, prevent auth dialogs |
| Cookie Management | Browser Context | Session management, testing logged-in states |
| Certificate Control | Browser | Testing with self-signed certificates |
| Download Handling | Browser | Intercept and validate file downloads |

Sources: [hijack.go:1-456](), [browser.go:474-538]()

## Architecture Overview

```mermaid
graph TB
    subgraph "User Code"
        TestCode["Test Code<br/>test functions"]
    end
    
    subgraph "Rod Network Layer"
        BrowserHijack["Browser.HijackRequests()<br/>browser-wide interception"]
        PageHijack["Page.HijackRequests()<br/>page-specific interception"]
        HijackRouter["HijackRouter<br/>pattern matching & routing"]
        HandleAuth["Browser.HandleAuth()<br/>auth credential provider"]
        CookieAPI["GetCookies/SetCookies<br/>cookie management"]
    end
    
    subgraph "Hijack Context"
        Hijack["Hijack<br/>request/response context"]
        HijackRequest["HijackRequest<br/>read & modify request"]
        HijackResponse["HijackResponse<br/>mock or modify response"]
    end
    
    subgraph "CDP Protocol Layer"
        FetchDomain["Fetch Domain<br/>FetchEnable, RequestPaused"]
        FetchContinue["FetchContinueRequest<br/>pass through"]
        FetchFulfill["FetchFulfillRequest<br/>mock response"]
        FetchFail["FetchFailRequest<br/>simulate failure"]
        FetchAuth["FetchContinueWithAuth<br/>provide credentials"]
    end
    
    subgraph "Browser Process"
        NetworkStack["Chrome Network Stack"]
        AuthDialog["HTTP Auth Dialog"]
    end
    
    TestCode --> BrowserHijack
    TestCode --> PageHijack
    TestCode --> HandleAuth
    TestCode --> CookieAPI
    
    BrowserHijack --> HijackRouter
    PageHijack --> HijackRouter
    
    HijackRouter --> Hijack
    Hijack --> HijackRequest
    Hijack --> HijackResponse
    
    HijackRequest --> FetchContinue
    HijackResponse --> FetchFulfill
    HijackResponse --> FetchFail
    
    HandleAuth --> FetchAuth
    
    FetchDomain --> NetworkStack
    FetchContinue --> NetworkStack
    FetchFulfill --> NetworkStack
    FetchFail --> NetworkStack
    FetchAuth --> AuthDialog
    
    CookieAPI --> NetworkStack
```

**Network Control Data Flow**

The network control system intercepts traffic at the Chrome DevTools Protocol (CDP) Fetch domain level. When `FetchEnable` is called, the browser pauses all matching requests and emits `FetchRequestPaused` events. Rod's `HijackRouter` receives these events, matches them against registered patterns, and invokes handlers that can inspect and modify the request/response cycle.

Sources: [hijack.go:17-111](), [browser.go:415-455]()

## Cookie Management

Rod provides browser context-level cookie management through the Storage domain of CDP. Cookies can be retrieved, set, or cleared programmatically.

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `Browser.GetCookies()` | Retrieve all cookies for browser context | `[]*proto.NetworkCookie` |
| `Browser.SetCookies(cookies)` | Set multiple cookies | `error` |
| `Browser.SetCookies(nil)` | Clear all cookies | `error` |

**Implementation Details:**

The cookie methods operate on `proto.StorageGetCookies` and `proto.StorageSetCookies` CDP commands. They are scoped to the browser's `BrowserContextID`, which means cookies in an incognito browser context are isolated from the main browser context.

Sources: [browser.go:479-498](), [browser_test.go:292-318]()

## Certificate Control

```mermaid
graph LR
    TestCode["Test Code"] --> IgnoreCertErrors["Browser.IgnoreCertErrors(enable)"]
    IgnoreCertErrors --> SecurityDomain["Security.setIgnoreCertificateErrors"]
    SecurityDomain --> NetworkStack["Chrome Network Stack"]
    NetworkStack --> SelfSigned["Accept Self-Signed<br/>Certificates"]
```

**Usage:**

The `Browser.IgnoreCertErrors(enable bool)` method controls whether the browser accepts invalid certificates. This is essential for testing against local development servers or staging environments with self-signed certificates.

```go
err := browser.IgnoreCertErrors(true)
```

Sources: [browser.go:474-477]()

## Download Handling

Rod provides utilities to intercept and validate file downloads through the `Browser.WaitDownload()` mechanism.

```mermaid
stateDiagram-v2
    [*] --> SetBehavior: WaitDownload(dir)
    SetBehavior --> WaitingForDownload: returns wait function
    WaitingForDownload --> DownloadStarted: PageDownloadWillBegin event
    DownloadStarted --> DownloadComplete: PageDownloadProgress (completed)
    DownloadComplete --> RestoreBehavior: wait() returns
    RestoreBehavior --> [*]
```

**Download Process:**

1. `Browser.WaitDownload(dir)` sets download behavior to `AllowAndName` and specifies download directory
2. Returns a wait function that blocks until download completes
3. Listens for `PageDownloadWillBegin` and `PageDownloadProgress` events
4. Matches downloads by GUID and waits for `completed` state
5. Restores previous download behavior after completion

The method handles both regular downloads and data URI downloads (e.g., `data:text/plain` or blob URLs).

Sources: [browser.go:500-538](), [browser_test.go:320-394]()

## Network Control Subsystems

### Request Hijacking Overview

The hijacking system enables complete control over HTTP requests and responses. Handlers can:
- Inspect request headers, body, method, and URL
- Modify requests before sending to destination
- Load real responses and modify them
- Mock entire responses without hitting network
- Simulate network failures

Hijacking can be scoped to:
- **Browser-wide:** `Browser.HijackRequests()` - intercepts all requests across all pages
- **Page-specific:** `Page.HijackRequests()` - intercepts only requests from a single page

For detailed documentation, see [Request Hijacking](#5.1).

Sources: [hijack.go:17-32]()

### Authentication Handling Overview

HTTP Basic Authentication can be handled programmatically through `Browser.HandleAuth()`, which intercepts auth challenges and provides credentials automatically. This prevents browser auth dialogs from blocking automation.

The authentication handler:
- Enables the Fetch domain with `HandleAuthRequests: true`
- Waits for `FetchRequestPaused` and `FetchAuthRequired` events
- Responds with credentials via `FetchContinueWithAuth`

For detailed documentation, see [Authentication Handling](#5.2).

Sources: [hijack.go:412-455]()

## CDP Integration

```mermaid
graph TB
    subgraph "Rod API Layer"
        HijackAPI["HijackRequests()"]
        AuthAPI["HandleAuth()"]
        CookieAPI["GetCookies/SetCookies"]
    end
    
    subgraph "CDP Protocol Commands"
        FetchEnable["Fetch.enable"]
        FetchContinue["Fetch.continueRequest"]
        FetchFulfill["Fetch.fulfillRequest"]
        FetchFail["Fetch.failRequest"]
        FetchAuth["Fetch.continueWithAuth"]
        StorageGetCookies["Storage.getCookies"]
        StorageSetCookies["Storage.setCookies"]
    end
    
    subgraph "CDP Protocol Events"
        RequestPaused["Fetch.requestPaused"]
        AuthRequired["Fetch.authRequired"]
        DownloadBegin["Page.downloadWillBegin"]
        DownloadProgress["Page.downloadProgress"]
    end
    
    HijackAPI --> FetchEnable
    HijackAPI --> FetchContinue
    HijackAPI --> FetchFulfill
    HijackAPI --> FetchFail
    
    AuthAPI --> FetchEnable
    AuthAPI --> FetchAuth
    
    CookieAPI --> StorageGetCookies
    CookieAPI --> StorageSetCookies
    
    FetchEnable -.emits.-> RequestPaused
    FetchEnable -.emits.-> AuthRequired
    
    RequestPaused --> HijackAPI
    AuthRequired --> AuthAPI
    DownloadBegin -.monitored by.-> AuthAPI
    DownloadProgress -.monitored by.-> AuthAPI
```

**Protocol Layer Mapping**

All network control features in Rod are built on top of Chrome DevTools Protocol domains:
- **Fetch domain:** Request interception, authentication, failure simulation
- **Storage domain:** Cookie management
- **Security domain:** Certificate validation control
- **Page domain:** Download event monitoring

The `HijackRouter` internally calls `proto.FetchEnable.Call(client)` to activate interception and registers event handlers via `browser.eachEvent()` to receive `proto.FetchRequestPaused` events.

Sources: [hijack.go:53-111](), [browser.go:474-538]()

## State Management

Rod maintains network-related state in the browser's state cache (`browser.states`) to work around CDP's lack of query APIs for certain operations. For example:
- Previous `BrowserSetDownloadBehavior` settings are cached to restore after `WaitDownload()` completes
- Domain enable/disable states are tracked to manage lifecycle

The state cache uses `sync.Map` for concurrent access and stores CDP command parameters indexed by session ID and method name.

Sources: [browser.go:59-63](), [browser.go:500-538]()

## Error Handling

Network control operations can fail at multiple levels:

| Error Source | Example | Handling |
|--------------|---------|----------|
| CDP command failure | `Fetch.enable` rejected | Returned as `error` from method |
| Network timeout | Request never completes | Context cancellation via `Context()` |
| Handler panic | User code crashes in hijack handler | Captured by goroutine, logged via `OnError` |
| Invalid response | Malformed mock response | CDP validates and returns error |

The `Hijack` context includes an `OnError func(error)` callback that can be customized to handle errors from asynchronous operations like `LoadResponse()` or CDP command calls.

Sources: [hijack.go:201-216](), [hijack_test.go:217-248]()

---

# Page: Request Hijacking

# Request Hijacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_test.go](examples_test.go)
- [hijack.go](hijack.go)
- [hijack_test.go](hijack_test.go)
- [utils.go](utils.go)

</details>



## Purpose and Scope

Request hijacking enables interception and modification of network requests and responses between the browser and remote servers. This functionality allows complete control over HTTP/HTTPS traffic, including mocking responses, modifying request headers and bodies, simulating network failures, and implementing transparent proxies for testing purposes.

This page covers the `HijackRouter` system and related types for request interception. For HTTP basic authentication handling specifically, see [Authentication Handling](#5.2). For general event handling mechanisms, see [Event Handling](#6).

Sources: [hijack.go:1-456]()

---

## System Overview

The hijacking system operates by enabling the Chrome DevTools Protocol (CDP) Fetch domain, which pauses network requests before they reach their destination. Rod intercepts these paused requests, allowing user-defined handlers to inspect and modify them before continuation.

### Request Lifecycle

The complete flow of a hijacked request follows this path:

```
browser → rod (intercept) → handler logic → rod → server → rod → handler logic → rod → browser
          ↑________________request phase_____________↑    ↑_______response phase________↑
```

Each phase can be modified or short-circuited by handler functions registered with the router.

**Lifecycle Diagram: Request Hijacking Flow**

```mermaid
sequenceDiagram
    participant B as "Browser"
    participant R as "HijackRouter"
    participant H as "Handler Function"
    participant S as "Server"
    
    B->>R: "FetchRequestPaused event"
    R->>H: "Call handler with Hijack context"
    
    alt "ContinueRequest"
        H->>R: "ContinueRequest()"
        R->>B: "FetchContinueRequest"
        B->>S: "Original request"
        S->>B: "Response"
    else "LoadResponse + Modify"
        H->>S: "client.Do(req)"
        S->>H: "HTTP response"
        H->>H: "Modify response body/headers"
        H->>R: "Return with modified Response"
        R->>B: "FetchFulfillRequest"
    else "Mock Response"
        H->>H: "SetBody/SetHeader"
        H->>R: "Return with mocked Response"
        R->>B: "FetchFulfillRequest"
    else "Fail Request"
        H->>R: "Fail(NetworkErrorReason)"
        R->>B: "FetchFailRequest"
    end
```

Sources: [hijack.go:17-32](), [hijack.go:53-111](), [examples_test.go:497-535]()

---

## Core Components

### HijackRouter

The `HijackRouter` is the central orchestrator for request interception. It manages handler registration, pattern matching, and event dispatching.

**Component Architecture**

```mermaid
graph TB
    Browser["Browser/Page"]
    Router["HijackRouter"]
    Enable["proto.FetchEnable"]
    Handlers["handlers: []hijackHandler"]
    Client["proto.Client"]
    
    Browser -->|"HijackRequests()"| Router
    Router -->|"contains"| Enable
    Router -->|"contains"| Handlers
    Router -->|"uses"| Client
    
    subgraph "Handler Registration"
        Add["Add(pattern, type, fn)"]
        Remove["Remove(pattern)"]
    end
    
    subgraph "Lifecycle"
        Run["Run()"]
        Stop["Stop()"]
    end
    
    Router --> Add
    Router --> Remove
    Router --> Run
    Router --> Stop
    
    Add -->|"updates"| Enable
    Add -->|"appends to"| Handlers
    Remove -->|"filters"| Handlers
    
    Run -->|"listens to"| FetchEvents["FetchRequestPaused events"]
    FetchEvents -->|"dispatches to"| Handlers
```

Sources: [hijack.go:34-51](), [hijack.go:113-145]()

### Key Types

| Type | Purpose | File Location |
|------|---------|---------------|
| `HijackRouter` | Manages handler registration and event routing | [hijack.go:34-42]() |
| `Hijack` | Context passed to each handler containing request/response | [hijack.go:201-216]() |
| `HijackRequest` | Request inspection and modification interface | [hijack.go:252-256]() |
| `HijackResponse` | Response construction and modification interface | [hijack.go:328-333]() |
| `hijackHandler` | Internal handler registration with pattern matching | [hijack.go:194-199]() |

Sources: [hijack.go:34-333]()

### Router Instantiation

Both `Browser` and `Page` objects can create hijack routers with different scopes:

```go
// Browser-level: intercepts requests for all pages
router := browser.HijackRequests()

// Page-level: intercepts requests only for this page
router := page.HijackRequests()
```

Browser-level routers intercept traffic across all tabs, while page-level routers are scoped to a single page instance.

Sources: [hijack.go:17-32]()

---

## Handler Registration

### Adding Handlers

Handlers are registered using URL patterns that match against request URLs. The pattern syntax follows `proto.FetchRequestPattern.URLPattern` specification.

**Method Signature:**
```go
func (r *HijackRouter) Add(
    pattern string,
    resourceType proto.NetworkResourceType,
    handler func(*Hijack)
) error
```

**Pattern Matching Process:**

```mermaid
flowchart TD
    Event["FetchRequestPaused event"]
    CheckHandlers{"For each handler"}
    MatchPattern{"Pattern matches\nrequest URL?"}
    Execute["Execute handler(ctx)"]
    CheckSkip{"ctx.Skip?"}
    NextHandler["Continue to next handler"]
    CheckContinue{"ctx.continueRequest\nset?"}
    SendContinue["Send FetchContinueRequest"]
    CheckFail{"ctx.Response.fail\nset?"}
    SendFail["Send FetchFailRequest"]
    SendFulfill["Send FetchFulfillRequest"]
    Done["Done"]
    
    Event --> CheckHandlers
    CheckHandlers --> MatchPattern
    MatchPattern -->|"No"| CheckHandlers
    MatchPattern -->|"Yes"| Execute
    Execute --> CheckContinue
    CheckContinue -->|"Yes"| SendContinue
    SendContinue --> Done
    CheckContinue -->|"No"| CheckSkip
    CheckSkip -->|"Yes"| NextHandler
    NextHandler --> CheckHandlers
    CheckSkip -->|"No"| CheckFail
    CheckFail -->|"Yes"| SendFail
    SendFail --> Done
    CheckFail -->|"No"| SendFulfill
    SendFulfill --> Done
```

Sources: [hijack.go:113-129](), [hijack.go:69-110]()

### Pattern Examples

| Pattern | Matches | Example Usage |
|---------|---------|---------------|
| `*.js` | All JavaScript files | Inject code into all JS responses |
| `*api.example.com*` | API endpoint domain | Mock API responses |
| `https://cdn.com/*` | Specific CDN | Block or modify static assets |
| `*` | All requests | Universal interception |

The pattern is converted to a regular expression using `proto.PatternToReg()` for matching.

Sources: [hijack.go:120](), [hijack_test.go:44-95]()

### Removing Handlers

Handlers can be removed by their original pattern:

```go
router.Remove("*.js")
```

This updates both the handler list and the `proto.FetchEnable` patterns, then re-calls the enable command.

Sources: [hijack.go:132-145]()

---

## Hijack Context

Each matched request receives a `Hijack` context containing the request, response builders, and control flow options.

**Hijack Context Structure:**

```mermaid
classDiagram
    class Hijack {
        +HijackRequest Request
        +HijackResponse Response
        +OnError func(error)
        +bool Skip
        +interface CustomState
        -FetchContinueRequest continueRequest
        -Browser browser
        +ContinueRequest(cq)
        +LoadResponse(client, loadBody) error
    }
    
    class HijackRequest {
        -FetchRequestPaused event
        -http.Request req
        +Type() NetworkResourceType
        +Method() string
        +URL() url.URL
        +Header(key) string
        +Headers() NetworkHeaders
        +Body() string
        +JSONBody() gson.JSON
        +Req() http.Request
        +SetContext(ctx) HijackRequest
        +SetBody(obj) HijackRequest
        +IsNavigation() bool
    }
    
    class HijackResponse {
        -FetchFulfillRequest payload
        -FetchFailRequest fail
        +http.Response RawResponse
        +Payload() FetchFulfillRequest
        +Body() string
        +Headers() http.Header
        +SetHeader(pairs) HijackResponse
        +AddHeader(pairs) HijackResponse
        +SetBody(obj) HijackResponse
        +Fail(reason) HijackResponse
    }
    
    Hijack --> HijackRequest
    Hijack --> HijackResponse
```

Sources: [hijack.go:201-216](), [hijack.go:252-327](), [hijack.go:328-410]()

### Request Inspection

The `HijackRequest` provides read access to the intercepted request:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `Type()` | `proto.NetworkResourceType` | Resource type (Document, XHR, Script, etc.) |
| `Method()` | `string` | HTTP method (GET, POST, etc.) |
| `URL()` | `*url.URL` | Parsed request URL |
| `Header(key)` | `string` | Single header value |
| `Headers()` | `proto.NetworkHeaders` | All headers |
| `Body()` | `string` | Request body as string |
| `JSONBody()` | `gson.JSON` | Parsed JSON body |
| `IsNavigation()` | `bool` | True if document navigation |

Sources: [hijack.go:258-326]()

### Request Modification

Modifications to the request are applied to the underlying `http.Request`:

```go
// Modify headers
ctx.Request.Req().Header.Set("Authorization", "Bearer token")

// Change request body
ctx.Request.SetBody([]byte("modified body"))
ctx.Request.SetBody(map[string]string{"key": "value"}) // JSON encoded

// Change context (for timeout/cancellation)
ctx.Request.SetContext(customContext)
```

Sources: [hijack.go:294-321](), [hijack_test.go:44-50]()

### Response Construction

The `HijackResponse` allows building the response that will be sent to the browser:

```go
// Set status code
ctx.Response.Payload().ResponseCode = http.StatusCreated

// Set headers
ctx.Response.SetHeader("Content-Type", "application/json")
ctx.Response.AddHeader("Set-Cookie", "session=abc123")

// Set body
ctx.Response.SetBody([]byte("raw bytes"))
ctx.Response.SetBody("string content")
ctx.Response.SetBody(map[string]interface{}{"status": "ok"}) // JSON encoded
```

Sources: [hijack.go:357-404](), [hijack_test.go:72-89]()

---

## Handler Patterns

### Pattern 1: Transparent Proxy (Pass-Through)

Allow the request to proceed normally without modification:

```go
router.MustAdd("*", func(ctx *rod.Hijack) {
    ctx.MustLoadResponse()
})
```

The `LoadResponse()` method sends the request to the actual destination and loads the real response into `ctx.Response`.

Sources: [hijack_test.go:92-100](), [hijack.go:223-250]()

### Pattern 2: Continue Without Interception

Skip hijacking entirely and let the browser handle the request:

```go
router.MustAdd("*.css", func(ctx *rod.Hijack) {
    ctx.ContinueRequest(&proto.FetchContinueRequest{})
})
```

This is useful for allowing certain resource types to bypass the hijacking system.

Sources: [hijack.go:218-221](), [hijack_test.go:110-131]()

### Pattern 3: Load and Modify Response

Fetch the real response, then modify it before sending to the browser:

```go
router.MustAdd("*.js", func(ctx *rod.Hijack) {
    // Fetch real response
    ctx.MustLoadResponse()
    
    // Append code to JavaScript files
    ctx.Response.SetBody(ctx.Response.Body() + "\nconsole.log('injected');")
})
```

Sources: [examples_test.go:511-526](), [hijack_test.go:44-90]()

### Pattern 4: Mock Complete Response

Provide a fully mocked response without contacting the server:

```go
router.MustAdd("*api.example.com*", func(ctx *rod.Hijack) {
    ctx.Response.SetHeader("Content-Type", "application/json")
    ctx.Response.SetBody(map[string]string{
        "status": "success",
        "data": "mocked",
    })
})
```

Sources: [hijack_test.go:173-189]()

### Pattern 5: Fail Request

Simulate network failures:

```go
router.MustAdd("*analytics.com*", func(ctx *rod.Hijack) {
    ctx.Response.Fail(proto.NetworkErrorReasonAborted)
})
```

This sends a `FetchFailRequest` to the browser, which will trigger network error handlers in the page.

Sources: [hijack.go:406-410](), [hijack_test.go:251-282]()

### Pattern 6: Handler Chaining with Skip

Multiple handlers can be registered for the same URL pattern. Use `Skip` to continue to the next handler:

```go
router.MustAdd(url, func(ctx *rod.Hijack) {
    // Check some condition
    if shouldSkip {
        ctx.Skip = true
        return
    }
    // Handle the request
})

router.MustAdd(url, func(ctx *rod.Hijack) {
    // This will be called if first handler set Skip = true
})
```

Sources: [hijack.go:88-90](), [hijack_test.go:191-215]()

---

## Router Lifecycle

### Starting the Router

After registering handlers, start the router to begin intercepting requests:

```go
router := page.HijackRequests()
router.MustAdd("*.js", handler)

go router.Run() // Non-blocking

// Or blocking version
router.Run()
```

The `Run()` method starts listening for `FetchRequestPaused` events and dispatching to handlers.

Sources: [hijack.go:184-186](), [examples_test.go:528]()

### Stopping the Router

Stop interception and disable the Fetch domain:

```go
router.Stop() // Disables hijacking and cleans up
```

This cancels the event listener context and calls `proto.FetchDisable`.

Sources: [hijack.go:189-192]()

### Lifecycle Best Practices

```go
router := page.HijackRequests()
defer router.MustStop() // Ensure cleanup

router.MustAdd("*", handler)
go router.Run()

// ... perform page operations ...
```

Always use `defer` to ensure the router is stopped, as leaving the Fetch domain enabled can affect page caching and performance.

Sources: [hijack_test.go:41-42](), [hijack.go:23-24]()

---

## Advanced Features

### Custom State

Each `Hijack` context provides a `CustomState` field for storing arbitrary data:

```go
type MyState struct {
    Counter int
    UserID  string
}

router.MustAdd("*", func(ctx *rod.Hijack) {
    ctx.CustomState = &MyState{Counter: 10}
    // State can be accessed by subsequent handlers or used for cleanup
})
```

Sources: [hijack.go:212-213](), [hijack_test.go:51-55]()

### Error Handling

The `OnError` callback is invoked when CDP commands fail during hijacking:

```go
router.MustAdd("*", func(ctx *rod.Hijack) {
    ctx.OnError = func(err error) {
        log.Printf("Hijack error: %v", err)
    }
    
    ctx.MustLoadResponse()
})
```

This is useful for debugging CDP communication failures or network issues.

Sources: [hijack.go:177](), [hijack_test.go:217-249]()

### LoadResponse Options

The `LoadResponse()` method accepts an `http.Client` and a `loadBody` flag:

```go
// Custom HTTP client with timeout
client := &http.Client{
    Timeout: 5 * time.Second,
}

ctx.LoadResponse(client, true) // Load body into ctx.Response.payload.Body
ctx.LoadResponse(client, false) // Only load headers, no body
```

The `loadBody` parameter controls whether the response body is read into memory. Set to `false` for large responses or when only headers are needed.

Sources: [hijack.go:224-250](), [hijack_test.go:67]()

### Request Context Control

Control request timing and cancellation using contexts:

```go
router.MustAdd("*", func(ctx *rod.Hijack) {
    // Add timeout to the request
    reqCtx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
    defer cancel()
    
    ctx.Request.SetContext(reqCtx)
    ctx.LoadResponse(http.DefaultClient, true)
})
```

Sources: [hijack.go:299-303](), [hijack_test.go:45]()

---

## Browser-Level vs Page-Level Hijacking

### Browser-Level Router

Created via `browser.HijackRequests()`, intercepts all requests across all pages and targets:

```go
router := browser.HijackRequests()
defer router.MustStop()

router.MustAdd("*.jpg", handler) // Applies to all pages

go router.Run()

page1 := browser.MustPage("https://example1.com") // Handler applies
page2 := browser.MustPage("https://example2.com") // Handler applies
```

Sources: [hijack.go:17-20](), [hijack_test.go:262]()

### Page-Level Router

Created via `page.HijackRequests()`, scoped to a single page instance:

```go
page := browser.MustPage("https://example.com")
router := page.HijackRequests()
defer router.MustStop()

router.MustAdd("*.jpg", handler) // Only applies to this page

go router.Run()
```

Sources: [hijack.go:22-32](), [hijack_test.go:41]()

### Comparison Table

| Aspect | Browser-Level | Page-Level |
|--------|---------------|------------|
| Scope | All pages and targets | Single page |
| Event Filtering | By browser session | By page session |
| Use Case | Global request mocking | Page-specific interception |
| Resource Usage | Single router for all pages | One router per page |

Sources: [hijack.go:17-32](), [hijack.go:53-68]()

---

## HTTP Authentication Integration

While request hijacking handles general network interception, HTTP basic authentication has a dedicated helper. See [Authentication Handling](#5.2) for details on `Browser.HandleAuth()`.

The authentication system uses the same Fetch domain but specifically handles `FetchAuthRequired` events rather than general `FetchRequestPaused` events.

Sources: [hijack.go:412-455]()

---

## Implementation Details

### Event Routing

The router initialization establishes an event listener for `FetchRequestPaused`:

```mermaid
flowchart LR
    Browser["Browser CDP Connection"]
    EventStream["Event Stream"]
    Router["HijackRouter.eachEvent()"]
    Dispatch["Dispatch to handlers"]
    
    Browser -->|"FetchRequestPaused"| EventStream
    EventStream -->|"Filter by SessionID"| Router
    Router -->|"Pattern match"| Dispatch
    Dispatch -->|"Goroutine per request"| HandlerFunc["Handler Function"]
```

Each event is processed in its own goroutine to avoid blocking subsequent events.

Sources: [hijack.go:53-111]()

### Pattern to Regex Conversion

URL patterns are converted to regular expressions for efficient matching:

```go
pattern := "*.js"
reg := regexp.MustCompile(proto.PatternToReg(pattern))
```

The `proto.PatternToReg()` function in the protocol library converts glob-style patterns to regex patterns.

Sources: [hijack.go:120-126]()

### State Management

The router maintains two parallel data structures:

1. `enable.Patterns` - Array of `FetchRequestPattern` sent to CDP
2. `handlers` - Array of `hijackHandler` with compiled regexes

These must stay synchronized during `Add()` and `Remove()` operations.

Sources: [hijack.go:39-50](), [hijack.go:113-145]()

---

## Caveats and Limitations

### Caching Impact

Enabling request hijacking disables browser caching for the duration of the hijack:

> "Enabling hijacking disables page caching, but such as 304 Not Modified will still work as expected."

Sources: [hijack.go:23-24]()

### Binary Data Limitation

Request bodies are captured as strings via the DevTools Protocol:

> "Body of the request, devtools API doesn't support binary data yet, only string can be captured."

This means binary POST data may not be fully accessible in handler functions.

Sources: [hijack.go:284-287]()

### Empty Response Body

When mocking a response with an empty body, you must explicitly set it to an empty string:

```go
ctx.Response.SetBody("") // Required for empty responses
```

Omitting the body entirely will cause the browser to hang waiting for data.

Sources: [hijack_test.go:133-150]()

### Domain Conflicts

Only one entity should control the Fetch domain at a time:

> "When use Fetch domain outside the router should be stopped."

Using other Fetch domain features while a router is active may cause conflicts.

Sources: [hijack.go:23]()

---

## Testing and Debugging

### Mock HTTP Transport

For testing `LoadResponse()` error paths, use a custom `http.RoundTripper`:

```go
type MockRoundTripper struct {
    err error
    res *http.Response
}

func (m *MockRoundTripper) RoundTrip(*http.Request) (*http.Response, error) {
    if m.err != nil {
        return nil, m.err
    }
    return m.res, nil
}

client := &http.Client{
    Transport: &MockRoundTripper{err: errors.New("network error")},
}
ctx.LoadResponse(client, true)
```

Sources: [hijack_test.go:295-304]()

### Inspecting Hijacked Events

Use the `event` field in `HijackRequest` to access the raw `FetchRequestPaused` event:

```go
router.MustAdd("*", func(ctx *rod.Hijack) {
    event := ctx.Request.event
    log.Printf("RequestID: %s", event.RequestID)
    log.Printf("ResourceType: %s", event.ResourceType)
})
```

Sources: [hijack.go:254-255](), [hijack.go:259-261]()

---

## Common Use Cases

### API Mocking for Tests

Replace API responses with test data:

```go
router.MustAdd("*api.example.com/users*", func(ctx *rod.Hijack) {
    ctx.Response.SetBody(map[string]interface{}{
        "users": []map[string]string{
            {"id": "1", "name": "Test User"},
        },
    })
})
```

### Code Injection

Inject JavaScript into page resources:

```go
router.MustAdd("*.js", func(ctx *rod.Hijack) {
    ctx.MustLoadResponse()
    injectedCode := "\nconsole.log('Tracking initialized');"
    ctx.Response.SetBody(ctx.Response.Body() + injectedCode)
})
```

Sources: [examples_test.go:511-526]()

### Network Condition Simulation

Simulate slow networks or failures:

```go
router.MustAdd("*cdn.com*", func(ctx *rod.Hijack) {
    time.Sleep(2 * time.Second) // Simulate latency
    ctx.MustLoadResponse()
})

router.MustAdd("*analytics.com*", func(ctx *rod.Hijack) {
    ctx.Response.Fail(proto.NetworkErrorReasonConnectionFailed)
})
```

### Request Header Modification

Add authentication or modify headers:

```go
router.MustAdd("*", func(ctx *rod.Hijack) {
    ctx.Request.Req().Header.Set("Authorization", "Bearer "+token)
    ctx.Request.Req().Header.Set("User-Agent", "CustomBot/1.0")
    ctx.MustLoadResponse()
})
```

Sources: [hijack_test.go:46]()

### Resource Blocking

Block specific resource types to improve test performance:

```go
// Block images
router.MustAdd("*", func(ctx *rod.Hijack) {
    if ctx.Request.Type() == proto.NetworkResourceTypeImage {
        ctx.Response.Fail(proto.NetworkErrorReasonAborted)
        return
    }
    ctx.ContinueRequest(&proto.FetchContinueRequest{})
})
```

Sources: [hijack.go:259-261]()

---

# Page: Authentication Handling

# Authentication Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [hijack.go](hijack.go)
- [hijack_test.go](hijack_test.go)

</details>



## Purpose and Scope

This document covers Rod's automatic handling of HTTP Basic Authentication to prevent browser authentication popups. When a web server responds with a `401 Unauthorized` status and `WWW-Authenticate` header, browsers normally display a modal dialog requesting credentials. Rod's authentication handler intercepts these requests at the protocol level and automatically provides credentials without user interaction.

For intercepting and modifying general HTTP requests and responses, see [Request Hijacking](#5.1). For general event handling patterns, see [Event Handling](#6).

**Sources:** [hijack.go:412-455]()

---

## Overview

HTTP Basic Authentication is a simple authentication scheme built into the HTTP protocol. When a server requires authentication, it sends a `401 Unauthorized` response with a `WWW-Authenticate: Basic realm="..."` header. Browsers typically display a popup dialog requesting username and password.

In browser automation scenarios, these authentication dialogs are problematic because:
- They block JavaScript execution
- They cannot be interacted with via standard DOM APIs
- They require manual intervention unless handled at the protocol level

Rod solves this by using the Chrome DevTools Protocol's Fetch domain to intercept authentication challenges and respond with credentials automatically.

**Sources:** [hijack.go:412-455](), [hijack_test.go:350-384]()

---

## System Architecture

```mermaid
graph TB
    subgraph "User Code"
        UserScript["User Automation Script"]
    end
    
    subgraph "Rod Authentication Handler"
        HandleAuth["Browser.HandleAuth()<br/>username, password"]
        WaitEvents["Event Waiters<br/>WaitEvent()"]
        FetchEnable["proto.FetchEnable<br/>HandleAuthRequests: true"]
    end
    
    subgraph "CDP Events"
        RequestPaused["FetchRequestPaused"]
        AuthRequired["FetchAuthRequired"]
    end
    
    subgraph "CDP Commands"
        ContinueReq["FetchContinueRequest"]
        ContinueAuth["FetchContinueWithAuth<br/>ProvideCredentials"]
    end
    
    subgraph "Chrome Browser"
        FetchDomain["Fetch Domain"]
        AuthChallenge["Auth Challenge Interceptor"]
        HttpRequest["HTTP Request"]
    end
    
    UserScript -->|"HandleAuth('user','pass')"| HandleAuth
    HandleAuth --> FetchEnable
    HandleAuth --> WaitEvents
    
    FetchEnable --> FetchDomain
    FetchDomain --> AuthChallenge
    
    AuthChallenge -->|"emits"| RequestPaused
    AuthChallenge -->|"emits"| AuthRequired
    
    WaitEvents -->|"receives"| RequestPaused
    WaitEvents -->|"receives"| AuthRequired
    
    WaitEvents -->|"sends"| ContinueReq
    WaitEvents -->|"sends"| ContinueAuth
    
    ContinueReq --> FetchDomain
    ContinueAuth --> FetchDomain
    
    FetchDomain -->|"allows"| HttpRequest
```

**Diagram: Authentication Handling System Components**

The authentication handler operates by:
1. **Enabling Fetch Domain** with `HandleAuthRequests: true` to intercept auth challenges
2. **Waiting for Events** using two separate event waiters for the request pause and auth challenge
3. **Responding to Events** by continuing the request and providing credentials
4. **Cleanup** by restoring previous Fetch domain state

**Sources:** [hijack.go:412-455]()

---

## Event Flow Sequence

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Browser as "Browser"
    participant CDP as "CDP Client"
    participant Chrome as "Chrome Browser"
    participant Server as "HTTP Server"
    
    User->>Browser: HandleAuth("user", "pass")
    
    Browser->>Browser: DisableDomain(FetchEnable)
    Browser->>CDP: FetchEnable<br/>{HandleAuthRequests: true}
    CDP->>Chrome: Enable Fetch Domain
    
    Browser->>Browser: WaitEvent(FetchRequestPaused)
    Browser->>Browser: WaitEvent(FetchAuthRequired)
    
    Note over User,Browser: User navigates to protected page
    
    Chrome->>Server: GET /protected
    Server-->>Chrome: 401 Unauthorized<br/>WWW-Authenticate: Basic realm="..."
    
    Chrome->>CDP: FetchRequestPaused event
    CDP->>Browser: RequestPaused received
    
    Browser->>CDP: FetchContinueRequest<br/>{RequestID}
    CDP->>Chrome: Continue Request
    
    Chrome->>CDP: FetchAuthRequired event
    CDP->>Browser: AuthRequired received
    
    Browser->>CDP: FetchContinueWithAuth<br/>{RequestID, Response: ProvideCredentials,<br/>Username, Password}
    CDP->>Chrome: Provide Credentials
    
    Chrome->>Server: GET /protected<br/>Authorization: Basic ...
    Server-->>Chrome: 200 OK
    
    Browser->>Browser: EnableDomain() restore
    Browser-->>User: return nil (success)
```

**Diagram: Authentication Event Flow**

The two-event sequence is critical:
1. **FetchRequestPaused** - Fired when the initial request is intercepted
2. **FetchAuthRequired** - Fired when the 401 response triggers an auth challenge

The handler must respond to both events in sequence. First, it continues the paused request. Then, when the auth challenge arrives, it provides credentials.

**Sources:** [hijack.go:412-455](), [hijack_test.go:356-367]()

---

## Core Components and Code Entities

### Browser.HandleAuth Function

```mermaid
graph LR
    subgraph "Function Signature"
        HandleAuth["Browser.HandleAuth(username, password)<br/>returns: func() error"]
    end
    
    subgraph "Domain Management"
        DisableDomain["b.DisableDomain(FetchEnable)"]
        EnableDomain["b.EnableDomain(FetchEnable<br/>{HandleAuthRequests: true})"]
    end
    
    subgraph "Event Structures"
        RequestPaused["proto.FetchRequestPaused<br/>{RequestID}"]
        AuthRequired["proto.FetchAuthRequired<br/>{RequestID}"]
    end
    
    subgraph "CDP Commands"
        Continue["proto.FetchContinueRequest<br/>{RequestID}"]
        Auth["proto.FetchContinueWithAuth<br/>{RequestID, AuthChallengeResponse}"]
    end
    
    subgraph "Context Control"
        ContextCancel["context.WithCancel(b.ctx)"]
        WaitPaused["b.Context(ctx).WaitEvent(paused)"]
        WaitAuth["b.Context(ctx).WaitEvent(auth)"]
    end
    
    HandleAuth --> DisableDomain
    HandleAuth --> EnableDomain
    HandleAuth --> ContextCancel
    
    ContextCancel --> WaitPaused
    ContextCancel --> WaitAuth
    
    WaitPaused --> RequestPaused
    WaitAuth --> AuthRequired
    
    RequestPaused --> Continue
    AuthRequired --> Auth
```

**Diagram: HandleAuth Function Components**

| Component | Type | Purpose |
|-----------|------|---------|
| `Browser.HandleAuth` | Method | Entry point for setting up authentication handling |
| `DisableDomain` | Method | Saves and disables current Fetch domain state |
| `EnableDomain` | Method | Enables Fetch domain with auth handling |
| `proto.FetchEnable` | Struct | CDP command to enable Fetch domain |
| `HandleAuthRequests` | Field | Boolean flag to intercept auth challenges |
| `proto.FetchRequestPaused` | Event | Fired when request is intercepted |
| `proto.FetchAuthRequired` | Event | Fired when auth challenge occurs |
| `proto.FetchContinueRequest` | Command | Continues a paused request |
| `proto.FetchContinueWithAuth` | Command | Provides authentication credentials |
| `proto.FetchAuthChallengeResponse` | Struct | Contains auth response details |

**Sources:** [hijack.go:412-455]()

---

## Usage Patterns

### Basic Usage

The simplest usage pattern is to call `HandleAuth` in a goroutine before navigating to a protected page:

```go
go browser.MustHandleAuth("username", "password")()

page := browser.MustPage("https://example.com/protected")
```

The `HandleAuth` method returns a function that blocks until authentication completes or fails. Running it in a goroutine allows the navigation to proceed concurrently.

**Sources:** [hijack_test.go:370-373]()

### Error Handling Pattern

For production code, handle potential authentication errors:

```go
wait := browser.HandleAuth("username", "password")

go func() {
    page, err := browser.Page(proto.TargetCreateTarget{
        URL: "https://example.com/protected",
    })
    if err != nil {
        log.Fatal(err)
    }
    defer page.MustClose()
}()

err := wait()
if err != nil {
    log.Fatal("Authentication failed:", err)
}
```

The wait function returns an error if:
- The `FetchContinueRequest` call fails
- The `FetchContinueWithAuth` call fails
- The context is canceled before authentication completes

**Sources:** [hijack.go:428-454](), [hijack_test.go:375-383]()

### Server-Side Implementation Example

For testing purposes, here's how a server with basic auth is typically implemented:

```go
func handler(w http.ResponseWriter, r *http.Request) {
    user, pass, ok := r.BasicAuth()
    if !ok {
        w.Header().Add("WWW-Authenticate", `Basic realm="web"`)
        w.WriteHeader(http.StatusUnauthorized)
        return
    }
    
    // Validate credentials
    if user == "expected" && pass == "password" {
        w.Write([]byte("authenticated content"))
    } else {
        w.WriteHeader(http.StatusForbidden)
    }
}
```

**Sources:** [hijack_test.go:356-367]()

---

## Implementation Details

### Domain State Management

The authentication handler uses domain enable/disable functions to manage Fetch domain state:

```
enable := b.DisableDomain("", &proto.FetchEnable{})
disable := b.EnableDomain("", &proto.FetchEnable{
    HandleAuthRequests: true,
})
```

At [hijack.go:416-419]():
- `DisableDomain` returns a function that restores the previous state
- `EnableDomain` returns a function that disables the newly enabled state
- Both are deferred in the wait function to ensure cleanup

**Sources:** [hijack.go:416-419]()

### Event Wait Pattern

The handler uses two separate event waiters that share the same context:

```
ctx, cancel := context.WithCancel(b.ctx)
waitPaused := b.Context(ctx).WaitEvent(paused)
waitAuth := b.Context(ctx).WaitEvent(auth)
```

At [hijack.go:424-426]():
- Both waiters use the same cancelable context
- `cancel()` is deferred to stop both waiters when authentication completes
- The parent browser context `b.ctx` provides base timeout/cancellation

**Sources:** [hijack.go:424-426]()

### Authentication Response Structure

The credentials are provided via the `FetchContinueWithAuth` command:

```
proto.FetchContinueWithAuth{
    RequestID: auth.RequestID,
    AuthChallengeResponse: &proto.FetchAuthChallengeResponse{
        Response: proto.FetchAuthChallengeResponseResponseProvideCredentials,
        Username: username,
        Password: password,
    },
}
```

At [hijack.go:444-450]():
- `RequestID` links the response to the auth challenge event
- `Response` field must be set to `ProvideCredentials` to supply credentials
- Alternative responses include `Default` (show dialog) and `CancelAuth` (cancel)

**Sources:** [hijack.go:444-450]()

---

## Protocol Details

### Fetch Domain Commands

| Command | Purpose | Key Fields |
|---------|---------|------------|
| `Fetch.enable` | Enable request interception | `handleAuthRequests: bool` |
| `Fetch.continueRequest` | Continue a paused request | `requestId: RequestId` |
| `Fetch.continueWithAuth` | Respond to auth challenge | `requestId: RequestId`<br/>`authChallengeResponse: AuthChallengeResponse` |
| `Fetch.disable` | Disable request interception | None |

### Fetch Domain Events

| Event | Trigger | Key Fields |
|-------|---------|------------|
| `Fetch.requestPaused` | Request intercepted | `requestId: RequestId`<br/>`request: Request` |
| `Fetch.authRequired` | Auth challenge received | `requestId: RequestId`<br/>`request: Request` |

### AuthChallengeResponse Options

The `Response` field in `AuthChallengeResponse` can have three values:

| Value | Effect | Use Case |
|-------|--------|----------|
| `ProvideCredentials` | Supply username/password | Automatic authentication |
| `Default` | Show browser's auth dialog | Manual authentication |
| `CancelAuth` | Cancel the authentication | Abort authentication |

**Sources:** [hijack.go:444-450]()

---

## Concurrency and Timing

### Goroutine Pattern

The authentication handler must run concurrently with navigation:

```mermaid
graph TB
    subgraph "Main Thread"
        CallHandle["browser.HandleAuth(u, p)"]
        Navigate["browser.Page(url)"]
    end
    
    subgraph "Auth Goroutine"
        Wait["wait() blocks"]
        PausedEvent["Wait for RequestPaused"]
        Continue["Send ContinueRequest"]
        AuthEvent["Wait for AuthRequired"]
        Provide["Send ContinueWithAuth"]
        Return["Return error or nil"]
    end
    
    CallHandle -->|"returns wait func"| Wait
    Wait --> PausedEvent
    Navigate -->|"triggers"| PausedEvent
    PausedEvent --> Continue
    Continue --> AuthEvent
    AuthEvent --> Provide
    Provide --> Return
```

**Diagram: Concurrency Pattern**

The handler must be started before or concurrently with navigation because:
1. The `FetchEnable` must be active before the request is sent
2. The event waiters must be listening before events are emitted
3. The handler blocks until authentication completes

**Sources:** [hijack_test.go:370-373]()

### Race Condition Prevention

At [hijack.go:424-431](), the handler sets up both event waiters before returning the wait function. This prevents the race condition where:
1. Navigation triggers the request
2. Events are emitted before waiters are set up
3. Events are missed and authentication hangs

By setting up waiters in `HandleAuth` rather than in the wait function, the handler is ready before any navigation occurs.

**Sources:** [hijack.go:424-431]()

---

## Limitations and Considerations

### Authentication Scope

The authentication handler:
- **Only handles HTTP Basic Authentication** - Does not support Digest, NTLM, or other schemes
- **Single use** - Each `HandleAuth` call handles one authentication sequence
- **Browser-wide** - Cannot be scoped to specific pages or domains in the current implementation

### State Management

Important considerations:
1. **Fetch Domain State** - The handler temporarily modifies the Fetch domain configuration. Other code using the Fetch domain may be affected during authentication.
2. **Cleanup Required** - The returned wait function performs cleanup via deferred calls. It must be executed, even if navigation is canceled.
3. **Context Cancellation** - If the browser context is canceled during authentication, the handler returns immediately without providing credentials.

**Sources:** [hijack.go:428-431]()

### Error Scenarios

| Scenario | Behavior | Error Returned |
|----------|----------|----------------|
| Wrong credentials | Browser receives 401/403 | No error (credentials sent successfully) |
| Network failure | Navigation fails | No error from handler |
| Context canceled | Handler returns early | Context error |
| CDP command fails | Handler returns early | CDP error |

Note that `HandleAuth` only ensures credentials are *sent*, not that authentication *succeeds*. Incorrect credentials result in the page receiving a 401 or 403 response, but the handler itself returns no error.

**Sources:** [hijack.go:428-454]()

---

## Testing Infrastructure

### Test Setup

The test at [hijack_test.go:350-384]() demonstrates the complete authentication flow:

```go
s.Mux.HandleFunc("/a", func(w http.ResponseWriter, r *http.Request) {
    u, p, ok := r.BasicAuth()
    if !ok {
        w.Header().Add("WWW-Authenticate", `Basic realm="web"`)
        w.WriteHeader(http.StatusUnauthorized)
        return
    }
    // Validate and respond
})

go g.browser.MustHandleAuth("a", "b")()
page := g.newPage(s.URL("/a"))
page.MustElementR("p", "ok")
```

### Error Injection Testing

The test includes error injection to verify error handling:

```go
wait := g.browser.HandleAuth("a", "b")
var page2 *rod.Page
wait2 := utils.All(func() {
    page2, _ = g.browser.Page(proto.TargetCreateTarget{URL: s.URL("/err")})
})
g.mc.stubErr(1, proto.FetchContinueRequest{})
g.Err(wait())
```

This verifies that:
- CDP command failures are properly returned
- Cleanup still occurs even on error
- The error is propagated to the caller

**Sources:** [hijack_test.go:375-383]()

---

## Relationship to Request Hijacking

Authentication handling is built on the same Fetch domain infrastructure as request hijacking (see [Request Hijacking](#5.1)), but serves a different purpose:

| Feature | Authentication Handling | Request Hijacking |
|---------|------------------------|-------------------|
| **Purpose** | Provide auth credentials | Modify requests/responses |
| **Activation** | `HandleAuth()` | `HijackRequests()` |
| **Scope** | Browser-wide auth challenges | Pattern-matched requests |
| **Events** | `FetchRequestPaused`, `FetchAuthRequired` | `FetchRequestPaused` |
| **Response** | `FetchContinueWithAuth` | `FetchFulfillRequest` or `FetchContinueRequest` |
| **Duration** | Single authentication sequence | Continuous until stopped |

Both systems cannot be fully active simultaneously because they both enable the Fetch domain. The authentication handler temporarily modifies the Fetch domain state and restores it after authentication completes.

**Sources:** [hijack.go:18-32](), [hijack.go:412-455]()

---

# Page: Event Handling

# Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)

</details>



## Purpose and Scope

Event handling in Rod enables monitoring and responding to browser events emitted through the Chrome DevTools Protocol (CDP). Events represent asynchronous notifications about browser state changes, page lifecycle transitions, network activity, user interactions, and more. This system allows automation code to wait for specific conditions, react to browser behavior, and coordinate complex workflows.

For information about waiting strategies based on page state rather than raw events, see [Wait Strategies](#9.3). For request interception which uses event handling internally, see [Request Hijacking](#5.1).

## Event System Architecture

The event system uses a publish-subscribe pattern where events flow from the CDP WebSocket connection through the browser instance, then filter to individual pages based on session identifiers.

**Event Flow and Message Routing**

```mermaid
graph TB
    subgraph "Chrome Browser Process"
        CDPServer["CDP WebSocket Server"]
    end
    
    subgraph "CDPClient Layer"
        WSConn["WebSocket Connection<br/>cdp.Client"]
        ClientEvent["client.Event()<br/>channel"]
    end
    
    subgraph "Browser Instance"
        BrowserInit["initEvents()<br/>browser.go:438-454"]
        BrowserEvent["browser.event<br/>goob.Observable"]
        BrowserEventChan["browser.Event()<br/>returns channel<br/>browser.go:413-436"]
        Message["Message struct<br/>SessionID, Method, data"]
    end
    
    subgraph "Page Instance"
        PageInit["initEvents()<br/>page.go:1039-1061"]
        PageEvent["page.event<br/>goob.Observable"]
        PageEventChan["page.Event()<br/>returns channel<br/>page.go:1012-1037"]
        SessionFilter["SessionID filter<br/>page.go:1054"]
    end
    
    subgraph "User Code"
        EachEvent["EachEvent()<br/>page.go:683-685"]
        WaitEvent["WaitEvent()<br/>page.go:688-691"]
        Callbacks["User callbacks"]
    end
    
    CDPServer -->|JSON-RPC events| WSConn
    WSConn --> ClientEvent
    ClientEvent --> BrowserInit
    BrowserInit -->|publishes| BrowserEvent
    BrowserEvent -->|wraps as Message| Message
    Message --> BrowserEventChan
    
    BrowserEventChan -->|subscribes| PageInit
    PageInit -->|filters by SessionID| SessionFilter
    SessionFilter -->|publishes| PageEvent
    PageEvent --> PageEventChan
    
    PageEventChan --> EachEvent
    PageEventChan --> WaitEvent
    EachEvent --> Callbacks
    WaitEvent --> Callbacks
```

Sources: [browser.go:438-454](), [page.go:1039-1061](), [page.go:1012-1037](), [browser.go:413-436]()

**Message Structure and Event Loading**

The `Message` type wraps CDP events with session routing information. Events use the `proto.Event` interface and are loaded dynamically based on their method name:

```mermaid
graph LR
    subgraph "Message Lifecycle"
        RawJSON["Raw CDP JSON<br/>{method, params, sessionId}"]
        MessageStruct["Message<br/>SessionID: TargetSessionID<br/>Method: string<br/>data: []byte"]
        LoadMethod["msg.Load(&event)<br/>Unmarshals data"]
        EventStruct["Concrete Event<br/>e.g., PageFrameNavigated"]
    end
    
    RawJSON --> MessageStruct
    MessageStruct --> LoadMethod
    LoadMethod --> EventStruct
    
    subgraph "Event Type Registry"
        ProtoRegistry["proto.GetType(method)<br/>Returns reflect.Type"]
        ConcreteType["Specific event type"]
    end
    
    LoadMethod --> ProtoRegistry
    ProtoRegistry --> ConcreteType
    ConcreteType --> EventStruct
```

Sources: [browser.go:446-451](), [browser.go:396-397]()

## Core Event Methods

Rod provides three primary methods for event handling, each with different use cases and semantics.

### EachEvent - Multi-Callback Event Loop

The `EachEvent` method registers multiple callback functions and runs an event loop until one callback returns `true`. It automatically enables required CDP domains and restores them after completion.

**Method Signature Pattern:**
```
func(e *proto.EventType) bool?
func(e *proto.EventType, sessionID proto.TargetSessionID) bool?
```

**Callback Resolution Logic**

```mermaid
stateDiagram-v2
    [*] --> RegisterCallbacks
    
    RegisterCallbacks --> EnableDomains: Parse callback types
    EnableDomains --> StartEventLoop: Subscribe to events
    
    StartEventLoop --> ReceiveMessage: Wait for message
    ReceiveMessage --> CheckSession: Filter by SessionID
    CheckSession --> CheckMethod: Match event type
    
    CheckMethod --> InvokeCallback: Method matches
    CheckMethod --> ReceiveMessage: No match
    
    InvokeCallback --> CheckReturn: Execute callback
    CheckReturn --> Cleanup: Return value is true
    CheckReturn --> ReceiveMessage: No return or false
    
    Cleanup --> RestoreDomains: Cancel context
    RestoreDomains --> [*]
    
    note right of EnableDomains
        Calls EnableDomain() for each
        event type's CDP domain
        e.g., Page.enable for PageFrameNavigated
    end note
    
    note right of CheckSession
        If sessionID == "" (browser-level)
        accept all sessions
        Otherwise filter by page SessionID
    end note
```

Sources: [browser.go:354-411](), [page.go:683-685]()

### WaitEvent - Single Event Wait

The `WaitEvent` method waits for exactly one occurrence of a specific event and loads its data into the provided event object. It's implemented as a specialized wrapper around `EachEvent`.

**Implementation Pattern:**

```mermaid
graph TB
    UserCode["user code:<br/>wait := page.WaitEvent(&e)"]
    WaitEventMethod["waitEvent()<br/>browser.go:329-350"]
    
    CreateCallback["Dynamically create callback:<br/>func(ee *EventType) bool {<br/>  *e = *ee<br/>  return true<br/>}"]
    
    EachEventCall["eachEvent(sessionID, callback)"]
    WaitFunction["Return wait function"]
    
    UserInvoke["User calls: wait()"]
    EventReceived["Event data loaded into e"]
    
    UserCode --> WaitEventMethod
    WaitEventMethod --> CreateCallback
    CreateCallback --> EachEventCall
    EachEventCall --> WaitFunction
    WaitFunction --> UserCode
    UserCode --> UserInvoke
    UserInvoke --> EventReceived
    
    note1["Uses reflection to create<br/>type-safe callback that<br/>copies event data"]
    CreateCallback -.-> note1
```

Sources: [browser.go:329-350](), [page.go:688-691]()

### Event Channel - Raw Event Stream

The `Event()` method returns a channel that streams all events for a given scope. It's useful for custom event processing logic or monitoring.

**Channel Lifecycle:**

```mermaid
sequenceDiagram
    participant UserCode
    participant EventMethod as "page.Event()"
    participant Observable as "page.event (goob.Observable)"
    participant Goroutine as "Background Goroutine"
    participant Channel as "Returned Channel"
    
    UserCode->>EventMethod: Call Event()
    EventMethod->>Observable: Subscribe(ctx)
    Observable-->>EventMethod: subscription channel
    EventMethod->>Goroutine: Launch goroutine
    EventMethod->>Channel: Create dst channel
    EventMethod-->>UserCode: Return dst channel
    
    loop Event Loop
        Observable->>Goroutine: Send message
        Goroutine->>Channel: Forward to dst
        Channel->>UserCode: Receive event
    end
    
    UserCode->>UserCode: Context canceled
    Goroutine->>Channel: Close dst
    Goroutine->>Goroutine: Exit
```

Sources: [page.go:1012-1037](), [browser.go:413-436]()

## Event Filtering and Session Isolation

Events are isolated between pages using CDP session identifiers. The browser publishes all events, but pages only receive events matching their `SessionID`.

**Session-Based Event Routing**

```mermaid
graph TB
    subgraph "Browser Event Stream"
        BrowserEvents["All CDP Events<br/>Mixed SessionIDs"]
    end
    
    subgraph "Page 1 (SessionID: ABC)"
        Page1Subscribe["page1.event.Subscribe()"]
        Page1Filter["Filter: msg.SessionID == 'ABC'<br/>page.go:1054"]
        Page1Events["Page 1 Events Only"]
    end
    
    subgraph "Page 2 (SessionID: XYZ)"
        Page2Subscribe["page2.event.Subscribe()"]
        Page2Filter["Filter: msg.SessionID == 'XYZ'<br/>page.go:1054"]
        Page2Events["Page 2 Events Only"]
    end
    
    subgraph "Browser-Level Listeners"
        BrowserSubscribe["browser.EachEvent()"]
        BrowserFilter["sessionID == ''<br/>Accepts all"]
        AllEvents["All Browser Events"]
    end
    
    BrowserEvents --> Page1Subscribe
    BrowserEvents --> Page2Subscribe
    BrowserEvents --> BrowserSubscribe
    
    Page1Subscribe --> Page1Filter
    Page1Filter -->|Match| Page1Events
    Page1Filter -->|No match| Page1Filter
    
    Page2Subscribe --> Page2Filter
    Page2Filter -->|Match| Page2Events
    Page2Filter -->|No match| Page2Filter
    
    BrowserSubscribe --> BrowserFilter
    BrowserFilter --> AllEvents
```

**Session Detachment Detection:**

The page event system automatically detects when a page is detached and cancels its session:

| Event Type | Condition | Action | Source |
|------------|-----------|--------|--------|
| `TargetDetachedFromTarget` | `detached.SessionID == p.SessionID` | Call `p.sessionCancel()` | [page.go:1048-1051]() |
| `TargetTargetDestroyed` | `destroyed.TargetID == p.TargetID` | Call `p.sessionCancel()` | [page.go:1048-1051]() |

Sources: [page.go:1039-1061](), [page.go:1048-1051](), [browser.go:390-410]()

## Domain Enabling and Event Availability

CDP domains must be enabled before their events will be emitted. Rod automatically enables domains when using `EachEvent` or `WaitEvent`, and provides manual control through `EnableDomain` and `DisableDomain`.

**Domain Management Pattern**

```mermaid
graph TB
    subgraph "Automatic Domain Enabling"
        EachEventCall["EachEvent() called<br/>with callbacks"]
        ParseTypes["Extract event types<br/>from callback signatures"]
        GetDomains["Extract domain names<br/>proto.ParseMethodName()"]
        CheckRegistry["proto.GetType(domain + '.enable')"]
        EnableCall["Call domain.enable<br/>e.g., proto.PageEnable{}"]
        StoreRestore["Store restore function"]
    end
    
    subgraph "Event Loop"
        WaitComplete["Event loop completes"]
        CallRestore["Execute all restore functions"]
        DisableDomains["Restore previous state<br/>or disable domain"]
    end
    
    EachEventCall --> ParseTypes
    ParseTypes --> GetDomains
    GetDomains --> CheckRegistry
    CheckRegistry -->|Has enable| EnableCall
    CheckRegistry -->|No enable| StoreRestore
    EnableCall --> StoreRestore
    StoreRestore --> WaitComplete
    WaitComplete --> CallRestore
    CallRestore --> DisableDomains
    
    note1["Example:<br/>PageFrameNavigated -> Page.enable<br/>NetworkRequestWillBeSent -> Network.enable"]
    GetDomains -.-> note1
```

**Manual Domain Control:**

| Method | Purpose | Returns | Source |
|--------|---------|---------|--------|
| `EnableDomain(req proto.Request)` | Enable a CDP domain | Cleanup function | [state.go:EnableDomain]() |
| `DisableDomain(req proto.Request)` | Disable a CDP domain | Cleanup function | [page.go:193-197]() |
| `LoadState(req proto.Request)` | Check if domain is enabled | Boolean | [page.go:187-191]() |

Sources: [browser.go:364-372](), [page.go:193-197]()

## Common Event Patterns

### Dialog Handling

Handle JavaScript dialogs (alert, confirm, prompt) by waiting for the dialog event and responding:

**Dialog Handling Flow:**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Page as "Page"
    participant Handler as "HandleDialog()"
    participant Browser as "Browser/CDP"
    
    User->>Page: page.HandleDialog()
    Page->>Page: EnableDomain(PageEnable)
    Page->>Handler: Create wait function
    Page-->>User: Return (wait, handle)
    
    User->>User: Trigger dialog action
    Note over User: e.g., element.MustClick()
    
    Browser->>Page: PageJavascriptDialogOpening event
    User->>Handler: Call wait()
    Handler-->>User: Return dialog details
    
    User->>Handler: Call handle(accept, text)
    Handler->>Browser: PageHandleJavaScriptDialog
    Handler->>Page: Call restore()
    Handler->>Page: DisableDomain(PageEnable)
```

Sources: [page.go:384-408](), [page_test.go:674-686]()

### Navigation Waiting

Wait for page lifecycle events during navigation:

**Lifecycle Event States:**

| Lifecycle Event Name | Meaning | Common Use |
|---------------------|---------|------------|
| `DOMContentLoaded` | DOM tree built, scripts may still load | Fast navigation |
| `networkIdle` | No network activity for 500ms | Most resources loaded |
| `networkAlmostIdle` | ≤2 connections for 500ms | Standard navigation (default) |
| `load` | window.onload fired | All resources loaded |

```mermaid
stateDiagram-v2
    [*] --> EnableLifecycle: WaitNavigation() called
    
    EnableLifecycle --> StartWaiting: PageSetLifecycleEventsEnabled{true}
    StartWaiting --> ListenEvents: EachEvent(PageLifecycleEvent)
    
    ListenEvents --> CheckName: Event received
    CheckName --> Match: e.Name == targetName
    CheckName --> ListenEvents: e.Name != targetName
    
    Match --> DisableLifecycle: Return from EachEvent
    DisableLifecycle --> [*]: PageSetLifecycleEventsEnabled{false}
    
    note right of EnableLifecycle
        page.go:693-707
        Default: NetworkAlmostIdle
    end note
```

Sources: [page.go:693-707](), [page_test.go:949-974]()

### Network Request Monitoring

Monitor network activity by listening to network events:

**Network Event Tracking:**

```mermaid
graph TB
    subgraph "Request Lifecycle Events"
        WillBeSent["NetworkRequestWillBeSent<br/>RequestID, URL, Type"]
        LoadingFinished["NetworkLoadingFinished<br/>RequestID"]
        LoadingFailed["NetworkLoadingFailed<br/>RequestID, ErrorText"]
        ResponseReceived["NetworkResponseReceived<br/>RequestID, Response"]
    end
    
    subgraph "WaitRequestIdle Implementation"
        EnableNetwork["EnableDomain(NetworkEnable)"]
        WaitList["waitList map[RequestID]URL"]
        IdleCounter["IdleCounter<br/>Duration threshold"]
        
        TrackStart["WillBeSent -> Add to waitList"]
        TrackEnd1["LoadingFinished -> Remove from waitList"]
        TrackEnd2["LoadingFailed -> Remove from waitList"]
    end
    
    WillBeSent --> TrackStart
    LoadingFinished --> TrackEnd1
    LoadingFailed --> TrackEnd2
    
    TrackStart --> WaitList
    TrackEnd1 --> WaitList
    TrackEnd2 --> WaitList
    
    WaitList --> IdleCounter
    IdleCounter -->|Empty for duration| Complete["Wait complete"]
```

Sources: [page.go:709-778](), [page_test.go:447-509]()

### Target/Page Creation

Wait for new pages created by user actions (e.g., `target="_blank"` links):

**WaitOpen Pattern:**

```mermaid
sequenceDiagram
    participant User
    participant Page
    participant Browser
    participant NewPage
    
    User->>Page: waitFn := page.WaitOpen()
    Page->>Browser: EachEvent(TargetTargetCreated)
    Page-->>User: Return wait function
    
    User->>Page: Trigger action (e.g., click link)
    Note over Page: Link has target="_blank"
    
    Browser->>Browser: TargetTargetCreated event
    Note over Browser: e.TargetInfo.OpenerID == page.TargetID
    
    User->>Page: newPage := waitFn()
    Page->>Browser: PageFromTarget(targetID)
    Browser-->>Page: New page instance
    Page-->>User: Return newPage
```

Sources: [page.go:651-666](), [page_test.go:405-418]()

## Event Types and Domains

CDP events are organized into domains. Each domain must be enabled to receive its events.

**Common Event Domains:**

| Domain | Enable Method | Common Events | Use Cases |
|--------|--------------|---------------|-----------|
| **Page** | `proto.PageEnable{}` | `PageFrameNavigated`<br/>`PageLoadEventFired`<br/>`PageJavascriptDialogOpening`<br/>`PageLifecycleEvent` | Navigation tracking<br/>Dialog handling<br/>Lifecycle monitoring |
| **Network** | `proto.NetworkEnable{}` | `NetworkRequestWillBeSent`<br/>`NetworkResponseReceived`<br/>`NetworkLoadingFinished`<br/>`NetworkLoadingFailed` | Request monitoring<br/>Response inspection<br/>Network idle detection |
| **Target** | `proto.TargetSetDiscoverTargets{Discover: true}` | `TargetTargetCreated`<br/>`TargetTargetDestroyed`<br/>`TargetDetachedFromTarget`<br/>`TargetAttachedToTarget` | Page creation<br/>Session management<br/>Target lifecycle |
| **Runtime** | `proto.RuntimeEnable{}` | `RuntimeConsoleAPICalled`<br/>`RuntimeExceptionThrown`<br/>`RuntimeExecutionContextCreated` | Console logging<br/>Error tracking<br/>Context management |
| **DOM** | `proto.DOMEnable{}` | `DOMDocumentUpdated`<br/>`DOMAttributeModified`<br/>`DOMChildNodeInserted` | DOM monitoring<br/>Mutation tracking |

**Event Filtering in WaitRequestIdle:**

```mermaid
graph LR
    subgraph "NetworkRequestWillBeSent Event"
        Event["NetworkRequestWillBeSent"]
        CheckType["Check e.Type"]
        CheckURL["Match URL regex"]
        AddToWait["Add to waitList"]
    end
    
    subgraph "Excluded Resource Types"
        WebSocket["WebSocket"]
        EventSource["EventSource"]
        Media["Media"]
        Image["Image"]
        Font["Font"]
    end
    
    subgraph "URL Filtering"
        IncludeRegex["includes patterns"]
        ExcludeRegex["excludes patterns"]
        Match["genRegMatcher()"]
    end
    
    Event --> CheckType
    CheckType -->|In excludeTypes| Skip["Skip event"]
    CheckType -->|Not excluded| CheckURL
    
    CheckURL --> IncludeRegex
    IncludeRegex --> ExcludeRegex
    ExcludeRegex --> Match
    Match -->|Matches| AddToWait
    Match -->|No match| Skip
    
    WebSocket -.-> CheckType
    EventSource -.-> CheckType
    Media -.-> CheckType
    Image -.-> CheckType
    Font -.-> CheckType
```

Sources: [page.go:709-778](), [page.go:720-727]()

## Advanced Event Handling

### Context Cancellation and Cleanup

All event methods respect context cancellation and perform cleanup:

**Cleanup Mechanisms:**

| Scenario | Trigger | Cleanup Action | Source |
|----------|---------|----------------|--------|
| EachEvent completes | Callback returns true | Restore domains, cancel context | [browser.go:382-387]() |
| Context canceled | ctx.Done() | Close channels, stop goroutines | [page.go:1020-1022]() |
| Page closed | sessionCancel() called | Stop event publishing | [page.go:1050]() |
| Event channel closed | Observable closed | Close destination channel | [page.go:1024-1025]() |

### Event Loop Cancellation

```mermaid
graph TB
    subgraph "Normal Completion"
        Callback["Callback returns true"]
        RestoreDomains1["Restore domains"]
        CancelContext1["Cancel context"]
        CloseChannel1["Close channels"]
    end
    
    subgraph "Context Cancellation"
        ContextDone["ctx.Done() fires"]
        CloseChannel2["Close channels"]
        ExitGoroutine["Exit goroutines"]
    end
    
    subgraph "Page Closure"
        PageClose["page.Close() called"]
        SessionCancel["sessionCancel() fires"]
        StopPublish["Stop event publishing"]
        CloseSubscribers["Close all subscribers"]
    end
    
    Callback --> RestoreDomains1
    RestoreDomains1 --> CancelContext1
    CancelContext1 --> CloseChannel1
    
    ContextDone --> CloseChannel2
    CloseChannel2 --> ExitGoroutine
    
    PageClose --> SessionCancel
    SessionCancel --> StopPublish
    StopPublish --> CloseSubscribers
```

Sources: [browser.go:382-387](), [page.go:1020-1022](), [page.go:1048-1051]()

### Session Isolation Testing

The test suite verifies that events are properly isolated between pages:

**Test: Page Event Session Isolation**

The test at [page_test.go:606-618]() verifies that when two pages are active, events from one page don't leak to event handlers registered on another page. The test:

1. Creates two separate pages with different session IDs
2. Enables network domain on both
3. Registers an event handler on the original page that should NOT fire
4. Triggers network activity on the new page
5. Verifies the handler on the wrong page never executes

Sources: [page_test.go:606-618]()

### Event Parsing Optimization

The `WaitEvent` implementation parses events only once when multiple handlers wait for the same event:

```mermaid
sequenceDiagram
    participant Test as "Test Code"
    participant Page
    participant Parser1 as "WaitEvent 1"
    participant Parser2 as "WaitEvent 2"
    participant Browser
    
    Test->>Page: nav1 := page.WaitEvent(&e1)
    Test->>Page: nav2 := page.WaitEvent(&e2)
    Page->>Parser1: Setup callback 1
    Page->>Parser2: Setup callback 2
    
    Test->>Page: page.Navigate()
    Browser->>Page: PageFrameNavigated (raw)
    
    Page->>Parser1: Parse event once
    Parser1->>Parser1: Load into e1
    Page->>Parser2: Parse event once
    Parser2->>Parser2: Load into e2
    
    Test->>Parser1: nav1()
    Test->>Parser2: nav2()
    
    Note over Parser1,Parser2: Both receive same event<br/>without double parsing
```

Sources: [page_test.go:628-636]()

### Trace Integration

Event handling integrates with Rod's tracing system to log event activity:

**Traced Operations:**

| Operation | Trace Type | Log Details | Source |
|-----------|-----------|-------------|--------|
| WaitEvent | `TraceTypeWait` | Event name being waited for | [page.go:689]() |
| WaitRequestIdle | `TraceTypeWaitRequests` | List of pending request URLs | [page_test.go:478-488]() |
| WaitOpen | `TraceTypeWait` | "wait open" message | [page.go:662]() |
| WaitNavigation | `TraceTypeWait` | Lifecycle event name | [page.go:703]() |

Sources: [page.go:689](), [page.go:662](), [page.go:703](), [page_test.go:478-488]()

---

# Page: Browser Management

# Browser Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [cspell.json](cspell.json)
- [lib/launcher/browser.go](lib/launcher/browser.go)
- [lib/launcher/launcher.go](lib/launcher/launcher.go)
- [lib/launcher/launcher_test.go](lib/launcher/launcher_test.go)
- [lib/launcher/private_test.go](lib/launcher/private_test.go)
- [lib/launcher/url_parser.go](lib/launcher/url_parser.go)
- [lib/launcher/utils.go](lib/launcher/utils.go)

</details>



Browser Management in Rod encompasses the complete lifecycle of browser processes, from binary acquisition through process launch, connection establishment, and cleanup. This page provides an overview of the browser management system and how its components work together.

For detailed information on specific aspects:
- For binary downloads and process launching, see [Launching Browsers](#7.1)
- For configuration options and runtime settings, see [Browser Configuration](#7.2)
- For browser-level operations after connection, see [Browser Object](#3.1)

## Overview

Rod's browser management system separates concerns across three primary types:

| Type | Location | Purpose |
|------|----------|---------|
| `launcher.Browser` | [lib/launcher/browser.go]() | Downloads and validates browser binaries |
| `launcher.Launcher` | [lib/launcher/launcher.go]() | Configures and launches browser processes |
| `rod.Browser` | [browser.go]() | Controls connected browser via CDP |

This separation allows Rod to:
- Download browser binaries from multiple hosts with automatic fallback
- Launch browsers with extensive configuration options
- Reconnect to existing browser instances
- Support both local and remote browser automation

Sources: [lib/launcher/launcher.go:1-567](), [lib/launcher/browser.go:1-281](), [browser.go:1-544]()

## Browser Lifecycle

**Browser Lifecycle State Machine**

```mermaid
stateDiagram-v2
    [*] --> BinaryCheck: "launcher.Browser.Get()"
    
    BinaryCheck --> BinaryValid: "Binary exists & valid"
    BinaryCheck --> Download: "Binary missing/invalid"
    
    Download --> RaceHosts: "Race HostGoogle, HostNPM, HostPlaywright"
    RaceHosts --> ValidateBinary: "Download complete"
    ValidateBinary --> BinaryValid: "Validation passed"
    
    BinaryValid --> ConfigureLauncher: "launcher.New()"
    ConfigureLauncher --> LaunchProcess: "Launcher.Launch()"
    
    LaunchProcess --> ParseURL: "exec.Command(bin, args...)"
    ParseURL --> URLExtracted: "URLParser extracts ws://host:port/..."
    URLExtracted --> Connect: "rod.Browser.Connect()"
    
    Connect --> CDPHandshake: "cdp.StartWithURL()"
    CDPHandshake --> InitEvents: "Browser.initEvents()"
    InitEvents --> EnableDiscovery: "TargetSetDiscoverTargets"
    EnableDiscovery --> BrowserReady: "Browser operational"
    
    BrowserReady --> InUse: "Create pages, interact"
    InUse --> InUse: "Automation operations"
    
    InUse --> Cleanup: "Browser.Close()"
    Cleanup --> KillProcess: "Launcher.Kill()"
    KillProcess --> RemoveData: "Launcher.Cleanup()"
    RemoveData --> [*]
    
    BinaryValid --> ReconnectAttempt: "Port already open"
    ReconnectAttempt --> Connect: "ResolveURL succeeds"
```

Sources: [lib/launcher/launcher.go:420-479](), [lib/launcher/browser.go:153-166](), [browser.go:148-175]()

## Key Components

**Browser Management Component Architecture**

```mermaid
graph TB
    User["User Code"]
    
    subgraph "Binary Management"
        BrowserType["launcher.Browser"]
        BrowserGet["Browser.Get()"]
        BrowserDownload["Browser.Download()"]
        BrowserValidate["Browser.Validate()"]
        Hosts["Hosts: HostGoogle, HostNPM, HostPlaywright"]
        LockPort["LockPort: 2968"]
    end
    
    subgraph "Process Launch"
        LauncherType["launcher.Launcher"]
        LauncherNew["New() / NewUserMode() / NewAppMode()"]
        Flags["Flags map[Flag][]string"]
        FormatArgs["FormatArgs()"]
        Launch["Launch()"]
        URLParser["URLParser"]
        Kill["Kill()"]
        Cleanup["Cleanup()"]
    end
    
    subgraph "Browser Control"
        RodBrowser["rod.Browser"]
        ControlURL["ControlURL"]
        Client["CDPClient"]
        Connect["Connect()"]
        Page["Page()"]
        Close["Close()"]
    end
    
    subgraph "Process Execution"
        ExecCommand["exec.Command"]
        LeaklessLauncher["leakless.Launcher"]
        StdoutStderr["stdout/stderr pipes"]
    end
    
    User --> LauncherNew
    LauncherNew --> Flags
    Flags --> FormatArgs
    FormatArgs --> Launch
    
    Launch --> BrowserGet
    BrowserGet --> BrowserValidate
    BrowserValidate --> BrowserDownload
    BrowserDownload --> Hosts
    BrowserGet --> LockPort
    
    Launch --> ExecCommand
    Launch --> LeaklessLauncher
    ExecCommand --> StdoutStderr
    StdoutStderr --> URLParser
    URLParser --> RodBrowser
    
    User --> RodBrowser
    RodBrowser --> ControlURL
    ControlURL --> Connect
    Connect --> Client
    RodBrowser --> Page
    RodBrowser --> Close
    
    Close --> Kill
    Kill --> Cleanup
```

Sources: [lib/launcher/launcher.go:26-44](), [lib/launcher/browser.go:76-98](), [browser.go:32-63]()

### launcher.Browser

The `launcher.Browser` type manages browser binary acquisition and validation. It handles:

- **Binary Download**: Racing multiple hosts to find the fastest download source
- **Revision Management**: Supporting specific Chromium revision numbers
- **Path Resolution**: Computing platform-specific binary paths
- **Validation**: Verifying downloaded binaries are functional

Key methods:
- `Get()`: Smart helper that downloads if needed, validates, and returns path
- `Download()`: Races hosts using `fetchup` library to download from fastest source
- `Validate()`: Executes `--headless --dump-dom about:blank` to verify binary works
- `BinPath()`: Returns platform-specific path to executable

Default download hosts (in race order):
1. `HostGoogle`: `https://storage.googleapis.com/chromium-browser-snapshots`
2. `HostNPM`: `https://registry.npmmirror.com/-/binary/chromium-browser-snapshots`
3. `HostPlaywright`: `https://playwright.azureedge.net/builds/chromium`

Sources: [lib/launcher/browser.go:76-200](), [lib/launcher/browser.go:36-66]()

### launcher.Launcher

The `launcher.Launcher` type configures and launches browser processes. It provides:

- **Flag Management**: Fluent API for setting Chrome command-line flags
- **Preset Modes**: `New()`, `NewUserMode()`, `NewAppMode()` for common configurations
- **Process Control**: Launching, monitoring, and killing browser processes
- **URL Extraction**: Parsing WebSocket debug URL from browser output

Key methods:
- `Set()`, `Get()`, `Has()`, `Delete()`, `Append()`: Flag manipulation
- `Headless()`, `NoSandbox()`, `Proxy()`, `UserDataDir()`: Common configurations
- `Launch()`: Starts browser process and returns WebSocket URL
- `Kill()`: Terminates browser process
- `Cleanup()`: Waits for exit and removes user data directory

Default flags include:
- `--headless`: Enabled by default (unless `defaults.Show = true`)
- `--remote-debugging-port=0`: Random port by default
- `--user-data-dir`: Temp directory (auto-generated)
- Performance flags: Disables background networking, IPC flooding protection, etc.
- `--leakless`: Enabled by default for process cleanup

Sources: [lib/launcher/launcher.go:26-122](), [lib/launcher/launcher.go:167-366](), [lib/launcher/launcher.go:420-479]()

### rod.Browser

The `rod.Browser` type represents a connected browser instance and provides:

- **Connection Management**: Establishing and maintaining CDP WebSocket connection
- **Page Creation**: Creating new tabs/windows
- **Browser-Wide Operations**: Cookies, downloads, incognito contexts
- **Event Handling**: Subscribing to browser-level CDP events

Connection methods:
- `ControlURL()`: Sets WebSocket URL for existing browser
- `Client()`: Sets custom CDP client
- `Connect()`: Establishes connection (auto-launches if no URL/client set)
- `Close()`: Closes browser or browser context

Sources: [browser.go:32-183]()

## Configuration Presets

Rod provides three launcher presets for common scenarios:

**Launcher Preset Comparison**

| Preset | Function | Use Case | Key Flags |
|--------|----------|----------|-----------|
| Default | `launcher.New()` | Automated testing, scraping | `--headless`, `--leakless`, random port, temp user-data-dir |
| User Mode | `launcher.NewUserMode()` | Personal browser automation | Uses system Chrome, port 37712, no user-data-dir changes |
| App Mode | `launcher.NewAppMode(url)` | Standalone app experience | `--app=<url>`, no automation markers, visible UI |

Sources: [lib/launcher/launcher.go:46-156]()

## Connection Strategies

Rod supports multiple strategies for connecting to browsers:

### Strategy 1: Auto-Launch

Most common for automation:

```
rod.New().MustConnect()
```

This internally:
1. Calls `launcher.New().Launch()` if no URL set
2. Downloads browser via `launcher.Browser.Get()` if needed
3. Launches process with default flags
4. Extracts WebSocket URL from stdout
5. Connects via `cdp.StartWithURL()`

Sources: [browser.go:148-175]()

### Strategy 2: Control URL

Connect to existing browser:

```
rod.New().ControlURL("ws://127.0.0.1:9222/devtools/browser/...").MustConnect()
```

This skips the launcher entirely and connects directly. Useful for:
- Remote browsers
- Manually launched browsers
- Browser services (e.g., docker containers)

Sources: [browser.go:97-101]()

### Strategy 3: Custom Client

For advanced scenarios:

```
rod.New().Client(customCDPClient).MustConnect()
```

Allows full control over the CDP communication layer.

Sources: [browser.go:127-131]()

### Strategy 4: Port Reconnection

When using fixed port with leakless disabled:

```
launcher.New().Leakless(false).RemoteDebuggingPort(9222).MustLaunch()
```

If port 9222 is already open, `ResolveURL()` attempts to reconnect instead of launching.

Sources: [lib/launcher/launcher.go:443-447](), [lib/launcher/url_parser.go:98-139]()

## URL Extraction

The `URLParser` extracts the WebSocket debug URL from browser stdout using regex:

**URLParser Extraction Flow**

```mermaid
sequenceDiagram
    participant Launcher
    participant Process as "Browser Process"
    participant URLParser
    participant StdoutPipe as "cmd.Stdout"
    
    Launcher->>Process: "exec.Command(bin, args...)"
    Launcher->>URLParser: "Create URLParser"
    Launcher->>StdoutPipe: "cmd.Stdout = URLParser"
    
    Process->>StdoutPipe: "Write: DevTools listening on ws://127.0.0.1:9222/devtools/browser/abc123"
    StdoutPipe->>URLParser: "Write([]byte)"
    
    URLParser->>URLParser: "Buffer += string"
    URLParser->>URLParser: "regWS.FindString(Buffer)"
    URLParser->>URLParser: "Match: ws://127.0.0.1:9222/"
    
    URLParser->>URLParser: "url.Parse(match)"
    URLParser->>Launcher: "Send on URL channel: http://127.0.0.1:9222"
    
    Launcher->>Launcher: "ResolveURL(received URL)"
    Launcher->>Launcher: "HTTP GET /json/version"
    Launcher->>Launcher: "Extract webSocketDebuggerUrl"
    Launcher-->>Launcher: "Return: ws://127.0.0.1:9222/devtools/browser/abc123"
```

The regex pattern is `ws://.+/` which matches WebSocket URLs in browser output.

Sources: [lib/launcher/url_parser.go:19-84](), [lib/launcher/launcher.go:506-516]()

## Process Management

### Leakless Mode

By default, Rod uses the `leakless` library to ensure browser processes are killed when the parent Go process exits:

```
launcher.New().Leakless(true) // default
```

Leakless wraps the browser process and monitors the parent. If the parent dies unexpectedly, the browser is forcefully terminated. This prevents orphaned browser processes during crashes or SIGKILL.

On platforms without leakless support, Rod falls back to standard `exec.Command`.

Sources: [lib/launcher/launcher.go:434-461]()

### Process Termination

The `Kill()` method terminates browser processes:

1. Sleeps 1 second to allow child processes to initialize
2. Calls `killGroup(PID)` to kill process group (platform-specific)
3. Calls `p.Kill()` on the process handle

The `Cleanup()` method additionally:
1. Waits for the `exit` channel (process exit)
2. Removes the user data directory

Sources: [lib/launcher/launcher.go:543-566]()

### User Data Directory

The user data directory stores browser state (cookies, cache, preferences):

- **Default**: `os.TempDir()/rod/user-data/<random>` - cleaned by OS after reboot
- **Custom**: Set via `UserDataDir(path)` for session persistence
- **Empty**: Uses OS home directory (system default)

Preferences can be set via:
```
Launcher.Preferences(`{"plugins":{"always_open_pdf_externally": true}}`)
```

Or the convenience method:
```
Launcher.AlwaysOpenPDFExternally()
```

Sources: [lib/launcher/launcher.go:23-24](), [lib/launcher/launcher.go:257-268](), [lib/launcher/launcher.go:304-326]()

## Browser Binary Management

### Revision System

Rod tracks Chromium via revision numbers:

- `RevisionDefault`: Current tested/recommended revision
- `RevisionPlaywright`: Special revision for ARM64 Linux

Custom revisions can be specified:
```
launcher.New().Revision(123456)
```

Sources: [lib/launcher/browser.go:84-85](), [lib/launcher/launcher.go:218-222]()

### Download Location

Binaries download to:
- **Unix**: `$HOME/.cache/rod/browser/chromium-<revision>/`
- **Windows**: `%APPDATA%\rod\browser\chromium-<revision>\`

The `BinPath()` method returns the platform-specific executable path:
- **macOS**: `Chromium.app/Contents/MacOS/Chromium`
- **Linux**: `chrome`
- **Windows**: `chrome.exe`

Sources: [lib/launcher/browser.go:69-126]()

### Binary Lookup

The `LookPath()` function searches common locations for installed browsers:

**macOS**:
- `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`
- `/Applications/Chromium.app/Contents/MacOS/Chromium`
- `/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge`

**Linux**:
- `/usr/bin/google-chrome`
- `/usr/bin/chromium`
- `/snap/bin/chromium`
- `/data/data/com.termux/files/usr/bin/chromium-browser` (Termux)

**Windows**:
- `%ProgramFiles%\Google\Chrome\Application\chrome.exe`
- `%LocalAppData%\Google\Chrome\Application\chrome.exe`

Sources: [lib/launcher/browser.go:202-251]()

## Command Line Arguments

The launcher manages Chrome command-line flags through a map structure:

```
Launcher.Flags map[flags.Flag][]string
```

**Key Flag Methods**

| Method | Purpose | Example |
|--------|---------|---------|
| `Set(name, values...)` | Set flag with values | `Set("proxy-server", "host:port")` |
| `Get(name)` | Get first value | `Get("remote-debugging-port")` |
| `Has(name)` | Check existence | `Has("headless")` |
| `Delete(name)` | Remove flag | `Delete("headless")` |
| `Append(name, values...)` | Add values | `Append("disable-features", "TranslateUI")` |

The `FormatArgs()` method converts the flags map to CLI arguments:
- Boolean flags: `--headless`
- Value flags: `--proxy-server=host:port`
- Multi-value flags: `--disable-features=feature1,feature2`

Special handling:
- `flags.UserDataDir`: Converted to absolute path (Chrome bug workaround)
- Flags starting with `rod-`: Excluded from CLI args (internal use)
- `flags.Arguments`: Appended as-is without `--` prefix

Sources: [lib/launcher/launcher.go:167-397]()

## Error Handling

Common error scenarios:

| Error | Cause | Solution |
|-------|-------|----------|
| `ErrAlreadyLaunched` | `Launch()` called twice | Create new Launcher instance |
| Binary not found | No browser installed | Auto-downloads via `Browser.Get()` |
| Port in use | Previous browser still running | Use `Leakless(true)` or different port |
| Missing shared libraries | Linux dependency issue | Install dependencies (treated as valid by validator) |
| Invalid debug URL | Browser crashed during startup | Check browser logs via `Logger()` |

The `URLParser.Err()` method provides detailed error context from browser stdout/stderr.

Sources: [lib/launcher/url_parser.go:72-84](), [lib/launcher/browser.go:177-200]()

## Environment Variables

Rod respects several environment variables for quick configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `rod` | Control URL | Empty (auto-launch) |
| `show` | Show browser UI | `false` (headless) |
| `devtools` | Auto-open devtools | `false` |
| `slow` | Slow motion delay | `0` |
| `monitor` | Monitor server URL | Empty |
| `trace` | Visual tracing | `false` |
| `proxy` | Proxy server | Empty |

These are accessed via the `defaults` package and can be overridden programmatically.

Sources: [browser.go:69-82]()

## Integration Example

**Complete Browser Management Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Launcher as "launcher.Launcher"
    participant BrowserMgr as "launcher.Browser"
    participant Process as "Browser Process"
    participant RodBrowser as "rod.Browser"
    participant CDP as "CDP Client"
    
    App->>RodBrowser: "rod.New().MustConnect()"
    RodBrowser->>Launcher: "launcher.New().Launch()"
    
    Launcher->>BrowserMgr: "Browser.Get()"
    BrowserMgr->>BrowserMgr: "Validate() fails"
    BrowserMgr->>BrowserMgr: "Download() from HostGoogle"
    BrowserMgr-->>Launcher: "Return: /path/to/chrome"
    
    Launcher->>Launcher: "FormatArgs()"
    Launcher->>Process: "exec.Command(bin, args)"
    Process->>Process: "Start browser"
    
    Process-->>Launcher: "stdout: DevTools listening on ws://..."
    Launcher->>Launcher: "URLParser extracts URL"
    Launcher->>Launcher: "ResolveURL(port) -> full URL"
    Launcher-->>RodBrowser: "Return: ws://127.0.0.1:9222/devtools/browser/xyz"
    
    RodBrowser->>CDP: "cdp.StartWithURL(url)"
    CDP->>CDP: "WebSocket handshake"
    CDP-->>RodBrowser: "Connected"
    
    RodBrowser->>RodBrowser: "initEvents()"
    RodBrowser->>CDP: "TargetSetDiscoverTargets"
    CDP-->>RodBrowser: "Discovery enabled"
    
    RodBrowser-->>App: "Browser ready"
    
    App->>RodBrowser: "Do automation..."
    
    App->>RodBrowser: "Close()"
    RodBrowser->>CDP: "BrowserClose"
    CDP->>Process: "Shutdown signal"
    Process->>Process: "Exit"
    
    RodBrowser->>Launcher: "Kill()"
    Launcher->>Process: "SIGKILL (if needed)"
    Launcher->>Launcher: "Cleanup() removes user-data-dir"
```

Sources: [browser.go:148-175](), [lib/launcher/launcher.go:420-479]()

---

# Page: Launching Browsers

# Launching Browsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cspell.json](cspell.json)
- [lib/launcher/browser.go](lib/launcher/browser.go)
- [lib/launcher/launcher.go](lib/launcher/launcher.go)
- [lib/launcher/launcher_test.go](lib/launcher/launcher_test.go)
- [lib/launcher/private_test.go](lib/launcher/private_test.go)
- [lib/launcher/revision.go](lib/launcher/revision.go)
- [lib/launcher/url_parser.go](lib/launcher/url_parser.go)
- [lib/launcher/utils.go](lib/launcher/utils.go)
- [lib/proto/audits.go](lib/proto/audits.go)
- [lib/proto/page.go](lib/proto/page.go)

</details>



## Purpose and Scope

This page documents the launcher system responsible for downloading, configuring, launching, and connecting to browser processes. The launcher handles browser binary management, command-line flag configuration, and WebSocket debug URL extraction.

For browser-wide configuration after launch, see [Browser Configuration](#7.2). For the CDP communication layer that uses the launcher's output, see [CDP Client Layer](#8.1).

---

## System Architecture

```mermaid
graph TB
    UserCode["User Code"]
    
    subgraph "Launcher Initialization"
        New["launcher.New()"]
        Config["Configuration Methods<br/>Set(), Headless(), Bin()"]
        Flags["map[flags.Flag][]string"]
    end
    
    subgraph "Browser Binary Management"
        Browser["Browser struct"]
        Validate["Validate()"]
        Download["Download()"]
        Hosts["[]Host functions<br/>HostGoogle, HostNPM, HostPlaywright"]
        BinPath["BinPath()"]
    end
    
    subgraph "Launch Process"
        Launch["Launch()"]
        FormatArgs["FormatArgs()"]
        ExecCmd["exec.Command"]
        Leakless["leakless.Launcher"]
        URLParser["URLParser"]
    end
    
    subgraph "URL Extraction"
        ParserWrite["URLParser.Write()"]
        RegexMatch["regWS.FindString()"]
        URLChan["URL channel"]
        ResolveURL["ResolveURL()"]
    end
    
    subgraph "Browser Process"
        ChromeProc["Chrome/Chromium Process"]
        Stdout["stdout/stderr"]
        WSEndpoint["WebSocket Debug Endpoint<br/>ws://host:port/devtools/browser/id"]
    end
    
    UserCode --> New
    New --> Config
    Config --> Flags
    
    UserCode --> Launch
    Launch --> FormatArgs
    Launch --> Browser
    
    Browser --> Validate
    Validate --> BinPath
    Validate -.invalid.-> Download
    Download --> Hosts
    Hosts --> BinPath
    
    FormatArgs --> Flags
    FormatArgs --> ExecCmd
    FormatArgs -.leakless enabled.-> Leakless
    
    ExecCmd --> ChromeProc
    Leakless --> ChromeProc
    
    ChromeProc --> Stdout
    Stdout --> ParserWrite
    ParserWrite --> RegexMatch
    RegexMatch --> URLChan
    URLChan --> ResolveURL
    
    ResolveURL --> WSEndpoint
    
    style Launch fill:#e1f5ff
    style Browser fill:#ffe1e1
    style URLParser fill:#e1ffe1
```

**Architecture Overview: Launcher System Flow**

The launcher follows a three-phase lifecycle: (1) configuration through method chaining, (2) browser binary acquisition and process launch, and (3) WebSocket URL extraction from browser output.

Sources: [lib/launcher/launcher.go:1-567](), [lib/launcher/browser.go:1-281](), [lib/launcher/url_parser.go:1-140]()

---

## The Launcher Object

### Core Structure

The `Launcher` struct manages browser process lifecycle and configuration:

| Field | Type | Purpose |
|-------|------|---------|
| `Flags` | `map[flags.Flag][]string` | Command-line arguments for browser |
| `ctx` | `context.Context` | Cancellation context |
| `browser` | `*Browser` | Binary management |
| `parser` | `*URLParser` | URL extraction from stdout |
| `pid` | `int` | Browser process PID |
| `exit` | `chan struct{}` | Process termination signal |
| `isLaunched` | `int32` | Atomic flag preventing multiple launches |

Sources: [lib/launcher/launcher.go:26-44]()

### Default Configuration

The `New()` function creates a launcher with opinionated defaults:

```mermaid
graph LR
    New["launcher.New()"]
    
    subgraph "Default Flags"
        Headless["--headless"]
        Leakless["rod-leakless"]
        UserDataDir["--user-data-dir<br/>/tmp/rod/user-data-*"]
        Port["--remote-debugging-port=0<br/>random port"]
        NoFirstRun["--no-first-run"]
        DisableFeatures["--disable-features=<br/>site-per-process,TranslateUI"]
        Automation["--enable-automation"]
    end
    
    subgraph "Conditional Flags"
        NoSandbox["--no-sandbox<br/>if in container"]
        Devtools["--auto-open-devtools-for-tabs<br/>if defaults.Devtools"]
        Proxy["--proxy-server<br/>if defaults.Proxy set"]
    end
    
    New --> Headless
    New --> Leakless
    New --> UserDataDir
    New --> Port
    New --> NoFirstRun
    New --> DisableFeatures
    New --> Automation
    
    New -.conditional.-> NoSandbox
    New -.conditional.-> Devtools
    New -.conditional.-> Proxy
```

**Default Launcher Configuration**

Key defaults include headless mode, leakless process management (force-kills browser on Go process exit), a temporary user data directory, and numerous Chrome flags to disable background features and enable automation.

Sources: [lib/launcher/launcher.go:52-122]()

### Configuration Methods

The launcher uses a fluent API for configuration:

| Method | Flag Set | Description |
|--------|----------|-------------|
| `Bin(path)` | `--rod-bin` | Browser executable path |
| `Headless(bool)` | `--headless` | Toggle headless mode |
| `HeadlessNew(bool)` | `--headless=new` | Use new headless mode |
| `NoSandbox(bool)` | `--no-sandbox` | Disable Chrome sandbox |
| `Leakless(bool)` | `rod-leakless` | Force-kill on exit |
| `UserDataDir(dir)` | `--user-data-dir` | Profile directory |
| `ProfileDir(dir)` | `--profile-directory` | Profile name within user data dir |
| `RemoteDebuggingPort(int)` | `--remote-debugging-port` | Debug port (0 = random) |
| `Proxy(host)` | `--proxy-server` | Proxy server |
| `WindowSize(x, y)` | `--window-size` | Window dimensions |
| `Env([]string)` | `rod-env` | Environment variables |
| `WorkingDir(path)` | `rod-working-dir` | Working directory |

Sources: [lib/launcher/launcher.go:214-361]()

### Flags System

Flags use a custom type system:

```mermaid
graph LR
    FlagType["flags.Flag type"]
    
    subgraph "Rod-Specific Flags"
        Bin["flags.Bin<br/>'rod-bin'"]
        Leakless["flags.Leakless<br/>'rod-leakless'"]
        Env["flags.Env<br/>'rod-env'"]
        WorkingDir["flags.WorkingDir<br/>'rod-working-dir'"]
    end
    
    subgraph "Chrome Flags"
        Headless["flags.Headless<br/>'headless'"]
        UserDataDir["flags.UserDataDir<br/>'user-data-dir'"]
        Port["flags.RemoteDebuggingPort<br/>'remote-debugging-port'"]
        NoSandbox["flags.NoSandbox<br/>'no-sandbox'"]
    end
    
    FlagType --> Bin
    FlagType --> Leakless
    FlagType --> Env
    FlagType --> WorkingDir
    
    FlagType --> Headless
    FlagType --> UserDataDir
    FlagType --> Port
    FlagType --> NoSandbox
    
    FormatArgs["FormatArgs()"] --> SkipsRod["Skips 'rod-' prefixed flags"]
    FormatArgs --> ChromeArgs["--flag=value1,value2"]
```

**Flags Type System and Formatting**

Rod-prefixed flags control launcher behavior, while standard flags are passed to Chrome. The `FormatArgs()` method converts the flag map to command-line arguments, skipping Rod-specific flags and joining multiple values with commas.

Sources: [lib/launcher/launcher.go:167-211](), [lib/launcher/launcher.go:369-397](), [lib/launcher/flags/]()

---

## Browser Binary Management

### The Browser Object

```mermaid
graph TB
    Browser["Browser struct"]
    
    subgraph "Configuration"
        Context["Context"]
        Hosts["[]Host<br/>Download sources"]
        Revision["Revision int<br/>Default: 1321438"]
        RootDir["RootDir<br/>~/.cache/rod/browser"]
        Logger["Logger"]
        LockPort["LockPort: 2968"]
    end
    
    subgraph "Operations"
        Get["Get()"]
        Download["Download()"]
        Validate["Validate()"]
        Dir["Dir()"]
        BinPath["BinPath()"]
    end
    
    subgraph "Download Hosts"
        HostGoogle["HostGoogle()<br/>storage.googleapis.com"]
        HostNPM["HostNPM()<br/>registry.npmmirror.com"]
        HostPlaywright["HostPlaywright()<br/>playwright.azureedge.net"]
    end
    
    Browser --> Context
    Browser --> Hosts
    Browser --> Revision
    Browser --> RootDir
    Browser --> Logger
    Browser --> LockPort
    
    Browser --> Get
    Browser --> Download
    Browser --> Validate
    Browser --> Dir
    Browser --> BinPath
    
    Hosts --> HostGoogle
    Hosts --> HostNPM
    Hosts --> HostPlaywright
    
    Get --> Validate
    Validate -.invalid.-> Download
    Download --> Hosts
    
    Dir --> BinPath
```

**Browser Binary Management Structure**

The `Browser` struct handles downloading and validating Chromium binaries. It supports multiple download hosts and uses port-based locking to prevent concurrent downloads.

Sources: [lib/launcher/browser.go:76-110]()

### Download Process

The download system uses parallel racing for reliability:

```mermaid
sequenceDiagram
    participant U as User Code
    participant B as Browser
    participant L as leakless.LockPort
    participant V as Validate()
    participant D as Download()
    participant F as fetchup
    participant H as Hosts[]
    
    U->>B: Get()
    B->>L: Lock port 2968
    activate L
    B->>V: Validate BinPath
    
    alt Binary Valid
        V-->>B: nil error
        B-->>U: BinPath
    else Binary Invalid/Missing
        V-->>B: error
        B->>B: os.RemoveAll(Dir)
        B->>D: Download()
        D->>H: Race all hosts
        
        par Google Host
            H->>F: storage.googleapis.com
        and NPM Host
            H->>F: registry.npmmirror.com
        and Playwright Host
            H->>F: playwright.azureedge.net
        end
        
        F->>F: First successful download wins
        F-->>D: Downloaded zip
        D->>D: StripFirstDir
        D-->>B: nil
        B-->>U: BinPath
    end
    
    L->>L: Unlock
    deactivate L
```

**Browser Download Sequence**

The `Get()` method validates the binary and downloads if necessary. Downloads race multiple hosts simultaneously for reliability, with the first successful download winning.

Sources: [lib/launcher/browser.go:153-166](), [lib/launcher/browser.go:128-151]()

### Validation

Binary validation ensures the downloaded executable works:

```mermaid
graph LR
    Validate["Validate()"]
    
    subgraph "Validation Steps"
        StatCheck["os.Stat(BinPath)"]
        ExecTest["exec.Command<br/>--headless --no-sandbox<br/>--dump-dom about:blank"]
        OutputCheck["Check output contains<br/>&lt;html&gt;&lt;head&gt;&lt;/head&gt;&lt;body&gt;&lt;/body&gt;&lt;/html&gt;"]
    end
    
    subgraph "Error Handling"
        MissingLib["'error while loading shared libraries'<br/>Treat as valid"]
        ExecFail["Other exec errors<br/>Return error"]
        NoHeadless["No HTML output<br/>'doesn't support headless mode'"]
    end
    
    Validate --> StatCheck
    StatCheck -.exists.-> ExecTest
    ExecTest --> OutputCheck
    
    ExecTest -.stderr.-> MissingLib
    ExecTest -.error.-> ExecFail
    OutputCheck -.missing.-> NoHeadless
```

**Binary Validation Logic**

Validation runs the browser with `--dump-dom` and verifies HTML output. Missing shared libraries are tolerated (treated as valid) since they indicate a platform-specific issue rather than a corrupt binary.

Sources: [lib/launcher/browser.go:175-200]()

### Local Browser Discovery

The `LookPath()` function searches common installation paths:

| Platform | Search Paths |
|----------|--------------|
| Darwin | `/Applications/Google Chrome.app/...`, `/Applications/Chromium.app/...`, `/Applications/Microsoft Edge.app/...` |
| Linux | `/usr/bin/google-chrome`, `/usr/bin/chromium`, `/snap/bin/chromium`, Termux path |
| Windows | `%ProgramFiles%`, `%ProgramFiles(x86)%`, `%LocalAppData%` |

Sources: [lib/launcher/browser.go:202-251]()

---

## Launch Process

### Launch Sequence

```mermaid
sequenceDiagram
    participant U as User Code
    participant L as Launcher
    participant B as Browser
    participant P as URLParser
    participant LL as leakless
    participant C as exec.Command
    participant CP as Chrome Process
    
    U->>L: Launch()
    
    L->>L: Check isLaunched atomic
    alt Already Launched
        L-->>U: ErrAlreadyLaunched
    end
    
    L->>B: getBin()
    B->>B: Get() - validate or download
    B-->>L: bin path
    
    L->>L: setupUserPreferences()
    L->>L: FormatArgs()
    
    alt Leakless Enabled
        L->>LL: leakless.New()
        LL->>LL: Command(bin, args)
        LL->>CP: Start()
        LL-->>L: Process PID via channel
    else Standard Mode
        L->>L: Try ResolveURL(port)
        alt Port Already Has Browser
            L-->>U: Existing debug URL
        end
        L->>C: exec.Command(bin, args)
        C->>CP: Start()
        C-->>L: Process PID
    end
    
    L->>L: setupCmd - pipe stdout/stderr to parser
    CP->>P: Write stdout/stderr
    
    par Wait for URL
        P->>P: Parse WebSocket URL
        P-->>L: URL via channel
    and Wait for Exit
        CP-->>L: Process exits
    and Wait for Context
        L->>L: ctx.Done()
    end
    
    L->>L: ResolveURL(url)
    L-->>U: ws://host:port/devtools/browser/id
```

**Browser Launch Sequence**

The launch process acquires the binary, formats arguments, starts the process (optionally through leakless), and races between URL extraction, process exit, and context cancellation.

Sources: [lib/launcher/launcher.go:420-479]()

### Command Setup

Process configuration includes:

```mermaid
graph TB
    setupCmd["setupCmd()"]
    
    subgraph "Configuration"
        WorkingDir["cmd.Dir = flags.WorkingDir"]
        Env["cmd.Env = flags.Env<br/>or os.Environ()"]
        Stdout["cmd.Stdout = MultiWriter<br/>logger + parser"]
        Stderr["cmd.Stderr = MultiWriter<br/>logger + parser"]
    end
    
    subgraph "OS-Specific"
        Linux["Linux: SysProcAttr.Setpgid"]
        Windows["Windows: SysProcAttr.CreationFlags"]
    end
    
    setupCmd --> WorkingDir
    setupCmd --> Env
    setupCmd --> Stdout
    setupCmd --> Stderr
    
    setupCmd -.platform.-> Linux
    setupCmd -.platform.-> Windows
```

**Command Setup Details**

Stdout and stderr are piped to both the user's logger and the URLParser for debug URL extraction. Platform-specific process group settings ensure proper cleanup.

Sources: [lib/launcher/launcher.go:506-516](), [lib/launcher/launcher_unix.go](), [lib/launcher/launcher_windows.go]()

---

## URL Extraction

### URLParser Implementation

```mermaid
graph TB
    URLParser["URLParser struct"]
    
    subgraph "Fields"
        URLChan["URL chan string"]
        Buffer["Buffer string"]
        Lock["lock *sync.Mutex"]
        Ctx["ctx context.Context"]
        Done["done bool"]
    end
    
    subgraph "Write Flow"
        Write["Write(p []byte)"]
        AppendBuffer["Buffer += string(p)"]
        Regex["regWS.FindString(Buffer)<br/>ws://.+/"]
        Parse["url.Parse(str)"]
        Send["URL <- 'http://' + u.Host"]
        SetDone["done = true"]
        ClearBuffer["Buffer = ''"]
    end
    
    URLParser --> URLChan
    URLParser --> Buffer
    URLParser --> Lock
    URLParser --> Ctx
    URLParser --> Done
    
    Write --> AppendBuffer
    AppendBuffer --> Regex
    Regex -.match found.-> Parse
    Parse --> Send
    Send --> SetDone
    SetDone --> ClearBuffer
```

**URLParser Structure and Write Flow**

The parser implements `io.Writer`, accumulating browser output until it finds a WebSocket URL matching `ws://.+/`. Once found, it sends the URL and stops processing.

Sources: [lib/launcher/url_parser.go:17-70]()

### URL Resolution

The `ResolveURL()` function normalizes various URL formats:

```mermaid
graph LR
    Input["Input URL"]
    
    subgraph "Normalization"
        Empty["'' → '9222'"]
        Port["'9222' → '127.0.0.1:9222'"]
        Protocol["Add 'http://' if missing"]
    end
    
    subgraph "Resolution"
        ToHTTP["Convert ws/wss → http/https"]
        AddPath["path = '/json/version'"]
        HTTPGet["http.Get(url)"]
        ParseJSON["Extract webSocketDebuggerUrl"]
        ReplaceHost["Use original host"]
    end
    
    Input --> Empty
    Empty --> Port
    Port --> Protocol
    
    Protocol --> ToHTTP
    ToHTTP --> AddPath
    AddPath --> HTTPGet
    HTTPGet --> ParseJSON
    ParseJSON --> ReplaceHost
    
    ReplaceHost --> WSOutput["ws://host:port/devtools/browser/uuid"]
```

**URL Resolution Process**

`ResolveURL()` accepts flexible input formats (port number, host:port, full URL) and queries the browser's `/json/version` endpoint to retrieve the canonical WebSocket debug URL.

Sources: [lib/launcher/url_parser.go:86-139]()

---

## Launch Modes

### Standard Mode

Created with `New()`:

```mermaid
graph LR
    New["launcher.New()"]
    
    subgraph "Characteristics"
        TempDir["Temporary UserDataDir<br/>/tmp/rod/user-data-{random}"]
        Headless["Headless: true"]
        Leakless["Leakless: true"]
        RandomPort["RemoteDebuggingPort: 0"]
    end
    
    New --> TempDir
    New --> Headless
    New --> Leakless
    New --> RandomPort
```

**Standard Mode Configuration**

Standard mode uses temporary storage and headless operation, suitable for automated testing and scraping.

Sources: [lib/launcher/launcher.go:52-122]()

### User Mode

Created with `NewUserMode()`:

```mermaid
graph LR
    NewUserMode["launcher.NewUserMode()"]
    
    subgraph "Characteristics"
        LookPath["Uses LookPath() for bin"]
        FixedPort["RemoteDebuggingPort: 37712"]
        NoUserData["No UserDataDir<br/>Uses system default"]
        Reconnect["Reconnects to existing browser<br/>if already running"]
    end
    
    NewUserMode --> LookPath
    NewUserMode --> FixedPort
    NewUserMode --> NoUserData
    NewUserMode --> Reconnect
```

**User Mode Configuration**

User mode connects to an existing browser instance or launches the system's installed browser, preserving cookies and other user data. Useful for personal automation.

Sources: [lib/launcher/launcher.go:124-144]()

### App Mode

Created with `NewAppMode(url)`:

```mermaid
graph LR
    NewAppMode["launcher.NewAppMode(url)"]
    
    subgraph "Characteristics"
        AppFlag["--app={url}"]
        NoAutomation["Removes --enable-automation"]
        NoStartupWindow["Removes --no-startup-window"]
        HeadfulDefault["Headless: false"]
        GoogleAPIKey["GOOGLE_API_KEY=no"]
    end
    
    NewAppMode --> AppFlag
    NewAppMode --> NoAutomation
    NewAppMode --> NoStartupWindow
    NewAppMode --> HeadfulDefault
    NewAppMode --> GoogleAPIKey
```

**App Mode Configuration**

App mode launches Chrome as a standalone application window without automation indicators, suitable for kiosk-style applications.

Sources: [lib/launcher/launcher.go:146-156]()

---

## Process Management

### Leakless Mode

```mermaid
graph TB
    Leakless["Leakless Mode"]
    
    subgraph "Enabled (Default)"
        Wrapper["leakless.Launcher wraps exec.Command"]
        ProcessTree["Creates process tree monitor"]
        ForceKill["Force kills all child processes on Go exit"]
        PIDChannel["PID delivered via channel"]
    end
    
    subgraph "Disabled"
        Direct["Direct exec.Command"]
        Reconnect["Attempts reconnection to existing port"]
        NormalPID["PID from cmd.Process.Pid"]
    end
    
    Leakless -.enabled.-> Wrapper
    Leakless -.disabled.-> Direct
    
    Wrapper --> ProcessTree
    ProcessTree --> ForceKill
    ProcessTree --> PIDChannel
    
    Direct --> Reconnect
    Direct --> NormalPID
```

**Leakless Mode Behavior**

Leakless mode uses a supervisor process to ensure browser processes are killed when the Go program exits, preventing orphaned processes. When disabled, the launcher attempts to reconnect to existing browsers on the same port.

Sources: [lib/launcher/launcher.go:439-466]()

### Cleanup

```mermaid
sequenceDiagram
    participant U as User Code
    participant L as Launcher
    participant P as Browser Process
    participant FS as File System
    
    U->>L: Kill()
    L->>L: Sleep 1s (wait for children)
    L->>L: killGroup(PID)
    L->>P: os.FindProcess(PID)
    P->>L: Process handle
    L->>P: Process.Kill()
    
    U->>L: Cleanup()
    L->>L: Wait for exit channel
    L->>FS: os.RemoveAll(UserDataDir)
```

**Cleanup Sequence**

`Kill()` terminates the process group and individual process. `Cleanup()` waits for process exit then removes the temporary user data directory.

Sources: [lib/launcher/launcher.go:543-566]()

### Error Handling

Common error scenarios:

| Error | Cause | Solution |
|-------|-------|----------|
| `ErrAlreadyLaunched` | Calling `Launch()` twice | Create new launcher instance |
| Browser not found | No binary at path | Launcher downloads automatically |
| Shared library missing | Missing system dependencies | Install platform dependencies |
| Port in use | Debug port occupied | Use random port (0) or different port |
| Context canceled | Context timeout | Increase timeout or check network |

Sources: [lib/launcher/launcher.go:420-479](), [lib/launcher/browser.go:175-200]()

---

## Integration with Rod

### Connection Flow

```mermaid
sequenceDiagram
    participant U as User Code
    participant L as launcher.Launcher
    participant R as rod.Browser
    participant C as cdp.Client
    
    U->>L: launcher.New().Launch()
    L-->>U: ws://127.0.0.1:9222/devtools/browser/uuid
    
    U->>R: rod.New().ControlURL(url).Connect()
    R->>C: cdp.StartWithURL(url)
    C->>C: WebSocket handshake
    C-->>R: Connected client
    R-->>U: Browser instance
    
    U->>R: browser.Page()
    U->>R: page.Navigate(url)
```

**Launcher to Rod Integration**

The launcher's output WebSocket URL is consumed by Rod's `ControlURL()` method, which establishes the CDP connection for browser automation.

Sources: [lib/launcher/launcher.go:415-479]()

---

## Configuration Examples

### Headful Mode with Proxy

```go
l := launcher.New().
    Headless(false).
    Proxy("http://proxy.example.com:8080").
    WindowSize(1920, 1080)
```

Sources: [lib/launcher/launcher.go:225-238](), [lib/launcher/launcher.go:336-343]()

### Custom Binary and Profile

```go
l := launcher.New().
    Bin("/usr/bin/chromium").
    UserDataDir("/path/to/profile").
    ProfileDir("Profile 1")
```

Sources: [lib/launcher/launcher.go:214-326]()

### Environment Variables

```go
l := launcher.New().
    Env(append(os.Environ(), "TZ=Asia/Tokyo")...)
```

Sources: [lib/launcher/launcher.go:355-361]()

### Debugging Launch Arguments

```go
l := launcher.New()
args := l.FormatArgs()
// Returns: []string{"--headless", "--user-data-dir=/tmp/...", ...}
```

Sources: [lib/launcher/launcher.go:369-397]()

---

# Page: Browser Configuration

# Browser Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [cspell.json](cspell.json)
- [lib/launcher/browser.go](lib/launcher/browser.go)
- [lib/launcher/launcher.go](lib/launcher/launcher.go)
- [lib/launcher/launcher_test.go](lib/launcher/launcher_test.go)
- [lib/launcher/private_test.go](lib/launcher/private_test.go)
- [lib/launcher/url_parser.go](lib/launcher/url_parser.go)
- [lib/launcher/utils.go](lib/launcher/utils.go)

</details>



## Purpose and Scope

This document covers the configuration options available for customizing browser behavior in Rod. Configuration occurs at two levels: the `Launcher` level (which controls browser process startup) and the `Browser` level (which controls runtime behavior). For information about the browser launching process itself, see [Launching Browsers](#7.1). For device emulation profiles, see [Browser Object](#3.1).

---

## Configuration Architecture

Browser configuration in Rod operates through two distinct layers that work together to control browser behavior:

```mermaid
graph TB
    UserCode["User Code"]
    
    subgraph "Launcher Configuration Layer"
        LauncherNew["launcher.New()"]
        LauncherFlags["Launcher.Flags<br/>map[flags.Flag][]string"]
        
        subgraph "Configuration Methods"
            Bin["Bin(path)"]
            Headless["Headless(bool)"]
            UserDataDir["UserDataDir(dir)"]
            Proxy["Proxy(host)"]
            Env["Env(vars...)"]
            Others["WindowSize, RemoteDebuggingPort,<br/>NoSandbox, Devtools, etc."]
        end
        
        FormatArgs["FormatArgs()<br/>Converts to CLI args"]
    end
    
    subgraph "Browser Process"
        ChromeExec["chrome executable"]
        CLIArgs["--headless --user-data-dir=...<br/>--proxy-server=... etc."]
    end
    
    subgraph "Browser Runtime Configuration"
        BrowserNew["rod.New()"]
        BrowserConfig["Browser Configuration"]
        
        subgraph "Runtime Options"
            ControlURL["ControlURL(url)"]
            SlowMotion["SlowMotion(delay)"]
            Trace["Trace(enable)"]
            Monitor["Monitor(url)"]
            DefaultDevice["DefaultDevice(device)"]
        end
    end
    
    UserCode --> LauncherNew
    LauncherNew --> LauncherFlags
    
    Bin --> LauncherFlags
    Headless --> LauncherFlags
    UserDataDir --> LauncherFlags
    Proxy --> LauncherFlags
    Env --> LauncherFlags
    Others --> LauncherFlags
    
    LauncherFlags --> FormatArgs
    FormatArgs --> CLIArgs
    CLIArgs --> ChromeExec
    
    UserCode --> BrowserNew
    BrowserNew --> BrowserConfig
    
    ControlURL --> BrowserConfig
    SlowMotion --> BrowserConfig
    Trace --> BrowserConfig
    Monitor --> BrowserConfig
    DefaultDevice --> BrowserConfig
    
    BrowserConfig -.connects to.-> ChromeExec
    
    style LauncherFlags fill:#e1f5ff
    style BrowserConfig fill:#ffe1e1
    style ChromeExec fill:#f5e1ff
```

**Sources:** [lib/launcher/launcher.go:26-44](), [browser.go:36-63]()

---

## Launcher Configuration System

The `Launcher` manages all browser startup flags and converts them into command-line arguments passed to the browser process.

### Flag Management Architecture

```mermaid
graph LR
    subgraph "Flag Storage"
        FlagsMap["Launcher.Flags<br/>map[flags.Flag][]string"]
    end
    
    subgraph "Manipulation Methods"
        Set["Set(name, values...)<br/>Set/replace flag"]
        Get["Get(name)<br/>Get first value"]
        Has["Has(name)<br/>Check existence"]
        GetFlags["GetFlags(name)<br/>Get all values"]
        Append["Append(name, values...)<br/>Add values"]
        Delete["Delete(name)<br/>Remove flag"]
    end
    
    subgraph "Specialized Setters"
        Bin["Bin(path)"]
        Headless["Headless(bool)"]
        UserDataDir["UserDataDir(dir)"]
        Proxy["Proxy(host)"]
        RemoteDebuggingPort["RemoteDebuggingPort(port)"]
    end
    
    subgraph "Output"
        FormatArgs["FormatArgs()<br/>[]string"]
    end
    
    Set --> FlagsMap
    Get --> FlagsMap
    Has --> FlagsMap
    GetFlags --> FlagsMap
    Append --> FlagsMap
    Delete --> FlagsMap
    
    Bin --> Set
    Headless --> Set
    UserDataDir --> Set
    Proxy --> Set
    RemoteDebuggingPort --> Set
    
    FlagsMap --> FormatArgs
    
    style FlagsMap fill:#e1f5ff
```

**Sources:** [lib/launcher/launcher.go:167-211](), [lib/launcher/launcher.go:369-397]()

### Core Configuration Methods

The `Launcher` provides chainable methods for setting browser flags:

| Method | Parameters | Description | Flag Set |
|--------|------------|-------------|----------|
| `Bin(path)` | `string` | Browser binary path | `flags.Bin` |
| `Revision(rev)` | `int` | Browser revision to download | N/A (affects download) |
| `Headless(enable)` | `bool` | Enable/disable headless mode | `flags.Headless` |
| `HeadlessNew(enable)` | `bool` | Use new headless mode (`--headless=new`) | `flags.Headless` |
| `NoSandbox(enable)` | `bool` | Disable sandbox (use with caution) | `flags.NoSandbox` |
| `XVFB(args...)` | `...string` | Run browser via XVFB (Linux headful) | `flags.XVFB` |
| `UserDataDir(dir)` | `string` | User data directory location | `flags.UserDataDir` |
| `ProfileDir(dir)` | `string` | Profile directory within user data dir | `flags.ProfileDir` |
| `RemoteDebuggingPort(port)` | `int` | Debug port (0 = random) | `flags.RemoteDebuggingPort` |
| `Proxy(host)` | `string` | Proxy server URL | `flags.ProxyServer` |
| `WindowSize(x, y)` | `int, int` | Initial window dimensions | `flags.WindowSize` |
| `WindowPosition(x, y)` | `int, int` | Initial window position | `flags.WindowPosition` |
| `WorkingDir(path)` | `string` | Working directory for browser process | `flags.WorkingDir` |
| `Env(env...)` | `...string` | Environment variables | `flags.Env` |
| `StartURL(u)` | `string` | Initial URL to open | Special flag `""` |
| `Devtools(enable)` | `bool` | Auto-open devtools for each tab | `auto-open-devtools-for-tabs` |
| `Leakless(enable)` | `bool` | Force kill browser on Go process exit | `flags.Leakless` |

**Sources:** [lib/launcher/launcher.go:213-366]()

### Preferences and Advanced Configuration

```mermaid
graph TB
    subgraph "User Preferences System"
        PrefMethod["Preferences(jsonString)"]
        AlwaysOpenPDF["AlwaysOpenPDFExternally()"]
        
        PrefFile["UserDataDir/ProfileDir/Preferences<br/>JSON file"]
        
        PrefMethod --> PrefFile
        AlwaysOpenPDF --> PrefMethod
    end
    
    subgraph "Certificate Configuration"
        IgnoreCerts["IgnoreCerts(publicKeys)"]
        SPKI["certSPKI(pk)<br/>Generate SPKI hash"]
        FlagList["--ignore-certificate-errors-spki-list"]
        
        IgnoreCerts --> SPKI
        SPKI --> FlagList
    end
    
    subgraph "Preference Application"
        SetupPrefs["setupUserPreferences()"]
        LaunchTime["During Launch()"]
        
        LaunchTime --> SetupPrefs
        SetupPrefs --> PrefFile
    end
    
    style PrefFile fill:#e1f5ff
    style FlagList fill:#ffe1e1
```

**Preferences Method:**
- `Preferences(pref string)`: Set Chromium user preferences as JSON
- `AlwaysOpenPDFExternally()`: Shortcut to enable external PDF opening
- Preferences are written to `{UserDataDir}/{ProfileDir}/Preferences` file

**Certificate Configuration:**
- `IgnoreCerts(pks []crypto.PublicKey)`: Configure certificate error bypass
- Generates SPKI hashes from public keys
- Sets `--ignore-certificate-errors-spki-list` flag

**Sources:** [lib/launcher/launcher.go:257-302](), [lib/launcher/launcher.go:485-504](), [lib/launcher/utils.go:36-49]()

---

## Default Browser Flags

The `Launcher` applies a comprehensive set of default flags to optimize browser behavior for automation:

```mermaid
graph TB
    subgraph "Default Configuration"
        New["launcher.New()"]
        
        subgraph "Core Flags"
            Bin["flags.Bin = defaults.Bin"]
            Leakless["flags.Leakless = nil"]
            UserData["flags.UserDataDir = temp dir"]
            Port["flags.RemoteDebuggingPort = 0"]
            Head["flags.Headless = nil"]
        end
        
        subgraph "Initialization Flags"
            NoFirst["no-first-run"]
            NoStartup["no-startup-window"]
        end
        
        subgraph "Optimization Flags"
            DisableFeatures["disable-features = site-per-process,TranslateUI"]
            EnableFeatures["enable-features = NetworkService,NetworkServiceInProcess"]
            DisableShm["disable-dev-shm-usage"]
            DisableBackground["disable-background-networking<br/>disable-background-timer-throttling<br/>disable-backgrounding-occluded-windows"]
            DisableOthers["disable-breakpad<br/>disable-client-side-phishing-detection<br/>disable-component-extensions-with-background-pages<br/>disable-default-apps<br/>disable-hang-monitor"]
        end
        
        subgraph "Security/Automation Flags"
            DisableIPC["disable-ipc-flooding-protection"]
            DisablePopup["disable-popup-blocking"]
            DisablePrompt["disable-prompt-on-repost"]
            EnableAuto["enable-automation"]
        end
        
        subgraph "Rendering Flags"
            ColorProfile["force-color-profile = srgb"]
            Metrics["metrics-recording-only"]
            MockKeychain["use-mock-keychain"]
        end
        
        subgraph "Conditional Flags"
            ShowCheck{{"defaults.Show?"}}
            DevtoolsCheck{{"defaults.Devtools?"}}
            ContainerCheck{{"inContainer?"}}
            ProxyCheck{{"defaults.Proxy?"}}
            
            ShowCheck -->|false| Head
            ShowCheck -->|true| NoHead["No headless flag"]
            
            DevtoolsCheck -->|true| AutoDevtools["auto-open-devtools-for-tabs"]
            
            ContainerCheck -->|true| NoSandbox["flags.NoSandbox"]
            
            ProxyCheck -->|set| ProxyServer["flags.ProxyServer = defaults.Proxy"]
        end
    end
    
    New --> Bin
    New --> Leakless
    New --> UserData
    New --> Port
    New --> Head
    New --> NoFirst
    New --> NoStartup
    New --> DisableFeatures
    New --> EnableFeatures
    New --> DisableShm
    New --> DisableBackground
    New --> DisableOthers
    New --> DisableIPC
    New --> DisablePopup
    New --> DisablePrompt
    New --> EnableAuto
    New --> ColorProfile
    New --> Metrics
    New --> MockKeychain
    New --> ShowCheck
    New --> DevtoolsCheck
    New --> ContainerCheck
    New --> ProxyCheck
    
    style New fill:#e1f5ff
    style Head fill:#ffe1e1
```

**Default Flag Details:**

| Flag Category | Flags | Purpose |
|---------------|-------|---------|
| Core Setup | `flags.Bin`, `flags.Leakless`, `flags.UserDataDir` | Binary path, leak prevention, data storage |
| Debugging | `flags.RemoteDebuggingPort` | CDP connection endpoint (0 = random) |
| Display | `flags.Headless` | Headless mode (enabled by default) |
| Initialization | `no-first-run`, `no-startup-window` | Skip first-run UI and blank window |
| Feature Control | `disable-features`, `enable-features` | Disable site-per-process, enable network service |
| Resource Optimization | `disable-dev-shm-usage`, `disable-background-*` | Reduce resource usage |
| Component Disabling | `disable-breakpad`, `disable-default-apps`, etc. | Disable unnecessary components |
| Automation | `enable-automation`, `disable-popup-blocking` | Optimize for automation |
| Rendering | `force-color-profile`, `use-mock-keychain` | Consistent rendering behavior |

**Conditional Flags:**

| Condition | Flag Added | Trigger |
|-----------|------------|---------|
| `defaults.Show == true` | Remove `flags.Headless` | Environment variable `rod=show` |
| `defaults.Devtools == true` | `auto-open-devtools-for-tabs` | Environment variable `rod=show,devtools` |
| `inContainer == true` | `flags.NoSandbox` | Running in Docker/container |
| `defaults.Proxy != ""` | `flags.ProxyServer` | Environment variable `rod=show,proxy=host:port` |

**Sources:** [lib/launcher/launcher.go:52-122]()

---

## Browser Runtime Configuration

The `Browser` object provides runtime configuration that affects how Rod interacts with an already-running browser:

```mermaid
graph TB
    subgraph "Browser Construction"
        New["rod.New()"]
        
        subgraph "Default Values"
            DefCtx["ctx = context.Background()"]
            DefSleeper["sleeper = DefaultSleeper"]
            DefURL["controlURL = defaults.URL"]
            DefSlow["slowMotion = defaults.Slow"]
            DefTrace["trace = defaults.Trace"]
            DefMonitor["monitor = defaults.Monitor"]
            DefLogger["logger = DefaultLogger"]
            DefDevice["defaultDevice = LaptopWithMDPIScreen"]
        end
    end
    
    subgraph "Configuration Methods"
        ControlURL["ControlURL(url)<br/>Remote browser URL"]
        SlowMotion["SlowMotion(delay)<br/>Delay between actions"]
        Trace["Trace(enable)<br/>Visual action tracing"]
        Monitor["Monitor(url)<br/>Debug monitor server"]
        Logger["Logger(l)<br/>Custom logger"]
        Client["Client(c)<br/>Custom CDP client"]
        DefaultDevice["DefaultDevice(d)<br/>Default device emulation"]
        NoDefaultDevice["NoDefaultDevice()<br/>Disable device emulation"]
    end
    
    subgraph "Application"
        Connect["Connect()"]
        PageCreation["Page creation"]
        
        Connect -->|uses| ControlURL
        Connect -->|starts| Monitor
        PageCreation -->|applies| DefaultDevice
        PageCreation -->|uses| SlowMotion
        PageCreation -->|uses| Trace
    end
    
    New --> DefCtx
    New --> DefSleeper
    New --> DefURL
    New --> DefSlow
    New --> DefTrace
    New --> DefMonitor
    New --> DefLogger
    New --> DefDevice
    
    DefURL --> ControlURL
    DefSlow --> SlowMotion
    DefTrace --> Trace
    DefMonitor --> Monitor
    DefLogger --> Logger
    DefDevice --> DefaultDevice
    
    style New fill:#e1f5ff
    style Connect fill:#ffe1e1
```

**Browser Configuration Methods:**

| Method | Type | Description | Applied When |
|--------|------|-------------|--------------|
| `ControlURL(url)` | `string` | WebSocket URL for remote browser | `Connect()` |
| `SlowMotion(delay)` | `time.Duration` | Delay between control actions | Each action |
| `Trace(enable)` | `bool` | Visual tracing of input actions | Input simulation |
| `Monitor(url)` | `string` | Launch monitor server at URL | `Connect()` |
| `Logger(l)` | `utils.Logger` | Custom logger for tracing | Throughout lifecycle |
| `Client(c)` | `CDPClient` | Custom CDP client | `Connect()` |
| `DefaultDevice(d)` | `devices.Device` | Default device for new pages | `Page()`, `PageFromTarget()` |
| `NoDefaultDevice()` | - | Disable device emulation | `Page()`, `PageFromTarget()` |

**Sources:** [browser.go:69-144]()

### Browser-Level Security Configuration

The `Browser` object also provides runtime security configuration:

```mermaid
graph LR
    Browser["Browser"]
    
    IgnoreCerts["IgnoreCertErrors(enable bool)"]
    Protocol["proto.SecuritySetIgnoreCertificateErrors"]
    
    GetCookies["GetCookies()"]
    SetCookies["SetCookies(cookies)"]
    CookieStorage["Browser Cookie Storage"]
    
    Browser --> IgnoreCerts
    Browser --> GetCookies
    Browser --> SetCookies
    
    IgnoreCerts --> Protocol
    GetCookies --> CookieStorage
    SetCookies --> CookieStorage
    
    style Browser fill:#e1f5ff
    style CookieStorage fill:#ffe1e1
```

**Methods:**
- `IgnoreCertErrors(enable bool)`: Toggle certificate error ignoring at runtime
- `GetCookies()`: Retrieve all cookies for the browser context
- `SetCookies(cookies)`: Set or clear browser cookies

**Sources:** [browser.go:474-498]()

---

## Preset Configurations

Rod provides preset launcher configurations for common use cases:

### Configuration Presets

```mermaid
graph TB
    subgraph "launcher.New()"
        NewStd["Standard Mode"]
        StdDesc["• Headless enabled<br/>• Temporary user data dir<br/>• Leakless enabled<br/>• Optimized for automation"]
    end
    
    subgraph "launcher.NewUserMode()"
        NewUser["User Mode"]
        UserDesc["• Uses system browser<br/>• Port 37712<br/>• Reuses user profile<br/>• For personal automation"]
    end
    
    subgraph "launcher.NewAppMode(url)"
        NewApp["App Mode"]
        AppDesc["• Browser as native app<br/>• No automation indicators<br/>• Specific URL on launch<br/>• User-facing mode"]
    end
    
    NewStd --> StdDesc
    NewUser --> UserDesc
    NewApp --> AppDesc
    
    style NewStd fill:#e1f5ff
    style NewUser fill:#ffe1e1
    style NewApp fill:#f5e1ff
```

**Preset Details:**

#### `launcher.New()` - Standard Mode
- **Purpose:** Default automation configuration
- **Key Flags:** Headless, leakless, temporary user data dir, remote debugging port 0
- **Use Case:** Automated testing, scraping, CI/CD

**Sources:** [lib/launcher/launcher.go:52-122]()

#### `launcher.NewUserMode()` - User Mode
- **Purpose:** Reuse existing user profile
- **Key Flags:** No headless, fixed port 37712, no startup window
- **Use Case:** Personal automation with saved sessions/cookies
- **Note:** Requires completely closing existing browser instances

**Sources:** [lib/launcher/launcher.go:127-144]()

#### `launcher.NewAppMode(url)` - Application Mode
- **Purpose:** Browser as a native application
- **Key Flags:** No headless, app mode URL, no automation indicators
- **Use Case:** Packaged applications, kiosk mode
- **Modifications:** Removes `enable-automation`, sets `GOOGLE_API_KEY=no`

**Sources:** [lib/launcher/launcher.go:148-156]()

---

## Configuration Flow Diagram

The following diagram shows how configuration flows from user code to the running browser:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant L as "Launcher"
    participant F as "Flags Map"
    participant Cmd as "exec.Command"
    participant Chrome as "Chrome Process"
    participant B as "Browser"
    participant CDP as "CDP Client"
    
    User->>L: launcher.New()
    L->>F: Initialize default flags
    
    User->>L: Headless(true)
    L->>F: Set flags.Headless
    
    User->>L: UserDataDir("/path")
    L->>F: Set flags.UserDataDir
    
    User->>L: Proxy("proxy.com:8080")
    L->>F: Set flags.ProxyServer
    
    User->>L: Launch()
    L->>L: FormatArgs()
    L->>Cmd: Create with formatted args
    Cmd->>Chrome: Start process
    Chrome-->>L: Output debug URL
    L-->>User: Return WebSocket URL
    
    User->>B: rod.New()
    User->>B: ControlURL(url)
    User->>B: SlowMotion(100ms)
    User->>B: DefaultDevice(iPhone)
    
    User->>B: Connect()
    B->>CDP: Start WebSocket
    CDP->>Chrome: CDP connection
    
    User->>B: Page()
    B->>Chrome: Target.createTarget
    B->>B: Apply DefaultDevice
    Chrome-->>B: Page ready
    
    Note over B,Chrome: Browser runtime config<br/>affects Rod behavior
    Note over L,Chrome: Launcher config<br/>affects Chrome startup
```

**Sources:** [lib/launcher/launcher.go:420-479](), [browser.go:148-174]()

---

## Configuration Examples

### Example 1: Custom Binary and Data Directory

```go
l := launcher.New().
    Bin("/usr/bin/chromium").
    UserDataDir("/tmp/my-profile").
    RemoteDebuggingPort(9222).
    Headless(false)

url := l.MustLaunch()
browser := rod.New().ControlURL(url).MustConnect()
```

**Sources:** [lib/launcher/launcher.go:214-333]()

### Example 2: Proxy and Window Configuration

```go
l := launcher.New().
    Proxy("http://proxy.example.com:8080").
    WindowSize(1920, 1080).
    WindowPosition(0, 0).
    Headless(true)

url := l.MustLaunch()
```

**Sources:** [lib/launcher/launcher.go:336-348]()

### Example 3: Environment and Working Directory

```go
l := launcher.New().
    Env(append(os.Environ(), "TZ=Asia/Tokyo")...).
    WorkingDir("/tmp/browser-work").
    Logger(os.Stdout)

url := l.MustLaunch()
```

**Sources:** [lib/launcher/launcher.go:350-406]()

### Example 4: Certificate Bypass

```go
// At launcher level (startup)
l := launcher.New()
err := l.IgnoreCerts(publicKeys)

// At browser level (runtime)
browser := rod.New().MustConnect()
browser.MustIgnoreCertErrors(true)
```

**Sources:** [lib/launcher/launcher.go:287-302](), [browser.go:474-477]()

### Example 5: Device Emulation

```go
browser := rod.New().
    DefaultDevice(devices.IPhoneX).
    MustConnect()

// This page will emulate iPhone X
page1 := browser.MustPage()

// Disable for specific pages
browser.NoDefaultDevice()
page2 := browser.MustPage() // No emulation
```

**Sources:** [browser.go:133-144](), [browser.go:300-305]()

### Example 6: Debugging Configuration

```go
browser := rod.New().
    SlowMotion(200 * time.Millisecond).  // 200ms between actions
    Trace(true).                          // Visual tracing
    Monitor("localhost:9223").            // Debug monitor
    MustConnect()
```

**Sources:** [browser.go:103-119]()

---

## Flag Validation and Formatting

The launcher validates and formats flags before passing them to the browser process:

```mermaid
graph TB
    subgraph "Flag Validation"
        Set["Set(name, values...)"]
        Check["name.Check()"]
        Normalize["name.NormalizeFlag()"]
        Store["Store in Flags map"]
        
        Set --> Check
        Check --> Normalize
        Normalize --> Store
    end
    
    subgraph "Flag Formatting"
        FormatArgs["FormatArgs()"]
        
        subgraph "Processing Steps"
            Skip1["Skip rod-* internal flags"]
            Skip2["Skip flags.Arguments"]
            AbsPath["Convert UserDataDir to absolute path"]
            Format["Format: --flag=value1,value2"]
            Append["Append flags.Arguments"]
            Sort["Sort alphabetically"]
        end
        
        FormatArgs --> Skip1
        Skip1 --> Skip2
        Skip2 --> AbsPath
        AbsPath --> Format
        Format --> Append
        Append --> Sort
    end
    
    subgraph "Output"
        CLIArgs["[]string of CLI arguments"]
    end
    
    Store --> FormatArgs
    Sort --> CLIArgs
    
    style Store fill:#e1f5ff
    style CLIArgs fill:#ffe1e1
```

**Flag Formatting Rules:**
1. Internal `rod-*` flags are excluded from output
2. `flags.Arguments` handled separately (appended at end)
3. `UserDataDir` converted to absolute path (Chrome requirement)
4. Boolean flags: `--flag-name` (no value)
5. Value flags: `--flag-name=value1,value2` (comma-separated)
6. Final list is sorted alphabetically

**Sources:** [lib/launcher/launcher.go:369-397]()

---

## Configuration Persistence

Browser configuration can persist across launches through the user data directory:

```mermaid
graph TB
    subgraph "Persistent Configuration"
        UserDataDir["UserDataDir"]
        
        subgraph "Stored Data"
            Profile["Profile/Default/"]
            Preferences["Preferences<br/>(JSON)"]
            Cookies["Cookies"]
            Cache["Cache"]
            Extensions["Extensions"]
            LocalStorage["Local Storage"]
        end
        
        subgraph "Configuration Methods"
            SetUserData["UserDataDir(dir)"]
            SetProfile["ProfileDir(name)"]
            SetPrefs["Preferences(json)"]
        end
    end
    
    subgraph "Lifecycle"
        L1["Launch 1"]
        L2["Launch 2"]
        
        L1 -->|writes| UserDataDir
        UserDataDir -->|reads| L2
    end
    
    UserDataDir --> Profile
    Profile --> Preferences
    Profile --> Cookies
    Profile --> Cache
    Profile --> Extensions
    Profile --> LocalStorage
    
    SetUserData --> UserDataDir
    SetProfile --> Profile
    SetPrefs --> Preferences
    
    style UserDataDir fill:#e1f5ff
    style Preferences fill:#ffe1e1
```

**Persistent Configuration:**
- **UserDataDir:** Root directory for all browser data
- **ProfileDir:** Subdirectory for specific profile (default: "Default")
- **Preferences:** JSON file with user preferences
- **Automatic Persistence:** Cookies, cache, local storage, extensions

**Temporary vs Permanent:**
- Default launcher uses temporary directory (cleaned by OS)
- Specify custom `UserDataDir()` for persistence
- `NewUserMode()` uses system's default user data directory

**Sources:** [lib/launcher/launcher.go:23-24](), [lib/launcher/launcher.go:304-314](), [lib/launcher/launcher.go:485-504]()

---

## Summary

Browser configuration in Rod operates at two distinct levels:

| Configuration Level | When Applied | Purpose | Key Methods |
|---------------------|--------------|---------|-------------|
| **Launcher** | Process startup | Control Chrome command-line flags | `Set()`, `Headless()`, `UserDataDir()`, `Proxy()` |
| **Browser** | Runtime behavior | Control Rod's interaction with browser | `SlowMotion()`, `Trace()`, `DefaultDevice()`, `Monitor()` |

**Key Concepts:**
- Launcher flags are immutable after `Launch()`
- Browser configuration can change during runtime
- Default flags optimize for automation
- Presets available for common scenarios
- Configuration can persist via user data directory

**Sources:** [lib/launcher/launcher.go:26-567](), [browser.go:36-144]()

---

# Page: CDP Communication

# CDP Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cdp/example_test.go](lib/cdp/example_test.go)
- [lib/cdp/utils.go](lib/cdp/utils.go)
- [lib/proto/definitions.go](lib/proto/definitions.go)
- [lib/proto/definitions_test.go](lib/proto/definitions_test.go)

</details>



This page documents how Rod communicates with browsers using the Chrome DevTools Protocol (CDP). CDP is the underlying protocol that enables Rod to control and automate Chrome/Chromium browsers by sending commands and receiving events through a WebSocket connection.

## Overview of CDP in Rod

The Chrome DevTools Protocol provides a way to instrument, inspect, debug and profile Chromium-based browsers. Rod utilizes this protocol as its foundation for browser automation. The CDP communication layer sits between the higher-level Rod API (Browser, Page, and Element objects) and the actual browser.

```mermaid
flowchart TD
    subgraph "Rod API Layer"
        Browser --> Page
        Page --> Element
    end
    
    subgraph "CDP Communication Layer"
        CDPClient["CDP Client"]
        Proto["Protocol Types (proto package)"]
    end
    
    subgraph "Browser"
        DevTools["Chrome DevTools"]
        WebSocket["WebSocket Server"]
    end
    
    Browser -->|"uses"| CDPClient
    CDPClient -->|"sends/receives messages using"| Proto
    CDPClient -->|"connects to"| WebSocket
    WebSocket -->|"communicates with"| DevTools
    
    style CDPClient stroke-width:2px
    style Proto stroke-width:2px
```

Sources: [lib/cdp/utils.go:24-46]()

## CDP Protocol Components

Rod's CDP implementation consists of two main components:

1. **CDP Client**: The client that manages the WebSocket connection and handles communication with the browser.
2. **Protocol Types (proto package)**: Generated code that defines the structure of CDP messages, including commands, responses, and events.

```mermaid
classDiagram
    class Client {
        +websocketConn WebSocketable
        +callbacks map[int]chan gson.JSON
        +event chan Event
        +Start(WebSocketable) *Client
        +Call(context, method, params) (JSON, error)
        +Event() chan Event
    }
    
    class WebSocketable {
        <<interface>>
        +Connect(context, url, header) error
        +Send([]byte) error
        +Read() ([]byte, error)
    }
    
    class WebSocket {
        +conn *websocket.Conn
        +Connect(context, url, header) error
        +Send([]byte) error
        +Read() ([]byte, error)
    }
    
    class Event {
        +Method string
        +Params gson.JSON
    }

    WebSocketable <|.. WebSocket : implements
    Client "1" --> "1" WebSocketable : uses
    Client --> Event : produces
```

Sources: [lib/cdp/utils.go:12-23]()

## Connection and Initialization

Rod establishes a connection to the browser's WebSocket endpoint to begin CDP communication. The connection can be initialized in several ways:

1. Using an existing WebSocket connection
2. Connecting to a specific URL
3. Launching a new browser and connecting to it

```mermaid
sequenceDiagram
    participant Application
    participant CDPClient as CDP Client
    participant WebSocket
    participant Browser

    Application->>CDPClient: New()
    Application->>CDPClient: Start(websocket)
    
    alt Using existing WebSocket
        Application->>WebSocket: Connect to existing WebSocket
    else Connect to URL
        Application->>WebSocket: Connect(url)
        WebSocket->>Browser: WebSocket Handshake
    else Launch new browser
        Application->>Browser: Launch browser
        Browser-->>Application: Return WebSocket URL
        Application->>WebSocket: Connect(url)
        WebSocket->>Browser: WebSocket Handshake
    end
    
    CDPClient->>Browser: Send initialization commands
    Browser-->>CDPClient: Return responses
    
    loop Event Listening
        Browser-->>CDPClient: Send events
        CDPClient-->>Application: Forward events
    end
```

Sources: [lib/cdp/utils.go:24-46](), [lib/cdp/example_test.go:14-44]()

## Message Structure and Protocol Types

CDP messages are structured as JSON objects with specific formats for requests, responses, and events. Rod uses the `proto` package to define Go types that represent these messages.

### Protocol Types

The `proto` package contains types for:

1. **Commands**: Methods that can be called on the browser (e.g., `PageNavigate`, `DOMGetDocument`)
2. **Responses**: Data returned from commands
3. **Events**: Notifications sent from the browser (e.g., `PageLoadEventFired`)

All these types are generated from the CDP specification, providing a type-safe way to interact with the protocol.

```mermaid
flowchart LR
    subgraph "Request Structure"
        Request[Request] --> id["id: integer"]
        Request --> method["method: string"]
        Request --> params["params: object"]
    end
    
    subgraph "Response Structure"
        Response[Response] --> resp_id["id: integer"]
        Response --> result["result: object"]
        Response --> error["error: object (optional)"]
    end
    
    subgraph "Event Structure"
        Event[Event] --> event_method["method: string"]
        Event --> event_params["params: object"]
    end
```

Sources: [lib/proto/definitions.go:1-104]()

### Command Example

Each command in the `proto` package provides a `Call` method that handles serialization, sending the request, and deserializing the response:

```
// Creating a new tab and navigating to a URL
res, err := client.Call(ctx, "", "Target.createTarget", map[string]string{
    "url": "http://test.com",
})

// Using the proto package for strongly-typed commands
err := proto.BrowserClose{}.Call(client)
```

Sources: [lib/cdp/example_test.go:30-41]()

## Request-Response Flow

When sending a command to the browser, the CDP client follows this flow:

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Proto as proto Package
    participant Client as CDP Client
    participant Browser

    App->>Proto: Call command (e.g., proto.PageNavigate{}.Call(client))
    Proto->>Client: Call(method, params)
    Client->>Client: Generate request ID
    Client->>Client: Create callback channel
    Client->>Browser: Send JSON request
    Browser->>Browser: Process command
    Browser-->>Client: Send JSON response
    Client->>Client: Find callback by ID
    Client->>Proto: Return response data
    Proto-->>App: Return typed result
```

Sources: [lib/proto/css.go:696-704](), [lib/proto/debugger.go:251-257]()

## Event Handling

The CDP allows subscribing to various events from the browser. In Rod, events are handled through the `Event()` channel provided by the CDP client.

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Client as CDP Client
    participant Browser

    Note over App,Browser: Initialization
    App->>Client: Start(ws)
    App->>App: Start event consumer goroutine
    App->>Client: Enable required domains
    
    Note over App,Browser: Event loop
    loop Event Processing
        Browser-->>Client: Send event
        Client-->>App: Forward through Event() channel
        App->>App: Process event
    end
    
    Note over App,Browser: Specific event example
    Browser-->>Client: DOM.documentUpdated event
    Client-->>App: {Method: "DOM.documentUpdated", Params: {...}}
    App->>App: Handle document update
```

Sources: [lib/cdp/example_test.go:23-28]()

## Domain Activation

Before receiving events or using certain features, specific domains need to be enabled:

```
// Enable the Page domain to receive page events
proto.PageEnable{}.Call(client)

// Enable the DOM domain to work with the page DOM
proto.DOMEnable{}.Call(client)
```

These enable commands tell the browser to start sending events for those domains and to allow commands from those domains to be executed.

Sources: [lib/proto/debugger.go:270-291]()

## Protocol Version and Compatibility

The CDP protocol is versioned to ensure compatibility between Rod and the browser. The current version used by Rod is defined in the proto package:

```
// Version of CDP protocol.
const Version = "v1.3"
```

Sources: [lib/proto/definitions.go:9-10]()

## Logging and Debugging

Rod provides ways to log CDP communication for debugging purposes:

```mermaid
flowchart LR
    subgraph "CDP Logging"
        Client["CDP Client"] -->|"logs"| Logger["Custom Logger"]
        Logger -->|"formats"| Output["Log Output"]
    end
```

The CDP client can be configured with a custom logger to monitor and debug the communication:

```
cdp.New().
    Logger(utils.Log(func(args ...interface{}) {
        switch v := args[0].(type) {
        case *cdp.Request:
            fmt.Printf("id: %d", v.ID)
        }
    })).
    Start(ws)
```

Sources: [lib/cdp/example_test.go:46-57]()

## Practical Examples

### Basic CDP Usage

The following example demonstrates basic CDP usage:

```go
// Launch a browser
url := launcher.New().MustLaunch()

// Create a CDP client
client := cdp.New().Start(cdp.MustConnectWS(url))

// Handle events
go func() {
    for range client.Event() {
        // Process events
    }
}()

// Send a command
res, err := client.Call(ctx, "", "Target.createTarget", map[string]string{
    "url": "http://test.com",
})

// Close the browser
proto.BrowserClose{}.Call(client)
```

Sources: [lib/cdp/example_test.go:14-44]()

## Conclusion

The CDP communication layer is the foundation of Rod's browser automation capabilities. It provides a robust and type-safe way to communicate with Chrome/Chromium browsers using the Chrome DevTools Protocol. Understanding this layer is essential for advanced usage of Rod, especially for implementing custom automation logic that goes beyond Rod's high-level API.

For information about launching browsers, see [Launching Browsers](#4.1).

---

# Page: CDP Client Layer

# CDP Client Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.go](browser.go)
- [browser_test.go](browser_test.go)
- [lib/cdp/example_test.go](lib/cdp/example_test.go)
- [lib/cdp/utils.go](lib/cdp/utils.go)

</details>



## Purpose and Scope

The CDP Client Layer provides the low-level communication infrastructure between Rod and the Chrome DevTools Protocol. This layer handles WebSocket connections, JSON-RPC message encoding/decoding, command execution, and event streaming. It abstracts the complexity of the WebSocket protocol and CDP message format, exposing a simple `Call` and `Event` interface to higher-level Rod objects.

For information about the protocol type definitions and domain structure, see [Protocol Definitions](#8.2). For browser lifecycle management and launching, see [Launching Browsers](#7.1).

---

## Architecture Position

The CDP Client Layer sits between Rod's core objects (Browser, Page, Element) and the Chrome browser process, translating high-level automation commands into CDP protocol messages.

```mermaid
graph TB
    subgraph "Rod Core Layer"
        Browser["Browser<br/>(browser.go)"]
        Page["Page<br/>(page.go)"]
        Element["Element<br/>(element.go)"]
    end
    
    subgraph "CDP Client Layer"
        CDPClient["CDPClient Interface<br/>(browser.go:55)"]
        Client["Client Implementation<br/>(lib/cdp)"]
        WebSocket["WebSocket Connection<br/>(lib/cdp)"]
        Utils["Connection Utilities<br/>(lib/cdp/utils.go)"]
    end
    
    subgraph "Chrome Browser"
        DevTools["DevTools Protocol Endpoint<br/>(ws://host:port/devtools/...)"]
    end
    
    Browser -->|"b.client.Call()"| CDPClient
    Page -->|"proto.Request.Call(page)"| Browser
    Element -->|"proto.Request.Call(element)"| Page
    
    CDPClient -.implements.- Client
    Client -->|"manages"| WebSocket
    Utils -->|"creates"| Client
    
    WebSocket <-->|"JSON-RPC over WebSocket"| DevTools
    
    Browser -->|"b.event.Subscribe()"| Client
    Client -->|"Event() channel"| Browser
```

**CDP Client Layer Architecture**

Sources: [browser.go:1-63](), [lib/cdp/utils.go:1-47](), [lib/cdp/example_test.go:1-45]()

---

## Core Components

### CDPClient Interface

The `CDPClient` interface defines the contract that CDP clients must implement. Rod's `Browser` object uses this interface to communicate with the browser.

| Component | Type | Location | Purpose |
|-----------|------|----------|---------|
| `CDPClient` | Interface | [browser.go:55]() | Interface defining CDP communication contract |
| `Call` method | Function | [browser.go:240-247]() | Execute CDP commands synchronously |
| `Event` method | Function | [browser.go:414-436]() | Stream CDP events asynchronously |

The `Browser` struct declares its CDP client dependency:

```go
type Browser struct {
    client CDPClient  // [browser.go:55]
    event  *goob.Observable  // [browser.go:56]
    // ... other fields
}
```

Sources: [browser.go:32-63]()

---

### Client Implementation

The `Client` struct in `lib/cdp/` provides the concrete implementation of the `CDPClient` interface. While the implementation files are not shown here, the usage patterns reveal its structure.

```mermaid
graph LR
    Client["Client<br/>(cdp.Client)"]
    
    subgraph "Client Methods"
        CallMethod["Call(ctx, sessionID, method, params)"]
        EventMethod["Event() <-chan *Event"]
        StartMethod["Start(ws) *Client"]
    end
    
    subgraph "Client State"
        WS["WebSocket Connection"]
        EventChan["Event Channel"]
        RequestMap["Pending Requests Map"]
    end
    
    Client --> CallMethod
    Client --> EventMethod
    Client --> StartMethod
    
    CallMethod --> WS
    EventMethod --> EventChan
    StartMethod --> WS
    
    CallMethod --> RequestMap
```

**Client Structure and Methods**

Sources: [lib/cdp/example_test.go:14-44]()

---

### Call Method Signature

The `Call` method executes CDP commands synchronously and returns the response:

```go
Call(ctx context.Context, sessionID, methodName string, params interface{}) ([]byte, error)
```

**Parameters:**
- `ctx`: Context for cancellation and timeouts
- `sessionID`: Target session ID (empty string for browser-level commands)
- `methodName`: CDP method name (e.g., "Page.navigate", "Target.createTarget")
- `params`: Command parameters (encoded to JSON)

**Returns:**
- `[]byte`: Raw JSON response data
- `error`: Error if command fails

The `Browser.Call` method wraps the client and caches the command state:

[browser.go:239-248]()

```go
func (b *Browser) Call(ctx context.Context, sessionID, methodName string, params interface{}) (res []byte, err error) {
    res, err = b.client.Call(ctx, sessionID, methodName, params)
    if err != nil {
        return nil, err
    }
    b.set(proto.TargetSessionID(sessionID), methodName, params)
    return
}
```

Sources: [browser.go:239-248]()

---

## Connection Management

### Connection Utilities

The `lib/cdp/utils.go` file provides helper functions for establishing CDP connections:

| Function | Purpose | Error Handling |
|----------|---------|----------------|
| `MustConnectWS` | Connect to WebSocket URL | Panics on error |
| `StartWithURL` | Connect and create Client | Returns error |
| `MustStartWithURL` | Connect and create Client | Panics on error |

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Utils as "cdp.Utils"
    participant WS as "WebSocket"
    participant Client as "cdp.Client"
    participant Chrome as "Chrome Browser"
    
    App->>Utils: StartWithURL(ctx, url, headers)
    Utils->>WS: ws.Connect(ctx, url, headers)
    WS->>Chrome: WebSocket handshake
    Chrome-->>WS: Connection established
    WS-->>Utils: WebSocket ready
    Utils->>Client: New().Start(ws)
    Client->>Client: Initialize event loop
    Client-->>Utils: *Client
    Utils-->>App: *Client, nil
```

**Connection Establishment Flow**

Sources: [lib/cdp/utils.go:1-47]()

---

### StartWithURL Implementation

The `StartWithURL` function provides the primary method for connecting to a browser:

[lib/cdp/utils.go:38-46]()

```go
func StartWithURL(ctx context.Context, u string, h http.Header) (*Client, error) {
    ws := &WebSocket{}
    err := ws.Connect(ctx, u, h)
    if err != nil {
        return nil, err
    }
    return New().Start(ws), nil
}
```

**Usage from Browser.Connect:**

[browser.go:148-166]()

```go
if b.client == nil {
    u := b.controlURL
    if u == "" {
        var err error
        u, err = launcher.New().Context(b.ctx).Launch()
        if err != nil {
            return err
        }
    }

    c, err := cdp.StartWithURL(b.ctx, u, nil)
    if err != nil {
        return err
    }
    b.client = c
}
```

Sources: [lib/cdp/utils.go:38-46](), [browser.go:148-166]()

---

### WebSocket Connection

The `WebSocket` struct manages the underlying WebSocket connection to Chrome's DevTools endpoint:

```mermaid
graph TB
    WebSocket["WebSocket<br/>(cdp.WebSocket)"]
    
    subgraph "Connection Methods"
        Connect["Connect(ctx, url, headers)"]
        Send["Send(data []byte)"]
        Read["Read() ([]byte, error)"]
    end
    
    subgraph "TLS Support"
        Dialer["Dialer Interface<br/>(utils.go:12-15)"]
        TLSDialer["tlsDialer<br/>(utils.go:18-22)"]
    end
    
    WebSocket --> Connect
    WebSocket --> Send
    WebSocket --> Read
    
    Connect --> Dialer
    Dialer -.implements.- TLSDialer
```

**WebSocket Component Structure**

The `Dialer` interface allows for custom connection handling:

[lib/cdp/utils.go:12-22]()

```go
type Dialer interface {
    DialContext(ctx context.Context, network, address string) (net.Conn, error)
}

type tlsDialer struct{}

func (d *tlsDialer) DialContext(_ context.Context, network, address string) (net.Conn, error) {
    return tls.Dial(network, address, nil)
}
```

Sources: [lib/cdp/utils.go:12-22]()

---

## Event Streaming

The CDP client provides an event stream that broadcasts all events received from the browser. The `Browser` object subscribes to this stream and republishes events filtered by session ID.

```mermaid
sequenceDiagram
    participant Chrome as "Chrome Browser"
    participant Client as "cdp.Client"
    participant Browser as "Browser"
    participant Page as "Page"
    participant User as "User Code"
    
    Chrome->>Client: CDP Event (JSON-RPC)
    Client->>Client: Parse event
    Client->>Client: event channel <- Event
    Browser->>Client: Subscribe to event channel
    Client-->>Browser: Event{SessionID, Method, Params}
    Browser->>Browser: Filter by SessionID
    alt SessionID matches Page
        Browser->>Page: Republish event
        Page->>User: EachEvent callback
    else SessionID is empty (browser-level)
        Browser->>User: Browser.EachEvent callback
    end
```

**Event Flow from Chrome to User Code**

Sources: [browser.go:438-454](), [browser.go:413-436]()

---

### Event Initialization

The `Browser.initEvents` method sets up the event stream:

[browser.go:438-454]()

```go
func (b *Browser) initEvents() {
    ctx, cancel := context.WithCancel(b.ctx)
    b.event = goob.New(ctx)
    event := b.client.Event()

    go func() {
        defer cancel()
        for e := range event {
            b.event.Publish(&Message{
                SessionID: proto.TargetSessionID(e.SessionID),
                Method:    e.Method,
                lock:      &sync.Mutex{},
                data:      e.Params,
            })
        }
    }()
}
```

This goroutine continuously reads from `b.client.Event()` and republishes to `b.event`, wrapping the raw CDP event in a `Message` struct.

Sources: [browser.go:438-454]()

---

### Event Subscription

The `Browser.Event` method provides a filtered event channel:

[browser.go:413-436]()

```go
func (b *Browser) Event() <-chan *Message {
    src := b.event.Subscribe(b.ctx)
    dst := make(chan *Message)
    go func() {
        defer close(dst)
        for {
            select {
            case <-b.ctx.Done():
                return
            case e, ok := <-src:
                if !ok {
                    return
                }
                select {
                case <-b.ctx.Done():
                    return
                case dst <- e.(*Message):
                }
            }
        }
    }()
    return dst
}
```

Sources: [browser.go:413-436]()

---

## Usage Patterns

### Direct CDP Usage

While most users interact with Rod's high-level API, the CDP client can be used directly for low-level control:

[lib/cdp/example_test.go:14-44]()

```go
func ExampleClient() {
    ctx := context.Background()
    
    // launch a browser
    url := launcher.New().MustLaunch()
    
    // create a controller
    client := cdp.New().Start(cdp.MustConnectWS(url))
    
    go func() {
        for range client.Event() {
            // you must consume the events
            utils.Noop()
        }
    }()
    
    // Call CDP endpoint directly
    res, err := client.Call(ctx, "", "Target.createTarget", map[string]string{
        "url": "http://test.com",
    })
    utils.E(err)
    
    fmt.Println(len(gson.New(res).Get("targetId").Str()))
    
    // close browser by using the proto lib to encode json
    _ = proto.BrowserClose{}.Call(client)
}
```

**Key Points:**
- Events must be consumed or the channel will block
- Empty session ID (`""`) for browser-level commands
- Raw JSON responses require parsing with `gson` or similar

Sources: [lib/cdp/example_test.go:14-44]()

---

### Browser Integration

The `Browser` object implements the `proto.Client` interface, delegating to the CDP client:

[browser.go:26-30]()

```go
var (
    _ proto.Client      = &Browser{}
    _ proto.Contextable = &Browser{}
)
```

This allows protocol requests to be called directly on the browser:

```go
res, err := proto.TargetCreateTarget{URL: "about:blank"}.Call(browser)
```

The `proto.Request.Call` method uses the `proto.Client` interface to invoke `browser.Call()`, which delegates to `browser.client.Call()`.

Sources: [browser.go:26-30](), [browser.go:239-248]()

---

### Custom Client Injection

Applications can provide custom CDP client implementations:

[browser.go:127-131]()

```go
func (b *Browser) Client(c CDPClient) *Browser {
    b.client = c
    return b
}
```

This enables:
- Custom logging and debugging
- Request/response interception
- Connection pooling
- Mocking for tests

**Example from tests:**

[browser_test.go:490-495]()

```go
func TestBrowserConnectConflict(t *testing.T) {
    g := setup(t)
    g.Panic(func() {
        rod.New().Client(&cdp.Client{}).ControlURL("test").MustConnect()
    })
}
```

You cannot set both `Client` and `ControlURL` - setting a custom client means Rod won't create its own connection.

Sources: [browser.go:127-131](), [browser_test.go:490-495]()

---

## State Management

Because CDP lacks query APIs for certain browser states (e.g., current mouse position), the `Browser` caches all CDP calls:

[browser.go:59-63]()

```go
// stores all the previous cdp call of same type. Browser doesn't have enough API
// for us to retrieve all its internal states. This is an workaround to map them to local.
// For example you can't use cdp API to get the current position of mouse.
states *sync.Map
```

When `Browser.Call` executes a command, it stores the parameters:

[browser.go:246]()

```go
b.set(proto.TargetSessionID(sessionID), methodName, params)
```

This allows Rod to maintain a local representation of browser state that can be queried later.

Sources: [browser.go:59-63](), [browser.go:246]()

---

## Connection Error Handling

### Connection Failure

If the initial connection fails, `Browser.Connect` returns an error:

[browser_test.go:432-441]()

```go
func TestBrowserConnectFailure(t *testing.T) {
    g := setup(t)
    
    c := g.Context()
    c.Cancel()
    err := rod.New().Context(c).Connect()
    if err == nil {
        g.Fatal("expected an error on connect failure")
    }
}
```

### Lost Connection

If the browser process dies or the connection is lost, ongoing CDP calls will fail:

[browser_test.go:475-488]()

```go
func TestBrowserLostConnection(t *testing.T) {
    g := setup(t)
    
    l := launcher.New()
    p := rod.New().ControlURL(l.MustLaunch()).MustConnect().MustPage(g.blank())
    
    go func() {
        utils.Sleep(1)
        l.Kill()
    }()
    
    _, err := p.Eval(`() => new Promise(r => {})`)
    g.Err(err)
}
```

The error message typically contains "use of closed network connection".

Sources: [browser_test.go:432-441](), [browser_test.go:475-488]()

---

## Testing Support

### MockClient

For testing, Rod provides a `MockClient` that allows stubbing CDP responses and injecting errors. This is covered in detail in [Testing Framework](#10.1).

The mock client intercepts CDP calls and allows tests to:
- Count calls with `stubCounter`
- Replace responses with `stub`
- Inject errors with `stubErr`

Example from tests:

[browser_test.go:38-41]()

```go
g.Panic(func() {
    g.mc.stubErr(1, proto.TargetCreateBrowserContext{})
    g.browser.MustIncognito()
})
```

Sources: [browser_test.go:38-41](), [browser_test.go:73-76]()

---

## Connection Flow Summary

```mermaid
stateDiagram-v2
    [*] --> NewBrowser: rod.New()
    NewBrowser --> SetControlURL: browser.ControlURL(url)
    NewBrowser --> AutoLaunch: browser.Connect()<br/>controlURL empty
    SetControlURL --> Connect: browser.Connect()
    
    AutoLaunch --> LaunchBrowser: launcher.New().Launch()
    LaunchBrowser --> Connect
    
    Connect --> CreateWebSocket: cdp.StartWithURL(ctx, url, nil)
    CreateWebSocket --> WebSocketConnect: ws.Connect(ctx, url, headers)
    WebSocketConnect --> CreateClient: cdp.New().Start(ws)
    CreateClient --> InitEvents: browser.initEvents()
    InitEvents --> EventLoop: Start event goroutine
    EventLoop --> Ready: Browser ready
    
    Ready --> ExecuteCommands: Call CDP methods
    Ready --> SubscribeEvents: Subscribe to events
    
    ExecuteCommands --> Ready
    SubscribeEvents --> Ready
    
    Ready --> Close: browser.Close()
    Close --> [*]
```

**Complete Connection Lifecycle**

Sources: [browser.go:148-175](), [lib/cdp/utils.go:38-46]()

---

## Key Takeaways

| Aspect | Details |
|--------|---------|
| **Purpose** | Low-level WebSocket communication with Chrome DevTools Protocol |
| **Interface** | `CDPClient` interface with `Call` and `Event` methods |
| **Connection** | `StartWithURL` creates client from WebSocket URL |
| **Commands** | Synchronous `Call(ctx, sessionID, method, params)` returns JSON |
| **Events** | Asynchronous stream via `Event()` channel |
| **State Cache** | Browser stores CDP call history in `states` map |
| **Error Handling** | Connection errors propagate to user code |
| **Testing** | MockClient enables stubbing and error injection |

The CDP Client Layer provides a thin, reliable abstraction over WebSocket communication, allowing Rod's core objects to interact with Chrome using a simple, type-safe interface.

Sources: [browser.go:1-63](), [browser.go:239-248](), [browser.go:413-454](), [lib/cdp/utils.go:1-47](), [lib/cdp/example_test.go:1-45]()

---

# Page: Protocol Definitions

# Protocol Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/launcher/revision.go](lib/launcher/revision.go)
- [lib/proto/audits.go](lib/proto/audits.go)
- [lib/proto/definitions.go](lib/proto/definitions.go)
- [lib/proto/definitions_test.go](lib/proto/definitions_test.go)
- [lib/proto/page.go](lib/proto/page.go)

</details>



This page documents the generated protocol type definitions in the `lib/proto` package, which provide Go type bindings for the Chrome DevTools Protocol (CDP). These definitions enable type-safe communication between Rod and the browser.

**Related pages:** For information about how these definitions are used in communication, see [CDP Client Layer](#8.1). For details on browser management that uses these protocols, see [Launching Browsers](#7.1).

## Purpose and Scope

The protocol definitions in `lib/proto` serve as a complete typed interface to the Chrome DevTools Protocol. Each CDP domain (Page, Network, DOM, etc.) is represented by a separate Go file containing struct definitions for:
- **Data types**: Structures representing browser state and information
- **Commands**: Request structures that can be sent to the browser
- **Events**: Notification structures received from the browser
- **Enumerations**: Constant values for protocol fields

All definitions are automatically generated from the official CDP specification and are versioned to ensure compatibility.

**Sources:** [lib/proto/definitions.go:1-10]()

## Protocol Version and Generation

The protocol definitions are generated from CDP specification version `v1.3`, as declared in the `Version` constant. Each file includes a header comment indicating it was generated by `./lib/proto/generate`.

```go
// Version of cdp protocol.
const Version = "v1.3"
```

The generation process creates:
- One file per CDP domain (e.g., `page.go`, `network.go`, `dom.go`)
- A central `definitions.go` file containing the type registry
- Test files verifying each command and event

**Sources:** [lib/proto/definitions.go:9-10](), [lib/proto/audits.go:1](), [lib/proto/page.go:1]()

## Protocol Domain Organization

```mermaid
graph TB
    subgraph "lib/proto Package"
        Definitions["definitions.go<br/>Type Registry"]
        
        subgraph "Domain Files"
            Page["page.go<br/>Page Domain"]
            Network["network.go<br/>Network Domain"]
            DOM["dom.go<br/>DOM Domain"]
            Audits["audits.go<br/>Audits Domain"]
            Runtime["runtime.go<br/>Runtime Domain"]
            Other["... 50+ other domains"]
        end
        
        subgraph "Test Files"
            DefTests["definitions_test.go<br/>Command/Event Tests"]
        end
    end
    
    Definitions -->|"registers types from"| Page
    Definitions -->|"registers types from"| Network
    Definitions -->|"registers types from"| DOM
    Definitions -->|"registers types from"| Audits
    Definitions -->|"registers types from"| Runtime
    Definitions -->|"registers types from"| Other
    
    DefTests -->|"tests all"| Page
    DefTests -->|"tests all"| Network
    DefTests -->|"tests all"| DOM
```

**Diagram: Protocol Package Structure**

Each CDP domain is isolated in its own file. The `definitions.go` file aggregates all types into a central registry that maps string identifiers to Go reflection types.

**Sources:** [lib/proto/definitions.go:1-12](), [lib/proto/page.go:1-11](), [lib/proto/audits.go:1-11]()

## Type Categories

### Data Types

Data types represent browser state, configuration, and return values. They are simple Go structs with JSON tags for serialization:

```go
// Example from Page domain
type PageFrame struct {
    ID             PageFrameID       `json:"id"`
    ParentID       PageFrameID       `json:"parentId,omitempty"`
    LoaderID       NetworkLoaderID   `json:"loaderId"`
    Name           string            `json:"name,omitempty"`
    URL            string            `json:"url"`
    SecurityOrigin string            `json:"securityOrigin"`
    MIMEType       string            `json:"mimeType"`
}
```

Optional fields use the `omitempty` tag. Comments from the CDP specification are preserved, including experimental feature markers.

**Sources:** [lib/proto/page.go:527-573]()

### Enumerations

Enumerations are represented as string type aliases with constants:

```go
type PageTransitionType string

const (
    PageTransitionTypeLink         PageTransitionType = "link"
    PageTransitionTypeTyped        PageTransitionType = "typed"
    PageTransitionTypeAddressBar   PageTransitionType = "address_bar"
    PageTransitionTypeAutoBookmark PageTransitionType = "auto_bookmark"
    // ... more values
)
```

This pattern provides type safety while maintaining JSON string serialization.

**Sources:** [lib/proto/page.go:623-665]()

### Command Structures

Commands are structs that can be sent to the browser. They implement methods for execution:

```go
// Example command structure (inferred from registry)
type PageNavigate struct {
    URL            string                  `json:"url"`
    Referrer       string                  `json:"referrer,omitempty"`
    TransitionType PageTransitionType      `json:"transitionType,omitempty"`
    FrameID        PageFrameID             `json:"frameId,omitempty"`
    // ...
}
```

Commands have a `Call(c)` method that sends the request through the CDP client and returns the result or error.

**Sources:** [lib/proto/definitions_test.go:2506-2510]()

### Event Structures

Events are structs representing notifications from the browser. They implement the `ProtoEvent()` method:

```go
// Events have a ProtoEvent() method for identification
func (e PageFrameNavigated) ProtoEvent() string {
    return "Page.frameNavigated"
}
```

Event types are registered in the type map with their full domain-qualified names.

**Sources:** [lib/proto/definitions_test.go:57-65]()

## Type Registry System

```mermaid
graph LR
    subgraph "Type Registration"
        TypesMap["types map[string]reflect.Type"]
        
        PageTypes["Page domain types<br/>Page.Frame<br/>Page.navigate<br/>Page.frameNavigated"]
        NetworkTypes["Network domain types<br/>Network.Request<br/>Network.enable<br/>Network.requestWillBeSent"]
        DOMTypes["DOM domain types<br/>DOM.Node<br/>DOM.getDocument<br/>DOM.documentUpdated"]
        
        PageTypes -->|"registered in"| TypesMap
        NetworkTypes -->|"registered in"| TypesMap
        DOMTypes -->|"registered in"| TypesMap
    end
    
    subgraph "Runtime Type Lookup"
        JSONParser["JSON Message Parser"]
        TypeName["Extract type name<br/>from JSON"]
        Lookup["types[typeName]"]
        Instance["reflect.New()<br/>Create instance"]
        
        JSONParser --> TypeName
        TypeName --> Lookup
        Lookup --> Instance
    end
    
    TypesMap -.provides.-> Lookup
```

**Diagram: Type Registry and Dynamic Type Creation**

The `types` map in `definitions.go` enables dynamic type creation from JSON messages. When a CDP message arrives, the parser extracts the type name (e.g., "Page.frameNavigated") and uses reflection to instantiate the appropriate Go struct.

```go
var types = map[string]reflect.Type{
    "Accessibility.AXValueSource":     reflect.TypeOf(AccessibilityAXValueSource{}),
    "Accessibility.AXRelatedNode":     reflect.TypeOf(AccessibilityAXRelatedNode{}),
    "Page.Frame":                      reflect.TypeOf(PageFrame{}),
    "Page.navigate":                   reflect.TypeOf(PageNavigate{}),
    "Page.frameNavigated":             reflect.TypeOf(PageFrameNavigated{}),
    // ... thousands more entries
}
```

This registry contains entries for:
- **Data type structures** (e.g., "Page.Frame")
- **Command structures** (e.g., "Page.navigate")
- **Command result structures** (e.g., "Page.navigateResult")
- **Event structures** (e.g., "Page.frameNavigated")

**Sources:** [lib/proto/definitions.go:12-13]()

## Naming Conventions

All generated types follow strict naming conventions to avoid collisions and maintain clarity:

### Domain Prefix Pattern

Every type name starts with the domain name in PascalCase:

| CDP Domain | Go Prefix | Example Types |
|------------|-----------|---------------|
| Page | `Page` | `PageFrameID`, `PageNavigate`, `PageFrameNavigated` |
| Network | `Network` | `NetworkRequestID`, `NetworkEnable`, `NetworkRequestWillBeSent` |
| DOM | `DOM` | `DOMNodeID`, `DOMGetDocument`, `DOMDocumentUpdated` |
| Audits | `Audits` | `AuditsInspectorIssue`, `AuditsEnable`, `AuditsIssueAdded` |

**Sources:** [lib/proto/page.go:13-15](), [lib/proto/audits.go:13-15]()

### Type Name Categories

```mermaid
graph TB
    TypeName["Protocol Type Name"]
    
    TypeName --> DataType["Data Type<br/>PageFrame<br/>NetworkCookie<br/>DOMNode"]
    TypeName --> Command["Command<br/>PageNavigate<br/>NetworkEnable<br/>DOMGetDocument"]
    TypeName --> CommandResult["Command Result<br/>PageNavigateResult<br/>NetworkGetCookiesResult<br/>DOMGetDocumentResult"]
    TypeName --> Event["Event<br/>PageFrameNavigated<br/>NetworkRequestWillBeSent<br/>DOMDocumentUpdated"]
    TypeName --> Enum["Enumeration<br/>PageTransitionType<br/>NetworkResourceType<br/>DOMPseudoType"]
    
    Command -->|"returns"| CommandResult
```

**Diagram: Type Name Categories in Protocol Definitions**

- **Data types**: Nouns representing entities (e.g., `PageFrame`, `NetworkRequest`)
- **Commands**: Verbs in present tense (e.g., `PageNavigate`, `NetworkEnable`)
- **Command results**: Command name + "Result" suffix (e.g., `PageNavigateResult`)
- **Events**: Past tense or state descriptions (e.g., `PageFrameNavigated`, `PageLoadEventFired`)
- **Enumerations**: Descriptive noun (e.g., `PageTransitionType`, `PageDialogType`)

**Sources:** [lib/proto/definitions.go:13-496]()

## Field Serialization

### JSON Tags and Optional Fields

All struct fields include JSON serialization tags:

```go
type AuditsAffectedCookie struct {
    // Name The following three properties uniquely identify a cookie
    Name   string `json:"name"`
    
    // Path ...
    Path   string `json:"path"`
    
    // Domain ...
    Domain string `json:"domain"`
}

type AuditsCookieIssueDetails struct {
    // Cookie (optional) ...
    Cookie *AuditsAffectedCookie `json:"cookie,omitempty"`
    
    // RawCookieLine (optional) ...
    RawCookieLine string `json:"rawCookieLine,omitempty"`
    
    // CookieWarningReasons ...
    CookieWarningReasons []AuditsCookieWarningReason `json:"cookieWarningReasons"`
}
```

**Optional field patterns:**
- Pointer types with `omitempty` tag (e.g., `*AuditsAffectedCookie`)
- String fields with `omitempty` tag
- Numeric fields may use pointers for optionality (e.g., `*float64`)

**Sources:** [lib/proto/audits.go:13-155]()

### Experimental and Deprecated Features

CDP features marked as experimental or deprecated are noted in comments:

```go
// PageAdFrameType (experimental) Indicates whether a frame has been identified as an ad.
type PageAdFrameType string

// PageNavigatorUserAgentIssueDetails (deprecated) ...
type PageNavigatorUserAgentIssueDetails struct {
    URL      string                      `json:"url"`
    Location *AuditsSourceCodeLocation   `json:"location,omitempty"`
}
```

These annotations help developers understand stability guarantees for different protocol features.

**Sources:** [lib/proto/page.go:16-17](), [lib/proto/audits.go:679-686]()

## Cross-Domain Type References

Types frequently reference types from other domains:

```mermaid
graph LR
    subgraph "Page Domain"
        PageFrame["PageFrame"]
        PageAdScriptID["PageAdScriptID"]
    end
    
    subgraph "Network Domain"
        NetworkLoaderID["NetworkLoaderID"]
        NetworkResourceType["NetworkResourceType"]
    end
    
    subgraph "Runtime Domain"
        RuntimeScriptID["RuntimeScriptID"]
        RuntimeUniqueDebuggerID["RuntimeUniqueDebuggerID"]
    end
    
    subgraph "DOM Domain"
        DOMBackendNodeID["DOMBackendNodeID"]
    end
    
    PageFrame -->|"references"| NetworkLoaderID
    PageFrame -->|"references"| NetworkResourceType
    PageAdScriptID -->|"references"| RuntimeScriptID
    PageAdScriptID -->|"references"| RuntimeUniqueDebuggerID
    
    AuditsIssue["AuditsInspectorIssueDetails"] -->|"references"| DOMBackendNodeID
```

**Diagram: Cross-Domain Type Dependencies**

For example, `PageFrame` includes a `LoaderID` field of type `NetworkLoaderID`, and `PageAdScriptID` references `RuntimeScriptID`. This creates a web of type dependencies across the entire CDP specification.

**Sources:** [lib/proto/page.go:528-573](), [lib/proto/page.go:55-62](), [lib/proto/audits.go:427-429]()

## Enumeration Value Naming

Enumeration constants follow a specific pattern:

```go
// Type name: AuditsCookieExclusionReason
const (
    // Constant name: Type + Value in PascalCase
    AuditsCookieExclusionReasonExcludeSameSiteUnspecifiedTreatedAsLax AuditsCookieExclusionReason = "ExcludeSameSiteUnspecifiedTreatedAsLax"
    AuditsCookieExclusionReasonExcludeSameSiteNoneInsecure            AuditsCookieExclusionReason = "ExcludeSameSiteNoneInsecure"
    AuditsCookieExclusionReasonExcludeSameSiteLax                     AuditsCookieExclusionReason = "ExcludeSameSiteLax"
    // ...
)
```

Pattern: `{TypeName}{EnumValue}`

The string value matches the CDP specification exactly, while the Go constant name provides type safety.

**Sources:** [lib/proto/audits.go:40-70]()

## Usage Patterns

### Sending Commands

Commands are instantiated, populated, and sent via the `Call` method:

```go
// From test file showing command usage pattern
func (t T) PageNavigate() {
    c := &Client{}
    _, err := proto.PageNavigate{}.Call(c)
    t.Nil(err)
}
```

The `Call` method takes a CDP client interface and returns typed results or errors.

**Sources:** [lib/proto/definitions_test.go:2506-2510]()

### Receiving Events

Events implement the `ProtoEvent()` method which returns their type identifier:

```go
func (t T) PageFrameNavigated() {
    e := proto.PageFrameNavigated{}
    t.Regex("", e.ProtoEvent())
}
```

The event system uses this identifier to route events to appropriate handlers.

**Sources:** [lib/proto/definitions_test.go:57-65]()

## Type Registry Lookup

The type registry enables dynamic instantiation of protocol types at runtime:

| Registry Key Format | Example | Purpose |
|---------------------|---------|---------|
| `Domain.TypeName` | `"Page.Frame"` | Data type lookup |
| `Domain.commandName` | `"Page.navigate"` | Command lookup |
| `Domain.commandNameResult` | `"Page.navigateResult"` | Command result parsing |
| `Domain.eventName` | `"Page.frameNavigated"` | Event type identification |

The registry contains over 2,000 type mappings covering all CDP domains and their associated types.

**Sources:** [lib/proto/definitions.go:12-496]()

## Complete Domain List

The protocol definitions cover all CDP domains, including:

**Core Domains:**
- Page, Network, DOM, Runtime, Debugger
- Console, Inspector, Target, Input

**Specialized Domains:**
- Accessibility, Animation, Audits, CSS
- Database, DOMDebugger, DOMSnapshot, DOMStorage
- Emulation, HeadlessExperimental
- IndexedDB, IO, LayerTree, Log, Memory
- Overlay, Performance, Security, ServiceWorker
- Storage, SystemInfo, Tracing, WebAudio, WebAuthn

Each domain provides a complete typed interface to its respective CDP functionality.

**Sources:** [lib/proto/definitions.go:13-496]()

---

# Page: Utility Features

# Utility Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [element.go](element.go)
- [element_test.go](element_test.go)
- [error.go](error.go)
- [examples_test.go](examples_test.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)
- [utils.go](utils.go)

</details>



This page provides an overview of Rod's utility features and patterns that enhance usability, developer experience, and code maintainability. These features include:

- **Must API Pattern**: Panic-on-error methods for fluent, fail-fast programming (see [9.1](#9.1))
- **Error Handling**: Structured error types and error checking patterns (see [9.2](#9.2))
- **Wait Strategies**: Smart waiting mechanisms for asynchronous browser operations (see [9.3](#9.3))
- **Development Helpers**: Debugging, tracing, and visual inspection tools (see [9.4](#9.4))
- **Resource Pooling**: Thread-safe resource management for concurrent operations (see [9.5](#9.5))

For information about the core objects (Browser, Page, Element), see [Core Concepts](#3). For input simulation features, see [User Input Simulation](#4).

---

## Must API Pattern Overview

Rod provides two parallel APIs for most operations:

```mermaid
graph LR
    UserCode["User Code"]
    
    subgraph "Standard API"
        StdMethod["page.Element(selector)"]
        StdReturn["(*Element, error)"]
    end
    
    subgraph "Must API"
        MustMethod["page.MustElement(selector)"]
        MustReturn["*Element<br/>(panics on error)"]
    end
    
    UserCode --> StdMethod
    UserCode --> MustMethod
    StdMethod --> StdReturn
    MustMethod --> MustReturn
    
    StdReturn --> ErrorCheck["if err != nil { ... }"]
    MustReturn --> FluentChain["el.MustClick()<br/>.MustWaitInvisible()"]
```

**Pattern Architecture**

```mermaid
graph TB
    subgraph "Core Implementation"
        ErrorVersion["Element.Click(button, count)<br/>returns error"]
    end
    
    subgraph "Must Wrapper Layer"
        MustVersion["Element.MustClick()<br/>panics on error"]
        GenE["genE(fail func)"]
    end
    
    subgraph "Panic Customization"
        WithPanic["Element.WithPanic(fail)<br/>custom panic handler"]
        DefaultPanic["default: panic()"]
        CustomPanic["custom: e.g., t.Fatal()"]
    end
    
    MustVersion --> GenE
    GenE --> ErrorVersion
    GenE --> CheckError["if err != nil:<br/>fail(err)"]
    
    WithPanic --> CustomPanic
    MustVersion --> DefaultPanic
    
    CheckError -.stops execution.-> DefaultPanic
    CheckError -.stops execution.-> CustomPanic
```

The Must API wraps error-returning functions with default parameters and panics on errors. This enables:

1. **Fluent chaining**: `page.MustNavigate(url).MustElement("button").MustClick()`
2. **Fail-fast behavior**: Execution stops immediately on error
3. **Reduced boilerplate**: No explicit error checking needed for prototyping

The trade-off is that Must methods catch broader categories of errors and may not be suitable for production where fine-grained error handling is required.

**Key Functions:**
- `genE(fail func)` - generates panic wrapper ([must.go:32-39]())
- `Browser.WithPanic(fail)` - custom panic handler ([must.go:43-47]())
- All `Must*` methods follow the pattern in [must.go:1-8]()

Sources: [must.go:1-47](), [examples_test.go:171-214]()

---

## Error Handling Overview

Rod defines structured error types that implement Go's `error`, `Is()`, and `Unwrap()` interfaces for precise error checking:

```mermaid
graph TB
    subgraph "Error Hierarchy"
        NotInteractableError["NotInteractableError<br/>(base error)"]
        
        InvisibleShapeError["InvisibleShapeError<br/>element not visible"]
        CoveredError["CoveredError<br/>element covered"]
        NoPointerEventsError["NoPointerEventsError<br/>pointer-events: none"]
        
        InvisibleShapeError --> NotInteractableError
        CoveredError --> NotInteractableError
        NoPointerEventsError --> NotInteractableError
    end
    
    subgraph "Other Error Types"
        ElementNotFoundError["ElementNotFoundError"]
        EvalError["EvalError<br/>(JS execution)"]
        NavigationError["NavigationError"]
        TryError["TryError<br/>(panic recovery)"]
    end
```

**Error Checking Pattern**

| Method | Use Case |
|--------|----------|
| `errors.Is(err, &rod.ElementNotFoundError{})` | Check specific error type |
| `errors.As(err, &evalErr)` | Extract error details |
| `rod.Try(func() { ... })` | Recover panics as errors |

**Common Error Types:**

- `TryError` - recovered panic ([error.go:11-30]())
- `ElementNotFoundError` - query found no elements ([error.go:56-61]())
- `EvalError` - JavaScript evaluation failed ([error.go:82-93]())
- `NavigationError` - page navigation failed ([error.go:95-105]())
- `NotInteractableError` - element cannot receive cursor events ([error.go:114-119]())

Sources: [error.go:1-194](), [examples_test.go:171-214]()

---

## Wait Strategies Overview

Rod provides intelligent waiting mechanisms that go beyond simple timeouts:

```mermaid
graph TB
    subgraph "Page-Level Waits"
        WaitLoad["WaitLoad()<br/>window.onload event"]
        WaitStable["WaitStable(d)<br/>load + network + DOM stable"]
        WaitRequestIdle["WaitRequestIdle(d)<br/>no requests for duration"]
        WaitDOMStable["WaitDOMStable(d, diff)<br/>DOM tree changes < diff%"]
        WaitIdle["WaitIdle(timeout)<br/>requestIdleCallback"]
    end
    
    subgraph "Element-Level Waits"
        WaitVisible["WaitVisible()<br/>element is visible"]
        WaitInteractable["WaitInteractable()<br/>clickable by cursor"]
        WaitStableEl["WaitStable(d)<br/>shape/position stable"]
        WaitStableRAF["WaitStableRAF()<br/>stable for 2 RAF"]
        WaitEnabled["WaitEnabled()<br/>not disabled"]
        WaitWritable["WaitWritable()<br/>not readonly"]
    end
    
    WaitStable --> WaitLoad
    WaitStable --> WaitRequestIdle
    WaitStable --> WaitDOMStable
```

**Wait Strategy Selection Guide:**

| Scenario | Strategy | Reason |
|----------|----------|--------|
| After navigation | `WaitLoad()` | Ensures DOM is ready |
| Ajax-heavy page | `WaitRequestIdle()` | Waits for network activity |
| Dynamic content | `WaitDOMStable()` | Waits for DOM mutations |
| Animation | `WaitStableRAF()` | Waits for CSS animations |
| Before click | `WaitInteractable()` | Ensures element is clickable |
| General stability | `WaitStable()` | Combines multiple signals |

**Retry and Backoff:**

All wait operations use a configurable `Sleeper` for retry logic:

```mermaid
graph LR
    DefaultSleeper["DefaultSleeper<br/>backoff: 100ms → 1s"]
    CustomSleeper["page.Sleeper(custom)"]
    NotFoundSleeper["NotFoundSleeper<br/>immediate error"]
    
    PageMethod["page.Element()"] --> DefaultSleeper
    PageMethod --> CustomSleeper
    PageMethod --> NotFoundSleeper
```

The default sleeper uses exponential backoff: `A(n) = A(n-1) * random[1.9, 2.1)`, capped at 1 second ([utils.go:76-78]()).

**Key Wait Functions:**
- `Page.WaitStable(d)` - multi-signal stability ([page.go:821-839]())
- `Page.WaitRequestIdle(d, includes, excludes, types)` - network idle ([page.go:713-778]())
- `Page.WaitDOMStable(d, diff)` - DOM change detection using LCS ([page.go:783-818]())
- `Element.WaitInteractable()` - cursor interactability check ([element.go:587-605]())

Sources: [page.go:713-860](), [element.go:519-636](), [utils.go:76-78](), [examples_test.go:311-350]()

---

## Development Helpers Overview

Rod includes several debugging and development assistance features:

```mermaid
graph TB
    subgraph "Debugging Features"
        Trace["Browser.Trace(true)<br/>log all CDP traffic"]
        SlowMotion["Browser.SlowMotion(d)<br/>delay between actions"]
        ServeMonitor["Browser.ServeMonitor(addr)<br/>live screenshot server"]
        
        Trace --> CDPLog["CDP request/response logs"]
        SlowMotion --> Delay["time.Sleep(d) per action"]
        ServeMonitor --> WebUI["HTTP server with screenshots"]
    end
    
    subgraph "Inspection Tools"
        Screenshot["Page.Screenshot()<br/>Element.Screenshot()"]
        PDF["Page.PDF()"]
        HTML["Page.HTML()<br/>Element.HTML()"]
        Describe["Element.Describe(depth, pierce)<br/>DOM node details"]
        
        Screenshot --> ImageFile["PNG/JPEG output"]
        PDF --> PDFFile["PDF document"]
    end
    
    subgraph "Context Management"
        Timeout["page.Timeout(d)"]
        WithCancel["page.WithCancel()"]
        Context["page.Context(ctx)"]
        
        Timeout --> ContextClone["cloned with timeout"]
        WithCancel --> CancelFunc["cancel function"]
        Context --> CustomCtx["custom context"]
    end
```

**Trace Types:**

The tracing system logs different operation categories ([browser.go]() defines TraceType constants):

| Trace Type | Logged Operations |
|------------|-------------------|
| `TraceTypeWait` | Wait operations (WaitLoad, WaitStable, etc.) |
| `TraceTypeInput` | User input (click, type, hover) |
| `TraceTypeNav` | Navigation events |
| `TraceTypeQuery` | Element queries |
| `TraceTypeWaitRequests` | Network request tracking |

**Development Workflow:**

1. Enable tracing: `browser.Trace(true)` or environment variable `rod=trace`
2. Add slow motion for visual debugging: `browser.SlowMotion(2 * time.Second)`
3. Use monitor server for remote debugging: `launcher.Open(browser.ServeMonitor(""))`
4. Leverage Must API for quick prototyping
5. Convert to standard API for production error handling

Sources: [examples_test.go:68-104](), [must.go:1-8](), [page.go:436-477]()

---

## Resource Pooling Overview

Rod provides a generic `Pool[T]` pattern for limiting concurrent resource usage:

```mermaid
graph TB
    subgraph "Pool Implementation"
        PoolChan["Pool[T] chan *T<br/>buffered channel"]
        NewPool["NewPool(limit)<br/>creates pool with capacity"]
        Get["Get(create func)<br/>acquire resource"]
        Put["Put(elem)<br/>release resource"]
        Cleanup["Cleanup(iteratee)<br/>clean all resources"]
    end
    
    subgraph "Usage Pattern"
        Request["Goroutine needs resource"]
        Acquire["pool.Get(create)"]
        Use["Use resource"]
        Release["defer pool.Put(elem)"]
        
        Request --> Acquire
        Acquire --> Use
        Use --> Release
    end
    
    NewPool --> PoolChan
    Get --> PoolChan
    Put --> PoolChan
    Cleanup --> PoolChan
    
    subgraph "Common Pool Types"
        PagePool["PagePool = Pool[Page]"]
        BrowserPool["BrowserPool = Pool[Browser]"]
    end
```

**Pool Mechanics:**

The `Pool[T]` is a buffered channel with capacity equal to the limit. Initially filled with `nil` values, elements are replaced with actual resources on first use:

1. `Get()` receives from channel (blocks if pool is full)
2. If received element is `nil`, create new resource
3. Use the resource
4. `Put()` sends element back to channel
5. Next `Get()` reuses the same resource

**Example Usage:**

```go
pool := rod.NewPagePool(3)  // max 3 concurrent pages

// In each goroutine:
page := pool.MustGet(func() *rod.Page {
    return browser.MustIncognito().MustPage()
})
defer pool.Put(page)

page.MustNavigate(url).MustWaitLoad()

// Cleanup when done:
pool.Cleanup(func(p *rod.Page) { p.MustClose() })
```

**Helper Functions:**
- `NewPagePool(limit)` - creates `Pool[Page]` ([utils.go:81-83]())
- `NewBrowserPool(limit)` - creates `Pool[Browser]` ([utils.go:85-87]())
- `Pool[T].Get(create)` - acquire resource ([utils.go:106-112]())
- `Pool[T].Put(elem)` - release resource ([utils.go:115-117]())
- `Pool[T].Cleanup(iteratee)` - clean all resources ([utils.go:120-130]())

Sources: [utils.go:80-130](), [examples_test.go:571-654]()

---

## Integration Example

All utility features work together in typical Rod workflows:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Pool as PagePool
    participant Page as Page (with timeout)
    participant Element as Element
    
    User->>Pool: Get(create)
    Pool-->>User: page
    
    User->>Page: Timeout(10s)
    Page-->>User: page clone
    
    User->>Page: MustNavigate(url)
    Note over Page: Uses Must API<br/>Panics on error
    
    User->>Page: WaitRequestIdle()
    Note over Page: Smart wait<br/>Network stable
    
    User->>Page: MustElement(selector)
    Note over Page: Retries with<br/>DefaultSleeper
    Page-->>User: element
    
    User->>Element: WaitInteractable()
    Note over Element: Waits until<br/>clickable
    
    User->>Element: MustClick()
    Note over Element: Scrolls, hovers,<br/>then clicks
    
    User->>Pool: Put(page)
    Note over Pool: Returns to pool<br/>for reuse
```

For detailed information on each utility feature category, see the subsection pages:
- [Must API Pattern](#9.1) - Deep dive into panic-on-error pattern
- [Error Handling](#9.2) - Complete error type reference
- [Wait Strategies](#9.3) - Wait algorithm details and tuning
- [Development Helpers](#9.4) - Debugging tools and workflows
- [Resource Pooling](#9.5) - Concurrency patterns and best practices

Sources: [must.go:1-47](), [error.go:1-194](), [utils.go:76-130](), [page.go:713-860](), [element.go:519-636](), [examples_test.go:68-654]()

---

# Page: Must API Pattern

# Must API Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_test.go](examples_test.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)
- [utils.go](utils.go)

</details>



Rod provides Must-prefixed methods that panic on error instead of returning errors. This pattern enables fluent method chaining and fail-fast behavior, reducing boilerplate in scripts and tests.

## Pattern Overview

Must methods wrap their error-returning counterparts, panicking when errors occur. Each Must method either returns a result directly or returns a chainable reference (typically `*Page` or `*Element`).

**API Comparison Diagram**

```mermaid
flowchart TD
    subgraph RegularAPI["Regular API Flow"]
        A1["page.Element(selector)"]
        A2["(*Element, error)"]
        A3{"Check error?"}
        A4["Handle error"]
        A5["Use element"]
        A1 --> A2
        A2 --> A3
        A3 -->|"err != nil"| A4
        A3 -->|"err == nil"| A5
    end
    
    subgraph MustAPI["Must API Flow"]
        B1["page.MustElement(selector)"]
        B2["*Element or panic"]
        B3["Continue chaining"]
        B1 --> B2
        B2 --> B3
    end
```

Sources: [must.go:1-8]()
</thinking>

## Core Implementation

The Must API is implemented through the `eFunc` type and `genE` generator function. Each Rod object (`Browser`, `Page`, `Element`) contains an `eFunc` field that handles panic behavior.

**eFunc Implementation Diagram**

```mermaid
flowchart TD
    A["genE(fail)"]
    B["returns eFunc"]
    C["eFunc(args...)"]
    D{"Last arg is error?"}
    E["fail(err)"]
    F["No-op"]
    
    A --> B
    B --> C
    C --> D
    D -->|"Yes"| E
    D -->|"No"| F
```

Sources: [must.go:28-39]()

The `eFunc` type is defined as:
```go
type eFunc func(args ...interface{})
```

The `genE` function creates an `eFunc` that checks if the last argument is an error and calls the provided fail function if so. This design allows customization of panic behavior through `WithPanic` methods.

Sources: [must.go:28-39]()
</old_str>
<new_str>
# Must API Pattern

Rod provides Must-prefixed methods that panic on error instead of returning errors. This pattern enables fluent method chaining and fail-fast behavior, reducing boilerplate in scripts and tests.

## Pattern Overview

Must methods wrap their error-returning counterparts, panicking when errors occur. Each Must method either returns a result directly or returns a chainable reference (typically `*Page` or `*Element`).

**API Comparison Diagram**

```mermaid
flowchart TD
    subgraph RegularAPI["Regular API Flow"]
        A1["page.Element(selector)"]
        A2["(*Element, error)"]
        A3{"Check error?"}
        A4["Handle error"]
        A5["Use element"]
        A1 --> A2
        A2 --> A3
        A3 -->|"err != nil"| A4
        A3 -->|"err == nil"| A5
    end
    
    subgraph MustAPI["Must API Flow"]
        B1["page.MustElement(selector)"]
        B2["*Element or panic"]
        B3["Continue chaining"]
        B1 --> B2
        B2 --> B3
    end
```

Sources: [must.go:1-8]()

## Core Implementation

The Must API is implemented through the `eFunc` type and `genE` generator function. Each Rod object (`Browser`, `Page`, `Element`) contains an `e eFunc` field that handles panic behavior.

**eFunc Implementation Diagram**

```mermaid
flowchart TD
    genE["genE(fail func(interface{}))"]
    eFunc["returns eFunc"]
    call["eFunc(args ...interface{})"]
    check{"args[len-1]\nis error?"}
    panic["fail(err)"]
    noop["Return"]
    
    genE --> eFunc
    eFunc --> call
    call --> check
    check -->|"Yes"| panic
    check -->|"No"| noop
    
    style genE fill:#f9f9f9
    style eFunc fill:#f9f9f9
    style call fill:#f9f9f9
```

Type definition at [must.go:28]():
```go
type eFunc func(args ...interface{})
```

The `genE` function at [must.go:32-39]() creates an `eFunc` that inspects the last argument:
```go
func genE(fail func(interface{})) eFunc {
    return func(args ...interface{}) {
        err, ok := args[len(args)-1].(error)
        if ok {
            fail(err)
        }
    }
}
```

The `e` field is present in:
- `Browser` struct - handles browser-level Must method errors
- `Page` struct at [page.go:48]() - handles page-level Must method errors  
- `Element` struct - handles element-level Must method errors

This design allows customization of panic behavior through `WithPanic` methods.

Sources: [must.go:28-39](), [page.go:48]()

## Must Method Implementation Pattern

Each Must method follows a three-step pattern: call the regular method, pass results to `e()`, return the value.

```mermaid
flowchart TD
    MustMethod["MustElement(selector string)"]
    CallRegular["el, err := p.Element(selector)"]
    CallE["p.e(err)"]
    CheckErr{"err != nil?"}
    Panic["panic(err)"]
    Return["return el"]
    
    MustMethod --> CallRegular
    CallRegular --> CallE
    CallE --> CheckErr
    CheckErr -->|"Yes"| Panic
    CheckErr -->|"No"| Return
    
    style MustMethod fill:#f9f9f9
    style CallE fill:#f9f9f9
```

Example from [must.go:580-585]():
```go
func (p *Page) MustElement(selector string) *Element {
    el, err := p.Element(selector)
    p.e(err)  // Calls genE'd function, panics if err != nil
    return el
}
```

The `p.e(err)` call is key: it receives the error as its last argument, and the `eFunc` implementation checks if it's non-nil. If so, it invokes the fail function (default: `panic`).

Sources: [must.go:28-39](), [must.go:580-585]()

## Must vs Regular Methods

Must methods provide simplified versions with default parameters and automatic panic on error. They enable method chaining by returning the receiver object.

| Regular Method | Must Method | Key Differences |
|---------------|-------------|-----------------|
| `Element(selector) (*Element, error)` | `MustElement(selector) *Element` | Returns element or panics |
| `Screenshot(fullPage bool, req *proto.PageCaptureScreenshot) ([]byte, error)` | `MustScreenshot(toFile ...string) []byte` | `fullPage=false`, optional file save |
| `WaitStable(d time.Duration) error` | `MustWaitStable() *Page` | `d=1s`, returns `*Page` for chaining |
| `Click(button proto.InputMouseButton, clickCount int) error` | `MustClick() *Element` | `button=Left`, `clickCount=1`, returns `*Element` |

Sources: [must.go:580-585](), [must.go:365-372](), [must.go:449-453](), [must.go:773-777]()

## Must Methods by Object Type

### Browser Must Methods

Browser-level operations with simplified error handling. All methods are defined in [must.go:49-155]().

**Key Browser Must Methods**

```mermaid
flowchart LR
    Browser["*Browser"]
    Connect["MustConnect()\n→ *Browser"]
    Page["MustPage(url)\n→ *Page"]
    Incognito["MustIncognito()\n→ *Browser"]
    IgnoreCert["MustIgnoreCertErrors()\n→ *Browser"]
    Cookies["MustGetCookies()\nMustSetCookies()"]
    Download["MustWaitDownload()\n→ func() []byte"]
    
    Browser --> Connect
    Browser --> Page
    Browser --> Incognito
    Browser --> IgnoreCert
    Browser --> Cookies
    Browser --> Download
    
    style Browser fill:#f9f9f9
```

Common browser Must methods with their signatures:

| Method | Signature | Regular Counterpart | Source |
|--------|-----------|---------------------|--------|
| `MustConnect` | `() *Browser` | `Connect() error` | [must.go:49-53]() |
| `MustPage` | `(url ...string) *Page` | `Page(proto.TargetCreateTarget) (*Page, error)` | [must.go:67-73]() |
| `MustIncognito` | `() *Browser` | `Incognito() (*Browser, error)` | [must.go:60-65]() |
| `MustIgnoreCertErrors` | `(enable bool) *Browser` | `IgnoreCertErrors(bool) error` | [must.go:95-99]() |
| `MustGetCookies` | `() []*proto.NetworkCookie` | `GetCookies() ([]*proto.NetworkCookie, error)` | [must.go:101-106]() |
| `MustSetCookies` | `(...*proto.NetworkCookie) *Browser` | `SetCookies([]*proto.NetworkCookieParam) error` | [must.go:108-117]() |
| `MustWaitDownload` | `() func() []byte` | `WaitDownload(string) func() *proto.BrowserDownloadWillBegin` | [must.go:119-133]() |
| `MustHandleAuth` | `(username, password string) func()` | `HandleAuth(string, string) func() error` | [must.go:89-93]() |

Sources: [must.go:49-155]()

### Page Must Methods

Page-level operations for navigation, DOM querying, and page state. All methods are defined in [must.go:172-627]().

**Key Page Must Methods**

```mermaid
flowchart TD
    Page["*Page"]
    
    subgraph Navigation["Navigation Methods"]
        Nav["MustNavigate(url string)\n→ *Page"]
        Reload["MustReload()\n→ *Page"]
        Back["MustNavigateBack()\n→ *Page"]
        Forward["MustNavigateForward()\n→ *Page"]
    end
    
    subgraph Querying["Element Querying"]
        Elem["MustElement(selector string)\n→ *Element"]
        ElemX["MustElementX(xpath string)\n→ *Element"]
        ElemR["MustElementR(sel, regex string)\n→ *Element"]
        Elems["MustElements(selector string)\n→ Elements"]
    end
    
    subgraph Waiting["Waiting Methods"]
        WaitLoad["MustWaitLoad()\n→ *Page"]
        WaitStable["MustWaitStable()\n→ *Page"]
        WaitIdle["MustWaitIdle()\n→ *Page"]
        WaitReqIdle["MustWaitRequestIdle(...excludes)\n→ func()"]
    end
    
    subgraph Capture["Capture Methods"]
        Screenshot["MustScreenshot(...toFile)\n→ []byte"]
        FullPage["MustScreenshotFullPage(...toFile)\n→ []byte"]
        PDF["MustPDF(...toFile)\n→ []byte"]
    end
    
    subgraph Eval["Evaluation Methods"]
        Eval["MustEval(js string, params...)\n→ gson.JSON"]
        Wait["MustWait(js string, params...)\n→ *Page"]
        Evaluate["MustEvaluate(*EvalOptions)\n→ *proto.RuntimeRemoteObject"]
    end
    
    Page --> Navigation
    Page --> Querying
    Page --> Waiting
    Page --> Capture
    Page --> Eval
    
    style Page fill:#f9f9f9
```

Key method categories with signatures:

**Navigation** ([must.go:230-263]()):
- `MustNavigate(url string) *Page` - Navigate to URL
- `MustReload() *Page` - Reload current page
- `MustNavigateBack() *Page` - Navigate back in history
- `MustNavigateForward() *Page` - Navigate forward in history

**Element Querying** ([must.go:580-627]()):
- `MustElement(selector string) *Element` - Query by CSS selector
- `MustElementX(xPath string) *Element` - Query by XPath
- `MustElementR(selector, jsRegex string) *Element` - Query with regex text matching
- `MustElements(selector string) Elements` - Query all matching elements
- `MustElementsByJS(js string, params ...interface{}) Elements` - Query with custom JS

**Waiting** ([must.go:427-459]()):
- `MustWaitLoad() *Page` - Wait for `window.onload` event
- `MustWaitStable() *Page` - Wait for DOM, network, and load stability (1s)
- `MustWaitIdle() *Page` - Wait for `requestIdleCallback`
- `MustWaitRequestIdle(excludes ...string) func()` - Wait for network idle (300ms)
- `MustWaitDOMStable() *Page` - Wait for DOM changes to settle (1s)

**Capture** ([must.go:365-415]()):
- `MustScreenshot(toFile ...string) []byte` - Capture viewport screenshot
- `MustScreenshotFullPage(toFile ...string) []byte` - Capture full page screenshot
- `MustScrollScreenshot(toFile ...string) []byte` - Capture scrolling screenshot
- `MustPDF(toFile ...string) []byte` - Generate PDF

**Evaluation** ([must.go:486-517]()):
- `MustEval(js string, params ...interface{}) gson.JSON` - Evaluate JS and return value
- `MustEvaluate(opts *EvalOptions) *proto.RuntimeRemoteObject` - Evaluate with options
- `MustWait(js string, params ...interface{}) *Page` - Wait until JS returns true

Sources: [must.go:172-627]()

### Element Must Methods

Element-level operations for interaction and property access. All methods are defined in [must.go:726-1164]().

**Key Element Must Methods**

```mermaid
flowchart TD
    Element["*Element"]
    
    subgraph Interaction["Interaction Methods"]
        Click["MustClick()\n→ *Element"]
        DblClick["MustDoubleClick()\n→ *Element"]
        Input["MustInput(text string)\n→ *Element"]
        Type["MustType(...keys)\n→ *Element"]
        Tap["MustTap()\n→ *Element"]
        Hover["MustHover()\n→ *Element"]
    end
    
    subgraph Properties["Property Methods"]
        Text["MustText()\n→ string"]
        HTML["MustHTML()\n→ string"]
        Attr["MustAttribute(name)\n→ *string"]
        Prop["MustProperty(name)\n→ gson.JSON"]
        Visible["MustVisible()\n→ bool"]
    end
    
    subgraph Waiting["Waiting Methods"]
        WaitVis["MustWaitVisible()\n→ *Element"]
        WaitInvis["MustWaitInvisible()\n→ *Element"]
        WaitEnable["MustWaitEnabled()\n→ *Element"]
        WaitStable["MustWaitStable()\n→ *Element"]
        WaitLoad["MustWaitLoad()\n→ *Element"]
    end
    
    subgraph Traversal["Traversal Methods"]
        Elem["MustElement(sel)\n→ *Element"]
        Parent["MustParent()\n→ *Element"]
        Next["MustNext()\n→ *Element"]
        Previous["MustPrevious()\n→ *Element"]
        Elems["MustElements(sel)\n→ Elements"]
    end
    
    Element --> Interaction
    Element --> Properties
    Element --> Waiting
    Element --> Traversal
    
    style Element fill:#f9f9f9
```

Key method categories with signatures:

**Interaction** ([must.go:755-860]()):
- `MustClick() *Element` - Click with left button, count=1. Wraps `Click(proto.InputMouseButtonLeft, 1)`
- `MustDoubleClick() *Element` - Double-click with left button. Wraps `Click(proto.InputMouseButtonLeft, 2)`
- `MustInput(text string) *Element` - Input text into element
- `MustType(keys ...input.Key) *Element` - Type keys (supports modifiers)
- `MustTap() *Element` - Tap element (touch simulation)
- `MustHover() *Element` - Move mouse over element
- `MustFocus() *Element` - Focus the element
- `MustScrollIntoView() *Element` - Scroll element into view

**Properties** ([must.go:869-928]()):
- `MustText() string` - Get element text content
- `MustHTML() string` - Get element outer HTML
- `MustAttribute(name string) *string` - Get element attribute (returns nil if not present)
- `MustProperty(name string) gson.JSON` - Get element JS property
- `MustVisible() bool` - Check if element is visible
- `MustDisabled() bool` - Check if element is disabled
- `MustMatches(selector string) bool` - Check if element matches selector

**Waiting** ([must.go:930-970]()):
- `MustWaitLoad() *Element` - Wait for element load event
- `MustWaitStable() *Element` - Wait for element position/size stability (300ms)
- `MustWaitVisible() *Element` - Wait until element is visible
- `MustWaitInvisible() *Element` - Wait until element is invisible
- `MustWaitEnabled() *Element` - Wait until element is enabled
- `MustWaitWritable() *Element` - Wait until element is writable
- `MustWaitInteractable() *Element` - Wait until element is interactable

**Traversal** ([must.go:1046-1121]()):
- `MustElement(selector string) *Element` - Find child element by CSS selector
- `MustElementX(xpath string) *Element` - Find child element by XPath
- `MustElements(selector string) Elements` - Find all child elements
- `MustParent() *Element` - Get parent element
- `MustNext() *Element` - Get next sibling element
- `MustPrevious() *Element` - Get previous sibling element
- `MustParents(selector string) Elements` - Get all matching ancestor elements

Sources: [must.go:726-1164]()

## Customizing Panic Behavior

The `WithPanic` method allows customizing how Must methods handle errors. Available on `Browser`, `Page`, and `Element`, it returns a clone with a custom fail function.

**WithPanic Implementation**

```mermaid
flowchart TD
    Original["Original Object\n(Browser/Page/Element)"]
    WithPanic["WithPanic(fail func(interface{}))"]
    Clone["Clone Object\n(shallow copy)"]
    GenE["genE(fail)"]
    NewE["clone.e = eFunc"]
    Return["return &clone"]
    
    Original --> WithPanic
    WithPanic --> Clone
    Clone --> GenE
    GenE --> NewE
    NewE --> Return
    
    Note["Note: fail must stop goroutine\nimmediately (panic or runtime.Goexit)"]
    
    style WithPanic fill:#f9f9f9
    style GenE fill:#f9f9f9
```

The fail function must immediately stop goroutine execution (e.g., `panic` or `runtime.Goexit`).

**Implementation Examples**

Browser at [must.go:42-47]():
```go
func (b *Browser) WithPanic(fail func(interface{})) *Browser {
    n := *b      // Shallow copy
    n.e = genE(fail)
    return &n
}
```

Page at [must.go:172-178]():
```go
func (p *Page) WithPanic(fail func(interface{})) *Page {
    n := *p      // Shallow copy
    n.e = genE(fail)
    return &n
}
```

Element at [must.go:726-732]():
```go
func (el *Element) WithPanic(fail func(interface{})) *Element {
    n := *el     // Shallow copy
    n.e = genE(fail)
    return &n
}
```

**Usage Example**

```go
// Customize panic for test framework
page := page.WithPanic(func(v interface{}) {
    t.Fatalf("Operation failed: %v", v)
})

// All Must methods on this page now use custom fail function
page.MustElement("button").MustClick()
```

Sources: [must.go:42-47](), [must.go:172-178](), [must.go:726-732]()

## The Try Function

Rod provides `Try(fn)` to safely execute code that may panic, converting panics into `*TryError`.

**Try Function Flow**

```mermaid
flowchart TD
    Try["Try(fn)"]
    Defer["defer recover()"]
    Execute["fn()"]
    Recover{"Panic?"}
    Return["return nil"]
    TryError["return &TryError"]
    
    Try --> Defer
    Try --> Execute
    Execute --> Recover
    Recover -->|"No"| Return
    Recover -->|"Yes"| TryError
```

Usage pattern:
```go
err := rod.Try(func() {
    page.MustElement("button").MustClick()
})
if err != nil {
    // Handle error from Must methods
}
```

Sources: [utils.go:184-194](), [examples_test.go:193-196]()

## When to Use Must vs Regular API

### Use Must API For:

1. **Scripts and automation tools** - Quick iteration, fail-fast on errors
2. **Test code** - Immediate test failure on unexpected errors
3. **Prototyping** - Reduced boilerplate during development
4. **Simple workflows** - Where operations are expected to succeed

### Use Regular API For:

1. **Production services** - Granular error handling and recovery
2. **Complex error scenarios** - Where different errors need different handling
3. **Graceful degradation** - Where failures shouldn't crash the process
4. **Library code** - Where callers should handle errors

**Usage Pattern Comparison**

```mermaid
flowchart TD
    subgraph Script["Quick Script Pattern"]
        S1["browser.MustPage(url)"]
        S2["MustElement('button')"]
        S3["MustClick()"]
        S4["MustWaitLoad()"]
        S1 --> S2 --> S3 --> S4
    end
    
    subgraph Production["Production Pattern"]
        P1["browser.Page(...)"]
        P2["Check error"]
        P3["page.Element('button')"]
        P4["Check error"]
        P5["el.Click(...)"]
        P6["Check error"]
        P1 --> P2 --> P3 --> P4 --> P5 --> P6
    end
```

Sources: [examples_test.go:24-63](), [examples_test.go:168-214]()

## Method Chaining

Must methods enable fluent chaining by returning the receiver object or next object in the chain.

**Chaining Flow Diagram**

```mermaid
flowchart LR
    Browser["browser.MustPage(url)"]
    Page["*Page"]
    Navigate["MustNavigate(url2)"]
    Page2["*Page"]
    Element["MustElement(selector)"]
    El["*Element"]
    Click["MustClick()"]
    El2["*Element"]
    
    Browser --> Page
    Page --> Navigate
    Navigate --> Page2
    Page2 --> Element
    Element --> El
    El --> Click
    Click --> El2
```

Example chaining patterns:

**Page-level chaining:**
```go
page.MustNavigate("https://example.com").
    MustWaitLoad().
    MustScreenshot("page.png")
```

**Element-level chaining:**
```go
page.MustElement("input[name=username]").
    MustInput("admin").
    MustElement("input[name=password]").
    MustInput("pass").
    MustElement("button[type=submit]").
    MustClick()
```

**Mixed chaining:**
```go
browser.MustPage("https://example.com").
    MustElement("button").
    MustClick().
    MustWaitLoad()
```

Return type patterns:
- Methods modifying state return receiver: `*Page`, `*Element`
- Terminal methods return data: `string`, `[]byte`, `bool`
- Creation methods return new objects: `*Page`, `*Element`

Sources: [must.go:230-234](), [must.go:773-777](), [must.go:580-585](), [examples_test.go:32-42]()

## Additional Must Types

Rod provides Must methods for other types beyond Browser, Page, and Element.

### Mouse Must Methods

Defined at [must.go:649-677]():

```go
func (m *Mouse) MustMoveTo(x, y float64) *Mouse
func (m *Mouse) MustScroll(x, y float64) *Mouse
func (m *Mouse) MustDown(button proto.InputMouseButton) *Mouse
func (m *Mouse) MustUp(button proto.InputMouseButton) *Mouse
func (m *Mouse) MustClick(button proto.InputMouseButton) *Mouse
```

### Keyboard Must Methods

Defined at [must.go:679-683]():

```go
func (k *Keyboard) MustType(key ...input.Key) *Keyboard
```

### Touch Must Methods  

Defined at [must.go:696-724]():

```go
func (t *Touch) MustStart(points ...*proto.InputTouchPoint) *Touch
func (t *Touch) MustMove(points ...*proto.InputTouchPoint) *Touch
func (t *Touch) MustEnd() *Touch
func (t *Touch) MustCancel() *Touch
func (t *Touch) MustTap(x, y float64) *Touch
```

### KeyActions Must Methods

Defined at [must.go:685-688]():

```go
func (ka *KeyActions) MustDo()
```

### RaceContext Must Methods

Defined at [must.go:629-647]():

```go
func (rc *RaceContext) MustElementByJS(js string, params []interface{}) *RaceContext
func (rc *RaceContext) MustHandle(callback func(*Element)) *RaceContext
func (rc *RaceContext) MustDo() *Element
```

### HijackRouter Must Methods

Defined at [must.go:1123-1143]():

```go
func (r *HijackRouter) MustAdd(pattern string, handler func(*Hijack)) *HijackRouter
func (r *HijackRouter) MustRemove(pattern string) *HijackRouter
func (r *HijackRouter) MustStop()
func (h *Hijack) MustLoadResponse()
```

### Pages Must Methods

Defined at [must.go:142-170]():

```go
func (ps Pages) MustFind(selector string) *Page
func (ps Pages) MustFindByURL(regex string) *Page
```

### Pool Must Methods

Defined at [must.go:1165-1172]():

```go
func (p Pool[T]) MustGet(create func() *T) *T
```

Sources: [must.go:142-170](), [must.go:629-688](), [must.go:696-724](), [must.go:1123-1172]()

## Best Practices

### Recovery Strategy

Use `rod.Try()` or `defer/recover` at appropriate boundaries:

```go
// Using rod.Try
err := rod.Try(func() {
    page.MustElement("button").MustClick()
})

// Using defer/recover
defer func() {
    if r := recover(); r != nil {
        log.Printf("Automation failed: %v", r)
    }
}()
page.MustElement("button").MustClick()
```

### API Selection Guidelines

| Context | Recommendation | Reason |
|---------|---------------|---------|
| Scripts | Must API | Concise, fail-fast |
| Tests | Must API | Clear failure points |
| Production | Regular API | Graceful error handling |
| Libraries | Regular API | Caller controls errors |
| Prototyping | Must API | Faster iteration |

### Combining Both APIs

Mix Must and regular methods based on error handling needs:

```go
// Use regular API where errors are expected
el, err := page.Element("optional-element")
if err != nil {
    // Handle missing element gracefully
    return
}

// Use Must API for expected operations
el.MustClick()
page.MustWaitLoad()
```

### WithPanic for Testing

Customize panic behavior for test frameworks:

```go
page := page.WithPanic(func(v interface{}) {
    t.Fatalf("Rod operation failed: %v", v)
})
```

Sources: [examples_test.go:168-214](), [utils.go:184-194]()

## Code Comparison Examples

### Example 1: Basic Navigation and Interaction

**Regular API:**
```go
page, err := browser.Page(proto.TargetCreateTarget{URL: "https://example.com"})
if err != nil {
    return err
}
err = page.Navigate("https://example.com/login")
if err != nil {
    return err
}
el, err := page.Element("input[name=username]")
if err != nil {
    return err
}
err = el.Input("admin")
if err != nil {
    return err
}
err = el.Click(proto.InputMouseButtonLeft, 1)
if err != nil {
    return err
}
```

**Must API:**
```go
browser.MustPage("https://example.com").
    MustNavigate("https://example.com/login").
    MustElement("input[name=username]").
    MustInput("admin").
    MustClick()
```

The Must version is 80% less code and reads more fluently.

Sources: [must.go:67-73](), [must.go:230-234](), [must.go:580-585](), [must.go:832-836](), [must.go:773-777]()

### Example 2: With Error Recovery

**Using rod.Try:**
```go
err := rod.Try(func() {
    page.MustElement("#search").
        MustInput("query").
        MustType(input.Enter)
    page.MustWaitLoad()
})
if err != nil {
    log.Printf("Search failed: %v", err)
}
```

The `Try` function at [utils.go:184-194]() catches panics and converts them to `*TryError`.

**Using defer/recover:**
```go
defer func() {
    if r := recover(); r != nil {
        log.Printf("Automation failed: %v", r)
    }
}()

page.MustElement("#search").
    MustInput("query").
    MustType(input.Enter)
page.MustWaitLoad()
```

Sources: [utils.go:184-194](), [examples_test.go:193-196]()

### Example 3: Real-World Pattern from Examples

From [examples_test.go:24-63](), a complete automation script:

```go
browser := rod.New().MustConnect()
defer browser.MustClose()

page := browser.MustPage("https://github.com").MustWaitStable()

// Trigger search with hotkey
page.Keyboard.MustType(input.Slash)

// Input and search
page.MustElement("#query-builder-test").MustInput("git").MustType(input.Enter)

// Get result text
text := page.MustElementR("span", "most widely used").MustText()
fmt.Println(text)

// Query multiple elements
fmt.Println("Found", len(page.MustElements("input")), "input elements")

// Eval JavaScript
page.MustEval(`() => console.log("hello world")`)

// Eval with parameters
result := page.MustEval(`(a, b) => a + b`, 1, 2).Int()
fmt.Println("1 + 2 =", result)
```

This example shows the fluent chaining and fail-fast behavior of the Must API in a complete workflow.

Sources: [examples_test.go:24-63](), [must.go:49-53](), [must.go:67-73](), [must.go:580-585](), [must.go:486-491]()

## Summary

The Must API Methods in Rod provide a convenient, concise alternative to the regular error-returning methods. They are particularly useful for scripts, tests, and situations where you want to prioritize code readability over fine-grained error handling. By understanding when and how to use these methods, you can write more expressive browser automation code while still maintaining control over error handling through strategic use of panic recovery.

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [element.go](element.go)
- [element_test.go](element_test.go)
- [error.go](error.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)

</details>



This document describes the error handling system in Rod, including custom error types, error hierarchies, and error handling patterns. For information about the Must API pattern that uses panics instead of error returns, see [9.1](#9.1). For information about handling authentication errors specifically, see [5.2](#5.2).

## Overview

Rod provides two primary error handling approaches:

1. **Standard error returns**: Methods return `error` as the last return value following Go conventions
2. **Must* API pattern**: Methods prefixed with `Must` that panic on errors instead of returning them

The library defines multiple custom error types that implement Go's standard error interfaces (`Error()`, `Is()`, `Unwrap()`) to enable type-based error detection and wrapping.

Sources: [error.go:1-194](), [must.go:1-40]()

## Error Type Hierarchy

Rod defines specialized error types for different failure scenarios. The error types follow a hierarchical structure where some errors wrap others to indicate relationships.

```mermaid
graph TB
    Error["error interface"]
    
    TryError["TryError<br/>Panic recovery wrapper"]
    EvalError["EvalError<br/>JavaScript evaluation failure"]
    NavigationError["NavigationError<br/>Page navigation failure"]
    
    ElementErrors["Element Query Errors"]
    ExpectElementError["ExpectElementError<br/>JS returned non-element"]
    ExpectElementsError["ExpectElementsError<br/>JS returned non-array"]
    ElementNotFoundError["ElementNotFoundError<br/>Element not found"]
    ObjectNotFoundError["ObjectNotFoundError<br/>Remote object not found"]
    
    InteractionErrors["Element Interaction Errors"]
    NotInteractableError["NotInteractableError<br/>Cannot interact with element"]
    InvisibleShapeError["InvisibleShapeError<br/>No visible shape"]
    CoveredError["CoveredError<br/>Element covered by another"]
    NoPointerEventsError["NoPointerEventsError<br/>pointer-events: none"]
    
    PageErrors["Page Errors"]
    PageCloseCanceledError["PageCloseCanceledError<br/>beforeunload canceled close"]
    PageNotFoundError["PageNotFoundError<br/>Cannot find page"]
    
    DOMErrors["DOM Errors"]
    NoShadowRootError["NoShadowRootError<br/>Element has no shadow root"]
    
    Error --> TryError
    Error --> EvalError
    Error --> NavigationError
    Error --> ElementErrors
    Error --> InteractionErrors
    Error --> PageErrors
    Error --> DOMErrors
    
    ElementErrors --> ExpectElementError
    ElementErrors --> ExpectElementsError
    ElementErrors --> ElementNotFoundError
    ElementErrors --> ObjectNotFoundError
    
    InteractionErrors --> NotInteractableError
    NotInteractableError --> InvisibleShapeError
    NotInteractableError --> CoveredError
    NotInteractableError --> NoPointerEventsError
    
    PageErrors --> PageCloseCanceledError
    PageErrors --> PageNotFoundError
    
    DOMErrors --> NoShadowRootError
```

**Error Wrapping Relationships:**
- `InvisibleShapeError`, `CoveredError`, and `NoPointerEventsError` all unwrap to `NotInteractableError`
- `TryError` unwraps to the underlying error if it's an error type, otherwise creates a new error

Sources: [error.go:1-194]()

## Error Type Definitions

### Core Error Types

| Error Type | Purpose | Key Fields |
|------------|---------|------------|
| `TryError` | Wraps panicked values with stack traces | `Value interface{}`, `Stack string` |
| `EvalError` | JavaScript evaluation failures | `*proto.RuntimeExceptionDetails` |
| `NavigationError` | Page navigation failures | `Reason string` |
| `PageCloseCanceledError` | Page close canceled by beforeunload | None |

Sources: [error.go:11-112]()

### Element Query Errors

| Error Type | Purpose | Key Fields |
|------------|---------|------------|
| `ExpectElementError` | JS returned non-element object | `*proto.RuntimeRemoteObject` |
| `ExpectElementsError` | JS returned non-array of elements | `*proto.RuntimeRemoteObject` |
| `ElementNotFoundError` | Cannot find element | None |
| `ObjectNotFoundError` | Cannot find remote object | `*proto.RuntimeRemoteObject` |

Sources: [error.go:32-81]()

### Element Interaction Errors

The `NotInteractableError` hierarchy represents scenarios where user interaction cannot proceed:

```mermaid
graph LR
    NotInteractableError["NotInteractableError<br/>Base interaction error"]
    
    InvisibleShapeError["InvisibleShapeError<br/>Element has no visible shape<br/>or is outside viewport"]
    
    CoveredError["CoveredError<br/>Element covered by<br/>another element"]
    
    NoPointerEventsError["NoPointerEventsError<br/>CSS pointer-events: none"]
    
    InvisibleShapeError -->|"Unwrap()"| NotInteractableError
    CoveredError -->|"Unwrap()"| NotInteractableError
    NoPointerEventsError -->|"Unwrap()"| NotInteractableError
```

| Error Type | When It Occurs | Contains |
|------------|----------------|----------|
| `NotInteractableError` | Generic interaction failure | None |
| `InvisibleShapeError` | Element has no visible shape or is outside viewport | `*Element` |
| `CoveredError` | Element covered by another element at click point | `*Element` (the covering element) |
| `NoPointerEventsError` | Element has CSS `pointer-events: none` | `*Element` |

Sources: [error.go:114-174](), [element.go:143-192]()

### DOM Structure Errors

| Error Type | Purpose | Key Fields |
|------------|---------|------------|
| `NoShadowRootError` | Element has no shadow root | `*Element` |
| `PageNotFoundError` | Cannot find page | None |

Sources: [error.go:175-194]()

## Error Interface Implementations

All custom error types implement the standard Go error interfaces:

```mermaid
graph TB
    CustomError["Rod Custom Error Type"]
    
    ErrorMethod["Error() string<br/>Returns human-readable message"]
    IsMethod["Is(err error) bool<br/>Enables errors.Is() comparison"]
    UnwrapMethod["Unwrap() error<br/>Enables error chain traversal"]
    
    CustomError --> ErrorMethod
    CustomError --> IsMethod
    CustomError -.optionally.-> UnwrapMethod
```

**Implementation Pattern:**

```go
// Error() provides the error message
func (e *NavigationError) Error() string {
    return "navigation failed: " + e.Reason
}

// Is() enables errors.Is() type checking
func (e *NavigationError) Is(err error) bool { 
    _, ok := err.(*NavigationError)
    return ok 
}

// Unwrap() enables error chain traversal (when applicable)
func (e *InvisibleShapeError) Unwrap() error {
    return &NotInteractableError{}
}
```

Sources: [error.go:17-30](), [error.go:87-93](), [error.go:134-137]()

## Must API Error Handling

The Must* API pattern converts errors into panics, enabling fluent method chaining without explicit error handling.

### eFunc Pattern

The `eFunc` type wraps a panic function and checks if the last argument is an error:

```mermaid
graph LR
    MethodCall["Method Call<br/>e.g., page.Navigate(url)"]
    eFunc["eFunc<br/>genE(fail)"]
    CheckError{"Last arg<br/>is error?"}
    Panic["Call fail()<br/>Panic/Goexit"]
    Continue["Continue execution"]
    
    MethodCall -->|"returns (value, error)"| eFunc
    eFunc --> CheckError
    CheckError -->|Yes| Panic
    CheckError -->|No| Continue
```

**Implementation:**
- `eFunc` is generated by `genE(fail func(interface{}))`
- The `fail` function must stop goroutine execution (e.g., `panic` or `runtime.Goexit`)
- Each Rod type (Browser, Page, Element) has an `e` field of type `eFunc`

Sources: [must.go:27-39]()

### WithPanic Pattern

Rod types provide `WithPanic()` methods to customize panic behavior:

```mermaid
graph TB
    Original["Original Instance<br/>(Browser/Page/Element)"]
    WithPanic["WithPanic(fail func(interface{}))"]
    Clone["Cloned Instance<br/>with custom eFunc"]
    
    Original --> WithPanic
    WithPanic --> Clone
    
    DefaultPanic["Default: utils.E()<br/>Panics with error"]
    CustomPanic["Custom: e.g., t.Fatal()<br/>Test framework integration"]
    
    WithPanic -.default.-> DefaultPanic
    WithPanic -.custom.-> CustomPanic
```

**Usage Examples:**

| Context | Panic Function | Purpose |
|---------|---------------|---------|
| Production | `panic(err)` | Default, stops goroutine |
| Testing | `t.Fatal(err)` | Fails test immediately |
| Testing | `runtime.Goexit()` | Exits goroutine without panic |

Sources: [must.go:41-47](), [must.go:172-178](), [must.go:726-732]()

### Must* Method Pattern

Must* methods wrap standard methods with fixed default arguments and panic on errors:

```mermaid
graph LR
    MustMethod["MustClick()<br/>No arguments"]
    StandardMethod["Click(button, count)<br/>Returns error"]
    DefaultArgs["Default: Left button, 1 click"]
    eFunc["e(err)<br/>Panic if error"]
    
    MustMethod --> DefaultArgs
    DefaultArgs --> StandardMethod
    StandardMethod --> eFunc
```

**Common Must* Examples:**

| Must* Method | Standard Method | Default Behavior |
|--------------|-----------------|------------------|
| `MustClick()` | `Click(button, count)` | Left button, single click |
| `MustNavigate(url)` | `Navigate(url)` | Panics on error |
| `MustElement(selector)` | `Element(selector)` | Panics if not found |
| `MustWaitLoad()` | `WaitLoad()` | Panics on timeout |

Sources: [must.go:773-777](), [must.go:230-234](), [must.go:580-585](), [must.go:455-459]()

## Standard Error Handling

Standard methods return errors following Go conventions, allowing explicit error handling.

### Error Return Pattern

```mermaid
graph TB
    MethodCall["Method Call<br/>result, err := page.Navigate(url)"]
    CheckErr{"err != nil?"}
    HandleErr["Handle Error<br/>log, retry, return, etc."]
    UseResult["Use result"]
    
    MethodCall --> CheckErr
    CheckErr -->|Yes| HandleErr
    CheckErr -->|No| UseResult
```

**Common Pattern:**

```go
// Standard error handling
page, err := browser.Page(proto.TargetCreateTarget{URL: url})
if err != nil {
    return nil, fmt.Errorf("failed to create page: %w", err)
}

// Navigation with error check
err = page.Navigate(url)
if err != nil {
    var navErr *rod.NavigationError
    if errors.As(err, &navErr) {
        log.Printf("Navigation failed: %s", navErr.Reason)
    }
    return err
}
```

Sources: [page.go:172-191](), [browser_test.go:numerous examples]()

## Error Detection and Comparison

Rod errors support Go 1.13+ error inspection using `errors.Is()` and `errors.As()`.

### Using errors.Is()

Check if an error is of a specific type or wraps that type:

```mermaid
graph LR
    Error["Received Error"]
    ErrorsIs["errors.Is(err, &TargetErr{})"]
    TargetCheck{"Matches or<br/>unwraps to<br/>TargetErr?"}
    True["Returns true"]
    False["Returns false"]
    
    Error --> ErrorsIs
    ErrorsIs --> TargetCheck
    TargetCheck -->|Yes| True
    TargetCheck -->|No| False
```

**Example:**

```go
_, err := element.Interactable()
if errors.Is(err, &rod.NotInteractableError{}) {
    // Handle any NotInteractableError, including wrapped types
}

// Specific wrapped error
if errors.Is(err, &rod.CoveredError{}) {
    // Element is covered by another element
}
```

Sources: [element_test.go:119-127](), [must.go:792-799]()

### Using errors.As()

Extract the concrete error value:

```mermaid
graph LR
    Error["Received Error"]
    ErrorsAs["errors.As(err, &targetVar)"]
    Extract{"Can assign<br/>to targetVar<br/>type?"}
    Assign["Assign to targetVar<br/>Return true"]
    Fail["Return false"]
    
    Error --> ErrorsAs
    ErrorsAs --> Extract
    Extract -->|Yes| Assign
    Extract -->|No| Fail
```

**Example:**

```go
_, err := page.Navigate(url)
var navErr *rod.NavigationError
if errors.As(err, &navErr) {
    log.Printf("Navigation failed with reason: %s", navErr.Reason)
}

var evalErr *rod.EvalError
if errors.As(err, &evalErr) {
    log.Printf("JS exception: %s", evalErr.Exception.Description)
}
```

Sources: [element_test.go:840-844](), [element_test.go:123-127]()

## Error Propagation Flow

### Standard Error Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Page as "Page"
    participant CDP as "CDP Client"
    participant Browser as "Chrome Browser"
    
    User->>Page: Navigate(url)
    Page->>CDP: proto.PageNavigate.Call()
    CDP->>Browser: JSON-RPC request
    Browser-->>CDP: Response with ErrorText
    CDP-->>Page: proto.PageNavigateResult
    
    alt ErrorText not empty
        Page-->>User: &NavigationError{ErrorText}
    else Success
        Page-->>User: nil
    end
```

Sources: [page.go:172-191]()

### Must API Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Page as "Page (with eFunc)"
    participant Method as "Standard Method"
    participant eFunc as "eFunc"
    
    User->>Page: MustNavigate(url)
    Page->>Method: Navigate(url)
    Method-->>Page: error
    Page->>eFunc: e(error)
    
    alt error != nil
        eFunc->>User: panic(error)
    else error == nil
        eFunc-->>Page: continue
        Page-->>User: return *Page
    end
```

Sources: [must.go:230-234](), [must.go:27-39]()

## Common Error Scenarios

### Navigation Errors

**Scenario:** Page fails to navigate due to network issues or HTTP errors.

```mermaid
graph TB
    Navigate["page.Navigate(url)"]
    CDPCall["proto.PageNavigate.Call()"]
    Response{"Response<br/>ErrorText?"}
    NavError["&NavigationError{<br/>Reason: ErrorText<br/>}"]
    Success["nil"]
    
    Navigate --> CDPCall
    CDPCall --> Response
    Response -->|"Not empty"| NavError
    Response -->|"Empty"| Success
```

**Error Reasons:**
- `net::ERR_NAME_NOT_RESOLVED` - DNS resolution failed
- `net::ERR_CONNECTION_REFUSED` - Connection refused
- HTTP error codes (404, 500, etc.)

**Handling:**
```go
err := page.Navigate("http://invalid-domain.test")
var navErr *rod.NavigationError
if errors.As(err, &navErr) {
    if strings.Contains(navErr.Reason, "ERR_NAME_NOT_RESOLVED") {
        // Handle DNS error
    }
}
```

Sources: [page.go:172-191](), [page_test.go:906-914](), [page_test.go:916-938]()

### Element Interaction Errors

**Scenario:** Element cannot be clicked because it's covered or invisible.

```mermaid
graph TB
    Click["element.Click()"]
    Hover["element.Hover()"]
    WaitInteractable["element.WaitInteractable()"]
    ScrollIntoView["element.ScrollIntoView()"]
    Interactable["element.Interactable()"]
    
    CheckPointerEvents{"pointer-events<br/>== 'none'?"}
    NoPointerEventsError["&NoPointerEventsError{element}"]
    
    CheckShape{"Has visible<br/>shape?"}
    InvisibleShapeError["&InvisibleShapeError{element}"]
    
    CheckCoverage{"Element at<br/>point covered?"}
    CoveredError["&CoveredError{covering element}"]
    
    Success["*proto.Point"]
    
    Click --> Hover
    Hover --> WaitInteractable
    WaitInteractable --> ScrollIntoView
    ScrollIntoView --> Interactable
    
    Interactable --> CheckPointerEvents
    CheckPointerEvents -->|Yes| NoPointerEventsError
    CheckPointerEvents -->|No| CheckShape
    
    CheckShape -->|No| InvisibleShapeError
    CheckShape -->|Yes| CheckCoverage
    
    CheckCoverage -->|Yes| CoveredError
    CheckCoverage -->|No| Success
```

**Detection:**
```go
_, err := element.Interactable()

if errors.Is(err, &rod.NoPointerEventsError{}) {
    // CSS prevents interaction
}

if errors.Is(err, &rod.InvisibleShapeError{}) {
    // Element not visible or outside viewport
}

var coveredErr *rod.CoveredError
if errors.As(err, &coveredErr) {
    // coveredErr.Element contains the covering element
    fmt.Printf("Covered by: %s\n", coveredErr.Element)
}
```

Sources: [element.go:143-192](), [element_test.go:108-143](), [element_test.go:145-163](), [element_test.go:165-173]()

### JavaScript Evaluation Errors

**Scenario:** JavaScript code throws an exception.

```mermaid
graph TB
    Eval["page.Eval(js)"]
    CallFunction["proto.RuntimeCallFunctionOn"]
    Response{"ExceptionDetails<br/>present?"}
    EvalError["&EvalError{<br/>ExceptionDetails<br/>}"]
    Success["*proto.RuntimeRemoteObject"]
    
    Eval --> CallFunction
    CallFunction --> Response
    Response -->|Yes| EvalError
    Response -->|No| Success
```

**Error Details:**
- `Exception.Description` - Error message
- `Exception.Value` - Exception value
- `Exception.Subtype` - e.g., `proto.RuntimeRemoteObjectSubtypeError`

**Handling:**
```go
_, err := element.Eval("() => foo()")  // foo is not defined
var evalErr *rod.EvalError
if errors.As(err, &evalErr) {
    fmt.Printf("JS error: %s\n", evalErr.Exception.Description)
    // Output: "ReferenceError: foo is not defined"
}
```

Sources: [error.go:82-94](), [element_test.go:832-849](), [eval.go:relevant sections]()

### Element Not Found

**Scenario:** Element query returns no results.

```mermaid
graph TB
    Element["page.Element(selector)"]
    Search["Query DOM for selector"]
    Found{"Element<br/>found?"}
    Success["*Element"]
    Timeout{"Timeout<br/>reached?"}
    Retry["Retry with sleeper"]
    NotFoundError["&ElementNotFoundError{}"]
    
    Element --> Search
    Search --> Found
    Found -->|Yes| Success
    Found -->|No| Timeout
    Timeout -->|No| Retry
    Timeout -->|Yes| NotFoundError
    Retry --> Search
```

**NotFoundSleeper:**
```go
// Returns error immediately without retrying
func NotFoundSleeper() utils.Sleeper {
    return func(context.Context) error {
        return &ElementNotFoundError{}
    }
}

// Usage
el, err := page.Sleeper(rod.NotFoundSleeper).Element("not-exists")
if errors.Is(err, &rod.ElementNotFoundError{}) {
    // Handle missing element
}
```

Sources: [error.go:56-68](), [query.go:relevant sections]()

### Page Close Canceled

**Scenario:** Page close prevented by `beforeunload` handler.

```mermaid
graph TB
    Close["page.Close()"]
    SendClose["proto.PageClose.Call()"]
    WaitEvent["Wait for events"]
    DialogClosed{"Dialog closed<br/>with result?"}
    TargetDestroyed{"Target<br/>destroyed?"}
    CheckResult{"Dialog result<br/>== true?"}
    Success["nil"]
    CanceledError["&PageCloseCanceledError{}"]
    Continue["Continue waiting"]
    
    Close --> SendClose
    SendClose --> WaitEvent
    WaitEvent --> DialogClosed
    WaitEvent --> TargetDestroyed
    
    DialogClosed -->|Yes| CheckResult
    DialogClosed -->|No| Continue
    
    CheckResult -->|Yes| TargetDestroyed
    CheckResult -->|No| CanceledError
    
    TargetDestroyed -->|Yes| Success
    TargetDestroyed -->|No| Continue
    Continue --> WaitEvent
```

**Handling:**
```go
err := page.Close()
if errors.Is(err, &rod.PageCloseCanceledError{}) {
    // User canceled close via beforeunload dialog
    // Page is still open
}
```

Sources: [page.go:316-363](), [page_test.go:170-185]()

## Error Testing Patterns

Rod's test suite demonstrates comprehensive error handling patterns using the `MockClient` stub system.

### Stubbing Errors

```mermaid
graph LR
    TestCode["Test Code"]
    MockClient["g.mc.stubErr(nth, method)"]
    MethodCall["Method Call"]
    StubCheck{"nth call to<br/>method?"}
    ReturnError["Return stubbed error"]
    NormalExecution["Normal execution"]
    
    TestCode --> MockClient
    MockClient --> MethodCall
    MethodCall --> StubCheck
    StubCheck -->|Yes| ReturnError
    StubCheck -->|No| NormalExecution
```

**Examples:**

| Test Pattern | Code | Purpose |
|-------------|------|---------|
| Stub first call | `g.mc.stubErr(1, proto.PageNavigate{})` | Navigation fails |
| Stub nth call | `g.mc.stubErr(5, proto.RuntimeCallFunctionOn{})` | 5th JS call fails |
| Verify panic | `g.Panic(func() { el.MustClick() })` | Must* method panics |
| Check error type | `g.Is(err, &rod.NavigationError{})` | Error is expected type |

Sources: [page_test.go:70-78](), [element_test.go:42-50](), [setup_test.go:relevant sections]()

### Error Verification

```go
// Test standard error handling
g.mc.stubErr(1, proto.PageNavigate{})
err := page.Navigate(url)
g.Err(err)  // Assert error occurred
g.Is(err, &rod.NavigationError{})  // Assert error type

// Test Must* panic
g.Panic(func() {
    g.mc.stubErr(1, proto.PageNavigate{})
    page.MustNavigate(url)
})
```

Sources: [page_test.go:906-914](), [page_test.go:932-938]()

## Best Practices

### When to Use Must* vs Standard

| Use Must* When | Use Standard When |
|----------------|-------------------|
| Scripting/automation where failure should stop | Library code that needs graceful degradation |
| Test code where failure indicates test failure | Production code with recovery strategies |
| Rapid prototyping | Error context needed for logging/debugging |
| Linear execution flow preferred | Multiple error paths need handling |

### Error Handling Recommendations

1. **Type assertions**: Use `errors.Is()` for type checks, `errors.As()` to extract error values
2. **Error wrapping**: Use `fmt.Errorf("context: %w", err)` to add context while preserving type
3. **Specific handling**: Check for specific error types before generic errors
4. **Testing**: Test both success and error paths, use `MockClient.stubErr()` for controlled failures

Sources: [element_test.go:119-127](), [element_test.go:840-844]()

---

# Page: Wait Strategies

# Wait Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [element.go](element.go)
- [element_test.go](element_test.go)
- [error.go](error.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)

</details>



This document describes Rod's wait strategies for handling dynamic web pages and ensuring reliable browser automation. Wait strategies provide methods to pause execution until specific conditions are met, such as page load completion, network idle state, DOM stability, or element interactability.

For information about element querying and selection, see [Query System](#3.5). For information about error handling when waits timeout, see [Error Handling](#9.2). For information about custom sleepers and retry logic, see the Sleeper System section below.

## Overview

Rod provides two categories of wait strategies: **page-level waits** that monitor overall page state, and **element-level waits** that focus on specific DOM elements. All wait methods support timeout configuration through the `Timeout()` method and can be canceled via context cancellation.

The wait system is built on Rod's sleeper/retry mechanism, which repeatedly evaluates conditions until they succeed or a timeout occurs. Most wait methods return immediately if the condition is already satisfied.

## Wait Strategy Architecture

```mermaid
graph TB
    subgraph "Page-Level Waits"
        WaitLoad["WaitLoad()<br/>page.go:856-860<br/>window.onload event"]
        WaitRequestIdle["WaitRequestIdle()<br/>page.go:713-778<br/>No requests for duration"]
        WaitDOMStable["WaitDOMStable()<br/>page.go:783-818<br/>DOM change below threshold"]
        WaitStable["WaitStable()<br/>page.go:821-839<br/>Combined stability"]
        WaitIdle["WaitIdle()<br/>page.go:842-845<br/>requestIdleCallback"]
        WaitRepaint["WaitRepaint()<br/>page.go:848-853<br/>requestAnimationFrame"]
        WaitNavigation["WaitNavigation()<br/>page.go:695-707<br/>Lifecycle events"]
    end
    
    subgraph "Element-Level Waits"
        ElemWaitVisible["WaitVisible()<br/>element.go:613-616<br/>Element visible"]
        ElemWaitInvisible["WaitInvisible()<br/>element.go:633-636<br/>Element invisible"]
        ElemWaitEnabled["WaitEnabled()<br/>element.go:620-623<br/>Not disabled"]
        ElemWaitWritable["WaitWritable()<br/>element.go:627-630<br/>Not readonly"]
        ElemWaitInteractable["WaitInteractable()<br/>element.go:587-605<br/>Cursor interactable"]
        ElemWaitStable["WaitStable()<br/>element.go:519-551<br/>No shape change"]
        ElemWaitStableRAF["WaitStableRAF()<br/>element.go:556-583<br/>2 consecutive frames"]
        ElemWaitLoad["WaitLoad()<br/>element.go:510-514<br/>Resource loaded"]
    end
    
    subgraph "Core Retry System"
        Sleeper["utils.Sleeper<br/>Backoff strategy"]
        Context["context.Context<br/>Timeout & cancellation"]
        UtilsRetry["utils.Retry()<br/>Retry loop"]
    end
    
    WaitStable --> WaitLoad
    WaitStable --> WaitRequestIdle
    WaitStable --> WaitDOMStable
    
    WaitLoad --> UtilsRetry
    WaitRequestIdle --> UtilsRetry
    WaitDOMStable --> UtilsRetry
    ElemWaitInteractable --> UtilsRetry
    
    UtilsRetry --> Sleeper
    UtilsRetry --> Context
```

**Sources:** [page.go:695-909](), [element.go:510-636]()

## Page-Level Wait Strategies

### WaitLoad

Waits for the `window.onload` event. This is the most basic wait strategy that waits until all resources (images, stylesheets, scripts) have finished loading. Returns immediately if the page is already loaded.

```mermaid
graph LR
    Start["WaitLoad()"] --> Eval["Evaluate helper<br/>js.WaitLoad"]
    Eval --> Check["Check if<br/>document.readyState<br/>== 'complete'"]
    Check -->|Already loaded| Return["Return immediately"]
    Check -->|Still loading| Wait["Wait for<br/>window.onload event"]
    Wait --> Return
```

**Implementation:** [page.go:856-860]()

**Usage pattern:**
```go
page.MustNavigate(url).MustWaitLoad()
```

**Sources:** [page.go:856-860](), [page_test.go:940-947]()

### WaitRequestIdle

Waits until there are no active network requests for a specified duration. This is more reliable than `WaitLoad` for modern SPAs that continue to make requests after initial load.

**Key features:**
- Excludes certain resource types by default (WebSocket, EventSource, Media, Image, Font)
- Supports URL filtering via regex includes/excludes patterns
- Duration parameter is the minimum idle time, not the maximum wait timeout
- Tracks requests using `NetworkRequestWillBeSent`, `NetworkLoadingFinished`, and `NetworkLoadingFailed` events

```mermaid
stateDiagram-v2
    [*] --> Listening: Start WaitRequestIdle
    Listening --> RequestDetected: NetworkRequestWillBeSent
    RequestDetected --> Listening: Request matches filters
    Listening --> IdleCounterAdd: Add to wait list
    IdleCounterAdd --> Listening
    Listening --> RequestComplete: NetworkLoadingFinished<br/>NetworkLoadingFailed
    RequestComplete --> IdleCounterDone: Remove from wait list
    IdleCounterDone --> CheckIdle: Check idle duration
    CheckIdle --> Listening: Not idle long enough
    CheckIdle --> [*]: Idle for required duration
```

**Implementation:** [page.go:713-778]()

**Parameters:**
- `d time.Duration` - minimum idle duration
- `includes []string` - URL patterns to monitor (regex)
- `excludes []string` - URL patterns to ignore (regex)
- `excludeTypes []proto.NetworkResourceType` - resource types to ignore

**Sources:** [page.go:713-778](), [page_test.go:447-509]()

### WaitDOMStable

Waits until the DOM tree stops changing significantly. Uses longest common subsequence (LCS) algorithm to compare DOM snapshots and determine if changes are below a specified threshold.

**Algorithm:**
1. Capture initial DOM snapshot using `DOMSnapshotCaptureSnapshot`
2. Wait for duration `d`
3. Capture new snapshot
4. Calculate LCS between string representations
5. If difference ratio ≤ `diff`, consider stable; otherwise repeat

```mermaid
graph TB
    Start["WaitDOMStable(d, diff)"] --> Snapshot1["Capture initial<br/>DOMSnapshot"]
    Snapshot1 --> Ticker["Wait duration d"]
    Ticker --> Snapshot2["Capture new<br/>DOMSnapshot"]
    Snapshot2 --> LCS["Calculate LCS<br/>lcs.YadLCS()"]
    LCS --> CalcDiff["diff = 1 - len(lcs)/len(new)"]
    CalcDiff --> Compare{diff <= threshold?}
    Compare -->|Yes| Done["Return stable"]
    Compare -->|No| Ticker
```

**Implementation:** [page.go:783-818]()

**Parameters:**
- `d time.Duration` - minimum stable duration (not max timeout)
- `diff float64` - maximum allowed change ratio (0.0 = no change allowed, 1.0 = any change allowed)

**Sources:** [page.go:783-818](), [page_test.go:525-554]()

### WaitStable

Combines three stability checks in parallel: `WaitLoad`, `WaitRequestIdle`, and `WaitDOMStable`. This is the most comprehensive page stability check.

```mermaid
graph TB
    Start["WaitStable(d)"] --> Parallel["utils.All()<br/>Run in parallel"]
    Parallel --> Load["WaitLoad()"]
    Parallel --> Idle["WaitRequestIdle(d)"]
    Parallel --> DOM["WaitDOMStable(d, 0)"]
    Load --> Wait["Wait for all"]
    Idle --> Wait
    DOM --> Wait
    Wait --> Return["Return first error<br/>or nil"]
```

**Implementation:** [page.go:821-839]()

**Note:** The duration parameter applies to both `WaitRequestIdle` and `WaitDOMStable`, representing the minimum stability duration for each check.

**Sources:** [page.go:821-839](), [page_test.go:556-594]()

### WaitIdle

Waits for the browser's main thread to be idle by waiting for the next `window.requestIdleCallback` invocation.

**Implementation:** [page.go:842-845]()

**Use case:** Waiting for JavaScript-heavy operations to complete without blocking the UI.

**Sources:** [page.go:842-845](), [page_test.go:596-604]()

### WaitRepaint

Waits for the next visual repaint by waiting for `window.requestAnimationFrame`. Useful for waiting for CSS animations or transitions to take effect.

**Implementation:** [page.go:848-853]()

**Note:** Uses the root page (not iframe) because iframes don't trigger `requestAnimationFrame`.

**Sources:** [page.go:848-853]()

### WaitNavigation

Waits for a specific page lifecycle event during navigation. Commonly used lifecycle events include:
- `PageLifecycleEventNameNetworkAlmostIdle` (default in `MustWaitNavigation`)
- `PageLifecycleEventNameDOMContentLoaded`
- `PageLifecycleEventNameLoad`

**Implementation:** [page.go:695-707]()

**Pattern:**
```go
wait := page.WaitNavigation(proto.PageLifecycleEventNameDOMContentLoaded)
page.MustNavigate(url)
wait()
```

**Sources:** [page.go:695-707](), [page_test.go:949-974]()

## Element-Level Wait Strategies

Element-level waits focus on specific DOM elements rather than the entire page. Most element wait methods automatically retry with backoff until the condition is met or timeout occurs.

### Visibility Waits

#### WaitVisible

Waits until the element is visible in the DOM. An element is considered visible if it has non-zero dimensions and is not hidden via CSS.

**Implementation:** [element.go:613-616]()

**JavaScript check:** Uses `js.Visible` helper to evaluate visibility.

**Sources:** [element.go:613-616](), [element_test.go:621-643]()

#### WaitInvisible

Waits until the element becomes invisible (either removed from DOM or hidden via CSS).

**Implementation:** [element.go:633-636]()

**Sources:** [element.go:633-636](), [element_test.go:621-643]()

### State Waits

#### WaitEnabled

Waits until the element's `disabled` property is false. Useful for form controls that become enabled based on user actions.

**Implementation:** [element.go:620-623]()

**JavaScript check:** `!this.disabled`

**Sources:** [element.go:620-623](), [element_test.go:645-650]()

#### WaitWritable

Waits until the element's `readonly` property is false. Distinct from `WaitEnabled` - an element can be enabled but readonly.

**Implementation:** [element.go:627-630]()

**JavaScript check:** `!this.readonly`

**Sources:** [element.go:627-630](), [element_test.go:652-657]()

### Interactability Wait

#### WaitInteractable

Waits until the element is interactable by a cursor (mouse, touch, stylus). This is the most comprehensive element wait, checking:
1. Element has no `pointer-events: none` style
2. Element has visible shape (non-zero dimensions, inside viewport)
3. Element is not covered by another element at its clickable point

**Flow:**

```mermaid
graph TB
    Start["WaitInteractable()"] --> Retry["utils.Retry loop"]
    Retry --> Scroll["ScrollIntoView()"]
    Scroll --> Check["Interactable()"]
    Check --> PointerEvents{pointer-events<br/>!= none?}
    PointerEvents -->|No| ErrPointer["NoPointerEventsError"]
    PointerEvents -->|Yes| Shape["Get element Shape()"]
    Shape --> HasShape{Has visible<br/>shape?}
    HasShape -->|No| ErrInvisible["InvisibleShapeError"]
    HasShape -->|Yes| Point["Get point inside shape"]
    Point --> ElementAt["ElementFromPoint()"]
    ElementAt --> Contains{Element at point<br/>is self or child?}
    Contains -->|No| ErrCovered["CoveredError<br/>Retry"]
    Contains -->|Yes| Success["Return point"]
    ErrCovered --> Retry
    ErrPointer --> Fail
    ErrInvisible --> Fail
    Success --> Done["Done"]
    Fail["Give up"]
```

**Implementation:** [element.go:587-605]()

**Error types:**
- `NoPointerEventsError` - element has `pointer-events: none`
- `InvisibleShapeError` - element has no visible shape or is outside viewport
- `CoveredError` - element is covered by another element

All error types implement `NotInteractableError` interface.

**Sources:** [element.go:143-192](), [element.go:587-605](), [element_test.go:175-197]()

### Stability Waits

#### WaitStable

Waits until the element's shape and position don't change for a specified duration. Polls the element's shape via `Shape()` and compares with previous shape.

**Implementation:** [element.go:519-551]()

**Algorithm:**
1. Get initial element shape
2. Start ticker with duration `d`
3. On each tick, get current shape
4. If shapes are equal, return; otherwise update reference shape and continue

**Sources:** [element.go:519-551](), [element_test.go:659-690]()

#### WaitStableRAF

Similar to `WaitStable` but uses `requestAnimationFrame` instead of time-based polling. Waits for 2 consecutive animation frames with no shape change.

**Implementation:** [element.go:556-583]()

**Use case:** Waiting for CSS animations to complete. More accurate than time-based waiting for CSS animations but less suitable for JS-triggered animations.

**Sources:** [element.go:556-583](), [element_test.go:692-710]()

### Resource Wait

#### WaitLoad

Waits for resources associated with the element to load. Primarily useful for `<img>`, `<iframe>`, and other elements that load external resources.

**Implementation:** [element.go:510-514]()

**JavaScript check:** Uses `js.WaitLoad` helper.

**Sources:** [element.go:510-514](), [element_test.go:721-726]()

## Wait Strategy Comparison

| Strategy | Level | Use Case | Duration Meaning | Returns Early |
|----------|-------|----------|------------------|---------------|
| `WaitLoad` | Page | Basic page load | N/A (event-based) | Yes |
| `WaitRequestIdle` | Page | Network activity settled | Min idle time | No |
| `WaitDOMStable` | Page | DOM stopped changing | Min stable time | No |
| `WaitStable` | Page | Complete page stability | Min stable time | No |
| `WaitIdle` | Page | Main thread idle | Max wait timeout | No |
| `WaitRepaint` | Page | Visual update complete | N/A (event-based) | No |
| `WaitNavigation` | Page | Lifecycle event | N/A (event-based) | No |
| `WaitVisible` | Element | Element appears | N/A (condition) | Yes |
| `WaitInvisible` | Element | Element disappears | N/A (condition) | Yes |
| `WaitEnabled` | Element | Element enabled | N/A (condition) | Yes |
| `WaitWritable` | Element | Element writable | N/A (condition) | Yes |
| `WaitInteractable` | Element | Ready for interaction | N/A (condition) | Yes |
| `WaitStable` | Element | Element settled | Min stable time | No |
| `WaitStableRAF` | Element | Animation complete | N/A (2 frames) | No |
| `WaitLoad` | Element | Resource loaded | N/A (event-based) | Yes |

**Sources:** [page.go:695-909](), [element.go:510-636]()

## Custom Wait Logic

Both `Page` and `Element` provide generic `Wait()` methods that execute custom JavaScript until it returns true.

### Page.Wait

Evaluates JavaScript repeatedly until it returns true or timeout occurs.

**Implementation:** [page.go:895-904]()

**Example:**
```go
page.MustWait(`() => document.querySelectorAll('li').length > 5`)
```

**Sources:** [page.go:895-904](), [page_test.go:420-430]()

### Element.Wait

Similar to `Page.Wait` but with `this` bound to the element.

**Implementation:** [element.go:608-610]()

**Example:**
```go
element.MustWait(`() => this.innerText.length > 10`)
```

**Sources:** [element.go:608-610](), [element_test.go:892-907]()

### WaitElementsMoreThan

Convenience wrapper that waits until a CSS selector matches more than a specified number of elements.

**Implementation:** [page.go:907-909]()

**Sources:** [page.go:907-909](), [page_test.go:163-168]()

## Sleeper System

Rod's wait strategies are built on a retry mechanism that uses a `Sleeper` function to control backoff timing between attempts.

```mermaid
graph TB
    Start["Wait method called"] --> CheckCtx{Context<br/>done?}
    CheckCtx -->|Yes| ReturnErr["Return context error"]
    CheckCtx -->|No| Eval["Evaluate condition"]
    Eval --> Success{Condition<br/>true?}
    Success -->|Yes| Return["Return success"]
    Success -->|No| Sleeper["Call sleeper()"]
    Sleeper --> Sleep["Sleep with backoff"]
    Sleep --> CheckCtx
```

### Default Sleeper

The default sleeper uses exponential backoff with a minimum interval of 100ms and maximum of 1 second.

**Configuration:** 
- Minimum: 100ms
- Maximum: 1s
- Growth: Exponential

**Sources:** [utils.Sleeper documentation]()

### Custom Sleepers

You can provide custom sleepers via the `Sleeper()` method:

```go
element.Sleeper(rod.NotFoundSleeper).Element("selector")
```

**NotFoundSleeper:** Returns `ElementNotFoundError` immediately on first call, useful for checking element existence without retrying.

**Implementation:** [error.go:64-68]()

**Sources:** [error.go:64-68]()

## Timeout Configuration

All wait strategies respect the timeout set via `Timeout()` and `CancelTimeout()` methods on `Page` and `Element` objects.

```mermaid
graph LR
    Default["Default context<br/>(no timeout)"] --> Timeout["page.Timeout(5*time.Second)"]
    Timeout --> WithTimeout["Context with<br/>5s timeout"]
    WithTimeout --> Cancel["page.CancelTimeout()"]
    Cancel --> Default
```

**Usage pattern:**
```go
// Set 5-second timeout for this operation
page.Timeout(5*time.Second).MustWaitStable()

// Set timeout for multiple operations
timeoutPage := page.Timeout(5*time.Second)
timeoutPage.MustWaitLoad()
timeoutPage.MustElement("button")
```

**Sources:** [page.go:199-204](), [element.go:233-252]()

## Best Practices

### Choosing the Right Wait Strategy

| Scenario | Recommended Strategy | Rationale |
|----------|---------------------|-----------|
| Simple static page | `WaitLoad()` | Sufficient for pages without dynamic content |
| Single-page app (SPA) | `WaitRequestIdle()` | SPAs continue making requests after load |
| Heavy client-side rendering | `WaitDOMStable()` | Wait for DOM manipulations to settle |
| Maximum reliability | `WaitStable()` | Combines all checks |
| Before clicking element | `WaitInteractable()` | Ensures element is ready for interaction |
| CSS animations | `WaitStableRAF()` | Syncs with browser rendering |
| Form input readiness | `WaitEnabled()` + `WaitWritable()` | Check both disabled and readonly states |

### Duration Parameters

**Important:** For `WaitRequestIdle`, `WaitDOMStable`, and stability waits, the duration parameter represents the **minimum stable/idle time**, not the maximum wait timeout.

To set a maximum timeout:
```go
page.Timeout(30*time.Second).MustWaitStable(time.Second)
// Will wait up to 30 seconds for page to be stable for 1 second
```

### Combining Strategies

Many element interaction methods automatically include appropriate waits:
- `Click()` calls `WaitInteractable()` internally
- `Input()` calls `WaitEnabled()` and `WaitWritable()` internally
- `Hover()` calls `WaitInteractable()` internally

You typically don't need to explicitly wait before these actions.

**Sources:** [element.go:54-280]()

### Error Handling

Wait methods return specific error types that can be checked:

```go
_, err := element.WaitInteractable()
if errors.Is(err, &rod.CoveredError{}) {
    // Element is covered by another element
} else if errors.Is(err, &rod.InvisibleShapeError{}) {
    // Element has no visible shape
}
```

**Sources:** [error.go:114-194]()

---

# Page: Development Helpers

# Development Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_helpers.go](dev_helpers.go)
- [must.go](must.go)
- [page.go](page.go)
- [page_test.go](page_test.go)
- [query.go](query.go)
- [query_test.go](query_test.go)

</details>



## Purpose and Scope

This document covers Rod's development and debugging utilities that help visualize and troubleshoot browser automation scripts. These tools provide visual feedback, request monitoring, and execution tracing during development. For production error handling patterns, see [Error Handling](#9.2). For controlling execution timing, see [Wait Strategies](#9.3).
</old_str>

<old_str>
```mermaid
graph TB
    DevHelpers["Development Helpers<br/>(This Page)"]
    
    DevHelpers --> MustAPI["Must API Pattern<br/>(Page 9.1)"]
    DevHelpers --> ErrorHandling["Error Handling<br/>(Page 9.2)"]
    DevHelpers --> WaitStrategies["Wait Strategies<br/>(Page 9.3)"]
    
    MustAPI --> ExampleUsage["Example code uses<br/>Must* methods for<br/>cleaner debug scripts"]
    
    ErrorHandling --> TraceErrors["Trace logs show<br/>error context"]
    
    WaitStrategies --> TraceWaits["Trace logs show<br/>wait operations<br/>and timing"]
    
    DevHelpers --> Launcher["Browser Launcher<br/>(Page 7.1)"]
    Launcher --> HeadlessMode["Headless(false)<br/>for visual debugging"]
    Launcher --> DevtoolsFlag["Devtools(true)<br/>flag"]
```

**Key Integrations:**

1. **Trace + Wait Strategies**: Trace mode provides visibility into wait operations, showing why waits are occurring and when they complete
2. **Monitor + Multi-Tab Automation**: Essential when working with multiple pages or popup windows
3. **Slow Motion + Visual Overlays**: Combine to create clear demonstrations or debugging sessions
4. **Headless Mode Toggle**: Development typically uses `Headless(false)`, while production uses `Headless(true)` with `ServeMonitor()` for debugging

Sources: [dev_helpers.go:1-265]()
</old_str>
<new_str>
**Note:** Slow motion affects all CDP operations, including navigation, input, and evaluation. For more granular control of timing, use [Wait Strategies](#9.3).

**Key Features:**
- Visual overlays on page elements and regions
- Live browser monitoring dashboard with screenshots
- Trace logging for actions and queries
- Slow motion execution mode
- Helper function exposure for console debugging
- Mouse movement visualization

Sources: [dev_helpers.go:1-265](), [examples_test.go:65-104]()

---

## Visual Debugging with Overlays

Rod provides overlay capabilities to highlight regions and elements during automation, making it easy to see what the automation is interacting with.

### Page-Level Overlays

The `Page.Overlay()` method displays a rectangular overlay on the main frame with a custom message:

```go
func (p *Page) Overlay(left, top, width, height float64, msg string) (remove func())
```

**Usage Pattern:**

```go
// Highlight a region and display information
remove := page.Overlay(100, 200, 300, 50, "Clicking this area")
// ... perform actions ...
remove() // Clean up the overlay
```

The overlay is implemented by injecting JavaScript that creates a positioned HTML element with the specified dimensions and message. The method returns a cleanup function that removes the overlay when called.

Sources: [dev_helpers.go:113-131]()

### Element-Level Overlays

The `Element.Overlay()` method highlights a specific element:

```go
func (el *Element) Overlay(msg string) (removeOverlay func())
```

**Usage Pattern:**

```go
button := page.MustElement("button")
remove := button.Overlay("About to click")
button.MustClick()
remove()
```

This automatically positions the overlay over the element's bounding box, making it ideal for debugging element interactions.

Sources: [dev_helpers.go:197-211]()

### Automatic Trace Overlays

When trace mode is enabled (see Trace Logging section), overlays are automatically displayed for queries and interactions:

```mermaid
flowchart TB
    TraceEnabled["Trace Mode Enabled<br/>(browser.Trace(true))"]
    
    TraceEnabled --> PageAction["Page Action Executed"]
    
    PageAction --> QueryAction["Query Action<br/>(Element, ElementX, etc.)"]
    PageAction --> WaitAction["Wait Action<br/>(WaitLoad, WaitIdle, etc.)"]
    PageAction --> InputAction["Input Action<br/>(Click, Type, etc.)"]
    
    QueryAction --> TryTraceQuery["tryTraceQuery()"]
    WaitAction --> TryTrace["tryTrace()"]
    InputAction --> ElementTryTrace["el.tryTrace()"]
    
    TryTraceQuery --> OverlayCode["Overlay with CSS selector<br/>or XPath query"]
    TryTrace --> OverlayMsg["Overlay with wait message"]
    ElementTryTrace --> OverlayElement["Element overlay<br/>with action description"]
    
    OverlayCode --> Logger["Log to browser.logger"]
    OverlayMsg --> Logger
    OverlayElement --> Logger
    
    Logger --> VisualFeedback["Visual Feedback in Browser"]
```

Sources: [dev_helpers.go:133-155](), [dev_helpers.go:213-224]()

---

## Browser Monitor Dashboard

The `ServeMonitor()` method launches a web-based monitoring dashboard that provides a live view of all browser pages with screenshots and metadata.

### Starting the Monitor

```go
func (b *Browser) ServeMonitor(host string) string
```

**Parameters:**
- `host`: Server address (e.g., `"127.0.0.1:9222"`). If empty, a random port is selected.

**Returns:** The URL where the monitor is accessible.

**Example:**

```go
browser := rod.New().MustConnect()
monitorURL := browser.ServeMonitor("")
fmt.Println("Monitor at:", monitorURL)
// Can also use launcher.Open() to automatically open in browser
launcher.Open(monitorURL)
```

Sources: [dev_helpers.go:48-93](), [examples_test.go:88-91]()

### Monitor Architecture

```mermaid
flowchart LR
    Browser["Browser Instance"]
    
    ServeMonitor["ServeMonitor(host)"]
    Browser --> ServeMonitor
    
    ServeMonitor --> HTTPServer["HTTP Server"]
    ServeMonitor --> Routes["Monitor Routes"]
    
    HTTPServer --> ContextCleanup["Cleanup on browser.ctx.Done()"]
    
    Routes --> RootRoute["/: Monitor Dashboard HTML"]
    Routes --> PagesAPI["/api/pages: List All Pages"]
    Routes --> PageRoute["/page/: Page Detail HTML"]
    Routes --> PageAPI["/api/page/:id: Page Info"]
    Routes --> ScreenshotRoute["/screenshot/:id: PNG Screenshot"]
    
    PagesAPI --> TargetGetTargets["proto.TargetGetTargets"]
    PageAPI --> PageInfo["browser.pageInfo(targetID)"]
    ScreenshotRoute --> PageScreenshot["page.MustScreenshot()"]
    
    TargetGetTargets --> FilterPages["Filter TargetInfoTypePage"]
    FilterPages --> JSONResponse["JSON Response"]
    
    PageScreenshot --> PNGResponse["PNG Image Response"]
```

**API Endpoints:**

| Endpoint | Purpose | Response |
|----------|---------|----------|
| `/` | Monitor dashboard UI | HTML page with page list |
| `/api/pages` | List all browser pages | JSON array of `TargetTargetInfo` |
| `/page/:id` | Page detail UI | HTML page detail view |
| `/api/page/:id` | Get page metadata | JSON `TargetTargetInfo` |
| `/screenshot/:id` | Get page screenshot | PNG image |

Sources: [dev_helpers.go:56-90]()

### Monitor Use Cases

1. **Multi-Page Debugging**: When automating multiple pages/tabs, the monitor provides a unified view of all active pages
2. **Headless Debugging**: Enables visual inspection without running the browser in headed mode
3. **CI/CD Debugging**: Can capture screenshots and page state in continuous integration environments
4. **Remote Debugging**: Access browser state over the network

---

## Trace Logging

Trace logging provides detailed output of all automation actions, including element queries, waits, and user inputs. This is invaluable for understanding execution flow and debugging issues.

### Enabling Trace Mode

```go
browser := rod.New().
    ControlURL(url).
    Trace(true).  // Enable trace logging
    Logger(customLogger).  // Optional: custom logger
    MustConnect()
```

**Default Logger:** `rod.DefaultLogger` writes to stdout with timestamp prefix `[rod]`.

Sources: [examples_test.go:79-86](), [utils.go:66-67]()

### Trace Types

Rod categorizes traces by operation type using the `TraceType` enum:

| TraceType | Description | Triggered By |
|-----------|-------------|--------------|
| `TraceTypeQuery` | Element query operations | `Element()`, `ElementX()`, `ElementR()` |
| `TraceTypeWait` | Wait operations | `WaitLoad()`, `WaitIdle()`, `WaitNavigation()` |
| `TraceTypeWaitRequests` | Active network requests | `WaitRequestIdle()` (periodic updates) |
| `TraceTypeWaitRequestsIdle` | Network idle detection | `WaitRequestIdle()` (initial call) |
| `TraceTypeInput` | Input actions | `Click()`, `Type()`, `ScrollIntoView()` |

Sources: [dev_helpers.go:22-45]()

### Trace Logging Flow

```mermaid
sequenceDiagram
    participant User as Automation Script
    participant Page as Page/Element
    participant TryTrace as tryTrace Methods
    participant Logger as browser.logger
    participant Overlay as Visual Overlay
    
    User->>Page: page.Element("button")
    Page->>TryTrace: tryTraceQuery(opts)
    
    alt Trace Enabled
        TryTrace->>Logger: Log query with selector
        TryTrace->>Overlay: Create overlay with selector
        Overlay-->>Page: Overlay displayed
        TryTrace-->>Page: Return cleanup function
    else Trace Disabled
        TryTrace-->>Page: Return no-op function
    end
    
    Page->>Page: Execute query (with retry)
    
    User->>Page: element.Click()
    Page->>TryTrace: el.tryTrace(TraceTypeInput, "click")
    
    alt Trace Enabled
        TryTrace->>Logger: Log input action
        TryTrace->>Overlay: Create element overlay
        Overlay-->>Page: Overlay displayed
        TryTrace-->>Page: Return cleanup function
    else Trace Disabled
        TryTrace-->>Page: Return no-op function
    end
    
    Page->>Page: Execute click
```

### Request Tracing

When using `WaitRequestIdle()`, trace mode provides detailed logging of active network requests:

```go
wait := page.WaitRequestIdle(300*time.Millisecond, []string{}, []string{"/analytics"}, nil)
// Trace will show:
// - Initial includes/excludes patterns
// - Periodic updates of active request URLs
// - Final idle state
```

The implementation uses a background goroutine that logs active requests every second and updates the overlay with the current wait list.

Sources: [dev_helpers.go:157-195](), [page.go:709-778]()

---

## Slow Motion Mode

Slow motion mode introduces a delay between automation actions, making it easier to visually follow what the automation is doing. This is particularly useful when combined with headed mode (non-headless) and trace mode.

### Enabling Slow Motion

```go
browser := rod.New().
    ControlURL(url).
    SlowMotion(2 * time.Second).  // Wait 2 seconds between actions
    MustConnect()
```

**Implementation:**

Every time a CDP (Chrome DevTools Protocol) method is called, Rod checks if slow motion is enabled and sleeps for the configured duration before proceeding.

```mermaid
flowchart TB
    CDPCall["CDP Method Call<br/>(e.g., Click, Navigate, etc.)"]
    
    CDPCall --> CheckSlowMotion{"browser.slowMotion > 0?"}
    
    CheckSlowMotion -->|Yes| Sleep["time.Sleep(slowMotion)"]
    CheckSlowMotion -->|No| Execute["Execute CDP Call"]
    
    Sleep --> Execute
    
    Execute --> Return["Return Result"]
```

Sources: [dev_helpers.go:96-102](), [examples_test.go:85]()

### Slow Motion Use Cases

1. **Demo/Tutorial Creation**: Slow down automation for screen recording or live demonstrations
2. **Visual Debugging**: Watch automation step-by-step to identify issues
3. **Learning**: Understand how automation interacts with the page by observing each action
4. **Animation Coordination**: Ensure page animations complete before the next action

**Note:** Slow motion affects all CDP operations, including navigation, input, and evaluation. For more granular control of timing, use [Wait Strategies](#8.3).

---

## Mouse Movement Visualization

When trace mode is enabled, Rod can display a visual cursor that tracks mouse movements during automation, making it easy to see where the automation is moving and clicking.

### Mouse Tracer Architecture

```mermaid
flowchart LR
    MouseAction["Mouse Action<br/>(Move, Click, Scroll)"]
    
    MouseAction --> InitCheck{"Mouse tracer<br/>initialized?"}
    
    InitCheck -->|No| InitTracer["initMouseTracer()<br/>Inject SVG mouse pointer"]
    InitCheck -->|Yes| UpdateTracer["updateMouseTracer()<br/>Update cursor position"]
    
    InitTracer --> EvalHelper["Evaluate js.InitMouseTracer<br/>with assets.MousePointer"]
    UpdateTracer --> EvalHelper2["Evaluate js.UpdateMouseTracer<br/>with coordinates"]
    
    EvalHelper --> DOMInjection["Inject SVG cursor<br/>into page DOM"]
    EvalHelper2 --> DOMUpdate["Update cursor<br/>position/visibility"]
    
    DOMInjection --> VisualCursor["Visual cursor overlay"]
    DOMUpdate --> VisualCursor
```

**Implementation Details:**

- **Initialization**: On the first mouse action, `initMouseTracer()` injects an SVG mouse pointer graphic into the page DOM
- **Updates**: Subsequent movements call `updateMouseTracer()` to update the cursor's X/Y coordinates
- **Visibility**: The tracer automatically hides/shows based on whether actions are happening

Sources: [dev_helpers.go:226-236]()

### Usage Pattern

Mouse tracing is automatic when trace mode is enabled:

```go
browser := rod.New().
    Trace(true).  // Enables mouse tracing automatically
    MustConnect()

page := browser.MustPage("https://example.com")
// Visual cursor will follow all mouse operations
page.Mouse.MoveTo(100, 200)
page.Mouse.Click(proto.InputMouseButtonLeft, 1)
```

---

## Helper Function Exposure

The `ExposeHelpers()` method injects JavaScript helper functions into the page's `window.rod` object, making them accessible from the browser's DevTools console. This is useful for manually testing Rod's internal helper functions or debugging JavaScript execution issues.

### Basic Usage

```go
page.ExposeHelpers(js.Element, js.ElementR, js.Visible)
// Now in DevTools console, you can use:
// > rod.Element("button")  // Returns element matching selector
// > rod.Visible(element)   // Checks if element is visible
```

**Function Signature:**

```go
func (p *Page) ExposeHelpers(list ...*js.Function)
```

### Implementation Flow

```mermaid
flowchart TB
    ExposeHelpers["ExposeHelpers(functions)"]
    
    ExposeHelpers --> CreateWrapper["Create wrapper function<br/>with random name"]
    CreateWrapper --> Dependencies["Bundle function<br/>with dependencies"]
    
    Dependencies --> Evaluate["p.MustEvaluate()"]
    
    Evaluate --> JSExecution["JavaScript Execution:<br/>window.rod = functions"]
    
    JSExecution --> DevTools["Functions available<br/>in DevTools console"]
    
    DevTools --> ManualTest["Manual testing and debugging"]
```

**Key Points:**

1. **Random Naming**: Uses a random function name to avoid caching issues
2. **Dependency Bundling**: Automatically includes function dependencies from the `js` package
3. **Global Access**: Functions are attached to `window.rod` for easy console access
4. **Development Only**: This is intended for development/debugging, not production use

Sources: [dev_helpers.go:105-111]()

### Available Helper Functions

Rod's `lib/js` package contains numerous helper functions that can be exposed:

| Function | Purpose | Example |
|----------|---------|---------|
| `js.Element` | Query element by selector | `rod.Element("button")` |
| `js.ElementR` | Query by selector + text regex | `rod.ElementR("button", "Submit")` |
| `js.ElementX` | Query by XPath | `rod.ElementX("//button")` |
| `js.Visible` | Check element visibility | `rod.Visible(el)` |
| `js.Overlay` | Create visual overlay | `rod.Overlay(id, x, y, w, h, msg)` |

---

## Complete Development Workflow Example

Here's a comprehensive example combining multiple development helpers:

```go
package main

import (
    "github.com/go-rod/rod"
    "github.com/go-rod/rod/lib/launcher"
    "time"
)

func main() {
    // Launch browser with DevTools
    l := launcher.New().
        Headless(false).  // Visual browser window
        Devtools(true).   // Open DevTools automatically
        MustLaunch()

    // Create browser with all debug features
    browser := rod.New().
        ControlURL(l).
        Trace(true).                      // Enable trace logging
        SlowMotion(1 * time.Second).      // Slow down actions
        MustConnect()

    // Start monitor dashboard
    monitorURL := browser.ServeMonitor("")
    launcher.Open(monitorURL)  // Open in separate browser

    // Navigate and interact with debugging
    page := browser.MustPage("https://example.com")
    
    // Expose helpers for console debugging
    page.ExposeHelpers(js.Element, js.Visible)
    
    // Manual overlay for specific area
    remove := page.Overlay(0, 0, 500, 50, "Header Region")
    defer remove()
    
    // All interactions are traced and overlaid automatically
    page.MustElement("a").MustClick()
    page.MustWaitLoad()
}
```

This workflow provides:
- Visual browser window (non-headless)
- Automatic DevTools opening
- Trace logging with overlays
- Slow motion for observation
- Monitor dashboard for multi-page view
- Console helpers for manual debugging

Sources: [examples_test.go:65-104]()

---

## Development Helper Integration

### Relationship with Other Features

```mermaid
graph TB
    DevHelpers["Development Helpers<br/>(This Page)"]
    
    DevHelpers --> MustAPI["Must API Pattern<br/>(Page 8.1)"]
    DevHelpers --> ErrorHandling["Error Handling<br/>(Page 8.2)"]
    DevHelpers --> WaitStrategies["Wait Strategies<br/>(Page 8.3)"]
    
    MustAPI --> ExampleUsage["Example code uses<br/>Must* methods for<br/>cleaner debug scripts"]
    
    ErrorHandling --> TraceErrors["Trace logs show<br/>error context"]
    
    WaitStrategies --> TraceWaits["Trace logs show<br/>wait operations<br/>and timing"]
    
    DevHelpers --> Launcher["Browser Launcher<br/>(Page 6.1)"]
    Launcher --> HeadlessMode["Headless(false)<br/>for visual debugging"]
    Launcher --> DevtoolsFlag["Devtools(true)<br/>flag"]
```

**Key Integrations:**

1. **Trace + Wait Strategies**: Trace mode provides visibility into wait operations, showing why waits are occurring and when they complete
2. **Monitor + Multi-Tab Automation**: Essential when working with multiple pages or popup windows
3. **Slow Motion + Visual Overlays**: Combine to create clear demonstrations or debugging sessions
4. **Headless Mode Toggle**: Development typically uses `Headless(false)`, while production uses `Headless(true)` with `ServeMonitor()` for debugging

Sources: [examples_test.go:65-104](), [dev_helpers.go:1-265]()

---

# Page: Resource Pooling

# Resource Pooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_test.go](examples_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [setup_test.go](setup_test.go)
- [utils.go](utils.go)

</details>



## Purpose and Scope

This document explains Rod's resource pooling system, which enables thread-safe management and reuse of browser and page instances across concurrent operations. The `Pool[T]` type provides a channel-based mechanism for limiting concurrency and recycling expensive resources.

For information about launching and configuring browsers, see [Launching Browsers](#6.1). For error handling patterns, see [Error Handling](#8.2).

---

## Pool Type Definition

Rod provides a generic `Pool[T]` type that can manage any resource type. The implementation is minimal and leverages Go channels for thread-safe concurrency control.

**Pool Type Architecture**

```mermaid
graph TB
    subgraph PoolDef["type Pool[T any] chan *T"]
        PoolChan["Pool[T]<br/>Buffered Channel<br/>capacity = limit"]
    end
    
    subgraph Constructors["Constructor Functions"]
        NewPool["NewPool[T](limit int)<br/>Pool[T]"]
        NewPagePool["NewPagePool(limit int)<br/>Pool[Page]"]
        NewBrowserPool["NewBrowserPool(limit int)<br/>Pool[Browser]"]
    end
    
    subgraph Methods["Pool[T] Methods"]
        Get["Get(create func() (*T, error))<br/>(*T, error)"]
        Put["Put(elem *T)"]
        Cleanup["Cleanup(iteratee func(*T))"]
    end
    
    NewPool --> PoolChan
    NewPagePool --> NewPool
    NewBrowserPool --> NewPool
    
    PoolChan --> Get
    PoolChan --> Put
    PoolChan --> Cleanup
```

**Sources:** [utils.go:80-130]()

The `Pool[T]` type is defined as a buffered channel containing pointers to elements:

| Component | Type Signature | Code Location | Purpose |
|-----------|----------------|---------------|---------|
| `Pool[T]` | `chan *T` | [utils.go:94]() | Generic pool type backed by a buffered channel |
| `NewPool[T](limit int)` | `func(int) Pool[T]` | [utils.go:97-103]() | Creates a pool with specified capacity |
| `NewPagePool(limit int)` | `func(int) Pool[Page]` | [utils.go:81-83]() | Helper constructor for `Pool[Page]` |
| `NewBrowserPool(limit int)` | `func(int) Pool[Browser]` | [utils.go:85-88]() | Helper constructor for `Pool[Browser]` |
| `Get(create)` | `func(func() (*T, error)) (*T, error)` | [utils.go:106-112]() | Retrieves or creates element |
| `Put(elem)` | `func(*T)` | [utils.go:115-117]() | Returns element to pool |
| `Cleanup(iteratee)` | `func(func(*T))` | [utils.go:120-130]() | Releases all resources |

**Sources:** [utils.go:80-130]()

---

## Pool Initialization

When a pool is created, the channel is pre-filled with `nil` pointers equal to the specified limit. This design allows the pool to create instances on-demand while maintaining the concurrency limit.

```mermaid
sequenceDiagram
    participant User
    participant NewPool as "NewPool[T](limit)"
    participant Channel as "chan *T"
    
    User->>NewPool: "limit = 3"
    NewPool->>Channel: "make(chan *T, 3)"
    
    loop "for i := 0; i < limit; i++"
        NewPool->>Channel: "<- nil"
    end
    
    NewPool-->>User: "Pool[T]"
    
    Note over Channel: "[nil, nil, nil]"
```

**Sources:** [utils.go:97-103]()

The initialization code [utils.go:97-103]() creates a buffered channel with capacity equal to the limit, then fills it with `nil` pointers. Each `nil` acts as a "token" representing an available slot.

---

## Pool Operations

### Get Operation

The `Get` method retrieves an element from the pool or creates a new one if the slot contains `nil`. This operation blocks if the pool is at capacity until another goroutine calls `Put`.

```mermaid
graph TD
    Start["Get(create func)"]
    Receive["elem = <-pool<br/>(Blocks if empty)"]
    CheckNil{"elem == nil?"}
    Create["elem, err = create()"]
    Return["return elem, err"]
    
    Start --> Receive
    Receive --> CheckNil
    CheckNil -->|"Yes (First Use)"| Create
    CheckNil -->|"No (Reused)"| Return
    Create --> Return
```

**Sources:** [utils.go:105-112]()

The `Get` implementation [utils.go:106-112]() follows this pattern:

1. Block on receiving from the channel: `elem = <-p`
2. If `elem` is `nil`, call the `create` function to instantiate a new resource
3. Return the element (new or reused)

### Put Operation

The `Put` method returns an element to the pool, making it available for reuse by other goroutines.

**Sources:** [utils.go:114-117]()

The implementation [utils.go:115-116]() is a single line: `p <- elem`. This sends the element pointer back into the buffered channel. If the channel is full (which should never happen with correct usage), this would block.

### Cleanup Operation

The `Cleanup` method drains the pool and executes a callback on each non-nil element, typically used for releasing resources when shutting down.

**Sources:** [utils.go:119-130]()

The cleanup logic [utils.go:120-129]() iterates exactly `cap(p)` times, using a non-blocking select to drain elements. This ensures it doesn't block if some elements are still in use by other goroutines.

---

## Page Pooling Pattern

Page pooling is the most common use case, allowing concurrent test execution or parallel web scraping while limiting the number of simultaneous page instances.

### Example Implementation

```mermaid
sequenceDiagram
    participant Main
    participant Pool as "Pool[Page]"
    participant Worker1 as "Goroutine 1"
    participant Worker2 as "Goroutine 2"
    participant Browser
    
    Main->>Pool: "NewPagePool(3)"
    
    par Concurrent Workers
        Worker1->>Pool: "Get(create)"
        Pool->>Browser: "MustIncognito().MustPage()"
        Browser-->>Pool: "page1"
        Pool-->>Worker1: "page1"
        Worker1->>Worker1: "page1.MustNavigate(...)"
        Worker1->>Pool: "Put(page1)"
        
        Worker2->>Pool: "Get(create)"
        Pool->>Browser: "MustIncognito().MustPage()"
        Browser-->>Pool: "page2"
        Pool-->>Worker2: "page2"
        Worker2->>Worker2: "page2.MustNavigate(...)"
        Worker2->>Pool: "Put(page2)"
    end
    
    Main->>Pool: "Cleanup(func)"
```

**Sources:** [examples_test.go:571-614]()

The `ExamplePage_pool` function [examples_test.go:571-614]() demonstrates the complete pattern:

| Step | Code Location | Purpose |
|------|---------------|---------|
| Pool Creation | [examples_test.go:576]() | `pool := rod.NewPagePool(3)` limits to 3 concurrent pages |
| Create Function | [examples_test.go:579-582]() | Uses `MustIncognito()` for page isolation |
| Job Function | [examples_test.go:584-593]() | Gets page, uses it, defers `Put` |
| Concurrent Execution | [examples_test.go:596-604]() | Multiple goroutines execute jobs with `sync.WaitGroup` |
| Cleanup | [examples_test.go:607]() | `pool.Cleanup(func(p) { p.MustClose() })` closes all pages |

**Key Pattern:** The `defer pool.Put(page)` pattern [examples_test.go:589]() ensures pages are returned to the pool even if the job panics.

**Best Practice:** Using `MustIncognito()` [examples_test.go:581]() creates isolated browser contexts, preventing cookie/localStorage contamination between concurrent operations.

---

## Browser Pooling Pattern

Browser pooling manages multiple browser instances, useful for distributing load or testing across different browser profiles.

```mermaid
graph LR
    subgraph "Browser Pool"
        B1["Browser 1"]
        B2["Browser 2"]
        B3["Browser 3"]
    end
    
    subgraph "Worker Goroutines"
        W1["Worker 1<br/>Get → Use → Put"]
        W2["Worker 2<br/>Get → Use → Put"]
        W3["Worker 3<br/>Get → Use → Put"]
        W4["Worker 4<br/>Waiting..."]
    end
    
    B1 -.->|"In Use"| W1
    B2 -.->|"In Use"| W2
    B3 -.->|"In Use"| W3
    W4 -.->|"Blocked on Get"| B1
```

**Sources:** [examples_test.go:617-654]()

The `ExampleBrowser_pool` function [examples_test.go:617-654]() follows the same pattern as page pooling:

| Component | Code Reference | Description |
|-----------|----------------|-------------|
| Pool Creation | [examples_test.go:619]() | `pool := rod.NewBrowserPool(3)` |
| Create Function | [examples_test.go:622-625]() | `rod.New().MustConnect()` |
| Usage Pattern | [examples_test.go:635-639]() | Get → defer Put → Use |
| Cleanup | [examples_test.go:651-653]() | `MustClose()` all browsers |

**Difference from Page Pooling:** Browser pools manage entire browser processes, while page pools manage tabs within browsers. Browser pooling has higher resource overhead but provides complete isolation.

---

## Advanced Usage: Test Infrastructure

Rod's internal test suite uses pooling extensively to enable parallel test execution while managing shared resources efficiently.

### Test Pool Architecture

```mermaid
graph TB
    subgraph "TestMain Setup"
        TestMain["TestMain(m *testing.M)"]
        TesterPool["testerPool<br/>Pool[G]"]
    end
    
    subgraph "G Struct Components"
        G["G Tester Instance"]
        MockClient["MockClient<br/>CDP Proxy"]
        Browser["*rod.Browser"]
        Page["*rod.Page"]
    end
    
    subgraph "Test Execution"
        T1["Test 1<br/>setup(t)"]
        T2["Test 2<br/>setup(t)"]
        T3["Test 3<br/>setup(t)"]
    end
    
    TestMain -->|"newTesterPool()"| TesterPool
    TesterPool -->|"MustGet(newTester)"| G
    G --> MockClient
    G --> Browser
    G --> Page
    
    T1 -.->|"Get from pool"| G
    T2 -.->|"Get from pool"| G
    T3 -.->|"Get from pool"| G
    
    T1 -.->|"t.Cleanup → Put"| TesterPool
    T2 -.->|"t.Cleanup → Put"| TesterPool
    T3 -.->|"t.Cleanup → Put"| TesterPool
```

**Sources:** [setup_test.go:41-133]()

The test infrastructure demonstrates advanced pooling:

1. **Pool Initialization** [setup_test.go:41]() - A module-level `testerPool` variable of type `Pool[G]`

2. **TestMain Setup** [setup_test.go:43-58]() - Creates the pool and registers cleanup:
   - Line 44: `testerPool = newTesterPool()` creates pool based on `GOMAXPROCS`
   - Lines 51-53: Cleanup closes all browsers when tests complete

3. **Pool Sizing** [setup_test.go:80-89]() - Dynamically sizes pool based on parallelism:
   ```
   parallel := got.Parallel()
   if parallel == 0 {
       parallel = runtime.GOMAXPROCS(0)
   }
   return rod.NewPool[G](parallel)
   ```

4. **Test Setup** [setup_test.go:114-133]() - Each test gets a tester from the pool:
   - Line 121: `tester := testerPool.MustGet(newTester)`
   - Line 122: `t.Cleanup(func() { testerPool.Put(tester) })`

**Complex State Management:** The `G` struct [setup_test.go:61-77]() contains not just a browser and page, but also a `MockClient` for CDP interception, demonstrating that pools can manage complex, stateful objects.

---

## Resource Lifecycle

The following table summarizes the complete lifecycle of pooled resources:

| Phase | Pool State | Resource State | Operations |
|-------|------------|----------------|------------|
| **Initialization** | Filled with `nil` | Not created | `NewPool[T](limit)` |
| **First Get** | Returns `nil` token | Created by `create()` | `pool.Get(create)` |
| **In Use** | Channel has fewer tokens | Being used by goroutine | User code executes |
| **Put** | Token returned | Available for reuse | `pool.Put(elem)` |
| **Subsequent Get** | Returns existing token | Reused instance | `pool.Get(create)` |
| **Cleanup** | Draining | Released/closed | `pool.Cleanup(iteratee)` |

**Sources:** [utils.go:90-130](), [examples_test.go:571-654]()

---

## Common Patterns and Idioms

### Pattern 1: Defer Put for Safety

Always use `defer` to return resources to the pool, ensuring cleanup even during panics:

```
page := pool.MustGet(create)
defer pool.Put(page)
// Use page...
```

**Sources:** [examples_test.go:589](), [examples_test.go:639]()

### Pattern 2: Incognito for Isolation

When pooling pages, use incognito contexts to prevent state leakage:

```
create := func() *rod.Page {
    return browser.MustIncognito().MustPage()
}
```

**Sources:** [examples_test.go:579-582]()

The `MustIncognito()` call [examples_test.go:581]() creates a separate browser context, isolating cookies, localStorage, and other state between pooled pages.

### Pattern 3: Lazy Initialization

The pool initializes resources lazily—only creating them when first needed:

```
func (p Pool[T]) Get(create func() (*T, error)) (elem *T, err error) {
    elem = <-p          // Receive from channel
    if elem == nil {    // First use of this slot
        elem, err = create()
    }
    return
}
```

**Sources:** [utils.go:106-112]()

This pattern [utils.go:108-110]() checks if the received element is `nil` and only then calls the creation function, avoiding upfront resource allocation.

### Pattern 4: Cleanup with Iteration

When shutting down, iterate through the pool to release resources:

```
func (p Pool[T]) Cleanup(iteratee func(*T)) {
    for i := 0; i < cap(p); i++ {
        select {
        case elem := <-p:
            if elem != nil {
                iteratee(elem)
            }
        default:
        }
    }
}
```

**Sources:** [utils.go:119-130]()

The `Cleanup` method [utils.go:120-129]() uses a non-blocking select to drain the pool without deadlocking on in-use resources. The loop iterates exactly `cap(p)` times [utils.go:121](), and the `default` case [utils.go:127]() prevents blocking if some elements are still in use by other goroutines.

---

## Concurrency Control Mechanism

The pool's concurrency control is entirely channel-based, leveraging Go's built-in synchronization:

```mermaid
stateDiagram-v2
    [*] --> Available: "Pool initialized<br/>with N nil tokens"
    
    Available --> Acquired: "Get() blocks<br/>until token available"
    
    Acquired --> InUse: "Goroutine<br/>uses resource"
    
    InUse --> Available: "Put() returns<br/>resource to pool"
    
    Available --> [*]: "Cleanup()<br/>drains pool"
    
    note right of Available
        Buffered channel capacity
        determines max concurrency
    end note
    
    note right of Acquired
        Channel receive blocks
        if pool is exhausted
    end note
```

**Sources:** [utils.go:90-130]()

The channel's buffer size [utils.go:98]() acts as the concurrency limiter. When the pool is exhausted (all tokens in use), `Get` operations [utils.go:107]() block until another goroutine calls `Put`.

---

## Best Practices

### Resource Isolation

For page pools, always use incognito mode to prevent cross-contamination:

| Without Incognito | With Incognito |
|-------------------|----------------|
| Shared cookies across pages | Isolated browser contexts |
| localStorage leaks | Clean state per page |
| Cache interference | Independent caches |

**Sources:** [examples_test.go:579-582]()

### Error Handling in Create Functions

The `Get` method supports error-returning create functions. Use the non-Must variant when errors need handling:

**Sources:** [utils.go:105-112]()

The `Get` signature [utils.go:106]() accepts `func() (*T, error)`, allowing creation failures to propagate:

```
elem, err := pool.Get(func() (*Page, error) {
    return browser.Page("https://example.com")
})
if err != nil {
    // Handle creation error
}
defer pool.Put(elem)
```

### Pool Sizing Guidelines

| Use Case | Recommended Size | Rationale |
|----------|-----------------|-----------|
| CPU-bound automation | `runtime.GOMAXPROCS(0)` | Match CPU cores |
| I/O-bound scraping | `2-4x CPU cores` | Overlap I/O wait time |
| Memory-constrained | Based on `available_memory / instance_size` | Prevent OOM |
| Testing | `runtime.GOMAXPROCS(0)` | Match Go test parallelism |

**Sources:** [setup_test.go:80-89](), [examples_test.go:576,619]()

The test infrastructure [setup_test.go:80-89]() uses `runtime.GOMAXPROCS(0)` to align pool size with test parallelism.

### Cleanup Ordering

Always cleanup pools before closing the underlying browser:

```mermaid
graph TD
    Start["Application Shutdown"]
    PoolCleanup["pool.Cleanup(func(p) { p.MustClose() })"]
    BrowserClose["browser.MustClose()"]
    End["Resources Released"]
    
    Start --> PoolCleanup
    PoolCleanup --> BrowserClose
    BrowserClose --> End
```

**Sources:** [examples_test.go:607,651-653](), [setup_test.go:51-53]()

The cleanup order matters: close individual pages/browsers in the pool first, then close any shared resources.

---

## Implementation Details

### Channel-Based Design Rationale

Rod's `Pool[T]` implementation uses a buffered channel rather than a mutex-protected slice. This design choice provides several advantages:

| Aspect | Channel-Based | Mutex-Based Alternative |
|--------|---------------|-------------------------|
| Blocking | Built-in via channel receive | Requires condition variables |
| Fairness | FIFO order guaranteed | Must implement explicitly |
| Simplicity | ~40 lines of code | More complex state management |
| Composability | Works with `select` statements | Requires custom abstractions |

**Sources:** [utils.go:90-130]()

The complete implementation [utils.go:90-130]() demonstrates Go's philosophy: channels are first-class concurrency primitives that eliminate the need for explicit locking in many cases.

### Generic Type Implementation

Rod uses Go 1.18+ generics for the `Pool[T]` type, enabling type-safe pooling of any resource:

```
type Pool[T any] chan *T

func NewPool[T any](limit int) Pool[T] {
    p := make(chan *T, limit)
    for i := 0; i < limit; i++ {
        p <- nil
    }
    return p
}
```

**Sources:** [utils.go:94-103]()

The generic declaration [utils.go:94]() `type Pool[T any] chan *T` allows compile-time type checking while maintaining a single implementation. Helper constructors [utils.go:81-88]() provide convenient instantiation for common types like `NewPagePool` and `NewBrowserPool`.

---

## Summary

Rod's `Pool[T]` provides a minimal, channel-based solution for resource pooling with these characteristics:

- **Generic Implementation:** Works with any type (`Pool[Page]`, `Pool[Browser]`, `Pool[CustomType]`)
- **Channel-Based Concurrency:** Leverages Go's built-in synchronization
- **Lazy Initialization:** Creates resources only when needed
- **Thread-Safe:** Safe for concurrent access by multiple goroutines
- **Simple API:** Only four methods: `NewPool`, `Get`, `Put`, `Cleanup`

**Sources:** [utils.go:80-130](), [examples_test.go:571-654](), [setup_test.go:41-133]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-examples.yml](.github/workflows/check-examples.yml)
- [.github/workflows/check-issues.yml](.github/workflows/check-issues.yml)
- [.github/workflows/check-revision.yml](.github/workflows/check-revision.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-other-platforms.yml](.github/workflows/test-other-platforms.yml)
- [.golangci.yml](.golangci.yml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [go.work](go.work)
- [setup_test.go](setup_test.go)

</details>



This document provides an overview of the development infrastructure used to build, test, and validate the Rod library. It covers the internal testing framework, CI/CD pipeline, and Docker image generation. For details on specific testing subsystems, see [Testing Framework](#10.1), [CI/CD Pipeline](#10.2), and [Docker Images](#10.3).

## Test Infrastructure Architecture

The Rod library employs a comprehensive testing infrastructure built around browser instance pooling, CDP traffic interception, and goroutine leak detection. The system is designed to support parallel test execution while maintaining isolation between test cases.

```mermaid
graph TB
    subgraph "Test Entry Point"
        TestMain["TestMain()<br/>setup_test.go:43-58"]
        GoroutineCheck["gotrace.Check()<br/>Leak Detection"]
    end
    
    subgraph "Test Execution"
        SetupFunc["setup(t)<br/>setup_test.go:114-133"]
        TesterPool["testerPool<br/>rod.Pool[G]<br/>setup_test.go:41"]
        NewTester["newTester()<br/>setup_test.go:91-112"]
    end
    
    subgraph "Test State"
        GStruct["G struct<br/>setup_test.go:61-77"]
        Browser["browser *rod.Browser"]
        Page["page *rod.Page"]
        MockClient["mc *MockClient"]
    end
    
    subgraph "CDP Interception"
        MockClientStruct["MockClient<br/>setup_test.go:216-224"]
        StubCounter["stubCounter()<br/>setup_test.go:290-305"]
        Stub["stub()<br/>setup_test.go:311-335"]
        StubErr["stubErr()<br/>setup_test.go:339-343"]
        PrincipalClient["principal *cdp.Client"]
    end
    
    subgraph "Test Utilities"
        CheckLeaking["checkLeaking()<br/>setup_test.go:173-210"]
        EnableLog["enableCDPLog()"]
        HTMLHelper["html()<br/>blank()<br/>srcFile()"]
    end
    
    TestMain --> TesterPool
    TestMain --> GoroutineCheck
    
    SetupFunc --> TesterPool
    TesterPool --> NewTester
    NewTester --> GStruct
    
    GStruct --> Browser
    GStruct --> Page
    GStruct --> MockClient
    GStruct --> CheckLeaking
    
    MockClient --> MockClientStruct
    MockClientStruct --> PrincipalClient
    MockClientStruct --> StubCounter
    MockClientStruct --> Stub
    MockClientStruct --> StubErr
    
    SetupFunc --> HTMLHelper
    SetupFunc --> EnableLog
```

Sources: [setup_test.go:1-376]()

## Test Lifecycle and Browser Pooling

The test system uses a pool-based approach to reuse browser instances across test cases, significantly reducing total test execution time. Each test receives a pre-initialized browser and page from the pool, uses it during execution, and returns it to the pool upon completion.

```mermaid
sequenceDiagram
    participant T as "Test Function"
    participant Setup as "setup(t)"
    participant Pool as "testerPool<br/>rod.Pool[G]"
    participant New as "newTester()"
    participant G as "G struct"
    participant Cleanup as "Test Cleanup"
    
    T->>Setup: Call setup(t)
    Setup->>Pool: MustGet(newTester)
    
    alt Pool has available tester
        Pool-->>Setup: Return cached G
    else Pool needs new tester
        Pool->>New: Create new tester
        New->>New: Launch browser via launcher.New()
        New->>New: Create MockClient
        New->>New: Connect rod.Browser
        New-->>Pool: Return new G
        Pool-->>Setup: Return new G
    end
    
    Setup->>G: Initialize got.G, mc.t, mc.log
    Setup->>G: checkLeaking() setup
    Setup->>G: Navigate to blank page
    Setup-->>T: Return initialized G
    
    T->>T: Execute test logic
    
    T->>Cleanup: t.Cleanup() triggered
    Cleanup->>G: Close extra pages
    Cleanup->>G: Verify no leaking state
    Cleanup->>G: Reset MockClient call
    Cleanup->>Pool: Put(tester) back to pool
    
    Note over Pool: Browser instance reused<br/>for next test
```

Sources: [setup_test.go:80-89](), [setup_test.go:91-112](), [setup_test.go:114-133]()

## MockClient CDP Interception System

The `MockClient` provides three mechanisms for intercepting and controlling CDP traffic during tests: `stubCounter` for discovering which calls to intercept, `stub` for replacing call responses, and `stubErr` for injecting errors.

| Method | Purpose | Usage |
|--------|---------|-------|
| `stubCounter()` | Log all CDP calls with counts | Identify the nth call to intercept |
| `stub(nth, proto, fn)` | Replace nth call with custom response | Control exact CDP response data |
| `stubErr(nth, proto)` | Inject error on nth call | Test error handling paths |

### MockClient Structure

```mermaid
graph LR
    subgraph "MockClient Fields"
        ID["id string<br/>Unique test ID"]
        T["t got.Testable<br/>Test context"]
        Log["log *log.Logger<br/>CDP log file"]
        Principal["principal *cdp.Client<br/>Real CDP client"]
        Call["call Call<br/>Interceptor function"]
    end
    
    subgraph "Call Flow"
        GetCall["getCall()<br/>setup_test.go:253-261"]
        SetCall["setCall(fn)<br/>setup_test.go:263-272"]
        ResetCall["resetCall()<br/>setup_test.go:274-278"]
    end
    
    subgraph "Stubbing Methods"
        Counter["stubCounter()<br/>Count and log all calls"]
        StubMethod["stub(nth, proto, fn)<br/>Replace nth call"]
        StubErrMethod["stubErr(nth, proto)<br/>Error on nth call"]
    end
    
    GetCall --> Call
    SetCall --> Call
    ResetCall --> Call
    
    Counter --> SetCall
    StubMethod --> SetCall
    StubErrMethod --> StubMethod
    
    Call --> Principal
```

Sources: [setup_test.go:216-343]()

### Example: Using stubCounter

The `stubCounter` method logs all CDP calls to stdout, helping developers identify which call to intercept:

```
[stubCounter] begin
[stubCounter] 1, proto.DOMResolveNode{}
[stubCounter] 1, proto.RuntimeCallFunctionOn{}
[stubCounter] 2, proto.RuntimeCallFunctionOn{}
```

This output indicates that the 2nd `RuntimeCallFunctionOn` call is the one to intercept.

Sources: [setup_test.go:280-305]()

## Goroutine Leak Detection

The test framework enforces strict goroutine discipline using the `gotrace` library. Both `TestMain` and individual test cases check for leaked goroutines.

```mermaid
graph TB
    subgraph "Global Leak Check"
        TestMain2["TestMain<br/>setup_test.go:43-58"]
        GlobalCheck["gotrace.Check(0)<br/>After all tests"]
        IgnorePollWait["Ignore internal/poll.runtime_pollWait"]
    end
    
    subgraph "Per-Test Leak Check"
        CheckLeaking2["checkLeaking()<br/>setup_test.go:173-210"]
        TraceSetup["gotrace.CheckLeak(g.Testable)"]
        TimeoutCheck["DoAfter(*TimeoutEach)<br/>Panic after timeout"]
        CleanupCheck["Cleanup: close extra pages<br/>verify no FetchEnable leak"]
    end
    
    subgraph "Leak Detection Rules"
        IgnoreCurrent["gotrace.IgnoreCurrent()<br/>Ignore test goroutine"]
        IgnoreNonChildren["gotrace.IgnoreNonChildren()<br/>Only check children"]
    end
    
    TestMain2 --> GlobalCheck
    GlobalCheck --> IgnorePollWait
    
    CheckLeaking2 --> TraceSetup
    CheckLeaking2 --> TimeoutCheck
    CheckLeaking2 --> CleanupCheck
    
    TraceSetup --> IgnoreCurrent
    TraceSetup --> IgnoreNonChildren
    
    CleanupCheck --> FetchEnableCheck["Check LoadState(FetchEnable)<br/>setup_test.go:203-206"]
```

Sources: [setup_test.go:43-58](), [setup_test.go:173-210](), [go.mod:9-12]()

## CI/CD Pipeline Architecture

The Rod project uses GitHub Actions for continuous integration across multiple platforms, with separate workflows for different validation tasks.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to any branch"]
        PR["Pull Request"]
        Schedule["Scheduled Cron Jobs"]
        IssueEvent["Issue Opened/Edited"]
    end
    
    subgraph "Test Workflows"
        LinuxTest["test-linux.yml<br/>Race, Coverage<br/>Go 1.22"]
        MacTest["test-other-platforms.yml<br/>macOS Tests<br/>Go 1.22"]
        WindowsTest["test-other-platforms.yml<br/>Windows Tests<br/>Go 1.22"]
        OldGoTest["test-other-platforms.yml<br/>Go 1.18 Compat"]
    end
    
    subgraph "Build Workflows"
        DockerAMD["docker.yml<br/>AMD64 Build"]
        DockerARM["docker.yml<br/>ARM Build"]
    end
    
    subgraph "Validation Workflows"
        CheckExamples["check-examples.yml<br/>Daily: 3:23 AM"]
        CheckRevision["check-revision.yml<br/>Monthly: 1st day"]
        CheckIssues["check-issues.yml<br/>On issue events"]
    end
    
    subgraph "Artifacts"
        Coverage["coverage.out"]
        CDPLogs["tmp/cdp-log<br/>Debug logs"]
        DockerImages["ghcr.io/go-rod/rod<br/>:latest, :dev"]
        FontsPDF["tmp/fonts.pdf<br/>Font review"]
    end
    
    Push --> LinuxTest
    Push --> MacTest
    Push --> WindowsTest
    Push --> DockerAMD
    Push --> DockerARM
    
    PR --> LinuxTest
    PR --> MacTest
    PR --> WindowsTest
    
    Schedule --> CheckExamples
    Schedule --> CheckRevision
    
    IssueEvent --> CheckIssues
    
    LinuxTest --> Coverage
    LinuxTest --> CDPLogs
    MacTest --> CDPLogs
    WindowsTest --> CDPLogs
    
    DockerAMD --> DockerImages
    DockerAMD --> FontsPDF
    DockerARM --> DockerImages
```

Sources: [.github/workflows/test-linux.yml:1-37](), [.github/workflows/test-other-platforms.yml:1-59](), [.github/workflows/docker.yml:1-58](), [.github/workflows/check-examples.yml:1-23](), [.github/workflows/check-revision.yml:1-21](), [.github/workflows/check-issues.yml:1-25]()

## Linux Test Workflow Details

The primary test workflow runs on Linux with race detection and enforces 100% code coverage.

| Step | Command | Purpose |
|------|---------|---------|
| Setup Go | `actions/setup-go@v5` | Install Go 1.22 |
| Generate | `go generate` | Generate protocol definitions |
| Test | `go run ./lib/utils/ci-test` | Run tests with race detector |
| Coverage Check | `go run github.com/ysmood/got/cmd/check-cov` | Enforce 100% coverage |
| Upload Artifacts | `actions/upload-artifact@v4` | Save CDP logs and coverage |

The test command targets multiple packages:

```
-race -coverprofile=coverage.out -run=^Test . ./lib/utils ./lib/proto ./lib/cdp ./lib/defaults ./lib/devices ./lib/launcher ./lib/input
```

Sources: [.github/workflows/test-linux.yml:14-37]()

## Multi-Platform Testing

The `test-other-platforms.yml` workflow ensures Rod works correctly across operating systems and Go versions.

```mermaid
graph TB
    subgraph "macOS Job"
        MacSetup["Setup Go 1.22"]
        MacTest["ci-test -timeout-each=2m"]
        MacArtifact["Upload cdp-log-macos"]
    end
    
    subgraph "Windows Job"
        WinSetup["Setup Go 1.22"]
        WinTest["ci-test -timeout-each=2m"]
        WinArtifact["Upload cdp-log-windows"]
    end
    
    subgraph "Old Go Job"
        OldGoSetup["Setup Go 1.18"]
        OldGoBuild["go build lib/examples/translator"]
        Note["Build-only validation<br/>No test execution"]
    end
    
    MacSetup --> MacTest
    MacTest --> MacArtifact
    
    WinSetup --> WinTest
    WinTest --> WinArtifact
    
    OldGoSetup --> OldGoBuild
    OldGoBuild --> Note
```

Sources: [.github/workflows/test-other-platforms.yml:11-59]()

## Docker Build System

The Docker workflow builds multi-architecture images for both AMD64 and ARM platforms. Images are published to GitHub Container Registry.

| Architecture | Runner | Build Tool | Tag Strategy |
|--------------|--------|------------|--------------|
| AMD64 | ubuntu-22.04 | `go run ./lib/docker` | Based on `$GITHUB_REF` |
| ARM | ubuntu-22.04 | `go run ./lib/docker` (ARCH=arm) | Based on `$GITHUB_REF` |

Image tags:
- `latest` - Built from main branch
- Semver tags - Built from git tags (e.g., `v1.2.3`)
- `dev` - Development builds

The build process:
1. Sets up Go 1.22 and QEMU for cross-platform building
2. Runs `go run ./lib/docker $GITHUB_REF` with GitHub token
3. Publishes images to `ghcr.io/go-rod/rod`
4. Uploads `tmp/fonts.pdf` for font validation
5. Uploads CDP logs for debugging

Sources: [.github/workflows/docker.yml:1-58]()

## Scheduled Validation Jobs

The project runs three scheduled jobs to maintain code quality and detect issues early.

```mermaid
graph LR
    subgraph "check-examples.yml"
        ExamplesCron["Daily: 3:23 AM UTC"]
        ExamplesRun["go test -run Example ./..."]
        E2ETest["go test ./lib/examples/e2e-testing"]
    end
    
    subgraph "check-revision.yml"
        RevisionCron["Monthly: 1st day"]
        RevisionCheck["go run ./lib/launcher/revision"]
        RevisionGen["go generate"]
    end
    
    subgraph "check-issues.yml"
        IssueTrigger["On issue opened/edited"]
        IssueCheck["cd lib/utils/check-issue && go run ."]
    end
    
    ExamplesCron --> ExamplesRun
    ExamplesRun --> E2ETest
    
    RevisionCron --> RevisionCheck
    RevisionCheck --> RevisionGen
    
    IssueTrigger --> IssueCheck
```

Sources: [.github/workflows/check-examples.yml:1-23](), [.github/workflows/check-revision.yml:1-21](), [.github/workflows/check-issues.yml:1-25]()

## Development Dependencies

The Rod library depends on several testing and development libraries maintained by the same author.

| Dependency | Version | Purpose |
|------------|---------|---------|
| `github.com/ysmood/got` | v0.40.0 | Testing framework with parallel execution |
| `github.com/ysmood/gotrace` | v0.6.0 | Goroutine leak detection |
| `github.com/ysmood/leakless` | v0.9.0 | Browser process management |
| `github.com/ysmood/gson` | v0.7.3 | JSON manipulation for CDP |
| `github.com/ysmood/fetchup` | v0.2.3 | Download utilities for launcher |
| `github.com/ysmood/goob` | v0.4.0 | Utilities |

Sources: [go.mod:1-15](), [go.sum:1-15]()

## Code Quality Tools

The project uses `golangci-lint` with a comprehensive linter configuration.

### Enabled Linters

The configuration enables all linters by default, then explicitly disables:
- Development-specific linters (`gochecknoinits`, `paralleltest`, `testpackage`)
- Opinionated style linters (`wsl`, `nlreturn`, `varnamelen`)
- Context-aware linters that conflict with Rod's design (`wrapcheck`, `gosec`, `contextcheck`)

### Complexity Limits

| Metric | Limit | Purpose |
|--------|-------|---------|
| Cyclomatic Complexity | 15 | Maximum function complexity |
| Nested If Depth | 6 | Maximum nesting level |
| Function Length | 120 lines | Maximum function size |

### Path-Specific Exclusions

- `_test.go`: Exempt from `lll`, `funlen`, `dupword`, `goconst`
- `lib/proto/`: Generated code, exempt from most linters
- `lib/examples/`: Exempt from `forbidigo`, `noctx`, `gocritic`
- `examples_test.go`: Exempt from `forbidigo`, `noctx`, `gocritic`

Sources: [.golangci.yml:1-111]()

## Workspace Configuration

The project uses Go workspaces to manage multiple modules:

```
go 1.22

use (
    .
    ./lib/examples/custom-websocket
    ./lib/examples/e2e-testing
    ./lib/utils/check-issue
)
```

This allows the main Rod module and example modules to be developed together while maintaining separate `go.mod` files.

Sources: [go.work:1-9]()

## Test Logging and Debugging

Each test execution generates detailed CDP logs organized by mock client ID and test name.

### Log Directory Structure

```
tmp/cdp-log/
└── 2024-01-02_15-04-05/
    ├── 01/
    │   ├── _.log
    │   └── TestBrowserPages.log
    ├── 02/
    │   ├── _.log
    │   └── TestPageNavigate.log
    └── ...
```

- Directory name: Timestamp of test run
- Subdirectories: Mock client ID (01, 02, etc.)
- `_.log`: Initial connection log
- `TestName.log`: Per-test CDP traffic

The logs capture all CDP communication, making it easy to debug failed tests or understand browser behavior.

Sources: [setup_test.go:31-32](), [setup_test.go:126](), [setup_test.go:228-239]()

## Test Parallelization

The test framework supports configurable parallelization with automatic detection:

```go
parallel := got.Parallel()
if parallel == 0 {
    parallel = runtime.GOMAXPROCS(0)
}
```

The tester pool size matches the parallel execution count, ensuring each parallel test has a dedicated browser instance. Individual tests call `t.Parallel()` unless running with `got.Parallel() == 1`.

Sources: [setup_test.go:80-89](), [setup_test.go:117-119]()

## Coverage Enforcement

The Linux test workflow enforces 100% code coverage using `github.com/ysmood/got/cmd/check-cov`. The coverage report is generated with:

```
-coverprofile=coverage.out
```

And validated by running:

```
go run github.com/ysmood/got/cmd/check-cov@latest
```

This strict requirement ensures all code paths are tested, including error handling.

Sources: [.github/workflows/test-linux.yml:26-28]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [setup_test.go](setup_test.go)

</details>



## Purpose and Scope

This document describes Rod's internal testing framework, which provides infrastructure for testing browser automation features with CDP protocol interception, browser instance pooling, and leak detection. The framework is defined primarily in [setup_test.go]() and used throughout the test suite to ensure code quality and reliability.

For information about CI/CD pipeline and automated testing workflows, see [CI/CD Pipeline](#10.2). For production usage patterns like resource pooling for end users, see [Resource Pooling](#9.5).

---

## Overview

The testing framework provides three core capabilities:

| Capability | Primary Component | Purpose |
|------------|------------------|---------|
| Browser Instance Management | `TesterPool` | Reuse browser instances across tests for performance |
| CDP Protocol Interception | `MockClient` | Stub, mock, and inject errors into CDP calls |
| Leak Detection | `gotrace` integration | Detect goroutine and resource leaks |

The framework enforces 100% code coverage by enabling tests to exercise error paths through CDP call interception.

Sources: [setup_test.go:1-376](), [.github/CONTRIBUTING.md:80-100]()

---

## Core Testing Architecture

```mermaid
graph TB
    subgraph "Test Entry Point"
        TestMain["TestMain()<br/>setup_test.go:43"]
        TesterPool["testerPool<br/>rod.Pool[G]<br/>setup_test.go:41"]
        LeakDetection["gotrace.Check()<br/>setup_test.go:55"]
    end
    
    subgraph "Test Execution"
        TestFunc["TestXxx(t *testing.T)"]
        SetupFunc["setup(t)<br/>setup_test.go:114"]
        GTester["G struct<br/>setup_test.go:60"]
    end
    
    subgraph "G Tester Components"
        GotG["got.G<br/>Test assertions"]
        MockClient["MockClient<br/>setup_test.go:216"]
        Browser["Browser instance<br/>Pooled & reused"]
        Page["Page instance<br/>Pooled & reused"]
        CancelTimeout["cancelTimeout<br/>TimeoutEach limiter"]
    end
    
    subgraph "MockClient System"
        Principal["principal *cdp.Client<br/>Real CDP connection"]
        CallFunc["call Call<br/>Interceptor function"]
        EventChan["event <-chan *cdp.Event"]
        LogFile["log *log.Logger<br/>tmp/cdp-log/{id}/{test}.log"]
    end
    
    TestMain -->|initializes| TesterPool
    TestMain -->|runs| TestFunc
    TestMain -->|cleanup checks| LeakDetection
    
    TestFunc -->|calls| SetupFunc
    SetupFunc -->|gets from pool| TesterPool
    SetupFunc -->|returns| GTester
    
    GTester -->|contains| GotG
    GTester -->|contains| MockClient
    GTester -->|contains| Browser
    GTester -->|contains| Page
    GTester -->|contains| CancelTimeout
    
    MockClient -->|wraps| Principal
    MockClient -->|intercepts via| CallFunc
    MockClient -->|forwards events| EventChan
    MockClient -->|writes to| LogFile
    
    style TestMain fill:#e1f5ff
    style GTester fill:#ffe1e1
    style MockClient fill:#f5e1ff
```

**Testing Framework Architecture**: Tests execute through `TestMain`, which manages a pool of `G` tester instances. Each `G` contains a `MockClient` that wraps the real CDP client, enabling protocol interception. After all tests complete, goroutine leak detection runs.

Sources: [setup_test.go:41-58](), [setup_test.go:60-77](), [setup_test.go:216-240]()

---

## G Tester Structure

The `G` struct at [setup_test.go:60-77]() serves as the main test fixture, combining assertion helpers, mocked CDP client, and pooled browser resources.

```go
type G struct {
    got.G                    // Assertion and helper methods
    mc *MockClient          // Mock CDP client for interception
    browser *rod.Browser    // Pooled browser instance
    page *rod.Page         // Pooled page instance
    cancelTimeout func()    // Cancel TimeoutEach timer
}
```

| Field | Type | Purpose |
|-------|------|---------|
| `got.G` | Embedded | Provides `E()`, `Eq()`, `Has()`, `Cleanup()`, etc. |
| `mc` | `*MockClient` | Intercepts and logs CDP protocol calls |
| `browser` | `*rod.Browser` | Random browser from pool, must be reset if modified |
| `page` | `*rod.Page` | Random page from pool, must be reset if modified |
| `cancelTimeout` | `func()` | Cancels the per-test timeout configured by `-timeout-each` |

Sources: [setup_test.go:60-77]()

---

## Test Lifecycle

```mermaid
stateDiagram-v2
    [*] --> TestMainStart
    
    TestMainStart --> PoolInit: Initialize testerPool
    PoolInit --> PreloadBrowser: launcher.NewBrowser().MustGet()
    
    PreloadBrowser --> RunTests: m.Run()
    
    RunTests --> TestStart: For each test
    TestStart --> SetupCall: setup(t)
    
    SetupCall --> GetFromPool: testerPool.MustGet(newTester)
    GetFromPool --> CheckExisting: Pool has instance?
    
    CheckExisting --> ReuseInstance: Yes
    CheckExisting --> CreateNew: No
    
    CreateNew --> LaunchBrowser: launcher.New().MustLaunch()
    LaunchBrowser --> CreateMockClient: newMockClient(u)
    CreateMockClient --> ConnectBrowser: rod.New().Client(mc).MustConnect()
    ConnectBrowser --> PoolInsert: Return new G
    
    ReuseInstance --> ConfigureTest: Set got.G, mc.t, mc.log
    PoolInsert --> ConfigureTest
    
    ConfigureTest --> EnableLeakCheck: checkLeaking()
    EnableLeakCheck --> NavigateBlank: page.MustNavigate("")
    NavigateBlank --> TestExecution: Return G to test
    
    TestExecution --> TestCleanup: t.Cleanup()
    TestCleanup --> CloseOtherPages: Close non-pooled pages
    CloseOtherPages --> CheckLeaks: Verify no state leaks
    CheckLeaks --> ResetStubs: mc.setCall(nil)
    ResetStubs --> ReturnToPool: testerPool.Put(tester)
    
    ReturnToPool --> TestStart: Next test
    ReturnToPool --> AllTestsDone: All tests complete
    
    AllTestsDone --> PoolCleanup: testerPool.Cleanup()
    PoolCleanup --> CloseBrowsers: browser.MustClose() for each
    CloseBrowsers --> FinalLeakCheck: gotrace.Check()
    FinalLeakCheck --> TestMainExit: os.Exit(code)
    
    TestMainExit --> [*]
    
    note right of GetFromPool
        Pool size = GOMAXPROCS(0)
        or got.Parallel()
    end note
    
    note right of EnableLeakCheck
        Sets TimeoutEach timer
        Records goroutine snapshot
    end note
    
    note right of CheckLeaks
        Fails if FetchEnable leaked
        Fails if stub not reset
    end note
```

**Test Lifecycle State Machine**: Tests reuse browser instances from a pool for performance. Each test gets a configured `G` instance, runs with leak detection enabled, and returns the instance to the pool after cleanup verification.

Sources: [setup_test.go:43-58](), [setup_test.go:80-89](), [setup_test.go:91-112](), [setup_test.go:114-133](), [setup_test.go:173-210]()

---

## MockClient CDP Interception

The `MockClient` at [setup_test.go:216-279]() wraps the real CDP client to enable protocol call interception for testing error paths and validating call sequences.

### MockClient Structure

```go
type MockClient struct {
    sync.RWMutex
    id        string          // Numeric identifier for logging
    t         got.Testable    // Current test context
    log       *log.Logger     // Per-test log file
    principal *cdp.Client     // Real CDP connection
    call      Call            // Interceptor function (nil = passthrough)
    event     <-chan *cdp.Event
}
```

The `Call` type signature at [setup_test.go:212]():
```go
type Call func(ctx context.Context, sessionID, method string, params interface{}) ([]byte, error)
```

### Call Interception Flow

```mermaid
graph TB
    UserCode["Test code calls<br/>page.MustClick()"]
    
    RodMethod["Rod internal method<br/>proto.DOMScrollIntoViewIfNeeded.Call()"]
    
    MockClientCall["MockClient.Call()<br/>setup_test.go:249"]
    
    GetCallCheck{"mc.getCall()"}
    
    InterceptorSet["Interceptor function<br/>mc.call != nil"]
    
    Passthrough["Principal.Call()<br/>Real CDP request"]
    
    StubCounter["stubCounter()<br/>Log call count"]
    Stub["stub()<br/>Replace nth call"]
    StubErr["stubErr()<br/>Inject error"]
    
    CustomLogic["Custom test logic<br/>Modify request/response"]
    
    ResetCall["mc.resetCall()<br/>Clear interceptor"]
    
    Response["Return []byte, error"]
    
    UserCode --> RodMethod
    RodMethod --> MockClientCall
    MockClientCall --> GetCallCheck
    
    GetCallCheck -->|call == nil| Passthrough
    GetCallCheck -->|call != nil| InterceptorSet
    
    InterceptorSet -.example.-> StubCounter
    InterceptorSet -.example.-> Stub
    InterceptorSet -.example.-> StubErr
    
    Stub --> CustomLogic
    CustomLogic -->|optional| Passthrough
    CustomLogic --> ResetCall
    
    StubErr --> ResetCall
    
    ResetCall --> Response
    Passthrough --> Response
    
    Response --> RodMethod
    RodMethod --> UserCode
    
    style MockClientCall fill:#e1f5ff
    style InterceptorSet fill:#ffe1e1
    style CustomLogic fill:#f5e1ff
```

**CDP Call Interception Flow**: All CDP calls route through `MockClient.Call()`, which delegates to an optional interceptor function. Test code sets interceptors using `stub()`, `stubErr()`, or `stubCounter()` to control behavior.

Sources: [setup_test.go:212](), [setup_test.go:249-261](), [setup_test.go:263-272]()

---

## Stubbing Mechanisms

The framework provides three stubbing utilities to intercept CDP protocol calls.

### stubCounter

The `stubCounter()` method at [setup_test.go:290-305]() logs all CDP calls with their occurrence count to stdout. This helps identify which call to intercept.

**Example output:**
```
[stubCounter] begin
[stubCounter] 1, proto.DOMResolveNode{}
[stubCounter] 1, proto.RuntimeCallFunctionOn{}
[stubCounter] 2, proto.RuntimeCallFunctionOn{}
```

**Usage pattern:**
```go
g := setup(t)
g.mc.stubCounter()
// ... perform action ...
// Check stdout to see call sequence
```

Sources: [setup_test.go:280-305]()

### stub

The `stub()` method at [setup_test.go:311-335]() replaces the nth occurrence of a specific CDP method with custom logic.

**Function signature:**
```go
func (mc *MockClient) stub(nth int, p proto.Request, fn func(send StubSend) (gson.JSON, error))
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `nth` | `int` | Which occurrence to intercept (1-indexed) |
| `p` | `proto.Request` | Protocol method to filter (e.g., `proto.RuntimeCallFunctionOn{}`) |
| `fn` | Function | Custom handler that can call original via `send()` |

**Example from tests:**
```go
g.mc.stub(1, proto.RuntimeCallFunctionOn{}, func(send StubSend) (gson.JSON, error) {
    // Modify the call or return custom data
    original, err := send()  // Call real CDP if needed
    // ... modify original ...
    return modifiedJSON, nil
})
```

The stub automatically resets after being triggered once.

Sources: [setup_test.go:307-335]()

### stubErr

The `stubErr()` method at [setup_test.go:339-343]() injects an error on the nth occurrence of a CDP method. This is the primary mechanism for achieving 100% error path coverage.

**Function signature:**
```go
func (mc *MockClient) stubErr(nth int, p proto.Request)
```

**Example usage:**
```go
g.mc.stubErr(1, proto.DOMScrollIntoViewIfNeeded{})
err := page.MustElement("button").Click()
// err should be "mock error"
```

Sources: [setup_test.go:339-343](), [.github/CONTRIBUTING.md:94-100]()

---

## Leak Detection System

The framework detects two types of leaks: goroutine leaks and CDP state leaks.

### Goroutine Leak Detection

```mermaid
graph TB
    subgraph "Test Start"
        CheckLeaking["checkLeaking()<br/>setup_test.go:173"]
        SnapshotGoroutines["gotrace.Get(false)[0]<br/>Record current goroutine"]
        SetTimeout["DoAfter(*TimeoutEach)<br/>Default: 1 minute"]
        CleanupHook["Cleanup() hook<br/>Run after test"]
    end
    
    subgraph "During Test"
        TestExecution["Test executes<br/>May spawn goroutines"]
        TimeoutCheck{"Timeout<br/>reached?"}
        DumpGoroutines["gotrace.Get(true)<br/>Dump all goroutines"]
        PanicTimeout["panic()<br/>Test timeout"]
    end
    
    subgraph "Test Cleanup"
        CleanupRun["Cleanup() executes"]
        FailCheck{"Test<br/>failed?"}
        VerifyLeak["gotrace.CheckLeak()<br/>Compare snapshots"]
        IgnoreFilters["IgnoreCurrent()<br/>IgnoreNonChildren()"]
        LeakFound{"Leak<br/>detected?"}
        ReportLeak["Fail test<br/>Report leaked goroutines"]
    end
    
    subgraph "TestMain Cleanup"
        AllTestsDone["All tests complete"]
        FinalCheck["gotrace.Check()<br/>setup_test.go:55"]
        IgnorePollWait["IgnoreFuncs()<br/>internal/poll.runtime_pollWait"]
        GlobalLeakFound{"Global<br/>leak?"}
        ExitFail["log.Fatal()<br/>Exit code 1"]
    end
    
    CheckLeaking --> SnapshotGoroutines
    SnapshotGoroutines --> SetTimeout
    SetTimeout --> CleanupHook
    CleanupHook --> TestExecution
    
    TestExecution --> TimeoutCheck
    TimeoutCheck -->|Yes| DumpGoroutines
    DumpGoroutines --> PanicTimeout
    TimeoutCheck -->|No| CleanupRun
    
    CleanupRun --> FailCheck
    FailCheck -->|Yes| AllTestsDone
    FailCheck -->|No| VerifyLeak
    VerifyLeak --> IgnoreFilters
    IgnoreFilters --> LeakFound
    LeakFound -->|Yes| ReportLeak
    LeakFound -->|No| AllTestsDone
    
    AllTestsDone --> FinalCheck
    FinalCheck --> IgnorePollWait
    IgnorePollWait --> GlobalLeakFound
    GlobalLeakFound -->|Yes| ExitFail
    GlobalLeakFound -->|No| TestExecution
    
    style CheckLeaking fill:#e1f5ff
    style VerifyLeak fill:#ffe1e1
    style FinalCheck fill:#f5e1ff
```

**Goroutine Leak Detection Flow**: Each test records a goroutine snapshot at start and verifies no child goroutines leak at cleanup. The timeout mechanism dumps goroutine stacks if a test hangs. Final leak detection runs in `TestMain` after all tests.

The leak detection at [setup_test.go:173-188]() uses `gotrace.CheckLeak()` with filters to ignore:
- The current test goroutine (`IgnoreCurrent()`)
- Goroutines not spawned by the test (`IgnoreNonChildren()`)

The global check at [setup_test.go:55-57]() ignores `internal/poll.runtime_pollWait`, which is a known Go runtime goroutine.

Sources: [setup_test.go:173-210](), [setup_test.go:55-57](), [.github/CONTRIBUTING.md:119-122]()

### CDP State Leak Detection

The cleanup hook at [setup_test.go:189-209]() verifies that tests don't leak CDP state:

```go
// Close all pages except g.page
res, err := proto.TargetGetTargets{}.Call(g.browser)
g.E(err)
for _, info := range res.TargetInfos {
    if info.TargetID != g.page.TargetID {
        g.E(proto.TargetCloseTarget{TargetID: info.TargetID}.Call(g.browser))
    }
}

// Check for leaked FetchEnable state
if g.browser.LoadState(g.page.SessionID, &proto.FetchEnable{}) {
    g.Logf("leaking FetchEnable")
    g.FailNow()
}

// Check for leaked stub
g.mc.setCall(nil)  // Fails if stub not reset
```

This ensures:
1. Extra pages created during tests are closed
2. Network interception (`FetchEnable`) is disabled
3. MockClient stubs are cleared

Sources: [setup_test.go:189-209](), [setup_test.go:263-272]()

---

## Test Setup and Helper Functions

### setup Function

The `setup()` function at [setup_test.go:114-133]() is the standard entry point for tests:

```go
func setup(t *testing.T) G {
    t.Helper()
    
    if got.Parallel() != 1 {
        t.Parallel()  // Enable parallel execution
    }
    
    tester := testerPool.MustGet(newTester)
    t.Cleanup(func() { testerPool.Put(tester) })
    
    tester.G = got.New(t)
    tester.mc.t = t
    tester.mc.log.SetOutput(tester.Open(true, filepath.Join(LogDir, tester.mc.id, t.Name()+".log")))
    
    tester.checkLeaking()
    tester.page.MustNavigate("")
    
    return *tester
}
```

**Setup steps:**
1. Enable parallel execution (unless `-parallel=1`)
2. Get tester from pool (creates new if needed)
3. Register cleanup to return to pool
4. Configure test context and logging
5. Enable leak detection
6. Navigate page to blank state

Sources: [setup_test.go:114-133]()

### Helper Methods on G

| Method | Purpose | Location |
|--------|---------|----------|
| `enableCDPLog()` | Enable CDP protocol logging to stdout | [setup_test.go:135-137]() |
| `blank()` | Get URL to blank HTML fixture | [setup_test.go:143-145]() |
| `html(content)` | Serve custom HTML content | [setup_test.go:147-149]() |
| `srcFile(path)` | Convert fixture path to `file://` URL | [setup_test.go:155-160]() |
| `newPage(u...)` | Create temporary page with auto-cleanup | [setup_test.go:162-171]() |

Sources: [setup_test.go:135-171]()

---

## Test Pool Configuration

The `newTesterPool()` function at [setup_test.go:80-89]() creates a pool with size based on parallelism:

```go
func newTesterPool() rod.Pool[G] {
    parallel := got.Parallel()
    if parallel == 0 {
        parallel = runtime.GOMAXPROCS(0)
    }
    
    fmt.Println("parallel test", parallel)
    
    return rod.NewPool[G](parallel)
}
```

**Pool sizing strategy:**
- Uses `got.Parallel()` if set via `-parallel` flag
- Falls back to `GOMAXPROCS(0)` (number of CPU cores)
- Default test execution uses all available cores

The pool prevents creating too many browser instances, which would exhaust system resources.

Sources: [setup_test.go:80-89](), [.github/CONTRIBUTING.md:119-122]()

---

## Browser Instance Creation

The `newTester()` function at [setup_test.go:91-112]() creates a new test fixture:

```go
func newTester() *G {
    u := launcher.New().Set("proxy-bypass-list", "<-loopback>").NoSandbox(true).MustLaunch()
    
    mc := newMockClient(u)
    
    browser := rod.New().Client(mc).MustConnect().MustIgnoreCertErrors(false)
    
    pages := browser.MustPages()
    
    var page *rod.Page
    if pages.Empty() {
        page = browser.MustPage()
    } else {
        page = pages.First()
    }
    
    return &G{
        mc:      mc,
        browser: browser,
        page:    page,
    }
}
```

**Configuration details:**
- Launches browser with `proxy-bypass-list: <-loopback>` to avoid proxy for localhost
- Disables sandbox with `NoSandbox(true)` for CI environments
- Wraps connection in `MockClient` for interception
- Reuses existing page if available (after browser restart)

Sources: [setup_test.go:91-112]()

---

## CDP Logging

### Log File Structure

```
tmp/cdp-log/
├── 2024-01-15_10-30-45/          # Test run timestamp
│   ├── 01/                        # MockClient ID
│   │   ├── _.log                  # Initialization log
│   │   ├── TestClick.log          # Per-test CDP logs
│   │   ├── TestInput.log
│   │   └── ...
│   ├── 02/
│   │   └── ...
│   └── ...
```

The `LogDir` variable at [setup_test.go:31]() configures the output directory using current timestamp.

### Log Creation

The `newMockClient()` function at [setup_test.go:228-240]() creates log infrastructure:

```go
func newMockClient(u string) *MockClient {
    id := fmt.Sprintf("%02d", atomic.AddInt32(&mockClientCount, 1))
    
    // Create init log file
    utils.E(os.MkdirAll(filepath.Join(LogDir, id), 0o755))
    f, err := os.Create(filepath.Join(LogDir, id, "_.log"))
    log := log.New(f, "", log.Ltime)
    utils.E(err)
    
    client := cdp.New().Logger(utils.MultiLogger(defaults.CDP, log)).Start(cdp.MustConnectWS(u))
    
    return &MockClient{id: id, principal: client, log: log}
}
```

Each `MockClient` gets:
- Unique numeric ID (01, 02, 03...)
- Directory under `LogDir`
- Initialization log (`_.log`)
- Logger that writes to both default output and file

During test execution, [setup_test.go:126]() updates the log file per test:
```go
tester.mc.log.SetOutput(tester.Open(true, filepath.Join(LogDir, tester.mc.id, t.Name()+".log")))
```

Sources: [setup_test.go:31](), [setup_test.go:228-240](), [setup_test.go:126](), [.github/CONTRIBUTING.md:49-51]()

---

## Coverage Requirements

### 100% Coverage Enforcement

The testing framework enforces 100% code coverage as documented in [.github/CONTRIBUTING.md:80-82]():

> If the code coverage is less than 100%, the CI will fail.

To achieve this, the stubbing mechanisms enable testing error paths that are difficult to trigger naturally:

**Example pattern:**
```go
// Test error path for DOM scroll failure
g.mc.stubErr(1, proto.DOMScrollIntoViewIfNeeded{})
err := page.Element("button").Click()
g.Has(err.Error(), "mock error")
```

### Viewing Coverage

From [.github/CONTRIBUTING.md:85-93]():
```bash
go test -coverprofile=coverage.out ./...
go tool cover -html=coverage.out
```

This generates an HTML report showing covered and uncovered lines.

Sources: [.github/CONTRIBUTING.md:80-100]()

---

## Test Execution Commands

### Basic Test Run

```bash
go test
```

Runs all tests with parallel execution enabled.

### Run Specific Test

```bash
go test -run=^TestClick$
```

Runs only `TestClick` function.

### Enable Headed Mode

```bash
go test -rod=show
```

Shows browser windows during tests. See [lib/defaults/defaults.go]() for more options.

### Single-Threaded Execution

```bash
go test -parallel=1
```

Disables parallel execution and enables per-test leak detection (normally disabled to avoid pollution).

### Custom Timeout

```bash
go test -timeout-each=5m
```

Sets per-test timeout to 5 minutes (default is 1 minute from [setup_test.go:29]()).

Sources: [setup_test.go:29](), [.github/CONTRIBUTING.md:37-68](), [.github/CONTRIBUTING.md:119-122]()

---

## Integration with External Libraries

The testing framework depends on several external libraries:

| Library | Version | Purpose |
|---------|---------|---------|
| `github.com/ysmood/got` | v0.40.0 | Test assertions and helpers |
| `github.com/ysmood/gotrace` | v0.6.0 | Goroutine leak detection and tracing |
| `github.com/ysmood/gson` | v0.7.3 | JSON manipulation in stubs |
| `github.com/ysmood/leakless` | v0.9.0 | Prevent zombie browser processes |

### got Library

The `got.G` embedded in the `G` tester provides:
- `E(err)` - Fail test if error is not nil
- `Eq(a, b)` - Assert equality
- `Has(s, substr)` - Assert string contains substring
- `Cleanup(fn)` - Register cleanup function
- `Open(create, path)` - Open file for logging
- `Serve()` - Create HTTP test server

Sources: [go.mod:5-12](), [setup_test.go:62]()

### gotrace Library

Used for goroutine leak detection at [setup_test.go:55]() and [setup_test.go:174-175](). Provides:
- `Get(all bool)` - Snapshot goroutine stack traces
- `CheckLeak()` - Compare snapshots to detect leaks
- `IgnoreCurrent()` - Filter for current goroutine
- `IgnoreNonChildren()` - Filter for non-child goroutines

Sources: [go.mod:9](), [setup_test.go:55-57](), [setup_test.go:173-188]()

---

## Summary

The Rod testing framework provides:

1. **Browser Instance Pooling**: Reuses browsers across tests via `rod.Pool[G]` for ~10x performance improvement
2. **CDP Protocol Interception**: `MockClient` with `stub()`, `stubErr()`, `stubCounter()` enables error path testing
3. **Leak Detection**: Goroutine and CDP state verification ensures resource cleanup
4. **Structured Logging**: Per-test CDP logs in `tmp/cdp-log/` for debugging
5. **100% Coverage**: Enforced through CI with error injection capabilities

The framework enables comprehensive testing of browser automation scenarios while maintaining test isolation and performance.

Sources: [setup_test.go:1-376](), [.github/CONTRIBUTING.md:37-122](), [go.mod:1-15]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/workflows/check-examples.yml](.github/workflows/check-examples.yml)
- [.github/workflows/check-issues.yml](.github/workflows/check-issues.yml)
- [.github/workflows/check-revision.yml](.github/workflows/check-revision.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-other-platforms.yml](.github/workflows/test-other-platforms.yml)
- [.golangci.yml](.golangci.yml)
- [README.md](README.md)
- [go.work](go.work)

</details>



## Purpose and Scope

This document describes the GitHub Actions-based continuous integration and continuous deployment (CI/CD) pipeline for the Rod project. The pipeline enforces code quality through multi-platform testing, 100% code coverage requirements, automated Docker image builds, and scheduled validation checks.

For information about the testing framework used within these workflows, see [Testing Framework](#10.1). For details about the Docker images produced by this pipeline, see [Docker Images](#10.3).

---

## Pipeline Overview

The Rod project uses GitHub Actions workflows to automate testing, building, and validation across multiple dimensions:

```mermaid
graph TB
    subgraph "Trigger Events"
        PushEvent["Push Event<br/>(any branch)"]
        PREvent["Pull Request Event"]
        ScheduleDaily["Daily Schedule<br/>(3:23 AM UTC)"]
        ScheduleMonthly["Monthly Schedule<br/>(1st day, midnight)"]
        IssueEvent["Issue Event<br/>(opened/edited)"]
    end
    
    subgraph "Core Test Workflows"
        TestLinux["test-linux.yml<br/>Ubuntu, Go 1.22<br/>Race detection, Coverage"]
        TestMac["test-other-platforms.yml<br/>macOS<br/>2m timeout per test"]
        TestWindows["test-other-platforms.yml<br/>Windows<br/>2m timeout per test"]
        TestOldGo["test-other-platforms.yml<br/>Ubuntu, Go 1.18<br/>Build compatibility"]
    end
    
    subgraph "Build Workflows"
        DockerAMD["docker.yml<br/>AMD64 build<br/>QEMU emulation"]
        DockerARM["docker.yml<br/>ARM64 build<br/>QEMU emulation"]
    end
    
    subgraph "Validation Workflows"
        CheckExamples["check-examples.yml<br/>Run all examples<br/>E2E test suite"]
        CheckRevision["check-revision.yml<br/>Browser revision check<br/>Proto regeneration"]
        CheckIssues["check-issues.yml<br/>Issue validation<br/>Template compliance"]
    end
    
    subgraph "Artifacts"
        CDPLogs["CDP Logs<br/>(tmp/cdp-log)"]
        Coverage["Coverage Report<br/>(coverage.out)"]
        FontsPDF["Fonts PDF<br/>(tmp/fonts.pdf)"]
    end
    
    PushEvent --> TestLinux
    PushEvent --> TestMac
    PushEvent --> TestWindows
    PushEvent --> TestOldGo
    PushEvent --> DockerAMD
    PushEvent --> DockerARM
    
    PREvent --> TestLinux
    PREvent --> TestMac
    PREvent --> TestWindows
    PREvent --> TestOldGo
    PREvent --> DockerAMD
    PREvent --> DockerARM
    
    ScheduleDaily --> TestLinux
    ScheduleDaily --> CheckExamples
    
    ScheduleMonthly --> CheckRevision
    
    IssueEvent --> CheckIssues
    
    TestLinux --> CDPLogs
    TestLinux --> Coverage
    TestMac --> CDPLogs
    TestWindows --> CDPLogs
    DockerAMD --> CDPLogs
    DockerAMD --> FontsPDF
    
    style TestLinux fill:#f0f0f0
    style DockerAMD fill:#f0f0f0
    style CheckExamples fill:#f0f0f0
```

**Sources:** [.github/workflows/test-linux.yml](), [.github/workflows/test-other-platforms.yml](), [.github/workflows/docker.yml](), [.github/workflows/check-examples.yml](), [.github/workflows/check-revision.yml](), [.github/workflows/check-issues.yml]()

---

## Linux Test Workflow

The primary test workflow runs on Linux with comprehensive testing including race detection and coverage analysis. This is the strictest test suite and must pass for any merge.

### Workflow: `test-linux.yml`

```mermaid
flowchart TD
    Start["Trigger:<br/>Push/PR/Daily Schedule"]
    SetupGo["Setup Go 1.22<br/>(actions/setup-go@v5)"]
    Checkout["Checkout Code<br/>(actions/checkout@v4)"]
    Generate["Run Code Generation<br/>(go generate)"]
    RunTests["Run CI Tests<br/>(lib/utils/ci-test)"]
    CheckCov["Check Coverage 100%<br/>(got/cmd/check-cov)"]
    UploadArtifacts["Upload Artifacts<br/>(always runs)"]
    
    Start --> SetupGo
    SetupGo --> Checkout
    Checkout --> Generate
    Generate --> RunTests
    RunTests --> CheckCov
    CheckCov --> UploadArtifacts
    
    subgraph "Test Command Details"
        TestCmd["go run ./lib/utils/ci-test<br/>-race: Race detector enabled<br/>-coverprofile=coverage.out<br/>-run=^Test: All test functions<br/>Packages: root + lib/utils + lib/proto +<br/>lib/cdp + lib/defaults + lib/devices +<br/>lib/launcher + lib/input"]
    end
    
    RunTests -.executes.-> TestCmd
```

| Configuration | Value |
|--------------|-------|
| **Trigger Events** | Push (all branches), Pull Request, Daily at 5:17 AM UTC |
| **Runner** | `ubuntu-latest` |
| **Go Version** | 1.22 |
| **Race Detection** | Enabled (`-race`) |
| **Coverage Required** | 100% |
| **Test Pattern** | `^Test` (all test functions) |
| **Packages Tested** | Root, `lib/utils`, `lib/proto`, `lib/cdp`, `lib/defaults`, `lib/devices`, `lib/launcher`, `lib/input` |

### Test Execution Command

The core test command [.github/workflows/test-linux.yml:26]() runs:

```
go run ./lib/utils/ci-test -race -coverprofile=coverage.out -run=^Test . ./lib/utils ./lib/proto ./lib/cdp ./lib/defaults ./lib/devices ./lib/launcher ./lib/input
```

The `ci-test` utility [.github/workflows/test-linux.yml:26]() is a custom test runner that handles test execution with specific timeout and parallel execution settings.

### Coverage Enforcement

After tests complete, the workflow runs [.github/workflows/test-linux.yml:28]():

```
go run github.com/ysmood/got/cmd/check-cov@latest
```

This validates that `coverage.out` reports 100% code coverage. If coverage is below 100%, the workflow fails. This strict requirement is mentioned in [README.md:25]() and [.github/CONTRIBUTING.md:81]().

**Sources:** [.github/workflows/test-linux.yml:1-36](), [README.md:25](), [.github/CONTRIBUTING.md:81-91]()

---

## Multi-Platform Test Workflow

The `test-other-platforms.yml` workflow ensures Rod works correctly across different operating systems and Go versions.

### Workflow: `test-other-platforms.yml`

```mermaid
graph TB
    subgraph "macOS Job"
        MacSetup["Setup Go 1.22<br/>on macos-latest"]
        MacCheckout["Checkout Code"]
        MacTest["Run Tests<br/>timeout-each=2m"]
        MacArtifact["Upload CDP Logs<br/>(cdp-log-macos)"]
        
        MacSetup --> MacCheckout
        MacCheckout --> MacTest
        MacTest --> MacArtifact
    end
    
    subgraph "Windows Job"
        WinSetup["Setup Go 1.22<br/>on windows-latest"]
        WinCheckout["Checkout Code"]
        WinTest["Run Tests<br/>timeout-each=2m"]
        WinArtifact["Upload CDP Logs<br/>(cdp-log-windows)"]
        
        WinSetup --> WinCheckout
        WinCheckout --> WinTest
        WinTest --> WinArtifact
    end
    
    subgraph "Go 1.18 Job"
        OldSetup["Setup Go 1.18<br/>on ubuntu-latest"]
        OldCheckout["Checkout Code"]
        OldBuild["Build Example<br/>(lib/examples/translator)"]
        
        OldSetup --> OldCheckout
        OldCheckout --> OldBuild
    end
    
    Trigger["Trigger: Push/PR"] --> MacSetup
    Trigger --> WinSetup
    Trigger --> OldSetup
```

| Job | Runner | Go Version | Test Command | Purpose |
|-----|--------|------------|--------------|---------|
| `test-mac` | `macos-latest` | 1.22 | `go run ./lib/utils/ci-test -timeout-each=2m -run=^Test` | Validate macOS compatibility |
| `test-windows` | `windows-latest` | 1.22 | `go run ./lib/utils/ci-test -timeout-each=2m -run=^Test` | Validate Windows compatibility |
| `test-old-go` | `ubuntu-latest` | 1.18 | `go build ./lib/examples/translator` | Validate Go 1.18 compatibility |

### Platform-Specific Notes

- **macOS and Windows**: Use 2-minute per-test timeout [.github/workflows/test-other-platforms.yml:21,39]() instead of race detection to balance test duration and platform quirks
- **Go 1.18**: Only validates that the code builds [.github/workflows/test-other-platforms.yml:58](), not full test suite execution, ensuring backward compatibility without requiring full test coverage on older Go versions

**Sources:** [.github/workflows/test-other-platforms.yml:1-59]()

---

## Docker Build Workflow

The `docker.yml` workflow builds and publishes Docker images for both AMD64 and ARM64 architectures. These images contain a pre-configured browser environment for use in production.

### Workflow: `docker.yml`

```mermaid
flowchart LR
    subgraph "docker-amd Job"
        AMDSetup["Setup Go 1.22<br/>QEMU emulation<br/>(docker/setup-qemu-action@v3)"]
        AMDCheckout["Checkout Code"]
        AMDBuild["Run Docker Builder<br/>(go run ./lib/docker)"]
        AMDArtifacts["Upload Artifacts<br/>fonts.pdf + cdp-log"]
        
        AMDSetup --> AMDCheckout
        AMDCheckout --> AMDBuild
        AMDBuild --> AMDArtifacts
    end
    
    subgraph "docker-arm Job"
        ARMSetup["Setup Go 1.22<br/>QEMU emulation<br/>(docker/setup-qemu-action@v3)"]
        ARMCheckout["Checkout Code"]
        ARMBuild["Run Docker Builder<br/>(go run ./lib/docker)<br/>ARCH=arm"]
        
        ARMSetup --> ARMCheckout
        ARMCheckout --> ARMBuild
    end
    
    subgraph "Environment Variables"
        GitRef["GITHUB_REF<br/>(branch or tag)"]
        GitToken["GITHUB_TOKEN<br/>(secrets)"]
        ArchVar["ARCH=arm<br/>(ARM job only)"]
    end
    
    Trigger["Trigger: Push/PR"] --> AMDSetup
    Trigger --> ARMSetup
    
    GitRef -.provides.-> AMDBuild
    GitToken -.provides.-> AMDBuild
    GitRef -.provides.-> ARMBuild
    GitToken -.provides.-> ARMBuild
    ArchVar -.provides.-> ARMBuild
```

### Image Tagging Strategy

The Docker builder [.github/workflows/docker.yml:27]() uses `GITHUB_REF` to determine image tags:

| Git Event | `GITHUB_REF` Value | Image Tag |
|-----------|-------------------|-----------|
| Main branch push | `refs/heads/main` | `:latest` |
| Semver tag push | `refs/tags/v1.2.3` | `:v1.2.3` |
| Other branches | `refs/heads/feature` | No image published |

The comment at [.github/workflows/docker.yml:1-4]() explains:
- Main branch changes → `:latest` tag
- Semver tags → same tag as git
- Other events → no action

### Architecture Support

| Job | Runner | Architecture | Environment Variable |
|-----|--------|--------------|---------------------|
| `docker-amd` | `ubuntu-22.04` | AMD64 | None (default) |
| `docker-arm` | `ubuntu-22.04` | ARM64 | `ARCH=arm` [.github/workflows/docker.yml:57]() |

Both jobs use QEMU emulation [.github/workflows/docker.yml:23,50]() to build cross-platform images on x86 runners.

### Build Artifacts

The AMD64 job uploads two artifact sets [.github/workflows/docker.yml:31-40]():
1. **`review-fonts-docker`**: Contains `tmp/fonts.pdf` for font rendering verification
2. **`cdp-log-docker`**: Contains `tmp/cdp-log` for debugging build-time tests

**Sources:** [.github/workflows/docker.yml:1-58](), [.github/CONTRIBUTING.md:115-117]()

---

## Scheduled Validation Workflows

Rod includes automated validation workflows that run on schedules to catch integration issues and keep dependencies up to date.

### Check Examples Workflow

```mermaid
graph LR
    Schedule["Daily at 3:23 AM UTC<br/>(cron: 23 3 * * *)"]
    Setup["Setup Go 1.22"]
    Checkout["Checkout Code"]
    GetBrowser["Download Browser<br/>(lib/utils/get-browser)"]
    RunExamples["Run Example Tests<br/>(go test -run Example ./...)"]
    RunE2E["Run E2E Tests<br/>(lib/examples/e2e-testing)"]
    
    Schedule --> Setup
    Setup --> Checkout
    Checkout --> GetBrowser
    GetBrowser --> RunExamples
    RunExamples --> RunE2E
```

**Purpose:** Validates that all example code in the repository continues to work against the latest browser versions. Runs daily at 3:23 AM UTC [.github/workflows/check-examples.yml:5]().

**Test Commands:**
- [.github/workflows/check-examples.yml:21](): `go test -run Example ./...` — Runs all functions matching `Example*` across all packages
- [.github/workflows/check-examples.yml:22](): `go test ./lib/examples/e2e-testing` — Runs the dedicated E2E test suite

**Sources:** [.github/workflows/check-examples.yml:1-23]()

### Check Revision Workflow

```mermaid
graph LR
    Schedule["Monthly on 1st<br/>(cron: 0 0 1 * *)"]
    Setup["Setup Go 1.22"]
    Checkout["Checkout Code"]
    UpdateRevision["Check Browser Revision<br/>(lib/launcher/revision)"]
    Regenerate["Regenerate Protocol<br/>(go generate)"]
    
    Schedule --> Setup
    Setup --> Checkout
    Checkout --> UpdateRevision
    UpdateRevision --> Regenerate
```

**Purpose:** Checks for new Chrome DevTools Protocol revisions and ensures the protocol definitions stay current. Runs monthly on the 1st at midnight UTC [.github/workflows/check-revision.yml:5]().

**Commands:**
- [.github/workflows/check-revision.yml:19](): `go run ./lib/launcher/revision` — Checks and updates browser revision
- [.github/workflows/check-revision.yml:20](): `go generate` — Regenerates protocol definitions if needed

**Sources:** [.github/workflows/check-revision.yml:1-21]()

### Check Issues Workflow

```mermaid
graph LR
    Trigger["Issue Event<br/>(opened/edited)"]
    Setup["Setup Go 1.22"]
    Checkout["Checkout Code"]
    Validate["Run Issue Checker<br/>(lib/utils/check-issue)"]
    Comment["Post Comment<br/>(if invalid)"]
    
    Trigger --> Setup
    Setup --> Checkout
    Checkout --> Validate
    Validate --> Comment
    
    subgraph "Environment"
        Token["GITHUB_TOKEN<br/>(write permission)"]
    end
    
    Token -.provides.-> Validate
```

**Purpose:** Automatically validates newly opened or edited issues for template compliance and completeness. Runs immediately when issues are opened or edited [.github/workflows/check-issues.yml:4-5]().

**Permissions:** Requires `issues: write` permission [.github/workflows/check-issues.yml:8]() to post validation comments.

**Command:** [.github/workflows/check-issues.yml:24](): `cd lib/utils/check-issue && go run .`

**Sources:** [.github/workflows/check-issues.yml:1-25]()

---

## Artifact Management

All workflows upload artifacts for debugging and coverage verification. Artifacts are retained according to GitHub's default retention policy.

### Artifact Types

| Artifact Name | Source Workflow | Path | Purpose | Always Uploaded |
|--------------|----------------|------|---------|-----------------|
| `cdp-log-linux` | `test-linux.yml` | `tmp/cdp-log`, `coverage.out` | CDP request/response logs, coverage report | Yes |
| `cdp-log-macos` | `test-other-platforms.yml` | `tmp/cdp-log` | macOS CDP logs | Yes |
| `cdp-log-windows` | `test-other-platforms.yml` | `tmp/cdp-log` | Windows CDP logs | Yes |
| `cdp-log-docker` | `docker.yml` | `tmp/cdp-log` | Docker build CDP logs | Yes |
| `review-fonts-docker` | `docker.yml` | `tmp/fonts.pdf` | Font rendering verification | No |

### CDP Logs

CDP logs are mentioned in [.github/CONTRIBUTING.md:49-51]():
> The `cdp` requests of each test will be recorded and output to folder `tmp/cdp-log`, the CI will store them as [artifacts](https://docs.github.com/en/actions/guides/storing-workflow-data-as-artifacts) so that we can download them for debugging.

All test workflows use `if: ${{ always() }}` [.github/workflows/test-linux.yml:31]() to ensure artifacts are uploaded even when tests fail, enabling post-mortem debugging.

### Accessing Artifacts

```mermaid
graph TB
    FailedTest["Failed Test Run"]
    ActionUI["GitHub Actions UI"]
    DownloadArtifact["Download Artifact Zip"]
    ExtractLogs["Extract tmp/cdp-log"]
    InspectCDP["Inspect CDP<br/>Request/Response Logs"]
    
    FailedTest --> ActionUI
    ActionUI --> DownloadArtifact
    DownloadArtifact --> ExtractLogs
    ExtractLogs --> InspectCDP
```

Developers can download CDP logs from the GitHub Actions UI to debug failed CI runs, examining the exact CDP commands and responses that occurred during test execution.

**Sources:** [.github/workflows/test-linux.yml:30-36](), [.github/workflows/test-other-platforms.yml:23-27,41-45](), [.github/workflows/docker.yml:31-40](), [.github/CONTRIBUTING.md:49-51]()

---

## Workflow Trigger Matrix

The following table summarizes when each workflow runs:

| Workflow | Push (All Branches) | Pull Request | Daily Schedule | Monthly Schedule | Issue Events |
|----------|---------------------|--------------|----------------|------------------|--------------|
| `test-linux.yml` | ✓ | ✓ | ✓ (5:17 AM UTC) | — | — |
| `test-other-platforms.yml` | ✓ | ✓ | — | — | — |
| `docker.yml` | ✓ | ✓ | — | — | — |
| `check-examples.yml` | — | — | ✓ (3:23 AM UTC) | — | — |
| `check-revision.yml` | — | — | — | ✓ (1st day, midnight) | — |
| `check-issues.yml` | — | — | — | — | ✓ (opened/edited) |

### Trigger Configurations

**Push Events:** Most workflows trigger on all branches [.github/workflows/test-linux.yml:4-6](), [.github/workflows/test-other-platforms.yml:4-6]()

```yaml
on:
  push:
    branches:
      - '**'
```

**Schedule Syntax:** Uses cron expressions with different times to avoid collision:
- Daily examples check: `23 3 * * *` [.github/workflows/check-examples.yml:5]()
- Daily Linux tests: `17 5 * * *` [.github/workflows/test-linux.yml:11]()
- Monthly revision check: `0 0 1 * *` [.github/workflows/check-revision.yml:5]()

**Sources:** [.github/workflows/test-linux.yml:3-11](), [.github/workflows/test-other-platforms.yml:3-9](), [.github/workflows/docker.yml:8](), [.github/workflows/check-examples.yml:3-5](), [.github/workflows/check-revision.yml:3-5](), [.github/workflows/check-issues.yml:3-5]()

---

## Development Integration

The CI/CD pipeline integrates with local development workflows described in [.github/CONTRIBUTING.md]().

### Local Testing Before Push

Developers can replicate CI behavior locally [.github/CONTRIBUTING.md:39-46]():

```bash
# Launch test shell
go run ./lib/utils/shell

# Run tests (within shell)
go test
```

For specific tests [.github/CONTRIBUTING.md:53-59]():

```bash
# Run single test
go test -run=^TestClick$

# Show browser (disable headless)
go test -rod=show
```

### Coverage Validation

To check coverage locally [.github/CONTRIBUTING.md:85-92]():

```bash
# Generate coverage report
go test -coverprofile=coverage.out ./...

# View HTML report
go tool cover -html=coverage.out
```

The CI enforces 100% coverage [.github/CONTRIBUTING.md:81](), so local validation prevents CI failures.

### Linting

Run linters before pushing [.github/CONTRIBUTING.md:74-77]():

```bash
go generate  # First time only
go run ./lib/utils/lint
```

Configuration is in [.golangci.yml:1-111]().

### Docker Development

For containerized development [.github/CONTRIBUTING.md:101-114]():

```bash
# Build test image
docker build -t rod -f lib/docker/dev.Dockerfile .

# Run container
docker run -v $(pwd):/t --name rod -it rod bash

# Inside container
go run ./lib/utils/lint
go test
```

**Sources:** [.github/CONTRIBUTING.md:37-128](), [.golangci.yml:1-111]()

---

## Permissions and Secrets

Workflows require specific permissions and secrets to function properly.

### Required Permissions

| Workflow | Permission | Scope | Purpose |
|----------|-----------|-------|---------|
| `docker.yml` | `packages: write` | Repository | Push images to GitHub Container Registry |
| `check-issues.yml` | `issues: write` | Repository | Post validation comments on issues |

Declared at workflow level:
- [.github/workflows/docker.yml:10-11](): `permissions: packages: write`
- [.github/workflows/check-issues.yml:7-8](): `permissions: issues: write`

### Secrets

| Secret | Usage | Workflow |
|--------|-------|----------|
| `GITHUB_TOKEN` | Authenticate to GitHub API | `docker.yml`, `check-issues.yml` |

Accessed via environment variables:
- [.github/workflows/docker.yml:29](): `GITHUB_TOKEN: ${{secrets.GITHUB_TOKEN}}`
- [.github/workflows/check-issues.yml:23](): `GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}`

The `GITHUB_TOKEN` is automatically provided by GitHub Actions with permissions specified in the workflow file.

**Sources:** [.github/workflows/docker.yml:10-11,29](), [.github/workflows/check-issues.yml:7-8,23]()

---

## Summary

The Rod CI/CD pipeline provides comprehensive automation across six workflows:

1. **`test-linux.yml`**: Primary test suite with race detection and 100% coverage enforcement
2. **`test-other-platforms.yml`**: Multi-platform validation (macOS, Windows, Go 1.18)
3. **`docker.yml`**: Multi-architecture Docker image builds (AMD64, ARM64)
4. **`check-examples.yml`**: Daily example validation
5. **`check-revision.yml`**: Monthly browser revision updates
6. **`check-issues.yml`**: Automated issue validation

Key characteristics:
- **100% Coverage**: Enforced on every commit [README.md:25]()
- **Multi-Platform**: Tests on Linux, macOS, Windows
- **Multi-Architecture**: Docker images for AMD64 and ARM64
- **Debug-Friendly**: All tests upload CDP logs as artifacts
- **Automated Maintenance**: Scheduled checks for examples and browser updates
- **Fail-Fast**: Strict validation prevents broken code from merging

**Sources:** All workflow files in [.github/workflows/](), [README.md:25](), [.github/CONTRIBUTING.md:37-128]()

---

# Page: Docker Images

# Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-examples.yml](.github/workflows/check-examples.yml)
- [.github/workflows/check-issues.yml](.github/workflows/check-issues.yml)
- [.github/workflows/check-revision.yml](.github/workflows/check-revision.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-other-platforms.yml](.github/workflows/test-other-platforms.yml)
- [.golangci.yml](.golangci.yml)
- [go.work](go.work)
- [lib/docker/Dockerfile](lib/docker/Dockerfile)
- [lib/docker/dev.Dockerfile](lib/docker/dev.Dockerfile)

</details>



## Purpose and Scope

This document describes the Docker build system for the Rod library, including the production and development container images published to GitHub Container Registry. These images package a pre-configured browser with the `rod-manager` utility, enabling Rod-based automation to run in containerized environments without manual browser installation.

For information about launching browsers locally, see [Launching Browsers](#7.1). For broader CI/CD infrastructure, see [CI/CD Pipeline](#10.2).

---

## Overview

Rod provides two Docker image types to support different use cases:

| Image Type | Tag | Purpose | Base Image |
|-----------|-----|---------|------------|
| Production | `ghcr.io/go-rod/rod:latest` | Minimal image for running Rod automation | `ubuntu:noble` |
| Production (tagged) | `ghcr.io/go-rod/rod:v0.x.x` | Version-pinned production image | `ubuntu:noble` |
| Development | `ghcr.io/go-rod/rod:dev` | Full development environment with Go and Node.js | Production image + tooling |

Both images include:
- Chromium browser binary
- `rod-manager` - HTTP server for browser management
- System dependencies (fonts, graphics libraries, etc.)
- Process reaper (`dumb-init`)

**Sources:** [lib/docker/Dockerfile:1-54](), [lib/docker/dev.Dockerfile:1-32]()

---

## Image Architecture

```mermaid
graph TB
    subgraph "Production Image Build"
        GoBuilder["golang builder stage"]
        UbuntuBase["ubuntu:noble base"]
        
        GoBuilder --> BuildManager["Build rod-manager<br/>(lib/launcher/rod-manager)"]
        GoBuilder --> DownloadBrowser["Download browser<br/>(lib/utils/get-browser)"]
        
        BuildManager --> ManagerBinary["/usr/bin/rod-manager"]
        DownloadBrowser --> BrowserCache["/root/.cache/rod/browser"]
        
        UbuntuBase --> InstallDeps["Install system dependencies<br/>(libnss3, fonts, etc.)"]
        InstallDeps --> SystemReady["System ready"]
        
        ManagerBinary --> FinalImage["ghcr.io/go-rod/rod:latest"]
        BrowserCache --> FinalImage
        SystemReady --> FinalImage
    end
    
    subgraph "Development Image Build"
        FinalImage --> DevBase["Base: production image"]
        DevBase --> InstallDevTools["Install build tools<br/>(git, curl, gcc)"]
        InstallDevTools --> InstallNode["Install Node.js"]
        InstallDevTools --> InstallGo["Install Go toolchain"]
        InstallNode --> DevImage["ghcr.io/go-rod/rod:dev"]
        InstallGo --> DevImage
    end
    
    subgraph "Image Contents"
        FinalImage --> Chrome["/usr/bin/chrome symlink"]
        FinalImage --> RodManager["/usr/bin/rod-manager"]
        FinalImage --> Fonts["CJK, emoji, liberation fonts"]
        FinalImage --> DumbInit["dumb-init process reaper"]
    end
```

**Diagram: Docker Image Build Flow and Components**

The production image uses multi-stage builds to minimize final image size. The builder stage compiles `rod-manager` and downloads the browser, then only the necessary artifacts are copied to the final Ubuntu base.

**Sources:** [lib/docker/Dockerfile:5-54](), [lib/docker/dev.Dockerfile:5-32]()

---

## Production Image

### Build Stages

The production Dockerfile uses a two-stage build:

#### Stage 1: Builder (golang)

```mermaid
graph LR
    GolangImage["FROM golang"] --> SetProxy["Set GOPROXY"]
    SetProxy --> CopySource["COPY . /rod"]
    CopySource --> BuildManager["go build ./lib/launcher/rod-manager"]
    BuildManager --> GetBrowser["go run ./lib/utils/get-browser"]
    
    GetBrowser --> ManagerOut["rod-manager binary"]
    GetBrowser --> BrowserOut["/root/.cache/rod/browser/"]
```

**Diagram: Builder Stage Operations**

The builder stage [lib/docker/Dockerfile:5-14]():
- Compiles `rod-manager` from [lib/launcher/rod-manager]()
- Downloads the browser to `/root/.cache/rod/browser/`
- Uses configurable `goproxy` argument for China/corporate environments

#### Stage 2: Final Image (ubuntu:noble)

The final image [lib/docker/Dockerfile:16-54]():

1. **Copies artifacts from builder:**
   - Browser binary from `/root/.cache/rod/browser` [lib/docker/Dockerfile:18]()
   - `rod-manager` executable to `/usr/bin/` [lib/docker/Dockerfile:23]()

2. **Creates browser symlink:**
   ```
   ln -s /root/.cache/rod/browser/$(ls /root/.cache/rod/browser)/chrome /usr/bin/chrome
   ```
   [lib/docker/Dockerfile:19]()

3. **Sets Docker environment marker:**
   ```
   touch /.dockerenv
   ```
   [lib/docker/Dockerfile:21]() - Used by Rod to detect containerized environments

**Sources:** [lib/docker/Dockerfile:16-54]()

### System Dependencies

The image installs minimal dependencies for running Chromium [lib/docker/Dockerfile:27-48]():

| Category | Packages |
|----------|----------|
| Chromium runtime | `libnss3`, `libxss1`, `libasound2t64`, `libxtst6`, `libgtk-3-0`, `libgbm1` |
| Certificates | `ca-certificates` |
| Fonts | `fonts-liberation`, `fonts-noto-color-emoji`, `fonts-noto-cjk` |
| Timezone | `tzdata` |
| Process management | `dumb-init` |
| Headful support | `xvfb` (for GUI mode) |

The build uses `apt_sources` argument for mirror customization [lib/docker/Dockerfile:25-27]().

**Sources:** [lib/docker/Dockerfile:25-48]()

### Entry Point and Default Command

```mermaid
graph LR
    ContainerStart["Container starts"] --> DumbInit["ENTRYPOINT: dumb-init --"]
    DumbInit --> DefaultCmd["CMD: rod-manager"]
    
    DefaultCmd --> HttpServer["HTTP server on :7317"]
    HttpServer --> ManagesBrowser["Manages browser lifecycle"]
```

**Diagram: Container Startup Flow**

- **ENTRYPOINT:** `dumb-init --` [lib/docker/Dockerfile:51]()
  - Zombie process reaper
  - Forwards signals to child processes
  - Ensures clean container shutdown

- **CMD:** `rod-manager` [lib/docker/Dockerfile:53]()
  - Default command (can be overridden)
  - Launches HTTP server for browser management
  - See `rod-manager` section below

**Sources:** [lib/docker/Dockerfile:50-53]()

---

## The rod-manager Utility

`rod-manager` is a lightweight HTTP server that manages browser instances within the container.

```mermaid
graph TB
    Client["Rod application<br/>(external)"] -->|"HTTP requests"| Manager["rod-manager<br/>:7317"]
    
    Manager --> LaunchBrowser["Launch browser<br/>with flags"]
    LaunchBrowser --> ChromeProcess["Chrome process"]
    
    Manager --> ProvideURL["Provide WebSocket URL"]
    ProvideURL --> Client
    
    Client -->|"WebSocket"| ChromeProcess
    
    subgraph "Container"
        Manager
        ChromeProcess
    end
```

**Diagram: rod-manager Operation**

**Key responsibilities:**
- Listens on port 7317 by default
- Accepts browser launch requests with custom flags
- Returns CDP WebSocket URL to clients
- Manages browser lifecycle (start/stop)

**Build location:** Compiled from [lib/launcher/rod-manager]() in the builder stage [lib/docker/Dockerfile:13]()

**Sources:** [lib/docker/Dockerfile:13](), [lib/docker/Dockerfile:23](), [lib/docker/Dockerfile:53]()

---

## Development Image

The development image extends the production image with additional tooling for Rod development.

### Additional Components

[lib/docker/dev.Dockerfile:1-32]() adds:

| Component | Installation | Purpose |
|-----------|--------------|---------|
| Build tools | `git`, `curl`, `xz-utils`, `build-essential` | Compiling dependencies |
| Node.js | Extracted to `/usr/local/lib/.node` | Frontend tooling, CDP proto generation |
| Go toolchain | Extracted to `/usr/local/lib/go` | Building Rod and tests |

**Build arguments:**
- `nodejs` - URL to Node.js tarball [lib/docker/dev.Dockerfile:7]()
- `golang` - URL to Go tarball [lib/docker/dev.Dockerfile:8]()
- `apt_sources` - APT mirror URL [lib/docker/dev.Dockerfile:9]()

### Environment Configuration

The development image sets up PATH [lib/docker/dev.Dockerfile:28]():
```
/usr/local/lib/.node/bin:/usr/local/lib/go/bin:/root/go/bin/:${PATH}
```

And configures global Git settings [lib/docker/dev.Dockerfile:31-32]():
```
git config --global core.excludesfile ~/.gitignore_global
```

**Sources:** [lib/docker/dev.Dockerfile:1-32]()

---

## Build and Publish Pipeline

### CI/CD Workflow

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["git push"] --> Workflow["docker.yml workflow"]
        PR["Pull request"] --> Workflow
        TagPush["Semver tag push<br/>(v0.x.x)"] --> Workflow
    end
    
    subgraph "Build Jobs"
        Workflow --> AMD64Job["docker-amd job<br/>(ubuntu-22.04)"]
        Workflow --> ARMJob["docker-arm job<br/>(ubuntu-22.04)"]
    end
    
    subgraph "AMD64 Build"
        AMD64Job --> SetupGo1["Setup Go 1.22"]
        SetupGo1 --> SetupQEMU1["Setup QEMU"]
        SetupQEMU1 --> Checkout1["Checkout code"]
        Checkout1 --> RunBuildAMD["go run ./lib/docker $GITHUB_REF"]
        
        RunBuildAMD --> BuildImage1["Build Docker image"]
        BuildImage1 --> TestImage1["Test image<br/>(generate fonts.pdf)"]
        TestImage1 --> PublishAMD["Publish to ghcr.io"]
    end
    
    subgraph "ARM Build"
        ARMJob --> SetupGo2["Setup Go 1.22"]
        SetupGo2 --> SetupQEMU2["Setup QEMU"]
        SetupQEMU2 --> Checkout2["Checkout code"]
        Checkout2 --> RunBuildARM["go run ./lib/docker $GITHUB_REF<br/>ARCH=arm"]
        
        RunBuildARM --> BuildImage2["Build Docker image"]
        BuildImage2 --> PublishARM["Publish to ghcr.io"]
    end
    
    PublishAMD --> Registry["ghcr.io/go-rod/rod"]
    PublishARM --> Registry
    
    Registry --> LatestTag[":latest<br/>(main branch)"]
    Registry --> VersionTag[":v0.x.x<br/>(semver tags)"]
```

**Diagram: Docker Image Build and Publish Pipeline**

### Workflow Configuration

The GitHub Actions workflow [.github/workflows/docker.yml:1-58]() handles automated building:

**Triggers:**
- Push to any branch [.github/workflows/docker.yml:8]()
- Pull requests [.github/workflows/docker.yml:8]()

**Build strategy:**
- Separate jobs for AMD64 and ARM architectures [.github/workflows/docker.yml:14-42]()
- Uses QEMU for cross-platform building [.github/workflows/docker.yml:23](), [.github/workflows/docker.yml:50]()
- Controlled by `$GITHUB_REF` environment variable [.github/workflows/docker.yml:27](), [.github/workflows/docker.yml:54]()
- ARM builds set `ARCH=arm` environment variable [.github/workflows/docker.yml:57]()

**Authentication:**
- Uses GitHub token for GHCR push [.github/workflows/docker.yml:29](), [.github/workflows/docker.yml:56]()
- Requires `packages: write` permission [.github/workflows/docker.yml:10-11]()

### Image Tagging Logic

| Git Event | Image Tag |
|-----------|-----------|
| Push to `main` branch | `:latest` |
| Push semver tag (e.g., `v0.114.0`) | `:v0.114.0` |
| Other branches/PRs | No publish (build only) |

**Sources:** [.github/workflows/docker.yml:1-58]()

### Build Verification

The AMD64 job generates a test PDF [.github/workflows/docker.yml:31-34]():
```yaml
- uses: actions/upload-artifact@v4
  with:
    name: review-fonts-docker
    path: tmp/fonts.pdf
```

This verifies:
- Font rendering works correctly
- Browser launches successfully in the image
- PDF generation functionality operates

**Sources:** [.github/workflows/docker.yml:31-40]()

---

## Build Configuration Options

Both Dockerfiles support build-time arguments for customization:

### Production Image Arguments

[lib/docker/Dockerfile:8](), [lib/docker/Dockerfile:25]():

| Argument | Default | Purpose |
|----------|---------|---------|
| `goproxy` | `https://proxy.golang.org,direct` | Go module proxy for downloads |
| `apt_sources` | `http://archive.ubuntu.com` | APT package mirror URL |

**Example build command:**
```bash
docker build \
  --build-arg goproxy=https://goproxy.cn,direct \
  --build-arg apt_sources=https://mirrors.tuna.tsinghua.edu.cn/ubuntu \
  -t ghcr.io/go-rod/rod \
  -f lib/docker/Dockerfile .
```

### Development Image Arguments

[lib/docker/dev.Dockerfile:7-9]():

| Argument | Purpose |
|----------|---------|
| `nodejs` | Node.js tarball URL |
| `golang` | Go toolchain tarball URL |
| `apt_sources` | APT package mirror URL |

**Sources:** [lib/docker/Dockerfile:8](), [lib/docker/Dockerfile:25](), [lib/docker/dev.Dockerfile:7-9]()

---

## Usage Patterns

### Running the Production Image

**Default mode (rod-manager server):**
```bash
docker run -p 7317:7317 ghcr.io/go-rod/rod
```

**Custom command:**
```bash
docker run ghcr.io/go-rod/rod chrome --version
```

**With xvfb for headful mode:**
```bash
docker run ghcr.io/go-rod/rod xvfb-run chrome --remote-debugging-port=9222
```
[lib/docker/Dockerfile:44]()

### Connecting from Host

```mermaid
graph LR
    HostApp["Rod application<br/>(host machine)"] -->|"1. HTTP request<br/>:7317/launch"| Container["Docker container<br/>rod-manager"]
    
    Container -->|"2. Launch browser"| Browser["Chrome process"]
    Container -->|"3. Return ws:// URL"| HostApp
    
    HostApp -->|"4. CDP WebSocket"| Browser
```

**Diagram: Host-to-Container Communication Pattern**

The application on the host connects to `rod-manager` to launch browsers, then communicates directly with the browser's CDP endpoint.

**Sources:** [lib/docker/Dockerfile:53]()

---

## Image Size Optimization

The production image minimizes size through:

1. **Multi-stage builds:** Build artifacts discarded [lib/docker/Dockerfile:5-15]()
2. **Minimal base:** Ubuntu Noble with only essential packages [lib/docker/Dockerfile:16]()
3. **Cleanup:** APT cache removal after install [lib/docker/Dockerfile:48]()
4. **Stdout suppression:** Build output quieted with `> /dev/null` [lib/docker/Dockerfile:28](), [lib/docker/Dockerfile:46]()

**Sources:** [lib/docker/Dockerfile:5-48]()

---

## Integration with CI/CD

Docker images are tested as part of the broader CI/CD pipeline:

```mermaid
graph TB
    DockerBuild["Docker image build<br/>(docker.yml)"] --> ImagePublish["Publish to ghcr.io"]
    
    ImagePublish --> TestLinux["Linux tests<br/>(test-linux.yml)"]
    ImagePublish --> TestOther["Other platform tests<br/>(test-other-platforms.yml)"]
    ImagePublish --> CheckExamples["Daily example tests<br/>(check-examples.yml)"]
    
    TestLinux --> VerifyImage["Verify image works<br/>in CI environment"]
    CheckExamples --> VerifyExamples["Test managed browser mode"]
```

**Diagram: Docker Image Integration with Test Suite**

The published images are consumed by:
- CI test runners for consistent environments [.github/workflows/test-linux.yml:14-36]()
- Example verification workflows [.github/workflows/check-examples.yml:8-23]()
- User applications via managed browser mode

**Sources:** [.github/workflows/docker.yml:1-58](), [.github/workflows/test-linux.yml:1-37](), [.github/workflows/check-examples.yml:1-23]()

---

# Page: Example Use Cases

# Example Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [README.md](README.md)
- [examples_test.go](examples_test.go)
- [utils.go](utils.go)

</details>



## Purpose and Scope

This page demonstrates practical applications of the Rod library through real-world automation scenarios. Each use case includes references to working code examples, common patterns, and best practices. These examples show how to combine Rod's features to solve specific automation challenges.

For fundamental concepts and API documentation, see [Core Concepts](#3). For detailed documentation on specific features, refer to the relevant subsections: [User Input Simulation](#4), [Network Control](#5), [Event Handling](#6), and [Browser Management](#7).

All code examples are located in [examples_test.go:1-691]() and are maintained as executable tests to ensure accuracy.

---

## Example Categories Overview

The following diagram maps example use cases to their primary Rod components and features:

```mermaid
graph TB
    subgraph "Basic Automation"
        BasicNav["Basic Navigation & Interaction<br/>Example_basic"]
        FormSubmit["Form Submission<br/>Element.Input, Type"]
        Search["Search & Text Matching<br/>ElementR, Elements"]
    end
    
    subgraph "Dynamic Content"
        WaitAnim["Wait for Animation<br/>Example_wait_for_animation"]
        WaitReq["Wait for AJAX<br/>Example_wait_for_request"]
        RaceSelect["Conditional Flows<br/>Example_race_selectors"]
        SearchIframe["Iframe/Shadow DOM<br/>Example_search"]
    end
    
    subgraph "Network Control"
        Hijack["Request Interception<br/>Example_hijack_requests"]
        Auth["Authentication<br/>Example_customize_browser_launch"]
        Download["File Download<br/>Example_download_file"]
    end
    
    subgraph "Resource Management"
        PagePool["Page Pooling<br/>ExamplePage_pool"]
        BrowserPool["Browser Pooling<br/>ExampleBrowser_pool"]
        Context["Timeout & Cancellation<br/>Example_context_and_timeout"]
    end
    
    subgraph "Testing & Debug"
        Debug["Visual Debugging<br/>Example_disable_headless_to_debug"]
        ErrorHandle["Error Handling<br/>Example_error_handling"]
        Retry["Custom Retry<br/>Example_customize_retry_strategy"]
        CDPLog["CDP Traffic Log<br/>Example_log_cdp_traffic"]
    end
    
    subgraph "Advanced Features"
        DirectCDP["Direct CDP Calls<br/>Example_direct_cdp"]
        Events["Event Listening<br/>Example_handle_events"]
        JSEval["JavaScript Eval<br/>Eval, Expose"]
        States["State Management<br/>Example_states"]
        Extension["Browser Extensions<br/>Example_load_extension"]
    end
    
    BasicNav --> Page["Page Object"]
    FormSubmit --> Element["Element Object"]
    Search --> QuerySystem["Query System"]
    
    WaitAnim --> WaitStrategies["Wait Strategies"]
    WaitReq --> WaitStrategies
    RaceSelect --> RaceContext["RaceContext"]
    SearchIframe --> SearchResult["SearchResult"]
    
    Hijack --> HijackRouter["HijackRouter"]
    Auth --> HandleAuth["HandleAuth"]
    Download --> WaitDownload["WaitDownload"]
    
    PagePool --> PoolAPI["Pool[Page]"]
    BrowserPool --> PoolAPI
    Context --> ContextAPI["Context Management"]
    
    Debug --> Monitor["ServeMonitor"]
    ErrorHandle --> TryAPI["Try/Must APIs"]
    Retry --> Sleeper["Sleeper"]
    CDPLog --> CDPClient["CDP.Logger"]
    
    DirectCDP --> ProtoCall["proto.*.Call"]
    Events --> EachEvent["EachEvent/WaitEvent"]
    JSEval --> EvalAPI["Eval/Evaluate"]
    States --> LoadState["LoadState"]
    Extension --> Launcher["Launcher.Set"]
    
    style BasicNav fill:#f9f9f9
    style WaitAnim fill:#f9f9f9
    style Hijack fill:#f9f9f9
    style PagePool fill:#f9f9f9
    style Debug fill:#f9f9f9
    style DirectCDP fill:#f9f9f9
```

**Sources:** [examples_test.go:1-691]()

---

## Basic Web Automation

### Page Navigation and Element Interaction

The most common use case involves navigating to a page, finding elements, and interacting with them. The basic pattern uses method chaining with the `Must*` API for concise, fail-fast scripting.

**Example Pattern:**
```
Browser.MustPage(url) → MustWaitStable() → MustElement(selector) → MustInput(text) → MustClick()
```

**Implementation:**

[examples_test.go:24-63]() demonstrates this pattern by:
1. Launching a browser with `rod.New().MustConnect()`
2. Creating a page and navigating to GitHub
3. Using `Keyboard.MustType` to trigger search (hotkey "/" on GitHub)
4. Querying elements with CSS selectors (`MustElement("#query-builder-test")`)
5. Finding elements by text using regex (`MustElementR("span", "most widely used")`)
6. Retrieving multiple elements (`MustElements("input")`)
7. Executing JavaScript with `MustEval`

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Browser as "rod.Browser"
    participant Page as "rod.Page"
    participant Element as "rod.Element"
    participant CDP as "CDP Protocol"
    
    User->>Browser: "New().MustConnect()"
    Browser->>CDP: "Connect WebSocket"
    
    User->>Browser: "MustPage(url)"
    Browser->>Page: "Create Page"
    Page->>CDP: "Target.createTarget"
    
    User->>Page: "MustWaitStable()"
    Page->>CDP: "Monitor Network/DOM"
    
    User->>Page: "MustElement(selector)"
    Page->>CDP: "DOM.querySelector"
    CDP-->>Element: "Return Element"
    
    User->>Element: "MustInput(text)"
    Element->>CDP: "DOM.focus"
    Element->>CDP: "Input.insertText"
    
    User->>Element: "MustType(Enter)"
    Element->>CDP: "Input.dispatchKeyEvent"
```

**Key APIs Used:**
- `Browser.MustPage(url string)` - Create and navigate
- `Page.MustWaitStable()` - Wait for page readiness
- `Page.MustElement(selector string)` - CSS selector query
- `Page.MustElementR(selector, regex string)` - Text-based query
- `Page.MustElements(selector string)` - Query all matching
- `Element.MustInput(text string)` - Type text input
- `Keyboard.MustType(keys ...input.Key)` - Keyboard shortcuts
- `Page.MustEval(js string, args ...interface{})` - Execute JavaScript

**Sources:** [examples_test.go:24-63]()

---

### Form Submission with Conditional Results

Login flows often require handling multiple possible outcomes (success, error, redirect). The `RaceContext` pattern allows competing for multiple selectors and handling whichever appears first.

**Race Pattern Flow:**

```mermaid
graph LR
    Start["Form Submission"] --> Race["page.Race()"]
    Race --> S1["Element(success-selector)"]
    Race --> S2["Element(error-selector)"]
    Race --> S3["Element(redirect-selector)"]
    
    S1 --> H1["MustHandle(handler1)"]
    S2 --> H2["MustHandle(handler2)"]
    S3 --> H3["MustHandle(handler3)"]
    
    H1 --> Result["First Match<br/>Wins"]
    H2 --> Result
    H3 --> Result
    
    Result --> Check["Check Which<br/>Matched"]
    Check --> Action["Take Appropriate<br/>Action"]
```

**Implementation:**

[examples_test.go:286-307]() shows a login scenario:
1. Input username and password into form fields
2. Submit with `Enter` key
3. Use `page.Race()` to compete between success indicator (`.nav-user-icon-base`) and error message (`[data-cy=sign-in-error]`)
4. Use `MustHandle` to execute success logic
5. Use `MustDo` to return the winning element
6. Check which selector matched with `MustMatches`

**Key APIs Used:**
- `Page.Race()` - Create RaceContext
- `RaceContext.Element(selector)` - Add competing selector
- `RaceContext.MustHandle(func(*Element))` - Execute on match
- `RaceContext.MustDo()` - Wait for first match
- `Element.MustMatches(selector)` - Check if element matches

**Sources:** [examples_test.go:286-307]()

---

## Dynamic Content Handling

### Waiting for Animations to Complete

Interactive elements often move due to animations (modals, dropdowns, tooltips). Clicking during animation can miss the target. The `WaitStable` pattern waits for position and size to stabilize.

**Stability Check Flow:**

```mermaid
stateDiagram-v2
    [*] --> CheckPosition: "Element Found"
    CheckPosition --> Measure: "Get BoundingBox"
    Measure --> Wait: "Sleep (Polling)"
    Wait --> CheckAgain: "Remeasure"
    CheckAgain --> Stable: "Position/Size<br/>Unchanged"
    CheckAgain --> Measure: "Changed"
    Stable --> [*]: "Ready for Click"
```

**Implementation:**

[examples_test.go:311-327]() demonstrates modal button interaction:
1. Click button to trigger modal animation
2. Find target button inside modal
3. Call `MustWaitStable()` to wait for animation completion
4. Click safely once stable
5. Verify the modal closed with `MustWaitInvisible()`

**Key APIs Used:**
- `Element.MustWaitStable()` - Wait for position/size stability
- `Element.MustWaitInvisible()` - Wait for element to disappear

**Sources:** [examples_test.go:311-327]()

---

### Waiting for AJAX Requests

Single-page applications often load content via AJAX after initial page load. The `WaitRequestIdle` pattern monitors network activity to determine when loading completes.

**Network Monitoring Pattern:**

```mermaid
sequenceDiagram
    participant Code as "User Code"
    participant Page as "rod.Page"
    participant Network as "Network Domain"
    
    Code->>Page: "MustWaitRequestIdle()"
    Page->>Network: "Enable Network Domain"
    Page->>Network: "Subscribe to Events"
    Note over Page: "Returns wait() function"
    
    Code->>Page: "Trigger AJAX<br/>(click, input, etc)"
    Page->>Network: "RequestWillBeSent"
    Network-->>Page: "Event"
    Page->>Network: "LoadingFinished"
    Network-->>Page: "Event"
    
    Code->>Code: "Call wait()"
    Note over Page: "Monitors pending requests"
    Page-->>Code: "Returns when<br/>requests idle for duration"
```

**Implementation:**

[examples_test.go:330-350]() shows autocomplete waiting:
1. Navigate to page and wait for initial load
2. Call `MustWaitRequestIdle()` to start monitoring (returns wait function)
3. Trigger AJAX by clicking input and typing
4. Call `wait()` to block until network idle
5. Verify autocomplete suggestions loaded

**Key APIs Used:**
- `Page.MustWaitRequestIdle()` - Monitor network until idle
- Returns `func()` to execute wait

**Sources:** [examples_test.go:330-350]()

---

### Searching in Iframes and Shadow DOM

Modern web applications use iframes and shadow DOM, making element queries complex. The `Search` method traverses these boundaries automatically, similar to Chrome DevTools' search function.

**Search Traversal:**

```mermaid
graph TB
    Start["page.MustSearch(selector)"]
    Start --> MainDoc["Search Main Document"]
    MainDoc --> FoundMain{Found?}
    FoundMain -->|Yes| Return["Return Element"]
    FoundMain -->|No| CheckIframes["Enumerate Iframes"]
    
    CheckIframes --> Iframe1["Search Iframe 1"]
    CheckIframes --> Iframe2["Search Iframe 2"]
    CheckIframes --> IframeN["Search Iframe N"]
    
    Iframe1 --> FoundIframe{Found?}
    Iframe2 --> FoundIframe
    IframeN --> FoundIframe
    
    FoundIframe -->|Yes| Return
    FoundIframe -->|No| CheckShadow["Enumerate Shadow Roots"]
    
    CheckShadow --> Shadow1["Search Shadow Root 1"]
    CheckShadow --> ShadowN["Search Shadow Root N"]
    
    Shadow1 --> FoundShadow{Found?}
    ShadowN --> FoundShadow
    
    FoundShadow -->|Yes| Return
    FoundShadow -->|No| NotFound["Element Not Found"]
```

**Implementation:**

[examples_test.go:218-230]() demonstrates deep searching:
1. Navigate to page with nested iframe (Mozilla docs page)
2. Use `MustSearch(".leaflet-control-zoom-in")` to find element inside iframe
3. Click the found element

The search automatically:
- Queries main document
- Traverses into all iframes recursively
- Penetrates shadow DOM boundaries
- Returns first match across all contexts

**Key APIs Used:**
- `Page.MustSearch(selector string)` - Deep search across boundaries
- Equivalent to Chrome DevTools Ctrl+F search

**Sources:** [examples_test.go:218-230]()

---

## Network Control and Mocking

### Request Interception and Modification

Network-level control enables testing, performance optimization, and mocking. The `HijackRouter` provides a middleware-like pattern for intercepting and modifying HTTP requests and responses.

**Hijack Architecture:**

```mermaid
graph LR
    Browser["Browser"] -->|"HTTP Request"| Router["HijackRouter"]
    Router --> Match{Pattern<br/>Match?}
    
    Match -->|Yes| Handler["Hijack Handler"]
    Match -->|No| Direct["Direct to Server"]
    
    Handler --> Decision{Handler<br/>Decision}
    
    Decision -->|Continue| LoadResp["LoadResponse()"]
    Decision -->|Mock| SetBody["SetBody()"]
    Decision -->|Fail| FailReq["Fail()"]
    
    LoadResp --> Server["Origin Server"]
    Server --> ModifyResp["Modify Response"]
    ModifyResp --> BrowserResp["Send to Browser"]
    
    SetBody --> BrowserResp
    FailReq --> BrowserResp
    Direct --> Server
    Server --> BrowserResp
    BrowserResp --> Browser
```

**Implementation:**

[examples_test.go:504-535]() demonstrates JavaScript injection:
1. Create `HijackRouter` with `browser.HijackRequests()`
2. Add pattern-based handler with `MustAdd("*.js", handler)`
3. In handler:
   - Modify request headers with `ctx.Request.Req().Header.Set()`
   - Load actual response with `ctx.LoadResponse()`
   - Modify response body with `ctx.Response.SetBody()`
4. Start router with `go router.Run()`
5. Navigate to page - all `.js` files now injected with custom code

**Key APIs Used:**
- `Browser.HijackRequests()` - Create router
- `HijackRouter.MustAdd(pattern, handler)` - Add pattern matcher
- `Hijack.Request.Req()` - Access http.Request
- `Hijack.LoadResponse(client, cache)` - Fetch real response
- `Hijack.Response.SetBody(body)` - Mock response content
- `Hijack.Response.Body()` - Read response content
- `HijackRouter.Run()` - Start interception
- `HijackRouter.MustStop()` - Clean up

**Sources:** [examples_test.go:504-535]()

---

### Proxy Authentication

When using a proxy that requires authentication, Rod can programmatically handle authentication dialogs via the `HandleAuth` method.

**Implementation:**

[examples_test.go:389-408]() shows proxy with authentication:
1. Configure launcher with proxy: `Proxy("127.0.0.1:8080")`
2. Connect browser to proxy URL
3. Ignore certificate errors: `MustIgnoreCertErrors(true)`
4. Start auth handler: `go browser.MustHandleAuth("user", "pass")()`
5. Navigate - authentication handled automatically

**Key APIs Used:**
- `Launcher.Proxy(server)` - Set proxy server
- `Browser.MustIgnoreCertErrors(bool)` - Trust all certificates
- `Browser.MustHandleAuth(user, pass)` - Handle auth challenges

**Sources:** [examples_test.go:389-408]()

---

### File Downloads

File downloads require special handling since browser automation doesn't trigger normal download UI. The `WaitDownload` pattern intercepts download events.

**Download Flow:**

```mermaid
sequenceDiagram
    participant Code as "User Code"
    participant Browser as "rod.Browser"
    participant Page as "rod.Page"
    participant CDP as "Download Events"
    
    Code->>Browser: "MustWaitDownload()"
    Browser->>CDP: "Subscribe to<br/>Page.downloadWillBegin"
    Note over Browser: "Returns wait() function"
    
    Code->>Page: "Trigger download<br/>(click link)"
    Page->>CDP: "User Action"
    CDP-->>Browser: "downloadWillBegin Event"
    Browser->>CDP: "Get download GUID"
    
    Code->>Code: "Call wait()"
    Browser->>CDP: "Poll download progress"
    CDP-->>Browser: "downloadProgress Events"
    Browser->>CDP: "Fetch completed download"
    Browser-->>Code: "Return []byte data"
    
    Code->>Code: "Save to file"
```

**Implementation:**

[examples_test.go:486-495]() demonstrates file download:
1. Navigate to page with download link
2. Create download waiter: `wait := browser.MustWaitDownload()`
3. Trigger download by clicking link
4. Wait for completion and get data: `wait()`
5. Save to file: `utils.OutputFile("t.pdf", wait())`

**Key APIs Used:**
- `Browser.MustWaitDownload()` - Setup download interceptor
- Returns `func() []byte` to wait and retrieve data
- `utils.OutputFile(path, data)` - Save binary data

**Sources:** [examples_test.go:486-495]()

---

## Content Extraction

### Screenshots and PDFs

Capturing page content as images or PDFs is common for reporting, testing, and archival purposes. Rod supports both full-page and viewport captures.

**Screenshot Options:**

| Method | Description | Use Case |
|--------|-------------|----------|
| `Page.MustScreenshot(file)` | Simple screenshot to file | Quick captures |
| `Page.Screenshot(fullPage, options)` | Custom screenshot with options | Precise control over format, quality, clip region |
| `Page.ScrollScreenshot(options)` | Full-page scroll capture | Capture entire long page |
| `Element.Screenshot()` | Capture single element | Element-specific images |

**Implementation:**

[examples_test.go:232-252]() shows basic screenshots:
- Simple: `page.MustScreenshot("my.png")`
- Custom: Configure `proto.PageCaptureScreenshot` with format (JPEG/PNG), quality, viewport clip region

[examples_test.go:254-267]() shows scroll screenshots:
- Use `ScrollScreenshot(&ScrollScreenshotOptions{})` to capture full page by scrolling
- Specify format and quality

[examples_test.go:269-282]() shows PDF generation:
- Simple: `page.MustPDF("my.pdf")`
- Custom: Configure `proto.PagePrintToPDF` with paper size, page ranges

**Sources:** [examples_test.go:232-282]()

---

## Resource Management and Concurrency

### Page Pooling for Concurrent Tasks

When running many automation tasks concurrently, creating a new browser page for each task is inefficient. `PagePool` provides resource pooling with concurrency limits.

**Pool Pattern:**

```mermaid
graph TB
    subgraph "Pool Initialization"
        Create["NewPagePool(3)"]
        Create --> Slot1["Slot 1: nil"]
        Create --> Slot2["Slot 2: nil"]
        Create --> Slot3["Slot 3: nil"]
    end
    
    subgraph "Concurrent Access"
        G1["Goroutine 1"] -->|Get| Slot1
        G2["Goroutine 2"] -->|Get| Slot2
        G3["Goroutine 3"] -->|Get| Slot3
        G4["Goroutine 4"] -->|Wait| Queue["Waiting..."]
        
        Slot1 -->|"Create if nil"| Page1["Page Instance 1"]
        Slot2 -->|"Create if nil"| Page2["Page Instance 2"]
        Slot3 -->|"Create if nil"| Page3["Page Instance 3"]
        
        Page1 -->|Work| G1
        Page2 -->|Work| G2
        Page3 -->|Work| G3
        
        G1 -->|Put| Slot1
        Slot1 -.->|Available| G4
        G4 -->|Get| Slot1
    end
    
    subgraph "Cleanup"
        PoolClean["pool.Cleanup()"]
        PoolClean --> Close1["Close Page 1"]
        PoolClean --> Close2["Close Page 2"]
        PoolClean --> Close3["Close Page 3"]
    end
```

**Implementation:**

[examples_test.go:571-614]() demonstrates page pooling:
1. Create pool with limit: `pool := rod.NewPagePool(3)`
2. Define page creator: `create := func() *rod.Page { return browser.MustIncognito().MustPage() }`
3. In each goroutine:
   - Get from pool: `page := pool.MustGet(create)`
   - Use page for work
   - Return to pool: `defer pool.Put(page)`
4. After all work: `pool.Cleanup(func(p *rod.Page) { p.MustClose() })`

**Behavior:**
- Pool holds exactly 3 page instances
- 4th concurrent request blocks until a page is returned
- Pages are reused across goroutines
- `MustIncognito()` isolates pages from each other
- `Cleanup` closes all instances when done

**Key APIs Used:**
- `NewPagePool(limit int)` - Create pool
- `Pool.MustGet(create func())` - Get or create instance
- `Pool.Put(instance)` - Return to pool
- `Pool.Cleanup(iteratee func())` - Clean up all instances

**Sources:** [examples_test.go:571-614]()

---

### Browser Pooling for Multi-Browser Testing

Similar to page pooling, browser pooling manages multiple browser instances for parallel testing across different browser configurations or isolated contexts.

**Implementation:**

[examples_test.go:617-654]() demonstrates browser pooling:
1. Create pool: `pool := rod.NewBrowserPool(3)`
2. Define browser creator: `create := func() *rod.Browser { return rod.New().MustConnect() }`
3. In each goroutine:
   - Get browser: `browser := pool.MustGet(create)`
   - Create page and perform work
   - Return browser: `defer pool.Put(browser)`
4. Cleanup all browsers: `pool.Cleanup(func(p *rod.Browser) { p.MustClose() })`

**Use Cases:**
- Parallel test execution across isolated browsers
- Testing with different browser configurations
- Load testing with multiple browser instances

**Sources:** [examples_test.go:617-654]()

---

### Context and Timeout Management

Rod uses Go's standard `context.Context` for cancellation and timeouts. Context is threaded through all operations, allowing fine-grained control over operation lifetimes.

**Context Patterns:**

```mermaid
graph TB
    Page["page := browser.MustPage(url)"]
    
    Page --> Pattern1["Pattern 1: Timeout Chain"]
    Pattern1 --> T1["page.Timeout(5*Second)"]
    T1 --> Op1["MustWaitLoad()"]
    T1 --> Op2["MustElement(sel)"]
    Op2 --> Cancel1["CancelTimeout()"]
    Cancel1 --> T2["Timeout(10*Second)"]
    T2 --> Op3["MustText()"]
    
    Page --> Pattern2["Pattern 2: Manual Cancel"]
    Pattern2 --> WC["page, cancel := page.WithCancel()"]
    WC --> Go["go func()"]
    Go --> Sleep["time.Sleep(random)"]
    Sleep --> CancelCall["cancel()"]
    WC --> Op4["MustElement(sel)"]
    
    Page --> Pattern3["Pattern 3: Check Context"]
    Pattern3 --> Check["if page.GetContext().Err()"]
    Check --> DeadlineExceeded["context.DeadlineExceeded"]
    Check --> Canceled["context.Canceled"]
```

**Implementation:**

[examples_test.go:112-145]() demonstrates context patterns:

**Pattern 1 - Timeout Chain:**
```
page.Timeout(5 * time.Second).MustWaitLoad().MustElement("title").CancelTimeout()
```
- All operations in chain share 5-second timeout
- `CancelTimeout()` removes timeout for subsequent operations
- Chain new timeout: `Timeout(10 * time.Second)`

**Pattern 2 - Custom Cancellation:**
```
page, cancel := page.WithCancel()
go func() { time.Sleep(duration); cancel() }()
page.MustElement("a")
```
- Explicitly control when to cancel
- Useful for complex cancellation logic

**Pattern 3 - Event Context:**
[examples_test.go:147-166]() shows event listening with context:
```
page, cancel := page.WithCancel()
go func() { time.Sleep(time.Second); cancel() }()
page.EachEvent(func(_ *proto.PageLifecycleEvent) {})()
if page.GetContext().Err() == context.Canceled { ... }
```

**Key APIs Used:**
- `Page.Timeout(duration)` - Set timeout for operations
- `Page.CancelTimeout()` - Remove timeout
- `Page.WithCancel()` - Get page with cancel function
- `Page.GetContext()` - Access underlying context

**Sources:** [examples_test.go:112-166]()

---

## Testing and Debugging

### Visual Debugging with Monitor Server

Debugging headless browser automation is challenging. Rod provides several tools to visualize execution: disabling headless mode, slow motion, tracing, and the monitor server.

**Debug Tools:**

| Tool | API | Purpose |
|------|-----|---------|
| Headless Mode | `Launcher.Headless(false)` | Show browser window |
| DevTools | `Launcher.Devtools(true)` | Auto-open DevTools per tab |
| Trace | `Browser.Trace(true)` | Log all CDP commands |
| Slow Motion | `Browser.SlowMotion(duration)` | Pause between actions |
| Monitor Server | `Browser.ServeMonitor(addr)` | Live screenshot streaming |

**Monitor Architecture:**

```mermaid
graph LR
    Browser["Rod Browser"] --> Monitor["ServeMonitor(:port)"]
    Monitor --> HTTP["HTTP Server"]
    
    HTTP --> PageList["/api/pages<br/>List all pages"]
    HTTP --> PageScreenshot["/page/:id<br/>Screenshot endpoint"]
    HTTP --> WebUI["/index.html<br/>Web interface"]
    
    Developer["Developer"] --> WebBrowser["Web Browser"]
    WebBrowser --> WebUI
    WebUI --> PageList
    WebUI --> PageScreenshot
    
    PageScreenshot -.Poll.-> PageScreenshot
    
    style Monitor fill:#f9f9f9
```

**Implementation:**

[examples_test.go:68-104]() demonstrates debugging setup:

```
l := launcher.New().
    Headless(false).     // Show browser
    Devtools(true)       // Open DevTools automatically

browser := rod.New().
    ControlURL(url).
    Trace(true).         // Log CDP traffic
    SlowMotion(2 * time.Second)  // 2s pause between actions

launcher.Open(browser.ServeMonitor(""))  // Open monitor UI in browser
```

**Monitor Features:**
- View screenshots of all open pages
- Auto-refresh to show current state
- Useful for debugging headless mode issues
- Can be enabled with flag: `-rod=monitor`

**Other Debug Flags:**
- `-rod=show` - Disable headless
- `-rod=trace` - Enable tracing
- `-rod=slow=2s` - Slow motion

**Key APIs Used:**
- `Launcher.Headless(bool)` - Control visibility
- `Launcher.Devtools(bool)` - Auto-open DevTools
- `Browser.Trace(bool)` - Enable CDP logging
- `Browser.SlowMotion(duration)` - Add delays
- `Browser.ServeMonitor(addr string)` - Start monitor server
- `launcher.Open(url)` - Open URL in default browser

**Sources:** [examples_test.go:68-104]()

---

### Error Handling Patterns

Rod provides two error handling styles: the standard Go error return pattern and the `Must*` panic-based pattern for scripting convenience.

**Error Handling Comparison:**

```mermaid
graph TB
    subgraph "Must Pattern (Fluent API)"
        M1["page.MustElement(sel)"] --> M2["MustHTML()"]
        M2 --> M3["Process Result"]
        M2 -.Panic.-> Recover["rod.Try(func)"]
        Recover --> ErrorCheck["Check Error Type"]
    end
    
    subgraph "Standard Pattern (Explicit)"
        S1["el, err := page.Element(sel)"] --> Check1{err != nil?}
        Check1 -->|Yes| Handle1["Handle Error"]
        Check1 -->|No| S2["html, err := el.HTML()"]
        S2 --> Check2{err != nil?}
        Check2 -->|Yes| Handle2["Handle Error"]
        Check2 -->|No| S3["Process Result"]
    end
```

**Implementation:**

[examples_test.go:171-214]() demonstrates both patterns:

**Must Pattern (for scripts):**
```go
err := rod.Try(func() {
    fmt.Println(page.MustElement("a").MustHTML())
})
check(err)
```
- Uses `Must*` methods that panic on error
- Wrapped in `rod.Try` to recover panic
- Shorter code, fail-fast behavior
- Less precise - may catch unintended errors

**Standard Pattern (for production):**
```go
el, err := page.Element("a")
if err != nil {
    check(err)
    return
}
html, err := el.HTML()
if err != nil {
    check(err)
    return
}
fmt.Println(html)
```
- Explicit error checking at each step
- More verbose but more precise
- Better control flow
- Standard Go idiom

**Error Type Checking:**
```go
func check(err error) {
    var evalErr *rod.EvalError
    if errors.Is(err, context.DeadlineExceeded) {
        // timeout error
    } else if errors.As(err, &evalErr) {
        fmt.Println(evalErr.LineNumber)
    }
}
```

**Common Error Types:**
- `context.DeadlineExceeded` - Timeout
- `*rod.EvalError` - JavaScript execution error
- `*rod.ElementNotFoundError` - Element not found
- `*rod.NotInteractableError` - Element not interactable

**Key APIs Used:**
- `rod.Try(func())` - Recover panics from `Must*` methods
- Standard `errors.Is()` and `errors.As()` for type checking
- All methods have both `Method()` and `MustMethod()` variants

**Sources:** [examples_test.go:171-214]()

---

### Custom Retry Strategies

Element queries retry with backoff by default. Custom retry logic can be configured using the `Sleeper` pattern.

**Sleeper Pattern:**

```mermaid
graph TB
    Query["page.Element(selector)"] --> Found{Found?}
    Found -->|Yes| Return["Return Element"]
    Found -->|No| Sleep["Sleeper()"]
    
    Sleep --> Strategy{Sleeper Type}
    
    Strategy -->|DefaultSleeper| Backoff["Backoff: 100ms → 1s<br/>Random growth 1.9-2.1x"]
    Strategy -->|Custom Sleeper| Custom["Custom Logic<br/>Fixed interval, etc"]
    Strategy -->|NotFoundSleeper| NoRetry["No Retry<br/>Immediate Error"]
    
    Backoff --> Query
    Custom --> Query
    NoRetry --> Error["ElementNotFoundError"]
```

**Implementation:**

[examples_test.go:354-384]() demonstrates custom sleepers:

**Fixed Interval Sleeper:**
```go
sleeper := func() utils.Sleeper {
    return func(context.Context) error {
        time.Sleep(time.Second / 2)  // 0.5s between retries
        return nil
    }
}
el, _ := page.Sleeper(sleeper).Element("input")
```

**No-Retry Pattern:**
```go
el, err := page.Sleeper(rod.NotFoundSleeper).Element("input")
if errors.Is(err, &rod.ElementNotFoundError{}) {
    // handle not found
}
```
- `NotFoundSleeper` causes immediate error if not found
- Useful when element existence is uncertain
- Avoids waiting full timeout period

**Default Sleeper Behavior:**
- Starts at 100ms delay
- Grows exponentially with random factor (1.9x - 2.1x)
- Caps at 1 second
- Continues until context timeout

**Key APIs Used:**
- `Page.Sleeper(func() utils.Sleeper)` - Set custom retry logic
- `rod.NotFoundSleeper` - Disable retry
- `rod.DefaultSleeper` - Standard backoff
- `utils.Sleeper` - Signature: `func(context.Context) error`

**Sources:** [examples_test.go:354-384]()

---

### Browser Launch Customization

The `Launcher` provides extensive control over browser startup, including command-line flags, proxy settings, and profile management.

**Common Customizations:**

| Configuration | API | Purpose |
|---------------|-----|---------|
| Proxy | `Launcher.Proxy(server)` | Route traffic through proxy |
| User Data Dir | `Launcher.UserDataDir(path)` | Persistent profile/cache |
| Remove Flag | `Launcher.Delete(flag)` | Remove default flag |
| Add Flag | `Launcher.Set(flag, value)` | Add custom flag |
| Headless | `Launcher.Headless(bool)` | Control visibility |
| Extensions | `Launcher.Set("load-extension", path)` | Load Chrome extensions |

**Implementation:**

[examples_test.go:389-408]() shows proxy configuration with flags:
```go
url := launcher.New().
    Proxy("127.0.0.1:8080").
    Delete("use-mock-keychain").  // Remove default flag
    MustLaunch()
```

[examples_test.go:656-676]() shows extension loading:
```go
extPath, _ := filepath.Abs("fixtures/chrome-extension")
u := launcher.New().
    Set("load-extension", extPath).  // Must use absolute path
    Headless(false).                 // Extensions require headed mode
    MustLaunch()
```

**Flag Reference:**
Full list of Chrome flags: https://peter.sh/experiments/chromium-command-line-switches

**Common Flags:**
- `--proxy-server` - Proxy configuration
- `--user-data-dir` - Profile directory
- `--disable-gpu` - Disable GPU acceleration
- `--window-size` - Initial window size
- `--disable-web-security` - Disable CORS (testing only)
- `--load-extension` - Load extensions

**Sources:** [examples_test.go:389-408](), [examples_test.go:656-676]()

---

## Advanced CDP Integration

### Direct CDP Protocol Calls

While Rod provides high-level APIs, some browser features aren't exposed. Direct CDP calls allow access to any Chrome DevTools Protocol feature.

**CDP Call Pattern:**

```mermaid
graph LR
    HighLevel["Rod High-Level API"] -.Not Available.-> DirectCDP["Direct CDP Call"]
    
    DirectCDP --> Method1["Method 1:<br/>proto.*.Call(page)"]
    DirectCDP --> Method2["Method 2:<br/>page.Call(ctx, sid, method, params)"]
    
    Method1 --> CDP["CDP Client"]
    Method2 --> CDP
    
    CDP --> WebSocket["WebSocket"]
    WebSocket --> Browser["Chrome Browser"]
    
    Browser --> Response["JSON-RPC Response"]
    Response --> Result["Result"]
```

**Implementation:**

[examples_test.go:412-432]() demonstrates ad-blocking via CDP:

**Method 1 - Using Proto Types (Recommended):**
```go
_ = proto.PageSetAdBlockingEnabled{
    Enabled: true,
}.Call(page)
```
- Type-safe
- Auto-completion in IDE
- Full protocol coverage in `lib/proto`

**Method 2 - Raw JSON-RPC:**
```go
_, _ = page.Call(context.TODO(), "", "Page.setAdBlockingEnabled", map[string]bool{
    "enabled": true,
})
```
- Direct JSON-RPC call
- Useful for undocumented or experimental features
- Parameters: `(context, sessionID, method, params)`

**Finding CDP Methods:**
1. Browse protocol: https://github.com/go-rod/rod/tree/main/lib/proto
2. Chrome DevTools Protocol docs: https://chromedevtools.github.io/devtools-protocol/
3. Search Rod source for similar functionality

**Key APIs Used:**
- `proto.DomainMethodName{...}.Call(client)` - Type-safe CDP call
- `Page.Call(ctx, sessionID, method, params)` - Raw CDP call
- All proto types implement `.Call(proto.Client)` method

**Sources:** [examples_test.go:412-432]()

---

### Event Listening

Chrome emits events for page lifecycle, network activity, console output, and more. Rod provides multiple patterns for event handling.

**Event Patterns:**

```mermaid
graph TB
    Start["Event Source"] --> P1["Pattern 1: EachEvent"]
    Start --> P2["Pattern 2: WaitEvent"]
    Start --> P3["Pattern 3: Event Channel"]
    
    P1 --> EE["page.EachEvent(handler)"]
    EE --> EECall["Returns wait() func"]
    EECall --> EEExec["Execute wait()"]
    EEExec --> EEBlock["Blocks until<br/>handler returns true"]
    
    P2 --> WE["page.WaitEvent(eventType)"]
    WE --> WECall["Returns wait() func"]
    WECall --> WEExec["Execute wait()"]
    WEExec --> WEBlock["Blocks until<br/>event received"]
    
    P3 --> EC["page.Event()"]
    EC --> ECChan["Returns <-chan *Message"]
    ECChan --> ECLoop["for msg := range ch"]
    ECLoop --> ECLoad["msg.Load(&event)"]
    ECLoad --> ECBreak["Break when matched"]
```

**Implementation:**

[examples_test.go:435-484]() demonstrates all three patterns:

**Pattern 1 - EachEvent (Recommended):**
```go
go page.EachEvent(func(e *proto.RuntimeConsoleAPICalled) {
    if e.Type == proto.RuntimeConsoleAPICalledTypeLog {
        fmt.Println(page.MustObjectsToJSON(e.Args))
        close(done)
    }
})()
```
- Subscribe before event occurs
- Type-safe handler
- Optional return `bool` to unsubscribe

**Pattern 2 - WaitEvent:**
```go
wait := page.WaitEvent(&proto.PageLoadEventFired{})
page.MustNavigate("https://mdn.dev")
wait()
```
- Two-step subscription (never miss events)
- Returns wait function
- Blocks until event fires

**Alternative WaitEvent with Handler:**
```go
wait := page.EachEvent(func(_ *proto.PageLoadEventFired) (stop bool) {
    return true  // stop after first event
})
page.MustNavigate("https://mdn.dev")
wait()
```

**Pattern 3 - Event Channel:**
```go
page.MustNavigate("https://mdn.dev")
for msg := range page.Event() {
    e := proto.PageLoadEventFired{}
    if msg.Load(&e) {
        break
    }
}
```
- For-loop style
- Manual event type checking
- Use `msg.Load(&eventStruct)` to check and parse

**Event Sources:**
- Page lifecycle: `PageLoadEventFired`, `PageFrameNavigated`
- Network: `NetworkRequestWillBeSent`, `NetworkResponseReceived`
- Console: `RuntimeConsoleAPICalled`, `RuntimeExceptionThrown`
- DOM: `DOMDocumentUpdated`, `DOMAttributeModified`

**Key APIs Used:**
- `Page.EachEvent(func(Event))` - Subscribe with handler
- `Page.WaitEvent(Event)` - One-time subscription
- `Page.Event()` - Raw event channel
- `Message.Load(Event)` - Check and unmarshal event

**Sources:** [examples_test.go:435-484]()

---

### JavaScript Evaluation and Exposure

Rod provides multiple ways to execute JavaScript and bridge between Go and JavaScript contexts.

**Evaluation Types:**

| Method | Return Type | Promise Handling | Use Case |
|--------|-------------|------------------|----------|
| `Eval(js, args...)` | `*gson.JSON` | Auto-awaits | Simple value returns |
| `Evaluate(Eval{...})` | Varies | Configurable | Advanced control |
| `EvalOnNewDocument(js)` | - | - | Persistent scripts |
| `Expose(name, func)` | - | - | Go → JS bindings |

**Evaluation Flow:**

```mermaid
sequenceDiagram
    participant Go as "Go Code"
    participant Rod as "rod.Page"
    participant CDP as "CDP Runtime"
    participant JS as "JavaScript VM"
    
    Go->>Rod: "Eval(js, args...)"
    Rod->>Rod: "Serialize args to JSON"
    Rod->>CDP: "Runtime.callFunctionOn"
    CDP->>JS: "Execute function"
    
    alt Promise Result
        JS->>CDP: "Return Promise"
        CDP->>CDP: "Await promise"
        CDP->>Rod: "Resolved value"
    else Direct Result
        JS->>CDP: "Return value"
        CDP->>Rod: "Value"
    end
    
    Rod->>Rod: "Parse JSON result"
    Rod->>Go: "*gson.JSON"
```

**Implementation Examples:**

**Basic Evaluation:**
[examples_test.go:49-56]()
```go
// Execute JS
page.MustEval(`() => console.log("hello world")`)

// With parameters
result := page.MustEval(`(a, b) => a + b`, 1, 2)
fmt.Println(result.Int())  // Output: 3

// On element (this = DOM element)
title := page.MustElement("title").MustEval(`() => this.innerText`)
```

**Sharing Remote Objects:**
[examples_test.go:538-547]()
```go
// Keep reference to JS object
fn := page.MustEvaluate(rod.Eval(`() => Math.random`).ByObject())

// Reuse in another eval
res := page.MustEval(`f => f()`, fn)
fmt.Println(res.Num())  // Random number
```

**Go Function Exposure:**
```go
// Expose Go function to JS
page.Expose("goAdd", func(a, b int) int {
    return a + b
})

// Call from JS
page.MustEval(`() => {
    const result = goAdd(5, 3);
    console.log(result);  // 8
}`)
```

**Persistent Scripts:**
```go
// Run on every new document
page.MustEvalOnNewDocument(`() => {
    Object.defineProperty(navigator, 'webdriver', {
        get: () => false
    });
}`)
```

**Key APIs Used:**
- `Page.MustEval(js string, args ...interface{})` - Execute with auto-await
- `Page.Evaluate(rod.Eval{...})` - Advanced evaluation options
- `Element.MustEval(js, args...)` - Execute with element as `this`
- `Page.Expose(name string, fn interface{})` - Export Go function
- `Page.EvalOnNewDocument(js)` - Persistent script
- `rod.Eval(...).ByObject()` - Keep remote object reference

**Sources:** [examples_test.go:49-63](), [examples_test.go:538-547]()

---

### State Management

Rod maintains a state cache to track which CDP domains have been enabled. The `LoadState` method checks if a protocol command has been executed.

**State Tracking:**

```mermaid
graph TB
    State["rod.Page State Cache<br/>(sync.Map)"] 
    
    User1["User calls<br/>proto.NetworkEnable.Call()"] --> CDP1["CDP: Network.enable"]
    CDP1 --> Cache1["Store in cache:<br/>NetworkEnable = true"]
    
    User2["User calls<br/>page.LoadState(&NetworkEnable{})"] --> Check["Check cache"]
    Check --> Found{Found?}
    Found -->|Yes| Return1["Return true"]
    Found -->|No| Return2["Return false"]
    
    Cache1 --> State
    Check --> State
```

**Implementation:**

[examples_test.go:551-568]() demonstrates state checking:
```go
// Check if network domain enabled
fmt.Println(page.LoadState(&proto.NetworkEnable{}))  // false

// Enable network domain
_ = proto.NetworkEnable{}.Call(page)

// Check again
fmt.Println(page.LoadState(&proto.NetworkEnable{}))  // true
```

**Why State Cache Exists:**
CDP has no query APIs for certain browser states. Rod maintains this cache to:
- Avoid redundant domain enable calls
- Check if features are available
- Track protocol command history

**Common States to Check:**
- `proto.NetworkEnable{}` - Network monitoring
- `proto.FetchEnable{}` - Fetch/XHR interception  
- `proto.PageSetLifecycleEventsEnabled{}` - Lifecycle events
- `proto.DOMEnable{}` - DOM modification events

**Key APIs Used:**
- `Page.LoadState(proto.Request)` - Check if command executed
- Returns `bool` indicating state

**Sources:** [examples_test.go:551-568]()

---

### CDP Traffic Logging

For debugging complex issues, logging all CDP traffic helps understand browser communication. Custom loggers can be attached to the CDP client.

**Logging Architecture:**

```mermaid
graph LR
    Rod["Rod Operations"] --> CDPClient["cdp.Client"]
    
    CDPClient --> Logger["Custom Logger"]
    Logger --> LogReq["Log Requests"]
    Logger --> LogResp["Log Responses"]
    Logger --> LogEvent["Log Events"]
    
    CDPClient --> WS["WebSocket"]
    WS --> Browser["Chrome Browser"]
    
    Browser --> WS
    WS --> CDPClient
    
    LogReq --> Output["Log Output"]
    LogResp --> Output
    LogEvent --> Output
```

**Implementation:**

[examples_test.go:678-690]() demonstrates custom CDP logger:
```go
cdp := cdp.New().
    Logger(utils.Log(func(args ...interface{}) {
        switch v := args[0].(type) {
        case *cdp.Request:
            fmt.Printf("→ id: %d method: %s\n", v.ID, v.Method)
        case *cdp.Response:
            fmt.Printf("← id: %d\n", v.ID)
        case *cdp.Event:
            fmt.Printf("* event: %s\n", v.Method)
        }
    })).
    Start(cdp.MustConnectWS(launcher.New().MustLaunch()))

browser := rod.New().Client(cdp).MustConnect()
```

**Logged Information:**
- Requests: Command ID, method name, parameters
- Responses: Command ID, result data
- Events: Event name, event data

**Use Cases:**
- Debug protocol timing issues
- Understand browser behavior
- Diagnose connection problems
- Performance analysis

**CI Integration:**
Tests automatically log CDP traffic to `tmp/cdp-log/` directory. CI stores these as artifacts for debugging failed tests.

**Key APIs Used:**
- `cdp.New().Logger(logger)` - Attach custom logger
- `utils.Log(func(...interface{}))` - Helper for creating logger
- `Browser.Client(cdp)` - Use custom CDP client

**Sources:** [examples_test.go:678-690]()

---

## Summary

This page has covered the major use case categories with working examples:

| Category | Key Examples | Primary Features |
|----------|-------------|------------------|
| **Basic Automation** | Navigation, forms, search | `MustPage`, `MustElement`, `MustInput` |
| **Dynamic Content** | AJAX, animations, iframes | `WaitRequestIdle`, `WaitStable`, `Search` |
| **Network Control** | Hijacking, auth, downloads | `HijackRouter`, `HandleAuth`, `WaitDownload` |
| **Content Extraction** | Screenshots, PDFs | `Screenshot`, `ScrollScreenshot`, `PDF` |
| **Concurrency** | Pooling, contexts | `PagePool`, `BrowserPool`, `Timeout` |
| **Debugging** | Monitoring, errors, retries | `ServeMonitor`, `Try`, `Sleeper` |
| **Advanced CDP** | Direct calls, events, JS eval | `proto.*.Call`, `EachEvent`, `Eval`, `Expose` |

All examples are executable tests that validate against real browsers, ensuring accuracy and reliability.

**Sources:** [examples_test.go:1-691](), [README.md:1-75]()