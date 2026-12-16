<!-- source: DeepWiki mcp.deepwiki.com · repo ToolJet/ToolJet · page 4 State Management · fetched 2026-11-19 -->

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/images/icons/widgets/index.jsx](frontend/assets/images/icons/widgets/index.jsx)
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx](frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js)
- [frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx](frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx)
- [frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js](frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/index.js](frontend/src/AppBuilder/WidgetManager/widgets/index.js)
- [frontend/src/AppBuilder/_helpers/editorHelpers.js](frontend/src/AppBuilder/_helpers/editorHelpers.js)
- [frontend/src/AppBuilder/_stores/ast.js](frontend/src/AppBuilder/_stores/ast.js)
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js](frontend/src/AppBuilder/_stores/slices/componentsSlice.js)
- [frontend/src/_helpers/editorHelpers.js](frontend/src/_helpers/editorHelpers.js)
- [frontend/src/_services/appVersion.service.js](frontend/src/_services/appVersion.service.js)
- [frontend/src/_stores/appDataStore.js](frontend/src/_stores/appDataStore.js)
- [frontend/src/_stores/currentStateStore.js](frontend/src/_stores/currentStateStore.js)
- [frontend/src/_stores/dataQueriesStore.js](frontend/src/_stores/dataQueriesStore.js)
- [frontend/src/_stores/editorStore.js](frontend/src/_stores/editorStore.js)
- [frontend/src/_stores/handleReferenceTransactions.js](frontend/src/_stores/handleReferenceTransactions.js)
- [frontend/src/_stores/resolverStore.js](frontend/src/_stores/resolverStore.js)
- [frontend/src/_stores/utils.js](frontend/src/_stores/utils.js)
- [server/src/helpers/import_export.helpers.ts](server/src/helpers/import_export.helpers.ts)
- [server/src/modules/apps/services/widget-config/index.js](server/src/modules/apps/services/widget-config/index.js)
- [server/src/modules/versions/controller.ts](server/src/modules/versions/controller.ts)
- [server/src/modules/versions/controller.v2.ts](server/src/modules/versions/controller.v2.ts)
- [server/src/modules/versions/interfaces/IController.ts](server/src/modules/versions/interfaces/IController.ts)
- [server/src/modules/versions/interfaces/IControllerV2.ts](server/src/modules/versions/interfaces/IControllerV2.ts)
- [server/src/modules/versions/interfaces/IService.ts](server/src/modules/versions/interfaces/IService.ts)

</details>



This document describes the high-level state management architecture of the ToolJet application. It details how the system coordinates application metadata, runtime values, and dynamic reference resolution to power a reactive low-code environment.

## Overview

