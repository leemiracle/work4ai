<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · extra page BlockHammer Plugin · fetched 2026-11-22 -->

# BlockHammer Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller/block_hammer.py](python/ramulator/controller/block_hammer.py)

</details>



## Purpose and Scope

The BlockHammer plugin implements a RowHammer defense mechanism that detects potential RowHammer attacks through statistical monitoring and mitigates them via request throttling. BlockHammer uses Bloom filters to track row activation patterns, history buffers to identify recently activated rows, and an attack throttler to dynamically limit memory requests from cores exhibiting RowHammer-like behavior. This plugin integrates with the BHO3 frontend's Last-Level Cache (LLC) to enforce throttling through MSHR (Miss Status Holding Register) restrictions.

The plugin is defined as a C++ implementation and exposed to the Ramulator2 Python DSL for configuration.

**Sources:** [python/ramulator/controller/block_hammer.py:1-37](), [src/ramulator/controller/impl/blockhammer_controller.cpp:1-253]()

## Architecture Overview

### Class Structure

```mermaid
classDiagram
    class IControllerPlugin {
        <<interface>>
        +init()
        +setup(frontend, memory_system)
        +update(request_found, req_it)
    }
    
    class Implementation {
        <<base>>
    }
    
    class IBlockHammer {
        <<interface>>
        +is_act_safe(Request&) bool
    }
    
    class BlockHammer {
        -IDRAM* m_dram
        -BHO3LLC* m_llc
        -vector~BaseFilter*~ m_filters
        -vector~HistoryBuffer*~ m_histbufs
        -AttackThrottler* m_attack_throttler
        -unordered_set~int~ m_blacklisted_rows
        +init()
        +setup(frontend, memory_system)
        +update(request_found, req_it)
        +is_act_safe(Request&) bool
        -get_bank_filter(Request&) BaseFilter*
    }
    
    class UnifiedBloomFilter~BaseFilter~ {
        -vector~SubFilter*~ m_sub_filters
        -int m_len_epoch_clk
        -BHO3LLC* m_llc
        +insert(elem_t)
        +test(elem_t) bool
        +reset()
        +update()
    }
    
    class CountingBloomFilter~SubFilter~ {
        -int m_num_counters
        -int m_ctr_thresh
        -bool m_saturate
        -vector~bloom_hash_fn~ m_hash_fns
        +insert(elem_t)
        +test(elem_t) bool
        +reset()
    }
    
    class HistoryBuffer {
        -int m_size
        -int m_max_freq
        +insert(elem_t)
        +search(elem_t) bool
        +update()
    }
    
    class AttackThrottler {
        -BHO3LLC* m_llc
        -int m_n_rh
        -int m_n_bl
        +insert(thread_id, bank_id)
        +get_rhli(thread_id, bank_id) float
        +update()
    }
    
    IControllerPlugin <|.. BlockHammer
    Implementation <|-- BlockHammer
    IBlockHammer <|.. BlockHammer
    BlockHammer --> UnifiedBloomFilter : "m_filters"
    BlockHammer --> HistoryBuffer : "m_histbufs"
    BlockHammer --> AttackThrottler : "m_attack_throttler"
    UnifiedBloomFilter --> CountingBloomFilter : "m_filters"
    BlockHammer --> BHO3LLC : "m_llc"
```

**Diagram: BlockHammer Class Hierarchy and Component Relationships**

The `BlockHammer` class implements three interfaces: `IControllerPlugin` for integration with the controller plugin system [src/ramulator/controller/impl/blockhammer_controller.cpp:29-30](), `Implementation` for factory registration, and `IBlockHammer` for specialized controller queries [src/ramulator/controller/impl/blockhammer_controller.h:8-11](). It orchestrates three main detection components: Bloom filters for tracking activation patterns, history buffers for identifying recent activations, and an attack throttler for calculating and enforcing throttling policies [src/ramulator/controller/impl/blockhammer_controller.cpp:54-60]().

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:29-60](), [src/ramulator/controller/impl/blockhammer_controller.h:8-11]()

## Core Components

