<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 14 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [python/ramulator/components.py](python/ramulator/components.py)
- [python/ramulator/dram/spec.py](python/ramulator/dram/spec.py)

</details>



This page provides definitions and technical details for codebase-specific terms, domain jargon, and architectural concepts used in Ramulator 2.1. It serves as a reference for onboarding engineers to understand how high-level DRAM concepts map to specific code entities in both the Python DSL and C++ backend.

## 1. Core Simulator Terms

### Request
The fundamental unit of data movement. A `Request` object represents a memory transaction as it flows from a frontend through the memory system to the DRAM device.
*   **Implementation**: Defined in `struct Request` [src/ramulator/base/request.h:11-63]().
*   **Key Fields**:
    *   `addr`: The physical address [src/ramulator/base/request.h:12]().
    *   `addr_vec`: A vector representing the address mapped to DRAM hierarchy levels (Channel, Rank, Bank, etc.) [src/ramulator/base/request.h:13]().
    *   `type_id`: Integer ID for request type (e.g., Read, Write) [src/ramulator/base/request.h:25]().
    *   `command`: The current DRAM command associated with this request [src/ramulator/base/request.h:32]().
    *   `callback`: A function executed when the request is completed [src/ramulator/base/request.h:38]().

### Component & Param
The building blocks of the Ramulator 2.1 configuration system. Components define a hierarchy that maps Python objects to C++ implementation classes.
*   **Implementation**: `class Component` [python/ramulator/components.py:16-80]() and `class Param` [python/ramulator/param.py:4-19]().
*   **Mechanism**: Python components use `Param`, `Child`, and `ChildList` descriptors to define their schema [python/ramulator/components.py:35-49](). These are serialized via `to_config()` into a dictionary for the C++ factory [python/ramulator/components.py:53-80]().

### Factory Pattern
The mechanism used to instantiate C++ implementations based on the `impl` key in the configuration.
*   **Implementation**: `class Factory` [src/ramulator/base/factory.h:13-35]().
*   **Registration**: Uses the `RAMULATOR_REGISTER_IMPLEMENTATION` macro to register C++ classes with the factory [src/ramulator/frontend/impl/external.cpp:7]().

## 2. DRAM DSL & Architecture Terms

### DRAMStandard
The base class in the Python DSL used to define a DRAM protocol's structure (levels, commands, timings).
*   **Implementation**: `class DRAMStandard` [python/ramulator/dram/spec.py:62-180]().
*   **Attributes**: Includes `levels` (hierarchy), `commands` (CAS/RAS commands), and `timing_constraints` [python/ramulator/dram/spec.py:71-76]().

### TimingConstraint
A DSL object defining the latency required between two DRAM commands at a specific hierarchy level.
*   **Implementation**: `class TimingConstraint` [python/ramulator/dram/spec.py:29-60]().
*   **Mechanism**: Uses expression strings (e.g., `"nCL + nBL"`) that are evaluated during configuration [python/ramulator/dram/spec.py:42-49]().

### Level Hierarchy
DRAM is organized into a tree-like hierarchy defined in the `levels` dictionary.
*   **Standard Levels**: `Channel`, `Rank`, `BankGroup`, `Bank`, `Row`, `Column` [python/ramulator/dram/impl/ddr5.py:18-23]().
*   **Implementation**: In C++, these are represented as `DRAMDevice` nodes [src/ramulator/dram/dram.h:80-153]().

### Diagram: DRAM Entity Mapping
This diagram shows how natural language DRAM concepts map to specific classes and data structures in the code.

```mermaid
graph TD
    subgraph "Natural Language Space (Python DSL)"
        A["DRAM Standard (e.g. DDR5)"]
        B["Address Hierarchy"]
        C["Timing Constraint (e.g. nRCD)"]
        D["DRAM Command (e.g. ACT)"]
    end

    subgraph "Code Entity Space (C++ Backend)"
        A1["class DDR5 : public DRAMSpec"]
        B1["DRAMDevice Tree (m_root)"]
        C1["DRAMSpec::m_timing_constraints"]
        D1["DRAMSpec::m_commands (enum)"]
        E1["DRAMSpec::m_command_meta"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    D --- E1
```
Sources: [python/ramulator/dram/spec.py:62-100](), [src/ramulator/dram/dram.h:155-220]()

