<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · extra page Panes, Tabs & Mosaic Layout · fetched 2026-11-19 -->

# Panes, Tabs & Mosaic Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/renderer/hooks/useFileOpenMode/index.ts](apps/desktop/src/renderer/hooks/useFileOpenMode/index.ts)
- [apps/desktop/src/renderer/hooks/useFileOpenMode/useFileOpenMode.ts](apps/desktop/src/renderer/hooks/useFileOpenMode/useFileOpenMode.ts)
- [apps/desktop/src/renderer/hooks/useV2UserPreferences/useV2UserPreferences.ts](apps/desktop/src/renderer/hooks/useV2UserPreferences/useV2UserPreferences.ts)
- [apps/desktop/src/renderer/hotkeys/registry.ts](apps/desktop/src/renderer/hotkeys/registry.ts)
- [apps/desktop/src/renderer/lib/terminal/launch-command.test.ts](apps/desktop/src/renderer/lib/terminal/launch-command.test.ts)
- [apps/desktop/src/renderer/lib/terminal/launch-command.ts](apps/desktop/src/renderer/lib/terminal/launch-command.ts)
- [apps/desktop/src/renderer/lib/trpc-storage.ts](apps/desktop/src/renderer/lib/trpc-storage.ts)
- [apps/desktop/src/renderer/react-query/workspaces/bootstrap-open-worktree.ts](apps/desktop/src/renderer/react-query/workspaces/bootstrap-open-worktree.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/pull-requests/components/PullRequestCodeTab/PullRequestCodeTab.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/pull-requests/components/PullRequestCodeTab/PullRequestCodeTab.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/pull-requests/layout.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/pull-requests/layout.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/pull-requests/stores/pullRequestsSplitViewStore/pullRequestsSplitViewStore.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/pull-requests/stores/pullRequestsSplitViewStore/pullRequestsSplitViewStore.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/ChangesControl/ChangesControl.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/ChangesControl/ChangesControl.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/ChangesControl/components/PRStatusGroup/PRStatusGroup.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/ChangesControl/components/PRStatusGroup/PRStatusGroup.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/ChangesControl/components/ShipControl/ShipControl.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/ChangesControl/components/ShipControl/ShipControl.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/RightPaneArea/RightPaneArea.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/RightPaneArea/RightPaneArea.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/V2WorkspaceRunButton/V2WorkspaceRunButton.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/V2WorkspaceRunButton/V2WorkspaceRunButton.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/components/PRActionHeader/PRActionHeader.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/components/PRActionHeader/PRActionHeader.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/components/SidebarHeader/SidebarHeader.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/components/SidebarHeader/SidebarHeader.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/hooks/useReviewTab/components/ChecksSection/ChecksSection.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/hooks/useReviewTab/components/ChecksSection/ChecksSection.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/hooks/useReviewTab/components/ReviewTabContent/ReviewTabContent.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/hooks/useReviewTab/components/ReviewTabContent/ReviewTabContent.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/hooks/useReviewTab/types.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/hooks/useReviewTab/types.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/hooks/useReviewTab/useReviewTab.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceSidebar/hooks/useReviewTab/useReviewTab.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useDefaultContextMenuActions/useDefaultContextMenuActions.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useDefaultContextMenuActions/useDefaultContextMenuActions.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useDefaultPaneActions/useDefaultPaneActions.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useDefaultPaneActions/useDefaultPaneActions.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useV2TerminalLauncher/useV2TerminalLauncher.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useV2TerminalLauncher/useV2TerminalLauncher.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useWorkspaceHotkeys/useWorkspaceHotkeys.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useWorkspaceHotkeys/useWorkspaceHotkeys.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useWorkspacePaneOpeners/useWorkspacePaneOpeners.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useWorkspacePaneOpeners/useWorkspacePaneOpeners.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/utils/setWorkspaceSidebarTab/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/utils/setWorkspaceSidebarTab/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/utils/setWorkspaceSidebarTab/setWorkspaceSidebarTab.test.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/utils/setWorkspaceSidebarTab/setWorkspaceSidebarTab.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/utils/setWorkspaceSidebarTab/setWorkspaceSidebarTab.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/utils/setWorkspaceSidebarTab/setWorkspaceSidebarTab.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/workspace/$workspaceId/page.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/workspace/$workspaceId/page.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.test.ts](apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.ts](apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.ts)
- [apps/desktop/src/renderer/routes/_authenticated/settings/terminal/components/TerminalSettings/components/LinkBehaviorSetting.tsx](apps/desktop/src/renderer/routes/_authenticated/settings/terminal/components/TerminalSettings/components/LinkBehaviorSetting.tsx)
- [apps/desktop/src/renderer/screens/main/components/ResizablePanel/ResizablePanel.test.tsx](apps/desktop/src/renderer/screens/main/components/ResizablePanel/ResizablePanel.test.tsx)
- [apps/desktop/src/renderer/screens/main/components/ResizablePanel/ResizablePanel.tsx](apps/desktop/src/renderer/screens/main/components/ResizablePanel/ResizablePanel.tsx)
- [apps/desktop/src/renderer/screens/main/components/SidebarControl/SidebarControl.tsx](apps/desktop/src/renderer/screens/main/components/SidebarControl/SidebarControl.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ChangesContent/ChangesContent.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ChangesContent/ChangesContent.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/EmptyTabView.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/EmptyTabView.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabContentContextMenu.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabContentContextMenu.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/TabPane.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/TabPane.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/index.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/index.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/Terminal.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/Terminal.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/helpers.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/helpers.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useFileLinkClick.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useFileLinkClick.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalLifecycle.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalLifecycle.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalRefs.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalRefs.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/index.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/index.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/index.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/index.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/RightSidebar/index.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/RightSidebar/index.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceLayout/WorkspaceLayout.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceLayout/WorkspaceLayout.tsx)
- [apps/desktop/src/renderer/stores/sidebar-state.ts](apps/desktop/src/renderer/stores/sidebar-state.ts)
- [apps/desktop/src/renderer/stores/tabs/actions/move-pane.test.ts](apps/desktop/src/renderer/stores/tabs/actions/move-pane.test.ts)
- [apps/desktop/src/renderer/stores/tabs/actions/move-pane.ts](apps/desktop/src/renderer/stores/tabs/actions/move-pane.ts)
- [apps/desktop/src/renderer/stores/tabs/store.ts](apps/desktop/src/renderer/stores/tabs/store.ts)
- [apps/desktop/src/renderer/stores/tabs/terminal-callbacks.ts](apps/desktop/src/renderer/stores/tabs/terminal-callbacks.ts)
- [apps/desktop/src/renderer/stores/tabs/types.ts](apps/desktop/src/renderer/stores/tabs/types.ts)
- [apps/desktop/src/renderer/stores/tabs/utils.test.ts](apps/desktop/src/renderer/stores/tabs/utils.test.ts)
- [apps/desktop/src/renderer/stores/tabs/utils.ts](apps/desktop/src/renderer/stores/tabs/utils.ts)
- [apps/desktop/src/renderer/stores/workspace-sidebar-state.ts](apps/desktop/src/renderer/stores/workspace-sidebar-state.ts)
- [apps/desktop/src/shared/tabs-types.ts](apps/desktop/src/shared/tabs-types.ts)
- [packages/host-service/src/trpc/router/git/get-check-job-logs.test.ts](packages/host-service/src/trpc/router/git/get-check-job-logs.test.ts)
- [packages/host-service/src/trpc/router/git/types.ts](packages/host-service/src/trpc/router/git/types.ts)
- [packages/panes/src/core/store/store.test.ts](packages/panes/src/core/store/store.test.ts)
- [packages/panes/src/core/store/store.ts](packages/panes/src/core/store/store.ts)
- [packages/panes/src/core/store/utils/index.ts](packages/panes/src/core/store/utils/index.ts)
- [packages/panes/src/core/store/utils/utils.test.ts](packages/panes/src/core/store/utils/utils.test.ts)
- [packages/panes/src/core/store/utils/utils.ts](packages/panes/src/core/store/utils/utils.ts)
- [packages/panes/src/index.ts](packages/panes/src/index.ts)
- [packages/panes/src/react/components/Workspace/Workspace.tsx](packages/panes/src/react/components/Workspace/Workspace.tsx)
- [packages/panes/src/react/components/Workspace/components/Tab/Tab.tsx](packages/panes/src/react/components/Workspace/components/Tab/Tab.tsx)
- [packages/panes/src/react/components/Workspace/components/Tab/components/Pane/Pane.tsx](packages/panes/src/react/components/Workspace/components/Tab/components/Pane/Pane.tsx)
- [packages/panes/src/react/components/Workspace/components/Tab/components/Pane/components/PaneHeader/PaneHeader.tsx](packages/panes/src/react/components/Workspace/components/Tab/components/Pane/components/PaneHeader/PaneHeader.tsx)
- [packages/panes/src/react/components/Workspace/components/Tab/constants.ts](packages/panes/src/react/components/Workspace/components/Tab/constants.ts)
- [packages/panes/src/react/components/Workspace/components/TabBar/TabBar.tsx](packages/panes/src/react/components/Workspace/components/TabBar/TabBar.tsx)
- [packages/panes/src/react/components/Workspace/components/TabBar/components/TabItem/TabItem.tsx](packages/panes/src/react/components/Workspace/components/TabBar/components/TabItem/TabItem.tsx)
- [packages/panes/src/react/components/Workspace/components/TabBar/components/TabItem/index.ts](packages/panes/src/react/components/Workspace/components/TabBar/components/TabItem/index.ts)
- [packages/panes/src/react/components/Workspace/components/TabBar/utils/index.ts](packages/panes/src/react/components/Workspace/components/TabBar/utils/index.ts)
- [packages/panes/src/react/components/Workspace/components/TabBar/utils/utils.test.ts](packages/panes/src/react/components/Workspace/components/TabBar/utils/utils.test.ts)
- [packages/panes/src/react/components/Workspace/components/TabBar/utils/utils.ts](packages/panes/src/react/components/Workspace/components/TabBar/utils/utils.ts)
- [packages/panes/src/react/index.ts](packages/panes/src/react/index.ts)
- [packages/panes/src/react/types.ts](packages/panes/src/react/types.ts)
- [packages/ui/src/components/ui/resizable.tsx](packages/ui/src/components/ui/resizable.tsx)

