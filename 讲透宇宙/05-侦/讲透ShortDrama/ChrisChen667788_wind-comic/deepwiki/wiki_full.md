# Page: Wind Comic: Overview

# Wind Comic: Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- ROADMAP.md
- VERSIONS.md
- app/api/create-stream/route.ts
- app/auth/page.tsx
- app/cases/page.tsx
- app/dashboard/create/page.tsx
- app/layout.tsx
- app/page.tsx
- app/pricing/page.tsx
- [app/projects/[id]/page.tsx](app/projects/[id]/page.tsx)
- assets/v6/characters.png
- assets/v6/cinema-timeline.png
- assets/v6/dashboard.png
- assets/v6/director-console.png
- assets/v6/health.png
- assets/v6/story-intake.png
- assets/v6/styles.png
- assets/v6/team.png
- assets/v6/wind-comic-v6-tour.gif
- components/creation/ResolutionSelector.tsx
- components/sidebar.tsx
- components/skip-link.tsx
- components/ui/dialog.tsx
- components/ui/image-lightbox.tsx
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/modelscope-intro.md
- docs/modelscope-profile.md
- e2e/keyboard.spec.ts
- package.json
- services/agents/editor-agent.ts
- services/agents/writer-agent.ts
- services/hybrid-orchestrator.ts
- services/video-composer.ts
- tests/v12-139-no-speech-as-music.test.ts
- tests/v12-165-language-chain.test.ts
- tests/v12-166-language-guard.test.ts

</details>



Wind Comic is a production-grade, multi-agent AI studio designed to transform a single sentence into a finished short-form drama. Unlike basic text-to-video tools that produce isolated clips, Wind Comic orchestrates an entire cinematic pipeline including scriptwriting, character design, storyboarding, voice acting, BGM scoring, and automated video editing.

The platform is built on a **"Bring Your Own (BYO) LLM"** philosophy, allowing developers to plug in any OpenAI-compatible provider (DeepSeek, Claude, GPT-4, etc.) via simple environment variables [README.md:41-62]().

## Core Value Proposition

Wind Comic solves the primary challenges of AI video production—visual consistency, narrative pacing, and post-production labor—through a series of specialized agents and "explicit contracts" between stages [README.zh-CN.md:22-40]().

*   **Finished Output:** Generates full MP4 files with burned-in subtitles, synchronized audio, and cinematic transitions [README.md:41-45]().
*   **Visual Consistency:** Uses **Character DNA** (8-dimensional feature extraction) and **Style Bible Frames** to prevent character and style drift across shots [README.zh-CN.md:90-100]().
*   **Production Control:** A logic-pro style **Cinema Timeline** allows for real-time multiplayer collaboration (via Yjs) and manual refinement of AI-generated assets [README.zh-CN.md:110-126]().
*   **Provider Agnostic:** Supports 12+ media engines (Kling, MiniMax, Veo, Midjourney) and any LLM provider [README.md:86-98]().

## The 8-Agent Pipeline

The system utilizes a specialized orchestration layer, the `HybridOrchestrator`, to manage the handoff between eight distinct AI agents. Each agent is a specialist governed by strict input/output contracts defined in `types/agents.ts` [services/hybrid-orchestrator.ts:8-12]().

### Pipeline Sequence
```mermaid
graph TD
    A["Input: One-line Idea"] --> B["Director Agent"]
    B --> C["Writer Agent (McKee Framework)"]
    C --> D["Character & Scene Designers"]
    D --> E["Storyboard Artist (Style Bible)"]
    E --> F["Vision Audit (Quality Loop)"]
    F -- "Score < 70" --> E
    F -- "Score > 70" --> G["Video Producer (Multi-Engine)"]
    G --> H["Editor Agent (FFmpeg/TTS/LipSync)"]
    H --> I["Final MP4 Output"]

    subgraph "Consistency Layer"
    D
    E
    end

    subgraph "Quality Loop"
    F
    end
```
*Sources: [README.md:47-62](), [services/hybrid-orchestrator.ts:22-57]()*

## Architectural Overview

Wind Comic is a Next.js application designed to run in both single-node (SQLite) and production-scale (PostgreSQL + Redis + S3) environments [VERSIONS.md:31-38]().

### System Layers
The following diagram maps the high-level system components to their corresponding code entities:

```mermaid
graph TB
    subgraph "Frontend (Next.js App Router)"
        UI["CreationWorkspace"] -- "SSE / API" --> API["app/api/create-stream"]
        Timeline["CinemaTimeline (Yjs)"] -- "WS" --> WSS["scripts/ws-server.mjs"]
    end

    subgraph "Orchestration Core"
        Orch["HybridOrchestrator"]
        Agents["services/agents/"]
    end

    subgraph "Media Engines (Provider Plugins)"
        VRouter["video-engine-chain.ts"]
        Kling["KlingService"]
        MM["MinimaxService"]
        Veo["VeoService"]
    end

    subgraph "Persistence & Infrastructure"
        DB["lib/db.ts (SQLite/PG)"]
        Storage["lib/media-persist.ts (S3/Local)"]
    end

    API --> Orch
    Orch --> Agents
    Orch --> VRouter
    VRouter --> Kling
    VRouter --> MM
    VRouter --> Veo
    Orch --> DB
    Orch --> Storage
```
*Sources: [README.md:66-82](), [services/hybrid-orchestrator.ts:13-21](), [package.json:97-100]()*

### Code Entity Mapping
| System Component | Primary Code Entity | Role |
| :--- | :--- | :--- |
| **Orchestrator** | `HybridOrchestrator` | Manages the state machine and agent lifecycle [services/hybrid-orchestrator.ts:94](). |
| **Narrative Engine** | `runWriter` | Implements McKee storytelling methodology [services/agents/writer-agent.ts](). |
| **Video Assembly** | `VideoComposer` | FFmpeg-based concatenation, transitions, and audio mixing [services/video-composer.ts:12](). |
| **Collaboration** | `CinemaTimeline` | React-based NLE with Yjs CRDT synchronization [app/projects/[id]/page.tsx:53-56](). |
| **Database** | `lib/db.ts` | Dual-driver support for SQLite and PostgreSQL [VERSIONS.md:6](). |

## Wiki Navigation

This wiki is organized to guide you through the system from high-level concepts to deep technical implementation details.

### 1. Fundamentals
*   **[Getting Started & Configuration](#1.1):** Setup instructions for local development and production deployment. Covers the 80+ environment variables and multi-node topology [VERSIONS.md:33-34]().
*   **[Project Roadmap & Changelog](#1.2):** The evolution of the project from v2.0 to v12.x, detailing the transition to the "Quality Loop" era [VERSIONS.md:1-25]().

### 2. Architecture & Subsystems
*   **Core Architecture:** Deep dives into the `HybridOrchestrator`, the Database layer, and the async job queue.
*   **AI Generation Services:** Details on LLM fallbacks, video engine routing (Kling/Minimax/Veo), and the TTS/Lip-sync pipeline [README.zh-CN.md:87-92]().

### 3. Creative Engines
*   **Scriptwriting:** Exploration of the McKee methodology and the Writer agent's pacing audit tools [ROADMAP.md:24-32]().
*   **Visual Consistency:** Documentation on Character DNA extraction, Style Bibles, and the Cameo IP system [ROADMAP.md:88-115]().

### 4. Production & UI
*   **Video Composition:** Technical details of the FFmpeg pipeline, J-cuts, L-cuts, and automated subtitle burning [services/video-composer.ts:1-10]().
*   **Cinema Timeline:** Guide to the frontend NLE, Yjs collaboration, and the Director Console [app/projects/[id]/page.tsx:15-30]().

For a complete list of specialized creation modes (MV, Motion Comic) and infrastructure security (SSRF protection, plan gates), refer to the full Table of Contents.

***

**Sources:**
*   [README.md:1-98]()
*   [README.zh-CN.md:1-123]()
*   [VERSIONS.md:1-125]()
*   [ROADMAP.md:1-145]()
*   [services/hybrid-orchestrator.ts:1-145]()
*   [services/video-composer.ts:1-160]()
*   [app/projects/[id]/page.tsx:1-120]()
*   [app/dashboard/create/page.tsx:1-135]()

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/dependabot.yml
- .github/workflows/ci.yml
- .gitignore
- app/api/auth/lib.ts
- [app/api/pipeline-jobs/[id]/retry/route.ts](app/api/pipeline-jobs/[id]/retry/route.ts)
- app/api/pipeline-jobs/route.ts
- app/api/runtime/readiness/route.ts
- app/api/tools/url-to-brief/route.ts
- app/dashboard/jobs/page.tsx
- app/dashboard/master-prompt/page.tsx
- components/demo-mode-banner.tsx
- docs/DEPLOYMENT.md
- docs/design-tokens.md
- e2e/publish.spec.ts
- lib/consumer-gate/baseline.ts
- lib/engine-readiness.ts
- lib/media-persist.ts
- lib/pipeline-checkpoints.ts
- lib/pipeline-worker.ts
- lib/plan-gate.ts
- lib/repos/pipeline-job-repo.ts
- package-lock.json
- scripts/license-check.mjs
- tests/demo-mode-banner.test.tsx
- tests/engine-readiness.test.ts
- tests/pipeline-job-repo.test.ts
- tests/plan-gate.test.ts
- tests/v12-124-media-persist.test.ts
- tests/v12-219-secret-hardening.test.ts
- tests/v12-76-storage-readiness.test.ts

</details>



This page provides technical instructions for setting up the Wind Comic environment, configuring deployment topologies, and utilizing the built-in mock mode for development. Wind Comic is designed to be provider-agnostic, supporting a wide range of LLM, image, and video generation engines through a unified registry system.

## Environment Setup

The system relies on a `.env.local` file for configuration. A template is provided in `.env.example` [[.env.example:1-17]]().

### Core Environment Variables

| Variable | Description | Requirement |
|:---|:---|:---|
| `OPENAI_API_KEY` | Primary LLM for scriptwriting and directing. | Required (or proxy) |
| `MINIMAX_API_KEY` | Recommended for Video (Hailuo), Image, and TTS. | Recommended |
| `JWT_SECRET` | Secret for signing session tokens. | **Mandatory in Prod** |
| `PIPELINE_QUEUE` | Enables the async background worker. | Required for creation |
| `MOCK_ENGINES` | Set to `1` for zero-cost development/testing. | Optional |

### Security Hardening
In production (`NODE_ENV=production`), the system implements **fail-fast** logic for `JWT_SECRET`. If the secret is missing or matches a known weak placeholder (e.g., `change_me_...`), the server will refuse to start to prevent token forgery [[app/api/auth/lib.ts:53-63]](). For local development, if no secret is provided, a process-level random key is generated [[app/api/auth/lib.ts:75-79]]().

**Sources:** [[.env.example:1-33]](), [[app/api/auth/lib.ts:10-80]](), [[tests/v12-219-secret-hardening.test.ts:35-93]]()

---

## Deployment Topologies

Wind Comic supports two primary deployment modes depending on the scale and persistence requirements.

### 1. Single-Node (SQLite)
Ideal for local development, small teams, or demo environments.
- **Database**: `better-sqlite3` stored in `/data/qfmj.db`.
- **Worker**: `ensurePipelineWorker` runs as a singleton within the Next.js process [[lib/pipeline-worker.ts:166-170]]().
- **Storage**: Local filesystem storage in `/data/storage/`.

### 2. Multi-Node (PostgreSQL + Redis + S3)
Recommended for production environments requiring high availability and horizontal scaling.
- **Database**: PostgreSQL (via `pg` driver). The system uses a dual-driver repository pattern [[lib/repos/pipeline-job-repo.ts:10-10]]().
- **Worker**: Multiple worker instances can claim jobs from the `pipeline_jobs` table using optimistic locking (`WHERE state='queued'`) to prevent double-processing [[lib/repos/pipeline-job-repo.ts:85-99]]().
- **Coordination**: Heartbeat mechanism (`heartbeat_at`) allows other nodes to recover "orphan" jobs if a worker crashes [[lib/pipeline-worker.ts:144-151]]().

### System Data Flow: Pipeline Job Lifecycle

The following diagram illustrates how a creation request moves from the API to the background worker and database.

**Pipeline Job State Machine**
```mermaid
graph TD
    subgraph "Code Entity Space"
        API["POST /api/create-stream"]
        Repo["pipeline-job-repo.ts"]
        Worker["pipeline-worker.ts"]
        DB[("pipeline_jobs Table")]
    end

    API -->|"enqueuePipelineJob()"| Repo
    Repo -->|"INSERT state='queued'"| DB
    
    Worker -->|"claimNextJob()"| Repo
    Repo -->|"UPDATE state='running'"| DB
    
    Worker -->|"runCreatePipeline()"| Proc["create-pipeline.ts"]
    
    Proc -->|"appendJobProgress()"| Repo
    Repo -->|"INSERT INTO pipeline_job_events"| DB
    
    Proc -->|"completeJob()"| Repo
    Repo -->|"UPDATE state='done'"| DB
```
**Sources:** [[lib/pipeline-worker.ts:71-135]](), [[lib/repos/pipeline-job-repo.ts:51-125]]()

---

## Async Job Queue & Worker

The `PipelineWorker` is a background process that manages long-running AI generation tasks outside the HTTP request lifecycle [[lib/pipeline-worker.ts:4-7]]().

### Key Parameters
- **TICK_MS**: 1500ms. Frequency of checking for new jobs [[lib/pipeline-worker.ts:26-26]]().
- **MAX_ACTIVE**: 2. Concurrent jobs per worker instance to prevent resource exhaustion [[lib/pipeline-worker.ts:30-30]]().
- **HEARTBEAT_MS**: 15,000ms. Updates `heartbeat_at` to signal the worker is alive [[lib/pipeline-worker.ts:27-27]]().
- **MAX_ATTEMPTS**: 3. Jobs failing more than 3 times are moved to `failed` (Dead Letter) state [[lib/repos/pipeline-job-repo.ts:36-36]]().

### Orphan Recovery
The `recoverOrphanJobs` function scans for jobs in the `running` state with a `heartbeat_at` older than 90 seconds. These are automatically requeued for other workers to pick up [[lib/pipeline-worker.ts:66-69]]().

**Sources:** [[lib/pipeline-worker.ts:1-70]](), [[lib/repos/pipeline-job-repo.ts:1-50]]()

---

## Demo & Mock Mode

For development without incurring API costs, Wind Comic provides a **Mock Mode**.

- **Activation**: Set `MOCK_ENGINES=1` in environment variables [[app/api/runtime/readiness/route.ts:45-46]]().
- **Behavior**: LLM calls return template scripts, and image/video providers return placeholder assets.
- **Readiness Check**: The `/api/runtime/readiness` endpoint reports the status of all providers and whether mock mode is active [[app/api/runtime/readiness/route.ts:32-47]]().

**Sources:** [[app/api/runtime/readiness/route.ts:1-47]](), [[lib/engine-readiness.ts:1-10]]()

---

## CI/CD Pipeline

The project uses GitHub Actions for continuous integration, defined in `.github/workflows/ci.yml` [[.github/workflows/ci.yml:1-15]]().

### Workflow Jobs
1. **Test + Typecheck**: Runs `vitest` and `tsc` across Node 20.x and 22.x [[.github/workflows/ci.yml:16-45]]().
2. **Security + License**: 
    - `npm audit` (blocks on high/critical vulnerabilities) [[.github/workflows/ci.yml:66-67]]().
    - `license-check.mjs` (blocks copyleft dependencies like GPL/LGPL not explicitly allowlisted) [[.github/workflows/ci.yml:71-72]]().
    - `consumer-gate.mjs` (prevents bypassing security layers like SSRF guards) [[.github/workflows/ci.yml:77-78]]().
3. **E2E Smoke**: Runs Playwright tests using `MOCK_ENGINES=1` to verify the core creation flow without external API dependencies [[.github/workflows/ci.yml:80-120]]().

**Sources:** [[.github/workflows/ci.yml:1-144]](), [[package-lock.json:73-76]]()

---

## Subscription & Plan Gating

The system includes a 4-tier subscription model (`free`, `creator`, `pro`, `enterprise`) [[lib/plan-gate.ts:22-22]]().

### Implementation
- **Middleware**: `checkPlan(request, minTier)` validates the user's tier against the required level [[lib/plan-gate.ts:43-69]]().
- **Linear Scaling**: Tier requirements are hierarchical (e.g., `pro` can access `creator` features) [[lib/plan-gate.ts:9-9]]().
- **Bypass**: `PLAN_GATE_DISABLED=1` allows bypassing gates in development, but is **forced off** in production for security [[lib/plan-gate.ts:53-62]]().

**Sources:** [[lib/plan-gate.ts:1-87]](), [[tests/v12-219-secret-hardening.test.ts:95-120]]()

---

# Page: Project Roadmap & Changelog

# Project Roadmap & Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- ROADMAP.md
- app/api/create-stream/route.ts
- [app/api/projects/[id]/rerun/route.ts](app/api/projects/[id]/rerun/route.ts)
- [app/api/projects/[id]/share/route.ts](app/api/projects/[id]/share/route.ts)
- app/api/stripe/webhook/route.ts
- app/dashboard/create/page.tsx
- [app/projects/[id]/page.tsx](app/projects/[id]/page.tsx)
- components/sidebar.tsx
- docker-compose.pg.yml
- docs/postgres-cutover-v9.md
- lib/consistency-policy.ts
- lib/pipeline-stages.ts
- lib/repos/user-repo.ts
- tests/cameo-storyboard-widgets.test.tsx
- tests/locked-characters-routing.test.ts
- tests/v12-2-1-asset-memory.test.ts
- tests/v4-2-1-db-driver.test.ts
- tests/v4-2-2-project-repo.test.ts
- tests/v6-4-1-pipeline-rerun.test.ts
- tests/v6-4-pipeline-stages.test.ts

</details>



This page documents the version history, feature milestones, and evolution of Wind Comic. It tracks the system's transition from a single-node SQLite demonstration to a production-grade platform utilizing PostgreSQL, Yjs-based real-time collaboration, and the "Quality Loop" multi-agent feedback system.

## 1. Project Purpose & Scope

Wind Comic is an AI-driven cinematic production platform that transforms natural language ideas into finished short-form dramas. The roadmap reflects a shift from basic prompt-to-video generation to a sophisticated orchestration of 8 specialized agents, focusing on visual consistency, narrative depth (McKee framework), and infrastructure resilience.

**Key Evolutionary Stages:**
*   **v1.x:** SQLite-based prototype with linear agent execution.
*   **v2.x:** Introduction of the `HybridOrchestrator`, PostgreSQL support, and asynchronous job queues.
*   **v3.x (Current):** Focus on the "Quality Loop" (Cameo Vision retry), multi-character consistency, and production-grade video composition.

---

## 2. Historical Changelog & Milestones

The system follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Major releases focus on architectural shifts, while minor releases introduce agent skills or provider integrations.

### Recent Version Highlights
| Version | Focus | Key Code Entities |
| :--- | :--- | :--- |
| **v2.12.0** | Public Release & Consistency | `services/cameo-retry.ts`, `lib/polish-prompts.ts` |
| **v2.11.0** | Polish Studio Pro | `lib/text-diff.ts`, `components/polish/IndustryAuditCard.tsx` |
| **v9.0.x** | Infrastructure Cutover | `lib/db-driver.ts`, `lib/repos/` (PG Migration) |
| **v6.4.x** | Pipeline Granularity | `lib/pipeline-stages.ts`, `app/api/projects/[id]/rerun/route.ts` |

**Sources:** [CHANGELOG.md:1-65](), [ROADMAP.md:1-18]()

---

## 3. The PostgreSQL Cutover (Infrastructure Evolution)

A critical milestone in the roadmap was the migration from `better-sqlite3` to a dual-driver system supporting **PostgreSQL 17**. This was necessitated by the need for multi-node deployment and resolving write-lock contention in high-concurrency environments.

### Dual-Driver Architecture
The system uses a factory pattern to select the database driver at runtime based on the `DB_DRIVER` environment variable.

*   **Registry:** `getDbDriver()` in `lib/db-driver.ts` acts as a singleton provider.
*   **Migration Strategy:** All raw `db.prepare` calls were migrated to repository classes (`user-repo.ts`, `project-repo.ts`, etc.) to ensure database-agnostic operations.

#### Database Transition Flow
The following diagram illustrates how the `DbDriver` abstracts the underlying engine from the application logic.

**Diagram: Database Abstraction Layer**
```mermaid
graph TD
    subgraph "Application Logic"
        [api/create-stream/route.ts] --> [lib/repos/project-repo.ts]
        [api/projects/id/rerun/route.ts] --> [lib/db-driver.ts]
    end

    subgraph "Persistence Layer (lib/db-driver.ts)"
        [DbDriverFactory] -- "DB_DRIVER=pg" --> [PostgresDriver]
        [DbDriverFactory] -- "DB_DRIVER=sqlite" --> [SqliteDriver]
    end

    [PostgresDriver] --> [docker-compose.pg.yml:postgres:17]
    [SqliteDriver] --> [lib/db.ts:better-sqlite3]
```
**Sources:** [docs/postgres-cutover-v9.md:1-26](), [tests/v4-2-1-db-driver.test.ts:24-41](), [lib/db-driver.ts:1-50]()

---

## 4. Feature Roadmap: Sprint A - Consistency Deepening

The current development focus (v2.12 Sprint A) is moving from "Prompt Injection" to "Automatic Closed-Loop Regeneration."

### 4.1 Multi-Character Face Lock (Cameo v2)
Previously, the system only supported a single `primary_character_ref`. The roadmap introduced `projects.locked_characters`, a JSON column storing up to 3 main characters with specific Consistency Weights (`cw`).

*   **Implementation:** `matchLockedCharactersInShot()` in `lib/consistency-policy.ts` performs exact and fuzzy substring matching between the script's character names and the locked registry.
*   **Priority Logic:** `matched-locked` > `user-locked` > `character-sheet`.

### 4.2 Cameo Vision Quality Loop
The "Quality Loop" uses Vision LLMs to score generated frames against reference images. If the score falls below the `CAMEO_RETRY_THRESHOLD` (default 75), the `HybridOrchestrator` triggers an automatic retry with a `cw` boost.

**Diagram: The Quality Loop (Vision Audit)**
```mermaid
sequenceDiagram
    participant O as HybridOrchestrator
    participant V as services/cameo-retry.ts
    participant LLM as GPT-4o Vision
    participant DB as lib/repos/asset-repo.ts

    O->>V: evaluateAndRetry(shotImage, refs)
    V->>LLM: scoreShotConsistency(shot, ref)
    LLM-->>V: returns score (e.g., 65)
    Note over V: score < CAMEO_RETRY_THRESHOLD
    V->>O: triggerRegeneration(cwBoost=25)
    O->>DB: updateAsset(stale=0)
    O->>V: evaluateAndRetry(newShotImage, refs)
    V-->>O: score 85 (Success)
```
**Sources:** [ROADMAP.md:82-127](), [lib/consistency-policy.ts:29-115](), [CHANGELOG.md:10-28]()

---

## 5. Specialized Creation Modes

The roadmap expands beyond the standard drama pipeline into specialized creative workflows, accessible via the `Sidebar` navigation.

| Mode | Route | Technical Component | Purpose |
| :--- | :--- | :--- | :--- |
| **MV Mode** | `/dashboard/mv` | `MusicGenPanel` | BPM-synced shot timing and chorus encryption. |
| **Motion Comic** | `/dashboard/comic` | Panel Segmentation | Image-to-Video (U2V) interpolation for comic assets. |
| **Long-form Intake** | `/dashboard/story-intake` | `lib/idea-normalizer.ts` | Splitting novels into episodic chapters. |
| **Script Polish** | `/dashboard/polish` | `lib/polish-prompts.ts` | McKee-based narrative auditing without full video generation. |

**Sources:** [components/sidebar.tsx:14-54](), [app/projects/[id]/page.tsx:8-49](), [ROADMAP.md:21-31]()

---

## 6. Testing & Stability

The project maintains a rigorous testing suite to ensure the stability of the orchestration logic and repository layers.

*   **Unit Tests:** 380+ tests using Vitest.
*   **Database Isolation:** Tests utilize a per-process SQLite instance to prevent side effects during repository validation.
*   **Critical Tests:**
    *   `tests/v4-2-2-project-repo.test.ts`: Validates async CRUD operations and JSON column handling for `locked_characters`.
    *   `tests/locked-characters-routing.test.ts`: Ensures correct character reference selection in multi-character scenes.
    *   `tests/cameo-retry.test.ts`: Verifies the decision logic for the vision-based retry loop.

**Sources:** [tests/v4-2-2-project-repo.test.ts:1-154](), [tests/v4-2-1-db-driver.test.ts:73-109](), [CHANGELOG.md:37-38]()

---

# Page: Core Architecture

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

# Page: Multi-Agent Pipeline & HybridOrchestrator

# Multi-Agent Pipeline & HybridOrchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- ROADMAP.md
- VERSIONS.md
- app/api/create-stream/route.ts
- app/api/cron/run-scheduled-publishes/route.ts
- [app/api/projects/[id]/chat/route.ts](app/api/projects/[id]/chat/route.ts)
- [app/api/projects/[id]/publish/route.ts](app/api/projects/[id]/publish/route.ts)
- [app/api/projects/[id]/vision-audit/route.ts](app/api/projects/[id]/vision-audit/route.ts)
- [app/api/projects/[id]/vision-audit/run/route.ts](app/api/projects/[id]/vision-audit/run/route.ts)
- [app/api/workflows/[id]/execute/route.ts](app/api/workflows/[id]/execute/route.ts)
- [app/api/workflows/[id]/execute/stream/route.ts](app/api/workflows/[id]/execute/stream/route.ts)
- [app/api/workflows/[id]/route.ts](app/api/workflows/[id]/route.ts)
- app/api/workflows/route.ts
- app/dashboard/create/page.tsx
- [app/projects/[id]/page.tsx](app/projects/[id]/page.tsx)
- components/nodes/storyboard-node.tsx
- components/project/distribution-panel.tsx
- components/sidebar.tsx
- db/schema.pg.sql
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/modelscope-intro.md
- lib/agent-workflow.ts
- lib/create-pipeline.ts
- lib/db.ts
- lib/publish-adapters/index.ts
- lib/publish-adapters/types.ts
- lib/publish-adapters/youtube.ts
- lib/repos/project-repo.ts
- lib/shot-enums.ts
- lib/vision-audit.ts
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
- tests/v3-4-vision-audit.test.ts
- tests/v4-1-agent-workflow.test.ts
- types/agents.ts

</details>



This page details the core orchestration engine of Wind Comic, focusing on the 8-agent specialized pipeline, the `HybridOrchestrator` state machine, and the `runCreatePipeline` lifecycle that transforms a single-line idea into a finished cinematic production.

## 1. The 8-Agent Specialized Pipeline

Wind Comic operates on an "Honest Multi-Agent" philosophy. Rather than relying on a single large model to generate a video, the system decomposes the production process into eight distinct roles, each governed by strict consistency contracts [README.md:43-46]().

### Pipeline Hierarchy & Hand-off
The pipeline follows a linear progression where each agent refines the artifacts of the previous stage.

| Agent | Role | Key Output / Artifact |
| :--- | :--- | :--- |
| **Director** | Strategic Planning | `DirectorPlan`: Scene breakdowns, character roles, and visual style keywords [types/agents.ts:9](). |
| **Writer** | Narrative Engine | `Script`: McKee-based 3-act structure, dialogue, and emotional beats [services/agents/writer-agent.ts:19](). |
| **Character Designer** | Visual Identity | `CharacterDNA`: 8-dimensional structural features (jaw, eyes, outfit) for consistency [lib/producer-enhance.ts:48-56](). |
| **Scene Designer** | Environment | `SceneAnchors`: Visual references for locations to prevent environment drift [lib/seedance-enhance.ts:38](). |
| **Storyboard** | Visual Blueprint | `Storyboard[]`: Composition sketches and vision-audited keyframes [services/hybrid-orchestrator.ts:24-29](). |
| **Video Producer** | Motion Generation | `VideoClip[]`: Multi-engine race (MiniMax, Kling, Veo) for best motion quality [services/hybrid-orchestrator.ts:90](). |
| **Editor** | Post-Production | `EditResult`: FFmpeg-based J-cuts, L-cuts, BGM alignment, and CJK subtitle burning [services/video-composer.ts:1-10](). |
| **Producer** | Quality Gate | `DirectorReview`: Final quality audit, cost attribution, and publish-readiness check [types/agents.ts:11](). |

**Sources:** [README.md:43-62](), [services/hybrid-orchestrator.ts:9-29](), [types/agents.ts:9-12]()

---

## 2. HybridOrchestrator & State Machine

The `HybridOrchestrator` is the central execution engine defined in `services/hybrid-orchestrator.ts`. It manages the transition between Natural Language Space (LLM prompts) and Code Entity Space (FFmpeg commands, DB records, and Provider API calls).

### Lifecycle of `runCreatePipeline`
The main entry point for generation is `runCreatePipeline`. It orchestrates the flow through a series of internal methods that correspond to the 8 agents.

#### Natural Language to Code Entity Mapping
The following diagram illustrates how high-level system concepts map to specific code entities within the orchestrator.

**Diagram: System Mapping (NL Space to Code Space)**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        Idea["'A reborn CEO confronts his ex...'"]
    end

    subgraph "Code Entity Space (System Logic)"
        Orch["HybridOrchestrator [services/hybrid-orchestrator.ts]"]
        Writer["runWriterAgent [services/agents/writer-agent.ts]"]
        Director["DirectorPlan Object [types/agents.ts]"]
        VComposer["VideoComposer [services/video-composer.ts]"]
        DB["ProjectRepo [lib/repos/project-repo.ts]"]
    end

    Idea -->|"POST /api/create-stream"| Orch
    Orch -->|"Generate Beat Sheet"| Writer
    Writer -->|"Return JSON Script"| Director
    Director -->|"Persist State"| DB
    Orch -->|"Assemble Final MP4"| VComposer
```
**Sources:** [services/hybrid-orchestrator.ts:19-21](), [app/api/create-stream/route.ts:1-10](), [types/agents.ts:9-12]()

---

## 3. The runCreatePipeline Lifecycle

The `runCreatePipeline` function manages the asynchronous execution of the entire production. It supports real-time progress updates via SSE (Server-Sent Events) [app/api/create-stream/route.ts:76-80]().

### Execution Sequence
1.  **Initialization**: Sanitizes input and sets up the project record in the database.
2.  **Director Stage**: Calls LLM to generate the `DirectorPlan`.
3.  **Writer Stage**: Uses the `runWriter` agent to expand the plan into a full script with dialogue and pacing cues [services/agents/writer-agent.ts:19]().
4.  **Asset Generation**: Parallelizes Character and Scene design.
5.  **Storyboard Rendering**: Generates frames. If `sketch-lock` is enabled, it first generates a B/W composition sketch [README.md:88-90]().
6.  **Vision Audit**: An automated loop where the system scores generated frames. If a score is `< 70`, it triggers an automatic re-render (`evaluateAndRetry`) [ROADMAP.md:116-126]().
7.  **Video Generation**: Dispatches requests to the `VideoProvider` registry.
8.  **Composition**: Calls `video-composer.ts` to perform FFmpeg concatenation and audio mixing [services/video-composer.ts:117-143]().

**Diagram: Data Flow & Artifact Refinery**
```mermaid
graph LR
    "Text Idea" -->|"DirectorAgent"| Plan["DirectorPlan (JSON)"]
    Plan -->|"WriterAgent"| Script["Script (JSON + Beats)"]
    Script -->|"StoryboardAgent"| Frames["Keyframes (PNG/URL)"]
    Frames -->|"VideoProducer"| Clips["VideoClips (MP4)"]
    Clips -->|"VideoComposer"| Final["Final Film (MP4)"]

    subgraph "Persistence Layer"
        Plan -.-> DB[("DbDriver (SQLite/PG)")]
        Frames -.-> S3["Asset Storage (S3/Local)"]
    end
```
**Sources:** [README.md:78-82](), [services/hybrid-orchestrator.ts:94-116](), [ROADMAP.md:116-126]()

---

## 4. Agent Contracts & Consistency

Consistency is maintained through "Explicit Contracts" passed between agents in the `progressiveRefs` and `CharacterDNA` structures.

### Character DNA & Identity Locking
The `CharacterDesigner` extracts an 8-dimensional DNA profile from character turnarounds using Vision LLMs [ROADMAP.md:128-134]().
*   **Implementation**: `traitsFromFace(imageUrl)` in `lib/character-traits.ts`.
*   **Usage**: The DNA is injected into the `visualPrompt` for every subsequent shot involving that character to prevent identity drift [lib/producer-enhance.ts:48-56]().

### Style Bible Enforcement
The Director generates a "Canonical Key Art" frame (the Style Bible). This image is used as the primary `--sref` (Style Reference) for all storyboard generation, ensuring visual coherence across the entire film [README.md:90-95]().

### Vision-Audit Loop
The `cameo-retry.ts` service implements a quality gate:
*   **Threshold**: Any shot scoring `< 75` on consistency is automatically queued for a retry [ROADMAP.md:116-120]().
*   **Logic**: It compares the generated `shotImage` against the `refImage` using a Vision LLM call [ROADMAP.md:117]().

**Sources:** [lib/producer-enhance.ts:48-56](), [ROADMAP.md:116-134](), [README.md:90-95]()

---

## 5. Key Implementation Files

| File Path | Role |
| :--- | :--- |
| `services/hybrid-orchestrator.ts` | The main state machine and entry point for `runCreatePipeline`. |
| `types/agents.ts` | Defines the interfaces for agent outputs (`Script`, `Storyboard`, `DirectorPlan`). |
| `services/agents/writer-agent.ts` | Implements the narrative logic based on the McKee framework. |
| `services/video-composer.ts` | The FFmpeg wrapper for final assembly and transition processing. |
| `lib/producer-enhance.ts` | Contains logic for `CharacterDNA` and asset ledger management. |
| `lib/cameo-vision.ts` | Logic for automated visual consistency scoring. |

**Sources:** [services/hybrid-orchestrator.ts:1-30](), [types/agents.ts:1-12](), [services/video-composer.ts:1-20](), [lib/producer-enhance.ts:48-56]()

---

# Page: Database Layer & Repositories

# Database Layer & Repositories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/cron/run-scheduled-publishes/route.ts
- [app/api/projects/[id]/asset-ledger/route.ts](app/api/projects/[id]/asset-ledger/route.ts)
- [app/api/projects/[id]/publish/route.ts](app/api/projects/[id]/publish/route.ts)
- [app/api/projects/[id]/rerun/route.ts](app/api/projects/[id]/rerun/route.ts)
- [app/api/projects/[id]/route.ts](app/api/projects/[id]/route.ts)
- [app/api/projects/[id]/share/route.ts](app/api/projects/[id]/share/route.ts)
- app/api/stripe/webhook/route.ts
- components/project/asset-ledger-panel.tsx
- components/project/distribution-panel.tsx
- db/schema.pg.sql
- docker-compose.pg.yml
- docs/postgres-cutover-v9.md
- docs/postgres-migration.md
- lib/asset-ledger.ts
- lib/create-pipeline.ts
- lib/db-dialect.ts
- lib/db-driver.ts
- lib/db-schema-export.ts
- lib/db.ts
- lib/pipeline-stages.ts
- lib/publish-adapters/index.ts
- lib/publish-adapters/types.ts
- lib/publish-adapters/youtube.ts
- lib/repos/asset-repo.ts
- lib/repos/project-repo.ts
- lib/repos/user-repo.ts
- scripts/pg-migrate.ts
- scripts/pg-verify.ts
- tests/asset-ledger.test.ts
- tests/v12-189-douyin-adapter.test.ts
- tests/v4-2-1-db-driver.test.ts
- tests/v4-2-2-project-repo.test.ts
- tests/v6-0-1-historical-media-fix.test.ts
- tests/v6-4-1-pipeline-rerun.test.ts
- tests/v6-4-pipeline-stages.test.ts

</details>



The Database Layer provides a unified persistence interface for Wind Comic, supporting a dual-driver architecture that allows seamless switching between **SQLite** (for local development and single-node demos) and **PostgreSQL** (for production multi-node deployments). The system utilizes a repository pattern to abstract raw SQL execution and ensure transactional integrity across different database dialects.

## Architecture & Dual-Driver System

Wind Comic uses a custom `DbDriver` abstraction to handle the differences between `better-sqlite3` and `pg`. This allows the application code to use standard SQL with `?` placeholders, which the driver automatically translates to `$1, $2...` for PostgreSQL when necessary [lib/repos/project-repo.ts:1-10]().

### Code Entity Mapping

| System Concept | Code Entity | Role |
|:---|:---|:---|
| **Database Entrypoint** | `lib/db.ts` | Initializer for SQLite and schema DDL [lib/db.ts:1-32]() |
| **Driver Factory** | `getDbDriver` | Returns `SqliteDriver` or `PostgresDriver` based on `DB_DRIVER` env [tests/v4-2-1-db-driver.test.ts:24-41]() |
| **Project Repository** | `project-repo.ts` | Handles `projects` table CRUD and cascade deletions [lib/repos/project-repo.ts:12-26]() |
| **Asset Repository** | `asset-repo.ts` | Manages `project_assets` (scripts, characters, videos) [lib/repos/asset-repo.ts:1-8]() |
| **Transaction Wrapper** | `driver.transaction` | Provides atomic execution context for multi-table writes [tests/v4-2-1-db-driver.test.ts:73-109]() |

### Data Access Flow

This diagram illustrates how a request (e.g., creating a project) flows from the API route through the repository to the specific database driver.

```mermaid
graph TD
    subgraph "API Layer"
        R["runCreatePipeline"]
    end

    subgraph "Repository Layer"
        PR["project-repo.ts"]
        AR["asset-repo.ts"]
    end

    subgraph "Driver Layer (DbDriver)"
        DD["getDbDriver()"]
        SD["SqliteDriver"]
        PD["PostgresDriver"]
    end

    subgraph "Physical Storage"
        SQ["qfmj.db (SQLite)"]
        PG["PostgreSQL Instance"]
    end

    R -->|calls| PR
    R -->|calls| AR
    PR -->|uses| DD
    AR -->|uses| DD
    DD -->|DB_DRIVER=sqlite| SD
    DD -->|DB_DRIVER=pg| PD
    SD --> SQ
    PD --> PG
```
**Sources:** [lib/create-pipeline.ts:12-27](), [lib/repos/project-repo.ts:13-15](), [tests/v4-2-1-db-driver.test.ts:24-35]()

## Core Schema & Tables

The schema is defined primarily in `lib/db.ts` for SQLite and mirrored in `db/schema.pg.sql` for PostgreSQL. Key tables include:

*   **`users`**: Authentication and subscription tier data [lib/db.ts:42-51]().
*   **`projects`**: The root container for a comic/video project, including metadata like `aspect` and `status` [lib/db.ts:53-63]().
*   **`project_assets`**: A polymorphic table storing all artifacts (Writer scripts, Character DNA, Storyboard images, Video files) [lib/db.ts:90-102]().
*   **`global_assets`**: A cross-project memory bank for reusing characters and scenes [lib/db.ts:157-172]().
*   **`pipeline_reruns`**: Audit log for tracking which stages were re-generated and which downstream assets were invalidated [db/schema.pg.sql:170-179]().

### Project-Asset Relationship

```mermaid
erDiagram
    users ||--o{ projects : "owns"
    projects ||--o{ project_assets : "contains"
    projects ||--o{ pipeline_reruns : "audits"
    projects ||--o{ chat_messages : "logs"
    project_assets ||--o{ project_quality_scores : "evaluated by"
    
    projects {
        text id PK
        text status "draft/active/completed/archived"
        text aspect "16:9 / 9:16"
        text locked_characters "JSON array of DNA"
    }
    
    project_assets {
        text id PK
        text type "script/character/video/etc"
        text data "JSON payload"
        integer shot_number
        integer stale "1 if needs regeneration"
    }
```
**Sources:** [lib/db.ts:53-102](), [lib/repos/project-repo.ts:110-118](), [db/schema.pg.sql:170-179]()

## Repository Implementations

### Project Repository (`project-repo.ts`)
Handles high-level project management. Notable for `deleteProjectCascade`, which performs an atomic cleanup of 15+ child tables within a single transaction to prevent orphaned data [lib/repos/project-repo.ts:125-137](). It also supports `insertProjectFull` used by the `HybridOrchestrator` to initialize a project with pre-defined character DNA and styles [lib/repos/project-repo.ts:167-185]().

### Asset Repository (`asset-repo.ts`)
Manages the `project_assets` table. It implements `upsertAsset`, an idempotent write function that either updates an existing asset (matching by `type` and `shot_number`) or creates a new one [lib/repos/asset-repo.ts:140-155](). This is critical for the `runCreatePipeline` resume/checkpoint logic.

### User Repository (`user-repo.ts`)
Manages authentication and Stripe subscription status. It includes `updateUserSubscription`, which uses `COALESCE` in SQL to ensure that `stripe_customer_id` is preserved even if a webhook event only provides tier updates [tests/v4-2-1-db-driver.test.ts:150-165]().

## Migration & PostgreSQL Cutover

The system was migrated from a pure SQLite implementation to the current dual-driver model to support horizontal scaling.

1.  **Dual-Write Strategy**: During the cutover (v9.0), write paths were migrated file-by-file from raw `db.prepare()` calls to repository methods [docs/postgres-cutover-v9.md:28-43]().
2.  **Schema Sync**: The PostgreSQL schema is kept in sync via `npm run pg:migrate`, which executes `db/schema.pg.sql` [docs/postgres-cutover-v9.md:18-26]().
3.  **JSON Handling**: SQLite stores JSON as `TEXT`, while PostgreSQL uses `JSONB` or `TEXT`. The repositories handle `JSON.stringify/parse` to maintain compatibility across drivers [lib/repos/asset-repo.ts:72-79]().

### Test Isolation
To prevent "Database is locked" errors during parallel testing with `vitest`, the system creates a unique, process-specific SQLite file for every test file [lib/db.ts:12-31](). These files are prefixed with `qfmj.test.[pid]` and are cleaned up by a global teardown script [lib/db.ts:28-30]().

**Sources:**
*   `lib/db.ts` (Core schema and SQLite init)
*   `lib/repos/project-repo.ts` (Project CRUD and cascading)
*   `lib/repos/asset-repo.ts` (Asset management and idempotency)
*   `docs/postgres-cutover-v9.md` (Migration strategy)
*   `tests/v4-2-1-db-driver.test.ts` (Driver abstraction details)

---

# Page: Async Job Queue & Pipeline Worker

# Async Job Queue & Pipeline Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- app/api/create-stream/gate/route.ts
- [app/api/pipeline-jobs/[id]/retry/route.ts](app/api/pipeline-jobs/[id]/retry/route.ts)
- app/api/pipeline-jobs/route.ts
- [app/api/series/[id]/export/route.ts](app/api/series/[id]/export/route.ts)
- [app/api/series/[id]/generate/route.ts](app/api/series/[id]/generate/route.ts)
- app/dashboard/jobs/page.tsx
- app/dashboard/master-prompt/page.tsx
- [app/dashboard/series/[id]/page.tsx](app/dashboard/series/[id]/page.tsx)
- docs/DEPLOYMENT.md
- docs/HARDENING-RESULT-v12.231.md
- docs/design-tokens.md
- lib/consumer-gate/baseline.json
- lib/consumer-gate/contracts.ts
- lib/consumer-gate/scan.ts
- lib/event-bus.ts
- lib/pipeline-checkpoints.ts
- lib/pipeline-worker.ts
- lib/repos/pipeline-job-repo.ts
- lib/repos/resource-lock-repo.ts
- lib/series-recap.ts
- lib/weekly-digest.ts
- tests/pipeline-job-repo.test.ts
- tests/v12-158-export-health-gate.test.ts
- tests/v12-182-series-resume.test.ts
- tests/v12-220-honesty.test.ts
- tests/v12-240-consumer-gate.test.ts
- tests/v12-243-provider-reachability.test.ts
- tests/v12-244-series-recap.test.ts

</details>



The Async Job Queue and Pipeline Worker system provides a robust, persistent mechanism for executing heavy multi-agent workflows (script generation, image generation, video synthesis, and FFmpeg composition) outside the standard HTTP request-response cycle. This architecture ensures that long-running tasks are not terminated by client disconnects or timeouts and can survive process restarts through a heartbeat and orphan recovery mechanism.

### System Overview & Data Flow

The system operates as a "Producer-Consumer" model using the database as a durable message broker.

1.  **Producer**: API routes (e.g., for series generation or single project creation) insert a job into the `pipeline_jobs` table with a `queued` state.
2.  **Worker Singleton**: A background worker (started via `ensurePipelineWorker`) polls the database for `queued` jobs.
3.  **Claiming**: The worker uses an optimistic locking mechanism to "claim" a job, moving it to `running` and incrementing its `attempts` count.
4.  **Execution**: The worker invokes `runCreatePipeline`, passing an `emit` function that dispatches real-time progress to the `event-bus` and persists logs to the DB.
5.  **Heartbeat**: While running, the worker updates a `heartbeat_at` timestamp every 15 seconds.
6.  **Finalization**: Upon completion or fatal error, the job state is updated to `done` or `failed`.

#### Entity Relationship & Flow Diagram
This diagram maps the natural language concepts to the specific code entities and database tables.

```mermaid
graph TD
    subgraph "Producer Space"
        A["POST /api/series/[id]/generate"] -- "calls" --> B["enqueuePipelineJob()"]
    end

    subgraph "Persistence Layer (lib/db.ts)"
        B -- "INSERT" --> C[("pipeline_jobs table")]
        L -- "INSERT" --> M[("pipeline_job_events table")]
    end

    subgraph "Worker Space (lib/pipeline-worker.ts)"
        D["ensurePipelineWorker()"] -- "setInterval" --> E["tick()"]
        E -- "claimNextJob()" --> F["runJob()"]
        F -- "heartbeatJob()" --> C
        F -- "calls" --> G["runCreatePipeline()"]
        G -- "callback: emit()" --> H["emitPipeline()"]
        H -- "appendJobProgress()" --> L["pipeline_job_events"]
        H -- "setJobStep()" --> C
        G -- "completion" --> I["completeJob() / failJob()"]
        I -- "UPDATE" --> C
    end

    subgraph "Real-time Space (lib/event-bus.ts)"
        H -- "EventEmitter.emit" --> K["SSE Stream / UI"]
    end
```
**Sources:** [lib/pipeline-worker.ts:1-30](), [lib/repos/pipeline-job-repo.ts:1-27](), [app/api/series/[id]/generate/route.ts:74-96]()

---

### Job States & Lifecycle

Jobs transition through four primary states, managed by the `PipelineJobState` type:

| State | Description | Transition Trigger |
| :--- | :--- | :--- |
| `queued` | Task is waiting in the queue. | `enqueuePipelineJob` or `failJob` (if retries remain). |
| `running` | Task is currently being processed by a worker. | `claimNextJob` (sets `attempts = attempts + 1`). |
| `done` | Task finished successfully. | `completeJob`. |
| `failed` | Task failed and exhausted all retries (Dead Letter). | `failJob` (when `attempts >= MAX_ATTEMPTS`). |

**Sources:** [lib/repos/pipeline-job-repo.ts:12-27](), [lib/repos/pipeline-job-repo.ts:156-166]()

---

### The Pipeline Worker Singleton

The worker is implemented as a `globalThis` singleton to prevent multiple instances from running in a single Node.js process during Next.js HMR (Hot Module Replacement).

*   **Concurrency Control**: The worker defaults to `MAX_ACTIVE = 2`. This allows one job to handle heavy FFmpeg composition while another handles LLM/Image generation without "starving" the queue. [lib/pipeline-worker.ts:26-30]()
*   **Tick Mechanism**: The `tick()` function runs every 1500ms. It includes a `ticking` flag to prevent re-entrancy, which is critical when using high-latency database drivers like PostgreSQL. [lib/pipeline-worker.ts:137-163]()
*   **Heartbeat**: A sub-process inside `runJob` updates the `heartbeat_at` column every 15 seconds (`HEARTBEAT_MS`) to signal that the worker is still alive. [lib/pipeline-worker.ts:71-74]()

**Sources:** [lib/pipeline-worker.ts:37-51](), [lib/pipeline-worker.ts:166-174]()

---

### Orphan Sweep & Recovery

If a server process crashes, jobs marked as `running` will stall. The system handles this via the `recoverOrphanJobs` mechanism.

*   **Logic**: Any job in the `running` state that hasn't updated its `heartbeat_at` for more than 90 seconds is considered an "orphan".
*   **Action**: The worker automatically moves these jobs back to `queued`. Because the `attempts` count was already incremented, the next worker to claim the job will trigger "Resume Semantics". [lib/pipeline-worker.ts:66-70]()
*   **Sweep Frequency**: The worker performs an orphan sweep every 30 seconds (`ORPHAN_SWEEP_MS`). [lib/pipeline-worker.ts:144-151]()

**Sources:** [lib/pipeline-worker.ts:66-70](), [lib/repos/pipeline-job-repo.ts:197-210]()

---

### Resume & Checkpoint Semantics

When a job is retried (either due to a crash or a recoverable error), the `runCreatePipeline` function is called with the `resume: true` flag.

*   **Step Tracking**: The `pipeline_jobs.step` column tracks the last successful stage (e.g., `writer`, `storyboard`, `video`). [lib/repos/pipeline-job-repo.ts:106-108]()
*   **Idempotency**: The orchestrator checks existing assets in the database. If a stage is marked as complete and assets exist, the worker skips the expensive AI generation calls and jumps to the next incomplete step. [lib/pipeline-worker.ts:113-115]()

**Sources:** [lib/pipeline-worker.ts:107-115](), [lib/repos/pipeline-job-repo.ts:20-22]()

---

### Dead Letter UI & Retry Logic

When a job reaches `MAX_ATTEMPTS` (default 3), it is marked as `failed`. This acts as a "Dead Letter Queue."

*   **Dead Letter UI**: The `listPipelineJobs` function allows the dashboard to display failed jobs, including the `last_error` message. [lib/repos/pipeline-job-repo.ts:178-194]()
*   **Manual Retry**: Users can trigger a manual retry via `requeueJob(id)`. This resets the state to `queued` and clears the `last_error`, but **preserves** the `attempts` count to ensure the worker continues from the last successful checkpoint. [lib/repos/pipeline-job-repo.ts:212-225]()

**Sources:** [lib/repos/pipeline-job-repo.ts:36-37](), [lib/repos/pipeline-job-repo.ts:156-166](), [lib/repos/pipeline-job-repo.ts:212-225]()

---

### Implementation Details: Progress Logging

The system transitioned from a "Read-Modify-Write" JSON column to an "Append-Only" event table to support high-concurrency and multi-instance deployments.

*   **`pipeline_job_events` Table**: Every significant event (plan generated, script finished, etc.) is inserted as a new row. [lib/repos/pipeline-job-repo.ts:120-125]()
*   **Event Ordering**: Uses a combination of `at` (ISO timestamp) and `ord` (incrementing integer) to ensure logs are replayed in the correct order in the UI. [lib/repos/pipeline-job-repo.ts:110-112]()
*   **Truncation**: To prevent infinite growth, `getJobProgressLog` only returns the most recent 400 events. [lib/repos/pipeline-job-repo.ts:35-36](), [lib/repos/pipeline-job-repo.ts:128-145]()

#### Progress Persistence Flow
```mermaid
sequenceDiagram
    participant W as PipelineWorker
    participant R as PipelineJobRepo
    participant DB as SQLite/Postgres
    participant EB as EventBus (Redis)

    W->>R: appendJobProgress(jobId, event)
    R->>DB: INSERT INTO pipeline_job_events
    W->>EB: emitPipeline(jobId, event)
    EB-->>Client: SSE Stream (Real-time)
    Note over Client: If disconnected, Client calls<br/>GET /api/pipeline-jobs/[id]/log
    Client->>R: getJobProgressLog(jobId)
    R->>DB: SELECT FROM pipeline_job_events
    DB-->>Client: Full Event History (Replay)
```
**Sources:** [lib/repos/pipeline-job-repo.ts:120-145](), [lib/event-bus.ts:91-94](), [lib/pipeline-worker.ts:81-93]()

---

# Page: Provider Plugin Architecture

# Provider Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/dependabot.yml
- .github/workflows/ci.yml
- app/api/admin/plugin-stats/route.ts
- app/api/auth/lib.ts
- app/api/tools/url-to-brief/route.ts
- docs/plugin-chain-cutover.md
- docs/stage23-engine-deepening-plan.md
- e2e/publish.spec.ts
- lib/consumer-gate/baseline.ts
- lib/image-providers/builtins.ts
- lib/image-providers/gemini-image.ts
- lib/image-providers/openai-gpt-image.ts
- lib/image-providers/registry.ts
- lib/native-av.ts
- lib/plan-gate.ts
- lib/plugin-chain-router.ts
- lib/plugin-chain-telemetry.ts
- lib/provider-health-cache.ts
- lib/tts-providers/builtins.ts
- lib/tts-providers/registry.ts
- lib/video-providers/builtins.ts
- lib/video-providers/registry.ts
- lib/video-providers/types.ts
- package-lock.json
- scripts/license-check.mjs
- services/grok-imagine.service.ts
- services/ltx.service.ts
- services/seedance.service.ts
- tests/native-av.test.ts
- tests/plan-gate.test.ts
- tests/v12-219-secret-hardening.test.ts
- tests/v12-238-issue11-image-providers.test.ts
- tests/v12-63-video-transient-retry.test.ts
- tests/v12-7-0-tts-registry.test.ts
- tests/v12-78-kling-elements.test.ts
- tests/v12-8-0-provider-health.test.ts
- tests/v3-2-plugin-chain-telemetry.test.ts

</details>



The **Provider Plugin Architecture** is a registry-based system designed to decouple the multi-agent orchestration logic from specific AI service implementations (LLM, Image, Video, TTS). It enables a "Bring Your Own" (BYO) key philosophy, where developers can plug in new providers by implementing a standard interface and registering them with a priority-based dispatcher.

## 1. System Design & Registry

The architecture is built around typed registries for each modality. Each registry maintains a collection of providers, each defined by an `id`, `priority`, and an `available()` check that gates the provider based on environment variables.

### Provider Registration
Providers are registered using modality-specific functions (e.g., `registerVideoProvider`). The registration includes metadata about capabilities, such as support for reference images or specific durations.

*   **Video Registry**: [lib/video-providers/registry.ts:1-20]()
*   **Image Registry**: [lib/image-providers/registry.ts:1-20]()
*   **TTS Registry**: [lib/tts-providers/registry.ts:1-20]()

### The Dispatcher Logic
When a generation task is requested, the `selectProviders` function filters the registry based on:
1.  **Availability**: The `available()` function must return true (usually checking for API keys) [lib/video-providers/builtins.ts:94-99]().
2.  **Capabilities**: Matching task requirements (e.g., `supportsSubjectReference` for Minimax S2V) [lib/video-providers/builtins.ts:200-205]().
3.  **Health**: Excluding providers currently in a "circuit broken" state [docs/stage23-engine-deepening-plan.md:58-60]().
4.  **Priority**: Sorting by a numeric `priority` (lower values run first) [lib/image-providers/builtins.ts:51-51]().

**Entity Mapping: Natural Language to Code Space**

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| Video Dispatcher | `dispatchVideoGenerate` | [lib/video-providers/registry.ts]() |
| Image Registry | `ImageProvider` Interface | [lib/image-providers/types.ts]() |
| Built-in Adapter | `registerImageProvider` | [lib/image-providers/builtins.ts:44-70]() |
| Health Cache | `isProviderHealthy` | [lib/provider-health-cache.ts]() |

**Sources:** [lib/video-providers/builtins.ts:1-20](), [lib/image-providers/builtins.ts:1-10](), [docs/stage23-engine-deepening-plan.md:12-16]()

---

## 2. PLUGIN_CHAIN_MODE & Execution Flow

The system supports three operational modes via the `PLUGIN_CHAIN_MODE` environment variable, allowing for safe testing of new providers.

### Execution Modes
1.  **`off`**: Bypasses the plugin registry and uses the hardcoded legacy "fallback" logic (e.g., direct calls to `MinimaxService`). Note: In v12.239, if a custom image provider is detected, the system may implicitly upgrade to `primary` for that modality to ensure user-configured keys are not ignored [lib/plugin-chain-router.ts:142-153]().
2.  **`shadow`**: Executes the legacy fallback logic for the user result but simultaneously runs the plugin chain in the background. Results are compared for telemetry without affecting the user experience [lib/plugin-chain-router.ts:69-86]().
3.  **`primary`**: The plugin chain is the first point of contact. If all registered providers fail, the system falls back to the legacy logic [lib/plugin-chain-router.ts:52-67]().

### Telemetry and Cutover
Events are recorded in the `plugin_chain_events` table. A "Cutover Ready" state is achieved when a provider in `shadow` mode reaches a `shadowAgreeRate >= 0.98` over at least 50 samples [docs/stage23-engine-deepening-plan.md:14-14]().

**Diagram: Plugin Execution Flow (`runWithPlugin`)**

```mermaid
graph TD
    Start["Request Generation"] --> ModeCheck{"Check PLUGIN_CHAIN_MODE"}
    
    ModeCheck -- "off" --> Fallback["Execute legacy fallback logic"]
    
    ModeCheck -- "primary" --> TryPlugin["dispatchXxxGenerate (Registry)"]
    TryPlugin -- "Success" --> RecordHit["recordPluginEvent (primary_hit)"]
    TryPlugin -- "Failure" --> PrimaryFallback["Execute legacy fallback logic"]
    PrimaryFallback --> RecordFallback["recordPluginEvent (primary_fallback)"]
    
    ModeCheck -- "shadow" --> Parallel["Parallel Execution"]
    Parallel --> FallbackShadow["Execute legacy fallback logic (User Result)"]
    Parallel --> ShadowSample{"shouldSampleShadow?"}
    ShadowSample -- "Yes" --> TryShadow["Try Plugin (Background)"]
    TryShadow -- "Success" --> RecordAgree["recordPluginEvent (shadow_agree)"]
    TryShadow -- "Failure" --> RecordDisagree["recordPluginEvent (shadow_disagree)"]

    RecordHit --> End["Return Result"]
    RecordFallback --> End
    Fallback --> End
    FallbackShadow --> End
```
**Sources:** [lib/plugin-chain-router.ts:42-88](), [docs/stage23-engine-deepening-plan.md:14-14]()

---

## 3. Soft Circuit Breaking & Health

To prevent "thundering herd" issues and repeated calls to failing services, the system implements a **Soft Circuit Breaker** via `lib/provider-health-cache.ts`.

### Health States and TTL
Providers are marked as "down" with a Time-To-Live (TTL) based on the error type:
*   **Auth/Fatal Errors (401, 403)**: 5-minute cooldown [docs/stage23-engine-deepening-plan.md:58-60]().
*   **Quota/Capacity Errors (503)**: 5-minute cooldown.
*   **Rate Limiting (429)**: 1-minute cooldown.
*   **Timeouts**: No cooldown (transient).

The `selectProviders` function calls `isProviderHealthy(id)` synchronously to filter the available list [docs/stage23-engine-deepening-plan.md:58-60]().

**Sources:** [lib/provider-health-cache.ts](), [docs/stage23-engine-deepening-plan.md:57-62]()

---

## 4. BYO Key Philosophy & Configuration

The system is designed to be "provider-agnostic." A minimum viable configuration only requires `OPENAI_API_KEY` and `MINIMAX_API_KEY` [.env.example:8-11]().

### Key Provider Implementations
*   **Video**: Supports Google Veo 3.1, Kling (v1/v1.6), Minimax (Hailuo-2.3/S2V-01), and Vidu [lib/video-providers/builtins.ts:4-7]().
*   **Image**: Supports Midjourney (via aggregators), Minimax image-01, and Flux-Kontext [lib/image-providers/builtins.ts:1-7]().
*   **TTS**: Primarily uses Minimax T2A-v2 (`speech-2.8-hd`) with fallback to `vectorengine-tts` [lib/tts-providers/builtins.ts:1-11]().

### Budget Guardrails
The `assertBudget` function acts as a final gate before expensive generations. It is called as the **first await** in major pipelines (e.g., `create-stream`) to prevent LLM costs if the user has exceeded their `budget_hard_cap_cny` [docs/stage23-engine-deepening-plan.md:42-45]().

**Diagram: Provider Configuration and Registration**

```mermaid
graph LR
    subgraph "Environment Variables (.env)"
        MJ_KEY["MJ_API_KEY"]
        MM_KEY["MINIMAX_API_KEY"]
        VEO_KEY["VEO_API_KEY"]
    end

    subgraph "Provider Adapters"
        MJA["MJ Adapter"]
        MMA["Minimax Adapter"]
        VEA["Veo Adapter"]
    end

    subgraph "Registry Space"
        IR["Image Registry"]
        VR["Video Registry"]
    end

    MJ_KEY --> MJA
    MM_KEY --> MMA
    VEO_KEY --> VEA

    MJA -- "registerImageProvider" --> IR
    MMA -- "registerVideoProvider" --> VR
    VEA -- "registerVideoProvider" --> VR

    IR -- "selectProviders" --> Dispatcher["Plugin Router"]
    VR -- "selectProviders" --> Dispatcher
```
**Sources:** [.env.example:1-17](), [lib/image-providers/builtins.ts:43-70](), [lib/video-providers/builtins.ts:81-114](), [lib/plan-gate.ts:43-69]()

---

# Page: AI Generation Services

# AI Generation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/health/providers/route.ts
- lib/character-studio.ts
- lib/config.ts
- lib/gateway-budget.ts
- lib/language-detect.ts
- lib/llm-client.ts
- lib/llm-health.ts
- lib/mckee-skill.ts
- lib/shot-quality-gate.ts
- lib/subtitle-burn.ts
- lib/tts-providers/vectorengine-tts.ts
- lib/video-export.ts
- lib/voice-routing.ts
- services/kling.service.ts
- services/lipsync-providers.ts
- services/minimax.service.ts
- services/tts.service.ts
- tests/v12-120-llm-client-health.test.ts
- tests/v12-127-gateway-budget.test.ts
- tests/v12-134-language-select.test.ts
- tests/v12-149-engine-weather.test.ts
- tests/v12-179-180-lang-quality.test.ts
- tests/v12-212-lipsync-subtitle.test.ts
- tests/v12-215-realtest-findings.test.ts
- tests/v12-229-voice-catalog.test.ts
- tests/v12-61-llm-fallback-health.test.ts
- tests/v12-75-gate-config.test.ts
- tests/v12-83-vision-fallback.test.ts
- tests/v12-94-openrouter-tier.test.ts
- tests/v3-5-subtitle-burn.test.ts
- tests/v3-5-video-export.test.ts
- tests/v6-7-provider-health.test.ts
- tests/v6-9-vectorengine-tts.test.ts
- tests/v9-7-4-voice-routing.test.ts

</details>



The AI Generation Services layer acts as the unified interface between the high-level multi-agent pipeline and the diverse ecosystem of AI providers (MiniMax, Kling, OpenAI, etc.). This layer handles model routing, quota management, quality validation, and content sanitization to ensure consistent output regardless of individual provider volatility.

## System Overview

The system abstracts individual AI capabilities into specialized services. These services are orchestrated by the `HybridOrchestrator` but operate as independent plugins that can be swapped or chained.

### AI Service Architecture

```mermaid
graph TD
    subgraph ["Natural Language Space"]
        Prompt["Story/Scene Prompt"]
        Script["Dialogue/Narrative"]
    end

    subgraph ["Code Entity Space (Services)"]
        LLM["callLLMWithFallback (lib/llm-client.ts)"]
        Video["MinimaxService / KlingService"]
        TTS["TTSService (services/tts.service.ts)"]
        Vision["scoreShotStyle (lib/shot-quality-gate.ts)"]
    end

    Prompt --> LLM
    LLM --> Script
    Script --> TTS
    Prompt --> Video
    Video --> Vision
    Vision -- "Fail (Retry)" --> Video
    Vision -- "Pass" --> Final["Final Asset"]
```
**Sources:** [lib/llm-client.ts:95-156](), [services/minimax.service.ts:114-171](), [lib/shot-quality-gate.ts:135-156]()

---

## Core Domains

### 1. Video Generation Engines
The platform integrates multiple high-end video models, primarily **MiniMax (video-01)** and **Kling (v3)**. It supports Text-to-Video (T2V), Image-to-Video (I2V), and specialized Character Consistency (S2V/Elements) modes. The system includes a `sanitizePromptForMinimax` layer to prevent safety filter triggers by replacing sensitive terms (e.g., "blood" → "red liquid") before API calls [services/minimax.service.ts:19-47]().

For details, see [Video Generation Engines](#3.1).

### 2. LLM Client & Quality Gate
All text generation is routed through `callLLMWithFallback`, which manages a multi-tier fallback chain: **Primary (DeepSeek/Claude) → OpenRouter → MiniMax** [lib/llm-client.ts:18-51](). To ensure visual quality, the `scoreShotStyle` function uses Vision LLMs to audit generated frames for "plastic" 3D textures, baked-in AI gibberish text, or anatomical distortions [lib/shot-quality-gate.ts:22-28]().

For details, see [LLM Client & Quality Gate](#3.2).

### 3. Text-to-Speech & Voice System
The `TTSService` manages a catalog of 22 distinct voices [lib/character-studio.ts:144-163](). It handles complex voice routing where internal aliases (e.g., `young_female_cn`) are mapped to provider-specific IDs like `female-shaonv` for MiniMax or `nova` for OpenAI-compatible endpoints [lib/character-studio.ts:146-149](). It also supports `language_boost` parameters for high-fidelity multi-lingual output [services/tts.service.ts:185-189]().

For details, see [Text-to-Speech & Voice System](#3.3).

### 4. Lip-Sync & Audio Processing
Lip-syncing is performed via provider routing (Kling, Sync.so, etc.). The system implements an "honest-downgrade" policy: if the target language (e.g., Russian or Korean) is not natively supported by the lip-sync model's phonemes, the system defaults to `none` to avoid uncanny valley distortions, as "no lip-sync is better than bad lip-sync" [lib/language-detect.ts:24-30](), [tests/v12-179-180-lang-quality.test.ts:10-16]().

For details, see [Lip-Sync & Audio Processing](#3.4).

---

## Provider Health & Monitoring

The system monitors the "Engine Weather" (引擎天气) to detect provider outages or credit bankruptcy.

| Component | Role | Logic Location |
| :--- | :--- | :--- |
| **Health Cache** | Tracks 429/503 errors to temporarily bypass saturated models. | [lib/llm-health.ts]() |
| **Budget Guard** | Detects 402/403 "Insufficient Balance" errors and halts routing to that gateway. | [lib/gateway-budget.ts]() |
| **Provider Probe** | Real-time endpoint testing for latency and status reporting. | [app/api/health/providers/route.ts:29-56]() |

```mermaid
graph LR
    subgraph ["Health & Budget Logic"]
        H["llm-health.ts"]
        B["gateway-budget.ts"]
    end

    Request["API Request"] --> H
    H -- "Healthy?" --> B
    B -- "Funded?" --> Call["Actual API Call"]
    Call -- "429/Timeout" --> H
    Call -- "402/403" --> B
```
**Sources:** [lib/llm-client.ts:98-101](), [lib/llm-health.ts](), [lib/gateway-budget.ts]()

---

## Shared Utilities

- **Content Sanitization**: `sanitizePromptForMinimax` replaces violent, political, or adult keywords with safe semantic equivalents [services/minimax.service.ts:19-38]().
- **Language Detection**: `detectLanguage` uses character distribution (CJK vs. Latin) to determine the narrative language and lock the LLM's output format [lib/language-detect.ts:34-42]().
- **Subtitle Styles**: `getSubtitleStyle` provides platform-specific presets (Douyin, TikTok, YouTube) including font resolution for CJK environments [lib/subtitle-burn.ts:68-98]().

**Sources:** [services/minimax.service.ts:40-47](), [lib/language-detect.ts:34-42](), [lib/subtitle-burn.ts:68-98]()

---

# Page: Video Generation Engines

# Video Generation Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/regenerate-shot/route.ts](app/api/projects/[id]/regenerate-shot/route.ts)
- app/api/regenerate-shot/route.ts
- app/api/u2v-flf/route.ts
- app/api/u2v/route.ts
- components/nodes/video-node.tsx
- lib/language-detect.ts
- lib/mckee-skill.ts
- lib/native-av.ts
- lib/prompt-templates.ts
- lib/subtitle-burn.ts
- lib/video-export.ts
- lib/video-providers/builtins.ts
- lib/video-providers/types.ts
- lib/video-transcode.ts
- services/grok-imagine.service.ts
- services/kling.service.ts
- services/lipsync-providers.ts
- services/ltx.service.ts
- services/minimax.service.ts
- services/seedance.service.ts
- services/veo.service.ts
- tests/native-av.test.ts
- tests/u2v-validation.test.ts
- tests/v12-134-language-select.test.ts
- tests/v12-141-camera-select.test.ts
- tests/v12-150-batch-rerender.test.ts
- tests/v12-173-sora-sunset.test.ts
- tests/v12-179-180-lang-quality.test.ts
- tests/v12-197-kling-flf.test.ts
- tests/v12-207-security.test.ts
- tests/v12-212-lipsync-subtitle.test.ts
- tests/v12-215-realtest-findings.test.ts
- tests/v12-78-kling-elements.test.ts
- tests/v2-14-camera-presets.test.ts
- tests/v2-14-u2v-flf-integration.test.ts
- tests/v2-16-plan-gate-matrix.test.ts
- tests/v2-16-video-transcode.test.ts
- tests/v3-5-subtitle-burn.test.ts
- tests/v3-5-video-export.test.ts

</details>



The video generation layer provides a unified interface for transforming text prompts and reference images into high-quality cinematic sequences. It abstracts multiple high-end providers (Minimax, Kling, Veo, Vidu) into a consistent provider-plugin architecture, handling quota management, safety sanitization, and complex camera control parameters.

## Architectural Overview

The system uses a **Registry-based Provider Pattern** to decouple the orchestration logic from specific API implementations. Each engine is encapsulated in a service class and registered with a priority and capability set.

### Code Entity Space: Provider Registry
The following diagram bridges the natural language concepts of "Video Engines" to the specific code entities in `lib/video-providers/`.

```mermaid
graph TD
    subgraph "Registry Layer"
        Registry["registerVideoProvider (lib/video-providers/registry.ts)"]
        Builtins["builtins.ts (lib/video-providers/builtins.ts)"]
    end

    subgraph "Service Implementation"
        Minimax["MinimaxService (services/minimax.service.ts)"]
        Kling["KlingService (services/kling.service.ts)"]
        Veo["VeoService (services/veo.service.ts)"]
    end

    Builtins -->|Uses| Minimax
    Builtins -->|Uses| Kling
    Builtins -->|Uses| Veo
    Builtins -->|Registers| Registry
```
**Sources:** [lib/video-providers/builtins.ts:1-114](), [lib/video-providers/registry.ts:1-20]()

## MinimaxService (Hailuo / S2V)

Minimax is the primary engine for **Subject Consistency (S2V)** and high-motion realism. It supports Text-to-Video (T2V), Image-to-Video (I2V), and the advanced S2V-01 model for multi-subject consistency.

### Key Capabilities
*   **S2V-01 Multi-Subject:** Allows locking multiple characters via `subjectReferences` [services/minimax.service.ts:180-195]().
*   **Prompt Sanitization:** The `sanitizePromptForMinimax` function rewrites sensitive terms (e.g., "blood" → "red liquid") to bypass strict safety filters [services/minimax.service.ts:19-47]().
*   **Quota Fallback:** Detects code `2056` (usage limit) to trigger automatic routing to "Fast" versions or alternative engines [services/minimax.service.ts:97-99]().

### Data Flow: S2V Reference Handling
```mermaid
graph LR
    Input["Input: firstFrame + subjectRefs"] --> Filter["buildS2VRefImages"]
    Filter --> Dedupe["Set(Deduplication)"]
    Dedupe --> Limit["Slice(0, 3)"]
    Limit --> API["Minimax S2V-01 API"]
```
**Sources:** [services/minimax.service.ts:106-112](), [services/minimax.service.ts:181-195]()

## KlingService (v3 / FLF / Elements)

Kling is utilized for its strong Chinese language understanding and unique **First-Last-Frame (FLF)** interpolation, which ensures visual continuity between two keyframes.

### Technical Details
*   **Model Routing:** Defaults to `kling-v3`, supporting durations up to 15 seconds [services/kling.service.ts:73-79]().
*   **4K Rendering:** Opt-in high-resolution mode (approx. ¥6/5s) that is mutually exclusive with camera control [services/kling.service.ts:82-85]().
*   **Elements Consistency:** When `KLING_ELEMENTS=1` is enabled, it uses `kling-v1-6` to process frontal and multi-angle character references [services/kling.service.ts:123-139]().
*   **Camera Control:** Supports professional cinematic movements (pan, tilt, zoom) via `camera_control` parameters for supported models [services/kling.service.ts:108-116]().

**Sources:** [services/kling.service.ts:73-139](), [lib/video-providers/builtins.ts:119-168]()

## VeoService (Google / Sora-2 Fallback)

Veo serves as a high-stability provider through the `qingyuntop` gateway. It features a robust model-level fallback chain to handle "pool saturation" errors.

### Implementation Logic
*   **Fallback Chain:** If the primary model (e.g., `veo3.1`) returns a transient error (429/timeout), the service automatically iterates through `fallbackModels` [services/veo.service.ts:98-157]().
*   **Sora-2 Sunset Logic:** Automatically filters out `sora` models after the 2026-09-24 retirement date to prevent silent 401 failures [services/veo.service.ts:105-115]().
*   **Format Adaptation:** Switches between `unified` and `openai` request formats depending on the target model [services/veo.service.ts:123-126]().

**Sources:** [services/veo.service.ts:54-166](), [lib/video-providers/builtins.ts:84-114]()

## Lip-Sync & Audio Synchronization

The `LipSyncService` provides mouth-movement alignment for generated videos. It routes between Kling, Sync.so, and Hailuo providers.

### Language-Based "Honest Downgrade"
Due to phoneme limitations in current AI models, the system implements a strict language policy:
*   **Supported:** `zh` and `en` proceed with full lip-sync.
*   **Downgraded:** `ja`, `ko`, and `ru` are marked as `none` because "incorrect lip-sync is more jarring than no lip-sync" [lib/language-detect.ts:14-30](), [tests/v12-179-180-lang-quality.test.ts:10-22]().

**Sources:** [services/lipsync-providers.ts:34-44](), [lib/language-detect.ts:76-78]()

## Budget & Safety Guardrails

All video generation requests pass through a centralized gate to prevent resource exhaustion and ensure content compliance.

### Execution Pipeline
1.  **Auth Guard:** Verifies project ownership and user session [app/api/regenerate-shot/route.ts:30-34]().
2.  **Budget Assertion:** Estimates cost based on provider and duration (e.g., ¥1.8 base for U2V) and checks against user balance [app/api/u2v/route.ts:138-144]().
3.  **Plan Gate:** Restricts high-cost models (15s Vidu/Kling Pro) to "Pro" tier users [app/api/u2v/route.ts:148-155]().
4.  **Prompt Guardrail:** Sanitizes prompts for motion-specific safety and enhances them with cinematic keywords [app/api/u2v/route.ts:158-164]().

**Sources:** [app/api/u2v/route.ts:109-164](), [app/api/regenerate-shot/route.ts:16-46]()

## Summary Table: Engine Capabilities

| Feature | Minimax (S2V) | Kling (v3) | Veo (3.1) | Vidu (Q3) |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Use** | Multi-Subject | FLF / 4K | Stability | Speed |
| **Max Duration** | 6s | 15s | 10s | 8s |
| **Ref Images** | Up to 3 | Elements (4) | Multiple | Single |
| **Priority** | 80 | 70 | 60 | 75 |
| **Unique Ability** | Multi-subject S2V | First-Last Frame | Fallback Chain | Ent v2 API |

**Sources:** [lib/video-providers/builtins.ts:84-210]()

---

# Page: LLM Client & Quality Gate

# LLM Client & Quality Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/api-status/route.ts
- app/api/health/providers/route.ts
- [app/api/projects/[id]/health/route.ts](app/api/projects/[id]/health/route.ts)
- [app/api/series/[id]/health/route.ts](app/api/series/[id]/health/route.ts)
- components/create/engine-weather.tsx
- lib/broll.ts
- lib/config.ts
- lib/engine-capability-notes.ts
- lib/film-health-io.ts
- lib/film-health.ts
- lib/gateway-budget.ts
- lib/llm-client.ts
- lib/llm-health.ts
- lib/quality-report.ts
- lib/shot-quality-gate.ts
- tests/v12-111-fix-ledger.test.ts
- tests/v12-120-llm-client-health.test.ts
- tests/v12-126-baked-text-regen.test.ts
- tests/v12-127-gateway-budget.test.ts
- tests/v12-149-engine-weather.test.ts
- tests/v12-153-film-health.test.ts
- tests/v12-161-weather-pulse.test.ts
- tests/v12-216-capability-notes.test.ts
- tests/v12-61-llm-fallback-health.test.ts
- tests/v12-66-quality-report.test.ts
- tests/v12-75-gate-config.test.ts
- tests/v12-83-vision-fallback.test.ts
- tests/v12-94-openrouter-tier.test.ts
- tests/v12-95-broll.test.ts
- tests/v6-7-provider-health.test.ts

</details>



The LLM Client and Quality Gate systems provide a resilient execution layer for AI generation tasks. By implementing a multi-tier fallback architecture, health caching, and Vision-based quality auditing, the system ensures high-quality output even during provider instability or API quota exhaustion.

## 1. Multi-Tier LLM Routing Architecture

The core of the LLM interaction is managed by `callLLMWithFallback` [lib/llm-client.ts:95-156](). This function implements a cascading retry strategy across multiple providers to ensure high availability.

### 1.1 The Attempt Chain
The system constructs a prioritized list of `LLMAttempt` objects using `buildLLMAttempts` [lib/llm-client.ts:18-51](). The chain follows a specific order:
1.  **Primary Provider**: The main creative or general model (e.g., DeepSeek or Claude via the primary gateway) [lib/llm-client.ts:22-24]().
2.  **Same-Gateway Alternates**: Models on the same provider/gateway (defined in `OPENAI_ALT_MODELS`) to handle model-specific rate limits without changing keys [lib/llm-client.ts:29-35]().
3.  **OpenRouter Tier**: A managed routing layer providing access to 70+ providers, acting as a high-resilience middle tier [lib/llm-client.ts:39-46]().
4.  **MiniMax Fallback**: The final "slow" fallback, typically using reasoning models with higher latency but high reliability [lib/llm-client.ts:47-49]().

### 1.2 Transient Error Handling
The client distinguishes between fatal errors and "transient" errors (e.g., 429 Rate Limit, 503 Service Unavailable) via `isTransientLLMError` [lib/llm-client.ts:63-65](). Transient errors trigger an exponential backoff retry on the *same* endpoint before falling back to the next provider in the chain [lib/llm-client.ts:111-153]().

### Data Flow: LLM Request Lifecycle

```mermaid
graph TD
    subgraph "Request Initiation"
        A["callLLMWithFallback(opts)"] --> B["buildLLMAttempts()"]
        B --> C["filterHealthyAttempts()"]
        C --> D["filterFundedAttempts()"]
    end

    subgraph "Execution Loop"
        D --> E{"Next Attempt in Chain"}
        E -- "Yes" --> F["Fetch chat/completions"]
        F --> G{"HTTP 200 & Content?"}
        G -- "Yes" --> H["stripThink() & Return"]
        G -- "No (429/500/Timeout)" --> I["markLLMDown()"]
        I --> J{"Retries Left?"}
        J -- "Yes" --> K["Wait & Retry same endpoint"]
        K --> F
        J -- "No" --> E
        G -- "No (402/403 Quota)" --> L["markGatewayOutOfCredits()"]
        L --> E
    end

    subgraph "Cleanup"
        E -- "No (All Failed)" --> M["Return Error"]
    end
```
**Sources:** [lib/llm-client.ts:95-156](), [lib/llm-health.ts](), [lib/gateway-budget.ts:54-58]()

## 2. Health Cache & Circuit Breakers

To prevent "white-hitting" failing endpoints, the system employs two layers of circuit breaking.

### 2.1 LLM Health Cache
Managed in `lib/llm-health.ts`, this system tracks 429/503/Timeout events. If a model fails, it is marked as "down" for a cooling period (default 90s), causing `filterHealthyAttempts` to skip it in subsequent calls [lib/llm-client.ts:145-146]().

### 2.2 Gateway Budget (Bankruptcy) Guard
The `lib/gateway-budget.ts` module handles 402/403 errors indicating exhausted quotas.
*   **Detection**: `isOutOfCreditsError` identifies strings like "insufficient balance" or "quota exceeded" [lib/gateway-budget.ts:25-32]().
*   **Circuit Breaking**: `markGatewayOutOfCredits` places the entire host (e.g., `api.qingyuntop.top`) into a 10-minute cooling period [lib/gateway-budget.ts:35-38]().
*   **Filtering**: `filterFundedAttempts` removes attempts using "bankrupt" gateways [lib/gateway-budget.ts:54-58]().

**Sources:** [lib/llm-health.ts](), [lib/gateway-budget.ts:1-72]()

## 3. Vision-Based Shot Quality Gate

The Quality Gate (`lib/shot-quality-gate.ts`) is a VLM-driven audit layer that scores generated frames before they are used in video production.

### 3.1 Scoring Logic
The `evaluateShotStyle` (internally `scoreShotStyle`) function sends frames to a VLM (Vision Language Model) using `SHOT_GATE_SYSTEM_PROMPT` [lib/shot-quality-gate.ts:22-28](). The model returns a `ShotStyleScore` object:

| Metric | Range | Description |
| :--- | :--- | :--- |
| `photoreal` | 0-100 | Scores realism vs. "plastic/3D" look [lib/shot-quality-gate.ts:24](). |
| `hasBakedText` | bool | Detects AI-generated gibberish or unwanted captions [lib/shot-quality-gate.ts:25](). |
| `quality` | 0-100 | Detects facial distortion, extra fingers, or artifacts [lib/shot-quality-gate.ts:26](). |

### 3.2 Vision Fallback Chain
Since Vision APIs are often saturated, the gate uses a dedicated fallback chain `resolveVisionFallbacks` [lib/shot-quality-gate.ts:112-130]():
1.  **Primary Vision**: Specified in `VISION_FALLBACK_BASE_URL`.
2.  **OpenRouter Vision**: Defaults to `qwen3-vl-235b-a22b-instruct` [lib/shot-quality-gate.ts:121]().
3.  **MiniMax Vision**: Direct connection to `abab7-chat-preview` [lib/shot-quality-gate.ts:127]().

### 3.3 Regeneration Logic
If a shot fails `shotGatePass` [lib/shot-quality-gate.ts:78-86](), the system generates a `gateFixHint` [lib/shot-quality-gate.ts:89-95](). This hint is appended to the prompt for a "rebirth" (retry), specifically instructing the AI to avoid the detected issues (e.g., "absolutely NO text" for `baked-text` failures) [lib/shot-quality-gate.ts:92]().

**Sources:** [lib/shot-quality-gate.ts:1-156]()

## 4. Pexels B-Roll Fallback

When AI video generation fails or the quality gate rejects multiple attempts, the system falls back to Pexels B-roll实拍素材 (live-action footage) [lib/broll.ts:4-8]().

1.  **Query Construction**: `buildBrollQuery` strips cinematic terminology (e.g., "dolly zoom", "4k") to create a natural language search for Pexels [lib/broll.ts:12-26]().
2.  **Ranking**: `rankBrollFiles` prioritizes footage by aspect ratio (vertical vs. horizontal), resolution, and duration [lib/broll.ts:48-68]().
3.  **Visual Screening**: `screenBrollForBakedText` uses the Quality Gate's VLM to ensure the Pexels footage doesn't contain hardcoded foreign subtitles [lib/broll.ts:80-101]().

**Sources:** [lib/broll.ts:1-163](), [tests/v12-95-broll.test.ts]()

## 5. Observability: Engine Weather & Quality Reports

### 5.1 Engine Weather (Frontend)
The `EngineWeather` component [components/create/engine-weather.tsx:47-73]() provides a real-time status bar on the dashboard. It consumes `/api/api-status` to display:
*   Active DB alerts (exhausted/saturated) [app/api/api-status/route.ts:31-41]().
*   Bankrupt gateways from the memory cache [app/api/api-status/route.ts:45-46]().
*   Recent failure rates for Kling, Minimax, and Veo [app/api/api-status/route.ts:51-56]().

### 5.2 Quality Ledger
Every intervention (retry, fallback, gate rejection) is recorded as a `QualityEvent` [lib/quality-report.ts:10-14](). The `summarizeQualityLedger` function aggregates these into a `healthScore` (0-100) [lib/quality-report.ts:34-82]():
*   **Retry**: -5 points [lib/quality-report.ts:27]().
*   **B-roll Fallback**: -8 points [lib/quality-report.ts:32]().
*   **Ken Burns (Still) Fallback**: -12 points [lib/quality-report.ts:28]().
*   **Missing Video**: -15 points [lib/quality-report.ts:30]().

### Code Entity Space Mapping

```mermaid
classDiagram
    class callLLMWithFallback {
        <<function>>
        +LLMCallOpts opts
        +buildLLMAttempts()
        +filterHealthyAttempts()
        +filterFundedAttempts()
    }
    class QualityGate {
        <<module>>
        +scoreShotStyle(imageUrl)
        +shotGatePass(score)
        +gateFixHint(reasons)
    }
    class GatewayBudget {
        <<module>>
        +markGatewayOutOfCredits(url)
        +isGatewayOutOfCredits(url)
        +listOutOfCreditsGateways()
    }
    class EngineWeather {
        <<ReactComponent>>
        +weatherSegments()
        +load()
    }

    callLLMWithFallback ..> GatewayBudget : checks credits
    QualityGate ..> callLLMWithFallback : uses for VLM scoring
    EngineWeather ..> GatewayBudget : displays bankruptcy status
```
**Sources:** [lib/llm-client.ts](), [lib/shot-quality-gate.ts](), [lib/gateway-budget.ts](), [components/create/engine-weather.tsx]()

---

# Page: Text-to-Speech & Voice System

# Text-to-Speech & Voice System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/lipsync/render/route.ts](app/api/projects/[id]/lipsync/render/route.ts)
- [app/api/projects/[id]/music/route.ts](app/api/projects/[id]/music/route.ts)
- [app/api/projects/[id]/shot-audio/route.ts](app/api/projects/[id]/shot-audio/route.ts)
- app/api/voice-clone/route.ts
- components/project/lipsync-panel.tsx
- components/project/music-gen-panel.tsx
- components/project/voice-shelf.tsx
- lib/character-studio.ts
- lib/lipsync-align.ts
- lib/repos/consent-log-repo.ts
- lib/tts-prosody.ts
- lib/tts-providers/vectorengine-tts.ts
- lib/voice-routing.ts
- services/tts.service.ts
- tests/v12-208-voice-clone-ui.test.ts
- tests/v12-221-voice-consent.test.ts
- tests/v12-229-voice-catalog.test.ts
- tests/v12-87-speech-fit.test.ts
- tests/v6-9-vectorengine-tts.test.ts
- tests/v9-7-4-voice-routing.test.ts
- tests/v9-7-6-lipsync-align.test.ts

</details>



The Text-to-Speech (TTS) and Voice System provides high-fidelity, emotionally-aware voiceovers for generated scripts. It handles the transition from text dialogue to audio assets, ensuring character consistency through a deterministic voice routing engine, multi-provider fallback (MiniMax and VectorEngine), and a secure voice cloning pipeline.

## System Architecture & Data Flow

The TTS system operates as a service layer called by the `shot-audio` API and the `LipSyncService`. It maps character names to specific voice IDs and applies prosody (emotion) parameters before dispatching requests to AI providers.

### TTS Generation Flow

1.  **Request**: The `/api/projects/[id]/shot-audio` endpoint triggers a full-project synthesis [app/api/projects/[id]/shot-audio/route.ts:44-62]().
2.  **Routing**: The `buildVoiceRouting` utility assigns a stable `voiceId` to each character based on gender inference and collision prevention [lib/voice-routing.ts:35-74]().
3.  **Prosody**: `deriveProsody` translates script emotions (e.g., "Anger", "Sadness") and "Emotion Temperature" into numeric speed, pitch, and volume adjustments [lib/tts-prosody.ts:77-106]().
4.  **Dispatch**: The `dispatchTTSGenerate` registry selects the best provider (VectorEngine for speed/variety, MiniMax for emotion/cloning) [lib/tts-providers/registry.ts]().
5.  **Persistence**: Resulting audio is saved via `persistAsset` and linked to the project as a `shot-audio` asset [app/api/projects/[id]/shot-audio/route.ts:89-95]().

### Code Entity Map: Audio Generation
Title: TTS Service Entity Relationship
```mermaid
graph TD
    subgraph "API Layer"
        SA_POST["POST /api/projects/[id]/shot-audio"]
        VC_POST["POST /api/voice-clone"]
    end

    subgraph "Logic Layer"
        VR["lib/voice-routing.ts<br/>(buildVoiceRouting)"]
        DP["lib/tts-prosody.ts<br/>(deriveProsody)"]
        CS["lib/character-studio.ts<br/>(VOICE_CATALOG)"]
    end

    subgraph "Service Layer"
        TTSS["services/tts.service.ts<br/>(TTSService)"]
        VCS["services/voice-clone.service.ts"]
        REG["lib/tts-providers/registry.ts"]
    end

    subgraph "Providers"
        VE["lib/tts-providers/vectorengine-tts.ts"]
        MMX["services/tts.service.ts<br/>(MiniMax T2A)"]
    end

    SA_POST --> VR
    SA_POST --> DP
    VR --> CS
    SA_POST --> REG
    REG --> VE
    REG --> MMX
    VC_POST --> VCS
```
**Sources:** [app/api/projects/[id]/shot-audio/route.ts:44-118](), [services/tts.service.ts:130-156](), [lib/voice-routing.ts:35-74](), [lib/tts-providers/vectorengine-tts.ts:41-79]()

---

## Voice Routing & Catalog

To prevent "clashing voices" where multiple characters sound identical, the system uses a 22-slot `VOICE_CATALOG` [lib/character-studio.ts:144-170]().

### Gender Inference & Collision Prevention
The `buildVoiceRouting` function performs the following:
*   **Gender Inference**: Uses regex hints (e.g., "姐", "妈" for female; "哥", "爷" for male) to categorize characters [lib/voice-routing.ts:15-29]().
*   **Stable Assignment**: The first time a character name is encountered, it is assigned a voice from the gender-matched pool. This assignment is stored in a `Map` to ensure consistency across episodes [lib/voice-routing.ts:35-47]().
*   **Global De-duplication**: The system prioritizes unused voices in the sub-pool before falling back to the general pool, ensuring that even in a large cast, characters remain distinct [lib/voice-routing.ts:48-72]().

### Effective Voice Priority
When determining the final voice for a shot, the system follows this hierarchy:
1.  **Force**: A global project-level override.
2.  **Override**: A per-character manual selection from the `VoiceShelf` UI.
3.  **Routing**: The automatically assigned stable voice.
4.  **Default**: `narrator_male_cn` [lib/voice-routing.ts:87-96]().

**Sources:** [lib/voice-routing.ts:1-97](), [lib/character-studio.ts:128-170](), [tests/v9-7-4-voice-routing.test.ts:20-49]()

---

## TTS Providers

The system uses a provider-plugin architecture to handle speech generation.

### VectorEngine TTS (Primary)
Used as the main production path due to its speed and support for OpenAI-compatible voices.
*   **Model**: `gpt-4o-mini-tts` (via `VE_TTS_MODEL`) [lib/tts-providers/vectorengine-tts.ts:54]().
*   **Voice Mapping**: Maps internal catalog IDs to OpenAI voices (`alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer`) [lib/tts-providers/vectorengine-tts.ts:23-33]().

### MiniMax TTS (Emotion & Fallback)
Used for high-emotion scenes and voice cloning.
*   **Model**: `speech-2.8-hd` [services/tts.service.ts:169]().
*   **Emotion Mapping**: Supports native MiniMax emotion enums [services/tts.service.ts:177]().
*   **Language Boost**: Supports `zh-CN`, `en-US`, `ja-JP`, etc., to prevent accent distortion [services/tts.service.ts:17-20]().

**Sources:** [lib/tts-providers/vectorengine-tts.ts:41-79](), [services/tts.service.ts:156-205]()

---

## Voice Cloning & Consent

The system allows users to clone voices from a 10-second audio sample. Due to the sensitive nature of deep synthesis, a **Consent Gate** is enforced.

### Consent Logging
Every cloning request must include a `consent` object containing:
*   `authorized`: Boolean confirmation of permission.
*   `purpose`: The intended use case.
*   `ownerDeclaration`: A legal affirmation string.

These details are logged to the `consent_log` table via `recordConsent` before the AI service is invoked. If logging fails, the process is aborted [app/api/voice-clone/route.ts:88-95]().

### Cloning Implementation
The `cloneVoice` service interacts with MiniMax to create a custom `voice_id`. This ID is then stored and can be selected in the `VoiceShelf` component to be applied to specific characters [app/api/voice-clone/route.ts:97-108](), [components/project/voice-shelf.tsx:30-53]().

**Sources:** [app/api/voice-clone/route.ts:17-30](), [app/api/voice-clone/route.ts:88-108](), [components/project/voice-shelf.tsx:132-136]()

---

## Character Studio & Turnaround Prompts

The Character Studio handles the visual and vocal identity of characters.

### Multi-View Turnaround
To ensure visual consistency, the system generates prompts for four standard views:
1.  `front`: Front view, symmetrical.
2.  `three_quarter`: 45-degree turn.
3.  `side`: 90-degree profile.
4.  `back`: Facing away.

These prompts include a `SHEET_CONSTRAINT` to enforce a neutral A-pose and consistent outfit across all views [lib/character-studio.ts:35-41](), [lib/character-studio.ts:64-67]().

### Logic Flow: Character Identity
Title: Character Turnaround & Voice Binding
```mermaid
graph LR
    subgraph "CharacterTraits / DNA"
        DNA["CharacterDna"]
        Traits["CharacterTraits<br/>(Age/Gender)"]
    end

    subgraph "Prompt Generation"
        BTP["buildTurnaroundPrompts"]
        SC["SHEET_CONSTRAINT"]
    end

    subgraph "Voice Binding"
        VCAT["VOICE_CATALOG"]
        VB["Voice Binding Logic"]
    end

    DNA --> BTP
    SC --> BTP
    Traits --> VB
    VCAT --> VB
    BTP --> P["Image Prompts<br/>(Front/Side/Back)"]
    VB --> VID["Voice ID"]
```
**Sources:** [lib/character-studio.ts:25-91](), [lib/character-studio.ts:94-126]()

---

## Prosody & Shot Fitting

### Emotion-Driven Prosody
The `deriveProsody` function uses regex matching on the shot's `emotion` field to set baseline parameters. It then applies a ±20% adjustment based on the `emotionTemperature` (-10 to +10) [lib/tts-prosody.ts:37-54](), [lib/tts-prosody.ts:88-93]().

### Shot-Length Adaptation
To prevent audio from being cut off by the next shot, the `fitSpeechToShot` utility calculates the estimated duration of the text (approx. 4.3 characters/sec for CJK). If the audio exceeds the shot duration (minus a 0.25s "breathing" buffer), it increases the TTS speed up to 1.3x [lib/tts-prosody.ts:143-166]().

**Sources:** [lib/tts-prosody.ts:77-106](), [lib/tts-prosody.ts:158-167]()

---

# Page: Lip-Sync & Audio Processing

# Lip-Sync & Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/audio-check/route.ts](app/api/projects/[id]/audio-check/route.ts)
- [app/api/projects/[id]/lipsync/render/route.ts](app/api/projects/[id]/lipsync/render/route.ts)
- [app/api/projects/[id]/shot-audio/route.ts](app/api/projects/[id]/shot-audio/route.ts)
- components/project/clip-with-audio.tsx
- components/project/lipsync-panel.tsx
- docs/stage20-editing-audio-plan.md
- docs/stage21-asset-consistency-plan.md
- e2e/clip-audio.spec.ts
- e2e/edit-style.spec.ts
- lib/audio-ducking.ts
- lib/audio-encode.ts
- lib/audio-health.ts
- lib/character-dna.ts
- lib/edit-style.ts
- lib/lipsync-align.ts
- services/lipsync.service.ts
- services/video-export-service.ts
- tests/audio-health.test.ts
- tests/v12-195-audio-quality.test.ts
- tests/v12-196-subtitle-armor.test.ts
- tests/v12-206-audio-precision.test.ts
- tests/v12-67-bgm-ducking.test.ts
- tests/v2-21-character-dna.test.ts
- tests/v2-21-lipsync.test.ts
- tests/v2-21-pacing-audit.test.ts
- tests/v9-7-6-lipsync-align.test.ts

</details>



This page describes the technical implementation of lip-synchronization, audio post-production, and the intelligent audio-visual alignment pipeline. The system ensures that character dialogue matches visual mouth movements while maintaining high-fidelity audio through ducking, normalization, and precision encoding.

## 1. Lip-Sync Architecture & Service Routing

The `LipSyncService` acts as a provider-agnostic gateway for generating talking-head videos. It routes requests to various engines (e.g., Kling, Sync.so, Hailuo, or self-hosted Wav2Lip/SadTalker) based on configuration and availability [app/api/projects/[id]/lipsync/render/route.ts:19-20]().

### Data Flow: Lip-Sync Generation
The generation process follows a three-step data gathering phase before dispatching to the provider:
1.  **Face Source**: Prioritizes user-provided URLs, falling back to the latest storyboard frame for the specific shot [app/api/projects/[id]/lipsync/render/route.ts:62-71]().
2.  **Audio Source**: Prioritizes user-provided URLs, falling back to the synthesized `shot-audio` asset [app/api/projects/[id]/lipsync/render/route.ts:75-83]().
3.  **Viseme Track**: Derived from the script's dialogue using `planVisemes` if not explicitly provided [app/api/projects/[id]/lipsync/render/route.ts:86-93]().

### Lip-Sync Rendering Workflow
```mermaid
graph TD
    subgraph "Request Space"
        API["/api/projects/[id]/lipsync/render"]
        Body["ShotNumber + faceUrl + audioUrl"]
    end

    subgraph "Entity Space"
        AssetRepo["AssetRepository (listAssetsByType)"]
        LSProvider["LipSyncProvider Registry"]
        Storage["AssetStorage (persistAsset)"]
    end

    API -->|1. Fetch Assets| AssetRepo
    AssetRepo -->|Storyboard Frame| API
    AssetRepo -->|Shot Audio| API
    API -->|2. Dispatch| LSProvider
    LSProvider -->|External Call| Engine["Kling / Wav2Lip / Sync.so"]
    Engine -->|Video Stream| LSProvider
    LSProvider -->|3. Persist| Storage
    Storage -->|Final URL| API
    API -->|4. Record Cost| CostLog["cost_log_repo"]
```
**Sources:** [app/api/projects/[id]/lipsync/render/route.ts:44-125](), [services/lipsync.service.ts]()

## 2. Audio Processing & Ducking

To prevent background music (BGM) from masking voiceovers, the system implements **Sidechain Compression (Ducking)**. When both BGM and voiceover are present, the BGM volume is automatically suppressed during speech segments [lib/audio-ducking.ts:1-9]().

### Key Audio Filters
*   **Sidechain Ducking**: Uses `asplit` to duplicate the voiceover stream; one copy acts as the sidechain trigger for `sidechaincompress` applied to the BGM [lib/audio-ducking.ts:38-42]().
*   **Loudness Normalization**: Implements EBU R128 standards (-14 LUFS, -1.5 dBTP) to ensure consistent volume across different platforms [lib/audio-ducking.ts:51-57]().
*   **Two-Pass Normalization**: An opt-in process (`AUDIO_LOUDNORM_2PASS=1`) that first measures the audio's integrated loudness and then applies a linear adjustment for higher precision [lib/audio-ducking.ts:64-93]().

### Ducking Parameters
| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `BGM_DUCK_ATTACK` | 20ms | How fast the BGM volume drops when speech starts [lib/audio-ducking.ts:35](). |
| `BGM_DUCK_RELEASE`| 350ms | How fast the BGM volume returns after speech ends [lib/audio-ducking.ts:36](). |
| `BGM_DUCK_RATIO`  | 4 | The compression ratio applied to the BGM [lib/audio-ducking.ts:37](). |

**Sources:** [lib/audio-ducking.ts:30-43](), [tests/v12-67-bgm-ducking.test.ts:8-16]()

## 3. Alignment & Quality Control

The system includes a `LipSyncPanel` for quality assurance, calculating the alignment score between audio energy envelopes and viseme tracks [components/project/lipsync-panel.tsx:4-8]().

### Alignment Logic
1.  **RMS Envelope**: Extracts the power envelope of the voiceover audio [components/project/lipsync-panel.tsx:12]().
2.  **Viseme Correlation**: Measures the correlation between the "mouth open" amount in the viseme track and the audio energy [components/project/lipsync-panel.tsx:147-152]().
3.  **Honest Downgrade**: If the language is unsupported or the engine is unconfigured, the UI displays a `warn` or `block` state rather than failing silently [components/project/lipsync-panel.tsx:32-37]().

### Audio-Visual Sync Entity Mapping
```mermaid
classDiagram
    class LipSyncPlan {
        +number readiness
        +string level
        +LinePlan[] perLine
    }
    class LinePlan {
        +number shotNumber
        +VisemeKeyframe[] visemes
        +LineAlignment alignment
    }
    class LineAlignment {
        +number score
        +boolean alignable
        +string[] issues
    }
    class AudioDucking {
        +buildDuckingFilters()
        +shouldDuck()
    }
    LipSyncPlan "1" *-- "many" LinePlan
    LinePlan "1" *-- "1" LineAlignment
    AudioDucking ..> LinePlan : "Influences duration"
```
**Sources:** [components/project/lipsync-panel.tsx:17-30](), [lib/lipsync-align.ts]()

## 4. Audio Encoding & Localization

The `video-export-service.ts` handles the final encoding of audio for different platforms. It adjusts bitrates based on the target platform (e.g., higher bitrates for YouTube, optimized for Douyin) [services/video-export-service.ts:109]().

### Localization Policy
When a project is localized, the system triggers the following:
*   **TTS Re-synthesis**: Dialogue is re-rendered in the target language [app/api/projects/[id]/shot-audio/route.ts:82-96]().
*   **Viseme Recalculation**: Viseme tracks are updated to match the new audio duration and phonemes [app/api/projects/[id]/lipsync/render/route.ts:91-93]().
*   **Subtitle Re-burning**: Subtitles are burnt into the video using fonts appropriate for the target language (e.g., CJK font support) [services/video-export-service.ts:82-93]().

**Sources:** [services/video-export-service.ts:17](), [app/api/projects/[id]/shot-audio/route.ts:82-96](), [lib/audio-encode.ts]()

---

# Page: Scriptwriting & Narrative Engine

# Scriptwriting & Narrative Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/timeline/route.ts](app/api/projects/[id]/timeline/route.ts)
- components/nodes/storyboard-node.tsx
- components/project/cinema-timeline.tsx
- components/project/continuity-console.tsx
- components/project/emotion-rhythm-chart.tsx
- components/project/pacing-chart.tsx
- components/project/shot-workshop-tab.tsx
- lib/hook-audit.ts
- lib/language-detect.ts
- lib/mckee-skill.ts
- lib/narration-timeline.ts
- lib/pacing-audit.ts
- lib/shot-enums.ts
- lib/subtitle-burn.ts
- lib/timeline-tracks.ts
- lib/video-export.ts
- lib/writer-enhance.ts
- services/kling.service.ts
- services/lipsync-providers.ts
- services/minimax.service.ts
- tests/v12-13-0-action-pacing.test.ts
- tests/v12-134-language-select.test.ts
- tests/v12-142-shot-enums.test.ts
- tests/v12-179-180-lang-quality.test.ts
- tests/v12-212-lipsync-subtitle.test.ts
- tests/v12-215-realtest-findings.test.ts
- tests/v12-225-agent-contracts.test.ts
- tests/v12-6-0-beat-sheet.test.ts
- tests/v3-1-timeline-tracks.test.ts
- tests/v3-5-subtitle-burn.test.ts
- tests/v3-5-video-export.test.ts
- tests/v6-2-4-narration-timeline.test.ts
- types/agents.ts

</details>



The Scriptwriting & Narrative Engine is the creative core of Wind Comic, responsible for transforming a high-level premise or existing script into a structured, cinematically viable screenplay. It leverages the **McKee methodology** to ensure dramatic tension and utilizes a multi-pass **Writer Agent** to generate detailed shot-by-shot instructions, including the high-precision **MicroBeat** system for video generation.

## Narrative Methodology

The engine is built on the storytelling principles of Robert McKee (Expectation Gap, Subtext) and Richard Walter [lib/mckee-skill.ts:1-9](). It focuses on three core pillars:
1.  **Expectation Gap**: The engine ensures that every scene contains a gap between a character's intent and the actual result, driving the narrative forward [lib/mckee-skill.ts:61-62]().
2.  **Character Paradox**: Characters are defined by internal contradictions (e.g., "a pacifist forced into war") rather than flat archetypes [lib/mckee-skill.ts:64-65]().
3.  **Sensory Writing**: Prompts are engineered to include "Five-Senses" descriptions (lighting, atmosphere, soundscape, smell) to provide rich context for downstream visual agents [lib/mckee-skill.ts:103-113]().

### Natural Language to Code Entity Space

The following diagram illustrates how narrative concepts are mapped to specific code structures and data models used by the agents.

**Diagram: Narrative-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Premise["Premise / Idea"]
        Conflict["Dramatic Conflict"]
        Visuals["Sensory Description"]
        Dialogue["Subtextual Dialogue"]
    end

    subgraph "Code Entity Space"
        DP["DirectorPlan (types/agents.ts)"]
        SS["ScriptShot (types/agents.ts)"]
        MB["MicroBeat (types/agents.ts)"]
        LD["LanguageDirective (lib/language-detect.ts)"]
    end

    Premise -->|Orchestrated by| DP
    Conflict -->|Assigned as| BeatFunction["BeatFunction (hook, reverse, cliffhanger)"]
    BeatFunction --> SS
    Visuals -->|Structured into| MB
    Dialogue -->|Processed by| LD
    MB -->|Part of| SS
```
Sources: [types/agents.ts:87-164](), [lib/language-detect.ts:97-111](), [lib/mckee-skill.ts:68-124]()

---

## The Writer Agent

The **Writer Agent** (`AgentRole.WRITER`) is responsible for the transition from story structure to technical 분경 (storyboard) data [types/agents.ts:4](). It operates in a multi-pass generation mode to ensure cinematic quality.

### MicroBeat Sequences
To solve the "static character" problem in AI video generation, the engine uses **MicroBeats**. Instead of a single static description, a `ScriptShot` is broken down into 2-4 segments with explicit timestamps (e.g., "0-2s: character looks up", "2-5s: character smiles") [types/agents.ts:85-116]().

| Field | Purpose | Example |
| :--- | :--- | :--- |
| `ts` | Display timestamp | "0-2s" |
| `action` | Verb-heavy movement chain | "Lunges forward, sword gleaming" |
| `camera` | Cinematic lens/movement | "CU, low-angle, push-in" |
| `speedRamp` | Pacing control | "0.2x slow-mo on impact" |

For details on the generation logic and cinematic laws, see **[McKee Methodology & Writer Agent](#4.1)**.

Sources: [types/agents.ts:90-116](), [types/agents.ts:148-149]()

---

## Pacing & Narrative Audit

The system includes an automated "Critic" layer that analyzes the generated script for dramatic effectiveness before any assets are rendered.

### Pacing Audit System
The `pacing-audit.ts` module calculates a **Conflict Score** and **Reversal Density** [4.2]. It checks for "flat" sections where no narrative movement occurs. This data is visualized in the **Cinema Timeline** via the `PacingChart` and `EmotionRhythmChart` [components/project/pacing-chart.tsx]().

### Hook & Cliffhanger Audit
The `hook-audit.ts` evaluates the opening shot against strategies like `mystery`, `flashforward`, or `action` [lib/mckee-skill.ts:75](). It also ensures every episode ends with a `cliffhanger` beat function to maximize viewer retention [types/agents.ts:88]().

**Diagram: Script Validation Flow**
```mermaid
sequenceDiagram
    participant W as Writer Agent
    participant A as Audit Engine (lib/pacing-audit.ts)
    participant D as Director Console
    
    W->>A: Submit ScriptShot[]
    A->>A: calculateEmotionTemperature()
    A->>A: detectHookStrategy()
    A->>A: checkDialogueCoverage()
    A-->>D: Return Scores (Conflict, Pacing, Rhythm)
    D->>D: Render PacingChart (components/project/pacing-chart.tsx)
```
Sources: [lib/mckee-skill.ts:17-18](), [types/agents.ts:130-151](), [app/api/projects/[id]/timeline/route.ts:87-90]()

For details on analytical tools and thresholds, see **[Pacing Audit & Narrative Analysis](#4.2)**.

---

## Multilingual Support

The engine supports 9+ languages through a "Honest Downgrade" policy [lib/language-detect.ts:10-31](). 

*   **Language Directives**: Injected into LLM prompts to lock dialogue and narration to the target language while keeping `visualPrompt` in English for better compatibility with video models like Kling or Minimax [lib/language-detect.ts:97-111]().
*   **Lip-Sync Constraints**: Since most lip-sync models (Kling, Sync.so) are optimized for `zh` and `en`, the system automatically downgrades other languages to "none" or "approximate" to avoid uncanny valley effects [lib/language-detect.ts:75-78](), [services/lipsync-providers.ts:64-66]().

Sources: [lib/language-detect.ts:21-31](), [tests/v12-179-180-lang-quality.test.ts:9-16]()

---

## Child Pages

*   **[McKee Methodology & Writer Agent](#4.1)**: Deep dive into the storytelling framework, the Seventh Law cinematic lock, and the two-pass Writer agent implementation.
*   **[Pacing Audit & Narrative Analysis](#4.2)**: Technical details on the scoring algorithms, the Cinema Timeline's analytical charts, and the Hook/Cliffhanger validation logic.

---

# Page: McKee Methodology & Writer Agent

# McKee Methodology & Writer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/polish-script/route.ts
- [app/api/projects/[id]/review-status/route.ts](app/api/projects/[id]/review-status/route.ts)
- app/api/script-drafts/route.ts
- app/api/upload/comment-attachment/route.ts
- app/dashboard/characters/page.tsx
- components/agent-chat-sidebar.tsx
- components/nodes/storyboard-node.tsx
- components/project/storyboard-regen-modal.tsx
- components/ui/audio-player-modal.tsx
- components/ui/script-viewer-modal.tsx
- components/ui/video-modal.tsx
- lib/language-detect.ts
- lib/mckee-skill.ts
- lib/script-drafts.ts
- lib/script-parser.ts
- lib/shot-enums.ts
- lib/slim-prompts.ts
- lib/subtitle-burn.ts
- lib/text-control.ts
- lib/video-export.ts
- lib/writer-enhance.ts
- services/kling.service.ts
- services/lipsync-providers.ts
- services/minimax.service.ts
- tests/polish-api.test.ts
- tests/script-detection.test.ts
- tests/v12-13-0-action-pacing.test.ts
- tests/v12-134-language-select.test.ts
- tests/v12-142-shot-enums.test.ts
- tests/v12-179-180-lang-quality.test.ts
- tests/v12-212-lipsync-subtitle.test.ts
- tests/v12-215-realtest-findings.test.ts
- tests/v12-225-agent-contracts.test.ts
- tests/v12-264-av-sync.test.ts
- tests/v12-6-0-beat-sheet.test.ts
- tests/v2-15-script-drafts.test.ts
- tests/v2-22-text-control.test.ts
- tests/v3-1-timeline.test.ts
- tests/v3-5-subtitle-burn.test.ts
- tests/v3-5-video-export.test.ts
- tests/v7-1-llm-client.test.ts
- tests/v9-2-2-slim-prompts.test.ts
- types/agents.ts

</details>



The scriptwriting engine in Wind Comic is built upon the storytelling principles of Robert McKee (*Story*, *Dialogue*, *Character*). It transforms high-level ideas or raw scripts into production-ready beat sheets and MicroBeat sequences optimized for AI video generation engines.

## McKee Storytelling Framework

The `Writer` agent and the `Director` agent utilize a specialized prompt engineering layer defined in `lib/mckee-skill.ts` to enforce narrative quality.

### Core Principles
*   **Expectation Gap**: The engine is instructed that the essence of a story is the gap between a character's expected result and the actual outcome [lib/mckee-skill.ts:62-63]().
*   **Character Paradox**: Every character must have an internal contradiction (e.g., "A general who fears losing control but must take risks") to avoid flat archetypes [lib/mckee-skill.ts:80-81, 128-129]().
*   **Five-Senses Writing**: Scenes are described not just visually, but through soundscapes, smells, and textures to provide richer context for the LLM and subsequent video generation [lib/mckee-skill.ts:109-113, 139-140]().

### Narrative Data Structures
The system uses `ScriptShot` and `MicroBeat` interfaces to represent the narrative flow.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `ScriptShot` | Represents a single cinematic shot with subtext and emotional temperature. | [types/agents.ts:118-164]() |
| `MicroBeat` | A 2-4 second sequence within a shot, defining specific action-verb chains. | [types/agents.ts:90-116]() |
| `BeatFunction` | Categorizes shots into roles: `hook`, `setup`, `conflict`, `reverse`, etc. | [types/agents.ts:87-88]() |

**Sources:** [lib/mckee-skill.ts:1-142](), [types/agents.ts:37-171]()

---

## Writer Agent Implementation

The Writer agent follows a two-pass generation logic (Planning → Execution) to ensure structural integrity before generating dialogue.

### Data Flow: Idea to Script
The following diagram illustrates how the `Writer` agent processes a story idea into a structured script.

**Diagram: Writer Agent Generation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Idea / Premise"] --> B["Director Plan"]
        B --> C["McKee Writer Prompt"]
    end

    subgraph "Code Entity Space"
        C --> D["runWriter (Two-Pass)"]
        D --> E["lib/writer-enhance.ts"]
        E --> F["Script Object"]
        F --> G["ScriptShot[]"]
        G --> H["MicroBeat[]"]
    end

    subgraph "Output Components"
        H --> I["Visual Prompt (English)"]
        H --> J["Dialogue (Target Language)"]
        H --> K["Camera Movement"]
    end
```
**Sources:** [services/agents/writer-agent.ts](), [lib/mckee-skill.ts:148-164](), [types/agents.ts:166-171]()

### Script Polishing & Drafting
For users with existing scripts, the `/api/polish-script` route provides an "Industry Grade" audit and rewrite capability.

*   **Basic Mode**: Provides polished text, summary, and notes [app/api/polish-script/route.ts:11-12]().
*   **Pro Mode**: Includes a full narrative audit covering Hook strength, Three-Act structure, and AIGC readiness [app/api/polish-script/route.ts:12-13]().

**Sources:** [app/api/polish-script/route.ts:1-29](), [lib/script-drafts.ts:39-52]()

---

## MicroBeat Sequences & Cinematic Locks

To solve the "static character" problem in AI video, the system breaks down shots into `MicroBeat` sequences. Instead of a single prompt like "A man walks," the system generates a sequence of timed actions.

### MicroBeat Structure
Each `MicroBeat` contains:
1.  **Timecode (`ts`)**: e.g., "0-2s" [types/agents.ts:92]().
2.  **Action**: A chain of specific verbs for the video engine [types/agents.ts:97-98]().
3.  **Camera**: Precise movement like "CU, low-angle, push-in" [types/agents.ts:99-100]().

### The "Seventh Law" Cinematic Lock
The system enforces specific cinematography rules through `validateWriterCinematography` and `buildWriterCinemaPromptBlock` [lib/mckee-skill.ts:13]().
*   **Dialogue Sanitization**: To prevent video engines from hallucinating text on screen, `sanitizeDialogueForPrompt` replaces actual dialogue with semantic hints like "character is speaking mid-sentence" [lib/text-control.ts:35-50]().
*   **Negative Prompting**: A universal set of negative prompts (`--no text --no words`) is appended to all visual prompts to ensure clean frames [lib/text-control.ts:53-74]().

**Sources:** [types/agents.ts:90-116](), [lib/text-control.ts:1-74](), [lib/mckee-skill.ts:7-18]()

---

## Language & Lip-Sync Governance

The narrative engine supports multi-language output while maintaining "Honest Downgrade" policies for technical limitations.

### Language Detection & Directives
The `detectLanguage` function distinguishes between `zh` and `en` based on character density [lib/language-detect.ts:34-42](). The `buildLanguageDirective` then locks the LLM into the target language for dialogue and descriptions while keeping `visualPrompt` in English for engine compatibility [lib/language-detect.ts:97-111]().

### Lip-Sync Logic
| Language | Lip-Sync Strategy | Logic |
| :--- | :--- | :--- |
| `zh` / `en` | Native Support | Direct phoneme mapping. |
| `ja` / `ko` / `ru` | **None** | Skipped to avoid uncanny valley effects ("Wrong mouth is worse than no mouth"). |
| `es` / `fr` / `de` | English Approximation | Fallback to English phonemes. |

**Diagram: Language Processing Flow**
```mermaid
graph LR
    A["User Input"] --> B["normalizeLanguage"]
    B --> C["detectLanguage"]
    C --> D["buildLanguageDirective"]
    D --> E["Writer Agent Output"]
    E --> F["lipsyncLangCode"]
    F --> G{Strategy}
    G -- "zh/en" --> H["Full Lip-Sync"]
    G -- "none" --> I["Skip Lip-Sync (Honest Downgrade)"]
    G -- "other" --> J["English Approximation"]
```
**Sources:** [lib/language-detect.ts:10-31, 76-78](), [tests/v12-179-180-lang-quality.test.ts:10-22]()

---

## Drama Tropes & Constraints

For short-form content, the engine injects `drama-tropes` and `dialogue-coverage` blocks into the prompt [lib/mckee-skill.ts:15-18]().

*   **Hook Strategy**: Forced selection of `mystery`, `flashforward`, `contrast`, or `action` to ensure immediate viewer engagement [lib/mckee-skill.ts:75]().
*   **Dialogue Coverage**: Mandatory "Shot/Reverse-Shot" (正反打) patterns for dialogue-heavy scenes to maintain visual rhythm [lib/mckee-skill.ts:17-18]().
*   **Subtitle Platform Presets**: The `getSubtitleStyle` function provides platform-specific ASS styles for `douyin`, `tiktok`, `youtube`, etc., ensuring CJK font compatibility across Linux and Darwin environments [lib/subtitle-burn.ts:68-98, 125-134]().

**Sources:** [lib/mckee-skill.ts:75-82](), [lib/subtitle-burn.ts:11-36](), [lib/text-control.ts:171-184]()

---

# Page: Pacing Audit & Narrative Analysis

# Pacing Audit & Narrative Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/timeline/route.ts](app/api/projects/[id]/timeline/route.ts)
- components/project/cinema-timeline.tsx
- components/project/continuity-console.tsx
- components/project/emotion-rhythm-chart.tsx
- components/project/pacing-chart.tsx
- components/project/shot-workshop-tab.tsx
- docs/algorithms.md
- lib/broll.ts
- lib/color-grade.ts
- lib/edit-rhythm.ts
- lib/hook-audit.ts
- lib/narration-timeline.ts
- lib/pacing-audit.ts
- lib/quality-report.ts
- lib/timeline-tracks.ts
- tests/beat-detect.test.ts
- tests/v12-111-fix-ledger.test.ts
- tests/v12-126-baked-text-regen.test.ts
- tests/v12-200-color-transition.test.ts
- tests/v12-205-visual-base.test.ts
- tests/v12-66-quality-report.test.ts
- tests/v12-95-broll.test.ts
- tests/v3-1-timeline-tracks.test.ts
- tests/v6-2-4-narration-timeline.test.ts

</details>



The Pacing Audit and Narrative Analysis system provides a quantitative framework for evaluating the storytelling quality of a project. By analyzing conflict density, emotional fluctuations, and structural "hooks," the system allows creators to identify narrative lulls or structural weaknesses before final rendering.

## System Overview

The analysis engine operates on a **Derivation + Override** model. It extracts narrative signals from the script (Writer agent output) and combines them with measured technical data (e.g., BGM beat alignment) to generate a comprehensive quality profile.

### Core Analytical Metrics
*   **Conflict Scores:** A per-shot evaluation of narrative tension [docs/algorithms.md:47-47]().
*   **Reversal Density:** Detection of significant shifts in emotional polarity or intensity [lib/edit-rhythm.ts:44-47]().
*   **Emotion Polarity:** Mapping shots to a temperature scale from -10 (Valleys) to +10 (Peaks) [lib/edit-rhythm.ts:16-17]().
*   **Hook Audit:** Quantitative scoring of the opening 3 seconds and the final cliffhanger [docs/algorithms.md:46-50]().

### Data Flow: Natural Language to Analytical Space

```mermaid
graph TD
    subgraph "Natural Language Space (Script)"
        A["ScriptShot.dialogue"]
        B["ScriptShot.action"]
        C["ScriptShot.emotion"]
    end

    subgraph "Analytical Engine (Code Entities)"
        D["lib/pacing-audit.ts"]
        E["lib/hook-audit.ts"]
        F["lib/edit-rhythm.ts"]
    end

    subgraph "Visual Analysis (UI Components)"
        G["PacingChart.tsx"]
        H["EmotionRhythmChart.tsx"]
        I["QualityReport.ts"]
    end

    A --> D
    B --> D
    C --> F
    D --> E
    E --> G
    F --> H
    D --> I
```
**Sources:** [lib/edit-rhythm.ts:14-24](), [docs/algorithms.md:42-53](), [lib/quality-report.ts:10-24]()

---

## Pacing & Emotion Analysis

The system uses deterministic heuristics to map script content to a "Drama Mode" threshold, which subsequently influences the `VideoComposer`'s editing decisions.

### Key Functions
*   **`detectKeyShots`**: Identifies structural anchors (Opening, Cliffhanger, Reversals, Peaks). A reversal is triggered if the `emotionTemperature` delta between adjacent shots is $\ge 6$ [lib/edit-rhythm.ts:36-52]().
*   **`applyEmotionPacing`**: Adjusts shot durations based on tension. High-tension shots (score $\ge 6$) are compressed (up to 0.6x) to increase perceived speed, while emotional peaks are allowed to "breathe" at full duration [lib/edit-rhythm.ts:144-176]().

### Drama Mode Thresholds
| Metric | Threshold | Logic |
| :--- | :--- | :--- |
| **High Tension** | $\ge 6$ | Triggers "Fast Cut" compression [lib/edit-rhythm.ts:165-165](). |
| **Emotional Peak** | $\ge 7$ | Triggers "Breathe" (1.0x duration) [lib/edit-rhythm.ts:164-164](). |
| **Flat Pacing** | Temp $\le 2$ & Tension $\le 3$ | Triggers "Light Compression" (0.82x) to avoid boredom [lib/edit-rhythm.ts:166-166](). |

**Sources:** [lib/edit-rhythm.ts:1-177](), [docs/algorithms.md:17-21]()

---

## Hook Audit System

The Hook Audit quantifies the "stickiness" of short-form content by focusing on the start and end of the narrative.

### Opening Hook (First 3 Seconds)
Scored 0-10 based on:
1.  **Conflict Base**: Derived from `scoreShotConflict` ($\times 0.4$).
2.  **Keyword Match**: Crisis, spectacle, or identity reversal words ($\times 2$, max 4).
3.  **Punctuation/Audio**: Presence of questions/exclamations (+1) and dialogue (+1).

### Cliffhanger (Final Shot)
Scored 0-10 based on:
1.  **Suspense Components**: "Unsolved" or "Threat" dictionary matches ($\times 2$, max 4).
2.  **Narrative Structure**: Ending with a question (+2) or high conflict score (+2).

### BGM Beat Alignment
Calculated by `lib/beat-detect.ts`. It measures the "Snap Rate"—the percentage of shot transitions that fall within $\pm 150ms$ of a detected audio onset [docs/algorithms.md:51-53]().

**Sources:** [docs/algorithms.md:42-58](), [tests/beat-detect.test.ts:51-59]()

---

## Cinema Timeline Analytical Tools

The `CinemaTimeline` component serves as the NLE (Non-Linear Editor) interface, integrating real-time analysis charts.

### Implementation Logic
*   **`PacingChart`**: Visualizes the tension curve and identifies "Lull Zones" where conflict scores drop below the threshold for extended periods.
*   **`EmotionRhythmChart`**: Displays the emotional temperature oscillation.
*   **`computeTracks`**: The backend logic that derives BGM segments (by Act) and Subtitle segments (by Dialogue) for the timeline view [lib/timeline-tracks.ts:205-215]().

### Code-to-UI Mapping

```mermaid
classDiagram
    class CinemaTimeline {
        +projectId: string
        +data: TimelineData
        +pendingEdits: Map
        +history: TimelineHistory
        +renderCharts()
    }
    class TimelineData {
        +shots: TimelineShot[]
        +tracks: TrackSegments
        +totalDuration: number
    }
    class PacingAuditReport {
        +healthScore: number
        +hooks: HookScores
        +conflictCurve: number[]
    }
    
    CinemaTimeline --> TimelineData : consumes
    CinemaTimeline --> PacingAuditReport : visualizes
    TimelineData ..> computeTracks : generated by
```
**Sources:** [components/project/cinema-timeline.tsx:31-61](), [lib/timeline-tracks.ts:20-44](), [lib/quality-report.ts:16-24]()

---

## Quality Ledger & Health Score

The `QualityReport` consolidates all narrative and technical interventions into a single "Health Score" (0-100) [lib/quality-report.ts:21-21]().

*   **Penalties**:
    *   Missing Video: -15 [lib/quality-report.ts:30-30]().
    *   Ken Burns Fallback: -12 [lib/quality-report.ts:28-28]().
    *   B-roll Fallback: -8 [lib/quality-report.ts:32-32]().
    *   AI Consistency Retry: -5 [lib/quality-report.ts:27-27]().

*   **Tone Mapping**:
    *   $\ge 90$: Good (Green)
    *   $70-89$: Warning (Amber)
    *   $< 70$: Bad (Red) [lib/quality-report.ts:85-89]().

**Sources:** [lib/quality-report.ts:1-90](), [lib/broll.ts:153-160]()

---

# Page: Visual Consistency & Character System

# Visual Consistency & Character System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- docs/stage21-asset-consistency-plan.md
- lib/cameo-vision.ts
- lib/character-dna.ts
- lib/consistency-policy.ts
- services/cameo-retry.ts
- services/lipsync.service.ts
- tests/cameo-retry-multi.test.ts
- tests/cameo-retry.test.ts
- tests/cameo-storyboard-widgets.test.tsx
- tests/locked-characters-routing.test.ts
- tests/v12-2-1-asset-memory.test.ts
- tests/v12-2-8-cameo-retry-upgrade.test.ts
- tests/v2-21-character-dna.test.ts
- tests/v2-21-lipsync.test.ts
- tests/v2-21-pacing-audit.test.ts

</details>



The **Visual Consistency & Character System** is a multi-layered architectural framework designed to solve the "identity drift" problem inherent in AI video generation. It ensures that characters and styles remain stable across hundreds of shots, multiple episodes, and different projects by combining high-dimensional **Character DNA**, a deterministic **Consistency Policy**, and an automated **Vision-based Quality Loop**.

## System Overview

The system bridges the gap between abstract script descriptions and concrete visual assets using four core pillars:

1.  **Character DNA**: High-dimensional structural descriptions extracted via Vision LLMs.
2.  **Consistency Policy**: A prioritized routing engine that selects the best reference images (`cref`/`sref`) for every shot.
3.  **Cameo IP System**: A persistence layer for "locking" character faces and managing global asset memory.
4.  **Style Bible**: A visual anchor system that enforces genre-specific aesthetics.

### Architecture Diagram: Natural Language to Code Entity Space

This diagram illustrates how a character name in a script is resolved into specific code entities and database records to ensure visual stability.

Character Resolution Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        Script["'Lin Xiaoman' in Script Beat"]
    end

    subgraph "Code Entity Space (lib/consistency-policy.ts)"
        Match["matchLockedCharactersInShot()"]
        Pick["pickConsistencyRefs()"]
        Policy["ConsistencyPolicy Engine"]
    end

    subgraph "Persistence Space (lib/db.ts)"
        DNA_DB[("project_assets (type='character-dna')")]
        Cameo_DB[("global_assets (type='character')")]
        Lock_DB[("project_locked_characters")]
    end

    Script --> Match
    Match -- "Normalized Name" --> Lock_DB
    Lock_DB -- "imageUrl + cw" --> Pick
    DNA_DB -- "promptBlock" --> Pick
    Pick -- "ConsistencyPick Object" --> Generator["Image/Video Provider"]

    style Script stroke-dasharray: 5 5
```
Sources: [lib/consistency-policy.ts:99-143](), [lib/character-dna.ts:191-205](), [docs/stage21-asset-consistency-plan.md:52-57]()

---

## 5.1 Character DNA & Consistency Policy
The **Character DNA** system extracts 8 structural dimensions (eye shape, jawline, hair style, etc.) from a character's reference image using `extractCharacterDna`. These features are injected into every prompt via `injectDnaIntoPrompt` to provide a "natural language anchor" alongside visual references.

The **Consistency Policy** acts as the central router. It uses `pickConsistencyRefs` to determine the optimal `--cref` (character reference) and `--sref` (style reference) based on a strict priority order:
*   **cref**: Matched Locked Character > User-Uploaded Face > Character Sheet > First Appearance.
*   **cw (Character Weight)**: Locked faces are pushed to `125` (max constraint), while supporting characters use `80`.

For details, see [Character DNA & Consistency Policy](#5.1).

Sources: [lib/character-dna.ts:7-16](), [lib/character-dna.ts:84-99](), [lib/consistency-policy.ts:148-183](), [lib/consistency-policy.ts:200-210]()

---

## 5.2 Cameo IP & Character Marketplace
The **Cameo IP** system allows users to "lock" specific faces for recurring characters. This data is stored in the `global_assets` repository, which supports vector embedding search via `findSimilarGlobalAssets`. 

The system implements an automated **Cameo Vision Retry** loop:
1.  **Scoring**: `scoreShotConsistency` evaluates a generated frame against the reference.
2.  **Retry**: If the score is `< 75`, `evaluateAndRetry` triggers a regeneration with boosted `cw` and additional `sref` anchors.
3.  **Drift Detection**: `detectDriftOutliers` uses image embeddings to identify frames where the character's identity has drifted too far from the project average.

For details, see [Cameo IP & Character Marketplace](#5.2).

### Logic Flow: Cameo Quality Loop
```mermaid
graph LR
    subgraph "lib/cameo-vision.ts"
        Score["scoreShotConsistency()"]
    end

    subgraph "services/cameo-retry.ts"
        Retry["evaluateAndRetry()"]
        Boost["Boost CW + Add srefs"]
    end

    subgraph "lib/drift-detect.ts"
        Drift["detectDriftOutliers()"]
    end

    Gen["Generated Shot"] --> Score
    Score -- "Score < 75" --> Retry
    Retry --> Boost --> Gen
    Gen --> Drift
    Drift -- "Identity Drift" --> Mark["Mark for Human Review"]
```
Sources: [services/cameo-retry.ts:4-11](), [services/cameo-retry.ts:117-180](), [lib/cameo-vision.ts:229-245](), [docs/stage21-asset-consistency-plan.md:70-74]()

---

## 5.3 Style Bible & Image Routing
The **Style Bible** serves as the visual "source of truth" for a project's aesthetic. It consists of high-quality anchor frames generated at the start of the pipeline.

The **Image Router** dynamically selects the generation engine based on the complexity of the consistency requirements:
*   **0-2 References**: Routed to Midjourney for high-fidelity single-subject locking.
*   **≥3 References**: Routed to **MiniMax-Multi** or specialized LoRA chains to handle complex multi-character interactions within a single frame.

For details, see [Style Bible & Image Routing](#5.3).

Sources: [docs/stage21-asset-consistency-plan.md:14-15](), [CHANGELOG.md:14-20](), [CHANGELOG.md:58-60]()

---

## Character Consistency Data Schema

| Entity | Code Reference | Key Fields | Purpose |
| :--- | :--- | :--- | :--- |
| **CharacterDna** | `CharacterDna` | `signature`, `promptBlock` | Natural language visual anchors |
| **LockedCharacter** | `LockedCharacter` | `name`, `imageUrl`, `cw` | User-defined identity locking |
| **ConsistencyPick** | `ConsistencyPick` | `cref`, `sref`, `cw` | Final parameters for AI providers |
| **ShotResult** | `ShotConsistencyResult`| `score`, `dimensions` | Quality gate metrics |

Sources: [lib/character-dna.ts:21-39](), [lib/consistency-policy.ts:29-46](), [lib/consistency-policy.ts:76-97](), [lib/cameo-vision.ts:238-250]()

---

# Page: Character DNA & Consistency Policy

# Character DNA & Consistency Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- app/dashboard/projects/page.tsx
- components/cameo/CameoStoryboardWidgets.tsx
- components/cinema/dataviz.tsx
- components/create/character-lock-section.tsx
- components/polish/PolishHistoryPanel.tsx
- docs/stage21-asset-consistency-plan.md
- lib/cameo-vision.ts
- lib/character-dna.ts
- lib/consistency-policy.ts
- services/cameo-retry.ts
- services/lipsync.service.ts
- tests/cameo-retry-multi.test.ts
- tests/cameo-retry.test.ts
- tests/cameo-storyboard-widgets.test.tsx
- tests/cinema-dataviz.test.tsx
- tests/locked-characters-routing.test.ts
- tests/v12-147-character-library.test.ts
- tests/v12-2-1-asset-memory.test.ts
- tests/v12-2-8-cameo-retry-upgrade.test.ts
- tests/v2-21-character-dna.test.ts
- tests/v2-21-lipsync.test.ts
- tests/v2-21-pacing-audit.test.ts

</details>



The Character DNA and Consistency Policy system ensures that AI-generated characters maintain stable visual identities across multiple shots, episodes, and projects. It transitions from simple prompt-based descriptions to a high-dimensional feature extraction and verification loop.

## 1. Character DNA Extraction (`extractCharacterDna`)

Character DNA is an 8-dimensional visual signature extracted from a reference image using a Vision LLM. This signature serves as the "source of truth" for the character's physical appearance.

### The 8 Dimensions of DNA
The system evaluates the following dimensions to build a `CharacterSignature`:
1.  **Eye Shape**: e.g., "almond, slightly upturned" [tests/v2-21-character-dna.test.ts:39]()
2.  **Jaw Shape**: e.g., "soft oval" [tests/v2-21-character-dna.test.ts:40]()
3.  **Hair Style**: e.g., "long ponytail" [tests/v2-21-character-dna.test.ts:41]()
4.  **Hair Color**: e.g., "black with auburn" [tests/v2-21-character-dna.test.ts:42]()
5.  **Skin Tone**: e.g., "fair, cool" [tests/v2-21-character-dna.test.ts:43]()
6.  **Signature Outfit**: e.g., "silver jade pendant" [tests/v2-21-character-dna.test.ts:44]()
7.  **Nose Shape** [tests/v2-21-character-dna.test.ts:73]()
8.  **Mouth Shape** [tests/v2-21-character-dna.test.ts:74]()

### Implementation Details
*   **Function**: `extractCharacterDna(name, imageUrl)` [lib/character-dna.ts]()
*   **Prompt Construction**: `buildPromptBlock` joins non-empty fields into a concise string (capped at 250 characters) to avoid prompt bloat [tests/v2-21-character-dna.test.ts:46-50]().
*   **Persistence**: Extracted DNA is upserted into `project_assets` (type='character-dna') to prevent redundant Vision API calls during reruns [docs/stage21-asset-consistency-plan.md:53]().

**Sources:** [lib/character-dna.ts](), [tests/v2-21-character-dna.test.ts:36-80](), [docs/stage21-asset-consistency-plan.md:53]()

---

## 2. DNA Injection & Prompt Routing

During the generation phase, the `HybridOrchestrator` injects DNA blocks into the image generation prompts based on the characters present in the shot.

### Name Normalization and Matching
To prevent "silent injection failure" (e.g., where a shot mentions "Xiao Man" but the DNA is stored as "Lin Xiao Man"), the system uses `normalizeCharacterName` and `matchDnaForName`.
*   **Normalization**: Strips casing, punctuation, and CJK brackets [tests/v2-21-character-dna.test.ts:141-145]().
*   **Fuzzy Matching**: Uses exact normalized match → substring match (if length ≥ 2) [tests/v2-21-character-dna.test.ts:151-156]().

### Consistency Reference Priority (`pickConsistencyRefs`)
The `pickConsistencyRefs` function determines which image references and weights (`cw`) to use for a shot. The priority order is:
1.  **Matched Locked Character**: Direct match from `LockedCharacter` settings.
2.  **User Locked Reference**: Manual overrides.
3.  **Character Sheet**: Base design assets.
4.  **First Character Reference**: Global project default.

**Sources:** [lib/consistency-policy.ts](), [tests/v2-21-character-dna.test.ts:135-170](), [docs/stage21-asset-consistency-plan.md:48-50]()

---

## 3. Cameo Lock & Multi-Character Logic

The `Cameo Lock` system allows users to upload 1-3 reference faces at project creation.

### Role-Based Weights (`cw`)
Different roles receive different Midjourney `--cw` (Character Weight) values to balance consistency vs. flexibility:
| Role | CW Value | Logic |
| :--- | :--- | :--- |
| **Lead** | 125 | Maximum consistency for main characters [components/create/character-lock-section.tsx:55]() |
| **Antagonist** | 125 | High consistency for key rivals [components/create/character-lock-section.tsx:56]() |
| **Supporting** | 100 | Moderate consistency [components/create/character-lock-section.tsx:57]() |
| **Cameo** | 80 | Lower weight to allow for movement/expression [components/create/character-lock-section.tsx:58]() |

### Data Flow: Character Lock to Pipeline
```mermaid
graph TD
    UI["CharacterLockSection (React)"] -- "LockedCharacter[]" --> DB["projects.locked_characters (JSON)"]
    DB -- "fetch" --> Orchestrator["HybridOrchestrator"]
    Orchestrator -- "matchLockedCharactersInShot" --> ConsistencyPolicy["pickConsistencyRefs()"]
    ConsistencyPolicy -- "matched cw + imageUrl" --> PromptGen["Prompt + --cref"]
    PromptGen --> ImageProvider["MJ / Minimax Provider"]
```
**Sources:** [components/create/character-lock-section.tsx:25-59](), [CHANGELOG.md:14-20]()

---

## 4. Cameo Vision Retry & Identity Drift

To ensure quality, generated shots are audited by a Vision LLM (`scoreShotConsistencyBest`).

### The Retry Loop (`evaluateAndRetry`)
If a generated image scores below the **75 threshold**, the system triggers an automatic retry [services/cameo-retry.ts:31]().
*   **Boost Strategy**: Increases `cw` by +25 (up to 125) and injects additional `sref` (Style References) from previously successful shots of the same character [services/cameo-retry.ts:33-37]().
*   **Keep-Best Policy**: If a retry produces a lower score than the original, the system rolls back to the original image [services/cameo-retry.ts:115]().
*   **Multi-Character Gating**: In shots with multiple locked characters, the score is the **minimum** of all characters. A single "broken" face triggers a full shot retry [services/cameo-retry.ts:157-160]().

### Drift Detection (`detectDriftOutliers`)
Identity drift is detected by calculating the average cosine distance between character embeddings across all storyboard frames.
*   **Outlier Detection**: Uses `mean + z * std` logic to flag frames that deviate significantly from the character's established visual baseline [docs/stage21-asset-consistency-plan.md:71]().
*   **Human Review**: Shots that fail multiple retries are flagged with `needsHumanReview=true` for manual intervention in the Director Console [services/cameo-retry.ts:106]().

### Visual QA Logic Space
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserRef["'User Face Upload'"]
        GenShot["'Generated AI Shot'"]
        Feedback["'Suggestions: Close your mouth'"]
    end

    subgraph "Code Entity Space"
        UserRef --> scoreCameoImage["lib/cameo-vision.ts: scoreCameoImage()"]
        GenShot --> evaluateAndRetry["services/cameo-retry.ts: evaluateAndRetry()"]
        evaluateAndRetry --> scoreShotConsistency["lib/cameo-vision.ts: scoreShotConsistencyBest()"]
        scoreShotConsistency --> Outcome["CameoRetryOutcome (interface)"]
        Outcome --> UI_Badge["components/cameo/CameoStoryboardWidgets.tsx: CameoBadge"]
    end
```

**Sources:** [services/cameo-retry.ts:110-180](), [lib/cameo-vision.ts:238-245](), [docs/stage21-asset-consistency-plan.md:70-76](), [tests/v12-2-8-cameo-retry-upgrade.test.ts:19-28]()

---

# Page: Cameo IP & Character Marketplace

# Cameo IP & Character Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/cameo-ip/[tokenId]/route.ts](app/api/cameo-ip/[tokenId]/route.ts)
- app/api/cameo-ip/grants/route.ts
- app/api/cameo-ip/route.ts
- [app/api/characters/bible/[name]/route.ts](app/api/characters/bible/[name]/route.ts)
- [app/api/global-assets/[id]/route.ts](app/api/global-assets/[id]/route.ts)
- [app/api/global-assets/[id]/use/route.ts](app/api/global-assets/[id]/use/route.ts)
- app/api/global-assets/route.ts
- app/api/global-assets/similar/route.ts
- [app/api/projects/[id]/cameo/route.ts](app/api/projects/[id]/cameo/route.ts)
- [app/api/projects/[id]/drift-check/route.ts](app/api/projects/[id]/drift-check/route.ts)
- app/cameo-market/page.tsx
- e2e/asset-reuse.spec.ts
- e2e/drift-check.spec.ts
- lib/asset-embedding.ts
- lib/cameo-ip.ts
- lib/drift-detect.ts
- lib/first-frame.ts
- lib/repos/global-asset-repo.ts
- lib/serve-file-sign.ts
- tests/v12-2-2-asset-embedding.test.ts
- tests/v12-2-3-asset-reuse.test.ts
- tests/v12-2-4-drift-detect.test.ts
- tests/v4-0-cameo-ip.test.ts
- tests/v9-0-3b-global-asset-repo.test.ts
- tests/v9-0-3d-cameo-ip-repo.test.ts

</details>



The **Cameo IP** system is a tokenization framework designed to ensure visual consistency and identity permanence for characters across different projects. It allows creators to "lock" a character's visual identity (Character DNA) and trade or share these identities through a marketplace, forming the basis of a creator economy.

## 1. System Overview

The Cameo system operates on three levels:
1.  **Project Level (Cameo Lock):** A single reference image locked to a project to prevent "face jumping" during AI generation.
2.  **User Level (Global Assets):** A repository for saving and reusing characters, scenes, and styles across the user's own projects.
3.  **Platform Level (Cameo Market):** A marketplace for tokenizing character IPs, managing licenses (View, Remix, Commercial), and tracking usage royalties.

### Data Flow: Character Reuse
```mermaid
graph TD
    subgraph "Project Creation"
        A["Writer Agent"] -->|"Identifies Character"| B["Character Library Search"]
        B -->|"Name Match / Vector Search"| C["Global Asset Repository"]
    end

    subgraph "Cameo Marketplace"
        D["Creator"] -->|"Issues IP Token"| E["Cameo Market"]
        E -->|"License: Remix/Commercial"| F["User Import"]
        F -->|"Import to Library"| C
    end

    subgraph "Generation Pipeline"
        C -->|"Inject DNA & Reference"| G["Orchestrator"]
        G -->|"primary_character_ref"| H["Image/Video Engine"]
    end
```
**Sources:** [app/api/cameo-ip/route.ts:27-53](), [app/cameo-market/page.tsx:47-69](), [app/api/projects/[id]/cameo/route.ts:10-24]()

---

## 2. Cameo IP Tokenization & Marketplace

The system tokenizes characters into **IP Tokens** (`ipt_...`). These tokens define the legal and technical parameters for reusing a character.

### IP Token Structure
| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `tokenId` | Unique identifier prefixed with `ipt_`. | [tests/v4-0-cameo-ip.test.ts:79-79]() |
| `license` | `view` (Request only), `remix` (Open reuse), `commercial` (Paid reuse). | [app/cameo-market/page.tsx:23-27]() |
| `visibility` | `public`, `unlisted`, or `private`. | [tests/v4-0-cameo-ip.test.ts:37-37]() |
| `royaltyCny` | Cost per use in CNY. | [app/cameo-market/page.tsx:18-18]() |
| `useCount` | Total times the character has been imported/used. | [lib/repos/cameo-ip-repo.ts:161-174]() |

### Access Control Logic
Access levels are determined by `checkAccess` in `lib/repos/cameo-ip-repo.ts` [app/api/cameo-ip/[tokenId]/route.ts:20-20]().
*   **Owner:** Full control (Edit/Delete).
*   **Open:** Available for remix/commercial use without explicit approval.
*   **Granted:** Access given after a `request-grant` flow is approved by the owner.
*   **Pending:** Request submitted, awaiting owner decision via `decideGrant`.
*   **Denied:** No access or revoked grant.

**Sources:** [tests/v4-0-cameo-ip.test.ts:36-60](), [app/api/cameo-ip/grants/route.ts:21-36]()

---

## 3. Global Asset Repository & Search

The `global_assets` table acts as a persistent memory for AI assets. It supports characters, scenes, styles, props, and templates [app/api/global-assets/route.ts:25-25]().

### Vector Embedding Search
To enable "cross-project identity consistency," the system uses semantic vector search rather than just keyword matching.
*   **Embedding Source:** Generated from `visualAnchors` + `DNA promptBlock` + `name` + `description` [lib/asset-embedding.ts:51-65]().
*   **Similarity Logic:** Uses Cosine Similarity [lib/asset-embedding.ts:23-29]() to find the `topK` matches.
*   **Honest Downgrade:** If no embedding key is provided, the system falls back to a deterministic text match score (Exact > Substring > Token Coverage) [lib/asset-embedding.ts:73-89]().

### Character Bible Persistence
The `CharacterBible` is the technical manifestation of a Cameo. It includes:
*   **CW (Character Weight):** Controls how strongly the AI adheres to the reference face.
*   **DNA Traits:** 8-dimensional metadata describing the character.
*   **Sample Faces:** A collection of verified reference images.

**Sources:** [lib/repos/global-asset-repo.ts:178-185](), [lib/asset-embedding.ts:7-13]()

---

## 4. Cameo Lock Implementation

The "Cameo Lock" is the mechanism that binds a specific reference image to a project's primary character to prevent identity drift.

### Technical Implementation: `POST /api/projects/:id/cameo`
1.  **Persistence:** Images are uploaded and passed to `persistAsset` to ensure a stable, content-addressed URL [app/api/projects/[id]/cameo/route.ts:68-76]().
2.  **Project Binding:** The URL is stored in `projects.primary_character_ref` [app/api/projects/[id]/cameo/route.ts:82-83]().
3.  **Engine Injection:** During generation, the `HybridOrchestrator` injects this URL into the `subject_reference` array of the image/video engine prompt [app/api/projects/[id]/cameo/route.ts:13-18]().

### Engine Image Pipeline (`toEngineImage`)
AI engines (MiniMax, Kling) often fail if provided with expired CDN links or internal `serve-file` paths. The `lib/first-frame.ts` module handles this:
*   **Internal Paths:** Converts `/api/serve-file?path=...` to a Base64 Data URI if the file is under 18MB [lib/first-frame.ts:40-54]().
*   **Security:** `resolveVerifiedServeFilePath` validates the HMAC signature (`sig`) of internal paths to prevent IDOR attacks [lib/serve-file-sign.ts:58-73]().

**Sources:** [app/api/projects/[id]/cameo/route.ts:10-24](), [lib/first-frame.ts:1-9](), [lib/serve-file-sign.ts:1-16]()

---

## 5. Architectural Diagram: Cameo & Asset Security

This diagram illustrates how the Cameo system bridges user requests to the underlying database and asset storage entities.

```mermaid
sequenceDiagram
    participant User as "Frontend (CameoMarketPage)"
    participant API as "API (app/api/cameo-ip)"
    participant Repo as "Cameo IP Repo (lib/repos/cameo-ip-repo)"
    participant DB as "Database (global_assets / ip_tokens)"
    participant Storage as "Asset Storage (lib/asset-storage)"

    User->>API: POST /api/cameo-ip (issue token)
    API->>Repo: issueIpToken(input)
    Repo->>DB: INSERT INTO ip_tokens
    DB-->>User: Token ID (ipt_...)

    User->>API: POST /api/projects/:id/cameo (lock face)
    API->>Storage: persistAsset(imageUrl)
    Storage-->>API: persistedUrl
    API->>DB: UPDATE projects SET primary_character_ref = persistedUrl
    DB-->>User: 200 OK
```
**Sources:** [app/api/cameo-ip/route.ts:27-53](), [app/api/projects/[id]/cameo/route.ts:25-99](), [lib/repos/cameo-ip-repo.ts:68-85]()

---

## 6. Security and Anti-Drift

### Drift Detection
The system monitors identity drift by comparing generated frames against the Cameo reference.
*   **VLM Scoring:** Visual Language Models score generated frames.
*   **Embedding Comparison:** If `IMAGE_EMBED_MODEL` is configured, the system calculates the distance between the reference face embedding and the generated shot embedding [lib/asset-embedding.ts:121-140]().

### SSRF & IDOR Protection
*   **URL Validation:** The Cameo endpoint only allows `https`, `data:`, or signed `serve-file` protocols [app/api/projects/[id]/cameo/route.ts:60-64]().
*   **HMAC Signing:** Local file access via `?path=` requires a valid signature generated with `SERVE_FILE_SECRET` [lib/serve-file-sign.ts:80-87]().

**Sources:** [lib/asset-embedding.ts:106-120](), [lib/serve-file-sign.ts:48-57](), [app/api/projects/[id]/cameo/route.ts:60-64]()

---

# Page: Style Bible & Image Routing

# Style Bible & Image Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/assets/confirm/route.ts
- app/api/health/model-scan/route.ts
- [app/api/projects/[id]/assets/route.ts](app/api/projects/[id]/assets/route.ts)
- [app/api/projects/[id]/cameo-retry-storyboard/route.ts](app/api/projects/[id]/cameo-retry-storyboard/route.ts)
- [app/api/projects/[id]/extract-character-dna/route.ts](app/api/projects/[id]/extract-character-dna/route.ts)
- [app/api/projects/[id]/narration/route.ts](app/api/projects/[id]/narration/route.ts)
- [app/api/projects/[id]/regenerate-shot-4k/route.ts](app/api/projects/[id]/regenerate-shot-4k/route.ts)
- [app/api/projects/[id]/regenerate-storyboard/route.ts](app/api/projects/[id]/regenerate-storyboard/route.ts)
- docs/stage25-storyboard-multiref-plan.md
- instrumentation.ts
- lib/drama-tropes.ts
- lib/elements-registry.ts
- lib/image-router.ts
- lib/model-overrides.ts
- lib/model-scan.ts
- lib/style-bible.ts
- lib/style-presets.ts
- public/hero-cover.jpg
- public/hero-loop.mp4
- public/styles/american-comic.jpg
- public/styles/haitang-ethereal.jpg
- public/styles/mihoyo-game.jpg
- public/styles/wushan-ink.jpg
- tests/elements-registry.test.ts
- tests/model-scan.test.ts
- tests/style-picker.test.tsx
- tests/v12-109-seedream-tier.test.ts
- tests/v12-133-falflux-refs.test.ts
- tests/v2-20-drama-tropes.test.ts
- tests/v2-20-image-router.test.ts
- tests/v2-20-style-bible.test.ts
- tests/xverse-orchestrator.test.ts

</details>



The visual consistency of Wind Comic projects is maintained through a combination of the **Style Bible** (a persistent visual anchor), a **64-preset Style Library**, and an intelligent **Image Router** that selects generation engines based on the complexity of references. This system ensures that characters and environments remain stable across hundreds of generated frames.

## 1. Style Presets & LoRA Library

The system provides a library of 64 handcrafted style presets, categorized into `realistic`, `anime`, `artistic`, `retro`, and `experimental` [lib/style-presets.ts:4-15](). Each preset contains a `promptFragment` injected into the final generation prompt and a `negativePrompt` to steer the model away from undesired aesthetics [lib/style-presets.ts:9-10]().

### Preset Structure
| Property | Description |
| :--- | :--- |
| `id` | Unique identifier (e.g., `cinematic`, `ghibli`) [lib/style-presets.ts:18,145](). |
| `promptFragment` | Keywords like `film grain`, `volumetric god rays` [lib/style-presets.ts:23,160](). |
| `recommendedEngine` | Hints for the orchestrator (e.g., `kling3`, `seedance2`) [lib/style-presets.ts:25,141](). |
| `popularity` | Weight used for the "Popular" tab in the `StylePicker` UI [lib/style-presets.ts:26,142](). |

Sources: [lib/style-presets.ts:1-172](), [tests/style-picker.test.tsx:10-36]()

---

## 2. The Style Bible

The **Style Bible** is a specific asset (`type: 'styleBible'`) stored in the `project_assets` table [app/api/projects/[id]/regenerate-storyboard/route.ts:55-60](). It serves as the primary visual anchor for an entire project.

### Implementation Details
- **Storage**: The URL of the Style Bible image is stored in the `media_urls` JSON array of the asset row [app/api/projects/[id]/regenerate-storyboard/route.ts:62-67]().
- **Injection**: When generating images, the `HybridOrchestrator` consumes this URL as the primary `sref` (Style Reference) [app/api/projects/[id]/regenerate-storyboard/route.ts:142-146]().
- **Priority**: User-uploaded reference images take priority over the Style Bible in the `sref` channel [app/api/projects/[id]/regenerate-storyboard/route.ts:158-162]().

Sources: [app/api/projects/[id]/regenerate-storyboard/route.ts:45-78](), [app/api/projects/[id]/regenerate-storyboard/route.ts:139-162]()

---

## 3. Intelligent Image Routing

Wind Comic uses a tiered routing strategy to handle different numbers of image references. This solves the limitation where Midjourney (MJ) effectively only utilizes two references (`--cref` and `--sref`) [lib/image-router.ts:4-7]().

### Routing Matrix
| Refs | Primary Engine | Fallbacks | Reason |
| :--- | :--- | :--- | :--- |
| **0** | `mj` | `minimax-single`, `kontext` | MJ provides best quality for zero-ref prompts [lib/image-router.ts:95-100](). |
| **1-2** | `mj` | `minimax-single`, `kontext` | Native fit for MJ's `cref`/`sref` system [lib/image-router.ts:104-109](). |
| **≥3** | `minimax-multi` | `mj`, `kontext` | Minimax `subject_reference[]` handles multi-image consistency [lib/image-router.ts:122-130](). |

### Image Routing Logic
Title: Image Routing Decision Flow
```mermaid
graph TD
    subgraph "lib/image-router.ts"
        A["collectValidRefs()"] --> B["decideImageRoute()"]
        B --> C{Ref Count?}
        C -- "0-2" --> D["Primary: mj"]
        C -- ">=3" --> E["Primary: minimax-multi"]
        D --> F["preferFalFluxForRefs()"]
        E --> F
        F --> G["appendSeedreamTier()"]
    end

    subgraph "Services & Providers"
        G --> H["HybridOrchestrator.generateImage()"]
        H --> I["mj (MidjourneyService)"]
        H --> J["minimax-multi (MinimaxService)"]
        H --> K["falflux (FalFluxService)"]
    end
```
Sources: [lib/image-router.ts:1-167](), [tests/v12-133-falflux-refs.test.ts:9-40]()

---

## 4. Element Registry & Multi-Ref Plan

The system implements an "Element Registry" (`@人物{}`, `@场景{}`, `@道具{}`) to manage cross-engine multi-reference consistency [lib/elements-registry.ts:5-11]().

### Element Mapping
The `mountForShot` function resolves strings from the storyboard into concrete registry entities [lib/elements-registry.ts:133-150](). These are then adapted for specific engines:
- **Seedance 2.0**: Maps to `image_urls[]` with `@ImageN` prompt mentions [lib/elements-registry.ts:163-175]().
- **Kling 3.0**: Maps to `elements[]` containing `frontal_image_url` and `reference_image_urls[]` [lib/elements-registry.ts:180-188]().
- **Veo 3.1**: Maps to `reference_images[]` (max 3) [lib/elements-registry.ts:10]().

### Code Entity Association
Title: Registry to Engine Payload Mapping
```mermaid
classDiagram
    class ElementsRegistry {
        +Record~string, RegistryElement~ reg
        +buildElementsRegistry(assets)
    }
    class ShotMount {
        +RegistryElement[] characters
        +RegistryElement scene
        +RegistryElement[] props
    }
    class EngineAdapters {
        +toSeedanceSlots(mount)
        +toKlingElements(mount)
        +toVeoReferenceImages(mount)
    }
    
    ElementsRegistry --> ShotMount : "mountForShot()"
    ShotMount --> EngineAdapters : "Adaptation"
    EngineAdapters --> HybridOrchestrator : "Final Payload"
```
Sources: [lib/elements-registry.ts:87-111](), [lib/elements-registry.ts:133-188](), [tests/elements-registry.test.ts:63-93]()

---

## 5. Storyboard Sketch & Regeneration

The `regenerate-storyboard` endpoint handles single-shot updates with support for "Sketch Locking" [app/api/projects/[id]/regenerate-storyboard/route.ts:4-12]().

- **Sketch Lock**: If `sketchLock` is enabled, the system uses a `storyboard-sketch` asset to lock the composition of the frame [app/api/projects/[id]/regenerate-storyboard/route.ts:39-42]().
- **4K Regeneration**: High-tier users can trigger a 4K re-render via `Kling Master`, which performs a Lanczos upsample from 1080p to 2160p [app/api/projects/[id]/regenerate-shot-4k/route.ts:2-5]().
- **Prompt Optimization**: User-provided prompts are passed through `optimizeMidjourneyPrompt` to append standard negative parameters like `--no text` [app/api/projects/[id]/regenerate-storyboard/route.ts:155-156]().

Sources: [app/api/projects/[id]/regenerate-storyboard/route.ts:109-174](), [app/api/projects/[id]/regenerate-shot-4k/route.ts:116-131]()

---

# Page: Video Composition & Post-Production

# Video Composition & Post-Production

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- VERSIONS.md
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/algorithms.md
- docs/modelscope-intro.md
- lib/audio-ducking.ts
- lib/audio-encode.ts
- lib/color-grade.ts
- lib/edit-rhythm.ts
- package.json
- services/agents/editor-agent.ts
- services/agents/writer-agent.ts
- services/hybrid-orchestrator.ts
- services/video-composer.ts
- services/video-export-service.ts
- tests/beat-detect.test.ts
- tests/v12-139-no-speech-as-music.test.ts
- tests/v12-165-language-chain.test.ts
- tests/v12-166-language-guard.test.ts
- tests/v12-195-audio-quality.test.ts
- tests/v12-196-subtitle-armor.test.ts
- tests/v12-200-color-transition.test.ts
- tests/v12-205-visual-base.test.ts
- tests/v12-206-audio-precision.test.ts
- tests/v12-67-bgm-ducking.test.ts

</details>



The Video Composition & Post-Production system is the final stage of the Wind Comic pipeline, responsible for transforming raw AI-generated assets (video clips, TTS audio, and BGM) into a polished, cinematic short-form drama. Unlike standard AI video tools that output single clips, Wind Comic employs an **honest multi-agent pipeline** that concludes with a professional-grade non-linear assembly process using FFmpeg.

The system handles complex editing tasks including **xfade transitions**, **J-Cuts/L-Cuts**, **beat-aligned snapping**, **color grading**, and **hard-burned CJK subtitles** to ensure the final MP4 is ready for distribution on platforms like TikTok or YouTube.

### System Overview Diagram

The following diagram illustrates the flow from raw asset generation to the final post-production export, mapping logical stages to the core code entities.

**Post-Production Data Flow**
```mermaid
graph TD
    subgraph "Asset Space"
        A["VideoClip (MP4)"]
        B["TTS Audio (WAV)"]
        C["BGM (MP3)"]
    end

    subgraph "Code Entity Space"
        D["hybrid-orchestrator.ts"]
        E["editor-agent.ts"]
        F["video-composer.ts"]
        G["video-export-service.ts"]
    end

    subgraph "FFmpeg Pipeline"
        H["concatVideos()"]
        I["xfade Filters"]
        J["Subtitle Burn (ASS)"]
        K["Audio Ducking"]
    end

    A & B & C --> D
    D --> E["runEditor()"]
    E --> F
    F --> H
    H --> I
    I --> J
    J --> K
    K --> G["exportProject()"]
    G --> L["Final.mp4"]
```
Sources: [services/hybrid-orchestrator.ts:19-20](), [services/video-composer.ts:1-10](), [services/video-export-service.ts:1-5]()

---

## 6.1 Video Composer & FFmpeg Pipeline
The `video-composer.ts` module serves as the engine for video assembly. It utilizes `fluent-ffmpeg` to execute complex filtergraphs that would be impossible for a single AI model to generate.

Key capabilities include:
*   **Transition Computation**: Automated calculation of `xfade` offsets based on shot durations and transition types (fade, dissolve, wipe) [services/video-composer.ts:102-115]().
*   **Audio Editing**: Implementation of J-Cuts and L-Cuts to ensure smooth narrative flow, along with automated audio ducking between BGM and voiceovers [lib/audio-ducking.ts:1-10]().
*   **Subtitle Engine**: Burning CJK subtitles directly into the video stream using the `subtitles` filter and system fonts, bypassing the "garbled text" issues common in AI video models [tests/v12-196-subtitle-armor.test.ts:1-10]().
*   **Speed Ramping**: Applying S-curve or linear speed multipliers to highlight shots [services/video-composer.ts:114-115]().

For details, see [Video Composer & FFmpeg Pipeline](#6.1).

---

## 6.2 Recompose, Localization & End Cards
Post-production in Wind Comic is non-destructive. The system allows for "Recomposition"—re-rendering the final video with updated timing or music without re-generating expensive AI video assets.

*   **Localization**: The `localize` workflow uses LLMs to translate scripts and re-runs the TTS/Lip-sync pipeline to produce foreign-language variants [tests/v12-165-language-chain.test.ts:41-49]().
*   **End Cards**: Automated generation of CTA (Call to Action) frames and "Hook" end cards to maximize viewer retention [lib/hook-audit.ts:42-50]().
*   **Karaoke Subtitles**: An ASS-based engine that syncs subtitle "sweep" animations with the actual duration of TTS audio [services/video-composer.ts:130-131]().

For details, see [Recompose, Localization & End Cards](#6.2).

---

## 6.3 Edit Rhythm, Beat Detection & Color Grading
Wind Comic moves beyond simple concatenation by applying "Intelligent Editing" heuristics that mimic a human editor's sense of rhythm.

*   **Beat Snapping**: The system analyzes BGM using FFmpeg's `silencedetect` to identify onsets and snaps shot transitions to the nearest beat within a ±150ms window [lib/beat-detect.ts:19-20]().
*   **Emotion-Based Pacing**: Using `emotionTemperature` and `tensionLevel` from the script, the editor compresses boring segments and allows high-tension moments to "breathe" [lib/edit-rhythm.ts:1-10]().
*   **Color Grading**: Automated application of LUT-like filters based on the genre (e.g., "Cyberpunk" gets neon/glitch grading, "Noir" gets high-contrast B&W) [lib/color-grade.ts:1-10]().

### Editing Logic Hierarchy
The following diagram bridges the natural language "Edit Style" to the code parameters used in the FFmpeg filtergraph.

**Edit Strategy Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        Style["'Action Style'"]
        Genre["'Suspense'"]
    end

    subgraph "Heuristic Logic"
        Rhythm["applyEmotionPacing()"]
        Trans["selectTransitions()"]
        Grade["buildColorGradeFilter()"]
    end

    subgraph "Code Parameters"
        Comp["compressionBias"]
        Cut["cutBias"]
        LUT["colorMatrix"]
    end

    Style --> Rhythm & Trans
    Genre --> Grade
    Rhythm --> Comp
    Trans --> Cut
    Grade --> LUT
```
Sources: [lib/edit-style.ts:1-10](), [lib/edit-rhythm.ts:20-23](), [lib/color-grade.ts:16-17]()

For details, see [Edit Rhythm, Beat Detection & Color Grading](#6.3).

---

### Export Formats & Quality Gates
Before a video is finalized, it must pass a **Film Health Report**. This automated check uses `ffprobe` to verify:
1.  **Aspect Ratio**: Ensuring 9:16 or 16:9 consistency [lib/video-aspect.ts:67-68]().
2.  **Audio Integrity**: Checking for bit depth and sample rate compliance [lib/audio-encode.ts:15-16]().
3.  **Visual Quality**: Using a CRF (Constant Rate Factor) of 20 to minimize encoding loss [services/video-composer.ts:17-19]().

| Format | Usage | Features |
| :--- | :--- | :--- |
| **MP4 (H.264)** | Standard Distribution | AAC Audio, Hard-burned subs |
| **MP4 (4K)** | High-Quality Export | Increased bitrate, unsharp filter |
| **AAF / EDL** | Professional NLE | Export to Premiere/DaVinci |
| **GIF / WebP** | Social Preview | Animated thumbnails |

Sources: [services/video-composer.ts:17-27](), [services/video-export-service.ts:120-121](), [VERSIONS.md:134]()

---

# Page: Video Composer & FFmpeg Pipeline

# Video Composer & FFmpeg Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- VERSIONS.md
- [app/api/projects/[id]/export/route.ts](app/api/projects/[id]/export/route.ts)
- components/project/export-resolution-dropdown.tsx
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/algorithms.md
- docs/modelscope-intro.md
- lib/audio-ducking.ts
- lib/audio-encode.ts
- lib/color-grade.ts
- lib/edit-rhythm.ts
- package.json
- services/agents/editor-agent.ts
- services/agents/writer-agent.ts
- services/hybrid-orchestrator.ts
- services/intro-outro.ts
- services/video-composer.ts
- services/video-export-service.ts
- tests/beat-detect.test.ts
- tests/intro-outro.test.ts
- tests/v12-139-no-speech-as-music.test.ts
- tests/v12-165-language-chain.test.ts
- tests/v12-166-language-guard.test.ts
- tests/v12-195-audio-quality.test.ts
- tests/v12-196-subtitle-armor.test.ts
- tests/v12-200-color-transition.test.ts
- tests/v12-205-visual-base.test.ts
- tests/v12-206-audio-precision.test.ts
- tests/v12-67-bgm-ducking.test.ts

</details>



The Video Composer is the final stage of the Wind Comic production pipeline, responsible for assembling disparate AI-generated assets (video clips, TTS audio, BGM) into a cohesive cinematic product. It utilizes a sophisticated FFmpeg-based engine to handle complex tasks such as crossfade transitions, audio ducking, subtitle burning, and emotion-driven pacing.

## Core Architecture

The video assembly is primarily handled by the `VideoComposer` class in `services/video-composer.ts`. It acts as a wrapper around `fluent-ffmpeg`, orchestrating the transformation of `ComposerClip` objects into a final `.mp4` file.

### Data Flow & FFmpeg Resolution
The system employs a robust strategy to locate FFmpeg and FFprobe binaries across different environments (local development, Turbopack, and CI/CD) [services/video-composer.ts:40-64]().

1.  **Input**: A `ComposeOptions` object containing clips, audio URLs, and metadata [services/video-composer.ts:117-143]().
2.  **Processing**: The pipeline performs high-light analysis, speed ramping, and filter graph construction.
3.  **Output**: A `ComposeResult` containing the final path and metadata like beat-sync summaries [services/video-composer.ts:145-154]().

### Video Assembly Pipeline
The following diagram illustrates how the `VideoComposer` transforms raw agent outputs into the final film.

**Diagram: Natural Language Space to Code Entity Space (Assembly)**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["'Make it feel cinematic'"]
        B["'Sync to the beat'"]
        C["'Burn subtitles'"]
    end

    subgraph "Code Entities (services/video-composer.ts)"
        direction LR
        A1["buildColorGradeFilter()"]
        B1["snapDurationsToBeatsClamped()"]
        C1["aiWatermarkFilter()"]
        D1["concatVideos()"]
    end

    A --> A1
    B --> B1
    C --> C1
    A1 --> D1
    B1 --> D1
    C1 --> D1
```
**Sources:** [services/video-composer.ts:16-30](), [lib/beat-detect.ts:1-20]()

## Key Features & Implementation

### 1. Speed Ramping & S-Curve
Wind Comic implements "Emotion-driven pacing." Based on `emotionTemperature` and `tensionLevel` from the script, the composer applies variable speed multipliers [services/video-composer.ts:109-114](). High-tension scenes may trigger "breathe" moments (slower speed) or high-speed cuts [docs/algorithms.md:20-21]().

### 2. Audio Editing (J-Cuts & L-Cuts)
The pipeline supports advanced audio-visual synchronization:
*   **J-Cuts/L-Cuts**: Audio from the next shot starts before the visual transition, or audio from the previous shot continues into the next [README.md:54-68]().
*   **Audio Ducking**: BGM volume is automatically lowered when voiceover is present to ensure dialogue clarity [lib/audio-ducking.ts:1-20]().
*   **Native Audio**: For providers that generate sound, the system can preserve original audio instead of replacing it with TTS [services/video-composer.ts:139-141]().

### 3. Subtitle Engine (ASS/Karaoke)
To avoid the "garbled text" common in AI video generation, Wind Comic strips text from video prompts and burns them in post-production using FFmpeg's `subtitles` filter [README.zh-CN.md:102-108]().
*   **Karaoke Alignment**: Subtitles are synchronized with TTS audio durations [services/video-composer.ts:131]().
*   **Platform Safety**: Adjusts subtitle positioning to avoid UI overlays on platforms like TikTok or Douyin [services/video-composer.ts:132]().

### 4. Color Grading & Filters
The system detects the "Genre" of the story and applies corresponding LUTs or color filters [services/video-composer.ts:16]().
*   **Visual Hardening**: Applies `unsharp` filters to mitigate AI-generated blur and sets `CRF` (Constant Rate Factor) to 20 for high-quality output [services/video-composer.ts:17-19]().
*   **Watermarking**: Optional "AI-Generated" labels are burned into the top-right corner for compliance [services/video-composer.ts:20-27]().

## FFmpeg Filter Pipeline
The composition logic relies on a complex `filterGraph` to handle transitions like `crossfade`.

**Diagram: FFmpeg Filter Graph Data Flow**
```mermaid
graph TD
    V0["Clip 0 (Video)"] --> F1["xfade (transition)"]
    V1["Clip 1 (Video)"] --> F1
    F1 --> C["Color Grade / Unsharp"]
    C --> W["AI Watermark"]
    
    A0["Voiceover 0"] --> M["amix (Audio Mixer)"]
    A1["BGM (Ducked)"] --> M
    
    W --> OUT["Final MP4 (libx264/aac)"]
    M --> OUT
```
**Sources:** [services/video-composer.ts:1-30](), [lib/audio-ducking.ts:1-15]()

## Technical Specifications

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Transitions** | `fade`, `dissolve`, `wipeleft`, `circleopen`, `cut` | [services/video-composer.ts:106]() |
| **Video Quality** | CRF 20 (Default), libx264 | [services/video-composer.ts:18]() |
| **Audio Bitrate** | Platform-specific (e.g., 192k for high quality) | [lib/audio-encode.ts:1-10]() |
| **Beat Snapping** | ±150ms window for cut-point alignment | [docs/algorithms.md:19]() |
| **Language Support** | CJK fonts via libass (PingFang/Noto Sans) | [README.zh-CN.md:106]() |

**Sources:**
*   [services/video-composer.ts:1-155]()
*   [README.md:43-62]()
*   [docs/algorithms.md:12-26]()
*   [lib/language-detect.ts:79-80]()
*   [services/hybrid-orchestrator.ts:78-90]()

---

# Page: Recompose, Localization & End Cards

# Recompose, Localization & End Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/localize/route.ts](app/api/projects/[id]/localize/route.ts)
- [app/api/projects/[id]/recompose/route.ts](app/api/projects/[id]/recompose/route.ts)
- [app/api/series/[id]/drama-package/route.ts](app/api/series/[id]/drama-package/route.ts)
- app/dashboard/usage/page.tsx
- components/project/drama-package-button.tsx
- hooks/use-locale.ts
- lib/ass-karaoke.ts
- lib/caption-style.ts
- lib/drama-package.ts
- lib/end-card.ts
- lib/i18n.ts
- lib/language-detect.ts
- lib/mckee-skill.ts
- lib/publish-adapters/douyin.ts
- lib/subtitle-burn.ts
- lib/video-export.ts
- services/kling.service.ts
- services/lipsync-providers.ts
- services/minimax.service.ts
- tests/v12-117-karaoke-wrap.test.ts
- tests/v12-134-language-select.test.ts
- tests/v12-179-180-lang-quality.test.ts
- tests/v12-186-i18n-locale.test.ts
- tests/v12-187-localize.test.ts
- tests/v12-209-i18n-batch.test.ts
- tests/v12-212-lipsync-subtitle.test.ts
- tests/v12-213-4k-koru.test.ts
- tests/v12-215-realtest-findings.test.ts
- tests/v12-51-end-card-auto.test.ts
- tests/v12-54-ass-karaoke.test.ts
- tests/v12-68-karaoke-tts-align.test.ts
- tests/v12-79-safe-area.test.ts
- tests/v3-5-subtitle-burn.test.ts
- tests/v3-5-video-export.test.ts
- tests/v5-0-i18n.test.ts

</details>



This section details the post-production and refinement layer of the Wind Comic pipeline. It covers the technical implementation of the Recompose API for asset reuse, the LLM-driven Localization engine for internationalization, the automated generation of structured End Cards for commercial content, and the high-fidelity Karaoke subtitle system.

## 1. Recompose API

The Recompose API allows users to re-render a project's final video without re-generating AI assets (video clips). This is primarily used for changing aspect ratios, filtering shots, swapping BGM, or applying new subtitle styles while bypassing the latency and cost of AI video engines.

### Implementation Details
The endpoint `POST /api/projects/[id]/recompose` [app/api/projects/[id]/recompose/route.ts:22-22]() orchestrates the following flow:
1.  **Asset Retrieval**: Fetches existing `video`, `script`, `music`, and `timeline` assets from the database [app/api/projects/[id]/recompose/route.ts:44-49]().
2.  **Filtering & Sorting**: Applies `keepShots` and `dropShots` logic to filter the clip sequence [app/api/projects/[id]/recompose/route.ts:57-71]().
3.  **Compliance Audit**: If the project contains commercial signals (e.g., `hookCard`), it runs `sanitizeAdCopy` to ensure dialogues and card text comply with advertising regulations [app/api/projects/[id]/recompose/route.ts:79-98]().
4.  **TTS Regeneration (Optional)**: If `regenVoiceover` is true, it dispatches new TTS jobs for dialogue lines, which is critical if temporary audio files have expired [app/api/projects/[id]/recompose/route.ts:107-123]().
5.  **FFmpeg Assembly**: Calls `composeVideo` to stitch clips, apply transitions, and burn subtitles [app/api/projects/[id]/recompose/route.ts:132-141]().

### Data Flow: Recompose Lifecycle

```mermaid
graph TD
    User["User (UI/Client)"] -- "POST /recompose {aspect, keepShots, bgmUrl}" --> API["recompose/route.ts"]
    API --> DB["ProjectRepo / AssetRepo"]
    DB -- "Existing Video/Script Assets" --> API
    API --> Compliance["ad-compliance.ts (sanitizeAdCopy)"]
    API --> TTS["TTSService (Optional Regen)"]
    API --> Composer["video-composer.ts (composeVideo)"]
    Composer --> FFmpeg["FFmpeg (Concat + Reframe)"]
    FFmpeg --> FinalAsset["Final Video Asset"]
    FinalAsset --> DB
```
**Sources:** [app/api/projects/[id]/recompose/route.ts:11-50](), [lib/ad-compliance.ts:1-100](), [services/video-composer.ts:1-100]()

---

## 2. Localization & Multi-Language Infrastructure

Wind Comic supports 6 locales (`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `ru`) [lib/i18n.ts:3-3](). Localization involves two layers: UI internationalization and Script/Audio localization.

### Script & TTS Localization
The `localize` endpoint translates the script using LLMs and re-renders the project with language-specific TTS and font configurations.
*   **Voice Routing**: Different languages use specific TTS engines. For example, Korean and Russian utilize MiniMax or VectorEngine depending on availability [services/minimax.service.ts:59-68]().
*   **Honest Downgrade Policy**: For languages like `ko`, `ru`, and `ja`, the system performs an "honest downgrade" by setting the lipsync language code to `none` to avoid the "uncanny valley" effect of poor phoneme alignment [tests/v12-179-180-lang-quality.test.ts:9-16]().

### Font Management
To prevent "tofu blocks" (missing characters) on Linux deployment environments, the system dynamically resolves CJK and international fonts:
*   **Priority**: `SUBTITLE_FONT` env > Language-specific Noto Sans > Platform Default [lib/subtitle-burn.ts:109-122]().
*   **EULA Compliance**: The system avoids proprietary fonts like `PingFang SC` in production, instead resolving to open-source alternatives like `Noto Sans CJK SC` via `resolveCjkFontName` [lib/subtitle-burn.ts:52-66]().

**Sources:** [lib/i18n.ts:1-40](), [lib/subtitle-burn.ts:109-134](), [tests/v12-179-180-lang-quality.test.ts:24-45]()

---

## 3. Commercial End Cards & Hook Cards

For commercial and "seedance" (ad-driven) content, the system generates structured cards to ensure CJK text clarity, as AI video models often struggle with rendering legible text.

### Logic & Generation
*   **Commercial Detection**: `isCommercialIdea` uses regex to identify if a project is a promo, TVC, or product launch [lib/end-card.ts:22-24]().
*   **Director Anchor**: For commercial content, `commercialDirectorAnchor` injects strict prompts to enforce "Contemporary Realism" and ban ancient/fantasy styles [lib/end-card.ts:98-100]().
*   **CTA Enforcement**: `ensureCtaEnding` scans the final shots for call-to-action signals. If missing, it appends a language-appropriate CTA (e.g., "Tap the link") [lib/end-card.ts:41-60]().

### End Card Layout Constants
| Parameter | Vertical (9:16) | Horizontal (16:9) |
| :--- | :--- | :--- |
| **Title Size** | 5.8% of Height | 9.5% of Height |
| **Slogan Size** | 2.6% of Height | 4.2% of Height |
| **Title Y Position** | ~40% Height | Centered |

**Sources:** [lib/end-card.ts:22-35](), [lib/end-card.ts:159-164](), [lib/end-card.ts:98-100]()

---

## 4. Karaoke Subtitle Engine (ASS)

Wind Comic implements a high-performance subtitle engine using the Advanced Substation Alpha (ASS) format, supporting word-level "karaoke" highlighting.

### Technical Implementation
*   **Style Presets**: `getSubtitleStyle` provides platform-specific configurations for Douyin (large white text, thick border), Xiaohongshu (elegant, warm white), and YouTube (standard) [lib/subtitle-burn.ts:68-98]().
*   **Safe Areas**: The engine calculates `captionSafeBottomRatio` to ensure subtitles are not obscured by platform UI elements like the Douyin progress bar or TikTok interaction buttons [lib/caption-style.ts:50-54]().
*   **Karaoke Alignment**: The system aligns TTS timestamps with the script to generate `{\k}` tags in ASS files, enabling the "逐字亮起" (word-by-word) effect common in short-form ads [lib/caption-style.ts:38-42]().

### Subtitle System Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserLang["Target Language (zh/en/ko)"]
        Platform["Platform (Douyin/TikTok)"]
    end

    subgraph "Code Entity Space"
        subgraph "lib/subtitle-burn.ts"
            GS["getSubtitleStyle()"]
            F4L["fontForLanguage()"]
            RCJK["resolveCjkFontName()"]
        end
        subgraph "lib/caption-style.ts"
            BCFS["buildCaptionForceStyle()"]
            CSBR["captionSafeBottomRatio()"]
        end
        subgraph "services/video-composer.ts"
            CV["composeVideo()"]
        end
    end

    UserLang --> F4L
    Platform --> GS
    F4L --> BCFS
    GS --> BCFS
    BCFS --> CV
    RCJK --> F4L
    CSBR --> CV
```
**Sources:** [lib/subtitle-burn.ts:125-134](), [lib/caption-style.ts:18-36](), [lib/caption-style.ts:50-55]()

---

## 5. A/B Variant Creation

The system supports creating variants, specifically for "Hooks" in short-form video ads.
*   **Hook Formula**: `pickHookLine` selects the most engaging opening line based on a hierarchy: Pain-point Questions > Exclamations > Short Declarations [lib/end-card.ts:135-146]().
*   **Ad Factory**: Integrated into the Recompose flow, the system can generate multiple versions of a video with different Hook Cards or End Cards to facilitate A/B testing on platforms like Douyin or TikTok.

**Sources:** [lib/end-card.ts:128-146](), [app/api/projects/[id]/recompose/route.ts:79-81]()

---

# Page: Edit Rhythm, Beat Detection & Color Grading

# Edit Rhythm, Beat Detection & Color Grading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/audio-check/route.ts](app/api/projects/[id]/audio-check/route.ts)
- [app/api/projects/[id]/export-aaf/route.ts](app/api/projects/[id]/export-aaf/route.ts)
- [app/api/projects/[id]/export-edl/route.ts](app/api/projects/[id]/export-edl/route.ts)
- [app/api/projects/[id]/render-loop/route.ts](app/api/projects/[id]/render-loop/route.ts)
- components/project/clip-with-audio.tsx
- components/project/monitor-tab.tsx
- docs/algorithms.md
- docs/stage20-editing-audio-plan.md
- e2e/clip-audio.spec.ts
- e2e/edit-style.spec.ts
- lib/aaf-export.ts
- lib/audio-health.ts
- lib/color-grade.ts
- lib/edit-rhythm.ts
- lib/edit-style.ts
- lib/edl-export.ts
- lib/render-loop.ts
- lib/scopes.ts
- tests/audio-health.test.ts
- tests/beat-detect.test.ts
- tests/v12-200-color-transition.test.ts
- tests/v12-205-visual-base.test.ts
- tests/v8-0-edl-scopes.test.ts
- tests/v9-2-1-render-loop.test.ts
- tests/v9-2-aaf-export.test.ts

</details>



The Wind Comic platform employs an intelligent post-production pipeline that moves beyond simple linear concatenation. By utilizing deterministic heuristics derived from signal processing (beat detection) and narrative metadata (emotion curves), the system automates cinematic pacing, transition selection, and visual grading.

## Intelligent Editing Algorithms

The editing logic is primarily housed in `lib/edit-rhythm.ts` and `lib/beat-detect.ts`, which are called by the `video-composer.ts` service during the final assembly phase.

### Beat Snapping (Beat-Driven Editing)
The system uses `ffmpeg`'s `silencedetect` filter to approximate musical onsets (beats) in the Background Music (BGM) [docs/algorithms.md:19-19](). The `snapDurationsToBeatsClamped` function adjusts the "out-point" of each shot to align with the nearest detected beat within a $\pm 150ms$ window [lib/beat-detect.ts:90-90]().

**Key Constraints:**
*   **Source Integrity:** Shots are only allowed to be tightened (shortened), never stretched beyond the source material length to avoid `xfade` errors [lib/beat-detect.ts:101-109]().
*   **Minimum Duration:** A shot cannot be compressed below 0.5s or 60% of its original duration [tests/beat-detect.test.ts:79-87]().
*   **Honest Downgrade:** If no BGM is present or no beats are detected, the system returns original durations unchanged [lib/beat-detect.ts:111-117]().

### Emotion-Based Pacing (Pacing Curve)
The `applyEmotionPacing` function redistributes shot durations based on narrative "energy" [lib/edit-rhythm.ts:144-144](). It follows the "Calm Holds / Energy Cuts" philosophy [docs/stage20-editing-audio-plan.md:35-35]().

| Condition | Pacing Logic | Rationale |
| :--- | :--- | :--- |
| **Has Dialogue** | Factor 1.0 (Full Length) | Prevent lip-sync/audio clipping [lib/edit-rhythm.ts:163-163](). |
| **Emotional Peak** | Factor 1.0 (Full Length) | Allow high-drama moments to "breathe" [lib/edit-rhythm.ts:164-164](). |
| **High Tension** | Factor 0.6 - 1.0 (Compressed) | Rapid cutting for action/suspense [lib/edit-rhythm.ts:165-165](). |
| **Flat Pacing** | Factor 0.82 (Light Compression) | Avoid "tepid" transitions in filler shots [lib/edit-rhythm.ts:166-166](). |

### Transition Selection with Variety Guard
Transitions are selected based on the relationship between adjacent shots rather than using a global default [lib/edit-rhythm.ts:75-84]().

*   **Logic:** Tension spikes trigger a `cut`, while tension drops trigger a `dissolve`. Key shots (openers/closers) use a `fade` for gravitas [lib/edit-rhythm.ts:106-116]().
*   **Variety Guard:** To prevent visual monotony, the system tracks consecutive transitions. If the same transition is used 3 times in a row, it forces a switch to an alternative from the `VARIETY` pool [lib/edit-rhythm.ts:124-128]().

**Sources:** [lib/edit-rhythm.ts:1-177](), [lib/beat-detect.ts:1-118](), [docs/algorithms.md:19-23](), [tests/beat-detect.test.ts:1-121]().

---

## Color Grade Filter Generation

To solve the issue of visual inconsistency caused by different AI video engines (e.g., Kling's warmth vs. MiniMax's coolness), the system applies a genre-aware `ffmpeg` `eq` filter [lib/color-grade.ts:2-7]().

### Genre Detection
The `detectGradeGenre` function maps narrative hints to specific grading profiles [lib/color-grade.ts:13-19]().

| Genre | Contrast | Saturation | Gamma | Visual Goal |
| :--- | :--- | :--- | :--- | :--- |
| `default` | 1.05 | 1.12 | 0.98 | General compensation |
| `suspense` | 1.08 | 1.02 | 1.06 | Cold, dark, noir feel |
| `sweet` | 1.03 | 1.15 | 0.94 | Bright, warm, romantic |
| `epic` | 1.10 | 1.20 | 0.97 | High intensity, saturated |

### Visual Post-Processing Pipeline
The final filter string typically includes:
1.  **EQ Filter:** Contrast, Saturation, and Gamma adjustments [lib/color-grade.ts:39-39]().
2.  **Vignette:** A cinematic vignette (`vignette=PI/5`) to focus attention on the center [lib/color-grade.ts:41-41]().
3.  **Unsharp:** Luma sharpening to counteract AI generation softness [tests/v12-205-visual-base.test.ts:19-19]().

**Sources:** [lib/color-grade.ts:1-43](), [tests/v12-200-color-transition.test.ts:1-43](), [tests/v12-205-visual-base.test.ts:1-32]().

---

## Audio-Visual Synchronization Space

The system bridges the gap between raw AI video (often silent) and the final composed project through the `ClipWithAudio` component and `audio-check` API.

### Logic Flow: Natural Language to Code Entity

This diagram illustrates how a user's intent for "rhythmic editing" is transformed into specific code operations.

```mermaid
graph TD
    subgraph "Natural Language Intent"
        A["'Make it fast-paced and sync to music'"]
    end

    subgraph "Logic & Heuristics Space"
        B["detectBeats (FFmpeg Silencedetect)"]
        C["detectKeyShots (Narrative Analysis)"]
        D["applyEmotionPacing (Compression Logic)"]
    end

    subgraph "Code Entity Space"
        E["lib/beat-detect.ts: snapDurationsToBeatsClamped"]
        F["lib/edit-rhythm.ts: selectTransitions"]
        G["services/video-composer.ts: concatVideos"]
    end

    A --> B
    A --> C
    B --> E
    C --> D
    D --> E
    E --> G
    F --> G
```
**Sources:** [docs/stage20-editing-audio-plan.md:46-67](), [lib/edit-rhythm.ts:1-52](), [lib/beat-detect.ts:101-118]().

### Preview Audio & Health Check
AI-generated clips are post-processed to ensure they are audible during the editing phase.

1.  **Clip Preview:** The `ClipWithAudio` component synchronizes a `<video>` element (silent AI clip) with an `<audio>` element (TTS voiceover) in the browser [components/project/clip-with-audio.tsx:7-9]().
2.  **Audio Health Check:** The `/api/projects/[id]/audio-check` endpoint uses `ffprobe` to verify that the final export contains a valid audio stream [app/api/projects/[id]/audio-check/route.ts:4-6]().
3.  **Self-Healing:** If an export is found to be silent, the system triggers a `remux` to inject a silent AAC track, ensuring player compatibility [app/api/projects/[id]/audio-check/route.ts:60-62]().

**Sources:** [components/project/clip-with-audio.tsx:1-160](), [app/api/projects/[id]/audio-check/route.ts:1-76](), [e2e/clip-audio.spec.ts:1-52]().

---

## Technical Monitoring & Export

For professional workflows, the platform provides technical monitoring and industry-standard exports.

### Video Scopes
The `MonitorTab` provides real-time pixel analysis of generated frames:
*   **Histogram:** Luma distribution [components/project/monitor-tab.tsx:46-48]().
*   **Waveform:** Brightness across the frame [components/project/monitor-tab.tsx:49-49]().
*   **RGB Parade:** Color channel separation [components/project/monitor-tab.tsx:50-50]().

### NLE Export Formats
The system supports hand-offs to professional Non-Linear Editors (NLEs) like DaVinci Resolve or Premiere Pro via `lib/edl-export.ts` [lib/edl-export.ts:2-10]().

| Format | Code Function | Target Software |
| :--- | :--- | :--- |
| **EDL (CMX3600)** | `buildEDL` | DaVinci, Premiere, Avid |
| **FCP7 XML** | `buildFCPXML` | DaVinci, Premiere |
| **AAF** | `export-aaf` (Binary) | Avid Media Composer |

**Sources:** [components/project/monitor-tab.tsx:1-128](), [lib/edl-export.ts:1-108](), [lib/scopes.ts:1-20]().

---

## BYO Heuristic-to-Model Path

The platform follows a "Deterministic-First" philosophy, where rules provide the baseline and LLMs/Models provide the upgrade path.

```mermaid
graph LR
    subgraph "Baseline (Heuristics)"
        H1["detectBeats (FFmpeg)"]
        H2["detectGradeGenre (Regex)"]
        H3["applyEmotionPacing (Rules)"]
    end

    subgraph "Upgrade (BYO Model)"
        M1["Madmom/Onset Detection"]
        M2["LLM Visual Aesthetic Scoring"]
        M3["CutClaw/LLM Edit Plan"]
    end

    H1 -- "BYO Path" --> M1
    H2 -- "BYO Path" --> M2
    H3 -- "BYO Path" --> M3
```
**Sources:** [docs/algorithms.md:1-36](), [lib/edit-style.ts:63-67]().

---

# Page: Cinema Timeline & Project Editor

# Cinema Timeline & Project Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ROADMAP.md
- app/api/create-stream/route.ts
- [app/api/projects/[id]/timeline/route.ts](app/api/projects/[id]/timeline/route.ts)
- [app/api/series/[id]/cover/route.ts](app/api/series/[id]/cover/route.ts)
- [app/api/series/[id]/route.ts](app/api/series/[id]/route.ts)
- app/api/series/route.ts
- app/api/series/split/route.ts
- app/dashboard/create/page.tsx
- app/dashboard/series/new/page.tsx
- app/dashboard/series/page.tsx
- [app/projects/[id]/page.tsx](app/projects/[id]/page.tsx)
- components/director-console.tsx
- components/project/cinema-timeline.tsx
- components/project/continuity-console.tsx
- components/project/decision-log-panel.tsx
- components/project/emotion-rhythm-chart.tsx
- components/project/pacing-chart.tsx
- components/project/shot-workshop-tab.tsx
- components/sidebar.tsx
- lib/hook-audit.ts
- lib/narration-timeline.ts
- lib/pacing-audit.ts
- lib/repos/series-repo.ts
- lib/series-ai.ts
- lib/series.ts
- lib/timeline-tracks.ts
- tests/v12-17-0-series.test.ts
- tests/v12-199-ux-batch.test.ts
- tests/v12-21-0-series-ai.test.ts
- tests/v3-1-timeline-tracks.test.ts
- tests/v6-2-4-narration-timeline.test.ts

</details>



This section provides an overview of the post-production and project management layer of Wind Comic. It encompasses the non-linear editing (NLE) interface for fine-tuning AI-generated content, the Director Console for high-level pipeline orchestration, and specialized tools for quality control and series-level management.

## Overview

The Project Editor serves as the central hub where the outputs of the 8-agent pipeline are refined. It transitions the workflow from "Generation" to "Curation and Editing." The architecture follows a **Derivation + Override** model: the system generates a default timeline (shots, BGM, subtitles) based on the script, and user edits are stored as persistent overrides rather than destructive changes to the source assets.

### System Mapping: Editor Space to Code Entities

The following diagram bridges the high-level UI concepts to their underlying code implementations and data structures.

**Editor Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language & UI"
        A["Project Detail Page"] -- "renders" --> B["CinemaTimeline"]
        A -- "renders" --> C["DirectorConsole"]
        A -- "renders" --> D["ShotWorkshop"]
    end

    subgraph "Code Entity Space"
        B -- "uses" --> B1["useYjs (hooks/use-yjs.ts)"]
        B -- "calls" --> B2["computeTracks (lib/timeline-tracks.ts)"]
        C -- "calls" --> C1["derivePipelineStages (lib/pipeline-stages.ts)"]
        D -- "triggers" --> D1["regenerate-shot-4k (api/projects/[id]/...)"]
    end

    subgraph "Persistence Layer"
        B2 -- "reads" --> P1[("project_track_edits (DB)")]
        P1 -- "overrides" --> P2[("project_assets (type='script')")]
    end
```
**Sources:** [app/projects/[id]/page.tsx:50-56](), [lib/timeline-tracks.ts:1-13](), [components/director-console.tsx:15-18]()

---

## 7.1 Cinema Timeline (NLE Interface) {#7.1}

The `CinemaTimeline` is a sophisticated React component providing a multi-track editing environment. It supports virtual scrolling to handle long-form content and real-time collaboration via Yjs.

*   **Multi-Track Layout**: Manages three primary tracks: **Shots** (thumbnails and video clips), **BGM** (audio segments with waveform visualization), and **Subtitles** (timed dialogue).
*   **Derivation Model**: Tracks are derived from the `Script` asset [lib/timeline-tracks.ts:205-208](). BGM segments are grouped by "Act" [lib/timeline-tracks.ts:72-103](), while subtitles are mapped to shot dialogue [lib/timeline-tracks.ts:109-126]().
*   **Editing Features**: Supports ripple mode (linked movement of subsequent segments), snapping logic for alignment, and a persistent undo/redo history [components/project/cinema-timeline.tsx:158-166]().
*   **Collaboration**: Integrates `useYjs` for shared cursors and `useSegmentLocks` to prevent concurrent editing conflicts on the same segment [components/project/cinema-timeline.tsx:141-152]().

For technical details on the NLE logic, see [Cinema Timeline (NLE Interface)](#7.1).

**Sources:** [components/project/cinema-timeline.tsx:3-18](), [lib/timeline-tracks.ts:1-13]()

---

## 7.2 Director Console & Series Management {#7.2}

The `DirectorConsole` acts as the project's "mission control," managing the lifecycle of the 8-agent pipeline and the transition between production stages.

*   **Pipeline Orchestration**: Uses `derivePipelineStages` to determine the status (empty, ready, stale) of each production phase (Script → Assets → Storyboard → Final) [components/director-console.tsx:15-28]().
*   **Downstream Invalidation**: When an upstream stage (e.g., Script) is edited, the console identifies and marks downstream assets (e.g., Storyboard, Video) as "stale," prompting a rerun [components/director-console.tsx:138-153]().
*   **Series Management**: For multi-episode content, the system utilizes `series-repo.ts` to manage episode numbering and `SeriesAnchor` data for cross-episode visual consistency [lib/repos/series-repo.ts:138-143]().
*   **AI Splitting**: Supports splitting a high-level premise into multiple episodes using LLM-driven logic [app/api/series/split/route.ts:31-33]().

For details on series workflows and the pipeline dashboard, see [Director Console & Series Management](#7.2).

**Sources:** [components/director-console.tsx:4-7](), [lib/repos/series-repo.ts:1-4](), [app/api/series/split/route.ts:1-4]()

---

## 7.3 Shot Workshop & Quality Control {#7.3}

The `ShotWorkshopTab` provides a granular interface for per-shot optimization and quality assurance before final export.

*   **4K Re-rendering**: Allows users to upgrade specific "Master" shots to 4K resolution via Kling or other high-fidelity engines [components/project/shot-workshop-tab.tsx:61-70]().
*   **Candidate Grid**: Displays a "nine-palace grid" of candidate frames for a shot, allowing the director to select the best visual representation [components/project/shot-workshop-tab.tsx:22-25]().
*   **Vision Audit**: Integrates automated VLM (Vision Language Model) scoring to evaluate shot consistency against character DNA and style bibles [ROADMAP.md:116-125]().
*   **Decision Log**: Maintains a `DecisionLogPanel` to track AI-generated choices and manual interventions throughout the project's history [app/projects/[id]/page.tsx:34-34]().

For details on QC gates and 4K workflows, see [Shot Workshop, Vision Audit & Quality Control](#7.3).

**Sources:** [components/project/shot-workshop-tab.tsx:3-15](), [ROADMAP.md:116-120]()

---

## Project Structure Reference

| Component | File Path | Primary Responsibility |
| :--- | :--- | :--- |
| **Main Detail Page** | [app/projects/[id]/page.tsx]() | Orchestrates all project tabs and top-level state. |
| **Timeline UI** | [components/project/cinema-timeline.tsx]() | NLE interface with multi-track drag-and-drop. |
| **Director Console** | [components/director-console.tsx]() | Pipeline stage tracking and rerun management. |
| **Workshop Tab** | [components/project/shot-workshop-tab.tsx]() | Per-shot 4K rendering and candidate selection. |
| **Series Logic** | [lib/series.ts]() | Data structures for multi-episode series. |
| **Track Logic** | [lib/timeline-tracks.ts]() | Server-side derivation of BGM and Subtitle segments. |

**Sources:** [app/projects/[id]/page.tsx:50-56](), [components/project/cinema-timeline.tsx:3-18](), [lib/timeline-tracks.ts:1-13]()

---

# Page: Cinema Timeline (NLE Interface)

# Cinema Timeline (NLE Interface)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/audio-check/route.ts](app/api/projects/[id]/audio-check/route.ts)
- [app/api/projects/[id]/timeline/route.ts](app/api/projects/[id]/timeline/route.ts)
- components/project/cinema-timeline.tsx
- components/project/clip-with-audio.tsx
- components/project/continuity-console.tsx
- components/project/emotion-rhythm-chart.tsx
- components/project/pacing-chart.tsx
- components/project/shot-workshop-tab.tsx
- docs/stage20-editing-audio-plan.md
- e2e/clip-audio.spec.ts
- e2e/edit-style.spec.ts
- hooks/use-yjs.ts
- lib/audio-health.ts
- lib/edit-style.ts
- lib/hook-audit.ts
- lib/narration-timeline.ts
- lib/pacing-audit.ts
- lib/timeline-tracks.ts
- lib/yjs-broadcast.ts
- lib/yjs-persistence.ts
- scripts/ws-server.mjs
- tests/audio-health.test.ts
- tests/global-setup.ts
- tests/v3-0-ws-server-e2e.test.ts
- tests/v3-1-timeline-tracks.test.ts
- tests/v6-2-4-narration-timeline.test.ts
- vitest.config.ts

</details>



The **Cinema Timeline** is the central Non-Linear Editing (NLE) interface within Wind Comic, designed for fine-grained control over the generated cinematic assets. It provides a multi-track view encompassing Shots, BGM, and Subtitles, supporting real-time collaborative editing, intelligent snapping, and a derivation-based override model for persistence.

## 1. System Architecture & Data Flow

The timeline operates on a **Derivation + Override** model. Instead of storing absolute timestamps for every segment, the system derives the default timeline from the project script and applies user-defined overrides stored in the database.

### Core Data Structures
- **TimelineShot**: Represents a single visual beat, including duration, dialogue, and media URLs [components/project/cinema-timeline.tsx:31-40]().
- **TrackSegment**: A generic unit for BGM, Subtitles, or Narration. It contains both `derived` values (from the script) and current `startSec`/`durationSec` (post-override) [components/project/cinema-timeline.tsx:42-55]().
- **PendingTrackEdit**: A client-side state tracking uncommitted changes, such as `startOffsetSec` or `durationOverrideSec` [components/project/cinema-timeline.tsx:63-71]().

### Data Flow Diagram: NLE State Management
This diagram bridges the natural language concepts of "Editing" to the code entities managing persistence and derivation.

```mermaid
graph TD
    subgraph "Client (React)"
        CT["CinemaTimeline (Component)"]
        PH["TimelineHistory (Undo/Redo)"]
        PE["pendingEdits (Map)"]
    end

    subgraph "Server (Next.js API)"
        TR["/api/projects/[id]/timeline"]
        LT["computeTracks (lib/timeline-tracks.ts)"]
        AT["applyTrackEdits (lib/timeline-tracks.ts)"]
    end

    subgraph "Database (SQLite/PG)"
        PA["project_assets (type='script')"]
        PTE["project_track_edits (Overrides)"]
    end

    CT -- "GET" --> TR
    TR -- "1. Load Script" --> PA
    TR -- "2. Load Overrides" --> PTE
    TR -- "3. Derivation" --> LT
    LT -- "Derived Segments" --> CT

    CT -- "POST {trackEdits}" --> TR
    TR -- "UPSERT Overrides" --> AT
    AT --> PTE
```
**Sources:** [components/project/cinema-timeline.tsx:103-160](), [app/api/projects/[id]/timeline/route.ts:1-169](), [lib/timeline-tracks.ts:1-13]()

---

## 2. Multi-Track Derivation Logic

The timeline is not a static file but a dynamically computed view based on the `Script` object.

### BGM Track Derivation
The BGM track is segmented based on the `act` field in `ScriptShot`. If shots 1 and 2 are in "Act 1" and shot 3 is in "Act 2", the system generates two BGM segments [lib/timeline-tracks.ts:72-103]().
- **Default Start**: Cumulative duration of preceding shots.
- **Default Duration**: Sum of shot durations within that act.

### Subtitle Track Derivation
Each shot with a non-empty `dialogue` field generates a corresponding subtitle segment [lib/timeline-tracks.ts:109-126]().
- **Default Start**: The exact start time of the parent shot.
- **Default Duration**: The duration of the parent shot.

### Override Merging
When `computeTracks` is called, it fetches rows from `project_track_edits` and applies them to the derived segments [lib/timeline-tracks.ts:131-160]().
- `startSec = derivedStart + startOffsetSec`
- `durationSec = durationOverrideSec ?? derivedDuration`

**Sources:** [lib/timeline-tracks.ts:72-160](), [tests/v3-1-timeline-tracks.test.ts:39-93]()

---

## 3. Collaborative Editing & Yjs

Wind Comic utilizes **Yjs** for real-time synchronization of the timeline state, cursor positions, and segment locking to prevent edit collisions.

### Real-Time Infrastructure
- **WebSocket Server**: A standalone process (`ws-server.mjs`) managing `Y.Doc` instances and persisting updates to the database [scripts/ws-server.mjs:1-22]().
- **Awareness**: Used to broadcast `RemoteCursor` positions, allowing users to see where others are scrubbing on the timeline [components/project/cinema-timeline.tsx:79-86](), [scripts/ws-server.mjs:161-176]().
- **Segment Locks**: Before a user can drag a segment, they must acquire a lock via `useSegmentLocks`. This prevents two users from modifying the same BGM or subtitle block simultaneously [components/project/cinema-timeline.tsx:147-152]().

### Collaborative Entity Map
```mermaid
graph LR
    subgraph "User A Browser"
        UA["useYjs Hook"]
        USL["useSegmentLocks"]
    end

    subgraph "User B Browser"
        UB["useYjs Hook"]
    end

    subgraph "WS Server (ws-server.mjs)"
        YD["Y.Doc (Project-ID)"]
        AW["Awareness Protocol"]
    end

    UA -- "Update Segment" --> YD
    YD -- "Sync Update" --> UB
    USL -- "Acquire Lock" --> AW
    AW -- "Lock Notification" --> UB
```
**Sources:** [scripts/ws-server.mjs:1-22](), [hooks/use-yjs.ts:1-50](), [components/project/cinema-timeline.tsx:23-29]()

---

## 4. Editing Modes & Intelligent Pacing

The interface supports advanced NLE behaviors to maintain edit rhythm.

### Ripple Mode & Snapping
- **Ripple Mode**: When enabled, moving or resizing a segment causes all subsequent segments on that track to shift by the same delta, maintaining relative spacing [components/project/cinema-timeline.tsx:163-164]().
- **Magnet Snapping**: Segments "snap" to shot boundaries or BGM beat points (calculated via `detectBeats` in `lib/beat-detect.ts`) to ensure visual-audio alignment [components/project/cinema-timeline.tsx:25-27](), [docs/stage20-editing-audio-plan.md:48-50]().

### Smart Pacing (v12.x)
The timeline integrates with the `PacingAudit` system to visualize narrative tension.
- **Emotion Rhythm**: The `computeEmotionCurve` function reallocates shot durations based on tension scores—compressing action scenes and extending emotional beats [docs/stage20-editing-audio-plan.md:52-55]().
- **Visual Feedback**: The `PacingChart` component displays conflict scores and reversal density, helping editors identify "dead zones" in the script [components/project/pacing-chart.tsx:105-166]().

**Sources:** [docs/stage20-editing-audio-plan.md:48-67](), [components/project/cinema-timeline.tsx:158-167](), [components/project/pacing-chart.tsx:76-82]()

---

## 5. Media Preview & Workshop

The timeline is tightly coupled with the **Shot Workshop** for asset refinement.

### Clip Preview with Audio (v12.1.2)
Since raw AI video fragments often lack audio, the `ClipWithAudio` component implements a synchronization state machine:
- **Audio Overlay**: It layers the shot's TTS (`audioUrl`) over the muted video element [components/project/clip-with-audio.tsx:65-92]().
- **Native Detection**: It probes for existing audio tracks using `webkitAudioDecodedByteCount` to determine if a clip is truly silent [components/project/clip-with-audio.tsx:48-63]().

### Shot Workshop Features
Accessible via the timeline, the Workshop allows for:
- **4K Re-rendering**: Upscaling specific shots via the `regenerate-shot-4k` endpoint [components/project/shot-workshop-tab.tsx:72-115]().
- **Candidate Grid**: Selecting from multiple generated frames to fix visual inconsistencies [components/project/shot-workshop-tab.tsx:55]().

**Sources:** [components/project/clip-with-audio.tsx:4-20](), [components/project/shot-workshop-tab.tsx:1-15](), [e2e/clip-audio.spec.ts:17-52]()

---

# Page: Director Console & Series Management

# Director Console & Series Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- app/api/create-stream/gate/route.ts
- app/api/cron/run-scheduled-publishes/route.ts
- [app/api/projects/[id]/publish/route.ts](app/api/projects/[id]/publish/route.ts)
- [app/api/series/[id]/cover/route.ts](app/api/series/[id]/cover/route.ts)
- [app/api/series/[id]/export/route.ts](app/api/series/[id]/export/route.ts)
- [app/api/series/[id]/generate/route.ts](app/api/series/[id]/generate/route.ts)
- [app/api/series/[id]/route.ts](app/api/series/[id]/route.ts)
- app/api/series/route.ts
- app/api/series/split/route.ts
- [app/dashboard/series/[id]/page.tsx](app/dashboard/series/[id]/page.tsx)
- app/dashboard/series/new/page.tsx
- app/dashboard/series/page.tsx
- components/director-console.tsx
- components/project/decision-log-panel.tsx
- components/project/distribution-panel.tsx
- db/schema.pg.sql
- docs/HARDENING-RESULT-v12.231.md
- lib/create-pipeline.ts
- lib/db.ts
- lib/event-bus.ts
- lib/publish-adapters/index.ts
- lib/publish-adapters/types.ts
- lib/publish-adapters/youtube.ts
- lib/repos/project-repo.ts
- lib/repos/resource-lock-repo.ts
- lib/repos/series-repo.ts
- lib/series-ai.ts
- lib/series-recap.ts
- lib/series.ts
- lib/weekly-digest.ts
- tests/v12-158-export-health-gate.test.ts
- tests/v12-17-0-series.test.ts
- tests/v12-182-series-resume.test.ts
- tests/v12-189-douyin-adapter.test.ts
- tests/v12-199-ux-batch.test.ts
- tests/v12-21-0-series-ai.test.ts
- tests/v12-220-honesty.test.ts
- tests/v12-244-series-recap.test.ts

</details>



The Director Console and Series Management system provides the high-level orchestration interface for individual projects and episodic content. It bridges the gap between low-level agent execution and the user's creative intent, managing pipeline derivation, downstream invalidation, and the automated splitting of narrative premises into structured series.

## Director Console Dashboard

The `DirectorConsole` component serves as the "cockpit" for project management. It visualizes the current state of the 8-agent pipeline and allows for manual interventions or re-runs of specific stages.

### Pipeline Stage Derivation & Invalidation
The console does not store a separate "status" field for the pipeline; instead, it dynamically derives the status of each stage by scanning the `project_assets` table for specific asset types [components/director-console.tsx:44-45]().

| Stage | Required Asset Type |
| :--- | :--- |
| **Script** | `script` |
| **Assets** | `character`, `scene` |
| **Storyboard** | `storyboard` |
| **Final** | `final_video` |

When a user triggers a "Rerun" for a specific stage via the `/api/projects/[id]/rerun` endpoint, the system performs **Downstream Invalidation**. This marks all subsequent stages as `stale`, signaling that they need to be regenerated to maintain consistency with the updated upstream data [components/director-console.tsx:142-162]().

### KPI Display & Health Tone
The dashboard displays Key Performance Indicators (KPIs) derived from `StageAsset` metadata:
*   **Progress**: Percentage of completed stages [components/director-console.tsx:63]().
*   **Shots/Clips**: Count of `storyboard` and `video` assets [components/director-console.tsx:64-65]().
*   **Health Score**: A numerical value (0-100) from the `quality_report` asset, styled using `healthTone` to indicate visual or narrative quality [components/director-console.tsx:69-73]().

### Decision Log Panel
The `DecisionLogPanel` (integrated within the console) tracks agent-level decisions and user interventions. It provides transparency into why certain assets were generated or why a specific LLM fallback was triggered.

**Sources:**
*   [components/director-console.tsx:9-103]()
*   [lib/pipeline-stages.ts:1-50]() (referenced)
*   [lib/quality-report.ts:19-19]()

---

## Series Management & Creation Wizard

Series Management extends the single-project pipeline into a multi-episode workflow. A "Series" in the database is a collection of projects linked by a common `series_id` [lib/repos/series-repo.ts:12-13]().

### AI Premise Splitting
The Series Creation Wizard uses the `splitSeriesIntoEpisodes` function to transform a high-level premise into a structured episode list. This process uses LLM orchestration to generate titles and summaries for a requested number of episodes (1–50) [app/api/series/split/route.ts:31-33]().

### Multi-Episode Consistency (Series Anchors)
To ensure characters and styles remain consistent across episodes, the system utilizes `SeriesAnchor` objects. These anchors store:
*   **Locked Characters**: Reference images and DNA for main cast [lib/repos/series-repo.ts:139]().
*   **Style Bible**: The visual theme URL shared by all episodes [lib/repos/series-repo.ts:140]().
*   **End Frames**: The last frame of the previous episode to facilitate visual continuity [lib/repos/series-repo.ts:141]().

### Batch Generation & Pool Orchestration
Series generation is handled by `runPool`, which manages concurrent execution of multiple `runCreatePipeline` instances.
*   **Queue Mode**: If `PIPELINE_QUEUE=1`, episodes are added to the `pipeline_jobs` table for asynchronous processing by the `PipelineWorker` [app/api/series/[id]/generate/route.ts:77-83]().
*   **Inline Mode**: Otherwise, it uses an in-memory pool with a concurrency limit defined by `SERIES_CONCURRENCY` [app/api/series/[id]/generate/route.ts:99-102]().

**Sources:**
*   [app/api/series/split/route.ts:14-37]()
*   [lib/repos/series-repo.ts:1-156]()
*   [app/api/series/[id]/generate/route.ts:1-128]()
*   [lib/series-ai.ts:1-30]() (referenced)

---

## Technical Data Flow: Series Creation to Export

The following diagram illustrates the flow from a single natural language premise to a finished series export.

### Natural Language to Series Entity Mapping
Title: "Premise Splitting and Series Persistence"
```mermaid
graph TD
    User["User Input: Premise + Count"] --> SplitRoute["POST /api/series/split"]
    SplitRoute --> SplitAI["splitSeriesIntoEpisodes (lib/series-ai.ts)"]
    SplitAI --> LLM["LLM (Narrative Split)"]
    LLM --> EpisodeSpecs["Array of EpisodeShellSpec"]
    
    EpisodeSpecs --> WizardUI["Wizard Preview (app/dashboard/series/new)"]
    WizardUI --> CreateRoute["POST /api/series (app/api/series/route.ts)"]
    
    subgraph "Database Space (projects table)"
        CreateRoute --> EP1["Project (series_id, ep_num=1, status='draft')"]
        CreateRoute --> EP2["Project (series_id, ep_num=2, status='draft')"]
        CreateRoute --> EPN["Project (series_id, ep_num=N, status='draft')"]
    end
    
    EP1 --> Anchor["setSeriesAnchor (lib/repos/series-repo.ts)"]
    Anchor --> AnchorTable[("series_anchors table")]
```
**Sources:**
*   [app/api/series/split/route.ts:24-33]()
*   [lib/series.ts:6-6]()
*   [lib/repos/series-repo.ts:18-38]()
*   [lib/repos/series-repo.ts:150-155]()

---

### Series Execution and Batch Export
Title: "Batch Pipeline Execution and FFmpeg Export"
```mermaid
graph TD
    BatchUI["Batch Generate Button"] --> GenRoute["POST /api/series/[id]/generate"]
    GenRoute --> LoadAnchors["getSeriesAnchor"]
    LoadAnchors --> RunPool["runPool (lib/season-orchestrator.ts)"]
    
    subgraph "Pipeline Execution"
        RunPool --> EP_Job["runCreatePipeline (lib/create-pipeline.ts)"]
        EP_Job --> AssetRepo["upsertAsset (type='final_video')"]
    end
    
    ExportUI["Export Season Button"] --> ExportRoute["POST /api/series/[id]/export"]
    ExportRoute --> Lock["acquireLock (resource-lock-repo.ts)"]
    Lock --> Concat["concatVideos (video-composer.ts)"]
    Concat --> FFmpeg["FFmpeg Process"]
    FFmpeg --> SeasonAsset["upsertAsset (type='season_video')"]
    SeasonAsset --> Release["releaseLock"]
```
**Sources:**
*   [app/api/series/[id]/generate/route.ts:52-69]()
*   [app/api/series/[id]/export/route.ts:68-98]()
*   [lib/repos/resource-lock-repo.ts:19-19]()
*   [services/video-composer.ts:89-90]() (referenced)

---

## Implementation Details

### Series Anchor Consistency Logic
In `runCreatePipeline`, the system checks if a project belongs to a series. If it does, it fetches the `SeriesAnchor` to inject character references and style settings before the `Writer` or `CharacterDesigner` agents begin work.
[lib/create-pipeline.ts:161-167]()

### Export Health Gate
Before exporting a full series, the system performs a "Health Check". If any episode has `animaticShots` (placeholder shots where AI generation failed) or a "fail" status in its `quality_report`, the export is blocked unless the user provides an `ignoreHealth` flag.
[app/api/series/[id]/export/route.ts:49-65]()

### Concurrency Protection
To prevent server exhaustion during heavy FFmpeg operations, the `series-export` process uses a database-backed CAS (Compare-And-Swap) lock. This ensures that even in multi-instance deployments, only one worker is concatenating a specific series at any given time.
[app/api/series/[id]/export/route.ts:26-31]()

**Sources:**
*   [lib/create-pipeline.ts:161-167]()
*   [app/api/series/[id]/export/route.ts:26-31]()
*   [app/api/series/[id]/export/route.ts:49-65]()
*   [lib/repos/series-repo.ts:145-148]()

---

# Page: Shot Workshop, Vision Audit & Quality Control

# Shot Workshop, Vision Audit & Quality Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/health/providers/route.ts
- [app/api/projects/[id]/heal-shots/route.ts](app/api/projects/[id]/heal-shots/route.ts)
- [app/api/projects/[id]/lipsync-align/route.ts](app/api/projects/[id]/lipsync-align/route.ts)
- [app/api/projects/[id]/publish-readiness/route.ts](app/api/projects/[id]/publish-readiness/route.ts)
- [app/api/projects/[id]/pull-sheet/import/route.ts](app/api/projects/[id]/pull-sheet/import/route.ts)
- [app/api/projects/[id]/pull-sheet/route.ts](app/api/projects/[id]/pull-sheet/route.ts)
- [app/api/projects/[id]/shot-sketch/route.ts](app/api/projects/[id]/shot-sketch/route.ts)
- components/project/lipsync-batch-panel.tsx
- components/project/pull-sheet-table.tsx
- components/project/vision-audit-tab.tsx
- lib/config.ts
- lib/gateway-budget.ts
- lib/heal-shots.ts
- lib/lipsync-plan.ts
- lib/lipsync-qc.ts
- lib/llm-client.ts
- lib/llm-health.ts
- lib/orchestrator-project-context.ts
- lib/pinyin-viseme.ts
- lib/pull-sheet-import.ts
- lib/pull-sheet-job.ts
- lib/pull-sheet.ts
- lib/quality-gate.ts
- lib/scene-split.ts
- lib/script-export.ts
- lib/shot-quality-gate.ts
- lib/storyboard-sketch.ts
- tests/scene-split.test.ts
- tests/v12-120-llm-client-health.test.ts
- tests/v12-125-heal-shots.test.ts
- tests/v12-127-gateway-budget.test.ts
- tests/v12-132-project-context.test.ts
- tests/v12-135-storyboard-sketch.test.ts
- tests/v12-136-sketch-gen.test.ts
- tests/v12-138-asset-row-compat.test.ts
- tests/v12-149-engine-weather.test.ts
- tests/v12-152-script-export.test.ts
- tests/v12-154-pull-sheet-import.test.ts
- tests/v12-61-llm-fallback-health.test.ts
- tests/v12-75-gate-config.test.ts
- tests/v12-83-vision-fallback.test.ts
- tests/v12-94-openrouter-tier.test.ts
- tests/v6-7-provider-health.test.ts
- tests/v9-4-0-quality-gate.test.ts
- tests/v9-6-1-lipsync-plan.test.ts
- tests/v9-6-3-pinyin-viseme.test.ts
- tests/v9-6-4-lipsync-gate.test.ts
- tests/v9-7-5-lipsync-qc.test.ts

</details>



The **Shot Workshop** and **Vision Audit** systems comprise the platform's "Quality Loop." This subsystem moves the generation process from a "hit-or-miss" stochastic model to a deterministic quality-assured pipeline. It includes automated VLM (Vision-Language Model) scoring, a publish readiness gate, and batch processing for high-fidelity assets like 4K re-renders and Lip-Sync.

## System Architecture: The Quality Loop

The Quality Loop bridges the gap between generated visual assets and the original script's intent. It utilizes a multi-layered verification strategy involving automated scoring, manual review (Pull Sheets), and iterative refinement.

### Code-to-System Mapping: Quality Entities

The following diagram maps high-level Quality Control concepts to their specific implementation entities in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Quality Gate"]
        B["Vision Audit"]
        C["Lip-Sync QC"]
        D["Pull Sheet"]
    end

    subgraph "Code Entity Space"
        A1["evaluateQualityGate()"]
        A2["/api/projects/[id]/publish-readiness"]
        B1["scoreShotStyle()"]
        B2["VisionAuditTab (React)"]
        C1["planLipSyncQc()"]
        C2["LipSyncBatchPanel (React)"]
        D1["buildPullSheetFromScript()"]
        D2["PullSheetTable (React)"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2
```
**Sources:** [lib/quality-gate.ts:102-108](), [lib/shot-quality-gate.ts:135-135](), [components/project/vision-audit-tab.tsx:17-17](), [components/project/pull-sheet-table.tsx:78-78](), [lib/lipsync-qc.ts:1-10]().

---

## Vision Audit & Shot Quality Gate

The Vision Audit system uses VLMs to score generated frames against three primary dimensions: photorealism, text artifacts, and anatomical quality.

### Scoring Dimensions
1.  **Photorealism (`photoreal`):** 0-100 score. 90+ indicates real photography; <40 indicates 3D/CGI/Plasticity [lib/shot-quality-gate.ts:14-14]().
2.  **Baked Text (`hasBakedText`):** Boolean check for AI-generated gibberish or unwanted captions [lib/shot-quality-gate.ts:15-15]().
3.  **Anatomical Quality (`quality`):** 0-100 score focusing on limb distortion, artifacts, and facial consistency [lib/shot-quality-gate.ts:16-16]().

### Automated Retry Logic
If a shot fails the gate, the system can automatically trigger a "rebirth" (regeneration) with a `gateFixHint`—a prompt reinforcement that specifically addresses the failure reason (e.g., adding "absolutely NO 3d render" if the photoreal score was low) [lib/shot-quality-gate.ts:89-95]().

### Vision Fallback Chain
To ensure reliability when primary VLM gateways (like OpenAI) are saturated (429 errors), the system implements a cross-gateway fallback chain:
1.  **Primary:** `OPENAI_MODEL` via `OPENAI_BASE_URL` [lib/config.ts:3-8]().
2.  **Alternative:** `OPENAI_ALT_MODELS` (same gateway, different model) [lib/config.ts:9-11]().
3.  **OpenRouter:** `qwen3-vl` or `claude-sonnet-4` [lib/shot-quality-gate.ts:117-123]().
4.  **MiniMax:** Direct `abab7-chat-preview` connection [lib/shot-quality-gate.ts:124-129]().

**Sources:** [lib/shot-quality-gate.ts:13-28](), [lib/shot-quality-gate.ts:89-95](), [lib/shot-quality-gate.ts:112-130]().

---

## Publish Readiness Gate

The `evaluateQualityGate` function serves as the final arbiter before a project can be exported or published. It aggregates signals from multiple subsystems to determine if the content meets the "Production Ready" threshold.

### Decision Logic Flow

```mermaid
flowchart TD
    Start["evaluateQualityGate()"] --> Audit["FilmAuditLike (Vision Scores)"]
    Start --> Dims["QualityDimsLike (Continuity/Face)"]
    Start --> Lip["LipSyncGateLike (Alignment)"]

    Audit --> ScoreCheck{"Avg Score < 70?"}
    ScoreCheck -- "Yes" --> Warn["Add Warn Reason"]
    
    Audit --> FailRatio{"Fail Ratio > 10%?"}
    FailRatio -- "Yes" --> Block["Add Block Reason"]

    Dims --> Overall{"Overall < 50?"}
    Overall -- "Yes" --> Block

    Lip --> SyncCheck{"Level == 'block'?"}
    SyncCheck -- "Yes" --> Warn

    Block --> Result["Level: BLOCK (ready=false)"]
    Warn --> Result2["Level: WARN (ready=true)"]
    Result2 --> Final["Final Decision"]
    Result --> Final
```

### Thresholds
| Metric | Warn Threshold | Block Threshold |
| :--- | :--- | :--- |
| Vision Avg Score | < 70 | N/A |
| Fail Ratio (Vision) | N/A | > 10% |
| Overall Quality | < 70 | < 50 |
| Consistency (Face/Light) | < 70 | N/A |

**Sources:** [lib/quality-gate.ts:50-69](), [lib/quality-gate.ts:102-108](), [lib/quality-gate.ts:185-196]().

---

## Lip-Sync Workshop & QC

The Lip-Sync system handles the generation of viseme (mouth movement) keyframes and their alignment with generated audio.

### Lip-Sync Batch Panel
Located in the `LipSyncBatchPanel` [components/project/lipsync-batch-panel.tsx:21](), this tool allows for:
1.  **Audio Synthesis:** Batch calling `POST /shot-audio` to generate TTS for all dialogue lines [components/project/lipsync-batch-panel.tsx:114-118]().
2.  **Rendering:** Iteratively calling `POST /lipsync/render` to generate video with mouth movements [components/project/lipsync-batch-panel.tsx:123-128]().
3.  **Alignment Scoring:** Using the Web Audio API to calculate a `scoreLipAudioAlignment` by comparing viseme openness vs. the RMS energy envelope of the audio [components/project/lipsync-batch-panel.tsx:41-81]().

### QC Loop
The `qcLoop` function automates the refinement of lip-syncing by running a Vision Audit on the generated mouth movements and automatically re-rendering "weak" shots (scoring < 60) for up to 2 rounds [components/project/lipsync-batch-panel.tsx:84-105]().

**Sources:** [components/project/lipsync-batch-panel.tsx:11-12](), [components/project/lipsync-batch-panel.tsx:41-81](), [components/project/lipsync-batch-panel.tsx:84-105]().

---

## Pull Sheet & Script Export

The Pull Sheet is a technical breakdown of every shot in the project, used for frame-by-frame review.

### Data Columns
The Pull Sheet (`PullSheetTable`) displays "Factory Truth" (出厂真值)—the actual parameters used during generation, rather than AI-inferred labels [components/project/pull-sheet-table.tsx:4-9]().
*   **Narrative:** Scene, Characters, Dialogue [components/project/pull-sheet-table.tsx:26-32]().
*   **Time:** Duration, Start/End Timecodes [components/project/pull-sheet-table.tsx:34-40]().
*   **Cinematography:** Shot Size, Composition, Movement, Lens [components/project/pull-sheet-table.tsx:42-49]().
*   **Audio:** Mood, Sound Design, Story Beat [components/project/pull-sheet-table.tsx:58-65]().

### Export Formats
*   **CSV:** Standard spreadsheet export for production tracking [app/api/projects/[id]/pull-sheet/route.ts:75-82]().
*   **Markdown:** A narrative-heavy script format [lib/script-export.ts:38-71]().
*   **PDF:** A print-friendly A4 script book rendered via Puppeteer, including character DNA galleries and project health diagnostics [lib/script-export.ts:74-141]().

### CSV Back-filling (回灌)
Users can export the CSV, modify narrative or cinematography fields in Excel, and re-import the file via `POST /api/projects/[id]/pull-sheet/import`. This updates the underlying `script_data` and marks affected shots for regeneration [components/project/pull-sheet-table.tsx:157-185]().

**Sources:** [components/project/pull-sheet-table.tsx:24-66](), [app/api/projects/[id]/pull-sheet/route.ts:75-151](), [lib/script-export.ts:74-141]().

---

## Gateway Budget & Health Monitoring

To prevent "Quota Exhaustion" from blocking the entire pipeline, the system tracks gateway solvency.

### Quota Awareness (`gateway-budget.ts`)
If a gateway returns a `402` (Payment Required) or `403` (Quota Exhausted) error, the `markGatewayOutOfCredits` function places that host into a 10-minute cooling-off period [lib/gateway-budget.ts:25-38](). The `filterFundedAttempts` function then strips these gateways from the LLM/Vision fallback chains, preventing repetitive 403 latency [lib/gateway-budget.ts:54-58]().

### LLM Client Integration
The `callLLMWithFallback` utility integrates both `llm-health` (for transient errors like 503/429) and `gateway-budget` (for persistent quota issues) to select the most reliable provider for quality-critical tasks [lib/llm-client.ts:95-101]().

**Sources:** [lib/gateway-budget.ts:25-38](), [lib/gateway-budget.ts:54-58](), [lib/llm-client.ts:95-101]().

---

# Page: Specialized Creation Modes

# Specialized Creation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/comic/compose/route.ts
- app/api/mv/compose/route.ts
- app/api/short-video/plan/route.ts
- app/dashboard/comic/page.tsx
- app/dashboard/mv/page.tsx
- app/dashboard/page.tsx
- app/dashboard/short-video/page.tsx
- app/dashboard/u2v/page.tsx
- app/globals.css
- components/create/language-picker.tsx
- e2e/smoke.spec.ts
- lib/mv-compose-plan.ts
- lib/short-video.ts
- lib/system-language.ts
- playwright.config.ts
- tests/v12-254-mv-real-clips.test.ts
- tests/v12-255-u2v-mv-handoff.test.ts

</details>



Wind Comic provides specialized creation workflows that extend beyond the standard 8-agent drama pipeline. These modes cater to specific formats like music videos, motion comics, and short-form social media content, utilizing unique orchestration logic and dedicated UI dashboards.

## Overview of Specialized Workflows

While the main pipeline focuses on narrative drama, these specialized modes leverage the platform's core services (FFmpeg composition, AI video engines, and asset management) through distinct entry points.

| Mode | Entry Point | Core Logic | Primary Output |
|:---|:---|:---|:---|
| **Music Video (MV)** | `/dashboard/mv` | BPM-based beat synchronization | Rhythmic video synced to audio |
| **Motion Comic** | `/dashboard/comic` | Panel segmentation + U2V handoff | Animated comic panels (Dynamic Comic) |
| **U2V (Image-to-Video)** | `/dashboard/u2v` | Direct I2V/FLF provider routing | Single video clip from image(s) |
| **Short Video Studio** | `/dashboard/short-video` | Three-Act CineSpark framework | 15s high-impact social video |

### Specialized Mode Architecture
The following diagram illustrates how specialized modes interface with the shared `video-composer` and AI service layers.

```mermaid
graph TD
    subgraph "UI Dashboards"
        MV["MvPlanPage (app/dashboard/mv/page.tsx)"]
        Comic["ComicPanelsPage (app/dashboard/comic/page.tsx)"]
        U2V["U2VPage (app/dashboard/u2v/page.tsx)"]
        Short["ShortVideoStudioPage (app/dashboard/short-video/page.tsx)"]
    end

    subgraph "Business Logic"
        MVP["planMvShots (lib/mv-plan.ts)"]
        CROP["Panel Detection (app/api/comic/panels/route.ts)"]
        CINE["compileShotToVideoPrompt (lib/short-video.ts)"]
    end

    subgraph "Shared Services"
        VC["video-composer.ts"]
        U2V_SVC["Minimax/Kling/Vidu Providers"]
        ASSET["persistAsset (lib/asset-storage.ts)"]
    end

    MV --> MVP
    MVP --> VC
    Comic --> CROP
    CROP --> U2V
    U2V --> U2V_SVC
    Short --> CINE
    CINE --> U2V_SVC
    VC --> ASSET
```
Sources: [app/dashboard/mv/page.tsx:4-11](), [app/dashboard/comic/page.tsx:4-11](), [app/dashboard/short-video/page.tsx:3-14](), [app/api/mv/compose/route.ts:2-12]()

---

## Music Video (MV) & Beat-Sync Composer
The MV mode transforms a collection of images or video clips into a beat-synced production. It uses a BPM-based planning algorithm to calculate exact shot durations.

- **Beat-Sync Planning**: Uses `planMvShots` to generate a timeline where shot transitions align with musical beats, including "chorus encryption" (higher frequency cuts during intense sections) [lib/mv-plan.ts]().
- **Composition Modes**: Supports `still` mode (Ken Burns animation on images) and `video` mode (hard-cutting existing video clips to match the beat) [app/api/mv/compose/route.ts:74-77]().
- **Handoff Mechanism**: Supports receiving clips from the U2V workflow via the `?clip=<url>` query parameter [app/dashboard/mv/page.tsx:65-74]().

For details, see [Music Video (MV) & Beat-Sync Composer (#8.1)].

Sources: [app/dashboard/mv/page.tsx:39-61](), [app/api/mv/compose/route.ts:1-12](), [lib/mv-compose-plan.ts:1-7]()

---

## Motion Comic & Image-to-Video (U2V)
This workflow automates the conversion of static comic pages into "Dynamic Comics" by segmenting panels and animating them individually.

- **Panel Segmentation**: Uses a projection method to detect bounding boxes for individual comic panels [app/dashboard/comic/page.tsx:4-11]().
- **Sharp-based Cropping**: The `/api/comic/crop` endpoint uses the `sharp` library to extract detected panels as individual assets [app/dashboard/comic/page.tsx:153-158]().
- **U2V Dashboard**: A standalone tool for single-image animation, supporting standard I2V and First-Last-Frame (FLF) interpolation for controlled movement [app/dashboard/u2v/page.tsx:26-34]().
- **Dynamic Comic Assembly**: Once panels are animated, `/api/comic/compose` performs a sequential concatenation of clips [app/api/comic/compose/route.ts:2-9]().

For details, see [Motion Comic & Image-to-Video (U2V) (#8.2)].

Sources: [app/dashboard/comic/page.tsx:19-23](), [app/dashboard/u2v/page.tsx:43-58](), [app/api/comic/compose/route.ts:1-10]()

---

## Short Video Studio & Story Intake
The **CineSpark** studio is designed for rapid 15-second high-impact video creation, following professional social media structures.

- **Three-Act Framework**: Automatically structures prompts into `HOOK`, `BODY`, and `CLIMAX` phases [app/dashboard/short-video/page.tsx:29-31]().
- **Rhythm Templates**: Provides presets (e.g., "suspense", "fast-paced") that dictate camera movement and shot density [app/dashboard/short-video/page.tsx:46-47]().
- **Structure-to-Prompt**: The `compileShotToVideoPrompt` function maps technical parameters (shot size, camera speed) into natural language prompts for AI video engines [lib/short-video.ts]().

For details, see [Short Video Studio & Story Intake (#8.3)].

Sources: [app/dashboard/short-video/page.tsx:3-14](), [app/dashboard/short-video/page.tsx:65-89](), [lib/short-video.ts]()

---

## Code Entity Mapping: Specialized Routes
The following diagram maps the specialized UI components to their respective backend API handlers and logic libraries.

```mermaid
classDiagram
    class MvPlanPage {
        +plan()
        +compose()
        +videoClips: string[]
    }
    class ComicPanelsPage {
        +detect()
        +crop()
        +composeDrama()
    }
    class ShortVideoStudioPage {
        +generate()
        +patchShot()
    }

    MvPlanPage --> mv_plan_route : POST /api/mv/plan
    MvPlanPage --> mv_compose_route : POST /api/mv/compose
    ComicPanelsPage --> comic_panels_route : POST /api/comic/panels
    ComicPanelsPage --> comic_compose_route : POST /api/comic/compose
    ShortVideoStudioPage --> short_video_route : POST /api/short-video/plan

    mv_compose_route ..> mv_compose_plan_lib : uses assignMvVideoClips
    short_video_route ..> short_video_lib : uses compileShotToVideoPrompt
```
Sources: [app/api/mv/compose/route.ts:13-18](), [app/api/comic/compose/route.ts:11-14](), [lib/mv-compose-plan.ts:32-39](), [app/dashboard/short-video/page.tsx:20-26]()

---

# Page: Music Video (MV) & Beat-Sync Composer

# Music Video (MV) & Beat-Sync Composer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/comic/compose/route.ts
- app/api/mv/compose/route.ts
- app/api/mv/plan/route.ts
- app/dashboard/comic/page.tsx
- app/dashboard/mv/page.tsx
- docs/algorithms.md
- lib/color-grade.ts
- lib/edit-rhythm.ts
- lib/mv-compose-plan.ts
- lib/mv-plan.ts
- tests/beat-detect.test.ts
- tests/v12-200-color-transition.test.ts
- tests/v12-205-visual-base.test.ts
- tests/v12-246-mv-plan-route.test.ts
- tests/v12-246-mv-plan.test.ts
- tests/v12-254-mv-real-clips.test.ts

</details>



The Music Video (MV) and Beat-Sync Composer system provides a specialized creation workflow focused on rhythmic alignment between audio and visual assets. Unlike the narrative-driven drama pipeline, this system uses deterministic signal processing and BPM-based heuristics to plan shot timings, enforce "chorus encryption" (increased cutting frequency during high-energy segments), and assemble final videos using either static frames (with Ken Burns animation) or pre-generated video clips.

## 1. MV Planning Dashboard & BPM Logic

The MV planning stage is a deterministic process that calculates a shot timeline based on musical parameters rather than narrative beats. The core logic resides in the `planMvShots` function, which translates Beats Per Minute (BPM) and desired "beats per shot" into precise second-based intervals [lib/mv-plan.ts:1-100]().

### Key Planning Features:
*   **BPM-to-Shot Translation**: Calculates beat length ($60 / BPM$) and snaps shot boundaries to the beat grid [tests/v12-246-mv-plan.test.ts:10-17]().
*   **Chorus Encryption**: If a segment is marked as `chorus`, the system automatically halves the `beatsPerShot` parameter, doubling the cutting frequency to match musical intensity [lib/mv-plan.ts:34-46](), [tests/v12-246-mv-plan.test.ts:34-46]().
*   **Honest Clipping**: The final shot in a plan is automatically clamped to the music's end duration to prevent "black frame" overhang [tests/v12-246-mv-plan.test.ts:27-32]().
*   **Fragment Protection**: Prevents "碎镜" (micro-shots) by merging trailing fragments shorter than `minShotSec` into the preceding shot [tests/v12-246-mv-plan.test.ts:53-57]().

### Natural Language to Code Entity Space: Planning
| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **BPM Calculation** | `planMvShots` | [lib/mv-plan.ts:7-10]() |
| **Section Detection** | `sectionAt` | [lib/mv-plan.ts:71-86]() |
| **Plan Summary** | `summarizeMvPlan` | [lib/mv-plan.ts:88-100]() |
| **API Endpoint** | `POST /api/mv/plan` | [app/api/mv/plan/route.ts:1-60]() |

## 2. MV Composition Pipeline

The composition pipeline transforms a planned timeline into a rendered video file. It supports two distinct modes: `still` (image-based) and `video` (clip-based) [app/api/mv/compose/route.ts:74-77]().

### Composition Modes
1.  **Still Mode**: Takes a list of `imageUrls`. For each shot in the plan, it assigns an image (looping if images < shots) and generates a Ken Burns effect (zoom-in, zoom-out, or pan) using `stillFrameToVideo` [lib/mv-compose-plan.ts:41-53](), [app/api/mv/compose/route.ts:121-142]().
2.  **Video Mode**: Takes a list of `videoClips`. The `assignMvVideoClips` function maps these to the timeline, and the composer performs "design duration clipping" (硬切) to snap the source video to the exact beat-synced duration [lib/mv-compose-plan.ts:26-39](), [app/api/mv/compose/route.ts:111-120]().

### MV Composition Data Flow
The diagram below illustrates the flow from musical parameters and assets to the final rendered MV.

```mermaid
graph TD
    subgraph "Input Space"
        BPM["BPM / Duration"]
        Assets["imageUrls OR videoClips"]
        BGM["musicUrl"]
    end

    subgraph "Logic Space (lib/mv-plan.ts)"
        Plan["planMvShots()"]
        Enc["Chorus Encryption Logic"]
    end

    subgraph "Mapping Space (lib/mv-compose-plan.ts)"
        MapS["assignMvClips (Still)"]
        MapV["assignMvVideoClips (Video)"]
    end

    subgraph "Execution Space (services/video-composer.ts)"
        FF["stillFrameToVideo (Ken Burns)"]
        CV["composeVideo (Concat + BGM)"]
    end

    BPM --> Plan
    Plan --> Enc
    Enc --> MapS
    Enc --> MapV
    Assets --> MapS
    Assets --> MapV
    MapS --> FF
    FF --> CV
    MapV --> CV
    BGM --> CV
    CV --> Result["finalVideoUrl"]
```
**Sources**: [app/api/mv/compose/route.ts:1-160](), [lib/mv-compose-plan.ts:1-54](), [lib/mv-plan.ts:1-100]()

## 3. Beat-Sync & Rhythmic Editing Algorithms

The system employs deterministic heuristics for rhythmic editing, ensuring that cuts feel intentional and aligned with the audio energy.

### Beat Snapping (`snapDurationsToBeatsClamped`)
This algorithm takes existing shot durations and "snaps" the out-points to the nearest detected beat within a `BEAT_SNAP_WINDOW_S` (default 150ms) [lib/beat-detect.ts:17-18](). It follows a "tighten only" policy: it will shorten a shot to hit a beat but never extend it beyond the available source material [tests/beat-detect.test.ts:101-110]().

### Emotion-Based Pacing (`applyEmotionPacing`)
Used in the advanced editing pipeline, this modulates shot duration based on `tensionLevel` and `emotionTemperature` [lib/edit-rhythm.ts:144-176]():
*   **High Tension**: Compresses shots (up to 0.6x) for rapid-fire cutting [lib/edit-rhythm.ts:165]().
*   **Emotional Peaks**: Forces full duration ("breathing") to let the moment land [lib/edit-rhythm.ts:164]().
*   **Dialogue Protection**: Shots with `hasDialogue: true` are never compressed to preserve audio sync [lib/edit-rhythm.ts:163]().

### Transition Selection (`selectTransitions`)
Instead of uniform dissolves, the system selects transitions based on the relationship between adjacent shots [lib/edit-rhythm.ts:74-132]():
*   **Tension Rise**: Uses `cut` for impact [lib/edit-rhythm.ts:114]().
*   **Tension Fall**: Uses `dissolve` for a soft exit [lib/edit-rhythm.ts:115]().
*   **Key Shots/Reversals**: Uses `fade` for narrative weight [lib/edit-rhythm.ts:107-113]().

### Color Grading & Genre Tuning
The `buildColorGradeFilter` function applies unified FFmpeg `eq` filters to harmonize clips from different AI engines (e.g., Kling vs. MiniMax) [lib/color-grade.ts:1-42]().

| Genre | Contrast | Saturation | Gamma | Mood |
| :--- | :--- | :--- | :--- | :--- |
| `suspense` | 1.08 | 1.02 | 1.06 | Cold, desaturated, dark |
| `sweet` | 1.03 | 1.15 | 0.94 | Bright, warm, high saturation |
| `epic` | 1.10 | 1.20 | 0.97 | High contrast, intense colors |

**Sources**: [lib/edit-rhythm.ts:1-177](), [lib/color-grade.ts:1-43](), [lib/beat-detect.ts:1-117](), [tests/beat-detect.test.ts:1-177]()

## 4. UI Implementation: The Honest Dashboard

The MV Planning Dashboard (`app/dashboard/mv/page.tsx`) implements an "Honest UI" philosophy, clearly distinguishing between the planned timeline and the actual rendered results.

*   **Parameter Snapshots**: When a user clicks "Plan," the system takes a snapshot of the current BPM and duration. The "Compose" step uses this snapshot even if the user changes the live inputs, preventing "ghost" mismatches where the rendered video doesn't match the displayed timeline [app/dashboard/mv/page.tsx:59-61](), [app/dashboard/mv/page.tsx:145-152]().
*   **Duration Validation**: If the rendered MV is significantly shorter than the planned music duration (due to insufficient source clips), the UI displays a warning instead of a generic "Success" message [app/dashboard/mv/page.tsx:56](), [tests/v12-254-mv-real-clips.test.ts:62-66]().
*   **Music Dropped State**: If a provided BGM file is invalid or too large, the system renders the video without audio and provides an "Honest Warning" (`musicDropped`) to the user [app/dashboard/mv/page.tsx:161-162]().

### Code Mapping: UI Components
```mermaid
classDiagram
    class MvPlanPage {
        +state shots: MvShot[]
        +state plannedParams: Snapshot
        +plan() Calls /api/mv/plan
        +compose() Calls /api/mv/compose
        +uploadImages() Asset ingress
    }
    class MvShot {
        +index: number
        +startSec: number
        +endSec: number
        +section: string
        +onBeat: boolean
    }
    MvPlanPage --> MvShot : visualizes
```
**Sources**: [app/dashboard/mv/page.tsx:1-173](), [tests/v12-254-mv-real-clips.test.ts:44-50]()

---

# Page: Motion Comic & Image-to-Video (U2V)

# Motion Comic & Image-to-Video (U2V)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/comic/compose/route.ts
- app/api/comic/panels/route.ts
- app/api/mv/compose/route.ts
- app/api/u2v-flf/route.ts
- app/api/u2v/route.ts
- app/dashboard/comic/page.tsx
- app/dashboard/mv/page.tsx
- app/dashboard/u2v/page.tsx
- lib/comic-panels-extract.ts
- lib/comic-panels.ts
- lib/mv-compose-plan.ts
- lib/prompt-templates.ts
- lib/video-transcode.ts
- tests/u2v-validation.test.ts
- tests/v12-141-camera-select.test.ts
- tests/v12-247-comic-extract.test.ts
- tests/v12-247-comic-panels-route.test.ts
- tests/v12-254-mv-real-clips.test.ts
- tests/v12-255-u2v-mv-handoff.test.ts
- tests/v2-14-camera-presets.test.ts
- tests/v2-14-u2v-flf-integration.test.ts
- tests/v2-16-plan-gate-matrix.test.ts
- tests/v2-16-video-transcode.test.ts

</details>



This page details the specialized creation modes for transforming static images into dynamic video content. It covers the **Comic Panel Segmentation** system (which breaks down comic pages into individual shots) and the **U2V (Image-to-Video) Dashboard**, which facilitates high-quality motion generation using multi-engine routing and First-Last-Frame (FLF) interpolation.

## Purpose and Scope

The Motion Comic and U2V subsystems bridge the gap between static graphic assets and cinematic video. 
- **Comic Pipeline**: Automates the extraction of panels from manga/comics using projection-based segmentation, followed by high-fidelity cropping.
- **U2V Dashboard**: A standalone tool for generating video from images, supporting various durations (5s to 15s) and camera controls.
- **Handoff Logic**: A seamless data flow that allows users to segment a comic, animate each panel via U2V, and re-assemble them into a "Motion Comic" drama.

---

## Comic Panel Segmentation

The segmentation system utilizes a **Projection Method** to detect panel boundaries. This is highly effective for vertical-scroll (webtoons) and regular grid layouts.

### 1. Implementation: Projection Method
The system analyzes pixel density across the X and Y axes to identify "gutters" (empty space between panels).
- **Density Extraction**: `extractComicDensity` uses `sharp` to calculate row and column density [lib/comic-panels-extract.ts:10-40]().
- **Panel Detection**: `detectComicPanels` identifies continuous bands of high density separated by low-density gutters [lib/comic-panels-extract.ts:47-54]().
- **Constraints**: Projection detection is optimized for rectangular grids. Inconsistent or "bleeding" panels may trigger a hint suggesting manual adjustment [app/api/comic/panels/route.ts:61-64]().

### 2. Panel Cropping with Sharp
Once boundaries are identified, the system performs lossless cropping to prepare assets for the U2V engine.
- **Route**: `POST /api/comic/crop` handles the physical extraction of sub-images [app/dashboard/comic/page.tsx:159-163]().
- **Processing**: Uses the `sharp` library to crop based on the coordinates (`x, y, w, h`) returned by the detection phase [app/dashboard/comic/page.tsx:19-20]().

### Data Flow: Comic to Video
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        User["User Uploads Comic Page"]
        Preview["Visual Overlay of Panels"]
    end

    subgraph "Code Entity Space"
        RoutePanels["POST /api/comic/panels"]
        DetectFunc["detectComicPanels()"]
        SharpLib["Sharp Library (Density Analysis)"]
        RouteCrop["POST /api/comic/crop"]
        U2VHandoff["/dashboard/u2v?image=URL"]
    end

    User --> RoutePanels
    RoutePanels --> DetectFunc
    DetectFunc --> SharpLib
    SharpLib --> Preview
    Preview --> RouteCrop
    RouteCrop --> U2VHandoff
```
**Sources:** [app/api/comic/panels/route.ts:20-65](), [lib/comic-panels-extract.ts:10-54](), [app/dashboard/comic/page.tsx:154-167]()

---

## Image-to-Video (U2V) Dashboard

The U2V dashboard (`/dashboard/u2v`) serves as a high-level orchestrator for various video generation engines.

### 1. Multi-Engine Duration Routing
The system automatically selects the best AI engine based on the requested duration and user subscription tier.

| Duration | Primary Engine | Fallback Engine | Required Tier |
| :--- | :--- | :--- | :--- |
| 5s / 6s | Minimax-I2V-01 | N/A | Free |
| 10s | Kling Master | Minimax-I2V-01 (6s) | Creator |
| 15s | Vidu Q3 Pro | Kling Master (10s) | Pro |

- **Logic**: Implemented in `routeVideoByDuration` [app/api/u2v/route.ts:43-98]().
- **Plan Gates**: Tiered access is enforced via `requiredTierForVideoDuration` [app/api/u2v/route.ts:148-155]().

### 2. First-Last-Frame (FLF) Interpolation
FLF mode allows users to specify both a starting image and an ending image, forcing the AI to interpolate the motion between them.
- **Endpoint**: `POST /api/u2v-flf` [app/dashboard/u2v/page.tsx:163-171]().
- **Logic**: Used for precise control over scene transitions, ensuring the video ends exactly on a specific frame [app/dashboard/u2v/page.tsx:58-59]().

### 3. Camera Language & Presets
Users can apply `cameraPreset` IDs to influence the motion (e.g., Zoom In, Pan Left, Crane Shot) [app/dashboard/u2v/page.tsx:49-50](). These presets are injected into the prompt via `enhanceU2VPrompt` [app/api/u2v/route.ts:164-165]().

**Sources:** [app/api/u2v/route.ts:37-98](), [app/dashboard/u2v/page.tsx:26-34](), [app/api/u2v/route.ts:148-155]()

---

## Motion Comic Assembly (Handoff)

The transition from individual animated panels to a full motion comic drama involves a specialized "handoff" and concatenation workflow.

### 1. The Handoff Mechanism
After a panel is animated in the U2V tool, users can "Join MV Fragment," which passes the video URL back to the assembly dashboard using URL parameters [app/dashboard/u2v/page.tsx:63-73]().

### 2. Sequential Concatenation
Unlike the Music Video (MV) mode which uses "Hard Cuts" based on BPM, the Motion Comic assembly uses `concatVideosSimple`.
- **Logic**: Each panel's video clip is played in full, following the reading order of the original comic [app/api/comic/compose/route.ts:8-9]().
- **Constraints**: Clips must generally share the same encoding and resolution (typically ensured by using the same U2V provider) to prevent concatenation errors [app/api/comic/compose/route.ts:84-93]().

### System Entity Mapping
```mermaid
graph LR
    subgraph "User Interaction"
        U2V_UI["U2V Dashboard UI"]
        Comic_UI["Comic Panel UI"]
    end

    subgraph "API & Service Layer"
        U2V_Route["/api/u2v"]
        FLF_Route["/api/u2v-flf"]
        Comic_Compose["/api/comic/compose"]
        Composer["video-composer.ts"]
    end

    subgraph "External Providers"
        Minimax["MinimaxService"]
        Kling["KlingService"]
        Vidu["ViduService"]
    end

    Comic_UI -- "Crop URLs" --> U2V_UI
    U2V_UI --> U2V_Route
    U2V_UI --> FLF_Route
    U2V_Route --> Minimax
    U2V_Route --> Kling
    FLF_Route --> Vidu
    U2V_Route -- "Video URL" --> Comic_Compose
    Comic_Compose --> Composer
```

**Sources:** [app/api/comic/compose/route.ts:1-10](), [app/dashboard/u2v/page.tsx:63-73](), [app/api/u2v/route.ts:43-98]()

---

## Safety and Budget Guardrails

To prevent abuse and manage costs associated with high-priced video models (Kling/Vidu), the U2V system implements several layers of protection:
- **Budget Enforcer**: `assertBudget` calculates the `pendingCostCny` based on duration before calling external APIs [app/api/u2v/route.ts:141-144]().
- **SSRF & Asset Persistence**: All input images are passed through `persistAsset`, which includes `safeFetch` to prevent Server-Side Request Forgery [app/api/comic/panels/route.ts:32-43]().
- **Concurrency Lock**: An `inFlight` Set tracks active renders per user to prevent CPU/Memory exhaustion from rapid tab-clicking [app/api/mv/compose/route.ts:41-41](), [app/api/comic/compose/route.ts:25-25]().

**Sources:** [app/api/u2v/route.ts:141-144](), [app/api/comic/panels/route.ts:32-43](), [app/api/mv/compose/route.ts:41-41]()

---

# Page: Short Video Studio & Story Intake

# Short Video Studio & Story Intake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/edit-intent/parse/route.ts
- app/api/short-video/plan/route.ts
- app/api/story-intake/analyze/route.ts
- app/dashboard/edit-chat/page.tsx
- app/dashboard/page.tsx
- app/dashboard/short-video/page.tsx
- app/dashboard/story-intake/page.tsx
- app/globals.css
- components/create/language-picker.tsx
- e2e/smoke.spec.ts
- lib/edit-intent-execute.ts
- lib/edit-intent.ts
- lib/short-video.ts
- lib/story-analyze.ts
- lib/system-language.ts
- playwright.config.ts
- tests/v12-194-story-analyze.test.ts
- tests/v12-248-edit-intent.test.ts
- tests/v12-251-edit-intent-execute.test.ts
- tests/v12-3-3-publish-adapters.test.ts

</details>



This section covers the specialized creation workflows and natural language editing interfaces designed for rapid content production and adaptation. It details the **CineSpark 15s** short video engine, the **Story Intake** pipeline for long-form novel decomposition, and the **Edit-Chat** intent-based editing system.

## 1. CineSpark Short Video Studio (15s)

The CineSpark studio is a structured "cockpit" designed to transform a single idea into a 15-second high-impact short video using a Three-Act framework. Unlike the main drama pipeline, it prioritizes deterministic rhythm and camera control over complex narrative branching.

### Implementation & Framework
The studio utilizes a structural logic defined in `lib/short-video.ts` where durations, shot sizes, and camera moves are governed by templates rather than LLM randomness [app/dashboard/short-video/page.tsx:12-14](). The LLM's role is restricted to generating visual content descriptions and specific AI prompts based on these constraints [app/dashboard/short-video/page.tsx:12-14]().

- **Three-Act Structure**: Videos are divided into `HOOK`, `BODY`, and `CLIMAX` phases [app/dashboard/short-video/page.tsx:28-30]().
- **Rhythm Templates**: Users select from predefined templates (e.g., "suspense") which dictate the pacing and shot density [app/dashboard/short-video/page.tsx:46-47]().
- **Prompt Compilation**: The `compileShotToVideoPrompt` function dynamically re-compiles AI prompts when a user modifies structural UI elements like shot size or camera movement [app/dashboard/short-video/page.tsx:66-89]().

### Technical Data Flow: CineSpark Plan Generation
The generation process flows from a user idea to a structured `ShortVideoPlan`.

| Component | Responsibility |
| :--- | :--- |
| `POST /api/short-video/plan` | Orchestrates the LLM call to generate frame content within act constraints [app/dashboard/short-video/page.tsx:52-59](). |
| `lib/short-video.ts` | Provides `RHYTHM_TEMPLATES`, `CAMERA_MOVE_VOCAB`, and structural validation [app/dashboard/short-video/page.tsx:20-26](). |
| `patchShot` | Client-side function that updates specific shots and triggers `compileShotToVideoPrompt` [app/dashboard/short-video/page.tsx:66-89](). |
| `previewShot` | Calls `/api/preview-shot` to generate a low-res visual reference for a specific frame [app/dashboard/short-video/page.tsx:101-119](). |

**Sources:** [app/dashboard/short-video/page.tsx:4-14](), [app/dashboard/short-video/page.tsx:66-89](), [app/dashboard/short-video/page.tsx:123-137]()

---

## 2. Story Intake & Long-Form Decomposition

The Story Intake tool facilitates the transition from long-form text (novels/scripts) to episodic video projects. It includes automated splitting, narrative mode selection, and an "AI Book Reader" for character/setting extraction.

### Episodic Splitting & Narration
- **Episode Splitting**: `splitIntoEpisodes` (in `lib/story-intake`) uses character count targets and semantic boundaries to chunk text [app/dashboard/story-intake/page.tsx:51-55]().
- **Narration Modes**: Supports different narrative styles (e.g., "dialogue-heavy") which apply specific LLM directives during the creation phase [app/dashboard/story-intake/page.tsx:62-65]().
- **Season Batching**: The `SeasonBatchPlan` allows users to queue multiple episodes for sequential processing, persisting state in `localStorage` to survive page refreshes [app/dashboard/story-intake/page.tsx:30-41]().

### AI Book Reader (Analysis)
For long texts (>500 characters), the system provides an analysis tool that samples the text (beginning, middle, and end) to extract:
1. **Characters**: Names, roles, traits, and relationships [app/dashboard/story-intake/page.tsx:138-142]().
2. **Settings**: Key terms and world-building definitions [app/dashboard/story-intake/page.tsx:143-148]().
3. **Highlights**: High-impact scenes and their narrative purpose [app/dashboard/story-intake/page.tsx:149-154]().

### Story Intake Entity Mapping
Title: "Story Intake Code-to-System Mapping"
```mermaid
graph TD
    UI["StoryIntakePage (React)"] -- "calls" --> API_ANALYZE["/api/story-intake/analyze"]
    UI -- "uses" --> LIB_INTAKE["lib/story-intake.ts"]
    
    subgraph "Logic Layer"
        LIB_INTAKE -- "splitIntoEpisodes()" --> EP_LIST["Episode[]"]
        LIB_INTAKE -- "buildSeasonBatch()" --> BATCH["SeasonBatchPlan"]
    end
    
    subgraph "Persistence"
        BATCH -- "localStorage.setItem" --> STORAGE["qfmj-season-batch"]
    end
    
    subgraph "Downstream"
        UI -- "sessionStorage" --> CREATE_PAGE["/dashboard/create"]
    end
```
**Sources:** [app/dashboard/story-intake/page.tsx:5-8](), [app/dashboard/story-intake/page.tsx:51-65](), [app/dashboard/story-intake/page.tsx:135-156]()

---

## 3. Edit-Chat: Natural Language Editing

The Edit-Chat interface allows users to modify existing video projects using natural language commands. It maps linguistic intents to existing orchestration endpoints like `recompose` or `regenerate-shot`.

### Intent Parsing Logic
The `parseEditIntent` function in `lib/edit-intent.ts` uses a deterministic rule-based layer (regex) to extract specific operations [lib/edit-intent.ts:79-87]().

- **Clause Splitting**: Commands are split by punctuation to isolate the scope of verbs and negations [lib/edit-intent.ts:65-67]().
- **Negation Guard**: The system checks if negation words (e.g., "don't", "don't delete") appear before the verb to prevent accidental destructive actions [lib/edit-intent.ts:70-76]().
- **Shot Extraction**: `extractShotNumbers` identifies specific indices like "Shot 3" or "2nd frame" [lib/edit-intent.ts:35-49]().

### Execution Mapping (`ExecutionPlan`)
The system distinguishes between "Compositional" edits and "Generative" edits:

| Intent Type | Mapping | Behavior |
| :--- | :--- | :--- |
| **Compositional** | `recompose` endpoint | Changes aspect ratio, caption styles, or platform safety zones without re-generating AI assets [lib/edit-intent-execute.ts:16-22](). |
| **Destructive** | `dropShot` / `regenVoiceover` | Marked as destructive; requires two-step confirmation [lib/edit-intent-execute.ts:31-32](). |
| **Generative** | `regenShot` | Redirects to the Shot Workshop for budget-intensive re-generation [lib/edit-intent-execute.ts:28-30](). |

### Edit-Chat Safety & Execution Workflow
Title: "Edit-Intent Safety Lifecycle"
```mermaid
graph LR
    USER["User Text Input"] -- "POST /api/edit-intent/parse" --> PARSER["parseEditIntent()"]
    PARSER -- "returns EditOp[]" --> PLANNER["planExecution()"]
    
    subgraph "Safety Checks"
        PLANNER -- "check destructive" --> IS_DEST["destructive: boolean"]
        IS_DEST -- "if true" --> ARM["Armed State (UI Red)"]
        ARM -- "User Second Click" --> EXECUTE["POST /api/projects/[id]/recompose"]
    end
    
    subgraph "Cooldown Mechanism"
        EXECUTE -- "prevents double-click" --> COOLDOWN["setCooldown(true)"]
    end
```
**Sources:** [lib/edit-intent.ts:8-17](), [lib/edit-intent.ts:108-116](), [lib/edit-intent-execute.ts:4-12](), [app/dashboard/edit-chat/page.tsx:48-52](), [app/dashboard/edit-chat/page.tsx:115-126]()

### Key Files
- `lib/edit-intent.ts`: Core regex-based natural language parser [lib/edit-intent.ts:1-158]().
- `lib/edit-intent-execute.ts`: Logic for mapping intents to API payloads [lib/edit-intent-execute.ts:1-64]().
- `app/dashboard/edit-chat/page.tsx`: The "Edit-Chat" UI with safety confirmation logic [app/dashboard/edit-chat/page.tsx:1-164]().
- `app/dashboard/short-video/page.tsx`: CineSpark studio implementation [app/dashboard/short-video/page.tsx:1-166]().
- `app/dashboard/story-intake/page.tsx`: Novel decomposition and batching UI [app/dashboard/story-intake/page.tsx:1-165]().

---

# Page: Distribution & Publishing

# Distribution & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/cron/run-scheduled-publishes/route.ts
- [app/api/projects/[id]/covers/choose/route.ts](app/api/projects/[id]/covers/choose/route.ts)
- [app/api/projects/[id]/publish/route.ts](app/api/projects/[id]/publish/route.ts)
- [app/api/series/[id]/drama-package/route.ts](app/api/series/[id]/drama-package/route.ts)
- app/dashboard/usage/page.tsx
- components/project/distribution-panel.tsx
- components/project/drama-package-button.tsx
- db/schema.pg.sql
- docs/stage22-distribution-plan.md
- hooks/use-locale.ts
- lib/cover-title-burn.ts
- lib/create-pipeline.ts
- lib/db.ts
- lib/drama-package.ts
- lib/i18n.ts
- lib/publish-adapters/douyin.ts
- lib/publish-adapters/index.ts
- lib/publish-adapters/types.ts
- lib/publish-adapters/youtube.ts
- lib/repos/project-repo.ts
- services/cover-title-service.ts
- tests/v12-186-i18n-locale.test.ts
- tests/v12-189-douyin-adapter.test.ts
- tests/v12-209-i18n-batch.test.ts
- tests/v12-213-4k-koru.test.ts
- tests/v12-3-2-cover-title.test.ts
- tests/v5-0-i18n.test.ts

</details>



The Distribution & Publishing system handles the "last mile" of the video production lifecycle, transforming generated assets into platform-ready packages and facilitating automated or manual distribution to social media and drama platforms.

## Overview

The pipeline transitions from a creative "Production Layer" to a "Monetization/Distribution Layer." It consolidates fragmented assets (videos, AI-generated covers, and LLM-written copy) into unified bundles.

### System Architecture: From Production to Post

```mermaid
graph TD
    subgraph "Production Space"
        A["final_video (MP4)"]
        B["cover-candidates (Images)"]
        C["distribution-copy (LLM)"]
    end

    subgraph "Code Entity Space"
        D["buildPublishPackage"]
        E["PublishAdapter Interface"]
        F["publish_records Table"]
    end

    A & B & C --> D
    D --> E
    E --> G["YouTube (API)"]
    E --> H["Douyin (Manual/API)"]
    E --> I["TikTok (Manual)"]
    G & H & I --> F
```
Sources: [docs/stage22-distribution-plan.md:44-55](), [lib/publish-adapters/types.ts:1-20]()

## Publish Adapters & Platform Distribution

The system uses a strategy pattern via the `PublishAdapter` interface to handle the diverse requirements of different platforms. Due to varying API availability, the system implements **Honest Downgrade**: platforms without public "Post" APIs (like many Chinese domestic platforms) provide a "Ready-to-post bundle" with manual instructions instead of faking a successful upload.

### Key Features
*   **YouTube Adapter**: Supports resumable uploads via the YouTube Data API [lib/publish-adapters/youtube.ts:1-50]().
*   **Douyin Adapter**: Implements a two-step process: `upload_video` followed by `create_video` [lib/publish-adapters/douyin.ts:61-81]().
*   **Quality Gate Enforcement**: The `evaluateQualityGate` check is upgraded from advisory to a "Hard Block" during the publish action. If a video has a `block` level score (e.g., severe lip-sync failure), the publish action returns a `422 Unprocessable Entity` [docs/stage22-distribution-plan.md:51-54]().
*   **Scheduled Publishing**: A cron-triggered worker [app/api/cron/run-scheduled-publishes/route.ts:1-20]() processes entries in the `scheduled_publishes` table.

For details, see [Publish Adapters & Platform Distribution](#9.1).

Sources: [lib/publish-adapters/douyin.ts:1-90](), [docs/stage22-distribution-plan.md:34-40](), [app/api/projects/[id]/publish/route.ts:1-50]()

## Drama Package & International Export

For professional "Short Drama" (短剧) distribution, the system aggregates multiple episodes into a standardized **Drama Package**. This is specifically optimized for TikTok Drama Center and Douyin.

### Package Components
| Component | Implementation | Role |
| :--- | :--- | :--- |
| **Asset Aggregation** | `GET /api/series/[id]/drama-package` | Collects all episode URLs and metadata [components/project/drama-package-button.tsx:45-55](). |
| **Pricing Logic** | `DramaPricing` | Suggests "Free" vs "Unlock" tiers based on episode sequence [components/project/drama-package-button.tsx:15-20](). |
| **AIGC Compliance** | `aiAck` flag | Mandatory user declaration of AI usage before export [components/project/drama-package-button.tsx:32-41](). |
| **Cover Burning** | `burnCoverTitle` | Server-side FFmpeg burning of titles onto covers with CJK font safety [services/cover-title-service.ts:1-40](). |

The system supports 6 locales (`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `ru`) for international export, with automated fallback to English for unsupported languages [lib/i18n.ts:3-10]().

For details, see [Drama Package & International Export](#9.2).

Sources: [components/project/drama-package-button.tsx:1-153](), [lib/i18n.ts:1-100](), [lib/cover-title-burn.ts:1-50]()

## Ad Factory & Commercial Compliance

The **Ad Workshop** generates high-conversion hooks and A/B variants for commercial distribution. It ensures that output meets platform-specific compliance standards.

### Compliance & Safety
*   **AIGC Declaration**: Automated injection of `aigc_info` into platform metadata (e.g., Douyin's `created_by_ai: true`) to comply with deep synthesis regulations [lib/publish-adapters/douyin.ts:74-76]().
*   **Sanitization**: The `sanitizeAdCopy` utility removes prohibited keywords and ensures commercial copy adheres to platform guidelines.
*   **Budget Guardrails**: Real-time tracking of generation costs per provider to prevent "budget bankruptcy" during large-scale ad variant production [app/dashboard/usage/page.tsx:15-40]().

```mermaid
graph LR
    subgraph "Natural Language"
        A["Ad Copy Idea"]
        B["Target Platform"]
    end

    subgraph "Code Entities"
        C["AdWorkshop Component"]
        D["sanitizeAdCopy()"]
        E["buildPublishPackage()"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F["Ready-to-Post Bundle"]
```

For details, see [Ad Factory & Commercial Compliance](#9.3).

Sources: [app/dashboard/usage/page.tsx:1-150](), [lib/publish-package.ts:1-40](), [lib/publish-adapters/douyin.ts:71-81]()

---

# Page: Publish Adapters & Platform Distribution

# Publish Adapters & Platform Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/cron/run-scheduled-publishes/route.ts
- [app/api/projects/[id]/covers/choose/route.ts](app/api/projects/[id]/covers/choose/route.ts)
- [app/api/projects/[id]/export-platform/route.ts](app/api/projects/[id]/export-platform/route.ts)
- [app/api/projects/[id]/hook-ideas/route.ts](app/api/projects/[id]/hook-ideas/route.ts)
- [app/api/projects/[id]/publish-copy/route.ts](app/api/projects/[id]/publish-copy/route.ts)
- [app/api/projects/[id]/publish-package/route.ts](app/api/projects/[id]/publish-package/route.ts)
- [app/api/projects/[id]/publish/route.ts](app/api/projects/[id]/publish/route.ts)
- components/project/distribution-panel.tsx
- db/schema.pg.sql
- docs/stage22-distribution-plan.md
- e2e/publish-package.spec.ts
- lib/cover-title-burn.ts
- lib/create-pipeline.ts
- lib/db.ts
- lib/distribution.ts
- lib/publish-adapters/index.ts
- lib/publish-adapters/manual.ts
- lib/publish-adapters/types.ts
- lib/publish-adapters/youtube.ts
- lib/publish-copy.ts
- lib/publish-package.ts
- lib/remote-media.ts
- lib/repos/project-repo.ts
- services/cover-title-service.ts
- tests/v12-114-cover-chain.test.ts
- tests/v12-189-douyin-adapter.test.ts
- tests/v12-3-0-publish-package.test.ts
- tests/v12-3-2-cover-title.test.ts
- tests/v12-3-4-tiktok-remote-media.test.ts
- tests/v12-84-publish-copy.test.ts
- tests/v12-86-hook-ideas.test.ts
- tests/v12-99-copy-matrix.test.ts
- tests/v9-1-distribution.test.ts

</details>



The **Platform Distribution** system (Phase 22) bridges the gap between video production and monetization. It transforms generated assets into platform-specific "Publish Packages" and manages the distribution lifecycle through a unified adapter interface. The system prioritizes "Honest Downgrade" (诚实降级)—providing manual upload bundles for platforms without public APIs while supporting full automation for platforms like YouTube.

## 1. Distribution Architecture

The distribution flow consolidates marketing copy, platform-specific video encodes, and burnt-in covers into a single `publish-package`.

### Data Flow Diagram: From Assets to Distribution
```mermaid
graph TD
    subgraph "Asset Store (project_assets)"
        V["final_video"]
        C["chosen-cover / cover-candidates"]
        D["distribution (PlatformPack)"]
        A["publish_copy (Ad Compliance)"]
    end

    subgraph "Processing Logic"
        PP["buildPublishPackage (lib/publish-package.ts)"]
        EP["exportForPlatform (services/video-export-service.ts)"]
        CTB["burnCoverTitle (lib/cover-title-burn.ts)"]
    end

    subgraph "Publish Handlers"
        PA["PublishAdapter Interface"]
        YT["YouTubeAdapter (API Upload)"]
        DY["DouyinAdapter (Two-Step)"]
        MA["ManualAdapter (Zip/Copy)"]
    end

    V & C & D & A --> PP
    PP --> PA
    PA --> YT
    PA --> DY
    PA --> MA
    
    EP -- "Re-encode & Subtitles" --> V
    CTB -- "Safe-zone Title" --> C
```
**Sources:** [docs/stage22-distribution-plan.md:44-69](), [app/api/projects/[id]/publish-package/route.ts:2-9]()

## 2. The PublishAdapter Interface

The system uses a strategy pattern to handle diverse platform requirements. All adapters must implement the `PublishAdapter` interface defined in `lib/publish-adapters/types.ts`.

### Key Implementation Modes
1.  **API Mode (`api`)**: Full automation via OAuth/API keys (e.g., YouTube Data API).
2.  **Manual Mode (`manual`)**: Provides a "Ready-to-post" bundle (video + copy + instructions) when no public API is available or configured.

### Adapter Selection Logic
The `getPublishAdapter` function determines the handler based on platform ID and environment configuration:
-   **YouTube**: Uses `createYouTubeAdapter` with resumable upload support.
-   **Douyin**: Uses `createDouyinAdapter`, which supports a two-step flow (upload then publish) if tokens are present.
-   **Fallback**: Defaults to `createManualAdapter`.

**Sources:** [lib/publish-adapters/index.ts:21-26](), [lib/publish-adapters/types.ts:1-20](), [docs/stage22-distribution-plan.md:61-64]()

## 3. Platform-Specific Implementation

### YouTube Resumable Upload
The YouTube adapter consumes `YOUTUBE_CLIENT_ID` and `YOUTUBE_CLIENT_SECRET` (BYO - Bring Your Own key). It implements a resumable upload protocol to handle large 4K video files reliably.

### Douyin Two-Step Upload
For Douyin, the system handles the specific metadata requirements (titles, hashtags, and mention logic) and supports direct API publishing if the user has provided an open platform token.

### Manual Fallback & Bundle Generation
When a platform is in manual mode, the `publish-package` route [app/api/projects/[id]/publish-package/route.ts:23-88]() aggregates:
-   **Marketing Pack**: Titles, tags, and descriptions clamped to platform limits [lib/distribution.ts:106-132]().
-   **Platform Encode**: Triggers `exportForPlatform` to generate 9:16 or 16:9 versions with burnt-in platform-specific subtitles [app/api/projects/[id]/export-platform/route.ts:106-119]().
-   **Cover Chain**: Resolves the best available cover (Chosen > AnyText > Candidate) [app/api/projects/[id]/publish-package/route.ts:52-57]().

**Sources:** [lib/publish-package.ts:12-56](), [lib/distribution.ts:29-37](), [docs/stage22-distribution-plan.md:36-38]()

## 4. Quality Gate & Pre-Publish Checks

Before a project can be published via `POST /api/projects/[id]/publish`, it must pass a "Hard Gate."

| Check Type | Logic | Failure Action |
| :--- | :--- | :--- |
| **Auth Guard** | `requireProjectAccess(request, id, 'edit')` | 401/403 |
| **Plan Gate** | Checks if user tier is `creator` or higher | 402 Payment Required |
| **Quality Gate** | `evaluateQualityGate` (Vision Audit) | 422 Blocked (if "block" level) |
| **Ad Compliance** | `sanitizeAdCopy` (Legal/Compliance) | Auto-strips prohibited terms |

**Sources:** [docs/stage22-distribution-plan.md:50-54](), [app/api/projects/[id]/publish/route.ts:10-50](), [lib/publish-copy.ts:101-118]()

## 5. Scheduled Publishing

The system supports delayed distribution via the `scheduled_publishes` table.

### Execution Flow
1.  **Scheduling**: User selects a `scheduledAt` time in the `DistributionPanel`.
2.  **Record Creation**: The publish route inserts a record into `publish_records` with status `scheduled`.
3.  **Cron Trigger**: A background worker (via `/api/cron/run-scheduled-publishes`) ticks every minute.
4.  **Dispatch**: The worker fetches due records and calls `adapter.upload(pkg)`.

**Sources:** [lib/db.ts:117-118](), [components/project/distribution-panel.tsx:75-80](), [docs/stage22-distribution-plan.md:61-63]()

## 6. Distribution Panel UI

The `DistributionPanel` [components/project/distribution-panel.tsx:22]() provides the primary interface for creators to manage multi-platform releases.

### UI to Code Mapping
```mermaid
graph LR
    subgraph "Frontend: DistributionPanel.tsx"
        B1["Generate Pack Button"]
        B2["Publish/Upload Button"]
        S1["Platform Chips"]
        T1["Copy Text Icons"]
    end

    subgraph "Backend: API Routes"
        R1["/api/projects/[id]/distribution (POST)"]
        R2["/api/projects/[id]/publish (POST)"]
        R3["/api/projects/[id]/publish-package (GET)"]
    end

    subgraph "Core Entities"
        L1["buildDistributionPrompt (lib/distribution.ts)"]
        L2["getPublishAdapter (lib/publish-adapters/index.ts)"]
        L3["publish_records (DB Table)"]
    end

    B1 --> R1
    R1 --> L1
    B2 --> R2
    R2 --> L2
    R2 --> L3
    S1 --> R3
```

**Sources:** [components/project/distribution-panel.tsx:112-160](), [lib/distribution.ts:61-88](), [lib/db.ts:110-116]()

---

# Page: Drama Package & International Export

# Drama Package & International Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/covers/choose/route.ts](app/api/projects/[id]/covers/choose/route.ts)
- [app/api/projects/[id]/localize/route.ts](app/api/projects/[id]/localize/route.ts)
- [app/api/projects/[id]/recompose/route.ts](app/api/projects/[id]/recompose/route.ts)
- [app/api/series/[id]/drama-package/route.ts](app/api/series/[id]/drama-package/route.ts)
- app/dashboard/usage/page.tsx
- components/project/drama-package-button.tsx
- docs/stage22-distribution-plan.md
- hooks/use-locale.ts
- lib/ass-karaoke.ts
- lib/caption-style.ts
- lib/cover-title-burn.ts
- lib/drama-package.ts
- lib/end-card.ts
- lib/i18n.ts
- lib/publish-adapters/douyin.ts
- services/cover-title-service.ts
- tests/v12-117-karaoke-wrap.test.ts
- tests/v12-186-i18n-locale.test.ts
- tests/v12-187-localize.test.ts
- tests/v12-209-i18n-batch.test.ts
- tests/v12-213-4k-koru.test.ts
- tests/v12-3-2-cover-title.test.ts
- tests/v12-51-end-card-auto.test.ts
- tests/v12-54-ass-karaoke.test.ts
- tests/v12-68-karaoke-tts-align.test.ts
- tests/v12-79-safe-area.test.ts
- tests/v5-0-i18n.test.ts

</details>



The **Drama Package** system and **International Export** infrastructure provide the final "last-mile" bridge between generated content and global distribution platforms such as TikTok Drama Center, Douyin, and YouTube. This system handles multi-episode asset aggregation, automated pricing logic, AIGC compliance, and a localized UI/UX for 6 global locales.

## System Architecture & Data Flow

The distribution pipeline transforms raw project assets (video, scripts, covers) into platform-specific "ready-to-post" bundles.

### High-Level Distribution Flow

The following diagram illustrates the transition from internal `Project` entities to external `DramaPackage` and `PublishPackage` formats.

**Diagram: Distribution Logic Flow**
```mermaid
graph TD
    subgraph "Internal State"
        A["SeriesEntity"] -- "Aggregation" --> B["Episode List"]
        C["ProjectEntity"] -- "Single Export" --> D["Final Video"]
    end

    subgraph "Package Engines"
        B -- "lib/drama-package.ts" --> E["DramaPackage (JSON)"]
        D -- "lib/publish-package.ts" --> F["PublishPackage (Bundle)"]
    end

    subgraph "Distribution Targets"
        E -- "Manual Upload" --> G["TikTok Drama Center"]
        F -- "API Adapter" --> H["YouTube / Douyin API"]
        F -- "Manual" --> I["Direct Download (ZIP/JSON)"]
    end

    E -- "AIGC Declaration" --> J["Compliance Metadata"]
    F -- "Cover Title Burning" --> K["Burned Cover Asset"]
```
**Sources:** [lib/drama-package.ts:21-55](), [docs/stage22-distribution-plan.md:44-48](), [lib/publish-adapters/douyin.ts:1-8]()

---

## Drama Package System (出海打包)

The Drama Package system is specifically designed for "Drama Center" style platforms (e.g., TikTok Drama Center) where content is delivered as episodic series rather than individual videos.

### Episode Aggregation & Pricing
The `buildDramaPackage` function [lib/drama-package.ts:21-55]() aggregates episodes and applies pricing suggestions based on industry standards.

*   **Pricing Logic:** Defined in `suggestPricing` [lib/drama-package.ts:12-19](). By default, the first 3 episodes are set to `free` for user acquisition. Subsequent episodes are priced in `coins` based on duration:
    *   $\ge 120s$: 60 coins.
    *   $\ge 60s$: 45 coins.
    *   $< 60s$: 30 coins.
*   **Asset Bundling:** Includes episode titles, video URLs, total duration, and a structured `uploadGuide` [lib/drama-package.ts:48-53]().

### AIGC Compliance Declaration
To meet global regulatory requirements (e.g., CAC in China, TikTok AI labeling), the package includes a mandatory `aigcInfo` field [lib/drama-package.ts:40-47]().
*   **Mandatory Flag:** `generatedByAI: true` is hardcoded into every package.
*   **Ack Gate:** The UI requires users to check an `aiAck` box before the package can be generated [components/project/drama-package-button.tsx:71-74]().

**Sources:** [lib/drama-package.ts:1-56](), [components/project/drama-package-button.tsx:41-45]()

---

## International Export & Post-Production

The export system handles localized rendering, including subtitle burning and cover generation.

### Cover Title Burning
The system uses `ffmpeg` to burn localized titles onto generated covers, ensuring text is placed within platform "safe zones."

| Feature | Implementation Detail |
| :--- | :--- |
| **Safe Zone** | Titles are placed at ~4.5% of height, centered horizontally [docs/stage22-distribution-plan.md:56-59](). |
| **CJK Support** | Uses `coverFontCandidates` to detect system fonts (macOS/Linux) to avoid "tofu" squares [docs/stage22-distribution-plan.md:57](). |
| **Fallback** | If fonts are missing, the system performs an "honest downgrade," returning the original image without text [docs/stage22-distribution-plan.md:57](). |

### Karaoke Subtitles (ASS)
For high-engagement short videos, the system generates word-level "karaoke" (扫光) subtitles.

*   **Timing:** TTS providers usually return line-level timing. `tokenizeForKaraoke` [lib/ass-karaoke.ts:46-60]() splits text into tokens (CJK characters or ASCII words), and `buildKaraokeLineText` [lib/ass-karaoke.ts:90-109]() distributes duration across tokens.
*   **Wrapping:** `wrapKaraokeTokens` [lib/ass-karaoke.ts:74-86]() implements an "equilibrium" wrap that breaks long lines into two balanced rows, weighted by punctuation.
*   **Styling:** Controlled via `buildCaptionForceStyle` [lib/caption-style.ts:18-36]().
    *   `social`: Large, bold, with a semi-transparent backbox (`BorderStyle=4`).
    *   `clean`: Standard white text with black outline.

**Sources:** [lib/ass-karaoke.ts:1-161](), [lib/caption-style.ts:1-55](), [docs/stage22-distribution-plan.md:56-60]()

---

## i18n Infrastructure

Wind Comic supports 6 locales: `zh-CN`, `zh-TW`, `en`, `ja`, `ko`, and `ru` [lib/i18n.ts:3]().

### Locale Resolution Logic
The system resolves the user's locale using a multi-tier strategy:
1.  **Explicit Override:** User-selected language in settings.
2.  **Request Header:** `resolveLocaleFromHeader` parses `Accept-Language` and picks the highest-q supported locale [tests/v5-0-i18n.test.ts:73-78]().
3.  **Fallback:** If no match is found, it defaults to `en` for non-Chinese users (v12.186+) or `zh-CN` as the ultimate baseline [tests/v5-0-i18n.test.ts:79-86]().

### Implementation Entities
**Diagram: i18n Code Space**
```mermaid
classDiagram
    class i18n_ts {
        +Locale Locale
        +Translations Translations
        +getTranslations(loc)
        +normalizeLocale(input)
        +t(loc, path)
    }
    class useLocale_hook {
        +t(path)
        +locale Locale
    }
    class API_Routes {
        +resolveLocaleFromHeader(req)
    }

    useLocale_hook --> i18n_ts : "Consumes"
    API_Routes --> i18n_ts : "Uses"
```
**Sources:** [lib/i18n.ts:1-241](), [tests/v5-0-i18n.test.ts:1-107](), [hooks/use-locale.ts]()

---

## Platform Adapters & Publishing

The system follows a "BYO" (Bring Your Own) key philosophy for platform publishing.

### Adapter Architecture
The `PublishAdapter` interface defines how the system interacts with external APIs.

*   **YouTube Adapter:** Implements resumable uploads via the YouTube Data API [docs/stage22-distribution-plan.md:62]().
*   **Douyin Adapter:** Handles a two-step process:
    1.  `upload_video`: Multipart upload of raw bytes [lib/publish-adapters/douyin.ts:61-70]().
    2.  `create_video`: Metadata attachment with mandatory `aigc_info` [lib/publish-adapters/douyin.ts:71-81]().
*   **Honest Downgrade:** If credentials (`DOUYIN_ACCESS_TOKEN`) are missing, the adapter returns `manual` status with instructions for the user to upload the generated bundle manually [lib/publish-adapters/douyin.ts:46-47]().

### Publish Readiness Gate
Before publishing, the system executes `evaluateQualityGate` [docs/stage22-distribution-plan.md:15](). If the score is too low or vision audit fails, the publishing action is blocked (422 error) [docs/stage22-distribution-plan.md:51]().

**Sources:** [lib/publish-adapters/douyin.ts:1-91](), [docs/stage22-distribution-plan.md:34-40](), [docs/stage22-distribution-plan.md:50-55]()

---

# Page: Ad Factory & Commercial Compliance

# Ad Factory & Commercial Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/ad-workshop/route.ts](app/api/projects/[id]/ad-workshop/route.ts)
- [app/api/projects/[id]/hook-ideas/route.ts](app/api/projects/[id]/hook-ideas/route.ts)
- [app/api/projects/[id]/publish-copy/route.ts](app/api/projects/[id]/publish-copy/route.ts)
- [app/api/series/[id]/cover/route.ts](app/api/series/[id]/cover/route.ts)
- [app/api/series/[id]/route.ts](app/api/series/[id]/route.ts)
- app/api/series/route.ts
- app/api/series/split/route.ts
- app/dashboard/series/new/page.tsx
- app/dashboard/series/page.tsx
- components/director-console.tsx
- components/project/decision-log-panel.tsx
- docs/ad-factory-playbook.md
- lib/ad-compliance.ts
- lib/publish-copy.ts
- lib/repos/series-repo.ts
- lib/series-ai.ts
- lib/series.ts
- tests/v12-100-workshop-button.test.tsx
- tests/v12-112-compliance-extra.test.ts
- tests/v12-118-en-ad.test.ts
- tests/v12-17-0-series.test.ts
- tests/v12-199-ux-batch.test.ts
- tests/v12-21-0-series-ai.test.ts
- tests/v12-65-ad-compliance.test.ts
- tests/v12-84-publish-copy.test.ts
- tests/v12-86-hook-ideas.test.ts
- tests/v12-99-copy-matrix.test.ts

</details>



The Ad Factory is a specialized post-production and compliance subsystem designed to transform raw cinematic projects into platform-ready commercial assets. It automates the generation of A/B variants, marketing hooks, and social media copy while enforcing strict legal compliance (e.g., Chinese Advertising Law) through automated sanitization.

## 1. The Ad Workshop (One-Click Workflow)

The Ad Workshop (`ad-workshop`) is a high-level orchestrator that consolidates multiple downstream API calls into a single transaction for commercial creators [app/api/projects/[id]/ad-workshop/route.ts:10-21](). It automates the transition from a finished video to a distributed ad package.

### Workflow Orchestration
The workshop executes four primary steps in sequence:
1.  **Hook Generation**: Calls `/api/projects/[id]/hook-ideas` to generate 5 attention-grabbing hooks [app/api/projects/[id]/ad-workshop/route.ts:45-51]().
2.  **Recomposition**: Triggers the `recompose` engine to burn karaoke subtitles, apply platform safe zones (e.g., Douyin/TikTok UI overlays), and generate A/B variants using different hooks [app/api/projects/[id]/ad-workshop/route.ts:53-66]().
3.  **Publish Copy**: Generates titles, hashtags, and cover text via `/api/projects/[id]/publish-copy` [app/api/projects/[id]/ad-workshop/route.ts:68-72]().
4.  **Packaging**: Aggregates all assets into a final distribution bundle via `publish-package` [app/api/projects/[id]/ad-workshop/route.ts:74-80]().

### Data Flow: Natural Language to Commercial Asset
This diagram maps the transition from a user's brief to the technical entities produced by the Ad Workshop.

Title: Ad Workshop Entity Mapping
```mermaid
graph TD
    UserBrief["User Brief (idea)"] -- "POST /api/create-stream" --> ProjectRow["Project (lib/repos/project-repo.ts)"]
    ProjectRow -- "POST /ad-workshop" --> HookIdeas["Hook Ideas (lib/publish-copy.ts:73-80)"]
    HookIdeas -- "Variant Injection" --> RecomposePlan["Recompose Plan (app/api/projects/[id]/recompose)"]
    RecomposePlan -- "FFmpeg Render" --> VideoVariants["Video Variants (S3/Local Storage)"]
    VideoVariants -- "Compliance Check" --> FinalPackage["Publish Package (app/api/projects/[id]/publish-package)"]

    subgraph "Compliance Logic"
        sanitizeAdCopy["sanitizeAdCopy (lib/ad-compliance.ts:137-146)"]
        checkAdCompliance["checkAdCompliance (lib/ad-compliance.ts:122-134)"]
    end

    FinalPackage -.-> sanitizeAdCopy
```
**Sources:** [app/api/projects/[id]/ad-workshop/route.ts:10-84](), [lib/ad-compliance.ts:122-146](), [docs/ad-factory-playbook.md:3-40]()

---

## 2. Commercial Compliance & Sanitization

To prevent legal risks and platform rejection, the system implements a strict sanitization layer (`lib/ad-compliance.ts`) targeting "Absolute Terms" (e.g., "Best," "No. 1") and false promises [lib/ad-compliance.ts:2-9]().

### Key Compliance Functions
*   **`checkAdCompliance(text)`**: Scans text against a compiled rule set and returns a list of `ComplianceHit` objects containing the offending word, category, and suggested replacement [lib/ad-compliance.ts:122-134]().
*   **`sanitizeAdCopy(text)`**: Automatically replaces prohibited terms with safe alternatives (e.g., "Best" → "Excellent") while maintaining natural language flow [lib/ad-compliance.ts:137-146]().
*   **`sanitizeScriptDialogues(shots)`**: Performs in-place modification of script dialogues for an entire project [lib/ad-compliance.ts:149-160]().

### Rule Categories
| Category | Prohibited Examples | Safe Replacements |
| :--- | :--- | :--- |
| **Absolute Terms** | 最好用, 第一品牌, 顶级 | 很好用, 人气品牌, 高端 |
| **Extreme Promises** | 100%有效, 立竿见影 | 高效, 见效快 |
| **Medical Redlines** | 根治, 治愈, 消炎 | 改善, 呵护, 舒缓 |
| **English Redlines** | Miracle, #1, Risk-free | Remarkable, Top-rated, Easy to try |

**Sources:** [lib/ad-compliance.ts:23-59](), [lib/ad-compliance.ts:149-160]()

---

## 3. Publish Copy & Hook Generation

The `lib/publish-copy.ts` module manages the generation of platform-specific metadata and "Hook" cards.

### Hook Generation (`buildHookIdeasPrompt`)
The system generates 5 types of hooks based on a "Pain Point Question / Counter-Intuitive Statement / Numerical Benefit" formula [lib/publish-copy.ts:70-80](). Hooks are strictly limited to 14 characters to ensure they fit within the video card UI [lib/publish-copy.ts:71-72]().

### Copy Matrix (`buildCopyMatrixPrompt`)
For advanced performance marketing, the system generates a matrix of 20+ variants [lib/publish-copy.ts:30-37]():
*   **Short**: 8 information flow titles (≤20 chars) [lib/publish-copy.ts:34]().
*   **Medium**: 8 title+body pairs (≤60 chars) [lib/publish-copy.ts:35]().
*   **Long**: 4 "Little Red Book" style first-person reviews (≤300 chars) [lib/publish-copy.ts:36]().

**Sources:** [lib/publish-copy.ts:30-48](), [lib/publish-copy.ts:70-98]()

---

## 4. Multi-Episode Series Consistency

Commercial content often spans multiple episodes. The `lib/series.ts` and `lib/repos/series-repo.ts` modules ensure visual and narrative consistency across a "Season."

### Anchor Inheritance
When a series is created via `POST /api/series`, a project can be designated as the **Anchor Project** [app/api/series/route.ts:57-65](). Subsequent episodes inherit the following consistency assets:
*   **Style Bible**: `style_id` [lib/series.ts:36]().
*   **Character DNA**: `primary_character_ref` and `locked_characters` [lib/series.ts:37-38]().
*   **Technical Specs**: Video aspect ratio [lib/series.ts:35]().

Title: Series Consistency Architecture
```mermaid
graph LR
    subgraph "Anchor Episode (Ep 1)"
        A_Proj["Project Row"]
        A_DNA["Character DNA"]
        A_Style["Style Bible"]
    end

    subgraph "Series Planning (lib/series.ts)"
        buildSeriesPlan["buildSeriesPlan()"]
        deriveSeriesId["deriveSeriesId()"]
    end

    subgraph "Generated Episodes (Ep 2..N)"
        E_Spec["EpisodeShellSpec"]
        E_Proj["Project Row (Inherited DNA)"]
    end

    A_Proj --> deriveSeriesId
    deriveSeriesId --> buildSeriesPlan
    A_DNA -- "Inherit" --> buildSeriesPlan
    A_Style -- "Inherit" --> buildSeriesPlan
    buildSeriesPlan --> E_Spec
    E_Spec -- "insertEpisodeProject" --> E_Proj
```
**Sources:** [lib/series.ts:56-78](), [app/api/series/route.ts:65-85](), [lib/repos/series-repo.ts:18-38]()

---

## 5. Ad Factory Playbook (Operational Logic)

The `docs/ad-factory-playbook.md` defines the "Best Practice" pipeline for commercial production:

1.  **Brief Construction**: Must include keywords like "E-commerce Ad" to trigger the `modern realism` and `photoreal` anchors [docs/ad-factory-playbook.md:9-20]().
2.  **Visual Guardrails**: Automated VLM (Vision Language Model) gates score every generated frame. A `healthScore` ≥70 is required for automated publishing [docs/ad-factory-playbook.md:50]().
3.  **Variant Selection**: The UI allows creators to choose the "Winner" from A/B variants generated by the workshop [components/director-console.tsx:79-103](). Choosing a variant updates the `finalVideoUrl` for the main project [components/director-console.tsx:91-95]().

**Sources:** [docs/ad-factory-playbook.md:7-40](), [components/director-console.tsx:105-136]()

---

# Page: Infrastructure & Security

# Infrastructure & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/dependabot.yml
- .github/workflows/ci.yml
- app/api/api-status/route.ts
- app/api/auth/lib.ts
- app/api/comic/crop/route.ts
- [app/api/projects/[id]/health/route.ts](app/api/projects/[id]/health/route.ts)
- [app/api/series/[id]/health/route.ts](app/api/series/[id]/health/route.ts)
- app/api/serve-file/route.ts
- app/api/tools/url-to-brief/route.ts
- components/create/engine-weather.tsx
- e2e/publish.spec.ts
- lib/asset-storage.ts
- lib/comic-crop.ts
- lib/consumer-gate/baseline.ts
- lib/engine-capability-notes.ts
- lib/film-health-io.ts
- lib/film-health.ts
- lib/plan-gate.ts
- lib/ssrf-guard.ts
- package-lock.json
- scripts/license-check.mjs
- services/voice-clone.service.ts
- tests/plan-gate.test.ts
- tests/v12-153-film-health.test.ts
- tests/v12-161-weather-pulse.test.ts
- tests/v12-216-capability-notes.test.ts
- tests/v12-219-secret-hardening.test.ts
- tests/v12-235-ssrf-redirect.test.ts
- tests/v12-239-recheck5.test.ts

</details>



This section covers the foundational layers of the Wind Comic platform, focusing on how the system ensures data integrity, protects against common web vulnerabilities (like SSRF and IDOR), manages user access through a multi-tier subscription model, and maintains system health via real-time observability and CI/CD governance.

### System Security & Identity Diagram

The following diagram illustrates the relationship between security entities, such as JWT secrets, SSRF guards, and the file signing system.

```mermaid
graph TD
    subgraph "Auth & Identity"
        A["JWT_SECRET"] -- "signs" --> B["signToken"]
        B -- "extracts" --> C["getUserFromRequest"]
        C -- "validates" --> D["checkPlan"]
    end

    subgraph "Asset Protection"
        E["serve-file API"] -- "calls" --> F["verifyServeFileSig"]
        E -- "calls" --> G["safeFetch"]
        G -- "validates" --> H["isBlockedIp"]
        G -- "validates" --> I["normalizeHost"]
    end

    subgraph "Storage Entities"
        J["persistAsset"] -- "hashes" --> K["SHA-256 Key"]
        K -- "resolves" --> L["resolveByKey"]
    end

    D -- "Gatekeeper" --> E
    C -- "Identity Context" --> E
```
**Sources:** [app/api/auth/lib.ts:49-80](), [lib/ssrf-guard.ts:27-71](), [lib/asset-storage.ts:140-143](), [lib/plan-gate.ts:43-69]().

---

### 1. Authentication, Authorization & Plan Gates
Wind Comic uses a JWT-based session management system. It employs a **dual-read strategy** for authentication, prioritizing `Authorization: Bearer` headers while falling back to `HttpOnly` cookies for compatibility with SSE (Server-Sent Events) [app/api/auth/lib.ts:121-137]().

To prevent security regressions, the system implements **Secret Hardening**:
*   **Weak Secret Blacklist**: A set of known placeholder secrets (e.g., `change_me_...`) is checked at runtime [app/api/auth/lib.ts:16-32]().
*   **Fail-Fast Mechanism**: In `production` environments, the system will refuse to start if the `JWT_SECRET` is missing or matches a weak entry [app/api/auth/lib.ts:53-63]().
*   **Subscription Tiers**: A 4-tier system (`free`, `creator`, `pro`, `enterprise`) gates features like 4K exports and long-duration video generation [lib/plan-gate.ts:22-30](), [lib/plan-gate.ts:102-114]().

For details, see [Authentication, Authorization & Plan Gates](#10.1).

---

### 2. Asset Storage & SSRF Protection
The platform uses a **Content-Addressable Storage (CAS)** system. Every generated asset (image, video, or audio) is hashed using SHA-256 to create a unique, immutable key [lib/asset-storage.ts:85-87]().

Security for external resource fetching is managed by `safeFetch`, which provides:
*   **SSRF Guard**: A two-layer defense that validates IP literals (blocking `127.0.0.1`, `169.254.169.254`, etc.) and performs DNS-layer resolution to prevent DNS rebinding attacks [lib/ssrf-guard.ts:14-22]().
*   **Redirect Chain Validation**: Each hop in a redirect chain is re-verified against the blocklist [app/api/serve-file/route.ts:65-67]().
*   **File Signing**: Access to local paths via the `serve-file` API requires an HMAC signature (`sig`) to prevent IDOR (Insecure Direct Object Reference) and path traversal [app/api/serve-file/route.ts:115-119]().

For details, see [Asset Storage & SSRF Protection](#10.2).

---

### 3. Observability & CI/CD Governance
Wind Comic monitors provider health and infrastructure integrity through several specialized tools:
*   **Engine Weather (引擎天气)**: A real-time dashboard component that displays the health of AI providers (Minimax, Kling, Midjourney) based on recent failure rates and quota alerts [app/api/api-status/route.ts:21-41](), [components/create/engine-weather.tsx:25-45]().
*   **Film Health**: FFprobe-based diagnostics to detect corrupted video frames or audio sync issues.
*   **Consumer Gate**: A baseline snapshot system in CI that prevents new bypasses of security guards [lib/consumer-gate/baseline.ts:1-10]().
*   **CI/CD Pipeline**: Automated checks for type safety, unit tests, E2E smoke tests (Playwright), and license compliance [ .github/workflows/ci.yml:16-79]().

For details, see [Observability, Health Monitoring & CI/CD](#10.3).

---

### Infrastructure Code Map

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `getUserFromRequest` | [app/api/auth/lib.ts:125-137]() | Extracts user identity from headers/cookies. |
| `safeFetch` | [lib/ssrf-guard.ts:175-200]() | Securely fetches remote assets with IP/DNS checks. |
| `persistAsset` | [lib/asset-storage.ts:140-209]() | Downloads and hashes assets for local persistence. |
| `checkPlan` | [lib/plan-gate.ts:43-69]() | Validates user tier against feature requirements. |
| `verifyServeFileSig` | [lib/serve-file-sign.ts:1-20]() | Verifies HMAC signatures for local file access. |
| `listActiveQuotaAlerts`| [app/api/api-status/route.ts:11-18]() | Queries the DB for active provider outages. |

**Sources:** [app/api/auth/lib.ts:125](), [lib/ssrf-guard.ts:175](), [lib/asset-storage.ts:140](), [lib/plan-gate.ts:43](), [app/api/api-status/route.ts:11]().

---

# Page: Authentication, Authorization & Plan Gates

# Authentication, Authorization & Plan Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/dependabot.yml
- .github/workflows/ci.yml
- app/api/admin/api-usage/route.ts
- app/api/auth/lib.ts
- app/api/auth/login/route.ts
- app/api/auth/logout/route.ts
- app/api/auth/register/route.ts
- app/api/generations/route.ts
- app/api/team/allocations/route.ts
- app/api/team/consume/route.ts
- app/api/team/invite/accept/route.ts
- app/api/team/invite/route.ts
- app/api/team/lib.ts
- app/api/tools/url-to-brief/route.ts
- app/api/waitlist/route.ts
- components/auth-provider.tsx
- components/dashboard/api-quota-banner.tsx
- e2e/publish.spec.ts
- lib/api-usage-tracker.ts
- lib/consumer-gate/baseline.ts
- lib/plan-gate.ts
- lib/prompt-filter.ts
- lib/rate-limit.ts
- lib/waitlist.ts
- package-lock.json
- scripts/license-check.mjs
- tests/auth-cookie.test.ts
- tests/invite-codes.test.ts
- tests/plan-gate.test.ts
- tests/rate-limit.test.ts
- tests/v12-219-secret-hardening.test.ts
- tests/v2-17-api-status-route.test.ts
- tests/v2-17-api-usage-tracker.test.ts

</details>



This page details the security and monetization infrastructure of Wind Comic, covering session management, subscription-based feature gating, rate limiting, and the team/invite system.

## 1. Authentication & Session Management

Wind Comic uses a JWT-based authentication system with a **dual-read strategy** to support both traditional API clients and browser-based security.

### 1.1 JWT & Secret Hardening
The system implements strict "fail-fast" logic for JWT secrets to prevent misconfiguration in production environments.

*   **Weak Secret Blacklist**: A set of known placeholder strings (e.g., `change_me_...` from `.env.example`) is maintained. If `NODE_ENV=production` and `JWT_SECRET` matches a blacklisted value, the process terminates immediately `[app/api/auth/lib.ts:16-32]()`.
*   **Dynamic Development Secret**: In non-production environments, if no secret is provided, a process-level random 32-byte hex string is generated. This ensures that even in dev mode, tokens cannot be forged by outside parties knowing a default value `[app/api/auth/lib.ts:75-79]()`.
*   **Payload Structure**: Tokens contain the user ID (`sub`) and the user's system `role` `[app/api/auth/lib.ts:82-85]()`.

### 1.2 Dual-Read Strategy
To mitigate XSS risks while maintaining backward compatibility for API tools, the system employs a dual-track strategy in `getUserFromRequest` `[app/api/auth/lib.ts:125-137]()`:
1.  **Authorization Header**: Checks for `Bearer <token>`. This is prioritized for explicit intent (e.g., E2E testing or CLI tools).
2.  **HttpOnly Cookie**: Checks for the `qfmj-session` cookie. This cookie is set with `SameSite=Lax` and `HttpOnly` flags to prevent client-side script access `[app/api/auth/lib.ts:101-107]()`.

### 1.3 Authentication Data Flow
The following diagram illustrates the token issuance and verification flow.

**Diagram: Authentication Flow**
```mermaid
sequenceDiagram
    participant C as Client (Browser/Postman)
    participant L as LoginRoute [app/api/auth/login/route.ts]
    participant LIB as AuthLib [app/api/auth/lib.ts]
    participant DB as Database [lib/db.ts]

    C->>L: POST /api/auth/login {email, password}
    L->>DB: findUserByEmail(email)
    DB-->>L: user_record
    L->>L: bcrypt.compareSync(password, hash)
    L->>LIB: signToken(user)
    LIB-->>L: jwt_string
    L->>L: sessionCookieHeader(jwt_string)
    L-->>C: 200 OK + {token} + Set-Cookie: qfmj-session
```
Sources: `[app/api/auth/lib.ts:87-137]()`, `[app/api/auth/login/route.ts:7-43]()`.

---

## 2. Subscription System & Plan Gates

Wind Comic implements a 4-tier subscription model to control access to high-cost AI features.

### 2.1 Subscription Tiers
Tiers are linear and hierarchical `[lib/plan-gate.ts:22]()`:
*   **Free**: Basic access, limited video duration.
*   **Creator**: Higher resolution, standard video duration.
*   **Pro**: 4K export, extended video duration (15s+).
*   **Enterprise**: Maximum limits and team features.

### 2.2 Plan Gate Middleware
The `checkPlan` function is the primary gatekeeper for protected routes. It resolves the user's current tier from the database and compares it against the `minTier` required for the resource `[lib/plan-gate.ts:43-69]()`.

| Feature Type | Constraint | Required Tier |
| :--- | :--- | :--- |
| Video Duration | $\le$ 6s | Free |
| Video Duration | 10s | Creator |
| Video Duration | 15s+ | Pro |
| Export Resolution | 720p | Free |
| Export Resolution | 1080p | Creator |
| Export Resolution | 2160p (4K) | Pro |

Sources: `[lib/plan-gate.ts:99-114]()`.

### 2.3 Production Safety (PLAN_GATE_DISABLED)
A `PLAN_GATE_DISABLED=1` environment variable exists for local development/testing. However, the system includes a hard-coded safety check: if `NODE_ENV=production`, this flag is **force-ignored** to prevent accidental exposure of paid features `[lib/plan-gate.ts:56-62]()`.

---

## 3. Security & Rate Limiting

### 3.1 Rate Limit Strategy
The system uses a multi-layered rate limiter defined in `lib/rate-limit.ts` to prevent brute-force attacks and resource exhaustion.

*   **Registration Gate**: Limited to 10 attempts per IP per hour `[app/api/auth/register/route.ts:40-41]()`.
*   **Login Protection**: Employs a dual-bucket strategy `[app/api/auth/login/route.ts:18-20]()`:
    1.  **IP+Email Bucket**: 10 attempts per 15 minutes (prevents targeted account cracking).
    2.  **Global IP Bucket**: 50 attempts per 15 minutes (prevents credential stuffing/spraying).

### 3.2 Beta Invite System
During beta phases, the `isInviteRequired()` gate is active. Registration is blocked unless a valid code is provided and consumed via a database transaction `[app/api/auth/register/route.ts:50-61]()`. This uses `consumeInviteCodeTx` to ensure the code is marked as used only if the user creation succeeds `[app/api/auth/register/route.ts:81-88]()`.

---

## 4. Implementation Mapping

This diagram maps natural language security concepts to specific code entities within the infrastructure.

**Diagram: Code Entity Mapping**
```mermaid
graph TD
    subgraph "Auth & Session"
        A1["JWT Verification"] --> B1["getUserFromRequest (app/api/auth/lib.ts)"]
        A2["Token Issuance"] --> B2["signToken (app/api/auth/lib.ts)"]
        A3["Cookie Management"] --> B3["SESSION_COOKIE (app/api/auth/lib.ts)"]
    end

    subgraph "Monetization Gates"
        C1["Feature Gating"] --> D1["checkPlan (lib/plan-gate.ts)"]
        C2["Tier Logic"] --> D2["tierRank (lib/plan-gate.ts)"]
        C3["Rejection Response"] --> D3["planRejection (lib/plan-gate.ts)"]
    end

    subgraph "Traffic Control"
        E1["Brute Force Shield"] --> F1["rateLimit (lib/rate-limit.ts)"]
        E2["Invite Validation"] --> F2["consumeInviteCodeTx (lib/repos/invite-repo.ts)"]
    end

    B1 --> D1
    F1 --> B2
```
Sources: `[app/api/auth/lib.ts:1-158]()`, `[lib/plan-gate.ts:1-115]()`, `[lib/rate-limit.ts:1-20]()`.

## 5. CI/CD Security Gates
The codebase includes automated security checks in `.github/workflows/ci.yml`:
*   **Audit Gate**: Blocks builds on `high` or `critical` NPM vulnerabilities `[.github/workflows/ci.yml:66-67]()`.
*   **License Gate**: Prevents the introduction of copyleft (GPL/LGPL) dependencies via `scripts/license-check.mjs` `[.github/workflows/ci.yml:71-72]()`.
*   **Consumer Gate**: A specialized script (`scripts/consumer-gate.mjs`) ensures that internal security guards (like `safeFetch` for SSRF protection) are not bypassed in new code `[.github/workflows/ci.yml:77-78]()`. It uses a baseline snapshot to manage technical debt while blocking new violations `[lib/consumer-gate/baseline.ts:9-12]()`.

Sources: `[.github/workflows/ci.yml:48-79]()`, `[lib/consumer-gate/baseline.ts:1-98]()`.

---

# Page: Asset Storage & SSRF Protection

# Asset Storage & SSRF Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- app/api/comic/crop/route.ts
- [app/api/mock-assets/[...path]/route.ts](app/api/mock-assets/[...path]/route.ts)
- app/api/serve-file/route.ts
- lib/asset-storage.ts
- lib/comic-crop.ts
- lib/lipsync-providers/local-2d.ts
- lib/media-persist.ts
- lib/plugin-chain-mode.ts
- lib/ssrf-guard.ts
- lib/storage.ts
- scripts/s3-smoke.mjs
- services/voice-clone.service.ts
- tests/storage.test.ts
- tests/v12-124-media-persist.test.ts
- tests/v12-228-s3-fallback.test.ts
- tests/v12-235-ssrf-redirect.test.ts
- tests/v12-239-recheck5.test.ts
- tests/v3-2-plugin-chain-mode.test.ts

</details>



The asset storage system in Wind Comic provides a resilient, content-addressable persistence layer for AI-generated media (images, video, audio). It is coupled with a multi-layered SSRF (Server-Side Request Forgery) guard to protect internal infrastructure when fetching external assets or handling user-provided URLs.

## Asset Persistence System

Prior to v2.9, assets were stored in ephemeral `/tmp` directories or pointed to upstream CDNs (e.g., Midjourney/Minimax) which expired within 24 hours [lib/asset-storage.ts:5-7](). The current system uses **Content-Addressable Storage (CAS)** to ensure long-term availability and deduplication.

### persistAsset Lifecycle
The `persistAsset` function is the primary entry point for securing assets [lib/asset-storage.ts:140](). It handles three source types:
1.  **Data URIs**: Decodes base64 or URI-encoded data directly into a buffer [lib/asset-storage.ts:152-160]().
2.  **Internal Paths**: Resolves `/api/serve-file` paths by verifying HMAC signatures and directory whitelists [lib/asset-storage.ts:161-172]().
3.  **External URLs**: Fetches remote content via `safeFetch` with a 30-second timeout and a 64MB `MAX_REMOTE_BYTES` cap to prevent OOM (Out of Memory) attacks [lib/asset-storage.ts:30-33, 173-202]().

### Storage Drivers & S3 Dual-Write
The system supports a hybrid storage model defined in `lib/storage.ts`.
*   **Local Driver**: Stores files in `data/storage/assets/` using a truncated SHA-256 hash (32 chars) as the filename [lib/storage.ts:23, 51-64]().
*   **S3 Driver**: When `STORAGE_DRIVER=s3` is active, assets are uploaded to an S3-compatible bucket using a custom, zero-dependency SigV4 implementation [lib/storage.ts:66, 135-182]().
*   **Dual-Write Strategy**: The S3 driver **always** maintains a local copy. This is a strict requirement for FFmpeg-based consumers (like `video-composer.ts` or `local-2d.ts`) that require absolute filesystem paths (`absPath`) for processing [lib/storage.ts:13-14, 30-31]().

### Storage Entity Map
| Logic Name | Code Entity | Description |
| :--- | :--- | :--- |
| **Asset Key** | `hashKey()` | SHA-256 of content, sliced to 32 chars [lib/asset-storage.ts:85-87](). |
| **Storage Root** | `LOCAL_STORAGE_ROOT` | `data/storage/assets` [lib/storage.ts:23](). |
| **S3 Adapter** | `s3PutObject()` | Path-style S3 upload with SigV4 [lib/storage.ts:168](). |
| **Fallback** | `ensureLocalCopy()` | Pulls from S3 to local disk if local file is missing [lib/storage.ts:184-210](). |

**Sources:** [lib/asset-storage.ts:1-202](), [lib/storage.ts:1-210]().

---

## SSRF Protection (safeFetch)

The `safeFetch` utility in `lib/ssrf-guard.ts` provides a hardened wrapper around the global `fetch` API to prevent SSRF attacks targeting internal networks, cloud metadata services (IMDS), and DNS rebinding [lib/ssrf-guard.ts:1-22]().

### Multi-Layer Validation Logic
1.  **Literal Layer**: Normalizes the host (decoding hex/octal/decimal IP variants) and checks against a blacklist of private/reserved ranges (e.g., `10.0.0.0/8`, `169.254.169.254`) [lib/ssrf-guard.ts:27-71, 137-163]().
2.  **DNS Layer**: Resolves the domain and validates every returned A/AAAA record against the same blacklist [lib/ssrf-guard.ts:186-198]().
3.  **Redirect Layer**: Since `fetch` follows redirects by default, `safeFetch` uses `redirect: 'manual'` and re-validates the `Location` header for every hop (up to a `maxRedirects` limit) [lib/ssrf-guard.ts:211-235]().
4.  **IPv6 Tunneling Protection**: Specifically detects and blocks IPv4-in-IPv6 variants like NAT64 (`64:ff9b::/96`), 6to4 (`2002::/16`), and ISATAP (`fe80::5efe:v4`) [lib/ssrf-guard.ts:105-131]().

### SSRF Guard Data Flow
The following diagram illustrates how a request is intercepted and validated.

```mermaid
graph TD
    A["Input URL"] --> B["normalizeHost()"]
    B --> C{isBlockedIp?}
    C -- "Yes" --> D["Reject (403)"]
    C -- "No" --> E["dns.resolve()"]
    E --> F{Any IP Blocked?}
    F -- "Yes" --> D
    F -- "No" --> G["fetch(redirect: 'manual')"]
    G --> H{Is 3xx Redirect?}
    H -- "Yes" --> I{Check Hop Count}
    I -- "OK" --> B
    I -- "Limit Exceeded" --> D
    H -- "No" --> J["Return Response"]
```
**Sources:** [lib/ssrf-guard.ts:1-235](), [tests/v12-235-ssrf-redirect.test.ts:37-88]().

---

## The serve-file API

The `/api/serve-file` route is the centralized gateway for accessing stored assets. It operates in three distinct modes, each with specific security requirements [app/api/serve-file/route.ts:16-20]().

### 1. Content-Addressable Mode (`?key=`)
*   **Access**: Public (no login required) because the SHA-256 key is considered an "unguessable capability URL" [app/api/serve-file/route.ts:22-24]().
*   **Resolution**: Uses `resolveByKey`. If the file is missing locally (e.g., on a multi-pod deployment), it either redirects to an S3 public URL or fetches the file from S3 to local storage [app/api/serve-file/route.ts:38-56]().

### 2. Path Mode (`?path=`)
*   **Access**: Requires authenticated user + HMAC signature (`sig`) [app/api/serve-file/route.ts:25-27, 115-119]().
*   **Whitelisting**: Only paths within `data/composed`, `data/exports`, `data/storage`, `data/media`, and `data/covers` are allowed [app/api/serve-file/route.ts:123-131]().
*   **HMAC Signing**: Managed by `lib/serve-file-sign.ts` to prevent IDOR (Insecure Direct Object Reference) attacks where users guess filenames of other users' projects [app/api/serve-file/route.ts:112-114]().

### 3. Proxy Mode (`?proxy=`)
*   **Access**: Requires authenticated user [app/api/serve-file/route.ts:60-61]().
*   **Security**: Routes through `safeFetch` to enforce SSRF protection on external CDN URLs [app/api/serve-file/route.ts:69-78]().

### Streaming & Range Support
The `serveLocalFile` helper implements `Range` header support, which is critical for seeking within video assets in the `CinemaTimeline` [app/api/serve-file/route.ts:146-168](). It uses a `createSafeReadableStream` wrapper to prevent "Controller already closed" errors when a browser cancels a request during playback [app/api/serve-file/route.ts:174-185]().

**Sources:** [app/api/serve-file/route.ts:1-185](), [lib/serve-file-sign.ts:1-20]().

---

## Multi-Pod S3 Fallback

In multi-node deployments, an asset generated on Pod A will be stored on Pod A's local disk and S3. When Pod B receives a request for that asset via `/api/serve-file?key=...`, it performs an on-demand synchronization.

### S3 Fallback Flow
The interaction between the API route and the storage driver ensures consistency across nodes.

```mermaid
sequenceDiagram
    participant User
    participant PodB as "Pod B (Server)"
    participant S3 as "S3 Storage"
    participant DiskB as "Pod B Local Disk"

    User->>PodB: GET /api/serve-file?key=SHA256
    PodB->>DiskB: resolveByKey(SHA256)
    DiskB-->>PodB: 404 Not Found
    PodB->>PodB: isS3Mode()?
    PodB->>S3: s3GetObject(SHA256)
    S3-->>PodB: 200 OK (Binary Data)
    PodB->>DiskB: Write to data/storage/assets/
    PodB->>User: 200 OK (Streamed File)
```

### Key Components
*   **`isS3Mode()`**: Checks if `STORAGE_DRIVER` is set to `s3` and required credentials are present [lib/storage.ts:147-164]().
*   **`s3PublicUrl()`**: If `S3_PUBLIC_BASE_URL` is configured, the system issues a `302 Redirect` to the S3 URL to save egress bandwidth [app/api/serve-file/route.ts:50-51]().
*   **`ensureLocalCopy()`**: Used by background workers (FFmpeg) to ensure a local file exists before starting a render job [lib/storage.ts:184-210]().

**Sources:** [lib/storage.ts:147-210](), [app/api/serve-file/route.ts:38-56](), [scripts/s3-smoke.mjs:8-15]().

---

# Page: Observability, Health Monitoring & CI/CD

# Observability, Health Monitoring & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/dependabot.yml
- .github/workflows/ci.yml
- app/api/api-status/route.ts
- app/api/auth/lib.ts
- [app/api/projects/[id]/health/route.ts](app/api/projects/[id]/health/route.ts)
- [app/api/series/[id]/health/route.ts](app/api/series/[id]/health/route.ts)
- app/api/tools/url-to-brief/route.ts
- app/api/usage/summary/route.ts
- app/dashboard/health/page.tsx
- components/create/engine-weather.tsx
- components/project/vision-audit-panel.tsx
- e2e/publish.spec.ts
- lib/budget-estimate.ts
- lib/consumer-gate/baseline.json
- lib/consumer-gate/baseline.ts
- lib/consumer-gate/contracts.ts
- lib/consumer-gate/scan.ts
- lib/engine-capability-notes.ts
- lib/film-health-io.ts
- lib/film-health.ts
- lib/plan-gate.ts
- lib/pricing.ts
- lib/provider-health.ts
- lib/usage-quota.ts
- package-lock.json
- scripts/license-check.mjs
- tests/plan-gate.test.ts
- tests/v12-153-film-health.test.ts
- tests/v12-155-series-health.test.ts
- tests/v12-161-weather-pulse.test.ts
- tests/v12-216-capability-notes.test.ts
- tests/v12-219-secret-hardening.test.ts
- tests/v12-240-consumer-gate.test.ts
- tests/v12-243-provider-reachability.test.ts

</details>



This section details the infrastructure governing system stability, provider reliability, and automated governance. Wind Comic utilizes a multi-layered observability stack ranging from real-time "Engine Weather" for users to static "Consumer Gates" for CI/CD, ensuring that the complex multi-agent pipeline remains resilient against upstream provider failures and security regressions.

## 1. Engine Weather & Real-time Health Monitoring

The system monitors AI provider health in real-time to prevent "black-box" failures where the pipeline silently downgrades or fails due to upstream issues.

### 1.1 The `api-status` Pipeline
The health state is aggregated via the `/api/api-status` endpoint [app/api/api-status/route.ts:2-9](), which combines three data sources:
1.  **Quota Alerts**: Active alerts from the `api_usage_tracker` (e.g., `exhausted`, `rate_limited`) within a 1-hour window [app/api/api-status/route.ts:18-30]().
2.  **Gateway Budget**: In-memory snapshots of "bankrupt" gateways (e.g., OpenRouter or VectorEngine) that have hit their budget limits [app/api/api-status/route.ts:45-46]().
3.  **Failure Rates**: Recent failure counts (last 10 minutes) for primary video engines (Veo, Minimax, Kling). A count $\ge 3$ triggers an instability warning [app/api/api-status/route.ts:51-56]().

### 1.2 Engine Weather UI
The `EngineWeather` component [components/create/engine-weather.tsx:47]() consumes this status to provide a non-intrusive warning bar in the creation UI.

**Data Flow: Health Aggregation**
```mermaid
graph TD
    subgraph "Data Sources"
        A["api_usage_events (DB)"] -- "Failure Counts" --> D
        B["listActiveQuotaAlerts"] -- "Active Alerts" --> D
        C["listOutOfCreditsGateways"] -- "Memory Snapshots" --> D
    end

    subgraph "Aggregation Layer"
        D["GET /api/api-status"]
        E["weatherSegments()"]
    end

    subgraph "Frontend"
        F["EngineWeather Component"]
        G["HealthPage (Admin)"]
    end

    D -- "JSON Response" --> F
    D -- "Detailed Status" --> G
    F -- "Renders" --> H["'🌩️ Engine Weather' Banner"]
```
**Sources:** [app/api/api-status/route.ts:10-67](), [components/create/engine-weather.tsx:25-73](), [app/dashboard/health/page.tsx:1-13]()

## 2. Budget Guardrails & Plan Gates

To prevent runaway costs, the system implements both user-level subscription gates and global budget circuit breakers.

### 2.1 Subscription Tiering (`checkPlan`)
The system defines a 4-tier hierarchy: `free < creator < pro < enterprise` [lib/plan-gate.ts:22](). The `checkPlan` utility [lib/plan-gate.ts:43]() is used across API routes to enforce feature access.
*   **Linear Ranking**: Functionality is locked based on `tierRank` [lib/plan-gate.ts:27-30]().
*   **Production Hardening**: A development bypass `PLAN_GATE_DISABLED` exists but is **force-ignored** in production environments to prevent accidental "free-for-all" deployments [lib/plan-gate.ts:54-62]().

### 2.2 Cost Enforcement
Costs are tracked via the `cost_log` table and processed by `buildCostSummary` [app/api/usage/summary/route.ts:59]().
*   **Budget Guard**: The `evaluateBudgetGuard` function [app/api/usage/summary/route.ts:82]() compares current monthly spend against `capCny` (soft) and `hardCapCny` (hard) limits.
*   **Resolution/Duration Gates**: Specific AI costs are gated by tier (e.g., 4K export requires 'pro', durations > 10s require 'pro') [lib/plan-gate.ts:102-114]().

**Sources:** [lib/plan-gate.ts:1-115](), [app/api/usage/summary/route.ts:1-109](), [tests/v12-219-secret-hardening.test.ts:95-120]()

## 3. Consumer Gate & CI/CD Governance

The "Consumer Gate" is a specialized static analysis system designed to prevent security regressions where a developer implements a protection layer but forgets to use it in a "consumer" (call-site).

### 3.1 The Contract System
Defined in `lib/consumer-gate/contracts.ts`, each gate targets a specific recurring architectural failure [lib/consumer-gate/contracts.ts:8-18]().
*   **`outbound-fetch-must-use-safeFetch`**: Prevents SSRF by banning the use of native `fetch()` in favor of `safeFetch()` [lib/consumer-gate/contracts.ts:79-104]().
*   **`dangerous-env-switch-must-die-in-prod`**: Audits environment variables that weaken security (like `PLAN_GATE_DISABLED`), ensuring they have a `NODE_ENV === 'production'` check [lib/consumer-gate/scan.ts:148-167]().

### 3.2 The Baseline Snapshot
To manage technical debt, the system uses a `baseline.json` file. The CI runner (`scripts/consumer-gate.mjs`) will only block a PR if it introduces **new** violations not present in the baseline [lib/consumer-gate/scan.ts:74-79]().

**Entity Mapping: Static Analysis to Code**
```mermaid
graph LR
    subgraph "Governance Entities"
        C1["Contract: safeFetch Gate"]
        C2["Contract: Env Hardening"]
        B1["Baseline Snapshot"]
    end

    subgraph "Implementation (Code)"
        S1["lib/consumer-gate/scan.ts: stripComments()"]
        S2["lib/consumer-gate/scan.ts: runConsumerGate()"]
        W1["scripts/consumer-gate.mjs"]
    end

    subgraph "CI Pipeline"
        G1[".github/workflows/ci.yml: security job"]
    end

    C1 --> S2
    C2 --> S2
    B1 --> W1
    S1 -- "Clean Code" --> S2
    S2 -- "Violations" --> W1
    W1 -- "Block PR" --> G1
```
**Sources:** [lib/consumer-gate/contracts.ts:1-104](), [lib/consumer-gate/scan.ts:1-62](), [.github/workflows/ci.yml:74-79]()

## 4. Security & License Compliance

### 4.1 Secret Hardening
Wind Comic implements "Fail-Fast" logic for `JWT_SECRET`.
*   **Weak Secret Blacklist**: A set of common placeholder strings (e.g., `change_me_...`) is maintained [app/api/auth/lib.ts:16-32]().
*   **Production Block**: If `NODE_ENV=production` and the secret is missing or matches the blacklist, the process throws an error and refuses to start [app/api/auth/lib.ts:53-63]().
*   **Dev/Test Isolation**: In non-production environments, if no secret is provided, a process-level random key is generated to allow local development without exposing keys in `.env` files [app/api/auth/lib.ts:75-79]().

### 4.2 License Compliance (Copyleft Gate)
The CI pipeline includes a `license-check.mjs` script [.github/workflows/ci.yml:71-72]().
*   **Rule**: It blocks the introduction of any unregistered `GPL`, `LGPL`, or `MPL` dependencies to ensure license compliance.
*   **Allowlist**: Specific libraries like `ffmpeg-static` (GPL-3) and `sharp-libvips` (LGPL-3) are explicitly registered [.github/workflows/ci.yml:69-70]().

### 4.3 Dependabot & CI Matrix
*   **Dependabot**: Configured to monitor `npm` and `github-actions` ecosystems [.github/dependabot.yml]().
*   **CI Matrix**: Tests are run against Node.js 20.x and 22.x [.github/workflows/ci.yml:22-23]().
*   **E2E Smoke**: A Playwright-based smoke test ensures the "happy path" of creation works using `MOCK_ENGINES=1` to avoid API costs during CI [.github/workflows/ci.yml:101-110]().

**Sources:** [app/api/auth/lib.ts:38-80](), [.github/workflows/ci.yml:1-144](), [tests/v12-219-secret-hardening.test.ts:35-93]()

---

# Page: Frontend Architecture & UI System

# Frontend Architecture & UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/short-video/plan/route.ts
- app/auth/page.tsx
- app/cases/page.tsx
- app/cinema-theme.css
- app/dashboard/page.tsx
- app/dashboard/short-video/page.tsx
- app/globals.css
- app/layout.tsx
- app/page.tsx
- app/pricing/page.tsx
- components/AgentWorkspace.tsx
- components/cinema/effects.tsx
- components/cinema/primitives.tsx
- components/create/language-picker.tsx
- components/creation/ResolutionSelector.tsx
- components/motion-provider.tsx
- components/skip-link.tsx
- components/ui/dialog.tsx
- components/ui/image-lightbox.tsx
- e2e/keyboard.spec.ts
- e2e/reduced-motion.spec.ts
- e2e/smoke.spec.ts
- lib/short-video.ts
- lib/system-language.ts
- playwright.config.ts
- tests/cinema-effects.test.tsx

</details>



The Wind Comic frontend is built on **Next.js 14** using the **App Router** architecture. It features a high-density, cinematic design system characterized by the "Warm Ink Black & Gold" aesthetic. The system is designed to handle complex, multi-track video editing and real-time collaborative workflows while maintaining accessibility standards.

## Core UI Philosophy & Design System

The visual identity, referred to in the codebase as the **Cinema Theme**, is defined by a "Warm Ink Black" base (`#0A0A0B`) contrasted with "Deep Amber" (`#C9A35E`) and "Gold" (`#E8C547`) accents [app/globals.css:4-25](). The architecture utilizes a CSS variable stack to manage theme switching, particularly for the specialized `cinema-page` layout used in the timeline editor [app/cinema-theme.css:16-35]().

### Visual Primitives
*   **Double-Bezel (Doppelrand):** Surfaces like `GlassCard` and `BezelCard` use layered shadows and gradients to simulate machined metal edges [app/globals.css:148-165]().
*   **Film Grain Overlay:** A global, fixed-position SVG noise filter is applied to the body to create a printed, tactile texture [app/layout.tsx:43-44](), [app/globals.css:94-103]().
*   **Cinematic Primitives:** Custom components like `TimecodeChip` (frame-accurate time display) and `SlateCard` (movie clapperboard style headers) reinforce the production studio metaphor [components/cinema/primitives.tsx:26-47](), [components/cinema/primitives.tsx:116-137]().

For details, see [Design System & Global Styles](#11.1).

**Sources:** [app/globals.css:4-67](), [app/cinema-theme.css:1-42](), [components/cinema/primitives.tsx:3-187]()

---

## Layout & Navigation Structure

The application follows a tiered navigation structure, separating public-facing landing pages from the authenticated "Studio" dashboard.

### Dashboard Architecture
The main dashboard utilizes an **Asymmetric Bento Layout** [app/dashboard/page.tsx:45-47](). Instead of uniform grids, it prioritizes the `Create Hero` card (occupying a 7x2 span) to drive the primary user action: project initiation [app/dashboard/page.tsx:49-73]().

| Route | Component | Purpose |
| :--- | :--- | :--- |
| `/` | `Home` | Cinematic full-bleed hero with video fallback [app/page.tsx:16-58]() |
| `/dashboard` | `DashboardPage` | System metrics, recent generations, and "Continue" prompts [app/dashboard/page.tsx:14-43]() |
| `/dashboard/create` | `CreateFlow` | Multi-step project initiation wizard |
| `/dashboard/short-video`| `ShortVideoStudio` | 15s CineSpark "Cockpit" for rapid storyboard generation [app/dashboard/short-video/page.tsx:4-14]() |

For details, see [Dashboard, Navigation & Key Pages](#11.2).

**Sources:** [app/page.tsx:58-142](), [app/dashboard/page.tsx:45-102](), [app/dashboard/short-video/page.tsx:33-146]()

---

## Technical Architecture & Real-Time Collaboration

The frontend bridges local state management with a real-time synchronization layer for multi-user editing.

### Component Relationship Diagram
This diagram illustrates how global providers wrap the application and how specialized UI primitives interact with the theme layer.

```mermaid
graph TD
    subgraph "Global Context [app/layout.tsx]"
        Root["RootLayout"] --> AP["AuthProvider"]
        Root --> MP["MotionProvider"]
        Root --> TP["ToastProvider"]
    end

    subgraph "Theme Layer"
        GSS["globals.css (Warm Ink Black)"]
        CT["cinema-theme.css (Studio Amber)"]
    end

    subgraph "UI Primitives [components/cinema/]"
        BC["BezelCard"]
        SC["SlateCard"]
        EB["BorderBeam"]
        TC["TimecodeChip"]
    end

    subgraph "Specialized Views"
        DV["Dashboard (Bento)"]
        SV["Short Video Studio"]
        CTM["Cinema Timeline (Yjs)"]
    end

    AP -.-> DV
    MP --> EB
    GSS --> DV
    CT --> SV
    CT --> CTM
    BC --> DV
    SC --> SV
    TC --> CTM
```
**Sources:** [app/layout.tsx:33-59](), [app/globals.css:4-14](), [app/cinema-theme.css:2-14](), [components/cinema/primitives.tsx:3-12]()

### Real-Time Synchronization
For concurrent timeline editing, the system integrates **Yjs**. The `useYjs` hook manages the connection to the `ws-server.mjs`, enabling segment-level locking and live cursor presence. This prevents state collisions when multiple "Directors" edit the same project script or shot sequence.

For details, see [Real-Time Collaboration (Yjs)](#11.3).

---

## Accessibility & Motion Performance

The UI implements a strict accessibility (a11y) policy, particularly regarding motion. The system uses the `useReducedMotion` hook from `framer-motion` to disable non-essential animations, auto-playing videos, and "shimmer" effects if the user has system-level reduced motion preferences enabled [app/page.tsx:18-20](), [app/globals.css:108-122]().

### UI Entity Mapping
Mapping of visual concepts to their specific code implementations:

```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["Machined Metal Surface"]
        B["Frame-level Time"]
        C["Project Header"]
        D["Infinite Scroll"]
        E["Pulsing Glow"]
    end

    subgraph "Code Entity Space"
        A1["BezelCard [app/dashboard/page.tsx:7]()"]
        B1["TimecodeChip [components/cinema/primitives.tsx:26]()"]
        C1["SlateCard [components/cinema/primitives.tsx:116]()"]
        D1["Marquee [components/cinema/effects.tsx:153]()"]
        E1["BorderBeam [components/cinema/effects.tsx:74]()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```
**Sources:** [app/dashboard/page.tsx:7](), [components/cinema/primitives.tsx:26-116](), [components/cinema/effects.tsx:74-153]()

---

## Child Pages
*   **[11.1 Design System & Global Styles](#)**: Deep dive into the CSS variable stack, `Doppelrand` surfaces, and the cinema theme primitives.
*   **[11.2 Dashboard, Navigation & Key Pages](#)**: Details on the Bento layout, project management UI, and the 15s CineSpark studio.
*   **[11.3 Real-Time Collaboration (Yjs)](#)**: Implementation details of the Yjs WebSocket bridge, persistence, and concurrent editing locks.

---

# Page: Design System & Global Styles

# Design System & Global Styles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/pipeline-jobs/[id]/retry/route.ts](app/api/pipeline-jobs/[id]/retry/route.ts)
- app/api/pipeline-jobs/route.ts
- app/api/short-video/plan/route.ts
- app/cinema-theme.css
- app/dashboard/jobs/page.tsx
- app/dashboard/master-prompt/page.tsx
- app/dashboard/page.tsx
- app/dashboard/short-video/page.tsx
- app/globals.css
- components/AgentWorkspace.tsx
- components/cinema/effects.tsx
- components/cinema/primitives.tsx
- components/create/language-picker.tsx
- components/motion-provider.tsx
- docs/DEPLOYMENT.md
- docs/design-tokens.md
- e2e/reduced-motion.spec.ts
- e2e/smoke.spec.ts
- lib/pipeline-checkpoints.ts
- lib/pipeline-worker.ts
- lib/repos/pipeline-job-repo.ts
- lib/short-video.ts
- lib/system-language.ts
- playwright.config.ts
- tests/cinema-effects.test.tsx
- tests/pipeline-job-repo.test.ts

</details>



This page documents the Wind Comic design system, a dual-thematic architecture designed to bridge high-density creative tools with clean dashboard interfaces. The system is built on a "Warm Ink Black" and Gold aesthetic, utilizing a custom CSS variable stack and specialized cinematic components.

## 1. Core Philosophy & Dual-Theme Architecture

The codebase maintains two distinct design languages to separate "Management/Marketing" contexts from "Creation/Production" contexts.

| Theme | Entry Class | Primary Use Case | Key Aesthetics |
| :--- | :--- | :--- | :--- |
| **Default** | (Root) | Marketing, Billing, User Profile, General Dashboard | Glassmorphism, Rounded (10px+), Gold Primary |
| **Cinema** | `.cinema-page` | Timeline Editor, Director Console, Shot Workshop | High-density, Sharp (4px), Amber & Ink, Serif titles |

### Design Tokens (CSS Variables)
The system is anchored in `app/globals.css` and `app/cinema-theme.css`.

- **Default Theme Variables**: Defined at `:root` in [app/globals.css:3-67](). Includes `--background` (`#0A0A0B`), `--primary` (`#E8C547`), and a tiered radius system (`--radius-xs` to `--radius-2xl`).
- **Cinema Theme Variables**: Scoped to `.cinema-page` in [app/cinema-theme.css:16-42](). Overrides include `--cinema-bg` (`#0A0908`) and `--cinema-amber` (`#C9A35E`).

Sources: [app/globals.css:3-67](), [app/cinema-theme.css:1-42](), [docs/design-tokens.md:3-70]()

---

## 2. Surfaces & Components

### Double-Bezel (Doppelrand) Surfaces
The "Double-Bezel" effect simulates machined metal or premium print textures using layered shadows and gradients.

- **GlassCard**: A default-theme surface using `backdrop-filter: blur(48px)` and a simulated aluminum chamfer highlight [app/globals.css:152-165]().
- **BezelCard**: Used in the dashboard to break standard AI layouts [app/dashboard/page.tsx:106-115]().
- **Cinema Card**: A sharper, production-tool variant with machined panel highlights and amber-tinted drop shadows [app/cinema-theme.css:82-93]().

### Visual Primitives
Specialized components located in `components/cinema/primitives.tsx` provide cinematic metadata display:

- `TimecodeChip`: Renders frame-accurate timecodes (HH:MM:SS:FF) [components/cinema/primitives.tsx:26-47]().
- `AspectChip`: Displays film aspect ratios with labels like "CINEMASCOPE" or "WIDESCREEN" [components/cinema/primitives.tsx:53-69]().
- `SlateCard`: A card header mimicking a film clapperboard (Scene/Take/Director) [components/cinema/primitives.tsx:116-137]().
- `FilmStripDivider`: A decorative divider featuring film sprocket holes [components/cinema/primitives.tsx:74-83]().

### Design-to-Code Mapping (Components)

Title: "UI Component to CSS Variable Mapping"
```mermaid
graph TD
    subgraph "React Components"
        A["SlateCard"]
        B["TimecodeChip"]
        C["GlassCard"]
        D["MovingBorderButton"]
    end

    subgraph "CSS Variable Layer"
        V1["--cinema-amber"]
        V2["--cinema-bg"]
        V3["--primary"]
        V4["--surface"]
        V5["--shadow-inset"]
    end

    A --> V1
    A --> V2
    B --> V1
    C --> V3
    C --> V4
    C --> V5
    D --> V1
```
Sources: [components/cinema/primitives.tsx:26-187](), [app/globals.css:152-165](), [app/cinema-theme.css:16-35]()

---

## 3. Cinematic Effects & Motion

The system utilizes `framer-motion` for "Taste Skill" (Premium v2) animations while maintaining strict accessibility standards.

### The Film-Grain Overlay
A global, fixed-position SVG turbulence filter is applied to the body to create a tactile, printed texture.
- **Implementation**: `.film-grain` class in [app/globals.css:94-103]().
- **Visuals**: `opacity: 0.035`, `mix-blend-mode: overlay`, 180px tile size.

### Aceternity-style Effects
High-end visual effects are encapsulated in `components/cinema/effects.tsx`:
- `BorderBeam`: A rotating amber gradient beam that follows component borders [components/cinema/effects.tsx:74-117]().
- `MovingBorderButton`: An SVG-path-driven light orb that travels around a button's perimeter, used for primary CTAs like "ROLL" or "Generate Video" [components/cinema/effects.tsx:190-235]().
- `TextGenerateEffect`: A word-level staggered reveal for script notes and subtitles [components/cinema/effects.tsx:14-15]().

### Reduced Motion Accessibility
The system respects the `prefers-reduced-motion` media query by:
1. Forcing `animation-duration: 0.01ms` for decorative CSS animations [app/globals.css:108-114]().
2. Using the `useReducedMotion` hook from `framer-motion` to snap values to their end-state instantly in components like `NumberTicker` [components/cinema/effects.tsx:52-55]().
3. Disabling the border beam and marquee movement [components/cinema/effects.tsx:172-175]().

Sources: [app/globals.css:94-122](), [components/cinema/effects.tsx:1-235](), [e2e/reduced-motion.spec.ts:1-10]()

---

## 4. Layout Patterns

### Asymmetric Bento Grid
The main dashboard [app/dashboard/page.tsx:47-104]() uses a 12-column asymmetric grid to break the "standard AI portal" look.
- **Primary Hero**: Spans 7 columns and 2 rows [app/dashboard/page.tsx:50-53]().
- **Stats Stack**: Right-aligned vertical stacking of metrics [app/dashboard/page.tsx:75-102]().

### Cinema Workspace Layout
Production pages (e.g., Short Video Studio) follow a logic-heavy 3-column arrangement:
- **Left**: Tool palette/Vocab [app/dashboard/short-video/page.tsx:7-10]().
- **Center**: Visual timeline/Canvas [app/dashboard/short-video/page.tsx:28-30]().
- **Right**: Inspector/Parameter panel [app/dashboard/short-video/page.tsx:9-10]().

Sources: [app/dashboard/page.tsx:45-104](), [app/dashboard/short-video/page.tsx:1-14]()

---

## 5. Implementation & Data Flow

### Design System Enforcement
The system enforces theme consistency through CSS scoping and strict token usage audits documented in `docs/design-tokens.md`.

Title: "Design Token Application Flow"
```mermaid
graph LR
    subgraph "Source Styles"
        G["globals.css (Default)"]
        C["cinema-theme.css (Scoped)"]
    end

    subgraph "Context Providers"
        R["Root Layout"]
        CP["className='cinema-page'"]
    end

    subgraph "UI Consumption"
        BC["BezelCard / GlassCard"]
        CPC["Cinema Primitives"]
    end

    G --> R
    R --> BC
    C --> CP
    CP --> CPC
    BC -- "Uses --primary" --> BC
    CPC -- "Uses --cinema-amber" --> CPC
```
Sources: [docs/design-tokens.md:1-70](), [app/cinema-theme.css:1-14]()

### Global Styles & A11y Adjustments
Significant work was performed in v10.3 to ensure WCAG AA compliance (4.5:1 contrast ratio):
- **Soft Text**: Boosted from `#4A4744` to `#827C76` [app/globals.css:29-32]().
- **Cinema Muted**: Adjusted from `#7A6F62` to `#968D7D` [app/cinema-theme.css:24]().
- **Success States**: Green highlights adjusted to `#74A98A` for dark background legibility [app/cinema-theme.css:29]().

Sources: [app/globals.css:29-32](), [app/cinema-theme.css:24-32]()

---

# Page: Dashboard, Navigation & Key Pages

# Dashboard, Navigation & Key Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/save-template/route.ts](app/api/projects/[id]/save-template/route.ts)
- [app/api/templates/[id]/favorite/route.ts](app/api/templates/[id]/favorite/route.ts)
- [app/api/templates/[id]/rate/route.ts](app/api/templates/[id]/rate/route.ts)
- app/api/templates/route.ts
- app/auth/page.tsx
- app/cases/page.tsx
- app/dashboard/billing/page.tsx
- app/dashboard/cases/page.tsx
- app/dashboard/layout.tsx
- app/dashboard/profile/page.tsx
- app/dashboard/projects/page.tsx
- app/dashboard/templates/page.tsx
- app/layout.tsx
- app/page.tsx
- app/pricing/page.tsx
- app/profile/page.tsx
- app/settings/page.tsx
- components/active-generation-indicator.tsx
- components/cameo/CameoStoryboardWidgets.tsx
- components/cinema/dataviz.tsx
- components/create/character-lock-section.tsx
- components/create/style-lora-library.tsx
- components/creation/ResolutionSelector.tsx
- components/multimodal-ref-shelf.tsx
- components/polish/PolishHistoryPanel.tsx
- components/skip-link.tsx
- components/ui/dialog.tsx
- components/ui/image-lightbox.tsx
- docs/next-major-sync-checklist.md
- e2e/keyboard.spec.ts
- lib/repos/template-repo.ts
- lib/store.ts
- tests/cinema-dataviz.test.tsx
- tests/v12-147-character-library.test.ts
- tests/v12-5-0-active-generation.test.ts
- tests/v5-0-3-i18n-pages.test.ts
- tests/v9-6-7-template-repo.test.ts
- tests/v9-7-16-template-rating.test.ts

</details>



This page details the implementation of the Wind Comic user interface, focusing on the main dashboard, navigation systems, and core administrative pages (Projects, Characters, Templates, and Billing). The frontend follows a "Cinema" design aesthetic, utilizing an asymmetric Bento layout and glassmorphism.

## Dashboard Architecture & Layout

The dashboard is built using a nested layout structure in Next.js. The root `DashboardLayout` provides the structural shell, including the sidebar, global notification systems, and environmental overlays.

### Structural Components
*   **Sidebar Navigation**: A persistent navigation bar containing links to all major modules [app/dashboard/layout.tsx:45]().
*   **Cosmic Background**: A layered background effect featuring a "Warm Ink Black" texture and noise overlay to simulate cinematic film grain [app/dashboard/layout.tsx:42-44]().
*   **Global Indicators**:
    *   `ApiQuotaBanner`: Displays real-time alerts if upstream AI providers (LLM, Video) are saturated or out of credits [app/dashboard/layout.tsx:50]().
    *   `NotificationBell`: A Yjs-integrated real-time notification system [app/dashboard/layout.tsx:53]().
    *   `ActiveGenerationIndicator`: A floating bar that tracks background pipeline jobs, allowing users to return to active generation tasks from any page [app/dashboard/layout.tsx:60]().

### Data Flow: Dashboard Layout
The layout uses the `useAuth` hook to enforce session guards. If a user is not authenticated, they are redirected to `/auth` [app/dashboard/layout.tsx:15-19]().

```mermaid
graph TD
    subgraph "Layout Hierarchy"
        RL["RootLayout (app/layout.tsx)"]
        DL["DashboardLayout (app/dashboard/layout.tsx)"]
        PG["Page Component (e.g. ProjectsPage)"]
    end

    subgraph "Global State & Services"
        AU["useAuth() Hook"]
        YJ["Yjs Notification Service"]
        AQ["API Quota Monitor"]
    end

    RL --> DL
    DL --> PG
    DL --> AU
    DL --> YJ
    DL --> AQ
    
    AU -- "No Session" --> RED["Redirect to /auth"]
```
**Sources:** [app/dashboard/layout.tsx:1-64](), [app/layout.tsx:1-60]()

---

## Project Management (Filmography)

The Project List page (`/dashboard/projects`) acts as the central hub for managing AI animation titles. It utilizes a cinematic "Filmography" style with specialized UI primitives.

### Implementation Details
*   **Project Fetching**: The page uses `api.projects()` from the `api-client` to fetch projects associated with the authenticated user [app/dashboard/projects/page.tsx:44-47]().
*   **Status Management**: Projects are categorized into `completed`, `active`, `draft`, and `archived` states [app/dashboard/projects/page.tsx:74-79]().
*   **Demo Import**: A "Time-to-Wow" feature allows users to import a pre-configured demo project (`/api/demo-project`) to explore the workbench without providing AI keys [app/dashboard/projects/page.tsx:23-39]().
*   **Visual Primitives**: Uses `NumberTicker` for statistics and `ScoreDonut` for displaying the quality score of completed films [app/dashboard/projects/page.tsx:11-12]().

**Sources:** [app/dashboard/projects/page.tsx:1-111]()

---

## Character Library & Cameo Lock

The Character system ensures visual consistency by allowing users to "lock" character faces across a project.

### CharacterLockSection
Located in the creation workflow, this component allows users to define up to 3 primary characters [components/create/character-lock-section.tsx:47]().
*   **Role-Based CW**: The `Midjourney --cw` (Character Weight) is automatically assigned based on the character's role: `lead` (125), `supporting` (100), or `cameo` (80) [components/create/character-lock-section.tsx:49-59]().
*   **Trait Extraction**: When a face is uploaded, the system calls `/api/character-traits/from-face` to extract 6-8 dimensional DNA profiles for the Character Bible [components/create/character-lock-section.tsx:35-39]().
*   **Global Asset Integration**: Users can pick characters from a `global-assets` repository to reuse IPs across different projects [components/create/character-lock-section.tsx:116-132]().

### Data Entity Mapping
| Code Entity | UI Name | Function |
| :--- | :--- | :--- |
| `LockedCharacter` | Cameo Lock | Interface for character consistency data [components/create/character-lock-section.tsx:25-40]() |
| `fillFirstEmptySlot` | - | Logic for populating character slots from the library [components/create/character-lock-section.tsx:67-76]() |
| `persistAsset` | - | Service for content-addressable storage of character faces [app/api/projects/[id]/save-template/route.ts:18]() |

**Sources:** [components/create/character-lock-section.tsx:1-180](), [app/api/projects/[id]/save-template/route.ts:76-80]()

---

## Templates Marketplace

The Templates Marketplace (`/dashboard/templates`) allows users to share and reuse project configurations, including style bibles, character DNA, and narrative pacing.

### Template Lifecycle
1.  **Extraction**: A project is converted into a template via `extractTemplate`, which calculates a quality score based on `vision-audit` signals and `lipSync` readiness [app/api/projects/[id]/save-template/route.ts:50-57]().
2.  **Persistence**: The template is saved to the `film_templates` table via `saveTemplate` [lib/repos/template-repo.ts:85-103]().
3.  **Consumption**: When a user selects "Use Template," the payload is stored in `sessionStorage` and the user is redirected to the creation workshop [app/dashboard/templates/page.tsx:61-68]().

### Implementation of Search & Rating
The marketplace supports:
*   **Fuzzy Search**: Querying by style, genre, or tags [app/dashboard/templates/page.tsx:82-87]().
*   **Rating System**: Users can rate templates (1-5 stars), which updates `ratingAvg` and `ratingCount` in the database [lib/repos/template-repo.ts:139-156]().
*   **Favorites**: A `toggleFavorite` function handles user-specific bookmarks [lib/repos/template-repo.ts:164-176]().

**Sources:** [app/dashboard/templates/page.tsx:1-108](), [lib/repos/template-repo.ts:1-176](), [app/api/projects/[id]/save-template/route.ts:1-124]()

---

## Cases Showcase Page

The `/cases` page (and its dashboard equivalent) serves as a gallery for community-generated content and reference material.

### Key Features
*   **Vidu-Style Interaction**: Users can hover over a case card to copy the prompt or immediately use it to start a new project via `router.push` with a pre-filled `idea` parameter [app/dashboard/cases/page.tsx:32-37]().
*   **Auto-Preview**: Cards with `videoUrl` automatically play a muted loop to demonstrate quality [app/dashboard/cases/page.tsx:58-64]().
*   **Metrics**: Displays views and likes retrieved from the `/api/cases` endpoint [app/dashboard/cases/page.tsx:112-121]().

**Sources:** [app/dashboard/cases/page.tsx:1-133](), [app/page.tsx:30-33]()

---

## Billing & Pricing

The pricing page (`/pricing`) implements a 4-tier subscription model defined in `PRICING_TIERS`.

### Tier Definitions
*   **Free**: Basic access, no commercial license [app/pricing/page.tsx:87-98]().
*   **Creator**: Entry-level for hobbyists.
*   **Pro**: Recommended tier with higher generation limits [app/pricing/page.tsx:25-37]().
*   **Enterprise**: Custom pricing and API access [app/pricing/page.tsx:102-109]().

The UI utilizes `PricingTier` objects to render features and pricing units dynamically [app/pricing/page.tsx:16-133]().

**Sources:** [app/pricing/page.tsx:1-165]()

---

## Technical Mapping: UI to Code Entities

The following diagram maps high-level UI features to their specific implementation files and data structures.

```mermaid
graph LR
    subgraph "Natural Language Space"
        DS["Dashboard"]
        PL["Project List"]
        CL["Character Lock"]
        TM["Template Market"]
    end

    subgraph "Code Entity Space"
        DS_C["app/dashboard/layout.tsx"]
        PL_C["app/dashboard/projects/page.tsx"]
        CL_C["components/create/character-lock-section.tsx"]
        TM_C["app/dashboard/templates/page.tsx"]
        
        DB_T["film_templates table"]
        DB_P["projects table"]
        
        CL_D["LockedCharacter interface"]
    end

    DS --> DS_C
    PL --> PL_C
    CL --> CL_C
    TM --> TM_C
    
    PL_C --> DB_P
    TM_C --> DB_T
    CL_C --> CL_D
```
**Sources:** [app/dashboard/layout.tsx:1-64](), [app/dashboard/projects/page.tsx:1-111](), [components/create/character-lock-section.tsx:25-40](), [app/dashboard/templates/page.tsx:1-108]()

---

# Page: Real-Time Collaboration (Yjs)

# Real-Time Collaboration (Yjs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- app/api/create-stream/gate/route.ts
- app/api/notifications/route.ts
- [app/api/projects/[id]/comments/route.ts](app/api/projects/[id]/comments/route.ts)
- [app/api/series/[id]/export/route.ts](app/api/series/[id]/export/route.ts)
- [app/api/series/[id]/generate/route.ts](app/api/series/[id]/generate/route.ts)
- app/api/users/lookup/route.ts
- [app/dashboard/series/[id]/page.tsx](app/dashboard/series/[id]/page.tsx)
- components/collab/comment-thread.tsx
- components/collab/mention-textarea.tsx
- components/collab/notification-bell.tsx
- docs/HARDENING-RESULT-v12.231.md
- hooks/use-yjs.ts
- lib/comments-shared.ts
- lib/comments.ts
- lib/email-sender.ts
- lib/event-bus.ts
- lib/repos/resource-lock-repo.ts
- lib/series-recap.ts
- lib/weekly-digest.ts
- lib/yjs-broadcast.ts
- lib/yjs-persistence.ts
- scripts/sync-readme-version.mjs
- scripts/ws-server.mjs
- tests/global-setup.ts
- tests/v12-158-export-health-gate.test.ts
- tests/v12-182-series-resume.test.ts
- tests/v12-192-facade.test.ts
- tests/v12-220-honesty.test.ts
- tests/v12-244-series-recap.test.ts
- tests/v3-0-ws-server-e2e.test.ts
- tests/v3-x-email-sender.test.ts
- vitest.config.ts

</details>



Wind Comic implements a real-time collaborative editing environment using **Yjs**, a Conflict-free Replicated Data Type (CRDT) framework. This enables multiple users to edit cinema timelines, scripts, and storyboards simultaneously with automatic conflict resolution, segment-level locking, and instant UI updates.

## System Architecture & Data Flow

The collaboration system consists of a standalone WebSocket server for state synchronization, a persistence layer that maps Yjs binary updates to the primary SQL database (SQLite or PostgreSQL), and a React-based frontend hook system.

### Collaboration Infrastructure Diagram
"Natural Language Space" to "Code Entity Space" mapping:

```mermaid
graph TD
    subgraph "Client (Browser)"
        A["CinemaTimeline UI"] -- "updates" --> B["useYjs Hook"]
        B -- "Syncs" --> C["Y.Doc (Local)"]
        B -- "WebSocket" --> D["Y-Websocket Provider"]
    end

    subgraph "Collaboration Server"
        E["ws-server.mjs"] -- "Manages" --> F["Y.Doc (Server-side)"]
        F -- "Persistence" --> G["yjs-persistence.ts"]
    end

    subgraph "Database Layer"
        G -- "Binary Updates" --> H["yjs_updates table"]
        I["REST API"] -- "Bridge" --> H
    end

    D <--> E
    H -- "Load/Save" --> F
```
**Sources:** [scripts/ws-server.mjs:1-50](), [hooks/use-yjs.ts:1-40](), [lib/yjs-persistence.ts:1-30]()

## WebSocket Server (`ws-server.mjs`)

The collaboration backend is a Node.js process (`scripts/ws-server.mjs`) that manages shared `Y.Doc` instances. It uses the `y-websocket` protocol to broadcast updates between clients.

*   **Room Management:** Rooms are identified by `projectId`. Each room maintains a shared state of the project timeline.
*   **Persistence Bridge:** The server utilizes `lib/yjs-persistence.ts` to ensure that real-time changes are not lost if the WebSocket process restarts. It writes incremental binary updates to the database.

**Sources:** [scripts/ws-server.mjs:10-80](), [lib/yjs-persistence.ts:5-25]()

## Persistence & REST Bridge

Unlike traditional state management where the REST API is the primary source of truth, the Yjs implementation uses a dual-write strategy:

1.  **Binary Updates:** Every change in the `Y.Doc` is stored as a `Uint8Array` in the `yjs_updates` table via `lib/yjs-persistence.ts`.
2.  **REST-to-Yjs Bridge:** When a background AI agent (e.g., the `Writer` or `Editor`) updates the project via standard REST endpoints, the system must synchronize these changes back into the Yjs document to prevent client-side state drift. This is handled by `lib/yjs-broadcast.ts`.

**Sources:** [lib/yjs-persistence.ts:10-45](), [lib/yjs-broadcast.ts:1-20]()

## Concurrent Editing & Segment Locks

To prevent visual jumping and logical conflicts during heavy AI generation or multi-user editing, Wind Comic employs a **Segment Lock** mechanism.

*   **Granularity:** Locks are applied at the shot or segment level rather than the whole project.
*   **Mechanism:** When a user (or an AI process) starts editing a specific shot, a lock is registered in the `resource_lock_repo`.
*   **UI Feedback:** The `CinemaTimeline` component renders locked segments with a visual "busy" state, preventing other users from modifying that specific timeframe until the lock is released or expires.

| Entity | Lock Key Pattern | TTL |
| :--- | :--- | :--- |
| **Series Export** | `series-export:{seriesId}` | 300,000ms |
| **Timeline Shot** | `shot-lock:{projectId}:{shotId}` | 60,000ms |

**Sources:** [app/api/series/[id]/export/route.ts:30-32](), [lib/repos/resource-lock-repo.ts:1-40](), [app/dashboard/series/[id]/page.tsx:105-110]()

## Collaborative Features

### Comment Threads & @Mentions
The `CommentThread` component provides a localized discussion interface for specific project targets (shots, characters, or the project itself).

*   **Mention Resolution:** Mentions are parsed on the server using `parseMentionNames` to ensure the user exists before triggering a notification. [lib/comments.ts:158-169]()
*   **Real-Time Sync:** While comments are stored in standard SQL tables, the `CommentThread` uses the `useYjs` hook to signal new comments to other active users instantly. [components/collab/comment-thread.tsx:22-48]()
*   **Attachments:** Supports images, videos, and files (up to 6 per comment). [lib/comments.ts:136-141]()

**Sources:** [components/collab/comment-thread.tsx:1-66](), [lib/comments.ts:1-52](), [lib/mentions.ts:1-20]()

### Notification System
The `NotificationBell` component tracks mentions, replies, and project invites.

*   **SSE Client:** Uses Server-Sent Events (SSE) via `lib/sse-client.ts` for immediate delivery of notifications without polling. [components/collab/notification-bell.tsx:89-94]()
*   **Event Bus:** The backend `lib/event-bus.ts` manages the distribution of notification events across multiple server instances using a Redis bridge if `REDIS_URL` is configured. [lib/event-bus.ts:30-51]()

```mermaid
sequenceDiagram
    participant U1 as User A (Editor)
    participant API as API Server
    participant EB as Event Bus (Redis)
    participant U2 as User B (Director)

    U1->>API: POST /api/comments (with @Director)
    API->>API: createComment (Transaction)
    API->>EB: emitNotification(userId_B)
    EB-->>U2: SSE /api/notifications/stream
    U2->>U2: NotificationBell badge +1
```
**Sources:** [lib/event-bus.ts:82-85](), [app/api/notifications/route.ts:1-47](), [components/collab/notification-bell.tsx:127-140]()

## Implementation Details: `useYjs` Hook

The `useYjs` hook is the primary interface for frontend components to interact with the real-time system.

*   **Initialization:** It creates a `Y.Doc` and connects a `WebsocketProvider` to the `ws-server`. [hooks/use-yjs.ts:15-30]()
*   **State Mapping:** It maps Yjs `Y.Map` or `Y.Array` structures to React state to trigger re-renders.
*   **Awareness:** Handles "presence" data, showing which other users are currently viewing the same project and their cursor positions/selections.

**Sources:** [hooks/use-yjs.ts:1-50](), [components/collab/comment-thread.tsx:22-48]()

---

# Page: HyperFrames Agent Skills

# HyperFrames Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- VERSIONS.md
- assets/v6/characters.png
- assets/v6/cinema-timeline.png
- assets/v6/dashboard.png
- assets/v6/director-console.png
- assets/v6/health.png
- assets/v6/story-intake.png
- assets/v6/styles.png
- assets/v6/team.png
- assets/v6/wind-comic-v6-tour.gif
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/modelscope-intro.md
- docs/modelscope-profile.md
- docs/screenshots/v12/01-my-projects-manage.png
- docs/screenshots/v12/02-my-assets-manage.png
- docs/screenshots/v12/03-api-health-model-radar.png
- docs/screenshots/v12/04-pull-sheet-replicate.png
- docs/screenshots/v12/05-pacing-hook-audit.png
- docs/screenshots/v12/06-edit-style-instruction.png
- docs/screenshots/v12/07-clip-audio-preview.png
- package.json
- scripts/capture-v12.mjs
- services/agents/editor-agent.ts
- services/agents/writer-agent.ts
- services/hybrid-orchestrator.ts
- services/video-composer.ts
- tests/v12-139-no-speech-as-music.test.ts
- tests/v12-165-language-chain.test.ts
- tests/v12-166-language-guard.test.ts

</details>



The HyperFrames system in Wind Comic represents a specialized multi-agent skill architecture located in the `.agents/` directory. Unlike the primary drama pipeline, which focuses on narrative storytelling and character consistency, HyperFrames agents are designed for specific video production tasks such as high-impact marketing videos, product launches, and automated captioning systems.

This system leverages the **HybridOrchestrator** [services/hybrid-orchestrator.ts:94-94]() to coordinate specialized agents like the **Writer** [services/agents/writer-agent.ts:1-1]() and **Editor** [services/agents/editor-agent.ts:1-1]() through a skill-based plugin architecture.

### HyperFrames Concept to Code Mapping

The following diagram illustrates how natural language production requirements are translated into specific code entities and agents within the HyperFrames ecosystem.

**Production-to-Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Make a product launch video'"]
        NL2["'Add cinematic captions'"]
        NL3["'Create a faceless explainer'"]
    end

    subgraph "Code Entity Space (.agents/)"
        Skill1["product-launch-video skill"]
        Skill2["embedded-captions skill"]
        Skill3["faceless-explainer skill"]
        
        Orch["HybridOrchestrator"]
        Writer["WriterAgent"]
        Editor["EditorAgent"]
    end

    NL1 --> Skill1
    NL2 --> Skill2
    NL3 --> Skill3

    Skill1 --> Orch
    Skill2 --> Orch
    
    Orch --> Writer
    Orch --> Editor
    
    style Skill1 stroke-dasharray: 5 5
    style Skill2 stroke-dasharray: 5 5
    style Skill3 stroke-dasharray: 5 5
```
Sources: [services/hybrid-orchestrator.ts:19-20](), [package.json:36-38]()

---

### Core Skill Components

The HyperFrames system is built upon three primary pillars that distinguish it from the standard drama generation:

1.  **Specialized Identity Catalog**: A set of predefined visual identities (e.g., "Editorial", "Neon", "Glitch") that dictate the visual language of the output.
2.  **Matte-Occlusion Pipeline**: A technical rendering process that allows for complex visual layering, particularly for the embedded-captions skill.
3.  **Visual DNA Languages**: A set of "Visual DNA" definitions that ensure consistency across marketing assets, utilizing the same DNA extraction logic found in the drama pipeline [services/hybrid-orchestrator.ts:205-207]().

| Skill | Primary Agent | Key Output |
| :--- | :--- | :--- |
| **Embedded Captions** | EditorAgent | ASS/Karaoke Subtitles + Matte Renders |
| **Product Launch** | WriterAgent | Multi-scene Storyboard + Design System |
| **Faceless Explainer** | DirectorAgent | Stock-footage integration + VO |

Sources: [services/hybrid-orchestrator.ts:48-56](), [services/video-composer.ts:130-132]()

---

### Embedded Captions Skill
The Embedded Captions skill is a high-performance subtitle and visual effects engine. It moves beyond simple text overlays by utilizing a 17-identity **CATALOG** and three distinct rendering engines: Standard, Cinematic, and Theme. 

The pipeline follows a specific sequence:
1.  **HyperFrames Definition**: The AI defines the visual style.
2.  **prepare.sh**: Shell script for asset preparation.
3.  **plan.json**: The technical blueprint for the render.
4.  **FFmpeg Render**: The final composition using `fluent-ffmpeg` [services/video-composer.ts:12-13]().

For details, see [Embedded Captions Skill](#12.1).

---

### Product Launch & Marketing Skills
The Product Launch skill is optimized for commercial conversion. It follows a structured pipeline:
*   **Capture**: Initial asset ingestion.
*   **Design System**: Deriving a visual language from the product.
*   **Story Design**: Utilizing McKee-based narrative structures [services/hybrid-orchestrator.ts:23-29]() for hooks and CTAs.
*   **Finalize**: Assembly via the **VideoComposer** [services/video-composer.ts:2-3]().

This skill was used to generate the `wc-promo` video found in the `assets/promo/` directory [README.md:30-31]().

For details, see [Product Launch Video & Other Skills](#12.2).

---

### System Orchestration Flow

The HyperFrames agents operate within the `HybridOrchestrator` but bypass the standard drama "beat sheet" in favor of "production plans."

**HyperFrames Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant HO as HybridOrchestrator
    participant Skill as HyperFrames Skill
    participant VC as VideoComposer

    User->>HO: Trigger Skill (e.g. Launch Video)
    HO->>Skill: Load specialized Prompting Logic
    Skill->>HO: Return Production Plan
    HO->>HO: Execute Asset Generation (Images/Video)
    HO->>VC: Send plan.json for FFmpeg Assembly
    VC->>User: Return final.mp4
```
Sources: [services/hybrid-orchestrator.ts:70-73](), [services/video-composer.ts:145-154]()

---

### Related Pages
- [Multi-Agent Pipeline & HybridOrchestrator](#2.1) — Details on the core orchestrator that HyperFrames extends.
- [Video Composer & FFmpeg Pipeline](#6.1) — The rendering engine used by all HyperFrames skills.
- [Embedded Captions Skill](#12.1) — Deep dive into the captioning engine.
- [Product Launch Video & Other Skills](#12.2) — Deep dive into marketing-specific agents.

---

# Page: Embedded Captions Skill

# Embedded Captions Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- VERSIONS.md
- [app/api/projects/[id]/localize/route.ts](app/api/projects/[id]/localize/route.ts)
- [app/api/projects/[id]/recompose/route.ts](app/api/projects/[id]/recompose/route.ts)
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/modelscope-intro.md
- lib/ass-karaoke.ts
- lib/caption-style.ts
- lib/end-card.ts
- package.json
- services/agents/editor-agent.ts
- services/agents/writer-agent.ts
- services/hybrid-orchestrator.ts
- services/video-composer.ts
- tests/v12-117-karaoke-wrap.test.ts
- tests/v12-139-no-speech-as-music.test.ts
- tests/v12-165-language-chain.test.ts
- tests/v12-166-language-guard.test.ts
- tests/v12-187-localize.test.ts
- tests/v12-51-end-card-auto.test.ts
- tests/v12-54-ass-karaoke.test.ts
- tests/v12-68-karaoke-tts-align.test.ts
- tests/v12-79-safe-area.test.ts

</details>



The **Embedded Captions Skill** is a specialized HyperFrames agent capability designed to handle the visual delivery of text in short-form drama and commercial video. Unlike standard video generation models that often produce garbled CJK (Chinese, Japanese, Korean) characters, this skill utilizes a **Matte-Occlusion Pipeline** to burn high-fidelity, deterministic captions into the final MP4 using FFmpeg and professional typography standards.

## 1. The 17-Identity CATALOG

The skill is built upon a curated **CATALOG** of 17 distinct visual identities. These identities define the "DNA" of the video, governing typography, color palettes, and layout behaviors.

### DNA Visual Languages
| Identity | Visual Language / Characteristics |
| :--- | :--- |
| **Cream** | Soft, high-key, pastel aesthetics; elegant serif captions. |
| **Ink** | Traditional CJK calligraphy style; "Warm Ink Black" and Gold theme. |
| **Editorial** | Magazine-style layouts; high-contrast bold sans-serif. |
| **Keynote** | Clean, professional presentation style; bottom-third alignment. |
| **Documentary** | Minimalist, thin white text with subtle drop shadows. |
| **Loud** | High-energy, large-scale typography; bright primary colors. |
| **Neon** | Cyberpunk aesthetic; glowing text with outer-glow filters. |
| **Glitch** | Distorted, chromatic aberration effects on text. |
| **Chrome** | Metallic, reflective textures; futuristic wide fonts. |
| **Velocity** | Dynamic, slanted text; motion-blur friendly positioning. |

**Sources:** `lib/caption-style.ts`, `docs/MARKETING-zh.md:104-106`()

---

## 2. The Matte-Occlusion Pipeline

To ensure zero-error text rendering, the system separates the video generation from the text rendering. This prevents the "hallucinated glyph" problem common in AI video engines like MiniMax or Kling [lib/end-card.ts:4-8]().

### Data Flow: Idea to Rendered MP4

```mermaid
graph TD
    A["Natural Language Idea"] -- "Director Agent" --> B["HyperFrames Plan"]
    B -- "prepare.sh" --> C["plan.json (Identity DNA)"]
    C -- "video-composer.ts" --> D["FFmpeg Filter Graph"]
    D -- "libass / drawtext" --> E["Final MP4 with Embedded Captions"]
    
    subgraph "Natural Language Space"
    A
    end
    
    subgraph "Code Entity Space"
    B["DirectorPlan (types/agents.ts)"]
    C["CaptionPreset (lib/caption-style.ts)"]
    D["composeVideo (services/video-composer.ts)"]
    end
```

### Key Implementation Steps
1.  **HyperFrames Planning**: The `Director` agent selects a `captionStyle` (e.g., `bold`, `social`, `karaoke`) based on the project theme [app/api/projects/[id]/recompose/route.ts:34-35]().
2.  **Preparation**: The `prepare.sh` script (or equivalent logic) initializes the `plan.json`, mapping dialogue lines to specific timestamps and visual presets.
3.  **Matte Rendering**: Instead of letting the AI model "draw" text, the pipeline uses `--no text --no chinese` negative prompts to ensure a clean visual plate [lib/end-card.ts:65-66]().
4.  **FFmpeg Burning**: The `video-composer.ts` uses `drawtext` and `subtitles` filters to burn text into the video with precise safe-area awareness [services/video-composer.ts:23-27]().

**Sources:** `services/video-composer.ts:129-132`(), `lib/end-card.ts:1-12`(), `app/api/projects/[id]/recompose/route.ts:34-35`()

---

## 3. The Three Engines

The skill operates across three distinct rendering "engines" that dictate how captions interact with the frame:

| Engine | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Standard** | Basic subtitles at the bottom-center. | Uses standard `libass` formatting. |
| **Cinematic** | Wide-aspect letterboxed captions. | Adjusts `y` coordinate based on `aspect` [lib/end-card.ts:159-165](). |
| **Theme** | Stylized, dynamic overlays (e.g., Glitch/Neon). | Complex filter chains in `video-composer.ts`. |

**Sources:** `lib/caption-style.ts`(), `services/video-composer.ts:133-137`()

---

## 4. Visual QA Checklist

Before a project is finalized, it passes through a Visual QA (Quality Assurance) gate. This ensures the embedded captions meet platform-specific requirements.

### Technical Validation Flow

```mermaid
sequenceDiagram
    participant P as Producer Agent
    participant C as Video Composer
    participant V as Vision Audit
    
    P->>C: call composeVideo(options)
    Note over C: Apply platform safe-areas (Douyin/Tiktok)
    C->>V: Generate Preview Frame
    V->>V: evaluateShotStyle(DNA Match)
    V->>V: Check text readability vs Background
    alt Score < 70
        V->>C: Adjust Contrast/Position
    else Score >= 70
        V->>P: Publish Ready
    end
```

### Checklist Criteria
*   **Safe-Area Compliance**: Captions must avoid Douyin/TikTok UI overlays (e.g., `platform: 'douyin'`) [app/api/projects/[id]/recompose/route.ts:35-37]().
*   **Contrast Guard**: Text must remain readable against the generated video background.
*   **Karaoke Alignment**: For musical or high-paced content, captions must sync with the `voiceoverDurations` map [services/video-composer.ts:131-132]().
*   **Compliance Sanitization**: Commercial copy is scrubbed against advertising laws using `sanitizeAdCopy` [app/api/projects/[id]/recompose/route.ts:81-85]().

**Sources:** `lib/ad-compliance.ts`(), `services/video-composer.ts:132-136`(), `app/api/projects/[id]/recompose/route.ts:78-85`()

---

## 5. Commercial Hook & End Cards

For commercial "Product Launch" videos, the skill generates structured **Hook Cards** (opening 2s) and **End Cards** (CTA).

*   **Hook Card**: Derived from the first dialogue or a specific "hook line" to maximize retention [lib/end-card.ts:120-125]().
*   **End Card**: Features a title, slogan, and duration (default 3.2s) to drive conversions [lib/end-card.ts:15-19]().
*   **Logic**: The system uses `ensureCtaEnding` to guarantee a call-to-action is present in the final shots [lib/end-card.ts:41-45]().

**Sources:** `lib/end-card.ts:15-25`(), `lib/end-card.ts:120-125`()

---

# Page: Product Launch Video & Other Skills

# Product Launch Video & Other Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- VERSIONS.md
- app/api/comic/compose/route.ts
- app/api/mv/compose/route.ts
- app/dashboard/comic/page.tsx
- app/dashboard/mv/page.tsx
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/modelscope-intro.md
- lib/mv-compose-plan.ts
- package.json
- services/agents/editor-agent.ts
- services/agents/writer-agent.ts
- services/hybrid-orchestrator.ts
- services/video-composer.ts
- tests/v12-139-no-speech-as-music.test.ts
- tests/v12-165-language-chain.test.ts
- tests/v12-166-language-guard.test.ts
- tests/v12-254-mv-real-clips.test.ts

</details>



This section covers specialized creation workflows within Wind Comic that extend beyond the core narrative drama pipeline. These include the `product-launch-video` skill, the Music Video (MV) system, and the Motion Comic (Comic-to-Video) transformation engine.

## 1. Product Launch Video Skill

The product launch video skill is part of the HyperFrames-based agent skill system located in the `.agents/` directory [README.md:195-200](). It utilizes a structured pipeline to transform product specifications and brand assets into cinematic promotional content.

### Implementation Pipeline
The skill follows a linear execution model:
1.  **Capture**: Initial ingestion of product features, target audience, and USP (Unique Selling Proposition).
2.  **Design System**: Extraction of brand colors, typography, and visual "DNA" to ensure consistency.
3.  **Story Design**: Generation of a high-impact script using the Writer agent's McKee-based logic [README.md:51-54]().
4.  **Audio**: Synthesis of voiceovers and selection of BGM using the `TTSService` and `MiniMax` music engine [README.md:35-37]().
5.  **Visual Design**: Creation of canonical key-art frames (Style Bible) to lock the visual identity [README.zh-CN.md:90-94]().
6.  **Scenes**: Detailed environment and prop design for each shot.
7.  **Finalize**: FFmpeg-based assembly via the `video-composer.ts` module [services/video-composer.ts:1-10]().

### The wc-promo Project
The `videos/` directory contains the `wc-promo` project, which serves as the reference implementation for this skill. It demonstrates:
*   Real cinematic footage woven with motion graphics [README.md:35-37]().
*   Integration of 8 distinct art styles within a single promotional narrative.
*   Automated English narration and score synchronization.

## 2. Music Video (MV) & Beat-Sync

The MV system allows users to generate videos where shot transitions are mathematically aligned to the BPM (Beats Per Minute) of a music track [app/dashboard/mv/page.tsx:4-11]().

### Technical Data Flow
The `mv-plan` and `mv-compose-plan` libraries handle the temporal logic:
*   **BPM-based Timing**: Calculates `startSec` and `endSec` for each shot so that cuts land precisely on beats [app/dashboard/mv/page.tsx:17-24]().
*   **Chorus Encryption**: The system "encrypts" the chorus sections by increasing shot density (cutting every 2-4 beats instead of 8) to match higher musical energy [app/dashboard/mv/page.tsx:26-34]().
*   **Composition**: Supports two modes:
    1.  **Still Mode**: Applies Ken Burns animations to static images.
    2.  **Video Mode**: Clips existing video assets to match the calculated beat durations [app/dashboard/mv/page.tsx:50-55]().

### MV Orchestration Diagram
The following diagram illustrates the flow from BPM input to the final FFmpeg assembly.

**Music Video Beat-Sync Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Music Idea & BPM"]
    end

    subgraph "Code Entity Space"
        Route["/api/mv/plan"]
        PlanLib["mv-plan.ts"]
        ComposeRoute["/api/mv/compose"]
        Composer["video-composer.ts"]
        
        Input --> Route
        Route --> PlanLib
        PlanLib -- "MvShot[]" --> ComposeRoute
        ComposeRoute --> Composer
        Composer -- "FFmpeg xfade" --> FinalMP4["final_mv.mp4"]
    end
```
Sources: [app/dashboard/mv/page.tsx:4-11](), [services/video-composer.ts:102-115]().

## 3. Motion Comic & Image-to-Video (U2V)

The Motion Comic workflow converts static comic pages into episodic video content using a specialized segmentation and animation pipeline [app/dashboard/comic/page.tsx:4-12]().

### Panel Segmentation (Projection Method)
The system uses a "Projection Method" implemented in the `/api/comic/panels` endpoint to detect panel boundaries:
*   **Horizontal/Vertical Scanning**: Analyzes pixel density to find gutters (white space) between panels [app/dashboard/comic/page.tsx:11-12]().
*   **Sharp Cropping**: Once boundaries are identified, the `sharp` library is used to extract individual panels as standalone high-resolution images [app/dashboard/comic/page.tsx:153-166]().

### Animation & Handoff
*   **U2V Dashboard**: Panels are handed off to the Image-to-Video (U2V) workflow where motion is applied.
*   **FLF Interpolation**: Uses First-Last-Frame interpolation to ensure smooth transitions between panels [VERSIONS.md:84-85]().
*   **Dynamic Sequencing**: The `video-composer.ts` joins the animated panels with specialized "comic-style" transitions [app/api/comic/compose/route.ts]().

### Comic-to-Video Pipeline Diagram
This diagram shows the transition from a single image file to a sequenced video.

**Comic Panel Processing Pipeline**
```mermaid
graph LR
    subgraph "Input Layer"
        Img["Source Comic Image"]
    end

    subgraph "Processing Layer"
        PanelDet["/api/comic/panels"]
        Cropper["/api/comic/crop (sharp)"]
        U2V["u2v-service"]
    end

    subgraph "Output Layer"
        Concat["video-composer.ts"]
        Final["Motion Comic MP4"]
    end

    Img --> PanelDet
    PanelDet -- "Panel[] Bounding Boxes" --> Cropper
    Cropper -- "Cropped Images" --> U2V
    U2V -- "VideoClips" --> Concat
    Concat --> Final
```
Sources: [app/dashboard/comic/page.tsx:4-12](), [app/dashboard/comic/page.tsx:153-166](), [services/video-composer.ts:117-143]().

## 4. Specialized Skills (Faceless Explainer & Motion Graphics)

Beyond drama and MVs, the HyperFrames system supports "Faceless" content generation:
*   **Faceless-Explainer**: A skill designed for educational or "top 10" style videos where the narrator is not shown. It prioritizes B-roll selection and high-legibility subtitle burning using the `libass` filter in FFmpeg [README.md:63-66]().
*   **Motion-Graphics**: Utilizes the `impact-sfx` library to procedurally generate percussive sound effects synchronized with visual hits (e.g., text pop-ups or transitions) [services/video-composer.ts:30-34]().
*   **Language Resilience**: The pipeline includes a target language detection system that ensures script, TTS, and subtitles are locked to the same locale (e.g., Russian, Japanese, Korean) while keeping visual prompts in English for better model compatibility [services/hybrid-orchestrator.ts:79-82](), [tests/v12-165-language-chain.test.ts:41-49]().

### Technical Summary Table

| Skill | Primary Code Entry | Core Technology | Output Type |
| :--- | :--- | :--- | :--- |
| **Product Launch** | `.agents/product-launch-video` | HyperFrames + Style Bible | Cinematic Promo |
| **Music Video** | `app/dashboard/mv/page.tsx` | BPM/Beat-Sync Logic | Rhythmic Video |
| **Motion Comic** | `app/dashboard/comic/page.tsx` | Projection Method + Sharp | Dynamic Manga |
| **Faceless Explainer** | `services/agents/writer-agent.ts` | Narrative Trope Constraints | Educational/B-Roll |

Sources: [README.md:195-200](), [app/dashboard/mv/page.tsx:4-11](), [app/dashboard/comic/page.tsx:4-12](), [services/agents/writer-agent.ts:14-34]().

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/dependabot.yml
- .github/workflows/ci.yml
- app/api/auth/lib.ts
- [app/api/projects/[id]/pull-sheet/replicate/route.ts](app/api/projects/[id]/pull-sheet/replicate/route.ts)
- [app/api/projects/[id]/pull-sheet/save-template/route.ts](app/api/projects/[id]/pull-sheet/save-template/route.ts)
- app/api/short-video/plan/route.ts
- app/api/tools/url-to-brief/route.ts
- app/dashboard/page.tsx
- app/dashboard/short-video/page.tsx
- app/globals.css
- components/create/language-picker.tsx
- components/project/replicate-workbench.tsx
- docs/stage19-pull-replicate-plan.md
- e2e/a11y.spec.ts
- e2e/asset-ledger.spec.ts
- e2e/auth-session.spec.ts
- e2e/demo-project.spec.ts
- e2e/first-run-guide.spec.ts
- e2e/journey.spec.ts
- e2e/publish.spec.ts
- e2e/pull-sheet-replicate.spec.ts
- e2e/pull-sheet.spec.ts
- e2e/retention.spec.ts
- e2e/smoke.spec.ts
- e2e/voice-retake.spec.ts
- lib/consumer-gate/baseline.json
- lib/consumer-gate/baseline.ts
- lib/consumer-gate/contracts.ts
- lib/consumer-gate/scan.ts
- lib/plan-gate.ts
- lib/replica-fidelity.ts
- lib/short-video.ts
- lib/system-language.ts
- package-lock.json
- playwright.config.ts
- scripts/license-check.mjs
- tests/plan-gate.test.ts
- tests/replica-fidelity.test.ts
- tests/v12-219-secret-hardening.test.ts
- tests/v12-240-consumer-gate.test.ts
- tests/v12-243-provider-reachability.test.ts

</details>



Wind Comic employs a multi-layered testing infrastructure designed to ensure cinematic quality, narrative consistency, and infrastructure security. The strategy balances fast feedback via unit tests with high-fidelity validation using Playwright E2E suites and a hermetic mock mode for zero-cost development.

## 1. Test Infrastructure Overview

The codebase maintains a strict separation between unit/integration tests and end-to-end (E2E) journeys.

### 1.1 Test Runners & Tools
| Tier | Tool | Purpose | File Count |
|:---|:---|:---|:---|
| **Unit / Integration** | [Vitest](https://vitest.dev/) | Logic validation, repository tests, security gates | ~425 files |
| **E2E / Smoke** | [Playwright](https://playwright.dev/) | Multi-step user journeys, accessibility (Axe), cross-browser | ~20 specs |
| **Security Gate** | Custom Script | Static analysis for SSRF/Secret bypasses | `scripts/consumer-gate.mjs` |

### 1.2 Hermetic Mock Mode (`MOCK_ENGINES=1`)
To allow development and CI testing without incurring AI provider costs or hitting rate limits, the system implements a "Hermetic Mock Mode" [e2e/journey.spec.ts:8-9]().
*   **Behavior**: When enabled, LLM, Image, and Video providers return deterministic mock responses.
*   **Asset Routing**: Mock assets are served via `/api/mock-assets/*` instead of real external URLs [e2e/journey.spec.ts:12-13]().
*   **CI Usage**: The `e2e` job in GitHub Actions uses this mode to verify the "One idea → one film" pipeline without real keys [.github/workflows/ci.yml:107-108]().

### 1.3 Database Isolation
Tests utilize per-process SQLite isolation to prevent state leakage.
*   **Unit Tests**: Vitest runners typically initialize an in-memory or temporary SQLite instance.
*   **E2E Setup**: The `mintDemoSession` helper directly queries the test database to generate valid JWTs for the `demo@qfmanju.ai` user [e2e/journey.spec.ts:16-21]().

Sources: [e2e/journey.spec.ts:5-14](), [.github/workflows/ci.yml:41-43](), [.github/workflows/ci.yml:104-112]()

---

## 2. Security & Consumer Gates

Wind Comic uses a "Consumer Gate" (门禁) system to prevent security regressions where a developer updates a guard/parsing layer but forgets to update the consumption site.

### 2.1 Static Analysis (Consumer Gate)
The `GateContract` system [lib/consumer-gate/contracts.ts:31-53]() defines invariants that are checked during CI [.github/workflows/ci.yml:77-79]().

**Key Security Contracts:**
*   **SSRF Protection**: Forbids raw `fetch()` calls in `lib/`, `services/`, and `app/api/`. All outbound traffic must use `safeFetch` [lib/consumer-gate/contracts.ts:80-85]().
*   **Secret Hardening**: Enforces that `JWT_SECRET` cannot be a weak default (e.g., `change_me...`) in production [app/api/auth/lib.ts:16-32]().
*   **Plan Gate Bypass**: Ensures `PLAN_GATE_DISABLED=1` is ignored in production environments [lib/plan-gate.ts:56-62]().

### 2.2 Runtime Guard Verification
Certain gaps cannot be caught by static analysis (e.g., IPv6 variants or provider reachability). These are documented in `RUNTIME_ONLY_GAPS` and covered by specific Vitest files [lib/consumer-gate/contracts.ts:59-76]().

**Gate Logic Flow:**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["scripts/consumer-gate.mjs"] --> B["lib/consumer-gate/scan.ts"]
        B --> C["lib/consumer-gate/contracts.ts"]
        D["lib/ssrf-guard.ts"]
        E["app/api/auth/lib.ts"]
    end

    subgraph "Natural Language Space"
        F["Rule: Outbound fetch must use safeFetch"]
        G["Rule: Production JWT must be strong"]
    end

    C -- "Defines RegExp" --> F
    C -- "Defines Weak List" --> G
    B -- "stripComments()" --> D
    B -- "auditEnvSwitches()" --> E
    A -- "Fails CI if violated" --> H["GitHub Actions CI"]
```
Sources: [lib/consumer-gate/contracts.ts:1-29](), [lib/consumer-gate/scan.ts:29-62](), [app/api/auth/lib.ts:38-63](), [lib/plan-gate.ts:43-69]()

---

## 3. Key Test Patterns

### 3.1 The "Journey" E2E Test
The `journey.spec.ts` file validates the core value proposition: **Login → Create → ROLL → Production → Export**.

**Implementation Details:**
1.  **Auth Injection**: Injects JWT and user metadata into `localStorage` via `page.addInitScript` to bypass the login UI [e2e/journey.spec.ts:52-59]().
2.  **Queue Awareness**: Polls `/api/pipeline-jobs` to wait for a free worker slot before clicking "ROLL" [e2e/journey.spec.ts:77-86]().
3.  **Asset Verification**: Polls the project assets until mock video clips appear, ensuring the pipeline worker successfully processed the request [e2e/journey.spec.ts:103-108]().

### 3.2 Environment Hardening Tests
The `tests/v12-219-secret-hardening.test.ts` file uses `process.env` manipulation to verify that the system fails-fast under insecure configurations.

| Test Case | Environment | Input | Expected Result |
|:---|:---|:---|:---|
| Weak JWT Secret | `production` | `change_me...` | `throw Error` [tests/v12-219-secret-hardening.test.ts:38-42]() |
| Plan Gate Bypass | `production` | `PLAN_GATE_DISABLED=1` | `ok: false` (Gate stays active) [tests/v12-219-secret-hardening.test.ts:99-105]() |
| Multi-process E2E | `test` | `e2e-fixture-secret` | `jwt.verify` success (Shared key support) [tests/v12-219-secret-hardening.test.ts:76-83]() |

### 3.3 CI Pipeline Structure
The CI workflow [.github/workflows/ci.yml]() is split into four parallelizable jobs:
1.  **Test + Typecheck**: Runs `vitest` and `tsc` [.github/workflows/ci.yml:16-41]().
2.  **Security + License**: Audits `npm` vulnerabilities and runs the `consumer-gate` and `license-check` scripts [.github/workflows/ci.yml:48-79]().
3.  **E2E Smoke**: Runs Playwright with `MOCK_ENGINES=1` [.github/workflows/ci.yml:80-112]().
4.  **Build**: Verifies Next.js compilation [.github/workflows/ci.yml:121-140]().

**Pipeline Data Flow:**
```mermaid
graph LR
    subgraph "CI Pipeline (.github/workflows/ci.yml)"
        J1["Typecheck & Unit Tests"]
        J2["Security & License Check"]
        J3["E2E Smoke (Playwright)"]
        J4["Next.js Build"]
    end

    subgraph "Entities"
        SC["scripts/consumer-gate.mjs"]
        LC["scripts/license-check.mjs"]
        JS["e2e/journey.spec.ts"]
    end

    J2 --> SC
    J2 --> LC
    J3 --> JS
    J3 -- "MOCK_ENGINES=1" --> JS
```
Sources: [e2e/journey.spec.ts:38-124](), [tests/v12-219-secret-hardening.test.ts:1-120](), [.github/workflows/ci.yml:1-144]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/dependabot.yml
- .github/workflows/ci.yml
- README.md
- README.zh-CN.md
- ROADMAP.md
- VERSIONS.md
- app/api/auth/lib.ts
- app/api/comic/compose/route.ts
- app/api/create-stream/route.ts
- app/api/cron/run-scheduled-publishes/route.ts
- app/api/health/providers/route.ts
- app/api/mv/compose/route.ts
- [app/api/projects/[id]/publish/route.ts](app/api/projects/[id]/publish/route.ts)
- [app/api/projects/[id]/timeline/route.ts](app/api/projects/[id]/timeline/route.ts)
- [app/api/series/[id]/drama-package/route.ts](app/api/series/[id]/drama-package/route.ts)
- app/api/tools/url-to-brief/route.ts
- app/dashboard/comic/page.tsx
- app/dashboard/create/page.tsx
- app/dashboard/mv/page.tsx
- app/dashboard/usage/page.tsx
- [app/projects/[id]/page.tsx](app/projects/[id]/page.tsx)
- components/nodes/storyboard-node.tsx
- components/project/cinema-timeline.tsx
- components/project/continuity-console.tsx
- components/project/distribution-panel.tsx
- components/project/drama-package-button.tsx
- components/project/emotion-rhythm-chart.tsx
- components/project/pacing-chart.tsx
- components/project/shot-workshop-tab.tsx
- components/sidebar.tsx
- db/schema.pg.sql
- docs/MARKETING-en.md
- docs/MARKETING-zh.md
- docs/modelscope-intro.md
- docs/stage21-asset-consistency-plan.md
- e2e/publish.spec.ts
- hooks/use-locale.ts
- lib/character-dna.ts
- lib/config.ts
- lib/consumer-gate/baseline.ts
- lib/create-pipeline.ts
- lib/db.ts
- lib/drama-package.ts
- lib/gateway-budget.ts
- lib/hook-audit.ts
- lib/i18n.ts
- lib/language-detect.ts
- lib/llm-client.ts
- lib/llm-health.ts
- lib/mckee-skill.ts
- lib/mv-compose-plan.ts
- lib/narration-timeline.ts
- lib/pacing-audit.ts
- lib/plan-gate.ts
- lib/publish-adapters/douyin.ts
- lib/publish-adapters/index.ts
- lib/publish-adapters/types.ts
- lib/publish-adapters/youtube.ts
- lib/repos/project-repo.ts
- lib/shot-enums.ts
- lib/shot-quality-gate.ts
- lib/subtitle-burn.ts
- lib/timeline-tracks.ts
- lib/video-export.ts
- lib/writer-enhance.ts
- package-lock.json
- package.json
- scripts/license-check.mjs
- services/agents/editor-agent.ts
- services/agents/writer-agent.ts
- services/hybrid-orchestrator.ts
- services/kling.service.ts
- services/lipsync-providers.ts
- services/lipsync.service.ts
- services/minimax.service.ts
- services/video-composer.ts
- tests/plan-gate.test.ts
- tests/v12-120-llm-client-health.test.ts
- tests/v12-127-gateway-budget.test.ts
- tests/v12-13-0-action-pacing.test.ts
- tests/v12-134-language-select.test.ts
- tests/v12-139-no-speech-as-music.test.ts
- tests/v12-142-shot-enums.test.ts
- tests/v12-149-engine-weather.test.ts
- tests/v12-165-language-chain.test.ts
- tests/v12-166-language-guard.test.ts
- tests/v12-179-180-lang-quality.test.ts
- tests/v12-186-i18n-locale.test.ts
- tests/v12-189-douyin-adapter.test.ts
- tests/v12-209-i18n-batch.test.ts
- tests/v12-212-lipsync-subtitle.test.ts
- tests/v12-213-4k-koru.test.ts
- tests/v12-215-realtest-findings.test.ts
- tests/v12-219-secret-hardening.test.ts
- tests/v12-225-agent-contracts.test.ts
- tests/v12-254-mv-real-clips.test.ts
- tests/v12-6-0-beat-sheet.test.ts
- tests/v12-61-llm-fallback-health.test.ts
- tests/v12-75-gate-config.test.ts
- tests/v12-83-vision-fallback.test.ts
- tests/v12-94-openrouter-tier.test.ts
- tests/v2-21-character-dna.test.ts
- tests/v2-21-lipsync.test.ts
- tests/v2-21-pacing-audit.test.ts
- tests/v3-1-timeline-tracks.test.ts
- tests/v3-5-subtitle-burn.test.ts
- tests/v3-5-video-export.test.ts
- tests/v5-0-i18n.test.ts
- tests/v6-2-4-narration-timeline.test.ts
- tests/v6-7-provider-health.test.ts
- types/agents.ts

</details>



This glossary defines the technical terms, domain concepts, and abbreviations specific to the **Wind Comic** codebase. It serves as a reference for onboarding engineers to understand the multi-agent pipeline and the underlying infrastructure.

## Core Concepts & Pipeline Roles

### 8-Agent Pipeline
The core orchestration logic that transforms a single text prompt into a finished film. Each agent is a specialized LLM-driven process with a strict contract defined in the `AgentRole` type.
*   **Director**: Orchestrates the overall story beats and visual style [services/hybrid-orchestrator.ts:9-12]().
*   **Writer**: Applies the **McKee Methodology** (Expectation Gaps, Three-Act structure) to generate the script [lib/mckee-skill.ts:23-29]().
*   **Character Designer**: Extracts **Character DNA** and generates turnaround sheets [lib/producer-enhance.ts:48-50]().
*   **Scene Designer**: Establishes visual anchors for locations [lib/seedance-enhance.ts:37-38]().
*   **Storyboard Artist**: Renders the initial visual frames (storyboards) [services/hybrid-orchestrator.ts:26-27]().
*   **Video Producer**: Converts storyboards into video clips using engines like Kling or MiniMax [services/hybrid-orchestrator.ts:13-17]().
*   **Editor**: Handles J-Cuts, L-Cuts, and BGM synchronization [services/video-composer.ts:102-115]().
*   **Producer**: Performs the final quality gate and budget audit [lib/producer-enhance.ts:54-56]().

### HybridOrchestrator
The central state machine and execution engine located in `services/hybrid-orchestrator.ts`. it manages the lifecycle of a project from `plan` to `complete`, handling retries, fallback routing, and state persistence to the database.
*   **Implementation**: `runCreatePipeline` is the primary entry point [services/hybrid-orchestrator.ts:140-150]().
*   **Sources**: [services/hybrid-orchestrator.ts:1-150](), [types/agents.ts:1-20]().

---

## Technical Domain Terms

### Character DNA
A structured 8-dimensional visual signature (eye shape, jawline, hair, etc.) extracted by a Vision LLM from character turnaround sheets. It is used to ensure visual consistency across shots by injecting these traits into image generation prompts.
*   **Logic**: `extractCharacterDna` (via `lib/character-traits.ts`) [ROADMAP.md:36-37]().
*   **Usage**: Injected via `injectDnaIntoPrompt` in the orchestrator [ROADMAP.md:133-134]().

### Style Bible
A canonical "Key Art" frame generated at the start of a project. This frame is used as a visual reference (`--sref`) for all subsequent shots to prevent style drift.
*   **Logic**: `buildStyleBiblePrompt` [lib/style-bible.ts:40-41]().
*   **Sources**: [README.md:88-90](), [services/hybrid-orchestrator.ts:40-41]().

### Vision Audit (Quality Loop)
An automated quality control step where a Vision LLM scores generated storyboards or video clips against the original script. If a shot scores below a specific threshold (e.g., 70), it triggers an automatic regeneration.
*   **Logic**: `evaluateShotStyle` and `scoreShotConsistency` [ROADMAP.md:116-125]().
*   **Thresholds**: Defined in `CAMEO_RETRY_THRESHOLD` [ROADMAP.md:118-119]().

### Cinema Timeline
The NLE (Non-Linear Editing) interface built with React and Yjs. It supports multi-track editing (Shots, Audio, Subtitles) with real-time collaboration.
*   **Key Component**: `CinemaTimeline` [app/projects/[id]/page.tsx:53-56]().
*   **State Management**: Uses `yjs` for CRDT-based synchronization [package.json:98-99]().

---

## System Architecture Diagrams

### Natural Language to Code Entity Space: The Pipeline
This diagram bridges the conceptual "Agent" roles to the actual functions and services in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Idea / Prompt"]
    end

    subgraph "Code Entity Space"
        B["runCreatePipeline (hybrid-orchestrator.ts)"]
        C["runWriter (writer-agent.ts)"]
        D["CharacterDesigner (producer-enhance.ts)"]
        E["runVideoEngineChain (video-engine-chain.ts)"]
        F["concatVideos (video-composer.ts)"]
    end

    A -->|"Input"| B
    B -->|"Step 1: Script"| C
    B -->|"Step 2: DNA"| D
    B -->|"Step 3: Render"| E
    B -->|"Step 4: Edit"| F
```
**Sources**: [services/hybrid-orchestrator.ts:19-21](), [services/video-composer.ts:102-143](), [lib/video-engine-chain.ts:89-91]().

### Data Flow: Text to Final MP4
This diagram maps the transformation of data through various code modules and persistence layers.

```mermaid
graph LR
    subgraph "Input"
        T["Raw Text"]
    end

    subgraph "Processing"
        P1["script-parser.ts"]
        P2["hybrid-orchestrator.ts"]
        P3["video-composer.ts"]
    end

    subgraph "Persistence"
        DB[("lib/db.ts (SQLite/PG)")]
        S3[("Asset Storage (persistAsset)")]
    end

    T --> P1
    P1 -->|"ParsedScript"| P2
    P2 -->|"persistBase64ToFile"| S3
    P2 -->|"recordCostLog"| DB
    P2 --> P3
    P3 -->|"final.mp4"| S3
```
**Sources**: [lib/db.ts:1-10](), [services/hybrid-orchestrator.ts:98-116](), [lib/repos/cost-log-repo.ts:78-79](), [lib/script-parser.ts:30-34]().

---

## Technical Abbreviations & Jargon

| Term | Full Name | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **BYO** | Bring Your Own | Refers to the "Bring Your Own Key" philosophy for LLM/Media providers. | [README.md:9-10]() |
| **cref** | Character Reference | An image URL used as a reference for character consistency in diffusion models. | [ROADMAP.md:100-103]() |
| **sref** | Style Reference | An image URL used to lock the artistic style (color, lighting) of a generation. | [lib/style-bible.ts:40-41]() |
| **J-Cut/L-Cut** | - | Audio editing techniques where audio precedes or follows the video transition. | [services/video-composer.ts:133-134]() |
| **SSE** | Server-Sent Events | Used to stream pipeline progress from the server to the frontend `CreationWorkspace`. | [app/dashboard/create/page.tsx:75-80]() |
| **CRDT** | Conflict-free Replicated Data Type | The mathematical foundation for the Yjs real-time collaboration system. | [package.json:98-99]() |
| **VLM** | Vision Language Model | Models like GPT-4o-Vision used for DNA extraction and Vision Audits. | [ROADMAP.md:128-130]() |
| **ffprobe** | - | Part of the FFmpeg suite used for "Film Health" diagnostics (bitrate, fps). | [services/video-composer.ts:75-80]() |

---

## Infrastructure Components

### dual-driver DB
The system supports both **SQLite** (for local development) and **PostgreSQL** (for production). The driver is toggled via the `DB_DRIVER` environment variable.
*   **Implementation**: `lib/db.ts` [VERSIONS.md:6-7]().
*   **Migrations**: Handled via `scripts/pg-migrate.ts` [package.json:28-29]().

### Engine Weather
A real-time monitoring system for AI providers (MiniMax, Kling, etc.). It tracks latency, success rates, and remaining quotas to prevent pipeline failures.
*   **Logic**: `app/api/health/providers/route.ts` [app/api/health/providers/route.ts:1-10]().
*   **UI**: `EngineWeather` component [app/dashboard/create/page.tsx:16-17]().

### serve-file API
A security proxy for serving local or S3-stored assets. It handles HMAC signing and range requests for video streaming.
*   **Logic**: `lib/serve-file-sign.ts` [services/hybrid-orchestrator.ts:2-3]().
*   **Sources**: [services/hybrid-orchestrator.ts:98-116](), [lib/serve-file-sign.ts:1-10]().

**Sources**: [VERSIONS.md:1-48](), [package.json:1-124](), [README.md:1-100](), [ROADMAP.md:1-150](), [services/hybrid-orchestrator.ts:1-200](), [app/projects/[id]/page.tsx:50-65](), [services/video-composer.ts:1-100](), [app/dashboard/create/page.tsx:1-80]().