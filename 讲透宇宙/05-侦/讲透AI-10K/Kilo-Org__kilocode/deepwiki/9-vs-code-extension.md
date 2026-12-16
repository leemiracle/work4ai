<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 9 VS Code Extension · fetched 2026-11-19 -->

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kilo-vscode/src/KiloProvider.ts](packages/kilo-vscode/src/KiloProvider.ts)
- [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts](packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts)
- [packages/kilo-vscode/src/agent-manager/types.ts](packages/kilo-vscode/src/agent-manager/types.ts)
- [packages/kilo-vscode/src/extension.ts](packages/kilo-vscode/src/extension.ts)
- [packages/kilo-vscode/tests/fixtures/session-provider-activity.tsx](packages/kilo-vscode/tests/fixtures/session-provider-activity.tsx)
- [packages/kilo-vscode/tests/fixtures/worktree-finish.tsx](packages/kilo-vscode/tests/fixtures/worktree-finish.tsx)
- [packages/kilo-vscode/tests/unit/agent-manager-arch.test.ts](packages/kilo-vscode/tests/unit/agent-manager-arch.test.ts)
- [packages/kilo-vscode/tests/unit/prompt-send-contract.test.ts](packages/kilo-vscode/tests/unit/prompt-send-contract.test.ts)
- [packages/kilo-vscode/webview-ui/agent-manager/AgentManagerApp.tsx](packages/kilo-vscode/webview-ui/agent-manager/AgentManagerApp.tsx)
- [packages/kilo-vscode/webview-ui/agent-manager/WorktreeItem.tsx](packages/kilo-vscode/webview-ui/agent-manager/WorktreeItem.tsx)
- [packages/kilo-vscode/webview-ui/agent-manager/agent-manager.css](packages/kilo-vscode/webview-ui/agent-manager/agent-manager.css)
- [packages/kilo-vscode/webview-ui/agent-manager/worktree-completion.ts](packages/kilo-vscode/webview-ui/agent-manager/worktree-completion.ts)
- [packages/kilo-vscode/webview-ui/src/App.tsx](packages/kilo-vscode/webview-ui/src/App.tsx)
- [packages/kilo-vscode/webview-ui/src/components/chat/ChatView.tsx](packages/kilo-vscode/webview-ui/src/components/chat/ChatView.tsx)
- [packages/kilo-vscode/webview-ui/src/components/chat/MessageList.tsx](packages/kilo-vscode/webview-ui/src/components/chat/MessageList.tsx)
- [packages/kilo-vscode/webview-ui/src/components/chat/PromptInput.tsx](packages/kilo-vscode/webview-ui/src/components/chat/PromptInput.tsx)
- [packages/kilo-vscode/webview-ui/src/context/session-types.ts](packages/kilo-vscode/webview-ui/src/context/session-types.ts)
- [packages/kilo-vscode/webview-ui/src/context/session.tsx](packages/kilo-vscode/webview-ui/src/context/session.tsx)
- [packages/kilo-vscode/webview-ui/src/styles/chat.css](packages/kilo-vscode/webview-ui/src/styles/chat.css)
- [packages/kilo-vscode/webview-ui/src/types/messages/extension-messages.ts](packages/kilo-vscode/webview-ui/src/types/messages/extension-messages.ts)
- [packages/kilo-vscode/webview-ui/src/types/messages/webview-messages.ts](packages/kilo-vscode/webview-ui/src/types/messages/webview-messages.ts)

</details>



## Purpose and scope

`packages/kilo-vscode` provides Kilo’s VS Code integration. Its architecture pairs an extension-host layer with SolidJS webviews: the host integrates with VS Code and coordinates a shared CLI connection, while the webviews provide chat and workspace-management interfaces. This page maps the major components; the child pages cover implementation details. [packages/kilo-vscode/src/extension.ts:1-18]() [packages/kilo-vscode/webview-ui/src/App.tsx:1-20]()

Sources: [packages/kilo-vscode/src/extension.ts:1-18]() [packages/kilo-vscode/webview-ui/src/App.tsx:1-20]()

## High-Level Architecture

The extension host creates a shared `KiloConnectionService` and connects it to extension-side providers. The sidebar and Agent Manager webviews render separate interfaces; the host and webview layers exchange messages, while `App.tsx` bridges session state into the shared UI `DataProvider`. [packages/kilo-vscode/src/extension.ts:62-107]() [packages/kilo-vscode/src/KiloProvider.ts:1-18]() [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:105-124]() [packages/kilo-vscode/webview-ui/src/App.tsx:1-20]()

**Diagram: Extension components and their connections**

