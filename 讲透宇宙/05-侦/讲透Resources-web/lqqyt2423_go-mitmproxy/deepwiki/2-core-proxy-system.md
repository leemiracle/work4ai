<!-- source: DeepWiki mcp.deepwiki.com · repo lqqyt2423/go-mitmproxy · page 2 Core Proxy System · fetched 2026-11-16 -->

# Core Proxy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [internal/helper/helper.go](internal/helper/helper.go)
- [internal/helper/proxy.go](internal/helper/proxy.go)
- [internal/helper/tls.go](internal/helper/tls.go)
- [proxy/addon.go](proxy/addon.go)
- [proxy/attacker.go](proxy/attacker.go)
- [proxy/connection.go](proxy/connection.go)
- [proxy/connection_test.go](proxy/connection_test.go)
- [proxy/entry.go](proxy/entry.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)
- [proxy/proxy_test.go](proxy/proxy_test.go)

</details>



The Core Proxy System is the central component of go-mitmproxy that handles the interception, inspection, and modification of HTTP/HTTPS traffic. It provides the fundamental mechanisms for establishing connections between clients and servers, managing TLS interception, and creating the hooks for addon functionality.

For information about extending the proxy functionality, see [Addon System](#3).
For details on the web interface for visualizing traffic, see [Web Interface](#4).

## Architecture Overview

The Core Proxy System consists of several key components that work together to intercept and process HTTP/HTTPS traffic.

```mermaid
graph TD
    subgraph "Core Proxy System"
        Proxy["Proxy"] --> Entry["entry"]
        Proxy --> Attacker["attacker"]
        Entry --> WrapListener["wrapListener"]
        WrapListener --> WrapClientConn["wrapClientConn"]
        
        WrapClientConn --> ClientConn["ClientConn"]
        Attacker --> ServerConn["ServerConn"]
        
        ClientConn --- ConnContext["ConnContext"]
        ServerConn --- ConnContext
        
        Attacker --> CA["Certificate Authority (CA)"]
        
        ConnContext --> Flow["Flow"]
        Flow --> Request["Request"]
        Flow --> Response["Response"]
    end
    
    Client["Client"] --> WrapClientConn
    ServerConn --> TargetServer["Target Server"]
    Proxy --> Addons["Addon System"]
```

Sources: [proxy/proxy.go:26-36](), [proxy/connection.go:15-95](), [proxy/attacker.go:18-46](), [proxy/entry.go:132-146]()

### Key Components

1. **Proxy**: The central structure that coordinates all proxy operations and manages the lifecycle of connections.
2. **Entry**: Handles initial client connections and HTTP CONNECT tunnels.
3. **Attacker**: Manages HTTPS interception and communication with target servers.
4. **Connection Components**:
   - **ClientConn**: Represents a connection from a client to the proxy
   - **ServerConn**: Represents a connection from the proxy to a server
   - **ConnContext**: Combines client and server connections
5. **Flow**: Represents a complete HTTP request/response cycle with all associated data.

## Connection Management

The proxy manages connections between clients and servers using a layered approach to handle both HTTP and HTTPS traffic.

```mermaid
classDiagram
    class ClientConn {
        +Id uuid.UUID
        +Conn net.Conn
        +Tls bool
        +NegotiatedProtocol string
        +UpstreamCert bool
        -clientHello *tls.ClientHelloInfo
    }
    
    class ServerConn {
        +Id uuid.UUID
        +Address string
        +Conn net.Conn
        -client *http.Client
        -tlsConn *tls.Conn
        -tlsState *tls.ConnectionState
        +TlsState() *tls.ConnectionState
    }
    
    class ConnContext {
        +ClientConn *ClientConn
        +ServerConn *ServerConn
        +Intercept bool
        +FlowCount atomic.Uint32
        -proxy *Proxy
        -closeAfterResponse bool
        -dialFn func(context.Context) error
    }
    
    class wrapClientConn {
        +Conn net.Conn
        -r *bufio.Reader
        -proxy *Proxy
        -connCtx *ConnContext
        -closeMu sync.Mutex
        -closed bool
        -closeErr error
        -closeChan chan struct{}
        +Peek(n int) ([]byte, error)
        +Read(data []byte) (int, error)
        +Close() error
    }
    
    class wrapServerConn {
        +Conn net.Conn
        -proxy *Proxy
        -connCtx *ConnContext
        -closeMu sync.Mutex
        -closed bool
        -closeErr error
        +Close() error
    }
    
    wrapClientConn "1" --> "1" ClientConn: wraps
    wrapServerConn "1" --> "1" ServerConn: wraps
    ConnContext "1" *-- "1" ClientConn: contains
    ConnContext "1" *-- "1" ServerConn: contains
```

Sources: [proxy/connection.go:15-99](), [proxy/entry.go:40-130]()

### Client Connections

When a client connects to the proxy, a `ClientConn` is created to represent this connection. The connection is wrapped in a `wrapClientConn` which provides additional functionality like peeking at the beginning of a stream to detect TLS traffic. The `ClientConn` tracks metadata about the client connection including:

- A unique identifier
- Whether the connection uses TLS
- The negotiated protocol (e.g., "h2" for HTTP/2)
- Whether to connect to the upstream server for certificate details

Sources: [proxy/connection.go:15-39](), [proxy/entry.go:40-91]()

### Server Connections

A `ServerConn` represents a connection from the proxy to the target server. It includes:

- A unique identifier
- The server address
- The actual network connection
- TLS state information (for HTTPS connections)
- An HTTP client for communicating with the server

Sources: [proxy/connection.go:42-72]()

### Connection Context

The `ConnContext` binds together a client and server connection, providing a complete context for a proxy session. It tracks:

- The client and server connections
- Whether to intercept HTTPS traffic
- The number of HTTP requests made on the connection
- Function to establish a connection to the server

Sources: [proxy/connection.go:74-99]()

## Request/Response Flow

The proxy processes HTTP and HTTPS requests differently, with special handling for HTTPS traffic to enable interception.

```mermaid
sequenceDiagram
    participant Client
    participant Entry as "entry"
    participant Attacker as "attacker"
    participant Addons
    participant Server
    
    Client->>Entry: HTTP Request
    
    alt HTTP Request
        Entry->>Attacker: initHttpDialFn
        Attacker->>Server: Connect
        Attacker->>Addons: ServerConnected
        Attacker->>Addons: Requestheaders
        Attacker->>Addons: Request
        Attacker->>Server: Forward Request
        Server->>Attacker: HTTP Response
        Attacker->>Addons: Responseheaders
        Attacker->>Addons: Response
        Attacker->>Client: Forward Response
    else HTTPS CONNECT
        Client->>Entry: CONNECT Request
        
        alt Should Intercept?
            Entry->>Client: 200 Connection Established
            
            alt UpstreamCert Enabled
                Entry->>Attacker: httpsDial (connect to server first)
                Attacker->>Server: Connect
                Attacker->>Addons: ServerConnected
                Entry->>Attacker: httpsTlsDial
                
                Note over Client,Server: TLS Handshaking
                Client->>Entry: Client Hello
                Entry->>Attacker: Forward to attacker
                Attacker->>Server: Server TLS Handshake
                Attacker->>Addons: TlsEstablishedServer
                Server->>Attacker: Server Hello
                Attacker->>Entry: Generate Certificate
                Entry->>Client: Complete Client Handshake
                
                Client->>Attacker: HTTPS Request
                Attacker->>Addons: Requestheaders/Request processing
                Attacker->>Server: Forward Request
                Server->>Attacker: HTTPS Response
                Attacker->>Addons: Responseheaders/Response processing
                Attacker->>Client: Forward Response
            else UpstreamCert Disabled
                Entry->>Client: 200 Connection Established
                Entry->>Attacker: httpsLazyAttack
                Client->>Attacker: Client Hello
                Attacker->>Client: Complete handshake with generated cert
                
                Client->>Attacker: HTTPS Request
                Attacker->>Server: Connect and handshake on demand
                Attacker->>Addons: Requestheaders/Request processing
                Attacker->>Server: Forward Request
                Server->>Attacker: HTTPS Response
                Attacker->>Addons: Responseheaders/Response processing
                Attacker->>Client: Forward Response
            end
        else Direct Connection (No Intercept)
            Entry->>Client: 200 Connection Established
            Entry->>Server: Create direct connection
            Entry->>Client: Establish tunnel
            Note over Client,Server: Direct encrypted traffic
        end
    end
```

Sources: [proxy/entry.go:175-379](), [proxy/attacker.go:142-605]()

### HTTP Request Handling

1. Client sends an HTTP request to the proxy
2. The `entry` component accepts the connection and passes it to the `attacker`
3. The `attacker` initiates a connection to the target server
4. Request flows through addon hooks for potential modification
5. The proxy forwards the (possibly modified) request to the server
6. Response is processed through addon hooks and returned to the client

Sources: [proxy/attacker.go:411-605]()

### HTTPS Interception

HTTPS interception happens in several phases:

1. Client sends a CONNECT request to the proxy
2. Proxy decides whether to intercept based on rules
3. If intercepting:
   - Proxy sends a 200 Connection Established response
   - Proxy performs TLS handshake with client using a generated certificate
   - Proxy establishes TLS connection to the target server
   - HTTPS traffic is decrypted, processed, and re-encrypted
4. If not intercepting:
   - Proxy establishes a direct tunnel between client and server

Sources: [proxy/entry.go:216-379](), [proxy/attacker.go:97-253]()

## Certificate Management

The proxy uses a Certificate Authority (CA) to generate certificates on-the-fly for HTTPS interception. The CA can be configured to use:

1. A self-signed CA stored on disk (default)
2. A custom CA provided through configuration

```mermaid
graph TD
    subgraph "Certificate Management"
        Proxy["Proxy"] --> CA["Certificate Authority"]
        CA --> RootCert["Root Certificate"]
        CA --> CertCache["Certificate Cache"]
        
        ClientHello["Client Hello"] --> GetCert["GetCert(serverName)"]
        GetCert --> CertCache
        
        CertCache -- "Cache Miss" --> GenerateCert["Generate Certificate"]
        GenerateCert --> RootCert
        GenerateCert --> CertCache
        
        CertCache -- "Return Certificate" --> ProxyTLS["Proxy TLS Handshake"]
    end
```

When a client initiates a TLS handshake, the proxy:

1. Extracts the server name from the ClientHello message
2. Requests a certificate for that server name from the CA
3. Uses the generated certificate to complete the TLS handshake with the client

Sources: [proxy/attacker.go:91-96](), [proxy/proxy.go:84-90]()

## Upstream Proxy Support

The proxy supports chaining through an upstream proxy, allowing it to operate behind another proxy server.

```mermaid
graph LR
    Client["Client"] --> GoMITMProxy["go-mitmproxy"]
    GoMITMProxy --> UpstreamProxy["Upstream Proxy"]
    UpstreamProxy --> TargetServer["Target Server"]
```

Upstream proxies can be configured:
1. Via the `Upstream` option in `Options`
2. By setting a custom function using `SetUpstreamProxy()`
3. Through environment variables (HTTP_PROXY, HTTPS_PROXY, etc.)

Sources: [proxy/proxy.go:96-116](), [proxy/proxy.go:118-131]()

## Proxy Configuration

The Core Proxy System is configured through the `Options` structure:

| Option | Type | Description |
|--------|------|-------------|
| Debug | int | Debug level for logging |
| Addr | string | Address and port to listen on |
| StreamLargeBodies | int64 | Size threshold for streaming bodies (bytes) |
| SslInsecure | bool | Whether to skip SSL verification |
| CaRootPath | string | Path to CA certificate and key |
| NewCaFunc | function | Function to create a custom CA |
| Upstream | string | Upstream proxy URL |

Sources: [proxy/proxy.go:16-24]()

Example configuration:

```go
opts := &proxy.Options{
    Addr:              ":8080",
    StreamLargeBodies: 1024 * 1024 * 5, // 5MB
    SslInsecure:       true,
    CaRootPath:        "/path/to/ca",
}
proxy, err := proxy.NewProxy(opts)
```

## Extension Points

The Core Proxy System provides several extension points:

1. **Addon System**: Hooks into various stages of request/response processing
2. **Custom Interception Rules**: Control which traffic is intercepted via `SetShouldInterceptRule()`
3. **Custom Upstream Proxy Selection**: Route traffic through different upstream proxies via `SetUpstreamProxy()`
4. **Proxy Authentication**: Implement custom authentication via `SetAuthProxy()`

Sources: [proxy/proxy.go:92-135](), [examples/proxy-auth/main.go:17-50]()

## Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ClientConnected: Client connects to proxy
    ClientConnected --> HttpRequest: HTTP request
    ClientConnected --> ConnectRequest: HTTPS CONNECT request
    
    ConnectRequest --> DirectConnection: No interception
    ConnectRequest --> TlsInterception: Should intercept
    
    DirectConnection --> ClientDisconnected: Connection closes
    
    TlsInterception --> ServerConnected: Connect to target server
    TlsInterception --> TlsEstablishedServer: TLS handshake complete
    
    HttpRequest --> ServerConnected: Connect to target server
    ServerConnected --> Requestheaders: Process request headers
    Requestheaders --> Request: Process full request
    Request --> Responseheaders: Process response headers
    Responseheaders --> Response: Process full response
    Response --> ClientDisconnected: Client connection closes
    Response --> ServerDisconnected: Server connection closes
    
    ServerDisconnected --> [*]
    ClientDisconnected --> [*]
```

Sources: [proxy/addon.go:11-47](), [proxy/entry.go:69-91](), [proxy/entry.go:94-130]()

The lifecycle of a connection includes these main stages:

1. **Connection Establishment**:
   - Client connects to proxy
   - For HTTPS, a CONNECT tunnel is established and TLS interception occurs
   - Proxy connects to the target server

2. **Request Processing**:
   - Request headers are processed
   - Request body is processed (if not streaming)
   - Request is forwarded to the server

3. **Response Processing**:
   - Response headers are processed
   - Response body is processed (if not streaming)
   - Response is forwarded to the client

4. **Connection Termination**:
   - Server connection closes
   - Client connection closes

The lifecycle triggers various addon hooks at each stage, allowing for extensive customization of the proxy behavior.

---

