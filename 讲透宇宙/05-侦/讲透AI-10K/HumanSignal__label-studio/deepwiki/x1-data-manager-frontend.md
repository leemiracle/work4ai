<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · extra page Data Manager Frontend · fetched 2026-11-19 -->

# 3.2.2 Data Manager Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [label_studio/data_manager/tests/test_serializers.py](label_studio/data_manager/tests/test_serializers.py)
- [label_studio/tests/data_manager/test_dm_task_serializer_annotators.py](label_studio/tests/data_manager/test_dm_task_serializer_annotators.py)
- [web/apps/labelstudio/src/pages/DataManager/DataManager.jsx](web/apps/labelstudio/src/pages/DataManager/DataManager.jsx)
- [web/apps/labelstudio/src/utils/service-worker.js](web/apps/labelstudio/src/utils/service-worker.js)
- [web/libs/core/src/lib/utils/streamDebugLog.test.ts](web/libs/core/src/lib/utils/streamDebugLog.test.ts)
- [web/libs/core/src/lib/utils/streamDebugLog.ts](web/libs/core/src/lib/utils/streamDebugLog.ts)
- [web/libs/datamanager/__mocks__/fileMock.ts](web/libs/datamanager/__mocks__/fileMock.ts)
- [web/libs/datamanager/src/components/CellViews/BooleanCell.jsx](web/libs/datamanager/src/components/CellViews/BooleanCell.jsx)
- [web/libs/datamanager/src/components/CellViews/ImageCell.jsx](web/libs/datamanager/src/components/CellViews/ImageCell.jsx)
- [web/libs/datamanager/src/components/CellViews/TaskState.jsx](web/libs/datamanager/src/components/CellViews/TaskState.jsx)
- [web/libs/datamanager/src/components/CellViews/index.js](web/libs/datamanager/src/components/CellViews/index.js)
- [web/libs/datamanager/src/components/CellViews/index.test.js](web/libs/datamanager/src/components/CellViews/index.test.js)
- [web/libs/datamanager/src/components/Common/AnnotationPreview/AnnotationPreview.jsx](web/libs/datamanager/src/components/Common/AnnotationPreview/AnnotationPreview.jsx)
- [web/libs/datamanager/src/components/Common/DatePicker/DatePicker.jsx](web/libs/datamanager/src/components/Common/DatePicker/DatePicker.jsx)
- [web/libs/datamanager/src/components/Common/DatePicker/DatePicker.prefix.css](web/libs/datamanager/src/components/Common/DatePicker/DatePicker.prefix.css)
- [web/libs/datamanager/src/components/Common/Form/Form.prefix.css](web/libs/datamanager/src/components/Common/Form/Form.prefix.css)
- [web/libs/datamanager/src/components/Common/Input/Input.prefix.css](web/libs/datamanager/src/components/Common/Input/Input.prefix.css)
- [web/libs/datamanager/src/components/Common/RadioGroup/RadioGroup.jsx](web/libs/datamanager/src/components/Common/RadioGroup/RadioGroup.jsx)
- [web/libs/datamanager/src/components/Common/Table/RowContextMenu/RowContextMenu.test.tsx](web/libs/datamanager/src/components/Common/Table/RowContextMenu/RowContextMenu.test.tsx)
- [web/libs/datamanager/src/components/Common/Table/RowContextMenu/RowContextMenu.tsx](web/libs/datamanager/src/components/Common/Table/RowContextMenu/RowContextMenu.tsx)
- [web/libs/datamanager/src/components/Common/Table/Table.jsx](web/libs/datamanager/src/components/Common/Table/Table.jsx)
- [web/libs/datamanager/src/components/Common/Table/TableRow/TableRow.jsx](web/libs/datamanager/src/components/Common/Table/TableRow/TableRow.jsx)
- [web/libs/datamanager/src/components/Common/Table/TableRow/TableRow.test.jsx](web/libs/datamanager/src/components/Common/Table/TableRow/TableRow.test.jsx)
- [web/libs/datamanager/src/components/Common/Table/columnOrderStorage.js](web/libs/datamanager/src/components/Common/Table/columnOrderStorage.js)
- [web/libs/datamanager/src/components/Common/Table/columnOrderStorage.test.js](web/libs/datamanager/src/components/Common/Table/columnOrderStorage.test.js)
- [web/libs/datamanager/src/components/Common/Table/utils.js](web/libs/datamanager/src/components/Common/Table/utils.js)
- [web/libs/datamanager/src/components/Common/UserSelect.interaction.test.tsx](web/libs/datamanager/src/components/Common/UserSelect.interaction.test.tsx)
- [web/libs/datamanager/src/components/Common/UserSelect.prefix.css](web/libs/datamanager/src/components/Common/UserSelect.prefix.css)
- [web/libs/datamanager/src/components/Common/UserSelect.test.ts](web/libs/datamanager/src/components/Common/UserSelect.test.ts)
- [web/libs/datamanager/src/components/Common/UserSelect.tsx](web/libs/datamanager/src/components/Common/UserSelect.tsx)
- [web/libs/datamanager/src/components/DataGroups/ImageDataGroup.jsx](web/libs/datamanager/src/components/DataGroups/ImageDataGroup.jsx)
- [web/libs/datamanager/src/components/DataManager/DataManager.prefix.css](web/libs/datamanager/src/components/DataManager/DataManager.prefix.css)
- [web/libs/datamanager/src/components/DataManager/Toolbar/GridWidthButton.jsx](web/libs/datamanager/src/components/DataManager/Toolbar/GridWidthButton.jsx)
- [web/libs/datamanager/src/components/DataManager/Toolbar/RefreshButton.jsx](web/libs/datamanager/src/components/DataManager/Toolbar/RefreshButton.jsx)
- [web/libs/datamanager/src/components/DataManager/Toolbar/Toolbar.jsx](web/libs/datamanager/src/components/DataManager/Toolbar/Toolbar.jsx)
- [web/libs/datamanager/src/components/DataManager/Toolbar/ViewToggle.jsx](web/libs/datamanager/src/components/DataManager/Toolbar/ViewToggle.jsx)
- [web/libs/datamanager/src/components/Filters/FilterInput.jsx](web/libs/datamanager/src/components/Filters/FilterInput.jsx)
- [web/libs/datamanager/src/components/Filters/FilterLine/FilterLine.jsx](web/libs/datamanager/src/components/Filters/FilterLine/FilterLine.jsx)
- [web/libs/datamanager/src/components/Filters/FilterLine/FilterLine.prefix.css](web/libs/datamanager/src/components/Filters/FilterLine/FilterLine.prefix.css)
- [web/libs/datamanager/src/components/Filters/FilterLine/FilterOperation.jsx](web/libs/datamanager/src/components/Filters/FilterLine/FilterOperation.jsx)
- [web/libs/datamanager/src/components/Filters/Filters.jsx](web/libs/datamanager/src/components/Filters/Filters.jsx)
- [web/libs/datamanager/src/components/Filters/Filters.prefix.css](web/libs/datamanager/src/components/Filters/Filters.prefix.css)
- [web/libs/datamanager/src/components/Filters/types/Boolean.jsx](web/libs/datamanager/src/components/Filters/types/Boolean.jsx)
- [web/libs/datamanager/src/components/Filters/types/Boolean.test.js](web/libs/datamanager/src/components/Filters/types/Boolean.test.js)
- [web/libs/datamanager/src/components/Filters/types/Common.jsx](web/libs/datamanager/src/components/Filters/types/Common.jsx)
- [web/libs/datamanager/src/components/Filters/types/Date.jsx](web/libs/datamanager/src/components/Filters/types/Date.jsx)
- [web/libs/datamanager/src/components/Filters/types/List.jsx](web/libs/datamanager/src/components/Filters/types/List.jsx)
- [web/libs/datamanager/src/components/Filters/types/ListInput.jsx](web/libs/datamanager/src/components/Filters/types/ListInput.jsx)
- [web/libs/datamanager/src/components/Filters/types/Number.jsx](web/libs/datamanager/src/components/Filters/types/Number.jsx)
- [web/libs/datamanager/src/components/Filters/types/String.jsx](web/libs/datamanager/src/components/Filters/types/String.jsx)
- [web/libs/datamanager/src/components/Filters/types/TaskStateFilter.jsx](web/libs/datamanager/src/components/Filters/types/TaskStateFilter.jsx)
- [web/libs/datamanager/src/components/MainView/GridView/GridPreview.tsx](web/libs/datamanager/src/components/MainView/GridView/GridPreview.tsx)
- [web/libs/datamanager/src/components/MainView/GridView/GridView.jsx](web/libs/datamanager/src/components/MainView/GridView/GridView.jsx)
- [web/libs/datamanager/src/components/MainView/GridView/ImagePreview.tsx](web/libs/datamanager/src/components/MainView/GridView/ImagePreview.tsx)
- [web/libs/datamanager/src/components/MainView/GridView/__tests__/GridView.test.tsx](web/libs/datamanager/src/components/MainView/GridView/__tests__/GridView.test.tsx)
- [web/libs/datamanager/src/hooks/useUsers.test.ts](web/libs/datamanager/src/hooks/useUsers.test.ts)
- [web/libs/datamanager/src/hooks/useUsers.ts](web/libs/datamanager/src/hooks/useUsers.ts)
- [web/libs/datamanager/src/mixins/DataStore/DataStore.js](web/libs/datamanager/src/mixins/DataStore/DataStore.js)
- [web/libs/datamanager/src/mixins/DataStore/DataStore.test.js](web/libs/datamanager/src/mixins/DataStore/DataStore.test.js)
- [web/libs/datamanager/src/sdk/__tests__/dm-sdk.destroyLSF.test.js](web/libs/datamanager/src/sdk/__tests__/dm-sdk.destroyLSF.test.js)
- [web/libs/datamanager/src/sdk/__tests__/prepareLabelingRuntime.test.js](web/libs/datamanager/src/sdk/__tests__/prepareLabelingRuntime.test.js)
- [web/libs/datamanager/src/sdk/__tests__/resolve-preloaded.test.js](web/libs/datamanager/src/sdk/__tests__/resolve-preloaded.test.js)
- [web/libs/datamanager/src/sdk/app-create.jsx](web/libs/datamanager/src/sdk/app-create.jsx)
- [web/libs/datamanager/src/sdk/dm-sdk.js](web/libs/datamanager/src/sdk/dm-sdk.js)
- [web/libs/datamanager/src/sdk/resolve-preloaded.js](web/libs/datamanager/src/sdk/resolve-preloaded.js)
- [web/libs/datamanager/src/stores/AppStore.js](web/libs/datamanager/src/stores/AppStore.js)
- [web/libs/datamanager/src/stores/AppStore.test.js](web/libs/datamanager/src/stores/AppStore.test.js)
- [web/libs/datamanager/src/stores/Assignee.js](web/libs/datamanager/src/stores/Assignee.js)
- [web/libs/datamanager/src/stores/Assignee.test.js](web/libs/datamanager/src/stores/Assignee.test.js)
- [web/libs/datamanager/src/stores/DataStores/__tests__/tasks.test.js](web/libs/datamanager/src/stores/DataStores/__tests__/tasks.test.js)
- [web/libs/datamanager/src/stores/DataStores/tasks.js](web/libs/datamanager/src/stores/DataStores/tasks.js)
- [web/libs/datamanager/src/stores/Tabs/filter_operator_transition.test.js](web/libs/datamanager/src/stores/Tabs/filter_operator_transition.test.js)
- [web/libs/datamanager/src/stores/Tabs/filter_snapshot_utils.js](web/libs/datamanager/src/stores/Tabs/filter_snapshot_utils.js)
- [web/libs/datamanager/src/stores/Tabs/filter_transition.test.js](web/libs/datamanager/src/stores/Tabs/filter_transition.test.js)
- [web/libs/datamanager/src/stores/Tabs/filter_utils.ts](web/libs/datamanager/src/stores/Tabs/filter_utils.ts)
- [web/libs/datamanager/src/stores/Tabs/store.js](web/libs/datamanager/src/stores/Tabs/store.js)
- [web/libs/datamanager/src/stores/Tabs/store.test.js](web/libs/datamanager/src/stores/Tabs/store.test.js)
- [web/libs/datamanager/src/stores/Tabs/tab.js](web/libs/datamanager/src/stores/Tabs/tab.js)
- [web/libs/datamanager/src/stores/Tabs/tab.test.js](web/libs/datamanager/src/stores/Tabs/tab.test.js)
- [web/libs/datamanager/src/stores/Tabs/tab_column.jsx](web/libs/datamanager/src/stores/Tabs/tab_column.jsx)
- [web/libs/datamanager/src/stores/Tabs/tab_filter.js](web/libs/datamanager/src/stores/Tabs/tab_filter.js)
- [web/libs/datamanager/src/stores/Tabs/unavailable_filters.js](web/libs/datamanager/src/stores/Tabs/unavailable_filters.js)
- [web/libs/frontend-test/src/helpers/utils/media/SyncGroup.ts](web/libs/frontend-test/src/helpers/utils/media/SyncGroup.ts)
- [web/libs/ui/src/lib/context-menu/context-menu.prefix.css](web/libs/ui/src/lib/context-menu/context-menu.prefix.css)
- [web/libs/ui/src/lib/context-menu/context-menu.stories.tsx](web/libs/ui/src/lib/context-menu/context-menu.stories.tsx)
- [web/libs/ui/src/lib/context-menu/context-menu.tsx](web/libs/ui/src/lib/context-menu/context-menu.tsx)
- [web/libs/ui/src/lib/context-menu/index.ts](web/libs/ui/src/lib/context-menu/index.ts)
- [web/libs/ui/src/lib/context-menu/use-context-menu.test.tsx](web/libs/ui/src/lib/context-menu/use-context-menu.test.tsx)
- [web/libs/ui/src/lib/context-menu/use-context-menu.tsx](web/libs/ui/src/lib/context-menu/use-context-menu.tsx)
- [web/libs/ui/src/lib/dropdown/dropdown.tsx](web/libs/ui/src/lib/dropdown/dropdown.tsx)