</details>



## Purpose and Scope
This page details the implementation of the desktop renderer's multi-pane window layout system, centered around `packages/panes` and the desktop's `useTabsStore`. It covers the tab and pane data models, binary tree mosaic splitting via `react-mosaic-component`, state persistence and sanitization, drag-and-drop mechanics (`react-dnd`), and the pane registry/opener architecture that allows diverse content types (terminals, file viewers, webviews, and comment panes) to coexist inside a single workspace.

Sources: [apps/desktop/src/renderer/stores/tabs/store.ts:1-55](), [apps/desktop/src/renderer/stores/tabs/types.ts:1-48](), [packages/panes/src/react/components/Workspace/Workspace.tsx:1-50]()

---

## 1. Tab & Pane Data Model

The workspace UI is organized into a collection of tabs, where each tab contains its own independent layout tree of panes. 

- **`Tab`**: Extends `BaseTab` to include a renderer-specific binary tree `layout` structure where leaves correspond to pane IDs [apps/desktop/src/renderer/stores/tabs/types.ts:36-38]().
- **`Pane`**: Represents an individual functional unit (such as a terminal, file viewer, or web browser). Each pane holds a `type`, unique `id`, container `tabId`, user-facing `name`, and type-specific state payloads [apps/desktop/src/renderer/stores/tabs/types.ts:1-16]().
- **`WorkspaceState`**: Encapsulates the collection of tabs and the currently active tab ID [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.ts:83-87]().

