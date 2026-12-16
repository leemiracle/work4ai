<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 5 DRAM Models · fetched 2026-11-22 -->

# DRAM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ramulator/dram/__init__.py](python/ramulator/dram/__init__.py)
- [python/ramulator/dram/spec.py](python/ramulator/dram/spec.py)

</details>



## Overview

DRAM models in Ramulator 2.1 are defined using a Python-based Domain Specific Language (DSL) that allows for rapid prototyping of memory standards. These models are transpiled into C++ code by a `codegen` process, resulting in highly efficient `DRAMSpec` subclasses. Each model defines a hierarchical organization, a command set, timing constraints, and state machines that accurately simulate physical DRAM behavior.

Ramulator 2.1 supports a wide range of industry standards:
- **DDR**: DDR3, DDR4, DDR5 [python/ramulator/dram/__init__.py:7-13]()
- **Mobile**: LPDDR5, LPDDR6 [python/ramulator/dram/__init__.py:20-21]()
- **Graphics**: GDDR6, GDDR7 [python/ramulator/dram/__init__.py:14-15]()
- **High Bandwidth**: HBM1, HBM2, HBM3, HBM4 [python/ramulator/dram/__init__.py:16-19]()

For details on the DSL and code generation, see [DRAM Model Architecture](#5.1). For specific standard implementations, see [DDR3, DDR4, and DDR5 Models](#5.2), [LPDDR5 and LPDDR6 Models](#5.3), and [HBM and GDDR Models](#5.4).

Sources: [python/ramulator/dram/__init__.py:1-24](), [python/ramulator/dram/spec.py:1-21]()

## DRAM Model Architecture

The architecture of a DRAM model is defined in Python by subclassing `DRAMStandard` [python/ramulator/dram/spec.py:62-67](). This class serves as a template for the `codegen` tool to generate C++ headers and source files.

### Structural Components

Models are built from several key data structures:
- **Levels**: A dictionary defining the physical hierarchy (e.g., Rank, BankGroup, Bank) and their initial states [python/ramulator/dram/spec.py:71-71]().
- **Commands**: A list of supported bus commands (e.g., `ACT`, `RD`, `PRE`) [python/ramulator/dram/spec.py:72-72]().
- **Timing Constraints**: Defined using the `TimingConstraint` class, these specify the required cycles between preceding and following commands at specific hierarchy levels [python/ramulator/dram/spec.py:29-60]().
- **Presets**: Pre-defined organization (density, DQ width) and timing (JEDEC speed bins) configurations [python/ramulator/dram/spec.py:86-87]().

```mermaid
graph TD
    subgraph "Python DSL (Natural Language Space)"
        DS[DRAMStandard Subclass] --> L[levels]
        DS --> C[commands]
        DS --> TC[timing_constraints]
        DS --> OP[org_presets]
    end

    subgraph "C++ Code Entity Space"
        Spec[DRAMSpec Class] --> Nodes[DRAMDevice Tree]
        Spec --> CM[Command Meta]
        Spec --> TV[Timing Values]
        Nodes --> State[Node State Machine]
    end

    DS -- "python -m ramulator codegen" --> Spec
```

Sources: [python/ramulator/dram/spec.py:1-87]()

## Organization and Timing Configuration

### Organization Structure
The `org_presets` dictionary defines the physical layout of the chip, including its density and the count of nodes at each level of the hierarchy [python/ramulator/dram/spec.py:11-11](). Users can override these presets in the Python configuration script (e.g., changing the number of ranks) [python/ramulator/dram/spec.py:121-134]().

### Timing Parameters
Timing constraints are written as string expressions (e.g., `"nCL + nBL"`) that are resolved at runtime based on the selected `timing_preset` [python/ramulator/dram/spec.py:32-34](). This allows the same DRAM model to support multiple speed bins without re-coding the logic.

```mermaid
classDiagram
    class DRAMStandard {
        +str name
        +dict levels
        +list commands
        +list timing_constraints
        +dict org_presets
        +dict timing_presets
        +resolve()
    }
    class TimingConstraint {
        +str level
        +list preceding
        +list following
        +str latency
        +int window
        +bool sibling
    }
    DRAMStandard *-- TimingConstraint : defines
```

Sources: [python/ramulator/dram/spec.py:29-60](), [python/ramulator/dram/spec.py:110-150]()

## Node Hierarchy and State Machines

At runtime, the memory system instantiates a `DRAMDevice` (or `GenericDRAM` in C++), which builds a tree of `Node` objects. Each node represents a level in the hierarchy defined in the Python spec.

### Command Execution Logic
The behavior of the DRAM is governed by three primary mechanisms:
1.  **Prerequisites**: The model determines if a command requires a preceding command (e.g., a `RD` requires an `ACT` if the bank is closed) [python/ramulator/dram/spec.py:75-75]().
2.  **Actions**: When a command is issued, it triggers state transitions in the node tree (e.g., `ACT` changes a Bank state from `Closed` to `Opened`) [python/ramulator/dram/spec.py:71-73]().
3.  **Timing Checks**: Before issuing, the controller checks if all `TimingConstraints` associated with the command and its hierarchy level have been satisfied.

For details on the C++ implementation of these handlers, see [DRAM Model Architecture](#5.1).

Sources: [python/ramulator/dram/spec.py:13-21](), [README.md:175-182]()

## Supported DRAM Standards

Ramulator 2.1 provides comprehensive support for modern and emerging DRAM standards:

| Standard Category | Supported Models | Key Features |
| :--- | :--- | :--- |
| **DDR** | DDR3, DDR4, DDR5 | Bank groups, VRR (Variable Refresh Rate), RFM (Refresh Management) |
| **Mobile** | LPDDR5, LPDDR6 | Low power states, WCK2CK synchronization, multi-stage activation |
| **Graphics** | GDDR6, GDDR7 | High-speed signal integrity, dual-bus (row/column) architecture |
| **3D-Stacked** | HBM1, HBM2, HBM3, HBM4 | Pseudo-channel architecture, high-density stacking |

Sources: [python/ramulator/dram/__init__.py:7-23](), [README.md:24-29]()

---

