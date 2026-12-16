<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 7 WebDriverAgent Client · fetched 2026-11-19 -->

# WebDriverAgent Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/webdriver-agent.ts](src/webdriver-agent.ts)

</details>



The `WebDriverAgent` class is an HTTP client implementation that communicates with the WebDriverAgent server running on iOS devices and simulators. It provides a TypeScript API for automating iOS UI interactions using the W3C WebDriver protocol.

This page documents the client implementation itself. For information about WebDriverAgent setup and integration with specific platforms, see [WebDriverAgent on Simulators](#6.2) and [WebDriverAgent for Physical Devices](#5.3). For complete API reference documentation, see [WDA API Reference](#7.1).

**Sources**: [src/webdriver-agent.ts:25-454]()

## Architecture

The `WebDriverAgent` class acts as a lightweight HTTP client wrapper around the WebDriverAgent server's REST API. It translates high-level automation commands into W3C WebDriver-compliant HTTP requests.

### System to Code Mapping

The following diagram bridges the high-level automation concepts to the specific classes and methods implemented in the codebase.

```mermaid
graph TB
    subgraph "iOS Robot Layer"
        IosRobot["IosRobot"]
        SimulatorRobot["SimulatorRobot"]
    end
    
    subgraph "WebDriverAgent Client [src/webdriver-agent.ts]"
        WDAClient["class WebDriverAgent"]
        SessionMgmt["Session Management<br/>createSession()<br/>deleteSession()<br/>withinSession()"]
        TouchOps["Touch Operations<br/>tap(), doubleTap()<br/>longPress(), swipe()"]
        UIInspect["UI Inspection<br/>getPageSource()<br/>getElementsOnScreen()"]
        DeviceOps["Device Operations<br/>getScreenSize()<br/>getScreenshot()<br/>setOrientation()"]
    end
    
    subgraph "WebDriverAgent Server"
        WDAServer["WDA HTTP Server<br/>localhost:8100"]
        W3CEndpoints["/session<br/>/actions<br/>/source<br/>/screenshot<br/>/orientation"]
    end
    
    subgraph "iOS Platform"
        Simulator["iOS Simulator"]
        PhysicalDevice["Physical Device"]
    end
    
    IosRobot --> WDAClient
    SimulatorRobot --> WDAClient
    
    WDAClient --> SessionMgmt
    WDAClient --> TouchOps
    WDAClient --> UIInspect
    WDAClient --> DeviceOps
    
    SessionMgmt -->|"POST /session"| WDAServer
    TouchOps -->|"POST /session/:id/actions"| WDAServer
    UIInspect -->|"GET /source?format=json"| WDAServer
    DeviceOps -->|"GET /screenshot"| WDAServer
    
    WDAServer --> W3CEndpoints
    W3CEndpoints --> Simulator
    W3CEndpoints --> PhysicalDevice
```

**Sources**: [src/webdriver-agent.ts:25-28](), [src/ios.ts:44-84](), [src/iphone-simulator.ts:84-87]()

## Class Structure and Data Types

The `WebDriverAgent` class is initialized with connection parameters and provides methods grouped by functionality:

| Category | Methods | Purpose |
|----------|---------|---------|
| Connection | `isRunning()` | Check if WDA server is accessible |
| Session Management | `createSession()`, `deleteSession()`, `withinSession()` | Handle WebDriver session lifecycle |
| Touch Gestures | `tap()`, `doubleTap()`, `longPress()` | Single-point touch interactions |
| Swipe Gestures | `swipe()`, `swipeFromCoordinate()` | Multi-coordinate touch movements |
| UI Inspection | `getPageSource()`, `getElementsOnScreen()` | Retrieve accessibility tree |
| Input | `sendKeys()`, `pressButton()` | Text and button input |
| Device State | `getScreenSize()`, `getScreenshot()`, `getOrientation()`, `setOrientation()` | Query and modify device properties |
| Navigation | `openUrl()` | Open URLs in Safari |

**Sources**: [src/webdriver-agent.ts:25-454]()

### TypeScript Interfaces

The client defines interfaces for WebDriverAgent-specific data structures:

```mermaid
classDiagram
    class WebDriverAgent {
        -host: string
        -port: number
        +isRunning() Promise~boolean~
        +createSession() Promise~string~
        +deleteSession(sessionId) Promise
        +withinSession(fn) Promise
        +tap(x, y) Promise
        +swipe(direction) Promise
        +getElementsOnScreen() Promise~ScreenElement[]~
        +getScreenshot() Promise~Buffer~
    }
    
    class SourceTree {
        +value: SourceTreeElement
    }
    
    class SourceTreeElement {
        +type: string
        +label: string
        +name: string
        +value: string
        +rawIdentifier: string
        +rect: SourceTreeElementRect
        +isVisible: string
        +children: SourceTreeElement[]
    }
    
    class SourceTreeElementRect {
        +x: number
        +y: number
        +width: number
        +height: number
    }
    
    SourceTree --> SourceTreeElement
    SourceTreeElement --> SourceTreeElementRect
    SourceTreeElement --> SourceTreeElement : children
```

**Sources**: [src/webdriver-agent.ts:3-23]()

## Connection and Status Checking

### isRunning()

The `isRunning()` method verifies WebDriverAgent server availability by querying the `/status` endpoint:

```mermaid
sequenceDiagram
    participant Client as WebDriverAgent
    participant WDA as WDA Server<br/>localhost:8100
    
    Client->>WDA: GET /status
    
    alt Server Running
        WDA-->>Client: 200 OK<br/>{value: {ready: true}}
        Client-->>Client: return true
    else Server Not Running
        WDA--xClient: Connection refused
        Client-->>Client: return false
    end
```

The method catches connection errors and returns `false` rather than throwing, making it suitable for conditional checks without try-catch blocks.

**Sources**: [src/webdriver-agent.ts:30-40]()

## Session Management

WebDriverAgent follows the W3C WebDriver specification requiring a session for most operations. The client provides three session-related methods. For a deep dive into session handling, see [Session Management](#7.2).

### createSession()

Creates a new WebDriver session and returns the session ID:

- **Endpoint**: `POST /session`
- **Request Body**: `{ capabilities: { alwaysMatch: { platformName: "iOS" } } }`
- **Returns**: Session ID string [src/webdriver-agent.ts:62]()
- **Throws**: `ActionableError` if session creation fails [src/webdriver-agent.ts:54]()

**Sources**: [src/webdriver-agent.ts:42-63]()

### withinSession(fn)

The `withinSession()` helper method encapsulates the session lifecycle pattern, automatically creating and cleaning up sessions:

```mermaid
sequenceDiagram
    participant Method as tap(), swipe(), etc.
    participant WS as withinSession()
    participant WDA as WDA Server
    
    Method->>WS: withinSession(fn)
    WS->>WDA: POST /session
    WDA-->>WS: sessionId
    
    WS->>WS: sessionUrl = .../session/{sessionId}
    WS->>Method: fn(sessionUrl)
    Method->>WDA: POST {sessionUrl}/actions
    WDA-->>Method: result
    Method-->>WS: result
    
    WS->>WDA: DELETE /session/{sessionId}
    WS-->>Method: return result
```

**Sources**: [src/webdriver-agent.ts:71-77]()

## Touch Interactions

All touch interactions use the W3C WebDriver Actions API. The client constructs action sequences that describe pointer movements and button states. Detailed endpoint documentation is available in the [WDA API Reference](#7.1).

### W3C Actions API Structure

```mermaid
graph TB
    subgraph "Actions API Request"
        ActionsArray["actions: []"]
        PointerAction["Pointer Action Object"]
        ActionSequence["actions: [...]"]
    end
    
    subgraph "Pointer Action Properties"
        Type["type: 'pointer'"]
        ID["id: 'finger1'"]
        Params["parameters:<br/>{pointerType: 'touch'}"]
    end
    
    subgraph "Action Sequence Types"
        PointerMove["pointerMove<br/>{x, y, duration}"]
        PointerDown["pointerDown<br/>{button: 0}"]
        PointerUp["pointerUp<br/>{button: 0}"]
        Pause["pause<br/>{duration: ms}"]
    end
    
    ActionsArray --> PointerAction
    PointerAction --> Type
    PointerAction --> ID
    PointerAction --> Params
    PointerAction --> ActionSequence
    
    ActionSequence --> PointerMove
    ActionSequence --> PointerDown
    ActionSequence --> Pause
    ActionSequence --> PointerUp
```

**Sources**: [src/webdriver-agent.ts:149-174]()

### Gesture Methods

- **tap(x, y)**: Performs a single tap (100ms pause) [src/webdriver-agent.ts:149-174]().
- **doubleTap(x, y)**: Performs two taps with a 100ms interval [src/webdriver-agent.ts:176-207]().
- **longPress(x, y, duration)**: Holds a touch for the specified duration [src/webdriver-agent.ts:209-234]().
- **swipe(direction)**: Performs a screen-centered swipe [src/webdriver-agent.ts:302-370]().

**Sources**: [src/webdriver-agent.ts:149-431]()

## UI Inspection

The WebDriverAgent client provides methods to retrieve and filter the iOS accessibility tree.

### getElementsOnScreen()

Returns a filtered list of interactive UI elements by recursively traversing the source tree.

```mermaid
graph TB
    GetSource["getPageSource()"]
    Filter["filterSourceElements(source.value)"]
    
    subgraph "Filtering Logic [src/webdriver-agent.ts]"
        CheckType["type in acceptedTypes?"]
        CheckVisible["isVisible === '1'"]
        CheckRect["rect.x >= 0 && rect.y >= 0"]
        CheckLabels["Has label, name, or identifier?"]
        AddElement["Add to output array"]
    end
    
    subgraph "Recursive Processing"
        ProcessChildren["Process children array"]
    end
    
    GetSource --> Filter
    Filter --> CheckType
    CheckType -->|Yes| CheckVisible
    CheckVisible -->|Yes| CheckRect
    CheckRect -->|Yes| CheckLabels
    CheckLabels -->|Yes| AddElement
    
    Filter --> ProcessChildren
    ProcessChildren --> CheckType
```

**Sources**: [src/webdriver-agent.ts:236-284]()

## Device Operations

The client supports several device-level operations:

- **getScreenSize()**: Retrieves width, height, and scale [src/webdriver-agent.ts:79-101]().
- **getScreenshot()**: Captures device screen as a binary PNG buffer [src/webdriver-agent.ts:295-300]().
- **setOrientation(orientation)**: Sets device to `PORTRAIT` or `LANDSCAPE` [src/webdriver-agent.ts:433-442]().
- **openUrl(url)**: Opens a URL in Safari [src/webdriver-agent.ts:286-293]().

**Sources**: [src/webdriver-agent.ts:79-453]()

## Error Handling

The `WebDriverAgent` client uses `ActionableError` for user-facing errors:

| Error Scenario | Error Message | Location |
|----------------|---------------|----------|
| Session creation fails | `"Failed to create WebDriver session: {status} {text}"` | `createSession()` [src/webdriver-agent.ts:54]() |
| Unsupported button | `"Button '{button}' is not supported"` | `pressButton()` [src/webdriver-agent.ts:130]() |
| Unsupported swipe direction | `"Swipe direction '{direction}' is not supported"` | `swipe()` [src/webdriver-agent.ts:334]() |

**Sources**: [src/webdriver-agent.ts:54](), [src/webdriver-agent.ts:130](), [src/webdriver-agent.ts:334]()

---

