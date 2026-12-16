<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 7 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sim/app/_styles/globals.css](apps/sim/app/_styles/globals.css)
- [apps/sim/app/layout.tsx](apps/sim/app/layout.tsx)
- [apps/sim/app/o/[organizationId]/components/organization-sidebar/components/chats-section/chats-section.tsx](apps/sim/app/o/[organizationId]/components/organization-sidebar/components/chats-section/chats-section.tsx)
- [apps/sim/app/o/[organizationId]/components/organization-sidebar/components/workspaces-section/workspace-list.tsx](apps/sim/app/o/[organizationId]/components/organization-sidebar/components/workspaces-section/workspace-list.tsx)
- [apps/sim/app/o/[organizationId]/components/organization-sidebar/hooks/use-organization-chat-actions.ts](apps/sim/app/o/[organizationId]/components/organization-sidebar/hooks/use-organization-chat-actions.ts)
- [apps/sim/app/o/[organizationId]/components/organization-sidebar/organization-sidebar.tsx](apps/sim/app/o/[organizationId]/components/organization-sidebar/organization-sidebar.tsx)
- [apps/sim/app/workspace/[workspaceId]/components/workspace-chrome/use-sidebar-peek.ts](apps/sim/app/workspace/[workspaceId]/components/workspace-chrome/use-sidebar-peek.ts)
- [apps/sim/app/workspace/[workspaceId]/components/workspace-chrome/workspace-chrome.tsx](apps/sim/app/workspace/[workspaceId]/components/workspace-chrome/workspace-chrome.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/index.ts](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/index.ts)
- [apps/sim/app/workspace/[workspaceId]/layout.tsx](apps/sim/app/workspace/[workspaceId]/layout.tsx)
- [apps/sim/app/workspace/[workspaceId]/settings/components/browser/browser.tsx](apps/sim/app/workspace/[workspaceId]/settings/components/browser/browser.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/chat.test.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/chat.test.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/chat.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/chat.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/components/chat-message/chat-message.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/components/chat-message/chat-message.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/components/index.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/components/index.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/hooks/index.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/hooks/index.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/hooks/use-chat-file-upload.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/hooks/use-chat-file-upload.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/copilot/components/user-input/hooks/index.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/copilot/components/user-input/hooks/index.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/copilot/components/user-input/hooks/use-mention-menu.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/copilot/components/user-input/hooks/use-mention-menu.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/copilot/components/user-input/utils.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/copilot/components/user-input/utils.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/hooks/use-panel-resize.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/hooks/use-panel-resize.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/components/output-panel/output-panel.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/components/output-panel/output-panel.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/hooks/use-output-panel-resize.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/hooks/use-output-panel-resize.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/hooks/use-terminal-resize.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/hooks/use-terminal-resize.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/terminal.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/terminal.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/float/use-float-boundary-sync.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/float/use-float-boundary-sync.ts)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/chat-navigation-link/chat-navigation-link.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/chat-navigation-link/chat-navigation-link.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/collapsed-sidebar-menu/collapsed-sidebar-menu.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/collapsed-sidebar-menu/collapsed-sidebar-menu.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/index.ts](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/index.ts)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/components/command-chrome/command-chrome.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/components/command-chrome/command-chrome.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/components/command-items/command-items.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/components/command-items/command-items.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/components/command-items/index.ts](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/components/command-items/index.ts)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/components/search-groups/index.ts](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/components/search-groups/index.ts)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/components/search-groups/search-groups.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/components/search-groups/search-groups.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/search-modal.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/search-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/utils.test.ts](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/utils.test.ts)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/utils.ts](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/utils.ts)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/sidebar-footer/sidebar-footer.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/sidebar-footer/sidebar-footer.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/sidebar-row-actions.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/sidebar-row-actions.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/context-menu/context-menu.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/context-menu/context-menu.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/folder-item/folder-item.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/folder-item/folder-item.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/workflow-item/workflow-item.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/workflow-item/workflow-item.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workspace-header/workspace-header.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workspace-header/workspace-header.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/hooks/use-chat-selection.ts](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/hooks/use-chat-selection.ts)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/hooks/use-sidebar-resize.ts](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/hooks/use-sidebar-resize.ts)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/sidebar.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/sidebar.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/utils.ts](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/utils.ts)
- [apps/sim/ee/access-control/components/group-detail.test.tsx](apps/sim/ee/access-control/components/group-detail.test.tsx)
- [apps/sim/hooks/queries/allowed-providers.ts](apps/sim/hooks/queries/allowed-providers.ts)
- [apps/sim/hooks/queries/mothership-chats.test.ts](apps/sim/hooks/queries/mothership-chats.test.ts)
- [apps/sim/hooks/queries/mothership-chats.ts](apps/sim/hooks/queries/mothership-chats.ts)
- [apps/sim/hooks/use-drag-resize.ts](apps/sim/hooks/use-drag-resize.ts)
- [apps/sim/stores/chat/store.test.ts](apps/sim/stores/chat/store.test.ts)
- [apps/sim/stores/chat/store.ts](apps/sim/stores/chat/store.ts)
- [apps/sim/stores/constants.ts](apps/sim/stores/constants.ts)
- [apps/sim/stores/modals/search/store.ts](apps/sim/stores/modals/search/store.ts)
- [apps/sim/stores/modals/search/types.ts](apps/sim/stores/modals/search/types.ts)
- [apps/sim/stores/panel/store.ts](apps/sim/stores/panel/store.ts)
- [apps/sim/stores/sidebar/store.test.ts](apps/sim/stores/sidebar/store.test.ts)
- [apps/sim/stores/sidebar/store.ts](apps/sim/stores/sidebar/store.ts)
- [apps/sim/stores/terminal/store.ts](apps/sim/stores/terminal/store.ts)
- [apps/sim/stores/terminal/types.ts](apps/sim/stores/terminal/types.ts)
- [packages/emcn/src/components/row-actions/row-actions.tsx](packages/emcn/src/components/row-actions/row-actions.tsx)

