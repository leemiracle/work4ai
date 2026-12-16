<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 5 Terminal System · fetched 2026-11-16 -->

# Terminal System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/src/components/Terminal.tsx](src/renderer/src/components/Terminal.tsx)
- [src/renderer/src/components/TerminalWorktreeSplitSurface.tsx](src/renderer/src/components/TerminalWorktreeSplitSurface.tsx)
- [src/renderer/src/components/native-chat/use-native-chat-toggle-shortcut.test.ts](src/renderer/src/components/native-chat/use-native-chat-toggle-shortcut.test.ts)
- [src/renderer/src/components/sidebar/WorktreeDeveloperMenuReveal.test.tsx](src/renderer/src/components/sidebar/WorktreeDeveloperMenuReveal.test.tsx)
- [src/renderer/src/components/tab-bar/BrowserTab.test.tsx](src/renderer/src/components/tab-bar/BrowserTab.test.tsx)
- [src/renderer/src/components/tab-bar/BrowserTab.tsx](src/renderer/src/components/tab-bar/BrowserTab.tsx)
- [src/renderer/src/components/tab-bar/EditorFileTab.test.tsx](src/renderer/src/components/tab-bar/EditorFileTab.test.tsx)
- [src/renderer/src/components/tab-bar/EditorFileTab.tsx](src/renderer/src/components/tab-bar/EditorFileTab.tsx)
- [src/renderer/src/components/tab-bar/EditorFileTabCloseButton.tsx](src/renderer/src/components/tab-bar/EditorFileTabCloseButton.tsx)
- [src/renderer/src/components/tab-bar/EditorFileTabContextMenu.test.tsx](src/renderer/src/components/tab-bar/EditorFileTabContextMenu.test.tsx)
- [src/renderer/src/components/tab-bar/EditorFileTabContextMenu.tsx](src/renderer/src/components/tab-bar/EditorFileTabContextMenu.tsx)
- [src/renderer/src/components/tab-bar/SortableTab.rename-shortcut.test.tsx](src/renderer/src/components/tab-bar/SortableTab.rename-shortcut.test.tsx)
- [src/renderer/src/components/tab-bar/SortableTab.tsx](src/renderer/src/components/tab-bar/SortableTab.tsx)
- [src/renderer/src/components/tab-bar/SortableTabContextMenu.test.tsx](src/renderer/src/components/tab-bar/SortableTabContextMenu.test.tsx)
- [src/renderer/src/components/tab-bar/SortableTabContextMenu.tsx](src/renderer/src/components/tab-bar/SortableTabContextMenu.tsx)
- [src/renderer/src/components/tab-bar/TabBar.context-menu.test.ts](src/renderer/src/components/tab-bar/TabBar.context-menu.test.ts)
- [src/renderer/src/components/tab-bar/TabBar.tsx](src/renderer/src/components/tab-bar/TabBar.tsx)
- [src/renderer/src/components/tab-bar/TabBar.windows-shell-launch.test.ts](src/renderer/src/components/tab-bar/TabBar.windows-shell-launch.test.ts)
- [src/renderer/src/components/tab-bar/TabBar.windows-shell-remote-runtime.test.ts](src/renderer/src/components/tab-bar/TabBar.windows-shell-remote-runtime.test.ts)
- [src/renderer/src/components/tab-bar/TabBar.windows-shell-ssh-host.test.ts](src/renderer/src/components/tab-bar/TabBar.windows-shell-ssh-host.test.ts)
- [src/renderer/src/components/tab-bar/TabBarCreateEntry.keyboard.test.tsx](src/renderer/src/components/tab-bar/TabBarCreateEntry.keyboard.test.tsx)
- [src/renderer/src/components/tab-bar/TabBarCreateEntry.search.test.tsx](src/renderer/src/components/tab-bar/TabBarCreateEntry.search.test.tsx)
- [src/renderer/src/components/tab-bar/TabBarCreateEntry.tsx](src/renderer/src/components/tab-bar/TabBarCreateEntry.tsx)
- [src/renderer/src/components/tab-bar/TabBarCreateEntryRow.test.tsx](src/renderer/src/components/tab-bar/TabBarCreateEntryRow.test.tsx)
- [src/renderer/src/components/tab-bar/TabBarCreateEntryRow.tsx](src/renderer/src/components/tab-bar/TabBarCreateEntryRow.tsx)
- [src/renderer/src/components/tab-bar/TabWorkspaceLayoutMenuSection.tsx](src/renderer/src/components/tab-bar/TabWorkspaceLayoutMenuSection.tsx)
- [src/renderer/src/components/tab-bar/TerminalTabLeadingIcon.tsx](src/renderer/src/components/tab-bar/TerminalTabLeadingIcon.tsx)
- [src/renderer/src/components/tab-bar/TerminalTabSplitMenuSection.tsx](src/renderer/src/components/tab-bar/TerminalTabSplitMenuSection.tsx)
- [src/renderer/src/components/tab-bar/open-tab-entry-dedupe.ts](src/renderer/src/components/tab-bar/open-tab-entry-dedupe.ts)
- [src/renderer/src/components/tab-bar/tab-agent-types-by-tab-id.test.ts](src/renderer/src/components/tab-bar/tab-agent-types-by-tab-id.test.ts)
- [src/renderer/src/components/tab-bar/tab-agent-types-by-tab-id.ts](src/renderer/src/components/tab-bar/tab-agent-types-by-tab-id.ts)
- [src/renderer/src/components/tab-bar/tab-create-entry-action.test.ts](src/renderer/src/components/tab-bar/tab-create-entry-action.test.ts)
- [src/renderer/src/components/tab-bar/tab-create-entry-classifier.test.ts](src/renderer/src/components/tab-bar/tab-create-entry-classifier.test.ts)
- [src/renderer/src/components/tab-bar/tab-create-entry-classifier.ts](src/renderer/src/components/tab-bar/tab-create-entry-classifier.ts)
- [src/renderer/src/components/tab-bar/tab-create-entry-file-matches.test.ts](src/renderer/src/components/tab-bar/tab-create-entry-file-matches.test.ts)
- [src/renderer/src/components/tab-bar/tab-create-entry-file-matches.ts](src/renderer/src/components/tab-bar/tab-create-entry-file-matches.ts)
- [src/renderer/src/components/tab-bar/tab-create-entry-history-placement.test.ts](src/renderer/src/components/tab-bar/tab-create-entry-history-placement.test.ts)
- [src/renderer/src/components/tab-bar/tab-create-entry-history-placement.ts](src/renderer/src/components/tab-bar/tab-create-entry-history-placement.ts)
- [src/renderer/src/components/tab-bar/tab-create-entry-search-ranking.test.ts](src/renderer/src/components/tab-bar/tab-create-entry-search-ranking.test.ts)
- [src/renderer/src/components/tab-bar/tab-create-entry-url-classification.ts](src/renderer/src/components/tab-bar/tab-create-entry-url-classification.ts)
- [src/renderer/src/components/tab-bar/tab-title-tooltip.test.tsx](src/renderer/src/components/tab-bar/tab-title-tooltip.test.tsx)
- [src/renderer/src/components/tab-bar/tab-width-rules.ts](src/renderer/src/components/tab-bar/tab-width-rules.ts)
- [src/renderer/src/components/tab-bar/windows-shell-menu-visibility.test.ts](src/renderer/src/components/tab-bar/windows-shell-menu-visibility.test.ts)
- [src/renderer/src/components/tab-bar/windows-shell-menu-visibility.ts](src/renderer/src/components/tab-bar/windows-shell-menu-visibility.ts)
- [src/renderer/src/components/tab-group/RetainedPaneHost.test.tsx](src/renderer/src/components/tab-group/RetainedPaneHost.test.tsx)
- [src/renderer/src/components/tab-group/RetainedPaneHost.tsx](src/renderer/src/components/tab-group/RetainedPaneHost.tsx)
- [src/renderer/src/components/tab-group/tab-group-body-geometry.test.ts](src/renderer/src/components/tab-group/tab-group-body-geometry.test.ts)
- [src/renderer/src/components/tab-group/tab-group-body-geometry.ts](src/renderer/src/components/tab-group/tab-group-body-geometry.ts)
- [src/renderer/src/components/terminal-pane/TerminalOverlaySlot.tsx](src/renderer/src/components/terminal-pane/TerminalOverlaySlot.tsx)
- [src/renderer/src/components/terminal-pane/TerminalPaneOverlayLayer.react185.test.tsx](src/renderer/src/components/terminal-pane/TerminalPaneOverlayLayer.react185.test.tsx)
- [src/renderer/src/components/terminal-pane/TerminalPaneOverlayLayer.tsx](src/renderer/src/components/terminal-pane/TerminalPaneOverlayLayer.tsx)
- [src/renderer/src/components/terminal-pane/command-code-done-settle.test.ts](src/renderer/src/components/terminal-pane/command-code-done-settle.test.ts)
- [src/renderer/src/components/terminal-pane/manual-terminal-worktree-park-eligibility.test.ts](src/renderer/src/components/terminal-pane/manual-terminal-worktree-park-eligibility.test.ts)
- [src/renderer/src/components/terminal-pane/manual-terminal-worktree-park-eligibility.ts](src/renderer/src/components/terminal-pane/manual-terminal-worktree-park-eligibility.ts)
- [src/renderer/src/components/terminal-pane/pty-connection/pane-pty-binding.ts](src/renderer/src/components/terminal-pane/pty-connection/pane-pty-binding.ts)
- [src/renderer/src/components/terminal-pane/terminal-cold-park-verdict-loop.test.tsx](src/renderer/src/components/terminal-pane/terminal-cold-park-verdict-loop.test.tsx)
- [src/renderer/src/components/terminal-pane/terminal-cold-park-withheld-tabs.test.ts](src/renderer/src/components/terminal-pane/terminal-cold-park-withheld-tabs.test.ts)
- [src/renderer/src/components/terminal-pane/terminal-hidden-view-parking.test.ts](src/renderer/src/components/terminal-pane/terminal-hidden-view-parking.test.ts)
- [src/renderer/src/components/terminal-pane/terminal-hidden-view-parking.ts](src/renderer/src/components/terminal-pane/terminal-hidden-view-parking.ts)
- [src/renderer/src/components/terminal-pane/terminal-pane-close-identity.test.ts](src/renderer/src/components/terminal-pane/terminal-pane-close-identity.test.ts)
- [src/renderer/src/components/terminal-pane/terminal-pane-close-identity.ts](src/renderer/src/components/terminal-pane/terminal-pane-close-identity.ts)
- [src/renderer/src/components/terminal-pane/terminal-park-verdict-flip-telemetry.test.ts](src/renderer/src/components/terminal-pane/terminal-park-verdict-flip-telemetry.test.ts)
- [src/renderer/src/components/terminal-pane/terminal-park-verdict-flip-telemetry.ts](src/renderer/src/components/terminal-pane/terminal-park-verdict-flip-telemetry.ts)
- [src/renderer/src/components/terminal-pane/terminal-park-verdict-worktree-driver-loop.test.tsx](src/renderer/src/components/terminal-pane/terminal-park-verdict-worktree-driver-loop.test.tsx)
- [src/renderer/src/components/terminal-pane/terminal-parked-tab-watchers.test.ts](src/renderer/src/components/terminal-pane/terminal-parked-tab-watchers.test.ts)
- [src/renderer/src/components/terminal-pane/terminal-parked-tab-watchers.ts](src/renderer/src/components/terminal-pane/terminal-parked-tab-watchers.ts)
- [src/renderer/src/components/terminal-pane/terminal-parked-watcher-reconciliation.test.ts](src/renderer/src/components/terminal-pane/terminal-parked-watcher-reconciliation.test.ts)
- [src/renderer/src/components/terminal-pane/terminal-parked-watcher-registry.ts](src/renderer/src/components/terminal-pane/terminal-parked-watcher-registry.ts)
- [src/renderer/src/components/terminal-pane/terminal-parked-watcher-sole-newborn-exit.test.ts](src/renderer/src/components/terminal-pane/terminal-parked-watcher-sole-newborn-exit.test.ts)
- [src/renderer/src/components/terminal-pane/terminal-retention-churn-pins.test.tsx](src/renderer/src/components/terminal-pane/terminal-retention-churn-pins.test.tsx)
- [src/renderer/src/components/terminal-pane/terminal-tab-activation-order.ts](src/renderer/src/components/terminal-pane/terminal-tab-activation-order.ts)
- [src/renderer/src/components/terminal-pane/terminal-tab-park-candidates.ts](src/renderer/src/components/terminal-pane/terminal-tab-park-candidates.ts)
- [src/renderer/src/components/terminal-pane/use-manual-terminal-worktree-parking.ts](src/renderer/src/components/terminal-pane/use-manual-terminal-worktree-parking.ts)
- [src/renderer/src/components/terminal-pane/use-terminal-park-verdict-pin.ts](src/renderer/src/components/terminal-pane/use-terminal-park-verdict-pin.ts)
- [src/renderer/src/components/terminal-pane/use-terminal-tab-cold-parking.test.ts](src/renderer/src/components/terminal-pane/use-terminal-tab-cold-parking.test.ts)
- [src/renderer/src/components/terminal-pane/use-terminal-tab-cold-parking.ts](src/renderer/src/components/terminal-pane/use-terminal-tab-cold-parking.ts)
- [src/renderer/src/components/terminal/terminal-close-confirm-keyboard-vs-mouse.test.ts](src/renderer/src/components/terminal/terminal-close-confirm-keyboard-vs-mouse.test.ts)
- [src/renderer/src/components/terminal/terminal-provider-snapshot-capability.test.ts](src/renderer/src/components/terminal/terminal-provider-snapshot-capability.test.ts)
- [src/renderer/src/components/terminal/terminal-provider-snapshot-capability.ts](src/renderer/src/components/terminal/terminal-provider-snapshot-capability.ts)
- [src/renderer/src/components/terminal/use-terminal-provider-snapshot-capability.test.tsx](src/renderer/src/components/terminal/use-terminal-provider-snapshot-capability.test.tsx)
- [src/renderer/src/components/terminal/use-terminal-provider-snapshot-capability.ts](src/renderer/src/components/terminal/use-terminal-provider-snapshot-capability.ts)
- [src/renderer/src/components/use-terminal-workspace-projection.ts](src/renderer/src/components/use-terminal-workspace-projection.ts)
- [src/renderer/src/lib/open-tab-occupant-agent.test.ts](src/renderer/src/lib/open-tab-occupant-agent.test.ts)
- [src/renderer/src/lib/open-tab-occupant-agent.ts](src/renderer/src/lib/open-tab-occupant-agent.ts)
- [tests/e2e/helpers/fake-codex-launch-probes.ts](tests/e2e/helpers/fake-codex-launch-probes.ts)
- [tests/e2e/live-background-terminal-mount-authority.spec.ts](tests/e2e/live-background-terminal-mount-authority.spec.ts)
- [tests/e2e/orchestration-worker-terminal-visibility.spec.ts](tests/e2e/orchestration-worker-terminal-visibility.spec.ts)
- [tests/e2e/pty-snapshot-capability-main-stall.spec.ts](tests/e2e/pty-snapshot-capability-main-stall.spec.ts)
- [tests/e2e/tab-rename.spec.ts](tests/e2e/tab-rename.spec.ts)

