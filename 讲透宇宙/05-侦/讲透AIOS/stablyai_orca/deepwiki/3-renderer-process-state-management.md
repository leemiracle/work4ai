<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 3 Renderer Process & State Management · fetched 2026-11-16 -->

# Renderer Process & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/src/tasks/use-mobile-jira-connection-state.test.ts](mobile/src/tasks/use-mobile-jira-connection-state.test.ts)
- [src/main/agent-hooks/managed-agent-hook-registry.ts](src/main/agent-hooks/managed-agent-hook-registry.ts)
- [src/main/agent-hooks/managed-hook-command-env.test-fixture.ts](src/main/agent-hooks/managed-hook-command-env.test-fixture.ts)
- [src/main/agent-hooks/posix-hook-command.ts](src/main/agent-hooks/posix-hook-command.ts)
- [src/main/agent-hooks/remote-hook-service-installers.test.ts](src/main/agent-hooks/remote-hook-service-installers.test.ts)
- [src/main/agent-hooks/remote-managed-hook-installers.ts](src/main/agent-hooks/remote-managed-hook-installers.ts)
- [src/main/agent-hooks/server-retired-pane-new-turn.test.ts](src/main/agent-hooks/server-retired-pane-new-turn.test.ts)
- [src/main/agent-hooks/server.ts](src/main/agent-hooks/server.ts)
- [src/main/amp/agent-status-plugin-source.ts](src/main/amp/agent-status-plugin-source.ts)
- [src/main/amp/hook-service.ts](src/main/amp/hook-service.ts)
- [src/main/amp/managed-plugin-install-status.ts](src/main/amp/managed-plugin-install-status.ts)
- [src/main/antigravity/hook-events.ts](src/main/antigravity/hook-events.ts)
- [src/main/antigravity/hooks-json-bundle.ts](src/main/antigravity/hooks-json-bundle.ts)
- [src/renderer/src/components/right-sidebar/SourceControl.pr-generation-records.test.ts](src/renderer/src/components/right-sidebar/SourceControl.pr-generation-records.test.ts)
- [src/renderer/src/components/right-sidebar/source-control-create-pr-intent-flow.test.ts](src/renderer/src/components/right-sidebar/source-control-create-pr-intent-flow.test.ts)
- [src/renderer/src/components/right-sidebar/source-control-primary-action.create-pr-intent.test.ts](src/renderer/src/components/right-sidebar/source-control-primary-action.create-pr-intent.test.ts)
- [src/renderer/src/components/right-sidebar/useCreatePullRequestDialogFields.test.ts](src/renderer/src/components/right-sidebar/useCreatePullRequestDialogFields.test.ts)
- [src/renderer/src/components/right-sidebar/useCreatePullRequestDialogFields.ts](src/renderer/src/components/right-sidebar/useCreatePullRequestDialogFields.ts)
- [src/renderer/src/components/terminal-pane/hibernated-agent-wake-listener.ts](src/renderer/src/components/terminal-pane/hibernated-agent-wake-listener.ts)
- [src/renderer/src/components/terminal-pane/pty-connection-hibernation-wake.test.ts](src/renderer/src/components/terminal-pane/pty-connection-hibernation-wake.test.ts)
- [src/renderer/src/components/terminal-pane/pty-connection/empty-reattach-retire-evidence.ts](src/renderer/src/components/terminal-pane/pty-connection/empty-reattach-retire-evidence.ts)
- [src/renderer/src/components/terminal-pane/pty-connection/pty-exit-hibernate.test.ts](src/renderer/src/components/terminal-pane/pty-connection/pty-exit-hibernate.test.ts)
- [src/renderer/src/components/terminal-pane/sleeping-record-park-exemption.test.ts](src/renderer/src/components/terminal-pane/sleeping-record-park-exemption.test.ts)
- [src/renderer/src/components/terminal-pane/sleeping-record-park-exemption.ts](src/renderer/src/components/terminal-pane/sleeping-record-park-exemption.ts)
- [src/renderer/src/hooks/useIpcEvents.ts](src/renderer/src/hooks/useIpcEvents.ts)
- [src/renderer/src/lib/finished-agent-resume-resurrection.test.ts](src/renderer/src/lib/finished-agent-resume-resurrection.test.ts)
- [src/renderer/src/lib/pi-live-session-no-duplicate-tab.test.ts](src/renderer/src/lib/pi-live-session-no-duplicate-tab.test.ts)
- [src/renderer/src/lib/resume-sleeping-agent-session.test.ts](src/renderer/src/lib/resume-sleeping-agent-session.test.ts)
- [src/renderer/src/lib/resume-sleeping-agent-session.ts](src/renderer/src/lib/resume-sleeping-agent-session.ts)
- [src/renderer/src/lib/sleeping-agent-pane-ownership.test.ts](src/renderer/src/lib/sleeping-agent-pane-ownership.test.ts)
- [src/renderer/src/lib/sleeping-agent-pane-ownership.ts](src/renderer/src/lib/sleeping-agent-pane-ownership.ts)
- [src/renderer/src/lib/wake-sleeping-agents-in-background.test.ts](src/renderer/src/lib/wake-sleeping-agents-in-background.test.ts)
- [src/renderer/src/lib/wake-sleeping-agents-in-background.ts](src/renderer/src/lib/wake-sleeping-agents-in-background.ts)
- [src/renderer/src/lib/wake-sleeping-agents-live-done.test.ts](src/renderer/src/lib/wake-sleeping-agents-live-done.test.ts)
- [src/renderer/src/runtime/agent-resume-host-authority-capability.test.ts](src/renderer/src/runtime/agent-resume-host-authority-capability.test.ts)
- [src/renderer/src/runtime/agent-resume-host-authority-capability.ts](src/renderer/src/runtime/agent-resume-host-authority-capability.ts)
- [src/renderer/src/runtime/remote-agent-session-launch.test.ts](src/renderer/src/runtime/remote-agent-session-launch.test.ts)
- [src/renderer/src/store/index.ts](src/renderer/src/store/index.ts)
- [src/renderer/src/store/slices/agent-status-manual-sleep-capture.test.ts](src/renderer/src/store/slices/agent-status-manual-sleep-capture.test.ts)
- [src/renderer/src/store/slices/agent-status-provider-session.test.ts](src/renderer/src/store/slices/agent-status-provider-session.test.ts)
- [src/renderer/src/store/slices/agent-status-quit-capture.test.ts](src/renderer/src/store/slices/agent-status-quit-capture.test.ts)
- [src/renderer/src/store/slices/agent-status.ts](src/renderer/src/store/slices/agent-status.ts)
- [src/renderer/src/store/slices/diffComments.test.ts](src/renderer/src/store/slices/diffComments.test.ts)
- [src/renderer/src/store/slices/diffComments.ts](src/renderer/src/store/slices/diffComments.ts)
- [src/renderer/src/store/slices/folder-workspace-diff-comments.test.ts](src/renderer/src/store/slices/folder-workspace-diff-comments.test.ts)
- [src/renderer/src/store/slices/pull-request-generation-state.ts](src/renderer/src/store/slices/pull-request-generation-state.ts)
- [src/renderer/src/store/slices/pull-request-generation.ts](src/renderer/src/store/slices/pull-request-generation.ts)
- [src/renderer/src/store/slices/store-test-helpers.ts](src/renderer/src/store/slices/store-test-helpers.ts)
- [src/renderer/src/store/slices/terminals-hydration.test.ts](src/renderer/src/store/slices/terminals-hydration.test.ts)
- [src/renderer/src/store/slices/terminals.ts](src/renderer/src/store/slices/terminals.ts)
- [src/renderer/src/store/types.ts](src/renderer/src/store/types.ts)
- [src/shared/agent-hook-listener.ts](src/shared/agent-hook-listener.ts)
- [src/shared/agent-hook-listener/provider-dispatch.ts](src/shared/agent-hook-listener/provider-dispatch.ts)
- [src/shared/agent-hook-listener/provider-event-routing.ts](src/shared/agent-hook-listener/provider-event-routing.ts)
- [src/shared/agent-hook-listener/source-routing.ts](src/shared/agent-hook-listener/source-routing.ts)
- [src/shared/agent-hook-relay.ts](src/shared/agent-hook-relay.ts)
- [src/shared/agent-hook-types.ts](src/shared/agent-hook-types.ts)
- [src/shared/agent-question-answered-intent.ts](src/shared/agent-question-answered-intent.ts)
- [src/shared/agent-session-resume.test.ts](src/shared/agent-session-resume.test.ts)
- [src/shared/agent-session-resume.ts](src/shared/agent-session-resume.ts)
- [src/shared/claude-subagent-roster.test.ts](src/shared/claude-subagent-roster.test.ts)
- [src/shared/claude-subagent-roster.ts](src/shared/claude-subagent-roster.ts)
- [src/shared/claude-subagent-row-lifecycle.test.ts](src/shared/claude-subagent-row-lifecycle.test.ts)
- [src/shared/source-control-create-review-intent.ts](src/shared/source-control-create-review-intent.ts)
- [src/shared/workspace-session-schema.sleeping-agent.test.ts](src/shared/workspace-session-schema.sleeping-agent.test.ts)
- [src/shared/workspace-session-sleeping-agents.ts](src/shared/workspace-session-sleeping-agents.ts)
- [tests/e2e/completed-worker-retirement-resume.unit.test.ts](tests/e2e/completed-worker-retirement-resume.unit.test.ts)
- [tests/e2e/finished-agent-ghost-resume.spec.ts](tests/e2e/finished-agent-ghost-resume.spec.ts)

