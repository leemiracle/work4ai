# Page: Overview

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

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Doxyfile](Doxyfile)
- [Doxymain.md](Doxymain.md)
- [docs/JSON_format.md](docs/JSON_format.md)
- [docs/runtime_CLI.md](docs/runtime_CLI.md)
- [docs/simple_switch.md](docs/simple_switch.md)
- [include/bm/bm_sim/P4Objects.h](include/bm/bm_sim/P4Objects.h)
- [include/bm/bm_sim/data.h](include/bm/bm_sim/data.h)
- [include/bm/bm_sim/deparser.h](include/bm/bm_sim/deparser.h)
- [include/bm/bm_sim/expressions.h](include/bm/bm_sim/expressions.h)
- [include/bm/bm_sim/parser.h](include/bm/bm_sim/parser.h)
- [include/bm/bm_sim/queueing.h](include/bm/bm_sim/queueing.h)
- [src/bm_sim/P4Objects.cpp](src/bm_sim/P4Objects.cpp)
- [src/bm_sim/deparser.cpp](src/bm_sim/deparser.cpp)
- [src/bm_sim/expressions.cpp](src/bm_sim/expressions.cpp)
- [src/bm_sim/parser.cpp](src/bm_sim/parser.cpp)
- [targets/README.md](targets/README.md)
- [tests/Makefile.am](tests/Makefile.am)
- [tests/test_conditionals.cpp](tests/test_conditionals.cpp)
- [tests/test_data.cpp](tests/test_data.cpp)
- [tests/test_expressions.cpp](tests/test_expressions.cpp)
- [tests/test_parser.cpp](tests/test_parser.cpp)
- [tests/test_queueing.cpp](tests/test_queueing.cpp)

</details>



This page covers the fundamental concepts of P4 and the behavioral model (bmv2) implementation. It provides an overview of the key components, data structures, and processing flow that make up the bmv2 architecture. For specific target implementations like SimpleSwitch, see [Target Implementations](#4).

## P4 and bmv2 Overview

bmv2 (Behavioral Model version 2) is a software switch implementation that serves as a reference for P4 (Programming Protocol-independent Packet Processors). P4 is a domain-specific language for programming packet processors, allowing developers to define how packets should be processed in a network device.

```mermaid
graph TB
    subgraph "P4 Program Development"
        P4Code["P4 Program (.p4)"]
        P4Compiler["P4 Compiler (p4c)"]
        JSONConfig["JSON Configuration"]
        P4Code --> P4Compiler
        P4Compiler --> JSONConfig
    end
    
    subgraph "bmv2 Runtime"
        JSONConfig --> P4Objects
        CLI["Runtime CLI"] --> ThriftAPI
        GRPCClient["gRPC Client"] --> P4Runtime
        ThriftAPI --> RuntimeAPI
        P4Runtime --> RuntimeAPI
        RuntimeAPI --> P4Objects
        P4Objects --> PacketProcessing
    end
    
    subgraph "Packet Processing"
        PacketProcessing["Packet Processing Pipeline"]
        Parser --> MatchAction
        MatchAction --> Deparser
        PacketProcessing --> Parser
    end
```

Sources: [src/bm_sim/P4Objects.cpp:22-135](), [docs/simple_switch.md:1-50](), [include/bm/bm_sim/P4Objects.h:21-80]()

bmv2 uses a JSON configuration file generated by the P4 compiler, which defines the behavior of the switch. The P4Objects class serves as the central registry that parses this configuration and initializes all P4 program components.

## Core Abstractions

### P4 Program Representation

```mermaid
graph TD
    subgraph "P4Objects Components"
        P4Objects["P4Objects"] --> Headers["Headers"]
        P4Objects --> HeaderTypes["Header Types"]
        P4Objects --> Parsers["Parsers"]
        P4Objects --> Actions["Actions"]
        P4Objects --> Tables["Match-Action Tables"]
        P4Objects --> Pipelines["Pipelines"]
        P4Objects --> Deparsers["Deparsers"]
        P4Objects --> Calculators["Calculations/Checksums"]
        P4Objects --> Externs["Extern Objects"]
    end
```

Sources: [include/bm/bm_sim/P4Objects.h:395-550](), [src/bm_sim/P4Objects.cpp:600-900]()

The P4Objects class is the central registry that maintains all components defined in a P4 program:
- **HeaderType**: Defines the structure of packet headers with fields
- **Header**: Instances of header types that can be valid or invalid
- **Parser**: Defines how to extract headers from incoming packets
- **Action**: Functions that can be applied to packets
- **Table**: Maps packet fields to actions based on match criteria
- **Pipeline**: Sequences of match-action tables
- **Deparser**: Defines how to reassemble headers back into packets

### Packet Header Vector (PHV)

The PHV (Packet Header Vector) is a key abstraction that represents all the header fields of a packet during processing.

```mermaid
graph TD
    subgraph "Packet Header Vector (PHV)"
        PHV["PHV"] --> Header1["Header 1"]
        PHV --> Header2["Header 2"]
        PHV --> HeaderN["Header N"]
        
        Header1 --> Field1_1["Field 1.1"]
        Header1 --> Field1_2["Field 1.2"]
        Header2 --> Field2_1["Field 2.1"]
        Header2 --> Field2_2["Field 2.2"]
    end
    
    subgraph "PHV Factory"
        PHVFactory["PHV Factory"] --> PHV
    end
```

Sources: [include/bm/bm_sim/phv.h](), [tests/test_phv.cpp]()

Each Packet object contains a PHV, which stores all header instances and their fields. The PHV is created by a PHVFactory, which is configured according to the P4 program.

### Data and Expressions

bmv2 uses the Data class to represent values that can be manipulated during packet processing.

```mermaid
graph TD
    subgraph "Data Representation"
        Data["Data Class"] --> Field["Field"]
        Data --> Register["Register"]
        Expressions["Expression System"] --> ArithExp["Arithmetic Expressions"]
        Expressions --> BoolExp["Boolean Expressions"]
        Expressions --> Data
    end
```

Sources: [include/bm/bm_sim/data.h:42-59](), [tests/test_data.cpp](), [include/bm/bm_sim/expressions.h:42-73](), [tests/test_expressions.cpp](), [tests/test_conditionals.cpp:33-181]()

- **Data**: Base class for representing values of arbitrary size
- **Expressions**: System for evaluating arithmetic and boolean expressions
- **Field**: Represents a field in a header, derived from Data
- **Register**: Stateful storage, also derived from Data

## Packet Processing Pipeline

The packet processing pipeline in bmv2 follows the P4 architecture model:

```mermaid
graph LR
    Packet["Incoming Packet"] --> Parser["Parser"]
    Parser --> MatchAction["Match-Action Pipeline"]
    MatchAction --> Deparser["Deparser"]
    Deparser --> OutputPacket["Outgoing Packet"]
    
    subgraph "Parser"
        ParseState1["Parse State 1"] --> ParseState2["Parse State 2"]
        ParseState2 --> ParseStateN["Parse State N"]
    end
    
    subgraph "Match-Action Pipeline"
        Table1["Table 1"] --> Table2["Table 2"]
        Table2 --> TableN["Table N"]
    end
```

Sources: [include/bm/bm_sim/parser.h:323-346](), [src/bm_sim/parser.cpp:283-386](), [tests/test_parser.cpp:70-103](), [docs/simple_switch.md:245-366]()

### Parser

The Parser extracts headers from the incoming packet based on a state machine:

```mermaid
graph TD
    subgraph "Parser Components"
        Parser["Parser Class"] --> ParseStates["Parse States"]
        ParseStates --> Extracts["Extract Operations"]
        ParseStates --> Transitions["State Transitions"]
        ParseSwitchKey["Parse Switch Key"] --> Transitions
    end
```

Sources: [include/bm/bm_sim/parser.h:140-231](), [src/bm_sim/parser.cpp:282-386](), [tests/test_parser.cpp:97-193]()

- **Parser**: Orchestrates the packet parsing process
- **ParseState**: Represents a state in the parsing state machine
- **Extract**: Operation to extract a header from the packet
- **ParseSwitchKey**: Defines how to transition between states based on packet data

### Match-Action Tables

Tables map packet fields to actions based on different matching algorithms:

```mermaid
graph TD
    subgraph "Table Components"
        MatchTableAbstract["MatchTableAbstract"] --> ExactTable["Exact Match Table"]
        MatchTableAbstract --> TernaryTable["Ternary Match Table"]
        MatchTableAbstract --> LPMTable["LPM Match Table"]
        MatchTableAbstract --> RangeTable["Range Match Table"]
        
        MatchTableAbstract --> ActionFn["Action Functions"]
        ActionFn --> ActionPrimitive["Action Primitives"]
    end
```

Sources: [docs/simple_switch.md:440-527](), [docs/JSON_format.md:443-482]()

- **MatchTableAbstract**: Base class for all table types
- **ExactTable**: Exact match tables using hash tables
- **TernaryTable**: Ternary match tables with wildcards and priorities
- **LPMTable**: Longest Prefix Match tables
- **RangeTable**: Range match tables
- **ActionFn**: Container for a sequence of primitive operations
- **ActionPrimitive**: Atomic operations on packet data

### Match Types

bmv2 supports several match types in tables:

| Match Type | Description | Implementation |
|------------|-------------|----------------|
| `exact` | Exact match on field value | Hash table |
| `lpm` | Longest Prefix Match | Prefix trie |
| `ternary` | Match with wildcards | Linear search with priorities |
| `range` | Match on value ranges | Linear search with priorities |
| `optional` | Field may be valid or not | Treated as ternary |
| `selector` | Used with action selectors | Based on selection algorithm |

Sources: [docs/simple_switch.md:440-482](), [docs/JSON_format.md:443-482]()

### Deparser

The Deparser reassembles packet headers after processing:

```mermaid
graph TD
    subgraph "Deparser Components"
        Deparser["Deparser Class"] --> OrderedHeaders["Ordered Header List"]
        Deparser --> EmitLogic["Emit Logic"]
    end
```

Sources: [src/bm_sim/deparser.cpp:34-67]()

- **Deparser**: Orchestrates the packet deparsing process
- **Ordered Headers**: List of headers in serialization order
- **Emit Logic**: Operations to write headers back to the packet

## Control Plane Interfaces

bmv2 provides several interfaces for the control plane to interact with the data plane:

```mermaid
graph TB
    subgraph "Control Plane Interfaces"
        RuntimeCLI["Runtime CLI"] --> ThriftAPI["Thrift API"]
        P4RuntimeAPI["P4Runtime API"] --> gRPCServer["gRPC Server"]
        ThriftAPI --> TableOperations["Table Operations"]
        gRPCServer --> TableOperations
        TableOperations --> SetDefault["Set Default Action"]
        TableOperations --> AddEntry["Add Table Entry"]
        TableOperations --> ModifyEntry["Modify Entry"]
        TableOperations --> DeleteEntry["Delete Entry"]
    end
```

Sources: [docs/runtime_CLI.md:25-180]()

- **Runtime CLI**: Command-line interface for manual control
- **Thrift API**: RPC interface for programmatic control
- **P4Runtime API**: Standard API for P4 program manipulation
- **Table Operations**: Adding, modifying, and deleting entries

## Packet Queuing and Scheduling

bmv2 includes components for packet queuing between processing stages:

```mermaid
graph TD
    subgraph "Queuing System"
        QueueingLogic["QueueingLogic"] --> StandardQueue["Standard Queues"]
        QueueingLogic --> RateLimitedQueue["Rate-Limited Queues"]
        QueueingLogic --> PriorityQueue["Priority Queues"]
    end
```

Sources: [include/bm/bm_sim/queueing.h:63-85](), [tests/test_queueing.cpp:55-145]()

- **QueueingLogic**: Base class for different queuing implementations
- **Rate-Limited Queues**: Queues with rate-limiting functionality
- **Priority Queues**: Queues that process packets based on priority

## Stateful Elements

bmv2 supports several stateful elements that can maintain state across packets:

```mermaid
graph TD
    subgraph "Stateful Elements"
        Counters["Counters"] --> ByteCounters["Byte Counters"]
        Counters --> PacketCounters["Packet Counters"]
        Meters["Meters"] --> ColorMarking["Color Marking"]
        Registers["Registers"] --> Stateful["Stateful Memory"]
    end
```

Sources: [docs/JSON_format.md:404-442]()

- **Counters**: Count bytes and packets
- **Meters**: Measure and mark packet rates
- **Registers**: Arrays of stateful memory cells

## Target Implementations

bmv2 supports different target implementations:

| Target | Description |
|--------|-------------|
| `simple_switch` | Standard P4 switch target with v1model architecture |
| `psa_switch` | Portable Switch Architecture implementation |
| `simple_router` | Simple L3 router implementation |
| `simple_switch_grpc` | SimpleSwitch with gRPC support |

Sources: [docs/simple_switch.md:1-23](), [targets/README.md:8-34]()

The `simple_switch` target is the most commonly used, implementing the v1model architecture which includes a parser, ingress pipeline, traffic manager, egress pipeline, and deparser.

## The JSON Configuration Format

P4 programs are compiled to a JSON configuration file that bmv2 loads:

```mermaid
graph TD
    subgraph "JSON Configuration"
        HeaderTypes["header_types"] --> Headers["headers"]
        Headers --> Parsers["parsers"]
        Parsers --> Tables["tables"]
        Tables --> Actions["actions"]
        Actions --> Pipelines["pipelines"]
        Pipelines --> Deparsers["deparsers"]
    end
```

Sources: [docs/JSON_format.md:10-26](), [docs/JSON_format.md:139-150]()

The JSON configuration includes all elements defined in the P4 program, such as header types, headers, parsers, tables, actions, and pipelines.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/JSON_format.md](docs/JSON_format.md)
- [include/bm/bm_sim/P4Objects.h](include/bm/bm_sim/P4Objects.h)
- [include/bm/bm_sim/dev_mgr.h](include/bm/bm_sim/dev_mgr.h)
- [include/bm/bm_sim/logger.h](include/bm/bm_sim/logger.h)
- [include/bm/bm_sim/options_parse.h](include/bm/bm_sim/options_parse.h)
- [include/bm/bm_sim/parser.h](include/bm/bm_sim/parser.h)
- [src/BMI/BMI/bmi_port.h](src/BMI/BMI/bmi_port.h)
- [src/BMI/bmi_port.c](src/BMI/bmi_port.c)
- [src/bm_sim/P4Objects.cpp](src/bm_sim/P4Objects.cpp)
- [src/bm_sim/dev_mgr.cpp](src/bm_sim/dev_mgr.cpp)
- [src/bm_sim/dev_mgr_bmi.cpp](src/bm_sim/dev_mgr_bmi.cpp)
- [src/bm_sim/logger.cpp](src/bm_sim/logger.cpp)
- [src/bm_sim/options_parse.cpp](src/bm_sim/options_parse.cpp)
- [src/bm_sim/parser.cpp](src/bm_sim/parser.cpp)
- [src/bm_sim/switch.cpp](src/bm_sim/switch.cpp)
- [tests/Makefile.am](tests/Makefile.am)
- [tests/bmi_stubs.c](tests/bmi_stubs.c)
- [tests/test_p4objects.cpp](tests/test_p4objects.cpp)
- [tests/test_parser.cpp](tests/test_parser.cpp)
- [tests/test_switch.cpp](tests/test_switch.cpp)

</details>



This page describes the central components of bmv2 (Behavioral Model version 2) and their relationships. The core architecture provides the foundation for a software implementation of a P4 programmable switch, managing configuration loading, packet processing, and device interaction.

