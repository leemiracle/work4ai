<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/behavioral-model · page 4 Target Implementations · fetched 2026-11-22 -->

# Target Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bm/bm_sim/target_parser.h](include/bm/bm_sim/target_parser.h)
- [src/bm_sim/target_parser.cpp](src/bm_sim/target_parser.cpp)
- [targets/l2_switch/l2_switch.cpp](targets/l2_switch/l2_switch.cpp)
- [targets/psa_switch/Makefile.am](targets/psa_switch/Makefile.am)
- [targets/psa_switch/externs/psa_counter.cpp](targets/psa_switch/externs/psa_counter.cpp)
- [targets/psa_switch/externs/psa_counter.h](targets/psa_switch/externs/psa_counter.h)
- [targets/psa_switch/externs/psa_hash.cpp](targets/psa_switch/externs/psa_hash.cpp)
- [targets/psa_switch/externs/psa_hash.h](targets/psa_switch/externs/psa_hash.h)
- [targets/psa_switch/main.cpp](targets/psa_switch/main.cpp)
- [targets/psa_switch/primitives.cpp](targets/psa_switch/primitives.cpp)
- [targets/psa_switch/psa_switch.cpp](targets/psa_switch/psa_switch.cpp)
- [targets/psa_switch/psa_switch.h](targets/psa_switch/psa_switch.h)
- [targets/psa_switch/pswitch_CLI.py](targets/psa_switch/pswitch_CLI.py)
- [targets/psa_switch/tests/Makefile.am](targets/psa_switch/tests/Makefile.am)
- [targets/psa_switch/tests/test_hash.cpp](targets/psa_switch/tests/test_hash.cpp)
- [targets/psa_switch/thrift/psa_switch.thrift](targets/psa_switch/thrift/psa_switch.thrift)
- [targets/psa_switch/thrift/src/PsaSwitch_server.cpp](targets/psa_switch/thrift/src/PsaSwitch_server.cpp)
- [targets/simple_router/simple_router.cpp](targets/simple_router/simple_router.cpp)
- [targets/simple_switch/main.cpp](targets/simple_switch/main.cpp)
- [targets/simple_switch/simple_switch.cpp](targets/simple_switch/simple_switch.cpp)
- [targets/simple_switch/simple_switch.h](targets/simple_switch/simple_switch.h)
- [targets/simple_switch/sswitch_CLI.py](targets/simple_switch/sswitch_CLI.py)
- [targets/simple_switch/thrift/simple_switch.thrift](targets/simple_switch/thrift/simple_switch.thrift)
- [targets/simple_switch/thrift/src/SimpleSwitch_server.cpp](targets/simple_switch/thrift/src/SimpleSwitch_server.cpp)
- [targets/simple_switch_grpc/main.cpp](targets/simple_switch_grpc/main.cpp)
- [targets/simple_switch_grpc/switch_runner.cpp](targets/simple_switch_grpc/switch_runner.cpp)
- [targets/simple_switch_grpc/switch_runner.h](targets/simple_switch_grpc/switch_runner.h)
- [tests/test_target_parser.cpp](tests/test_target_parser.cpp)

</details>



This page provides an overview of the different switch target implementations available in the Behavioral Model version 2 (bmv2). In bmv2, a target is a specific implementation of a P4-programmable device with defined architecture and behavior. Each target serves a different purpose, from the feature-rich SimpleSwitch to the PSA-compliant PsaSwitch.

## Overview of Target Implementations

The bmv2 framework provides several target implementations, each with different capabilities and purposes:

```mermaid
graph TD
    Switch["Switch (base class)"] --> SimpleSwitch["SimpleSwitch"]
    Switch --> SimpleRouter["SimpleRouter"]
    Switch --> L2Switch["L2Switch"]
    Switch --> PsaSwitch["PsaSwitch (PSA)"]
    SimpleSwitch --> SimpleSwitchGrpc["SimpleSwitchGrpc (P4Runtime)"]
    
    classDef targetClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Switch,SimpleSwitch,SimpleRouter,L2Switch,PsaSwitch,SimpleSwitchGrpc targetClass;
```

