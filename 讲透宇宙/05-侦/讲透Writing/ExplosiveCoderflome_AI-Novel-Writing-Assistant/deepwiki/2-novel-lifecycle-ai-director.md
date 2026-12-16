<!-- source: DeepWiki mcp.deepwiki.com · repo ExplosiveCoderflome/AI-Novel-Writing-Assistant · page 2 Novel Lifecycle & AI Director · fetched 2026-11-12 -->

# Novel Lifecycle & AI Director

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TASK.md
- client/src/components/layout/NovelWorkspaceRail.tsx
- client/src/pages/novels/NovelEdit.tsx
- client/src/pages/novels/components/NovelAutoDirectorProgressPanel.tsx
- client/src/pages/novels/components/NovelEditView.types.ts
- client/src/pages/novels/components/NovelTaskDrawer.tsx
- client/src/pages/novels/components/novelAutoDirectorProgressPanelQueryKeys.test.mjs
- client/src/pages/novels/novelWorkspaceNavigation.test.mjs
- client/src/pages/novels/novelWorkspaceNavigation.ts
- docs/wiki/workflows/auto-director-runtime.md
- server/src/prompting/registry.ts
- server/src/services/novel/director/NovelDirectorService.ts
- server/src/services/novel/director/projections/DirectorTaskSnapshotService.ts
- server/src/services/novel/workflow/NovelWorkflowService.ts
- server/tests/directorDashboardViewBuilder.test.js
- server/tests/novelDirectorRetry.test.js
- shared/types/novel.ts
- shared/types/novelDirector.ts

</details>



The AI Novel Writing Assistant operates on an **AI-Director model**, where the system acts as a coordinator for planning, execution, and quality control rather than just a simple text completion engine [TASK.md:5-7](). This page provides a high-level overview of the novel's journey from a vague inspiration to a structured, chapter-by-chapter production.

## The End-to-End Lifecycle

The novel creation process is managed by the `NovelDirectorService`, which orchestrates the transition from creative intent to granular scene execution [server/src/services/novel/director/NovelDirectorService.ts:105-146]().

