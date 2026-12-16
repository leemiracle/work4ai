<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Veritesting · fetched 2026-11-16 -->

# Veritesting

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



## Purpose and Overview

Veritesting is an exploration technique that combines concrete and symbolic execution to efficiently explore program paths. It performs **Static Symbolic Execution (SSE)** by constructing a Control Flow Graph (CFG) ahead of execution time, then performing controlled symbolic exploration based on that CFG. This technique condenses chunks of code into single (nested) if-then-else constraints, enabling more efficient path exploration by avoiding path explosion through smart state merging.

This technique is an extended implementation of the algorithm described in "Veritesting: Taking Dynamic Symbolic Execution to the Edge" (Avgerinos et al., ICSE 2014). Instead of exploring every execution path individually, Veritesting converts program regions into symbolic constraints and merges states at strategic points.

For general symbolic execution capabilities, see [Symbolic Execution](#5). For other exploration techniques like Tracer, see [Tracer: Concrete Execution Following](#5.4.1).

**Sources:** [angr/analyses/veritesting.py:1-20](), [angr/analyses/veritesting.py:171-203]()

## High-Level Architecture

The following diagram shows how Veritesting integrates with angr's symbolic execution infrastructure, associating Natural Language concepts with the `Code Entity Space`:

```mermaid
graph TB
    InputState["Input State<br/>(SimState)"]
    Veritesting["Veritesting Analysis<br/>angr.analyses.Veritesting"]
    CFGCreation["CFG Construction<br/>_make_cfg()"]
    CFGCache["CFG Cache<br/>cfg_cache{}"]
    LoopAnalysis["Loop Analysis<br/>_loop_back_edges<br/>_loop_heads"]
    MergePoints["Merge Point Detection<br/>_get_all_merge_points()"]
    Execution["Controlled Execution<br/>_execute_and_merge()"]
    SimMgr["SimulationManager<br/>angr.sim_manager.SimulationManager"]
    
    InputState --> Veritesting
    Veritesting --> CFGCreation
    CFGCreation --> CFGCache
    CFGCreation --> LoopAnalysis
    LoopAnalysis --> MergePoints
    MergePoints --> Execution
    Execution --> SimMgr
    
    Stashes["Output Stashes:<br/>successful<br/>deadended<br/>errored<br/>deviated<br/>unconstrained"]
    SimMgr --> Stashes
    
    CallFilter["CallTracingFilter<br/>angr.analyses.veritesting.CallTracingFilter"]
    CFGCreation -.-> CallFilter
```

**Sources:** [angr/analyses/veritesting.py:171-239](), [angr/analyses/veritesting.py:516-565](), [angr/sim_manager.py:27-66]()

## Core Algorithm

### Veritesting Process Flow

Veritesting operates in three main phases: CFG construction, merge point identification, and controlled symbolic execution with state merging.

```mermaid
graph TB
    Start["Entry: input_state"]
    CheckBranch["Check for<br/>Conditional Branch"]
    NotConditional["Not Conditional:<br/>Return False"]
    BuildCFG["Build CFG<br/>CFGEmulated"]
    UnrollLoops["Unroll Loops<br/>force_unroll_loops()"]
    FindMerge["Find Merge Points<br/>_get_all_merge_points()"]
    InitMgr["Initialize<br/>SimulationManager"]
    
    Step["Step Active States<br/>manager.step()"]
    CheckBounds["Check Boundaries<br/>is_overbound()"]
    StashBounded["Stash to<br/>'successful'"]
    CheckCFG["Verify in CFG<br/>is_not_in_cfg()"]
    StashDeviated["Stash to<br/>'deviated'"]
    CheckMerge["At Merge Point?"]
    StashForMerge["Stash to<br/>'_merge_X_Y'"]
    TryMerge["Attempt Merge<br/>_join_merge_points()"]
    ActiveEmpty{"Active<br/>Empty?"}
    Continue["Continue<br/>Execution"]
    
    Done["Return<br/>SimulationManager"]
    
    Start --> CheckBranch
    CheckBranch -->|Not Conditional| NotConditional
    CheckBranch -->|Conditional| BuildCFG
    BuildCFG --> UnrollLoops
    UnrollLoops --> FindMerge
    FindMerge --> InitMgr
    InitMgr --> Step
    
    Step --> CheckBounds
    CheckBounds -->|Out of Bounds| StashBounded
    CheckBounds -->|In Bounds| CheckCFG
    StashBounded --> CheckCFG
    CheckCFG -->|Not in CFG| StashDeviated
    CheckCFG -->|In CFG| CheckMerge
    StashDeviated --> CheckMerge
    CheckMerge -->|Yes| StashForMerge
    CheckMerge -->|No| ActiveEmpty
    StashForMerge --> ActiveEmpty
    
    ActiveEmpty -->|Yes| TryMerge
    ActiveEmpty -->|No| Continue
    TryMerge --> ActiveEmpty
    Continue --> Step
    
    ActiveEmpty -.->|All Done| Done
```

**Sources:** [angr/analyses/veritesting.py:240-269](), [angr/analyses/veritesting.py:271-360]()

### The Veritesting Analysis Class

The `Veritesting` analysis is the main entry point for performing static symbolic execution. It is instantiated with an initial state and various configuration parameters.

**Class Definition:**
- Located in `angr.analyses.Veritesting` [angr/analyses/veritesting.py:171]()
- Inherits from `Analysis` base class [angr/analyses/veritesting.py:171]()
- Main algorithm implementation in `_veritesting()` and `_execute_and_merge()` [angr/analyses/veritesting.py:204-269](), [angr/analyses/veritesting.py:271-360]()

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_input_state` | `SimState` | Initial state to begin execution [angr/analyses/veritesting.py:184]() |
| `_cfg` | `CFGEmulated` | Control flow graph of the region [angr/analyses/veritesting.py:214]() |
| `_loop_graph` | `networkx.DiGraph` | Graph with loop edges preserved [angr/analyses/veritesting.py:223]() |
| `_loop_backedges` | `set` | Set of loop back edges [angr/analyses/veritesting.py:222]() |
| `_loop_heads` | `set` | Addresses of loop headers [angr/analyses/veritesting.py:224]() |
| `_boundaries` | `list` | Addresses where execution should stop [angr/analyses/veritesting.py:185]() |
| `_loop_unrolling_limit` | `int` | Maximum times to unroll loops [angr/analyses/veritesting.py:186]() |
| `_enable_function_inlining` | `bool` | Whether to inline function calls [angr/analyses/veritesting.py:187]() |
| `_terminator` | `callable` | Optional callback to terminate early [angr/analyses/veritesting.py:188]() |
| `_deviation_filter` | `callable` | Optional filter for deviated states [angr/analyses/veritesting.py:189]() |
| `result` | `bool` | Success/failure of veritesting [angr/analyses/veritesting.py:203]() |
| `final_manager` | `SimulationManager` | Resulting simulation manager [angr/analyses/veritesting.py:203]() |

**Sources:** [angr/analyses/veritesting.py:182-238]()

### Initialization and Entry Conditions

Veritesting only activates when the input state is at a conditional jump. Otherwise, it returns immediately with `result=False`.

```python
# From veritesting.py lines 204-210
block = self.project.factory.block(input_state.addr)
branches = block.vex.constant_jump_targets_and_jumpkinds

# if we are not at a conditional jump, just do a normal step
if list(branches.values()) != ["Ijk_Boring", "Ijk_Boring"]:
    self.result, self.final_manager = False, None
    return
```

**Sources:** [angr/analyses/veritesting.py:204-210]()

## CallTracingFilter: Function Inlining Control

The `CallTracingFilter` determines which function calls should be inlined during CFG construction. This is critical for controlling the complexity of the resulting CFG.

```mermaid
graph TB
    CallTarget["Call Target State<br/>& JumpKind"]
    Filter["CallTracingFilter.filter()"]
    
    CheckDepth{"Depth >= 5?"}
    RejectDepth["REJECT<br/>Too Deep"]
    
    CheckConcrete{"Can Concretize<br/>IP?"}
    RejectSymbolic["REJECT<br/>Symbolic Target"]
    
    CheckBlacklist{"In Blacklist?"}
    RejectBlacklist["REJECT<br/>Blacklisted"]
    
    CheckHook{"Is Hooked?"}
    CheckWhitelist{"In Whitelist?"}
    AcceptWhitelist["ACCEPT<br/>Whitelisted SimProc"]
    
    CheckSyscall{"Is Syscall?"}
    CheckSyscallWhite{"Syscall in<br/>Whitelist?"}
    AcceptSyscall["ACCEPT<br/>Whitelisted Syscall"]
    
    BuildCFG["Build CFG<br/>Recursively"]
    CheckLoops{"Has Loops?"}
    RejectLoops["REJECT<br/>Contains Loops"]
    
    CheckSimProcs{"Non-whitelisted<br/>SimProcs?"}
    RejectSimProcs["REJECT<br/>Bad SimProcs"]
    
    CheckSkipped{"Skipped<br/>Targets?"}
    RejectSkipped["REJECT<br/>Has Skipped"]
    
    AcceptFinal["ACCEPT<br/>Inlinable"]
    
    CallTarget --> Filter
    Filter --> CheckDepth
    CheckDepth -->|Yes| RejectDepth
    CheckDepth -->|No| CheckConcrete
    CheckConcrete -->|No| RejectSymbolic
    CheckConcrete -->|Yes| CheckBlacklist
    CheckBlacklist -->|Yes| RejectBlacklist
    CheckBlacklist -->|No| CheckHook
    
    CheckHook -->|Yes| CheckWhitelist
    CheckHook -->|No| CheckSyscall
    CheckWhitelist -->|Yes| AcceptWhitelist
    CheckWhitelist -->|No| CheckSyscall
    
    CheckSyscall -->|Yes| CheckSyscallWhite
    CheckSyscall -->|No| BuildCFG
    CheckSyscallWhite -->|Yes| AcceptSyscall
    CheckSyscallWhite -->|No| RejectSkipped
    
    BuildCFG --> CheckLoops
    CheckLoops -->|Yes| RejectLoops
    CheckLoops -->|No| CheckSimProcs
    CheckSimProcs -->|Yes| RejectSimProcs
    CheckSimProcs -->|No| CheckSkipped
    CheckSkipped -->|Yes| RejectSkipped
    CheckSkipped -->|No| AcceptFinal
```

### CallTracingFilter Whitelist

The filter maintains a whitelist of SimProcedures that are safe to inline:

| SimProcedure | Category | Purpose |
|--------------|----------|---------|
| `cgc.receive` | CGC | Receive data from file descriptor |
| `cgc.transmit` | CGC | Transmit data to file descriptor |
| `posix.read` | I/O | Read from file descriptor |
| `libc.fgetc` | I/O | Get character from stream |
| `glibc.__ctype_b_loc` | Locale | Character type information |
| `libc.strlen` | String | String length |
| `libc.strcmp` | String | String comparison |
| `libc.atoi` | Conversion | ASCII to integer |

**Sources:** [angr/analyses/veritesting.py:26-169](), [angr/analyses/veritesting.py:32-41]()

## CFG Construction and Caching

Veritesting builds a specialized CFG for the region being analyzed. This CFG is cached to avoid redundant computation.

### CFG Creation Process

The `_make_cfg()` method constructs a CFG using `CFGEmulated` with specific parameters:

**Key CFG Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `starts` | `(ip_int, jumpkind)` | Starting point of analysis [angr/analyses/veritesting.py:537]() |
| `context_sensitivity_level` | `0` | No context sensitivity [angr/analyses/veritesting.py:539]() |
| `call_depth` | `1` | Single call depth [angr/analyses/veritesting.py:540]() |
| `call_tracing_filter` | `CallTracingFilter.filter` or `None` | Function inlining control [angr/analyses/veritesting.py:541]() |
| `initial_state` | `cfg_initial_state` | State with syscall register setup [angr/analyses/veritesting.py:538]() |
| `normalize` | `True` | Normalize the CFG [angr/analyses/veritesting.py:542]()

**CFG Cache Structure:**

```python
# Cache key: (address, jumpkind, project_filename)
cfg_key = (ip_int, state.history.jumpkind, self.project.filename)

# Cached value: (CFG, CFG_graph_with_loops)
self.cfg_cache[cfg_key] = (cfg, cfg_graph_with_loops)
```

After construction, loops are unrolled using `cfg.force_unroll_loops(self._loop_unrolling_limit)`. [angr/analyses/veritesting.py:553]()

**Sources:** [angr/analyses/veritesting.py:516-565](), [angr/analyses/veritesting.py:177-178]()

## Merge Point Identification

Merge points are locations in the CFG where multiple execution paths converge and can be merged back into a single state.

### Merge Point Algorithm

The `_get_all_merge_points()` method identifies merge points by:

1. Building a topological sort of the CFG [angr/analyses/veritesting.py:588]()
2. Finding nodes with in-degree > 1 (multiple incoming edges) [angr/analyses/veritesting.py:590]()
3. Filtering to only include nodes with `looping_times == 0` [angr/analyses/veritesting.py:592]()
4. Ordering by post-dominance relationships [angr/analyses/veritesting.py:605]()

```mermaid
graph TB
    CFG["Control Flow Graph"]
    RemoveFakeRet["Remove FakeRet<br/>and Exit Edges"]
    TopoSort["Topological Sort<br/>networkx.topological_sort()"]
    FilterNodes["Filter Nodes:<br/>in_degree > 1<br/>looping_times == 0"]
    PostDom["Build Post-Dominator<br/>Tree (Reversed Graph)"]
    ReorderNodes["Reorder by<br/>Post-Dominance"]
    MergePoints["List of<br/>(address, looping_times)"]
    
    CFG --> RemoveFakeRet
    RemoveFakeRet --> TopoSort
    TopoSort --> FilterNodes
    FilterNodes --> PostDom
    PostDom --> ReorderNodes
    ReorderNodes --> MergePoints
```

### Post-Dominance Ordering

Merge points are ordered such that post-dominators appear before the nodes they post-dominate. This ensures that merging happens in the correct order during execution. [angr/analyses/veritesting.py:605-624]()

**Sources:** [angr/analyses/veritesting.py:581-624](), [angr/analyses/veritesting.py:567-579]()

## State Management and Stashes

Veritesting uses a `SimulationManager` to organize states into different stashes based on their status.

### Stash Types

```mermaid
graph TB
    Active["active<br/>States currently executing"]
    
    Successful["successful<br/>States beyond boundaries"]
    Deadended["deadended<br/>States that terminated<br/>(non-standard jumps)"]
    Errored["errored<br/>States with errors"]
    Deviated["deviated<br/>States filtered by<br/>deviation_filter or<br/>not in CFG"]
    Unconstrained["unconstrained<br/>Unconstrained states"]
    
    MergeStash["_merge_ADDR_TIMES<br/>Temporary stash for<br/>states at merge point"]
    
    Active -.->|"is_overbound()"| Successful
    Active -.->|"is_not_in_cfg()"| Deviated
    Active -.->|"Non-standard jump"| Deadended
    Active -.->|"At merge point"| MergeStash
    MergeStash -.->|"After merge"| Active
    MergeStash -.->|"Overlooping"| Deadended
```

**Stash Descriptions:**

| Stash | Purpose | Filter Condition |
|-------|---------|-----------------|
| `active` | Currently executing states | Default stash [angr/sim_manager.py:71]() |
| `successful` | States that reached boundaries | `is_overbound()` returns `True` [angr/analyses/veritesting.py:298]() |
| `deadended` | States with non-standard termination | `jumpkind` not in standard set [angr/sim_manager.py:71]() |
| `errored` | States that encountered errors | Exception during execution [angr/sim_manager.py:71]() |
| `deviated` | States filtered out | `deviation_filter()` or `is_not_in_cfg()` [angr/analyses/veritesting.py:302]() |
| `unconstrained` | States with unconstrained execution | Detected by SimulationManager [angr/sim_manager.py:71]() |
| `_merge_X_Y` | Temporary merge stashes | At merge point X with looping count Y [angr/analyses/veritesting.py:317]() |

**Sources:** [angr/analyses/veritesting.py:180](), [angr/analyses/veritesting.py:297-360](), [angr/sim_manager.py:71-103]()

## State Merging Process

When states reach a merge point, they are temporarily stashed and then merged together. This is the core mechanism that prevents path explosion.

### Merge Algorithm

```mermaid
graph TB
    CheckStash{"Merge Stash<br/>Non-empty?"}
    CheckSize{"Stash Size<br/>> 1?"}
    SkipMerge["Skip Merge<br/>Move to active"]
    
    Prune["Prune Unsatisfiable<br/>manager.prune()"]
    
    GroupByCallstack["Group by<br/>Callstack"]
    
    MergeLoopCtrs["Merge loop_ctrs<br/>Take max values"]
    
    DoMerge["Perform Merge<br/>manager.merge()"]
    
    CheckOverloop{"Loop counter<br/>>= limit?"}
    
    ToDeadend["Move to<br/>deadended"]
    ToActive["Move to<br/>active"]
    
    CheckStash -->|Empty| SkipMerge
    CheckStash -->|Non-empty| CheckSize
    CheckSize -->|1| SkipMerge
    CheckSize -->|>1| Prune
    
    Prune --> GroupByCallstack
    GroupByCallstack --> MergeLoopCtrs
    MergeLoopCtrs --> DoMerge
    DoMerge --> CheckOverloop
    
    CheckOverloop -->|Yes| ToDeadend
    CheckOverloop -->|No| ToActive
```

### Loop Counter Merging

When merging states, their loop counters must be combined. Veritesting takes the **maximum** loop count from all states being merged:

```python
# From veritesting.py lines 407-410
new_loop_ctrs = defaultdict(int)
for m in manager.merge_tmp:
    for head_addr, looping_times in m.globals["loop_ctrs"].items():
        new_loop_ctrs[head_addr] = max(looping_times, m.globals["loop_ctrs"][head_addr])
```

**Sources:** [angr/analyses/veritesting.py:362-434](), [angr/analyses/veritesting.py:407-414]()

## Loop Handling

Veritesting tracks loop iterations and enforces a maximum unrolling limit to prevent infinite loops.

### Loop Tracking Mechanism

Each state maintains a `loop_ctrs` dictionary in its `globals`:

```python
# From veritesting.py line 295
initial_state.globals["loop_ctrs"] = defaultdict(int)
```

When a state reaches a loop head or makes a recursive call, the counter is incremented:

```python
# From veritesting.py lines 489-496
if (
    ip in self._loop_heads  # This is the beginning of the loop
    or state.history.jumpkind == "Ijk_Call"  # We also wanna catch recursive function calls
):
    state.globals["loop_ctrs"][ip] += 1
    if state.globals["loop_ctrs"][ip] >= self._loop_unrolling_limit + 1:
        l.debug("... terminating Veritesting due to overlooping")
        return True
```

**Sources:** [angr/analyses/veritesting.py:465-500](), [angr/analyses/veritesting.py:222-224]()

## Boundary Checking

The `is_overbound()` method determines if a state should stop execution:

**Boundary Conditions:**

1. **Explicit Boundaries**: State IP is in the `_boundaries` list [angr/analyses/veritesting.py:474]()
2. **Instruction Boundaries**: Any instruction address within the current block matches a boundary [angr/analyses/veritesting.py:483]()
3. **Loop Limits**: State has looped more than `_loop_unrolling_limit + 1` times [angr/analyses/veritesting.py:494]()

```mermaid
graph TB
    State["State at IP"]
    
    CheckList{"IP in<br/>boundaries list?"}
    YesList["Return True<br/>(Overbound)"]
    
    GetBlock["Get Block<br/>at IP"]
    CheckInsns{"Any instruction<br/>in boundaries?"}
    YesInsns["Return True<br/>(Overbound)"]
    
    CheckLoop{"At loop head<br/>or Call?"}
    IncrCounter["Increment<br/>loop_ctrs[IP]"]
    CheckLimit{"Counter ><br/>limit?"}
    YesLimit["Return True<br/>(Overbound)"]
    
    NoLimit["Return False<br/>(Continue)"]
    
    State --> CheckList
    CheckList -->|Yes| YesList
    CheckList -->|No| GetBlock
    GetBlock --> CheckInsns
    CheckInsns -->|Yes| YesInsns
    CheckInsns -->|No| CheckLoop
    CheckLoop -->|Yes| IncrCounter
    CheckLoop -->|No| NoLimit
    IncrCounter --> CheckLimit
    CheckLimit -->|Yes| YesLimit
    CheckLimit -->|No| NoLimit
```

**Sources:** [angr/analyses/veritesting.py:465-500]()

## Implementation Details

### Successor Generation

Veritesting generates successors with a specific size hint from the CFG to ensure correct block boundaries:

```python
# From veritesting.py lines 454-463
def _get_successors(self, state):
    size_of_next_irsb = self._cfg.model.get_any_node(state.addr).size
    return self.project.factory.successors(state, size=size_of_next_irsb)
```

This ensures that blocks are lifted with the same size as in the CFG, preventing inconsistencies.

### CFG Verification

The `is_not_in_cfg()` method checks if a state's address exists in the constructed CFG:

```python
# From veritesting.py lines 440-452
def is_not_in_cfg(self, s):
    n = self._cfg.model.get_any_node(s.addr, is_syscall=s.history.jumpkind.startswith("Ijk_Sys"))
    if n is None:
        return True
    return n.simprocedure_name == "PathTerminator"
```

States that leave the CFG region are moved to the `deviated` stash. [angr/analyses/veritesting.py:302]()

**Sources:** [angr/analyses/veritesting.py:454-463](), [angr/analyses/veritesting.py:440-452](), [angr/analyses/veritesting.py:302]()

## Performance Considerations

### CFG Caching

Veritesting maintains a class-level CFG cache to avoid rebuilding CFGs for the same locations:

```python
# Class attribute
cfg_cache = {}

# Cache key structure
cfg_key = (ip_int, state.history.jumpkind, self.project.filename)
```

This significantly improves performance when Veritesting is called multiple times on the same code regions. [angr/analyses/veritesting.py:177-178]()

### Loop Unrolling Limits

The `_loop_unrolling_limit` parameter directly impacts performance:
- **Lower values** (e.g., 1-5): Faster but less coverage
- **Higher values** (e.g., 10-20): More coverage but slower
- **Default**: 10 (good balance) [angr/analyses/veritesting.py:186]()

### Function Inlining Depth

The `CallTracingFilter` limits inlining depth to 5 to prevent exponential complexity:

```python
# From veritesting.py lines 74-76
if self.depth >= 5:
    l.debug("Rejecting target %s - too deep, depth is %d", ip, self.depth)
    return REJECT
```

**Sources:** [angr/analyses/veritesting.py:177-178](), [angr/analyses/veritesting.py:74-76](), [angr/analyses/veritesting.py:528-531]()

## Limitations and Caveats

### Conditional Branch Requirement

Veritesting only activates at conditional branches where both targets are boring jumps. For other situations, it returns `result=False` immediately. [angr/analyses/veritesting.py:204-210]()

### Symbolic Jump Targets

States with symbolic instruction pointers that cannot be concretized are rejected by the `CallTracingFilter`. [angr/analyses/veritesting.py:78-83]()

### CFGEmulated Dependency

Veritesting requires `CFGEmulated` to construct its CFG, which can be expensive for large functions. It is not compatible with other CFG types like `CFGFast`. [angr/analyses/veritesting.py:537]()

### State Option Requirements

For best results, the initial state should be created in a mode compatible with symbolic execution (e.g., not in concrete-only mode).

**Sources:** [angr/analyses/veritesting.py:204-210](), [angr/analyses/veritesting.py:78-83](), [angr/analyses/veritesting.py:537]()

---

