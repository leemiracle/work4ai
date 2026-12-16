<!-- source: DeepWiki mcp.deepwiki.com · repo dstotijn/hetty · page 3 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [cmd/hetty/cert.go](cmd/hetty/cert.go)
- [cmd/hetty/hetty.go](cmd/hetty/hetty.go)
- [cmd/hetty/main.go](cmd/hetty/main.go)
- [pkg/chrome/chrome.go](pkg/chrome/chrome.go)
- [pkg/proxy/cert.go](pkg/proxy/cert.go)
- [pkg/proxy/proxy.go](pkg/proxy/proxy.go)

</details>



This document provides a detailed explanation of the technical architecture that powers Hetty HTTP toolkit. It covers the core components, their interactions, and the underlying design principles. For an overview of Hetty's architecture at a higher level, see [Architecture Overview](#1.2). For information about specific components like the HTTP proxy implementation or database storage, see the respective sub-pages ([HTTP Proxy and MITM](#3.2), [Database and Storage](#3.3)).

## Core Architecture Overview

Hetty follows a service-oriented architecture with clear separation of concerns. The system is built around several key components that work together to provide HTTP interception, logging, and modification capabilities.

```mermaid
graph TD
    subgraph "Initialization"
        Main["Main (cmd/hetty)"] --> Config["Configuration Parsing"]
        Config --> CertConfig["Certificate Management"]
        Config --> DBSetup["Database Setup"]
        Config --> Services["Core Services Initialization"]
    end

    subgraph "Core Components"
        Services --> ProjectService["Project Service"]
        Services --> ReqLogService["Request Log Service"]
        Services --> InterceptService["Intercept Service"]
        Services --> SenderService["Sender Service"]
        Services --> ScopeService["Scope Service"]
    end

    subgraph "HTTP Components"
        Main --> Server["HTTP Server"]
        Server --> AdminUI["Admin UI Handler"]
        Server --> GraphQL["GraphQL API Handler"]
        Server --> Proxy["MITM Proxy Handler"]
    end

    subgraph "Storage"
        DBSetup --> BoltDB["BoltDB"]
        ProjectService --> BoltDB
        ReqLogService --> BoltDB
        SenderService --> BoltDB
    end

    Proxy --> ReqLogService
    Proxy --> InterceptService
    GraphQL --> ProjectService
    GraphQL --> ReqLogService
    GraphQL --> InterceptService
    GraphQL --> SenderService
```

Sources:
- [cmd/hetty/main.go:15-35]()
- [cmd/hetty/hetty.go:112-302]()

## Initialization Flow

The initialization process in Hetty follows a clear sequence to set up all necessary components before serving requests.

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Hetty as "HettyCommand.Exec()"
    participant CA as "Certificate Management"
    participant DB as "Database"
    participant Services as "Core Services"
    participant HTTP as "HTTP Server"
    participant Chrome as "Chrome Launch (optional)"

    Main->>Hetty: Parse command line arguments
    Main->>Hetty: Initialize logger
    Main->>Hetty: Run command

    Hetty->>CA: LoadOrCreateCA()
    CA-->>Hetty: CA certificate and key

    Hetty->>DB: OpenDatabase()
    DB-->>Hetty: Database connection

    Hetty->>Services: Initialize services (reqlog, intercept, sender, proj)
    
    Hetty->>HTTP: Setup routes (admin UI, GraphQL API, proxy)
    
    Hetty->>HTTP: Start HTTP server
    
    alt Chrome flag enabled
        Hetty->>Chrome: Launch Chrome with proxy settings
    end
    
    Hetty->>Hetty: Wait for interrupt signal
    Hetty->>HTTP: Shutdown HTTP server
```

Sources:
- [cmd/hetty/main.go:15-35]()
- [cmd/hetty/hetty.go:112-302]()
- [pkg/proxy/cert.go:65-138]()

## Component Architecture

### Command Structure

Hetty uses a command-line interface built with the `ffcli` package. The main command is structured as follows:

| Command | Subcommands | Purpose |
|---------|-------------|---------|
| `hetty` | `cert`      | Main application command that runs the HTTP server with MITM proxy |
| `cert`  | `install`, `uninstall` | Certificate management commands |

Sources:
- [cmd/hetty/hetty.go:80-110]()
- [cmd/hetty/cert.go:83-212]()

### HTTP Server and Routing

Hetty runs a single HTTP server that handles multiple functionalities based on the requested URL and host header.

```mermaid
graph TD
    subgraph "HTTP Server"
        Router["Mux Router"]
        
        Router --> AdminRouter["Admin Router<br>(Matcher: hetty.proxy, localhost:port)"]
        Router --> ProxyHandler["Proxy Handler<br>(Default/Fallback)"]
        
        AdminRouter --> GraphQLHandler["GraphQL API Handler<br>(/api/graphql/)"]
        AdminRouter --> AdminUIHandler["Admin UI Handler<br>(File Server)"]
    end

    subgraph "Request Flow"
        BrowserReq["Browser Request"]
        AdminReq["Admin Interface Request"]
        
        BrowserReq --> Router
        AdminReq --> Router
    end
