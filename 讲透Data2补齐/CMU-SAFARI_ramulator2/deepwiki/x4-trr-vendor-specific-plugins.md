<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · extra page TRR & Vendor-Specific Plugins · fetched 2026-11-22 -->

# TRR & Vendor-Specific Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/hynix_trr.py](python/ramulator/controller_plugin/hynix_trr.py)
- [python/ramulator/controller_plugin/ideal_trr.py](python/ramulator/controller_plugin/ideal_trr.py)
- [python/ramulator/controller_plugin/samsung_trr.py](python/ramulator/controller_plugin/samsung_trr.py)

</details>



This page details the implementation of Targeted Row Refresh (TRR) mechanisms in Ramulator2. These defenses are implemented as controller plugins that monitor row activations and issue mitigation refreshes to potential victim rows. Ramulator2 includes models for vendor-specific implementations (**HynixTRR**, **SamsungTRR**) and an **IdealTRR** baseline for comparative analysis.

## Overview of TRR Plugins

TRR plugins implement the `IControllerPlugin` interface [src/ramulator/controller/plugin/plugin.h:7-29](). They operate by intercepting commands issued by the controller, tracking activation patterns, and injecting `VRR` (Victim Row Refresh) commands via the `priority_send` mechanism.

### Component Mapping

The following diagram maps the Python DSL components to their C++ implementation classes.

```mermaid
classDiagram
    class Component {
        <<Python DSL>>
    }
    class IControllerPlugin {
        <<C++ Interface>>
        +update(bool, ReqBuffer::iterator&)*
    }
    
    class HynixTRR_DSL ["HynixTRR (Python)"] {
        +sample_probability: float
        +seed: int
    }
    class HynixTRR_CPP ["HynixTRR (C++)"] {
        -m_pr_threshold: float
        -m_generator: mt19937
    }

    class SamsungTRR_DSL ["SamsungTRR (Python)"] {
        +num_table_entries: int
        +num_rows_per_rfm: int
    }
    class SamsungTRR_CPP ["SamsungTRR (C++)"] {
        -m_table: vector~list~
        -m_num_entries: int
    }

    class IdealTRR_DSL ["IdealTRR (Python)"] {
        +num_rows_per_rfm: int
    }
    class IdealTRR_CPP ["IdealTRR (C++)"] {
        -m_activation_counters: map
    }

    Component <|-- HynixTRR_DSL
    Component <|-- SamsungTRR_DSL
    Component <|-- IdealTRR_DSL

    IControllerPlugin <|-- HynixTRR_CPP
    IControllerPlugin <|-- SamsungTRR_CPP
    IControllerPlugin <|-- IdealTRR_CPP

    HynixTRR_DSL .. HynixTRR_CPP : "Instantiates"
    SamsungTRR_DSL .. SamsungTRR_CPP : "Instantiates"
    IdealTRR_DSL .. IdealTRR_CPP : "Instantiates"
```
Sources: [python/ramulator/controller_plugin/hynix_trr.py:13-17](), [python/ramulator/controller_plugin/samsung_trr.py:13-17](), [python/ramulator/controller_plugin/ideal_trr.py:13-16]()

---

## HynixTRR

The `HynixTRR` plugin implements a probabilistic sampling mechanism. Rather than tracking every row activation in a large table, it samples activations based on a configurable probability to identify potential aggressor rows.

### Parameters
- `sample_probability`: The probability (0.0 to 1.0) that a given `ACT` command will trigger a TRR sampling event [python/ramulator/controller_plugin/hynix_trr.py:15]().
- `seed`: The seed for the random number generator to ensure reproducibility [python/ramulator/controller_plugin/hynix_trr.py:16]().

### Data Flow
1. The plugin's `update()` method monitors the command stream for `ACT` commands.
2. For each `ACT`, a random value is generated.
3. If the value is less than `sample_probability`, the row is marked for a targeted refresh of its neighbors.
4. The plugin issues a `VRR` command to the controller's priority queue.

Sources: [python/ramulator/controller_plugin/hynix_trr.py:13-17]()

---

## SamsungTRR

The `SamsungTRR` plugin implements a table-based tracking mechanism. It maintains a finite number of entries to track the most frequently activated rows within a refresh window.

### Parameters
- `num_table_entries`: The number of hardware registers/slots available to track aggressor rows [python/ramulator/controller_plugin/samsung_trr.py:15]().
- `num_rows_per_rfm`: Defines how many victim rows are refreshed when a mitigation event (like Refresh Management - RFM) is triggered [python/ramulator/controller_plugin/samsung_trr.py:16]().

### Logic
- **Tracking**: When a row is activated, the plugin checks if it is already in the table.
- **Replacement**: If the table is full and a new row must be tracked, the plugin uses a replacement policy (typically Least Recently Used or similar) to evict an existing entry.
- **Mitigation**: Upon reaching a specific threshold or receiving a trigger command, the plugin issues `VRR` commands for the neighbors of the rows currently stored in the table.

Sources: [python/ramulator/controller_plugin/samsung_trr.py:13-17]()

---

## IdealTRR

`IdealTRR` serves as a theoretical baseline. It is "ideal" because it is not constrained by hardware table sizes or probabilistic misses.

### Parameters
- `num_rows_per_rfm`: The number of victim rows refreshed per mitigation cycle [python/ramulator/controller_plugin/ideal_trr.py:15]().

### Implementation Characteristics
- **Perfect Tracking**: It conceptually maintains an infinite table of activation counters for every row in the DRAM.
- **Deterministic Mitigation**: It always identifies the true highest-activation rows without sampling error or eviction conflicts.
- **Usage**: It is primarily used to determine the maximum possible effectiveness of a TRR-style defense for a given RowHammer threshold, helping researchers quantify the "protection gap" caused by hardware limitations in real implementations.

Sources: [python/ramulator/controller_plugin/ideal_trr.py:13-16]()

---

## Integration with Controller Tick

The TRR plugins are updated every cycle via the controller's main loop. The interaction between the controller and the plugin is illustrated below:

```mermaid
sequenceDiagram
    participant C as GenericDDR Controller
    participant P as TRR Plugin
    participant D as DRAM Device

    C->>P: update(is_active, req_it)
    Note over P: Check if req_it is ACT
    alt is ACT command
        P->>P: Update Internal Counters/Sampling
        opt Threshold Reached / Sample Hit
            P->>C: priority_send(VRR_Req)
        end
    end
    C->>D: Issue Command (ACT/RD/WR/VRR)
```

Sources: [src/ramulator/controller/plugin/plugin.h:23-27]()

---

