<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Tracer: Concrete Execution Following · fetched 2026-11-16 -->

# Tracer: Concrete Execution Following

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/congruency_check.py](angr/analyses/congruency_check.py)
- [angr/engines/unicorn.py](angr/engines/unicorn.py)
- [angr/exploration_techniques/tracer.py](angr/exploration_techniques/tracer.py)
- [angr/state_plugins/preconstrainer.py](angr/state_plugins/preconstrainer.py)
- [angr/state_plugins/unicorn_engine.py](angr/state_plugins/unicorn_engine.py)
- [angr/storage/memory_mixins/paged_memory/pages/symbolic_bitmap.py](angr/storage/memory_mixins/paged_memory/pages/symbolic_bitmap.py)
- [native/unicornlib/sim_unicorn.cpp](native/unicornlib/sim_unicorn.cpp)
- [native/unicornlib/sim_unicorn.hpp](native/unicornlib/sim_unicorn.hpp)
- [tests/analyses/test_identifier.py](tests/analyses/test_identifier.py)
- [tests/engines/test_unicorn.py](tests/engines/test_unicorn.py)
- [tests/exploration_techniques/test_driller_core.py](tests/exploration_techniques/test_driller_core.py)
- [tests/exploration_techniques/test_oppologist.py](tests/exploration_techniques/test_oppologist.py)
- [tests/exploration_techniques/test_tracer.py](tests/exploration_techniques/test_tracer.py)
- [tests/sim/options/test_0div.py](tests/sim/options/test_0div.py)
- [tests/state_plugins/posix/test_files.py](tests/state_plugins/posix/test_files.py)

</details>



The `Tracer` exploration technique enables angr to follow a concrete execution trace obtained from a dynamic analysis tool (typically QEMU or similar instrumentation). This technique is primarily used for crash analysis, vulnerability reproduction, and generating symbolic states that precisely follow a known execution path.