</details>



This section provides an in-depth technical exploration of the Data Manager (DM) frontend within Label Studio's monorepo, specifically the code located at `web/libs/datamanager`. The Data Manager serves as a rich UI for organizing, filtering, viewing, and interacting with tasks and annotations outside of the labeling editor. It provides critical features such as tab handling, data filtering, column customization, table and grid views, cell renderers, and an API proxy for backend communication.

We cover the DM SDK and LSF wrapper integration, the tab/view stores, how columns and filters are modeled, table and grid view implementations, cell rendering strategies, and the API proxy mechanism facilitating efficient data fetching and updates.

---

## 1. Data Manager SDK and LSF Wrapper

### Overview

The DM SDK provides a JavaScript class `DataManager` for bootstrapping and controlling the Data Manager UI as a self-contained, embeddable component. It handles configuration, API proxying, UI instantiation, and interaction with Label Studio Frontend (LSF) components for task labeling integration.

Key parts:  
- `DataManager` class: main SDK entry point encapsulating state, configuration, and lifecycle.  
- `LSFWrapper`: a wrapper for integrating the Label Studio Frontend editor into the Data Manager context, enabling cohesive user experience between data exploration and annotation.

### Implementation Highlights

- The `DataManager` constructor accepts a comprehensive `DMConfig` containing root DOM element, API endpoints, project/dataset context, UI flags, feature flags, and instrumentation (toolbar tools) configuration. It instantiates an `APIProxy` for backend requests with transformation capabilities and initializes internal stores and UI components.

