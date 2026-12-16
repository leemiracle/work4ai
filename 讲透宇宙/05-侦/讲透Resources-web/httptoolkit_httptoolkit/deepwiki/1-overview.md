<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/httptoolkit · page 1 Overview · fetched 2026-11-16 -->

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