For more specific information about match-action tables implementation, see [Match-Action Tables](#3), and for details on packet processing flow, see [Packet Processing Pipeline](#6.2).

## System Overview

BMv2 consists of several key components that work together to implement a P4 switch:

```mermaid
graph TB
    subgraph "Configuration"
        P4Program["P4 Program (JSON)"]
    end
    
    subgraph "Core Components"
        P4Objects["P4Objects"]
        Switch["Switch/SwitchWContexts"]
        Parser["Parser"]
        Pipeline["Match-Action Pipeline"]
        Deparser["Deparser"]
        DevMgr["Device Manager"]
    end
    
    P4Program --> P4Objects
    Switch -- "manages" --> P4Objects
    Switch -- "port I/O" --> DevMgr
    
    P4Objects -- "creates" --> Parser
    P4Objects -- "creates" --> Pipeline
    P4Objects -- "creates" --> Deparser
    
    DevMgr -- "ingress packet" --> Parser
    Parser -- "parsed packet" --> Pipeline
    Pipeline -- "processed packet" --> Deparser
    Deparser -- "egress packet" --> DevMgr
```

The packet processing flow is as follows:

1. A packet arrives at a port managed by the Device Manager
2. The Device Manager passes the packet to the Switch
3. The Switch passes the packet to the Parser, which extracts headers according to the P4 program
4. The parsed packet is processed by the Match-Action Pipeline, which applies match-action tables
5. The processed packet is passed to the Deparser, which reconstructs the packet for transmission
6. The reconstructed packet is sent to the Device Manager for transmission

Sources: [src/bm_sim/switch.cpp](). [include/bm/bm_sim/P4Objects.h](). [include/bm/bm_sim/parser.h]().

## Key Classes and Their Relationships

The following diagram shows the key classes in bmv2's core architecture:

```mermaid
classDiagram
    class P4Objects {
        +init_objects(istream*)
        +reset_state()
        +get_parser(string)
        +get_deparser(string)
        +get_pipeline(string)
        +get_match_action_table(string)
        +get_action(string, string)
        -PHVFactory phv_factory
    }
    
    class Switch {
        +init_objects(string)
        +receive(port_t, char*, int)
        +start_and_return()
        -PHVSourceIface* phv_source
        -DevMgr dev_mgr
    }
    
    class SwitchWContexts {
        +vector~Context~ contexts
        +init_objects(string)
        +receive(port_t, char*, int)
        +swap_configs()
    }
    
    class Parser {
        +parse(Packet*)
        -ParseState* init_state
    }
    
    class Deparser {
        +deparse(Packet*)
        -vector~header_id_t~ headers
    }
    
    class DevMgrIface {
        <<interface>>
        +port_add(string, port_t)
        +port_remove(port_t)
        +transmit_fn(port_t, char*, int)
        +start()
        +set_packet_handler(PacketHandler, void*)
    }
    
    Switch <|-- SwitchWContexts : extends
    Switch --> P4Objects : uses
    Switch --> DevMgrIface : uses
    P4Objects --> Parser : creates
    P4Objects --> Deparser : creates
```

Sources: [include/bm/bm_sim/switch.h](). [include/bm/bm_sim/P4Objects.h](). [include/bm/bm_sim/dev_mgr.h]().

## P4Objects: The Configuration Repository

The `P4Objects` class is the central repository for all P4 program objects. It parses the JSON configuration file (produced by a P4 compiler) and creates all objects needed to execute the P4 program:

### Primary Responsibilities

- Parse JSON configuration file
- Initialize header types, headers, and header stacks
- Create parsers and parse states
- Build match-action tables and actions
- Construct control flow pipelines
- Provide access to all created objects

The initialization sequence in `P4Objects::init_objects()` follows a specific order to handle dependencies:

```mermaid
graph TD
    init["init_objects()"] --> enums["init_enums()"]
    enums --> headerTypes["init_header_types()"]
    headerTypes --> headers["init_headers()"]
    headers --> headerStacks["init_header_stacks()"]
    headerStacks --> unions["init_header_unions()"]
    unions --> extern["init_extern_instances()"]
    extern --> parsers["init_parsers()"]
    parsers --> tables["init_tables()"]
    tables --> actions["init_actions()"]
    actions --> pipelines["init_pipelines()"]
    pipelines --> calculations["init_calculations()"]
    calculations --> checksums["init_checksums()"]
    checksums --> learn["init_learn_lists()"]
```

Sources: [src/bm_sim/P4Objects.cpp:101-618](). [include/bm/bm_sim/P4Objects.h:95-107]().

## Switch and SwitchWContexts

The `Switch` class is the main class that encapsulates the entire switch functionality. It manages P4Objects and handles packet processing.

### Switch Base Class

Key methods include:
- `init_objects(string)`: Initializes the switch with a P4 configuration
- `receive(port_t, char*, int)`: Processes a received packet
- `start_and_return()`: Starts the switch and returns immediately

### Multi-Context Support with SwitchWContexts

The `SwitchWContexts` class extends `Switch` to support multiple contexts, allowing dynamic configuration swapping:

```mermaid
graph TD
    SwitchWContexts --> Ctx0["Context 0"]
    SwitchWContexts --> Ctx1["Context 1"]
    SwitchWContexts --> CtxN["Context N"]
    
    Ctx0 --> P4Objects0["P4Objects 0"]
    Ctx1 --> P4Objects1["P4Objects 1"]
    CtxN --> P4ObjectsN["P4Objects N"]
```

It provides crucial functionality:
- `load_new_config()`: Loads a new configuration without disrupting current processing
- `swap_configs()`: Swaps to a new P4 configuration
- `reset_state()`: Resets the state of all contexts

Sources: [src/bm_sim/switch.cpp:56-596](). [include/bm/bm_sim/switch.h]().

## Packet Processing Flow in Detail

The following diagram illustrates the packet processing flow:

```mermaid
graph LR
    Ingress["Ingress Port"] --> DevMgr
    DevMgr --> Switch
    Switch --> Packet["Create Packet"]
    Packet --> PHV["Create PHV"]
    PHV --> Parser
    Parser --> Pipeline
    Pipeline --> Deparser
    Deparser --> Switch
    Switch --> DevMgr
    DevMgr --> Egress["Egress Port"]
    
    subgraph "Packet Processing"
        Packet
        PHV
        Parser
        Pipeline
        Deparser
    end
```

1. When a packet arrives, `DevMgr` receives it and calls `Switch::receive()`
2. `Switch` creates a new `Packet` object with a fresh PHV (Packet Header Vector)
3. The packet is passed to `Parser`, which extracts headers into the PHV
4. The packet is processed by the match-action pipeline
5. `Deparser` reconstructs the packet with any modifications
6. `DevMgr` transmits the packet on the appropriate egress port

Sources: [src/bm_sim/parser.cpp](). [src/bm_sim/switch.cpp:68-73]().

## Parser Architecture

The Parser extracts headers from packets according to the parser definition in the P4 program:

```mermaid
classDiagram
    class Parser {
        +parse(Packet*)
        -ParseState* init_state
    }
    
    class ParseState {
        +operate(Packet*, const char*, size_t*)
        +next_state(const Packet*, const char*, size_t*)
        -vector~ParserOp*~ parser_ops
        -ParseSwitchKeyBuilder key_builder
    }
    
    class ParserOp {
        <<interface>>
        +operator()(Packet*, const char*, size_t*)
    }
    
    class ParserOpExtract {
        +operator()(Packet*, const char*, size_t*)
        -header_id_t header
    }
    
    Parser --> ParseState : init_state
    ParseState --> ParserOp : has operations
    ParserOp <|-- ParserOpExtract : implements
```

Sources: [include/bm/bm_sim/parser.h:20-389](). [src/bm_sim/parser.cpp:42-134]().

## Device Management

The `DevMgrIface` interface provides methods for port management and packet I/O:

```mermaid
classDiagram
    class DevMgrIface {
        <<interface>>
        +port_add(string, port_t)
        +port_remove(port_t)
        +transmit_fn(port_t, char*, int)
        +start()
        +set_packet_handler(PacketHandler, void*)
    }
    
    class BmiDevMgrImp {
        +port_add(string, port_t)
        +port_remove(port_t)
        +transmit_fn(port_t, char*, int)
    }
    
    class FilesDevMgrImp {
        +port_add(string, port_t)
        +port_remove(port_t)
        +transmit_fn(port_t, char*, int)
    }
    
    DevMgrIface <|-- BmiDevMgrImp : implements
    DevMgrIface <|-- FilesDevMgrImp : implements
```

Multiple implementations are available:
- `BmiDevMgrImp`: Uses the BMI library (a wrapper around network interfaces)
- `FilesDevMgrImp`: Reads/writes packets from/to PCAP files
- `PacketInDevMgrImp`: Uses a nanomsg socket for packet I/O

Sources: [include/bm/bm_sim/dev_mgr.h:50-287](). [src/bm_sim/dev_mgr.cpp](). [src/BMI/bmi_port.c]().

## Runtime Configuration

Runtime configuration is handled by the `OptionsParser` class, which parses command-line options and configures the switch:

```mermaid
graph TD
    CommandLine["Command-Line Arguments"] --> OptionsParser
    OptionsParser --> ConfigFile["Config File Path"]
    OptionsParser --> Interfaces["Interface List"]
    OptionsParser --> ThriftPort["Thrift Port"]
    OptionsParser --> DeviceID["Device ID"]
    OptionsParser --> LogLevel["Log Level"]
    OptionsParser --> DevMgrOptions["Device Manager Options"]
    
    ConfigFile --> Switch["SwitchWContexts::init_objects()"]
    Interfaces --> DevMgr["port_add()"]
    DeviceID --> Switch
    LogLevel --> Logger
    DevMgrOptions --> DevMgr["set_dev_mgr_*()"]
```

The main command-line options include:
- `--interface` or `-i`: Specifies network interfaces
- `--pcap`: Enables packet capture
- `--thrift-port`: Sets the Thrift control plane port
- `--device-id`: Sets the device ID
- `--log-level` or `-L`: Sets logging verbosity
- `--config-file`: Specifies the P4 JSON config path

Sources: [include/bm/bm_sim/options_parse.h:60-101](). [src/bm_sim/options_parse.cpp:84-293]().

## Configuration and State Management

### JSON Configuration Format

The P4 program is compiled to a JSON configuration file with a specific format:

```
{
  "__meta__": { "version": [2, 24] },
  "header_types": [...],
  "headers": [...],
  "parsers": [...],
  "deparsers": [...],
  "meter_arrays": [...],
  "actions": [...],
  "pipelines": [...],
  ...
}
```

This JSON file is parsed by `P4Objects::init_objects()` to create all necessary components.

### Dynamic Configuration Swapping

The `SwitchWContexts` class supports dynamic swapping of configurations through the following process:

1. `load_new_config()`: Loads a new configuration into all contexts
2. `swap_configs()`: Performs the actual swap when it's safe
3. Future packets are processed using the new configuration

Sources: [docs/JSON_format.md:1-40](). [src/bm_sim/switch.cpp:341-374]().

## Table of Key Classes and Descriptions

| Class | Description | Key Methods |
|-------|-------------|-------------|
| `P4Objects` | Central repository for P4 program configuration | `init_objects()`, `get_parser()`, `get_table()` |
| `Switch` | Base class for switch implementation | `receive()`, `start_and_return()` |
| `SwitchWContexts` | Multi-context switch implementation | `swap_configs()`, `load_new_config()` |
| `Parser` | Extracts headers from packets | `parse()` |
| `Deparser` | Reconstructs packets after processing | `deparse()` |
| `MatchTableAbstract` | Base class for match tables | `apply_action()`, `lookup()` |
| `DevMgrIface` | Interface for device management | `port_add()`, `transmit_fn()` |
| `OptionsParser` | Parses command-line options | `parse()` |

## Summary

The bmv2 core architecture provides a flexible and extensible foundation for implementing P4 switches. Key features include:

- JSON configuration loading and parsing
- Multi-context support for dynamic configuration swapping
- Modular device management with multiple implementations
- Flexible packet processing pipeline with parser and match-action tables
- Comprehensive command-line configuration options

This architecture enables bmv2 to function as a reference implementation for P4 programs, supporting a wide variety of P4 features and use cases.

---

# Page: P4Objects and Configuration

# P4Objects and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/JSON_format.md](docs/JSON_format.md)
- [include/bm/bm_sim/P4Objects.h](include/bm/bm_sim/P4Objects.h)
- [include/bm/bm_sim/parser.h](include/bm/bm_sim/parser.h)
- [src/bm_sim/P4Objects.cpp](src/bm_sim/P4Objects.cpp)
- [src/bm_sim/parser.cpp](src/bm_sim/parser.cpp)
- [tests/Makefile.am](tests/Makefile.am)
- [tests/test_p4objects.cpp](tests/test_p4objects.cpp)
- [tests/test_parser.cpp](tests/test_parser.cpp)

</details>



This page documents the P4Objects class and its configuration process in the BMv2 (Behavioral Model v2) system. P4Objects serves as the central registry for all components defined in a P4 program, handling initialization of these components from a JSON configuration file. For information about specific pipeline implementations built on this foundation, see [Target Implementations](#4).

## Purpose of P4Objects

The P4Objects class serves several critical functions in the BMv2 architecture:

1. Parses JSON configuration files generated from P4 programs
2. Initializes all P4 program components (headers, parsers, tables, actions, etc.)
3. Provides accessor methods to retrieve these components during runtime
4. Manages the relationships between different components
5. Ensures proper configuration validation

```mermaid
graph TD
    subgraph "P4Objects Responsibilities"
        JSON["JSON Parser"] --> Registry["Central Registry"]
        Registry --> ObjectCreation["Object Creation/Initialization"]
        Registry --> AccessMethods["Component Access Methods"]
        Registry --> ErrorHandling["Configuration Validation"]
    end
```
Sources: [src/bm_sim/P4Objects.cpp:121-475](), [include/bm/bm_sim/P4Objects.h:95-110]()

## JSON Configuration Format

BMv2 uses a JSON-based configuration format to represent P4 programs. The P4 compiler generates this JSON, and the P4Objects class parses it to initialize the switch components.

### JSON Version

The P4Objects system checks for JSON version compatibility. The current version described in the documentation is 2.24, with a required major version of 2.

```mermaid
graph LR
    subgraph "JSON Configuration Structure"
        Root["JSON Root"] --> Meta["__meta__"]
        Root --> Headers["headers[]"]
        Root --> HeaderTypes["header_types[]"]
        Root --> Parsers["parsers[]"]
        Root --> Actions["actions[]"]
        Root --> Tables["tables[]"]
        Root --> Pipelines["pipelines[]"]
        Root --> Calculations["calculations[]"]
        Root --> ConfigOptions["config_options"]
        Meta --> Version["version: [major, minor]"]
    end
```
Sources: [docs/JSON_format.md:11-22](), [src/bm_sim/P4Objects.cpp:46-53](), [src/bm_sim/P4Objects.cpp:535-560]()

### Validation Process

The P4Objects class performs several validation steps during initialization:

1. Verifies JSON version compatibility
2. Checks for duplicate IDs across objects of the same type
3. Validates references between objects
4. Ensures required fields are present

Sources: [src/bm_sim/P4Objects.cpp:535-560](), [src/bm_sim/P4Objects.cpp:562-579]()

## Initialization Process

The initialization of P4Objects follows a specific sequence to ensure dependencies between components are properly resolved.

```mermaid
sequenceDiagram
    participant User as Client Code
    participant P4Obj as P4Objects
    participant Factory as PHVFactory
    
    User->>P4Obj: init_objects(JSON)
    Note over P4Obj: Parse configuration options
    P4Obj->>P4Obj: init_enums()
    P4Obj->>P4Obj: init_header_types()
    P4Obj->>P4Obj: init_headers()
    P4Obj->>P4Obj: init_header_stacks()
    P4Obj->>P4Obj: init_header_unions()
    P4Obj->>P4Obj: init_header_union_stacks()
    P4Obj->>P4Obj: init_extern_instances()
    P4Obj->>P4Obj: init_parse_vsets()
    P4Obj->>P4Obj: init_errors()
    P4Obj->>P4Obj: init_parsers()
    P4Obj->>P4Obj: init_deparsers()
    P4Obj->>P4Obj: init_calculations()
    P4Obj->>P4Obj: init_counter_arrays()
    P4Obj->>P4Obj: init_meter_arrays()
    P4Obj->>P4Obj: init_register_arrays()
    P4Obj->>P4Obj: init_actions()
    P4Obj->>P4Obj: init_pipelines()
    P4Obj->>P4Obj: init_checksums()
    P4Obj->>P4Obj: init_learn_lists()
    P4Obj->>P4Obj: init_field_lists()
    P4Obj->>Factory: Register PHV components
    User-->>P4Obj: 0 (success) or error code
```
Sources: [src/bm_sim/P4Objects.cpp:618-890](), [include/bm/bm_sim/P4Objects.h:365-389]()

## Key Components

P4Objects manages a diverse set of components that collectively define the behavior of a P4 program. These components are stored in various data structures within the P4Objects class and can be accessed through getter methods.

```mermaid
classDiagram
    class P4Objects {
        +init_objects(istream, factory)
        +get_phv_factory()
        +get_pipeline(name)
        +get_parser(name)
        +get_deparser(name)
        +get_action(table, action)
        +get_match_action_table(name)
        +get_extern_instance(name)
        -header_types_map
        -match_action_tables_map
        -actions_map
        -parsers
        -deparsers
        -pipelines_map
        -calculations
        -extern_instances
        -config_options
    }
    
    P4Objects --> PHVFactory: creates
    P4Objects --> HeaderType: manages
    P4Objects --> Parser: manages
    P4Objects --> Deparser: manages
    P4Objects --> ActionFn: manages
    P4Objects --> MatchActionTable: manages
    P4Objects --> Pipeline: manages
    P4Objects --> ExternType: manages
    P4Objects --> Counter: manages
    P4Objects --> Meter: manages
    P4Objects --> Register: manages
```
Sources: [include/bm/bm_sim/P4Objects.h:111-260](), [include/bm/bm_sim/P4Objects.h:403-530]()

### Headers and Header Types

Headers and header types define the structure of packet data in a P4 program. P4Objects initializes these structures and makes them available to the PHV (Packet Header Vector) factory.

Components managed:
- Header types (fields and their bit widths)
- Header instances
- Header stacks
- Header unions
- Header union stacks

Sources: [src/bm_sim/P4Objects.cpp:644-816](), [include/bm/bm_sim/P4Objects.h:404-420]()

### Parsers and Deparsers

Parsers extract header fields from packets, while deparsers reassemble headers back into packets. P4Objects initializes parsers with states, transitions, and operations.

Key components:
- Parse states
- State transitions (exact, ternary, or value set-based)
- Parser operations (extract, set, verify, shift, advance)
- Deparser ordering

Sources: [src/bm_sim/P4Objects.cpp:915-2180](), [include/bm/bm_sim/P4Objects.h:456-473]()

### Actions and Tables

Actions define operations performed on packets, while tables perform lookups and execute actions based on packet fields.

Key components:
- Action functions and primitives
- Match tables (exact, LPM, ternary)
- Action profiles
- Table dependencies

Sources: [src/bm_sim/P4Objects.cpp:2369-3178](), [include/bm/bm_sim/P4Objects.h:435-453]()

### Expressions

P4Objects handles the building of expressions used in the P4 program, such as field comparisons, arithmetic operations, and boolean conditions.

Types of expressions:
- Arithmetic expressions
- Boolean expressions
- Ternary operators
- Field access expressions

Sources: [src/bm_sim/P4Objects.cpp:126-293](), [include/bm/bm_sim/P4Objects.h:391-394]()

## Configuration Options

P4Objects supports additional configuration options in the JSON input through the `config_options` field. These options are key-value pairs that can control various aspects of the switch behavior.

```
{
  "config_options": {
    "option_name": "option_value",
    ...
  }
}
```

The options are parsed during initialization and stored in the `config_options` map in the P4Objects class, which can be accessed via the `get_config_options()` method.

Sources: [src/bm_sim/P4Objects.cpp:468-477](), [include/bm/bm_sim/P4Objects.h:60-62](), [include/bm/bm_sim/P4Objects.h:255]()

## Error Handling

P4Objects uses a combination of exceptions and error codes to handle configuration errors. Configuration validation errors typically throw a `json_exception` with detailed error information.

Common error scenarios include:
- Invalid JSON syntax
- Unsupported JSON version
- Duplicate object IDs
- Missing required fields
- Invalid references between objects
- Unknown primitives or calculations

The class provides informative error messages to help diagnose configuration issues. The `init_objects` method returns 0 on success or a non-zero value on error.

Sources: [src/bm_sim/P4Objects.cpp:62-117](), [tests/test_p4objects.cpp:112-171]()

## Usage Example

```mermaid
sequenceDiagram
    participant Application
    participant P4Objects
    participant Switch
    
    Application->>P4Objects: Create P4Objects
    Application->>P4Objects: init_objects(json_stream, lookup_factory)
    Note over P4Objects: Parse JSON and initialize components
    P4Objects->>Application: Return success/error
    Application->>Switch: Initialize switch with P4Objects
    Switch->>P4Objects: Get parsers, tables, actions, etc.
    Note over Switch: Process packets using components from P4Objects
```
Sources: [tests/test_p4objects.cpp:52-83](), [tests/test_p4objects.cpp:86-102]()

## Summary

P4Objects serves as the central component registry for the BMv2 architecture. It transforms a JSON configuration derived from a P4 program into a set of runtime objects that collectively implement the program's behavior. By carefully managing the initialization sequence and dependencies between components, P4Objects ensures that the various elements of a P4 program can work together coherently within the behavioral model.

---

# Page: Switch Base Classes

# Switch Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bm/bm_sim/dev_mgr.h](include/bm/bm_sim/dev_mgr.h)
- [include/bm/bm_sim/logger.h](include/bm/bm_sim/logger.h)
- [include/bm/bm_sim/options_parse.h](include/bm/bm_sim/options_parse.h)
- [src/BMI/BMI/bmi_port.h](src/BMI/BMI/bmi_port.h)
- [src/BMI/bmi_port.c](src/BMI/bmi_port.c)
- [src/bm_sim/dev_mgr.cpp](src/bm_sim/dev_mgr.cpp)
- [src/bm_sim/dev_mgr_bmi.cpp](src/bm_sim/dev_mgr_bmi.cpp)
- [src/bm_sim/logger.cpp](src/bm_sim/logger.cpp)
- [src/bm_sim/options_parse.cpp](src/bm_sim/options_parse.cpp)
- [src/bm_sim/switch.cpp](src/bm_sim/switch.cpp)
- [targets/l2_switch/l2_switch.cpp](targets/l2_switch/l2_switch.cpp)
- [targets/simple_router/simple_router.cpp](targets/simple_router/simple_router.cpp)
- [targets/simple_switch/simple_switch.cpp](targets/simple_switch/simple_switch.cpp)
- [targets/simple_switch/simple_switch.h](targets/simple_switch/simple_switch.h)
- [targets/simple_switch/sswitch_CLI.py](targets/simple_switch/sswitch_CLI.py)
- [targets/simple_switch/thrift/simple_switch.thrift](targets/simple_switch/thrift/simple_switch.thrift)
- [targets/simple_switch/thrift/src/SimpleSwitch_server.cpp](targets/simple_switch/thrift/src/SimpleSwitch_server.cpp)
- [tests/bmi_stubs.c](tests/bmi_stubs.c)
- [tests/test_switch.cpp](tests/test_switch.cpp)

</details>



This document explains the foundational switch classes in the BMv2 (Behavioral Model v2) system, their hierarchy, and core functionality. These base classes provide the essential framework upon which specific switch implementations like SimpleSwitch, SimpleRouter, and L2Switch are built. For details about specific target implementations like SimpleSwitch, see [Target Implementations](#4).

## Base Class Hierarchy

BMv2 follows a layered design pattern for its switch classes, providing different levels of abstraction from device management to P4 program execution.

```mermaid
classDiagram
    class DevMgrIface {
        <<interface>>
        +port_add()
        +port_remove()
        +transmit_fn()
        +start()
        +set_packet_handler()
    }
    
    class DevMgr {
        -pimp: DevMgrIface*
        +set_dev_mgr()
        +set_dev_mgr_bmi()
        +set_dev_mgr_files()
        +transmit_fn()
    }
    
    class PacketDispatcherIface {
        <<interface>>
        +set_packet_handler()
    }
    
    class SwitchWContexts {
        +contexts: vector<Context>
        +device_id: device_id_t
        +init_objects()
        +load_new_config()
        +swap_configs()
        +start_and_return()
        +receive()
    }
    
    class Switch {
        +new_packet_ptr()
        +new_packet()
    }
    
    class SimpleSwitch {
        -input_buffer: Queue
        -egress_buffers: QueueingLogicPriRL
        -output_buffer: Queue
        -pre: McSimplePreLAG
        +mirroring_sessions: MirroringSessions
        +ingress_thread()
        +egress_thread()
        +transmit_thread()
    }
    
    class SimpleRouter {
        -input_buffer: Queue
        -output_buffer: Queue
        +pipeline_thread()
        +transmit_thread()
    }
    
    class L2Switch {
        -input_buffer: Queue
        -output_buffer: Queue
        -pre: McSimplePre
        +pipeline_thread()
        +transmit_thread()
    }
    
    PacketDispatcherIface <|-- DevMgrIface
    DevMgrIface <|.. DevMgr
    DevMgr <|-- SwitchWContexts
    SwitchWContexts <|-- Switch
    Switch <|-- SimpleSwitch
    Switch <|-- SimpleRouter
    Switch <|-- L2Switch
```

Sources: [src/bm_sim/switch.cpp](), [include/bm/bm_sim/dev_mgr.h](), [targets/simple_switch/simple_switch.h](), [targets/simple_router/simple_router.cpp](), [targets/l2_switch/l2_switch.cpp]()

## Core Switch Classes

### DevMgrIface and DevMgr

`DevMgrIface` is an interface that defines operations for port management and packet I/O. `DevMgr` provides a concrete implementation with different backend options.

Key responsibilities:
- Port management (adding/removing ports)
- Packet I/O (sending/receiving packets)
- Port status monitoring
- Different backends:
  - BMI (Barefoot Mode Interface) for hardware interfaces
  - File-based for pcap file I/O
  - Packet-in for IPC-based packet exchange

```mermaid
graph TD
    subgraph "Device Manager"
        DevMgrIface["DevMgrIface (Interface)"] --> DevMgr["DevMgr (Implementation)"]
        DevMgr --> BMI["BmiDevMgrImp (Hardware)"]
        DevMgr --> Files["FilesDevMgrImp (PCAP Files)"]
        DevMgr --> PacketIn["PacketInDevMgrImp (IPC)"]
    end

    subgraph "Port Monitoring"
        DevMgrIface --> PortMonitor["PortMonitorIface"]
        PortMonitor --> ActiveMonitor["PortMonitorActive"]
        PortMonitor --> DummyMonitor["PortMonitorDummy"]
    end

    BMI --> DriverLayer["BMI Port Manager"]
    Files --> FileIO["PCAP Files I/O"]
    PacketIn --> IPC["Nanomsg Socket"]
```

Sources: [src/bm_sim/dev_mgr.cpp](), [src/bm_sim/dev_mgr_bmi.cpp](), [src/BMI/bmi_port.c]()

### SwitchWContexts and Switch

`SwitchWContexts` is a base class that extends `DevMgr` and provides infrastructure for P4 program execution in multiple contexts. `Switch` is a simplified version that supports a single context.

Key responsibilities:
- P4 program loading and initialization
- Packet processing infrastructure
- Runtime configuration management (including config swap)
- Core P4 objects management

```mermaid
graph TD
    subgraph "Switch Base Classes"
        SwitchWContexts["SwitchWContexts (Multiple contexts)"] --> Switch["Switch (Single context)"]
    end

    subgraph "Core Components"
        SwitchWContexts --> Contexts["Contexts Management"]
        SwitchWContexts --> PHVSource["PHV Source Management"]
        SwitchWContexts --> ConfigMgmt["Config Management"]
        SwitchWContexts --> RuntimeAPI["Runtime API"]
    end

    subgraph "P4 Execution Components"
        Contexts --> Parser["Parser"]
        Contexts --> Pipeline["Pipeline"]
        Contexts --> Deparser["Deparser"]
        Contexts --> Tables["Match-Action Tables"]
        Contexts --> ExternObjs["Extern Objects"]
    end
```

Sources: [src/bm_sim/switch.cpp:56-578]()

## Packet Processing

The base switch classes define the general packet processing model, which is extended by specific target implementations. The abstract base classes handle packet reception, but defer the actual processing to target-specific implementations.

```mermaid
sequenceDiagram
    participant Network
    participant DevMgr as DevMgr
    participant Switch as SwitchBase
    participant Target as TargetImplementation
    participant P4Objects as "P4 Objects"
    
    Network->>DevMgr: Packet arrives
    DevMgr->>Switch: receive(port, buffer, len)
    Switch->>Target: receive_(port, buffer, len)
    Target->>Target: Create packet
    Target->>Target: Enqueue packet
    Target->>Target: Process in pipeline thread
    Target->>P4Objects: Apply parser
    Target->>P4Objects: Apply ingress pipeline
    Target->>P4Objects: Apply egress pipeline
    Target->>P4Objects: Apply deparser
    Target->>DevMgr: transmit_fn(port, buffer, len)
    DevMgr->>Network: Packet transmitted
```

Sources: [src/bm_sim/switch.cpp:67-74](), [targets/simple_switch/simple_switch.cpp:237-271](), [targets/simple_router/simple_router.cpp:57-67]()

## Core Methods

The `Switch` base classes define several important virtual methods that derived classes must implement:

| Method | Purpose | Implemented By |
|--------|---------|----------------|
| `receive_(port_num, buffer, len)` | Process incoming packets | Target implementations |
| `start_and_return_()` | Start switch and return | Target implementations |
| `swap_notify_()` | Notify when config is swapped | Target implementations |
| `reset_target_state_()` | Reset target-specific state | Target implementations |
| `transmit_fn(port_num, buffer, len)` | Send packet out on a port | DevMgr |

Sources: [src/bm_sim/switch.cpp:67-100](), [targets/simple_switch/simple_switch.cpp:237-305]()

## Command Line Interface and Configuration

The switch base classes provide a command-line interface for initialization:

```mermaid
graph LR
    CLI["Command Line Arguments"] --> Parser["OptionsParser"]
    Parser --> Options["Switch Options"]
    Options --> SwitchInit["Switch.init_from_options_parser()"]
    SwitchInit --> JSONConfig["Load JSON Configuration"]
    SwitchInit --> DevMgrSetup["Setup Device Manager"]
    SwitchInit --> LoggingSetup["Setup Logging"]
```

The command-line options can configure various aspects of the switch:
- JSON configuration file path
- Port-to-interface mappings
- Logging options
- Thrift server port
- Device ID

Sources: [src/bm_sim/options_parse.cpp:87-427](), [src/bm_sim/switch.cpp:211-328]()

## Target Implementation Pattern

Target implementations like SimpleSwitch, SimpleRouter, and L2Switch follow a common pattern:

1. Inherit from the `Switch` base class
2. Implement packet processing threads/pipelines
3. Define packet buffers for different stages
4. Implement the required virtual methods

```mermaid
graph TD
    subgraph "Switch Base Class"
        BaseClass["Switch"]
    end

    subgraph "Target Implementations"
        Target1["SimpleSwitch"]
        Target2["SimpleRouter"]
        Target3["L2Switch"]
    end

    subgraph "Common Components"
        Buffers["Packet Buffers"]
        Threads["Processing Threads"]
        Pipelines["Pipeline Execution"]
        PacketFlow["Packet Flow Logic"]
    end

    BaseClass --> Target1
    BaseClass --> Target2
    BaseClass --> Target3
    
    Target1 --> Buffers
    Target1 --> Threads
    Target1 --> Pipelines
    Target1 --> PacketFlow
    
    Target2 --> Buffers
    Target2 --> Threads
    Target2 --> Pipelines
    Target2 --> PacketFlow
    
    Target3 --> Buffers
    Target3 --> Threads
    Target3 --> Pipelines
    Target3 --> PacketFlow
```

Sources: [targets/simple_switch/simple_switch.cpp](), [targets/simple_router/simple_router.cpp](), [targets/l2_switch/l2_switch.cpp]()

## Extending the Switch Base Classes

To create a new target implementation, you would need to:

1. Inherit from the `Switch` base class
2. Implement the required virtual methods:
   - `receive_`
   - `start_and_return_`
   - `swap_notify_` (optional)
   - `reset_target_state_` (optional)
3. Define your packet processing architecture (buffers, threads)
4. Define your pipeline logic

Example simplified implementation pattern:

```mermaid
sequenceDiagram
    participant Main as Main Program
    participant Target as YourTarget
    participant Base as Switch Base Class
    
    Main->>Target: create
    Main->>Target: init_from_command_line_options
    Main->>Target: start_and_return
    Note over Target,Base: Main processing loop starts
    
    Base->>Target: receive_
    Target->>Target: process packet
    Target->>Base: transmit_fn
```

Sources: [targets/simple_router/simple_router.cpp:150-166](), [targets/l2_switch/l2_switch.cpp:171-187]()

## Usage of Switch Base Classes

The switch base classes are used in the following pattern:

1. Create an instance of your target switch (e.g., SimpleSwitch)
2. Initialize it with configuration options
3. Start the switch processing
4. Run indefinitely

This pattern is common across different target implementations.

Sources: [targets/simple_switch/simple_switch.cpp:174-182](), [targets/simple_router/simple_router.cpp:153-165](), [targets/l2_switch/l2_switch.cpp:175-185]()

---

# Page: Data Structures and Expressions

# Data Structures and Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bm/bm_sim/data.h](include/bm/bm_sim/data.h)
- [include/bm/bm_sim/deparser.h](include/bm/bm_sim/deparser.h)
- [include/bm/bm_sim/expressions.h](include/bm/bm_sim/expressions.h)
- [src/bm_sim/deparser.cpp](src/bm_sim/deparser.cpp)
- [src/bm_sim/expressions.cpp](src/bm_sim/expressions.cpp)
- [tests/test_actions.cpp](tests/test_actions.cpp)
- [tests/test_conditionals.cpp](tests/test_conditionals.cpp)
- [tests/test_data.cpp](tests/test_data.cpp)
- [tests/test_expressions.cpp](tests/test_expressions.cpp)

</details>



This page documents the core data structures and expression evaluation system within BMv2. These components form the foundation for representing, manipulating, and evaluating values within the behavioral model's data plane implementation. This section covers both the `Data` class, which provides the fundamental value representation, and the expression system that enables runtime evaluation of complex operations during packet processing.

For information about how these data structures are used in match-action tables, see [Match-Action Tables](#3).

## Data Class

The `Data` class is the fundamental value representation in BMv2. It serves as the foundation for storing and manipulating values of arbitrary size throughout the system.

```mermaid
classDiagram
    class Data {
        -Bignum value
        -bool arith
        +Data()
        +Data(T i)
        +Data(const char* bytes, int nbytes)
        +Data(const std::string& hexstring)
        +set(T i)
        +set(const char* bytes, int nbytes)
        +get~T~()
        +get_uint()
        +get_int()
        +get_string()
        +add(const Data&, const Data&)
        +sub(const Data&, const Data&)
        +bit_and(const Data&, const Data&)
        +bit_or(const Data&, const Data&)
        +bit_xor(const Data&, const Data&)
        +bit_neg(const Data&)
        +two_comp_mod(const Data&, const Data&)
        +usat_cast(const Data&, const Data&)
        +sat_cast(const Data&, const Data&)
    }
    
    class Field {
    }
    
    class Register {
    }
    
    Data <|-- Field
    Data <|-- Register
```

Sources: [include/bm/bm_sim/data.h:39-451]()

### Key Features

The `Data` class is designed to:

1. **Represent arbitrarily large numbers** using the `Bignum` class as its underlying storage
2. **Support various constructors** for different data types:
   - Integral types
   - Byte arrays
   - Hexadecimal strings (with optional sign and prefix)
3. **Provide comprehensive arithmetic operations**:
   - Addition, subtraction, multiplication
   - Division and modulo (for non-negative values)
   - Bit operations (AND, OR, XOR, NEG)
   - Shift operations
4. **Support P4-specific operations**:
   - Two's complement modulo (`two_comp_mod`)
   - Saturating casts for signed and unsigned values

### Usage Example

The `Data` class serves as a core building block in the system:

```cpp
Data value1(0xaba);              // Create from integer
Data value2("0xff");            // Create from hex string
Data result;
result.add(value1, value2);     // result = value1 + value2
```

Sources: [tests/test_data.cpp:29-206]()

## Expression System

The expression system provides a flexible way to build, represent, and evaluate complex expressions in the behavioral model. It uses a stack-based evaluation approach to efficiently process expressions during packet handling.

```mermaid
classDiagram
    class Expression {
        -vector~Op~ ops
        -vector~Data~ const_values
        -int data_registers_cnt
        -bool built
        +push_back_load_field()
        +push_back_load_header()
        +push_back_load_bool()
        +push_back_load_const()
        +push_back_op()
        +push_back_ternary_op()
        +build()
        +eval_bool()
        +eval_arith()
        +eval_header()
        +eval_header_stack()
    }
    
    class ArithExpression {
        +eval()
        +eval_lvalue()
    }
    
    class BoolExpression {
        +eval()
    }
    
    class ExprOpcode {
        <<enumeration>>
        LOAD_FIELD
        LOAD_HEADER
        LOAD_BOOL
        LOAD_CONST
        ADD
        SUB
        MOD
        BIT_AND
        BIT_OR
        EQ_DATA
        NEQ_DATA
        AND
        OR
        NOT
    }
    
    class Op {
        +ExprOpcode opcode
        +union {
            field
            header
            bool_value
            const_offset
            register_ref
        }
    }
    
    Expression <|-- ArithExpression
    Expression <|-- BoolExpression
    Expression *-- Op
    Op *-- ExprOpcode
```

Sources: [include/bm/bm_sim/expressions.h:22-244](), [src/bm_sim/expressions.cpp:35-1127]()

### Expression Opcodes

The expression system supports a rich set of operations through the `ExprOpcode` enumeration:

1. **Data Loading Operations**:
   - `LOAD_FIELD`: Load a field value from a header
   - `LOAD_HEADER`: Load a header reference
   - `LOAD_BOOL`: Load a boolean constant
   - `LOAD_CONST`: Load a constant value
   - `LOAD_LOCAL`: Load a local variable value
   - `LOAD_REGISTER_REF`: Load a value from a register by fixed index
   - `LOAD_REGISTER_GEN`: Load a value from a register with dynamic index

2. **Arithmetic Operations**:
   - `ADD`, `SUB`, `MUL`: Basic arithmetic
   - `MOD`, `DIV`: Division operations
   - `SHIFT_LEFT`, `SHIFT_RIGHT`: Bit shifting

3. **Comparison Operations**:
   - `EQ_DATA`, `NEQ_DATA`: Equality for data values
   - `EQ_HEADER`, `NEQ_HEADER`: Equality for headers
   - `GT_DATA`, `LT_DATA`, `GET_DATA`, `LET_DATA`: Comparisons

4. **Logical Operations**:
   - `AND`, `OR`, `NOT`: Boolean logic
   - `BIT_AND`, `BIT_OR`, `BIT_XOR`, `BIT_NEG`: Bitwise operations

5. **Special Operations**:
   - `VALID_HEADER`: Check if a header is valid
   - `TERNARY_OP`: Conditional expression (if-then-else)
   - `TWO_COMP_MOD`, `USAT_CAST`, `SAT_CAST`: Specialized data operations

Sources: [include/bm/bm_sim/expressions.h:42-63]()

### Expression Evaluation Flow

```mermaid
flowchart TD
    A["Create Expression"] --> B["Add Operations"]
    B --> C["Call build()"]
    C --> D["Assign Registers"]
    D --> E["Call eval_bool/eval_arith"]
    E --> F["Stack-based Evaluation"]
    F --> G["Return Result"]
    
    subgraph "Expression Creation"
        A
        B
        C
    end
    
    subgraph "Evaluation"
        D
        E
        F
        G
    end
```

Sources: [src/bm_sim/expressions.cpp:496-821]()

### Expression Evaluation Process

The expression system uses a stack-based execution model:

1. **Building Phase**:
   - Operations are added to the expression through various `push_back_*` methods
   - The `build()` method analyzes the expression and assigns registers for temporary results

2. **Evaluation Phase**:
   - When `eval_bool()` or `eval_arith()` is called, a temporary evaluation context is created
   - Operations are executed sequentially by pushing and popping values from stacks
   - Temporary results are stored in data registers
   - Final result is returned as a `bool` or `Data` value

The evaluation model supports:
- Arithmetic expressions with numeric results
- Boolean expressions with true/false results
- Header and stack references

Sources: [src/bm_sim/expressions.cpp:212-487](), [src/bm_sim/expressions.cpp:496-853]()

## Common Operations and Patterns

### Ternary Operations

BMv2 supports conditional ternary operations (similar to `cond ? true_value : false_value` in C/C++). The implementation uses special `SKIP` opcodes to conditionally bypass evaluation of the unused branch, ensuring efficient execution:

```mermaid
flowchart TD
    A["Evaluate Condition"] -->|"true"| B["Skip SKIP_1 Operation"]
    A -->|"false"| E["Execute SKIP_1"]
    B --> C["Evaluate True Expression"]
    C --> D["Execute SKIP_2"]
    E --> F["Skip True Expression"]
    F --> G["Evaluate False Expression"]
    D --> H["Skip False Expression"]
    G --> I["Continue Execution"]
    H --> I
```

This pattern allows the expression system to properly handle conditional evaluation where only one branch should be executed based on the condition result.

Sources: [src/bm_sim/expressions.cpp:336-363]()

### Data Type Conversion

The expression system supports conversion between boolean and data types:
- `DATA_TO_BOOL`: Converts non-zero data values to `true` and zero to `false`
- `BOOL_TO_DATA`: Converts `true` to 1 and `false` to 0

These conversions facilitate integration between different parts of the system that may use different value representations.

Sources: [src/bm_sim/expressions.cpp:779-788]()

## Integration with Packet Processing

The data structures and expression system integrate with the broader packet processing pipeline, as shown below:

```mermaid
flowchart TD
    A["Incoming Packet"] --> B["Parser"]
    B --> C["Match-Action Pipeline"]
    C --> D["Deparser"]
    D --> E["Outgoing Packet"]
    
    subgraph "Data Flow"
        F["PHV (Packet Header Vector)"] --- G["Headers"]
        G --- H["Fields"]
        H --- I["Data Values"]
    end
    
    subgraph "Expression Usage"
        J["Match Conditions"] --- K["Expressions"]
        L["Action Operations"] --- K
        M["Control Flow"] --- K
    end
    
    C --- F
    C --- J
    C --- L
    C --- M
```

Throughout the packet processing pipeline:

1. **In Parser**: Data objects hold field values extracted from packets
2. **In Match-Action Pipeline**:
   - Expressions evaluate match conditions 
   - Data objects store and manipulate field values in actions
   - Expressions determine control flow through conditionals
3. **In Deparser**: Data objects represent field values that are written back to the outgoing packet

Sources: [src/bm_sim/deparser.cpp:54-102]()

## Performance Considerations

The `Data` class implementation includes several performance optimizations:

1. **Thread-local Evaluation Context**: The expression system uses thread-local storage for temporary values to avoid memory allocation during evaluation
2. **Register Reuse**: The expression builder carefully assigns temporary registers to minimize memory usage
3. **Specialized Expression Types**: `ArithExpression` and `BoolExpression` classes provide type-specific operations

However, it's important to note:

> "Note that Data includes a Bignum (for arbitrary arithmetic). Therefore, operations involving Data can be rather costly. In particular, constructing a Data instance involves a heap memory allocation." - [include/bm/bm_sim/data.h:56-59]()

Sources: [include/bm/bm_sim/data.h:56-59](), [src/bm_sim/expressions.cpp:476-483]()

---

# Page: Match-Action Tables

# Match-Action Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_actions.cpp](tests/test_actions.cpp)
- [tests/test_tables.cpp](tests/test_tables.cpp)

</details>



This document explains match-action tables in the behavioral-model (bmv2), which represent one of the core constructs in P4 data planes. Match-action tables allow packets to be processed by looking up packet fields against a set of programmed entries and executing actions when matches are found. For information about specific actions and primitives, see [Actions and Primitives](#3.2).

## Overview

Match-action tables are key-value stores where:
- **Keys** are fields extracted from packets (match keys)
- **Values** are actions to execute when a key matches

The basic operation involves:
1. Extracting fields from a packet
2. Looking up these fields in the table
3. Executing the corresponding action if a match is found
4. Applying a default action if no match exists

```mermaid
graph TD
    subgraph "Match-Action Table Operation"
        A["Packet with\nextracted fields"] --> B["Table Lookup"]
        B -->|"Match found"| C["Execute action\nfor matching entry"]
        B -->|"No match"| D["Execute default action\nor miss action"]
        C --> E["Continue to next table\nor egress processing"]
        D --> E
    end
```

Sources: [tests/test_tables.cpp:350-370](), [tests/test_tables.cpp:484-510]()

## Table Types

BMv2 implements three types of match-action tables:

```mermaid
classDiagram
    class MatchTableAbstract {
        +apply_action(Packet*): const ControlFlowNode*
        +lookup(Packet&, bool* hit, entry_handle_t*): const ActionEntry&
        +add_entry(): MatchErrorCode
        +delete_entry(): MatchErrorCode
        +modify_entry(): MatchErrorCode
    }
    
    class MatchTable {
        +add_entry(): MatchErrorCode
        +delete_entry(): MatchErrorCode
        +modify_entry(): MatchErrorCode
    }
    
    class MatchTableIndirect {
        -ActionProfile* action_profile
        +add_entry(): MatchErrorCode
        +modify_entry(): MatchErrorCode
    }
    
    class MatchTableIndirectWS {
        +add_entry_ws(): MatchErrorCode
        +modify_entry_ws(): MatchErrorCode
    }
    
    MatchTableAbstract <|-- MatchTable
    MatchTableAbstract <|-- MatchTableIndirect
    MatchTableIndirect <|-- MatchTableIndirectWS
```

### Direct Tables (MatchTable)

Direct tables map match keys directly to actions. When a packet matches an entry, the associated action is executed immediately.

```
Match Key → Action
```

Sources: [tests/test_tables.cpp:105-143](), [tests/test_tables.cpp:286-308]()

### Indirect Tables (MatchTableIndirect)

Indirect tables map match keys to members of an action profile. This allows multiple tables to reference the same actions.

```
Match Key → Action Profile Member → Action
```

Sources: [tests/test_tables.cpp:1018-1104](), [tests/test_tables.cpp:1222-1280]()

### Indirect Tables with Selectors (MatchTableIndirectWS)

These tables map match keys to groups of action profile members. A hash of packet fields determines which member of the group is selected.

```
Match Key → Action Profile Group → [Hash selection] → Action Profile Member → Action
```

Sources: [tests/test_tables.cpp:1506-1605](), [tests/test_tables.cpp:1672-1834]()

## Match Key Types

BMv2 supports four types of match operations:

```mermaid
classDiagram
    class MatchKeyParam {
        <<class>>
        +Type type
        +std::string key
        +std::string mask
        +int prefix_length
    }

    class "MatchUnitExact<ActionEntry>" {
        +lookup(packet): entry
        +add_entry(key, entry): status
    }

    class "MatchUnitLPM<ActionEntry>" {
        +lookup(packet): entry
        +add_entry(key, prefix_length, entry): status
    }

    class "MatchUnitTernary<ActionEntry>" {
        +lookup(packet): entry
        +add_entry(key, mask, priority, entry): status
    }

    class "MatchUnitRange<ActionEntry>" {
        +lookup(packet): entry
        +add_entry(key_start, key_end, priority, entry): status
    }
```

### Exact Match

The packet field must exactly match the entry key:
```
Field value == Entry key
```

Sources: [tests/test_tables.cpp:182-188](), [tests/test_tables.cpp:382-397]()

### Longest Prefix Match (LPM)

The packet field is matched against a prefix, with the longest prefix taking precedence:
```
Field value & Prefix mask == Entry key & Prefix mask
```

Sources: [tests/test_tables.cpp:190-197](), [tests/test_tables.cpp:2398-2435]()

### Ternary Match

The packet field is matched using a mask, allowing wildcard patterns:
```
Field value & Entry mask == Entry key & Entry mask
```

Sources: [tests/test_tables.cpp:199-206](), [tests/test_tables.cpp:2438-2486]()

### Range Match

The packet field is matched if it falls within a range:
```
Entry key_start <= Field value <= Entry key_end
```

Sources: [tests/test_tables.cpp:208-218](), [tests/test_tables.cpp:2485-2546]()

## Table Operations

### Adding Entries

Entries are added to tables with a match key, an action function, and action data:

```mermaid
sequenceDiagram
    participant Control_Plane as "Control Plane"
    participant Table as "Match Table"
    participant MatchUnit as "Match Unit"
    
    Control_Plane->>Table: add_entry(match_key, action_fn, action_data)
    Table->>MatchUnit: add_entry(match_key, action_entry)
    MatchUnit-->>Table: entry_handle or error
    Table-->>Control_Plane: entry_handle or error
```

Sources: [tests/test_tables.cpp:286-308](), [tests/test_tables.cpp:1106-1150]()

### Looking Up Entries

When a packet arrives, its fields are extracted and used to look up a matching entry:

```mermaid
sequenceDiagram
    participant Packet as "Packet"
    participant Table as "Match Table"
    participant MatchUnit as "Match Unit"
    participant ActionFn as "Action Function"
    
    Packet->>Table: apply_action(packet)
    Table->>MatchUnit: lookup(packet_fields)
    MatchUnit-->>Table: match_entry or miss
    
    alt match found
        Table->>ActionFn: execute(packet, action_data)
        ActionFn-->>Table: modified packet
    else no match
        Table->>ActionFn: execute default action
        ActionFn-->>Table: modified packet
    end
    
    Table-->>Packet: next node
```

Sources: [tests/test_tables.cpp:382-411](), [tests/test_tables.cpp:495-510]()

### Modifying Entries

Entry actions can be modified without changing the match key:

```
table.modify_entry(handle, new_action_fn, new_action_data)
```

Sources: [tests/test_tables.cpp:633-667](), [tests/test_tables.cpp:1222-1244]()

### Deleting Entries

Entries can be removed from tables:

```
table.delete_entry(handle)
```

Sources: [tests/test_tables.cpp:323-341](), [tests/test_tables.cpp:418-455]()

### Setting Default Actions

A default action is executed when no entry matches:

```
table.set_default_action(action_fn, action_data)
```

Sources: [tests/test_tables.cpp:535-559](), [tests/test_tables.cpp:1197-1220]()

## Table Entry Structure

A table entry contains:

1. **Match key**: The key to match against packet fields
2. **Action function**: The function to execute when matched
3. **Action data**: The parameters for the action function
4. **Optional metadata**: Counters, meters, etc.

```mermaid
graph LR
    subgraph "Table Entry"
        A["Match Key"] --> B["Entry Handle"]
        B --> C["Action Function"]
        B --> D["Action Data"]
        B --> E["Metadata\n(counters, meters, etc.)"]
    end
```

Sources: [tests/test_tables.cpp:663-667](), [tests/test_tables.cpp:977-990]()

## Action Profiles

Action profiles allow multiple tables to share actions and enable dynamic action selection.

```mermaid
classDiagram
    class ActionProfile {
        +add_member(action_fn, action_data): mbr_hdl_t
        +delete_member(mbr_hdl_t): MatchErrorCode
        +modify_member(mbr_hdl_t, action_fn, action_data): MatchErrorCode
        +create_group(): grp_hdl_t
        +delete_group(grp_hdl_t): MatchErrorCode
        +add_member_to_group(mbr_hdl_t, grp_hdl_t): MatchErrorCode
        +remove_member_from_group(mbr_hdl_t, grp_hdl_t): MatchErrorCode
    }
```

### Members

An action profile member consists of an action function and its parameters:

```
Member = (ActionFn, ActionData)
```

Sources: [tests/test_tables.cpp:1574-1580](), [tests/test_tables.cpp:1106-1117]()

### Groups

Groups contain multiple members and allow for dynamic member selection:

```
Group = [Member1, Member2, ..., MemberN]
```

A hash of packet fields determines which member is selected when the group is referenced.

Sources: [tests/test_tables.cpp:1607-1672](), [tests/test_tables.cpp:1707-1783]()

## Special Features

### Counters

Tables can track statistics for each entry:

```
table.query_counters(handle, &bytes, &packets)
```

Sources: [tests/test_tables.cpp:669-710](), [tests/test_tables.cpp:712-755]()

### Meters

Meters measure and enforce packet/byte rates:

```
table.set_meter_rates(handle, rates)
```

Sources: [tests/test_tables.cpp:757-836](), [tests/test_actions.cpp:575-608]()

### Aging

Entries can be automatically removed after a period without matches:

```
table.set_entry_ttl(handle, timeout_ms)
```

Sources: [tests/test_tables.cpp:867-884]()

## Interaction with Control Flow

Match-action tables can determine the next node in the control flow:

```mermaid
graph TD
    subgraph "Control Flow"
        A["Table Lookup"] -->|"Match"| B["Hit Path\n(matched action)"]
        A -->|"No Match"| C["Miss Path\n(default action)"]
        B --> D["Next Table/Exit"]
        C --> D
    end
```

Sources: [tests/test_tables.cpp:484-533]()

## Implementation Details

### Table Size and Capacity

Tables have a maximum capacity defined at creation time:

```
table = MatchTable::create(name, id, size, key_builder)
```

When the table is full, attempts to add new entries return `TABLE_FULL`.

Sources: [tests/test_tables.cpp:304-307](), [tests/test_tables.cpp:1148-1150]()

### Match Key Building

Match keys are built from packet fields using the `MatchKeyBuilder`:

```mermaid
graph TD
    subgraph "Match Key Building"
        A["PHV (Packet Header Vector)"] --> B["MatchKeyBuilder"]
        B --> C["Extract field values"]
        C --> D["Apply masks/prefixes"]
        D --> E["Construct ByteContainer key"]
    end
```

Sources: [tests/test_tables.cpp:2240-2298]()

### Error Handling

Operations return `MatchErrorCode` values to indicate success or specific error conditions:

- `SUCCESS`: Operation succeeded
- `TABLE_FULL`: Table has reached capacity
- `INVALID_HANDLE`: Entry handle is invalid
- `EXPIRED_HANDLE`: Entry handle is expired
- `DUPLICATE_ENTRY`: Entry with same key already exists
- `BAD_MATCH_KEY`: Match key format is invalid

Sources: [tests/test_tables.cpp:286-308](), [tests/test_tables.cpp:323-363]()

## Conclusion

Match-action tables form the foundation of the P4 data plane in bmv2. They provide flexible packet processing through configurable match types, actions, and additional features like counters and meters. Understanding how these tables work is essential for effective P4 programming and debugging.

---

# Page: Table Types and Implementation

# Table Types and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PI/bm/PI/pi.h](PI/bm/PI/pi.h)
- [PI/src/action_helpers.cpp](PI/src/action_helpers.cpp)
- [PI/src/action_helpers.h](PI/src/action_helpers.h)
- [PI/src/common.cpp](PI/src/common.cpp)
- [PI/src/common.h](PI/src/common.h)
- [PI/src/direct_res_spec.cpp](PI/src/direct_res_spec.cpp)
- [PI/src/direct_res_spec.h](PI/src/direct_res_spec.h)
- [PI/src/pi.cpp](PI/src/pi.cpp)
- [PI/src/pi_act_prof_imp.cpp](PI/src/pi_act_prof_imp.cpp)
- [PI/src/pi_counter_imp.cpp](PI/src/pi_counter_imp.cpp)
- [PI/src/pi_imp.cpp](PI/src/pi_imp.cpp)
- [PI/src/pi_learn_imp.cpp](PI/src/pi_learn_imp.cpp)
- [PI/src/pi_meter_imp.cpp](PI/src/pi_meter_imp.cpp)
- [PI/src/pi_tables_imp.cpp](PI/src/pi_tables_imp.cpp)
- [src/Makefile.am](src/Makefile.am)
- [tests/test_tables.cpp](tests/test_tables.cpp)

</details>



## Purpose and Scope

This document describes the different types of match-action tables implemented in the BMv2 (Behavioral Model version 2) codebase and how they are implemented. Match-action tables are a core component of the P4 programming model, allowing packets to be processed based on matches against their header fields and applying corresponding actions. 

This page focuses on the tables implementation in the data plane, including table types, match types, and key implementation details. For information about the runtime APIs used to manipulate these tables, see [Control Plane Interfaces](#5).

Sources: [tests/test_tables.cpp:180-180]()

## Table Class Hierarchy

BMv2 implements a class hierarchy for different table types with a common abstract base class. This design allows for specialized table implementations while sharing common functionality.

```mermaid
classDiagram
    class MatchTableAbstract {
        +apply_action(Packet*)
        +lookup(Packet&, bool* hit, entry_handle_t*)
        +add_entry()
        +delete_entry()
        +modify_entry()
        +set_default_action()
    }
    
    class MatchTable {
        -match_unit: MatchUnitExact/LPM/Ternary/Range
    }
    
    class MatchTableIndirect {
        -match_unit: MatchUnitExact/LPM/Ternary/Range
        -action_profile: ActionProfile
    }
    
    class MatchTableIndirectWS {
        -match_unit: MatchUnitExact/LPM/Ternary/Range
        -action_profile: ActionProfile
        -selector: ActionSelector
    }
    
    class ActionProfile {
        -members: vector~Member~
        -groups: vector~Group~
        +add_member()
        +create_group()
        +add_member_to_group()
    }
    
    MatchTableAbstract <|-- MatchTable
    MatchTableAbstract <|-- MatchTableIndirect
    MatchTableIndirect <|-- MatchTableIndirectWS
    
    MatchTableIndirect --> ActionProfile
</mermaid>

Sources: [tests/test_tables.cpp:84-142](), [tests/test_tables.cpp:1018-1104]()

## Table Types

BMv2 supports three main types of tables:

1. **Direct Tables** (`MatchTable`): The simplest form where a match directly maps to an action with associated action data. Each entry contains the match key and the action to execute.

2. **Indirect Tables** (`MatchTableIndirect`): Entries reference members in an associated action profile rather than containing the actions themselves. This allows multiple table entries to share the same action implementation.

3. **Indirect Tables with Selector** (`MatchTableIndirectWS`): An extension of indirect tables that adds dynamic action selection through an action selector. These tables support action groups and can implement features like ECMP (Equal-Cost Multi-Path).

```mermaid
graph TD
    subgraph "Table Types"
        DirectTable["Direct Table (MatchTable)"]
        IndirectTable["Indirect Table (MatchTableIndirect)"]
        IndirectWSTable["Indirect with Selector (MatchTableIndirectWS)"]
    end
    
    subgraph "Key Components"
        MatchUnit["Match Unit\n(Exact/LPM/Ternary/Range)"]
        ActionProfile["Action Profile"]
        ActionSelector["Action Selector"]
    end
    
    DirectTable --> MatchUnit
    IndirectTable --> MatchUnit
    IndirectTable --> ActionProfile
    IndirectWSTable --> MatchUnit
    IndirectWSTable --> ActionProfile
    IndirectWSTable --> ActionSelector
    
    subgraph "Entry Structure"
        DirectEntry["Direct Entry\n- Match Key\n- Action\n- Action Data"]
        IndirectEntry["Indirect Entry\n- Match Key\n- Member Handle"]
        IndirectWSEntry["IndirectWS Entry\n- Match Key\n- Member/Group Handle"]
    end
    
    DirectTable --- DirectEntry
    IndirectTable --- IndirectEntry
    IndirectWSTable --- IndirectWSEntry
</mermaid>

Sources: [tests/test_tables.cpp:1018-1104](), [PI/src/pi_tables_imp.cpp:174-222]()

## Match Types

BMv2 supports four match types for table entries:

1. **Exact Match**: The packet field must exactly match the table entry key.
2. **Longest Prefix Match (LPM)**: Matches the entry with the longest matching prefix.
3. **Ternary Match**: Supports wildcard matching through a key and mask.
4. **Range Match**: Matches if the packet field is within a specified range.

Each match type has a corresponding match unit implementation:

```mermaid
classDiagram
    class MatchUnitAbstract {
        +lookup(const Packet&, bool* hit, entry_handle_t*)
        +add_entry(const std::vector<MatchKeyParam>&, entry_handle_t*)
        +delete_entry(entry_handle_t handle)
        +modify_entry(entry_handle_t, const std::vector<MatchKeyParam>&)
    }
    
    class MatchUnitExact {
        -entries_map: unordered_map
        -entries: vector
        +lookup()
        +add_entry()
    }
    
    class MatchUnitLPM {
        -entries_trie: LPM trie
        -entries: vector
        +lookup()
        +add_entry()
    }
    
    class MatchUnitTernary {
        -entries: vector
        -entries_sorted: bool
        +lookup()
        +add_entry()
    }
    
    class MatchUnitRange {
        -entries: IntervalTree
        +lookup()
        +add_entry()
    }
    
    MatchUnitAbstract <|-- MatchUnitExact
    MatchUnitAbstract <|-- MatchUnitLPM
    MatchUnitAbstract <|-- MatchUnitTernary
    MatchUnitAbstract <|-- MatchUnitRange
</mermaid>

Sources: [tests/test_tables.cpp:45-49](), [tests/test_tables.cpp:182-218]()

## Match Key Format

Match keys are constructed differently based on the match type:

1. **Exact Match**: A simple binary string for exact comparison.
   ```
   match_key.emplace_back(MatchKeyParam::Type::EXACT, key);
   ```

2. **LPM Match**: Binary string plus a prefix length.
   ```
   match_key.emplace_back(MatchKeyParam::Type::LPM, key, prefix_length);
   ```

3. **Ternary Match**: Binary string and a mask, plus a priority.
   ```
   match_key.emplace_back(MatchKeyParam::Type::TERNARY, key, mask);
   ```

4. **Range Match**: Binary string for start value and end value.
   ```
   match_key.emplace_back(MatchKeyParam::Type::RANGE, start, end);
   ```

These match keys are wrapped in `MatchKeyParam` objects and passed to the table during entry addition.

Sources: [tests/test_tables.cpp:182-218]()

## Table Operations

### Adding Entries

Table entries are added using the `add_entry` method which:
1. Validates the match key format
2. Ensures the table isn't full
3. Checks for duplicate entries
4. Assigns an entry handle
5. Stores the entry in the appropriate match unit

For indirect tables, the action is referenced through a member handle:

```
// Direct table
table->add_entry(match_key, &action_fn, action_data, &handle, priority);

// Indirect table
table->add_entry(match_key, member_handle, &handle);
```

Sources: [tests/test_tables.cpp:286-308](), [tests/test_tables.cpp:1120-1150]()

### Lookup Operations

The lookup operation:
1. Constructs a search key from the packet header fields
2. Queries the match unit for matching entries
3. Sets the hit/miss status and entry handle
4. Returns the corresponding action entry

```
const ActionEntry &lookup(const Packet &pkt, bool *hit, 
                         entry_handle_t *handle) {
    const ControlFlowNode *next_node;
    return table->lookup(pkt, hit, handle, &next_node);
}
```

Sources: [tests/test_tables.cpp:168-173](), [tests/test_tables.cpp:382-410]()

### Modifying and Deleting Entries

Entries can be modified or deleted using their handles:

```
// Modify entry
table->modify_entry(handle, &action_fn, action_data);

// Delete entry
table->delete_entry(handle);
```

Sources: [tests/test_tables.cpp:323-341](), [tests/test_tables.cpp:632-667]()

## Action Profiles and Selectors

Action profiles allow multiple table entries to reference the same action data, improving memory usage. They consist of:

1. **Members**: Each containing an action function and action data
2. **Groups**: Collections of members, used by action selectors

```mermaid
graph TD
    subgraph "Action Profile"
        Members["Members\n- ActionFn\n- ActionData"]
        Groups["Groups\n- Member References"]
    end
    
    subgraph "Table Entry Types"
        DirectEntry["Direct Entry\n(Action + Data)"]
        IndirectEntry["Indirect Entry\n(Member Reference)"]
        SelectorEntry["Selector Entry\n(Group Reference)"]
    end
    
    DirectEntry --> Action["Action\n+ Data"]
    IndirectEntry --> Members
    SelectorEntry --> Groups
    Groups --> Members
</mermaid>

Action selectors implement dynamic member selection within a group, typically based on hash calculations on packet fields. This enables load balancing features like ECMP.

Sources: [tests/test_tables.cpp:1018-1104](), [PI/src/pi_act_prof_imp.cpp:97-118](), [PI/src/pi_act_prof_imp.cpp:159-179]()

## Table Features

### Counters

Tables can have associated counters that track:
- Byte count
- Packet count

These counters are incremented on table hit and can be queried or reset.

```
uint64_t counter_bytes, counter_packets;
table->query_counters(handle, &counter_bytes, &counter_packets);
```

Sources: [tests/test_tables.cpp:669-710](), [tests/test_tables.cpp:712-755]()

### Meters

Tables can have direct meters attached that implement:
- Token bucket algorithms
- Color marking (green, yellow, red)
- Rate limiting

```
std::vector<Meter::rate_config_t> rates = {
    {info_rate, burst_size}, // CIR/CBS
    {peak_rate, burst_size}  // PIR/PBS
};
table->set_meter_rates(handle, rates);
```

Sources: [tests/test_tables.cpp:757-836](), [PI/src/pi_meter_imp.cpp:123-151]()

### Default Entries

Tables support default entries that are used when no match is found:

```
table->set_default_action(&action_fn, action_data);
```

Default entries can be:
- Non-const: Modifiable at runtime
- Const action function: The action can't be changed, but parameters can
- Const entry: Neither action nor parameters can be changed

Sources: [tests/test_tables.cpp:534-631]()

## Control Flow Nodes

Tables can specify the next control flow node to execute based on match results:

```mermaid
graph TD
    Table["Match Table"] -->|"Hit"| HitNode["Hit Node"]
    Table -->|"Miss"| MissNode["Miss Node"]
    Table -->|"Default Miss"| DefaultMissNode["Default Miss Node"]
    
    subgraph "Control Flow Specification"
        set_next_node["table->set_next_node(action_id, next_node)"]
        set_next_node_hit["table->set_next_node_hit(next_node)"]
        set_next_node_miss["table->set_next_node_miss(next_node)"]
        set_next_node_miss_default["table->set_next_node_miss_default(next_node)"]
    end
</mermaid>

This enables the implementation of control flow in the packet processing pipeline.

Sources: [tests/test_tables.cpp:484-533]()

## Table Entry Timeouts and Aging

Tables support entry timeouts through:
- TTL (Time-To-Live): Entries can have a lifetime
- Aging: A mechanism to remove stale entries

```
// Set TTL for entry
table->mt_set_entry_ttl(table_name, handle, ttl_ms);
```

Sources: [PI/src/pi_tables_imp.cpp:151-175]()

## PI (Program Independent) Interfaces

BMv2 provides Program Independent interfaces for table manipulation from the control plane:

```mermaid
graph TD
    subgraph "Control Plane"
        PI["PI/P4Runtime Interface"]
        Thrift["Thrift Interface"]
    end
    
    subgraph "BMv2 Table Implementation"
        DirectTables["Direct Tables"]
        IndirectTables["Indirect Tables"]
        ActionProfiles["Action Profiles"]
    end
    
    PI --> DirectTables
    PI --> IndirectTables
    PI --> ActionProfiles
    Thrift --> DirectTables
    Thrift --> IndirectTables
    Thrift --> ActionProfiles
</mermaid>

The PI layer translates protocol-independent table operations into specific BMv2 table operations.

Sources: [PI/src/pi_tables_imp.cpp:177-222](), [PI/src/pi_tables_imp.cpp:224-256]()

## Summary

BMv2 implements a flexible and extensible table architecture that supports:
- Multiple table types: direct, indirect, and indirect with selector
- Various match types: exact, LPM, ternary, and range
- Rich features: counters, meters, entry aging
- Control flow integration

This implementation supports the full range of P4 table capabilities while providing a clean abstraction for the control plane interfaces.

---

# Page: Actions and Primitives

# Actions and Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bm/bm_sim/data.h](include/bm/bm_sim/data.h)
- [include/bm/bm_sim/deparser.h](include/bm/bm_sim/deparser.h)
- [include/bm/bm_sim/expressions.h](include/bm/bm_sim/expressions.h)
- [src/bm_sim/deparser.cpp](src/bm_sim/deparser.cpp)
- [src/bm_sim/expressions.cpp](src/bm_sim/expressions.cpp)
- [tests/test_actions.cpp](tests/test_actions.cpp)
- [tests/test_conditionals.cpp](tests/test_conditionals.cpp)
- [tests/test_data.cpp](tests/test_data.cpp)
- [tests/test_expressions.cpp](tests/test_expressions.cpp)

</details>



This page documents the action functions and primitive operations available in the BMv2 (Behavioral Model version 2) switch implementation. Actions are fundamental components of the P4 match-action architecture that define what operations should be performed on packets when a match occurs. Primitives are the basic building blocks that actions use to perform specific operations.

For information about Match-Action Tables that use these actions, see [Table Types and Implementation](#3.1).

## Action Architecture Overview

```mermaid
classDiagram
    class ActionPrimitive {
        <<interface>>
        +operator()
    }
    
    class ActionFn {
        -primitives: vector~ActionPrimitive~
        -parameter_info: vector
        -num_params: size_t
        +execute(Packet*)
        +push_back_primitive(ActionPrimitive*)
    }
    
    class ActionFnEntry {
        -action_fn: ActionFn*
        -action_data: vector~Data~
        +operator()(Packet*)
    }
    
    class SetField {
        +operator()(Field&, const Data&)
    }
    
    class Add {
        +operator()(Field&, const Data&, const Data&)
    }
    
    class RemoveHeader {
        +operator()(Header&)
    }
    
    ActionPrimitive <|-- SetField
    ActionPrimitive <|-- Add
    ActionPrimitive <|-- RemoveHeader
    ActionFn o-- ActionPrimitive
    ActionFnEntry o-- ActionFn
    
    note for ActionFn "Central class that represents\na P4 action function"
    note for ActionFnEntry "Entry point for action execution,\nholds action data parameters"
    note for ActionPrimitive "Base interface for all\naction primitives"
```

Sources: [tests/test_actions.cpp:39-186](), [src/bm_sim/deparser.cpp:39-48]()

The action architecture in BMv2 consists of three key components:

1. **ActionPrimitive**: The base interface that all primitive operations implement. Each primitive defines an `operator()` method that performs a specific operation.

2. **ActionFn**: Represents a P4 action function. It contains a sequence of primitive operations that will be executed when the action is applied.

3. **ActionFnEntry**: A wrapper around ActionFn that includes runtime action data (parameters). This is what gets executed when a table matches and selects an action.

## Action Functions

An `ActionFn` is the core class that represents a P4 action. It holds a sequence of primitive operations and the parameters they need.

```mermaid
sequenceDiagram
    participant Table as "Match Table"
    participant Entry as "ActionFnEntry"
    participant Action as "ActionFn"
    participant Primitive1 as "Primitive 1"
    participant Primitive2 as "Primitive 2"
    
    Table->>Entry: operator()(packet)
    Entry->>Action: execute(packet, action_data)
    Action->>Primitive1: operator()(args...)
    Note right of Primitive1: Primitives modify packet<br>fields, headers, or other state
    Action->>Primitive2: operator()(args...)
    Action->>Entry: Return
    Entry->>Table: Return
```

Sources: [tests/test_actions.cpp:205-213](), [tests/test_actions.cpp:264-268]()

Action functions can:
- Contain multiple primitive operations
- Accept parameters from match table entries
- Operate on packet headers, metadata, and other state

### Parameters

Actions can use different types of parameters:

| Parameter Type | Description | Example |
|----------------|-------------|---------|
| Field | Reference to a header field | `testActionFn.parameter_push_back_field(testHeader1, 3)` |
| Const | Constant value | `testActionFn.parameter_push_back_const(value)` |
| Action Data | Runtime value from match entry | `testActionFn.parameter_push_back_action_data(0)` |
| Header | Reference to a whole header | `testActionFn.parameter_push_back_header(testHeader1)` |
| Register | Reference to a register | `testActionFn.parameter_push_back_register_ref(&register_array, register_idx)` |
| Expression | Arithmetic or logical expression | `testActionFn.parameter_push_back_expression(std::move(expr))` |
| Stack | Reference to a header stack | `testActionFn.parameter_push_back_header_stack(testHeaderStack)` |

Sources: [tests/test_actions.cpp:250-306](), [tests/test_actions.cpp:373-389]()

## Action Primitives

Action primitives are the basic operations that can be performed within P4 actions. BMv2 includes a variety of built-in primitives and allows new ones to be registered.

### Core Primitives

Below are some of the core primitives available in BMv2:

| Primitive | Description | Operation |
|-----------|-------------|-----------|
| SetField | Sets a field to a specific value | `f.set(d)` |
| Set | Sets any Data object to a value | `f.set(d)` |
| Add | Adds two values and stores the result | `f.add(d1, d2)` |
| RemoveHeader | Marks a header as invalid | `hdr.mark_invalid()` |
| CopyHeader | Copies content between headers | Copies all fields from source to destination |
| Pop | Removes a header from a stack | `stack.pop_front()` |
| ExecuteMeter | Executes a meter on a packet | `dst.set(meter_array.execute_meter(packet, idx))` |

Sources: [tests/test_actions.cpp:39-138](), [tests/test_actions.cpp:505-524]()

### Data Operations

The `Data` class provides a rich set of operations that primitives can use:

```mermaid
classDiagram
    class Data {
        +value: Bignum
        +arith: bool
        +add(Data, Data)
        +sub(Data, Data)
        +bit_and(Data, Data)
        +bit_or(Data, Data)
        +bit_xor(Data, Data)
        +bit_neg(Data)
        +shift_left(Data, Data)
        +shift_right(Data, Data)
        +set(T value)
        +get~T~()
    }
    
    class Field {
        +set(T value)
        +get~T~()
    }
    
    Data <|-- Field
    
    note for Data "Base class for all data objects"
    note for Field "Specialized Data for header fields"
```

Sources: [include/bm/bm_sim/data.h:59-452](), [tests/test_data.cpp:29-206]()

### Creating Custom Primitives

Custom primitives can be created by inheriting from `ActionPrimitive` and registering them:

1. Define a class inheriting from `ActionPrimitive` with template parameters for arguments
2. Implement the `operator()` method
3. Register the primitive using the `REGISTER_PRIMITIVE` macro

Example from the test code:

```cpp
class SetField : public ActionPrimitive<Field &, const Data &> {
  void operator ()(Field &f, const Data &d) override {
    f.set(d);
  }
};

REGISTER_PRIMITIVE(SetField);
```

The template parameters define what arguments the primitive accepts. The above example accepts a field reference and a data constant.

Sources: [tests/test_actions.cpp:39-45](), [tests/test_actions.cpp:933-940]()

## Expressions and Conditionals

BMv2 supports complex expressions within actions using the `Expression` class hierarchy.

### Expression Types

There are different types of expressions:

| Type | Description | Usage |
|------|-------------|-------|
| ArithExpression | Arithmetic expressions | Evaluate to a Data value |
| BoolExpression | Boolean expressions | Evaluate to true/false |
| Expression | Base class | Supports all expression types |

Sources: [include/bm/bm_sim/expressions.h:139-226](), [tests/test_conditionals.cpp:22-745]()

### Expression Operations

Expressions support various operations:

```mermaid
graph TD
    subgraph "Expression Operations"
        LDF["Load Data (field, const, etc.)"] --> OP["Operations (add, sub, and, etc.)"]
        OP --> EVAL["Evaluation (eval_bool, eval_arith)"]
    end
    
    subgraph "Opcode Categories"
        LOAD["Load Opcodes (LOAD_FIELD, LOAD_CONST)"] 
        ARITH["Arithmetic Opcodes (ADD, SUB, MUL)"]
        CMP["Comparison Opcodes (EQ_DATA, GT_DATA)"]
        LOGIC["Logical Opcodes (AND, OR, NOT)"]
        BIT["Bitwise Opcodes (BIT_AND, BIT_OR, BIT_XOR)"]
    end
```

Sources: [include/bm/bm_sim/expressions.h:42-67](), [src/bm_sim/expressions.cpp:36-104]()

## Execution Flow and Thread Safety

### Action Execution

When an action is executed:

1. The `ActionFnEntry::operator()` is called with a packet
2. The entry calls `ActionFn::execute` with the action data
3. Each primitive in the action is executed in sequence
4. Primitives modify packet headers, metadata, or other state

### Thread Safety

BMv2 includes mechanisms for thread-safe access to shared resources like registers:

```mermaid
sequenceDiagram
    participant T1 as "Thread 1"
    participant RA as "RegisterArray"
    participant T2 as "Thread 2"
    
    T1->>RA: lock()
    Note right of RA: Registry locked for Thread 1
    T1->>RA: access register
    T2->>RA: lock() (blocks)
    T1->>RA: unlock()
    Note right of RA: Registry unlocked
    RA->>T2: lock granted
    T2->>RA: access register
    T2->>RA: unlock()
```

Sources: [tests/test_actions.cpp:796-827](), [tests/test_actions.cpp:853-997]()

BMv2 provides the `RegisterSync` class to manage concurrent access to registers. Actions that access registers acquire a lock before accessing the register array.

## Usage in Deparser

Actions are also used in the deparser component to perform operations on the packet before it's serialized:

```mermaid
graph TD
    subgraph "Deparser Flow"
        DM["Deparser Method Calls"] --> CS["Update Checksums"]
        CS --> SR["Serialize Headers"]
    end
    
    subgraph "Deparser Components"
        DO["DeparserOp"]
        DMC["DeparserOpMethodCall"]
        AF["ActionFn"]
        RS["RegisterSync"]
        
        DO <|-- DMC
        DMC o-- AF
        DMC -- "manages concurrency" --> RS
    end
```

Sources: [src/bm_sim/deparser.cpp:20-116](), [include/bm/bm_sim/deparser.h:50-84]()

Actions can be added to a deparser to perform operations such as checksum calculation or header transformations before packet serialization.

## Conclusion

Actions and Primitives form the core of BMv2's packet processing capabilities. Actions define what operations to perform on packets, while primitives are the building blocks that implement specific operations. Understanding this architecture is essential for implementing P4 programs on BMv2 and developing custom switch behaviors.

---

# Page: Calculations and Checksums

# Calculations and Checksums

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bm/bm_sim/calculations.h](include/bm/bm_sim/calculations.h)
- [src/bm_sim/calculations.cpp](src/bm_sim/calculations.cpp)
- [tests/test_calculations.cpp](tests/test_calculations.cpp)
- [tests/test_checksums.cpp](tests/test_checksums.cpp)

</details>



This document provides detailed information about the calculation and checksum mechanisms in the bmv2 (Behavioral Model v2) implementation. Calculations are used for computing hash values over specified packet fields, while checksums are specialized calculations used for verifying packet integrity. Both are fundamental components used in various P4 data plane operations such as hash-based selection, checksumming, and fingerprinting.

## Architecture Overview

The Calculations and Checksums subsystem implements hash functions and checksum algorithms that operate on packet data. It provides a framework for building calculation inputs from various packet elements (fields, headers, payload) and applying hash functions to them.

```mermaid
graph TD
    subgraph "Calculation Framework"
        Calculation["Calculation Classes"]
        BufBuilder["BufBuilder"]
        RawCalc["RawCalculationIface"]
        HashFunctions["Hash Functions"]
        
        BufBuilder --> |"builds input buffer"| Calculation
        Calculation --> |"uses"| RawCalc
        RawCalc --> |"implements"| HashFunctions
    end
    
    subgraph "Checksum Implementations"
        CalcBasedChecksum["CalcBasedChecksum"]
        IPv4Checksum["IPv4Checksum"]
        
        CalcBasedChecksum --> |"uses"| Calculation
    end
    
    subgraph "Usage"
        Parser["Parser"]
        MatchAction["Match-Action Pipeline"]
        Deparser["Deparser"]
        
        Parser --> |"verify checksums"| CalcBasedChecksum
        MatchAction --> |"compute hashes"| Calculation
        Deparser --> |"update checksums"| CalcBasedChecksum
    end
    
    class Calculation,HashFunctions,BufBuilder importance-high;
```

Sources: [include/bm/bm_sim/calculations.h:54-411](), [src/bm_sim/calculations.cpp:38-624]()

## Buffer Builder

The `BufBuilder` class is responsible for constructing byte buffers from various packet elements. These buffers serve as input to hash calculations and checksums.

```mermaid
classDiagram
    class BufBuilder {
        +push_back_field(header_id_t header, int field_offset)
        +push_back_constant(ByteContainer& v, size_t nbits)
        +push_back_header(header_id_t header)
        +append_payload()
        +operator()(Packet& pkt, ByteContainer* buf)
    }
    
    class BufBuilderEntry {
        <<variant>>
        field_t
        constant_t
        header_t
    }
    
    class Deparse {
        +operator()(field_t&)
        +operator()(constant_t&)
        +operator()(header_t&)
    }
    
    BufBuilder --> "many" BufBuilderEntry : contains
    BufBuilder --> Deparse : uses
```

The `BufBuilder` accepts the following inputs:

1. **Fields**: Individual fields from packet headers
2. **Constants**: Fixed byte values 
3. **Headers**: Entire packet headers
4. **Payload**: The packet payload

When a calculation is executed, the `BufBuilder` extracts the specified elements from the packet and concatenates them to form a buffer, which is then passed to the calculation algorithm.

Sources: [include/bm/bm_sim/calculations.h:233-261](), [src/bm_sim/calculations.cpp:41-127]()

## Calculation Classes

The calculation system uses a hierarchical structure to implement the calculation logic:

```mermaid
classDiagram
    class Calculation_~T~ {
        +output(Packet& pkt): T
        +get_raw_calculation(): RawCalculationIface~T~*
    }
    
    class Calculation {
        +Calculation(BufBuilder& builder, string& hash_name)
    }
    
    class NamedCalculation {
        +NamedCalculation(string& name, p4object_id_t id, BufBuilder& builder, string& hash_name)
    }
    
    class NamedP4Object {
        +get_name(): string
        +get_id(): p4object_id_t
    }
    
    class RawCalculationIface~T~ {
        +output(char* buffer, size_t s): T
        +clone(): unique_ptr~RawCalculationIface~T~~
    }
    
    class RawCalculation~T, HashFn~ {
        +get_hash_fn(): HashFn&
    }
    
    Calculation_ <|-- Calculation
    NamedP4Object <|-- NamedCalculation
    Calculation_ <|-- NamedCalculation
    RawCalculationIface <|-- RawCalculation
    Calculation_ --> RawCalculationIface : uses
```

- **`Calculation_<T>`**: Template base class that combines a `BufBuilder` and a raw calculation
- **`Calculation`**: Non-named calculation (uses `uint64_t` as the output type)
- **`NamedCalculation`**: Named calculation that extends `NamedP4Object`
- **`RawCalculationIface<T>`**: Interface for raw calculations with given output type
- **`RawCalculation<T, HashFn>`**: Implementation of `RawCalculationIface` using a hash functor

The calculation process works as follows:
1. The `BufBuilder` constructs an input buffer from packet fields
2. The buffer is passed to the raw calculation implementation
3. The raw calculation applies a hash function to produce the result

Sources: [include/bm/bm_sim/calculations.h:262-342](), [src/bm_sim/calculations.cpp:603-622]()

## Hash Functions

The system includes multiple hash function implementations:

| Hash Function | Description | Output Size |
|---------------|-------------|-------------|
| `identity` | Identity function (returns input as integer) | 64-bit |
| `xxh64` | XXHash algorithm (fast non-cryptographic hash) | 64-bit |
| `crc16` | CRC-16 with standard parameters | 16-bit |
| `crc32` | CRC-32 with standard parameters | 32-bit |
| `crcCCITT` | CRC-CCITT variant | 16-bit |
| `cksum16` | Internet checksum (one's complement sum) | 16-bit |
| `csum16` | Alias for cksum16 | 16-bit |
| `xor16` | XOR-based 16-bit hash | 16-bit |
| `xor32` | XOR-based 32-bit hash | 32-bit |
| `toeplitz` | Toeplitz hash (used in RSS) | 32-bit |
| `round_robin` | Simple counter (increments each call) | 64-bit |
| `round_robin_consistent` | Consistent round robin | 64-bit |

Each hash function is registered with the `CalculationsMap` singleton using the `REGISTER_HASH` macro:

```mermaid
graph TD
    subgraph "Hash Function Registration"
        REGISTER_HASH["REGISTER_HASH macro"] --> |"registers"| CalcMap["CalculationsMap"]
        CalcMap --> |"stores"| HashFuncs["Hash Functions"]
        HashFuncs --> |"includes"| XXH64["xxh64"]
        HashFuncs --> |"includes"| CRC16["crc16"]
        HashFuncs --> |"includes"| CRC32["crc32"]
        HashFuncs --> |"includes"| CKSUM16["cksum16"]
        HashFuncs --> |"includes"| Other["..."]
    end
    
    subgraph "Calculation Creation"
        P4Program["P4 Program"] --> |"defines"| FieldListCalc["field_list_calculation"]
        FieldListCalc --> |"specifies"| HashName["Hash Algorithm Name"]
        HashName --> |"looks up"| CalcMap
        CalcMap --> |"creates"| RawCalc["RawCalculation"]
    end
```

Hash functions are implemented as functors (classes with an `operator()` method) that conform to the signature:

```cpp
uint_X_t operator()(const char *buf, size_t s) const
```

The system verifies that hash functions have the correct signature at compile time using template metaprogramming techniques.

Sources: [src/bm_sim/calculations.cpp:129-515](), [src/bm_sim/calculations.cpp:520-543]()

## Customizable CRC Functions

The system includes support for configurable CRC functions with the following parameters:

```mermaid
classDiagram
    class CustomCrcMgr~T~ {
        <<template>>
        +update_config(NamedCalculation*, crc_config_t&): CustomCrcErrorCode
        +update_config(RawCalculationIface*, crc_config_t&): CustomCrcErrorCode
    }
    
    class crc_config_t~T~ {
        +T polynomial
        +T initial_remainder
        +T final_xor_value
        +bool data_reflected
        +bool remainder_reflected
    }
    
    class crc_custom~T~ {
        +operator()(char* buf, size_t len): T
        +update_config(crc_config_t& config)
    }
    
    CustomCrcMgr --> crc_config_t : uses
    CustomCrcMgr --> crc_custom : configures
    crc_custom --> crc_config_t : stores
```

The system supports:
- `crc8_custom` (8-bit CRC)
- `crc16_custom` (16-bit CRC)
- `crc32_custom` (32-bit CRC)
- `crc64_custom` (64-bit CRC)

Each has configurable parameters:
- **Polynomial**: The CRC polynomial
- **Initial Remainder**: Initial value for CRC computation
- **Final XOR Value**: Value to XOR with the final remainder
- **Data Reflected**: Whether to reflect input data bits
- **Remainder Reflected**: Whether to reflect the remainder bits

The default settings for each CRC width match standard CRC implementations. For example, `crc16_custom` defaults to CRC-16 (polynomial 0x8005, initial remainder 0, final XOR 0, with reflection).

Sources: [src/bm_sim/calculations.cpp:158-285](), [src/bm_sim/calculations.cpp:558-584]()

## Toeplitz Hash Configuration

The system includes a Toeplitz hash implementation that can be configured with a custom key:

```mermaid
classDiagram
    class ToeplitzMgr {
        +update_key(NamedCalculation*, key_t&): ToeplitzErrorCode
        +update_key(RawCalculationIface*, key_t&): ToeplitzErrorCode
    }
    
    class toeplitz {
        +operator()(char* buf, size_t len): uint32_t
        +update_key(key_t& key): ToeplitzErrorCode
    }
    
    ToeplitzMgr --> toeplitz : configures
```

The Toeplitz hash is commonly used in Receive Side Scaling (RSS) for network load balancing. The hash key must be:
- Non-empty
- Multiple of 4 bytes in size

Sources: [src/bm_sim/calculations.cpp:401-467](), [src/bm_sim/calculations.cpp:585-601]()

## Checksum Implementation

Checksums are specialized calculations used primarily for packet integrity verification. The system implements two types:

```mermaid
classDiagram
    class Checksum {
        <<interface>>
        +verify(Packet& pkt): bool
        +update(Packet* pkt)
        +get_name(): string
    }
    
    class CalcBasedChecksum {
        -NamedCalculation* calculation
        -header_id_t header_id
        -int field_offset
        +verify(Packet& pkt): bool
        +update(Packet* pkt)
    }
    
    class IPv4Checksum {
        -header_id_t header_id
        -int field_offset
        +verify(Packet& pkt): bool
        +update(Packet* pkt)
    }
    
    Checksum <|-- CalcBasedChecksum
    Checksum <|-- IPv4Checksum
    CalcBasedChecksum --> NamedCalculation : uses
```

1. **IPv4Checksum**: Specialized implementation for IPv4 header checksums
2. **CalcBasedChecksum**: General implementation that uses a `NamedCalculation`

Checksums support two main operations:
- **Verify**: Checks if the computed checksum matches the stored checksum in the packet
- **Update**: Computes and updates the checksum field in the packet

Checksums can also be conditionally applied based on an expression. For instance, TCP checksum verification might only be performed if the TCP header is valid.

Sources: [tests/test_checksums.cpp:47-428]()

## Usage Example: TCP Checksum

Below is an example showing how a TCP checksum calculation is set up:

```mermaid
graph TD
    subgraph "TCP Checksum Setup"
        Builder["BufBuilder"] --> |"add"| SrcIP["ipv4.srcAddr"]
        Builder --> |"add"| DstIP["ipv4.dstAddr"]
        Builder --> |"add"| Protocol["ipv4.protocol"]
        Builder --> |"add"| TCPLength["TCP Length"]
        Builder --> |"add"| TCPHeader["TCP Header Fields"]
        Builder --> |"add"| Payload["Packet Payload"]
        
        Builder --> Calc["NamedCalculation\n(cksum16)"]
        Calc --> Checksum["CalcBasedChecksum"]
        
        Packet["Packet"] --> |"verify"| Checksum
        Packet --> |"update"| Checksum
    end
```

The TCP checksum calculation includes:
1. IPv4 source and destination addresses
2. A protocol byte (6 for TCP)
3. The TCP length (header + payload)
4. All TCP header fields (except the checksum field itself)
5. The TCP payload

This matches the TCP checksum specification from RFC 793.

Sources: [tests/test_checksums.cpp:118-144]()

## Registration and Management

Calculations are registered and managed through the `CalculationsMap` singleton:

```mermaid
classDiagram
    class CalculationsMap {
        +get_instance(): CalculationsMap*
        +register_one(char* name, unique_ptr~MyC~ c): bool
        +get_copy(string& name): unique_ptr~MyC~
    }
    
    class REGISTER_HASH {
        <<macro>>
    }
    
    REGISTER_HASH --> CalculationsMap : registers
```

The `REGISTER_HASH` macro registers a hash function with the `CalculationsMap`. This allows hash functions to be looked up by name when parsing P4 program JSON configurations.

Sources: [include/bm/bm_sim/calculations.h:289-300](), [src/bm_sim/calculations.cpp:603-622]()

## Calculation Process Flow

The overall process for performing a calculation follows these steps:

```mermaid
sequenceDiagram
    participant P as Packet
    participant C as Calculation
    participant B as BufBuilder
    participant R as RawCalculation
    participant H as HashFunction
    
    P->>C: output(packet)
    C->>B: operator()(packet, &buffer)
    B->>P: extract fields, headers, constants
    B-->>C: return buffer
    C->>R: output(buffer.data(), buffer.size())
    R->>H: hash(buffer.data(), buffer.size())
    H-->>R: hash_value
    R-->>C: hash_value
    C-->>P: hash_value
```

This flow demonstrates how a calculation extracts the relevant data from a packet, builds an input buffer, and applies a hash function to produce the final result.

Sources: [include/bm/bm_sim/calculations.h:262-312](), [src/bm_sim/calculations.cpp:114-127]()

## Adding New Hash Functions

To add a new hash function to the system, you need to:

1. Define a functor class with the correct signature:
```cpp
struct my_hash {
  uint32_t operator()(const char *buf, size_t len) const {
    // Hash implementation
    return hash_value;
  }
};
```

2. Register the hash function using the `REGISTER_HASH` macro:
```cpp
REGISTER_HASH(my_hash);
```

The system will automatically verify that your hash function has the correct signature and make it available for use in calculations.

Sources: [include/bm/bm_sim/calculations.h:333-341]()

## Summary

The Calculations and Checksums subsystem in bmv2 provides a flexible framework for implementing hash-based operations and checksum verification in P4 programs. Key components include:

1. **BufBuilder**: Constructs input buffers from various packet elements
2. **Calculation classes**: Coordinate the buffer building and hash calculation
3. **Hash functions**: Perform the actual hash calculations 
4. **Checksum implementations**: Specialized calculations for packet integrity verification

The system supports a wide range of hash algorithms and provides mechanisms for customizing CRC calculations to meet specific requirements.

---

# Page: Target Implementations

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

# Page: SimpleSwitch

# SimpleSwitch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Doxyfile](Doxyfile)
- [Doxymain.md](Doxymain.md)
- [docs/runtime_CLI.md](docs/runtime_CLI.md)
- [docs/simple_switch.md](docs/simple_switch.md)
- [include/bm/bm_sim/queueing.h](include/bm/bm_sim/queueing.h)
- [targets/README.md](targets/README.md)
- [targets/l2_switch/l2_switch.cpp](targets/l2_switch/l2_switch.cpp)
- [targets/simple_router/simple_router.cpp](targets/simple_router/simple_router.cpp)
- [targets/simple_switch/simple_switch.cpp](targets/simple_switch/simple_switch.cpp)
- [targets/simple_switch/simple_switch.h](targets/simple_switch/simple_switch.h)
- [targets/simple_switch/sswitch_CLI.py](targets/simple_switch/sswitch_CLI.py)
- [targets/simple_switch/thrift/simple_switch.thrift](targets/simple_switch/thrift/simple_switch.thrift)
- [targets/simple_switch/thrift/src/SimpleSwitch_server.cpp](targets/simple_switch/thrift/src/SimpleSwitch_server.cpp)
- [tests/test_queueing.cpp](tests/test_queueing.cpp)

</details>



SimpleSwitch is the standard target implementation in the BMv2 (Behavioral Model version 2) framework. It implements a software switch that can execute P4_14 and P4_16 programs with the v1model architecture. This document describes the internal architecture, key components, and implementation details of SimpleSwitch.

For information about using SimpleSwitch with gRPC, see [SimpleSwitch with gRPC](#4.3). For information about PSA (Portable Switch Architecture) implementation, see [PSA Switch](#4.2).

## Architecture Overview

SimpleSwitch implements a multi-threaded packet processing architecture that follows the abstract switch model as defined in the P4_14 specification and the v1model architecture in P4_16.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Physical Ports"
        Ingress["Physical Ingress Port"]
        Egress["Physical Egress Port"]
    end
    
    subgraph "SimpleSwitch Architecture"
        Input["InputBuffer"]
        IngressT["Ingress Thread"]
        EgressT["Egress Threads (x4)"]
        TransmitT["Transmit Thread"]
        
        subgraph "Processing Pipeline"
            Parser["Parser"]
            Ingress_MAU["Ingress Pipeline"]
            PRE["Packet Replication Engine (PRE)"]
            EgressBuffers["Egress Buffers"]
            Egress_MAU["Egress Pipeline"]
            Deparser["Deparser"]
            OutputBuffer["Output Buffer"]
        end
    end
    
    Ingress --> Input
    Input --> IngressT
    IngressT --> Parser
    Parser --> Ingress_MAU
    Ingress_MAU --> PRE
    PRE --> EgressBuffers
    EgressBuffers --> EgressT
    EgressT --> Egress_MAU
    Egress_MAU --> Deparser
    Deparser --> OutputBuffer
    OutputBuffer --> TransmitT
    TransmitT --> Egress
```

Sources: [targets/simple_switch/simple_switch.cpp:201-234](), [targets/simple_switch/simple_switch.h:62-201]()

### Threading Model

SimpleSwitch uses multiple threads to process packets:

1. **Main Thread**: Initializes the switch and creates worker threads
2. **Ingress Thread**: Processes the parser and ingress pipeline for all packets 
3. **Egress Threads**: Multiple threads (4 by default) process the egress pipeline
4. **Transmit Thread**: Handles packet transmission to output ports

Sources: [targets/simple_switch/simple_switch.cpp:274-304]()

## Key Components

### SimpleSwitch Class

The `SimpleSwitch` class is the main implementation of the switch target. It derives from the base `Switch` class and orchestrates the packet processing components.

```mermaid
classDiagram
    class Switch {
        +receive_(port_t, const char*, int)
        +start_and_return_()
        +swap_notify_()
        +reset_target_state_()
    }
    
    class SimpleSwitch {
        -port_t drop_port
        -InputBuffer* input_buffer
        -QueueingLogicPriRL egress_buffers
        -Queue output_buffer
        -McSimplePreLAG* pre
        -MirroringSessions* mirroring_sessions
        +receive_(port_t, const char*, int)
        +start_and_return_()
        +swap_notify_()
        +reset_target_state_()
        -ingress_thread()
        -egress_thread(size_t)
        -transmit_thread()
        +mirroring_add_session()
        +mirroring_delete_session()
        +set_egress_queue_depth()
        +set_egress_queue_rate()
    }
    
    Switch <|-- SimpleSwitch
```

Sources: [targets/simple_switch/simple_switch.h:62-201]()

### Buffer Components

SimpleSwitch uses three main buffer components to manage packets at different stages:

#### 1. InputBuffer

The `InputBuffer` class handles incoming packets with two priority queues:
- High priority queue: For resubmit and recirculate packets
- Low priority queue: For normal packets

```mermaid
classDiagram
    class InputBuffer {
        -capacity_hi
        -capacity_lo
        -queue_hi
        -queue_lo
        +push_front(PacketType, std::unique_ptr<Packet>)
        +pop_back(std::unique_ptr<Packet>*)
    }
    
    class PacketType {
        <<enumeration>>
        NORMAL
        RESUBMIT
        RECIRCULATE
        SENTINEL
    }
```

Sources: [targets/simple_switch/simple_switch.cpp:125-199]()

#### 2. Egress Buffers

The egress buffers use `QueueingLogicPriRL` to support:
- Multiple egress ports
- Priority queueing within each port
- Rate limiting for traffic shaping

Sources: [targets/simple_switch/simple_switch.cpp:210-211](), [include/bm/bm_sim/queueing.h:252-614]()

#### 3. Output Buffer

A simple FIFO queue that holds packets ready for transmission.

Sources: [targets/simple_switch/simple_switch.cpp:211]()

### MirroringSessions

The `MirroringSessions` class manages packet cloning (mirroring) sessions:

```mermaid
classDiagram
    class MirroringSessions {
        -std::unordered_map<mirror_id_t, MirroringSessionConfig> sessions_map
        +add_session(mirror_id_t, MirroringSessionConfig)
        +delete_session(mirror_id_t)
        +get_session(mirror_id_t, MirroringSessionConfig*)
    }
    
    class MirroringSessionConfig {
        +port_t egress_port
        +bool egress_port_valid
        +unsigned int mgid
        +bool mgid_valid
    }
```

Sources: [targets/simple_switch/simple_switch.cpp:77-116](), [targets/simple_switch/simple_switch.h:69-74]()

### Packet Replication Engine

SimpleSwitch uses `McSimplePreLAG` as the Packet Replication Engine to support multicast functionality.

Sources: [targets/simple_switch/simple_switch.cpp:219]()

## Packet Processing Flow

### Complete Packet Flow

```mermaid
graph TB
    Rx["RX Packet"] --> InputBuffer
    InputBuffer --> IngressThread
    
    subgraph "Ingress Processing"
        IngressThread --> Parser
        Parser --> IngressPipeline["Ingress Pipeline"]
        IngressPipeline --> |"egress_spec != drop_port"| Forward["Forward Packet"]
        IngressPipeline --> |"egress_spec == drop_port"| Drop["Drop Packet"]
        IngressPipeline --> |"mcast_grp != 0"| Multicast["Multicast"]
        IngressPipeline --> |"Resubmit"| Resubmit
        Resubmit --> InputBuffer
        IngressPipeline --> |"Clone"| IngressClone["Ingress Clone"]
        IngressClone --> EgressBuffers
    end
    
    Forward --> EgressBuffers
    Multicast --> |"Copy 1, port X"| EgressBuffers
    Multicast --> |"Copy 2, port Y"| EgressBuffers
    
    EgressBuffers --> EgressThread
    
    subgraph "Egress Processing"
        EgressThread --> EgressPipeline["Egress Pipeline"]
        EgressPipeline --> |"egress_spec != drop_port"| Deparser
        EgressPipeline --> |"egress_spec == drop_port"| DropE["Drop Packet"]
        EgressPipeline --> |"Clone"| EgressClone["Egress Clone"]
        EgressClone --> EgressBuffers
        EgressPipeline --> |"Recirculate"| Recirculate
        Recirculate --> InputBuffer
        Deparser --> OutputBuffer
    end
    
    OutputBuffer --> TransmitThread
    TransmitThread --> Tx["TX Packet"]
```

Sources: [targets/simple_switch/simple_switch.cpp:459-769](), [docs/simple_switch.md:245-436]()

### Key Processing Steps

#### 1. Packet Reception

When a packet arrives at the switch, `receive_` method:
1. Creates a new packet with a unique packet ID
2. Initializes standard metadata fields (ingress_port, packet_length)
3. Pushes the packet to the input buffer

Sources: [targets/simple_switch/simple_switch.cpp:237-271]()

#### 2. Ingress Processing

The ingress thread:
1. Pops a packet from the input buffer
2. Gets parser and ingress pipeline from the loaded P4 program
3. Parses the packet
4. Applies the ingress pipeline
5. Processes special operations (clone, multicast, resubmit)
6. Enqueues packet to egress buffer based on egress_spec

Sources: [targets/simple_switch/simple_switch.cpp:479-641]()

#### 3. Egress Processing

The egress threads:
1. Pop packets from egress buffers
2. Apply the egress pipeline
3. Process special operations (clone, recirculate)
4. Deparse the packet
5. Push to output buffer

Sources: [targets/simple_switch/simple_switch.cpp:644-770]()

#### 4. Packet Transmission

The transmit thread:
1. Pops packets from the output buffer
2. Calls the transmit function to send packets out

Sources: [targets/simple_switch/simple_switch.cpp:384-396]()

## Special Packet Operations

### Multicast Replication

SimpleSwitch implements multicast using the PRE (Packet Replication Engine). When `mcast_grp` is set to a non-zero value, the packet is replicated to multiple egress ports according to the multicast group configuration.

Sources: [targets/simple_switch/simple_switch.cpp:460-476]()

### Cloning (Mirroring)

Cloning creates a copy of a packet:

1. **Ingress-to-Egress Cloning**: Creates a clone at the end of ingress processing
2. **Egress-to-Egress Cloning**: Creates a clone at the end of egress processing

Both types of cloning are configured using mirroring sessions.

Sources: [targets/simple_switch/simple_switch.cpp:528-587](), [targets/simple_switch/simple_switch.cpp:690-729]()

### Packet Resubmit

Resubmit allows a packet to be reprocessed by the ingress pipeline. The packet is restored to its state before parsing, and selected metadata fields can be preserved.

Sources: [targets/simple_switch/simple_switch.cpp:595-618]()

### Packet Recirculate

Recirculate sends a packet that has completed egress processing back to the ingress pipeline. The packet has all modifications from both ingress and egress processing.

Sources: [targets/simple_switch/simple_switch.cpp:741-766]()

## Metadata Fields

SimpleSwitch uses several types of metadata fields:

### Standard Metadata

These fields control packet processing:

| Field | Description |
|-------|-------------|
| `ingress_port` | Port on which packet arrived |
| `egress_spec` | Port to which packet should be sent |
| `egress_port` | Port to which packet is being sent (read-only in egress) |
| `instance_type` | Type of packet instance (normal, clone, resubmit, etc.) |
| `packet_length` | Size of the packet in bytes |
| `parser_error` | Error code from parser |
| `checksum_error` | 1 if a checksum error was detected, 0 otherwise |

Sources: [docs/simple_switch.md:76-137]()

### Intrinsic Metadata

Switch-specific metadata fields:

| Field | Description |
|-------|-------------|
| `ingress_global_timestamp` | Timestamp when packet arrived (in microseconds) |
| `egress_global_timestamp` | Timestamp when packet started egress processing |
| `mcast_grp` | Multicast group ID for replication |
| `egress_rid` | Replication ID (identifies multicast copies) |

Sources: [docs/simple_switch.md:152-190]()

### Queueing Metadata

Fields that provide information about packet queueing:

| Field | Description |
|-------|-------------|
| `enq_timestamp` | Timestamp when packet was enqueued |
| `enq_qdepth` | Queue depth when packet was enqueued |
| `deq_timedelta` | Time spent in queue (microseconds) |
| `deq_qdepth` | Queue depth when packet was dequeued |
| `qid` | Queue ID (for priority queueing) |

Sources: [docs/simple_switch.md:192-231]()

## Control Interfaces

SimpleSwitch provides several interfaces for control plane interaction:

### Thrift API

Allows control plane software to:
- Add/modify/delete table entries
- Read/write registers and counters
- Configure mirroring sessions
- Set queue parameters

Sources: [targets/simple_switch/thrift/simple_switch.thrift:37-62](), [targets/simple_switch/thrift/src/SimpleSwitch_server.cpp:39-158]()

### Command-Line Interface

SimpleSwitch CLI provides a command-line interface for:
- Table management
- Counter/meter/register access
- Multicast configuration
- Mirroring configuration
- Queue configuration

Sources: [targets/simple_switch/sswitch_CLI.py:42-146](), [docs/runtime_CLI.md:32-687]()

## Performance Tuning

SimpleSwitch provides several parameters for performance tuning:

### Queue Depth and Rate Control

The following methods allow controlling queue depths and rates:
- `set_egress_queue_depth`
- `set_egress_priority_queue_depth`
- `set_all_egress_queue_depths`
- `set_egress_queue_rate`
- `set_egress_priority_queue_rate`
- `set_all_egress_queue_rates`

Sources: [targets/simple_switch/simple_switch.cpp:330-366](), [docs/runtime_CLI.md:496-519]()

## Implementation Considerations

### Packet Buffer Size

When a packet is received, its buffer is sized to accommodate the original packet plus up to 512 additional bytes for header data.

Sources: [targets/simple_switch/simple_switch.cpp:242]()

### Priority Queueing

SimpleSwitch supports priority queuing via the `SSWITCH_PRIORITY_QUEUEING_SRC` configuration, which defaults to using the `intrinsic_metadata.priority` field.

Sources: [targets/simple_switch/simple_switch.h:43]()

### Multicast Implementation

SimpleSwitch uses a two-level multicast implementation with groups and nodes:
- Each multicast group contains references to multiple nodes
- Each node specifies an egress_rid value and a set of egress ports

Sources: [docs/runtime_CLI.md:25-295]()

### Differences Between Simple Switch and Simple Switch gRPC

The simple_switch_grpc process extends SimpleSwitch with a gRPC server that implements the P4Runtime API, while simple_switch only supports the Thrift API.

Sources: [docs/simple_switch.md:29-53]()

---

# Page: PSA Switch

# PSA Switch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Overview

This page documents the Portable Switch Architecture (PSA) implementation in BMv2, commonly known as the "PSA Switch". The PSA Switch provides a reference software implementation of the P4 Portable Switch Architecture specification, which defines a standard target architecture for P4 programs that enables portability across different hardware and software targets.

For information about the SimpleSwitch implementation, which is based on a different architecture model, see [SimpleSwitch](#4.1).

## PSA Switch Architecture

The PSA Switch implements the Portable Switch Architecture as defined in the PSA specification. It provides a multi-threaded packet processing pipeline with dedicated threads for ingress processing, egress processing, and packet transmission.

```mermaid
graph TD
    subgraph "PSA Switch Architecture"
        RM["Receive Method<br>receive_()"] --> IB["Input Buffer"]
        IB --> IT["Ingress Thread"]
        IT --> Parser["Ingress Parser"]
        Parser --> IM["Ingress Match-Action"]
        IM --> Deparser["Ingress Deparser"]
        Deparser --> Decision{"Packet<br>Decision"}
        
        Decision -->|"Drop"| Drop["Packet Dropped"]
        Decision -->|"Resubmit"| IB
        Decision -->|"Multicast"| MC["Multicast Engine<br>McSimplePreLAG"]
        Decision -->|"Unicast"| EB["Egress Buffers"]
        MC --> EB
        
        EB --> ET["Egress Thread"]
        ET --> EParser["Egress Parser"]
        EParser --> EM["Egress Match-Action"]
        EM --> EDeparser["Egress Deparser"]
        EDeparser --> EDecision{"Packet<br>Decision"}
        
        EDecision -->|"Drop"| EDrop["Packet Dropped"]
        EDecision -->|"Recirculate"| IB
        EDecision -->|"Normal"| OB["Output Buffer"]
        
        OB --> TT["Transmit Thread"]
        TT --> Out["Packet Out"]
        
        Clone1["Ingress<br>Clone Session"] -.- Deparser
        Clone1 --> EB
        
        Clone2["Egress<br>Clone Session"] -.- EDeparser
        Clone2 --> EB
    end

    class RM,Parser,IM,MC,EParser,EM,TT importance-high;
```

Sources: [targets/psa_switch/psa_switch.cpp:121-190](targets/psa_switch/psa_switch.cpp:121-190), [targets/psa_switch/psa_switch.cpp:373-627](targets/psa_switch/psa_switch.cpp:373-627)

### Core Components

The PSA Switch implementation consists of several key components that work together to implement the PSA specification:

```mermaid
classDiagram
    class Switch {
        <<base class>>
        +init_objects()
        +process_packet()
        +start_and_return_()
    }
    
    class PsaSwitch {
        -input_buffer: Queue
        -egress_buffers: QueueingLogic
        -output_buffer: Queue
        -pre: McSimplePreLAG
        -mirroring_sessions: MirroringSessions
        +receive_()
        +start_and_return_()
        +ingress_thread()
        +egress_thread()
        +transmit_thread()
        +multicast()
    }
    
    class MirroringSessions {
        -sessions_map: unordered_map
        +add_session()
        +delete_session()
        +get_session()
    }
    
    class PSA_Counter {
        -n_counters: Data
        -_counter: CounterArray
        +count()
        +get_counter()
        +reset_counters()
    }
    
    class PSA_Meter {
        -n_meters: Data
        -_meter: MeterArray
        +execute()
    }
    
    class PSA_Hash {
        -algo: string
        -calc: CalculationsMap::MyC
        +get_hash()
        +get_hash_mod()
    }
    
    Switch <|-- PsaSwitch
    PsaSwitch *-- MirroringSessions
    PsaSwitch --> PSA_Counter : uses
    PsaSwitch --> PSA_Meter : uses
    PsaSwitch --> PSA_Hash : uses
```

Sources: [targets/psa_switch/psa_switch.h:64-284](targets/psa_switch/psa_switch.h:64-284), [targets/psa_switch/externs/psa_counter.h:32-62](targets/psa_switch/externs/psa_counter.h:32-62), [targets/psa_switch/externs/psa_hash.h:31-50](targets/psa_switch/externs/psa_hash.h:31-50)

## Packet Processing Pipeline

The PSA Switch implements a multi-threaded packet processing pipeline that follows the PSA specification. The pipeline includes ingress processing, egress processing, and packet transmission.

### Ingress Pipeline

The ingress pipeline in PSA Switch processes packets as follows:

1. The `ingress_thread` method dequeues packets from the input buffer
2. Packets are parsed by the ingress parser
3. The ingress match-action pipeline processes the packet
4. The ingress deparser serializes the packet for the next stage
5. Based on ingress decisions, packets can be:
   - Dropped (if `psa_ingress_output_metadata.drop` is set)
   - Resubmitted (if `psa_ingress_output_metadata.resubmit` is set)
   - Multicast (if `psa_ingress_output_metadata.multicast_group` is non-zero)
   - Unicast to a specific egress port (via `psa_ingress_output_metadata.egress_port`)
6. Ingress cloning is supported (if `psa_ingress_output_metadata.clone` is set)

```mermaid
sequenceDiagram
    participant IB as "Input Buffer"
    participant IP as "Ingress Parser"
    participant IM as "Ingress MAU"
    participant ID as "Ingress Deparser"
    participant PRE as "Packet Replication Engine"
    participant EB as "Egress Buffer"
    
    IB->>+IP: Packet
    Note over IP: parse_ethernet, parse_ipv4, etc.
    IP->>+IM: PHV with parsed headers
    Note over IM: Apply ingress pipeline
    Note over IM: Set metadata (drop, clone, resubmit, etc.)
    IM->>+ID: Process packet
    ID->>ID: Serialize packet
    
    alt Ingress Clone
        ID-->>PRE: Clone packet
        PRE-->>EB: Cloned packet to specific port/mcast group
    end
    
    alt Drop
        ID->>ID: Drop packet
    else Resubmit
        ID-->>IB: Resubmit packet
    else Multicast
        ID->>PRE: Send to multicast group
        PRE->>EB: Multiple packet copies
    else Unicast
        ID->>EB: Send to egress port
    end
```

Sources: [targets/psa_switch/psa_switch.cpp:373-518](targets/psa_switch/psa_switch.cpp:373-518)

### Egress Pipeline

The egress pipeline processes packets as follows:

1. The `egress_thread` method dequeues packets from the egress buffer
2. The packet's PHV (Packet Header Vector) is reset
3. The egress parser extracts headers from the packet
4. The egress match-action pipeline processes the packet
5. The egress deparser serializes the packet for transmission
6. Based on egress decisions, packets can be:
   - Dropped (if `psa_egress_output_metadata.drop` is set)
   - Recirculated (if port is `PSA_PORT_RECIRCULATE`)
   - Sent to the output buffer for transmission
7. Egress cloning is supported (if `psa_egress_output_metadata.clone` is set)

```mermaid
sequenceDiagram
    participant EB as "Egress Buffer"
    participant EP as "Egress Parser"
    participant EM as "Egress MAU"
    participant ED as "Egress Deparser"
    participant OB as "Output Buffer"
    participant IB as "Input Buffer"
    
    EB->>+EP: Packet
    Note over EP: Reset PHV and parse headers
    EP->>+EM: PHV with parsed headers
    Note over EM: Apply egress pipeline
    Note over EM: Set metadata (drop, clone, etc.)
    EM->>+ED: Process packet
    ED->>ED: Serialize packet
    
    alt Egress Clone
        ED-->>EB: Clone packet to specific port/mcast group
    end
    
    alt Drop
        ED->>ED: Drop packet
    else Recirculate
        ED-->>IB: Reset packet and recirculate
    else Normal
        ED->>OB: Send to output buffer
    end
```

Sources: [targets/psa_switch/psa_switch.cpp:520-627](targets/psa_switch/psa_switch.cpp:520-627)

## PSA Metadata Structure

The PSA Switch implements the PSA metadata structure as defined in the PSA specification. These metadata fields control packet processing behavior and are used for communication between different stages of the pipeline.

| Metadata Structure | Purpose | Key Fields |
|-------------------|---------|------------|
| `psa_ingress_parser_input_metadata` | Input to ingress parser | `ingress_port`, `packet_path` |
| `psa_ingress_input_metadata` | Input to ingress pipeline | `ingress_port`, `packet_path`, `ingress_timestamp`, `parser_error` |
| `psa_ingress_output_metadata` | Output from ingress pipeline | `class_of_service`, `clone`, `clone_session_id`, `drop`, `resubmit`, `multicast_group`, `egress_port` |
| `psa_egress_parser_input_metadata` | Input to egress parser | `egress_port`, `packet_path` |
| `psa_egress_input_metadata` | Input to egress pipeline | `class_of_service`, `egress_port`, `packet_path`, `instance`, `egress_timestamp`, `parser_error` |
| `psa_egress_output_metadata` | Output from egress pipeline | `clone`, `clone_session_id`, `drop` |
| `psa_egress_deparser_input_metadata` | Input to egress deparser | `egress_port` |

Sources: [targets/psa_switch/psa_switch.cpp:144-181](targets/psa_switch/psa_switch.cpp:144-181)

## Key Features

### Mirroring

The PSA Switch supports packet mirroring via the `MirroringSessions` class. Mirroring allows copies of packets to be sent to specific ports or multicast groups.

```mermaid
graph TD
    subgraph "Mirroring Architecture"
        MS["MirroringSessions"]
        MS --> |"manages"| SM["sessions_map<br>mirror_id → config"]
        
        Ingress --> |"clone=1<br>clone_session_id=X"| LMS["Lookup mirror session X"]
        LMS --> |"session found"| CM["Create mirrored packet"]
        CM --> |"if mgid_valid"| MCGRP["Send to multicast group"]
        CM --> |"if egress_port_valid"| EPORT["Send to egress port"]
        
        Egress --> |"clone=1<br>clone_session_id=Y"| LMS2["Lookup mirror session Y"]
        LMS2 --> |"session found"| CM2["Create mirrored packet"]
        CM2 --> |"if mgid_valid"| MCGRP2["Send to multicast group"]
        CM2 --> |"if egress_port_valid"| EPORT2["Send to egress port"]
    end
```

Sources: [targets/psa_switch/psa_switch.cpp:79-118](targets/psa_switch/psa_switch.cpp:79-118), [targets/psa_switch/psa_switch.cpp:432-468](targets/psa_switch/psa_switch.cpp:432-468), [targets/psa_switch/psa_switch.cpp:573-603](targets/psa_switch/psa_switch.cpp:573-603)

### Multicast

The PSA Switch supports multicast through the Packet Replication Engine (PRE) implemented by the `McSimplePreLAG` class. This allows packets to be replicated and sent to multiple egress ports.

```mermaid
graph TD
    subgraph "Multicast Architecture"
        IG["Ingress"]
        PRE["Packet Replication Engine<br>McSimplePreLAG"]
        MC["multicast(packet, mgid, path, cos)"]
        REP["Replicate packet for each output port"]
        EB["Egress Buffers"]
        
        IG --> |"multicast_group ≠ 0"| MC
        MC --> PRE
        PRE --> |"pre->replicate({mgid})"| REP
        REP --> |"For each (egress_port, instance)"| EB
    end
```

Sources: [targets/psa_switch/psa_switch.cpp:349-371](targets/psa_switch/psa_switch.cpp:349-371), [targets/psa_switch/psa_switch.cpp:498-504](targets/psa_switch/psa_switch.cpp:498-504)

### Extern Functions

The PSA Switch implements several extern functions as defined in the PSA specification:

#### Counters

The `PSA_Counter` class implements packet and byte counting functionality. It provides methods to increment counters and retrieve counter values.

```mermaid
graph TD
    subgraph "PSA_Counter Implementation"
        PC["PSA_Counter class"]
        CA["CounterArray"]
        Count["count(index)"]
        
        PC --> |"contains"| CA
        Count --> |"increment counter at index"| CA
    end
```

Sources: [targets/psa_switch/externs/psa_counter.h:32-62](targets/psa_switch/externs/psa_counter.h:32-62), [targets/psa_switch/externs/psa_counter.cpp:28-33](targets/psa_switch/externs/psa_counter.cpp:28-33)

#### Hash Calculations

The `PSA_Hash` class implements hash calculation functions. It supports computing hash values for fields and computing hash values modulo a specified value.

```mermaid
graph TD
    subgraph "PSA_Hash Implementation"
        PH["PSA_Hash class"]
        CM["CalculationsMap"]
        GH["get_hash()"]
        GHM["get_hash_mod()"]
        
        PH --> |"uses"| CM
        GH --> |"compute hash"| CM
        GHM --> |"compute hash modulo"| CM
    end
```

Sources: [targets/psa_switch/externs/psa_hash.h:31-50](targets/psa_switch/externs/psa_hash.h:31-50), [targets/psa_switch/externs/psa_hash.cpp:47-67](targets/psa_switch/externs/psa_hash.cpp:47-67)

### Action Primitives

The PSA Switch implements various action primitives in `primitives.cpp`. These include:

- `modify_field`: Set a field to a value
- `add_to_field`: Add a value to a field
- `bit_xor`, `bit_or`, `bit_and`: Bitwise operations
- `add_header`, `remove_header`: Header manipulation
- `drop`: Drop the packet
- `clone_ingress_pkt_to_egress`, `clone_egress_pkt_to_egress`: Packet cloning
- `resubmit`, `recirculate`: Packet resubmission and recirculation

Sources: [targets/psa_switch/primitives.cpp:37-384](targets/psa_switch/primitives.cpp:37-384)

## Control Plane Interface

The PSA Switch provides a Thrift-based control plane interface for runtime configuration. The interface is defined in `thrift/psa_switch.thrift` and implemented in `thrift/src/PsaSwitch_server.cpp`.

```mermaid
graph TD
    subgraph "Control Plane Interface"
        CLI["pswitch_CLI.py"]
        TS["Thrift Server"]
        PS["PsaSwitchHandler"]
        PSA["PsaSwitch"]
        
        CLI --> |"CLI commands"| TS
        TS --> |"Thrift API calls"| PS
        PS --> |"Configures"| PSA
        
        MSA["mirroring_session_add()"]
        MSD["mirroring_session_delete()"]
        MSG["mirroring_session_get()"]
        SQD["set_egress_queue_depth()"]
        SQR["set_egress_queue_rate()"]
        GTE["get_time_elapsed_us()"]
        
        PS --> MSA
        PS --> MSD
        PS --> MSG
        PS --> SQD
        PS --> SQR
        PS --> GTE
    end
```

Sources: [targets/psa_switch/thrift/psa_switch.thrift:37-56](targets/psa_switch/thrift/psa_switch.thrift:37-56), [targets/psa_switch/thrift/src/PsaSwitch_server.cpp:41-120](targets/psa_switch/thrift/src/PsaSwitch_server.cpp:41-120), [targets/psa_switch/pswitch_CLI.py:42-117](targets/psa_switch/pswitch_CLI.py:42-117)

The control plane interface provides the following functionality:

| Function | Description |
|----------|-------------|
| `mirroring_session_add` | Add a mirroring session |
| `mirroring_session_delete` | Delete a mirroring session |
| `mirroring_session_get` | Get mirroring session configuration |
| `set_egress_queue_depth` | Set egress queue depth |
| `set_all_egress_queue_depths` | Set all egress queue depths |
| `set_egress_queue_rate` | Set egress queue rate |
| `set_all_egress_queue_rates` | Set all egress queue rates |
| `get_time_elapsed_us` | Get time elapsed since switch start |
| `get_time_since_epoch_us` | Get time since epoch |

Sources: [targets/psa_switch/thrift/psa_switch.thrift:37-56](targets/psa_switch/thrift/psa_switch.thrift:37-56)

## Differences from SimpleSwitch

The PSA Switch differs from SimpleSwitch in that it implements the PSA architecture rather than the V1Model architecture. Key differences include:

1. **Metadata Structure**: PSA Switch uses PSA-specific metadata structures.
2. **Extern Functions**: PSA Switch implements PSA-specific extern functions.
3. **Packet Processing Behavior**: PSA Switch follows the PSA specification for packet processing, including different clone/resubmit/recirculate behavior.
4. **Control Plane API**: PSA Switch provides a PSA-specific control plane API.

## Using the PSA Switch

To use the PSA Switch:

1. Compile a P4 program written for the PSA architecture to JSON format.
2. Run the PSA Switch executable with the JSON file:
   ```bash
   sudo ./psa_switch -i 0@veth0 -i 1@veth2 -i 2@veth4 program.json
   ```
3. Use the CLI to configure the switch:
   ```bash
   ./psa_switch_CLI
   ```

Sources: [targets/psa_switch/main.cpp:38-66](targets/psa_switch/main.cpp:38-66)

---

# Page: SimpleSwitch with gRPC

# SimpleSwitch with gRPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bm/bm_sim/target_parser.h](include/bm/bm_sim/target_parser.h)
- [src/bm_sim/target_parser.cpp](src/bm_sim/target_parser.cpp)
- [targets/simple_switch/main.cpp](targets/simple_switch/main.cpp)
- [targets/simple_switch_grpc/.gitignore](targets/simple_switch_grpc/.gitignore)
- [targets/simple_switch_grpc/Makefile.am](targets/simple_switch_grpc/Makefile.am)
- [targets/simple_switch_grpc/main.cpp](targets/simple_switch_grpc/main.cpp)
- [targets/simple_switch_grpc/switch_runner.cpp](targets/simple_switch_grpc/switch_runner.cpp)
- [targets/simple_switch_grpc/switch_runner.h](targets/simple_switch_grpc/switch_runner.h)
- [targets/simple_switch_grpc/tests/Makefile.am](targets/simple_switch_grpc/tests/Makefile.am)
- [targets/simple_switch_grpc/tests/example.run.in](targets/simple_switch_grpc/tests/example.run.in)
- [targets/simple_switch_grpc/tests/main.cpp](targets/simple_switch_grpc/tests/main.cpp)
- [tests/test_target_parser.cpp](tests/test_target_parser.cpp)

</details>



## Purpose and Scope

This document describes the `simple_switch_grpc` target, which extends the basic [SimpleSwitch](#4.1) target with gRPC-based interfaces for control and data plane operations. It serves as a reference implementation for P4Runtime and provides a gRPC-based mechanism for packet I/O and control plane operations. If you're looking for information about the base SimpleSwitch implementation, see [SimpleSwitch](#4.1), or for P4Runtime details, see [P4Runtime and PI](#5.2).

## Architecture Overview

The SimpleSwitch gRPC target enhances the standard SimpleSwitch implementation by adding two primary gRPC-based interfaces:

1. **P4Runtime Interface**: For table entries, counters, meters, and other control plane operations
2. **Dataplane Interface**: For packet I/O operations via gRPC

```mermaid
graph TB
    subgraph "Control Plane Applications"
        P4RtClient["P4Runtime Client"]
        DPClient["Dataplane gRPC Client"]
    end

    subgraph "simple_switch_grpc"
        SSGRunner["SimpleSwitchGrpcRunner"]
        SimpleSwitch["SimpleSwitch"]
        PIGrpc["PI/P4Runtime gRPC Server"]
        DPService["DataplaneInterface Service"]
        
        SSGRunner --> SimpleSwitch
        SSGRunner --> PIGrpc
        SSGRunner --> DPService
    end

    P4RtClient <--"Table entries, counters, etc."--> PIGrpc
    DPClient <--"Packet I/O"--> DPService
    
    SimpleSwitch <--"Packet Processing"--> DPService
    SimpleSwitch <--"Table Operations"--> PIGrpc
```

Sources: [targets/simple_switch_grpc/switch_runner.h:51-107](), [targets/simple_switch_grpc/switch_runner.cpp:496-708]()

## SimpleSwitchGrpcRunner

The `SimpleSwitchGrpcRunner` class is the central component that manages the gRPC services and the underlying SimpleSwitch instance. It initializes and coordinates the different interfaces.

```mermaid
classDiagram
    class SimpleSwitchGrpcRunner {
        -SimpleSwitch* simple_switch
        -string grpc_server_addr
        -port_t cpu_port
        -string dp_grpc_server_addr
        -DataplaneInterfaceServiceImpl* dp_service
        -Server* dp_grpc_server
        +init_and_start(OptionsParser parser)
        +wait()
        +shutdown()
        +block_until_all_packets_processed()
        +is_dp_service_active()
    }
    
    SimpleSwitchGrpcRunner --> "1" SimpleSwitch : manages
    SimpleSwitchGrpcRunner --> "0..1" DataplaneInterfaceServiceImpl : manages
```

Key responsibilities of `SimpleSwitchGrpcRunner`:

1. Initializes the SimpleSwitch instance
2. Sets up P4Runtime gRPC server (using PI library)
3. Creates a DataplaneInterface gRPC service if requested
4. Handles packet transmit callback to route packets correctly

The runner also provides SSL/TLS support for secure gRPC communications.

Sources: [targets/simple_switch_grpc/switch_runner.h:52-107](), [targets/simple_switch_grpc/switch_runner.cpp:496-708]()

## P4Runtime Integration

SimpleSwitch with gRPC implements the P4Runtime API using the Protocol Independent (PI) library. This allows control plane applications to:

1. Configure the forwarding pipeline
2. Insert, modify, and delete table entries
3. Read counters, meters, and register values
4. Receive and process notifications (digest, idle timeout)

The integration involves capturing notifications from SimpleSwitch and converting them to P4Runtime notifications. A special `NotificationsCapture` transport implementation handles this conversion.

```mermaid
graph TD
    subgraph "P4Runtime gRPC Service"
        P4Runtime["P4Runtime Service"]
        PI["PI Implementation"]
        BMPI["BM-PI Bridge"]
    end
    
    subgraph "SimpleSwitch"
        Tables["Match-Action Tables"]
        Counters["Counters/Meters"]
        LearnEngine["Learn Engine"]
        AgeingMonitor["Ageing Monitor"]
    end
    
    subgraph "NotificationsCapture"
        LEA["Learn Notifications"]
        AGE["Idle Timeout Notifications"]
    end
    
    P4Runtime --> PI
    PI --> BMPI
    BMPI --> Tables
    BMPI --> Counters
    
    LearnEngine --> LEA
    AgeingMonitor --> AGE
    LEA --> P4Runtime
    AGE --> P4Runtime
```

Sources: [targets/simple_switch_grpc/switch_runner.cpp:271-494](), [targets/simple_switch_grpc/switch_runner.cpp:604-668]()

## Dataplane Interface Service

The `DataplaneInterfaceServiceImpl` implements a gRPC service that allows packet I/O operations. This service:

1. Receives packets from external clients to inject into the switch
2. Forwards packets from the switch to external clients
3. Provides port status control

```mermaid
sequenceDiagram
    participant Client as "gRPC Client"
    participant DP as "DataplaneInterface"
    participant SS as "SimpleSwitch"
    
    Client->>DP: PacketStream(bidirectional)
    activate DP
    
    loop For each incoming packet
        Client->>DP: PacketStreamRequest(port, packet_data)
        DP->>SS: packet_handler(port, data)
        Note over DP,SS: Process packet through pipeline
        SS->>DP: transmit_fn(port, buffer, len)
        DP->>Client: PacketStreamResponse(port, packet_data)
    end
    
    Client->>DP: SetPortOperStatus(port, status)
    DP->>SS: port_monitor.notify(port, status)
    
    deactivate DP
```

The service implements `bm::DevMgrIface`, allowing it to be used as a packet I/O interface for the SimpleSwitch. It captures the transmit callbacks and forwards packets to the gRPC client.

Sources: [targets/simple_switch_grpc/switch_runner.cpp:75-269](), [targets/simple_switch_grpc/switch_runner.cpp:587-602]()

## Command-Line Options

`simple_switch_grpc` provides several command-line options to configure its behavior:

| Option | Description | Default |
|--------|-------------|---------|
| `--grpc-server-addr` | Bind address for P4Runtime gRPC server | 0.0.0.0:9559 |
| `--cpu-port` | Port number for packet-in/packet-out via P4Runtime | 0 (disabled) |
| `--dp-grpc-server-addr` | Address for dataplane gRPC interface | (none) |
| `--drop-port` | Port number for dropped packets | 511 |
| `--grpc-server-ssl` | Enable SSL/TLS for gRPC server | false |
| `--grpc-server-cacert` | Path to CA certificate for SSL/TLS | (none) |
| `--grpc-server-cert` | Path to server certificate for SSL/TLS | (none) |
| `--grpc-server-key` | Path to server key for SSL/TLS | (none) |
| `--grpc-server-with-client-auth` | Require client certificate authentication | false |
| `--priority-queues` | Number of priority queues per port | 1 |
| `--disable-swap` | Disable JSON swapping at runtime | false |

Sources: [targets/simple_switch_grpc/main.cpp:36-237]()

## Initialization Flow

When `simple_switch_grpc` starts, it follows this initialization sequence:

```mermaid
flowchart TD
    A["Parse command-line options"] --> B["Create SimpleSwitchGrpcRunner instance"]
    B --> C["Initialize SimpleSwitchGrpcRunner"]
    C --> D["Create SimpleSwitch instance"]
    D --> E["Set up dataplane interface if requested"]
    E --> F["Initialize SimpleSwitch from options"]
    F --> G["Register PI/P4Runtime interface"]
    G --> H["Setup logging for P4Runtime"]
    H --> I["Start P4Runtime gRPC server"]
    I --> J["Start Thrift server if enabled"]
    J --> K["Start SimpleSwitch"]
    K --> L["Wait for shutdown signal"]
```

Sources: [targets/simple_switch_grpc/main.cpp:36-243](), [targets/simple_switch_grpc/switch_runner.cpp:515-672]()

## Packet Processing Flow

The following diagram illustrates how packets flow through the system:

```mermaid
graph LR
    subgraph "External Systems"
        P4RT["P4Runtime Client"]
        DPGC["Dataplane gRPC Client"]
    end

    subgraph "simple_switch_grpc"
        subgraph "Ingress Path"
            DPIS["DataplaneInterfaceService"] --> |"pkt_handler"| SS
            P4RT --> |"packet_out"| PI["PI/P4Runtime"] --> SS["SimpleSwitch"]
        end
        
        subgraph "Egress Path"
            SS --> |"transmit_fn"| TC["Transmit Callback"]
            TC --> |"CPU port packet"| PI --> |"packet_in"| P4RT
            TC --> |"Data port packet"| DPIS --> DPGC
        end
    end
```

Packet processing paths:
1. **P4Runtime Packet I/O**: Packets from/to the control plane via the CPU port
2. **Dataplane gRPC**: Packets from/to a gRPC client via the dataplane interface
3. **Regular ports**: Standard packet processing (not shown)

Sources: [targets/simple_switch_grpc/switch_runner.cpp:84-101](), [targets/simple_switch_grpc/switch_runner.cpp:587-602]()

## SSL/TLS Support

SimpleSwitch with gRPC provides SSL/TLS support for secure communications. The options allow for:

1. Server authentication with certificates
2. Client authentication (mutual TLS)
3. Custom CA certificates for validation

The `SSLOptions` structure stores the certificates and configuration:

```mermaid
classDiagram
    class SSLOptions {
        +string pem_root_certs
        +string pem_private_key
        +string pem_cert_chain
        +bool with_client_auth
    }
```

Sources: [targets/simple_switch_grpc/switch_runner.h:45-50](), [targets/simple_switch_grpc/main.cpp:114-217]()

## Usage Examples

To start SimpleSwitch with gRPC:

```
simple_switch_grpc --grpc-server-addr=0.0.0.0:9559 \
                  --cpu-port=64 \
                  --dp-grpc-server-addr=0.0.0.0:9554 \
                  path/to/p4_program.json
```

To enable SSL/TLS:

```
simple_switch_grpc --grpc-server-ssl \
                  --grpc-server-cert=server.crt \
                  --grpc-server-key=server.key \
                  --grpc-server-cacert=ca.crt \
                  path/to/p4_program.json
```

Sources: [targets/simple_switch_grpc/main.cpp:36-243]()

## Additional Features

### Thrift Support

SimpleSwitch with gRPC can optionally be built with Thrift support, which enables additional control plane APIs via Thrift. This is controlled by the `WITH_THRIFT` compile-time option.

Sources: [targets/simple_switch_grpc/switch_runner.cpp:57-64](), [targets/simple_switch_grpc/switch_runner.cpp:651-668]()

### Sysrepo Support

When built with `WITH_SYSREPO`, SimpleSwitch with gRPC can integrate with sysrepo for YANG-based configuration.

Sources: [targets/simple_switch_grpc/switch_runner.cpp:53-55](), [targets/simple_switch_grpc/switch_runner.cpp:535-557]()

### Runtime JSON Swapping

SimpleSwitch with gRPC supports runtime JSON swapping (changing the P4 program configuration while the switch is running), which can be enabled with the `--enable-swap` option. However, this is not recommended when using P4Runtime, as noted in the command-line help.

Sources: [targets/simple_switch_grpc/main.cpp:39-42](), [targets/simple_switch_grpc/main.cpp:96-102]()

## Conclusion

SimpleSwitch with gRPC extends the basic SimpleSwitch target with modern control plane interfaces, notably P4Runtime over gRPC and a dataplane interface also over gRPC. This makes it suitable for SDN applications that use P4Runtime as the control protocol and need packet I/O capabilities. The implementation serves as a reference for P4Runtime and demonstrates how to build a P4-programmable device with standardized control interfaces.

---

# Page: Control Plane Interfaces

# Control Plane Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PI/bm/PI/pi.h](PI/bm/PI/pi.h)
- [PI/src/action_helpers.cpp](PI/src/action_helpers.cpp)
- [PI/src/action_helpers.h](PI/src/action_helpers.h)
- [PI/src/common.cpp](PI/src/common.cpp)
- [PI/src/common.h](PI/src/common.h)
- [PI/src/direct_res_spec.cpp](PI/src/direct_res_spec.cpp)
- [PI/src/direct_res_spec.h](PI/src/direct_res_spec.h)
- [PI/src/pi.cpp](PI/src/pi.cpp)
- [PI/src/pi_act_prof_imp.cpp](PI/src/pi_act_prof_imp.cpp)
- [PI/src/pi_counter_imp.cpp](PI/src/pi_counter_imp.cpp)
- [PI/src/pi_imp.cpp](PI/src/pi_imp.cpp)
- [PI/src/pi_learn_imp.cpp](PI/src/pi_learn_imp.cpp)
- [PI/src/pi_meter_imp.cpp](PI/src/pi_meter_imp.cpp)
- [PI/src/pi_tables_imp.cpp](PI/src/pi_tables_imp.cpp)
- [include/bm/bm_sim/context.h](include/bm/bm_sim/context.h)
- [include/bm/bm_sim/match_tables.h](include/bm/bm_sim/match_tables.h)
- [include/bm/bm_sim/runtime_interface.h](include/bm/bm_sim/runtime_interface.h)
- [include/bm/bm_sim/switch.h](include/bm/bm_sim/switch.h)
- [include/bm/bm_sim/target_parser.h](include/bm/bm_sim/target_parser.h)
- [src/Makefile.am](src/Makefile.am)
- [src/bm_runtime/Standard_server.cpp](src/bm_runtime/Standard_server.cpp)
- [src/bm_sim/context.cpp](src/bm_sim/context.cpp)
- [src/bm_sim/match_tables.cpp](src/bm_sim/match_tables.cpp)
- [src/bm_sim/target_parser.cpp](src/bm_sim/target_parser.cpp)
- [targets/simple_switch/main.cpp](targets/simple_switch/main.cpp)
- [targets/simple_switch/tests/CLI_tests/testdata/table_dump.in](targets/simple_switch/tests/CLI_tests/testdata/table_dump.in)
- [targets/simple_switch/tests/CLI_tests/testdata/table_dump.out](targets/simple_switch/tests/CLI_tests/testdata/table_dump.out)
- [targets/simple_switch_grpc/main.cpp](targets/simple_switch_grpc/main.cpp)
- [targets/simple_switch_grpc/switch_runner.cpp](targets/simple_switch_grpc/switch_runner.cpp)
- [targets/simple_switch_grpc/switch_runner.h](targets/simple_switch_grpc/switch_runner.h)
- [tests/test_target_parser.cpp](tests/test_target_parser.cpp)
- [thrift_src/standard.thrift](thrift_src/standard.thrift)
- [tools/runtime_CLI.py](tools/runtime_CLI.py)

</details>



This document explains the various interfaces available for external controllers to program and manage a BMv2 switch. It covers the Thrift API (original interface), the P4Runtime API (newer interface), and how these interfaces interact with the underlying switch structures like match tables, action profiles, counters, meters, and registers. For information about the data plane pipeline, see [Packet Processing Pipeline](#6.2).

## Architecture Overview

BMv2 provides multiple control plane interfaces that enable external applications to program the P4 dataplane entities at runtime:

```mermaid
graph TD
    subgraph "External Control Plane Applications"
        CLI["Runtime CLI<br>(runtime_CLI.py)"]
        P4RTClient["P4Runtime Client"]
        ThriftClient["Custom Thrift Client"]
    end
    
    subgraph "BMv2 Control Plane Interfaces"
        ThriftServer["Thrift Server<br>(Standard.thrift)"]
        gRPCServer["gRPC Server<br>(P4Runtime)"]
    end
    
    subgraph "BMv2 Runtime Core"
        RuntimeInterface["RuntimeInterface<br>(Abstract Class)"]
        Context["Context<br>(Implementation)"]
        PI["PI (Protocol Independent)<br>Layer"]
    end
    
    subgraph "BMv2 Data Plane"
        Tables["Match Tables"]
        ActProfs["Action Profiles"]
        Counters["Counters"]
        Meters["Meters"]
        Registers["Registers"]
    end
    
    CLI --> ThriftServer
    ThriftClient --> ThriftServer
    P4RTClient --> gRPCServer
    
    ThriftServer --> Context
    gRPCServer --> PI
    PI --> Context
    
    Context --> RuntimeInterface
    Context --> Tables
    Context --> ActProfs
    Context --> Counters
    Context --> Meters
    Context --> Registers
```

Sources: [include/bm/bm_sim/runtime_interface.h](), [include/bm/bm_sim/context.h](), [thrift_src/standard.thrift](), [targets/simple_switch_grpc/switch_runner.cpp]()

## Core Runtime Interface

At the foundation of BMv2's control plane is the `RuntimeInterface` abstract class, which defines the API contract for all control plane operations:

```mermaid
classDiagram
    class RuntimeInterface {
        <<interface>>
        +mt_add_entry()
        +mt_set_default_action()
        +mt_delete_entry()
        +mt_modify_entry()
        +mt_act_prof_add_member()
        +mt_act_prof_create_group()
        +counter_read()
        +meter_set_rates()
        +register_read()
        +register_write()
        +load_new_config()
        +swap_configs()
    }
    class Context {
        -p4objects
        -request_mutex
        +mt_add_entry()
        +mt_set_default_action()
        +mt_delete_entry()
        +mt_modify_entry()
        +mt_act_prof_add_member()
        +mt_act_prof_create_group()
        +counter_read()
        +meter_set_rates()
        +register_read()
        +register_write()
    }
    class SwitchWContexts {
        -contexts
        -device_id
        +mt_add_entry()
        +mt_set_default_action()
        +mt_delete_entry()
        +load_new_config()
        +swap_configs()
    }
    RuntimeInterface <|-- Context
    RuntimeInterface <|-- SwitchWContexts
    SwitchWContexts *-- Context
```

Sources: [include/bm/bm_sim/runtime_interface.h](), [include/bm/bm_sim/context.h](), [include/bm/bm_sim/switch.h]()

The `RuntimeInterface` defines over 40 methods covering various operations, including:
- Table entry management (add, modify, delete)
- Action profile operations
- Counter and meter operations
- Register access
- Configuration management

The implementation is primarily provided by the `Context` class, with each context representing a separate P4 program that can run on the switch.

## Thrift API

The Thrift API is defined in `standard.thrift` and exposes operations to interact with the switch at runtime:

```mermaid
graph TD
    subgraph "Thrift API Structure"
        Standard["Standard Service"]
        Tables["Table Operations"]
        ActProfs["Action Profile Operations"]
        Counters["Counter Operations"]
        Meters["Meter Operations"]
        Regs["Register Operations"]
        Config["Configuration Operations"]
    end
    
    Standard --> Tables
    Standard --> ActProfs
    Standard --> Counters
    Standard --> Meters
    Standard --> Regs
    Standard --> Config
    
    Tables --> AddEntry["bm_mt_add_entry()"]
    Tables --> ModifyEntry["bm_mt_modify_entry()"]
    Tables --> DeleteEntry["bm_mt_delete_entry()"]
    Tables --> SetDefault["bm_mt_set_default_action()"]
    
    ActProfs --> AddMember["bm_mt_act_prof_add_member()"]
    ActProfs --> CreateGroup["bm_mt_act_prof_create_group()"]
    ActProfs --> AddToGroup["bm_mt_act_prof_add_member_to_group()"]
    
    Counters --> ReadCounter["bm_counter_read()"]
    Counters --> WriteCounter["bm_counter_write()"]
    
    Meters --> SetRates["bm_meter_set_rates()"]
    
    Regs --> ReadReg["bm_register_read()"]
    Regs --> WriteReg["bm_register_write()"]
    
    Config --> LoadConfig["bm_load_new_config()"]
    Config --> SwapConfig["bm_swap_configs()"]
```

Sources: [thrift_src/standard.thrift](), [src/bm_runtime/Standard_server.cpp]()

The Thrift server runs on port 9090 by default and is initialized in both the SimpleSwitch and SimpleSwitchGrpc targets:

```cpp
// In simple_switch/main.cpp:
bm_runtime::start_server(simple_switch, thrift_port);

// In simple_switch_grpc/switch_runner.cpp (with Thrift enabled):
bm_runtime::start_server(simple_switch.get(), thrift_port);
```

## Runtime CLI

The Runtime CLI (`runtime_CLI.py`) provides a command-line interface built on top of the Thrift API:

Example commands:
```
table_add <table_name> <action_name> <match_fields> => <action_parameters> [priority]
table_delete <table_name> <entry_handle>
act_prof_create_group <act_prof_name>
act_prof_add_member_to_group <act_prof_name> <member_handle> <group_handle>
counter_read <counter_name> <index>
register_write <register_array_name> <index> <value>
```

The CLI parses these user-friendly commands and translates them into the appropriate Thrift calls.

Sources: [tools/runtime_CLI.py]()

## P4Runtime Interface

The P4Runtime interface is implemented in `SimpleSwitchGrpcRunner` and uses the Protocol Independent (PI) library as a middleware layer:

```mermaid
graph TD
    subgraph "P4Runtime Interface"
        P4RTClient["P4Runtime Client"]
        gRPCServer["gRPC Server"]
        PI["PI Layer"]
        Tables["PI Tables (pi_tables_imp.cpp)"]
        ActProfs["PI Act Profs (pi_act_prof_imp.cpp)"]
        Counters["PI Counters (pi_counter_imp.cpp)"]
        Meters["PI Meters (pi_meter_imp.cpp)"]
    end
    
    P4RTClient --> gRPCServer
    gRPCServer --> PI
    PI --> Tables
    PI --> ActProfs
    PI --> Counters
    PI --> Meters
    
    Tables --> SwitchAPI["Switch API (Context methods)"]
    ActProfs --> SwitchAPI
    Counters --> SwitchAPI
    Meters --> SwitchAPI
```

Sources: [targets/simple_switch_grpc/switch_runner.cpp](), [PI/src/pi_imp.cpp](), [PI/src/pi_tables_imp.cpp]()

The P4Runtime server is initialized in `SimpleSwitchGrpcRunner::init_and_start()`:

```cpp
PIGrpcServerRunV2(grpc_server_addr.c_str(),
                 nullptr,
                 (ssl_options != nullptr) ? &pi_ssl_options : nullptr);
```

The server listens on port 9559 by default and supports TLS/SSL for secure communications.

## Table Operations

BMv2 supports multiple table types, including:
- Exact match tables
- Ternary match tables
- LPM (Longest Prefix Match) tables
- Range match tables

These table operations take place through the following flow:

```mermaid
sequenceDiagram
    participant CP as "Control Plane"
    participant API as "API (Thrift/P4RT)"
    participant Context as "Context"
    participant MatchTable as "MatchTable"
    participant MatchUnit as "MatchUnit"
    
    CP->>API: Add/Modify/Delete entry
    API->>Context: mt_add_entry()/etc
    Context->>MatchTable: add_entry()/etc
    MatchTable->>MatchUnit: add_entry()/etc
    MatchUnit-->>MatchTable: entry_handle
    MatchTable-->>Context: SUCCESS
    Context-->>API: SUCCESS
    API-->>CP: SUCCESS/entry_handle
```

Sources: [src/bm_sim/match_tables.cpp](), [src/bm_sim/context.cpp]()

## Action Profiles and Selectors

Action profiles allow for sharing action specifications among multiple table entries:

```mermaid
graph TD
    subgraph "Action Profile Components"
        AP["ActionProfile"]
        Member["Member<br>(action_fn, action_data)"]
        Group["Group<br>(members list)"]
    end
    
    subgraph "Table Types"
        IT["Indirect Table<br>(MatchTableIndirect)"]
        ITWS["Indirect with Selector<br>(MatchTableIndirectWS)"]
    end
    
    IT -->|"References"| AP
    ITWS -->|"References with selection"| AP
    
    AP -->|"Contains"| Member
    AP -->|"Contains"| Group
    Group -->|"References"| Member
```

Sources: [include/bm/bm_sim/match_tables.h](), [src/bm_sim/match_tables.cpp]()

## Counters, Meters, and Registers

BMv2 supports stateful elements that can be manipulated through the control plane:

| Element | Operations | Usage Example |
|---------|------------|---------------|
| Counters | Read, Write, Reset | `counter_read <name> <index>` |
| Meters | Set rates, Get rates | `meter_set_rates <name> <index> <rates>` |
| Registers | Read, Write | `register_write <name> <index> <value>` |

These elements can be either direct (attached to table entries) or standalone.

Sources: [src/bm_sim/context.cpp]()

## Configuration Swapping

BMv2 supports hot-swapping the P4 program without restarting the switch:

```mermaid
sequenceDiagram
    participant CP as "Control Plane"
    participant SW as "Switch"
    participant Ctx as "Context"
    
    CP->>SW: load_new_config(json_string)
    SW->>Ctx: Load new P4 objects
    Ctx-->>SW: SUCCESS
    SW-->>CP: SUCCESS
    
    CP->>SW: swap_configs()
    SW->>SW: Block new packets
    SW->>SW: Wait for in-flight packets
    SW->>Ctx: Swap object pointers
    SW->>SW: Resume packet processing
    SW-->>CP: SUCCESS
```

Sources: [include/bm/bm_sim/switch.h](), [PI/src/pi_imp.cpp]()

This feature allows for updating the switch behavior without service interruption. It can be disabled with the `--disable-swap` flag in SimpleSwitchGrpc for compatibility with P4Runtime.

## Integration in Target Switches

Both SimpleSwitch and SimpleSwitchGrpc initialize their control plane interfaces in their respective main functions:

```cpp
// In simple_switch/main.cpp
bm_runtime::start_server(simple_switch, thrift_port);

// In simple_switch_grpc/main.cpp
auto &runner = sswitch_grpc::SimpleSwitchGrpcRunner::get_instance(
    !disable_swap_flag, grpc_server_addr, cpu_port, ...);
int status = runner.init_and_start(parser);
```

Sources: [targets/simple_switch/main.cpp](), [targets/simple_switch_grpc/main.cpp]()

## Summary

BMv2 provides a comprehensive set of control plane interfaces through both Thrift and P4Runtime/gRPC. These interfaces share a common foundation in the `RuntimeInterface` abstraction, ensuring consistency across different access methods. External applications can use these interfaces to program all aspects of the switch's behavior, from table entries to stateful elements, and even perform live configuration updates.

Sources: [include/bm/bm_sim/runtime_interface.h](), [thrift_src/standard.thrift](), [targets/simple_switch_grpc/switch_runner.cpp]()

---

# Page: Runtime CLI

# Runtime CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Doxyfile](Doxyfile)
- [Doxymain.md](Doxymain.md)
- [docs/runtime_CLI.md](docs/runtime_CLI.md)
- [docs/simple_switch.md](docs/simple_switch.md)
- [include/bm/bm_sim/context.h](include/bm/bm_sim/context.h)
- [include/bm/bm_sim/match_tables.h](include/bm/bm_sim/match_tables.h)
- [include/bm/bm_sim/queueing.h](include/bm/bm_sim/queueing.h)
- [include/bm/bm_sim/runtime_interface.h](include/bm/bm_sim/runtime_interface.h)
- [include/bm/bm_sim/switch.h](include/bm/bm_sim/switch.h)
- [src/bm_runtime/Standard_server.cpp](src/bm_runtime/Standard_server.cpp)
- [src/bm_sim/context.cpp](src/bm_sim/context.cpp)
- [src/bm_sim/match_tables.cpp](src/bm_sim/match_tables.cpp)
- [targets/README.md](targets/README.md)
- [targets/simple_switch/tests/CLI_tests/testdata/table_dump.in](targets/simple_switch/tests/CLI_tests/testdata/table_dump.in)
- [targets/simple_switch/tests/CLI_tests/testdata/table_dump.out](targets/simple_switch/tests/CLI_tests/testdata/table_dump.out)
- [tests/test_queueing.cpp](tests/test_queueing.cpp)
- [thrift_src/standard.thrift](thrift_src/standard.thrift)
- [tools/runtime_CLI.py](tools/runtime_CLI.py)

</details>



The Runtime CLI provides a command-line interface for controlling and configuring the BMv2 switch at runtime. It allows users to add, modify, and delete table entries, manage action profiles, read and write counters and registers, configure multicast groups, and perform other runtime operations without restarting the switch.

This document covers the functionality of the Thrift-based Runtime CLI. For information about the P4Runtime API, see [P4Runtime and PI](#5.2).

## Overview

The BMv2 Runtime CLI is implemented as a Python-based command interpreter that connects to the switch using the Thrift RPC protocol. It translates high-level commands entered by users into Thrift API calls that control the switch's internal state.

```mermaid
graph TD
    User["User"] -->|"Issues commands"| CLI["Runtime CLI\n(runtime_CLI.py)"]
    CLI -->|"Thrift RPC calls"| BMv2["BMv2 Switch\n(Standard Thrift Service)"]
    BMv2 -->|"Modifies"| Tables["Match Tables"]
    BMv2 -->|"Modifies"| ActProfs["Action Profiles"]
    BMv2 -->|"Reads/Writes"| Counters["Counters"]
    BMv2 -->|"Reads/Writes"| Meters["Meters"]
    BMv2 -->|"Reads/Writes"| Registers["Registers"]
    BMv2 -->|"Configures"| MC["Multicast Groups"]

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class User,CLI,BMv2,Tables,ActProfs,Counters,Meters,Registers,MC component;
```

Sources: [tools/runtime_CLI.py:885-901](tools/runtime_CLI.py:885-901), [src/bm_runtime/Standard_server.cpp:37-744](src/bm_runtime/Standard_server.cpp:37-744)

## Starting the CLI

The Runtime CLI can be started with several command-line options:

```mermaid
graph TD
    CLI["runtime_CLI.py"] -->|"Required for config"| JSON["--json FILEPATH\nP4 JSON description"]
    CLI -->|"Default: 9090"| Port["--thrift-port PORT\nThrift server port"]
    CLI -->|"Default: localhost"| IP["--thrift-ip ADDRESS\nThrift server IP"]
    CLI -->|"Optional"| PRE["--pre {None, SimplePre, SimplePreLAG}\nPacket Replication Engine"]
    
    classDef option fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CLI,JSON,Port,IP,PRE option;
```

Sources: [tools/runtime_CLI.py:77-105](tools/runtime_CLI.py:77-105)

## Command Categories

The Runtime CLI supports the following categories of commands:

```mermaid
graph TB
    CLI["Runtime CLI Commands"] --> TableOps["Table Operations"]
    CLI --> CounterOps["Counter Operations"]
    CLI --> MeterOps["Meter Operations"]
    CLI --> RegOps["Register Operations"]
    CLI --> ActProfOps["Action Profile Operations"]
    CLI --> MCOps["Multicast Operations"]
    CLI --> ConfigOps["Configuration Operations"]
    CLI --> DebugOps["Debug Operations"]

    TableOps --> TableAdd["table_add\ntable_set_default\ntable_delete..."]
    CounterOps --> CounterRead["counter_read\ncounter_reset\ncounter_write"]
    MeterOps --> MeterSet["meter_array_set_rates\nmeter_set_rates"]
    RegOps --> RegRead["register_read\nregister_write\nregister_reset"]
    ActProfOps --> ActProfCreate["act_prof_create_member\nact_prof_create_group..."]
    MCOps --> MCCreate["mc_mgrp_create\nmc_node_create..."]
    ConfigOps --> ConfigLoad["load_new_config_file\nswap_configs"]
    
    classDef category fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CLI,TableOps,CounterOps,MeterOps,RegOps,ActProfOps,MCOps,ConfigOps,DebugOps category;
```

Sources: [tools/runtime_CLI.py:948-1114](tools/runtime_CLI.py:948-1114), [docs/runtime_CLI.md:1-863](docs/runtime_CLI.md:1-863)

## Table Operations

The CLI provides commands for managing match-action table entries, such as adding, modifying, deleting entries, and setting default actions.

### Table Entry Management

```mermaid
sequenceDiagram
    participant User
    participant CLI as Runtime CLI
    participant Switch as BMv2 Switch
    participant Table as Match Table

    User->>CLI: table_add <table> <action> <match_fields> => <action_params>
    CLI->>CLI: parse_match_key()
    CLI->>CLI: parse_runtime_data()
    CLI->>Switch: bm_mt_add_entry(table, match_key, action, data)
    Switch->>Table: add_entry()
    Table-->>Switch: success/error
    Switch-->>CLI: handle or error
    CLI-->>User: Display result
```

Sources: [tools/runtime_CLI.py:1046-1072](tools/runtime_CLI.py:1046-1072), [src/bm_sim/match_tables.cpp:382-422](src/bm_sim/match_tables.cpp:382-422)

### Match Key Format

The format of the match key parameters depends on the match type:

| Match Type | Format | Example |
|------------|--------|---------|
| Exact | \<value\> | 0x0a0a0a0a |
| LPM | \<value\>/\<prefix_length\> | 10.10.10.0/24 |
| Ternary | \<value\>&&&\<mask\> | 0x0a0a0a0a&&&0xffffffff |
| Range | \<start\>->\<end\> | 0->100 |
| Valid | 0 or 1 | 1 |

Sources: [tools/runtime_CLI.py:587-657](tools/runtime_CLI.py:587-657), [docs/simple_switch.md:440-546](docs/simple_switch.md:440-546)

## Key Commands Reference

Below are the main commands available in the Runtime CLI:

### Table Commands

| Command | Description |
|---------|-------------|
| `table_add <table_name> <action_name> <match_fields> => <action_parameters>` | Add entry to table |
| `table_delete <table_name> <handle>` | Delete entry from table |
| `table_modify <table_name> <handle> <action_name> <action_parameters>` | Modify existing entry |
| `table_set_default <table_name> <action_name> <action_parameters>` | Set default action |
| `table_reset_default <table_name>` | Reset default entry |
| `table_clear <table_name>` | Clear all entries in table |
| `table_dump <table_name>` | Display all entries in table |
| `table_dump_entry <table_name> <handle>` | Display entry with handle |
| `table_dump_entry_from_key <table_name> <match_fields>` | Display entry matching key |
| `table_num_entries <table_name>` | Display number of entries in table |

Sources: [tools/runtime_CLI.py:1046-1117](tools/runtime_CLI.py:1046-1117), [tools/runtime_CLI.py:1334-1430](tools/runtime_CLI.py:1334-1430)

### Action Profile Commands

| Command | Description |
|---------|-------------|
| `act_prof_create_member <action_profile_name> <action_name> <action_parameters>` | Create member in action profile |
| `act_prof_delete_member <action_profile_name> <member_handle>` | Delete member from action profile |
| `act_prof_create_group <action_profile_name>` | Create group in action profile |
| `act_prof_delete_group <action_profile_name> <group_handle>` | Delete group from action profile |
| `act_prof_add_member_to_group <action_profile_name> <member_handle> <group_handle>` | Add member to group |
| `act_prof_remove_member_from_group <action_profile_name> <member_handle> <group_handle>` | Remove member from group |

Sources: [tools/runtime_CLI.py:1492-1591](tools/runtime_CLI.py:1492-1591)

### Counter, Meter, and Register Commands

| Command | Description |
|---------|-------------|
| `counter_read <counter_name> <index>` | Read counter value |
| `counter_write <counter_name> <index> <bytes> <packets>` | Write counter value |
| `counter_reset <counter_name>` | Reset counter to zero |
| `meter_set_rates <meter_name> <index> <rates>` | Set meter rates |
| `meter_get_rates <meter_name> <index>` | Get meter rates |
| `register_read <register_name> <index>` | Read register value |
| `register_write <register_name> <index> <value>` | Write register value |
| `register_reset <register_name>` | Reset register values |

Sources: [tools/runtime_CLI.py:1642-1720](tools/runtime_CLI.py:1642-1720), [tools/runtime_CLI.py:1760-1837](tools/runtime_CLI.py:1760-1837)

### Multicast Commands

| Command | Description |
|---------|-------------|
| `mc_mgrp_create <group_id>` | Create multicast group |
| `mc_mgrp_destroy <group_id>` | Destroy multicast group |
| `mc_node_create <rid> <port_list>` | Create multicast node |
| `mc_node_destroy <node_handle>` | Destroy multicast node |
| `mc_node_associate <group_id> <node_handle>` | Associate node with group |
| `mc_node_dissociate <group_id> <node_handle>` | Dissociate node from group |
| `mc_dump` | Display multicast configuration |

Sources: [docs/runtime_CLI.md:25-275](docs/runtime_CLI.md:25-275)

## Internal Architecture

The Runtime CLI communicates with the BMv2 switch through a defined Thrift API. The key components are:

```mermaid
classDiagram
    class RuntimeAPI {
        +client: Standard.Client
        +mc_client: SimplePre/SimplePreLAG.Client
        +show_tables()
        +table_add()
        +table_set_default()
        +table_delete()
        +table_modify()
        +counter_read()
        +register_read()
        +register_write()
        +meter_set_rates()
    }
    
    class Standard.Client {
        +bm_mt_add_entry()
        +bm_mt_delete_entry()
        +bm_mt_modify_entry()
        +bm_mt_set_default_action()
        +bm_counter_read()
        +bm_register_read()
        +bm_register_write()
        +bm_meter_set_rates()
    }
    
    class SwitchWContexts {
        +MatchErrorCode mt_add_entry()
        +MatchErrorCode mt_delete_entry()
        +MatchErrorCode mt_modify_entry()
        +MatchErrorCode mt_set_default_action()
    }
    
    class Context {
        +MatchErrorCode mt_add_entry()
        +MatchErrorCode mt_delete_entry()
        +MatchErrorCode mt_modify_entry()
        +MatchErrorCode mt_set_default_action()
    }
    
    class MatchTable {
        +MatchErrorCode add_entry()
        +MatchErrorCode delete_entry()
        +MatchErrorCode modify_entry()
        +MatchErrorCode set_default_action()
    }
    
    RuntimeAPI --> "Standard.Client"
    Standard.Client --> SwitchWContexts
    SwitchWContexts --> Context
    Context --> MatchTable
```

Sources: [tools/runtime_CLI.py:885-914](tools/runtime_CLI.py:885-914), [src/bm_runtime/Standard_server.cpp:31-101](src/bm_runtime/Standard_server.cpp:31-101), [include/bm/bm_sim/switch.h:333-372](include/bm/bm_sim/switch.h:333-372), [src/bm_sim/context.cpp:171-135](src/bm_sim/context.cpp:171-135)

## Example Usage

Here's an example of common CLI commands:

1. Adding a table entry:
   ```
   RuntimeCmd: table_add ipv4_lpm set_nhop 10.0.0.1/24 => 00:01:02:03:04:05 1
   ```

2. Setting a default action:
   ```
   RuntimeCmd: table_set_default ipv4_lpm drop
   ```

3. Deleting a table entry:
   ```
   RuntimeCmd: table_delete ipv4_lpm 0
   ```

4. Creating and configuring a multicast group:
   ```
   RuntimeCmd: mc_mgrp_create 1
   RuntimeCmd: mc_node_create 0 1 2 3
   RuntimeCmd: mc_node_associate 1 0
   ```

5. Reading a counter:
   ```
   RuntimeCmd: counter_read port_counters 1
   ```

Sources: [docs/runtime_CLI.md:15-277](docs/runtime_CLI.md:15-277), [targets/simple_switch/tests/CLI_tests/testdata/table_dump.in:1-15](targets/simple_switch/tests/CLI_tests/testdata/table_dump.in:1-15), [targets/simple_switch/tests/CLI_tests/testdata/table_dump.out:1-63](targets/simple_switch/tests/CLI_tests/testdata/table_dump.out:1-63)

## Runtime API Implementation

The runtime CLI interfaces with a Thrift-based API implemented by the switch. The main Thrift service is defined in `thrift_src/standard.thrift` and implemented by the `StandardHandler` class in `src/bm_runtime/Standard_server.cpp`.

Commands entered in the CLI are translated to API calls like:
- `bm_mt_add_entry`
- `bm_mt_delete_entry`
- `bm_mt_set_default_action`
- `bm_counter_read`
- `bm_register_write`
- `bm_meter_set_rates`

These API calls are processed by the switch's runtime interface which modifies the internal state of match tables, counters, meters, registers, and other components.

Sources: [thrift_src/standard.thrift:313-746](thrift_src/standard.thrift:313-746), [src/bm_runtime/Standard_server.cpp:105-171](src/bm_runtime/Standard_server.cpp:105-171), [include/bm/bm_sim/runtime_interface.h:50-102](include/bm/bm_sim/runtime_interface.h:50-102)

## Relation to Other BMv2 Components

The Runtime CLI is one of several ways to control a BMv2 switch:

```mermaid
graph TB
    User1["Control Plane\nApplication"] -->|"Python CLI\n(runtime_CLI.py)"| Thrift
    User2["P4Runtime\nController"] -->|"gRPC"| P4Runtime
    
    Thrift["Thrift RPC Server\n(Standard Handler)"] --> SwitchInt["Switch Internal State"]
    P4Runtime["P4Runtime Server\n(simple_switch_grpc)"] --> SwitchInt
    
    SwitchInt --> Tables["Match Tables"]
    SwitchInt --> Counters["Counters"]
    SwitchInt --> Registers["Registers"]
    SwitchInt --> Meters["Meters"]
    SwitchInt --> PRE["Packet Replication\nEngine"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class User1,User2,Thrift,P4Runtime,SwitchInt,Tables,Counters,Registers,Meters,PRE component;
```

The Runtime CLI is the original control interface for BMv2. The newer P4Runtime API (used by `simple_switch_grpc`) provides a more standardized interface that is designed to be target-independent.

Sources: [docs/simple_switch.md:29-53](docs/simple_switch.md:29-53), [targets/README.md:8-85](targets/README.md:8-85)

## Error Handling

The Runtime CLI handles various error conditions that may occur during command execution:

| Error Type | Description |
|------------|-------------|
| `InvalidTableOperation` | Error operating on a table (e.g., full table, invalid handle) |
| `InvalidCounterOperation` | Error operating on a counter |
| `InvalidMeterOperation` | Error operating on a meter |
| `InvalidRegisterOperation` | Error operating on a register |
| `InvalidLearnOperation` | Error with learning operations |
| `InvalidSwapOperation` | Error during configuration swap |
| `InvalidDevMgrOperation` | Error with device manager operations |

The CLI translates these error codes into meaningful error messages to display to the user.

Sources: [tools/runtime_CLI.py:730-771](tools/runtime_CLI.py:730-771), [thrift_src/standard.thrift:92-245](thrift_src/standard.thrift:92-245)

## Conclusion

The Runtime CLI provides a flexible and powerful interface for controlling BMv2 switches at runtime. It allows users to manage table entries, action profiles, counters, meters, registers, and multicast configurations through simple command-line operations. While newer interfaces like P4Runtime are available for more standardized control, the Runtime CLI remains a useful tool for debugging and testing P4 programs implemented in BMv2.

---

# Page: P4Runtime and PI

# P4Runtime and PI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PI/bm/PI/pi.h](PI/bm/PI/pi.h)
- [PI/src/action_helpers.cpp](PI/src/action_helpers.cpp)
- [PI/src/action_helpers.h](PI/src/action_helpers.h)
- [PI/src/common.cpp](PI/src/common.cpp)
- [PI/src/common.h](PI/src/common.h)
- [PI/src/direct_res_spec.cpp](PI/src/direct_res_spec.cpp)
- [PI/src/direct_res_spec.h](PI/src/direct_res_spec.h)
- [PI/src/pi.cpp](PI/src/pi.cpp)
- [PI/src/pi_act_prof_imp.cpp](PI/src/pi_act_prof_imp.cpp)
- [PI/src/pi_counter_imp.cpp](PI/src/pi_counter_imp.cpp)
- [PI/src/pi_imp.cpp](PI/src/pi_imp.cpp)
- [PI/src/pi_learn_imp.cpp](PI/src/pi_learn_imp.cpp)
- [PI/src/pi_meter_imp.cpp](PI/src/pi_meter_imp.cpp)
- [PI/src/pi_tables_imp.cpp](PI/src/pi_tables_imp.cpp)
- [include/bm/bm_sim/target_parser.h](include/bm/bm_sim/target_parser.h)
- [src/Makefile.am](src/Makefile.am)
- [src/bm_sim/target_parser.cpp](src/bm_sim/target_parser.cpp)
- [targets/simple_switch/main.cpp](targets/simple_switch/main.cpp)
- [targets/simple_switch_grpc/main.cpp](targets/simple_switch_grpc/main.cpp)
- [targets/simple_switch_grpc/switch_runner.cpp](targets/simple_switch_grpc/switch_runner.cpp)
- [targets/simple_switch_grpc/switch_runner.h](targets/simple_switch_grpc/switch_runner.h)
- [tests/test_target_parser.cpp](tests/test_target_parser.cpp)

</details>



## Purpose and Scope

This document explains the P4Runtime API and Protocol Independent (PI) interface in BMv2 (Behavioral Model version 2). P4Runtime is a standardized control plane API that allows external controllers to program and manage P4-programmable devices, while PI serves as a protocol-independent layer that translates between the P4Runtime API and the BMv2 implementation. Together, these components enable vendor-independent control plane applications to interface with the BMv2 switch.

## System Architecture

The P4Runtime and PI architecture in BMv2 consists of several key components that work together to provide control plane functionality.

```mermaid
graph TD
    subgraph "Control Plane"
        Client["Control Plane Client"]
    end
    
    subgraph "BMv2 with P4Runtime"
        P4Runtime["P4Runtime gRPC Server"]
        PI["Protocol Independent (PI) Layer"]
        SimpleSwitchGrpc["SimpleSwitchGrpcRunner"]
        SimpleSwitch["SimpleSwitch"]
        DataplaneInterface["DataplaneInterfaceServiceImpl"]
    end
    
    Client -- "P4Runtime API (gRPC)" --> P4Runtime
    P4Runtime -- "PI API" --> PI
    PI -- "BMv2 API" --> SimpleSwitch
    SimpleSwitchGrpc -- "manages" --> P4Runtime
    SimpleSwitchGrpc -- "manages" --> SimpleSwitch
    SimpleSwitchGrpc -- "optional" --> DataplaneInterface
    DataplaneInterface -- "packet I/O" --> SimpleSwitch
```

This architecture enables:
1. **Control Plane Clients** to communicate with the switch using P4Runtime API via gRPC
2. **P4Runtime gRPC Server** to expose standardized API for P4-programmable devices
3. **PI Layer** to translate P4Runtime API calls to BMv2-specific API calls
4. **SimpleSwitchGrpcRunner** to manage both the gRPC server and the switch instance
5. **SimpleSwitch** to implement the actual switch functionality
6. **DataplaneInterfaceServiceImpl** to provide an optional gRPC interface for packet I/O

Sources: 
- [targets/simple_switch_grpc/switch_runner.cpp]()
- [targets/simple_switch_grpc/main.cpp]()
- [PI/src/pi_imp.cpp]()

## SimpleSwitchGrpcRunner

The `SimpleSwitchGrpcRunner` class is the central component of the P4Runtime implementation in BMv2. It manages both the P4Runtime gRPC server and the SimpleSwitch instance.

```mermaid
classDiagram
    class SimpleSwitchGrpcRunner {
        -std::unique_ptr<SimpleSwitch> simple_switch
        -std::string grpc_server_addr
        -bm::DevMgrIface::port_t cpu_port
        -std::string dp_grpc_server_addr
        -DataplaneInterfaceServiceImpl* dp_service
        -std::unique_ptr<grpc::Server> dp_grpc_server
        +static SimpleSwitchGrpcRunner& get_instance(...)
        +int init_and_start(const bm::OptionsParser& parser)
        +void wait()
        +void shutdown()
        +void block_until_all_packets_processed()
        +bool is_dp_service_active()
    }
```

Key methods:
- `get_instance()`: Returns a singleton instance of the class
- `init_and_start()`: Initializes the SimpleSwitch and starts the gRPC server
- `wait()`: Waits for the gRPC server to finish
- `shutdown()`: Shuts down the gRPC server

The initialization process in `init_and_start()` connects all components together:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Runner as "SimpleSwitchGrpcRunner"
    participant Switch as "SimpleSwitch"
    participant PI as "PI Layer"
    participant gRPC as "P4Runtime gRPC Server"
    
    Main->>Runner: init_and_start()
    Runner->>Runner: Create DataplaneInterfaceServiceImpl (if needed)
    Runner->>Runner: Create NotificationsCapture
    Runner->>Switch: init_from_options_parser()
    Runner->>Runner: Set up transmit_fn
    Runner->>PI: bm::pi::register_switch()
    Runner->>gRPC: PIGrpcServerRunV2()
    Runner->>Switch: start_and_return()
```

Sources:
- [targets/simple_switch_grpc/switch_runner.h:52-107]()
- [targets/simple_switch_grpc/switch_runner.cpp:497-697]()
- [targets/simple_switch_grpc/main.cpp:230-239]()

## Protocol Independent (PI) Layer

The PI layer serves as a translation layer between the P4Runtime API and the BMv2 API. It's implemented in the `PI/` directory and consists of several components that handle different types of P4 objects.

```mermaid
graph TD
    subgraph "PI Layer"
        PI_Core["PI Core (pi_imp.cpp)"]
        PI_Tables["Tables (pi_tables_imp.cpp)"]
        PI_Counters["Counters (pi_counter_imp.cpp)"]
        PI_Meters["Meters (pi_meter_imp.cpp)"]
        PI_ActProf["Action Profiles (pi_act_prof_imp.cpp)"]
        PI_Learn["Learning (pi_learn_imp.cpp)"]
    end
    
    P4Runtime["P4Runtime gRPC Server"] -- "PI API calls" --> PI_Core
    P4Runtime -- "PI API calls" --> PI_Tables
    P4Runtime -- "PI API calls" --> PI_Counters
    P4Runtime -- "PI API calls" --> PI_Meters
    P4Runtime -- "PI API calls" --> PI_ActProf
    P4Runtime -- "PI API calls" --> PI_Learn
    
    PI_Core -- "BMv2 API calls" --> BMv2["BMv2 (SimpleSwitch)"]
    PI_Tables -- "BMv2 API calls" --> BMv2
    PI_Counters -- "BMv2 API calls" --> BMv2
    PI_Meters -- "BMv2 API calls" --> BMv2
    PI_ActProf -- "BMv2 API calls" --> BMv2
    PI_Learn -- "BMv2 API calls" --> BMv2
```

Each PI component implements specific functionality:

| Component | File | Description |
|-----------|------|-------------|
| PI Core | `PI/src/pi_imp.cpp` | Core functions for initialization, device management, and packet I/O |
| Tables | `PI/src/pi_tables_imp.cpp` | Table entry manipulation (add, modify, delete) |
| Counters | `PI/src/pi_counter_imp.cpp` | Counter read/write operations |
| Meters | `PI/src/pi_meter_imp.cpp` | Meter configuration operations |
| Action Profiles | `PI/src/pi_act_prof_imp.cpp` | Action profile member and group operations |
| Learning | `PI/src/pi_learn_imp.cpp` | Digest (learning) notifications |

Sources:
- [PI/src/pi_imp.cpp]()
- [PI/src/pi_tables_imp.cpp]()
- [PI/src/pi_meter_imp.cpp]()
- [PI/src/pi_counter_imp.cpp]()
- [PI/src/pi_act_prof_imp.cpp]()
- [PI/src/pi_learn_imp.cpp]()

### PI Core Functions

The PI core provides fundamental operations needed for P4Runtime:

- `_pi_init()`: Initializes the PI subsystem
- `_pi_assign_device()`: Associates a PI device with a BMv2 switch
- `_pi_update_device_start()` and `_pi_update_device_end()`: Handle P4 program updates
- `_pi_packetout_send()`: Sends packets from the control plane to the data plane

Sources:
- [PI/src/pi_imp.cpp:66-168]()

### PI Table Functions

The PI table component implements operations for match-action tables:

- `_pi_table_entry_add()`: Adds a table entry
- `_pi_table_entry_delete()`: Deletes a table entry
- `_pi_table_entry_modify()`: Modifies an existing table entry
- `_pi_table_entries_fetch()`: Retrieves all entries in a table

Sources:
- [PI/src/pi_tables_imp.cpp:769-1391]()

## Packet I/O

P4Runtime enables bidirectional packet communication between the control plane and data plane through the CPU port.

### Packet-In (Data Plane to Control Plane)

When a packet is received on the CPU port, it's forwarded to the control plane:

```mermaid
sequenceDiagram
    participant DP as "Data Plane"
    participant Switch as "SimpleSwitch"
    participant TransmitFn as "transmit_fn lambda"
    participant PI as "PI Layer"
    participant P4Runtime as "P4Runtime Server"
    participant CP as "Control Plane"
    
    DP->>Switch: Packet on CPU port
    Switch->>TransmitFn: transmit_fn(cpu_port, ...)
    TransmitFn->>PI: pi_packetin_receive()
    PI->>P4Runtime: Forward packet
    P4Runtime->>CP: P4Runtime StreamChannel message
```

The `transmit_fn` lambda is set up in `SimpleSwitchGrpcRunner::init_and_start()` to detect packets on the CPU port and forward them to the PI layer:

```cpp
auto transmit_fn = [this](bm::DevMgrIface::port_t port_num,
                         packet_id_t pkt_id, const char *buf, int len) {
  if (cpu_port > 0 && port_num == cpu_port) {
    BMLOG_DEBUG("Transmitting packet-in");
    auto status = pi_packetin_receive(simple_switch->get_device_id(),
                                       buf, static_cast<size_t>(len));
    if (status != PI_STATUS_SUCCESS)
      bm::Logger::get()->error("Error when transmitting packet-in");
  } else if (dp_service != nullptr) {
    dp_service->my_transmit_fn(port_num, pkt_id, buf, len);
  } else {
    simple_switch->transmit_fn(port_num, buf, len);
  }
};
```

Sources:
- [targets/simple_switch_grpc/switch_runner.cpp:588-603]()

### Packet-Out (Control Plane to Data Plane)

Packet-out is handled by the `_pi_packetout_send()` function in the PI layer:

```mermaid
sequenceDiagram
    participant CP as "Control Plane"
    participant P4Runtime as "P4Runtime Server"
    participant PI as "PI Layer"
    participant Switch as "SimpleSwitch"
    participant DP as "Data Plane"
    
    CP->>P4Runtime: P4Runtime StreamChannel message
    P4Runtime->>PI: _pi_packetout_send()
    PI->>Switch: switch_->receive(cpu_port, ...)
    Switch->>DP: Process packet
```

The implementation simply injects the packet into the switch through the CPU port:

```cpp
pi_status_t _pi_packetout_send(pi_dev_id_t dev_id, const char *pkt,
                             size_t size) {
  _BM_UNUSED(dev_id);
  if (pibmv2::cpu_port == 0) return PI_STATUS_PACKETOUT_SEND_ERROR;
  pibmv2::switch_->receive(pibmv2::cpu_port, pkt, static_cast<int>(size));
  return PI_STATUS_SUCCESS;
}
```

Sources:
- [PI/src/pi_imp.cpp:152-158]()

## Notifications

BMv2 generates various notifications that need to be forwarded to the control plane. This is handled by the `NotificationsCapture` class in `switch_runner.cpp`.

```mermaid
graph TD
    subgraph "BMv2"
        Switch["SimpleSwitch"]
        LearnEngine["LearnEngine"]
        AgeingMonitor["AgeingMonitor"]
    end
    
    subgraph "NotificationsCapture"
        HandleSWP["handle_SWP()"]
        HandleLEA["handle_LEA()"]
        HandleAGE["handle_AGE()"]
    end
    
    subgraph "PI/P4Runtime"
        PI_Learn["PI Learning"]
        TableIdle["Table Idle Timeout"]
    end
    
    Switch -- "SWP notification" --> HandleSWP
    LearnEngine -- "LEA notification" --> HandleLEA
    AgeingMonitor -- "AGE notification" --> HandleAGE
    
    HandleLEA -- "pi_learn_new_msg()" --> PI_Learn
    HandleAGE -- "table_idle_timeout_notify()" --> TableIdle
```

The `NotificationsCapture` class intercepts three types of notifications:

1. **SWP (Swap)**: Notifications about P4 program swaps
2. **LEA (Learning)**: Notifications about newly learned entries
3. **AGE (Ageing)**: Notifications about idle table entries

These notifications are then translated to the appropriate PI/P4Runtime notifications and sent to the control plane.

Sources:
- [targets/simple_switch_grpc/switch_runner.cpp:279-494]()

## CPU Port Configuration

The CPU port is a special port used for communication between the data plane and control plane. It's specified when creating the `SimpleSwitchGrpcRunner` instance:

```cpp
SimpleSwitchGrpcRunner::SimpleSwitchGrpcRunner(
    bool enable_swap,
    std::string grpc_server_addr,
    bm::DevMgrIface::port_t cpu_port,
    std::string dp_grpc_server_addr,
    bm::DevMgrIface::port_t drop_port,
    std::shared_ptr<SSLOptions> ssl_options,
    size_t nb_queues_per_port)
    : simple_switch(new SimpleSwitch(enable_swap, drop_port,
                                     nb_queues_per_port)),
      grpc_server_addr(grpc_server_addr), cpu_port(cpu_port),
      dp_grpc_server_addr(dp_grpc_server_addr),
      dp_service(nullptr),
      dp_grpc_server(nullptr),
      ssl_options(ssl_options) {
  PIGrpcServerInit();
}
```

The CPU port is registered with the PI layer in `init_and_start()`:

```cpp
bm::pi::register_switch(simple_switch.get(), cpu_port);
```

This configuration allows the PI layer to send and receive packets through the CPU port, enabling packet-in and packet-out functionality.

Sources:
- [targets/simple_switch_grpc/switch_runner.cpp:497-513]()
- [targets/simple_switch_grpc/switch_runner.cpp:606]()
- [PI/bm/PI/pi.h:34]()

## Command-Line Interface

When running `simple_switch_grpc`, several command-line options are available for configuring P4Runtime and PI:

| Option | Description |
|--------|-------------|
| `--grpc-server-addr` | Bind gRPC server to given address (default: 0.0.0.0:9559) |
| `--cpu-port` | Set the CPU port for packet-in/packet-out functionality |
| `--dp-grpc-server-addr` | Use a gRPC channel for dataplane packets |
| `--grpc-server-ssl` | Enable SSL/TLS for the gRPC server |
| `--disable-swap` | Disable JSON swapping at runtime (not recommended with P4Runtime) |

Sources:
- [targets/simple_switch_grpc/main.cpp:39-83]()

## Summary

The P4Runtime and PI components in BMv2 provide a standardized way for control plane applications to interact with the switch. Key aspects of this implementation include:

1. **SimpleSwitchGrpcRunner**: Central class that manages both the gRPC server and the SimpleSwitch instance
2. **PI Layer**: Translation layer between P4Runtime API and BMv2 API
3. **CPU Port**: Special port used for packet I/O between control plane and data plane
4. **Notifications**: System for forwarding BMv2 events to the control plane

Together, these components enable external control plane applications to configure and manage BMv2 using the standardized P4Runtime API, making the development of control plane applications more portable across different P4 targets.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bm/bm_sim/calculations.h](include/bm/bm_sim/calculations.h)
- [src/bm_sim/calculations.cpp](src/bm_sim/calculations.cpp)
- [tests/test_ageing.cpp](tests/test_ageing.cpp)
- [tests/test_calculations.cpp](tests/test_calculations.cpp)
- [tests/test_checksums.cpp](tests/test_checksums.cpp)
- [tests/test_learning.cpp](tests/test_learning.cpp)

</details>



This page documents advanced functionality provided by BMv2 (Behavioral Model v2) that extends its core packet processing capabilities. These features enable more complex networking behaviors such as MAC address learning, entry timeout mechanisms, flexible checksums, and advanced hash calculations.

For information about basic match-action table functionality, see [Match-Action Tables](#3). For target-specific implementations, see [Target Implementations](#4).

## Learning Engine

The Learning Engine provides mechanisms for control plane notification when the data plane encounters specific packets. This is particularly useful for implementing MAC address learning and similar features where the switch needs to dynamically build forwarding tables.

```mermaid
graph TB
    subgraph "Learning Flow"
        Packet[["Packet"]] --> |"1. learn(list_id, packet)"| LearnEngine["LearnEngine"]
        LearnEngine --> |"2. Buffer sample"| SampleBuffer["Sample Buffer"]
        SampleBuffer --> |"3. Trigger notification (max samples or timeout)"| LearnWriter["MemoryAccessor (writer)"]
        LearnWriter --> |"4. Read notification"| ControlPlane["Control Plane"]
        ControlPlane --> |"5. ack(list_id, buffer_id)"| LearnEngine
    end

    subgraph "Learning Components"
        LearnList["LearnList"]
        LearnEngine --> LearnList
        LearnList --> ListFields["Fields to extract"]
        LearnList --> ListConsts["Constants to include"]
        LearnList --> MaxSamples["Max samples"]
        LearnList --> Timeout["Timeout (ms)"]
    end
```

The learning engine operates by:

1. **Creating learn lists**: Each list specifies which packet fields to extract and buffer
2. **Collecting samples**: When `learn()` is called, fields are extracted from the packet
3. **Filtering**: Duplicate notifications for the same values are suppressed
4. **Notification**: When either max samples is reached or timeout occurs
5. **Acknowledgment**: Control plane must acknowledge notifications

### Key Components

- **LearnEngineIface**: Interface for the learning engine
- **Learn Lists**: Define what fields to extract from packets
- **Notification Buffer**: Collects samples before sending them to control plane
- **Filtering Mechanism**: Prevents duplicate notifications until acknowledgment

### Configuration Options

| Parameter | Description | Dynamic Update |
|-----------|-------------|----------------|
| `max_samples` | Maximum samples before notification | Yes |
| `timeout_ms` | Time in milliseconds before notification | Yes |
| `learn_writer` | Output channel for notifications | No |
| `fields/constants` | Data to extract from packets | No |

### Code Example

Learning engine usage involves three main steps:

1. **List creation and configuration**
```
learn_engine->list_create(list_id, "digest_name", max_samples, timeout_ms);
learn_engine->list_push_back_field(list_id, header_id, field_offset);
learn_engine->list_init(list_id);
```

2. **Learning from packets**
```
learn_engine->learn(list_id, packet);
```

3. **Acknowledging notifications**
```
learn_engine->ack(list_id, buffer_id, sample_id);
// or
learn_engine->ack_buffer(list_id, buffer_id);
```

Sources: [tests/test_learning.cpp:95-100](), [tests/test_learning.cpp:134-136](), [tests/test_learning.cpp:328-329]()

## Ageing Monitor

The Ageing Monitor automatically tracks and notifies the control plane about table entries that have expired (aged out). This is essential for implementing MAC learning tables with timeouts, flow tables, and other stateful mechanisms that require cleanup.

```mermaid
graph TB
    subgraph "Ageing Components"
        AgeingMonitor["AgeingMonitorIface"] --> |"monitors"| Tables["Match Tables"]
        Tables --> |"stores"| Entries["Table Entries"]
        Entries --> |"have"| TTL["Time-to-Live (TTL)"]
        AgeingMonitor --> |"notifies via"| Writer["MemoryAccessor"]
        Writer --> ControlPlane["Control Plane"]
    end

    subgraph "Ageing Workflow"
        Packet[["Packet"]] --> |"1. lookup()"| Tables
        Tables --> |"2. update timestamp"| Entries
        AgeingMonitor --> |"3. periodic sweep"| Tables
        Tables --> |"4. expired entries"| AgeingMonitor
        AgeingMonitor --> |"5. notification"| Writer
    end
```

### Key Components

- **AgeingMonitorIface**: Tracks TTL for table entries
- **Sweep Interval**: Periodically checks for expired entries
- **TTL Mechanism**: Each entry has a time-to-live value
- **Notification System**: Alerts control plane about expired entries

### Entry TTL Management

Entries can be assigned a TTL when added to a table. The ageing monitor will:
- Track which entries are due to expire
- Periodically sweep tables to find expired entries
- Send notifications to the control plane when entries expire
- Automatically handle timestamps when entries are accessed

Sources: [tests/test_ageing.cpp:113-121](), [tests/test_ageing.cpp:142-144]()

## Calculations and Hashing

BMv2 provides a flexible system for calculating hash values, checksums, and other derived values from packet fields. This is used for implementing features like ECMP (Equal-Cost Multi-Path), load balancing, and checksum verification.

```mermaid
classDiagram
    class Calculation {
        +output(packet)
    }
    
    class NamedCalculation {
        +name
        +id
        +output(packet)
    }
    
    class BufBuilder {
        +push_back_field()
        +push_back_constant()
        +push_back_header()
        +append_payload()
    }
    
    class RawCalculationIface {
        +output(buffer, size)
        +clone()
    }
    
    class RawCalculation {
        +output_(buffer, size)
        +clone_()
        +get_hash_fn()
    }
    
    class CalculationsMap {
        +register_one()
        +get_copy()
    }
    
    Calculation --> BufBuilder: uses
    Calculation --> RawCalculationIface: uses
    NamedCalculation --|> Calculation
    RawCalculation --|> RawCalculationIface
    CalculationsMap --> RawCalculationIface: stores
```

### Supported Hash Algorithms

BMv2 supports numerous hash algorithms out of the box:

| Algorithm | Description | Use Cases |
|-----------|-------------|-----------|
| xxh64 | Fast non-cryptographic hash | General purpose |
| crc16/crc32 | Cyclic redundancy check | Error detection |
| cksum16/csum16 | 16-bit checksum | IP/TCP/UDP checksums |
| xor16/xor32 | XOR-based hash | Simple hash functions |
| toeplitz | Toeplitz hash | RSS (Receive Side Scaling) |
| identity | Identity function | Testing, debugging |
| round_robin | Counter-based distribution | Load balancing |

### Custom CRC Configurations

BMv2 supports runtime-configurable CRC calculations with the following parameters:

- Polynomial
- Initial remainder
- Final XOR value
- Data reflection flag
- Remainder reflection flag

Example of custom CRC configuration:
```
CustomCrcMgr<uint16_t>::update_config(
    calculation, {0x1021, 0xffff, 0x0000, false, false}
);
```

Sources: [src/bm_sim/calculations.cpp:198-201](), [tests/test_calculations.cpp:491-494]()

## Checksums

BMv2 provides flexible checksum calculation and verification, which is essential for protocols like IP, TCP, and UDP. The checksum system can verify existing checksums in packets and update them when fields change.

```mermaid
graph TB
    subgraph "Checksum Types"
        CalcBasedChecksum["CalcBasedChecksum"] --> |"uses"| Calculation
        IPv4Checksum["IPv4Checksum"] --> |"specialized for"| IPHeader["IP Header Checksum"]
    end
    
    subgraph "Checksum Operations"
        Packet[["Packet"]] --> |"verify()"| ChecksumEngine["Checksum Engine"]
        ChecksumEngine --> |"if valid"| Valid["Valid Result"]
        ChecksumEngine --> |"if invalid"| Invalid["Invalid Result"]
        
        Packet --> |"update()"| ChecksumEngine
        ChecksumEngine --> |"modify"| PacketChecksum["Packet Checksum Field"]
    end
    
    subgraph "Conditional Checksums"
        Expression["Expression"] --> |"controls"| ChecksumEngine
        Expression --> |"evaluates to"| Boolean["true/false"]
        Boolean --> |"determines if"| Execute["Execute Checksum"]
    end
```

### Checksum Features

- **Verification**: Validates packet checksums against calculated values
- **Update**: Recalculates and updates checksum fields
- **Conditional Execution**: Conditional expressions determine when checksums are applied
- **IPv4 Specialized Implementation**: Optimized for IPv4 header checksum
- **Calculation-Based Implementation**: Flexible checksumming using the calculations framework

### Checksum Types

1. **IPv4Checksum**: Specifically for IPv4 header checksum
2. **CalcBasedChecksum**: General-purpose checksum based on `Calculation` objects

Checksums can be made conditional by setting conditions that determine when they should be applied:

```
auto condition = std::unique_ptr<Expression>(new Expression);
condition->push_back_load_bool(true);
condition->build();
checksum_engine->set_checksum_condition(std::move(condition));
```

Sources: [tests/test_checksums.cpp:208-214](), [tests/test_checksums.cpp:316-317]()

## Hash Function Registration and Extensibility

BMv2 provides a registration mechanism that allows adding new hash algorithms through a simple interface. This makes the system extensible for supporting custom algorithms.

### Registering a New Hash Function

To register a new hash function:

1. Define a hash functor with the correct signature:
```
struct new_hash {
  uint32_t operator()(const char *buf, size_t s) const {
    // Implementation
  }
};
```

2. Register the hash using the `REGISTER_HASH` macro:
```
REGISTER_HASH(new_hash)
```

3. The hash is now available via the `CalculationsMap` for use in calculations

This extensibility allows implementing custom algorithms without modifying the core system.

Sources: [include/bm/bm_sim/calculations.h:333-341](), [src/bm_sim/calculations.cpp:520-529]()

## Integrating Advanced Features

These advanced features can be combined to implement complex network functionality:

```mermaid
graph TB
    subgraph "Integrated Feature Example: MAC Learning Table"
        Packet[["Packet"]] --> |"1. learn source MAC"| LearnEngine["Learning Engine"]
        LearnEngine --> |"2. notify"| ControlPlane["Control Plane"]
        ControlPlane --> |"3. add entry with TTL"| Table["MAC Table"]
        Table --> |"4. monitored by"| AgeingMonitor["Ageing Monitor"]
        AgeingMonitor --> |"5. notify expired entries"| ControlPlane
        Packet --> |"6. lookup destination MAC"| Table
        Table --> |"7. apply action"| Packet
        Packet --> |"8. verify/update checksums"| Checksums["Checksum Engine"]
    end
```

By leveraging these advanced features together, you can create sophisticated networking devices that dynamically learn, age out stale information, load balance traffic, and maintain packet integrity.

Sources: [tests/test_learning.cpp](), [tests/test_ageing.cpp](), [tests/test_checksums.cpp](), [tests/test_calculations.cpp]()

---

# Page: Learning and Ageing

# Learning and Ageing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_ageing.cpp](tests/test_ageing.cpp)
- [tests/test_learning.cpp](tests/test_learning.cpp)

</details>



## Purpose and Scope

This document details two core features of the behavioral-model (bmv2) switch implementation: the Learning Engine and the Ageing Monitor. These components enable dynamic behaviors in P4 switches:

- **Learning Engine**: Enables a data plane to send digests (collections of extracted fields) to the control plane, facilitating MAC learning and similar functionality.
- **Ageing Monitor**: Manages time-to-live (TTL) for table entries, automatically removing expired entries and notifying the control plane.

For information about the general packet processing pipeline in which these features operate, see [Packet Processing Pipeline](#6.2).

## Learning Engine

### Overview

The Learning Engine provides a mechanism for the data plane to notify the control plane about specific packet field combinations that need to be learned. It's commonly used for MAC learning tables in L2 switches, where the switch learns source MAC addresses and their corresponding input ports.

```mermaid
flowchart TD
    subgraph "Data Plane"
        packet["Incoming Packet"]
        learn["learn() Call"]
        filter["Duplicate Filter"]
    end
    
    subgraph "Learning Engine"
        lists["Learning Lists"]
        buffer["Sample Buffer"]
        timer["Timeout Timer"]
    end
    
    subgraph "Control Plane Integration"
        writer["Learn Writer (IPC)"]
        callback["Callback Interface"]
        cp["Control Plane"]
    end
    
    packet --> learn
    learn --> filter
    filter --> |"New Sample"| buffer
    buffer --> |"Buffer Full or\nTimeout"| writer
    buffer --> |"Buffer Full or\nTimeout"| callback
    timer --> |"Trigger"| buffer
    writer --> cp
    callback --> cp
    cp --> |"Acknowledgment"| filter
```

Sources: [tests/test_learning.cpp:21-122]()

### Architecture and Components

The Learning Engine implementation has the following key components:

```mermaid
classDiagram
    class "LearnEngineIface" {
        +list_create()
        +list_push_back_field()
        +list_push_back_constant()
        +list_init()
        +list_set_learn_writer()
        +list_set_learn_cb()
        +list_set_timeout()
        +list_set_max_samples()
        +learn()
        +ack()
        +ack_buffer()
    }
    
    class "Learn Writer" {
        +write()
        +read()
    }
    
    class "Learning List" {
        -list_id
        -fields
        -max_samples
        -timeout_ms
    }
    
    class "Sample Buffer" {
        -buffer_id
        -samples
    }
    
    class "Filter" {
        -track unique samples
    }
    
    "LearnEngineIface" -- "Learning List" : manages
    "Learning List" -- "Sample Buffer" : collects
    "Sample Buffer" -- "Learn Writer" : writes to
    "Sample Buffer" -- "Filter" : uses
```

Sources: [tests/test_learning.cpp:21-122]()

### Configuration and Usage

The Learning Engine is configured in several steps:

1. **Create learning lists** - Each learning list identifies a specific digest type
2. **Configure list parameters** - Set maximum samples and timeout
3. **Add fields to list** - Define which packet fields to extract 
4. **Initialize the list** - Prepare the list for use
5. **Process packets** - Call learn() when a relevant packet arrives

When the learn() method is called on a packet, the engine:
1. Extracts the specified fields
2. Filters duplicates (avoids repeated notifications for identical data)
3. Buffers the sample until either:
   - The maximum number of samples is reached
   - The timeout expires
4. Sends the collected samples to the control plane

Sources: [tests/test_learning.cpp:95-101](), [tests/test_learning.cpp:125-150]()

### Message Format

Learning notifications follow a standardized format:

```
+---------------------+
| Message Header      |
|  - sub_topic        |
|  - switch_id        |
|  - cxt_id           |
|  - list_id          |
|  - buffer_id        |
|  - num_samples      |
+---------------------+
| Sample 1 Data       |
+---------------------+
| Sample 2 Data       |
+---------------------+
| ...                 |
+---------------------+
```

Sources: [tests/test_learning.cpp:136-147]()

### Filtering and Acknowledgments

The Learning Engine implements a filtering mechanism to avoid duplicate notifications. Once a sample has been sent to the control plane, identical samples are filtered out until the control plane acknowledges receipt of the notification. This is done through:

- `ack()` - Acknowledges specific samples
- `ack_buffer()` - Acknowledges an entire buffer of samples

After acknowledgment, the filter is cleared and new notifications for the same data can be generated.

Sources: [tests/test_learning.cpp:304-411]()

## Ageing Monitor

### Overview

The Ageing Monitor tracks table entries with time-to-live (TTL) values and removes them when they expire. This enables automatically cleaning up stale entries from match tables without requiring explicit control plane intervention.

```mermaid
flowchart TD
    subgraph "Table Operations"
        add["Add Entry with TTL"]
        lookup["Table Lookup"]
    end
    
    subgraph "Ageing Monitor"
        tables["Monitored Tables"]
        sweep["Periodic Sweep"]
        notify["Expiry Notification"]
    end
    
    subgraph "Control Plane"
        writer["Ageing Writer"]
        cp["Control Plane Agent"]
    end
    
    add --> |"Entry + TTL"| tables
    lookup --> |"Update Timestamp"| tables
    sweep --> |"Check TTLs"| tables
    tables --> |"Expired Entries"| notify
    notify --> writer
    writer --> cp
```

Sources: [tests/test_ageing.cpp:45-145]()

### Architecture and Components

The Ageing Monitor implementation consists of:

```mermaid
classDiagram
    class "AgeingMonitorIface" {
        +add_table()
        +get_table_name_from_id()
        +set_sweep_interval()
    }
    
    class "MatchTable" {
        +set_entry_ttl()
        +sweep_entries()
    }
    
    class "SweepThread" {
        -interval_ms
        -run()
    }
    
    class "MemoryAccessor" {
        +write()
        +read()
    }
    
    "AgeingMonitorIface" -- "MatchTable" : monitors
    "AgeingMonitorIface" -- "SweepThread" : manages
    "AgeingMonitorIface" -- "MemoryAccessor" : notifies via
```

Sources: [tests/test_ageing.cpp:45-145]()

### Configuration and Operation

The Ageing Monitor operates as follows:

1. **Initialization** - The monitor is created with a sweep interval
2. **Table Registration** - Match tables with ageing enabled are added to the monitor
3. **Entry TTL Assignment** - Table entries are created with a TTL value
4. **Periodic Sweeps** - The monitor periodically checks all tables for expired entries
5. **Expiry Processing** - Expired entries are removed and notifications sent to the control plane

When a table lookup matches an entry with a TTL, its timestamp is updated, preventing premature expiry as long as the entry is actively used.

Sources: [tests/test_ageing.cpp:147-173]()

### Ageing Behavior

The key behaviors of the Ageing Monitor include:

1. **TTL-based Expiry** - Entries are removed after their TTL expires
2. **Activity-based Reset** - The TTL timer resets when an entry is matched
3. **Silent Removal** - Expired entries are removed without requiring control plane action
4. **Expiry Notification** - The control plane is notified when entries expire

This mechanism is particularly useful for forwarding tables that should forget unused paths and for stateful firewall rules that should expire after a period of inactivity.

Sources: [tests/test_ageing.cpp:175-198]()

## Integration with the bmv2 Architecture

Both the Learning Engine and Ageing Monitor integrate with the rest of the bmv2 architecture as follows:

```mermaid
flowchart TD
    subgraph "Packet Processing"
        parser["Parser"]
        pipeline["Match-Action Pipeline"]
        deparser["Deparser"]
    end
    
    subgraph "State Management"
        tables["Match Tables"]
        learn["Learning Engine"]
        ageing["Ageing Monitor"]
    end
    
    subgraph "Control Plane Interface"
        runtime["Runtime API"]
        notifications["Notifications"]
    end
    
    parser --> pipeline
    pipeline --> deparser
    pipeline --> |"learn() action"| learn
    pipeline --> |"table lookup"| tables
    tables --> |"register tables"| ageing
    learn --> notifications
    ageing --> notifications
    notifications --> runtime
    runtime --> tables
```

Sources: [tests/test_learning.cpp:46-122](), [tests/test_ageing.cpp:45-145]()

## Use Cases and Examples

### Learning Engine Use Cases

1. **MAC Learning** - Learn source MAC addresses and ports
2. **Flow Detection** - Identify new network flows for dynamic rule insertion
3. **Traffic Analysis** - Send traffic statistics to the control plane

### Ageing Monitor Use Cases

1. **Connection Tracking** - Expire inactive connections
2. **Cache Management** - Remove stale cache entries
3. **Dynamic ACLs** - Expire temporary access rules

## Summary

The Learning Engine and Ageing Monitor are critical components that enable dynamic behavior in the bmv2 switch implementation:

- The **Learning Engine** facilitates communication from the data plane to the control plane for learning new information.
- The **Ageing Monitor** manages the lifecycle of table entries based on time and activity.

Together, these components allow the switch to adapt to network conditions without continuous control plane intervention, striking a balance between programmability and autonomy.

Sources: [tests/test_learning.cpp](), [tests/test_ageing.cpp]()

---

# Page: Packet Processing Pipeline

# Packet Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Doxyfile](Doxyfile)
- [Doxymain.md](Doxymain.md)
- [docs/runtime_CLI.md](docs/runtime_CLI.md)
- [docs/simple_switch.md](docs/simple_switch.md)
- [include/bm/bm_sim/queueing.h](include/bm/bm_sim/queueing.h)
- [targets/README.md](targets/README.md)
- [targets/l2_switch/l2_switch.cpp](targets/l2_switch/l2_switch.cpp)
- [targets/simple_router/simple_router.cpp](targets/simple_router/simple_router.cpp)
- [targets/simple_switch/simple_switch.cpp](targets/simple_switch/simple_switch.cpp)
- [targets/simple_switch/simple_switch.h](targets/simple_switch/simple_switch.h)
- [targets/simple_switch/sswitch_CLI.py](targets/simple_switch/sswitch_CLI.py)
- [targets/simple_switch/thrift/simple_switch.thrift](targets/simple_switch/thrift/simple_switch.thrift)
- [targets/simple_switch/thrift/src/SimpleSwitch_server.cpp](targets/simple_switch/thrift/src/SimpleSwitch_server.cpp)
- [tests/test_queueing.cpp](tests/test_queueing.cpp)

</details>



This page explains the packet processing pipeline in BMv2 (Behavioral Model version 2), focusing specifically on how packets flow through the switch from reception to transmission. This document covers the multi-threaded architecture of the pipeline, queuing mechanisms, and packet processing operations including special cases such as multicast, cloning, resubmit, and recirculate.

For information about match-action tables specifically, see [Match-Action Tables](#3). For information about target implementations that use this pipeline, see [Target Implementations](#4).

## Overview of the Pipeline

The packet processing pipeline in BMv2 follows a multi-threaded architecture with separate threads for different stages of packet processing. This approach allows for parallel processing and better performance.

```mermaid
graph TD
    subgraph "Packet Processing Pipeline"
        Receive["Packet Reception"]
        Input["Input Buffer"]
        Ingress["Ingress Processing\n- Parser\n- Match-Action\n- Metadata Initialization"]
        PRE["Packet Replication Engine (PRE)"]
        QueueBuffer["Egress Queuing"]
        Egress["Egress Processing\n- Match-Action\n- Metadata Processing"]
        Deparser["Deparser"]
        Output["Output Buffer"]
        Transmit["Packet Transmission"]
        
        Receive --> Input
        Input --> Ingress
        Ingress --> PRE
        PRE --> |"Unicast/Drop"| QueueBuffer
        PRE --> |"Multicast"| QueueBuffer
        PRE --> |"Clone"| QueueBuffer
        PRE --> |"Resubmit"| Input
        QueueBuffer --> Egress
        Egress --> |"Process"| Deparser
        Egress --> |"Clone"| QueueBuffer
        Egress --> |"Recirculate"| Input
        Deparser --> Output
        Output --> Transmit
    end
```

Sources: [targets/simple_switch/simple_switch.cpp:285-305](), [targets/simple_switch/simple_switch.cpp:480-642](), [targets/simple_switch/simple_switch.cpp:645-770](), [targets/simple_switch/simple_switch.cpp:385-396]()

## Thread Architecture

The BMv2 packet processing pipeline is implemented using multiple threads that work in parallel:

1. **Ingress Thread**: Processes packets through the ingress pipeline (parser, ingress match-action)
2. **Egress Threads**: Multiple threads (default: 4) process packets through the egress pipeline
3. **Transmit Thread**: Handles the transmission of packets to output ports

```mermaid
classDiagram
    class SimpleSwitch {
        +start_and_return_()
        -ingress_thread()
        -egress_thread(worker_id)
        -transmit_thread()
        -input_buffer
        -egress_buffers
        -output_buffer
    }
    
    class InputBuffer {
        +push_front(PacketType, Packet)
        +pop_back(Packet*)
        -queue_hi
        -queue_lo
    }
    
    class EgressBuffers {
        +push_front(port, priority, Packet)
        +pop_back(worker_id, port*, priority*, Packet*)
        +set_capacity(port, priority, depth)
        +set_rate(port, priority, rate_pps)
    }
    
    class OutputBuffer {
        +push_front(Packet)
        +pop_back(Packet*)
    }
    
    SimpleSwitch --> InputBuffer : "uses"
    SimpleSwitch --> EgressBuffers : "uses"
    SimpleSwitch --> OutputBuffer : "uses"
```

Sources: [targets/simple_switch/simple_switch.cpp:275-282](), [targets/simple_switch/simple_switch.h:138-145](), [targets/simple_switch/simple_switch.h:167-170]()

## Packet Flow Details

### 1. Packet Reception

When a packet arrives at the switch, the `receive_()` method is called, which:
1. Creates a new packet object with appropriate metadata
2. Initializes standard metadata fields (e.g., ingress_port, packet_length)
3. Pushes the packet to the input buffer for processing

```mermaid
sequenceDiagram
    External->>SimpleSwitch: receive_(port_num, buffer, len)
    SimpleSwitch->>SimpleSwitch: new_packet_ptr()
    SimpleSwitch->>SimpleSwitch: Set standard_metadata fields
    SimpleSwitch->>InputBuffer: push_front(NORMAL, packet)
```

Sources: [targets/simple_switch/simple_switch.cpp:238-271]()

### 2. Ingress Processing

The ingress thread continuously pops packets from the input buffer and processes them:

1. **Parser Stage**: The parser extracts headers according to the P4 program
2. **Ingress Match-Action**: The ingress pipeline processes the packet through match-action tables
3. **Post-Ingress Decisions**: Based on metadata and match-action results, several actions can occur:
   - Packet cloning
   - Learning (digest)
   - Packet resubmission
   - Multicast replication
   - Unicast to an egress port
   - Packet drop

```mermaid
graph TD
    subgraph "Ingress Processing"
        Pop["Pop packet from input buffer"]
        Parser["Parse packet (extract headers)"]
        Ingress["Apply ingress pipeline"]
        Decision{"Post-ingress decision"}
        
        Pop --> Parser
        Parser --> Ingress
        Ingress --> Decision
        
        Decision -->|"Clone"| CloneI["Create clone copies"]
        Decision -->|"Resubmit"| Resubmit["Push to input buffer"]
        Decision -->|"Multicast"| Multicast["Replicate to multiple ports"]
        Decision -->|"Drop"| Drop["Drop packet"]
        Decision -->|"Unicast"| Unicast["Enqueue to egress buffer"]
        
        CloneI --> CloneEnqueue["Enqueue clones"]
        Multicast --> MultiEnqueue["Enqueue copies"]
    end
```

Sources: [targets/simple_switch/simple_switch.cpp:480-642](), [docs/simple_switch.md:246-351]()

### 3. Packet Replication Engine (PRE)

The Packet Replication Engine handles multicast replication and cloning operations:

1. **Multicast**: If the `mcast_grp` field is set to a non-zero value, the packet is replicated according to the multicast group configuration.
2. **Ingress-to-Egress Cloning**: Creates a copy of the packet as it was at the beginning of ingress and sends it to the specified egress port(s).

```mermaid
graph TD
    subgraph "Packet Replication Engine"
        Check{"Check operation"}
        Check -->|"Multicast"| Multicast["Look up mcast_grp"]
        Check -->|"Clone"| Clone["Get clone session config"]
        
        Multicast --> Replicate["Create copies with (egress_port, egress_rid)"]
        Clone --> CreateClone["Create clone with preserved fields"]
        
        Replicate --> Enqueue1["Enqueue to egress buffers"]
        CreateClone --> Enqueue2["Enqueue to egress buffers"]
    end
```

Sources: [targets/simple_switch/simple_switch.cpp:459-476](), [docs/runtime_CLI.md:25-100]()

### 4. Queueing

BMv2 implements a flexible queueing system between ingress and egress:

1. **Egress Buffers**: Packets are stored in egress buffers after ingress processing.
2. **Priority Queueing**: Supports multiple priority queues per egress port.
3. **Rate Limiting**: Optional rate limiting per queue or per port.

Each queue has configurable:
- Capacity (maximum number of packets)
- Rate (packets per second)

```mermaid
graph TD
    subgraph "Queueing"
        In["Packet from PRE"]
        PQ{"Priority Queue?"}
        In --> PQ
        
        PQ -->|"Yes"| PriorityQ["Enqueue according to priority"]
        PQ -->|"No"| DefaultQ["Default Queue"]
        
        PriorityQ --> RL1{"Rate Limited?"}
        DefaultQ --> RL2{"Rate Limited?"}
        
        RL1 -->|"Yes"| RLQ1["Apply rate limiting"]
        RL1 -->|"No"| Store1["Store in queue"]
        
        RL2 -->|"Yes"| RLQ2["Apply rate limiting"]
        RL2 -->|"No"| Store2["Store in queue"]
        
        RLQ1 --> Store1
        RLQ2 --> Store2
        
        Store1 --> Out["To Egress Processing"]
        Store2 --> Out
    end
```

Sources: [include/bm/bm_sim/queueing.h:250-360](), [tests/test_queueing.cpp:40-119](), [targets/simple_switch/simple_switch.cpp:404-425]()

### 5. Egress Processing

The egress thread processes packets from the egress buffers:

1. **Egress Match-Action**: Applies egress pipeline processing
2. **Egress Cloning**: Optional cloning of packets after egress processing
3. **Recirculation**: Optional recirculation back to ingress
4. **Deparser**: Reconstructs the modified packet

```mermaid
graph TD
    subgraph "Egress Processing"
        Pop["Pop packet from egress buffer"]
        ApplyEgress["Apply egress pipeline"]
        Decision{"Post-egress decision"}
        
        Pop --> ApplyEgress
        ApplyEgress --> Decision
        
        Decision -->|"Clone"| Clone["Create egress clone"]
        Decision -->|"Drop"| Drop["Drop packet"]
        Decision -->|"Recirculate"| Recirc["Push to input buffer"]
        Decision -->|"Transmit"| Deparse["Deparse packet"]
        
        Clone --> CloneEnqueue["Enqueue clone"]
        Deparse --> Enqueue["Enqueue to output buffer"]
    end
```

Sources: [targets/simple_switch/simple_switch.cpp:645-770](), [docs/simple_switch.md:354-436]()

### 6. Packet Transmission

The transmit thread handles the final transmission of packets:

1. **Pop from Output Buffer**: Retrieve packets ready for transmission
2. **Transmit**: Call the configured transmit function to send the packet out of the appropriate port

```mermaid
sequenceDiagram
    TransmitThread->>OutputBuffer: pop_back(&packet)
    OutputBuffer-->>TransmitThread: packet
    TransmitThread->>SimpleSwitch: my_transmit_fn(port, packet_id, data, size)
```

Sources: [targets/simple_switch/simple_switch.cpp:385-396]()

## Special Packet Operations

### Cloning

Cloning creates a copy of a packet at either ingress or egress. BMv2 supports two types of cloning:

1. **Ingress-to-Egress Clone**: Creates a copy of the packet as it was at the beginning of ingress, preserving specified metadata fields.
2. **Egress-to-Egress Clone**: Creates a copy of the packet after egress processing, preserving specified metadata fields.

Both types require configuring a mirror session that specifies the destination (egress port or multicast group).

| Clone Type | When Created | Packet Contents | Instance Type |
|------------|--------------|-----------------|---------------|
| Ingress-to-Egress | After ingress | Original packet at start of ingress | `PKT_INSTANCE_TYPE_INGRESS_CLONE` |
| Egress-to-Egress | After egress | Packet after egress modifications | `PKT_INSTANCE_TYPE_EGRESS_CLONE` |

Sources: [targets/simple_switch/simple_switch.cpp:542-587](), [targets/simple_switch/simple_switch.cpp:690-729](), [docs/simple_switch.md:327-311](), [docs/simple_switch.md:374-411]()

### Resubmit

Resubmit sends a packet back to the beginning of ingress after ingress processing is complete:

1. Restores the packet to its state at the beginning of ingress
2. Preserves specified metadata fields
3. Sets instance_type to `PKT_INSTANCE_TYPE_RESUBMIT`
4. Places the packet in a high-priority queue in the input buffer

```mermaid
graph LR
    subgraph "Resubmit Operation"
        Ingress["Ingress Processing"] --> ResubmitOp["resubmit() called"]
        ResubmitOp --> SaveFields["Save specified metadata fields"]
        SaveFields --> RestorePacket["Restore original packet"]
        RestorePacket --> Enqueue["Enqueue back to input buffer"]
        Enqueue --> NewIngress["New Ingress Processing"]
    end
```

Sources: [targets/simple_switch/simple_switch.cpp:595-618](), [docs/simple_switch.md:320-331]()

### Recirculate

Recirculate sends a packet back to the beginning of ingress after egress processing is complete:

1. Takes the packet as constructed by the deparser (with all modifications)
2. Preserves specified metadata fields 
3. Sets instance_type to `PKT_INSTANCE_TYPE_RECIRC`
4. Places the packet in a high-priority queue in the input buffer

```mermaid
graph LR
    subgraph "Recirculate Operation"
        Egress["Egress Processing"] --> RecircOp["recirculate() called"]
        RecircOp --> Deparse["Deparse packet"]
        Deparse --> SaveFields["Save specified metadata fields"]
        SaveFields --> Enqueue["Enqueue back to input buffer"]
        Enqueue --> NewIngress["New Ingress Processing"]
    end
```

Sources: [targets/simple_switch/simple_switch.cpp:741-766](), [docs/simple_switch.md:417-429]()

### Multicast

Multicast replicates a packet to multiple egress ports:

1. When the `mcast_grp` field is set to a non-zero value, multicast is triggered
2. The PRE looks up the multicast group ID and creates copies according to the configuration
3. Each copy gets its own (egress_port, egress_rid) values
4. Instance_type is set to `PKT_INSTANCE_TYPE_REPLICATION`

```mermaid
graph TD
    subgraph "Multicast Operation"
        Check{"mcast_grp > 0?"} -->|"Yes"| Lookup["Look up mcast_grp in PRE"]
        
        Lookup --> GetPorts["Get list of (egress_port, egress_rid) pairs"]
        GetPorts --> CreateCopies["Create packet copies"]
        CreateCopies --> SetType["Set instance_type = REPLICATION"]
        SetType --> Enqueue["Enqueue to egress buffers"]
    end
```

Sources: [targets/simple_switch/simple_switch.cpp:459-476](), [docs/simple_switch.md:331-343](), [docs/runtime_CLI.md:25-296]()

## Input and Output Buffers

BMv2 uses specialized buffer implementations to handle packets at different stages of processing:

### Input Buffer

The `InputBuffer` class manages packets entering the pipeline:
- Maintains two priority queues: high priority (for resubmit/recirculate) and low priority (for new packets)
- High priority packets are processed before low priority packets
- Implements blocking behavior for normal packets (back pressure) and non-blocking for resubmit/recirculate

```mermaid
classDiagram
    class InputBuffer {
        -queue_hi: deque<Packet>
        -queue_lo: deque<Packet>
        -capacity_hi: size_t
        -capacity_lo: size_t
        +push_front(PacketType type, Packet packet): int
        +pop_back(Packet* pItem): void
    }
    
    class PacketType {
        <<enumeration>>
        NORMAL
        RESUBMIT
        RECIRCULATE
        SENTINEL
    }
```

Sources: [targets/simple_switch/simple_switch.cpp:125-199]()

### Egress Buffers

The `QueueingLogicPriRL` template class handles egress buffering:
- Supports multiple egress ports
- Supports multiple priority queues per port
- Optional rate limiting per queue
- Configurable capacity and rate per queue

```mermaid
graph TD
    subgraph "Egress Buffering"
        Input["Packet from Ingress"]
        PortMap["Map to egress port"]
        PriorityMap["Map to priority queue"]
        
        Input --> PortMap
        PortMap --> PriorityMap
        PriorityMap --> Store["Store in appropriate queue"]
        
        Dequeue["Egress worker thread"]
        Dequeue --> GetNext["Get next packet to process"]
        GetNext --> RateCheck{"Rate limit check"}
        
        RateCheck -->|"Ready"| Process["Process packet"]
        RateCheck -->|"Wait"| Wait["Wait for rate token"]
        Wait --> RateCheck
    end
```

Sources: [include/bm/bm_sim/queueing.h:560-620](), [targets/simple_switch/simple_switch.cpp:192-197]()

### Output Buffer

The `Queue` template handles packets ready for transmission:
- Simple FIFO queue
- Consumed by the transmit thread
- Stores packets after deparser processing until they can be transmitted

Sources: [targets/simple_switch/simple_switch.cpp:385-396]()

## Control Plane Configuration

The BMv2 packet processing pipeline can be configured through runtime interfaces:

### Queue Configuration

Control plane APIs allow configuring:
- Queue depths (buffer sizes)
- Queue rates (for rate limiting)
- Per-port or per-priority-queue configuration

```
set_queue_depth <nb_pkts> [<egress_port> [<priority>]]
set_queue_rate <rate_pps> [<egress_port> [<priority>]]
```

Sources: [targets/simple_switch/sswitch_CLI.py:54-83](), [docs/runtime_CLI.md:495-519]()

### Multicast Configuration

Control plane APIs for configuring multicast:
- Create multicast groups
- Create multicast nodes (egress_port, egress_rid pairs)
- Associate nodes with groups

```
mc_mgrp_create <group_id>
mc_node_create <rid> <port_list>
mc_node_associate <group_id> <node_handle>
```

Sources: [docs/runtime_CLI.md:25-296]()

### Mirror/Clone Session Configuration

Control plane APIs for configuring mirror/clone sessions:
- Add mirror sessions to unicast port
- Add mirror sessions to multicast group
- Delete mirror sessions

```
mirroring_add <mirror_id> <egress_port>
mirroring_add_mc <mirror_id> <mgrp>
mirroring_delete <mirror_id>
```

Sources: [targets/simple_switch/sswitch_CLI.py:86-120](), [docs/runtime_CLI.md:327-412]()

## Packet Processing Example

Let's trace a typical packet flow through the pipeline:

1. **Packet Reception**: Packet arrives at port 1
2. **Input Buffer**: Packet is queued in the low-priority input buffer
3. **Ingress Thread**: 
   - Parser extracts headers
   - Ingress pipeline applies match-action rules
   - Packet is assigned to egress port 2
4. **Egress Buffers**: Packet is queued for egress port 2
5. **Egress Thread**:
   - Egress pipeline applies match-action rules
   - Deparser reconstructs the packet
6. **Output Buffer**: Packet is queued for transmission
7. **Transmit Thread**: Packet is transmitted out of port 2

For special operations like cloning, resubmit, or multicast, additional steps would be inserted in this flow based on the detailed explanations in the previous sections.

Sources: [targets/simple_switch/simple_switch.cpp:480-642](), [targets/simple_switch/simple_switch.cpp:645-770](), [targets/simple_switch/simple_switch.cpp:385-396]()

---

# Page: Build and Development

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.noPI](Dockerfile.noPI)
- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [ci/check-nnpy.py](ci/check-nnpy.py)
- [ci/codecov.sh](ci/codecov.sh)
- [ci/common.sh](ci/common.sh)
- [ci/install-nanomsg.sh](ci/install-nanomsg.sh)
- [ci/install-nnpy.sh](ci/install-nnpy.sh)
- [configure.ac](configure.ac)
- [install_deps.sh](install_deps.sh)
- [install_deps_ubuntu_22.04.sh](install_deps_ubuntu_22.04.sh)
- [services/Makefile.am](services/Makefile.am)
- [targets/simple_switch/Makefile.am](targets/simple_switch/Makefile.am)

</details>



This document provides detailed information on how to build, configure, and develop the BMv2 (Behavioral Model v2) software switch. It covers the build system, configuration options, development workflows, testing procedures, and continuous integration setup. For information about running P4 programs in BMv2, see [Overview](#1).

## Building from Source

### Prerequisites

Before building BMv2, you need to install several dependencies. The exact packages vary by operating system, but the core requirements include:

- C++ build tools (automake, cmake, g++)
- GMP library for arbitrary precision arithmetic
- Boost libraries (system, filesystem, thread, program-options)
- pcap library for packet capture
- Thrift (for the control plane API)
- nanomsg (for the event logger and debugger)

BMv2 provides convenience scripts to install these dependencies:

| Operating System | Script |
|------------------|--------|
| Ubuntu 20.04 | [install_deps.sh]() |
| Ubuntu 22.04 | [install_deps_ubuntu_22.04.sh]() |
| macOS | [tools/macos/bootstrap_mac.sh]() |

Sources: [install_deps.sh](), [install_deps_ubuntu_22.04.sh](), [README.md:74-115]()

### Build Process

The BMv2 build process follows the standard GNU build system workflow:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Run ./autogen.sh"]
    B --> C["Run ./configure [options]"]
    C --> D["Run make"]
    D --> E["Run sudo make install"]
    E --> F["Run sudo ldconfig (Linux only)"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

Basic build commands:

```bash
git clone https://github.com/p4lang/behavioral-model.git
cd behavioral-model
./autogen.sh
./configure
make
sudo make install
sudo ldconfig  # On Linux
```

Sources: [README.md:67-126]()

### Configuration Options

BMv2 has many configuration options that can be passed to the `./configure` script. The most important options are:

| Option | Default | Description |
|--------|---------|-------------|
| `--disable-logging-macros` | Enabled | Disable debug and trace logging macros |
| `--enable-debugger` | Disabled | Enable the remote debugger (requires nanomsg) |
| `--enable-coverage` | Disabled | Enable code coverage tracking |
| `--without-targets` | Enabled | Build without target switches |
| `--with-pdfixed` | Disabled | Build pdfixed for bmv2 |
| `--with-nanomsg` | Enabled | Enable nanomsg support for events |
| `--with-thrift` | Enabled | Build Thrift RPC service |
| `--with-pi` | Disabled | Build PI implementation for bmv2 |
| `--enable-modules` | Auto-detected | Allow loading modules at runtime |
| `--enable-WP4-16-stacks` | Enabled | Implement stacks per P4_16 spec |
| `CXXFLAGS='-O0 -g'` | N/A | Debug build with symbols |

For development and debugging, you might want to use:

```bash
./configure CXXFLAGS='-O0 -g' --enable-debugger
```

Sources: [configure.ac:17-244](), [README.md:128-137]()

## Project Structure

BMv2 is organized into several key components:

```mermaid
flowchart TD
    subgraph "Project Structure"
        src["src/"] --> bm_sim["bm_sim/"]
        src --> bm_runtime["bm_runtime/"]
        src --> BMI["BMI/"]
        src --> bf_lpm_trie["bf_lpm_trie/"]
        src --> bm_apps["bm_apps/"]
        
        targets["targets/"] --> simple_switch["simple_switch/"]
        targets --> simple_switch_grpc["simple_switch_grpc/"]
        targets --> psa_switch["psa_switch/"]
        targets --> pna_nic["pna_nic/"]
        targets --> simple_router["simple_router/"]
        targets --> l2_switch["l2_switch/"]
        
        thrift_src["thrift_src/"]
        PI["PI/"]
        services["services/"]
        third_party["third_party/"]
        tools["tools/"]
        include["include/"]
        tests["tests/"]
    end
    
    style src fill:#f9f9f9
    style targets fill:#f9f9f9
    style bm_sim fill:#f9f9f9
    style simple_switch fill:#f9f9f9
```

Key directories:
- `src/bm_sim/`: Core switch behavioral model
- `src/bm_runtime/`: Runtime interfaces
- `targets/`: Switch implementations (simple_switch, psa_switch, etc.)
- `PI/`: Protocol Independent interface
- `thrift_src/`: Thrift service definitions
- `include/`: Header files
- `tests/`: Test suite

Sources: [Makefile.am:3-23](), [configure.ac:304-341]()

## Testing

### Running Tests

BMv2 includes a comprehensive test suite that can be run with:

```bash
make check
```

Note that some tests may require root permissions or the use of `sudo` to handle nanomsg sockets:

```bash
sudo make check
```

Sources: [README.md:139-146]()

### Testing Infrastructure

```mermaid
flowchart LR
    subgraph "Testing Framework"
        unit["Unit Tests"] --> check["make check"]
        stress["Stress Tests"] --> check
        cli_tests["CLI Tests"] --> check
        undeter["Undeterministic Tests"] --> check
    end
    
    subgraph "Test Types"
        check --> gtest["Google Test Framework"]
        gtest --> test_files["test_{component}.cpp Files"]
        
        check --> CLI_tests["simple_switch/tests/CLI_tests/"]
        CLI_tests --> run_tests["run_one_test.py"]
        
        check --> mininet["Mininet Tests"]
    end
    
    style unit fill:#f9f9f9
    style check fill:#f9f9f9
    style gtest fill:#f9f9f9
```

The test suite includes:
- Unit tests using Google Test
- CLI tests for testing the command-line interface
- Stress tests (optional, enabled with `--with-stress-tests`)
- Undeterministic tests (can be skipped with `--disable-undeterministic-tests`)

Sources: [configure.ac:34-39](), [configure.ac:91-95](), [README.md:139-146]()

## Docker-based Development

BMv2 provides Docker configurations for development and testing.

### Available Docker Images

| Image | Description |
|-------|-------------|
| `p4lang/behavioral-model:latest` | Latest BMv2 with PI support |
| `p4lang/behavioral-model:stable` | Stable BMv2 with PI support |
| `p4lang/behavioral-model:no-pi` | BMv2 without PI dependencies |

Sources: [.github/workflows/build.yml:1-77](), [Dockerfile:1-58](), [Dockerfile.noPI:1-50]()

### Building Docker Images

To build a Docker image for development:

```bash
docker build -t bmv2-dev --build-arg IMAGE_TYPE=test .
```

To build without PI dependencies:

```bash
docker build -t bmv2-no-pi -f Dockerfile.noPI .
```

Sources: [Dockerfile:5-9](), [Dockerfile.noPI:6-10]()

## Continuous Integration

BMv2 uses GitHub Actions for continuous integration to ensure code quality.

```mermaid
flowchart TD
    subgraph "CI/CD Workflows"
        PR["Pull Request"] --> tests["Test Workflow"]
        push["Push to main"] --> tests
        push --> build["Build & Push Images"]
        push --> docs["Generate Doxygen"]
        
        tests --> matrix["Test Matrix"]
        matrix --> gcc["GCC Build & Test"]
        matrix --> clang8["Clang 8 Build & Test"]
        matrix --> clang10["Clang 10 Build & Test"]
        
        tests --> no_pi["Build & Test without PI"]
        tests --> ubuntu22["Ubuntu 22.04 Test"]
        
        build --> latest["p4lang/behavioral-model:latest"]
        build --> no_pi_img["p4lang/behavioral-model:no-pi"]
        
        docs --> doxygen["Generate Documentation"]
        doxygen --> s3["Upload to S3/bmv2.org"]
    end
    
    style PR fill:#f9f9f9
    style push fill:#f9f9f9
    style tests fill:#f9f9f9
    style matrix fill:#f9f9f9
    style build fill:#f9f9f9
```

The CI workflows:
1. **Test**: Runs on pull requests and pushes to main
   - Tests with multiple compilers (GCC, Clang 8, Clang 10)
   - Tests without PI dependencies
   - Tests on Ubuntu 22.04

2. **Build**: Runs on pushes to main
   - Builds and pushes Docker images
   - Tagged as `latest` for main branch
   - Tagged as `stable` for stable branch

3. **Doxygen**: Generates API documentation
   - Runs on pushes to main
   - Uploads to bmv2.org

Sources: [.github/workflows/test.yml:1-84](), [.github/workflows/build.yml:1-77](), [.github/workflows/doxygen.yml:1-28]()

## Development Guidelines

### Code Organization

The BMv2 codebase is structured around the core behavioral model implementation and various target switches:

```mermaid
classDiagram
    class Switch {
        +init_objects()
        +receive(port, packet)
        +start_and_return()
    }
    
    class SimpleSwitch {
        -ingress_pipeline
        -egress_pipeline
        +process_packet()
    }
    
    class PSASwitch {
        -parser
        -pipeline
        -deparser
    }
    
    class P4Objects {
        +init_objects()
        +init_from_json()
    }
    
    class MatchActionUnit {
        +apply_action()
        +lookup()
    }
    
    Switch <|-- SimpleSwitch
    Switch <|-- PSASwitch
    SimpleSwitch --> P4Objects
    PSASwitch --> P4Objects
    SimpleSwitch --> MatchActionUnit
    
    note for Switch "Base class for all target switches"
    note for P4Objects "Manages P4 program representation"
```

Sources: [configure.ac:304-341](), [Makefile.am:3-23]()

### Build System

BMv2 uses the GNU build system (Autoconf, Automake) to manage the build process:

```mermaid
flowchart LR
    subgraph "Build System"
        src_files["Source Files (.cpp, .h)"] --> makefile_am["Makefile.am"]
        makefile_am --> configure_ac["configure.ac"]
        configure_ac --> autogen["autogen.sh"]
        autogen --> configure["configure"]
        configure --> makefile["Makefile"]
        makefile --> make["make"]
    end
    
    style src_files fill:#f9f9f9
    style makefile_am fill:#f9f9f9
    style configure_ac fill:#f9f9f9
    style makefile fill:#f9f9f9
```

Key build system files:
- `configure.ac`: Autoconf configuration
- `Makefile.am`: Automake templates
- `autogen.sh`: Script to generate configure script
- `third_party/`: External dependencies bundled with the source

Sources: [configure.ac:1-363](), [Makefile.am:1-66]()

## Troubleshooting

### Common Build Issues

| Issue | Solution |
|-------|----------|
| Missing dependencies | Run the appropriate `install_deps*.sh` script |
| Nanomsg errors in tests | Run tests with `sudo make check` |
| Thrift compiler errors | Ensure thrift 0.11.0 or later is installed |
| Missing shared libraries | Run `sudo ldconfig` after installation |
| Compiler warnings as errors | Configure without `--enable-Werror` |

Sources: [README.md:139-146](), [README.md:85-92]()

### Checking Installation

To verify that BMv2 is correctly installed, you can check for the presence of the main executables:

```bash
which simple_switch
which simple_switch_grpc  # If built with gRPC support
```

The location of installed binaries is typically `/usr/local/bin` unless a different prefix was specified during configuration.

Sources: [README.md:122-126]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.noPI](Dockerfile.noPI)
- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [configure.ac](configure.ac)
- [install_deps.sh](install_deps.sh)
- [services/Makefile.am](services/Makefile.am)
- [targets/simple_switch/Makefile.am](targets/simple_switch/Makefile.am)

</details>



This document details the build system and configuration options for the BMv2 (Behavioral Model version 2) project. It covers the build dependencies, configuration process, available options, and different ways to build the project. For information about testing the built project, see [Testing](#7.2).

## Overview of the Build System

BMv2 uses the GNU Autotools build system (autoconf, automake, libtool). The configuration process begins with `./autogen.sh`, followed by `./configure` with various options, and concludes with `make` and `make install`.

```mermaid
flowchart TB
    subgraph "Build Process"
        A["./autogen.sh"] --> B["./configure [options]"]
        B --> C["make"]
        C --> D["make install"]
    end

    subgraph "Main Configuration Files"
        E["configure.ac"] --> A
        F["Makefile.am"] --> A
        G["*/Makefile.am"] --> A
    end

    subgraph "Build Output"
        C --> H["Libraries (.so files)"]
        C --> I["Executables"]
        C --> J["Headers"]
    end
```

Sources: [configure.ac](), [Makefile.am](), [README.md:117-126]()

## Dependencies

BMv2 requires several libraries and tools to build. The main dependencies include:

| Category | Dependencies |
|----------|--------------|
| Build Tools | automake, cmake, g++, libtool, flex, bison, pkg-config |
| Libraries | libgmp-dev, libpcap-dev, libboost-dev, libboost-test-dev, libboost-program-options-dev, libboost-system-dev, libboost-filesystem-dev, libboost-thread-dev, libevent-dev, libssl-dev, libffi-dev |
| Python | python3-dev, python3-pip |
| Optional | thrift (≥ 0.11.0), nanomsg (≥ 1.0.0), protobuf (≥ 3.0.0), grpc++ (≥ 1.3.0) |

For Ubuntu 20.04 and later, you can install the dependencies using the provided script:

```
./install_deps.sh
```

Sources: [install_deps.sh:4-25](), [README.md:76-116](), [configure.ac:187-257]()

## Build Process Diagram

The following diagram shows the build and configuration flow for BMv2:

```mermaid
flowchart TB
    A["Start"] --> B["Install Dependencies"]
    B --> C["Run ./autogen.sh"]
    C --> D["Run ./configure with options"]
    D --> E["Run make"]
    E --> F["Run make install"]
    
    subgraph "Configuration Options"
        G["--with-targets"] 
        H["--with-thrift"]
        I["--with-nanomsg"]
        J["--with-pi"]
        K["--with-pdfixed"]
        L["--with-stress-tests"]
        M["--enable-debugger"]
        N["--enable-coverage"]
        O["--disable-logging-macros"]
        P["--enable-modules"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
    D --> N
    D --> O
    D --> P
```

Sources: [configure.ac:17-243](), [README.md:117-138]()

## Directory Structure and Build Components

BMv2 consists of several components that can be built depending on the configuration options:

```mermaid
flowchart TD
    subgraph "BMv2 Components"
        A["thrift_src"] -.-> |"--with-thrift"| B["Thrift Support"]
        C["third_party"] --> D["External Dependencies"]
        E["src"] --> F["Core Libraries"]
        G["include"] --> H["Header Files"]
        I["tests"] -.-> |"--with-thrift"| J["Test Suite"]
        K["PI"] -.-> |"--with-pi"| L["P4Runtime Support"]
        M["targets"] -.-> |"--with-targets"| N["Target Implementations"]
        O["tools"] --> P["Utility Tools"]
        Q["pdfixed"] -.-> |"--with-pdfixed"| R["PDFixed Support"]
    end
```

Sources: [Makefile.am:1-22](), [configure.ac:28-32](), [configure.ac:41-46](), [configure.ac:97-101](), [configure.ac:103-108]()

## Configuration Options

BMv2 provides numerous configuration options through the `configure` script:

### Core Options

| Option | Description | Default |
|--------|-------------|---------|
| `--without-targets` | Do not build targets (simple_switch, etc.) | Targets are built |
| `--with-thrift` | Build with Thrift RPC service | Yes |
| `--with-nanomsg` | Support generating Nanomsg events | Yes |
| `--with-pdfixed` | Build pdfixed for bmv2 | No |
| `--with-pi` | Build PI implementation for bmv2 | No |
| `--with-stress-tests` | Include stress tests | No |

### Feature Options

| Option | Description | Default |
|--------|-------------|---------|
| `--enable-debugger` | Enable bmv2 remote debugger (requires nanomsg) | No |
| `--disable-logging-macros` | Disable compile-time debug and trace logging macros | Enabled |
| `--disable-elogger` | Disable nanomsg event logger | Enabled |
| `--enable-coverage` | Enable code coverage tracking | No |
| `--enable-modules` | Allow loading third-party modules at runtime | No (if dlopen available) |
| `--enable-Werror` | Make all compiler warnings fatal | No |

Sources: [configure.ac:17-243](), [README.md:128-137]()

## Common Build Configurations

Below are examples of common build configurations:

### Standard Build

```
./configure
make
sudo make install
```

### Debug Build

```
./configure 'CXXFLAGS=-O0 -g'
make
```

### Performance Build (Disable Logging)

```
./configure --disable-logging-macros
make
```

### Full-Featured Build

```
./configure --with-pdfixed --with-pi --with-stress-tests --enable-debugger
make
```

Sources: [README.md:117-137](), [configure.ac:353-363]()

## Build with Docker

BMv2 can also be built using Docker, which provides a consistent build environment:

```mermaid
flowchart LR
    A["Dockerfile"] --> |"BUILD_TYPE=build"| B["Production Image"]
    A --> |"BUILD_TYPE=test"| C["Test Image"]
    D["Dockerfile.noPI"] --> |"No P4Runtime"| E["Minimal Image"]
```

There are two Dockerfile options:
1. `Dockerfile` - Builds BMv2 with PI/P4Runtime support
2. `Dockerfile.noPI` - Builds a minimal version without PI/P4Runtime dependencies

Key Docker build parameters:
- `IMAGE_TYPE=build` (default): Optimized for image size, removing source code and build dependencies
- `IMAGE_TYPE=test`: Includes source code and build dependencies for testing
- `GCOV` (optional): Enable code coverage support

Sources: [Dockerfile:5-57](), [Dockerfile.noPI:1-49]()

## Build Outputs and Target Implementation

When built with all options enabled, BMv2 produces several executable targets and libraries:

```mermaid
flowchart TD
    subgraph "Build Outputs"
        A["simple_switch"] --> |"V1Model Target"| B["Standard P4 Target"]
        C["simple_switch_grpc"] --> |"With gRPC Support"| D["P4Runtime-enabled Target"]
        E["psa_switch"] --> |"PSA Architecture"| F["Portable Switch Architecture Target"]
        G["pna_nic"] --> |"PNA Architecture"| H["Programmable Network Architecture Target"]
        I["simple_router"] --> J["Basic Router Example"]
        K["l2_switch"] --> L["Layer 2 Switch Example"]
    end

    subgraph "Runtime Libraries"
        M["libbmsim.so"] --> N["Core Simulation Library"]
        O["libbmpi.so"] --> |"--with-pi"| P["P4Runtime Interface"]
        Q["libbmruntime.so"] --> R["Runtime API"]
        S["libsimpleswitch.so"] --> T["SimpleSwitch Library"]
    end
```

Sources: [targets/simple_switch/Makefile.am:92-104](), [Makefile.am:21-22](), [configure.ac:339-340]()

## Configuration File Relationships

The following diagram shows the key configuration files and their relationships:

```mermaid
flowchart LR
    A["configure.ac"] --> |"Generates"| B["configure"]
    C["Makefile.am"] --> |"Generates"| D["Makefile.in"]
    E["*/Makefile.am"] --> |"Generates"| F["*/Makefile.in"]
    B --> |"Processes"| D
    B --> |"Processes"| F
    D --> |"Generates"| G["Makefile"]
    F --> |"Generates"| H["*/Makefile"]
    I["config.h.in"] --> |"Processed by configure"| J["config.h"]
```

Sources: [configure.ac:305-337](), [configure.ac:350]()

## Feature Configuration Summary

After running `./configure`, a summary of enabled features is displayed:

```
Features recap ......................
Coverage enabled .............. : no
Logging macros enabled ........ : yes
With Nanomsg .................. : yes
Event logger enabled .......... : yes
Debugger enabled .............. : no
With Thrift ................... : yes
With pdfixed .................. : no
With PI ....................... : no
```

This summary helps verify that the desired features have been properly configured.

Sources: [configure.ac:354-363]()

## Conditional Build Components

The build system uses conditional compilation to include or exclude certain components based on the configuration options. The following table shows the main conditional build components:

| Conditional | Variable | Description |
|-------------|----------|-------------|
| `COND_TARGETS` | `MAYBE_TARGETS` | Build target implementations |
| `COND_THRIFT` | `MAYBE_THRIFT` | Build Thrift RPC service |
| `COND_PI` | `MAYBE_PI` | Build PI implementation |
| `COND_PDFIXED` | `MAYBE_PDFIXED` | Build PDFixed support |
| `COND_NANOMSG` | `MAYBE_TESTS` | Build tests (requires Thrift) |
| `ENABLE_MODULES` | modules_enabled | Allow dynamic loading of modules |

Sources: [Makefile.am:3-22](), [configure.ac:32](), [configure.ac:46](), [configure.ac:52](), [configure.ac:101](), [configure.ac:108](), [configure.ac:243]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [targets/simple_switch_grpc/.gitignore](targets/simple_switch_grpc/.gitignore)
- [targets/simple_switch_grpc/Makefile.am](targets/simple_switch_grpc/Makefile.am)
- [targets/simple_switch_grpc/tests/Makefile.am](targets/simple_switch_grpc/tests/Makefile.am)
- [targets/simple_switch_grpc/tests/example.run.in](targets/simple_switch_grpc/tests/example.run.in)
- [targets/simple_switch_grpc/tests/main.cpp](targets/simple_switch_grpc/tests/main.cpp)
- [tests/test_actions.cpp](tests/test_actions.cpp)
- [tests/test_tables.cpp](tests/test_tables.cpp)

</details>



This document describes the testing infrastructure for the behavioral-model (bmv2) project. It covers the testing framework, test organization, and how to run tests. For information about the CI/CD pipeline that executes these tests, see [CI/CD Pipeline](#7.3).

## Testing Framework Overview

The bmv2 project uses Google Test (gtest) as its primary testing framework. Tests are organized into different categories based on the components they test, such as tables, actions, and target-specific functionality.

### Types of Tests

```mermaid
flowchart TB
    subgraph "Testing Framework"
        UnitTests["Unit Tests (Google Test)"]
        FunctionalTests["Functional Tests"]
        IntegrationTests["Integration Tests"]
    end
    
    subgraph "Core Component Tests"
        TableTests["Table Tests\n(MUExact, MULPM, etc.)"]
        ActionTests["Action Tests\n(ActionPrimitives)"]
        CalculationTests["Calculation Tests"]
        ParserTests["Parser Tests"]
    end
    
    subgraph "Target-Specific Tests"
        SimpleSwitchTests["SimpleSwitch Tests"]
        GrpcTests["SimpleSwitch gRPC Tests"]
        PSATests["PSA Switch Tests"]
    end
    
    UnitTests --> TableTests
    UnitTests --> ActionTests
    UnitTests --> CalculationTests
    UnitTests --> ParserTests
    
    FunctionalTests --> SimpleSwitchTests
    IntegrationTests --> GrpcTests
    IntegrationTests --> PSATests
```

Sources: [tests/test_tables.cpp](), [tests/test_actions.cpp](), [targets/simple_switch_grpc/tests/Makefile.am]()

## Unit Testing Structure

The unit tests in bmv2 are organized around test fixtures that provide the necessary setup for testing specific components. These fixtures extend the Google Test framework's `::testing::Test` class and implement `SetUp()` and `TearDown()` methods.

```mermaid
classDiagram
    class testing::Test {
        +SetUp()
        +TearDown()
    }
    
    class TableSizeTwo~MUType~ {
        +PHVFactory phv_factory
        +MatchKeyBuilder key_builder
        +MatchTable* table
        +ActionFn action_fn
        +SetUp()
        +make_match_key()
        +add_entry()
        +lookup()
    }
    
    class ActionsTest {
        +PHVFactory phv_factory
        +PHV* phv
        +ActionFn testActionFn
        +ActionFnEntry testActionFnEntry
        +SetUp()
        +TearDown()
    }
    
    class SimpleSwitchGrpcBaseTest {
        +p4::P4Runtime::Stub* p4runtime_stub
        +SetUpTestCase()
        +TearDownTestCase()
        +SetUp()
        +TearDown()
    }
    
    testing::Test <|-- TableSizeTwo
    testing::Test <|-- ActionsTest
    testing::Test <|-- SimpleSwitchGrpcBaseTest
```

Sources: [tests/test_tables.cpp:84-180](), [tests/test_actions.cpp:191-248](), [targets/simple_switch_grpc/tests/main.cpp:38-66]()

## Table Testing

Table tests verify the functionality of match-action tables, which are core components of P4 programs. These tests use a parameterized test fixture to test different types of match tables (exact, LPM, ternary, range).

### Table Test Organization

```mermaid
flowchart TB
    subgraph "Table Test Components"
        TableFixture["TableSizeTwo~MUType~"]
        MatchTable["MatchTable"]
        
        subgraph "Match Unit Types"
            MUExact["MatchUnitExact"]
            MULPM["MatchUnitLPM"]
            MUTernary["MatchUnitTernary"]
            MURange["MatchUnitRange"]
        end
        
        TestCases["Test Cases"]
    end
    
    TableFixture --> MatchTable
    MUExact --> MatchTable
    MULPM --> MatchTable
    MUTernary --> MatchTable
    MURange --> MatchTable
    
    TableFixture --> TestCases
    
    TestCases --> AddEntry["AddEntry Test"]
    TestCases --> DeleteEntry["DeleteEntry Test"]
    TestCases --> LookupEntry["LookupEntry Test"]
    TestCases --> ModifyEntry["ModifyEntry Test"]
    TestCases --> Counters["Counters Test"]
    TestCases --> Meters["Meters Test"]
```

Sources: [tests/test_tables.cpp:283-284](), [tests/test_tables.cpp:286-755]()

Key table tests include:

- **Add Entry**: Tests adding entries to tables, including error cases like duplicate entries and table-full scenarios
- **Delete Entry**: Tests removing entries and handling invalid handles
- **Lookup Entry**: Tests looking up entries and verifying correct matches/misses
- **Modify Entry**: Tests updating existing entries
- **Counters**: Tests the counter functionality associated with tables
- **Meters**: Tests the meter functionality associated with tables

Each test is run for all match unit types using the Google Test typed test framework.

## Action Testing

Action tests verify the execution of actions and primitives in the P4 program. The `ActionsTest` fixture provides the setup for testing different action operations.

### Action Primitive Tests

```mermaid
flowchart TB
    subgraph "Action Test Components"
        ActionFixture["ActionsTest"]
        ActionFn["ActionFn"]
        ActionPrimitives["Action Primitives"]
    end
    
    ActionFixture --> ActionFn
    ActionFn --> ActionPrimitives
    
    ActionPrimitives --> SetField["SetField Primitive"]
    ActionPrimitives --> Set["Set Primitive"]
    ActionPrimitives --> Add["Add Primitive"]
    ActionPrimitives --> CopyHeader["CopyHeader Primitive"]
    ActionPrimitives --> ModifyFieldWithHash["ModifyFieldWithHashBasedOffset"]
    
    subgraph "Test Cases"
        TC1["SetFromConst"]
        TC2["SetFromField"]
        TC3["SetFromRegisterRef"]
        TC4["CopyHeader Test"]
        TC5["Concurrent Execution"]
    end
    
    ActionFixture --> TC1
    ActionFixture --> TC2
    ActionFixture --> TC3
    ActionFixture --> TC4
    ActionFixture --> TC5
```

Sources: [tests/test_actions.cpp:37-142](), [tests/test_actions.cpp:250-796]()

Action tests include:

- **SetField**: Tests setting field values from different sources (constants, other fields, registers)
- **Header Operations**: Tests operations on headers like copy, remove, and validation
- **Hash-based Operations**: Tests primitives that use hash calculations
- **Meters and Counters**: Tests primitives that interact with meter and counter objects
- **Concurrency**: Tests concurrent execution of action primitives to ensure thread safety

## SimpleSwitch gRPC Target Testing

The SimpleSwitch gRPC target has a specialized testing infrastructure that combines unit tests and integration tests.

### gRPC Test Structure

```mermaid
flowchart TB
    subgraph "SimpleSwitch gRPC Test Infrastructure"
        TestEnv["SimpleSwitchGrpcEnv"]
        BaseTest["SimpleSwitchGrpcBaseTest"]
        SwitchRunner["SimpleSwitchGrpcRunner"]
        
        subgraph "Test Categories"
            BasicTests["Basic Tests"]
            PacketIOTests["Packet I/O Tests"]
            CounterTests["Counter Tests"]
            MeterTests["Meter Tests"]
            ActionProfileTests["Action Profile Tests"]
            DigestTests["Digest Tests"]
        end
    end
    
    TestEnv --> SwitchRunner
    BaseTest --> TestEnv
    
    BaseTest --> BasicTests
    BaseTest --> PacketIOTests
    BaseTest --> CounterTests
    BaseTest --> MeterTests
    BaseTest --> ActionProfileTests
    BaseTest --> DigestTests
```

Sources: [targets/simple_switch_grpc/tests/main.cpp:38-66](), [targets/simple_switch_grpc/tests/Makefile.am:38-47]()

The SimpleSwitch gRPC tests use a shared switch instance across all tests to avoid port conflicts and resource contention. This approach is implemented using a Google Test environment that sets up the switch before any tests run and tears it down after all tests complete.

## Running Tests

Tests can be run individually or as part of the build process. The project uses the autotools build system, which integrates test execution through the `make check` command.

### Building and Running Unit Tests

To build and run the unit tests:

1. Build the project with tests enabled
2. Run the tests using `make check`

```bash
# From the project root
./configure
make
make check
```

### Running SimpleSwitch gRPC Tests

SimpleSwitch gRPC tests have their own build and execution process:

```bash
# From the project root
cd targets/simple_switch_grpc
./configure
make
make check
```

This will run all the gRPC target tests, including both the C++ tests (via Google Test) and the example tests (via scripts).

Sources: [targets/simple_switch_grpc/tests/Makefile.am:30-32](), [targets/simple_switch_grpc/tests/example.run.in]()

## Test Table Types and Match Units

BMv2 includes specialized test fixtures for different match unit types used in P4 tables.

| Match Unit Type | Description | Test Files |
|----------------|-------------|------------|
| `MUExact` | Tests exact match tables | test_tables.cpp |
| `MULPM` | Tests longest-prefix match tables | test_tables.cpp |
| `MUTernary` | Tests ternary match tables | test_tables.cpp |
| `MURange` | Tests range match tables | test_tables.cpp |
| `TableIndirect` | Tests indirect match tables | test_tables.cpp |

Sources: [tests/test_tables.cpp:46-50](), [tests/test_tables.cpp:279-282](), [tests/test_tables.cpp:1018-1104]()

## Test Fixtures and Utilities

The testing infrastructure provides several fixtures and utilities to simplify test writing and execution.

### Core Test Fixtures

```mermaid
classDiagram
    class PHVFactory {
        +push_back_header()
        +push_back_header_stack()
        +push_back_header_union()
    }
    
    class HeaderType {
        +push_back_field()
    }
    
    class ActionFn {
        +push_back_primitive()
        +parameter_push_back_field()
        +parameter_push_back_const()
    }
    
    class MatchKeyBuilder {
        +push_back_field()
        +push_back_valid_header()
    }
    
    class TableSizeTwo~MUType~ {
        +PHVFactory phv_factory
        +MatchKeyBuilder key_builder
        +MatchTable* table
        +ActionFn action_fn
    }
    
    class ActionsTest {
        +PHVFactory phv_factory
        +PHV* phv
        +ActionFn testActionFn
        +ActionFnEntry testActionFnEntry
    }
    
    PHVFactory <-- TableSizeTwo
    PHVFactory <-- ActionsTest
    HeaderType <-- TableSizeTwo
    HeaderType <-- ActionsTest
    ActionFn <-- TableSizeTwo
    ActionFn <-- ActionsTest
    MatchKeyBuilder <-- TableSizeTwo
```

Sources: [tests/test_tables.cpp:84-180](), [tests/test_actions.cpp:191-248]()

The test fixtures provide the necessary infrastructure to test different components of the BMv2 switch:

- **PHVFactory**: Creates Packet Header Vector (PHV) instances for testing
- **HeaderType**: Defines header types used in tests
- **ActionFn**: Represents action functions that can be executed on packets
- **MatchKeyBuilder**: Builds match keys for table lookups
- **TableSizeTwo**: A fixture for testing table operations with a table of size 2
- **ActionsTest**: A fixture for testing action primitives

## Test Coverage

The testing framework aims to provide comprehensive coverage of BMv2 functionality, including:

1. **Core Data Structures**: Tests for match-action tables, headers, and packet processing
2. **Action Primitives**: Tests for all action primitives supported by BMv2
3. **Control Flow**: Tests for conditional execution and packet flow through the pipeline
4. **External Interfaces**: Tests for gRPC and Thrift interfaces
5. **Concurrency**: Tests ensuring thread safety of various components

By thoroughly testing these aspects, the BMv2 project ensures correct behavior and helps prevent regressions when changes are made.

Sources: [tests/test_tables.cpp](), [tests/test_actions.cpp]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.noPI](Dockerfile.noPI)
- [ci/check-nnpy.py](ci/check-nnpy.py)
- [ci/codecov.sh](ci/codecov.sh)
- [ci/common.sh](ci/common.sh)
- [ci/install-nanomsg.sh](ci/install-nanomsg.sh)
- [ci/install-nnpy.sh](ci/install-nnpy.sh)
- [install_deps_ubuntu_22.04.sh](install_deps_ubuntu_22.04.sh)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the behavioral-model (bmv2) project. The pipeline automates building, testing, and documentation generation to ensure code quality and provide reliable artifacts for users.

For information about how to build and configure the project manually, see [Build Configuration](#7.1). For information about the testing framework and how to run tests manually, see [Testing](#7.2).

## Pipeline Overview

The CI/CD pipeline for bmv2 is implemented using GitHub Actions and consists of three main workflows:

1. **Build Workflow**: Builds and publishes Docker images 
2. **Test Workflow**: Verifies code correctness through automated tests
3. **Documentation Workflow**: Generates and publishes API documentation

```mermaid
flowchart TD
    subgraph "Triggers"
        push["Push to main/stable"]
        pr["Pull Request"]
        schedule["Schedule (Every 4h)"]
    end

    subgraph "CI/CD Workflows"
        build["Build Workflow"]
        test["Test Workflow"]
        docs["Documentation Workflow"]
    end

    subgraph "Outputs"
        docker["Docker Images on DockerHub"]
        testresults["Test Results"]
        coverage["Code Coverage"]
        api["API Documentation on bmv2.org"]
    end

    push --> build
    push --> test
    push --> docs
    pr --> test
    schedule --> build

    build --> docker
    test --> testresults
    test --> coverage
    docs --> api
```

Sources: [.github/workflows/build.yml](), [.github/workflows/test.yml](), [.github/workflows/doxygen.yml]()

## Build Workflow

The build workflow constructs and publishes Docker images to DockerHub to provide ready-to-use environments for using and developing bmv2.

### Workflow Triggers

- Push to `main` branch: Builds and pushes the `latest` and `no-pi` tags
- Push to `stable` branch: Builds and pushes the `stable` tag
- Scheduled runs (every 4 hours): Updates the `latest` tag

### Jobs and Process

```mermaid
flowchart TD
    trigger["Workflow Triggered"]
    checkout["Checkout Repository"]
    dockersetup["Setup Docker Buildx"]
    login["Login to DockerHub"]
    
    subgraph "Build Job"
        tag["Determine Docker Tag:
        - main branch → latest
        - stable branch → stable"]
        build["Build and Push Image"]
    end
    
    subgraph "Build-No-PI Job"
        build_nopi["Build and Push 
        no-pi Image"]
    end
    
    trigger --> checkout
    checkout --> dockersetup
    dockersetup --> login
    
    login --> tag
    tag --> build
    
    login --> build_nopi
```

The workflow builds two types of Docker images:

1. **Standard Image** (`p4lang/behavioral-model:latest` or `p4lang/behavioral-model:stable`)
   - Built from `Dockerfile`
   - Includes PI (Protocol Independent) and P4Runtime support
   - Based on the `p4lang/pi` image

2. **No-PI Image** (`p4lang/behavioral-model:no-pi`)
   - Built from `Dockerfile.noPI`
   - Doesn't depend on PI or P4Runtime
   - Only includes simple_switch
   - Based on the `p4lang/third-party` image

Sources: [.github/workflows/build.yml:1-77](), [Dockerfile](), [Dockerfile.noPI]()

## Test Workflow

The test workflow ensures code quality by running tests in various environments and configurations.

### Workflow Triggers

- Pull requests to the `main` branch
- Pushes to the `main` branch

### Jobs and Process

```mermaid
flowchart TD
    trigger["Workflow Triggered"]
    check["Check if non-doc files changed"]
    
    subgraph "Test Jobs"
        test_gcc["Test with GCC"]
        test_clang8["Test with Clang-8"]
        test_clang10["Test with Clang-10"]
        test_nopi["Test without PI support"]
        test_ubuntu22["Test on Ubuntu 22.04"]
    end
    
    report["Generate & Upload Coverage Report"]
    style["Check Code Style"]
    
    trigger --> check
    check --> test_gcc
    check --> test_clang8
    check --> test_clang10
    check --> test_nopi
    check --> test_ubuntu22
    
    test_gcc --> report
    test_gcc --> style
```

The test workflow contains the following important features:

1. **Change Detection**: Skips tests when only documentation files change
2. **Compiler Matrix**: Tests with multiple compilers (GCC, Clang-8, Clang-10)
3. **Configuration Testing**: Tests both with and without PI support
4. **Platform Testing**: Tests on Ubuntu 22.04
5. **Coverage Reporting**: Generates and uploads code coverage reports to Codecov
6. **Style Checking**: Verifies code style compliance

Sources: [.github/workflows/test.yml:1-85](), [ci/codecov.sh]()

## Documentation Workflow

The documentation workflow automatically generates and publishes API documentation.

### Workflow Triggers

- Push to the `main` branch

### Process

```mermaid
sequenceDiagram
    participant GitHub as "GitHub Workflow"
    participant Docker as "Doxygen Docker Container"
    participant S3 as "AWS S3 (bmv2.org)"
    
    GitHub->>GitHub: Trigger on push to main
    GitHub->>GitHub: Checkout repository
    GitHub->>Docker: Run Doxygen in Docker container
    Docker->>GitHub: Generate documentation HTML
    GitHub->>S3: Upload HTML to S3 bucket (bmv2.org)
```

This workflow:
1. Uses a Doxygen Docker container to generate API documentation
2. Uploads the generated HTML to an AWS S3 bucket that hosts the bmv2.org website
3. Makes the documentation publicly accessible through the bmv2.org domain

Sources: [.github/workflows/doxygen.yml:1-28]()

## Docker Images

### Standard Image Components

The standard Docker image (`p4lang/behavioral-model`) is built with:

```mermaid
graph LR
    parent["p4lang/pi image"]
    bmv2["BMv2 repository"]
    
    subgraph "Build Dependencies"
        compiler["Compiler tools"]
        boost["Boost libraries"]
        gmp["GMP library"]
        pcap["PCAP library"]
        other["Other dependencies"]
    end
    
    subgraph "Runtime Components"
        switch["simple_switch"]
        switchgrpc["simple_switch_grpc"]
        runtime["Runtime libraries"]
        tools["CLI tools"]
    end
    
    parent --> bmv2
    bmv2 --> compiler
    bmv2 --> boost
    bmv2 --> gmp
    bmv2 --> pcap
    bmv2 --> other
    
    compiler --> switch
    boost --> runtime
    gmp --> runtime
    pcap --> runtime
    
    switch --> switchgrpc
    runtime --> tools
```

The standard image includes:
1. Complete bmv2 implementation with all targets
2. P4Runtime/PI integration
3. Support for Thrift and gRPC interfaces

### No-PI Image Components

The `no-pi` variant is a lighter image without PI dependencies:

| Feature | Standard Image | No-PI Image |
|---------|----------------|-------------|
| Base Image | p4lang/pi | p4lang/third-party |
| P4Runtime Support | Yes | No |
| PI Integration | Yes | No |
| simple_switch | Yes | Yes |
| simple_switch_grpc | Yes | No |
| PDFixed Support | Yes | No |
| Image Size | Larger | Smaller |

Both images have a build-time argument `IMAGE_TYPE` that can be set to:
- `build`: Optimized for image size (removes source and build dependencies)
- `test`: Keeps source code and build dependencies for testing

Sources: [Dockerfile:1-58](), [Dockerfile.noPI:1-50]()

## CI Helper Scripts

The repository includes several CI helper scripts that support the CI/CD pipeline:

| Script | Purpose |
|--------|---------|
| `ci/codecov.sh` | Generates code coverage reports using lcov and uploads to Codecov |
| `ci/common.sh` | Provides utility functions for CI scripts |
| `ci/install-nanomsg.sh` | Installs the nanomsg library |
| `ci/install-nnpy.sh` | Installs the nnpy Python package |
| `ci/check-nnpy.py` | Verifies the nnpy installation |
| `install_deps_ubuntu_22.04.sh` | Installs dependencies on Ubuntu 22.04 |

These scripts help with:
1. Installing and verifying dependencies
2. Generating test reports
3. Managing build environment setup

Sources: [ci/codecov.sh](), [ci/common.sh](), [ci/install-nanomsg.sh](), [ci/install-nnpy.sh](), [ci/check-nnpy.py](), [install_deps_ubuntu_22.04.sh]()

## CI/CD Configuration Files

The CI/CD pipeline is configured through several key files in the repository:

```mermaid
graph TD
    subgraph "GitHub Actions Workflow Files"
        build[".github/workflows/build.yml"]
        test[".github/workflows/test.yml"]
        docs[".github/workflows/doxygen.yml"]
    end
    
    subgraph "Docker Configuration"
        dockerfile["Dockerfile"]
        dockerfile_nopi["Dockerfile.noPI"]
        dockerignore[".dockerignore"]
    end
    
    subgraph "CI Scripts"
        codecov["ci/codecov.sh"]
        common["ci/common.sh"]
        nanomsg["ci/install-nanomsg.sh"]
        nnpy["ci/install-nnpy.sh"]
        check_nnpy["ci/check-nnpy.py"]
    end
    
    build -->|"defines"| docker_build["Docker image builds"]
    test -->|"defines"| testing["Test execution"]
    docs -->|"defines"| documentation["Documentation generation"]
    
    dockerfile -->|"creates"| std_image["Standard Docker image"]
    dockerfile_nopi -->|"creates"| nopi_image["No-PI Docker image"]
    dockerignore -->|"configures"| docker_context["Docker build context"]
```

The workflow files (`*.yml` in `.github/workflows/`) define:
1. When workflows are triggered
2. What jobs and steps are executed
3. How results are reported and artifacts are published

Sources: [.github/workflows/build.yml](), [.github/workflows/test.yml](), [.github/workflows/doxygen.yml](), [.dockerignore]()

## Using the CI/CD Artifacts

### Docker Images

The CI/CD pipeline produces the following Docker images:
- `p4lang/behavioral-model:latest` - Latest version from the main branch
- `p4lang/behavioral-model:stable` - Stable version from the stable branch
- `p4lang/behavioral-model:no-pi` - Version without PI dependencies

To use these images, run:

```bash
docker pull p4lang/behavioral-model:latest
```

### Documentation

The API documentation is automatically published to:
- https://bmv2.org/

This documentation provides detailed information about the bmv2 codebase and API.

Sources: [.github/workflows/doxygen.yml:1-28](), [.github/workflows/build.yml:1-77]()