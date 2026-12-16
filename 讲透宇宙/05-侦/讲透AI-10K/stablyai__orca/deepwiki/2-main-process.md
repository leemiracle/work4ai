<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 2 Main Process · fetched 2026-11-19 -->

# Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/browser/guest-lifecycle/popups/browser-popup-new-tab-intent.ts](src/main/browser/guest-lifecycle/popups/browser-popup-new-tab-intent.ts)
- [src/main/browser/routing/guest-authority/browser-route-guest-popups.ts](src/main/browser/routing/guest-authority/browser-route-guest-popups.ts)
- [src/main/browser/routing/guest-authority/browser-route-webcontents-registry-dependencies.ts](src/main/browser/routing/guest-authority/browser-route-webcontents-registry-dependencies.ts)
- [src/main/browser/routing/guest-authority/browser-route-webcontents-registry.ts](src/main/browser/routing/guest-authority/browser-route-webcontents-registry.ts)
- [src/main/browser/routing/sessions/browser-route-session-runtime.ts](src/main/browser/routing/sessions/browser-route-session-runtime.ts)
- [src/main/ipc/workspace-space/workspace-space-window.ts](src/main/ipc/workspace-space/workspace-space-window.ts)
- [src/main/runtime/client/events/runtime-notifier-contract.ts](src/main/runtime/client/events/runtime-notifier-contract.ts)
- [src/main/runtime/rpc/core.ts](src/main/runtime/rpc/core.ts)
- [src/main/runtime/rpc/dispatcher.ts](src/main/runtime/rpc/dispatcher.ts)
- [src/main/startup/main-process-ready-runtime.ts](src/main/startup/main-process-ready-runtime.ts)
- [src/main/window/runtime-window-lifecycle-terminal-reveal.test.ts](src/main/window/runtime-window-lifecycle-terminal-reveal.test.ts)
- [src/main/window/runtime-window-lifecycle.ts](src/main/window/runtime-window-lifecycle.ts)
- [src/preload/api/window-ui/ui-bridge-terminal-and-session-tabs.ts](src/preload/api/window-ui/ui-bridge-terminal-and-session-tabs.ts)
- [src/preload/api/window-ui/ui-command-event-api.ts](src/preload/api/window-ui/ui-command-event-api.ts)
- [src/renderer/src/components/LinearIssueMarkdownToolbar.tsx](src/renderer/src/components/LinearIssueMarkdownToolbar.tsx)
- [src/renderer/src/components/browser-pane/agent-cursor/browser-agent-activity-state.ts](src/renderer/src/components/browser-pane/agent-cursor/browser-agent-activity-state.ts)
- [src/renderer/src/components/browser-pane/browser-client-page-retained-elements.ts](src/renderer/src/components/browser-pane/browser-client-page-retained-elements.ts)
- [src/renderer/src/components/native-chat/tools/runs/NativeChatBrowserPageButton.tsx](src/renderer/src/components/native-chat/tools/runs/NativeChatBrowserPageButton.tsx)
- [src/renderer/src/components/sidebar/workspace-card/controller/use-worktree-card-lifecycle-effects.ts](src/renderer/src/components/sidebar/workspace-card/controller/use-worktree-card-lifecycle-effects.ts)
- [src/renderer/src/components/sidebar/worktree-list/navigation/use-keyboard.ts](src/renderer/src/components/sidebar/worktree-list/navigation/use-keyboard.ts)
- [src/renderer/src/components/sidebar/worktree-list/navigation/use-selection.ts](src/renderer/src/components/sidebar/worktree-list/navigation/use-selection.ts)
- [src/renderer/src/components/tab-bar/open-tab-selection-routing.ts](src/renderer/src/components/tab-bar/open-tab-selection-routing.ts)
- [src/renderer/src/components/terminal-pane/mounting/terminal-pane-mount-events.ts](src/renderer/src/components/terminal-pane/mounting/terminal-pane-mount-events.ts)
- [src/renderer/src/constants/terminal.ts](src/renderer/src/constants/terminal.ts)
- [src/renderer/src/hooks/ipc-events/app-lifetime-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/app-lifetime-ipc-bridge.ts)
- [src/renderer/src/hooks/ipc-events/browser-state-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/browser-state-ipc-bridge.ts)
- [src/renderer/src/hooks/ipc-events/linear-linked-issue-refresh-targets.ts](src/renderer/src/hooks/ipc-events/linear-linked-issue-refresh-targets.ts)
- [src/renderer/src/hooks/ipc-events/terminal-presentation-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/terminal-presentation-ipc-bridge.ts)
- [src/renderer/src/hooks/ipc-events/terminal-tab-mount-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/terminal-tab-mount-ipc-bridge.ts)
- [src/renderer/src/hooks/ipc-events/terminal-ui-routing-ipc-bridge.ts](src/renderer/src/hooks/ipc-events/terminal-ui-routing-ipc-bridge.ts)
- [src/renderer/src/hooks/use-list-multi-selection.ts](src/renderer/src/hooks/use-list-multi-selection.ts)
- [src/renderer/src/lib/browser/palette/open-client-hosted-link-beside-page.ts](src/renderer/src/lib/browser/palette/open-client-hosted-link-beside-page.ts)
- [src/renderer/src/lib/text-input/focus/editable-focus-preservation.ts](src/renderer/src/lib/text-input/focus/editable-focus-preservation.ts)
- [src/renderer/src/lib/workspace/search/tabs/workspace-tab-palette-activation.ts](src/renderer/src/lib/workspace/search/tabs/workspace-tab-palette-activation.ts)
- [src/renderer/src/lib/workspace/tabs/activate-tab-and-focus-pane.ts](src/renderer/src/lib/workspace/tabs/activate-tab-and-focus-pane.ts)
- [src/renderer/src/runtime/browser/creation/web-runtime-browser-creation.ts](src/renderer/src/runtime/browser/creation/web-runtime-browser-creation.ts)
- [src/renderer/src/store/github/refresh/refresh-sweep-actions.ts](src/renderer/src/store/github/refresh/refresh-sweep-actions.ts)
- [src/shared/browser/client-hosting/browser-client-automation-protocol.ts](src/shared/browser/client-hosting/browser-client-automation-protocol.ts)
- [tests/e2e/sidebar-click-terminal-focus.spec.ts](tests/e2e/sidebar-click-terminal-focus.spec.ts)
- [tests/e2e/worktree-delete-shortcut.spec.ts](tests/e2e/worktree-delete-shortcut.spec.ts)