</details>



The **Terminal System** is Orca’s integrated terminal interface that orchestrates PTY sessions, terminal tabs, and pane layouts within the renderer process [src/renderer/src/components/Terminal.tsx:5-7](). It provides a high-performance environment for managing terminals alongside editor and browser panes, supporting flexible layouts, multi-pane splits, and advanced tab interactions [src/renderer/src/components/tab-bar/TabBar.tsx:14-114]().

At its core, the `Terminal` component serves as the root orchestrator, managing terminal lifecycle, tab state, and pane layout interactions [src/renderer/src/components/Terminal.tsx:5-9](). This component works alongside background rendering layers like `TerminalPaneOverlayLayer` to manage memory, mounting only active or explicitly requested worktree terminals [src/renderer/src/components/terminal-pane/use-terminal-tab-cold-parking.ts:59-78]().

---

## System Orchestration Overview

Orca’s terminal orchestration follows a **worktree-first** strategy. Instead of spawning PTY sessions for all known worktrees immediately, only active worktrees or those requested through background mount events are rendered.

Terminals, editors, and browsers share a **unified tab model** managed via the tabs store and tab components like `SortableTab` and `EditorFileTab` [src/renderer/src/components/tab-bar/SortableTab.tsx:39-77](), [src/renderer/src/components/tab-bar/EditorFileTab.tsx:37-75](). This shared model enables consistent drag-drop, reorder, and pane split functionality across different content types.