```mermaid
graph TD
    sub0["Code Entity Space"]
    WS["WorkspaceState<br/>apps/desktop/src/renderer/stores/tabs/types.ts"] --> TB["Tab<br/>apps/desktop/src/renderer/stores/tabs/types.ts"]
    TB --> LN["MosaicNode<string><br/>react-mosaic-component"]
    TB --> PR["Record<string, Pane><br/>apps/desktop/src/renderer/stores/tabs/types.ts"]
    LN --> LE["Leaf (paneId)"]
    PR --> PN["Pane<br/>apps/desktop/src/renderer/stores/tabs/types.ts"]

    Sources: apps/desktop/src/renderer/stores/tabs/types.ts:36-48, apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.ts:83-87
```

Sources: [apps/desktop/src/renderer/stores/tabs/types.ts:1-48](), [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.ts:83-87]()

---

## 2. Mosaic Split Layout & Tree Structure

Panes within a tab are arranged via binary space partitioning provided by `react-mosaic-component`. 

- **`MosaicNode<string>`**: Can be a leaf node (holding a string `paneId`) or a split node (`{ type: "split", direction: "horizontal" | "vertical", first, second, splitPercentage }`) [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.ts:53-64]().
- **Layout Traversal**: Functions like `extractPaneIdsFromLayout` traverse the binary tree left-to-right and top-to-bottom to establish visual navigation orders [apps/desktop/src/renderer/stores/tabs/utils.ts:140-151]().