</details>



The User Interface (UI) system in Sim Studio provides the comprehensive web front-end layer enabling users to navigate workspaces, craft and edit AI workflows visually, configure blocks and credentials, and interact with advanced operational features. This page offers a high-level overview of the web UI architecture, its major components, and how these parts work together to deliver a cohesive user experience for building and managing AI agent workflows. For deep technical details, each sub-topic is documented on dedicated child pages linked below.

---

## Component Architecture

Sim Studio’s UI uses React with Next.js, adopting a highly modular and component-driven approach. The core UI regions are nested within the workspace view and the workflow editor page:

- **Sidebar & Chrome**: Handles workspace navigation, collapsible panels, peek cards, folder/workflow hierarchies, and command palettes [apps/sim/app/workspace/[workspaceId]/components/workspace-chrome/workspace-chrome.tsx:1-87](), [apps/sim/stores/sidebar/store.ts:76-135]().
- **Workflow Canvas**: A ReactFlow-powered visual programming area rendering workflow blocks as graph nodes connected by edges, complete with real-time collaborative cursors.
- **Editor Panel**: Displays dynamic configuration for the selected block, including nested sub-block editors and credential selectors.
- **Terminal & Output Panel**: Shows workflow execution logs, runtime status, and debugging information governed by layout boundaries.

```mermaid
graph TD
  WorkspacePage["WorkflowsPage<br/>app/workspace/[workspaceId]/w/page.tsx"]
  WorkflowPage["Workflow Editor View<br/>app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx"]
  WorkspaceChrome["WorkspaceChrome<br/>workspace-chrome.tsx"]
  Sidebar["Sidebar Store<br/>useSidebarStore (stores/sidebar/store.ts)"]
  WorkflowContent["WorkflowContent<br/>ReactFlow Canvas"]
  Panel["Editor Panel<br/>panel.tsx"]
  Terminal["Terminal Panel<br/>terminal.tsx"]

  WorkspacePage -->|"Redirects"| WorkflowPage
  WorkflowPage --> WorkspaceChrome
  WorkspaceChrome --> Sidebar
  WorkspacePage --> WorkflowContent
  WorkflowPage --> Panel
  WorkflowPage --> Terminal
```

Sources: [apps/sim/app/workspace/[workspaceId]/components/workspace-chrome/workspace-chrome.tsx:1-87](), [apps/sim/stores/sidebar/store.ts:76-135](), [apps/sim/stores/constants.ts:55-73]()

---

## State Management Architecture

The UI state is managed through several layered Zustand stores and React context providers to separate concerns and support real-time collaboration and cache synchronization:

- **WorkflowRegistry**: Manages metadata about workflows and supports hydration with backend data. It maintains workflow metadata, loading states, active workflow selection, and handles workspace transitions.
- **WorkflowStore & SubBlockStore**: Hold the concrete blocks, edges, and parameter state currently rendered on the workflow canvas.
- **OperationQueueStore**: Manages optimistic updates, retries, and network-synced queued collaborative operations.
- **GlobalCommandsProvider & WorkspacePermissionsProvider**: Enforce keyboard shortcuts, command routing, permission enforcement, and offline mode states.

