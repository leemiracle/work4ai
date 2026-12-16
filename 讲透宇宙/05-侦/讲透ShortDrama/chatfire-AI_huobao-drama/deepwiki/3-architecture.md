<!-- source: DeepWiki mcp.deepwiki.com · repo chatfire-AI/huobao-drama · page 3 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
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

This document provides a comprehensive overview of the Huobao Drama system architecture, including its dual-frontend structure, backend layers, and component relationships. It explains how the system integrates AI agents and FFmpeg services to deliver a complete automated short drama production workflow.

For detailed information about specific architectural aspects:
- Backend layer implementation details: see [Backend Architecture](#3.1)
- Frontend component structure and routing: see [Frontend Architecture](#3.2)
- Domain entity models and relationships: see [Data Models](#3.3)
- AI provider abstraction and configuration: see [AI Provider System](#3.4)
- Complete production workflow: see [Drama Production Workflow](#4)

---

## System Overview

Huobao Drama is a full-stack TypeScript application that automates short drama production. The system follows a **three-tier architecture** with clear separation between the presentation layer (dual frontends), the application logic (Hono backend), and the data/infrastructure layer (SQLite + FFmpeg).

### Component Distribution

| Layer | Technology | Primary Responsibility | Key Files |
|-------|-----------|----------------------|-----------|
| **Presentation (Web)** | Vue 3 + Vite | Management dashboard and project views | `frontend/` (Vue SPA) |
| **Presentation (App)** | Nuxt 3 | Main user-facing application interface | `frontend/` (Nuxt layer) |
| **Application** | Hono + Node.js | API endpoints, AI Agent orchestration, task management | `backend/src/index.ts` [backend/src/index.ts:30-78]() |
| **Domain/Data** | Drizzle ORM + SQLite | Entity models, database schema, persistence | `backend/src/db/schema.ts` [backend/src/db/schema.ts:7-190]() |
| **Infrastructure** | FFmpeg + Local FS | Video composition, TTS, file storage | `backend/src/services/ffmpeg-compose.ts` [backend/src/services/ffmpeg-compose.ts:4-181]() |

### Core System Relationships

```mermaid
graph TB
    subgraph "Frontend Layer"
        VueApp["Vue 3 SPA<br/>Management Dashboard"]
        NuxtApp["Nuxt 3 App<br/>Main Workflow UI"]
    end
    
    subgraph "Backend - Hono Server"
        HonoApp["Hono Instance<br/>backend/src/index.ts"]
        Routes["API Routes<br/>backend/src/routes/*"]
        Services["Application Services<br/>backend/src/services/*"]
        Agents["Mastra AI Agents<br/>backend/src/agents/*"]
    end
    
    subgraph "Data & Infrastructure"
        Drizzle["Drizzle ORM<br/>backend/src/db/index.ts"]
        SQLite["SQLite DB<br/>data/huobao_drama.db"]
        FFmpeg["FFmpeg Engine<br/>Video/Audio Processing"]
        Storage["Local File System<br/>data/static/"]
    end
    
    subgraph "External AI Services"
        LLM["Text Providers<br/>OpenAI, DeepSeek"]
        VGen["Video Providers<br/>MiniMax, Vidu"]
        TTS["Audio Providers<br/>MiniMax"]
    end
    
    VueApp -.HTTP/REST.-> HonoApp
    NuxtApp -.HTTP/REST.-> HonoApp
    
    HonoApp --> Routes
    Routes --> Services
    Services --> Agents
    Services --> Drizzle
    Services --> FFmpeg
    
    Drizzle --> SQLite
    FFmpeg --> Storage
    
    Agents -.API.-> LLM
    Services -.API.-> VGen
    Services -.API.-> TTS
```

**Sources:** [README.md:31-40](), [backend/src/index.ts:30-78]()

---

## Backend Layered Architecture

The backend is structured into functional layers to separate concerns between HTTP handling, business logic, and infrastructure integration.

### Logic Flow and Code Entities

```mermaid
graph TB
    subgraph "Route Layer (HTTP)"
        DramaRoute["dramas.ts"]
        EpisodeRoute["episodes.ts"]
        ComposeRoute["compose.ts"]
        MergeRoute["merge.ts"]
    end
    
    subgraph "Service Layer (Business Logic)"
        ComposeSvc["composeStoryboard()<br/>ffmpeg-compose.ts"]
        MergeSvc["mergeEpisodeVideos()<br/>ffmpeg-merge.ts"]
        AISvc["getActiveConfig()<br/>ai.ts"]
    end
    
    subgraph "Persistence Layer (Data)"
        Schema["Drizzle Schema<br/>db/schema.ts"]
        DB["Better-SQLite3<br/>db/index.ts"]
    end

    DramaRoute --> ComposeSvc
    EpisodeRoute --> MergeSvc
    ComposeSvc --> AISvc
    ComposeSvc --> Schema
    MergeSvc --> Schema
    Schema --> DB
```

### Key Components

1.  **API Routes**: Define the RESTful interface. For example, `compose.ts` handles storyboard synthesis [backend/src/routes/compose.ts:12-23]().
2.  **Services**: Implement heavy-lifting logic. `ffmpeg-compose.ts` coordinates video, TTS, and subtitles [backend/src/services/ffmpeg-compose.ts:53-181]().
3.  **Agents**: Utilize the Mastra framework to perform complex AI tasks like character extraction or storyboard breaking [README.md:91-102]().
4.  **Database**: Uses Drizzle ORM to interface with SQLite, managing entities like `dramas`, `episodes`, and `storyboards` [backend/src/db/schema.ts:7-130]().

**Sources:** [backend/src/index.ts:43-61](), [backend/src/db/schema.ts:1-130](), [backend/src/services/ffmpeg-compose.ts:1-52]()

---

## AI Agent & Provider System

Huobao Drama abstracts AI capabilities through a provider system and specialized agents.

### Agent Workflow
The system includes 5 specialized Mastra Agents:
- `script_rewriter`: Formats raw text into drama scripts.
- `extractor`: Identifies characters and scenes.
- `storyboard_breaker`: Splits scripts into visual shots.
- `voice_assigner`: Matches characters to TTS voices [backend/src/agents/tools/voice-tools.ts:78-96]().
- `grid_prompt_generator`: Creates image generation prompts.

### Provider Abstraction
AI services are configured in the `ai_service_configs` table [backend/src/db/schema.ts:139-156](). The `ai.ts` service dynamically selects the active provider based on priority and service type (text, image, video, or audio) [backend/src/services/ai.ts:36-63]().

**Sources:** [README.md:91-102](), [backend/src/services/ai.ts:9-63](), [backend/src/agents/tools/voice-tools.ts:11-98]()

---

## Media Processing Architecture

The system utilizes FFmpeg for the final stages of the production pipeline, bridging AI-generated assets into video files.

### Composition Pipeline

```mermaid
sequenceDiagram
    participant S as Storyboard Service
    participant T as TTS Service
    participant F as FFmpeg Engine
    participant D as SQLite DB

    S->>D: Get Storyboard & Dialogue
    S->>T: Generate TTS Audio (generateTTS)
    T-->>S: Audio Path (ttsAudioUrl)
    S->>S: Create SRT Subtitles
    S->>F: Compose (Video + Audio + Subtitles)
    F-->>S: Composed MP4
    S->>D: Update status: compose_completed
```

1.  **Single Shot Composition**: `composeStoryboard` merges a generated video with character TTS and burns in subtitles [backend/src/services/ffmpeg-compose.ts:53-181]().
2.  **Episode Merging**: `mergeEpisodeVideos` uses FFmpeg's `concat` filter to join all composed shots into a single episode [backend/src/services/ffmpeg-merge.ts:27-69]().

**Sources:** [backend/src/services/ffmpeg-compose.ts:53-181](), [backend/src/services/ffmpeg-merge.ts:71-127](), [backend/src/routes/merge.ts:12-26]()

---

## Data Persistence & Storage

### Database (SQLite)
The system uses a single SQLite file located at `data/huobao_drama.db`. The schema is managed by Drizzle ORM and includes tables for:
- **Core Entities**: `dramas`, `episodes`, `characters`, `scenes`, `storyboards` [backend/src/db/schema.ts:7-130]().
- **AI Configs**: `ai_service_configs`, `agent_configs`, `ai_voices` [backend/src/db/schema.ts:139-190]().
- **Tasks**: `video_merges` for tracking FFmpeg jobs.

### File Storage
Assets are stored in the local file system under `data/static/`:
- `/subtitles/`: Generated SRT files [backend/src/services/ffmpeg-compose.ts:108-122]().
- `/composed/`: Individual shot videos [backend/src/services/ffmpeg-compose.ts:125-130]().
- `/merged/`: Final episode videos [backend/src/services/ffmpeg-merge.ts:83-87]().

**Sources:** [README.md:168-175](), [backend/src/db/schema.ts:1-190](), [backend/src/services/ffmpeg-compose.ts:16-27]()

---

