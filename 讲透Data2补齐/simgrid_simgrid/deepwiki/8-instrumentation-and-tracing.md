<!-- source: DeepWiki mcp.deepwiki.com · repo simgrid/simgrid · page 8 Instrumentation and Tracing · fetched 2026-11-22 -->

# Instrumentation and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/simgrid/s4u/VirtualMachine.hpp](include/simgrid/s4u/VirtualMachine.hpp)
- [include/xbt/log.h](include/xbt/log.h)
- [include/xbt/misc.h](include/xbt/misc.h)
- [include/xbt/sysdep.h](include/xbt/sysdep.h)
- [src/instr/instr_config.cpp](src/instr/instr_config.cpp)
- [src/instr/instr_interface.cpp](src/instr/instr_interface.cpp)
- [src/instr/instr_paje_containers.cpp](src/instr/instr_paje_containers.cpp)
- [src/instr/instr_paje_containers.hpp](src/instr/instr_paje_containers.hpp)
- [src/instr/instr_paje_events.cpp](src/instr/instr_paje_events.cpp)
- [src/instr/instr_paje_events.hpp](src/instr/instr_paje_events.hpp)
- [src/instr/instr_paje_header.cpp](src/instr/instr_paje_header.cpp)
- [src/instr/instr_paje_trace.cpp](src/instr/instr_paje_trace.cpp)
- [src/instr/instr_paje_types.cpp](src/instr/instr_paje_types.cpp)
- [src/instr/instr_paje_types.hpp](src/instr/instr_paje_types.hpp)
- [src/instr/instr_platform.cpp](src/instr/instr_platform.cpp)
- [src/instr/instr_private.hpp](src/instr/instr_private.hpp)
- [src/instr/instr_resource_utilization.cpp](src/instr/instr_resource_utilization.cpp)
- [src/instr/instr_smpi.hpp](src/instr/instr_smpi.hpp)
- [src/plugins/vm/VmLiveMigration.cpp](src/plugins/vm/VmLiveMigration.cpp)
- [src/smpi/colls/smpi_automatic_selector.cpp](src/smpi/colls/smpi_automatic_selector.cpp)
- [src/smpi/internals/instr_smpi.cpp](src/smpi/internals/instr_smpi.cpp)
- [src/xbt/log.cpp](src/xbt/log.cpp)
- [src/xbt/log_private.hpp](src/xbt/log_private.hpp)
- [src/xbt/snprintf.c](src/xbt/snprintf.c)
- [src/xbt/xbt_log_appender_file.cpp](src/xbt/xbt_log_appender_file.cpp)
- [src/xbt/xbt_log_layout_format.cpp](src/xbt/xbt_log_layout_format.cpp)
- [src/xbt/xbt_log_layout_simple.cpp](src/xbt/xbt_log_layout_simple.cpp)
- [tools/cmake/Distrib.cmake](tools/cmake/Distrib.cmake)
- [tools/cmake/Java.cmake](tools/cmake/Java.cmake)
- [tools/cmake/MakeLib.cmake](tools/cmake/MakeLib.cmake)

</details>



The SimGrid instrumentation and tracing system provides powerful capabilities for monitoring, analyzing, and visualizing simulations. It allows users to capture events, state changes, and resource utilization during simulation and generate trace files that can be processed by external visualization tools or used for simulation replay.

