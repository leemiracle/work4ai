<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · extra page App Components Library · fetched 2026-11-13 -->

# App Components Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-f74589aaa72d0eb9f44157cc60eb121e63a7f31ed849834bb8ac9e8c726e81f1.json](backend/.sqlx/query-f74589aaa72d0eb9f44157cc60eb121e63a7f31ed849834bb8ac9e8c726e81f1.json)
- [backend/migrations/20250116154037_cloud_team_threshold_alert.down.sql](backend/migrations/20250116154037_cloud_team_threshold_alert.down.sql)
- [backend/migrations/20250116154037_cloud_team_threshold_alert.up.sql](backend/migrations/20250116154037_cloud_team_threshold_alert.up.sql)
- [frontend/res.json](frontend/res.json)
- [frontend/src/lib/components/FlowStatusWaitingForEvents.svelte](frontend/src/lib/components/FlowStatusWaitingForEvents.svelte)
- [frontend/src/lib/components/MarkupApprovalGate.svelte](frontend/src/lib/components/MarkupApprovalGate.svelte)
- [frontend/src/lib/components/Range.svelte](frontend/src/lib/components/Range.svelte)
- [frontend/src/lib/components/apps/components/display/AppDisplayComponent.svelte](frontend/src/lib/components/apps/components/display/AppDisplayComponent.svelte)
- [frontend/src/lib/components/apps/components/display/AppDisplayComponentByJobId.svelte](frontend/src/lib/components/apps/components/display/AppDisplayComponentByJobId.svelte)
- [frontend/src/lib/components/apps/components/display/AppHtml.svelte](frontend/src/lib/components/apps/components/display/AppHtml.svelte)
- [frontend/src/lib/components/apps/components/display/AppIcon.svelte](frontend/src/lib/components/apps/components/display/AppIcon.svelte)
- [frontend/src/lib/components/apps/components/display/AppJobIdFlowStatus.svelte](frontend/src/lib/components/apps/components/display/AppJobIdFlowStatus.svelte)
- [frontend/src/lib/components/apps/components/display/AppJobIdLogComponent.svelte](frontend/src/lib/components/apps/components/display/AppJobIdLogComponent.svelte)
- [frontend/src/lib/components/apps/components/display/AppMarkdown.svelte](frontend/src/lib/components/apps/components/display/AppMarkdown.svelte)
- [frontend/src/lib/components/apps/components/display/AppText.svelte](frontend/src/lib/components/apps/components/display/AppText.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/AppDbExplorer.svelte](frontend/src/lib/components/apps/components/display/dbtable/AppDbExplorer.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/DbExplorerCount.svelte](frontend/src/lib/components/apps/components/display/dbtable/DbExplorerCount.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/DeleteRow.svelte](frontend/src/lib/components/apps/components/display/dbtable/DeleteRow.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/InsertRow.svelte](frontend/src/lib/components/apps/components/display/dbtable/InsertRow.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/InsertRowRunnable.svelte](frontend/src/lib/components/apps/components/display/dbtable/InsertRowRunnable.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/UpdateCell.svelte](frontend/src/lib/components/apps/components/display/dbtable/UpdateCell.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/count.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/count.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/delete.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/delete.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/insert.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/insert.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/select.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/select.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/update.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/update.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/utils.ts](frontend/src/lib/components/apps/components/display/dbtable/utils.ts)
- [frontend/src/lib/components/apps/components/display/table/AppTable.svelte](frontend/src/lib/components/apps/components/display/table/AppTable.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppSelect.svelte](frontend/src/lib/components/apps/components/inputs/AppSelect.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppSelectTab.svelte](frontend/src/lib/components/apps/components/inputs/AppSelectTab.svelte)
- [frontend/src/lib/components/apps/components/layout/AppTabs.svelte](frontend/src/lib/components/apps/components/layout/AppTabs.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/ArrayStaticInputEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/ArrayStaticInputEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/CSSMigrationModal.svelte](frontend/src/lib/components/apps/editor/settingsPanel/CSSMigrationModal.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/GridNavbar.svelte](frontend/src/lib/components/apps/editor/settingsPanel/GridNavbar.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/GridTab.svelte](frontend/src/lib/components/apps/editor/settingsPanel/GridTab.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/GridTabDisabled.svelte](frontend/src/lib/components/apps/editor/settingsPanel/GridTabDisabled.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/QuickAddColumn.svelte](frontend/src/lib/components/apps/editor/settingsPanel/QuickAddColumn.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/SubTypeEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/SubTypeEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/TableActions.svelte](frontend/src/lib/components/apps/editor/settingsPanel/TableActions.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/ColorInput.svelte](frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/ColorInput.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/StaticInputEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/StaticInputEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/secondaryMenu/SecondaryMenu.svelte](frontend/src/lib/components/apps/editor/settingsPanel/secondaryMenu/SecondaryMenu.svelte)
- [frontend/src/lib/components/apps/inputType.ts](frontend/src/lib/components/apps/inputType.ts)
- [frontend/src/lib/components/apps/markupTrust.ts](frontend/src/lib/components/apps/markupTrust.ts)
- [frontend/src/lib/components/common/CloseButton.svelte](frontend/src/lib/components/common/CloseButton.svelte)
- [frontend/src/lib/components/common/drawer/DrawerContent.svelte](frontend/src/lib/components/common/drawer/DrawerContent.svelte)
- [frontend/src/lib/components/common/seconds/SecondsInput.svelte](frontend/src/lib/components/common/seconds/SecondsInput.svelte)
- [frontend/src/lib/components/flows/content/McpToolEditor.svelte](frontend/src/lib/components/flows/content/McpToolEditor.svelte)
- [frontend/src/lib/components/select/DraggableTags.svelte](frontend/src/lib/components/select/DraggableTags.svelte)
- [frontend/src/lib/components/select/MultiSelect.svelte](frontend/src/lib/components/select/MultiSelect.svelte)
- [frontend/src/lib/components/select/Select.svelte](frontend/src/lib/components/select/Select.svelte)
- [frontend/src/lib/components/select/SelectDropdown.svelte](frontend/src/lib/components/select/SelectDropdown.svelte)
- [frontend/src/lib/components/select/utils.svelte.ts](frontend/src/lib/components/select/utils.svelte.ts)

