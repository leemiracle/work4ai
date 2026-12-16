<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · extra page Shell, Split Canvas & Navigation · fetched 2026-11-19 -->

# Shell, Split Canvas & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/tooltip-scroll.png](docs/images/tooltip-scroll.png)
- [plugins/web-ui/src/ambient-policy.ts](plugins/web-ui/src/ambient-policy.ts)
- [plugins/web-ui/src/contexts.ts](plugins/web-ui/src/contexts.ts)
- [plugins/web-ui/src/conversations.ts](plugins/web-ui/src/conversations.ts)
- [plugins/web-ui/src/crons.ts](plugins/web-ui/src/crons.ts)
- [plugins/web-ui/src/sessions.ts](plugins/web-ui/src/sessions.ts)
- [plugins/web-ui/src/shell.ts](plugins/web-ui/src/shell.ts)
- [plugins/web-ui/src/split.ts](plugins/web-ui/src/split.ts)
- [plugins/web-ui/src/tooltip.ts](plugins/web-ui/src/tooltip.ts)
- [plugins/web-ui/test/admin-navigation-source.test.ts](plugins/web-ui/test/admin-navigation-source.test.ts)
- [plugins/web-ui/test/chat-elevation.test.ts](plugins/web-ui/test/chat-elevation.test.ts)
- [plugins/web-ui/test/css-vars.test.ts](plugins/web-ui/test/css-vars.test.ts)
- [plugins/web-ui/test/layout-thrash.test.ts](plugins/web-ui/test/layout-thrash.test.ts)
- [plugins/web-ui/test/new-chat-placement.test.ts](plugins/web-ui/test/new-chat-placement.test.ts)
- [plugins/web-ui/test/open-session-view-switch.test.ts](plugins/web-ui/test/open-session-view-switch.test.ts)
- [plugins/web-ui/test/pane-focus.test.ts](plugins/web-ui/test/pane-focus.test.ts)
- [plugins/web-ui/test/session-share-actions.test.ts](plugins/web-ui/test/session-share-actions.test.ts)
- [plugins/web-ui/test/split-canvas-entry.test.ts](plugins/web-ui/test/split-canvas-entry.test.ts)
- [plugins/web-ui/test/split-drop-legitimacy.test.ts](plugins/web-ui/test/split-drop-legitimacy.test.ts)
- [plugins/web-ui/test/split-layout.test.ts](plugins/web-ui/test/split-layout.test.ts)
- [plugins/web-ui/test/split-single-header.test.ts](plugins/web-ui/test/split-single-header.test.ts)
- [plugins/web-ui/test/split-tiles-and-titles.test.ts](plugins/web-ui/test/split-tiles-and-titles.test.ts)
- [plugins/web-ui/test/tab-archive-button.test.ts](plugins/web-ui/test/tab-archive-button.test.ts)
- [plugins/web-ui/test/tab-switch-scroll-snap.test.ts](plugins/web-ui/test/tab-switch-scroll-snap.test.ts)
- [plugins/web-ui/test/tooltip-placement.test.ts](plugins/web-ui/test/tooltip-placement.test.ts)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of the Web UI plugin shell (`plugins/web-ui/src/shell.ts`), the dockview-based split canvas and layout engine (`plugins/web-ui/src/split.ts`, `plugins/web-ui/src/split-layout.ts`), state persistence, navigation routing, deep linking, and the sessions sidebar (`plugins/web-ui/src/sessions.ts`). It outlines how the client bootstraps, handles authentication gates, synchronizes browser state with application views, manages multi-pane conversational interfaces, and maintains layout/CSS invariants.

---

## 1. Shell Boot, Initialization & Auth Gate
The Web UI entry point initializes application themes, configures global event handlers, manages sidebar dimensions, and mounts the root interface container. 

