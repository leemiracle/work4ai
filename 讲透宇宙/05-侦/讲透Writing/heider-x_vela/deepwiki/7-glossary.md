<!-- source: DeepWiki mcp.deepwiki.com · repo heider-x/vela · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .storybook/preview.ts
- README.md
- electron/database.ts
- electron/embedding.ts
- electron/ipc-handlers.ts
- electron/knowledge-base.ts
- electron/mcp/mcp-manager.ts
- electron/repositories/draft-repository.ts
- electron/repositories/post-process-repository.ts
- electron/utils/config-utils.ts
- electron/vector-store.ts
- src/App.tsx

</details>



This glossary defines the technical terminology, domain-specific concepts, and architectural jargon used within the Vela codebase. It serves as a reference for onboarding engineers to understand the mental models behind the code.

## Core Domain Concepts

### Project Core
The central "ledger" of a novel project. Unlike a simple text file, a Vela project is a structured entity containing the "Architecture Four Pillars" (Premise, Worldbuilding, Characters Arch, Synopsis) and global writing configurations.
*   **Implementation**: Stored in the `project_core` table [electron/database.ts:52-77]().
*   **Key Class**: Managed via `ProjectRepository`.

### Blueprint (章节蓝图)
A structured metadata object for a specific chapter. It acts as the "contract" for the AI during chapter generation, containing the role, purpose, key events, and suspense hooks.
*   **Implementation**: Stored in the `blueprints` table [electron/database.ts:82-95]().
*   **Data Flow**: Workflows read blueprints to construct prompts for the `ChapterPromptBuilder`.

### Post-Process Pipeline (后期管线)
A three-stage automated workflow applied to a generated draft to ensure high-quality output.
1.  **Rewrite**: Structural or stylistic adjustment.
2.  **Refine**: Polishing grammar and fixing typos.
3.  **Review**: AI self-critique from an editor/reader perspective.
*   **Implementation**: Tracked via `PostProcessRepository` [electron/repositories/post-process-repository.ts:35-183]().

### RAG (Retrieval-Augmented Generation)
The system used to prevent "character collapse" or "setting amnesia" by retrieving relevant context from the local knowledge base during AI writing.
*   **Implementation**: Uses `LanceDB` for vector storage [electron/vector-store.ts:9-10]() and `BM25` for full-text search [electron/knowledge-base.ts:8-9]().

---

## Technical Terms & Abbreviations

| Term | Definition | File Reference |
| :--- | :--- | :--- |
| **BYOK** | "Bring Your Own Key" — The philosophy that users provide their own API keys for LLM providers. | [README.md:20-22]() |
| **IPC** | Inter-Process Communication — The bridge between Electron's Main and Renderer processes. | [electron/ipc-handlers.ts:15-29]() |
| **MCP** | Model Context Protocol — An open protocol allowing AI models to interact with external tools/servers. | [electron/mcp/mcp-manager.ts:1-11]() |
| **FTS** | Full-Text Search — Text-based retrieval using SQLite or LanceDB indices. | [electron/knowledge-base.ts:8-9]() |
| **WAL** | Write-Ahead Logging — The SQLite journal mode used for performance and concurrency. | [electron/database.ts:25-25]() |
| **SSE** | Server-Sent Events — A transport method for MCP or LLM streaming. | [electron/mcp/mcp-manager.ts:27-27]() |

---

## Architectural Mapping

### Natural Language to Code Entity Space: Persistence
This diagram maps high-level writing concepts to their specific implementation in the SQLite schema and Repository layer.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["'The Novel Structure'"]
        B["'Chapter Plan'"]
        C["'Character Profile'"]
        D["'Writing Draft'"]
        E["'AI Polish History'"]
    end

    subgraph "Code Entity Space (electron/database.ts)"
        A1["table: project_core"]
        B1["table: blueprints"]
        C1["table: characters"]
        D1["table: drafts"]
        E1["table: post_process_runs"]
    end

    subgraph "Logic Layer (electron/repositories/)"
        A2["ProjectRepository"]
        B2["BlueprintRepository"]
        C2["CharacterRepository"]
        D2["DraftRepository"]
        E2["PostProcessRepository"]
    end

    A --> A1 --> A2
    B --> B1 --> B2
    C --> C1 --> C2
    D --> D1 --> D2
    E --> E1 --> E2
