<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwu/skynet · page 1 Introduction to Skynet · fetched 2026-11-12 -->

# Introduction to Skynet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- 3rd/lua/README
- HISTORY.md
- LICENSE
- Makefile
- README.md
- lualib-src/lua-skynet.c
- lualib/skynet.lua
- platform.mk

</details>



Skynet is a lightweight, high-performance, multi-user Lua framework that implements the actor model, primarily designed for developing distributed server applications. Originally developed by Cloud Wu (cloudwu), it has gained significant adoption in the game industry, particularly in China, and is now expanding to other industries and international developers.

This document provides an overview of Skynet's architecture, core concepts, and fundamental components. For more detailed information about specific subsystems, refer to their dedicated pages in this wiki.

## Overview and Purpose

Skynet was designed to address the challenges of building high-concurrency server applications with a focus on:

- Lightweight concurrency through the actor model
- High performance with minimal resource consumption
- Scalability across multiple cores and machines
- Flexibility with Lua-based business logic
- Stability for long-running services

The framework excels at handling numerous concurrent connections while maintaining a small memory footprint, making it particularly suitable for game servers and other real-time applications that require high concurrency and low latency.

Sources: [README.md:3-7](), [HISTORY.md]()

## Core Concepts

### Actor Model Implementation

Skynet is built on the actor model, where each actor (called a "service" in Skynet) is an independent unit of computation with its own state. Services communicate exclusively through message passing rather than shared memory, which simplifies concurrent programming by eliminating many traditional concurrency issues.

```mermaid
flowchart TD
    subgraph "Actor Model in Skynet"
        A["Service A"] -->|"skynet.send/call"| MQ["Message Queue"]
        MQ -->|"dispatch"| B["Service B"]
        C["Service C"] -->|"skynet.send/call"| MQ
        MQ -->|"dispatch"| A
        B -->|"skynet.ret/response"| MQ
        MQ -->|"resume coroutine"| C
    end
```

Each service in Skynet:
- Runs in its own Lua state
- Has its own private memory space
- Has a dedicated message queue
- Can't directly access other services' states
- Processes messages one at a time (no internal concurrency)

Sources: [lualib/skynet.lua:30-45](), [lualib/skynet.lua:690-697](), [lualib/skynet.lua:725-738]()

### Service Lifecycle

Services in Skynet follow a defined lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Created: "skynet.newservice()"
    Created --> Initialized: "skynet.start()"
    Initialized --> Processing: "dispatch message"
    Processing --> Processing: "handle more messages"
    Processing --> Terminated: "skynet.exit()"
    Terminated --> [*]
```

1. **Creation**: Services are created using `skynet.newservice()` or `skynet.uniqueservice()` functions
2. **Initialization**: A service starts with the `skynet.start()` function, registering message handlers
3. **Message Processing**: The service processes incoming messages through dispatch callbacks
4. **Termination**: A service ends when it calls `skynet.exit()` or is terminated externally

Sources: [lualib/skynet.lua:991-994](), [lualib/skynet.lua:999-1001](), [lualib/skynet.lua:1077-1083](), [lualib/skynet.lua:647-681]()

### Message Communication

Skynet's message system provides the foundation for all service interactions:

| Communication Method | Description | Behavior |
|----------------------|-------------|----------|
| `skynet.send` | Asynchronous message sending | Fire-and-forget, no response expected |
| `skynet.call` | Synchronous message sending | Suspends caller until response received |
| `skynet.ret` | Returns response to caller | Used inside handler to reply to a call |
| `skynet.response` | Creates response function | For delayed responses |
| `skynet.dispatch` | Registers message handler | Defines how to process incoming messages |

Messages in Skynet are typed, with different protocol types defined for different purposes (see `skynet.PTYPE_*` constants).

Sources: [lualib/skynet.lua:692-696](), [lualib/skynet.lua:725-738](), [lualib/skynet.lua:761-785](), [lualib/skynet.lua:798-838](), [lualib/skynet.lua:851-860]()

## System Architecture

### Core Components

Skynet's architecture consists of several key components working together to provide its functionality:

```mermaid
graph TD
    subgraph "Skynet Core Architecture"
        A["Skynet Core"] --> B["Service Management"]
        A --> C["Message Queue System"]
        A --> D["Socket System"]
        A --> E["Cluster System"]
        A --> F["Memory Management"]
        A --> G["Debug Tools"]
        
        B --> B1["skynet_context"]
        B --> B2["snlua Service"]
        B --> B3["Service Registry"]
        
        C --> C1["skynet_mq"]
        C --> C2["Message Dispatch"]
        
        D --> D1["socket_server"]
        D --> D2["Network Protocols"]
        
        E --> E1["Multi-node Communication"]
        E --> E2["Name Service"]
        
        F --> F1["Memory Allocation"]
        F --> F2["Lua GC"]
        F --> F3["Shared Tables"]
    end