All target implementations inherit from the common base class `Switch`, which provides the core framework for packet processing, including configuration handling, table management, and runtime interfaces.

Sources: [targets/simple_switch/simple_switch.h:62-201](targets/simple_switch/simple_switch.h:62-201), [targets/simple_switch_grpc/switch_runner.h:52-107](targets/simple_switch_grpc/switch_runner.h:52-107), [targets/psa_switch/psa_switch.h:64-284](targets/psa_switch/psa_switch.h:64-284), [targets/simple_router/simple_router.cpp:48-88](targets/simple_router/simple_router.cpp:48-88), [targets/l2_switch/l2_switch.cpp:50-92](targets/l2_switch/l2_switch.cpp:50-92)

## SimpleSwitch

SimpleSwitch is the most feature-complete target implementation, implementing a programmable switch with a multi-threaded architecture. It includes support for:

- Multi-threaded packet processing (ingress, egress, and transmit threads)
- Packet cloning, resubmitting, and recirculating
- Queuing with priority support
- Mirroring sessions
- Learning engine for MAC learning
- Multicast replication via McSimplePreLAG

```mermaid
graph TD
    subgraph "SimpleSwitch Architecture"
        InputBuffer["InputBuffer"] --> IngressThread["Ingress Thread"]
        IngressThread --> EgressBuffers["Egress Buffers"]
        EgressBuffers --> EgressThreads["Egress Threads"]
        EgressThreads --> OutputBuffer["Output Buffer"]
        OutputBuffer --> TransmitThread["Transmit Thread"]
        
        McSimplePre["McSimplePreLAG"] -.-> IngressThread
        MirroringSessions["Mirroring Sessions"] -.-> IngressThread
        MirroringSessions -.-> EgressThreads
    end
    
    subgraph "Packet Processing"
        RcvPkt["receive_()"] --> InputBuffer
        TransmitFn["transmit_fn()"] --> Network[("Network")]
        TransmitThread --> TransmitFn
    end
```

### SimpleSwitch Components

- **Input Buffer**: Stores incoming packets, with separate queues for normal, resubmit, and recirculate packets
- **Ingress Thread**: Main processing thread that:
  - Parses incoming packets
  - Executes the ingress pipeline
  - Handles packet cloning, multicast, and resubmit operations
- **Egress Buffers**: Multiple queues per port, with optional priorities
- **Egress Threads**: Process packets post-ingress
  - Applies egress pipeline
  - Handles egress cloning and recirculation
- **Output Buffer**: Queue for transmitting packets
- **Transmit Thread**: Sends processed packets to their destination ports

Sources: [targets/simple_switch/simple_switch.cpp:37-770](targets/simple_switch/simple_switch.cpp:37-770), [targets/simple_switch/simple_switch.h:62-201](targets/simple_switch/simple_switch.h:62-201)

### SimpleSwitch Key Classes

```mermaid
classDiagram
    class SimpleSwitch {
        -InputBuffer input_buffer
        -QueueingLogicPriRL egress_buffers
        -Queue output_buffer
        -McSimplePreLAG pre
        -MirroringSessions mirroring_sessions
        +receive_(port_t, const char*, int) int
        +start_and_return_() void
        +set_transmit_fn(TransmitFn) void
        -ingress_thread() void
        -egress_thread(size_t) void
        -transmit_thread() void
        -multicast(Packet*, unsigned int) void
    }
    
    class InputBuffer {
        +push_front(PacketType, Packet) int
        +pop_back(Packet*) void
    }
    
    class MirroringSessions {
        +add_session(mirror_id_t, MirroringSessionConfig) bool
        +delete_session(mirror_id_t) bool
        +get_session(mirror_id_t, MirroringSessionConfig*) bool
    }
    
    SimpleSwitch *-- InputBuffer
    SimpleSwitch *-- MirroringSessions
```

