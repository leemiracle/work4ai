<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 14 Glossary · fetched 2026-11-12 -->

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