Sources: [apps/sim/stores/operation-queue/store.ts:139-153](), [apps/sim/app/workspace/[workspaceId]/providers/global-commands-provider.tsx:125-194](), [apps/sim/app/workspace/[workspaceId]/providers/workspace-permissions-provider.tsx:119-201]()

---

## Natural Language Space to Code Entity Space: Navigation & State Mapping

The following diagram illustrates how user-facing workspace concepts—especially UI navigation, commands, permission systems, and operation queues—map directly to concrete code constructs such as Zustand stores and providers. This mapping helps developers bridge the natural language abstractions users interact with to the exact code entities handling their state and behavior.

```mermaid
graph LR
  NL_Sidebar["Natural Language: Collapsible Sidebar, Navigation, Folders"]
  NL_Commands["Natural Language: Global Commands and Keyboard Shortcuts"]
  NL_Permissions["Natural Language: Workspace Permissions and Offline Mode"]
  NL_Queue["Natural Language: Operation Queue and Collaborative Sync"]

  Code_SidebarStore["Code: useSidebarStore<br/>stores/sidebar/store.ts"]
  Code_GlobalCommands["Code: GlobalCommandsProvider<br/>providers/global-commands-provider.tsx"]
  Code_WorkspacePerms["Code: WorkspacePermissionsProvider<br/>providers/workspace-permissions-provider.tsx"]
  Code_OpQueue["Code: useOperationQueueStore<br/>stores/operation-queue/store.ts"]

  NL_Sidebar --> Code_SidebarStore
  NL_Commands --> Code_GlobalCommands
  NL_Permissions --> Code_WorkspacePerms
  NL_Queue --> Code_OpQueue
```

Sources: [apps/sim/stores/sidebar/store.ts:76-135](), [apps/sim/app/workspace/[workspaceId]/providers/global-commands-provider.tsx:125-194](), [apps/sim/app/workspace/[workspaceId]/providers/workspace-permissions-provider.tsx:119-201](), [apps/sim/stores/operation-queue/store.ts:139-153]()

---

## Natural Language Space to Code Entity Space: Real-time Collaboration Mapping

This diagram connects real-time collaborative features visible in the UI—like socket connections, collaborative cursors, and keyboard shortcut systems—to the underlying React components and utilities managing these features.

```mermaid
graph LR
  NL_Socket["Natural Language: Real-time Socket Connection"]
  NL_Cursors["Natural Language: Collaborative Cursors and Presence Avatars"]
  NL_CommandUtils["Natural Language: Keyboard Shortcuts Registry"]

  Code_SocketProvider["Code: SocketProvider<br/>providers/socket-provider.tsx"]
  Code_Cursors["Code: Cursors Component<br/>w/[workflowId]/components/cursors/cursors.tsx"]
  Code_Avatars["Code: PresenceAvatars Component<br/>w/components/sidebar/components/workflow-list/components/workflow-item/avatars/avatars.tsx"]
  Code_CommandUtils["Code: COMMAND_DEFINITIONS<br/>utils/commands-utils.ts"]

  NL_Socket --> Code_SocketProvider
  NL_Cursors --> Code_Cursors
  NL_Cursors --> Code_Avatars
  NL_CommandUtils --> Code_CommandUtils
```

Sources: [apps/sim/app/workspace/providers/socket-provider.tsx:167-182](), [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/cursors/cursors.tsx:23-89](), [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/workflow-item/avatars/avatars.tsx:29-55](), [apps/sim/app/workspace/[workspaceId]/utils/commands-utils.ts:45-101]()

---

## Core UI Subsystems & Child Pages

The UI is composed of several key subsystems, each responsible for an aspect of the user experience. Detailed implementation and usage are documented in their respective child pages:

