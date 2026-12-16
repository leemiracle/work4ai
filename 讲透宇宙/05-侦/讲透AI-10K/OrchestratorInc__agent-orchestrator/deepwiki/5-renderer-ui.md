<!-- source: DeepWiki mcp.deepwiki.com · repo OrchestratorInc/agent-orchestrator · page 5 Renderer UI · fetched 2026-11-19 -->

# Renderer UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/e2e/resize-clamp.spec.ts](frontend/e2e/resize-clamp.spec.ts)
- [frontend/src/renderer/__tests__/integration/board-empty-states.test.tsx](frontend/src/renderer/__tests__/integration/board-empty-states.test.tsx)
- [frontend/src/renderer/components/SessionsBoard.test.tsx](frontend/src/renderer/components/SessionsBoard.test.tsx)
- [frontend/src/renderer/components/SessionsBoard.tsx](frontend/src/renderer/components/SessionsBoard.tsx)
- [frontend/src/renderer/components/ShellTopbar.test.tsx](frontend/src/renderer/components/ShellTopbar.test.tsx)
- [frontend/src/renderer/components/ShellTopbar.tsx](frontend/src/renderer/components/ShellTopbar.tsx)
- [frontend/src/renderer/components/Sidebar.test.tsx](frontend/src/renderer/components/Sidebar.test.tsx)
- [frontend/src/renderer/components/Sidebar.tsx](frontend/src/renderer/components/Sidebar.tsx)
- [frontend/src/renderer/components/TitlebarNav.linux.test.tsx](frontend/src/renderer/components/TitlebarNav.linux.test.tsx)
- [frontend/src/renderer/components/TitlebarNav.test.tsx](frontend/src/renderer/components/TitlebarNav.test.tsx)
- [frontend/src/renderer/components/TitlebarNav.tsx](frontend/src/renderer/components/TitlebarNav.tsx)
- [frontend/src/renderer/components/TopbarButton.tsx](frontend/src/renderer/components/TopbarButton.tsx)
- [frontend/src/renderer/components/settings/SettingsOptionMenu.tsx](frontend/src/renderer/components/settings/SettingsOptionMenu.tsx)
- [frontend/src/renderer/i18n/renderer-coverage.test.ts](frontend/src/renderer/i18n/renderer-coverage.test.ts)
- [frontend/src/renderer/routes/_shell.tsx](frontend/src/renderer/routes/_shell.tsx)
- [frontend/src/renderer/styles.css](frontend/src/renderer/styles.css)
- [frontend/src/renderer/test/shell-new-session-shortcut.test.tsx](frontend/src/renderer/test/shell-new-session-shortcut.test.tsx)
- [frontend/src/styles/tokens.css](frontend/src/styles/tokens.css)

</details>



The Renderer UI is the React-based graphical interface that constitutes the core user experience of the Orchestrator Inc desktop application. It powers the rich interactions users have with projects, sessions, terminals, and settings. This section provides a high-level overview of the main subsystems within the React renderer: the application shell, session and chat views, settings management, and the design system. Each area is supported by specialized UI components and robust data-fetching and state-management hooks.

The Renderer UI is hosted within Electron's renderer process and communicates with the backend daemon and other services via a typed API client and custom hooks. It is structured into distinct child pages, each focusing on a specific aspect of the UI, enabling modular documentation and clear separation of concerns.

---

## Application Shell & Navigation

At the foundation of the Renderer UI is the Application Shell, defined by the `_shell` route. The shell provides the persistent user interface elements that remain consistent across page transitions, such as:

- **Sidebar**: Manages project and session navigation with drag-and-drop session reordering and grouping, visual status indicators, and context menus.
- **ShellTopbar**: Displays global controls, session actions, notifications, and project-level commands, with platform-specific adaptations (e.g., macOS window-drag regions).
- **TitlebarNav**: On macOS and Linux, integrates window control buttons, sidebar toggle, and navigation arrows into a fixed region near the native window controls.
- **HomePage and Command Palette**: Provide central entry points for task creation and fast keyboard-driven navigation.

