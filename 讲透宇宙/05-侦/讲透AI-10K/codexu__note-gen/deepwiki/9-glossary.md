<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [messages/en.json](messages/en.json)
- [messages/ja.json](messages/ja.json)
- [messages/pt-BR.json](messages/pt-BR.json)
- [messages/zh-TW.json](messages/zh-TW.json)
- [messages/zh.json](messages/zh.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/src/skills.rs](src-tauri/src/skills.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/app/core/setting/ai/create.tsx](src/app/core/setting/ai/create.tsx)
- [src/app/core/setting/ai/page.tsx](src/app/core/setting/ai/page.tsx)
- [src/app/core/setting/config.tsx](src/app/core/setting/config.tsx)
- [src/app/core/setting/page.tsx](src/app/core/setting/page.tsx)
- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/components/ui/agent-plan.tsx](src/components/ui/agent-plan.tsx)
- [src/db/chats.ts](src/db/chats.ts)
- [src/db/marks.ts](src/db/marks.ts)
- [src/db/vector.ts](src/db/vector.ts)
- [src/lib/agent/agent-handler.ts](src/lib/agent/agent-handler.ts)
- [src/lib/agent/react.ts](src/lib/agent/react.ts)
- [src/lib/agent/tools/folder-tools.ts](src/lib/agent/tools/folder-tools.ts)
- [src/lib/agent/tools/index.ts](src/lib/agent/tools/index.ts)
- [src/lib/agent/tools/note-tools.ts](src/lib/agent/tools/note-tools.ts)
- [src/lib/agent/tools/system-tools.ts](src/lib/agent/tools/system-tools.ts)
- [src/lib/agent/types.ts](src/lib/agent/types.ts)
- [src/lib/ai/provider-templates-runtime.ts](src/lib/ai/provider-templates-runtime.ts)
- [src/lib/rag.ts](src/lib/rag.ts)
- [src/lib/skills/dependency-installer.ts](src/lib/skills/dependency-installer.ts)
- [src/lib/skills/executor.ts](src/lib/skills/executor.ts)
- [src/lib/skills/path-utils.ts](src/lib/skills/path-utils.ts)
- [src/lib/skills/types.ts](src/lib/skills/types.ts)
- [src/lib/workspace.ts](src/lib/workspace.ts)
- [src/stores/article.ts](src/stores/article.ts)
- [src/stores/chat.ts](src/stores/chat.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/setting.ts](src/stores/setting.ts)
- [src/stores/skills.ts](src/stores/skills.ts)
- [src/stores/tag.ts](src/stores/tag.ts)
- [src/stores/vector.ts](src/stores/vector.ts)

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used within NoteGen.

## Core Concepts

### Mark
A **Mark** is the atomic unit of capture in the "Recording" space. Unlike traditional notes, marks are designed for fragmented, high-frequency input including text snippets, images, audio recordings, and file attachments. Marks are persisted in a local SQLite database and can be enriched with AI-generated metadata (e.g., OCR text or VLM descriptions).

*   **Implementation**: Marks are managed via `useMarkStore` and persisted using the `src/db/marks.ts` module.
*   **Code Pointers**:
    *   `src/stores/mark.ts`: State management for the mark list and creation workflows.
    *   `src/db/marks.ts`: Database schema and CRUD operations for mark records.

### Article / DirTree
In the "Writing" space, content is organized into **Articles** (Markdown files) and **DirTrees** (Directory Trees). The system uses a virtual tree structure to represent the local file system within the user's workspace.

*   **Implementation**: The `DirTree` interface extends Tauri's `DirEntry` to include UI-specific states like `isEditing`, `loading`, and `vectorCalcStatus`.
*   **Code Pointers**:
    *   [src/stores/article.ts:40-51]() (Definition of `DirTree`)
    *   [src/stores/article.ts:53-56]() (Definition of `Article`)

### Workspace
The **Workspace** is the root directory on the local file system where all user data (Markdown files, media assets) is stored. NoteGen is "local-first," meaning the workspace is the primary source of truth before any synchronization occurs.

