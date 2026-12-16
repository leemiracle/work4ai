<!-- source: DeepWiki mcp.deepwiki.com · repo 869413421/ai-moive-studio · page 5 Movie Studio Pipeline · fetched 2026-11-12 -->

# Movie Studio Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/v1/movie_characters.py
- backend/src/services/movie_character_service.py
- backend/src/tasks/movie.py
- docs/movie_generation_workflow.md
- docs/movie_prompts.md
- frontend/src/components/studio/CastManager.vue
- frontend/src/components/studio/ChapterSelector.vue
- frontend/src/components/studio/CharacterPanel.vue
- frontend/src/components/studio/MovieHeader.vue
- frontend/src/components/studio/StudioDialogs.vue
- frontend/src/composables/useCharacterWorkflow.js
- frontend/src/services/movie.js
- frontend/src/views/studio/MovieStudio.vue

</details>



The **Movie Studio** is a sophisticated 7-step cinematic production pipeline designed to transform raw novel chapters into high-quality, structured movie assets. Unlike the simpler [Picture Narration Studio (Director Engine)](#4), the Movie Studio focuses on cinematic continuity, character consistency, and advanced video interpolation.

The pipeline transitions from **Natural Language Space** (novel text) to **Structured Script Space** (scenes and shots), then to **Visual Asset Space** (characters, keyframes), and finally to **Temporal Video Space** (transitions and final composition).

## Pipeline Overview

The workflow is managed by the `MovieStudio.vue` component [frontend/src/views/studio/MovieStudio.vue:1-115](), which orchestrates the following stages:

| Step | Stage | Primary Service | Description |
| :--- | :--- | :--- | :--- |
| **0** | **Character Extraction** | `MovieCharacterService` | Extracts personas and generates consistent 3-view avatars. |
| **1** | **Scene Extraction** | `SceneService` | Breaks chapter text into distinct locations and time blocks. |
| **2** | **Shot Extraction** | `StoryboardService` | Decomposes scenes into 8-second cinematic shots (分镜). |
| **3** | **Scene Image Generation** | `SceneImageService` | Generates environmental establishing shots (no characters). |
| **4** | **Keyframe Generation** | `VisualIdentityService` | Generates per-shot keyframes using sequential visual chaining. |
| **5** | **Transition Generation** | `TransitionService` | Interpolates between keyframes to create 8s video segments. |
| **6** | **Final Composition** | `MovieVideoService` | Stitches segments, removes duplicate frames, and mixes BGM. |

### System Architecture Diagram
This diagram illustrates how the high-level production steps map to specific backend services and asynchronous Celery tasks.

**Movie Production Flow: Code Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend (Vue 3)"
        UI["MovieStudio.vue"]
        MS["movieService.js"]
    end

    subgraph "Celery Workers (Tasks)"
        T0["movie.extract_characters"]
        T1["movie.extract_scenes"]
        T2["movie.extract_shots"]
        T4["movie.generate_keyframes"]
        T5["movie.generate_transition_videos"]
        T6["movie.compose_video"]
    end

    subgraph "Backend Services (Logic)"
        S0["MovieCharacterService"]
        S1["SceneService"]
        S2["StoryboardService"]
        S4["VisualIdentityService"]
        S5["TransitionService"]
        S6["MovieVideoService"]
    end

    UI --> MS
    MS -- "API POST" --> T0 & T1 & T2 & T4 & T5 & T6
    T0 --> S0
    T1 --> S1
    T2 --> S2
    T4 --> S4
    S4 -- "Sequential Reference" --> S4
    T5 --> S5
    T6 --> S6
```
Sources: [docs/movie_generation_workflow.md:32-43](), [backend/src/tasks/movie.py:12-200](), [frontend/src/views/studio/MovieStudio.vue:35-115]()

---

## 5.1 Character Extraction & Avatar Generation
The pipeline begins with **Step 0**, where the system identifies all major characters within a chapter [backend/src/tasks/movie.py:87-99](). The `MovieCharacterService` uses the `EXTRACT_CHARACTERS_PROMPT` to parse names, era backgrounds, and visual traits [backend/src/services/movie_character_service.py:125-166](). 

To ensure visual consistency, the `CharacterThreeViewPromptBuilder` generates a specialized "Three-View" prompt (front, side, back) for image generation [backend/src/services/movie_character_service.py:25-71](). Users can also upload reference images via the `CharacterPanel` to further guide the AI [frontend/src/components/studio/CharacterPanel.vue:51-82]().

For details, see [Character Extraction & Avatar Generation](#5.1).

---

## 5.2 Scene & Shot Extraction
**Steps 1 and 2** transform the narrative into a structured screenplay.
- **Scene Extraction**: The `SceneService` splits text into `MovieScene` entities based on time and location shifts [backend/src/tasks/movie.py:18-30]().
- **Shot Extraction**: The `StoryboardService` further breaks each scene into `MovieShot` entities [backend/src/tasks/movie.py:38-47](). Each shot is designed to be approximately 8 seconds long and includes specific descriptions of character movement, camera angles, and dialogue [docs/movie_prompts.md:242-313]().

For details, see [Scene & Shot Extraction](#5.2).

---

## 5.3 Keyframe & Scene Image Generation
**Steps 3 and 4** focus on visual continuity.
- **Scene Images**: The system first generates "Establishing Shots" (environment only) for each scene to set the lighting and atmosphere [docs/movie_generation_workflow.md:157-179]().
- **Keyframes**: The `VisualIdentityService` uses a "Sequential Chaining" strategy [docs/movie_generation_workflow.md:186-213](). The first shot of a scene references the Scene Image; subsequent shots reference the keyframe of the *previous* shot to maintain visual lock. The `KeyframePromptBuilder` applies the **Veo 3.1 formula**: `[Cinematography] + [Subject] + [Action] + [Context] + [Style]` [docs/movie_generation_workflow.md:223-231]().

For details, see [Keyframe & Scene Image Generation](#5.3).

---

## 5.4 Transition Video Generation & Final Composition
**Steps 5 and 6** handle the temporal assembly of the movie.
- **Transition Generation**: The `TransitionService` calls the `VectorEngineProvider` (Google Veo) to interpolate 8-second videos between the start and end keyframes of a shot [backend/src/tasks/movie.py:171-189]().
- **Final Composition**: The `MovieVideoService` uses FFmpeg to stitch all segments [backend/src/tasks/movie_composition.py:1-50](). A critical optimization is the **Duplicate Frame Removal** logic, which trims overlapping frames (approx. 1.5s per segment) to ensure smooth motion at 24fps [docs/movie_generation_workflow.md:317-332]().

For details, see [Transition Video Generation & Final Composition](#5.4).

---

## Data Model & Task Relationship
This diagram bridges the **Code Entity Space** by showing how the database models (SQLAlchemy) relate to the production steps.

**Movie Studio Entity Relationship**
```mermaid
erDiagram
    CHAPTER ||--o| MOVIE_SCRIPT : "generates"
    PROJECT ||--o{ MOVIE_CHARACTER : "owns"
    MOVIE_SCRIPT ||--o{ MOVIE_SCENE : "contains"
    MOVIE_SCENE ||--o{ MOVIE_SHOT : "decomposed into"
    MOVIE_SHOT ||--o| MOVIE_SHOT_TRANSITION : "has next"
    
    MOVIE_CHARACTER {
        string name
        string avatar_url
        json reference_images
    }
    MOVIE_SCENE {
        string scene_description
        string scene_image_url
    }
    MOVIE_SHOT {
        string shot_description
        string keyframe_url
        string dialogue
    }
    MOVIE_SHOT_TRANSITION {
        string video_url
        string video_task_id
        string status
    }
```
Sources: [backend/src/models/movie.py:12](), [backend/src/api/v1/movie_characters.py:138-169](), [docs/movie_generation_workflow.md:103-145]()

---