### 1. Conceptualization & Framing
The lifecycle begins in the `NovelCreate` page. The AI Director generates **Director Candidates**—multiple sets of titles, themes, and "Book Contracts" (target audience, selling points, and first 30-chapter promises) [shared/types/novelDirector.ts:57-78]().
*   **For details, see [Novel Creation & Director Candidates](#2.1).**

### 2. Macro Planning
Once a direction is confirmed, the system enters the **Story Macro** phase. It decomposes the idea into a structured foundation using the `StoryMacroPlanService` [server/src/services/novel/director/NovelDirectorService.ts:39-42](). This includes world-building axioms and a dynamic character cast.
*   **For details, see [Director Pipeline Phases](#2.2).**

### 3. Volume Strategy & Skeleton
Long-form narratives are divided into **Volumes**. The Director creates a **Volume Strategy** and a **Volume Skeleton** (opening hooks, pressure sources, and payoffs for each volume) via the `NovelVolumeService` [server/src/services/novel/director/NovelDirectorService.ts:112]().

### 4. Structured Outline & Chaptering
The "Skeleton" is expanded into a **Beat Sheet** (rhythm board) and then into a specific **Chapter List**. This phase bridges the gap between high-level plot points and actionable writing tasks [server/tests/novelDirectorRetry.test.js:144-168]().

### 5. Chapter Execution & Runtime
The **Chapter Runtime** handles the actual generation. It assembles a context package to drive the LLM through a `draft` -> `review` -> `repair` loop [TASK.md:15-18](). The `NovelDirectorAutoExecutionRuntime` manages this for batch processing [server/src/services/novel/director/NovelDirectorService.ts:119-141]().
*   **For details, see [Novel Edit Workspace (Frontend)](#2.3).**

### 6. Workflow Task Management
As chapters are written, the system updates the story state. If the quality falls below thresholds, the system applies a "Quality Budget" (patch -> rewrite -> replan) [shared/types/novelDirector.ts:141-174]().
*   **For details, see [Workflow Task Management](#2.4).**

---

## AI Director System Architecture

The AI Director is the orchestration layer that manages transitions between phases. It supports primary run modes such as `full_book_autopilot` (completely automated) and `auto_to_ready` (stops after planning) [shared/types/novelDirector.ts:82-89]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level creative concepts (Natural Language Space) map to specific system entities and data models (Code Entity Space).

**Diagram: Concept-to-Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space (User Intent)"]
        A["FuzzyInspiration"]
        B["BookDirection"]
        C["StoryRules"]
        D["CharacterGrowth"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (System Implementation)"]
        A --> E["NovelCreate.tsx"]
        B --> F["BookContract"]
        C --> G["StoryConstraintEngine"]
        D --> H["CharacterTimeline"]
        
        F --> I["NovelDirectorService"]
        G --> I
        H --> I
    end
    
    I --> J["Prisma.Novel"]
    I --> K["Prisma.VolumePlan"]
    I --> L["NovelWorkflowTask"]
end
```
**Sources:** [server/src/services/novel/director/NovelDirectorService.ts:105-146](), [shared/types/novel.ts:145-186](), [shared/types/novelDirector.ts:192-200](), [shared/types/novelWorkflow.ts:17-18]()

---

## Lifecycle State Machine

The progression of a novel is tracked via `NovelWorkflowCheckpoint` and `ChapterStatus`. The system uses a "Takeover" mechanism in the `NovelEdit.tsx` UI to prevent conflicts while the AI Director is running background tasks [client/src/pages/novels/NovelEdit.tsx:106-123]().

**Diagram: Novel Progress & UI Takeover Flow**
```mermaid
stateDiagram-v2
    [*] --> candidate_selection_required: "Novel Created"
    candidate_selection_required --> book_contract_ready: "Confirm Direction"
    book_contract_ready --> character_setup_required: "Generate Cast"
    character_setup_required --> volume_strategy_ready: "Approve Characters"
    volume_strategy_ready --> chapter_batch_ready: "Generate Skeleton"
    
    state "AITakeoverMode" as Takeover {
        chapter_batch_ready --> Running: "NovelDirectorAutoExecutionRuntime"
        Running --> quality_repair: "Quality Check Fail"
        quality_repair --> Running: "Auto Repair"
    }
    
    Running --> workflow_completed: "Final Audit Passed"
    workflow_completed --> [*]

    note right of Takeover
        UI uses NovelEditTakeoverState
        managed by useNovelEditWorkflow
    end
```
**Sources:** [client/src/pages/novels/components/NovelAutoDirectorProgressPanel.tsx:123-152](), [client/src/pages/novels/NovelEdit.tsx:71-74](), [shared/types/novelDirector.ts:141-152]()

---

## Summary of Major Components

| Component | Code Identifier | Responsibility |
| :--- | :--- | :--- |
| **Director Task** | `NovelAutoDirectorTaskSummary` | Tracks background progress and current stage [shared/types/novel.ts:114-130](). |
| **Checkpoints** | `NovelWorkflowCheckpoint` | Defines "Hard Gates" where the system pauses for user input [client/src/pages/novels/components/NovelAutoDirectorProgressPanel.tsx:123-152](). |
| **Execution Plan** | `DirectorAutoExecutionPlan` | Defines the scope (chapters/volumes) for automated writing [shared/types/novelDirector.ts:192-200](). |
| **Quality Ledger** | `DirectorQualityLoopBudgetLedger` | Tracks repair attempts and prevents infinite loops [shared/types/novelDirector.ts:176-179](). |
| **Takeover State** | `NovelEditTakeoverState` | Manages frontend UI locking during AI execution [client/src/pages/novels/components/NovelEditView.types.ts:74](). |

**Sources:** [shared/types/novel.ts](), [shared/types/novelDirector.ts](), [client/src/pages/novels/NovelEdit.tsx]()

---

