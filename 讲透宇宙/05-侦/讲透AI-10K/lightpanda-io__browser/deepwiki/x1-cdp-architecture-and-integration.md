<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page CDP Architecture and Integration · fetched 2026-11-19 -->

# CDP Architecture and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Inbox.zig](src/Inbox.zig)
- [src/Metrics.zig](src/Metrics.zig)
- [src/Notification.zig](src/Notification.zig)
- [src/Watchdog.zig](src/Watchdog.zig)
- [src/browser/tests/element/inner.html](src/browser/tests/element/inner.html)
- [src/server/Driver.zig](src/server/Driver.zig)
- [src/server/Link.zig](src/server/Link.zig)
- [src/server/Server.zig](src/server/Server.zig)
- [src/server/bidi/BiDi.zig](src/server/bidi/BiDi.zig)
- [src/server/bidi/browser.zig](src/server/bidi/browser.zig)
- [src/server/bidi/browsing_context.zig](src/server/bidi/browsing_context.zig)
- [src/server/bidi/emulation.zig](src/server/bidi/emulation.zig)
- [src/server/bidi/http_command.zig](src/server/bidi/http_command.zig)
- [src/server/bidi/session.zig](src/server/bidi/session.zig)
- [src/server/bidi/storage.zig](src/server/bidi/storage.zig)
- [src/server/bidi/testing.zig](src/server/bidi/testing.zig)
- [src/server/cdp/CDP.zig](src/server/cdp/CDP.zig)
- [src/server/cdp/domains/browser.zig](src/server/cdp/domains/browser.zig)
- [src/server/cdp/domains/page.zig](src/server/cdp/domains/page.zig)
- [src/server/cdp/domains/runtime.zig](src/server/cdp/domains/runtime.zig)
- [src/server/cdp/domains/target.zig](src/server/cdp/domains/target.zig)
- [src/server/cdp/testing.zig](src/server/cdp/testing.zig)
- [src/server/http.zig](src/server/http.zig)

</details>



## Purpose and Scope

This document covers the implementation details of the Chrome DevTools Protocol (CDP) server in the Lightpanda browser. It focuses on the setup of the CDP server, handling of WebSocket connections, message routing, and management of browser contexts within the CDP session lifecycle. The CDP server enables clients like Puppeteer and other automation tools to interact with and control the headless browser through a WebSocket-based JSON protocol.

## Core Architecture Overview

The CDP implementation is centered on key components that manage network, browser state, session lifecycles, and command dispatching. At the top level, the `Server.Client` handles WebSocket connections and incoming data; it forwards protocol frames to the `CDP` instance. The `CDP` struct holds the browser instance, context identifiers, session IDs, and arenas for efficient memory management of commands and notifications.

### Key Components and Dataflow

```mermaid
graph TB
    subgraph "Server Layer"
        Server["Server.zig\n(WebSocket Listener)"]
        Client["Server.Client\n(WebSocket Connection)"]
    end

    subgraph "CDP Core [src/server/cdp/CDP.zig]"
        CDP["CDP\n(Main Protocol Handler)"]
        BrowserContext["BrowserContext\n(Session / Isolated Context)"]
        Command["Command\n(CDP Command Processor)"]
        SessionIDGen["SessionIdGen\n(Incrementing<u32, 'SID'>)"]
        BrowserSessionIDGen["BrowserSessionIdGen\n(Incrementing<u32, 'BSID'>)"]
        BrowserContextIDGen["BrowserContextIdGen\n(Incrementing<u32, 'BID'>)"]
        Arenas["ArenaAllocators\n(message_arena, notification_arena, frame_arena, browser_context_arena)"]
    end

    subgraph "Browser Implementation [src/browser]"
        Browser["Browser.zig\n(V8 Engine + HTTP Client)"]
        Session["Session.zig"]
        Page["Page.zig\n(Active Document/Frame)"]
        Notification["Notification.zig\n(Event system)"]
    end

    Server --> Client
    Client --> CDP
    CDP --> BrowserContext
    CDP --> Command
    CDP --> SessionIDGen
    CDP --> BrowserSessionIDGen
    CDP --> BrowserContextIDGen
    CDP --> Arenas
    CDP --> Browser

    BrowserContext --> Session
    Session --> Page
    BrowserContext --> Notification

    BrowserContext -.uses.- Arenas
```