The application monitors authentication state using `setSigninRequiredHandler` [plugins/web-ui/src/shell.ts:131-134](). When an unauthorized request or session expiry occurs, the auth mode is updated and the auth gate component is rendered. The shell boot sequence also coordinates local storage restoration for split layouts before fetching remote session state [plugins/web-ui/test/split-canvas-entry.test.ts:118-124]().

```mermaid
graph TD
  Start[BrowserLoad] --> Theme[applyTheme / watchSystemTheme]
  Theme --> BindAuth[setSigninRequiredHandler]
  BindAuth --> BootFn[boot]
  BootFn --> CheckRestored{restoredCanvasNeedsSessionList?}
  CheckRestored -- No --> MountCanvas[mountRestoredCanvas]
  CheckRestored -- Yes --> FetchList[refreshSessions]
  MountCanvas --> FetchList
  FetchList --> RenderShell[Render Main SPA & Sidebar]

  classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/web-ui/src/shell.ts:107-135](), [plugins/web-ui/test/split-canvas-entry.test.ts:118-124]()*

Sidebar resizing is managed via pointer events (`startSidebarResize`), clamping the width between `SIDEBAR_MIN_W` (200px) and `SIDEBAR_MAX_W` (520px) and persisting user preferences to `localStorage` under `SIDEBAR_W_KEY` [plugins/web-ui/src/shell.ts:160-192]().

*Sources: [plugins/web-ui/src/shell.ts:107-195]()*, [plugins/web-ui/src/split.ts:1-88]()*

---

## 2. Navigation, Routing & Deep Linking
Navigation state in the SPA is synchronized with the browser history via `syncUrlFromState()` [plugins/web-ui/src/shell.ts:144-151]() and `parseDeepLink()` [plugins/web-ui/src/shell.ts:45](). 

The application manages distinct views (`appState.currentView`) including chats, contexts, crons, loops, webhooks, files, deploys, memory, and settings. Deep link paths are constructed using `deepLinkPath(UI_BASE, view, sessionId, scopeId, resourceId)` [plugins/web-ui/src/shell.ts:149]().

```mermaid
graph TD
  URLChange[PopState / Initial Load] --> Parse[parseDeepLink]
  Parse --> SetView[appState.currentView]
  Parse --> SetSession[Open Session / Canvas]
  SetView --> RenderView[Switch View & Render Content]
  RenderView --> UpdateDocTitle[updateDocumentTitle]

  classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/web-ui/src/shell.ts:144-151](), [plugins/web-ui/src/deep-link.ts]() (referenced)*

*Sources: [plugins/web-ui/src/shell.ts:144-151](), [plugins/web-ui/src/sessions.ts:50]()*

---

## 3. Dockview-Based Split Canvas & Pane Architecture
The split canvas subsystem (`plugins/web-ui/src/split.ts`) utilizes `dockview-core` (`createDockview`) to provide multi-pane, tabbed, and split-screen conversational workspaces.

### Key Architectural Classes and Functions
- `buildDock()`: Initializes the dockview instance with custom components (`PaneContent`, `PaneTab`, `GroupActions`, `StripDrop`), theme configurations (`dockview-theme-qm`), and drop constraint checks (`holdTileCap`) [plugins/web-ui/src/split.ts:186-213]().
- `PaneContent`: Implements `IContentRenderer` to manage individual pane lifecycles, mounting a unique `Conversation` instance per pane.
- `PaneTab`: Implements `ITabRenderer` for tab headers, rendering titles, background status chips, and close/archive actions [plugins/web-ui/test/tab-archive-button.test.ts:15-26]().
- `GroupActions`: Renders group-level tools and panel management options in dockview headers.

