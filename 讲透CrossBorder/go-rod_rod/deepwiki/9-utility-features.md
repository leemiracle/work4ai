<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 9 Utility Features · fetched 2026-11-17 -->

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

