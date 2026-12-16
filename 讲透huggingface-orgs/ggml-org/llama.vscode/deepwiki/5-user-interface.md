<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vscode · page 5 User Interface · fetched 2026-11-18 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-webview-provider.ts](src/llama-webview-provider.ts)
- [ui/src/App.tsx](ui/src/App.tsx)
- [ui/src/styles.css](ui/src/styles.css)

</details>



This page describes the overall architecture of the llama.vscode sidebar panel: how VS Code hosts the webview, how the extension backend and the React frontend communicate, and an overview of the available views. 

As a parent page, this section provides a high-level overview. For deep technical details on specific subsystems, refer to the child pages:
- [Webview Provider](#5.1) — `LlamaWebviewProvider` initialization, message routing, and state persistence.
- [Agent View](#5.2) — The chat and agent interaction interface rendered by `AgentView`.
- [Environment View](#5.3) — Model selection, health indicators, and environment controls rendered by `AddEnvView`.
- [Agent Editor](#5.4) — Agent creation, system instructions, and CRUD lifecycle via `AgentEditor` and `AgentService`.

---

## Overview

The extension's UI lives in a VS Code **sidebar webview panel**. The panel is backed by a single React application bundled into `ui/dist/bundle.js`. The extension host and the React app run in separate JavaScript environments and exchange data exclusively through the VS Code `postMessage` API.

The entry point on the extension side is `LlamaWebviewProvider` [src/llama-webview-provider.ts:12-21](). On the React side, the entry point is the `App` component [ui/src/App.tsx:7-15]().

Sources: [src/llama-webview-provider.ts:12-21](), [ui/src/App.tsx:7-15]()

---

## Physical Layout

**Host layout** — VS Code sidebar panel bridging the extension host and webview sandbox.

```mermaid
flowchart TD
    subgraph VSCode["VS Code Process"]
        VSCodeSidebar["VSCodeSidebar\n(viewType: llama-vscode.webview)"]
    end

    subgraph ExtHost["Extension Host Process"]
        Provider["LlamaWebviewProvider\n(src/llama-webview-provider.ts)"]
        AppClass["Application\n(src/application.ts)"]
    end

    subgraph WebviewEnv["Webview Sandbox"]
        Webview["WebviewView\n(iframe)"]
        HTML["index.html\n(ui/dist/index.html)"]
        React["App\n(ui/src/App.tsx)"]
    end

    VSCodeSidebar --> Provider
    Provider --> AppClass
    Provider -->|"resolveWebviewView"| Webview
    Webview -->|"loads"| HTML
    HTML -->|"bundle.js"| React
```

Sources: [src/llama-webview-provider.ts:12-21](), [src/application.ts:1-10](), [ui/src/App.tsx:7-15]()

The `resolveWebviewView` method sets `enableScripts: true` and restricts `localResourceRoots` to the `ui/dist` directory. It reads `ui/dist/index.html`, rewrites the `bundle.js` source attribute to a webview-safe URI via `webview.asWebviewUri`, and sets the result as the HTML content.

---

## Communication Model

Every interaction between the extension host and the React app is a structured message object with a `command` field. There are two directions:

- **React → Extension host**: `vscode.postMessage({ command, ...payload })`
- **Extension host → React**: `webviewView.webview.postMessage({ command, ...payload })`

The `LlamaWebviewProvider` maintains a map of command handlers [src/llama-webview-provider.ts:22-90]() that dispatch incoming messages to backend services such as `llamaagent`, `chatService`, or `modelService`.

**Communication flow diagram**

```mermaid
sequenceDiagram
    participant React as "App\n(ui/src/App.tsx)"
    participant Provider as "LlamaWebviewProvider\n(src/llama-webview-provider.ts)"
    participant Agent as "LlamaAgent\n(src/llama-agent.ts)"

    Note over React: User triggers action
    React->>Provider: postMessage({ command: "sendText", text: "..." })
    Provider->>Agent: app.llamaAgent.run(message.text)
    
    Note over Agent: Processing execution
    Agent->>Provider: updateLlamaView()
    Provider->>React: webview.postMessage({ command: "updateText", text: "..." })
    Note over React: setDisplayText(message.text)
```

Sources: [src/llama-webview-provider.ts:22-90](), [src/llama-webview-provider.ts:133-138](), [ui/src/App.tsx:75-123]()

---

## View Routing

The React `App` component manages a `view` state variable that determines which top-level component is rendered [ui/src/App.tsx:48-50](). The extension host drives view changes by posting `{ command: 'updateView', text: <viewName> }`. For implementation details, see [Webview Provider](#5.1).

| `view` value | React Component | Target File | Purpose |
|---|---|---|---|
| `"agent"` | `AgentView` | `ui/src/components/AgentView.tsx` | Chat and agent interactions |
| `"agenteditor"` | `AgentEditor` | `ui/src/components/AgentEditor.tsx` | Create or edit custom agents |
| `"airunner"` | `AIRunnerView` | `ui/src/components/AIRunnerView.tsx` | Lightweight AI runner |
| `"addenv"` | `AddEnvView` | `ui/src/components/AddEnvView.tsx` | Model selection and environment setup |

Sources: [ui/src/App.tsx:11-14](), [ui/src/App.tsx:48-50](), [ui/src/App.tsx:206-260]()

**View routing diagram**

```mermaid
flowchart LR
    AppState["App\n(ui/src/App.tsx)"]

    AgentView["AgentView\n(ui/src/components/AgentView.tsx)"]
    AgentEditor["AgentEditor\n(ui/src/components/AgentEditor.tsx)"]
    AIRunnerView["AIRunnerView\n(ui/src/components/AIRunnerView.tsx)"]
    AddEnvView["AddEnvView\n(ui/src/components/AddEnvView.tsx)"]

    AppState -->|"view === 'agent'"| AgentView
    AppState -->|"view === 'agenteditor'"| AgentEditor
    AppState -->|"view === 'airunner'"| AIRunnerView
    AppState -->|"view === 'addenv'"| AddEnvView
```

Sources: [ui/src/App.tsx:48-50](), [ui/src/App.tsx:206-260]()

---

## State Persistence

The `App` component persists its state across webview hide/show cycles using `vscode.getState()` and `vscode.setState()` [ui/src/App.tsx:17-71](). Persisted fields include draft text, active models, selected agents, environment state, and current view tabs.

Sources: [ui/src/App.tsx:17-71]()

---

## Summary of Child Views

- **Webview Provider**: For details on extension-side message handling, registration, and state initialization, see [Webview Provider](#5.1).
- **Agent View**: For details on the chat interface, context chips, file selectors, and message protocol, see [Agent View](#5.2).
- **Environment View**: For details on environment management, health indicators, and model configuration, see [Environment View](#5.3).
- **Agent Editor**: For details on custom agent CRUD operations, system instructions, and tool bindings, see [Agent Editor](#5.4).

Sources: [src/llama-webview-provider.ts:12-90](), [ui/src/App.tsx:1-318]()

---

