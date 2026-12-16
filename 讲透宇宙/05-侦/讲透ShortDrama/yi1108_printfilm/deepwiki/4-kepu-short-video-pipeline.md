<!-- source: DeepWiki mcp.deepwiki.com · repo yi1108/printfilm · page 4 Kepu (Short Video) Pipeline · fetched 2026-11-12 -->

# Kepu (Short Video) Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/projects.py
- backend/app/services/pipeline.py
- backend/tests/test_project_runtime_view.py
- frontend/src/lib/segmentDuration.ts
- frontend/src/pages/studio/StoryboardPage.tsx

</details>



The Kepu (Science/Short-Video) subsystem provides an end-to-end automated pipeline for generating template-driven science and short-video content from natural language topics. It handles topic expansion, script writing, segmented visual/video generation via Seedance, voice synthesis or native audio handling, and FFmpeg composition into a final deliverable.

For specific implementation details, refer to the following child pages:
- [Pipeline Stages & Project API](#4.1) — `run_pipeline` execution stages, REST API endpoints, Server-Sent Events (SSE) progress streams, regeneration hooks, and runtime view projections.
- [Segment Scripts & Seedance Prompt Building](#4.2) — Segment script formatting, `@duration` clamps (3–12s per segment, ≤30s per shot), production cues, and `build_seedance_prompt`.
- [FFmpeg Composition](#4.3) — `compose_project`, per-shot muxing, Ken Burns effect, dynamic subtitle generation, BGM mixing, and SIGTERM retry handling.

---

## Architecture & Pipeline Overview

The Kepu pipeline is orchestrated in-process and driven by the task execution platform (`backend/app/services/pipeline.py`). Projects move sequentially through distinct billing and generation phases: script generation, asset (image) creation, video generation, and final composition.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Topic["User Topic / Brief"]
        Expand["AI Expand Content\nbackend/app/api/projects.py"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Pipeline["run_pipeline\nbackend/app/services/pipeline.py"]
        Stages["Kepu Stages\nbackend/app/services/kepu_stages.py"]
        Segments["Segment Planning\nbackend/app/services/seedance_segments.py"]
        Composer["FFmpeg Composition\nbackend/app/services/ffmpeg_compose.py"]
    end

    Topic --> Expand
    Expand --> Pipeline
    Pipeline --> Stages
    Stages --> Segments
    Segments --> Composer
```

Sources:
- `backend/app/services/pipeline.py:1-50`
- `backend/app/api/projects.py:108-148`

---

## Pipeline Stages & Project API

Projects progress through a sequence of stages managed via REST endpoints in `backend/app/api/projects.py` and orchestrated by `run_pipeline`. Real-time progress is broadcast over SSE, and runtime view projection handles fallback states when active tasks modify project statuses.

For complete documentation on stage progression, project REST routes, SSE events, and regeneration endpoints, see [Pipeline Stages & Project API](#4.1).

```mermaid
graph TD
    Draft["ProjectStatus.DRAFT"] --> ScriptReady["ProjectStatus.SCRIPT_READY"]
    ScriptReady --> Imaging["ProjectStatus.IMAGING"]
    Imaging --> ImageReady["ProjectStatus.IMAGE_READY"]
    ImageReady --> Videoing["ProjectStatus.VIDEOING"]
    Videoing --> VideoReady["ProjectStatus.VIDEO_READY"]
    VideoReady --> Composing["ProjectStatus.COMPOSING"]
    Composing --> Done["ProjectStatus.DONE"]
```

Sources:
- `backend/app/api/projects.py:58-80`
- `backend/tests/test_project_runtime_view.py:1-52`

---

## Segment Scripts & Seedance Prompt Building

Kepu shots use structured segment scripts (`segment_script`) containing duration tags (`@duration:4`), production cues (`【字幕】`, `【BGM】`), and narration strings. The frontend and backend validate these durations to ensure single segments fall between 3 and 12 seconds, with total shot durations bounded at 30 seconds.

For details on parsing rules, clamp constraints, production cues, and `build_seedance_prompt`, see [Segment Scripts & Seedance Prompt Building](#4.2).

```mermaid
graph TD
    RawScript["Segment Script Text\nfrontend/src/lib/segmentDuration.ts"] --> Parse["parseSegmentScript\nbackend/app/services/seedance_segments.py"]
    Parse --> DurCheck["validateSegmentScriptDuration\n3s <= duration <= 12s\nsum <= 30s"]
    DurCheck --> PromptBuild["build_seedance_prompt"]
```

Sources:
- `frontend/src/lib/segmentDuration.ts:1-118`
- `backend/app/services/seedance_segments.py`

---

## FFmpeg Composition

Once all shot assets and audio tracks are generated, `compose_project` handles the final muxing stage. It applies Ken Burns effects to static images, overlays synchronized subtitles, mixes background music (BGM) with speech tracks, and automatically retries upon SIGTERM interruptions.

For comprehensive details on composition options, per-shot muxing, and error recovery, see [FFmpeg Composition](#4.3).

```mermaid
graph TD
    Shots["Shot Media Assets\nShotMedia"] --> Compose["compose_project\nbackend/app/services/ffmpeg_compose.py"]
    Compose --> KenBurns["Ken Burns / Pan-Zoom"]
    Compose --> Subtitles["Subtitle Overlay"]
    Compose --> BGM["BGM Mixing & Ducking"]
    Compose --> Final["Final Video Deliverable"]
```

Sources:
- `backend/app/services/pipeline.py:18-27`
- `backend/app/services/ffmpeg_compose.py`

---

