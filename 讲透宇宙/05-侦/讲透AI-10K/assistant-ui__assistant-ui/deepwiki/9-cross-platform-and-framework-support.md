<!-- source: DeepWiki mcp.deepwiki.com · repo assistant-ui/assistant-ui · page 9 Cross-Platform and Framework Support · fetched 2026-11-19 -->

# Cross-Platform and Framework Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-surface/assistant-ui__core.ts](api-surface/assistant-ui__core.ts)
- [api-surface/assistant-ui__react-a2a.ts](api-surface/assistant-ui__react-a2a.ts)
- [api-surface/assistant-ui__react-ag-ui.ts](api-surface/assistant-ui__react-ag-ui.ts)
- [api-surface/assistant-ui__react-ai-sdk.ts](api-surface/assistant-ui__react-ai-sdk.ts)
- [api-surface/assistant-ui__react-data-stream.ts](api-surface/assistant-ui__react-data-stream.ts)
- [api-surface/assistant-ui__react-google-adk.ts](api-surface/assistant-ui__react-google-adk.ts)
- [api-surface/assistant-ui__react-ink.ts](api-surface/assistant-ui__react-ink.ts)
- [api-surface/assistant-ui__react-langchain.ts](api-surface/assistant-ui__react-langchain.ts)
- [api-surface/assistant-ui__react-langgraph.ts](api-surface/assistant-ui__react-langgraph.ts)
- [api-surface/assistant-ui__react-native.ts](api-surface/assistant-ui__react-native.ts)
- [api-surface/assistant-ui__react.ts](api-surface/assistant-ui__react.ts)
- [apps/docs/content/docs/(reference)/api-reference/utilities/miscellaneous.mdx](apps/docs/content/docs/(reference)/api-reference/utilities/miscellaneous.mdx)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/react/index.ts](packages/core/src/react/index.ts)
- [packages/core/src/react/model-context/define-toolkit.test.ts](packages/core/src/react/model-context/define-toolkit.test.ts)
- [packages/react-ink/src/index.ts](packages/react-ink/src/index.ts)
- [packages/react-native/src/index.ts](packages/react-native/src/index.ts)
- [packages/react/src/index.ts](packages/react/src/index.ts)
- [packages/x-generative-compiler/src/compile.test.ts](packages/x-generative-compiler/src/compile.test.ts)
- [packages/x-generative-compiler/src/compile.ts](packages/x-generative-compiler/src/compile.ts)

</details>



This page provides a high-level overview of how `assistant-ui` extends beyond standard web React environments to support mobile development via React Native, terminal interfaces via React Ink, Vue.js and Svelte applications, and Python-based backends.

The architecture leverages a shared core logic that decouples the UI representation from the underlying runtime and streaming protocols, allowing for a consistent developer experience across diverse platforms.

### System Architecture Overview

The following diagram illustrates how cross-platform packages interact with the core runtime and the framework-agnostic store layer.

**Cross-Platform Integration Flow**
```mermaid
graph TD
    subgraph "Frontend_Frameworks"
        RN["@assistant-ui/react-native"]
        Ink["@assistant-ui/react-ink"]
        Web["@assistant-ui/react"]
        Vue["@assistant-ui/vue"]
        Svelte["@assistant-ui/svelte"]
    end

    subgraph "Core_Entity_Space"
        Runtime["AssistantRuntime"]
        Store["@assistant-ui/store"]
        Tap["@assistant-ui/tap"]
        Core["@assistant-ui/core"]
    end

    subgraph "Backend_Space_Python"
        PyStream["assistant-stream (Py)"]
        RunCtrl["RunController"]
        Trans["assistant-transport-backend"]
    end

    RN -->|"uses"| Core
    Ink -->|"uses"| Core
    Web -->|"uses"| Core
    Vue -->|"bridges"| Store
    Svelte -->|"bridges"| Store
    
    PyStream -->|"AssistantTransport Format"| Core
    RunCtrl --> PyStream
    Trans --> PyStream
```
Sources: [packages/react-native/src/index.ts:93-107](), [packages/react-ink/src/index.ts:88-102](), [api-surface/assistant-ui__core.ts:83-89]()

---

## React Native Support

