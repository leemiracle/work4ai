<!-- source: DeepWiki mcp.deepwiki.com · repo syrizelink/OpenFic · page 1 OpenFic Overview · fetched 2026-11-12 -->

# OpenFic Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/PULL_REQUEST_TEMPLATE.md
- .release-please-manifest.json
- CHANGELOG.md
- CONTRIBUTING.md
- README.md
- README_EN.md
- backend/README.md
- backend/pyproject.toml
- backend/uv.lock
- demo.png
- desktop/README.md
- desktop/package.json
- docker-compose.yml
- docs/develop/commit-conventions.md
- frontend/README.md
- frontend/package.json
- frontend/src/components/circular-progress.tsx

</details>



OpenFic is an all-in-one, AI-native writing tool designed specifically for fiction authors. Unlike generic text generators, OpenFic emphasizes **Human-AI co-writing**, where AI agents assist with world-building, character consistency, and plot expansion while leaving creative control in the hands of the author [README.md:20-31](). 

The system is built as a cross-platform monorepo, supporting deployment via Docker, Python package (pip), or a native Desktop application [README.md:53-84]().

### System Architecture

OpenFic utilizes a three-tier architecture to provide a seamless experience across different environments. The backend serves as the core engine, handling LLM orchestration and data persistence, while the frontend provides a specialized writing environment. The desktop tier wraps these into a single executable for local-first usage.

#### High-Level Component Relationship
This diagram bridges the conceptual "Three Tiers" to the actual code entry points and packages defined in the repository.

```mermaid
graph TD
    subgraph "Frontend Space (React/Vite)"
        UI["openfic-frontend"] -- "Socket.IO / REST" --> API
    end

    subgraph "Backend Space (FastAPI)"
        API["FastAPI App"]
        Agent["LangGraph Agent Runtime"]
        DB[("SQLite (SQLModel)")]
        Vector[("LanceDB Vector Store")]
        
        API --> Agent
        Agent --> DB
        Agent --> Vector
    end

    subgraph "Desktop Space (Electron)"
        Shell["openfic-desktop"] -- "Manages" --> Runtime["Portable Python Runtime"]
        Runtime -- "Executes" --> API
        Shell -- "Loads" --> UI
    end

    %% Code Entity Associations
    style UI stroke-dasharray: 5 5
    style API stroke-dasharray: 5 5
    style Shell stroke-dasharray: 5 5
```
**Sources:** [frontend/package.json:1-5](), [backend/pyproject.toml:5-8](), [desktop/package.json:1-5](), [README.md:37-50]()

---

### Key Capabilities

OpenFic integrates several advanced technical subsystems to support long-form fiction writing:

*   **AI Agent Runtime:** Powered by `langgraph`, the system uses a ReAct-style loop to allow agents to read and write chapters, query world information, and interact with the user [backend/pyproject.toml:54]().
*   **Multi-Provider LLM Support:** Native integration for OpenAI, Anthropic, Google Gemini, DeepSeek, and OpenRouter, as well as any OpenAI-compatible API [backend/pyproject.toml:43-53]().
*   **Agentic RAG (Retrieval-Augmented Generation):** Uses `lancedb` and `fastembed` to perform semantic search across millions of words, ensuring agents maintain context of past chapters and world settings [backend/pyproject.toml:42,73]().
*   **Local-First Persistence:** Data is stored in a local SQLite database using `SQLModel` and `aiosqlite`, ensuring privacy and offline availability [backend/pyproject.toml:30,67-68]().
*   **Specialized Writing Editor:** A custom Tiptap-based editor optimized for fiction, featuring auto-indentation and punctuation conversion [frontend/package.json:45-63]().

---

### Technical Navigation

The following diagram maps the logical subsystems to their primary implementation directories in the codebase.

```mermaid
graph LR
    Root["/ (Monorepo Root)"] --> Backend["backend/app/"]
    Root --> Frontend["frontend/src/"]
    Root --> Desktop["desktop/src/"]

    subgraph "Backend Entities"
        Backend --> Agents["agents/ (LangGraph logic)"]
        Backend --> Storage["storage/ (SQLModel & Migrations)"]
        Backend --> Routers["api/routers/ (FastAPI endpoints)"]
    end

    subgraph "Frontend Entities"
        Frontend --> Editor["components/editor/ (Tiptap)"]
        Frontend --> Sidebar["components/assistant/ (AI UI)"]
        Frontend --> Store["store/ (Zustand state)"]
    end

    subgraph "Desktop Entities"
        Desktop --> Main["main/ (Electron bootstrap)"]
        Desktop --> Setup["setup/ (Runtime provisioning)"]
    end
```
**Sources:** [backend/pyproject.toml:109](), [frontend/package.json:2-5](), [desktop/package.json:20]()

---

### Wiki Structure & Child Pages

To dive deeper into specific areas of the codebase, please refer to the following sections:

#### 1.1 [Getting Started & Deployment](#1.1)
Covers how to get the system running. It includes instructions for:
*   **Docker:** Using the `ghcr.io/syrizelink/openfic` image [README.md:55-61]().
*   **Pip:** Installing the `openfic` package and using the `openfic serve` CLI command [backend/pyproject.toml:83-84]().
*   **Desktop:** Running the Electron-based native application [desktop/package.json:23-25]().

#### 1.2 [Project Structure & Monorepo Layout](#1.2)
Detailed breakdown of the repository organization:
*   **`backend/`**: FastAPI application, Python dependencies managed via `uv` [backend/pyproject.toml:1-81]().
*   **`frontend/`**: React SPA built with Vite and pnpm [frontend/package.json:1-125]().
*   **`desktop/`**: Electron wrapper and runtime provisioning scripts [desktop/package.json:1-67]().

For a full list of terminology used throughout this documentation, see the [Glossary](#9).

**Sources:** [README.md:53-84](), [backend/pyproject.toml:1-131](), [frontend/package.json:1-125](), [desktop/package.json:1-67]()

---

