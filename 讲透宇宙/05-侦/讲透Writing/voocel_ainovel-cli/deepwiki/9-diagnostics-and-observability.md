<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 9 Diagnostics and Observability · fetched 2026-11-12 -->

# Diagnostics and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/evaluation-system.md
- docs/observability.md
- docs/refactor-flow-driven.md
- internal/diag/diag.go
- internal/diag/export.go
- internal/diag/export_test.go
- internal/diag/planner.go
- internal/diag/planner_test.go
- internal/diag/redact.go
- internal/diag/rules_context.go
- internal/diag/rules_planning.go
- internal/diag/rules_quality.go
- internal/diag/runtime.go
- internal/diag/runtime_rules.go
- internal/diag/runtime_rules_test.go
- internal/diag/snapshot.go
- internal/diag/types.go
- internal/entry/tui/app.go
- internal/entry/tui/panels_activity.go
- internal/entry/tui/report.go
- internal/eval/case.go
- internal/eval/case_test.go
- internal/eval/collect.go
- internal/eval/collect_test.go
- internal/eval/eval.go
- internal/eval/eval_test.go
- internal/eval/grade.go
- internal/eval/grade_test.go
- internal/eval/report.go
- internal/eval/report_test.go
- internal/host/observer.go
- internal/host/observer_events.go
- internal/host/observer_stream.go
- internal/host/observer_test.go
- internal/host/observer_tools.go

</details>



Diagnostics and Observability in `ainovel-cli` provide a multi-layered framework for monitoring agent health, detecting behavioral loops, and auditing narrative consistency. The system adheres to the **Observer Discipline** principle: diagnostics should observe and report but never intervene in the Host's control flow [internal/diag/runtime_rules.go:16-18]().

## 1. The /diag Command and Analysis Pipeline

The `/diag` command triggers a full scan of the project's state and runtime logs. It builds a `Snapshot` of all persisted artifacts and runs them through a suite of `RuleFunc` detectors [internal/diag/diag.go:52-55]().

### Data Flow: From Store to Report
The pipeline follows a functional transformation: `Store` → `Snapshot` → `Report`.

1.  **Snapshot Loading**: `diag.Load` reads all JSON artifacts (Progress, Compass, Characters, etc.) from the `Store` into a read-only `Snapshot` [internal/diag/snapshot.go:37-42](). It distinguishes between "missing data" and "read errors" using the `LoadErrors` slice [internal/diag/snapshot.go:32-33]().
2.  **Rule Execution**: A collection of `allRules` (categorized into Flow, Quality, Planning, and Context) iterates over the snapshot [internal/diag/diag.go:27-50]().
3.  **Finding Aggregation**: Each rule returns a list of `Finding` objects containing severity levels (Critical, Warning, Info) and evidence [internal/diag/diag.go:56-71]().
4.  **Action Planning**: The `Report` includes a list of `Actions` (e.g., `AutoNone`, `AutoPause`) derived from the findings to suggest corrective measures [internal/diag/diag.go:77]().

### Diagnostic Pipeline Architecture
Title: Diagnostic Pipeline Data Flow
```mermaid
graph LR
    subgraph "Persistence Layer"
        A["Store"] --> B["meta/*.json"]
        A --> C["meta/sessions/*.jsonl"]
    end

    subgraph "internal/diag"
        B --> D["Load()"]
        D --> E["Snapshot"]
        E --> F["Analyze()"]
        G["allRules[]"] --> F
        F --> H["Report"]
    end

    subgraph "User Interface"
        H --> I["TUI /diag View"]
        H --> J["diag-export.md"]
    end
```
Sources: [internal/diag/diag.go:51-78](), [internal/diag/snapshot.go:37-42]()

---

## 2. Runtime Observability and Capture

While `Analyze` focuses on creative artifacts, `CaptureRuntime` focuses on the mechanical health of the LLM interactions. It extracts signals from session logs and the internal `checkpoints.jsonl` [internal/diag/runtime.go:80-87]().

### Key Metrics Collected
*   **StuckStep**: Detected by counting consecutive identical `scope.step` entries in the checkpoint log [internal/diag/runtime.go:90-108]().
*   **Repeats**: Aggregates tool calls and errors within a `repeatWindow` (last 150 events) to identify "Death Loops" without being triggered by long-running normal operations [internal/diag/runtime.go:21-25]().
*   **DupContent**: Tracks SHA256 hashes of generated text to detect if the model is repeating the same prose [internal/diag/runtime.go:213-230]().
*   **LogKinds**: Scans structural signals like `stream_idle` or `stop_guard` [internal/diag/runtime.go:259-260]().

### Runtime Signal Extraction
Title: Runtime Signal Extraction (Code Entity Space)
```mermaid
graph TD
    subgraph "internal/store"
        ST["Store"]
        CP["CheckpointStore"]
        SS["SessionStore"]
    end

    subgraph "internal/diag"
        CR["CaptureRuntime()"]
        RC["RuntimeCapture (Struct)"]
        AC["analyzeCheckpoints()"]
        CS["captureSessions()"]
        CL["captureLog()"]
    end

    ST --> CP
    ST --> SS
    CP --> AC
    SS --> CS
    CS --> RC
    AC --> RC
    CL --> RC
    RC --> RD["Diagnose()"]
```
Sources: [internal/diag/runtime.go:80-87](), [internal/diag/runtime.go:33-48]()

---

## 3. Behavioral Skeleton Redaction

To facilitate issue reporting without leaking private story content, the system uses a **Behavioral Skeleton** pipeline. It projects `agentcore.Message` objects into `SkelEvent` structures [internal/diag/redact.go:15-26]().

