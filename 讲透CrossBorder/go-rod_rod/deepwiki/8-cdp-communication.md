<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 8 CDP Communication · fetched 2026-11-17 -->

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