Sources: [targets/simple_switch/simple_switch.cpp:77-116](targets/simple_switch/simple_switch.cpp:77-116), [targets/simple_switch/simple_switch.cpp:125-199](targets/simple_switch/simple_switch.cpp:125-199)

## SimpleSwitchGrpc

SimpleSwitchGrpc extends SimpleSwitch by adding gRPC interfaces for P4Runtime and other control plane interactions. It is designed to be compatible with modern SDN controllers that use P4Runtime.

```mermaid
graph TD
    subgraph "SimpleSwitchGrpc Architecture"
        SimpleSwitch["SimpleSwitch"] --> Runner["SimpleSwitchGrpcRunner"]
        Runner --> PIGrpc["PI/P4Runtime gRPC Server"]
        Runner --> DpGrpc["Dataplane gRPC Server"]
        
        PIGrpc <-- P4Controller["P4Runtime Controller"]
        DpGrpc <-- PacketIO["Packet IO Client"]
        
        Runner --> NotificationsCapture["Notifications Capture"]
    end
```

### SimpleSwitchGrpc Components

- **SimpleSwitchGrpcRunner**: Main class that initializes and runs the SimpleSwitch with gRPC interfaces
- **PI/P4Runtime gRPC Server**: Implements the P4Runtime API for control plane operations
- **Dataplane gRPC Server**: Provides an interface for packet IO operations
- **Notifications Capture**: Captures and forwards notifications (e.g., learning, idle timeout) to P4Runtime clients

Sources: [targets/simple_switch_grpc/switch_runner.cpp:67-708](targets/simple_switch_grpc/switch_runner.cpp:67-708), [targets/simple_switch_grpc/switch_runner.h:52-107](targets/simple_switch_grpc/switch_runner.h:52-107)

### SimpleSwitchGrpc Interfaces

```mermaid
classDiagram
    class SimpleSwitchGrpcRunner {
        -SimpleSwitch* simple_switch
        -DataplaneInterfaceServiceImpl* dp_service
        -Server* dp_grpc_server
        +init_and_start(OptionsParser) int
        +wait() void
        +shutdown() void
    }
    
    class DataplaneInterfaceServiceImpl {
        +PacketStream(ServerContext*, ServerReaderWriter*) Status
        +SetPortOperStatus(ServerContext*, Request*, Response*) Status
        -my_transmit_fn(port_t, packet_id_t, const char*, int) void
    }
    
    class NotificationsCapture {
        -handle_LEA(LEA_hdr_t*, const char*, size_t) void
        -handle_AGE(AGE_hdr_t*, const char*, size_t) void
    }
    
    SimpleSwitchGrpcRunner *-- DataplaneInterfaceServiceImpl
    SimpleSwitchGrpcRunner --> NotificationsCapture
```

Sources: [targets/simple_switch_grpc/switch_runner.cpp:279-494](targets/simple_switch_grpc/switch_runner.cpp:279-494), [targets/simple_switch_grpc/switch_runner.cpp:75-269](targets/simple_switch_grpc/switch_runner.cpp:75-269)

## PSA Switch

PsaSwitch implements the Portable Switch Architecture (PSA) specification, which is a standardized architecture for P4-programmable devices. It has a structure similar to SimpleSwitch but with metadata fields and behaviors that conform to the PSA specification.

```mermaid
graph TD
    subgraph "PSA Switch Architecture"
        InputBuffer["InputBuffer"] --> IngressThread["Ingress Thread"]
        IngressThread --> EgressBuffers["Egress Buffers"]
        EgressBuffers --> EgressThreads["Egress Threads"]
        EgressThreads --> OutputBuffer["Output Buffer"]
        OutputBuffer --> TransmitThread["Transmit Thread"]
        
        PSA_Extern["PSA Externs\n(Counter, Meter, Hash)"] -.-> IngressThread
        PSA_Extern -.-> EgressThreads
    end
    
    subgraph "PSA Packet Paths"
        Normal["NORMAL_UNICAST/MULTICAST"]
        CloneI2E["CLONE_I2E"]
        CloneE2E["CLONE_E2E"]
        Resubmit["RESUBMIT"]
        Recirculate["RECIRCULATE"]
    end
```

