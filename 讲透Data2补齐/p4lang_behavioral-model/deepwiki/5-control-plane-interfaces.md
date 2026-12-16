<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/behavioral-model · page 5 Control Plane Interfaces · fetched 2026-11-22 -->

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

