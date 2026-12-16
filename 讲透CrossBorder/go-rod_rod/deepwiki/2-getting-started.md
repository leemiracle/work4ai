<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 2 Getting Started · fetched 2026-11-17 -->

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

