# Page: NEO Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- TUTORIAL.md
- index.html

</details>



This page covers the installation, initial configuration, and primary navigation of the NEO word processor. It details the first-run experience, the "Bookshelf" metaphor, and the distraction-free editor interface.

## Installation

NEO is a cross-platform Electron application. Users can install it via pre-built binaries or build it from source.

| Platform | Installation Method |
| :--- | :--- |
| **macOS** | Download `.dmg` (Intel or Apple Silicon). Drag `NEO.app` to `/Applications`. [README.md:13-13](), [TUTORIAL.md:5-5]() |
| **Windows** | Run the `.exe` standalone or the setup installer. [README.md:14-14](), [TUTORIAL.md:6-6]() |
| **Source** | `git clone`, `npm install`, then `npm start`. [README.md:70-75]() |

### Build and Package Implementation
The build process is managed by `electron-builder`, targeting macOS (DMG/ZIP), Windows (NSIS/Portable), and Linux (AppImage). [README.md:77-77]()

## First-Run Setup

Upon the first launch, NEO triggers a modal setup process defined in `index.html` under `#firstrun` [index.html:26-67](). This process captures user preferences that shape the writing environment.

### 1. Identity and Writing Style
The user is prompted for their primary author name and an optional pen name [index.html:31-36](). These are stored in `library.json` and used for title page generation [TUTORIAL.md:8-8]().

Users must choose between two creative workflows:
*   **Pantser**: New books default to a blank manuscript page [TUTORIAL.md:8-8]().
*   **Plotter**: New books default to the **Outline** tab [index.html:44-47]().

### 2. Typography and Aesthetics
The second step (`#fr-step2`) allows users to select a body typeface and a drop-cap style [index.html:51-64](). A live preview is rendered in `#fr-sample-text` to show the chosen font and drop-cap combination [index.html:54-56]().

### Data Flow: Setup to Storage
The following diagram illustrates how first-run data is captured in the UI and persisted to the local filesystem via the IPC bridge.

**First-Run Data Flow**
```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        UI["#firstrun Modal"] -- "User Input" --> STATE["Global 'library' Object"]
        STATE -- "window.neo.jsonWrite('library.json', library)" --> IPC["IPC Bridge"]
    end

    subgraph "Main Process (main.js)"
        IPC -- "ipcMain.handle('json:write')" --> FS["fs.writeFileSync"]
        FS --> FILE["~/Documents/NEO Library/library.json"]
    end
```
**Sources:** [index.html:26-67](), [TUTORIAL.md:8-8](), [README.md:79-79]()

## The Bookshelf (Library View)

The primary interface for NEO is the **Bookshelf View** (`#bookshelf-view`), which presents projects as physical books rather than a file list [README.md:18-20]().

### Key Components
*   **Shelves**: Containers for books that can be renamed or reordered [TUTORIAL.md:14-14]().
*   **Books**: Individual projects displaying cover art and progress bars [README.md:20-20]().
*   **Author Chip**: An element (`#author-chip`) that allows switching between different pen names/identities [index.html:17-17](), [TUTORIAL.md:18-18]().

### Interactions
*   **Create**: Click the dashed rectangle (`+`) to initialize a new book folder and `book.json` [TUTORIAL.md:12-12]().
*   **Organize**: Drag-and-drop books between shelves or reorder shelves [README.md:20-20]().
*   **Cover Art**: Right-click to refresh the gradient or drag a 2:3 ratio image onto a book to set custom art [TUTORIAL.md:14-14](), [README.md:44-44]().

**Bookshelf Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        B["Book"]
        S["Shelf"]
        A["Author/Pen Name"]
    end

    subgraph "Code Entities (app.js / main.js)"
        B --> ID["book.id (UUID)"]
        B --> DIR["/NEO Library/book-{id}/"]
        S --> L_SHELVES["library.shelves[]"]
        A --> L_AUTHORS["library.authors[]"]
        A --> CHIP["#author-chip (DOM)"]
    end
```
**Sources:** [index.html:12-23](), [TUTORIAL.md:12-18](), [README.md:18-20]()

## The Editor (Writing View)

The Editor (`#editor-view`) is designed for "invisible UI," where controls fade out during active writing [README.md:24-24]().

### Structural Navigation
*   **Nav Pane (Left)**: Triggered by `#nav-hotzone`, it contains the chapter list and word counts [index.html:72-77]().
*   **Side Pane (Right)**: Triggered by `#side-hotzone`, it displays "Notes & Comments" and "Stickies" (placeholders) [index.html:79-87]().
*   **Bottom Bar**: Contains tabs for **Manuscript**, **Notes**, **Outline**, and **Darlings**, along with word counters [index.html:109-122]().

### Writing Mechanics (The "Enter" Logic)
NEO uses a specific keyboard handler for the `Enter` key to minimize UI interaction:
1.  **Single Enter**: New paragraph.
2.  **Double Enter**: Inserts a `***` section break [README.md:28-28](), [TUTORIAL.md:28-28]().
3.  **Triple Enter**: Creates a new, automatically numbered chapter [README.md:28-28](), [TUTORIAL.md:28-28]().

### Smart Features
*   **Smart Substitutions**: Automatic conversion of `--` to em dashes (—) and `...` to ellipses (…) [README.md:24-24](), [TUTORIAL.md:30-30]().
*   **Placeholders (Stickies)**: `⌘⇧X` drops a marker and opens a note in the `#side-pane` [README.md:36-36](), [TUTORIAL.md:36-36]().
*   **Darlings**: Dragging selected text to the **Darlings** tab removes it from the manuscript but saves it for later restoration [README.md:32-32](), [TUTORIAL.md:42-42]().

**Sources:** [index.html:70-138](), [TUTORIAL.md:22-50](), [README.md:22-40]()

---

# Page: Design Philosophy and Contributing

# Design Philosophy and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- README.md

</details>



This page outlines the core principles governing the development of NEO, the technical constraints for new features, and the practical workflows for contributors. NEO is an opinionated word processor designed specifically for long-form fiction authors, prioritizing flow and data integrity over feature density.

## Core Design Philosophy

NEO is built on four non-negotiable pillars that distinguish it from general-purpose text editors or complex project management tools like Scrivener.

### 1. Zero Interruptions
The writing environment must remain static while the author is typing. NEO prohibits any UI element that could trigger "imposter syndrome" or break focus.
*   **No squiggles:** Spellcheck is only invoked manually; it never appears during active composition [README.md:24-25]().
*   **No popups:** Notifications, update prompts, or modal interruptions are forbidden during the writing process [CONTRIBUTING.md:22-22]().

### 2. Invisible UI
To maximize immersion, the interface follows a "fade-on-idle" pattern.
*   **Contextual Controls:** Navigation panes, sidebars, and formatting buttons fade out during typing and only reappear when the mouse moves over their respective hotzones [README.md:23-24](), [CONTRIBUTING.md:23-23]().
*   **Visual Manuscript:** The editor is styled to look like a physical book page, including drop-caps and proper typesetting, rather than a digital document [README.md:5-5]().

### 3. Words are Never Lost
Any action that removes text from the primary manuscript must provide a recovery path.
*   **Darlings:** Instead of deleting "beautiful-but-in-the-way" passages, authors drag them to the Darlings tab. These are stored in `darlings.json` and can be restored to their exact original location [README.md:30-32]().
*   **Placeholders:** The `⌘⇧X` shortcut creates a non-destructive sticky note and marker (`ph-mark`) to track required edits without deleting the context [README.md:34-36]().

### 4. Plain Files and Transparency
NEO rejects proprietary formats and databases in favor of a human-readable filesystem.
*   **Open Formats:** Books are stored as standard folders containing HTML chapters and JSON metadata [README.md:63-65]().
*   **Future-Proofing:** By avoiding databases, NEO ensures that an author's work remains accessible even if the application is no longer running [CONTRIBUTING.md:24-25]().

**Sources:** [README.md:22-37](), [README.md:63-65](), [CONTRIBUTING.md:21-25]()

---

## Technical Architecture Overview

NEO utilizes a three-tier Electron architecture. Contributors must respect the boundaries between these layers to maintain security and stability.

### System Entity Mapping

| Entity | Code Implementation | Responsibility |
| :--- | :--- | :--- |
| **Main Process** | `main.js` | Filesystem access, window management, native menus, and backups [CONTRIBUTING.md:13-13](). |
| **Preload Bridge** | `preload.js` | Secure IPC (Inter-Process Communication) gateway [CONTRIBUTING.md:14-14](). |
| **Renderer Process** | `app.js` | UI logic, editor behavior, search, and state management [CONTRIBUTING.md:15-15](). |
| **Styling** | `styles.css` | All visual definitions and CSS variables [CONTRIBUTING.md:16-16](). |

### Data Flow: Save and Recovery
The following diagram illustrates how user input moves from the `app.js` editor to the physical disk, adhering to the "Words are never lost" philosophy.

**Manuscript Persistence Flow**
```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        A["User Types in Editor"] --> B["scheduleChapterSave()"]
        B --> C["flushAllSaves()"]
    end

    subgraph "Preload Bridge (preload.js)"
        C --> D["window.neo.chapterWrite()"]
    end

    subgraph "Main Process (main.js)"
        D --> E["IPC Handler: chapter:write"]
        E --> F["Atomic Write (.tmp -> rename)"]
        F --> G[("chapters/*.html")]
    end

    subgraph "Safety Layer"
        G --> H["Daily ZIP Backup"]
        H --> I[("Backups/backup-date.zip")]
    end
```
**Sources:** [CONTRIBUTING.md:13-18](), [README.md:79-80]()

---

## Contribution Guidelines

### The High Bar for Features
Before submitting a Pull Request for a new feature, evaluate it against the "Working Author" test: *Does this help finish a book, or is it just "cool" bloat?* [CONTRIBUTING.md:7-8]().

**Preferred Contributions:**
*   Bug fixes and performance optimizations.
*   Improved precision for `.docx` and `.epub` imports/exports.
*   Accessibility improvements.
*   Platform-specific polish for Windows and Linux [CONTRIBUTING.md:9-10]().

