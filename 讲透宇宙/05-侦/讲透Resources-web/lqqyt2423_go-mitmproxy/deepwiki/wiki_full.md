# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)
- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)

</details>



Go-mitmproxy is a Go implementation of mitmproxy, a tool for performing man-in-the-middle inspection and modification of HTTP/HTTPS traffic. It allows developers and security professionals to intercept, analyze, and modify network requests and responses passing between clients and servers.

This overview provides a high-level introduction to the go-mitmproxy architecture, its key components, and how traffic flows through the system. For more detailed information about specific components, please refer to their respective documentation pages.

## Key Features

Go-mitmproxy offers a rich set of features for HTTP/HTTPS traffic analysis and manipulation:

- Intercepts and displays HTTP/HTTPS traffic through a web interface
- Supports plugin-based extension through an addon system
- Provides SSL/TLS certificate management compatible with the original mitmproxy
- Offers Map Remote and Map Local capabilities to reroute or serve local content
- Supports HTTP/2 protocol
- Includes a web interface for traffic inspection and manipulation

Currently, go-mitmproxy only supports explicit proxy mode (manually configuring clients to use the proxy) and does not support transparent proxying or WebSocket protocol parsing.

Sources: [README.md:5-21](), [README_CN.md:5-21]()

## System Architecture

