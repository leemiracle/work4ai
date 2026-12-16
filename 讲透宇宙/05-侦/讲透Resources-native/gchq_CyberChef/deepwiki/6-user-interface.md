<!-- source: DeepWiki mcp.deepwiki.com · repo gchq/CyberChef · page 6 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/web/App.mjs](src/web/App.mjs)
- [src/web/HTMLCategory.mjs](src/web/HTMLCategory.mjs)
- [src/web/HTMLOperation.mjs](src/web/HTMLOperation.mjs)
- [src/web/Manager.mjs](src/web/Manager.mjs)
- [src/web/html/index.html](src/web/html/index.html)
- [src/web/stylesheets/components/_button.css](src/web/stylesheets/components/_button.css)
- [src/web/stylesheets/components/_list.css](src/web/stylesheets/components/_list.css)
- [src/web/stylesheets/components/_pane.css](src/web/stylesheets/components/_pane.css)
- [src/web/stylesheets/layout/_io.css](src/web/stylesheets/layout/_io.css)
- [src/web/stylesheets/utils/_general.css](src/web/stylesheets/utils/_general.css)
- [src/web/utils/statusBar.mjs](src/web/utils/statusBar.mjs)
- [src/web/waiters/BindingsWaiter.mjs](src/web/waiters/BindingsWaiter.mjs)
- [src/web/waiters/ControlsWaiter.mjs](src/web/waiters/ControlsWaiter.mjs)
- [src/web/waiters/HighlighterWaiter.mjs](src/web/waiters/HighlighterWaiter.mjs)
- [src/web/waiters/InputWaiter.mjs](src/web/waiters/InputWaiter.mjs)
- [src/web/waiters/OperationsWaiter.mjs](src/web/waiters/OperationsWaiter.mjs)
- [src/web/waiters/OptionsWaiter.mjs](src/web/waiters/OptionsWaiter.mjs)
- [src/web/waiters/OutputWaiter.mjs](src/web/waiters/OutputWaiter.mjs)
- [src/web/waiters/RecipeWaiter.mjs](src/web/waiters/RecipeWaiter.mjs)
- [src/web/waiters/SeasonalWaiter.mjs](src/web/waiters/SeasonalWaiter.mjs)
- [src/web/waiters/TabWaiter.mjs](src/web/waiters/TabWaiter.mjs)
- [src/web/waiters/WorkerWaiter.mjs](src/web/waiters/WorkerWaiter.mjs)
- [src/web/workers/InputWorker.mjs](src/web/workers/InputWorker.mjs)

</details>



CyberChef's web interface is a single-page application (SPA) designed for high-performance data transformation. The UI is built using standard HTML5, CSS3, and modern JavaScript, leveraging a custom "Waiter" pattern for event management and a modular CSS architecture for theming.