### Redaction Logic (`projectValue`)
The `projectValue` function [internal/diag/redact.go:104-131]() determines what to keep:
*   **Retained**: Structural tokens (numbers, booleans, or short ASCII identifiers like `"premise"`, `"writer"`, or `"7"`) [internal/diag/redact.go:118-122]().
*   **Redacted**: Any string containing Chinese characters, spaces, or exceeding 32 characters is replaced with `<redacted len=... sha=...>` [internal/diag/redact.go:123-130]().
*   **Hashed**: All text blocks are converted to short SHA256 fingerprints to allow loop detection while maintaining privacy [internal/diag/redact.go:155-159]().

Sources: [internal/diag/redact.go:104-131](), [internal/diag/redact.go:15-26]()

---

## 4. Runtime Rule Detectors

Three primary detectors monitor the `RuntimeCapture` for critical failures. These follow the "Observer Discipline" and never produce `Actions`, only `Findings` with `AutoNone` level [internal/diag/runtime_rules.go:16-19]().

| Detector | Rule ID | Threshold | Purpose |
| :--- | :--- | :--- | :--- |
| **RepeatedToolError** | `repeatedErrors` | 8 repeats | Detects when a model provides invalid arguments (e.g., string instead of int) or tool contract violations [internal/diag/runtime_rules.go:50-83](). |
| **StuckStep** | `stuckStep` | 8 repeats | Detects when the `CheckpointStore` fails to advance past a specific step, indicating a logic hang [internal/diag/runtime_rules.go:86-105](). |
| **StreamIdleStorm** | `streamIdleStorm`| 3 events | Detects frequent watchdog kills due to upstream providers not sending tokens (common with "Reasoning" models) [internal/diag/runtime_rules.go:108-124](). |

Sources: [internal/diag/runtime_rules.go:11-14](), [internal/diag/runtime_rules.go:21-25]()

---

## 5. The diag-export.md Format

The system automatically generates a `meta/diag-export.md` file whenever `/diag` is run or a headless run completes [internal/diag/export.go:15-21](). This file is designed for GitHub Issue reporting.

### Export Structure
1.  **Environment**: OS, Arch, Phase, Flow, and Model/Provider mappings [internal/diag/export.go:46-58]().
2.  **Runtime Findings**: Categorized errors (Critical/Warning) from the detectors [internal/diag/export.go:61-76]().
3.  **Raw Signals**: Aggregated repeat counts and log error distributions [internal/diag/export.go:79-119]().
4.  **Skeleton Tail**: The last 80 messages formatted as one-line behavioral summaries (e.g., `[coordinator/assistant] subagent{target: writer}`) [internal/diag/export.go:122-132](), [internal/diag/export.go:145-158]().
5.  **Redaction Audit**: Self-check count of redacted blocks to ensure zero prose leakage [internal/diag/export.go:135-139]().

Sources: [internal/diag/export.go:38-142](), [internal/diag/runtime.go:21-23]()

---

## 6. Host Observer and Event Streaming

The `observer` struct is the primary interface for TUI and logging updates [internal/host/observer.go:65](). It transforms low-level `agentcore.Event` signals into UI-friendly `Event` objects.

### Observer Logic
*   **Event Classification**: The `errorKind` function maps error messages to stable labels like `tool_validation`, `overloaded`, or `network` for filtering [internal/host/observer.go:23-45]().
*   **State Tracking**: The observer maintains `agentState` for all active agents, including turn counts and context window utilization snapshots [internal/host/observer.go:98-106]().
*   **Incremental Thinking**: Tracks thinking blocks via `lastThinkingByAgent` to emit only deltas to the TUI [internal/host/observer.go:79](), [internal/host/observer_events.go:41-58]().
*   **Tool Extraction**: Uses `agentExtractor` to selectively pull specific fields (like chapter content) from tool argument streams to display in the TUI stream panel [internal/host/observer.go:92-96](), [internal/host/observer_stream.go:13-64]().

### Event Flow (Code Entity Space)
Title: Host Observer Event Flow
```mermaid
graph TD
    subgraph "agentcore (Engine)"
        E["Event"]
        P["ProgressPayload"]
    end

    subgraph "internal/host"
        OBS["observer"]
        HTU["handleToolUpdate()"]
        HSD["handleSubagentDelta()"]
        PE["persistEvent()"]
        EV["Event (internal/host/types.go)"]
    end

    subgraph "Output"
        TUI["TUI Model"]
        RQ["RuntimeQueue (Store)"]
    end

    E --> HTU
    P --> HSD
    HTU --> EV
    HSD --> EV
    EV --> TUI
    EV --> PE
    PE --> RQ
```
Sources: [internal/host/observer.go:65-88](), [internal/host/observer_tools.go:14-154](), [internal/host/observer_stream.go:13-64]()

---

## 7. Diagnostic Thresholds

The diagnostic system uses calibrated thresholds to identify creative and mechanical anomalies [internal/diag/diag.go:12-24]().

| Metric | Threshold | Rule Implementation |
| :--- | :--- | :--- |
| **ChronicLowDimension** | < 70 score | `ChronicLowDimension` [internal/diag/diag.go:35]() |
| **ExcessiveRewrites** | > 50% rate | `ExcessiveRewrites` [internal/diag/diag.go:39]() |
| **CompassDrift** | > 15 chapters | `CompassDrift` [internal/diag/diag.go:43]() |
| **WordCountAnomaly** | < 40% or > 250% | `WordCountAnomaly` [internal/diag/diag.go:40]() |
| **HookWeakChain** | < 75 score (3+ ch) | `HookWeakChain` [internal/diag/diag.go:37]() |

Sources: [internal/diag/diag.go:12-24](), [internal/diag/diag.go:27-50]()

---

