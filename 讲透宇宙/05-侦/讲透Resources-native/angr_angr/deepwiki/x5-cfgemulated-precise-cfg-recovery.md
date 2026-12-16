<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page CFGEmulated: Precise CFG Recovery · fetched 2026-11-16 -->

# CFGEmulated: Precise CFG Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/cfg/cfg_base.py](angr/analyses/cfg/cfg_base.py)
- [angr/analyses/cfg/cfg_emulated.py](angr/analyses/cfg/cfg_emulated.py)
- [angr/analyses/cfg/cfg_fast.py](angr/analyses/cfg/cfg_fast.py)
- [angr/analyses/cfg/cfg_fast_soot.py](angr/analyses/cfg/cfg_fast_soot.py)
- [angr/knowledge_plugins/cfg/__init__.py](angr/knowledge_plugins/cfg/__init__.py)
- [angr/knowledge_plugins/cfg/cfg_manager.py](angr/knowledge_plugins/cfg/cfg_manager.py)
- [angr/knowledge_plugins/cfg/cfg_model.py](angr/knowledge_plugins/cfg/cfg_model.py)
- [angr/knowledge_plugins/cfg/cfg_node.py](angr/knowledge_plugins/cfg/cfg_node.py)
- [angr/knowledge_plugins/cfg/memory_data.py](angr/knowledge_plugins/cfg/memory_data.py)
- [angr/protos/cfg.proto](angr/protos/cfg.proto)
- [angr/utils/funcid.py](angr/utils/funcid.py)
- [tests/analyses/cfg/test_cfgfast.py](tests/analyses/cfg/test_cfgfast.py)
- [tests/knowledge_plugins/cfg/test_cfgenode_callsite_tuples.py](tests/knowledge_plugins/cfg/test_cfgenode_callsite_tuples.py)

</details>



## Purpose and Scope

`CFGEmulated` implements precise control-flow graph recovery through emulation-based analysis. Unlike `CFGFast`'s heuristic approach, `CFGEmulated` uses symbolic or concrete execution to follow program paths, providing higher accuracy at the cost of increased analysis time. This page covers `CFGEmulated`'s architecture, context sensitivity mechanisms, state management, and configuration options.

The analysis is defined in [angr/analyses/cfg/cfg_emulated.py:166-171]() and inherits from `ForwardAnalysis` and `CFGBase`.

Sources: [angr/analyses/cfg/cfg_emulated.py:166-173]()

---

## Overview

`CFGEmulated` recovers the control-flow graph by actually executing the program's basic blocks using angr's execution engines. This execution-driven approach enables:

- **Context-sensitive analysis**: Track execution context through function calls using configurable sensitivity levels [angr/analyses/cfg/cfg_emulated.py:176]().
- **Precise state tracking**: Maintain `SimState` objects to accurately model register and memory values [angr/analyses/cfg/cfg_emulated.py:182]().
- **Advanced indirect jump resolution**: Leverage symbolic execution to resolve complex indirect jumps [angr/analyses/cfg/cfg_emulated.py:186]().
- **Call stack modeling**: Maintain accurate call stacks for context-sensitive block identification via the `CallStack` plugin [angr/analyses/cfg/cfg_emulated.py:46]().

Sources: [angr/analyses/cfg/cfg_emulated.py:1-55](), [angr/analyses/cfg/cfg_emulated.py:166-190]()

---

## Architecture

### Class Hierarchy and Data Flow

The following diagram bridges the high-level analysis logic to the specific code entities responsible for state and context management.

**Diagram: CFGEmulated Code Entity Space**
```mermaid
graph TB
    subgraph "AnalysisCore"
        ForwardAnalysis["ForwardAnalysis"]
        CFGBase["CFGBase"]
        CFGEmulated["CFGEmulated"]
    end
    
    subgraph "ExecutionUnits"
        CFGJob["CFGJob"]
        PendingJob["PendingJob"]
        SimState["SimState"]
    end
    
    subgraph "DataModel"
        CFGENode["CFGENode"]
        BlockID["BlockID"]
        CallStack["CallStack"]
    end
    
    ForwardAnalysis --> CFGEmulated
    CFGBase --> CFGEmulated
    
    CFGEmulated -- "manages" --> CFGJob
    CFGJob -- "contains" --> SimState
    SimState -- "tracks context" --> CallStack
    
    CFGJob -- "generates" --> BlockID
    CFGEmulated -- "produces" --> CFGENode
    CFGENode -- "identified by" --> BlockID
```
Sources: [angr/analyses/cfg/cfg_emulated.py:64-106](), [angr/analyses/cfg/cfg_emulated.py:166-173](), [angr/knowledge_plugins/cfg/cfg_node.py:53-93]()

### Core Components

| Component | File Location | Responsibility |
|-----------|--------------|----------------|
| `CFGEmulated` | [angr/analyses/cfg/cfg_emulated.py:166]() | Main analysis class; orchestrates the emulation loop. |
| `CFGJob` | [angr/analyses/cfg/cfg_emulated.py:64]() | Represents a work unit; contains the `SimState` and current `BlockID`. |
| `PendingJob` | [angr/analyses/cfg/cfg_emulated.py:107]() | Stores state at a call site to be resumed when the callee returns. |
| `CFGENode` | [angr/knowledge_plugins/cfg/cfg_node.py:53]() | A context-sensitive node in the CFG model. |
| `BlockID` | [angr/knowledge_plugins/cfg/cfg_emulated.py:43]() | A unique key combining address and callstack hash. |

