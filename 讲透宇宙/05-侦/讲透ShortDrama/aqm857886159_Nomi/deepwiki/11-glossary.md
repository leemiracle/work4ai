<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/pull_request_template.md
- .github/workflows/full-experience-run.yml
- AGENTS.md
- CLAUDE.md
- docs/ARCHITECTURE-NOW.md
- docs/GLOSSARY.md
- docs/README.md
- docs/design/2026-10-08-approved-designs.md
- docs/design/nomi-design-flow-howto.md
- docs/design/nomi-design-flow-image2-gate.md
- docs/engineering-rules.md
- docs/engineering/acceptance-walkthrough-doctrine.md
- docs/engineering/agent-orchestration-playbook.md
- docs/engineering/commands.md
- docs/engineering/design-card.md
- docs/engineering/direction-check-template.md
- docs/engineering/experience-system.md
- docs/engineering/perf-scenarios.md
- docs/engineering/principles-detail.md
- docs/engineering/rules.json
- docs/engineering/rules.md
- docs/evidence/2026-10-10-empty-node-ratios/en-dark.png
- docs/evidence/2026-10-10-empty-node-ratios/zh-light.png
- docs/fixes/2026-09-02-experience-learning-loop.root-cause.json
- docs/fixes/2026-10-04-mockup-contract-real-lab.root-cause.json
- docs/fixes/2026-10-07-control-copy-action-registry.root-cause.json
- docs/fixes/2026-10-10-empty-node-ratios.root-cause.json
- docs/lessons/INDEX.md
- docs/lessons/agent-tests-must-be-prompt-driven-and-human-path.md
- docs/lessons/parallel-lanes-split-concepts-before-merge.md
- docs/plan/2026-09-04-nomi-convergence-execution-plan.md
- docs/plan/2026-09-08-menu-primitive-inventory.md
- docs/plan/2026-09-11-agent-tool-face-implementation.md
- docs/plan/2026-10-05-comprehensive-experience-acceptance.md
- docs/plan/2026-10-06-escape-structural-closure.md
- docs/plan/2026-10-06-test-routing.md
- docs/plan/2026-10-10-empty-node-ratios.md
- docs/plan/INDEX.md
- docs/superpowers/plans/2026-08-28-quality-gate-parallel-orchestration.md
- docs/superpowers/plans/2026-09-02-verified-experience-loop.md
- docs/superpowers/plans/INDEX.md
- docs/superpowers/specs/2026-08-28-quality-gate-parallel-orchestration-design.md
- docs/superpowers/specs/2026-09-02-verified-experience-loop-design.md
- electron/events/agentChatTrace.experience.test.ts
- electron/events/agentChatTrace.test.ts
- electron/events/agentChatTrace.ts
- electron/events/eventLogRepository.test.ts
- electron/events/eventLogRepository.ts
- electron/events/eventsIpc.ts
- electron/events/redact.ts
- electron/events/types.ts
- electron/experience/experienceExtractor.test.ts
- electron/experience/experienceExtractor.ts
- electron/experience/experienceRepository.test.ts
- scripts/check-vocabularies-baseline.node-test.mjs
- scripts/claude-hooks/edit-time-reminder.sh
- scripts/claude-hooks/self-check.sh
- scripts/claude-hooks/stack-currency-check.sh
- scripts/edit-time-reminder.mjs
- scripts/edit-time-reminder.node-test.mjs
- scripts/experience-full-run.mjs
- scripts/self-check-hook.node-test.mjs
- scripts/vocabularies-baseline.json
- src/devlab/designLab/emptyNodeRatios/emptyNodeRatiosLabKit.tsx
- src/devlab/designLab/emptyNodeRatios/emptyNodeRatiosStates.tsx
- src/devlab/designLab/emptyNodeRatios/labRatios.test.ts
- src/devlab/designLab/emptyNodeRatios/labRatios.ts
- src/devlab/designLab/emptyNodeRatios/states/01-overview.tsx
- src/devlab/designLab/primitivesMenu/primitivesMenuStates.tsx
- src/devlab/designLab/primitivesMenu/states/01-menu.tsx
- src/i18n/locales/actionCopy.test.ts
- src/workbench/generationCanvas/events/canvasEventEmitter.ts
- src/workbench/generationCanvas/events/canvasEventReducer.ts
- src/workbench/generationCanvas/events/canvasEventReplay.property.test.ts
- src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx
- src/workbench/generationCanvas/nodes/PanoramaUploadFallback.tsx
- src/workbench/generationCanvas/nodes/render/AudioStripNode.tsx
- src/workbench/generationCanvas/nodes/render/CardCommon.test.ts
- src/workbench/generationCanvas/nodes/render/CardCommon.tsx
- src/workbench/generationCanvas/nodes/render/CharacterCardNode.tsx
- src/workbench/generationCanvas/nodes/render/NodeEmptyState.test.tsx
- src/workbench/generationCanvas/nodes/render/NodeEmptyState.tsx
- src/workbench/generationCanvas/nodes/render/PropCardNode.tsx
- src/workbench/generationCanvas/nodes/render/SceneCardNode.tsx
- src/workbench/generationCanvas/nodes/render/TextDocumentNode.tsx
- src/workbench/generationCanvas/nodes/render/nodeEmptyStateLayout.test.ts
- src/workbench/generationCanvas/nodes/render/nodeEmptyStateLayout.ts
- src/workbench/generationCanvas/nodes/whiteboard/WhiteboardCardBody.tsx
- src/workbench/preview/previewExportRequest.ts
- tests/ux/design-lab-agent-panel-v4.walk.mjs
- tests/ux/full-walk/escapeLedger/USER-20261010-empty-node-ratio.json
- tests/ux/ui-rules-census.shots.mjs