Each active CDP connection corresponds to a `BrowserContext`, representing an isolated browser session that may hold one or more `Session`s and `Page`s. The `Notification` system hooks into browser events to emit CDP events to the client.

**Sources:** [src/server/cdp/CDP.zig:19-130](), [src/server/Server.zig:30-70](), [src/Notification.zig:20-105]()

## CDP Structure and Initialization

The primary interface is the `CDP` struct which encapsulates the protocol state and browser lifecycle. It maintains the connection link, browsers, contexts, and memory arenas to efficiently process JSON messages.

### Initialization

- `CDP.init(app, socket, inbox) !void`:
  - Initializes the browser instance with a JavaScript engine V8 inspector enabled (`with_inspector=true`).
  - Initializes multiple allocator-managed arenas (`message_arena`, `notification_arena`, `frame_arena`, `browser_context_arena`) for message lifetimes.
  - Creates a WebSocket link over the given socket, handing control to `Link` abstraction which manages reading/writing frames.

```mermaid
sequenceDiagram
    ServerClient->>CDP: init(client_socket)
    CDP->>Browser: Browser.init(..., env.with_inspector=true)
    CDP->>Arenas: Allocate arenas (message, notification, frame, browser_context)
    CDP->>IDGenerators: Reset/generate fresh IDs
    CDP-->>ServerClient: CDP ready for message processing
```

**Key Fields:**

| Field               | Type                                 | Description                                           |
|---------------------|-------------------------------------|-------------------------------------------------------|
| `app`               | `*App`                              | Global application context                            |
| `link`              | `Link`                              | WebSocket layer for network communication            |
| `browser`           | `Browser`                           | Browser instance containing V8 and networking layers |
| `browser_context`   | `?BrowserContext`                   | Current active browser session                         |
| `session_id_gen`    | `SessionIdGen` (Incrementing<u32>) | Generates unique session IDs                           |
| `browser_session_id_gen` | `BrowserSessionIdGen`             | Generates IDs for browser target sessions             |
| `browser_context_id_gen` | `BrowserContextIdGen`             | Generates IDs for browser contexts                     |
| `message_arena`     | `std.heap.ArenaAllocator`            | Allocations live per incoming message                  |
| `notification_arena`| `std.heap.ArenaAllocator`            | Allocations live during event notification dispatch   |

**Sources:** [src/server/cdp/CDP.zig:104-130](), [src/server/cdp/CDP.zig:131-143]()

## WebSocket Integration and Message Handling

The CDP server accepts incoming WebSocket connections via the `Server` and upgrades HTTP connections to paths like `/json/version`, `/session/:id`. The server creates a `Server.Client` for each connection which drives I/O.

### Message Flow

1. Data arrives on the WebSocket socket.
2. The server's event loop reads and pushes raw frames into an `Inbox` queue.
3. The worker thread processes the `Inbox`, calling `CDP.onMessage` for each CDP WebSocket message.
4. `CDP.onMessage` resets the `message_arena` and calls `dispatchParsed` to parse and route the command.
5. Command dispatch uses an efficient switch on the method name to delegate to relevant domain modules.
6. Responses or events are sent back to the client over the WebSocket using `Link.sendJSON`.

```mermaid
sequenceDiagram
    participant WS as Server.Client (WebSocket)
    participant Inbox as Inbox.Queue
    participant CDP as CDP.Handler
    participant Domain as Domain Processor

    WS->>Inbox: readAvailable(data)
    Inbox->>CDP: push Message
    loop Process Messages
        Inbox->>CDP: onMessage(msg)
        CDP->>Allocator: reset message_arena
        CDP->>CDP: dispatchParsed(msg)
        CDP->>Domain: processMessage(command)
        Domain-->>CDP: result or error
        CDP->>WS: sendJSON(response)
    end
```

