<!-- source: DeepWiki mcp.deepwiki.com · repo chatfire-AI/huobao-drama · page 10 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/agents/tools/voice-tools.ts
- backend/src/db/schema.ts
- backend/src/index.ts
- backend/src/routes/aiConfigs.ts
- backend/src/routes/compose.ts
- backend/src/routes/dramas.ts
- backend/src/routes/episodes.ts
- backend/src/routes/merge.ts
- backend/src/routes/scenes.ts
- backend/src/routes/storyboards.ts
- backend/src/services/ai.ts
- backend/src/services/ffmpeg-compose.ts
- backend/src/services/ffmpeg-merge.ts
- backend/src/utils/transform.ts
- frontend/app/composables/useApi.ts

</details>



This document provides complete reference documentation for the Huobao Drama backend REST API. It covers all HTTP endpoints, request/response formats, data models, and integration patterns for the AI-powered short drama production platform.

The backend is implemented using the [Hono](https://hono.dev/) framework on Node.js, providing a high-performance, TypeScript-first API layer.

---

## API Architecture Overview

The Huobao Drama API follows RESTful principles. All endpoints are prefixed with `/api/v1`. The system uses a centralized routing structure in `backend/src/index.ts` to delegate requests to specific resource handlers.

### Route Registration Structure

```mermaid
graph TB
    Index["backend/src/index.ts<br/>Server Entry"] --> Middleware["Middleware<br/>logger, errorHandler, cors"]
    
    Index --> V1["/api/v1 Router"]
    
    V1 --> Dramas["/dramas<br/>routes/dramas.ts"]
    V1 --> Episodes["/episodes<br/>routes/episodes.ts"]
    V1 --> Storyboards["/storyboards<br/>routes/storyboards.ts"]
    V1 --> Scenes["/scenes<br/>routes/scenes.ts"]
    V1 --> Characters["/characters<br/>routes/characters.ts"]
    V1 --> AIConfigs["/ai-configs<br/>routes/aiConfigs.ts"]
    V1 --> Agents["/agent<br/>routes/agent.ts"]
    V1 --> Compose["/compose<br/>routes/compose.ts"]
    V1 --> Merge["/merge<br/>routes/merge.ts"]
    V1 --> Skills["/skills<br/>routes/skills.ts"]
    
    Dramas --> DB[("SQLite DB<br/>Drizzle ORM")]
    Compose --> FFmpeg["FFmpeg Service<br/>ffmpeg-compose.ts"]
    AIConfigs --> AIService["AIService<br/>services/ai.ts"]
```

**Sources:** [backend/src/index.ts:30-63](), [backend/src/db/schema.ts:1-156]()

---

## Base URL and Configuration

The API server runs on port `5679` by default.

| Environment | Base URL |
|-------------|----------|
| Development | `http://localhost:5679/api/v1` |
| Production | `http://<your-domain>:5679/api/v1` |

**Sources:** [backend/src/index.ts:76-78](), [frontend/app/composables/useApi.ts:1-1]()

---

## Drama Management API

The Drama API handles high-level project metadata and serves as the parent container for episodes, characters, and scenes.

### Endpoints

| Method | Endpoint | Description | Handler |
|--------|----------|-------------|---------|
| `GET` | `/dramas` | List dramas with counts for eps/chars/scenes | `routes/dramas.ts` |
| `POST` | `/dramas` | Create drama and initialize default episode | `routes/dramas.ts` |
| `GET` | `/dramas/:id` | Get drama detail with all nested entities | `routes/dramas.ts` |
| `PUT` | `/dramas/:id` | Update drama metadata | `routes/dramas.ts` |
| `DELETE` | `/dramas/:id` | Soft delete drama (sets `deleted_at`) | `routes/dramas.ts` |
| `PUT` | `/dramas/:id/characters` | Batch save/update characters | `routes/dramas.ts` |

### Key Data Structures

#### Drama Entity
```json
{
  "id": 1,
  "title": "Drama Title",
  "description": "Synopsis...",
  "genre": "Suspense",
  "style": "realistic",
  "status": "draft",
  "tags": ["tag1", "tag2"],
  "total_episodes": 1,
  "episodes": [...],
  "characters": [...],
  "scenes": [...]
}
```

**Sources:** [backend/src/routes/dramas.ts:9-122](), [backend/src/db/schema.ts:7-22]()

---

## Episode & Storyboard API

Episodes manage the production pipeline, while Storyboards (Shots) represent individual visual units.

### Episode Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/episodes` | Create episode with image/video/audio config IDs |
| `PUT` | `/episodes/:id` | Update script content or status |
| `GET` | `/episodes/:id/storyboards` | Get all shots with linked character details |
| `GET` | `/episodes/:id/pipeline-status` | Get completion status of all production steps |

### Storyboard Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/storyboards` | Create a new shot (validates scene/char links) |
| `PUT` | `/storyboards/:id` | Update shot details (action, dialogue, prompts) |
| `POST` | `/storyboards/:id/generate-tts` | Generate audio for the shot dialogue |

### Production Pipeline Mapping

```mermaid
sequenceDiagram
    participant C as Client
    participant API as EpisodeAPI
    participant SB as StoryboardAPI
    participant AI as AIService
    
    C->>API: PUT /episodes/:id (Update script)
    C->>SB: POST /storyboards (Create shots)
    C->>SB: POST /storyboards/:id/generate-tts
    SB->>AI: getAudioConfig()
    AI-->>SB: Provider Config
    SB->>SB: parseDialogueForTTS()
    SB-->>C: { tts_audio_url: "static/..." }
```

**Sources:** [backend/src/routes/episodes.ts:9-125](), [backend/src/routes/storyboards.ts:69-189](), [backend/src/services/ai.ts:71-75]()

---

## AI Configuration API

Manages the provider registry and service selection logic.

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/ai-configs` | List configs (filterable by `service_type`) |
| `POST` | `/ai-configs` | Register a new provider/model config |
| `POST` | `/ai-configs/huobao-preset` | Batch initialize default Chatfire services |
| `POST` | `/ai-configs/test` | Probe provider connectivity |

### Service Configuration Logic

The system uses a priority-based selection mechanism. If multiple active configs exist for a `service_type` (text, image, video, audio), the one with the highest `priority` is chosen.

```mermaid
flowchart TD
    Req["Request Service (e.g. 'audio')"] --> DB["Query ai_service_configs"]
    DB --> Filter["Filter isActive == true"]
    Filter --> Sort["Sort by priority DESC"]
    Sort --> Select["Pick first row"]
    Select --> Config["Return AIConfig {provider, apiKey, baseUrl, model}"]
```

**Sources:** [backend/src/routes/aiConfigs.ts:126-170](), [backend/src/services/ai.ts:36-63]()

---

## Media Composition & Merging

Huobao uses FFmpeg for single-shot composition and full-episode merging.

### Endpoints

| Method | Endpoint | Description | Handler |
|--------|----------|-------------|---------|
| `POST` | `/compose/storyboards/:id/compose` | Merge video + TTS + Subtitles for a shot | `ffmpeg-compose.ts` |
| `POST` | `/merge/episodes/:id/merge` | Concatenate all shots into final video | `ffmpeg-merge.ts` |
| `GET` | `/merge/episodes/:id/merge` | Query merging progress and result URL | `routes/merge.ts` |

### Composition Logic (`composeStoryboard`)
1. **TTS Check**: If dialogue exists and `tts_audio_url` is missing, call `generateTTS`.
2. **Subtitle Generation**: Create a temporary `.srt` file from the dialogue.
3. **FFmpeg Pipeline**:
   - Input: Generated video.
   - Input: TTS audio.
   - Filter: `subtitles` filter (burn-in).
   - Output: `.mp4` with AAC audio and H.264 video.

**Sources:** [backend/src/services/ffmpeg-compose.ts:53-181](), [backend/src/routes/merge.ts:12-39]()

---

## Agent & Voice Management

### Voice Assignment Tools
The system uses `mastra` agents to automatically assign voices to characters based on personality.

| Tool Name | Purpose | Code Entity |
|-----------|---------|-------------|
| `get_characters` | Fetch character list for analysis | `createVoiceTools.getCharacters` |
| `list_voices` | List available TTS voices from provider | `createVoiceTools.listVoices` |
| `assign_voice` | Persist voice selection to character | `createVoiceTools.assignVoice` |

### AI Voice Synchronization
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/ai-voices` | List cached voices from DB |
| `POST` | `/ai-voices/sync` | Pull latest voice list from MiniMax/OpenAI |

**Sources:** [backend/src/agents/tools/voice-tools.ts:11-98](), [backend/src/db/schema.ts:172-180]()

---

## Error Handling

The API returns a consistent response structure using helper utilities in `backend/src/utils/response.ts`.

### Standard Response Format
```json
{
  "code": 200,
  "data": { ... },
  "message": "success"
}
```

### Common Status Codes
- `200`: Success.
- `201`: Resource created.
- `400`: Bad request (missing fields, validation error).
- `404`: Resource not found.

**Sources:** [frontend/app/composables/useApi.ts:15-28](), [backend/src/routes/dramas.ts:100-103]()

---

