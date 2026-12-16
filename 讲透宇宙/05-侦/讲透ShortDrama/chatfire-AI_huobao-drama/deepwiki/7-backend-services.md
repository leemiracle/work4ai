<!-- source: DeepWiki mcp.deepwiki.com · repo chatfire-AI/huobao-drama · page 7 Backend Services · fetched 2026-11-12 -->

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/agents/tools/voice-tools.ts
- backend/src/db/schema.ts
- backend/src/index.ts
- backend/src/routes/compose.ts
- backend/src/routes/merge.ts
- backend/src/services/ai.ts
- backend/src/services/ffmpeg-compose.ts
- backend/src/services/ffmpeg-merge.ts

</details>



## Purpose and Scope

This document provides a high-level overview of the **Backend Service Layer** in the Huobao Drama system. The backend is built using **TypeScript** and the **Hono** web framework [backend/src/index.ts:1-30](), providing a modular architecture for AI-driven drama production.

The application services coordinate business logic between the API routes and the SQLite database (managed via **Drizzle ORM** [backend/src/db/schema.ts:1-5]()). These services handle complex workflows including AI provider abstraction, video composition with FFmpeg, and the execution of specialized AI "Skills."

For detailed information about specific subsystems:
- Video generation lifecycle: see [Video Generation Service](#7.1)
- FFmpeg video processing and merging: see [FFmpeg Integration](#7.2)
- Filesystem-based AI capabilities: see [Skills System](#7.3)
- AI provider configuration: see [AI Service Configuration](#6.1)

---

## Backend Architecture Overview

The backend follows a service-oriented pattern where specialized logic is encapsulated in the `services/` directory, while API orchestration happens in `routes/`.

### System Component Relationship

The following diagram bridges the high-level system concepts to the specific code entities used in the implementation.

```mermaid
graph TB
    subgraph "API Layer (Hono Routes)"
        R_Drama["dramas.ts"]
        R_Episode["episodes.ts"]
        R_Compose["compose.ts"]
        R_Merge["merge.ts"]
        R_Skills["skills.ts"]
    end
    
    subgraph "Application Services"
        S_AI["ai.ts<br/>(AIConfig / getActiveConfig)"]
        S_FF_Comp["ffmpeg-compose.ts<br/>(composeStoryboard)"]
        S_FF_Merge["ffmpeg-merge.ts<br/>(mergeEpisodeVideos)"]
        S_TTS["tts-generation.ts<br/>(generateTTS)"]
    end
    
    subgraph "Data & Infrastructure"
        DB_Schema["schema.ts<br/>(SQLite / Drizzle)"]
        FS_Storage["/data/static<br/>(Storage Root)"]
        FS_Skills["/backend/skills<br/>(SKILL.md files)"]
    end

    R_Drama --> DB_Schema
    R_Compose --> S_FF_Comp
    R_Merge --> S_FF_Merge
    R_Skills --> FS_Skills
    
    S_FF_Comp --> S_TTS
    S_FF_Comp --> S_AI
    S_FF_Comp --> FS_Storage
    S_FF_Merge --> FS_Storage
    S_TTS --> S_AI
```

**Sources:** [backend/src/index.ts:8-25](), [backend/src/services/ai.ts:1-10](), [backend/src/services/ffmpeg-compose.ts:1-15](), [backend/src/services/ffmpeg-merge.ts:1-12]()

---

## Core Services

### Service Responsibilities Matrix

| Service | Primary Responsibility | Key Code Entities |
|---------|----------------------|-------------------|
| **AI Config Service** | Manages provider settings, API keys, and model selection by priority. | `getActiveConfig`, `getTextConfig`, `getAudioConfig` [backend/src/services/ai.ts:36-75]() |
| **FFmpeg Compose** | Combines video, TTS audio, and SRT subtitles into a single "composed" shot. | `composeStoryboard`, `parseDialogueForTTS` [backend/src/services/ffmpeg-compose.ts:40-53]() |
| **FFmpeg Merge** | Concatenates multiple composed shots into a full episode video. | `mergeEpisodeVideos`, `doMerge` [backend/src/services/ffmpeg-merge.ts:27-71]() |
| **TTS Service** | Generates speech from text using configured providers (OpenAI/MiniMax). | `generateTTS` [backend/src/services/ffmpeg-compose.ts:13]() |
| **Skills Service** | Executes prompt-based AI tasks (storyboard breaking, script rewriting). | `skills` route, `Mastra` agent tools [backend/src/index.ts:22](), [backend/src/agents/tools/voice-tools.ts:11-19]() |

**Sources:** [backend/src/services/ai.ts:36-75](), [backend/src/services/ffmpeg-compose.ts:40-53](), [backend/src/services/ffmpeg-merge.ts:27-71]()

---

## AI Service Abstraction

The `AIService` layer [backend/src/services/ai.ts:1-3]() abstracts away the complexity of different AI providers (OpenAI, Volcengine, Ali, etc.). It selects the "Active" configuration based on a `priority` field in the database [backend/src/services/ai.ts:36-43]().

### Configuration Selection Logic

```mermaid
graph TD
    Start["Request AI Service<br/>(text | image | video | audio)"] --> QueryDB["Query ai_service_configs<br/>WHERE isActive = true"]
    QueryDB --> Sort["Sort by priority DESC"]
    Sort --> PickTop["Select top(0) config"]
    PickTop --> ParseModel["Parse JSON model list"]
    ParseModel --> Return["Return AIConfig object"]
```

**Sources:** [backend/src/services/ai.ts:36-63](), [backend/src/db/schema.ts:139-156]()

---

## Media Processing Workflow

The backend uses a two-stage video processing pipeline powered by **fluent-ffmpeg**.

### Stage 1: Storyboard Composition
The `composeStoryboard` function [backend/src/services/ffmpeg-compose.ts:53]() performs the following:
1. **TTS Generation**: Converts dialogue to audio using the character's assigned `voiceStyle` [backend/src/services/ffmpeg-compose.ts:84-105]().
2. **Subtitle Creation**: Generates a temporary `.srt` file [backend/src/services/ffmpeg-compose.ts:108-122]().
3. **FFmpeg Execution**: Burns subtitles into the video and muxes the TTS audio [backend/src/services/ffmpeg-compose.ts:130-170]().

### Stage 2: Episode Merging
The `mergeEpisodeVideos` function [backend/src/services/ffmpeg-merge.ts:27]() aggregates all `composedVideoUrl` entries for an episode [backend/src/services/ffmpeg-merge.ts:33-39](). It generates a `concat` list file and uses FFmpeg's concat demuxer to produce the final `.mp4` [backend/src/services/ffmpeg-merge.ts:72-106]().

For details, see [FFmpeg Integration](#7.2).

---

## AI Skills and Agents

The system leverages a "Skills" architecture to extend backend capabilities. Skills are defined in the filesystem and loaded dynamically.

- **Voice Assignment**: The `voice-tools.ts` provides agents with the ability to list available voices and assign them to characters based on personality [backend/src/agents/tools/voice-tools.ts:19-98]().
- **Prompt Engineering**: Skills utilize `SKILL.md` templates to provide system instructions to LLMs for tasks like storyboard breaking or script extraction.

For details, see [Skills System](#7.3).

---

## Error and Task Logging

The backend implements a centralized task logger (`task-logger.ts`) to track long-running operations like video merging and AI generation [backend/src/utils/task-logger.ts]().

- **Task Start**: Logged when a process begins (e.g., `logTaskStart` [backend/src/routes/merge.ts:18]()).
- **Progress**: Logged during multi-step operations (e.g., `logTaskProgress` [backend/src/services/ffmpeg-compose.ts:98]()).
- **Success/Failure**: Final state updates with metadata (e.g., `logTaskSuccess` [backend/src/services/ffmpeg-merge.ts:126]()).

**Sources:** [backend/src/routes/merge.ts:18-23](), [backend/src/services/ffmpeg-compose.ts:14](), [backend/src/services/ffmpeg-merge.ts:12]()

---

