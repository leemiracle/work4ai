<!-- source: DeepWiki mcp.deepwiki.com · repo heider-x/vela · page 1 Vela Overview · fetched 2026-11-12 -->

# Vela Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md
- src/App.tsx

</details>



Vela is a production-grade, AI-powered IDE specifically engineered for long-form novel writing and creative fiction. Built on **Electron**, **React**, and **TypeScript**, it bridges the gap between traditional text editors and advanced AI workflows by integrating local **RAG (Retrieval-Augmented Generation)**, structured worldbuilding management, and automated writing pipelines.

Vela follows a "Bring Your Own Key" (BYOK) philosophy, ensuring user privacy by running all database operations locally and communicating directly with LLM providers from the user's machine.

## Architecture Pillars

The system is divided into two primary processes: the **Main Process** (Node.js/Electron) handling infrastructure and the **Renderer Process** (React) handling the user interface and state management.

### System Logic Flow
The following diagram illustrates how natural language intent flows through the system's code entities to produce writing output.

**Intent to Content Pipeline**
```mermaid
graph TD
    User["User Input (UI)"] -- "agent-store.ts" --> Agent["AgentEngine (agent-engine.ts)"]
    Agent -- "tool-registry.ts" --> Tools["Tools (e.g. write-file, start-workflow)"]
    Tools -- "ipc-client.ts" --> IPC["IPC Channel (ipc-channels.ts)"]
    IPC -- "ProjectController" --> FS["File System / SQLite (database.ts)"]
    Tools -- "workflow-store.ts" --> Workflow["WorkflowExecutor (workflow-engine.ts)"]
    Workflow -- "prompt-builder.ts" --> LLM["LLMFactory (llm-factory.ts)"]
    LLM -- "OpenAIProvider / GeminiProvider" --> API["External LLM API"]
```
Sources: [src/App.tsx:63-77](), [README.md:183-193]()

### Data and State Mapping
This diagram maps the high-level concepts to the specific code entities responsible for managing them.

**Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "Renderer Space (React/Zustand)"
        UI["EditorArea.tsx"] --- ES["editor-store.ts"]
        AI["AIPanel.tsx"] --- AS["agent-store.ts"]
        Config["SettingsModal.tsx"] --- LS["llm-store.ts"]
    end

    subgraph "Main Space (Node.js/SQLite)"
        ES -. "IPC: fs:read-file" .-> Repo["ProjectRepository"]
        AS -. "IPC: kb:search" .-> RAG["KnowledgeBase (knowledge-base.ts)"]
        LS -. "IPC: config:get" .-> DB[("SQLite (database.ts)")]
    end

    subgraph "Persistence"
        Repo --- DB
        RAG --- LanceDB[("LanceDB (vector-store.ts)")]
    end
```
Sources: [src/App.tsx:32-49](), [README.md:54-88]()

## Key Subsystems

| Subsystem | Responsibility | Key Code Entities |
|:---|:---|:---|
| **AI Workflows** | Orchestrates multi-step writing tasks (Outline -> Draft -> Review). | `WorkflowExecutor`, `StepExecutor` |
| **Agent Engine** | A ReAct-based loop for tool-use and conversational assistance. | `AgentEngine`, `tool-registry.ts` |
| **RAG System** | Local vector search for worldbuilding and character consistency. | `VectorStore`, `EmbeddingService` |
| **IPC Bridge** | Type-safe communication between Main and Renderer processes. | `ipc-channels.ts`, `velaAPI` |
| **Storage** | Relational data management for projects and LLM logs. | `better-sqlite3`, `Repository` pattern |

## Navigation

Vela's documentation is organized into specialized pages covering every layer of the stack:

### 1. Setup & UI
*   **[Getting Started & Project Setup](#1.1)**: Instructions for the `pnpm` workspace, environment variables, and the `electron-vite` development server.
*   **[Application Layout & UI Shell](#1.2)**: Details on the `react-resizable-panels` implementation, the `layout-store.ts`, and the IDE-style four-pane interface.

### 2. Backend Infrastructure
*   **IPC Architecture & Controllers**: The typed contract for cross-process communication.
*   **Database Layer (SQLite + Repositories)**: Schema definitions for `project_core`, `blueprints`, and `llm_calls`.
*   **LLM Provider System**: The `ILLMProvider` interface and factory for OpenAI, Gemini, and local Ollama models.
*   **Knowledge Base & RAG Pipeline**: Local vector storage using LanceDB and hybrid search (BM25 + Vector).
*   **MCP Integration**: How Vela connects to the Model Context Protocol to extend AI capabilities.

### 3. Frontend Architecture
*   **Zustand State Management**: Deep dives into `project-store.ts`, `editor-store.ts`, and the AI-specific stores.
*   **AI Writing Workflows**: The logic behind the automated writing pipeline and the `ReAct` agent loop.
*   **Editor Components**: Implementation of the `CodeMirror` editor, diff viewers, and relationship graphs.

### 4. Tooling
*   **Build Pipeline & Packaging**: Configuration for `electron-builder` and cross-platform distribution.
*   **Design System**: The CSS variable-based theming engine and Storybook component library.

Sources: [README.md:107-124](), [src/App.tsx:110-176]()

---

