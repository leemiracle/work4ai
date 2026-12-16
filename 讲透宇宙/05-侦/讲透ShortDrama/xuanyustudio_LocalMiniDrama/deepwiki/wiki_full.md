# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- CHANGELOG.md
- README.md
- backend-node/README.md
- desktop/package-lock.json
- docs/en.md
- run_dev.bat

</details>



LocalMiniDrama is a fully open-source, locally-running AI short drama and comic generation tool. It provides an end-to-end production pipeline that transforms a simple story premise into a fully synthesized video with dialogue, background music, and subtitles, while ensuring that all user data and assets remain on the local machine [README.md:3-5]().

The system is built entirely in JavaScript and leverages a variety of AI providers (including Alibaba DashScope, Volcengine, and Kling) for text, image, and video generation [README.md:25-27]().

## System Architecture

LocalMiniDrama utilizes a three-tier architecture designed for both desktop portability and web-based development flexibility.

*   **Desktop Wrapper (`desktop/`)**: An Electron-based shell that manages the application lifecycle, orchestrates backend/frontend startup, and handles local file system operations [README.md:222]().
*   **Backend (`backend-node/`)**: A Node.js Express server that manages the SQLite database, executes the AI generation pipeline, and interfaces with external AI APIs [backend-node/README.md:1-3]().
*   **Frontend (`frontweb/`)**: A Vue 3 application built with Vite and Element Plus, providing the "Production Studio" interface for script editing and asset management [README.md:213-214]().

### Communication Flow

The following diagram illustrates how the components interact during a typical user session.

**System Component Interaction**
```mermaid
graph TD
    subgraph ["Desktop Space (Electron)"]
        main["main.js (Main Process)"]
    end

    subgraph ["Frontend Space (Vue 3)"]
        ui["Vue Components (FilmCreate.vue)"]
        pinia["Pinia Store"]
    end

    subgraph ["Backend Space (Node.js)"]
        app["app.js (Express)"]
        service["Services (dramaService.js)"]
        db[("drama_generator.db (SQLite)")]
    end

    main -->|"Starts"| app
    ui -->|"API Requests (/api/v1)"| app
    app --> service
    service --> db
    ui <--> pinia
```
Sources: [README.md:205-225](), [backend-node/README.md:74-128](), [desktop/package-lock.json:2-29]()