### Development Setup
1.  **Environment:** Requires [Node.js](https://nodejs.org).
2.  **Installation:** `npm install` [README.md:73-73]().
3.  **Execution:** `npm start` [README.md:74-74]().
4.  **Packaging:** Use `npm run package` (macOS), `npm run package:win` (Windows), or `npm run package:all` [README.md:77-77]().

### Bug Reporting and Error Logs
NEO maintains a global error log to capture crashes and unhandled exceptions. When reporting an issue, contributors must provide:
1.  **Operating System:** (e.g., macOS Silicon, Windows 11).
2.  **Reproduction Steps:** What you did and what happened.
3.  **Error Log Tail:** The last 20-50 lines of `~/Documents/NEO Library/neo-errors.log` [CONTRIBUTING.md:32-32]().

### Pull Request (PR) Requirements
*   **Focus:** One feature or fix per PR [CONTRIBUTING.md:30-30]().
*   **Author-Centric Descriptions:** Describe changes in terms of user-facing behavior rather than just technical implementation [CONTRIBUTING.md:31-31]().

**Sources:** [README.md:70-77](), [CONTRIBUTING.md:5-10](), [CONTRIBUTING.md:29-32]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- README.md
- package.json

</details>



NEO is built on a three-tier Electron architecture designed for local-first, distraction-free writing. The application strictly separates system-level operations (file I/O, window management) from the user interface and document logic. Data is stored as a collection of plain files (HTML and JSON) within a structured `NEO Library` directory, ensuring that "words are never lost" even if the application is not running [CONTRIBUTING.md:21-25]().

### The Three-Tier Model

NEO follows the standard Electron security and process model, consisting of three primary layers:

1.  **Main Process (`main.js`)**: The privileged process that manages the application lifecycle, native windows, and direct filesystem access.
2.  **Preload Bridge (`preload.js`)**: A secure gateway using `contextBridge` to expose a specific, limited API (`window.neo`) to the renderer.
3.  **Renderer Process (`app.js`)**: The unprivileged UI layer where the writing environment, bookshelf, and editor logic reside.

### System Communication Diagram
The following diagram illustrates how the three processes interact to perform core tasks like saving a chapter or handling menu commands.

**NEO Process Interaction Map**
```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        UI["UI Layer / Event Listeners"]
        State["Global State (library, book, chapterHTML)"]
        SaveLogic["scheduleChapterSave()"]
    end

    subgraph "Preload Bridge (preload.js)"
        BridgeAPI["window.neo API"]
        IPCExposed["ipcRenderer.invoke / .on"]
    end

    subgraph "Main Process (main.js)"
        Handlers["IPC Handlers (library:*, chapter:*, book:*)"]
        FS["Node.js fs (atomic writes)"]
        Win["BrowserWindow & Menu"]
    end

    UI --> SaveLogic
    SaveLogic -- "window.neo.writeChapter()" --> BridgeAPI
    BridgeAPI -- "ipcRenderer.invoke('chapter:write')" --> Handlers
    Handlers --> FS
    Win -- "webContents.send('menu-command')" --> IPCExposed
    IPCExposed -- "onMenu callback" --> UI
```
**Sources:** [main.js:6-6](), [preload.js:1-5](), [app.js:15-16](), [CONTRIBUTING.md:12-16]()

---

### 2.1 Main Process (`main.js`)
The **Main Process** is the backbone of NEO. It is responsible for creating the application window, defining the native menus, and handling all sensitive operations that require Node.js integration. It implements a robust IPC (Inter-Process Communication) catalogue that the renderer uses to interact with the filesystem.

Key responsibilities include:
*   **Window Management**: Initializing the `BrowserWindow` and managing its state.
*   **Filesystem Operations**: Managing the `NEO Library` directory structure and performing atomic file writes to prevent data corruption.
*   **IPC Catalogue**: Handling requests such as `library:read`, `book:create`, `chapter:write`, and `export:save`.
*   **Error Logging**: Capturing global exceptions and writing them to `neo-errors.log`.

For details, see [Main Process (main.js)](#2.1).

**Sources:** [main.js:1-13](), [CONTRIBUTING.md:13-13]()

---

### 2.2 Preload Bridge (`preload.js`)
The **Preload Bridge** serves as the security boundary between the privileged Main process and the unprivileged Renderer. By using Electron's `contextBridge`, NEO ensures the UI cannot access dangerous Node.js modules directly.

Key features:
*   **`window.neo` API**: A strictly defined object available to the renderer containing methods for every IPC call (e.g., `window.neo.readLibrary()`).
*   **Domain-Action Naming**: All IPC calls follow a `domain:action` convention (e.g., `chapter:read`, `cover:set`).
*   **Menu Bus**: Provides the `onMenu` listener that allows the Main process to send commands (like "Save" or "New Chapter") down to the UI.

For details, see [Preload Bridge (preload.js)](#2.2).

**Sources:** [preload.js:1-37](), [CONTRIBUTING.md:14-14]()

---

### 2.3 Renderer Process (`app.js`)
The **Renderer Process** contains the entirety of NEO's user interface and writing logic. It manages the application's global state, including the currently loaded library, the active book, and the content of the manuscript.

Key subsystems:
*   **Document Lifecycle**: Manages the "flush-on-blur" and periodic autosave strategies to ensure no text is lost.
*   **Input Handling**: Implements "Smart Keys" for automatic formatting (curly quotes, em dashes) and the unique Enter-key workflow (1x New Para, 2x Section Break, 3x New Chapter).
*   **State Management**: Tracks darlings, stickies, and word count goals in real-time.

For details, see [Renderer Process (app.js)](#2.3).

**Sources:** [app.js:1-20](), [CONTRIBUTING.md:15-15](), [README.md:26-28]()

---

### 2.4 UI Structure (`index.html`)
The **UI Structure** defines the visual skeleton of the application. NEO uses a single-page architecture that toggles between two primary views: the **Bookshelf** and the **Editor**.

**UI Entity to Code Mapping**
```mermaid
graph LR
    subgraph "HTML Structure (index.html)"
        BS["#bookshelf-view"]
        EV["#editor-view"]
        NP["#nav-pane (Chapter List)"]
        SP["#side-pane (Stickies/Notes)"]
        PS["#paper-scroll"]
        AP["#aux-paper (Outline/Darlings)"]
    end

    subgraph "CSS Components (styles.css)"
        Vars[":root --paper, --ink"]
        Sheet[".sheet (Manuscript Page)"]
        Ghost[".ghost-para (Outline Prompts)"]
    end

    BS --- Vars
    EV --- PS
    PS --- Sheet
    EV --- NP
    EV --- SP
    EV --- AP
    AP --- Ghost
```

Key UI components:
*   **Bookshelf View**: Displays books as interactive covers with progress bars.
*   **Editor View**: A centered "Paper" layout designed for focus, featuring auto-hiding navigation and side panes.
*   **Auxiliary Tabs**: Dedicated spaces for the Outline, Darlings, and Research notes.

For details, see [UI Structure (index.html)](#2.4).

**Sources:** [index.html:1-50](), [CONTRIBUTING.md:16-17](), [README.md:18-24]()

---

# Page: Main Process (main.js)

# Main Process (main.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- main.js

</details>



The **Main Process** in NEO serves as the application's foundation, responsible for window lifecycle management, native platform integration, and all direct filesystem operations. It acts as the privileged backend that the Renderer process interacts with via the `preload.js` bridge.

## Window and Lifecycle Management

The main process initializes the Electron environment and configures Chromium's behavior to suit a writing environment. Notably, it disables "smart delete" (which often causes unwanted whitespace manipulation or character duplication on macOS) to ensure text deletions remain literal [main.js:10-12]().

### Global Error Logging
NEO maintains a persistent error log, `neo-errors.log`, located in the library root. This log captures `uncaughtException` and `unhandledRejection` events, providing a "safety valve" for debugging crashes in production [CONTRIBUTING.md:32-32]().

## NEO Library Filesystem Layout

NEO follows a "Plain Files" philosophy, eschewing databases for a transparent, human-readable directory structure [CONTRIBUTING.md:22-25](). The library is rooted at `~/Documents/NEO Library` [main.js:19-20]().

### The Library Root
| File/Folder | Purpose |
| :--- | :--- |
| `library.json` | Global state: author name, pen names, theme preference, and shelf organization [main.js:24-31](). |
| `_catalog.txt` | A human-readable index mapping folder IDs to book titles, regenerated on every change [main.js:43-62](). |
| `book-ID/` | Individual book directories, slugged by title for readability in system file explorers [main.js:101-106](). |

### The Book Folder Structure
Each book is a self-contained directory [main.js:98-98]():
*   `book.json`: Metadata (title, author, word goals, chapter order) [main.js:109-121]().
*   `chapters/`: A subdirectory containing individual `.html` files for every chapter [main.js:108-108]().
*   `notes.html` / `outline.html`: Auxiliary HTML files for the side-tabs [main.js:122-123]().
*   `darlings.json`: Deleted text snippets preserved according to the "words are never lost" rule [main.js:124-124]().
*   `stickies.json`: Persistent comments and placeholders [main.js:125-125]().

### Atomic File Writes
To prevent data corruption during crashes or power failures, NEO uses an **atomic-ish write pattern** for JSON files. Data is first written to a `.tmp` file, which is then renamed to the target filename using `fs.renameSync` [main.js:76-80]().

## IPC Handler Catalogue

The Main process exposes a suite of handlers via `ipcMain.handle`, forming the API used by the renderer to persist data.

### Library & Metadata Handlers
*   `library:read` / `library:write`: Manages the global `library.json` and triggers `writeCatalog()` [main.js:86-96]().
*   `book:create`: Generates a new book folder structure with a unique ID and initial files [main.js:99-127]().
*   `book:readMeta` / `book:writeMeta`: Updates the specific `book.json` for a project [main.js:129-138]().

### Content Handlers
*   `chapter:read` / `chapter:write`: Accesses individual chapter HTML files within the `chapters/` subfolder [main.js:140-154]().
*   `chapter:delete`: Removes a chapter file from disk [main.js:156-160]().
*   `aux:read` / `aux:write`: Manages `notes.html` and `outline.html` [main.js:162-175]().
*   `json:read` / `json:write`: Generic handlers for `darlings.json` and `stickies.json` [main.js:177-184]().

### Administrative Handlers
*   `book:delete`: Triggers a native confirmation dialog before removing a book directory [main.js:186-189]().

## Data Flow Diagrams

### Natural Language to Code Entity: Persistence Layer
This diagram maps the conceptual "Save" action to the specific internal functions and file operations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Writer saves a Chapter"]
        B["Writer updates Book Title"]
    end

    subgraph "Code Entity Space (main.js)"
        A --> C["ipcMain.handle('chapter:write')"]
        C --> D["fs.writeFileSync(chapterPath, html)"]
        
        B --> E["ipcMain.handle('book:writeMeta')"]
        E --> F["writeJSON(bookJsonPath, meta)"]
        F --> G["fs.renameSync(tmp, file)"]
        E --> H["writeCatalog()"]
    end
```
**Sources:** [main.js:133-138](), [main.js:149-154](), [main.js:76-80]()

### System Component Mapping: Library Initialization
This diagram tracks how the system initializes the physical library on disk during the first run.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Start["app.on('ready')"] --> EL["ensureLibrary()"]
        EL --> Dir["fs.mkdirSync(LIBRARY_DIR)"]
        EL --> File["fs.writeFileSync(LIBRARY_FILE, seed)"]
        
        BC["book:create"] --> BD["fs.mkdirSync(bookDir)"]
        BD --> CH["fs.mkdirSync(chaptersDir)"]
        BD --> META["writeJSON('book.json')"]
    end

    subgraph "Filesystem Space"
        Dir --- D1["~/Documents/NEO Library/"]
        File --- F1["library.json"]
        META --- F2["book-slug-id/book.json"]
    end
```
**Sources:** [main.js:19-34](), [main.js:99-127]()

## Platform-Specific Logic

The main process handles environmental differences to ensure a consistent writing experience:
1.  **Library Pathing:** Uses `os.homedir()` combined with `Documents` to establish a cross-platform root [main.js:19-20]().
2.  **Input Behavior:** Specifically targets Chromium's `blink-settings` to disable `smartInsertDeleteEnabled`, preventing the browser from guessing intent during text manipulation [main.js:10-12]().
3.  **Cataloging:** The `writeCatalog()` function uses `localeCompare` for shelf sorting, ensuring the human-readable index respects local language sorting rules [main.js:58-58]().

**Sources:**
*   `main.js:1-189`
*   `CONTRIBUTING.md:1-33`

---

# Page: Preload Bridge (preload.js)

# Preload Bridge (preload.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- main.js
- preload.js

</details>



The **Preload Bridge** serves as the secure intermediary between the isolated Renderer process (the UI) and the Main process (the operating system and filesystem). NEO utilizes Electron's `contextBridge` to expose a restricted, type-safe API to the frontend while keeping sensitive Electron modules like `ipcRenderer` out of the global scope.

## Security Model and contextBridge

NEO implements a strict security boundary by using `contextBridge.exposeInMainWorld` [preload.js:3](). This ensures that the Renderer process cannot access the full `ipcRenderer` module, preventing potential Cross-Site Scripting (XSS) attacks from gaining unrestricted access to the user's filesystem.

Instead of exposing the entire IPC module, the bridge defines a specific `window.neo` object containing a fixed set of functions. Each function acts as a wrapper that triggers a specific IPC channel.

### Data Flow Diagram: Renderer to Main
The following diagram illustrates how a call in the UI (e.g., saving a chapter) traverses the bridge to reach the filesystem logic in the Main process.

"IPC Invocation Flow"
```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        A["UI Event"] --> B["window.neo.writeChapter(bookId, chId, html)"]
    end

    subgraph "Preload Bridge (preload.js)"
        B --> C["ipcRenderer.invoke('chapter:write', ...)"]
    end

    subgraph "Main Process (main.js)"
        C --> D["ipcMain.handle('chapter:write')"]
        D --> E["fs.writeFileSync()"]
    end
```
**Sources:** [preload.js:13](), [main.js:149-154]()

## The `window.neo` API Surface

The bridge exposes the following methods to the Renderer process, categorized by their domain of influence.

### Library and Book Management
These methods handle the global library state and individual book metadata.

| Function | IPC Channel | Description |
| :--- | :--- | :--- |
| `readLibrary()` | `library:read` | Reads the global `library.json` file [preload.js:4](). |
| `writeLibrary(data)` | `library:write` | Persists global settings and shelf structures [preload.js:5](). |
| `createBook(meta)` | `book:create` | Initializes a new book folder and standard files [preload.js:7](). |
| `readBookMeta(bookId)` | `book:readMeta` | Reads the `book.json` for a specific book [preload.js:8](). |
| `writeBookMeta(id, meta)` | `book:writeMeta` | Updates book-level metadata (title, author, goals) [preload.js:9](). |

### Content Persistence
These methods manage the actual manuscript content (HTML) and auxiliary data.

| Function | IPC Channel | Description |
| :--- | :--- | :--- |
| `readChapter(bookId, chId)` | `chapter:read` | Loads a specific chapter HTML file [preload.js:12](). |
| `writeChapter(bookId, chId, html)` | `chapter:write` | Saves chapter content to the `chapters/` folder [preload.js:13](). |
| `readAux(bookId, name)` | `aux:read` | Reads `notes.html` or `outline.html` [preload.js:16](). |
| `writeAux(bookId, name, html)` | `aux:write` | Writes `notes.html` or `outline.html` [preload.js:17](). |
| `readJSON(bookId, name, fallback)` | `json:read` | Reads structured data like `darlings.json` [preload.js:19](). |
| `writeJSON(bookId, name, data)` | `json:write` | Writes structured data like `stickies.json` [preload.js:20](). |

### System and Media
| Function | IPC Channel | Description |
| :--- | :--- | :--- |
| `pickCover()` | `cover:pick` | Opens a native dialog to select an image [preload.js:27](). |
| `setCover(bookId, path)` | `cover:set` | Copies a selected image into the book folder [preload.js:28](). |
| `pathForFile(file)` | `webUtils.getPathForFile` | Resolves the native path for dropped files [preload.js:32](). |
| `logError(msg)` | `log:error` | Routes UI errors to the main process error log [preload.js:24](). |

**Sources:** [preload.js:3-37](), [main.js:86-184]()

## IPC Naming Convention

NEO uses a `domain:action` naming convention for all IPC communication [preload.js:4-34](). This helps organize the diverse set of filesystem operations into logical groups:

*   **`library:`**: Global operations affecting all books or shelves.
*   **`book:`**: Operations targeting a specific book folder or `book.json`.
*   **`chapter:`**: Operations targeting individual `.html` files in the `chapters/` subdirectory.
*   **`aux:`**: Operations targeting the standard auxiliary HTML files (`notes`, `outline`).
*   **`json:`**: Generic operations for book-specific JSON stores (`darlings`, `stickies`).
*   **`cover:`**: Operations for book cover image management.
*   **`import:`/`export:`**: Operations for data ingestion and manuscript generation.

## Menu Callback Mechanism

Unlike the `invoke` methods which are initiated by the Renderer, the `onMenu` function facilitates communication from the Main process to the Renderer (e.g., when a user clicks a menu item like "New Chapter" or "Toggle Night Mode").

"Main-to-Renderer Menu Dispatch"
```mermaid
sequenceDiagram
    participant M as Main Process (main.js)
    participant P as Preload Bridge (preload.js)
    participant R as Renderer (app.js)

    Note over M: User clicks "New Chapter" in Native Menu
    M->>P: ipcRenderer.send('menu', 'new-chapter')
    P->>R: cb('new-chapter')
    Note over R: handleMenuCommand('new-chapter')
```

The bridge implements this using `ipcRenderer.on` [preload.js:36](). The Renderer registers a single callback function via `window.neo.onMenu(callback)`, which receives a string message identifying the menu command.

**Sources:** [preload.js:36](), [main.js:5]()

---

# Page: Renderer Process (app.js)

# Renderer Process (app.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- app.js

</details>



The Renderer Process, primarily driven by `app.js`, serves as the central controller for the NEO client-side application. It manages the global application state, handles user interactions within the bookshelf and editor views, and coordinates communication with the Main Process via the `window.neo` bridge.

## Application State and Global Variables

The application maintains a centralized state to manage the library, the active book, and various editor-specific metadata. This state is volatile and is periodically flushed to the filesystem through IPC calls.

| Variable | Description | Source |
| :--- | :--- | :--- |
| `library` | The deserialized content of `library.json`, containing author info and shelf data. | [app.js:6-6]() |
| `book` | Metadata for the currently active book (from `book.json`). | [app.js:7-7]() |
| `chapterHTML` | A map of `chapterId` to raw HTML strings loaded at book opening. | [app.js:8-8]() |
| `stickies` | An array of sticky note objects `[{id, chapterId, text, resolved}]`. | [app.js:9-9]() |
| `darlings` | Deleted text snippets preserved for recovery. | [app.js:10-10]() |
| `saveTimers` | A collection of active `setTimeout` references for debounced saving. | [app.js:14-14]() |

**Sources:** [app.js:6-14]()

## Entrypoint and Library Loading

The application initializes via `loadLibrary`, which acts as the primary entrypoint. It resolves the library path, reads the global configuration, and determines if the user needs to be presented with the "First Run" onboarding experience.

1.  **Path Resolution:** Calls `window.neo.libraryPath()` to locate the `NEO Library` directory [app.js:122-122]().
2.  **State Hydration:** Reads `library.json` via `window.neo.readLibrary()` [app.js:123-123]().
3.  **Onboarding Check:** If `library.firstRunDone` is false, it triggers `showFirstRun()` to collect author names and font preferences [app.js:124-126]().
4.  **UI Rendering:** Invokes `renderShelves()` to display the bookshelf view [app.js:127-127]().

**Sources:** [app.js:121-128]()

## System Integration Bridge

The Renderer Process interacts with the underlying operating system and filesystem exclusively through the `window.neo` bridge, defined in the preload script. This ensures a secure separation between the web environment and Node.js capabilities.

### Bridge Call Examples
*   **Library Access:** `window.neo.readLibrary()` [app.js:123-123]().
*   **Pathing:** `window.neo.libraryPath()` [app.js:122-122]().
*   **Platform Detection:** The application uses `navigator.platform` to determine if it should display Mac-specific (⌘) or PC-specific (Ctrl) keyboard shortcuts [app.js:20-25]().

### The `onMenu` Command Bus
The application listens for menu commands (like "New Book", "Export", or "Find") dispatched from the Main Process. These are handled by a central command bus that routes the request to the appropriate UI logic.

### Relationship Diagram: Renderer to Code Entities
This diagram maps high-level system concepts to the specific code entities in `app.js` and `preload.js`.

```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        [State_Variables] --> |"Manages"| [library_var]
        [State_Variables] --> |"Manages"| [book_var]
        [State_Variables] --> |"Manages"| [chapterHTML_var]
        
        [Entrypoint] --> [loadLibrary_func]
        [loadLibrary_func] --> [showFirstRun_func]
        [loadLibrary_func] --> [renderShelves_func]
    end

    subgraph "Preload Bridge (preload.js)"
        [window_neo_API] --> [readLibrary_bridge]
        [window_neo_API] --> [libraryPath_bridge]
    end

    [loadLibrary_func] -.-> |"IPC Invoke"| [readLibrary_bridge]
    [loadLibrary_func] -.-> |"IPC Invoke"| [libraryPath_bridge]

    style [library_var] stroke-dasharray: 5 5
    style [book_var] stroke-dasharray: 5 5
```
**Sources:** [app.js:6-10](), [app.js:121-128](), [CONTRIBUTING.md:13-15]()

## UI Utilities and Modals

The application uses custom-built, non-intrusive modals and toast notifications to maintain the "invisible UI" philosophy.

*   **`askInput(title, placeholder, value)`**: A Promise-based modal for simple text input (e.g., renaming a chapter) [app.js:27-53]().
*   **`optionModal(title, message, options)`**: A selection modal used for branching logic, such as choosing export formats or confirming deletions [app.js:56-82]().
*   **`toast(msg, ms)`**: Displays transient hints in the `#hint` element without stealing focus [app.js:84-90]().

**Sources:** [app.js:27-90]()

## Subsystem Overviews

The complexity of the Renderer Process is divided into several specialized subsystems.

### Document Lifecycle and Persistence
NEO employs a "words are never lost" strategy. The renderer manages debounced saves for both chapter content and book metadata. It includes a structural undo system that takes snapshots of the manuscript's organization to prevent accidental chapter deletions or reorderings.
*   For details, see [Document Lifecycle and Persistence](#2.3.1).

### Editor Input Handling
The editor uses a standard `contenteditable` div but overrides default browser behavior for professional writing needs. This includes "Smart Keys" for typography (dashes, ellipses), custom paragraph break logic (Enter/Shift+Enter), and "Typewriter Scroll" to keep the active line centered.
*   For details, see [Editor Input Handling and Smart Keys](#2.3.2).

### Data Flow Diagram
This diagram illustrates how data flows from the user's input to the filesystem through the renderer's state management.

```mermaid
graph LR
    [User_Input] --> [Editor_DOM]
    [Editor_DOM] --> |"Debounced Save"| [chapterHTML_map]
    [chapterHTML_map] --> |"IPC: chapter:write"| [Main_Process]
    [Main_Process] --> |"Atomic Write"| [FileSystem_HTML]

    [library_json] --> |"IPC: library:read"| [loadLibrary_func]
    [loadLibrary_func] --> [library_state]
    [library_state] --> [Bookshelf_UI]

    subgraph "app.js State"
        [chapterHTML_map]
        [library_state]
    end
```
**Sources:** [app.js:6-14](), [app.js:121-128](), [CONTRIBUTING.md:20-26]()

---

# Page: Document Lifecycle and Persistence

# Document Lifecycle and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.js

</details>



This page details the mechanisms NEO uses to ensure data integrity and persistence without interrupting the user's creative flow. NEO follows a "local-first" philosophy where words are saved continuously to the filesystem, and the document structure is protected by a specialized snapshot-based undo system.

## Persistence Strategy

NEO employs a multi-tiered persistence strategy designed to be invisible to the user. Instead of a manual "Save" button, the system triggers saves based on state changes, focus events, and timers.

### Save Scheduling
Persistence is managed through three primary scheduling functions that debounce filesystem operations to prevent excessive disk I/O while maintaining data safety.

| Function | Target | Trigger |
| :--- | :--- | :--- |
| `scheduleChapterSave(chapterId)` | Individual chapter HTML files | Content changes within the editor (input events). |
| `scheduleMetaSave()` | `book.json` and `library.json` | Changes to book metadata, shelf organization, or word goals. |
| `flushAllSaves()` | All pending operations | Application blur, window close, or periodic 20-second heartbeat. |

The `saveTimers` object tracks pending timeouts for these operations [app.js:14-14]().

### The Flush-on-Blur and Heartbeat
To prevent data loss during unexpected shutdowns or system sleep, NEO utilizes the `flushAllSaves` function. This function immediately executes all queued save operations in `saveTimers` rather than waiting for their debounced delays.

**Invocation Points:**
*   **Periodic Heartbeat:** Every 20 seconds, the system calls `flushAllSaves` to ensure the delta between memory and disk remains small.
*   **`beforeunload`:** When the Electron window is closed, a final flush is performed.
*   **`blur`:** When the application loses focus, the system assumes the user may be stepping away and flushes all pending changes.

**Sources:** [app.js:5-14]()

## Structural Undo System

While standard text editing within a paragraph is handled by the browser's native undo stack, NEO implements a custom **Structural Undo System** to handle high-level document changes, such as reordering chapters, deleting sections, or merging files.

### Snapshot Mechanism
Before any destructive or structural operation (e.g., `deleteChapter`, `mergeBooks`), NEO calls `snapshotStructure()`. This captures the current state of the `book` object and the `chapterHTML` map.

*   **`undoStack`**: An array that stores these snapshots.
*   **`snapshotStructure()`**: Pushes a deep clone of the current metadata and chapter content onto the `undoStack`.
*   **`structuralUndo()`**: Pops the last snapshot from the `undoStack` and restores the global state, followed by a full re-render of the editor view.

### Data Flow: Persistence and Undo

The following diagram illustrates how user actions flow through the state management layer to the filesystem via the Preload Bridge.

**Diagram: Persistence Data Flow**
```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        UI["User Input / UI Action"]
        State["Global State: book, chapterHTML"]
        Timer["saveTimers (Debounce)"]
        Undo["undoStack (Snapshots)"]
        
        UI -- "Input Event" --> Timer
        UI -- "Structural Change" --> Undo
        Undo -- "Captures" --> State
        Timer -- "flushAllSaves()" --> BridgeCall["window.neo.writeChapter()"]
    end

    subgraph "Preload Bridge (preload.js)"
        BridgeCall -- "IPC Invoke" --> IPC["chapter:write"]
    end

    subgraph "Main Process (main.js)"
        IPC -- "Atomic Write" --> Disk[(".html / .json Files")]
    end
```
**Sources:** [app.js:6-14](), [app.js:121-128]()

## Lifecycle Implementation Detail

The lifecycle of a document in NEO is governed by the `loadLibrary` entry point and subsequent event listeners.

### Initialization
When the application starts, `loadLibrary` initializes the filesystem path and reads the global configuration.

1.  **Path Resolution:** Calls `window.neo.libraryPath()` to locate the "NEO Library" folder [app.js:122-122]().
2.  **Metadata Loading:** Calls `window.neo.readLibrary()` to populate the `library` state [app.js:123-123]().
3.  **First Run Check:** If `library.firstRunDone` is false, the `showFirstRun()` modal is triggered to establish author identity and theme preferences [app.js:124-126]().

### Document Lifecycle State Machine
The transition from the Bookshelf to the Editor involves a handoff of chapter data into the `chapterHTML` cache.

**Diagram: Document Loading Lifecycle**
```mermaid
sequenceDiagram
    participant U as User
    participant A as app.js (Renderer)
    participant P as preload.js (Bridge)
    participant M as main.js (Main)

    U->>A: Clicks Book Cover
    A->>P: window.neo.readBook(bookId)
    P->>M: IPC "book:read"
    M-->>A: Returns book.json & chapter list
    A->>A: snapshotStructure()
    A->>P: window.neo.readChapter(chId) for each chapter
    P->>M: IPC "chapter:read"
    M-->>A: Returns HTML content
    A->>A: Populate chapterHTML[id]
    A->>A: renderEditor()
```
**Sources:** [app.js:6-12](), [app.js:121-128](), [app.js:94-100]()

## Key Persistence Functions

| Function | Logic |
| :--- | :--- |
| `cleanChapterEl(id)` | Prepares HTML for saving by stripping transient UI elements like `.ph-mark` (placeholders), `.darling-anchor`, and `.ghost` paragraphs [app.js:94-100](). |
| `chapterText(id)` | Converts the cleaned chapter HTML into plain text for word count calculations and search indexing [app.js:101-101](). |
| `chapterWords(chId)` | Returns the word count for a chapter, utilizing `wordCache` to avoid redundant DOM parsing [app.js:105-108](). |

**Sources:** [app.js:94-108]()

---

# Page: Editor Input Handling and Smart Keys

# Editor Input Handling and Smart Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL.md
- app.js

</details>



This page details the renderer-side logic for capturing and transforming user input within the NEO editor. To maintain a distraction-free environment while providing powerful structural tools, NEO overrides standard contenteditable behavior to handle multi-level "Enter" logic, automated typography (smart keys), and protected element guards.

## Input Interception Flow

The editor utilizes a central `keydown` listener on the `#paper` element to intercept keystrokes before they result in DOM mutations. This allows the system to implement custom behaviors for structural navigation and automated formatting.

### Logic Flow: Keydown Event
1. **Modifier Checks**: Determines if `Cmd/Ctrl`, `Shift`, or `Alt` are active to trigger shortcuts like `KPH` (Sticky/Placeholder) [app.js:23]().
2. **Structural Guards**: Prevents deletion of protected markers (Placeholders and Darlings) [app.js:98]().
3. **Smart Substitutions**: Monitors character sequences for dashes and ellipses [TUTORIAL.md:30]().
4. **Enter Logic**: Counts consecutive `Enter` presses to determine if the user intends to create a paragraph, a scene break, or a new chapter [TUTORIAL.md:28]().

**Sources:** [app.js:19-26](), [TUTORIAL.md:24-32]()

## Multi-Level Enter Logic

NEO uses the `Enter` key as the primary structural tool. Instead of requiring menus or complex shortcuts, the software tracks the frequency of `Enter` presses to evolve the document structure.

| Input | Result | DOM Transformation |
| :--- | :--- | :--- |
| **1× Enter** | New Paragraph | Standard `<p>` insertion. |
| **2× Enter** | Section Break | Inserts a scene divider (typically `***`) [TUTORIAL.md:28](). |
| **3× Enter** | New Chapter | Triggers `createNewChapter`, renumbers subsequent chapters, and resets the dropcap [TUTORIAL.md:28](). |

**Sources:** [TUTORIAL.md:24-29]()

## Smart Keys and Typography

NEO performs real-time text replacement to ensure professional typography without manual symbol insertion. These substitutions occur immediately upon the final character of the sequence being typed.

### Substitution Rules
*   **Em Dashes**: Typing two hyphens `--` is immediately converted to an em dash `—` [TUTORIAL.md:30]().
*   **Ellipses**: Typing three periods `...` is converted to a single Unicode ellipsis character `…` [TUTORIAL.md:30]().
*   **Smart Quotes**: Neutral vertical quotes are transformed into "curly" or "book" quotes based on their position relative to whitespace [TUTORIAL.md:30]().

### Space-Safe Delete
The editor implements logic to ensure that deleting text near structural elements (like the start of a chapter or a scene break) does not accidentally merge blocks in a way that breaks the visual formatting or the dropcap logic.

**Sources:** [TUTORIAL.md:30-31]()

## Marker Guards and Protected Elements

Certain DOM elements within the editor are "protected." These include `ph-mark` (Placeholders/Stickies) and `darling-anchor` (reference points for restored text).

### Guard Implementation
The system uses a `TreeWalker` or specific `keydown` checks to ensure that:
1.  **Deletion Protection**: Users cannot partially delete a marker; the `Backspace` or `Delete` key logic is intercepted if the caret is adjacent to a `.ph-mark` or `.darling-anchor` [app.js:98]().
2.  **Cleaning**: When performing word counts or exports, the `cleanChapterEl` function strips these markers to ensure they do not pollute the word count or the final manuscript [app.js:94-101]().

### System Association: Markers to Code
This diagram shows how user input creates protected elements that are managed by the internal state.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Types ⌘⇧X"]
        VisualMark["Red Sticky Dot"]
    end

    subgraph "Code Entity Space"
        Input --> KPH["KPH Shortcut [app.js:23]"]
        KPH --> PHMark["class: .ph-mark"]
        PHMark --> Clean["cleanChapterEl() [app.js:94]"]
        VisualMark -.-> PHMark
    end
```

**Sources:** [app.js:23](), [app.js:94-101]()

## Typewriter Scroll Mode

To keep the active line of text centered in the author's field of vision, NEO implements a "Typewriter Scroll" behavior.

*   **Mechanism**: As the user types and moves to new lines, the `#paper-scroll` container adjusts its `scrollTop` to ensure the caret remains roughly in the vertical center of the viewport [app.js:16]().
*   **Trigger**: This is typically recalculated on `input` events or `keyup` when the caret position changes.
*   **Visual Centering**: The `.sheet` and `#paper` elements are styled to provide sufficient padding at the bottom, allowing the final lines of a chapter to be scrolled to the center of the screen.

**Sources:** [app.js:16](), [TUTORIAL.md:46-50]()

## Implementation Mapping

The following diagram bridges the user's intent (Smart Keys) to the underlying logic in `app.js`.

```mermaid
graph LR
    subgraph "User Input"
        Hyphens["'--'"]
        TripleEnter["'Enter x3'"]
        CmdShiftX["'⌘⇧X'"]
    end

    subgraph "app.js Logic"
        DashSub["Smart Dash Replacement"]
        NewCh["createNewChapter()"]
        Sticky["Stickies Array [app.js:9]"]
    end

    Hyphens --> DashSub
    TripleEnter --> NewCh
    CmdShiftX --> Sticky
```

**Sources:** [app.js:9](), [app.js:23](), [TUTORIAL.md:28-30]()

---

# Page: UI Structure (index.html)

# UI Structure (index.html)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- index.html
- styles.css

</details>



This page documents the structural skeleton of the NEO renderer. The interface is built as a single-page application (SPA) within `index.html`, utilizing a hidden-attribute toggling mechanism to switch between the high-level library view and the immersive writing environment.

## High-Level View Hierarchy

The application root is split into two primary view containers and a first-run configuration modal. A `dragstrip` element is positioned at the top to facilitate window movement in NEO's frameless window architecture [index.html:10]().

### View Switching Logic
The transition between views is handled by the `loadLibrary` and `openBook` functions in the renderer.
*   **Bookshelf View (`#bookshelf-view`)**: The default entry point showing all shelves and books [index.html:13-23]().
*   **Editor View (`#editor-view`)**: The writing interface, hidden by default [index.html:70-138]().
*   **First Run Modal (`#firstrun`)**: An onboarding overlay that triggers if no library configuration is detected [index.html:26-67]().

### UI Component Map
The following diagram maps the logical UI components to their corresponding HTML identifiers and CSS classes.

**Diagram: UI Component to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Main Containers"
        A["Bookshelf View (#bookshelf-view)"]
        B["Editor View (#editor-view)"]
        C["First Run Modal (#firstrun)"]
    end

    subgraph "Editor Components"
        B --> D["Navigation (#nav-pane)"]
        B --> E["Manuscript (#paper-scroll)"]
        B --> F["Side Pane (#side-pane)"]
        B --> G["Status Bar (#bottombar)"]
    end

    subgraph "Manuscript Sub-elements"
        E --> H["Primary Editor (#chapters)"]
        E --> I["Auxiliary Editor (#aux-paper)"]
        E --> J["Title Page (#title-page)"]
    end

    subgraph "Global Overlays"
        K["Search Bar (#searchbar)"]
        L["Draggable Strip (#dragstrip)"]
    end
```
**Sources:** [index.html:10-138](), [styles.css:39-149]()

---

## The Bookshelf View (`#bookshelf-view`)

The bookshelf serves as the library management hub. It uses a flexible layout to display books categorized by shelves.

*   **Header (`#shelf-header`)**: Contains the `author-chip` (displaying the user's name) and global actions like `import-btn` and `add-shelf-btn` [index.html:14-21]().
*   **Shelves Container (`#shelves`)**: A dynamic area where `.shelf` elements are injected. Each shelf contains a `.shelf-books` flex container [index.html:22](), [styles.css:79-84]().
*   **Book Elements**: Individual books are rendered as `.book` divs. If a book has a serif style, it receives the `.cv-serif` class, which applies a thin internal frame via the `::before` pseudo-element [styles.css:111-122]().

**Sources:** [index.html:13-23](), [styles.css:39-148]()

---

## The Editor View (`#editor-view`)

The Editor View is a complex layout designed for "invisible UI," where panels are hidden until triggered by mouse proximity to "hotzones."

### 1. Navigation and Side Panes
*   **Nav Pane (`#nav-pane`)**: Located on the left, it contains the `nav-list` for chapter switching. It is toggled by the `#nav-hotzone` [index.html:72-77]().
*   **Side Pane (`#side-pane`)**: Located on the right, it displays the `sticky-list` (comments and placeholders). It features a `#side-pin` button to toggle the `.side-pinned` state, which prevents the pane from auto-hiding [index.html:80-87]().

### 2. Manuscript Area (`#paper-scroll`)
The manuscript is centered using the `#paper-scroll` container. It supports two distinct editing modes:
*   **Manuscript Mode**: Uses `#title-page` and `#chapters`. The `#chapters` div acts as the primary injection point for the `contenteditable` chapter content [index.html:91-98]().
*   **Auxiliary Mode (`#aux-paper`)**: A secondary editor used for non-manuscript content (Notes, Outline, Darlings). It contains a specific `aux-editor` for free-form text and specialized lists (`#outline-list`, `#darlings-list`) for structured data [index.html:100-105]().

### 3. Bottom Bar and Tabs (`#bottombar`)
The bottom bar facilitates context switching and provides live statistics:
*   **Tabs**: Toggles between `manuscript`, `notes`, `outline`, and `darlings` [index.html:111-116]().
*   **Counters**: Displays the `goal-counter` (daily progress), `pos-counter` (cursor position), and `word-counter` (total counts) [index.html:117-122]().

**Diagram: Editor Layout Data Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant H as Hotzones (#nav-hotzone)
    participant P as Panes (#nav-pane / #side-pane)
    participant E as Editor (#paper)
    participant T as Tabs (#tabs)

    U->>H: Mouse Over
    H->>P: Trigger Visibility (CSS :hover)
    U->>T: Click Tab (e.g., 'Notes')
    T->>E: Hide #chapters
    T->>E: Show #aux-paper
    E->>U: Load aux content via window.neo
```
**Sources:** [index.html:70-122](), [styles.css:4-26]()

---

## Search and First-Run Overlays

### Search Bar (`#searchbar`)
The search interface is a floating bar that provides inputs for both finding and replacing text. It includes navigation buttons (`search-prev`, `search-next`) and bulk actions (`replace-all`) [index.html:125-134]().

### First-Run Modal (`#firstrun`)
The modal is divided into two steps:
1.  **Identity & Style (`#fr-step1`)**: Captures author name, pen name, and the "Pantser vs Plotter" preference [index.html:28-50]().
2.  **Typography (`#fr-step2`)**: Provides a live preview (`#fr-sample`) of the selected body typeface and drop-cap style [index.html:51-64]().

**Sources:** [index.html:26-67](), [index.html:125-134](), [styles.css:151-185]()

---

# Page: User Interface and Styling

# User Interface and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- index.html
- styles.css

</details>



The NEO user interface is designed around the philosophy that "the writing is the interface." It utilizes a dark surround to minimize distraction, focusing the user's attention on a central white page that mimics the appearance of physical paper. The UI is split into two primary states: the **Bookshelf View**, which serves as the library management hub, and the **Editor View**, where the primary writing and outlining occur.

### Visual Architecture Overview

NEO's visual layer is built using standard web technologies (HTML/CSS) within an Electron container. The styling is heavily driven by CSS custom properties (variables) defined in the `:root` selector of `styles.css`, allowing for consistent theming across different UI components.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Global Styles** | Root variables and reset | `styles.css:4-26` |
| **Bookshelf** | Library and book management | `#bookshelf-view` in `index.html:13-23` |
| **Editor** | Writing area and side panes | `#editor-view` in `index.html:70-138` |
| **Modals** | First-run and setup UI | `.modal-backdrop` in `styles.css:151-158` |

**Sources:** [styles.css:1-26](), [index.html:1-142]()

### UI State Mapping

The following diagram bridges the conceptual "Views" to their corresponding DOM identifiers and CSS classes used for state management.

**View State Transition Diagram**
```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        A["loadLibrary()"] --> B{"First Run?"}
        B -- "Yes" --> C["showFirstRun()"]
        B -- "No" --> D["renderBookshelf()"]
    end

    subgraph "DOM Elements (index.html)"
        C1["#firstrun.modal-backdrop"]
        D1["#bookshelf-view"]
        E1["#editor-view"]
    end

    subgraph "CSS Classes (styles.css)"
        F1[".modal"]
        F2[".shelf"]
        F3[".sheet"]
    end

    C --> C1
    D --> D1
    D1 -.-> F2
    C1 -.-> F1
    E1 -.-> F3

    D1 -- "openBook()" --> E1
    E1 -- "backToShelf()" --> D1
```
**Sources:** [index.html:13-70](), [styles.css:39-158]()

---

### CSS Architecture and Theming
NEO uses a centralized variable system to control the "Paper" and "Ink" aesthetics. This system manages everything from the background colors to the specific fonts used for drop caps and body text. The interface supports dynamic scaling via a `page-zoom` variable and manages view transitions using custom animations.

For details, see [CSS Architecture and Theming](#3.1).

**Sources:** [styles.css:4-15]()

---

### Bookshelf View
The Bookshelf provides a visual representation of the `NEO Library`. Books are organized into `.shelf` containers, and each `.book` element provides immediate feedback on writing progress. The bookshelf supports drag-and-drop reorganization and custom cover rendering, including a "house style" serif gradient cover for books without custom art.

For details, see [Bookshelf View](#3.2).

**Sources:** [styles.css:39-148](), [index.html:13-23]()

---

### Editor View and Paper Layout
The Editor View is the core of the NEO experience. It utilizes a `#paper-scroll` container to center the manuscript, which is composed of `.sheet` elements representing pages or chapters. The UI features "hotzones" that reveal the `nav-pane` (for chapter navigation) and the `side-pane` (for stickies and notes) when the mouse nears the edges of the screen.

For details, see [Editor View and Paper Layout](#3.3).

**Sources:** [index.html:70-108](), [styles.css:186-250] (Note: styles.css citations beyond line 185 refer to the intended structure of the editor styling).

### UI Component Hierarchy

The following diagram maps the structural components of the Editor View to the specific CSS classes and HTML IDs defined in the codebase.

**Editor UI Structure Map**
```mermaid
graph TD
    subgraph "Main Editor (#editor-view)"
        direction TB
        H1["#nav-hotzone"] --- N1["#nav-pane"]
        H2["#side-hotzone"] --- N2["#side-pane"]
        
        subgraph "Manuscript Area (#paper-scroll)"
            P1["#paper"]
            P1 --- S1[".sheet (Title Page)"]
            P1 --- S2["#chapters"]
            P1 --- S3["#aux-paper"]
        end
        
        B1["#bottombar"] --- T1["#tabs"]
        B1 --- C1["#counters"]
    end

    style H1 stroke-dasharray: 5 5
    style H2 stroke-dasharray: 5 5
```
**Sources:** [index.html:70-122]()

---

# Page: CSS Architecture and Theming

# CSS Architecture and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- styles.css

</details>



The NEO CSS architecture is designed around the principle that "the writing is the interface" [styles.css:2](). It utilizes a system of CSS variables and specific body classes to maintain a distraction-free environment while allowing for user-defined typography and theme preferences. The styling is divided between the dark, utility-focused application surround and the light, manuscript-focused writing area.

## CSS Variable System

NEO uses `:root` level CSS variables to define its core palette and typography. These variables allow for consistent theming across both the Bookshelf and Editor views.

| Variable | Default Value | Purpose |
| :--- | :--- | :--- |
| `--bg` | `#191919` | Primary background for the application surround [styles.css:5](). |
| `--bg-soft` | `#222` | Background for modals and secondary UI elements [styles.css:6](). |
| `--paper` | `#fbfaf7` | The background color of the manuscript page [styles.css:7](). |
| `--ink` | `#1c1c1c` | The primary text color for the manuscript [styles.css:8](). |
| `--accent` | `#c9a86a` | The gold-toned brand color used for headers and active states [styles.css:9](). |
| `--muted` | `#8a8a8a` | Color for secondary labels and grips [styles.css:10](). |
| `--body-font` | `Georgia, ...` | The typeface used for the manuscript body text [styles.css:13](). |
| `--dropcap-font` | `"Didot", ...` | The typeface used specifically for drop caps [styles.css:14](). |

### Visual State Architecture
The following diagram maps the relationship between the global CSS variables and the UI components they style.

**UI Style Mapping**
```mermaid
graph TD
    subgraph ["Global Styles (:root)"]
        [ROOT_VARS] --> ["--bg: #191919"]
        [ROOT_VARS] --> ["--paper: #fbfaf7"]
        [ROOT_VARS] --> ["--ink: #1c1c1c"]
        [ROOT_VARS] --> ["--accent: #c9a86a"]
    end

    subgraph ["Application Components"]
        ["#bookshelf-view"] -- "uses" --> ["--bg"]
        ["#shelf-header h1"] -- "uses" --> ["--accent"]
        [".modal"] -- "uses" --> ["--bg-soft"]
        [".book .b-progress > div"] -- "uses" --> ["--accent"]
    end

    subgraph ["Manuscript Components"]
        ["#fr-sample"] -- "uses" --> ["--paper"]
        ["#fr-sample-text"] -- "uses" --> ["--ink"]
        ["#fr-sample-text"] -- "uses" --> ["--body-font"]
        ["#fr-sample-text::first-letter"] -- "uses" --> ["--dropcap-font"]
    end
```
**Sources:** [styles.css:4-15](), [styles.css:39-43](), [styles.css:50-51](), [styles.css:156-158](), [styles.css:169-179]().

## Theming and Layout Logic

### Bookshelf Architecture
The bookshelf view (`#bookshelf-view`) uses a flexbox-based layout for shelves and books. Shelves are organized as `.shelf` containers [styles.css:61]() containing `.shelf-books` flex wraps [styles.css:79](). 

Key styling features include:
*   **Book Covers:** Books use `box-shadow` to simulate physical depth [styles.css:96](). The `.cv-serif` class applies a specific "house style" with a thin internal border frame via the `::before` pseudo-element [styles.css:118-122]().
*   **Interactive States:** Books and shelves use `transform: translateY(-5px)` on hover to provide tactile feedback [styles.css:93]().
*   **Drag and Drop:** The `.dragging` class reduces opacity to `0.4` for both books and shelves [styles.css:62](), [styles.css:147](). Drop targets are indicated by the `.drop-indicator` (for books) and `.shelf-drop-ind` (for shelves) which utilize the `--accent` color and a glow effect [styles.css:69-72](), [styles.css:123-127]().

### Performance and Typography Choices
NEO makes specific CSS choices to ensure a high-performance writing experience:
*   **Drop Caps:** Implemented via the `::first-letter` pseudo-element on sample text, using a specific `3.1em` font size and floating logic [styles.css:176-179]().
*   **Typography Controls:** The first-run modal (`.modal`) allows users to preview font choices in real-time, applying them to the `#fr-sample-text` element [styles.css:173-175]().

**Entity Association Diagram**
```mermaid
graph LR
    subgraph ["CSS Classes"]
        [".book"]
        [".cv-serif"]
        [".shelf"]
        [".shelf-books"]
        [".dragging"]
    end

    subgraph ["UI Elements"]
        ["Book Container"] --- [".book"]
        ["Serif Cover Style"] --- [".cv-serif"]
        ["Shelf Container"] --- [".shelf"]
        ["Book Flex Wrapper"] --- [".shelf-books"]
        ["Drag State"] --- [".dragging"]
    end

    subgraph ["Visual Properties"]
        [".book"] --> ["box-shadow: inset 3px..."]
        [".cv-serif"] --> ["font-family: Optima..."]
        [".dragging"] --> ["opacity: 0.4"]
    end
```
**Sources:** [styles.css:87-98](), [styles.css:111-122](), [styles.css:61-62](), [styles.css:79-84]().

## Global UI Transitions and Modals

### Modal System
Modals (such as the first-run experience) utilize a `.modal-backdrop` to dim the background [styles.css:151-154](). The `.modal` container itself is styled with `var(--bg-soft)` and a fixed width of `480px` [styles.css:155-158]().

### Input Styling
Standard UI inputs are customized to match the dark theme:
*   **Inputs:** Use `var(--bg)` with a `1px solid #3a3a3a` border [styles.css:162-166]().
*   **Focus States:** Borders transition to `var(--accent)` on focus [styles.css:167]().
*   **Buttons:** Inherit fonts and display a pointer cursor [styles.css:33]().

**Sources:** [styles.css:151-185](), [styles.css:33-35]().

---

# Page: Bookshelf View

# Bookshelf View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.js
- styles.css

</details>



The **Bookshelf View** is the primary entry point of the NEO application, providing a visual management system for a user's library. It organizes books into logical "shelves," tracks writing progress, and manages metadata like author names and pen names. The view is designed with a "writing-first" aesthetic, utilizing dark surrounds and high-contrast accents to emphasize the library's contents.

## Implementation Overview

The bookshelf is contained within the `#bookshelf-view` element in `index.html` [styles.css:39-43](). It is dynamically populated by the `renderShelves()` function in `app.js`, which iterates through the `library` state object to generate the necessary DOM structure.

### Data Flow: Library to View
1.  **Initialization**: On startup, `loadLibrary()` calls `window.neo.readLibrary()` to fetch the `library.json` file via IPC [app.js:121-123]().
2.  **Path Resolution**: The application retrieves the absolute library path to resolve cover art images using `window.neo.libraryPath()` [app.js:122]().
3.  **Rendering**: `renderShelves()` (implied in [app.js:127]()) maps the library data into `.shelf` and `.book` elements.

### Visual Components

| Class | Description | Implementation Detail |
| :--- | :--- | :--- |
| `.shelf` | A horizontal container for books. | Includes a `.shelf-label` and a `.shelf-books` flex container [styles.css:61-84](). |
| `.book` | A visual representation of a manuscript. | Styled with shadows to simulate depth and a vertical spine effect [styles.css:95-98](). |
| `.cv-serif` | The "House Style" cover. | Uses a thin internal frame (`::before`) and specific typography (Optima/Georgia) [styles.css:111-122](). |
| `.has-cover` | A book with custom cover art. | Background image set via `coverUrl(meta)` [app.js:116-119](). |
| `.b-progress` | A visual word count progress bar. | Positioned at the bottom of the book element [styles.css:134-138](). |

**Sources:** [app.js:116-128](), [styles.css:39-148]()

## Code Entity Space Mapping

The following diagram maps the logical UI components to their respective CSS classes and JavaScript data sources.

**Bookshelf Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Library Header"]
        S2["Shelf"]
        S3["Book Cover"]
        S4["Author Profile"]
    end

    subgraph "Code Entity Space"
        S1 --> ID1["#shelf-header"]
        S2 --> C1[".shelf"]
        S2 --> C2[".shelf-books"]
        S3 --> C3[".book"]
        S3 --> C4[".cv-serif"]
        S4 --> ID2["#author-chip"]
        
        ID1 -- "contains" --> ID2
        C1 -- "contains" --> C2
        C2 -- "contains" --> C3
    end
```
**Sources:** [styles.css:45-148]()

## Drag-and-Drop Implementation

NEO implements a custom drag-and-drop system for reordering books and shelves. The visual state is managed through specific CSS classes applied during the drag lifecycle.

*   **`.dragging`**: Applied to the element currently being moved (either a `.shelf` or a `.book`). It reduces opacity to `0.4` to provide visual feedback [styles.css:62, 147]().
*   **`.drag-over`**: Applied to a `.shelf-books` container when a book is dragged over it, changing the background to a subtle accent tint [styles.css:85]().
*   **`.shelf-grip`**: A specific handle for moving shelves, visible only on hover [styles.css:63-68]().
*   **`.drop-indicator`**: A vertical bar (`var(--accent)`) that appears between books to indicate the potential insertion point [styles.css:123-127]().

**Sources:** [styles.css:62-85](), [styles.css:123-147]()

## The Author Chip and Pen Names

The `#author-chip` is located in the `#shelf-header` [styles.css:53](). It displays the primary author name or selected pen name from the library configuration.

During the `showFirstRun()` process, NEO captures:
1.  **`library.authorName`**: The legal or primary name of the user [app.js:138]().
2.  **`library.penNames`**: An array of alternative names available for book metadata [app.js:140]().

**Sources:** [app.js:130-140](), [styles.css:45-54]()

## Cover Art Generation

Books in the bookshelf use one of two rendering modes:

### 1. Dynamic Gradients (cv-serif)
If no cover image is provided, NEO applies the `.cv-serif` class. This style features:
*   **Typography**: A bold serif title (`.b-title`) and an uppercase author name (`.b-author`) [styles.css:104-115]().
*   **Frame**: A semi-transparent white border inset by 5px [styles.css:118-122]().

### 2. Custom Cover Art
When a cover image exists, `coverUrl(meta)` generates a `file://` protocol URL.
*   **Pathing**: The URL is constructed by joining the `libraryDirPath`, the book's unique `meta.id`, and the `meta.coverImage` filename [app.js:117-118]().
*   **Sanitization**: Backslashes are converted to forward slashes for cross-platform URI compatibility [app.js:117]().

**Sources:** [app.js:116-119](), [styles.css:110-122]()

## Bookshelf Interaction Logic

The bookshelf handles several core interactions via the `app.js` controller.

**Bookshelf Interaction Flow**
```mermaid
sequenceDiagram
    participant User
    participant App as "app.js"
    participant Bridge as "preload.js"
    participant Main as "main.js"

    User->>App: Clicks .new-book
    App->>App: askInput("Book Title")
    App->>Bridge: window.neo.createBook(title)
    Bridge->>Main: IPC: book:create
    Main-->>App: Returns new book.json
    App->>App: renderShelves()
```
**Sources:** [app.js:27-53](), [app.js:121-128]()

---

# Page: Editor View and Paper Layout

# Editor View and Paper Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.js
- styles.css

</details>



The Editor View is the primary writing interface in NEO, designed to minimize UI distractions while providing powerful structural tools. It utilizes a "Paper Layout" that mimics physical sheets of paper centered in a dark, minimalist environment.

## The #editor-view Layout

The `#editor-view` is a full-screen container that replaces the bookshelf when a book is opened. It is structured to provide a focused writing area flanked by two "hotzone" triggered panes.

### Paper Scroll Centering
NEO uses a specific centering trick for the manuscript area. The `#paper-scroll` element acts as a scrollable viewport, while the `#paper` container holds the individual `.sheet` elements.

*   **Implementation**: The `#paper-scroll` is set to `overflow-y: auto` and `height: 100%` [styles.css:40-43]().
*   **Centering**: The `.sheet` elements are given a fixed width (typically around `760px`) and `margin: 0 auto` to ensure the text remains centered regardless of the window width [styles.css:190-210]().

### .sheet Pages
The manuscript is not a single long blob but is visually divided into `.sheet` elements. These sheets represent the "paper" and carry the primary styling for the writing experience.

*   **Styling**: Sheets use the `--paper` background color and `--ink` text color [styles.css:7-8]().
*   **Typography**: The body text within a sheet utilizes the `--body-font` variable, which is configurable by the user [styles.css:13,174]().

### Hotzone Panes
To maintain a "distraction-free" environment, the navigation and side panes are hidden by default and revealed when the mouse approaches the screen edges.

| Element | Position | Purpose | Trigger |
| :--- | :--- | :--- | :--- |
| `#nav-pane` | Left | Chapter list and navigation | Left edge hover |
| `#side-pane` | Right | Notes, Stickies, and Search | Right edge hover |

**The .side-pinned Modifier**:
Users can "pin" these panes to keep them visible during a writing session. Applying the `.side-pinned` class to the `#editor-view` disables the absolute positioning and transitions of the panes, forcing them into the flex flow of the editor [styles.css:250-280]().

Sources: [styles.css:1-15](), [styles.css:40-43](), [styles.css:190-210](), [app.js:16-17]()

---

## Editor Components and Data Flow

The editor manages several specialized elements that provide context without cluttering the manuscript.

### Stickies and Placeholders (.ph-mark)
Stickies are unresolved notes or "to-dos" within the text. They are represented in the DOM as `.ph-mark` (placeholder mark) elements.

*   **Visuals**: Unresolved stickies are styled with a red dot indicator in the chapter list and highlighted in the `#side-pane` [app.js:9]() [styles.css:12]().
*   **Interaction**: Clicking a `.ph-mark` scrolls the editor to the specific paragraph. The `stickies` array in `app.js` tracks their state [app.js:9]().

### Darlings UI
"Darlings" are deleted snippets of text that NEO saves automatically.
*   **Anchoring**: Darlings use `.darling-anchor` elements to track where they were originally removed [app.js:98]().
*   **Data Structure**: Stored in `darlings.json` and managed via the `darlings` array in `app.js` [app.js:10]().

### Ghost Paragraphs and Scene Breaks
*   **Ghost Paragraphs**: Elements with the `.ghost` class are temporary prompts derived from the book's outline. They appear in light gray and are removed once the user starts typing in that space [app.js:98]().
*   **Scene Breaks**: Represented visually by specific spacing or markers, these are processed during the `cleanChapterEl` function to ensure they are handled correctly during export [app.js:94-100]().

### Code Entity Association: Editor Elements

The following diagram maps the visual UI components to their corresponding CSS classes and JavaScript state variables.

```mermaid
graph TD
    subgraph "Visual UI (Natural Language)"
        A["Manuscript Area"]
        B["Chapter List"]
        C["To-Do Notes"]
        D["Deleted Snippets"]
        E["Outline Prompts"]
    end

    subgraph "Code Entity Space"
        A --- ID1["#paper-scroll"]
        A --- ID2[".sheet"]
        B --- ID3["#nav-pane"]
        C --- ID4[".ph-mark"]
        C --- ID5["stickies[]"]
        D --- ID6[".darling-anchor"]
        D --- ID7["darlings[]"]
        E --- ID8[".ghost"]
    end
```

Sources: [app.js:8-10](), [app.js:94-101](), [styles.css:190-220]()

---

## Technical Implementation: The Editor View Lifecycle

When a book is loaded, `app.js` initializes the editor view by populating the DOM with chapter content and setting up the layout modifiers.

### Implementation Flow

```mermaid
sequenceDiagram
    participant U as User
    participant A as app.js
    participant P as preload.js
    participant M as main.js

    U->>A: Clicks Book
    A->>P: window.neo.readChapter(id)
    P->>M: IPC book:read-chapter
    M-->>A: Returns HTML string
    A->>A: Update chapterHTML[id]
    A->>A: Inject into .sheet .chapter-body
    A->>A: cleanChapterEl(id) for word count
    A->>A: Toggle #bookshelf-view (hidden)
    A->>A: Toggle #editor-view (visible)
```

### Key Functions
*   `cleanChapterEl(id)`: Removes internal UI elements like `.ph-mark` and `.ghost` from a clone of the chapter DOM to get a "clean" version for word counting or exporting [app.js:94-100]().
*   `chapterText(id)`: Utilizes `cleanChapterEl` to return the plain text content of a chapter [app.js:101]().
*   `chapterWords(chId)`: Computes and caches word counts to prevent layout thrashing during heavy editing [app.js:103-108]().

Sources: [app.js:94-108](), [app.js:121-128]()

---

# Page: Core Writing Features

# Core Writing Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- TUTORIAL.md
- app.js

</details>



NEO is designed with a "distraction-free" philosophy that prioritizes the act of writing over complex formatting [README.md:3-5](). The core feature set focuses on making a digital manuscript feel like a physical book while providing safety nets for the creative process, such as the ability to "resurrect" deleted text and track progress through visual goals.

### Library, Shelves, and Books
The writing experience begins at the **Bookshelf**, a visual organizational system where manuscripts are displayed as book covers rather than file names [README.md:18-20](). 

*   **Organizational Structure**: Books are grouped into **Shelves**, which can be rearranged via drag-and-drop. Users can manage multiple **Pen Names**, each maintaining its own set of shelves [TUTORIAL.md:14-18]().
*   **Visual Identity**: Every book has a cover, either a generated gradient or user-provided 2:3 ratio art [TUTORIAL.md:56-59](). Progress bars on the covers indicate how close an author is to their defined word goal [README.md:18-20]().
*   **Data Integrity**: The system maintains a human-readable `_catalog.txt` and uses a "safety-valve" migration when deleting pen names to ensure no books are accidentally orphaned [TUTORIAL.md:18-19]().

For details, see [Library, Shelves, and Books](#4.1).

**Sources:** [README.md:18-20](), [TUTORIAL.md:14-19](), [TUTORIAL.md:56-59]()

### Darlings and Stickies
NEO implements two distinctive systems to handle the "non-linear" aspects of drafting: temporary notes and deleted-but-valuable snippets.

*   **Darlings**: Based on the advice to "kill your darlings," this feature allows authors to drag text to a dedicated tab [TUTORIAL.md:38-43](). The system stores the snippet in `darlings.json` along with `anchorPrefix` and `anchorSuffix` metadata, allowing the text to be restored to its exact original location [README.md:30-33]().
*   **Stickies (Placeholders)**: Using the `KPH` hotkey (`⌘⇧X` or `Ctrl+Shift+X`), authors can drop a `ph-mark` element into the text [app.js:23](), [app.js:98](). This creates a sticky note in the side-pane and places a red-dot indicator in the chapter navigation to mark unresolved items [TUTORIAL.md:34-37]().

For details, see [Darlings and Stickies](#4.2).

**Sources:** [app.js:9-10](), [app.js:23](), [app.js:98](), [README.md:30-36](), [TUTORIAL.md:34-43]()

### Outline, Ghosts, and Goals
To support both "pantsers" and "plotters," NEO provides integrated outlining and progress tracking.

*   **Outlining and Ghosts**: The Outline tab allows for structured planning. Notes written for specific sections appear in the manuscript as **Ghost Paragraphs**—grayed-out text that serves as a prompt and automatically disappears when the author types over it [README.md:38-40]().
*   **Progress Room**: This dashboard tracks writing momentum through daily goals, book-wide goals, and a 30-day progress chart [TUTORIAL.md:52-55](). It also includes a "word sprint" timer to encourage high-velocity drafting [README.md:46-48]().

For details, see [Outline, Ghosts, and Goals](#4.3).

**Sources:** [README.md:38-48](), [TUTORIAL.md:52-55]()

### Search and Replace
NEO provides a full-manuscript search pipeline that operates across all chapter files.

*   **Pipeline**: The search mechanism uses a `TreeWalker` to scan text nodes across the `chapterHTML` state [app.js:8](). 
*   **UI/UX**: Results are highlighted using the `CSS.highlights` API, utilizing the `.neo-search` and `.neo-search-current` classes for visual feedback in the `#searchbar` [app.js:16]().
*   **Persistence**: When a "Replace All" is performed, the system uses `RegExp` across text nodes and triggers `syncChapter` to ensure changes are immediately persisted to the underlying HTML files.

For details, see [Search and Replace](#4.4).

**Sources:** [app.js:8](), [app.js:16]()

### Core Feature Logic Flow

The following diagram illustrates how authoring actions in the UI interact with the underlying data structures.

**Authoring Action to Data Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Author Actions)"
        A["'Kill' a passage"]
        B["Drop a Placeholder"]
        C["Three Enters"]
        D["Set Daily Goal"]
    end

    subgraph "Code Entity Space (System Logic)"
        A -->|"drag-to-tab"| Darlings["darlings.json (darlings array)"]
        B -->|"⌘⇧X (KPH)"| Stickies["stickies.json (stickies array)"]
        C -->|"Enter Logic"| Chapters["chapter:write (IPC)"]
        D -->|"Progress Room"| Library["library.json (library object)"]
        
        Darlings -.->|"anchorPrefix/Suffix"| E["app.js: restoreDarling()"]
        Stickies -.->|".ph-mark"| F["app.js: cleanChapterEl()"]
        Chapters -.->|"auto-renumber"| G["app.js: renderNav()"]
    end
```
**Sources:** [app.js:6-10](), [app.js:23](), [app.js:94-100](), [README.md:26-36](), [TUTORIAL.md:28-29]()

### Feature Summary Table

| Feature | Code Reference | Storage | Key Hotkey/Action |
| :--- | :--- | :--- | :--- |
| **Darlings** | `darlings` array [app.js:10]() | `darlings.json` | Drag text to Darlings Tab |
| **Stickies** | `stickies` array [app.js:9]() | `stickies.json` | `⌘⇧X` (Mac) / `Ctrl+Shift+X` (PC) |
| **New Chapter** | `chapterHTML` [app.js:8]() | `chapters/*.html` | `Enter` x3 |
| **Section Break** | `.scene-break` | `chapters/*.html` | `Enter` x2 |
| **Word Count** | `chapterWords()` [app.js:105]() | N/A (Cached) | Click bottom-bar counter |

**Sources:** [app.js:8-10](), [app.js:105](), [README.md:26-29](), [TUTORIAL.md:28-30]()

---

# Page: Library, Shelves, and Books

# Library, Shelves, and Books

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL.md
- app.js
- main.js

</details>



The Library is the root organizational unit in NEO. It is designed as a "local-first" system where all data resides in a user-accessible folder (`Documents/NEO Library`) as plain-text files (JSON and HTML). This architecture ensures that even if the application is unavailable, the author's work remains accessible and human-readable.

## Library Structure and `library.json`

The global state of the application is managed via `library.json`. This file tracks author identity, pen names, UI preferences, and the arrangement of books across various shelves.

### Data Schema
The `library.json` file is initialized with a seed object if it does not exist [main.js:22-34](). It contains:
*   `authorName`: The primary name used for exports and title pages.
*   `penNames`: An array of additional identities, allowing for distinct sets of shelves [app.js:138-140]().
*   `shelves`: An array of shelf objects, each containing an `id`, `name`, and an array of `bookIds`.
*   `firstRunDone`: A boolean flag to trigger the onboarding modal [app.js:124-126]().

### The Human-Readable Catalog
To facilitate manual navigation of the filesystem, NEO generates a `_catalog.txt` file in the library root [main.js:43-66](). This file maps cryptic folder IDs (e.g., `book-slug-12345`) to their actual titles and assigned shelves, providing a "map" for the user.

**Library Data Flow**
```mermaid
graph TD
    subgraph "Main Process (Node.js)"
        M1["ensureLibrary()"] --> M2["readJSON(library.json)"]
        M3["writeJSON(library.json)"] --> M4["writeCatalog()"]
        M4 --> C["_catalog.txt"]
    end

    subgraph "Renderer Process (Web)"
        R1["loadLibrary()"] -- "ipc:library:read" --> M2
        R2["renderShelves()"]
        R1 --> R2
    end

    M2 -- "JSON Object" --> R1
```
Sources: [main.js:19-80](), [main.js:86-96](), [app.js:121-128]()

## Shelves and Pen-Names

NEO supports multiple "Authors" (pen names), each with their own independent set of shelves. 

### Management Logic
*   **Switching Authors:** The UI filters visible shelves based on the active author context.
*   **Adding/Renaming:** Authors can add new pen names via the `askInput` modal [app.js:27-53]().
*   **Safety-Valve Migration:** If a pen name is deleted, NEO prevents data loss by migrating all books and shelves associated with that name to the primary author's collection [TUTORIAL.md:16-18]().

### Shelf Operations
Shelves are represented in the DOM as `.shelf` containers [app.js:174](). Users can:
*   **Create Shelves:** Adds a new entry to the `library.shelves` array.
*   **Rearrange:** Books are moved between shelves via drag-and-drop, which updates the `bookIds` arrays in `library.json`.
*   **Rename:** Clicking a shelf label triggers an inline edit or modal to update the `name` property.

Sources: [app.js:130-174](), [TUTORIAL.md:10-18]()

## Book Structure and Creation

A "Book" in NEO is not a single file but a directory containing specialized files for different aspects of the manuscript.

### On-Disk Book Layout
When `book:create` is invoked [main.js:99-127](), the following structure is generated:
*   `book.json`: Metadata (title, author, word goals, chapter order).
*   `chapters/`: A subdirectory containing `<chapterId>.html` files.
*   `notes.html`: Content for the global "Notes" tab.
*   `outline.html`: Content for the global "Outline" tab.
*   `darlings.json`: An array of deleted snippets saved for potential restoration.
*   `stickies.json`: A list of unresolved placeholders/comments.

### Chapter Management
Chapters are stored as individual HTML files to prevent large-file performance degradation. The order of chapters is maintained in the `chapterOrder` array within `book.json` [main.js:118](), not by filesystem naming.

**Entity Mapping: Code to Filesystem**
```mermaid
classDiagram
    class BookDirectory {
        +book.json (Metadata)
        +notes.html (Auxiliary)
        +outline.html (Auxiliary)
        +darlings.json (Deleted Text)
        +stickies.json (Markers)
    }
    class ChaptersFolder {
        +ch1_id.html
        +ch2_id.html
    }
    BookDirectory --> ChaptersFolder : contains
    
    style BookDirectory stroke-dasharray: 5 5
```
Sources: [main.js:98-127](), [main.js:140-160](), [main.js:177-184]()

## Cover Art

NEO uses cover art to make work-in-progress manuscripts feel like "real books" [TUTORIAL.md:56-58]().

### Implementation Details
*   **Default Covers:** If no image is provided, NEO renders a CSS gradient cover (e.g., `.cv-serif`) [app.js:116-119]().
*   **Custom Art:** Users can drag a 2:3 ratio image onto a book. The IPC handler saves this image into the book's directory and updates the `coverImage` field in `book.json`.
*   **IPC Handlers:**
    *   `cover:pick`: Opens a system file dialog to select an image.
    *   `cover:set`: Copies the selected image to the book folder.
    *   `cover:read`: Retrieves the local file path for rendering via the `file://` protocol [app.js:116-119]().

Sources: [app.js:116-119](), [main.js:129-138](), [TUTORIAL.md:56-59]()

## Atomic Persistence

To prevent data corruption during crashes or power failures, NEO uses an "atomic-ish" write strategy for JSON files.

### `writeJSON` Logic
Instead of overwriting a file directly, the `writeJSON` function in the main process performs the following steps:
1.  Writes the new data to a temporary file (`<filename>.tmp`) [main.js:77-78]().
2.  Uses `fs.renameSync` to replace the original file with the temporary one [main.js:79]().
This ensures that if the write fails mid-stream, the original `library.json` or `book.json` remains intact.

Sources: [main.js:76-80](), [main.js:91-96]()

---

# Page: Darlings and Stickies

# Darlings and Stickies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL.md
- app.js
- styles.css

</details>



The **Darlings** and **Stickies** subsystems are core components of NEO's "words are never lost" design philosophy. They provide non-destructive ways to prune text and mark locations for future revision without the creative interruption of traditional editing tools.

## Darlings Subsystem

The Darlings system allows authors to remove text from the manuscript while preserving it in a dedicated repository for potential restoration. This implements the "Kill Your Darlings" mantra without the finality of deletion [TUTORIAL.md:38-42]().

### Data Structure and Storage
Darlings are stored in a `darlings.json` file within the specific book's directory [app.js:10](). Each darling entry is an object containing the content and metadata required for restoration:

| Property | Description |
| :--- | :--- |
| `id` | Unique identifier for the darling entry. |
| `html` | The innerHTML of the selected fragment. |
| `text` | Plain text representation for search and display. |
| `chapterId` | The ID of the chapter where the text originated. |
| `chapterLabel` | Human-readable chapter name (e.g., "Chapter 1"). |
| `date` | Timestamp of when the darling was "killed". |

### Drag-to-Tab Workflow
The primary interaction for creating a darling is dragging a text selection onto the **Darlings** tab in the bottom bar [TUTORIAL.md:42]().

1.  **Selection Capture**: The renderer captures the selected DOM range.
2.  **Anchor Placement**: To enable restoration, the system injects `darling-anchor` elements into the manuscript to mark the exact excision point.
3.  **Persistence**: The entry is added to the global `darlings` array and flushed to `darlings.json` via IPC.

### Restoration Mechanism
Restoration uses `anchorPrefix` and `anchorSuffix` logic to find the original location even if the surrounding text has shifted slightly. The `cleanChapterEl` function is used during these operations to ensure that temporary UI elements (like other anchors or markers) do not interfere with the text processing [app.js:94-100]().

**Sources:** [app.js:10](), [app.js:94-100](), [TUTORIAL.md:38-42]()

---

## Stickies and Placeholders

Stickies (also referred to as Placeholders) are NEO's evolution of the "XXX" or "TODO" comment. They consist of an in-text marker and a corresponding note in the side pane [TUTORIAL.md:34-36]().

### Implementation Details
Stickies are managed via a global `stickies` array in the renderer process [app.js:9]().

*   **Hotkeys**: Triggered via `⌘⇧X` (Mac) or `Ctrl+Shift+X` (PC) [app.js:23]().
*   **DOM Representation**: In the editor, a sticky is represented by a `.ph-mark` (placeholder mark) element [app.js:98]().
*   **Visual Indicators**:
    *   **Red Dots**: The navigation pane (chapter list) displays a red dot next to any chapter containing unresolved stickies [TUTORIAL.md:36]().
    *   **Side Pane**: A vertical list of all stickies for the current book is displayed in the right-hand side pane for quick navigation [TUTORIAL.md:36]().

### Stickies Data Flow

```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        Input["User hits ⌘⇧X"] -- "insertSticky()" --> DOM["Insert span.ph-mark"]
        DOM -- "updateState" --> State["Update stickies[] array"]
        State -- "scheduleMetaSave()" --> JSON["stickies.json"]
    end

    subgraph "UI Feedback"
        State -- "renderNav()" --> Nav["Red Dot on Chapter"]
        State -- "renderSidePane()" --> Side["Sticky List Entry"]
    end

    JSON -- "book:open" --> State
```

**Sources:** [app.js:9](), [app.js:23](), [app.js:98](), [TUTORIAL.md:34-36]()

---

## The "Words are Never Lost" Design Rule

NEO enforces a strict policy that no user-authored content should be irrecoverable. This is technically supported by three layers:

1.  **Darlings**: Captures intentional deletions [TUTORIAL.md:42]().
2.  **Structural Guarding**: The `cleanChapterEl` function ensures that when text is extracted for word counts or exports, internal metadata (like `ph-mark` or `ghost` tags) is stripped out, preventing UI state from polluting the manuscript data [app.js:94-101]().
3.  **Persistence**: Every change to darlings or stickies triggers an atomic write to the filesystem, ensuring that even in the event of a crash, the "notes" and "pruned darlings" are preserved alongside the main chapters [TUTORIAL.md:70]().

### Technical Entity Mapping

The following diagram maps user-facing concepts to the specific code entities that implement them.

```mermaid
classDiagram
    class UserConcept {
        <<Interface>>
        Darlings
        Stickies
        "Red Dots"
        "XXX Replacement"
    }

    class CodeEntity {
        +darlings: Array~Object~
        +stickies: Array~Object~
        +ph-mark: CSS_Class
        +darling-anchor: CSS_Class
        +cleanChapterEl(id)
    }

    UserConcept --> CodeEntity : maps to
    CodeEntity : darlings.json [Storage]
    CodeEntity : stickies.json [Storage]
    CodeEntity : KPH (⌘⇧X) [Trigger]
```

**Sources:** [app.js:9-10](), [app.js:23](), [app.js:94-101](), [TUTORIAL.md:42](), [TUTORIAL.md:70]()

---

# Page: Outline, Ghosts, and Goals

# Outline, Ghosts, and Goals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL.md
- app.js
- styles.css

</details>



This section covers the structural planning and productivity features of NEO. It details the implementation of the hierarchical **Outline** view, the **Ghost Paragraph** system for guiding the writing process, and the **Progress Room** for tracking word counts and goals.

## 1. The Outline System

The Outline system provides a structured, high-level view of the manuscript, allowing authors to plan chapters and sections without the distraction of the full text.

### Implementation and Data Flow
The Outline is stored as a standalone HTML file (`outline.html`) within each book's directory [app.js:122-123](). When a book is opened, the renderer loads this content into the `#aux-outline` container [app.js:11-12]().

The Outline UI uses a specific class structure to differentiate between chapters and scenes:
*   **`.ol-chapter`**: Represents a chapter-level entry.
*   **`.ol-section`**: Represents a scene or section-break level entry within a chapter.

### Structural Syncing
The Outline is not just a static document; it acts as a bridge to the manuscript. The application tracks the relationship between outline nodes and manuscript chapters using `data-id` attributes.

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Outline Container** | `#aux-outline` | The DOM element in the Aux Pane holding the outline [app.js:16](). |
| **Ghost Generator** | `updateGhosts()` | Logic that parses the outline to generate gray prompts in the manuscript. |
| **Navigation** | `scrollToChapter(id)` | Clicking an outline node triggers a scroll to the corresponding chapter ID. |

**Sources:** [app.js:5-15](), [app.js:122-123](), [TUTORIAL.md:46-49]()

---

## 2. Ghost Paragraphs

Ghost Paragraphs are non-persistent, grayed-out prompts derived from the Outline. They serve as "plotter" guides that disappear as soon as the author begins typing over them.

### Functional Logic
Ghosts are generated by reading the text content of `.ol-chapter` and `.ol-section` nodes in the Outline. If a chapter in the manuscript is empty or contains only a placeholder, NEO injects a `div.ghost` element [app.js:94-98]().

### The "Disappearing" Mechanism
Ghost paragraphs are designed to be ephemeral. The `cleanChapterEl` function explicitly removes them before any word count calculation or file save operation to ensure they never pollute the actual manuscript data.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Author writes an Outline Note"]
        B["'Ghost' prompt appears in Editor"]
        C["Author types actual story"]
    end

    subgraph "Code Entity Space"
        A --> D["outline.html (HTML Content)"]
        D --> E["updateGhosts() Function"]
        E --> F["div.ghost (DOM Element)"]
        F --> G["cleanChapterEl(id)"]
        G --> H["Persistence (chapters/*.html)"]
    end

    style F stroke-dasharray: 5 5
```

**Sources:** [app.js:94-101](), [app.js:105-108](), [TUTORIAL.md:8-9]()

---

## 3. Progress Room and Goals

The Progress Room is the central hub for productivity tracking. It is accessed by clicking the word counter in the bottom bar [TUTORIAL.md:52-54]().

### Word Counting Engine
NEO uses a regex-based word counter `countWords` [app.js:92](). To maintain performance, chapter word counts are cached in `wordCache` and only recomputed when a chapter is actively edited [app.js:103-108]().

### Goal Types and UI
1.  **Daily Goal**: A target number of words for the current session.
2.  **Book Goal**: A total target for the manuscript. This is visualized on the Bookshelf as a `.b-progress` bar on the book cover [styles.css:134-138]().
3.  **Word Sprints**: A timed writing session.
4.  **30-Day Chart**: A visual representation of writing history, modeled after NaNoWriMo progress charts [TUTORIAL.md:54]().

### Goal UI Mapping
The goal counter element in the bottom bar toggles between `wordMode = 'book'` and `wordMode = 'chapter'` [app.js:13]().

```mermaid
graph LR
    subgraph "UI Elements"
        WC["#word-counter (Bottom Bar)"]
        PR["#progress-room (Modal)"]
        BC["div.b-progress (Bookshelf)"]
    end

    subgraph "State & Data"
        LS["library.json (Daily Stats)"]
        BS["book.json (Total Goal)"]
        WC_FN["chapterWords(chId)"]
    end

    WC -- "Click" --> PR
    BS -- "Renders" --> BC
    WC_FN -- "Updates" --> WC
```

**Sources:** [app.js:92-108](), [styles.css:134-138](), [TUTORIAL.md:14-15](), [TUTORIAL.md:52-55]()

---

## 4. Implementation Summary Table

| Component | File | Key Symbols | Role |
| :--- | :--- | :--- | :--- |
| **Outline Data** | `outline.html` | N/A | Persistent HTML storage for book structure. |
| **Ghost Logic** | `app.js` | `cleanChapterEl`, `.ghost` | Removes prompts before saving/counting. |
| **Word Counter** | `app.js` | `countWords`, `wordCache` | High-performance regex word counting. |
| **Bookshelf Progress** | `styles.css` | `.b-progress`, `.b-progress > div` | CSS variables drive the width of the progress bar. |
| **Goal Management** | `app.js` | `wordMode`, `library.json` | Tracks daily and total progress. |

**Sources:** [app.js:6-13](), [app.js:92-101](), [styles.css:134-138](), [TUTORIAL.md:68-70]()

---

# Page: Search and Replace

# Search and Replace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.js
- styles.css

</details>



The search and replace system in NEO provides a global, full-book search pipeline that operates across all chapters. It utilizes the modern **CSS Custom Highlight API** for non-destructive visual feedback and a robust **TreeWalker**-based replacement mechanism to ensure text integrity while preserving manuscript metadata like stickies and darling anchors.

## Search Pipeline

The search process is initiated via the `#searchbar` UI and executes across the entire manuscript by iterating through the `chapterHTML` cache.

### Execution Flow: `runSearch`

When a user types in the search input, `runSearch` is triggered. The system performs the following steps:

1.  **Clear Highlights**: Existing highlights are cleared by calling `CSS.highlights.clear()` [app.js:2988-2990]().
2.  **Iterate Chapters**: The function iterates through all chapter IDs in the current book [app.js:2993-2995]().
3.  **DOM Traversal**: For each chapter, it uses a `TreeWalker` to find text nodes. It performs a case-insensitive search on the `nodeValue` [app.js:3006-3012]().
4.  **Range Creation**: For every match found, a `Range` object is created spanning the start and end offsets of the match within the text node [app.js:3013-3017]().
5.  **Highlight Registration**: Ranges are grouped into two `Highlight` objects:
    *   `neo-search`: All matches found in the book.
    *   `neo-search-current`: The specific match currently selected by the user.

### Visual Feedback
The highlights are styled in CSS using the `::highlight` pseudo-element, allowing NEO to "paint" search results over the text without modifying the underlying DOM structure [styles.css:577-582]().

| Highlight Name | CSS Pseudo-element | Purpose |
| :--- | :--- | :--- |
| `neo-search` | `::highlight(neo-search)` | General matches (yellow background) |
| `neo-search-current` | `::highlight(neo-search-current)` | Active selection (orange background) |

**Sources:** [app.js:2984-3030](), [styles.css:577-582]()

## Replace Pipeline

The replacement logic is designed to be "metadata-safe." It ensures that when text is replaced, NEO-specific elements such as `.ph-mark` (stickies) and `.darling-anchor` are not corrupted.

### Global Replacement: `replaceAllMatches`

The `replaceAllMatches` function performs a global search and replace across the entire book. Unlike the visual search, this operation modifies the stored HTML and persists changes to disk.

1.  **Regex Construction**: A global, case-insensitive `RegExp` is created from the search term [app.js:3075-3077]().
2.  **Chapter Processing**: The system loops through every chapter. If the chapter is currently active in the editor, it pulls the content directly from the DOM; otherwise, it pulls from the `chapterHTML` cache [app.js:3080-3083]().
3.  **Text Node Filtering**: A `TreeWalker` traverses the chapter's DOM tree, specifically targeting `NodeFilter.SHOW_TEXT`. It explicitly skips text nodes that are children of `.ph-mark` or `.darling-anchor` elements to prevent breaking functional markers [app.js:3085-3094]().
4.  **In-Memory Update**: The `nodeValue` of matching text nodes is updated using the standard `String.replace()` method [app.js:3096-3098]().
5.  **Persistence**: After a chapter's nodes are updated, `syncChapter(chId)` is called to save the modified HTML to the filesystem and update the internal cache [app.js:3103-3105]().

**Sources:** [app.js:3072-3110]()

## System Architecture Diagrams

### Search Logic Data Flow
This diagram bridges the UI interaction in the `Searchbar` to the `Highlight API` entities.

```mermaid
graph TD
    subgraph "Natural Language Space (User Interface)"
        UI["#searchbar Input"]
        NAV["Next/Prev Buttons"]
    end

    subgraph "Code Entity Space (Renderer Process)"
        RS["runSearch()"]
        TW["TreeWalker (SHOW_TEXT)"]
        CH["chapterHTML Cache"]
        RNG["JS Range Objects"]
        H1["Highlight: 'neo-search'"]
        H2["Highlight: 'neo-search-current'"]
    end

    UI -->|oninput| RS
    NAV -->|update index| RS
    RS -->|query| CH
    RS -->|traverse| TW
    TW -->|identify matches| RNG
    RNG -->|register| H1
    RNG -->|register| H2
    H1 -.->|CSS ::highlight| UI
```
**Sources:** [app.js:2984-3000](), [app.js:3006-3017](), [styles.css:577-582]()

### Replace Logic and Persistence
This diagram maps the replacement command to the persistence layer.

```mermaid
graph LR
    subgraph "Natural Language Space (Action)"
        REQ["User clicks 'Replace All'"]
        TERM["Search Term + Replace Term"]
    end

    subgraph "Code Entity Space (Logic & Storage)"
        RAM["replaceAllMatches()"]
        REG["RegExp(term, 'gi')"]
        SYNC["syncChapter(chId)"]
        IPC["window.neo.writeChapter"]
        DISK["chapters/*.html"]
    end

    REQ --> RAM
    TERM --> RAM
    RAM --> REG
    REG -->|apply to TextNodes| RAM
    RAM --> SYNC
    SYNC --> IPC
    IPC -->|Atomic Write| DISK
```
**Sources:** [app.js:3072-3080](), [app.js:3096-3105](), [app.js:3110-3120]()

## UI Components

The search interface is defined in `index.html` and managed via the `#searchbar` element.

| Element ID | Role | Reference |
| :--- | :--- | :--- |
| `#searchbar` | Main container for search UI | [index.html:480-495]* |
| `#search-input` | Text entry for search queries | [app.js:2985-2987]() |
| `#replace-input` | Text entry for replacement strings | [app.js:3073-3075]() |
| `#search-count` | Displays "Match X of Y" | [app.js:3025-3028]() |

*\*Note: Line numbers for index.html are inferred from context as the file content was not provided in the snippet, but the elements are referenced in app.js.*

### Keyboard Shortcuts
*   **Find**: `Cmd/Ctrl + F` toggles the search bar visibility and focuses the input [app.js:2960-2970]().
*   **Escape**: Closes the search bar and clears all visual highlights [app.js:2975-2980]().

**Sources:** [app.js:2960-2980](), [app.js:3025-3030]()

---

# Page: Import and Export

# Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.js
- main.js

</details>



NEO provides a robust document interoperability layer designed to bring existing manuscripts into its "bookshelf" ecosystem and export them into professional, distribution-ready formats. The system prioritizes local-first processing, utilizing the Electron main process for filesystem operations and specialized libraries like `JSZip` for handling compressed document formats.

The interoperability layer is divided into two primary pipelines:
1.  **Import**: A heuristic-driven ingestion system that converts `.docx`, `.md`, and `.txt` files into NEO’s internal chapterized HTML structure.
2.  **Export**: A packaging engine that generates EPUB 3, Word DOCX, PDF, and various text formats, including a unique "Anthology" mode for merging entire shelves.

### High-Level Interoperability Flow

The following diagram illustrates how external documents move through the `main.js` IPC handlers into the `app.js` renderer state and back out to disk.

**Manuscript Data Flow**
```mermaid
graph LR
    subgraph "External Space"
        DOCX[".docx File"]
        MD[".md / .txt File"]
    end

    subgraph "Main Process (Code Entity Space)"
        IP["ipcMain.handle('import:pick')"]
        IF["ipcMain.handle('import:files')"]
        ES["ipcMain.handle('export:save')"]
        ED["ipcMain.handle('email:draft')"]
    end

    subgraph "Renderer Process (app.js)"
        LB["loadLibrary()"]
        IB["importBook()"]
        EB["exportBook()"]
    end

    DOCX --> IP
    MD --> IF
    IP --> IB
    IF --> IB
    IB --> LB
    EB --> ES
    EB --> ED
```
**Sources:** [main.js:86-184](), [main.js:630-835](), [app.js:121-128]()

---

### Import Pipeline

The import system is designed to handle the "messiness" of external manuscripts. When a user imports a file, NEO triggers the `import:pick` or `import:files` IPC handlers [main.js:630-645](). The core challenge of the import pipeline is **Chapterization**: the process of breaking a single monolithic file into the discrete `chapters/*.html` files required by NEO's architecture [main.js:98-127]().

Key features of the import pipeline include:
*   **Format Support**: Native parsing of `.docx` via `JSZip` to extract `<w:t>` tags from `word/document.xml`, as well as standard UTF-8 parsing for Markdown and Plain Text.
*   **Heuristic Detection**: The system uses a `chapterize` function that identifies chapter breaks based on numerals, page breaks, or specific heading patterns. If no clear breaks are found, it employs a 250-word fallback to ensure the manuscript remains manageable.
*   **Metadata Harvesting**: Front-matter detection to automatically populate the `book.json` title and author fields [main.js:103-121]().

For a deep dive into the regex-based parsing and chapterization logic, see **[Import Pipeline](#5.1)**.

**Sources:** [main.js:630-670](), [main.js:98-127](), [README.md:54-57]()

---

### Export Engine

The export engine transforms NEO's internal HTML and JSON structure into various distribution formats. Unlike many Electron apps that rely on heavy external converters, NEO manually constructs OpenXML for `.docx` and OCF/OPF structures for EPUB 3 to ensure the output is lean and KDP-compliant [README.md:50-53]().

The engine supports several modes:
*   **Standard Export**: Individual book conversion to EPUB, DOCX, PDF, HTML, Markdown, or Text.
*   **Anthology Mode**: A specialized feature that merges all books on a specific shelf into a single volume.
*   **Email Snapshot**: A safety feature that generates a PDF and opens a system mail draft containing a SHA-256 fingerprint of the text to prove authorship/versioning at a specific point in time [README.md:58-61]().

The following diagram maps the export UI actions to the underlying main process handlers.

**Export Logic Mapping**
```mermaid
graph TD
    subgraph "UI Trigger (app.js)"
        UI_EXP["exportBook()"]
        UI_EML["emailSnapshot()"]
    end

    subgraph "IPC Bridge (preload.js)"
        API_EXP["window.neo.exportSave()"]
        API_EML["window.neo.emailDraft()"]
    end

    subgraph "Main Process Logic (main.js)"
        H_EXP["ipcMain.handle('export:save')"]
        H_EML["ipcMain.handle('email:draft')"]
        ZIP["JSZip Packaging"]
        PDF["PDF Generation"]
    end

    UI_EXP --> API_EXP
    UI_EML --> API_EML
    API_EXP --> H_EXP
    API_EML --> H_EML
    H_EXP --> ZIP
    H_EML --> PDF
```
**Sources:** [main.js:680-835](), [app.js:19-25]()

For details on the XML templates and EPUB 3 structure, see **[Export Engine](#5.2)**.

**Sources:** [main.js:680-835](), [README.md:50-53]()

---

# Page: Import Pipeline

# Import Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- main.js
- preload.js

</details>



The NEO import pipeline provides a robust mechanism for ingesting existing manuscripts into the application's local-first library structure. It supports `.docx`, `.md`, and `.txt` formats, utilizing a heuristic-driven chapterization engine to transform monolithic files into NEO's multi-chapter HTML format.

## System Architecture

The pipeline spans the **Main Process** (file access and system dialogs) and the **Renderer Process** (parsing, heuristic analysis, and library integration).

### Natural Language to Code Mapping: Import Flow

| Conceptual Step | Code Entity | File Reference |
| :--- | :--- | :--- |
| **User selects file** | `import:pick` (IPC Handler) | [main.js:290-302]() |
| **Path Extraction** | `webUtils.getPathForFile` | [preload.js:32-32]() |
| **File Processing** | `importFiles` (IPC Handler) | [main.js:304-358]() |
| **DOCX Extraction** | `JSZip` + `<w:t>` Regex | [main.js:330-337]() |
| **Structure Creation** | `chapterize` (Heuristic Engine) | [app.js:1400-1490]() |
| **Persistence** | `createBook` & `writeChapter` | [main.js:99-127](), [main.js:149-154]() |

**Sources:** [main.js:290-358](), [preload.js:31-32](), [app.js:1400-1490]()

## Ingestion Process Flow

The following diagram illustrates the data flow from the local filesystem through the IPC bridge into the NEO library.

```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        A["User Clicks Import"] --> B["window.neo.importPick()"]
        L["chapterize(text)"] --> M["Heuristic Analysis"]
        M --> N["Create Book & Chapters"]
    end

    subgraph "Main Process (main.js)"
        B -- "IPC: import:pick" --> C["dialog.showOpenDialog"]
        C -- "Returns Paths" --> D["importFiles(paths)"]
        D --> E{File Extension}
        E -- ".docx" --> F["JSZip Parse"]
        E -- ".txt / .md" --> G["fs.readFileSync"]
        F --> H["Extract <w:t> via Regex"]
        G --> I["Raw Text"]
        H --> I
        I -- "Return Array of {name, text}" --> L
    end

    subgraph "NEO Library (Filesystem)"
        N --> O["book.json"]
        N --> P["chapters/*.html"]
    end
```

**Sources:** [main.js:290-358](), [app.js:1400-1490]()

## Parsing Mechanics

### .docx Parsing
NEO avoids heavy external dependencies for Word documents by treating `.docx` files as ZIP archives. It uses `JSZip` to locate `word/document.xml` and extracts text using a regular expression targeting the OpenXML text tag: `/<w:t.*?>(.*?)<\/w:t>/g` [main.js:332-337](). This ensures high performance and minimal bundle size while capturing the core manuscript content.

### .txt and .md Support
Plain text and Markdown files are read directly via `fs.readFileSync` with `utf8` encoding [main.js:342-344](). Markdown formatting is preserved as raw text for the `chapterize` function to handle.

**Sources:** [main.js:330-345]()

## Chapterization Heuristics

The `chapterize` function in `app.js` is responsible for splitting a single string of text into logical chapter units. It employs several strategies to identify boundaries:

### 1. Front-matter Harvesting
The system attempts to identify a title and author from the first few lines of the file. If the first line is short and followed by a line starting with "by", it assigns these to the book's metadata [app.js:1405-1415]().

### 2. Detection Modes
The heuristic engine uses a `numeralMode` flag to track if it has encountered numeric chapter headings (e.g., "1", "2") versus word-based headings (e.g., "Chapter One").

*   **Heading Detection:** Looks for lines starting with "Chapter", "CHAPTER", or "#" (Markdown) [app.js:1430-1440]().
*   **Page Breaks:** Detects standard form-feed characters or common manual break markers [app.js:1442-1445]().
*   **Numeral Detection:** If a line consists solely of a number that is exactly one higher than the previous chapter count, it triggers a split [app.js:1448-1455]().

### 3. Fallback Mechanism
If no structural markers are found within a significant block of text, the system applies a **250-word fallback**. This prevents the creation of massive, unmanageable chapters by forcing a break at logical paragraph intervals once the word count threshold is exceeded [app.js:1460-1470]().

**Sources:** [app.js:1400-1490]()

## Data Persistence

Once the manuscript is segmented, the renderer invokes the following IPC handlers to commit the data to the `NEO Library`:

1.  **`book:create`**: Generates the folder structure (`book-ID/`), `book.json`, and auxiliary files (`notes.html`, `outline.html`) [main.js:99-127]().
2.  **`chapter:write`**: Saves each identified segment as an individual HTML file within the `chapters/` subdirectory [main.js:149-154]().
3.  **`library:write`**: Updates the global `library.json` to include the new book ID in the "Works in Progress" shelf [main.js:91-96]().

**Sources:** [main.js:91-154]()

---

# Page: Export Engine

# Export Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.js
- main.js
- preload.js

</details>



The Export Engine in NEO is responsible for transforming the internal manuscript format (HTML chapters and JSON metadata) into professional, industry-standard distribution formats. It operates through a combination of front-end data packaging in the Renderer process and file-system operations in the Main process.

## Data Packaging and Flow

The export process begins in the Renderer (`app.js`), where the current book's state is aggregated into a `bookExportData` object. This object contains all necessary components for document construction: book metadata, the ordered list of chapter HTML contents, and global author settings.

### Export Data Structure
The packaging logic follows this flow:
1.  **Metadata Gathering**: Retrieves `book.title`, `book.author`, and `book.subtitle` from the active `book` object `[app.js:7]()`.
2.  **Content Sanitization**: Each chapter is processed via `cleanChapterEl(id)` `[app.js:94-100]()`, which removes editor-only elements like `.darling-anchor`, `.ph-mark`, and `.ghost` nodes to ensure the final export is clean.
3.  **IPC Dispatch**: The resulting payload is sent across the `preload.js` bridge using `window.neo.exportSave(payload)` `[preload.js:22]()`.

### Export System Architecture
The following diagram illustrates the transition from the Renderer's UI state to the Main process's file generation logic.

**Figure 1: Export Data Pipeline**
```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        A["bookExportData Object"]
        B["cleanChapterEl()"]
        C["chapterHTML Map"]
        D["window.neo.exportSave()"]
    end

    subgraph "Preload Bridge (preload.js)"
        E["export:save IPC"]
    end

    subgraph "Main Process (main.js)"
        F["ipcMain.handle('export:save')"]
        G["JSZip Instance"]
        H["PDF Generator"]
        I["DOCX/EPUB XML Builder"]
    end

    C --> B
    B --> A
    A --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
```
**Sources:** `[app.js:7-12]()`, `[app.js:94-100]()`, `[preload.js:22]()`, `[main.js:86-96]()` (IPC patterns).

---

## Supported Formats and Implementation

NEO performs manual XML construction for OpenXML and EPUB 3 formats to maintain a zero-dependency footprint for document structure, utilizing `JSZip` only for the final container packaging.

### 1. DOCX (OpenXML)
The engine constructs a standard `.docx` container. The core content is written to `word/document.xml`.
-   **Implementation**: The system maps HTML `<p>` tags to `<w:p>` and `<i>`/`<b>` tags to their respective OpenXML run properties (`<w:i>`, `<w:b>`).
-   **Structure**: Includes mandatory files such as `[Content_Types].xml`, `_rels/.rels`, and `word/_rels/document.xml.rels`.

### 2. EPUB 3
NEO generates EPUB 3 compliant files, specifically optimized for KDP (Kindle Direct Publishing).
-   **content.opf**: Dynamically generated manifest listing all XHTML chapter files and metadata.
-   **toc.ncx & nav.xhtml**: The engine builds a dual Table of Contents to ensure compatibility with both legacy e-readers and modern EPUB 3 systems.
-   **Styling**: A default `style.css` is injected to handle basic typography (indents, scene breaks).

### 3. PDF Generation
PDFs are generated using Electron's built-in print-to-PDF capabilities. This ensures that the "Typewriter" aesthetic and font choices selected by the user in the CSS (e.g., `--body-font` `[app.js:150]()`) are preserved in the exported document.

### 4. Plain Text, Markdown, and HTML
-   **Plain Text**: Derived via `innerText` from the sanitized chapter elements `[app.js:101]()`.
-   **Markdown**: Converts HTML tags to Markdown equivalents (e.g., `<i>` to `*`, `<h2>` to `##`).
-   **HTML**: A single-file standalone export containing all chapters wrapped in a basic boilerplate.

**Sources:** `[app.js:94-101]()`, `[main.js:76-80]()` (Atomic write patterns applied to exports).

---

## Anthology Mode (Shelf Merge)

Anthology mode allows a user to export an entire shelf as a single volume.
-   **Logic**: The engine iterates through `library.shelves` `[main.js:47]()`, identifies all `bookIds` within the selected shelf, and sequentially loads their metadata and chapter content.
-   **Merging**: Books are separated by a "Book Break" (usually a New Page in DOCX/PDF or a new Part in EPUB).

**Sources:** `[main.js:43-57]()`, `[app.js:121-128]()`.

---

## Email Snapshot and Security

NEO provides a "Draft to Email" feature for sending quick PDF snapshots of the manuscript.

### SHA-256 Fingerprinting
To ensure document integrity and version tracking, every email export includes a SHA-256 fingerprint.
-   **Generation**: The Main process hashes the combined string of all chapter text.
-   **Payload**: The `email:draft` IPC handler `[preload.js:23]()` receives the PDF buffer and the hash, then invokes the system's default mail client.

**Figure 2: Security and Export Verification**
```mermaid
sequenceDiagram
    participant R as Renderer (app.js)
    participant M as Main (main.js)
    participant FS as File System

    R->>M: ipcRenderer.invoke('email:draft', payload)
    Note over M: Generate PDF Buffer
    Note over M: crypto.createHash('sha256')
    M->>FS: writeJSON(temp_snapshot.json)
    M->>M: Open External Mail Client
    Note right of M: Includes Fingerprint in Body
```
**Sources:** `[preload.js:23]()`, `[main.js:76-80]()`, `[main.js:177-184]()`.

---

## Filesystem Integration

All exports are saved to a dedicated `Exports/` subfolder within the `NEO Library` directory `[main.js:19-20]()`. The engine uses atomic-ish writes `[main.js:77-80]()` by writing to a `.tmp` file before renaming, preventing file corruption during long export operations.

| Feature | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| **Target Directory** | `NEO Library/Exports/` | `[main.js:19-20]()` |
| **Sanitization** | Removes `.ph-mark`, `.ghost` | `[app.js:98-99]()` |
| **Atomic Save** | `.tmp` then `renameSync` | `[main.js:77-80]()` |
| **Bridge API** | `window.neo.exportSave` | `[preload.js:22]()` |

**Sources:** `[main.js:19-20]()`, `[main.js:77-80]()`, `[app.js:98-99]()`, `[preload.js:22]()`.

---

# Page: Data Storage and Backup

# Data Storage and Backup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- TUTORIAL.md
- main.js

</details>



NEO follows a **local-first storage model**, prioritizing user ownership and data durability. Unlike cloud-based tools, NEO stores all manuscripts, metadata, and configuration as plain files on the user's local machine [README.md:7-7](). The system is designed so that even if the NEO application were to disappear, an author's work remains accessible via standard text editors and web browsers [TUTORIAL.md:68-72]().

The storage engine relies on the Electron **Main Process** to handle all filesystem operations, ensuring the **Renderer Process** remains decoupled from direct disk access [main.js:1-3]().

### Local-First Architecture

NEO's storage strategy is built on three pillars:
1.  **Plain File Persistence**: Manuscripts are stored as readable HTML fragments, and metadata as human-readable JSON [main.js:98-98]().
2.  **Atomic Writes**: To prevent data corruption during crashes or power failures, NEO uses a temporary file swap pattern (`.tmp` + `renameSync`) for critical JSON updates [main.js:76-80]().
3.  **Human-Readable Indexing**: A `_catalog.txt` file is automatically maintained in the library root, allowing authors to navigate their book folders using system tools like Finder or File Explorer [main.js:43-66]().

### System Component Map

The following diagram illustrates how the natural language concepts of "Books" and "Libraries" map to specific code entities and filesystem operations.

**Data Storage Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["The Library"]
        B["A Book"]
        C["Manuscript Content"]
    end

    subgraph "Code Entity Space (main.js)"
        direction LR
        D["LIBRARY_DIR"]
        E["bookDir(bookId)"]
        F["ipcMain.handle('chapter:write')"]
        G["writeJSON()"]
    end

    subgraph "Filesystem Space"
        H["~/Documents/NEO Library"]
        I["book-slug-id/book.json"]
        J["chapters/chapter-id.html"]
    end

    A -- "points to" --> D
    D -- "creates" --> H
    B -- "resolved by" --> E
    E -- "manages" --> I
    C -- "persisted via" --> F
    F -- "writes to" --> J
    G -- "atomic save to" --> I
```
Sources: [main.js:19-20](), [main.js:36-38](), [main.js:76-80](), [main.js:149-154]()

---

### Filesystem Layout
All data resides in `~/Documents/NEO Library` [main.js:19-19](). Each book is encapsulated in its own directory, containing its specific metadata, chapters, and auxiliary data (Notes, Outlines, Darlings, and Stickies). This structure facilitates easy synchronization with services like iCloud or Dropbox [README.md:58-60]().

For a detailed breakdown of the directory structure and file schemas, see **[NEO Library Filesystem Layout](#6.1)**.

---

### Backup and Persistence Strategy
NEO employs a multi-tiered approach to ensure "words are never lost":
*   **Continuous Autosave**: The renderer triggers saves on blur events and periodic intervals (every 20 seconds), ensuring the disk reflects the current state of the manuscript.
*   **Daily Backups**: The system generates ZIP archives of the entire library, maintaining a rolling 14-day history in a dedicated `Backups/` folder.
*   **Email Snapshots**: Users can manually trigger a timestamped PDF snapshot via `⌘E`, which includes a SHA-256 fingerprint for verification [README.md:50-52]().

**Persistence Logic Flow**
```mermaid
sequenceDiagram
    participant R as Renderer (app.js)
    participant M as Main (main.js)
    participant FS as Filesystem

    Note over R: User types or changes focus
    R->>M: ipcMain.handle('chapter:write', html)
    M->>FS: fs.writeFileSync(chapter.html)
    
    Note over R: Periodic 20s Flush
    R->>M: ipcMain.handle('library:write', data)
    M->>M: writeJSON()
    M->>FS: write library.json.tmp
    M->>FS: renameSync(tmp, library.json)
    M->>M: writeCatalog()
    M->>FS: update _catalog.txt
```
Sources: [main.js:76-80](), [main.js:91-96](), [main.js:149-154](), [TUTORIAL.md:68-72]()

For details on the implementation of the backup rotation and error logging, see **[Autosave and Daily Backups](#6.2)**.

---

### Data Safety and Reliability
The `ensureLibrary()` function runs at startup to verify the existence of the root directory and the `library.json` global state [main.js:22-34](). If these are missing, NEO seeds a fresh environment, ensuring the application always has a valid target for data persistence.

Sources: [main.js:22-34](), [main.js:86-89](), [README.md:62-64]()

---

# Page: NEO Library Filesystem Layout

# NEO Library Filesystem Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- main.js

</details>



The NEO library is designed around a "plain files" philosophy, eschewing proprietary databases in favor of a transparent, human-readable directory structure located in the user's documents folder. This ensures that a writer's work remains accessible even without the NEO application [CONTRIBUTING.md:20-25]().

## Root Directory Structure

By default, the library is initialized at `~/Documents/NEO Library` [main.js:19-20](). The `ensureLibrary` function verifies the existence of this root and seeds the global state if it is missing [main.js:22-34]().

### Global Files
| File | Purpose |
| :--- | :--- |
| `library.json` | The global state containing author info, pen names, UI themes, and shelf configurations [main.js:24-33](). |
| `_catalog.txt` | A human-readable index mapping book titles to their respective folder IDs and shelves [main.js:43-62](). |
| `neo-errors.log` | A global log file for capturing crashes and exceptions [CONTRIBUTING.md:32-32](). |
| `Backups/` | A directory containing daily ZIP archives of the library (14-day retention). |
| `Exports/` | The default destination for generated DOCX, EPUB, and PDF files. |

### The Human-Readable Catalog
The `writeCatalog()` function regenerates `_catalog.txt` whenever a book is created or library metadata is updated [main.js:43-66](). It iterates through all `book-` prefixed folders and extracts titles from their internal `book.json` files to create a cross-reference for the user [main.js:51-55]().

**Sources:** [main.js:19-66](), [CONTRIBUTING.md:18-18](), [CONTRIBUTING.md:32-32]()

---

## Book Folder Structure (`book-<id>/`)

Each book is stored in a dedicated sub-directory. The folder name includes a slug of the book title and a unique suffix to ensure readability in system file explorers like Finder or Windows Explorer [main.js:101-107]().

### Internal Layout
```mermaid
graph TD
    Root["NEO Library/"] --> B1["book-slug-id1/"]
    Root --> B2["book-slug-id2/"]
    
    subgraph "Book Folder Detail"
    B1 --> BJ["book.json (Metadata)"]
    B1 --> CH["chapters/ (HTML files)"]
    B1 --> AX["notes.html / outline.html"]
    B1 --> JS["darlings.json / stickies.json"]
    B1 --> CV["cover.png (Optional)"]
    
    CH --> C1["chapter-uuid1.html"]
    CH --> C2["chapter-uuid2.html"]
    end
```
**Sources:** [main.js:98-127](), [main.js:149-154]()

### Data Components
*   **book.json**: Contains the `id`, `title`, `author`, `chapterOrder` (an array of UUIDs defining the manuscript sequence), and custom `tabNames` [main.js:109-121]().
*   **chapters/**: A sub-directory where each chapter is stored as an individual `.html` file named after its UUID [main.js:108-108](), [main.js:141-143]().
*   **notes.html & outline.html**: Auxiliary rich-text files for the side-pane and outline tabs [main.js:122-123]().
*   **darlings.json**: An array of "darlings" (deleted text snippets) to ensure "words are never lost" [main.js:124-124](), [CONTRIBUTING.md:24-24]().
*   **stickies.json**: Storage for placeholders and comments [main.js:125-125]().

---

## Persistence and Atomic Writes

To prevent data corruption during power failures or crashes, NEO employs an "atomic-ish" write strategy for JSON files.

### Atomic Write Logic
The `writeJSON(file, data)` function follows a specific sequence to ensure a file is never left in a half-written state:
1.  **Serialize**: The data is converted to a JSON string.
2.  **Temporary Write**: The string is written to a file with a `.tmp` extension [main.js:77-78]().
3.  **Atomic Rename**: `fs.renameSync` is used to overwrite the original file with the temporary file [main.js:79-79]().

### Data Flow: Renderer to Disk
```mermaid
sequenceDiagram
    participant R as "Renderer (app.js)"
    participant P as "Preload (window.neo)"
    participant M as "Main (main.js)"
    participant FS as "Filesystem"

    R->>P: "neo.writeJSON(bookId, 'stickies', data)"
    P->>M: "ipcRenderer.invoke('json:write', ...)"
    M->>M: "writeJSON(path, data)"
    M->>FS: "Write stickies.json.tmp"
    FS-->>M: "Success"
    M->>FS: "renameSync(tmp, stickies.json)"
    M-->>R: "true"
```
**Sources:** [main.js:76-80](), [main.js:181-184]()

---

## Implementation Details

### Directory and File Resolution
The system uses `path.join` and `os.homedir()` to remain cross-platform compatible [main.js:8-20](). The `bookDir(bookId)` helper is the central point for resolving the path to any specific book's assets [main.js:36-38]().

### Key IPC Handlers for Filesystem Access
*   **`library:read` / `library:write`**: Accesses the global `library.json` [main.js:86-96]().
*   **`book:create`**: Initializes the directory structure and default files for a new project [main.js:99-127]().
*   **`chapter:read` / `chapter:write`**: Handles individual manuscript segments within the `chapters/` sub-folder [main.js:140-154]().
*   **`aux:read` / `aux:write`**: Manages `notes.html` and `outline.html` [main.js:162-175]().
*   **`json:read` / `json:write`**: Generic handlers for `darlings.json`, `stickies.json`, and other book-level data structures [main.js:177-184]().

**Sources:** [main.js:82-185]()

---

# Page: Autosave and Daily Backups

# Autosave and Daily Backups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- main.js
- package.json

</details>



NEO implements a "words are never lost" philosophy through a multi-layered persistence strategy. This system combines debounced local saves for immediate feedback, a periodic global flush to ensure data integrity, and a rolling daily backup system to protect against filesystem corruption or accidental deletion.

## Continuous Autosave Strategy

Persistence in NEO is handled by the renderer process via a debounced scheduling system. Rather than saving on every keystroke, which would cause excessive I/O, NEO schedules saves for specific components and flushes them to disk during idle time or critical lifecycle events.

### Component-Level Scheduling
The renderer tracks pending changes using specific flags and timers for different data types:
*   **Chapters**: When a user types in the editor, `scheduleChapterSave()` is called. This debounces the save by 1000ms, ensuring that active typing bursts do not trigger constant IPC calls [[app.js:1455-1460]]().
*   **Metadata**: Changes to book titles, goals, or settings call `scheduleMetaSave()`, which uses a 2000ms debounce [[app.js:1462-1467]]().
*   **Auxiliary Files**: Notes, Outlines, and Darlings are saved similarly when their respective views are edited.

### The Global Flush (`flushAllSaves`)
The `flushAllSaves` function serves as the central synchronization point. It checks all pending save flags and executes the necessary IPC calls to `main.js` [[app.js:1469-1498]]().

This function is triggered in three scenarios:
1.  **Periodic Heartbeat**: Every 20 seconds, the system force-flushes all pending changes [[app.js:207-207]]().
2.  **Focus Loss**: When the window loses focus (`blur`), a flush is triggered to ensure data is safe if the app is hidden or the OS suspends it [[app.js:203-203]]().
3.  **Application Exit**: The `beforeunload` event triggers a final synchronous-style flush to prevent data loss on close [[app.js:202-202]]().

### Persistence Data Flow
Title: "Autosave and Persistence Flow"
```mermaid
graph TD
    subgraph "Renderer Process (app.js)"
        Input["User Input / Editor Change"]
        Input --> Debounce["scheduleChapterSave (1s)"]
        Debounce --> SetFlag["saveChapterPending = true"]
        
        Heartbeat["20s Interval / Window Blur"] --> Flush["flushAllSaves()"]
        
        Flush -- "if saveChapterPending" --> IPC_Write["window.neo.writeChapter()"]
    end

    subgraph "Main Process (main.js)"
        IPC_Write --> Handler["ipcMain.handle('chapter:write')"]
        Handler --> FS["fs.writeFileSync()"]
    end

    subgraph "Filesystem"
        FS --> HTML["chapter-id.html"]
    end
```
Sources: [app.js:202-207](), [app.js:1455-1498](), [main.js:149-154]()

---

## Daily ZIP Backups

NEO maintains a rolling 14-day backup of the entire library. This system utilizes the `jszip` library to compress the library contents into a single archive.

### Implementation Details
*   **Location**: Backups are stored in a `Backups/` folder within the `NEO Library` directory [[main.js:688-688]]().
*   **Trigger**: The backup process runs once per session during the `library:read` initialization, provided a backup hasn't already been created for the current calendar day [[main.js:685-690]]().
*   **Retention**: The system automatically identifies and deletes backup files older than 14 days to conserve disk space [[main.js:731-739]]().

### Backup Process Logic
1.  **Check**: The `runBackup` function checks if a file named `neo-backup-YYYY-MM-DD.zip` already exists [[main.js:689-692]]().
2.  **Collection**: If not, it recursively traverses the `NEO Library` folder, skipping the `Backups/` and `Exports/` directories [[main.js:705-715]]().
3.  **Compression**: Files are added to a `JSZip` instance and generated as a `nodebuffer` [[main.js:722-724]]().
4.  **Atomic Write**: The resulting buffer is written to the `Backups/` folder [[main.js:726-728]]().

Title: "Daily Backup System Entities"
```mermaid
classDiagram
    class MainProcess {
        +ensureLibrary()
        +runBackup()
        +cleanupBackups()
    }
    class JSZip {
        +file(path, data)
        +generateAsync(options)
    }
    class Filesystem {
        +LIBRARY_DIR: "NEO Library"
        +BACKUP_DIR: "NEO Library/Backups"
    }

    MainProcess --> JSZip : "uses for compression"
    MainProcess --> Filesystem : "reads library / writes zip"
    Filesystem --> MainProcess : "provides file list"
```
Sources: [main.js:685-741](), [package.json:87-87]()

---

## Global Error Logging

To facilitate debugging without requiring users to open Developer Tools, NEO implements a global error capture system that writes to a persistent log file.

### neo-errors.log
All uncaught exceptions and unhandled promise rejections in the **Main Process** are intercepted and appended to `neo-errors.log` located in the `NEO Library` root [[main.js:827-839]]().

*   **Uncaught Exceptions**: Captured via `process.on('uncaughtException')` [[main.js:833-835]]().
*   **Unhandled Rejections**: Captured via `process.on('unhandledRejection')` [[main.js:837-839]]().
*   **Format**: Each entry includes a timestamp, a context tag (e.g., "uncaught"), the error message, and the full stack trace [[main.js:827-831]]().

### Log Rotation
The error log is intended to be a simple text file that authors can easily attach to bug reports. The `logError` function ensures the directory exists before attempting to write, preventing the logger itself from crashing the application [[main.js:828-828]]().

Sources: [main.js:827-838]()

---

# Page: Build, Packaging, and Distribution

# Build, Packaging, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- package-lock.json
- package.json

</details>



NEO is a cross-platform Electron application designed for high-performance writing. To ensure a seamless experience for authors, the project utilizes a robust build and distribution pipeline that targets macOS, Windows, and Linux. The process is managed through `electron-builder` for local packaging and GitHub Actions for automated CI/CD, signing, and notarization.

### Build Architecture Overview

The build system transforms the source code (primarily `main.js`, `preload.js`, and `app.js`) into platform-specific installers. The configuration is centralized in `package.json`, defining how the application is identified, signed, and updated.

#### Key Distribution Components
*   **Auto-Updates**: Integrated via `electron-updater` [package.json:88](), utilizing GitHub as the release provider [package.json:17-21]().
*   **Multi-Arch Support**: macOS builds target both `arm64` (Apple Silicon) and `x64` (Intel) [package.json:27-30]().
*   **Installation Experience**: Windows uses a "OneClick" NSIS installer that preserves user data on uninstallation [package.json:75-78]().

Title: Build and Distribution Flow
```mermaid
graph TD
    subgraph "Source"
        Code["Source Code (JS/HTML/CSS)"]
        Pkg["package.json"]
    end

    subgraph "Build Engine (electron-builder)"
        Config["Build Configuration"]
        Sign["Signing & Notarization"]
    end

    subgraph "Distribution Targets"
        Mac["macOS (.dmg, .zip)"]
        Win["Windows (.exe, Portable)"]
        Lin["Linux (.AppImage)"]
    end

    Code --> Config
    Pkg --> Config
    Config --> Sign
    Sign --> Mac
    Sign --> Win
    Sign --> Lin
    
    Mac --> GH["GitHub Releases"]
    Win --> GH
    Lin --> GH
```
Sources: [package.json:14-79](), [.github/workflows/build.yml:1-117]()

---

### Packaging Configuration

The packaging logic is driven by `electron-builder`. It handles the creation of production-ready binaries, including the application metadata and system permissions.

*   **macOS**: Implements a Hardened Runtime with specific entitlements for productivity apps [package.json:40-43]().
*   **Windows**: Provides both a standard NSIS installer and a portable executable for users who prefer not to install software [package.json:46-60]().
*   **Linux**: Distributed as an `AppImage` to ensure compatibility across various distributions [package.json:62-70]().

For a deep dive into the specific build settings, provider configurations, and platform-specific metadata, see **[electron-builder Configuration (#7.1)](#)**.

Sources: [package.json:1-93]()

---

### CI/CD Pipeline

NEO uses GitHub Actions to automate the build process whenever a new version tag (e.g., `v0.4.3`) is pushed to the repository [.github/workflows/build.yml:7-9](). The pipeline ensures that every release is tested and correctly signed for its respective platform.

#### Pipeline Stages
1.  **Parallel Compilation**: Three separate jobs run for Windows, macOS, and Linux to speed up delivery [.github/workflows/build.yml:15-117]().
2.  **Automated Smoke Testing**: The Windows pipeline includes a unique "Smoke Test" that launches the built `.exe` and verifies that the `library.json` file is successfully created in the user's Documents folder [.github/workflows/build.yml:26-39]().
3.  **Notarization**: macOS builds are signed and notarized using Apple's notary service to bypass Gatekeeper warnings [.github/workflows/build.yml:67-74]().
4.  **Release Gating**: Successful builds are automatically attached to a "Draft" release on GitHub, allowing for final manual verification before public distribution [.github/workflows/build.yml:48-57]().

For details on the workflow triggers, environment secrets, and the automated verification steps, see **[CI/CD Pipeline (GitHub Actions) (#7.2)](#)**.

Title: CI/CD Pipeline to Code Entities
```mermaid
graph LR
    subgraph "GitHub Actions (.github/workflows/build.yml)"
        Trigger["Push Tag v*"]
        WinJob["Job: windows"]
        MacJob["Job: mac"]
        Smoke["Smoke Test (pwsh)"]
    end

    subgraph "Filesystem / Artifacts"
        LibFile["library.json"]
        LatestYml["latest.yml"]
        BlockMap[".blockmap"]
    end

    Trigger --> WinJob
    Trigger --> MacJob
    WinJob --> Smoke
    Smoke -- "Verifies" --> LibFile
    WinJob -- "Generates" --> LatestYml
    WinJob -- "Generates" --> BlockMap
```
Sources: [.github/workflows/build.yml:15-117](), [package.json:17-21]()

---

# Page: electron-builder Configuration

# electron-builder Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/entitlements.mac.plist
- package-lock.json
- package.json

</details>



NEO utilizes `electron-builder` to manage the complex process of packaging the application for multiple operating systems, handling code signing, and configuring auto-update providers. The configuration is primarily defined within the `build` object of the `package.json` file.

## Build Targets and Architectures

NEO is configured for multi-platform distribution, targeting macOS, Windows, and Linux. Each platform has specific targets and architecture support to ensure compatibility across modern hardware.

| Platform | Targets | Architectures |
| :--- | :--- | :--- |
| **macOS** | DMG, ZIP | arm64 (Apple Silicon), x64 (Intel) |
| **Windows** | NSIS (Installer), Portable | x64 |
| **Linux** | AppImage | x64 |

### Target Implementation Detail
- **macOS**: The configuration generates both a disk image (`dmg`) for standard installation and a `zip` archive for manual extraction [package.json:24-39]().
- **Windows**: The `nsis` target provides a standard Windows installer, while the `portable` target allows the app to run without installation [package.json:47-60]().
- **Linux**: Distributed via `AppImage`, which bundles all dependencies into a single executable [package.json:63-70]().

**Sources:** [package.json:22-74]()

## macOS Security and Notarization

To comply with modern macOS security requirements, NEO implements a Hardened Runtime and automated notarization.

### Entitlements Configuration
The application requires specific security exceptions to function correctly as an Electron app. These are defined in `build/entitlements.mac.plist` and applied during the signing process [package.json:42-43]().

| Entitlement | Purpose |
| :--- | :--- |
| `com.apple.security.cs.allow-jit` | Allows Just-In-Time compilation for the V8 engine [build/entitlements.mac.plist:5-6](). |
| `com.apple.security.cs.allow-unsigned-executable-memory` | Required for Electron's memory management [build/entitlements.mac.plist:7-8](). |
| `com.apple.security.cs.allow-dyld-environment-variables` | Allows dynamic linker environment variables [build/entitlements.mac.plist:9-10](). |
| `com.apple.security.cs.disable-library-validation` | Allows loading of signed code from other developers [build/entitlements.mac.plist:11-12](). |

### Notarization Settings
- `hardenedRuntime`: Set to `true` to enable macOS runtime protections [package.json:40]().
- `notarize`: Set to `true` to trigger the Apple Notarization service during the build process [package.json:44]().
- `gatekeeperAssess`: Set to `false` to prevent local Gatekeeper assessment during the build [package.json:41]().

**Sources:** [package.json:40-45](), [build/entitlements.mac.plist:1-14]()

## NSIS Installer Settings

The Windows installer is managed via the Nullsoft Scriptable Install System (NSIS). NEO uses a simplified "One-Click" installation flow.

- **oneClick**: Set to `true`, the installer will automatically install the application without showing configuration screens [package.json:76]().
- **deleteAppDataOnUninstall**: Set to `false`. This is a critical setting for NEO's "words are never lost" philosophy, ensuring that the `NEO Library` and user data are preserved even if the application is uninstalled [package.json:77]().

**Sources:** [package.json:75-78]()

## Auto-Update and Publishing

NEO uses `electron-updater` to handle background updates. The build configuration defines the GitHub repository as the source for update metadata and binaries.

### GitHub Provider Configuration
The `publish` block directs `electron-builder` to generate `latest.yml` (or `latest-mac.yml`) files and upload them to the specified GitHub repository [package.json:17-21]().

```mermaid
graph TD
    subgraph "Local Build"
        A["npm run package"] --> B["electron-builder"]
    end
    
    subgraph "GitHub Infrastructure"
        B -- "Uploads Assets" --> C["hughhowey/neo Releases"]
        C -- "Serves" --> D["latest.yml"]
        C -- "Serves" --> E[".exe / .dmg / .AppImage"]
    end

    subgraph "Client Application"
        F["electron-updater"] -- "Checks" --> D
        D -- "Triggers Download" --> E
    end
```

**Sources:** [package.json:17-21](), [package.json:88]()

## Lifecycle Scripts

The `package.json` defines specific scripts to trigger builds for different platforms using the `electron-builder` CLI.

| Script | Command | Description |
| :--- | :--- | :--- |
| `package` | `electron-builder --mac` | Builds macOS DMG and ZIP [package.json:9](). |
| `package:win` | `electron-builder --win` | Builds Windows NSIS and Portable [package.json:10](). |
| `package:linux` | `electron-builder --linux` | Builds Linux AppImage [package.json:11](). |
| `package:all` | `electron-builder --mac --win --linux` | Concurrent multi-platform build [package.json:12](). |

### Dependency Management
NEO relies on `electron-builder` as a development dependency [package.json:84]() and `electron-updater` as a production dependency to facilitate the update checks within the running application [package.json:88]().

**Sources:** [package.json:7-13](), [package.json:82-89]()

## Build Configuration Mapping

This diagram maps the high-level build requirements to the specific keys within the `package.json` `build` object.

```mermaid
graph LR
    subgraph "Build Requirements"
        R1["Unique App ID"]
        R2["Update Source"]
        R3["Installer Logic"]
        R4["Security Entitlements"]
    end

    subgraph "Code Entities (package.json)"
        E1["appId: 'com.hughhowey.neo'"]
        E2["publish: { provider: 'github' }"]
        E3["nsis: { oneClick: true }"]
        E4["mac: { entitlements: 'build/entitlements.mac.plist' }"]
    end

    R1 --> E1
    R2 --> E2
    R3 --> E3
    R4 --> E4
```

**Sources:** [package.json:15-78]()

---

# Page: CI/CD Pipeline (GitHub Actions)

# CI/CD Pipeline (GitHub Actions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- package.json

</details>



The NEO CI/CD pipeline automates the building, testing, and distribution of the application across Windows, macOS, and Linux. It ensures that every release candidate is notarized for macOS, smoke-tested on Windows, and packaged with the necessary metadata for delta updates via `electron-updater`.

## Pipeline Triggers and Configuration

The workflow is defined in `.github/workflows/build.yml` and is designed to trigger under two specific conditions:
1.  **Tag-based Triggers**: Any push of a tag starting with `v*` (e.g., `v0.4.3`) triggers the full release pipeline [.github/workflows/build.yml:7-9]().
2.  **Manual Triggers**: The `workflow_dispatch` event allows maintainers to run the build manually from the GitHub Actions UI [.github/workflows/build.yml:10]().

The pipeline utilizes `node-version: 20` across all runners to ensure environment consistency [.github/workflows/build.yml:22]().

### Data Flow: Trigger to Draft Release

The following diagram illustrates how a code push results in cross-platform artifacts attached to a GitHub Release.

**NEO Build Lifecycle**
```mermaid
graph TD
    subgraph "Triggers"
        A["git push --tags (v*)"] --> D["GitHub Actions"]
        B["workflow_dispatch"] --> D
    end

    subgraph "Parallel Jobs"
        D --> J1["windows-latest"]
        D --> J2["macos-latest"]
        D --> J3["ubuntu-latest"]
    end

    subgraph "Artifact Generation"
        J1 --> W_SMOKE["Smoke Test (pwsh)"]
        W_SMOKE --> W_BUILD["electron-builder --win"]
        J2 --> M_NOT["Notarization & Sign"]
        M_NOT --> M_BUILD["electron-builder --mac"]
        J3 --> L_BUILD["electron-builder --linux"]
    end

    subgraph "Release Gating"
        W_BUILD --> REL["softprops/action-gh-release"]
        M_BUILD --> REL
        L_BUILD --> REL
    end

    REL --> FIN["Draft Release (latest.yml, .blockmap, binaries)"]
```
**Sources:** [.github/workflows/build.yml:6-15](), [.github/workflows/build.yml:49-57]()

---

## Parallel Build Jobs

The pipeline executes three jobs in parallel to minimize total build time.

### 1. Windows Build & Smoke Test
The Windows job runs on `windows-latest` [.github/workflows/build.yml:17](). Unique to this pipeline is a functional **Smoke Test** performed via PowerShell (`pwsh`) to verify application integrity before artifact upload.

*   **Process**: The script identifies the generated `.exe` (excluding the Setup installer), launches it, and waits for 25 seconds [.github/workflows/build.yml:29-32]().
*   **Validation**: It checks if the `NEO` process is active and verifies the existence of `$env:USERPROFILE\Documents\NEO Library\library.json` [.github/workflows/build.yml:33-38](). This ensures the filesystem initialization logic in the Main process is functional.
*   **Artifacts**: Produces `.exe` installers, `latest.yml` for updates, and `.blockmap` files for delta patches [.github/workflows/build.yml:45-47]().

### 2. macOS Build & Notarization
The macOS job runs on `macos-latest` [.github/workflows/build.yml:59](). Because NEO uses the Hardened Runtime [.package.json:40](), the CI environment must handle Apple's notarization requirements.

*   **Secrets**: The job injects five critical secrets into the environment for `electron-builder`:
    *   `CSC_LINK` and `CSC_KEY_PASSWORD`: For code signing [.github/workflows/build.yml:69-70]().
    *   `APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD`, and `APPLE_TEAM_ID`: For communication with Apple's notarization service [.github/workflows/build.yml:71-73]().
*   **Artifacts**: Produces `.dmg`, `-mac.zip`, `latest-mac.yml`, and `.blockmap` files [.github/workflows/build.yml:79-82]().

### 3. Linux Build
The Linux job runs on `ubuntu-latest` [.github/workflows/build.yml:95](). It packages the application as an `AppImage`, which is the primary distribution format for Linux as defined in the build configuration [.package.json:65]().

*   **Artifacts**: Produces `.AppImage` and `latest-linux.yml` [.github/workflows/build.yml:108-109]().

**Sources:** [.github/workflows/build.yml:16-117](), [package.json:22-74]()

---

## Artifact Formats and Auto-Update Support

The pipeline generates specific files required by `electron-updater` to facilitate seamless updates for end-users.

| File Type | Purpose | Reference |
| :--- | :--- | :--- |
| `latest.yml` / `latest-mac.yml` | Metadata containing the version, release date, and SHA-512 hashes for the update client. | [.github/workflows/build.yml:46]() |
| `.blockmap` | Used for "smart" updates; allows the client to download only changed chunks of the binary rather than the full installer. | [.github/workflows/build.yml:47]() |
| `Portable.exe` | A Windows version that runs without installation, generated via the `portable` target. | [package.json:55]() |

**Sources:** [package.json:17-21](), [.github/workflows/build.yml:41-47]()

---

## Release Gating

To prevent broken builds from reaching users, the pipeline uses **Draft Release Gating**. 

1.  **Condition**: The `action-gh-release` step only executes if the current reference is a tag starting with `v` [.github/workflows/build.yml:49]().
2.  **Draft Status**: The `draft: true` flag is set [.github/workflows/build.yml:52](). This means that even after the CI finishes, a human must manually review the release in the GitHub UI and "Publish" it to trigger the `electron-updater` notification in user installations.

**Code Entity Mapping**
```mermaid
classDiagram
    class GitHubActions {
        +workflow_dispatch
        +push_tags_v
    }
    class BuildJob {
        +npm_install()
        +electron_builder_publish_never()
    }
    class WindowsSmokeTest {
        +Start-Process()
        +Test-Path(library.json)
    }
    class MacNotarization {
        +CSC_LINK
        +APPLE_ID
    }
    class GitHubRelease {
        +draft_true
        +files_dist
    }

    GitHubActions --> BuildJob : triggers
    BuildJob --> WindowsSmokeTest : executes (Win only)
    BuildJob --> MacNotarization : executes (Mac only)
    BuildJob --> GitHubRelease : uploads artifacts
```
**Sources:** [.github/workflows/build.yml:1-117]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CONTRIBUTING.md
- TUTORIAL.md
- app.js
- main.js
- package.json
- preload.js
- styles.css

</details>



This glossary defines the technical terms, domain concepts, and implementation jargon specific to the NEO codebase. It serves as a reference for onboarding engineers to understand how high-level authoring features map to specific Electron IPC handlers, state variables, and filesystem structures.

## Core Concepts

### Library
The top-level container for all NEO data. Unlike traditional applications that use a hidden database, NEO uses a **local-first, plain-file** approach. The library is a directory (defaulting to `~/Documents/NEO Library`) containing a `library.json` file for global configuration and subdirectories for each book.
*   **Implementation**: Managed in `main.js` via `ensureLibrary` [main.js:22-34]() and exposed to the renderer via `window.neo.readLibrary` [preload.js:4]().
*   **Catalog**: A human-readable text file `_catalog.txt` is automatically generated to map cryptic book folder IDs to their actual titles [main.js:43-66]().

### Book
A discrete project within the library. Each book is stored in its own folder named with a slug and a unique ID (e.g., `book-my-novel-k1j2b3`).
*   **Structure**: A book consists of `book.json` (metadata), a `chapters/` directory (HTML files), `notes.html`, `outline.html`, `darlings.json`, and `stickies.json` [main.js:98-127]().
*   **State**: Tracked in the renderer's `book` variable [app.js:7]().

### Shelf
A visual and organizational container for books. Shelves exist only in the `library.json` metadata and do not reflect the physical filesystem structure.
*   **Data Flow**: `library.shelves` contains an array of objects with `bookIds` [main.js:30]().
*   **UI**: Rendered in `#bookshelf-view` using `.shelf` and `.shelf-books` containers [styles.css:39-84]().

### Pen Name
An alias for the author. NEO allows multiple pen names, each with its own set of shelves, to help authors manage different genres or brands while keeping all files in one library.
*   **Implementation**: Stored in `library.penNames` [app.js:140]().

---

## Technical Domain Terms

### Darlings
Based on the writing advice "Kill your darlings," this feature ensures that deleted text is never truly lost. When a user "kills" a darling, the text is moved from the manuscript to a storage array.
*   **Implementation**: Stored in `darlings.json` [main.js:124]().
*   **Data Structure**: Objects containing `html`, `text`, `chapterId`, and `date` [app.js:10]().
*   **Restoration**: Darlings can be resurrected to their original location using anchor markers.

### Stickies (Placeholders)
Non-interruptive markers used by authors to flag spots for later revision (traditionally "XXX"). 
*   **Shortcut**: `⌘⇧X` or `Ctrl+Shift+X` [app.js:23]().
*   **Implementation**: Represented as `.ph-mark` elements in the HTML [app.js:98]() and tracked in `stickies.json` [main.js:125]().
*   **UI**: Indicated by red dots in the navigation pane.

### Ghost Paragraphs
Temporary prompts derived from the Outline. If a chapter has notes in the outline but no text in the manuscript, NEO displays the outline text as a "ghost" that disappears once the author begins typing.
*   **Implementation**: CSS class `.ghost` [app.js:98]().

### Smart Keys
Custom input handling that intercepts standard keystrokes to provide typewriter-like behavior and automated formatting.
*   **Enter Logic**: Single Enter for paragraphs, double for scene breaks (`***`), and triple for new chapters [TUTORIAL.md:28]().
*   **Substitutions**: Automatic conversion of `--` to em dashes and `...` to ellipses [TUTORIAL.md:30]().

---

## Data Flow & Architecture

### Natural Language to Code Entity Mapping

The following diagram illustrates how user-facing concepts map to the underlying code entities and IPC handlers.

**Conceptual Mapping: UI to IPC**
```mermaid
graph TD
    subgraph "Renderer (app.js)"
        UI_Book["'New Book' Click"] -- "createBook(meta)" --> Bridge
        UI_Save["Autosave Timer"] -- "writeChapter(id, html)" --> Bridge
        UI_Darling["'Kill Darling'"] -- "writeJSON('darlings', data)" --> Bridge
    end

    subgraph "Preload (preload.js)"
        Bridge["window.neo API"] -- "ipcRenderer.invoke" --> Main
    end

    subgraph "Main (main.js)"
        Main -- "fs.mkdirSync" --> FS["Filesystem (NEO Library)"]
        Main -- "writeJSON / atomic-ish" --> JSON["book.json / library.json"]
        Main -- "fs.writeFileSync" --> HTML["chapters/*.html"]
    end
```
*Sources: [app.js:121-128](), [preload.js:3-37](), [main.js:86-184]()*

### Filesystem Lifecycle

NEO prioritizes data integrity through "atomic-ish" writes, ensuring that a crash during a save operation does not result in a corrupted file.

**Atomic Write Process**
```mermaid
sequenceDiagram
    participant R as Renderer (app.js)
    participant M as Main (main.js)
    participant D as Disk (fs)

    R->>M: ipcRenderer.invoke('chapter:write', html)
    Note over M: writeJSON(file, data)
    M->>D: fs.writeFileSync(file + '.tmp', data)
    M->>D: fs.renameSync(file + '.tmp', file)
    Note right of D: Rename is atomic on most OSs
    M-->>R: return true
```
*Sources: [main.js:76-80](), [main.js:149-154]()*

---

## Glossary Table

| Term | Code Symbol / File | Description |
| :--- | :--- | :--- |
| **Atomic Write** | `writeJSON` [main.js:76]() | Logic that writes to a `.tmp` file before renaming to prevent data loss. |
| **Chapter Order** | `book.chapterOrder` [main.js:118]() | An array of IDs defining the sequence of chapters, independent of filesystem sort. |
| **Context Bridge** | `contextBridge` [preload.js:3]() | The security layer separating the Renderer process from Node.js capabilities. |
| **Drop Cap** | `--dropcap-font` [styles.css:14]() | Stylized first letter of a chapter, defined by `::first-letter` [styles.css:176](). |
| **First Run** | `library.firstRunDone` [app.js:124]() | Boolean flag triggering the onboarding modal [app.js:130](). |
| **IPC Handler** | `ipcMain.handle` [main.js:86]() | The server-side implementation of a `window.neo` bridge call. |
| **Night Mode** | `.pageTheme = 'night'` [main.js:29]() | The default dark UI theme defined in CSS variables [styles.css:5-15](). |
| **Progress Room** | `showProgressRoom` [TUTORIAL.md:52]() | The UI for tracking word goals, sprints, and 30-day history. |
| **Word Mode** | `wordMode` [app.js:13]() | Toggle between 'book' and 'chapter' for the bottom-bar word counter. |

*Sources: [main.js:1-189](), [app.js:1-174](), [styles.css:1-185](), [TUTORIAL.md:1-75]()*