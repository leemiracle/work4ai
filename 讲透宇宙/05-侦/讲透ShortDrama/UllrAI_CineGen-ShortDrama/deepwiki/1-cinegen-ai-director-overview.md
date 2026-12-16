<!-- source: DeepWiki mcp.deepwiki.com · repo UllrAI/CineGen-ShortDrama · page 1 CineGen AI Director — Overview · fetched 2026-11-12 -->

# CineGen AI Director — Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_EN.md
- UI.png

</details>



**CineGen AI Director** is a professional productivity suite designed for the production of **AI Motion Comics**, **Webtoons**, and **Video Animatics**. Unlike traditional "stochastic" or "slot-machine" AI video generators, CineGen implements a structured, industrial workflow to ensure visual consistency and directorial control.

The system is built as a high-performance, frontend-only React 19 application that leverages Google’s Gemini 2.5 and Veo models to transform raw narratives into production-ready video assets [README.md:9-14]().

## Core Philosophy: Script-to-Asset-to-Keyframe

The fundamental design of CineGen moves away from simple text-to-video prompting. Instead, it follows a rigorous production pipeline that anchors every generation to a central source of truth [README_EN.md:14-15]().

1.  **Script-to-Asset**: Narratives are first decomposed into structured data. Characters and locations are then "cast" by generating reference assets that serve as visual anchors for all subsequent shots [README.md:27-37]().
2.  **Asset-to-Keyframe**: Instead of generating video blindly, the system generates precise **Keyframes** (Start and End frames). These frames are strictly constrained by the reference assets to maintain character and scene consistency [README.md:18-24]().
3.  **Keyframe-Driven Motion**: Video is generated through interpolation between keyframes or Image-to-Video (I2V) transformation using the `veo-3.1-fast-generate-preview` model [README.md:44-57]().

For a deep dive into these principles, see [Core Concepts and Terminology](#1.2).

## The Four Production Phases

The application orchestrates the creative process through four sequential stages, managed by the `ProjectState.stage` property [README.md:25-50]().

| Phase | Name | Primary Responsibility | Key Code Entities |
| :--- | :--- | :--- | :--- |
| **01** | **Script & Storyboard** | Narrative ingestion and shot breakdown. | `StageScript.tsx`, `parseScriptToData` |
| **02** | **Assets & Casting** | Character design, wardrobe, and scene concepts. | `StageAssets.tsx`, `WardrobeModal.tsx` |
| **03** | **Director Workbench** | Keyframe generation and video synthesis. | `StageDirector.tsx`, `generateVideo` |
| **04** | **Export & Rendering** | Sequence assembly and asset packaging. | `StageExport.tsx`, `SequenceMap.tsx` |

For detailed documentation on each phase, see [Production Pipeline — The Four Phases](#3).

## System Context & AI Integration

CineGen functions as a multi-agent system where different AI models handle specific cognitive or generative tasks. The logic is centralized in the `geminiService.ts` layer.

### Logical to Generative Mapping
The following diagram illustrates how natural language inputs are transformed into code-managed entities via specific AI agents.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Story/Novel Text"]
        B["Visual Descriptions"]
    end

    subgraph "Code Entity Space (types.ts)"
        C["ProjectState.scriptData"]
        D["Character / CharacterVariation"]
        E["Shot.keyframes"]
        F["Shot.interval.videoUrl"]
    end

    subgraph "AI Agents (geminiService.ts)"
        Agent1["Agent 1: parseScriptToData"]
        Agent4["Agent 4: generateImage (Character)"]
        Agent6["Agent 6: generateImage (Keyframe)"]
        Agent8["Agent 8: generateVideo (Veo)"]
    end

    A --> Agent1
    Agent1 --> C
    C --> Agent4
    Agent4 --> D
    D --> Agent6
    Agent6 --> E
    E --> Agent8
    Agent8 --> F
```
**Sources:** [README.md:54-58](), [README_EN.md:52-57]()

### Data Flow and Persistence
CineGen is a "privacy-first" application. It does not use a traditional backend; instead, it persists all project data locally in the user's browser.

```mermaid
graph LR
    subgraph "UI Layer"
        App["App.tsx (Root State)"]
        UI["React Components"]
    end

    subgraph "Persistence Layer"
        DB["CineGenDB (IndexedDB)"]
        SS["storageService.ts"]
    end

    subgraph "External Services"
        GAI["Google Generative AI API"]
    end

    UI -- "updateProject()" --> App
    App -- "debounced auto-save" --> SS
    SS -- "saveProjectToDB()" --> DB
    App -- "API Requests" --> GAI
    GAI -- "Base64/Binary URIs" --> App
```
**Sources:** [README.md:58-59](), [README_EN.md:57]()

## Navigation and Setup

To begin using or developing for the CineGen AI Director, follow these steps:

1.  **Deployment**: The system requires a Google Gemini API Key with access to Flash 2.5 and Veo 3.1.
2.  **Installation**: Run the Vite development server to launch the SPA.
3.  **Project Creation**: Use the Dashboard to initialize a new project, which creates a `ProjectState` object in IndexedDB.

For step-by-step instructions, see [Getting Started](#1.1).

---
**Sources:**
- [README.md:9-59]()
- [README_EN.md:12-57]()

---