For details, see [System Architecture](#1.2).

## Production Pipeline

The core value of LocalMiniDrama is its automated "One-Click" pipeline that handles the complex transition from natural language scripts to visual media.

| Stage | Code Entity / Service | Description |
| :--- | :--- | :--- |
| **Story Generation** | `storyGenerationService.js` | Expands a synopsis into a multi-episode script [README.md:88](). |
| **Asset Extraction** | `characterGenerationService.js` | AI-driven extraction of characters, scenes, and props [backend-node/README.md:117-120](). |
| **Storyboard** | `episodeStoryboardService.js` | Breaks scripts into shots with camera angles and dialogue [backend-node/README.md:111](). |
| **Media Gen** | `imageClient.js` / `videoClient.js` | Unified interface for calling various AI providers [backend-node/README.md:115-116](). |
| **Synthesis** | `videoMergeService.js` | Uses FFmpeg to concatenate clips and burn subtitles [backend-node/README.md:114](). |

### From Script to Video

This diagram maps the transition from natural language concepts to the code entities that process them.

**Pipeline Mapping: Concepts to Code**
```mermaid
graph LR
    subgraph ["Natural Language Space"]
        premise["Story Premise"]
        script["Drama Script"]
        prompt["AI Prompts"]
    end

    subgraph ["Code Entity Space"]
        gen["storyGenerationService.js"]
        sb["episodeStoryboardService.js"]
        ai["aiClient.js"]
        vClient["videoClient.js"]
    end

    premise --> gen
    gen --> script
    script --> sb
    sb --> prompt
    prompt --> ai
    ai --> vClient
```
Sources: [README.md:86-95](), [backend-node/README.md:109-126](), [CHANGELOG.md:123-132]()

## Data Management

The application uses **SQLite** (via `better-sqlite3`) for persistent storage [README.md:232](). Data is organized into projects (Dramas), which contain Episodes, Storyboards, and associated Media Assets.

*   **Local Storage**: Assets like images and videos are stored in `./data/storage/` [backend-node/README.md:143-145]().
*   **Portability**: Projects can be exported and imported as ZIP files, including all database records and media files, via `dramaExportService.js` and `dramaImportService.js` [backend-node/README.md:123-124]().

## Navigation

*   **[Getting Started](#1.1)**: Step-by-step setup for users and developers. Covers `config.yaml` and environment requirements [README.md:134-181]().
*   **[System Architecture](#1.2)**: Detailed breakdown of the Electron, Node.js, and Vue 3 integration [README.md:202-235]().
*   **Production Pipeline**: Deep dive into script generation, asset management, and video synthesis [CHANGELOG.md:28-78]().
*   **Backend Services**: Documentation on the AI abstraction layer and prompt engineering [CHANGELOG.md:108-111]().
*   **Desktop App**: Details on the Electron main process and build distribution [desktop/package-lock.json:24-28]().

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- backend-node/configs/config.yaml
- backend-node/src/routes/settings.js
- backend-node/src/services/videoService.js
- desktop/electron-builder-lite.json
- docs/configuration.md
- docs/quickstart.md
- frontweb/index.html
- run_dev.bat

</details>



LocalMiniDrama is a three-tier AI-assisted video production suite designed for high-concurrency short-drama generation. This guide covers the setup procedures for both end-users utilizing the compiled Windows binaries and developers setting up the local environment for extension.

## Environment Requirements

Before proceeding with the developer setup, ensure your system meets the following requirements:

| Dependency | Minimum Version | Role |
| :--- | :--- | :--- |
| **Node.js** | `>= 18.x` | Runtime for backend services and frontend build tools [docs/quickstart.md:47-47]() |
| **npm** | Included with Node | Package management [docs/quickstart.md:48-48]() |
| **FFmpeg** | Latest Stable | Required for video normalization and merging [backend-node/src/services/videoService.js:163-167]() |
| **SQLite3** | Native (via `better-sqlite3`) | Local data persistence [docs/quickstart.md:182-182]() |

Sources: [docs/quickstart.md:43-51](), [backend-node/src/services/videoService.js:161-167]()

---

## 1. End-User Setup (Windows EXE)

The simplest way to use LocalMiniDrama is via the pre-compiled Windows executable.

1. **Download**: Obtain the latest `Setup.exe` (installer) or portable `.exe` from the GitHub Releases page [docs/quickstart.md:24-27]().
2. **Launch**: Running the application initializes the internal Node.js backend automatically [docs/quickstart.md:28-28]().
3. **Configuration**: On first run, the system creates a configuration directory at `%APPDATA%\LocalMiniDrama\backend\configs\config.yaml` [docs/quickstart.md:30-33]().
4. **AI Setup**: Use the **"AI Config"** button in the UI to input your API keys for text, image, and video providers [docs/quickstart.md:35-37]().

Sources: [docs/quickstart.md:22-38]()

---

## 2. Developer Setup (Dev Mode)

Developers can run the frontend and backend independently to enable hot-reloading and debugging.

### Backend Initialization
The backend is an Express-based Node.js application.
```bash
cd backend-node
npm install
cp configs/config.example.yaml configs/config.yaml
npm run migrate  # Initializes the SQLite schema
npm run dev      # Starts server on port 5679
```
[docs/quickstart.md:53-75]()

### Frontend Initialization
The frontend is a Vue 3 application using Vite.
```bash
cd frontweb
npm install
npm run dev      # Starts dev server on port 3013
```
[docs/quickstart.md:85-99]()

### One-Click Development Scripts
For convenience, use the provided batch or PowerShell scripts to launch both tiers simultaneously. These scripts perform port arbitration (killing existing processes on port `5679`) before startup [run_dev.bat:4-10]().

*   **Windows CMD**: `run_dev.bat` [run_dev.bat:1-24]()
*   **PowerShell**: `.\run_dev.ps1` [docs/quickstart.md:112-114]()

### System Bootstrapping Diagram
The following diagram illustrates the relationship between the startup scripts and the application entities.

**Entity Mapping: Bootstrapping Flow**
```mermaid
graph TD
    subgraph "Startup Scripts"
        A["run_dev.bat"]
        B["run_dev.ps1"]
    end

    subgraph "Backend Entity Space (backend-node/)"
        C["Express Server (port 5679)"]
        D["SQLite (drama_generator.db)"]
        E["config.yaml"]
    end

    subgraph "Frontend Entity Space (frontweb/)"
        F["Vite Dev Server (port 3013)"]
        G["Vue 3 App"]
    end

    A -->|"npm run dev"| C
    B -->|"npm run dev"| C
    A -->|"npm run dev"| F
    B -->|"npm run dev"| F
    C -->|"better-sqlite3"| D
    C -->|"loadConfig()"| E
    F -->|"Proxy API Requests"| C
```
Sources: [run_dev.bat:14-20](), [docs/quickstart.md:155-160](), [backend-node/configs/config.yaml:14-16]()

---

## 3. Configuration Structure

The `config.yaml` file controls system-level parameters, while AI provider details are stored in the database via the UI.

### config.yaml Key Sections
*   **`server`**: Port and host definitions (Default: `5679`) [backend-node/configs/config.yaml:6-8]().
*   **`database`**: Path to the SQLite file [backend-node/configs/config.yaml:14-16]().
*   **`storage`**: Local path for generated assets (images, videos, merged files) [backend-node/configs/config.yaml:19-21]().
*   **`style`**: Global defaults for image ratios, video ratios, and prompt suffixes [backend-node/configs/config.yaml:30-38]().

### Data Directory Layout
The application maintains a structured storage layout for project portability.
```text
data/
├── drama_generator.db    # SQLite Database
└── storage/
    ├── images/           # Storyboard frames
    ├── characters/       # Reference character sheets
    ├── scenes/           # Background/Environment assets
    ├── videos/           # Generated .mp4 segments
    └── merged/           # Final episode exports
```
[docs/quickstart.md:231-240]()

Sources: [backend-node/configs/config.yaml:1-41](), [docs/quickstart.md:149-171]()

---

## 4. AI Service Configuration

The system supports multiple providers (DashScope, Volcengine, OpenAI, etc.) through a unified abstraction layer.

### Setup Macros
In the **AI Config** view, users can use "One-click" macros for major Chinese providers:
*   **DashScope (Tongyi)**: Sets base URL to `https://dashscope.aliyuncs.com/compatible-mode/v1` [docs/configuration.md:89-94]().
*   **Volcengine (Doubao)**: Sets base URL to `https://ark.cn-beijing.volces.com/api/v3` and maps models like `Doubao-pro-32k` [docs/configuration.md:112-118]().

### Data Flow for AI Requests
This diagram bridges the natural language request (Prompt) to the specific code services that handle AI interactions.

**Entity Mapping: AI Request Pipeline**
```mermaid
graph LR
    subgraph "Frontend (frontweb/)"
        UI["DramaDetail.vue / FilmCreate.vue"]
    end

    subgraph "Backend Service Layer (backend-node/src/services/)"
        SC["settingsService.js"]
        VC["videoService.js"]
        AC["aiClient.js"]
    end

    subgraph "External API Space"
        DS["DashScope API"]
        VE["Volcengine API"]
    end

    UI -->|"API v1 Request"| SC
    SC -->|"Fetch Config"| AC
    AC -->|"resolveRemoteVideoUrl"| VC
    AC -->|"HTTP POST"| DS
    AC -->|"HTTP POST"| VE
```
Sources: [backend-node/src/services/videoService.js:1-10](), [backend-node/src/routes/settings.js:27-34](), [docs/configuration.md:42-46]()

---

## 5. FAQ & Troubleshooting

### Port Conflicts
If the backend fails to start, ensure port `5679` is not in use. The `run_dev.bat` script includes a `taskkill` command to clear previous instances [run_dev.bat:5-10]().

### Missing Dependencies
If `better-sqlite3` fails to load, ensure you have the appropriate build tools for C++ (Python and Visual Studio Build Tools on Windows) as it is a native module [docs/quickstart.md:192-199]().

### Video Normalization Failures
The system uses FFmpeg to ensure all generated video segments have consistent dimensions and encoding (H.264, YUV420p) to prevent glitches during merging [backend-node/src/services/videoService.js:168-171](). If normalization fails, verify `ffmpeg` is accessible in the system PATH or the `tools/` directory [backend-node/src/services/videoService.js:86-86]().

Sources: [run_dev.bat:4-12](), [docs/quickstart.md:190-200](), [backend-node/src/services/videoService.js:158-185]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/04_async_tasks_columns.sql
- backend-node/src/app.js
- backend-node/src/logger.js
- backend-node/src/server.js
- desktop/main.js
- desktop/package.json
- desktop/scripts/initial-migrations/01_init.sql
- desktop/scripts/initial-migrations/04_async_tasks_columns.sql
- docs/changelog.md
- frontweb/public/wx.jpg
- frontweb/src/router/index.js
- frontweb/vite.config.js

</details>



LocalMiniDrama is built on a three-tier architecture designed to bridge high-level AI creative workflows with local desktop execution. It combines a **Vue 3** frontend for production management, an **Express (Node.js)** backend for orchestration and data persistence, and an **Electron** wrapper that provides a native desktop experience and handles lifecycle management.

## Three-Tier Architecture Overview

The system is divided into three distinct layers that operate together to provide a seamless "AI Drama Studio" experience.

1.  **Desktop Wrapper (`desktop/`)**: An Electron-based container that bootstraps the environment, manages the backend process, and handles native file system operations [desktop/main.js:1-26]().
2.  **Backend Node.js (`backend-node/`)**: An Express server that manages the SQLite database, handles AI provider integrations (text, image, video), and coordinates heavy tasks like FFmpeg video merging [backend-node/src/app.js:1-59]().
3.  **Frontend Web (`frontweb/`)**: A Vue 3 SPA (Single Page Application) that provides the user interface for storyboarding, asset management, and the production pipeline [frontweb/src/router/index.js:1-43]().

### System Component Relationship

The following diagram illustrates how the different code entities interact across the three tiers.

**Title: Component Interaction and Data Flow**
```mermaid
graph TD
    subgraph "Desktop Tier (Electron)"
        Main["main.js (Main Process)"]
        FPort["findFreePort()"]
        EB["electron-builder (Packaging)"]
    end

    subgraph "Frontend Tier (Vue 3)"
        UI["DramaDetail.vue / FilmCreate.vue"]
        Router["router/index.js"]
        Vite["vite.config.js (Proxy)"]
    end

    subgraph "Backend Tier (Express)"
        App["app.js (Express App)"]
        Router_B["routes/index.js"]
        DB["db/index.js (better-sqlite3)"]
        Migrate["db/migrate.js"]
        Static["/static (Asset Serving)"]
    end

    subgraph "External"
        AI["AI Providers (DashScope/Kling/etc)"]
    end

    Main -->|"starts"| App
    Main -->|"loads URL"| UI
    UI -->|"API Requests"| Vite
    Vite -->|"Proxy to :5679"| App
    App -->|"Routes"| Router_B
    Router_B -->|"Query/Write"| DB
    DB -->|"Runs"| Migrate
    App -->|"API Calls"| AI
    App -->|"Serves"| Static
    Static -->|"Images/Videos"| UI
```
**Sources:** [desktop/main.js:40-63](), [backend-node/src/app.js:10-59](), [frontweb/vite.config.js:12-25](), [frontweb/src/router/index.js:5-42]()

---

## Communication and Lifecycle

### Port Arbitration and Startup
The application uses a dynamic port allocation strategy to avoid conflicts with other local services.
-   **Port Discovery**: The Electron main process uses `findFreePort(5679)` to check if the default port is available. If occupied, the OS assigns a random free port [desktop/main.js:160-176]().
-   **Backend Bootstrap**: Once a port is secured, Electron initializes the backend environment in the user's data directory (`userData/backend`) [desktop/main.js:58-63](). It ensures necessary directories (`configs`, `data`, `logs`) exist and copies the bundled `config.yaml` if missing [desktop/main.js:65-82]().
-   **Window Loading**: The `BrowserWindow` is then instructed to load `http://127.0.0.1:{port}` [desktop/main.js:178-201]().

### Static Asset Serving
The backend serves two types of static content:
1.  **Frontend Assets**: In packaged mode, the Express app serves the compiled Vue 3 `dist` folder, handling SPA routing by redirecting non-API requests to `index.html` [backend-node/src/app.js:61-78]().
2.  **Generated Media**: Images and videos generated by AI or uploaded by the user are served via the `/static` mount point, which maps to the local storage path defined in `config.yaml` [backend-node/src/app.js:38-49]().

### Request Flow: UI to AI Provider
A typical request (e.g., generating a storyboard image) follows this path:
1.  **Frontend**: `FilmCreate.vue` sends a POST request to `/api/v1/image-generations`.
2.  **Backend Proxy**: During development, `vite.config.js` proxies this to the Node.js server [frontweb/vite.config.js:15-19]().
3.  **Express Router**: `app.js` passes the request through `setupRouter` to the specific image generation controller [backend-node/src/app.js:59]().
4.  **Service Layer**: The backend validates the request, creates an entry in the `image_generations` table [desktop/scripts/initial-migrations/01_init.sql:167-190](), and invokes the `aiClient` to communicate with the external provider.

---

## Data Architecture

The system uses **SQLite** (via `better-sqlite3`) for local data persistence. The schema is designed to support a multi-episode drama structure with complex relationships between scripts, storyboards, and AI-generated assets.

**Title: Database Entity Relationship (Code Symbols)**
```mermaid
erDiagram
    dramas ||--o{ episodes : "contains"
    episodes ||--o{ storyboards : "has"
    dramas ||--o{ characters : "owns"
    dramas ||--o{ scenes : "owns"
    storyboards ||--o{ image_generations : "triggers"
    storyboards ||--o{ video_generations : "triggers"
    episodes ||--o{ video_merges : "results_in"

    dramas {
        int id
        string title
        string status
    }
    episodes {
        int id
        int drama_id
        string script_content
    }
    storyboards {
        int id
        int episode_id
        string image_prompt
        string video_prompt
    }
    ai_service_configs {
        int id
        string service_type
        string api_key
    }
    async_tasks {
        string id
        string status
        string result
    }
```
**Sources:** [desktop/scripts/initial-migrations/01_init.sql:3-229](), [backend-node/migrations/04_async_tasks_columns.sql:1-5]()

### Key Data Entities
-   **`dramas`**: The root project entity containing global metadata like style and genre [desktop/scripts/initial-migrations/01_init.sql:3-18]().
-   **`storyboards`**: The core unit of production, linking script actions to specific AI prompts and generated media [desktop/scripts/initial-migrations/01_init.sql:36-60]().
-   **`ai_service_configs`**: Stores API credentials and model preferences for different vendors (e.g., OpenAI, DashScope) [desktop/scripts/initial-migrations/01_init.sql:132-150]().
-   **`async_tasks`**: Manages the lifecycle of long-running operations like video generation or polling [desktop/scripts/initial-migrations/01_init.sql:152-165]().

---

## Desktop Integration and Packaging

The Electron process is responsible for more than just displaying the UI; it manages the underlying infrastructure.

| Feature | Implementation Detail |
| :--- | :--- |
| **FFmpeg Management** | Automatically extracts bundled `ffmpeg` binaries to `userData/backend/tools/ffmpeg/` on first run to ensure video processing capabilities [desktop/main.js:106-147](). |
| **Vendor Lock** | Syncs `vendor_lock` settings from the bundled config to the user's local config to enforce specific AI provider strategies [desktop/main.js:84-98](). |
| **Native Modules** | Uses `asarUnpack` for `better-sqlite3` and `sharp` to ensure native C++ bindings function correctly within the compressed archive [desktop/package.json:51-54](). |
| **Resource Mapping** | Uses `extraResources` to bundle the frontend distribution, example dramas, and FFmpeg binaries into the final executable [desktop/package.json:55-71](). |

**Sources:** [desktop/main.js:5-16](), [desktop/package.json:38-81](), [backend-node/src/server.js:20-29]()

---

# Page: Production Pipeline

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

# Page: Story and Script Generation

# Story and Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/src/routes/drama.js
- backend-node/src/routes/sceneModelMap.js
- backend-node/src/routes/videos.js
- backend-node/src/services/dramaService.js
- backend-node/src/services/episodeStoryboardService.js
- backend-node/src/services/novelImportService.js
- backend-node/src/services/storyGenerationService.js
- frontweb/src/api/drama.js
- frontweb/src/components/EpisodeBatchImportDialog.vue
- frontweb/src/main.js
- frontweb/src/styles/theme.css
- frontweb/src/views/DramaDetail.vue
- frontweb/src/views/FilmList.vue

</details>



This page documents the process of transforming a user premise or existing novel text into a structured, multi-episode drama script. This stage is the foundation of the production pipeline, providing the narrative content required for subsequent asset extraction and storyboard generation.

## Overview

The generation pipeline supports two primary workflows:
1.  **AI Story Expansion**: Expanding a short premise (e.g., "A modern CEO travels back to the Tang Dynasty") into a full multi-episode script using LLMs.
2.  **Novel-to-Drama Import**: Parsing existing `.txt` files, splitting them into chapters via regex, and optionally using AI to summarize long prose into dialogue-heavy drama scripts.

## Core Services

### storyGenerationService
The `storyGenerationService` handles the expansion of a user's prompt into a structured series of episodes. It constructs specific system and user prompts to ensure the AI returns a valid narrative structure.

*   **Key Function**: `generateStory(db, log, body)` [backend-node/src/services/storyGenerationService.js:7-91]().
*   **Token Management**: It calculates a `minTokensNeeded` based on the episode count (approx. 2200 tokens per episode) to prevent truncated responses [backend-node/src/services/storyGenerationService.js:22]().
*   **Data Normalization**: It handles various AI output formats (arrays, wrapped objects, or plain text) and normalizes them into a standard episode list [backend-node/src/services/storyGenerationService.js:51-71]().

### novelImportService
This service provides the logic for processing long-form text. It can operate in a rule-based mode for fast parsing or an AI-assisted mode for script rewriting.

*   **Chapter Detection**: Uses `detectChaptersByRules(text)` with predefined regex patterns (e.g., `^第...章`, `^Chapter \d+`) to split large text blocks [backend-node/src/services/novelImportService.js:12-48]().
*   **AI Summarization**: `summarizeChapterToScript` calls the AI to convert prose into "drama format," focusing on scene descriptions, character dialogue, and action instructions [backend-node/src/services/novelImportService.js:53-75]().

### dramaService (Data Layer)
The `dramaService` acts as the CRUD layer for the `dramas` and `episodes` tables in the SQLite database.

*   **Persistence**: `createDrama` initializes a project with metadata like `storage_folder_label` for physical file organization [backend-node/src/services/dramaService.js:27-60]().
*   **Deep Loading**: `getDrama` performs a complex join/fetch operation to load a drama project along with its episodes, storyboards, characters, and scenes [backend-node/src/services/dramaService.js:67-162]().

## Implementation Flow: Premise to Script

The following diagram illustrates how a user's natural language prompt is processed by the system and stored as code entities.

**Diagram: Story Generation Request Flow**
```mermaid
graph TD
    User["User Premise (Text)"] --> UI["DramaDetail.vue / FilmList.vue"]
    UI --> API["POST /api/v1/dramas (createDrama)"]
    API --> S_Gen["storyGenerationService.js"]
    
    subgraph "AI Processing Space"
        S_Gen --> Prompt["promptI18n.getStoryExpansionSystemPrompt"]
        Prompt --> AI_Client["aiClient.generateText"]
        AI_Client --> LLM["LLM (DeepSeek/GPT/etc)"]
        LLM -- "JSON String" --> Parser["safeParseAIJSON"]
    end
    
    subgraph "Code Entity Space"
        Parser --> DramaObj["Drama Object (title, genre, style)"]
        Parser --> EpList["Episode List (episode_number, script_content)"]
        DramaObj --> DB_Dramas[("Table: dramas")]
        EpList --> DB_Episodes[("Table: episodes")]
    end
    
    DB_Dramas -.->|id| DB_Episodes
```
Sources: [backend-node/src/services/storyGenerationService.js:7-31](), [backend-node/src/services/dramaService.js:27-57](), [frontweb/src/api/drama.js:7-12]()

## Batch Chapter Parsing

For users importing existing novels, the `EpisodeBatchImportDialog` component provides a local parsing engine before data is sent to the server.

*   **Regex Engine**: `splitNovelChapters` allows users to define custom regex patterns (default: `^\\s*(第[0-9...]+[章回节])`) to identify chapter boundaries [frontweb/src/components/EpisodeBatchImportDialog.vue:172-191]().
*   **Batch Construction**: `buildEpisodesFromChapters` groups multiple chapters into single episodes based on the `chaptersPerEpisode` setting [frontweb/src/components/EpisodeBatchImportDialog.vue:193-210]().

**Diagram: Novel Import Pipeline**
```mermaid
graph LR
    subgraph "Frontend (Browser)"
        TXT[".txt File"] --> FileReader["FileReader.readAsText"]
        FileReader --> Regex["splitNovelChapters (Regex)"]
        Regex --> Preview["Preview Table (Vue)"]
    end
    
    subgraph "Backend (Node.js)"
        Preview --> Save["dramaAPI.saveEpisodes"]
        Save --> S_Drama["dramaService.saveEpisodes"]
        S_Drama --> SQL["INSERT INTO episodes"]
    end
```
Sources: [frontweb/src/components/EpisodeBatchImportDialog.vue:145-160](), [frontweb/src/components/EpisodeBatchImportDialog.vue:172-180](), [backend-node/src/routes/drama.js:108-116]()

## Data Structure and CRUD

The system uses a relational model to manage the hierarchy of a drama project.

### Database Interaction
| Function | File | Description |
| :--- | :--- | :--- |
| `createDrama` | `dramaService.js` | Inserts a new row into `dramas` with `status='draft'`. |
| `saveEpisodes` | `dramaService.js` | Performs a bulk update/insert of episode scripts for a drama. |
| `listDramas` | `dramaService.js` | Supports pagination, keyword search, and filtering by status/genre. |
| `getDrama` | `dramaService.js` | Hydrates a full Drama object with all nested episodes and assets. |

Sources: [backend-node/src/services/dramaService.js:27-60](), [backend-node/src/services/dramaService.js:67-75](), [backend-node/src/services/dramaService.js:164-188]()

### API Routing
The backend exposes these capabilities via Express routes defined in `backend-node/src/routes/drama.js`. Key endpoints include:
*   `POST /api/v1/dramas`: Create project [backend-node/src/routes/drama.js:7-21]().
*   `PUT /api/v1/dramas/:id/episodes`: Save/Update script content [backend-node/src/routes/drama.js:108-116]().
*   `GET /api/v1/dramas/examples`: List pre-packaged example projects [backend-node/src/routes/drama.js:201-215]().

Sources: [backend-node/src/routes/drama.js:1-215](), [frontweb/src/api/drama.js:3-69]()

---

# Page: Asset Extraction and Management

# Asset Extraction and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/src/routes/characterLibrary.js
- backend-node/src/routes/characters.js
- backend-node/src/routes/prop.js
- backend-node/src/routes/propLibrary.js
- backend-node/src/routes/sceneLibrary.js
- backend-node/src/routes/scenes.js
- backend-node/src/services/backgroundExtractionService.js
- backend-node/src/services/characterGenerationService.js
- backend-node/src/services/characterLibraryService.js
- backend-node/src/services/framePromptService.js
- backend-node/src/services/propExtractionService.js
- backend-node/src/services/propImageGenerationService.js
- backend-node/src/services/propLibraryService.js
- backend-node/src/services/propService.js
- backend-node/src/services/sceneLibraryService.js
- backend-node/src/services/sceneService.js
- frontweb/src/api/characters.js
- frontweb/src/api/props.js
- frontweb/src/api/scenes.js
- frontweb/src/composables/filmCreate/useCharacters.js
- frontweb/src/composables/filmCreate/useProps.js
- frontweb/src/composables/filmCreate/useScenes.js

</details>



This section details the automated extraction of characters, scenes, and props from scripts using LLMs, their management within drama-scoped and global libraries, and the specialized systems for maintaining visual consistency (Identity Anchors and Four-View sheets).

## 1. Extraction Pipeline Architecture

The extraction process transforms natural language scripts into structured database entities. Each asset type (Character, Scene, Prop) has a dedicated service that follows an asynchronous task pattern.

### Data Flow: Script to Entity
The system uses `aiClient.generateText` to call LLMs with specialized system prompts defined in `promptI18n.js`.

| Asset Type | Service | Trigger | AI Scene Key |
| :--- | :--- | :--- | :--- |
| **Character** | `characterGenerationService.js` | `onGenerateCharacters` | `role_extraction` |
| **Scene** | `backgroundExtractionService.js` | `onExtractScenes` | `scene_extraction` |
| **Prop** | `propExtractionService.js` | `onExtractProps` | `prop_extraction` |

### Character Extraction
`characterGenerationService.js` parses script content to identify names, roles (main/supporting), appearances, and personalities [backend-node/src/services/characterGenerationService.js:35-86](). It uses `safeParseAIJSON` to handle LLM outputs and `extractFirstArray` to normalize results [backend-node/src/services/characterGenerationService.js:92-93](). 

### Scene and Prop Extraction
- **Scenes:** Extracted via `backgroundExtractionService.js`. It identifies locations, time of day, and atmosphere [backend-node/src/services/backgroundExtractionService.js:38-58](). If the script is in Chinese but the configuration is English, it performs translation via `translatePromptToChinese` [backend-node/src/services/backgroundExtractionService.js:25-36]().
- **Props:** Managed by `propExtractionService.js`, which identifies key objects mentioned in the dialogue or action lines [backend-node/src/services/propExtractionService.js:9-54]().

**Sources:** [backend-node/src/services/characterGenerationService.js:1-189](), [backend-node/src/services/backgroundExtractionService.js:1-166](), [backend-node/src/services/propExtractionService.js:1-151]().

## 2. Visual Consistency Systems

LocalMiniDrama implements two core systems to ensure that AI-generated images remain consistent across multiple shots.

### 2.1 Identity Anchor System
When a character is extracted, the system asynchronously triggers `enrichIdentityAnchors`. This "distills" the raw appearance text into six structured visual anchors stored in the `identity_anchors` column [backend-node/src/services/characterGenerationService.js:13-33]().

**Anchor Categories:**
- **Face Shape:** e.g., Oval, Chiseled.
- **Facial Features:** e.g., High bridge nose, deep-set eyes.
- **Hair Style:** e.g., Black bob, messy undercut.
- **Skin Texture:** e.g., Weathered, porcelain.
- **Color Anchors:** Mapping specific parts to hex or color names.
- **Unique Marks:** e.g., Scar on left cheek, silver earring.

These anchors are later injected into storyboard prompts via `buildCharacterAnchorText` in `framePromptService.js` to ensure the image generator receives structured identity data rather than vague descriptions [backend-node/src/services/framePromptService.js:87-117]().

### 2.2 Four-View Reference Sheets
To provide a stable reference for character and scene consistency, the system generates "Four-View" images (usually consisting of front, side, back, and 3/4 views or different lighting/angles for scenes).

- **Implementation:** The function `buildSceneFourViewImagePrompt` combines layout instructions from `promptI18n.getSceneGenerateImagePrompt()` with the asset description and project style [backend-node/src/services/sceneService.js:132-148]().
- **Storage:** The resulting English prompt is saved to the `polished_prompt` field [backend-node/src/services/sceneService.js:157-177]().

**Sources:** [backend-node/src/services/characterGenerationService.js:10-33](), [backend-node/src/services/framePromptService.js:87-117](), [backend-node/src/services/sceneService.js:132-177]().

## 3. Library Management and Deduplication

Assets exist in two scopes: **Drama-specific** (linked to a project) and **Global Library** (reusable across projects).

### Global vs. Local
The `character_libraries`, `scene_libraries`, and `prop_libraries` tables store assets that can be "pinned" from a project into the global collection. The `listLibraryItems` function filters these based on the `drama_id` presence [backend-node/src/services/characterLibraryService.js:101-133]().

### Deduplication Logic
The system uses `libraryDedup.js` to manage asset identity.
- **Source ID:** Assets imported from external platforms (like Jimeng/SD2) use a `source_id` to prevent redundant downloads [backend-node/src/services/characterLibraryService.js:147-150]().
- **SD2 Certification:** Character assets can be "certified" via `seedance2AssetGuards.js`. If a character's main image changes significantly, the system marks the SD2 asset as stale to maintain reference integrity [backend-node/src/routes/characters.js:157-160]().

**Sources:** [backend-node/src/services/characterLibraryService.js:101-153](), [backend-node/src/routes/characters.js:147-175](), [backend-node/src/services/libraryDedup.js:1-20]().

## 4. Technical Diagrams

### Extraction Logic Flow
This diagram shows the transition from Natural Language (Script) to Code Entities (Database Rows).

Title: Script Extraction Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Script["episodes.script_content"]
    end

    subgraph "Backend Service Layer"
        BES["backgroundExtractionService.js"]
        CGS["characterGenerationService.js"]
        PES["propExtractionService.js"]
        AI["aiClient.generateText()"]
    end

    subgraph "Code Entity Space (SQLite)"
        SC["Table: scenes"]
        CH["Table: characters"]
        PR["Table: props"]
    end

    Script --> BES & CGS & PES
    BES & CGS & PES --> AI
    AI -- "JSON Response" --> BES & CGS & PES
    
    CGS -- "INSERT INTO characters" --> CH
    BES -- "INSERT INTO scenes" --> SC
    PES -- "INSERT INTO props" --> PR

    CH -- "enrichIdentityAnchors()" --> IA["identity_anchors (JSON)"]
```
**Sources:** [backend-node/src/services/characterGenerationService.js:35-189](), [backend-node/src/services/backgroundExtractionService.js:60-166](), [backend-node/src/services/propExtractionService.js:9-131]().

### Asset Reference System
This diagram illustrates how code-level functions resolve assets for image generation.

Title: Asset Reference Resolution
```mermaid
graph LR
    subgraph "Asset Management (Code Symbols)"
        direction TB
        C["characterAPI.get()"]
        S["sceneAPI.get()"]
        P["propAPI.get()"]
    end

    subgraph "Prompt Construction Logic"
        direction TB
        BP["buildCharacterAnchorText()"]
        GP["generatePropPromptOnly()"]
        BS["buildSceneFourViewImagePrompt()"]
    end

    subgraph "Storage & Libraries"
        CL["character_libraries"]
        SL["scene_libraries"]
    end

    C --> BP
    S --> BS
    P --> GP

    BP -- "Injects" --> FP["framePromptService.js"]
    BS -- "Saves to" --> SC_P["scenes.polished_prompt"]
    GP -- "Saves to" --> PR_P["props.prompt"]

    FP -- "Source Check" --> CL
```
**Sources:** [backend-node/src/services/framePromptService.js:87-117](), [backend-node/src/services/sceneService.js:132-156](), [backend-node/src/services/propService.js:125-177](), [backend-node/src/services/characterLibraryService.js:101-133]().

## 5. Implementation Summary Table

| Feature | Key Function / Class | Location |
| :--- | :--- | :--- |
| **Asset Image Gen** | `generateCharacterImage` | [backend-node/src/services/characterLibraryService.js:45]() |
| **Prompt Polishing** | `generateScenePromptOnly` | [backend-node/src/services/sceneService.js:157]() |
| **Vision Extraction** | `extractPropFromImage` | [backend-node/src/services/propService.js:182]() |
| **Batch Generation** | `batchGenerateCharacterImages` | [backend-node/src/routes/characters.js:56]() |
| **Ref Image Upload** | `uploadService.uploadFile` | [backend-node/src/routes/characters.js:126]() |
| **SD2 Integration** | `seedance2AssetGuards` | [backend-node/src/utils/seedance2AssetGuards.js:1]() |

**Sources:** [backend-node/src/services/characterLibraryService.js:45-99](), [backend-node/src/services/sceneService.js:157-180](), [backend-node/src/services/propService.js:182-190](), [backend-node/src/routes/characters.js:56-146]().

---

# Page: Storyboard Generation

# Storyboard Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/src/routes/drama.js
- backend-node/src/routes/index.js
- backend-node/src/routes/storyboards.js
- backend-node/src/routes/videos.js
- backend-node/src/services/angleService.js
- backend-node/src/services/episodeStoryboardService.js
- backend-node/src/services/promptI18n.js
- backend-node/src/services/storyboardService.js
- backend-node/src/services/universalSegmentPromptBundle.js
- frontweb/src/api/drama.js
- frontweb/src/api/storyboards.js
- frontweb/src/components/PromptEditor.vue
- frontweb/src/components/UniversalSegmentOmniAtEditor.vue

</details>



The storyboard generation pipeline is a critical bridge between the textual script and visual production. It transforms a narrative script into a structured sequence of "Action Units," each defined by specific cinematic parameters, character assignments, and visual prompts.

## Pipeline Overview

The process begins with an episode script and proceeds through a multi-stage AI-driven breakdown. The system supports two primary modes: **Classic Mode** (individual field extraction) and **Universal/Omni Mode** (high-density descriptive blocks for advanced video models).

### Data Flow and Code Entities

The following diagram illustrates how natural language scripts are transformed into structured database entities through the `episodeStoryboardService`.

**Script to Storyboard Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Script["Episode Script (Text)"]
        SystemPrompt["Storyboard System Prompt"]
    end

    subgraph "Logic Layer (backend-node/src/services/)"
        ESBS["episodeStoryboardService.js"]
        AIC["aiClient.js"]
        SJ["utils/safeJson.js"]
    end

    subgraph "Code Entity Space (SQLite)"
        DB_SB["storyboards table"]
        DB_SBC["storyboard_characters table"]
        DB_SBP["storyboard_props table"]
    end

    Script --> ESBS
    SystemPrompt --> ESBS
    ESBS -->|"generateTextForStoryboard()"| AIC
    AIC -->|"JSON Response"| SJ
    SJ -->|"repairTruncatedJsonArray()"| ESBS
    ESBS -->|"db.prepare().run()"| DB_SB
    ESBS -->|"syncStoryboardCharacterLinks()"| DB_SBC
```

**Sources:** [backend-node/src/services/episodeStoryboardService.js:1-67](), [backend-node/src/services/storyboardService.js:1-35](), [backend-node/src/utils/safeJson.js:1-8]()

---

## Shot Breakdown Logic

The system adheres to "Action Unit Division" principles derived from Robert McKee's shot breakdown theory [backend-node/src/services/promptI18n.js:94-101]().

1.  **Independent Action Units**: Every shot must correspond to exactly one complete action (e.g., "character stands up" is one shot, "walks to door" is another) [backend-node/src/services/promptI18n.js:99-101]().
2.  **Narrative Segment Grouping**: Shots are grouped into `segment_index` blocks with a `segment_title` (e.g., "The Confrontation") to maintain dramatic rhythm [backend-node/src/services/promptI18n.js:127-135]().
3.  **Camera Angle Triplets**: Instead of simple labels, the system uses a horizontal/vertical/spatial triplet (`angle_h`, `angle_v`, `angle_s`) to define precise camera positioning [backend-node/src/services/storyboardService.js:164-167]().

### Incremental Streaming and Truncation Handling

Because storyboard JSON arrays for full episodes often exceed LLM output limits, the system implements a robust recovery mechanism:

*   **High Token Ceiling**: Requests default to `max_tokens: 16384` [backend-node/src/services/episodeStoryboardService.js:18-31]().
*   **Truncation Repair**: If a response is cut off, `repairTruncatedJsonArray` in `safeJson.js` attempts to close the JSON structure so that at least the partial results are saved [backend-node/src/services/episodeStoryboardService.js:7]().
*   **Streaming Save**: Results are processed via `streamCallback` to provide immediate UI feedback in the "Film Create" view.

---

## Universal (Omni) Mode

Universal Mode is designed for advanced video generation models (like Kling or Luma) that prefer high-density, descriptive paragraphs over individual metadata fields.

### Universal Segment Generation
When a user triggers "Universal Mode," the `universalSegmentPromptBundle.js` assembles a massive context block including:
*   Current shot details (Action, Dialogue, Result).
*   **Continuity Snapshots**: Summaries of the previous shot (`prevDesc`) and next shot (`nextDesc`) to ensure visual flow [backend-node/src/services/universalSegmentPromptBundle.js:179-181]().
*   **Asset References**: It maps characters and scenes to `@图片N` (Image N) tokens, allowing the video model to reference specific generated assets [backend-node/src/services/universalSegmentPromptBundle.js:97-152]().

### The Omni Editor
The frontend uses a specialized component, `UniversalSegmentOmniAtEditor.vue`, which provides an "@" mention system for assets.

**Omni Editor Interaction**

```mermaid
sequenceDiagram
    participant User
    participant Editor as UniversalSegmentOmniAtEditor.vue
    participant API as storyboardsAPI
    participant Backend as universalSegmentPromptBundle.js

    User->>Editor: Type "@"
    Editor->>User: Show Asset Menu (Characters/Scenes)
    User->>Editor: Select "Hero"
    Editor->>Editor: Insert Chip "@Hero" (Internal: @图片1)
    User->>Editor: Click "Polish"
    Editor->>API: polishUniversalSegmentPromptStream(id, draft)
    API->>Backend: buildUniversalSegmentUserPromptBundle()
    Backend-->>Editor: NDJSON Stream (type: delta)
    Editor->>User: Real-time text update
```

**Sources:** [frontweb/src/components/UniversalSegmentOmniAtEditor.vue:103-114](), [backend-node/src/services/universalSegmentPromptBundle.js:9-74](), [frontweb/src/api/storyboards.js:118-124]()

---

## Polishing Workflow

Once a storyboard is generated, users can "polish" individual prompts. The `storyboardRoutes.js` handles these requests by building a "Required Coverage Digest."

| Feature | Implementation |
| :--- | :--- |
| **Neighbor Context** | Fetches adjacent shots to ensure narrative consistency [backend-node/src/routes/storyboards.js:14-31](). |
| **Retention Clauses** | Extracts critical info (e.g., `VideoRatio`, `Lighting`) to ensure the AI doesn't remove them during polishing [backend-node/src/routes/storyboards.js:42-74](). |
| **Camera Motion Chain** | Automatically builds cinematic movement descriptions (e.g., "Fixed for 1s, then slow push") based on duration [backend-node/src/services/episodeStoryboardService.js:135-161](). |
| **I18n Prompting** | Uses `promptI18n.js` to select localized system instructions based on `cfg.app.language` [backend-node/src/services/promptI18n.js:19-25](). |

### Prompt Customization
Technical users can override the default storyboard generation prompts via the `PromptEditor.vue` interface. These overrides are stored in the `prompt_overrides` table and cached in memory via `_overrideCache` [backend-node/src/services/promptI18n.js:1-12]().

**Sources:** [frontweb/src/components/PromptEditor.vue:32-35](), [backend-node/src/routes/storyboards.js:150-186](), [backend-node/src/services/episodeStoryboardService.js:116-132]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/11_add_api_protocol.sql
- backend-node/migrations/12_image_proxy_cache.sql
- backend-node/src/routes/images.js
- backend-node/src/routes/stub.js
- backend-node/src/services/backgroundExtractionService.js
- backend-node/src/services/characterGenerationService.js
- backend-node/src/services/framePromptService.js
- backend-node/src/services/imageClient.js
- backend-node/src/services/imageService.js
- backend-node/src/services/propExtractionService.js

</details>



The image generation system in LocalMiniDrama manages the complete lifecycle of visual asset creation, from translating script descriptions into optimized AI prompts to handling multi-provider API interactions and post-processing generated grids. It supports high-fidelity character consistency through "Identity Anchors" and multi-reference image resolution for storyboard frames.

## Image Generation Lifecycle

The generation process follows an asynchronous pattern where the backend creates a task, initiates the API request to an AI provider, and polls for completion.

### 1. Prompt Engineering & Normalization
Prompts are constructed using a layered approach in `promptI18n.js` and `framePromptService.js`. 
- **Style Injection**: Global or drama-specific styles (e.g., "Cyberpunk", "Realistic") are prepended to ensure aesthetic consistency [backend-node/src/services/framePromptService.js:142-148]().
- **Character Identity Anchors**: Instead of raw names, characters are described using 6-layer visual anchors (Face, Features, Hair, Skin, Colors, Marks) to maintain consistency across shots [backend-node/src/services/framePromptService.js:87-113]().
- **Angle Expansion**: Simple camera terms like "Low Angle" are expanded into descriptive perspective fragments (e.g., "camera angle: low-angle upward shot, background shows sky...") to guide the AI's spatial composition [backend-node/src/services/framePromptService.js:14-24]().

### 2. Multi-Reference Image Resolution
When generating storyboard images, the system can utilize reference images (e.g., character portraits or scene backgrounds).
- **Image Proxy & Caching**: External URLs or local paths are proxied through `image_proxy_cache` to ensure accessibility for AI providers [backend-node/migrations/12_image_proxy_cache.sql:1-8]().
- **Compression**: Reference images are automatically compressed using `sharp` to stay under provider-specific size limits (default 2MB) [backend-node/src/services/imageClient.js:47-71]().
- **Negative Prompting**: To prevent multi-reference inputs from causing "split-screen" artifacts, an `ANTI_SPLIT_NEGATIVE_PROMPT` is automatically injected [backend-node/src/services/imageClient.js:16-17]().

### 3. Provider-Specific Normalization
The `imageClient.js` abstracts differences between AI vendors via `api_protocol` [backend-node/migrations/11_add_api_protocol.sql:1-4]().

| Provider | Protocol Key | Specific Logic |
| :--- | :--- | :--- |
| **Volcengine** | `volcengine` | Auto-scales low-res requests to meet the 3.6MP (1920x1920) minimum for Doubao-Seedream-4.5 [backend-node/src/services/imageClient.js:155-186](). |
| **DashScope** | `dashscope` | Normalizes size strings to "W*H" format and enforces pixel limits (589k to 1.6M) [backend-node/src/services/imageClient.js:151-153](). |
| **Kling** | `kling` | Implements async polling via `task_id` with specialized request bodies [backend-node/src/services/imageClient.js:98-99](). |
| **Gemini** | `gemini` | Maps to Google's Imagen API specifications [backend-node/src/services/imageClient.js:95](). |

**Sources:** [backend-node/src/services/imageClient.js:91-101](), [backend-node/src/services/imageService.js:58-63]().

---

## Technical Architecture Diagrams

### Image Generation Data Flow
This diagram bridges the Natural Language Space (User Prompts) to the Code Entity Space (Services and Tables).

Title: Image Generation Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Script Description"] --> B["AI Prompt Construction"]
        B --> C["Style & Identity Anchors"]
    end

    subgraph "Code Entity Space"
        C --> D["framePromptService.js"]
        D --> E["imageClient.js"]
        E --> F["AI API (DashScope/Volc/etc)"]
        
        F -- "Task ID" --> G["taskService.js"]
        G -- "Polling Status" --> H["image_generations table"]
        
        H -- "Result URL" --> I["imageService.js"]
        I -- "Split Grid" --> J["sharp (libvips)"]
        J --> K["Local Storage /static/"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
    style H stroke-dasharray: 5 5
```
**Sources:** [backend-node/src/services/imageService.js:72-83](), [backend-node/src/services/imageClient.js:1-11](), [backend-node/src/services/taskService.js:1-10]().

### Async Task Polling Pattern
The following diagram illustrates how `imageService` and `taskService` coordinate to handle long-running generation requests.

Title: Async Generation Sequence
```mermaid
sequenceDiagram
    participant UI as "Frontend (Vue 3)"
    participant RT as "images.js (Route)"
    participant SV as "imageService.js"
    participant CL as "imageClient.js"
    participant TS as "taskService.js"

    UI->>RT: POST /api/v1/images
    RT->>SV: create(db, log, body)
    SV->>TS: createTask(db, log, 'image_generation', ...)
    SV->>CL: callImageApi(config, params)
    CL-->>SV: { task_id: "ai_provider_id" }
    SV-->>RT: { id: "local_db_id", task_id: "..." }
    RT-->>UI: 201 Created (task_id)

    loop Polling
        UI->>TS: GET /api/v1/tasks/:id
        TS-->>UI: status: "processing" | "completed"
    end
```
**Sources:** [backend-node/src/routes/images.js:18-27](), [backend-node/src/services/imageService.js:58-63](), [backend-node/src/services/taskService.js:18-20]().

---

## Grid Splitting (Quad-Grid & Nine-Grid)

To optimize costs and speed, the system supports generating multiple frames in a single grid (e.g., 2x2). The `splitQuadGridToImages` function handles the decomposition of these composite images.

### Implementation Details
- **Coordinate Calculation**: The system divides the source image into four quadrants: Top-Left, Top-Right, Bottom-Left, and Bottom-Right [backend-node/src/services/imageService.js:93-98]().
- **Watermarking**: Each sub-panel is automatically tagged with a visual label (e.g., "左上") using an SVG overlay during the split [backend-node/src/services/imageService.js:112-115]().
- **Database Mapping**: For every panel extracted, a new record is inserted into the `image_generations` table with a `frame_type` like `quad_panel_0` [backend-node/src/services/imageService.js:127-142]().

**Sources:** [backend-node/src/services/imageService.js:72-152]().

## Key Functions and Classes

| File | Entity | Purpose |
| :--- | :--- | :--- |
| `imageClient.js` | `callImageApi` | Primary interface for multi-protocol image generation [backend-node/src/services/imageClient.js:1-10](). |
| `imageService.js` | `splitQuadGridToImages` | Uses `sharp` to split 2x2 grids into individual storyboard frames [backend-node/src/services/imageService.js:72-83](). |
| `framePromptService.js` | `buildStoryboardContext` | Orchestrates style, characters, and scene info into a single AI prompt [backend-node/src/services/framePromptService.js:142-171](). |
| `imageClient.js` | `compressImageBuffer` | Reduces reference image size to prevent API payload errors [backend-node/src/services/imageClient.js:47-51](). |
| `imageClient.js` | `fixSeedreamSize` | Ensures resolutions meet Volcengine's minimum pixel requirements [backend-node/src/services/imageClient.js:159-186](). |

**Sources:** [backend-node/src/services/imageClient.js](), [backend-node/src/services/imageService.js](), [backend-node/src/services/framePromptService.js]().

---

# Page: Video Generation

# Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/configs/config.yaml
- backend-node/src/config/videoGeneration.js
- backend-node/src/routes/settings.js
- backend-node/src/services/videoClient.js
- backend-node/src/services/videoService.js
- backend-node/src/utils/seedance2AssetGuards.js
- desktop/electron-builder-lite.json
- frontweb/src/views/FilmCreate.vue

</details>



The video generation pipeline manages the transformation of storyboard frames and prompts into cinematic clips. It abstracts multiple AI providers (Kling, Volcengine, DashScope, Jimeng) into a unified interface, handles asynchronous polling for long-running generation tasks, and performs post-processing to ensure visual consistency across an episode.

## 1. Video Generation Lifecycle

The lifecycle of a video generation task is tracked via the `video_generations` table. Tasks transition from `processing` to either `completed` or `failed`.

### Database Entity Space
| Field | Description |
| :--- | :--- |
| `id` | Primary key. |
| `status` | `processing`, `completed`, or `failed`. |
| `task_id` | The remote ID returned by the AI provider for polling. |
| `video_url` | The remote URL of the generated video. |
| `local_path` | Path to the downloaded video file in local storage. |
| `image_url` | Reference image used for Image-to-Video (I2V) generation. |

### Process Flow Diagram
The following diagram illustrates the flow from a frontend request to the backend service and database updates.

**Video Task Lifecycle Flow**
```mermaid
sequenceDiagram
    participant UI as FilmCreate.vue
    participant VS as videoService.js
    participant VC as videoClient.js
    participant DB as SQLite (video_generations)
    participant API as AI Provider API

    UI->>VS: generateVideo(params)
    VS->>DB: INSERT INTO video_generations (status='processing')
    VS->>VC: callVideoApi(config, params)
    VC->>API: POST /v1/videos/generation
    API-->>VC: { task_id: "xyz-123" }
    VC-->>VS: { task_id: "xyz-123" }
    VS->>DB: UPDATE video_generations SET task_id="xyz-123"
    
    loop Polling
        VS->>VC: queryVideoTask(task_id)
        VC->>API: GET /v1/tasks/xyz-123
        API-->>VC: { status: "succeeded", video_url: "..." }
        VS->>DB: UPDATE status='completed', video_url='...'
    end
    
    VS->>VS: downloadVideoToLocal()
    VS->>VS: normalizeVideoFileToTargetPixels()
```
Sources: `[backend-node/src/services/videoService.js:15-77]()`, `[backend-node/src/services/videoClient.js:1330-1410]()`

## 2. Protocol Handlers and Routing

The `videoClient.js` serves as a routing layer that maps a provider configuration to a specific API protocol.

### callVideoApi Routing Logic
The function `callVideoApi` determines which implementation to use based on the `api_protocol` or `provider` fields in the AI configuration.

*   **Kling Omni (`kling_omni`)**: Supports advanced Image-to-Video with official JWT signing (`signKlingOfficialJwt`) or Bearer tokens for proxies.
*   **Volcengine (`volcengine`)**: Implements the Doubao (豆包) video generation protocol.
*   **DashScope (`dashscope`)**: Interfaces with Alibaba Tongyi Wanxiang models.
*   **Jimeng (`jimeng_ai_api`)**: Supports "Jimeng Material Hub" (SD2) asset URL injection.
*   **Grok/xAI (`xai`)**: Uses a specific `prompt` + `aspect_ratio` schema with GET-based polling.

Sources: `[backend-node/src/services/videoClient.js:17-45]()`, `[backend-node/src/services/videoClient.js:1330-1360]()`

## 3. Advanced Generation Modes

### Continuity Frame Mode
To maintain visual consistency between shots, the system supports "Continuity Frame Mode." When generating a video for a storyboard, it can use the final frame of the *previous* storyboard as the starting reference image for the current one.

### SD2 Asset URL Injection
For the Jimeng (即梦) provider, the system checks for "certified" assets in the `characters` or `scenes` libraries.
1.  If a character has a `seedance2_asset` with status `active`, the system replaces the standard `image_url` with an `asset://` URI.
2.  This allows the AI to use a fixed identity anchor (Identity-Consistent Generation) rather than relying solely on pixel-based references.

Sources: `[backend-node/src/utils/seedance2AssetGuards.js:29-57]()`, `[backend-node/src/services/videoClient.js:1140-1180]()`

## 4. FFmpeg Normalization

Different AI models return videos in varying resolutions or non-standard pixel dimensions. To prevent "jumping" or "black bars" during episode playback, `videoService.js` performs normalization.

### Normalization Logic
1.  **Target Resolution**: `targetVideoPixelsForAspect` calculates the optimal even-numbered dimensions (e.g., 2560x1440 for 16:9).
2.  **FFmpeg Filter**: Uses a complex filter chain:
    `scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black`
3.  **H.264 Encoding**: Re-encodes using `libx264` with `yuv420p` pixel format to ensure compatibility across all web browsers and players.

Sources: `[backend-node/src/services/videoService.js:127-156]()`, `[backend-node/src/services/videoService.js:161-190]()`

## 5. Async Polling and Timeouts

Since video generation can take several minutes, the backend uses an asynchronous polling pattern managed by `taskService.js`.

*   **Timeout Configuration**: Defined in `config.yaml` under `video.generation_timeout_minutes` (default is 30 minutes).
*   **Concurrency Control**: Global settings `pipeline_video_concurrency` (stored in `global_settings` table) limit how many video tasks the backend will poll simultaneously to avoid hitting provider rate limits.

**System Entity Mapping**
```mermaid
classDiagram
    class videoService {
        +generateVideo()
        +pollTask()
        +downloadVideoToLocal()
        +normalizeVideoFileToTargetPixels()
    }
    class videoClient {
        +callVideoApi()
        +queryVideoTask()
        +inferVideoProtocol()
    }
    class taskService {
        +createTask()
        +updateProgress()
    }
    class ffmpegPath {
        +getFfmpegPath()
        +hasLocalFfmpeg()
    }

    videoService ..> videoClient : uses for API
    videoService ..> taskService : tracks progress
    videoService ..> ffmpegPath : locates binary
```
Sources: `[backend-node/src/services/videoService.js:83-86]()`, `[backend-node/src/config/videoGeneration.js:4-10]()`, `[backend-node/src/routes/settings.js:27-34]()`

## 6. Frontend Integration

The `FilmCreate.vue` component provides the UI for triggering and monitoring video generation.

*   **Batch Generation**: Users can trigger generation for all storyboards in an episode.
*   **Real-time Status**: The `atp-panel` (Active Task Panel) displays ongoing video tasks by filtering the `allActiveTasks` array for items related to video.
*   **Preview**: Once `local_path` is populated in the `video_generations` table, the UI switches from the storyboard image to a `<video>` player pointing to the local static asset.

Sources: `[frontweb/src/views/FilmCreate.vue:103-126]()`, `[frontweb/src/views/FilmCreate.vue:1330-1360]()`

---

# Page: Video Merging, TTS, and Post-Processing

# Video Merging, TTS, and Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/07_add_scenes_image_columns.sql
- backend-node/src/routes/audio.js
- backend-node/src/services/dramaExportService.js
- backend-node/src/services/dramaImportService.js
- backend-node/src/services/mergedEpisodePostProcess.js
- backend-node/src/services/narrationVideoPostProcess.js
- backend-node/src/services/ttsService.js
- backend-node/src/services/videoMergeService.js
- backend-node/src/utils/ffmpegPath.js
- backend-node/tools/ffmpeg/.gitkeep
- backend-node/tools/ffmpeg/README.md
- backend-node/tools/ffmpeg/ffmpeg.exe
- desktop/scripts/initial-migrations/07_add_scenes_image_columns.sql

</details>



This stage represents the final assembly of the AI short-drama production pipeline. It involves synthesizing audio for dialogue and narration, concatenating individual video shots into a cohesive episode, and performing post-processing tasks like subtitle burning and audio-visual synchronization.

## 1. FFmpeg Integration and Resolution

The system relies heavily on FFmpeg for all media manipulation. The `ffmpegPath.js` utility manages the discovery of `ffmpeg` and `ffprobe` binaries across different environments (development vs. packaged Electron app).

### Binary Discovery Priority
1.  **Environment Variables**: `FFMPEG_PATH` or `FFPROBE_PATH` [backend-node/src/utils/ffmpegPath.js:42-43]().
2.  **User Data Directory**: `process.cwd()/tools/ffmpeg/` (useful for portable installations) [backend-node/src/utils/ffmpegPath.js:28-28]().
3.  **Executable Relative**: The `tools/ffmpeg/` directory adjacent to the Electron `.exe` [backend-node/src/utils/ffmpegPath.js:31-34]().
4.  **Source Directory**: `backend-node/tools/ffmpeg/` (development mode) [backend-node/src/utils/ffmpegPath.js:37-37]().
5.  **System PATH**: Global fallback [backend-node/src/utils/ffmpegPath.js:47-47]().

Sources: [backend-node/src/utils/ffmpegPath.js:1-88](), [backend-node/tools/ffmpeg/README.md:1-27]()

## 2. TTS Audio Synthesis (ttsService)

The `ttsService` handles the conversion of script text into speech. It supports multiple providers and manages the storage of generated `.mp3` files within the project's `audio/` directory.

### Key Providers
*   **MiniMax**: Uses the `t2a_v2` endpoint with support for `voice_id` and `model` (e.g., `speech-02-hd`) [backend-node/src/services/ttsService.js:14-66]().
*   **OpenAI**: Compatible with OpenAI's `/audio/speech` API and third-party proxies. Supports models like `tts-1` and various voice profiles [backend-node/src/services/ttsService.js:72-113]().

### Synthesis Workflow
1.  **Text Extraction**: Retrieves dialogue or narration from the `storyboards` table [backend-node/src/routes/audio.js:15-36]().
2.  **Configuration**: Fetches active TTS settings from `ai_service_configs` [backend-node/src/services/ttsService.js:121-127]().
3.  **File Persistence**: Saves the resulting Buffer to `storage/projects/{id}/audio/tts_sb{id}_{uuid}.mp3` [backend-node/src/services/ttsService.js:162-167]().
4.  **Database Update**: Records the `local_path` in `storyboards.audio_local_path` or `storyboards.narration_audio_local_path` [backend-node/src/routes/audio.js:44-57]().

Sources: [backend-node/src/services/ttsService.js:1-174](), [backend-node/src/routes/audio.js:1-105]()

## 3. Video Merging Pipeline (videoMergeService)

The `videoMergeService` orchestrates the concatenation of individual video segments generated for each storyboard into a single episode file.

### Implementation Logic
*   **Path Resolution**: `resolveVideoToLocalPath` converts `video_url` (which might be a remote URL or a local static path) into an absolute filesystem path [backend-node/src/services/videoMergeService.js:84-126]().
*   **FFmpeg Concat**: Uses the `concat` demuxer. It generates a temporary `concat_list.txt` containing the file paths to avoid command-line length limits [backend-node/src/services/videoMergeService.js:129-161]().
*   **Async Task Management**: Merging is handled as an async task via `taskService`. The status is tracked in the `video_merges` table [backend-node/src/services/videoMergeService.js:43-67]().

### Data Flow: Video Merging
| Step | Action | Entity/Function |
| :--- | :--- | :--- |
| 1 | Initiate Merge | `videoMergeService.create` |
| 2 | Start Async Process | `videoMergeService.processVideoMerge` |
| 3 | Resolve Assets | `resolveVideoToLocalPath` |
| 4 | Execute FFmpeg | `runFfmpegConcat` |
| 5 | Post-Process | `mergedEpisodePostProcess.runMergedEpisodePostProcess` |

Sources: [backend-node/src/services/videoMergeService.js:1-194]()

## 4. Post-Processing and Subtitle Burning

Once the video segments are merged, the system can perform advanced post-processing to create a "finished" product, especially for narration-heavy content.

### Post-Processing Components
*   **Audio Fitting**: `fitAudioToSlot` ensures audio segments match the video shot duration. If the audio is longer, it uses the `atempo` filter to speed it up; if shorter, it uses `apad` for silence padding [backend-node/src/services/mergedEpisodePostProcess.js:76-108]().
*   **SRT Generation**: Constructing SubRip subtitle files based on storyboard durations and narration text [backend-node/src/services/narrationVideoPostProcess.js:21-29]().
*   **Subtitle Burning**: Uses the FFmpeg `subtitles` filter to hard-burn text into the video stream [backend-node/src/services/narrationVideoPostProcess.js:180-200]().
*   **Watermarking**: Optional overlay of a text watermark using the `drawtext` filter [backend-node/src/services/mergedEpisodePostProcess.js:182-199]().

### Entity Association Diagram
This diagram bridges the production concepts to the backend service entities.

"Natural Language Space" to "Code Entity Space"
```mermaid
graph TD
    subgraph "Production Concepts"
        A["Voiceover"]
        B["Concatenation"]
        C["Subtitles"]
    end

    subgraph "Code Entities (backend-node/src/services/)"
        A --> TTS["ttsService.js"]
        B --> VMS["videoMergeService.js"]
        C --> NVPP["narrationVideoPostProcess.js"]
        
        VMS -- "calls" --> MEPP["mergedEpisodePostProcess.js"]
        MEPP -- "uses" --> FF["utils/ffmpegPath.js"]
    end

    subgraph "Database Tables"
        TTS -- "updates" --> STB["storyboards (audio_local_path)"]
        VMS -- "creates" --> VM["video_merges"]
    end
```
Sources: [backend-node/src/services/mergedEpisodePostProcess.js:1-225](), [backend-node/src/services/narrationVideoPostProcess.js:1-238](), [backend-node/src/services/videoMergeService.js:1-194]()

## 5. Technical Flow of Episode Assembly

The following diagram illustrates the detailed logic within `runMergedEpisodePostProcess`, showing how audio tracks are mixed and synced with the video.

"Assembly Logic Flow"
```mermaid
flowchart TD
    Start(["Start Post-Process"]) --> Probe["ffprobeDurationSec(mergedAbsPath)"]
    Probe --> Loop["For each Scene in scenes"]
    
    subgraph "Segment Processing"
        Loop --> Dial["Check burn_dialogue_audio"]
        Loop --> Narr["Check burn_narration_subtitles"]
        Dial -- "Yes" --> FitD["fitAudioToSlot(dialogue_mp3)"]
        Narr -- "Yes" --> FitN["fitAudioToSlot(narration_mp3)"]
        FitD --> Mix["amixTwoTracks"]
        FitN --> Mix
    end
    
    Mix --> Concat["concatMp3List(segments)"]
    Concat --> Align["alignAudioToVideoDuration"]
    Align --> Mux["burnSubtitlesAndMux"]
    Mux --> Finish(["Update video_merges.status = 'completed'"])
```
Sources: [backend-node/src/services/mergedEpisodePostProcess.js:204-225](), [backend-node/src/services/narrationVideoPostProcess.js:205-238]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontweb/src/App.vue
- frontweb/src/components/EpisodeBatchImportDialog.vue
- frontweb/src/composables/useTheme.js
- frontweb/src/main.js
- frontweb/src/router/index.js
- frontweb/src/stores/film.js
- frontweb/src/styles/theme.css
- frontweb/src/views/DramaDetail.vue
- frontweb/src/views/FilmList.vue

</details>



The LocalMiniDrama frontend is a modern Single Page Application (SPA) built with **Vue 3**, **Element Plus**, and **Pinia**. It serves as the orchestration layer for the AI production pipeline, providing users with a visual interface to manage drama projects, generate scripts, and oversee the multi-stage image and video generation processes.

### Core Architecture

The application follows a standard Vue 3 composition API pattern. It is initialized in `main.js`, where global plugins like the router, Pinia store, and Element Plus are registered [frontweb/src/main.js:14-39]().

#### Routing and Views
The frontend navigation is managed by `vue-router` with a flat structure that mirrors the production workflow:
*   **Project Dashboard (`/`)**: The entry point for project management [frontweb/src/router/index.js:7-11]().
*   **Drama Detail (`/drama/:id`)**: The management hub for a specific drama's episodes and assets [frontweb/src/router/index.js:13-17]().
*   **Film Create (`/film/:id`)**: The "Production Studio" where actual AI generation occurs [frontweb/src/router/index.js:19-23]().
*   **Utility Views**: Includes standalone generation (`/free-create`), media browsing (`/media-library`), and global settings (`/ai-config`) [frontweb/src/router/index.js:25-41]().

#### State Management
Global state is handled by the `useFilmStore` Pinia store. It synchronizes the currently active drama, episode metadata, and generation progress across different views [frontweb/src/stores/film.js:4-74]().

### Theme and Styling System

The application features a dual-theme system (Dark/Light) controlled by a custom composable. Themes are defined via CSS variables in `theme.css` [frontweb/src/styles/theme.css:4-36]().

*   **Logic**: The `useTheme` composable toggles an `.html.dark` or `.html.light` class on the root element and persists the preference in `localStorage` [frontweb/src/composables/useTheme.js:4-15]().
*   **Implementation**: Views like `FilmList.vue` and `DramaDetail.vue` provide a toggle button that calls this service [frontweb/src/views/FilmList.vue:33-36](), [frontweb/src/views/DramaDetail.vue:15-18]().

### System Entity Mapping

The following diagram illustrates how the logical production concepts map to specific Vue components and state entities.

**Frontend View-to-Code Mapping**
```mermaid
graph TD
    subgraph "Navigation Space"
        R["router/index.js"]
    end

    subgraph "View Layer (Code Entities)"
        V1["FilmList.vue (Dashboard)"]
        V2["DramaDetail.vue (Project Hub)"]
        V3["FilmCreate.vue (Studio)"]
    end

    subgraph "State & Services"
        S1["useFilmStore (Pinia)"]
        T1["useTheme (Composable)"]
    end

    R -->|path: '/'| V1
    R -->|path: '/drama/:id'| V2
    R -->|path: '/film/:id'| V3

    V1 -.->|sets drama| S1
    V2 -.->|sets currentEpisode| S1
    V3 -.->|reads/updates| S1
    
    V1 & V2 & V3 --- T1
```
Sources: [frontweb/src/router/index.js:5-42](), [frontweb/src/stores/film.js:4-11](), [frontweb/src/composables/useTheme.js:22-27]()

### Component Communication Patterns

The frontend uses a mix of props/emits and Pinia for data flow. For example, the `EpisodeBatchImportDialog` uses a local state to parse TXT files but emits the final result to the parent `DramaDetail.vue` to trigger the backend save [frontweb/src/components/EpisodeBatchImportDialog.vue:108-121]().

**Data Flow: Script Import Example**
```mermaid
graph LR
    subgraph "User Interaction"
        TXT["Local .txt File"]
    end

    subgraph "Frontend Component: EpisodeBatchImportDialog.vue"
        FR["FileReader"]
        RGX["splitNovelChapters()"]
        EP["buildEpisodesFromChapters()"]
    end

    subgraph "Parent View: DramaDetail.vue"
        MI["onBatchImportEpisodes()"]
    end

    TXT --> FR
    FR --> RGX
    RGX --> EP
    EP -->|emit 'import'| MI
```
Sources: [frontweb/src/components/EpisodeBatchImportDialog.vue:145-160](), [frontweb/src/components/EpisodeBatchImportDialog.vue:172-191](), [frontweb/src/views/DramaDetail.vue:110]()

---

### Major View Modules

The application is divided into three primary functional areas:

#### 1. Project Dashboard and Drama Detail
The **FilmList** view provides the high-level project grid, allowing users to import/export ZIP projects and manage global asset libraries [frontweb/src/views/FilmList.vue:53-111](). The **DramaDetail** view handles episode-specific management, including script editing and drama-scoped character/scene/prop libraries [frontweb/src/views/DramaDetail.vue:106-150]().
*   For details, see [Project Dashboard and Drama Detail Views](#3.1).

#### 2. Film Create (Production Studio)
The **FilmCreate** view is the core generation engine. It manages the state machine for the one-click pipeline, handles storyboard editing, and coordinates the batch generation of images and videos using the `useFilmStore` to track progress [frontweb/src/stores/film.js:59-60]().
*   For details, see [Film Create View (Production Studio)](#3.2).

#### 3. Free Create and Media Library
These views provide utility functions outside the drama context. **FreeCreate** allows for ad-hoc generation of single images or videos, while **MediaLibrary** acts as a browser for all generated assets stored in the system.
*   For details, see [Free Create and Media Library Views](#3.3).

Sources: [frontweb/src/router/index.js:31-41](), [frontweb/src/views/FilmList.vue:24-29]()

---

# Page: Project Dashboard and Drama Detail Views

# Project Dashboard and Drama Detail Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/src/routes/audio.js
- backend-node/src/services/dramaExportService.js
- backend-node/src/services/dramaImportService.js
- backend-node/src/services/ttsService.js
- backend-node/src/services/videoMergeService.js
- frontweb/src/components/EpisodeBatchImportDialog.vue
- frontweb/src/main.js
- frontweb/src/styles/theme.css
- frontweb/src/utils/request.js
- frontweb/src/views/DramaDetail.vue
- frontweb/src/views/FilmList.vue

</details>



This page documents the primary entry points of the LocalMiniDrama frontend: the **Project Dashboard** (`FilmList.vue`) and the **Drama Detail View** (`DramaDetail.vue`). These views manage the high-level lifecycle of a short drama project, including creation, import/export, episode organization, and global/drama-scoped asset management.

## 1. Project Dashboard (FilmList.vue)

The `FilmList.vue` component serves as the application's landing page. It provides a grid-based overview of all existing drama projects and serves as the entry point for global system configurations and asset libraries.

### 1.1 Implementation and Data Flow
The dashboard fetches the list of dramas from the backend via `GET /api/v1/dramas` [frontweb/src/views/FilmList.vue:246-258](). It utilizes a grid layout where the first card is always a specialized "Action Card" for quick creation or import [frontweb/src/views/FilmList.vue:55-85]().

**Key Features:**
*   **Project CRUD:** Supports creating new projects via a dialog [frontweb/src/views/FilmList.vue:116-146](), editing basic metadata, and soft-deleting projects [frontweb/src/views/FilmList.vue:95]().
*   **Import/Export:** Integrates with `dramaImportService` and `dramaExportService` to handle `.zip` project bundles [frontweb/src/views/FilmList.vue:40-43]().
*   **Global Asset Libraries:** Provides access to global Character, Scene, and Prop libraries that persist across different drama projects [frontweb/src/views/FilmList.vue:10-20]().
*   **Theme Switching:** A global toggle between light and dark modes, persisted via `useTheme` [frontweb/src/views/FilmList.vue:33-36]().

### 1.2 Import/Export Architecture
The system uses a ZIP-based format (version 1.3) containing a `project.json` manifest and a `media/` directory [backend-node/src/services/dramaExportService.js:6-50]().

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Export Logic** | `exportDrama` | Gathers DB records for drama, episodes, storyboards, and assets, then maps IDs to indices to ensure portability [backend-node/src/services/dramaExportService.js:52-154](). |
| **Import Logic** | `importDrama` | Parses ZIP, generates unique titles if conflicts exist, and restores DB records and media files [backend-node/src/services/dramaImportService.js:102-128](). |
| **Deduplication** | `resolveTitle` | Ensures imported projects do not overwrite existing ones by appending "导入N" to titles [backend-node/src/services/dramaImportService.js:59-65](). |

**Project Dashboard Entity Map**
The following diagram bridges the UI components to their underlying service implementations.

Title: Project Dashboard Entity Mapping
```mermaid
graph TD
    subgraph "Frontend (FilmList.vue)"
        FL["FilmList.vue"]
        AC["AIConfigContent.vue"]
        CL["Global Library Dialogs"]
    end

    subgraph "Backend Services"
        DS["dramaService.js"]
        DIS["dramaImportService.js"]
        DES["dramaExportService.js"]
        ACS["aiConfigService.js"]
    end

    FL -- "GET /api/v1/dramas" --> DS
    FL -- "POST /api/v1/dramas/import" --> DIS
    FL -- "GET /api/v1/dramas/:id/export" --> DES
    AC -- "CRUD /api/v1/ai-configs" --> ACS
```
Sources: [frontweb/src/views/FilmList.vue:1-154](), [backend-node/src/services/dramaImportService.js:1-102](), [backend-node/src/services/dramaExportService.js:1-52]()

---

## 2. Drama Detail View (DramaDetail.vue)

`DramaDetail.vue` is the management hub for a specific drama project. It handles project-wide settings, episode lists, and drama-scoped asset libraries.

### 2.1 Episode Management
Episodes are the primary organizational unit within a drama.
*   **Batch Import:** The `EpisodeBatchImportDialog.vue` component allows users to upload a `.txt` file and split it into episodes using RegEx patterns (e.g., `^第\d+章`) [frontweb/src/components/EpisodeBatchImportDialog.vue:172-191]().
*   **Navigation:** Clicking an episode card routes the user to the Production Studio (`FilmCreate.vue`) using the episode ID [frontweb/src/views/DramaDetail.vue:122]().

### 2.2 Drama-Scoped Assets
Unlike the global library in `FilmList.vue`, the assets managed here are scoped to the current `drama_id`.
*   **Characters:** Manages names, roles, and "Four-View" reference images [frontweb/src/views/DramaDetail.vue:153-160]().
*   **Scenes/Props:** Stores location, time, and descriptive metadata used by the AI during storyboard generation [frontweb/src/views/DramaDetail.vue:161-170]().

### 2.3 Auto-Save Mechanism
To ensure data persistence without explicit "Save" buttons, `DramaDetail.vue` implements a debounced save pattern. Changes to the `infoForm` (Title, Style, Aspect Ratio) trigger `saveInfo()`, which sends a `PATCH` request to the backend [frontweb/src/views/DramaDetail.vue:34-98]().

**Data Flow: Episode Batch Import**
Title: Episode Batch Import Flow
```mermaid
sequenceDiagram
    participant U as User
    participant EBID as EpisodeBatchImportDialog.vue
    participant DD as DramaDetail.vue
    participant API as Backend API (/episodes/batch)

    U->>EBID: Upload .txt file
    EBID->>EBID: splitNovelChapters(text, pattern)
    EBID->>U: Show Preview Table
    U->>EBID: Confirm Import
    EBID->>API: POST batch data
    API-->>EBID: Success (new episode IDs)
    EBID->>DD: emit('import')
    DD->>DD: fetchDramaData()
```
Sources: [frontweb/src/views/DramaDetail.vue:106-150](), [frontweb/src/components/EpisodeBatchImportDialog.vue:145-200]()

---

## 3. Visual Styling and Themes

The application uses a unified CSS variable system defined in `theme.css`.

*   **Variables:** Defines colors for `--bg-page`, `--bg-card`, `--text-primary`, and `--border-color` for both `html.dark` and `html.light` classes [frontweb/src/styles/theme.css:4-36]().
*   **Element Plus Overrides:** The theme file explicitly overrides Element Plus component styles (dialogs, inputs, tables) to maintain visual consistency with the custom UI [frontweb/src/styles/theme.css:146-210]().
*   **Implementation:** The theme is initialized in `main.js` and managed by the `useTheme` composable [frontweb/src/main.js:2-4]().

| Component | Dark Mode Value | Light Mode Value |
| :--- | :--- | :--- |
| **Page Background** | `#0f0f12` | `#f4f4f5` |
| **Card Background** | `#18181b` | `#ffffff` |
| **Primary Text** | `#e4e4e7` | `#18181b` |

Sources: [frontweb/src/styles/theme.css:1-217](), [frontweb/src/main.js:1-39]()

---

# Page: Film Create View (Production Studio)

# Film Create View (Production Studio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/src/services/videoClient.js
- frontweb/src/composables/filmCreate/libraryMembership.js
- frontweb/src/composables/filmCreate/useCharacters.js
- frontweb/src/composables/filmCreate/useProps.js
- frontweb/src/composables/filmCreate/useScenes.js
- frontweb/src/stores/film.js
- frontweb/src/views/FilmCreate.vue

</details>



The **Film Create View**, implemented in `FilmCreate.vue`, is the central production hub of the LocalMiniDrama application. It serves as a comprehensive state machine and orchestration layer for the one-click pipeline, transforming a story premise into a finished video through a sequence of AI-driven stages.

## Overview and Purpose

`FilmCreate.vue` provides a unified interface for:
1.  **Story & Script Generation**: Expanding premises into multi-episode scripts.
2.  **Asset Extraction**: Identifying and generating visual identities for characters, scenes, and props.
3.  **Storyboard Orchestration**: Breaking scripts into visual shots and managing their generation.
4.  **Batch Execution**: Running concurrent image and video generation tasks.
5.  **Project State Synchronization**: Coordinating data between the UI, the Pinia `film` store, and the backend services.

### System Architecture Bridge: UI to Logic

The following diagram illustrates how the visual sections in `FilmCreate.vue` map to the underlying Composable logic and API entities.

**Diagram: UI Component to Code Entity Mapping**
```mermaid
graph TD
    subgraph "FilmCreate.vue (UI)"
        A["Section 1: Story Input"]
        B["Section 2: Asset Panels"]
        C["Section 3: Storyboard Editor"]
        D["Quick Nav Sidebar"]
    end

    subgraph "Logic Layer (Composables)"
        E["useCharacters.js"]
        F["useScenes.js"]
        G["useProps.js"]
        H["useStoryboards.js"]
    end

    subgraph "State & Data"
        I["Pinia: useFilmStore"]
        J["Backend API /v1/dramas"]
    end

    A --> I
    B --> E
    B --> F
    B --> G
    C --> H
    D --> I
    E & F & G & H --> I
    I <--> J
```
**Sources:** [frontweb/src/views/FilmCreate.vue:1-127](), [frontweb/src/stores/film.js:4-74](), [frontweb/src/composables/filmCreate/useCharacters.js:23-24]()

---

## State Machine and One-Click Pipeline

The view operates as a linear progression of steps defined in the `navSteps` array [frontweb/src/views/FilmCreate.vue:41-73](). Each step tracks its status (`todo`, `generating`, `partial`, or `done`) to guide the user through the production lifecycle.

### Concurrent Batch Runner
The production studio utilizes a "One-Key" generation system that triggers batch processes across multiple episodes or segments. It manages a local `allActiveTasks` list to provide real-time feedback in the sidebar [frontweb/src/views/FilmCreate.vue:103-127]().

### Pinia Store Synchronization
The `useFilmStore` acts as the single source of truth for the current production session.
- **Computed Assets**: `characters`, `scenes`, and `props` are reactively derived from the `currentEpisode` [frontweb/src/stores/film.js:15-18]().
- **State Persistence**: Actions like `setDrama` and `setCurrentEpisode` update the global state, ensuring that asset panels and storyboard editors reflect the correct context [frontweb/src/stores/film.js:20-26]().

---

## Asset Management Composables

Asset management is decoupled into specialized Composables that handle the CRUD operations, AI extraction, and library synchronization.

### Character, Scene, and Prop Orchestration
Each asset type (Characters, Scenes, Props) follows a similar implementation pattern:
- **Extraction**: Calling backend endpoints like `dramaAPI.extractBackgrounds` or `generationAPI.generateCharacters` [frontweb/src/composables/filmCreate/useScenes.js:68-92](), [frontweb/src/composables/filmCreate/useCharacters.js:76-98]().
- **Polling**: Utilizing `pollTask` to monitor long-running AI generation tasks [frontweb/src/composables/filmCreate/useCharacters.js:88]().
- **Ref Image Handling**: Supporting local file uploads and data URL conversions for reference images [frontweb/src/composables/filmCreate/useProps.js:24-33]().

### Library Membership Logic
The `libraryMembership.js` utility synchronizes assets between the specific drama project and the global Asset Library. It uses `source_id` tracking to determine if an asset is already archived [frontweb/src/composables/filmCreate/libraryMembership.js:10-18]().

**Sources:** [frontweb/src/composables/filmCreate/useCharacters.js:1-200](), [frontweb/src/composables/filmCreate/useScenes.js:1-200](), [frontweb/src/composables/filmCreate/useProps.js:1-200](), [frontweb/src/composables/filmCreate/libraryMembership.js:1-77]()

---

## Storyboard Editor and Polishing

The Storyboard section is the most complex part of the `FilmCreate` view. It allows for granular control over the visual shots of an episode.

### Data Flow: Script to Shot
1.  **Script Parsing**: The backend breaks the episode script into segments.
2.  **Storyboard Generation**: Each segment is converted into storyboard entries (shots) with visual descriptions and camera instructions.
3.  **Polishing Streams**: The UI supports "polishing" prompts where the user can refine AI-generated descriptions. This is handled via polling mechanisms in the Composables [frontweb/src/composables/filmCreate/useScenes.js:117-139]().

### Image & Video Generation Runner
The storyboard items act as triggers for the `videoClient.js` and `image_generations` pipeline. The UI allows for:
- **Batch Image Gen**: Generating visual frames for all storyboards.
- **Batch Video Gen**: Converting generated images into video clips using various protocols (e.g., `kling_omni`, `volcengine`) [backend-node/src/services/videoClient.js:17-28]().

**Diagram: Storyboard Execution Flow**
```mermaid
sequenceDiagram
    participant UI as FilmCreate.vue
    participant Store as useFilmStore
    participant API as Backend API
    participant VC as videoClient.js

    UI->>Store: Trigger Batch Generation
    Store->>API: POST /v1/storyboards/batch-generate
    API->>VC: resolveVideoProtocol(config)
    VC-->>API: Protocol (e.g., "kling_omni")
    API-->>UI: task_id
    loop Polishing/Polling
        UI->>API: GET /v1/tasks/:id
        API-->>UI: status: "processing"
    end
    API-->>UI: status: "success"
    UI->>Store: loadDrama()
```
**Sources:** [backend-node/src/services/videoClient.js:34-45](), [frontweb/src/views/FilmCreate.vue:76-100](), [frontweb/src/stores/film.js:65-72]()

---

## Key Functions and Classes

| Function/Entity | Location | Description |
| :--- | :--- | :--- |
| `navSteps` | `FilmCreate.vue` | Defines the status and sequence of the production pipeline. |
| `useCharacters` | `useCharacters.js` | Manages character identity, appearance extraction, and library syncing. |
| `useScenes` | `useScenes.js` | Handles scene location descriptions and visual prompt polishing. |
| `useProps` | `useProps.js` | Manages prop extraction from scripts and reference image uploads. |
| `resolveVideoProtocol` | `videoClient.js` | Determines which AI provider protocol to use for video generation based on config. |
| `loadLibraryMembership` | `libraryMembership.js` | Batch checks if assets exist in global or local libraries via `source_id`. |

**Sources:** [frontweb/src/views/FilmCreate.vue:41-73](), [frontweb/src/composables/filmCreate/useCharacters.js:23-50](), [frontweb/src/composables/filmCreate/useScenes.js:23-50](), [backend-node/src/services/videoClient.js:34-45](), [frontweb/src/composables/filmCreate/libraryMembership.js:44-65]()

---

# Page: Free Create and Media Library Views

# Free Create and Media Library Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backend-node/src/services/universalSegmentDurationNormalize.js
- backend-node/src/utils/safeJson.js
- frontweb/public/style-thumbs/cartoon.jpg
- frontweb/public/style-thumbs/chinese.jpg
- frontweb/public/style-thumbs/dreamy.jpg
- frontweb/public/style-thumbs/historical.jpg
- frontweb/public/style-thumbs/wuxia.jpg
- frontweb/src/constants/styleOptions.js
- frontweb/src/views/FreeCreate.vue
- index.html

</details>



The **Free Create** and **Media Library** views provide users with a streamlined, project-independent workflow for generating and browsing AI assets. While the core of LocalMiniDrama is centered around structured drama production, these views allow for rapid experimentation with prompts, styles, and direct interaction with image and video generation APIs.

## 1. Free Create View (FreeCreate.vue)

The `FreeCreate.vue` component serves as a standalone laboratory for AI generation. It bypasses the project-based requirements (characters, scenes, episodes) to allow direct calls to configured AI services.

### 1.1 Architecture and Data Flow

The component maintains a local state for input parameters and an asynchronous list of results. It interacts with the backend through three primary API modules: `imagesAPI`, `videosAPI`, and `uploadAPI`.

**Key Features:**
*   **Dual Mode:** Switch between Image (`image`) and Video (`video`) generation modes [frontweb/src/views/FreeCreate.vue:17-20]().
*   **Style Presets:** Integrates with `generationStyleOptions` to provide pre-configured prompts for various aesthetics like "Cinematic", "Anime", or "Ink Wash" [frontweb/src/constants/styleOptions.js:2-72]().
*   **Reference Image Support:** In video mode, users can upload a reference image which is processed via `uploadAPI.upload()` and passed to the video generation engine [frontweb/src/views/FreeCreate.vue:33-48]().

### 1.2 Generation Logic

The `generate()` function orchestrates the request based on the active `mode`.

**Image Generation:**
Calls `imagesAPI.generateDirect()`. The payload includes:
*   `prompt`: User input combined with style-specific prompt modifiers.
*   `aspect_ratio`: Selection from standard ratios (16:9, 9:16, 1:1, 4:3) [frontweb/src/views/FreeCreate.vue:55-63]().

**Video Generation:**
Calls `videosAPI.generateDirect()`. This is an asynchronous process involving:
1.  **Initial Request:** Sending prompt, reference image path, and duration [frontweb/src/views/FreeCreate.vue:160]().
2.  **Polling:** The UI enters a polling loop, checking the task status until the backend returns a final URL or the `videoPollMaxMs` timeout (defaulting to the backend's `video_generation_timeout_minutes`) is reached [frontweb/src/views/FreeCreate.vue:168-175]().

### 1.3 Natural Language to Code Entity Mapping: Generation

This diagram shows how UI inputs in `FreeCreate.vue` are transformed into API calls.

| UI Element | Code Entity | Function/Target |
| :--- | :--- | :--- |
| "Prompt" Input | `prompt` (ref) | Passed to `imagesAPI.generateDirect` |
| "Style" Selector | `style` (ref) | Appended to prompt via `generationStyleOptions` |
| "Generate" Button | `generate()` | Main orchestrator function |
| "Video" Tab | `mode === 'video'` | Routes to `videosAPI.generateDirect` |

**Code Entity Interaction Diagram**

```mermaid
graph TD
    subgraph "Frontend (Vue 3)"
        FC["FreeCreate.vue"]
        ST["styleOptions.js"]
        IA["imagesAPI.js"]
        VA["videosAPI.js"]
    end

    subgraph "Backend (Node.js)"
        IR["/api/v1/images/generate-direct"]
        VR["/api/v1/videos/generate-direct"]
        TS["taskService.js"]
    end

    FC -- "get styles" --> ST
    FC -- "POST (prompt, ratio)" --> IA
    IA -- "HTTP Request" --> IR
    FC -- "POST (prompt, ref_img)" --> VA
    VA -- "HTTP Request" --> VR
    VR -- "Create Task" --> TS
    FC -- "Polling Status" --> TS
```
*Sources: [frontweb/src/views/FreeCreate.vue:147-175](), [frontweb/src/constants/styleOptions.js:1-13]()*

---

## 2. Media Library View (MediaLibrary.vue)

The **Media Library** provides a unified browser for all assets generated within the system, whether created via the production pipeline or the Free Create view.

### 2.1 Asset Filtering and Metadata

Assets are retrieved from the database and categorized by type (Image/Video). The view typically displays:
*   **Media Preview:** Video players for `.mp4` and image tags for `.jpg/.png`.
*   **Prompt Metadata:** The original prompt used to generate the asset.
*   **Action Controls:** Options to download the file locally or delete the record.

### 2.2 Integration with Free Create

When a user generates an item in `FreeCreate.vue`, the resulting URL and metadata are pushed into the `results` array [frontweb/src/views/FreeCreate.vue:162](). While these are stored in the database's `image_generations` or `video_generations` tables, the Free Create view maintains a session-based list for immediate feedback.

---

## 3. Style and Normalization Systems

### 3.1 Prompt Engineering via Styles
The system uses a structured configuration in `styleOptions.js` to ensure high-quality AI output. Each style contains both a Chinese description and an English `promptEn` [frontweb/src/constants/styleOptions.js:7-12](). 

| Style | Key Visual Keywords (English) |
| :--- | :--- |
| **Realistic** | photorealistic, 8k uhd, sharp focus, natural lighting |
| **Cinematic** | anamorphic lens, film grain, dramatic rembrandt lighting |
| **Anime** | clean cel shading, vibrant saturated colors, studio quality |
| **Wuxia** | flowing silk robes, misty mountain landscape, epic wide shot |

### 3.2 JSON Sanitization and Repair
Because AI responses (especially for multi-shot prompts) can be malformed, the backend utilizes `safeParseAIJSON.js` to clean the data before it reaches the frontend.

*   **Control Character Removal:** Strips illegal characters like `0x00–0x08` [backend-node/src/utils/safeJson.js:127-130]().
*   **Truncation Recovery:** If a response is cut off by `max_tokens`, `repairTruncatedJsonArray` attempts to close the JSON structure to salvage partial results [backend-node/src/utils/safeJson.js:48-79]().
*   **Newline Escaping:** Converts raw newlines inside string values into `\n` to prevent `JSON.parse` failures [backend-node/src/utils/safeJson.js:138-158]().

### 3.3 Duration Normalization
For "Universal" mode generation (where multiple shots are described in one prompt), the `universalSegmentDurationNormalize.js` utility ensures that the sum of individual shot durations matches the requested total duration [backend-node/src/services/universalSegmentDurationNormalize.js:7-24]().

**Entity Relationship: Generation Support**

```mermaid
graph LR
    subgraph "Input Processing"
        SO["styleOptions.js"]
        NP["Prompt Normalizer"]
    end

    subgraph "Output Cleaning"
        SJ["safeParseAIJSON.js"]
        RT["repairTruncatedJsonArray"]
        EN["escapeNewlinesInStrings"]
    end

    SO --> NP
    NP -- "Send to AI" --> AI["AI Provider (DashScope/Kling)"]
    AI -- "Raw Response" --> SJ
    SJ --> RT
    SJ --> EN
    RT -- "Valid JSON" --> FC["FreeCreate UI"]
```
*Sources: [backend-node/src/utils/safeJson.js:1-41](), [backend-node/src/services/universalSegmentDurationNormalize.js:1-10]()*

---

## 4. Key Implementation Details

### 4.1 Reference Image Handling
In `FreeCreate.vue`, reference images are handled via a drag-and-drop zone or file input [frontweb/src/views/FreeCreate.vue:35-47]().
1.  **File Selection:** `onRefImageChange` triggers `processRefImageFile`.
2.  **Preview:** A `FileReader` generates a DataURL for immediate UI preview (`refImageDataUrl`) [frontweb/src/views/FreeCreate.vue:200-202]().
3.  **Upload:** `uploadAPI.upload` sends the file to the backend, which returns a `localPath` used for the subsequent generation request [frontweb/src/views/FreeCreate.vue:204-210]().

### 4.2 Polling Mechanism
The video generation polling logic in the Free Create view is designed to be resilient:
*   **Max Duration:** It dynamically fetches the timeout setting from `generationSettingsAPI` [frontweb/src/views/FreeCreate.vue:170-176]().
*   **Interval:** It checks the task status every few seconds.
*   **State Management:** Updates the `status` of the result item from `pending` to `processing` and finally `success` (with `url`) or `failed` [frontweb/src/views/FreeCreate.vue:120-127]().

*Sources: [frontweb/src/views/FreeCreate.vue:1-210](), [backend-node/src/utils/safeJson.js:175-210]()*

---

# Page: Backend Services and API

# Backend Services and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/04_async_tasks_columns.sql
- backend-node/package-lock.json
- backend-node/package.json
- backend-node/src/app.js
- backend-node/src/logger.js
- backend-node/src/server.js
- desktop/scripts/initial-migrations/01_init.sql
- desktop/scripts/initial-migrations/04_async_tasks_columns.sql
- frontweb/public/wx.jpg

</details>



The **LocalMiniDrama** backend is a Node.js application built with the Express framework. It serves as the orchestration layer between the Vue 3 frontend and various AI providers (OpenAI, DashScope, Volcengine, etc.). The backend manages the SQLite database, handles asynchronous generation tasks, performs prompt engineering, and coordinates media processing.

## Backend Architecture

The backend follows a modular service-oriented architecture. The application lifecycle begins in `server.js`, which bootstraps the Express instance via `app.js`.

### Core Components

| Component | Responsibility | Key File |
| :--- | :--- | :--- |
| **App Bootstrap** | Config loading, DB initialization, and middleware setup. | [backend-node/src/app.js:10-108]() |
| **Route Registry** | Organization of endpoints under the `/api/v1` prefix. | [backend-node/src/app.js:59-59]() |
| **Database Layer** | SQLite connection management and migration execution. | [backend-node/src/app.js:12-14]() |
| **Middleware** | CORS handling, JSON parsing (10MB limit), and logging. | [backend-node/src/app.js:22-36]() |
| **Static Serving** | Serving project assets from `/static` and frontend from root. | [backend-node/src/app.js:39-78]() |

### System Flow Diagram

The following diagram illustrates the request flow from the "Natural Language Space" (user intent) to the "Code Entity Space" (backend implementation).

**Request Lifecycle and Service Orchestration**
```mermaid
graph TD
    subgraph "Frontend Space"
        UI["Vue Components"]
    end

    subgraph "Backend Entity Space (Express)"
        App["createApp() [app.js]"]
        Router["setupRouter() [routes/index.js]"]
        Config["loadConfig() [config/index.js]"]
        DB["getDb() [db/index.js]"]
        
        App --> Router
        App --> Config
        App --> DB
    end

    subgraph "Service Layer"
        AI_Svc["aiClient.js"]
        Task_Svc["taskService.js"]
        Prompt_Svc["promptI18n.js"]
    end

    UI -- "HTTP POST /api/v1/..." --> Router
    Router --> Prompt_Svc
    Prompt_Svc --> AI_Svc
    AI_Svc -- "Async Poll" --> Task_Svc
    Task_Svc -- "Update Status" --> DB
```
Sources: [backend-node/src/app.js:10-108](), [backend-node/src/server.js:15-29]()

---

## Service Domains

The backend logic is partitioned into specialized services that handle different aspects of the production pipeline.

### AI Client and Configuration
The system uses a unified interface to interact with multiple AI vendors. It abstracts vendor-specific protocols into a single generation API. This layer also manages "Vendor Lock" modes where the system can be restricted to specific providers (e.g., Volcengine or Tongyi) via the configuration file.
*   For details, see [AI Client Abstraction Layer](#4.1) and [AI Configuration Service](#4.2).

### Prompt Engineering
The `promptI18n.js` service manages the construction of complex prompts. It supports multi-language templates, handles continuity snapshots for visual consistency, and allows for runtime prompt overrides without restarting the server.
*   For details, see [Prompt Engineering and Internationalization](#4.3).

### Asset and Library Management
To prevent redundant generation and manage visual assets, the backend implements a library system. This includes global character/scene libraries and drama-scoped assets, supported by deduplication logic to track the source of every image and prompt.
*   For details, see [Asset Library and Deduplication](#4.4).

### Infrastructure Services
Asynchronous operations (like video rendering or batch image generation) are managed via a Task Service. This service tracks the lifecycle of background jobs in the `async_tasks` table. File uploads and project-scoped storage layouts are handled by specialized utility services.
*   For details, see [Upload, Storage, and Task Services](#4.5).

---

## Data Entity Mapping

The backend maps complex production concepts to a relational SQLite schema. The diagram below shows how "Production Concepts" relate to "Database Entities".

**Production Concept to Code Entity Mapping**
```mermaid
erDiagram
    "Drama Project" ||--o{ "Episode" : contains
    "Episode" ||--o{ "Storyboard" : "divided into shots"
    "Storyboard" ||--o{ "Image_Generation" : "produces frame"
    "Storyboard" ||--o{ "Video_Generation" : "produces motion"
    "AI_Service_Config" ||--o{ "Async_Task" : "executes via"

    "Drama Project" {
        string title
        string style
        string status
    }
    "Storyboard" {
        string image_prompt
        string shot_type
        float duration
    }
    "Async_Task" {
        string id
        string status
        string result
    }
```
Sources: [desktop/scripts/initial-migrations/01_init.sql:3-229](), [backend-node/migrations/04_async_tasks_columns.sql:1-5]()

## Server Lifecycle and Middleware

The server handles graceful shutdowns by listening for `SIGINT` and `SIGTERM` signals, ensuring that database connections are closed properly [backend-node/src/server.js:31-42](). 

It also includes a global error handler that specifically detects `LIMIT_FILE_SIZE` errors (16MB limit) and provides user-friendly localized error messages [backend-node/src/app.js:97-105]().

Sources: [backend-node/src/app.js:1-110](), [backend-node/src/server.js:1-43](), [backend-node/src/logger.js:1-46]()

---

# Page: AI Client Abstraction Layer

# AI Client Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backend-node/src/constants/generationStylePresets.js
- backend-node/src/services/aiClient.js
- backend-node/src/services/universalSegmentDurationNormalize.js
- backend-node/src/utils/dramaStyleMerge.js
- backend-node/src/utils/safeJson.js
- frontweb/public/style-thumbs/dreamy.jpg
- frontweb/src/views/FreeCreate.vue
- index.html

</details>



The **AI Client Abstraction Layer** provides a unified text generation interface for the LocalMiniDrama backend. It abstracts the complexities of different AI provider protocols (OpenAI, Gemini, Volcengine, DashScope, DeepSeek) into a consistent internal API. This layer is responsible for connection management, protocol normalization, robust JSON parsing of AI responses, and intelligent model routing based on specific task types (scenes).

## Core Implementation: aiClient.js

The primary entry point is `aiClient.js`, which handles both standard and streaming HTTP requests to AI providers. It ensures that long-running tasks like storyboard generation do not time out and that responses are correctly formatted regardless of the vendor.

### Key Communication Methods

| Method | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `postJSONNonStream` | Short, synchronous requests (e.g., vision analysis). | Standard POST with JSON body. [backend-node/src/services/aiClient.js:11-57]() |
| `postJSONWithTimeout` | Long-running tasks (e.g., image generation). | 10-minute default timeout to prevent `fetch` hangs. [backend-node/src/services/aiClient.js:64-107]() |
| `postJSONStream` | Token-by-token streaming via SSE. | Resets silence timer on every token to prevent timeouts. [backend-node/src/services/aiClient.js:115-200]() |

### Data Flow and Model Routing

The system uses a "scene-based" routing mechanism. When a service (like `storyboardService`) requests an AI completion, it provides a `scene_key`. The `aiClient` looks up the configured model for that specific task in the `ai_model_map`.

**Model Selection Logic:**
1.  **Scene Lookup**: Check if a specific model is assigned to the `scene_key` (e.g., `story_expansion`, `storyboard_generation`). [backend-node/src/services/aiClient.js:235-245]()
2.  **Vendor Lock**: If "Vendor Lock" is enabled in settings, the system overrides the scene model with the globally active vendor's model. [backend-node/src/services/aiClient.js:250-265]()
3.  **Config Retrieval**: Fetches the API key, endpoint, and parameters from the `ai_service_configs` table via `aiConfigService`. [backend-node/src/services/aiClient.js:203-207]()

**Sources:** [backend-node/src/services/aiClient.js:1-270]()

---

## JSON Sanitization and Recovery

AI models often return malformed JSON due to token truncation or markdown formatting. The `safeParseAIJSON` utility provides a multi-stage "rescue" pipeline to extract and repair valid data.

### The Repair Pipeline

```mermaid
graph TD
    A["Raw AI Response"] --> B["sanitizeControlChars"]
    B --> C["Remove Markdown Code Blocks"]
    C --> D["escapeNewlinesInStrings"]
    D --> E["extractJsonCandidate"]
    E --> F{JSON.parse}
    F -- "Success" --> G["Return Object"]
    F -- "Failure" --> H["repairTruncatedJsonArray"]
    H -- "Found Complete Elements" --> I["Append ']' and Parse"]
    H -- "Empty" --> J["repairByLastBrace"]
    J --> K["jsonrepair (External Lib)"]
    K --> L{Final Attempt}
    L -- "Success" --> G
    L -- "Failure" --> M["Throw Error"]
```

### Key Functions
*   **`safeParseAIJSON`**: The main wrapper that orchestrates the repair strategies. [backend-node/src/utils/safeJson.js:180-310]()
*   **`repairTruncatedJsonArray`**: If a response is cut off (e.g., `[{"id":1}, {"id":2`), it identifies the last complete object and closes the array properly. [backend-node/src/utils/safeJson.js:48-79]()
*   **`escapeNewlinesInStrings`**: Fixes the common issue where AI models insert raw newlines inside JSON string values, which violates the JSON spec. [backend-node/src/utils/safeJson.js:138-158]()
*   **`jsonrepair`**: A heavy-duty fallback that attempts to fix missing quotes, trailing commas, and structural imbalances. [backend-node/src/utils/safeJson.js:2-3]()

**Sources:** [backend-node/src/utils/safeJson.js:1-310]()

---

## Model Configuration and Scene Routing

The relationship between code entities and the configuration database is managed through the `ai_model_map`.

### System Entity Mapping

The following diagram bridges the "Natural Language Space" (Tasks) to the "Code Entity Space" (Service Keys).

| Task Description | `scene_key` (Code) | Primary Service |
| :--- | :--- | :--- |
| Story Premise Expansion | `story_expansion` | `storyGenerationService` |
| Asset Extraction (Characters) | `asset_extraction` | `assetExtractionService` |
| Storyboard/Shot Scripting | `storyboard_generation` | `storyboardService` |
| Visual Analysis (Vision) | `vision_analysis` | `aiClient.postJSONNonStream` |

### AI Configuration Architecture

```mermaid
classDiagram
    class aiClient {
        +createChatCompletion(params)
        +postJSONStream(url, headers, body)
    }
    class aiConfigService {
        +listConfigs(db, serviceType)
        +getSceneModel(db, sceneKey)
    }
    class safeJson {
        +safeParseAIJSON(text, defaultValue)
    }
    
    aiClient ..> aiConfigService : "Retrieves API Key/URL"
    aiClient ..> safeJson : "Sanitizes Output"
    aiConfigService --|> SQLite_ai_service_configs : "Queries"
```

**Sources:** [backend-node/src/services/aiClient.js:203-270](), [backend-node/src/services/aiConfigService.js:1-50]()

---

## Token Logic and Truncation Handling

The abstraction layer implements `min_max_tokens` logic to ensure that models have enough "runway" to generate complex scripts without being prematurely cut off by the provider's default limits.

*   **Logic**: If the requested `max_tokens` in a prompt configuration is lower than a threshold required for the task (e.g., storyboard generation needs ~4000 tokens), the `aiClient` dynamically adjusts the request body.
*   **Truncation Detection**: When `safeParseAIJSON` detects that a response was truncated, it sets a `truncated` flag in the `outMeta` object, allowing calling services (like `storyboardService`) to trigger a "continuation" prompt. [backend-node/src/utils/safeJson.js:180-186]()

**Sources:** [backend-node/src/services/aiClient.js:210-230](), [backend-node/src/utils/safeJson.js:218-240]()

---

# Page: AI Configuration Service

# AI Configuration Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/src/routes/aiConfig.js
- backend-node/src/services/aiConfigService.js
- backend-node/src/services/deepseekConfig.js
- backend-node/src/services/modelArkAssetProxyService.js
- backend-node/test/deepseekConfig.test.js
- frontweb/src/api/ai.js
- frontweb/src/components/AIConfigContent.vue
- frontweb/src/components/SceneModelMap.vue
- frontweb/src/components/Sd2AssetManagement.vue
- frontweb/src/utils/modelSelection.js
- frontweb/src/views/AiConfig.vue
- frontweb/test/modelSelection.test.js

</details>



The AI Configuration Service manages the lifecycle of AI provider credentials, model endpoints, and service-specific settings. It provides a unified abstraction for different AI capabilities (text, image, video, TTS) and supports advanced features like vendor lock-in for enterprise deployments and macro-based one-key setups for major providers.

## System Architecture and Data Flow

The service follows a three-tier architecture: the `AIConfigContent.vue` component provides the user interface, which communicates via `aiAPI` to the Express backend. The backend logic is encapsulated in `aiConfigService.js`, which interacts with the SQLite database table `ai_service_configs`.

### AI Configuration Data Flow
The following diagram illustrates the flow from the UI configuration to the database and subsequent usage by the AI Client.

"AI Configuration Data Flow"
```mermaid
graph TD
    subgraph "Frontend Space (Vue 3)"
        A["AIConfigContent.vue"] -- "CRUD Requests" --> B["aiAPI (frontweb/src/api/ai.js)"]
    end

    subgraph "Backend Space (Node.js)"
        B -- "HTTP Routes" --> C["aiConfigRoutes (backend-node/src/routes/aiConfig.js)"]
        C -- "Logic Calls" --> D["aiConfigService (backend-node/src/services/aiConfigService.js)"]
        D -- "SQL Execution" --> E[("ai_service_configs Table")]
    end

    subgraph "Execution Space"
        F["aiClient.js"] -- "Fetch Default Config" --> D
        F -- "Invoke API" --> G["AI Provider (OpenAI/Volcengine/etc)"]
    end
```
Sources: [frontweb/src/components/AIConfigContent.vue:1-108](), [backend-node/src/routes/aiConfig.js:1-128](), [backend-node/src/services/aiConfigService.js:1-124](), [frontweb/src/api/ai.js:3-36]()

## Service Type Taxonomy

LocalMiniDrama categorizes AI services into specific types to ensure the correct model is used for the correct stage of the production pipeline. Every `ai_service_configs` entry must have a `service_type` [backend-node/src/routes/aiConfig.js:34-36]().

| Service Type | Purpose | Code Identifier |
| :--- | :--- | :--- |
| **Text** | Story generation, script expansion, and extraction logic. | `text` |
| **Image** | Generating character, scene, and prop assets. | `image` |
| **Storyboard** | Generating specific shot images (supports reference images). | `storyboard_image` |
| **Video** | Converting storyboard images into video clips. | `video` |
| **TTS** | Text-to-Speech for episode dubbing. | `tts` |
| **Asset Auth** | Authentication for specialized asset hubs (e.g., Jimeng/SD2). | `jimeng2_character_auth` |

Sources: [frontweb/src/components/AIConfigContent.vue:78-92](), [backend-node/src/services/aiConfigService.js:24-35]()

## Vendor Lock Mode

Vendor Lock mode is a specialized state where the system configuration is restricted. It is typically used in managed environments where the administrator provides the infrastructure, and the user only provides personal API keys.

*   **Behavior**: When `vendorLock.enabled` is true, users cannot add or delete configurations [backend-node/src/routes/aiConfig.js:30-32](), [backend-node/src/routes/aiConfig.js:76-78]().
*   **Restricted Updates**: Users are only permitted to modify the `api_key`, `default_model`, and `is_default` status [backend-node/src/routes/aiConfig.js:59-66]().
*   **Bulk Key Update**: A specialized endpoint `bulkUpdateKey` allows updating the API Key across all locked configurations simultaneously [backend-node/src/routes/aiConfig.js:87-104]().

Sources: [frontweb/src/components/AIConfigContent.vue:46-60](), [backend-node/src/routes/aiConfig.js:21-26](), [backend-node/src/routes/aiConfig.js:87-104]()

## Connectivity Testing Engine

The system includes a testing engine to validate configurations before they are saved or used. The `testConnection` function in `aiConfigService.js` performs a real-world handshake with the provider [backend-node/src/routes/aiConfig.js:106-128]().

*   **DeepSeek Optimization**: For DeepSeek providers, the engine applies specific connectivity options, such as disabling "thinking" mode during tests to reduce latency and cost [backend-node/src/services/deepseekConfig.js:99-107]().
*   **Protocol Support**: Supports testing via OpenAI-compatible chat completion endpoints, image generation endpoints, and provider-specific tasks (e.g., Volcengine video tasks) [backend-node/src/services/aiConfigService.js:67-98]().

Sources: [backend-node/src/routes/aiConfig.js:106-128](), [backend-node/src/services/deepseekConfig.js:99-107]()

## Macro-based Setup and Specialized Proxies

To simplify onboarding, the system provides "One-Key" setup macros and proxy services for complex enterprise APIs.

### One-Key Setup Macros
The UI provides buttons for `openOneKeyTongyi` and `openOneKeyVolc` [frontweb/src/components/AIConfigContent.vue:22-29](). These macros pre-fill the `base_url`, `provider`, and standard `endpoint` paths for Alibaba Tongyi and ByteDance Volcengine.

### ModelArk Asset Proxy (SD2)
For Seedance 2.0 (SD2) and Volcengine ModelArk, the system implements a complex proxy to handle "Private Asset Libraries".
*   **Signer Logic**: Uses `@volcengine/openapi` to perform AK/SK (Access Key/Secret Key) signing for control-plane actions like `CreateAssetGroup` or `ListAssets` [backend-node/src/services/modelArkAssetProxyService.js:4-17]().
*   **Path Normalization**: Automatically appends `/api/v3` to Ark hostnames if missing [backend-node/src/services/modelArkAssetProxyService.js:29-49]().

"ModelArk Asset Proxy Entity Mapping"
```mermaid
graph LR
    subgraph "Frontend Entity"
        UI["Sd2AssetManagement.vue"]
    end

    subgraph "Backend Service Entity"
        Route["aiConfigRoutes.modelArkAsset"]
        Proxy["modelArkAssetProxyService.js"]
        Signer["@volcengine/openapi Signer"]
    end

    UI -- "POST /model-ark-asset" --> Route
    Route -- "callModelArkAsset()" --> Proxy
    Proxy -- "Generate Signature" --> Signer
    Signer -- "Signed Request" --> Provider["Volcengine Ark API"]
```
Sources: [frontweb/src/components/Sd2AssetManagement.vue:1-90](), [backend-node/src/services/modelArkAssetProxyService.js:1-182](), [backend-node/src/routes/aiConfig.js:131-163]()

## Scene Model Mapping

The `SceneModelMap.vue` component allows fine-grained routing of AI requests based on the `scene_key`. This enables developers to use different models for different tasks (e.g., a cheap model for "prompt polishing" and a high-reasoning model for "character extraction").

*   **Model Overrides**: Users can select a specific `config_id` and `model_override` for a given `scene_key` [frontweb/src/components/SceneModelMap.vue:105-141]().
*   **Predefined Keys**: Common keys include `image_polish`, `role_extraction`, and `storyboard_generation` [frontweb/src/components/SceneModelMap.vue:188-205]().
*   **Resolution Logic**: The `getSelectableModels` utility resolves the correct model by checking the override map first, then falling back to the service-type default [frontweb/src/utils/modelSelection.js:11-22]().

Sources: [frontweb/src/components/SceneModelMap.vue:1-156](), [frontweb/src/utils/modelSelection.js:11-22]()

---

# Page: Prompt Engineering and Internationalization

# Prompt Engineering and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/10_prompt_overrides.sql
- backend-node/src/routes/index.js
- backend-node/src/routes/promptOverrides.js
- backend-node/src/routes/storyboards.js
- backend-node/src/services/promptI18n.js
- backend-node/src/services/promptOverridesService.js
- frontweb/src/api/prompts.js

</details>



This section covers the architecture and implementation of the prompt construction system in LocalMiniDrama. The system utilizes a layered approach to build complex AI instructions, supporting internationalization (i18n), runtime overrides with hot-reload capabilities, and strict structural constraints for JSON-based tool integration.

## Layered Prompt Construction

The system constructs prompts by combining static base instructions, dynamic project metadata (style, aspect ratio), and user-defined overrides. This logic is primarily encapsulated in `promptI18n.js`.

### Implementation Details
The construction follows a specific hierarchy to ensure that while users can customize the "creative" part of a prompt, the "structural" part (required for the backend to parse JSON) remains intact.

1.  **Base Body**: The core instructions for the task (e.g., how to extract characters or split storyboards).
2.  **Dynamic Metadata**: Injected project-specific details like `style_prompt` and `image_ratio` [backend-node/src/services/promptI18n.js:85-86]().
3.  **Structural Lock (Suffix)**: Hardcoded requirements that force the AI to return raw JSON arrays or objects without markdown formatting [backend-node/src/services/promptI18n.js:87-89]().

### Sequence: Prompt Generation with Overrides
The following diagram illustrates how the `promptI18n` service resolves a prompt request by checking the memory cache before falling back to defaults.

**Prompt Resolution Flow**
```mermaid
sequenceDiagram
    participant App as "storyboardService.js"
    participant I18n as "promptI18n.js"
    participant Cache as "_overrideCache (Memory)"
    participant DB as "prompt_overrides (SQLite)"

    App->>I18n: getStoryboardSystemPrompt(cfg)
    I18n->>Cache: Check for 'storyboard_system' key
    alt Cache Hit
        Cache-->>I18n: Return custom content
    else Cache Miss
        I18n-->>I18n: Use default internal template
    end
    I18n->>I18n: Append Dynamic Style & Ratio
    I18n->>I18n: Append Locked JSON Suffix
    I18n-->>App: Final Prompt String
```
Sources: [backend-node/src/services/promptI18n.js:1-16](), [backend-node/src/services/promptI18n.js:92-155]()

---

## Internationalization (i18n)

The system supports English (`en`) and Chinese (`zh`) prompt sets. The language is determined by the `app.language` configuration [backend-node/src/services/promptI18n.js:19-21]().

| Feature | Logic | Source |
| :--- | :--- | :--- |
| **Language Selection** | `isEnglish(cfg)` checks if the config language is 'en'. | [backend-node/src/services/promptI18n.js:23-25]() |
| **Style Injection** | Pulls from `default_style_en` or `default_style_zh` based on language. | [backend-node/src/services/promptI18n.js:29-35]() |
| **Hardcoded Defaults** | Separate string templates for EN and ZH in the same service file. | [backend-node/src/services/promptI18n.js:48-90]() |

Sources: [backend-node/src/services/promptI18n.js:19-43]()

---

## Prompt Overrides and Hot-Reload

LocalMiniDrama allows users to modify system prompts via the UI without restarting the backend. This is managed by the `promptOverridesService` and a specialized route set.

### Components
-   **`prompt_overrides` Table**: Stores the `key`, `content`, and `updated_at` for custom prompts [backend-node/migrations/10_prompt_overrides.sql:1-6]().
-   **`_overrideCache`**: A memory object in `promptI18n.js` that mirrors the DB for zero-latency prompt retrieval during generation [backend-node/src/services/promptI18n.js:1-12]().
-   **`promptOverridesRoutes`**: Provides endpoints at `/settings/prompts` for listing, updating, and resetting prompts [backend-node/src/routes/promptOverrides.js:65-121]().

### Code Entity Mapping: Prompt Customization
This diagram maps the frontend API calls to the backend service logic.

**Prompt Management Architecture**
```mermaid
graph TD
    subgraph "Frontend (Vue 3)"
        UI["PromptSettings.vue"]
        API["promptsAPI (frontweb/src/api/prompts.js)"]
    end

    subgraph "Backend (Express)"
        R["promptOverridesRoutes.js"]
        S["promptOverridesService.js"]
        I["promptI18n.js"]
    end

    subgraph "Persistence"
        DB[("SQLite: prompt_overrides")]
    end

    UI -- "update(key, content)" --> API
    API -- "PUT /api/v1/settings/prompts/:key" --> R
    R -- "setOverride(db, key, content)" --> S
    S -- "INSERT OR REPLACE" --> DB
    R -- "setOverrideInMemory(key, content)" --> I
    I -- "Updates" --> Cache["_overrideCache"]
```
Sources: [backend-node/src/routes/promptOverrides.js:96-100](), [backend-node/src/services/promptOverridesService.js:13-16](), [frontweb/src/api/prompts.js:7-9]()

---

## Retention Clauses and Continuity

When "polishing" (refining) video prompts or storyboards, the system must maintain continuity. This is achieved through **Retention Clauses** and **Context Injection**.

### Retention Clauses
The function `extractRetentionClausesFromVideoPrompts` parses existing drafts to identify critical information that must not be lost during AI rewriting, such as:
-   Aspect Ratios (`=VideoRatio:`)
-   Camera Angles
-   Specific Lighting or Sound cues

It splits the text by punctuation and uses Regex to identify labeled segments (e.g., `场景:`, `运镜:`) [backend-node/src/routes/storyboards.js:44-74]().

### Continuity Snapshot Injection
For storyboard polishing, the system injects a "Neighbor Block" context. This provides the AI with details of the preceding and succeeding shots to ensure visual and narrative flow.

-   **`formatNeighborShotPolishContext`**: Formats adjacent shot data (Action, Dialogue, Narration) into a structured string [backend-node/src/routes/storyboards.js:14-31]().
-   **`buildClassicRequiredCoverageDigest`**: Creates a "must-include" checklist for the AI, including location, time, and emotional intensity [backend-node/src/routes/storyboards.js:150-186]().

### Translation of Metadata
To ensure high-quality prompts even when the user works in Chinese, internal services map technical enums to bilingual labels:
-   **Movement**: `MOVEMENT_LABEL_ZH` maps `push` to `推镜` [backend-node/src/routes/storyboards.js:77-88]().
-   **Lighting**: `LIGHTING_LABEL_ZH` maps `golden_hour` to `黄金时段` [backend-node/src/routes/storyboards.js:90-103]().

Sources: [backend-node/src/routes/storyboards.js:14-145]()

---

# Page: Asset Library and Deduplication

# Asset Library and Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/01_init.sql
- backend-node/migrations/09_scene_prop_libraries.sql
- backend-node/migrations/22_library_source_id.sql
- backend-node/src/routes/characterLibrary.js
- backend-node/src/routes/propLibrary.js
- backend-node/src/routes/sceneLibrary.js
- backend-node/src/services/jimengMaterialHubService.js
- backend-node/src/services/libraryDedup.js
- backend-node/src/services/propLibraryService.js
- backend-node/src/services/sceneLibraryService.js
- backend-node/test/libraryDedup.test.js

</details>



The Asset Library system provides a persistent storage mechanism for reusable creative assets including characters, scenes, and props. It distinguishes between **Drama-scoped libraries** (assets tied to a specific project) and the **Global Material Library** (assets available across all projects). The system employs a sophisticated deduplication engine to ensure that identical assets are not duplicated, maintaining a clean relationship between generated entities and their library counterparts.

## 1. Library Architecture and Data Model

The library system is built upon three primary tables that mirror the structure of the production entities they store. Each table supports a `drama_id` column; a `NULL` value indicates a global asset, while an integer value restricts the asset to a specific drama [backend-node/migrations/01_init.sql:231-280]().

### Core Library Tables
| Table | Purpose | Key Fields |
| :--- | :--- | :--- |
| `character_libraries` | Stores character identities and reference sheets. | `name`, `category`, `image_url`, `source_id` |
| `scene_libraries` | Stores environmental settings and backgrounds. | `location`, `time`, `prompt`, `source_id` |
| `prop_libraries` | Stores specific items or objects. | `name`, `description`, `prompt`, `source_id` |

### Source Tracking
The `source_type` and `source_id` fields are critical for the deduplication logic. When an asset is promoted from a drama's working set (e.g., the `characters` table) to the library, the `source_type` is set to the origin table name (e.g., `'character'`) and the `source_id` stores the original record's primary key [backend-node/src/services/libraryDedup.js:59-60]().

**Sources:** [backend-node/migrations/01_init.sql:231-280](), [backend-node/migrations/09_scene_prop_libraries.sql:2-35](), [backend-node/migrations/22_library_source_id.sql:1-8]()

## 2. Deduplication Engine (libraryDedup.js)

The deduplication logic is centralized in `libraryDedup.js`. It prevents redundant entries by calculating "identity keys" for every asset.

### Identity Resolution Logic
The system generates a set of unique keys for an asset based on:
1.  **Source Identity**: A string formatted as `source:{source_type}:{source_id}` [backend-node/src/services/libraryDedup.js:60]().
2.  **Image Content**: A key derived from `image_url` or `local_path`.
    *   **URLs**: Prefixed with `url:` [backend-node/src/services/libraryDedup.js:52]().
    *   **Local Paths**: Normalized to remove `/static/` prefixes and backslashes, then prefixed with `path:` [backend-node/src/services/libraryDedup.js:40-43, 53]().
    *   **Data URIs**: Hashed using SHA-256 and prefixed with `data:` [backend-node/src/services/libraryDedup.js:49-51]().

### Asset Promotion Flow
When a user adds a character/scene/prop to a library, the service calls `findExistingLibraryItem`. If a match is found based on the identity keys, the existing library record is updated with the latest metadata instead of creating a new row [backend-node/src/services/characterLibraryService.js:151-154]().

**Sources:** [backend-node/src/services/libraryDedup.js:9-91](), [backend-node/src/services/characterLibraryService.js:144-158](), [backend-node/test/libraryDedup.test.js:117-138]()

## 3. Implementation Logic: Natural Language to Code

The following diagrams illustrate how the abstract concept of "promoting an asset" translates into specific database operations and service calls.

### Promotion and Deduplication Sequence
This diagram shows the logic within `characterLibraryService.addCharacterToLibrary` which utilizes the `libraryDedup` utility.

```mermaid
sequenceDiagram
    participant UI as "DramaDetail.vue"
    participant CLS as "characterLibraryService.js"
    participant DEDUP as "libraryDedup.js"
    participant DB as "SQLite (character_libraries)"

    UI->>CLS: addCharacterToLibrary(db, log, charId)
    CLS->>DEDUP: findExistingLibraryItem(db, table, criteria)
    Note over DEDUP: identityKeys() checks source_id,<br/>image_url, and local_path
    DEDUP-->>CLS: returns existingRow or null
    
    alt is existingRow
        CLS->>DEDUP: updateLibraryItem(db, table, id, fields)
        DEDUP->>DB: UPDATE character_libraries SET ...
    else is null
        CLS->>DEDUP: insertLibraryItem(db, table, fields)
        DEDUP->>DB: INSERT INTO character_libraries ...
    end
    CLS-->>UI: returns { ok: true, item, duplicated: bool }
```
**Sources:** [backend-node/src/services/characterLibraryService.js:135-159](), [backend-node/src/services/libraryDedup.js:68-91]()

### Library Data Flow
This diagram maps the relationship between the active production tables and the library tables.

```mermaid
graph TD
    subgraph "Production Tables (Drama Scoped)"
        C["characters table"]
        S["scenes table"]
        P["props table"]
    end

    subgraph "Library Services"
        CLService["characterLibraryService.js"]
        SLService["sceneLibraryService.js"]
        PLService["propLibraryService.js"]
    end

    subgraph "Library Tables (Deduplicated)"
        CLib["character_libraries"]
        SLib["scene_libraries"]
        PLib["prop_libraries"]
    end

    C -- "addCharacterToLibrary" --> CLService
    S -- "addSceneToLibrary" --> SLService
    P -- "addPropToLibrary" --> PLService

    CLService -- "source_id = characters.id" --> CLib
    SLService -- "source_id = scenes.id" --> SLib
    PLService -- "source_id = props.id" --> PLib

    style CLib stroke-dasharray: 5 5
    style SLib stroke-dasharray: 5 5
    style PLib stroke-dasharray: 5 5
```
**Sources:** [backend-node/src/services/characterLibraryService.js:135-159](), [backend-node/src/services/sceneLibraryService.js:139-163](), [backend-node/src/services/propLibraryService.js:135-159]()

## 4. Jimeng Material Hub (SD2 Certification)

The system integrates with the **Jimeng Material Hub** (specifically for SD2 Real Person certification). This allows assets generated or stored locally to be registered with the Jimeng gateway for use in high-end video generation pipelines.

### Integration Details
*   **Service Type**: `jimeng2_character_auth` [backend-node/src/services/jimengMaterialHubService.js:18]().
*   **Authentication**: Uses a Bearer token. The service includes a `normalizeMaterialHubToken` function to handle common input errors like redundant "Bearer" prefixes or quoted strings [backend-node/src/services/jimengMaterialHubService.js:29-39]().
*   **Context Building**: The `buildHubContext` function prioritizes environment variables (`JIMENG2_CHARACTER_AUTH_TOKEN`) over database configurations from the `ai_service_configs` table [backend-node/src/services/jimengMaterialHubService.js:48-130]().
*   **Asset Registration**: The `hubJson` function facilitates `POST` requests to `/api/business/v1/assets` to register local images as remote assets [backend-node/src/services/jimengMaterialHubService.js:142, 157-165]().

**Sources:** [backend-node/src/services/jimengMaterialHubService.js:1-165]()

## 5. API Endpoints

Each library type exposes a standard CRUD interface via Express routes.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/character-library` | List items with pagination and filters (`drama_id`, `global`, `keyword`) [backend-node/src/routes/characterLibrary.js:6-15](). |
| `POST` | `/api/v1/character-library` | Create a new library entry manually [backend-node/src/routes/characterLibrary.js:16-24](). |
| `PATCH` | `/api/v1/character-library/:id` | Update metadata for a library item [backend-node/src/routes/characterLibrary.js:35-44](). |
| `DELETE` | `/api/v1/character-library/:id` | Soft delete a library item (sets `deleted_at`) [backend-node/src/routes/characterLibrary.js:45-54](). |

*Note: Similar endpoints exist for `scene-library` and `prop-library`.*

**Sources:** [backend-node/src/routes/characterLibrary.js:1-59](), [backend-node/src/routes/sceneLibrary.js:1-59](), [backend-node/src/routes/propLibrary.js:1-59]()

---

# Page: Upload, Storage, and Task Services

# Upload, Storage, and Task Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/08_add_video_generations_completed_at.sql
- backend-node/src/routes/upload.js
- backend-node/src/services/storageLayout.js
- backend-node/src/services/taskService.js
- backend-node/src/services/uploadService.js
- frontweb/src/api/upload.js

</details>



This section documents the backend infrastructure responsible for file persistence, project-scoped directory organization, and the asynchronous task management system. These services ensure that assets (images, videos, scripts) are stored reliably and that long-running AI operations are tracked through a unified lifecycle.

## 1. Storage Architecture and Layout

LocalMiniDrama uses a project-centric storage strategy. Instead of a flat directory for all assets, files are organized into subdirectories based on the drama project they belong to. This prevents filename collisions and simplifies project export/cleanup.

### 1.1 Project-Scoped Directories
The `storageLayout.js` service manages the generation of stable directory paths.
- **Global Library:** Files not associated with a specific drama (e.g., global character library assets) are stored under the `library/` prefix [backend-node/src/services/storageLayout.js:8-9]().
- **Drama Projects:** Files associated with a `drama_id` are stored under `projects/{id}_{date}_{label}/` [backend-node/src/services/storageLayout.js:65]().

To ensure path stability even if a user changes a drama's title, the system generates a `storage_folder_label` upon the first file upload and persists it in the `dramas.metadata` JSON field [backend-node/src/services/storageLayout.js:31-48]().

### 1.2 Storage Structure Logic
The following diagram illustrates how the `getProjectStorageSubdir` function determines the destination path:

**Directory Resolution Flow**
```mermaid
graph TD
    A["Request with drama_id"] --> B{"drama_id > 0?"}
    B -- "No" --> C["Return 'library'"]
    B -- "Yes" --> D["Query dramas table"]
    D --> E{"Row exists?"}
    E -- "No" --> C
    E -- "Yes" --> F["Check metadata.storage_folder_label"]
    F -- "Missing" --> G["Sanitize title & Save to metadata"]
    G --> H["Build path: projects/ID_DATE_LABEL"]
    F -- "Exists" --> H
```
Sources: `[backend-node/src/services/storageLayout.js:73-82]()`, `[backend-node/src/services/storageLayout.js:59-66]()`.

---

## 2. Upload and Image Proxy Services

The `uploadService.js` handles three primary workflows: local file uploads, downloading remote AI-generated images to local storage, and proxying local images to cloud-based AI providers.

### 2.1 Multipart File Handling
The `/upload/image` route uses `multer` (memory storage) to receive files [backend-node/src/routes/upload.js:11-22](). 
- **Validation:** Only `image/jpeg`, `png`, `gif`, and `webp` are allowed, with a 16MB limit [backend-node/src/routes/upload.js:7-9]().
- **Processing:** `uploadService.uploadFile` writes the buffer to the calculated project directory and returns both a relative `local_path` and a full `url` for the frontend [backend-node/src/services/uploadService.js:67-79]().

### 2.2 Image Proxy Cache
Certain AI providers (e.g., for image-to-video or character reference) require a public URL. Since LocalMiniDrama runs locally, it uses an external proxy service.
- **Function:** `uploadToImageProxy` [backend-node/src/services/uploadService.js:147-160]().
- **Mechanism:** Uploads the image buffer to `https://imageproxy.zhongzhuan.chat/api/upload` via `multipart/form-data`.
- **Reliability:** Includes a retry mechanism (up to 3 attempts) to handle network instability [backend-node/src/services/uploadService.js:154-160]().

### 2.3 Remote Asset Localisation
To prevent "link rot" where AI-generated images (like those from DashScope or Kling) expire, the system downloads them immediately using `downloadImageToLocal` [backend-node/src/services/uploadService.js:91-139](). It uses a custom `downloadBufferViaNodeHttp` helper that supports up to 5 redirects, which is more reliable in Electron environments than the native `fetch` [backend-node/src/services/uploadService.js:12-49]().

Sources: `[backend-node/src/services/uploadService.js:12-49]()`, `[backend-node/src/routes/upload.js:28-70]()`, `[frontweb/src/api/upload.js:9-19]()`.

---

## 3. Asynchronous Task Service

The `taskService.js` manages the lifecycle of long-running operations, such as batch image generation or video synthesis. These tasks are persisted in the `async_tasks` SQLite table.

### 3.1 Task Lifecycle States
Tasks transition through the following states:
1.  **pending**: Task created via `createTask` [backend-node/src/services/taskService.js:3-13]().
2.  **processing**: Updated as the backend works on the resource.
3.  **completed**: Set via `updateTaskResult`, which stores the final output as a JSON string [backend-node/src/services/taskService.js:52-59]().
4.  **failed**: Set via `updateTaskError`, capturing the error message [backend-node/src/services/taskService.js:38-50]().

### 3.2 Data Flow: Task Management
The following diagram maps the code entities involved in task tracking:

**Task Service Entity Map**
```mermaid
graph LR
    subgraph "Frontend Space"
        UI["Vue Component"] -- "Polls" --> API["/api/v1/tasks/:id"]
    end

    subgraph "Code Entity Space (taskService.js)"
        createTask["createTask()"]
        updateTaskStatus["updateTaskStatus()"]
        updateTaskResult["updateTaskResult()"]
        rowToTask["rowToTask()"]
    end

    subgraph "Database Space"
        DB[("async_tasks table")]
    end

    UI -.-> rowToTask
    createTask --> DB
    updateTaskStatus --> DB
    updateTaskResult --> DB
    DB -- "Record" --> rowToTask
```
Sources: `[backend-node/src/services/taskService.js:3-13]()`, `[backend-node/src/services/taskService.js:52-59]()`, `[backend-node/src/services/taskService.js:61-75]()`.

---

## 4. Static File Serving

The backend configures Express to serve the storage directory as a static resource.
- **Route:** Files are typically served under the `/static/` prefix.
- **Mapping:** The `cfg.storage.local_path` (defaulting to `./data/storage`) is mapped to the web server's static middleware.
- **URL Generation:** `uploadService.uploadFile` constructs the URL by appending the relative `local_path` to the `baseUrl` or the `/static/` prefix [backend-node/src/services/uploadService.js:75-76]().

### 4.1 Storage Summary Table

| Asset Type | Relative Path Pattern | Service Entity |
| :--- | :--- | :--- |
| **User Uploads** | `projects/.../uploads/{uuid}.png` | `uploadImage` route |
| **AI Images** | `projects/.../images/{uuid}.png` | `downloadImageToLocal` |
| **Character Ref** | `library/characters/{uuid}.png` | `uploadService` |
| **Merged Video** | `projects/.../videos/{name}.mp4` | `videoMergeService` |

Sources: `[backend-node/src/services/uploadService.js:67-79]()`, `[backend-node/src/services/storageLayout.js:59-66]()`.

---

# Page: Data Layer

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/01_init.sql
- backend-node/migrations/09_scene_prop_libraries.sql
- backend-node/migrations/22_library_source_id.sql
- backend-node/src/db/migrate.js
- backend-node/src/services/libraryDedup.js

</details>



The Data Layer of LocalMiniDrama is built on a local **SQLite** architecture, managed through the `better-sqlite3` driver. It provides a persistent, relational storage system for the entire production pipeline—from high-level drama metadata to granular storyboard prompts and asynchronous task statuses.

## Overview and Persistence Strategy

LocalMiniDrama uses a single-file SQLite database (typically `data.db`) to ensure project portability and low-latency access for the Node.js backend. The system employs a "Service-Repository" pattern where services interact with the database to manage the lifecycle of media assets and AI-generated content.

### Core Data Entities

The system bridges natural language concepts (like "Dramas" and "Characters") into structured SQL entities.

**Entity Mapping: Natural Language to Code Space**

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Drama Project"]
        B["Episode"]
        C["Storyboard Shot"]
        D["Character Identity"]
    end

    subgraph "Code Entity Space (SQLite Tables)"
        A1["Table: dramas"]
        B1["Table: episodes"]
        C1["Table: storyboards"]
        D1["Table: characters"]
        E1["Table: character_libraries"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    D --- E1
    
    A1 -- "1:N" --> B1
    B1 -- "1:N" --> C1
    D1 -- "N:M" --> B1
```
*Sources: [backend-node/migrations/01_init.sql:3-83](), [backend-node/src/db/migrate.js:101-150]()*

---

## Database Schema and Migrations

The database evolution is managed through a sequence of SQL migration files located in the `backend-node/migrations/` directory. 

### Migration Execution
At startup, the system executes `runMigrations` to apply incremental `.sql` files in alphanumeric order [backend-node/src/db/migrate.js:36-56](). To prevent runtime errors caused by missing columns in older databases, the system also implements an idempotent `ensureAllColumns` safety net [backend-node/src/db/migrate.js:99-115]().

### Key Table Groups
*   **Project Structure**: `dramas`, `episodes`, and `storyboards` form the hierarchical core of the application [backend-node/migrations/01_init.sql:3-60]().
*   **Asset Management**: `characters`, `scenes`, and `props` store drama-specific metadata, while `character_libraries`, `scene_libraries`, and `prop_libraries` act as global reusable repositories [backend-node/migrations/01_init.sql:231-280]().
*   **Generation Lifecycle**: `image_generations` and `video_generations` track the history and parameters of every AI call, linking them back to `storyboard_id` [backend-node/migrations/01_init.sql:167-215]().
*   **Infrastructure**: `ai_service_configs` stores provider credentials and model mappings [backend-node/migrations/01_init.sql:132-150](), while `async_tasks` manages long-running polling operations [backend-node/migrations/01_init.sql:152-165]().

For detailed field definitions and the full migration list, see **[Database Schema and Migrations](#5.1)**.

---

## Library Deduplication and Identity

To maintain consistency across multiple episodes, the system uses a "Source ID" strategy to link drama-specific assets to global library items. This prevents the redundant creation of the same character or scene in the global library.

**Deduplication Logic Flow**

```mermaid
flowchart TD
    Start["Asset Creation (e.g., Character)"] --> Extract["Extract identityKeys (source_id, image_url, local_path)"]
    Extract --> Query["findExistingLibraryItem()"]
    Query -- "Match Found" --> Update["updateLibraryItem() (Merge Metadata)"]
    Query -- "No Match" --> Insert["insertLibraryItem() (New Global Entry)"]
    
    subgraph "Identity Logic (libraryDedup.js)"
        Extract
        Query
    end
```
*Sources: [backend-node/src/services/libraryDedup.js:57-91](), [backend-node/migrations/22_library_source_id.sql:1-70]()*

The `libraryDedup.js` service normalizes paths and generates unique keys based on file hashes or URLs to ensure that an asset is only stored once [backend-node/src/services/libraryDedup.js:46-55]().

---

## Drama Import and Export

LocalMiniDrama supports full project portability via a ZIP-based format. This system allows users to move entire dramas between different installations of the software while maintaining all relational integrity.

### Portability Mechanism
*   **project.json**: A manifest file (v1.3) that contains the serialized state of the `dramas`, `episodes`, `storyboards`, and asset tables.
*   **ID Mapping**: Since auto-increment IDs in SQLite may differ between machines, the `dramaImportService` uses an index-mapping strategy to re-link foreign keys during restoration.
*   **Media Bundling**: All local files referenced in `local_path` columns are packaged into the ZIP and extracted into the new environment's static storage.

For details on the ZIP structure and restoration logic, see **[Drama Import and Export](#5.2)**.

---
**Sources:**
*   `backend-node/src/db/migrate.js`
*   `backend-node/migrations/01_init.sql`
*   `backend-node/migrations/09_scene_prop_libraries.sql`
*   `backend-node/migrations/22_library_source_id.sql`
*   `backend-node/src/services/libraryDedup.js`

---

# Page: Database Schema and Migrations

# Database Schema and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/01_init.sql
- backend-node/migrations/05_add_image_generations_completed_at.sql
- backend-node/migrations/06_add_characters_local_path.sql
- backend-node/migrations/09_scene_prop_libraries.sql
- backend-node/migrations/11_add_api_protocol.sql
- backend-node/migrations/12_image_proxy_cache.sql
- backend-node/migrations/13_character_identity_anchors.sql
- backend-node/migrations/14_storyboard_segments_and_model_map.sql
- backend-node/migrations/15_storyboard_angle_structured.sql
- backend-node/migrations/16_character_polished_prompt.sql
- backend-node/migrations/21_asset_negative_prompt.sql
- backend-node/migrations/22_library_source_id.sql
- backend-node/src/db/migrate.js
- backend-node/src/services/libraryDedup.js
- desktop/backend-app-secure/migrations/19_storyboard_universal_mode.sql
- desktop/scripts/initial-migrations/05_add_image_generations_columns.sql
- desktop/scripts/initial-migrations/06_add_characters_local_path.sql

</details>



LocalMiniDrama utilizes **SQLite** as its primary data store, managed via the `better-sqlite3` driver. The system implements a robust, idempotent migration strategy to ensure schema consistency across different versions and installation environments.

## System Entity Map

The following diagram maps the high-level functional concepts to their respective database entities and the service layers that manage them.

**Entity-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Drama Project"]
        B["Episode Script"]
        C["Visual Assets"]
        D["AI Settings"]
    end

    subgraph "Code Entity Space (SQLite)"
        A --> T1["dramas table"]
        B --> T2["episodes table"]
        B --> T3["storyboards table"]
        C --> T4["characters table"]
        C --> T5["scenes table"]
        C --> T6["props table"]
        C --> T7["character_libraries table"]
        D --> T8["ai_service_configs table"]
    end

    subgraph "Service Layer"
        T1 & T2 & T3 --> S1["dramaService.js"]
        T4 & T5 & T6 --> S2["assetLibrary.js"]
        T7 --> S3["libraryDedup.js"]
        T8 --> S4["aiConfigService.js"]
    end
```
Sources: [backend-node/migrations/01_init.sql:3-150](), [backend-node/src/services/libraryDedup.js:3-7]()

## Database Schema Overview

The schema is designed to support a multi-episode drama production pipeline, tracking everything from raw scripts to generated video tasks.

### Core Production Tables

| Table | Purpose | Key Columns |
| :--- | :--- | :--- |
| `dramas` | Top-level project container. | `title`, `style`, `status`, `metadata` |
| `episodes` | Individual script chapters within a drama. | `drama_id`, `episode_number`, `script_content`, `video_url` |
| `storyboards` | Atomic units of a scene (shots). | `episode_id`, `image_prompt`, `shot_type`, `angle_h/v/s`, `creation_mode` |
| `characters` | Drama-specific character definitions. | `name`, `appearance`, `identity_anchors`, `polished_prompt` |
| `scenes` | Environment/Location definitions. | `location`, `time`, `prompt`, `negative_prompt` |
| `props` | Object definitions for visual consistency. | `name`, `description`, `prompt` |

Sources: [backend-node/migrations/01_init.sql:3-113](), [backend-node/src/db/migrate.js:101-172](), [desktop/backend-app-secure/migrations/19_storyboard_universal_mode.sql:1-4]()

### Infrastructure and Generation Tables

| Table | Purpose | Key Columns |
| :--- | :--- | :--- |
| `ai_service_configs` | LLM and Image/Video API credentials. | `service_type`, `api_protocol`, `api_key`, `base_url` |
| `async_tasks` | Generic polling tracker for AI jobs. | `type`, `status`, `progress`, `result` |
| `image_generations` | Log of all image generation attempts. | `storyboard_id`, `prompt`, `task_id`, `local_path` |
| `video_generations` | Log of all video generation attempts. | `storyboard_id`, `video_url`, `continuity_frame_mode` |
| `image_proxy_cache` | Deduplication for cloud image uploads. | `cache_key` (SHA256), `proxy_url` |

Sources: [backend-node/migrations/01_init.sql:132-215](), [backend-node/migrations/11_add_api_protocol.sql:1-4](), [backend-node/migrations/12_image_proxy_cache.sql:1-8]()

## Migration Strategy

The system employs a dual-layer approach to schema evolution: a sequence of SQL migration files and a runtime "Safety Net" (`ensureAllColumns`).

### 1. Migration Sequence
Migrations are stored in `backend-node/migrations/` and executed in alphanumeric order during backend startup via `runMigrations(database)` [backend-node/src/db/migrate.js:36-56]().

*   **Initial Setup**: `01_init.sql` creates the foundational tables [backend-node/migrations/01_init.sql:1-301]().
*   **Feature Evolution**: Subsequent files (e.g., `11_add_api_protocol.sql`, `15_storyboard_angle_structured.sql`) use `ALTER TABLE` to add fields for new AI capabilities [backend-node/migrations/11_add_api_protocol.sql:4-4]().
*   **Data Correction**: Migrations like `22_library_source_id.sql` perform data backfills to link existing library items to their original drama sources [backend-node/migrations/22_library_source_id.sql:9-70]().

### 2. The Idempotent Safety Net (`ensureAllColumns`)
To prevent "no such column" errors in production—especially when users skip versions—the `ensureAllColumns` function acts as a final check [backend-node/src/db/migrate.js:99-172]().

```javascript
// Example of the idempotent check logic in migrate.js
function ensureColumns(database, table, columns) {
  const existing = database.prepare(`PRAGMA table_info(${table})`).all();
  const names = new Set(existing.map((r) => r.name));
  for (const col of columns) {
    if (!names.has(col.name)) {
      database.exec(`ALTER TABLE ${table} ADD COLUMN ${col.name} ${col.type}`);
    }
  }
}
```
Sources: [backend-node/src/db/migrate.js:64-89](), [backend-node/src/db/migrate.js:99-115]()

## Data Flow: Asset Library Deduplication

The `library_` tables (characters, scenes, props) serve as a global repository. The `libraryDedup.js` service manages the identity mapping between drama-specific assets and these global libraries.

**Deduplication Logic Flow**
```mermaid
sequenceDiagram
    participant D as Drama Asset (characters)
    participant S as libraryDedup.js
    participant L as character_libraries Table

    D->>S: findExistingLibraryItem(db, table, {sourceId, imageUrl})
    S->>S: identityKeys(row) generates hashes/URLs
    S->>L: Query WHERE source_type = ? AND drama_id = ?
    L-->>S: Return potential matches
    S->>S: Compare identityKeys (source:id, path:path, url:url)
    alt Match Found
        S-->>D: Return existing ID
    else No Match
        S->>L: insertLibraryItem(db, table, fields)
    end
```
Sources: [backend-node/src/services/libraryDedup.js:57-91](), [backend-node/src/services/libraryDedup.js:93-103]()

### Identity Anchors
To maintain visual consistency across episodes, the system uses `identity_anchors` (JSON stored in `characters` table) and `source_id` (in library tables). These fields allow the system to recognize that "Character A" in Episode 1 is the same as "Character A" in Episode 5, even if the image prompt varies slightly.

Sources: [backend-node/src/services/libraryDedup.js:32-35](), [backend-node/migrations/22_library_source_id.sql:1-7]()

---

# Page: Drama Import and Export

# Drama Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/src/routes/audio.js
- backend-node/src/routes/drama.js
- backend-node/src/routes/videos.js
- backend-node/src/services/dramaExportService.js
- backend-node/src/services/dramaImportService.js
- backend-node/src/services/episodeStoryboardService.js
- backend-node/src/services/ttsService.js
- backend-node/src/services/videoMergeService.js
- frontweb/src/api/drama.js

</details>



The Drama Import and Export system provides a robust mechanism for project portability within LocalMiniDrama. It allows users to package an entire drama project—including its database records, character assets, generated images, and synthesized videos—into a single ZIP file for sharing or backup. The system utilizes a specialized index-mapping strategy to ensure that internal relationships (like character-to-shot assignments) are correctly restored even when the underlying database IDs change during import.

## System Architecture

The import/export functionality is split into two dedicated service layers that handle the transformation between the relational SQLite database and the portable ZIP format.

### Key Components

| Component | File Path | Role |
|:---|:---|:---|
| `dramaExportService` | [backend-node/src/services/dramaExportService.js:1-5]() | Orchestrates the serialization of drama data and the bundling of media files into a ZIP. |
| `dramaImportService` | [backend-node/src/services/dramaImportService.js:1-6]() | Handles ZIP extraction, media restoration, and transactional database insertion. |
| `project.json` (v1.3) | [backend-node/src/services/dramaExportService.js:6-6]() | The manifest file inside the ZIP that contains all structured data and references to media. |
| `drama` Routes | [backend-node/src/routes/drama.js:157-188]() | API endpoints for triggering export (GET) and processing uploaded ZIPs (POST). |

### Data Flow: Export and Import

The following diagram illustrates the lifecycle of a drama project during the export and import processes, highlighting how data moves between the database, the filesystem, and the ZIP archive.

**Project Portability Data Flow**
```mermaid
graph TD
    subgraph "Export Process (dramaExportService)"
        DB[("SQLite DB")] -- "Query Data" --> ES["dramaExportService.exportDrama"]
        FS["Local Storage"] -- "Read Files" --> ES
        ES -- "Serialize" --> PJ["project.json (v1.3)"]
        ES -- "Bundle" --> ZIP["Project.zip"]
    end

    subgraph "Import Process (dramaImportService)"
        ZIP_IN["Project.zip"] -- "Extract" --> IS["dramaImportService.importDrama"]
        IS -- "Map Indices" --> ID_MAP["Index Mapping Logic"]
        ID_MAP -- "Insert Records" --> DB_NEW[("SQLite DB")]
        IS -- "Save Media" --> FS_NEW["Local Storage"]
    end

    ES -- "Response (Blob)" --> UI["Frontend UI"]
    UI -- "Upload (FormData)" --> IS
```
Sources: [backend-node/src/services/dramaExportService.js:52-153](), [backend-node/src/services/dramaImportService.js:102-128](), [backend-node/src/routes/drama.js:157-188]()

## ZIP-Based Portability Format

The system uses a standardized structure within the ZIP file to ensure compatibility.

### Project Manifest (project.json)
The manifest uses version 1.3 [backend-node/src/services/dramaExportService.js:6-6](). It includes:
*   **Drama Metadata**: Title, description, genre, and technical settings like aspect ratio [backend-node/src/services/dramaExportService.js:157-165]().
*   **Characters/Scenes/Props**: Lists of all assets associated with the project.
*   **Episodes & Storyboards**: Hierarchical data containing script content and shot-by-shot details.
*   **Media References**: Instead of database IDs, shots refer to files by relative paths within the ZIP (e.g., `media/storyboards/sb_101.jpg`) [backend-node/src/services/dramaExportService.js:176-184]().

### Media Bundling
The `dramaExportService` identifies the "best" assets for each shot—typically the latest completed image and video generation [backend-node/src/services/dramaExportService.js:80-90](). It also bundles character reference sheets and extra images [backend-node/src/services/dramaExportService.js:151-152]().

## ID-Independent Restoration Strategy

Because database IDs (Auto-incrementing integers) are unique to a specific installation, the system cannot rely on them during import. Instead, it uses an **Index-Mapping Strategy**.

### The Mapping Logic
1.  **Export Phase**: All related entities (Characters, Scenes, Props) are exported as ordered arrays. In the `storyboards` data, references to these entities are stored as array indices (`character_indices`, `scene_index`, `prop_indices`) [backend-node/src/services/dramaExportService.js:186-203]().
2.  **Import Phase**: As the `dramaImportService` inserts characters into the new database, it captures the new IDs in a local array (`charNewIds`). When processing storyboards, it uses the index from the manifest to look up the correct new ID [backend-node/src/services/dramaImportService.js:156-167]().

**Implementation Mapping Logic**
```mermaid
sequenceDiagram
    participant ZIP as project.json
    participant IS as dramaImportService
    participant DB as SQLite DB

    Note over IS: Step 1: Import Entities
    IS->>DB: INSERT INTO characters
    DB-->>IS: New ID (e.g., 501)
    IS->>IS: Push 501 to charNewIds[0]

    Note over IS: Step 2: Restore Relationships
    IS->>ZIP: Read storyboard.character_indices [0]
    IS->>IS: Lookup charNewIds[0] -> 501
    IS->>DB: INSERT INTO storyboard_characters (sb_id, 501)
```
Sources: [backend-node/src/services/dramaImportService.js:156-167](), [backend-node/src/services/dramaImportService.js:235-243]()

## Import Logic and Deduplication

The `dramaImportService` performs several safety and optimization checks during the restoration process.

### Scene Deduplication
During both export and import, the system attempts to merge scenes that share the same `location` and `time` [backend-node/src/services/dramaExportService.js:108-115](). On import, if a scene with the same properties is found within the ZIP's own scope, it is reused to avoid redundant records [backend-node/src/services/dramaImportService.js:192-200]().

### Transactional Integrity
The entire import process is wrapped in a database transaction. If any step fails—such as a corrupted ZIP or a file system error—the entire operation is rolled back to prevent "partial" projects from cluttering the database [backend-node/src/services/dramaImportService.js:123-126]().

### Title Conflict Resolution
If a drama with the same title already exists, the service appends an "导入" (Import) suffix with an incrementing counter (e.g., "My Drama 导入1") to prevent collisions [backend-node/src/services/dramaImportService.js:59-65]().

## Key Implementation Details

### File Handling
Media files are saved into a project-specific directory structure generated by `storageLayout` [backend-node/src/services/dramaImportService.js:148-153](). The service uses `randomUUID` to rename imported files, preventing overwrites if the same project is imported multiple times [backend-node/src/services/dramaImportService.js:78-81]().

### Important Functions

| Function | Location | Description |
|:---|:---|:---|
| `exportDrama` | [backend-node/src/services/dramaExportService.js:52]() | Entry point for creating a ZIP buffer from a drama ID. |
| `importDrama` | [backend-node/src/services/dramaImportService.js:102]() | Entry point for restoring a project from a ZIP buffer. |
| `_doImport` | [backend-node/src/services/dramaImportService.js:130]() | Internal transactional logic for record creation. |
| `saveMediaFile` | [backend-node/src/services/dramaImportService.js:71]() | Extracts a file from ZIP and writes it to the local storage. |
| `resolveTitle` | [backend-node/src/services/dramaImportService.js:59]() | Checks for title existence and generates unique names. |

Sources: [backend-node/src/services/dramaImportService.js:59-130](), [backend-node/src/services/dramaExportService.js:52-57](), [backend-node/src/services/storageLayout.js:1-10]()

---

# Page: Desktop Application (Electron)

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/README.md
- desktop/main.js
- desktop/package.json
- docs/changelog.md

</details>



The **LocalMiniDrama Desktop Application** serves as the containerized distribution of the system, wrapping the Node.js backend and Vue 3 frontend into a cross-platform executable. It manages the application lifecycle, orchestrates the startup of the Express server, and ensures that critical binary dependencies like FFmpeg and SQLite are correctly initialized within the user's environment.

## Application Architecture

The Electron wrapper acts as a bridge between the operating system and the web-based production pipeline. It uses a single-process entry point (`main.js`) to bootstrap a local Express server and then loads the frontend assets into a `BrowserWindow`.

### Process Orchestration
The desktop application manages two primary environments:
1.  **Development Mode**: Directly references `backend-node/` and `frontweb/dist/` for rapid iteration.
2.  **Packaged Mode**: Uses `backend-app/` (a bundled copy of the backend) and resources stored in the `process.resourcesPath`.

### System Initialization Flow

The diagram below illustrates the sequence from the initial execution of the Electron binary to the appearance of the user interface.

**Startup Sequence and Port Arbitration**
```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Main as "main.js (Electron Main)"
    participant FS as "File System (userData)"
    participant Net as "Network (Port Probe)"
    participant Backend as "Express Server (app.js)"
    participant UI as "BrowserWindow"

    OS->>Main: Execute Binary
    Main->>FS: setPath('userData', 'localminidrama-desktop')
    Main->>FS: migrateOldUserData()
    Main->>FS: ensureBackendCwd() (Init configs/data/logs)
    Main->>FS: ensureFfmpeg() (Extract from extraResources)
    Main->>Net: findFreePort(5679)
    Net-->>Main: Returns Available Port (e.g., 5679 or random)
    Main->>Backend: startBackend(port, backendCwd)
    Backend-->>Main: Server Listening
    Main->>UI: createWindow(port)
    UI->>Backend: Load http://127.0.0.1:{port}
    UI-->>OS: Show Window
```
**Sources:** [desktop/main.js:5-176](), [desktop/package.json:5-15]()

## Core Responsibilities

### Port Arbitration and Networking
To avoid conflicts with other software, the application uses `findFreePort` [desktop/main.js:160-176](). It attempts to bind to the default port `5679` [desktop/main.js:42](), but if occupied, it requests a random free port from the OS. This dynamic port is then passed to the backend and used as the `loadURL` target for the `BrowserWindow` [desktop/main.js:201]().

### Data Persistence and Migration
The application explicitly fixes the `userData` directory to `localminidrama-desktop` [desktop/main.js:6-7]() to prevent path drift if the product name changes. It includes a migration helper, `migrateOldUserData` [desktop/main.js:29-38](), which moves data from legacy directory names to the current standard.

### Vendor Lock and Config Sync
To support specialized distributions (e.g., "Company Edition"), the application implements a `vendor_lock` synchronization mechanism. On every startup, it reads the `vendor_lock` section from the bundled `config.yaml` and overwrites the corresponding section in the user's local configuration [desktop/main.js:84-98](). This ensures that specific AI provider restrictions or defaults remain enforced even after user updates.

### Binary Asset Management (FFmpeg)
Since the production pipeline relies heavily on FFmpeg for video merging and post-processing, the Electron wrapper handles the extraction of these binaries.
*   **Source**: Binaries are bundled via `extraResources` in the build config [desktop/package.json:67-70]().
*   **Extraction**: The `ensureFfmpeg` function [desktop/main.js:106-147]() copies `ffmpeg` and `ffprobe` to the `userData/backend/tools/ffmpeg/` directory on the first run, setting appropriate execution permissions on macOS/Linux.

## Distribution and Packaging

The application uses `electron-builder` to produce installers and portable binaries.

| Target | Command | Output Artifact |
| :--- | :--- | :--- |
| **Windows (Standard)** | `npm run dist` | NSIS Installer (.exe) |
| **Windows (Portable)** | `npm run dist` | Single-file executable (.exe) |
| **macOS** | `npm run dist:mac` | DMG (Intel/Silicon) |
| **China Optimized** | `npm run dist:cn` | Uses `npmmirror` for binary downloads |

**Build Configuration Summary**
```mermaid
graph TD
    subgraph "Build Process"
        PB["prepare-backend"] --> CB["copy-backend.js"]
        BF["build:front"] --> CF["copy-front.js"]
        CB --> EB["electron-builder"]
        CF --> EB
    end

    subgraph "Output (release/)"
        EB --> NSIS["NSIS Installer"]
        EB --> Port["Portable EXE"]
        EB --> ASAR["app.asar (Unpacked: better-sqlite3, sharp)"]
    end

    subgraph "External Resources"
        FF["FFmpeg Binaries"] --> EB
        EX["Example Drama"] --> EB
    end
```
**Sources:** [desktop/package.json:38-81](), [desktop/README.md:69-82]()

## Child Pages

For more granular technical details on the Electron implementation, refer to the following child pages:

*   **[Electron Main Process and Lifecycle](#6.1)**: Detailed analysis of `main.js`, environment variable injection, error handling, and the backend startup logic.
*   **[Build and Distribution](#6.2)**: Comprehensive guide to the build pipeline, `asarUnpack` for native modules (`better-sqlite3`, `sharp`), and platform-specific packaging scripts.

---

# Page: Electron Main Process and Lifecycle

# Electron Main Process and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/07_add_scenes_image_columns.sql
- backend-node/src/utils/ffmpegPath.js
- backend-node/tools/ffmpeg/.gitkeep
- backend-node/tools/ffmpeg/README.md
- backend-node/tools/ffmpeg/ffmpeg.exe
- desktop/main.js
- desktop/package.json
- desktop/scripts/initial-migrations/07_add_scenes_image_columns.sql
- docs/changelog.md

</details>



The Electron main process serves as the orchestrator for the LocalMiniDrama desktop application. It is responsible for managing the application lifecycle, initializing the Node.js backend, arbitrating network ports, ensuring the availability of binary dependencies like FFmpeg, and managing the user data directory structure.

## Application Startup Sequence

The startup sequence is designed to be idempotent and resilient, ensuring that the backend is fully operational before the frontend window is presented to the user.

1.  **Path Initialization**: Fixes the `userData` directory to a specific path to prevent drift between development and production modes [desktop/main.js:6-7]().
2.  **Logging & Error Handling**: Attaches global handlers for `uncaughtException` and `unhandledRejection` to log fatal errors to `main-startup.log` [desktop/main.js:9-24]().
3.  **Data Migration**: Checks for legacy data paths and migrates them to the new unified structure [desktop/main.js:29-38]().
4.  **Backend Preparation**: Determines the module path for the backend based on the execution environment (packaged vs. dev) [desktop/main.js:47-56]().
5.  **Environment Setup**: Ensures the existence of `configs`, `data`, and `logs` directories within the user's data folder [desktop/main.js:65-76]().
6.  **Dependency Verification**: Checks for and extracts bundled FFmpeg binaries if they are missing from the user data directory [desktop/main.js:106-147]().
7.  **Port Arbitration**: Finds an available TCP port for the Express server [desktop/main.js:160-176]().
8.  **Backend Bootstrapping**: Starts the Node.js backend using the identified port and environment variables [desktop/main.js:207-224]().
9.  **Window Creation**: Initializes the `BrowserWindow` and loads the frontend assets via the local backend server [desktop/main.js:178-203]().

### Startup Flow Diagram

The following diagram illustrates the transition from the Electron entry point to the operational state.

**Main Process Boot Sequence**
```mermaid
graph TD
    Start["app.on('ready')"] --> PathInit["Set userData Path"]
    PathInit --> Migrate["migrateOldUserData()"]
    Migrate --> LogInit["writeMainLog() Start"]
    LogInit --> FindPort["findFreePort(5679)"]
    FindPort --> EnsureDir["ensureBackendCwd()"]
    EnsureDir --> Ffmpeg["ensureFfmpeg()"]
    Ffmpeg --> StartBack["startBackend(port)"]
    StartBack --> WinInit["createWindow(port)"]
    WinInit --> Ready["win.once('ready-to-show')"]
```
Sources: [desktop/main.js:6-203](), [desktop/main.js:207-224]()

## Port Arbitration and Backend Integration

LocalMiniDrama uses a dynamic port selection strategy to avoid conflicts with other local services. The `findFreePort` function attempts to bind to the `DEFAULT_PORT` (5679) but falls back to an OS-assigned random port if the primary is occupied [desktop/main.js:42](), [desktop/main.js:160-176]().

### Backend Execution Modes
The main process identifies where the backend code resides using `getBackendModulePath()`:
*   **Packaged Mode**: Uses the `backend-app` directory bundled within the Electron app [desktop/main.js:48]().
*   **Development Mode**: Resolves to `backend-node` to allow hot-reloading of backend logic during development [desktop/main.js:55]().

The backend is started by requiring the `app.js` entry point from the backend module. Key environment variables are injected during this call:
*   `PORT`: The arbitrated port for the Express server.
*   `NODE_ENV`: Set to `production` when packaged.
*   `BACKEND_CWD`: Set to the user's data directory [desktop/main.js:207-224]().

Sources: [desktop/main.js:42-63](), [desktop/main.js:160-176](), [desktop/main.js:207-224]()

## User Data and Configuration Management

The application strictly separates the read-only application binaries from the writable user data.

### Directory Structure
The `userData` directory (typically `%AppData%/localminidrama-desktop`) is organized as follows:
*   `backend/configs/`: Contains `config.yaml`.
*   `backend/data/`: SQLite databases and uploaded/generated assets.
*   `backend/logs/`: Backend service logs.
*   `backend/tools/ffmpeg/`: Local FFmpeg and FFprobe binaries.

### Vendor Lock Synchronization
To ensure that enterprise or custom distribution settings are respected, the main process performs a "Vendor Lock Sync" on every startup. It reads the `vendor_lock` section from the bundled `config.yaml` and overwrites the corresponding section in the user's active `config.yaml` [desktop/main.js:84-98]().

### FFmpeg Management
The `ensureFfmpeg()` function handles the automatic extraction of FFmpeg from the Electron `extraResources` path to the `userData` directory [desktop/main.js:106-147](). This allows the backend to find the binaries without requiring the user to set system environment variables [backend-node/src/utils/ffmpegPath.js:2-9]().

**Entity Association: Data and Binaries**
```mermaid
graph LR
    subgraph "App Bundle (Read-Only)"
        Pkg["package.json"]
        Main["main.js"]
        BndCfg["bundled config.yaml"]
        BndFF["bundled ffmpeg"]
    end

    subgraph "User Data (Writable)"
        UserCfg["user config.yaml"]
        UserDB["local.db"]
        UserFF["userData/backend/tools/ffmpeg/"]
    end

    Main -- "ensureFfmpeg()" --> UserFF
    Main -- "sync vendor_lock" --> UserCfg
    BndCfg -- "Initial Copy" --> UserCfg
    BndFF -- "Auto-Extract" --> UserFF
```
Sources: [desktop/main.js:65-98](), [desktop/main.js:106-147](), [backend-node/src/utils/ffmpegPath.js:25-39]()

## Lifecycle and Error Handling

The main process manages the global state of the application through Electron's `app` events.

| Event | Action |
| :--- | :--- |
| `uncaughtException` | Logs stack trace to `main-startup.log` and prevents silent crashes [desktop/main.js:18-20](). |
| `unhandledRejection` | Captures failed Promises in the main process [desktop/main.js:21-24](). |
| `window-all-closed` | Standard Electron behavior: quits the app on Windows/Linux [desktop/main.js:235-238](). |
| `ready-to-show` | Only shows the `BrowserWindow` once the content has rendered to prevent white-flash [desktop/main.js:186-189](). |
| `did-fail-load` | Logs network or server errors if the frontend fails to reach the internal backend [desktop/main.js:197-199](). |

Sources: [desktop/main.js:18-24](), [desktop/main.js:186-203](), [desktop/main.js:235-238]()

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- desktop/dist-cn.bat
- desktop/dist-mac.sh
- desktop/electron-builder-mac-lite.json
- desktop/electron-builder-mac.json
- desktop/main.js
- desktop/package.json
- desktop/scripts/dist-cn.js
- docs/changelog.md

</details>



The LocalMiniDrama build system is designed to package a complex three-tier architecture (Electron, Node.js/Express, and Vue 3) into a single, user-friendly executable or installer. It manages native binary compilation for modules like `better-sqlite3` and `sharp`, bundles static assets, and includes external tools like FFmpeg for video processing.

## 1. Build Pipeline Architecture

The build process follows a specific sequence to ensure all dependencies and assets are correctly synchronized before the final packaging by `electron-builder`.

### 1.1 Pre-processing and Asset Synchronization
Before Electron can package the application, the backend and frontend assets must be prepared:
*   **`copy-backend`**: Copies the Express backend code from `backend-node/` into `desktop/backend-app/` [desktop/package.json:19]().
*   **`build:front`**: Triggers the Vite build in the `frontweb/` directory [desktop/package.json:12]().
*   **`copy-front`**: Moves the resulting `dist` folder into a temporary location (`frontweb-dist`) within the desktop directory for inclusion in the app resources [desktop/package.json:13]().

### 1.2 Native Module Rebuilding
Because the desktop app uses native C++ modules, they must be compiled against the specific Electron ABI (Application Binary Interface) rather than the system Node.js ABI.
*   **`rebuild:backend-native`**: Uses `electron-rebuild` to target `better-sqlite3` within the backend context [desktop/package.json:11]().
*   **`postinstall`**: Automatically triggers the rebuild process after dependencies are installed to ensure the development environment is ready [desktop/package.json:18]().

### Build Flow Diagram
The following diagram illustrates the dependency flow from source code to final distribution artifacts.

"Build Process Orchestration"
```mermaid
graph TD
    subgraph "Source Layers"
        FW["frontweb/ (Vue 3)"]
        BN["backend-node/ (Express)"]
        DT["desktop/ (Electron)"]
    end

    subgraph "Preparation Scripts"
        CB["scripts/copy-backend.js"]
        CF["scripts/copy-front.js"]
        RB["electron-rebuild"]
    end

    subgraph "Distribution Bundles"
        ASAR["app.asar"]
        EXT["extraResources/"]
    end

    FW -- "npm run build" --> CF
    BN -- "copy to backend-app/" --> CB
    CB -- "provides src/" --> DT
    CF -- "provides frontweb-dist/" --> DT
    RB -- "targets better-sqlite3" --> DT
    
    DT -- "electron-builder" --> ASAR
    DT -- "copy external tools" --> EXT
    
    ASAR --> EXE["Windows EXE / Portable"]
    EXT --> EXE
    ASAR --> DMG["macOS DMG"]
    EXT --> DMG
```
Sources: [desktop/package.json:8-20](), [desktop/main.js:47-56]()

---

## 2. Electron-Builder Configuration

The project uses `electron-builder` for multi-platform packaging. Configuration is defined primarily in `desktop/package.json` for Windows and specialized JSON files for macOS.

### 2.1 ASAR and Unpacking
To ensure performance and compatibility with native binaries, specific modules are excluded from the ASAR archive:
*   **`asarUnpack`**: Native modules `better-sqlite3` and `sharp` are unpacked to the file system because they contain `.node` binaries that cannot be executed directly from within a compressed ASAR [desktop/package.json:51-54]().

### 2.2 Extra Resources
External assets that are not part of the JavaScript bundle are managed via `extraResources`. These are placed in the `process.resourcesPath` of the packaged app:
*   **Frontend**: The `frontweb-dist` is mapped to `frontweb/dist` [desktop/package.json:56-60]().
*   **FFmpeg**: Platform-specific FFmpeg binaries are bundled to ensure video merging and TTS functions work out-of-the-box [desktop/package.json:67-70]().
*   **Example Data**: Initial drama templates are included for new users [desktop/package.json:62-65]().

### 2.3 Windows Targets
The Windows build produces two formats:
1.  **NSIS**: A standard installer that allows users to choose installation directories [desktop/package.json:77-80]().
2.  **Portable**: A single `.exe` that runs without installation [desktop/package.json:73]().

### Code Entity Association: Build Configuration
| Configuration Key | Code Entity / Path | Purpose |
|:---|:---|:---|
| `asarUnpack` | `node_modules/better-sqlite3` | Native SQLite driver [desktop/package.json:52]() |
| `asarUnpack` | `node_modules/sharp` | Native image processing [desktop/package.json:53]() |
| `extraResources` | `../backend-node/tools/ffmpeg` | Video processing binaries [desktop/package.json:67]() |
| `extraResources` | `frontweb-dist` | Built Vue 3 application [desktop/package.json:57]() |

Sources: [desktop/package.json:38-81]()

---

## 3. Distribution Commands and Scripts

The project provides specialized scripts to handle regional network constraints and multi-edition releases.

### 3.1 Regional Optimization (China)
Due to network speeds, the `dist:cn` command and `scripts/dist-cn.js` set environment variables to use domestic mirrors for Electron binaries:
*   `ELECTRON_MIRROR`: `https://npmmirror.com/mirrors/electron/` [desktop/scripts/dist-cn.js:1]().
*   `ELECTRON_BUILDER_BINARIES_MIRROR`: `https://cdn.npmmirror.com/binaries/electron-builder-binaries/` [desktop/scripts/dist-cn.js:2]().

### 3.2 Edition Management (Full vs. Lite)
The build scripts generate two editions of the software:
1.  **Full Edition**: Includes `example_drama` assets for a complete first-run experience [desktop/scripts/dist-cn.js:11]().
2.  **Lite Edition**: Uses `electron-builder-lite.json` (or `electron-builder-mac-lite.json`) to exclude example assets, reducing download size [desktop/scripts/dist-cn.js:23-31]().

### 3.3 macOS Packaging
The `dist-mac.sh` script handles the macOS-specific workflow:
*   Disables code signing via `CSC_IDENTITY_AUTO_DISCOVERY=false` for community builds [desktop/dist-mac.sh:13]().
*   Targets both `x64` (Intel) and `arm64` (Apple Silicon) architectures [desktop/electron-builder-mac.json:36]().
*   Uses `electron-builder-mac.json` to define the `.dmg` structure and category [desktop/electron-builder-mac.json:34-41]().

"Distribution Command Flow"
```mermaid
graph LR
    subgraph "Developer Commands"
        DCN["npm run dist:cn"]
        DMAC["npm run dist:mac"]
        DSTD["npm run dist"]
    end

    subgraph "Execution Logic"
        SCN["scripts/dist-cn.js"]
        SMAC["dist-mac.sh"]
    end

    DCN --> SCN
    DMAC --> SMAC
    
    SCN -- "Step 1" --> EB_FULL["electron-builder (Full)"]
    SCN -- "Step 2" --> EB_LITE["electron-builder --config lite.json"]
    
    SMAC -- "Arch: x64/arm64" --> EB_MAC["electron-builder --mac"]
```
Sources: [desktop/package.json:15-17](), [desktop/scripts/dist-cn.js:9-35](), [desktop/dist-mac.sh:20-42]()

---

## 4. Resource Initialization on First Run

When the packaged application is first launched, the `main.js` process performs several "hydration" steps to move resources from the read-only installation directory to the writable `userData` directory.

### 4.1 FFmpeg Extraction
The function `ensureFfmpeg(backendCwd)` checks if FFmpeg exists in the user's data directory. If not, it copies the binaries from `process.resourcesPath` (where `electron-builder` placed them) to `userData/backend/tools/ffmpeg/` [desktop/main.js:106-147]().

### 4.2 Configuration Sync and Vendor Lock
To maintain consistency across updates:
1.  **Initial Copy**: The `config.yaml` is copied from the package to `userData` on the first run [desktop/main.js:78-82]().
2.  **Vendor Lock Sync**: On *every* startup, the `vendor_lock` section of the bundled configuration is forced into the user's `config.yaml`. This ensures that if a distributor locks the application to a specific AI provider, the user cannot accidentally override it via manual config edits [desktop/main.js:86-98]().

### 4.3 CI/CD Integration
The project includes a GitHub Actions workflow (`.github/workflows/release.yml`) that automates the Windows build process:
*   Triggers on version tags (`v*.*.*`) [.github/workflows/release.yml:3-6]().
*   Sets up Node.js and Python (required for native module compilation) [.github/workflows/release.yml:20-30]().
*   Runs the full sequence: `npm ci` -> `npm run build` -> `copy-front` -> `copy-backend` -> `electron-builder` [.github/workflows/release.yml:32-65]().
*   Uploads the resulting `.exe` files to a GitHub Release draft [.github/workflows/release.yml:74-82]().

Sources: [desktop/main.js:65-147](), [.github/workflows/release.yml:1-82]()

---

# Page: OpenClaw Skill Integration

# OpenClaw Skill Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- openclaw-skill/README.md
- openclaw-skill/SKILL.md
- openclaw-skill/skill.json
- openclaw-skill/tools.json

</details>



The `openclaw-skill/` directory provides a natural-language control interface for LocalMiniDrama via the **OpenClaw (小龙虾)** agent framework. This integration allows users to manage the entire short-drama production pipeline—from scriptwriting to final video merging—using conversational commands instead of the graphical user interface.

### Overview of Integration
The OpenClaw skill acts as a bridge between the user's intent (e.g., "Create a martial arts drama about a young hero") and the LocalMiniDrama backend API. It leverages a manifest-driven approach to define triggers, configuration, and tool requirements.

### Skill Components
The integration consists of four primary files:
*   **`SKILL.md`**: The core logic file containing YAML frontmatter for metadata and a comprehensive guide for the LLM on how to call backend APIs [openclaw-skill/SKILL.md:1-25]().
*   **`skill.json`**: The manifest file that registers the skill name, version, and required configuration items within the OpenClaw environment [openclaw-skill/skill.json:1-27]().
*   **`tools.json`**: Defines the functional capabilities available to the agent, specifically `http` for API communication and `memory` for context retention [openclaw-skill/tools.json:1-13]().
*   **`README.md`**: Installation and configuration instructions for developers [openclaw-skill/README.md:1-49]().

### Natural Language to Code Mapping

The following diagram illustrates how natural language triggers are mapped to specific backend service categories and code entities.

**Trigger to Service Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        T1["'帮我写剧本' (Write a script)"]
        T2["'生成角色' (Generate characters)"]
        T3["'批量出图' (Batch generate images)"]
        T4["'合成视频' (Merge video)"]
    end

    subgraph "Code Entity Space (Backend API)"
        API_STORY["/api/v1/generation/story"]
        API_CHAR["/api/v1/generation/characters"]
        API_IMG["/api/v1/storyboards/batch-generate-images"]
        API_MERGE["/api/v1/episodes/:id/merge"]
    end

    T1 --> API_STORY
    T2 --> API_CHAR
    T3 --> API_IMG
    T4 --> API_MERGE
```
Sources: [openclaw-skill/SKILL.md:5-5](), [openclaw-skill/SKILL.md:83-104](), [openclaw-skill/SKILL.md:172-177](), [openclaw-skill/SKILL.md:383-388]()

### Context and Tooling Architecture

The skill utilizes a stateful execution model. It uses the `memory` tool to track the current project (`drama_id`) and episode (`episode_id`), ensuring the user doesn't have to repeat IDs in every command.

**Agent Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant OpenClawAgent
    participant MemoryTool as "tools.json: memory"
    participant HTTPTool as "tools.json: http"
    participant Backend as "Express API"

    User->>OpenClawAgent: "Continue producing this episode"
    OpenClawAgent->>MemoryTool: get("local_drama_drama_id")
    MemoryTool-->>OpenClawAgent: Returns drama_id
    OpenClawAgent->>HTTPTool: POST /api/v1/episodes/:id/storyboards
    HTTPTool->>Backend: Trigger Storyboard Generation
    Backend-->>OpenClawAgent: Returns task_id
    OpenClawAgent->>User: "I've started generating storyboards for you."
```
Sources: [openclaw-skill/tools.json:1-11](), [openclaw-skill/SKILL.md:20-22]()

### Configuration Parameters
The skill requires specific configuration to communicate with the LocalMiniDrama instance:
*   **`base_url`**: The endpoint of the Node.js backend (default: `http://localhost:5679`) [openclaw-skill/skill.json:10-14]().
*   **`default_aspect_ratio`**: Default ratio for generated assets (e.g., `16:9`, `9:16`) [openclaw-skill/skill.json:15-19]().
*   **`default_video_duration`**: Default length for video clips (default: 5 seconds) [openclaw-skill/skill.json:20-24]().

### API Coverage and Capabilities
The skill provides 100% coverage for the core production pipeline, including:
1.  **Project Management**: CRUD operations for Dramas and Episodes [openclaw-skill/README.md:71-71]().
2.  **Asset Extraction**: AI-driven extraction of characters, scenes, and props from scripts [openclaw-skill/README.md:73-75]().
3.  **Generation**: Support for streaming script generation, image batching, and video polling [openclaw-skill/README.md:72-79]().
4.  **System Utilities**: Management of AI API keys, project export/import, and novel-to-script conversion [openclaw-skill/README.md:80-86]().

For detailed command lists, polling strategies, and installation methods, see **[Skill Configuration and API Coverage](#7.1)**.

Sources: [openclaw-skill/SKILL.md:1-25](), [openclaw-skill/skill.json:1-27](), [openclaw-skill/tools.json:1-13](), [openclaw-skill/README.md:67-87]()

---

# Page: Skill Configuration and API Coverage

# Skill Configuration and API Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/src/routes/aiConfig.js
- backend-node/src/services/modelArkAssetProxyService.js
- frontweb/src/api/ai.js
- frontweb/src/components/Sd2AssetManagement.vue
- openclaw-skill/README.md
- openclaw-skill/SKILL.md
- openclaw-skill/skill.json
- openclaw-skill/tools.json

</details>



The OpenClaw skill integration provides a natural language interface to the LocalMiniDrama backend. It allows users to control the entire short-drama production pipeline—from script generation to final video assembly—using conversational agents. This integration maps natural language intents to specific RESTful API calls defined in the backend services.

## Skill Configuration (SKILL.md)

The skill is defined using a YAML frontmatter in `SKILL.md`, which specifies the manifest, configuration schema, and required tools.

### Metadata and Triggers
The skill identifies itself as `local-mini-drama` and utilizes a broad set of trigger words to capture user intent related to drama creation, asset management, and configuration.

| Field | Description |
|:---|:---|
| `name` | `local-mini-drama` [openclaw-skill/SKILL.md:2]() |
| `version` | `1.1.0` [openclaw-skill/SKILL.md:3]() |
| `trigger` | Includes "生成短剧", "创建短剧", "生成分镜", "AI配置", etc. [openclaw-skill/SKILL.md:5]() |
| `tools` | `http` (for API calls), `memory` (for context retention) [openclaw-skill/SKILL.md:19]() |

### Configurable Parameters
Users can configure the skill behavior through the OpenClaw CLI or configuration files:
*   **`base_url`**: The endpoint for the LocalMiniDrama backend (default: `http://localhost:5679`) [openclaw-skill/SKILL.md:7-10]().
*   **`default_aspect_ratio`**: Default frame ratio (e.g., `16:9`, `9:16`) [openclaw-skill/SKILL.md:11-14]().
*   **`default_video_duration`**: Default length for generated video clips (default: 5s) [openclaw-skill/SKILL.md:15-18]().

**Sources:** [openclaw-skill/SKILL.md:1-25](), [openclaw-skill/skill.json:1-27]()

---

## API Coverage and Command Mapping

The skill covers the full breadth of the `v1` API. Most operations follow a pattern where the Agent identifies a `drama_id` or `episode_id` from the `memory` tool and executes an `http` request.

### 1. Drama and Script Management
| Action | Method | Endpoint | Description |
|:---|:---|:---|:---|
| List Dramas | `GET` | `/api/v1/dramas` | Retrieve projects with pagination [openclaw-skill/SKILL.md:57]() |
| Create Drama | `POST` | `/api/v1/dramas` | Initialize a new project with title and style [openclaw-skill/SKILL.md:63]() |
| Generate Story | `POST` | `/api/v1/generation/story/stream` | SSE stream for real-time script generation [openclaw-skill/SKILL.md:83]() |
| Save Episodes | `PUT` | `/api/v1/dramas/{id}/episodes` | Bulk save generated scripts into episodes [openclaw-skill/SKILL.md:116]() |

### 2. Asset Generation (Characters, Scenes, Props)
The skill supports both manual management and AI-driven extraction from scripts.
*   **Extraction**: `POST /api/v1/generation/characters` triggers an asynchronous task to parse characters from the drama script [openclaw-skill/SKILL.md:172]().
*   **Visuals**: `POST /api/v1/characters/{id}/generate-four-view-image` generates reference sheets for consistent character identity [openclaw-skill/SKILL.md:206]().
*   **Libraries**: Global libraries are accessible via `/api/v1/character-library`, `/api/v1/scene-library`, and `/api/v1/prop-library` [openclaw-skill/SKILL.md:221,248,275]().

### 3. Storyboard and Media Production
*   **Storyboard Generation**: `POST /api/v1/episodes/{id}/storyboards` creates shots based on the script [openclaw-skill/SKILL.md:287]().
*   **Batch Operations**: Supports `batch-infer-params` for camera movement and `polish-prompt` for AI refinement [openclaw-skill/SKILL.md:335,346]().
*   **Polling Strategy**: For image and video generation, the skill uses the `task_id` returned by the initial request to poll `GET /api/v1/tasks/{task_id}` until the status is `completed` or `failed` [openclaw-skill/SKILL.md:179,299]().

**Sources:** [openclaw-skill/SKILL.md:46-350](), [openclaw-skill/README.md:67-86]()

---

## AI Configuration Management

A critical component of the skill is managing the underlying AI service providers. The backend provides a robust routing and proxy system for different vendors.

### Logic Flow: Natural Language to AI Config
The following diagram illustrates how a natural language request to "configure Tongyi" moves through the system.

**AI Configuration Flow**
```mermaid
graph TD
    User["User Intent: 'Configure Tongyi'"] --> Agent["OpenClaw Agent"]
    Agent --> ToolHTTP["Tool: http.post('/api/v1/ai-configs')"]
    ToolHTTP --> ExpressRouter["backend-node/src/routes/aiConfig.js:create"]
    ExpressRouter --> ConfigService["backend-node/src/services/aiConfigService.js:createConfig"]
    ConfigService --> DB[("SQLite: ai_service_configs")]
    
    subgraph "Specialized Proxies"
        ConfigService -.-> ModelArkProxy["modelArkAssetProxyService.js"]
        ConfigService -.-> JimengProxy["jimengMaterialHubService.js"]
    end
```

### Advanced Vendor Integrations
The backend includes specialized proxy services to handle complex authentication for high-end providers:
*   **ModelArk (BytePlus/Volcengine)**: Uses `Signer` from `@volcengine/openapi` to perform AK/SK signing for control-plane operations like `CreateAssetGroup` [backend-node/src/services/modelArkAssetProxyService.js:4-17](). It supports different path modes: `open_api_query`, `asset_subpath`, and `flat` [backend-node/src/services/modelArkAssetProxyService.js:76-81]().
*   **Jimeng 2.0**: Provides a dedicated endpoint `/api/v1/ai-configs/jimeng2-list-assets` to fetch certified materials from the material hub [backend-node/src/routes/aiConfig.js:166-183]().

**Sources:** [backend-node/src/routes/aiConfig.js:28-51,131-163](), [backend-node/src/services/modelArkAssetProxyService.js:1-105](), [frontweb/src/api/ai.js:3-36]()

---

## Data Flow: Storyboard Generation

The transition from a text script to a visual storyboard involves several code entities interacting via the API.

**Storyboard Pipeline Entity Mapping**
```mermaid
sequenceDiagram
    participant U as User (Natural Language)
    participant S as OpenClaw Skill (SKILL.md)
    participant R as Express Route (episode.js)
    participant GS as StoryboardGenerationService
    participant AC as AI Client (aiClient.js)

    U->>S: "Generate storyboards for Ep 1"
    S->>R: POST /api/v1/episodes/{id}/storyboards
    R->>GS: generate(episode_id, options)
    GS->>AC: callTextApi(prompt, scene_key='storyboard')
    AC-->>GS: JSON Response (Shots)
    GS->>GS: saveToDatabase()
    GS-->>R: task_id
    R-->>S: { "task_id": "..." }
    S->>U: "Started generating storyboards. I'll monitor progress."
```

### Key Implementation Details
1.  **Vendor Lock Mode**: If `vendor_lock` is enabled in `config.yaml`, the skill is restricted from creating or deleting AI configs, only allowing updates to API keys [backend-node/src/routes/aiConfig.js:30,60,76]().
2.  **Bulk Updates**: The `bulkUpdateKey` function allows updating the API key across all configured services simultaneously, which is useful for rotating keys in managed environments [backend-node/src/routes/aiConfig.js:87-103]().
3.  **Path Normalization**: The `modelArkAssetProxyService` automatically appends `/api/v3` to Volcengine URLs if missing to ensure IAM policies and ProjectNames resolve correctly [backend-node/src/services/modelArkAssetProxyService.js:29-49]().

**Sources:** [backend-node/src/routes/aiConfig.js:87-103](), [backend-node/src/services/modelArkAssetProxyService.js:29-49](), [openclaw-skill/SKILL.md:285-300]()

---

## Installation Methods

The skill can be installed into an OpenClaw environment using two methods:

### Local Installation
Copy the `openclaw-skill` directory into the OpenClaw workspace:
```bash
cp -r ./openclaw-skill ~/.openclaw/workspace/skills/local-mini-drama
```
[openclaw-skill/README.md:11-16]()

### Configuration via CLI
After installation, the `base_url` must be set, especially for remote or proxied backends:
```bash
openclaw skill config local-mini-drama --set base_url=http://your-ip:5679
```
[openclaw-skill/README.md:26-30]()

**Sources:** [openclaw-skill/README.md:9-48]()

---

# Page: Contributing and Community

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.md
- .github/PULL_REQUEST_TEMPLATE.md
- AGENTS.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- LICENSE
- SECURITY.md

</details>



The **LocalMiniDrama** community is built around an open-source, AI-powered local short drama creation tool. This page outlines the standards for participation, the structured workflow for contributing code or reporting issues, and the safety policies governing the project. As a three-tier application (Electron, Node.js, and Vue 3), the project relies on a standardized contribution process to maintain its unified repository structure.

For technical details on the local development environment and test suites, see [Development Workflow and Testing](#8.1).

## Community Standards and Conduct

The project adheres to a strict code of conduct to ensure a welcoming environment for all participants.

*   **Pledge**: The community commits to a harassment-free experience regardless of age, disability, ethnicity, gender identity, or experience level [CODE_OF_CONDUCT.md:3-8]().
*   **Standards**: Positive behaviors include using inclusive language and gracefully accepting constructive criticism [CODE_OF_CONDUCT.md:11-20](). Unacceptable behaviors, such as trolling or personal attacks, are subject to enforcement by project maintainers [CODE_OF_CONDUCT.md:21-34]().
*   **Reporting**: Violations should be reported privately via the contact information provided in the project README [CODE_OF_CONDUCT.md:38-42]().

**Sources:** [CODE_OF_CONDUCT.md:1-49]()

## Reporting Issues and Feedback

Feedback is managed through GitHub Issues using specific templates to ensure all necessary technical context is captured.

### Bug Reports
Users reporting bugs are encouraged to provide:
*   Clear reproduction steps [ .github/ISSUE_TEMPLATE/bug_report.md:13-16]().
*   Environment details (Software version, OS, and whether running via EXE or dev mode) [ .github/ISSUE_TEMPLATE/bug_report.md:30-37]().
*   Error logs, which can be copied directly from the application interface [ .github/ISSUE_TEMPLATE/bug_report.md:38-42]().

### Feature Requests
Feature suggestions should describe the specific use case to help maintainers evaluate priority [CONTRIBUTING.md:36-41]().

**Sources:** [CONTRIBUTING.md:28-41](), [.github/ISSUE_TEMPLATE/bug_report.md:1-47]()

## Contribution Workflow

The project follows a standard Fork-and-Pull Request (PR) model. Because the codebase uses a single repository for three sub-projects (`desktop/`, `backend-node/`, and `frontweb/`), specific conventions apply.

### Development Process
1.  **Fork and Branch**: Create a feature or bugfix branch from `main` [CONTRIBUTING.md:49-56]().
2.  **Implementation**: Follow the established code style (Vanilla JavaScript, Vue 3 Composition API) [CONTRIBUTING.md:118-124]().
3.  **Testing**: Verify changes in both dev mode and, if possible, as a packaged EXE [ .github/PULL_REQUEST_TEMPLATE.md:24-31]().
4.  **Submission**: Open a PR using the provided template, linking any related issues [ .github/PULL_REQUEST_TEMPLATE.md:1-23]().

### Commit Convention
The project follows [Conventional Commits](https://www.conventionalcommits.org/):
| Type | Description |
| :--- | :--- |
| `feat` | New features (e.g., batch storyboard generation) |
| `fix` | Bug fixes (e.g., ZIP export issues) |
| `docs` | Documentation updates |
| `refactor` | Code changes that neither fix a bug nor add a feature |
| `chore` | Build process or auxiliary tool changes |

**Sources:** [CONTRIBUTING.md:44-73](), [CONTRIBUTING.md:128-156](), [.github/PULL_REQUEST_TEMPLATE.md:1-43]()

## Security Policy

LocalMiniDrama is a **local-first** application. User data and AI API keys are stored locally and are not transmitted to third-party servers except for the direct AI provider requests [SECURITY.md:35-41]().

*   **Vulnerability Reporting**: Do **not** report security vulnerabilities via public issues. Use the GitHub Security Advisory tool or private contact methods [SECURITY.md:15-24]().
*   **Supported Versions**: Security fixes are provided only for the latest release [SECURITY.md:8-12]().

**Sources:** [SECURITY.md:1-42]()

## Code Entity Mapping

The following diagrams illustrate how community-facing contribution guidelines relate to the underlying codebase structure and development scripts.

### Contribution Pipeline to Code Structure
This diagram maps the contribution types to the specific directories they impact within the three-tier architecture.

```mermaid
graph TD
    subgraph "Natural Language Space (Contribution)"
        A["Feature Request / Bug Fix"]
        B["UI/UX Improvement"]
        C["System Packaging"]
    end

    subgraph "Code Entity Space"
        A --> D["backend-node/"]
        B --> E["frontweb/"]
        C --> F["desktop/"]
        
        D --> D1["backend-node/routes/"]
        D --> D2["backend-node/services/"]
        E --> E1["frontweb/src/components/"]
        E --> E2["frontweb/src/views/"]
        F --> F1["desktop/main.js"]
    end

    subgraph "Automation & Config"
        G["run_dev.bat"]
        H["config.yaml"]
    end

    D -.-> G
    E -.-> G
    D2 -.-> H
```
**Sources:** [AGENTS.md:7-17](), [CONTRIBUTING.md:80-111](), [CONTRIBUTING.md:118-125]()

### Development Lifecycle Mapping
This diagram shows how the contribution guidelines for testing and setup map to the actual scripts and test runners.

```mermaid
graph LR
    subgraph "Contribution Guideline"
        STEP1["Environment Setup"]
        STEP2["Run Dev Mode"]
        STEP3["Execute Tests"]
    end

    subgraph "Code Entity (Scripts & Files)"
        STEP1 --> S1["npm install"]
        STEP2 --> S2["run_dev.bat"]
        STEP3 --> S3["node --test test/*.test.js"]
    end

    subgraph "Target Entities"
        S2 --> T1["backend-node/ (Port 5679)"]
        S2 --> T2["frontweb/ (Port 3013)"]
        S3 --> T3["backend-node/test/"]
        S3 --> T4["frontweb/test/"]
    end
```
**Sources:** [AGENTS.md:11-26](), [CONTRIBUTING.md:80-103]()

---

## Child Pages
- [Development Workflow and Testing](#8.1) — Detailed guide on setting up the Node.js environment, using the `run_dev` scripts, managing SQLite migrations, and running the built-in test suites.

---

# Page: Development Workflow and Testing

# Development Workflow and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- backend-node/src/services/deepseekConfig.js
- backend-node/test/deepseekConfig.test.js
- backend-node/test/libraryDedup.test.js
- docs/plans/2026-03-09-storyboard-angle-and-quad-grid.md
- docs/plans/2026-03-14-storyboard-image-quality.md
- frontweb/src/components/SceneModelMap.vue
- frontweb/src/utils/modelSelection.js
- frontweb/test/modelSelection.test.js
- run_dev.bat
- run_dev.ps1

</details>



This page documents the development environment setup, the unified entry scripts for developers, the backend test suite, and the strategic design documents guiding the evolution of the AI production pipeline.

## Development Environment Setup

LocalMiniDrama provides one-click scripts to bootstrap the three-tier architecture (Electron, Node.js, and Vue 3) in development mode. These scripts handle port arbitration and environment variable injection.

### One-Click Launch Scripts
The project includes both Batch and PowerShell scripts to launch the backend and frontend concurrently.

*   **`run_dev.bat`**: Primarily used on Windows. It includes a port cleanup routine that checks if port `5679` (often used by previous debug sessions) is listening and kills the associated PID before starting services [run_dev.bat:4-12](). It then launches `npm run dev` in separate command windows for both the backend (`backend-node`) and frontend (`frontweb`) [run_dev.bat:14-18]().
*   **`run_dev.ps1`**: A PowerShell alternative that uses `Start-Process` to open persistent shell windows for both services [run_dev.ps1:4-9]().

### Port Management
*   **Backend**: Defaults to `http://127.0.0.1:3013` [run_dev.bat:20]().
*   **Frontend**: Defaults to `http://127.0.0.1:5173` [run_dev.bat:20]().

### Development Workflow Diagram
The following diagram illustrates the flow from the developer launching the script to the initialization of the service layers.

**Developer Bootstrapping Sequence**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as run_dev.bat
    participant BE as backend-node (3013)
    participant FE as frontweb (5173)
    participant DB as SQLite (local.db)

    Dev->>Script: Execute run_dev.bat
    Script->>Script: findstr ":5679" & taskkill (Cleanup)
    Script->>BE: npm run dev
    Script->>FE: npm run dev
    BE->>DB: migrate() & ensureAllColumns()
    FE->>BE: GET /api/v1/dramas (Initial Load)
    Script->>Dev: Open browser to 127.0.0.1:3013
```
Sources: `[run_dev.bat:1-24]()`, `[run_dev.ps1:1-13]()`

---

## Testing Suite

The backend utilizes the native `node:test` runner for unit and integration testing. Tests focus on critical logic such as AI configuration normalization, model selection, and data deduplication.

### 1. Library Deduplication (`libraryDedup.test.js`)
Ensures that adding assets (Characters, Scenes, Props) to the Material Library or Drama Library is idempotent. It verifies that `source_id` tracking prevents duplicate entries when the same asset is saved multiple times.
*   **Key Functions Tested**: `addCharacterToLibrary`, `addSceneToMaterialLibrary`, `addPropToLibrary` [backend-node/test/libraryDedup.test.js:5-7]().
*   **Logic**: Uses an in-memory SQLite database to simulate transactions [backend-node/test/libraryDedup.test.js:16-108]().

### 2. DeepSeek Configuration (`deepseekConfig.test.js`)
Validates the complex normalization logic required for DeepSeek's official API, specifically handling the transition from legacy models to the V4 architecture.
*   **Logic**: Tests `isDeepSeekOfficialConfig` by provider name or URL [backend-node/test/deepseekConfig.test.js:18-22]().
*   **Model Mapping**: Verifies that `deepseek-chat` maps to `deepseek-v4-flash` with `thinking: disabled`, while `deepseek-reasoner` enables thinking mode [backend-node/test/deepseekConfig.test.js:24-45]().

### 3. Model Selection (`modelSelection.test.js`)
Tests the frontend utility `getSelectableModels` which determines which AI models are available in the UI based on the active service configuration and service type.
*   **Logic**: Ensures that if no specific `config_id` is provided, the system falls back to the `is_default` active configuration [frontweb/test/modelSelection.test.js:25-30]().

**Backend Testing Architecture**
```mermaid
graph TD
    subgraph "Test Runner (node:test)"
        T1["libraryDedup.test.js"]
        T2["deepseekConfig.test.js"]
        T3["modelSelection.test.js"]
    end

    subgraph "Service Layer (Code Entity Space)"
        S1["characterLibraryService.js"]
        S2["deepseekConfig.js"]
        S3["modelSelection.js"]
    end

    T1 -->|Asserts Idempotency| S1
    T2 -->|Validates Normalization| S2
    T3 -->|Verifies Fallback Logic| S3

    S2 -->|Applies| Body["API Request Body"]
    S1 -->|Writes| DB[("better-sqlite3 (Memory)")]
```
Sources: `[backend-node/test/libraryDedup.test.js:1-185]()`, `[backend-node/test/deepseekConfig.test.js:1-65]()`, `[frontweb/test/modelSelection.test.js:1-35]()`

---

## Design Documents and Feature Planning

The `docs/plans/` directory contains technical specifications for complex features. These documents bridge the gap between natural language requirements and code implementation.

### Storyboard Quality Improvement
The plan `2026-03-14-storyboard-image-quality.md` addresses visual consistency issues:
*   **Quad-Grid Reference**: Fixes the "grid-mimicry" bug where AI models would output a 2x2 grid because the reference image was a 2x2 sheet. The solution involves using `splitQuadGridToImages` to extract specific panels (e.g., `quad_panel_1` for characters) as clean references [docs/plans/2026-03-14-storyboard-image-quality.md:38-48]().
*   **Prompt Polishing**: Introduces a P1 task to use a lightweight model (e.g., DeepSeek-V3) to optimize raw storyboard descriptions into image-generation-ready prompts [docs/plans/2026-03-14-storyboard-image-quality.md:65-76]().

### Camera Angles and Quad-Grid Implementation
The plan `2026-03-09-storyboard-angle-and-quad-grid.md` documents the implementation of perspective-driven prompts:
*   **`expandAngleDescription`**: A function in `framePromptService.js` that converts simple tags like "Low Angle" into descriptive perspective instructions for the AI [docs/plans/2026-03-09-storyboard-angle-and-quad-grid.md:25-47]().
*   **`buildQuadGridPrompt`**: A service in `imageService.js` that orchestrates the generation of four sequential frame prompts and merges them into a single 2x2 grid generation request [docs/plans/2026-03-09-storyboard-angle-and-quad-grid.md:104-167]().

| Feature Plan | Key Code Entities | Status |
| :--- | :--- | :--- |
| **Storyboard Quality** | `imageService.js`, `imageClient.js`, `splitQuadGridToImages` | Partially Implemented |
| **Camera Angles** | `framePromptService.js`, `expandAngleDescription` | Implemented |
| **Quad-Grid Logic** | `imageService.js`, `buildQuadGridPrompt`, `quad_grid` frame_type | Implemented |
| **Reference Filtering** | `imageService.js` Step 2, `refLabels` alignment | Implemented |

Sources: `[docs/plans/2026-03-14-storyboard-image-quality.md:1-136]()`, `[docs/plans/2026-03-09-storyboard-angle-and-quad-grid.md:1-201]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- backend-node/src/db/migrate.js
- backend-node/src/routes/audio.js
- backend-node/src/routes/drama.js
- backend-node/src/routes/index.js
- backend-node/src/routes/storyboards.js
- backend-node/src/routes/videos.js
- backend-node/src/services/aiConfigService.js
- backend-node/src/services/characterLibraryService.js
- backend-node/src/services/dramaExportService.js
- backend-node/src/services/dramaImportService.js
- backend-node/src/services/episodeStoryboardService.js
- backend-node/src/services/imageClient.js
- backend-node/src/services/imageService.js
- backend-node/src/services/promptI18n.js
- backend-node/src/services/propService.js
- backend-node/src/services/sceneService.js
- backend-node/src/services/ttsService.js
- backend-node/src/services/videoClient.js
- backend-node/src/services/videoMergeService.js
- frontweb/src/api/drama.js
- frontweb/src/components/AIConfigContent.vue
- frontweb/src/views/FilmCreate.vue

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the LocalMiniDrama system.

## 1. Core Domain Concepts

The following terms represent the primary entities and workflows in the AI short-drama production pipeline.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Drama (剧集/项目)** | The top-level project entity containing metadata (title, style, aspect ratio) and multiple episodes. | [backend-node/src/db/migrate.js:101-115]() |
| **Episode (分集)** | A single chapter within a Drama, containing the raw script and a collection of storyboards. | [backend-node/src/db/migrate.js:118-131]() |
| **Storyboard (分镜)** | A single shot or "frame" within an episode. It includes visual descriptions, dialogue, camera settings, and associated media. | [backend-node/src/db/migrate.js:134-173]() |
| **Asset (资产)** | Generic term for **Characters**, **Scenes**, and **Props** extracted from scripts to maintain visual consistency. | [backend-node/src/routes/index.js:19-19]() |
| **Identity Anchor (身份锚点)** | The mechanism of using a fixed character/scene image as a reference for AI generation to ensure visual continuity. | [backend-node/src/services/characterLibraryService.js:45-99]() |

**Sources:** [backend-node/src/db/migrate.js:101-173](), [backend-node/src/routes/index.js:19-19](), [backend-node/src/services/characterLibraryService.js:45-99]()

---

## 2. Technical Jargon & Abbreviations

### AI Configuration & Protocols
*   **API Protocol**: A normalization layer that maps different vendor APIs (DashScope, Volcengine, Kling) to a unified internal request format.
    *   *Pointer*: `resolveVideoProtocol` in [backend-node/src/services/videoClient.js:34-45]()
*   **Vendor Lock (厂商锁定)**: A mode where AI configurations are restricted to administrator-defined settings, typically used in multi-user deployments.
    *   *Pointer*: `vendorLock` check in [frontweb/src/components/AIConfigContent.vue:46-60]()
*   **Scene Key (业务场景键)**: A string identifier (e.g., `storyboard_extraction`, `character_extraction`) used to route prompts to specific AI model mappings.
    *   *Pointer*: [backend-node/src/services/episodeStoryboardService.js:40-40]()

### Generation Modes
*   **Omni Mode (全能模式)**: A video generation protocol (e.g., `kling_omni`, `volcengine_omni`) that supports multiple reference images and a single "universal segment text" instead of split prompts.
    *   *Pointer*: [backend-node/src/services/videoClient.js:178-181]() and [CHANGELOG.md:28-30]()
*   **Quad-Grid (四宫格)**: A technique where one image generation request produces four sub-images (panels) to offer variations for a single storyboard.
    *   *Pointer*: `splitQuadGridToImages` in [backend-node/src/services/imageService.js:72-152]()
*   **Continuity Frame Mode (连贯帧模式)**: A workflow where the last frame of video $N$ is extracted and used as the `first_frame_url` for video $N+1$ to ensure motion smoothness.
    *   *Pointer*: [CHANGELOG.md:67-67]()

**Sources:** [backend-node/src/services/videoClient.js:34-181](), [frontweb/src/components/AIConfigContent.vue:46-60](), [backend-node/src/services/imageService.js:72-152](), [CHANGELOG.md:28-67]()

---

## 3. Data Flow Diagrams

### From Natural Language to Code Entities
This diagram illustrates how a user's story premise is transformed into structured database entities through various services.

**Story Transformation Pipeline**
```mermaid
graph TD
    UserPremise["User Premise (Text)"] -- "storyGenerationService" --> Script["Raw Script Text"]
    Script -- "novelImportService" --> Episodes["episodes Table"]
    Episodes -- "episodeStoryboardService" --> Storyboards["storyboards Table"]
    
    subgraph "Asset Extraction"
        Storyboards -- "characterGenerationService" --> Characters["characters Table"]
        Storyboards -- "sceneService" --> Scenes["scenes Table"]
    end

    Characters -- "characterLibraryService" --> GlobalLib["character_libraries Table"]
```
**Sources:** [backend-node/src/routes/index.js:103-132](), [backend-node/src/services/episodeStoryboardService.js:1-10](), [backend-node/src/services/characterLibraryService.js:101-153]()

### Media Generation Lifecycle
This diagram maps the logical generation steps to the specific code functions and API protocols that handle them.

**Media Request Routing**
```mermaid
graph LR
    subgraph "Frontend: FilmCreate.vue"
        UI_Trigger["One-Click Generate"]
    end

    subgraph "Backend Service Layer"
        UI_Trigger --> IS["imageService.js"]
        UI_Trigger --> VS["videoGenerationService"]
    end

    subgraph "Client Abstraction"
        IS -- "createAndGenerateImage" --> IC["imageClient.js"]
        VS -- "callVideoApi" --> VC["videoClient.js"]
    end

    subgraph "External AI Protocols"
        IC -- "inferProtocol" --> DS["DashScope (Aliyun)"]
        IC -- "inferProtocol" --> VO["Volcengine (ByteDance)"]
        VC -- "resolveVideoProtocol" --> KO["Kling Omni"]
    end
```
**Sources:** [frontweb/src/views/FilmCreate.vue:99-110](), [backend-node/src/services/imageClient.js:91-101](), [backend-node/src/services/videoClient.js:17-28](), [backend-node/src/services/imageService.js:88-98]()

---

## 4. Glossary Table of Code Entities

| Code Symbol | Description | File Path |
|:---|:---|:---|
| `aiClient.generateText` | The primary wrapper for all LLM text requests, handling retries and formatting. | [backend-node/src/services/episodeStoryboardService.js:39-45]() |
| `ensureAllColumns` | Idempotent database migration function that ensures schema consistency on startup. | [backend-node/src/db/migrate.js:99-173]() |
| `PromptEditor` | Frontend component for managing system prompt overrides and i18n settings. | [frontweb/src/components/AIConfigContent.vue:109-113]() |
| `safeParseAIJSON` | Utility to clean and repair JSON strings returned by AI models (handles markdown blocks). | [backend-node/src/services/episodeStoryboardService.js:7-7]() |
| `angle_h / angle_v / angle_s` | Triplets representing Camera Angle (Horizontal, Vertical, Size/Shot-type). | [backend-node/src/db/migrate.js:164-166]() |
| `polished_prompt` | An AI-optimized English prompt derived from raw descriptions for better image quality. | [backend-node/src/db/migrate.js:169-169]() |

**Sources:** [backend-node/src/db/migrate.js:99-173](), [backend-node/src/services/episodeStoryboardService.js:7-45](), [frontweb/src/components/AIConfigContent.vue:109-113]()