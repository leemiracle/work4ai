<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 1 Wind Comic: Overview · fetched 2026-11-12 -->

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