## 3. RowHammer & Defense Jargon

### Aggressor & Victim Rows
*   **Aggressor**: A row that is repeatedly activated, causing electromagnetic interference in adjacent rows.
*   **Victim**: An adjacent row that suffers bit flips due to the aggressor's activations.

### RFM (Refresh Management)
A feature (introduced in DDR5) where the controller issues an `RFM` command to allow the DRAM to perform internal RowHammer mitigations.
*   **Implementation**: `RFMab` (all-bank) and `RFMsb` (same-bank) commands [python/ramulator/dram/impl/ddr5.py:34]().

### VRR / RVRR
*   **VRR (Victim Row Refresh)**: A command issued by the controller to explicitly refresh victim rows of a known aggressor.
*   **RVRR (Reduced VRR)**: A variant with reduced timing overhead.
*   **Implementation**: Supported in models like `DDR5_VRR` [python/ramulator/dram/impl/ddr5.py:321-340]().

### Throttling / Blacklisting
A defense mechanism where "hot" (frequently accessed) rows or source IDs are temporarily blocked from issuing further requests.
*   **Implementation**: `m_blacklisted_rows` and `m_blacklisted_src_ids` in the BlockHammer plugin [src/ramulator/dram_controller/impl/plugin/blockhammer.cpp:58-60]().

## 4. Plugin System Terms

### IControllerPlugin
The interface used to extend the memory controller's functionality (e.g., for RowHammer defense or trace recording).
*   **Key Methods**:
    *   `setup()`: Initializes the plugin with references to the controller and memory system [src/ramulator/dram_controller/plugin.h:20]().
    *   `update()`: Called every controller tick to observe or inject requests [src/ramulator/dram_controller/plugin.h:21]().

### priority_send
A mechanism allowing plugins to inject high-priority commands (like VRR) directly into the controller's dispatch logic, bypassing the standard scheduler.
*   **Implementation**: `IController::priority_send(Command cmd, const AddrVec_t& addr_vec)` [src/ramulator/dram_controller/controller.h:60]().

### Diagram: Plugin Interaction Flow
This diagram illustrates how a plugin (e.g., BlockHammer) interacts with the controller and frontend components.

```mermaid
sequenceDiagram
    participant C as GenericDDR (IController)
    participant P as BlockHammer (IControllerPlugin)
    participant F as SimpleO3 (IFrontEnd)

    C->>P: update()
    Note over P: Check activation rates<br/>in Bloom Filters
    alt Row exceeds threshold
        P->>P: Blacklist Row/Source
        P->>F: throttle_source(src_id)
        Note over F: Stop issuing requests<br/>for this source
    else Row is safe
        P->>C: priority_send(VRR)
    end
    P-->>C: Return control
```
Sources: [src/ramulator/dram_controller/impl/plugin/blockhammer.cpp:137-185](), [src/ramulator/dram_controller/controller.h:15-80]()

## 5. Summary Table of Configuration Keys

| Key | Context | Code Pointer | Description |
| :--- | :--- | :--- | :--- |
| `impl` | All Components | [python/ramulator/components.py:30]() | The name of the C++ implementation class to instantiate. |
| `org_preset` | DRAM | [python/ramulator/dram/spec.py:90]() | Pre-defined organization (e.g., "DDR4_8Gb_x8"). |
| `timing_preset` | DRAM | [python/ramulator/dram/spec.py:91]() | Pre-defined speed grade (e.g., "DDR4_2400R"). |
| `clock_ratio` | Frontend/System | [src/ramulator/frontend/frontend.h:29]() | Frequency ratio between the component and the simulation tick. |
| `translation` | Frontend | [src/ramulator/frontend/frontend.h:31]() | Component for virtual-to-physical address translation. |
| `scheduler` | Controller | [src/ramulator/dram_controller/controller.h:112]() | The `IScheduler` implementation used for request ordering. |

Sources: [python/ramulator/components.py:1-80](), [python/ramulator/dram/spec.py:62-150](), [src/ramulator/frontend/frontend.h:15-50]()