Sources: [angr/analyses/cfg/cfg_emulated.py:64-165](), [angr/analyses/cfg/cfg_emulated.py:166-173]()

---

## Context Sensitivity

### BlockID Generation

`CFGEmulated` uses `context_sensitivity_level` to distinguish different execution contexts for the same code location [angr/analyses/cfg/cfg_emulated.py:176](). This is implemented via `BlockID`.

**Diagram: Context-Sensitive BlockID Derivation**
```mermaid
graph TD
    SimState["SimStateCallstack"]
    CallStack["CallStackStackSuffix"]
    Addr["BlockAddressInt"]
    JumpKind["JumpKindBoring"]
    
    SimState -->|"extract"| CallStack
    CallStack -->|"suffix tuples"| BlockID["BlockIDInstance"]
    Addr --> BlockID
    JumpKind --> BlockID
    
    BlockID -->|"hash()"| CFGKey["UniqueKeyForCFGModel"]
```
Sources: [angr/analyses/cfg/cfg_emulated.py:90-97](), [angr/knowledge_plugins/cfg/cfg_node.py:99-105]()

---

## Job Processing Workflow

### Analysis Loop

The analysis follows a forward-traversal pattern managed by the `ForwardAnalysis` framework.

1.  **Initialization**: Jobs are created from the `starts` parameter (addresses or states) [angr/analyses/cfg/cfg_emulated.py:183]().
2.  **Job Selection**: `ForwardAnalysis` pops a `CFGJob` from the queue.
3.  **Execution**: The block at `job.addr` is executed using project success engines to generate `SimSuccessors` [angr/analyses/cfg/cfg_emulated.py:84]().
4.  **Successor Processing**:
    *   **Calls**: A `PendingJob` is created for the return site [angr/analyses/cfg/cfg_emulated.py:107]().
    *   **Returns**: The analysis looks for a matching `PendingJob` to continue execution at the caller's return site.
    *   **Indirect Jumps**: Resolved using symbolic execution or specialized `IndirectJumpResolvers` [angr/analyses/cfg/cfg_base.py:95-97]().

Sources: [angr/analyses/cfg/cfg_emulated.py:166-191](), [angr/analyses/cfg/cfg_base.py:83-125]()

---

## State Management and Storage

### Spilling and Persistence

Because `CFGEmulated` generates a large number of context-sensitive nodes, it utilizes a "spilling" mechanism to manage memory.

**Diagram: CFG Storage and Spilling Logic**
```mermaid
graph LR
    subgraph "MemorySpace"
        LRU["SpillingCFGNodeDict"]
        ActiveNodes["InMemoryCFGNodes"]
    end
    
    subgraph "DiskSpace"
        RTDB["RuntimeDb"]
        SpilledNodes["SerializedProtobufNodes"]
    end
    
    CFGModel["CFGModel"] -- "owns" --> SpillingCFG["SpillingCFG"]
    SpillingCFG -- "uses" --> LRU
    
    LRU -- "evict" --> RTDB
    RTDB -- "load" --> LRU
    RTDB -- "persist" --> SpilledNodes
```
Sources: [angr/knowledge_plugins/cfg/cfg_model.py:82-101](), [angr/knowledge_plugins/cfg/spilling_cfg.py:39-76]()

### Configuration Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `context_sensitivity_level` | `int` | Depth of the callstack to include in `BlockID` [angr/analyses/cfg/cfg_emulated.py:176](). |
| `keep_state` | `bool` | If True, stores the `SimState` in each `CFGENode` [angr/analyses/cfg/cfg_emulated.py:184](). |
| `indirect_jump_target_limit` | `int` | Maximum indirect jump targets to be recovered [angr/analyses/cfg/cfg_emulated.py:185](). |
| `resolve_indirect_jumps` | `bool` | Whether to try to resolve indirect jumps [angr/analyses/cfg/cfg_emulated.py:186](). |

Sources: [angr/analyses/cfg/cfg_emulated.py:174-190]()

---

## Indirect Jump Resolution

`CFGEmulated` resolves indirect jumps by evaluating the symbolic IP (Instruction Pointer) of the `SimState`. If the IP is symbolic, it uses solver evaluation methods to find possible targets, respecting the `indirect_jump_target_limit` [angr/analyses/cfg/cfg_base.py:97]().

It also utilizes the `IndirectJumpResolver` architecture defined in `cfg_base.py` [angr/analyses/cfg/cfg_base.py:54]().

Sources: [angr/analyses/cfg/cfg_emulated.py:185-190](), [angr/analyses/cfg/cfg_base.py:54-118]()

---

## Data Model: CFGENode

The `CFGENode` is the primary output unit of `CFGEmulated`. Unlike the standard `CFGNode`, it tracks:
- `callstack_key`: The specific call context [angr/protos/cfg.proto:45]().
- `input_state`: The `SimState` before the block was executed (if `keep_state` is enabled).
- `looping_times`: How many times this specific context has been encountered [angr/protos/cfg.proto:47]().

Sources: [angr/knowledge_plugins/cfg/cfg_node.py:53-93](), [angr/protos/cfg.proto:43-52]()

---