The design deliberately processes one incoming message at a time to avoid concurrency issues with arena allocations.

**Sources:** [src/server/cdp/CDP.zig:144-174](), [src/server/Link.zig:36-180]()

## Command Dispatch and Domain Routing

Commands are JSON objects with keys like `id`, `method` (e.g., `"Page.navigate"`), `params`, and optionally `sessionId`.

### Dispatch Process

- `CDP.dispatch` parses the JSON message into an `InputMessage` struct.
- The presence of `sessionId` set to `"STARTUP"` triggers the `dispatchStartupCommand` flow that returns minimal stub results for certain commands.
- For normal commands, `dispatchCommand` decodes the domain from the method prefix by optimized byte-casting or string matching.
- Then dispatches to domain-specific handlers implemented as `processMessage(cmd: Command)` in the domain modules (e.g., `Page`, `Network`, `Target`).
- Domains operate on the current `BrowserContext` and `Session` to execute browser commands.

### Example Domain Dispatch Matching

- `"Page.navigate"` → `domains.page.processMessage`
- `"DOM.getDocument"` → `domains.dom.processMessage`
- `"Target.createBrowserContext"` → `domains.target.processMessage`

**Sources:** [src/server/cdp/CDP.zig:190-273](), [src/server/cdp/domains/page.zig:30-80](), [src/server/cdp/domains/target.zig:20-60]()

## Browser Context Management

The `BrowserContext` struct represents the browser session environment isolated from others.

### Lifecycle and Content

- Created and destroyed on `Target.createBrowserContext` / `disposeBrowserContext` commands.
- Contains a single active page (`Session` and `Page`).
- Manages the node registry to map from browser DOM nodes to CDP node IDs.
- Maintains "isolated worlds" which are JavaScript realms with isolated global objects for `Runtime.evaluate` commands.
- Hooks into internal `Notification` events to relay browser lifecycle progress (e.g., frame navigation, HTTP events) into CDP events.
- Allocates its own `browser_context_arena` for persistent data during the session's lifetime.

### BrowserContext Data Relationships

```mermaid
classDiagram
    class BrowserContext {
        +id: []const u8
        +session: *Session
        +node_registry: Node.Registry
        +isolated_worlds: ArrayList(IsolatedWorld)
        +intercept_state: InterceptState
        +cdp: *CDP
        +mainFrame() Frame?
        +createIsolatedWorld(uniqueContextId) IsolatedWorld
        +notify(event)
    }
    class Session
    class Page
    class Frame
    class Notification
    BrowserContext --> Session
    Session --> Page
    Page --> Frame
    BrowserContext ..> Notification : subscribes
```

**Sources:** [src/server/cdp/CDP.zig:350-400](), [src/server/cdp/CDP.zig:540-657]()

## STARTUP Session Support

Automation clients often perform a bootstrap sequence using a `sessionId` of `"STARTUP"` before real context initialization.

- This virtual session provides default return values for foundational commands such as `Page.getFrameTree`.
- Helps satisfy client library expectations without requiring an actual browser context.
- Once the real session establishes, normal commands start flowing.

**Sources:** [src/server/cdp/CDP.zig:159-211]()

## Command Object and Processing

Each incoming protocol message is wrapped in a `Command` struct carrying:

- A reference to the global `CDP` instance.
- The active `BrowserContext` if any.
- An `InputMessage` view, exposing JSON `id`, `method`, `params` and `sessionId`.
- Helper methods to parse params safely and send results or errors back to the client.

```mermaid
classDiagram
    class InputMessage {
        +id: ?i64
        +method: []const u8
        +params: ?json.Value
        +sessionId: ?[]const u8
    }

    class Command {
        +arena: Allocator
        +cdp: *CDP
        +browser_context: ?*BrowserContext
        +input: InputMessage
        +params(T) !?T
        +sendResult(result, opts)
        +sendError(code, message, opts)
    }

    Command --> InputMessage
```

