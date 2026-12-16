<!-- source: DeepWiki mcp.deepwiki.com · repo ToolJet/ToolJet · extra page Table Component · fetched 2026-11-13 -->

# Table Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/constants.js](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/constants.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DatetimePickerV2.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/DatetimePickerV2.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/FieldPopover.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/FieldPopover.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/PropertiesTabElements.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/PropertiesTabElements.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/utils.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ButtonListManager.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ButtonListManager.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ButtonStylesTab.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ButtonStylesTab.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ColumnPopover.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ColumnPopover.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/DatepickerProperties.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/DatepickerProperties.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/PropertiesTabElements.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/PropertiesTabElements.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/StylesTabElements.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/StylesTabElements.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ValidationProperties.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ValidationProperties.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ProgramaticallyHandleProperties.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ProgramaticallyHandleProperties.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/SelectOptionsList/OptionsList.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/SelectOptionsList/OptionsList.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/Table.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/Table.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/ButtonTypeIcon.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/ButtonTypeIcon.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/TagsV2TypeIcon.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/TagsV2TypeIcon.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/index.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/index.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/hooks/useButtonManager.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/hooks/useButtonManager.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/hooks/useColumnManager.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/hooks/useColumnManager.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/utils.js)
- [frontend/src/AppBuilder/Shared/DataTypes/renderers/SelectRenderer.jsx](frontend/src/AppBuilder/Shared/DataTypes/renderers/SelectRenderer.jsx)
- [frontend/src/AppBuilder/Shared/DataTypes/renderers/TagsRenderer.jsx](frontend/src/AppBuilder/Shared/DataTypes/renderers/TagsRenderer.jsx)
- [frontend/src/AppBuilder/WidgetManager/widgets/table.js](frontend/src/AppBuilder/WidgetManager/widgets/table.js)
- [frontend/src/AppBuilder/Widgets/NewTable/Table.jsx](frontend/src/AppBuilder/Widgets/NewTable/Table.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnAdapter.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnAdapter.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnGroupAdapter.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnGroupAdapter.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/index.js](frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/index.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/index.js](frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/index.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/Footer.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/Footer.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/AddNewRow.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/AddNewRow.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/ControlButtons.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/ControlButtons.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/Pagination/Pagination.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/Pagination/Pagination.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/Header.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/Header.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/Filter.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/Filter.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/FilterHeader.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/FilterHeader.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/FilterRow.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/FilterRow.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/filterUtils.js](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/filterUtils.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/SearchBar.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/SearchBar.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableContainer/TableContainer.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/TableContainer/TableContainer.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/TableData.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/TableData.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableHeader.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableHeader.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableRow.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableRow.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_hooks/useTable.js](frontend/src/AppBuilder/Widgets/NewTable/_hooks/useTable.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_stores/slices/initSlice.js](frontend/src/AppBuilder/Widgets/NewTable/_stores/slices/initSlice.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/buildTableColumn.js](frontend/src/AppBuilder/Widgets/NewTable/_utils/buildTableColumn.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/generateActionColumns.js](frontend/src/AppBuilder/Widgets/NewTable/_utils/generateActionColumns.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/generateColumnsData.js](frontend/src/AppBuilder/Widgets/NewTable/_utils/generateColumnsData.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/normalizeButtonEvent.js](frontend/src/AppBuilder/Widgets/NewTable/_utils/normalizeButtonEvent.js)
- [frontend/src/AppBuilder/Widgets/TextArea.jsx](frontend/src/AppBuilder/Widgets/TextArea.jsx)
- [frontend/src/_styles/table-component.scss](frontend/src/_styles/table-component.scss)
- [server/src/modules/apps/services/widget-config/table.js](server/src/modules/apps/services/widget-config/table.js)

</details>



The Table Component is one of the most complex and powerful widgets in ToolJet. It is built using `@tanstack/react-table` and provides a highly performant, virtualized interface for displaying, filtering, sorting, and editing tabular data.