```mermaid
graph TD
  SubSplit[splitState.active = true] --> BuildDock[buildDock]
  BuildDock --> CreateDV[createDockview]
  CreateDV --> PaneComp[createComponent: PaneContent]
  CreateDV --> TabComp[createTabComponent: PaneTab]
  CreateDV --> HeaderComp[createRightHeaderActionComponent: GroupActions]
  PaneComp --> OwnsConv[Owns Conversation Instance]
  TabComp --> SyncTitle[Syncs Breadcrumb & Title]
  
  classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/web-ui/src/split.ts:186-203](), [plugins/web-ui/test/split-canvas-entry.test.ts:52-67]()*

### Pane Limits and State Persistence
Layout states are serialized and saved locally (`STORE_KEY = "web-ui:split-canvas:v1"`) as well as synced remotely via `putUiState(REMOTE_STATE_KEY, ...)` with debouncing (`pushRemoteSoon`) [plugins/web-ui/src/split.ts:94-160](). Resource ceilings are strictly enforced by `MAX_PANES` and `MAX_TILES` constants to prevent DOM explosion and stack overflows [plugins/web-ui/src/split-layout.ts:39-40](), [plugins/web-ui/test/split-tiles-and-titles.test.ts:27-46]().

*Sources: [plugins/web-ui/src/split.ts:89-184](), [plugins/web-ui/src/split-layout.ts](), [plugins/web-ui/test/split-tiles-and-titles.test.ts:12-46]()*

---

## 4. Sessions Sidebar & Active Conversation Lifecycle
The sessions sidebar (`plugins/web-ui/src/sessions.ts`) maintains the reactive list of conversations (`sessionsState.list`), handles multi-selection (`SessionSelection`), and coordinates session archiving, renaming, and pinning [plugins/web-ui/src/sessions.ts:104-138]().

When a user initiates a new chat (`startNewChat`), the application evaluates whether the split canvas is active (`splitState.active`) [plugins/web-ui/src/sessions.ts:74](). If active, `startNewChatInCanvas()` places the new session into the appropriate tile or tab strip depending on current tile capacities [plugins/web-ui/test/split-canvas-entry.test.ts:21-39]().

```mermaid
graph TD
  UserClick[User Clicks New Chat] --> CheckSplit{splitState.active?}
  CheckSplit -- Yes --> InCanvas[startNewChatInCanvas]
  CheckSplit -- No --> MainChat[Open in Main View]
  InCanvas --> CheckCapacity{Panes >= MAX_PANES?}
  CheckCapacity -- Yes --> AddTab[Add Tab to Active Tile]
  CheckCapacity -- No --> SplitOrAdd[Split Tile or Add Pane]

  classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/web-ui/src/sessions.ts:73-75](), [plugins/web-ui/test/split-canvas-entry.test.ts:21-39]()*

*Sources: [plugins/web-ui/src/sessions.ts:104-196](), [plugins/web-ui/src/split.ts:89-130]()*

---

## 5. CSS and Layout Invariants
The Web UI design system relies on strict CSS variable definitions and layout rules housed in `plugins/web-ui/src/shell.css` and validated by automated test suites (`css-vars.test.ts`, `split-tiles-and-titles.test.ts`).

### Key Invariants
- **Elevation Shadows**: Only explicitly designated components (`.pinned-strip`, active prompt bubbles, and `.composer-wrap`) are permitted to paint `box-shadow` using `var(--chat-surface-shadow)` [plugins/web-ui/test/css-vars.test.ts:35-53]().
- **Scrims**: Modal backdrops dim through `--scrim`, ensuring correct contrast adaptation in dark and light themes [plugins/web-ui/test/css-vars.test.ts:55-80]().
- **Ellipses and Text Wrapping**: Pane titles use `text-overflow: ellipsis; white-space: nowrap;` combined with `min-width: 0;` to prevent layout breaking during tight grid splits [plugins/web-ui/test/split-tiles-and-titles.test.ts:76-82]().
- **Drop Zones**: All canvas drop zones generated in TypeScript have corresponding positioning rules (`.zone-<edge>`) defined in CSS [plugins/web-ui/test/css-vars.test.ts:27-33]().

*Sources: [plugins/web-ui/src/shell.css](), [plugins/web-ui/test/css-vars.test.ts](), [plugins/web-ui/test/split-tiles-and-titles.test.ts]() *

---

