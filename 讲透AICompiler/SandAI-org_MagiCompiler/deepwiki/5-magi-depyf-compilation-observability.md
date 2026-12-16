<!-- source: DeepWiki mcp.deepwiki.com · repo SandAI-org/MagiCompiler · page 5 magi_depyf: Compilation Observability · fetched 2026-11-17 -->

# magi_depyf: Compilation Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/WhyMagiDepyf.md](docs/WhyMagiDepyf.md)
- [magi_compiler/magi_depyf/__init__.py](magi_compiler/magi_depyf/__init__.py)

</details>



`magi_depyf` is the dedicated compilation observability and debugging framework for `MagiCompiler`. It provides a structured, deterministic way to inspect the complex lifecycle of a model as it moves through TorchDynamo tracing, FX graph transformations, and Inductor codegen.

While `magi_depyf` can be used as a standalone tool for plain `torch.compile` debugging, its primary role is as the internal telemetry engine for `magi_compile`. It captures events, decompiles Python bytecode into readable source, and persists graph snapshots to disk for post-mortem analysis.

### High-Level Architecture

The framework consists of three primary subsystems that hook into different stages of the compilation pipeline:

1.  **Timeline Event System**: Captures high-level lifecycle events (e.g., graph splitting, pass execution) and streams them to a structured log.
2.  **Bytecode Decompiler**: A robust engine that converts compiled Python bytecode back into human-readable source code, essential for understanding Dynamo-generated functions.
3.  **Inspection and Artifact Capture**: Manages the filesystem layout, session state, and the persistence of FX graphs and Inductor-generated code.

### Observability Flow

The following diagram illustrates how `magi_depyf` components interact with the `MagiCompiler` pipeline:

**Compilation Observability Pipeline**
```mermaid
graph TD
    subgraph "MagiCompiler Core"
        MC["@magi_compile"] --> TD["TorchDynamo Tracing"]
        TD --> MB["Magi Backend / Graph Splitting"]
        MB --> IC["Inductor Codegen"]
    end

    subgraph "magi_depyf Framework"
        CS["CaptureSession (inspect)"] -- "intercepts" --> TD
        TL["Timeline Subsystem"] -- "logs" --> MB
        DC["Decompiler"] -- "processes" --> CS
        WR["Artifact Writer"] -- "persists" --> FS[("Filesystem Output")]
    end

    TD -.-> CS
    MB -.-> TL
    IC -.-> WR
    DC -.-> WR
    TL -.-> WR
```
Sources: [magi_compiler/magi_depyf/__init__.py:15-18](), [docs/WhyMagiDepyf.md:12-21]()

---

### [Timeline Event System](#5.1)

The timeline subsystem is responsible for answering "what happened and when" during compilation. It uses a structured event model to track the progress of both the full graph and individual subgraphs.

*   **Lifecycle Hooks**: Uses the `observe_lifecycle` decorator to wrap compiler functions.
*   **Event Naming**: Follows a strict `[scope]_[status]_[stage]` pattern (e.g., `fullgraph_before_graph_split`, `subgraph_0_after_PostGradPassManager`).
*   **Structured Output**: Events are streamed to `timeline.jsonl`, while associated artifacts (like graph strings) are stored in a numbered `files/` directory.

For details on event schemas and lifecycle hooks, see [Timeline Event System](#5.1).

Sources: [docs/WhyMagiDepyf.md:104-132]()

---

### [Bytecode Decompiler](#5.2)

Because `torch.compile` often generates new Python functions at runtime, standard debugging tools cannot show the source code. The `magi_depyf` decompiler solves this by translating Python bytecode back into valid Python source.

*   **Orchestration**: The `Decompiler` class manages the `DecompileContext` and uses a `HandlerRegistry` to dispatch instructions.
*   **Instruction Handlers**: Specific logic for handling arithmetic, control flow (jumps/loops), and container operations.
*   **Source Emitter**: Formats the recovered logic into clean, indented Python code.

For details on the decompiler implementation and instruction mapping, see [Bytecode Decompiler](#5.2).

Sources: [magi_compiler/magi_depyf/__init__.py:17-17](), [magi_compiler/magi_depyf/decompile/__init__.py:1-22]()

---

### [Inspection and Artifact Capture](#5.3)

The `inspect` subsystem provides the user-facing API and the persistence logic for all captured data. It organizes the output into a hierarchical directory structure that mirrors the model's compilation state.

*   **CaptureSession**: A context-aware manager that intercepts bytecode events during Dynamo's execution.
*   **explain_compilation**: The primary manual entry point for developers to wrap `torch.compile` calls.
*   **Artifact Tree**: Produces the `compiled_functions/` directory, which includes `overview.md` summaries, `guards.txt` for cache invalidation debugging, and `piecewise_subgraphs/` snapshots.

For details on the filesystem layout and session management, see [Inspection and Artifact Capture](#5.3).

Sources: [docs/WhyMagiDepyf.md:134-160](), [magi_compiler/magi_depyf/inspect/__init__.py:1-20]()

---

### Recommended Debugging Workflow

When a compilation failure or performance regression occurs, `magi_depyf` artifacts should be inspected in the following order:

| Step | Artifact | Purpose |
| :--- | :--- | :--- |
| 1 | `timeline.jsonl` | Verify the sequence of events and identify where the pipeline stopped. |
| 2 | `files/NNNN_*/attributes.json` | Check for `failed` status and error metadata in specific stages. |
| 3 | `decompiled_code.py` | Inspect the source of the function Dynamo actually captured. |
| 4 | `overview.md` | Review the final structure of subgraphs and their cache status. |

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        ES["TimelineEventSystem"]
        DI["DecompilerInterface"]
        CS["CaptureSession"]
    end

    subgraph "Filesystem Artifacts"
        TLJ["timeline.jsonl"]
        DCP["decompiled_code.py"]
        OMD["overview.md"]
    end

    ES -- "emits" --> TLJ
    DI -- "generates" --> DCP
    CS -- "coordinates" --> OMD
```
Sources: [docs/WhyMagiDepyf.md:161-176]()

---

