<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 11 Example Use Cases · fetched 2026-11-17 -->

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