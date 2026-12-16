<!-- source: DeepWiki mcp.deepwiki.com · repo NetEase/pomelo · page 1 Overview of Pomelo · fetched 2026-11-12 -->

# Overview of Pomelo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- History.md
- LICENSE
- README.md
- lib/pomelo.js
- package.json

</details>



Pomelo is a fast, scalable game server framework for Node.js designed for multiplayer games and real-time applications. This document provides a high-level overview of the Pomelo framework, its architecture, and key features to help developers understand its purpose and functionality.

## Introduction

Pomelo provides the basic development framework and many related components, including libraries and tools for building game servers. While specifically optimized for game development, Pomelo's distributed architecture also makes it suitable for other real-time web applications that require scalability, such as chat systems and message push services.

Sources: [README.md:1-5](), [package.json:19-26]()

## Core Features

Pomelo offers several key features that make it valuable for game development:

| Feature | Description |
|---------|-------------|
| **Scalable Architecture** | Multi-process, distributed design that can easily scale horizontally |
| **Real-time Support** | Optimized for low-latency communication and high concurrency |
| **Simple API** | Easy-to-use request, response, and broadcast interfaces |
| **Lightweight Development** | Convention over configuration approach with minimal setup |
| **Multiple Client Support** | Support for JavaScript, Flash, Android, iOS, Cocos2d-x, and C clients |
| **Extensibility** | Plugin architecture that allows easy addition of new features |
| **Development Tools** | Command-line tools, admin console, and performance testing utilities |

Sources: [README.md:17-46](), [package.json:19-26]()

## System Architecture

Pomelo implements a distributed architecture that separates frontend servers from backend servers to improve scalability.

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Applications"]
    end
    
    subgraph "Server Layer"
        Client -->|"Connect"| FE["Frontend Servers"]
        FE -->|"RPC"| BE["Backend Servers"]
        
        subgraph "Master Server"
            MS["Master"] -->|"Manages"| FE
            MS -->|"Manages"| BE
            MS -->|"Monitors"| Admin["Admin Console"]
        end
    end
    
    subgraph "Pomelo Core"
        App["Application"] -->|"Uses"| Components
        Components -->|"Include"| Connector["Connector System"]
        Components -->|"Include"| Channel["Channel System"]
        Components -->|"Include"| Session["Session System"]
        Components -->|"Include"| Monitor["Monitor System"]
        Components -->|"Include"| RPC["RPC System"]
        Components -->|"Include"| Proto["Protobuf System"]
    end
    
    CLI["Pomelo CLI"] -->|"Manages"| MS
```

Sources: [lib/pomelo.js:1-131](), [README.md:24-29]()

## Component Structure

Pomelo is built around a component-based architecture where each component handles a specific aspect of the system's functionality:

```mermaid
graph TD
    App["Application"] -->|"Loads"| Components
    
    subgraph "Connection Layer"
        Components -->|"Includes"| Connector["ConnectorComponent"]
        Connector -->|"Uses"| HybridConnector["HybridConnector"]
        Connector -->|"Uses"| SioConnector["SocketIOConnector"]
        Connector -->|"Uses"| MqttConnector["MqttConnector"]
        Connector -->|"Uses"| UdpConnector["UdpConnector"]
    end
    
    subgraph "Communication Layer"
        Components -->|"Includes"| ChannelService["ChannelService"]
        Components -->|"Includes"| SessionService["SessionService"]
        Components -->|"Includes"| BackendSessionService["BackendSessionService"]
    end
    
    subgraph "Routing Layer"
        Components -->|"Includes"| HandlerService["HandlerService"]
        Components -->|"Includes"| FilterService["FilterService"]
        Components -->|"Includes"| ServerComponent["ServerComponent"]
    end
    
    subgraph "RPC Layer"
        Components -->|"Includes"| ProxyComponent["ProxyComponent"]
        Components -->|"Includes"| RemoteComponent["RemoteComponent"]
    end
    
    subgraph "Protocol Layer"
        Components -->|"Includes"| ProtobufComponent["ProtobufComponent"]
        Components -->|"Includes"| DictionaryComponent["DictionaryComponent"]
    end