```mermaid
graph TD
    Title["Mosaic Layout Tree Resolution"]
    TN["Tab.layout<br/>react-mosaic-component"] -->|SplitNode| SN["direction: vertical / horizontal"]
    SN --> F["first: MosaicNode"]
    SN --> S["second: MosaicNode"]
    F -->|Leaf| P1["paneId: pane-1"]
    S -->|SplitNode| SS["direction: horizontal"]
    SS --> P2["paneId: pane-2"]
    SS --> P3["paneId: pane-3"]

    Sources: apps/desktop/src/renderer/stores/tabs/utils.ts:140-151, apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.ts:53-64
```

Sources: [apps/desktop/src/renderer/stores/tabs/utils.ts:140-151](), [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.ts:53-64]()

---

## 3. Panes Store & State Management

State for tabs, panes, active tabs, and history stacks is managed in `useTabsStore`, built on Zustand with persistence and devtools middleware [apps/desktop/src/renderer/stores/tabs/store.ts:191-200]().

- **Actions**: Provides methods such as `addTab`, `removeTab`, `setActiveTab`, `splitPaneVertical`, `splitPaneHorizontal`, `splitPaneAuto`, and `equalizePaneSplits` [apps/desktop/src/renderer/stores/tabs/types.ts:101-185]().
- **Layout Sanitization**: The function `sanitizePaneLayout` validates persisted layout trees at read-time, handling legacy shapes and dropping unreadable nodes to ensure stability [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.ts:126-144]().

```mermaid
sequenceDiagram
    participant UI as WorkspacePage / TabPane
    participant Store as useTabsStore
    participant Sanitizer as sanitizePaneLayout

    UI->>Store: splitPaneVertical(tabId, sourcePaneId)
    Store->>Store: Update binary tree layout via react-mosaic-component updateTree
    Store->>Store: Register new Pane in panes dictionary
    Store-->>UI: Re-render TabView with updated MosaicNode tree
    Note over Store,Sanitizer: On reload, raw storage is passed through sanitizePaneLayout
    Sanitizer->>Sanitizer: Validate version, tabs array, and layoutNodeSchema
    Sanitizer-->>Store: Return healed WorkspaceState
```

Sources: [apps/desktop/src/renderer/stores/tabs/store.ts:191-232](), [apps/desktop/src/renderer/stores/tabs/types.ts:101-185](), [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/schema.ts:126-144]()

---

## 4. Drag-and-Drop, Drag-Pane Store & Tab Interactions

Tab reordering and pane movement across tabs utilize `react-dnd` primitives implemented in `TabItem` and `PaneHeader` [packages/panes/src/react/components/Workspace/components/TabBar/components/TabItem/TabItem.tsx:95-118]().

- **`TAB_DRAG_TYPE`**: Used by `TabItem` to manage tab reordering indices [packages/panes/src/react/components/Workspace/components/TabBar/components/TabItem/TabItem.tsx:29-104]().
- **`PANE_DRAG_TYPE`**: Enables dragging a pane header over tab items to switch tabs or drop panes into target layout contexts [packages/panes/src/react/components/Workspace/components/TabBar/components/TabItem/TabItem.tsx:107-118]().

Sources: [packages/panes/src/react/components/Workspace/components/TabBar/components/TabItem/TabItem.tsx:1-128]()

---

## 5. Pane Registry & Pane Openers

Different content types are decoupled from the core mosaic renderer via the `PaneRegistry` and associated opener hooks [packages/panes/src/react/components/Workspace/Workspace.tsx:84-90]().

- **`PaneRegistry<TData>`**: Maps pane kinds (e.g. `terminal`, `file-viewer`, `webview`) to metadata, configuration flags like `keepAlive`, and lifecycle hooks (`onAfterRemove`) [packages/panes/src/react/components/Workspace/Workspace.tsx:82-89]().
- **Openers**: Specialized hooks like `useWorkspacePaneOpeners` supply programmatic APIs to open or reuse file viewer panes, terminal sessions, and browser targets within the active workspace.

Sources: [packages/panes/src/react/components/Workspace/Workspace.tsx:82-90](), [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useWorkspacePaneOpeners/useWorkspacePaneOpeners.ts:1-1]()

---

