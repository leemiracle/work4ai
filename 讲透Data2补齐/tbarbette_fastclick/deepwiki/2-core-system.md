<!-- source: DeepWiki mcp.deepwiki.com · repo tbarbette/fastclick · page 2 Core System · fetched 2026-11-22 -->

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/Doxyfile](doc/Doxyfile)
- [elements/userlevel/fromdpdkdevice.cc](elements/userlevel/fromdpdkdevice.cc)
- [elements/userlevel/fromdpdkdevice.hh](elements/userlevel/fromdpdkdevice.hh)
- [elements/userlevel/fromnetmapdevice.cc](elements/userlevel/fromnetmapdevice.cc)
- [elements/userlevel/fromnetmapdevice.hh](elements/userlevel/fromnetmapdevice.hh)
- [elements/userlevel/queuedevice.cc](elements/userlevel/queuedevice.cc)
- [elements/userlevel/queuedevice.hh](elements/userlevel/queuedevice.hh)
- [elements/userlevel/todpdkdevice.cc](elements/userlevel/todpdkdevice.cc)
- [elements/userlevel/todpdkdevice.hh](elements/userlevel/todpdkdevice.hh)
- [elements/userlevel/tonetmapdevice.cc](elements/userlevel/tonetmapdevice.cc)
- [elements/userlevel/tonetmapdevice.hh](elements/userlevel/tonetmapdevice.hh)
- [include/click/dpdkdevice.hh](include/click/dpdkdevice.hh)
- [include/click/element.hh](include/click/element.hh)
- [include/click/fromfile.hh](include/click/fromfile.hh)
- [include/click/master.hh](include/click/master.hh)
- [include/click/netmapdevice.hh](include/click/netmapdevice.hh)
- [include/click/packet.hh](include/click/packet.hh)
- [include/click/router.hh](include/click/router.hh)
- [include/click/routerthread.hh](include/click/routerthread.hh)
- [include/click/task.hh](include/click/task.hh)
- [include/click/timer.hh](include/click/timer.hh)
- [lib/dpdkdevice.cc](lib/dpdkdevice.cc)
- [lib/element.cc](lib/element.cc)
- [lib/fromfile.cc](lib/fromfile.cc)
- [lib/master.cc](lib/master.cc)
- [lib/netmapdevice.cc](lib/netmapdevice.cc)
- [lib/packet.cc](lib/packet.cc)
- [lib/router.cc](lib/router.cc)
- [lib/routerthread.cc](lib/routerthread.cc)
- [lib/task.cc](lib/task.cc)
- [lib/timer.cc](lib/timer.cc)
- [test/handlers/privatehandler-01.clicktest](test/handlers/privatehandler-01.clicktest)
- [test/threads/MTDieTest-01.clicktest](test/threads/MTDieTest-01.clicktest)

</details>