</details>



The Renderer process is a React-based single-page application (SPA) that serves as the primary user interface for Orca. It manages a broad and complex state, including persistent user settings, ephemeral UI aspects such as sidebar widths, and deeply nested session data like terminal layouts, editor tabs, and browser sessions.

To facilitate reactivity and performance, the Renderer uses **Zustand** as a centralized state container [src/renderer/src/store/index.ts:78-137](). It also maintains a robust IPC synchronization loop to ensure that state changes made in the Renderer are durably persisted to disk by the Main process and synchronized across connected clients.

Sources: [src/renderer/src/store/index.ts:78-137]()

---

## App Shell & Layout

The root of the Renderer UI begins by mounting the top-level `App` component. This component orchestrates the main user interface structure and dynamically controls the rendering and visibility of core UI regions based on application state.

The primary regions of the app shell are:

- **Sidebar**: Provides navigation for repositories and worktrees.
- **Terminal/Editor Area**: A unified tab system hosting PTY terminals, Monaco editors, and integrated browser workspace panels.
- **Right Sidebar**: Contains utility panels such as File Explorer, Search, Source Control, Checks, and Workspace Ports.
- **Landing & Settings**: Specialized views shown when no worktree is selected or for user configuration.

The layout adapts dynamically using specialized hooks and store subscriptions. Styling extensively leverages CSS variables for flexible theming and platform adaptation, particularly for handling window controls on different OSs.