### Bloom Filter Hierarchy

BlockHammer uses a two-level Bloom filter structure:

| Filter Type | Scope | Purpose |
|-------------|-------|---------|
| `CountingBloomFilter` (SubFilter) | Per epoch within a bank | Counts row activations using multiple hash functions [src/ramulator/controller/impl/blockhammer_util.h:25-70]() |
| `UnifiedBloomFilter` (BaseFilter) | Per bank | Manages multiple sub-filters and handles epoch rotation [src/ramulator/controller/impl/blockhammer_util.h:73-118]() |

```mermaid
graph TB
    subgraph "Per-Bank Filter Structure"
        BaseFilter["UnifiedBloomFilter<br/>(BaseFilter)"]
        
        SubFilter0["CountingBloomFilter<br/>Epoch 0"]
        SubFilter1["CountingBloomFilter<br/>Epoch 1"]
        SubFilterN["CountingBloomFilter<br/>Epoch N-1"]
        
        BaseFilter --> SubFilter0
        BaseFilter --> SubFilter1
        BaseFilter --> SubFilterN
    end
    
    subgraph "CountingBloomFilter Internals"
        HashFns["Hash Functions<br/>(m_hash_functions)"]
        Counters["Counter Array<br/>(m_counters)"]
        Threshold["Threshold Check<br/>(m_ctr_thresh)"]
        
        HashFns --> Counters
        Counters --> Threshold
    end
    
    RowActivation["Row Activation"] --> BaseFilter
    BaseFilter --> HashFns
    Threshold --> DetectionSignal["Detection Signal"]
```

**Diagram: Bloom Filter Structure**

Each bank in the DRAM system has one `UnifiedBloomFilter` containing `bf_num_filters` (default: 2) `CountingBloomFilter` instances [src/ramulator/controller/impl/blockhammer_controller.cpp:146-156](). When a row is activated, all hash functions map the row address to counter positions, incrementing each [src/ramulator/controller/impl/blockhammer_util.h:42-49](). When all counters for a row exceed `m_ctr_thresh`, the row is flagged as potentially hammered [src/ramulator/controller/impl/blockhammer_util.h:51-58]().

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:146-156](), [src/ramulator/controller/impl/blockhammer_util.h:25-118]()

### History Buffer

Each rank has a dedicated `HistoryBuffer` that tracks recently activated rows to distinguish between legitimate high-frequency accesses and potential RowHammer attacks [src/ramulator/controller/impl/blockhammer_controller.cpp:160-162]().

```mermaid
graph LR
    subgraph "History Buffer Per Rank"
        Queue["Circular Queue<br/>history (vector)"]
        FreqMap["Frequency Map<br/>elem_counter (unordered_map)"]
        
        Queue --> FreqMap
    end
    
    RowAddr["Row Address"] -->|insert| Queue
    Query["is_row_recent?"] -->|search| FreqMap
    TimeAdvance["Clock Tick"] -->|update| Queue
    
    FreqMap --> Result["true/false"]
```

**Diagram: History Buffer Operation**

The history buffer size (`m_bf_hist_size`) is calculated based on timing parameters [src/ramulator/controller/impl/blockhammer_controller.cpp:125-133]():

```cpp
float tDelay = (m_bf_len_epoch - (m_bf_ctr_thresh * m_bf_trc));
tDelay /= ((float) (m_bf_len_epoch / m_bf_trefw) * m_bf_num_rh - m_bf_ctr_thresh);
m_bf_hist_size = tDelay / ((float) m_dram->m_timing_vals("tCK_ps") / 1000.0f);
```

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:125-133](), [src/ramulator/controller/impl/blockhammer_util.h:121-173]()

### Attack Throttler

The `AttackThrottler` component manages per-core, per-bank statistics and calculates the RowHammer Likelihood Index (RHLI) [src/ramulator/controller/impl/blockhammer_throttler.h:7-70]().

