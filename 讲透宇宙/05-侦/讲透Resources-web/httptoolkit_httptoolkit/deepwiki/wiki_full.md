# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.apng](demo.apng)

</details>



This page provides an introduction to HTTP Toolkit, its purpose, and a high-level overview of its architecture. For detailed information about specific components, see [System Architecture](#1.1) and [Repository Structure](#1.2).

## What is HTTP Toolkit?

HTTP Toolkit is an open-source tool for debugging, testing, and building with HTTP(S) traffic. It enables users to intercept, inspect, and modify HTTP(S) communications between applications, services, and servers. The toolkit works across Windows, Linux, and Mac platforms.

The primary purpose of HTTP Toolkit is to make HTTP(S) development workflows more transparent and efficient by providing visibility and control over network traffic. This helps developers debug issues, test applications, and understand how their systems communicate.

Sources: [README.md:7-9]()

## Core Capabilities

HTTP Toolkit provides several key capabilities:

1. **Interception**: Capture HTTP(S) traffic from browsers, backend applications, Android devices, Electron apps, and more with one-click setup
2. **Inspection**: Examine headers, bodies, and metadata of requests and responses
3. **Modification**: Rewrite traffic on the fly with breakpoints or rule-based transformations
4. **Mocking**: Create mock endpoints to simulate responses and test error conditions
5. **Request Creation**: Send custom HTTP requests directly from the interface

The toolkit supports HTTP, HTTPS, WebSockets, HTTP/2, proxy requests, and direct requests - all channeled through a single proxy port.

Sources: [README.md:29-39]()

## System Component Overview

HTTP Toolkit is structured as a modular system with several key components that work together to provide its functionality.

```mermaid
graph TD
    User["User"] --> Desktop["httptoolkit-desktop"]
    
    subgraph "Desktop Application"
        Desktop --> UI["httptoolkit-ui"]
        Desktop --> Server["httptoolkit-server"]
    end
    
    UI <--> Server
    Server --> Mockttp["mockttp"]
    
    Android["Android Device"] --> AndroidApp["httptoolkit-android"]
    AndroidApp --> Server
    
    Browser["Browser"] --> Server
    Node["Node.js App"] --> Server
    Backend["Other Backends<br/>(PHP, etc)"] --> Server
    
    Mockttp <--> Internet["Target Servers"]
```

The main components are:

1. **Desktop Application** (`httptoolkit-desktop`): An Electron wrapper that bundles the UI and server components together for desktop usage
2. **UI** (`httptoolkit-ui`): A React-based user interface for interacting with intercepted traffic
3. **Server** (`httptoolkit-server`): A Node.js backend that manages proxy configuration and client interception
4. **Mockttp** (`mockttp`): The core proxy library that handles all HTTP(S) traffic interception
5. **Android App** (`httptoolkit-android`): A companion app for intercepting traffic from Android devices

Sources: [README.md:66-77]()

## User Interaction Flow

The following diagram illustrates how a user interacts with HTTP Toolkit and how traffic flows through the system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "httptoolkit-ui"
    participant Server as "httptoolkit-server"
    participant Mockttp as "mockttp"
    participant Client as "Client Application"
    participant Target as "Target Server"
    
    User->>UI: Launch HTTP Toolkit
    UI->>Server: Initialize server
    Server->>Mockttp: Start proxy
    Mockttp-->>Server: Proxy ready
    Server-->>UI: Server ready
    
    User->>UI: Configure client interception
    UI->>Server: Setup client interception
    Server->>Client: Configure proxy settings
    
    Client->>Mockttp: HTTP(S) requests
    Mockttp->>UI: Forward intercepted traffic
    
    alt View Mode
        UI->>User: Display request/response details
    else Edit Mode
        UI->>User: Pause for request/response editing
        User->>UI: Edit request/response
        UI->>Mockttp: Modified request/response
    else Mock Mode
        UI->>Mockttp: Configure mock rules
        Mockttp->>Client: Mock response
    end
    
    Mockttp->>Target: Forward requests (if not mocked)
    Target->>Mockttp: Response
    Mockttp->>Client: Forward response
```

Sources: [README.md:29-39]()

## Repository Structure

HTTP Toolkit is organized across multiple repositories in the GitHub organization, each responsible for a specific component of the system:

```mermaid
graph LR
    Organization["httptoolkit<br/>GitHub Organization"] --> Website["httptoolkit-website"]
    Organization --> UI["httptoolkit-ui"]
    Organization --> Server["httptoolkit-server"]
    Organization --> Mockttp["mockttp"]
    Organization --> Android["httptoolkit-android"]
    Organization --> Desktop["httptoolkit-desktop"]
    
    Desktop --> UI
    Desktop --> Server
    Server --> Mockttp
```

| Repository | Purpose |
|------------|---------|
| [httptoolkit-website](https://github.com/httptoolkit/httptoolkit-website) | Marketing website, blog, and documentation |
| [httptoolkit-ui](https://github.com/httptoolkit/httptoolkit-ui) | Core user interface (TypeScript + React) |
| [httptoolkit-server](https://github.com/httptoolkit/httptoolkit-server) | Backend server for proxy and interception (TypeScript + Node.js) |
| [mockttp](https://github.com/httptoolkit/mockttp) | Standalone HTTP(S) proxy library (TypeScript) |
| [httptoolkit-android](https://github.com/httptoolkit/httptoolkit-android) | Android app for mobile interception (Kotlin + Java) |
| [httptoolkit-desktop](https://github.com/httptoolkit/httptoolkit-desktop) | Electron wrapper combining UI and server |

Sources: [README.md:66-77]()

## Key Features

HTTP Toolkit provides a comprehensive set of features for working with HTTP traffic:

### Client Interception
- One-click setup for various clients including browsers, Node.js, PHP, Android devices, and Electron apps
- Selective interception to capture only the traffic you care about

### Traffic Analysis
- Full header and body inspection
- Syntax highlighting for various content types
- In-line documentation for standard headers and response statuses
- Categorized traffic (images, JSON, errors, etc.)
- Free-text and structured filtering

### Traffic Manipulation
- Breakpoints to pause and modify live requests/responses
- Custom request creation and sending
- Request replay with modifications

### Mocking
- Rule-based endpoint mocking
- Response simulation
- Error and timeout injection
- Request redirection

Sources: [README.md:29-39]()

## Licensing and Community

HTTP Toolkit is 100% open-source, with different components using a mix of AGPL (for HTTP Toolkit-specific components) and Apache-2/MIT licenses (for general-purpose reusable libraries). The project is primarily funded by Pro users and has received funding from EU's Horizon 2020 and NLnet.

The project encourages community contributions, and all contributors receive free HTTP Toolkit Pro access.

Sources: [README.md:61-63]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the overall architecture of HTTP Toolkit, outlining the main components, their responsibilities, and how they interact. It provides a technical foundation for understanding the system structure before diving into specific components. For information about the physical organization of the codebase across repositories, see [Repository Structure](#1.2).

## Overview

HTTP Toolkit is built as a modular system with clear separation of concerns. The architecture enables traffic interception, inspection, and manipulation across a wide range of client types while maintaining extensibility.

```mermaid
flowchart TB
    subgraph "Core Components"
        Desktop["Desktop Application\n(Electron)"]
        UI["User Interface\n(React)"]
        Server["Server\n(Node.js)"]
        Mockttp["Mockttp\n(Proxy Library)"]
    end
    
    Desktop --> UI
    Desktop --> Server
    Server --> Mockttp
    
    subgraph "Clients"
        Browser["Browsers"]
        Node["Node.js Apps"]
        Android["Android Devices"]
        Terminal["Terminal Apps"]
        Other["Other HTTP Clients"]
    end
    
    Browser --> Server
    Node --> Server
    Android --> Server
    Terminal --> Server
    Other --> Server
    
    Mockttp <--> Internet["External Servers"]
```

Sources: [README.md:67-77]()

## Core Components

The system consists of four primary components that work together to provide HTTP Toolkit's functionality:

| Component | Description | Role |
|-----------|-------------|------|
| UI | TypeScript + React web app | Provides the user interface for viewing and manipulating HTTP traffic |
| Server | TypeScript + Node.js service | Manages proxy configuration and client interception |
| Mockttp | TypeScript library | Core proxy implementation that handles HTTP(S) traffic interception |
| Desktop | Electron wrapper | Combines UI and Server into a native desktop application |

Additionally, the Android App provides specialized functionality for intercepting traffic from Android devices.

Sources: [README.md:67-77]()

### Component Relationships

```mermaid
classDiagram
    class Desktop {
        Combines UI and Server
        Provides native app experience
    }
    
    class UI {
        Displays intercepted traffic
        Provides configuration interface
        Manages mock rules
    }
    
    class Server {
        Starts and configures proxy
        Sets up client interception
        Communicates with UI
    }
    
    class Mockttp {
        Intercepts HTTP(S) traffic
        Applies mock rules
        Forwards traffic
    }
    
    class AndroidApp {
        Configures device proxy
        Manages certificate trust
    }
    
    Desktop --> UI : embeds
    Desktop --> Server : launches
    Server --> Mockttp : uses
    AndroidApp --> Server : connects to
```

Sources: [README.md:72-77]()

## User Interface Component

The UI component is a React-based web application that provides the interface for users to interact with HTTP Toolkit. It communicates with the Server component through a local API.

Key responsibilities:
- Displaying intercepted HTTP traffic
- Providing tools for request/response inspection
- Managing mock rule configuration
- Enabling request editing and resending
- Applying filters and organizing traffic

Sources: [README.md:72]()

## Server Component

The Server component manages the HTTP proxy and provides services that cannot be performed directly from a web application.

Key responsibilities:
- Starting and configuring the Mockttp proxy
- Setting up interception for different client types
- Communicating with the UI about traffic and events
- Managing certificate generation for HTTPS interception
- Integrating with platform-specific APIs for client setup

Sources: [README.md:73]()

## Data Flow

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Server as "HTTP Toolkit Server"
    participant Mockttp as "Mockttp Proxy"
    participant UI as "HTTP Toolkit UI"
    participant Target as "Target Server"
    
    Client->>Server: Connect (initial setup)
    Server->>Client: Configure proxy settings
    
    Client->>Mockttp: HTTP Request
    
    alt Mock rule matches
        Mockttp->>UI: Notify of matched request
        UI->>Mockttp: Mock response (if configured)
        Mockttp->>Client: Mock response
    else Breakpoint set
        Mockttp->>UI: Request for editing
        UI->>Mockttp: Edited request
        Mockttp->>Target: Forward request
        Target->>Mockttp: Response
        Mockttp->>UI: Response for editing
        UI->>Mockttp: Edited response
        Mockttp->>Client: Response
    else Pass-through
        Mockttp->>UI: Notify of request
        Mockttp->>Target: Forward request
        Target->>Mockttp: Response
        Mockttp->>UI: Notify of response
        Mockttp->>Client: Response
    end
```

Sources: [README.md:32-39]()

## Interception Architecture

HTTP Toolkit uses a transparent HTTP proxy approach for traffic interception. This design enables interception of all HTTP-based protocols without requiring modifications to the target servers.

```mermaid
flowchart TB
    subgraph "Interception Methods"
        direction TB
        Browser["Browser Interception"]
        Terminal["Terminal Interception"]
        Android["Android Interception"]
        Node["Node.js Interception"]
        Electron["Electron Interception"]
    end
    
    subgraph "Server Component"
        direction TB
        ClientSetup["ClientInterceptorStore"]
        ProxyConfig["ProxyConfig"]
        CertManager["CertificateManager"]
    end
    
    subgraph "Mockttp Component"
        direction TB
        Proxy["HTTP(S) Proxy"]
        Rules["Rule Matcher"]
        Handler["Request Handler"]
    end
    
    Browser --> ClientSetup
    Terminal --> ClientSetup
    Android --> ClientSetup
    Node --> ClientSetup
    Electron --> ClientSetup
    
    ClientSetup --> ProxyConfig
    ProxyConfig --> Proxy
    CertManager --> Proxy
    
    Proxy --> Rules
    Rules --> Handler
```

Sources: [README.md:31-39]()

### Protocol Support

The Mockttp proxy component can intercept various types of HTTP-based traffic:

| Protocol | Support |
|----------|---------|
| HTTP/1.x | Full support for request/response inspection and modification |
| HTTPS | Full support with TLS interception via generated certificates |
| HTTP/2 | Full support for request/response inspection and modification |
| WebSockets | Support for connection inspection and data modification |
| gRPC | Support via HTTP/2 interception |

Sources: [README.md:39]()

## Client Interception

HTTP Toolkit supports various client types through specialized interception methods:

```mermaid
flowchart LR
    subgraph "Client Types"
        Browser["Browsers"]
        Node["Node.js"]
        Python["Python"]
        PHP["PHP"]
        Android["Android"]
        Terminal["Terminal"]
        Ruby["Ruby"]
        Java["Java"]
        DotNet[".NET"]
        Electron["Electron"]
    end
    
    subgraph "Interception Methods"
        LaunchBrowser["launchBrowser()"]
        LaunchTerminal["launchTerminal()"]
        LaunchAndroid["launchAndroid()"]
        EnvVars["Environment Variables"]
        AndroidVPN["Android VPN Service"]
        ProxySettings["System Proxy Settings"]
        CertTrust["Certificate Trust"]
    end
    
    Browser --> LaunchBrowser
    Browser --> ProxySettings
    Node --> EnvVars
    Python --> EnvVars
    PHP --> EnvVars
    Terminal --> LaunchTerminal
    Ruby --> EnvVars
    Java --> EnvVars
    DotNet --> EnvVars
    Electron --> LaunchBrowser
    Android --> LaunchAndroid
    Android --> AndroidVPN
    
    LaunchBrowser --> CertTrust
    LaunchAndroid --> CertTrust
    LaunchTerminal --> EnvVars
```

Sources: [README.md:31]()

## Desktop Application

The Desktop application wraps the UI and Server components into a convenient native application using Electron.

Key responsibilities:
- Launching and managing the Server component
- Rendering the UI component in a native window
- Providing native OS integration (shortcuts, notifications, etc.)
- Handling automatic updates
- Managing application lifecycle

Sources: [README.md:76]()

## Android App

The HTTP Toolkit Android App enables interception of traffic from Android devices.

Key responsibilities:
- Managing certificate trust on Android devices
- Configuring system-wide proxy settings
- Enforcing HTTP interception for apps
- Communicating with the HTTP Toolkit Server

Sources: [README.md:75]()

## Mockttp Library

Mockttp is the core proxy library that powers HTTP Toolkit's traffic interception capabilities.

Key responsibilities:
- Providing a programmable HTTP(S) proxy
- Intercepting and processing all HTTP-based protocols
- Supporting request/response manipulation
- Enabling rule-based traffic matching
- Handling TLS interception through certificate generation

This component is designed to be used both within HTTP Toolkit and as a standalone library for HTTP testing.

Sources: [README.md:74]()

## Security Model

HTTP Toolkit's architecture includes several security considerations:

1. **Local Operation**: The UI, Server, and Mockttp components operate locally by default, minimizing exposure
2. **Certificate Management**: Generated certificates for HTTPS interception are stored securely and only trusted on client devices through explicit user action
3. **Isolated Interception**: Clients are intercepted individually rather than system-wide, reducing potential impact
4. **User Control**: All traffic interception requires explicit user configuration

Sources: [README.md:32]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose

This document provides a detailed explanation of how the HTTP Toolkit codebase is organized across multiple repositories and how these components relate to each other. For information about the overall system architecture and how components interact at runtime, see [System Architecture](#1.1).

Sources: [README.md:65-77]()

## GitHub Organization Overview

HTTP Toolkit's codebase is fully open-source and distributed across several repositories within the [httptoolkit](https://github.com/httptoolkit) GitHub organization. This modular approach allows for clear separation of concerns, reusability of components, and focused development efforts.

```mermaid
graph TD
    subgraph "HTTP Toolkit GitHub Organization"
        Website["httptoolkit-website"]
        UI["httptoolkit-ui"]
        Server["httptoolkit-server"]
        Mockttp["mockttp"]
        Android["httptoolkit-android"]
        Desktop["httptoolkit-desktop"]
    end
    
    classDef repo stroke:#333,stroke-width:1px
    class Website,UI,Server,Mockttp,Android,Desktop repo
```

The repositories are organized to reflect the logical separation of components in the HTTP Toolkit system.

Sources: [README.md:65-77]()

## Core Repositories

HTTP Toolkit consists of six main repositories, each serving a specific purpose in the overall system architecture.

### httptoolkit-website

The repository containing the source code for the [httptoolkit.com](https://httptoolkit.com) website, including marketing pages, blog posts, and documentation.

**Key characteristics:**
- Contains marketing content, documentation, and blog
- Built with static site generation technologies
- Serves as the entry point for users discovering the tool

Sources: [README.md:71]()

### httptoolkit-ui

The heart of the product's user interface, implemented as a TypeScript and React application. This repository contains the code for all visible interactions users have with HTTP Toolkit, except for functionality that cannot be performed within a web browser.

**Key characteristics:**
- TypeScript + React web application
- Handles displaying intercepted traffic
- Manages traffic inspection, filtering, and editing
- Contains mock rule configuration interface
- Implements request composer functionality

Sources: [README.md:72]()

### httptoolkit-server

The backend service written in TypeScript and Node.js that provides functionality which cannot be performed by the UI alone, such as:

**Key characteristics:**
- Manages proxy startup and configuration
- Handles client interception setup
- Provides APIs for the UI to interact with system resources
- Manages certificate generation and installation

Sources: [README.md:73]()

### mockttp

A standalone TypeScript library that implements the core HTTP(S) proxy functionality. This component is responsible for the low-level traffic interception, inspection, and modification capabilities.

**Key characteristics:**
- Can be used independently of HTTP Toolkit
- Provides programmatic control of an HTTP(S) proxy
- Supports HTTP, HTTPS, WebSockets, and HTTP/2
- Handles traffic interception, inspection, and modification

Sources: [README.md:74]()

### httptoolkit-android

A native Android application written in Kotlin and Java that enables HTTP Toolkit to intercept traffic from Android devices.

**Key characteristics:**
- Manages certificate trust on Android devices
- Forces traffic through the HTTP Toolkit proxy
- Provides Android-specific interception capabilities

Sources: [README.md:75]()

### httptoolkit-desktop

An Electron wrapper that combines the UI and server components into a desktop application and builds platform-specific installers.

**Key characteristics:**
- Packages UI and server into a single application
- Creates installers for Windows, Mac, and Linux
- Manages updates and application lifecycle

Sources: [README.md:76]()

## Repository Relationships

The repositories in HTTP Toolkit have specific dependencies and relationships with each other, forming a cohesive system when combined.

```mermaid
graph TD
    subgraph "Product Components"
        Desktop["httptoolkit-desktop"]
        UI["httptoolkit-ui"]
        Server["httptoolkit-server"]
        Mockttp["mockttp"]
        Android["httptoolkit-android"]
        Website["httptoolkit-website"]
    end
    
    Desktop --> UI["Embeds UI as front-end"]
    Desktop --> Server["Bundles server as back-end"]
    Server --> Mockttp["Uses for proxy functionality"]
    Android --> Server["Connects to for interception"]
    UI --> Server["Communicates with via API"]
    
    classDef repo stroke:#333,stroke-width:1px
    class Desktop,UI,Server,Mockttp,Android,Website repo
```

The diagram illustrates how the repositories interact:

1. **httptoolkit-desktop** embeds both the UI and server components to create a standalone desktop application
2. **httptoolkit-ui** communicates with the server via its API
3. **httptoolkit-server** uses mockttp for its proxy functionality
4. **httptoolkit-android** connects to the server for interception configuration
5. **httptoolkit-website** exists independently but serves as the entry point for users

Sources: [README.md:65-77]()

## Dependency Flow and Build Process

The following diagram illustrates the dependency flow between the repositories, which influences the build and development process.

```mermaid
flowchart TD
    subgraph "Dependency Flow"
        Mockttp["mockttp library"]
        Server["httptoolkit-server"]
        UI["httptoolkit-ui"]
        Desktop["httptoolkit-desktop"]
        Android["httptoolkit-android"]
    end
    
    Mockttp --> Server["Dependency"]
    Server --> UI["API Integration"]
    UI --> Desktop["Bundled"]
    Server --> Desktop["Bundled"]
    Server --> Android["API Integration"]
    
    classDef repo stroke:#333,stroke-width:1px
    class Mockttp,Server,UI,Desktop,Android repo
```

When developing or building HTTP Toolkit components:

1. Changes to mockttp may affect the server functionality
2. Server changes may impact both the UI (through API changes) and the Android app
3. UI and server changes must be incorporated into desktop builds
4. The Android app has a more independent development cycle but relies on server APIs

Sources: [README.md:65-77]()

## Licensing Model

HTTP Toolkit's repositories use different open-source licenses depending on their purpose:

| Repository | License Type | Purpose |
|------------|--------------|---------|
| HTTP Toolkit-specific components | AGPL (Copyleft) | Ensures all direct derivative projects are also open-source |
| General-purpose libraries (e.g., mockttp) | Apache-2/MIT (Permissive) | Allows broader reuse in other projects |

This licensing approach balances protecting the core HTTP Toolkit project while enabling the community to reuse general-purpose components.

Sources: [README.md:66-68]()

## Development Workflow

For developers interested in contributing to HTTP Toolkit, the typical workflow involves:

1. Identifying the relevant repository for the feature or bug fix
2. Setting up the local development environment according to each repository's README
3. Making changes and testing them within the context of the appropriate component
4. For changes spanning multiple repositories, coordinating updates across dependencies

```mermaid
graph TD
    subgraph "Development Workflow"
        Issue["Identify Issue/Feature"]
        Repo["Select Relevant Repository"]
        Setup["Set Up Development Environment"]
        Develop["Make Changes"]
        Test["Test Changes"]
        PR["Submit Pull Request"]
    end
    
    Issue --> Repo
    Repo --> Setup
    Setup --> Develop
    Develop --> Test
    Test -->|"Issues Found"| Develop
    Test -->|"Changes Validated"| PR
```

Each repository has its own setup instructions in its README, guiding contributors through the process of getting started with development.

Sources: [README.md:57-78]()

## Repository Structure Summary

HTTP Toolkit's repository structure reflects its modular architecture and separation of concerns:

1. **Core Proxy Technology**: mockttp
2. **Backend Services**: httptoolkit-server
3. **User Interface**: httptoolkit-ui
4. **Platform-Specific Components**: httptoolkit-desktop and httptoolkit-android
5. **Public Presence**: httptoolkit-website

This organization allows for:
- Focused development on specific components
- Reuse of components (particularly mockttp) in other projects
- Clear separation between UI and server-side functionality
- Platform-specific adaptations while maintaining a common core

Sources: [README.md:65-77]()

---

# Page: Core Components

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

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.apng](demo.apng)

</details>



## Purpose and Scope

This document covers the HTTP Toolkit Desktop Application, which serves as the primary way users interact with HTTP Toolkit on Windows, Linux, and macOS. The Desktop Application is an Electron wrapper that bundles the HTTP Toolkit UI and Server components together into a single installable application.

For information about the UI component specifically, see [UI](#2.2). For information about the Server component, see [Server](#2.3).

## Architecture Overview

The HTTP Toolkit Desktop Application integrates the core components of HTTP Toolkit into a cohesive desktop experience. It serves as a container that packages the web-based UI and the Node.js-based server into a native application using Electron.

```mermaid
flowchart TD
    subgraph "HTTP Toolkit Desktop Application"
        Electron["Electron Container"]
        Electron --> UIComponent["HTTP Toolkit UI\n(React Web Application)"]
        Electron --> ServerComponent["HTTP Toolkit Server\n(Node.js Backend)"]
    end
    
    User(["User"]) --> Electron
    UIComponent <--> ServerComponent
    ServerComponent --> Mockttp["Mockttp Proxy Library"]
    Mockttp <--> Internet(["Internet"])
    
    ClientApps(["Client Applications\n(Browsers, Node.js apps, etc.)"]) --> ServerComponent
```

Sources: [README.md:73-76]()

## Component Relationships

The Desktop Application is responsible for:

1. Packaging the HTTP Toolkit UI and Server into a single installable application
2. Managing the application lifecycle (startup, shutdown)
3. Providing native OS integration (system tray, notifications, etc.)
4. Handling updates and distribution

```mermaid
graph TD
    subgraph "GitHub Organization"
        Desktop["httptoolkit-desktop\n(Electron Wrapper)"]
        UI["httptoolkit-ui\n(React Application)"]
        Server["httptoolkit-server\n(Node.js Backend)"]
        Mockttp["mockttp\n(Proxy Library)"]
    end
    
    Desktop --> UI
    Desktop --> Server
    Server --> Mockttp
```

Sources: [README.md:70-76]()

## Startup Process

When the Desktop Application is launched, it follows a specific startup sequence to initialize all required components:

```mermaid
sequenceDiagram
    participant User
    participant Desktop as "Desktop Application"
    participant Server as "HTTP Toolkit Server"
    participant UI as "HTTP Toolkit UI"
    participant Mockttp as "Mockttp Proxy"
    
    User->>Desktop: Launch application
    Desktop->>Server: Initialize server component
    Server->>Mockttp: Start proxy service
    Mockttp-->>Server: Proxy initialized
    Server-->>Desktop: Server ready
    Desktop->>UI: Load UI component
    UI-->>Desktop: UI loaded
    Desktop-->>User: Application ready
```

Sources: [README.md:73-76]()

## Technical Implementation

The HTTP Toolkit Desktop Application is developed using:

- Electron: For creating the native application wrapper
- TypeScript: As the primary programming language
- React: For the UI component
- Node.js: For the server component

The Desktop Application essentially serves as a platform-specific integration layer that brings together the UI and Server components, handling aspects that can't be managed by either component alone.

## Installation and Packaging

The Desktop Application is distributed as platform-specific installers for Windows, Linux, and macOS. These installers are built using Electron's packaging capabilities and include everything needed to run HTTP Toolkit.

Users can download these installers from the HTTP Toolkit website or directly from the GitHub releases page. The application includes auto-update functionality to ensure users always have access to the latest features and bug fixes.

Sources: [README.md:73-76]()

## Feature Support

The Desktop Application provides a consistent feature set across all supported platforms:

| Feature | Description |
|---------|-------------|
| Traffic Interception | Intercept HTTP(S) traffic from various clients |
| Traffic Inspection | View request/response details with syntax highlighting |
| Request Editing | Modify requests on the fly using breakpoints |
| Response Mocking | Configure rules to mock API responses |
| One-click Client Setup | Simplified setup for browsers, Android, and various languages |
| Cross-Platform | Works on Windows, Linux, and macOS |

Sources: [README.md:29-39]()

## Architecture Integration

The following diagram illustrates how the Desktop Application fits into the broader HTTP Toolkit ecosystem, showing the code component relationships:

```mermaid
graph TD
    subgraph "Desktop Application"
        ElectronApp["ElectronApp\n(Main Process)"]
        Renderer["Electron Renderer\n(UI Process)"]
    end
    
    subgraph "UI Component"
        ReactApp["React Application"]
        Redux["Redux Store"]
        Components["UI Components"]
    end
    
    subgraph "Server Component"
        ServerProcess["Server Process"]
        InterceptorManager["InterceptorManager"]
        ProxyService["ProxyService"]
    end
    
    ElectronApp --> ServerProcess
    ElectronApp --> Renderer
    Renderer --> ReactApp
    ReactApp --> Redux
    Redux --> Components
    ReactApp <--> ServerProcess
    ServerProcess --> InterceptorManager
    ServerProcess --> ProxyService
    InterceptorManager --> ClientApps["Client Applications"]
    ProxyService --> Mockttp["Mockttp Proxy"]
```

Sources: [README.md:70-76]()

## Development and Contribution

The Desktop Application's source code is maintained in the [httptoolkit-desktop](https://github.com/httptoolkit/httptoolkit-desktop) repository. As with all HTTP Toolkit components, it is fully open-source and contributions are welcome.

Developers interested in contributing to the Desktop Application should check out the repository README for setup instructions and development guidelines.

Sources: [README.md:57-77]()

## System Requirements

The Desktop Application is designed to run on modern versions of Windows, macOS, and Linux distributions. Specific requirements may vary by platform, but generally include:

- Windows 8 or later
- macOS 10.11 (El Capitan) or later
- Modern Linux distributions (Ubuntu 18.04+, Fedora 28+, etc.)

Since the application is Electron-based, it requires resources typical of Chromium-based applications.

Sources: [README.md:7-9]()

---

# Page: UI

# UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.apng](demo.apng)

</details>



This document describes the UI component of HTTP Toolkit, a React-based application that serves as the main interface for users to interact with HTTP Toolkit's core functionality. The UI handles visualization of intercepted traffic, request composition, mock rule configuration, and other user-facing features. For information about the server component that handles proxy management and client interception, see [Server](#2.3).

## Purpose and Overview

The HTTP Toolkit UI is a TypeScript and React application that provides the user-facing interface for HTTP Toolkit's functionality. It communicates with the HTTP Toolkit Server to display intercepted traffic, manage rule configurations, and provide tools for inspecting and modifying HTTP(S) traffic.

The UI component is responsible for:
- Displaying intercepted HTTP(S) traffic in a structured, readable format
- Providing tools to compose and send custom HTTP requests
- Configuring mock endpoints and rules for automated traffic handling
- Enabling breakpoint functionality for request/response modification
- Filtering and searching through captured traffic

Sources: [README.md:71-72]()

## Architecture and Component Integration

The UI component fits into the larger HTTP Toolkit architecture as follows:

```mermaid
flowchart TB
    User["User"]
    
    subgraph "HTTP Toolkit Components"
        UI["UI Component\n(TypeScript + React)"]
        Server["Server Component\n(Node.js)"]
        Mockttp["Mockttp Proxy"]
    end
    
    User -- "Interacts with" --> UI
    UI <-- "API Requests\n(WebSocket + HTTP)" --> Server
    Server -- "Controls" --> Mockttp
    Mockttp -- "Intercepted Traffic" --> Server
    Server -- "Traffic Data" --> UI
```

The UI maintains a connection to the Server component, which handles operations that cannot be performed within a browser context, such as starting the proxy and setting up client interception. The Server provides the UI with data about intercepted traffic, and the UI sends commands to the Server to modify proxy behavior, create mock rules, or set breakpoints.

Sources: [README.md:71-74]()

## Main UI Views and Features

The HTTP Toolkit UI is organized into several main views, each providing distinct functionality:

```mermaid
flowchart TD
    Home["Home View"]
    
    Home --> Intercept["Intercept View\n(Client Selection)"]
    Home --> View["Traffic View\n(Request/Response Inspection)"]
    Home --> Mock["Mock View\n(Configure Rules)"]
    
    View --> RequestDetails["Request Details Panel"]
    View --> ResponseDetails["Response Details Panel"]
    View --> FilterPanel["Filter & Search Panel"]
    
    Mock --> RuleConfiguration["Rule Configuration"]
    Mock --> ResponseTemplates["Response Templates"]
    
    Intercept --> ClientOptions["Client Interception Options"]
```

### Home View

The Home view serves as the entry point to the application, providing navigation to the primary functionality areas.

### Intercept View

The Intercept view allows users to select which clients to intercept traffic from, with one-click setup options for browsers, backend applications, Android devices, and Electron apps.

### Traffic View

The Traffic view displays intercepted HTTP(S) exchanges, with detailed information about requests and responses, including headers, bodies, timing information, and more. It includes:

- An exchange list showing all intercepted traffic
- Request and response detail panels with syntax highlighting
- Tools for filtering and searching through traffic
- Inline documentation for standard headers and response statuses
- Body decoding, highlighting, and folding capabilities

### Mock View

The Mock view enables users to configure rules for automatically handling requests, including:

- Creating mock endpoints
- Configuring response templates
- Setting up failure scenarios and timeouts
- Redirecting requests to other endpoints

Sources: [README.md:30-39]()

## UI Component Structure

The UI is built using React and TypeScript, with a component-based architecture:

```mermaid
flowchart TB
    subgraph "UI Component Architecture"
        App["App Component"]
        
        App --> Router["Router\n(Navigation)"]
        
        Router --> InterceptPage["InterceptPage Component"]
        Router --> ViewPage["ViewPage Component"]
        Router --> MockPage["MockPage Component"]
        
        ViewPage --> ExchangeList["ExchangeList Component"]
        ViewPage --> DetailsPanes["DetailsPanes Component"]
        ViewPage --> FilterBar["FilterBar Component"]
        
        ExchangeList --> ExchangeCard["ExchangeCard Component"]
        
        DetailsPanes --> RequestPane["RequestPane Component"]
        DetailsPanes --> ResponsePane["ResponsePane Component"]
        
        RequestPane --> HeadersEditor["HeadersEditor Component"]
        RequestPane --> BodyEditor["BodyEditor Component"]
        
        ResponsePane --> HeadersViewer["HeadersViewer Component"]
        ResponsePane --> BodyViewer["BodyViewer Component"]
        
        MockPage --> RulesList["RulesList Component"]
        MockPage --> RuleEditor["RuleEditor Component"]
    end
```

This structure represents the hierarchical organization of React components in the UI, with each component responsible for a specific aspect of the user interface.

## User Interaction Flow

The following diagram illustrates how user interactions flow through the UI and interact with other components:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Server
    participant Mockttp
    participant Target as "Target Server"
    
    User->>UI: Launch HTTP Toolkit
    UI->>Server: Initialize connection
    Server->>Mockttp: Start proxy (if not started)
    Mockttp-->>Server: Proxy ready
    Server-->>UI: Connection established
    
    User->>UI: Select client to intercept
    UI->>Server: Request client interception
    Server->>User: Present interception instructions
    User->>Mockttp: Client sends traffic through proxy
    
    Mockttp->>Server: Forward intercepted traffic
    Server->>UI: Send traffic data
    UI->>User: Display intercepted request/response
    
    alt View Traffic
        User->>UI: Select exchange
        UI->>User: Show detailed request/response
        
    else Send Custom Request
        User->>UI: Compose HTTP request
        UI->>Server: Send request
        Server->>Target: Forward to target
        Target->>Server: Response
        Server->>UI: Return response
        UI->>User: Display response
        
    else Configure Mock
        User->>UI: Define mock rule
        UI->>Server: Create rule configuration
        Server->>Mockttp: Configure rule
        Mockttp-->>Server: Rule configured
        Server-->>UI: Configuration successful
        UI-->>User: Display confirmation
    end
```

This diagram shows how user actions in the UI trigger workflows that interact with the Server component and ultimately affect the Mockttp proxy's behavior.

## Key UI Features

### Traffic Inspection

The Traffic View provides detailed inspection of HTTP(S) traffic, with features such as:

- Syntax highlighting for various content types (JSON, XML, HTML, etc.)
- Collapsible sections for easy navigation
- Inline documentation for standard headers and status codes
- Raw and formatted views for request/response bodies
- Performance metrics and timing information

### Request Composition

The UI includes a full-featured HTTP client that allows users to:

- Compose and send custom HTTP requests
- Save and reuse request templates
- Import requests from intercepted traffic
- Modify and resend intercepted requests

### Mock Rule Configuration

The Mock View provides a flexible rule configuration interface, allowing users to:

- Match requests based on method, URL, headers, and body content
- Define response templates with custom status codes, headers, and bodies
- Simulate network conditions like latency and failures
- Chain rules for complex behavior patterns

### Breakpoint Functionality

The UI supports setting breakpoints on requests and responses, enabling users to:

- Pause live HTTP traffic
- Inspect requests before they're sent
- Modify request or response data on the fly
- Test error handling by injecting failures

Sources: [README.md:30-39]()

## Technical Implementation

The UI is built with modern web technologies:

- **React**: For component-based UI development
- **TypeScript**: For type-safe code
- **Monaco Editor**: The same editor that powers VS Code, used for syntax highlighting and editing
- **WebSockets**: For real-time communication with the Server component

The UI is designed to be lightweight and performant, capable of handling large volumes of traffic data without compromising responsiveness.

The UI component is packaged with the Server component in the Desktop application, but it can also run in a browser connecting to a separately running Server instance.

Sources: [README.md:71-74]()

---

# Page: Server

# Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The HTTP Toolkit Server is the backend component of HTTP Toolkit, responsible for proxy management and client interception. It handles operations that can't be performed directly in a browser environment, such as starting HTTP proxies and configuring client applications for interception. This document describes the architecture, functionality, and interfaces of the server component.

For information about the user interface that communicates with this server, see [UI](#2.2). For details about the underlying proxy implementation used by the server, see [Mockttp Proxy](#2.4).

## Architecture Overview

The HTTP Toolkit Server is a Node.js application that serves as a critical middleware layer between the UI and the network interfaces. It exposes an API that allows the UI to control proxy servers and configure client applications for interception.

```mermaid
graph TD
    subgraph "HTTP Toolkit Architecture"
        UI["HTTP Toolkit UI"]
        Server["HTTP Toolkit Server"]
        Mockttp["Mockttp Proxy"]
        Clients["Client Applications"]
        
        UI -- "API Requests" --> Server
        Server -- "Configure/Control" --> Mockttp
        Server -- "Configure Proxy Settings" --> Clients
        Clients -- "HTTP(S) Traffic" --> Mockttp
        Mockttp -- "Traffic Events" --> Server
        Server -- "Traffic Updates" --> UI
    end
```

Sources: README.md

## Key Responsibilities

The server component has two primary responsibilities:

1. **Proxy Management**: Creating, configuring, and controlling Mockttp proxy instances
2. **Client Interception**: Setting up various client applications to route their traffic through the proxy

### Proxy Management

The server creates and manages Mockttp proxy instances that intercept HTTP(S) traffic. It configures these proxies based on user requirements from the UI and provides an interface for the UI to access intercepted traffic data.

```mermaid
sequenceDiagram
    participant UI as "HTTP Toolkit UI"
    participant Server as "HTTP Toolkit Server"
    participant Mockttp as "Mockttp Proxy"
    participant Internet as "Internet"
    
    UI->>Server: Start proxy
    Server->>Mockttp: Create proxy instance
    Server->>Mockttp: Configure TLS, ports, rules
    Mockttp-->>Server: Proxy ready
    Server-->>UI: Proxy details
    
    Note over UI,Internet: During operation
    UI->>Server: Update proxy rules
    Server->>Mockttp: Apply new rules
    
    Note over Mockttp,Internet: Traffic interception
    Mockttp->>Internet: Forward requests
    Internet->>Mockttp: Return responses
    Mockttp-->>Server: Notify of traffic
    Server-->>UI: Update traffic view
```

Sources: README.md

### Client Interception

The server provides mechanisms to configure various client applications to route their traffic through the HTTP Toolkit proxy. This includes browsers, Node.js applications, Android devices, PHP, and other client types.

```mermaid
graph TD
    subgraph "Client Interception Setup"
        Server["HTTP Toolkit Server"]
        
        subgraph "Client Types"
            Browsers["Browsers"]
            Node["Node.js Apps"]
            Android["Android Devices"]
            PHP["PHP Apps"]
            Electron["Electron Apps"]
            Terminal["Terminal Commands"]
        end
        
        Server -->|"Launch with proxy config"| Browsers
        Server -->|"Env variables & require hook"| Node
        Server -->|"Work with Android app"| Android
        Server -->|"Env variables & ini settings"| PHP
        Server -->|"Launch with flags"| Electron
        Server -->|"Set proxy env variables"| Terminal
    end
```

Sources: README.md

## Server API

The server exposes a REST API that the UI component uses to control proxies and manage client interception. The API endpoints cover functionality such as starting/stopping proxies, retrieving intercepted traffic, and initiating client interception.

```mermaid
graph TD
    subgraph "HTTP Toolkit Server API"
        API["Server API"]
        
        ProxyAPI["Proxy Management"]
        InterceptionAPI["Interception API"]
        TrafficAPI["Traffic API"]
        
        API --> ProxyAPI
        API --> InterceptionAPI
        API --> TrafficAPI
        
        ProxyAPI -->|"/start-proxy"| StartProxy["Start proxy server"]
        ProxyAPI -->|"/stop-proxy"| StopProxy["Stop proxy server"]
        
        InterceptionAPI -->|"/intercept/browser"| Browser["Intercept browser"]
        InterceptionAPI -->|"/intercept/terminal"| Terminal["Intercept terminal"]
        InterceptionAPI -->|"/intercept/android"| Android["Intercept Android"]
        InterceptionAPI -->|"/intercept/electron"| Electron["Intercept Electron"]
        InterceptionAPI -->|"/intercept/fresh-chrome"| Chrome["Launch fresh Chrome"]
        InterceptionAPI -->|"/intercept/fresh-terminal"| FreshTerminal["Launch fresh terminal"]
        
        TrafficAPI -->|"/api/traffic"| GetTraffic["Get intercepted traffic"]
        TrafficAPI -->|"/api/mock"| ConfigureMock["Configure mock responses"]
    end
```

Sources: README.md

## Client Interception Implementation

The server employs different techniques to intercept traffic from various client types:

| Client Type | Interception Method |
|-------------|---------------------|
| Browsers | Launches browsers with proxy configuration flags |
| Node.js | Sets HTTP_PROXY/HTTPS_PROXY environment variables and injects require hooks |
| Android | Works with the Android companion app to configure system proxy settings |
| PHP | Configures php.ini and environment variables |
| Terminal | Sets proxy environment variables for terminal processes |
| Electron | Launches apps with command-line flags for proxy configuration |

Sources: README.md

## Certificate Authority Management

For HTTPS interception, HTTP Toolkit Server generates and manages its own Certificate Authority (CA). This CA is used to dynamically generate certificates for HTTPS websites being intercepted.

```mermaid
graph TB
    subgraph "Certificate Management"
        Server["HTTP Toolkit Server"]
        CA["HTTP Toolkit CA"]
        Certs["Dynamic Certificates"]
        Clients["Client Applications"]
        
        Server -- "Creates & manages" --> CA
        CA -- "Issues" --> Certs
        Server -- "Installs CA into" --> Clients
        Certs -- "Used for HTTPS interception" --> Mockttp["Mockttp Proxy"]
    end
```

Sources: README.md

## Integration with Mockttp

The HTTP Toolkit Server uses Mockttp as the underlying proxy implementation. It creates and configures Mockttp instances based on user requirements and exposes Mockttp's functionality through its API.

```mermaid
sequenceDiagram
    participant UI as "HTTP Toolkit UI"
    participant Server as "HTTP Toolkit Server"
    participant Mockttp as "Mockttp"
    
    UI->>Server: Configure rules for endpoint
    Server->>Mockttp: mockttp.addRule()
    
    Note over UI, Mockttp: When traffic is intercepted
    Mockttp-->>Server: Emit traffic event
    Server-->>UI: Forward traffic data
    
    UI->>Server: Set breakpoint
    Server->>Mockttp: mockttp.addBreakpoint()
    
    Note over UI, Mockttp: When breakpoint triggered
    Mockttp-->>Server: Pause request/response
    Server-->>UI: Notify breakpoint triggered
    UI->>Server: Send edited request/response
    Server->>Mockttp: Complete request/response with edits
```

Sources: README.md

## System Requirements and Deployment

HTTP Toolkit Server runs on Windows, macOS, and Linux. It's typically bundled with the HTTP Toolkit Desktop Electron application, but can also run independently.

When run as part of HTTP Toolkit Desktop, the server is started by the Electron wrapper and communicates with the UI via local HTTP requests. In standalone mode, it can be started from the command line and configured via environment variables.

Sources: README.md

## Security Considerations

Since HTTP Toolkit Server needs to intercept HTTPS traffic, it requires users to trust its generated certificate authority. The server provides tools to help users safely install and manage this trust, with different approaches for different operating systems and client types.

The server is designed to intercept only the traffic from explicitly configured clients, rather than system-wide interception, to ensure that only intended traffic is captured and to avoid potential security issues with intercepting sensitive traffic.

Sources: README.md

---

# Page: Mockttp Proxy

# Mockttp Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose

Mockttp is the core proxy library that powers HTTP Toolkit's traffic interception, inspection, and manipulation capabilities. It serves as a standalone TypeScript library that provides a programmable HTTP(S) proxy with extensive features for intercepting, examining, and modifying HTTP requests and responses. This document covers Mockttp's architecture, capabilities, and its role within the HTTP Toolkit ecosystem.

For information about the HTTP Toolkit Server component that uses Mockttp, see [Server](#2.3).

Sources: [README.md:73-74]()

## Core Architecture

Mockttp functions as a transparent intercepting proxy that sits between clients and target servers, providing the ability to monitor, modify, and mock HTTP traffic.

```mermaid
flowchart TD
    subgraph "Mockttp Core Architecture"
        Client["HTTP Client"] -->|"Makes request"| MockttpProxy["Mockttp Proxy"]
        MockttpProxy -->|"Rule matches"| RuleHandler["Rule Handler"]
        MockttpProxy -->|"No rule matches"| PassthroughHandler["Passthrough Handler"]
        RuleHandler -->|"Mock response"| MockttpProxy
        PassthroughHandler -->|"Forward request"| TargetServer["Target Server"]
        TargetServer -->|"Real response"| PassthroughHandler
        PassthroughHandler -->|"Forward response"| MockttpProxy
        MockttpProxy -->|"Return response"| Client
    end
```

Mockttp implements a full HTTP(S) proxy server that can:
- Accept and process incoming HTTP requests
- Apply matching rules to determine how to handle requests
- Generate mock responses according to configured rules
- Forward requests to their original destinations when appropriate
- Intercept and provide access to the complete request/response cycle

Sources: [README.md:32-39]()

## Protocol Support

Mockttp is designed to handle a comprehensive range of HTTP protocols and connection types, making it suitable for intercepting virtually any HTTP-based traffic.

| Protocol/Feature | Description |
|------------------|-------------|
| HTTP | Standard unencrypted HTTP traffic |
| HTTPS | Encrypted HTTP traffic with TLS interception |
| WebSockets | Real-time bidirectional communication |
| HTTP/2 | High-performance binary HTTP protocol |
| Proxy requests | Requests explicitly sent via a proxy |
| Direct requests | Direct connections to the proxy as a server |

This versatility allows Mockttp to intercept traffic from various sources without requiring client-specific implementation for each protocol variant.

Sources: [README.md:39]()

## Request Processing Pipeline

Mockttp processes intercepted requests through a rule-based evaluation pipeline, where each request is matched against configured rules to determine how it should be handled.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Mockttp as "Mockttp Proxy"
    participant Rules as "Rule Matchers"
    participant Target as "Target Server"
    
    Client->>Mockttp: "HTTP(S) Request"
    Mockttp->>Rules: "Evaluate against rules"
    
    alt "Rule matches: Mock response"
        Rules-->>Mockttp: "Generate mock response"
        Mockttp-->>Client: "Mock response"
    else "Rule matches: Modify request"
        Rules-->>Mockttp: "Apply request modifications"
        Mockttp->>Target: "Modified request"
        Target-->>Mockttp: "Real response"
        Mockttp->>Rules: "Apply response rules"
        Rules-->>Mockttp: "Modified response"
        Mockttp-->>Client: "Modified response"
    else "No matching rules"
        Rules-->>Mockttp: "Use default behavior"
        Mockttp->>Target: "Original request"
        Target-->>Mockttp: "Real response"
        Mockttp-->>Client: "Real response"
    end
```

This pipeline architecture enables flexible traffic handling, where each request can be:
- Mocked with a synthetic response
- Modified before forwarding
- Passed through unchanged
- Blocked or redirected
- Subjected to artificial delays or failures

Sources: [README.md:35-38]()

## Key Capabilities

### Request Matching

Mockttp provides flexible options for matching incoming requests to determine how they should be handled.

| Matching Method | Description |
|-----------------|-------------|
| URL matching | Match by exact URL, path, hostname, or pattern |
| Method matching | Match by HTTP method (GET, POST, PUT, etc.) |
| Header matching | Match based on request headers |
| Query parameter matching | Match based on URL query parameters |
| Body matching | Match based on request body content |
| Compound matching | Combine multiple matchers with AND/OR logic |

### Response Generation

Once a request is matched, Mockttp can generate various types of responses:

| Response Type | Description |
|---------------|-------------|
| Static responses | Predefined status, headers, and body |
| Dynamic responses | Programmatically generated based on the request |
| File responses | Content served from the filesystem |
| Proxied responses | Requests forwarded to an alternative endpoint |
| Timeouts | Artificial delays to simulate slow responses |
| Connection errors | Simulate network failures |

Sources: [README.md:34-38]()

## Integration with HTTP Toolkit

Within the HTTP Toolkit ecosystem, Mockttp serves as the foundation for traffic interception and manipulation capabilities. It interfaces primarily with the HTTP Toolkit Server component.

```mermaid
flowchart TD
    subgraph "HTTP Toolkit Architecture"
        UI["HTTP Toolkit UI\n(React Web App)"]
        Server["HTTP Toolkit Server\n(Node.js)"]
        Mockttp["Mockttp Proxy Library"]
        Client["Client Applications"]
        Internet["Internet/Target Services"]
        
        UI <-->|"Configure interception\nMonitor traffic"| Server
        Server -->|"Start/configure\nproxy instance"| Mockttp
        Client -->|"HTTP(S) traffic"| Mockttp
        Mockttp -->|"Forward requests"| Internet
        Internet -->|"Responses"| Mockttp
        Mockttp -->|"Intercepted traffic data"| Server
        Server -->|"Traffic events\nand data"| UI
    end
```

The HTTP Toolkit Server component:
1. Creates and configures Mockttp instances
2. Sets up interceptors to redirect client traffic through the proxy
3. Configures mock rules and request handlers based on user input
4. Streams intercepted traffic data to the UI for display

This integration enables HTTP Toolkit's user-friendly interface for debugging and manipulating HTTP traffic, while Mockttp handles the low-level proxy functionality.

Sources: [README.md:73-74]()

## Standalone Usage

While Mockttp is a crucial component of HTTP Toolkit, it's also designed as a standalone library that can be used independently for various purposes:

1. **Automated Testing**: Create mock HTTP endpoints for integration testing
2. **Development**: Simulate backend services during frontend development
3. **Debugging**: Build custom HTTP debugging tools
4. **Traffic Manipulation**: Create specialized proxies for various applications

As a standalone TypeScript library, Mockttp can be integrated into any JavaScript/TypeScript project that needs HTTP interception or mocking capabilities.

Sources: [README.md:73-74]()

## Supported Features

Mockttp powers many of HTTP Toolkit's core capabilities:

| Feature | Description |
|---------|-------------|
| Traffic interception | Capture HTTP(S) traffic from various clients |
| Traffic inspection | View complete request and response details |
| Request breakpoints | Pause requests for inspection before forwarding |
| Response breakpoints | Pause responses for inspection before returning to client |
| Rule-based mocking | Configure rules to automatically handle requests |
| Request rewriting | Modify outgoing requests before they reach their destination |
| Response rewriting | Modify incoming responses before they reach the client |
| Connection throttling | Simulate slow network connections |
| Error simulation | Inject failures to test error handling |

Sources: [README.md:30-39]()

## Extensibility

Mockttp's architecture is designed to be extensible, allowing for customization and extension of its core capabilities. This includes:

1. Custom request matchers
2. Custom response generators
3. Middleware-style request/response processors
4. Event hooks for monitoring traffic
5. Programmable rule configuration

This extensibility makes Mockttp adaptable to a wide range of use cases beyond its core functionality within HTTP Toolkit.

Sources: [README.md:73-74]()

---

# Page: Android App

# Android App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The HTTP Toolkit Android App is a native Kotlin and Java application that enables HTTP traffic interception from Android devices. It serves as a companion to the main HTTP Toolkit desktop application, managing certificate trust and enforcing proxy settings on Android devices to ensure all HTTP/HTTPS traffic can be properly intercepted and inspected.

This document covers the architecture, functionality, and implementation details of the Android app component. For information about the server component that the Android app communicates with, see [Server](#2.3). For details about the proxy technology used for interception, see [Mockttp Proxy](#2.4).

## Overview and Position in System Architecture

The Android app plays a crucial role in the HTTP Toolkit ecosystem by providing a platform-specific solution for intercepting mobile traffic. While browsers and desktop applications can be configured through various methods, Android devices require a specialized approach due to their security model and networking architecture.

```mermaid
flowchart TB
    subgraph "Android Device"
        AndroidApp["HTTP Toolkit Android App"]
        UserApps["User Applications"]
        VPNService["VPN Service"]
        CertManager["Certificate Manager"]
    end

    subgraph "HTTP Toolkit Environment"
        Server["HTTP Toolkit Server"]
        Mockttp["Mockttp Proxy"]
        UI["HTTP Toolkit UI"]
    end

    AndroidApp -- "Configures" --> VPNService
    AndroidApp -- "Installs/Manages" --> CertManager
    VPNService -- "Redirects traffic" --> UserApps
    AndroidApp -- "Connects to" --> Server
    Server -- "Controls" --> Mockttp
    Mockttp -- "Provides data" --> UI
    VPNService -- "Forwards intercepted traffic" --> Mockttp
```

Sources: [README.md:75-76]()

## Core Components

The Android app consists of several key components that work together to enable traffic interception from Android devices:

### Certificate Management System

A critical component that handles the installation and management of the HTTP Toolkit CA certificate into the Android system trust store. This enables HTTPS interception without security warnings.

### VPN Service

The app uses Android's VPN API to create a local VPN that captures all device traffic and redirects it through the HTTP Toolkit proxy. This approach avoids requiring root access while still allowing system-wide traffic interception.

### Connection Management

Handles the discovery, connection, and communication with the HTTP Toolkit Server running on a desktop machine in the same network.

```mermaid
classDiagram
    class MainActivity {
        +onCreate()
        +onResume()
        +startInterception()
        +stopInterception()
    }
    
    class CertificateInstaller {
        +installCertificate()
        +isCertificateInstalled()
    }
    
    class HttpProxyVpnService {
        +onStartCommand()
        +establishVpn()
        +routeTraffic()
        +onDestroy()
    }
    
    class ServerConnection {
        +discoverServer()
        +connectToServer()
        +registerDevice()
    }
    
    MainActivity --> CertificateInstaller: uses
    MainActivity --> HttpProxyVpnService: starts/stops
    MainActivity --> ServerConnection: manages
```

Sources: [README.md:75-76]()

## Technical Implementation

### VPN-Based Traffic Interception

The app uses Android's `VpnService` API to create a virtual network interface that captures all traffic from the device. The traffic is then redirected to the HTTP Toolkit proxy server.

```mermaid
sequenceDiagram
    participant "User App" as App
    participant "Android System" as System
    participant "HTTP Toolkit VPN" as VPN
    participant "HTTP Toolkit Proxy" as Proxy
    participant "Remote Server" as Server

    App->>System: HTTP/HTTPS Request
    System->>VPN: Route through VPN interface
    VPN->>Proxy: Forward to HTTP Toolkit Proxy
    Proxy->>Server: Forward modified request
    Server->>Proxy: Response
    Proxy->>VPN: Forward (possibly modified) response
    VPN->>System: Return to system
    System->>App: Deliver response
```

Sources: [README.md:75-76]()

### Certificate Trust Establishment

To intercept HTTPS traffic without security warnings, the HTTP Toolkit Android app must install and configure its certificate authority as trusted by the device.

On Android 7+, this requires special handling due to increased security restrictions. The app guides users through the process of installing a user CA certificate and configuring applications to trust it.

```mermaid
flowchart TB
    Start["Start Certificate Installation"]
    CheckInstalled["Check if certificate is installed"]
    LaunchInstall["Launch certificate installation intent"]
    WaitForUser["Wait for user to complete installation"]
    VerifyInstall["Verify certificate installation"]
    EnableVPN["Enable VPN interception"]
    Complete["Certificate trusted, interception ready"]
    
    Start --> CheckInstalled
    CheckInstalled -- "Not installed" --> LaunchInstall
    CheckInstalled -- "Already installed" --> EnableVPN
    LaunchInstall --> WaitForUser
    WaitForUser --> VerifyInstall
    VerifyInstall -- "Success" --> EnableVPN
    VerifyInstall -- "Failed" --> LaunchInstall
    EnableVPN --> Complete
```

Sources: [README.md:75-76]()

## Communication with HTTP Toolkit Server

The Android app communicates with the HTTP Toolkit Server running on a desktop machine. This communication includes:

1. Server discovery (finding the HTTP Toolkit Server on the local network)
2. Registering the Android device with the server
3. Receiving proxy configuration details
4. Reporting status and errors

```mermaid
sequenceDiagram
    participant "Android App" as App
    participant "HTTP Toolkit Server" as Server
    participant "Mockttp Proxy" as Proxy

    App->>App: Launch app
    App->>Server: Discover server (mDNS/broadcast)
    Server->>App: Server information
    App->>Server: Register device
    Server->>Proxy: Configure for Android interception
    Server->>App: Send proxy details (host, port, cert)
    App->>App: Install certificate
    App->>App: Configure VPN service
    App->>Server: Confirm setup complete
    
    loop While intercepting
        App->>Server: Periodic status updates
        Server->>App: Configuration changes (if any)
    end
    
    App->>Server: Deregister device (on close)
```

Sources: [README.md:75-76]()

## Usage Workflow

The typical workflow for using the HTTP Toolkit Android app involves:

1. Installing the app from Google Play Store or building from source
2. Launching the HTTP Toolkit desktop application
3. Selecting the "Android device" interception option in the desktop UI
4. Launching the Android app and connecting to the server
5. Following the on-screen instructions to install and trust the certificate
6. Enabling the VPN when prompted
7. Using the Android device normally while traffic is being intercepted

All intercepted traffic appears in the HTTP Toolkit desktop UI, where it can be inspected, modified, or mocked according to user-defined rules.

### Device-Server Pairing

```mermaid
flowchart LR
    subgraph "Android Device"
        App["HTTP Toolkit Android App"]
    end

    subgraph "Desktop Computer"
        Desktop["HTTP Toolkit Desktop"]
        Server["HTTP Toolkit Server"]
        UI["HTTP Toolkit UI"]
    end

    Desktop -- "1. Start interception" --> Server
    Server -- "2. Listen for devices" --> Server
    App -- "3. Connect to server" --> Server
    Server -- "4. Accept connection" --> App
    App -- "5. Setup device interception" --> App
    App -- "6. Send interception ready" --> Server
    Server -- "7. Notify interception active" --> UI
    App -- "8. Forward traffic" --> Server
    Server -- "9. Process traffic" --> UI
```

Sources: [README.md:75-76]()

## Security Considerations

The HTTP Toolkit Android app requires significant permissions to function properly:

1. **VPN Permission**: Needed to create a virtual network interface that can capture all traffic
2. **Storage Permission**: Required to export and install the certificate
3. **Network Access**: Needed to communicate with the HTTP Toolkit Server

These permissions are essential for the app's functionality but also represent a significant level of trust. The app is designed to be completely transparent about what it's doing, with all source code openly available for inspection.

## Limitations and Android Version Compatibility

The app's functionality varies slightly depending on the Android version:

| Android Version | Certificate Installation | App Traffic Interception | System Traffic Interception |
|-----------------|--------------------------|--------------------------|----------------------------|
| Android 7+      | Manual installation      | Requires app config      | Limited                    |
| Android 11+     | Manual installation      | More restricted          | Limited                    |

The increasing security restrictions in newer Android versions may require additional configuration or limit certain interception capabilities.

## Building and Development

The HTTP Toolkit Android app is open source and can be built from the source code available in the GitHub repository. The app is built using standard Android development tools.

Key development files and resources:

- MainActivity: Core UI and app initialization
- HttpProxyVpnService: Implementation of the VPN service
- CertificateManager: Handles certificate operations
- ServerConnection: Manages communication with the HTTP Toolkit Server

Sources: [README.md:75-76]()

## Future Enhancements

Potential areas for enhancement in the Android app include:

1. Improved certificate installation workflows
2. Better handling of Android's increasingly restrictive security model
3. Enhanced traffic capture capabilities for specific apps
4. More detailed device information in the HTTP Toolkit UI

These enhancements will continue to evolve as Android's platform capabilities and security restrictions change over time.

---

# Page: Features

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

# Page: Traffic Interception

# Traffic Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



HTTP Toolkit's traffic interception system enables capture and analysis of HTTP(S) traffic from a wide variety of clients. This document explains how the interception system works, its architecture, and the methods used to capture traffic from different client types.

For information about what you can do with intercepted traffic, see [Traffic Inspection](#3.2), [Traffic Rewriting](#3.3), and [Endpoint Mocking](#3.4).

## 1. Interception Architecture Overview

HTTP Toolkit uses a transparent HTTP proxy architecture to intercept traffic. At the core of this system is the Mockttp proxy library, which handles the actual traffic interception. The HTTP Toolkit Server component manages the proxy configuration and client setup, while the UI provides controls for interception settings.

```mermaid
flowchart TD
    Client["Client Application"] -->|"HTTP(S) Requests"| Intercept["Interception Layer"]
    
    subgraph "HTTP Toolkit"
        Intercept --> Mockttp["Mockttp Proxy"]
        Mockttp --> Server["HTTP Toolkit Server"]
        Server --> UI["HTTP Toolkit UI"]
    end
    
    Mockttp -->|"Forwarded Requests"| Target["Target Server"]
    Target -->|"Responses"| Mockttp
    Mockttp --> Intercept
    Intercept --> Client
```

Sources: [README.md:31-39]()

## 2. Interception Methods

HTTP Toolkit uses different interception methods depending on the client type. This section explains the core mechanisms behind interception.

### 2.1 Proxy-Based Interception

The primary method of traffic interception is via a transparent HTTP(S) proxy. When a client is configured to use HTTP Toolkit's proxy, all its traffic passes through Mockttp, allowing interception.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Mockttp as "Mockttp Proxy"
    participant Target as "Target Server"
    
    Client->>Mockttp: HTTP(S) Request
    Mockttp->>Target: Forward Request
    Target->>Mockttp: Response
    Mockttp->>Client: Forward Response
```

Sources: [README.md:38-39]()

### 2.2 HTTPS Interception

HTTPS interception requires additional steps to handle encrypted traffic securely. HTTP Toolkit uses a custom Certificate Authority (CA) to generate on-the-fly certificates for intercepted HTTPS connections.

```mermaid
flowchart TD
    subgraph "HTTPS Interception Process"
        CA["HTTP Toolkit CA"] -->|"Generates"| SiteCert["Site-Specific Certificate"]
        Client["Client"] -->|"1. HTTPS Request"| Proxy["Mockttp Proxy"]
        Proxy -->|"2. TLS Handshake with\nSite-Specific Certificate"| Client
        Client -->|"3. Encrypted Request\n(Client trusts certificate)"| Proxy
        Proxy -->|"4. New TLS Connection"| TargetServer["Target Server"]
        TargetServer -->|"5. Response"| Proxy
        Proxy -->|"6. Encrypted Response\n(using site certificate)"| Client
    end
```

Sources: [README.md:38-39]()

## 3. One-Click Client Setup

One of HTTP Toolkit's key features is its ability to automatically configure various clients for interception with minimal user interaction. This "one-click setup" handles the necessary configuration for each client type.

### 3.1 Supported Client Types

HTTP Toolkit can intercept traffic from:

| Client Type | Setup Method | Traffic Types |
|-------------|--------------|--------------|
| Browsers | Browser launcher with proxy settings | HTTP, HTTPS, WebSockets, HTTP/2 |
| Node.js | Environment variables + certificate injection | HTTP, HTTPS |
| PHP | Environment variables + certificate injection | HTTP, HTTPS |
| Android | Companion app for certificate management | HTTP, HTTPS |
| Electron | Launch configuration + certificate injection | HTTP, HTTPS |
| Terminal | Environment variables | HTTP, HTTPS |
| Docker | Custom network configuration | HTTP, HTTPS |
| Other | Manual proxy configuration | HTTP, HTTPS |

Sources: [README.md:31-32]()

### 3.2 Browser Interception

For browsers, HTTP Toolkit launches a new browser instance with custom proxy settings already configured.

```mermaid
sequenceDiagram
    participant User
    participant UI as "HTTP Toolkit UI"
    participant Server as "HTTP Toolkit Server"
    participant Browser as "Browser"
    
    User->>UI: Click "Intercept Browser"
    UI->>Server: Request browser launch
    Server->>Browser: Launch with proxy settings
    Browser->>Server: HTTP(S) traffic passes through proxy
    Server->>UI: Forward intercepted traffic
```

Sources: [README.md:31-32]()

### 3.3 Android Interception

Android interception uses a companion app to handle certificate trust and proxy configuration.

```mermaid
flowchart TD
    subgraph "Android Interception"
        User["User"] -->|"1. Starts"| AndroidApp["HTTP Toolkit Android App"]
        AndroidApp -->|"2. Installs"| Cert["CA Certificate"]
        AndroidApp -->|"3. Configures"| Proxy["System Proxy Settings"]
        AndroidApp -->|"4. Activates"| VPN["VPN Service"]
        
        VPN -->|"5. Routes Traffic"| HTTPServer["HTTP Toolkit Server"]
        HTTPServer -->|"6. Forwards to"| Mockttp["Mockttp Proxy"]
    end
```

Sources: [README.md:76]()

## 4. Technical Components

This section details the technical components involved in traffic interception.

### 4.1 Mockttp Proxy

Mockttp is the core proxy library responsible for intercepting HTTP(S) traffic. It supports:

- HTTP & HTTPS interception
- WebSockets
- HTTP/2
- Proxy requests
- Direct requests

```mermaid
flowchart TD
    subgraph "Mockttp Proxy Components"
        Listener["HTTP(S) Listener"] -->|"Receives"| Handler["Request Handler"]
        Handler -->|"Processes via"| Rules["Rule Matcher"]
        Rules -->|"Determines"| Action["Action to take"]
        
        Action -->|"Option 1"| Forward["Forward Request"]
        Action -->|"Option 2"| Mock["Return Mock Response"]
        Action -->|"Option 3"| Breakpoint["Pause at Breakpoint"]
        
        Forward -->|"Send to"| Target["Target Server"]
        Target -->|"Response"| ResponseHandler["Response Handler"]
        
        ResponseHandler -->|"Back to"| Client["Client"]
        Mock -->|"Back to"| Client
        Breakpoint -->|"Wait for UI"| WaitStep["Wait for User Action"]
        WaitStep -->|"Then"| Client
    end
```

Sources: [README.md:74]()

### 4.2 Certificate Management

For HTTPS interception, HTTP Toolkit must generate and manage certificates that clients will trust.

```mermaid
flowchart TD
    subgraph "Certificate Management"
        RootCA["HTTP Toolkit Root CA"] -->|"Generated on first run"| Storage["Certificate Storage"]
        
        Client["Client Request"] -->|"For example.com"| TLSHandler["TLS Interception Handler"]
        TLSHandler -->|"Checks domain"| CertCache["Certificate Cache"]
        
        CertCache -->|"Miss"| CertGenerator["Certificate Generator"]
        CertGenerator -->|"Uses"| RootCA
        CertGenerator -->|"Creates"| SiteCert["example.com Certificate"]
        SiteCert -->|"Stored in"| CertCache
        
        CertCache -->|"Hit"| ExistingCert["Existing Certificate"]
        
        ExistingCert -->|"Used for"| TLSHandshake["TLS Handshake"]
        SiteCert -->|"Used for"| TLSHandshake
    end
```

Sources: [README.md:38-39]()

## 5. Interception Protocols

HTTP Toolkit can intercept various types of HTTP-based protocols:

### 5.1 Protocol Support

| Protocol | Support | Notes |
|----------|---------|-------|
| HTTP/1.0 | Full | Plain text HTTP |
| HTTP/1.1 | Full | Plain text HTTP with keep-alive connections |
| HTTPS | Full | TLS-encrypted HTTP (requires certificate setup) |
| HTTP/2 | Full | Modern binary HTTP protocol |
| WebSockets | Full | Bidirectional communication over HTTP |
| Server-Sent Events | Full | One-way server to client streams |
| GRPC | Partial | Intercepted as HTTP/2 traffic |

Sources: [README.md:38-39]()

### 5.2 Special Cases

Some types of traffic require special handling:

```mermaid
flowchart TD
    subgraph "Special Interception Cases"
        Websocket["WebSocket Request"] -->|"Initial HTTP Upgrade"| WSHandler["WebSocket Handler"]
        WSHandler -->|"Intercepts"| WSFrames["WebSocket Frames"]
        
        HTTP2["HTTP/2 Request"] -->|"Handled by"| H2Handler["HTTP/2 Handler"]
        H2Handler -->|"Manages"| H2Streams["Multiple Streams"]
        
        Proxy["Proxy Request"] -->|"CONNECT method"| ProxyHandler["Proxy Request Handler"]
        ProxyHandler -->|"Establishes tunnel to"| ProxyTarget["Target Through Proxy"]
    end
```

Sources: [README.md:38-39]()

## 6. Limitations and Edge Cases

There are certain limitations to HTTP Toolkit's interception capabilities:

1. **Non-HTTP traffic**: Cannot intercept non-HTTP protocols like raw TCP/UDP
2. **Native apps without proxy settings**: Some applications may not respect system proxy settings
3. **Certificate pinning**: Applications using certificate pinning require additional configuration
4. **System traffic**: HTTP Toolkit only intercepts traffic from applications that have been specifically configured

Sources: [README.md:32]()

## 7. Implementation Details

The implementation of traffic interception is primarily handled by the following components:

1. **Mockttp Library**: The core proxy implementation
2. **HTTP Toolkit Server**: Manages the proxy and client setup
3. **Client-specific interception modules**: Handle the unique requirements of each client type

Each client interception method is implemented in the HTTP Toolkit Server component, with specialized code for browser launching, Android device configuration, and other client types.

Sources: [README.md:72-76]()

---

# Page: Traffic Inspection

# Traffic Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.apng](demo.apng)

</details>



This document explains how HTTP Toolkit's traffic inspection capabilities work, focusing on how intercepted HTTP traffic is displayed, analyzed, and understood within the application. For information on how traffic is initially intercepted, see [Traffic Interception](#3.1), and for details on modifying traffic, see [Traffic Rewriting](#3.3).

## 1. Inspection Overview

Traffic inspection is a core feature of HTTP Toolkit that allows users to view and analyze the complete contents of HTTP requests and responses after interception. This inspection provides full visibility into all communication between clients and servers, enabling developers to debug issues, understand API behavior, and verify expected functionality.

The inspection system is primarily implemented in the HTTP Toolkit UI component and presents intercepted traffic with rich formatting, syntax highlighting, and interactive exploration capabilities.

```mermaid
flowchart TD
    subgraph "Traffic Flow"
        Client["Client\n(Browser, App, etc.)"]
        Mockttp["Mockttp Proxy"]
        Server["Target Server"]
        
        Client -->|"1. HTTP Request"| Mockttp
        Mockttp -->|"2. Forward Request"| Server
        Server -->|"3. HTTP Response"| Mockttp
        Mockttp -->|"4. Forward Response"| Client
    end
    
    subgraph "Inspection Process"
        Capture["Traffic Capture\n(Mockttp)"]
        Analysis["Traffic Analysis\n(Server)"]
        Display["Traffic Display\n(UI)"]
        
        Capture -->|"Intercept & Store"| Analysis
        Analysis -->|"Process & Format"| Display
        Display -->|"Show to User"| Interaction["User Interaction"]
        Interaction -->|"Filter, Expand, etc."| Display
    end
    
    Mockttp -->|"Send Traffic Data"| Capture
```

Sources: README.md

## 2. Inspection UI Components

The HTTP Toolkit UI presents intercepted traffic in a structured view designed for efficient debugging and analysis. The interface is organized to show both a list of intercepted exchanges and detailed views of individual requests and responses.

```mermaid
flowchart TD
    subgraph "View Structure"
        MainView["Main View"]
        ExchangeList["Exchange List"]
        DetailView["Detail View"]
        
        MainView --> ExchangeList
        MainView --> DetailView
        ExchangeList -->|"Select Exchange"| DetailView
    end
    
    subgraph "Detail Components"
        RequestPanel["Request Panel"]
        ResponsePanel["Response Panel"]
        
        DetailView --> RequestPanel
        DetailView --> ResponsePanel
        
        RequestPanel --> ReqHeaders["Request Headers"]
        RequestPanel --> ReqBody["Request Body"]
        
        ResponsePanel --> RespStatus["Response Status"]
        ResponsePanel --> RespHeaders["Response Headers"]
        ResponsePanel --> RespBody["Response Body"]
    end
    
    subgraph "Inspector Features"
        Highlighting["Syntax Highlighting"]
        Folding["Content Folding"]
        Decoding["Body Decoding"]
        Documentation["Inline Documentation"]
        
        ReqBody --> Highlighting
        RespBody --> Highlighting
        ReqBody --> Folding
        RespBody --> Folding
        ReqBody --> Decoding
        RespBody --> Decoding
        ReqHeaders --> Documentation
        RespStatus --> Documentation
    end
```

Sources: README.md

## 3. Request and Response Analysis

HTTP Toolkit provides comprehensive tools for analyzing both requests and responses. Each intercepted exchange consists of an HTTP request and its corresponding response, with all components of both messages available for inspection.

### 3.1 Header Inspection

The header inspection system displays all HTTP headers with their values, organized in a clear format. Standard headers include inline documentation that explains their purpose and usage, helping developers understand the significance of each header.

HTTP Toolkit also highlights important headers based on their role in the HTTP exchange, making it easier to identify authentication, content negotiation, caching, and other key header categories.

### 3.2 Body Inspection

The body inspection system supports multiple content types and formats, including:

1. JSON - With syntax highlighting, folding, and formatting
2. HTML - With syntax highlighting and DOM structure folding
3. XML/SOAP - With structure highlighting and folding
4. Images - With preview rendering
5. Text - With appropriate highlighting based on content type
6. Binary - With hexadecimal view and text representation

For encoded or compressed bodies (gzip, deflate, brotli), HTTP Toolkit automatically decodes the content for inspection while preserving the original encoded data information.

### 3.3 Status Code Documentation

For responses, HTTP Toolkit provides inline documentation for standard HTTP status codes, explaining their meaning and common usage scenarios. This helps developers quickly understand whether responses indicate success, redirection, client errors, or server errors.

Sources: README.md

## 4. Traffic Filtering and Search

HTTP Toolkit includes powerful filtering capabilities to help users find specific exchanges among potentially large volumes of intercepted traffic.

### 4.1 Exchange Categorization

Intercepted exchanges are automatically categorized and tagged based on:

1. Client type (browser, Node.js, Android, etc.)
2. Content type (JSON, HTML, image, etc.)
3. Response category (success, error, redirect)

These categories are visually indicated in the exchange list, allowing quick identification of specific types of traffic.

### 4.2 Filtering Mechanisms

```mermaid
flowchart LR
    subgraph "Filter Types"
        FreeText["Free-Text Search"]
        RequestFilters["Request-based Filters"]
        ResponseFilters["Response-based Filters"]
        CategoryFilters["Category Filters"]
    end
    
    subgraph "Filter Targets"
        URLFilter["URL Pattern"]
        HeaderFilter["Header Value"]
        BodyFilter["Body Content"]
        StatusFilter["Status Code"]
        MethodFilter["HTTP Method"]
        TypeFilter["Content Type"]
    end
    
    FreeText -->|"Applied to"| URLFilter
    FreeText -->|"Applied to"| HeaderFilter
    FreeText -->|"Applied to"| BodyFilter
    
    RequestFilters -->|"Includes"| URLFilter
    RequestFilters -->|"Includes"| MethodFilter
    RequestFilters -->|"Includes"| HeaderFilter
    
    ResponseFilters -->|"Includes"| StatusFilter
    ResponseFilters -->|"Includes"| HeaderFilter
    ResponseFilters -->|"Includes"| TypeFilter
    
    CategoryFilters -->|"Includes"| TypeFilter
```

HTTP Toolkit supports both free-text search across all request and response data, as well as structured filtering based on specific criteria:

1. **URL filtering**: Find requests to specific endpoints or patterns
2. **Header filtering**: Filter based on header presence or values
3. **Status code filtering**: Find specific response types (e.g., only 4xx errors)
4. **Content type filtering**: Focus on specific types of responses
5. **Method filtering**: Filter by HTTP method (GET, POST, etc.)

Filters can be combined to create precise queries that target exactly the traffic you're interested in.

Sources: README.md

## 5. Advanced Inspection Features

HTTP Toolkit incorporates several advanced features to enhance the traffic inspection experience:

### 5.1 Syntax Highlighting and Formatting

HTTP Toolkit uses the same internals as Visual Studio Code for syntax highlighting, ensuring high-quality, language-specific highlighting for various content types. This makes it easier to read and understand complex data structures and payloads.

### 5.2 Content Folding

For structured data formats like JSON and XML, HTTP Toolkit provides folding capabilities that allow users to collapse and expand sections of the content. This is particularly valuable for large responses, making it easier to navigate and focus on relevant parts of the data.

### 5.3 Exchange Comparison

HTTP Toolkit enables users to compare similar requests or track related sequences of requests, helping to identify differences in parameters, headers, or responses between similar API calls.

### 5.4 Performance Metrics

For each exchange, HTTP Toolkit captures and displays performance metrics, including:

1. Total request/response time
2. Time to first byte
3. SSL handshake time (for HTTPS)
4. Body transmission time

These metrics help identify performance bottlenecks and understand the timing of complex request sequences.

Sources: README.md

## 6. Integration with Other Features

Traffic inspection integrates with other HTTP Toolkit features to provide a complete HTTP debugging experience:

```mermaid
flowchart TD
    subgraph "Feature Integration"
        Interception["Traffic Interception"]
        Inspection["Traffic Inspection"]
        Rewriting["Traffic Rewriting"]
        Mocking["Endpoint Mocking"]
        Client["HTTP Client"]
    end
    
    Interception -->|"Captures Traffic For"| Inspection
    Inspection -->|"Identifies Issues For"| Rewriting
    Inspection -->|"Informs Rules For"| Mocking
    Inspection -->|"Provides Templates For"| Client
    Client -->|"Generates Traffic For"| Inspection
```

1. **With Traffic Interception**: Inspection displays traffic captured through HTTP Toolkit's interception mechanisms.
2. **With Traffic Rewriting**: Inspection helps identify issues that might require traffic modification.
3. **With Endpoint Mocking**: Analysis of real traffic helps in creating accurate mock responses.
4. **With HTTP Client**: Inspected requests can be used as templates for new requests via the built-in HTTP client.

Sources: README.md

## 7. Technical Implementation

The traffic inspection functionality is primarily implemented in the HTTP Toolkit UI component, which receives intercepted traffic data from the Server component. The Mockttp proxy is responsible for the actual interception of traffic.

```mermaid
flowchart TD
    subgraph "Technical Components"
        MockttpProxy["Mockttp Proxy Library"]
        ServerComponent["HTTP Toolkit Server"]
        UIComponent["HTTP Toolkit UI"]
        
        MockttpProxy -->|"Intercepts and Forwards\nRequests & Responses"| ServerComponent
        ServerComponent -->|"Processes and\nTransfers HTTP Data"| UIComponent
        UIComponent -->|"Renders and\nEnables Interaction"| UserInterface["User Interface"]
    end
    
    subgraph "UI Implementation"
        ReactApp["React Application"]
        ExchangeStore["Exchange Data Store"]
        UIRenderers["Content Renderers"]
        FilterEngine["Filter Engine"]
        
        ReactApp --> ExchangeStore
        ReactApp --> UIRenderers
        ReactApp --> FilterEngine
        
        ExchangeStore -->|"Provides Data To"| UIRenderers
        FilterEngine -->|"Controls Visibility In"| UIRenderers
    end
```

The UI application uses React components to render the different parts of the inspection interface, with specialized renderers for different content types and formats. The traffic data is stored in a structured format that allows for efficient filtering and searching.

Sources: README.md

## 8. Summary

HTTP Toolkit's traffic inspection capabilities provide a comprehensive system for examining HTTP(S) traffic in detail. The combination of a clear visualization interface, powerful filtering, and advanced analysis features makes it a valuable tool for developers working with web APIs, microservices, and HTTP-based applications.

The inspection features allow users to:
- View complete HTTP request and response details
- Understand headers and status codes with inline documentation
- Analyze body content with syntax highlighting and folding
- Filter traffic to focus on relevant exchanges
- Measure performance characteristics of HTTP interactions

These capabilities form the foundation for HTTP Toolkit's debugging, testing, and development workflows.

Sources: README.md

---

# Page: Traffic Rewriting

# Traffic Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers HTTP Toolkit's Traffic Rewriting system, which enables users to modify HTTP(S) requests and responses as they pass through the proxy. Traffic rewriting allows real-time modification of headers, bodies, and other aspects of HTTP traffic, either automatically through rules or manually through breakpoints.

For information about how traffic is initially intercepted, see [Traffic Interception](#3.1). For information about creating mock endpoints that return entirely fabricated responses without forwarding requests to real servers, see [Endpoint Mocking](#3.4).

## System Overview

HTTP Toolkit's traffic rewriting capabilities allow two primary methods of modifying intercepted traffic:

1. **Breakpoint Rewriting**: Pausing requests or responses for interactive editing in the UI
2. **Rule-based Rewriting**: Applying predefined transformations automatically based on matching criteria

```mermaid
flowchart TD
    subgraph "Traffic Rewriting System"
        Client["Client"] -->|"HTTP(S) Request"| Mockttp["mockttp Proxy"]
        Mockttp -->|"Matches Rule?"| RuleEngine["Rule Matcher"]
        
        RuleEngine -->|"Yes"| Rewriting["Apply Transformations"]
        RuleEngine -->|"No"| NoChange["No Modification"]
        
        RuleEngine -->|"Breakpoint?"| Breakpoint["Pause for Editing"]
        Breakpoint -->|"User Edits"| Rewriting
        
        Rewriting --> ForwardReq["Forward Request"]
        NoChange --> ForwardReq
        
        ForwardReq --> Target["Target Server"]
        Target -->|"Response"| Mockttp
        
        Mockttp -->|"Response Rewriting"| RespRules["Response Rules"]
        RespRules --> ReturnResp["Return to Client"]
        ReturnResp --> Client
    end
```

Sources: README.md

## Architecture

Traffic rewriting functionality spans several components across the HTTP Toolkit codebase:

```mermaid
flowchart TD
    subgraph "UI Layer"
        UI["httptoolkit-ui"]
        RuleList["RuleList Component"]
        RuleEditor["RuleEditor Component"]
        BreakpointEditor["BreakpointEditor Component"]
        ReqEditor["RequestEditor Component"]
        RespEditor["ResponseEditor Component"]
    end
    
    subgraph "Server Layer"
        Server["httptoolkit-server"]
        RuleManager["Rule Management"]
        ProxyController["Proxy Controller"]
    end
    
    subgraph "Proxy Layer"
        Mockttp["mockttp Library"]
        Matchers["Rule Matchers"]
        Handlers["Request/Response Handlers"]
        Transformers["Traffic Transformers"]
        CompletionCheckers["Completion Checkers"]
    end
    
    UI --> RuleList
    UI --> RuleEditor
    UI --> BreakpointEditor
    UI --> ReqEditor
    UI --> RespEditor
    
    RuleList --> Server
    RuleEditor --> Server
    BreakpointEditor --> Server
    
    Server --> RuleManager
    Server --> ProxyController
    
    ProxyController --> Mockttp
    
    Mockttp --> Matchers
    Mockttp --> Handlers
    Mockttp --> Transformers
    Mockttp --> CompletionCheckers
```

Sources: README.md

## Breakpoint Rewriting

Breakpoints allow users to pause HTTP traffic, examine it, modify it in the UI, and then continue processing. This is implemented as a special type of request/response handler in the mockttp library.

### Breakpoint Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Mockttp as "mockttp Proxy"
    participant Server as "HTTP Toolkit Server"
    participant UI as "HTTP Toolkit UI"
    participant User
    
    Client->>Mockttp: HTTP Request
    Mockttp->>Mockttp: Match against breakpoint rules
    
    alt Matches Request Breakpoint
        Mockttp->>Server: Pause request processing
        Server->>UI: Notify of breakpoint
        UI->>User: Display request editor
        User->>UI: Edit request
        UI->>Server: Submit modified request
        Server->>Mockttp: Resume with modified request
    end
    
    Mockttp->>Target: Forward request
    Target->>Mockttp: HTTP Response
    
    alt Matches Response Breakpoint
        Mockttp->>Server: Pause response processing
        Server->>UI: Notify of breakpoint
        UI->>User: Display response editor
        User->>UI: Edit response
        UI->>Server: Submit modified response
        Server->>Mockttp: Resume with modified response
    end
    
    Mockttp->>Client: Return (possibly modified) response
```

Sources: README.md

### Breakpoint Implementation

The breakpoint system is built on three key components:

1. **Breakpoint Rule Matchers**: Define when to pause traffic
2. **Breakpoint Handlers**: Pause traffic and notify the UI
3. **Resume APIs**: Continue processing with potentially modified data

## Rule-based Rewriting

HTTP Toolkit can automatically transform traffic based on user-defined rules. These rules consist of:

1. **Matchers**: Determine which requests or responses a rule applies to
2. **Transformers**: Define how to modify matching traffic

### Rule Execution Flow

```mermaid
flowchart TD
    Request["Incoming Request"] --> MatchEngine["Rule Matcher"]
    MatchEngine -->|"Match Found"| Transformers["Apply Transformers"]
    MatchEngine -->|"No Match"| NoTransform["No Transformation"]
    
    Transformers --> HeaderTransform["Header Transformer"]
    Transformers --> BodyTransform["Body Transformer"]
    Transformers --> StatusTransform["Status Code Transformer"]
    Transformers --> DelayTransform["Delay Transformer"]
    
    HeaderTransform --> Modified["Modified Request"]
    BodyTransform --> Modified
    StatusTransform --> Modified
    DelayTransform --> Modified
    NoTransform --> Unmodified["Unmodified Request"]
    
    Modified --> Forward["Forward to Target"]
    Unmodified --> Forward
```

Sources: README.md

### Matcher Types

The system supports various matcher types to target specific traffic:

- URL matchers (exact, wildcard, regex)
- Method matchers (GET, POST, etc.)
- Header matchers
- Query parameter matchers
- Body content matchers
- Client type matchers

### Transformer Types

Transformers modify different aspects of HTTP traffic:

- **Header transformers**: Add, modify, or remove headers
- **Body transformers**: Replace or transform request/response bodies
- **Status transformers**: Change response status codes
- **Delay transformers**: Add artificial latency

## Implementation Details

### Request Processing Pipeline

When a request is intercepted, it passes through the following pipeline:

```mermaid
flowchart TD
    Request["HTTP Request"] --> RequestEvent["onRequest Event"]
    RequestEvent --> RuleMatcher["Apply Rule Matchers"]
    
    RuleMatcher -->|"Match"| Transformer["Apply Transformers"]
    RuleMatcher -->|"No Match"| NoOp["No Operation"]
    
    Transformer --> |"Breakpoint?"| Break["Pause for UI"]
    Break -->|"Resume"| Forward["Forward Request"]
    
    Transformer -->|"No Breakpoint"| Forward
    NoOp --> Forward
    
    Forward --> Target["Target Server"]
    Target --> Response["HTTP Response"]
    
    Response --> ResponseEvent["onResponse Event"]
    ResponseEvent --> ResponseRules["Apply Response Rules"]
    ResponseRules --> ReturnToClient["Return to Client"]
```

Sources: README.md

### Key Components

The Traffic Rewriting system relies on several key components:

1. **Rule Configuration**: Interfaces for defining rewriting rules
2. **Rule Matching Engine**: Logic for determining which rules apply to traffic
3. **Transformation Pipeline**: Implementation of various traffic modifications
4. **Breakpoint Handler**: Special case of transformation involving user interaction

## Use Cases

HTTP Toolkit's Traffic Rewriting system can be used for various scenarios:

| Use Case | Description | Example Rule |
|----------|-------------|--------------|
| API Testing | Test how clients handle different responses | Change status codes or response bodies |
| Security Testing | Test authentication and authorization | Modify auth headers or tokens |
| Debugging | Isolate issues by altering requests | Change query parameters or request bodies |
| Performance Testing | Simulate network conditions | Add artificial delays to responses |
| API Development | Test client behavior with different responses | Transform response format (XML to JSON) |

## Integration with Other Features

Traffic Rewriting integrates with several other HTTP Toolkit systems:

1. **Traffic Interception** [#3.1]: Provides the foundation for capturing traffic that can be rewritten
2. **Traffic Inspection** [#3.2]: Allows examination of both original and modified traffic
3. **Endpoint Mocking** [#3.4]: While mocking creates entirely fabricated responses, rewriting modifies real traffic

The key distinction between rewriting and mocking is that rewriting modifies actual requests/responses passing through the proxy, while mocking short-circuits the request and returns a synthetic response without contacting the target server.

Sources: README.md

---

# Page: Endpoint Mocking

# Endpoint Mocking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains HTTP Toolkit's endpoint mocking system, which allows you to create mock HTTP endpoints that automatically respond to intercepted requests. Endpoint mocking is one of the core features of HTTP Toolkit, enabling testing, debugging, and development without requiring real backend services.

For information about intercepting traffic before it reaches your mock endpoints, see [Traffic Interception](#3.1). For details on modifying intercepted traffic on the fly instead of mocking responses, see [Traffic Rewriting](#3.3).

## Overview of Endpoint Mocking

Endpoint mocking creates predefined responses for specific HTTP requests, allowing you to:

1. Test client behavior with specific responses
2. Develop frontends without functioning backends
3. Simulate error conditions and edge cases
4. Replace unreliable or slow external services
5. Work offline without network access

HTTP Toolkit provides a powerful rule-based system for defining which requests should be mocked and how they should be handled.

```mermaid
flowchart TD
    subgraph "Client Applications"
        Browser["Browser"]
        Mobile["Mobile App"]
        Backend["Backend Service"]
    end

    subgraph "HTTP Toolkit"
        Mockttp["mockttp Proxy"]
        RuleEngine["Rule Engine"]
        MockRules["Mock Rules Repository"]
    end

    subgraph "External Services"
        API["Real API"]
        Database["Database"]
    end

    Browser --> Mockttp
    Mobile --> Mockttp
    Backend --> Mockttp
    
    Mockttp --> RuleEngine
    RuleEngine --> MockRules
    
    RuleEngine -->|"Matched Rule"| MockResponse["Generate Mock Response"]
    RuleEngine -->|"No Matching Rule"| API
    
    MockResponse --> Mockttp
    API --> Mockttp
    
    Mockttp --> Browser
    Mockttp --> Mobile
    Mockttp --> Backend
```

Sources: README.md:37-38

## Creating Mock Rules

Mock rules in HTTP Toolkit define what requests should be mocked and how. The rule system follows a matching approach where each incoming request is tested against your defined rules in priority order until a match is found.

### Rule Components

Each mock rule consists of two main parts:

1. **Matchers**: Criteria that determine which requests the rule applies to
2. **Handler**: What happens when a request matches the rule

```mermaid
classDiagram
    class "MockRule" {
        id: string
        priority: number
        activated: boolean
        matchers: Matcher[]
        handler: Handler
    }
    
    class "Matcher" {
        <<interface>>
        matches(request): boolean
    }
    
    class "UrlMatcher" {
        url: string
        matches(request): boolean
    }
    
    class "MethodMatcher" {
        method: string
        matches(request): boolean
    }
    
    class "HeaderMatcher" {
        header: string
        value: string
        matches(request): boolean
    }
    
    class "Handler" {
        <<interface>>
        handle(request): Response
    }
    
    class "FixedResponseHandler" {
        status: number
        headers: object
        body: string
        handle(request): Response
    }
    
    class "TimeoutHandler" {
        duration: number
        handle(request): never
    }
    
    class "CloseConnectionHandler" {
        handle(request): void
    }
    
    "MockRule" --> "Matcher" : has many
    "MockRule" --> "Handler" : has one
    "Matcher" <|-- "UrlMatcher"
    "Matcher" <|-- "MethodMatcher"
    "Matcher" <|-- "HeaderMatcher"
    "Handler" <|-- "FixedResponseHandler"
    "Handler" <|-- "TimeoutHandler"
    "Handler" <|-- "CloseConnectionHandler"
```

Sources: README.md:37-38

### Creating Rules in the UI

The HTTP Toolkit UI provides a visual interface for creating and managing mock rules. Rules are created in the "Mock" tab of the application, where you can:

1. Define matchers using simple forms
2. Set the response status, headers, and body
3. Configure advanced response behaviors
4. Reorder rules to change their priority

### Rule Matching Process

When a request is received, HTTP Toolkit processes it through the rule engine as follows:

```mermaid
flowchart TD
    Start["Receive Request"] --> FirstRule["Check First Rule"]
    FirstRule -->|"Matches"| ApplyRule1["Apply Rule Handler"]
    FirstRule -->|"Doesn't Match"| NextRule["Check Next Rule"]
    
    NextRule -->|"Matches"| ApplyRule2["Apply Rule Handler"]
    NextRule -->|"Doesn't Match"| MoreRules{"More Rules?"}
    
    MoreRules -->|"Yes"| NextRule
    MoreRules -->|"No"| Forward["Forward To Real Endpoint"]
    
    ApplyRule1 --> SendResponse["Send Response To Client"]
    ApplyRule2 --> SendResponse
    Forward --> SendResponse
```

Sources: README.md:37-38

## Types of Mock Responses

HTTP Toolkit supports several types of mock responses to simulate different scenarios:

### Fixed Responses

The most common type of mock response is a fixed HTTP response with a predefined status code, headers, and body.

Example use cases:
- Return a 200 OK with JSON data
- Serve static assets like images or HTML
- Return a specific error code like 404 or 500

### Calculated Responses

Dynamic responses can be generated based on the incoming request:

- Echo back request data in the response
- Transform request data using JavaScript functions
- Generate realistic-looking random data
- Base responses on request parameters, headers, or body content

### Connection Manipulation

HTTP Toolkit can also simulate various connection issues:

- **Timeouts**: Delay the response for a specified time or indefinitely
- **Connection Closing**: Abruptly close the connection without a response
- **Throttling**: Slow down the response transfer rate

### Request Forwarding

Instead of generating a response, you can have HTTP Toolkit forward the request elsewhere:

- Redirect to a different URL or service
- Forward the request with modifications
- Route different requests to different backends

```mermaid
flowchart TD
    Request["HTTP Request"] --> Mockttp["mockttp Proxy"]
    
    Mockttp --> RuleEngine["Rule Engine"]
    
    RuleEngine -->|"Fixed Response Rule"| FixedResponse["FixedResponseHandler"]
    RuleEngine -->|"Dynamic Response Rule"| DynamicResponse["DynamicResponseHandler"]
    RuleEngine -->|"Timeout Rule"| Timeout["TimeoutHandler"]
    RuleEngine -->|"Close Rule"| Close["CloseConnectionHandler"]
    RuleEngine -->|"Passthrough Rule"| Passthrough["PassThroughHandler"]
    RuleEngine -->|"Forward Rule"| Forward["ForwardingHandler"]
    
    FixedResponse --> Response["Send Response to Client"]
    DynamicResponse --> Response
    Timeout --> Response
    Close --> Response
    
    Passthrough --> External["External Service"]
    Forward --> Different["Different URL/Service"]
    
    External --> Response
    Different --> Response
```

Sources: README.md:37-38

## Advanced Mocking Features

### Conditional Mocking

You can create complex mocking scenarios by combining different matchers and using conditional logic:

- Apply different mocks based on request method (GET vs POST)
- Mock specific endpoints while passing through others
- Generate different responses based on request parameters

### Stateful Mocking

HTTP Toolkit can maintain state between requests to simulate real API behavior:

- Return different responses for sequential requests
- Implement mock pagination
- Simulate authentication flows

### WebSocket Mocking

In addition to HTTP requests, HTTP Toolkit can mock WebSocket connections:

- Simulate real-time data feeds
- Test WebSocket error handling
- Manipulate WebSocket frames

Sources: README.md:37-38

## Technical Implementation

HTTP Toolkit's endpoint mocking is built on top of the mockttp library, which provides the core functionality for intercepting and mocking HTTP(S) traffic.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "HTTP Toolkit Desktop"
        UI["HTTP Toolkit UI"]
        Server["HTTP Toolkit Server"]
    end
    
    subgraph "Mockttp Library"
        Proxy["HTTP(S) Proxy"]
        RuleEngine["Rule Engine"]
        Handlers["Response Handlers"]
        Matchers["Request Matchers"]
    end
    
    UI <-->|"Configure Rules"| Server
    Server <-->|"Control Proxy"| Proxy
    Server <-->|"Register Rules"| RuleEngine
    
    RuleEngine --> Matchers
    RuleEngine --> Handlers
    
    Proxy -->|"Process Request"| RuleEngine
    RuleEngine -->|"Execute Handler"| Proxy
```

Sources: README.md:73-76

### Rule Processing

The mockttp library handles the core logic of request matching and response generation:

1. When a request is received by the proxy, it's passed to the rule engine
2. The rule engine checks each registered rule in priority order
3. If a matching rule is found, its handler is executed
4. The handler generates a response or performs another action
5. The proxy returns the response to the client

### Performance Considerations

The rule engine is designed for efficiency:

- Rules are evaluated in order, so place frequently matching rules higher in the list
- Complex matchers (like regex or body matchers) are more expensive than simple ones
- Very large numbers of rules may impact performance

## Integration with Other Features

Endpoint mocking works seamlessly with HTTP Toolkit's other core features:

- **Traffic Interception**: All intercepted traffic can be processed by mock rules
- **Traffic Inspection**: Mocked responses are recorded and can be inspected like any other
- **Traffic Rewriting**: You can combine mocking with on-the-fly request/response editing

## Example Use Cases

| Use Case | Implementation |
|----------|----------------|
| Frontend Development | Mock backend APIs to return test data |
| API Testing | Simulate various API responses including errors |
| Offline Development | Mock external dependencies to work without internet |
| Performance Testing | Simulate slow responses or timeouts |
| Security Testing | Mock vulnerable endpoints for pentesting |
| Regression Testing | Replay recorded responses consistently |

Sources: README.md:29-39

## Conclusion

HTTP Toolkit's endpoint mocking system provides a powerful way to control HTTP(S) traffic for development, testing, and debugging purposes. By creating rules that match specific requests and defining how they should be handled, you can simulate any backend behavior without modifying your application code.

The flexible rule system allows for both simple use cases (like returning a fixed JSON response) and complex scenarios (like stateful APIs with authentication). Combined with HTTP Toolkit's other features, endpoint mocking gives you complete control over your application's HTTP(S) traffic.

---

# Page: Development and Community

# Development and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feedback.md](.github/ISSUE_TEMPLATE/feedback.md)
- [README.md](README.md)

</details>



This document provides essential information for developers interested in contributing to HTTP Toolkit. It covers the project structure, contribution process, issue reporting guidelines, and licensing model. For information about specific features of HTTP Toolkit, see [Features](#3).

## Project Structure

HTTP Toolkit is organized as a set of interconnected repositories within the [httptoolkit GitHub organization](https://github.com/httptoolkit). Each repository has a specific purpose and functionality within the overall system.

```mermaid
flowchart TD
    subgraph "HTTP Toolkit Organization"
        Website["httptoolkit-website<br>Marketing, docs & blog"]
        UI["httptoolkit-ui<br>TypeScript + React app<br>Core UI functionality"]
        Server["httptoolkit-server<br>TypeScript + Node.js<br>Backend services"]
        Mockttp["mockttp<br>HTTP(S) proxy library"]
        Android["httptoolkit-android<br>Native Kotlin/Java app"]
        Desktop["httptoolkit-desktop<br>Electron wrapper"]
        
        Desktop --> UI
        Desktop --> Server
        Server --> Mockttp
        
        classDef repo fill:#f9f9f9,stroke:#333,stroke-width:1px;
        class Website,UI,Server,Mockttp,Android,Desktop repo;
    end
```

Sources: [README.md:69-77]()

The main repositories and their functions:

| Repository | Description | Technology Stack |
|------------|-------------|-----------------|
| [httptoolkit-website](https://github.com/httptoolkit/httptoolkit-website) | Marketing site, blog, and documentation | - |
| [httptoolkit-ui](https://github.com/httptoolkit/httptoolkit-ui) | The core user interface that handles most functionality | TypeScript + React |
| [httptoolkit-server](https://github.com/httptoolkit/httptoolkit-server) | Backend functionality for proxy management and client interception | TypeScript + Node.js |
| [mockttp](https://github.com/httptoolkit/mockttp) | The HTTP(S) proxy library that powers traffic interception | TypeScript |
| [httptoolkit-android](https://github.com/httptoolkit/httptoolkit-android) | Native Android app for certificate trust & interception | Kotlin + Java |
| [httptoolkit-desktop](https://github.com/httptoolkit/httptoolkit-desktop) | Combines UI & server into installable desktop app | TypeScript + Electron |

Sources: [README.md:69-77]()

## Contribution Process

HTTP Toolkit welcomes various types of contributions from the community. All contributors receive free HTTP Toolkit Pro accounts as recognition for their efforts.

```mermaid
flowchart LR
    subgraph "Types of Contributions"
        Code["Code Contributions"]
        Docs["Documentation"]
        Content["Articles & Blog Posts"]
        Bugs["Bug Reports"]
        Security["Security Reports"]
        Other["Other Helpful Work"]
    end
    
    subgraph "Contribution Flow"
        Find["Find Issue/Feature<br>to Work On"]
        Fork["Fork Repository"]
        Develop["Develop Changes"]
        PR["Submit PR/Contribution"]
        Review["Review Process"]
        Merge["Merge & Release"]
        Reward["Free Pro Account"]
    end
    
    Find --> Fork --> Develop --> PR --> Review --> Merge --> Reward
    
    Code & Docs & Content & Bugs & Security & Other --> Find
```

Sources: [README.md:57-62]()

### How to Contribute

1. **Find an area to contribute**: Check the [open issues](https://github.com/httptoolkit/httptoolkit/issues) for ideas or to see what features users are requesting.

2. **Choose a repository**: Based on what you want to contribute to, select the appropriate repository from the GitHub organization.

3. **Follow repository-specific guidelines**: Each repository has its own README with setup instructions.

4. **Make your contribution**: This can be code, documentation, bug reports, or anything else that helps the project.

5. **Claim your Pro account**: After making a contribution, [contact HTTP Toolkit](https://httptoolkit.com/contact) with the email you'd like associated with your Pro account.

Sources: [README.md:59-62](), [README.md:77-78]()

## Issue Reporting and Feedback

HTTP Toolkit uses a structured process for collecting user feedback and bug reports to ensure effective issue management.

```mermaid
flowchart TD
    User["User"] --> HasFeedback["Has Feedback"]
    
    HasFeedback --> Question["Question/Help"]
    HasFeedback --> Bug["Bug Report"]
    HasFeedback --> Feature["Feature Suggestion"]
    
    Question --> StackOverflow["Stack Overflow<br>with http-toolkit tag"]
    
    Bug --> CheckExisting{"Check Existing<br>Issues"}
    Feature --> CheckExisting
    
    CheckExisting -->|"New Issue"| FillTemplate["Fill Issue Template"]
    CheckExisting -->|"Already Reported"| VoteExisting["Vote on Existing Issue<br>:+1: Reaction"]
    
    FillTemplate --> Submit["Submit GitHub Issue"]
    
    Submit --> Triage["Triage by Maintainers"]
    VoteExisting --> Prioritization["Prioritization<br>Based on Votes"]
    
    Triage --> Implementation["Implementation"]
    Prioritization --> Implementation
```

Sources: [.github/ISSUE_TEMPLATE/bug.yml](), [.github/ISSUE_TEMPLATE/feedback.md](), [.github/ISSUE_TEMPLATE/config.yml]()

### Bug Reports

For bug reports, HTTP Toolkit uses a structured issue template that collects:

1. Reproduction steps
2. Frequency of the issue
3. Operating system information
4. Details of involved applications/devices
5. Error screenshots (if applicable)
6. Additional context

Before submitting a bug report, users are encouraged to search for existing reports of the same issue.

Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-80]()

### Feature Suggestions

Feature suggestions follow a similar process:

1. Check if the feature has already been suggested
2. Use the feature suggestion template to describe the idea
3. Let others vote on the suggestion using GitHub reactions

The most popular feature suggestions (sorted by reaction count) help guide the project's roadmap.

Sources: [.github/ISSUE_TEMPLATE/feedback.md:1-24](), [.github/ISSUE_TEMPLATE/config.yml:9-12]()

### Support Questions

For help using HTTP Toolkit, users are directed to ask questions on Stack Overflow with the `http-toolkit` tag, keeping the GitHub issue tracker focused on development feedback.

Sources: [.github/ISSUE_TEMPLATE/config.yml:3-8]()

## Licensing Model

HTTP Toolkit uses a dual licensing approach:

```mermaid
flowchart LR
    subgraph "HTTP Toolkit Codebase"
        direction TB
        
        subgraph "HTTP Toolkit-Specific Components"
            UI["httptoolkit-ui"]
            Server["httptoolkit-server"]
            Desktop["httptoolkit-desktop"]
            Android["httptoolkit-android"]
            Website["httptoolkit-website"]
        end
        
        subgraph "General-Purpose Libraries"
            Mockttp["mockttp"]
            OtherLibs["Other reusable libraries"]
        end
    end
    
    HTTP_Specific["AGPL License<br>Ensures derivatives<br>remain open source"] --> UI & Server & Desktop & Android & Website
    Permissive["Apache-2/MIT Licenses<br>More permissive for<br>general-purpose use"] --> Mockttp & OtherLibs
```

Sources: [README.md:65-68]()

- **Copyleft AGPL**: Used for HTTP Toolkit-specific components, ensuring that all direct derivative projects are also open-source.

- **Permissive Apache-2/MIT**: Used for general-purpose, reusable libraries to allow broader adoption and usage.

This licensing model supports HTTP Toolkit's commitment to open-source development while ensuring sustainable ongoing development.

Sources: [README.md:65-68]()

## Funding Model

HTTP Toolkit is sustainably funded through multiple channels:

1. **Pro users**: Individual users who purchase Pro subscriptions
2. **EU's Horizon 2020**: Funding received as part of NGI Pointer
3. **NLnet**: Funding received as part of NGI Zero Entrust

This mixed funding model helps maintain the project's independence and sustainability while keeping the entire codebase open source.

Sources: [README.md:4]()

---

# Page: Issue Reporting

# Issue Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feedback.md](.github/ISSUE_TEMPLATE/feedback.md)

</details>



## Purpose and Scope

This document describes the process for reporting issues, suggesting features, and seeking help with HTTP Toolkit. It covers the structured feedback system implemented through GitHub issue templates and provides guidance on how to effectively communicate with the development team.

For information about licensing and contribution guidelines, see [Licensing](#4.2).

## Types of Feedback

HTTP Toolkit accepts three primary types of feedback, each with its own dedicated channel:

1. **Bug Reports** - For reporting errors, unexpected behavior, or functionality that doesn't work as intended
2. **Feature Suggestions** - For suggesting new features or improvements to existing functionality
3. **Help Requests** - For questions about how to use HTTP Toolkit

```mermaid
flowchart TD
    User["User with Feedback"]
    User --> BugReport["Bug Report"]
    User --> FeatureSuggestion["Feature Suggestion"]
    User --> HelpRequest["Help Request"]
    
    BugReport --> BugTemplate["GitHub Bug Template"]
    FeatureSuggestion --> CheckExisting["Check Existing Issues"]
    HelpRequest --> StackOverflow["Stack Overflow"]
    
    CheckExisting --> Exists{"Issue Exists?"}
    Exists -->|"Yes"| VoteExisting["Vote on Existing Issue"]
    Exists -->|"No"| CreateFeature["Create Feature Request"]
    
    BugTemplate --> GithubIssue["GitHub Issue"]
    CreateFeature --> GithubIssue
    VoteExisting --> PriorityQueue["Development Priority Queue"]
    GithubIssue --> PriorityQueue
```

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-12](), [.github/ISSUE_TEMPLATE/bug.yml:1-4](), [.github/ISSUE_TEMPLATE/feedback.md:1-4]()

## Bug Reporting Process

When encountering a bug in HTTP Toolkit, users should report it using the dedicated bug template on GitHub. This ensures that sufficient information is provided for developers to reproduce and fix the issue.

### Bug Report Template Structure

The bug report template captures essential information through a structured format:

```mermaid
flowchart TD
    BugTitle["Bug Title"]
    Validation["Validation Check"]
    ReproSteps["Reproduction Steps"]
    Frequency["Bug Frequency"]
    OS["Operating System"]
    RelatedApps["Related Apps/Devices"]
    Screenshots["Error Screenshots"]
    AdditionalInfo["Additional Information"]
    
    BugTitle --> Validation
    Validation --> ReproSteps
    ReproSteps --> Frequency
    Frequency --> OS
    OS --> RelatedApps
    RelatedApps --> Screenshots
    Screenshots --> AdditionalInfo
```

### Required Information for Bug Reports

| Section | Description | Required |
|---------|-------------|----------|
| Title | Brief description of the bug | Yes |
| Existing issue check | Verification that the bug hasn't been reported before | Yes |
| Reproduction steps | Detailed steps to reproduce the bug | Yes |
| Frequency | How often the bug occurs (Every time, Often, Sometimes, Once) | Yes |
| Operating system | OS and version where the bug was encountered | Yes |
| Other apps/devices | Details of other involved applications or devices | No |
| Error screenshot | Visual evidence of the error | No |
| Additional information | Any other relevant details | No |

Sources: [.github/ISSUE_TEMPLATE/bug.yml:5-80]()

## Feature Suggestion Process

HTTP Toolkit encourages users to suggest improvements and new features through a dedicated feature request template. Before creating a new feature suggestion, users should check existing issues to avoid duplication.

### Feature Suggestion Workflow

```mermaid
flowchart TD
    User["User with Feature Idea"]
    User --> SearchExisting["Search Existing Issues"]
    SearchExisting --> Decision{"Feature Already Suggested?"}
    
    Decision -->|"Yes"| VoteExisting["Vote with :+1: Reaction"]
    Decision -->|"No"| CreateNew["Create New Feature Suggestion"]
    
    CreateNew --> Template["Use Feature Suggestion Template"]
    Template --> GithubIssue["GitHub Issue"]
    
    VoteExisting --> PriorityQueue["Development Priority Queue"]
    GithubIssue --> PriorityQueue
```

### Best Practices for Feature Suggestions

1. **Search first** - Check existing issues to avoid duplication
2. **Be specific** - Clearly describe the desired functionality
3. **Explain the value** - Describe how the feature would benefit users
4. **Stay engaged** - Respond to questions or requests for clarification

Sources: [.github/ISSUE_TEMPLATE/feedback.md:5-24](), [.github/ISSUE_TEMPLATE/config.yml:9-12]()

## Getting Help

For questions about using HTTP Toolkit, the recommended channel is Stack Overflow with the `http-toolkit` tag. This helps build a searchable knowledge base that benefits all users.

```mermaid
flowchart TD
    User["User with Question"]
    User --> SearchSO["Search Stack Overflow"]
    SearchSO --> Found{"Answer Found?"}
    
    Found -->|"Yes"| UseExisting["Use Existing Answer"]
    Found -->|"No"| AskNew["Ask New Question"]
    
    AskNew --> AddTag["Add 'http-toolkit' Tag"]
    AddTag --> SOQuestion["Stack Overflow Question"]
    SOQuestion --> Community["Community Response"]
```

The issue tracker is specifically reserved for bug reports and feature suggestions, not for general support questions.

Sources: [.github/ISSUE_TEMPLATE/config.yml:3-8]()

## Issue Management System

The entire issue reporting system is designed to efficiently categorize and prioritize feedback while directing users to the appropriate channels.

```mermaid
flowchart TD
    subgraph "Input Channels"
        Bug["Bug Reports"]
        Feature["Feature Suggestions"]
        Help["Help Requests"]
    end
    
    subgraph "Processing Systems"
        BugGH["GitHub Issues (bugs)"]
        FeatureGH["GitHub Issues (features)"]
        SO["Stack Overflow"]
        Voting["Issue Voting System"]
    end
    
    subgraph "Outcome"
        Fixes["Bug Fixes"]
        NewFeatures["New Features"]
        Support["User Support"]
    end
    
    Bug --> BugGH
    Feature --> FeatureGH
    Help --> SO
    
    BugGH --> Fixes
    FeatureGH --> Voting
    Voting --> NewFeatures
    SO --> Support
```

The project prioritizes issues based on severity (for bugs) and community interest through voting (for feature suggestions). This voting system allows the community to influence the direction of development by adding :+1: reactions to issues they consider important.

Sources: [.github/ISSUE_TEMPLATE/config.yml:9-12](), [.github/ISSUE_TEMPLATE/feedback.md:21-24]()

## Template Implementation

The issue templates are implemented as YAML and Markdown files in the `.github/ISSUE_TEMPLATE/` directory:

- `bug.yml` - Structured template for bug reports with specific fields
- `feedback.md` - Markdown template for feature suggestions
- `config.yml` - Configuration file that controls issue creation options and provides links to alternative channels

These templates are automatically presented to users when they attempt to create a new issue in the GitHub repository, ensuring that they follow the structured feedback process.

Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-80](), [.github/ISSUE_TEMPLATE/feedback.md:1-24](), [.github/ISSUE_TEMPLATE/config.yml:1-12]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains HTTP Toolkit's licensing model, including the licenses applied to different components, the business model that supports development, and how contributions relate to licensing. This is part of the development and community documentation—for information about reporting bugs or requesting features, see [Issue Reporting](#4.1).

## Overview of Licensing Approach

HTTP Toolkit is a 100% open-source project that employs a dual-licensing strategy, utilizing different licenses for different components based on their purpose and scope.

```mermaid
flowchart TD
    project["HTTP Toolkit Project"] --> toolkit["HTTP Toolkit-specific Components"]
    project --> libraries["General-purpose Reusable Libraries"]
    
    toolkit --> agpl["AGPL License"]
    libraries --> permissive["Apache-2/MIT Licenses"]
    
    agpl --> copyleft["Ensures Derivative Works\nRemain Open Source"]
    permissive --> reuse["Enables Flexible Reuse\nin Other Projects"]
```

Sources: [README.md:66-68]()

## License Distribution by Component

The HTTP Toolkit ecosystem divides its licensing between AGPL for toolkit-specific components and more permissive licenses for general-purpose libraries.

| Component | License | Purpose |
|-----------|---------|---------|
| HTTP Toolkit UI | AGPL | Core TypeScript/React application |
| HTTP Toolkit Server | AGPL | Backend server providing proxy functionality |
| HTTP Toolkit Desktop | AGPL | Electron wrapper combining UI and server |
| HTTP Toolkit Website | AGPL | Marketing, blog, and documentation site |
| HTTP Toolkit for Android | AGPL | Android certificate and proxy management |
| Mockttp | Apache-2/MIT | Reusable HTTP(S) proxy library |
| Other utility libraries | Apache-2/MIT | General-purpose reusable code |

```mermaid
flowchart TD
    subgraph "Licensed under AGPL"
        ui["httptoolkit-ui"]
        server["httptoolkit-server"]
        desktop["httptoolkit-desktop"]
        website["httptoolkit-website"]
        android["httptoolkit-android"]
    end
    
    subgraph "Licensed under Apache-2/MIT"
        mockttp["mockttp"]
        utils["Other Utility Libraries"]
    end
    
    project["HTTP Toolkit Project"] --> ui
    project --> server
    project --> desktop
    project --> website
    project --> android
    project --> mockttp
    project --> utils
```

Sources: [README.md:66-77]()

## Business Model and Open Source

HTTP Toolkit follows an "open-core" style business model where all code—including paid features—is open source, while sustaining development through multiple funding sources.

```mermaid
flowchart TD
    funding["HTTP Toolkit Funding Sources"] --> pro["Pro Subscriptions"]
    funding --> grants["Grant Funding"]
    funding --> community["Community Support"]
    
    grants --> eu["EU Horizon 2020\n(NGI Pointer)"]
    grants --> nlnet["NLnet\n(NGI Zero Entrust)"]
    
    pro --> revenue["Subscription Revenue"]
    
    revenue --> development["Sustains Ongoing Development"]
    eu --> development
    nlnet --> development
```

Sources: [README.md:2-4]()

## Pro Features and Access Model

Although all HTTP Toolkit code is open source, Pro features require a license key for activation. This creates a sustainable model that keeps development ongoing while maintaining open source principles.

```mermaid
flowchart TD
    features["HTTP Toolkit Features"] --> free["Free Features"]
    features --> pro["Pro Features"]
    
    pro --> key["Requires License Key for Activation"]
    
    access["Ways to Access Pro"] --> subscription["Paid Subscription"]
    access --> contributions["Project Contributions"]
    
    contributions --> code["Code Contributions"]
    contributions --> docs["Documentation Improvements"]
    contributions --> articles["Articles & Blog Posts"]
    contributions --> bugs["Bug & Security Reports"]
    contributions --> other["Other Valuable Contributions"]
    
    subscription --> key
    contributions --> freepro["Free Pro Account"]
    freepro --> key
```

Sources: [README.md:59-61]()

## Contributor Access to Pro Features

All contributors to HTTP Toolkit receive free access to Pro features as a way to recognize and reward contributions that help drive the project forward.

### Eligibility for Free Pro Accounts

```mermaid
sequenceDiagram
    participant Contributor
    participant Project as "HTTP Toolkit Project"
    participant Maintainer as "Project Maintainer"
    participant Account as "Pro Account System"
    
    Contributor->>Project: Makes valuable contribution
    Note over Contributor,Project: Code, documentation, articles,<br/>bug reports, etc.
    Contributor->>Maintainer: Contacts with email for account
    Maintainer->>Account: Creates Pro account
    Account->>Contributor: Provides Pro access
```

Sources: [README.md:59-61]()

## License Implications

The dual-licensing approach has specific implications for different stakeholders:

### For Users

- All source code is publicly available and can be inspected
- Free tier provides core functionality 
- Pro subscription funds ongoing development

### For Developers

- Modifications to HTTP Toolkit components (UI, Server, Desktop, etc.) are subject to AGPL
  - Changes must be shared if the modified version is distributed
  - Ensures the project remains open source
- Reusable libraries like Mockttp can be used under Apache-2/MIT terms
  - Can be incorporated into commercial products
  - No requirement to open-source incorporating projects

```mermaid
flowchart TD
    implications["License Implications"] --> users["For Users"]
    implications --> developers["For Developers"]
    
    users --> inspect["Can Inspect All Source Code"]
    users --> freetier["Can Use Free Tier"]
    users --> support["Can Support Development\nvia Pro Subscription"]
    
    developers --> toolkit["When Modifying HTTP Toolkit"]
    developers --> libs["When Using Libraries\n(e.g., Mockttp)"]
    
    toolkit --> agpl["Subject to AGPL"]
    agpl --> sharesource["Must Share Source\nof Modified Versions"]
    
    libs --> permissive["Subject to Apache-2/MIT"]
    permissive --> commercial["Can Use in\nCommercial Projects"]
```

Sources: [README.md:66-68]()

## Accessing Source Code

The entire HTTP Toolkit project is available in the GitHub organization, with all components, including those powering Pro features, completely open source:

- [httptoolkit-ui](https://github.com/httptoolkit/httptoolkit-ui): Core application UI
- [httptoolkit-server](https://github.com/httptoolkit/httptoolkit-server): Backend server component
- [mockttp](https://github.com/httptoolkit/mockttp): HTTP(S) proxy library
- [httptoolkit-android](https://github.com/httptoolkit/httptoolkit-android): Android companion app
- [httptoolkit-desktop](https://github.com/httptoolkit/httptoolkit-desktop): Electron desktop application
- [httptoolkit-website](https://github.com/httptoolkit/httptoolkit-website): Marketing site and documentation

Sources: [README.md:65-77]()