<!-- source: DeepWiki mcp.deepwiki.com · repo ExplosiveCoderflome/AI-Novel-Writing-Assistant · page 3 Volume Planning & Story Structure · fetched 2026-11-12 -->

# Volume Planning & Story Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/pages/novels/hooks/useNovelVolumePlanning.ts
- server/src/prompting/prompts/novel/volume/chapterList.prompts.ts
- server/src/prompting/prompts/novel/volume/contextBlocks.ts
- server/src/prompting/prompts/novel/volume/shared.ts
- server/src/services/novel/novelCoreReviewService.ts
- server/src/services/novel/volume/NovelVolumeService.ts
- server/src/services/novel/volume/chapterTitleDiversity.ts
- server/src/services/novel/volume/volumeChapterListGeneration.ts
- server/src/services/novel/volume/volumeGenerationHelpers.ts
- server/src/services/novel/volume/volumeGenerationOrchestrator.ts
- server/src/services/novel/volume/volumeGenerationSchemas.ts
- server/src/services/novel/volume/volumeModels.ts
- server/tests/chapter-runtime-routes.test.js
- server/tests/novelDirectorChapterTitleRepair.test.js
- server/tests/novelReviewContext.test.js
- server/tests/p0bRealPrismaChain.test.js
- server/tests/volumeChapterListChunking.test.js
- server/tests/volumeChapterTitleDiversity.test.js
- server/tests/volumeGenerationSchemas.test.js

</details>



This section covers the hierarchical planning system that bridges the high-level novel idea with the execution of specific scenes. The system decomposes a novel into a nested structure: **Novel → Volume → Chapter → Scene**, ensuring that every generated paragraph serves a structural purpose defined in the planning phase.

## Hierarchical Planning Overview

The planning system operates across three primary layers of abstraction, managed by the `NovelDirectorService` and specialized planning orchestrators.

| Layer | Entity | Responsibility | Key Service/Component |
| :--- | :--- | :--- | :--- |
| **Macro** | Story Macro | Theme, core conflict, and high-level story beats. | `StoryMacroPlanService` |
| **Meso** | Volume Plan | Pacing, volume-level "promises", and escalation. | `NovelVolumeService` / `VolumeGenerationOrchestrator` |
| **Micro** | Structured Outline | Chapter-by-chapter summaries and task sheets. | `ChapterExecutionContractService` |

### Data Flow & Entity Mapping
The following diagram illustrates how natural language concepts are transformed into structured code entities during the planning lifecycle.

**Diagram: Planning Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Story Idea"]
        B["Volume Arcs"]
        C["Chapter Beats"]
    end

    subgraph "Code Entity Space"
        A --> D["StoryMacroState"]
        D --> E["VolumePlanDocument"]
        E --> F["VolumePlan (Array)"]
        F --> G["Chapter (Entity)"]
    end

    subgraph "Persistence (Prisma)"
        D --- H["Novel Model"]
        F --- I["VolumePlan Model"]
        G --- J["Chapter Model"]
    end

    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
**Sources:** [server/src/services/novel/volume/volumeModels.ts:39-50](), [server/src/services/novel/volume/volumeModels.ts:149-196](), [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:152-164]()

---

## 3.1 Volume Generation Orchestrator
The `VolumeGenerationOrchestrator` is responsible for the transition from a single story idea to a multi-volume structure. It uses a state-merging pattern to incrementally build the `VolumePlanDocument`.

- **Scope Management**: Operations are divided into specific `VolumeGenerationScope` types, including `strategy` (volume count and budget), `skeleton` (hooks and climaxes), `beat_sheet` (rhythmic pacing), and `chapter_list`. [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:1-4](), [server/src/services/novel/volume/volumeGenerationHelpers.ts:104-112]()
- **Budget Allocation**: The `allocateChapterBudgets` and `deriveChapterBudget` functions distribute a total chapter budget across volumes based on their relative importance and existing content. [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:174-181](), [server/src/services/novel/volume/volumeGenerationHelpers.ts:32-35]()
- **Readiness Checks**: Before generation, `assertScopeReadiness` ensures that prerequisite data (like a confirmed strategy) exists before attempting to generate chapter lists. [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:34-46]()