### App Shell to Code Entity Mapping

```mermaid
graph TD
    subgraph "React Renderer ("src/renderer/src/App.tsx")"
        App["App"] --> AppWorkspaceShell["AppWorkspaceShell"]
        App --> AppRootSurfaces["AppRootSurfaces"]
        App --> AppBackgroundServices["AppBackgroundServices"]

        App -- "useAppStartupHydration" --> Hydrate["Hydration Logic"]
        App -- "useRuntimeGraphSync" --> Sync["Runtime Graph Sync"]
    end

    subgraph "Zustand Store ("src/renderer/src/store/index.ts")"
        useAppStore["useAppStore"] --> createRepoSlice["createRepoSlice"]
        useAppStore --> createWorktreeSlice["createWorktreeSlice"]
        useAppStore --> createTerminalSlice["createTerminalSlice"]
        useAppStore --> createUISlice["createUISlice"]
    end

    App -.-> useAppStore
    AppWorkspaceShell -.-> useAppStore
```
Sources: [src/renderer/src/store/index.ts:78-137](), [src/renderer/src/store/slices/terminals.ts:26-91]()

---

## State Hydration, Persistence & IPC Sync Loop

On startup, the Renderer populates its Zustand store using coordinated hydration steps to restore critical state components. 

1. **Core Domain Hydration**: Repository and worktree metadata are asynchronously fetched from the Main process via IPC, ensuring the Renderer loads the latest persisted data.
2. **UI State Restoration**: Persistent UI preferences—such as sidebar dimensions, panel selections, and theme settings—are restored and validated.
3. **IPC & Runtime Graph Synchronization**: Renderer state changes are backed by debounced synchronization mechanisms. The UI writer hook ensures that updates to UI states are sent to the Main process `Store`, while the runtime graph loop coordinates terminal layout projections and mobile sync keys.