```

The router uses a matcher function to determine whether to serve the admin interface or handle proxy requests:
1. The admin interface is served when:
   - Host matches `hetty.proxy`
   - Host matches `localhost:port` or the configured address
   - Request isn't a CONNECT method (for TLS proxying) and URI doesn't start with `http://`
2. All other requests fall back to the MITM proxy handler

Sources:
- [cmd/hetty/hetty.go:208-245]()

### Core Services

Hetty's functionality is implemented as a set of services that interact with each other and the database.

```mermaid
graph TD
    subgraph "Services"
        ProjectService["proj.Service<br>Project Management"]
        ReqLogService["reqlog.Service<br>Request Logging"]
        InterceptService["intercept.Service<br>Request/Response Interception"]
        SenderService["sender.Service<br>Custom Request Sending"]
        ScopeService["scope.Scope<br>Request Filtering"]
    end

    subgraph "Dependencies"
        ProjectService --> ReqLogService
        ProjectService --> InterceptService
        ProjectService --> SenderService
        ProjectService --> ScopeService
        SenderService --> ReqLogService
        ReqLogService --> ScopeService
    end

    subgraph "Database"
        BoltDB["BoltDB Repository"]
        ProjectService --> BoltDB
        ReqLogService --> BoltDB
        SenderService --> BoltDB
    end

    subgraph "Proxy Integration"
        MITMProxy["MITM Proxy"]
        MITMProxy -- "RequestModifier" --> ReqLogService
        MITMProxy -- "ResponseModifier" --> ReqLogService
        MITMProxy -- "RequestModifier" --> InterceptService
        MITMProxy -- "ResponseModifier" --> InterceptService
    end
```

Sources:
- [cmd/hetty/hetty.go:166-206]()

## MITM Proxy Architecture

The MITM (Man-in-the-Middle) proxy is a core component that allows Hetty to intercept, inspect, and modify HTTP(S) traffic.

```mermaid
graph TD
    subgraph "MITM Proxy"
        ProxyHandler["Proxy Handler"]
        ReverseProxy["httputil.ReverseProxy"]
        ModifyRequest["modifyRequest()"]
        ModifyResponse["modifyResponse()"]
        HandleConnect["handleConnect()"]
        
        ProxyHandler --> HandleConnect
        ProxyHandler --> ReverseProxy
        ReverseProxy --> ModifyRequest
        ReverseProxy --> ModifyResponse
    end
    
    subgraph "TLS Interception"
        HandleConnect --> TLSConfig["TLSConfig()"]
        TLSConfig --> ClientTLSConn["clientTLSConn()"]
        ClientTLSConn --> GenerateCert["cert()"]
    end
    
    subgraph "Request/Response Processing"
        ModifyRequest --> RequestModifiers["Request Modifiers"]
        ModifyResponse --> ResponseModifiers["Response Modifiers"]
        
        RequestModifiers --> ReqLogModifier["reqlog.RequestModifier"]
        RequestModifiers --> InterceptModifier["intercept.RequestModifier"]
        
        ResponseModifiers --> ResLogModifier["reqlog.ResponseModifier"]
        ResponseModifiers --> InterceptModifier["intercept.ResponseModifier"]
    end
    
    subgraph "Certificate Management"
        CertConfig["CertConfig"]
        LoadOrCreateCA["LoadOrCreateCA()"]
        NewCA["NewCA()"]
        
        LoadOrCreateCA --> NewCA
        CertConfig --> TLSConfig
    end
```

The MITM proxy works through the following mechanisms:

1. **HTTP CONNECT Tunneling**: For HTTPS requests, the client first sends a CONNECT request to establish a tunnel to the target server. Hetty intercepts this and sets up a TLS connection with the client using a dynamically generated certificate.

2. **Certificate Generation**: Certificates are generated on-the-fly for each hostname using a CA certificate that must be trusted by the client's browser.

3. **Request/Response Modification Pipeline**: Both requests and responses pass through a chain of modifiers that can inspect and modify them. These modifiers are registered by core services like the request logger and interceptor.

Sources:
- [pkg/proxy/proxy.go:30-245]()
- [pkg/proxy/cert.go:22-261]()

## Certificate Management

Hetty implements a comprehensive certificate management system to enable HTTPS interception.

