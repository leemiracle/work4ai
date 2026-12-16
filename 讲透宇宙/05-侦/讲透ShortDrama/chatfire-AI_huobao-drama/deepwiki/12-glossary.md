<!-- source: DeepWiki mcp.deepwiki.com · repo chatfire-AI/huobao-drama · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- Dockerfile
- README.md
- backend/src/agents/tools/voice-tools.ts
- backend/src/db/index.ts
- backend/src/db/schema.ts
- backend/src/index.ts
- backend/src/routes/compose.ts
- backend/src/routes/merge.ts
- backend/src/routes/skills.ts
- backend/src/services/ai.ts
- backend/src/services/ffmpeg-compose.ts
- backend/src/services/ffmpeg-merge.ts
- data/.gitkeep
- docker-compose.yml
- frontend/app/assets/studio.css
- frontend/app/layouts/default.vue
- [frontend/app/pages/drama/[id]/episode/[episodeNumber].vue](frontend/app/pages/drama/[id]/episode/[episodeNumber].vue)
- [frontend/app/pages/drama/[id]/index.vue](frontend/app/pages/drama/[id]/index.vue)
- frontend/app/pages/index.vue
- frontend/app/pages/settings.vue

</details>



## Purpose and Scope

This glossary defines codebase-specific terms, jargon, and domain concepts used within the Huobao Drama platform. It serves as a technical reference for onboarding engineers to understand the mapping between high-level "Natural Language" concepts and their concrete "Code Entity" implementations.

The platform follows a strict hierarchy: **Drama** (Project) -> **Episode** (Chapter) -> **Storyboard** (Shot/Scene breakdown).

---

## Core Domain Entities

### Drama (Project)
The top-level container for a short drama production. It stores metadata like title, visual style, and global collections of characters and scenes.
- **Code Entity**: `dramas` table in [backend/src/db/schema.ts:13-25]().
- **Implementation**: Managed via `dramaAPI` in the frontend [frontend/app/pages/index.vue:135]().

### Episode
A single chapter within a Drama. Each episode has its own script and specific AI configurations for image, video, and audio generation.
- **Code Entity**: `episodes` table in [backend/src/db/schema.ts:28-49]().
- **Logic**: Configurations are "locked" to an episode upon creation to ensure visual consistency across shots [frontend/app/pages/drama/[id]/index.vue:142-146]().

### Storyboard (Shot)
The granular unit of production. A single "shot" containing dialogue, action, and associated media (image, video, TTS).
- **Code Entity**: `storyboards` table in [backend/src/db/schema.ts:80-120]().
- **Key Fields**: `storyboard_number` (sequence), `image_url`, `video_url`, `tts_audio_url`, and `composed_video_url`.

---

## AI & Agent Concepts

### Mastra Agent
An AI agent framework used to perform specific transformation tasks (e.g., rewriting a novel into a script).
- **Implementation**: Defined in the `backend/src/agents` directory.
- **Agent Types**:
    - `script_rewriter`: Novel -> Script [README.md:97]().
    - `extractor`: Extracts characters/scenes [README.md:98]().
    - `storyboard_breaker`: Script -> Shot sequence [README.md:99]().

### Skill
A filesystem-based definition (usually `SKILL.md`) that extends an Agent's capabilities with specific prompts and tools.
- **Code Pointer**: [backend/src/routes/skills.ts:1-10]().
- **Storage**: Located in the `/skills` root directory [README.md:38]().

### AI Config (Provider Adapter)
An abstraction layer that allows the system to switch between different AI providers (OpenAI, MiniMax, Volcengine) for text, image, and video tasks.
- **Code Entity**: `AIConfig` interface in [backend/src/services/ai.ts:11-16]().
- **Factory Logic**: `getActiveConfig` selects the provider based on priority and service type [backend/src/services/ai.ts:36-42]().

---

## Technical Workflows

### Composition (Single Shot Synthesis)
The process of merging a generated video, a TTS audio file, and burning subtitles into a single `.mp4` file.
- **Function**: `composeStoryboard` in [backend/src/services/ffmpeg-compose.ts:53]().
- **Data Flow**:
    1. Parse dialogue for TTS [backend/src/services/ffmpeg-compose.ts:40]().
    2. Generate `.srt` subtitle file [backend/src/services/ffmpeg-compose.ts:108]().
    3. Run `fluent-ffmpeg` to map video and audio streams [backend/src/services/ffmpeg-compose.ts:131-166]().

### Merging (Full Episode Synthesis)
Concatenating all `composed_video_url` files from an episode's storyboards into a final full-length video.
- **Service**: `mergeEpisodes` in [backend/src/services/ffmpeg-merge.ts]().
- **Trigger**: Accessed via the `/api/v1/merge` route [backend/src/index.ts:58]().

---

## System Mapping Diagrams

### Diagram: From Script to Shot (Data Flow)
This diagram bridges the Natural Language concepts of "Writing" to the Code Entities that handle the transformation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Novel["Novel/Raw Text"]
        Script["Formatted Script"]
        ShotDesc["Shot Description"]
    end

    subgraph "Code Entity Space"
        AgentR["Agent: script_rewriter"]
        AgentB["Agent: storyboard_breaker"]
        DB_Ep["Table: episodes.script_content"]
        DB_SB["Table: storyboards.content"]
    end

    Novel --> AgentR
    AgentR --> DB_Ep
    DB_Ep --> Script
    Script --> AgentB
    AgentB --> DB_SB
    DB_SB --> ShotDesc
```

**Sources:**
- [README.md:95-101]()
- [backend/src/db/schema.ts:33]()
- [backend/src/db/schema.ts:88]()

### Diagram: AI Service Resolution
How the system resolves a request for "Generate Image" into a specific API call.

```mermaid
graph LR
    Req["Request: Generate Image"]
    
    subgraph "Resolution Logic"
        GetID["episode.image_config_id"]
        Lookup["getConfigById()"]
        Adapter["Provider Adapter<br/>(OpenAI/MiniMax/etc)"]
    end
    
    DB_Config["Table: ai_service_configs"]

    Req --> GetID
    GetID --> Lookup
    Lookup --> DB_Config
    DB_Config --> Adapter
    Adapter --> API["External AI API"]
```

**Sources:**
- [backend/src/services/ai.ts:77-83]()
- [backend/src/services/ai.ts:85-105]()
- [backend/src/db/schema.ts:123-138]()

---

## Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **TTS** | Text-to-Speech. Converts storyboard dialogue into `.mp3`. | [backend/src/services/tts-generation.ts]() |
| **SRT** | SubRip Subtitle file. Generated during composition. | [backend/src/services/ffmpeg-compose.ts:111]() |
| **Grid Image** | A 2x2 or 3x3 image grid generated to offer multiple visual options for a character or scene. | [backend/src/routes/grid.ts]() |
| **Compose** | The act of layering audio/subtitles over a video file. | [backend/src/services/ffmpeg-compose.ts:53]() |
| **Adapter** | A wrapper around specific AI vendor APIs (e.g., Volcengine, MiniMax) to standardize inputs/outputs. | [backend/src/services/adapters/]() |
| **Prompt** | The text instruction sent to an AI model. | [backend/src/db/schema.ts:90]() |

**Sources:**
- [README.md:103-110]()
- [backend/src/services/ffmpeg-compose.ts:20-21]()
- [backend/src/services/ai.ts:9-16]()