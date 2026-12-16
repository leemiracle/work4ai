<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/httptoolkit · page 3 Features · fetched 2026-11-16 -->

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.apng](demo.apng)

</details>



This document outlines the core functionality provided by HTTP Toolkit, a debugging and testing tool for HTTP(S) traffic. It covers the main features, how they work, and how they're implemented across the system components. For information about the overall architecture, see [System Architecture](#1.1), and for details on specific components, see [Core Components](#2).

## Feature Overview

HTTP Toolkit provides a comprehensive set of capabilities for working with HTTP(S) traffic, organized into four primary feature categories:

```mermaid
flowchart TD
    subgraph "HTTP Toolkit Features"
        Intercept["Interception"]
        Inspect["Inspection"]
        Modify["Modification"]
        Mock["Mocking"]
    end
    
    Intercept --> |"Captures from"| Clients["Client Sources"]
    Clients --> |"Includes"| Browsers["Browsers"]
    Clients --> |"Includes"| BackendLang["Backend Languages"]
    Clients --> |"Includes"| AndroidDevices["Android Devices"]
    Clients --> |"Includes"| ElectronApps["Electron Apps"]
    
    Inspect --> ViewHeaders["View Headers & Body"]
    Inspect --> DecodeContent["Decode Content"]
    Inspect --> Filter["Filter Traffic"]
    
    Modify --> Breakpoints["Breakpoints"]
    Modify --> Rewriting["Traffic Rewriting"]
    Modify --> CustomReq["Custom Requests"]
    
    Mock --> MockEndpoints["Mock Endpoints"]
    Mock --> Failures["Inject Failures"]
    Mock --> Redirects["Transparent Redirects"]
```

Sources: [README.md:27-41]()

## Interception Capabilities

HTTP Toolkit can intercept traffic from various clients with minimal setup, using a transparent HTTP proxy approach that works with multiple protocols and connection types.

```mermaid
flowchart LR
    subgraph "mockttpProxyEngine"
        Mockttp["Mockttp Proxy"]
    end
    
    subgraph "protocolSupport"
        HTTP["HTTP"]
        HTTPS["HTTPS"]
        WS["WebSockets"]
        HTTP2["HTTP/2"]
    end
    
    subgraph "connectionTypes"
        DirectReqs["Direct Requests"]
        ProxyReqs["Proxy Requests"]
    end
    
    subgraph "interceptableClients"
        Browsers["Chrome/Firefox/Edge"]
        Node["Node.js"]
        PHP["PHP"]
        Python["Python"]
        Android["Android"]
        Electron["Electron"]
        Terminal["Terminal"]
    end
    
    interceptableClients --> |"traffic routed through"| Mockttp
    Mockttp --> |"handles"| protocolSupport
    Mockttp --> |"supports"| connectionTypes
```

HTTP Toolkit uses a one-click interception approach, automatically configuring clients to route their traffic through the Mockttp proxy. This allows users to selectively intercept only the traffic they're interested in, rather than capturing all system traffic.

Key interception features include:

- **One-click setup**: Automatically configures browsers, backend languages, and devices
- **Targeted traffic collection**: Only intercepts traffic from specific clients you choose
- **Protocol support**: Works with HTTP, HTTPS, WebSockets and HTTP/2
- **Connection types**: Works with both direct requests and proxy requests

Sources: [README.md:31-33](), [README.md:39]()

## Client Interception Methods

HTTP Toolkit provides various interception methods depending on the client type:

| Client Type | Interception Method | Implementation Component |
|-------------|---------------------|--------------------------|
| Browsers | Browser-specific proxy settings/launch profiles | Server (browser launcher) |
| Node.js | Environmental proxy configuration | Server (Node launcher) |
| PHP | Environmental proxy configuration | Server (PHP launcher) |
| Python | Environmental proxy configuration | Server (Python launcher) |
| Android | Companion app + VPN service | Android App |
| Terminal | Environmental proxy configuration | Server (terminal launcher) |
| Electron | Programmatic proxy configuration | Server (Electron launcher) |

The interception process varies by client type but follows a general pattern:

```mermaid
sequenceDiagram
    participant UI as "HTTP Toolkit UI"
    participant Server as "HTTP Toolkit Server"
    participant Client as "Client Application"
    participant Mockttp as "Mockttp Proxy"
    
    UI->>Server: "startIntercept(clientType)"
    Server->>Client: "Configure proxy settings"
    Server->>UI: "Interception started"
    Client->>Mockttp: "HTTP(S) requests"
    Mockttp->>UI: "Stream intercepted traffic"
```

Sources: [README.md:31-32]()

## Inspection Features

HTTP Toolkit provides comprehensive capabilities for examining intercepted traffic:

- **Full headers & body inspection**: View complete request and response details, including headers, status codes, and body content
- **Content decoding**: Automatically decodes various content types (JSON, HTML, etc.)
- **Syntax highlighting**: Language-specific coloring and formatting for better readability
- **Code folding**: Collapse and expand sections of large responses
- **Documentation**: Inline explanations for standard HTTP headers and response status codes

The UI provides a structured view of HTTP exchanges with:

- **Client categorization**: Visual indicators for different types of clients
- **Content type tagging**: Labels for response types (images, JSON, errors)
- **Filtering**: Free-text search and structured filtering across all request and response data

```mermaid
flowchart TD
    subgraph "inspectionFeatures"
        Interception["Interception"]
        Interception --> |"feeds data to"| ExchangeList["Exchange List View"]
        
        ExchangeList --> |"select exchange"| DetailView["Detail View"]
        
        DetailView --> RequestDetails["Request Details"]
        DetailView --> ResponseDetails["Response Details"]
        
        RequestDetails --> ReqHeaders["Headers"]
        RequestDetails --> ReqBody["Body"]
        
        ResponseDetails --> ResStatus["Status"]
        ResponseDetails --> ResHeaders["Headers"]
        ResponseDetails --> ResBody["Body"]
        
        Filter["Filter System"] --> |"filters"| ExchangeList
    end
```

Sources: [README.md:33-37]()

## Traffic Modification

HTTP Toolkit allows you to modify HTTP traffic in several ways:

### Breakpoints

You can set breakpoints on requests or responses to pause HTTP traffic and modify it before it continues. This allows for real-time, interactive modification of live traffic.

```mermaid
sequenceDiagram
    participant Client
    participant Mockttp as "Mockttp Proxy"
    participant UI as "HTTP Toolkit UI"
    participant Server
    
    Client->>Mockttp: "HTTP Request"
    Mockttp->>UI: "Pause request (breakpoint)"
    UI->>User: "Display editable request"
    User->>UI: "Modify request"
    UI->>Mockttp: "Continue with modified request"
    Mockttp->>Server: "Modified HTTP Request" 
    Server->>Mockttp: "HTTP Response"
    
    alt Response Breakpoint Active
        Mockttp->>UI: "Pause response (breakpoint)"
        UI->>User: "Display editable response"
        User->>UI: "Modify response"
        UI->>Mockttp: "Continue with modified response"
    end
    
    Mockttp->>Client: "HTTP Response"
```

### Custom Requests

HTTP Toolkit includes a full-featured HTTP client that allows you to:

- Send custom HTTP requests
- Clone and modify intercepted requests
- Test API endpoints with different parameters
- Save and reuse request templates

Sources: [README.md:36-37]()

## Mocking Capabilities

HTTP Toolkit provides powerful mocking features that allow you to simulate servers and endpoints:

### Mock Endpoints

You can create mock endpoints with configurable rules to:

- Match specific requests based on method, URL, headers, or body content
- Return custom responses with configurable status codes, headers, and body
- Simulate specific behaviors or scenarios for testing

### Failure Injection

You can simulate various failure conditions:

- Network failures and disconnections
- Timeouts and slow responses
- Error status codes

### Transparent Redirects

You can redirect requests to different destinations transparently, allowing you to:

- Route traffic to local development servers
- Test with alternative API implementations
- Split traffic between multiple endpoints

```mermaid
flowchart TD
    subgraph "Mock Rule System"
        Request["Incoming Request"]
        
        Request --> |"processed by"| RuleMatcher["Rule Matcher"]
        
        RuleMatcher --> |"if matched"| Handler["Response Handler"]
        RuleMatcher --> |"if no match"| PassThrough["Pass Through"]
        
        Handler --> MockResponse["Mock Response"]
        Handler --> SimulateError["Error/Timeout"]
        Handler --> Redirect["Redirect"]
        
        PassThrough --> |"forward to"| OriginalServer["Original Server"]
    end
```

Mock rules can be configured through the UI or programmatically through the API, allowing for both manual testing scenarios and automated test suites.

Sources: [README.md:38]()

## Protocol Support

HTTP Toolkit includes comprehensive protocol support:

| Protocol | Capabilities |
|----------|--------------|
| HTTP | Full request/response inspection and modification |
| HTTPS | TLS interception with auto-generated certificates |
| WebSockets | Connection tracking and message inspection |
| HTTP/2 | Stream multiplexing and header compression support |

The transparent proxy architecture allows HTTP Toolkit to work with:

- Direct HTTP(S) requests
- Proxy requests
- Redirected network packets
- Various authentication mechanisms

```mermaid
flowchart TD
    subgraph "Protocol Support Architecture"
        ClientRequests["Client Requests"]
        
        ClientRequests --> |"intercepted by"| Proxy["Mockttp Proxy"]
        
        Proxy --> HTTP["HTTP Handler"]
        Proxy --> HTTPS["HTTPS Handler"]
        Proxy --> WebSockets["WebSockets Handler"]
        Proxy --> HTTP2["HTTP/2 Handler"]
        
        HTTPS --> |"uses"| CertGenerator["Certificate Generator"]
        HTTP2 --> |"uses"| ALPN["ALPN Negotiation"]
    end
```

Sources: [README.md:39]()

## Integration Capabilities

HTTP Toolkit can be used in various scenarios:

- **Manual debugging**: Interactive exploration of HTTP traffic
- **Automated testing**: Programmatic control via the Mockttp API
- **Development environments**: Mock dependencies and test integrations
- **Education and learning**: Visualize and understand HTTP interactions

The modular architecture allows for extension and integration with other tools and workflows.

Sources: [README.md:27-41]()

---