ToolJet manages state using several specialized [Zustand](https://github.com/pmndrs/zustand) stores. These stores separate the concerns of application structure (definitions), runtime data (values and query results), and the UI state of the editor itself.

The core of ToolJet's reactivity is the **Reference Resolution System**, which bridges these stores by evaluating dynamic expressions (e.g., `{{components.text1.text}}`) against the current application state.

```mermaid
flowchart TD
    subgraph "Global State Architecture"
        direction TB
        AppDataStore["appDataStore\n(Metadata & Versions)"]
        EditorStore["editorStore\n(UI State & Layout)"]
        CurrentStateStore["currentStateStore\n(Runtime Values)"]
        DataQueriesStore["dataQueriesStore\n(Query Registry)"]
        ResolveStore["resolveStore\n(Reference Mapping)"]
        
        AppDataStore -.-> |"Persists"| EditorStore
        EditorStore -.-> |"Provides Definitions"| CurrentStateStore
        DataQueriesStore -.-> |"Populates Data"| CurrentStateStore
        CurrentStateStore <--> |"Resolves Refs"| ResolveStore
    end

    subgraph "Natural Language to Code Mapping"
        ["Runtime State"] <--> useCurrentStateStore["useCurrentStateStore"]
        ["App Definition"] <--> useEditorStore["useEditorStore"]
        ["Store Manager"] <--> useStore["useStore"]
    end
```
Sources: [frontend/src/_stores/currentStateStore.js:38-41](), [frontend/src/_stores/editorStore.js:51-53](), [frontend/src/_stores/appDataStore.js:43-45](), [frontend/src/_stores/dataQueriesStore.js:34-36](), [frontend/src/_stores/resolverStore.js:72-73]()

## Store Architecture

The application state is partitioned into several key stores to optimize performance and maintainability.

### Primary Global Stores
*   **`appDataStore`**: Manages the application lifecycle, including versioning, user information, and organization metadata [frontend/src/_stores/appDataStore.js:12-42](). It handles persistence operations via `appVersionService` [frontend/src/_stores/appDataStore.js:52-83]().
*   **`editorStore`**: Tracks the state of the App Builder interface, such as the currently selected components, the active layout (desktop/mobile), and the hovered elements [frontend/src/_stores/editorStore.js:20-49]().
*   **`currentStateStore`**: Acts as the "Source of Truth" for all data visible to the end-user, including component values, query results, global variables, and environment constants [frontend/src/_stores/currentStateStore.js:12-36]().
*   **`dataQueriesStore`**: Manages the lifecycle of data queries, including fetching the query list for a version and handling query deletion/creation [frontend/src/_stores/dataQueriesStore.js:34-118]().
*   **`resolveStore`**: Maintains a mapping of entity references and provides hints for the code editor [frontend/src/_stores/resolverStore.js:57-70]().

### Store Utilities
ToolJet uses a custom `create` wrapper around Zustand to implement a global reset mechanism, allowing the application to clear all state (e.g., on logout or version switch) [frontend/src/_stores/utils.js:15-23]().

For details on the specific slices and batching logic, see **[Store Architecture](#4.1)**.

Sources: [frontend/src/_stores/utils.js:15-29](), [frontend/src/_stores/appDataStore.js:12-42](), [frontend/src/_stores/currentStateStore.js:12-36](), [frontend/src/_stores/resolverStore.js:57-70]()

## Reference Resolution System

ToolJet enables users to write JavaScript expressions inside double curly braces `{{ }}`. The resolution system evaluates these strings against the global state.

1.  **Dependency Tracking**: The system monitors changes in components and queries to trigger re-evaluations [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:53-69]().
2.  **Scoping**: For components like `Listview`, the system builds a "row-scoped" state so that expressions like `{{components.textinput1.value}}` resolve to the specific row's data rather than the global array [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:118-123]().
3.  **Mapping**: The `resolveStore` maintains a `lookupTable` and `referenceMapper` (a BiMap) to track dependencies between entities [frontend/src/_stores/resolverStore.js:14-55]().

```mermaid
sequenceDiagram
    participant UI as RenderWidget
    participant CSS as componentsSlice
    participant RS as resolveStore
    participant ST as currentStateStore

    UI->>CSS: getResolvedComponent(id)
    CSS->>RS: buildRowScopedResolver()
    RS->>ST: getAllExposedValues()
    ST-->>CSS: Return Scoped State
    CSS-->>UI: Return Evaluated Properties
```
Sources: [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:130-149](), [frontend/src/_stores/resolverStore.js:14-55](), [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:98-101]()

## Event Handling System

Events are the primary mechanism for state transitions in ToolJet. They allow user interactions (like a button click) or lifecycle hooks (like page load) to trigger actions that modify the application state.

The system uses an `eventsSlice` and an `executeAction` dispatcher to handle various action types. The `appDataStore` manages the persistence of these event handlers [frontend/src/_stores/appDataStore.js:84-102]().

Key Action Types include:
*   **Query Execution**: Handled via `runQuery` in the query panel [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:65]().
*   **State Updates**: Updating `exposedValues` for components [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:119]().
*   **Navigation**: Page switching and modal controls.

For details on the event dispatcher and query lifecycle, see **[Event Handling System](#4.2)**.

Sources: [frontend/src/_stores/appDataStore.js:84-132](), [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:60-69]()

## State Synchronization and Persistence

State changes in the App Builder are synchronized with the backend via the `appVersionService`.

*   **Diffing**: The system computes a diff between the current application definition and the proposed change using `computeAppDiff` to minimize payload size [frontend/src/_stores/utils.js:51-59]().
*   **Auto-Save**: The `autoSaveApp` service handles the transport of these diffs to the server, supporting operations like `create`, `update`, and `delete` [frontend/src/_services/appVersion.service.js:128-142]().
*   **Reference Transactions**: When entities are renamed or deleted, the system uses `handleReferenceTransactions` to ensure all dynamic expressions pointing to that entity are updated or invalidated [frontend/src/_stores/appDataStore.js:8-9]().

Sources: [frontend/src/_stores/utils.js:51-59](), [frontend/src/_services/appVersion.service.js:128-178](), [frontend/src/_stores/appDataStore.js:52-83]()

---