The Core System of FastClick provides the fundamental architecture for packet processing and router configuration. It consists of the essential classes that manage packet flow, element execution, and overall system coordination. For information about specific execution environments like kernel or userspace mode, see [Execution Environments](#1.3).

## Architecture Overview

The Core System is built around several key components that work together to process network packets efficiently:

```mermaid
graph TD
    subgraph "Core Components"
        Router["Router"]
        Master["Master"]
        RouterThread["RouterThread"]
        Element["Element"]
        Packet["Packet"]
        Task["Task"]
        Timer["Timer"]
    end
    
    Master --> Router["manages"]
    Master --> RouterThread["owns"]
    Router --> Element["contains"]
    Element --> Task["may own"]
    Element --> Timer["may own"]
    Element --> Packet["processes"]
    RouterThread --> Task["schedules"]
    RouterThread --> Timer["manages"]
```

Sources: [lib/router.cc:1-967](), [lib/element.cc:20-347](). [lib/packet.cc:1-160](), [lib/routerthread.cc:46-69](), [lib/master.cc:41-115]()

## Router

The Router class is the central component that manages a configuration of interconnected Elements. It handles element creation, configuration, connection, and packet flow coordination.

Key responsibilities:
- Managing element lifecycle
- Establishing connections between elements
- Providing access to elements by name or index
- Coordinating initialization and cleanup
- Managing router execution state through a runcount

```mermaid
classDiagram
    class Router {
        -Vector~Element*~ _elements
        -Vector~String~ _element_names
        -Vector~Connection~ _conn
        -Master* _master
        -int32_t _runcount
        +element(int) Element*
        +find(String) Element*
        +visit_downstream() int
        +initialize() int
        +configure() int
    }
    
    Router "1" --> "many" Element: contains
    Router "many" --> "1" Master: belongs to
```

Sources: [lib/router.cc:86-102](). [lib/router.cc:208-267](). [include/click/router.hh:28-107]()

### Connection Management

The Router maintains connections between Element ports, supporting both push and pull processing models:

```mermaid
graph TD
    subgraph "Push Processing"
        A1["Element A"] -->|push| B1["Element B"]
        B1 -->|push| C1["Element C"]
    end
    
    subgraph "Pull Processing"
        A2["Element A"] <--|pull| B2["Element B"]
        B2 <--|pull| C2["Element C"]
    end
```

Sources: [lib/router.cc:447-484](). [lib/router.cc:488-497]()

### Element Discovery

Router provides methods to find elements by name and explore packet flow paths:

```cpp
Element* find(const String &name);
int visit_downstream(Element *e, int port, RouterVisitor *visitor);
int visit_upstream(Element *e, int port, RouterVisitor *visitor);
```

Sources: [lib/router.cc:208-267](). [lib/router.cc:904-964]()

## Element

The Element class is the base class for all packet processing modules in FastClick. Elements are connected to form processing pipelines for network packets.

Key characteristics:
- Process packets through push and pull interfaces
- Configure and initialize based on router configuration
- Execute scheduled tasks and timers
- Provide port-based connections to other elements

```mermaid
classDiagram
    class Element {
        +push(int, Packet*) void
        +pull(int) Packet*
        +simple_action(Packet*) Packet*
        +configure(Vector~String~) int
        +initialize(ErrorHandler*) int
        +port_count() const char*
        +processing() const char*
    }
    
    class BatchElement {
        +push_batch(int, PacketBatch*) void
        +pull_batch(int, unsigned max) PacketBatch*
    }
    
    BatchElement --|> Element
```

Sources: [lib/element.cc:422-430](). [include/click/element.hh:42-107]()

### Element Port System

Elements have input and output ports that connect to other elements:

```mermaid
graph LR
    subgraph "Element A"
        A_out["Output Port 0"]
    end
    
    subgraph "Element B"
        B_in["Input Port 0"]
    end
    
    A_out --> B_in
```

Sources: [include/click/element.hh:197-205](). [lib/element.cc:1-65]()

### Processing Types

Elements declare their processing method through the `processing()` method:

```
AGNOSTIC - Can be either push or pull
PUSH - Takes packets via push() calls
PULL - Provides packets via pull() calls
PUSH_TO_PULL - Converts between push and pull
PULL_TO_PUSH - Converts between pull and push
```

Sources: [lib/element.cc:57-70](). [include/click/element.hh:121-127]()

## Packet

The Packet class represents network packets being processed by the router. It provides memory management, data access, and annotations.

Key features:
- Memory buffer management
- Header pointers for different protocol layers
- Annotations for per-packet metadata
- Methods for packet manipulation (push, pull, clone)
- Support for zero-copy and batch processing

```mermaid
classDiagram
    class Packet {
        -unsigned char* _head
        -unsigned char* _data
        -unsigned char* _tail
        -unsigned char* _end
        +data() unsigned char*
        +length() uint32_t
        +push(uint32_t) WritablePacket*
        +pull(uint32_t) void
        +clone() Packet*
        +kill() void
    }
    
    class WritablePacket {
        +data() unsigned char*
    }
    
    WritablePacket --|> Packet
```

Sources: [lib/packet.cc:43-161](). [include/click/packet.hh:68-161]()

### Memory Layout

The packet buffer has a specific memory layout:

```
                     data()               end_data()
                        |                      |
       |<- headroom() ->|<----- length() ----->|<- tailroom() ->|
       |                v                      v                |
       +================+======================+================+
       |XXXXXXXXXXXXXXXX|   PACKET CONTENTS    |XXXXXXXXXXXXXXXX|
       +================+======================+================+
       ^                                                        ^
       |<------------------ buffer_length() ------------------->|
       |                                                        |
    buffer()                                               end_buffer()
```

Sources: [lib/packet.cc:75-87](). [include/click/packet.hh:75-87]()

### Packet Annotations

Annotations store metadata associated with packets:

```cpp
// Example annotations
Timestamp& timestamp_anno();  // Timestamp annotation
IPAddress dst_ip_anno();      // Destination IP annotation
```

Sources: [include/click/packet.hh:475-544](). [lib/packet.cc:1-160]()

## RouterThread

RouterThread is responsible for executing tasks and managing timers in an execution context.

Key responsibilities:
- Running scheduled tasks
- Managing timer events
- Providing the main execution loop (driver)
- Coordinating with Master

```mermaid
classDiagram
    class RouterThread {
        -TaskLink _task_link
        -TimerSet _timers
        -Master* _master
        +driver() void
        +run_tasks(int) bool
        +task_begin() Task*
        +task_end() Task*
    }
    
    RouterThread "many" --> "1" Master: belongs to
```

Sources: [lib/routerthread.cc:70-144](). [include/click/routerthread.hh:32-64]()

### Task Scheduling

RouterThread maintains a list of scheduled tasks and executes them during its processing loop:

```mermaid
graph TD
    Driver["driver()"] --> RunTasks["run_tasks()"]
    RunTasks --> TaskA["Task A->run_task()"]
    RunTasks --> TaskB["Task B->run_task()"]
    RunTasks --> TaskC["Task C->run_task()"]
```

Sources: [lib/routerthread.cc:345-437](). [include/click/routerthread.hh:63-75]()

## Master

The Master class coordinates multiple RouterThreads and manages router lifecycle.

Key responsibilities:
- Managing RouterThreads
- Handling router registration and lifecycle
- Coordinating pauses and resumptions
- Signal handling (in user-level implementations)

```mermaid
classDiagram
    class Master {
        -RouterThread** _threads
        -Router* _routers
        -int _nthreads
        +run_router(Router*) void
        +kill_router(Router*) void
        +thread(int) RouterThread*
    }
    
    Master "1" --> "many" Router: manages
    Master "1" --> "many" RouterThread: owns
```

Sources: [lib/master.cc:41-67](). [include/click/master.hh:16-33]()

### Router Lifecycle Management

The Master controls router state transitions:

```mermaid
stateDiagram-v2
    [*] --> INACTIVE: register_router()
    INACTIVE --> PREPARING: prepare_router()
    PREPARING --> ACTIVE: run_router(true)
    PREPARING --> BACKGROUND: run_router(false)
    ACTIVE --> DEAD: kill_router()
    BACKGROUND --> DEAD: kill_router()
    DEAD --> [*]: unregister_router()
```

Sources: [lib/master.cc:150-181](). [lib/master.cc:184-255]()

## Task

Task represents a schedulable unit of work, typically associated with an Element.

Key features:
- Maintains scheduling state
- Provides callback mechanism
- Supports prioritization (stride scheduling)

```mermaid
classDiagram
    class Task {
        -Element* _owner
        -bool _scheduled
        -TaskCallback _hook
        +schedule() void
        +reschedule() void
        +unschedule() void
    }
    
    Task "many" --> "1" Element: owned by
```

Sources: [lib/task.cc:34-144](). [include/click/task.hh:49-86]()

## Timer

Timer provides a mechanism for scheduling activities at specific times.

Key features:
- Maintains timing information
- Provides callback mechanism
- Supports various scheduling patterns

```mermaid
classDiagram
    class Timer {
        -Element* _owner
        -Timestamp _expiry
        -TimerCallback _hook
        +schedule_after(Timestamp) void
        +schedule_at(Timestamp) void
        +unschedule() void
    }
    
    Timer "many" --> "1" Element: owned by
```

Sources: [lib/timer.cc:1-20](). [include/click/timer.hh:14-25]()

## DPDK and I/O Integration

FastClick extends Click with high-performance I/O using DPDK and Netmap:

```mermaid
classDiagram
    class Element {
    }
    
    class DPDKDevice {
        +port_id portid_t
        +add_rx_queue() int
        +add_tx_queue() int
    }
    
    class FromDPDKDevice {
        -DPDKDevice* _dev
        -int _queue_id
    }
    
    class ToDPDKDevice {
        -DPDKDevice* _dev
        -int _queue_id
    }
    
    Element <|-- FromDPDKDevice
    Element <|-- ToDPDKDevice
    FromDPDKDevice --> DPDKDevice: uses
    ToDPDKDevice --> DPDKDevice: uses
```

Sources: [lib/dpdkdevice.cc:112-122](). [elements/userlevel/fromdpdkdevice.cc:52-67](). [elements/userlevel/todpdkdevice.cc:35-48]()

## Router Initialization and Execution

The router goes through multiple phases during initialization:

```mermaid
flowchart TD
    A["Router Creation"] --> B["Element Addition"]
    B --> C["Connection Setup"]
    C --> D["Check Connections"]
    D --> E["Task Scheduling"]
    E --> F["Configure Elements"]
    F --> G["Add Handlers"]
    G --> H["Initialize Elements"]
    H --> I["Router Execution"]
    
    style F fill:#f9f,stroke:#333,stroke-width:1px
    style H fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: [lib/router.cc:86-102](). [lib/router.cc:414-444](). [lib/router.cc:490-570]()

## Batch Processing

FastClick extends Click with support for batch processing to improve performance:

```mermaid
classDiagram
    class Element {
        +push(int, Packet*) void
        +pull(int) Packet*
    }
    
    class BatchElement {
        +push_batch(int, PacketBatch*) void
        +pull_batch(int, unsigned) PacketBatch*
    }
    
    class PacketBatch {
        -Packet* _head
        -Packet* _tail
        -unsigned _count
    }
    
    BatchElement --|> Element
    BatchElement --> PacketBatch: processes
```

Sources: [include/click/element.hh:52-59](). [elements/userlevel/fromdpdkdevice.cc:58-61]()

## Multithreading Support

FastClick provides robust multithreading support:

```mermaid
graph TD
    subgraph "Router"
        Element1["Element 1"]
        Element2["Element 2"]
        Element3["Element 3"]
    end
    
    subgraph "Master"
        Thread1["RouterThread 1"]
        Thread2["RouterThread 2"]
        Thread3["RouterThread 3"]
    end
    
    Thread1 -->|schedules tasks for| Element1
    Thread2 -->|schedules tasks for| Element2
    Thread3 -->|schedules tasks for| Element3
```

Sources: [lib/routerthread.cc:345-437](). [lib/master.cc:41-67]()

This core system architecture enables FastClick to efficiently process packets through complex processing pipelines while taking advantage of modern hardware capabilities like multi-core processors and high-speed network interfaces.

---