```
**Sources**: [electron/database.ts:47-165](), [electron/repositories/draft-repository.ts:43-213](), [electron/repositories/post-process-repository.ts:35-183]()

### Natural Language to Code Entity Space: AI & RAG
This diagram maps the process of "AI Understanding" to the specific technical modules handling embeddings and vector retrieval.

```mermaid
graph LR
    subgraph "Natural Language Process"
        P1["'Importing Setting Docs'"]
        P2["'Searching for Context'"]
        P3["'Connecting to Claude'"]
    end

    subgraph "Code Entity Space (Main Process)"
        S1["knowledge-base.ts"]
        S2["embedding.ts"]
        S3["vector-store.ts"]
        S4["mcp-manager.ts"]
    end

    subgraph "Functions / Methods"
        F1["importDocument()"]
        F2["generateEmbeddings()"]
        F3["searchWithScope()"]
        F4["connectStdio()"]
    end

    P1 --> S1 --> F1
    F1 --> S2 --> F2
    P2 --> S3 --> F3
    P3 --> S4 --> F4
```
**Sources**: [electron/knowledge-base.ts:49-102](), [electron/embedding.ts:85-106](), [electron/vector-store.ts:71-83](), [electron/mcp/mcp-manager.ts:197-233]()

---

## Implementation Details

### The Content Pool Pattern
Vela uses a "Content Pool" architecture to manage large text blocks efficiently.
*   **Concept**: Instead of storing the full text of a draft inside the `drafts` table, the text is stored in a dedicated `contents` table. The `drafts` and `revisions` tables only store a `content_id`.
*   **Benefit**: This allows multiple versions or revisions to share content or be queried without loading massive text strings into memory during list operations.
*   **Code Reference**: [electron/repositories/draft-repository.ts:1-6](), [electron/database.ts:127-131]()

### Vector Hybrid Search
Vela supports a hybrid retrieval strategy to maximize relevance.
1.  **BM25 (FTS)**: Best for keyword matching (e.g., specific character names like "Kael").
2.  **Vector KNN**: Best for semantic similarity (e.g., "The emotional state of the protagonist").
*   **Implementation**: `searchKnowledge` in `knowledge-base.ts` checks if an API key is available. If yes, it generates a query vector and performs a hybrid search via `vector-store.ts`. If no, it falls back to pure FTS.
*   **Code Reference**: [electron/knowledge-base.ts:109-133](), [electron/vector-store.ts:204-211]()

### Theme Token System
The UI is built on a theme-aware design system using CSS variables and TypeScript tokens.
*   **Themes**: `light`, `galaxy`, `paper`, `dark`.
*   **Implementation**: Storybook previews and the `theme-store.ts` inject these classes into the root `div`.
*   **Code Reference**: [.storybook/preview.ts:4-22](), [src/App.tsx:33-33]()

**Sources**:
- [README.md:185-193]() (Tech Stack Overview)
- [electron/database.ts:1-165]() (Schema definitions)
- [electron/knowledge-base.ts:1-116]() (RAG logic)
- [electron/vector-store.ts:1-106]() (LanceDB operations)
- [electron/repositories/draft-repository.ts:1-213]() (Draft management)
- [electron/repositories/post-process-repository.ts:1-183]() (Pipeline tracking)
- [electron/mcp/mcp-manager.ts:1-233]() (MCP implementation)
- [electron/utils/config-utils.ts:6-53]() (Configuration paths)
- [src/App.tsx:32-176]() (UI Layout)