- **Workspace Navigation & Sidebar**: The sidebar is the main navigation hub. It includes the workspace switcher, folder hierarchy with drag-and-drop reordering, and a workflow list with selection and context menus. Collapsed sidebar menus provide quick access to chats, tables, files, and more. The `Sidebar` component [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/sidebar.tsx:1-187]() orchestrates these elements, utilizing components like `WorkspaceHeader` [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workspace-header/workspace-header.tsx:1-166]() and `WorkflowList` [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/workflow-item/workflow-item.tsx:1-180](). For details, see [Workspace Navigation & Sidebar](#7.1).

- **Workflow Registry Store**: Manages the global state of workflows in the current workspace, including loading metadata, selecting the active workflow, managing hydration and lifecycle logic, and handling workspace transitions. For details, see [Workflow Registry Store](#7.2).

- **Editor Panel**: The editor panel displays configuration options for the selected workflow block. It renders nested sub-block editors and dynamic input controls for parameters. For details, see [Editor Panel](#7.3).

- **Control Bar & Actions**: Provides workflow-level controls such as Run, Stop, Deploy, and Settings. This bar also surfaces top-level actions available in the current panel context. For details, see [Control Bar & Actions](#7.4).

- **Block Configuration UI**: Responsible for rendering the dynamic parameter input UI, including the `ToolInput` components, credential selectors, and OAuth connection workflows. For details, see [Block Configuration UI](#7.5).

- **Branding, Theming & Design System**: Supports whitelabeling, injecting themes via `generateThemeCSS()` [apps/sim/app/layout.tsx:9](), loading global CSS styles [apps/sim/app/_styles/globals.css:1-35](), and integrating the `@sim/emcn` design system for UI consistency. For details, see [Branding, Theming & Design System](#7.6).

- **Canvas Management**: Integrates ReactFlow for the workflow canvas, handles viewport control, uses the `workflow-renderer` package for block visualization, supports preview rendering, and manages canvas user interactions. For details, see [Canvas Management](#7.7).

- **Context Menus & Interactions**: The UI uses context menus extensively for workflows, folders, and other resources. These support selection capture, permission-aware actions like delete or duplicate, and batch operations on multiple selected items. The `ContextMenu` component [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/context-menu/context-menu.tsx:1-218]() is a key part of this system. For details, see [Context Menus & Interactions](#7.8).

- **Search & Command Modal**: Implements a fuzzy search modal with result grouping, a command palette for action execution, and workflow search/replace functionality. The `SearchModal` component [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/search-modal.tsx:1-183]() is central to this feature. For details, see [Search & Command Modal](#7.9).

- **Settings & Workspace Configuration**: A unified settings catalog encompassing sections such as general, integrations, secrets, custom tools, MCP, API keys, BYOK, subscription management, team settings, SSO, and admin configurations. For details, see [Settings & Workspace Configuration](#7.10).

- **Tables Feature**: Manages workspace database tables, including schema and column editing, CSV import, row-level operations, grid UI rendering, workflow column support, and SQL-like querying capabilities. For details, see [Tables Feature](#7.11).

- **Scheduled Tasks View**: Displays scheduled tasks, enabling toggling, deleting, cron expression rendering, and tracking the next run times. For details, see [Scheduled Tasks View](#7.12).

- **Files & Document Editing**: Provides a file browsing experience within the workspace, including file preview panels and a rich markdown editor using TipTap with extensive paste handling and fidelity preserving features. For details, see [Files & Document Editing](#7.13).

- **Data Enrichments**: Covers the enrichments system including the `EnrichmentConfig` schema, provider cascading, enrichment registry, integration with table columns, and the cascade runner engine. For details, see [Data Enrichments](#7.14).

- **Deployed Chat Interface**: The public chat interface for deployed workflows, covering routes, authentication modes (email/password/OTP), voice, attachments, and embed configuration. The `Chat` component [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/chat.tsx:1-203]() is used for chat interactions. For details, see [Deployed Chat Interface](#7.15).

- **Landing Pages & Marketing Site**: Documents the marketing and landing pages including hero, features, navbar/footer, models and integrations directories, SEO and sitemap files, and internal docs app UI. For details, see [Landing Pages & Marketing Site](#7.16).

- **Organization Surface & Org-Level Search**: Encompasses `/o/[organizationId]` routes, organization sidebar and header, org home composer and chats, org-level knowledge and integrations views, org settings shell and navigation, and cross-org search functionality. For details, see [Organization Surface & Org-Level Search](#7.17).

Sources: [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/sidebar.tsx:1-187](), [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workspace-header/workspace-header.tsx:1-166](), [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/workflow-item/workflow-item.tsx:1-180](), [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/collapsed-sidebar-menu/collapsed-sidebar-menu.tsx:1-190](), [apps/sim/app/layout.tsx:9](), [apps/sim/app/_styles/globals.css:1-35](), [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/context-menu/context-menu.tsx:1-218](), [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/folder-item/folder-item.tsx:1-184](), [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/search-modal/search-modal.tsx:1-183](), [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/chat/chat.tsx:1-203]()

---

This parent page is linked from the main table of contents under section 7 and serves as the hub for all user interface documentation. Please refer to the linked child pages for detailed implementation, user interaction flows, hooks, and component usage.

---

