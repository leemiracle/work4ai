<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/httptoolkit · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of the main components that make up HTTP Toolkit. It describes the essential building blocks of the system, their responsibilities, and how they interact with each other. For a higher-level overview of the entire system, see [Overview](#1). For more details about individual components, refer to their dedicated pages ([Desktop Application](#2.1), [UI](#2.2), [Server](#2.3), [Mockttp Proxy](#2.4), and [Android App](#2.5)).

## Component Architecture

HTTP Toolkit is built with a modular architecture consisting of five main components, each with specific responsibilities in the HTTP debugging ecosystem. These components are organized as separate repositories within the GitHub organization.

```mermaid
graph TB
    subgraph "HTTP Toolkit Core Components"
        Desktop["httptoolkit-desktop<br/>(Electron Wrapper)"]
        UI["httptoolkit-ui<br/>(React Application)"]
        Server["httptoolkit-server<br/>(Node.js Server)"]
        Mockttp["mockttp<br/>(Proxy Library)"]
        Android["httptoolkit-android<br/>(Android App)"]
    end

    Desktop --> UI
    Desktop --> Server
    Server --> Mockttp
    Android --> Server
    
    subgraph "External Clients"
        Browser["Browsers"]
        Node["Node.js Apps"]
        PHP["PHP Apps"]
        Electron["Electron Apps"]
        Others["Other Clients"]
    end
    
    Browser --> Server
    Node --> Server
    PHP --> Server
    Electron --> Server
    Others --> Server
```

Sources: [README.md:70-76]()

## Component Responsibilities

Each component has specific responsibilities within the HTTP Toolkit ecosystem:

| Component | Repository | Technology | Primary Responsibilities |
|-----------|------------|------------|--------------------------|
| Desktop | httptoolkit-desktop | TypeScript + Electron | Package UI and server, provide native integration |
| UI | httptoolkit-ui | TypeScript + React | User interface for all HTTP Toolkit features |
| Server | httptoolkit-server | TypeScript + Node.js | Proxy initialization, client interception setup |
| Mockttp | mockttp | TypeScript | Core HTTP(S) proxy functionality |
| Android | httptoolkit-android | Kotlin + Java | Certificate trust, HTTP interception on Android |

Sources: [README.md:71-76]()

## Data Flow Between Components

The following diagram illustrates how data flows between the different components of HTTP Toolkit during a typical intercepted HTTP request/response cycle:

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "Desktop App" as Desktop
    participant "UI" as UI
    participant "Server" as Server
    participant "Mockttp" as Mockttp
    participant "Target Server" as Target

    Client->>Desktop: Send HTTP(S) request
    Desktop->>Server: Forward request
    Server->>Mockttp: Route through proxy
    
    alt Mock Mode
        Mockttp->>UI: Notify of request
        UI->>UI: Apply mock rules
        UI->>Mockttp: Return mock response
        Mockttp->>Server: Forward response
        Server->>Client: Return response
    else Inspect Mode
        Mockttp->>Target: Forward request
        Target->>Mockttp: Return response
        Mockttp->>UI: Record request/response
        UI->>UI: Display in interface
        Mockttp->>Server: Forward response
        Server->>Client: Return response
    else Breakpoint Mode
        Mockttp->>UI: Notify of request
        UI->>UI: Pause for editing
        UI->>Mockttp: Forward modified request
        Mockttp->>Target: Send modified request
        Target->>Mockttp: Return response
        Mockttp->>UI: Notify of response
        UI->>UI: Pause for editing
        UI->>Mockttp: Forward modified response
        Mockttp->>Server: Forward modified response
        Server->>Client: Return modified response
    end
```

Sources: [README.md:30-39]()

## Desktop Application (httptoolkit-desktop)

The Desktop application serves as the wrapper that bundles the UI and Server components together, creating a cohesive desktop application for Windows, Linux, and Mac.

### Key Responsibilities:
- Packaging the UI and Server components together
- Providing platform-specific installers
- Managing native desktop integration
- Handling auto-updates
- Enabling local file access for certificate management

### Repository Structure:
```mermaid
graph TD
    subgraph "httptoolkit-desktop"
        ElectronApp["Main Electron Application"]
        BuildScripts["Platform Build Scripts"]
        Packaging["Packaging Configuration"]
    end
    
    ElectronApp -->|"Embeds"| UI["httptoolkit-ui<br/>(Web Application)"]
    ElectronApp -->|"Launches"| Server["httptoolkit-server<br/>(Local Server)"]
```

Sources: [README.md:76]()

## UI (httptoolkit-ui)

The UI component is a TypeScript and React application that provides the user interface for HTTP Toolkit's functionality. It's the component users interact with directly.

### Key Responsibilities:
- Displaying intercepted HTTP traffic
- Providing interface for configuring interception
- Allowing users to view/edit request and response details
- Configuring mock rules
- Managing user preferences
- Handling authentication/licensing

### Features:
- Request/response inspection
- Mock rule creation and management
- Traffic filtering and categorization
- Request composer for sending custom requests
- Breakpoint management for request/response editing

Sources: [README.md:32-39](), [README.md:72]()

## Server (httptoolkit-server)

The Server component is a TypeScript and Node.js backend service that handles operations that can't be performed directly in a web browser.

### Key Responsibilities:
- Starting and managing the Mockttp proxy
- Setting up client interception (browser launching, certificate setup)
- Managing certificate authorities
- Intercepting system traffic
- Providing API for UI to control interception

```mermaid
graph TD
    subgraph "httptoolkit-server"
        API["REST API"]
        InterceptorManager["Interceptor Manager"]
        CertificateManager["Certificate Manager"]
        ProxyManager["Proxy Manager"]
    end
    
    API --> InterceptorManager
    API --> ProxyManager
    InterceptorManager -->|"Uses"| CertificateManager
    ProxyManager -->|"Initializes"| Mockttp["mockttp Library"]

    subgraph "Interceptors"
        ChromeInterceptor["Chrome Interceptor"]
        NodeInterceptor["Node.js Interceptor"]
        AndroidInterceptor["Android Interceptor"]
        TerminalInterceptor["Terminal Interceptor"]
        ElectronInterceptor["Electron Interceptor"]
        OtherInterceptors["Other Interceptors"]
    end

    InterceptorManager -->|"Manages"| ChromeInterceptor
    InterceptorManager -->|"Manages"| NodeInterceptor
    InterceptorManager -->|"Manages"| AndroidInterceptor
    InterceptorManager -->|"Manages"| TerminalInterceptor
    InterceptorManager -->|"Manages"| ElectronInterceptor
    InterceptorManager -->|"Manages"| OtherInterceptors
```

Sources: [README.md:31-32](), [README.md:73]()

## Mockttp (mockttp)

Mockttp is the core proxy library that powers HTTP Toolkit's traffic interception capabilities. It's designed as a standalone library that can be used independently of HTTP Toolkit.

### Key Responsibilities:
- Intercepting HTTP and HTTPS traffic
- Providing API for traffic examination/modification
- Supporting HTTP/2 and WebSockets
- Enabling mock response configuration
- Managing TLS certificates for HTTPS interception

### Features:
- Transparent HTTP(S) proxying
- Request/response interception and modification
- Mock endpoint configuration
- Traffic recording
- Support for all HTTP methods and content types

```mermaid
graph TD
    subgraph "mockttp Library"
        ProxyServer["Proxy Server"]
        RequestMatcher["Request Matcher"]
        RuleManager["Rule Manager"]
        CertificateGenerator["Certificate Generator"]
        MockResponder["Mock Responder"]
    end
    
    ProxyServer -->|"Uses"| RequestMatcher
    RequestMatcher -->|"Applies"| RuleManager
    ProxyServer -->|"Uses"| CertificateGenerator
    RuleManager -->|"Configures"| MockResponder
    
    subgraph "External Traffic"
        ClientRequest["Client Request"]
        ExternalServer["External Server"]
    end
    
    ClientRequest -->|"Intercepted by"| ProxyServer
    ProxyServer -->|"Forwards to"| ExternalServer
    ExternalServer -->|"Response via"| ProxyServer
    MockResponder -->|"Provides mock"| ProxyServer
```

Sources: [README.md:39](), [README.md:74]()

## Android App (httptoolkit-android)

The HTTP Toolkit for Android component is a native Kotlin and Java application that enables intercepting traffic from Android devices.

### Key Responsibilities:
- Managing certificate trust on Android devices
- Enforcing HTTP interception for Android applications
- Routing traffic to the HTTP Toolkit Server
- Providing user interface for interception control

```mermaid
graph TD
    subgraph "httptoolkit-android"
        AndroidApp["Android App"]
        CertInstaller["Certificate Installer"]
        VpnService["VPN Service"]
        TrafficRouter["Traffic Router"]
    end
    
    AndroidApp -->|"Controls"| CertInstaller
    AndroidApp -->|"Manages"| VpnService
    VpnService -->|"Uses"| TrafficRouter
    
    AndroidApp -->|"Connects to"| HTTPToolkitServer["HTTP Toolkit Server"]
    TrafficRouter -->|"Routes traffic to"| HTTPToolkitServer
```

Sources: [README.md:75]()

## Component Interaction

The following diagram illustrates how the core components interact during a typical HTTP interception workflow:

```mermaid
graph LR
    subgraph "User Device"
        User["User"]
        DesktopApp["Desktop App"]
        UIComponent["UI Component"]
        ServerComponent["Server Component"]
        MockttpLibrary["Mockttp Library"]
    end
    
    subgraph "Client Device (optional)"
        AndroidApp["Android App"]
        ClientApps["Client Applications"]
    end
    
    subgraph "External"
        Internet["Internet Servers"]
    end
    
    User -->|"Interacts with"| DesktopApp
    DesktopApp -->|"Displays"| UIComponent
    DesktopApp -->|"Launches"| ServerComponent
    UIComponent -->|"Configures via API"| ServerComponent
    ServerComponent -->|"Initializes"| MockttpLibrary
    ServerComponent -->|"Sets up interception"| ClientApps
    AndroidApp -->|"Routes traffic to"| ServerComponent
    ClientApps -->|"Send HTTP(S) traffic via"| MockttpLibrary
    MockttpLibrary -->|"Forwards/mocks"| Internet
    Internet -->|"Responses via"| MockttpLibrary
    MockttpLibrary -->|"Records traffic"| UIComponent
```

Sources: [README.md:70-76]()

## Integration with External Systems

HTTP Toolkit is designed to work with a wide variety of client types and technologies:

| Client Type | Integration Method | Required Components |
|-------------|-------------------|---------------------|
| Web Browsers | Browser launch with proxy config | Desktop + Server |
| Node.js Apps | Environment variables + cert injection | Server |
| Terminal Apps | Environment variables + cert injection | Server |
| Android Apps | VPN + cert installation | Android App + Server |
| Electron Apps | Launch with proxy arguments | Server |
| JVM/Java Apps | JVM arguments + cert trust | Server |
| Docker Containers | Environment variables + network config | Server |
| .NET Apps | Environment variables + cert trust | Server |
| PHP Apps | PHP config + cert trust | Server |

Sources: [README.md:31]()

## License and Distribution Model

HTTP Toolkit's core components are all open-source with mixed licensing:

- AGPL for HTTP Toolkit-specific components (ensuring all direct derivative projects remain open-source)
- Apache-2/MIT licenses for general-purpose reusable libraries (like Mockttp)

This licensing approach balances openness with the project's sustainability model, where Pro features (which are also open-source) generate revenue to fund ongoing development.

Sources: [README.md:67-68]()

---

