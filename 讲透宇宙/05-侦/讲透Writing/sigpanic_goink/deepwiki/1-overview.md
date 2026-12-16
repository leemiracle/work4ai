<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/release/SKILL.md
- .github/workflows/release.yml
- .github/workflows/verify-macos-codesign.yml
- .github/workflows/verify-macos-git.yml
- .trae/skills/release/SKILL.md
- CLAUDE.md
- NOTICE
- README.md
- README_EN.md
- app/novel.go
- assets/extract-demo.png
- docs/experience/edit-tool-unicode-match-failure.md
- frontend/src/lib/wailsjs/go/app/App.d.ts
- frontend/src/lib/wailsjs/go/app/App.js
- frontend/src/lib/wailsjs/go/models.ts
- internal/agent/DESIGN.md

</details>



Goink is a professional desktop AI writing system designed to solve the context-loss and consistency issues common in general-purpose AI chat for long-form fiction. Unlike stateless chat interfaces, Goink maintains a **structured memory** of the novel's world, including characters, locations, story arcs, and reader knowledge, which the AI Agent autonomously queries and updates during the creative process.

Built with **Wails v2** (Go + React 19), Goink runs entirely locally, featuring a semantic search engine powered by **ONNX Runtime** and a robust version control system based on **Git**.

## System Architecture

Goink follows a layered architecture that bridges high-level AI orchestration with low-level platform abstractions and data persistence.

### High-Level Component Interaction
The following diagram illustrates how the frontend communicates through the Wails bridge to the Go backend, and how the Agent interacts with internal subsystems via the MCP (Model Context Protocol) tool registry.

**Architecture & Data Flow**
```mermaid
graph TD
    subgraph "Frontend (React 19)"
        UI["WorkspaceShell"]
        Editor["Monaco Editor"]
        Chat["ChatPanel"]
        Store["Zustand Stores"]
    end

    subgraph "Backend (Go + Wails)"
        Wails["Wails Bindings (app/App)"]
        Agent["Agent Loop (internal/agent)"]
        MCP["MCP Tool Registry"]
        
        subgraph "Internal Subsystems"
            Git["Git Engine (internal/git)"]
            RAG["Semantic Search (internal/rag)"]
            DB["SQLite/GORM (internal/storage)"]
            LLM["LLM Transport (internal/llm)"]
        end
    end

    UI <--> Wails
    Chat <--> Wails
    Wails --> Agent
    Agent --> MCP
    MCP --> Git
    MCP --> RAG
    MCP --> DB
    Agent --> LLM
    Git --> Files[".md Files"]
    DB --> SQLite["novel-agent.db"]
```
Sources: [README.md:198-210](), [CLAUDE.md:32-58](), [internal/agent/DESIGN.md:9-27]()

## Key Concepts

### 1. The ReAct Agent Loop
The core of Goink is an autonomous agent loop defined in `internal/agent/agent.go`. Instead of a simple request-response model, the Agent uses a **ReAct** (Reasoning + Acting) pattern to decide which tools to call to fulfill a user's request. It can read chapters, search memory, update character profiles, and perform multi-turn reasoning before delivering a final response.
*   **Main Agent:** Orchestrates the primary writing task.
*   **Sub-Agents:** Specialized agents (e.g., `ReviewAgent`) can be spawned to audit content or perform specific background tasks.
*   **Tooling:** Over 30 specialized tools (MCP) allow the AI to interact with every part of the system.

Sources: [internal/agent/DESIGN.md:1-8](), [README.md:38-45](), [CLAUDE.md:37-39]()

### 2. Structured Memory & World-Building
Goink moves beyond raw text by treating the novel's world as a set of structured entities stored in SQLite:
*   **Characters:** Tracked as a directed graph of relationships with historical versioning.
*   **Locations:** Represented as a spatial graph (containment and connectivity).
*   **Timeline & Arcs:** Narrative threads with target chapter anchoring to ensure foreshadowing is resolved.
*   **Reader Perspective:** Explicitly tracks what the reader knows vs. what is hidden.

Sources: [README.md:54-79](), [CLAUDE.md:43-47]()

### 3. Git-Based Version Control
Every novel in Goink is a local Git repository. The system performs automatic commits for every significant AI action.
*   **Diff Approval:** AI-generated edits to `.md` files (chapters/outlines) are presented as a diff in the UI. Changes are only written to disk after user approval via `ApproveTool`.
*   **Safety:** Path traversal is prevented using `SafePath` [app/novel.go:117-120](), and AI access is restricted to specific directories like `chapters/` and `outlines/`.

Sources: [README.md:160-174](), [app/novel.go:64-74](), [CLAUDE.md:64-64]()

### 4. Local RAG (Retrieval-Augmented Generation)
To handle massive word counts, Goink implements a local semantic search engine.
*   **Embedder:** Uses **ONNX Runtime** to run `bge-small-zh-v1.5` locally.
*   **Vector Store:** Uses `sqlite-vec` for high-performance vector similarity search within the local database.
*   **Incremental Indexing:** Chapters are automatically indexed in the background to keep the search results current.

Sources: [README.md:46-53](), [CLAUDE.md:76-86]()

## Subsystem Map

The following table maps natural language concepts to their primary code entities:

| Concept | Go Entity (Backend) | React Component (Frontend) |
| :--- | :--- | :--- |
| **Novel Management** | `novel.Novel` [app/novel.go:54-78]() | `BookshelfView` |
| **AI Orchestration** | `agent.Agent` [internal/agent/DESIGN.md:31-37]() | `ChatPanel` |
| **Tool Execution** | `mcp_tools.Registry` [internal/agent/DESIGN.md:34-34]() | `ToolCallCard` |
| **Chapter Storage** | `git.Repo` [internal/git/]() | `ContentEditor` |
| **Writing Style** | `skill.Skill` [internal/skill/]() | `SkillMarketplace` |
| **Semantic Search** | `rag.VectorStore` [internal/rag/]() | `SearchPanel` |

## Navigation

For deeper technical dives, please refer to the following child pages:

### [Getting Started & Development Setup](#1.1)
Covers the build system requirements (Go 1.25, Wails v2, CGo), platform-specific dependencies (ONNX, SQLite headers), and the team's dual-worktree Git workflow.

### [Release & CI/CD Pipeline](#1.2)
Details the GitHub Actions workflow for building Windows (Inno Setup), macOS (DMG/Codesign), and Linux (AppImage) distributions, including runtime dependency bundling.

---
**Sources:**
- `README.md`: [1-210]()
- `CLAUDE.md`: [1-86]()
- `internal/agent/DESIGN.md`: [1-180]()
- `app/novel.go`: [38-178]()
- `.github/workflows/release.yml`: [1-171]()

---