Styling is based on a design token system integrated with Tailwind CSS and custom CSS variables for colors, typography, spacing, and elevation. The theme is dynamically switchable between dark and light modes, with smooth transitions handled by view transition strategies.

The shell also integrates global components like daemon status banners, update dialogs, notifications, and the terminal session cache provider, ensuring a seamless user experience.

For more details, see [Application Shell & Navigation](#5.1).

Sources:  
- `frontend/src/renderer/routes/_shell.tsx:1-127`  
- `frontend/src/renderer/components/Sidebar.tsx:1-165`  
- `frontend/src/renderer/components/ShellTopbar.tsx:1-138`  
- `frontend/src/renderer/components/TitlebarNav.tsx:1-163`  
- `frontend/src/renderer/styles.css:1-163`  
- `frontend/src/styles/tokens.css:1-159`  

---

## Sessions Board & Task Creation

The Sessions Board provides a Kanban-style view of active and archived coding sessions within projects. It supports:

- Visual lanes for session statuses such as building, validating, reviewing, ready, and archived.
- Session cards with status chips, cost estimations, agent readiness status, and timeline insights.
- Board adapters to adapt raw data for UI display.
- Task creation flows including `TaskComposer`, `NewTaskDialog`, and `CreateProjectFlow`, facilitating project onboarding and session spawning.
- Session mutations for archiving, restarting, or terminating sessions, with real-time updates reflected on cards.

The board manages local and remote workspace sessions and respects platform conventions for input handling and drag interactions.

For more details, see [Sessions Board & Task Creation](#5.2).

Sources:  
- `frontend/src/renderer/components/SessionsBoard.tsx:1-148`  
- `frontend/src/renderer/components/SessionsBoard.test.tsx:1-180`  

---

## Session View & Chat Workspace

The Session View is the central workspace for interacting with individual coding sessions, particularly orchestrators and workers. Key UI areas:

- **SessionView Layout**: Organizes the main panels including the chat workspace, file explorers, terminals, and inspector tabs.
- **ChatWorkspace**: Contains the chat timeline, message composer, markdown rendering, and interaction controls.
- **Data Flow**: Uses `useConversation` hooks to stream and update chat data dynamically.
- **Turn Settings**: Manage agent turn configurations, model selections, and conversation parameters.

The chat subsystem handles message rendering with rich markdown and syntax highlighting, supporting a conversational interface tailored for AI-driven coding agents.

For more details, see [Session View & Chat Workspace](#5.3).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.3)  

---

## Session Inspector, Files & Diffs

The Inspector pane offers a multi-tabbed detailed view to analyze and navigate session contents:

- Summary, Reviews, Browser, and Files tabs.
- File explorer and tabs for opened files.
- Diffs and review panes for code changes and annotations.
- Support for cloud-based workspace variants, integrating with remote sessions and shared projects.

This UI aids developers in managing code reviews, file browsing, and patch inspection alongside their chat-driven sessions.

For more details, see [Session Inspector, Files & Diffs](#5.4).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.4)  

---

## Terminal UI

Terminals are embedded in the renderer with features including:

- `XtermTerminal` and `TerminalPane` components for interactive shell sessions.
- Terminal pane caching for efficient reuse.
- Attachments to PTY sessions via `useTerminalSession`.
- Customizable themes and keyboard shortcuts.
- Support for resizing and multiple terminal tabs for concurrent shell workflows.

The terminal UI bridges the terminal emulation layer with the agent orchestrator, enabling direct code execution and OS shell interactions.

For more details, see [Terminal UI](#5.5).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.5)  

---

## Settings & Project Configuration

Settings management is provided through modals and forms, supporting:

- Global and project-scoped configurables.
- Harness and agent settings dialogs.
- Model selection combos, editor handoff options.
- Mobile companion app connection flows.
- Integration with persisted settings stores and user preferences.

This area ensures deep customization and environment tuning from within the UI.

For more details, see [Settings & Project Configuration](#5.6).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.6)  

---

## Data Layer: API Client, Queries & Events

The Renderer UI's data layer is based on autogenerated API clients from OpenAPI schemas:

- Typed API clients for backend interaction.
- React Query hooks for managing caching, mutations, and subscriptions.
- Event transport using server-sent events (SSE) for daemon status updates and notifications.
- Workspace and session types with typing comprehensions.

This infrastructure enables real-time, efficient communication between the renderer and the backend daemon while maintaining type safety.

For more details, see [Data Layer: API Client, Queries & Events](#5.7).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.7)  

---

## Internationalization

The UI uses i18n to support multilanguage rendering and testing:

- JSON resource files for all UI strings.
- Key naming conventions aligned to components and routes.
- Coverage tests to ensure full localization.
- Documentation and patterns for adding new languages.

This system ensures the renderer can adapt to different locales and user preferences.

For more details, see [Internationalization](#5.8).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.8)  

---

## Renderer UI Relational Diagram

This diagram maps the key React components and hooks to their user-facing subsystem names.

```mermaid
flowchart TB
	subgraph Renderer_UI
		Shell["_shell Route\nApplication Shell"]
		Sidebar[Sidebar Component\nProject & Session Navigation]
		ShellTopbar[ShellTopbar Component\nGlobal Controls & Session Actions]
		TitlebarNav[TitlebarNav Component\nWindow Controls & Sidebar Toggle]
		SessionsBoard[Kanban SessionsBoard\nSessions & Task View]
		SessionView[SessionView & ChatWorkspace\nSession Interaction & Chat]
		SessionInspector[SessionInspector Tabs\nFiles & Diffs]
		TerminalPane[TerminalPane & XtermTerminal\nShell Terminal UI]
		SettingsDialog[SettingsDialog & Forms\nUser & Project Configuration]
		APIHooks[useWorkspaceQuery, useConversation,\nuseSessionUsageSummaries, etc.]
		DesignTokens[Design Tokens & Tailwind CSS\nStyles & Theming]

		Shell --> Sidebar
		Shell --> ShellTopbar
		Shell --> TitlebarNav
		Shell --> SessionsBoard
		Shell --> SessionView
		Shell --> SessionInspector
		Shell --> TerminalPane
		Shell --> SettingsDialog
		Sidebar --> APIHooks
		SessionsBoard --> APIHooks
		SessionView --> APIHooks
		SettingsDialog --> APIHooks
		TerminalPane --> APIHooks
	end
	subgraph Design_System
		DesignTokens
	end
```

---

## Bridging Natural Language Concepts to Code Entities

**1. Application Shell Mapping**

```mermaid
flowchart LR
	"Natural Language:Application Shell" -->|Routed at| "_shell Route"["frontend/src/renderer/routes/_shell.tsx"]
	"_shell Route" --> "Sidebar Component"["frontend/src/renderer/components/Sidebar.tsx"]
	"_shell Route" --> "ShellTopbar Component"["frontend/src/renderer/components/ShellTopbar.tsx"]
	"_shell Route" --> "TitlebarNav Component"["frontend/src/renderer/components/TitlebarNav.tsx"]
	"_shell Route" --> "SettingsDialog Component"["frontend/src/renderer/components/SettingsDialog.tsx"]
	"Sidebar Component" --> "Sidebar Hooks & UI"["useWorkspaceQuery(), useUiStore()"]
```

**2. Sessions Board & Task Creation**

```mermaid
flowchart LR
	"Sessions Board" --> "SessionsBoard Component"["frontend/src/renderer/components/SessionsBoard.tsx"]
	"SessionsBoard Component" --> "Kanban Board Adapters"["SessionsBoardAdapters.tsx"]
	"Sessions Board" --> "Task Creation Dialogs"["NewTaskDialog.tsx", "CreateProjectFlow.tsx"]
	"SessionsBoard Component" --> "Session Management Hooks"["useSessionUsageSummaries()", "useTerminateSession()"]
```

---

This parent page offers a concise architectural snapshot of the Renderer UI space. Each child page delves into implementation specifics, API contracts, UI components, and interaction details.

For detailed implementation, component code, and testing strategies, browse the respective child pages listed at the top of this section.

---

*End of Renderer UI Section.*

---

