<!-- source: DeepWiki mcp.deepwiki.com · repo xuanyustudio/LocalMiniDrama · page 1 Overview · fetched 2026-11-12 -->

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