```

Sources: [lib/pomelo.js:93-102](), [lib/pomelo.js:52-56]()

## Request Processing Flow

The following sequence diagram illustrates how client requests are processed through the Pomelo framework:

```mermaid
sequenceDiagram
    participant Client
    participant Connector as "Connector"
    participant FilterService as "FilterService"
    participant HandlerService as "HandlerService"
    participant BackendServer as "BackendServer"
    
    Client->>Connector: Send Request
    Connector->>Connector: Decode Message
    Connector->>FilterService: Run Global Before Filters
    FilterService->>FilterService: Run Before Filters
    
    alt Frontend Handler
        FilterService->>HandlerService: Process with local handler
    else Backend Handler
        FilterService->>BackendServer: Forward via RPC
        BackendServer->>HandlerService: Process with backend handler
        HandlerService-->>BackendServer: Response
        BackendServer-->>FilterService: Response
    end
    
    FilterService->>FilterService: Run After Filters
    FilterService->>FilterService: Run Global After Filters
    FilterService-->>Connector: Response
    Connector->>Connector: Encode Message
    Connector-->>Client: Send Response
```

Sources: [lib/pomelo.js:104-113]()

## Server Types

Pomelo uses different server types to handle different aspects of application functionality:

| Server Type | Purpose |
|-------------|---------|
| **Frontend Servers** | Handle client connections, including WebSocket, Socket.IO, MQTT, or UDP |
| **Backend Servers** | Handle game/application logic, such as areas, chat, or authentication |
| **Master Server** | Manages and monitors all other servers in the system |

Sources: [README.md:51-53]()

## Creating a Pomelo Application

Pomelo provides a simple API to create and initialize applications:

```javascript
const pomelo = require('pomelo');
const app = pomelo.createApp();

app.configure('production', 'connector', function() {
    // Configuration for connector servers in production environment
});

app.configure('production', 'area', function() {
    // Configuration for area servers in production environment
});

app.start();
```

The application object serves as the central entry point, providing methods to configure components, define routes, and manage the application lifecycle.

Sources: [lib/pomelo.js:74-79]()

## Connectors

Pomelo supports multiple connector types to handle different client connection protocols:

- **HybridConnector**: Supports both WebSocket and TCP connections
- **SocketIOConnector**: Uses Socket.IO for real-time communication
- **MqttConnector**: Uses MQTT protocol for lightweight messaging
- **UdpConnector**: Uses UDP for fast, connectionless communication

Sources: [lib/pomelo.js:52-56]()

## Component Auto-Loading

Pomelo automatically loads components, filters, and RPC filters from predefined directories:

```mermaid
graph TD
    Pomelo["Pomelo"] -->|"Auto-loads"| Components["Components Directory"]
    Pomelo -->|"Auto-loads"| HandlerFilters["Handler Filters Directory"]
    Pomelo -->|"Auto-loads"| RPCFilters["RPC Filters Directory"]
    
    Components -->|"Creates"| ComponentObjects["Component Objects"]
    HandlerFilters -->|"Creates"| FilterObjects["Filter Objects"]
    RPCFilters -->|"Creates"| RPCFilterObjects["RPC Filter Objects"]
    
    ComponentObjects -->|"Registered as"| PomeloComponents["pomelo.components.*"]
    FilterObjects -->|"Registered as"| PomeloFilters["pomelo.filters.*"]
    RPCFilterObjects -->|"Registered as"| PomeloRPCFilters["pomelo.rpcFilters.*"]
```

Sources: [lib/pomelo.js:93-123]()

## Where to Go Next

For more detailed information about specific aspects of Pomelo, refer to the following wiki pages:

- For a deeper understanding of Pomelo's architecture, see [Architecture](#1.1)
- To learn about the major components, see [Key Components](#1.2)
- For details on application lifecycle, see [Application Lifecycle](#2)
- To understand server management, see [Server Management](#3)
- For information about handling client connections, see [Connection Management](#4)

## Conclusion

Pomelo provides a robust framework for developing scalable game servers and real-time applications. Its distributed architecture, component-based design, and support for multiple protocols make it a powerful tool for handling the demands of modern multiplayer games and real-time applications.

Sources: [README.md:47-54](), [package.json:19-26]()

---

