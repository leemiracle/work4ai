<!-- source: DeepWiki mcp.deepwiki.com · repo hughhowey/neo · page 4 Core Writing Features · fetched 2026-11-12 -->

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

