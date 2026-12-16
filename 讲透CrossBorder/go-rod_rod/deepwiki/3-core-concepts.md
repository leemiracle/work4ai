<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 3 Core Concepts · fetched 2026-11-17 -->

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