```mermaid
flowchart TD
    subgraph "CA Certificate Management"
        LoadOrCreateCA["LoadOrCreateCA()"]
        ExistingCert{"CA Files Exist?"}
        LoadCert["Load Existing Cert/Key"]
        CreateCA["Generate New CA<br>NewCA()"]
        SaveCA["Save Cert/Key to Disk"]
        
        LoadOrCreateCA --> ExistingCert
        ExistingCert -- "Yes" --> LoadCert
        ExistingCert -- "No" --> CreateCA
        CreateCA --> SaveCA
    end
    
    subgraph "Certificate Generation for Sites"
        ProxyReq["HTTPS Request"]
        HandleConnect["handleConnect()"]
        TLSHandshake["TLS Handshake"]
        SNIExtract["Extract Server Name (SNI)"]
        GenerateCert["Generate Certificate<br>cert()"]
        
        ProxyReq --> HandleConnect
        HandleConnect --> TLSHandshake
        TLSHandshake --> SNIExtract
        SNIExtract --> GenerateCert
    end
    
    subgraph "Certificate Installation"
        CertCommand["cert Command"]
        InstallCommand["install Command"]
        UninstallCommand["uninstall Command"]
        TrustStore["System Trust Store"]
        
        CertCommand --> InstallCommand
        CertCommand --> UninstallCommand
        InstallCommand --> TrustStore
        UninstallCommand --> TrustStore
    end
```

Hetty provides commands to manage certificate installation in system trust stores:
- `hetty cert install`: Installs the CA certificate to system, Firefox, and/or Java trust stores
- `hetty cert uninstall`: Removes the CA certificate from trust stores

Sources:
- [pkg/proxy/cert.go:65-195]()
- [pkg/proxy/cert.go:199-261]()
- [cmd/hetty/cert.go:83-212]()

## Data Flow - HTTP Request Interception

The following diagram illustrates how an HTTP request flows through the Hetty system:

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant Server as "HTTP Server"
    participant Proxy as "MITM Proxy"
    participant ReqMod as "Request Modifiers"
    participant Intercept as "Intercept Service"
    participant ReqLog as "Request Log Service"
    participant Target as "Target Website"
    participant ResMod as "Response Modifiers"
    
    Browser->>Server: HTTP(S) Request
    Server->>Proxy: Route to Proxy Handler
    
    alt HTTPS Request
        Browser->>Proxy: CONNECT Request
        Proxy->>Browser: 200 OK
        Note over Proxy,Browser: TLS Handshake with<br>Generated Certificate
        Browser->>Proxy: Encrypted Request
    end
    
    Proxy->>ReqMod: Process Request
    ReqMod->>ReqLog: Log Request
    
    alt Interception Enabled
        ReqMod->>Intercept: Intercept Request
        Note over Intercept: Pause Request Processing
        Note over Browser,Intercept: User Views/Modifies Request<br>in Admin UI
        Intercept->>ReqMod: Continue with Modified Request
    end
    
    Proxy->>Target: Forward Request
    Target->>Proxy: HTTP Response
    Proxy->>ResMod: Process Response
    ResMod->>ReqLog: Log Response
    
    alt Response Interception Enabled
        ResMod->>Intercept: Intercept Response
        Note over Intercept: Pause Response Processing
        Note over Browser,Intercept: User Views/Modifies Response<br>in Admin UI
        Intercept->>ResMod: Continue with Modified Response
    end
    
    Proxy->>Browser: Return Response
```

Sources:
- [pkg/proxy/proxy.go:92-103]()
- [pkg/proxy/proxy.go:142-164]()
- [cmd/hetty/hetty.go:203-206]()

## Chrome Integration

Hetty includes an optional feature to launch Chrome with the correct proxy settings:

```mermaid
graph TD
    subgraph "Chrome Launch"
        ChromeFlag["--chrome Flag"]
        ExecAllocator["chrome.NewExecAllocator()"]
        ChromeDP["chromedp.NewContext()"]
        Navigate["chromedp.Navigate()"]
        
        ChromeFlag --> ExecAllocator
        ExecAllocator --> ChromeDP
        ChromeDP --> Navigate
    end
    
    subgraph "Chrome Configuration"
        ProxySettings["Proxy Settings"]
        CertIgnore["Certificate Error Ignore"]
        
        ExecAllocator --> ProxySettings
        ExecAllocator --> CertIgnore
    end
```

When the `--chrome` flag is provided, Hetty launches Chrome with:
- Proxy server set to Hetty's address
- Certificate errors ignored
- Automatic navigation to Hetty's admin interface

Sources:
- [cmd/hetty/hetty.go:264-284]()
- [pkg/chrome/chrome.go:10-34]()

## Conclusion

Hetty employs a modular architecture with clean separation of concerns, allowing for flexibility and extensibility. The core components work together through well-defined interfaces, enabling the system to intercept, inspect, and modify HTTP traffic while providing a user-friendly web interface for interaction.

The architecture is built around several key design principles:
1. Service-oriented design with clear responsibilities
2. Request/response modification through middleware chains
3. Project-based organization of activities
4. Embedded web interface for easy access
5. Command-line configurability for various use cases

For more detailed information about specific components, refer to the specialized pages like [HTTP Proxy and MITM](#3.2), [Database and Storage](#3.3), and [Service Relationships](#3.5).

---

