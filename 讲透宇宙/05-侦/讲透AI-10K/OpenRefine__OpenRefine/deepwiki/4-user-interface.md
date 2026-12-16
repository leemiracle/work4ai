<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRefine/OpenRefine · page 4 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java](main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java)
- [main/webapp/modules/core/MOD-INF/controller.js](main/webapp/modules/core/MOD-INF/controller.js)
- [main/webapp/modules/core/about.html](main/webapp/modules/core/about.html)
- [main/webapp/modules/core/about.js](main/webapp/modules/core/about.js)
- [main/webapp/modules/core/error.vt](main/webapp/modules/core/error.vt)
- [main/webapp/modules/core/index.vt](main/webapp/modules/core/index.vt)
- [main/webapp/modules/core/preferences.vt](main/webapp/modules/core/preferences.vt)
- [main/webapp/modules/core/project.vt](main/webapp/modules/core/project.vt)
- [main/webapp/modules/core/scripts/index.js](main/webapp/modules/core/scripts/index.js)
- [main/webapp/modules/core/scripts/index/edit-metadata-dialog.js](main/webapp/modules/core/scripts/index/edit-metadata-dialog.js)
- [main/webapp/modules/core/scripts/index/open-project-ui.js](main/webapp/modules/core/scripts/index/open-project-ui.js)
- [main/webapp/modules/core/scripts/preferences.js](main/webapp/modules/core/scripts/preferences.js)
- [main/webapp/modules/core/scripts/project.js](main/webapp/modules/core/scripts/project.js)
- [main/webapp/modules/core/scripts/project/browsing-engine.js](main/webapp/modules/core/scripts/project/browsing-engine.js)
- [main/webapp/modules/core/scripts/project/edit-metadata-dialog.html](main/webapp/modules/core/scripts/project/edit-metadata-dialog.html)
- [main/webapp/modules/core/scripts/project/process-panel.js](main/webapp/modules/core/scripts/project/process-panel.js)
- [main/webapp/modules/core/scripts/project/progress-panel.html](main/webapp/modules/core/scripts/project/progress-panel.html)
- [main/webapp/modules/core/styles/project.css](main/webapp/modules/core/styles/project.css)

</details>



This document provides a high-level overview of OpenRefine's web-based user interface architecture and introduces its child pages. OpenRefine's interface is divided into two primary modes: a project management home interface (`index.vt`) and a data-wrangling project workspace interface (`project.vt`). 

