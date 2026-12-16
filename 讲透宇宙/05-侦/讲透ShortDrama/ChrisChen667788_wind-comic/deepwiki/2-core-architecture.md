<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- VERSIONS.md
- app/api/cron/run-scheduled-publishes/route.ts
- [app/api/projects/[id]/publish/route.ts](app/api/projects/[id]/publish/route.ts)
- components/nodes/storyboard-node.tsx
- components/project/distribution-panel.tsx
- db/schema.pg.sql
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/modelscope-intro.md
- lib/create-pipeline.ts
- lib/db.ts
- lib/publish-adapters/index.ts
- lib/publish-adapters/types.ts
- lib/publish-adapters/youtube.ts
- lib/repos/project-repo.ts
- lib/shot-enums.ts
- lib/writer-enhance.ts
- package.json
- services/agents/editor-agent.ts
- services/agents/writer-agent.ts
- services/hybrid-orchestrator.ts
- services/video-composer.ts
- tests/v12-13-0-action-pacing.test.ts
- tests/v12-139-no-speech-as-music.test.ts
- tests/v12-142-shot-enums.test.ts
- tests/v12-165-language-chain.test.ts
- tests/v12-166-language-guard.test.ts
- tests/v12-189-douyin-adapter.test.ts
- tests/v12-225-agent-contracts.test.ts
- tests/v12-6-0-beat-sheet.test.ts
- types/agents.ts

</details>



Wind Comic is built as a modular, multi-layered system designed to transform a single line of text into a complete cinematic production. The architecture is centered around an **honest multi-agent pipeline**, where specialized AI agents collaborate through strict consistency contracts, managed by a robust orchestration layer and a dual-driver persistence system.

### System Overview

The system is organized into five logical layers, ranging from the user-facing Next.js application to the low-level media generation engines.

Title: Wind Comic System Architecture
```mermaid
graph TD
  subgraph "UI Layer (Next.js 16)"
    UI["Director Console & Cinema Timeline"]
    YJS["Yjs Real-time Collab"]
  end

  subgraph "Orchestration Layer"
    HO["HybridOrchestrator"]
    RCP["runCreatePipeline"]
    JQ["Async Job Queue (pipeline_jobs)"]
  end

  subgraph "Agent Layer (8-Agent Pipeline)"
    A1["Writer Agent"]
    A2["Director Agent"]
    A3["Character Designer"]
    A4["Scene Designer"]
    A5["Storyboard Artist"]
    A6["Video Producer"]
    A7["TTS & Lipsync"]
    A8["Editor Agent"]
  end

  subgraph "Persistence & Infrastructure"
    DB["Dual-Driver DB (SQLite/Postgres)"]
    AS["Asset Storage (S3/Local)"]
    LLM["LLM Gateway (Fallback Chain)"]
  end

  UI --> HO
  HO --> RCP
  RCP --> JQ
  RCP --> A1
  A1 --> A2 --> A3 --> A4 --> A5 --> A6 --> A7 --> A8
  A8 --> AS
  A1 & A2 & A5 & A8 --> LLM
  RCP & A1 & A3 & A5 & A6 --> DB
```
**Sources:** [README.md:66-82](), [lib/create-pipeline.ts:62-132](), [services/hybrid-orchestrator.ts:8-29]()

---

### 1. Multi-Agent Pipeline & Orchestration
The core of Wind Comic is the `HybridOrchestrator` [services/hybrid-orchestrator.ts:89-91](), which manages the lifecycle of a project from script to final export. It coordinates eight specialized agents that communicate via structured JSON contracts [types/agents.ts]().

*   **State Management:** The `runCreatePipeline` function [lib/create-pipeline.ts:62-63]() acts as the entry point for the production sequence, handling checkpoints and resuming interrupted jobs.
*   **Consistency Guards:** The pipeline uses a "Style Bible" [services/hybrid-orchestrator.ts:40-40]() and "Character DNA" [lib/create-pipeline.ts:104-108]() to ensure visual and narrative consistency across all generated shots.

For details on agent contracts and the state machine, see **[Multi-Agent Pipeline & HybridOrchestrator](#2.1)**.

---

### 2. Database & Persistence Layer
Wind Comic supports a **Dual-Driver** architecture, allowing it to run on lightweight `SQLite` for local development and `PostgreSQL` for production-grade deployments [lib/db.ts:31-34]().

*   **Repository Pattern:** All data access is abstracted through repositories like `project-repo.ts` and `asset-repo.ts` [lib/create-pipeline.ts:14-16]().
*   **Content-Addressable Storage:** Media artifacts are persisted using `persistAsset` [lib/create-pipeline.ts:21-21](), which handles local filesystem or S3 storage.

For the database schema and migration guides, see **[Database Layer & Repositories](#2.2)**.

---

### 3. Async Job Queue & Worker
To handle long-running AI generation tasks without blocking the UI, Wind Comic utilizes an asynchronous job queue.

*   **Lifecycle:** Jobs are tracked in the `pipeline_jobs` table and processed by a worker that manages heartbeats and orphan sweeps.
*   **Resilience:** The system supports "Checkpointing" [lib/create-pipeline.ts:26-26](), allowing the pipeline to skip already-completed stages (e.g., Writer or Director) if a later stage (e.g., Video) fails.

For details on job states and the worker singleton, see **[Async Job Queue & Pipeline Worker](#2.3)**.

---

### 4. Provider Plugin Architecture
The system is engine-agnostic, routing requests through a registry-based plugin system.

*   **LLM Gateway:** Uses a fallback chain (e.g., DeepSeek → MiniMax) to ensure high availability [services/hybrid-orchestrator.ts:87-90]().
*   **Media Engines:** Supports 12+ providers for images, video, and TTS, including Kling, MiniMax, and Veo [services/hybrid-orchestrator.ts:13-21]().
*   **Soft Circuit Breaking:** Implements provider health caching to avoid repeated failures on saturated APIs [services/hybrid-orchestrator.ts:87-89]().

For details on registering new providers and the shadow mode, see **[Provider Plugin Architecture](#2.4)**.

---

### Data Flow: Text to Final Production
This diagram illustrates how a single idea is refined into various code entities and artifacts through the pipeline.

Title: Wind Comic Artifact Refinery
```mermaid
graph LR
  Idea["Idea (String)"] --> Script["ParsedScript (JSON)"]
  Script --> DNA["CharacterDNA (Object)"]
  DNA --> SB["Storyboard (Images)"]
  SB --> Video["VideoClips (MP4)"]
  Video --> Composer["VideoComposer (FFmpeg)"]
  Composer --> Final["final.mp4"]

  subgraph "Persistence"
    Script -- "project_assets" --> DB[(Database)]
    DNA -- "character_library" --> DB
    SB -- "asset-storage" --> S3[S3/Local]
    Final -- "serve-file" --> UI[Next.js UI]
  end
```
**Sources:** [README.md:78-82](), [lib/db.ts:90-102](), [services/video-composer.ts:117-143](), [lib/script-parser.ts:30-34]()

---