- The class maintains state such as role, mode (`explorer` or `labelstream`), polling flags, tabControls (enabling/disabling tab actions), and UI settings like toolbar layout.

- It prepares toolbar instruments by injecting MobX React observer decorators and binding actions, enabling tools like filter panes, column pickers, import/export buttons, density toggle, etc.

- Utility functions like `prepareLabelingRuntime()` orchestrate loading the editor and keymaps before a labeling session, supporting graceful fallback on load failure.

- The `api` property is an instance of `APIProxy` which abstracts REST calls with features like API mocking, custom headers, shared params, and transformation functions.

- Integration with LSF is achieved by exposing `lsf` property as an instance of `LSFWrapper`, which mediates between Data Manager’s data and the Label Studio editor.

---

## 2. Tabs and Views State Management

### Purpose

Tabs represent saved data views within the DM, each modeling a set of filters, columns, ordering, and selection states that define how tasks or annotations are displayed and filtered.

### Tab Model (`Tab`)

- Built with MobX-State-Tree (MST), the `Tab` model holds:
  - Identity fields: `id`, `title`, `key` (internal UID)
  - View `type` (`list` or `grid`) and `target` (`tasks` or `annotations`)
  - `filters`: array of `TabFilter` instances
  - Column management: `hiddenColumns`, `ordering`, `selected`, `columnsWidth`, `columnOrder`
  - Metadata: flags for saved status (`saved`), virtual/unsaved (`virtual`), locked state (`locked` and related lock info)
  - Permissions: controlling edit and delete operations, lock management

