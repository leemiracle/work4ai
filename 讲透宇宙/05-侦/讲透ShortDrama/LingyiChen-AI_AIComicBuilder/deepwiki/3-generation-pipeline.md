<!-- source: DeepWiki mcp.deepwiki.com · repo LingyiChen-AI/AIComicBuilder · page 3 Generation Pipeline · fetched 2026-11-12 -->

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/v0.2.0-release-article.md
- drizzle/0000_chemical_tyrannus.sql
- drizzle/meta/0000_snapshot.json
- images/lark-chat.png
- src/lib/ai/index.ts
- src/lib/ai/setup.ts
- src/lib/bootstrap.ts
- src/lib/pipeline/index.ts

</details>



The **Generation Pipeline** is the core engine of AI Comic Builder, orchestrating the transition from raw text input to a fully assembled video. It is designed as a series of modular, asynchronous stages managed by a centralized task queue. This architecture allows for human intervention at key milestones—such as refining character descriptions or adjusting storyboards—before proceeding to resource-intensive generation steps.

### Pipeline Overview

The pipeline follows a linear logical flow but supports concurrent execution for shot-level tasks. The high-level sequence is as follows:

1.  **Ingestion**: Script import (TXT/PDF/DOCX) or manual drafting.
2.  **Analysis**: Character extraction and automatic episode splitting.
3.  **Visualization**: Shot splitting (storyboarding) and character reference image generation.
4.  **Asset Generation**: Frame generation (continuity-aware) followed by video segment generation.
5.  **Assembly**: Final video stitching, subtitle burning, and BGM mixing.

#### Logical Workflow Diagram
The following diagram illustrates the progression of data through the system's functional stages.

"Pipeline Workflow"
```mermaid
graph TD
    subgraph "Ingestion & Analysis"
        A["Script Input"] --> B["Script Parsing"]
        B --> C["Character Extraction"]
        C --> D["Episode Splitting"]
    end

    subgraph "Creative Visualization"
        D --> E["Shot Splitting"]
        E --> F["Frame Generation"]
    end

    subgraph "Production"
        F --> G["Video Generation"]
        G --> H["Video Assembly"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-width:4px
```

**Sources:**
- [README.md:141-151]()
- [src/lib/pipeline/index.ts:11-22]()

---

### Task Orchestration

The pipeline is powered by an asynchronous worker system. When a user triggers a generation action (e.g., "Generate Storyboard"), the system does not execute the logic immediately. Instead, it creates a entry in the `tasks` table, which is then picked up by a background worker.

#### Code Entity Space: Task Execution
This diagram bridges the high-level task types to the specific handler functions defined in the codebase.

"Task-to-Handler Mapping"
```mermaid
graph LR
    subgraph "Task Queue (tasks table)"
        T1["Task: script_parse"]
        T2["Task: character_extract"]
        T3["Task: shot_split"]
        T4["Task: frame_generate"]
        T5["Task: video_generate"]
    end

    subgraph "Pipeline Handlers (src/lib/pipeline/)"
        H1["handleScriptParse"]
        H2["handleCharacterExtract"]
        H3["handleShotSplit"]
        H4["handleFrameGenerate"]
        H5["handleVideoGenerate"]
    end

    T1 --> H1
    T2 --> H2
    T3 --> H3
    T4 --> H4
    T5 --> H5

    subgraph "Infrastructure"
        W["startWorker()"] -- "polls" --> T1
        RH["registerHandlers()"] -- "binds" --> H1
    end
```

**Sources:**
- [src/lib/task-queue/index.ts:1-22]() (Implicitly referenced via registration)
- [src/lib/pipeline/index.ts:1-22]()
- [src/lib/bootstrap.ts:18-22]()

---

### Pipeline Stages

Detailed documentation for each stage can be found in the child pages linked below.

#### 1. Task Queue System
The backbone of the pipeline. It manages the `tasks` table in SQLite, handles atomic task claiming (via `dequeueTask`), and manages retries.
*For details, see [Task Queue System](#3.1).*

#### 2. Script Ingestion & Parsing
Handles the conversion of raw documents into structured data. It utilizes `mammoth` for DOCX and `unpdf` for PDF files. The output is a structured project outline or a set of episodes.
*For details, see [Script Import & Parsing](#3.2) and [Script Generation (Outline & Draft)](#3.3).*

#### 3. Character & Storyboard Management
Extracts character entities into the `characters` table and splits scripts into individual `shots`. This stage focuses on maintaining visual consistency through character reference cards and cinematic descriptions.
*For details, see [Character Extraction & Management](#3.4) and [Shot Splitting & Storyboard](#3.5).*

#### 4. Frame & Video Generation
The generative core. Frame generation uses a "temporal continuity chain" (linking `last_frame` of a shot to `first_frame` of the next). Video generation then uses these frames as anchors for image-to-video diffusion.
*For details, see [Frame Generation](#3.6) and [Video Generation](#3.7).*

#### 5. Final Assembly
The post-production stage. It uses `fluent-ffmpeg` to merge individual `.mp4` shot assets, burn subtitles from the `dialogues` table, and apply cross-fade transitions.
*For details, see [Video Assembly & Post-Processing](#3.8).*

---

### System Initialization

The pipeline is initialized during the application bootstrap sequence. This ensures that providers are configured and handlers are registered before the worker begins polling.

"Bootstrap Sequence"
```mermaid
sequenceDiagram
    participant B as bootstrap.ts
    participant D as db/index.ts
    participant P as ai/setup.ts
    participant H as pipeline/index.ts
    participant W as task-queue/index.ts

    B->>D: runMigrations()
    B->>P: initializeProviders()
    B->>H: registerPipelineHandlers()
    H->>W: registerHandlers(handlers)
    B->>W: startWorker()
```

**Sources:**
- [src/lib/bootstrap.ts:8-25]()
- [src/lib/ai/setup.ts:8-31]()
- [src/lib/pipeline/index.ts:11-22]()
- [drizzle/0000_chemical_tyrannus.sql:49-62]()

---

