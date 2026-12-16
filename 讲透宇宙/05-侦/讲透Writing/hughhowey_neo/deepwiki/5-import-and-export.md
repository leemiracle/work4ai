<!-- source: DeepWiki mcp.deepwiki.com · repo hughhowey/neo · page 5 Import and Export · fetched 2026-11-12 -->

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

