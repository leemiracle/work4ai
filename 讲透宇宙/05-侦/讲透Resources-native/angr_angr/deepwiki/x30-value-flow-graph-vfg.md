<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Value Flow Graph (VFG) · fetched 2026-11-16 -->

# Value Flow Graph (VFG)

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



The Value Flow Graph (VFG) is an inter-procedural static analysis that performs abstract interpretation to compute invariants at the beginning and end of basic blocks. It builds a graph where nodes represent program points with associated abstract states, and edges represent control flow transitions. VFG uses widening and narrowing techniques to reach fixpoints in the presence of loops.

For control flow graph recovery without abstract interpretation, see [Control Flow Graph (CFG) Analysis](#4.1). For data dependency analysis built on top of VFG, see [Reaching Definitions Analysis](#4.2.2) and [Dependency Graphs (DDG, CDG)](#4.2.3).

## Purpose and Scope

VFG performs context-sensitive, inter-procedural abstract interpretation to:

- Compute abstract states at each program point.
- Track value flow through function calls and returns.
- Apply widening at loop headers to ensure termination.
- Merge states at control flow join points.
- Support configurable context sensitivity levels (0 to ∞).

The analysis is implemented in `angr/analyses/vfg.py` [angr/analyses/vfg.py:41-41]() and integrates with angr's symbolic execution infrastructure to propagate abstract values through basic blocks.

Sources: [angr/analyses/vfg.py:41-231]()

## Core Architecture

### VFG Components

The VFG architecture relies on a task-based system to manage the complexity of inter-procedural analysis.

Title: VFG Architecture and Data Flow
```mermaid
graph TB
    VFG["VFG<br/>(angr.analyses.vfg.VFG)"]
    VFGJob["VFGJob<br/>(angr.analyses.vfg.VFGJob)"]
    VFGNode["VFGNode<br/>(angr.analyses.vfg.VFGNode)"]
    PendingJob["PendingJob<br/>(angr.analyses.vfg.PendingJob)"]
    
    subgraph "Task Management"
        FunctionAnalysis["FunctionAnalysis<br/>(angr.analyses.vfg.FunctionAnalysis)"]
        CallAnalysis["CallAnalysis<br/>(angr.analyses.vfg.CallAnalysis)"]
        TaskStack["_task_stack<br/>(list[AnalysisTask])"]
    end
    
    subgraph "State Storage"
        Nodes["_nodes<br/>(dict[BlockID, VFGNode])"]
        FuncInitStates["_function_initial_states<br/>(defaultdict)"]
        FuncFinalStates["_function_final_states<br/>(defaultdict)"]
        PendingReturns["_pending_returns<br/>(dict[BlockID, PendingJob])"]
    end
    
    VFG --> VFGJob
    VFG --> VFGNode
    VFG --> TaskStack
    VFG --> Nodes
    
    TaskStack --> FunctionAnalysis
    TaskStack --> CallAnalysis
    
    VFGJob --> VFGNode
    VFGJob --> FunctionAnalysis
    
    VFGNode --> FuncInitStates
    VFGNode --> FuncFinalStates
    
    PendingJob --> PendingReturns
```
Sources: [angr/analyses/vfg.py:43-122](), [angr/analyses/vfg.py:124-221](), [angr/analyses/vfg.py:223-231]()

### Key Classes

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `VFG` | Main analysis class, inherits from `ForwardAnalysis` [angr/analyses/vfg.py:13-15]() | `_nodes`, `_task_stack`, `_cfg`, `graph` |
| `VFGJob` | Job descriptor containing local variables for analysis [angr/analyses/vfg.py:43-46]() | `state`, `vfg_node`, `call_stack_suffix`, `sim_successors` |
| `VFGNode` | Descriptor of nodes in the Value-Flow Graph [angr/analyses/vfg.py:223-226]() | `addr`, `key`, `state`, `all_states`, `final_states` |
| `FunctionAnalysis` | Task to analyze a function and generate fix-point states [angr/analyses/vfg.py:137-140]() | `function_address`, `return_address`, `jobs` |
| `CallAnalysis` | Task to analyze a call and merge final states of callees [angr/analyses/vfg.py:165-170]() | `address`, `function_analysis_tasks`, `skipped`, `_final_jobs` |
| `PendingJob` | Describes a job deferred during analysis [angr/analyses/vfg.py:93-96]() | `block_id`, `state`, `call_stack`, `src_block_id` |

Sources: [angr/analyses/vfg.py:13-231]()

## Analysis Workflow

### Overall Pipeline

The analysis follows the `ForwardAnalysis` pattern, processing jobs until a fixpoint is reached or the queue is exhausted.

Title: VFG Execution Pipeline
```mermaid
graph TB
    Start["VFG.__init__()"]
    PreAnalysis["_pre_analysis()<br/>Initialize CFG, state, task stack"]
    
    subgraph "ForwardAnalysis Loop"
        PopJob["Pop job from queue"]
        PreJobHandling["_pre_job_handling()<br/>Validate, execute block"]
        GetSuccessors["_get_successors()<br/>Extract flat successors"]
        HandleSuccessor["_handle_successor()<br/>For each successor"]
        PostJobHandling["_post_job_handling()<br/>Manage task stack"]
    end
    
    MergeOrWiden{"Merge/Widen<br/>Required?"}
    MergeJobs["_merge_jobs()"]
    WidenJobs["_widen_jobs()"]
    CreateNewJobs["_create_new_jobs()"]
    
    JobQueueEmpty{"Job Queue<br/>Empty?"}
    JobQueueEmptyHandler["_job_queue_empty()<br/>Process pending returns"]
    
    PostAnalysis["_post_analysis()"]
    Done["Analysis Complete"]
    
    Start --> PreAnalysis
    PreAnalysis --> PopJob
    PopJob --> PreJobHandling
    PreJobHandling --> GetSuccessors
    GetSuccessors --> HandleSuccessor
    HandleSuccessor --> MergeOrWiden
    
    MergeOrWiden -->|"Yes"| MergeJobs
    MergeOrWiden -->|"Widen"| WidenJobs
    MergeOrWiden -->|"No"| CreateNewJobs
    
    MergeJobs --> PostJobHandling
    WidenJobs --> PostJobHandling
    CreateNewJobs --> PostJobHandling
    
    PostJobHandling --> JobQueueEmpty
    JobQueueEmpty -->|"Yes"| JobQueueEmptyHandler
    JobQueueEmpty -->|"No"| PopJob
    
    JobQueueEmptyHandler --> PopJob
    JobQueueEmpty -->|"Task stack empty"| PostAnalysis
    PostAnalysis --> Done
```
Sources: [angr/analyses/vfg.py:13-16]()

### Job Processing Lifecycle

The analysis processes `VFGJob` instances through several stages:

1. **Pre-Job Handling**: Validates that the job belongs to the current task via `_top_task`, checks for termination conditions, and executes the basic block using `self.project.factory.successors(state, ...)`.
2. **Get Successors**: Extracts flat and unconstrained successors from `SimSuccessors`, identifies call jumps (`Ijk_Call`) and return jumps (`Ijk_Ret`), and determines call targets.
3. **Handle Each Successor**: Resolves instruction pointers, creates new `CallStack` instances for calls and returns, checks for fixpoint convergence, and generates new `VFGJob` instances.
4. **Post-Job Handling**: Pops finished tasks from `_task_stack` and merges call analysis results into the caller's state.

Sources: [angr/analyses/vfg.py:43-122]()

## Task Stack Architecture

VFG uses a task stack to manage inter-procedural analysis. The stack alternates between `FunctionAnalysis` and `CallAnalysis` tasks.

Title: Task Stack Code Entity Relationships
```mermaid
graph TB
    subgraph "Task Stack (list[AnalysisTask])"
        T1["FunctionAnalysis(main)"]
        T2["CallAnalysis(0x1234)"]
        T3["FunctionAnalysis(foo)"]
        T4["CallAnalysis(0x5678)"]
        T5["FunctionAnalysis(bar)"]
    end
    
    T1 -->|"register_function_analysis"| T2
    T2 -->|"task.call_analysis = self"| T3
    T3 -->|"register_function_analysis"| T4
    T4 -->|"task.call_analysis = self"| T5
    
    subgraph "Class Definitions"
        FA["FunctionAnalysis<br/>angr.analyses.vfg.FunctionAnalysis"]
        CA["CallAnalysis<br/>angr.analyses.vfg.CallAnalysis"]
    end
```
Sources: [angr/analyses/vfg.py:124-221]()

### Task Management Flow

The interaction between jobs and the task stack ensures that function analysis is isolated and correctly merged upon return.

Title: Task Management Sequence
```mermaid
sequenceDiagram
    participant J as VFGJob
    participant TS as Task Stack
    participant FA as FunctionAnalysis
    participant CA as CallAnalysis
    
    J->>TS: Process job at 0x1000
    TS->>FA: Check if job in FA.jobs
    FA-->>TS: Yes, remove from jobs
    
    J->>J: Execute block, find call
    J->>CA: Create CallAnalysis
    TS->>TS: Push CallAnalysis
    
    CA->>FA: Create FunctionAnalysis(callee)
    TS->>TS: Push FunctionAnalysis
    
    Note over TS: Process callee jobs...
    
    FA->>TS: FA.jobs empty (done)
    TS->>TS: Pop FunctionAnalysis
    
    CA->>CA: Check all functions done (task.done)
    CA->>CA: Merge final jobs (merge_jobs)
    TS->>TS: Pop CallAnalysis
    
    CA->>FA: Insert merged job into caller
```
Sources: [angr/analyses/vfg.py:124-221]()

## Inter-procedural Analysis

### Call Handling

When a call is encountered, VFG creates a `CallAnalysis` task [angr/analyses/vfg.py:165-187](). If the analysis depth (`interfunction_level`) is exceeded, the call is skipped, and a "FakeRet" is processed instead.

### FakeRet and Pending Returns

VFG handles two types of return successors:
- **FakeRet Successor**: Generated at call sites to represent the return path. If skipped, the FakeRet successor is processed immediately; otherwise, it is saved in pending returns storage.
- **Ijk_Ret**: Actual return from a function. The analysis adds the job to the `CallAnalysis._final_jobs` list for later merging via `add_final_job()` [angr/analyses/vfg.py:209-210]().

Sources: [angr/analyses/vfg.py:165-221]()

## State Management

### State Merging

VFG merges states at control flow join points using `SimState.merge()` with a plugin whitelist to ensure only abstract values are merged as implemented in `CallAnalysis.merge_jobs()` [angr/analyses/vfg.py:212-220]().

### State Widening

To ensure termination in the presence of loops, VFG applies widening at loop headers based on iteration counts and widening points.

### Fixpoint Detection

Fixpoint detection occurs by comparing new successor states with existing `VFGNode` states. If merging the new successor state into the existing node's state results in no change, a fixpoint is reached.

Sources: [angr/analyses/vfg.py:43-231]()

## Configuration Options

The `VFG` constructor accepts several parameters to tune the analysis:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `context_sensitivity_level` | `2` | Call stack depth for context sensitivity. |
| `interfunction_level` | `0` | Maximum call depth (0 = no limit). |
| `max_iterations_before_widening` | `8` | Iterations before first widening. |
| `max_iterations` | `40` | Maximum iterations per block. |
| `record_function_final_states` | `False` | Store final states of functions. |

Sources: [angr/analyses/vfg.py:41-231]()

---

