<!-- source: DeepWiki mcp.deepwiki.com · repo lqqyt2423/go-mitmproxy · page 4 Web Interface · fetched 2026-11-16 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxy/flow.go](proxy/flow.go)
- [proxy/flowencoding.go](proxy/flowencoding.go)
- [web/client/src/App.tsx](web/client/src/App.tsx)
- [web/client/src/components/Resizer.tsx](web/client/src/components/Resizer.tsx)
- [web/conn.go](web/conn.go)
- [web/message.go](web/message.go)
- [web/web.go](web/web.go)

</details>



The web interface of go-mitmproxy provides a graphical user interface for inspecting, analyzing, and modifying HTTP/HTTPS traffic captured by the proxy. It offers real-time visualization of requests and responses, allowing users to view details, analyze content, and even intercept and modify traffic through breakpoints. This page documents the architecture, implementation, and usage of the web interface component.

For information about the addon system that powers the web interface, see [Addon System](#3).

## Architecture Overview

The web interface consists of two main components: a backend server implemented as an addon to the proxy core, and a frontend React application that communicates with the backend via WebSockets.

```mermaid
graph TD
    subgraph "Backend"
        WebAddon["WebAddon"]
        HttpServer["HTTP Server"]
        WebSocketHandler["WebSocket Handler"]
        FlowProcessing["Flow Processing"]
    end

    subgraph "Frontend"
        ReactApp["React Application"]
        WebSocket["WebSocket Client"]
        FlowDisplay["Flow Table Display"]
        FlowInspector["Flow Inspector"]
        BreakpointManager["Breakpoint Manager"]
    end

    Proxy["Proxy Core"] --> WebAddon
    WebAddon --> HttpServer
    WebAddon --> WebSocketHandler
    WebAddon --> FlowProcessing

    HttpServer -- "Serves" --> ReactApp
    WebSocketHandler -- "Bi-directional\nCommunication" --> WebSocket
    WebSocket --> ReactApp
    ReactApp --> FlowDisplay
    ReactApp --> FlowInspector
    ReactApp --> BreakpointManager
```

Sources: [web/web.go:17-61](), [web/client/src/App.tsx:31-57]()

## Backend Implementation

### WebAddon

The backend is implemented as the `WebAddon` struct that implements the `Addon` interface from the proxy core. It embeds the `BaseAddon` struct and adds WebSocket functionality.

```mermaid
classDiagram
    class WebAddon {
        BaseAddon
        server *http.Server
        upgrader *websocket.Upgrader
        conns []*concurrentConn
        flowMessageState map[*Flow]messageType
        
        echo(w http.ResponseWriter, r *http.Request)
        addConn(c *concurrentConn)
        removeConn(conn *concurrentConn)
        forEachConn(do func(c *concurrentConn))
        sendFlowMayWait(f *Flow, msgFn func() (*messageFlow, error))
        Requestheaders(f *Flow)
        Request(f *Flow)
        Responseheaders(f *Flow)
        Response(f *Flow)
        ServerDisconnected(connCtx *ConnContext)
    }
```

Key components:
- **HTTP Server**: Serves the static frontend assets and provides the WebSocket endpoint
- **WebSocket Handler**: Manages WebSocket connections with clients
- **Flow Processing**: Processes HTTP flows and sends them to connected clients

Sources: [web/web.go:17-61](), [web/web.go:136-187]()

### WebSocket Message Protocol

Communication between backend and frontend is facilitated through a binary WebSocket protocol. Messages are structured with a version, type, and payload.

| Message Type | ID | Description |
|--------------|----| ------------|
| CONN | 0 | Connection information |
| REQUEST | 1 | HTTP request headers and metadata |
| REQUEST_BODY | 2 | HTTP request body |
| RESPONSE | 3 | HTTP response headers and metadata |
| RESPONSE_BODY | 4 | HTTP response body |
| CONN_CLOSE | 5 | Connection closed |
| CHANGE_REQUEST | 11 | Modify request |
| CHANGE_RESPONSE | 12 | Modify response |
| DROP_REQUEST | 13 | Drop request |
| DROP_RESPONSE | 14 | Drop response |
| CHANGE_BREAK_POINT_RULES | 21 | Update breakpoint rules |

Sources: [web/message.go:28-60](), [web/message.go:71-309]()

## Frontend Implementation

The frontend is a React-based single-page application that connects to the backend via WebSocket and displays HTTP flows in real-time.

### Main Components

```mermaid
classDiagram
    class App {
        flows: Flow[]
        flow: Flow | null
        wsStatus: string
        filterInvalid: boolean
        connMgr: ConnectionManager
        flowMgr: FlowManager
        ws: WebSocket | null
        
        initWs()
        wsSend(msg)
        render()
    }
    
    class FlowManager {
        flows: Map<string, Flow>
        showFlows: Flow[]
        filter: string
        
        add(flow: Flow)
        get(id: string): Flow
        showList(): Flow[]
        changeFilterLazy(filter: string)
    }
    
    class ConnectionManager {
        connections: Map<string, IConnection>
        
        add(id: string, conn: IConnection)
        get(id: string): IConnection
        delete(id: string)
    }
    
    class Flow {
        id: string
        request: Request
        response: Response
        connection: IConnection
        
        preview()
        getConn()
        addRequest(msg)
        addRequestBody(msg)
        addResponse(msg)
        addResponseBody(msg)
    }
    
    App --> FlowManager: uses
    App --> ConnectionManager: uses
    App --> Flow: displays
```

Sources: [web/client/src/App.tsx:31-57](), [web/client/src/App.tsx:72-190]()

### UI Components

The web interface UI consists of several key components:

1. **Flow Table**: Displays a list of all captured HTTP/HTTPS requests
2. **Flow Inspector**: Shows detailed information about a selected flow
3. **Breakpoint Manager**: Configures rules for intercepting requests/responses
4. **Connection Status Indicator**: Shows the WebSocket connection status

Sources: [web/client/src/App.tsx:192-283]()

## Request Flow and Interception

The web interface allows users to not only view but also intercept and modify HTTP flows in real-time, similar to other popular HTTP debugging proxies.

```mermaid
sequenceDiagram
    participant Client as "Client Browser"
    participant Proxy as "go-mitmproxy"
    participant WebUI as "Web Interface"
    participant Server as "Target Server"
    
    Client->>Proxy: HTTP/HTTPS Request
    Proxy->>WebUI: Notify Request Received
    
    alt Breakpoint Set for Request
        WebUI-->>Proxy: Pause Request
        Note over WebUI: User Modifies Request
        WebUI->>Proxy: Modified Request
    end
    
    Proxy->>Server: Forward Request
    Server->>Proxy: HTTP/HTTPS Response
    Proxy->>WebUI: Notify Response Received
    
    alt Breakpoint Set for Response
        WebUI-->>Proxy: Pause Response
        Note over WebUI: User Modifies Response
        WebUI->>Proxy: Modified Response
    end
    
    Proxy->>Client: Forward Response
```

Sources: [web/web.go:136-187](), [web/conn.go:148-206]()

## Breakpoint System

The breakpoint system allows users to intercept and modify HTTP requests and responses based on configurable rules.

### Breakpoint Rules Structure

```mermaid
classDiagram
    class breakPointRule {
        Method string
        URL string
        Action int
    }
    
    note for breakPointRule "Action values:\n1 - Intercept requests\n2 - Intercept responses\n3 - Intercept both"
```

Rules are configured through the web interface and sent to the backend via WebSocket. When a request or response matches a rule, the proxy pauses processing until the user provides input through the web interface.

Sources: [web/conn.go:13-17](), [web/conn.go:148-180]()

## WebSocket Communication Implementation

WebSocket communication is implemented using a concurrent connection manager that handles multiple simultaneous connections and ensures thread safety.

```mermaid
classDiagram
    class concurrentConn {
        conn *websocket.Conn
        mu sync.Mutex
        sendConnMessageMap map[string]bool
        waitChans map[string]chan interface{}
        breakPointRules []*breakPointRule
        
        trySendConnMessage(f *Flow)
        whenConnClose(connCtx *ConnContext)
        writeMessageMayWait(msg *messageFlow, f *Flow)
        writeMessage(msg *messageFlow)
        readloop()
        initWaitChan(key string)
        isIntercpt(f *Flow, mType messageType)
        waitIntercept(f *Flow)
    }
```

When a request or response matches a breakpoint rule, the backend sends a message to the frontend with the `waitIntercept` flag set to 1. This pauses the proxy and waits for the user to either let the flow continue unmodified, modify it, or drop it entirely.

Sources: [web/conn.go:19-29](), [web/conn.go:73-101](), [web/conn.go:147-206]()

## Flow Content Processing

The web interface handles various types of HTTP content, including compressed response bodies. Content is decoded when displayed to the user and re-encoded if necessary when forwarded.

```mermaid
flowchart TD
    A["Response with\nCompressed Body"] --> B["Decode Content\nEncoding"]
    B --> C["Display in\nWeb Interface"]
    C --> D["User Modifies\nContent?"]
    D -- "Yes" --> E["Update Response\nBody"]
    D -- "No" --> F["Forward Original\nResponse"]
    E --> F
```

Supported content encodings include:
- gzip
- deflate
- br (Brotli)
- zstd

Sources: [proxy/flowencoding.go:16-116]()

## User Interface Components

The web interface provides a responsive and interactive UI for working with HTTP flows.

### Flow Table

The flow table displays all captured HTTP flows with key information such as:
- Method
- Host
- Path
- Content Type
- Status Code
- Response Size
- Response Time

The table is implemented using React Bootstrap with resizable columns.

Sources: [web/client/src/App.tsx:239-273](), [web/client/src/components/Resizer.tsx:10-68]()

### Flow Inspector

When a flow is selected, the flow inspector displays detailed information about the request and response, including:
- Headers
- Query Parameters
- Request Body
- Response Body
- Timing Information

### WebSocket Reconnection Logic

The web interface implements an exponential backoff strategy for WebSocket reconnection attempts when the connection is lost:

```javascript
const wsReconnIntervals = [1, 1, 2, 2, 4, 4, 8, 8, 16, 16, 32, 32]
```

This ensures that the interface remains responsive even when the connection is temporarily interrupted.

Sources: [web/client/src/App.tsx:26-111]()

## Conclusion

The web interface provides a powerful and user-friendly way to inspect, analyze, and modify HTTP/HTTPS traffic flowing through the go-mitmproxy. It combines a responsive frontend with a robust backend implementation to deliver real-time visibility and control over network requests.

The design follows the addon pattern of the proxy core, making it a modular and extensible component that can be enabled or disabled as needed. The WebSocket-based communication protocol ensures efficient real-time updates, while the breakpoint system allows for powerful traffic manipulation capabilities.

---

