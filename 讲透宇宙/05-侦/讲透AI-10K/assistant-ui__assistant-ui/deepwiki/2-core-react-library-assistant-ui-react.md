<!-- source: DeepWiki mcp.deepwiki.com · repo assistant-ui/assistant-ui · page 2 Core React Library (@assistant-ui/react) · fetched 2026-11-19 -->

# Core React Library (@assistant-ui/react)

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



The `@assistant-ui/react` package is the foundational React library within the assistant-ui ecosystem, designed for building scalable, production-ready AI chat experiences. It acts as a bridge connecting the core runtime abstractions and the reactive state management system to React components, offering developers a rich API for composing AI chat UIs with reactivity, primitives, and extensible hook patterns [packages/react/src/index.ts:1-240]().

This page provides a comprehensive overview of the core React package: its main exports, architectural layering, interaction paradigms, and tool systems. Detailed technical coverage is delegated to specialized child pages focusing on state management, primitives, and hooks.

---

## Package Structure and Core Exports

`@assistant-ui/react` re-exports vital modules and types from lower-level packages like `@assistant-ui/store` and `@assistant-ui/core`, extending them with React-specific context providers, hooks, primitives, and adapters.

### Core Export Categories

| Category | Key Symbols | Purpose |
| --- | --- | --- |
| **Reactive State & Context** | `AuiProvider`, `useAui`, `useAuiState`, `useAuiEvent`, `AuiIf` | React context provider and hooks for subscribing to and manipulating Assistant UI state reactively [packages/react/src/index.ts:4-18](). |
| **Runtime Types** | `AssistantRuntime`, `ThreadRuntime`, `ComposerRuntime`, `MessageRuntime`, `AttachmentRuntime` | Type definitions encapsulating AI runtime abstractions for threads, messages, composers, attachments and their states [packages/react/src/index.ts:21-44](). |
| **Adapters & Adapter Providers** | `AttachmentAdapter`, `RealtimeVoiceAdapter`, `FeedbackAdapter`, `SpeechSynthesisAdapter`, `RuntimeAdapterProvider`, `useRuntimeAdapters` | Interfaces and implementations for external adapters, voice/speech capabilities, and runtime coordination [packages/react/src/index.ts:50-93](). |
| **Runtimes (Hooks)** | `useLocalRuntime`, `useExternalStoreRuntime`, `useAssistantTransportRuntime`, `useRemoteThreadListRuntime`, `useCloudThreadListRuntime` | Hooks exposing various runtime implementations to developers for diverse backend and transport scenarios [packages/react/src/index.ts:107-171](). |
| **Tools and Model Context APIs** | `makeAssistantTool`, `useAssistantTool`, `defineToolkit`, `defineMcpToolkit`, `useAssistantInstructions` | APIs to define, register, and consume tools and toolkits, enabling extensible tool-driven AI interactions [packages/react/src/index.ts:186-218](). |
| **Interactables** | `Interactables`, `useAssistantInteractable`, `unstable_useInteractable` | Components and hooks for creating stateful, interactive UI elements within the chat stream [packages/react/src/index.ts:222-232](). |

---

## Architectural Layers and Data Flow

The library's architecture embodies a layered design, separating concerns from low-level runtime logic and reactive state, through primitives, to React hooks and developer application UI.

### Layered Architecture Diagram

```mermaid
graph TD
    subgraph "User Application Layer"
        UA["React App Components"]
    end
    
    subgraph "Primitive Components Layer (@assistant-ui/react)"
        P1["ThreadPrimitive.*"]
        P2["MessagePrimitive.*"]
        P3["ComposerPrimitive.*"]
    end
    
    subgraph "React Hooks Layer"
        H1["useThread() / useMessage() / useComposer()"]
        H2["useAssistantTool() / useAssistantContext()"]
    end
    
    subgraph "Reactive State Layer (@assistant-ui/store)"
        S1["AuiProvider (React Context)"]
        S2["useAuiState() / useAuiEvent()"]
        S3["AssistantClient (Reactive Store)"]
    end
    
    subgraph "Runtime Abstraction Layer (@assistant-ui/core)"
        R1["AssistantRuntime / ThreadRuntime / ComposerRuntime"]
        R2["RuntimeAdapter (e.g. useLocalRuntime)"]
    end
    
    subgraph "Core Runtime Logic"
        C1["RuntimeAdapter Base Classes"]
        C2["Toolkits and Tool System"]
    end
    
    UA --> P1
    UA --> P2
    UA --> P3
    P1 --> H1
    P2 --> H2
    P3 --> H1
    H1 --> S2
    H2 --> S2
    S2 --> S3
    S3 --> R1
    R1 --> R2
    R2 --> C1
    C1 --> C2
```

This illustrates how a React application interacts with primitive components that internally use React hooks. These hooks subscribe to the store state managed by `AssistantClient`, which drives and reacts to runtime abstractions and adapters ultimately communicating with AI backends or external services.

Sources: [packages/react/src/index.ts:4-93](), [packages/react/src/index.ts:106-171](), [api-surface/assistant-ui__core.ts:83-101]()

---

### State Flow Overview

State flows in a unidirectional manner from user inputs through primitives and hooks, down to runtime adapters and backend services, and back to the UI via reactive updates:

