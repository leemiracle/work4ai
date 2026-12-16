<!-- source: DeepWiki mcp.deepwiki.com · repo krillinai/OpenCreator · page 3 Creator Engine · fetched 2026-11-17 -->

# Creator Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/stage-runner.ts](apps/daemon/src/creator/stage-runner.ts)
- [apps/daemon/src/creator/templates/registry.ts](apps/daemon/src/creator/templates/registry.ts)
- [apps/daemon/test/unit/creator-template-registry.test.ts](apps/daemon/test/unit/creator-template-registry.test.ts)
- [apps/daemon/test/unit/creator-video-translation-workflow.test.ts](apps/daemon/test/unit/creator-video-translation-workflow.test.ts)
- [apps/web/src/features/conversation/CreatorDashboard.test.tsx](apps/web/src/features/conversation/CreatorDashboard.test.tsx)
- [apps/web/src/features/dashboard/CreatorCollaborationPanel.test.tsx](apps/web/src/features/dashboard/CreatorCollaborationPanel.test.tsx)
- [apps/web/src/features/dashboard/DashboardPage.test.tsx](apps/web/src/features/dashboard/DashboardPage.test.tsx)
- [apps/web/src/features/dashboard/DashboardPage.tsx](apps/web/src/features/dashboard/DashboardPage.tsx)
- [apps/web/src/features/dashboard/creator-panel-adapters.ts](apps/web/src/features/dashboard/creator-panel-adapters.ts)
- [apps/web/src/features/dashboard/creator-workspace.ts](apps/web/src/features/dashboard/creator-workspace.ts)

</details>



The Creator Engine is the core subsystem responsible for orchestrating AI-driven media generation, text writing, video translation, and animation pipelines within OpenCreator. It implements a robust state machine model where user intents and workspace settings translate into versioned `CreatorJob` entities composed of discrete `CreatorStageRun` steps and managed `CreatorArtifact` assets.

For deep technical specifications, refer to the child pages:
- [Templates, Stages & Versioned Artifacts](#3.1)
- [Media Executors](#3.2)
- [Text & Image Generation Executors](#3.3)
- [Stickman Animation Pipeline](#3.4)
- [Presets & Creation Templates](#3.5)

Sources: [apps/daemon/src/creator/templates/registry.ts:46-65](), [apps/daemon/src/creator/stage-runner.ts:26-36]()

---

## Architecture Overview & Subsystem Mapping

The Creator Engine bridges high-level user workspaces in the React application shell with underlying task runners, command dispatchers, and modular executors inside the Fastify daemon.

Diagram: Creator Engine Subsystem Topology
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        U["CreatorDashboard.tsx"] --> W["DashboardPage.tsx"]
        W --> S["creator-workspace.ts"]
    end
    subgraph "Code Entity Space"
        S --> R["registry.ts:createDefaultCreatorTemplateRegistry"]
        R --> SR["stage-runner.ts:createCreatorStageRunner"]
        SR --> EX["executor.ts:CreatorExecutor"]
        SR --> REPO["repository.ts:CreatorRepository"]
    end
    U -.->|"user actions / prompts"| EX
```
Sources: [apps/web/src/features/conversation/CreatorDashboard.test.tsx:10-25](), [apps/web/src/features/dashboard/DashboardPage.tsx:70-92](), [apps/web/src/features/dashboard/creator-workspace.ts:23-50](), [apps/daemon/src/creator/templates/registry.ts:46-65](), [apps/daemon/src/creator/stage-runner.ts:26-36]()

---

## 3.1 Templates, Stages & Versioned Artifacts

The template registry manages template definitions like video translation, cover generation, and text workflows (`[apps/daemon/src/creator/templates/registry.ts:46-65]()`). Templates declare input schemas using Zod, sequence stages, and specify completion policies. The stage runner (`[apps/daemon/src/creator/stage-runner.ts:26-36]`) coordinates concurrency-safe execution lanes (`laneTails`), tracks artifact lineality, and evaluates input dependencies before invoking concrete executors.

For full details on registry compilation, command dispatching, artifact staleness propagation, and result snapshots, see [Templates, Stages & Versioned Artifacts](#3.1).

Sources: [apps/daemon/src/creator/templates/registry.ts:46-65](), [apps/daemon/src/creator/stage-runner.ts:26-36](), [apps/daemon/test/unit/creator-template-registry.test.ts:86-113]()

---

## 3.2 Media Executors

Media executors handle complex, compute-intensive operations such as video translation, URL downloading/probing via `yt-dlp`, smart dubbing, highlighting/auto-clip extraction, and thumbnail/cover synthesis (`[apps/daemon/test/unit/creator-template-registry.test.ts:189-208]()`). They operate via standard `CreatorExecutor` contracts located under `apps/daemon/src/creator/`.

For complete implementation notes on media processing pipelines and failure recovery, see [Media Executors](#3.2).

Diagram: Media Pipeline Execution Flow
```mermaid
graph LR
    subgraph "Code Entity Space"
        CD["video-translation-actions.ts"] --> SR["stage-runner.ts:run"]
        SR --> EX["executor.ts:CreatorExecutor"]
        EX --> ARF["CreatorArtifact"]
    end
    CD -.->|"dispatch stage"| SR
```
Sources: [apps/daemon/test/unit/creator-template-registry.test.ts:189-208](), [apps/daemon/test/unit/creator-video-translation-workflow.test.ts:28-38](), [apps/daemon/src/creator/stage-runner.ts:45-60]()

---

## 3.3 Text & Image Generation Executors

Text and image generation templates power structured content pipelines including WeChat/public account articles, Xiaohongshu social media posts (`[apps/daemon/test/unit/creator-template-registry.test.ts:140-162]()`), short-video scripts (`[apps/daemon/test/unit/creator-template-registry.test.ts:164-188]()`), and multi-candidate image generation providers (`[apps/daemon/test/unit/creator-template-registry.test.ts:86-113]()`). These workflows validate inputs, manage multi-turn generation states, and output structured markdown or generated image assets.

For specifications on prompt compilation, model routing, and document upload handlers, see [Text & Image Generation Executors](#3.3).

Sources: [apps/daemon/test/unit/creator-template-registry.test.ts:86-188](), [apps/web/src/features/dashboard/DashboardPage.test.tsx:180-200]()

---

## 3.4 Stickman Animation Pipeline

The stickman animation pipeline (`stickman-video`) integrates timeline management, asset configuration, and Remotion-based rendering packages (`packages/stickman-remotion`). It supports character style attributes (e.g. pencil sketch vs. vector lines), shot sequencing, and automated package validation stages (`[apps/daemon/test/unit/creator-template-registry.test.ts:27-43]()`).

For deeper details on bundled runtimes, visual asset catalogs, and timeline delivery, see [Stickman Animation Pipeline](#3.4).

Sources: [apps/daemon/test/unit/creator-template-registry.test.ts:27-43](), [apps/web/src/features/dashboard/DashboardPage.test.tsx:139-178]()

---

## 3.5 Presets & Creation Templates

The preset ecosystem provides ready-to-use project templates, metadata tags, UI cards, and prompt highlights. Presets are stored within the template directory (`assets/creator-preset-video-sources/`) and provide default values for user workspaces in the web frontend (`[apps/web/src/features/conversation/CreatorDashboard.test.tsx:10-102]()`).

For catalog schemas, compiler routines, and preset authoring guides, see [Presets & Creation Templates](#3.5).

Sources: [apps/web/src/features/conversation/CreatorDashboard.test.tsx:10-102](), [apps/daemon/src/creator/templates/registry.ts:46-65]()

---

