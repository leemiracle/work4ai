<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · extra page AQUA & TWiCe Plugins · fetched 2026-11-22 -->

# AQUA & TWiCe Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/aqua.py](python/ramulator/controller_plugin/aqua.py)
- [python/ramulator/controller_plugin/t_wi_ce_ideal.py](python/ramulator/controller_plugin/t_wi_ce_ideal.py)

</details>



This page details the implementation of two sophisticated RowHammer defense plugins in Ramulator 2: **AQUA** (Adaptive QUarantine of Aggressors) and **TWiCe** (Threshold-based Weighted Counter). These plugins function as `IControllerPlugin` implementations that monitor memory traffic and intervene to prevent RowHammer bit flips.

## AQUA Plugin

AQUA identifies frequently accessed (hot) rows and migrates them to a reserved quarantine area, preventing them from causing bit flips in adjacent victim rows. It integrates with the controller's row indirection table (RIT) to transparently redirect memory accesses.

### AQUA Architecture and Key Data Structures

The `AQUA` class is registered using `RAMULATOR_REGISTER_IMPLEMENTATION` and manages per-bank tracking structures to detect aggressor rows.

```mermaid
classDiagram
    class IControllerPlugin {
        <<interface>>
        +update(bool request_found, ReqBuffer::iterator& req_it)*
    }
    
    class Implementation {
        <<interface>>
        +init()*
        +setup(IFrontEnd* frontend, IMemorySystem* memory_system)*
    }
    
    class AQUA {
        -IDRAM* m_dram
        -LinearMapperBase_with_rit* m_addr_mapper
        -ITranslation* m_translation
        -DeviceConfig m_cfg
        -vector~unordered_map~int,int~~ m_aggressor_row_tracker
        -vector~int~ m_spillover_counter
        -vector~unordered_map~int,int~~ m_reverse_pointer_table
        -int m_rqa_head
        -int m_num_art_entries
        -int m_num_fpt_entries
        -int m_num_qrows_per_bank
        -int m_art_threshold
        +init() void
        +setup(IFrontEnd*, IMemorySystem*) void
        +update(bool, ReqBuffer::iterator&) void
        -issue_migration(ReqBuffer::iterator&, int, int) void
        -reserve_rows_for_aqua() void
    }
    
    IControllerPlugin <|.. AQUA
    Implementation <|.. AQUA
```

Sources: [python/ramulator/controller_plugin/aqua.py:13-21](), [src/ramulator/controller/plugin/impl/aqua.cpp:15-77]()

### Hot Row Detection and Tracking

AQUA monitors `ACTIVATE` commands (or commands that open rows) to update its **Aggressor Row Tracker (ART)**.

1.  **Detection**: In `AQUA::update()`, the plugin checks if the current command is opening a row at the row level [src/ramulator/controller/plugin/impl/aqua.cpp:151-155]().
2.  **Tracking**: It uses a modified counting Bloom filter with spillover. If the ART is full, it searches for entries matching the `m_spillover_counter` to evict [src/ramulator/controller/plugin/impl/aqua.cpp:180-210]().
3.  **Threshold**: When a row's activation count reaches `m_art_threshold`, the quarantine process begins [src/ramulator/controller/plugin/impl/aqua.cpp:226-227]().

### Quarantine and Migration

When a row is quarantined, AQUA migrates the data to a reserved row and updates the Row Indirection Table (RIT).

*   **RIT Integration**: AQUA uses `m_addr_mapper->rit_insert_entry()` to map the original row to a quarantine row [src/ramulator/controller/plugin/impl/aqua.cpp:286-291]().
*   **Data Migration**: The `issue_migration()` function generates a sequence of high-priority Read and Write requests to move data between the original and quarantine locations [src/ramulator/controller/plugin/impl/aqua.cpp:302-330]().
*   **Reservation**: During `setup()`, AQUA calls `m_translation->reserve("AQUA", addr)` to ensure the physical rows used for quarantine are not allocated by the frontend [src/ramulator/controller/plugin/impl/aqua.cpp:332-345]().