### PSA Switch Components

- Similar threading model to SimpleSwitch, with ingress, egress, and transmit threads
- PSA-specific metadata fields in packet headers
- Standardized PSA extern implementations:
  - PSA_Counter: Packet and byte counters
  - PSA_Meter: Packet metering (color-aware and color-blind)
  - PSA_Hash: Hash calculation functionality
  - PSA_Random: Random number generation
  - PSA_InternetChecksum: Checksum calculation

Sources: [targets/psa_switch/psa_switch.cpp:120-627](targets/psa_switch/psa_switch.cpp:120-627), [targets/psa_switch/psa_switch.h:64-284](targets/psa_switch/psa_switch.h:64-284)

## SimpleRouter

SimpleRouter is a basic implementation focused on routing functionality. It has a simpler architecture with just two threads (pipeline and transmit).

```mermaid
graph TD
    InputBuffer["Input Buffer"] --> PipelineThread["Pipeline Thread"]
    PipelineThread --> OutputBuffer["Output Buffer"]
    OutputBuffer --> TransmitThread["Transmit Thread"]
    
    subgraph "Pipeline Processing"
        Parser["Parser"]
        IngressMAU["Ingress Pipeline"]
        EgressMAU["Egress Pipeline"]
        Deparser["Deparser"]
        
        Parser --> IngressMAU
        IngressMAU --> EgressMAU
        EgressMAU --> Deparser
    end
```

SimpleRouter is more lightweight, with no multicast, cloning, or complex packet processing features. It's designed for basic routing use cases and educational purposes.

Sources: [targets/simple_router/simple_router.cpp:48-166](targets/simple_router/simple_router.cpp:48-166)

## L2Switch

L2Switch implements a layer 2 switch with learning capabilities. Like SimpleRouter, it has a simpler architecture with pipeline and transmit threads.

```mermaid
graph TD
    InputBuffer["Input Buffer"] --> PipelineThread["Pipeline Thread"]
    PipelineThread --> OutputBuffer["Output Buffer"]
    OutputBuffer --> TransmitThread["Transmit Thread"]
    
    subgraph "L2Switch Processing"
        McSimplePre["McSimplePre"]
        LearnEngine["Learn Engine"]
        
        PipelineThread --> LearnEngine
        PipelineThread --> McSimplePre
    end
```

L2Switch focuses on MAC address-based forwarding and includes:
- MAC learning via the learn engine
- Multicast support using McSimplePre
- Basic packet parsing and processing

Sources: [targets/l2_switch/l2_switch.cpp:50-187](targets/l2_switch/l2_switch.cpp:50-187)

## Command Line Tools and Runtime Support

Each target implementation comes with its own command-line tools and runtime interfaces:

| Target | CLI Tool | Runtime Services |
|--------|---------|------------------|
| SimpleSwitch | `simple_switch_CLI` | SimpleSwitch Thrift, Standard Thrift |
| SimpleSwitchGrpc | gRPC clients (e.g., P4Runtime) | P4Runtime gRPC, SimpleSwitch Thrift (optional) |
| PSASwitch | `psa_switch_CLI` | PSASwitch Thrift, Standard Thrift |
| SimpleRouter | `runtime_CLI` | Standard Thrift |
| L2Switch | `runtime_CLI` | Standard Thrift |

Sources: [targets/simple_switch/sswitch_CLI.py:1-149](targets/simple_switch/sswitch_CLI.py:1-149), [targets/psa_switch/pswitch_CLI.py:1-162](targets/psa_switch/pswitch_CLI.py:1-162)

## Common Operations Across Target Implementations

Despite their differences, all targets share common operations:

1. **Initialization**: Parse command-line options, load a P4 program JSON, initialize components
2. **Packet Reception**: Receive packets from ports, create a `Packet` object
3. **Processing**: Parse packet headers, apply match-action tables, perform actions
4. **Transmission**: Transmit processed packets to output ports

