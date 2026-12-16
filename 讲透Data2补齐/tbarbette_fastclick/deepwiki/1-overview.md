<!-- source: DeepWiki mcp.deepwiki.com · repo tbarbette/fastclick · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [DISTFILES](DISTFILES)
- [FAQ](FAQ)
- [NEWS](NEWS)
- [NODIST](NODIST)
- [bsdmodule/Makefile.in](bsdmodule/Makefile.in)
- [click.spec](click.spec)
- [etc/libclick/DISTFILES](etc/libclick/DISTFILES)
- [etc/libclick/lc-libsrc-Makefile.in](etc/libclick/lc-libsrc-Makefile.in)
- [etc/linux-2.6.24.7-patch](etc/linux-2.6.24.7-patch)
- [linuxmodule/Makefile.in](linuxmodule/Makefile.in)
- [ns/Makefile.in](ns/Makefile.in)
- [userlevel/Makefile.in](userlevel/Makefile.in)

</details>



This page provides an introduction to FastClick, a high-performance modular router framework based on the Click Modular Router architecture. FastClick extends the original Click system with advanced optimizations designed for modern hardware and networking requirements, particularly focused on achieving high packet processing rates.

For information about specific implementation details of core components, see [Core System](#2). For configuration information, see [Configuration System](#3).

## Introduction to FastClick

FastClick is a flexible and modular software router framework that enables the construction of network devices including routers, switches, middleboxes, and other packet processing systems. It organizes packet processing as a graph of modular elements that each perform a specific function.

Key features of FastClick include:
- Native integration with DPDK (Data Plane Development Kit) for high-performance packet I/O
- Support for Netmap for efficient packet handling
- Packet batching for improved throughput
- Enhanced multithreading support
- Support for multiple execution environments (user-level, Linux kernel, BSD kernel)

FastClick configurations are written in a domain-specific language where elements are connected to form directed graphs representing the packet processing pipeline. Each element performs a specific packet processing function, such as classification, queuing, or protocol handling.

Sources: [NEWS:4-16](), [NEWS:95-105](), [click.spec:17-39]()

## System Architecture

**FastClick Architecture Diagram**
```mermaid
graph TB
    subgraph CoreSystem["Core System"]
        Router["Router Class"]
        Element["Element Class"]
        Packet["Packet Class"]
        Thread["RouterThread"]
        Master["Master"]
        Task["Task Scheduler"]
        Timer["Timer System"]
    end
    
    subgraph IO["I/O Layer"]
        DPDK["DPDK Device"]
        Netmap["Netmap Device"]
        FromDev["FromDevice Elements"]
        ToDev["ToDevice Elements"]
        Socket["Socket Elements"]
    end
    
    subgraph Processing["Element Libraries"]
        StandardElems["Standard Elements"]
        IPElems["IP Processing"]
        EtherElems["Ethernet Processing"]
        QueueElems["Queue Management"]
        CustomElems["Custom Elements"]
    end
    
    subgraph Config["Configuration System"]
        ClickLang["Click Language"]
        Parser["Lexer & Parser"]
        Confparse["Configuration Parsing"]
    end
    
    subgraph Drivers["Execution Environments"]
        UserLevel["User-Level Driver"]
        LinuxKernel["Linux Kernel Module"]
        BSDKernel["BSD Kernel Module"]
        NS["Network Simulator"]
    end
    
    Config -->|"creates"| Router
    Router -->|"contains"| Element
    Router -->|"schedules"| Thread
    Thread -->|"executes"| Task
    Master -->|"manages"| Thread
    Element -->|"processes"| Packet
    
    IO -->|"inputs to"| Element
    Element -->|"outputs to"| IO
    
    Element <-->|"connects to"| Processing
    
    Drivers -->|"initializes"| Router
    Drivers -->|"uses"| IO
```

Sources: [userlevel/Makefile.in:68-82](), [linuxmodule/Makefile.in:17-29](), [bsdmodule/Makefile.in:74-86](), [ns/Makefile.in:60-70]()

The architecture consists of several key components:

1. **Core System**: The foundation of FastClick, including:
   - Router: Manages the element graph and packet flow
   - Element: Base class for packet processing modules
   - Packet: Represents network packets with their data and metadata
   - RouterThread, Master, Task, Timer: Handle execution scheduling

2. **I/O Layer**: Provides interfaces to network hardware through:
   - DPDK integration for high-performance access
   - Netmap support for efficient packet handling
   - Standard socket-based I/O
   - Device elements (FromDevice, ToDevice)

3. **Element Libraries**: Collections of processing elements for various networking functions:
   - Standard elements for common operations
   - IP and Ethernet protocol handling
   - Queue management and scheduling
   - Specialized elements for specific applications

4. **Configuration System**: Processes router configurations:
   - Click language parser
   - Configuration validation
   - Element graph construction

5. **Execution Environments**: Different contexts in which FastClick can run:
   - User-level process
   - Linux kernel module
   - BSD kernel module
   - Network simulator integration

Sources: [linuxmodule/Makefile.in:159-166](), [bsdmodule/Makefile.in:91](), [userlevel/Makefile.in:102](), [ns/Makefile.in:77]()

## Packet Flow Model

**Packet Processing Flow**
```mermaid
flowchart LR
    subgraph Network["Physical Network"]
        NIC["Network Interface Card"]
    end
    
    subgraph Input["Input Elements"]
        FromDev["FromDevice"]
        PollDev["PollDevice"]
        DPDK["FromDPDKDevice"]
        Netmap["FromNetmapDevice"]
        FromDump["FromDump"]
    end
    
    subgraph Processing["Processing Elements"]
        Classifier["Classifier"]
        IPFilter["IPFilter"]
        Queue["Queue"]
        IPRewriter["IPRewriter"]
        CheckIPHeader["CheckIPHeader"]
    end
    
    subgraph Output["Output Elements"]
        ToDev["ToDevice"]
        ToDPDK["ToDPDKDevice"]
        ToNetmap["ToNetmapDevice"]
        ToDump["ToDump"]
    end
    
    NIC -->|"packets"| Input
    Input -->|"push()"| Processing
    Processing -->|"push()/pull()"| Processing
    Processing -->|"push()/pull()"| Output
    Output -->|"packets"| NIC
```

Sources: [NEWS:99-106](), [NEWS:125-141]()

FastClick uses two fundamental packet transfer mechanisms:

1. **Push Processing**: In push mode, packets flow from input to output. An element actively pushes packets to the next element(s) in the configuration. This is typically initiated by packet arrival at input elements like FromDevice or FromDPDKDevice.

2. **Pull Processing**: In pull mode, packets flow from output to input. An element requests packets from upstream elements when ready to process them. This is typically initiated by output readiness in elements like ToDevice or ToDPDKDevice.

Elements can be:
- **Push elements**: Accept pushed packets on input ports
- **Pull elements**: Provide packets when pulled on output ports
- **Agnostic elements**: Support both push and pull operations

This dual model enables efficient handling of both input-driven and output-driven packet processing, adapting to different traffic patterns and hardware characteristics.

Sources: [NEWS:846-862]()

## Key Concepts

### Elements and Connections

Elements are the fundamental building blocks in FastClick. Each element is an instance of a C++ class derived from the Element base class, implementing specific packet processing functionality.

**Element Connection Model**
```mermaid
graph LR
    subgraph "Router Configuration"
        FromDev["FromDPDKDevice(0)"]
        Class["Classifier(...)"]
        Queue1["Queue(1000)"]
        Queue2["Queue(1000)"]
        RR["RoundRobinSched"]
        ToDev["ToDPDKDevice(0)"]
    end
    
    FromDev -->|"port 0"| Class
    Class -->|"port 0"| Queue1
    Class -->|"port 1"| Queue2
    Queue1 -->|"port 0"| RR
    Queue2 -->|"port 0"| RR
    RR -->|"port 0"| ToDev
```

Elements have:
- Input and output ports for connecting to other elements
- Configuration parameters to customize behavior
- Optional handlers for runtime interaction and monitoring
- Implementation of push() and/or pull() methods for packet processing

Sources: [NEWS:124-142](), [NEWS:817-826]()

### Packet and Batching

The Packet class in FastClick represents network packets with:
- Packet data buffer
- Header pointers for quick protocol access
- Annotations (metadata associated with packets)
- Reference counting for memory management

A key performance feature in FastClick is packet batching. Instead of processing packets individually, FastClick can handle batches of packets together, reducing per-packet overhead and improving cache utilization.

```mermaid
graph LR
    subgraph "Standard Processing"
        P1["Packet"] --> E1["Element A"] --> E2["Element B"] --> E3["Element C"]
    end
    
    subgraph "Batch Processing"
        B["PacketBatch"] --> BE1["Element A"] --> BE2["Element B"] --> BE3["Element C"]
    end
```

Sources: [userlevel/Makefile.in:72](), [NEWS:113-114]()

### Runtime Scheduling

FastClick uses several mechanisms for scheduling packet processing:

1. **Tasks**: Scheduled functions that run when the router is active, typically used for pull-based processing
2. **Timers**: Functions scheduled to run at specific times or intervals
3. **Notifications**: Signal mechanisms between elements to indicate availability of resources or packets

The Master and RouterThread classes coordinate the execution of tasks, and the scheduling can adapt based on system load and processing requirements.

Sources: [NEWS:100-106](), [NEWS:108-109](), [NEWS:152-154]()

## Execution Environments

FastClick supports multiple execution environments:

| Environment | Description | Key Features | Build System |
|-------------|-------------|-------------|--------------|
| User-level | Runs as a user process | Easy debugging, DPDK/Netmap support, libpcap | userlevel/Makefile.in |
| Linux Kernel | Runs as a Linux kernel module | Direct access to kernel networking, procfs interface | linuxmodule/Makefile.in |
| BSD Kernel | Runs as a BSD kernel module | Direct access to BSD networking | bsdmodule/Makefile.in |
| NS (Network Simulator) | Integrates with ns-3 simulator | Simulation capabilities | ns/Makefile.in |

Each environment has its own implementation of core components like packet handling and device access, but shares the same configuration language and element architecture.

Sources: [userlevel/Makefile.in](), [linuxmodule/Makefile.in](), [bsdmodule/Makefile.in](), [ns/Makefile.in]()

## Performance Features

### DPDK Integration

Data Plane Development Kit (DPDK) integration is a key feature that enables FastClick to achieve high packet processing rates:

- Poll Mode Drivers (PMDs) for efficient packet reception and transmission
- Huge pages for efficient memory management
- Zero-copy packet handling
- Multiple queues and RSS for distributing processing across cores

The DPDK support in FastClick is integrated through special device elements like FromDPDKDevice and ToDPDKDevice.

Sources: [userlevel/Makefile.in:149-164](), [NEWS:14]()

### Netmap Support

Netmap is another framework for fast packet I/O that FastClick supports:

- Memory-mapped access to packet buffers
- Batch processing of multiple packets
- Compatibility with standard network drivers

Netmap support is included through FromNetmapDevice and ToNetmapDevice elements.

Sources: [userlevel/Makefile.in:111](), [NEWS:14]()

### Multithreading

FastClick includes comprehensive support for multithreading:

- Multiple RouterThread instances for parallel processing
- Thread-safe elements for concurrent execution
- Lock-free algorithms where possible
- Load balancing across CPU cores
- Both push and pull multithreading models

This allows efficient utilization of modern multi-core processors for packet processing.

Sources: [NEWS:143-147](), [NEWS:316-322]()

Through these performance optimizations, FastClick can achieve packet processing rates of millions of packets per second on commodity hardware, making it suitable for high-performance networking applications, network function virtualization (NFV), and software-defined networking (SDN) implementations.

---

