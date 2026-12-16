<!-- source: DeepWiki mcp.deepwiki.com · repo OtterMind/Chat2DB · page 3 Workspace UI · fetched 2026-11-19 -->

# Workspace UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/blocks/Tree/functions/deleteSequence.tsx](chat2db-client/src/blocks/Tree/functions/deleteSequence.tsx)
- [chat2db-client/src/blocks/Tree/functions/openAsyncSql.ts](chat2db-client/src/blocks/Tree/functions/openAsyncSql.ts)
- [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts](chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts)
- [chat2db-client/src/blocks/Tree/index.tsx](chat2db-client/src/blocks/Tree/index.tsx)
- [chat2db-client/src/blocks/Tree/treeConfig.tsx](chat2db-client/src/blocks/Tree/treeConfig.tsx)
- [chat2db-client/src/components/DraggableContainer/index.tsx](chat2db-client/src/components/DraggableContainer/index.tsx)
- [chat2db-client/src/components/Tabs/index.less](chat2db-client/src/components/Tabs/index.less)
- [chat2db-client/src/components/Tabs/index.tsx](chat2db-client/src/components/Tabs/index.tsx)
- [chat2db-client/src/constants/tree.ts](chat2db-client/src/constants/tree.ts)
- [chat2db-client/src/constants/workspace.ts](chat2db-client/src/constants/workspace.ts)
- [chat2db-client/src/i18n/en-us/workspace.ts](chat2db-client/src/i18n/en-us/workspace.ts)
- [chat2db-client/src/i18n/ja-jp/workspace.ts](chat2db-client/src/i18n/ja-jp/workspace.ts)
- [chat2db-client/src/i18n/tr-tr/workspace.ts](chat2db-client/src/i18n/tr-tr/workspace.ts)
- [chat2db-client/src/i18n/zh-cn/workspace.ts](chat2db-client/src/i18n/zh-cn/workspace.ts)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx)
- [chat2db-client/src/pages/main/workspace/store/console.ts](chat2db-client/src/pages/main/workspace/store/console.ts)
- [chat2db-client/src/typings/common.ts](chat2db-client/src/typings/common.ts)
- [chat2db-client/src/typings/tree.ts](chat2db-client/src/typings/tree.ts)

</details>



The Workspace UI is the central hub of Chat2DB, providing a multi-tab environment for database exploration, SQL execution, and object management. It is designed with a classic IDE layout: a hierarchical navigation tree on the left and a flexible, tabbed editor/result area on the right.

## Workspace Layout Overview

The workspace is primarily composed of two main containers: `WorkspaceLeft` and `WorkspaceRight`. These components coordinate through the `useWorkspaceStore` to manage state such as the active connection, open tabs, and panel dimensions.

### Workspace Structure Diagram

This diagram illustrates the relationship between the high-level layout components and the state management layer.

```mermaid
graph TD
    subgraph "Workspace Container"
        WL["WorkspaceLeft [pages/main/workspace/components/WorkspaceLeft]"]
        WR["WorkspaceRight [pages/main/workspace/components/WorkspaceRight]"]
    end

    subgraph "Left Sidebar"
        WLH["WorkspaceLeftHeader"]
        TL["TableList [pages/main/workspace/components/TableList]"]
        Tree["Tree Block [blocks/Tree]"]
    end

    subgraph "Right Content Area"
        WT["WorkspaceTabs [pages/main/workspace/components/WorkspaceTabs]"]
        DC["DraggableContainer [components/DraggableContainer]"]
        WEB["WorkspaceExtendBody"]
        WEN["WorkspaceExtendNav"]
    end

    WL --> WLH
    WL --> TL
    TL --> Tree
    
    WR --> DC
    DC --> WT
    DC --> WEB
    WR --> WEN

    WT -- "manages" --> Console["SQLExecute"]
    WT -- "manages" --> Editor["DatabaseTableEditor"]
    
    Store["useWorkspaceStore [pages/main/workspace/store]"] -- "syncs state" --> WL
    Store -- "syncs state" --> WR
```
**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx:12-47](), [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx:13-51]()

