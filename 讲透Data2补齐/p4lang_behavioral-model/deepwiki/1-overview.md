<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/behavioral-model · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Doxyfile](Doxyfile)
- [Doxymain.md](Doxymain.md)
- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [VERSION](VERSION)
- [configure.ac](configure.ac)
- [docs/JSON_format.md](docs/JSON_format.md)
- [docs/runtime_CLI.md](docs/runtime_CLI.md)
- [docs/simple_switch.md](docs/simple_switch.md)
- [include/bm/bm_sim/P4Objects.h](include/bm/bm_sim/P4Objects.h)
- [include/bm/bm_sim/parser.h](include/bm/bm_sim/parser.h)
- [include/bm/bm_sim/queueing.h](include/bm/bm_sim/queueing.h)
- [install_deps.sh](install_deps.sh)
- [services/Makefile.am](services/Makefile.am)
- [src/bm_sim/.gitignore](src/bm_sim/.gitignore)
- [src/bm_sim/P4Objects.cpp](src/bm_sim/P4Objects.cpp)
- [src/bm_sim/parser.cpp](src/bm_sim/parser.cpp)
- [src/bm_sim/version.cpp.in](src/bm_sim/version.cpp.in)
- [src/bm_sim/version.h](src/bm_sim/version.h)
- [targets/README.md](targets/README.md)
- [targets/simple_switch/Makefile.am](targets/simple_switch/Makefile.am)
- [tests/Makefile.am](tests/Makefile.am)
- [tests/test_parser.cpp](tests/test_parser.cpp)
- [tests/test_queueing.cpp](tests/test_queueing.cpp)
- [tools/get_version.sh](tools/get_version.sh)

</details>



BMv2 (Behavioral Model version 2) is a software switch implementation that serves as a reference for P4 (Programming Protocol-independent Packet Processors). This overview provides a high-level understanding of BMv2's architecture, components, and operation. For specific features like the simple_switch target, see [Target Implementations](#4).

BMv2 is not designed to be a production-grade software switch, but rather a development and testing tool for P4 data planes. It takes a JSON configuration file generated from a P4 program by a P4 compiler and interprets it to implement the packet processing behavior specified by that program.

## System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        P4Program["P4 Program"]
        CLI["runtime_CLI.py"]
        gRPC["gRPC Client"]
    end
    
    subgraph "Control Plane"
        RuntimeAPI["Runtime API Layer"]
        Thrift["Thrift Server"]
        gRPCServer["gRPC Server"]
        PI["P4Runtime/PI"]
    end
    
    subgraph "Data Plane"
        P4Objects["P4Objects"]
        Parser["Parser"]
        Pipeline["Match-Action Pipeline"]
        Deparser["Deparser"]
        MatchTables["Match Tables"]
        Actions["Actions"]
        Externs["Externs"]
    end
    
    subgraph "Target Implementations"
        SimpleSwitch["SimpleSwitch"]
        PsaSwitch["PSA Switch"]
        SimpleSwitchGrpc["SimpleSwitch gRPC"]
    end
    
    P4Program -->|"compiled to JSON"| P4Objects
    CLI --> Thrift
    gRPC --> gRPCServer
    gRPCServer --> PI
    Thrift --> RuntimeAPI
    PI --> RuntimeAPI
    RuntimeAPI --> P4Objects
    
    P4Objects --> Parser
    P4Objects --> Pipeline
    P4Objects --> Deparser
    P4Objects --> MatchTables
    P4Objects --> Actions
    P4Objects --> Externs
    
    SimpleSwitch --> P4Objects
    PsaSwitch --> P4Objects
    SimpleSwitchGrpc --> SimpleSwitch
    SimpleSwitchGrpc --> gRPCServer
```

Sources: [configure.ac:5-7](), [README.md:5-23](), [src/bm_sim/P4Objects.cpp:22-42]()

## Configuration and Program Loading

BMv2 uses a JSON file to configure its packet processing behavior. This JSON is typically generated from a P4 program by a P4 compiler like p4c. The JSON format includes definitions for:

- Header types and instances
- Parser states and transitions
- Match-action tables
- Action functions
- Control flow
- Extern objects

The `P4Objects` class serves as the central registry and parser for the JSON configuration. It initializes all components based on this configuration.

Sources: [README.md:149-154](), [docs/JSON_format.md:1-10](), [src/bm_sim/P4Objects.cpp:618-625]()

## Packet Processing Pipeline

```mermaid
graph LR
    subgraph "Packet Processing Pipeline"
        Packet["Packet"] --> Parser
        Parser -->|"extracts headers"| PHV["Packet Header Vector"]
        PHV -->|"input to"| Pipeline["Match-Action Pipeline"]
        Pipeline -->|"contains"| Tables["Match Tables"]
        Pipeline -->|"contains"| Actions["Actions"]
        Tables -->|"match-action"| Actions
        Actions -->|"modify"| PHV
        PHV -->|"input to"| Deparser
        Deparser -->|"reconstructs packet"| OutputPacket["Output Packet"]
    end
    
    subgraph "Configuration"
        JSON["JSON Config"] --> P4Objects
        P4Objects -->|"configures"| Parser
        P4Objects -->|"configures"| Tables
        P4Objects -->|"configures"| Actions
        P4Objects -->|"configures"| Deparser
    end