## Architecture and Integration

The Table component follows a modular architecture where the core logic is managed by `useTable` and `useTableStore`, while the UI is decomposed into `Header`, `Footer`, and `TableData` (which handles the virtualized body).

### Component Structure
```mermaid
graph TD
    subgraph "Table Component Entity Space"
        Table["Table.jsx"]
        TableContainer["TableContainer.jsx"]
        TableStore["tableStore.js"]
        UseTable["useTable.js"]
        TableData["TableData.jsx"]
        ExposedVars["TableExposedVariables.jsx"]
        
        Table -- "Initializes" --> TableStore
        Table -- "Renders" --> TableContainer
        TableContainer -- "Logic Hook" --> UseTable
        TableContainer -- "Exposes Data" --> ExposedVars
        TableContainer -- "Renders Body" --> TableData
        TableData -- "Virtualizes Rows" --> TableRow["TableRow.jsx"]
    end
    
    subgraph "Data Flow"
        DataSource["properties.data"] --> TableContainer
        TableStore -- "Manages" --> ChangeSet["Change Set / Edited Rows"]
        UseTable -- "Computed State" --> TanstackTable["Tanstack Table Instance"]
    end
```

Sources:
- [frontend/src/AppBuilder/Widgets/NewTable/Table.jsx:1-150]()
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableContainer/TableContainer.jsx:12-191]()
- [frontend/src/AppBuilder/Widgets/NewTable/_hooks/useTable.js:1-50]()

## Column System

The column system is dynamic. Columns can be either statically defined in the inspector or autogenerated based on the provided data.

### Column Types and Adapters
ToolJet supports a wide variety of column types, each handled by specific adapters. These adapters manage how data is rendered and how inline edits are captured.

| Column Type | Adapter / Component | Key Features |
| :--- | :--- | :--- |
| `string` / `default` | `StringColumn` | Basic text display and editing. |
| `number` | `NumberColumn` | Numeric formatting and alignment. |
| `datepicker` | `DatepickerColumn` | Inline date selection via `DatePickerRenderer`. |
| `select` / `newMultiSelect` | `CustomSelectColumn` | Dropdown selection with custom options. |
| `button` | `ButtonColumnAdapter` | Renders a `ButtonColumnGroup` with multiple actions. |
| `tagsV2` | `TagsV2Column` | Renders data as colorful tags. |

### Column Generation Logic
The `generateColumnsData` function transforms raw column properties into the format required by `@tanstack/react-table`. It resolves dynamic values (like `isEditable` or `columnVisibility`) using the `getResolvedValue` utility from the global store. It also includes specialized logic like `calculateButtonColumnWidth` to ensure action buttons fit within their cells [frontend/src/AppBuilder/Widgets/NewTable/_utils/generateColumnsData.js:44-78]().

```mermaid
flowchart TD
    PropData["Column Properties Array"] --> GenData["generateColumnsData.js"]
    GenData --> Resolve["getResolvedValue()"]
    Resolve --> ColumnDef["Tanstack ColumnDef Object"]
    ColumnDef --> CellRenderer["Cell Renderer (String/Button/etc)"]
    
    subgraph "Resolution Scope"
        CellVal["cellValue"]
        RowData["rowData"]
    end
    Resolve -.-> CellVal
    Resolve -.-> RowData
```

Sources:
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/generateColumnsData.js:80-181]()
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/buildTableColumn.js:1-50]()
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnAdapter.jsx:7-122]()

## State Management

The Table component maintains its own specialized store (`tableStore`) to manage complex UI states that shouldn't necessarily trigger a full application re-render.

### tableStore Slices
- **Edited Rows/Fields**: Tracks inline changes in a `changeSet` map, keyed by row index.
- **Expanded Rows**: Manages the state of expandable rows when `enableExpandableRows` is active.
- **Loading/Refreshing**: Tracks component-specific loading states.
- **Column Details**: Stores metadata about column sizes and visibility.