```mermaid
sequenceDiagram
    participant User
    participant Target as "Target Implementation"
    participant P4Program as "P4 Program (JSON)"
    participant Network as "Network"
    
    User->>Target: Start with JSON config
    Target->>P4Program: Load and parse
    Note over Target: Initialize tables, actions, externs
    
    loop Packet Processing
        Network->>Target: receive_(port, buffer, len)
        Note over Target: Create Packet object
        Note over Target: Process through pipeline(s)
        Target->>Network: transmit_fn(port, buffer, len)
    end
```

Sources: [targets/simple_switch/simple_switch.cpp:195-220](targets/simple_switch/simple_switch.cpp:195-220), [targets/simple_switch/simple_switch.cpp:384-395](targets/simple_switch/simple_switch.cpp:384-395), [targets/psa_switch/psa_switch.cpp:194-220](targets/psa_switch/psa_switch.cpp:194-220)

## Configuration and Customization

All target implementations can be configured and customized:

1. **Command-line Options**: Using the `TargetParser` to parse target-specific options
2. **P4 Program**: Loading a compiled P4 program in JSON format
3. **Runtime APIs**: Using the runtime interfaces to add/modify table entries, counters, etc.
4. **Extern Extensions**: Some targets support dynamically loading custom extern implementations

Sources: [targets/simple_switch/main.cpp:40-98](targets/simple_switch/main.cpp:40-98), [targets/simple_switch_grpc/main.cpp:36-243](targets/simple_switch_grpc/main.cpp:36-243), [targets/psa_switch/main.cpp:38-66](targets/psa_switch/main.cpp:38-66)

## Relationship with Other Components

The target implementations interact with other key components in the bmv2 system:

```mermaid
graph TD
    subgraph "Target Layer"
        SimpleSwitch
        SimpleSwitchGrpc
        PsaSwitch
        SimpleRouter
        L2Switch
    end
    
    subgraph "Core Components"
        Parser["Parser (P4Objects)"]
        Tables["Match Tables"]
        Actions["Actions & Primitives"]
        Externs["Externs"]
    end
    
    subgraph "Runtime Layer"
        Thrift["Thrift Runtime"]
        P4Runtime["P4Runtime/PI"]
        CLI["CLI Tools"]
    end
    
    SimpleSwitch --> Parser
    SimpleSwitch --> Tables
    SimpleSwitch --> Actions
    
    PsaSwitch --> Parser
    PsaSwitch --> Tables
    PsaSwitch --> Actions
    PsaSwitch --> Externs
    
    SimpleSwitchGrpc --> SimpleSwitch
    SimpleSwitchGrpc --> P4Runtime
    
    Thrift --> SimpleSwitch
    Thrift --> PsaSwitch
    Thrift --> SimpleRouter
    Thrift --> L2Switch
    
    P4Runtime --> SimpleSwitchGrpc
    
    CLI --> Thrift
```

For detailed information about the Match-Action Tables, see [Match-Action Tables](#3). For information about control plane interfaces, see [Control Plane Interfaces](#5).

Sources: [targets/simple_switch/simple_switch.cpp:479-521](targets/simple_switch/simple_switch.cpp:479-521), [targets/simple_switch_grpc/switch_runner.cpp:497-646](targets/simple_switch_grpc/switch_runner.cpp:497-646)

## Summary

The bmv2 framework provides multiple target implementations to support different use cases:

1. **SimpleSwitch**: Full-featured P4 switch with complex packet processing capabilities
2. **SimpleSwitchGrpc**: SimpleSwitch with P4Runtime support for modern SDN control
3. **PSASwitch**: Implementation of the Portable Switch Architecture specification
4. **SimpleRouter**: Basic router implementation focused on routing functionality
5. **L2Switch**: Layer 2 switch with learning capabilities

Each target provides different levels of complexity and features, allowing users to choose the appropriate implementation for their needs. The modular design enables code reuse and consistent behavior across targets while allowing for specialized functionality.

---