```mermaid
graph TB
    Activation["Row Activation<br/>Detected in Filter + History"] --> Tracker["AttackThrottler::insert<br/>(m_act_counters)"]
    
    Tracker --> RHLI["Calculate RHLI<br/>get_rhli()"]
    
    RHLI --> Blacklist["BHO3LLC::add_blacklist()"]
    RHLI --> MSHRLimit["BHO3LLC::set_blacklist_max_mshrs()"]
    
    MSHRLimit --> Throttle["Reduced MSHR Count<br/>= num_mshr * (1 - rhli)"]
```

**Diagram: Attack Throttler Flow**

When a row activation triggers both the Bloom filter threshold and appears in the history buffer, the attack throttler updates statistics for that core and bank [src/ramulator/controller/impl/blockhammer_controller.cpp:227-233](). It calculates RHLI and uses it to proportionally reduce the core's available MSHRs in the LLC [src/ramulator/controller/impl/blockhammer_throttler.h:51]().

**Sources:** [src/ramulator/controller/impl/blockhammer_throttler.h:7-70](), [src/ramulator/controller/impl/blockhammer_controller.cpp:227-233]()

## Configuration Parameters

BlockHammer configuration is exposed via the Python DSL in `python/ramulator/controller/block_hammer.py` [python/ramulator/controller/block_hammer.py:13-37]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `bf_num_filters` | int | 2 | Number of sub-filters per bank |
| `bf_len_epoch` | int | 64000000 | Epoch length in nanoseconds |
| `bf_ctr_count` | int | 1024 | Number of counters per filter |
| `bf_ctr_thresh` | int | 128 | Threshold for detection |
| `bf_ctr_saturate` | bool | False | Whether counters saturate at max |
| `bf_num_hashes` | int | 4 | Number of hash functions |
| `bf_num_rh` | int | 16384 | Number of RowHammer activations threshold |
| `bf_trefw` | int | 64000000 | tREFW timing in nanoseconds |
| `bf_trc` | int | 75 | tRC timing in nanoseconds |
| `bf_hist_max_freq` | int | 1 | Maximum frequency in history buffer |
| `debug` | bool | False | Enable debug output |

**Sources:** [python/ramulator/controller/block_hammer.py:13-37](), [src/ramulator/controller/impl/blockhammer_controller.cpp:89-101]()

## Setup and Initialization

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Config as Python DSL
    participant Factory as Factory System
    participant BH as BlockHammer Plugin
    participant Ctrl as IDRAMController
    participant DRAM as IDRAM Model
    participant Frontend as BHO3 Frontend
    participant LLC as BHO3LLC
    
    Config->>Factory: Instantiate BlockHammer
    Factory->>BH: init()
    BH->>BH: Load parameters from ConfigNode
    
    Factory->>BH: setup(frontend, memory_system)
    BH->>Frontend: static_cast to BHO3*
    BH->>Frontend: get_llc()
    Frontend-->>BH: return BHO3LLC*
    
    BH->>Ctrl: cast_parent<IDRAMController>()
    BH->>Ctrl: get m_dram
    Ctrl-->>BH: return IDRAM*
    
    BH->>DRAM: Query levels (rank, bank, row)
    DRAM-->>BH: Level IDs
    
    BH->>BH: Calculate m_bf_hist_size
    BH->>BH: Create bloom_hash_fn vector
    
    loop Per Bank
        BH->>BH: Create SubFilters & BaseFilter
    end
    
    loop Per Rank
        BH->>BH: Create HistoryBuffer
    end
    
    BH->>BH: Create AttackThrottler
    BH->>LLC: get_mshrs_per_core()
