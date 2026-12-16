<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 2 MemoryCore: Memory Pipeline · fetched 2026-11-19 -->

# MemoryCore: Memory Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/README.md](MemoryCore/README.md)
- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The **MemoryCore Memory Pipeline** is the data distillation engine of the TencentDB Agent Memory system. It implements a multi-layered "Semantic Pyramid" (L0→L1→L2→L3) that transforms raw, high-velocity conversation streams into structured, long-term user personas.

The pipeline is designed to offload the cognitive burden from the LLM by moving information from the "Natural Language Space" (raw chat) into a "Code Entity Space" (structured records and scene blocks) that can be efficiently searched and injected.

## Pipeline Architecture Overview

The pipeline operates as a series of asynchronous stages, each increasing the abstraction level of the data. The configuration for these layers is defined in `MemoryCore/src/config.ts`, covering `CaptureConfig` (L0), `ExtractionConfig` (L1), and `PersonaConfig` (L2/L3) [MemoryCore/src/config.ts:18-64]().

### Semantic Pyramid Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L0["L0:RawCapture"]
    end

    subgraph "CodeEntitySpace(Structured)"
        L1["L1:AtomicRecords"]
        L2["L2:SceneBlocks"]
        L3["L3:UserPersona"]
    end

    L0 -- "LLMExtraction(ExtractionConfig)" --> L1
    L1 -- "SceneExtractor" --> L2
    L2 -- "PersonaGenerator" --> L3

    %% Code Entity Links
    L0 -.-> |"CaptureConfig"| L0_Files["JSONL/SQLite(l0_vec)"]
    L1 -.-> |"ExtractionConfig"| L1_Store["SQLite(l1_records)/TCVDB"]
    L2 -.-> |"PersonaConfig"| L2_Files["scene_blocks/*.md"]
    L3 -.-> |"PersonaConfig"| L3_File["persona.md"]
```
**Sources:** [MemoryCore/src/config.ts:18-64](), [MemoryCore/index.ts:5-8]()

---

## Data Lifecycle Layers

### [L0: Conversation Recording](#2.1)
The entry point of the pipeline. It intercepts agent interactions via the `agent_end` hook and performs "Auto-Capture". Messages are sanitized and persisted as raw logs. Retention is controlled by `l0l1RetentionDays` [MemoryCore/src/config.ts:27-34]().
*   **Key Logic:** Managed via `CaptureConfig` which supports excluding specific agents and handling deduplication via position slices [MemoryCore/src/config.ts:18-24]().
*   **Storage:** Local filesystem or object storage (COS) via `IStorageBackend` [MemoryCore/src/core/storage/types.js:1-1](). The `LocalStorageBackend` is used by default [MemoryCore/src/core/storage/local-backend.js:1-1]().
*   **Details:** See [L0: Conversation Recording](#2.1).

### [L1: Memory Extraction and Deduplication](#2.2)
L1 converts raw dialogue into "Atomic Memories"—short, structured facts. It uses a smart deduplication process to prevent redundant storage [MemoryCore/src/config.ts:40-41]().
*   **Key Logic:** Controlled by `ExtractionConfig`, including `maxMemoriesPerSession` limits and a quality gate to decide if extraction should proceed [MemoryCore/src/config.ts:37-48]().
*   **Storage:** Vector-capable stores (SQLite FTS5/sqlite-vec or `TcvdbConfig`) for semantic recall [MemoryCore/src/config.ts:161-168]().
*   **Details:** See [L1: Memory Extraction and Deduplication](#2.2).

### [L2: Scene Extraction](#2.3)
L1 records are grouped into "Scenes". The `SceneExtractor` organizes these into Markdown blocks, providing a narrative structure easier for LLMs to navigate.
*   **Key Logic:** Configured via `PersonaConfig`, which defines `maxScenes`, `sceneBackupCount`, and uses a `BackupManager` for fail-soft recovery [MemoryCore/src/config.ts:54-59]().
*   **Storage:** Scene blocks managed by the storage backend resolved via `initDataDirectories` [MemoryCore/src/utils/pipeline-factory.js:42-42]().
*   **Details:** See [L2: Scene Extraction](#2.3).

### [L3: Persona Generation](#2.4)
The pinnacle of the pyramid. The `PersonaGenerator` synthesizes scene blocks into a unified user profile (`persona.md`).
*   **Key Logic:** Triggered based on the `triggerEveryN` new memories threshold and integrated with `CheckpointManager` for incremental updates [MemoryCore/src/config.ts:51-53]().
*   **Storage:** `persona.md` with versioning support and remote profile-sync consistency [MemoryCore/src/core/profile/profile-sync.js:1-1]().
*   **Details:** See [L3: Persona Generation](#2.4).

---

## Pipeline Scheduling and Control

The transition between layers is managed by the `PipelineTriggerConfig` [MemoryCore/src/config.ts:67-82](). The `MemoryPipelineManager` ensures that resource-intensive LLM extractions do not block the main conversation flow and are executed during idle periods or specific intervals.

| Feature | Mechanism | Code Reference |
| :--- | :--- | :--- |
| **L1 Trigger** | `everyNConversations` or `l1IdleTimeoutSeconds`. | [MemoryCore/src/config.ts:68-73]() |
| **L2 Trigger** | `l2DelayAfterL1Seconds` or `l2MinIntervalSeconds`. | [MemoryCore/src/config.ts:74-77]() |
| **Warmup Mode** | `enableWarmup`: exponential threshold for new sessions. | [MemoryCore/src/config.ts:70-71]() |
| **Active Window** | `sessionActiveWindowHours`: stops polling for old sessions. | [MemoryCore/src/config.ts:80-81]() |

### System Entity Map (Code to Pipeline)

This diagram maps the logical pipeline stages to the primary classes and configuration providers used in the codebase.

```mermaid
graph LR
    subgraph "Scheduling(PipelineTriggerConfig)"
        Manager["MemoryPipelineManager"]
    end

    subgraph "Execution&Config"
        L1_Proc["ExtractionConfig"]
        L2_Proc["PersonaConfig(L2)"]
        L3_Proc["PersonaConfig(L3)"]
    end

    subgraph "Infrastructure(PipelineFactory)"
        VDB[("TcvdbConfig/SQLite")]
        COS[("LocalStorageBackend/COS")]
    end

    Manager --> L1_Proc
    Manager --> L2_Proc
    Manager --> L3_Proc

    L1_Proc --> VDB
    L2_Proc --> COS
    L3_Proc --> COS
```
**Sources:** [MemoryCore/src/config.ts:67-82](), [MemoryCore/src/core/storage/local-backend.js:1-1](), [MemoryCore/src/utils/pipeline-factory.js:42-42]()

For more information on how these components are wired together, see [Pipeline Scheduling and Lifecycle](#2.5).

---

