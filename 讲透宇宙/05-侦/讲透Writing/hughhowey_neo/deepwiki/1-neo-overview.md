<!-- source: DeepWiki mcp.deepwiki.com · repo hughhowey/neo · page 1 NEO Overview · fetched 2026-11-12 -->

# NEO Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- README.md
- TUTORIAL.md

</details>



NEO is a distraction-free word processor designed specifically for novelists. It prioritizes a "books-first" workflow, treating manuscripts as physical-feeling objects rather than simple text files. The application runs locally, storing all data in plain files on the user's disk without accounts or subscriptions [README.md:1-7]().

The system is built on an Electron-based three-tier architecture, consisting of a main process (`main.js`), a preload bridge (`preload.js`), and a renderer process (`app.js`) [README.md:79-80]().

### Core Philosophy and Design
NEO is governed by a strict set of design rules intended to protect the author's creative flow:
*   **Invisible UI:** Controls fade away until the mouse hovers over them [TUTORIAL.md:50-51]().
*   **No Interruptions:** Features like spellcheck are disabled by default and only appear when explicitly invoked (e.g., via `⌘;`) to prevent "red squiggles" from triggering imposter syndrome mid-sentence [TUTORIAL.md:32-33]().
*   **Words are Never Lost:** Any text removed from the manuscript—such as "Darlings"—is moved to a recoverable location rather than being deleted [CONTRIBUTING.md:24-25]().
*   **Plain Files:** All data is stored as readable HTML and JSON in `~/Documents/NEO Library` [README.md:62-64]().

For a deep dive into these rules and how to contribute, see **[Design Philosophy and Contributing](#1.2)**.

### System Mapping: User Concept to Code Entity
The following diagram bridges the author's conceptual model of the writing environment with the specific code entities and files that manage them.

**Conceptual Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (User Concepts)"
        A["'The Bookshelf'"]
        B["'My Manuscript'"]
        C["'Kill your Darlings'"]
        D["'Placeholders / XXX'"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["#bookshelf-view (index.html)"]
        A2["loadLibrary() (app.js)"]
        
        B1["#editor-view (index.html)"]
        B2["chapterHTML (app.js)"]
        B3["chapters/*.html (Filesystem)"]
        
        C1["darlings.json (Filesystem)"]
        C2["darlings (app.js state)"]
        
        D1["ph-mark (CSS Class)"]
        D2["stickies.json (Filesystem)"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    D --> D1
    D --> D2
```
Sources: [README.md:18-37](), [CONTRIBUTING.md:13-18](), [TUTORIAL.md:10-15]()

### Major Components and Data Flow
NEO operates by coordinating between the UI (Renderer) and the local filesystem (Main) through a secure IPC bridge.

| Component | Responsibility | Primary Files |
| :--- | :--- | :--- |
| **Main Process** | Window management, file I/O, atomic writes, and exports. | `main.js` [CONTRIBUTING.md:13]() |
| **Preload Bridge** | Exposes secure `window.neo` APIs to the renderer. | `preload.js` [CONTRIBUTING.md:14]() |
| **Renderer** | Handles user input, state management, and UI rendering. | `app.js`, `index.html` [CONTRIBUTING.md:15]() |
| **Persistence** | Stores metadata and content in human-readable formats. | `book.json`, `library.json` [CONTRIBUTING.md:18]() |

**Architecture Data Flow**
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant R as Renderer (app.js)
    participant P as Preload (window.neo)
    participant M as Main (main.js)
    participant FS as Filesystem (NEO Library)

    U->>R: Types "Enter" x3
    R->>R: createChapter() logic
    R->>P: window.neo.chapter.write(id, html)
    P->>M: IPC Invoke (chapter:write)
    M->>FS: Atomic Write (chapters/ch2.html)
    FS-->>M: Success
    M-->>R: Update UI state
```
Sources: [README.md:26-28](), [CONTRIBUTING.md:13-15](), [TUTORIAL.md:28-29]()

### Feature Highlights
*   **Smart Input:** The editor automatically converts double hyphens to em dashes, three periods to ellipses, and manages curly quotes [README.md:24-25]().
*   **Structural Navigation:** A triple-Enter shortcut creates a new chapter, while double-Enter creates a section break (`***`) [TUTORIAL.md:28-29]().
*   **Author Management:** Supports multiple pen names, each with its own set of shelves, managed via `library.json` [TUTORIAL.md:16-19]().
*   **Import/Export:** Ingests `.docx`, `.txt`, and `.md` files, and exports to KDP-compliant EPUB 3, Word, and PDF [README.md:50-56]().

To get started with installation and your first book, see **[Getting Started](#1.1)**.

---