```

**Diagram: BlockHammer Setup Sequence**

During `setup()`, BlockHammer retrieves references to the BHO3 frontend, LLC, controller, and DRAM model [src/ramulator/controller/impl/blockhammer_controller.cpp:103-121](). It queries the DRAM hierarchy and timing values to calculate internal parameters like `m_bf_hist_size` [src/ramulator/controller/impl/blockhammer_controller.cpp:123-133]().

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:103-186]()

### Bank Filter Addressing

The `get_bank_filter()` method maps requests to their corresponding bank filters using the DRAM hierarchy levels [src/ramulator/controller/impl/blockhammer_controller.cpp:78-86]().

```mermaid
graph TB
    Request["Request<br/>addr_vec[]"] --> Extract["Extract Address Components"]
    
    Extract --> Rank["addr_vec[m_rank_level]"]
    Extract --> BankGroup["addr_vec[m_bank_group_level]"]
    Extract --> Bank["addr_vec[m_bank_level]"]
    
    Rank --> FlatID["Calculate Flat Bank ID"]
    BankGroup --> FlatID
    Bank --> FlatID
    
    FlatID --> Formula["flat_bank_id = ..."]
    Formula --> Index["Index into m_filters[]"]
    Index --> Filter["Return BaseFilter*"]
```

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:78-86]()

## Runtime Operation

### Update Cycle

Every controller tick, the `update()` function advances the state of all components [src/ramulator/controller/impl/blockhammer_controller.cpp:188-235]().

```mermaid
flowchart TD
    Start["update(request_found, req_it)"] --> IncClock["m_clk++"]
    
    IncClock --> UpdateHist["Update History Buffers<br/>m_histbufs[i]->update()"]
    UpdateHist --> UpdateFilters["Update Bloom Filters<br/>m_filters[i]->update()"]
    UpdateFilters --> UpdateThrottler["Update Attack Throttler<br/>m_attack_throttler->update()"]
    
    UpdateThrottler --> CheckReq{"request_found?"}
    CheckReq -->|Yes| CheckOpening{"is_opening?"}
    CheckOpening -->|Yes| ExtractAddr["Extract rank, row, bank"]
    
    ExtractAddr --> InsertHist["m_histbufs[rank]->insert(row)"]
    InsertHist --> InsertFilter["get_bank_filter(req)->insert(row)"]
    
    InsertFilter --> TestFilter{"filter->test(row)?"}
    TestFilter -->|Yes| ThrottlerInsert["m_attack_throttler->insert()"]
    
    ThrottlerInsert --> GetRHLI["rhli = get_rhli()"]
    GetRHLI --> AddBlacklist["m_llc->add_blacklist()"]
    AddBlacklist --> SetLimit["m_llc->set_blacklist_max_mshrs()"]
```

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:188-235](), [src/ramulator/controller/impl/blockhammer_util.h:87-94](), [src/ramulator/controller/impl/blockhammer_util.h:156-165]()

### Safety Check Interface

BlockHammer implements `is_act_safe()` to provide row-level safety information to the controller [src/ramulator/controller/impl/blockhammer_controller.cpp:237-249]().

```cpp
bool is_act_safe(Request& req) override {
  if (m_dram->m_commands(req.command).is_opening && m_dram->m_commands(req.command).is_row) {
    int row_addr = req.addr_vec[m_row_level];
    int rank_idx = req.addr_vec[m_rank_level];
    BaseFilter* filter = get_bank_filter(req);
    bool filter_test = filter->test(row_addr);
    bool histbuf_search = m_histbufs[rank_idx]->search(row_addr);
    return !filter_test || !histbuf_search;
  }
  return true;
}
```

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:237-249](), [src/ramulator/controller/impl/blockhammer_controller.h:10]()

## Integration with BHO3 Frontend

BlockHammer controls request flow at the LLC level using the `BHO3LLC` interface. When a core is identified as a potential attacker, BlockHammer applies throttling by reducing the core's available MSHRs [src/ramulator/controller/impl/blockhammer_controller.cpp:231-232]().

The MSHR limit is calculated in `AttackThrottler::get_rhli()` [src/ramulator/controller/impl/blockhammer_throttler.h:42-53]():
```cpp
float rhli = (float) counter_map[key] / (m_n_rh * (float) m_t_cbf / m_t_refw - m_n_bl);
```
This value is then used to set the MSHR limit: `m_num_mshr_per_core * (1 - rhli)` [src/ramulator/controller/impl/blockhammer_controller.cpp:232]().

**Sources:** [src/ramulator/controller/impl/blockhammer_controller.cpp:104-121](), [src/ramulator/controller/impl/blockhammer_throttler.h:42-53]()

---

