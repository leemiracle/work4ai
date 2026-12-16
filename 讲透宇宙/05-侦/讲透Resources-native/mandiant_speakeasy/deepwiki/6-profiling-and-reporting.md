<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/speakeasy · page 6 Profiling and Reporting · fetched 2026-11-16 -->

# Profiling and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/profiler.py](speakeasy/profiler.py)
- [speakeasy/profiler_events.py](speakeasy/profiler_events.py)
- [speakeasy/report.py](speakeasy/report.py)
- [speakeasy/winenv/api/api.py](speakeasy/winenv/api/api.py)
- [speakeasy/winenv/api/kernelmode/ntoskrnl.py](speakeasy/winenv/api/kernelmode/ntoskrnl.py)
- [tests/test_error_context.py](tests/test_error_context.py)
- [tests/test_profiler_artifacts.py](tests/test_profiler_artifacts.py)

</details>



This document explains how Speakeasy collects behavioral telemetry during emulation and generates structured analysis reports. The profiling system captures API calls, file/registry/network operations, memory accesses, and runtime artifacts into a hierarchical data model that can be serialized to JSON.

For information about the hook system that generates profiling events, see [Hooking and Instrumentation](#2.5). For configuration options controlling profiling behavior, see [Configuration System](#7.1).

## Purpose and Scope

The profiling and reporting subsystem has two primary responsibilities:

1.  **Event Collection**: Recording behavioral events during emulation runs through the `Profiler` class.
2.  **Report Generation**: Transforming collected events and artifacts into structured `Report` objects for JSON serialization.

The profiling system bridges runtime execution state with persistent analysis artifacts. For detailed technical implementation of these systems, see the following child pages:

*   **[Event Collection System](#6.1)**: Details on the `Profiler` class, `ArtifactStore`, and specific event types (API, File, Registry, Network).
*   **[Report Generation](#6.2)**: Details on the `Report` Pydantic models, JSON schema, and how execution data is mapped to the final output.

## Core Architecture

The profiling system organizes behavioral data around execution primitives called "runs". Each run represents a distinct execution context (thread entry, exported function, callback) and maintains its own event timeline and telemetry.

```mermaid
graph TB
    subgraph "Emulation Layer"
        EMU["BinaryEmulator / WindowsEmulator"]
        HOOKS["Hook Handlers"]
    end
    
    subgraph "Profiler Core"
        PROF["Profiler"]
        RUNS["runs: list[Run]"]
        CURR["Current Run"]
    end
    
    subgraph "Per-Run Telemetry"
        RUN["Run"]
        EVENTS["events: list[AnyEvent]"]
        COV["coverage: set[int]"]
        SYMACCESS["sym_access: dict[int, MemAccess]"]
        DYNCOD["dyn_code: dict"]
        DROPPED["dropped_files: list"]
    end
    
    subgraph "Binary Data Store"
        ASTORE["ArtifactStore"]
        DEDUPE["SHA-256 Deduplication"]
    end
    
    subgraph "Report Output"
        REPORT["Report"]
        ENTRYPTS["entry_points: list[EntryPoint]"]
        DATAMAP["data: dict[sha256, DataArtifact]"]
    end
    
    EMU --> HOOKS
    HOOKS -->|"record_api_event()"| PROF
    HOOKS -->|"record_file_access_event()"| PROF
    HOOKS -->|"record_registry_access_event()"| PROF
    
    PROF --> CURR
    PROF --> RUNS
    PROF --> ASTORE
    
    CURR --> RUN
    RUN --> EVENTS
    RUN --> COV
    RUN --> SYMACCESS
    
    ASTORE --> DEDUPE
    
    PROF -->|"get_report()"| REPORT
    RUNS --> ENTRYPTS
    ASTORE --> DATAMAP
    REPORT --> ENTRYPTS
    REPORT --> DATAMAP
```

**Sources**: [speakeasy/profiler.py:91-151](), [speakeasy/report.py:575-676]()

### The Profiler Class

The `Profiler` class serves as the central event collection hub. It is instantiated once per emulation session and persists across all runs. It manages the `ArtifactStore` for deduplicating binary data such as written files or network buffers.

| Component | Type | Purpose |
| :--- | :--- | :--- |
| `runs` | `list[Run]` | Collection of all execution primitives tracked. |
| `artifact_store` | `ArtifactStore` | Binary data deduplication store using SHA-256. |
| `strings` | `dict` | Static and runtime-decoded string extractions. |
| `meta` | `dict` | Top-level metadata (arch, errors, input info). |

**Sources**: [speakeasy/profiler.py:133-151](), [speakeasy/profiler.py:151-151]()

### The Run Class

Each `Run` object represents one execution primitive. Runs are created for module entry points, thread starts, and exported function calls. They store the instruction count, API call history, and memory access patterns specific to that execution context.

**Sources**: [speakeasy/profiler.py:91-125]()

## Event Collection System

The profiler exposes specialized recording methods for each event category. These are typically called by API handlers or memory hooks.

*   **API Events**: Logged via `record_api_event`, capturing arguments and return values.
*   **Resource Access**: `record_file_access_event` and `record_registry_access_event` track I/O.
*   **Memory/Process**: Events for allocation (`MEM_ALLOC`), protection changes (`MEM_PROTECT`), and thread injection (`THREAD_INJECT`).
*   **Artifacts**: Binary data is passed to the `ArtifactStore` via `put_binary_data`.

For details on event types and merging logic, see **[Event Collection System](#6.1)**.

**Sources**: [speakeasy/profiler.py:227-251](), [speakeasy/profiler.py:190-196](), [speakeasy/profiler_events.py:6-39]()

## Report Generation

Report generation transforms the internal state of the `Profiler` and its `Run` objects into a hierarchical Pydantic model.

*   **Entry Points**: Each `Run` becomes an `EntryPoint` in the report, containing its own event list and coverage data.
*   **Memory Layout**: A snapshot of the virtual address space, including loaded modules and memory regions.
*   **Metadata**: Includes SHA-256 of the input, emulation runtime, and any top-level errors.
*   **JSON Schema**: The report uses custom serializers (e.g., `hex_serializer`) to ensure integers are represented as hex strings in the final JSON.

For details on the report schema and serialization, see **[Report Generation](#6.2)**.

**Sources**: [speakeasy/profiler.py:632-803](), [speakeasy/report.py:9-60](), [speakeasy/report.py:458-572]()

## Error Tracking

Speakeasy provides enriched error context when emulation fails. The `ErrorInfo` model captures the faulting instruction, register state, stack trace, and a human-readable `context_summary`.

```mermaid
graph LR
    subgraph "ErrorInfo Structure"
        TYPE["type: str"]
        PC["pc: HexInt"]
        INSTR["instr: str"]
        REGS["regs: dict"]
        STACK["stack: list"]
        SUMM["context_summary: str"]
    end
    
    TYPE ---|"invalid_read"| PC
    PC --- INSTR
    INSTR --- REGS
    REGS --- STACK
    STACK --- SUMM
```

**Sources**: [speakeasy/report.py:133-219](), [tests/test_error_context.py:47-86]()

---