### Diagram: Terminal System - Natural Language to Code Entity Mapping

```mermaid
graph TD
  subgraph "Renderer Process"
    Terminal["Terminal.tsx (Root Orchestrator)"]
    TabBar["TabBar.tsx (Tab Strip)"]
    SortableTab["SortableTab.tsx (Terminal Tab)"]
    EditorFileTab["EditorFileTab.tsx (Editor Tab)"]
    BrowserTab["BrowserTab.tsx (Browser Tab)"]
    useTerminalController["useTerminalController.ts (Controller Hook)"]
  end

  subgraph "Store & Shared Layer"
    AppStore["src/renderer/src/store/index.ts (Global Store)"]
    TerminalTabTypes["shared/terminal-tab-types.ts (Tab Contract)"]
  end

  Terminal -->|renders| useTerminalController
  TabBar -->|renders| SortableTab
  TabBar -->|renders| EditorFileTab
  TabBar -->|renders| BrowserTab
  SortableTab -->|reads| AppStore
  EditorFileTab -->|reads| AppStore
  AppStore -->|uses| TerminalTabTypes
```

*Sources:*
[src/renderer/src/components/Terminal.tsx:1-9](),
[src/renderer/src/components/tab-bar/TabBar.tsx:14-114](),
[src/renderer/src/components/tab-bar/SortableTab.tsx:39-77](),
[src/renderer/src/components/tab-bar/EditorFileTab.tsx:37-75](),
[src/renderer/src/components/tab-bar/BrowserTab.tsx:73-107]()

