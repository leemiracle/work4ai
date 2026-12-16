<!-- source: DeepWiki mcp.deepwiki.com · repo tbarbette/fastclick · page 8 Advanced Features · fetched 2026-11-22 -->

# Advanced Features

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



This document outlines the advanced performance and functionality features available in FastClick. These features enable high-performance packet processing, optimize resource usage, and provide flexibility for specialized networking applications. This page focuses on performance-oriented optimizations rather than basic router functionality or element configuration.

For information about basic element composition, see [Core System](#2). For details about writing custom elements, see [Development and Tools](#9).

## Packet Batching

FastClick extends Click's packet processing model with efficient batching capabilities to amortize per-packet overhead. Instead of processing packets one by one, batching allows the router to handle multiple packets at once, significantly improving throughput for high-speed networking.

```mermaid
flowchart TD
    subgraph "Single Packet Processing"
        SP["Single Packet"] --> S1["Element 1"]
        S1 --> S2["Element 2"]
        S2 --> S3["Element 3"]
    end
    
    subgraph "Batch Packet Processing"
        BP["Packet Batch"] --> B1["Element 1"]
        B1 --> B2["Element 2"]
        B2 --> B3["Element 3"]
    end
    
    subgraph "Implementation Classes"
        PC["Packet Class"] --- PBC["PacketBatch Class"]
        BE["BatchElement"] --> |"push_batch()"| PBC
        BE --> |"pull_batch()"| PBC
    end
```

### Enabling Batch Processing

Elements can support batching by:

1. Inheriting from `BatchElement` instead of `Element`
2. Implementing batch-specific versions of processing methods:
   - `push_batch(int port, PacketBatch *batch)` 
   - `pull_batch(int port, unsigned max)`

Elements can specify their batch support level using `batch_mode`:

```
enum batch_mode {
    BATCH_MODE_NO,         // Does not support batching
    BATCH_MODE_IFPOSSIBLE, // Uses batching if available
    BATCH_MODE_NEEDED,     // Requires batch mode
    BATCH_MODE_YES         // Full batching support
};
```

When a router contains a mix of batch-supporting and non-supporting elements, FastClick automatically adapts by:
- Inserting batching/unbatching elements at transition points
- Preserving batch integrity when possible across multiple elements

Sources: [include/click/element.hh:106-107](), [include/click/packet.hh:7-8](), [elements/userlevel/fromdpdkdevice.cc:58-60]()

## High-Performance I/O

FastClick provides integration with high-performance I/O frameworks that bypass the kernel network stack, significantly reducing packet processing latency.

### DPDK Integration

The Data Plane Development Kit (DPDK) integration allows FastClick to directly access NIC hardware, enabling line-rate packet processing even on 100G interfaces.

```mermaid
flowchart TD
    subgraph "DPDK Architecture"
        NIC["Network Interface Card"]
        DPDK_PMD["DPDK Poll Mode Driver"]
        RX_Q["RX Queues"]
        TX_Q["TX Queues"]
        MBUF["rte_mbuf Packet Buffers"]
        MEMPOOL["Memory Pool"]
        
        NIC <--> DPDK_PMD
        DPDK_PMD <--> RX_Q
        DPDK_PMD <--> TX_Q
        RX_Q <--> MBUF
        TX_Q <--> MBUF
        MBUF <--> MEMPOOL
    end
    
    subgraph "FastClick DPDK Elements"
        FROM["FromDPDKDevice"]
        TO["ToDPDKDevice"]
        
        FROM <--> RX_Q
        TO <--> TX_Q
    end
    
    subgraph "Click Router"
        ELEMENTS["Processing Elements"]
        
        FROM --> ELEMENTS
        ELEMENTS --> TO
    end
```

Key DPDK integration features:

1. **Poll-mode operation**: Direct polling of NIC queues without interrupts
2. **Huge page memory**: Pre-allocated huge pages for efficient memory management
3. **NUMA awareness**: Memory allocation aligned with CPU socket to minimize cross-socket traffic
4. **Multiple queue support**: Utilizing multiple hardware queues for parallel processing
5. **Zero-copy packet processing**: Packets remain in DPDK memory pools throughout processing

Example configuration:

```
FromDPDKDevice(0, QUEUE 0, PROMISC true) 
  -> ... processing elements ...
  -> ToDPDKDevice(0, QUEUE 0)
```

Sources: [elements/userlevel/fromdpdkdevice.cc](), [elements/userlevel/todpdkdevice.cc](), [lib/dpdkdevice.cc](), [include/click/dpdkdevice.hh]()

### Netmap Integration

Netmap provides another kernel-bypass mechanism that doesn't require specialized hardware support like DPDK.

Key Netmap features:

1. **Memory mapping**: Direct mapping of NIC ring buffers to userspace
2. **Batch packet processing**: Processing multiple packets in a single system call
3. **Zero-copy between applications**: Efficient packet exchange between applications
4. **Compatible with standard drivers**: Works with unmodified network interface cards

Example configuration:

```
FromNetmapDevice(eth0) 
  -> ... processing elements ... 
  -> ToNetmapDevice(eth0)
```

Sources: [elements/userlevel/fromnetmapdevice.cc](), [elements/userlevel/tonetmapdevice.cc](), [include/click/netmapdevice.hh]()

## Memory Optimization

FastClick incorporates several memory optimization techniques to minimize allocations, reduce cache misses, and maximize throughput.

### Packet Pool

FastClick implements a custom packet pool to avoid frequent allocation and deallocation of packet objects:

```mermaid
flowchart LR
    subgraph "Packet Pool Architecture"
        subgraph "Thread-Local Pools"
            TP1["Thread 1 Pool"]
            TP2["Thread 2 Pool"]
            TPn["Thread N Pool"]
        end
        
        subgraph "Global Pool"
            GP["Shared Pool"]
        end
        
        subgraph "Allocation Paths"
            NEW["New Packet Request"]
            FREE["Free Packet"]
            
            NEW --> TP1
            NEW --> TP2
            NEW --> TPn
            
            TP1 <-- "Overflow/Underflow" --> GP
            TP2 <-- "Overflow/Underflow" --> GP
            TPn <-- "Overflow/Underflow" --> GP
            
            FREE --> TP1
            FREE --> TP2
            FREE --> TPn
        end
    end
```

Key features of the packet pool:

1. **Thread-local pools**: Each thread has its own pool to minimize contention
2. **Pre-initialized objects**: Packet objects are pre-allocated for fast reuse
3. **Buffer recycling**: Packet data buffers are reused to avoid memory allocation
4. **Batch allocation**: Multiple packets can be allocated at once for improved performance
5. **Global fallback**: When thread-local pools are empty or full, a global pool is used

The packet pool is configured with:
- `CLICK_PACKET_POOL_SIZE`: Maximum number of packet objects in each pool (4096 by default)
- `CLICK_PACKET_DATA_POOL_SIZE`: Maximum number of packet data buffers (4096 by default)
- `CLICK_PACKET_POOL_BUFSIZ`: Size of packet data buffers (2048 bytes by default)

Sources: [lib/packet.cc:285-754](), [include/click/packet.hh:36-40]()

### Zero-Copy Operations

FastClick supports zero-copy operations to avoid unnecessary memory copies:

1. **Packet cloning**: Creating packet references that share the same underlying data buffer
2. **Packet data sharing**: Multiple packet objects can share data through reference counting
3. **Zero-copy I/O**: With DPDK and Netmap, packets can be processed without copying from kernel space

Example in code:
```
// Instead of copying the packet content
Packet* clone = p->clone();  // Creates a new packet that shares the same buffer
```

Sources: [lib/packet.cc:134-264](), [include/click/packet.hh:134-136]()

## Multi-threaded Execution

FastClick extends Click with comprehensive multi-threading support for modern multi-core architectures.

```mermaid
flowchart TB
    subgraph "Thread Architecture"
        MASTER["Master"]
        RT1["RouterThread 1"]
        RT2["RouterThread 2"]
        RTn["RouterThread N"]
        
        MASTER --> RT1
        MASTER --> RT2
        MASTER --> RTn
    end
    
    subgraph "Scheduling"
        TASK["Task"]
        TIMER["Timer"]
        
        RT1 --> |"schedules"| TASK
        RT1 --> |"manages"| TIMER
    end
    
    subgraph "Element Distribution"
        E1["Element 1\n(Thread 1)"]
        E2["Element 2\n(Thread 2)"]
        E3["Element 3\n(Thread 1)"]
        E4["Element 4\n(Thread N)"]
        
        TASK --> E1
        TASK --> E2
        TASK --> E3
        TASK --> E4
    end
```

### Thread Management

FastClick's threading model is built around these key components:

1. **Master**: Manages all router threads and synchronizes their operation
2. **RouterThread**: Represents a thread that executes tasks and timers
3. **ThreadSched**: Assigns elements to specific threads

Thread assignment is controlled through:

1. **StaticThreadSched**: Manually assigns elements to specific threads
2. **BalancedThreadSched**: Distributes elements across threads to balance load

Example configuration:
```
StaticThreadSched(element1 0, element2 1, element3 0)
```

Sources: [lib/master.cc](), [lib/routerthread.cc](), [include/click/routerthread.hh]()

### Task Scheduling

Tasks represent units of work in FastClick:

1. **Task class**: Represents a schedulable unit of work
2. **Task Queue**: Each thread maintains a queue of tasks to execute
3. **Stride Scheduling**: Tasks with higher priority get more CPU time

The scheduler supports different modes:

1. **Adaptive scheduling**: Adjusts CPU shares based on task utilization
2. **Real-time scheduling**: Provides guarantees for latency-sensitive applications

Sources: [lib/task.cc](), [include/click/task.hh]()

## Hardware Acceleration

FastClick leverages hardware acceleration features available in modern NICs to offload packet processing.

### RSS (Receive Side Scaling)

RSS distributes incoming packets across multiple queues based on hash values computed from packet headers:

```mermaid
flowchart LR
    subgraph "RSS Architecture"
        NIC["Network Interface Card"]
        HASH["Hash Function"]
        RETA["Redirection Table\n(RETA)"]
        Q0["Queue 0"]
        Q1["Queue 1"]
        Q2["Queue 2"]
        Qn["Queue n"]
        
        NIC --> |"Packet"| HASH
        HASH --> |"Hash Value"| RETA
        RETA --> Q0
        RETA --> Q1
        RETA --> Q2
        RETA --> Qn
    end
    
    subgraph "FastClick Integration"
        FD0["FromDPDKDevice(0, QUEUE 0)"]
        FD1["FromDPDKDevice(0, QUEUE 1)"]
        FD2["FromDPDKDevice(0, QUEUE 2)"]
        FDn["FromDPDKDevice(0, QUEUE n)"]
        
        Q0 --> FD0
        Q1 --> FD1
        Q2 --> FD2
        Qn --> FDn
    end
```

FastClick provides control over RSS configuration:

1. **RSS Table Manipulation**: `dpdk_set_rss_reta()` and `dpdk_get_rss_reta()`
2. **RSS Hash Configuration**: Configure which packet fields contribute to the hash
3. **Queue Assignment**: Map specific flows to specific queues for improved cache locality

Example configuration:
```
// Specify multiple queues with RSS
FromDPDKDevice(0, RSS_AGGREGATE true)
```

Sources: [lib/dpdkdevice.cc:147-239](), [elements/userlevel/fromdpdkdevice.cc:116-118]()

### Hardware Offloading

FastClick supports hardware offloading features available in modern NICs:

| Feature | Purpose | Configure Via |
|---------|---------|---------------|
| TSO (TCP Segmentation Offload) | Offloads TCP segmentation to hardware | `ToDPDKDevice(TSO true)` |
| IPCO (IP Checksum Offload) | Offloads IP checksum calculation | `ToDPDKDevice(IPCO true)` |
| TCO (TCP Checksum Offload) | Offloads TCP checksum calculation | `ToDPDKDevice(TCO true)` |
| UCO (UDP Checksum Offload) | Offloads UDP checksum calculation | `ToDPDKDevice(UCO true)` |
| HW Timestamping | Hardware-based packet timestamping | `FromDPDKDevice(TIMESTAMP true)` |

Sources: [elements/userlevel/todpdkdevice.cc:74-77](), [elements/userlevel/fromdpdkdevice.cc:179-189]()

### Flow API

The Flow API enables hardware-based packet classification and steering. It allows for offloading packet matching and actions to the NIC hardware:

```mermaid
flowchart TD
    subgraph "Flow Rule Components"
        PATTERN["Match Pattern\n(IP, Port, etc.)"]
        ACTION["Actions\n(Forward, Drop, Count)"]
        ATTR["Attributes\n(Priority, Group)"]
        
        PATTERN --> RULE["Flow Rule"]
        ACTION --> RULE
        ATTR --> RULE
    end
    
    subgraph "FastClick Integration"
        FRM["FlowRuleManager"]
        RULE --> FRM
        FRM --> NIC["NIC Hardware Tables"]
    end
```

Flow rules can be specified via:

1. **Configuration file**: Specified with `FLOW_RULES_FILE`
2. **Runtime handlers**: Added dynamically during router operation

Example flow rule:
```
// Match all UDP traffic on port 53 and direct to queue 2
flow add port 0 pattern eth / ipv4 / udp dst is 53 / end actions queue index 2 / end
```

Sources: [lib/dpdkdevice.cc:246-265](), [elements/userlevel/fromdpdkdevice.cc:107-209]()

## Performance Tuning

### Adaptive Burst Size

The burst size (number of packets processed in one iteration) can be tuned for optimal performance:

```
// Configure burst size for DPDK device
FromDPDKDevice(0, BURST 64)
ToDPDKDevice(0, BURST 64)
```

Setting the right burst size involves balancing throughput (larger bursts) with latency (smaller bursts).

Sources: [elements/userlevel/fromdpdkdevice.cc:120-123](), [elements/userlevel/todpdkdevice.cc:126-135]()

### Queue Management

For high-performance setups, tuning queue parameters is essential:

| Parameter | Purpose | Configure Via |
|-----------|---------|---------------|
| NDESC | Number of descriptors per queue | `FromDPDKDevice(NDESC 1024)` |
| MAXQUEUES | Maximum number of queues to use | `FromDPDKDevice(MAXQUEUES 8)` |
| NUMA Awareness | Memory allocation aligned with CPU | `--dpdk --numa` |

Sources: [elements/userlevel/fromdpdkdevice.cc:102-104](), [elements/userlevel/todpdkdevice.cc:68-69]()

### Load Balancing

FastClick provides elements for balancing load across multiple processing paths:

1. **RoundRobinSched**: Distributes packets in round-robin fashion
2. **StrideSched**: Distributes packets based on weights
3. **HashSwitch**: Distributes packets based on hash of header fields

For multi-queue NICs, load balancing can also be achieved at the hardware level using RSS configuration.

Example configuration:
```
// Use 4 processing paths with balanced load
FromDPDKDevice(0) -> HashSwitch(4) -> [0-3] -> Processing elements
```

Sources: [lib/routerthread.cc:371-437](), [include/click/router.hh:66-70]()

## Conclusion

FastClick's advanced features significantly extend Click's capabilities for high-performance packet processing. By leveraging modern hardware features, optimizing memory usage, and providing efficient multi-threading support, FastClick enables the creation of high-throughput, low-latency packet processing applications.

For information about developing custom elements that leverage these advanced features, see [Development and Tools](#9).

---