The `@assistant-ui/react-native` package provides a set of primitives and hooks specifically optimized for mobile environments using Expo and React Native. It utilizes `@assistant-ui/core` for its runtime providers while offering native-compatible components.

Key features include:
- **Native Primitives**: Mobile-specific implementations of `ThreadPrimitive`, `ComposerPrimitive`, `MessagePrimitive`, and `ActionBarPrimitive` [packages/react-native/src/index.ts:125-130]().
- **Shared Providers**: Re-exports `MessageByIndexProvider` and `PartByIndexProvider` from the core React logic to manage state across native component trees [packages/react-native/src/index.ts:146-149]().
- **Mobile Runtimes**: Support for `useLocalRuntime` and `useRemoteThreadListRuntime` in native environments [packages/react-native/src/index.ts:118-122]().

For details, see [React Native Support](#9.1).

---

## Terminal UI (React Ink)

The `@assistant-ui/react-ink` package enables the creation of rich AI chat interfaces directly in the terminal. It utilizes the `Ink` library to render React components as command-line output.

This package provides:
- **Terminal Primitives**: Implementation of `ThreadPrimitive`, `ComposerPrimitive`, `MessagePrimitive`, and `ActionBarPrimitive` for terminal environments [packages/react-ink/src/index.ts:136-141]().
- **Specialized UI**: Terminal-specific components like `DiffView`, `TextInput`, and `LiveChecklist` [packages/react-ink/src/index.ts:153-162]().
- **System Notifications**: Hooks for terminal bells and OSC notifications via `useNotification` [packages/react-ink/src/index.ts:127-133]().

For details, see [Terminal UI (React Ink)](#9.2).

---

## Vue Support (@assistant-ui/vue)

The `@assistant-ui/vue` package bridges the framework-neutral `@assistant-ui/store` into the Vue ecosystem. It uses a headless hooks runtime powered by `@assistant-ui/tap`, which allows the runtime to function without a React renderer.

Key features include:
- **Vue Composables**: Reactive state access via `useAui`, `useAuiState`, and `useAuiEvent`.
- **Headless Primitives**: Components that mirror the React primitive API for Vue templates.
- **Standalone Shim**: A configuration pattern to alias `react` to `@assistant-ui/tap/standalone-shim`, enabling shared logic to run in Vue environments.

For details, see [Vue Support (@assistant-ui/vue)](#9.3).

---

## Svelte Support (@assistant-ui/svelte)

The `@assistant-ui/svelte` package provides Svelte-native integration for `assistant-ui`. Like the Vue support, it leverages the framework-agnostic `@assistant-ui/store` and `@assistant-ui/tap` layers.

Key features include:
- **Svelte Composables**: `provideAui` for context initialization and `useAuiState` for reactive subscriptions.
- **Action-based Primitives**: Svelte actions and components for `threadViewport`, `composerSend`, and `actionBarCopy`.
- **State Integration**: Direct access to `AssistantState` and `AssistantClient` within Svelte's reactive system.

**Svelte Integration Mapping**
```mermaid
graph LR
    subgraph "Svelte_Space"
        SP["provideAui"]
        SS["useAuiState"]
        SM["ThreadMessages (Svelte)"]
    end

    subgraph "AUI_Store_Space"
        AC["AssistantClient"]
        AS["AssistantState"]
        Tap["@assistant-ui/tap"]
    end

    SP --> AC
    SS --> AS
    SM --> Tap
```
Sources: [api-surface/assistant-ui__core.ts:83-89](), [packages/react/src/index.ts:4-18]()

For details, see [Svelte Support (@assistant-ui/svelte)](#9.4).

---

## Python Backend Libraries

The Python ecosystem for `assistant-ui` provides libraries to implement the streaming protocol and manage thread state on the server. This allows Python backends (FastAPI, LangGraph) to communicate seamlessly with any `assistant-ui` frontend.

### Key Python Entities

| Class / Library | Description |
| :--- | :--- |
| `assistant-stream` | Core Python implementation of the `AssistantStreamChunk` protocol. |
| `RunController` | Manages the lifecycle of an AI generation, coordinating text deltas and tool execution. |
| `assistant-transport-backend` | Utilities for handling the transport layer and wire format in Python. |
| `assistant-ui-sync-server-api` | Client SDK for interacting with the assistant-ui sync server. |

For details, see [Python Backend Libraries](#9.5).

---

