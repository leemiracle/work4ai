<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · page 3 Core Modules · fetched 2026-11-19 -->

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/app/core/layout.tsx](src/app/core/layout.tsx)
- [src/app/core/main/editor/markdown/search-navigation.ts](src/app/core/main/editor/markdown/search-navigation.ts)
- [src/app/globals.css](src/app/globals.css)
- [src/components/search-dialog.tsx](src/components/search-dialog.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)

</details>



This document provides a high-level overview of the primary functional modules within NoteGen. These modules are organized around a three-part workflow: capturing fragmented thoughts (**Recording**), refining them into structured documents (**Writing**), and interacting with them via **AI Dialogue**.

For details on the technical implementation of the Rust backend, see [Tauri Backend](#2.1). For state management details, see [State Management](#2.3).

## Module Overview

NoteGen is structured into two primary feature spaces and several supporting systems. The application redirects users to the most relevant entry point upon startup.

**Primary Core Modules:**
1.  **Recording Module** (`/core/record`): A conversational interface for rapid capture and organization of fragmented knowledge ("Marks").
2.  **Writing Module** (`/core/article`): A file-based Markdown workspace for structured document editing and synchronization.

**Supporting Systems:**
3.  **Search System**: A unified search interface for both database-stored marks and file-system-stored articles.
4.  **Image Management**: A centralized gallery and hosting system for managing media assets.

### Core Workflow: Capture to Composition

The application bridges the gap between messy capture and structured output through the interaction of these modules.

| Stage | Module | Code Entity / Store | Data Type |
| :--- | :--- | :--- | :--- |
| **Capture** | Recording | `useMarkStore`, `useChatStore` | SQLite Records (Marks) |
| **Organize** | Recording (Gen Mode) | `MarkGen`, `useTagStore` | Tagged Collections |
| **Refine** | Writing | `useArticleStore`, `MdEditor` | Markdown Files (.md) |
| **Sync** | Writing | `git` integration in Store | Remote Repositories |

Sources: [README.md:47-56](), [src/app/core/layout.tsx:47-57]()

## Core Module Architecture

The following diagram illustrates how the frontend components associate with specific stores and backend capabilities.

```mermaid
graph TD
    subgraph "Frontend [Next.js / src/app/core/]"
        direction TB
        subgraph "Recording_Space [record/]"
            ChatInput["ChatInput [chat-input.tsx]"]
            MarkGen["MarkGen [mark-gen.tsx]"]
            ClipMon["ClipboardMonitor [clipboard-monitor.tsx]"]
        end

        subgraph "Writing_Space [article/]"
            MdEditor["MdEditor [md-editor.tsx]"]
            FileManager["FileManager [file-manager.tsx]"]
        end
        
        SearchDialog["SearchDialog [search-dialog.tsx]"]
    end

    subgraph "State_Layer [src/stores/]"
        MarkStore["useMarkStore"]
        ChatStore["useChatStore"]
        ArticleStore["useArticleStore"]
    end

    subgraph "Data_Layer"
        SQLite["SQLite DB [tauri-plugin-sql]"]
        FS["Local File System [tauri-plugin-fs]"]
        VectorDB["Vector DB [useVectorStore]"]
    end

    ChatInput --> ChatStore
    MarkGen --> MarkStore
    ClipMon --> MarkStore
    MdEditor --> ArticleStore
    FileManager --> ArticleStore
    
    ChatStore --> SQLite
    MarkStore --> SQLite
    ArticleStore --> FS
    SearchDialog --> ArticleStore
    SearchDialog --> MarkStore
    ChatStore -.-> VectorDB
```

Sources: [src/app/core/layout.tsx:62-85](), [src-tauri/src/lib.rs:17-27](), [src/components/search-dialog.tsx:63-66]()

---

## Recording Module

The **Recording Module** is designed for high-velocity information capture. It uses a "Mark" system to store fragmented text, images, and links without requiring immediate organization into files.

*   **Chat Interface**: Provides AI-powered dialogue where messages can be converted into persistent marks.
*   **Mark System**: Captures content from the clipboard, manual input, or AI processing (OCR/STT).
*   **Tag Management**: Organizes marks into hierarchical categories using a SQLite backend.
*   **Input Modes**: Supports standard Chat, Translation, and "Gen" (Organization) modes.

For details, see [Recording Module](#3.1).

Sources: [src/app/core/record/chat/chat-input.tsx:29-271](), [src/app/core/record/chat/input-mode-select.tsx:12-58]()

---

## Writing Module

The **Writing Module** is a full-featured Markdown workspace. Unlike the database-centric Recording module, this module operates directly on the local file system.

*   **File Management**: A recursive file tree supporting standard CRUD operations and Git-based synchronization.
*   **Markdown Editor**: Powered by Vditor, providing WYSIWYG editing, math formulas, and flowcharts.
*   **AI Extensions**: Context-aware tools integrated into the editor toolbar for polishing, continuing, or translating text.
*   **Synchronization**: Automated backup and versioning via GitHub, Gitee, or GitLab.

For details, see [Writing Module](#3.2).

Sources: [src/app/core/article/md-editor.tsx:27-469](), [src/stores/article.ts:219-399]()

---

## Supporting Systems

### Image Management
Centralizes media handling across the app. It supports local path resolution for Markdown files and integrates with image hosting services (e.g., GitHub, PicGo) to ensure notes remain portable.
For details, see [Image Management](#3.3).

Sources: [src/app/core/layout.tsx:36-36]()

### Search System
A unified search interface implemented using a combination of the Rust backend's parallel processing and frontend fuzzy matching. It allows users to search across both the SQLite database (marks) and the local file system (articles) simultaneously.

```mermaid
sequenceDiagram
    participant UI as SearchDialog
    participant RS as Rust Backend (Fuzzy Search)
    participant DB as SQLite (Marks)
    participant FS as File System (Articles)

    UI->>DB: Fetch allMarks
    UI->>FS: Fetch allArticle
    UI->>RS: Perform Fuzzy Match (Search Query)
    RS-->>UI: Return Ranked Results
    UI->>UI: Highlight Matches
```

For details, see [Search System](#3.4).

Sources: [src/components/search-dialog.tsx:135-208](), [src-tauri/Cargo.toml:33-33]()

---

## Module Interactions

The modules are bridged by the `RootLayout` which manages global shortcuts and initialization.

| Action | Source Module | Target Module | Mechanism |
| :--- | :--- | :--- | :--- |
| **Convert Mark** | Recording | Writing | `MarkGen` creates `.md` file in Article workspace |
| **Reference File** | Writing | Recording | `FileLink` provides file context to AI Chat |
| **Search Global** | Any | Search | `Cmd/Ctrl + F` triggers `SearchDialog` |
| **Quick Record** | Global | Recording | Global shortcut captures to `useMarkStore` |

Sources: [src/app/core/layout.tsx:121-142](), [src/app/core/layout.tsx:75-76]()

---