For details, see [Volume Generation Orchestrator](#3.1).

---

## 3.2 Story Macro & Structured Outline
The `StoryMacroPlanService` handles the "Framing" of the book. It uses a constraint engine to ensure that as the story expands, it doesn't violate the core premises established at the start.

- **Decomposition**: The `StoryMacroPlanService` breaks high-level intent into structured plans, ensuring alignment with the `bookContract`. [server/src/services/novel/volume/NovelVolumeService.ts:89-91](), [server/tests/novelReviewContext.test.js:107-118]()
- **Volume Workspace**: The `VolumeWorkspace` acts as a draft area where users can edit volumes and chapters before syncing them to the main chapter list. [server/src/services/novel/volume/volumeModels.ts:39-50](), [server/src/services/novel/volume/NovelVolumeService.ts:151-165]()
- **Beat Sheet Synchronization**: The system synchronizes the `VolumeBeatSheet` with the final `Chapter` list, ensuring that every plot beat is assigned to a specific chapter via `resolveVolumeChapterBeatKey`. [server/src/services/novel/volume/volumeGenerationHelpers.ts:169-191]()

For details, see [Story Macro & Structured Outline](#3.2).

---

## 3.3 Chapter Runtime & Generation Pipeline
Once the planning is complete, the `ChapterRuntimeCoordinator` takes over. It manages the actual text production for each chapter.

- **Context Assembly**: The `GenerationContextAssembler` gathers relevant `VolumePlan` details, character states, and RAG knowledge to provide the LLM with a complete "writing environment". [server/src/services/novel/novelCoreReviewService.ts:22-26](), [server/tests/novelReviewContext.test.js:13-140]()
- **Execution Pipeline**: Chapters move through a state machine managed by `ChapterRuntimeCoordinator`, which handles the drafting and repair streams. [server/src/services/novel/novelCoreReviewService.ts:56-59](), [server/tests/chapter-runtime-routes.test.js:166-170]()

For details, see [Chapter Runtime & Generation Pipeline](#3.3).

---

## 3.4 Audit, Review & Repair
To maintain quality over long-form text, the `NovelCoreReviewService` and `AuditService` perform automated checks after a chapter is drafted.

- **Audit Types**: Includes `continuity`, `character`, `plot`, and `mode_fit` checks to ensure the chapter fits the overall story structure. [server/src/services/novel/novelCoreReviewService.ts:180-191]()
- **Quality Loop**: If the `QualityScore` (coherence, pacing, etc.) falls below a threshold, the system triggers a repair or a `replan` recommendation. [server/src/services/novel/novelCoreReviewService.ts:33-52](), [server/src/services/novel/novelCoreReviewService.ts:99-114]()

For details, see [Audit, Review & Repair](#3.4).

---

## Planning Workflow Integration

The following diagram shows how the `NovelDirectorService` coordinates these services during the "Auto Director" flow.

**Diagram: Director Pipeline Coordination**
```mermaid
 sequenceDiagram
    participant D as NovelDirectorService
    participant M as StoryMacroPlanService
    participant V as VolumeGenerationOrchestrator
    participant N as NovelVolumeService

    D->>M: getPlan(novelId)
    M-->>D: StoryMacroPlan
    
    D->>V: generateVolumePlanDocument(scope="strategy")
    V-->>D: VolumeStrategyPlan
    
    D->>V: generateVolumePlanDocument(scope="skeleton")
    V-->>D: VolumePlan[]
    
    D->>N: persistActiveVolumeWorkspace(novelId, document)
```
**Sources:** [server/src/services/novel/volume/volumeGenerationOrchestrator.ts:166-222](), [server/src/services/novel/volume/NovelVolumeService.ts:196-203](), [server/src/services/novel/novelCoreReviewService.ts:139-141]()

### Key Data Structures
- **VolumePlan**: Contains the `title`, `summary`, `mainPromise`, and `climax` for a specific volume. [server/src/services/novel/volume/volumeModels.ts:150-168]()
- **VolumePlanningReadiness**: A set of booleans (`canGenerateStrategy`, `canGenerateSkeleton`, etc.) that controls the UI state in the `OutlineTab`. [client/src/pages/novels/hooks/useNovelVolumePlanning.ts:114-117](), [server/src/services/novel/volume/volumeModels.ts:12-17]()

**Sources:**
- `server/src/services/novel/volume/volumeModels.ts`
- `server/src/services/novel/volume/volumeGenerationOrchestrator.ts`
- `server/src/services/novel/novelCoreReviewService.ts`
- `client/src/pages/novels/hooks/useNovelVolumePlanning.ts`
- `server/tests/novelReviewContext.test.js`

---