### High-Level Architecture Overview

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface"]
        WebUI["Web Interface"]
    end

    subgraph "Core Proxy System"
        Proxy["Proxy Core
        (proxy.Proxy)"]
        AddonSystem["Addon System"]
        CertManager["Certificate Manager
        (attacker.ca)"]
        ConnHandler["Connection Handler
        (entry)"]
    end

    subgraph "Extension Layer"
        DumperAddon["Dumper Addon"]
        MapRemoteAddon["Map Remote Addon"]
        MapLocalAddon["Map Local Addon"]
        WebAddon["Web Interface Addon"]
        CustomAddons["Custom Addons"]
    end

    subgraph "Network Layer"
        ClientConn["Client Connection"]
        ServerConn["Server Connection"]
        UpstreamProxy["Upstream Proxy (Optional)"]
    end

    CLI --> Proxy
    WebUI <--> WebAddon
    Proxy --> ConnHandler
    Proxy --> AddonSystem
    Proxy --> CertManager
    ConnHandler --> ClientConn
    ConnHandler --> ServerConn
    ServerConn -.-> UpstreamProxy
    AddonSystem --> DumperAddon
    AddonSystem --> MapRemoteAddon
    AddonSystem --> MapLocalAddon
    AddonSystem --> WebAddon
    AddonSystem --> CustomAddons
    WebAddon --> WebUI
```

Sources: [proxy/proxy.go:26-36](), [README.md:7-14]()

The system is structured into several interconnected layers:

1. **User Interface Layer**: Provides interaction points for users through command line and web interfaces
2. **Core Proxy System**: Contains the main proxy functionality, certificate management, and addon system
3. **Extension Layer**: Contains built-in and custom addons that extend functionality
4. **Network Layer**: Handles connections to clients and target servers

At the center of the system is the `Proxy` object, which orchestrates the interaction between all components.

## Request/Response Flow

The following diagram illustrates how HTTP/HTTPS requests and responses flow through go-mitmproxy:

```mermaid
sequenceDiagram
    participant Client
    participant ClientConn as "ClientConn"
    participant Proxy as "Proxy Core"
    participant Addons as "Addon System"
    participant ServerConn as "ServerConn"
    participant Server
    
    Client->>ClientConn: HTTP(S) Request
    ClientConn->>Proxy: Process Request
    
    Proxy->>Addons: ClientConnected event
    
    alt HTTPS Connection
        Client->>ClientConn: CONNECT Request
        ClientConn->>Proxy: Handle CONNECT
        
        alt Should Intercept?
            Proxy->>CertManager: Get certificate for hostname
            Proxy->>ClientConn: TLS Handshake with Client
            Proxy->>ServerConn: TLS Handshake with Server
            Proxy->>Addons: TlsEstablishedServer event
        else Direct Connection
            Proxy->>ClientConn: Establish Tunnel
            Note over ClientConn,ServerConn: Direct encrypted traffic
        end
    end
    
    Proxy->>Addons: Requestheaders event
    Proxy->>Addons: Request event
    
    alt Modified by Addon?
        Addons-->>Proxy: Modified Request
    end
    
    Proxy->>ServerConn: Forward Request
    Proxy->>Addons: ServerConnected event
    ServerConn->>Server: HTTP Request
    
    Server->>ServerConn: HTTP Response
    ServerConn->>Proxy: Process Response
    
    Proxy->>Addons: Responseheaders event
    Proxy->>Addons: Response event
    
    alt Modified by Addon?
        Addons-->>Proxy: Modified Response
    end
    
    Proxy->>ClientConn: Forward Response
    ClientConn->>Client: HTTP Response
    
    Client->>ClientConn: Close Connection
    ClientConn->>Proxy: Handle Disconnection
    Proxy->>Addons: ClientDisconnected event
    
    Proxy->>ServerConn: Close Connection
    ServerConn->>Proxy: Handle Disconnection
    Proxy->>Addons: ServerDisconnected event
```

Sources: [README.md:116-152](), [proxy/proxy.go:26-136]()

This sequence demonstrates how go-mitmproxy intercepts the communication between client and server, processes it through addons, and provides various event hooks for custom functionality.

## Core Components

### Proxy Core

The central component of go-mitmproxy is the `Proxy` struct, which:

- Manages configuration options through `Options`
- Maintains a list of addons for extending functionality
- Controls connection handling and interception logic
- Manages certificate generation and TLS interception

The `Proxy` is initialized with a set of options and contains references to the entry point for connections and the "attacker" component responsible for TLS interception.

```mermaid
classDiagram
    class Proxy {
        +Options *Options
        +Version string
        +Addons []Addon
        -entry *entry
        -attacker *attacker
        -shouldIntercept func(req *http.Request) bool
        -upstreamProxy func(req *http.Request) (*url.URL, error)
        -authProxy func(res http.ResponseWriter, req *http.Request) (bool, error)
        +NewProxy(opts *Options) (*Proxy, error)
        +AddAddon(addon Addon)
        +Start() error
        +Close() error
        +Shutdown(ctx context.Context) error
        +GetCertificate() x509.Certificate
    }
    
    class Options {
        +Debug int
        +Addr string
        +StreamLargeBodies int64
        +SslInsecure bool
        +CaRootPath string
        +NewCaFunc func() (cert.CA, error)
        +Upstream string
    }
    
    class Addon {
        <<interface>>
        +ClientConnected(*ClientConn)
        +ClientDisconnected(*ClientConn)
        +ServerConnected(*ConnContext)
        +ServerDisconnected(*ConnContext)
        +TlsEstablishedServer(*ConnContext)
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Responseheaders(*Flow)
        +Response(*Flow)
    }
    
    Proxy "1" --> "1" Options : has
    Proxy "1" --> "*" Addon : manages
```

Sources: [proxy/proxy.go:16-36](), [proxy/proxy.go:41-61]()

### Addon System

Go-mitmproxy implements an extensible addon system that allows for custom processing of traffic at various stages. The addon interface provides hooks for events such as:

- Connection establishment and termination
- TLS handshake completion
- Request and response header processing
- Complete request and response processing
- Stream modification

Each addon can process these events, allowing for monitoring, logging, modification, or other custom behaviors.

Sources: [README.md:116-152](), [proxy/proxy.go:63-65]()

### Connection Handling

Go-mitmproxy uses an entry point to accept incoming connections and an attacker component to handle TLS interception. The proxy maintains connections with both clients and target servers, and can optionally use upstream proxies.

The system handles HTTP(S) traffic through:

1. Accepting client connections
2. For HTTPS, performing TLS interception using generated certificates
3. Establishing connections to target servers (directly or through upstream proxies)
4. Processing and forwarding traffic between clients and servers

Sources: [proxy/proxy.go:66-74](), [proxy/proxy.go:96-131]()

### Authentication Support

Go-mitmproxy supports proxy authentication to control who can use the proxy. The authentication system can be customized by providing a function that validates the authentication credentials.

```go
// Example of configuring proxy authentication
auth := &UserAuth{
    Username: "proxy",
    Password: "proxy",
}
p.SetAuthProxy(auth.AuthEntrypAuth)
```

Sources: [examples/proxy-auth/main.go:17-50](), [proxy/proxy.go:133-135]()

## Configuration Options

Go-mitmproxy can be configured through several options:

| Option | Description | Default |
|--------|-------------|---------|
| `Addr` | Proxy listen address | `:9080` |
| `StreamLargeBodies` | Size threshold for streaming large bodies (bytes) | 5MB |
| `SslInsecure` | Disable SSL/TLS certificate verification | `false` |
| `CaRootPath` | Path for certificate generation | `~/.mitmproxy` |
| `NewCaFunc` | Function to create CA certificates | - |
| `Upstream` | Upstream proxy address | - |

The proxy can also be configured to use specific interception rules, upstream proxies, and authentication methods through dedicated setter methods.

Sources: [proxy/proxy.go:16-24](), [README.md:44-81]()

## Getting Started

To use go-mitmproxy, you can either use the command-line tool or integrate it into your own applications.

### Command Line Usage

Install and run go-mitmproxy as a standalone tool:

```bash
# Install
go install github.com/lqqyt2423/go-mitmproxy/cmd/go-mitmproxy@latest

# Run
go-mitmproxy
```

This starts the proxy on port 9080 and the web interface on port 9081.

Sources: [README.md:27-40]()

### Programmatic Usage

Integrate go-mitmproxy into your own applications:

```go
// Create options
opts := &proxy.Options{
    Addr:              ":9080",
    StreamLargeBodies: 1024 * 1024 * 5,
}

// Create and start proxy
p, err := proxy.NewProxy(opts)
if err != nil {
    log.Fatal(err)
}

// Add custom addons
p.AddAddon(&MyCustomAddon{})

// Start the proxy
log.Fatal(p.Start())
```

Sources: [README.md:87-108]()

## Additional Resources

For more detailed information on specific components or usage scenarios, refer to these related wiki pages:

- For more details on the addon system and creating custom addons, see [Addon System](#3)
- For information about the web interface, see [Web Interface](#4)
- For command-line options and configurations, see [Command Line Interface](#5)

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)
- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)

</details>



This page provides an overview of the key features and capabilities of go-mitmproxy, a Golang implementation of the man-in-the-middle HTTP/HTTPS proxy. It covers the core functionality, interception capabilities, addon system, and web interface features that make go-mitmproxy a powerful tool for analyzing and manipulating HTTP traffic.

For details on the overall architecture and how these components interact, see [Architecture Overview](#1.2).

## Core Proxy Capabilities

go-mitmproxy provides a robust set of core proxy capabilities that enable HTTP and HTTPS traffic interception and analysis:

- **HTTP/HTTPS Interception**: Captures and analyzes plaintext HTTP traffic and encrypted HTTPS traffic through TLS interception
- **HTTP/2 Support**: Full support for intercepting and analyzing HTTP/2 traffic
- **SSL/TLS Certificate Management**: Generates and manages certificates for HTTPS interception
- **Proxy Authentication**: Supports Basic authentication for controlling proxy access
- **Upstream Proxy Support**: Can forward traffic to another proxy server
- **Configurable Host Filtering**: Allows specifying which hosts to intercept or ignore

```mermaid
flowchart TD
    subgraph "Core Proxy Capabilities"
        HTTP["HTTP Interception"]
        HTTPS["HTTPS Interception"]
        HTTP2["HTTP/2 Support"]
        CERT["Certificate Management"]
        AUTH["Proxy Authentication"]
        UP["Upstream Proxy"]
        FILTER["Host Filtering"]
    end

    Client["Client"] --> PROXY["go-mitmproxy"]
    PROXY --> Server["Server"]
    
    PROXY --- HTTP
    PROXY --- HTTPS
    PROXY --- HTTP2
    PROXY --- CERT
    PROXY --- AUTH
    PROXY --- UP
    PROXY --- FILTER
```

Sources: [proxy/proxy.go:16-36](), [README.md:7-14](), [README.md:43-81]()

### Certificate Management

go-mitmproxy handles HTTPS interception through dynamic certificate generation. Key features include:

- **Root CA Compatibility**: Uses the same format and location (~/.mitmproxy) as the Python version of mitmproxy
- **On-Demand Certificate Generation**: Creates certificates for HTTPS hosts as needed
- **Certificate Caching**: Improves performance by reusing certificates
- **Custom CA Support**: Allows using a custom certificate authority 

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "go-mitmproxy" as P
    participant "Target Server" as S
    
    C->>P: CONNECT request
    P->>P: Should intercept?
    
    alt Intercept HTTPS
        P->>P: Generate/retrieve certificate for host
        P->>C: TLS handshake with client cert
        P->>S: TLS handshake with server
        P->>C: 200 Connection Established
        C->>P: HTTP request over TLS
        P->>S: HTTP request over TLS
        S->>P: HTTP response
        P->>C: HTTP response
    else Don't intercept
        P->>C: 200 Connection Established
        P->>S: Establish direct tunnel
        Note over C,S: Direct encrypted traffic
    end
```

Sources: [proxy/proxy.go:84-90](), [README.md:11-12]()

### Proxy Authentication

go-mitmproxy supports proxy authentication to control access:

- **Basic Authentication**: Validates username/password credentials
- **Multiple User Support**: Can configure multiple valid username/password pairs
- **Flexible Authentication Logic**: Custom authentication logic can be implemented

Example implementation:

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "UserAuth" as A
    participant "go-mitmproxy" as P
    
    C->>P: HTTP request without auth
    P->>A: AuthEntrypAuth()
    A->>C: 407 Proxy Authentication Required
    C->>P: HTTP request with Proxy-Authorization
    P->>A: AuthEntrypAuth()
    A->>A: parseRequestAuth()
    
    alt Valid Credentials
        A->>P: true, nil
        P->>+C: Process request normally
    else Invalid Credentials
        A->>P: false, error
        P->>C: 407 Proxy Authentication Required
    end
```

Sources: [examples/proxy-auth/main.go:12-70](), [README.md:69-70]()

## Extensibility Through Addons

go-mitmproxy uses an addon system that allows for extending functionality through plugins:

- **Event-Based Hooks**: Addons can register for specific events in the request/response lifecycle
- **Request/Response Modification**: Can view and modify requests and responses
- **Connection Events**: Hooks for client and server connection events
- **Stream Processing**: Support for streaming large request/response bodies

The addon interface provides these event hooks:

```mermaid
flowchart TD
    subgraph "Addon Interface Events"
        CC["ClientConnected"]
        CD["ClientDisconnected"]
        SC["ServerConnected"]
        SD["ServerDisconnected"]
        TLS["TlsEstablishedServer"]
        RQH["Requestheaders"]
        RQ["Request"]
        RSH["Responseheaders"]
        RS["Response"]
        SREQ["StreamRequestModifier"]
        SRES["StreamResponseModifier"]
    end
    
    subgraph "Built-in Addons"
        DUMP["Dumper Addon"]
        MAP_R["Map Remote Addon"]
        MAP_L["Map Local Addon"]
        WEB["Web Interface Addon"]
        LOG["Log Addon"]
    end
    
    ADDON["Addon System"] --> CC & CD & SC & SD & TLS & RQH & RQ & RSH & RS & SREQ & SRES
    ADDON --> DUMP & MAP_R & MAP_L & WEB & LOG
```

Sources: [README.md:117-151](), [proxy/proxy.go:63-64]()

### Built-in Addons

go-mitmproxy includes several built-in addons:

- **Dumper**: Outputs traffic information to the console
- **Map Remote**: Redirects requests to different URLs
- **Map Local**: Serves local files instead of making requests
- **Web Interface**: Provides a web-based UI for traffic analysis
- **Log Addon**: Basic logging of requests and responses

Sources: [README.md:10-14]()

## Web Interface

go-mitmproxy provides a powerful web interface for visualizing and analyzing traffic:

- **Real-time Traffic Display**: View HTTP/HTTPS requests as they happen
- **Detailed Request/Response Inspection**: Examine headers, parameters, and bodies
- **JSON Formatting**: Automatic formatting of JSON content for readability
- **Binary Data Viewing**: View binary response data
- **Advanced Filtering**: Filter traffic based on various criteria
- **Request Interception**: Set breakpoints to intercept and modify requests or responses before they're sent
- **Flow Management**: Save, restore, and manage captured traffic

```mermaid
flowchart TD
    subgraph "Web Interface Features"
        FLOW["Flow Table"] --> DETAIL["Request/Response Details"]
        DETAIL --> HEADERS["Headers View"]
        DETAIL --> PARAMS["Parameters View"]
        DETAIL --> BODY["Body View"]
        BODY --> JSON["JSON Formatter"]
        BODY --> BIN["Binary Viewer"]
        FLOW --> FILTER["Filter System"]
        FLOW --> BP["Breakpoint Management"]
    end
    
    USER["User"] --> WEB["Web Interface :9081"]
    WEB --> FLOW
    
    PROXY["go-mitmproxy :9080"] --> WEB
```

Sources: [README.md:154-164](), [README.md:166-173]()

## Interception Features

go-mitmproxy provides fine-grained control over which traffic to intercept and how:

### Map Local

Map Local allows serving local files instead of making requests to the server:

- **URL Pattern Matching**: Configure which URLs should be mapped to local files
- **File-based Responses**: Serve files from your local filesystem
- **Content-Type Control**: Proper content-type handling based on file extensions

### Map Remote

Map Remote enables redirecting requests to different URLs:

- **URL Rewriting**: Change request URLs to go to different hosts or paths
- **Testing Different Environments**: Easily switch between development, staging, and production APIs
- **A/B Testing**: Route traffic to different backend implementations

```mermaid
flowchart LR
    subgraph "Map Local/Remote"
        ML["Map Local"]
        MR["Map Remote"]
    end
    
    Client["Client"] --> PROXY["go-mitmproxy"]
    
    PROXY --> ML
    ML --> LocalFile["Local File System"]
    
    PROXY --> MR
    MR --> AltServer["Alternative Server"]
    
    PROXY --> Server["Original Target Server"]
```

Sources: [README.md:12](), [README.md:65-68]()

## Configuration Options

go-mitmproxy offers extensive configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| addr | Proxy listening address | :9080 |
| allow_hosts | List of hosts to intercept | all |
| ignore_hosts | List of hosts to not intercept | none |
| cert_path | Path for certificate storage | ~/.mitmproxy |
| debug | Debug level (0-2) | 0 |
| map_local | Map local configuration file | none |
| map_remote | Map remote configuration file | none |
| proxyauth | Authentication settings | none |
| ssl_insecure | Ignore upstream SSL verification | false |
| upstream | Upstream proxy server | none |
| upstream_cert | Connect to upstream for certificate details | true |
| web_addr | Web interface address | :9081 |
| StreamLargeBodies | Size threshold for streaming bodies | 5MB |

Sources: [proxy/proxy.go:16-24](), [README.md:43-81]()

## Limitations

While go-mitmproxy provides extensive functionality, it has some limitations:

- **No Transparent Proxy Mode**: Only supports explicitly configured proxies, not transparent interception
- **No WebSocket Support**: Currently does not support WebSocket protocol parsing
- **Limited Protocol Support**: Primarily focuses on HTTP/1.x and HTTP/2 with some limitations

Sources: [README.md:16-21]()

## Advanced Features

### Stream Processing

For handling large request or response bodies efficiently:

- **Memory-Efficient Processing**: Bodies larger than the configured threshold are streamed
- **Stream Modification**: Can modify request/response streams on-the-fly
- **Configurable Threshold**: Set the size at which bodies are streamed rather than buffered completely

```mermaid
flowchart TD
    subgraph "Stream Processing"
        Check["Check Body Size"]
        Stream["Stream Mode"]
        Buffer["Buffer Mode"]
    end
    
    Check -->|Size > Threshold| Stream
    Check -->|Size < Threshold| Buffer
    
    Stream --> StreamMod["StreamRequestModifier/\nStreamResponseModifier"]
    Buffer --> BuffMod["Request/Response Handler"]
    
    StreamMod --> Forward["Forward Data"]
    BuffMod --> Forward
```

Sources: [proxy/proxy.go:18-19](), [proxy/proxy.go:42-44](), [README.md:117-151]()

### Should Intercept Rules

go-mitmproxy allows setting custom rules to determine which connections should be intercepted:

- **Host-Based Rules**: Intercept specific hosts
- **Path-Based Rules**: Intercept specific URL paths
- **Method-Based Rules**: Intercept specific HTTP methods
- **Custom Logic**: Implement complex interception rules

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "go-mitmproxy" as P
    participant "Server" as S
    
    C->>P: Request
    P->>P: shouldIntercept(req)
    
    alt Should Intercept
        P->>P: Process with addons
        P->>S: Forward request
        S->>P: Response
        P->>P: Process with addons
        P->>C: Modified response
    else Should Not Intercept
        P->>S: Forward request unchanged
        S->>P: Response
        P->>C: Forward response unchanged
    end
```

Sources: [proxy/proxy.go:33](), [proxy/proxy.go:92-94]()

## Practical Use Cases

go-mitmproxy can be used for various practical scenarios:

- **API Testing and Debugging**: Inspect API requests and responses
- **Security Analysis**: Examine HTTPS traffic for security vulnerabilities
- **Web Application Development**: Debug web application network issues
- **Mobile App Testing**: Intercept and analyze mobile app traffic
- **Performance Monitoring**: Analyze network performance issues
- **Content Modification**: Modify request or response content for testing purposes

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/addon.go](proxy/addon.go)
- [proxy/attacker.go](proxy/attacker.go)
- [proxy/connection.go](proxy/connection.go)
- [proxy/connection_test.go](proxy/connection_test.go)
- [proxy/entry.go](proxy/entry.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)
- [proxy/proxy_test.go](proxy/proxy_test.go)
- [proxy/websocket.go](proxy/websocket.go)

</details>



This document provides a technical overview of the go-mitmproxy system architecture, explaining the core components, their interactions, and how HTTP/HTTPS traffic flows through the system. For information about installing and using the proxy, see [Getting Started](#1.3). For details on extending the proxy with custom addons, see [Creating Custom Addons](#3.3).

## Core Components

The go-mitmproxy system consists of several key components that work together to intercept, inspect, and potentially modify HTTP/HTTPS traffic.

```mermaid
classDiagram
    class Proxy {
        +Options *Options
        +Addons []Addon
        +Start() error
        +Close() error
        +AddAddon(addon Addon)
        +SetShouldInterceptRule()
        +SetUpstreamProxy()
    }
    
    class Options {
        +Debug int
        +Addr string
        +StreamLargeBodies int64
        +SslInsecure bool
        +CaRootPath string
        +Upstream string
    }
    
    class entry {
        -proxy *Proxy
        -server *http.Server
        +start() error
        +ServeHTTP()
        +handleConnect()
    }
    
    class attacker {
        -proxy *Proxy
        -ca cert.CA
        -server *http.Server
        +attack()
        +serverTlsHandshake()
    }
    
    class ClientConn {
        +Id uuid.UUID
        +Conn net.Conn
        +Tls bool
        +NegotiatedProtocol string
    }
    
    class ServerConn {
        +Id uuid.UUID
        +Address string
        +Conn net.Conn
        +tlsConn *tls.Conn
    }
    
    class ConnContext {
        +ClientConn *ClientConn
        +ServerConn *ServerConn
        +Intercept bool
    }
    
    class Addon {
        <<interface>>
        +ClientConnected(*ClientConn)
        +ClientDisconnected(*ClientConn)
        +ServerConnected(*ConnContext)
        +ServerDisconnected(*ConnContext)
        +TlsEstablishedServer(*ConnContext)
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Responseheaders(*Flow)
        +Response(*Flow)
    }
    
    Proxy "1" *-- "1" entry
    Proxy "1" *-- "1" attacker
    Proxy "1" o-- "*" Addon
    Proxy "1" *-- "1" Options
    ConnContext "1" *-- "1" ClientConn
    ConnContext "1" *-- "1" ServerConn
    entry ..> ConnContext : creates
    attacker ..> ConnContext : uses
```

Sources: [proxy/proxy.go:26-36](), [proxy/connection.go:15-72](), [proxy/attacker.go:18-47](), [proxy/entry.go:132-146](), [proxy/addon.go:11-47]()

### The Proxy Core

The `Proxy` is the central component that coordinates all activities. It maintains a collection of addons and handles the setup of connection processing. It contains two main internal components:

1. **`entry`**: Handles initial connections and HTTP tunneling via the CONNECT method
2. **`attacker`**: Manages TLS interception and HTTP request/response processing

The `Options` structure provides configuration for the proxy, including listening address, SSL handling settings, and upstream proxy configuration.

Sources: [proxy/proxy.go:16-24](), [proxy/proxy.go:41-61]()

### Connection Management

Connections in go-mitmproxy are represented by several types:

- **`ClientConn`**: Represents a connection from a client to the proxy
- **`ServerConn`**: Represents a connection from the proxy to a target server
- **`ConnContext`**: Contains both client and server connections plus metadata about the connection state

The system uses wrapper types for connections to add additional functionality and track connection state:

- **`wrapClientConn`**: Adds buffering and lifecycle management to client connections
- **`wrapServerConn`**: Provides connection lifecycle management for server connections

Sources: [proxy/connection.go:15-95](), [proxy/entry.go:40-90]()

## Request Flow Architecture

The following diagram illustrates how requests flow through the system:

```mermaid
sequenceDiagram
    participant Client
    participant Entry as "entry"
    participant Attacker as "attacker"
    participant Addons
    participant Server
    
    Client->>Entry: HTTP Request
    
    alt HTTPS Connection (CONNECT)
        Client->>Entry: CONNECT Request
        Entry->>Addons: Requestheaders
        
        alt Should Intercept?
            Entry->>Client: Establish Tunnel
            Entry->>Attacker: TLS Handshake
            Attacker->>Server: TLS Handshake
            Attacker->>Addons: TlsEstablishedServer
            Client->>Attacker: HTTPS Request
        else Direct Tunnel
            Entry->>Client: Establish Tunnel
            Entry->>Server: Direct Connection
            Note over Client,Server: Encrypted Traffic
        end
    else Plain HTTP
        Entry->>Attacker: Initialize HTTP Dial
    end
    
    Attacker->>Addons: Requestheaders
    Attacker->>Addons: Request
    
    alt Modified by Addon?
        Addons->>Attacker: Modified Request
    else
        Attacker->>Server: Forward Original Request
    end
    
    Server->>Attacker: Response
    Attacker->>Addons: Responseheaders
    Attacker->>Addons: Response
    
    alt Modified by Addon?
        Addons->>Attacker: Modified Response
    else
        Attacker->>Client: Forward Original Response
    end
```

Sources: [proxy/entry.go:175-214](), [proxy/entry.go:216-247](), [proxy/attacker.go:142-605]()

### HTTP Processing

For plain HTTP requests:
1. The `entry` component accepts the connection and processes the initial request
2. It passes the request to the `attacker` component which initializes an HTTP dial to the target server
3. The request flows through addon hooks (Requestheaders, Request)
4. The request is sent to the server and the response is received
5. The response flows through addon hooks (Responseheaders, Response)
6. The response is sent back to the client

Sources: [proxy/entry.go:175-214](), [proxy/attacker.go:411-605]()

### HTTPS Interception

HTTPS interception is more complex and involves certificate manipulation:

1. Client sends a CONNECT request to establish a tunnel
2. The proxy decides whether to intercept or tunnel directly based on configured rules
3. If intercepting:
   - The proxy establishes a connection with the client using a dynamically generated certificate
   - The proxy connects to the target server with its own TLS handshake
   - This creates two separate TLS connections with the proxy in the middle
4. HTTP processing then occurs similar to plain HTTP requests

The proxy supports two HTTPS interception modes:
- **Early connection** (`UpstreamCert: true`): Connects to the server before completing the client handshake
- **Lazy connection** (`UpstreamCert: false`): Only connects to the server after completing the client handshake

Sources: [proxy/entry.go:216-247](), [proxy/entry.go:276-378](), [proxy/attacker.go:200-253](), [proxy/attacker.go:294-376]()

## Addon System

The addon system provides a flexible way to extend the proxy's functionality. Addons implement the `Addon` interface and can hook into various stages of the request/response lifecycle.

```mermaid
classDiagram
    class Addon {
        <<interface>>
        +ClientConnected(*ClientConn)
        +ClientDisconnected(*ClientConn)
        +ServerConnected(*ConnContext)
        +ServerDisconnected(*ConnContext)
        +TlsEstablishedServer(*ConnContext)
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Responseheaders(*Flow)
        +Response(*Flow)
        +StreamRequestModifier(*Flow, io.Reader) io.Reader
        +StreamResponseModifier(*Flow, io.Reader) io.Reader
        +AccessProxyServer(*http.Request, http.ResponseWriter)
    }
    
    class BaseAddon {
        <<concrete>>
    }
    
    class LogAddon {
        <<concrete>>
    }
    
    class UpstreamCertAddon {
        <<concrete>>
        +UpstreamCert bool
    }
    
    class CustomAddon {
        <<concrete>>
    }
    
    Addon <|.. BaseAddon
    BaseAddon <|-- LogAddon
    BaseAddon <|-- UpstreamCertAddon
    BaseAddon <|-- CustomAddon
```

Sources: [proxy/addon.go:11-114]()

Key addon lifecycle hooks include:
- **Connection events**: ClientConnected, ClientDisconnected, ServerConnected, ServerDisconnected
- **TLS events**: TlsEstablishedServer
- **HTTP request events**: Requestheaders, Request
- **HTTP response events**: Responseheaders, Response
- **Streaming events**: StreamRequestModifier, StreamResponseModifier

The `BaseAddon` provides empty implementations of all methods, allowing concrete addons to implement only the methods they need.

Sources: [proxy/addon.go:49-63]()

## Flow System

The `Flow` represents a complete HTTP transaction including the request, response, and connection context. It's the primary data structure that addons interact with to inspect and modify HTTP traffic.

```mermaid
graph TD
    subgraph "Flow Structure"
        Flow["Flow"] --> ConnContext["ConnContext"]
        Flow --> Request["Request"]
        Flow --> Response["Response"]
        ConnContext --> ClientConn["ClientConn"]
        ConnContext --> ServerConn["ServerConn"]
        Request --> Method["Method"]
        Request --> URL["URL"]
        Request --> Header["Header"]
        Request --> Body["Body"]
        Response --> StatusCode["StatusCode"]
        Response --> Header2["Header"]
        Response --> Body2["Body"]
    end
```

A Flow is created when a request is received, and it persists until the response is complete. Addons can modify the request before it's sent to the server, or modify the response before it's sent to the client.

Sources: [proxy/attacker.go:460-462]()

## Certificate Management

To intercept HTTPS traffic, go-mitmproxy dynamically generates certificates for requested domains. This is handled by the certificate authority (CA) component in the attacker system:

```mermaid
graph TD
    subgraph "Certificate System"
        Attacker["attacker"] --> CA["CA Interface"]
        CA --> SelfSignCA["SelfSignCA"]
        Attacker --> GetCertificate["GetCertificate()"]
        GetCertificate --> CertCache["Certificate Cache"]
        CertCache --> GenerateCert["Generate Certificate"]
    end
```

The proxy contains built-in CA capabilities that can generate certificates on the fly. Users need to add the proxy's root certificate to their trusted certificate store for transparent HTTPS inspection.

Sources: [proxy/attacker.go:84-97](), [proxy/proxy.go:84-90]()

## Connection Lifecycle

Understanding the lifecycle of connections is crucial for developing addons or debugging issues:

```mermaid
graph TD
    ClientConnect["Client connects"] --> Accept["Proxy accepts connection"]
    Accept --> CreateContext["Create ConnContext"]
    Accept --> ClientConnectedEvent["Trigger ClientConnected"]
    
    subgraph "Request Processing"
        CreateContext --> HandleRequest["Handle HTTP request"]
        CreateContext --> HandleConnect["Handle CONNECT request"]
        HandleConnect --> Intercept{"Should intercept?"}
        Intercept -->|Yes| TLSHandshake["Perform TLS handshakes"]
        Intercept -->|No| DirectTunnel["Direct tunnel"]
        TLSHandshake --> TlsEstablishedEvent["Trigger TlsEstablishedServer"]
        TLSHandshake --> HandleHTTPSRequest["Handle HTTPS request"]
    end
    
    subgraph "Connection Termination"
        HandleRequest --> ClientClose["Client closes connection"]
        HandleHTTPSRequest --> ClientClose
        DirectTunnel --> ClientClose
        ClientClose --> ClientDisconnectedEvent["Trigger ClientDisconnected"]
        ClientDisconnectedEvent --> ServerDisconnectedEvent["Trigger ServerDisconnected"]
    end
```

Sources: [proxy/entry.go:15-39](), [proxy/entry.go:40-130]()

## Configuration Options

The proxy is configured through the `Options` struct, which provides settings for:

| Option | Description | Default |
|--------|-------------|---------|
| Addr | Listen address | ":8080" |
| StreamLargeBodies | Body size threshold for streaming mode | 5MB |
| SslInsecure | Skip certificate verification when connecting to upstream HTTPS servers | false |
| CaRootPath | Directory for storing CA certificates | "" |
| NewCaFunc | Function to create a custom CA | nil |
| Upstream | Upstream proxy URL | "" |

Sources: [proxy/proxy.go:16-24](), [proxy/proxy.go:41-49]()

## Authentication Support

The proxy supports basic authentication through the `SetAuthProxy` method, which accepts a function that validates credentials. This can be used to secure the proxy against unauthorized access.

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "Proxy entry"
    participant AuthHandler as "Auth Function"
    
    Client->>Proxy: HTTP Request with Proxy-Authorization
    Proxy->>AuthHandler: Validate credentials
    
    alt Authentication Succeeds
        AuthHandler->>Proxy: true
        Proxy->>Client: Process Request
    else Authentication Fails
        AuthHandler->>Proxy: false
        Proxy->>Client: 407 Proxy Authentication Required
    end
```

Sources: [proxy/proxy.go:133-135](), [proxy/entry.go:182-190](), [examples/proxy-auth/main.go:17-50]()

## Upstream Proxy Support

go-mitmproxy can be configured to use an upstream proxy for outgoing connections. This is useful in scenarios where the proxy needs to connect through another proxy to reach the internet.

Sources: [proxy/proxy.go:96-116]()

## Summary

The go-mitmproxy architecture is designed around a core proxy system that handles connections, an addon system for extending functionality, and specialized components for TLS interception. The flow of requests through the system involves multiple stages where addons can inspect and modify traffic, making it a powerful tool for HTTP/HTTPS traffic analysis and manipulation.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)
- [cmd/go-mitmproxy/config.go](cmd/go-mitmproxy/config.go)
- [cmd/go-mitmproxy/main.go](cmd/go-mitmproxy/main.go)
- [cmd/go-mitmproxy/utils.go](cmd/go-mitmproxy/utils.go)

</details>



This page guides you through installing, configuring, and starting to use go-mitmproxy. We'll cover the basic setup process and provide simple usage examples to help you quickly begin intercepting and analyzing HTTP/HTTPS traffic.

For details about extending the proxy functionality, see [Addon System](#3), and for web interface details, see [Web Interface](#4).

## Installation and Setup Process

### Installation

```mermaid
flowchart TD
    A["Install go-mitmproxy"] --> B["First Run"]
    B --> C["Certificate Setup"]
    C --> D["Configure Options"]
    D --> E["Start Using"]
```

Go-mitmproxy requires the Go toolchain to be installed on your system. To install go-mitmproxy:

```bash
go install github.com/lqqyt2423/go-mitmproxy/cmd/go-mitmproxy@latest
```

After installation, you can verify by running:

```bash
go-mitmproxy -version
```

Sources: [README.md:25-37](), [cmd/go-mitmproxy/main.go:71-76]()

### Certificate Setup

To intercept HTTPS traffic, go-mitmproxy needs to act as a Certificate Authority (CA). When you first run go-mitmproxy, it generates a CA certificate at `~/.mitmproxy/mitmproxy-ca-cert.pem`.

For HTTPS interception to work, this certificate must be trusted by your system or browser. The process varies by platform:

#### Windows
1. Double-click the certificate file
2. Select "Install Certificate"
3. Choose "Current User" for the store location
4. Select "Place all certificates in the following store" → "Trusted Root Certification Authorities"
5. Complete the wizard

#### macOS
1. Double-click the certificate file
2. Add it to your keychain
3. In Keychain Access, find the certificate, double-click it
4. Expand the "Trust" section
5. Set "When using this certificate" to "Always Trust"

#### Linux
The process varies by distribution. Generally:
```bash
sudo cp ~/.mitmproxy/mitmproxy-ca-cert.pem /usr/local/share/ca-certificates/mitmproxy.crt
sudo update-ca-certificates
```

For more detailed instructions, refer to the [mitmproxy documentation on certificates](https://docs.mitmproxy.org/stable/concepts-certificates/).

Sources: [README.md:38-41]()

## Core Architecture

### Basic Component Architecture

```mermaid
flowchart LR
    Client["Client Browser"] <--> Proxy["proxy.Proxy"]
    Proxy <--> Server["Target Server"]
    Proxy --> ClientConn["proxy.ClientConn"]
    Proxy --> ServerConn["proxy.ServerConn"]
    Proxy --> AddonSystem["Addon System"]
    AddonSystem --> WebAddon["web.WebAddon (:9081)"]
    AddonSystem --> LogAddon["proxy.LogAddon"]
    AddonSystem --> MapRemote["addon.MapRemote"]
    AddonSystem --> MapLocal["addon.MapLocal"]
    AddonSystem --> Dumper["addon.Dumper"]
```

The diagram above shows the basic components of go-mitmproxy:

- `proxy.Proxy`: The central component that handles all traffic
- `proxy.ClientConn`: Manages connections from clients
- `proxy.ServerConn`: Manages connections to target servers
- Addon System: Extends functionality through various modules:
  - `web.WebAddon`: Provides the web interface
  - `proxy.LogAddon`: Logs traffic information
  - `addon.MapRemote`: Redirects requests to different servers
  - `addon.MapLocal`: Serves local files instead of remote content
  - `addon.Dumper`: Saves traffic to a file

Sources: [cmd/go-mitmproxy/main.go:60-123](), [README.md:115-151]()

### Request/Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant Proxy
    participant Addons
    participant Server
    
    Client->>Proxy: HTTP/HTTPS Request
    Proxy->>Addons: ClientConnected
    alt HTTPS Connection
        Client->>Proxy: CONNECT Request
        Proxy->>Client: TLS Handshake
    end
    Proxy->>Addons: Requestheaders
    Proxy->>Addons: Request
    Addons-->>Proxy: Modified Request (optional)
    Proxy->>Server: Forward Request
    Proxy->>Addons: ServerConnected
    Server->>Proxy: HTTP Response
    Proxy->>Addons: Responseheaders
    Proxy->>Addons: Response
    Addons-->>Proxy: Modified Response (optional)
    Proxy->>Client: HTTP Response
```

This diagram shows how HTTP/HTTPS requests and responses flow through go-mitmproxy:

1. The client sends a request to the proxy
2. For HTTPS connections, a TLS handshake is performed
3. The request is processed through various addon hooks
4. The proxy forwards the (possibly modified) request to the server
5. The server responds
6. The response is processed through addon hooks
7. The proxy forwards the (possibly modified) response to the client

Sources: [README.md:115-151]()

## Configuration Options

Go-mitmproxy offers many configuration options that can be specified as command-line flags:

| Flag | Description | Default |
|------|-------------|---------|
| `-addr` | Proxy listen address | `:9080` |
| `-web_addr` | Web interface listen address | `:9081` |
| `-ssl_insecure` | Skip SSL verification for upstream servers | `false` |
| `-ignore_hosts` | Hosts to exclude from interception | |
| `-allow_hosts` | Only intercept specified hosts | |
| `-cert_path` | Custom path for certificate files | |
| `-debug` | Debug level (1-logs, 2-verbose) | `0` |
| `-upstream` | Upstream proxy to use | |
| `-map_remote` | Map remote config filename | |
| `-map_local` | Map local config filename | |
| `-proxyauth` | Enable proxy authentication | |
| `-f` | Read configuration from JSON file | |

For a complete list, run:

```bash
go-mitmproxy -h
```

### Configuration Files

Instead of specifying all options on the command line, you can use a JSON configuration file:

```bash
go-mitmproxy -f config.json
```

The configuration file should contain the same options as the command-line flags:

```json
{
  "Addr": ":9080",
  "WebAddr": ":9081",
  "SslInsecure": false,
  "IgnoreHosts": ["example.com"],
  "AllowHosts": [],
  "Debug": 1
}
```

Command-line options take precedence over configuration file options.

Sources: [README.md:43-81](), [cmd/go-mitmproxy/config.go:11-104]()

## Usage Examples

### Basic Proxy

To start the proxy with default settings:

```bash
go-mitmproxy
```

This will:
- Start the HTTP proxy on port 9080
- Start the web interface on port 9081
- Generate certificates in `~/.mitmproxy/` if they don't exist

### Changing Ports

To use different ports:

```bash
go-mitmproxy -addr :8080 -web_addr :8081
```

### Intercepting Specific Hosts

To only intercept traffic for specific domains:

```bash
go-mitmproxy -allow_hosts example.com -allow_hosts api.example.org
```

### Excluding Hosts from Interception

To exclude specific domains from interception:

```bash
go-mitmproxy -ignore_hosts example.com -ignore_hosts api.example.org
```

### Using an Upstream Proxy

To forward all traffic through another proxy:

```bash
go-mitmproxy -upstream http://upstream-proxy.example:3128
```

### Dumping Traffic to File

To save intercepted traffic to a file:

```bash
go-mitmproxy -dump traffic.log
```

### Authentication

To require proxy authentication:

```bash
go-mitmproxy -proxyauth "username:password"
```

Or multiple users:

```bash
go-mitmproxy -proxyauth "user1:pass1|user2:pass2"
```

Sources: [README.md:33-37](), [cmd/go-mitmproxy/main.go:94-97](), [cmd/go-mitmproxy/utils.go:11-63]()

## Using as a Library

Go-mitmproxy can also be imported as a Go package to create custom proxy applications:

```go
package main

import (
    "log"
    "github.com/lqqyt2423/go-mitmproxy/proxy"
)

func main() {
    opts := &proxy.Options{
        Addr:              ":9080",
        StreamLargeBodies: 1024 * 1024 * 5,
    }

    p, err := proxy.NewProxy(opts)
    if err != nil {
        log.Fatal(err)
    }

    log.Fatal(p.Start())
}
```

For more advanced usage, including custom addons, see [Addon System](#3).

Sources: [README.md:83-109]()

## Using the Web Interface

Go-mitmproxy provides a web interface for viewing and analyzing intercepted traffic. After starting the proxy, access the web interface at `http://localhost:9081/`.

The web interface allows you to:
- View detailed information about HTTP/HTTPS requests
- See formatted JSON responses
- View binary response bodies
- Filter traffic using advanced rules
- Set breakpoints for request interception

Sources: [README.md:154-164]()

## Client Configuration

To use go-mitmproxy, you need to configure your client (browser, application, etc.) to use the proxy:

### Browser Configuration

For browsers, set the HTTP proxy to the address where go-mitmproxy is running:

- **Firefox**: Settings → Network Settings → Manual proxy configuration
- **Chrome**: Settings → Advanced → System → Open your computer's proxy settings
- **Safari**: Preferences → Advanced → Proxies → Change Settings...

Set the HTTP Proxy to `localhost` and port `9080` (or whatever port you configured).

### Application Configuration

For applications, you'll need to configure them to use the proxy. This varies by application, but usually involves setting HTTP proxy settings to `localhost:9080`.

### Mobile Devices

For mobile devices, you can set the proxy in the Wi-Fi settings:

- **iOS**: Wi-Fi → (i) next to your network → Configure Proxy → Manual
- **Android**: Wi-Fi → Long-press your network → Modify network → Advanced options → Proxy → Manual

Set the proxy host to your computer's IP address and port to `9080`.

## Next Steps

After getting familiar with the basic functionality, you may want to explore:
- [Core Proxy System](#2) for detailed information about proxy internals
- [Addon System](#3) to learn how to extend functionality
- [Web Interface](#4) for advanced web UI features
- [Command Line Interface](#5) for more configuration options

Sources: [README.md:10-14]()

With this introduction, you should be able to install, configure, and start using go-mitmproxy for basic HTTP/HTTPS traffic inspection and modification.

---

# Page: Core Proxy System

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

# Page: Proxy Configuration

# Proxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/go-mitmproxy/config.go](cmd/go-mitmproxy/config.go)
- [cmd/go-mitmproxy/main.go](cmd/go-mitmproxy/main.go)
- [cmd/go-mitmproxy/utils.go](cmd/go-mitmproxy/utils.go)
- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)

</details>



This page describes the configuration options available in go-mitmproxy, explaining how to control the proxy's behavior including traffic interception, SSL/TLS handling, upstream proxying, and authentication settings. For information about how connections are handled after configuration, see [Connection Handling](#2.2).

## Configuration Overview

The go-mitmproxy configuration system manages several critical aspects of proxy behavior:

1. Network binding and listening
2. SSL/TLS certificate management
3. Traffic interception rules
4. Upstream proxy settings
5. Authentication requirements
6. Debugging and logging levels

Configuration can be provided through command-line arguments or a configuration file, with command-line arguments taking precedence.

```mermaid
flowchart TD
    A["Command Line Arguments"] --> C["Configuration Merger"]
    B["Configuration File"] --> C
    C --> D["Proxy Options"]
    D --> E["Proxy Instance"]
    E --> F["Addons & Behaviors"]
    
    subgraph "Proxy Behaviors"
        G["TLS Interception"]
        H["Host Filtering"]
        I["Authentication"]
        J["Upstream Proxying"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
```

**Diagram: Configuration Flow in go-mitmproxy**

Sources: [cmd/go-mitmproxy/config.go:89-104](), [cmd/go-mitmproxy/main.go:57-64]()

## Core Configuration Options

The core configuration options are defined in the `Options` struct in the proxy package:

```mermaid
classDiagram
    class Options {
        +Debug int
        +Addr string
        +StreamLargeBodies int64
        +SslInsecure bool
        +CaRootPath string
        +NewCaFunc() (cert.CA, error)
        +Upstream string
    }
```

**Diagram: Options Struct**

Sources: [proxy/proxy.go:16-24]()

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `Debug` | int | 0 | Debug level: 0 (none), 1 (debug logs), 2 (debug logs with caller info) |
| `Addr` | string | ":9080" | Network address the proxy listens on (format: "host:port") |
| `StreamLargeBodies` | int64 | 5MB | Threshold in bytes above which request/response bodies are streamed instead of buffered |
| `SslInsecure` | bool | false | When true, disables verification of upstream server SSL/TLS certificates |
| `CaRootPath` | string | "" | Path where certificate files are generated and stored |
| `NewCaFunc` | function | nil | Function to create a certificate authority (CA) |
| `Upstream` | string | "" | URL of an upstream proxy to forward traffic to |

Sources: [proxy/proxy.go:16-24](), [cmd/go-mitmproxy/main.go:57-64]()

## Command-Line Configuration

The proxy can be configured through various command-line flags when starting the application:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `-addr` | string | ":9080" | Proxy listening address |
| `-web_addr` | string | ":9081" | Web interface listening address |
| `-ssl_insecure` | bool | false | Disable verification of upstream SSL certificates |
| `-ignore_hosts` | []string | [] | List of hosts to not intercept (can be specified multiple times) |
| `-allow_hosts` | []string | [] | List of hosts to intercept (can be specified multiple times) |
| `-cert_path` | string | "" | Directory path for certificate storage |
| `-debug` | int | 0 | Debug level |
| `-dump` | string | "" | File to dump traffic to |
| `-dump_level` | int | 0 | Dump level: 0 (headers only), 1 (headers + body) |
| `-upstream` | string | "" | Upstream proxy URL |
| `-upstream_cert` | bool | true | Whether to connect to upstream server for certificate details |
| `-map_remote` | string | "" | Map remote configuration file |
| `-map_local` | string | "" | Map local configuration file |
| `-f` | string | "" | Read configuration from file |
| `-proxyauth` | string | "" | Enable proxy authentication |
| `-version` | bool | false | Show version and exit |

Example usage:

```
go-mitmproxy -addr :8080 -debug 1 -ssl_insecure -upstream http://upstream-proxy:3128
```

Sources: [cmd/go-mitmproxy/config.go:19-42](), [cmd/go-mitmproxy/main.go:57-64]()

## File-Based Configuration

For persistent setups, you can store configuration in a JSON file and load it with the `-f` flag. Any command-line arguments specified alongside the `-f` flag will override corresponding settings from the file.

Example configuration file:

```json
{
  "Addr": ":8080",
  "WebAddr": ":8081",
  "SslInsecure": true,
  "IgnoreHosts": ["example.com", "*.google.com"],
  "CertPath": "/path/to/certs",
  "Debug": 1,
  "Upstream": "http://upstream-proxy:3128"
}
```

Load the configuration with:

```
go-mitmproxy -f config.json
```

The configuration loading process merges file and command-line settings, with command-line options taking precedence:

```mermaid
flowchart TD
    A["loadConfigFromCli()"] --> B["Check for -f flag"]
    B -->|No file specified| C["Use CLI config"]
    B -->|File specified| D["loadConfigFromFile()"]
    D -->|Success| E["mergeConfigs(fileConfig, cliConfig)"]
    D -->|Error| C
    E --> F["Final Config"]
    C --> F
```

**Diagram: Configuration Loading Process**

Sources: [cmd/go-mitmproxy/config.go:11-104]()

## Traffic Interception Rules

You can control which hosts are intercepted using the following configuration options:

### Ignore Hosts

The `-ignore_hosts` flag allows you to specify hosts that should not be intercepted. This is implemented using the `SetShouldInterceptRule` method:

```go
p.SetShouldInterceptRule(func(req *http.Request) bool {
    return !helper.MatchHost(req.Host, config.IgnoreHosts)
})
```

### Allow Hosts

Alternatively, the `-allow_hosts` flag lets you specify a whitelist of hosts to intercept:

```go
p.SetShouldInterceptRule(func(req *http.Request) bool {
    return helper.MatchHost(req.Host, config.AllowHosts)
})
```

You can use wildcards in host patterns, such as `*.example.com`.

Sources: [cmd/go-mitmproxy/main.go:78-87](), [proxy/proxy.go:92-94]()

## Upstream Proxy Configuration

go-mitmproxy can forward traffic to another proxy instead of connecting directly to target servers:

### Static Upstream

Set a static upstream proxy using the `-upstream` flag with a URL:

```
go-mitmproxy -upstream http://proxy-server:3128
```

### Dynamic Upstream Selection

For more advanced scenarios, you can implement dynamic upstream selection by using the `SetUpstreamProxy` method:

```mermaid
flowchart TD
    A["HTTP Request"] --> B["Proxy.getUpstreamProxyUrl()"]
    B --> C{"Is upstreamProxy\nfunction set?"}
    C -->|Yes| D["Use custom function"]
    C -->|No| E{"Is Opts.Upstream\nset?"}
    E -->|Yes| F["Use static upstream"]
    E -->|No| G["Use environment proxy\n(HTTP_PROXY, etc.)"]
    D --> H["Upstream URL"]
    F --> H
    G --> H
    H --> I["Establish Connection\nto Upstream"]
```

**Diagram: Upstream Proxy Selection Process**

Sources: [proxy/proxy.go:96-131](), [cmd/go-mitmproxy/main.go:62-63]()

The proxy tries these sources for upstream configuration in order:
1. Custom function set via `SetUpstreamProxy()`
2. Static upstream URL from `Opts.Upstream`
3. System environment variables (HTTP_PROXY, HTTPS_PROXY)

## SSL/TLS Configuration

### Certificate Management

The `-cert_path` flag specifies where certificate files are stored. The proxy generates a CA certificate to sign dynamically created certificates for intercepted HTTPS connections.

### Certificate Verification

The `-ssl_insecure` flag controls whether the proxy verifies the SSL/TLS certificates of upstream servers:

```
go-mitmproxy -ssl_insecure
```

When set to true, this disables certificate verification, allowing connections to servers with invalid or self-signed certificates.

### Upstream Certificate Handling

The `-upstream_cert` flag (default: true) controls whether the proxy connects to the upstream server to fetch certificate details:

```go
if !config.UpstreamCert {
    p.AddAddon(proxy.NewUpstreamCertAddon(false))
    log.Infoln("UpstreamCert config false")
}
```

Setting this to false can be useful in testing environments or when you want to use locally generated certificates rather than mirroring the server's certificate properties.

Sources: [cmd/go-mitmproxy/main.go:89-92](), [proxy/proxy.go:84-90]()

## Authentication Configuration

go-mitmproxy supports HTTP proxy authentication using the standard `Proxy-Authorization` header. Configure it using the `-proxyauth` flag:

```
go-mitmproxy -proxyauth "username:password"
```

For multiple valid credentials, separate them with pipe characters:

```
go-mitmproxy -proxyauth "user1:pass1|user2:pass2"
```

Authentication is implemented through the `SetAuthProxy` method which takes a function that validates the credentials:

```mermaid
sequenceDiagram
    participant Client
    participant Proxy
    participant AuthHandler

    Client->>Proxy: HTTP Request
    Proxy->>AuthHandler: Check Proxy-Authorization
    
    alt Missing or Invalid Authentication
        AuthHandler->>Proxy: Return false, error
        Proxy->>Client: 407 Proxy Authentication Required
    else Valid Authentication
        AuthHandler->>Proxy: Return true, nil
        Proxy->>Client: Process Request Normally
    end
```

**Diagram: Authentication Flow**

Sources: [cmd/go-mitmproxy/main.go:94-98](), [cmd/go-mitmproxy/utils.go:11-63](), [examples/proxy-auth/main.go:1-71](), [proxy/proxy.go:133-135](), [proxy/helper.go:83-88]()

## Debugging and Logging Configuration

The `-debug` flag controls logging verbosity:

- `0`: Normal operation (info-level logs)
- `1`: Debug logs enabled
- `2`: Debug logs with caller information

This is directly mapped to the `Debug` field in the `Options` struct.

Sources: [cmd/go-mitmproxy/main.go:43-55](), [proxy/proxy.go:16-24]()

## Working with Large Bodies

The `StreamLargeBodies` option controls when request and response bodies should be buffered entirely in memory versus streamed. The default threshold is 5MB:

```go
if opts.StreamLargeBodies <= 0 {
    opts.StreamLargeBodies = 1024 * 1024 * 5 // default: 5mb
}
```

When a request or response body exceeds this size, the proxy switches to streaming mode, which conserves memory but may limit some modification capabilities in addons.

Sources: [proxy/proxy.go:41-44]()

## Complete Configuration Example

Here's an example that combines multiple configuration options:

```
go-mitmproxy -addr :8080 -debug 1 -ssl_insecure -ignore_hosts "*.google.com" -ignore_hosts "*.facebook.com" -upstream http://corporate-proxy:3128 -proxyauth "user:pass" -cert_path "/var/lib/mitmproxy/certs"
```

This configuration:
- Listens on port 8080
- Enables debug logging
- Disables SSL verification
- Doesn't intercept Google or Facebook domains
- Forwards all traffic through a corporate proxy
- Requires authentication
- Stores certificates in the specified directory

Sources: [cmd/go-mitmproxy/main.go:40-126](), [proxy/proxy.go:16-135]()

---

# Page: Connection Handling

# Connection Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxy/addon.go](proxy/addon.go)
- [proxy/attacker.go](proxy/attacker.go)
- [proxy/connection.go](proxy/connection.go)
- [proxy/connection_test.go](proxy/connection_test.go)
- [proxy/entry.go](proxy/entry.go)
- [proxy/proxy_test.go](proxy/proxy_test.go)
- [proxy/websocket.go](proxy/websocket.go)

</details>



## Purpose and Scope

This document explains how go-mitmproxy manages network connections between clients and servers. It covers the connection structure, lifecycle, and interception mechanisms for both HTTP and HTTPS traffic. For details about request and response processing, see [Request and Response Flow](#2.3).

## Connection Types and Structures

The proxy maintains three primary connection-related structures that form the foundation of its networking capabilities.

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
        +Id() uuid.UUID
    }
    
    ConnContext "1" --> "1" ClientConn : contains
    ConnContext "1" --> "0..1" ServerConn : contains
```

Sources: [proxy/connection.go:15-100]()

### ClientConn

The `ClientConn` structure represents a connection from a client (e.g., browser) to the proxy. Key attributes include:

- `Id`: Unique identifier for the connection
- `Conn`: Underlying network connection
- `Tls`: Indicates whether the connection uses TLS
- `NegotiatedProtocol`: Protocol negotiated during TLS handshake (e.g., "h2" for HTTP/2)
- `UpstreamCert`: Controls whether the proxy connects to the upstream server to verify certificate details

Sources: [proxy/connection.go:15-31]()

### ServerConn

The `ServerConn` structure represents a connection from the proxy to a target server:

- `Id`: Unique identifier for the connection
- `Address`: Target server address
- `Conn`: Underlying network connection
- `tlsConn`: TLS connection when applicable
- `tlsState`: TLS connection state for secure connections

Sources: [proxy/connection.go:42-72]()

### ConnContext

The `ConnContext` structure binds client and server connections, providing the context needed to manage the full connection lifecycle:

- `ClientConn`: Reference to the client connection
- `ServerConn`: Reference to the server connection (may be nil initially)
- `Intercept`: Flag indicating whether HTTPS traffic should be intercepted
- `FlowCount`: Tracks the number of HTTP requests made on this connection
- `dialFn`: Function to establish a server connection when needed

Sources: [proxy/connection.go:78-99]()

## Connection Wrappers

The proxy implements several wrapper types that extend the functionality of standard Go network components:

```mermaid
classDiagram
    class wrapListener {
        +net.Listener Listener
        -proxy *Proxy
        +Accept() (net.Conn, error)
    }
    
    class wrapClientConn {
        +net.Conn Conn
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
        +net.Conn Conn
        -proxy *Proxy
        -connCtx *ConnContext
        -closeMu sync.Mutex
        -closed bool
        -closeErr error
        +Close() error
    }
    
    wrapListener ..> wrapClientConn : creates
    wrapClientConn --> ConnContext : references
    wrapServerConn --> ConnContext : references
```

Sources: [proxy/entry.go:15-130]()

These wrappers provide vital functionality:

1. `wrapListener`: Intercepts new client connections and creates the necessary connection context
2. `wrapClientConn`: Enhances client connections with buffered reading and proper closing semantics
3. `wrapServerConn`: Adds proper closing behavior and event notifications for server connections

## Connection Lifecycle

The connection lifecycle involves several phases as traffic flows through the proxy:

```mermaid
sequenceDiagram
    participant Client
    participant wrapListener as wrapListener
    participant entry as Entry
    participant attacker as Attacker
    participant ClientConn
    participant ServerConn
    participant Server
    
    Client->>wrapListener: Connect
    wrapListener->>wrapListener: Create wrapClientConn
    wrapListener->>wrapListener: Create ConnContext
    wrapListener->>ClientConn: Trigger ClientConnected events
    wrapListener-->>entry: Pass connection
    
    alt HTTP Request
        Client->>entry: Send HTTP Request
        entry->>entry: Process HTTP headers
        
        alt New server connection needed
            entry->>ServerConn: Establish connection
            ServerConn->>Server: Connect
            ServerConn->>ServerConn: Trigger ServerConnected events
        end
        
        entry->>Server: Forward request
        Server->>entry: Send response
        entry->>Client: Forward response
        
    else HTTPS CONNECT Request
        Client->>entry: Send CONNECT Request
        
        alt Should intercept?
            entry->>Client: Establish tunnel (200 Connection Established)
            entry->>attacker: Handle TLS interception
            attacker->>Client: TLS handshake as server
            attacker->>Server: TLS handshake as client
            attacker->>attacker: Trigger TlsEstablishedServer events
            Client->>attacker: Send HTTPS Request
            attacker->>Server: Forward request
            Server->>attacker: Send response
            attacker->>Client: Forward response
            
        else Direct tunnel
            entry->>Client: Establish tunnel (200 Connection Established)
            entry->>Server: Connect directly
            note over Client, Server: Direct encrypted traffic
        end
    end
    
    alt Client closes connection
        Client->>ClientConn: Close connection
        ClientConn->>ClientConn: Trigger ClientDisconnected events
        ClientConn->>ServerConn: Close server connection
        ServerConn->>ServerConn: Trigger ServerDisconnected events
    else Server closes connection
        Server->>ServerConn: Close connection
        ServerConn->>ServerConn: Trigger ServerDisconnected events
        ServerConn->>ClientConn: Close client connection if needed
        ClientConn->>ClientConn: Trigger ClientDisconnected events
    end
```

Sources: [proxy/entry.go:15-130](), [proxy/attacker.go:94-253]()

## HTTP Connection Handling

When handling standard HTTP traffic, the proxy acts as an HTTP server to the client and an HTTP client to the server:

1. The client connects to the proxy and sends an HTTP request
2. The proxy receives this request through its `entry` component
3. If needed, the proxy establishes a connection to the target server
4. The `attacker` component forwards the request to the server
5. The response is received and sent back to the client
6. Various addon hooks are triggered during this process

Sources: [proxy/entry.go:175-214](), [proxy/attacker.go:411-605]()

## HTTPS Connection Handling

HTTPS handling is more complex due to the need for TLS interception:

### CONNECT Method

The HTTPS flow begins with the client sending a CONNECT request:

```
CONNECT example.com:443 HTTP/1.1
Host: example.com:443
```

The proxy responds with:

```
HTTP/1.1 200 Connection Established
```

After this, the client expects to communicate directly with the server using TLS.

Sources: [proxy/entry.go:216-249]()

### TLS Interception Approaches

The proxy supports two approaches to TLS interception:

1. **Direct Transfer (No Interception)**: When interception is disabled, the proxy simply forwards bytes between client and server without inspecting content.

2. **TLS Interception**: Two strategies are used:
   - **First-Dial Attack**: Connects to the server first to get certificate details, then performs TLS handshake with the client
   - **Lazy Attack**: Performs TLS handshake with the client first, then connects to the server when needed

Sources: [proxy/entry.go:250-378]()

### TLS Handshake Process

When intercepting TLS traffic, the full process involves:

```mermaid
sequenceDiagram
    participant Client
    participant Proxy
    participant CA as Certificate Authority
    participant Server
    
    Client->>Proxy: CONNECT request
    Proxy->>Client: 200 Connection Established
    
    alt UpstreamCert=true (First-Dial)
        Proxy->>Server: Establish TCP connection
        Proxy->>Client: Wait for ClientHello
        Client->>Proxy: TLS ClientHello
        Proxy->>Server: Forward ClientHello parameters
        Proxy->>Server: Complete TLS handshake
        Proxy->>CA: Request certificate for domain
        CA->>Proxy: Generate certificate
        Proxy->>Client: Complete TLS handshake with generated cert
        
    else UpstreamCert=false (Lazy)
        Client->>Proxy: TLS ClientHello
        Proxy->>CA: Request certificate for domain
        CA->>Proxy: Generate certificate
        Proxy->>Client: Complete TLS handshake with generated cert
        Proxy->>Server: Connect when first HTTP request arrives
    end
    
    Note right of Proxy: TLS connections established on both sides
    Client->>Proxy: HTTPS Request
    Proxy->>Server: Forward Request
    Server->>Proxy: Response
    Proxy->>Client: Forward Response
```

Sources: [proxy/attacker.go:200-376]()

## Connection Events for Addons

The proxy triggers several connection-related events that addons can handle:

| Event | Trigger Point | Purpose |
|-------|---------------|---------|
| `ClientConnected` | New client connects | Initialize client-specific state |
| `ClientDisconnected` | Client connection closes | Clean up client-specific resources |
| `ServerConnected` | Proxy connects to server | Initialize server-specific state |
| `ServerDisconnected` | Server connection closes | Clean up server-specific resources |
| `TlsEstablishedServer` | TLS handshake completed with server | Access TLS details |

These events allow addons to monitor and modify the connection behavior at various stages.

Sources: [proxy/addon.go:11-47](), [proxy/entry.go:84-127]()

## Connection Closure Handling

The proxy carefully manages connection closure:

1. When a client closes its connection, `wrapClientConn.Close()` is called, which:
   - Marks the connection as closed
   - Triggers `ClientDisconnected` events
   - Closes the associated server connection if it exists

2. When a server closes its connection, `wrapServerConn.Close()` is called, which:
   - Marks the connection as closed
   - Triggers `ServerDisconnected` events
   - May close the client connection depending on the circumstances

The connection lifecycle is managed to avoid resource leaks and provide proper event notifications.

Sources: [proxy/entry.go:69-127]()

## Keep-Alive Connections

The proxy supports both keep-alive and non-keep-alive connections:

- For keep-alive connections, multiple HTTP requests can be processed over the same TCP connection
- The proxy respects the `Connection: close` header in both client requests and server responses
- When the server indicates connection closure, the proxy properly propagates this to the client

This behavior ensures compatibility with various HTTP clients and servers.

Sources: [proxy/attacker.go:557-559](), [proxy/entry.go:120-127]()

---

# Page: Request and Response Flow

# Request and Response Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addon/decoder.go](addon/decoder.go)
- [addon/dumper.go](addon/dumper.go)
- [examples/change-html/main.go](examples/change-html/main.go)
- [examples/http-add-header/main.go](examples/http-add-header/main.go)
- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)

</details>



This document details how HTTP requests and responses flow through the go-mitmproxy system, from the initial client connection to the final response delivery. It explains the core processing path, interception mechanisms, and how requests and responses can be modified at various stages.

For information about connection handling and establishment, see [Connection Handling](#2.2). For certificate management in HTTPS connections, see [Certificate Management](#2.4).

## Overview

go-mitmproxy processes HTTP traffic by intercepting requests from clients, potentially modifying them through its addon system, forwarding them to target servers, receiving responses, potentially modifying those responses, and finally delivering them back to the clients.

```mermaid
flowchart TD
    subgraph "Client Side"
        Client["Client Browser/App"]
        ClientConn["ClientConn"]
    end
    
    subgraph "go-mitmproxy Core"
        Flow["Flow Object"]
        Addons["Addon System"]
    end
    
    subgraph "Server Side"
        ServerConn["ServerConn"]
        Server["Target Server"]
    end
    
    Client -- "1. Send HTTP(S) Request" --> ClientConn
    ClientConn -- "2. Create Flow" --> Flow
    Flow -- "3. Process with Addons" --> Addons
    Addons -- "4. Possibly Modified Flow" --> Flow
    Flow -- "5. Forward Request" --> ServerConn
    ServerConn -- "6. Send Request" --> Server
    Server -- "7. Send Response" --> ServerConn
    ServerConn -- "8. Update Flow" --> Flow
    Flow -- "9. Process with Addons" --> Addons
    Addons -- "10. Possibly Modified Flow" --> Flow
    Flow -- "11. Send Response" --> ClientConn
    ClientConn -- "12. Deliver Response" --> Client
```

Sources: [proxy/proxy.go](), [proxy/helper.go]()

## Core Components

The request and response flow in go-mitmproxy involves several key components:

| Component | Description |
|-----------|-------------|
| `Proxy` | The main proxy engine that orchestrates the entire process |
| `ClientConn` | Manages the connection with the client |
| `ServerConn` | Manages the connection with the target server |
| `ConnContext` | Contains both client and server connection information |
| `Flow` | Represents a complete HTTP transaction (request and response) |
| `Addon` | Interface for plugins that can interact with and modify flows |

Sources: [proxy/proxy.go:26-36]()

## Flow Lifecycle

A `Flow` object represents an HTTP transaction from beginning to end. It contains both the request and response data and serves as the primary unit of processing in go-mitmproxy.

```mermaid
stateDiagram-v2
    [*] --> "New Flow Created"
    "New Flow Created" --> "Request Headers Received"
    "Request Headers Received" --> "Request Body Received"
    "Request Body Received" --> "Request Processed by Addons"
    "Request Processed by Addons" --> "Request Sent to Server"
    "Request Sent to Server" --> "Response Headers Received"
    "Response Headers Received" --> "Response Body Received"
    "Response Body Received" --> "Response Processed by Addons"
    "Response Processed by Addons" --> "Response Sent to Client"
    "Response Sent to Client" --> "Flow Completed"
    "Flow Completed" --> [*]
```

Sources: [proxy/proxy.go](), [addon/dumper.go:37-42]()

## HTTP Request Flow

### 1. Client Request Interception

When a client sends an HTTP request to go-mitmproxy, the proxy intercepts it through its entry point. This creates a `ClientConn` object to manage the connection with the client.

### 2. Flow Creation

For each request, a new `Flow` object is created that will track the entire request-response lifecycle. This object contains the `ConnContext` with client connection information.

### 3. Request Processing with Addons

The request flows through several addon hook points:

1. `ClientConnected` - Called when a client connection is established
2. `Requestheaders` - Called when request headers are received
3. `Request` - Called when the complete request is received

At each of these points, addons can examine or modify the request data.

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "go-mitmproxy"
    participant Addons
    participant Server
    
    Client->>Proxy: HTTP Request
    Proxy->>Addons: ClientConnected
    Proxy->>Addons: Requestheaders
    Proxy->>Addons: Request
    
    alt Request modified by addon
        Addons->>Proxy: Modified request
    end
```

Sources: [addon/dumper.go:37-42](), [examples/http-add-header/main.go](), [examples/change-html/main.go]()

### 4. Server Connection

After processing the request, the proxy establishes a connection with the target server (or an upstream proxy if configured). This creates a `ServerConn` object and triggers the `ServerConnected` addon hook.

The proxy determines whether to use an upstream proxy through the following logic:

1. Check if a custom upstream function is set via `SetUpstreamProxy`
2. Check if an upstream proxy URL is provided in the options
3. Fall back to environment proxy settings (HTTP_PROXY, HTTPS_PROXY)

Sources: [proxy/proxy.go:96-116](), [proxy/proxy.go:118-131]()

### 5. Request Forwarding

The proxy forwards the (potentially modified) request to the target server.

## HTTP Response Flow

### 1. Response Reception

When the target server sends a response, the proxy intercepts it through the `ServerConn`.

### 2. Response Processing with Addons

The response flows through several addon hook points:

1. `Responseheaders` - Called when response headers are received
2. `Response` - Called when the complete response is received

At each of these points, addons can examine or modify the response data.

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "go-mitmproxy"
    participant Addons
    participant Server
    
    Server->>Proxy: HTTP Response
    Proxy->>Addons: Responseheaders
    Proxy->>Addons: Response
    
    alt Response modified by addon
        Addons->>Proxy: Modified response
    end
    
    Proxy->>Client: Deliver Response
```

Sources: [examples/http-add-header/main.go:16-19](), [examples/change-html/main.go:18-28]()

### 3. Response Delivery

The proxy forwards the (potentially modified) response back to the client and completes the flow. When the flow is complete, any deferred operations (such as logging) are triggered.

## HTTPS Flow

HTTPS connections require additional steps for interception:

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "go-mitmproxy"
    participant Server
    
    Client->>Proxy: CONNECT Request
    
    alt Should Intercept
        Proxy->>Client: 200 Connection Established
        Client->>Proxy: TLS ClientHello
        Proxy->>Client: TLS ServerHello (with proxy's certificate)
        Client->>Proxy: TLS Handshake Completion
        
        Proxy->>Server: New TLS Connection
        Proxy->>Server: TLS Handshake
        
        Note over Proxy: TlsEstablishedServer hook
        
        Client->>Proxy: HTTPS Request
        Proxy->>Server: HTTPS Request
        Server->>Proxy: HTTPS Response
        Proxy->>Client: HTTPS Response
    else Direct Tunnel
        Proxy->>Client: 200 Connection Established
        
        Note over Proxy,Server: Direct encrypted tunnel
        
        Client->>Server: End-to-end encrypted traffic
    end
```

The decision to intercept HTTPS traffic is determined by the `shouldIntercept` function, which can be customized using the `SetShouldInterceptRule` method.

Sources: [proxy/proxy.go:92-94]()

## Streaming Mode for Large Bodies

When request or response bodies exceed a configured size threshold (`StreamLargeBodies`), go-mitmproxy switches to streaming mode to avoid holding large amounts of data in memory.

In streaming mode:
- The `Stream` flag in the `Flow` object is set to `true`
- Instead of buffering the entire body, data is streamed through the addons
- Addons can still modify the stream using `StreamRequestModifier` and `StreamResponseModifier` methods

Sources: [proxy/proxy.go:16-19](), [proxy/proxy.go:41-44]()

## Authentication

go-mitmproxy also supports proxy authentication, which can be configured using the `SetAuthProxy` method. This inserts an authentication check before the request flow begins.

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "go-mitmproxy"
    participant Auth as "Authentication Handler"
    participant Server
    
    Client->>Proxy: HTTP Request
    Proxy->>Auth: Check Authentication
    
    alt Authentication Fails
        Auth->>Proxy: Unauthorized
        Proxy->>Client: 407 Proxy Authentication Required
    else Authentication Succeeds
        Auth->>Proxy: Authorized
        Note over Proxy: Continue normal request flow
    end
```

Sources: [proxy/proxy.go:133-135](), [examples/proxy-auth/main.go:18-28](), [proxy/helper.go:83-88]()

## Example: Modifying Responses

Here's an example showing how the response flow can be modified by an addon:

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "go-mitmproxy"
    participant ChangeHtml as "ChangeHtml Addon"
    participant Server
    
    Client->>Proxy: Request HTML page
    Proxy->>Server: Forward request
    Server->>Proxy: HTML Response
    
    Proxy->>ChangeHtml: Response hook
    ChangeHtml->>ChangeHtml: Check Content-Type
    
    alt Content-Type contains "text/html"
        ChangeHtml->>ChangeHtml: ReplaceToDecodedBody()
        ChangeHtml->>ChangeHtml: Modify title with regex
        ChangeHtml->>ChangeHtml: Update Content-Length
    end
    
    ChangeHtml->>Proxy: Return modified response
    Proxy->>Client: Deliver modified HTML
```

Sources: [examples/change-html/main.go:18-28](), [addon/decoder.go:11-13]()

## Connection Termination

When connections are closed, the appropriate disconnection hooks are triggered:

1. `ClientDisconnected` - Called when the client connection is closed
2. `ServerDisconnected` - Called when the server connection is closed

These hooks allow addons to perform cleanup or logging operations.

Sources: [proxy/helper.go:40-81]()

---

# Page: Certificate Management

# Certificate Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cert/ca.go](cert/ca.go)
- [cert/self_sign_ca.go](cert/self_sign_ca.go)
- [cert/self_sign_ca_test.go](cert/self_sign_ca_test.go)
- [cmd/dummycert/main.go](cmd/dummycert/main.go)
- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)

</details>



## Purpose and Scope

This document details how go-mitmproxy manages SSL/TLS certificates to intercept and inspect encrypted HTTPS traffic. Certificate management is a critical component of any man-in-the-middle proxy, as it enables the proxy to decrypt and inspect encrypted traffic between clients and servers. This page focuses on the generation, storage, and usage of certificates for HTTPS interception.

For information about how connection handling works with these certificates, see [Connection Handling](#2.2).

## Certificate Authority Architecture

The certificate management system in go-mitmproxy is built around a Certificate Authority (CA) interface that allows for different implementations. The primary implementation is a self-signed CA that can generate certificates on demand for any domain.

```mermaid
classDiagram
    class CA {
        <<interface>>
        +GetRootCA() *x509.Certificate
        +GetCert(commonName string) (*tls.Certificate, error)
    }
    
    class SelfSignCA {
        -rsa.PrivateKey privateKey
        -x509.Certificate RootCert
        -string StorePath
        -lru.Cache cache
        -singleflight.Group group
        -sync.Mutex cacheMu
        +GetRootCA() *x509.Certificate
        +GetCert(commonName string) (*tls.Certificate, error)
        +DummyCert(commonName string) (*tls.Certificate, error)
        -load() error
        -create() error
        -save() error
        -saveCert() error
    }
    
    class Proxy {
        +Options *Options
        -attacker *attacker
        +GetCertificate() x509.Certificate
        +GetCertificateByCN(commonName string) (*tls.Certificate, error)
    }
    
    CA <|-- SelfSignCA : implements
    Proxy --> CA : uses
    
```

Sources: [cert/ca.go:8-11](), [cert/self_sign_ca.go:33-42](), [proxy/proxy.go:26-36]()

The certificate management system consists of:

1. **CA Interface**: Defines the methods required to get the root CA certificate and generate certificates for specific domains.
2. **SelfSignCA Implementation**: Provides a concrete implementation that generates and manages self-signed certificates.
3. **Proxy Integration**: Uses the CA to obtain certificates for intercepted HTTPS connections.

## Root CA Generation and Storage

When go-mitmproxy starts, it either loads an existing CA certificate or generates a new one if none exists.

```mermaid
flowchart TD
    A["Start Proxy"] --> B{"CA Exists?"}
    B -->|"Yes"| C["Load Existing CA"]
    B -->|"No"| D["Generate New CA"]
    D --> E["Save CA Files"]
    C --> F["Use CA for HTTPS Interception"]
    E --> F
```

Sources: [cert/self_sign_ca.go:101-128](), [cert/self_sign_ca.go:180-236](), [cert/self_sign_ca.go:238-251]()

The self-signed CA is created with the following process:

1. The path for storing CA files is determined (defaults to `~/.mitmproxy/`).
2. The system checks if CA files already exist at this location.
3. If files exist, the CA is loaded from disk.
4. If no files exist, a new CA is generated with a 2048-bit RSA key and appropriate X.509 extensions.
5. The new CA is saved to disk as both a combined key+cert file and a separate cert-only file.

The CA files are stored in the following formats:
- `mitmproxy-ca.pem`: Contains both the private key and certificate
- `mitmproxy-ca-cert.pem`: Contains only the certificate (PEM format)
- `mitmproxy-ca-cert.cer`: Contains only the certificate (DER format)

Sources: [cert/self_sign_ca.go:167-178](), [cert/self_sign_ca.go:270-300]()

## Per-Domain Certificate Generation

For each HTTPS connection, go-mitmproxy generates a domain-specific certificate signed by its root CA.

```mermaid
sequenceDiagram
    participant Client as "Client Browser"
    participant Proxy as "go-mitmproxy"
    participant Server as "Target Server"
    participant CA as "SelfSignCA"
    participant Cache as "Certificate Cache"
    
    Client->>Proxy: HTTPS Request to example.com
    Proxy->>CA: GetCert("example.com")
    CA->>Cache: Check cache for "example.com"
    
    alt Certificate in cache
        Cache->>CA: Return cached certificate
    else Certificate not in cache
        CA->>CA: DummyCert("example.com")
        CA->>Cache: Add to cache
    end
    
    CA->>Proxy: Return TLS certificate
    Proxy->>Client: TLS handshake with client cert
    Proxy->>Server: TLS handshake with real server
    Client->>Proxy: Encrypted request
    Proxy->>Server: Re-encrypted request
    Server->>Proxy: Encrypted response
    Proxy->>Client: Re-encrypted response
```

Sources: [cert/self_sign_ca.go:306-330](), [cert/self_sign_ca.go:333-365]()

The per-domain certificate generation includes:

1. **Certificate Caching**: Certificates are cached to avoid regenerating them for repeated connections to the same domain.
2. **Concurrent Access Management**: The `singleflight.Group` ensures that only one certificate generation happens at a time for a given domain, even with concurrent requests.
3. **DNS/IP Handling**: The system intelligently handles both DNS names and IP addresses in certificate generation.
4. **X.509 Extensions**: Generated certificates include appropriate extended key usages for server and client authentication.

## Certificate Properties

The root CA and per-domain certificates are configured with specific properties to ensure proper functionality:

| Property | Root CA | Domain Certificate |
|----------|---------|-------------------|
| Validity | 3 years | 1 year |
| Key Type | RSA 2048-bit | Same as Root CA (shared) |
| Subject Organization | "mitmproxy" | "mitmproxy" |
| Subject Common Name | "mitmproxy" | Domain name |
| Is CA | Yes | No |
| Key Usage | Certificate Sign, CRL Sign | - |
| Extended Key Usage | Server Auth, Client Auth, etc. | Server Auth, Client Auth |
| Certificate Extensions | - | DNS Names or IP Addresses |

Sources: [cert/self_sign_ca.go:44-84](), [cert/self_sign_ca.go:333-365]()

## Proxy Integration

The proxy accesses certificate management functions through two main methods:

```mermaid
flowchart TD
    subgraph "Proxy Interface"
        A["GetCertificate()"] --> B["Returns root CA certificate"]
        C["GetCertificateByCN(commonName)"] --> D["Returns certificate for specific domain"]
    end
    
    subgraph "Internal Components"
        E["attacker.ca.GetRootCA()"]
        F["attacker.ca.GetCert(commonName)"]
    end
    
    A --> E
    C --> F
```

Sources: [proxy/proxy.go:84-90]()

The proxy exposes two key certificate-related methods:

1. `GetCertificate()`: Returns the root CA certificate that clients need to install to trust the proxy.
2. `GetCertificateByCN(commonName)`: Retrieves or generates a certificate for a specific domain name.

These methods are used internally during TLS interception to present appropriate certificates to clients.

## Certificate Configuration

Certificate management can be configured through the `Options` struct when creating a new proxy:

```go
type Options struct {
    // ... other options
    SslInsecure bool       // Whether to skip certificate verification when connecting to upstream servers
    CaRootPath  string     // Path where CA certificates are stored (default: ~/.mitmproxy)
    NewCaFunc   func() (cert.CA, error) // Custom function to create the CA
    // ... other options
}
```

Sources: [proxy/proxy.go:16-24]()

These configuration options provide flexibility for:
- Specifying a custom path for certificate storage
- Providing a custom CA implementation
- Controlling SSL verification behavior

## Summary

Certificate management in go-mitmproxy is a comprehensive system for dynamically generating and managing certificates to enable HTTPS interception. Key features include:

1. A flexible CA interface allowing different implementations
2. Automatic generation of a self-signed root CA
3. On-demand generation of domain-specific certificates
4. Efficient certificate caching
5. Proper certificate storage and retrieval

This certificate management system balances performance (through caching and concurrent request handling) with security (through appropriate certificate properties and storage) to provide a robust foundation for HTTPS traffic inspection.

---

# Page: Addon System

# Addon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addon/decoder.go](addon/decoder.go)
- [addon/dumper.go](addon/dumper.go)
- [addon/maplocal.go](addon/maplocal.go)
- [addon/mapremote.go](addon/mapremote.go)
- [addon/mapremote_test.go](addon/mapremote_test.go)
- [examples/change-html/main.go](examples/change-html/main.go)
- [examples/http-add-header/main.go](examples/http-add-header/main.go)
- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)

</details>



The Addon System is a core extension mechanism of go-mitmproxy that allows you to customize, modify, and extract information from HTTP(S) traffic. This page documents the design and implementation of the addon system, how to use built-in addons, and how to create your own custom addons.

For information about the Core Proxy System that runs the addons, see [Core Proxy System](#2).

## Overview of the Addon System

The addon system provides a series of hook points into the HTTP request/response processing flow. Each addon can implement any number of these hooks to perform custom actions at specific stages of processing.

```mermaid
graph TD
    subgraph "Proxy Core"
        ProxyInstance["Proxy Instance"]
        AddonManager["Addon Management"]
        FlowProcessing["Flow Processing"]
    end
    
    subgraph "Addon System"
        AddonInterface["Addon Interface"]
        BaseAddon["BaseAddon"]
        
        subgraph "Built-in Addons"
            Dumper["Dumper"]
            MapRemote["MapRemote"]
            MapLocal["MapLocal"]
            Decoder["Decoder"]
        end
        
        subgraph "Custom Addons"
            CustomAddon1["Custom Addon"]
            CustomAddon2["Custom Addon"]
        end
    end
    
    ProxyInstance --> AddonManager
    AddonManager --> AddonInterface
    FlowProcessing --> AddonInterface
    
    AddonInterface --> BaseAddon
    BaseAddon --> Dumper
    BaseAddon --> MapRemote
    BaseAddon --> MapLocal
    BaseAddon --> Decoder
    BaseAddon --> CustomAddon1
    BaseAddon --> CustomAddon2
```

Sources: [proxy/proxy.go:29-29](), [proxy/proxy.go:63-65]()

## Addon Registration and Execution

Addons are registered with the proxy instance through the `AddAddon` method, and they are executed in the order they were added. This order is important to consider when designing complex addon chains where one addon might depend on the modifications made by another.

```mermaid
sequenceDiagram
    participant Main as "Main Application"
    participant Proxy as "Proxy Instance"
    participant Addon1 as "First Addon"
    participant Addon2 as "Second Addon"
    participant Flow as "HTTP Flow"
    
    Main->>Proxy: NewProxy(opts)
    Main->>Proxy: AddAddon(addon1)
    Main->>Proxy: AddAddon(addon2)
    Main->>Proxy: Start()
    
    Note over Proxy,Flow: HTTP Request Received
    
    Proxy->>Flow: Create Flow Object
    Proxy->>Addon1: Requestheaders(flow)
    Addon1->>Flow: Modify request headers (optional)
    Proxy->>Addon2: Requestheaders(flow)
    Addon2->>Flow: Modify request headers (optional)
    
    Proxy->>Addon1: Request(flow)
    Addon1->>Flow: Modify request body (optional)
    Proxy->>Addon2: Request(flow)
    Addon2->>Flow: Modify request body (optional)
    
    Note over Proxy,Flow: HTTP Response Received
    
    Proxy->>Addon1: Responseheaders(flow)
    Addon1->>Flow: Modify response headers (optional)
    Proxy->>Addon2: Responseheaders(flow)
    Addon2->>Flow: Modify response headers (optional)
    
    Proxy->>Addon1: Response(flow)
    Addon1->>Flow: Modify response body (optional)
    Proxy->>Addon2: Response(flow)
    Addon2->>Flow: Modify response body (optional)
```

Sources: [proxy/proxy.go:63-65]()

## The Addon Interface

The Addon interface defines all the hook points at which your code can interact with HTTP traffic. Each method is called at a specific point in the request/response lifecycle.

Here are the primary methods of the Addon interface:

| Method | Description | Called When |
|--------|-------------|-------------|
| `ClientConnected(clientConn *ClientConn)` | New client connection | Client establishes connection to proxy |
| `ClientDisconnected(clientConn *ClientConn)` | Client connection closed | Client closes connection |
| `ServerConnected(connCtx *ConnContext)` | New server connection | Proxy connects to target server |
| `ServerDisconnected(connCtx *ConnContext)` | Server connection closed | Connection to server is closed |
| `TlsEstablishedServer(connCtx *ConnContext)` | TLS handshake completed | After TLS handshake with server |
| `Requestheaders(flow *Flow)` | Request headers available | Before sending request to server |
| `Request(flow *Flow)` | Full request available | After request headers and body available |
| `Responseheaders(flow *Flow)` | Response headers available | After receiving headers from server |
| `Response(flow *Flow)` | Full response available | After complete response received |
| `StreamRequestModifier(flow *Flow, r io.Reader) io.Reader` | For streaming requests | For large request bodies |
| `StreamResponseModifier(flow *Flow, r io.Reader) io.Reader` | For streaming responses | For large response bodies |

Sources: [proxy/proxy.go:29-65](), [addon/dumper.go:16-42](), [addon/mapremote.go:82-102](), [addon/maplocal.go:94-113](), [addon/decoder.go:7-13]()

## BaseAddon

The `BaseAddon` struct provides empty implementations of all Addon interface methods, allowing custom addons to selectively override only the methods they need.

```mermaid
classDiagram
    class Addon {
        <<interface>>
        +ClientConnected(*ClientConn)
        +ClientDisconnected(*ClientConn)
        +ServerConnected(*ConnContext)
        +ServerDisconnected(*ConnContext)
        +TlsEstablishedServer(*ConnContext)
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Responseheaders(*Flow)
        +Response(*Flow)
        +StreamRequestModifier(*Flow, io.Reader) io.Reader
        +StreamResponseModifier(*Flow, io.Reader) io.Reader
    }
    
    class BaseAddon {
        +ClientConnected(*ClientConn)
        +ClientDisconnected(*ClientConn)
        +ServerConnected(*ConnContext)
        +ServerDisconnected(*ConnContext)
        +TlsEstablishedServer(*ConnContext)
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Responseheaders(*Flow)
        +Response(*Flow)
        +StreamRequestModifier(*Flow, io.Reader) io.Reader
        +StreamResponseModifier(*Flow, io.Reader) io.Reader
    }
    
    class CustomAddon {
        +BaseAddon
        +Response(*Flow)
    }
    
    Addon <|.. BaseAddon: implements
    BaseAddon <|-- CustomAddon: extends
```

Sources: [addon/dumper.go:16-16](), [addon/mapremote.go:82-82](), [addon/maplocal.go:94-94](), [addon/decoder.go:7-7](), [examples/change-html/main.go:14-14](), [examples/http-add-header/main.go:11-11]()

## Built-in Addons

go-mitmproxy provides several built-in addons that offer common functionality for HTTP traffic manipulation and analysis.

### Dumper

The `Dumper` addon logs HTTP requests and responses to a specified output writer (file or stdout). It's useful for debugging and analyzing traffic.

```mermaid
flowchart TD
    A["Dumper Addon"]
    B["Request Flow"]
    C["Requestheaders Called"]
    D["Store Flow Reference"]
    E["Wait for Flow Completion"]
    F["Dump Request and Response"]
    G["Output to Writer"]
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Configuration options:
- `out`: The output writer (file handle or stdout)
- `level`: Logging detail level (0 for headers only, 1 for headers + body)

Sources: [addon/dumper.go:16-101]()

### MapRemote

The `MapRemote` addon redirects requests from one URL to another. This can be used for testing against different environments, redirecting API calls, or simulating service migrations.

```mermaid
flowchart TD
    A["MapRemote Addon"]
    B["Request Flow"]
    C["Requestheaders Called"]
    D{"Match Rules?"}
    E["Replace URL Components"]
    F["Set UseSeparateClient Flag"]
    G["Continue Normal Flow"]
    
    A --> C
    B --> C
    C --> D
    D -->|Yes| E
    E --> F
    D -->|No| G
    F --> G
```

Configuration options:
- `Items`: List of mapping rules
- `Enable`: Global toggle for the addon

Sources: [addon/mapremote.go:82-134]()

### MapLocal

The `MapLocal` addon maps remote URL requests to local files, allowing you to serve local content in place of remote resources. This is particularly useful for front-end development.

```mermaid
flowchart TD
    A["MapLocal Addon"]
    B["Request Flow"]
    C["Requestheaders Called"]
    D{"Match Rules?"}
    E["Map to Local File Path"]
    F["Create Response from File"]
    G["Continue Normal Flow"]
    
    A --> C
    B --> C
    C --> D
    D -->|Yes| E
    E --> F
    D -->|No| G
    F --> G
```

Configuration options:
- `Items`: List of mapping rules
- `Enable`: Global toggle for the addon

Sources: [addon/maplocal.go:94-142]()

### Decoder

The `Decoder` addon decodes compressed responses (like gzip, deflate) before passing them to the client, making the content more readable and easier to manipulate.

Sources: [addon/decoder.go:7-13]()

## Creating Custom Addons

Custom addons allow you to extend go-mitmproxy with your own functionality. The following examples demonstrate common patterns.

### Example: Adding a Response Header

This simple addon adds a counter header to each HTTP response:

```go
type AddHeader struct {
    proxy.BaseAddon
    count int
}

func (a *AddHeader) Responseheaders(f *proxy.Flow) {
    a.count += 1
    f.Response.Header.Add("x-count", strconv.Itoa(a.count))
}
```

Sources: [examples/http-add-header/main.go:11-19]()

### Example: Modifying HTML Content

This addon modifies HTML titles by appending " - go-mitmproxy" to them:

```go
type ChangeHtml struct {
    proxy.BaseAddon
}

func (c *ChangeHtml) Response(f *proxy.Flow) {
    contentType := f.Response.Header.Get("Content-Type")
    if !strings.Contains(contentType, "text/html") {
        return
    }

    f.Response.ReplaceToDecodedBody()
    f.Response.Body = titleRegexp.ReplaceAll(f.Response.Body, []byte("${1}${2} - go-mitmproxy${3}"))
    f.Response.Header.Set("Content-Length", strconv.Itoa(len(f.Response.Body)))
}
```

Sources: [examples/change-html/main.go:14-28]()

### Example: Implementing Proxy Authentication

This addon demonstrates how to implement basic proxy authentication:

```go
type UserAuth struct {
    Username string
    Password string
}

func (user *UserAuth) AuthEntrypAuth(res http.ResponseWriter, req *http.Request) (bool, error) {
    get := req.Header.Get("Proxy-Authorization")
    if get == "" {
        return false, errors.New("empty auth")
    }
    auth := user.parseRequestAuth(get)
    if !auth {
        return false, errors.New("error auth")
    }
    return true, nil
}
```

To use this authentication function:

```go
p, err := proxy.NewProxy(opts)
if err != nil {
    log.Fatal(err)
}
auth := &UserAuth{
    Username: "proxy",
    Password: "proxy",
}
p.SetAuthProxy(auth.AuthEntrypAuth)
```

Sources: [examples/proxy-auth/main.go:12-50](), [examples/proxy-auth/main.go:62-67]()

## Best Practices for Addon Development

1. **Embed BaseAddon**: Always embed `proxy.BaseAddon` in your custom addon struct to inherit default method implementations.

2. **Selective Implementation**: Only implement the hooks you need. For example, if you're only interested in modifying responses, implement just the `Response` method.

3. **Early Returns**: Use early returns in your hook methods to skip processing for requests/responses that don't match your criteria.

4. **Stateful Addons**: You can store state in your addon struct to keep track of information across multiple requests.

5. **Addon Order**: Remember that addons are executed in the order they were added. If addon B depends on changes made by addon A, add A first.

6. **Large Body Handling**: For large bodies, use the streaming methods (`StreamRequestModifier` and `StreamResponseModifier`) to avoid memory issues.

7. **Error Handling**: Be careful with error handling to prevent proxy crashes. Log errors but try to continue processing when possible.

## Integration with the Proxy

The addon system is tightly integrated with the main proxy functionality. Here's how it works:

```mermaid
flowchart TD
    A["Main Application"]
    B["Create Proxy Instance"]
    C["Add Addons"]
    D["Start Proxy"]
    E["Proxy Handles Connections"]
    F["Process HTTP Flows"]
    G["Call Addon Hooks"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> F
```

To register addons with the proxy:

```go
opts := &proxy.Options{
    Addr:              ":9080",
    StreamLargeBodies: 1024 * 1024 * 5,
}

p, err := proxy.NewProxy(opts)
if err != nil {
    log.Fatal(err)
}

// Add addons
p.AddAddon(&MyCustomAddon{})
p.AddAddon(&AnotherAddon{})

// Start the proxy
log.Fatal(p.Start())
```

Sources: [proxy/proxy.go:41-65](), [examples/change-html/main.go:30-44](), [examples/http-add-header/main.go:21-35](), [examples/proxy-auth/main.go:52-70]()

## Flow Object

The `Flow` object is the primary data structure passed to addon hooks. It contains the complete context of an HTTP transaction, including:

- Request details (headers, body, URL)
- Response details (headers, body, status code)
- Connection context
- Unique ID for the flow

Understanding the `Flow` structure is essential for effective addon development, as it's the primary means by which you interact with HTTP traffic.

## Conclusion

The addon system is one of the most powerful features of go-mitmproxy, allowing for extensive customization and extension. Whether you need to log traffic, modify requests or responses, redirect traffic, or implement complex authentication schemes, the addon system provides the hooks and infrastructure to accomplish these tasks.

For more details on how to use addons with the web interface, see [Web Interface](#4).

For examples of common use cases, see [Use Cases and Examples](#7).

---

# Page: Addon Interface

# Addon Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/addon.go](proxy/addon.go)
- [proxy/attacker.go](proxy/attacker.go)
- [proxy/connection.go](proxy/connection.go)
- [proxy/connection_test.go](proxy/connection_test.go)
- [proxy/entry.go](proxy/entry.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)
- [proxy/proxy_test.go](proxy/proxy_test.go)

</details>



The Addon Interface is the primary extension mechanism in go-mitmproxy, allowing users to customize and extend the proxy's behavior at various points in the HTTP/HTTPS request/response lifecycle. This document explains the interface definition, how to implement custom addons, and the addon execution flow.

## Overview of the Addon System

The addon system enables users to hook into the proxy's processing pipeline to inspect, modify, or log HTTP/HTTPS traffic. Addons can be used for a variety of purposes, including logging, traffic analysis, request/response modification, and implementing custom proxy behavior.

```mermaid
flowchart TD
    subgraph "go-mitmproxy"
        Proxy["Proxy Core"]
        AddonManager["Addon System"]
        
        subgraph "Network Handling"
            ClientConn["Client Connection"]
            ServerConn["Server Connection"]
            TLS["TLS Processing"]
        end
        
        subgraph "HTTP Processing"
            RequestProc["Request Processing"]
            ResponseProc["Response Processing"]
        end
    end
    
    subgraph "Addon Implementations"
        UserAddons["Custom User Addons"]
        BuiltInAddons["Built-in Addons"]
    end
    
    Proxy --> AddonManager
    AddonManager --> UserAddons
    AddonManager --> BuiltInAddons
    
    ClientConn --> AddonManager
    ServerConn --> AddonManager
    TLS --> AddonManager
    RequestProc --> AddonManager
    ResponseProc --> AddonManager
```

Sources: [proxy/proxy.go:25-65](), [proxy/addon.go:11-47]()

## Addon Interface Definition

The Addon interface is defined in the proxy package and consists of multiple methods that are called at different stages of connection and request processing. Each addon must implement all these methods, though they can be empty implementations.

```mermaid
classDiagram
    class Addon {
        <<interface>>
        +ClientConnected(client *ClientConn)
        +ClientDisconnected(client *ClientConn)
        +ServerConnected(connCtx *ConnContext)
        +ServerDisconnected(connCtx *ConnContext)
        +TlsEstablishedServer(connCtx *ConnContext)
        +Requestheaders(f *Flow)
        +Request(f *Flow)
        +Responseheaders(f *Flow)
        +Response(f *Flow)
        +StreamRequestModifier(f *Flow, in io.Reader) io.Reader
        +StreamResponseModifier(f *Flow, in io.Reader) io.Reader
        +AccessProxyServer(req *http.Request, res http.ResponseWriter)
    }
    
    class BaseAddon {
        Empty implementations of all Addon methods
    }
    
    class LogAddon {
        +ClientConnected(client *ClientConn)
        +ClientDisconnected(client *ClientConn)
        +ServerConnected(connCtx *ConnContext)
        +ServerDisconnected(connCtx *ConnContext)
        +Requestheaders(f *Flow)
    }
    
    class UpstreamCertAddon {
        +UpstreamCert bool
        +ClientConnected(conn *ClientConn)
    }
    
    class CustomAddon {
        Custom implementations
    }
    
    BaseAddon ..|> Addon : implements
    LogAddon --|> BaseAddon : extends
    UpstreamCertAddon --|> BaseAddon : extends
    CustomAddon --|> BaseAddon : extends
```

Sources: [proxy/addon.go:11-47](), [proxy/addon.go:49-64](), [proxy/addon.go:65-101](), [proxy/addon.go:103-114]()

### Method Descriptions

Here's a detailed description of each method in the Addon interface:

| Method | Description | Parameters | Called When |
|--------|-------------|------------|------------|
| `ClientConnected` | Triggered when a client connects to the proxy | `*ClientConn` | A new client establishes a connection to the proxy |
| `ClientDisconnected` | Triggered when a client disconnects | `*ClientConn` | A client connection is closed (by client or proxy) |
| `ServerConnected` | Triggered when the proxy connects to a server | `*ConnContext` | The proxy establishes a connection to a target server |
| `ServerDisconnected` | Triggered when a server connection is closed | `*ConnContext` | A server connection is closed |
| `TlsEstablishedServer` | Triggered after a TLS handshake with the server | `*ConnContext` | After successful TLS negotiation with the target server |
| `Requestheaders` | Triggered when HTTP request headers are read | `*Flow` | After request headers have been read, before body |
| `Request` | Triggered when the full HTTP request is read | `*Flow` | After the entire request (headers and body) has been read |
| `Responseheaders` | Triggered when HTTP response headers are read | `*Flow` | After response headers have been read, before body |
| `Response` | Triggered when the full HTTP response is read | `*Flow` | After the entire response has been read |
| `StreamRequestModifier` | Modify request body as a stream | `*Flow, io.Reader` | When processing request body as a stream |
| `StreamResponseModifier` | Modify response body as a stream | `*Flow, io.Reader` | When processing response body as a stream |
| `AccessProxyServer` | Handle direct requests to the proxy | `*http.Request, http.ResponseWriter` | When the proxy receives a request directed to itself |

Sources: [proxy/addon.go:11-47]()

## Key Data Structures

The addon methods operate on several key data structures:

### ClientConn

The `ClientConn` struct represents a connection from a client to the proxy:

```go
type ClientConn struct {
    Id                 uuid.UUID
    Conn               net.Conn
    Tls                bool
    NegotiatedProtocol string
    UpstreamCert       bool
    clientHello        *tls.ClientHelloInfo
}
```

Sources: [proxy/connection.go:15-22]()

### ConnContext

The `ConnContext` struct represents the context of a connection, combining client and server connections:

```go
type ConnContext struct {
    ClientConn *ClientConn
    ServerConn *ServerConn
    Intercept  bool
    FlowCount  atomic.Uint32
    
    proxy              *Proxy
    closeAfterResponse bool
    dialFn             func(context.Context) error
}
```

Sources: [proxy/connection.go:77-87]()

### Flow

The `Flow` struct represents an HTTP request/response pair:

```go
type Flow struct {
    Id          uuid.UUID
    ConnContext *ConnContext
    Request     *Request
    Response    *Response
    Stream      bool
}
```

The Flow object is the most commonly used parameter in addon methods, providing access to both the request and response data.

## Addon Execution Flow

The following sequence diagram illustrates when each addon method is called during the processing of an HTTP request:

```mermaid
sequenceDiagram
    participant Client
    participant Proxy
    participant Addons
    participant Server
    
    Client->>Proxy: Connect
    Proxy->>Addons: ClientConnected
    
    alt HTTPS Connection
        Client->>Proxy: CONNECT Request
        Proxy->>Addons: Requestheaders
        
        alt Should Intercept HTTPS?
            Proxy->>Server: Connect
            Proxy->>Addons: ServerConnected
            Proxy->>Server: TLS Handshake
            Proxy->>Addons: TlsEstablishedServer
            Proxy->>Client: TLS Handshake
        else Direct Tunnel
            Proxy->>Server: Connect
            Proxy->>Client: Connection Established
            Note over Client,Server: Direct encrypted tunnel
        end
    else HTTP Connection
        Client->>Proxy: HTTP Request
    end
    
    Client->>Proxy: HTTP Request Headers
    Proxy->>Addons: Requestheaders
    
    alt Modify or Intercept Request Headers
        Addons->>Proxy: Modified Headers
    end
    
    Client->>Proxy: HTTP Request Body
    
    alt Stream Large Body
        Proxy->>Addons: StreamRequestModifier
    else Normal Body
        Proxy->>Addons: Request
        alt Modify or Intercept Request
            Addons->>Proxy: Modified Request
        end
    end
    
    alt Request Not Intercepted by Addon
        Proxy->>Server: HTTP Request
        Server->>Proxy: HTTP Response Headers
        Proxy->>Addons: Responseheaders
        
        alt Modify or Intercept Response Headers
            Addons->>Proxy: Modified Headers
        end
        
        Server->>Proxy: HTTP Response Body
        
        alt Stream Large Body
            Proxy->>Addons: StreamResponseModifier
        else Normal Body
            Proxy->>Addons: Response
            alt Modify Response
                Addons->>Proxy: Modified Response
            end
        end
    end
    
    Proxy->>Client: HTTP Response
    
    Client->>Proxy: Disconnect
    Proxy->>Addons: ClientDisconnected
    Proxy->>Server: Disconnect
    Proxy->>Addons: ServerDisconnected
```

Sources: [proxy/entry.go:175-249](), [proxy/attacker.go:410-605]()

## Creating Custom Addons

Creating a custom addon involves implementing the Addon interface or extending the BaseAddon struct. The BaseAddon struct provides empty implementations for all required methods, allowing you to override only the methods you need.

### Using BaseAddon

The simplest way to create a custom addon is to embed the BaseAddon struct:

```go
type MyCustomAddon struct {
    proxy.BaseAddon
    // Additional fields as needed
}

// Override only the methods you need
func (a *MyCustomAddon) Request(f *proxy.Flow) {
    // Your custom request handling logic
}
```

### Example: Request Interceptor

Here's an example of a simple addon that intercepts specific requests:

```go
type InterceptAddon struct {
    proxy.BaseAddon
}

func (addon *InterceptAddon) Request(f *proxy.Flow) {
    // Intercept requests to a specific path
    if f.Request.URL.Path == "/my-path" {
        f.Response = &proxy.Response{
            StatusCode: 200,
            Body:       []byte("Intercepted by addon"),
        }
    }
}
```

Sources: [proxy/proxy_test.go:120-142]()

## Registering Addons with the Proxy

Addons must be registered with the proxy to be active. This is done using the `AddAddon` method of the Proxy:

```go
// Create a new proxy instance
p, err := proxy.NewProxy(&proxy.Options{
    Addr: ":8080",
})
if err != nil {
    log.Fatal(err)
}

// Add your custom addons
p.AddAddon(&MyLoggingAddon{})
p.AddAddon(&MyInterceptorAddon{})

// Start the proxy
log.Fatal(p.Start())
```

Sources: [proxy/proxy.go:63-65](), [examples/proxy-auth/main.go:52-70]()

## Practical Considerations

### Order of Execution

Addons are executed in the order they were added to the proxy. This can be important if you have multiple addons that modify the same aspects of requests or responses.

### Modifying Requests and Responses

Addons can modify HTTP requests and responses by directly changing the Flow object passed to their methods. For example:

- To modify request headers in the `Requestheaders` method, update `f.Request.Header`
- To modify the request body in the `Request` method, update `f.Request.Body`
- To return a custom response without forwarding the request to the server, set `f.Response`

### Stream Processing

For large request/response bodies, the proxy may use stream processing instead of loading the entire body into memory. In this case, the `StreamRequestModifier` and `StreamResponseModifier` methods are called instead of `Request` and `Response`.

These methods receive an `io.Reader` for the body stream and must return an `io.Reader` that produces the modified body.

Sources: [proxy/attacker.go:508-510](), [proxy/attacker.go:600-602]()

## Built-in Addons

go-mitmproxy includes some built-in addons that demonstrate common use cases:

### LogAddon

The LogAddon logs connections and HTTP flows to the console:

```go
type LogAddon struct {
    BaseAddon
}
```

It implements several methods to log various events:
- `ClientConnected`: Logs when a client connects
- `ClientDisconnected`: Logs when a client disconnects
- `ServerConnected`: Logs when a server connection is established
- `ServerDisconnected`: Logs when a server connection is closed
- `Requestheaders`: Logs request information and starts a timer to measure response time

Sources: [proxy/addon.go:65-101]()

### UpstreamCertAddon

The UpstreamCertAddon controls whether the proxy connects to the upstream server to obtain certificate details during HTTPS interception:

```go
type UpstreamCertAddon struct {
    BaseAddon
    UpstreamCert bool // Connect to upstream server to look up certificate details
}
```

It implements the `ClientConnected` method to set the `UpstreamCert` field on each client connection.

Sources: [proxy/addon.go:103-114]()

## Advanced Topics

### Testing Addons

The test files provide examples of how to test addons and verify their behavior. The `testOrderAddon` in particular shows how to verify that addon methods are called in the expected order.

Sources: [proxy/proxy_test.go:145-248]()

### Authentication with Addons

The proxy-auth example shows how to implement proxy authentication by using the `SetAuthProxy` method along with custom addons.

Sources: [examples/proxy-auth/main.go:1-71]()

## Conclusion

The Addon Interface is a powerful mechanism for extending and customizing go-mitmproxy. By implementing this interface, users can hook into various points in the proxy's processing pipeline to inspect, modify, or log HTTP traffic.

For more information about available addons, see [Built-in Addons](#3.2). For a guide on creating your own addons, see [Creating Custom Addons](#3.3).

---

# Page: Built-in Addons

# Built-in Addons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addon/decoder.go](addon/decoder.go)
- [addon/dumper.go](addon/dumper.go)
- [addon/maplocal.go](addon/maplocal.go)
- [addon/mapremote.go](addon/mapremote.go)
- [addon/mapremote_test.go](addon/mapremote_test.go)
- [examples/change-html/main.go](examples/change-html/main.go)
- [examples/http-add-header/main.go](examples/http-add-header/main.go)

</details>



This page documents the built-in addons available in go-mitmproxy. These addons extend the core functionality of the proxy and provide solutions for common use cases such as logging HTTP traffic, redirecting requests, and serving local files. For information about creating custom addons, see [Creating Custom Addons](#3.3).

## Overview of Built-in Addons

Go-mitmproxy comes with several built-in addons that implement common proxy functionality:

1. **Dumper** - Logs HTTP requests and responses to a specified output
2. **MapRemote** - Redirects HTTP requests to different URLs based on matching rules
3. **MapLocal** - Serves local files instead of making requests to remote servers
4. **Decoder** - Decodes content-encoding in responses

These addons leverage the addon system described in [Addon Interface](#3.1) to hook into various stages of request/response processing.

```mermaid
classDiagram
    class BaseAddon {
        <<interface>>
    }
    
    class Dumper {
        -io.Writer out
        -int level
        +NewDumper(io.Writer, int) *Dumper
        +NewDumperWithFilename(string, int) *Dumper
        +Requestheaders(*Flow)
        -dump(*Flow)
    }
    
    class MapRemote {
        +[]*mapRemoteItem Items
        +bool Enable
        +Requestheaders(*Flow)
        +validate() error
        +NewMapRemoteFromFile(string) (*MapRemote, error)
    }
    
    class MapLocal {
        +[]*mapLocalItem Items
        +bool Enable
        +Requestheaders(*Flow)
        +validate() error
        +NewMapLocalFromFile(string) (*MapLocal, error)
    }
    
    class Decoder {
        +Response(*Flow)
    }
    
    BaseAddon <|-- Dumper
    BaseAddon <|-- MapRemote
    BaseAddon <|-- MapLocal
    BaseAddon <|-- Decoder
```

Sources: [addon/dumper.go](), [addon/mapremote.go](), [addon/maplocal.go](), [addon/decoder.go]()

## Addon Processing Flow

The following diagram illustrates how HTTP requests and responses flow through the built-in addons:

```mermaid
sequenceDiagram
    participant Client
    participant Proxy
    participant Dumper
    participant MapLocal
    participant MapRemote
    participant Decoder
    participant Server
    
    Client->>Proxy: HTTP Request
    Proxy->>Dumper: Requestheaders
    Note over Dumper: Schedules logging
    
    Proxy->>MapLocal: Requestheaders
    alt Request matches MapLocal rule
        MapLocal->>Proxy: Local file response
        Proxy->>Client: HTTP Response
    else No Match
        Proxy->>MapRemote: Requestheaders
        alt Request matches MapRemote rule
            MapRemote->>Proxy: Modified request
        end
        Proxy->>Server: HTTP Request
        Server->>Proxy: HTTP Response
        Proxy->>Decoder: Response
        Decoder->>Proxy: Decoded response
        Proxy->>Dumper: Complete flow dump
        Proxy->>Client: HTTP Response
    end
```

Sources: [addon/dumper.go:37-42](), [addon/maplocal.go:100-113](), [addon/mapremote.go:88-102](), [addon/decoder.go:11-13]()

## Dumper Addon

The Dumper addon logs HTTP requests and responses for debugging purposes. It can be configured to output only headers or both headers and body content.

### Key Features

- Can output to any `io.Writer` (file, console, etc.)
- Two logging levels:
  - Level 0: Logs only headers
  - Level 1: Logs headers and bodies (when they contain printable text)
- Creates formatted output that's easy to read and analyze

### Implementation Details

The Dumper hooks into the `Requestheaders` event and schedules a dump operation to execute after the flow is complete. This ensures that both request and response data are available for logging.

```go
// Constructor for file-based output
func NewDumperWithFilename(filename string, level int) *Dumper {
    // Opens a file for writing logs
}

// Hooks into request processing
func (d *Dumper) Requestheaders(f *proxy.Flow) {
    go func() {
        <-f.Done()
        d.dump(f)
    }()
}
```

Sources: [addon/dumper.go:16-42]()

## MapRemote Addon

The MapRemote addon allows redirecting HTTP requests to different URLs based on configurable rules. This is useful for development, testing, and debugging scenarios.

### Match Criteria

The MapRemote addon uses the following criteria for matching requests:

| Field | Description | Example |
|-------|-------------|---------|
| Protocol | HTTP or HTTPS | `"https"` |
| Host | Target hostname | `"example.com"` |
| Method | HTTP methods to match | `["GET", "POST"]` |
| Path | URL path with optional wildcard | `"/api/users/*"` |

### Redirection Options

When a request matches the criteria, it can be redirected with these options:

| Field | Description | Example |
|-------|-------------|---------|
| Protocol | Target protocol | `"http"` |
| Host | Target hostname | `"localhost:8080"` |
| Path | Target path | `"/test"` |

### Path Mapping Rules

The MapRemote addon supports these path mapping patterns:

1. Exact path mapping:
   - Example: `/api/v1/users` → `/legacy/users`

2. Wildcard path mapping:
   - Example: `/api/v1/*` → `/v2/` maps `/api/v1/users` to `/v2/users`

```mermaid
flowchart TD
    A["Incoming Request"] --> B["Match Rules Check"]
    B -->|"Match"| C["Apply Redirection"]
    B -->|"No Match"| D["Continue Normal Processing"]
    C --> E["Protocol Change?"]
    C --> F["Host Change?"]
    C --> G["Path Change?"]
    E --> H["Update URL Scheme"]
    F --> I["Update URL Host"]
    G --> J["Update URL Path"]
    H --> K["Forward Modified Request"]
    I --> K
    J --> K
```

Sources: [addon/mapremote.go:15-134](), [addon/mapremote_test.go:10-235]()

## MapLocal Addon

The MapLocal addon serves local files instead of making requests to remote servers. This is particularly useful during development when you want to use local versions of resources.

### Key Features

- Maps remote URLs to local file paths
- Supports directory mapping with path preservation
- Returns appropriate HTTP status codes (200, 404, 500) based on file availability

### Implementation Details

The MapLocal addon intercepts requests in the `Requestheaders` stage. When a request matches the configured rules, it serves the corresponding local file instead of forwarding the request to the target server.

```go
func (ml *MapLocal) Requestheaders(f *proxy.Flow) {
    if !ml.Enable {
        return
    }
    for _, item := range ml.Items {
        if item.match(f.Request) {
            aurl := f.Request.URL.String()
            localfile, resp := item.response(f.Request)
            log.Infof("map local %v to %v", aurl, localfile)
            f.Response = resp
            return
        }
    }
}
```

Sources: [addon/maplocal.go:95-113]()

## Decoder Addon

The Decoder addon is a simple utility that automatically decodes compressed response bodies. It makes the responses readable for both users and other addons that need to inspect or modify the content.

### Implementation

The Decoder hooks into the `Response` event and replaces the encoded body with its decoded version:

```go
func (d *Decoder) Response(f *proxy.Flow) {
    f.Response.ReplaceToDecodedBody()
}
```

This simple addon is particularly useful when combined with other addons that need to inspect or modify response content.

Sources: [addon/decoder.go:7-13]()

## Configuration and Usage

### Loading Built-in Addons

Built-in addons can be added to the proxy instance programmatically:

```go
// Create a new proxy instance
p, err := proxy.NewProxy(opts)
if err != nil {
    log.Fatal(err)
}

// Add built-in addons
p.AddAddon(addon.NewDumper(os.Stdout, 1))
p.AddAddon(&addon.Decoder{})

// Configure MapRemote from file
mapRemote, err := addon.NewMapRemoteFromFile("map_remote.json")
if err != nil {
    log.Fatal(err)
}
p.AddAddon(mapRemote)
```

### Configuration Files

Both MapRemote and MapLocal addons support configuration through JSON files:

**MapRemote Example**:
```json
{
  "Enable": true,
  "Items": [
    {
      "From": {
        "Protocol": "https",
        "Host": "api.example.com",
        "Method": ["GET"],
        "Path": "/v1/*"
      },
      "To": {
        "Protocol": "http",
        "Host": "localhost:8080",
        "Path": "/test"
      },
      "Enable": true
    }
  ]
}
```

**MapLocal Example**:
```json
{
  "Enable": true,
  "Items": [
    {
      "From": {
        "Protocol": "https",
        "Host": "cdn.example.com",
        "Path": "/assets/*"
      },
      "To": {
        "Path": "/local/path/to/assets"
      },
      "Enable": true
    }
  ]
}
```

Sources: [addon/mapremote.go:125-134](), [addon/maplocal.go:133-142]()

## Examples

The go-mitmproxy repository includes several examples demonstrating how to use built-in addons and how to create custom addons that extend similar functionality:

1. **ChangeHtml**: Modifies HTML response bodies by appending text to the title
2. **AddHeader**: Adds custom headers to HTTP responses

These examples show how the addon system can be leveraged to implement custom behaviors similar to the built-in addons.

Sources: [examples/change-html/main.go](), [examples/http-add-header/main.go]()

---

# Page: Creating Custom Addons

# Creating Custom Addons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addon/decoder.go](addon/decoder.go)
- [addon/dumper.go](addon/dumper.go)
- [examples/change-html/main.go](examples/change-html/main.go)
- [examples/http-add-header/main.go](examples/http-add-header/main.go)
- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)

</details>



This page provides a comprehensive guide on how to create custom addons for go-mitmproxy. Custom addons allow you to extend the proxy functionality by implementing custom logic that can interact with HTTP requests and responses at various stages of their lifecycle. For information about the built-in addons that come with go-mitmproxy, see [Built-in Addons](#3.2).

## Understanding the Addon Interface

The Addon interface is the core mechanism for extending go-mitmproxy. By implementing this interface, you can create custom logic that hooks into different points of the proxy's request/response flow.

```mermaid
classDiagram
    class Addon {
        <<interface>>
        +ClientConnected(*ClientConn)
        +ClientDisconnected(*ClientConn)
        +ServerConnected(*ConnContext)
        +ServerDisconnected(*ConnContext)
        +TlsEstablishedServer(*ConnContext)
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Responseheaders(*Flow)
        +Response(*Flow)
        +StreamRequestModifier(*Flow, io.Reader) io.Reader
        +StreamResponseModifier(*Flow, io.Reader) io.Reader
    }

    class BaseAddon {
        +ClientConnected(*ClientConn)
        +ClientDisconnected(*ClientConn)
        +ServerConnected(*ConnContext)
        +ServerDisconnected(*ConnContext)
        +TlsEstablishedServer(*ConnContext)
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Responseheaders(*Flow)
        +Response(*Flow)
        +StreamRequestModifier(*Flow, io.Reader) io.Reader
        +StreamResponseModifier(*Flow, io.Reader) io.Reader
    }

    class CustomAddon {
        +BaseAddon
        -customData
        +CustomMethod()
        +Request(*Flow)
        +Response(*Flow)
    }

    Addon <|.. BaseAddon: implements
    BaseAddon <|-- CustomAddon: extends
```

*Diagram: Addon Interface and Implementation Hierarchy*

Sources: [proxy/proxy.go]()

The Addon interface consists of several methods, each called at a specific point in the request/response lifecycle:

| Method | Called When | Purpose |
|--------|-------------|---------|
| ClientConnected | Client establishes connection | Track client connections |
| ClientDisconnected | Client disconnects | Clean up client-specific resources |
| ServerConnected | Server connection established | Access or modify server connection |
| ServerDisconnected | Server connection closed | Clean up server-specific resources |
| TlsEstablishedServer | TLS handshake completed | Handle TLS-specific logic |
| Requestheaders | Request headers received | Inspect or modify request headers |
| Request | Full request received | Process complete HTTP request |
| Responseheaders | Response headers received | Inspect or modify response headers |
| Response | Full response received | Process complete HTTP response |
| StreamRequestModifier | During request body streaming | Modify request body stream |
| StreamResponseModifier | During response body streaming | Modify response body stream |

## BaseAddon: The Empty Implementation

go-mitmproxy provides a `BaseAddon` struct that implements all the Addon interface methods with empty implementations. This makes it easier to create custom addons, as you only need to implement the methods you're interested in.

To create a custom addon, you can embed the `BaseAddon` in your own struct and override only the methods you need.

## Creating Your First Custom Addon

Let's walk through creating a simple addon that adds a custom header to every HTTP response:

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "Proxy Core"
    participant AddHeader as "AddHeader Addon"
    participant Server
    
    Client->>Proxy: HTTP Request
    Proxy->>Server: Forward Request
    Server->>Proxy: HTTP Response
    Proxy->>AddHeader: Responseheaders(flow)
    Note over AddHeader: Add custom header
    AddHeader->>Proxy: Modified Response
    Proxy->>Client: HTTP Response with added header
```

*Diagram: Request/Response Flow with AddHeader Addon*

Sources: [examples/http-add-header/main.go]()

Here's how to implement a simple AddHeader addon:

1. Create a struct that embeds the BaseAddon
2. Implement the methods you want to customize
3. Add instance tracking if needed (in this case, a counter)

The addon implementation looks like this:

```go
type AddHeader struct {
    proxy.BaseAddon  // Embed BaseAddon to get empty implementations
    count int        // Custom data for your addon
}

// Override the Responseheaders method
func (a *AddHeader) Responseheaders(f *proxy.Flow) {
    a.count += 1
    f.Response.Header.Add("x-count", strconv.Itoa(a.count))
}
```

Sources: [examples/http-add-header/main.go:11-19]()

## Registering Your Addon with the Proxy

To use your addon, you need to register it with the proxy using the `AddAddon` method:

```mermaid
flowchart TD
    A["Create Proxy Instance"] --> B["Create Addon Instance"]
    B --> C["Register Addon with Proxy"]
    C --> D["Start Proxy"]
    
    subgraph "Addon Registration"
        C
    end
```

*Diagram: Addon Registration Process*

Sources: [proxy/proxy.go:63-65](), [examples/http-add-header/main.go:21-35]()

Here's the code to register your addon:

```go
// Create proxy instance
p, err := proxy.NewProxy(opts)
if err != nil {
    log.Fatal(err)
}

// Create and register addon
p.AddAddon(&AddHeader{})

// Start the proxy
log.Fatal(p.Start())
```

The proxy maintains an internal list of addons and calls their respective methods at the appropriate times during the request/response lifecycle.

## Example: Modifying HTML Content

Let's look at a more complex addon that modifies HTML content by changing the title of web pages:

```mermaid
flowchart LR
    A["HTTP Response"] --> B["ChangeHtml.Response()"]
    B --> C{"Is HTML?"}
    C -->|Yes| D["Modify Title"]
    C -->|No| E["Return Unchanged"]
    D --> F["Update Content-Length"]
    F --> G["Modified Response"]
```

*Diagram: HTML Content Modification Flow*

Sources: [examples/change-html/main.go]()

Implementation:

```go
type ChangeHtml struct {
    proxy.BaseAddon
}

func (c *ChangeHtml) Response(f *proxy.Flow) {
    // Check if response is HTML
    contentType := f.Response.Header.Get("Content-Type")
    if !strings.Contains(contentType, "text/html") {
        return
    }

    // Modify HTML content
    f.Response.ReplaceToDecodedBody()
    f.Response.Body = titleRegexp.ReplaceAll(f.Response.Body, []byte("${1}${2} - go-mitmproxy${3}"))
    f.Response.Header.Set("Content-Length", strconv.Itoa(len(f.Response.Body)))
}
```

Sources: [examples/change-html/main.go:14-28]()

This addon:
1. Checks if the response content type is HTML
2. Replaces any encoded body with its decoded version
3. Modifies the HTML title using a regular expression
4. Updates the Content-Length header to reflect the changes

## Example: Authentication Addon

For more advanced use cases, you can create an addon that implements proxy authentication:

```mermaid
sequenceDiagram
    participant Client
    participant ProxyAuth as "Proxy Authentication"
    participant Proxy as "Proxy Core"
    participant Server
    
    Client->>Proxy: HTTP Request
    Proxy->>ProxyAuth: AuthEntrypAuth()
    
    alt No Auth Header
        ProxyAuth->>Client: 407 Proxy Authentication Required
    else Invalid Credentials
        ProxyAuth->>Client: 407 Proxy Authentication Required
    else Valid Credentials
        ProxyAuth->>Proxy: Allow Request
        Proxy->>Server: Forward Request
        Server->>Proxy: HTTP Response
        Proxy->>Client: HTTP Response
    end
```

*Diagram: Proxy Authentication Flow*

Sources: [examples/proxy-auth/main.go]()

Implementation:

```go
type UserAuth struct {
    Username string
    Password string
}

// AuthEntrypAuth handles the proxy authentication for the entry point.
func (user *UserAuth) AuthEntrypAuth(res http.ResponseWriter, req *http.Request) (bool, error) {
    get := req.Header.Get("Proxy-Authorization")
    if get == "" {
        return false, errors.New("empty auth")
    }
    auth := user.parseRequestAuth(get)
    if !auth {
        return false, errors.New("error auth")
    }
    return true, nil
}
```

Sources: [examples/proxy-auth/main.go:12-28]()

This example is slightly different as it doesn't implement the Addon interface directly. Instead, it provides an authentication function that's registered with the proxy using `SetAuthProxy`:

```go
auth := &UserAuth{
    Username: "proxy",
    Password: "proxy",
}
// Set up the authentication handler for the proxy.
p.SetAuthProxy(auth.AuthEntrypAuth)
```

Sources: [examples/proxy-auth/main.go:62-68]()

## The Addon Lifecycle

Understanding when each addon method is called is crucial for creating effective addons:

```mermaid
sequenceDiagram
    participant Client
    participant Proxy
    participant Addon
    participant Server
    
    Client->>Proxy: Connect
    Proxy->>Addon: ClientConnected()
    
    alt HTTPS Connection
        Client->>Proxy: CONNECT Request
        Proxy->>Server: Establish Connection
        Proxy->>Addon: ServerConnected()
        Proxy->>Addon: TlsEstablishedServer()
    end
    
    Client->>Proxy: HTTP Request
    Proxy->>Addon: Requestheaders()
    Proxy->>Addon: Request()
    Proxy->>Server: Forward Request
    
    Server->>Proxy: HTTP Response
    Proxy->>Addon: Responseheaders()
    Proxy->>Addon: Response()
    Proxy->>Client: Forward Response
    
    Client->>Proxy: Disconnect
    Proxy->>Addon: ClientDisconnected()
    Proxy->>Server: Close Connection
    Proxy->>Addon: ServerDisconnected()
```

*Diagram: Addon Method Call Lifecycle*

Sources: [proxy/proxy.go]()

## Working with Flow Objects

Most addon methods receive a `Flow` object, which is the central data structure in go-mitmproxy:

```mermaid
classDiagram
    class Flow {
        +UUID Id
        +ConnContext *ConnContext
        +Request *Request
        +Response *Response
        +bool Stream
        +Done() <-chan struct{}
    }
    
    class Request {
        +Method string
        +URL *url.URL
        +Proto string
        +Header http.Header
        +Body []byte
        +Raw() *http.Request
        +SetBody(body []byte)
    }
    
    class Response {
        +StatusCode int
        +Status string
        +Proto string
        +Header http.Header
        +Body []byte
        +Raw() *http.Response
        +SetBody(body []byte)
        +ReplaceToDecodedBody()
        +IsTextContentType() bool
        +DecodedBody() ([]byte, error)
    }
    
    Flow "1" --> "1" Request: contains
    Flow "0..1" --> "0..1" Response: contains
```

*Diagram: Flow Object Structure*

Sources: [proxy/proxy.go]()

The `Flow` object contains:
- Request information
- Response information (when available)
- Connection context
- Methods for tracking flow completion (`Done()`)

When working with flows, consider:
1. Request and response bodies may be encoded (gzip, deflate, etc.)
2. Use `Response.ReplaceToDecodedBody()` to work with decoded content
3. Check content types before making modifications
4. Update headers like `Content-Length` when modifying bodies

## Best Practices for Custom Addons

1. **Embed BaseAddon**: Always embed `proxy.BaseAddon` in your custom addon struct to get empty implementations of all required methods.

2. **Focus on Required Methods**: Only implement the methods you need; the BaseAddon takes care of the rest.

3. **Be Careful with Blocking Operations**: Addon methods are called in the main request/response processing path. Long-running operations should be done in goroutines.

4. **Manage State Carefully**: If your addon maintains state, consider thread safety with mutexes or channels.

5. **Check Content Types**: When modifying content, always check the content type to ensure you're only modifying appropriate data.

6. **Update Headers**: When modifying bodies, update headers like `Content-Length` to reflect the changes.

7. **Error Handling**: Handle errors gracefully to avoid crashing the proxy.

## Debugging Addons

When developing addons, you can enable debug logging to see what's happening:

```go
opts := &proxy.Options{
    Addr:  ":9080",
    Debug: 1, // Enable debug logging
}
```

You can also create a simple dumper addon to log all requests and responses for debugging:

```go
dumper := addon.NewDumper(os.Stdout, 1)
p.AddAddon(dumper)
```

Sources: [addon/dumper.go:16-36]()

## Conclusion

Custom addons provide a powerful way to extend go-mitmproxy's functionality. By implementing the Addon interface and registering your addon with the proxy, you can intercept, inspect, and modify HTTP traffic at various stages of the request/response lifecycle.

The examples provided in this guide demonstrate common addon patterns, from simple header modification to more complex content transformation and authentication. Use these as starting points for creating your own custom addons tailored to your specific needs.

For more complex examples and built-in addons, see [Built-in Addons](#3.2).

---

# Page: Web Interface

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

# Page: Web Server Implementation

# Web Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxy/flow.go](proxy/flow.go)
- [proxy/flowencoding.go](proxy/flowencoding.go)
- [web/client/build/asset-manifest.json](web/client/build/asset-manifest.json)
- [web/client/build/index.html](web/client/build/index.html)
- [web/conn.go](web/conn.go)
- [web/message.go](web/message.go)
- [web/web.go](web/web.go)

</details>



This page explains how go-mitmproxy implements a web server component that provides a user interface for monitoring and manipulating HTTP(S) traffic in real-time. The web interface allows users to visualize traffic flows, inspect request and response details, and set up breakpoints for interactive traffic manipulation.

For information about the resulting user experience, see [Flow Management in UI](#4.2) and [Breakpoint and Interception](#4.3).

## Architecture Overview

The web server implementation is built as an addon to the core proxy system. It embeds the web client files directly into the binary and exposes both HTTP and WebSocket endpoints for user interaction.

**Web Server Architecture**
```mermaid
graph TD
    subgraph "Web Addon System"
        WebAddon["WebAddon"] --> HTTPServer["HTTP Server"]
        WebAddon --> WebSocketHandler["WebSocket Handler /echo"]
        WebAddon --> FlowProcessing["Flow Processing"]
        HTTPServer --> StaticFiles["Static Files (Embedded)"]
        WebSocketHandler --> MessageProtocol["Message Protocol"]
        FlowProcessing --> BreakpointSystem["Breakpoint System"]
    end
    
    subgraph "Client Side"
        Browser["Browser"] --> WebClient["Web Client (React)"]
        WebClient --> WSConnection["WebSocket Connection"]
    end
    
    WebAddon -.hook into.-> ProxyCore["Proxy Core"]
    WebSocketHandler <--> WSConnection
    StaticFiles --> WebClient
    ProxyCore --> FlowProcessing
```

Sources: [web/web.go:18-29]()(web/web.go), [web/conn.go:13-19]()

## WebAddon Implementation

The web server is implemented as the `WebAddon` struct in the `web` package, which implements the `Addon` interface from the proxy core to hook into flow events.

```mermaid
classDiagram
    class WebAddon {
        -server *http.Server
        -upgrader *websocket.Upgrader
        -conns []*concurrentConn
        -connsMu sync.RWMutex
        -flowMessageState map[*proxy.Flow]messageType
        -flowMu sync.Mutex
        +NewWebAddon(addr string) *WebAddon
        +echo(w http.ResponseWriter, r *http.Request)
        +Requestheaders(f *proxy.Flow)
        +Request(f *proxy.Flow)
        +Responseheaders(f *proxy.Flow)
        +Response(f *proxy.Flow)
    }
```

Sources: [web/web.go:18-61]()

### Initialization

The web addon is initialized with an address to listen on, and it:

1. Sets up an HTTP server with handlers for static files and the WebSocket endpoint
2. Embeds the pre-built React web client using Go's embed feature
3. Starts listening for incoming connections in a separate goroutine

```go
func NewWebAddon(addr string) *WebAddon {
    // Initialize WebAddon structure
    // Set up HTTP server with static files and WebSocket handler
    // Start server in a background goroutine
}
```

Sources: [web/web.go:31-61]()

### Static File Serving

The web interface files are embedded into the binary using Go's `embed` package, making the application entirely self-contained:

```go
//go:embed client/build
var assets embed.FS
```

These files are served by an HTTP file server that's set up during initialization:

```go
fsys, err := fs.Sub(assets, "client/build")
if err != nil {
    panic(err)
}
serverMux.Handle("/", http.FileServer(http.FS(fsys)))
```

Sources: [web/web.go:15-16]()(web/web.go), [web/web.go:44-49]()

## WebSocket Communication

The WebSocket endpoint at `/echo` is the primary communication channel between the proxy and web client. It provides real-time updates about flows and accepts commands to modify traffic.

**Communication Flow**
```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant WSHandler as "WebSocket Handler"
    participant Addon as "Web Addon"
    participant Proxy as "Proxy Core"
    
    Client->>WSHandler: Connect to /echo
    WSHandler->>Addon: Upgrade connection
    Addon->>Addon: Add to conns list
    Addon->>WSHandler: Start read loop
    
    loop For each HTTP flow
        Proxy->>Addon: Trigger flow events
        Addon->>WSHandler: Send flow data
        WSHandler->>Client: Flow data message
    end
    
    Client->>WSHandler: Send command (edit/drop)
    WSHandler->>Addon: Parse command
    Addon->>Proxy: Apply modifications
```

Sources: [web/web.go:63-78]()(web/web.go), [web/conn.go:103-133]()

### Connection Management

The addon maintains a list of active WebSocket connections and synchronizes access using mutexes:

```go
type WebAddon struct {
    // ...
    conns   []*concurrentConn
    connsMu sync.RWMutex
    // ...
}
```

Each connection is wrapped in a `concurrentConn` struct that handles thread-safe message sending and receiving:

```go
type concurrentConn struct {
    conn *websocket.Conn
    mu   sync.Mutex
    
    sendConnMessageMap map[string]bool
    
    waitChans   map[string]chan interface{}
    waitChansMu sync.Mutex
    
    breakPointRules []*breakPointRule
}
```

Sources: [web/web.go:23-28]()(web/web.go), [web/conn.go:13-29]()

## Message Protocol

The WebSocket communication uses a binary message protocol defined in `message.go`. Each message begins with a version byte and a type byte, followed by type-specific content.

**Message Types**
```mermaid
classDiagram
    class message {
        <<interface>>
        bytes() []byte
    }
    
    class messageFlow {
        messageType mType
        uuid.UUID id
        byte waitIntercept
        []byte content
        bytes() []byte
    }
    
    class messageEdit {
        messageType mType
        uuid.UUID id
        *Request request
        *Response response
        bytes() []byte
    }
    
    class messageMeta {
        messageType mType
        []*breakPointRule breakPointRules
        bytes() []byte
    }
    
    message <|.. messageFlow
    message <|.. messageEdit
    message <|.. messageMeta
```

The protocol defines three main message categories:

1. **Flow Messages** (`messageFlow`): For sending flow data (connections, requests, responses)
2. **Edit Messages** (`messageEdit`): For modifying flows (change/drop requests/responses)
3. **Meta Messages** (`messageMeta`): For configuration (breakpoint rules)

Sources: [web/message.go:14-28]()(web/message.go), [web/message.go:30-46]()

### Message Format

Each message type has a specific binary format:

| Message Type | Format |
|--------------|--------|
| Flow Message | Version (1B) + Type (1B) + ID (36B) + WaitIntercept (1B) + Content (variable) |
| Edit Message | Version (1B) + Type (1B) + ID (36B) + Header Length (4B) + Header Content + Body Length (4B) + Body Content |
| Meta Message | Version (1B) + Type (1B) + Content (variable) |

The message contents are typically JSON encoded, except for binary data like request and response bodies.

Sources: [web/message.go:71-143]()(web/message.go), [web/message.go:145-251]()

## Flow Processing

The WebAddon hooks into the proxy's flow processing cycle by implementing several methods from the Addon interface:

```go
func (web *WebAddon) Requestheaders(f *proxy.Flow)
func (web *WebAddon) Request(f *proxy.Flow)
func (web *WebAddon) Responseheaders(f *proxy.Flow)
func (web *WebAddon) Response(f *proxy.Flow)
func (web *WebAddon) ServerDisconnected(connCtx *proxy.ConnContext)
```

These methods are called by the proxy core as flows progress through the system. The web addon converts these events into WebSocket messages and sends them to connected clients.

Sources: [web/web.go:136-193]()

### Flow State Tracking

The addon tracks the state of each flow to ensure clients receive messages in the correct order:

```go
type WebAddon struct {
    // ...
    flowMessageState map[*proxy.Flow]messageType
    flowMu           sync.Mutex
    // ...
}
```

When a flow begins (`Requestheaders`), the addon creates a state entry for it and sets up a goroutine to track when the flow completes. As the flow progresses, the addon updates this state and sends incremental messages to clients.

Sources: [web/web.go:27-28]()(web/web.go), [web/web.go:136-149]()

## Breakpoint System

The breakpoint system is a key feature that allows the web client to intercept and modify flows in real-time.

**Breakpoint Processing Flow**
```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant WebAddon as "WebAddon"
    participant ProxyCore as "Proxy Core"
    
    Client->>WebAddon: Set breakpoint rules
    
    ProxyCore->>WebAddon: Flow event
    WebAddon->>WebAddon: Check if flow matches rules
    
    alt Flow matches breakpoint
        WebAddon->>Client: Send flow with waitIntercept=1
        WebAddon->>WebAddon: Pause flow processing
        Client->>WebAddon: Send edit message
        WebAddon->>ProxyCore: Apply modifications
        WebAddon->>WebAddon: Resume flow processing
    else No match
        WebAddon->>Client: Send flow with waitIntercept=0
        Note over WebAddon: Continue processing immediately
    end
```

### Breakpoint Rules

Breakpoint rules define which flows should be intercepted:

```go
type breakPointRule struct {
    Method string `json:"method"`
    URL    string `json:"url"`
    Action int    `json:"action"` // 1 - change request 2 - change response 3 - both
}
```

The web client can set and update breakpoint rules by sending a meta message. The rules are applied to flows as they pass through the system.

Sources: [web/conn.go:13-17]()

### Flow Interception

When a flow matches a breakpoint rule, the addon:

1. Checks if the flow should be intercepted based on breakpoint rules:
   ```go
   func (c *concurrentConn) isIntercpt(f *proxy.Flow, mType messageType) bool
   ```

2. If it matches, sends the flow with `waitIntercept = 1` and pauses processing:
   ```go
   func (c *concurrentConn) writeMessageMayWait(msg *messageFlow, f *proxy.Flow)
   ```

3. Waits for an edit message from the client:
   ```go
   func (c *concurrentConn) waitIntercept(f *proxy.Flow)
   ```

4. Applies the modifications and resumes processing the flow.

Sources: [web/conn.go:148-206]()

## Conclusion

The web server implementation in go-mitmproxy provides a powerful interface for monitoring and manipulating HTTP traffic through a combination of:

1. An embedded web client served via HTTP
2. A WebSocket API for real-time communication
3. A binary message protocol for efficient data exchange
4. A breakpoint system for interactive traffic manipulation

This implementation lets users inspect and modify HTTP traffic without requiring additional tools or setup, making it a powerful feature of go-mitmproxy.

For information about how users interact with this interface, see [Flow Management in UI](#4.2) and [Breakpoint and Interception](#4.3).

Sources: [web/web.go](), [web/message.go](), [web/conn.go]()

---

# Page: Flow Management in UI

# Flow Management in UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/client/src/App.tsx](web/client/src/App.tsx)
- [web/client/src/components/Resizer.tsx](web/client/src/components/Resizer.tsx)
- [web/client/src/containers/BreakPoint.tsx](web/client/src/containers/BreakPoint.tsx)
- [web/client/src/containers/EditFlow.tsx](web/client/src/containers/EditFlow.tsx)
- [web/client/src/containers/FlowPreview.tsx](web/client/src/containers/FlowPreview.tsx)
- [web/client/src/containers/ViewFlow.tsx](web/client/src/containers/ViewFlow.tsx)
- [web/client/src/utils/config.ts](web/client/src/utils/config.ts)
- [web/client/src/utils/connection.ts](web/client/src/utils/connection.ts)
- [web/client/src/utils/filter.ts](web/client/src/utils/filter.ts)
- [web/client/src/utils/filterRuleParser.js](web/client/src/utils/filterRuleParser.js)
- [web/client/src/utils/flow.ts](web/client/src/utils/flow.ts)
- [web/client/src/utils/message.ts](web/client/src/utils/message.ts)
- [web/client/src/utils/utils.ts](web/client/src/utils/utils.ts)

</details>



This document explains how HTTP flows (request/response pairs) are managed, displayed, and filtered in the go-mitmproxy web interface. For information about intercepting and modifying requests and responses, see [Breakpoint and Interception](#4.3).

## Overview

The web interface of go-mitmproxy provides a real-time view of HTTP/HTTPS traffic flowing through the proxy. The flow management system is responsible for:

1. Receiving and organizing intercepted HTTP flows from the proxy core
2. Displaying flows in a filterable, sortable table
3. Providing detailed views of individual flows
4. Supporting operations like searching, filtering, and clearing flows

```mermaid
graph TD
    subgraph "Backend Proxy"
        ProxyCore["Proxy Core"]
        WebAddon["Web Interface Addon"]
        WebSocket["WebSocket API"]
    end
    
    subgraph "Frontend UI"
        WSClient["WebSocket Client"]
        FlowMgr["FlowManager"]
        ConnMgr["ConnectionManager"]
        FlowTable["Flow Table View"]
        DetailView["Flow Detail View"]
        FilterSystem["Flow Filter System"]
    end
    
    ProxyCore -->|"Intercepts traffic"| WebAddon
    WebAddon -->|"Sends flow data"| WebSocket
    WebSocket -->|"Messages"| WSClient
    WSClient -->|"Updates"| FlowMgr
    WSClient -->|"Updates"| ConnMgr
    FlowMgr -->|"Provides flows"| FlowTable
    FlowMgr <-->|"Filters flows"| FilterSystem
    FlowTable -->|"Selected flow"| DetailView
    ConnMgr -->|"Connection info"| DetailView
```

Sources: [web/client/src/App.tsx:31-190](), [web/client/src/utils/flow.ts:288-346]()

## Flow Data Model

The core of flow management is the `Flow` class, which represents an HTTP request/response pair and provides methods for storing, accessing, and visualizing flow data.

```mermaid
classDiagram
    class Flow {
        +no: number
        +id: string
        +connId: string
        +waitIntercept: boolean
        +request: IRequest
        +response: IResponse|null
        +url: URL
        -status: MessageType
        +addRequest(msg): Flow
        +addRequestBody(msg): Flow
        +addResponse(msg): Flow
        +addResponseBody(msg): Flow
        +preview(): IFlowPreview
        +requestBody(): string
        +responseBody(): string
        +isTextRequest(): boolean
        +isTextResponse(): boolean
        +getConn(): IConnection|undefined
    }
    
    class IRequest {
        +method: string
        +url: string
        +proto: string
        +header: Header
        +body?: ArrayBuffer
    }
    
    class IResponse {
        +statusCode: number
        +header: Header
        +body?: ArrayBuffer
    }
    
    class IFlowPreview {
        +no: number
        +id: string
        +waitIntercept: boolean
        +host: string
        +path: string
        +method: string
        +statusCode: string
        +size: string
        +costTime: string
        +contentType: string
        +warn: boolean
    }
    
    Flow "1" --> "1" IRequest
    Flow "1" --> "0..1" IResponse
    Flow ..> IFlowPreview: produces
```

Sources: [web/client/src/utils/flow.ts:8-286]()

### Key Flow Properties

- **id**: Unique identifier for the flow
- **waitIntercept**: Indicates if the flow is waiting for user intervention
- **request**: Contains HTTP request details (method, URL, headers, body)
- **response**: Contains HTTP response details (status code, headers, body)
- **status**: Internal state tracking which part of the flow has been received

The `Flow` class includes methods for handling different types of content, generating previews, and formatting data for display.

Sources: [web/client/src/utils/flow.ts:46-65]()

## Flow Manager

The `FlowManager` class manages the collection of flows in the UI and provides methods for adding, retrieving, and filtering them.

```mermaid
classDiagram
    class FlowManager {
        -items: Flow[]
        -_map: Map<string, Flow>
        -flowFilter: FlowFilter|undefined
        -filterTimer: number|null
        -num: number
        -max: number
        +showList(): Flow[]
        +add(item: Flow): void
        +get(id: string): Flow|undefined
        +changeFilterLazy(text: string, callback): void
        +clear(): void
    }
    
    class FlowFilter {
        -rule: Rule|undefined
        +match(flow: Flow): boolean
        -_match(flow: Flow, rule: Rule): boolean
    }
    
    class Flow {
        +id: string
        +request: IRequest
        +response: IResponse|null
    }
    
    FlowManager "1" --> "*" Flow: manages
    FlowManager "1" --> "0..1" FlowFilter: uses for filtering
```

Sources: [web/client/src/utils/flow.ts:288-346](), [web/client/src/utils/filter.ts:32-70]()

### Flow Manager Features

- **Capacity Management**: Limits the number of flows to keep memory usage reasonable
- **Efficient Access**: Uses a map for O(1) access to flows by ID
- **Filtering**: Integrates with the `FlowFilter` system for searching flows

Sources: [web/client/src/utils/flow.ts:298-303](), [web/client/src/utils/flow.ts:310-318]()

## Flow Lifecycle

Flows progress through several stages as they're intercepted and processed by the proxy. The UI handles these stages through WebSocket messages.

```mermaid
sequenceDiagram
    participant Backend as "Proxy Backend"
    participant WSClient as "WebSocket Client"
    participant FlowMgr as "Flow Manager"
    participant ConnMgr as "Connection Manager"
    participant UI as "User Interface"
    
    Backend->>WSClient: CONNECTION message
    WSClient->>ConnMgr: Add connection
    
    Backend->>WSClient: REQUEST message
    WSClient->>FlowMgr: Create new Flow
    FlowMgr->>UI: Update flow list
    
    Backend->>WSClient: REQUEST_BODY message
    WSClient->>FlowMgr: Update existing Flow
    
    Backend->>WSClient: RESPONSE message
    WSClient->>FlowMgr: Add response to Flow
    FlowMgr->>UI: Update flow list
    
    Backend->>WSClient: RESPONSE_BODY message
    WSClient->>FlowMgr: Add response body to Flow
    FlowMgr->>UI: Update flow list
    
    Backend->>WSClient: CONNECTION_CLOSE message
    WSClient->>ConnMgr: Update connection state
```

Sources: [web/client/src/App.tsx:114-177](), [web/client/src/utils/message.ts:7-14]()

### Message Types

The system uses different message types to track a flow's progression:

| Message Type    | Description                               | Processing                                 |
|-----------------|-------------------------------------------|-------------------------------------------|
| CONN            | New connection established                | Added to ConnectionManager                 |
| REQUEST         | Initial HTTP request received             | New Flow created or existing Flow updated  |
| REQUEST_BODY    | Request body data received                | Added to existing Flow                     |
| RESPONSE        | HTTP response headers received            | Added to existing Flow                     |
| RESPONSE_BODY   | Response body data received               | Added to existing Flow, timing completed   |
| CONN_CLOSE      | Connection closed                         | Connection marked as closed                |

Sources: [web/client/src/utils/message.ts:7-14](), [web/client/src/App.tsx:114-177]()

## Flow Display and Interaction

The UI provides two main views for flows: the flow table and the detailed flow view.

### Flow Table

The flow table displays a list of all flows with basic information:

1. Request number
2. HTTP method
3. Host
4. Path
5. Content type
6. Status code
7. Size
8. Response time

Special styling indicates flows that are:
- Selected
- Waiting for user intervention (breakpoint)
- Associated with a closed connection

Sources: [web/client/src/App.tsx:239-273](), [web/client/src/containers/FlowPreview.tsx:21-47]()

### Flow Detail View

When a flow is selected, the detailed view shows comprehensive information organized into tabs:

| Tab         | Content                                      |
|-------------|----------------------------------------------|
| Detail      | Connection details and flow metadata         |
| Headers     | Request/response headers, URL parameters     |
| Preview     | Content preview (e.g., JSON or images)       |
| Response    | Raw response body with text formatting       |
| Hexview     | Hexadecimal view of binary content          |

The detail view also provides functionality to:
- Copy the request as cURL command
- Edit request/response (when intercepted)
- View and edit HTTP headers
- Preview request/response bodies in various formats

Sources: [web/client/src/containers/ViewFlow.tsx:161-356]()

## Flow Filtering

The UI includes a powerful filtering system that allows users to search and filter flows based on various criteria.

```mermaid
flowchart TD
    A["User Input Filter Text"] --> B["Filter Parser"]
    B --> C{"Valid Syntax?"}
    C -->|No| D["Show Error"]
    C -->|Yes| E["Create FlowFilter"]
    E --> F["Apply to FlowManager"]
    F --> G["Update UI with Filtered Flows"]
    
    subgraph "Filter Expression Structure"
        H["Expression"] --> I["Keywords"]
        H --> J["Logical Operators"]
        J --> K["AND"]
        J --> L["OR"]
        J --> M["NOT"]
        I --> N["Scope Prefixes"]
        N --> O["url:"]
        N --> P["method:"]
        N --> Q["code:"]
        N --> R["header:"]
        N --> S["body:"]
    end
```

Sources: [web/client/src/utils/filter.ts:1-191](), [web/client/src/App.tsx:203-218]()

### Filter Syntax

The filter system supports a powerful query language:

- **Simple keyword**: Matches URL by default (e.g., `example.com`)
- **Scoped filters**: Specify where to look (e.g., `method:POST`)
- **Regular expressions**: For complex pattern matching (e.g., `url:/api\/v\d+/`)
- **Logical operators**: Combine conditions (`and`, `or`, `not`)
- **Grouping**: Use parentheses for complex expressions

Available scopes include:
- `url:` - Match in URL
- `method:` - Match HTTP method
- `code:` - Match status code
- `header:`, `reqheader:`, `resheader:` - Match in headers
- `body:`, `reqbody:`, `resbody:` - Match in body content
- `all:` - Match anywhere

Sources: [web/client/src/utils/filter.ts:4-6](), [web/client/src/utils/filter.ts:80-84](), [web/client/src/utils/filter.ts:107-131]()

### Filter Implementation

The filter system uses a parser ([filterRuleParser.js]()) to convert filter text into a structured rule tree, then evaluates flows against this tree. The `FlowFilter` class manages this process and integrates with the `FlowManager`.

A lazy evaluation approach is used to prevent UI lag when typing filter expressions:

```javascript
changeFilterLazy(text: string, callback: (err: any) => void) {
  if (this.filterTimer) {
    clearTimeout(this.filterTimer)
    this.filterTimer = null
  }

  this.filterTimer = setTimeout(() => {
    try {
      this.flowFilter = new FlowFilter(text)
      callback(null)
    } catch (err) {
      this.flowFilter = undefined
      callback(err)
    }
  }, 300) as any
}
```

Sources: [web/client/src/utils/flow.ts:325-340](), [web/client/src/App.tsx:203-218]()

## Flow Management User Interface Controls

The UI provides several controls for managing flows:

| Control       | Function                                    |
|---------------|---------------------------------------------|
| Clear button  | Removes all flows from the display          |
| Filter field  | Filters flows based on search criteria      |
| Breakpoint    | Configures interception rules               |
| Flow table    | Displays and allows selection of flows      |
| Detail panel  | Shows comprehensive information about a flow|

Sources: [web/client/src/App.tsx:195-237]()

### Auto-scrolling Behavior

The UI intelligently manages scrolling when new flows are added:

1. If the user is viewing the bottom of the list, it automatically scrolls to show new flows
2. If the user has scrolled up to examine older flows, new flows are added without changing the scroll position

This is implemented using the `isInViewPort` function to check if the bottom of the table is visible:

```javascript
let shouldScroll = false
if (this.tableBottomRef?.current && isInViewPort(this.tableBottomRef.current)) {
  shouldScroll = true
}
this.setState({ flows: this.flowMgr.showList() }, () => {
  if (shouldScroll) {
    this.tableBottomRef?.current?.scrollIntoView({ behavior: 'auto' })
  }
});
```

Sources: [web/client/src/App.tsx:142-151](), [web/client/src/utils/utils.ts:122-138]()

## WebSocket Communication

Flow management in the UI relies on WebSocket communication with the backend proxy. The main App component establishes and maintains this connection.

```mermaid
flowchart TD
    A["App Component"] -->|"Creates"| B["WebSocket Connection"]
    B -->|"Sends"| C["Message Queue"]
    B -->|"Receives"| D["Message Handler"]
    D -->|"Updates"| E["Flow Manager"]
    D -->|"Updates"| F["Connection Manager"]
    E -->|"Renders"| G["Flow Table"]
    F -->|"Provides info for"| H["Flow Details"]
    
    subgraph "WebSocket Handling"
        B
        C["Pending Message Queue"]
        I["Reconnection Logic"]
        B <--> I
    end
    
    subgraph "Message Processing"
        D
        J["CONN Handler"]
        K["REQUEST Handler"]
        L["RESPONSE Handler"]
        M["BODY Handlers"]
    end
```

Sources: [web/client/src/App.tsx:72-178](), [web/client/src/App.tsx:180-190]()

### WebSocket Resilience

The UI implements robust handling of WebSocket connections:

1. **Automatic reconnection**: If the connection is lost, the UI attempts to reconnect with exponential backoff
2. **Message queuing**: Messages to be sent are queued if the connection is down
3. **State management**: WebSocket connection state is reflected in the UI

Sources: [web/client/src/App.tsx:26](), [web/client/src/App.tsx:72-112]()

## Performance Considerations

Several techniques are used to maintain UI performance with large numbers of flows:

1. **Limited history**: The `FlowManager` caps the number of flows to prevent excessive memory usage
2. **Efficient lookups**: Flows are stored in both an array and a map for different access patterns
3. **Lazy filtering**: Filter expressions are evaluated with a delay to prevent UI freezing
4. **Component optimization**: The `FlowPreview` component uses `shouldComponentUpdate` to minimize rendering

Sources: [web/client/src/utils/flow.ts:302](), [web/client/src/utils/flow.ts:310-318](), [web/client/src/containers/FlowPreview.tsx:12-17]()

## Configuration Persistence

User preferences for flow viewing are persisted using the browser's localStorage:

| Setting                         | Purpose                                   |
|---------------------------------|-------------------------------------------|
| configViewFlowTab               | Last selected tab in flow detail view     |
| configViewFlowResponseBodyLineBreak | Line wrapping in response body        |
| configViewFlowRequestBodyTab    | Last selected tab in request body view    |

Sources: [web/client/src/utils/config.ts:21-45]()

## Summary

The Flow Management system in go-mitmproxy's UI provides a comprehensive interface for viewing, searching, and analyzing HTTP traffic. It combines:

1. Efficient data structures for storing and retrieving flows
2. Real-time updates via WebSocket communication 
3. Flexible filtering and search capabilities
4. Detailed visualization of HTTP requests and responses
5. Performance optimizations for handling large volumes of traffic

This system allows users to effectively monitor and inspect network traffic flowing through the proxy, forming the foundation for other features like breakpoints and traffic modification.

---

# Page: Breakpoint and Interception

# Breakpoint and Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/client/src/App.tsx](web/client/src/App.tsx)
- [web/client/src/components/Resizer.tsx](web/client/src/components/Resizer.tsx)
- [web/client/src/containers/BreakPoint.tsx](web/client/src/containers/BreakPoint.tsx)
- [web/client/src/containers/EditFlow.tsx](web/client/src/containers/EditFlow.tsx)
- [web/client/src/containers/FlowPreview.tsx](web/client/src/containers/FlowPreview.tsx)
- [web/client/src/containers/ViewFlow.tsx](web/client/src/containers/ViewFlow.tsx)
- [web/client/src/utils/config.ts](web/client/src/utils/config.ts)
- [web/client/src/utils/connection.ts](web/client/src/utils/connection.ts)
- [web/client/src/utils/filter.ts](web/client/src/utils/filter.ts)
- [web/client/src/utils/filterRuleParser.js](web/client/src/utils/filterRuleParser.js)

</details>



This document details the breakpoint and interception functionality in go-mitmproxy, which allows users to pause HTTP/HTTPS traffic at specified points for inspection and modification. For information about general proxy flow handling, see [Request and Response Flow](#2.3).

## Overview

The breakpoint and interception system allows users to define rules that determine which HTTP requests or responses will be paused for manual inspection and potential modification. When traffic matches a breakpoint rule, the proxy stops the request or response flow, allowing the user to examine the content, make changes, and decide whether to continue, modify, or drop the traffic.

The system consists of two main parts:
1. **Breakpoint Configuration** - Define rules that determine which traffic to intercept
2. **Interception Process** - The mechanism for viewing, editing, and controlling intercepted traffic

Sources: [web/client/src/containers/BreakPoint.tsx:1-94](), [web/client/src/containers/EditFlow.tsx:1-195]()

## Breakpoint Configuration

Breakpoints are configured through the BreakPoint component in the web interface, which allows users to set rules determining which requests or responses to intercept.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "BreakPoint Component" as bpComp
    participant "Local Storage" as localStorage
    participant "Proxy Server" as server
    
    user->>bpComp: Click "BreakPoint" button
    bpComp->>bpComp: Open modal dialog
    user->>bpComp: Configure rule (Method, URL, Action)
    user->>bpComp: Click "Save"
    bpComp->>localStorage: Store rule configuration
    bpComp->>server: Send breakpoint rules via WebSocket
    server->>server: Apply rules to traffic
```

Sources: [web/client/src/containers/BreakPoint.tsx:1-94](), [web/client/src/utils/config.ts:47-72]()

### Breakpoint Rule Options

The following options are available when configuring breakpoint rules:

| Option | Description | Available Values |
|--------|-------------|------------------|
| Method | HTTP method to match | ALL, GET, POST, PUT, DELETE |
| URL    | URL pattern to match | Text string (partial matching) |
| Action | When to intercept traffic | Request (1), Response (2), Both (3) |

The breakpoint configuration is stored in the browser's local storage and is persisted between sessions. When a rule is created or modified, it is immediately sent to the proxy server via WebSocket and applied to incoming traffic.

Sources: [web/client/src/containers/BreakPoint.tsx:10-38](), [web/client/src/utils/config.ts:47-72]()

## Interception Process

When HTTP traffic matches a breakpoint rule, the flow is marked for interception and the UI visually indicates this state.

```mermaid
flowchart TD
    subgraph "Backend"
        A["Proxy Server"] --> B{"Match\nBreakpoint Rule?"}
        B -->|"Yes"| C["Flag Flow as waitIntercept"]
        B -->|"No"| D["Process normally"]
        C --> E["Send to client via WebSocket"]
    end
    
    subgraph "Frontend"
        E --> F["App Component"]
        F --> G["Flow highlighted in table"]
        G --> H["User clicks flow"]
        H --> I["ViewFlow Component"]
        I --> J["EditFlow Component"]
        J --> K{"User Action"}
        K -->|"Edit"| L["Show editor"]
        K -->|"Continue"| M["Send continue message"]
        K -->|"Drop"| N["Send drop message"]
        L --> O["User edits request/response"]
        O --> P["Save changes"]
        P --> M
        M --> Q["Resume flow processing"]
        N --> R["Terminate flow"]
    end
```

Sources: [web/client/src/App.tsx:122-176](), [web/client/src/containers/EditFlow.tsx:147-164](), [web/client/src/containers/FlowPreview.tsx:11-46]()

### Intercepted Flow States

An intercepted flow can have the following states in the UI:

| State | Visual Indicator | Description |
|-------|------------------|-------------|
| Normal | Standard row | Flow processed normally |
| Waiting for interception | Yellow background | Flow paused, waiting for user action |
| Selected | Blue background | Flow currently being viewed/edited |
| Warning | Red background | Flow with error or warning condition |

Sources: [web/client/src/containers/FlowPreview.tsx:21-29]()

## Editing Intercepted Traffic

When a flow is intercepted, the EditFlow component provides interfaces for inspecting and modifying the request or response.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "EditFlow" as editFlow
    participant "Modal Editor" as modal
    participant "Proxy Server" as server
    
    user->>editFlow: Click "Edit" button
    editFlow->>modal: Open edit modal
    alt Request intercepted
        modal->>modal: Display request content
        user->>modal: Modify request (method, URL, headers, body)
    else Response intercepted
        modal->>modal: Display response content
        user->>modal: Modify response (status code, headers, body)
    end
    user->>modal: Click "Save"
    modal->>editFlow: Return modified content
    editFlow->>server: Send modified content via WebSocket
    server->>server: Continue with modified flow
```

Sources: [web/client/src/containers/EditFlow.tsx:97-192](), [web/client/src/containers/ViewFlow.tsx:193-215]()

### Edit Flow Actions

When a flow is intercepted, the following actions are available:

| Action | Description |
|--------|-------------|
| Edit | Open a modal to modify the request or response |
| Continue | Allow the flow to proceed without changes |
| Drop | Terminate the flow without sending to server/client |

The edit modal provides a text area for editing the raw content of requests and responses, including:
- For requests: HTTP method, URL, headers, and body
- For responses: Status code, headers, and body

Sources: [web/client/src/containers/EditFlow.tsx:147-164]()

## Breakpoint System Architecture

The following diagram shows how the breakpoint and interception components integrate with the overall architecture of go-mitmproxy:

```mermaid
classDiagram
    class App {
        -flowMgr: FlowManager
        -connMgr: ConnectionManager
        -ws: WebSocket
        +wsSend(msg)
        +handleBreakPointRules(rules)
    }
    
    class BreakPoint {
        -rule: IBreakPointRule
        -haveRules: boolean
        +onSave(rules)
        +handleSave()
    }
    
    class EditFlow {
        -flow: Flow
        -show: boolean
        -content: string
        +handleShow()
        +handleSave()
        +stringifyRequest(request)
        +parseRequest(content)
    }
    
    class ViewFlow {
        -flow: Flow
        +onClose()
        +onMessage(msg)
    }
    
    class IBreakPointRule {
        +method: string
        +url: string
        +action: number
    }
    
    class configBreakPointRule {
        +get()
        +set(value)
    }
    
    App --> BreakPoint: displays
    App --> ViewFlow: displays
    ViewFlow --> EditFlow: contains
    BreakPoint ..> IBreakPointRule: creates
    BreakPoint ..> configBreakPointRule: uses
    EditFlow ..> SendMessageType: uses
```

Sources: [web/client/src/App.tsx:31-86](), [web/client/src/containers/BreakPoint.tsx:9-91](), [web/client/src/containers/EditFlow.tsx:97-192](), [web/client/src/utils/config.ts:47-72]()

## WebSocket Communication for Breakpoints

The breakpoint system relies on WebSocket communication between the web interface and the proxy server:

```mermaid
sequenceDiagram
    participant "Frontend" as fe
    participant "WebSocket" as ws
    participant "Backend" as be
    
    fe->>ws: Send breakpoint rules
    Note over ws: MessageType.CHANGE_BREAK_POINT_RULES
    ws->>be: Apply rules to traffic
    
    be->>ws: Flag intercepted flow
    Note over ws: MessageType.REQUEST or MessageType.RESPONSE with intercept flag
    ws->>fe: Display as intercepted
    
    fe->>ws: Send edited content
    Note over ws: MessageType.CHANGE_REQUEST or MessageType.CHANGE_RESPONSE
    ws->>be: Apply changes and continue flow
    
    fe->>ws: Send continue command
    Note over ws: MessageType.CHANGE_REQUEST or MessageType.CHANGE_RESPONSE without modification
    ws->>be: Continue flow processing
    
    fe->>ws: Send drop command
    Note over ws: MessageType.DROP_REQUEST or MessageType.DROP_RESPONSE
    ws->>be: Terminate flow
```

Sources: [web/client/src/App.tsx:180-190](), [web/client/src/containers/EditFlow.tsx:153-163]()

## Usage Example

To use the breakpoint and interception feature:

1. Click the "BreakPoint" button in the top toolbar
2. Configure a rule:
   - Select an HTTP method (or ALL)
   - Enter a URL pattern to match
   - Choose whether to intercept requests, responses, or both
3. Click "Save" to apply the rule
4. When matching traffic is detected, it will be highlighted in the flow table
5. Click on the highlighted flow to inspect it
6. Use the "Edit", "Continue", or "Drop" buttons to control the flow
7. If editing, make your changes in the modal and click "Save" to apply them

When breakpoints are active, the "BreakPoint" button will appear green to indicate that breakpoint rules are in effect.

Sources: [web/client/src/containers/BreakPoint.tsx:40-90](), [web/client/src/containers/EditFlow.tsx:147-164]()

## Implementation Details

The breakpoint system is implemented with several key components:

1. **BreakPoint Component**: Manages the UI for configuring rules
2. **EditFlow Component**: Provides the interface for modifying intercepted traffic
3. **App Component**: Central component that manages WebSocket communication and flow state
4. **Config Storage**: Manages breakpoint rule persistence in local storage
5. **Flow Preview**: Displays visual indicators for intercepted flows

When a flow is intercepted, the `waitIntercept` flag is set, causing the flow to be highlighted in the UI and making the action buttons (Edit, Continue, Drop) visible. The user's actions are translated into WebSocket messages that instruct the proxy server how to proceed with the intercepted traffic.

Sources: [web/client/src/App.tsx:122-176](), [web/client/src/containers/BreakPoint.tsx:1-94](), [web/client/src/containers/EditFlow.tsx:1-195](), [web/client/src/utils/config.ts:47-72]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)
- [cmd/go-mitmproxy/config.go](cmd/go-mitmproxy/config.go)
- [cmd/go-mitmproxy/main.go](cmd/go-mitmproxy/main.go)
- [cmd/go-mitmproxy/utils.go](cmd/go-mitmproxy/utils.go)

</details>



This document covers the command-line interface for the go-mitmproxy, explaining how to install, configure, and run the proxy through command-line parameters. For information about extending the proxy functionality through custom code, see [Addon System](#3).

## Installation and Basic Usage

go-mitmproxy can be easily installed using Go's package management:

```bash
go install github.com/lqqyt2423/go-mitmproxy/cmd/go-mitmproxy@latest
```

After installation, you can start the proxy with default settings by simply running:

```bash
go-mitmproxy
```

This will start the HTTP proxy server on port 9080 and the web interface on port 9081.

Sources: [README.md:25-39]()

## Command Flow

The following diagram illustrates how user commands are processed by the CLI system:

```mermaid
flowchart TD
    User["User"] --> CMD["Command Line Input"]
    CMD --> FlagParser["Flag Parser (Go flag package)"]
    FlagParser --> LoadConfig["loadConfig()"]
    LoadConfig --> CLIConfig["CLI Config"]
    LoadConfig --> ConfigFile["JSON Config File (optional)"]
    ConfigFile --> MergeConfigs["mergeConfigs()"]
    CLIConfig --> MergeConfigs
    MergeConfigs --> FinalConfig["Final Config"]
    FinalConfig --> ProxyInit["NewProxy() Initialization"]
    ProxyInit --> AddAddons["Add Addons based on Config"]
    AddAddons --> ProxyStart["Start Proxy Server"]
```

Sources: [cmd/go-mitmproxy/main.go:40-127](), [cmd/go-mitmproxy/config.go:11-104]()

## Command-Line Options

The following table provides a comprehensive list of command-line options available in go-mitmproxy:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `-addr` | string | ":9080" | Proxy listen address |
| `-allow_hosts` | []string | - | List of hosts to intercept (whitelist) |
| `-cert_path` | string | - | Path for certificate files |
| `-debug` | int | 0 | Debug mode: 1 - print debug logs, 2 - show debug source |
| `-f` | string | - | Path to JSON configuration file |
| `-ignore_hosts` | []string | - | List of hosts to ignore (blacklist) |
| `-map_local` | string | - | Path to map local config file |
| `-map_remote` | string | - | Path to map remote config file |
| `-proxyauth` | string | - | Enable proxy authentication |
| `-ssl_insecure` | bool | false | Skip verification of upstream SSL/TLS certificates |
| `-upstream` | string | - | Upstream proxy URL |
| `-upstream_cert` | bool | true | Connect to upstream server for certificate details |
| `-version` | bool | false | Show go-mitmproxy version |
| `-web_addr` | string | ":9081" | Web interface listen address |

Sources: [README.md:45-81](), [cmd/go-mitmproxy/main.go:17-36](), [cmd/go-mitmproxy/config.go:20-42]()

## Configuration Structure

This diagram shows the relationship between configuration components and how they initialize the proxy system:

```mermaid
classDiagram
    class Config {
        +version bool
        +Addr string
        +WebAddr string
        +SslInsecure bool
        +IgnoreHosts []string
        +AllowHosts []string
        +CertPath string
        +Debug int
        +Dump string
        +DumpLevel int
        +Upstream string
        +UpstreamCert bool
        +MapRemote string
        +MapLocal string
        +filename string
        +ProxyAuth string
    }
    
    class Options {
        +Debug int
        +Addr string
        +StreamLargeBodies int64
        +SslInsecure bool
        +CaRootPath string
        +NewCaFunc func()
        +Upstream string
    }
    
    class ProxySystem {
        +Options *Options
        +Addons []Addon
    }
    
    Config --> Options : Converted to
    Options --> ProxySystem : Initializes
```

Sources: [cmd/go-mitmproxy/main.go:17-36](), [cmd/go-mitmproxy/main.go:57-64]()

## Using Configuration Files

In addition to command-line flags, you can configure go-mitmproxy using a JSON configuration file specified with the `-f` flag. This approach is useful for complex configurations that would be unwieldy to specify on the command line.

The JSON structure should match the `Config` struct fields. Command-line flags always override settings from the configuration file.

Example of a configuration file:

```json
{
  "Addr": ":8080",
  "WebAddr": ":8081",
  "SslInsecure": true,
  "Debug": 1,
  "IgnoreHosts": ["localhost", "example.com"],
  "MapRemote": "/path/to/map_remote.json",
  "UpstreamCert": false
}
```

You can use this configuration file as follows:

```bash
go-mitmproxy -f config.json
```

Sources: [cmd/go-mitmproxy/config.go:11-104]()

## Configuration Loading Process

```mermaid
flowchart TD
    Start["go-mitmproxy command"] --> ParseCLI["Parse CLI flags\n(loadConfigFromCli)"]
    ParseCLI --> CheckFile{"Config file\nspecified?"}
    CheckFile -->|Yes| LoadFile["Load JSON config\n(loadConfigFromFile)"]
    LoadFile --> MergeConfig["Merge configs\n(mergeConfigs)"]
    CheckFile -->|No| UseCLI["Use CLI config only"]
    MergeConfig --> UseFinal["Use final config"]
    UseCLI --> UseFinal
    UseFinal --> CreateOptions["Create proxy Options"]
    CreateOptions --> InitProxy["Initialize proxy\n(NewProxy)"]
```

Sources: [cmd/go-mitmproxy/config.go:89-104](), [cmd/go-mitmproxy/main.go:40-64]()

## Proxy Authentication

go-mitmproxy supports HTTP proxy authentication using the `-proxyauth` flag. The system implements Basic Authentication as per the HTTP specification.

The authentication parameter can be specified in the following formats:

1. Single user: `username:password`
2. Multiple users: `user1:pass1|user2:pass2|user3:pass3`
3. Any credentials: `any` (accepts any username/password combination)

Example:

```bash
go-mitmproxy -proxyauth "admin:secret123"
```

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "go-mitmproxy"
    participant Server as "Target Server"
    
    Client->>Proxy: HTTP Request
    Proxy->>Client: 407 Proxy Authentication Required
    Client->>Proxy: HTTP Request + Proxy-Authorization header
    Note over Proxy: Validate credentials using DefaultBasicAuth
    alt Valid credentials
        Proxy->>Server: Forward Request
        Server->>Proxy: Response
        Proxy->>Client: Forward Response
    else Invalid credentials
        Proxy->>Client: 407 Proxy Authentication Required
    end
```

Sources: [cmd/go-mitmproxy/utils.go:11-63](), [cmd/go-mitmproxy/main.go:94-98]()

## Authentication Implementation

```mermaid
classDiagram
    class DefaultBasicAuth {
        +Auth map[string]string
        +EntryAuth(res ResponseWriter, req *Request) (bool, error)
        -parseRequestAuth(proxyAuth string) bool
    }
    
    class Proxy {
        +SetAuthProxy(fn func(res, req) (bool, error))
    }
    
    DefaultBasicAuth --> Proxy : Provides auth function to
```

Sources: [cmd/go-mitmproxy/utils.go:11-63]()

## Advanced Usage Examples

Here are some common usage patterns for go-mitmproxy:

### 1. Using a Different Port

```bash
go-mitmproxy -addr ":8080" -web_addr ":8081"
```

### 2. Debug Mode

```bash
go-mitmproxy -debug 1
```

### 3. Using with an Upstream Proxy

```bash
go-mitmproxy -upstream "http://upstream-proxy.example.com:3128"
```

### 4. Selective Interception

```bash
go-mitmproxy -allow_hosts "api.example.com" "secure.example.org"
```

Or to ignore specific hosts:

```bash
go-mitmproxy -ignore_hosts "analytics.example.com" "metrics.example.org"
```

### 5. Using Map Remote and Map Local

```bash
go-mitmproxy -map_remote "remote-map.json" -map_local "local-map.json"
```

Sources: [README.md:45-81](), [cmd/go-mitmproxy/main.go:79-124]()

## Configuration and Addon Loading Flow

The following diagram shows how the CLI options influence the loading of addons and the initialization of the proxy system:

```mermaid
flowchart TD
    Config["Configuration"] --> Proxy["Proxy Initialization"]
    Proxy --> InterceptRules["Intercept Rules Setup"]
    Proxy --> UpstreamCert["Upstream Certificate Setup"]
    Proxy --> AuthSetup["Authentication Setup"]
    Proxy --> CoreAddons["Core Addons"]
    CoreAddons --> LogAddon["Log Addon"]
    CoreAddons --> WebAddon["Web Interface Addon"]
    Config --> MapRemote["Map Remote Setup"]
    Config --> MapLocal["Map Local Setup"]
    Config --> Dumper["Dumper Setup"]
    MapRemote --> |"If specified"| AddToProxy["Add to Proxy"]
    MapLocal --> |"If specified"| AddToProxy
    Dumper --> |"If specified"| AddToProxy
    AddToProxy --> StartProxy["Start Proxy"]
```

Sources: [cmd/go-mitmproxy/main.go:77-126]()

## Certificate Management

When you run go-mitmproxy for the first time, it generates a CA certificate and stores it in `~/.mitmproxy/mitmproxy-ca-cert.pem`. For HTTPS interception to work properly, this certificate must be trusted by your client devices.

The certificate path can be customized using the `-cert_path` flag:

```bash
go-mitmproxy -cert_path "/custom/path/to/certificates"
```

To install the certificate on various systems, follow the instructions in the official mitmproxy documentation: [About Certificates](https://docs.mitmproxy.org/stable/concepts-certificates/).

Sources: [README.md:40-42](), [cmd/go-mitmproxy/main.go:57-64]()

## Related Commands

### Checking Version

To display the version of go-mitmproxy:

```bash
go-mitmproxy -version
```

This will print the version number and exit without starting the proxy server.

Sources: [cmd/go-mitmproxy/main.go:71-74]()

## Default Path Configuration

The following table shows important default paths used by go-mitmproxy:

| Path | Description |
|------|-------------|
| `~/.mitmproxy/` | Default directory for certificates and key material |
| `~/.mitmproxy/mitmproxy-ca-cert.pem` | CA certificate file |
| `~/.mitmproxy/mitmproxy-ca.p12` | Certificate and key in PKCS#12 format |

Sources: [README.md:40-42]()

---

# Page: Command Options

# Command Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/go-mitmproxy/config.go](cmd/go-mitmproxy/config.go)
- [cmd/go-mitmproxy/main.go](cmd/go-mitmproxy/main.go)
- [cmd/go-mitmproxy/utils.go](cmd/go-mitmproxy/utils.go)

</details>



This page documents all available command-line options for go-mitmproxy. These options allow you to configure the proxy's behavior, including network settings, certificate handling, traffic interception rules, authentication, and various addon functionalities. For information about using configuration files instead of command-line flags, see [Configuration Files](#5.2).

## Command-line Flags Overview

go-mitmproxy offers a comprehensive set of command-line flags to control its behavior. These options can be specified when launching the proxy from the command line.

```mermaid
graph TD
    A["Command Line Options"] --> B["Network Configuration"]
    A --> C["SSL/TLS Settings"]
    A --> D["Debugging Options"]
    A --> E["Traffic Filtering"]
    A --> F["Output & Logging"]
    A --> G["Addon Configuration"]
    A --> H["Authentication"]
    
    B --> B1["Listen Addresses"]
    B --> B2["Upstream Proxy"]
    
    C --> C1["Certificate Path"]
    C --> C2["SSL Verification"]
    C --> C3["Upstream Cert Handling"]
    
    D --> D1["Debug Levels"]
    
    E --> E1["Host Filtering"]
    
    F --> F1["Traffic Dumping"]
    
    G --> G1["Map Remote"]
    G --> G2["Map Local"]
    G --> G3["Web Interface"]
    
    H --> H1["Proxy Auth"]
```

Sources: [cmd/go-mitmproxy/config.go:19-42]()

## Basic Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-version` | boolean | `false` | Show go-mitmproxy version |
| `-addr` | string | `:9080` | Proxy listen address |
| `-web_addr` | string | `:9081` | Web interface listen address |
| `-f` | string | `""` | Load configuration from specified file |

The proxy and web interface can be configured to listen on specific addresses and ports. By default, the proxy listens on port 9080, and the web interface on port 9081.

Example usage:
```
./go-mitmproxy -addr :8080 -web_addr :8081
```

Sources: [cmd/go-mitmproxy/config.go:22-24](), [cmd/go-mitmproxy/config.go:36]()

## SSL/TLS Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-ssl_insecure` | boolean | `false` | Do not verify upstream server SSL/TLS certificates |
| `-cert_path` | string | `""` | Path to store and load generated certificates |
| `-upstream_cert` | boolean | `true` | Connect to upstream server to look up certificate details |

The `-ssl_insecure` option is particularly useful when dealing with self-signed certificates or internal servers with invalid certificates. When set to `true`, the proxy will not verify the validity of upstream server certificates.

The `-cert_path` specifies where certificate files are stored. If not specified, certificates are generated in memory.

The `-upstream_cert` option controls whether the proxy connects to the upstream server to obtain certificate details. When set to `false`, the proxy generates certificates without connecting first.

Example:
```
./go-mitmproxy -ssl_insecure -cert_path ./certs
```

Sources: [cmd/go-mitmproxy/config.go:24-25](), [cmd/go-mitmproxy/config.go:28](), [cmd/go-mitmproxy/config.go:33](), [cmd/go-mitmproxy/main.go:89-92]()

## Debug Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-debug` | int | `0` | Debug mode: 0 - no debug, 1 - print debug log, 2 - show debug from |

The debug level controls the verbosity of logging:
- Level 0: Only display info, warning, and error messages
- Level 1: Additionally display debug messages
- Level 2: Show debug messages with source file information

Example:
```
./go-mitmproxy -debug 1
```

Sources: [cmd/go-mitmproxy/config.go:29](), [cmd/go-mitmproxy/main.go:43-52]()

## Traffic Filtering

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-ignore_hosts` | array | `[]` | A list of hosts to ignore (can be specified multiple times) |
| `-allow_hosts` | array | `[]` | A list of hosts to allow (can be specified multiple times) |
| `-upstream` | string | `""` | Upstream proxy URL |

The `-ignore_hosts` and `-allow_hosts` options control which traffic should be intercepted. These options can be specified multiple times to add multiple hosts:

```
./go-mitmproxy -ignore_hosts example.com -ignore_hosts api.example.org
```

When `-ignore_hosts` is specified, all hosts except those in the list are intercepted. When `-allow_hosts` is specified, only hosts in the list are intercepted. If both are specified, `-allow_hosts` takes precedence.

The `-upstream` option allows you to chain another proxy:

```
./go-mitmproxy -upstream http://proxy.example.com:8080
```

Sources: [cmd/go-mitmproxy/config.go:26-27](), [cmd/go-mitmproxy/config.go:32](), [cmd/go-mitmproxy/main.go:78-87]()

```mermaid
graph TD
    A["Client Request"] --> B{"Host Filtering"}
    B -->|"Allow/Ignore Rules"| C["Apply Host Rules"]
    C --> D{"Matches Rules?"}
    D -->|"Yes"| E["Intercept Traffic"]
    D -->|"No"| F["Bypass Proxy"]
    E --> G{"Upstream Proxy?"}
    G -->|"Yes"| H["Forward to Upstream Proxy"]
    G -->|"No"| I["Connect Directly"]
```

Sources: [cmd/go-mitmproxy/main.go:78-87]()

## Traffic Dumping

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-dump` | string | `""` | Filename to dump traffic to |
| `-dump_level` | int | `0` | Dump level: 0 - header only, 1 - header + body |

These options allow you to save intercepted traffic to a file for later analysis. The `-dump_level` controls how much information is saved:

- Level 0: Only HTTP headers are saved
- Level 1: Both headers and bodies are saved

Example:
```
./go-mitmproxy -dump traffic.log -dump_level 1
```

Sources: [cmd/go-mitmproxy/config.go:30-31](), [cmd/go-mitmproxy/main.go:121-124]()

## Addon Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-map_remote` | string | `""` | Filename containing map remote rules |
| `-map_local` | string | `""` | Filename containing map local rules |

The `-map_remote` option allows you to specify a file containing rules to redirect requests to different remote servers.

The `-map_local` option allows you to specify a file containing rules to serve local files instead of fetching them from remote servers.

Example:
```
./go-mitmproxy -map_remote map_remote.json -map_local map_local.json
```

Sources: [cmd/go-mitmproxy/config.go:34-35](), [cmd/go-mitmproxy/main.go:103-119]()

## Authentication Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-proxyauth` | string | `""` | Enable proxy authentication |

This option enables proxy authentication, requiring clients to provide credentials. The format is:
- `"username:password"` for a single user
- `"user1:pass1|user2:pass2"` for multiple users
- `"any"` to accept any credentials

Example:
```
./go-mitmproxy -proxyauth "admin:secret|user:password"
```

Sources: [cmd/go-mitmproxy/config.go:38](), [cmd/go-mitmproxy/main.go:94-98](), [cmd/go-mitmproxy/utils.go:11-63]()

## Configuration Flow

The command-line options are processed in a specific order, with some dependencies between them:

```mermaid
flowchart TD
    A["Parse Command-Line Flags"] --> B{"Config File Specified?"}
    B -->|"Yes"| C["Load Config From File"]
    B -->|"No"| E["Use CLI Options Only"]
    C --> D{"File Load Successful?"}
    D -->|"Yes"| F["Merge File Config with CLI Options"]
    D -->|"No"| E
    F --> G["Final Configuration"]
    E --> G
    G --> H["Initialize Proxy"]
    H --> I["Set Debug Level"]
    H --> J["Configure Host Filtering"]
    H --> K["Configure Certificate Handling"]
    H --> L["Set Up Authentication"]
    H --> M["Add Addons"]
    M --> N["Web Interface Addon"]
    M --> O["Map Remote Addon (if specified)"]
    M --> P["Map Local Addon (if specified)"]
    M --> Q["Dumper Addon (if specified)"]
    H --> R["Start Proxy"]
```

Sources: [cmd/go-mitmproxy/config.go:89-104](), [cmd/go-mitmproxy/main.go:40-126]()

## Command-line Options and Proxy Behavior

When launching go-mitmproxy, the command-line options directly influence how the proxy instance is configured and what addons are loaded:

```mermaid
graph TD
    A["Command Line Options"] --> B["Proxy Options Struct"]
    A --> C["Addon Configuration"]
    A --> D["Interception Rules"]
    A --> E["Authentication"]
    
    B --> F["Proxy Instance"]
    C --> G["Addon Initialization"]
    D --> H["Host Filtering"]
    E --> I["Auth Handlers"]
    
    G --> J["Web Interface"]
    G --> K["Map Remote"]
    G --> L["Map Local"]
    G --> M["Traffic Dumper"]
    
    F --> N["Connection Handlers"]
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources: [cmd/go-mitmproxy/main.go:57-64](), [cmd/go-mitmproxy/main.go:78-124]()

## Additional Notes

1. Multiple instances of go-mitmproxy can run on the same machine by specifying different port numbers for `-addr` and `-web_addr`.

2. When using an upstream proxy, all traffic from go-mitmproxy will be forwarded through that proxy, including HTTPS connections.

3. The certificate management options are crucial for proper HTTPS interception. Use `-cert_path` to persist certificates across runs.

4. Debug levels affect both console output and logging verbosity. For production use, it's recommended to keep debug level at 0.

5. Some options require additional configuration files (e.g., `-map_remote` and `-map_local`). Refer to the [Addon System](#3) documentation for details on these file formats.

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/go-mitmproxy/config.go](cmd/go-mitmproxy/config.go)
- [cmd/go-mitmproxy/main.go](cmd/go-mitmproxy/main.go)
- [cmd/go-mitmproxy/utils.go](cmd/go-mitmproxy/utils.go)
- [examples/proxy-auth/main.go](examples/proxy-auth/main.go)
- [proxy/helper.go](proxy/helper.go)
- [proxy/proxy.go](proxy/proxy.go)

</details>



This document describes how to use configuration files with go-mitmproxy to provide persistent proxy configuration. For information about command-line options, see [Command Options](#5.1).

## Overview of Configuration Files

go-mitmproxy supports multiple types of configuration files:

1. **Main Configuration File** - Contains general proxy settings
2. **Map Remote Configuration** - Defines URL mapping rules for remote resources
3. **Map Local Configuration** - Specifies how to serve local files for certain requests

```mermaid
graph TD
    subgraph "Configuration Files"
        MainConfig["Main Config File"]
        MapRemoteConfig["Map Remote Config"]
        MapLocalConfig["Map Local Config"]
    end
    
    subgraph "go-mitmproxy"
        ProxyCore["proxy.Proxy"]
        MapRemoteAddon["addon.MapRemote"]
        MapLocalAddon["addon.MapLocal"]
    end
    
    MainConfig -->|"loadConfigFromFile()"| ProxyCore
    MapRemoteConfig -->|"NewMapRemoteFromFile()"| MapRemoteAddon
    MapLocalConfig -->|"NewMapLocalFromFile()"| MapLocalAddon
    
    ProxyCore -->|"AddAddon()"| MapRemoteAddon
    ProxyCore -->|"AddAddon()"| MapLocalAddon
```

Sources: [cmd/go-mitmproxy/config.go:11-17](), [cmd/go-mitmproxy/main.go:101-119]()

## Main Configuration File

The main configuration file contains the same settings that can be specified via command-line options. To use a configuration file, specify it with the `-f` flag:

```
go-mitmproxy -f config.json
```

### File Format

The main configuration file uses JSON format. The structure mirrors the `Config` struct in the codebase.

```mermaid
classDiagram
    class Config {
        Addr: string
        WebAddr: string
        SslInsecure: bool
        IgnoreHosts: string[]
        AllowHosts: string[]
        CertPath: string
        Debug: int
        Dump: string
        DumpLevel: int
        Upstream: string
        UpstreamCert: bool
        MapRemote: string
        MapLocal: string
        ProxyAuth: string
    }
```

Sources: [cmd/go-mitmproxy/main.go:17-38](), [cmd/go-mitmproxy/config.go:11-17]()

### Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `Addr` | string | ":9080" | Proxy listen address |
| `WebAddr` | string | ":9081" | Web interface listen address |
| `SslInsecure` | boolean | false | Don't verify upstream server SSL/TLS certificates |
| `IgnoreHosts` | string[] | [] | List of hosts to ignore |
| `AllowHosts` | string[] | [] | List of hosts to allow (takes precedence over ignore) |
| `CertPath` | string | "" | Path where certificate files are generated |
| `Debug` | int | 0 | Debug level (0=off, 1=debug logs, 2=debug with caller info) |
| `Dump` | string | "" | Filename for traffic dumps |
| `DumpLevel` | int | 0 | Detail level for dumps (0=headers only, 1=headers+body) |
| `Upstream` | string | "" | Upstream proxy URL |
| `UpstreamCert` | boolean | true | Connect to upstream server for certificate details |
| `MapRemote` | string | "" | Path to map remote configuration file |
| `MapLocal` | string | "" | Path to map local configuration file |
| `ProxyAuth` | string | "" | Proxy authentication credentials |

Sources: [cmd/go-mitmproxy/main.go:17-38](), [cmd/go-mitmproxy/config.go:22-38]()

### Example Configuration File

```json
{
  "Addr": ":8080",
  "WebAddr": ":8081",
  "SslInsecure": true,
  "IgnoreHosts": ["example.com", "*.google.com"],
  "CertPath": "/path/to/certs",
  "Debug": 1,
  "Upstream": "http://upstream-proxy:3128",
  "MapRemote": "map_remote.json",
  "MapLocal": "map_local.json",
  "ProxyAuth": "user1:pass1|user2:pass2"
}
```

## Configuration Precedence

When both a configuration file and command-line arguments are provided, command-line arguments take precedence over the file configuration. This allows you to maintain a base configuration file while overriding specific options as needed.

```mermaid
flowchart TD
    Start["Start go-mitmproxy"] -->|"-f config.json"| LoadFile["Load config from file"]
    Start -->|"CLI arguments"| LoadCLI["Load config from CLI"]
    LoadFile --> MergeConfig["Merge configurations"]
    LoadCLI --> MergeConfig
    MergeConfig --> SetupProxy["Setup proxy with final config"]
    
    subgraph "Configuration Precedence"
        direction LR
        CLIConfig["CLI Arguments"] -->|"Takes precedence"| FileConfig["File Configuration"]
    end
```

Sources: [cmd/go-mitmproxy/config.go:44-86](), [cmd/go-mitmproxy/config.go:89-104]()

## Map Remote Configuration

The Map Remote configuration file defines rules for redirecting requests from one URL to another. This is useful for testing different API endpoints or mocking responses.

When specified in the main configuration (via the `MapRemote` option), the proxy loads this file using `addon.NewMapRemoteFromFile()`.

### File Format

The Map Remote configuration file also uses JSON format. Each entry maps a source URL pattern to a target URL.

Example Map Remote configuration:

```json
[
  {
    "pattern": "^https://api\\.example\\.com/v1/",
    "target": "https://staging-api.example.com/v1/"
  },
  {
    "pattern": "^https://api\\.example\\.com/v2/user/([^/]+)",
    "target": "https://user-service.example.com/api/user/$1"
  }
]
```

Sources: [cmd/go-mitmproxy/main.go:103-110]()

## Map Local Configuration

The Map Local configuration allows you to serve local files instead of forwarding requests to remote servers. This is particularly useful for frontend development or testing with mock data.

When specified in the main configuration (via the `MapLocal` option), the proxy loads this file using `addon.NewMapLocalFromFile()`.

### File Format

The Map Local configuration file uses JSON format as well. Each entry maps a URL pattern to a local file path.

Example Map Local configuration:

```json
[
  {
    "pattern": "^https://example\\.com/assets/main\\.js$",
    "target": "/path/to/local/main.js"
  },
  {
    "pattern": "^https://api\\.example\\.com/data/users$",
    "target": "/path/to/mock/users.json"
  }
]
```

Sources: [cmd/go-mitmproxy/main.go:112-119]()

## Authentication Configuration

The proxy can require authentication using the `ProxyAuth` setting in the configuration file. This setting supports multiple formats:

1. Single user: `"username:password"`
2. Multiple users: `"user1:pass1|user2:pass2"`
3. Any credentials: `"any"`

When authentication is enabled, clients must provide valid credentials using the `Proxy-Authorization` header with Basic authentication.

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "go-mitmproxy"
    
    Client->>Proxy: HTTP Request
    Proxy->>Proxy: Check for Proxy-Authorization header
    
    alt No auth or invalid auth
        Proxy->>Client: 407 Proxy Authentication Required
        Client->>Proxy: Request with Proxy-Authorization header
        Proxy->>Proxy: Validate credentials against ProxyAuth config
    end
    
    alt Valid credentials
        Proxy->>Proxy: Process request normally
        Proxy->>Client: HTTP Response
    else Invalid credentials
        Proxy->>Client: 407 Proxy Authentication Required
    end
```

Sources: [cmd/go-mitmproxy/main.go:94-98](), [cmd/go-mitmproxy/utils.go:11-63](), [examples/proxy-auth/main.go:12-50]()

## Configuration Loading Process

When go-mitmproxy starts, it follows this process to load the configuration:

1. Parse command-line arguments
2. Check if a configuration file is specified with `-f`
3. If a file is specified, load the file configuration
4. Merge the file configuration with command-line arguments, with CLI taking precedence
5. Initialize the proxy with the merged configuration
6. Load additional configuration files (Map Remote, Map Local) if specified

```mermaid
flowchart TD
    Start["Start go-mitmproxy"] --> ParseCLI["Parse command-line arguments"]
    ParseCLI --> CheckFile{"Config file specified?"}
    CheckFile -->|"Yes"| LoadFile["Load configuration from file"]
    CheckFile -->|"No"| InitProxy["Initialize proxy with CLI config"]
    LoadFile --> MergeConfig["Merge file and CLI configurations"]
    MergeConfig --> InitProxy
    InitProxy --> CheckMapRemote{"MapRemote specified?"}
    CheckMapRemote -->|"Yes"| LoadMapRemote["Load Map Remote configuration"]
    CheckMapRemote -->|"No"| CheckMapLocal
    LoadMapRemote --> CheckMapLocal{"MapLocal specified?"}
    CheckMapLocal -->|"Yes"| LoadMapLocal["Load Map Local configuration"]
    CheckMapLocal -->|"No"| StartProxy
    LoadMapLocal --> StartProxy["Start proxy"]
```

Sources: [cmd/go-mitmproxy/config.go:89-104](), [cmd/go-mitmproxy/main.go:40-126]()

## Relationship with Proxy Options

The configuration from files and command-line arguments ultimately populates a `proxy.Options` struct that is used to initialize the proxy. Not all configuration options from the `Config` struct are passed directly to `proxy.Options` - some are used to set up addons or other proxy behaviors.

```mermaid
classDiagram
    class Config {
        Addr: string
        WebAddr: string
        SslInsecure: bool
        IgnoreHosts: string[]
        AllowHosts: string[]
        CertPath: string
        Debug: int
        Dump: string
        DumpLevel: int
        Upstream: string
        UpstreamCert: bool
        MapRemote: string
        MapLocal: string
        ProxyAuth: string
    }
    
    class Options {
        Debug: int
        Addr: string
        StreamLargeBodies: int64
        SslInsecure: bool
        CaRootPath: string
        NewCaFunc: func()
        Upstream: string
    }
    
    Config --> Options : "Populates"
```

Sources: [proxy/proxy.go:16-24](), [cmd/go-mitmproxy/main.go:57-64]()

## Best Practices

1. **Create a base configuration file** for settings that rarely change
2. **Override specific options via command line** for temporary changes
3. **Use separate files for Map Remote and Map Local** rules to keep configurations clean and maintainable
4. **Version control your configuration files** to track changes over time
5. **Use comments in your workflow scripts** to document the purpose of specific configurations

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This document provides essential information for developers who want to contribute to the go-mitmproxy project. It covers environment setup, building from source, testing procedures, debugging techniques, and contribution workflow. For user documentation, see [Overview](#1).

## Setting Up Development Environment

### Prerequisites

Before you begin working with go-mitmproxy, ensure you have the following installed:

- Go 1.22 or higher (as specified in [go.mod:3]())
- Git for version control
- Make (optional, for using Makefile commands)

### Getting the Source Code

1. Clone the repository:
   ```bash
   git clone https://github.com/lqqyt2423/go-mitmproxy.git
   cd go-mitmproxy
   ```

2. Install dependencies:
   ```bash
   go mod download
   ```

Sources: [go.mod:1-24](), [README.md:26-29]()

## Project Structure

The repository is organized into several key directories:

```mermaid
graph TD
    Root["go-mitmproxy/"] --> Cmd["cmd/"]
    Root --> Proxy["proxy/"]
    Root --> Cert["cert/"]
    Root --> Examples["examples/"]
    
    Cmd --> MitmproxyCmd["go-mitmproxy/: Main application"]
    Cmd --> DummycertCmd["dummycert/: Certificate utility"]
    
    Proxy --> CoreFiles["Core Files:
    - proxy.go: Main proxy implementation
    - options.go: Configuration options
    - addon.go: Plugin interface
    - flow.go: HTTP(S) flow representation
    - client_conn.go: Client connection handling
    - server_conn.go: Server connection handling"]
    
    Examples --> ExampleFiles["Example Addons:
    - Various addon implementations
    - Usage examples"]
```

Sources: [README.md:5-14](), [Makefile:1-14]()

## Building from Source

### Using Makefile

The project includes a Makefile that simplifies common development tasks:

| Command | Description |
|---------|-------------|
| `make mitmproxy` | Build the main proxy application |
| `make dummycert` | Build the certificate generation tool |
| `make clean` | Remove build artifacts |
| `make test` | Run tests |
| `make dev` | Run in development mode |

Sources: [Makefile:1-23]()

### Manual Building

If you prefer not to use Make, you can build directly with Go commands:

```bash
# Build the main application
go build -o go-mitmproxy cmd/go-mitmproxy/*.go

# Run in development mode
go run $(ls cmd/go-mitmproxy/*.go | grep -v _test.go)
```

Sources: [Makefile:4-5](), [Makefile:21-23]()

## Testing and Debugging

### Running Tests

```bash
# Run all tests
make test

# Or directly with Go
go test ./... -v

# Run tests with race detection
go test ./... -v -race

# Force tests to run without using cache
go test ./... -v -count=1
```

The test comments in the Makefile provide useful options for debugging tests, such as adding `-race` to check for data races.

Sources: [Makefile:15-19]()

### Debug Mode

go-mitmproxy supports different debug levels that can be set via command line options:

```bash
# Level 1: Print debug logs
go-mitmproxy -debug 1

# Level 2: Show detailed debug information
go-mitmproxy -debug 2
```

These debug levels can also be set programmatically through the `Options` struct:

```go
opts := &proxy.Options{
    Addr:  ":9080",
    Debug: 1, // Enable debug logging
}
```

Sources: [README.md:52-60]()

## Understanding the Request/Response Flow

To effectively develop for go-mitmproxy, it's essential to understand how requests and responses flow through the system and where addon hooks are called:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "Proxy Core"
    participant Addons as "Addons"
    participant Server as "Target Server"
    
    Client->>Proxy: HTTP(S) Request
    Proxy->>Addons: ClientConnected
    
    alt HTTPS Connection
        Client->>Proxy: CONNECT Request
        alt Should Intercept?
            Proxy->>Client: TLS Handshake
            Proxy->>Server: TLS Handshake
            Proxy->>Addons: TlsEstablishedServer
        end
    end
    
    Proxy->>Addons: Requestheaders
    Proxy->>Addons: Request
    
    alt Modified by Addon?
        Addons->>Proxy: Modified Request
    end
    
    Proxy->>Addons: ServerConnected
    Proxy->>Server: Forward Request
    Server->>Proxy: HTTP Response
    
    Proxy->>Addons: Responseheaders
    Proxy->>Addons: Response
    
    alt Modified by Addon?
        Addons->>Proxy: Modified Response
    end
    
    Proxy->>Client: Forward Response
    
    Client->>Proxy: Close Connection
    Proxy->>Addons: ClientDisconnected
    Proxy->>Server: Close Connection
    Proxy->>Addons: ServerDisconnected
```

Sources: [README.md:117-152]()

## Addon Development

go-mitmproxy can be extended through addons. An addon is a Go struct that implements the `Addon` interface.

### The Addon Interface

The Addon interface defines methods that are called at various stages of request/response processing:

```go
type Addon interface {
    // A client has connected to mitmproxy
    ClientConnected(*ClientConn)

    // A client connection has been closed
    ClientDisconnected(*ClientConn)

    // Mitmproxy has connected to a server
    ServerConnected(*ConnContext)

    // A server connection has been closed
    ServerDisconnected(*ConnContext)

    // The TLS handshake with the server has been completed
    TlsEstablishedServer(*ConnContext)

    // HTTP request headers were successfully read
    Requestheaders(*Flow)

    // The full HTTP request has been read
    Request(*Flow)

    // HTTP response headers were successfully read
    Responseheaders(*Flow)

    // The full HTTP response has been read
    Response(*Flow)

    // Stream request body modifier
    StreamRequestModifier(*Flow, io.Reader) io.Reader

    // Stream response body modifier
    StreamResponseModifier(*Flow, io.Reader) io.Reader
}
```

For more detailed information on creating custom addons, see [Creating Custom Addons](#3.3).

Sources: [README.md:117-152]()

### Implementing a Basic Addon

The following diagram shows the typical process for creating and implementing an addon:

```mermaid
graph TD
    A["Define Addon Struct"] --> B["Implement Required Interface Methods"]
    B --> C["Register Addon with Proxy"]
    C --> D["Test Addon Functionality"]
```

Here's a simple example of an addon implementation:

```go
package main

import (
    "log"
    "github.com/lqqyt2423/go-mitmproxy/proxy"
)

// LoggingAddon logs information about requests
type LoggingAddon struct {
    proxy.BaseAddon // Embed BaseAddon for empty implementations
}

// Request is called when a complete HTTP request has been read
func (a *LoggingAddon) Request(f *proxy.Flow) {
    log.Printf("Request: %s %s", f.Request.Method, f.Request.URL)
}

// Response is called when a complete HTTP response has been read
func (a *LoggingAddon) Response(f *proxy.Flow) {
    log.Printf("Response: %d from %s", 
               f.Response.StatusCode, f.Request.URL)
}

func main() {
    opts := &proxy.Options{Addr: ":9080"}

    p, err := proxy.NewProxy(opts)
    if err != nil {
        log.Fatal(err)
    }

    // Register the addon
    p.AddAddon(&LoggingAddon{})

    log.Fatal(p.Start())
}
```

Sources: [README.md:84-109](), [README.md:111-152]()

## Cross-Compilation and Distribution

go-mitmproxy uses GoReleaser for creating distributable packages for multiple platforms.

### Build Targets

The project is configured to build for:
- Linux
- Windows
- macOS

### Manual Cross-Compilation

You can manually build for different platforms using:

```bash
# For Linux
GOOS=linux GOARCH=amd64 go build -o go-mitmproxy-linux cmd/go-mitmproxy/*.go

# For Windows
GOOS=windows GOARCH=amd64 go build -o go-mitmproxy.exe cmd/go-mitmproxy/*.go

# For macOS
GOOS=darwin GOARCH=amd64 go build -o go-mitmproxy-mac cmd/go-mitmproxy/*.go
```

Sources: [.goreleaser.yml:9-16]()

### Automated Releases

The project uses GitHub Actions to automatically build and create releases when a tag with the format `v*.*.*` is pushed:

```mermaid
flowchart LR
    A["Push Git Tag (v*.*.*)"] --> B["GitHub Action Triggered"]
    B --> C["GoReleaser Builds Binaries"]
    C --> D["Release Published to GitHub"]
```

Sources: [.github/workflows/release.yml:1-29](), [.goreleaser.yml:1-34]()

## Contribution Workflow

The recommended workflow for contributing to go-mitmproxy:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Your Fork"]
    B --> C["Create Feature Branch"]
    C --> D["Implement Changes"]
    D --> E["Run Tests"]
    E -->|Tests Pass| F["Commit Changes"]
    E -->|Tests Fail| D
    F --> G["Push to Your Fork"]
    G --> H["Create Pull Request"]
    H --> I["Address Review Feedback"]
    I --> J["Changes Merged"]
```

Sources: [.github/workflows/release.yml:1-29]()

## Troubleshooting Common Issues

### Certificate Issues

If you encounter certificate-related problems:

1. Check that certificate files exist in `~/.mitmproxy/`
2. Ensure your application has permissions to access these files
3. For testing without certificate validation, use the `-ssl_insecure` flag

### Dependency Issues

If you encounter dependency-related issues:

1. Ensure your Go version matches the required version (1.22 or higher)
2. Update dependencies with `go get -u ./...`
3. Verify the correct versions are in go.mod and go.sum

Sources: [README.md:41-42](), [README.md:71-72](), [go.mod:1-24](), [go.sum:1-42]()

## Advanced Development Topics

### HTTP/2 Support

go-mitmproxy includes support for HTTP/2. When developing addons that interact with HTTP/2 traffic, note that the Flow object contains the same interfaces regardless of the HTTP version.

### Memory Management

For large response bodies, use the `StreamLargeBodies` option to control when bodies are streamed rather than fully buffered in memory:

```go
opts := &proxy.Options{
    Addr:              ":9080",
    StreamLargeBodies: 1024 * 1024 * 5, // Stream bodies larger than 5MB
}
```

Sources: [README.md:97-100]()

### Logging Best Practices

The project uses the `logrus` package for logging. When adding log statements:

- Use appropriate log levels (Debug, Info, Warn, Error)
- Include relevant context in log messages
- Consider performance implications in high-volume sections of code

Sources: [go.mod:12]()

This Development Guide provides the information needed to effectively contribute to the go-mitmproxy project. For more details on using the proxy as a user, see [Getting Started](#1.3).

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This document provides detailed instructions on how to build go-mitmproxy from source code. For information about installing pre-built releases, see [Getting Started](#1.3).

## Prerequisites

Before building go-mitmproxy from source, ensure you have the following prerequisites installed:

- **Go**: Version 1.22 or later is required (as specified in [go.mod:3]())
- **Git**: For cloning the repository
- **Make** (optional): For simplified build commands

## Getting the Source Code

To get the source code, clone the repository from GitHub:

```bash
git clone https://github.com/lqqyt2423/go-mitmproxy.git
cd go-mitmproxy
```

Sources: [go.mod:1]()

## Build Process Overview

The go-mitmproxy build process compiles the Go source code into executable binaries. The main application code is located in the `cmd/go-mitmproxy` directory.

```mermaid
flowchart TD
    subgraph "Source Code"
        cmd["cmd/go-mitmproxy/*.go"]
        pkg["Internal Packages"]
    end
    
    subgraph "Build Process"
        gb["go build command"]
        make["make command"]
    end
    
    subgraph "Build Artifacts"
        mitmproxy["go-mitmproxy (executable)"]
        dummycert["dummycert (utility)"]
    end
    
    cmd --> gb
    pkg --> gb
    gb --> mitmproxy
    make --> gb
    
    cmd2["cmd/dummycert/main.go"] --> gb2["go build command"]
    gb2 --> dummycert
```

Sources: [Makefile:4-9](), [.goreleaser.yml:12]()

## Building with Make

The project includes a Makefile that simplifies the build process. Using `make` is the recommended method for building go-mitmproxy:

```bash
# Build the main binary
make

# Or specifically
make mitmproxy
```

This will compile the source code and create a `go-mitmproxy` executable in the project root directory.

The Makefile also provides additional targets:

| Make Target | Description |
|-------------|-------------|
| `make mitmproxy` | Builds the main proxy application |
| `make dummycert` | Builds the certificate utility tool |
| `make clean` | Removes build artifacts |
| `make test` | Runs the test suite |
| `make dev` | Runs the application in development mode |

Sources: [Makefile:1-23]()

## Manual Building

If you prefer not to use Make, you can build the application directly using Go commands:

```bash
# Build the main application
go build -o go-mitmproxy cmd/go-mitmproxy/*.go

# Build the certificate utility
go build -o dummycert cmd/dummycert/main.go
```

Sources: [Makefile:5](), [Makefile:9]()

## Project Structure and Build Components

The following diagram illustrates the main components of the go-mitmproxy project and their relationships in the build process:

```mermaid
classDiagram
    class MainPackage {
        cmd/go-mitmproxy/*.go
        Main entry point
    }
    
    class ProxyCore {
        Core proxy implementation
        Request/response handling
    }
    
    class AddonSystem {
        Extension mechanism
        Plugin architecture
    }
    
    class WebInterface {
        Web UI implementation
        WebSocket API
    }
    
    class CertificateManager {
        SSL/TLS certificate handling
        Certificate generation
    }
    
    class DummyCert {
        cmd/dummycert/main.go
        Certificate utility
    }
    
    class Dependencies {
        External libraries
        From go.mod
    }
    
    MainPackage --> ProxyCore : imports
    MainPackage --> AddonSystem : imports
    MainPackage --> WebInterface : imports
    ProxyCore --> CertificateManager : uses
    Dependencies --> MainPackage : required by
    Dependencies --> ProxyCore : required by
    Dependencies --> AddonSystem : required by
    Dependencies --> WebInterface : required by
```

Sources: [go.mod:5-16](), [Makefile:5](), [Makefile:9]()

## Cross-Platform Building

go-mitmproxy can be built for multiple platforms, as defined in the GoReleaser configuration:

```mermaid
flowchart LR
    subgraph "Source Code"
        src["go-mitmproxy source"]
    end
    
    subgraph "Build Environment"
        env["CGO_ENABLED=0"]
    end
    
    subgraph "Build Targets"
        linux["Linux Binary"]
        windows["Windows Binary"]
        darwin["macOS Binary"]
    end
    
    src --> env
    env --> linux
    env --> windows
    env --> darwin
```

To build for a specific platform manually, you can use the `GOOS` and `GOARCH` environment variables:

```bash
# Build for Linux
GOOS=linux GOARCH=amd64 go build -o go-mitmproxy-linux-amd64 cmd/go-mitmproxy/*.go

# Build for Windows
GOOS=windows GOARCH=amd64 go build -o go-mitmproxy-windows-amd64.exe cmd/go-mitmproxy/*.go

# Build for macOS
GOOS=darwin GOARCH=amd64 go build -o go-mitmproxy-darwin-amd64 cmd/go-mitmproxy/*.go
```

The official releases use GoReleaser for cross-platform builds with CGO disabled.

Sources: [.goreleaser.yml:9-16](), [.github/workflows/release.yml:17-28]()

## Dependencies

go-mitmproxy relies on several external dependencies, as listed in the `go.mod` file. These dependencies are automatically fetched when building the project:

| Dependency | Purpose |
|------------|---------|
| github.com/andybalholm/brotli | Brotli compression algorithm |
| github.com/golang/groupcache | Caching layer |
| github.com/gorilla/websocket | WebSocket implementation for UI |
| github.com/klauspost/compress | Compression utilities |
| github.com/samber/lo | Functional programming utilities |
| github.com/satori/go.uuid | UUID generation |
| github.com/sirupsen/logrus | Logging framework |
| golang.org/x/net | Extended network functionality |

Sources: [go.mod:5-16]()

## Build Artifacts

After a successful build, the following artifacts are created:

1. `go-mitmproxy` - The main executable for the proxy application
2. `dummycert` - A utility for certificate generation (if built separately)

Both executables will be placed in the project root directory unless specified otherwise.

Sources: [Makefile:4-9](), [.gitignore:3-4]()

## Troubleshooting

If you encounter build issues, try the following steps:

1. Ensure you have Go 1.22 or later installed: `go version`
2. Update your dependencies: `go mod tidy`
3. Clean the build artifacts: `make clean`
4. Check for any compilation errors in your terminal output

For testing the build, you can use: `make test` to run the test suite.

Sources: [Makefile:17-19](), [go.mod:3]()

---

# Page: Testing and Debugging

# Testing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Makefile](Makefile)
- [internal/helper/helper.go](internal/helper/helper.go)
- [internal/helper/proxy.go](internal/helper/proxy.go)
- [internal/helper/tls.go](internal/helper/tls.go)

</details>



This page covers how to test, debug, and troubleshoot issues in go-mitmproxy. It provides guidance for developers who want to contribute to the project or need to diagnose problems in their own implementations.

For information about building the project from source, see [Building from Source](#6.1).

## Setting Up Your Test Environment

Before testing go-mitmproxy, you'll need to properly set up your development environment.

```mermaid
flowchart TD
    A["Development Environment"] --> B["Install Go (1.22+)"]
    A --> C["Clone Repository"]
    C --> D["Install Dependencies"]
    D --> E["Configure Test Environment"]
    E --> F["Run Tests"]
    E --> G["Run in Development Mode"]
```

Sources: [Makefile](), [.github/workflows/release.yml]()

## Running Tests

go-mitmproxy uses Go's standard testing framework. The project includes a Makefile with commands for running tests.

### Standard Tests

To run all tests with verbose output:

```bash
make test
```

This executes `go test ./... -v` behind the scenes.

### Race Detection

Since go-mitmproxy handles multiple connections concurrently, race conditions can be a concern. To run tests with race detection, use:

```bash
go test ./... -v -race
```

This is mentioned in the Makefile comments:

```
# add -race to check data race
# add -count=1 to disable test cache
```

### Test Cache Considerations

By default, Go caches test results. To force tests to run regardless of the cache:

```bash
go test ./... -v -count=1
```

Sources: [Makefile:15-19]()

## Development Mode

For rapid development and testing cycles, use:

```bash
make dev
```

This runs the application directly from source without creating a separate binary, which makes iterative testing faster.

Sources: [Makefile:21-23]()

## Debugging Techniques

Debugging a proxy server presents unique challenges, particularly with encrypted traffic and connection handling.

```mermaid
graph TD
    A["Debugging go-mitmproxy"] --> B["TLS Traffic Analysis"]
    A --> C["Proxy Connection Diagnostics"]
    A --> D["Request/Response Inspection"]
    
    B --> B1["Wireshark Integration"]
    B --> B2["TLS Key Logging"]
    
    C --> C1["SOCKS5 Proxy Debugging"]
    C --> C2["HTTPS Proxy Debugging"]
    C --> C3["Connection Tracking"]
    
    D --> D1["Large Body Handling"]
    D --> D2["Header Inspection"]
    D --> D3["Content Validation"]
```

Sources: [internal/helper/tls.go](), [internal/helper/proxy.go](), [internal/helper/helper.go]()

### Debugging HTTPS Traffic with Wireshark

One of the most powerful debugging techniques for a MITM proxy is inspecting encrypted HTTPS traffic. go-mitmproxy includes TLS key logging support that integrates with Wireshark:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Proxy as "go-mitmproxy"
    participant KeyLog as "SSLKEYLOGFILE"
    participant WS as "Wireshark"
    participant Server as "Target Server"
    
    Dev->>Dev: Set SSLKEYLOGFILE environment variable
    Dev->>Proxy: Start proxy
    Dev->>WS: Configure TLS key log file in Wireshark
    Dev->>Proxy: Send HTTPS request through proxy
    Proxy->>KeyLog: Write TLS session keys
    Proxy->>Server: Forward request
    Server->>Proxy: Return response
    Proxy->>Dev: Return response
    Dev->>WS: Analyze decrypted HTTPS traffic
```

To use this feature:

1. Set the `SSLKEYLOGFILE` environment variable:
   ```bash
   export SSLKEYLOGFILE=/path/to/sslkeys.log
   ```

2. Run go-mitmproxy, which will write TLS session keys to this file.

3. In Wireshark:
   - Go to Edit > Preferences > Protocols > TLS
   - Set "(Pre)-Master-Secret log filename" to your `SSLKEYLOGFILE` path
   - Capture traffic and you'll be able to see decrypted HTTPS communications

This functionality is implemented in `GetTlsKeyLogWriter` in [internal/helper/tls.go:15-31]().

Sources: [internal/helper/tls.go]()

### Debugging Proxy Connections

The proxy connection handling code in `GetProxyConn` includes comprehensive error handling for both SOCKS5 and HTTP(S) proxying. When troubleshooting connection issues, examine this function to understand the connection flow.

Key areas to check when debugging connection problems:

- SOCKS5 proxy authentication and connection setup
- HTTPS proxy TLS configuration and handshake
- CONNECT request processing and tunneling
- Response status code handling and error reporting

Sources: [internal/helper/proxy.go:18-112]()

### Working with Large Payloads

When testing with large request or response bodies, be aware of the `StreamLargeBodies` option and the `ReaderToBuffer` function:

```go
// Try to read content into buffer if under limit
// If limit reached, return original reader instead
func ReaderToBuffer(r io.Reader, limit int64) ([]byte, io.Reader, error)
```

This function attempts to read a body into a buffer up to a specified limit. If the body exceeds the limit, it returns a new reader without consuming the data, which is crucial for handling large payloads efficiently.

Sources: [internal/helper/helper.go:13-33]()

## Common Issues and Troubleshooting

### TLS Certificate Problems

When encountering TLS certificate issues:

| Issue | Troubleshooting Steps |
|-------|----------------------|
| Certificate validation failures | Check CA certificate generation and storage |
| Client certificate warnings | Verify the certificate is trusted by the client |
| TLS handshake errors | Examine TLS logs and Wireshark captures |
| Certificate generation issues | Check CA root path configuration |

For testing purposes, you can set `SslInsecure: true` in proxy options to bypass certificate validation.

### Proxy Connection Failures

When diagnosing proxy connection problems:

| Issue | Troubleshooting Steps |
|-------|----------------------|
| Connection timeouts | Verify network connectivity and firewall rules |
| Authentication failures | Check proxy credentials and authentication methods |
| CONNECT failures | Examine the CONNECT request handling in logs |
| TLS negotiation issues | Use Wireshark with TLS key logging to inspect the connection |

### Detecting Potential TLS Traffic

The helper function `IsTls` can be used to detect if a connection is likely using TLS by examining the initial bytes:

```go
func IsTls(buf []byte) bool {
    if buf[0] == 0x16 && buf[1] == 0x03 && buf[2] <= 0x03 {
        return true
    } else {
        return false
    }
}
```

This is useful when implementing traffic inspection logic that needs to differentiate between HTTP and HTTPS connections.

Sources: [internal/helper/helper.go:61-68]()

## Continuous Integration and Automated Testing

go-mitmproxy uses GitHub Actions for continuous integration and release automation.

```mermaid
flowchart TD
    A["GitHub Actions Workflow"] --> B["Triggered by Tag Push"]
    B --> C["Set Up Go Environment"]
    C --> D["Run GoReleaser"]
    D --> E["Build for Multiple Platforms"]
    E --> F["Create GitHub Release"]
    F --> G["Upload Artifacts"]
```

The workflow is triggered when a version tag (e.g., `v1.2.3`) is pushed to the repository. It uses GoReleaser to build binaries for Linux, Windows, and macOS.

Sources: [.github/workflows/release.yml](), [.goreleaser.yml]()

## Testing Proxy Performance

To evaluate the performance of go-mitmproxy:

1. Run benchmarks: `go test ./... -bench=. -benchmem`
2. Test with different types of traffic (HTTP/HTTPS, small/large payloads)
3. Monitor resource usage (CPU, memory, file descriptors) during high load
4. Test concurrent connection handling

When running performance tests, be sure to consider:
- Network latency and bandwidth limitations
- TLS handshake overhead
- Request/response body size effects

---

# Page: Use Cases and Examples

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [addon/maplocal.go](addon/maplocal.go)
- [addon/mapremote.go](addon/mapremote.go)
- [addon/mapremote_test.go](addon/mapremote_test.go)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)

</details>



This page describes common use cases and practical examples for go-mitmproxy. It demonstrates how to use the tool for various scenarios including traffic inspection, request/response modification, API testing, and security analysis. For information about developing custom extensions, see [Creating Custom Addons](#3.3).

## Overview of Common Use Cases

Go-mitmproxy can be used in various scenarios where HTTP/HTTPS traffic inspection or modification is required. The following table summarizes the most common use cases:

| Use Case | Description | Key Features Used |
|----------|-------------|-------------------|
| Traffic Inspection | View and analyze HTTP/HTTPS traffic | Web Interface, Dumper Addon |
| API Testing & Debugging | Inspect and troubleshoot API interactions | Breakpoints, Request/Response Inspection |
| API Mocking | Simulate API responses without real endpoints | Map Local Addon |
| Traffic Redirection | Redirect requests to different servers | Map Remote Addon |
| Security Analysis | Inspect encrypted traffic for vulnerabilities | TLS Interception, Response Analysis |
| Content Modification | Modify requests/responses on the fly | Custom Addons |

Sources: [README.md:5-14]()

## Traffic Inspection

One of the most basic use cases for go-mitmproxy is inspecting HTTP and HTTPS traffic between clients and servers.

### Setting Up for Traffic Inspection

1. Start go-mitmproxy:
   ```bash
   go-mitmproxy
   ```

2. Configure your client (browser, mobile app, etc.) to use the proxy:
   - Proxy address: localhost:9080 (default)

3. Access the web interface at http://localhost:9081 to view traffic

### Web Interface for Traffic Analysis

The web interface allows you to:
- View detailed information of HTTP/HTTPS requests
- See formatted previews of JSON requests/responses
- View response body in binary mode when needed
- Use advanced filtering rules for complex searches
- Apply request breakpoints to intercept and modify traffic

**Diagram: Traffic Inspection Setup**

```mermaid
flowchart LR
    Client["Client\n(Browser/App)"]
    Proxy["go-mitmproxy\n(port 9080)"]
    WebUI["Web Interface\n(port 9081)"]
    Server["Target Server"]
    
    Client -->|"HTTP/HTTPS\nRequests"| Proxy
    Proxy -->|"Modified\nRequests"| Server
    Server -->|"Responses"| Proxy
    Proxy -->|"Modified\nResponses"| Client
    Proxy <-->|"Real-time\nMonitoring"| WebUI
    User -->|"View/Control"| WebUI
```

Sources: [README.md:155-165]()

### Example: Using Filter Expressions

The web interface supports complex filtering expressions to help you find specific requests:

| Filter Expression | Description |
|-------------------|-------------|
| `~m POST` | Show only POST requests |
| `~d example.com` | Show only requests to example.com |
| `~c 200` | Show only requests with status code 200 |
| `~h "Content-Type: application/json"` | Show only requests with JSON content type |
| `~b "error"` | Show only responses containing "error" in the body |

## Request and Response Modification

### Using Map Remote for Request Redirection

The Map Remote feature allows you to redirect requests from one destination to another without modifying your client application.

**Diagram: Map Remote Operation**

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "go-mitmproxy"
    participant OriginalServer as "Original Server\n(example.com)"
    participant NewServer as "New Server\n(test-server.com)"
    
    Client->>Proxy: GET https://example.com/api/resource
    
    Note over Proxy: Map Remote Rule:<br/>From: example.com/api/*<br/>To: test-server.com/test-api
    
    Proxy->>NewServer: GET https://test-server.com/test-api/resource
    NewServer->>Proxy: Response
    Proxy->>Client: Response
```

Sources: [addon/mapremote.go:1-135](), [addon/mapremote_test.go:1-236]()

### Example Map Remote Configuration

Create a JSON file (e.g., `map_remote.json`) with the following structure:

```json
{
  "Enable": true,
  "Items": [
    {
      "From": {
        "Protocol": "https",
        "Host": "example.com",
        "Method": ["GET", "POST"],
        "Path": "/api/*"
      },
      "To": {
        "Protocol": "https",
        "Host": "test-server.com",
        "Path": "/test-api"
      },
      "Enable": true
    }
  ]
}
```

Then start go-mitmproxy with this configuration:

```bash
go-mitmproxy -map_remote map_remote.json
```

This will redirect all GET and POST requests from `https://example.com/api/*` to `https://test-server.com/test-api/*` while preserving the rest of the path.

The MapRemote feature supports several path mapping rules:
1. Direct path mapping:
   - From `/hello` to `/world` → `/hello` becomes `/world`
2. Wildcard path mapping with `/*`:
   - From `/hello/*` to `/world` → `/hello/abc` becomes `/world/abc`

Sources: [addon/mapremote.go:15-43]()

### Using Map Local for Serving Local Content

The Map Local feature allows you to serve local files instead of making requests to a server, which is useful for mocking API responses or replacing remote resources.

**Diagram: Map Local Operation**

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Proxy as "go-mitmproxy"
    participant LocalFS as "Local Filesystem"
    participant Server as "Original Server\n(never contacted)"
    
    Client->>Proxy: GET https://api.example.com/users
    
    Note over Proxy: Map Local Rule:<br/>From: api.example.com/users<br/>To: /path/to/mock/users.json
    
    Proxy->>LocalFS: Read /path/to/mock/users.json
    LocalFS->>Proxy: File content
    Proxy->>Client: Response with local file content
    
    Note over Server: Server is never contacted
```

Sources: [addon/maplocal.go:1-143]()

### Example Map Local Configuration

Create a JSON file (e.g., `map_local.json`) with the following structure:

```json
{
  "Enable": true,
  "Items": [
    {
      "From": {
        "Protocol": "https",
        "Host": "api.example.com",
        "Method": ["GET"],
        "Path": "/users"
      },
      "To": {
        "Path": "/path/to/mock/users.json"
      },
      "Enable": true
    },
    {
      "From": {
        "Protocol": "https",
        "Host": "api.example.com",
        "Path": "/assets/*"
      },
      "To": {
        "Path": "/path/to/local/assets"
      },
      "Enable": true
    }
  ]
}
```

Then start go-mitmproxy with this configuration:

```bash
go-mitmproxy -map_local map_local.json
```

This will:
1. Serve `/path/to/mock/users.json` when a request is made to `https://api.example.com/users`
2. For requests to `https://api.example.com/assets/*`, serve corresponding files from the `/path/to/local/assets` directory

Sources: [addon/maplocal.go:94-142]()

## API Testing and Debugging

### Testing Application API Interactions

Go-mitmproxy is particularly useful for testing how applications interact with APIs, especially when direct access to application code is limited or debugging is challenging.

**Diagram: API Testing Workflow**

```mermaid
flowchart TD
    subgraph "Testing Environment"
        App["Application\nUnder Test"]
        Proxy["go-mitmproxy"]
        API["API Endpoint"]
        Tester["Tester"]
    end
    
    App -->|"1. Makes API\nRequests"| Proxy
    Proxy -->|"2. Forwards Request\n(maybe modified)"| API
    API -->|"3. Returns\nResponse"| Proxy
    Proxy -->|"4. Returns Response\n(maybe modified)"| App
    
    Tester -->|"5. Observes and\nModifies Traffic"| Proxy
    
    subgraph "Common Testing Actions"
        A["Verify Request Format"]
        B["Test Error Handling"]
        C["Modify Response Status"]
        D["Inject Test Data"]
        E["Simulate Latency"]
    end
    
    Tester --- A
    Tester --- B
    Tester --- C
    Tester --- D
    Tester --- E
```

### API Debugging Scenarios

| Scenario | How go-mitmproxy Helps |
|----------|------------------------|
| Unexpected API Responses | Inspect the actual response content for error messages or unexpected data |
| Authentication Issues | Examine headers and authentication tokens in requests |
| Data Formatting Problems | Compare request payload against API requirements |
| API Versioning Conflicts | Inspect API version headers and response compatibility |
| Performance Issues | Measure response times and payload sizes |

### Example: Debugging a Mobile App API

When debugging a mobile application's API interactions:

1. Set up the mobile device to use go-mitmproxy as HTTP proxy
2. Install the mitmproxy CA certificate on the device
3. Start the proxy with verbose logging:
   ```bash
   go-mitmproxy -debug 1
   ```
4. Use the web interface to observe API calls made by the app
5. Use breakpoints to pause and modify requests for testing different scenarios

## Security Analysis

### Analyzing HTTPS Traffic for Security Issues

Go-mitmproxy can be used to inspect encrypted HTTPS traffic for security vulnerabilities or data leakage.

**Diagram: Security Analysis Process**

```mermaid
flowchart LR
    client["Client\nApplication"]
    proxy["go-mitmproxy\nWith TLS Interception"]
    server["Server"]
    analyst["Security\nAnalyst"]
    
    subgraph "Security Checks"
        check1["Sensitive Data\nExposure"]
        check2["Authentication\nVulnerabilities"]
        check3["HTTPS\nImplementation"]
        check4["Authorization\nIssues"]
        check5["Input\nValidation"]
    end
    
    client -->|"Encrypted\nTraffic"| proxy
    proxy -->|"Decrypted for\nInspection"| analyst
    proxy -->|"Re-encrypted\nTraffic"| server
    
    analyst --- check1
    analyst --- check2
    analyst --- check3
    analyst --- check4
    analyst --- check5
```

Sources: [README.md:5-14]()

### Security Testing Scenarios

| Security Testing Scenario | Implementation with go-mitmproxy |
|---------------------------|----------------------------------|
| Sensitive Data Leakage | Monitor for PII, credentials, or tokens sent in plain text or in URLs |
| Authentication Bypass | Modify authentication headers to test server validation |
| API Security Testing | Remove or modify security tokens to test authorization |
| SSL/TLS Implementation | Check for certificate validation issues in clients |
| Mobile App Security | Intercept mobile app traffic to detect hidden endpoints or insecure communications |

### Example: Testing for Session Token Security

To test how an application handles session tokens:

1. Start go-mitmproxy and set up your client to use it
2. Log in to the application to capture the authentication flow
3. In the web interface, find the authentication response with the session token
4. Create a breakpoint for subsequent requests
5. When a request is intercepted, try modifying the session token slightly to test if the server properly validates it
6. Check if expired tokens are properly rejected by modifying timestamps or other token components

## Extending Functionality with Addons

While go-mitmproxy includes several built-in addons (Dumper, MapRemote, MapLocal), you can create custom addons for specific use cases.

**Diagram: Addon Integration with Request/Response Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "go-mitmproxy"
    participant Addon as "Custom Addon"
    participant Server
    
    Client->>Proxy: HTTP Request
    
    Proxy->>Addon: ClientConnected
    Proxy->>Addon: Requestheaders
    
    Note over Addon: Inspect or modify<br>request headers
    
    Proxy->>Addon: Request
    
    Note over Addon: Inspect or modify<br>request body
    
    Proxy->>Server: Modified Request
    Proxy->>Addon: ServerConnected
    
    Server->>Proxy: HTTP Response
    
    Proxy->>Addon: Responseheaders
    
    Note over Addon: Inspect or modify<br>response headers
    
    Proxy->>Addon: Response
    
    Note over Addon: Inspect or modify<br>response body
    
    Proxy->>Client: Modified Response
    
    Proxy->>Addon: ServerDisconnected
    Proxy->>Addon: ClientDisconnected
```

Sources: [README.md:115-151]()

### Example: Simple Request Logger Addon

A basic addon that logs request details to a file might be implemented like this:

```go
package main

import (
    "log"
    "os"

    "github.com/lqqyt2423/go-mitmproxy/proxy"
)

type RequestLogger struct {
    proxy.BaseAddon
    logFile *os.File
}

func (r *RequestLogger) Request(f *proxy.Flow) {
    log.Fprintf(r.logFile, "Request: %s %s\n", f.Request.Method, f.Request.URL)
}

func main() {
    opts := &proxy.Options{
        Addr: ":9080",
    }

    p, err := proxy.NewProxy(opts)
    if err != nil {
        log.Fatal(err)
    }

    // Create and add the custom addon
    logFile, _ := os.Create("requests.log")
    logger := &RequestLogger{logFile: logFile}
    p.AddAddon(logger)

    log.Fatal(p.Start())
}
```

For more complex addon examples, refer to the examples directory in the repository.

## Performance Benchmarking

Go-mitmproxy can be used to measure API performance and identify bottlenecks.

### Example: API Performance Testing

1. Start go-mitmproxy with detailed logging:
   ```bash
   go-mitmproxy -debug 1
   ```

2. Create a custom addon that measures response times:
   ```go
   type PerformanceMonitor struct {
       proxy.BaseAddon
   }

   func (pm *PerformanceMonitor) Requestheaders(f *proxy.Flow) {
       f.StartTime = time.Now()
   }

   func (pm *PerformanceMonitor) Response(f *proxy.Flow) {
       duration := time.Since(f.StartTime)
       log.Printf("Request to %s took %v", f.Request.URL, duration)
   }
   ```

3. Analyze the resulting performance data to identify slow endpoints or patterns

## Conclusion

Go-mitmproxy provides a powerful platform for inspecting, modifying, and analyzing HTTP/HTTPS traffic. By leveraging its web interface, built-in addons like Map Remote and Map Local, and the ability to create custom addons, you can address a wide range of use cases from API testing to security analysis.

For information on creating more complex custom addons, refer to [Creating Custom Addons](#3.3). To understand more about the core proxy system and how it processes requests, see [Request and Response Flow](#2.3).

---

# Page: API Testing and Debugging

# API Testing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [addon/maplocal.go](addon/maplocal.go)
- [addon/mapremote.go](addon/mapremote.go)
- [addon/mapremote_test.go](addon/mapremote_test.go)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)

</details>



This page explains how to effectively use go-mitmproxy for testing and debugging API interactions. It covers inspecting API traffic, modifying requests/responses, mocking API endpoints, and troubleshooting common issues during API development and integration.

For general proxy configuration information, see [Proxy Configuration](#2.1). For information about creating custom addons for advanced testing scenarios, see [Creating Custom Addons](#3.3).

## Overview of API Testing with go-mitmproxy

go-mitmproxy serves as a powerful tool for API testing and debugging by sitting between your client application and the API server, allowing you to inspect, modify, and mock API interactions in real-time.

```mermaid
graph TD
    Client["Client Application"] -->|"Makes API Request"| Proxy["go-mitmproxy"]
    Proxy -->|"Forwards Request"| Server["API Server"]
    Server -->|"Sends Response"| Proxy
    Proxy -->|"Forwards Response"| Client
    
    subgraph "Testing Functions"
        Proxy --> Inspect["Inspect Traffic"]
        Proxy --> Modify["Modify Requests/Responses"]
        Proxy --> Mock["Mock Endpoints"]
        Proxy --> Validate["Validate Data"]
    end
    
    subgraph "Debugging Tools"
        WebUI["Web Interface (Port 9081)"]
        Breakpoints["Request/Response Breakpoints"]
        FlowView["Flow Viewer"]
    end
    
    Proxy <--> WebUI
    WebUI --> Breakpoints
    WebUI --> FlowView
```

Sources: [README.md:5-14]()

## Setting Up for API Testing

### Basic Setup

1. Install go-mitmproxy:
   ```bash
   go install github.com/lqqyt2423/go-mitmproxy/cmd/go-mitmproxy@latest
   ```

2. Start the proxy with default settings:
   ```bash
   go-mitmproxy
   ```

3. Configure your client to use the proxy at `127.0.0.1:9080`

4. Access the web interface at `http://localhost:9081`

### Certificate Installation

For HTTPS API testing, you'll need to install the go-mitmproxy certificate:

1. The certificate is automatically generated at `~/.mitmproxy/mitmproxy-ca-cert.pem`
2. Install this certificate in your operating system or application's trust store
3. For API testing tools like Postman, import the certificate in their settings

Sources: [README.md:25-41]()

## Inspecting API Traffic

The web interface provides comprehensive tools for examining API requests and responses.

### Key Features for API Inspection

- View complete HTTP/HTTPS request and response details
- JSON formatting for API payloads
- Filter requests by domain, path, method, or status code
- Search within request/response content
- Binary mode to view binary response data

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "go-mitmproxy"
    participant API as "API Server"
    participant WebUI as "Web Interface"
    
    Client->>Proxy: API Request
    Proxy->>API: Forward Request
    API->>Proxy: API Response
    Proxy->>Client: Forward Response
    
    Proxy->>WebUI: Record Request Flow
    
    Note over WebUI: View Request/Response
    Note over WebUI: Headers, Status, Body
    Note over WebUI: Format JSON Data
    Note over WebUI: Analyze API Behavior
```

Sources: [README.md:154-165]()

## Modifying API Requests and Responses

go-mitmproxy allows you to intercept and modify API traffic, which is essential for testing different scenarios and edge cases.

### Using Request Breakpoints

1. Open the web interface at `http://localhost:9081`
2. Enable breakpoints for requests you want to intercept
3. When a matching request is detected, the proxy will pause
4. Edit the request headers or body as needed
5. Continue the request with your modifications

### Modifying Responses

1. Enable response breakpoints in the web interface
2. When a response is intercepted, modify status code, headers, or body
3. Continue to send the modified response to the client

This approach is particularly useful for:
- Testing error handling by forcing error responses
- Simulating slow responses by adding delays
- Modifying API data to test client behavior
- Testing authentication and authorization scenarios

Sources: [README.md:164]()

## API Mocking with MapRemote

The MapRemote addon allows you to redirect API requests to different endpoints, which is useful for mocking API services or testing against different environments.

```mermaid
graph TD
    Request["API Request"] -->|"Original URL"| Proxy["go-mitmproxy"]
    Proxy -->|"Check Rules"| MapRemote["MapRemote Addon"]
    MapRemote -->|"Match?"| Decision{"Match Found?"}
    
    Decision -->|"Yes"| Replace["Replace URL Components"]
    Decision -->|"No"| Original["Use Original URL"]
    
    Replace -->|"Modified Request"| NewTarget["New API Endpoint"]
    Original -->|"Original Request"| OrigTarget["Original API Endpoint"]
    
    subgraph "MapRemote Configuration"
        Config["MapRemote Items Array"]
        Rule1["Rule: Production → Staging"]
        Rule2["Rule: Production → Mock Server"]
        Config --> Rule1
        Config --> Rule2
    end
```

### Configuration Format

MapRemote uses JSON configuration to specify redirection rules:

```json
{
  "Enable": true,
  "Items": [
    {
      "From": {
        "Protocol": "https",
        "Host": "api.production.com",
        "Method": ["GET", "POST"],
        "Path": "/v1/users/*"
      },
      "To": {
        "Protocol": "http",
        "Host": "localhost:3000",
        "Path": "/mock/users"
      },
      "Enable": true
    }
  ]
}
```

### Using MapRemote for API Testing

1. Create a configuration file with your mapping rules
2. Start go-mitmproxy with the configuration:
   ```bash
   go-mitmproxy -map_remote config.json
   ```
3. Make API requests through the proxy
4. The proxy will redirect matching requests according to your rules

This is particularly useful for:
- Directing production API calls to a staging or development environment
- Redirecting to a mock server for testing
- Testing API versioning by redirecting to different API versions
- Testing failover scenarios

Sources: [addon/mapremote.go:1-134](), [addon/mapremote_test.go:10-235]()

## API Mocking with MapLocal

The MapLocal addon allows you to respond to API requests with local files, which is useful for creating fully mocked API responses without a remote server.

```mermaid
graph TD
    Request["API Request"] -->|"URL Matching"| MapLocal["MapLocal Addon"]
    MapLocal -->|"Match Found"| CheckPath["Check Local Path"]
    
    CheckPath -->|"Is File"| ServeFile["Serve File Content"]
    CheckPath -->|"Is Directory"| BuildPath["Build Path with Request Path"]
    BuildPath -->|"Find File"| ServeFile
    ServeFile -->|"As Response"| Client["Client Application"]
    
    MapLocal -->|"No Match"| Forward["Forward to Real API"]
    Forward --> Server["API Server"]
    Server --> Response["API Response"]
    Response --> Client
    
    subgraph "Configuration"
        Config["MapLocal Items"]
        Rule1["Rule: /api/users/* → ./mock/users/"]
        Rule2["Rule: /api/products → ./mock/products.json"]
        Config --> Rule1
        Config --> Rule2
    end
```

### Configuration Format

MapLocal uses a similar JSON configuration format:

```json
{
  "Enable": true,
  "Items": [
    {
      "From": {
        "Protocol": "https",
        "Host": "api.example.com",
        "Method": ["GET"],
        "Path": "/v1/users/*"
      },
      "To": {
        "Path": "./mock_data/users/"
      },
      "Enable": true
    }
  ]
}
```

### Using MapLocal for API Testing

1. Create local files with mock API responses
2. Configure MapLocal to map API requests to these files
3. Start go-mitmproxy with the configuration:
   ```bash
   go-mitmproxy -map_local config.json
   ```
4. Make API requests through the proxy
5. The proxy will serve the local files as API responses

This approach enables:
- Fully offline development without a running API server
- Testing specific response scenarios
- Consistent test data for UI development
- Simulating error responses or edge cases

Sources: [addon/maplocal.go:1-142]()

## Debugging Complex API Interactions

When working with complex API interactions, go-mitmproxy provides several debugging capabilities:

### Analyzing Request/Response Chains

Track multi-request API flows with the web interface, which maintains a history of all requests, enabling you to:
- View the sequence of API calls
- Identify missing or duplicate requests
- Understand dependencies between calls
- Analyze authentication and session management

### Filtering and Searching

Use the filtering capabilities to focus on specific API endpoints:
- Filter by domain to focus on specific API services
- Filter by path to examine particular endpoints
- Filter by method to track specific operations
- Filter by status code to identify errors

### Troubleshooting Common API Issues

1. **Authentication Problems**:
   - Inspect Authorization headers and tokens
   - Check for cookie-based auth issues
   - Verify certificate validation issues

2. **Data Format Issues**:
   - Inspect Content-Type headers
   - Verify JSON/XML formatting
   - Check character encoding

3. **Performance Analysis**:
   - Measure response times
   - Identify slow endpoints
   - Analyze payload sizes

Sources: [README.md:154-165]()

## Advanced API Testing Techniques

### Automated Testing Integration

You can integrate go-mitmproxy with automated testing frameworks:

1. **Programmatic Control**:
   Import go-mitmproxy as a library in your Go code:
   ```go
   opts := &proxy.Options{
       Addr: ":9080",
       StreamLargeBodies: 1024 * 1024 * 5,
   }
   
   p, err := proxy.NewProxy(opts)
   if err != nil {
       log.Fatal(err)
   }
   
   // Add custom addons for testing
   p.AddAddon(myTestingAddon)
   
   log.Fatal(p.Start())
   ```

2. **Custom Addon for Test Assertions**:
   Create a custom addon that validates API interactions:
   ```go
   type APITestAddon struct {
       proxy.BaseAddon
       Assertions []APIAssertion
   }
   
   func (a *APITestAddon) Response(f *proxy.Flow) {
       // Validate response against test assertions
   }
   ```

### Simulating Network Conditions

Test API resilience by simulating various network conditions:

1. **Delayed Responses**:
   Create an addon that adds delays before forwarding responses

2. **Bandwidth Limiting**:
   Simulate slow connections to test timeout handling

3. **Connection Drops**:
   Randomly drop connections to test retry logic

Sources: [README.md:84-108]()

## Practical API Testing Examples

### Testing API Authentication

1. Start go-mitmproxy
2. Make authentication requests through the proxy
3. Inspect token exchange and cookie management
4. Modify authentication headers to test security measures

### Testing API Versioning

1. Configure MapRemote to redirect requests to different API versions
2. Compare responses between versions
3. Verify client compatibility with multiple API versions

### Debugging Mobile App API Integration

1. Configure the mobile device to use go-mitmproxy
2. Install the proxy certificate on the device
3. Monitor API interactions as the app operates
4. Identify issues with data formatting, error handling, or authentication

### Load Testing Preparation

1. Use go-mitmproxy to capture real-world API usage patterns
2. Extract request patterns and payloads for load testing tools
3. Verify API behavior under various load conditions by analyzing responses

Sources: [README.md:5-14]()

## Conclusion

go-mitmproxy provides a comprehensive toolkit for API testing and debugging, allowing developers to inspect, modify, and mock API interactions. By leveraging its features, you can effectively test API integrations, debug issues, and ensure your applications interact properly with APIs.

Key benefits include:
- Visibility into all API traffic
- Ability to modify requests and responses
- API mocking capabilities
- Detailed inspection of data formats and structures
- Integration with automated testing workflows

For more advanced use cases, consider developing custom addons ([Creating Custom Addons](#3.3)) that tailor go-mitmproxy's functionality to your specific API testing requirements.

---

# Page: Security Analysis

# Security Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [addon/decoder.go](addon/decoder.go)
- [addon/dumper.go](addon/dumper.go)
- [assets/sponsor-me.jpeg](assets/sponsor-me.jpeg)
- [assets/wx.jpg](assets/wx.jpg)
- [examples/change-html/main.go](examples/change-html/main.go)
- [examples/http-add-header/main.go](examples/http-add-header/main.go)

</details>



This document describes how to use go-mitmproxy for security testing and vulnerability analysis in web applications, APIs, and mobile applications. For general usage of go-mitmproxy, see [Overview](#1) and [Getting Started](#1.3).

## Overview of Security Capabilities

go-mitmproxy enables security researchers, penetration testers, and developers to intercept, inspect, and modify HTTP/HTTPS traffic between clients and servers. This capability makes it an invaluable tool for identifying security vulnerabilities and validating security controls.

Key security-related capabilities include:

- HTTPS traffic interception with transparent SSL/TLS certificate handling
- Request and response inspection and modification
- Content decoding and encoding
- Addon system for custom security testing functionality
- Breakpoint functionality for real-time traffic manipulation
- Filtering and search capabilities for focused security analysis

Sources: [README.md:5-14](), [README_CN.md:5-14]()

## Security Analysis Architecture

The diagram below illustrates how go-mitmproxy fits into a security testing workflow:

```mermaid
flowchart TD
    subgraph "Security Testing"
        PT["Penetration Tester"] -- "Configures" --> Proxy
        PT -- "Analyzes Results" --> WebUI
    end
    
    subgraph "go-mitmproxy"
        Proxy["Proxy Core"] -- "Passes Flows" --> SecurityAddons
        SecurityAddons -- "Modified Flows" --> Proxy
        Proxy -- "Sends Traffic Data" --> WebUI["Web Interface"]
    end
    
    subgraph "Target Systems"
        Client["Client Application"] -- "HTTP(S) Requests" --> Proxy
        Proxy -- "Modified Requests" --> Server["Target Server"]
        Server -- "Responses" --> Proxy
        Proxy -- "Modified Responses" --> Client
    end
    
    subgraph "Security Addons"
        SecurityAddons -- "Contains" --> RequestModifier["Request Modifier"]
        SecurityAddons -- "Contains" --> ResponseModifier["Response Modifier"]
        SecurityAddons -- "Contains" --> VulnDetector["Vulnerability Detector"]
        SecurityAddons -- "Contains" --> Dumper["Traffic Dumper"]
    end
```

Sources: [README.md:9-14](), [addon/dumper.go:1-101]()

## Common Security Testing Scenarios

### 1. Web Application Security Testing

go-mitmproxy can be used to test for common web application vulnerabilities such as:

- Cross-Site Scripting (XSS)
- Cross-Site Request Forgery (CSRF)
- SQL Injection
- Authentication bypass
- Session management issues

The interception capabilities enable security researchers to modify requests to inject potentially malicious payloads and observe the server's response.

### 2. API Security Testing

For API security testing, go-mitmproxy can help:

- Modify API parameters to test input validation
- Test for broken authorization
- Analyze sensitive data exposure
- Manipulate API tokens to test authorization mechanisms
- Fuzz API endpoints for unexpected behavior

### 3. Mobile Application Security Testing

When testing mobile applications, go-mitmproxy helps by:

- Intercepting traffic from mobile apps to backend servers
- Bypassing certificate pinning (when implemented weakly)
- Analyzing mobile app data transmission security
- Testing mobile API endpoints for vulnerabilities

Sources: [README.md:153-165]()

## Implementing Security Tests

### Setting Up a Basic Security Test Environment

The following diagram shows the data flow during a security test:

```mermaid
sequenceDiagram
    participant Tester as "Security Tester"
    participant Proxy as "go-mitmproxy"
    participant Client as "Client App"
    participant Server as "Target Server"
    
    Tester->>Proxy: Configure proxy and security addons
    Tester->>Client: Configure to use proxy
    
    Client->>Proxy: HTTP(S) request
    
    Note over Proxy: Intercept request
    
    alt Break on request
        Proxy->>Tester: Show request in UI
        Tester->>Proxy: Modify request (inject payload)
    end
    
    Proxy->>Server: Forward modified request
    Server->>Proxy: Send response
    
    Note over Proxy: Intercept response
    
    alt Break on response
        Proxy->>Tester: Show response in UI
        Tester->>Proxy: Modify response
    end
    
    Proxy->>Client: Forward modified response
    Proxy->>Tester: Log interaction for analysis
```

Sources: [README.md:153-165]()

### Creating Security Testing Addons

Custom addons can be created to perform automated security tests. Below is a diagram showing how security-focused addons interact with the proxy's event system:

```mermaid
classDiagram
    class Proxy {
        +Options *Options
        +AddAddon(addon Addon)
        +Start() error
        +SetShouldInterceptRule()
    }
    
    class Addon {
        <<interface>>
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Responseheaders(*Flow)
        +Response(*Flow)
    }
    
    class BaseAddon {
        <<base implementation>>
    }
    
    class SecurityTester {
        +vuln_payloads []string
        +findings []string
        +Requestheaders(*Flow)
        +Request(*Flow)
        +Response(*Flow)
        +checkVulnerability(*Flow)
    }
    
    class XSSDetector {
        +xss_patterns []string
        +Request(*Flow)
        +Response(*Flow)
        +injectPayloads(*Flow)
        +checkForReflection(*Flow)
    }
    
    Addon <|-- BaseAddon : implements
    BaseAddon <|-- SecurityTester : extends
    BaseAddon <|-- XSSDetector : extends
    Proxy o-- "*" Addon : contains
```

Sources: [examples/change-html/main.go:14-28](), [examples/http-add-header/main.go:11-19]()

### Example: Creating an XSS Payload Injector

Here's a conceptual example of how you could create an addon that injects XSS payloads into request parameters and checks for reflections in responses:

1. Define your security testing addon that extends BaseAddon
2. Implement Request() to modify outgoing requests with test payloads
3. Implement Response() to analyze responses for security issues

Such an addon would follow a similar pattern to the ChangeHtml example but would focus on security testing rather than simple modifications.

Sources: [examples/change-html/main.go:14-28](), [examples/http-add-header/main.go:11-19]()

## Advanced Security Analysis Techniques

### Content Decoding for Analysis

When analyzing encrypted or encoded content, the Decoder addon can be used to automatically decode the content before analysis:

```mermaid
flowchart LR
    A["Encoded Response"] --> B["Decoder.Response()"]
    B --> C["ReplaceToDecodedBody()"]
    C --> D["Decoded Content"]
    D --> E["Security Analysis"]
```

Sources: [addon/decoder.go:1-13]()

### Using the Dumper for Security Analysis

The Dumper addon is particularly useful for security analysis as it captures and logs all traffic, which can be reviewed later for forensic analysis:

```mermaid
flowchart TD
    A["HTTP(S) Traffic"] --> B["Dumper.Requestheaders()"]
    B --> C["Queue for Dump"]
    D["Response Received"] --> E["Flow Complete"]
    E --> F["dumper.dump(flow)"]
    F --> G["Output to File/Console"]
    G --> H["Security Analysis Review"]
```

Sources: [addon/dumper.go:16-101]()

## Setting Up Interception Rules for Security Testing

You can configure go-mitmproxy to selectively intercept traffic based on specific rules, which is useful for focused security testing:

```mermaid
flowchart TD
    A["Client Request"] --> B{"ShouldIntercept?"}
    B -- "Yes" --> C["Intercept and Process"]
    B -- "No" --> D["Direct Pass-through"]
    C --> E["Security Analysis"]
    
    subgraph "SetShouldInterceptRule Configuration"
        F["Define Rule Function"] --> G["Set Rule on Proxy"]
        G --> B
    end
```

The ShouldIntercept rule can be configured to focus on specific domains, endpoints, or request types relevant to your security testing.

Sources: [README.md:53-81]()

## Security Considerations When Using go-mitmproxy

### Legal and Ethical Implications

When using go-mitmproxy for security testing, consider these important points:

1. **Legal Authorization**: Always ensure you have proper authorization to test the target systems
2. **Data Privacy**: Be cautious about intercepting sensitive user data
3. **Production Impact**: Consider the potential impact on production systems
4. **Disclosure**: Follow responsible disclosure practices for any vulnerabilities discovered

### Operational Security Measures

When conducting security tests:

1. **Secure Your Proxy**: Control access to your go-mitmproxy instance
2. **Protect Test Data**: Securely handle any captured sensitive information
3. **Limit Scope**: Configure filtering rules to limit interception to only necessary traffic
4. **Authentication**: Consider using proxy authentication for sensitive testing environments

```
proxyauth: "username:password"
```

Sources: [README.md:69-70](), [README_CN.md:69-70]()

## Integration with Security Workflows

go-mitmproxy can be integrated into broader security testing workflows:

```mermaid
flowchart LR
    A["Reconnaissance"] --> B["Proxy Setup"]
    B --> C["Traffic Interception"]
    C --> D["Vulnerability Testing"]
    D --> E["Documentation"]
    E --> F["Reporting"]
    
    subgraph "go-mitmproxy Role"
        B
        C
        D
    end
```

### Workflow Integration Techniques

1. **Automated Testing**: Create custom addons that perform automated security checks
2. **CI/CD Integration**: Incorporate go-mitmproxy into continuous security testing
3. **Regression Testing**: Use go-mitmproxy to verify security fixes
4. **Passive Scanning**: Set up go-mitmproxy to passively analyze traffic for security issues

Sources: [README.md:111-151]()

## Performance Considerations for Large-Scale Security Testing

When conducting security analysis at scale:

1. Configure appropriate stream handling for large bodies:
   ```go
   opts := &proxy.Options{
       StreamLargeBodies: 1024 * 1024 * 5, // 5MB
   }
   ```

2. Use targeted interception rules to focus only on relevant traffic
3. Consider resource requirements for high-traffic environments

Sources: [README.md:97-108](), [examples/change-html/main.go:31-34](), [examples/http-add-header/main.go:22-25]()

## Summary

go-mitmproxy provides a powerful toolkit for security analysis of web applications, APIs, and mobile applications. By leveraging its interception capabilities, addon system, and web interface, security professionals can efficiently identify and verify security vulnerabilities. The ability to write custom addons allows for specialized security testing scenarios tailored to specific requirements.

When used responsibly and ethically, go-mitmproxy can significantly enhance security testing capabilities and contribute to creating more secure applications.

Sources: [README.md:5-14](), [README.md:153-165]()