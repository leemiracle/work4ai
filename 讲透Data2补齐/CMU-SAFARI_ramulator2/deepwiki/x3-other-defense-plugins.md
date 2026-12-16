<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · extra page Other Defense Plugins · fetched 2026-11-22 -->

# Other Defense Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/graphene.py](python/ramulator/controller_plugin/graphene.py)
- [python/ramulator/controller_plugin/hydra.py](python/ramulator/controller_plugin/hydra.py)
- [python/ramulator/controller_plugin/oracle_rh.py](python/ramulator/controller_plugin/oracle_rh.py)
- [python/ramulator/controller_plugin/para.py](python/ramulator/controller_plugin/para.py)
- [python/ramulator/controller_plugin/rrs.py](python/ramulator/controller_plugin/rrs.py)

</details>



This page provides a technical overview of additional RowHammer defense mechanisms implemented as controller plugins in Ramulator2: **PARA**, **Graphene**, **Hydra**, **RRS**, and the **OracleRH** baseline. These plugins complement major defenses like BlockHammer by providing a diverse set of mitigation strategies ranging from probabilistic refreshing to hierarchical counter tracking.

## Common Plugin Architecture

All RowHammer defenses in Ramulator2 are defined in Python and implemented in C++ via the `IControllerPlugin` interface. The Python DSL defines the parameters for each defense, which are then used to instantiate the corresponding C++ logic.

### Mapping: Python DSL to C++ Entities
The following diagram bridges the Python configuration classes to their C++ implementation counterparts and key internal logic.

```mermaid
classDiagram
    class Python_PARA ["PARA (Python)"] {
        threshold: float
        seed: int
    }
    class CPP_PARA ["PARA (C++)"] {
        +update()
        -m_pr_threshold: float
        -m_generator: mt19937
    }

    class Python_Graphene ["Graphene (Python)"] {
        num_table_entries: int
        activation_threshold: int
        reset_period_ns: int
    }
    class CPP_Graphene ["Graphene (C++)"] {
        +update()
        -m_activation_count_table: vector
        -m_spillover_counter: vector
    }

    class Python_Hydra ["Hydra (Python)"] {
        hydra_tracking_threshold: int
        hydra_group_threshold: int
        hydra_row_group_size: int
    }
    class CPP_Hydra ["Hydra (C++)"] {
        +update()
        -group_count_table: vector
        -row_count_cache: vector
    }

    Python_PARA --|> CPP_PARA : "impl = 'PARA'"
    Python_Graphene --|> CPP_Graphene : "impl = 'Graphene'"
    Python_Hydra --|> CPP_Hydra : "impl = 'Hydra'"
```
Sources: [python/ramulator/controller_plugin/para.py:13-18](), [python/ramulator/controller_plugin/graphene.py:13-19](), [python/ramulator/controller_plugin/hydra.py:13-22]()

---

## PARA (Probabilistic Adjacent Row Activation)

PARA is a stateless, probabilistic defense. It does not track activation counts but instead flips a coin on every row activation (`ACT`).

### Configuration and Implementation
- **Parameters**: Defined in `PARA` class with `threshold` (probability) and `seed` [python/ramulator/controller_plugin/para.py:15-16]().
- **Trigger**: The plugin's `update` function monitors the controller for activation commands.
- **Mechanism**: On an `ACT`, a random number is generated. If it is below the `threshold`, PARA issues a `victim-row-refresh` (VRR) to the neighboring rows.
- **Injection**: Mitigation requests are sent via `m_ctrl->priority_send()`, bypassing the normal request queue.

Sources: [python/ramulator/controller_plugin/para.py:9-18]()

---

## Graphene

Graphene implements a power-of-two based counter-table approach to track activations with a small hardware footprint, providing strong security guarantees with minimal area overhead.

### Implementation Details
- **Counter Table**: Managed via `num_table_entries` [python/ramulator/controller_plugin/graphene.py:15](). It tracks the most frequently activated rows.
- **Spillover Handling**: Uses a spillover counter to account for rows not currently in the table, ensuring that no row can exceed the `activation_threshold` without being detected [python/ramulator/controller_plugin/graphene.py:16]().
- **Reset Mechanism**: Counters are periodically cleared based on `reset_period_ns` to allow tracking in new time windows [python/ramulator/controller_plugin/graphene.py:17]().

Sources: [python/ramulator/controller_plugin/graphene.py:13-19]()

---

## Hydra

Hydra is a hierarchical tracking defense designed to scale to very high activation counts by using multiple levels of tracking.

### Data Flow and Hierarchies
Hydra splits tracking into coarse-grained groups and fine-grained rows to optimize on-chip storage.

```mermaid
flowchart TD
    ACT["ACT Command"] --> GCT["Group Count Table (GCT)"]
    GCT -- "Group Threshold Exceeded" --> RCC["Row Count Cache (RCC)"]
    RCC -- "Row Threshold Exceeded" --> VRR["Issue VRR Mitigation"]
    RCC -- "Cache Eviction" --> RCT["Row Count Table (RCT in DRAM)"]
```

- **GCT**: Tracks activations at a group level defined by `hydra_row_group_size` [python/ramulator/controller_plugin/hydra.py:17]().
- **RCC**: A cache for individual row counts, with size controlled by `hydra_rcc_num_per_rank` [python/ramulator/controller_plugin/hydra.py:19]().
- **Mitigation**: Triggered when a row exceeds `hydra_tracking_threshold` [python/ramulator/controller_plugin/hydra.py:15]().

Sources: [python/ramulator/controller_plugin/hydra.py:13-22]()

---

## RRS (Randomized Row-Swap)

RRS mitigates RowHammer by remapping "hot" rows to different physical locations before they can cause bit flips.

- **Hot Row Tracking**: Uses a tracker with `num_hrt_entries` to identify rows nearing the `rss_threshold` [python/ramulator/controller_plugin/rrs.py:15-17]().
- **Row Indirection**: Requires a Row Indirection Table (RIT) with `num_rit_entries` to store the new logical-to-physical mappings [python/ramulator/controller_plugin/rrs.py:16]().
- **Operation**: When a row is identified as "hot," RRS selects a random row and swaps their contents and mappings, effectively resetting the activation count for that physical location.

Sources: [python/ramulator/controller_plugin/rrs.py:13-20]()

---

## OracleRH Baseline

`OracleRH` serves as an ideal baseline for RowHammer defense studies. It assumes perfect knowledge of all activations across the entire memory system.

- **tRH Parameter**: The `tRH` parameter defines the RowHammer threshold (maximum activations allowed before a bit flip occurs) [python/ramulator/controller_plugin/oracle_rh.py:15]().
- **Functionality**: It tracks every single row activation without any hardware constraints (e.g., table size or power limits). It issues a mitigation refresh exactly when a row reaches the `tRH` limit, providing a "best-case" performance and energy baseline for comparison against practical defenses.

Sources: [python/ramulator/controller_plugin/oracle_rh.py:13-17]()

---