</details>



This glossary defines the technical domain language, abbreviations, and codebase-specific terms used throughout the Nomi project.

## Core System Entities

### Project
The top-level container for all user work. A project can be "Native" (stored in Nomi's internal `userData` directory) or "Folder" (linked to an external directory) [src/desktop/bridge.ts:90-96](). Projects are managed by the `WorkspaceRepository` [electron/runtime.ts:25-34]().

### Node
The fundamental unit of the **Generation Canvas**. Each node represents a specific entity (e.g., an Image, Video, 3D Scene, or Audio) [src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx:28](). Nodes have different "kinds" which dictate their rendering and execution logic [src/workbench/generationCanvas/nodes/resolveRenderKind.ts:11]().

### Archetype
A vendor-agnostic definition of an AI model's capabilities and input requirements [src/config/modelArchetypes/types.ts](). It defines "Slots" (e.g., `first_frame`, `image_ref`) that the UI uses to project node relationships into API parameters [src/config/modelArchetypes/index.ts]().

### Vendor
An external AI service provider (e.g., Kie, Apimart, Dreamina) [electron/catalog/types.ts:48](). The system maps generic **Archetypes** to specific **Vendor** endpoints using **Mappings** [electron/runtime.ts:45-50]().

### Asset
Any binary file (MP4, PNG, JPG, MP3) managed by the project. Assets are addressed via the `nomi-local://` protocol for secure Electron rendering [electron/main.ts:104-115]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Implementation Reference |
|:---|:---|:---|
| **IPC Bridge** | The type-safe communication layer between Electron's Main and Renderer processes. | [src/desktop/bridge.ts:84]() |
| **Capability Core** | A headless RPC server that allows external tools (like Claude Code) to control Nomi. | [electron/capabilityCore/appIntegration.ts:57]() |
| **MCP** | Model Context Protocol. Used to expose Nomi as a tool for LLMs. | [electron/main.ts:82]() |
| **Spend Grant** | A human-in-the-loop permission token required before calling paid AI APIs. | [electron/spendGrant.ts:53]() |
| **Provenance** | Metadata attached to an asset describing the model, prompt, and seed used to create it. | [electron/runtime.ts:144-153]() |
| **TtlLruCache** | A Time-To-Live, Least Recently Used cache for tracking asynchronous AI task results. | [electron/runtime.ts:157]() |
| **棘轮 (Ratchet)** | A CI enforcement mechanism where metrics (like file size or lint warnings) can only decrease, never increase. | [scripts/check-file-sizes.mjs:4-9]() |
| **状态词 (Status Words)** | A set of predefined terms used to describe the state of various entities (e.g., tasks, UI elements). The system enforces a strict vocabulary to prevent ambiguity and ensure consistency. | [CLAUDE.md:30-31](), [scripts/vocabularies-baseline.json:1-2607]() |
| **门岗 (Gate)** | Automated checks or validations enforced at various stages of the development workflow, such as pre-commit, pre-push, or CI. They ensure adherence to engineering rules and quality standards. | [CLAUDE.md:11-12](), [docs/engineering-rules.md:4-5]() |
| **类根因 (Class Root Cause)** | A categorization of the underlying, systemic issues that lead to bugs or failures, rather than just addressing the symptoms. Fixing these often involves modifying the system to prevent recurrence. | [CLAUDE.md:20-21]() |
| **设计卡 (Design Card)** | A structured document used to plan and document significant changes, especially those involving cost, long-running processes, interruptible operations, or new UI. It includes sections for scope, budget, and acceptance criteria. | [CLAUDE.md:23-25](), [docs/engineering/design-card.md]() |
| **编排者 (Orchestrator)** | The human or AI entity responsible for coordinating multiple execution agents (e.g., Codex, Opus) to achieve a task. The orchestrator maintains control over decision-making and externalizes execution and state to Git/PRs/docs. | [docs/engineering/agent-orchestration-playbook.md:3-7]() |
| **哨兵文件 (Sentinel File)** | A file used as a signal or flag to indicate the status or completion of a background process. It's used for polling in long-running tasks instead of relying on "wait for wakeup" mechanisms. | [docs/engineering/agent-orchestration-playbook.md:75-79]() |

---

## Data Flow: Natural Language to Code Entities

The following diagrams illustrate how user intent in the UI maps to specific code structures and functions.

### Creation Intent Flow
This diagram shows how a user's text request in the **Creation Workspace** is routed to AI agents and eventually transformed into canvas nodes.

```mermaid
graph TD
    User["User Input (Text/Voice)"] --> UI["CreationAiPanel.tsx"]
    UI --> Router["routeCreationIntent()"]
    
    subgraph "Agent Logic"
        Router --> Planner["runStoryboardPlanner()"]
        Planner --> Skill["workbench-storyboard-planner skill"]
    end
    
    subgraph "Code Entities"
        Skill --> Doc["workbenchDocument (Zustand)"]
        Skill --> Plan["StoryboardPlanCard.tsx"]
        Plan --> Dispatch["sendStoryboardToTimeline()"]
    end
    
    Dispatch --> Canvas["GenerationCanvas.tsx"]
    Canvas --> Node["GenerationCanvasNode"]
```
**Sources:** [src/workbench/creation/CreationAiPanel.tsx:17-24](), [src/workbench/creation/creationIntentRouting.ts:17](), [src/workbench/generationCanvas/agent/runStoryboardPlanner.ts:24]()

### Generation Task Pipeline
This diagram tracks how a "Generate" button click on a **Node** traverses the system to reach a **Vendor API**.

```mermaid
graph TD
    NodeUI["BaseGenerationNode.tsx"] --> Controller["generationRunController.ts"]
    Controller --> Grant["mintSpendGrant()"]
    
    subgraph "Electron Main Process"
        Grant --> Bridge["DesktopBridge.tasks.run"]
        Bridge --> Runtime["runTask() in electron/runtime.ts"]
        Runtime --> Catalog["selectExecutableModel()"]
        Catalog --> Http["vendorHttp.ts / requestJson()"]
    end
    
    Http --> API["External Vendor API (e.g. Seedance)"]
    API --> Result["TaskResult"]
    Result --> Cache["taskCache (TtlLruCache)"]
    Cache --> UI_Update["GenerationNodeResult"]
```
**Sources:** [src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx:38](), [electron/runtime.ts:113-154](), [electron/main.ts:24](), [electron/spendGrant.ts:36]()

### Empty Node State Flow
This diagram illustrates the logic for displaying empty states and suggested actions for nodes on the canvas.

```mermaid
graph TD
    Node["GenerationCanvasNode"] --> IsVideo["node.kind === 'video'"]
    Node --> IsModel3d["node.kind === 'model3d'"]
    Node --> HasTryRecipes["nodeTryRecipes(node).length"]
    Node --> IsDerivedReady["derivedReady"]
    Node --> IsWaitingUpstream["waitingUpstream"]

    IsVideo -- Yes --> VideoIcon["IconPlayerStop"]
    IsModel3d -- Yes --> Model3dIcon["IconBox"]
    HasTryRecipes -- Yes & Not DerivedReady & Not WaitingUpstream --> NodeTryList["NodeTryList (action)"]
    
    NodeIcon["getGenerationNodeIcon(node.kind)"]
    NodeIcon --> EmptyState["NodeEmptyState"]
    
    subgraph "EmptyStateLauncher (CardCommon.tsx)"
        EmptyState -- No onActivate --> PureVisual["div (pure visual)"]
        EmptyState -- With onActivate --> ClickableButton["button (activates on click)"]
    end

    NodeTryList --> EmptyState
    VideoIcon --> EmptyState
    Model3dIcon --> EmptyState
    
    EmptyState --> TitleText["titleText (t('generationCommon.nodeEmpty.*'))"]
    EmptyState --> DescriptionText["description (t('generationCommon.nodeEmpty.*'))"]

    style Node fill:#fff,stroke:#333,stroke-width:2px
    style IsVideo fill:#fff,stroke:#333,stroke-width:2px
    style IsModel3d fill:#fff,stroke:#333,stroke-width:2px
    style HasTryRecipes fill:#fff,stroke:#333,stroke-width:2px
    style IsDerivedReady fill:#fff,stroke:#333,stroke-width:2px
    style IsWaitingUpstream fill:#fff,stroke:#333,stroke-width:2px
    style VideoIcon fill:#fff,stroke:#333,stroke-width:2px
    style Model3dIcon fill:#fff,stroke:#333,stroke-width:2px
    style NodeTryList fill:#fff,stroke:#333,stroke-width:2px
    style NodeIcon fill:#fff,stroke:#333,stroke-width:2px
    style EmptyState fill:#fff,stroke:#333,stroke-width:2px
    style PureVisual fill:#fff,stroke:#333,stroke-width:2px
    style ClickableButton fill:#fff,stroke:#333,stroke-width:2px
    style TitleText fill:#fff,stroke:#333,stroke-width:2px
    style DescriptionText fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** [src/workbench/generationCanvas/nodes/render/CardCommon.tsx:149-192](), [src/workbench/generationCanvas/nodes/render/NodeEmptyState.tsx:16-23](), [src/workbench/generationCanvas/quickActions/nodeTryRecipes.ts:1-10]()

---

## Domain Concepts

### 3D Director's Workbench
A Three.js-based environment (`Scene3DFullscreen.tsx`) where users can stage mannequins and cameras. The resulting "Stage Point" coordinates are used as visual references for Image/Video models to maintain spatial consistency [src/workbench/generationCanvas/nodes/Scene3DEditor.tsx:73]().

### Timeline & Filtergraph
Nomi uses a "Local-First" export strategy. If assets are local, it builds an `ffmpegFiltergraph` to render the video directly from source files for maximum quality. If assets are remote/incompatible, it falls back to a `webm` canvas recording [src/desktop/bridge.ts:50-58]().

### Project Memory
A system for extracting and persisting "Facts" (character traits, style preferences) across conversation turns. These are stored in `projectMemoryClient` and visualized in the `MemoryFold` UI [src/workbench/generationCanvas/components/MemoryFold.tsx:22](), [electron/preload.ts:97-106]().

### Engineering Rules (L1/L2)
*   **L1 (Always Loaded):** Core principles like **P1 (Add New, Delete Old)** and **P2 (Fix Root Cause)** defined in `CLAUDE.md` [CLAUDE.md:36-39]().
*   **L2 (Triggered):** Detailed engineering rules (R1-R14) in `docs/engineering-rules.md` [CLAUDE.md:39]().

**Sources:**
- `package.json`
- `electron/runtime.ts`
- `electron/main.ts`
- `src/desktop/bridge.ts`
- `src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx`
- `CLAUDE.md`
- `scripts/check-file-sizes.mjs`
- `scripts/vocabularies-baseline.json`
- `docs/engineering-rules.md`
- `docs/engineering/agent-orchestration-playbook.md`
- `src/workbench/generationCanvas/nodes/render/CardCommon.tsx`
- `src/workbench/generationCanvas/quickActions/nodeTryRecipes.ts`
- `src/workbench/generationCanvas/nodes/render/NodeEmptyState.tsx`