---

## Component Hierarchy and Responsibilities

The terminal system UI comprises several interrelated components forming a hierarchy that supports flexible pane configurations and quick command palettes:

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| `Terminal` | Root orchestrator for worktree activation and global terminal state. | [src/renderer/src/components/Terminal.tsx:1-9]() |
| `TabBar` | Manages tab strips, overflow scrolling, drag-and-scroll handlers, and entry menus. | [src/renderer/src/components/tab-bar/TabBar.tsx:14-114]() |
| `SortableTab` | Individual terminal or AI chat tab row supporting drag-and-drop, rename, and activity badges. | [src/renderer/src/components/tab-bar/SortableTab.tsx:39-77]() |
| `EditorFileTab` | Tab row for file editing views, supporting dirty indicators, diff modes, and renaming. | [src/renderer/src/components/tab-bar/EditorFileTab.tsx:37-75]() |
| `BrowserTab` | Tab row for integrated browser pages, managing live URL descriptors and context actions. | [src/renderer/src/components/tab-bar/BrowserTab.tsx:73-107]() |
| `TabBarCreateEntry` | Omnibox-style search and create modal for opening files, terminals, and agent actions. | [src/renderer/src/components/tab-bar/TabBarCreateEntry.tsx:39-56]() |

*Sources:*
[src/renderer/src/components/Terminal.tsx:1-9](),
[src/renderer/src/components/tab-bar/TabBar.tsx:14-114](),
[src/renderer/src/components/tab-bar/SortableTab.tsx:39-77](),
[src/renderer/src/components/tab-bar/EditorFileTab.tsx:37-75](),
[src/renderer/src/components/tab-bar/BrowserTab.tsx:73-107](),
[src/renderer/src/components/tab-bar/TabBarCreateEntry.tsx:39-56]()

