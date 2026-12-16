<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 5 Analysis Pipeline Phases · fetched 2026-11-16 -->

# Analysis Pipeline Phases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARKS.md](BENCHMARKS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)

</details>



## Purpose and Scope

This document provides an overview of Kong's five-phase analysis pipeline: the sequential execution model, data dependencies between phases, and how the `Supervisor` orchestrates the entire workflow. Each phase is covered in detail in its respective child page:

- [Phase 1: Triage](#5.1) — Function enumeration and signature matching
- [Phase 2: Analysis](#5.2) — LLM-driven function analysis
- [Phase 3: Cleanup](#5.3) — Type unification and signature retry
- [Phase 4: Synthesis](#5.4) — Cross-function semantic refinement
- [Phase 5: Export](#5.5) — Output generation

For architectural context, see [System Architecture](#3). For component implementation details, see [Supervisor](#4.1) and [Analyzer](#4.2).

---

## Pipeline Architecture

Kong's analysis pipeline is a **strict sequential state machine** where each phase must complete before the next begins. The `Supervisor` class orchestrates all five phases and emits structured events for observability.

### Sequential Execution Model

```mermaid
stateDiagram-v2
    [*] --> TRIAGE
    
    TRIAGE --> ANALYSIS: "TriageResult produced"
    ANALYSIS --> CLEANUP: "All functions analyzed"
    CLEANUP --> SYNTHESIS: "Types unified, signatures retried"
    SYNTHESIS --> EXPORT: "Cross-function refinements applied"
    EXPORT --> [*]: "Output files written"
    
    note right of TRIAGE
        Supervisor._run_triage()
        - Function enumeration
        - Signature matching
        - Call graph construction
        - Work queue building
    end note
    
    note right of ANALYSIS
        Supervisor._run_analysis()
        - Bottom-up function analysis
        - LLM interaction
        - Deobfuscation
        - Ghidra writeback
    end note
    
    note right of CLEANUP
        Supervisor._run_cleanup()
        - Struct unification
        - Signature retry
    end note
    
    note right of SYNTHESIS
        Supervisor._run_synthesis()
        - Global variable unification
        - Struct synthesis
        - Name refinement
    end note
    
    note right of EXPORT
        Supervisor._run_export()
        - decompiled.c generation
        - analysis.json generation
        - Ghidra DB writeback
    end note
```

**Sources:** [kong/agent/supervisor.py:125-129](), [README.md:76-114]()

### Supervisor Orchestration

The `Supervisor.run()` method drives the entire pipeline:

```mermaid
graph TB
    run["Supervisor.run()"]
    triage["_run_triage()"]
    analysis["_run_analysis()"]
    cleanup["_run_cleanup()"]
    synthesis["_run_synthesis()"]
    export["_run_export()"]
    
    run --> triage
    triage --> analysis
    analysis --> cleanup
    cleanup --> synthesis
    synthesis --> export
    
    triage_result["TriageResult<br/>- functions<br/>- queue<br/>- binary_info<br/>- strings"]
    results_dict["results: dict[int, FunctionResult]<br/>- Updated incrementally<br/>- Cached in Supervisor"]
    struct_acc["StructAccumulator<br/>- Collects proposals<br/>- Unified in cleanup"]
    synthesis_result["SynthesisResult<br/>- globals<br/>- structs<br/>- name_refinements"]
    export_data["ExportData<br/>- Aggregates all results"]
    
    triage --> triage_result
    triage_result --> analysis
    analysis --> results_dict
    analysis --> struct_acc
    results_dict --> cleanup
    struct_acc --> cleanup
    cleanup --> synthesis
    results_dict --> synthesis
    synthesis --> synthesis_result
    synthesis_result --> export
    results_dict --> export
    export --> export_data
```

**Sources:** [kong/agent/supervisor.py:116-147](), [kong/agent/supervisor.py:56-82]()

---

## Phase Summary

The following table provides a high-level overview of each phase's responsibilities, inputs, outputs, and key components:

| Phase | Method | Primary Responsibility | Key Inputs | Key Outputs | Event Types |
|-------|--------|----------------------|------------|-------------|-------------|
| **TRIAGE** | `_run_triage()` | Enumerate functions, match signatures, build work queue | Binary file, signature DB | `TriageResult`, `WorkQueue`, function list | `TRIAGE_FUNCTIONS_ENUMERATED`<br/>`TRIAGE_SIGNATURES_MATCHED`<br/>`TRIAGE_QUEUE_BUILT` |
| **ANALYSIS** | `_run_analysis()` | Analyze functions with LLM, detect/remove obfuscation | `WorkQueue`, Ghidra decompilation | `FunctionResult` per function, struct proposals | `FUNCTION_START`<br/>`FUNCTION_COMPLETE`<br/>`FUNCTION_ERROR`<br/>`DEOBFUSCATION_DETECTED` |
| **CLEANUP** | `_run_cleanup()` | Unify struct proposals, retry failed signatures | `StructAccumulator`, pending signatures | Unified struct types in Ghidra | `CLEANUP_TYPES_UNIFIED`<br/>`CLEANUP_TYPE_CREATED`<br/>`CLEANUP_SIGNATURES_RETRIED` |
| **SYNTHESIS** | `_run_synthesis()` | Cross-function analysis, global naming consistency | All `FunctionResult`s, decompilations | `SynthesisResult` with refinements | `SYNTHESIS_GLOBALS_UNIFIED`<br/>`SYNTHESIS_STRUCTS_SYNTHESIZED`<br/>`SYNTHESIS_NAMES_REFINED` |
| **EXPORT** | `_run_export()` | Generate output files, write to Ghidra DB | `ExportData` aggregation | `analysis.json`, `decompiled.c`, `events.log` | `EXPORT_FILE` |

**Sources:** [kong/agent/supervisor.py:149-199](), [kong/agent/events.py:1-50]()

---

## Data Dependencies Between Phases

Each phase produces data that subsequent phases consume. The `Supervisor` maintains these data structures throughout the pipeline:

```mermaid
graph LR
    subgraph "Phase 1: TRIAGE"
        T1["TriageAgent.run()"]
        T2["TriageResult"]
    end
    
    subgraph "Supervisor State"
        queue["self.queue: WorkQueue"]
        functions["self.functions: list[FunctionInfo]"]
        binary_info["self.binary_info: BinaryInfo"]
        strings["self.strings: list[StringEntry]"]
        results["self.results: dict[int, FunctionResult]"]
        struct_acc["self.struct_accumulator: StructAccumulator"]
        decomp_cache["self._decompilation_cache: dict[int, str]"]
        synthesis_res["self._synthesis_result: SynthesisResult"]
    end
    
    subgraph "Phase 2: ANALYSIS"
        A1["Analyzer.analyze()"]
        A2["FunctionResult per function"]
    end
    
    subgraph "Phase 3: CLEANUP"
        C1["StructAccumulator.unify()"]
        C2["apply_unified_structs()"]
    end
    
    subgraph "Phase 4: SYNTHESIS"
        S1["SemanticSynthesizer.synthesize()"]
        S2["SynthesisResult"]
    end
    
    subgraph "Phase 5: EXPORT"
        E1["export_source()"]
        E2["export_json()"]
    end
    
    T1 --> T2
    T2 --> queue
    T2 --> functions
    T2 --> binary_info
    T2 --> strings
    
    queue --> A1
    binary_info --> A1
    strings --> A1
    results --> A1
    decomp_cache --> A1
    
    A1 --> A2
    A2 --> results
    A2 --> struct_acc
    
    struct_acc --> C1
    C1 --> C2
    
    results --> S1
    decomp_cache --> S1
    S1 --> S2
    S2 --> synthesis_res
    
    results --> E1
    decomp_cache --> E1
    synthesis_res --> E1
    binary_info --> E1
    
    results --> E2
    binary_info --> E2
```

**Sources:** [kong/agent/supervisor.py:56-82](), [kong/agent/supervisor.py:116-147]()

### Critical Data Structures

#### `TriageResult`
Produced by Phase 1, consumed by Phase 2. Contains:
- `functions: list[FunctionInfo]` — All functions enumerated from the binary [kong/agent/triage.py:19]()
- `queue: WorkQueue` — Functions ordered bottom-up from call graph [kong/agent/triage.py:19]()
- `binary_info: BinaryInfo` — Architecture, compiler, format metadata [kong/agent/triage.py:19]()
- `strings: list[StringEntry]` — All strings extracted from binary [kong/agent/triage.py:19]()
- `matched_count: int` — Number of signature matches [kong/agent/triage.py:19]()

#### `results: dict[int, FunctionResult]`
Central accumulator updated throughout Phase 2. Each `FunctionResult` contains:
- `name: str` — Recovered function name [kong/agent/models.py:16]()
- `signature: str` — Function signature (return type + parameters) [kong/agent/models.py:16]()
- `confidence: int` — LLM confidence score (0-100) [kong/agent/models.py:16]()
- `struct_proposals: list[StructProposal]` — Struct types discovered [kong/agent/models.py:16]()
- `obfuscation_techniques: list[str]` — Detected obfuscation [kong/agent/models.py:16]()

#### `StructAccumulator`
Collects `StructProposal` objects during Phase 2, unified in Phase 3 via `unify()` method. [kong/agent/type_recovery.py:20]()

#### `SynthesisResult`
Produced by Phase 4, applied during Phase 5. Contains:
- `globals: dict[str, str]` — Global variable name mappings [kong/synthesis/semantic.py:29]()
- `structs: list[StructDefinition]` — Cross-function synthesized structs [kong/synthesis/semantic.py:29]()
- `name_refinements: dict[str, str]` — Address → refined function name [kong/synthesis/semantic.py:29]()

**Sources:** [kong/agent/triage.py:19](), [kong/agent/models.py:16](), [kong/agent/type_recovery.py:20](), [kong/synthesis/semantic.py:29]()

---

## Control Flow and State Management

### Execution Entry Point

The `Supervisor.run()` method is the single entry point for the entire pipeline:

```mermaid
sequenceDiagram
    participant CLI as "CLI / TUI"
    participant Sup as "Supervisor"
    participant Phase as "Phase Methods"
    participant Events as "Event Listeners"
    
    CLI->>Sup: run()
    Sup->>Events: RUN_START
    
    Sup->>Phase: _run_triage()
    Phase->>Events: PHASE_START (TRIAGE)
    Phase->>Events: TRIAGE_* events
    Phase->>Events: PHASE_COMPLETE (TRIAGE)
    
    Sup->>Phase: _run_analysis()
    Phase->>Events: PHASE_START (ANALYSIS)
    loop "For each function"
        Phase->>Events: FUNCTION_START
        Phase->>Events: FUNCTION_COMPLETE
    end
    Phase->>Events: PHASE_COMPLETE (ANALYSIS)
    
    Sup->>Phase: _run_cleanup()
    Phase->>Events: PHASE_START (CLEANUP)
    Phase->>Events: CLEANUP_* events
    Phase->>Events: PHASE_COMPLETE (CLEANUP)
    
    Sup->>Phase: _run_synthesis()
    Phase->>Events: PHASE_START (SYNTHESIS)
    Phase->>Events: SYNTHESIS_* events
    Phase->>Events: PHASE_COMPLETE (SYNTHESIS)
    
    Sup->>Phase: _run_export()
    Phase->>Events: PHASE_START (EXPORT)
    Phase->>Events: EXPORT_FILE events
    Phase->>Events: PHASE_COMPLETE (EXPORT)
    
    Sup->>Events: RUN_COMPLETE
    Sup-->>CLI: results dict
```

**Sources:** [kong/agent/supervisor.py:116-147](), [tests/test_agent_supervisor.py:63-74]()

### Pause/Resume Mechanism

The `Supervisor` supports pausing and resuming during the Analysis phase. This is primarily used by the TUI for interactive control:

| Method | Behavior | Used By |
|--------|----------|---------|
| `pause()` | Sets `_paused = True`, clears `_resume_event` | TUI 'p' keybind |
| `resume()` | Sets `_paused = False`, sets `_resume_event` | TUI 'p' keybind |
| `_wait_if_paused()` | Blocks until `_resume_event` is set | Called before each chunk in `_run_analysis()` |

**Sources:** [kong/agent/supervisor.py:97-111]()

### Error Handling

Each phase method wraps its execution in try-except blocks. Errors are handled as follows:

1. **Phase-level errors**: Emitted as `RUN_ERROR` event, pipeline halts [kong/agent/supervisor.py:130-136]()
2. **Function-level errors** (Analysis phase): Captured as `FunctionResult` with `error` field, pipeline continues [tests/test_agent_supervisor.py:168-189]()
3. **Synthesis errors**: Logged, synthesis skipped, pipeline continues

```mermaid
graph TD
    start["Supervisor.run()"]
    triage["_run_triage()"]
    analysis["_run_analysis()"]
    error_event["Emit RUN_ERROR event"]
    raise["raise exception"]
    
    start --> triage
    triage -->|"exception"| error_event
    error_event --> raise
    
    triage -->|"success"| analysis
    analysis -->|"exception"| error_event
    
    func_error["Function analysis error"]
    func_result["FunctionResult(error=str(e))"]
    continue["Continue to next function"]
    
    analysis --> func_error
    func_error --> func_result
    func_result --> continue
```

**Sources:** [kong/agent/supervisor.py:124-136](), [tests/test_agent_supervisor.py:168-189]()

---

## Decompilation Caching

To avoid redundant calls to Ghidra's decompiler, the `Supervisor` maintains a decompilation cache:

```python
# Initialized in __init__
self._decompilation_cache: dict[int, str] = {} [kong/agent/supervisor.py:80]

# Lazy-loaded via getter
def _get_decompilation(self, addr: int) -> str:
    if addr not in self._decompilation_cache:
        self._decompilation_cache[addr] = self.client.get_decompilation(addr)
    return self._decompilation_cache[addr] [kong/agent/supervisor.py:83-86]
```

This cache is populated during:
- **Phase 2 (Analysis)**: When building context for each function
- **Phase 4 (Synthesis)**: When gathering decompilations for cross-function analysis
- **Phase 5 (Export)**: When generating the final `decompiled.c` output

**Sources:** [kong/agent/supervisor.py:80-86]()

---

## Event-Driven Observability

Every phase emits structured events that enable real-time monitoring via TUI or headless console output. The event flow follows this pattern:

```mermaid
graph LR
    subgraph "Event Producers"
        triage["_run_triage()"]
        analysis["_run_analysis()"]
        cleanup["_run_cleanup()"]
        synthesis["_run_synthesis()"]
        export["_run_export()"]
    end
    
    subgraph "Event Emission"
        emit["Supervisor._emit(event)"]
    end
    
    subgraph "Event Listeners"
        tui["TUI Widgets"]
        headless["print_event()"]
        log["events.log"]
    end
    
    triage --> emit
    analysis --> emit
    cleanup --> emit
    synthesis --> emit
    export --> emit
    
    emit --> tui
    emit --> headless
    emit --> log
```

### Event Lifecycle Per Phase

Each phase emits:
1. `PHASE_START` — Phase begins [kong/agent/supervisor.py:151-155]()
2. Phase-specific progress events (e.g., `FUNCTION_COMPLETE`, `CLEANUP_TYPE_CREATED`)
3. `PHASE_COMPLETE` — Phase ends

Example from Analysis phase:

```
PHASE_START (ANALYSIS)
  → FUNCTION_START (0x00401000)
  → FUNCTION_COMPLETE (0x00401000)
  → FUNCTION_START (0x00401050)
  → DEOBFUSCATION_DETECTED (0x00401050)
  → FUNCTION_COMPLETE (0x00401050)
  ...
PHASE_COMPLETE (ANALYSIS)
```

**Sources:** [kong/agent/supervisor.py:88-95](), [kong/agent/events.py:1-50]()

---

## Phase Execution Order Rationale

The strict sequential ordering exists for the following data dependency reasons:

| Dependency | Reason |
|------------|--------|
| **TRIAGE → ANALYSIS** | Analysis requires the work queue (bottom-up ordered), function list, and binary metadata from triage |
| **ANALYSIS → CLEANUP** | Cleanup unifies struct proposals accumulated during analysis |
| **CLEANUP → SYNTHESIS** | Synthesis requires all function results to be finalized and struct types to be unified |
| **SYNTHESIS → EXPORT** | Export applies synthesis refinements to decompilations before writing output files |

Attempting to reorder phases would break these invariants. For example:
- Running SYNTHESIS before ANALYSIS → No function results to synthesize
- Running CLEANUP before ANALYSIS → No struct proposals to unify
- Running EXPORT before SYNTHESIS → Name refinements not applied

**Sources:** [kong/agent/supervisor.py:116-147](), [README.md:76-114]()

---

## Statistics Tracking

The `Supervisor` maintains an `AnalysisStats` object that tracks metrics across all phases:

```mermaid
graph TB
    stats["AnalysisStats"]
    
    triage_metrics["Triage Metrics:<br/>- total_functions<br/>- signature_matches"]
    analysis_metrics["Analysis Metrics:<br/>- analyzed<br/>- named<br/>- renamed<br/>- confirmed<br/>- high/medium/low_confidence<br/>- llm_calls<br/>- skipped<br/>- errors"]
    timing["Timing:<br/>- start_time<br/>- end_time<br/>- duration_seconds"]
    
    stats --> triage_metrics
    stats --> analysis_metrics
    stats --> timing
    
    record_result["stats.record_result(FunctionResult)"]
    analysis_metrics -.->|"updated by"| record_result
```

The `record_result()` method is called for each function in Phase 2:

- Increments `analyzed` counter
- Increments confidence bucket (`high_confidence`, `medium_confidence`, `low_confidence`)
- Increments `named` if function has a new name
- Increments `llm_calls` based on `FunctionResult.llm_calls`
- Increments `skipped` or `errors` if applicable

**Sources:** [kong/agent/supervisor.py:68](), [kong/agent/models.py:9](), [tests/test_agent_supervisor.py:191-195]()

---

## Next Steps

For detailed information on each phase:

- [Phase 1: Triage](#5.1) — Function enumeration, signature matching, call graph construction
- [Phase 2: Analysis](#5.2) — Bottom-up function analysis, context building, LLM interaction
- [Phase 3: Cleanup](#5.3) — Struct unification, signature retry logic
- [Phase 4: Synthesis](#5.4) — Cross-function semantic analysis and name refinement
- [Phase 5: Export](#5.5) — Output file generation and Ghidra DB writeback

For implementation details of core components, see [Supervisor](#4.1) and [Analyzer](#4.2).

**Sources:** [README.md:37-41](), [kong/agent/supervisor.py:1-147]()

---

