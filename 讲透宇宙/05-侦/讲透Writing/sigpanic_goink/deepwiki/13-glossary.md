<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 13 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/release/SKILL.md
- .github/workflows/release.yml
- .github/workflows/verify-macos-git.yml
- .trae/skills/release/SKILL.md
- NOTICE
- README.md
- README_EN.md
- app/chat.go
- app/skill_api.go
- assets/extract-demo.png
- docs/experience/filepath-join-embedfs-windows.md
- docs/experience/golang-traps.md
- docs/feat/v1.4.0/refactor-plan/02-workspaceview.md
- docs/issue/open-issues-pending-features.md
- frontend/src/components/chat/ChatPanel.tsx
- frontend/src/components/chat/types.ts
- frontend/src/components/content/ContentPanel.css
- frontend/src/components/content/SkillPreview.tsx
- frontend/src/components/content/types.ts
- frontend/src/components/shell/WindowControls.tsx
- frontend/src/components/skill/SkillEditForm.tsx
- frontend/src/i18n/locales/en.json
- frontend/src/i18n/locales/zh-CN.json
- frontend/src/lib/queryErrorToast.ts
- frontend/src/lib/queryKeys.ts
- frontend/src/views/WorkspaceView.test.tsx
- frontend/src/views/WorkspaceView.tsx
- internal/agent/DESIGN.md
- internal/agent/agent.go
- internal/agent/compress.go
- internal/agent/errors.go
- internal/agent/interrupt.go
- internal/agentcfg/skill_catalog.go
- internal/mcp_tools/base.go
- internal/mcp_tools/character_tools.go
- internal/mcp_tools/location_tools.go
- internal/mcp_tools/memory_tools.go
- internal/mcp_tools/novel_tools.go
- internal/mcp_tools/reader_perspective_tools.go
- internal/mcp_tools/rules.md
- internal/mcp_tools/schema_test.go
- internal/mcp_tools/storyarc_tools.go
- internal/mcp_tools/timeline_tools.go
- internal/rag/embedder_onnx.go
- internal/rag/mmr.go
- internal/rag/mmr_test.go
- internal/rag/refresh_queue.go
- internal/rag/splitter.go
- internal/rag/splitter_test.go
- internal/rag/tokenizer.go
- internal/rag/types.go
- internal/rag/vector_store.go
- internal/rollback/rollback.go
- internal/rollback/store.go
- internal/rollback/types.go
- internal/session/DESIGN.md
- internal/session/types.go
- internal/session/types_test.go
- internal/skill/builtin.go
- internal/skill/parse.go
- internal/skill/store.go
- internal/skill/types.go
- internal/storage/operation_log_design.md

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within Goink. It serves as a technical reference for onboarding engineers to understand how high-level writing concepts map to specific Go and TypeScript entities.

## 1. Core Concepts

### Novel & Entity System
In Goink, a **Novel** is the root aggregate. Each novel is backed by a dedicated SQLite database and a Git repository for versioning.
*   **Novel**: The top-level project container. [app/chat.go:26-26]().
*   **Entity**: Structured data representing story elements like Characters, Locations, Story Arcs, and Timeline entries.
*   **SafePath**: A utility to ensure file operations stay within the novel's data directory, preventing path traversal attacks.

### The "Turn" Model
Goink uses a "Turn" based interaction model for both the UI and data persistence.
*   **Turn**: A single exchange consisting of one User message and one or more AI segments (text, tool calls, or sub-agent executions). [frontend/src/components/chat/types.ts:115-129]().
*   **Segment**: A granular piece of an AI response. Types include `text`, `tool`, `subagent`, and `compression`. [frontend/src/components/chat/types.ts:42-82]().
*   **EventSeq**: A monotonically increasing integer used to order events within a single turn, crucial for reassembling streaming chunks in the frontend. [internal/agent/agent.go:54-54]().

### Natural Language to Code Mapping: Interaction Flow
The following diagram illustrates how a user interaction flows from the React frontend through the Wails bridge into the Go Agent loop.

**Diagram: Interaction Flow Mapping**
```mermaid
graph TD
    subgraph "Frontend (React/TS)"
        UI["ChatPanel.tsx"] -- "Chat(input)" --> WB["Wails Bridge"]
        Store["useChatStore.ts"]
    end

    subgraph "Backend (Go)"
        WB -- "Invoke" --> AppChat["app/chat.go: Chat()"]
        AppChat -- "Run(opts)" --> AgentLoop["internal/agent/agent.go: Run()"]
        AgentLoop -- "EventsEmit" --> WB
        
        subgraph "Agent Subsystems"
            AgentLoop --> MCP["internal/mcp_tools: Registry"]
            AgentLoop --> Sess["internal/session: Store"]
            AgentLoop --> LLM["internal/llm: Client"]
        end
    end

    WB -- "chat:started / agent:turnID" --> UI
```
Sources: [frontend/src/components/chat/ChatPanel.tsx:6-14](), [app/chat.go:41-58](), [internal/agent/agent.go:152-185]()

---

## 2. AI & Agent Terms

### MCP (Model Context Protocol) Tools
Goink implements a local version of MCP to allow the AI to interact with the novel's data.
*   **Registry**: The central hub where all tools are registered and dispatched. [internal/mcp_tools/base.go:142-146]().
*   **ToolContext**: A struct injected into every tool execution providing access to the DB, Search Service, and Sub-Agent runners. [internal/mcp_tools/base.go:50-63]().
*   **InjectMessage**: A mechanism for tools to insert hidden `system` or `user` messages back into the LLM context after execution. [internal/mcp_tools/base.go:102-105]().

