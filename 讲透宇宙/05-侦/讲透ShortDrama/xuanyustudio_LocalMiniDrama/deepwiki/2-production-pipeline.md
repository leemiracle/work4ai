<!-- source: DeepWiki mcp.deepwiki.com · repo xuanyustudio/LocalMiniDrama · page 2 Production Pipeline · fetched 2026-11-12 -->

# Production Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- backend-node/src/services/videoClient.js
- frontweb/src/views/FilmCreate.vue

</details>



The production pipeline in **LocalMiniDrama** is a structured, multi-stage workflow designed to transform a high-level story concept into a fully realized short drama. It orchestrates complex interactions between the frontend state machine, backend services, and various AI providers (DashScope, Volcengine, Kling, etc.) to automate scriptwriting, asset creation, and video synthesis.

The pipeline is primarily driven by the `FilmCreate.vue` component, which manages the sequential execution of these stages through a centralized state machine [frontweb/src/views/FilmCreate.vue:1-127]().

### Workflow Overview

The end-to-end process follows a linear progression, though users can jump between stages to refine specific assets.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Premise["Story Premise / Novel Text"]
        Script["Multi-Episode Script"]
        Extraction["Entity Extraction (LLM)"]
    end

    subgraph "Code Entity Space (backend-node/src/services/)"
        SGS["storyGenerationService"]
        NIS["novelImportService"]
        DS["dramaService (SQLite)"]
        AL["Asset Libraries (Character/Scene/Prop)"]
    end

    Premise -->|User Input| SGS
    Premise -->|File Upload| NIS
    SGS -->|Parsed JSON| DS
    NIS -->|Parsed JSON| DS
    DS -->|Text Context| Extraction
    Extraction -->|CRUD| AL

    subgraph "Visual & Audio Generation"
        Storyboard["Storyboard Generation (Streaming)"]
        Images["Image Generation (Async Polling)"]
        Video["Video Generation (Async Polling)"]
        TTS["TTS & Post-Processing"]
    end

    AL --> Storyboard
    Storyboard --> Images
    Images --> Video
    Video --> TTS
    TTS --> Final["Finished Video (.mp4)"]
```
**Sources:** [frontweb/src/views/FilmCreate.vue:86-96](), [backend-node/src/services/storyGenerationService.js:1-50](), [README.md:86-96]()

---

### 2.1 Story and Script Generation
The pipeline begins with **Story Generation**, where a user premise or a raw novel is converted into a structured drama format. 
- **LLM Expansion**: The `storyGenerationService` uses LLMs to expand a premise into multiple episodes [backend-node/src/services/storyGenerationService.js:1-20]().
- **Novel Import**: The `novelImportService` parses `.txt` or `.md` files, using regex to identify chapters and AI to rewrite them into script format [backend-node/src/services/novelImportService.js:1-40]().
- **Data Persistence**: Results are stored via `dramaService` into the `dramas` and `episodes` SQLite tables.

For details, see [Story and Script Generation](#2.1).

### 2.2 Asset Extraction and Management
Once a script exists, the system extracts key entities (Characters, Scenes, and Props).
- **Automated Extraction**: AI scans the script to identify recurring characters and locations, populating the `character_libraries` and `scene_libraries` [backend-node/src/services/characterLibraryService.js:1-30]().
- **Visual Anchors**: For each character, the system generates a "Four-View" reference sheet to ensure visual consistency across different shots.
- **Library System**: Assets can be drama-specific or pulled from a global library for reuse across projects [README.md:107-107]().

For details, see [Asset Extraction and Management](#2.2).

### 2.3 Storyboard Generation
The **Storyboard** stage breaks down the episode script into individual shots (frames).
- **Technical Specification**: Each storyboard entry includes camera angles (using an `angle_h/v/s` triplet), lighting, movement, and dialogue [CHANGELOG.md:126-126]().
- **Streaming & Polishing**: The system supports incremental streaming saves to prevent data loss during long AI generations [CHANGELOG.md:49-51]().
- **Universal Mode**: Supports a "Universal Segment" description for advanced video models like Kling Omni or Seedance 2.0 [CHANGELOG.md:29-30]().

For details, see [Storyboard Generation](#2.3).

### 2.4 Image Generation
Before video is generated, the system creates high-quality static images for each storyboard frame.
- **Prompt Engineering**: The `imageGenerationService` constructs complex prompts combining character descriptions, scene settings, and technical camera instructions.
- **Multi-Grid Support**: Includes features for quad-grid and nine-grid generation to provide variety or multi-angle references.
- **Provider Abstraction**: Normalizes requests across different APIs (DashScope, Gemini, Kling) and handles async polling for task completion [backend-node/src/services/imageGenerationService.js:1-100]().

For details, see [Image Generation](#2.4).

### 2.5 Video Generation
This stage transforms static images or text descriptions into video clips.
- **Protocol Routing**: The `videoClient.js` routes requests based on the configured provider (e.g., `volcengine_omni`, `kling_video`) [backend-node/src/services/videoClient.js:17-45]().
- **Continuity Frame Mode**: A specialized mode that extracts the last frame of a generated video to use as the starting frame for the next, ensuring temporal consistency [CHANGELOG.md:67-67]().
- **Task Lifecycle**: Managed via the `video_generations` table, tracking status from `pending` to `completed`.

For details, see [Video Generation](#2.5).

### 2.6 Video Merging, TTS, and Post-Processing
The final stage assembles individual clips into a cohesive episode.
- **TTS Synthesis**: The `ttsService` generates audio for character dialogue and narrator voiceovers (narration) [CHANGELOG.md:43-46]().
- **FFmpeg Assembly**: The `videoMergeService` uses FFmpeg to concatenate video segments, overlay audio, and burn in subtitles (SRT) [backend-node/src/services/videoMergeService.js:1-50]().
- **Normalization**: Ensures all clips match the project's target aspect ratio and frame rate before the final export.

For details, see [Video Merging, TTS, and Post-Processing](#2.6).

---

### Pipeline Technical Mapping

The following diagram maps the high-level production stages to the internal backend services and database tables.

```mermaid
graph LR
    subgraph "Frontend (FilmCreate.vue)"
        UI_Story["Story Tab"]
        UI_Asset["Asset Tab"]
        UI_SB["Storyboard Tab"]
        UI_Gen["Generation Tab"]
    end

    subgraph "Backend Services"
        SGS["storyGenerationService.js"]
        CLS["characterLibraryService.js"]
        SBS["storyboardService.js"]
        VGS["videoGenerationService.js"]
        VMS["videoMergeService.js"]
    end

    subgraph "Database (SQLite)"
        T_Dramas[("dramas")]
        T_Chars[("character_libraries")]
        T_SB[("storyboards")]
        T_Video[("video_generations")]
    end

    UI_Story --> SGS --> T_Dramas
    UI_Asset --> CLS --> T_Chars
    UI_SB --> SBS --> T_SB
    UI_Gen --> VGS --> T_Video
    T_Video --> VMS --> FinalOutput[".mp4 File"]
```
**Sources:** [backend-node/src/services/videoClient.js:1-45](), [frontweb/src/views/FilmCreate.vue:146-218](), [README.md:205-225]()

---

