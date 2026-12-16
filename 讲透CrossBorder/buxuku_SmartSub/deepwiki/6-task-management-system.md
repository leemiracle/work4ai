<!-- source: DeepWiki mcp.deepwiki.com · repo buxuku/SmartSub · page 6 Task Management System · fetched 2026-11-17 -->

# Task Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/background.ts](main/background.ts)
- [main/helpers/dubbing/textNormalization.ts](main/helpers/dubbing/textNormalization.ts)
- [main/helpers/speakerDiarization/alignment.ts](main/helpers/speakerDiarization/alignment.ts)
- [main/helpers/taskManager.ts](main/helpers/taskManager.ts)
- [main/helpers/taskProcessor.ts](main/helpers/taskProcessor.ts)
- [main/helpers/whisper.ts](main/helpers/whisper.ts)
- [renderer/components/CommandPalette.tsx](renderer/components/CommandPalette.tsx)
- [renderer/components/Layout.tsx](renderer/components/Layout.tsx)
- [scripts/test-speaker-diarization.ts](scripts/test-speaker-diarization.ts)
- [types/index.ts](types/index.ts)
- [types/speakerDiarization.ts](types/speakerDiarization.ts)
- [types/taskSnapshot.ts](types/taskSnapshot.ts)

</details>



The Task Management System coordinates work items, project state persistence, configuration snapshots, recipes, stage scheduling, and human review gates [main/helpers/taskManager.ts:1-206](), [types/taskSnapshot.ts:1-46](). It serves as the orchestrator between user intent, wizard-driven task configuration, and backend execution pipelines.

For deep technical details, see the child pages:
- [Task Wizard and Configuration Surfaces](#6.1) — TaskWizard, InlineConfigBar/SnapshotConfigBar, AdvancedSheet, AI refine controls and validation of task configuration.
- [Task Execution, Progress and Gates](#6.2) — Stage state machine, taskManager persistence, progress/status IPC events, gate docking for subtitle and dubbing review, completion banner and logs.

```mermaid
flowchart TD
    User["User"] --> Wizard["Task Wizard & Configuration Surfaces"]
    Wizard --> Snapshot["Task Snapshot & Recipes"]
    Snapshot --> Manager["Task Manager & Persistence"]
    Manager --> Execution["Stage Scheduling & Execution"]
    Execution --> Gates["Human Review Gates"]
```
Sources: [main/helpers/taskManager.ts:1-206](), [types/taskSnapshot.ts:1-46]()

---

## Task Projects, Work Items, and Recipes

SmartSub models user operations around persistent work items and task projects (`TaskProject` / `WorkItem`). Work items encapsulate file lists, pipeline metadata, and configuration snapshots that allow tasks to survive application restarts and system crashes [main/helpers/taskManager.ts:53-106]().

Recipes and configuration snapshots freeze execution parameters once a pipeline starts (especially for complex workflows involving dubbing, composition, or speaker diarization) [types/taskSnapshot.ts:1-34](). This ensures that retries or background processing operate against a deterministic, immutable state.

```mermaid
flowchart LR
    WorkItem["WorkItem Store"] --> Project["TaskProject Mapping"]
    Project --> PipelineFiles["Pipeline Files State"]
    PipelineFiles --> Snapshot["PinnableTaskConfigSnapshot"]
```
Sources: [main/helpers/taskManager.ts:35-50](), [types/taskSnapshot.ts:7-16]()

Sources: [main/helpers/taskManager.ts:1-206](), [types/taskSnapshot.ts:1-46]()

---

## 6.1 Task Wizard and Configuration Surfaces

The configuration architecture relies on guided wizards (`TaskWizard`), inline bars (`InlineConfigBar`/`SnapshotConfigBar`), and advanced sheets (`AdvancedSheet`) to capture user requirements. Validation rules enforce boundaries between text-only tasks, transcription pipelines, and advanced dubbing flows.

For detailed information on form components, validation logic, and AI refinement controls, see [Task Wizard and Configuration Surfaces](#6.1).

Sources: [types/taskSnapshot.ts:1-46](), [types/speakerDiarization.ts:93-117]()

---

## 6.2 Task Execution, Progress and Gates

Task execution is governed by a stage state machine managed in the main process via `taskManager` and `taskProcessor`. Progress and status IPC events stream telemetry back to the renderer, while gate docking mechanisms halt execution for subtitle and dubbing human review before final composition and export.

For detailed information on the stage state machine, persistence, IPC events, and review gates, see [Task Execution, Progress and Gates](#6.2).

Sources: [main/helpers/taskProcessor.ts:32-66](), [main/helpers/taskManager.ts:53-106]()

---