For information about the Unicorn engine integration that accelerates concrete execution, see [Unicorn Engine Integration](#5.4.2). For general exploration technique concepts, see [Exploration Techniques](#5.4).

## Overview and Purpose

The Tracer follows a predetermined sequence of basic block addresses, constraining symbolic execution to stay on the traced path. This is particularly valuable when:
- Analyzing crashes where you have a concrete crashing input
- Reproducing vulnerabilities with known exploitation paths
- Generating symbolic states at specific program points
- Performing dynamic symbolic execution (concolic execution)

The technique maintains synchronization between angr's symbolic execution and the concrete trace by:
1. Verifying each executed block matches the expected trace address
2. Handling ASLR differences between the trace and angr's memory layout
3. Detecting and potentially recovering from trace deviations (desyncs)
4. Managing syscalls and library function calls that may not appear in the trace

**Architecture Overview**

```mermaid
graph TB
    subgraph "User Input"
        Trace["Concrete Trace<br/>(list of basic block addresses)"]
        CrashAddr["crash_addr<br/>(optional)"]
        SyscallData["syscall_data<br/>(optional)"]
    end
    
    subgraph "Tracer Class"
        Init["Tracer.__init__()<br/>Configure mode, resiliency"]
        Setup["setup(simgr)<br/>Identify ASLR slides"]
        StepState["step_state(simgr, state)<br/>Follow trace"]
        Filter["filter(simgr, state)<br/>Check completion"]
    end
    
    subgraph "State Tracking"
        TraceIdx["state.globals['trace_idx']<br/>Current position in trace"]
        SyncIdx["state.globals['sync_idx']<br/>Synchronization point"]
        SyncTimer["state.globals['sync_timer']<br/>Sync timeout counter"]
    end
    
    subgraph "ASLR Handling"
        IdentifySlides["_identify_aslr_slides()<br/>Heuristic slide detection"]
        TranslateState["_translate_state_addr()<br/>State addr → Trace addr"]
        TranslateTrace["_translate_trace_addr()<br/>Trace addr → State addr"]
        CompareAddr["_compare_addr()<br/>Match addresses with slides"]
    end
    
    subgraph "Trace Following"
        UpdateTracking["_update_state_tracking()<br/>Verify trace match"]
        PickSuccessor["_pick_correct_successor()<br/>Select matching state"]
        ForceResync["_force_resync()<br/>Permissive mode recovery"]
    end
    
    subgraph "Output Stashes"
        Traced["traced stash<br/>Final traced state"]
        Crashed["crashed stash<br/>Crashing state"]
        Missed["missed stash<br/>States that deviated"]
        Desync["desync stash<br/>Desync states"]
    end
    
    Trace --> Init
    CrashAddr --> Init
    SyscallData --> Init
    
    Init --> Setup
    Setup --> IdentifySlides
    
    Setup --> StepState
    StepState --> TraceIdx
    StepState --> UpdateTracking
    
    UpdateTracking --> CompareAddr
    CompareAddr --> TranslateState
    CompareAddr --> TranslateTrace
    
    UpdateTracking --> SyncIdx
    UpdateTracking --> SyncTimer
    
    StepState --> PickSuccessor
    PickSuccessor --> UpdateTracking
    
    UpdateTracking --> ForceResync
    
    StepState --> Filter
    Filter --> Traced
    Filter --> Crashed
    Filter --> Missed
    Filter --> Desync
    
    style Tracer fill:#e1f5ff
    style UpdateTracking fill:#ffe1f5
    style IdentifySlides fill:#fff5e1
```

Sources: [angr/exploration_techniques/tracer.py:130-661]()

## Tracing Modes

The Tracer supports three different modes of operation that control how strictly it follows the trace and how it handles deviations:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `TracingMode.Strict` | Raises `TracerDesyncError` immediately on any deviation from trace | Default mode; ensures perfect trace following |
| `TracingMode.Permissive` | Attempts to force execution back to the trace when deviation happens | Useful when minor deviations are acceptable or trace is imperfect |
| `TracingMode.CatchDesync` | Catch desync because of sim_procedures. Sign of something interesting. | Debugging SimProcedure interactions |

```mermaid
graph LR
    subgraph "Strict Mode"
        StrictState["State execution"]
        StrictCheck["Address matches<br/>trace?"]
        StrictSuccess["Continue"]
        StrictFail["Raise<br/>TracerDesyncError"]
        
        StrictState --> StrictCheck
        StrictCheck -->|"Yes"| StrictSuccess
        StrictCheck -->|"No"| StrictFail
    end
    
    subgraph "Permissive Mode"
        PermState["State execution"]
        PermCheck["Address matches<br/>trace?"]
        PermSuccess["Continue"]
        PermResync["_force_resync()<br/>Set PC to trace address"]
        PermFail["Raise error if<br/>resync fails"]
        
        PermState --> PermCheck
        PermCheck -->|"Yes"| PermSuccess
        PermCheck -->|"No"| PermResync
        PermResync --> PermSuccess
        PermResync -.->|"Failure"| PermFail
    end
    
    subgraph "CatchDesync Mode"
        CatchState["State execution"]
        CatchCheck["Desync at<br/>hooked addr?"]
        CatchTrace["Move to<br/>traced stash"]
        CatchDesyncStash["Save to<br/>desync stash"]
        
        CatchState --> CatchCheck
        CatchCheck -->|"No"| CatchTrace
        CatchCheck -->|"Yes"| CatchDesyncStash
    end
```

Sources: [angr/exploration_techniques/tracer.py:21-46](), [angr/exploration_techniques/tracer.py:439-494]()

The mode is specified during initialization:

```python
tracer = Tracer(trace=trace_addrs, mode=TracingMode.Permissive, copy_states=True)
```

**Important Constraint**: `copy_states=True` is required in Permissive mode because backtracking to previous states may be necessary during resynchronization.

Sources: [angr/exploration_techniques/tracer.py:161-204]()

## ASLR Slide Identification

The Tracer must handle the fact that binaries may be loaded at different base addresses in the trace versus in angr. The `_identify_aslr_slides()` method uses heuristics to detect these address space layout randomization (ASLR) slides for each loaded object.

**ASLR Slide Detection Flow**

```mermaid
graph TB
    Start["For each loaded object"]
    CheckPseudo{"Is pseudo-object<br/>(cle##*)?"}
    SkipPseudo["Skip"]
    
    CheckPIC{"Is object PIC?"}
    SetZero1["_aslr_slides[obj] = 0"]
    
    CheckCustom{"Has custom_base_addr?"}
    SetZero2["_aslr_slides[obj] = 0"]
    
    LocateEntry["_locate_entry_point()<br/>Find entry/initializers<br/>in trace"]
    CalcSlides["Calculate slide from<br/>trace_addr - angr_addr"]
    
    CheckPossibilities{"How many<br/>possibilities?"}
    SetSlide["_aslr_slides[obj] = slide"]
    ErrorAmbiguous["Raise AngrTracerError<br/>Ambiguous slides"]
    ErrorMissing["Raise AngrTracerError<br/>Missing from trace"]
    
    Start --> CheckPseudo
    CheckPseudo -->|"Yes"| SkipPseudo
    CheckPseudo -->|"No"| CheckPIC
    
    CheckPIC -->|"No"| SetZero1
    CheckPIC -->|"Yes"| CheckCustom
    
    CheckCustom -->|"Yes"| SetZero2
    CheckCustom -->|"No"| LocateEntry
    
    LocateEntry --> CalcSlides
    CalcSlides --> CheckPossibilities
    
    CheckPossibilities -->|"1"| SetSlide
    CheckPossibilities -->|">1"| ErrorAmbiguous
    CheckPossibilities -->|"0"| ErrorMissing
```

Sources: [angr/exploration_techniques/tracer.py:220-277]()

### Heuristics Used

1. **Non-PIC Objects**: Objects compiled without position-independent code are assumed to have no ASLR slide [angr/exploration_techniques/tracer.py:231-233]().
2. **Custom Base Address**: Objects with `_custom_base_addr` are assumed correctly loaded [angr/exploration_techniques/tracer.py:235-237]().
3. **Entry Point Detection**: The entry point and initializers should appear in the trace; slide is calculated from their positions [angr/exploration_techniques/tracer.py:239-241]().

The `_locate_entry_point()` method searches for entry points in the trace using address page alignment and control flow heuristics:

```python
# Looks for addresses where:
# - Lower 12 bits match (same page offset)
# - Previous instruction is far away (indicating function start)
# - Next instruction is reachable from the block
```

Sources: [angr/exploration_techniques/tracer.py:206-218](), [angr/exploration_techniques/tracer.py:278-288]()

### Address Translation

Once slides are identified, three methods handle address translation:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `_translate_state_addr(state_addr, obj)` | Convert angr address to trace address | `state_addr + _aslr_slides[obj]` [angr/exploration_techniques/tracer.py:672-680]() |
| `_translate_trace_addr(trace_addr, obj)` | Convert trace address to angr address | `trace_addr - _aslr_slides[obj]` [angr/exploration_techniques/tracer.py:682-690]() |
| `_compare_addr(trace_addr, state_addr)` | Check if addresses match considering slides | Uses current slide cache, updates on-the-fly [angr/exploration_techniques/tracer.py:692-709]() |

Sources: [angr/exploration_techniques/tracer.py:672-709]()

## State Tracking and Trace Following

The Tracer maintains several pieces of state information in `state.globals` to track progress through the trace:

| Global Variable | Type | Purpose |
|----------------|------|---------|
| `trace_idx` | int | Current index in the trace (which basic block we're at) |
| `sync_idx` | int or "entry" or None | Target index for synchronization, or None if synchronized |
| `sync_timer` | int | Countdown for sync timeout (prevents infinite sync attempts) |
| `is_desync` | bool | Whether this state represents a desync condition |

**Trace Following State Machine**

```mermaid
stateDiagram-v2
    [*] --> Setup: setup(simgr)
    Setup --> Synchronized: trace_idx initialized
    
    Synchronized --> StepExecution: step_state()
    
    StepExecution --> CheckSuccessors: Execute block
    
    CheckSuccessors --> SingleSuccessor: 1 successor
    CheckSuccessors --> MultipleSuccessors: >1 successor
    CheckSuccessors --> NoSuccessors: 0 successors (error)
    
    SingleSuccessor --> UpdateTracking: _update_state_tracking()
    MultipleSuccessors --> PickCorrect: _pick_correct_successor()
    
    PickCorrect --> UpdateTracking
    
    UpdateTracking --> CheckMatch{Addr matches<br/>trace[idx+1]?}
    
    CheckMatch --> Synchronized: Yes, increment trace_idx
    CheckMatch --> CheckHooked: No
    
    CheckHooked --> SyncReturn{Is hooked<br/>SimProcedure?}
    CheckHooked --> CheckSyscall{Is syscall?}
    CheckHooked --> CheckExterns{In externs?}
    CheckHooked --> AnalyzeMisfollow: None apply
    
    SyncReturn --> SetSyncPoint: _sync_return()
    CheckSyscall --> SetSyncPoint
    CheckExterns --> HandleExtern
    
    HandleExtern --> SetSyncPoint
    
    SetSyncPoint --> WaitingSync: sync_idx set
    WaitingSync --> StepExecution: Continue execution
    WaitingSync --> Synchronized: Found sync point
    WaitingSync --> SyncTimeout: Timer expires
    
    AnalyzeMisfollow --> MisfollowHandled: _analyze_misfollow()
    AnalyzeMisfollow --> DesyncError: Cannot resolve
    
    MisfollowHandled --> SetSyncPoint
    
    SyncTimeout --> [*]: Raise error
    DesyncError --> [*]: Raise TracerDesyncError
    
    Synchronized --> TraceComplete: trace_idx >= len(trace)-1
    TraceComplete --> [*]: Move to traced stash
```

Sources: [angr/exploration_techniques/tracer.py:526-660]()

### Handling Multiple Successors

When symbolic execution produces multiple successor states (e.g., at a conditional branch), the Tracer must identify which state followed the concrete trace [angr/exploration_techniques/tracer.py:496-524]():

```python
def _pick_correct_successor(self, succs):
    idx = succs[0].globals["trace_idx"]
    
    # Check if we executed in Unicorn (fast concrete execution)
    if "Unicorn" in succs[0].history.descriptions[-1]:
        # Unicorn tracks which state is correct via recent_block_count
        for succ in succs:
            if succ.history.recent_block_count > 0:
                return succ
    else:
        # VEX execution: check which successor's address matches trace
        for succ in succs:
            if self._compare_addr(self._trace[idx + 1], succ.addr):
                return succ
```

Sources: [angr/exploration_techniques/tracer.py:496-524]()

### Unicorn Integration

The Tracer works seamlessly with the Unicorn engine for fast concrete execution. When Unicorn executes multiple blocks in one step, `_update_state_tracking()` verifies each block address against the trace [angr/exploration_techniques/tracer.py:533-575]():

```python
if state.history.recent_block_count > 1:
    # Unicorn executed multiple blocks - verify all addresses
    for addr_idx, addr in enumerate(state.history.recent_bbl_addrs):
        if self._compare_addr(self._trace[idx], addr):
            idx += 1
        else:
            # Check for QEMU/Unicorn block split differences
            # (they may split large basic blocks differently)
```

Sources: [angr/exploration_techniques/tracer.py:533-575]()

## Synchronization Mechanisms

The Tracer uses sophisticated synchronization mechanisms to handle cases where angr's execution temporarily diverges from the trace (e.g., when entering library functions or SimProcedures).

**Synchronization Types**

```mermaid
graph TB
    subgraph "Sync Return"
        SR1["State at SimProcedure call"]
        SR2["_sync_return(state, idx)<br/>Find return address in trace"]
        SR3["Set sync_idx to return position"]
        SR4["Continue execution"]
        SR5["Match return address"]
        SR6["Synchronized"]
        
        SR1 --> SR2
        SR2 --> SR3
        SR3 --> SR4
        SR4 --> SR5
        SR5 --> SR6
    end
    
    subgraph "Sync Callsite"
        SC1["State after external call"]
        SC2["_sync_callsite(state, idx, callsite)<br/>Find call instruction in trace"]
        SC3["Set sync_idx"]
        SC4["Continue"]
        SC5["Match callsite"]
        SC6["Synchronized"]
        
        SC1 --> SC2
        SC2 --> SC3
        SC3 --> SC4
        SC4 --> SC5
        SC5 --> SC6
    end
    
    subgraph "Fast Forward"
        FF1["State in SimProcedure"]
        FF2["_fast_forward(state)<br/>Scan trace for next address"]
        FF3["Find next reachable block"]
        FF4["Set sync_idx"]
        FF5["Continue"]
        FF6["Synchronized"]
        
        FF1 --> FF2
        FF2 --> FF3
        FF3 --> FF4
        FF4 --> FF5
        FF5 --> FF6
    end
```

Sources: [angr/exploration_techniques/tracer.py:819-976]()

### Synchronization State Variables

- **`sync_idx`**: The trace index where we expect to resynchronize [angr/exploration_techniques/tracer.py:307-310]().
- **`sync_timer`**: A countdown starting at a small value (typically 1-2). If the timer reaches 0 before synchronization, an exception is raised [angr/exploration_techniques/tracer.py:311-313]().

### Special Cases

1. **LinuxLoader**: When entering the dynamic linker, `sync_idx = "entry"` is set, and synchronization occurs when the main entry point is reached [angr/exploration_techniques/tracer.py:309]().
2. **vsyscall**: Virtual system calls are handled by attempting callsite synchronization [angr/exploration_techniques/tracer.py:610-613]().
3. **IFunc Resolvers**: Indirect function resolvers require special return synchronization [angr/exploration_techniques/tracer.py:633-636]().

Sources: [angr/exploration_techniques/tracer.py:600-660]()

## Crash Handling

When `crash_addr` is provided during initialization, the Tracer performs "crash windup" to generate a state at the precise crashing instruction [angr/exploration_techniques/tracer.py:978-1098]().

**Crash Windup Process**

```mermaid
graph TB
    FinalState["Final traced state<br/>(at end of trace)"]
    CheckCrash{"Is crash_addr<br/>provided?"}
    NoCrash["No crash handling"]
    
    StartWindup["crash_windup(state, crash_addr)"]
    
    FindBlock["Identify crashing<br/>basic block"]
    CreateSuccs["Generate successors<br/>from final state"]
    
    CheckMatch{"Any successor at<br/>crash_addr?"}
    
    FoundCrash["Successor is<br/>crashing state"]
    NotFound["Search history<br/>predecessors"]
    
    AddCrashed["Add to 'crashed' stash"]
    UpdatePreds["Update predecessors list"]
    
    FinalState --> CheckCrash
    CheckCrash -->|"No"| NoCrash
    CheckCrash -->|"Yes"| StartWindup
    
    StartWindup --> FindBlock
    FindBlock --> CreateSuccs
    CreateSuccs --> CheckMatch
    
    CheckMatch -->|"Yes"| FoundCrash
    CheckMatch -->|"No"| NotFound
    
    FoundCrash --> AddCrashed
    NotFound --> AddCrashed
    
    AddCrashed --> UpdatePreds
```

Sources: [angr/exploration_techniques/tracer.py:345-352](), [angr/exploration_techniques/tracer.py:978-1098]()

### Predecessors List

The `keep_predecessors` parameter controls how many states before the final state are kept in `tracer.predecessors` [angr/exploration_techniques/tracer.py:191-192]().

Sources: [angr/exploration_techniques/tracer.py:191-192](), [angr/exploration_techniques/tracer.py:364-366]()

## Performance Optimizations

### RepHook: String Operation Optimization

The `RepHook` class hooks x86 `rep` string instructions and replaces them with fast symbolic implementations [angr/exploration_techniques/tracer.py:48-128]():

```mermaid
graph LR
    RepInstr["rep movsb/stosb/etc.<br/>encountered"]
    Hook["RepHook installed"]
    CallSimProc["Call memcpy/memset<br/>SimProcedure"]
    UpdateRegs["Update ecx/rcx=0<br/>Update edi/rdi/esi/rsi"]
    Continue["Continue execution"]
    
    RepInstr --> Hook
    Hook --> CallSimProc
    CallSimProc --> UpdateRegs
    UpdateRegs --> Continue
```

Sources: [angr/exploration_techniques/tracer.py:48-128](), [angr/exploration_techniques/tracer.py:372-383]()

### Copy States Management

The `copy_states` option is disabled by default to avoid expensive state copying. It is re-added for the last 2% of the trace to set the predecessors list correctly [angr/exploration_techniques/tracer.py:179-181]().

Sources: [angr/exploration_techniques/tracer.py:368-370]()

## Error Handling and Desyncs

### TracerDesyncError

When execution diverges from the trace in Strict mode, a `TracerDesyncError` is raised [angr/exploration_techniques/tracer.py:37-45]().

Sources: [angr/exploration_techniques/tracer.py:37-45]()

### Permissive Mode Recovery

In Permissive mode, `_force_resync()` attempts to set the instruction pointer back to the expected trace address [angr/exploration_techniques/tracer.py:439-494]().

Sources: [angr/exploration_techniques/tracer.py:439-494]()

## Integration with SimulationManager

The Tracer integrates with angr's `SimulationManager` as an exploration technique [angr/exploration_techniques/tracer.py:296-437]().

```mermaid
graph TB
    subgraph "SimulationManager Methods"
        Setup["setup(simgr)"]
        Filter["filter(simgr, state)"]
        Step["step(simgr, stash)"]
        StepState["step_state(simgr, state)"]
        Complete["complete(simgr)"]
    end
    
    subgraph "Stash Management"
        Active["active stash"]
        Traced["traced stash"]
        Crashed["crashed stash"]
        Missed["missed stash"]
        Desync["desync stash"]
    end
    
    subgraph "Tracer Execution Flow"
        InitStashes["Populate stashes<br/>(traced, crashed, missed, desync)"]
        InitASLR["Identify ASLR slides"]
        FastForward["Fast forward to entry<br/>(if enabled)"]
        InitGlobals["Initialize state.globals<br/>(trace_idx, sync_idx, etc)"]
        DisableCopy["Disable COPY_STATES<br/>(if copy_states=False)"]
    end
    
    Setup --> InitStashes
    InitStashes --> InitASLR
    InitASLR --> FastForward
    FastForward --> InitGlobals
    InitGlobals --> DisableCopy
    
    StepState --> Filter
    Filter --> Traced
    Filter --> Crashed
    Filter --> Desync
    
    Step --> Active
    Active --> StepState
    StepState --> Missed
    
    Complete --> Traced
```

Sources: [angr/exploration_techniques/tracer.py:296-437]()

---