```mermaid
graph TD
  subgraph "VS_Code_Extension_Host"
    activate["activate()"]
    connection["KiloConnectionService"]
    provider["KiloProvider"]
    managerProvider["AgentManagerProvider"]
    activate --> connection
    activate --> provider
    activate --> managerProvider
  end

  subgraph "Webview_UI"
    app["App.tsx"]
    chat["ChatView"]
    managerApp["AgentManagerApp.tsx"]
    app --> chat
  end

  connection --> provider
  connection --> managerProvider
  provider --> app
  managerProvider --> managerApp
```

Sources: [packages/kilo-vscode/src/extension.ts:62-107]() [packages/kilo-vscode/src/KiloProvider.ts:1-18]() [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:105-124]() [packages/kilo-vscode/webview-ui/src/App.tsx:1-20]() [packages/kilo-vscode/webview-ui/agent-manager/AgentManagerApp.tsx:54-70]()

## Natural Language Space to Code Entity Space

A chat prompt and the resulting transcript are handled across the webview and extension layers. `PromptInput` is the prompt UI; `ChatView` composes it with `MessageList`; `SessionProvider` owns session and message state and handles events from the extension. [packages/kilo-vscode/webview-ui/src/components/chat/PromptInput.tsx:1-4]() [packages/kilo-vscode/webview-ui/src/components/chat/ChatView.tsx:17-25]() [packages/kilo-vscode/webview-ui/src/context/session.tsx:1-4]()

**Diagram: Prompt and transcript entities**

```mermaid
graph LR
  subgraph "Natural_Language_Space"
    prompt["User prompt"]
    transcript["Assistant response and transcript"]
    permission["Permission request"]
  end

  subgraph "Code_Entity_Space"
    input["PromptInput.tsx"]
    chatView["ChatView.tsx"]
    messageList["MessageList.tsx"]
    sessionProvider["SessionProvider"]
    kiloProvider["KiloProvider.ts"]
    permissionHandler["handlePermissionResponse"]
  end

  prompt --> input
  input --> chatView
  chatView --> messageList
  messageList --> sessionProvider
  sessionProvider --> kiloProvider
  permission --> permissionHandler
  permissionHandler --> kiloProvider
```

Sources: [packages/kilo-vscode/webview-ui/src/components/chat/PromptInput.tsx:1-4]() [packages/kilo-vscode/webview-ui/src/components/chat/ChatView.tsx:17-25]() [packages/kilo-vscode/webview-ui/src/components/chat/MessageList.tsx:3-7]() [packages/kilo-vscode/webview-ui/src/context/session.tsx:1-4]() [packages/kilo-vscode/src/KiloProvider.ts:133-147]()

## Natural Language Space to Code Entity Space: Workspace tasks

The Agent Manager interface combines project and session navigation with worktree-related operations. Its provider groups worktree, Git, terminal, orchestration, diff, and project state responsibilities; `AgentManagerApp.tsx` composes the panel UI and shares chat components such as `ChatView`. [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:9-45]() [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:105-124]() [packages/kilo-vscode/webview-ui/agent-manager/AgentManagerApp.tsx:54-80]()

**Diagram: Workspace-task concepts and code entities**

```mermaid
graph LR
  subgraph "Natural_Language_Space"
    project["Choose a project"]
    worktree["Work in an isolated worktree"]
    review["Inspect changes"]
    run["Run a task or terminal"]
  end

  subgraph "Code_Entity_Space"
    app["AgentManagerApp.tsx"]
    provider["AgentManagerProvider"]
    registry["ProjectRegistry"]
    worktreeManager["WorktreeManager"]
    gitOps["GitOps"]
    diffController["WorktreeDiffController"]
    terminalManager["SessionTerminalManager"]
    chat["ChatView"]
  end

  project --> app
  app --> registry
  worktree --> app
  app --> provider
  provider --> worktreeManager
  provider --> gitOps
  review --> diffController
  provider --> diffController
  run --> chat
  provider --> terminalManager
```

Sources: [packages/kilo-vscode/webview-ui/agent-manager/AgentManagerApp.tsx:54-80]() [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:9-45]() [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:105-124]()

## 9.1 Extension Architecture and Activation

`activate()` is the extension entry point. Its comments describe activation on startup-finished and URI events, and explain that the backend is started lazily when a webview connects or autocomplete requires it. It creates the shared connection service and initializes extension-wide services, including MCP authentication, browser automation, notebook bridging, and remote status. [packages/kilo-vscode/src/extension.ts:62-107]() [packages/kilo-vscode/src/extension.ts:116-135]()

