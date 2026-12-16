<!-- source: DeepWiki mcp.deepwiki.com · repo Zettlr/Zettlr · page 5 Main Window UI · fetched 2026-11-12 -->

# Main Window UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/config/get-config-template.ts
- source/common/modules/markdown-editor/context-menu/citation-menu.ts
- source/common/modules/markdown-editor/context-menu/default-menu.ts
- source/common/modules/markdown-editor/context-menu/equation-menu.ts
- source/common/modules/markdown-editor/context-menu/link-image-menu.ts
- source/common/modules/markdown-editor/editor-extension-sets.ts
- source/common/modules/markdown-editor/index.ts
- source/common/modules/markdown-editor/renderers/render-pandoc-div-span.ts
- source/common/modules/markdown-editor/table-editor/context-menu.ts
- source/common/modules/markdown-editor/util/configuration.ts
- source/win-main/App.vue
- source/win-main/DocumentTabs.vue
- source/win-main/GlobalSearch.vue
- source/win-main/MainEditor.vue
- source/win-main/file-manager/util/dir-item-context.ts
- source/win-main/file-manager/util/file-item-context.ts
- source/win-main/index.ts
- source/win-main/tabs-context.ts

</details>



The Zettlr Main Window is the primary interface for user interaction, orchestrated by a Vue-based renderer process. It manages a complex layout comprising the file manager, a multi-pane editor system, a functional sidebar, and various utility popovers.

## Orchestration and Layout

The entry point for the main window is `source/win-main/index.ts` [source/win-main/index.ts:1-70](), which initializes Pinia state management and mounts the `App.vue` root component [source/win-main/index.ts:30-41](). 

`App.vue` defines the high-level visual structure using the `WindowChrome` component and a nested `SplitView` architecture [source/win-main/App.vue:1-76]().

### UI Component Hierarchy

The following diagram maps the logical UI areas to their corresponding Vue components and Pinia stores:

Title: Main Window Component Architecture
```mermaid
graph TD
    subgraph "Renderer: Main Window"
        App["App.vue (Orchestrator)"]
        Chrome["WindowChrome.vue"]
        SV1["SplitView (Horizontal)"]
        SV2["SplitView (Horizontal)"]
        
        FM["FileManager.vue"]
        GS["GlobalSearch.vue"]
        EP["EditorPane.vue"]
        EB["EditorBranch.vue"]
        MS["MainSidebar.vue"]
        
        App --> Chrome
        Chrome --> SV1
        SV1 --> FM
        SV1 --> GS
        SV1 --> SV2
        SV2 --> EP
        SV2 --> EB
        SV2 --> MS
    end

    subgraph "State Management (Pinia)"
        WS["useWorkspaceStore"]
        DTS["useDocumentTreeStore"]
        WSS["useWindowStateStore"]
        CS["useConfigStore"]
    end

    App -.-> WS
    App -.-> DTS
    EP -.-> DTS
    FM -.-> DTS
```
Sources: [source/win-main/App.vue:1-76](), [source/win-main/index.ts:30-41](), [source/win-main/EditorPane.vue:1-100]() (inferred), [source/win-main/file-manager/FileManager.vue:1-100]() (inferred).

## Core UI Areas

### File Manager & Global Search
The left-most pane toggleably hosts either the `FileManager` or `GlobalSearch`. 
- **FileManager**: Handles workspace navigation and file tree interactions. For details, see [File Manager](#5.1).
- **GlobalSearch**: Provides full-text search across all loaded workspaces [source/win-main/GlobalSearch.vue:1-142](). It uses `useWindowStateStore` to persist search results [source/win-main/GlobalSearch.vue:47]().

### Editor System
The center of the application is the Editor System, which supports splitting the view into multiple panes (leaves) and branches.
- **EditorPane**: Represents a single editor instance [source/win-main/App.vue:49-56]().
- **DocumentTabs**: Manages the open files within a specific editor pane, supporting drag-and-drop tab reordering and pinning [source/win-main/DocumentTabs.vue:1-74]().
- **MainEditor**: A wrapper around the `MarkdownEditor` class, which initializes the CodeMirror 6 instance [source/win-main/MainEditor.vue:1-36]().

### Sidebar & Popovers
The right-most pane contains the `MainSidebar`, which hosts tabs for the Table of Contents, References, and Related Files [source/win-main/App.vue:68-72](). 

Utility functions are handled via **Popovers**, which are rendered in `App.vue` and typically teleported to the body. These include:
- `PopoverExport`: Document export configuration.
- `PopoverStats`: File and workspace statistics.
- `PopoverTags`: Tag management and filtering.
- `PopoverPomodoro`: Time management.
- `PopoverLRT`: Monitoring Long Running Tasks (LRT) [source/win-main/App.vue:119-123]().

For details, see [Sidebar & Popovers](#5.4).

## State and Communication

The UI relies heavily on **Pinia** for local state and **Electron IPC** for communication with the Main Process.

### System Integration Map

Title: UI to Logic Integration
```mermaid
graph LR
    subgraph "Renderer Space"
        ME["MainEditor.vue"]
        CM6["MarkdownEditor (CM6)"]
        DT["DocumentTabs.vue"]
    end

    subgraph "IPC Bridge"
        DP_IPC["'documents-provider'"]
        FSAL_IPC["'fsal'"]
    end

    subgraph "Main Process Space"
        DM["DocumentManager"]
        FSAL["FSAL Service"]
    end

    ME --> CM6
    CM6 -- "fetchDoc" --> DP_IPC
    DT -- "close-file" --> DP_IPC
    DP_IPC --> DM
    FSAL_IPC --> FSAL
```
Sources: [source/win-main/MainEditor.vue:113-116](), [source/win-main/DocumentTabs.vue:174-182](), [source/common/modules/markdown-editor/index.ts:134-154]().

### State Management
- `useDocumentTreeStore`: Manages the hierarchy of open panes and tabs [source/win-main/DocumentTabs.vue:127-133]().
- `useConfigStore`: Provides reactive access to application settings defined in `ConfigOptions` [source/app/service-providers/config/get-config-template.ts:56-232]().
- `useWindowStateStore`: Tracks UI-specific states like active popovers and search results [source/win-main/GlobalSearch.vue:166]().

For details, see [Pinia State Management](#5.5).

## Child Pages

- **[File Manager](#5.1)**: Deep dive into the `FileManager` component, navigation modes, and file tree logic.
- **[Export & Import System](#5.2)**: Pandoc integration, export profiles, and the `PopoverExport` component.
- **[Internationalization System](#5.3)**: How `trans()` and the i18n renderer manage multi-language support.
- **[Sidebar & Popovers](#5.4)**: Detailed breakdown of sidebar tabs and all main window popover components.
- **[Pinia State Management](#5.5)**: Documentation of all stores used in the renderer process.

Sources: [source/win-main/App.vue:1-189](), [source/win-main/MainEditor.vue:1-104](), [source/win-main/index.ts:1-70](), [source/app/service-providers/config/get-config-template.ts:56-232]().

---