</details>



The **Main Process** is the backbone of the Orca application. It is responsible for managing the application lifecycle, orchestrating window creation, hosting core services (Git, GitHub, PTY, SSH, and AI Runtime), and persisting user data to disk. It acts as the privileged layer that interacts with the operating system, exposing secure APIs to the renderer process via a structured IPC bridge.

## Application Lifecycle & Startup

The entry point for the main process is `src/main/index.ts` [src/main/index.ts:1-1](). Upon startup, it performs critical environment configuration and initializes various components through sequential readiness gates.

The application follows a standard Electron lifecycle:
1.  **Preflight**: `runMainProcessPreflight` is executed to handle single-instance locks and initial command-line arguments [src/main/index.ts:90-93]().
2.  **IPC Handler Registration**: `registerMainProcessIpcHandlers` sets up communication channels between the main and renderer processes [src/main/index.ts:120-120]().
3.  **Ready**: Once the Electron `app` is ready, `initializeMainProcessReady` opens the main window and initializes ready runtime services like `initializeReadyRuntimeServices()` in `src/main/startup/main-process-ready-runtime.ts` [src/main/startup/main-process-ready-runtime.ts:60-64]().
4.  **Deep Links & File Handling**: The main process registers handlers for `open-url` (for skill share deep links) and `open-file` (for OS-opened markdown files) [src/main/index.ts:97-115]().
5.  **Shutdown**: `installMainProcessQuitHandlers` ensures proper cleanup when the application exits [src/main/index.ts:123-123]().

### Main Process Entity Map

The following diagram maps high-level startup and runtime responsibilities to specific code entities in the main process.

```mermaid
graph TD
    subgraph "Lifecycle Space"
        Entry["src/main/index.ts"] --> Preflight["runMainProcessPreflight"]
        Entry --> IpcBootstrap["registerMainProcessIpcHandlers"]
        Entry --> Ready["initializeMainProcessReady"]
    end

    subgraph "Runtime Initialization Space"
        Ready --> ReadyRuntime["initializeReadyRuntimeServices"]
        ReadyRuntime --> RuntimeService["OrcaRuntimeService"]
        ReadyRuntime --> AccountServices["initializeMainProcessAccountServices"]
        ReadyRuntime --> PluginStartup["initializeMainProcessPlugins"]
        ReadyRuntime --> Automations["initializeMainProcessAutomations"]
    end

    classDef fileNode stroke-dasharray: 5 5
    classDef classNode font-weight:bold

    Preflight:::fileNode IpcBootstrap:::fileNode Ready:::fileNode ReadyRuntime:::fileNode RuntimeService:::classNode AccountServices:::fileNode PluginStartup:::fileNode Automations:::fileNode
```
Sources: [src/main/index.ts:1-174](), [src/main/startup/main-process-ready-runtime.ts:60-76]()

## Window Management & Runtime Interop