### IPC State Sync & Runtime Graph Flow

```mermaid
sequenceDiagram
    participant useAppStore as "useAppStore"
    participant usePersistedUIWriter as "usePersistedUIWriter"
    participant scheduleRuntimeGraphSync as "scheduleRuntimeGraphSync"
    participant Preload as "Preload_API"
    participant MainStore as "Main_Persistence_Store"

    Note over useAppStore: "User mutates UI or Worktree state"
    useAppStore->>usePersistedUIWriter: "State change detected"
    usePersistedUIWriter->>Preload: "window.api.ui.set(patch)"
    Preload->>MainStore: "IPC ui:set"
    Note over MainStore: "Atomic write to orca-data.json"
    
    useAppStore->>scheduleRuntimeGraphSync: "Terminal/layout mutation"
    scheduleRuntimeGraphSync->>Preload: "syncRuntimeGraph() IPC bridge"
```
Sources: [src/renderer/src/store/index.ts:78-137](), [src/renderer/src/hooks/useIpcEvents.ts:5-7]()

---

## Global Keybindings & Focus Management

Responsiveness and accessibility are maintained through a structured system of hooks and event listeners:

- **IPC Event Subscriptions**: Installs the bridge for the application lifetime via `useIpcEvents` [src/renderer/src/hooks/useIpcEvents.ts:5-7]().
- **Global Keybindings**: Manages app-wide shortcuts while respecting focus context in terminals and editors.
- **Window Visibility**: Handles state adjustments when the application window gains or loses focus.
- **Appearance Sync**: Synchronizes light/dark mode and system fonts to the DOM.

Sources: [src/renderer/src/hooks/useIpcEvents.ts:5-7]()

---

## Child Pages

This page provides a high-level view of the Renderer process structure and state management. For in-tech depth, refer to the child pages:

- **[Zustand Store Architecture](#3.1)** — Slice composition across `AppState`, cross-slice cascades on deletion, session hydration/validation, selectors, runtime status slice.
- **[Worktree Lifecycle in the Renderer](#3.2)** — Worktree lifecycle: creation composer, switching context, metadata editing, deletion cascades, archiving, sleeping/resume, renderer↔main reconciliation.
- **[Internationalization & Localization](#3.3)** — i18n catalogs (en/zh/ko/ja/es/fr/pt), translate helper usage, locale key override scripts, localization coverage/mistranslation test gates.

Sources: [src/renderer/src/store/index.ts:78-137](), [src/renderer/src/store/slices/terminals.ts:26-91]()

---

