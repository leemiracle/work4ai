<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page CFGFast: Fast CFG Recovery · fetched 2026-11-16 -->

# CFGFast: Fast CFG Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/cfg/cfb.py](angr/analyses/cfg/cfb.py)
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
- [tests/analyses/cfg/test_cfgfast_resume.py](tests/analyses/cfg/test_cfgfast_resume.py)
- [tests/analyses/test_cfb.py](tests/analyses/test_cfb.py)
- [tests/knowledge_plugins/cfg/test_cfgenode_callsite_tuples.py](tests/knowledge_plugins/cfg/test_cfgenode_callsite_tuples.py)

</details>



CFGFast (`angr.analyses.cfg.cfg_fast.CFGFast`) is angr's heuristic-based control flow graph recovery analysis. Unlike `CFGEmulated` (see [4.1.2]()), which uses symbolic execution to precisely track program state, `CFGFast` employs lightweight static analysis techniques combined with heuristics to quickly recover the control flow graph of a binary. This approach sacrifices path sensitivity and constraint solving precision for significant speed improvements, making it ideal for large binaries, firmware blobs, and rapid initial reconnaissance.

`CFGFast` performs function identification through symbol analysis, function prologue scanning, and exception handler metadata parsing, then constructs a CFG by disassembling blocks via VEX or Capstone and analyzing control flow transitions. 

For information about the underlying CFG data structures and caching mechanisms, see [4.1.5](). For details on how functions are represented and managed, see [4.1.3]().

## Overview

`CFGFast` operates in two main phases: **active scanning** and **passive scanning** [angr/analyses/cfg/cfg_fast.py:588-884](). During active scanning, `CFGFast` starts from known entry points (symbols, function prologues, program entry points, exception handlers) stored in `PendingJobs` (`angr.analyses.cfg.cfg_fast.PendingJobs`) and follows control flow transitions by processing `CFGJob` instances (`angr.analyses.cfg.cfg_fast.CFGJob`). During passive scanning, it scans remaining executable memory regions to identify code blocks that were missed by active scanning.

Title: CFGFast High-Level Execution Flow and Code Entities
```mermaid
graph TB
    Init["_pre_analysis()"]
    ActiveScan["Active Scanning Phase (_analyze)"]
    PassiveScan["Passive Scanning Phase"]
    PostProcess["Post-Processing"]
    
    Init --> ActiveScan
    ActiveScan --> PassiveScan
    PassiveScan --> PostProcess
    
    subgraph "Code Entity Space"
        CFGFastClass["CFGFast (angr/analyses/cfg/cfg_fast.py)"]
        CFGJobClass["CFGJob (angr/analyses/cfg/cfg_fast.py)"]
        PendingJobsClass["PendingJobs (angr/analyses/cfg/cfg_fast.py)"]
        CFGModelClass["CFGModel (angr/knowledge_plugins/cfg/cfg_model.py)"]
        SpillingCFGClass["SpillingCFG (angr/knowledge_plugins/cfg/spilling_cfg.py)"]
    end
    
    CFGFastClass -->|creates| CFGJobClass
    CFGFastClass -->|manages| PendingJobsClass
    CFGFastClass -->|writes to| CFGModelClass
    CFGModelClass -->|stores graph in| SpillingCFGClass
```
Sources: [angr/analyses/cfg/cfg_fast.py:588-884](), [angr/analyses/cfg/cfg_fast.py:187-284](), [angr/knowledge_plugins/cfg/cfg_model.py:66-102]()

## Key Components

### CFGJob

The `CFGJob` class represents a single unit of work during CFG recovery. Each job corresponds to a basic block or continuation target that needs to be analyzed at a specific address within a function context.

**CFGJob Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `addr` | `int` or `SootAddressDescriptor` | Address of the block to analyze |
| `func_addr` | `int` or `SootMethodDescriptor` | Address of the containing function |
| `jumpkind` | `str` | Type of jump that led to this block (`Ijk_Boring`, `Ijk_Call`, etc.) |
| `job_type` | `CFGJobType` | Type of work (`NORMAL`, `FUNCTION_PROLOGUE`, `COMPLETE_SCANNING`, etc.) |
| `ret_target` | `int` or `None` | Return address for function calls |
| `src_node` | `CFGNode` or `None` | Source `CFGNode` (`angr.knowledge_plugins.cfg.CFGNode`) that created this job |
| `returning_source` | `int` or `None` | Function address for pending returns |

Sources: [angr/analyses/cfg/cfg_fast.py:428-545](), [angr/analyses/cfg/cfg_fast.py:286-421]()

### PendingJobs

The `PendingJobs` class manages jobs waiting for a called function to complete its analysis. When `CFGFast` encounters a function call, it creates a job for the call target and a pending job for the return site. The pending job is processed only after the called function's return status is resolved.

**Key Methods:**
- `add_job(job)`: Adds a job to the pending set [angr/analyses/cfg/cfg_fast.py:182-187]().
- `pop_job(returning=True)`: Retrieves a job, prioritizing returning functions [angr/analyses/cfg/cfg_fast.py:189-217]().
- `cleanup()`: Removes pending jobs for non-returning functions [angr/analyses/cfg/cfg_fast.py:219-284]().

Sources: [angr/analyses/cfg/cfg_fast.py:147-284]()

### Function Edges