### Sub-Agents
Specialized agent loops triggered by the Main Agent to perform specific cognitive tasks.
*   **MemoryAgent**: Responsible for analyzing the current turn and updating the long-term memory (entities/world-building). [internal/agent/agent.go:145-145]().
*   **ReviewAgent**: Used to critique or verify content generated by the Main Agent. [internal/agent/agent.go:142-143]().

### Context Compression
A process that summarizes older parts of a conversation to fit within the LLM's `ContextWindow` while preserving essential narrative state.
*   **ActiveVersion**: An integer in the `Session` that increments after a compression event. Messages are filtered by this version to provide a "clean" window to the LLM. [app/chat.go:114-114]().
*   **CompressionPhase**: Tracks whether the agent is currently summarizing (`compressing`) or has finished (`done`). [frontend/src/components/chat/types.ts:65-66]().

---

## 3. Storage & Infrastructure

### Version Control (Git)
Goink uses Git not just for files, but as a transaction log for the entire novel.
*   **Auto-Commit**: The system automatically commits changes at two points: `commitUserChanges` (before AI starts) and `commitAIChanges` (after AI finishes). [app/chat.go:81-82]().
*   **Operation Log**: A specialized table in SQLite used to track atomic entity changes, enabling "Undo" functionality for AI tool executions.

### Vector Search & RAG
*   **sqlite-vec**: The SQLite extension used for storing and querying vector embeddings.
*   **RefreshQueue**: An asynchronous task queue that rebuilds the semantic index when novel content changes.
*   **MMR (Maximal Marginal Relevance)**: A reranking algorithm used to ensure search results are both relevant and diverse.

**Diagram: Search Service Architecture**
```mermaid
graph LR
    subgraph "search.Service (Facade)"
        SS["internal/search/service.go"]
    end

    subgraph "Search Providers"
        SQL["Entity Search (SQLite GORM)"]
        RAG["Semantic Search (sqlite-vec)"]
        Mem["In-Memory Content Cache"]
    end

    SS --> SQL
    SS --> RAG
    SS --> Mem

    subgraph "Code Entities"
        RAG_E["internal/rag/vector_store.go"]
        REFRESH["internal/rag/refresh_queue.go"]
    end
    
    RAG -.-> RAG_E
    RAG_E --> REFRESH
```
Sources: [internal/agent/agent.go:37-37](), [internal/mcp_tools/base.go:60-60]()

---

## 4. Frontend State & UI Patterns

### Zustand Stores
The frontend uses Zustand for reactive global state management.
*   **useNovelStore**: Manages the `activeNovelId` and novel-related dialog states. [frontend/src/views/WorkspaceView.tsx:92-97]().
*   **usePanelStore**: Controls the workspace layout, including which sidebars and content tabs are visible. [frontend/src/views/WorkspaceView.tsx:106-111]().
*   **useFocusStore**: Manages the "Focus" state, allowing the system to highlight specific entities (e.g., a character) across different views. [frontend/src/views/WorkspaceView.tsx:114-114]().

### TanStack Query Keys
Goink follows a strict naming convention for query keys to ensure cache consistency.
*   **novelKeys.all**: `["novels"]`. Used to invalidate all novel lists. [frontend/src/lib/queryKeys.ts:5-8]().
*   **contentKeys.detail**: `["content", novelId, filePath]`. Used for caching the text content of chapters or files. [frontend/src/lib/queryKeys.ts:18-21]().

### Workspace Components
*   **ActivityBar**: The leftmost vertical bar for high-level navigation (Bookshelf, Chapters, Characters). [frontend/src/views/WorkspaceView.tsx:11-11]().
*   **ContentPanel**: The central tabbed area where editors and viewers reside. [frontend/src/views/WorkspaceView.tsx:15-17]().
*   **ChatPanel**: The right-hand AI interaction interface. [frontend/src/views/WorkspaceView.tsx:28-28]().

---

## 5. Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CGo** | Go's mechanism for calling C code, used here for SQLite and ONNX Runtime. | [.github/workflows/release.yml:34-39]() |
| **ONNX** | Open Neural Network Exchange, used for running the embedding models locally. | [.github/workflows/release.yml:46-46]() |
| **Wails** | The framework used to build the cross-platform desktop app using Go and Webview. | [app/chat.go:10-10]() |
| **StaleTime** | A TanStack Query configuration determining how long data is considered "fresh". | [frontend/src/views/WorkspaceView.tsx:86-87]() |
| **Backoff** | The delay strategy used when retrying failed LLM API calls. | [frontend/src/components/chat/types.ts:36-36]() |
| **i18n** | Internationalization system (Goink supports English and Chinese). | [frontend/src/i18n/locales/zh-CN.json:1-1]() |

Sources: [frontend/src/views/WorkspaceView.tsx:1-143](), [frontend/src/components/chat/ChatPanel.tsx:1-188](), [internal/agent/agent.go:1-215](), [app/chat.go:1-240](), [internal/mcp_tools/base.go:1-238](), [frontend/src/lib/queryKeys.ts:1-184](), [frontend/src/components/chat/types.ts:1-230](), [frontend/src/lib/queryErrorToast.ts:1-92]().