For details on specific UI subsystems, refer to the child pages listed below:
- **4.1** [Client-Side Architecture](#4.1) — JavaScript frontend architecture, Velocity templates, dependencies, and core utilities.
- **4.2** [Project Management Interface](#4.2) — Project creation, import sources, workspace project listing, tags, and metadata.
- **4.3** [Data Grid Interface](#4.3) — Data table view, cell UI/renderers, column headers, sorting, and pagination.
- **4.4** [Column Operations and History](#4.4) — Column menus, transformation dialogs, process panels, and undo/redo history.
- **4.5** [Internationalization](#4.5) — Translation JSON files, property bundles, language settings, and `i18n.js`.

---

## UI Architecture Overview

OpenRefine utilizes a hybrid client-server architecture where the Java backend (`RefineServlet` and Butterfly modules) serves HTML templates compiled via Velocity, and the client-side JavaScript (`project.js`, `index.js`) executes asynchronous commands (`command/core/*`) against the server.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Server["RefineServlet Backend"]
        Templates["Velocity Templates"]
        ClientJS["JavaScript Frontend"]
        ChildUIs["Child UI Modules"]
    end

    subgraph "Code Entity Space"
        RS["com.google.refine.RefineServlet<br/>(main/webapp/modules/core/MOD-INF/controller.js)"]
        VT1["index.vt<br/>(main/webapp/modules/core/index.vt)"]
        VT2["project.vt<br/>(main/webapp/modules/core/project.vt)"]
        JS1["index.js<br/>(main/webapp/modules/core/scripts/index.js)"]
        JS2["project.js<br/>(main/webapp/modules/core/scripts/project.js)"]
        OPUI["Refine.OpenProjectUI<br/>(main/webapp/modules/core/scripts/index/open-project-ui.js)"]
    end

    Server --> RS
    Templates --> VT1
    Templates --> VT2
    ClientJS --> JS1
    ClientJS --> JS2
    ChildUIs --> OPUI
```

**Sources:** [main/webapp/modules/core/MOD-INF/controller.js:39-51](), [main/webapp/modules/core/index.vt:34-80](), [main/webapp/modules/core/project.vt:34-93]()

---

## 4.1 Client-Side Architecture

The client-side architecture revolves around modular JavaScript files loaded via dependency configurations (`dependencies.json`) and injected into Velocity templates (`index.vt` and `project.vt`). The global `Refine` namespace manages shared utilities, CSRF protection wrappers (`Refine.wrapCSRF` and `Refine.postCSRF`), and lifecycle resizing functions (`resizeAll()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Namespace["Refine Namespace"]
        DomUtils["DOM Bindings"]
        DialogSys["Dialog System"]
    end

    subgraph "Code Entity Space"
        RN["Refine<br/>(main/webapp/modules/core/scripts/project.js:38)"]
        DU["DOM.bind()<br/>(main/webapp/modules/core/scripts/project.js:150)"]
        DS["DialogSystem<br/>(main/webapp/modules/core/scripts/project/edit-metadata-dialog.js:104)"]
    end

    Namespace --> RN
    DomUtils --> DU
    DialogSys --> DS
```

For full details on dependency loading, the `Refine` namespace, dialog mechanisms, and DOM helpers, see [Client-Side Architecture](#4.1).

**Sources:** [main/webapp/modules/core/scripts/project.js:34-65](), [main/webapp/modules/core/scripts/project.js:150-151](), [main/webapp/modules/core/scripts/project/edit-metadata-dialog.js:100-106]()

---

## 4.2 Project Management Interface

The project management interface (`index.vt`) handles workspace navigation, opening existing projects, tagging, searching, and project creation. Managed by `Refine.OpenProjectUI`, it communicates with backend commands such as `get-all-project-metadata`, `set-project-tags`, and `delete-project`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ProjectManager["Open Project UI"]
        MetadataDialog["Metadata Editor"]
    end

    subgraph "Code EntitySpace"
        OPU["Refine.OpenProjectUI<br/>(main/webapp/modules/core/scripts/index/open-project-ui.js:34)"]
        EMD["EditMetadataDialog<br/>(main/webapp/modules/core/scripts/index/edit-metadata-dialog.js:3)"]
    end

    ProjectManager --> OPU
    MetadataDialog --> EMD
```

For details on project creation flows, import parsers, tag management, and metadata dialogs, see [Project Management Interface](#4.2).

**Sources:** [main/webapp/modules/core/scripts/index/open-project-ui.js:34-65](), [main/webapp/modules/core/scripts/index/edit-metadata-dialog.js:3-96]()

---

## 4.3 Data Grid Interface

The data grid interface renders tabular data within the workspace via `DataTableView`. It coordinates cell renderers, column headers, sorting, pagination, and dynamic grid resizing alongside the `BrowsingEngine` facet panel.

For complete coverage of the data table view, cell interactions, and rendering mechanics, see [Data Grid Interface](#4.3).

**Sources:** [main/webapp/modules/core/scripts/project.js:123-175](), [main/webapp/modules/core/project.vt:79-88]()

---

## 4.4 Column Operations and History

Column menus, transformation dialogs, and asynchronous background actions are coordinated through the `ProcessPanel` and history panels. The `ProcessPanel` polls for active background processes using `get-processes` and renders progress bars and undo notifications.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ProcessTracker["Process Tracking Panel"]
        HistoryManager["Undo/Redo History"]
    end

    subgraph "Code Entity Space"
        PP["ProcessPanel<br/>(main/webapp/modules/core/scripts/project/process-panel.js:34)"]
        HP["HistoryPanel<br/>(main/webapp/modules/core/scripts/project.js:174)"]
    end

    ProcessTracker --> PP
    HistoryManager --> HP
```

For details on the column menu system, transformation dialogs, and the undo/redo model, see [Column Operations and History](#4.4).

**Sources:** [main/webapp/modules/core/scripts/project/process-panel.js:34-63](), [main/webapp/modules/core/scripts/project.js:174]()

---

## 4.5 Internationalization

Internationalization across the OpenRefine interface is driven by `I18NUtil` combined with `jquery.i18n`. Translation strings are loaded from localization JSON files and property bundles via commands like `LoadLanguageCommand`.

For details on translation files, language configuration, and `i18n.js`, see [Internationalization](#4.5).

**Sources:** [main/webapp/modules/core/scripts/project.js:40](), [main/webapp/modules/core/scripts/index.js:40]()

---

