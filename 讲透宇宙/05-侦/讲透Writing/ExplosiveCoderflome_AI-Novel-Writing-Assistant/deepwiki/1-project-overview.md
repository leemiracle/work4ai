<!-- source: DeepWiki mcp.deepwiki.com · repo ExplosiveCoderflome/AI-Novel-Writing-Assistant · page 1 Project Overview · fetched 2026-11-12 -->

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- CONTRIBUTING.md
- LICENSE
- NOTICE
- README.md
- client/package.json
- desktop/package.json
- docs/README.md
- docs/design/style-engine-boundary-prd-v2.md
- docs/plans/prompt-workbench-context-and-step-runtime-plan.md
- docs/releases/release-notes.md
- package.json
- server/package.json
- shared/package.json

</details>



The **AI Novel Writing Assistant** (AI Novel Production Engine) is an open-source, AI-native production system designed specifically for long-form novel creation. Unlike traditional "chat-based" writing tools that focus on single-paragraph completions, this system is built to manage the entire lifecycle of a novel—from a vague initial spark to structured world-building, hierarchical planning, and automated drafting with stylistic consistency.

The project is architected as a **monorepo** to ensure tight coupling between the creative logic (Backend), the interactive workspace (Frontend), and the shared domain models (Shared).

## Core Design Philosophy

The system is built on several key product judgments:
1.  **AI-Director Model**: AI is not just a text generator; it is a system role that participates in planning, judgment, scheduling, execution, and tracking [README.md:53-53]().
2.  **Beginner-First UX**: The target audience is prioritized as newcomers who may not understand fiction craft, structure, or novel production workflows [README.md:51-51](), [AGENTS.md:35-43]().
3.  **Completion over Perfection**: The system focuses on "how to finish the whole book" first, with optimization following as a secondary step [README.md:52-52]().
4.  **Structural Integrity**: Long-form writing fails when it drifts. The system uses a multi-layer planning approach (Novel → Volume → Chapter → Scene) to maintain narrative coherence [README.md:108-113]().

## System Architecture

The project utilizes a three-layer monorepo structure managed by `pnpm` [package.json:10-17]().

### Monorepo Structure

| Package | Technology Stack | Responsibility |
| :--- | :--- | :--- |
| **`client/`** | React 19, Vite 7, TailwindCSS, Plate.js [client/package.json:16-60]() | Interactive workspace, Director dashboard, Creative Hub UI, and real-time state management. |
| **`server/`** | Node.js 20+, Express 5, Prisma 7, LangChain/LangGraph [server/package.json:47-66]() | AI Director services, RAG pipeline, LLM routing, and persistent storage via SQLite. |
| **`shared/`** | TypeScript [shared/package.json:1-7]() | Unified domain types, API contracts, and shared constants used by both client and server. |
| **`desktop/`** | Electron 35, better-sqlite3 [desktop/package.json:21-29]() | Windows desktop runtime for local-first execution. |

### High-Level Entity Relationship

This diagram maps the conceptual "Natural Language Space" (Story ideas) to the "Code Entity Space" (Prisma models and Services).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Idea / Prompt"] --> B["Story Macro"]
        B --> C["World & Characters"]
        C --> D["Volume Strategy"]
    end

    subgraph "Code Entity Space (server/src/)"
        D --> E["NovelService"]
        E --> F[("Prisma: Novel")]
        F --> G[("Prisma: VolumePlan")]
        G --> H[("Prisma: Chapter")]
        
        I["NovelDirectorService"] -- "Orchestrates" --> F
        J["NovelCorePipelineService"] -- "Generates" --> H
    end

    subgraph "UI Space (client/src/)"
        K["NovelEdit.tsx"] -- "Visualizes" --> F
        L["CreativeHubPage.tsx"] -- "Interacts with" --> I
    end
```
**Sources:** [README.md:106-114](), [README.md:150-202]().

## Key Subsystems

### 1. AI Director & Pipeline
The **Director** manages the high-level workflow. It can take a project from a "Book Contract" (defining the premise and selling points) through "Volume Strategy" into "Chapter Execution" [README.md:65-72]().
*   **Key Code:** `NovelDirectorService`, `NovelCorePipelineService`, `NovelWorkflowTask`.
*   **Details:** For details, see [Novel Lifecycle & AI Director](#2).

### 2. Volume & Story Planning
The system breaks down a novel into volumes (arcs). Each volume has its own "Beat Sheet" and "Chapter List" to ensure the story hits necessary emotional beats and plot points [README.md:111-113]().
*   **Key Code:** `VolumePlan`, `VolumeBeatSheet`, `StoryMacroPlanService`.
*   **Details:** For details, see [Volume Planning & Story Structure](#3).

### 3. LLM Layer & Prompt Registry
A centralized factory for routing tasks (planning, writing, reviewing, repairing) to different LLM providers (OpenAI, DeepSeek, SiliconFlow, xAI, etc.) based on task requirements [README.md:99-101]().
*   **Key Code:** `getLLM`, `ModelRouteConfig`, `PromptAsset`.
*   **Details:** For details, see [LLM Layer & Prompt System](#4).

### 4. RAG & Knowledge Base
Retrieval-Augmented Generation (RAG) ensures the AI remembers world-building details and character facts across hundreds of chapters using vector search [README.md:25-25](), [README.md:103-103]().
*   **Key Code:** `RagIndexService`, `VectorStoreService` (Qdrant).
*   **Details:** For details, see [RAG & Knowledge Base](#5).

### 5. Creative Hub
A conversational agent interface that allows authors to interact with their story assets using natural language. It uses an **Intent Planner** to translate user requests into tool calls [README.md:73-78]().
*   **Key Code:** `AgentRuntime`, `RunExecutionService`, `toolRegistry`.
*   **Details:** For details, see [Creative Hub & Agent System](#6).

### 6. Content Adaptation (Comic & Drama)
The system supports adapting novels into visual media formats like Comics and Short Dramas through specialized production pipelines [README.md:131-143]().
*   **Key Code:** `ComicProject`, `DramaProject`, `ComicPanelScriptService`, `DramaBatchOrchestrator`.
*   **Details:** For details, see [Adaptation Modules](#10).

## Developer Quick Links

### Environment & Setup
The project requires **Node 20.19+, 22.12+, or 24+** and **pnpm 10.6.0+** [package.json:6-9]().
*   **Details:** For details, see [Getting Started & Environment Setup](#1.1).

### Technical Deep Dives
*   **Architecture Detail:** For details, see [Architecture Overview](#1.2).
*   **Data Models:** For details, see [Prisma Schema & Data Models](#8.1).
*   **API Reference:** For details, see [REST API Routes](#8.2).

---
**Sources:** [README.md:1-150](), [package.json:1-69](), [server/package.json:1-78](), [client/package.json:1-61](), [AGENTS.md:33-44]().

---