The extension’s providers divide responsibilities between the main Kilo interface, Agent Manager, and specialized views. For details, see [Extension Architecture and Activation](#9.1). [packages/kilo-vscode/src/extension.ts:4-15]()

Sources: [packages/kilo-vscode/src/extension.ts:4-18]() [packages/kilo-vscode/src/extension.ts:62-107]() [packages/kilo-vscode/src/extension.ts:116-135]()

## 9.2 CLI Backend Connection

`KiloConnectionService` is created once during activation and shared with extension services such as browser automation and the notebook bridge. The extension also listens for connection-state changes and configures telemetry when the backend connects. [packages/kilo-vscode/src/extension.ts:90-107]() [packages/kilo-vscode/src/extension.ts:126-135]()

The provider layer imports backend connection types and groups handlers for permissions, questions, cloud sessions, and other webview-facing actions. For details on backend startup, transport, retries, and request handling, see [CLI Backend Connection](#9.2). [packages/kilo-vscode/src/KiloProvider.ts:16-18]() [packages/kilo-vscode/src/KiloProvider.ts:133-147]()

Sources: [packages/kilo-vscode/src/extension.ts:90-107]() [packages/kilo-vscode/src/extension.ts:126-135]() [packages/kilo-vscode/src/KiloProvider.ts:16-18]() [packages/kilo-vscode/src/KiloProvider.ts:133-147]()

## 9.3 Chat Interface

The webview chat is composed from `App.tsx`, `ChatView`, and `SessionProvider`. `DataBridge` exposes session data through the shared UI data provider, while `ChatView` combines the transcript, prompt input, task header, and permission-related UI. [packages/kilo-vscode/webview-ui/src/App.tsx:1-20]() [packages/kilo-vscode/webview-ui/src/App.tsx:44-61]() [packages/kilo-vscode/webview-ui/src/components/chat/ChatView.tsx:17-25]()

`MessageList` provides a virtualized transcript, and `PromptInput` supplies the prompt controls and integrations such as file mentions and slash commands. For details on transcript rendering, session state, and chat interactions, see [Chat Interface](#9.3). [packages/kilo-vscode/webview-ui/src/components/chat/MessageList.tsx:3-7]() [packages/kilo-vscode/webview-ui/src/components/chat/PromptInput.tsx:1-4]() [packages/kilo-vscode/webview-ui/src/components/chat/PromptInput.tsx:56-69]()

Sources: [packages/kilo-vscode/webview-ui/src/App.tsx:1-20]() [packages/kilo-vscode/webview-ui/src/App.tsx:44-61]() [packages/kilo-vscode/webview-ui/src/components/chat/ChatView.tsx:17-25]() [packages/kilo-vscode/webview-ui/src/components/chat/MessageList.tsx:3-7]() [packages/kilo-vscode/webview-ui/src/components/chat/PromptInput.tsx:1-4]() [packages/kilo-vscode/webview-ui/src/components/chat/PromptInput.tsx:56-69]()

## 9.4 Agent Manager

The Agent Manager is provided by `AgentManagerProvider` and rendered by `AgentManagerApp`. The provider brings together project and worktree state, Git operations, diff control, session terminals, and orchestration; the UI composes project navigation, tabs, chat, history, and worktree dialogs. [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:9-45]() [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:105-124]() [packages/kilo-vscode/webview-ui/agent-manager/AgentManagerApp.tsx:54-80]()

This panel connects agent sessions with project and worktree workflows. For lifecycle, orchestration, diff, PR, and terminal details, see [Agent Manager](#9.4). [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:43-53]()

Sources: [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:9-53]() [packages/kilo-vscode/src/agent-manager/AgentManagerProvider.ts:105-124]() [packages/kilo-vscode/webview-ui/agent-manager/AgentManagerApp.tsx:54-80]()

## 9.5 Autocomplete, Settings, and Marketplace

Autocomplete is registered during activation, while `KiloProvider` imports chat textarea autocomplete and file-ignore support. The extension also includes settings and marketplace providers, alongside services for marketplace notifications and autocomplete. [packages/kilo-vscode/src/extension.ts:10-22]() [packages/kilo-vscode/src/KiloProvider.ts:19-20]() [packages/kilo-vscode/src/KiloProvider.ts:55-56]()

These features complement chat and workspace management with editor assistance and configuration surfaces. For details on autocomplete, settings, model and mode selection, speech-to-text, and marketplace behavior, see [Autocomplete, Settings, and Marketplace](#9.5). [packages/kilo-vscode/src/extension.ts:10-22]()

Sources: [packages/kilo-vscode/src/extension.ts:10-22]() [packages/kilo-vscode/src/KiloProvider.ts:19-20]() [packages/kilo-vscode/src/KiloProvider.ts:55-56]()

---

The child pages provide the implementation-level guide to the extension’s activation and services, backend connection, chat UI, Agent Manager, and editor-facing configuration and autocomplete features.

---

