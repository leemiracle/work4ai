<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 3 Production Pipeline · fetched 2026-11-12 -->

# Production Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docker-compose.release.yml
- docker-compose.selfhosted.release.yml
- frontend/public/locales/en/translation.json
- frontend/public/locales/zh/translation.json
- frontend/src/routes/_app/projects.$project/ingest.tsx
- readme/README_zh.md

</details>



The DramaClaw production pipeline is an industrialized, end-to-end workflow designed to transform raw manuscripts into finished short dramas. It automates heavy-lifting tasks—such as character extraction, script beat planning, and multi-modal asset generation—while maintaining creative control through a series of review and commit gates.

### Pipeline Overview

The pipeline follows a linear progression from ingestion to final composition, though it supports non-linear exploration via the **Freezone (Infinite Canvas)**. Each stage produces structured data (stored in SQLite) and media assets (stored in the filesystem) that serve as inputs for the next phase.

#### High-Level Data Flow
The following diagram illustrates the transition from natural language inputs to the code entities and tasks that drive the production stages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Manuscript["Raw Manuscript (txt/md/docx)"]
        Directives["Visual/Narrative Style Directives"]
    end

    subgraph "Code Entity Space (Backend)"
        IngestTask["ingest_fast (Task)"]
        StoryGraph["Cognee Knowledge Graph"]
        EpisodePlanner["Episode Planner Agent"]
        AssetLibrary["Asset Library (Xia Tang)"]
        BeatRegistry["Beat Source Text"]
    end

    subgraph "Production Stages"
        Stage1["1. Ingest & Graphing"]
        Stage2["2. Episode & Asset Planning"]
        Stage3["3. Sketch & Render"]
        Stage4["4. Audio & Video Gen"]
        Stage5["5. Composition"]
    end

    Manuscript --> IngestTask
    IngestTask --> StoryGraph
    StoryGraph --> Stage1
    
    Directives --> EpisodePlanner
    EpisodePlanner --> BeatRegistry
    BeatRegistry --> Stage2
    
    Stage1 --> AssetLibrary
    AssetLibrary --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
```
**Sources:** [README.md:133-138](), [frontend/src/routes/_app/projects.$project/ingest.tsx:71-79]()

---

### 1. Ingest and Story Graph
The pipeline begins by uploading a manuscript via the `IngestPageContent` UI. The system executes the `ingest_fast` task, which uses the Cognee knowledge graph to parse the text. This stage extracts characters, defines their relationships, and establishes a narrative timeline.
*   **Key Entities:** `UploadNovel`, `StartIngest`, `FormatCheck`.
*   **For details, see [Ingest and Story Graph](#3.1).**

**Sources:** [frontend/src/routes/_app/projects.$project/ingest.tsx:25-32](), [README.md:148-148]()

### 2. Episodes, Scripts, and Asset Planning
Once the story is graphed, the **Episode Planner Agent** segments the narrative into discrete episodes. Each episode is further broken down into "beats" (individual shots or scenes). During this stage, users plan the required **Identities** (Character consistency), **Scenes**, and **Props**.
*   **Key Entities:** `beat_source_text`, `SpineTemplate` (Drama vs. Narrated).
*   **For details, see [Episodes, Scripts, and Asset Planning](#3.2).**

**Sources:** [frontend/src/routes/_app/projects.$project/ingest.tsx:74-79](), [README.md:149-151]()

### 3. Beat Workbench: Sketches and Renders
This stage focuses on the visual foundation of each beat. The system generates a "Sketch Pool" (line-art or stylized grids). Users select a candidate to become the active sketch. This process can be augmented by **Director World**, which provides 3D spatial anchors and 360-degree panoramas to ensure spatial consistency across different camera angles.
*   **Key Entities:** `visual_style`, `Director World 3D`, `SketchPool`.
*   **For details, see [Beat Workbench: Sketches and Renders](#3.3).**

**Sources:** [frontend/src/routes/_app/projects.$project/ingest.tsx:87-106](), [README.md:152-153](), [README.md:157-158]()

### 4. Beat Workbench: Audio and Video Generation
With a confirmed render, the pipeline moves to temporal asset generation.
*   **Audio:** Uses **IndexTTS2** for emotion-aware Text-to-Speech synthesis based on the script's dialogue and narration.
*   **Video:** Employs **Seedance 2.0** or **SuperPower 1.x** to animate the rendered frames. The system manages a `VideoPool` for versioning different animation attempts.
*   **For details, see [Beat Workbench: Audio and Video Generation](#3.4).**

**Sources:** [README.md:153-154](), [frontend/public/locales/en/translation.json:66-68]()

### 5. Asset Library (Xia Tang)
The **Asset Library** acts as the project's persistent memory. It stores validated Character Portraits, Scene Plates, and Props. This ensures that a character's appearance remains consistent from Episode 1 to Episode 100. The system uses AI detection to verify that assets in the sketches match the library definitions.
*   **Key Entities:** `CharacterIdentity`, `ScenePlate`, `PropLibrary`.
*   **For details, see [Asset Library: Characters, Scenes, and Props](#3.5).**

**Sources:** [README.md:149-149](), [frontend/src/routes/_app/projects.$project/ingest.tsx:35-35]()

---

### System Orchestration
The pipeline is orchestrated by the `api` service, which handles task scheduling and credit management.

| Stage | Primary Task/Agent | Frontend Component | Output Entity |
| :--- | :--- | :--- | :--- |
| **Ingest** | `ingest_fast` | `IngestPageContent` | Story Graph / Chapters |
| **Planning** | `EpisodePlannerAgent` | `EpisodesWorkbench` | Script Beats |
| **Visuals** | `SketchGen` / `RenderTask` | `BeatWorkbench` | Active Sketch / Render |
| **Media** | `TTSTask` / `VideoGenTask` | `VideoPane` | Audio/Video Clips |
| **Final** | `ComposeTask` | `ProjectExport` | .mp4 / Subtitles |

```mermaid
graph LR
    subgraph "Backend Task Runners (novelvideo)"
        T1["ingest_fast"]
        T2["episode_plan"]
        T3["sketch_gen"]
        T4["video_gen"]
    end

    subgraph "Persistence (ce-data)"
        DB[("SQLite (state.db)")]
        FS["Filesystem (Media Storage)"]
    end

    T1 --> DB
    T2 --> DB
    T3 --> FS
    T4 --> FS
    
    DB -.-> T2
    FS -.-> T4
```
**Sources:** [docker-compose.release.yml:23-24](), [docker-compose.selfhosted.release.yml:53-54](), [README.md:188-188]()

---

