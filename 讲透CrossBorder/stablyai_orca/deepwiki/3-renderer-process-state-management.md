<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 3 Renderer Process & State Management · fetched 2026-11-17 -->

# Renderer Process & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/src/session/native-chat/input/session-options/use-mobile-structured-agent-options.test-fixture.ts](mobile/src/session/native-chat/input/session-options/use-mobile-structured-agent-options.test-fixture.ts)
- [mobile/src/session/native-chat/input/session-options/use-mobile-structured-agent-options.test.ts](mobile/src/session/native-chat/input/session-options/use-mobile-structured-agent-options.test.ts)
- [src/renderer/src/app-shell/appearance/use-app-theme-paint.ts](src/renderer/src/app-shell/appearance/use-app-theme-paint.ts)
- [src/renderer/src/app-shell/use-document-appearance.ts](src/renderer/src/app-shell/use-document-appearance.ts)
- [src/renderer/src/attention/unread/unread-badge-count-selector.ts](src/renderer/src/attention/unread/unread-badge-count-selector.ts)
- [src/renderer/src/attention/unread/unread-bucket-record-equality.ts](src/renderer/src/attention/unread/unread-bucket-record-equality.ts)
- [src/renderer/src/component-fixtures/FixtureCodeBackdrop.tsx](src/renderer/src/component-fixtures/FixtureCodeBackdrop.tsx)
- [src/renderer/src/component-fixtures/component-fixture-explorer.tsx](src/renderer/src/component-fixtures/component-fixture-explorer.tsx)
- [src/renderer/src/components/agent/AgentLaunchPicker.focus.test.tsx](src/renderer/src/components/agent/AgentLaunchPicker.focus.test.tsx)
- [src/renderer/src/components/agent/AgentLaunchPicker.tsx](src/renderer/src/components/agent/AgentLaunchPicker.tsx)
- [src/renderer/src/components/agent/AgentLaunchPickerMenu.tsx](src/renderer/src/components/agent/AgentLaunchPickerMenu.tsx)
- [src/renderer/src/components/agent/AgentLaunchPickerMenuRow.tsx](src/renderer/src/components/agent/AgentLaunchPickerMenuRow.tsx)
- [src/renderer/src/components/browser-extension-install-dialog.tsx](src/renderer/src/components/browser-extension-install-dialog.tsx)
- [src/renderer/src/components/browser-pane/assemble-chrome/browser-page-toolbar.tsx](src/renderer/src/components/browser-pane/assemble-chrome/browser-page-toolbar.tsx)
- [src/renderer/src/components/browser-pane/browser-client-page-position-driver.ts](src/renderer/src/components/browser-pane/browser-client-page-position-driver.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-registry.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-registry.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-state.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-state.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-visible-attachment.ts](src/renderer/src/components/browser-pane/browser-client-page-visible-attachment.ts)
- [src/renderer/src/components/browser-pane/devtools-dock/use-browser-devtools-dock-bounds.ts](src/renderer/src/components/browser-pane/devtools-dock/use-browser-devtools-dock-bounds.ts)
- [src/renderer/src/components/browser-pane/stream-remote/remote-browser-page-context-menu.tsx](src/renderer/src/components/browser-pane/stream-remote/remote-browser-page-context-menu.tsx)
- [src/renderer/src/components/browser-pane/workspace-doc/doc-preview-overflow-menu.tsx](src/renderer/src/components/browser-pane/workspace-doc/doc-preview-overflow-menu.tsx)
- [src/renderer/src/components/browser-pane/workspace-doc/doc-preview-toolbar.tsx](src/renderer/src/components/browser-pane/workspace-doc/doc-preview-toolbar.tsx)
- [src/renderer/src/components/native-chat/messages/agent-senders/NativeChatAgentMessageSenders.tsx](src/renderer/src/components/native-chat/messages/agent-senders/NativeChatAgentMessageSenders.tsx)
- [src/renderer/src/components/settings/terminal/configuration/TerminalConfigImportModal.tsx](src/renderer/src/components/settings/terminal/configuration/TerminalConfigImportModal.tsx)
- [src/renderer/src/components/sidebar/workspace-actions/context-menu/WorktreeContextMenuView.tsx](src/renderer/src/components/sidebar/workspace-actions/context-menu/WorktreeContextMenuView.tsx)
- [src/renderer/src/components/tab-bar/CopyTabIdMenuItem.tsx](src/renderer/src/components/tab-bar/CopyTabIdMenuItem.tsx)
- [src/renderer/src/components/tab-bar/SortableTabContextMenu.fixture.tsx](src/renderer/src/components/tab-bar/SortableTabContextMenu.fixture.tsx)
- [src/renderer/src/components/terminal-quick-commands/TerminalQuickCommandDialog.test.tsx](src/renderer/src/components/terminal-quick-commands/TerminalQuickCommandDialog.test.tsx)
- [src/renderer/src/components/terminal-search-long-wrapped-line.test.ts](src/renderer/src/components/terminal-search-long-wrapped-line.test.ts)
- [src/renderer/src/components/terminal/terminal-tab-close-running-confirm.test.ts](src/renderer/src/components/terminal/terminal-tab-close-running-confirm.test.ts)
- [src/renderer/src/components/ui/button.tsx](src/renderer/src/components/ui/button.tsx)
- [src/renderer/src/components/ui/context-menu.fixture.tsx](src/renderer/src/components/ui/context-menu.fixture.tsx)
- [src/renderer/src/components/ui/context-menu.tsx](src/renderer/src/components/ui/context-menu.tsx)
- [src/renderer/src/components/ui/dropdown-menu.tsx](src/renderer/src/components/ui/dropdown-menu.tsx)
- [src/renderer/src/components/ui/menu-item.ts](src/renderer/src/components/ui/menu-item.ts)
- [src/renderer/src/components/ui/menu-surface.ts](src/renderer/src/components/ui/menu-surface.ts)
- [src/renderer/src/components/ui/toggle-group.tsx](src/renderer/src/components/ui/toggle-group.tsx)
- [src/renderer/src/hooks/use-split-divider-setting.ts](src/renderer/src/hooks/use-split-divider-setting.ts)
- [src/renderer/src/main.tsx](src/renderer/src/main.tsx)
- [src/renderer/src/popout.tsx](src/renderer/src/popout.tsx)
- [src/renderer/src/space.tsx](src/renderer/src/space.tsx)
- [src/renderer/src/store/slices/worktrees/worktrees-slice-test-harness.ts](src/renderer/src/store/slices/worktrees/worktrees-slice-test-harness.ts)
- [src/renderer/src/web/WebConnect.tsx](src/renderer/src/web/WebConnect.tsx)
- [src/renderer/src/web/main.tsx](src/renderer/src/web/main.tsx)

