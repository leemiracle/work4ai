<!-- source: DeepWiki mcp.deepwiki.com · repo hughhowey/neo · page 3 User Interface and Styling · fetched 2026-11-12 -->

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