</details>



## Purpose and Scope
This page catalogs the runtime components available within Windmill's visual application builder. These components represent the building blocks of user-facing web applications created inside Windmill, covering form inputs, select controls, advanced grid/table viewers, charts, content display elements, layout containers, decision trees, and database exploration utilities.

---

## 1. Input and Select Components
Input components allow users to pass values into application state, scripts, or flows. Select components handle option picking, supporting local static definitions, dynamic remote fetching, creation of on-the-fly values, and grouping.

- `AppSelect.svelte` (`frontend/src/lib/components/apps/components/inputs/AppSelect.svelte`): Manages option selection lists, binding selected items into the application's global `worldStore` and handling local states like `listItems`, option filtering via `onFilter`, and custom creation flags.
- `Select.svelte` (`frontend/src/lib/components/select/Select.svelte`) and `SelectDropdown.svelte` (`frontend/src/lib/components/select/SelectDropdown.svelte`): Provide the core dropdown primitives using contenteditable text inputs or clickable triggers, arrow-key keyboard navigation, grouping (`groupBy`), sorting (`sortBy`), and portal rendering configuration.

```mermaid
graph TD
    A[AppSelect.svelte] -->|Uses| B[Select.svelte]
    B -->|Renders| C[SelectDropdown.svelte]
    C -->|Processes items via| D[utils.svelte.ts]
    C -->|Handles key navigation & selection| E[OnSelectValue callback]
    
    subgraph Natural Language Space
        N1["Select Component"]
    end
    subgraph Code Entity Space
        N1 -.-> A
        N1 -.-> B
    end
```
*Sources: `frontend/src/lib/components/apps/components/inputs/AppSelect.svelte`, `frontend/src/lib/components/select/Select.svelte`, `frontend/src/lib/components/select/SelectDropdown.svelte`*

---

## 2. Tables and Ag-Grid
Windmill offers standard tabular presentation via TanStack Table as well as enterprise/explorer features via Ag-Grid for massive data handling, infinite scrolling, and direct table editing.

- `AppTable.svelte` (`frontend/src/lib/components/apps/components/display/table/AppTable.svelte`): Implements Svelte 5 wrappers around TanStack Table (`@tanstack/svelte-table`), managing row selection indices, pagination states, search filtering across rows, and dynamic column definitions.
- `TableActions.svelte` (`frontend/src/lib/components/apps/editor/settingsPanel/TableActions.svelte`): Allows configuration and reordering of action buttons attached to tables using `@windmill-labs/svelte-dnd-action`.

```mermaid
graph TD
    A[AppTable.svelte] -->|Creates table instance| B[createSvelteTable]
    A -->|Renders rows/cells via| C[flexRender]
    D[TableActions.svelte] -->|Reorders buttons with| E[svelte-dnd-action]

    subgraph Natural Language Space
        N1["Table Component & Actions"]
    end
    subgraph Code Entity Space
        N1 -.-> A
        N1 -.-> D
    end
```
*Sources: `frontend/src/lib/components/apps/components/display/table/AppTable.svelte`, `frontend/src/lib/components/apps/editor/settingsPanel/TableActions.svelte`*