---

## Component Breakdown

### Database Object Tree & Navigation
The left sidebar (`WorkspaceLeft`) serves as the entry point for database interaction. If no connections exist, it prompts the user to create one. Once a connection is active, it renders the `TableList` which wraps the core `Tree` component. The `Tree` component handles hierarchical display of tables, views, procedures, and other metadata.

For details, see [Database Object Tree & Navigation](#3.1).

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx:23-43](), [chat2db-client/src/blocks/Tree/index.tsx:110-204]()

### SQL Console Editor
The primary workspace activity occurs within the `SQLExecute` component, which is rendered inside the right-hand tabs. This component integrates the `ConsoleEditor` (powered by Monaco Editor) for writing SQL. It includes an `OperationLine` for execution controls and a `ChatInput` for AI-driven SQL generation.

For details, see [SQL Console Editor](#3.2).

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:168-188]()

### Query Results & Data Grid
Directly beneath the SQL editor (or as a full-screen tab), the `SearchResult` component displays execution outputs. It utilizes a high-performance data grid to handle large result sets and supports inline editing through the `useCurdTableData` hook.

For details, see [Query Results & Data Grid](#3.3).

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:223-234](), [chat2db-client/src/i18n/en-us/workspace.ts:24-29]()

### Workspace Tabs & Layout Components
The `WorkspaceTabs` component manages the lifecycle of different tab types (Console, Table Editor, Sequence Editor). It uses a custom `Tabs` component that supports context menus (Close Others, Close All), draggable resizing via `DraggableContainer`, and persistence of open consoles through the `historyService`.

For details, see [Workspace Tabs & Layout Components](#3.4).

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:100-127](), [chat2db-client/src/components/Tabs/index.tsx:183-205]()

### Table & Sequence Editors
Beyond raw SQL, the workspace provides visual editors for DDL operations. The `DatabaseTableEditor` and `SequenceEditor` allow users to modify schemas through a GUI, which then generates the appropriate diff-based SQL for execution.

For details, see [Table & Sequence Editors](#3.5).

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:190-220]()

---

## Workspace State Management

The workspace relies on `useWorkspaceStore` and `useTreeStore` to maintain the environment state.

| State Key | Purpose | Defined In |
| :--- | :--- | :--- |
| `workspaceTabList` | List of currently open tabs (Consoles, Editors) | [chat2db-client/src/pages/main/workspace/store/console.ts:13]() |
| `activeConsoleId` | The ID of the currently focused tab | [chat2db-client/src/pages/main/workspace/store/console.ts:12]() |
| `focusTreeNode` | Metadata of the currently selected node in the tree | [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:87-87]() |
| `panelRightWidth` | Width of the right extension panel | [chat2db-client/src/pages/main/workspace/store/config.ts]() |

### Code-to-UI Entity Mapping

This diagram maps specific code symbols to their visual representation in the Workspace UI.

```mermaid
graph LR
    subgraph "Code Entity Space"
        IWT["IWorkspaceTab [typings/workspace.ts]"]
        HSC["historyService.createConsole [service/history.ts]"]
        TC["treeConfig [blocks/Tree/treeConfig.tsx]"]
        CC["createConsole [workspace/store/console.ts]"]
    end

    subgraph "UI Space"
        TabItem["Tab Label & Icon"]
        EditorArea["Monaco Editor Instance"]
        TreeNodes["Database/Table Tree Nodes"]
        NewTabBtn["'+' Button in Tabs"]
    end

    IWT -- "defines data for" --> TabItem
    HSC -- "persists" --> EditorArea
    TC -- "configures icons/actions for" --> TreeNodes
    CC -- "invoked by" --> NewTabBtn
```
**Sources:** [chat2db-client/src/pages/main/workspace/store/console.ts:57-97](), [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:53-72](), [chat2db-client/src/blocks/Tree/treeConfig.tsx:8-8]()

---