```

### Parser

The parser is responsible for:
- Extracting headers from incoming packets
- Populating the Packet Header Vector (PHV)
- Following a state machine defined in the P4 program

It supports various operations like header extraction, field setting, and conditional state transitions.

Sources: [src/bm_sim/parser.cpp:20-31](), [include/bm/bm_sim/parser.h:20-45](), [tests/test_parser.cpp:21-29]()

### Match-Action Tables

Tables perform lookups on packet fields and execute corresponding actions:
- Exact match: Hash-based lookup
- Ternary match: TCAM-like lookup with masks
- LPM (Longest Prefix Match): IP-like forwarding
- Range: Matching ranges of values

Tables can directly execute actions or use action profiles/selectors for indirect action execution.

Sources: [docs/simple_switch.md:440-479](), [src/bm_sim/P4Objects.cpp:139-219]()

### Actions

Actions are sequences of primitive operations that:
- Modify packet headers
- Update metadata
- Set control flow decisions
- Interact with externs (counters, meters, registers)

Sources: [src/bm_sim/P4Objects.cpp:295-325](), [src/bm_sim/P4Objects.cpp:326-466]()

### Deparser

The deparser reassembles processed packets by:
- Serializing modified headers back into a byte stream
- Following the header order specified in the program

Sources: [docs/simple_switch.md:394-404]()

## Target Implementations

```mermaid
classDiagram
    class Switch {
        +init_objects()
        +receive(port, packet)
        +transmit_fn
        +start()
        +swap_configs()
    }
    
    class SimpleSwitch {
        +ingress_pipeline
        +egress_pipeline
        +pre
        +process_packet()
    }
    
    class PSASwitch {
        +parser
        +ingress
        +egress
        +deparser
    }
    
    class SimpleSwitchGrpc {
        +P4Runtime service
        +gNMI service
    }
    
    Switch <|-- SimpleSwitch
    Switch <|-- PSASwitch
    SimpleSwitch <|-- SimpleSwitchGrpc
```

BMv2 provides several target implementations:

- **SimpleSwitch**: The standard target implementing a two-pipeline switch architecture with ingress and egress processing, including multicast, mirroring, and packet queueing.
- **PSA Switch**: Implementation of the Portable Switch Architecture specification.
- **SimpleSwitch gRPC**: Extends SimpleSwitch with gRPC support and implements the P4Runtime API.

Each target provides a different architecture and set of capabilities, allowing users to choose the appropriate model for their needs.

Sources: [targets/README.md:7-63](), [docs/simple_switch.md:25-53](), [targets/simple_switch/Makefile.am:21-38]()

## Building and Testing

BMv2 can be built from source using the standard autotools workflow:

```
./autogen.sh
./configure
make
make install
```

Dependencies include:
- C++17 compiler
- Thrift
- Protocol Buffers (for P4Runtime)
- Boost libraries
- Nanomsg
- Various other libraries specified in `install_deps.sh`

The project includes comprehensive unit tests and integration tests.

Sources: [README.md:116-129](), [install_deps.sh:1-36](), [configure.ac:123-130](), [tests/Makefile.am:35-74]()

## Runtime Interfaces

BMv2 provides multiple interfaces for runtime control:

- **Thrift-based CLI**: Traditional interface for table management, counter/register access
- **P4Runtime API**: Modern gRPC-based interface for P4 program-independent control
- **Nanomsg event logger**: For debugging and monitoring packet processing

These interfaces allow controllers to modify table entries, read counters and registers, and manage multicast groups.

Sources: [README.md:182-206](), [docs/runtime_CLI.md:1-24](), [docs/simple_switch.md:29-54]()

## Memory and Packet Management

BMv2 uses:
- **Packet Header Vector (PHV)**: Central data structure storing all header fields
- **Packet Buffer**: Manages packet data between processing stages
- **Queue Management**: Supports multiple queues with priority and rate limiting

Priority queuing and rate limiting are implemented through the `QueueingLogic` classes.

Sources: [include/bm/bm_sim/queueing.h:56-93](), [tests/test_queueing.cpp:35-49]()

## Version Management

BMv2's version is managed through:
- Major version for breaking changes
- Minor version for backward-compatible changes
- Build version for tracking specific builds

Current version information is maintained in the `VERSION` file.

Sources: [VERSION:1](), [tools/get_version.sh:23-47](), [src/bm_sim/version.cpp.in:24-27]()

---

