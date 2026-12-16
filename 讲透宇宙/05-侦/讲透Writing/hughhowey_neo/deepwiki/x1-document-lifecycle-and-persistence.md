<!-- source: DeepWiki mcp.deepwiki.com · repo hughhowey/neo · extra page Document Lifecycle and Persistence · fetched 2026-11-12 -->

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