</details>



The Renderer process is a React-based single-page application (SPA) that serves as the primary user interface for Orca across its desktop window surfaces (`src/renderer/src/main.tsx`), popouts (`src/renderer/src/popout.tsx`), and secondary windows (`src/renderer/src/space.tsx`) [src/renderer/src/main.tsx:71-88](), [src/renderer/src/popout.tsx:97-115](), [src/renderer/src/space.tsx:29-94](). It manages persistent user settings, ephemeral UI states (such as split sizes and layout configurations), and deeply nested session data including PTY terminals, Monaco editors, and browser workspace panels.

State and reactivity are coordinated using **Zustand** as the central state container, backed by an asynchronous IPC synchronization loop that ensures changes made in the Renderer are durably persisted to disk by the Main process.

---

## App Shell & Layout

The root of the Renderer UI mounts specialized window roots depending on the process target. The primary application shell is initialized via `RendererRoot` in `src/renderer/src/main.tsx`, while dedicated tool windows mount `SpaceWindowRoot` (`src/renderer/src/space.tsx`) or `DashboardPopoutRoot` (`src/renderer/src/popout.tsx`).

The primary layout regions managed by the shell include:
- **Sidebar**: Provides navigation for repositories and worktrees.
- **Terminal/Editor Area**: A unified tab system hosting PTY terminals, Monaco editors, and browser workspace panels.
- **Right Sidebar**: Contains utility panels such as the File Explorer, Source Control, Checks, and Workspace Ports.

