<!-- source: DeepWiki mcp.deepwiki.com · repo hughhowey/neo · page 6 Data Storage and Backup · fetched 2026-11-12 -->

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

