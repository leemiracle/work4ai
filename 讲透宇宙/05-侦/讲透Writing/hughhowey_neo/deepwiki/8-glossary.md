<!-- source: DeepWiki mcp.deepwiki.com · repo hughhowey/neo · page 8 Glossary · fetched 2026-11-12 -->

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