Function edges describe transitions in a function's control flow graph. `CFGFast` uses these edge descriptors to defer graph updates until after a job completes:
- `FunctionTransitionEdge`: Normal intra-procedural control flow.
- `FunctionCallEdge`: Inter-procedural call transition.
- `FunctionFakeRetEdge`: Fall-through path after a call instruction.
- `FunctionReturnEdge`: Return transition from callee to caller.

Sources: [angr/analyses/cfg/cfg_fast.py:291-421]()

## CFG Recovery Workflow

### Pre-Analysis Initialization

Before recovery begins, `CFGFast._pre_analysis()` initializes internal structures, loads function addresses from symbols, exception frames, and prologues [angr/analyses/cfg/cfg_fast.py:1003-1226]().

Title: CFGFast Initialization & Job Dispatch Flow
```mermaid
graph TB
    PreAnalysis["CFGFast._pre_analysis()"]
    InitCFG["_initialize_cfg()"]
    LoadSyms["_load_func_addrs_from_symbols()"]
    LoadEH["_load_func_addrs_from_eh_frame()"]
    ScanPro["_function_prologue_scanning()"]
    QueueJobs["Insert initial CFGJob objects"]
    
    PreAnalysis --> InitCFG
    InitCFG --> LoadSyms
    LoadSyms --> LoadEH
    LoadEH --> ScanPro
    ScanPro --> QueueJobs
```
Sources: [angr/analyses/cfg/cfg_fast.py:1003-1226]()

### Active Scanning & Block Analysis

Active scanning processes jobs from the queue inside `_analyze()` [angr/analyses/cfg/cfg_fast.py:2315-2596](). It lifts basic blocks using `_lift()` and analyzes successors using `_scan_block()`.

Title: Block Lifting and Successor Analysis
```mermaid
graph TB
    PopJob["PendingJobs.pop_job()"]
    LiftBlock["CFGFast._lift()"]
    CreateNode["CFGFast._create_cfgnode()"]
    ScanBlock["CFGFast._scan_block()"]
    AddSuccessors["Add successors to SpillingCFG"]
    
    PopJob --> LiftBlock
    LiftBlock --> CreateNode
    CreateNode --> ScanBlock
    ScanBlock --> AddSuccessors
```
Sources: [angr/analyses/cfg/cfg_fast.py:2315-2596](), [angr/analyses/cfg/cfg_fast.py:3120-3440]()

### Indirect Jump Resolution

When an indirect jump is encountered, `CFGFast` records it in `self.jump_tables` and invokes resolvers such as `JumpTableResolver` [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py]() to recover targets [angr/analyses/cfg/cfg_fast.py:4430-4713]().

Sources: [angr/analyses/cfg/cfg_fast.py:4430-4713](), [angr/analyses/cfg/cfg_base.py:160-185]()

## Function Identification Strategies

`CFGFast` employs multiple strategies to identify function boundaries:
- **Symbol-Based Identification**: Extracts function entry points from binary symbol tables via `_load_func_addrs_from_symbols()` [angr/analyses/cfg/cfg_base.py:876-970]().
- **Function Prologue Scanning**: Scans executable regions for architectural prologue byte sequences (e.g., `push rbp; mov rbp, rsp`) via `_function_prologue_scanning()` [angr/analyses/cfg/cfg_fast.py:1456-1636]().
- **Exception Handler Identification**: Parses `.eh_frame` or PE exception directories via `_load_func_addrs_from_eh_frame()` [angr/analyses/cfg/cfg_base.py:972-1076]().

Sources: [angr/analyses/cfg/cfg_base.py:876-1076](), [angr/analyses/cfg/cfg_fast.py:1456-1636]()

## Configuration Options

Key configuration parameters for `CFGFast`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `symbols` | `bool` | `True` | Use symbol table for function identification [angr/analyses/cfg/cfg_fast.py:613](). |
| `function_prologues` | `bool` | `True` | Scan for function prologues [angr/analyses/cfg/cfg_fast.py:614](). |
| `resolve_indirect_jumps` | `bool` | `True` | Enable indirect jump resolution [angr/analyses/cfg/cfg_fast.py:623](). |
| `force_complete_scan` | `bool` | `False` | Perform complete binary scan [angr/analyses/cfg/cfg_fast.py:617](). |
| `normalize` | `bool` | `False` | Normalize CFG and function graphs [angr/analyses/cfg/cfg_fast.py:611](). |
| `data_references` | `bool` | `False` | Collect data references from instructions [angr/analyses/cfg/cfg_fast.py:625](). |

Sources: [angr/analyses/cfg/cfg_fast.py:588-702]()

## Implementation Details: Spilling and Persistence

To manage memory during analysis of large binaries, `CFGFast` relies on `SpillingCFG` (`angr.knowledge_plugins.cfg.SpillingCFG`) [angr/knowledge_plugins/cfg/spilling_cfg.py:25-31](). 
- Nodes are stored in `SpillingCFGNodeDict`, maintaining an in-memory LRU cache.
- When cache limits are exceeded, nodes are serialized into Protocol Buffer messages defined in `angr/protos/cfg.proto` and spilled to an LMDB-backed runtime database (`rtdb`).

Sources: [angr/knowledge_plugins/cfg/spilling_cfg.py:1-200](), [angr/knowledge_plugins/cfg/cfg_model.py:66-102](), [angr/protos/cfg.proto:27-41]()

---

