<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwu/skynet · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- examples/config
- examples/preload.lua
- lualib-src/lua-skynet.c
- lualib/skynet.lua
- platform.mk
- skynet-src/skynet_imp.h
- skynet-src/skynet_main.c
- skynet-src/skynet_mq.c
- skynet-src/skynet_mq.h
- skynet-src/skynet_server.c
- skynet-src/skynet_server.h
- skynet-src/skynet_start.c

</details>



This document explains the core architectural design and principles of the Skynet framework. It covers the actor model implementation, message passing mechanisms, and how the main components interoperate. For detailed information about specific subsystems, see [Service Management](#2.1), [Message Passing System](#2.2), or [Initialization and Configuration](#2.3).

## Actor Model Implementation

Skynet implements the actor model, a mathematical model of concurrent computation where "actors" are the fundamental units of computation. In Skynet, these actors are called "services."

```mermaid
graph TD
    subgraph "Actor Model Implementation"
        A["Service/Actor"] --> B["Private State"]
        A --> C["Message Queue"]
        A --> D["Message Handlers"]
        A --> E["Independent Execution"]
        
        F["Message"] --> G["Source Handle"]
        F --> H["Destination Handle"]
        F --> I["Session ID"]
        F --> J["Type"]
        F --> K["Payload"]
    end
```

Sources: [skynet-src/skynet_server.c:42-61](), [skynet-src/skynet_mq.h:7-12]()

Key characteristics of Skynet's actor model:

1. **Isolation**: Each service has its own private state and cannot directly access other services' state.
2. **Message-based communication**: Services communicate exclusively through message passing.
3. **Asynchronous processing**: Messages are queued and processed asynchronously.
4. **No shared resources**: No locks or shared memory between services, preventing race conditions.

The `skynet_context` structure represents a service in the C implementation:

```mermaid
classDiagram
    class skynet_context {
        void* instance
        struct skynet_module* mod
        void* cb_ud
        skynet_cb cb
        struct message_queue* queue
        uint64_t cpu_cost
        uint32_t handle
        int session_id
        bool init
    }
```

Sources: [skynet-src/skynet_server.c:42-61]()

## Core Architectural Components

Skynet's architecture consists of several interconnected components that work together to provide a high-performance concurrent framework.

```mermaid
graph TD
    subgraph "Core Framework Components"
        A["Service Management"] --> B["skynet_context"]
        A --> C["Handle System"]
        A --> D["Module System"]
        
        E["Message System"] --> F["Message Queue"]
        E --> G["Message Dispatch"]
        E --> H["Protocol Registration"]
        
        I["Thread Model"] --> J["Worker Threads"]
        I --> K["Socket Thread"]
        I --> L["Timer Thread"]
        I --> M["Monitor Thread"]
        
        N["Scheduler"] --> O["Global Message Queue"]
        N --> P["Worker Scheduling"]
        
        Q["Lua Integration"] --> R["snlua Service"]
        Q --> S["Lua API"]
    end
```

Sources: [skynet-src/skynet_start.c](), [skynet-src/skynet_server.c](), [skynet-src/skynet_mq.c](), [lualib/skynet.lua]()

### Service Management

Services are uniquely identified by 32-bit handles. The service management system:

- Creates new services using `skynet_context_new`
- Manages service lifecycle (initialization, execution, termination)
- Tracks all active services
- Routes messages to the appropriate service

When a service is created, it's registered with a handle and initialized with its module-specific initialization function.

Sources: [skynet-src/skynet_server.c:124-181]()

### Message System

The message system enables communication between services:

- Messages are defined by the `skynet_message` structure
- Each service has its own message queue
- Messages have a type, source, destination, session ID, and data payload
- A global message queue manages all service message queues

Messages are sent using `skynet_send` and received via callbacks registered with `skynet_callback`.

Sources: [skynet-src/skynet_mq.h:7-12](), [skynet-src/skynet_server.c:700-744]()

### Threading Model

```mermaid
graph LR
    subgraph "Threading Architecture"
        A["Main Thread"] --> B["Initialization"]
        
        C["Worker Threads"] --> D["Message Processing"]
        C --> E["Service Callbacks"]
        
        F["Timer Thread"] --> G["Update Time"]
        F --> H["Process Timeouts"]
        
        I["Socket Thread"] --> J["Network I/O"]
        
        K["Monitor Thread"] --> L["Detect Blocked Services"]
    end
```

Sources: [skynet-src/skynet_imp.h:15-19](), [skynet-src/skynet_start.c:153-180]()

Skynet employs a multi-threaded architecture:

1. **Worker threads**: Process messages from service queues
2. **Timer thread**: Updates time and manages timeouts
3. **Socket thread**: Handles network I/O operations
4. **Monitor thread**: Monitors service performance

The threading model supports concurrency without introducing thread-safety issues, as each service processes messages sequentially.

Sources: [skynet-src/skynet_start.c:64-180]()

## Message Flow and Processing

The message flow in Skynet follows a well-defined path from sender to receiver:

```mermaid
sequenceDiagram
    participant A as "Service A"
    participant MQ as "Message Queue System"
    participant GQ as "Global Queue"
    participant WT as "Worker Thread"
    participant B as "Service B"
    
    A->>MQ: skynet_send(msg to B)
    MQ->>B: Push to B's queue
    MQ->>GQ: Push B's queue to global
    GQ->>WT: Pop service queue
    WT->>B: Dispatch message
    B->>B: Process message
```

Sources: [skynet-src/skynet_server.c:700-744](), [skynet-src/skynet_mq.c:189-209]()

The processing sequence:

1. Service A calls `skynet_send` to send a message to Service B
2. The message is pushed to Service B's message queue
3. If B's queue wasn't in the global queue, it's added
4. A worker thread pops a queue from the global queue
5. The worker processes messages in the queue by calling the service's callback
6. The service's callback handles the message based on its type

Messages are processed in order within each service, ensuring sequential processing that simplifies concurrency control.

Sources: [skynet-src/skynet_server.c:261-285](), [skynet-src/skynet_server.c:297-352]()

## Lua Service Implementation

```mermaid
graph TD
    subgraph "Lua Service Architecture"
        A["snlua Service"] --> B["Lua VM Instance"]
        B --> C["Service Lua Module"]
        
        D["skynet.lua API"] --> E["Message Handlers"]
        D --> F["Service Creation"]
        D --> G["Timer Functions"]
        
        H["C API"] --> I["lua-skynet.c"]
        I --> J["Core C Functions"]
    end
```

Sources: [lualib/skynet.lua](), [lualib-src/lua-skynet.c]()

While services can be implemented in C, most are written in Lua for ease of development:

1. The `snlua` service type loads and executes Lua services
2. Each Lua service has its own Lua VM instance, ensuring isolation
3. The `skynet.lua` module provides a rich API for Lua services
4. Lua services register message handlers using `skynet.dispatch`
5. Handlers process incoming messages by type

The Lua API abstracts the complexity of the C implementation, providing a developer-friendly interface for creating services.

Sources: [lualib/skynet.lua:851-860](), [lualib-src/lua-skynet.c:495-539]()

## System Initialization

Skynet's initialization follows a sequence that sets up the core components:

```mermaid
sequenceDiagram
    participant Main as "Main Function"
    participant Config as "Configuration"
    participant Init as "System Initialization"
    participant Logger as "Logger Service"
    participant Bootstrap as "Bootstrap Service"
    participant WorkerThreads as "Worker Threads"
    
    Main->>Config: Load config file
    Config->>Init: skynet_start()
    Init->>Init: Initialize core systems
    Init->>Logger: Start logger service
    Init->>Bootstrap: Start bootstrap service
    Init->>WorkerThreads: Start worker threads
    Bootstrap->>Bootstrap: Launch initial services
    WorkerThreads->>WorkerThreads: Begin processing messages
```

Sources: [skynet-src/skynet_main.c:117-169](), [skynet-src/skynet_start.c:257-297]()

The initialization sequence:

1. Load configuration from a config file
2. Initialize core systems (handle, message queue, module, timer, socket)
3. Start the logger service
4. Start the bootstrap service (typically `snlua bootstrap`)
5. The bootstrap service launches initial application services
6. Start worker threads to begin message processing

This sequence ensures all systems are properly initialized before processing begins.

Sources: [skynet-src/skynet_start.c:182-231](), [skynet-src/skynet_start.c:233-255]()

## Data Structures

The key data structures that form Skynet's architecture:

| Data Structure | Purpose | Defined In |
|----------------|---------|------------|
| `skynet_context` | Represents a service instance | [skynet-src/skynet_server.c:42-61]() |
| `skynet_message` | Message passed between services | [skynet-src/skynet_mq.h:7-12]() |
| `message_queue` | Queue of messages for a service | [skynet-src/skynet_mq.c:21-33]() |
| `global_queue` | Manages all service queues | [skynet-src/skynet_mq.c:35-39]() |
| `skynet_module` | Service implementation module | Not shown in provided files |
| `skynet_config` | System configuration | [skynet-src/skynet_imp.h:4-13]() |

Sources: [skynet-src/skynet_server.c](), [skynet-src/skynet_mq.c](), [skynet-src/skynet_mq.h]()

## Summary

Skynet's core architecture implements the actor model through services that communicate exclusively via message passing. This design facilitates:

1. **High Concurrency**: The multi-threaded worker system efficiently processes messages
2. **Fault Isolation**: Problems in one service don't directly affect others
3. **Scalability**: Services can be distributed across multiple nodes
4. **Simplicity**: Developers can focus on service logic without worrying about thread safety

The architecture provides a solid foundation for building complex, high-performance server applications, particularly for online games and other real-time systems.

---