### Exposed Variables
The `TableExposedVariables` component is responsible for syncing the internal table state with the ToolJet global state (`currentState`). This allows other components or queries to access:
- `selectedRow`: The data of the single selected row.
- `selectedRows`: An array of data for all selected rows (when bulk selection is on) [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:133-146]().
- `changeSet`: An object containing all uncommitted inline edits [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:109-112]().
- `updatedData`: The full dataset with `changeSet` changes applied.
- `pageIndex`: The current page number (1-indexed).
- `sortApplied`: Details of the current sort state including `columnKey` and `direction` [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:164-180]().

Sources:
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:90-200]()
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableContainer/TableContainer.jsx:66-73]()

## Inline Editing and Change Sets

When a user edits a cell, the `handleCellValueChange` function is triggered.

1.  **Capture**: The new value is captured by the column's input component (e.g., `StringColumn`).
2.  **Store**: `updateEditedRowsAndFields` is called in `tableStore`, updating the `editedRows` and `editedFields` maps [frontend/src/AppBuilder/Widgets/NewTable/_components/TableContainer/TableContainer.jsx:66-73]().
3.  **Expose**: `TableExposedVariables` detects the change and updates the global `changeSet` and `dataUpdates` variables [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:102-113]().
4.  **Event**: The `onCellValueChanged` event is fired [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:96-100]().

## Pagination, Filtering, and Sorting

The table supports both **Client-side** and **Server-side** operations.

- **Client-side**: Tanstack Table handles filtering and sorting locally on the `data` array.
- **Server-side**: When `serverSidePagination` (or sort/filter) is enabled, the table fires events (`onPageChanged`, `onSort`, `onSearch`). The developer is expected to link these events to queries that fetch the next slice of data [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:149-197]().

### Filtering UI
The `Filter` component allows users to build complex filter logic (e.g., `contains`, `is empty`, `greater than`). These filters are mapped to `filterFunctions` in `filterUtils.js` [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/filterUtils.js:1-50]().

## Styling and Layout

The Table component's appearance is controlled via a combination of CSS modules and dynamic style resolution.

- **Theming**: Supports `darkMode` and luminance-based color generation (e.g., calculating `hoverColor` and `scrollColor` based on the background) [frontend/src/AppBuilder/Widgets/NewTable/Table.jsx:74-82]().
- **Virtualization**: Uses `react-virtual` (via `useVirtualizer`) to render only the visible rows, ensuring smooth performance even with thousands of records [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableRow.jsx:34-45]().
- **Pinned Columns**: Columns can be frozen to the `left` or `right`. The `getPinnedStyles` utility calculates the necessary `z-index` and `sticky` offsets [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableRow.jsx:62-71]().

Sources:
- [frontend/src/_styles/table-component.scss:4-276]()
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableRow.jsx:10-61]()

## Inspector Configuration

The Table Inspector provides the UI for managing columns and row-level actions.

### Column Popover
Each column has a detailed configuration popover with two tabs:
1.  **Properties**: Configure `columnType`, `key`, `name`, and validation logic [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/PropertiesTabElements.jsx:90-181](). It also includes a `PinColumnControl` for freezing columns [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/PropertiesTabElements.jsx:69-88]().
2.  **Styles**: Configure `textColor`, `cellBackgroundColor`, and alignment [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ColumnPopover.jsx:181-187]().

### Button Column Adapter
For `button` type columns, the `ButtonColumnAdapter` handles rendering. It computes styles dynamically, adapting default colors to the current theme while allowing user overrides for `backgroundColor`, `labelColor`, and `iconColor` [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnAdapter.jsx:31-68]().

Sources:
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/Table.jsx:65-152]()
- [frontend/src/AppBuilder/WidgetManager/widgets/table.js:1-266]()
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnAdapter.jsx:7-122]()

---