- Computed properties let `Tab` access global stores (`dataStore`, `taskStore`, etc.) and filter/column-centric data.

### TabStore

- Holds an array of `Tab` objects and tracks the currently selected tab.
- Manages global data such as all available columns and filters mapped by target.
- Provides persistence support by serializing tab snapshots for server synchronization.
- Handles UI state such as sidebar visibility toggles.
- Ensures consistency by cleaning stale or incompatible filter and column data on load or update.
- Manages unique ID generation for new tabs and race conditions on concurrent tab saving.

### Data Flow Diagram for Tabs

```mermaid
sequenceDiagram
    participant User
    participant TabStore
    participant APIProxy
    participant DataStore

    User->>TabStore: Selects Tab
    TabStore->>APIProxy: Fetch Tab Filters and Settings
    APIProxy-->>TabStore: Returns Tab Snapshot
    TabStore->>DataStore: Reload Data With Filters
    DataStore-->>User: Display Filtered Results
```

---

## 3. Tab Filters

### Concept

Filters inside Tabs are modeled as `TabFilter` MST models representing individual conditional expressions for task/annotation filtering.

### TabFilter Model

- Key fields:
  - `filter`: reference to the `TabFilterType` metadata (schema, target, UI control info)
  - `operator`: filter operation (e.g., "equal", "in_list")
  - `value`: filter operand (string, number, list, range, etc.)
  - Nested `child_filters` to form complex, hierarchical filter expressions

