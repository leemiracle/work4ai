<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Dependency Graphs (DDG, CDG) · fetched 2026-11-16 -->

# Dependency Graphs (DDG, CDG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/__init__.py](angr/analyses/__init__.py)
- [angr/analyses/backward_slice.py](angr/analyses/backward_slice.py)
- [angr/analyses/binary_optimizer.py](angr/analyses/binary_optimizer.py)
- [angr/analyses/bindiff.py](angr/analyses/bindiff.py)
- [angr/analyses/boyscout.py](angr/analyses/boyscout.py)
- [angr/analyses/cdg.py](angr/analyses/cdg.py)
- [angr/analyses/datagraph_meta.py](angr/analyses/datagraph_meta.py)
- [angr/analyses/ddg.py](angr/analyses/ddg.py)
- [angr/analyses/reassembler.py](angr/analyses/reassembler.py)
- [angr/analyses/veritesting.py](angr/analyses/veritesting.py)
- [angr/analyses/vfg.py](angr/analyses/vfg.py)
- [angr/analyses/vsa_ddg.py](angr/analyses/vsa_ddg.py)
- [angr/annocfg.py](angr/annocfg.py)
- [angr/errors.py](angr/errors.py)

</details>



This page documents the Data Dependence Graph (`DDG`) and Control Dependence Graph (`CDG`) analyses in `angr`. These analyses track dependencies between program statements and blocks to support higher-level analyses such as backward slicing, binary optimization, and program understanding. For information about reaching definitions analysis, see [Reaching Definitions Analysis](#4.2.2). For information about backward slicing that uses these dependency graphs, see [Backward Slicing](#4.2.4).

## Overview

The `DDG` and `CDG` analyses construct graph representations of dependencies in a program:

- **Data Dependence Graph (`DDG`)**: Tracks data flow dependencies between statements. A node represents a variable definition at a specific code location, and edges represent def-use chains where one definition flows to another use (`[angr/analyses/ddg.py:463-481]()`).
- **Control Dependence Graph (`CDG`)**: Tracks control flow dependencies between basic blocks. An edge from block `A` to block `B` indicates that `B`'s execution depends on a control decision made in `A` (`[angr/analyses/cdg.py:13-16]()`).

Both analyses are typically used together by orchestration tools like `BackwardSlice` (`[angr/analyses/backward_slice.py:26-57]()`) to perform program slicing, optimization, and dependency tracking.

Sources: `[angr/analyses/ddg.py:1-50]()`, `[angr/analyses/cdg.py:1-16]`, `[angr/analyses/backward_slice.py:18-57]()`

---

## Data Dependence Graph (DDG)

### Purpose and Limitations

The `DDG` analysis provides a fast but unsound data dependence graph built directly from `CFG` analysis results. It is designed for speed rather than absolute soundness or accuracy:

> "This is a fast data dependence graph directly generated from our CFG analysis result. The only reason for its existence is the speed. There is zero guarantee for being sound or accurate." `[angr/analyses/ddg.py:463-467]()`

The `DDG` requires a `CFGEmulated` generated with specific configuration flags:
- `keep_state=True` to preserve input states (`[angr/analyses/ddg.py:491]()`).
- `state_add_options=angr.options.refs` to track memory, register, and temporary value accesses (`[angr/analyses/ddg.py:494]()`).

Sources: `[angr/analyses/ddg.py:463-498]()`

### Core Data Structures

The `DDG` analysis relies on several classes defined in `angr/analyses/ddg.py`:

| Class | Role / Description | Code Pointer |
|-------|--------------------|--------------|
| `ProgramVariable` | Wraps a `SimVariable` at a specific `CodeLocation` | `[angr/analyses/ddg.py:49-57]()` |
| `LiveDefinitions` | Collection of live definitions with tracking for register and memory maps | `[angr/analyses/ddg.py:100-103]()` |
| `DDGJob` | Worklist item containing a `CFGNode` and `call_depth` | `[angr/analyses/ddg.py:91-94]()` |
| `DDGView` | Query interface for accessing definitions and dependencies by address | `[angr/analyses/ddg.py:315-320]()` |

Title: DDG Code Entity Relationships
```mermaid
graph TB
    DDG["DDG"]
    PV["ProgramVariable"]
    LD["LiveDefinitions"]
    Job["DDGJob"]
    View["DDGView"]
    SV["SimVariable"]
    CL["CodeLocation"]
    RegMap["_register_map"]
    MemMap["_memory_map"]

    DDG -->|"uses"| PV
    DDG -->|"manages"| LD
    DDG -->|"processes"| Job
    DDG -->|"provides"| View
    
    PV -->|"wraps"| SV
    PV -->|"wraps"| CL
    
    LD -->|"tracks"| RegMap
    LD -->|"tracks"| MemMap
```
Sources: `[angr/analyses/ddg.py:49-115]()`, `[angr/analyses/ddg.py:315-320]`, `[angr/analyses/ddg.py:443-461]()`

### DDG Construction Algorithm

The `DDG` construction follows a worklist algorithm that traverses the CFG while tracking live definitions. It initializes the worklist with jobs for the entry points of the CFG (`[angr/analyses/ddg.py:532-544]()`).

Title: DDG Construction Flow
```mermaid
graph TD
    Init["_construct"]
    Pop["PopDDGJob"]
    Track["_track"]
    Handle["ActionHandlers"]
    Update["UpdateLiveDefinitions"]
    Propagate["PropagateSuccessors"]
    Empty{"WorklistEmpty"}
    Done["End"]

    Init --> Pop
    Pop --> Track
    Track --> Handle
    Handle --> Update
    Update --> Propagate
    Propagate --> Empty
    Empty -->|No| Pop
    Empty -->|Yes| Done
```

The core tracking happens in `_track()` (`[angr/analyses/ddg.py:682-702]()`), which inspects `recent_actions` in the `SimState` for register reads/writes and memory accesses (`[angr/analyses/ddg.py:854-884]()`).

Sources: `[angr/analyses/ddg.py:532-544]()`, `[angr/analyses/ddg.py:682-702]()`, `[angr/analyses/ddg.py:854-884]()`

### Dependency Types Tracked

The `DDG` tracks three primary categories of dependencies:
1. **Registers**: Tracked via `LiveDefinitions._register_map` (`[angr/analyses/ddg.py:114]()`).
2. **Memory**: Tracked via `LiveDefinitions._memory_map` (`[angr/analyses/ddg.py:113]()`).
3. **Temporary Variables**: Tracked within a single basic block via a local `_temp_variables` mapping (`[angr/analyses/ddg.py:693]()`).

The analysis maintains two distinct graph structures internally:
- `data_graph`: The full raw dependency graph (`[angr/analyses/ddg.py:505]()`).
- `simplified_data_graph`: A reduced version with transitive edges removed (`[angr/analyses/ddg.py:506]()`).

Sources: `[angr/analyses/ddg.py:113-115]()`, `[angr/analyses/ddg.py:505-506]`, `[angr/analyses/ddg.py:693]()`

---

## Control Dependence Graph (CDG)

### Purpose and Logic

The `CDG` analysis (`[angr/analyses/cdg.py:14-17]()`) represents control flow dependencies between basic blocks. A block `B` is control-dependent on block `A` if `A` contains a branch whose outcome determines whether `B` executes.

The implementation adapts the control dependence algorithm from Cytron et al. for computing Static Single Assignment (SSA) form (`[angr/analyses/cdg.py:84-93]()`).

Sources: `[angr/analyses/cdg.py:13-16]()`, `[angr/analyses/cdg.py:84-93]()`

### CDG Construction Algorithm

The construction workflow in `CDG._construct()` proceeds through several stages:
1. **CFG Pre-processing**: `_pre_process_cfg()` normalizes `Ijk_FakeRet` edges when normal return edges are absent (`[angr/analyses/cdg.py:119-132]()`).
2. **Post-Dominator Tree**: Constructed via the `PostDominators` utility (`[angr/analyses/cdg.py:149-155]()`).
3. **Reverse Dominance Frontier (RDF)**: Computed via `compute_dominance_frontier()` (`[angr/analyses/cdg.py:109]()`).
4. **Graph Population**: Adds edges `x -> y` for every node `y` in the RDF of `x` (`[angr/analyses/cdg.py:111-116]()`).

Title: CDG Construction Components
```mermaid
graph LR
    CFG["CFGEmulated"]
    Acyclic["_acyclic_cfg"]
    PDom["_post_dom"]
    RDF["ReverseDominanceFrontier"]
    CDGGraph["CDG._graph"]

    CFG -->|"_pre_process_cfg"| Acyclic
    Acyclic -->|"_pd_construct"| PDom
    PDom -->|"compute_dominance_frontier"| RDF
    RDF -->|"_construct"| CDGGraph
```
Sources: `[angr/analyses/cdg.py:104-119]()`, `[angr/analyses/cdg.py:122-135]`, `[angr/analyses/cdg.py:152-158]()`

### Query Interface

The `CDG` class provides methods to query dependencies:
- `get_dependants(run)`: Returns list of nodes control-dependent on `run` (`[angr/analyses/cdg.py:64-70]()`).
- `get_guardians(run)`: Returns list of nodes controlling the execution of `run` (`[angr/analyses/cdg.py:72-78]()`).

Sources: `[angr/analyses/cdg.py:58-80]()`

---

## Using Dependency Graphs

### Backward Slicing

The `BackwardSlice` analysis consumes both `DDG` and `CDG` to compute program slices (`[angr/analyses/backward_slice.py:26-37]()`).

```python
# Simplified dependency tracking in BackwardSlice
if self._ddg is not None and tainted_cl in self._ddg:
    predecessors = list(self._ddg.get_predecessors(tainted_cl))
    
for n in self._cfg.model.get_all_nodes(tainted_cl.block_addr):
    guardians = self._cdg.get_guardians(n)
```
Sources: `[angr/analyses/backward_slice.py:381-412]()`

### Binary Optimization

`BinaryOptimizer` utilizes the `DDG` to find optimization opportunities such as constant propagation and dead assignment elimination (`[angr/analyses/binary_optimizer.py:187-196]()`).

Sources: `[angr/analyses/binary_optimizer.py:21-96]()`, `[angr/analyses/binary_optimizer.py:187-196]()`

---

## Summary of Graph Types

| Graph | Implementation Class | Node Type | Edge Semantics |
|-------|----------------------|-----------|----------------|
| `DDG` | `angr.analyses.DDG` | `ProgramVariable` | Data flow (Register/Memory/Temporary) |
| `CDG` | `angr.analyses.CDG` | `CFGNode` | Control flow influence / branch dependence |

Sources: `[angr/analyses/ddg.py:443-461]()`, `[angr/analyses/cdg.py:13-16]()`

---

