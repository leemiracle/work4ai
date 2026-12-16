# Page: Introduction to Skynet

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

# Page: Core Architecture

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

# Page: Service Management

# Service Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- lualib-src/lua-skynet.c
- lualib/skynet.lua
- lualib/skynet/manager.lua
- platform.mk
- service-src/service_snlua.c
- skynet-src/atomic.h
- skynet-src/rwlock.h
- skynet-src/skynet_mq.c
- skynet-src/skynet_mq.h
- skynet-src/skynet_server.c
- skynet-src/socket_info.h
- skynet-src/spinlock.h
- test/testmemlimit.lua

</details>



Service management is a core component of the Skynet framework that handles the creation, lifecycle, and termination of services. In Skynet, a service is a fundamental unit of computation that encapsulates functionality and state, communicating with other services exclusively through message passing. This document details the implementation and usage of the service management system.

For information about message passing between services, see [Message Passing System](#2.2).

## Service Structure and Representation

At the heart of Skynet's service management is the `skynet_context` structure, which represents a service instance within the framework.

```mermaid
classDiagram
    class skynet_context {
        void* instance
        struct skynet_module* mod
        void* cb_ud
        skynet_cb cb
        struct message_queue* queue
        ATOM_POINTER logfile
        uint64_t cpu_cost
        uint64_t cpu_start
        char result[32]
        uint32_t handle
        int session_id
        ATOM_INT ref
        size_t message_count
        bool init
        bool endless
        bool profile
    }

    class message_queue {
        struct spinlock lock
        uint32_t handle
        int cap
        int head
        int tail
        int release
        int in_global
        int overload
        int overload_threshold
        struct skynet_message* queue
        struct message_queue* next
    }

    skynet_context "1" --> "1" message_queue : has
    skynet_context "1" --> "1" skynet_module : references
```

Sources: [skynet-src/skynet_server.c:42-61](), [skynet-src/skynet_mq.c:21-33]()

The `skynet_context` structure contains:

- **instance**: Pointer to the service-specific instance data
- **mod**: Pointer to the service module implementation
- **cb**: Callback function for message handling
- **queue**: Message queue for this service
- **handle**: Unique identifier for the service
- **ref**: Reference counter for managing service lifetime
- **init**: Flag indicating if the service has been initialized
- **session_id**: Used for generating unique session IDs for requests

## Service Lifecycle

The lifecycle of a service in Skynet follows these stages:

```mermaid
stateDiagram-v2
    [*] --> Created: skynet_context_new()
    Created --> Initialized: skynet_module_instance_init()
    Initialized --> Running: skynet_context_dispatchall()
    Running --> Running: dispatch_message()
    Running --> Terminating: skynet.exit()/handle_exit()
    Terminating --> [*]: delete_context()
```

Sources: [skynet-src/skynet_server.c:124-181](), [skynet-src/skynet_server.c:207-218](), [lualib/skynet.lua:647-681]()

1. **Creation**: A service context is created using `skynet_context_new`
2. **Initialization**: The service-specific module is initialized
3. **Running**: The service processes messages from its queue
4. **Termination**: The service is terminated through `skynet.exit()` or by being killed

## Service Creation

Services can be created through low-level C functions or higher-level Lua APIs.

```mermaid
flowchart TD
    subgraph "Lua API"
        A["skynet.newservice()"] --> C["skynet.call('.launcher')"]
        B["skynet.uniqueservice()"] --> D["skynet.call('.service')"]
        D --> E["LAUNCH/GLAUNCH"]
    end
    
    subgraph "C Implementation"
        C --> F["cmd_launch()"]
        F --> G["skynet_context_new()"]
        G --> H["skynet_module_instance_create()"]
        H --> I["skynet_module_instance_init()"]
        I --> J["skynet_mq_create()"]
        J --> K["skynet_globalmq_push()"]
    end
```

Sources: [lualib/skynet.lua:991-1001](), [skynet-src/skynet_server.c:484-498](), [skynet-src/skynet_server.c:124-181]()

### Service Creation in C

The C-level function for creating a service is `skynet_context_new`, which:

1. Queries the module by name
2. Creates an instance for the module
3. Creates a context structure
4. Initializes the context
5. Registers the service handle
6. Creates a message queue
7. Initializes the service by calling its init function

### Service Creation in Lua

Skynet provides several Lua functions for creating services:

- **skynet.newservice(name, ...)**: Creates a new instance of the specified service
- **skynet.uniqueservice(global, ...)**: Creates or retrieves a singleton service (only one instance allowed)
- **skynet.queryservice(global, ...)**: Retrieves an existing unique service

## Service Registration and Naming

Services can be registered with names for easier access:

```mermaid
flowchart LR
    subgraph "Name Registration"
        A["skynet.register(name)"] --> B["c.command('REG', name)"]
        C["skynet.name(name, handle)"] --> D["c.command('NAME', name+handle)"]
    end
    
    subgraph "Name Lookup"
        E["skynet.localname(name)"] --> F["c.addresscommand('QUERY', name)"]
        G["skynet_queryname()"] --> H["skynet_handle_findname()"]
    end
```

Sources: [lualib/skynet.lua:605-607](), [lualib/skynet/manager.lua:53-63](), [skynet-src/skynet_server.c:408-452]()

- **skynet.register(name)**: Registers the current service with a name
- **skynet.name(name, handle)**: Associates a name with a specific service handle
- **skynet.localname(name)**: Queries the handle for a named service

## Service Communication

Services communicate through message passing. The key functions are:

```mermaid
flowchart TD
    subgraph "Sending Messages"
        A["skynet.send()"] --> B["c.send()"]
        C["skynet.call()"] --> D["yield_call()"]
        B --> E["skynet_send()"]
        D --> E
    end
    
    subgraph "Message Flow"
        E --> F["skynet_context_push()"]
        F --> G["skynet_mq_push()"]
        G --> H["skynet_globalmq_push()"]
        H --> I["dispatch_message()"]
        I --> J["Service Callback"]
    end
    
    subgraph "Response"
        J --> K["skynet.ret()/skynet.response()"]
        K --> L["c.send(PTYPE_RESPONSE)"]
    end
```

Sources: [lualib/skynet.lua:692-749](), [lualib/skynet.lua:761-842](), [skynet-src/skynet_server.c:700-744]()

For detailed information about message passing, see [Message Passing System](#2.2).

## Service Reference Counting

Skynet uses reference counting to manage service lifetimes:

```mermaid
flowchart TD
    A["skynet_context_grab()"] --> B["ATOM_FINC(&ctx->ref)"]
    C["skynet_context_release()"] --> D["ATOM_FDEC(&ctx->ref) == 1?"]
    D -->|"Yes"| E["delete_context()"]
    D -->|"No"| F["Return ctx"]
    G["skynet_context_reserve()"] --> H["skynet_context_grab()"]
    H --> I["context_dec()"]
```

Sources: [skynet-src/skynet_server.c:195-227]()

- **skynet_context_grab**: Increases the reference count
- **skynet_context_release**: Decreases the reference count and deletes the context if it reaches zero
- **skynet_context_reserve**: Special case for reserving a context without counting it in the total contexts

## Service Termination

Services can be terminated in several ways:

```mermaid
flowchart TD
    A["skynet.exit()"] --> B["Report to sources"]
    B --> C["Clear message queue"]
    C --> D["c.command('EXIT')"]
    D --> E["coroutine_yield 'QUIT'"]
    
    F["skynet.kill(name)"] --> G["handle_exit()"]
    G --> H["skynet_handle_retire()"]
    
    I["External Command"] --> J["cmd_kill()"]
    J --> G
```

Sources: [lualib/skynet.lua:647-681](), [lualib/skynet/manager.lua:23-30](), [skynet-src/skynet_server.c:456-481]()

When a service exits:
1. It reports to all sources that called it
2. It reports to all services it has called
3. It cancels all ongoing timers and coroutines
4. It releases all resources
5. The service context is eventually deleted when its reference count reaches zero

## Lua Service Implementation (snlua)

The `snlua` service is a special service that loads and runs Lua services:

```mermaid
flowchart TD
    A["skynet_newservice('snlua', name)"] --> B["snlua_init()"]
    B --> C["launch_cb()"]
    C --> D["init_cb()"]
    D --> E["lua_newstate()"]
    E --> F["Load lua libraries"]
    F --> G["Load loader.lua"]
    G --> H["Execute service script"]
    H --> I["skynet.start()"]
    I --> J["skynet.dispatch_message()"]
```

Sources: [service-src/service_snlua.c:469-480](), [service-src/service_snlua.c:384-453](), [lualib/skynet.lua:1077-1082]()

The `snlua` service:
1. Creates a new Lua state
2. Sets up the Skynet environment
3. Loads the service script
4. Registers message handlers
5. Processes messages through the Lua callbacks

## Service Management API Reference

### C API

| Function | Description |
|----------|-------------|
| `skynet_context_new(name, param)` | Creates a new service context |
| `skynet_context_grab(ctx)` | Increases the reference count of a context |
| `skynet_context_release(ctx)` | Decreases the reference count and frees the context if zero |
| `skynet_context_handle(ctx)` | Gets the handle of a context |
| `skynet_context_push(handle, message)` | Pushes a message to a service's queue |
| `skynet_send(ctx, source, dest, type, session, data, sz)` | Sends a message to a service |

Sources: [skynet-src/skynet_server.c:124-181](), [skynet-src/skynet_server.c:195-227](), [skynet-src/skynet_server.c:700-744]()

### Lua API

| Function | Description |
|----------|-------------|
| `skynet.newservice(name, ...)` | Creates a new instance of a service |
| `skynet.uniqueservice(global, ...)` | Creates or gets a singleton service |
| `skynet.queryservice(global, ...)` | Gets the handle of an existing singleton service |
| `skynet.launch(...)` | Low-level function to launch a service |
| `skynet.kill(name)` | Terminates a service |
| `skynet.exit()` | Terminates the current service |
| `skynet.register(name)` | Registers a name for the current service |
| `skynet.name(name, handle)` | Associates a name with a service handle |

Sources: [lualib/skynet.lua:991-1001](), [lualib/skynet.lua:647-681](), [lualib/skynet/manager.lua:16-63]()

## Command Interface

Skynet provides a command interface for managing services:

| Command | Description |
|---------|-------------|
| `REG` | Registers a service name |
| `QUERY` | Queries a service handle by name |
| `NAME` | Associates a name with a service handle |
| `LAUNCH` | Creates a new service |
| `EXIT` | Terminates the current service |
| `KILL` | Terminates a specified service |
| `MONITOR` | Sets a monitor service for exit events |

Sources: [skynet-src/skynet_server.c:646-677](), [skynet-src/skynet_server.c:392-664]()

The command interface can be accessed through:
- C: `skynet_command(ctx, cmd, param)`
- Lua: `skynet.command(cmd, param)` or `c.command(cmd, param)`

## Summary

The service management system in Skynet provides a robust framework for creating, naming, communicating with, and terminating services. It uses reference counting for memory management and a message passing system for communication between services.

Understanding the service lifecycle and APIs is essential for developing applications with Skynet, as services are the fundamental unit of composition in the framework.

---

# Page: Message Passing System

# Message Passing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- lualib-src/lua-skynet.c
- lualib/skynet.lua
- platform.mk
- skynet-src/skynet_mq.c
- skynet-src/skynet_mq.h
- skynet-src/skynet_server.c

</details>



The Message Passing System is the core communication mechanism in Skynet that enables services to exchange information through asynchronous messages. This system implements the actor model where services (actors) operate independently and communicate exclusively through message passing rather than shared memory. For information about service management and lifecycle, see [Service Management](#2.1).

## Message Structure and Types

### Message Structure

Messages in Skynet are represented by the `skynet_message` structure:

```
struct skynet_message {
    uint32_t source;  // Source service handle
    int session;      // Session ID for requests/responses
    void * data;      // Message data
    size_t sz;        // Data size and message type
}
```

An important implementation detail is that the message type is encoded in the high 8 bits of the `sz` field:

```
#define MESSAGE_TYPE_MASK (SIZE_MAX >> 8)
#define MESSAGE_TYPE_SHIFT ((sizeof(size_t)-1) * 8)
```

Sources: [skynet-src/skynet_mq.h:7-17]()

### Message Types

Skynet defines several predefined message types:

| Type ID | Constant | Description |
|---------|----------|-------------|
| 0 | PTYPE_TEXT | Plain text message |
| 1 | PTYPE_RESPONSE | Response to a request |
| 2 | PTYPE_MULTICAST | Message sent to multiple services |
| 3 | PTYPE_CLIENT | Message from a client |
| 4 | PTYPE_SYSTEM | System message |
| 5 | PTYPE_HARBOR | Inter-node message |
| 6 | PTYPE_SOCKET | Socket event message |
| 7 | PTYPE_ERROR | Error message |
| 8 | PTYPE_QUEUE | Queue message (deprecated) |
| 9 | PTYPE_DEBUG | Debug message |
| 10 | PTYPE_LUA | Lua-specific message |
| 11 | PTYPE_SNAX | SNAX framework message |
| 12 | PTYPE_TRACE | Trace message for debugging |

Sources: [lualib/skynet.lua:30-45]()

## Message Queue System Architecture

### Message Queue Implementation

Each Skynet service has its own message queue. The queue is implemented as a circular buffer:

```mermaid
classDiagram
    class message_queue {
        +spinlock lock
        +uint32_t handle
        +int cap
        +int head
        +int tail
        +int release
        +int in_global
        +int overload
        +int overload_threshold
        +skynet_message* queue
        +message_queue* next
    }

    class global_queue {
        +message_queue* head
        +message_queue* tail
        +spinlock lock
    }

    global_queue "1" --> "many" message_queue : manages
```

Sources: [skynet-src/skynet_mq.c:21-39]()

Key operations on message queues include:

- **Queue Creation**: `skynet_mq_create` creates a message queue for a service
- **Queue Push**: `skynet_mq_push` adds a message to a service's queue
- **Queue Pop**: `skynet_mq_pop` removes and returns a message from a queue
- **Queue Expansion**: If a queue becomes full, it automatically expands

Sources: [skynet-src/skynet_mq.c:77-209]()

### Global Queue Management

Skynet manages all service message queues through a global queue. When a message is pushed to a service's queue, the service queue is added to the global queue if it wasn't already there.

```mermaid
flowchart TB
    subgraph "Global Message Queue"
        GQ["global_queue (Q)"]
    end
    
    subgraph "Service Message Queues"
        MQ1["message_queue (Service A)"]
        MQ2["message_queue (Service B)"]
        MQ3["message_queue (Service C)"]
    end
    
    GQ --> MQ1
    MQ1 --> MQ2
    MQ2 --> MQ3
    
    subgraph "Worker Threads"
        W1["Thread 1"] 
        W2["Thread 2"]
    end
    
    W1 --"Pop queue"--> GQ
    W1 --"Process messages"--> MQ1
    W2 --"Pop queue"--> GQ
    W2 --"Process messages"--> MQ2
```

Sources: [skynet-src/skynet_mq.c:43-75](), [skynet-src/skynet_mq.c:212-217]()

## Message Sending and Processing

### Message Flow

The following diagram illustrates the complete flow of messages in Skynet:

```mermaid
sequenceDiagram
    participant Service_A as "Service A"
    participant MQ_A as "Queue A"
    participant GQ as "Global Queue"
    participant Worker as "Worker Thread"
    participant MQ_B as "Queue B"
    participant Service_B as "Service B"
    
    Service_A->>+MQ_B: skynet_send(msg to B)
    MQ_B->>GQ: skynet_globalmq_push(Queue B)
    MQ_B->>-Service_A: Return session ID

    Worker->>+GQ: skynet_globalmq_pop()
    GQ-->>-Worker: Return Queue B
    
    Worker->>+MQ_B: skynet_mq_pop()
    MQ_B-->>-Worker: Return message
    
    Worker->>+Service_B: dispatch_message()
    Service_B->>Service_B: Process message via registered dispatch function
    
    alt If message requires response (session > 0)
        Service_B->>+MQ_A: skynet_send(PTYPE_RESPONSE)
        MQ_A->>GQ: skynet_globalmq_push(Queue A)
        MQ_A->>-Service_B: Return
    end
    
    Service_B->>-Worker: Return
```

Sources: [skynet-src/skynet_server.c:297-352](), [skynet-src/skynet_server.c:260-285](), [skynet-src/skynet_server.c:700-744]()

### Sending Messages

At the Lua level, messages are sent using:

- `skynet.send(dest, type, ...)` - Asynchronous send
- `skynet.call(dest, type, ...)` - Synchronous call (waits for response)

At the C level, messages are sent using `skynet_send` which:
1. Processes message arguments
2. Sets source to current context if not specified
3. Adds the message to the destination's queue
4. Returns a session ID for tracking responses

Sources: [lualib/skynet.lua:692-738](), [skynet-src/skynet_server.c:700-744]()

### Processing Messages

The processing flow is:

1. A worker thread pops a queue from the global queue
2. The worker processes messages from the queue 
3. For each message:
   - Extract the message type from the `sz` field
   - Call the service's registered callback function
   - Free the message data if not reserved

Sources: [skynet-src/skynet_server.c:297-352](), [skynet-src/skynet_server.c:260-285]()

### Message Dispatching

Services register message handlers for different message types:

```lua
skynet.dispatch("lua", function(session, source, ...)
    -- Process the message
    if session > 0 then
        skynet.ret(skynet.pack(...))  -- Return a response if needed
    end
end)
```

The `raw_dispatch_message` function in Skynet's Lua API is responsible for dispatching incoming messages to the appropriate handlers based on message type:

Sources: [lualib/skynet.lua:901-961](), [lualib/skynet.lua:851-870]()

## Session Management

For synchronous calls (`skynet.call`), Skynet uses session IDs to track responses:

```mermaid
flowchart TD
    A["skynet.call()"] --> B["Generate session ID"]
    B --> C["Send message with session ID"]
    C --> D["Suspend calling coroutine"]
    D --> E["Associate coroutine with session ID"]
    
    F["Message response arrives"] --> G["Look up session ID"]
    G --> H["Find associated coroutine"]
    H --> I["Resume coroutine with response"]
```

Key components:
- Session IDs are generated using `skynet_context_newsession`
- The mapping between session IDs and coroutines is maintained in tables like `session_id_coroutine`
- When a response arrives, the corresponding coroutine is resumed

Sources: [skynet-src/skynet_server.c:183-192](), [lualib/skynet.lua:60-64](), [lualib/skynet.lua:714-738]()

## Error Handling

Error handling in the message system works as follows:

1. If a service crashes while processing a message, an error is returned to the sender
2. If a service exits, all pending messages are discarded
3. If a message is sent to a non-existent service, an error is returned

The `_error_dispatch` function handles errors by:
- Clearing unresponded messages when a service goes down
- Triggering error callbacks for waiting coroutines

Sources: [lualib/skynet.lua:334-365](), [skynet-src/skynet_server.c:110-122]()

## Advanced Features

### Message Tracing

Skynet provides message tracing for debugging:

```lua
skynet.trace()  -- Enable tracing for current coroutine
skynet.traceproto(proto_type, true)  -- Enable tracing for a protocol
```

Tracing attaches a unique tag to messages and logs their journey through the system.

Sources: [lualib/skynet.lua:613-632](), [lualib-src/lua-skynet.c:441-493]()

### Coroutine Pool

To optimize performance, Skynet maintains a pool of reusable coroutines for message handling:

```mermaid
flowchart LR
    A["New message arrives"] --> B{"Is there a coroutine\nin the pool?"}
    B -->|Yes| C["Reuse coroutine"]
    B -->|No| D["Create new coroutine"]
    C --> E["Process message"]
    D --> E
    E --> F["Return coroutine to pool"]
```

This reduces the overhead of creating new coroutines for each message.

Sources: [lualib/skynet.lua:369-412]()

## Performance Optimizations

Several optimizations make the message passing system efficient:

1. **Batch Processing**: Messages are processed in batches when possible
2. **Circular Buffer**: Message queues use circular buffers to avoid frequent memory allocations
3. **Queue Expansion**: Message queues automatically expand when they become full
4. **Overload Detection**: Queues monitor their length to detect potential overload situations

Queue expansion works by:
1. Allocating a new buffer with twice the capacity
2. Copying messages from the old buffer to the new one
3. Adjusting head and tail pointers
4. Freeing the old buffer

Sources: [skynet-src/skynet_mq.c:174-187](), [skynet-src/skynet_mq.c:156-159](), [skynet-src/skynet_server.c:314-325]()

---

# Page: Initialization and Configuration

# Initialization and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- 3rd/lua/README
- HISTORY.md
- LICENSE
- README.md
- examples/config
- examples/preload.lua
- skynet-src/skynet_imp.h
- skynet-src/skynet_main.c
- skynet-src/skynet_server.h
- skynet-src/skynet_start.c

</details>



## Purpose and Scope

This document describes how Skynet initializes, loads configuration, and bootstraps the system. It covers the startup sequence, configuration file format, environment initialization, thread creation, and service bootstrapping. For information about service management after initialization, see [Service Management](#2.1).

## Configuration File Structure

Skynet uses a Lua-based configuration system. Configuration files are Lua scripts that define various settings for the framework.

### Configuration File Format

```lua
-- Include other configuration files
include "config.path"

-- Thread settings
thread = 8

-- Logging settings
logger = nil
logpath = "."

-- Network settings
harbor = 1
address = "127.0.0.1:2526"
master = "127.0.0.1:2013"
standalone = "0.0.0.0:2013"

-- Bootstrap settings
start = "main"
bootstrap = "snlua bootstrap"

-- Module path
cpath = root.."cservice/?.so"

-- Optional daemon mode
-- daemon = "./skynet.pid"
```

Skynet configuration files support:
1. Including other configuration files with `include` directive
2. Environment variable substitution with `$VARIABLE_NAME` syntax 
3. Setting various parameters that control Skynet's behavior

Sources: [examples/config:1-16]()

### Key Configuration Options

| Option | Description | Default | 
|--------|-------------|---------|
| `thread` | Number of worker threads | 8 |
| `harbor` | Harbor ID for cluster mode | 1 |
| `bootstrap` | The initial service to start | "snlua bootstrap" |
| `daemon` | Path for PID file in daemon mode | nil (not daemon) |
| `logger` | Path for log output | nil (stdout) |
| `logservice` | Service name for logging | "logger" |
| `cpath` | Path for C service modules | "./cservice/?.so" |
| `start` | Main entry script | - |
| `profile` | Enable performance profiling | 1 (true) |

Sources: [skynet-src/skynet_main.c:156-163](), [skynet-src/skynet_imp.h:4-13]()

## Initialization Flow

The initialization of Skynet follows a specific sequence to properly set up the framework.

### Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant Config as "Configuration Loading"
    participant SkynetStart as "skynet_start()"
    participant Bootstrap as "bootstrap()"
    participant Threads as "Thread Creation"
    
    User->>Main: Execute with config file
    Main->>Main: skynet_globalinit()
    Main->>Main: skynet_env_init()
    Main->>Config: Load config file
    Config->>Config: Process includes
    Config->>Config: Substitute variables
    Config->>Main: Return config
    Main->>Main: Set default values
    Main->>SkynetStart: skynet_start(&config)
    SkynetStart->>SkynetStart: Setup signal handlers
    SkynetStart->>SkynetStart: Initialize subsystems
    SkynetStart->>SkynetStart: Create logger service
    SkynetStart->>Bootstrap: bootstrap(ctx, config->bootstrap)
    Bootstrap->>Bootstrap: Create bootstrap service
    SkynetStart->>Threads: start(config->thread)
    Threads->>Threads: Create worker threads
    Threads->>Threads: Create monitor thread
    Threads->>Threads: Create timer thread
    Threads->>Threads: Create socket thread
    SkynetStart->>SkynetStart: Wait for threads
    SkynetStart->>SkynetStart: Cleanup on exit
```

Sources: [skynet-src/skynet_main.c:117-169](), [skynet-src/skynet_start.c:257-297]()

## Configuration Loading Process

### Configuration Loading Sequence

```mermaid
flowchart TD
    A["main()"] --> B["Process command line arguments"]
    B --> C["Initialize Lua state"]
    C --> D["Load config loader script"]
    D --> E["Push config filename"]
    E --> F["Execute loader"]
    F --> G["Process includes"]
    G --> H["Process env variables"]
    H --> I["Initialize environment"]
    I --> J["Set default values"]
    J --> K["Close Lua state"]
    K --> L["Create skynet_config struct"]
    L --> M["Start Skynet"]
```

Sources: [skynet-src/skynet_main.c:117-165](), [skynet-src/skynet_main.c:86-115]()

### Environment Processing

The configuration system supports:

1. **Variable substitution**: `$VARNAME` in config files is replaced with the value of the environment variable
2. **Inclusion mechanism**: `include "filename"` includes another config file
3. **Default values**: If a key is not specified, a default value is used

Configuration values are stored in an environment table accessible via:
- `skynet_getenv()` - Get configuration value
- `skynet_setenv()` - Set configuration value

Sources: [skynet-src/skynet_main.c:16-49](), [skynet-src/skynet_main.c:86-115]()

## Skynet Subsystem Initialization

During startup, Skynet initializes various subsystems:

```mermaid
flowchart TD
    A["skynet_start()"] --> B["Signal handlers"]
    A --> C["Daemon mode"]
    A --> D["Harbor initialization"]
    A --> E["Handle subsystem"]
    A --> F["Message queue"]
    A --> G["Module system"]
    A --> H["Timer subsystem"]
    A --> I["Socket subsystem"]
    A --> J["Profiler"]
    
    J --> K["Create logger service"]
    K --> L["Bootstrap service"]
    L --> M["Start worker threads"]
```

Source: [skynet-src/skynet_start.c:257-297]()

### Component Initialization Sequence

| Order | Component | Function | Purpose |
|-------|-----------|----------|---------|
| 1 | Signal handlers | `handle_hup` | Handle SIGHUP for log rotation |
| 2 | Daemon mode | `daemon_init` | Run as a background service |
| 3 | Harbor | `skynet_harbor_init` | Cluster communication |
| 4 | Handle system | `skynet_handle_init` | Service handle management |
| 5 | Message queue | `skynet_mq_init` | Message passing system |
| 6 | Module system | `skynet_module_init` | C service module loading |
| 7 | Timer | `skynet_timer_init` | Timing and scheduling |
| 8 | Socket | `skynet_socket_init` | Network I/O |
| 9 | Profiler | `skynet_profile_enable` | Performance monitoring |

Sources: [skynet-src/skynet_start.c:257-277]()

## Service Bootstrapping

Skynet uses a bootstrap service (default: "snlua bootstrap") to initialize the framework and start the main application service.

### Bootstrap Process

```mermaid
flowchart TD
    A["skynet_start()"] --> B["Create logger service"]
    B --> C["bootstrap()"]
    C --> D["Parse bootstrap command"]
    D --> E["Extract service name and args"]
    E --> F["skynet_context_new(name, args)"]
    F --> G["Create bootstrap context"]
    G --> H["Load service code"]
    H --> I["Initialize service"]
    I --> J["Service starts"]
    
    subgraph "Default Bootstrap Process"
    J --> K["snlua bootstrap"]
    K --> L["Load bootstrap.lua"]
    L --> M["Start main service"]
    end
```

Sources: [skynet-src/skynet_start.c:233-255](), [skynet-src/skynet_start.c:287-288]()

## Thread Model

Skynet creates multiple threads during initialization to handle different aspects of the system.

### Thread Architecture

```mermaid
flowchart TD
    A["start(thread)"] --> B["Create monitor thread"]
    A --> C["Create timer thread"]
    A --> D["Create socket thread"]
    A --> E["Create worker threads"]
    
    B --> B1["Monitor service timeouts"]
    
    C --> C1["Update system time"]
    C --> C2["Trigger timers"]
    C --> C3["Handle signals"]
    
    D --> D1["Poll socket events"]
    D --> D2["Dispatch socket I/O"]
    
    E --> E1["Process message queues"]
    E --> E2["Execute service callbacks"]
    E --> E3["Dispatch messages"]
```

Sources: [skynet-src/skynet_start.c:182-231]()

### Thread Types and Responsibilities

| Thread Type | Function | Responsibility |
|-------------|----------|----------------|
| Monitor | `thread_monitor` | Check service timeout and health |
| Timer | `thread_timer` | Update system time, trigger timers |
| Socket | `thread_socket` | Poll socket events, handle I/O |
| Worker | `thread_worker` | Process service message queues |

Worker threads have different weights for balancing purposes, with threads categorized into different priority groups (-1 to 3).

Sources: [skynet-src/skynet_start.c:63-180](), [skynet-src/skynet_start.c:209-223]()

## Daemon Mode

Skynet can run as a daemon process in the background.

### Daemon Mode Configuration

To run Skynet as a daemon:

1. Set the `daemon` option in the configuration file to a path for the PID file:
   ```lua
   daemon = "./skynet.pid"
   ```

2. When Skynet starts in daemon mode, it:
   - Detaches from the terminal
   - Redirects standard outputs
   - Writes the process ID to the specified file
   - Continues running in the background

Sources: [skynet-src/skynet_start.c:266-270](), [skynet-src/skynet_main.c:160]()

## Environment Configuration Handling

### Environment Variable and Configuration Flow

```mermaid
flowchart TD
    A["Configuration File"] --> B["Lua Interpreter"]
    B --> C["Parse Environment"]
    
    D["Command Line Args"] --> B
    
    C --> E["skynet_setenv()"]
    E --> F["Environment Storage"]
    
    G["Default Values"] --> E
    H["skynet_getenv()"] --> F
    
    F --> I["skynet_config struct"]
    I --> J["System Components"]
```

Sources: [skynet-src/skynet_main.c:16-75]()

## Summary

The Skynet initialization and configuration system provides a flexible way to set up the framework using Lua-based configuration files. The initialization sequence ensures that all necessary subsystems are properly started and the bootstrap service is loaded to begin application execution.

Key aspects of the initialization process include:
1. Loading and processing the configuration file
2. Initializing global subsystems
3. Creating the logger service
4. Bootstrapping the initial service
5. Starting the worker, monitor, timer, and socket threads

This design allows for easy configuration and extension of the Skynet framework for different application needs.

---

# Page: Network System

# Network System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lualib-src/lua-socket.c
- lualib/skynet/socket.lua
- skynet-src/skynet_socket.c
- skynet-src/skynet_socket.h
- skynet-src/socket_server.c
- skynet-src/socket_server.h
- test/testpipeline.lua
- test/testsocket.lua

</details>



The Network System in Skynet provides a comprehensive framework for socket communication and network I/O. It implements an efficient, non-blocking socket model that allows services to perform network operations without blocking the entire framework. This page documents the architecture and usage of Skynet's network capabilities.

For information about distributed networking across multiple Skynet nodes, see [Distributed Computing](#4) and [Cluster System](#4.1).

## Core Architecture

The Skynet Network System is designed in multiple layers, with each layer providing a different level of abstraction:

```mermaid
flowchart TB
    subgraph "Architecture Layers"
        L1["Low-Level Socket Implementation"] --> L2["Skynet Socket Interface"]
        L2 --> L3["Lua Socket API"]
        L3 --> L4["High-Level Socket Library"]
    end

    subgraph "Implementation Files"
        F1["socket_server.c/h"] --> F2["skynet_socket.c/h"]
        F2 --> F3["lua-socket.c"]
        F3 --> F4["skynet/socket.lua"]
    end

    L1 --- F1
    L2 --- F2
    L3 --- F3
    L4 --- F4
```

Sources: [skynet-src/socket_server.c](), [skynet-src/socket_server.h](), [skynet-src/skynet_socket.c](), [skynet-src/skynet_socket.h](), [lualib-src/lua-socket.c](), [lualib/skynet/socket.lua]()

### Socket Server

The core of the Network System is the `socket_server` module, which handles low-level socket operations and event management.

```mermaid
classDiagram
    class socket_server {
        +event_fd
        +slot[MAX_SOCKET]
        +recvctrl_fd
        +sendctrl_fd
        +socket_server_create()
        +socket_server_poll()
        +socket_server_send()
        +socket_server_listen()
        +socket_server_connect()
    }
    
    class socket {
        +id
        +fd
        +type
        +protocol
        +reading
        +writing
        +closing
        +high
        +low
        +wb_size
    }
    
    socket_server "1" --> "*" socket : contains
```

Sources: [skynet-src/socket_server.c:115-131](), [skynet-src/socket_server.c:89-113]()

## Message Types and Communication Flow

The Network System uses a message-based architecture to communicate between different components:

```mermaid
sequenceDiagram
    participant Service as "Skynet Service"
    participant SocketLua as "socket.lua"
    participant SocketAPI as "Lua Socket API"
    participant SocketServer as "socket_server"
    participant OS as "OS Socket API"
    
    Note over Service,OS: Sending Data
    Service->>SocketLua: socket.write(id, data)
    SocketLua->>SocketAPI: driver.send(id, data)
    SocketAPI->>SocketServer: socket_server_send()
    SocketServer->>OS: write(fd, data)
    
    Note over Service,OS: Receiving Data
    OS->>SocketServer: read event triggers
    SocketServer->>SocketAPI: socket_server_poll() returns SOCKET_DATA
    SocketAPI->>SocketLua: message dispatch to SKYNET_SOCKET_TYPE_DATA
    SocketLua->>Service: wakeup service coroutine
```

Sources: [skynet-src/socket_server.c:78-117](), [skynet-src/skynet_socket.c:38-117](), [lualib/skynet/socket.lua:62-103]()

### Socket Message Types

The socket system defines several message types to handle different socket events:

| Message Type | Value | Description |
|--------------|-------|-------------|
| SOCKET_DATA | 0 | Data received on socket |
| SOCKET_CLOSE | 1 | Socket closed by peer |
| SOCKET_OPEN | 2 | Socket connection established |
| SOCKET_ACCEPT | 3 | New connection accepted on listening socket |
| SOCKET_ERR | 4 | Socket error occurred |
| SOCKET_EXIT | 5 | Socket server exiting |
| SOCKET_UDP | 6 | UDP packet received |
| SOCKET_WARNING | 7 | Socket buffer exceeds warning size |

Sources: [skynet-src/socket_server.h:8-15](), [skynet-src/skynet_socket.h:9-15]()

## Socket States and Lifecycle

Sockets in Skynet go through various states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> SOCKET_TYPE_RESERVE: reserve_id()
    SOCKET_TYPE_RESERVE --> SOCKET_TYPE_PLISTEN: socket_server_listen()
    SOCKET_TYPE_PLISTEN --> SOCKET_TYPE_LISTEN: socket_server_start()
    SOCKET_TYPE_RESERVE --> SOCKET_TYPE_CONNECTING: socket_server_connect()
    SOCKET_TYPE_CONNECTING --> SOCKET_TYPE_CONNECTED: connect success
    SOCKET_TYPE_RESERVE --> SOCKET_TYPE_BIND: socket_server_bind()
    SOCKET_TYPE_CONNECTED --> SOCKET_TYPE_HALFCLOSE_READ: recv 0 bytes
    SOCKET_TYPE_CONNECTED --> SOCKET_TYPE_HALFCLOSE_WRITE: send error
    SOCKET_TYPE_HALFCLOSE_READ --> SOCKET_TYPE_INVALID: socket_server_close()
    SOCKET_TYPE_HALFCLOSE_WRITE --> SOCKET_TYPE_INVALID: socket_server_close()
    SOCKET_TYPE_CONNECTED --> SOCKET_TYPE_INVALID: socket_server_close()
    SOCKET_TYPE_INVALID --> [*]
```

Sources: [skynet-src/socket_server.c:25-34](), [skynet-src/socket_server.c:568-599]()

## Lua API

Skynet provides a high-level Lua API for network operations via the `skynet.socket` module:

```mermaid
classDiagram
    class socket {
        +open(addr, port)
        +listen(host, port, backlog)
        +start(id, func)
        +read(id, sz)
        +readline(id, sep)
        +write(id, str)
        +close(id)
        +bind(os_fd)
        +udp(callback, host, port)
        +udp_connect(id, addr, port)
    }
```

Sources: [lualib/skynet/socket.lua:1-501]()

### Key Socket API Functions

- **socket.open(addr, port)**: Connect to a remote server
- **socket.listen(host, port, backlog)**: Create a listening socket
- **socket.start(id, func)**: Start processing socket events
- **socket.read(id, sz)**: Read data from a socket
- **socket.readline(id, sep)**: Read a line from a socket
- **socket.write(id, str)**: Write data to a socket
- **socket.close(id)**: Close a socket
- **socket.udp(callback, host, port)**: Create a UDP socket

Sources: [lualib/skynet/socket.lua:242-486]()

## Asynchronous Socket Operations

Skynet's Network System is designed to be asynchronous, using coroutines to handle socket operations without blocking:

```mermaid
sequenceDiagram
    participant Service as "Service Coroutine"
    participant SocketLua as "socket.lua"
    participant Skynet as "Skynet Framework"
    
    Service->>SocketLua: socket.read(id)
    alt data already in buffer
        SocketLua->>Service: return data
    else need to wait for data
        SocketLua->>SocketLua: s.read_required = true
        SocketLua->>SocketLua: s.co = coroutine.running()
        SocketLua->>Skynet: skynet.wait(s.co)
        Note over Service,Skynet: Service coroutine suspended
        Skynet-->>SocketLua: Data received, trigger socket message
        SocketLua-->>SocketLua: process socket message, s.co = nil
        SocketLua-->>Skynet: skynet.wakeup(co)
        Skynet-->>Service: Resume coroutine
        SocketLua->>Service: return data
    end
```

Sources: [lualib/skynet/socket.lua:22-60](), [lualib/skynet/socket.lua:305-345]()

## Buffer Management

The Network System includes a sophisticated buffer management system to handle data efficiently:

```mermaid
classDiagram
    class socket_buffer {
        +size
        +offset
        +head
        +tail
    }
    
    class buffer_node {
        +msg
        +sz
        +next
    }
    
    socket_buffer "1" --> "*" buffer_node : head/tail
    buffer_node --> buffer_node : next
```

Sources: [lualib-src/lua-socket.c:29-40]()

The buffer system uses a pool of buffer nodes to minimize memory allocation:

1. When data is received, it's pushed into the buffer
2. Reading operations pop data from the buffer
3. Buffer pools are reused to minimize GC pressure

Sources: [lualib-src/lua-socket.c:103-154](), [lualib-src/lua-socket.c:217-257]()

## TCP and UDP Support

The Network System supports both TCP and UDP protocols with different APIs:

### TCP Operations

```mermaid
flowchart TD
    subgraph "TCP Client Operations"
        C1["socket.open()"] --> C2["socket.read()/write()"]
        C2 --> C3["socket.close()"]
    end
    
    subgraph "TCP Server Operations"
        S1["socket.listen()"] --> S2["socket.start()"]
        S2 --> S3["Accept Callback"]
        S3 --> S4["socket.read()/write()"]
        S4 --> S5["socket.close()"]
    end
```

Sources: [lualib/skynet/socket.lua:243-276](), [lualib/skynet/socket.lua:409-424]()

### UDP Operations

```mermaid
flowchart TD
    subgraph "UDP Operations"
        U1["socket.udp()"] --> U2["Datagram Callback"]
        U3["socket.sendto()"] --> U2
        U1 --> U4["socket.udp_connect()"]
        U4 --> U5["socket.write()"]
    end
```

Sources: [lualib/skynet/socket.lua:444-488]()

## Usage Examples

Here's a simple TCP server example:

```lua
-- Server code
local socket = require "skynet.socket"

function accept(id)
    socket.start(id)
    while true do
        local str = socket.read(id)
        if str then
            socket.write(id, str) -- Echo back
        else
            socket.close(id)
            return
        end
    end
end

skynet.start(function()
    local id = socket.listen("127.0.0.1", 8001)
    socket.start(id, function(client_id, addr)
        skynet.fork(accept, client_id)
    end)
end)
```

Sources: [test/testsocket.lua:6-47]()

UDP example:

```lua
-- UDP server
local socket = require "skynet.socket"

skynet.start(function()
    local id = socket.udp(function(data, addr)
        -- Handle UDP datagram
        socket.sendto(id, addr, data) -- Echo back
    end, "0.0.0.0", 8002)
end)
```

Sources: [lualib/skynet/socket.lua:455-470](), [lualib/skynet/socket.lua:474-484]()

## Performance Considerations

The Network System includes several features for performance optimization:

1. **Non-blocking I/O**: All socket operations are non-blocking to maximize throughput
2. **Buffer Management**: Efficient buffer handling minimizes memory usage
3. **Priority Levels**: Socket write operations support high and low priority levels
4. **Warning Mechanism**: Large buffers trigger warnings to prevent memory issues
5. **TCP Nodelay Option**: Available to reduce latency for small packets

Sources: [skynet-src/socket_server.c:866-931](), [skynet-src/socket_server.c:1014-1090](), [lualib/skynet/socket.lua:184-199]()

## Integration with Skynet Framework

The Network System integrates with the broader Skynet framework:

```mermaid
flowchart TB
    subgraph "Skynet Framework"
        Core["Skynet Core"] --> MQ["Message Queue"]
        Core --> SS["Service System"]
        Core --> NS["Network System"]
        
        NS --> NS1["socket_server"]
        NS --> NS2["socket_lua"]
        
        SS --> S1["Service A"]
        SS --> S2["Service B"]
        
        S1 <-.-> NS
        S2 <-.-> NS
    end
```

The Network System:
1. Initializes during Skynet startup
2. Registers a protocol handler for socket messages
3. Polls for socket events in the main loop
4. Forwards socket events to the appropriate services

Sources: [skynet-src/skynet_socket.c:16-35](), [lualib/skynet/socket.lua:201-208]()

## Conclusion

Skynet's Network System provides a comprehensive framework for network communication with both low-level control and high-level abstractions. Its asynchronous, coroutine-based design allows for efficient handling of thousands of connections without blocking the entire framework, making it ideal for high-performance network applications like game servers.

---

# Page: Socket Implementation

# Socket Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lualib-src/lua-socket.c
- lualib/skynet/socket.lua
- skynet-src/skynet_socket.c
- skynet-src/skynet_socket.h
- skynet-src/socket_server.c
- skynet-src/socket_server.h
- test/testsocket.lua

</details>



## Purpose and Scope

This document details the low-level socket implementation in the Skynet framework. It covers the core C-level socket system that handles network communication, including how sockets are created, managed, and how data flows through the system. This page focuses on the internal socket architecture rather than the Lua API that services use. For information about using the Lua socket API in your services, see [Socket Lua API](#3.2).

## Architecture Overview

The socket implementation in Skynet follows a layered design with a clear separation between the low-level C implementation and higher-level Lua interfaces. The system uses an event-driven, non-blocking I/O model to efficiently handle thousands of concurrent connections with minimal resource usage.

```mermaid
graph TD
    subgraph "Core Socket Architecture"
        A["socket_server"] --> B["socket polling"]
        A --> C["socket operations"]
        A --> D["buffer management"]
        
        E["skynet_socket"] --> A
        F["Lua API"] --> E
        
        B --> B1["socket_server_poll"]
        C --> C1["connect/listen/send/receive"]
        D --> D1["write buffers"]
        D --> D2["high/low priority"]
    end
    
    subgraph "Message Flow"
        G["socket events"] --> A
        A --> H["socket_message"]
        H --> E
        E --> I["skynet_socket_message"]
        I --> J["skynet service"]
    end
```

Sources: [skynet-src/socket_server.c:1-135](), [skynet-src/skynet_socket.c:1-40](), [skynet-src/socket_server.h:1-30]()

## Core Components

### Socket Server Structure

The `socket_server` is the central component that manages all socket operations. It maintains an array of socket slots, event polling mechanisms, and buffers for data transmission.

```mermaid
classDiagram
    class socket_server {
        +time: uint64_t
        +reserve_fd: int
        +recvctrl_fd: int
        +sendctrl_fd: int
        +event_fd: poll_fd
        +alloc_id: ATOM_INT
        +event[]: struct event
        +slot[]: struct socket
        +buffer[]: char
        +udpbuffer[]: uint8_t
    }
    
    class socket {
        +opaque: uintptr_t
        +high: struct wb_list
        +low: struct wb_list
        +wb_size: int64_t
        +stat: struct socket_stat
        +sending: ATOM_ULONG
        +fd: int
        +id: int
        +type: ATOM_INT
        +protocol: uint8_t
        +reading: bool
        +writing: bool
        +closing: bool
    }
    
    socket_server "1" --> "*" socket : contains
```

Sources: [skynet-src/socket_server.c:89-113](), [skynet-src/socket_server.c:115-131]()

The socket server maintains sockets in different states:

| Socket Type | Description |
|-------------|-------------|
| SOCKET_TYPE_INVALID | Invalid or unused socket slot |
| SOCKET_TYPE_RESERVE | Reserved for future use |
| SOCKET_TYPE_PLISTEN | Pre-listening state |
| SOCKET_TYPE_LISTEN | Listening for connections |
| SOCKET_TYPE_CONNECTING | Connection in progress |
| SOCKET_TYPE_CONNECTED | Active connection |
| SOCKET_TYPE_HALFCLOSE_READ | Socket closed for reading |
| SOCKET_TYPE_HALFCLOSE_WRITE | Socket closed for writing |
| SOCKET_TYPE_PACCEPT | Pre-accept state |
| SOCKET_TYPE_BIND | Bound to an existing file descriptor |

Sources: [skynet-src/socket_server.c:25-34]()

### Buffer Management

Skynet uses a dual-queue buffer system for each socket:

1. High-priority queue: For immediate or important data
2. Low-priority queue: For less time-sensitive data

Each buffer is a linked list of write buffer nodes that contain the data to be sent.

```mermaid
graph TD
    subgraph "Socket Buffer System"
        A["struct socket"] --> B["high priority queue"]
        A --> C["low priority queue"]
        
        B --> D["write_buffer (head)"]
        D --> E["write_buffer"]
        E --> F["write_buffer (tail)"]
        
        C --> G["write_buffer (head)"]
        G --> H["write_buffer"]
        H --> I["write_buffer (tail)"]
    end
```

Sources: [skynet-src/socket_server.c:64-80](), [skynet-src/socket_server.c:864-871]()

## Socket Operations

### Initialization

The socket server must be initialized before use. This creates the polling mechanism and sets up control file descriptors for internal communication.

```mermaid
sequenceDiagram
    participant Skynet
    participant Socket_Server
    
    Skynet->>Socket_Server: skynet_socket_init()
    Socket_Server->>Socket_Server: socket_server_create()
    Socket_Server->>Socket_Server: initialize poll mechanism
    Socket_Server->>Socket_Server: create control pipes
    Socket_Server->>Socket_Server: initialize socket slots
    Socket_Server-->>Skynet: SOCKET_SERVER (global)
```

Sources: [skynet-src/skynet_socket.c:16-19](), [skynet-src/socket_server.c:389-435]()

### Socket Creation and Connection

#### TCP Server (Listen)

Setting up a listening socket involves:

1. Creating a socket
2. Binding to an address/port
3. Listening for connections 
4. Accepting new connections

```mermaid
sequenceDiagram
    participant Service
    participant Socket_API
    participant Socket_Server
    
    Service->>Socket_API: skynet_socket_listen(ctx, host, port, backlog)
    Socket_API->>Socket_Server: socket_server_listen(SOCKET_SERVER, source, host, port, backlog)
    Socket_Server->>Socket_Server: reserve_id() - allocate new socket ID
    Socket_Server->>Socket_Server: create and bind socket to address/port
    Socket_Server->>Socket_Server: set socket to SOCKET_TYPE_PLISTEN
    Socket_Server-->>Socket_API: return socket ID
    Socket_API-->>Service: return socket ID
```

Sources: [skynet-src/skynet_socket.c:129-133](), [skynet-src/socket_server.c:1091-1132]()

#### TCP Client (Connect)

Connecting to a remote server:

```mermaid
sequenceDiagram
    participant Service
    participant Socket_API
    participant Socket_Server
    
    Service->>Socket_API: skynet_socket_connect(ctx, host, port)
    Socket_API->>Socket_Server: socket_server_connect(SOCKET_SERVER, source, host, port)
    Socket_Server->>Socket_Server: reserve_id() - allocate new socket ID
    Socket_Server->>Socket_Server: resolve hostname
    Socket_Server->>Socket_Server: create socket and set non-blocking
    Socket_Server->>Socket_Server: connect() to remote address
    alt connect immediate success
        Socket_Server->>Socket_Server: set SOCKET_TYPE_CONNECTED
    else connect in progress
        Socket_Server->>Socket_Server: set SOCKET_TYPE_CONNECTING
    end
    Socket_Server-->>Socket_API: return socket ID
    Socket_API-->>Service: return socket ID
```

Sources: [skynet-src/skynet_socket.c:136-139](), [skynet-src/socket_server.c:613-691]()

### Data Transmission

#### Sending Data

Skynet provides a sophisticated mechanism for sending data with priority control:

```mermaid
graph TD
    A["send request"] --> B{"buffer empty?"}
    B -->|"Yes"| C["try direct write"]
    B -->|"No"| D{"priority?"}
    
    C -->|"Complete"| E["data sent"]
    C -->|"Partial/Blocked"| F["add to high queue"]
    
    D -->|"High"| G["append to high queue"]
    D -->|"Low"| H["append to low queue"]
    
    F --> I["enable write event"]
    G --> I
    H --> I
```

Sources: [skynet-src/socket_server.c:1013-1090](), [skynet-src/socket_server.c:872-931]()

#### Receiving Data

Data reception is event-driven. When data arrives, it's processed by the socket server and forwarded to the appropriate Skynet service:

```mermaid
sequenceDiagram
    participant OS
    participant Socket_Server
    participant Socket_API
    participant Service
    
    OS->>Socket_Server: data available (poll event)
    Socket_Server->>Socket_Server: read data from socket
    Socket_Server->>Socket_Server: create socket_message (SOCKET_DATA)
    Socket_Server-->>Socket_API: return message via socket_server_poll
    Socket_API->>Socket_API: convert to skynet_socket_message
    Socket_API->>Service: push message to service's queue
```

Sources: [skynet-src/skynet_socket.c:78-117](), [skynet-src/socket_server.c:2137-2190]()

## Event Handling Mechanism

Skynet uses a non-blocking I/O model with an event-driven approach. The `socket_server_poll` function retrieves socket events and converts them to messages:

```mermaid
graph TD
    A["skynet_socket_poll()"] --> B["socket_server_poll()"]
    B --> C{"event type?"}
    
    C -->|"SOCKET_DATA"| D["forward_message(SKYNET_SOCKET_TYPE_DATA)"]
    C -->|"SOCKET_CLOSE"| E["forward_message(SKYNET_SOCKET_TYPE_CLOSE)"]
    C -->|"SOCKET_OPEN"| F["forward_message(SKYNET_SOCKET_TYPE_CONNECT)"]
    C -->|"SOCKET_ACCEPT"| G["forward_message(SKYNET_SOCKET_TYPE_ACCEPT)"]
    C -->|"SOCKET_ERROR"| H["forward_message(SKYNET_SOCKET_TYPE_ERROR)"]
    C -->|"SOCKET_UDP"| I["forward_message(SKYNET_SOCKET_TYPE_UDP)"]
    
    D --> J["Push to skynet service"]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

Sources: [skynet-src/skynet_socket.c:78-117](), [skynet-src/socket_server.c:2000-2198]()

## Protocol Support

The socket implementation supports both TCP and UDP protocols:

| Protocol | Description | Features |
|----------|-------------|----------|
| TCP | Stream-based connection | Full-duplex, reliable, connection-oriented |
| UDP | Datagram-based | Connectionless, message-oriented |
| UDPv6 | IPv6 UDP support | IPv6 address support for UDP |

For UDP sockets, there are additional API functions:

* `skynet_socket_udp` - Create a UDP socket
* `skynet_socket_udp_connect` - Set default destination for a UDP socket
* `skynet_socket_udp_send` - Send UDP datagram to specific address
* `skynet_socket_udp_dial` - Create a connected UDP client socket
* `skynet_socket_udp_listen` - Create a UDP socket bound to a specific port

Sources: [skynet-src/socket_server.c:43-47](), [skynet-src/skynet_socket.c:177-216]()

## Integration with Skynet

The socket system integrates with Skynet's actor model through message passing. Socket events are converted to messages and delivered to the appropriate services:

```mermaid
sequenceDiagram
    participant Socket_Server
    participant Socket_API
    participant Message_Queue
    participant Service
    
    Socket_Server->>Socket_API: socket_message (event)
    Socket_API->>Socket_API: convert to skynet_socket_message
    Socket_API->>Message_Queue: push message to service queue
    Message_Queue->>Service: deliver message on next dispatch
    Service->>Service: handle socket message
```

Sources: [skynet-src/skynet_socket.c:38-76](), [lualib/skynet/socket.lua:201-208]()

## Efficiency Mechanisms

### Socket ID Management

Skynet uses a clever ID allocation system that combines:
1. A unique sequence number
2. A hash ID for slot indexing
3. A 16-bit tag for identification

This allows efficient socket lookup while preventing issues with socket ID reuse.

```
ID = sequence number (incrementing)
HASH_ID(id) = id % MAX_SOCKET (for slot lookup)
ID_TAG16(id) = (id >> MAX_SOCKET_P) & 0xffff (for verification)
```

Sources: [skynet-src/socket_server.c:41-42](), [skynet-src/socket_server.c:354-381]()

### Write Buffer Optimization

The implementation uses several optimizations for data transmission:

1. Direct writing when possible to avoid buffer overhead
2. Priority queues to handle important data first
3. Incremental sending for large data
4. Warning mechanism for buffer growth detection

Sources: [skynet-src/socket_server.c:872-931](), [skynet-src/socket_server.c:1013-1090]()

## Conclusion

The socket implementation in Skynet provides a powerful, efficient foundation for network communication. By using non-blocking I/O and event-driven design, it can handle thousands of concurrent connections with minimal resource usage. The layered architecture separates concerns between the low-level socket operations and the high-level service interface, making the system both flexible and maintainable.

While this page has covered the internal C implementation, developers typically interact with the socket system through the Lua API, which is covered in [Socket Lua API](#3.2).

---

# Page: Socket Lua API

# Socket Lua API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- test/testpipeline.lua

</details>



## Purpose and Scope

This document details the Socket Lua API in the Skynet framework, which provides high-level socket operations for network programming in Lua. The Socket Lua API acts as an abstraction layer over the lower-level C socket implementation, offering developers a simpler interface for network communication while maintaining high performance. For information about the low-level socket implementation itself, see [Socket Implementation](#3.1).

## Architecture Overview

The Socket Lua API is positioned as a bridge between application code and the underlying C socket implementation in Skynet. Understanding its place in the overall architecture helps clarify its role and responsibilities.

```mermaid
graph TD
    subgraph "Skynet Socket Architecture"
        A["Application Code"] --> B["Socket Lua API"]
        B --> C["socket_server.c"]
        C --> D["System Socket API"]
        
        B1["socket.listen()"] --> B
        B2["socket.connect()"] --> B
        B3["socket.read()/write()"] --> B
        B4["socket.close()"] --> B
        
        C1["socket_server_listen()"] --> C
        C2["socket_server_connect()"] --> C
        C3["socket_server_send()"] --> C
        C4["socket_server_close()"] --> C
    end
```

The Socket Lua API provides high-level functions that abstract away much of the complexity of socket programming, while the C-level socket_server handles the performance-critical operations and interactions with the operating system.

Sources: Based on the system architecture diagrams provided

## Core Socket API Functions

The Socket Lua API provides several key functions for socket operations. These functions are designed to be intuitive while still offering powerful capabilities for network programming.

| Function | Description | Common Use Cases |
|----------|-------------|-----------------|
| `socket.listen(host, port)` | Creates a listening socket on the specified host and port | Server initialization, accepting client connections |
| `socket.connect(host, port)` | Establishes a connection to the specified host and port | Client connections to servers |
| `socket.bind(fd)` | Binds a socket file descriptor to the Skynet service | Taking ownership of socket operations |
| `socket.close(id)` | Closes a socket connection | Cleanup when connection is no longer needed |
| `socket.read(id, size)` | Reads data from a socket | Receiving messages from remote endpoints |
| `socket.readall(id)` | Reads all available data from a socket | Consuming entire messages |
| `socket.write(id, data)` | Writes data to a socket | Sending messages to remote endpoints |
| `socket.warning(id, size)` | Sets a warning threshold for a socket buffer | Preventing memory issues with large buffers |
| `socket.start(id)` | Starts socket data processing | Initializing a new connection for I/O |

Sources: Based on the system architecture diagrams provided

## Data Flow

Understanding how data flows through the socket system is essential for effective use of the Socket Lua API.

```mermaid
sequenceDiagram
    participant A as "Application Code"
    participant B as "Socket Lua API"
    participant C as "socket_server.c"
    participant D as "Operating System"
    participant E as "Remote Endpoint"
    
    A->>B: socket.connect(host, port)
    B->>C: socket_server_connect()
    C->>D: connect() system call
    D->>E: TCP connection establishment
    
    Note over A,E: Data Sending
    
    A->>B: socket.write(id, data)
    B->>C: socket_server_send()
    C->>D: send() system call
    D->>E: Data transmission
    
    Note over A,E: Data Receiving
    
    E->>D: Send response
    D->>C: Data available (via poll)
    C->>B: Forward data
    B->>A: Return data from socket.read()
```

Sources: Based on the system architecture diagrams provided

## Socket Object Model

The Socket Lua API uses a socket ID-based model where operations are performed on socket identifiers returned by functions like `socket.listen()` and `socket.connect()`.

```mermaid
classDiagram
    class "Socket Lua API" {
        +listen(host, port) : socket_id
        +connect(host, port) : socket_id
        +bind(fd) : socket_id
        +start(id) : void
        +pause(id) : void
        +close(id) : void
        +read(id, size) : string
        +readall(id) : string
        +write(id, data) : void
        +warning(id, size) : void
    }
    
    class "socket_server.c" {
        +socket_server_create() : struct socket_server*
        +socket_server_release() : void
        +socket_server_poll() : void
        +socket_server_send() : void
        +socket_server_listen() : void
        +socket_server_connect() : void
        +socket_server_close() : void
    }
    
    "Socket Lua API" --> "socket_server.c" : calls
```

Sources: Based on the system architecture diagrams provided

## Common Usage Patterns

### Server Socket Pattern

The typical pattern for creating a server socket involves listening on a port, accepting connections, and processing incoming data:

1. Create a listening socket with `socket.listen()`
2. Accept connections with a callback function
3. Use `socket.start()` to begin processing data
4. Read data with `socket.read()` or `socket.readall()`
5. Respond with `socket.write()`
6. Close connections with `socket.close()` when done

### Client Socket Pattern

For client connections, the pattern typically involves:

1. Connect to a server with `socket.connect()`
2. Start the socket with `socket.start()`
3. Send requests with `socket.write()`
4. Receive responses with `socket.read()` or `socket.readall()`
5. Close the connection with `socket.close()` when done

Sources: Based on the system architecture diagrams provided

## Integration with Higher-Level Protocols

The Socket Lua API serves as the foundation for higher-level protocol implementations in Skynet. These implementations build upon the basic socket operations to provide protocol-specific functionality.

```mermaid
graph TD
    subgraph "Protocol Stack"
        A["Socket Lua API"] --> B["socketchannel.lua"]
        B --> C["Protocol Implementations"]
        
        C1["httpc.lua"] --> C
        C2["websocket.lua"] --> C
        C3["redis.lua"] --> C
        C4["mysql.lua"] --> C
        
        D["gateserver.lua"] --> A
    end
```

### Key Higher-Level Components

| Component | Description | Built On |
|-----------|-------------|----------|
| `socketchannel.lua` | Provides channel-based abstractions for socket communication | Socket Lua API |
| `httpc.lua` | HTTP client implementation | socketchannel.lua |
| `websocket.lua` | WebSocket protocol implementation | Socket Lua API |
| `gateserver.lua` | Server implementation for managing client connections | Socket Lua API |
| Database clients (mysql.lua, redis.lua) | Database communication protocols | socketchannel.lua |

Sources: Based on the system architecture diagrams provided

## Error Handling

The Socket Lua API includes mechanisms for error detection and handling. Errors are typically communicated through return values, and developers should check these values to ensure robust network programming.

Common error scenarios include:
- Connection failures
- Timeout issues
- Remote disconnection
- Buffer overflows

When using the Socket Lua API, it's important to implement proper error handling to deal with these scenarios gracefully.

## Performance Considerations

The Socket Lua API is designed with performance in mind, but developers should be aware of certain considerations:

1. Socket buffers can grow large with high traffic, potentially causing memory issues
2. The `socket.warning()` function can be used to set warning thresholds for buffer sizes
3. For high-performance scenarios, consider using `socket.readall()` sparingly as it can block until the connection is closed
4. Large data transfers should be broken into manageable chunks

## Example Use Cases

The Socket Lua API is used in various components of Skynet, including:

1. HTTP and WebSocket servers and clients
2. Database clients (MySQL, Redis, MongoDB)
3. Custom protocols for game servers
4. Inter-node communication in cluster mode
5. TCP/UDP-based services

## Relationship with Other Skynet Components

The Socket Lua API interacts with several other components in the Skynet framework:

```mermaid
graph TD
    A["Socket Lua API"] --> B["Message Queue System"]
    A --> C["Service Management"]
    D["Cluster System"] --> A
    E["Database Clients"] --> A
```

Sources: Based on the system architecture diagrams provided

## Conclusion

The Socket Lua API provides a powerful yet approachable interface for network programming in Skynet. By abstracting away the complexity of the underlying socket operations, it allows developers to focus on application logic while still maintaining high performance. Understanding its design, usage patterns, and integration with other components is essential for effective network programming in the Skynet framework.

---

# Page: HTTP and WebSocket

# HTTP and WebSocket

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/simpleweb.lua
- examples/simplewebsocket.lua
- lualib-src/ltls.c
- lualib-src/lua-datasheet.c
- lualib/http/httpc.lua
- lualib/http/httpd.lua
- lualib/http/internal.lua
- lualib/http/sockethelper.lua
- lualib/http/tlshelper.lua
- lualib/http/url.lua
- lualib/http/websocket.lua
- service/cmaster.lua
- test/testhttp.lua

</details>



This page documents the HTTP and WebSocket implementations in Skynet, which provide standards-compliant client and server capabilities for both protocols. These implementations enable Skynet services to communicate with web clients and servers, as well as create web-based interfaces and APIs.

For information about low-level socket implementation, see [Socket Implementation](#3.1). For the Lua socket API interface, see [Socket Lua API](#3.2).

## Overview

```mermaid
graph TB
    subgraph "HTTP and WebSocket System"
        A["http module"] --> B["HTTP Client\n(httpc.lua)"]
        A --> C["HTTP Server\n(httpd.lua)"]
        A --> D["WebSocket\n(websocket.lua)"]
        
        E["Socket Layer"] --> F["sockethelper.lua"]
        F --> B
        F --> C
        F --> D
        
        G["TLS Support"] --> H["tlshelper.lua"]
        H --> B
        H --> C
        H --> D
        
        I["internal.lua"] --> B
        I --> C
        I --> D
    end
```

The HTTP and WebSocket modules in Skynet build upon the low-level socket system to provide standardized web protocol support. Both HTTP and WebSocket implementations include client and server capabilities, with support for both secure (HTTPS/WSS) and non-secure (HTTP/WS) connections.

Sources: [lualib/http/httpc.lua](), [lualib/http/httpd.lua](), [lualib/http/websocket.lua](), [lualib/http/sockethelper.lua](), [lualib/http/tlshelper.lua]()

## HTTP Implementation

The HTTP implementation consists of both client and server components, with shared internal utilities.

### HTTP Client

The HTTP client (`httpc.lua`) provides functions for making HTTP requests:

```mermaid
sequenceDiagram
    participant App as "Skynet Service"
    participant Client as "httpc"
    participant Socket as "sockethelper"
    participant TLS as "tlshelper"
    participant Server as "External Server"
    
    App->>Client: httpc.request(method, host, url)
    Client->>Socket: connect(host, port)
    Socket->>Server: socket.open(host, port)
    
    alt HTTPS connection
        Client->>TLS: gen_interface("https")
        TLS->>Server: TLS handshake
    end
    
    Client->>Server: Send HTTP request
    Server->>Client: Response headers & body
    Client->>App: Return status code & response
```

The HTTP client supports:
- Common HTTP methods (GET, POST, HEAD)
- Request streaming
- Request timeouts
- Form data encoding
- HTTP and HTTPS protocols

#### API Reference

| Function | Description |
|----------|-------------|
| `httpc.request(method, host, url, recvheader, header, content)` | Makes a generic HTTP request |
| `httpc.get(host, url, recvheader, header, content)` | Makes a GET request |
| `httpc.post(host, url, form, recvheader)` | Makes a POST request with form data |
| `httpc.head(host, url, recvheader, header, content)` | Makes a HEAD request |
| `httpc.request_stream(method, host, url, recvheader, header, content)` | Makes a streaming request |

Example usage:
```lua
local httpc = require "http.httpc"
httpc.timeout = 100  -- Set timeout to 10 seconds
local status, body = httpc.get("http://example.com", "/path")
```

Sources: [lualib/http/httpc.lua](), [lualib/http/internal.lua](), [test/testhttp.lua:6-69]()

### HTTP Server

The HTTP server component (`httpd.lua`) provides utilities for processing HTTP requests and generating responses:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Socket as "Socket Layer"
    participant Service as "Skynet Service"
    participant HTTPD as "httpd module"
    
    Client->>Socket: Incoming connection
    Socket->>Service: socket.start(id)
    Service->>HTTPD: httpd.read_request(read_func)
    HTTPD->>Service: code, url, method, header, body
    
    Service->>Service: Process request
    
    Service->>HTTPD: httpd.write_response(write_func, code, body, header)
    HTTPD->>Client: HTTP response
```

The server implementation provides:
- Request parsing
- Response generation with appropriate status codes
- Support for chunked transfer encoding
- Body size limits to prevent resource exhaustion

#### API Reference

| Function | Description |
|----------|-------------|
| `httpd.read_request(readfunc, bodylimit)` | Reads and parses an HTTP request |
| `httpd.write_response(writefunc, statuscode, bodyfunc, header)` | Formats and sends an HTTP response |

Example usage (from the `simpleweb.lua` example):
```lua
local code, url, method, header, body = httpd.read_request(interface.read, 8192)
if code then
    if code ~= 200 then
        response(id, interface.write, code)
    else
        -- Process request and send response
        response(id, interface.write, code, response_body)
    end
end
```

Sources: [lualib/http/httpd.lua](), [lualib/http/internal.lua](), [examples/simpleweb.lua:12-99]()

## WebSocket Implementation

The WebSocket implementation in Skynet supports both client and server modes, with full protocol compliance.

```mermaid
graph TB
    subgraph "WebSocket Architecture"
        A["websocket.lua"] --> B["accept()"]
        A --> C["connect()"]
        A --> D["read()"]
        A --> E["write()"]
        
        B --> F["_new_server_ws()"]
        F --> G["resolve_accept()"]
        G --> H["read_handshake()"]
        G --> I["read_frame()"]
        
        C --> J["_new_client_ws()"]
        J --> K["write_handshake()"]
        
        D --> L["read_frame()"]
        E --> M["write_frame()"]
    end
```

### WebSocket Protocol Flow

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: HTTP Upgrade Request (with Sec-WebSocket-Key)
    Server->>Client: HTTP 101 Response (with Sec-WebSocket-Accept)
    
    Note over Client,Server: WebSocket Connection Established
    
    loop Message Exchange
        Client->>Server: WebSocket Frame (Masked)
        Server->>Client: WebSocket Frame (Unmasked)
    end
    
    alt Graceful Close
        Client->>Server: Close Frame (code, reason)
        Server->>Client: Close Frame
    end
```

### WebSocket API

The WebSocket module provides a complete API for both client and server operations:

#### Server API

| Function | Description |
|----------|-------------|
| `websocket.accept(socket_id, handle, protocol, addr)` | Accepts a WebSocket connection on the given socket |

The `handle` parameter is a table of callback functions:
- `connect(id)` - Called when client connects
- `handshake(id, header, url)` - Called after successful handshake
- `message(id, message, type)` - Called when message received
- `ping(id)` - Called when ping received
- `pong(id)` - Called when pong received
- `close(id, code, reason)` - Called when connection closed
- `error(id)` - Called on error

#### Client API

| Function | Description |
|----------|-------------|
| `websocket.connect(url, header, timeout)` | Connects to a WebSocket server |
| `websocket.read(id)` | Reads a message from the connection |
| `websocket.write(id, data, format, masking_key)` | Writes a message to the connection |
| `websocket.ping(id)` | Sends a ping frame |
| `websocket.close(id, code, reason)` | Closes the connection |

Example server usage:
```lua
local handle = {}
function handle.message(id, msg, type)
    websocket.write(id, "Echo: " .. msg)
end
websocket.accept(socket_id, handle, "ws", addr)
```

Example client usage:
```lua
local ws_id = websocket.connect("ws://example.com/echo")
websocket.write(ws_id, "Hello")
local resp = websocket.read(ws_id)
```

Sources: [lualib/http/websocket.lua](), [examples/simplewebsocket.lua]()

### WebSocket Frames

The WebSocket protocol uses a framing format for data transmission, which is implemented in the `read_frame` and `write_frame` functions.

```mermaid
graph TD
    subgraph "WebSocket Frame Format"
        A["FIN (1 bit)"] 
        B["RSV1-3 (3 bits)"]
        C["Opcode (4 bits)"]
        D["MASK (1 bit)"]
        E["Payload Length (7 bits)"]
        F["Extended Payload Length (16/64 bits, optional)"]
        G["Masking Key (32 bits, if MASK=1)"]
        H["Payload Data"]
    end
```

Supported opcodes:
- 0x01: Text frame
- 0x02: Binary frame
- 0x08: Close frame
- 0x09: Ping frame
- 0x0A: Pong frame

Sources: [lualib/http/websocket.lua:196-209](), [lualib/http/websocket.lua:211-238](), [lualib/http/websocket.lua:252-280]()

## TLS Support

Both HTTP and WebSocket implementations support secure connections via TLS (HTTPS/WSS). This is implemented through a combination of:

- `tlshelper.lua` - Lua interface to TLS functionality
- `ltls.c` - C implementation using OpenSSL

```mermaid
graph TB
    subgraph "TLS Architecture"
        A["HTTP/WebSocket"] --> B["tlshelper.lua"]
        B --> C["ltls.c"]
        C --> D["OpenSSL"]
        
        E["TLS Context Creation"] --> F["SSL_CTX_new()"]
        G["TLS Handshake"] --> H["init_requestfunc/init_responsefunc"]
        I["Encrypted I/O"] --> J["readfunc/writefunc"]
    end
```

The TLS implementation handles:
- Context creation and certificate management
- Secure handshake process
- Encrypted data reading and writing
- Resource cleanup

For HTTPS or WSS servers, you need to provide certificate and key files:
```lua
local certfile = skynet.getenv("certfile") or "./server-cert.pem"
local keyfile = skynet.getenv("keyfile") or "./server-key.pem"
SSLCTX_SERVER:set_cert(certfile, keyfile)
```

Sources: [lualib/http/tlshelper.lua](), [lualib-src/ltls.c](), [examples/simpleweb.lua:32-42](), [lualib/http/websocket.lua:392-401]()

## Examples

Skynet includes example implementations that demonstrate how to use the HTTP and WebSocket modules.

### Simple HTTP Server Example

The `simpleweb.lua` example shows how to create a basic HTTP server with multiple agent processes:

```mermaid
graph TB
    subgraph "simpleweb.lua Architecture"
        A["Master Process"] --> B["Agent Pool"]
        C["Client Connection"] --> A
        A --> D["Balance Load"]
        D --> B
        B --> E["Process HTTP Request"]
        E --> F["Generate Response"]
    end
```

Sources: [examples/simpleweb.lua]()

### WebSocket Echo Server Example

The `simplewebsocket.lua` example demonstrates a WebSocket echo server and client:

```mermaid
graph TB
    subgraph "simplewebsocket.lua Architecture"
        A["Master Process"] --> B["Agent Pool"]
        A --> C["Echo Client"]
        D["Client Connection"] --> A
        A --> E["Balance Load"]
        E --> B
        B --> F["WebSocket Handshake"]
        F --> G["Echo Messages"]
        C --> H["Send Test Messages"]
        G --> I["Receive/Process Messages"]
        I --> G
    end
```

Sources: [examples/simplewebsocket.lua]()

## Integration with Skynet Architecture

The HTTP and WebSocket systems integrate with the broader Skynet architecture through the following mechanisms:

1. **Socket System**: Both implementations build upon Skynet's socket system for network communication
2. **Service Model**: HTTP and WebSocket servers typically use multiple agent services to handle concurrent connections
3. **Non-blocking I/O**: All operations are non-blocking, consistent with Skynet's design philosophy
4. **Error Handling**: Errors are propagated as Lua errors that can be caught and handled

This integration allows developers to build web interfaces and APIs that take advantage of Skynet's actor model and lightweight coroutine approach to concurrency.

Sources: [lualib/http/sockethelper.lua](), [examples/simpleweb.lua:101-122](), [examples/simplewebsocket.lua:54-95]()

## Summary

The HTTP and WebSocket implementations in Skynet provide robust, standards-compliant support for web protocols. They enable Skynet services to:

1. Make HTTP requests to external servers
2. Serve HTTP content and implement web APIs
3. Establish WebSocket connections for bidirectional communication
4. Handle secure (TLS) connections for both HTTP and WebSocket

These capabilities make it possible to integrate Skynet applications with web interfaces, APIs, and services while maintaining Skynet's high-performance characteristics.

---

# Page: Gate Server

# Gate Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- examples/main.lua
- examples/watchdog.lua
- lualib-src/lua-netpack.c
- lualib/snax/gateserver.lua
- service/gate.lua

</details>



## Purpose and Scope

The Gate Server is a critical component in the Skynet framework that manages external client connections and routes messages between clients and internal services. This document explains the architecture, implementation, and usage of the Gate Server system, including its interaction with the Watchdog service and agent services. For information about lower-level socket operations, see [Socket Implementation](#3.1). For WebSocket and HTTP protocol specifics, see [HTTP and WebSocket](#3.3).

## Overview

The Gate Server acts as an entry point for client connections in a Skynet application. It handles the socket-level communication with clients, manages connection states, and forwards messages between clients and their corresponding agent services. The Gate Server is designed to handle a large number of concurrent connections efficiently while maintaining a small memory footprint.

```mermaid
graph TD
    subgraph "Gate Server System"
        A["Client Connections"] --> B["Gate Server"]
        B --> C["Watchdog Service"]
        C --> D["Agent Services"]
        B --> D
    end

    B --> E["Socket System"]
    D --> F["Business Logic"]
```

Sources: [lualib/snax/gateserver.lua](), [service/gate.lua](), [examples/watchdog.lua]()

## Architecture

The Gate Server system consists of three main components:

1. **Gateserver Framework**: A reusable framework for creating gate servers
2. **Gate Service**: A specific implementation using the gateserver framework
3. **Watchdog Service**: Works with the gate service to manage client connections and their corresponding agents

```mermaid
graph TD
    subgraph "External"
        A["Client"] 
    end
    
    subgraph "Gate Server System"
        B["gateserver.lua\nFramework"] --> C["gate.lua\nService"]
        C <--> D["watchdog.lua"]
        D --> E["agent.lua"]
    end
    
    A <--> C
    C --> E
    
    subgraph "Support Systems"
        F["netpack.c"] --> C
        G["socketdriver"] --> C
    end
```

Sources: [lualib/snax/gateserver.lua](), [service/gate.lua](), [examples/watchdog.lua]()

## Gateserver Framework

The gateserver framework (`gateserver.lua`) provides the foundation for building gate servers. It handles socket operations, message dispatching, and connection management.

### Key Components

```mermaid
classDiagram
    class gateserver {
        +start(handler)
        +openclient(fd)
        +closeclient(fd)
    }
    
    class handler {
        +open(source, conf)
        +message(fd, msg, sz)
        +connect(fd, addr)
        +disconnect(fd)
        +error(fd, msg)
        +warning(fd, size)
        +command(cmd, source, ...)
    }
    
    gateserver --> handler : requires
```

Sources: [lualib/snax/gateserver.lua:5-181]()

### Handler Interface

The `gateserver.start()` function requires a handler object with the following methods:

| Method | Required | Description |
|--------|----------|-------------|
| `message(fd, msg, sz)` | Yes | Called when a message is received from a client |
| `connect(fd, addr)` | Yes | Called when a new client connects |
| `open(source, conf)` | No | Called when the gate server starts |
| `disconnect(fd)` | No | Called when a client disconnects |
| `error(fd, msg)` | No | Called when a socket error occurs |
| `warning(fd, size)` | No | Called when socket buffer exceeds threshold |
| `command(cmd, source, ...)` | No | Called for custom commands |

Sources: [lualib/snax/gateserver.lua:33-103]()

### Message Flow

```mermaid
sequenceDiagram
    participant C as "Client"
    participant G as "gateserver.lua"
    participant H as "Handler"
    
    C->>G: Connect
    G->>H: connect(fd, addr)
    C->>G: Send Message
    G->>H: message(fd, msg, sz)
    H-->>G: Process Message
    G->>C: Response (if any)
    C->>G: Disconnect
    G->>H: disconnect(fd)
```

Sources: [lualib/snax/gateserver.lua:66-127]()

## Gate Service Implementation

The `gate.lua` service is a specific implementation of a gate server using the gateserver framework. It works with a watchdog service to manage client connections and forwards messages between clients and agent services.

### Connection Management

```mermaid
graph TD
    subgraph "Gate Service"
        A["connection table"] --> B["fd → connection mapping"]
        B --> C["connection state"]
    end
    
    subgraph "Connection State"
        D["fd"] 
        E["client"]
        F["agent"]
        G["ip"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
```

Sources: [service/gate.lua:5-5]()

### Communication Commands

The gate service implements several commands for managing client connections:

| Command | Description |
|---------|-------------|
| `forward` | Forward messages from a client to an agent |
| `accept` | Accept a client connection |
| `kick` | Disconnect a client |

Sources: [service/gate.lua:71-89]()

## Message Packing and Unpacking

The gate server uses the `netpack` module to handle message framing. This module is implemented in C and provides functions for packing and unpacking binary messages.

```mermaid
graph TD
    subgraph "Message Format"
        A["Header (2 bytes)"] --> B["Size of message"]
        C["Payload"] --> D["Message content"]
    end
    
    subgraph "netpack API"
        E["netpack.pack()"] --> F["Create packaged message"]
        G["netpack.filter()"] --> H["Process incoming data"]
        I["netpack.pop()"] --> J["Get next message from queue"]
    end
```

Sources: [lualib-src/lua-netpack.c:24-497]()

## Typical Usage Pattern

The gate server is typically used with a watchdog service and agent services. Here's how they work together:

```mermaid
sequenceDiagram
    participant C as "Client"
    participant G as "Gate Service"
    participant W as "Watchdog Service"
    participant A as "Agent Service"
    
    Note over W: Initialize system
    W->>G: "open" command with configuration
    G->>W: Return address and port
    
    C->>G: Connect
    G->>W: socket "open" notification
    W->>A: Create new agent service
    W->>A: "start" command
    A->>G: "forward" command
    
    C->>G: Send message
    G->>A: Forward message
    A->>G: Send response
    G->>C: Forward response
    
    C->>G: Disconnect
    G->>W: socket "close" notification
    W->>A: "disconnect" command
    W->>G: "kick" command
```

Sources: [examples/watchdog.lua:1-63](), [service/gate.lua:12-89]()

## Example Setup

The following example shows how to set up a gate server with a watchdog service:

1. Create and start the watchdog service
2. Configure the gate server with parameters like port, max clients, etc.
3. The watchdog will create the gate service and manage client connections

```mermaid
graph TD
    subgraph "Example Initialization"
        A["main.lua"] --> B["skynet.newservice('watchdog')"]
        B --> C["watchdog.start(conf)"]
        C --> D["gate.open(conf)"]
        D --> E["Start listening on port"]
    end
```

Sources: [examples/main.lua:14-20](), [examples/watchdog.lua:42-63]()

## Performance Considerations

The gate server is designed for high performance and can handle thousands of concurrent connections. Key performance features include:

1. **Non-blocking I/O**: Uses Skynet's event-driven socket system
2. **Connection Limits**: Configurable maximum number of clients
3. **TCP Nodelay**: Optional TCP_NODELAY flag for reduced latency
4. **Message Queuing**: Efficient message queue implementation
5. **Binary Protocol**: Compact binary message format

Sources: [lualib/snax/gateserver.lua:43-44](), [lualib/snax/gateserver.lua:98-100]()

## Conclusion

The Gate Server is a critical component in Skynet applications that need to handle external client connections. It provides efficient connection management and message routing while working seamlessly with other Skynet services like the watchdog and agent services. By using the gateserver framework, developers can create custom gate servers tailored to their specific protocols and requirements.

---

# Page: Distributed Computing

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/cluster1.lua
- examples/cluster2.lua
- examples/config.c1
- examples/config.c2
- examples/simpledb.lua
- lualib-src/lua-cluster.c
- lualib/skynet/cluster.lua
- service-src/service_harbor.c
- service/clusteragent.lua
- service/clusterd.lua
- service/clusterproxy.lua
- service/clustersender.lua
- skynet-src/skynet_error.c
- skynet-src/skynet_harbor.c
- skynet-src/skynet_harbor.h

</details>



## Purpose and Scope

This document describes Skynet's distributed computing capabilities, which enable communication and coordination between multiple Skynet nodes. The distributed computing system in Skynet provides the infrastructure for constructing cluster-based applications that can scale horizontally across multiple machines or processes.

For details on the core architecture and message passing within a single Skynet node, see [Core Architecture](#2). For information about the network system that underpins cluster communication, see [Network System](#3).

## Cluster System Overview

Skynet's distributed computing is implemented through its cluster system, which allows services on different Skynet nodes to communicate seamlessly. The cluster system provides a layer of abstraction that makes remote service calls look similar to local ones, while handling the complexities of network communication, node discovery, and message serialization.

```mermaid
graph TD
    subgraph "Cluster System Architecture"
        A["clusterd.lua<br>Main Cluster Service"] --- B["clusteragent.lua<br>Handles Incoming Connections"]
        A --- C["clustersender.lua<br>Handles Outgoing Connections"]
        A --- D["service_harbor.c<br>Low-level Communication"]
        E["cluster.lua<br>Cluster API"] --- A
        
        F["Application Service"] --- E
        G["lua-cluster.c<br>Protocol Implementation"] --- A
        G --- B
        G --- C
    end
    
    subgraph "Multi-Node Setup"
        H["Node 1"] <--> I["Node 2"]
        I <--> J["Node 3"]
        
        H1["Harbor Service<br>(Node 1)"] --- H
        I1["Harbor Service<br>(Node 2)"] --- I
        J1["Harbor Service<br>(Node 3)"] --- J
    end
    
    A -.- H1
```

Sources: [service/clusterd.lua](), [service/clusteragent.lua](), [service/clustersender.lua](), [service-src/service_harbor.c](), [lualib/skynet/cluster.lua](), [lualib-src/lua-cluster.c]()

## Core Components

### Cluster Service (`clusterd.lua`)

The Cluster Service is the central component that manages cluster configuration, node connections, and message routing. It maintains information about other nodes in the cluster and facilitates communication between them.

Key responsibilities:
- Loading and managing cluster configuration
- Establishing connections to other nodes
- Handling global name registration
- Managing socket events for inter-node communication

### Cluster Agent (`clusteragent.lua`)

The Cluster Agent handles incoming connections from other nodes, processes requests, and returns responses. Each connection from another node gets its own Cluster Agent service instance.

### Cluster Sender (`clustersender.lua`)

The Cluster Sender handles outgoing connections to other nodes. It's responsible for:
- Establishing and maintaining socket connections
- Serializing and sending messages
- Handling responses
- Managing session tracking for request/response pairs

### Harbor Service (`service_harbor.c`)

The Harbor Service provides low-level communication capabilities between nodes. It's implemented in C for performance and handles the actual data transmission between Skynet instances.

Sources: [service/clusterd.lua](), [service/clusteragent.lua](), [service/clustersender.lua](), [service-src/service_harbor.c]()

## Architecture and Communication Flow

```mermaid
sequenceDiagram
    participant "App Service (Node 1)" as A
    participant "cluster.lua (Node 1)" as C1
    participant "clusterd (Node 1)" as D1
    participant "clustersender (Node 1)" as S1
    participant "clusteragent (Node 2)" as A2
    participant "Target Service (Node 2)" as T

    A->>C1: cluster.call("node2", "service_name", ...)
    C1->>D1: Get sender for "node2"
    D1->>S1: Create if not exists
    C1->>S1: Send request
    S1->>A2: Binary protocol message
    A2->>T: Forward request
    T->>A2: Return response
    A2->>S1: Binary protocol response
    S1->>C1: Return response
    C1->>A: Return result
```

Sources: [lualib/skynet/cluster.lua:60-68](), [service/clustersender.lua:12-30](), [service/clusteragent.lua:47-124]()

## Cluster Protocol

The cluster system uses a custom binary protocol for communication between nodes. This protocol is implemented in `lua-cluster.c` and handles various message types:

1. **Request**: Call a service on another node and expect a response
2. **Push**: Send a message to a service on another node without expecting a response
3. **Response**: Return the result of a request
4. **Multi-part**: Handle large messages by splitting them into multiple parts

### Message Format

Request packages for addressing by numeric ID:
```
WORD sz+9
BYTE 0
DWORD addr      (Service address)
DWORD session   (Session ID)
PADDING msg(sz) (Message payload)
```

Request packages for addressing by name:
```
WORD sz+6+namelen
BYTE 0x80
BYTE namelen    (Length of service name)
STRING name     (Service name)
DWORD session   (Session ID)
PADDING msg(sz) (Message payload)
```

For large messages, the protocol switches to a multi-part format to efficiently handle data that exceeds buffer limits.

Sources: [lualib-src/lua-cluster.c:40-82](), [lualib-src/lua-cluster.c:395-409]()

## Cluster API

The cluster API is provided through `lualib/skynet/cluster.lua` and offers a high-level interface for interacting with the cluster system:

### Key Functions

| Function | Description | Example |
|----------|-------------|---------|
| `cluster.call(node, address, ...)` | Make a synchronous call to a service on another node | `local result = cluster.call("db", "service_name", "method", args)` |
| `cluster.send(node, address, ...)` | Send an asynchronous message to a service on another node | `cluster.send("db", "service_name", "notify", data)` |
| `cluster.open(port[, maxclient])` | Open a port for cluster communication | `cluster.open(8001)` |
| `cluster.reload(config)` | Update cluster configuration | `cluster.reload({db = "127.0.0.1:2528"})` |
| `cluster.register(name, addr)` | Register a global service name | `cluster.register("myservice", service_addr)` |
| `cluster.proxy(node, name)` | Create a local proxy for a remote service | `local proxy = cluster.proxy("db", "service_name")` |

### Configuration

Cluster configuration defines the network addresses of other nodes. It can be loaded from a file specified by the `cluster` configuration parameter or updated at runtime using `cluster.reload()`.

Example configuration:
```lua
cluster.reload {
    db = "127.0.0.1:2528",
    compute = "127.0.0.1:2529",
}
```

Sources: [lualib/skynet/cluster.lua:60-118](), [examples/cluster1.lua:6-9]()

## Global Name Service

The cluster system includes a global name service that allows services to be registered with a name that can be accessed from any node in the cluster.

### Name Registration and Resolution

1. Services can be registered with a name using `cluster.register(name, addr)`
2. Other nodes can access the service using the `@name` format
3. Names are resolved to addresses through the cluster system

```mermaid
graph LR
    subgraph "Node 1"
        A["Application<br>Service"] --> B["cluster.register<br>'sdb'"]
        B --> C["clusterd<br>Service"]
    end
    
    subgraph "Node 2"
        D["Application<br>Service"] --> E["cluster.call<br>'node1', '@sdb'"]
        E --> F["clusterd<br>Service"]
        F -- "Query name 'sdb'" --> G["clustersender"]
        G -- "network request" --> C
        C -- "return service address" --> G
        G -- "forward request" --> H["clusteragent"]
        H --> I["Target Service"]
    end
```

Sources: [service/clusterd.lua:203-231](), [service/clusteragent.lua:15-43]()

## Implementation Details

### Connection Management

When a node needs to communicate with another node for the first time:

1. The clusterd service creates a clustersender service for that node
2. The clustersender establishes a socket connection to the target node
3. The target node's clusterd service creates a clusteragent to handle the incoming connection
4. Messages can now flow between the nodes

### Message Queuing

Messages that cannot be sent immediately (e.g., when a connection is being established) are queued:

1. Each sender maintains a queue of pending messages
2. Messages are sent once the connection is established
3. For named services that haven't been resolved yet, messages are queued until the name is resolved

Sources: [service/clusterd.lua:90-138](), [lualib/skynet/cluster.lua:12-44]()

## Harbor System

The Harbor system is the low-level component responsible for routing messages between nodes. Each Skynet instance has a unique Harbor ID that's used to identify it within the cluster.

### Harbor ID and Address Format

Skynet handles are 32-bit values. The high bits are used to store the Harbor ID, allowing the system to determine if a message is local or should be forwarded to another node.

```
Handle format: [Harbor ID] [Service ID]
```

The Harbor service intercepts messages to remote handles and forwards them to the appropriate node using the Harbor ID.

Sources: [service-src/service_harbor.c:1-14](), [skynet-src/skynet_harbor.c:25-30]()

## Usage Examples

### Basic Cluster Setup

```lua
-- Node 1
skynet.start(function()
    -- Configure the cluster
    cluster.reload {
        db = "127.0.0.1:2528",
        compute = "127.0.0.1:2529",
    }
    
    -- Create and register a service
    local service = skynet.newservice("myservice")
    cluster.register("shared_service", service)
    
    -- Open the cluster port
    cluster.open(2528)
end)

-- Node 2
skynet.start(function()
    -- Configure the cluster
    cluster.reload {
        db = "127.0.0.1:2528",
        compute = "127.0.0.1:2529",
    }
    
    -- Call the registered service on Node 1
    local result = cluster.call("db", "@shared_service", "method", args)
    
    -- Create a proxy for simpler access
    local proxy = cluster.proxy("db", "@shared_service")
    local result2 = skynet.call(proxy, "lua", "method", args)
end)
```

Sources: [examples/cluster1.lua](), [examples/cluster2.lua]()

## Error Handling

The cluster system includes mechanisms for handling various error conditions:

1. **Node Failure**: If a node becomes unreachable, pending requests will fail with errors
2. **Service Not Found**: If a requested service doesn't exist, an error is returned
3. **Connection Failures**: Connection issues are reported to the calling service

When a node goes down, the system detects this and reports it, allowing services to react appropriately.

Sources: [service/clusterd.lua:249-258](), [service/clustersender.lua:60-70]()

## Summary

Skynet's distributed computing capabilities, implemented through its cluster system, provide a powerful foundation for building scalable, multi-node applications. The system abstracts away the complexities of network communication, allowing services to communicate across nodes with an API similar to local service calls.

The combination of the clusterd service, cluster agents, cluster senders, and the harbor system creates a robust infrastructure for distributed computing that balances performance, ease of use, and reliability.

---

# Page: Cluster System

# Cluster System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/cluster1.lua
- examples/cluster2.lua
- examples/config.c1
- examples/config.c2
- examples/simpledb.lua
- lualib-src/lua-cluster.c
- lualib/skynet/cluster.lua
- service/clusteragent.lua
- service/clusterd.lua
- service/clusterproxy.lua
- service/clustersender.lua

</details>



The Skynet Cluster System provides a distributed architecture framework that enables communication between multiple Skynet nodes running on different machines or processes. This system allows services on different nodes to interact transparently using the same message-passing paradigm used for local services. The Cluster System is primarily responsible for node registration, service discovery, message routing, and inter-node communication.

For information about the Harbor system that works alongside the Cluster System, see [Harbor Communication](#4.2).

## Overview

The Cluster System enables Skynet nodes to form a distributed network where services can communicate across node boundaries. This allows for creating distributed applications that can scale horizontally across multiple machines while maintaining the same programming model.

```mermaid
graph TD
    subgraph "Skynet Cluster Architecture"
        A["Node 1"] <--> B["Node 2"]
        B <--> C["Node 3"]
        A <--> C
        
        A1["clusterd service"] --> A
        B1["clusterd service"] --> B
        C1["clusterd service"] --> C
        
        subgraph "Node Components"
            D["clusterd.lua"] --> E["clusteragent.lua"]
            D --> F["clustersender.lua"]
            D --> G["clusterproxy.lua"]
            H["cluster.lua API"] --> D
        end
    end
```

Sources: [service/clusterd.lua:1-267](), [service/clusteragent.lua:1-148](), [service/clustersender.lua:1-84](), [service/clusterproxy.lua:1-34](), [lualib/skynet/cluster.lua:1-125]()

The Cluster System is composed of several key components that work together to provide seamless communication between nodes:

1. **clusterd service**: The central service that manages cluster configuration, tracks node addresses, and coordinates communication.
2. **clusteragent service**: Handles incoming requests from other nodes and routes them to the appropriate local services.
3. **clustersender service**: Manages outgoing connections to other nodes and sends requests.
4. **clusterproxy service**: Creates local proxies for remote services, making them appear as if they were local.
5. **cluster.lua API**: Provides a high-level interface for interacting with the cluster system.

## Core Components and Their Roles

### clusterd Service

The `clusterd` service is the central manager for the Cluster System. It maintains the node address table, handles service registrations, and coordinates the creation of sender and agent services.

Key responsibilities:
- Loading and managing node configurations
- Establishing connections to other nodes
- Accepting connections from other nodes
- Registering and tracking named services
- Creating proxy services for remote access

```mermaid
graph TD
    subgraph "clusterd Service"
        A["Configuration Management"] --> B["Node Address Table"]
        C["Connection Management"] --> D["clustersender Creation"]
        C --> E["clusteragent Handling"]
        F["Service Registry"] --> G["Name Resolution"]
        H["Proxy Management"] --> I["clusterproxy Creation"]
    end
```

Sources: [service/clusterd.lua:5-12](), [service/clusterd.lua:90-138](), [service/clusterd.lua:192-231]()

### clusteragent Service

The `clusteragent` service handles incoming requests from other nodes. It receives requests, routes them to local services, and sends responses back to the originating node.

Key responsibilities:
- Processing incoming cluster messages
- Name resolution for local services
- Executing requests on local services
- Handling large requests through fragmented messages
- Sending responses back to the originating node

```mermaid
graph TD
    subgraph "clusteragent Service"
        A["Socket Connection"] --> B["Request Processing"]
        B --> C["Name Resolution"]
        B --> D["Local Service Dispatch"]
        E["Large Request Handling"] --> F["Request Assembly"]
        G["Response Packing"] --> H["Response Sending"]
    end
```

Sources: [service/clusteragent.lua:47-124](), [service/clusteragent.lua:126-147]()

### clustersender Service

The `clustersender` service manages outgoing connections to other nodes. It sends requests to remote nodes and receives responses to pass back to the local caller.

Key responsibilities:
- Maintaining TCP connections to remote nodes
- Packing and sending requests
- Receiving and unpacking responses
- Handling session tracking
- Supporting trace logging
- Managing connection changes

```mermaid
graph TD
    subgraph "clustersender Service"
        A["Socket Channel"] --> B["Request Sending"]
        B --> C["Session Management"]
        D["Response Reading"] --> E["Response Handling"]
        F["Node Connection Management"] --> G["Host/Port Changes"]
    end
```

Sources: [service/clustersender.lua:12-53](), [service/clustersender.lua:55-70]()

### clusterproxy Service

The `clusterproxy` service creates local proxies for remote services, allowing them to be accessed as if they were local.

Key responsibilities:
- Forwarding requests to remote services
- Translating protocol types
- Handling synchronous and asynchronous calls

```mermaid
graph TD
    subgraph "clusterproxy Service"
        A["Protocol Forwarding"] --> B["Request Transformation"]
        C["Message Routing"] --> D["Synchronous Calls"]
        C --> E["Asynchronous Sends"]
    end
```

Sources: [service/clusterproxy.lua:7-33]()

## Message Flow Between Nodes

The following diagram illustrates how messages flow between nodes in the cluster system:

```mermaid
sequenceDiagram
    participant ServiceA as "Service A (Node 1)"
    participant ClusterLua as "cluster.lua (Node 1)"
    participant ClusterD as "clusterd (Node 1)"
    participant Sender as "clustersender (Node 1)"
    participant Agent as "clusteragent (Node 2)"
    participant ServiceB as "Service B (Node 2)"

    ServiceA->>ClusterLua: cluster.call("node2", "serviceB", ...)
    ClusterLua->>ClusterD: Get sender for "node2"
    ClusterD->>Sender: Create if not exists
    ClusterD-->>ClusterLua: Return sender
    ClusterLua->>Sender: Send request
    Sender->>Agent: Send packed message
    Agent->>ServiceB: Forward request
    ServiceB->>Agent: Return response
    Agent->>Sender: Send packed response
    Sender->>ClusterLua: Return response
    ClusterLua->>ServiceA: Return result
```

Sources: [lualib/skynet/cluster.lua:60-68](), [service/clustersender.lua:12-44](), [service/clusteragent.lua:47-124]()

## Configuration and Setup

The Cluster System requires configuration to determine which nodes can communicate with each other. This is done through a configuration file or by directly calling the `cluster.reload` function.

### Node Configuration

Nodes are configured with a mapping of node names to their network addresses (host:port). The configuration can be updated at runtime.

Example of a cluster configuration:

```lua
-- clustername.lua
return {
    node1 = "127.0.0.1:7001",
    node2 = "127.0.0.1:7002",
    node3 = "10.0.0.1:7001",
    -- Special configuration with __ prefix
    __nowaiting = false,  -- Whether to wait for node resolution
}
```

This can also be set directly in code:

```lua
cluster.reload {
    node1 = "127.0.0.1:7001",
    node2 = "127.0.0.1:7002",
    __nowaiting = false,
}
```

Sources: [examples/cluster1.lua:6-9](), [examples/cluster2.lua:22-25](), [service/clusterd.lua:92-138]()

### Starting a Cluster Node

To start a node as part of a cluster, you need to:

1. Configure the node addresses
2. Open a listening port for incoming connections

```lua
-- Configure node addresses
cluster.reload {
    node1 = "127.0.0.1:7001",
    node2 = "127.0.0.1:7002",
}

-- Open the listening port
cluster.open("7001")  -- Listen on port 7001
-- OR
cluster.open("0.0.0.0", 7001)  -- Listen on all interfaces, port 7001
```

Sources: [examples/cluster1.lua:6-9](), [examples/cluster1.lua:22-23](), [lualib/skynet/cluster.lua:80-86]()

## Service Registration and Discovery

The Cluster System allows services to be registered with names that can be discovered across nodes.

### Registering Services

To make a service accessible across the cluster, you need to register it with a name:

```lua
local service_addr = skynet.newservice("myservice")
cluster.register("myservice", service_addr)
```

Registered services can then be accessed from other nodes using their name.

Sources: [examples/cluster1.lua:14-16](), [lualib/skynet/cluster.lua:105-109]()

### Accessing Remote Services

There are several ways to access services on remote nodes:

1. **Direct call to a named service**:
   ```lua
   local result = cluster.call("node2", "@myservice", "method", arg1, arg2)
   ```

2. **Creating a proxy to a remote service**:
   ```lua
   local proxy = cluster.proxy("node2", "@myservice")
   local result = skynet.call(proxy, "lua", "method", arg1, arg2)
   ```

3. **Querying a service address**:
   ```lua
   local address = cluster.query("node2", "myservice")
   ```

Sources: [lualib/skynet/cluster.lua:60-68](), [lualib/skynet/cluster.lua:92-94](), [lualib/skynet/cluster.lua:116-118]()

## Protocol and Message Format

The Cluster System uses a custom binary protocol for communication between nodes.

```mermaid
graph TD
    subgraph "Message Types"
        A["Request"] --> A1["Small Request (≤32KB)"]
        A --> A2["Large Request (>32KB)"]
        B["Response"] --> B1["Error Response"]
        B --> B2["Success Response"]
        B --> B3["Multi-part Response"]
        C["Trace Message"]
    end
```

### Request Format

The request format varies depending on the size and addressing method:

1. **Small request with numeric address**:
   ```
   WORD sz+9
   BYTE 0
   DWORD addr (service id)
   DWORD session
   PADDING msg(sz)
   ```

2. **Large request with numeric address**:
   ```
   WORD 13
   BYTE 1
   DWORD addr (service id)
   DWORD session
   DWORD sz (total size)
   ```
   Followed by multiple parts:
   ```
   WORD sz+5
   BYTE 2/3 (2:multipart, 3:multipart end)
   DWORD SESSION
   PADDING msgpart(sz)
   ```

3. **Request with string address** (similar but with string name instead of numeric address)

Sources: [lualib-src/lua-cluster.c:40-82](), [lualib-src/lua-cluster.c:83-204]()

### Response Format

The response format is:

```
WORD size (big endian)
DWORD session
BYTE type (0:error, 1:ok, 2:multi begin, 3:multi part, 4:multi end)
PADDING msg
```

Sources: [lualib-src/lua-cluster.c:394-409](), [lualib-src/lua-cluster.c:417-485]()

## API Reference

### Basic Functions

| Function | Description |
|----------|-------------|
| `cluster.call(node, address, ...)` | Call a service on a remote node |
| `cluster.send(node, address, ...)` | Send a message to a service on a remote node (no response) |
| `cluster.open(port, maxclient)` | Open a listening port for incoming cluster connections |
| `cluster.reload(config)` | Update the cluster node configuration |
| `cluster.proxy(node, name)` | Create a local proxy for a remote service |
| `cluster.register(name, addr)` | Register a local service with a name |
| `cluster.unregister(name)` | Unregister a previously registered name |
| `cluster.query(node, name)` | Query the address of a named service on a remote node |

Sources: [lualib/skynet/cluster.lua:60-118]()

### Advanced Functions

| Function | Description |
|----------|-------------|
| `cluster.snax(node, name, address)` | Create a local snax interface to a remote snax service |
| `cluster.get_sender(node)` | Get the sender service for a specific node (internal use) |

Sources: [lualib/skynet/cluster.lua:58](), [lualib/skynet/cluster.lua:96-103]()

## Error Handling and Reconnection

The Cluster System includes mechanisms for handling connection errors and reconnection:

1. When a node is not available, requests are queued until the connection is established
2. If a connection breaks, it will be reestablished automatically
3. Errors in remote calls are returned to the caller

```mermaid
graph TD
    subgraph "Error Handling Flow"
        A["Request to Unreachable Node"] --> B["Queue Request"]
        B --> C["Try to Connect"]
        C --> D{Connection Successful?}
        D -->|Yes| E["Process Queued Requests"]
        D -->|No| F["Return Error to Caller"]
        G["Connection Lost"] --> H["Mark Connection as Closed"]
        H --> I["Next Request Triggers Reconnection"]
    end
```

Sources: [lualib/skynet/cluster.lua:12-56](), [service/clusterd.lua:15-88]()

## Examples

### Example 1: Setting Up a Cluster

```lua
-- Node 1
skynet.start(function()
    -- Configure known nodes
    cluster.reload {
        db = "127.0.0.1:2528",
        db2 = "127.0.0.1:2529",
    }
    
    -- Start a service and register it
    local sdb = skynet.newservice("simpledb")
    cluster.register("sdb", sdb)
    
    -- Open port for cluster connections
    cluster.open("db")  -- Listen on the address configured for "db"
end)
```

Sources: [examples/cluster1.lua:5-23]()

### Example 2: Calling Remote Services

```lua
-- Node 2
skynet.start(function()
    -- Create a proxy to a remote service
    local proxy = cluster.proxy("db@sdb")  -- Same as cluster.proxy("db", "@sdb")
    
    -- Call the remote service via proxy
    skynet.call(proxy, "lua", "SET", "key", "value")
    local value = skynet.call(proxy, "lua", "GET", "key")
    
    -- Direct call without proxy
    local result = cluster.call("db", "@sdb", "GET", "another_key")
    
    -- Send a message (no response expected)
    cluster.send("db", "@sdb", "PING", "hello")
end)
```

Sources: [examples/cluster2.lua:4-18]()

## Best Practices

1. **Minimize Cross-Node Calls**: While the Cluster System makes remote calls seem like local ones, network calls have higher latency and can fail. Design your system to minimize cross-node communication.

2. **Handle Large Data Appropriately**: The Cluster System can handle large messages, but it's more efficient to pass references or identifiers rather than large data structures when possible.

3. **Use Proxies for Frequent Calls**: If you need to make many calls to the same remote service, create a proxy once and reuse it rather than making direct cluster calls.

4. **Register Important Services**: Register services that need to be accessed from other nodes with clear, descriptive names.

5. **Monitor Cluster Health**: Implement monitoring for your cluster nodes to detect and respond to failures quickly.

## Implementation Notes

The Cluster System is implemented with a combination of Lua services and C modules. The C modules handle the low-level protocol and message packing/unpacking, while the Lua services manage connections and message routing.

The system is designed to be transparent to the user, making remote calls look as similar as possible to local ones. This is achieved through the use of proxies and a consistent message-passing interface.

The cluster configuration can be updated at runtime, allowing nodes to be added or removed from the cluster without restarting the system.

Sources: [lualib-src/lua-cluster.c:1-637](), [service/clusterd.lua:1-267]()

---

# Page: Harbor Communication

# Harbor Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- service-src/service_harbor.c
- skynet-src/skynet_error.c
- skynet-src/skynet_harbor.c
- skynet-src/skynet_harbor.h

</details>



## Purpose and Scope

This document explains the Harbor Communication system in Skynet, which enables inter-node communication in a distributed Skynet setup. Harbor manages message routing between different Skynet nodes, allowing services on separate physical machines to communicate seamlessly. For information about the higher-level Cluster system that builds on Harbor, see [Cluster System](#4.1).

Sources: [service-src/service_harbor.c:6-14](), [skynet-src/skynet_harbor.h:1-28]()

## Overview of Harbor Communication

Harbor Communication provides the foundation for Skynet's distributed architecture. It enables transparent message passing between services regardless of whether they are local or remote. Harbor accomplishes this by handling:

1. Service address resolution across nodes
2. Message routing between nodes
3. Connection management between nodes
4. Global name registration and resolution

Each Skynet node has a unique harbor ID (1-255), with harbor ID 0 reserved for local-only communications. Service handles in Skynet contain the harbor ID in their high bits, allowing the system to determine whether a message is local or needs to be routed to another node.

Sources: [service-src/service_harbor.c:81-87](), [skynet-src/skynet_harbor.h:8-9]()

## Harbor Architecture

### System Components

```mermaid
graph TD
    A["skynet_harbor.c<br>(Harbor API)"] --> B["service_harbor.c<br>(Harbor Service)"]
    B --> C["Remote Node 1"]
    B --> D["Remote Node 2"]
    E["Local Services"] --> A
    B --> F["Harbor Name Table<br>(Global Names)"]
    
    subgraph "Harbor Service Components"
        F --> G["Message Queues"]
        B --> H["Connection Management"]
        H --> I["Handshaking Protocol"]
    end
```

Harbor Communication consists of two main components:

1. **Harbor API** (`skynet_harbor.c`): Provides functions for other Skynet components to send messages to remote services.
2. **Harbor Service** (`service_harbor.c`): Implements the actual inter-node communication, managing connections, message routing, and name resolution.

Sources: [skynet-src/skynet_harbor.c:1-52](), [service-src/service_harbor.c:81-87]()

### Handle Structure and Harbor IDs

```mermaid
graph LR
    subgraph "Service Handle Structure"
        A["Handle"] --> B["Harbor ID<br>(8 bits)"]
        A --> C["Service ID<br>(24 bits)"]
    end
    
    subgraph "Message Type Structure"
        D["Message Destination"] --> E["Message Type<br>(8 bits)"]
        D --> F["Handle Mask<br>(24 bits)"]
    end
```

In Skynet, each service has a 32-bit handle. The high 8 bits represent the harbor ID, and the low 24 bits identify the specific service. When a service sends a message, the system examines the destination handle to determine if it's local or remote:

- If the harbor ID matches the local node's ID, the message is delivered locally.
- If the harbor ID differs, the message is routed through the Harbor system to the appropriate node.

Sources: [skynet-src/skynet_harbor.c:25-30](), [service-src/service_harbor.c:32-33]()

## Communication Protocol

### Message Flow

```mermaid
sequenceDiagram
    participant Service_A as "Service A (Node 1)"
    participant Harbor_1 as "Harbor Service (Node 1)"
    participant Harbor_2 as "Harbor Service (Node 2)"
    participant Service_B as "Service B (Node 2)"
    
    Service_A->>Harbor_1: Send message to remote handle
    Harbor_1->>Harbor_1: Identify remote harbor ID
    Harbor_1->>Harbor_2: Send remote message with header
    Harbor_2->>Harbor_2: Extract destination from header
    Harbor_2->>Service_B: Deliver message to local service
    Service_B->>Harbor_2: Send response
    Harbor_2->>Harbor_1: Forward response
    Harbor_1->>Service_A: Deliver response
```

When a service sends a message to a remote destination:

1. The message is first passed to the local Harbor service
2. Harbor determines the destination node based on the harbor ID in the handle
3. The message is serialized with a header containing source, destination, and session information
4. The message is sent over the network to the destination node's Harbor service
5. The receiving Harbor deserializes the message and forwards it to the local service

Sources: [service-src/service_harbor.c:527-563](), [service-src/service_harbor.c:565-588]()

### Message Format

Messages sent between harbors include a header followed by the message content:

```
[Size (4 bytes)][Source (4 bytes)][Destination (4 bytes)][Session (4 bytes)][Message Data]
```

- **Size**: Big-endian 32-bit integer representing the total message size
- **Source**: The handle of the sending service
- **Destination**: The handle of the destination service with message type in high bits
- **Session**: The session ID for the message
- **Message Data**: The actual message content

Sources: [service-src/service_harbor.c:34-38](), [service-src/service_harbor.c:332-352]()

## Harbor Protocol Commands

Harbor uses a text-based protocol for control messages between nodes:

| Command | Format | Purpose |
|---------|--------|---------|
| N       | N name | Update a global name registration |
| S       | S fd id | Connect to a new harbor (sender initiates) |
| A       | A fd id | Accept a new harbor connection (receiver responds) |
| D       | D id | Notification that a harbor is disconnected |
| Q       | Q name | Query for a global name |

These commands are exchanged through the Harbor service to manage node connections and global name resolution.

Sources: [service-src/service_harbor.c:6-14](), [service-src/service_harbor.c:606-651]()

## Connection Management

### Handshaking Process

```mermaid
sequenceDiagram
    participant Node_A as "Node A (Harbor ID 1)"
    participant Node_B as "Node B (Harbor ID 2)"
    
    Node_A->>Node_B: Connect socket
    Node_A->>Node_B: Send "S fd 1" command
    Node_B->>Node_A: Send harbor ID (1 byte)
    Node_A->>Node_B: Send harbor ID (1 byte)
    Note over Node_A,Node_B: Connection established
    Node_A->>Node_B: Begin sending messages
    Node_B->>Node_A: Begin sending messages
```

When two harbor nodes connect:

1. After establishing a socket connection, one node sends an `S` command to the slave service
2. The slave service initializes the connection and sends a handshake
3. The handshake includes the harbor ID of the sending node
4. After handshaking, both nodes can exchange messages
5. If a connection drops, a `D` command is sent to the slave service

Sources: [service-src/service_harbor.c:230-251](), [service-src/service_harbor.c:590-600]()

### Connection States

Harbor connections maintain these status states:

- `STATUS_WAIT`: Initial state
- `STATUS_HANDSHAKE`: Handshaking in progress
- `STATUS_HEADER`: Ready to receive message headers
- `STATUS_CONTENT`: Receiving message content
- `STATUS_DOWN`: Connection is down

Messages are queued if they need to be sent to a harbor that's not yet connected or is in the handshaking state. They're delivered once the connection is established.

Sources: [service-src/service_harbor.c:65-69](), [service-src/service_harbor.c:439-509]()

## Global Name Resolution

### Name Registration and Lookup

```mermaid
graph TD
    A["Service"] --> B["Register Global Name<br>(N name)"]
    B --> C["Harbor Name Table"]
    D["Service"] --> E["Send to Global Name"]
    E --> F["Query Global Name<br>(Q name)"]
    F --> C
    C --> G["Resolve to Harbor ID + Handle"]
    G --> H["Route Message"]
```

Harbor provides a global name service that maps string names to service handles across the cluster:

1. Services can register a global name through the Harbor system
2. When a service sends a message to a name rather than a handle, Harbor looks up the name
3. If the name is unknown, Harbor queues the message and sends a query
4. When name resolution succeeds, all queued messages are delivered
5. Global names are limited to 16 bytes in length

Sources: [service-src/service_harbor.c:513-524](), [skynet-src/skynet_harbor.h:10-13]()

## Harbor API

The Harbor API provides these key functions:

| Function | Purpose |
|----------|---------|
| `skynet_harbor_send()` | Send a message to a remote service |
| `skynet_harbor_message_isremote()` | Check if a handle is remote |
| `skynet_harbor_init()` | Initialize the Harbor system |
| `skynet_harbor_start()` | Start the Harbor service |
| `skynet_harbor_exit()` | Shut down the Harbor service |

These functions allow other components of Skynet to interact with the Harbor system without directly handling the details of remote communication.

Sources: [skynet-src/skynet_harbor.c:19-52](), [skynet-src/skynet_harbor.h:22-26]()

## Implementation Details

### Message Queuing

Harbor implements message queues to handle cases where:

1. The destination harbor is not yet connected
2. A global name hasn't been resolved yet

Messages are stored in the queue and delivered when the connection is established or the name is resolved. If a queue fills up, it automatically expands to accommodate more messages.

Sources: [service-src/service_harbor.c:46-51](), [service-src/service_harbor.c:91-119]()

### Error Handling

When a harbor connection fails or a destination cannot be reached, Harbor reports errors:

1. Connection failures trigger a `D` command to notify the slave service
2. Messages to unreachable destinations generate error responses back to the sender
3. Socket errors are monitored and reported
4. Messages to harbors in the `STATUS_DOWN` state generate immediate error responses

Sources: [service-src/service_harbor.c:668-702](), [service-src/service_harbor.c:230-251]()

## Integration with Skynet Core

Harbor Communication integrates with the Skynet core by:

1. Registering as a service with reserved handle
2. Intercepting messages addressed to remote harbors
3. Converting between Skynet's internal message format and the wire protocol format
4. Managing the sending and receiving of data through Skynet's socket system
5. Providing transparent communication between local and remote services

Sources: [skynet-src/skynet_harbor.c:1-52](), [service-src/service_harbor.c:730-749]()

---

# Page: Database Integration

# Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/config.mongodb
- examples/main_mongodb.lua
- lualib/loader.lua
- lualib/skynet/db/mongo.lua
- lualib/skynet/db/mysql.lua
- lualib/skynet/db/redis.lua
- lualib/skynet/multicast.lua
- lualib/skynet/require.lua
- lualib/skynet/socketchannel.lua
- test/testmongodb.lua
- test/testpipeline.lua

</details>



This document covers the database integration capabilities in the Skynet framework, focusing on the client libraries for connecting to and interacting with different database systems. Skynet provides built-in support for MySQL, MongoDB, and Redis through dedicated client modules built on a common socket channel architecture.

## Overview

Skynet's database integration is built around a common pattern of network communication using the `socketchannel` module as the foundation. Each database client implements its specific protocol on top of this common layer, providing idiomatic Lua interfaces to the respective database systems.

### Supported Database Systems

```mermaid
graph TD
    A["Skynet Service"] --> B["Database Clients"]
    B --> C["skynet.db.mysql"]
    B --> D["skynet.db.mongo"]
    B --> E["skynet.db.redis"]
    
    C --> F["socketchannel"]
    D --> F
    E --> F
    
    F --> G["Network I/O"]
    
    C -.-> H1["MySQL Server"]
    D -.-> H2["MongoDB Server"]
    E -.-> H3["Redis Server"]
```

Sources: [lualib/skynet/db/mysql.lua](), [lualib/skynet/db/mongo.lua](), [lualib/skynet/db/redis.lua](), [lualib/skynet/socketchannel.lua]()

## Common Connection Layer

All database clients are built on top of the `socketchannel` module, which provides the following key features:

1. **Connection management** - including automatic reconnection
2. **Request/response handling** - correlation of requests with their responses
3. **Error handling** - clean error propagation from network level to application
4. **Channel pooling** - ability to manage multiple connections

### Connection Flow

```mermaid
sequenceDiagram
    participant Service as "Skynet Service"
    participant Client as "Database Client"
    participant Channel as "socketchannel"
    participant DB as "Database Server"
    
    Service->>Client: connect(config)
    Client->>Channel: channel.channel(config)
    Channel->>DB: Connect
    DB-->>Channel: Authentication Challenge
    Channel->>Client: Call auth function
    Client->>DB: Authentication Response
    DB-->>Client: Connection Established
    
    Service->>Client: query/execute/etc.
    Client->>Channel: request(data, callback)
    Channel->>DB: Send request
    DB-->>Channel: Send response
    Channel->>Client: Process with callback
    Client->>Service: Return result
```

Sources: [lualib/skynet/socketchannel.lua:26-57](), [lualib/skynet/socketchannel.lua:474-538]()

## MySQL Client

The MySQL client provides a comprehensive implementation of the MySQL client-server protocol, supporting features such as:

- Regular queries
- Prepared statements
- Transaction handling
- Field type conversion
- Multiple result sets

### Implementation Structure

```mermaid
graph TD
    A["mysql.connect()"] --> B["socketchannel.channel"]
    B --> C["mysql_login()"]

    D["query()"] --> E["_compose_query()"]
    E --> F["socketchannel:request()"]
    F --> G["_query_resp()"]
    
    H["prepare()"] --> I["_compose_stmt_prepare()"]
    I --> J["socketchannel:request()"]
    
    K["execute()"] --> L["_compose_stmt_execute()"]
    L --> M["socketchannel:request()"]
    
    N["read_result()"] --> O["_parse_result_set_header_packet()"]
    O --> P["_recv_field_packet()"]
    P --> Q["_parse_row_data_packet()"]
```

Sources: [lualib/skynet/db/mysql.lua:730-756](), [lualib/skynet/db/mysql.lua:763-770](), [lualib/skynet/db/mysql.lua:827-835](), [lualib/skynet/db/mysql.lua:1054-1068]()

### Usage Example

```lua
local mysql = require "skynet.db.mysql"
local db = mysql.connect({
    host = "127.0.0.1",
    port = 3306,
    database = "testdb",
    user = "username",
    password = "password"
})

-- Simple query
local res = db:query("SELECT * FROM users WHERE age > 18")
for _, row in ipairs(res) do
    print(row.id, row.name, row.age)
end

-- Prepared statement
local stmt = db:prepare("INSERT INTO users(name, age) VALUES(?, ?)")
db:execute(stmt, "Alice", 25)

-- Close statement and connection
db:stmt_close(stmt)
db:disconnect()
```

Sources: [lualib/skynet/db/mysql.lua:763-770](), [lualib/skynet/db/mysql.lua:827-835](), [lualib/skynet/db/mysql.lua:1054-1068]()

## MongoDB Client

The MongoDB client provides a document-oriented interface to MongoDB databases, with support for:

- CRUD operations (Create, Read, Update, Delete)
- Query filters and cursors
- Index management
- Aggregation pipeline
- Authentication

### Object Model

```mermaid
graph TD
    A["mongo.client()"] --> B["mongo_client"]
    B --> C["getDB()"]
    C --> D["mongo_db"]
    D --> E["getCollection()"]
    E --> F["mongo_collection"]
    
    F --> G1["insert()"]
    F --> G2["find()"]
    F --> G3["update()"]
    F --> G4["delete()"]
    F --> G5["aggregate()"]
    F --> G6["createIndex()"]
    
    G2 --> H["mongo_cursor"]
    H --> I1["sort()"]
    H --> I2["skip()"]
    H --> I3["limit()"]
    H --> I4["hasNext()"]
    H --> I5["next()"]
    
    G5 --> J["aggregate_cursor"]
```

Sources: [lualib/skynet/db/mongo.lua:135-164](), [lualib/skynet/db/mongo.lua:166-177](), [lualib/skynet/db/mongo.lua:339-347](), [lualib/skynet/db/mongo.lua:496-516]()

### Usage Example

```lua
local mongo = require "skynet.db.mongo"
local client = mongo.client({
    host = "127.0.0.1",
    port = 27017,
    username = "admin",
    password = "password",
    authdb = "admin"
})

local db = client:getDB("testdb")
local users = db.users

-- Insert document
users:insert({name = "Bob", age = 30, email = "bob@example.com"})

-- Find documents
local cursor = users:find({age = {["$gt"] = 20}})
while cursor:hasNext() do
    local doc = cursor:next()
    print(doc.name, doc.age, doc.email)
end

-- Update document
users:update({name = "Bob"}, {["$set"] = {age = 31}})

-- Create index
users:createIndex({name = 1}, {unique = true})

-- Aggregation
local pipeline = {
    {["$match"] = {age = {["$gt"] = 25}}},
    {["$group"] = {_id = "$name", count = {["$sum"] = 1}}}
}
local agg_cursor = users:aggregate(pipeline)
while agg_cursor:hasNext() do
    local result = agg_cursor:next()
    print(result._id, result.count)
end

client:disconnect()
```

Sources: [lualib/skynet/db/mongo.lua:351-378](), [lualib/skynet/db/mongo.lua:410-428](), [lualib/skynet/db/mongo.lua:468-477](), [lualib/skynet/db/mongo.lua:496-516](), [lualib/skynet/db/mongo.lua:698-726]()

## Redis Client

The Redis client provides a lightweight interface to Redis, supporting:

- All Redis commands via dynamic method generation
- Pipelining for batch operations
- Pub/Sub functionality
- Authentication and database selection

### Architecture

```mermaid
graph TD
    A["redis.connect()"] --> B["socketchannel.channel"]
    B --> C["redis_login()"]
    
    D["command table"] --> E["__index metatable"]
    E --> F["Dynamic command generation"]
    
    G["pipeline()"] --> H["compose_table()"]
    H --> I["socketchannel:request()"]
    
    J["redis.watch()"] --> K["Watch object"]
    K --> L1["subscribe()"]
    K --> L2["psubscribe()"]
    K --> L3["message()"]
```

Sources: [lualib/skynet/db/redis.lua:170-181](), [lualib/skynet/db/redis.lua:183-196](), [lualib/skynet/db/redis.lua:225-253](), [lualib/skynet/db/redis.lua:281-297]()

### Usage Example

```lua
local redis = require "skynet.db.redis"
local db = redis.connect({
    host = "127.0.0.1",
    port = 6379,
    auth = "password",
    db = 0
})

-- Basic operations
db:set("key", "value")
local value = db:get("key")
print(value)

-- Hash operations
db:hmset("user:1", "name", "Charlie", "age", "35")
local user = db:hgetall("user:1")
for i = 1, #user, 2 do
    print(user[i], user[i+1])
end

-- Pipeline for batch operations
local results = db:pipeline({
    {"set", "batch:1", "value1"},
    {"set", "batch:2", "value2"},
    {"get", "batch:1"},
    {"get", "batch:2"}
})

-- Pub/Sub
local watch = redis.watch({
    host = "127.0.0.1",
    port = 6379
})
watch:subscribe("channel")
-- In another coroutine:
local message, channel = watch:message()
print(channel, message)

db:disconnect()
```

Sources: [lualib/skynet/db/redis.lua:170-181](), [lualib/skynet/db/redis.lua:183-196](), [lualib/skynet/db/redis.lua:225-253](), [lualib/skynet/db/redis.lua:281-297](), [test/testpipeline.lua:16-68]()

## Database Request/Response Flow

The following diagram illustrates the common pattern of how database requests and responses are processed in Skynet:

```mermaid
flowchart TD
    A["Service Code"] --> B["Database Client\n(mysql/mongo/redis)"]
    B --> C["Create Request\n(Serialize Data)"]
    C --> D["socketchannel:request()"]
    D --> E["Send to Database Server"]
    E --> F["Receive Response"]
    F --> G["Parse Response\n(Deserialize Data)"]
    G --> H["Convert to Lua Data"]
    H --> I["Return to Service"]
```

Sources: [lualib/skynet/socketchannel.lua:510-538](), [lualib/skynet/db/mysql.lua:614-695](), [lualib/skynet/db/mongo.lua:76-84](), [lualib/skynet/db/redis.lua:47-69]()

## Best Practices

### Connection Management

1. **Connection Pooling**: For high-throughput services, maintain a pool of database connections.
2. **Lazy Connection**: Connections are established when needed; use the `connect()` method when ready.
3. **Connection Cleanup**: Always disconnect when connections are no longer needed:
   ```lua
   db:disconnect()  -- for all clients
   ```

### Error Handling

All database clients provide error information in different ways:

**MySQL**:
```lua
local res, err, errno, sqlstate = db:query("SELECT * FROM invalid_table")
if not res then
    -- Handle error
    print("Error:", err, "errno:", errno, "sqlstate:", sqlstate)
end
```

**MongoDB**:
```lua
local ok, err, ret = collection:safe_insert({duplicate_key = value})
if not ok then
    -- Handle error
    print("Error:", err)
end
```

**Redis**:
```lua
local ok, err = db:get("key")
if not ok then
    -- Handle error
    print("Error:", err)
end
```

### Performance Optimization

1. **Use Prepared Statements** for MySQL to reduce parsing overhead.
2. **Batch Operations** improve performance significantly:
   - MongoDB: `batch_insert()`, `batch_update()`
   - Redis: `pipeline()`
3. **Index Optimization** for database queries.

### Security Considerations

1. **Authentication** for all database connections.
2. **SQL Injection Prevention** using MySQL prepared statements or the `quote_sql_str()` function:
   ```lua
   local safe_value = mysql.quote_sql_str(user_input)
   ```
3. **Validate Input** before using it in queries.

## Implementation Details

### Socket Channel Core

The socket channel module provides a reliable way to communicate with database servers. It manages:

1. Socket connections with auto-reconnect
2. Request serialization and response deserialization
3. Error handling and propagation
4. Request/response correlation

All database clients use this module as their foundation, simplifying their implementation and providing consistent behavior.

Sources: [lualib/skynet/socketchannel.lua]()

### Request Pipeline Management

The socket channel module handles concurrent requests efficiently by:

1. Maintaining a request queue
2. Dispatching responses to appropriate handlers
3. Managing timeouts and errors
4. Supporting both session-based and order-based responses

This makes it particularly suitable for high-throughput database operations.

Sources: [lualib/skynet/socketchannel.lua:139-173](), [lualib/skynet/socketchannel.lua:194-236]()

### Database-Specific Protocol Implementations

Each database client implements its specific wire protocol:

- **MySQL**: Binary protocol with packet sequencing
- **MongoDB**: BSON document format for data exchange
- **Redis**: Simple string-based protocol

These protocol implementations handle the complexities of communicating with their respective database systems while presenting a clean, Lua-friendly API to Skynet services.

Sources: [lualib/skynet/db/mysql.lua:78-86](), [lualib/skynet/db/mongo.lua:76-84](), [lualib/skynet/db/redis.lua:22-69]()

---

# Page: MongoDB Client

# MongoDB Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/config.mongodb
- examples/main_mongodb.lua
- lualib-src/lsha1.c
- lualib-src/lua-bson.c
- lualib-src/lua-crypt.c
- lualib-src/lua-mongo.c
- lualib/skynet/db/mongo.lua
- lualib/skynet/db/redis.lua
- lualib/skynet/socketchannel.lua
- test/testbson.lua
- test/testcrypt.lua
- test/testmongodb.lua
- test/testsha.lua

</details>



The MongoDB Client is a Lua interface for interacting with MongoDB databases in Skynet. It provides a feature-rich API for connecting to MongoDB servers, executing queries, and managing data using the BSON (Binary JSON) format. This document covers the client's architecture, connection management, authentication, and common database operations.

## Architecture Overview

The MongoDB client is built as a layered system that handles everything from network communication to document serialization.

```mermaid
graph TD
    A["Application Code"] --> B["mongo.lua Client API"]
    B --> C["BSON Encoding/Decoding\n(lua-bson.c)"]
    B --> D["MongoDB Protocol\n(lua-mongo.c)"]
    C --> D
    D --> E["Socket Channel"]
    E --> F["MongoDB Server"]
```

**MongoDB Client Component Architecture**

```mermaid
graph TD
    A["mongo.client"] --> B["mongo_client object"]
    B --> C["mongo_db object"]
    C --> D["mongo_collection object"]
    D --> E["mongo_cursor object"]
    D --> F["aggregate_cursor object"]
    
    G["bson module"] --> C
    G --> D
    G --> E
    G --> F
    
    H["socketchannel"] --> B
    
    I["driver module"] --> B
```

Sources: [lualib/skynet/db/mongo.lua:1-37](), [lualib/skynet/db/mongo.lua:134-164]()

## Connection and Authentication

### Creating a Client

To connect to a MongoDB server, you create a client object that manages the connection:

```lua
local mongo = require "skynet.db.mongo"
local client = mongo.client({
    host = "127.0.0.1",
    port = 27017,
    username = "username", -- optional
    password = "password", -- optional
    authdb = "admin",      -- optional
    authmod = "scram_sha1" -- optional, default is "scram_sha1"
})
```

The client supports connecting to replica sets by providing a list of hosts:

```lua
local client = mongo.client({
    rs = {
        {host = "host1", port = 27017},
        {host = "host2", port = 27017},
        {host = "host3", port = 27017}
    },
    username = "username",
    password = "password",
    authdb = "admin"
})
```

Sources: [lualib/skynet/db/mongo.lua:134-164](), [test/testmongodb.lua:10-25]()

### Authentication Flow

The client supports two authentication methods:
- SCRAM-SHA-1 (default)
- MongoDB-CR (legacy)

```mermaid
sequenceDiagram
    participant A as Application
    participant C as mongo.client
    participant S as socketchannel
    participant M as MongoDB Server
    
    A->>C: mongo.client(conf)
    C->>S: channel.new
    S->>M: Socket Connection
    
    alt If authentication required
        S->>M: saslStart (SCRAM-SHA-1)
        M-->>S: Server challenge
        S->>M: saslContinue (client proof)
        M-->>S: Server verification
        S->>M: saslContinue (empty)
        M-->>S: Success
    end
    
    S->>M: ismaster command
    M-->>S: ismaster response
    
    alt If not master
        S->>M: Connect to primary
    end
    
    C-->>A: client object
```

Sources: [lualib/skynet/db/mongo.lua:91-133](), [lualib/skynet/db/mongo.lua:200-287]()

## BSON Handling

MongoDB uses BSON (Binary JSON) for document storage. The client provides comprehensive support for encoding and decoding BSON documents.

### BSON Types and Special Values

The client supports various BSON data types:

```lua
local bson = require "bson"

-- Special BSON types
local null = bson.null           -- BSON null
local objectid = bson.objectid() -- Generate a new ObjectId
local date = bson.date(os.time()) -- BSON date type
local timestamp = bson.timestamp(os.time()) -- BSON timestamp
local regex = bson.regex("pattern", "options") -- BSON regex
local binary = bson.binary("binary data") -- BSON binary
local int64 = bson.int64(9223372036854775807) -- BSON int64
local minkey = bson.minkey -- BSON min key
local maxkey = bson.maxkey -- BSON max key
```

Sources: [lualib-src/lua-bson.c:1024-1061](), [lualib/skynet/db/mongo.lua:16-24]()

### BSON Encoding/Decoding Process

```mermaid
graph TD
    A["Lua Table"] --> B["bson.encode()"]
    B --> C["Analyze Table Structure"]
    C --> D["Determine if Array or Document"]
    D --> E["Encode Fields by Type"]
    E --> F["BSON Binary Data"]
    
    G["BSON Binary Data"] --> H["bson.decode()"]
    H --> I["Parse Document Structure"]
    I --> J["Convert BSON Types to Lua"]
    J --> K["Lua Table"]
```

Sources: [lualib-src/lua-bson.c:436-553](), [lualib-src/lua-bson.c:602-740]()

## Database Operations

### Basic Collection Operations

After connecting, you can access databases and collections:

```lua
local db = client:getDB("mydatabase")
-- OR using table syntax
local db = client.mydatabase

local collection = db:getCollection("mycollection")
-- OR using table syntax
local collection = db.mycollection
```

Sources: [lualib/skynet/db/mongo.lua:166-177](), [lualib/skynet/db/mongo.lua:338-347]()

### Insert Operations

```lua
-- Insert a single document
collection:insert({name = "John", age = 30})

-- Insert with returned status
local ok, err, ret = collection:safe_insert({name = "John", age = 30})
if not ok then
    print("Insert failed:", err)
end

-- Batch insert multiple documents
collection:batch_insert({
    {name = "John", age = 30},
    {name = "Jane", age = 25}
})

-- Safe batch insert
local ok, err, ret = collection:safe_batch_insert({
    {name = "John", age = 30},
    {name = "Jane", age = 25}
})
```

Sources: [lualib/skynet/db/mongo.lua:351-407](), [test/testmongodb.lua:40-60]()

### Query Operations

```lua
-- Find all documents in a collection
local cursor = collection:find()

-- Find with a query filter
local cursor = collection:find({age = {['$gt'] = 25}})

-- Find with projection
local cursor = collection:find({age = {['$gt'] = 25}}, {name = 1, age = 1})

-- Find a single document
local doc = collection:findOne({name = "John"})

-- Using cursors
while cursor:hasNext() do
    local doc = cursor:next()
    print(doc.name, doc.age)
end

-- Cursor operations
cursor = collection:find({age = {['$gt'] = 0}})
    :sort({age = 1})  -- Sort by age ascending
    :skip(10)         -- Skip first 10 results
    :limit(5)         -- Limit to 5 results
    :hint("age_index") -- Use a specific index
```

Sources: [lualib/skynet/db/mongo.lua:496-557](), [lualib/skynet/db/mongo.lua:726-794](), [test/testmongodb.lua:107-122]()

### Update Operations

```lua
-- Update a document
collection:update(
    {name = "John"}, -- query
    {['$set'] = {age = 31}}, -- update
    false, -- upsert (insert if not exists)
    false  -- multi (update multiple documents)
)

-- Safe update
local ok, err = collection:safe_update(
    {name = "John"}, 
    {['$set'] = {age = 31}}, 
    false, 
    false
)

-- Batch update
collection:batch_update({
    {
        query = {name = "John"},
        update = {['$set'] = {age = 31}},
        upsert = false,
        multi = false
    },
    {
        query = {name = "Jane"},
        update = {['$set'] = {age = 26}},
        upsert = false,
        multi = false
    }
})
```

Sources: [lualib/skynet/db/mongo.lua:411-457](), [test/testmongodb.lua:229-246]()

### Delete Operations

```lua
-- Delete documents
collection:delete({name = "John"}, false) -- false = delete all matching

-- Safe delete
local ok, err = collection:safe_delete({name = "John"}, false)

-- Batch delete
local ok, err = collection:safe_batch_delete(
    {
        {name = "John"},
        {name = "Jane"}
    }, 
    false
)
```

Sources: [lualib/skynet/db/mongo.lua:464-494](), [test/testmongodb.lua:203-227]()

## Index Management

```lua
-- Create a simple index
collection:createIndex({username = 1})

-- Create a unique index
collection:createIndex({username = 1}, {unique = true})

-- Create a compound index
collection:createIndex(
    {{username = 1}, {email = 1}},
    {unique = true}
)

-- Create an index with expiration
collection:createIndex(
    {created_at = 1}, 
    {expireAfterSeconds = 3600} -- Expire after 1 hour
)

-- Drop an index
collection:dropIndex("username_1")

-- Drop all indexes
collection:dropIndex("*")
```

Sources: [lualib/skynet/db/mongo.lua:600-675](), [test/testmongodb.lua:70-76](), [test/testmongodb.lua:156-168]()

## Aggregation

The client supports MongoDB's powerful aggregation framework:

```lua
local pipeline = {
    {
        ["$match"] = {age = {["$gt"] = 25}}
    },
    {
        ["$group"] = {
            _id = "$department",
            avg_age = {["$avg"] = "$age"},
            count = {["$sum"] = 1}
        }
    },
    {
        ["$sort"] = {avg_age = -1}
    }
}

local cursor = collection:aggregate(pipeline)
while cursor:hasNext() do
    local result = cursor:next()
    print(result._id, result.avg_age, result.count)
end
```

Sources: [lualib/skynet/db/mongo.lua:698-726](), [lualib/skynet/db/mongo.lua:837-919](), [test/testmongodb.lua:125-153]()

## Error Handling

The client provides "safe" versions of operations that return error details:

```lua
local ok, err, ret = collection:safe_insert({_id = "duplicate"})
if not ok then
    print("Error:", err)
    -- Handle error
end
```

The error handling pattern follows:
- First return value: boolean success indicator
- Second return value: error message (if failed)
- Third return value: detailed response from MongoDB (if available)

Sources: [lualib/skynet/db/mongo.lua:358-381](), [test/testmongodb.lua:72-76]()

## Implementation Details

### Protocol Implementation

The MongoDB client uses the OP_MSG protocol format introduced in MongoDB 3.6:

```mermaid
graph TD
    A["Protocol Layer"] --> B["lua-mongo.c"]
    B --> C["op_msg function"]
    C --> D["Create message buffer"]
    D --> E["Add header fields"]
    E --> F["Add command document"]
    F --> G["Return serialized message"]
```

Sources: [lualib-src/lua-mongo.c:227-258](), [lualib/skynet/db/mongo.lua:301-317]()

### Socket Channel

The client uses Skynet's socket channel for communication, which provides:
- Automatic reconnection
- Connection pooling
- Backup server failover for replica sets
- Node selection logic (prefer primary)

Sources: [lualib/skynet/socketchannel.lua:1-585](), [lualib/skynet/db/mongo.lua:134-164]()

## Best Practices

1. **Use safe operations** when data integrity is critical
2. **Create proper indexes** to optimize query performance
3. **Handle authentication failures** gracefully
4. **Use replica sets** for high availability
5. **Manage connections** properly by reusing client objects
6. **Use projection** to limit fields returned by queries
7. **Batch operations** when inserting/updating/deleting multiple documents

## Conclusion

The MongoDB client in Skynet provides a comprehensive interface to MongoDB databases, supporting all common operations with a clean, idiomatic Lua API. It handles the complexities of BSON encoding/decoding, connection management, and the MongoDB wire protocol while providing a simple interface for application code.

This client is suitable for a wide range of applications, from simple data storage to complex querying and aggregation tasks.

---

# Page: MySQL Client

# MySQL Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lualib/loader.lua
- lualib/skynet/db/mysql.lua
- lualib/skynet/multicast.lua
- lualib/skynet/require.lua

</details>



The MySQL Client in Skynet provides a comprehensive interface for connecting to and interacting with MySQL databases. This module enables services to execute SQL queries, use prepared statements, and handle database operations within the actor-based architecture of Skynet.

For MongoDB integration, see [MongoDB Client](#5.1), and for Redis functionality, see [Redis Client](#5.3).

## Overview

The MySQL client is implemented as a Lua module that communicates with MySQL servers using the MySQL client/server protocol. The implementation is built on top of Skynet's socket channel abstraction, providing non-blocking database operations that integrate well with Skynet's concurrency model.

```mermaid
graph TD
    A["Skynet Service"] --> B["MySQL Client API"]
    B --> C["Socket Channel"]
    C --> D["MySQL Protocol Implementation"]
    D --> E["MySQL Server"]
    
    B -- "query()" --> F["Regular Queries"]
    B -- "prepare() + execute()" --> G["Prepared Statements"]
    
    F --> D
    G --> D
```

**Diagram: MySQL Client Architecture in Skynet**

Sources: [lualib/skynet/db/mysql.lua:9-11](), [lualib/skynet/db/mysql.lua:730-756](), [lualib/skynet/db/mysql.lua:763-770](), [lualib/skynet/db/mysql.lua:828-835]()

## Connection Management

### Establishing a Connection

To connect to a MySQL server, create a new MySQL client instance with configuration options:

```lua
local mysql = require "skynet.db.mysql"
local db = mysql.connect({
    host = "127.0.0.1",
    port = 3306,
    database = "mydb",
    user = "username",
    password = "password",
    charset = "utf8mb4",
    max_packet_size = 1024 * 1024, -- default 1MB
    compact_arrays = false         -- result format setting
})
```

The connection options include:
- **host**: MySQL server hostname or IP address
- **port**: MySQL server port (default: 3306)
- **database**: Database name to use
- **user**: Username for authentication
- **password**: Password for authentication
- **charset**: Character set (default: default server charset)
- **max_packet_size**: Maximum packet size (default: 1MB)
- **compact_arrays**: Whether to return results as array-like tables (default: false)
- **on_connect**: Optional callback function to run after connection is established

Sources: [lualib/skynet/db/mysql.lua:730-756]()

### Disconnecting

To properly close a connection:

```lua
db:disconnect()
```

Sources: [lualib/skynet/db/mysql.lua:758-761]()

## Executing Queries

### Basic Queries

To execute a standard SQL query:

```lua
local res = db:query("SELECT * FROM users WHERE id = 1")
```

The query result structure varies based on the type of query:

For SELECT queries, the result is a table of rows:
```lua
-- With default compact_arrays = false
-- res[1]["column_name"] accesses the first row's column
local name = res[1].name

-- With compact_arrays = true
-- res[1][1] accesses the first row's first column
local name = res[1][1]
```

For INSERT/UPDATE/DELETE queries, the result contains:
- **affected_rows**: Number of affected rows
- **insert_id**: Last insert ID (for AUTO_INCREMENT columns)
- **server_status**: Server status flags
- **warning_count**: Number of warnings

Sources: [lualib/skynet/db/mysql.lua:763-770](), [lualib/skynet/db/mysql.lua:395-420](), [lualib/skynet/db/mysql.lua:321-335]()

## Prepared Statements

Prepared statements provide better performance for repeated queries and protection against SQL injection.

```mermaid
sequenceDiagram
    participant S as "Skynet Service"
    participant C as "MySQL Client"
    participant DB as "MySQL Server"
    
    S->>C: "prepare(sql)"
    C->>DB: "COM_STMT_PREPARE"
    DB->>C: "Statement Handle"
    C->>S: "Statement Object"
    
    S->>C: "execute(stmt, param1, param2, ...)"
    C->>DB: "COM_STMT_EXECUTE"
    DB->>C: "Result Data"
    C->>S: "Result Table"
    
    S->>C: "stmt_close(stmt)"
    C->>DB: "COM_STMT_CLOSE"
```

**Diagram: Prepared Statement Lifecycle**

Sources: [lualib/skynet/db/mysql.lua:828-835](), [lualib/skynet/db/mysql.lua:1054-1068](), [lualib/skynet/db/mysql.lua:1095-1099]()

### Preparing a Statement

```lua
local stmt = db:prepare("SELECT * FROM users WHERE id = ? AND status = ?")
```

The prepared statement object contains:
- **prepare_id**: Internal statement ID
- **param_count**: Number of parameters
- **field_count**: Number of result fields
- **params**: Parameter metadata
- **fields**: Result field metadata

Sources: [lualib/skynet/db/mysql.lua:828-835](), [lualib/skynet/db/mysql.lua:772-819]()

### Executing a Prepared Statement

```lua
local res = db:execute(stmt, 1, "active")
```

Parameters are automatically converted to appropriate MySQL data types:
- Lua numbers → MySQL INT/DOUBLE
- Lua strings → MySQL VARCHAR/TEXT
- Lua booleans → MySQL TINY (0/1)
- Lua nil → MySQL NULL

Sources: [lualib/skynet/db/mysql.lua:1054-1068](), [lualib/skynet/db/mysql.lua:542-565]()

### Resetting and Closing Statements

```lua
-- Reset statement for reuse with different parameters
db:stmt_reset(stmt)

-- Close statement when no longer needed
db:stmt_close(stmt)
```

Sources: [lualib/skynet/db/mysql.lua:1078-1085](), [lualib/skynet/db/mysql.lua:1095-1099]()

## Data Type Handling

The MySQL client automatically converts between MySQL data types and Lua types:

| MySQL Type | Lua Type | Notes |
|------------|----------|-------|
| TINY/SHORT/LONG/INT24 | number | Integer values |
| FLOAT/DOUBLE | number | Floating-point values |
| LONGLONG | number | 64-bit integer (may lose precision) |
| VARCHAR/CHAR/TEXT | string | Text values |
| DATE | string | Format: "YYYY-MM-DD" |
| DATETIME/TIMESTAMP | string | Format: "YYYY-MM-DD HH:MM:SS" |
| NULL | nil | NULL value |

Sources: [lualib/skynet/db/mysql.lua:90-99](), [lualib/skynet/db/mysql.lua:870-890]()

## Error Handling

All client methods return results with error information when an operation fails:

```lua
local res = db:query("SELECT * FROM non_existent_table")
if res.badresult then
    print("Error:", res.err, "Errno:", res.errno, "SQLState:", res.sqlstate)
end
```

Error objects contain:
- **badresult**: Flag indicating an error occurred
- **err**: Error message
- **errno**: MySQL error code
- **sqlstate**: SQL state code

Sources: [lualib/skynet/db/mysql.lua:696-707](), [lualib/skynet/db/mysql.lua:1016-1023]()

## Utility Functions

### Server Version

Get the connected MySQL server version:

```lua
local version = db:server_ver()
```

Sources: [lualib/skynet/db/mysql.lua:1118-1120]()

### Connection Health Check

Test if the connection is still alive:

```lua
local res = db:ping()
if not res.badresult then
    print("Connection is alive")
end
```

Sources: [lualib/skynet/db/mysql.lua:1102-1116]()

### SQL String Escaping

Escape strings to prevent SQL injection:

```lua
local safe_string = mysql.quote_sql_str("O'Reilly")
-- Returns: 'O\'Reilly'
```

Sources: [lualib/skynet/db/mysql.lua:1134-1136](), [lualib/skynet/db/mysql.lua:1122-1132]()

## Implementation Details

```mermaid
graph TD
    A["socketchannel.channel"] --> B["MySQL Client"]
    
    B --> C["Connection Management"]
    B --> D["Query Execution"]
    B --> E["Protocol Implementation"]
    
    C --> C1["connect()"]
    C --> C2["disconnect()"]
    C --> C3["ping()"]
    
    D --> D1["query()"]
    D --> D2["prepare()"]
    D --> D3["execute()"]
    D --> D4["stmt_reset()"]
    D --> D5["stmt_close()"]
    
    E --> E1["_compose_packet()"]
    E --> E2["_recv_packet()"]
    E --> E3["MySQL Protocol Parsers"]
    
    F["MySQL Data Types"] --> G["Lua Type Converters"]
    G --> D
```

**Diagram: MySQL Client Implementation Components**

Sources: [lualib/skynet/db/mysql.lua:9-11](), [lualib/skynet/db/mysql.lua:224-261](), [lualib/skynet/db/mysql.lua:90-99]()

The client is built on several key components:

1. **Socket Channel**: Uses Skynet's socket channel for non-blocking network I/O

2. **Protocol Implementation**:
   - **Packet Composition**: Functions to create protocol packets (_compose_query, _compose_stmt_prepare, etc.)
   - **Packet Parsing**: Functions to parse response packets (_parse_ok_packet, _parse_field_packet, etc.)
   - **Authentication**: MySQL authentication protocol implementation with password scrambling

3. **Result Processing**:
   - Converts binary protocol data to Lua data types
   - Formats result sets as tables
   - Handles multiple result sets

Sources: [lualib/skynet/db/mysql.lua:77-86](), [lualib/skynet/db/mysql.lua:224-228](), [lualib/skynet/db/mysql.lua:230-261](), [lualib/skynet/db/mysql.lua:321-335](), [lualib/skynet/db/mysql.lua:358-393](), [lualib/skynet/db/mysql.lua:395-420]()

## Best Practices

1. **Connection Management**:
   - Create connections when your service starts
   - Reuse connections instead of creating new ones for each query
   - Properly disconnect when shutting down your service

2. **Query Execution**:
   - Use prepared statements for frequently executed queries
   - Use prepared statements with parameters for user input to prevent SQL injection
   - Close prepared statements when no longer needed

3. **Error Handling**:
   - Always check for query errors
   - Implement proper retry logic for transient database errors

4. **Performance**:
   - Minimize the number of queries by fetching all needed data in one query
   - Use transactions for multiple related operations
   - Consider setting compact_arrays to true if you need to process large result sets

Sources: [lualib/skynet/db/mysql.lua:763-770](), [lualib/skynet/db/mysql.lua:1054-1068]()

## Integration with Skynet

The MySQL client is designed to work seamlessly with Skynet's actor model:

1. **Non-blocking Operations**: All database operations are non-blocking, allowing the service to handle other messages while waiting for database responses.

2. **Socket Channel**: Uses Skynet's socket channel abstraction for efficient network communication.

3. **Initialization**: The client is loaded using Skynet's require system, which ensures proper initialization within the service lifecycle.

Sources: [lualib/skynet/db/mysql.lua:9-11](), [lualib/skynet/require.lua:1-8]()

---

# Page: Redis Client

# Redis Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- test/testpipeline.lua

</details>



This document describes the Redis client implementation in Skynet, which provides a Lua interface for connecting to and interacting with Redis servers. The Redis client supports all standard Redis commands as well as advanced features like pipelining and transactions.

For database integration with MongoDB, see [MongoDB Client](#5.1). For MySQL database integration, see [MySQL Client](#5.2).

## Overview

The Redis client in Skynet is a Lua module that provides a high-level interface for communicating with Redis servers. It is built on top of Skynet's socket channel infrastructure, allowing for efficient connection pooling and non-blocking I/O operations.

```mermaid
graph TD
    subgraph "Skynet Service"
        A["Lua Service"] --> B["redis Module"]
    end
    
    subgraph "Redis Client Architecture"
        B --> C["Socket Channel"]
        C --> D["Network Layer"]
    end
    
    D --> E["Redis Server"]
    
    class A,B,C,D,E node;
```

Sources: [test/testpipeline.lua:1-8]()

## Connection Management

The Redis client provides straightforward connection management through a configuration table that specifies connection parameters.

### Connection Configuration

```lua
local redis = require "skynet.db.redis"

local conf = {
    host = "127.0.0.1",  -- Redis server host
    port = 6379,         -- Redis server port
    db = 0,              -- Redis database index
    auth = nil,          -- Optional password for authentication
    timeout = nil        -- Optional connection timeout
}

local db = redis.connect(conf)
```

The client automatically handles connections and reconnections, providing a reliable interface even when network issues occur.

### Disconnect

To properly release resources when the Redis connection is no longer needed:

```lua
db:disconnect()
```

Sources: [test/testpipeline.lua:4-8](), [test/testpipeline.lua:17](), [test/testpipeline.lua:67]()

## Command Execution

The Redis client supports all standard Redis commands directly as methods on the database connection object.

```mermaid
sequenceDiagram
    participant "Skynet Service" as S
    participant "Redis Client" as RC
    participant "Redis Server" as RS
    
    S->>RC: "db:command(args)"
    RC->>RS: "command args"
    RS->>RC: "response"
    RC->>S: "parsed result"
```

For example:

```lua
-- Set a key
local ok = db:set("key", "value")

-- Get a key
local value = db:get("key")

-- Hash operations
db:hmset("myhash", "field1", "value1", "field2", "value2")
local hash = db:hgetall("myhash")
```

The Redis client automatically converts the Redis protocol responses into appropriate Lua data types.

Sources: [test/testpipeline.lua:33-47]()

## Pipelining

One of the most powerful features of the Redis client is its support for pipelining, which allows multiple commands to be sent to the Redis server in a single network transaction, reducing latency and improving throughput.

```mermaid
graph TD
    subgraph "Regular Command Execution"
        A1["Command 1"] --> B1["Network Round Trip 1"]
        B1 --> C1["Response 1"]
        C1 --> A2["Command 2"]
        A2 --> B2["Network Round Trip 2"]
        B2 --> C2["Response 2"]
    end
    
    subgraph "Pipelined Execution"
        D1["Command 1"] --> E["Single Network Round Trip"]
        D2["Command 2"] --> E
        E --> F1["Response 1"]
        E --> F2["Response 2"]
    end
```

The Skynet Redis client supports two different approaches to pipelining:

### Function-Based Pipelining

This approach provides a more expressive, fluent interface for constructing pipelines:

```lua
local ret = db:pipelining(function(red)
    red:multi()
    red:hincrby("hello", 1, 1)
    red:del("hello")
    red:hmset("hello", 1, 1, 2, 2, 3, 3)
    red:hgetall("hello")
    red:exec()
end)
```

In this approach, a function is passed to the `pipelining` method, and inside this function, Redis commands are called on the temporary `red` object. All these commands are collected and sent as a batch to the Redis server.

### Table-Based Pipelining

This approach allows pipeline construction using tables of commands:

```lua
local ret = db:pipeline({
    {"hincrby", "hello", 1, 1},
    {"del", "hello"},
    {"hmset", "hello", 1, 1, 2, 2, 3, 3},
    {"hgetall", "hello"},
})
```

Each command is represented as a table where the first element is the command name and the remaining elements are the arguments.

Sources: [test/testpipeline.lua:19-31](), [test/testpipeline.lua:33-47](), [test/testpipeline.lua:49-65]()

## Working with Results

The Redis client parses responses into Lua data structures. For commands like `hgetall` that return key-value pairs, additional processing may be needed:

```lua
local function read_table(t)
    local result = {}
    for i = 1, #t, 2 do 
        result[t[i]] = t[i + 1] 
    end
    return result
end

-- Using the helper function
local hash_data = db:hgetall("myhash")
local parsed_hash = read_table(hash_data)
```

When using pipelining, the results are returned as a table containing all command responses in order:

```lua
local ret = db:pipeline({
    {"hincrby", "hello", 1, 1},
    {"del", "hello"},
    {"hmset", "hello", 1, 1, 2, 2, 3, 3},
    {"hgetall", "hello"},
}, {})  -- Empty table for storing results

-- Access individual command results
print(ret[1].out)  -- Result of hincrby
print(ret[2].out)  -- Result of del
print(ret[3].out)  -- Result of hmset

-- Process hgetall result
for k, v in pairs(read_table(ret[4].out)) do
    print(k, v)
end
```

Sources: [test/testpipeline.lua:10-14](), [test/testpipeline.lua:44-46](), [test/testpipeline.lua:58-64]()

## Redis Transactions

The Redis client supports Redis transactions through the `MULTI` and `EXEC` commands. When combined with pipelining, this allows for atomic execution of multiple commands:

```mermaid
sequenceDiagram
    participant "Skynet Service" as S
    participant "Redis Client" as RC
    participant "Redis Server" as RS
    
    S->>RC: "Begin Pipeline with MULTI"
    RC->>RS: "MULTI"
    RS->>RC: "OK"
    
    S->>RC: "Command 1"
    RC->>RS: "Command 1"
    RS->>RC: "QUEUED"
    
    S->>RC: "Command 2"
    RC->>RS: "Command 2"
    RS->>RC: "QUEUED"
    
    S->>RC: "EXEC"
    RC->>RS: "EXEC"
    RS->>RC: "Array of results"
    RC->>S: "Processed results"
```

Example of transaction using function-based pipelining:

```lua
local ret = db:pipelining(function(red)
    red:multi()
    red:set("key1", "value1")
    red:set("key2", "value2")
    red:exec()
end)

-- ret contains the results of EXEC command
-- which is an array of responses for each command in the transaction
```

Sources: [test/testpipeline.lua:36-42]()

## Internal Implementation

The Redis client is built on top of Skynet's socket channel infrastructure. When commands are executed, they are:

1. Encoded according to the Redis protocol (RESP)
2. Sent over the network via the socket channel
3. Responses are read from the socket
4. Responses are parsed according to the Redis protocol
5. Parsed responses are returned to the caller

```mermaid
graph TD
    subgraph "Redis Client Implementation"
        A["redis.connect()"] --> B["Create Socket Channel"]
        B --> C["Command Methods"]
        C --> D["RESP Encoder"]
        D --> E["Socket Send"]
        F["Socket Receive"] --> G["RESP Parser"]
        G --> H["Result Processing"]
        H --> I["Return to Caller"]
    end
    
    E --> J["Redis Server"]
    J --> F
    
    subgraph "Pipelining Features"
        K["Pipeline Method"] --> L["Collect Commands"]
        L --> M["Batch Send"]
        N["Batch Receive"] --> O["Process Results"]
    end
    
    M --> J
    J --> N
```

The client implementation handles all the complexities of the Redis protocol, connection management, and response parsing, providing a clean and simple API for Skynet services.

Sources: [test/testpipeline.lua:1-69]()

## Best Practices

When using the Redis client in Skynet, consider the following best practices:

1. **Use pipelining** whenever possible for batching multiple commands to reduce network overhead.

2. **Reuse connections** instead of creating new ones for each operation, as connection establishment is relatively expensive.

3. **Use transactions (MULTI/EXEC)** when you need atomicity for a sequence of commands.

4. **Handle Redis server errors** properly, as they can occur due to various reasons like memory issues, connection problems, or invalid commands.

5. **Properly disconnect** the client when it's no longer needed to free resources.

6. **Consider connection pooling** for high-throughput applications with many concurrent Redis operations.

Sources: [test/testpipeline.lua:33-47](), [test/testpipeline.lua:49-65](), [test/testpipeline.lua:67-68]()

## Conclusion

The Redis client in Skynet provides a robust, efficient, and easy-to-use interface for interacting with Redis servers. It supports all standard Redis commands, pipelining for improved performance, and transactions for atomicity. Built on Skynet's socket channel infrastructure, it integrates seamlessly with the rest of the Skynet framework.

For applications requiring high-performance caching, pub/sub messaging, or other Redis features, the Skynet Redis client offers a solid foundation with minimal overhead.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rd/lua/lapi.c
- 3rd/lua/lfunc.c
- 3rd/lua/lgc.c
- 3rd/lua/lobject.h
- 3rd/lua/lstring.c
- 3rd/lua/lstring.h
- lualib-src/lua-memory.c
- lualib-src/lua-sharetable.c
- lualib/skynet/sharetable.lua
- service/cmemory.lua
- skynet-src/malloc_hook.c
- skynet-src/malloc_hook.h
- skynet-src/skynet.h
- skynet-src/skynet_malloc.h
- test/testsharetable.lua

</details>



Skynet's memory management system provides efficient control over memory allocation, tracking, and optimization. This page describes the core memory management components in Skynet, including the memory allocation hooks, memory tracking facilities, shared table mechanism, and integration with Lua's garbage collector.

For information about specific memory-related services, see [Debug and Development Tools](#7).

## Overview

Skynet's memory management consists of several interrelated components that work together to provide efficient memory usage with detailed tracking capabilities:

```mermaid
graph TD
    subgraph "Memory Management System"
        A["malloc_hook"] --> B["Memory Tracking"]
        A --> C["Memory Allocation"]
        D["sharetable"] --> E["Table Sharing"]
        F["Lua GC Integration"] --> G["Object Lifecycle"]
        
        C --> C1["skynet_malloc"]
        C --> C2["skynet_realloc"]
        C --> C3["skynet_free"]
        
        B --> B1["memory.total()"]
        B --> B2["memory.block()"]
        B --> B3["memory.info()"]
        
        E --> E1["sharetable.query()"]
        E --> E2["sharetable.update()"]
        
        G --> G1["luaC_checkGC()"]
        G --> G2["Garbage Collection"]
    end
```

Sources: [skynet-src/malloc_hook.c](), [lualib/skynet/sharetable.lua](), [3rd/lua/lgc.c](), [lualib-src/lua-memory.c]()

## Memory Allocation System

Skynet implements a custom memory allocation layer on top of jemalloc to provide detailed tracking and management capabilities. The system intercepts all memory allocations, allowing it to track memory usage per service.

```mermaid
sequenceDiagram
    participant App as "Skynet Service"
    participant Hook as "malloc_hook"
    participant JeMalloc as "jemalloc"
    
    App->>Hook: skynet_malloc(size)
    Hook->>JeMalloc: je_malloc(size + PREFIX_SIZE)
    JeMalloc-->>Hook: raw_pointer
    Hook->>Hook: fill_prefix(raw_pointer, size, PREFIX_SIZE)
    Hook-->>App: pointer to usable memory
    
    App->>Hook: skynet_free(pointer)
    Hook->>Hook: clean_prefix(pointer)
    Hook->>JeMalloc: je_free(raw_pointer)
```

The memory allocation hooks add a prefix to each allocated block that contains:
- Size of the allocation
- Handle of the service that allocated the memory
- Validation tags (in debug mode)

Sources: [skynet-src/malloc_hook.c:190-214](), [skynet-src/malloc_hook.h]()

### Core Memory Functions

Skynet provides the following memory management functions:

| Function | Description |
|----------|-------------|
| `skynet_malloc(size)` | Allocates memory of specified size |
| `skynet_realloc(ptr, size)` | Resizes a previously allocated memory block |
| `skynet_free(ptr)` | Frees a previously allocated memory block |
| `skynet_calloc(nmemb, size)` | Allocates and zero-initializes an array |
| `skynet_strdup(str)` | Duplicates a string in memory |
| `skynet_memalign(alignment, size)` | Allocates aligned memory |

Sources: [skynet-src/malloc_hook.c:190-262](), [skynet-src/skynet_malloc.h]()

### Memory Tracking

Skynet tracks memory usage by service handle, providing detailed information about memory allocation:

```mermaid
graph TD
    subgraph "Memory Tracking"
        A["Global Stats"] --> A1["_used_memory"]
        A --> A2["_memory_block"]
        
        B["Per-Service Stats"] --> B1["mem_stats[SLOT_SIZE]"]
        B1 --> B2["handle"]
        B1 --> B3["allocated"]
        
        C["Memory Reporting"] --> C1["malloc_used_memory()"]
        C --> C2["malloc_memory_block()"]
        C --> C3["dump_c_mem()"]
        C --> C4["memory.info()"]
    end
```

Memory tracking information is accessible through the Lua API:

```lua
local memory = require "skynet.memory"
print("Total memory:", memory.total())
print("Total blocks:", memory.block())
local info = memory.info()  -- Returns table of memory usage by service handle
memory.dump()  -- Prints memory usage by service to console
```

Sources: [skynet-src/malloc_hook.c:301-377](), [lualib-src/lua-memory.c]()

## Shared Tables

The sharetable system allows Lua tables to be shared between multiple services, significantly reducing memory usage when many services need access to the same data.

```mermaid
graph TD
    subgraph "Sharetable System"
        A["Service A"] --> B["sharetable service"]
        C["Service B"] --> B
        D["Service C"] --> B
        
        B --> E["matrix"]
        B --> F["files"]
        
        E --> G["Shared Table Data"]
        F --> H["Filename Mapping"]
        
        I["Operations"] --> I1["sharetable.loadtable()"]
        I --> I2["sharetable.query()"]
        I --> I3["sharetable.update()"]
    end
```

When a table is shared:
1. It's loaded into the sharetable service using `sharetable.loadtable()`, `sharetable.loadfile()`, or `sharetable.loadstring()`
2. Other services can access it using `sharetable.query()`
3. When the table is updated, services can call `sharetable.update()` to receive the updates

Tables are marked as shared and cannot be modified directly. When updates occur, references to the shared tables are replaced with references to the updated tables.

Sources: [lualib/skynet/sharetable.lua](), [lualib-src/lua-sharetable.c]()

### Sharing Process

```mermaid
sequenceDiagram
    participant S1 as "Service 1"
    participant ST as "sharetable service"
    participant S2 as "Service 2"
    
    S1->>ST: sharetable.loadtable("config", table)
    ST->>ST: store table in matrix
    
    S2->>ST: sharetable.query("config")
    ST-->>S2: return shared table clone
    
    S1->>ST: sharetable.loadtable("config", new_table)
    S2->>ST: sharetable.update("config")
    ST-->>S2: update references to new version
```

Using shared tables is particularly effective for:
- Configuration data accessed by multiple services
- Static game data (item properties, map data, etc.)
- Any read-only data needed by multiple services

Sources: [lualib/skynet/sharetable.lua:206-249](), [lualib-src/lua-sharetable.c:59-85]()

## Lua Garbage Collection Integration

Skynet integrates with Lua's garbage collector to manage memory for Lua objects. The Skynet framework uses a modified version of Lua that includes:

- String interning through `lstring.c`
- Shared string capabilities (`lua_sharestring`)
- Integration with the Skynet memory allocator through `skynet_lalloc`

```mermaid
graph TD
    subgraph "Lua GC Integration"
        A["Lua State"] --> B["Lua Objects"]
        B --> B1["Tables"]
        B --> B2["Strings"]
        B --> B3["Functions"]
        B --> B4["Userdata"]
        
        C["GC Operations"] --> C1["luaC_checkGC()"]
        C --> C2["luaC_fullgc()"]
        C --> C3["lua_gc()"]
        
        D["Memory Allocation"] --> D1["skynet_lalloc()"]
        D1 --> D2["raw_realloc/raw_free"]
    end
```

Lua garbage collection works automatically, but you can control it using `collectgarbage()` from Lua:
- `collectgarbage("collect")` - Force a complete garbage collection
- `collectgarbage("count")` - Return memory used by Lua in Kbytes
- `collectgarbage("step", size)` - Perform an incremental collection step

Sources: [3rd/lua/lgc.c](), [skynet-src/malloc_hook.c:334-342]()

### String Management

Lua strings in Skynet are managed to reduce memory usage through interning and sharing. There are two types of strings:

1. Short strings - Interned for deduplication
2. Long strings - Managed separately for efficiency

```mermaid
graph TD
    subgraph "String Management"
        A["String Creation"] --> A1["luaS_new()"]
        A --> A2["luaS_newlstr()"]
        
        B["String Table"] --> B1["stringtable strt"]
        B1 --> B2["hash array"]
        B1 --> B3["size"]
        B1 --> B4["nuse"]
        
        C["String Sharing"] --> C1["luaS_share()"]
        C --> C2["isshared()"]
    end
```

String sharing is particularly important in Skynet to reduce memory duplication across services. When a string is shared using `luaS_share()`, it's marked as shared and given a unique ID.

Sources: [3rd/lua/lstring.c](), [3rd/lua/lstring.h]()

## Memory Management Best Practices

To use Skynet's memory management system effectively:

1. **Use sharetable for shared data**
   - Load common data once and share it across services
   - Use `sharetable.update()` when data changes

2. **Monitor memory usage**
   - Use `memory.info()` to identify services using excessive memory
   - Check for memory leaks using `memory.dump()` before/after operations

3. **Control garbage collection**
   - Don't micromanage GC unless you have specific performance needs
   - For latency-sensitive services, consider scheduling GC during idle periods

4. **Use appropriate data structures**
   - Lua tables with sequential integer keys are more memory efficient
   - Avoid excessive table nesting which increases GC overhead

5. **Be aware of closure creation**
   - Creating many closures increases both memory usage and GC pressure
   - Consider using upvalues over creating new closures when appropriate

Sources: [skynet-src/malloc_hook.c](), [lualib/skynet/sharetable.lua](), [3rd/lua/lgc.c]()

## Memory Management API

### C API

| Function | Description |
|----------|-------------|
| `malloc_used_memory()` | Returns total memory used |
| `malloc_memory_block()` | Returns number of memory blocks allocated |
| `dump_c_mem()` | Dumps memory usage by service to console |
| `memory_info_dump()` | Dumps jemalloc information |
| `malloc_current_memory()` | Returns memory used by current service |

### Lua API

| Function | Description |
|----------|-------------|
| `memory.total()` | Returns total memory used |
| `memory.block()` | Returns number of memory blocks allocated |
| `memory.info()` | Returns table of memory usage by service handle |
| `memory.dump()` | Dumps memory usage by service to console |
| `memory.dumpinfo([options])` | Dumps jemalloc information |
| `memory.current()` | Returns memory used by current service |
| `sharetable.loadtable(name, table)` | Shares a table with specified name |
| `sharetable.query(name)` | Retrieves a shared table by name |
| `sharetable.update(name)` | Updates references to a shared table |

Sources: [skynet-src/malloc_hook.h](), [lualib-src/lua-memory.c](), [lualib/skynet/sharetable.lua]()

## Implementation Details

### Memory Tracking Implementation

Memory tracking is implemented by storing a prefix with each allocation that includes the service handle and allocation size. When allocating/freeing memory, these metrics are updated in a global tracking array:

```c
// Memory tracking structure
struct mem_cookie {
	size_t size;
	uint32_t handle;
	uint32_t cookie_size;
}

// Update tracking metrics on allocation
static void update_xmalloc_stat_alloc(uint32_t handle, size_t size) {
	ATOM_FADD(&_used_memory, size);  // Add to total memory count
	ATOM_FINC(&_memory_block);  // Increment block count
	ATOM_SIZET * allocated = get_allocated_field(handle);
	if(allocated) {
		ATOM_FADD(allocated, size);  // Add to service's allocation total
	}
}
```

Sources: [skynet-src/malloc_hook.c:18-33](), [skynet-src/malloc_hook.c:70-88]()

### Sharetable Implementation

The sharetable system uses a separate service to manage shared tables. When a table is shared, it's marked as shared and all its sub-tables are recursively marked as well. The core of the implementation includes:

1. A dedicated service for managing shared tables (`sharetable_service`)
2. Matrix storage for shared tables
3. Reference counting to track usage
4. Service for table cloning and updating

Sources: [lualib/skynet/sharetable.lua:7-183](), [lualib-src/lua-sharetable.c:11-57]()

## Conclusion

Skynet's memory management system provides comprehensive tools for efficient memory usage and tracking. By leveraging the sharetable system for shared data, monitoring memory usage through the memory API, and understanding how Lua's garbage collection integrates with Skynet, developers can create efficient and scalable Skynet applications.

The combination of custom memory allocation, detailed tracking, and optimized sharing mechanisms makes Skynet particularly well-suited for large-scale applications with many services that need to share data efficiently.

---

# Page: Memory Allocation

# Memory Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lualib-src/lua-memory.c
- service/cmemory.lua
- skynet-src/malloc_hook.c
- skynet-src/malloc_hook.h
- skynet-src/skynet.h
- skynet-src/skynet_malloc.h

</details>



This page documents Skynet's memory allocation system, which provides service-specific memory tracking, custom allocation functions, and debugging capabilities. For information about shared tables and efficient data sharing between services, see [Shared Tables](#6.2). For garbage collection details, see [Garbage Collection](#6.3).

## Overview

Skynet implements a custom memory allocation system that wraps standard C memory functions (or optionally jemalloc) to provide enhanced functionality:

1. **Service-specific memory tracking** - Memory usage is tracked per service
2. **Memory statistics** - Total memory usage and allocation blocks are monitored
3. **Memory debugging** - Tools for memory leak detection and usage analysis
4. **Custom allocation functions** - Specialized functions for Skynet's needs

Sources: [skynet-src/malloc_hook.c:1-378](), [skynet-src/malloc_hook.h:1-20]()

## Core Architecture

### Memory Allocation System Architecture

```mermaid
graph TD
    A["Application Code"] --> B["skynet_malloc / skynet_free / etc."]
    B --> C["fill_prefix / clean_prefix"]
    C --> D{"NOUSE_JEMALLOC?"}
    D -- "No" --> E["jemalloc"]
    D -- "Yes" --> F["Standard Library malloc/free"]
    G["Memory Statistics"] <--> C
    
    subgraph "Memory Tracking"
        G --> H["_used_memory (Total)"]
        G --> I["_memory_block (Count)"]
        G --> J["per-service tracking (mem_stats)"]
    end
```

Sources: [skynet-src/malloc_hook.c:18-19](), [skynet-src/malloc_hook.c:38-38](), [skynet-src/malloc_hook.c:190-214]()

### Memory Block Structure

```mermaid
graph LR
    subgraph "Memory Block Structure"
        A["User Pointer"] --> B["Cookie Size (4 bytes)"]
        B --> C["mem_cookie Structure"]
        
        subgraph "mem_cookie"
            D["size: Memory Size"]
            E["handle: Service ID"]
            F["dogtag: Debug Tag (optional)"]
            G["cookie_size: Structure Size"]
        end
    end
```

Sources: [skynet-src/malloc_hook.c:21-33](), [skynet-src/malloc_hook.c:90-103]()

## Memory Allocation API

Skynet provides its own set of memory allocation functions that wrap standard C memory functions:

| Function | Description | Implementation |
|----------|-------------|----------------|
| `skynet_malloc` | Allocates memory with tracking | [malloc_hook.c:191-196]() |
| `skynet_calloc` | Allocates zeroed memory with tracking | [malloc_hook.c:216-222]() |
| `skynet_realloc` | Resizes memory with tracking | [malloc_hook.c:198-207]() |
| `skynet_free` | Frees memory with tracking | [malloc_hook.c:209-214]() |
| `skynet_memalign` | Allocates aligned memory | [malloc_hook.c:239-245]() |
| `skynet_aligned_alloc` | Allocates aligned memory (C11) | [malloc_hook.c:247-253]() |
| `skynet_posix_memalign` | POSIX-compatible aligned allocation | [malloc_hook.c:255-262]() |
| `skynet_strdup` | Duplicates a string with tracking | [malloc_hook.c:326-332]() |
| `skynet_lalloc` | Special allocator for Lua | [malloc_hook.c:334-342]() |

Sources: [skynet-src/skynet_malloc.h:6-22](), [skynet-src/malloc_hook.c:190-262](), [skynet-src/malloc_hook.c:326-342]()

### Memory Allocation Process

When memory is allocated using one of the Skynet allocation functions, the system:

1. Allocates memory with extra space for metadata (the prefix/cookie)
2. Fills the prefix with tracking information (size, service handle)
3. Updates memory statistics (total and per-service)
4. Returns a pointer to the usable memory (after the prefix)

When memory is freed:

1. Retrieves the prefix information
2. Updates memory statistics
3. Checks for memory errors (if MEMORY_CHECK is enabled)
4. Frees the actual memory block (including prefix)

Sources: [skynet-src/malloc_hook.c:90-127](), [skynet-src/malloc_hook.c:190-214]()

### Memory Allocation Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant SM as "skynet_malloc"
    participant Prefix as "fill_prefix"
    participant JM as "je_malloc/standard malloc"
    participant Stats as "Memory Statistics"
    
    App->>SM: Request memory (size)
    SM->>JM: Allocate memory (size + PREFIX_SIZE)
    JM-->>SM: Return raw memory pointer
    SM->>Prefix: Fill prefix data
    Prefix->>Stats: Update memory statistics
    Prefix-->>SM: Return user pointer
    SM-->>App: Return user pointer
    
    Note over App,Stats: Later when freeing memory
    
    App->>+Prefix: skynet_free(pointer)
    Prefix->>Stats: Update statistics
    Prefix->>JM: Free raw memory
    Prefix-->>-App: Memory freed
```

Sources: [skynet-src/malloc_hook.c:90-103](), [skynet-src/malloc_hook.c:112-127](), [skynet-src/malloc_hook.c:191-196](), [skynet-src/malloc_hook.c:209-214]()

## Memory Tracking

### Per-Service Memory Tracking

Skynet tracks memory usage per service using the service's unique handle:

```mermaid
graph TD
    A["mem_stats Array (SLOT_SIZE slots)"] --> B["slot 0"]
    A --> C["slot 1"]
    A --> D["..."]
    A --> E["slot n"]
    
    subgraph "mem_data Structure"
        F["handle: Service ID"]
        G["allocated: Memory Amount"]
    end
    
    B --> F
    B --> G
```

When memory is allocated or freed, the system:

1. Determines the appropriate slot based on the service handle
2. Updates the allocated memory count for that service
3. Also updates global memory statistics

Sources: [skynet-src/malloc_hook.c:21-24](), [skynet-src/malloc_hook.c:38-38](), [skynet-src/malloc_hook.c:49-68](), [skynet-src/malloc_hook.c:70-88]()

## Memory Statistics

### Available Memory Statistics

Skynet provides several functions to query memory usage:

| Function | Description | Implementation |
|----------|-------------|----------------|
| `malloc_used_memory` | Total memory used by all services | [malloc_hook.c:301-304]() |
| `malloc_memory_block` | Total number of memory blocks allocated | [malloc_hook.c:306-309]() |
| `malloc_current_memory` | Memory used by current service | [malloc_hook.c:358-369]() |
| `dump_c_mem` | Dumps memory usage of all services | [malloc_hook.c:311-324]() |
| `memory_info_dump` | Dumps detailed memory information (jemalloc) | [malloc_hook.c:136-139]() |

Sources: [skynet-src/malloc_hook.h:8-17](), [skynet-src/malloc_hook.c:301-369]()

### Lua Interface to Memory Statistics

Skynet provides a Lua interface to access memory statistics through the `skynet.memory` module:

| Lua Function | Description | C Implementation |
|--------------|-------------|------------------|
| `memory.total()` | Get total memory usage | `ltotal` [lua-memory.c:8-14]() |
| `memory.block()` | Get total block count | `lblock` [lua-memory.c:16-22]() |
| `memory.dumpinfo()` | Dump memory information | `ldumpinfo` [lua-memory.c:24-33]() |
| `memory.info()` | Get per-service memory info | `dump_mem_lua` [malloc_hook.c:344-356]() |
| `memory.current()` | Get current service memory | `lcurrent` [lua-memory.c:69-73]() |
| `memory.dump()` | Dump all services memory | `ldump` [lua-memory.c:62-67]() |

Example usage:

```lua
local memory = require "skynet.memory"
print("Total memory:", memory.total())
print("Total blocks:", memory.block())
print("Current service memory:", memory.current())
```

Sources: [lualib-src/lua-memory.c:1-116](), [service/cmemory.lua:1-14]()

## JeMalloc Integration

When compiled with JeMalloc support (the default), Skynet leverages JeMalloc's advanced memory management capabilities:

### JeMalloc Features Available

- Memory statistics through `mallctl` interfaces
- Memory profiling capabilities
- Fine-grained allocation control

### JeMalloc Statistics

The Lua interface provides access to JeMalloc statistics:

```lua
local memory = require "skynet.memory"
local stats = memory.jestat()
print("Allocated memory:", stats["stats.allocated"])
print("Resident memory:", stats["stats.resident"])
```

Available JeMalloc statistics include:
- `stats.allocated` - Currently allocated memory
- `stats.resident` - Resident memory size
- `stats.retained` - Retained memory size
- `stats.mapped` - Memory mapped by allocator
- `stats.active` - Active memory

Sources: [lualib-src/lua-memory.c:34-53](), [lualib-src/lua-memory.c:95-115]()

## Memory Debugging

### Memory Debugging Features

Skynet provides several tools for debugging memory issues:

1. **Memory Usage Tracking** - Track per-service memory usage
2. **Memory Dumps** - Dump memory usage information for analysis
3. **Double-Free Detection** - When `MEMORY_CHECK` is defined, detects double-free errors
4. **Out-of-Memory Handling** - Aborts with an error message when memory allocation fails

### Detecting Memory Leaks

To detect memory leaks:

1. Use `memory.dump()` to see all service memory allocations
2. Track service memory usage over time with `memory.info()`
3. Look for services whose memory continuously grows

When `MEMORY_CHECK` is enabled (uncomment line 13 in [malloc_hook.c:13]()), the system will:
- Add a "dogtag" to memory blocks to detect invalid memory operations
- Detect and report double-free errors
- Validate memory blocks at deallocation time

Sources: [skynet-src/malloc_hook.c:12-16](), [skynet-src/malloc_hook.c:97-123](), [skynet-src/malloc_hook.c:129-134](), [skynet-src/malloc_hook.c:311-324]()

## Relationship to Other Skynet Systems

```mermaid
graph TD
    A["Memory Allocation System"] --> B["Service Management"]
    A --> C["Lua Integration"]
    A --> D["Socket System"]
    
    B --> E["Service Context"]
    B --> F["Service Creation/Destruction"]
    
    C --> G["Lua Memory Functions"]
    C --> H["Lua GC Integration"]
    
    A --> I["skynet_malloc / skynet_free"]
    I --> J["Memory Statistics"]
    J --> K["Debug Functions"]
```

Sources: [skynet-src/skynet.h:1-44](), [skynet-src/malloc_hook.c:1-378](), [lualib-src/lua-memory.c:1-116]()

---

# Page: Shared Tables

# Shared Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rd/lua/lstring.c
- 3rd/lua/lstring.h
- lualib-src/lua-sharetable.c
- lualib/skynet/sharetable.lua
- test/testsharetable.lua

</details>



## Purpose and Scope

Shared Tables is a memory optimization system in Skynet that allows efficient sharing of Lua tables between multiple services. Rather than each service maintaining its own copy of large data structures, Shared Tables provides a mechanism to create a single, read-only copy that can be referenced by multiple services, significantly reducing memory usage in applications with common reference data.

For information about general memory allocation in Skynet, see [Memory Allocation](#6.1). For information about garbage collection optimization, see [Garbage Collection](#6.3).

## Overview

```mermaid
graph TD
    A["Client Service"] -->|"1. sharetable.query()"|B["Sharetable Service"]
    C["Client Service"] -->|"1. sharetable.query()"|B
    D["Client Service"] -->|"1. sharetable.query()"|B
    
    B -->|"2. return shared table reference"|A
    B -->|"2. return shared table reference"|C
    B -->|"2. return shared table reference"|D
    
    E["Data Provider"] -->|"0. sharetable.loadtable()"|B
    
    F["Memory"] -->|"stores single instance"|B
```

Sources: [lualib/skynet/sharetable.lua:1-497](), [lualib-src/lua-sharetable.c:1-264]()

## Key Features

- **Memory Efficiency**: Single instance of table data shared among multiple services
- **Hot Updates**: Services can update to new versions of shared tables at runtime
- **Read-Only Design**: Shared tables are effectively immutable to prevent consistency issues
- **Deep Sharing**: All nested tables are automatically shared as well
- **Reference Tracking**: The system tracks which services use which tables for memory management

## Core Components

```mermaid
graph TB
    A["sharetable.lua API"] -->|"provides interface"| B["sharetable service"]
    A -->|"requires"| C["sharetable.core"]
    
    B -->|"manages"| D["Table Matrix"]
    B -->|"tracks"| E["Client References"]
    
    C -->|"C implementation of"| F["mark_shared()"]
    C -->|"C implementation of"| G["clone_table()"]
    
    H["Client Service"] -->|"uses"| A
```

Sources: [lualib/skynet/sharetable.lua:1-19](), [lualib-src/lua-sharetable.c:1-30]()

## Architecture

The shared table system consists of three main components:

1. **Client API** (`skynet.sharetable`): Interface for loading, querying, and updating shared tables
2. **Service** (`sharetable_service`): Central service managing table instances and client references
3. **Core Implementation** (`skynet.sharetable.core`): C module that implements table sharing mechanisms

### Sharetable Service 

The service maintains several internal data structures:

```lua
local matrix = {}   -- maps memory pointers to reference information
local files = {}    -- maps filenames to matrix objects
local clients = {}  -- maps client addresses to list of matrices they reference
```

Sources: [lualib/skynet/sharetable.lua:11-15]()

### Memory Management

Shared tables are stored in separate Lua states to prevent garbage collection. When a table is no longer needed by any service, its resources are properly released.

```mermaid
graph LR
    subgraph "Service Operations"
        A["Load Table"] -->|"creates"| B["Matrix Object"]
        C["Query Table"] -->|"references"| B
        D["Update Table"] -->|"replaces references"| B
    end
    
    subgraph "Internal Management"
        B -->|"stored in"| E["Dedicated Lua State"]
        B -->|"tracked by"| F["Reference Counter"]
        G["Client Disconnect"] -->|"decrements"| F
        F -->|"when zero"| H["Cleanup"]
    end
```

Sources: [lualib/skynet/sharetable.lua:16-27](), [lualib-src/lua-sharetable.c:113-169]()

## API Reference

### Loading Tables

| Function | Description | Parameters |
|----------|-------------|------------|
| `sharetable.loadfile` | Loads a table from a Lua file | `filename`, `...` (args passed to file) |
| `sharetable.loadstring` | Loads a table from a Lua string | `filename`, `source`, `...` (args) |
| `sharetable.loadtable` | Loads a directly provided Lua table | `filename`, `table` |

These functions store the table under the given filename identifier for later querying.

Sources: [lualib/skynet/sharetable.lua:206-217]()

### Querying Tables

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `sharetable.query` | Gets a reference to a shared table | `filename` | Table or nil |
| `sharetable.queryall` | Gets references to multiple shared tables | `filenames` (optional) | Map of filename to table |

If `filenames` is omitted in `queryall`, all available tables are returned.

Sources: [lualib/skynet/sharetable.lua:219-249]()

### Updating Tables

| Function | Description | Parameters |
|----------|-------------|------------|
| `sharetable.update` | Updates references to shared tables | `...` (filenames) |

This function is particularly powerful as it:
1. Fetches new versions of the tables
2. Creates a mapping between old and new tables
3. Walks through the service's entire Lua state, replacing references to old tables with references to new tables

Sources: [lualib/skynet/sharetable.lua:476-495]()

## Implementation Details

### Table Sharing Mechanism

At the core of the shared table system is the `mark_shared` function that recursively marks a table and all its contents as shared:

```mermaid
graph TD
    A["mark_shared()"] -->|"marks"| B["Table"]
    A -->|"checks"| C["Table Values"]
    C -->|"if table"| A
    C -->|"if string"| D["lua_sharestring()"]
    C -->|"if function"| E["lua_sharefunction()"]
    C -->|"if primitive"| F["No Action Needed"]
```

Sources: [lualib-src/lua-sharetable.c:11-57]()

The implementation leverages modifications to the Lua VM that add a "shared" flag to table objects, string objects, and function objects. Shared objects have special handling in the Lua garbage collector.

Sources: [3rd/lua/lstring.c:58-64]()

### Matrix Implementation

Tables are stored in separate Lua states called "matrices" to prevent garbage collection:

```mermaid
graph TD
    A["matrix_from_file()"] -->|"creates"| B["New Lua State"]
    B -->|"loads data from"| C["File/String/Table"]
    B -->|"marks tables as shared"| D["mark_shared()"]
    A -->|"wraps in"| E["BOXMATRIXSTATE userdata"]
    E -->|"provides"| F["getptr(), size(), close()"]
```

Sources: [lualib-src/lua-sharetable.c:113-241]()

### Update Process

The update process is sophisticated and walks through the entire Lua state, including:
- Local variables
- Upvalues in functions
- Registry values
- Metatable references

```mermaid
graph TD
    A["sharetable.update()"] -->|"creates"| B["replace_map"]
    B -->|"passed to"| C["resolve_replace()"]
    C -->|"calls matchers"| D["match_table()"]
    C -->|"calls matchers"| E["match_function()"]
    C -->|"calls matchers"| F["match_userdata()"]
    C -->|"calls matchers"| G["match_thread()"]
    C -->|"finally processes"| H["Lua Registry"]
```

Sources: [lualib/skynet/sharetable.lua:251-495]()

## Usage Example

Here's a typical usage flow:

1. **Load a shared table**:
```lua
-- In data provider service
sharetable.loadtable("game_config", { 
    items = {...},
    npcs = {...},
    levels = {...} 
})
```

2. **Query the table in client services**:
```lua
-- In client services
local config = sharetable.query("game_config")
-- Use the table (read-only)
local item = config.items[item_id]
```

3. **Update when data changes**:
```lua
-- In data provider
sharetable.loadtable("game_config", new_config)

-- In clients
sharetable.update("game_config")
-- All references to old configs are now updated to new configs
```

Sources: [test/testsharetable.lua:1-38]()

## Implementation Notes

1. **Read-Only Nature**: Shared tables should be treated as read-only. While the Lua VM doesn't enforce this, modifying shared tables can lead to inconsistent data across services.

2. **Garbage Collection**: The system uses a reference counting approach to manage memory. When a service disconnects or explicitly closes its connections, references are decremented.

3. **Performance**: Looking up data in shared tables has effectively the same performance as regular Lua tables, though the initial creation and loading incurs some overhead.

4. **Memory Effect**: The shared table mechanism in Skynet works by storing a single copy of the table data in a separate Lua state, and then providing references to this data to services that need it. This approach significantly reduces memory usage compared to each service having its own copy.

Sources: [lualib/skynet/sharetable.lua:16-140](), [lualib-src/lua-sharetable.c:113-150]()

## Related Systems

- **Memory Allocation**: The shared tables system complements Skynet's custom memory allocation system to minimize memory usage.
- **Message Passing**: While message passing is the primary communication mechanism in Skynet, shared tables provide an efficient way to share static or rarely changing data without message overhead.
- **Cluster System**: The shared tables mechanism is limited to a single node. For multi-node setups, data must be kept in sync using the cluster APIs.

---

# Page: Garbage Collection

# Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rd/lua/lapi.c
- 3rd/lua/lfunc.c
- 3rd/lua/lgc.c
- 3rd/lua/lobject.h

</details>



## Purpose and Scope

This document details the garbage collection system used in Skynet. It focuses on how Lua's integrated garbage collector is utilized, controlled, and optimized within the Skynet framework to manage memory efficiently. The garbage collector is responsible for reclaiming memory occupied by objects that are no longer in use, helping prevent memory leaks while maintaining performance.

For information about custom memory allocation in Skynet, see [Memory Allocation](#6.1). For information about Skynet's shared table mechanism, see [Shared Tables](#6.2).

## Lua Garbage Collection Overview

Skynet leverages Lua's built-in garbage collector, which employs a mark-and-sweep algorithm with various optimizations. The garbage collector operates in different phases and can run in either incremental or generational mode.

### Garbage Collection Phases

```mermaid
graph TD
    A["Pause"] --> B["Mark Root Set"]
    B --> C["Propagate Marks"]
    C --> D["Atomic Phase"]
    D --> E["Sweep Phase"]
    E --> F["Finalize Phase"]
    F --> A

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```

**GC Phases in Lua:**

1. **Pause** - Initial state before collection begins
2. **Mark Root Set** - Mark all objects directly accessible from the root set (global state, registry, etc.)
3. **Propagate Marks** - Follow references and mark all reachable objects
4. **Atomic Phase** - Complete marking process that can't be interrupted
5. **Sweep Phase** - Free memory for unreachable objects
6. **Finalize Phase** - Call finalizers for objects being collected

Sources: [3rd/lua/lgc.c:395-409](), [3rd/lua/lgc.c:715-859]()

### Object Colors in Garbage Collection

```mermaid
graph LR
    A["White Object"] -->|"Mark"| B["Gray Object"]
    B -->|"Process References"| C["Black Object"]
    C -->|"New Cycle"| A
    A -->|"Sweep"| D["Free Memory"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

- **White objects** - Candidates for collection (not yet visited or unreachable)
- **Gray objects** - Reachable but with unprocessed references to other objects
- **Black objects** - Reachable with all references processed

Sources: [3rd/lua/lgc.c:63-86](), [3rd/lua/lgc.c:94-99]()

## Garbage Collection Modes

Skynet's use of Lua allows for two garbage collection modes, each with different characteristics and performance profiles.

### Incremental Mode

In incremental mode, garbage collection is divided into small steps that are interleaved with the program's execution. This reduces latency by avoiding long pauses but may have higher overhead.

```mermaid
sequenceDiagram
    participant P as "Program Execution"
    participant G as "GC Steps"
    
    P->>P: Execute Code
    P->>G: Small GC Step
    P->>P: Execute More Code
    P->>G: Small GC Step
    P->>P: Continue Execution
    Note over P,G: Reduces pauses but has overhead
```

Sources: [3rd/lua/lgc.c:1350-1360](), [3rd/lua/lapi.c:1214-1227]()

### Generational Mode

Generational mode is based on the hypothesis that most objects die young. It divides objects into generations (young and old) and focuses collection efforts on younger objects.

```mermaid
graph TD
    A["New Objects"] -->|"Survive Collection"| B["Survival Generation"]
    B -->|"Survive Collection"| C["Old Generation"]
    C -->|"Full Collection"| A
    A -->|"Die Young"| D["Collected Early"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

Generational collection involves:
- Frequent minor collections of young objects
- Less frequent major collections of all objects
- Age tracking for objects

Sources: [3rd/lua/lgc.c:1080-1105](), [3rd/lua/lgc.c:1257-1289]()

## Controlling Garbage Collection

### API Functions

Skynet exposes Lua's garbage collection control API through the `lua_gc` function, which allows you to control garbage collection behavior:

```mermaid
graph TD
    A["lua_gc"] --> B["LUA_GCSTOP"]
    A --> C["LUA_GCRESTART"]
    A --> D["LUA_GCCOLLECT"]
    A --> E["LUA_GCSTEP"]
    A --> F["LUA_GCSETPAUSE"]
    A --> G["LUA_GCSETSTEPMUL"]
    A --> H["LUA_GCISRUNNING"]
    A --> I["LUA_GCGEN"]
    A --> J["LUA_GCINC"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
```

Some important GC operations:
- `LUA_GCSTOP` - Stops the garbage collector
- `LUA_GCRESTART` - Restarts the garbage collector
- `LUA_GCCOLLECT` - Performs a full garbage collection cycle
- `LUA_GCSTEP` - Performs an incremental step of garbage collection
- `LUA_GCGEN` - Changes to generational mode with specified parameters
- `LUA_GCINC` - Changes to incremental mode with specified parameters

Sources: [3rd/lua/lapi.c:1179-1275]()

### Configuration Parameters

Several parameters control GC behavior:

| Parameter | Purpose | Effect |
|-----------|---------|--------|
| `pause` | Controls how long to wait before starting a new cycle | Higher values mean less frequent but potentially longer collections |
| `stepmul` | Controls how much GC work to do per allocation | Higher values mean more GC work per step |
| `genminormul` | Controls how often minor collections occur in generational mode | Affects frequency of young generation collection |
| `genmajormul` | Controls how often major collections occur in generational mode | Affects frequency of full collection |

Sources: [3rd/lua/lgc.c:1061-1072](), [3rd/lua/lgc.c:1324-1326]()

## Garbage Collection Barriers

Memory barriers are critical for safe concurrent garbage collection. They ensure that objects remain correctly marked when references change.

### Write Barriers

When a black object references a white object, a barrier is triggered to maintain GC invariants:

```mermaid
graph LR
    A["Black Object"] -->|"Reference"| B["White Object"]
    B -->|"Without Barrier"| C["Incorrectly Collected"]
    B -->|"With Barrier"| D["Marked Gray/Black"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

Skynet uses two types of barriers:
1. **Forward barrier** (`luaC_barrier_`) - Marks the white object when a black object references it
2. **Backward barrier** (`luaC_barrierback_`) - Marks the black object gray when it references a white object

Sources: [3rd/lua/lgc.c:208-240]()

## Special Considerations for Skynet

Skynet's service-oriented architecture introduces specific considerations for garbage collection:

```mermaid
graph TD
    A["Skynet Service"] --> B["Lua State"]
    B --> C["GC Objects"]
    C --> D["Service-specific Memory"]
    C --> E["Shared Objects"]
    
    E -.->|"Reference"| F["Other Services"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```

### Shared Objects

Skynet has a special handling for shared objects (like shared tables and strings) which are not collected normally:

```c
static GCObject **sweeplist (lua_State *L, GCObject **p, int countin,
                             int *countout) {
  /* ... */
  for (i = 0; *p != NULL && i < countin; i++) {
    GCObject *curr = *p;
    int marked = curr->marked;
    if (isshared(curr))  // Skip shared objects
      p = &curr->next;
    else if (isdeadm(ow, marked)) {  /* is 'curr' dead? */
      *p = curr->next;  /* remove 'curr' from list */
      freeobj(L, curr);  /* erase 'curr' */
    }
    /* ... */
  }
  /* ... */
}
```

Sources: [3rd/lua/lgc.c:825-846]()

### Finalization

Skynet handles object finalization through metamethods. When an object with a `__gc` metamethod is about to be collected, its finalizer is called:

```mermaid
graph TD
    A["GC Identifies Dead Object"] --> B["Object Has __gc Metamethod?"]
    B -->|"Yes"| C["Move to tobefnz List"]
    C --> D["Call Finalizer"]
    D --> E["Mark as Finalized"]
    E --> F["Return to Normal GC Process"]
    B -->|"No"| F
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```

Sources: [3rd/lua/lgc.c:888-946](), [3rd/lua/lgc.c:1021-1043]()

## Performance Optimization Tips

For optimal garbage collection performance in Skynet:

1. **Choose the appropriate mode**:
   - Incremental mode for consistent low latency
   - Generational mode for better throughput and memory usage

2. **Tune collection parameters**:
   - Increase `pause` for less frequent collections
   - Adjust `stepmul` for workload-appropriate GC pacing

3. **Manage object lifecycles**:
   - Limit creation of temporary objects in hot paths
   - Use tables with pre-allocated capacity when possible

4. **Use shared objects cautiously**:
   - Shared objects aren't collected normally
   - Use `luaC_fix` for permanent objects

Sources: [3rd/lua/lgc.c:1324-1343](), [3rd/lua/lgc.c:243-251]()

## Integration with Skynet's Memory System

Skynet monitors and controls memory usage through two primary mechanisms:

1. **Memory Allocation Tracking**:
   - Custom allocator tracks memory usage
   - GC triggered based on allocation thresholds

2. **Service Isolation**:
   - Each service has its own Lua state 
   - Independent GC cycles per service
   - Shared objects managed specially

This design allows Skynet to scale effectively while maintaining control over memory usage across numerous concurrent services.

Sources: [3rd/lua/lgc.c:1061-1072]()

---

# Page: Debug and Development Tools

# Debug and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/clustername.lua
- lualib/skynet/debug.lua
- lualib/skynet/inject.lua
- service/dbg.lua
- service/debug_console.lua
- service/launcher.lua
- service/service_mgr.lua

</details>



## Purpose and Scope

This document details the debugging and development tools available in the Skynet framework. These tools allow developers to monitor, inspect, and modify a running Skynet instance for debugging, performance analysis, and runtime manipulation. The primary focus is on the debug console service, debug protocol, and related utilities that enable runtime inspection and modification of Skynet services.

For information about memory management in Skynet, see [Memory Management](#6).

## Debug Console Service

The debug console is the primary interface for interacting with a running Skynet instance. It provides a command-line interface accessible via a TCP socket, allowing developers to monitor and control services, check system status, and perform debugging operations.

### Architecture and Initialization

The debug console is implemented as a standard Skynet service that listens on a specified IP address and port. By default, it binds to 127.0.0.1 with a configurable port.

```mermaid
graph TD
    subgraph "Debug Console Architecture"
        A["Debug Console Service"] --> B["Socket Listener"]
        B --> C["Command Processor"]
        
        C --> D["Command Registry"]
        C --> E["Response Formatter"]
        
        F["Client Connection"] --> B
        
        G["Skynet Core"] <--> A
        H["Services"] <--> G
    end
```

Sources: [service/debug_console.lua:126-141]()

### Starting the Debug Console

To launch the debug console, you need to start it as a service when initializing your Skynet instance:

```
skynet.newservice("debug_console", [ip], port)
```

If only one argument is provided, it's treated as the port number, and the IP defaults to 127.0.0.1.

Sources: [service/debug_console.lua:10-14]()

### Available Commands

The debug console provides numerous commands for inspecting and controlling a Skynet instance:

| Command | Description |
|---------|-------------|
| help | Displays help message with available commands |
| list | Lists all running services |
| stat | Dumps statistics for all services |
| info | Gets information about a specific service |
| exit | Terminates a Lua service |
| kill | Kills a service |
| mem | Shows memory usage status |
| gc | Forces garbage collection on all Lua services |
| start | Launches a new Lua service |
| snax | Launches a new SNAX service |
| clearcache | Clears Lua code cache |
| service | Lists unique services |
| task | Shows service task details |
| inject | Injects Lua code into a running service |
| debug | Debugs a Lua service interactively |
| cmem | Shows C memory allocation information |
| jmem | Shows jemalloc memory statistics |
| netstat | Shows network statistics |
| profactive | Activates/deactivates heap profiling |
| dumpheap | Dumps heap profiling information |

Sources: [service/debug_console.lua:143-177]()

### Command Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Console as "Debug Console"
    participant CommandRegistry as "Command Registry"
    participant Target as "Target Service"
    
    Client->>Console: Send Command
    Console->>CommandRegistry: Look up command
    alt Command exists
        Console->>Target: Execute command
        Target->>Console: Return result
        Console->>Client: Format and return response
    else Command not found
        Console->>Client: "Invalid command"
    end
```

Sources: [service/debug_console.lua:59-90]()

## Debug Protocol

The debug protocol is a core mechanism in Skynet that allows services to receive and handle debug-related messages. It's implemented by registering a special "debug" protocol handler that processes debug commands.

### Debug Protocol Registration

```mermaid
graph TD
    subgraph "Debug Protocol System"
        A["skynet.debug.init()"] --> B["Register Debug Protocol"]
        B --> C["Protocol Dispatch Function"]
        
        C --> D["Built-in Debug Commands"]
        C --> E["External Debug Commands"]
        
        F["Service"] --> G["Handle Debug Messages"]
        G --> C
        
        H["debug.reg_debugcmd()"] --> E
    end
```

Sources: [lualib/skynet/debug.lua:133-140]()

### Built-in Debug Commands

The debug protocol supports the following built-in commands:

| Command | Description |
|---------|-------------|
| MEM | Returns memory usage information |
| GC | Forces garbage collection |
| STAT | Returns service statistics |
| KILLTASK | Kills a specific thread |
| TASK | Returns task information |
| UNIQTASK | Returns unique task information |
| INFO | Returns custom service information |
| EXIT | Exits the service |
| RUN | Runs code in the service context |
| TRACELOG | Enables/disables trace logging |

Sources: [lualib/skynet/debug.lua:16-121]()

### Custom Debug Commands

You can extend the debug protocol with custom commands using the `reg_debugcmd` function:

```lua
local debug = require "skynet.debug"
debug.reg_debugcmd("MYCMD", function(...)
    -- Command implementation
    return result
end)
```

Sources: [lualib/skynet/debug.lua:142-144]()

## Code Injection

The code injection mechanism allows you to dynamically evaluate Lua code in the context of a running service. This is particularly useful for debugging and inspecting service state.

### Injection Process

```mermaid
graph TD
    subgraph "Code Injection Process"
        A["RUN Command"] --> B["Load Source Code"]
        B --> C["Create Modified Environment"]
        C --> D["Expose Service Upvalues"]
        D --> E["Execute in Service Context"]
        E --> F["Return Output"]
    end
```

Sources: [lualib/skynet/inject.lua:21-66]()

### Usage Example

Using the debug console, you can inject code with the `inject` command:

```
inject address script.lua [args...]
```

Or programmatically:

```lua
skynet.call(address, "debug", "RUN", source_code, filename, ...)
```

The injected code has access to:
- The service's global environment
- A specialized `print` function that captures output
- Internal service upvalues through the `_U` table

Sources: [service/debug_console.lua:270-282]()

## Performance Monitoring

Skynet provides several tools for monitoring performance and resource usage.

### Memory Monitoring

The debug console offers commands for checking memory usage:

- `mem` - Shows Lua memory usage for all services
- `cmem` - Shows C memory allocation information
- `jmem` - Shows jemalloc memory statistics
- `gc` - Forces garbage collection and shows memory usage

Sources: [service/debug_console.lua:254-256](), [service/debug_console.lua:363-382]()

### Service Statistics

The `stat` command provides detailed statistics for all services:

- Task information
- Message queue length
- CPU usage
- Message counts

Sources: [service/debug_console.lua:250-252](), [lualib/skynet/debug.lua:38-45]()

### Network Statistics

The `netstat` command displays statistics for all active socket connections:

- Connection addresses
- Bytes read/written
- Buffer sizes
- Connection times

Sources: [service/debug_console.lua:459-465]()

## Service Management

Skynet provides various commands for managing services during development and debugging.

### Service Lifecycle Management

```mermaid
graph TD
    subgraph "Service Lifecycle Management"
        A["start/snax/log"] --> B["Create New Service"]
        C["list/service"] --> D["List Services"]
        E["info"] --> F["Get Service Info"]
        G["exit/kill"] --> H["Terminate Service"]
        I["task"] --> J["View Service Tasks"]
    end
```

Sources: [service/debug_console.lua:184-222](), [service/debug_console.lua:259-268]()

### Service Information

The `info` command allows you to retrieve detailed information about a specific service. The actual information returned depends on the service implementation.

Sources: [service/debug_console.lua:302-304]()

### Task Management

The `task` and `uniqtask` commands show information about coroutines running in a service, which is useful for identifying blocked or hanging services.

Sources: [service/debug_console.lua:290-300]()

## Advanced Debugging Features

### Interactive Debugging

The `debug` command launches an interactive debugging session with a service:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Console as "Debug Console"
    participant DebugAgent as "Debug Agent"
    participant Target as "Target Service"
    
    Client->>Console: debug <address>
    Console->>DebugAgent: Create new debug_agent
    DebugAgent->>Target: Attach to target
    DebugAgent->>Console: Ready
    
    loop Debug Session
        Client->>Console: Enter commands
        Console->>DebugAgent: Forward commands
        DebugAgent->>Target: Execute commands
        Target->>DebugAgent: Return results
        DebugAgent->>Console: Forward results
        Console->>Client: Display results
    end
    
    Client->>Console: "cont" or disconnect
    Console->>DebugAgent: Terminate
```

Sources: [service/debug_console.lua:306-342]()

### Tracing

The `trace` command enables or disables message tracing for a service:

```
trace <address> [protocol] [on|off]
```

When tracing is enabled, message sending and receiving is logged, which helps in understanding the message flow between services.

Sources: [service/debug_console.lua:396-406]()

### Profiling

Skynet includes heap profiling capabilities with jemalloc:

- `profactive [on|off]` - Activates or deactivates heap profiling
- `dumpheap` - Dumps the current heap profile

Sources: [service/debug_console.lua:467-480]()

## Integration with System Services

The debug tools integrate with several core system services to provide comprehensive debugging capabilities.

### Launcher Service Integration

Many debug commands are implemented by communicating with the launcher service, which manages service creation and termination.

Sources: [service/launcher.lua:17-77]()

### Service Manager Integration

The debug console can communicate with the service manager to get information about unique services.

Sources: [service/service_mgr.lua:98-130]()

## Conclusion

Skynet's debug and development tools provide a comprehensive set of capabilities for monitoring, inspecting, and controlling a running Skynet instance. From the versatile debug console to the powerful code injection mechanism, these tools enable developers to effectively debug and optimize their Skynet applications.

For more information about memory management, which is closely related to some debugging commands, see [Memory Management](#6).

---

# Page: Debug Console

# Debug Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/clustername.lua
- lualib/skynet/debug.lua
- lualib/skynet/inject.lua
- service/dbg.lua
- service/debug_console.lua
- service/launcher.lua
- service/service_mgr.lua

</details>



The Debug Console is a powerful built-in service in Skynet that provides real-time debugging, monitoring, and introspection capabilities. It offers a telnet-like interface that developers can connect to for inspecting and manipulating the runtime state of a Skynet application, including service information, memory usage, and performance metrics.

## Overview

The Debug Console is implemented as a standard Skynet service that starts a socket server, accepts client connections, processes commands, and returns results. It supports both direct telnet-style connections and HTTP requests, making it versatile for different debugging scenarios.

```mermaid
graph TD
    subgraph "Debug Console System"
        A["debug_console.lua Service"] --> B["Socket Server"]
        B --> C["Command Processing"]
        C --> D["Command Handlers"]
        
        D --> D1["COMMAND Table"]
        D --> D2["COMMANDX Table"]
        
        E["Client Connection"] --> B
    end
    
    subgraph "Skynet Core Integration"
        C --> F["Launcher Service"]
        C --> G["Service Manager"]
        C --> H["Debug Protocol"]
        C --> I["Memory Management"]
    end
```

Sources: [service/debug_console.lua:1-489]()

## Architecture

The Debug Console starts by listening on a specified IP address (default: 127.0.0.1) and port, as defined when the service is initialized. It handles client connections by forking a new thread for each connection, allowing multiple debugging sessions simultaneously.

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "debug_console.lua" as DC
    participant "Other Services" as OS
    
    C->>DC: Connect to socket
    DC->>DC: Start socket
    DC->>DC: Fork console_main_loop
    
    loop For each command
        C->>DC: Send command
        alt HTTP Request
            DC->>DC: Parse HTTP request
            DC->>DC: Extract command
        else Direct Command
            DC->>DC: Process command directly
        end
        
        DC->>OS: Send debug messages if needed
        OS->>DC: Return results
        DC->>C: Return response
    end
    
    C->>DC: Disconnect
    DC->>DC: Close socket
```

Sources: [service/debug_console.lua:92-124](), [service/debug_console.lua:126-141]()

### Command Processing

The Debug Console supports two types of command handlers:

1. **Standard Commands** (`COMMAND` table): Simple commands that take parameters and return results
2. **Extended Commands** (`COMMANDX` table): More complex commands that require special handling

Commands are processed by the `docmd` function, which:
1. Splits the command line into components
2. Looks up the command handler
3. Executes the handler with the provided arguments
4. Formats and returns the results

Sources: [service/debug_console.lua:16-90](), [service/debug_console.lua:51-90]()

## Available Commands

The Debug Console provides a wide range of commands for different debugging needs:

| Command | Description |
|---------|-------------|
| `help` | Displays a list of available commands |
| `list` | Lists all active services |
| `stat` | Dumps all statistics |
| `info <address>` | Gets information about a specific service |
| `exit <address>` | Kills a Lua service |
| `kill <address>` | Kills a service |
| `mem` | Shows memory status |
| `gc` | Forces garbage collection in all Lua services |
| `start <service>` | Launches a new Lua service |
| `snax <service>` | Launches a new snax service |
| `clearcache` | Clears Lua code cache |
| `service` | Lists unique services |
| `task <address>` | Shows service task details |
| `inject <address> <script>` | Injects Lua code into a service |
| `debug <address>` | Debugs a Lua service |
| `cmem` | Shows C memory information |
| `netstat` | Shows network statistics |

Sources: [service/debug_console.lua:143-177]()

### Memory and Performance Commands

The Debug Console provides several commands for monitoring memory usage and performance:

- `mem`: Returns memory usage for all services
- `gc`: Forces garbage collection
- `cmem`: Shows C memory allocation information
- `jmem`: Shows jemalloc memory statistics
- `profactive`: Activates/deactivates heap profiling
- `dumpheap`: Dumps heap profiling information

Sources: [service/debug_console.lua:251-256](), [service/debug_console.lua:363-380](), [service/debug_console.lua:467-479]()

## Integration with Skynet Framework

The Debug Console interacts with multiple components of the Skynet framework:

```mermaid
graph TD
    subgraph "Debug Console"
        A["debug_console.lua"] --> B["Command Processing"]
    end
    
    subgraph "Core Services"
        C["launcher.lua"]
        D["service_mgr.lua"]
    end
    
    subgraph "Debug Infrastructure"
        E["skynet/debug.lua"]
        F["skynet/inject.lua"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    E --> G["Service Debug Handlers"]
    F --> H["Code Injection"]
```

Sources: [service/debug_console.lua:1-9](), [lualib/skynet/debug.lua:1-149]()

### Debug Protocol

The debug protocol, defined in `skynet/debug.lua`, enables services to handle debug commands. It registers a protocol handler that responds to debug messages. The Debug Console uses this protocol to communicate with services.

Key debug protocol commands include:
- `MEM`: Get memory usage
- `GC`: Force garbage collection
- `STAT`: Get service statistics
- `TASK`: Get task information
- `INFO`: Get service information
- `EXIT`: Exit the service
- `RUN`: Run injected code

Sources: [lualib/skynet/debug.lua:11-123]()

### Launcher Service Integration

The Debug Console interacts with the Launcher service (`.launcher`) to:
- List all services
- Get service statistics
- Kill services
- Get memory usage information

The Launcher maintains the list of active services and provides this information to the Debug Console.

Sources: [service/launcher.lua:17-77](), [service/debug_console.lua:234-256]()

## Usage Examples

### Connecting to the Debug Console

The Debug Console listens on a specified IP and port. By default, it uses 127.0.0.1 and a port specified when starting the service. You can connect to it using a telnet client:

```
telnet 127.0.0.1 <port>
```

### Basic Commands

Once connected, you can use commands to inspect and manipulate the Skynet runtime:

1. **List all services**:
   ```
   list
   ```

2. **Check memory usage**:
   ```
   mem
   ```

3. **Force garbage collection**:
   ```
   gc
   ```

4. **Get information about a service**:
   ```
   info <service_address>
   ```

### Advanced Usage: Code Injection

The Debug Console allows injecting Lua code into a running service using the `inject` command:

```
inject <service_address> <lua_file>
```

This feature is particularly useful for debugging complex issues by inspecting or modifying service state at runtime.

### HTTP Interface

The Debug Console also supports HTTP requests, allowing you to send commands via GET or POST:

- GET request: `http://127.0.0.1:<port>/command/param1/param2`
- POST request: Send the command as the request body

This enables integration with web-based tools and scripts.

## Conclusion

The Debug Console is an essential tool for Skynet development, providing comprehensive debugging and monitoring capabilities. By leveraging the console effectively, developers can diagnose issues, monitor performance, and inspect the internal state of a Skynet application at runtime.

For more information about other debugging tools in Skynet, see [Debug and Development Tools](#7).

---

# Page: Data Serialization

# Data Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lualib-src/lsha1.c
- lualib-src/lua-bson.c
- lualib-src/lua-crypt.c
- lualib-src/lua-mongo.c
- lualib-src/sproto/README.md
- lualib-src/sproto/lsproto.c
- lualib-src/sproto/sproto.c
- lualib-src/sproto/sproto.h
- lualib/sprotoparser.lua
- test/testbson.lua
- test/testcrypt.lua
- test/testsha.lua

</details>



This document provides an overview of the data serialization mechanisms in Skynet. Data serialization is the process of converting structured data to a format that can be stored or transmitted and later reconstructed. Skynet provides multiple serialization options to address different use cases, from efficient RPC communications to database interactions.

## Overview of Serialization Formats

Skynet incorporates several serialization formats, each designed for specific purposes:

```mermaid
graph TD
    A["Data Serialization in Skynet"] --> B["BSON"]
    A --> C["Sproto"]
    A --> D["Utility Encodings"]
    
    B --> B1["MongoDB Communication"]
    B --> B2["Document Storage"]
    
    C --> C1["RPC Messages"]
    C --> C2["Efficient Binary Protocol"]
    
    D --> D1["Base64 Encoding"]
    D --> D2["Hex Encoding"]
    D --> D3["Cryptographic Functions"]
```

Sources: [lualib-src/lua-bson.c](), [lualib-src/sproto/lsproto.c](), [lualib-src/lua-crypt.c]()

## BSON Format

BSON (Binary JSON) is a binary-encoded serialization format used primarily for MongoDB communication in Skynet. It provides efficient encoding and type preservation for document-oriented data.

### Type System

BSON supports a rich set of data types:

| BSON Type | Constant | Description |
|-----------|----------|-------------|
| BSON_REAL | 1 | Double/floating-point |
| BSON_STRING | 2 | String |
| BSON_DOCUMENT | 3 | Document/nested object |
| BSON_ARRAY | 4 | Array |
| BSON_BINARY | 5 | Binary data |
| BSON_OBJECTID | 7 | MongoDB ObjectId |
| BSON_BOOLEAN | 8 | Boolean value |
| BSON_DATE | 9 | Date timestamp |
| BSON_NULL | 10 | Null value |
| BSON_REGEX | 11 | Regular expression |
| BSON_INT32 | 16 | 32-bit integer |
| BSON_TIMESTAMP | 17 | MongoDB timestamp |
| BSON_INT64 | 18 | 64-bit integer |

Sources: [lualib-src/lua-bson.c:20-39]()

### BSON Encoding/Decoding Flow

```mermaid
sequenceDiagram
    participant App as "Lua Application"
    participant Encoder as "BSON Encoder"
    participant Decoder as "BSON Decoder"
    participant MongoDB as "MongoDB Driver"
    
    App->>Encoder: bson.encode(table)
    Encoder->>App: BSON binary data
    App->>MongoDB: Send BSON data
    MongoDB->>App: Receive BSON response
    App->>Decoder: bson.decode(data)
    Decoder->>App: Lua table
```

Sources: [lualib-src/lua-bson.c:949-979](), [lualib-src/lua-bson.c:913-927]()

### BSON API Reference

The BSON module provides the following key functions:

- `bson.encode(table)` - Encode a Lua table to BSON
- `bson.encode_order(key1, value1, key2, value2, ...)` - Encode with explicit field order
- `bson.decode(data)` - Decode BSON to a Lua table
- `bson.type(value)` - Return the BSON type of a value
- `bson.objectid([hexstring])` - Generate or parse a MongoDB ObjectId
- `bson.date(timestamp)` - Create a BSON date value
- `bson.timestamp(timestamp[, increment])` - Create a BSON timestamp
- `bson.regex(pattern[, options])` - Create a BSON regex
- `bson.binary(data)` - Create a BSON binary value

BSON ensures that MongoDB-specific types are preserved during serialization and deserialization.

Sources: [lualib-src/lua-bson.c:1324-1344]()

## Sproto Protocol

Sproto is a lightweight and efficient serialization protocol designed specifically for Skynet, with a focus on RPC communications and low overhead. It's similar to Google Protocol Buffers but tailored for Lua and optimized for performance.

### Sproto Architecture

```mermaid
graph TD
    A["Sproto System"] --> B["Schema Definition"]
    A --> C["Protocol Parser"]
    A --> D["Encoder/Decoder"]
    A --> E["RPC Layer"]
    
    B --> B1["Type Definitions"]
    B --> B2["Protocol Definitions"]
    
    C --> C1["sprotoparser.lua"]
    C --> C2["Binary Schema"]
    
    D --> D1["sproto.encode"]
    D --> D2["sproto.decode"]
    
    E --> E1["request_encode/decode"]
    E --> E2["response_encode/decode"]
```

Sources: [lualib-src/sproto/lsproto.c](), [lualib/sprotoparser.lua](), [lualib-src/sproto/sproto.c]()

### Sproto Type System

Sproto supports these basic types:

| Type | ID | Description |
|------|-----|-------------|
| SPROTO_TINTEGER | 0 | Integer (can be fixed-point with precision) |
| SPROTO_TBOOLEAN | 1 | Boolean |
| SPROTO_TSTRING | 2 | String or binary data |
| SPROTO_TDOUBLE | 3 | Double-precision floating point |
| SPROTO_TSTRUCT | 4 | User-defined struct type |

Additionally, any type can be an array by setting the SPROTO_TARRAY (0x80) flag.

Sources: [lualib-src/sproto/sproto.h:13-24]()

### Schema Language

Sproto uses a custom schema language to define data structures and protocols. Here's an example:

```
.Person {
    name 0 : string
    id 1 : integer
    email 2 : string

    .PhoneNumber {
        number 0 : string
        type 1 : integer
    }

    phone 3 : *PhoneNumber
}

.AddressBook {
    person 0 : *Person(id)  # id field as key for map
}

message 1 {
    request Person
    response {
        result 0 : integer
    }
}
```

Sproto schemas are parsed by `sprotoparser.lua` into a binary representation that the C library can efficiently process.

Sources: [lualib/sprotoparser.lua](), [lualib-src/sproto/README.md:10-64]()

### Binary Encoding

Sproto uses an efficient binary encoding with the following characteristics:

1. Little-endian integer encoding
2. Length-prefixed fields
3. Skip encoding for default values (nil in Lua)
4. Compact representation for small integers and booleans
5. Header with field count

The encoding is designed to be fast and produce small message sizes, making it ideal for network communication.

Sources: [lualib-src/sproto/sproto.c:677-696]()

### Sproto API Reference

- `sproto.new(binary_schema)` - Create a new sproto object from binary schema
- `sproto.parse(schema_text)` - Parse schema text and create a sproto object
- `sproto:encode(typename, table)` - Encode a table with the given type
- `sproto:decode(typename, data)` - Decode data to a table with the given type
- `sproto:pencode(typename, table)` - Pack and encode a table
- `sproto:pdecode(typename, data)` - Unpack and decode data

For RPC:
- `sproto:request_encode/decode(protoname, ...)` - Encode/decode RPC requests
- `sproto:response_encode/decode(protoname, ...)` - Encode/decode RPC responses

Sources: [lualib-src/sproto/lsproto.c:414-450](), [lualib-src/sproto/lsproto.c:620-651]()

## Serialization in the Skynet Architecture

```mermaid
flowchart TD
    A["Skynet Service"] --> B["Message System"]
    B --> C["Network System"]
    C --> D["External Systems"]
    
    A --> E["Serialization"]
    E --> E1["BSON"]
    E --> E2["Sproto"]
    E --> E3["Utility Encodings"]
    
    E1 --> F1["MongoDB Client"]
    F1 --> D
    
    E2 --> F2["Skynet RPC"]
    F2 --> B
    
    E3 --> F3["Encryption/Hashing"]
    F3 --> C
    
    B --> G["Other Skynet Services"]
```

Sources: [lualib-src/lua-mongo.c](), [lualib-src/sproto/lsproto.c]()

## Utility Encodings

Beyond the main serialization formats, Skynet provides several utility encoding functions:

### Cryptographic Encodings

- **Base64** - For encoding binary data as ASCII text
- **Hexadecimal** - For human-readable binary representation
- **DES Encryption** - For secure data transmission
- **SHA-1 Hashing** - For data integrity verification
- **HMAC** - For message authentication

These utilities are provided by the `skynet.crypt` module.

Sources: [lualib-src/lua-crypt.c](), [lualib-src/lsha1.c]()

## Choosing a Serialization Format

| Format | Strengths | Use Cases |
|--------|-----------|-----------|
| BSON | - MongoDB compatibility<br>- Rich type system<br>- Document-oriented | - MongoDB communication<br>- Complex document storage |
| Sproto | - High performance<br>- Compact size<br>- Schema validation<br>- RPC support | - Skynet service communication<br>- Network protocols<br>- Game state synchronization |
| Utility Encodings | - Specialized purposes<br>- Standard formats | - Encryption/security<br>- Human-readable formats<br>- External system integration |

## Usage Examples

### BSON Example

```lua
local bson = require "bson"

-- Encoding
local data = {
    name = "Alice",
    age = 30,
    scores = {98, 87, 93},
    created = bson.date(os.time()),
    id = bson.objectid()
}

local encoded = bson.encode(data)

-- Decoding
local decoded = bson.decode(encoded)
print(decoded.name)  -- "Alice"
```

Sources: [test/testbson.lua:60-79]()

### Sproto Example

```lua
local sproto = require "sproto"
local parser = require "sprotoparser"

-- Define schema
local schema = [[
.Person {
    name 0 : string
    age 1 : integer
}

message 1 {
    request Person
    response {
        ok 0 : boolean
    }
}
]]

-- Parse schema
local proto = sproto.parse(schema)

-- Encode
local data = { name = "Bob", age = 42 }
local encoded = proto:encode("Person", data)

-- Decode
local decoded = proto:decode("Person", encoded)
```

Sources: [lualib-src/sproto/README.md:84-90]()

## Conclusion

Skynet provides a versatile set of data serialization options to meet different requirements. BSON offers MongoDB compatibility and a rich type system. Sproto delivers high performance and compact encoding for RPC and network communications. Additional utility functions support various encoding and security needs.

When developing Skynet applications, choose the serialization format that best matches your specific use case, considering factors like compatibility requirements, performance needs, and data complexity.

---

# Page: BSON Format

# BSON Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lualib-src/lsha1.c
- lualib-src/lua-bson.c
- lualib-src/lua-crypt.c
- lualib-src/lua-mongo.c
- test/testbson.lua
- test/testcrypt.lua
- test/testsha.lua

</details>



## Purpose and Overview

BSON (Binary JSON) is a binary-encoded serialization format implemented in the Skynet framework primarily for MongoDB communication, though it can be used for general-purpose binary serialization. This document describes the implementation of BSON format in Skynet, its type system, encoding/decoding process, and how it integrates with MongoDB.

## BSON Type System

The BSON implementation in Skynet supports the standard BSON types defined in the MongoDB specification:

```mermaid
graph TD
    BSON["BSON Types"] --> BasicTypes["Basic Types"]
    BSON --> SpecialTypes["Special Types"]
    BSON --> ComplexTypes["Complex Types"]
    
    BasicTypes --> NumberTypes["Number Types"]
    BasicTypes --> BString["String (BSON_STRING=2)"]
    BasicTypes --> Boolean["Boolean (BSON_BOOLEAN=8)"]
    BasicTypes --> Null["Null (BSON_NULL=10)"]
    
    NumberTypes --> Real["Real (BSON_REAL=1)"]
    NumberTypes --> Int32["Int32 (BSON_INT32=16)"]
    NumberTypes --> Int64["Int64 (BSON_INT64=18)"]
    
    SpecialTypes --> ObjectID["ObjectID (BSON_OBJECTID=7)"]
    SpecialTypes --> Date["Date (BSON_DATE=9)"]
    SpecialTypes --> Timestamp["Timestamp (BSON_TIMESTAMP=17)"]
    SpecialTypes --> Binary["Binary (BSON_BINARY=5)"]
    SpecialTypes --> Regex["Regex (BSON_REGEX=11)"]
    SpecialTypes --> MinKey["MinKey (BSON_MINKEY=255)"]
    SpecialTypes --> MaxKey["MaxKey (BSON_MAXKEY=127)"]
    
    ComplexTypes --> Document["Document (BSON_DOCUMENT=3)"]
    ComplexTypes --> Array["Array (BSON_ARRAY=4)"]
```

Sources: [lualib-src/lua-bson.c:20-39]()

The complete list of supported BSON types with their constants is shown in the table below:

| Type Constant | Value | Description |
|---------------|-------|-------------|
| BSON_REAL | 1 | Double-precision floating-point |
| BSON_STRING | 2 | UTF-8 string |
| BSON_DOCUMENT | 3 | BSON document (dictionary) |
| BSON_ARRAY | 4 | BSON array |
| BSON_BINARY | 5 | Binary data |
| BSON_UNDEFINED | 6 | Undefined (deprecated) |
| BSON_OBJECTID | 7 | MongoDB ObjectID (12 bytes) |
| BSON_BOOLEAN | 8 | Boolean value |
| BSON_DATE | 9 | UTC datetime |
| BSON_NULL | 10 | Null value |
| BSON_REGEX | 11 | Regular expression |
| BSON_DBPOINTER | 12 | DBPointer (deprecated) |
| BSON_JSCODE | 13 | JavaScript code |
| BSON_SYMBOL | 14 | Symbol (deprecated) |
| BSON_CODEWS | 15 | JavaScript code with scope |
| BSON_INT32 | 16 | 32-bit integer |
| BSON_TIMESTAMP | 17 | MongoDB timestamp |
| BSON_INT64 | 18 | 64-bit integer |
| BSON_MINKEY | 255 | Minimum key for ordering |
| BSON_MAXKEY | 127 | Maximum key for ordering |

Sources: [lualib-src/lua-bson.c:20-39]()

## BSON Encoding and Decoding

The BSON module provides functions for encoding Lua data structures to BSON format and decoding BSON data back to Lua:

```mermaid
graph LR
    LuaData["Lua Data Structure"] -- "bson.encode()" --> Encoding["Encoding Process"]
    Encoding --> BsonDoc["BSON Document"]
    BsonDoc -- "doc:decode()" --> Decoding["Decoding Process"]
    Decoding --> LuaResult["Lua Table"]
    
    SpecialData["Special BSON Types"] -- "Creation Functions" --> LuaData
    
    subgraph "Special Type Functions"
        OID["bson.objectid()"]
        DT["bson.date()"]
        TS["bson.timestamp()"]
        RX["bson.regex()"]
        BIN["bson.binary()"]
        I64["bson.int64()"]
    end
```

Sources: [lualib-src/lua-bson.c:949-979](), [lualib-src/lua-bson.c:913-927]()

### Encoding Process

The encoding process traverses Lua data structures and converts them to their BSON equivalents:

1. **Lua Numbers**: 
   - Integers in 32-bit range are encoded as BSON_INT32
   - Larger integers are encoded as BSON_INT64
   - Other numbers are encoded as BSON_REAL (double)

2. **Lua Strings**: Encoded as BSON_STRING

3. **Lua Tables**:
   - Tables with sequential integer keys are encoded as BSON_ARRAY
   - Other tables are encoded as BSON_DOCUMENT
   - Tables with metamethods like `__len` and `__pairs` receive special handling

4. **Lua Booleans**: Encoded as BSON_BOOLEAN

5. **Special Types**: Custom BSON types are created using dedicated functions (see below)

Sources: [lualib-src/lua-bson.c:324-431](), [lualib-src/lua-bson.c:444-457](), [lualib-src/lua-bson.c:478-511](), [lualib-src/lua-bson.c:529-553]()

### Decoding Process

The decoding process converts BSON data to Lua data structures:

1. Parse the BSON document length
2. For each field:
   - Read the type byte
   - Read the field name
   - Read and convert the field value based on its type
3. Create and populate a Lua table with the decoded fields

Sources: [lualib-src/lua-bson.c:602-741]()

## Special BSON Types

The BSON module provides functions for creating special BSON types:

### ObjectID

Creates a MongoDB ObjectID (12 bytes), either randomly generated or from a hex string:

```lua
local id = bson.objectid()              -- New random ObjectID
local id_from_hex = bson.objectid(hex)  -- From 24-char hex string
```

Source: [lualib-src/lua-bson.c:1292-1322]()

### Date

Creates a BSON date value from a Unix timestamp (seconds since epoch):

```lua
local date = bson.date(os.time())
```

Source: [lualib-src/lua-bson.c:1014-1024]()

### Timestamp

Creates a MongoDB timestamp value (used for internal MongoDB operations):

```lua
local ts = bson.timestamp(seconds, increment)
```

Source: [lualib-src/lua-bson.c:1040-1059]()

### Regular Expression

Creates a BSON regular expression:

```lua
local regex = bson.regex(pattern, options)
```

Source: [lualib-src/lua-bson.c:1061-1080]()

### Binary

Creates BSON binary data:

```lua
local bin = bson.binary(data)
```

Source: [lualib-src/lua-bson.c:1082-1095]()

### Int64

Creates a BSON 64-bit integer value:

```lua
local int64 = bson.int64(value)
```

Source: [lualib-src/lua-bson.c:1027-1038]()

### Constants

The module also provides constants for special BSON values:

```lua
bson.null    -- BSON null value
bson.minkey  -- BSON minimum key (for sorting)
bson.maxkey  -- BSON maximum key (for sorting)
```

Source: [lualib-src/lua-bson.c:1350-1358]()

## Advanced Features

### Ordered Encoding

The module provides a function to encode key-value pairs in a specific order:

```lua
local doc = bson.encode_order(
    "name", "John",
    "age", 30,
    "active", true
)
```

Source: [lualib-src/lua-bson.c:993-1012]()

### Type Detection and Conversion

The `bson.type()` function examines a value and returns its BSON type:

```lua
local value_type, value = bson.type(value)
```

Source: [lualib-src/lua-bson.c:1188-1221]()

### Document Modification

BSON documents can be modified after creation using the following methods:

1. Create an index: `doc:makeindex()`
2. Replace a value: `doc[key] = new_value`

Source: [lualib-src/lua-bson.c:743-826](), [lualib-src/lua-bson.c:864-912]()

## MongoDB Integration

Skynet's BSON implementation is designed to work with the MongoDB driver. The integration between BSON and MongoDB is handled as follows:

```mermaid
graph TD
    LuaApp["Lua Application"] --> MongoLib["mongo.lua"]
    MongoLib --> BSONLib["bson.lua"]
    BSONLib --> LuaBSON["lua-bson.c"]
    
    MongoLib --> SocketChannel["socketchannel.lua"]
    MongoLib --> MongoDriver["lua-mongo.c"]
    
    MongoDriver -- "Generate Command" --> OP_MSG["op_msg()"]
    OP_MSG -- "BSON Document" --> MongoDB["MongoDB Server"]
    MongoDB -- "BSON Response" --> RESP["unpack_reply()"]
    RESP --> MongoLib
    LuaBSON -- "Decode BSON" --> MongoLib
    MongoLib --> LuaApp
```

Sources: [lualib-src/lua-mongo.c:227-259](), [lualib-src/lua-mongo.c:160-209]()

The MongoDB driver uses the BSON format for:
1. Encoding commands to send to MongoDB servers
2. Decoding responses received from MongoDB servers
3. Representing MongoDB-specific types like ObjectID

## Examples

### Basic Encoding and Decoding

```lua
local bson = require "bson"

-- Create a BSON document
local doc = bson.encode({
    name = "John",
    age = 30,
    active = true,
    tags = {"user", "admin"},
    created = bson.date(os.time())
})

-- Decode back to Lua table
local data = doc:decode()
print(data.name)    -- "John"
print(data.age)     -- 30
print(data.active)  -- true
```

### Using Special Types

```lua
local bson = require "bson"

local doc = bson.encode({
    id = bson.objectid(),              -- Generate new ObjectID
    binary_data = bson.binary("hello"), -- Binary data
    pattern = bson.regex("^test", "i"), -- Regular expression
    created = bson.date(os.time()),     -- Date (timestamp)
    modified = bson.timestamp(os.time()), -- Timestamp
    big_number = bson.int64(9223372036854775807), -- 64-bit integer
    nothing = bson.null                 -- Null value
})
```

### Document Modification

```lua
local bson = require "bson"

local doc = bson.encode({
    name = "John",
    age = 30,
    created = bson.date(os.time())
})

-- Create an index for modification
doc:makeindex()

-- Modify fields
doc.name = "Jane"
doc.age = 25
doc.created = bson.date(os.time())

-- Get the updated document
local data = doc:decode()
```

Sources: [test/testbson.lua:82-100]()

## Performance Considerations

The BSON implementation in Skynet is designed for efficiency:

1. **Buffer Reuse**: Small documents use a fixed-size buffer to avoid allocations
2. **Incremental Growth**: The buffer grows incrementally for larger documents
3. **Memory Management**: Careful memory management to avoid unnecessary allocations

Sources: [lualib-src/lua-bson.c:46-93]()

---

# Page: Sproto Protocol

# Sproto Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lualib-src/sproto/README.md
- lualib-src/sproto/lsproto.c
- lualib-src/sproto/sproto.c
- lualib-src/sproto/sproto.h
- lualib/sprotoparser.lua

</details>



Sproto is an efficient binary serialization protocol and RPC framework implemented in Skynet. It provides a compact, fast mechanism for data exchange between services, similar to Google Protocol Buffers but optimized specifically for Lua and Skynet's actor model architecture. This document explains the Sproto protocol structure, schema language, API, and wire protocol details.

For information about other data serialization formats in Skynet, such as BSON, see [BSON Format](#8.1).

## Overview and Architecture

Sproto consists of several integrated components that work together to provide data serialization and RPC capabilities.

```mermaid
graph TD
    subgraph "Sproto System"
        A["Schema Definition"] --> B["Schema Parser\n(sprotoparser.lua)"]
        B --> C["Binary Schema"]
        C --> D["Sproto Object"]
        D --> E1["Encode"]
        D --> E2["Decode"]
        E1 --> F1["Binary Data"]
        F1 --> E2
        
        E1 --> G1["Pack"]
        G1 --> H["Compressed Binary"]
        H --> G2["Unpack"]
        G2 --> E2
        
        subgraph "RPC"
            I["Protocol Definition"] --> J["Request/Response Types"]
            D --> K1["Request Encode/Decode"]
            D --> K2["Response Encode/Decode"]
        end
    end
```

Sources: [lualib-src/sproto/README.md:1-13](), [lualib/sprotoparser.lua:90-95]()

### Core Components

Sproto consists of four main components:

1. **Schema Language**: A domain-specific language for defining data structures and RPC protocols
2. **Schema Parser**: Converts schema definitions into binary representation
3. **Core Library**: Handles encoding/decoding between Lua tables and binary format
4. **Wire Protocol**: The binary format specification for serialized data

```mermaid
flowchart LR
    subgraph "Code Organization"
        A["sprotoparser.lua"] --> B["Schema to Binary Conversion"]
        C["lsproto.c"] --> D["Lua C API\nEncoding/Decoding"]
        E["sproto.c"] --> F["Core Implementation"]
        G["sproto.h"] --> H["C API Definitions"]
    end
```

Sources: [lualib/sprotoparser.lua](), [lualib-src/sproto/lsproto.c](), [lualib-src/sproto/sproto.c](), [lualib-src/sproto/sproto.h]()

## Schema Language

Sproto uses a simple schema language to define data structures (types) and RPC protocols.

### Data Type Definitions

Types are defined using the following syntax:

```
.TypeName {
    field_name tag_number : type_or_array_type
    # More fields...
}
```

Where:
- `.TypeName` defines a user type
- `field_name` is the field identifier
- `tag_number` is a unique number for the field (starting from 0)
- `type_or_array_type` is either a built-in type, user-defined type, or array (with `*` prefix)

#### Built-in Types

| Type | Description | Wire Representation |
|------|-------------|---------------------|
| `integer` | Integer value, max 64-bit | 32-bit or 64-bit depending on value |
| `integer(n)` | Fixed-point number with n decimal places | Integer value * 10^n |
| `boolean` | True/false value | Integer 0 or 1 |
| `string` | UTF-8 string | Length-prefixed bytes |
| `binary` | Binary data | Length-prefixed bytes |
| `double` | Double-precision floating point | 64-bit IEEE 754 |

Sources: [lualib-src/sproto/README.md:214-221](), [lualib/sprotoparser.lua:187-193]()

### Arrays and Maps

Arrays are defined by prefixing the type with an asterisk (`*`):

```
.ArrayExample {
    numbers 0 : *integer    # Array of integers
    items 1 : *ItemType     # Array of user-defined type
}
```

Maps can be defined using a primary index in parentheses:

```
.MapExample {
    users 0 : *UserInfo(id)    # Map with id as the key
}
```

Empty parentheses specify that the first field is the key and the second field is the value:

```
.EmptyMap {
    pairs 0 : *KeyValuePair()    # First field is key, second is value
}
```

Sources: [lualib-src/sproto/README.md:222-228](), [lualib/sprotoparser.lua:132-161]()

### Protocol Definitions

RPC protocols are defined using:

```
protocol_name tag_number {
    request TypeName
    response TypeName
}
```

Where:
- `protocol_name` is the protocol identifier
- `tag_number` is a unique number for the protocol
- Request and response can reference predefined types or inline type definitions

Sources: [lualib-src/sproto/README.md:175-180](), [lualib/sprotoparser.lua:90-122]()

## API Reference

Sproto provides both C and Lua APIs for creating, encoding, and decoding messages.

### Lua API

```mermaid
graph LR
    subgraph "Lua API Flow"
        A["sprotoparser.parse"] --> B["Binary Schema"]
        B --> C["sproto.new"]
        C --> D["sproto object"]
        D --> E1["encode/decode"]
        D --> E2["pencode/pdecode"]
        D --> E3["request_encode/request_decode"]
        D --> E4["response_encode/response_decode"]
    end
```

Key Lua functions:

| Function | Description |
|----------|-------------|
| `sprotoparser.parse(schema)` | Parses schema text into binary representation |
| `sproto.new(binary)` | Creates a sproto object from binary schema |
| `sproto:encode(typename, table)` | Encodes a Lua table into binary data |
| `sproto:decode(typename, data)` | Decodes binary data into a Lua table |
| `sproto:pencode(typename, table)` | Encodes and packs (compresses) data |
| `sproto:pdecode(typename, data)` | Unpacks and decodes data |
| `sproto:request_encode/decode` | For RPC request handling |
| `sproto:response_encode/decode` | For RPC response handling |

Sources: [lualib-src/sproto/README.md:96-140](), [lualib-src/sproto/lsproto.c:414-449](), [lualib-src/sproto/lsproto.c:620-651]()

### C API

The core C API provides functions for creating schema objects, encoding, decoding, and packing/unpacking:

```c
struct sproto * sproto_create(const void * proto, size_t sz);
void sproto_release(struct sproto *);
int sproto_encode(struct sproto_type *, void * buffer, int size, sproto_callback cb, void *ud);
int sproto_decode(struct sproto_type *, const void * data, int size, sproto_callback cb, void *ud);
int sproto_pack(const void * src, int srcsz, void * buffer, int bufsz);
int sproto_unpack(const void * src, int srcsz, void * buffer, int bufsz);
```

Sources: [lualib-src/sproto/sproto.h:30-44](), [lualib-src/sproto/sproto.c:473-488](), [lualib-src/sproto/sproto.c:943-1056](), [lualib-src/sproto/sproto.c:1164-1275]()

## Internal Structure and Processing

### Type System Implementation

The Sproto type system is implemented using the following data structures:

```mermaid
classDiagram
    class sproto {
        struct pool memory
        int type_n
        int protocol_n
        struct sproto_type* type
        struct protocol* proto
    }
    
    class sproto_type {
        const char* name
        int n
        int base
        int maxn
        struct field* f
    }
    
    class field {
        int tag
        int type
        const char* name
        struct sproto_type* st
        int key
        int map
        int extra
    }
    
    class protocol {
        const char* name
        int tag
        int confirm
        struct sproto_type* p[2]
    }
    
    sproto --> sproto_type : contains
    sproto --> protocol : contains
    sproto_type --> field : contains
```

Sources: [lualib-src/sproto/sproto.c:16-57]()

### Encoding Process

The encoding process converts Lua tables into binary data according to the Sproto wire protocol:

```mermaid
flowchart TD
    A["Input: Lua Table"] --> B["sproto:encode"]
    B --> C["Process fields by tag order"]
    C --> D{"Field type?"}
    D --> |"Integer/Boolean"| E1["Encode as value or data"]
    D --> |"String/Binary"| E2["Encode as length+data"]
    D --> |"Struct"| E3["Recursive encoding"]
    D --> |"Array"| E4["Encode array elements"]
    E1 --> F["Combine header, field part, data part"]
    E2 --> F
    E3 --> F
    E4 --> F
    F --> G["Output: Binary Data"]
```

Sources: [lualib-src/sproto/lsproto.c:280-388](), [lualib-src/sproto/sproto.c:943-1056]()

### Decoding Process

The decoding process converts binary data back into Lua tables:

```mermaid
flowchart TD
    A["Input: Binary Data"] --> B["sproto:decode"]
    B --> C["Parse header (field count)"]
    C --> D["Process fields"]
    D --> E{"Field type?"}
    E --> |"Integer/Boolean"| F1["Extract value"]
    E --> |"String/Binary"| F2["Extract length+data"]
    E --> |"Struct"| F3["Recursive decoding"]
    E --> |"Array"| F4["Decode array elements"]
    F1 --> G["Build Lua table"]
    F2 --> G
    F3 --> G
    F4 --> G
    G --> H["Output: Lua Table"]
```

Sources: [lualib-src/sproto/lsproto.c:463-596](), [lualib-src/sproto/sproto.c:1164-1275]()

## Wire Protocol

The Sproto wire protocol is a compact binary format that encodes data efficiently. Each message consists of:

1. **Header**: 16-bit integer containing the number of fields
2. **Field Section**: Contains tags and small values
3. **Data Section**: Contains larger values that don't fit in the field section

### Field Encoding

Fields are encoded as 16-bit integers:

- If the value is 0, the field data is in the data section
- If the value is even (and not 0), the field value is `(value/2)-1`
- If the value is odd, it indicates a tag skip of `(value+1)/2`

Tags are always encoded in ascending order, with tag skips to handle non-continuous tags.

### Data Types on the Wire

| Type | Wire Format |
|------|-------------|
| Small integer | Encoded directly in the field section |
| Large integer | 32-bit or 64-bit in data section with length prefix |
| Boolean | 0 or 1 in field section |
| String/Binary | Length-prefixed bytes in data section |
| Struct | Recursively encoded with own header/field/data sections |
| Array | Length prefix followed by elements |

Sources: [lualib-src/sproto/README.md:241-274](), [lualib-src/sproto/sproto.c:677-710]()

### Packing Algorithm

Sproto includes a packing algorithm to further reduce message size by compressing zero bytes:

1. Data is padded to a multiple of 8 bytes
2. Each 8-byte block is encoded as a tag byte followed by non-zero bytes
3. Tag bits indicate which bytes in the original block were non-zero
4. Special tag 0xFF indicates direct copying of the next N blocks

This typically reduces message size by 20-50% for messages with many zero bytes.

Sources: [lualib-src/sproto/README.md:445-470](), [lualib-src/sproto/sproto.c:1280-1383](), [lualib-src/sproto/sproto.c:1385-1437]()

## Use Cases and Integration with Skynet

Sproto is commonly used in Skynet for:

1. **Service-to-service communication**: Encoding structured messages between services
2. **Client-server protocol**: Defining the protocol between game clients and server
3. **Database serialization**: Structured data persistence
4. **Configuration files**: Storing and loading structured configuration

```mermaid
graph TD
    subgraph "Skynet Framework"
        A["Skynet Service"] --> B["Message System"]
        B --> C["Socket System"]
        C --> D["Network I/O"]
    end
    
    subgraph "Sproto Integration"
        E["Sproto Schema"] --> F["Binary Schema"]
        F --> G["sproto Object"]
        A --> |"Uses"| G
        G --> H1["Encode Data"]
        G --> H2["Decode Data"]
        H1 --> B
        B --> H2
    end
```

When integrated with Skynet, Sproto typically follows this workflow:

1. Define schema for message types and RPC protocols
2. Parse schema to binary representation (usually at startup)
3. Create sproto object from binary schema
4. Services use the sproto object to encode/decode messages
5. For network communication, encoded messages are often packed for compression

Sources: [lualib-src/sproto/lsproto.c:136-146](), [lualib-src/sproto/lsproto.c:412-449](), [lualib-src/sproto/lsproto.c:619-651]()

## Performance Considerations

Sproto is designed for high performance:

- **Minimal memory allocation**: The parser and encoder/decoder minimize memory allocations
- **Efficient encoding**: Small integers are encoded directly in the field section
- **Compact representation**: Only non-nil fields are encoded
- **Zero-byte compression**: The packing algorithm significantly reduces size
- **Fast decoding**: Direct field access without dictionary lookups

In benchmark tests on an i5-2500 @3.3GHz CPU:

| Library | Encode 1M times | Decode 1M times | Size |
|---------|----------------|----------------|------|
| sproto | 2.15s | 7.84s | 83 bytes |
| sproto (no pack) |1.58s | 6.93s | 130 bytes |
| pbc-lua | 6.94s | 16.9s | 69 bytes |
| lua-cjson | 4.92s | 8.30s | 183 bytes |

Sources: [lualib-src/sproto/README.md:76-81]()

## Conclusion

Sproto provides a lightweight, efficient serialization and RPC protocol for Skynet, optimized for Lua usage. Its simple schema language, compact wire format, and high-performance implementation make it ideal for game servers and other real-time applications that require low latency and high throughput.

The integration with Skynet's message-passing actor model allows for structured communication between services, while the packing algorithm provides additional bandwidth savings for network transmission.