---

## Major Subsystems

Each major subsystem is encapsulated in dedicated modules, documented in detail in child pages.

### 1. PTY Layer & Tab Management
This subsystem establishes PTY sessions via transports and dispatchers. It handles PTY spawning, writing, and data reading workflows, supporting local, SSH, and remote daemon backends. It manages the terminal tab lifecycle, including graceful shutdown per-worktree, remote/daemon adapters, and dead-session reconciliation.
*For details, see [PTY Layer & Tab Management](#5.1).*

### 2. Pane Manager & Terminal Pane Lifecycle
Terminal panes are managed via split and merge primitives, drag reordering, and layout serialization. This layer coordinates xterm.js addons, output scheduling, visibility resume, and recovery workflows across worktree transitions.
*For details, see [Pane Manager & Terminal Pane Lifecycle](#5.2).*

### 3. Terminal Themes & Appearance
The theming system resolves effective color schemes and font styles. It applies terminal CSS, geometry utilities, and supports importing Ghostty and Warp theme definitions.
*For details, see [Terminal Themes & Appearance](#5.3).*

### 4. Agent Completion & Notifications
Orca monitors PTY output and hooks for agent completion patterns. This subsystem manages process inspection queues, notification dispatch, and floating terminal attention UX.
*For details, see [Agent Completion & Notifications](#5.4).*

### 5. Native Chat Interface
For agent-enabled workflows, Orca provides a native chat overlay rendering AI agent conversations as structured messages, supporting message windowing, a composer, tool runs, and interactive question cards.
*For details, see [Native Chat Interface](#5.5).*

### 6. Keyboard, IME & Terminal Links
This subsystem handles custom keyboard shortcut policies, xterm bypass rules, Input Method Editor (IME) composition events, and terminal link detection and routing.
*For details, see [Keyboard, IME & Terminal Links](#5.6).*

---

## Tab Dragging and Layout Interaction

The system supports advanced drag-and-drop interactions using `@dnd-kit/sortable` [src/renderer/src/components/tab-bar/SortableTab.tsx:2-2](), [src/renderer/src/components/tab-bar/EditorFileTab.tsx:2-2](). Tabs maintain stable anchoring while sorting and dropping across pane groups.

### Diagram: Tab Drag Interaction to Layout Update Flow

```mermaid
graph LR
  subgraph "UI Interaction Layer"
    TabBar["TabBar.tsx (Tab Container)"] -- "Pointer Events" --> SortableTab["SortableTab.tsx (Sortable Item)"]
  end

  subgraph "Logic & State Layer"
    SortableTab -- "dnd-kit Hook" --> DndContext["@dnd-kit/sortable useSortable"]
    DndContext -- "State Mutation" --> AppStore["src/renderer/src/store/index.ts"]
  end

  subgraph "Layout Renderer"
    AppStore -- "Re-renders" --> TabBar
  end
```

*Sources:*
[src/renderer/src/components/tab-bar/TabBar.tsx:14-114](),
[src/renderer/src/components/tab-bar/SortableTab.tsx:2-140](),
[src/renderer/src/components/tab-bar/EditorFileTab.tsx:2-88]()

---

**Sources:**
[src/renderer/src/components/Terminal.tsx:1-9](),
[src/renderer/src/components/tab-bar/TabBar.tsx:14-114](),
[src/renderer/src/components/tab-bar/SortableTab.tsx:2-140](),
[src/renderer/src/components/tab-bar/EditorFileTab.tsx:2-88](),
[src/renderer/src/components/tab-bar/BrowserTab.tsx:73-107](),
[src/renderer/src/components/tab-bar/TabBarCreateEntry.tsx:39-56](),
[src/renderer/src/components/terminal-pane/use-terminal-tab-cold-parking.ts:59-78]()

---