### App Shell to Code Entity Mapping

```mermaid
graph TD
    RendererRoot["RendererRoot (src/renderer/src/main.tsx)"] --> App["App (src/renderer/src/App.tsx)"]
    SpaceWindowRoot["SpaceWindowRoot (src/renderer/src/space.tsx)"] --> WorkspaceSpacePage["WorkspaceSpacePage"]
    PopoutRoot["PopoutRoot (src/renderer/src/popout.tsx)"] --> DashboardPopoutRoot["DashboardPopoutRoot"]
    
    App -.-> useAppStore["useAppStore (src/renderer/src/store/index.ts)"]
    SpaceWindowRoot -.-> useAppStore
    PopoutRoot -.-> useAppStore
```
Sources: [src/renderer/src/main.tsx:71-88](), [src/renderer/src/space.tsx:29-94](), [src/renderer/src/popout.tsx:97-115]()

---

## State Hydration, Persistence & IPC Sync Loop

On startup, windows synchronize their state models asynchronously from the Main process. For example, popouts seed settings synchronously using `window.api.settings.getSync()` before establishing asynchronous subscriptions via `window.api.settings.onChanged()` [src/renderer/src/popout.tsx:42-50](), [src/renderer/src/popout.tsx:69-82](). Specialized windows like the workspace space manager coordinate window state updates via `window.api.workspaceSpace` IPC channels [src/renderer/src/space.tsx:37-63]().

### IPC State Sync & Window Hydration Flow

```mermaid
sequenceDiagram
    participant WindowRoot as "SpaceWindowRoot (space.tsx)"
    participant Preload as "window.api.workspaceSpace"
    participant MainStore as "Main Process Store"
    participant useAppStore as "useAppStore"

    WindowRoot->>Preload: "api.workspaceSpace.requestWindowState()"
    Preload->>MainStore: "Query persisted workspace state"
    MainStore-->>Preload: "Return window state payload"
    Preload-->>WindowRoot: "onWindowState callback"
    WindowRoot->>useAppStore: "useAppStore.setState(incomingAnalysis)"
```
Sources: [src/renderer/src/space.tsx:37-63](), [src/renderer/src/popout.tsx:69-82]()

---

## Global Keybindings, Appearance & Focus Management

Window behavior, appearance, and keyboard shortcuts are initialized during renderer bootstrap. Global keybinding routers (`installAppKeyboardRouter`) and crash diagnostic hooks (`installRendererCrashDiagnostics`) are established prior to mounting React root elements [src/renderer/src/main.tsx:39-41]().

Document appearance—including fonts, theme resolution, and background opacity—is synchronized reactively via hooks like `useDocumentAppearance` [src/renderer/src/app-shell/use-document-appearance.ts:35-164]() and `useAppThemePaint` [src/renderer/src/space.tsx:34-34]().

Sources: [src/renderer/src/main.tsx:39-41](), [src/renderer/src/app-shell/use-document-appearance.ts:35-164](), [src/renderer/src/space.tsx:29-34]()

---

## Child Pages

This page provides a high-level overview of the Renderer process architecture. For detailed technical specifications, refer to the following child pages:

- [Zustand Store Architecture](#3.1) — Slice composition, cross-slice cascades on deletion, session hydration/validation, selectors, runtime status slice, session-tabs sync loop.
- [Worktree Lifecycle in the Renderer](#3.2) — Worktree lifecycle: creation composer, switching context, metadata editing, deletion cascades, archiving, sleeping/resume, renderer↔main reconciliation.
- [Internationalization & Localization](#3.3) — i18n catalogs (en/zh/ko/ja/es/fr/pt/de/ru/tr), runtime-required catalogs, translate helper usage, locale key override scripts, localization coverage test gates.

Sources: [src/renderer/src/main.tsx:71-88](), [src/renderer/src/store/index.ts:78-137]()

---

