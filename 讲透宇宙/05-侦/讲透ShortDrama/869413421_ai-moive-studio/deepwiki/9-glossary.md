<!-- source: DeepWiki mcp.deepwiki.com · repo 869413421/ai-moive-studio · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.production.example
- README.md
- backend/Dockerfile
- backend/migrations/versions/029_set_null_on_delete_for_generation_history_api_key.py
- backend/scripts/test_video_concatenation.py
- backend/src/api/schemas/movie.py
- backend/src/api/v1/canvas.py
- backend/src/api/v1/canvas_assistant.py
- backend/src/api/v1/movie_characters.py
- backend/src/api/v1/prompt.py
- backend/src/core/config.py
- backend/src/models/movie.py
- backend/src/services/api_key.py
- backend/src/services/canvas.py
- backend/src/services/movie_character_service.py
- backend/src/services/movie_prompts.py
- backend/src/services/movie_video_service.py
- backend/src/services/project_processing.py
- backend/src/services/prompt.py
- backend/src/services/provider/custom_provider.py
- backend/src/services/text_parser.py
- backend/src/services/transition_service.py
- backend/src/services/video_synthesis.py
- backend/src/services/visual_identity_service.py
- backend/src/tasks/movie.py
- backend/src/utils/__init__.py
- backend/src/utils/ffmpeg_utils.py
- backend/src/utils/file_handlers.py
- backend/src/utils/text_utils.py
- backend/tests/integration/test_api_key_deletion.py
- backend/tests/integration/test_canvas_api.py
- backend/tests/unit/test_text_parser.py
- docker-compose.prod.yml
- docker-compose.yml
- docs/build-and-publish.md
- frontend/Dockerfile
- frontend/src/components/canvas/KonvaCanvasStage.vue
- frontend/src/components/canvas/assistant/CanvasAssistant.vue
- frontend/src/components/canvas/assistant/CanvasAssistantMessageItem.vue
- frontend/src/components/canvas/assistant/CanvasAssistantTimeline.vue
- frontend/src/components/studio/CharacterPanel.vue
- frontend/src/components/studio/TransitionPanel.vue
- frontend/src/composables/useCanvasEditor.js
- frontend/src/composables/useCharacterWorkflow.js
- frontend/src/services/canvasAssistant.js
- frontend/src/services/movie.js
- frontend/src/tests/unit/components/canvas/assistant/CanvasAssistant.test.js
- frontend/src/tests/unit/components/canvas/assistant/CanvasAssistantMessageItem.test.js
- frontend/src/tests/unit/composables/useCanvasEditor.test.js
- frontend/src/tests/unit/views/canvas/CanvasEditor.test.js
- frontend/src/views/canvas/CanvasEditor.vue
- frontend/src/views/studio/DirectorEngine.vue
- frontend/src/views/studio/MovieStudio.vue

</details>



This page provides a comprehensive technical glossary of terms, domain-specific vocabulary, and architectural concepts used within the AICON platform. It serves as a bridge between high-level functional requirements and the underlying code implementation.

## 1. Domain Vocabulary (Chinese to English)

| Chinese Term | English Translation | Code Entity / Context | Definition |
| :--- | :--- | :--- | :--- |
| **分镜 (Fēnjìng)** | **Shot** | `MovieShot` [backend/src/models/movie.py:102-125]() | A discrete cinematic unit, usually 8 seconds in length, representing a specific camera view and action. |
| **关键帧 (Guānjiànzhì)** | **Keyframe** | `keyframe_url` [backend/src/models/movie.py:117-117]() | A static image generated to represent the visual state of a Shot, used as a reference for video interpolation. |
| **过渡视频 (Guòdù)** | **Transition** | `MovieShotTransition` [backend/src/models/movie.py:127-147]() | An AI-generated video segment that smoothly interpolates between two consecutive Shots. |
| **三视图 (Sānshìtú)** | **Three-View Sheet** | `generate_character_references` [backend/src/services/visual_identity_service.py:174-200]() | A character design sheet showing the front, profile, and back views to maintain visual consistency. |
| **图文说 (Túwénshuō)** | **Picture Narration** | `DirectorEngine.vue` [frontend/src/views/studio/DirectorEngine.vue:1-10]() | A workflow where text is converted into a slideshow-style video with AI-generated images and TTS audio. |
| **角色一致性** | **Character Consistency** | `VisualIdentityService` [backend/src/services/visual_identity_service.py:165-173]() | The technical process of using reference images (avatars/sheets) to ensure characters look the same across shots. |

---

## 2. Core Architectural Concepts

### 2.1. Movie Studio Pipeline (7-Step Production)
The Movie Studio follows a linear progression of tasks to transform text into a final cinematic video. This is managed primarily via `MovieStudio.vue` [frontend/src/views/studio/MovieStudio.vue:35-115]() and coordinated by the `movie` Celery tasks.

1.  **Character Extraction**: LLM identifies characters and their traits from the chapter text.
2.  **Scene Extraction**: Chapter text is split into high-density cinematic scenes based on time/location shifts.
3.  **Shot Decomposition**: Scenes are broken down into 8-second segments with start/end visual states.
4.  **Scene Image Generation**: Establishing shots for environments (no humans).
5.  **Keyframe Generation**: Visualizing the specific action/characters within a shot.
6.  **Transition Synthesis**: Generating the video motion between keyframes.
7.  **Final Composition**: Merging all assets into a single MP4 with BGM and subtitles.

### 2.2. Infinite Canvas Graph
A non-linear workspace where content is represented as nodes (`CanvasItem`) and dependencies as edges (`CanvasConnection`).