*   **Code Pointers**:
    *   `src/lib/workspace.ts`: Utilities for resolving paths relative to the workspace.
    *   [src/stores/setting.ts:177-178]() (Workspace path persistence).

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **RAG** | Retrieval-Augmented Generation. A technique where AI answers are grounded in the user's local notes retrieved via vector search. | `src/lib/rag.ts` |
| **MCP** | Model Context Protocol. An open standard that allows the AI to call external tools (e.g., file system access, shell commands). | [src/app/core/setting/config.tsx:63-65]() |
| **VLM** | Vision Language Model. Used for describing images or "scanning" visual content into text. | [src/stores/setting.ts:212-213]() |
| **STT / TTS** | Speech-to-Text and Text-to-Speech services for handling audio marks and voice interaction. | [src/stores/setting.ts:78-85]() |
| **Vditor** | The primary Markdown editor engine used for the writing module. | `src/components/editor/` |

---

## System Architecture Diagrams

### Data Flow: From Capture to Persistence
The following diagram illustrates how different data types move from the UI through the stores into their respective storage layers.

**Capture Pipeline**
```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        UI["Capture UI (Chat/Mark Input)"]
        MS["useMarkStore (Zustand)"]
        AS["useArticleStore (Zustand)"]
    end

    subgraph "Storage Layer"
        DB[("SQLite (tauri-plugin-sql)")]
        FS["File System (tauri-plugin-fs)"]
        KV[("store.json (tauri-plugin-store)")]
    end

    UI -->|"Create Mark"| MS
    UI -->|"Save .md"| AS
    
    MS -->|"Insert Record"| DB
    AS -->|"Write File"| FS
    
    subgraph "Tauri Core (Rust)"
        R_SQL["tauri_plugin_sql"]
        R_FS["tauri_plugin_fs"]
        R_ST["tauri_plugin_store"]
    end

    DB --- R_SQL
    FS --- R_FS
    KV --- R_ST
```
**Sources**: [src/stores/article.ts:29-35](), [src/stores/article.ts:18-19](), [src-tauri/Cargo.toml:25-27](), [src-tauri/Cargo.toml:45-47]()

### AI Service Mapping
NoteGen abstracts multiple AI providers into a unified configuration system. This diagram maps the logical AI roles to the code entities that configure them.

**AI Role Mapping**
```mermaid
graph LR
    subgraph "Logical Roles"
        CHAT["Chat Model"]
        EMB["Embedding Model"]
        OCR["VLM/OCR Model"]
    end

    subgraph "Code Entities (src/stores/setting.ts)"
        PC["primaryModel"]
        EC["embeddingModel"]
        MC["markDescModel"]
    end

    subgraph "Configuration (src/app/core/setting/config.tsx)"
        AC["AiConfig"]
        M_CONF["ModelConfig"]
    end

    CHAT --> PC
    EMB --> EC
    OCR --> MC

    PC & EC & MC --> AC
    AC -->|"contains"| M_CONF
```
**Sources**: [src/stores/setting.ts:51-73](), [src/app/core/setting/config.tsx:108-139]()

---

## Domain Logic Terms

### Sync Manager
The **Sync Manager** handles the orchestration of Git-based synchronization across different providers (GitHub, Gitee, GitLab, Gitea). It manages conflict resolution and automatic pull/push intervals.

*   **Implementation**: Centralized in `src/lib/sync/sync-manager.ts`.
*   **Code Pointers**:
    *   [src/stores/article.ts:1-13]() (Importing sync providers).
    *   [src/stores/setting.ts:121-169]() (Sync configuration state).

### Agent Mode
A specialized chat state where the AI can use **Tools** (via MCP or internal functions) to perform actions like creating files, searching notes, or managing folders.

*   **Implementation**: Driven by `AgentHandler` and the `react` logic.
*   **Code Pointers**:
    *   `src/lib/agent/agent-handler.ts`: Core logic for agent loops.
    *   `src/lib/agent/tools/`: Directory containing tool definitions (e.g., `note-tools.ts`, `folder-tools.ts`).

### Skills
**Skills** are user-defined or system-provided scripts (often Node.js or Python) that extend the application's functionality. They are treated as part of the workspace and can be invoked by the AI.

*   **Code Pointers**:
    *   [src/stores/article.ts:24-24]() (Detection of skills folder).
    *   `src/lib/skills/executor.ts`: Logic for running external skill scripts.

---
**Sources**: [src/stores/article.ts](), [src/stores/setting.ts](), [src/app/core/setting/config.tsx](), [src-tauri/Cargo.toml](), [src-tauri/tauri.conf.json]()