Sources: [src/ramulator/controller/plugin/impl/aqua.cpp:244-330]()

---

## TWiCe Plugin

The **TWiCe-Ideal** (Threshold-based Weighted Counter) plugin tracks row activations and proactively prunes its tracking table to maintain efficiency. When a row exceeds the RowHammer threshold, it issues a **VRR (Victim Row Refresh)** command to refresh the neighbors.

### TWiCe Logic and Activation Tracking

TWiCe tracks the number of activations for each row in a bank. It uses a pruning mechanism to remove entries that are no longer likely to reach the threshold.

```mermaid
graph TD
    subgraph "TWiCe-Ideal Control Flow"
        Update["TWiCeIdeal::update()"] --> IsACT{"Is ACT command?"}
        IsACT -- "Yes" --> FindEntry["Find row in m_table"]
        FindEntry -- "Found" --> IncCount["Increment counter"]
        FindEntry -- "Not Found" --> AddEntry["Add new entry to m_table"]
        
        IncCount --> CheckRH{"Counter >=<br/>twice_rh_threshold?"}
        CheckRH -- "Yes" --> IssueVRR["Issue VRR Command"]
        IssueVRR --> ResetCounter["Reset row counter"]
        
        Update --> CheckPrune{"Time for pruning?<br/>(Interval reached)"}
        CheckPrune -- "Yes" --> PruneLogic["Prune entries with<br/>low weighted counts"]
    end
```

Sources: [src/ramulator/controller/plugin/impl/twice.cpp:13-100]()

### Key Implementation Details

| Feature | Implementation Detail |
| :--- | :--- |
| **Tracking Table** | Uses `std::map<int, double> m_table` per bank to store row IDs and their weighted activation counts [src/ramulator/controller/plugin/impl/twice.cpp:26](). |
| **Pruning** | Periodically iterates through the table and removes entries where the count is below `twice_pruning_interval_threshold` [src/ramulator/controller/plugin/impl/twice.cpp:88-98](). |
| **VRR Issuance** | When a threshold is hit, it uses `m_ctrl->priority_send()` to inject a `VRR` command into the controller's request stream [src/ramulator/controller/plugin/impl/twice.cpp:70-80](). |
| **Configuration** | Defined by `twice_rh_threshold` and `twice_pruning_interval_threshold` in the Python DSL [python/ramulator/controller_plugin/t_wi_ce_ideal.py:15-16](). |

### VRR Command Injection

Unlike AQUA, which migrates data, TWiCe relies on the DRAM standard supporting a Victim Row Refresh (`VRR`) command. The plugin calculates the bank and row address, creates a `Request` with `type_id` corresponding to the DRAM standard's VRR command, and sends it to the controller's priority queue [src/ramulator/controller/plugin/impl/twice.cpp:70-80]().

Sources: [src/ramulator/controller/plugin/impl/twice.cpp:60-85](), [python/ramulator/controller_plugin/t_wi_ce_ideal.py:13-18]()

---

## Plugin Comparison

| Feature | AQUA | TWiCe-Ideal |
| :--- | :--- | :--- |
| **Mechanism** | Data Migration (Quarantine) | Targeted Refresh (VRR) |
| **Hardware Requirement** | Row Indirection Table (RIT) | Activation Counters + Pruning Logic |
| **DRAM Standard Requirement** | Standard Read/Write | VRR Command Support |
| **Overhead** | High (Copying 2 Rows) | Low (Single VRR Command) |
| **Primary Class** | `AQUA` [python/ramulator/controller_plugin/aqua.py:13]() | `TWiCeIdeal` [python/ramulator/controller_plugin/t_wi_ce_ideal.py:13]() |

Sources: [python/ramulator/controller_plugin/aqua.py:1-21](), [python/ramulator/controller_plugin/t_wi_ce_ideal.py:1-18]()

---