```mermaid
graph TD
    U["User"] --> UI["UI Components (Primitives)"]
    UI --> H["React Hooks (useThread, useComposer)"]
    H --> S["Store Layer (AssistantClient, useAuiState)"]
    S --> R["Runtime Layer (@assistant-ui/core)"]
    R --> RA["RuntimeAdapter (e.g. useLocalRuntime)"]
    RA --> BE["Backend / AI Service"]
    BE --> RA
    RA --> S
    S --> H
    H --> UI
```

This reactive cycle ensures UI consistency and efficient updates as the conversation and state evolve.

Sources: [packages/react/src/index.ts:148-171](), [api-surface/assistant-ui__core.ts:83-101]()

---

## Tools, Toolkits, and Interactables

The package features comprehensive support for building AI chat applications configured with rich tools and interactable UI components.

### Key Concepts and Code Entities

| System | Code Symbol(s) | Description |
|----------------|-----------------------|-------------|
| Tool Definition & Toolkit | `defineToolkit()`, `Toolkit`, `ToolDefinition` | Tools are atomic capabilities bundled into toolkits via `defineToolkit()` facilitating reusable AI features [packages/core/src/react/index.ts:36-42](). |
| MCP Toolkit Support | `defineMcpToolkit()`, `McpToolkitEntry` | Supports Model Context Protocol based toolkits for integration with MCP servers [packages/core/src/react/index.ts:51-56](). |
| Tool UI & Hooks | `makeAssistantToolUI()`, `useAssistantTool()` | Provides React components and hooks to render and interact with tools in the UI [packages/core/src/react/index.ts:9-12](), [packages/core/src/react/index.ts:22-25](). |
| Interactable Components | `unstable_useInteractable()`, `unstable_interactableTool()` | Experimental API for creating flexible in-message interactive UIs [packages/core/src/react/index.ts:72-78](), [packages/core/src/react/index.ts:87-92](). |
| Generative Directive & Compiler Support | `"use generative"` directive, `@assistant-ui/x-generative-compiler` | Special directive and compiler support allowing server-client tool code splitting and declarative generative UI authoring [packages/x-generative-compiler/src/compile.ts:29-60](). |

---

### System to Code Entity Diagram

```mermaid
graph TD
    UserInterface["User Interface Components (React)"]
    Tools["Tool System (Toolkit)"]
    RuntimeHooks["React Hooks API: useAssistantTool, useRuntimeAdapters"]
    StoreLayer["Reactive Store (useAuiState, AssistantClient)"]
    RuntimeLayer["Runtime Adapter (useLocalRuntime, ThreadRuntime)"]
    GenerativeCompiler["Generative Compiler ('use generative')"]
    
    UserInterface --> RuntimeHooks
    RuntimeHooks --> StoreLayer
    StoreLayer --> RuntimeLayer
    RuntimeLayer --> Tools
    Tools --> GenerativeCompiler
    GenerativeCompiler --> GenerativeUI["@assistant-ui/react-generative-ui"]
```

This diagram captures how tools defined declaratively via the generative compiler fit into the runtime and UI hook ecosystem, bridging system nomenclature and codebase entities.

Sources: [packages/core/src/react/index.ts:36-42](), [packages/core/src/react/index.ts:22-25](), [packages/x-generative-compiler/src/compile.ts:29-60]()

---

## Cross-Platform Compatibility

The React core library shares abstractions and APIs with companion platform packages, enabling the same development model across multiple environments:

- **React Native (`@assistant-ui/react-native`)**: Provides native-friendly primitives (e.g., `FlatList` based `ThreadListPrimitive`), hooks, and state management compatible with Expo apps for mobile AI chat [packages/react-native/src/index.ts:124-136]().
  
- **Terminal UI (`@assistant-ui/react-ink`)**: Supports building terminal-based UIs with Ink, reusing core runtime logic and state hooks, and providing specialized primitives like `ChecklistPrimitive` and `DiffPrimitive` [packages/react-ink/src/index.ts:136-162]().

These adaptations allow developers to deliver a consistent AI chat experience cross-platform using familiar React paradigms.

Sources: [packages/react-native/src/index.ts:124-136](), [packages/react-ink/src/index.ts:136-162]()

---

# Child Pages

This parent page introduces high-level concepts. Detailed documentation on the following topics is available in these child pages:

- [State Management (@assistant-ui/store)](#2.1) — Explore the reactive state management hooks, `useAui`, `useAuiState`, and the AssistantClient store primitives in depth.
- [Component Primitives System](#2.2) — Discover the headless primitive components such as `ThreadPrimitive`, `MessagePrimitive`, and `ComposerPrimitive` and learn to compose custom conversational UIs.
- [React Hooks API](#2.3) — Learn about the React hooks API including `useThread`, `useMessage`, `useComposer`, and specialized hooks for runtime features and tool integrations.

---

**Sources:**

- [packages/react/src/index.ts:1-240]()
- [api-surface/assistant-ui__core.ts:83-101]()
- [packages/core/src/react/index.ts:5-110]()
- [packages/x-generative-compiler/src/compile.ts:29-60]()
- [packages/react-native/src/index.ts:124-219]()
- [packages/react-ink/src/index.ts:136-240]()

---