Window creation and service attachment are coordinated across startup controllers and window modules. The primary window controller opens the main `BrowserWindow` [src/main/index.ts:31-33](), while Orca-specific logic and IPC services are injected via `attachMainWindowServices` [src/main/window/attach-main-window-services.ts:50-72]().

Key window responsibilities include:
*   **Window Creation**: `createMainWindow` [src/main/window/createMainWindow.ts:60-63]() initializes the `BrowserWindow` with specific dimensions, styling, and `webPreferences` such as sandboxing and preload scripts [src/main/window/createMainWindow.ts:134-143]().
*   **Runtime Window Lifecycle**: `registerRuntimeWindowLifecycle` attaches window references and configures notification senders to push state updates like `worktrees:changed` directly to the renderer [src/main/window/runtime-window-lifecycle.ts:26-47]().
*   **Security & Permissions**: Configures permission request handlers for media access (camera/microphone) and pointer lock, essential for the integrated browser and AI features [src/main/window/attach-main-window-services.ts:132-143]().

Sources: [src/main/window/runtime-window-lifecycle.ts:26-47](), [src/main/window/createMainWindow.ts:60-145](), [src/main/window/attach-main-window-services.ts:50-143]()

## IPC Handler Registration & Dispatch

Orca uses a tiered registration system for IPC handlers to separate global services from window-specific services. Global registration is coordinated via `registerMainProcessIpcHandlers` [src/main/index.ts:122-122](), whereas complex remote procedure calls are processed through `RpcDispatcher` [src/main/runtime/rpc/dispatcher.ts:52-65]().

### RPC Dispatch Architecture

The following diagram bridges natural language request handling to the `RpcDispatcher` and method registry codebase entities.

```mermaid
graph TD
    subgraph "Transport & Request Layer"
        ClientReq["RpcRequest"] --> Dispatcher["RpcDispatcher.dispatch"]
        Dispatcher --> Admit["admitRpcRequest"]
    end

    subgraph "Execution & Streaming Space"
        Admit --> CheckFeature["rpcMethodFeatureWait"]
        CheckFeature --> UnaryInvoke["invokeUnary"]
        Dispatcher --> Streaming["dispatchStreamingObjects"]
        Streaming --> StreamEmitter["createDispatcherStreamingFeatureEmitter"]
    end

    classDef classNode font-weight:bold

    Dispatcher:::classNode Admit:::classNode Streaming:::classNode UnaryInvoke:::classNode
```
Sources: [src/main/runtime/rpc/dispatcher.ts:52-180](), [src/main/runtime/rpc/core.ts:87-102]()

## Core Subsystems

The main process hosts several critical subsystems that provide foundational functionality for the Orca desktop application. Each subsystem is detailed in its respective child page:

- **[IPC API Reference](#2.1)** — Reference for all IPC channels exposed via preload `contextBridge` and the `window.api` surface [src/preload/api-types.ts:69-153]().
- **[Persistence Layer](#2.2)** — `Store` class managing `orca-data.json`, schema migrations, atomic writes, and debounced saves [src/main/persistence.ts:1-6]().
- **[Git & GitHub Integration](#2.3)** — Main-process Git utilities, repository detection, worktree CRUD operations, and the `orca.yaml` hooks system [src/shared/constants.ts:142-152]().
- **[Auto-Updater](#2.4)** — `electron-updater` integration handling update checks, background downloads, and quit-and-install flows [src/main/window/attach-main-window-services.ts:39-39]().
- **[SSH & Remote Connections](#2.5)** — SSH subsystem managing connection lifecycles, provider dispatch for FS, Git, and PTY over remote connections [src/main/ipc/ssh.ts]().
- **[CLI & Runtime RPC](#2.6)** — The `orca` CLI tool and `RuntimeClient`/`RuntimeRpcServer` transport facilitating remote and paired client agent RPC usage [src/main/window/attach-main-window-services.ts:50-53]().
- **[Automations & Orchestration](#2.7)** — `AutomationService` managing scheduled or triggered headless workspaces and multi-agent DAG dispatch [src/main/window/attach-main-window-services.ts:50-70]().
- **[Daemon, Relay, and Provider Abstractions](#2.8)** — Out-of-process daemon/relay model for PTY, FS, and Git providers supporting local, SSH, and remote-runtime selection [src/main/ipc/pty-management.ts]().
- **[Plugin System](#2.9)** — Plugin manifests, capability gates, sandboxed worker/panel execution, marketplace installation, and event bus routing [src/main/window/attach-main-window-services.ts:1-100]().
- **[WSL & Windows Host Integration](#2.10)** — Windows-specific subsystems including WSL distro discovery, guest agent relay transport, move/storage dispositions, and ConPTY handling.

Sources: [src/preload/api-types.ts:69-153](), [src/main/persistence.ts:1-6](), [src/main/window/attach-main-window-services.ts:39-70]()

---