```

1. **Service Management**: Handles the lifecycle of services
2. **Message Queue System**: Manages message passing between services
3. **Socket System**: Provides network communication capabilities
4. **Cluster System**: Enables distributed deployment across multiple nodes
5. **Memory Management**: Optimizes memory usage and garbage collection
6. **Debug Tools**: Supports debugging and monitoring

Sources: [lualib/skynet.lua](), [Makefile:74-77](), [lualib-src/lua-skynet.c]()

### Service Implementation

Services in Skynet are typically implemented in Lua, with a thin C layer for performance-critical operations:

```mermaid
graph BT
    subgraph "Service Implementation Layers"
        A["C Core Layer"] --> B["Lua API Layer"]
        B --> C["Service Implementation Layer"]
        
        A1["skynet_server.c"] --> A
        A2["skynet_module.c"] --> A
        A3["socket_server.c"] --> A
        
        B1["skynet.lua"] --> B
        B2["socket.lua"] --> B
        B3["cluster.lua"] --> B
        
        C1["Game Logic Services"] --> C
        C2["Network Protocol Services"] --> C
        C3["Database Services"] --> C
    end
```

The layered design allows developers to focus on high-level business logic while the framework handles the complexities of concurrency and networking.

Sources: [Makefile:53-72](), [lualib/skynet.lua](), [lualib-src/lua-skynet.c:495-539]()

## Key Features

### Lightweight Concurrency

Skynet achieves high concurrency through lightweight services rather than operating system threads. A single Skynet instance can support thousands or even millions of concurrent services with minimal overhead.

```
- Each service has its own Lua state but shares the same OS thread
- Coroutines are used for cooperative multitasking within services
- Message passing is the only way for services to communicate
```

Sources: [lualib/skynet.lua:883-897](), [lualib/skynet.lua:369-412]()

### Efficient Message Passing

The message passing system is highly optimized to minimize overhead:

- Messages are processed in batches
- The system supports both synchronous and asynchronous patterns
- Different protocol types for different communication needs
- Session-based message tracking for request/response patterns

Sources: [lualib/skynet.lua:60-71](), [lualib/skynet.lua:901-989]()

### Cluster Support

Skynet can scale beyond a single node through its cluster system:

- Transparent communication between services on different nodes
- Automatic service discovery and addressing
- Load balancing capabilities
- Fault tolerance features

For more details on the cluster system, see [Distributed Computing](#4).

Sources: [lualib/skynet.lua:1019-1021](), [Makefile:65]()

### Socket and Network Capabilities

Skynet provides comprehensive networking capabilities:

- Asynchronous socket operations
- Support for various protocols (TCP, UDP, HTTP, WebSocket)
- Built-in protocol implementations for common use cases
- Custom protocol support

For more details on the network system, see [Network System](#3).

Sources: [lualib-src/lua-skynet.c:246-305](), [Makefile:60-61]()

### Memory Management

Skynet includes several features to optimize memory usage:

- Custom memory allocator (jemalloc)
- Lua garbage collection optimizations
- Shared table mechanism for efficient memory usage
- Memory usage tracking and monitoring

For more details on memory management, see [Memory Management](#6).

Sources: [Makefile:28-46](), [platform.mk:35-37]()

## Version History

Skynet has been in active development since 2012, with regular updates and improvements. The current version as of this writing is 1.8.0, which includes updates to Lua (5.4.7), improvements to database drivers, network systems, and various bugfixes.

For a detailed changelog, see the [HISTORY.md]() file in the repository.

Sources: [HISTORY.md:1-15]()

## Conclusion

Skynet provides a robust, lightweight framework for building high-performance server applications using the actor model. Its focus on message passing, lightweight services, and efficient resource usage makes it particularly well-suited for game servers and other applications requiring high concurrency with low latency.

The following pages in this wiki provide more detailed information about specific aspects of Skynet:

- [Core Architecture](#2) - Detailed overview of Skynet's architecture
- [Service Management](#2.1) - How Skynet manages service lifecycle
- [Message Passing System](#2.2) - Deep dive into the message system
- [Network System](#3) - Socket implementation and network capabilities
- [Distributed Computing](#4) - Cluster system for multi-node deployments
- [Memory Management](#6) - Memory allocation and optimization

---

