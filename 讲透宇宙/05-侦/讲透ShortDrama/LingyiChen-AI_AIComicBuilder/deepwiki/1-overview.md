<!-- source: DeepWiki mcp.deepwiki.com · repo LingyiChen-AI/AIComicBuilder · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- README.md
- docs/v0.2.0-release-article.md
- images/lark-chat.png
- messages/en.json
- messages/ja.json
- messages/ko.json
- next.config.ts
- [src/app/[locale]/layout.tsx](src/app/[locale]/layout.tsx)
- src/proxy.ts

</details>



AI Comic Builder is an AI-powered pipeline designed to transform raw scripts into animated comic videos. It automates the entire creative workflow—from script parsing and character extraction to frame generation and final video assembly—while providing granular control at every stage. [README.md:8-9](), [README.md:138-152]()

The system is built as a **Next.js** application that orchestrates various AI models (text, image, and video) through a unified task queue and provider abstraction layer. [README.md:45-57]()

## Core Workflow

The generation process follows a linear pipeline where each stage enriches the project data. Users can trigger steps individually or use the "Auto-Run" feature to execute the pipeline end-to-end. [messages/en.json:79-80](), [README.md:154-154]()

### Workflow Pipeline
1.  **Script Ingestion**: Upload TXT, DOCX, or PDF files. AI parses the text and identifies story beats. [README.md:26-26](), [docs/v0.2.0-release-article.md:17-23]()
2.  **Character Extraction**: AI extracts characters and generates visual descriptions (Visual IDs). [README.md:30-30](), [docs/v0.2.0-release-article.md:27-31]()
3.  **Character Turnarounds**: Generates four-view reference images (front, side, back, 3/4) to ensure visual consistency. [README.md:31-31](), [messages/en.json:104-104]()
4.  **Shot Splitting**: The script is divided into a professional storyboard with composition and lighting instructions. [README.md:32-32](), [messages/en.json:53-53]()
5.  **Frame Generation**: For each shot, the system generates "First Frame" and "Last Frame" (or Scene Reference Frames) to define motion boundaries. [README.md:33-33](), [messages/en.json:137-140]()
6.  **Video Generation**: AI video models interpolate between frames or follow prompts to create 5-10s clips. [README.md:35-35](), [messages/en.json:55-55]()
7.  **Assembly**: Clips are merged with transitions, burned-in subtitles, and background music. [README.md:36-36](), [messages/en.json:82-82]()

**Sources:** [README.md:138-152](), [docs/v0.2.0-release-article.md:17-48](), [messages/en.json:68-77]()

## System Context: Natural Language to Code Entity

The following diagram illustrates how high-level user actions in "Natural Language Space" map to specific "Code Entity Space" components and API routes.

### User Action Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Parse my script'"]
        B["'Generate character images'"]
        C["'Create the storyboard'"]
        D["'Make the video'"]
    end

    subgraph "Code Entity Space"
        A1["handleScriptParse (Handler)"]
        B1["handleCharacterImage (Handler)"]
        C1["handleShotSplit (Handler)"]
        D1["handleVideoGenerate (Handler)"]
        
        R1["POST /api/projects/[id]/generate"]
        
        T1["TaskType: script-parse"]
        T2["TaskType: character-image"]
        T3["TaskType: shot-split"]
        T4["TaskType: video-generate"]
    end

    A --> R1
    B --> R1
    C --> R1
    D --> R1

    R1 --> T1
    R1 --> T2
    R1 --> T3
    R1 --> T4

    T1 -.-> A1
    T2 -.-> B1
    T3 -.-> C1
    T4 -.-> D1
```
**Sources:** [README.md:159-180](), [messages/en.json:44-55](), [docs/v0.2.0-release-article.md:105-115]()

## Technology Stack

The project utilizes a modern web stack optimized for heavy asynchronous processing and local persistence. [README.md:45-58]()

| Layer | Technologies |
| :--- | :--- |
| **Framework** | Next.js 15 (App Router), React 19 |
| **Styling** | Tailwind CSS 4, Base UI |
| **Database** | SQLite with Drizzle ORM |
| **State** | Zustand (Frontend stores) |
| **i18n** | next-intl (EN, ZH, JA, KO) |
| **AI Text/Image** | OpenAI (GPT/DALL-E), Gemini (Pro/Flash/Imagen), Kling |
| **AI Video** | Seedance, Kling, Veo, WanVideo |
| **Processing** | FFmpeg (fluent-ffmpeg) for video assembly |

**Sources:** [README.md:45-58](), [next.config.ts:1-15](), [src/app/[locale]/layout.tsx:1-31]()

## Codebase Architecture

The application is structured around a centralized generation pipeline that interacts with a SQLite database.

### System Architecture Overview
```mermaid
graph LR
    subgraph "Frontend (src/app/[locale])"
        UI["React Components"]
        Store["Zustand Stores"]
    end

    subgraph "Backend (src/app/api)"
        API["API Routes"]
        Queue["Task Queue (tasks table)"]
    end

    subgraph "Logic (src/lib)"
        Pipe["Pipeline Handlers"]
        Prov["AI Providers"]
        DB["Drizzle Schema"]
    end

    UI --> Store
    Store --> API
    API --> Queue
    Queue --> Pipe
    Pipe --> Prov
    Pipe --> DB
```
**Sources:** [README.md:156-180](), [src/proxy.ts:1-30](), [src/app/[locale]/layout.tsx:49-63]()

## Wiki Navigation

This documentation is organized to help you understand the system from setup to advanced customization.

*   **[Getting Started](#1.1)**: Environment setup, Docker deployment, and database initialization using `pnpm drizzle-kit push`. [README.md:59-101]()
*   **[Application Architecture](#1.2)**: Details on the Next.js structure, i18n routing, and the lifecycle of the task worker. [README.md:156-180]()
*   **Data Model & Database**: Documentation of the SQLite schema (Projects, Episodes, Shots, Assets) and Zustand state management. [README.md:182-189]()
*   **Generation Pipeline**: Deep dives into each stage: Script Import, Character Extraction, Shot Splitting, and Video Generation. [README.md:138-154]()
*   **AI Provider Layer**: How the system abstracts different AI vendors (OpenAI, Gemini, Kling, Seedance) into a unified interface. [README.md:43-43]()
*   **Prompt Engineering**: The slot-based prompt registry that allows for project-level overrides and multilingual generation. [messages/en.json:19-19]()
*   **Frontend UI Components**: Overview of the Storyboard Editor (List/Kanban views) and Project Dashboard. [README.md:190-223]()

**Sources:** [README.md:24-58](), [docs/v0.2.0-release-article.md:1-152]()

---