- Computed properties include:
  - Corresponding field and target
  - Filter validity checks (e.g., required values exist, non-empty lists)
  - UI component types for input rendering and value handling
  - Serialization helpers handling legacy value normalizations for smooth data restore

### UI Integration

- Filters render as rows with a column picker (`ColumnPicker`) for field selection, operator dropdown, and context-appropriate value input controls.
- Conjunction selector (`and`/`or`) applies globally to filter groups in a tab.
- Handles special cases and normalization for operators expecting list values.

### Class Diagram

```mermaid
classDiagram
    class TabFilter {
        - id
        - filter: TabFilterType
        - operator
        - value
        - child_filters: TabFilter[]
        + isValidFilter()
        + currentValue()
        + save()
    }
    TabFilter --> TabFilterType
```

---

## 4. Columns System

### TabColumn Model

- Represents columns available in the Data Manager, typed via `TabColumn`
- Metadata includes:
  - Identifier and title
  - Data type (String, Number, Image, Audio, Agreement, etc.)
  - Target dataset (`tasks` or `annotations`)
  - Visibility flags and default settings
  - Parent and child column relations for hierarchical columns
  - Ordering ability and filterability

- Supports dynamic display features such as:
  - Column width persistence per tab
  - Display type overrides
  - Hiding/filter only status (some columns can be filter-only and hidden from main UI)

### Columns Management

- `TabStore` manages a map of columns per target and the raw backend column schema.
- Columns build the fields used by react-table or grid components.
- Columns can be toggled visible or hidden by the user; these preferences are stored locally (with feature-flag-controlled shared ordering support).
- Filtering UI and column picker leverage column metadata to show appropriate options.

### Summary Diagram for Columns and Tabs

```mermaid
classDiagram
    class TabColumn {
        - id: string
        - title: string
        - type: string
        - target: string
        - is_hidden: boolean
        - visibility_defaults: object
        + toggleVisibility()
    }
    TabStore --> TabColumn
```

---

## 5. Table and Grid Views

### Table View

- The principal list-based view rendering tasks/annotations in a table.
- Implemented by `Table.jsx` using `AutoSizerTable` from the shared UI library.
- Features include:
  - "Select All" checkbox column and per-row checkbox selectors supporting multi-selection with shift-click.
  - Column resizing with hooks to update stored column widths.
  - Drag-and-drop column ordering with persistence.
  - Row-level context menus and toolbars.
  - Custom cell renderers depending on column data types.
  - Toolbar integration with density toggle and other instruments.

### Grid View

- An alternative tiled view using `GridView.jsx`.
- Renders a responsive grid of cards with virtualization for performance using `react-window`.
- Each cell renders a selection checkbox (if enabled), header summary fields, and data grouped by type (images, text, metadata).
- Supports click interaction on images to focus tasks and update labeling context.
- Density settings adjust row/column size.

### Cell Renderers

- Provided in the `CellViews` folder as React components, keyed by column type.
- Handle specialized rendering for:
  - Images (thumbnails with tooltip previews)
  - Audio/video players
  - Text truncation and formatting
  - Agreement percentages and coloring
- Allow for extensibility and customization via feature flags and column display overrides.

### Component Diagram

