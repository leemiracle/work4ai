<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 7 Import, Export, and Simulation · fetched 2026-11-12 -->

# Import, Export, and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/prompts/simulation-merge.md
- assets/prompts/simulation-source.md
- docs/import-pipeline.md
- internal/entry/tui/export.go
- internal/entry/tui/import.go
- internal/host/exp/epub.go
- internal/host/exp/epub_test.go
- internal/host/exp/exporter.go
- internal/host/exp/exporter_test.go
- internal/host/exp/txt.go
- internal/host/exp/txt_test.go
- internal/host/exp/types.go
- internal/host/imp/runner.go
- internal/host/imp/runner_test.go
- internal/host/sim/import.go
- internal/host/sim/runner.go

</details>



This section covers the three horizontal capabilities of `ainovel-cli` that operate outside the primary writing loop. These features allow users to bring existing content into the engine, package completed works for distribution, and refine the AI's writing style through imitation.

```mermaid
graph TD
    subgraph "External Files"
        RawTXT["Raw .txt Novel"]
        RefFiles["Style Reference .txt"]
    end

    subgraph "ainovel-cli Horizontal Layer"
        direction TB
        Importer["internal/host/imp.Run"]
        Exporter["internal/host/exp.Run"]
        Simulator["/simulate Command"]
    end

    subgraph "Code Entity Space (Store)"
        ProgressStore["ProgressStore"]
        DraftsStore["DraftsStore"]
        SimStore["SimulationStore"]
        Foundation["Foundation (Outline/Chars)"]
    end

    RawTXT -->|"/import"| Importer
    Importer -->|Publish Foundation| Foundation
    Importer -->|CommitChapter| DraftsStore
    Importer -->|MarkChapterComplete| ProgressStore

    DraftsStore --> Exporter
    ProgressStore --> Exporter
    Exporter -->|"/export"| FinalBook["Final .txt / .epub"]

    RefFiles -->|scanSources| Simulator
    Simulator -->|SHA256 Fingerprint| SimStore
    SimStore -->|Style Injection| WriterAgent["Writer Agent"]

    %% Sources: [internal/host/imp/runner.go:154-183](), [internal/host/exp/exporter.go:22-58](), [internal/entry/tui/import.go:17-37]()
```

## 7.1 Novel Import
The Import system allows users to migrate existing novels into the `ainovel-cli` ecosystem. Unlike a simple file copy, it is a **multi-stage semantic compilation pipeline** [docs/import-pipeline.md:11-14]() that uses LLMs to reconstruct narrative metadata from raw text.

*   **Semantic Segmentation**: Instead of fragile regex, it uses LLM-based boundary identification to detect chapters, volumes, and front-matter, ensuring full text coverage without silent loss [docs/import-pipeline.md:18-20]().
*   **LLM-Based Foundation**: The engine performs "reverse-engineering" to extract the premise, characters, and world rules using the `import-foundation.md` and `import-chapter-analyzer.md` prompts [internal/host/imp/runner.go:28-33]().
*   **Four-Stage Pipeline**: The process flows through `Ingesting` (file snapshot), `Segmenting` (boundary detection), `Analyzing` (fact extraction), and `Synthesizing` (foundation assembly) [internal/entry/tui/import.go:66-98]().
*   **TUI Modal**: Progress is tracked via a dedicated TUI modal that supports user confirmation (`y`) for high-risk semantic boundaries [internal/entry/tui/import.go:178-182]().

For details, see [Novel Import](#7.1).

## 7.2 Novel Export
The Export system assembles completed chapters into a reader-ready format. It operates as a synchronous pipeline that sanitizes internal drafting artifacts into a clean presentation.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Format Support** | Supports plain TXT and standard EPUB 3 containers. | `exp.Format` [internal/host/exp/types.go:14-19]() |
| **Sanitization** | Removes internal ATX headers (e.g., `# 第 1 章`) to prevent title duplication. | `stripChapterTitleHeader` [internal/host/exp/txt.go:70-79]() |
| **Volume Injection** | Injects volume headers (e.g., `第 1 卷 起源`) for projects with layered outlines. | `renderTXT` [internal/host/exp/txt.go:113-120]() |
| **Atomic Persistence** | Uses a temp-and-rename pattern to ensure file integrity. | `atomicWrite` [internal/host/exp/exporter.go:176-203]() |

For details, see [Novel Export](#7.2).

## 7.3 Style Simulation
Style Simulation allows the engine to imitate specific writing styles by analyzing reference texts, triggered via the `/simulate` command.

*   **Incremental Scanning**: The system traverses reference directories, using SHA256 fingerprints to avoid re-processing unchanged files.
*   **Style Extraction**: Uses the `simulation-source.md` prompt to extract linguistic patterns, pacing, and descriptive habits into a structured profile.
*   **Profile Merging**: When multiple sources are provided, the engine uses `simulation-merge.md` to create a cohesive style guide.
*   **Persistence**: Profiles are stored in the `SimulationStore`, which the `Writer` agent references during chapter drafting.

For details, see [Style Simulation](#7.3).

## Data Flow: From Raw Text to Engine State

The following diagram bridges the gap between external "Natural Language" files and the internal "Code Entities" managed by the `Host`.

```mermaid
sequenceDiagram
    participant User
    participant TUI as internal/entry/tui
    participant Host as internal/host/host.go
    participant Imp as internal/host/imp/runner.go
    participant Store as internal/store/store.go

    User->>TUI: Execute /import <path>
    TUI->>Host: ImportFrom(ctx, opts)
    Host->>Imp: Run(ctx, deps, opts)
    activate Imp
    Note over Imp: Stage: Ingesting & Segmenting
    Imp->>Imp: Analyze boundaries (LLM)
    Imp-->>TUI: Send Event (AwaitingConfirmation)
    User->>TUI: Press 'y' (AcceptSegmentation)
    Imp->>Imp: Analyze Chapters & Synthesize Foundation
    Imp->>Store: Publish Foundation & Chapters
    Imp-->>TUI: Send Event{StageDone}
    deactivate Imp
    TUI->>User: Display "Import Complete"
    
    %% Sources: [internal/host/imp/runner.go:154-183](), [internal/entry/tui/import.go:178-190](), [docs/import-pipeline.md:192-202]()
```

**Sources:**
- `internal/host/imp/runner.go:1-183`
- `internal/host/exp/exporter.go:1-157`
- `internal/host/exp/types.go:1-58`
- `internal/entry/tui/import.go:1-202`
- `internal/host/exp/txt.go:1-137`
- `docs/import-pipeline.md:1-206`

---

