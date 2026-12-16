<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 6 Event Handling · fetched 2026-11-17 -->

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