For logging system information that appears in standard output during simulation, see the [Logging System](#8.1) page instead. This page focuses on the generation of structured trace files that can be used for post-mortem analysis.

## Key Concepts

### Trace Formats

SimGrid supports two primary trace formats:

1. **Paje**: The default format, supporting visualization of simulation events, states, and communication with tools like Vite or FrameSoc
2. **Time-Independent (TI)**: A format specifically designed for SMPI applications, enabling trace replay

### Components of the Tracing System

```mermaid
graph TD
    subgraph "User API"
        UserAPI["User API"]
        TraceAPI["Trace API"]
        SMPI_Trace["SMPI Trace API"]
    end
    
    subgraph "Core Components"
        TraceEngine["Trace Engine"]
        ConfigSystem["Configuration System"]
        EventSystem["Event System"]
        BufferSystem["Buffer System"]
        TypeSystem["Type System"]
        ContainerSystem["Container System"]
    end
    
    subgraph "Output Formats"
        PajeFormat["Paje Format"]
        TIFormat["Time-Independent Format"]
    end
    
    subgraph "Platform Integration"
        ActorInstr["Actor Instrumentation"]
        HostInstr["Host Instrumentation"]
        LinkInstr["Link Instrumentation"]
        VMInstr["VM Instrumentation"]
        SMPIInstr["SMPI Instrumentation"]
    end
    
    UserAPI --> TraceEngine
    TraceAPI --> TraceEngine
    SMPI_Trace --> TraceEngine
    
    TraceEngine --> ConfigSystem
    TraceEngine --> EventSystem
    TraceEngine --> BufferSystem
    TraceEngine --> TypeSystem
    TraceEngine --> ContainerSystem
    
    EventSystem --> BufferSystem
    BufferSystem --> PajeFormat
    BufferSystem --> TIFormat
    
    TraceEngine --> ActorInstr
    TraceEngine --> HostInstr
    TraceEngine --> LinkInstr
    TraceEngine --> VMInstr
    TraceEngine --> SMPIInstr
```

Sources: [src/instr/instr_private.hpp](), [src/instr/instr_config.cpp](), [src/instr/instr_paje_trace.cpp]()

## Enabling Tracing

Tracing is disabled by default and must be explicitly enabled through SimGrid's configuration system.

### Basic Configuration

To enable tracing with default settings:

```
--cfg=tracing:yes
```

To specify a custom trace file:

```
--cfg=tracing:yes --cfg=tracing/filename:mysimulation.trace
```

### Key Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `tracing` | Enable the tracing system | `false` |
| `tracing/filename` | Trace file created by the instrumented SimGrid | `simgrid.trace` |
| `tracing/smpi/format` | Select trace output format: `Paje` or `TI` (Time-Independent) | `Paje` |
| `tracing/platform` | Register the platform in the trace as a hierarchy | `false` |
| `tracing/platform/topology` | Register the platform topology in the trace as a graph | `true` |
| `tracing/actor` | Trace the behavior of all categorized actors, grouping them by host | `false` |
| `tracing/vm` | Trace the behavior of all virtual machines | `false` |
| `tracing/categorized` | Trace categorized resource utilization of hosts and links | `false` |
| `tracing/uncategorized` | Trace uncategorized resource utilization of hosts and links | `false` |

Sources: [src/instr/instr_config.cpp:32-84]()

## Container Hierarchy in Traces

The tracing system organizes simulation components in a hierarchical structure:

```mermaid
graph TD
    Root["Root Container"]
    NetZone["NetZone Container"]
    Host["Host Container"]
    Link["Link Container"]
    Router["Router Container"]
    Actor["Actor Container"]
    VM["VM Container"]
    
    Root --> NetZone
    NetZone --> Host
    NetZone --> Link
    NetZone --> Router
    Host --> Actor
    Host --> VM
```

Sources: [src/instr/instr_paje_containers.hpp](), [src/instr/instr_paje_containers.cpp](), [src/instr/instr_platform.cpp]()

## Tracing Workflow

The following sequence diagram illustrates the typical workflow of the tracing system:

```mermaid
sequenceDiagram
    participant User
    participant SimGrid
    participant TracingSystem
    participant TraceFile
    
    User->>SimGrid: Configure Tracing Options
    SimGrid->>TracingSystem: Initialize Tracing
    
    SimGrid->>TracingSystem: Create Root Container
    TracingSystem->>TraceFile: Write Container Definition
    
    SimGrid->>TracingSystem: Create Platform Containers
    TracingSystem->>TraceFile: Write Container Definitions
    
    loop Simulation Execution
        SimGrid->>TracingSystem: Generate Events
        TracingSystem->>TracingSystem: Buffer Events
        
        alt Periodic Flush
            TracingSystem->>TraceFile: Flush Buffer
        end
    end
    
    SimGrid->>TracingSystem: Finalize Tracing
    TracingSystem->>TraceFile: Flush Remaining Buffer
    TracingSystem->>TraceFile: Close File
```

Sources: [src/instr/instr_config.cpp:354-429](), [src/instr/instr_paje_trace.cpp]()

## SMPI Tracing

SimGrid provides special support for tracing MPI applications using SMPI.

### SMPI-Specific Configuration

| Option | Description | Default |
|--------|-------------|---------|
| `tracing/smpi` | Tracing of the SMPI interface | `false` |
| `tracing/smpi/group` | Group MPI processes by host | `false` |
| `tracing/smpi/computing` | Generate Computing states for out-of-SMPI parts of the application | `false` |
| `tracing/smpi/sleeping` | Generate Sleeping states for application sleeps | `false` |
| `tracing/smpi/internals` | Generate events for point-to-point messages sent by SMPI collective operations | `false` |
| `tracing/smpi/display-sizes` | Add message size information to links and states | `false` |
| `tracing/smpi/format/ti-one-file` | Output to one file instead of separate files per process (TI format only) | `false` |

Sources: [src/instr/instr_config.cpp:48-60](), [src/smpi/internals/instr_smpi.cpp]()

### SMPI Events and Colors

SMPI operations are represented in the trace with distinctive colors for easy visualization:

```mermaid
graph TD
    subgraph "Point-to-Point Operations"
        Send["Send - Blue"]
        Recv["Recv - Red"]
        ISend["ISend - Light Blue"]
        IRecv["IRecv - Light Red"]
        Wait["Wait - Yellow"]
    end
    
    subgraph "Collective Operations"
        Barrier["Barrier - Blue"]
        Bcast["Broadcast - Green"]
        Reduce["Reduce - Green"]
        Allreduce["Allreduce - Purple"]
        Alltoall["Alltoall - Purple"]
    end
    
    subgraph "States"
        Computing["Computing - Cyan"]
        Sleeping["Sleeping - Light Cyan"]
    end
```

Sources: [src/smpi/internals/instr_smpi.cpp:22-77]()

## User Variables and States

The instrumentation system allows users to define custom variables and states for various entities in the simulation.

### Host Variables

```cpp
// Declare a host variable
simgrid::instr::declare_host_variable("load", "0.8 0.2 0.2");
// Set the variable value for a specific host
simgrid::instr::set_host_variable("host1", "load", 0.75, simgrid_get_clock());
// Add value to a host variable
simgrid::instr::add_host_variable("host1", "load", 0.1, simgrid_get_clock());
// Subtract value from a host variable
simgrid::instr::sub_host_variable("host1", "load", 0.1, simgrid_get_clock());
```

### Link Variables

```cpp
// Declare a link variable
simgrid::instr::declare_link_variable("traffic", "0.8 0.2 0.2");
// Set the variable value for a specific link
simgrid::instr::set_link_variable("link1", "traffic", 1000, simgrid_get_clock());
// Set link variable by source and destination
simgrid::instr::set_link_variable("host1", "host2", "traffic", 1000, simgrid_get_clock());
```

### VM Variables

```cpp
// Declare a VM variable
simgrid::instr::declare_vm_variable("memory", "0.8 0.2 0.2");
// Set the variable value for a specific VM
simgrid::instr::set_vm_variable("vm1", "memory", 512, simgrid_get_clock());
```

### Host States

```cpp
// Declare a host state
TRACE_host_state_declare("STATE");
// Declare values for the state
TRACE_host_state_declare_value("STATE", "computing", "0 1 0");
TRACE_host_state_declare_value("STATE", "idle", "1 0 0");
// Set a host state
TRACE_host_set_state("host1", "STATE", "computing");
// Push/pop states (for nested states)
TRACE_host_push_state("host1", "STATE", "computing");
TRACE_host_pop_state("host1", "STATE");
```

Sources: [src/instr/instr_interface.cpp:79-414]()

## Categories and Marks

Categories allow for classifying resource utilization, while marks are used to annotate specific events in the trace.

### Categories

```cpp
// Declare a category for resource utilization
simgrid::instr::declare_tracing_category("compute", "0 1 0");
// Set category for a task or activity
sg_exec_set_category(exec, "compute");
sg_comm_set_category(comm, "network");
```

### Marks

```cpp
// Declare a mark type
simgrid::instr::declare_mark("algorithm_phase");
// Declare values for the mark
simgrid::instr::declare_mark_value("algorithm_phase", "initialization", "0 0 1");
simgrid::instr::declare_mark_value("algorithm_phase", "computation", "0 1 0");
// Create a mark
simgrid::instr::mark("algorithm_phase", "initialization");
```

Sources: [src/instr/instr_interface.cpp:208-276]()

## Visualization

The generated trace files can be visualized using various tools:

1. **Paje Format**: Use tools like Vite, FrameSoc, or the original Paje Visualization Tool
2. **Time-Independent Format**: Can be converted to other formats or replayed using `smpi_replay`

For TI format conversion, SimGrid provides a tool:

```
simgrid_convert_TI_traces <ti_trace_file>
```

Sources: [tools/cmake/Distrib.cmake:36-42]()

## Advanced Topics

### Event Buffering

Events are buffered before being written to the trace file to improve performance:

```mermaid
graph TD
    CreateEvent["Create Event"] --> InsertBuffer["Insert into Buffer"]
    InsertBuffer --> CheckTimestamp["Timestamp <= last_timestamp_to_dump?"]
    CheckTimestamp -- "Yes" --> WriteBuffer["Write Buffer to File"]
    CheckTimestamp -- "No" --> KeepInBuffer["Keep in Buffer"]
    SimulationEnd["Simulation End"] --> FlushBuffer["Flush Remaining Buffer"]
```

Sources: [src/instr/instr_paje_trace.cpp:15-43]()

### Resource Utilization Tracing

The system can trace resource utilization with two approaches:

1. **Categorized**: Resource utilization is broken down by user-defined categories
2. **Uncategorized**: Overall resource utilization is traced without categorization

```cpp
// Enable categorized tracing
--cfg=tracing:yes --cfg=tracing/categorized:yes

// Enable uncategorized tracing
--cfg=tracing:yes --cfg=tracing/uncategorized:yes
```

Sources: [src/instr/instr_resource_utilization.cpp](), [src/instr/instr_platform.cpp:358-386]()

## Conclusion

The SimGrid instrumentation and tracing system provides comprehensive capabilities for monitoring, analyzing, and visualizing simulations. By properly configuring the system and using its APIs, users can gain valuable insights into their simulations and identify performance issues or bottlenecks.

For logging-specific functionality, see the [Logging System](#8.1) page.

Sources: [src/instr/instr_private.hpp](), [src/instr/instr_config.cpp](), [src/instr/instr_interface.cpp]()

---