*   **Lite Snapshot**: To optimize performance, the canvas initially loads a "lite" version of nodes [frontend/src/composables/useCanvasEditor.js:206-213](), fetching full details (like large prompts) only when a node is selected [frontend/src/composables/useCanvasEditor.js:183-200]().
*   **Dirty State & Persistence**: Changes are debounced and automatically persisted to the backend via `schedulePersist` [frontend/src/composables/useCanvasEditor.js:168-181]().

---

## 3. Key Technical Components

### 3.1. Provider Abstraction Layer
AICON uses a factory pattern to handle multiple AI backends (OpenAI, SiliconFlow, Google Veo, etc.).

*   **BaseLLMProvider**: The interface defining `completions`, `generate_image`, and `generate_audio` [backend/src/services/provider/custom_provider.py:14-24]().
*   **CustomProvider**: A "pure" wrapper for SiliconFlow and compatible gateways, handling concurrency via semaphores [backend/src/services/provider/custom_provider.py:35-50]().
*   **API Key Encryption**: API keys are encrypted at rest and managed via `APIKeyService` [backend/src/services/api_key.py:46-55]().

### 3.2. Data Flow: From Prompt to Asset
This diagram illustrates how a user request in the "Natural Language Space" flows through the "Code Entity Space" to become a stored asset.

**Diagram: Prompt Generation & Asset Storage Flow**
```mermaid
graph TD
    User["User (UI)"] -- "Triggers Generation" --> CE["CanvasEditor.vue / DirectorEngine.vue"]
    CE -- "POST /v1/generate" --> AS["ImageService / AudioService"]
    AS -- "Uses" --> PF["ProviderFactory"]
    PF -- "Instantiates" --> CP["CustomProvider (SiliconFlow/OpenAI)"]
    CP -- "API Call" --> ExternalAI["External AI Provider (LLM/SDXL/TTS)"]
    ExternalAI -- "Returns Base64/URL" --> CP
    CP -- "Returns Data" --> AS
    AS -- "extract_and_upload_image" --> SC["StorageClient (MinIO)"]
    SC -- "Stores" --> MinIO[("MinIO Object Storage")]
    AS -- "Saves Metadata" --> DB[("PostgreSQL (GenerationHistory)")]
```
**Sources:** [backend/src/services/provider/custom_provider.py:51-78](), [backend/src/services/visual_identity_service.py:129-140](), [frontend/src/composables/useCanvasGeneration.js]()

---

### 3.3. Movie Studio State Machine
The production of a movie involves complex dependencies. The following diagram maps the code entities involved in the transition from raw text to video shots.

**Diagram: Movie Studio Data Dependency Graph**
```mermaid
graph LR
    subgraph "Text Parsing"
        Chapter["Chapter (Model)"] -- "SceneService.extract_scenes" --> Scene["MovieScene (Model)"]
    end

    subgraph "Visual Identity"
        Scene -- "StoryboardService.extract_shots" --> Shot["MovieShot (Model)"]
        Shot -- "KeyframePromptBuilder" --> KFP["Keyframe Prompt"]
        KFP -- "VisualIdentityService" --> KF["Keyframe (URL)"]
    end

    subgraph "Video Synthesis"
        KF -- "TransitionService" --> MST["MovieShotTransition (Model)"]
        MST -- "VideoSynthesisService" --> FinalVideo["Final MP4"]
    end

    Character["MovieCharacter"] -- "Reference" --> KF
```
**Sources:** [backend/src/services/scene_service.py](), [backend/src/services/storyboard_service.py](), [backend/src/services/transition_service.py](), [backend/src/models/movie.py:102-147]()

---

## 4. Abbreviations & Symbols

| Abbreviation | Full Name | Context |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Used in `CanvasAssistant` for streaming AI chat responses [backend/src/api/v1/canvas_assistant.py](). |
| **BGM** | Background Music | Audio tracks managed in `MovieVideoService` for final composition. |
| **TTS** | Text-to-Speech | Audio generation via `AudioService` using providers like OpenAI `tts-1`. |
| **ASR** | Automatic Speech Recognition | Used for generating subtitles (Whisper) in the Picture Narration workflow. |
| **JWT** | JSON Web Token | Authentication mechanism for API access (7-day expiry) [README.md:209-209](). |
| **ORM** | Object-Relational Mapping | SQLAlchemy usage for mapping Python classes to PostgreSQL tables. |

---

## 5. Implementation Pointers

*   **Task Management**: Background tasks are defined in `backend/src/tasks/` (e.g., `movie.py` [backend/src/tasks/movie.py:12-18]()).
*   **Storage Abstraction**: All file interactions go through `StorageClient` [backend/src/utils/storage.py](), which handles MinIO buckets and presigned URLs.
*   **Prompt Management**: Complex LLM prompts for movie logic are centralized in `MoviePromptTemplates` [backend/src/services/movie_prompts.py:6-96]().
*   **Canvas State**: The frontend uses `useCanvasEditor` [frontend/src/composables/useCanvasEditor.js:53-64]() to manage the reactive state of nodes and connections before syncing to the database.

**Sources:**
*   [README.md:35-93]()
*   [backend/src/services/provider/custom_provider.py:14-36]()
*   [backend/src/services/api_key.py:20-63]()
*   [backend/src/models/movie.py:102-147]()
*   [frontend/src/views/studio/MovieStudio.vue:35-115]()
*   [frontend/src/composables/useCanvasEditor.js:5-51]()