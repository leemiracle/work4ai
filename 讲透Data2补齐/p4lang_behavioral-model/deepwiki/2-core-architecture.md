<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/behavioral-model · page 2 Core Architecture · fetched 2026-11-22 -->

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