```mermaid
classDiagram
    class Table {
        + onSelectAll()
        + onSelectRow(rowId)
        + onColumnResize(width)
        + render()
    }
    class GridView {
        + loadMore()
        + renderCell(rowIndex, colIndex)
        + onChange(selectedId)
    }
    class GridCell {
        + renderHeaders()
        + renderBody()
        + onClick()
    }
    Table --> Tab
    GridView --> Tab
    GridCell --> CellRenderer
```

---

## 6. API Proxy

### Purpose

The Data Manager communicates with the Label Studio backend through an API proxy abstraction layer that:

- Manages REST endpoints for tasks, annotations, tabs, columns, filters, and bulk actions.
- Applies URL/query transformations for filter and ordering formats.
- Handles API version differences and feature-flag controlled behavior.
- Supports API mocking for offline/testing scenarios.
- Shares global headers and query parameters consistently.

### `APIProxy` Class

- Centralizes backend communication using configured API endpoints (`apiEndpoints`) and gateway URL (`apiGateway`).
- Wraps HTTP request methods with caching, transformation, and shared state handling.
- Offers methods exposing backend API endpoints like fetching tabs, saving views, manipulating filters and columns.
- Integrated into the `DataManager` SDK instance for consistent usage.

### Interaction Flow

- When UI actions trigger data fetches or saves, calls are routed through `APIProxy`.
- Backend responses are remapped or transformed according to frontend expectations.
- Errors can propagate UI notifications or retries.

```mermaid
sequenceDiagram
    participant UI
    participant APIProxy
    participant BackendAPI

    UI->>APIProxy: fetchTabs()
    APIProxy->>BackendAPI: GET /tabs?filters...
    BackendAPI-->>APIProxy: Tab list JSON
    APIProxy-->>UI: Parsed Tab Data

    UI->>APIProxy: saveView(viewSnapshot)
    APIProxy->>BackendAPI: PATCH /tabs/{id}
    BackendAPI-->>APIProxy: Updated tab snapshot
    APIProxy-->>UI: Save confirmation/error
```

---

# Integration Summary Diagram: DM and LSF Interaction

```mermaid
graph TD
  LSF["Label Studio Frontend (LSF) Editor"]
  DM["Data Manager (DM) UI & SDK"]
  AppStore["AppStore (MST)"]
  TabStore["TabStore (Tabs and Views)"]
  Tabs["Tab Model (filters, columns, selection)"]
  API["APIProxy"]
  Backend["Label Studio Backend API"]
  GridView["GridView (Virtualized Grid)"]
  TableView["TableView (List)"]
  Filters["TabFilter Models"]
  Columns["TabColumn Models"]

  DM --> API
  DM --> AppStore
  AppStore --> TabStore
  TabStore --> Tabs
  Tabs --> Filters
  Tabs --> Columns
  TabStore --> TableView
  TabStore --> GridView
  TableView -.-> Filters
  GridView -.-> Columns
  DM -.-> LSF
  LSF -.-> Backend
  API --> Backend
```

This diagram maps the key components and state models linking the Data Manager UI, its MST state trees, the Label Studio Frontend editor, and the backend API through the API proxy.

---

# Summary

The Data Manager frontend in Label Studio is a complex, modular React and MST-powered UI integrated with Label Studio's backend and labeling frontend. It offers:

- A comprehensive `DataManager` SDK with API proxy and LSF editor wrapper for unified interaction.
- Complex tab and filter state management using MST for saved views and custom filtering.
- A robust columns system managing metadata, visibility, ordering, and rendering.
- Flexible views including a performant virtualized table and grid views with rich cell renderers.
- An API proxy handling efficient, versioned backend communication and UI flexibility.

Mastering this layered architecture is essential for extending Data Manager features or embedding it into custom workflows.

---

**Sources:**  
- `web/libs/datamanager/src/sdk/dm-sdk.js:1-232`  
- `web/libs/datamanager/src/stores/Tabs/tab.js:1-202`  
- `web/libs/datamanager/src/stores/Tabs/store.js:1-206`  
- `web/libs/datamanager/src/stores/Tabs/tab_filter.js:1-200`  
- `web/libs/datamanager/src/components/Common/Table/Table.jsx:1-180`  
- `web/libs/datamanager/src/components/MainView/GridView/GridView.jsx:1-195`  
- `web/libs/datamanager/src/components/Filters/FilterLine/FilterLine.jsx:1-179`  
- `web/libs/datamanager/src/components/Common/FieldsButton.jsx:1-134`  
- Supporting utils and test files as referenced

---