**Sources:** [src/server/cdp/CDP.zig:780-875]()

## Event Notification Integration

The internal browser event system (`Notification.zig`) forwards selected browser events to the CDP client as protocol notifications.

Common notifications include:

| Browser Event             | Handler Function          | CDP Event Name                |
|--------------------------|---------------------------|------------------------------|
| Frame navigated           | `onPageNavigated`          | `Page.frameNavigated`, `DOM.documentUpdated` |
| HTTP Request start       | `onHttpRequestStart`       | `Network.requestWillBeSent`   |
| HTTP Response headers done | `onHttpResponseHeadersDone`| `Network.responseReceived`   |

Events use `notification_arena` to allocate ephemeral data for delivery. These events are processed after the command completes.

**Sources:** [src/server/cdp/CDP.zig:540-644](), [src/Notification.zig:20-105]()

---

This detailed architecture ensures efficient, robust handling of the Chrome DevTools Protocol with tight integration into Lightpanda's browser engine, enabling headless automation and rich debugging capabilities.

# Additional Diagram: Mapping Common Names to Code Entities

```mermaid
graph LR
    CDP["CDP (src/server/cdp/CDP.zig)"]
    ServerClient["Server.Client (src/server/Server.zig)"]
    BrowserCtx["BrowserContext (src/server/cdp/CDP.zig)"]
    CommandProc["Command (src/server/cdp/CDP.zig)"]
    LinkLayer["Link (src/server/Link.zig)"]
    NotificationSys["Notification (src/Notification.zig)"]
    PageDomain["Page Domain (src/server/cdp/domains/page.zig)"]
    TargetDomain["Target Domain (src/server/cdp/domains/target.zig)"]
    
    ServerClient -->|passes WS frames| CDP
    CDP -->|manages lifecycle| BrowserCtx
    CDP -->|dispatches| CommandProc
    CDP -->|sends messages| LinkLayer
    BrowserCtx --> NotificationSys
    CommandProc --> PageDomain
    CommandProc --> TargetDomain

    style CDP fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ServerClient fill:#f9f9f9,stroke:#333,stroke-width:1px
    style BrowserCtx fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CommandProc fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Sources:** Entire page

---

# Additional Diagram: CDP Server Message Lifecycle

```mermaid
sequenceDiagram
    participant Client as WS Client
    participant Server as Server.Client
    participant Inbox as Inbox.Queue
    participant CDP as CDP Handler
    participant Domain as Domain Handler (Page, Target, etc.)
    participant Browser as Browser Instance
    participant Notification as Notification System
    participant Link as Link (WebSocket Send)

    Client->>Server: Send WebSocket Frame (CDP JSON)
    Server->>Inbox: Push Frame into Inbox
    Inbox->>CDP: onMessage (parsed JSON)
    CDP->>CDP: Reset message_arena
    CDP->>CDP: dispatchParsed(msg)
    alt startup session
        CDP->>CDP: dispatchStartupCommand
    else normal command
        CDP->>Domain: processMessage(command)
        Domain->>Browser: Execute Browser Operation
        Browser->>Notification: Emit Browser Event (optional)
        Notification->>CDP: onBrowserNotification
        CDP->>Link: sendJSON(event or response)
    end
    CDP->>Server: send via WebSocket (Link)
```

**Sources:** [src/server/cdp/CDP.zig:144-176](), [src/server/cdp/CDP.zig:540-657]()

---

# References

- `src/server/cdp/CDP.zig` (lines 1-181, 104-144, 156-176, 350-400, 540-657, 780-875)  
- `src/server/Server.zig` (lines 30-70, 125-186)  
- `src/server/Link.zig` (lines 1-180)  
- `src/Notification.zig` (lines 20-105)  
- `src/server/cdp/domains/page.zig` (lines 1-172)  
- `src/server/cdp/domains/target.zig` (lines 1-80)

---