For detailed information about the CSS architecture and theming implementation, see [Styling System](#6.1). For the underlying web application architecture and event handling, see [Web Application Architecture](#2.2).

## UI Layout Architecture

The interface is divided into functional panes managed by the `App` class and organized via `split.js` for resizable layouts [src/web/App.mjs:69](). The DOM structure is defined in `index.html` [src/web/html/index.html:149-160]().

### Visual Component Map
The following diagram maps the logical UI regions to their primary managing classes and DOM identifiers.

```mermaid
graph TB
    subgraph UI_Manager["App & Manager Control"]
        App["App.mjs"]
        Manager["Manager.mjs"]
    end

    subgraph Panes["UI Layout Panes"]
        OpsPane["Operations Pane<br/>#operations<br/>(OperationsWaiter.mjs)"]
        RecipePane["Recipe Pane<br/>#recipe<br/>(RecipeWaiter.mjs)"]
        InputPane["Input Pane<br/>#input-text<br/>(InputWaiter.mjs)"]
        OutputPane["Output Pane<br/>#output-text<br/>(OutputWaiter.mjs)"]
    end

    UI_Manager --> OpsPane
    UI_Manager --> RecipePane
    UI_Manager --> InputPane
    UI_Manager --> OutputPane

    subgraph Interactions["User Interactions"]
        Drag["Sortable.js (Drag & Drop)"]
        Editor["CodeMirror 6 (Editors)"]
    end

    RecipePane -.-> Drag
    InputPane -.-> Editor
    OutputPane -.-> Editor
```
**Sources:** [src/web/App.mjs:31-38](), [src/web/Manager.mjs:63-76](), [src/web/waiters/InputWaiter.mjs:181-185](), [src/web/waiters/RecipeWaiter.mjs:35-40]()

## Core UI Components

### Input & Output Editors
CyberChef utilizes **CodeMirror 6** for both input and output fields to handle large datasets efficiently. These are managed by `InputWaiter` and `OutputWaiter` respectively.

*   **InputWaiter**: Handles file loading, character encoding detection, and EOL (End of Line) normalization [src/web/waiters/InputWaiter.mjs:63-68](). It supports multi-threaded file loading via `LoaderWorker` [src/web/waiters/InputWaiter.mjs:70-84]().
*   **OutputWaiter**: Manages the read-only output display, including specialized "HTML Output" modes for operations that render rich content [src/web/waiters/OutputWaiter.mjs:93-120]().
*   **Status Bar**: Both editors include a custom status bar extension that displays character counts, line counts, and encoding options [src/web/utils/statusBar.mjs:14-35]().

### Recipe Management
The Recipe pane allows users to chain operations.
*   **Drag and Drop**: Managed by `RecipeWaiter` using the `Sortable` library, allowing operations to be moved from the list into the recipe or reordered [src/web/waiters/RecipeWaiter.mjs:35-60]().
*   **Operation Rendering**: `HTMLOperation` handles the conversion of operation metadata into interactive HTML elements, including "ingredients" (arguments) [src/web/HTMLOperation.mjs:15-40]().

| Component | Class | Responsibility |
| :--- | :--- | :--- |
| **Operations List** | `OperationsWaiter` | Fuzzy search, category filtering, and populating the left pane [src/web/waiters/OperationsWaiter.mjs](). |
| **Ingredients** | `HTMLIngredient` | Rendering specific input types (strings, numbers, toggles) within an operation [src/web/HTMLOperation.mjs:36-39](). |
| **Controls** | `ControlsWaiter` | Managing the "Bake", "Step", and "Auto-Bake" buttons [src/web/waiters/ControlsWaiter.mjs:76-99](). |

**Sources:** [src/web/waiters/InputWaiter.mjs:51-84](), [src/web/waiters/OutputWaiter.mjs:48-76](), [src/web/waiters/RecipeWaiter.mjs:17-30](), [src/web/HTMLOperation.mjs:82-99]()

## User Experience Utilities

### Theming and Loading
CyberChef implements a theme-switching system that applies CSS classes to the document root.
*   **Preloader**: A randomized loading message system entertains users while the large `ChefWorker` scripts initialize [src/web/html/index.html:45-94]().
*   **Theme Application**: Themes are loaded from `localStorage` immediately in the `<head>` to prevent Flash of Unstyled Content (FOUC) [src/web/html/index.html:38-42]().

### State Synchronization
The UI state (recipe, input, and options) can be synchronized with the URL fragment, allowing for shareable links. This is handled by `ControlsWaiter.generateStateUrl` [src/web/waiters/ControlsWaiter.mjs:138-183]().

```mermaid
sequenceDiagram
    participant U as User
    participant CW as ControlsWaiter
    participant A as App
    participant URL as Browser URL

    U->>CW: Clicks "Save"
    CW->>A: getRecipeConfig()
    A-->>CW: Config Object
    CW->>CW: generateStateUrl(includeRecipe, includeInput)
    CW->>URL: Update window.location.hash
```
**Sources:** [src/web/waiters/ControlsWaiter.mjs:115-125](), [src/web/App.mjs:144-162]()

## Styling System

CyberChef uses a modular CSS approach where layout, components, and themes are separated.

| Directory | Purpose |
| :--- | :--- |
| `stylesheets/layout/` | Defines the skeleton (banner, panes, I/O areas) [src/web/stylesheets/layout/_io.css](). |
| `stylesheets/components/` | Styles for buttons, lists, and individual operation cards [src/web/stylesheets/components/_pane.css](). |
| `stylesheets/themes/` | Defines CSS variables for colors and fonts (Classic, Dark, etc.). |

For details on how to add new themes or modify component styles, see [Styling System](#6.1).

**Sources:** [src/web/stylesheets/layout/_io.css:1-18](), [src/web/stylesheets/components/_pane.css:1-10]()

---

