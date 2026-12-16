<!-- source: DeepWiki mcp.deepwiki.com · repo hughhowey/neo · page 2 Architecture Overview · fetched 2026-11-12 -->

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