---

## 3. Database Explorer & DBTable Utilities
The Database Explorer suite offers live inspection, editing, and querying of relational databases (PostgreSQL, MySQL, MS SQL, Snowflake, BigQuery, DuckDB) and Ducklake/datatables directly within apps.

- `AppDbExplorer.svelte` (`frontend/src/lib/components/apps/components/display/dbtable/AppDbExplorer.svelte`): Orchestrates schema extraction, resource binding, cell updating (`UpdateCell.svelte`), row insertion (`InsertRow.svelte`), and row deletion (`DeleteRow.svelte`).
- `utils.ts` (`frontend/src/lib/components/apps/components/display/dbtable/utils.ts`): Defines schema metadata types (`TableMetadata`, `ColumnDef`, `ColumnIdentity`) and fallback introspection queries for engines like PostgreSQL, MySQL, Snowflake, and BigQuery.
- `InsertRow.svelte` (`frontend/src/lib/components/apps/components/display/dbtable/InsertRow.svelte`): Leverages Wasm SQL datatype parsers (`windmill-sql-datatype-parser-wasm`) to map database column definitions into dynamic `SchemaForm` inputs.

```mermaid
graph TD
    A[AppDbExplorer.svelte] -->|Fetches metadata via| B[metadata.ts]
    A -->|Uses queries from| C[utils.ts]
    A -->|Handles row modification| D[UpdateCell.svelte]
    A -->|Handles row insertion| E[InsertRow.svelte]
    E -->|Parses SQL types using| F[windmill-sql-datatype-parser-wasm]

    subgraph Natural Language Space
        N1["Database Explorer Runtime"]
    end
    subgraph Code Entity Space
        N1 -.-> A
        N1 -.-> E
    end
```
*Sources: `frontend/src/lib/components/apps/components/display/dbtable/AppDbExplorer.svelte`, `frontend/src/lib/components/apps/components/display/dbtable/utils.ts`, `frontend/src/lib/components/apps/components/display/dbtable/InsertRow.svelte`*

---

## 4. Layout Containers
Layout components dictate how sub-components and grids are arranged and displayed.

- `AppTabs.svelte` (`frontend/src/lib/components/apps/components/layout/AppTabs.svelte`): Manages tab switching, hidden/disabled tab evaluation expressions via `InputValue`, keyboard navigation controls (`left`, `right`, `setTab`), and syncs focused grid indices with `$focusedGrid`.

```mermaid
graph TD
    A[AppTabs.svelte] -->|Resolves tab state via| B[InputValue.svelte]
    A -->|Updates grid context| C[focusedGrid store]
    A -->|Renders UI primitive| D[Tabs & Tab components]

    subgraph Natural Language Space
        N1["Tabs Layout Container"]
    end
    subgraph Code Entity Space
        N1 -.-> A
    end
```
*Sources: `frontend/src/lib/components/apps/components/layout/AppTabs.svelte`*

---

## 5. Summary of Component Categories
The app components library is organized into the following logical groups:

| Category | Key Components / Files | Role & Capabilities |
| :--- | :--- | :--- |
| **Inputs & Selects** | `AppSelect.svelte`, `Select.svelte`, `SelectDropdown.svelte` | Value picking, dropdowns, keyboard navigation, autocomplete, tag creation. |
| **Tables & Grids** | `AppTable.svelte`, `TableActions.svelte` | TanStack-based data grids, custom cell renderers, row selection, action button bars. |
| **Database Explorer** | `AppDbExplorer.svelte`, `InsertRow.svelte`, `UpdateCell.svelte` | Introspection, live CRUD operations on SQL/DuckDB/Ducklake sources. |
| **Layout Containers** | `AppTabs.svelte`, `RowWrapper.svelte` | Tabbed navigation, grid sub-containers, multi-view layout switching. |
| **Display & Charts** | `AppMarkdown.svelte`, `AppHtml.svelte`, `AppText.svelte` | Markdown rendering, HTML sanitization, text and media presentation. |

*Sources: `frontend/src/lib/components/apps/components/inputs/AppSelect.svelte`, `frontend/src/lib/components/apps/components/display/table/AppTable.svelte`, `frontend/src/lib/components/apps/components/display/dbtable/AppDbExplorer.svelte`, `frontend/src/lib/components/apps/components/layout/AppTabs.svelte`*

---

