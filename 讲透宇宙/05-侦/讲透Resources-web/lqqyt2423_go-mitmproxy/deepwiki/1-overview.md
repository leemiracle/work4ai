<!-- source: DeepWiki mcp.deepwiki.com · repo lqqyt2423/go-mitmproxy · page 1 Overview · fetched 2026-11-16 -->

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

