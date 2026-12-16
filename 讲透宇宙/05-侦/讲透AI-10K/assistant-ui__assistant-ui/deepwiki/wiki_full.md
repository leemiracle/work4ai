# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/assets/components.png](.github/assets/components.png)
- [.github/assets/header-dark.svg](.github/assets/header-dark.svg)
- [.github/assets/header.svg](.github/assets/header.svg)
- [.github/assets/perplexity.gif](.github/assets/perplexity.gif)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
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
- [apps/docs/content/docs/(reference)/api-reference/primitives/assistant-if.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/assistant-if.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/composition.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/composition.mdx)
- [packages/react-a2a/package.json](packages/react-a2a/package.json)
- [packages/react-ag-ui/package.json](packages/react-ag-ui/package.json)
- [packages/react-ai-sdk/CHANGELOG.md](packages/react-ai-sdk/CHANGELOG.md)
- [packages/react-ai-sdk/package.json](packages/react-ai-sdk/package.json)
- [packages/react-data-stream/package.json](packages/react-data-stream/package.json)
- [packages/react-hook-form/CHANGELOG.md](packages/react-hook-form/CHANGELOG.md)
- [packages/react-hook-form/package.json](packages/react-hook-form/package.json)
- [packages/react-langgraph/CHANGELOG.md](packages/react-langgraph/CHANGELOG.md)
- [packages/react-langgraph/package.json](packages/react-langgraph/package.json)
- [packages/react-markdown/CHANGELOG.md](packages/react-markdown/CHANGELOG.md)
- [packages/react-markdown/package.json](packages/react-markdown/package.json)
- [packages/react-syntax-highlighter/CHANGELOG.md](packages/react-syntax-highlighter/CHANGELOG.md)
- [packages/react-syntax-highlighter/package.json](packages/react-syntax-highlighter/package.json)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/react/README.md](packages/react/README.md)
- [packages/react/package.json](packages/react/package.json)
- [packages/store/src/AuiIf.ts](packages/store/src/AuiIf.ts)
- [packages/store/src/__tests__/AuiIf.test.tsx](packages/store/src/__tests__/AuiIf.test.tsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/sync-templates.sh](scripts/sync-templates.sh)

</details>



**assistant-ui** is an open-source TypeScript/React library designed for building production-grade AI chat experiences. It provides composable, headless React primitives that enable developers to create rich, accessible, and extensible chat interfaces. The library supports complex streaming protocols allowing smooth accumulation and rendering of multi-part AI responses. It integrates seamlessly with multiple AI backends including the Vercel AI SDK, LangGraph, LangChain, and custom runtimes. These functionalities enable building powerful conversational applications across web, mobile, terminal, and other platforms. [packages/react/package.json:4-4]()

This overview introduces the repository purpose, high-level architecture, core packages, and backend integration strategy. For detailed coverage, refer to the linked child pages:
- [Package Ecosystem](#1.1) — Catalog and interdependencies of all packages
- [Getting Started](#1.2) — CLI setup, templates, and usage basics
- [Architecture Overview](#1.3) — Layered system architecture and component interaction

---

## Repository Purpose and Scope

The assistant-ui monorepo delivers a complete ecosystem for AI chat UI development encompassing:

- **Core libraries**: Framework-agnostic runtime logic and data layers, including a reactive state management solution `@assistant-ui/store` and event-driven subscription/notification handled by `@assistant-ui/tap`. These packages define base types such as `ThreadMessage` and orchestrate runtime adapters to connect UI and backends. [packages/react/package.json:65-67]()

- **UI component libraries**: Headless React primitives managed in `@assistant-ui/react` provide composability and accessibility, forming the building blocks of chat UIs. Extending this, additional platform adapters exist such as `@assistant-ui/react-native` for mobile and `@assistant-ui/react-ink` for terminal interfaces. [packages/react/package.json:68-72](), [api-surface/assistant-ui__react-native.ts:1-5](), [api-surface/assistant-ui__react-ink.ts:1-5]()

- **Backend Adapters**: Specialized integration packages that adapt the core runtime to popular AI frameworks and SDKs, including Vercel AI SDK (`@assistant-ui/react-ai-sdk`), LangGraph (`@assistant-ui/react-langgraph`), LangChain (`@assistant-ui/react-langchain`), and coding agents like Pi (`@assistant-ui/react-pi`). These adapters implement hooks like `useChatRuntime` or `useLangGraphRuntime` that provide runtime contexts consumable by primitives. [packages/react-ai-sdk/package.json:2-4](), [packages/react-langgraph/package.json:2-4]()

- **Streaming Infrastructure**: The `assistant-stream` package manages streaming protocols, chunk parsing, and aggregation to enable real-time rendering of streamed AI responses. This supports complex scenarios like parallel tool calls and multi-agent replies. [packages/react/package.json:77-77]()

Sources: [packages/react/package.json:4-4](), [packages/react/package.json:65-77](), [packages/react-ai-sdk/package.json:2-4](), [packages/react-langgraph/package.json:2-4]()

---

## Monorepo Structure

The repository is organized as a pnpm workspace with focused packages supporting different layers and functionalities:

```mermaid
graph TD
    subgraph "packages/"
        Core["@assistant-ui/core<br/>Shared types & internal utilities"]
        Store["@assistant-ui/store<br/>Reactive state management"]
        Tap["@assistant-ui/tap<br/>Subscription & reactive primitives"]
        React["@assistant-ui/react<br/>Web React primitives & components"]
        Stream["assistant-stream<br/>Streaming protocol & chunk accumulation"]
        
        AISDK["@assistant-ui/react-ai-sdk<br/>Vercel AI SDK adapter"]
        LangGraph["@assistant-ui/react-langgraph<br/>LangGraph adapter"]
        Markdown["@assistant-ui/react-markdown<br/>Markdown rendering"]
        SyntaxHL["@assistant-ui/react-syntax-highlighter<br/>Code highlighting"]
    end
    
    subgraph "apps/"
        Docs["apps/docs<br/>Documentation site"]
        Registry["apps/registry<br/>Component registry"]
    end
    
    React --> Core
    React --> Store
    Store --> Tap
    React --> Stream
    
    AISDK --> React
    LangGraph --> React
    Markdown --> React
```

This modular structure allows independent development and versioning of core logic, UI components, streaming infrastructure, and backend adapters, while enabling seamless integration between layers.

Sources: [pnpm-lock.yaml:7-130](), [packages/react/package.json:64-84](), [packages/react-ai-sdk/package.json:53-61]()

---

## Core Architecture Layers

assistant-ui adopts a layered architecture pattern to separate concerns clearly:

```mermaid
graph TD
    subgraph "Layer 1: Foundation"
        TapPkg["@assistant-ui/tap<br/>Resource and subscription management"]
        StorePkg["@assistant-ui/store<br/>Central useAui hook and AuiProvider context"]
    end
    
    subgraph "Layer 2: Logic"
        CorePkg["@assistant-ui/core<br/>ThreadMessage format, RuntimeAdapter logic"]
        StreamPkg["assistant-stream<br/>AssistantStreamChunk format and handling"]
    end
    
    subgraph "Layer 3: Platform"
        ReactPkg["@assistant-ui/react<br/>React headless primitives & runtime bindings"]
        NativePkg["@assistant-ui/react-native<br/>Mobile React Native primitives"]
        InkPkg["@assistant-ui/react-ink<br/>Terminal React Ink primitives"]
    end
    
    subgraph "Layer 4: Adapters"
        AISDK["@assistant-ui/react-ai-sdk<br/>Vercel AI SDK runtime adapter"]
        LangGraph["@assistant-ui/react-langgraph<br/>LangGraph runtime adapter"]
        PiAdapter["@assistant-ui/react-pi<br/>Pi coding-agent adapter"]
    end
    
    TapPkg --> StorePkg
    StorePkg --> CorePkg
    CorePkg --> ReactPkg
    ReactPkg --> AISDK
```

- The **Foundation layer** manages reactive event subscriptions and state context provisioning.
- The **Logic layer** encapsulates data models such as `ThreadMessage` and runtime abstractions like `RuntimeAdapter`.
- The **Platform layer** provides headless React primitives that consume logic layers and expose composable UI components.
- The **Adapters layer** bridges the React primitives to external AI systems, implementing various runtime hooks and providers.

Sources: [packages/react/package.json:64-67](), [api-surface/assistant-ui__core.ts:5-18](), [packages/react-ai-sdk/package.json:53-58]()

---

## Runtime System Architecture

UI components interact with AI backends through a runtime adapter pattern providing a consistent API and runtime context. The runtime serves as the central orchestrator for threads, messages, and composables.

```mermaid
graph TD
    subgraph "UI (React Layer)"
        Provider["AssistantRuntimeProvider Context"]
        Thread["ThreadPrimitive.Root Component"]
    end
    
    subgraph "Runtime Implementations"
        ChatRun["useChatRuntime<br/>(Vercel AI SDK)"]
        LGRun["useLangGraphRuntime<br/>(LangGraph)"]
        LocalRun["useLocalRuntime<br/>(Custom/local Runtime)"]
    end
    
    subgraph "External Services"
        Vercel["Vercel AI SDK API"]
        LGCloud["LangGraph API"]
    end
    
    ChatRun --> Vercel
    LGRun --> LGCloud
    ChatRun -- "ThreadRuntime instance" --> Provider
    LGRun -- "ThreadRuntime instance" --> Provider
    Provider --> Thread
```

Key runtime capabilities include:

- **Message Queuing**: The `ExternalThreadQueueAdapter` manages message lanes and steer-by-default strategies during AI generation runs, allowing mid-stream message insertion and editing. [packages/react-langgraph/CHANGELOG.md:18-20]()

- **Interactables**: Support for interactive UI elements embedded in messages, managed through `unstable_interactables` APIs, enabling dynamic controls inside chat responses. [api-surface/assistant-ui__core.ts:23-24]()

- **Tool Execution & Human-in-the-Loop (HITL)**: Facilities to invoke external tools from messages, manage multi-agent flows, and enable human oversight of automated steps. [api-surface/assistant-ui__core.ts:27-35]()

- **Thread Persistence**: Integration with `AssistantCloud` for thread history, persistence, and analytics via `RemoteThreadList`. [packages/react/CHANGELOG.md:7-9](), [api-surface/assistant-ui__core.ts:103-113]()

This design abstracts the complexity of diverse backend interactions and streaming behaviors behind a unified runtime API.

Sources: [api-surface/assistant-ui__core.ts:59-76](), [packages/react-langgraph/CHANGELOG.md:18-25](), [packages/react-ai-sdk/CHANGELOG.md:13](), [packages/react/CHANGELOG.md:39-40]()

---

## Backend Integration Options

The assistant-ui ecosystem offers numerous integration adapters for different AI systems. Each adapter exports a primary React hook that provides a runtime context consumable by the primitives:

| AI Backend / Framework | Integration Package | Primary Hook |
|------------------------|---------------------|--------------|
| Vercel AI SDK          | `@assistant-ui/react-ai-sdk` | `useChatRuntime` |
| LangGraph              | `@assistant-ui/react-langgraph` | `useLangGraphRuntime` |
| LangChain              | `@assistant-ui/react-langchain` | `useStreamRuntime` |
| Pi Coding Agent        | `@assistant-ui/react-pi` | `usePiRuntime` |
| React Hook Form        | `@assistant-ui/react-hook-form` | `AssistantHookForm` |
| Eve Runtime            | `eve` | `useEveRuntime` |

These adapters implement message converters, streaming handlers, and runtime lifecycle management to connect the core UI to backend AI services seamlessly.

Sources: [packages/react-ai-sdk/package.json:2-4](), [packages/react-langgraph/package.json:2-4](), [packages/react-hook-form/package.json:2-4](), [pnpm-lock.yaml:86-88]()

---

## Next Steps

For more detailed, focused information, please consult the following child wiki pages:

- **[Package Ecosystem](#1.1)**: In-depth catalog of all packages, their purposes, and dependency graph.
- **[Getting Started](#1.2)**: Developer guides on CLI usage, scaffolding, and initial configuration.
- **[Architecture Overview](#1.3)**: Detailed explanation of the layered architecture, runtime system, and component interactions.

---

Sources:  
[packages/react/package.json:1-84](),  
[packages/react-ai-sdk/package.json:1-61](),  
[packages/react-langgraph/package.json:1-42](),  
[api-surface/assistant-ui__core.ts:1-25]()

---

# Page: Package Ecosystem

# Package Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-surface/package.json](api-surface/package.json)
- [examples/with-eve/package.json](examples/with-eve/package.json)
- [examples/with-pi/package.json](examples/with-pi/package.json)
- [packages/cloud-ai-sdk/package.json](packages/cloud-ai-sdk/package.json)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/metro/CHANGELOG.md](packages/metro/CHANGELOG.md)
- [packages/metro/package.json](packages/metro/package.json)
- [packages/next/CHANGELOG.md](packages/next/CHANGELOG.md)
- [packages/next/package.json](packages/next/package.json)
- [packages/react-a2a/package.json](packages/react-a2a/package.json)
- [packages/react-ag-ui/package.json](packages/react-ag-ui/package.json)
- [packages/react-ai-sdk/CHANGELOG.md](packages/react-ai-sdk/CHANGELOG.md)
- [packages/react-ai-sdk/package.json](packages/react-ai-sdk/package.json)
- [packages/react-data-stream/package.json](packages/react-data-stream/package.json)
- [packages/react-hook-form/CHANGELOG.md](packages/react-hook-form/CHANGELOG.md)
- [packages/react-hook-form/package.json](packages/react-hook-form/package.json)
- [packages/react-ink-markdown/package.json](packages/react-ink-markdown/package.json)
- [packages/react-ink/package.json](packages/react-ink/package.json)
- [packages/react-langgraph/CHANGELOG.md](packages/react-langgraph/CHANGELOG.md)
- [packages/react-langgraph/package.json](packages/react-langgraph/package.json)
- [packages/react-lexical/package.json](packages/react-lexical/package.json)
- [packages/react-markdown/CHANGELOG.md](packages/react-markdown/CHANGELOG.md)
- [packages/react-markdown/package.json](packages/react-markdown/package.json)
- [packages/react-mcp/CHANGELOG.md](packages/react-mcp/CHANGELOG.md)
- [packages/react-mcp/package.json](packages/react-mcp/package.json)
- [packages/react-native/package.json](packages/react-native/package.json)
- [packages/react-o11y/CHANGELOG.md](packages/react-o11y/CHANGELOG.md)
- [packages/react-o11y/package.json](packages/react-o11y/package.json)
- [packages/react-opencode/package.json](packages/react-opencode/package.json)
- [packages/react-pi/package.json](packages/react-pi/package.json)
- [packages/react-streamdown/package.json](packages/react-streamdown/package.json)
- [packages/react-syntax-highlighter/CHANGELOG.md](packages/react-syntax-highlighter/CHANGELOG.md)
- [packages/react-syntax-highlighter/package.json](packages/react-syntax-highlighter/package.json)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/react/package.json](packages/react/package.json)
- [packages/store/package.json](packages/store/package.json)
- [packages/tap/CHANGELOG.md](packages/tap/CHANGELOG.md)
- [packages/tap/package.json](packages/tap/package.json)
- [packages/vite/CHANGELOG.md](packages/vite/CHANGELOG.md)
- [packages/vite/package.json](packages/vite/package.json)
- [packages/x-buildutils/package.json](packages/x-buildutils/package.json)
- [packages/x-generative-compiler/CHANGELOG.md](packages/x-generative-compiler/CHANGELOG.md)
- [packages/x-generative-compiler/package.json](packages/x-generative-compiler/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [templates/cloud-clerk/package.json](templates/cloud-clerk/package.json)
- [templates/cloud/package.json](templates/cloud/package.json)
- [templates/default/package.json](templates/default/package.json)
- [templates/eve/package.json](templates/eve/package.json)
- [templates/langchain/package.json](templates/langchain/package.json)
- [templates/mcp/package.json](templates/mcp/package.json)
- [templates/minimal/package.json](templates/minimal/package.json)

</details>



This document catalogs all packages in the assistant-ui monorepo, documenting their purposes, interdependencies, and organizational structure. It provides a comprehensive reference for understanding which packages serve which roles and how they relate to each other.

For detailed architectural insights on how these packages interact at runtime, see [Architecture Overview](). For package installation and initial setup, see [Getting Started]().

---

## Package Organization

The assistant-ui monorepo employs **pnpm workspaces** for package management and **Turborepo** for build orchestration. The packages are organized into core foundational libraries, React framework bindings, backend adapters, content rendering utilities, developer tools, and other supporting packages.

```mermaid
graph TB
    subgraph "packages/"
        Core["Core Packages<br/>@assistant-ui/core<br/>@assistant-ui/store<br/>@assistant-ui/tap<br/>assistant-stream<br/>assistant-cloud<br/>gorp"]
        React["React Framework<br/>@assistant-ui/react<br/>@assistant-ui/ui<br/>@assistant-ui/react-native<br/>@assistant-ui/react-ink"]
        Adapters["Integration Adapters<br/>@assistant-ui/react-ai-sdk<br/>@assistant-ui/react-langgraph<br/>@assistant-ui/react-langchain<br/>@assistant-ui/react-opencode<br/>@assistant-ui/react-pi<br/>@assistant-ui/react-data-stream<br/>@assistant-ui/react-mcp<br/>eve"]
        Rendering["Content Rendering<br/>@assistant-ui/react-markdown<br/>@assistant-ui/react-syntax-highlighter<br/>@assistant-ui/react-ink-markdown<br/>@assistant-ui/react-streamdown<br/>@assistant-ui/react-lexical"]
        Utilities["Utility Packages<br/>@assistant-ui/react-hook-form<br/>@assistant-ui/react-o11y<br/>heat-graph<br/>safe-content-frame<br/>tw-shimmer<br/>tw-glass<br/>@assistant-ui/react-a2a<br/>@assistant-ui/react-ag-ui"]
        DevTools["Developer Tools<br/>@assistant-ui/react-devtools<br/>@assistant-ui/vite<br/>x-buildutils<br/>mcp-docs-server"]
    end
    
    subgraph "apps/"
        Docs["@assistant-ui/docs"]
        Registry["@assistant-ui/shadcn-registry"]
        DevToolsFrame["devtools-frame<br/>devtools-extension"]
    end

    subgraph "examples/"
        Examples["with-ai-sdk<br/>with-langgraph<br/>with-pi<br/>with-opencode<br/>with-react-hook-form<br/>with-eve<br/>and others"]
    end
```

**Sources:** [pnpm-lock.yaml:1-205](), [packages/react/package.json:2-84](), [packages/react-ai-sdk/package.json:1-68]()

---

## Core Packages

These foundational packages implement framework-agnostic runtime logic, state management, streaming protocols, and cloud integration functionalities.

| Package               | Version | Description                           | Key Exports / Features                             |
|-----------------------|---------|-------------------------------------|--------------------------------------------------|
| `@assistant-ui/core`  | 0.3.14  | Runtime adapter system & base types | `RuntimeAdapter` base class, media utilities like `isParsableUrl` |
| `@assistant-ui/store` | 0.3.10  | Reactive state management            | `useAui`, `useAuiState`, `AuiProvider`           |
| `@assistant-ui/tap`   | 0.9.13  | Subscribable resource utilities     | `resource`, `useResource`, `useMemoCache`          |
| `assistant-stream`    | 0.3.38  | Streaming protocol & message parsing| `AssistantMessageAccumulator`, `AssistantStreamChunk` |
| `assistant-cloud`     | 0.1.41  | Cloud persistence & analytics       | `AssistantCloudClient`, thread history APIs        |
| `gorp`                | N/A     | Real-time state synchronization     | Low-level state-sync primitive supporting collaboration |

### Dependency Relationships Among Core Packages

```mermaid
graph LR
    Tap["@assistant-ui/tap"]
    Store["@assistant-ui/store"]
    Core["@assistant-ui/core"]
    Stream["assistant-stream"]
    Cloud["assistant-cloud"]
    Gorp["gorp"]

    Tap --> Core
    Store --> Core
    Stream --> Core
    Cloud --> Core
    Gorp --> Core
```

### @assistant-ui/core

- Implements a framework-neutral runtime system serving as base for UI runtimes.
- Provides key abstractions like the `RuntimeAdapter` base class, extended by individual adapters for different backends.
- Contains shared helpers for URL and media type detection used across adapters, such as `isParsableUrl`, `detectImageMediaType`, and `toMediaWireUrl`.
- These utilities enforce consistent media handling and data URL normalization supporting attachment handling [packages/react-ai-sdk/CHANGELOG.md:19-46]().

### @assistant-ui/store

- Implements reactive state management using primitives from `tap` and `zustand`.
- Provides hooks `useAui` (to access runtime context), `useAuiState` (to select reactive state), and the `AuiProvider` React context component.
- Supports hierarchical client composition and scoped extensions via `AuiProvider`'s `extends` and `config` props [packages/react/CHANGELOG.md:63-63]().
- Includes `InMemoryThreadList` for managing local thread collections with batch-safe deletions [packages/react/CHANGELOG.md:33-33]().

### @assistant-ui/tap

- Implements the subscribable resource pattern foundational for resource management.
- Provides declarative APIs such as `resource`, and hooks like `useResource` and `useMemoCache`.
- Enables efficient UI update mechanism based on observable data sources, used extensively in runtime adapters and store hooks.

### assistant-stream

- Defines a streaming protocol to chunk and accumulate AI assistant messages for smooth UI delivery.
- Includes `AssistantMessageAccumulator` which processes chunks of various types (text, tool-call, tool-result, updates, errors) and merges them into coherent messages.
- This package is central to handling streaming completion, tool call lifecycles, and message merging.

### assistant-cloud

- Provides integration for persistence, analytics, and thread history storage in Assistant Cloud service.
- Includes clients and hooks to interact with cloud APIs and synchronize thread history.
- Enables features such as analytics collection and multi-user cloud synchronization.

### gorp

- A state synchronization primitive enabling real-time collaborative state updates.
- Supports granular, incremental updates suited for realtime multi-agent interactions.

**Sources:** [packages/react/package.json:65-82](), [packages/react/CHANGELOG.md:9-16](), [packages/react-ai-sdk/CHANGELOG.md:19-50](), [pnpm-lock.yaml:1-155]()

---

## React Framework Packages

These packages provide React-specific bindings, primitives, and hooks enabling developers to build rich AI chat interfaces.

| Package                    | Version    | Description                         | Peer Dependencies          |
|----------------------------|------------|-----------------------------------|----------------------------|
| `@assistant-ui/react`      | 0.15.15    | Core React primitives & hooks      | `react@^18 || ^19`          |
| `@assistant-ui/ui`         | workspace  | Pre-built shadcn/ui style components| `@assistant-ui/react`       |
| `@assistant-ui/react-native`| workspace | React Native primitives for Expo    | React Native, `@assistant-ui/core` |
| `@assistant-ui/react-ink`  | workspace  | Terminal UI primitives (Ink based) | `ink`, `@assistant-ui/core` |

### @assistant-ui/react

- The main React package exports primitives, hooks, and state management utilities.
- Provides core primitives like `ThreadPrimitive`, `MessagePrimitive`, and `ComposerPrimitive` along with specialized hooks.
- Features `useAssistantTransportRuntime` and `useCloudThreadListRuntime` which were moved into core/react to streamline remote thread management [packages/react/CHANGELOG.md:11-19]().
- Supports `RemoteThreadList` store entries for hosting remote thread lists via `RemoteThreadListAdapter` [packages/react/CHANGELOG.md:39-39]().
- Implements `scrollToBottomOnThreadSwitch` and `unstable_focusOnThreadSwitched` Engaged by new `threads.selectionChanged` events [packages/react/CHANGELOG.md:47-49]().

**Sources:** [packages/react/package.json:1-87](), [packages/react/CHANGELOG.md:1-67]()

---

## Backend Integration Packages

These packages connect assistant-ui to various AI backends and advanced tooling protocols.

| Package                        | Version    | Description                        | Key Hooks/Exports                  |
|--------------------------------|------------|----------------------------------|----------------------------------|
| `@assistant-ui/react-ai-sdk`    | 1.4.6      | Vercel AI SDK adapter             | `useChatRuntime`, `AISDKThreads` |
| `@assistant-ui/react-langgraph` | 0.14.24    | LangGraph SDK adapter             | `useLangGraphRuntime`, `ExternalThreadQueueAdapter` |
| `@assistant-ui/react-langchain` | workspace  | LangChain adapter (lightweight)  | `useStreamRuntime`                |
| `@assistant-ui/react-data-stream`| 0.12.27   | Data stream adapter               | `useDataStreamRuntime`            |
| `@assistant-ui/react-opencode`  | workspace  | OpenCode AI integration adapter  | `useOpenCodeRuntime`              |
| `@assistant-ui/react-pi`        | workspace  | Pi coding-agent runtime adapter  | `usePiRuntime`                   |
| `@assistant-ui/react-mcp`       | 0.12.28    | MCP server config and tool UI    | `MCPContext`, tool integrations  |
| `eve`                         | 0.37.1     | Eve runtime adapter              | `useEveRuntime`                  |

### @assistant-ui/react-ai-sdk

- Implements the Vercel AI SDK backend adapter.
- `AISDKThreads({ cloud })` uses `RemoteThreadList` to remount threads like `useChatRuntime`, allowing one adapter to serve multiple threads with cloud history [packages/react-ai-sdk/CHANGELOG.md:7-9]().
- The package now re-exports `@assistant-ui/ai-sdk` for unified integration [packages/react-ai-sdk/CHANGELOG.md:13-13]().
- Handles `FileMessagePart` and `ImageMessagePart` by wrapping raw base64 payloads in data URL envelopes using media type detection [packages/react-ai-sdk/CHANGELOG.md:35-47]().

### @assistant-ui/react-langgraph

- Adapter for LangGraph SDK with advanced external thread queue management.
- Features `useLangGraphRuntime` which preserves `runConfig` across tool and interrupt resumes [packages/react-langgraph/CHANGELOG.md:9-9]().
- Automatically cancels active streams and drops queued runs when the runtime hook unmounts [packages/react-langgraph/CHANGELOG.md:7-17]().
- Integrates with `assistant-stream` for message accumulation and streaming handling.

### Other Backend Adapters

- `@assistant-ui/react-langchain`: Wraps `@langchain/react`'s `useStream` for a lighter-weight stream runtime alternative.
- `@assistant-ui/react-pi`: Adapter for Pi coding-agent runtime utilizing `@earendil-works/pi-coding-agent` [pnpm-lock.yaml:50-52]().
- `@assistant-ui/react-mcp`: Configuration UI and tool management for Model Context Protocol (MCP) [pnpm-lock.yaml:59-67]().
- `eve`: A runtime adapter integrating with Eve runtime system for AI agent orchestration [pnpm-lock.yaml:86-88]().
- `@assistant-ui/vite`: Vite plugin providing the `use generative` directive for Generative UI workflows.

**Sources:** [packages/react-ai-sdk/package.json:1-68](), [packages/react-ai-sdk/CHANGELOG.md:1-57](), [packages/react-langgraph/package.json:1-80](), [packages/react-langgraph/CHANGELOG.md:1-53](), [pnpm-lock.yaml:1-155]()

---

## Content Rendering & Utility Extensions

| Package                         | Version   | Description                         | Key Features                      |
|---------------------------------|-----------|-----------------------------------|----------------------------------|
| `@assistant-ui/react-markdown`  | 0.14.11   | Markdown rendering using `react-markdown` | Math delimiters, Shiki/Syntax highlighting |
| `@assistant-ui/react-syntax-highlighter` | 0.14.5  | Code syntax highlighting         | Supports `react-syntax-highlighter` integration |
| `@assistant-ui/react-lexical`   | workspace | Rich-text Lexical editor integration | Enables rich text composer implementations |
| `@assistant-ui/react-streamdown`| workspace | Incremental markdown rendering    | Optimized for high-frequency streaming updates |
| `@assistant-ui/react-o11y`      | 0.12.29   | Observability & accessibility utilities | Telemetry and a11y helpers       |
| `@assistant-ui/react-hook-form` | 0.12.28   | Integration with React Hook Form  | Generative UI form state management |
| `heat-graph`                    | workspace | Heatmap visualization             | Displays interaction density maps |
| `safe-content-frame`            | 0.0.27    | Sandboxed iframe component        | Secure embedded rendering frame   |

### @assistant-ui/react-markdown

- Enhances markdown rendering with support for comprehensive math delimiter preprocessing (LaTeX math notation).
- `StreamdownTextPrimitive` and `MarkdownTextPrimitive` accept a `defer` flag to route text through `useDeferredValue` for better responsiveness [packages/react-markdown/CHANGELOG.md:64-67]().
- `useSmooth` provides tunable options (`drainMs`, `maxCharIntervalMs`) for the reveal rate of streaming text [packages/react-markdown/CHANGELOG.md:68-71]().

**Sources:** [packages/react-markdown/package.json:1-79](), [packages/react-markdown/CHANGELOG.md:1-54]()

---

## Bridging Natural Language Space to Code Entities

### 1. System-to-Code Mapping: Core and React Packages

```mermaid
graph LR
    NLP["Natural Language: Core Runtime & State Management"]
    Core["@assistant-ui/core"]
    Store["@assistant-ui/store"]
    Tap["@assistant-ui/tap"]
    Stream["assistant-stream"]

    React["@assistant-ui/react"]
    UI["@assistant-ui/ui"]

    NLP --> Core
    NLP --> Store
    NLP --> Tap
    NLP --> Stream

    Core --> React
    React --> UI
    
    Core -->|exposes| "RuntimeAdapter (class)"
    Store -->|provides| "useAui, useAuiState (hooks)"
    Store -->|manages| "InMemoryThreadList (class)"
    Tap -->|implements| "useResource (hook)"
    Stream -->|implements| "AssistantMessageAccumulator (class)"
    React -->|implements| "AuiProvider (component)"
    React -->|hook| "useAssistantTransportRuntime"
```

### 2. System-to-Code Mapping: Backend Adapters & Utilities

```mermaid
graph TD
    Backends["Natural Language: AI Backends & Integrations"]

    AI_SDK["@assistant-ui/react-ai-sdk"]
    LangGraph["@assistant-ui/react-langgraph"]
    PiAdapter["@assistant-ui/react-pi"]
    OpenCodeAdapter["@assistant-ui/react-opencode"]
    EveAdapter["eve"]
    MCP["@assistant-ui/react-mcp"]

    Backends --> AI_SDK
    Backends --> LangGraph
    Backends --> PiAdapter
    Backends --> OpenCodeAdapter
    Backends --> EveAdapter
    Backends --> MCP

    AI_SDK -->|component| "AISDKThreads"
    AI_SDK -->|hook| "useChatRuntime"
    LangGraph -->|hook| "useLangGraphRuntime"
    PiAdapter -->|hook| "usePiRuntime"
    OpenCodeAdapter -->|hook| "useOpenCodeRuntime"
    EveAdapter -->|hook| "useEveRuntime"
    MCP -->|context| "MCPContext"
```

---

**Sources:**

- [pnpm-lock.yaml:1-205]()
- [packages/react/package.json:2-84]()
- [packages/react/CHANGELOG.md:1-67]()
- [packages/react-ai-sdk/package.json:1-68]()
- [packages/react-ai-sdk/CHANGELOG.md:1-57]()
- [packages/react-langgraph/package.json:1-80]()
- [packages/react-langgraph/CHANGELOG.md:1-53]()
- [packages/react-markdown/package.json:1-79]()
- [packages/react-markdown/CHANGELOG.md:1-54]()
- [packages/react-syntax-highlighter/package.json:1-77]()
- [packages/react-hook-form/package.json:1-74]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/package.json](apps/docs/package.json)
- [apps/registry/package.json](apps/registry/package.json)
- [examples/with-cloud/package.json](examples/with-cloud/package.json)
- [examples/with-external-store/package.json](examples/with-external-store/package.json)
- [examples/with-ffmpeg/package.json](examples/with-ffmpeg/package.json)
- [examples/with-langgraph/package.json](examples/with-langgraph/package.json)
- [examples/with-react-hook-form/package.json](examples/with-react-hook-form/package.json)
- [package.json](package.json)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/plugin/skills/assistant-ui/SKILL.md](packages/cli/plugin/skills/assistant-ui/SKILL.md)
- [packages/cli/src/commands/add.ts](packages/cli/src/commands/add.ts)
- [packages/cli/src/commands/create.ts](packages/cli/src/commands/create.ts)
- [packages/cli/src/commands/init.ts](packages/cli/src/commands/init.ts)
- [packages/cli/src/lib/create-project.ts](packages/cli/src/lib/create-project.ts)
- [packages/cli/src/lib/utils/registry.test.ts](packages/cli/src/lib/utils/registry.test.ts)
- [packages/cli/src/lib/utils/registry.ts](packages/cli/src/lib/utils/registry.ts)
- [packages/cli/test/commands/add.test.ts](packages/cli/test/commands/add.test.ts)
- [packages/cli/test/commands/create.test.ts](packages/cli/test/commands/create.test.ts)
- [packages/cli/test/commands/init.test.ts](packages/cli/test/commands/init.test.ts)
- [packages/cli/test/lib/create-project.test.ts](packages/cli/test/lib/create-project.test.ts)
- [packages/cli/vitest.config.ts](packages/cli/vitest.config.ts)
- [packages/create-assistant-ui/CHANGELOG.md](packages/create-assistant-ui/CHANGELOG.md)
- [packages/create-assistant-ui/README.md](packages/create-assistant-ui/README.md)
- [packages/create-assistant-ui/package.json](packages/create-assistant-ui/package.json)
- [packages/create-assistant-ui/src/index.ts](packages/create-assistant-ui/src/index.ts)

</details>



This guide walks through the initial setup of `assistant-ui` using CLI tools, choosing the right backend templates, and understanding the core usage patterns for building AI chat interfaces.

---

## Quick Start: Scaffold a New Project

The fastest way to start is using the `create` command, which scaffolds a complete Next.js project pre-configured with `assistant-ui` and a selected backend. The `create-assistant-ui` package acts as a lightweight wrapper CLI that delegates directly to the main `assistant-ui` CLI via its binary entry point [packages/create-assistant-ui/package.json:17-20]().

```bash
npx assistant-ui@latest create my-chat-app
cd my-chat-app
npm run dev
```

The CLI uses `@clack/prompts` for an interactive command-line prompt UI [packages/cli/src/commands/create.ts:5-5]() and uses the `giget` package to download template projects directly from the assistant-ui GitHub monorepo [packages/cli/src/lib/create-project.ts:3-3](). It automatically detects the user's package manager (npm, pnpm, yarn, or bun) from the environment or configuration to run the appropriate commands [packages/cli/src/lib/create-project.ts:189-211]().

### Available Templates and Examples

The CLI provides a project selection picker that includes both production-ready templates and specialized example apps, reflecting different backend integrations and features [packages/cli/src/commands/create.ts:31-261]().

| Template / Example | Description | Path |
|--------------------|-------------|------|
| **Templates** |
| `default`          | Default template with Vercel AI SDK backend | `templates/default` [packages/cli/src/commands/create.ts:33-40]() |
| `minimal`          | Bare-bones starting point, with local components | `templates/minimal` [packages/cli/src/commands/create.ts:41-48]() |
| `cloud`            | Cloud-backed persistence starter | `templates/cloud` [packages/cli/src/commands/create.ts:49-56]() |
| `cloud-clerk`      | Cloud-backed with Clerk authentication | `templates/cloud-clerk` [packages/cli/src/commands/create.ts:57-64]() |
| `langchain`        | LangGraph starter using `react-langchain` adapter | `templates/langchain` [packages/cli/src/commands/create.ts:65-72]() |
| `mcp`              | MCP tools and MCP Apps renderer starter | `templates/mcp` [packages/cli/src/commands/create.ts:73-80]() |
| `eve`              | Eve AI agent integration with Next.js starter | `templates/eve` [packages/cli/src/commands/create.ts:81-88]() |
| **Examples** (full features and integrations) |
| `with-ai-sdk-v7`   | Vercel AI SDK v7 integration example | `examples/with-ai-sdk-v7` [packages/cli/src/commands/create.ts:107-112]() |
| `with-langgraph`   | LangGraph example with custom tools | `examples/with-langgraph` [packages/cli/src/commands/create.ts:218-225]() |
| `with-google-adk`  | Google ADK agent integration | `examples/with-google-adk` [packages/cli/src/commands/create.ts:98-105]() |
| `with-eve`         | Eve agent integration example | `examples/with-eve` [packages/cli/src/commands/create.ts:115-121]() |
| `with-chain-of-thought` | Chain-of-thought reasoning with tool calls and source citations | `examples/with-chain-of-thought` [packages/cli/src/commands/create.ts:139-146]() |
| `with-resumable-stream` | Resumable LLM streaming example | `examples/with-resumable-stream` [packages/cli/src/commands/create.ts:258-264]() |
| `with-expo`        | React Native / Expo integration | `examples/with-expo` [packages/cli/src/commands/create.ts:187-193]() |
| `with-react-ink`   | Terminal UI chat integration | `examples/with-react-ink` [packages/cli/src/commands/create.ts:235-241]() |

You can select the template with the `-t` or `--template` flag, or choose an example with the `-e` or `--example` flag when running the create command.

**Sources:**
- [packages/create-assistant-ui/package.json:17-20]()
- [packages/cli/src/commands/create.ts:5-5]()
- [packages/cli/src/lib/create-project.ts:3-3]()
- [packages/cli/src/lib/create-project.ts:189-211]()
- [packages/cli/src/commands/create.ts:31-261]()
- [packages/cli/src/commands/create.ts:33-40]()
- [packages/cli/src/commands/create.ts:41-48]()
- [packages/cli/src/commands/create.ts:49-56]()
- [packages/cli/src/commands/create.ts:57-64]()
- [packages/cli/src/commands/create.ts:65-72]()
- [packages/cli/src/commands/create.ts:73-80]()
- [packages/cli/src/commands/create.ts:81-88]()
- [packages/cli/src/commands/create.ts:107-112]()
- [packages/cli/src/commands/create.ts:218-225]()
- [packages/cli/src/commands/create.ts:98-105]()
- [packages/cli/src/commands/create.ts:115-121]()
- [packages/cli/src/commands/create.ts:139-146]()
- [packages/cli/src/commands/create.ts:258-264]()

---

### CLI Scaffolding Flow

The CLI implementation separates concerns between user input handling, template downloading via `giget`, and project transformation (e.g., stripping monorepo aliases) [packages/cli/src/lib/create-project.ts:217-252]().

```mermaid
graph TD
  subgraph "create-assistant-ui CLI Wrapper"
    A["create-assistant-ui/dist/index.js"]
  end
  subgraph "Main CLI"
    B["assistant-ui CLI Binary (packages/cli/bin/assistant-ui.js)"]
  end
  subgraph "Command Processing"
    C["create Command (packages/cli/src/commands/create.ts)"]
    D["@clack/prompts Interactive UI for Template/Example Selection"]
  end
  subgraph "Template Retrieval"
    E["giget Download (packages/cli/src/lib/create-project.ts)"]
    F["GitHub Monorepo Templates and Examples"]
  end
  subgraph "Project Setup"
    G["transformProject (packages/cli/src/lib/create-project.ts)"]
    H["Optional Agent Skills install prompt (resolveSkillsInstall)"]
  end

  A -->|delegates to| B
  B -->|runs| C
  C -->|interactive select| D
  D -->|download| E
  E -->|fetch from repo| F
  F -->|transform & install| G
  G -->|optional| H
```

This flow shows how the `create-assistant-ui` command delegates to the main CLI, which interactive prompts, fetches the chosen template, and performs a transformation step to ensure the scaffolded project is standalone [packages/create-assistant-ui/package.json:17-20](), [packages/cli/src/commands/create.ts:1-31](), [packages/cli/src/lib/create-project.ts:99-146]().

**Sources:**
- [packages/create-assistant-ui/package.json:17-20]()
- [packages/cli/src/commands/create.ts:1-31]()
- [packages/cli/src/lib/create-project.ts:99-146]()
- [packages/cli/src/lib/create-project.ts:217-252]()

---

## Initializing `assistant-ui` in Existing Projects

For projects where you want to add `assistant-ui` to an existing Next.js or React codebase, run the `init` command:

```bash
npx assistant-ui@latest init
```

This command performs these steps [packages/cli/src/commands/init.ts:50-146]():

1.  **Existing Project Detection:** It checks if essential configuration files exist such as `package.json` and `components.json` [packages/cli/src/commands/init.ts:79-88]().
2.  **Component Installation:** Uses `shadcn@latest init` and `shadcn@latest add` to fetch and install the base UI components into your project from the official Assistant UI component registry URL [packages/cli/src/commands/init.ts:128-132]().
3.  **Configures TypeScript paths and basic imports** for seamless usage with assistant-ui components and primitives.
4.  **Prompt Management:** By default, it prompts interactively for confirmation. You can skip prompts with `--yes` [packages/cli/src/commands/init.ts:105-114]().
5.  **Package Manager Selection:** Automatically detects or lets you choose your package manager (npm, pnpm, yarn, or bun) [packages/cli/src/lib/create-project.ts:189-211]().

**Sources:**
- [packages/cli/src/commands/init.ts:50-146]()
- [packages/cli/src/commands/init.ts:79-88]()
- [packages/cli/src/commands/init.ts:128-132]()
- [packages/cli/src/commands/init.ts:105-114]()
- [packages/cli/src/lib/create-project.ts:189-211]()

---

## Core Usage Pattern

Every `assistant-ui` implementation follows a three-layer pattern: **Runtime Hook**, **Provider**, and **UI Components**.

### 1. The Runtime Hook

Runtimes abstract state and backend communication. The commonly used runtimes include:

-   **Vercel AI SDK Runtime:** The default uses the `useChatRuntime` hook from `@assistant-ui/react-ai-sdk` which connects to Next.js API routes [packages/cli/src/commands/create.ts:33-38]().
-   **LangChain Runtime:** The `langchain` template uses `useLangGraphRuntime` from the `react-langchain` adapter [packages/cli/src/commands/create.ts:65-72]().
-   **Eve Runtime:** The `eve` template integrates the Eve runtime adapter for agent orchestration [packages/cli/src/commands/create.ts:81-88]().

### 2. The Provider

The `AssistantRuntimeProvider` component wraps the app subtree, converting runtime internal state into React context for consumption by UI components.

### 3. The UI Components

Components like `ThreadPrimitive`, `MessagePrimitive`, and `ComposerPrimitive` rely on hooks and provider context to render messages and input. These can be installed directly via the CLI's `add` command:

```bash
npx assistant-ui add thread composer assistant-modal
```

**Sources:**
- [packages/cli/src/commands/create.ts:33-38]()
- [packages/cli/src/commands/create.ts:65-72]()
- [packages/cli/src/commands/create.ts:81-88]()

---

### Data Flow: User Interaction to LLM Response

```mermaid
sequenceDiagram
    participant User as "End User"
    participant UI as "ThreadPrimitive / AssistantModal"
    participant Runtime as "ThreadRuntime / MessageRuntime"
    participant Adapter as "useChatRuntime / useLangChainRuntime"
    participant Backend as "Next.js API Route / LangGraph Server"

    User->>UI: Types message & submits
    UI->>Runtime: sendMessage()
    Runtime->>Adapter: onRunStart(messages)
    Adapter->>Backend: POST /api/chat (with DataStream)
    Backend-->>Adapter: Streams AssistantStreamChunks
    Adapter-->>Runtime: Updates MessageRepository with chunks
    Runtime-->>UI: React re-renders with streaming updates
    UI-->>User: Displays incremental AI responses
```

This sequence outlines the core runtime integration: the UI's composer sends messages to the `ThreadRuntime`, which delegates to the adapter. The adapter handles the network request and feeds chunks back to the internal state [packages/cli/src/commands/create.ts:30-258]().

**Sources:**
- [packages/cli/src/commands/create.ts:30-258]()

---

## Agent Skills and Developer Experience

To facilitate advanced AI-driven features, `assistant-ui` integrates with "Agent Skills" for AI coding assistants like Claude Code or Cursor. During project scaffolding, the CLI prompts to optionally add these skills via `resolveSkillsInstall` [packages/cli/src/commands/create.ts:18-21]().

### Agent Skill and MCP Server Integration Flow

```mermaid
graph TD
    subgraph "DevEnvironment"
        DEV["Developer"]
        IDE["IDE (e.g. Claude Code, Cursor, Zed)"]
    end

    subgraph "CLI"
        CREATE["assistant-ui create"]
        SKILLS["skills add assistant-ui/skills"]
        MCP["add-mcp @assistant-ui/mcp-docs-server"]
    end

    subgraph "AI_Agent_System"
        AGENT["AI Agent"]
        MCPServer["@assistant-ui/mcp-docs-server"]
        SkillsRegistry["Agent Skills Registry"]
    end

    DEV -->|Run| CREATE
    CREATE -->|Prompts & installs skills| IDE
    IDE -->|Adds skills| SKILLS
    SKILLS -->|Registers skills| SkillsRegistry

    DEV -->|Run| MCP
    MCP -->|Configures MCP server| IDE
    IDE -->|Starts server| MCPServer

    AGENT --> SkillsRegistry
    AGENT --> MCPServer
    IDE --> AGENT
```

This diagram captures the story: developers scaffold projects, optionally add agent skills to their coding AI assistants, and configure an MCP server inside their IDE to enable rich AI-powered features [packages/cli/CHANGELOG.md:9-9](), [packages/cli/src/commands/create.ts:18-20]().

**Sources:**
- [packages/cli/CHANGELOG.md:9-9]()
- [packages/cli/src/commands/create.ts:18-20]()

---

## Developer Tools and CLI

### Primary CLI Commands

-   `create`: Scaffolds new projects from templates or examples [packages/cli/src/commands/create.ts:1-258]().
-   `init`: Initializes assistant-ui in existing projects [packages/cli/src/commands/init.ts:50-146]().
-   `doctor`: Diagnoses common issues such as duplicate `@assistant-ui` packages and validates peer dependency ranges [packages/cli/CHANGELOG.md:56-59]().
-   `upgrade`: Automatically migrates codebase to newer versions, including codemods for API changes like `v0-15/aui-accessor-calls-to-properties` [packages/cli/CHANGELOG.md:38-38]().

### First-Run Experience

After scaffolding a project with `create` or initializing with `init`, run the development server:

```bash
npm run dev
```

If encountering unusual runtime issues, run the CLI's `doctor` command to detect duplicate or conflicting package versions:

```bash
npx assistant-ui doctor
```

This command inspects nested module installs and helps maintain a clean dependency tree [packages/cli/CHANGELOG.md:56-59]().

**Sources:**
- [packages/cli/src/commands/create.ts:1-258]()
- [packages/cli/src/commands/init.ts:50-146]()
- [packages/cli/CHANGELOG.md:56-59]()
- [packages/cli/CHANGELOG.md:38-38]()

---

# Page: Architecture Overview

# Architecture Overview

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
- [packages/core/src/react/AssistantRuntimeProvider.test.tsx](packages/core/src/react/AssistantRuntimeProvider.test.tsx)
- [packages/core/src/react/index.ts](packages/core/src/react/index.ts)
- [packages/core/src/react/model-context/define-toolkit.test.ts](packages/core/src/react/model-context/define-toolkit.test.ts)
- [packages/core/src/store/runtime-clients/attachment-runtime-client.test.ts](packages/core/src/store/runtime-clients/attachment-runtime-client.test.ts)
- [packages/core/src/store/runtime-clients/attachment-runtime-client.ts](packages/core/src/store/runtime-clients/attachment-runtime-client.ts)
- [packages/core/src/store/runtime-clients/handle-thread-list-action.test.ts](packages/core/src/store/runtime-clients/handle-thread-list-action.test.ts)
- [packages/core/src/store/runtime-clients/handle-thread-list-action.ts](packages/core/src/store/runtime-clients/handle-thread-list-action.ts)
- [packages/core/src/store/runtime-clients/message-part-runtime-client.ts](packages/core/src/store/runtime-clients/message-part-runtime-client.ts)
- [packages/core/src/store/runtime-clients/thread-list-item-runtime-client.ts](packages/core/src/store/runtime-clients/thread-list-item-runtime-client.ts)
- [packages/core/src/tests/thread-switch-events.test.tsx](packages/core/src/tests/thread-switch-events.test.tsx)
- [packages/react-ink/src/index.ts](packages/react-ink/src/index.ts)
- [packages/react-native/src/index.ts](packages/react-native/src/index.ts)
- [packages/react/src/index.ts](packages/react/src/index.ts)
- [packages/store/README.md](packages/store/README.md)
- [packages/store/SPEC.md](packages/store/SPEC.md)
- [packages/store/src/Derived.ts](packages/store/src/Derived.ts)
- [packages/store/src/__tests__/attachTransformScopes.test.tsx](packages/store/src/__tests__/attachTransformScopes.test.tsx)
- [packages/store/src/__tests__/aui-provider-isolation.test.tsx](packages/store/src/__tests__/aui-provider-isolation.test.tsx)
- [packages/store/src/__tests__/events.test.tsx](packages/store/src/__tests__/events.test.tsx)
- [packages/store/src/__tests__/renderBoundAui.test.tsx](packages/store/src/__tests__/renderBoundAui.test.tsx)
- [packages/store/src/__tests__/useAuiHost.test.tsx](packages/store/src/__tests__/useAuiHost.test.tsx)
- [packages/store/src/__tests__/useClientList.test.tsx](packages/store/src/__tests__/useClientList.test.tsx)
- [packages/store/src/types/client.ts](packages/store/src/types/client.ts)
- [packages/store/src/useAui.ts](packages/store/src/useAui.ts)
- [packages/store/src/utils/NotificationManager.ts](packages/store/src/utils/NotificationManager.ts)
- [packages/store/src/utils/react-assistant-context.tsx](packages/store/src/utils/react-assistant-context.tsx)
- [packages/store/src/utils/tap-assistant-context.ts](packages/store/src/utils/tap-assistant-context.ts)
- [packages/tap/src/__tests__/bench/hosts.bench.tsx](packages/tap/src/__tests__/bench/hosts.bench.tsx)
- [packages/tap/src/__tests__/bench/tree.bench.tsx](packages/tap/src/__tests__/bench/tree.bench.tsx)
- [packages/tap/src/__tests__/lifecycle/render-abort.test.ts](packages/tap/src/__tests__/lifecycle/render-abort.test.ts)
- [packages/tap/src/__tests__/react/concurrent-version-replay.test.tsx](packages/tap/src/__tests__/react/concurrent-version-replay.test.tsx)
- [packages/tap/src/__tests__/react/useTapHost.test.tsx](packages/tap/src/__tests__/react/useTapHost.test.tsx)
- [packages/tap/src/__tests__/root.test.ts](packages/tap/src/__tests__/root.test.ts)
- [packages/tap/src/core/ResourceFiber.ts](packages/tap/src/core/ResourceFiber.ts)
- [packages/tap/src/core/helpers/root.ts](packages/tap/src/core/helpers/root.ts)
- [packages/tap/src/core/types.ts](packages/tap/src/core/types.ts)
- [packages/tap/src/hooks/useResource.ts](packages/tap/src/hooks/useResource.ts)
- [packages/tap/src/hooks/useResources.ts](packages/tap/src/hooks/useResources.ts)
- [packages/tap/src/hooks/useTapRoot.ts](packages/tap/src/hooks/useTapRoot.ts)
- [packages/tap/src/hooks/utils/useRenderMemo.ts](packages/tap/src/hooks/utils/useRenderMemo.ts)
- [packages/tap/src/hooks/utils/useResourceFiberHostUtils.ts](packages/tap/src/hooks/utils/useResourceFiberHostUtils.ts)
- [packages/tap/src/react-hooks/useReducer.ts](packages/tap/src/react-hooks/useReducer.ts)
- [packages/x-generative-compiler/src/compile.test.ts](packages/x-generative-compiler/src/compile.test.ts)
- [packages/x-generative-compiler/src/compile.ts](packages/x-generative-compiler/src/compile.ts)

</details>



This document provides a technical overview of the **assistant-ui** architecture. It details the layered structure, the separation of concerns between core runtime, state management, the tap framework, and React-based UI components, and the flow of data through the system.

For in-depth exploration of subsystems, see:
- [State Management (@assistant-ui/store)](/2.1)
- [Runtime System](/3)
- [UI Component System](/5)

---

## Architectural Layers

assistant-ui is structured into four primary layers, ensuring that UI primitives remain decoupled from the specific AI backend or streaming protocol used.

```mermaid
flowchart TB
    subgraph "Layer 1: UI Primitives Layer (@assistant-ui/react)"
        TP["ThreadPrimitive.*"]
        MP["MessagePrimitive.*"]
        CP["ComposerPrimitive.*"]
    end

    subgraph "Layer 2: State Management Layer (@assistant-ui/store)"
        AuiP["AuiProvider"]
        useAui["useAui()"]
        Store["AssistantState / AssistantClient"]
    end

    subgraph "Layer 3: Runtime Abstraction Layer (@assistant-ui/core)"
        ARuntime["AssistantRuntime"]
        TRuntime["ThreadRuntime"]
        MRuntime["MessageRuntime"]
    end

    subgraph "Layer 4: Backend Integration Layer"
        Local["useLocalRuntime"]
        External["useExternalStoreRuntime"]
        AISDK["useChatRuntime (AI SDK)"]
        LangGraph["useLangGraphRuntime"]
    end

    TP --> useAui
    MP --> useAui
    CP --> useAui

    useAui --> Store
    AuiP --> Store

    Store --> ARuntime
    ARuntime --> TRuntime
    TRuntime --> MRuntime

    TRuntime --> Local
    TRuntime --> External
    TRuntime --> AISDK
    TRuntime --> LangGraph
```

**Layer Responsibilities:**
- **UI Primitives Layer**: Composable, headless components (Radix-like) for Web, Native, and Terminal.
- **State Management Layer**: Reactive state via `tap` and `zustand`, enabling granular subscriptions.
- **Runtime Abstraction Layer**: Framework-agnostic interfaces for managing conversation lifecycle.
- **Backend Integration Layer**: Concrete implementations (Adapters) for OpenAI, LangChain, Vercel AI SDK, etc.

Sources: [packages/react/src/index.ts:4-43](), [packages/store/src/useAui.ts:22-43]()

---

## Layer 1: UI Primitives Layer

The UI layer consists of headless primitives that do not hold internal state; instead, they consume reactive state from the `AssistantClient` via hooks and provide render props or `asChild` patterns for styling and composition.

### Environment and Core Primitive Sets

| Package                   | Environment       | Core Primitives                                       |
|---------------------------|-------------------|------------------------------------------------------|
| `@assistant-ui/react`     | Web (DOM)         | `ActionBarPrimitive`, `ComposerPrimitive`, `MessagePrimitive`, `ThreadPrimitive` [api-surface/assistant-ui__react.ts:13-148]() |
| `@assistant-ui/react-native` | Mobile (Expo)    | `ThreadPrimitive`, `ComposerPrimitive`, `AttachmentPrimitive` [packages/react-native/src/index.ts:125-133]()              |
| `@assistant-ui/react-ink` | Terminal (CLI)    | `ThreadPrimitive`, `MessagePrimitive`, `DiffPrimitive`, `StatusBarPrimitive` [packages/react-ink/src/index.ts:136-152]()  |

Primitives are designed as unopinionated building blocks with concerns separated from UI styling and layout, enabling custom UI experiences across platforms.

Sources: [packages/react/src/index.ts:249-252](), [packages/react-native/src/index.ts:125-133](), [packages/react-ink/src/index.ts:136-152]()

---

## Layer 2: State Management Layer

This layer bridges the Runtime and UI using the **tap** reactive framework. It provides a scoped assistant state with granular update subscriptions.

### Core Concepts and Components

- **`AssistantClient`**  
  The root accessor representing the assistant state and methods. It exposes reactive slices of state and event subscriptions. [api-surface/assistant-ui__core.ts:83-89]()
  
- **`AuiProvider`**  
  A React Context provider that places the `AssistantClient` in context for UI consumption. [packages/store/src/useAui.ts:31-35]()

- **`useAuiState(selector)`**  
  React hook that returns reactive slices of the assistant state, enabling components to subscribe selectively to parts they need. [packages/react/src/index.ts:8-9]()

- **`useAuiEvent(selector, callback)`**  
  Subscribes to discrete assistant events such as message sends, errors, or run progress. [packages/store/src/useAui.ts:40-43]()

This architecture allows the UI to re-render only when relevant state changes, optimizing performance even with complex conversation trees.

Sources: [packages/react/src/index.ts:4-18](), [packages/store/src/useAui.ts:143-220]()

---

## Layer 3: Runtime Abstraction Layer

Implemented in `@assistant-ui/core`, the runtime layer encapsulates the AI conversation logic independent of any UI or specific AI backend. It manages message threading, tool call orchestration, attachment lifecycle, and message state transitions.

### Core Runtime Classes

1. **`AssistantRuntime`**  
   The global runtime coordinator managing all threads and runtime-wide logic. [packages/react/src/index.ts:22-23]()

2. **`ThreadRuntime`**  
   Manages a single conversation thread, handling message appending, branching, and state updates. [packages/react/src/index.ts:23-24]()

3. **`MessageRuntime`**  
   Handles per-message lifecycle and its parts such as text, tool calls, and reasoning chains. [packages/react/src/index.ts:28-29]()

4. **`ComposerRuntime`**  
   Manages the compose box state, including text input, attachments, dictation, and formatting. [packages/react/src/index.ts:32-37]()

Sources: [packages/react/src/index.ts:21-44](), [api-surface/assistant-ui__core.ts:5-18]()

---

## Layer 4: Backend Integration (Adapters)

Adapters integrate specific AI SDKs or backend services by implementing the runtime interfaces, enabling multi-backend support within a common runtime abstraction.

### Primary Runtime Hook Adapters

- **`useLocalRuntime()`**  
  For local or embedded AI models; provides synchronous or lightweight async runtime. [packages/react/src/index.ts:166-167]()

- **`useExternalStoreRuntime()`**  
  Bridges to AI backends that manage their own thread states, including the Vercel AI SDK. [packages/react/src/index.ts:150-154]()

- **`useAssistantTransportRuntime()`**  
  Implements the advanced streaming protocol `assistant-stream`, enabling features like human-in-the-loop (HITL) and tool calls. [packages/react/src/index.ts:106-110]()

Sources: [packages/react/src/index.ts:106-166](), [api-surface/assistant-ui__react-ai-sdk.ts:1-10]()

---

## Key Design Patterns

### 1. Generative UI & `"use generative"` Directive

The system uses a specialized compiler package (`@assistant-ui/x-generative-compiler`) to split toolkit definitions into server and client parts.

- **`defineToolkit`**  
  Wrapper function used to define toolkits. It encapsulates tool definitions comprising server-side `execute` functions and client-side `render` components. [packages/core/src/react/index.ts:42]()

- **Compiler Behavior**  
  The compiler removes incompatible code for each target: strips `render` from server builds, and removes `execute` code from client builds. [packages/x-generative-compiler/src/compile.ts:27-68]()

Sources: [packages/x-generative-compiler/src/compile.ts:27-40](), [packages/core/src/react/index.ts:42]()

---

### 2. Interactables: AI-Driven UI Components

Interactables extend the chat UI with AI-updatable components beyond message text.

- **`unstable_interactableTool`**  
  Factory that registers UI components as tools callable by the AI runtime. [packages/core/src/react/index.ts:89-92]()

- **`unstable_useInteractableState()`**  
  Hook to bind component state to AI-driven updates. [packages/core/src/react/index.ts:81-82]()

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        IT["unstable_interactableTool"]
        IS["unstable_useInteractableState()"]
        IR["Interactables Registry"]
    end

    subgraph "Natural Language Space"
        T["AI decides to 'update_counter'"]
        P["User sees counter UI change"]
    end

    T --> IT
    IT --> IR
    IR --> IS
    IS --> P
```

Sources: [packages/core/src/react/index.ts:72-92](), [api-surface/assistant-ui__core.ts:20-25]()

---

### 3. Indexed Provider Pattern

To optimize rendering and state isolation, the UI primitives use indexed providers that memoize state at a fine granularity.

- **`MessageByIndexProvider`**  
  Provides context scoped to a specific message ID subtree. [packages/core/src/react/index.ts:190-190]()

- **`PartByIndexProvider`**  
  Provides a subtree context for an individual message part (e.g., a tool call segment). [packages/core/src/react/index.ts:191-191]()

```mermaid
flowchart LR
    subgraph "React Context Hierarchy"
        TRP["ThreadRuntimeProvider"]
        MBP["MessageByIndexProvider"]
        PBP["PartByIndexProvider"]
    end

    subgraph "Code Entities"
        USE_MSG["useMessage()"]
        USE_PART["useMessagePart()"]
    end

    TRP --> MBP
    MBP --> PBP
    MBP -.-> USE_MSG
    PBP -.-> USE_PART
```

Sources: [packages/core/src/react/index.ts:185-200](), [packages/react-native/src/index.ts:143-153]()

---

## Data Flow: Message Submission and Update Cycle

The diagram below outlines the message flow from user input through runtime processing to UI update.

```mermaid
sequenceDiagram
    participant C as ComposerPrimitive.Send
    participant S as @assistant-ui/store
    participant R as ThreadRuntime
    participant A as RuntimeAdapter (e.g. AI SDK)
    participant B as LLM / Backend

    C->>S: composer.send()
    S->>R: thread.append(userMessage)
    R->>A: onSendMessage(message)
    A->>B: Stream API request (e.g. /api/chat)
    B-->>A: Streaming AssistantStreamChunk (text/tool calls)
    A-->>R: Updates message parts in real-time
    R-->>S: State changes trigger rerender
    S-->>C: UI reacts via useAuiState()
```

Sources: [packages/react/src/index.ts:21-36](), [packages/react/src/index.ts:106-109](), [api-surface/assistant-ui__core.ts:27-32]()

---

## Summary

The **assistant-ui** architecture cleanly separates the UI layer from state and backend logic:

- **UI Primitives** provide reusable, platform-agnostic components.
- **State Layer** (tap + zustand) ensures reactive, scoped state propagation.
- **Runtime Layer** abstracts AI conversational logic, message branching, tools, and attachments.
- **Backend Adapters** map various AI services seamlessly into a unified runtime API.

Sources:  
- [packages/react/src/index.ts:4-43]()  
- [api-surface/assistant-ui__react.ts:13-148]()  
- [packages/react-native/src/index.ts:125-133]()  
- [packages/react-ink/src/index.ts:136-152]()  
- [api-surface/assistant-ui__core.ts:83-89]()  
- [packages/store/src/useAui.ts:143-220]()  
- [packages/core/src/react/index.ts:42-92]()  
- [packages/x-generative-compiler/src/compile.ts:27-68]()

---

# Page: Core React Library (@assistant-ui/react)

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

# Page: State Management (@assistant-ui/store)

# State Management (@assistant-ui/store)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-surface/assistant-ui__store.ts](api-surface/assistant-ui__store.ts)
- [apps/docs/content/tap-docs/index.mdx](apps/docs/content/tap-docs/index.mdx)
- [apps/docs/content/tap-docs/meta.json](apps/docs/content/tap-docs/meta.json)
- [apps/docs/content/tap-docs/store/api-reference.mdx](apps/docs/content/tap-docs/store/api-reference.mdx)
- [apps/docs/content/tap-docs/store/child-scopes.mdx](apps/docs/content/tap-docs/store/child-scopes.mdx)
- [apps/docs/content/tap-docs/store/events.mdx](apps/docs/content/tap-docs/store/events.mdx)
- [apps/docs/content/tap-docs/store/meta.mdx](apps/docs/content/tap-docs/store/meta.mdx)
- [apps/docs/content/tap-docs/store/methods.mdx](apps/docs/content/tap-docs/store/methods.mdx)
- [apps/docs/content/tap-docs/store/quickstart.mdx](apps/docs/content/tap-docs/store/quickstart.mdx)
- [apps/docs/content/tap-docs/store/rendering-lists.mdx](apps/docs/content/tap-docs/store/rendering-lists.mdx)
- [apps/docs/content/tap-docs/store/scopes.mdx](apps/docs/content/tap-docs/store/scopes.mdx)
- [apps/docs/content/tap-docs/store/sibling-scopes.mdx](apps/docs/content/tap-docs/store/sibling-scopes.mdx)
- [apps/docs/content/tap-docs/store/state.mdx](apps/docs/content/tap-docs/store/state.mdx)
- [examples/with-store/lib/example-app.tsx](examples/with-store/lib/example-app.tsx)
- [examples/with-store/lib/store/foo-store.tsx](examples/with-store/lib/store/foo-store.tsx)
- [packages/ai-sdk/package.json](packages/ai-sdk/package.json)
- [packages/ai-sdk/src/__tests__/standalone.e2e.ts](packages/ai-sdk/src/__tests__/standalone.e2e.ts)
- [packages/ai-sdk/vitest.config.ts](packages/ai-sdk/vitest.config.ts)
- [packages/core/src/react/AssistantProvider.tsx](packages/core/src/react/AssistantProvider.tsx)
- [packages/core/src/react/AssistantRuntimeProvider.test.tsx](packages/core/src/react/AssistantRuntimeProvider.test.tsx)
- [packages/core/src/react/client/AdaptedRemoteThread.ts](packages/core/src/react/client/AdaptedRemoteThread.ts)
- [packages/core/src/react/primitives/composer/ComposerAttachments.tsx](packages/core/src/react/primitives/composer/ComposerAttachments.tsx)
- [packages/core/src/react/primitives/message/MessageAttachments.test.tsx](packages/core/src/react/primitives/message/MessageAttachments.test.tsx)
- [packages/core/src/react/primitives/message/MessageAttachments.tsx](packages/core/src/react/primitives/message/MessageAttachments.tsx)
- [packages/core/src/react/primitives/thread/ThreadSuggestions.tsx](packages/core/src/react/primitives/thread/ThreadSuggestions.tsx)
- [packages/core/src/react/primitives/threadList/ThreadListItems.tsx](packages/core/src/react/primitives/threadList/ThreadListItems.tsx)
- [packages/core/src/react/runtimes/useRuntimeAdapters.test.tsx](packages/core/src/react/runtimes/useRuntimeAdapters.test.tsx)
- [packages/core/src/react/runtimes/useRuntimeAdapters.ts](packages/core/src/react/runtimes/useRuntimeAdapters.ts)
- [packages/core/src/store/runtime-clients/attachment-runtime-client.test.ts](packages/core/src/store/runtime-clients/attachment-runtime-client.test.ts)
- [packages/core/src/store/runtime-clients/attachment-runtime-client.ts](packages/core/src/store/runtime-clients/attachment-runtime-client.ts)
- [packages/core/src/store/runtime-clients/handle-thread-list-action.test.ts](packages/core/src/store/runtime-clients/handle-thread-list-action.test.ts)
- [packages/core/src/store/runtime-clients/handle-thread-list-action.ts](packages/core/src/store/runtime-clients/handle-thread-list-action.ts)
- [packages/core/src/store/runtime-clients/message-part-runtime-client.ts](packages/core/src/store/runtime-clients/message-part-runtime-client.ts)
- [packages/core/src/store/runtime-clients/thread-list-item-runtime-client.ts](packages/core/src/store/runtime-clients/thread-list-item-runtime-client.ts)
- [packages/core/src/tests/thread-switch-events.test.tsx](packages/core/src/tests/thread-switch-events.test.tsx)
- [packages/store/README.md](packages/store/README.md)
- [packages/store/SPEC.md](packages/store/SPEC.md)
- [packages/store/src/Derived.ts](packages/store/src/Derived.ts)
- [packages/store/src/__tests__/attachTransformScopes.test.tsx](packages/store/src/__tests__/attachTransformScopes.test.tsx)
- [packages/store/src/__tests__/aui-provider-isolation.test.tsx](packages/store/src/__tests__/aui-provider-isolation.test.tsx)
- [packages/store/src/__tests__/events.test.tsx](packages/store/src/__tests__/events.test.tsx)
- [packages/store/src/__tests__/renderBoundAui.test.tsx](packages/store/src/__tests__/renderBoundAui.test.tsx)
- [packages/store/src/__tests__/useAuiHost.test.tsx](packages/store/src/__tests__/useAuiHost.test.tsx)
- [packages/store/src/__tests__/useClientList.test.tsx](packages/store/src/__tests__/useClientList.test.tsx)
- [packages/store/src/attachTransformScopes.ts](packages/store/src/attachTransformScopes.ts)
- [packages/store/src/client.ts](packages/store/src/client.ts)
- [packages/store/src/index.ts](packages/store/src/index.ts)
- [packages/store/src/internal.ts](packages/store/src/internal.ts)
- [packages/store/src/types/client.ts](packages/store/src/types/client.ts)
- [packages/store/src/useAui.ts](packages/store/src/useAui.ts)
- [packages/store/src/utils/NotificationManager.ts](packages/store/src/utils/NotificationManager.ts)
- [packages/store/src/utils/client-accessor.ts](packages/store/src/utils/client-accessor.ts)
- [packages/store/src/utils/react-assistant-context.tsx](packages/store/src/utils/react-assistant-context.tsx)
- [packages/store/src/utils/tap-assistant-context.ts](packages/store/src/utils/tap-assistant-context.ts)
- [packages/tap/src/__tests__/basic/use.thenable.test.ts](packages/tap/src/__tests__/basic/use.thenable.test.ts)
- [packages/tap/src/__tests__/bench/hosts.bench.tsx](packages/tap/src/__tests__/bench/hosts.bench.tsx)
- [packages/tap/src/__tests__/bench/tree.bench.tsx](packages/tap/src/__tests__/bench/tree.bench.tsx)
- [packages/tap/src/__tests__/lifecycle/createTapRoot.mount-on-subscribe.test.ts](packages/tap/src/__tests__/lifecycle/createTapRoot.mount-on-subscribe.test.ts)
- [packages/tap/src/__tests__/lifecycle/createTapRoot.suspense.test.ts](packages/tap/src/__tests__/lifecycle/createTapRoot.suspense.test.ts)
- [packages/tap/src/__tests__/lifecycle/render-abort.test.ts](packages/tap/src/__tests__/lifecycle/render-abort.test.ts)
- [packages/tap/src/__tests__/react-dispatcher.test.ts](packages/tap/src/__tests__/react-dispatcher.test.ts)
- [packages/tap/src/__tests__/react/concurrent-version-replay.test.tsx](packages/tap/src/__tests__/react/concurrent-version-replay.test.tsx)
- [packages/tap/src/__tests__/react/react-shim.test.tsx](packages/tap/src/__tests__/react/react-shim.test.tsx)
- [packages/tap/src/__tests__/react/useTapHost.test.tsx](packages/tap/src/__tests__/react/useTapHost.test.tsx)
- [packages/tap/src/__tests__/react/useTapRoot.suspense.test.tsx](packages/tap/src/__tests__/react/useTapRoot.suspense.test.tsx)
- [packages/tap/src/__tests__/root.test.ts](packages/tap/src/__tests__/root.test.ts)
- [packages/tap/src/__tests__/scheduler.schedule-task.test.ts](packages/tap/src/__tests__/scheduler.schedule-task.test.ts)
- [packages/tap/src/__tests__/scheduler.update-depth.test.ts](packages/tap/src/__tests__/scheduler.update-depth.test.ts)
- [packages/tap/src/__tests__/strictmode/compiled-memo-identity.test.tsx](packages/tap/src/__tests__/strictmode/compiled-memo-identity.test.tsx)
- [packages/tap/src/__tests__/test-utils.ts](packages/tap/src/__tests__/test-utils.ts)
- [packages/tap/src/core/ResourceFiber.ts](packages/tap/src/core/ResourceFiber.ts)
- [packages/tap/src/core/context.ts](packages/tap/src/core/context.ts)
- [packages/tap/src/core/createTapRoot.ts](packages/tap/src/core/createTapRoot.ts)
- [packages/tap/src/core/helpers/commit.ts](packages/tap/src/core/helpers/commit.ts)
- [packages/tap/src/core/helpers/root.ts](packages/tap/src/core/helpers/root.ts)
- [packages/tap/src/core/helpers/thenable.ts](packages/tap/src/core/helpers/thenable.ts)
- [packages/tap/src/core/helpers/throwAggregated.ts](packages/tap/src/core/helpers/throwAggregated.ts)
- [packages/tap/src/core/react-dispatcher.ts](packages/tap/src/core/react-dispatcher.ts)
- [packages/tap/src/core/scheduler.ts](packages/tap/src/core/scheduler.ts)
- [packages/tap/src/core/types.ts](packages/tap/src/core/types.ts)
- [packages/tap/src/hooks/useResource.ts](packages/tap/src/hooks/useResource.ts)
- [packages/tap/src/hooks/useResources.ts](packages/tap/src/hooks/useResources.ts)
- [packages/tap/src/hooks/useTapRoot.ts](packages/tap/src/hooks/useTapRoot.ts)
- [packages/tap/src/hooks/utils/useRenderMemo.ts](packages/tap/src/hooks/utils/useRenderMemo.ts)
- [packages/tap/src/hooks/utils/useResourceFiberHostUtils.ts](packages/tap/src/hooks/utils/useResourceFiberHostUtils.ts)
- [packages/tap/src/react-hooks/index.ts](packages/tap/src/react-hooks/index.ts)
- [packages/tap/src/react-hooks/use.ts](packages/tap/src/react-hooks/use.ts)
- [packages/tap/src/react-hooks/useMemo.ts](packages/tap/src/react-hooks/useMemo.ts)
- [packages/tap/src/react-hooks/useMemoCache.ts](packages/tap/src/react-hooks/useMemoCache.ts)
- [packages/tap/src/react-hooks/useReducer.ts](packages/tap/src/react-hooks/useReducer.ts)
- [packages/tap/src/react-shim/compiler-runtime.ts](packages/tap/src/react-shim/compiler-runtime.ts)
- [packages/tap/src/react-shim/index.ts](packages/tap/src/react-shim/index.ts)
- [packages/tap/src/react-shim/useReactEffectEvent.ts](packages/tap/src/react-shim/useReactEffectEvent.ts)
- [packages/tap/src/react-shim/useReactMemoCache.ts](packages/tap/src/react-shim/useReactMemoCache.ts)
- [packages/tap/src/standalone-shim/index.ts](packages/tap/src/standalone-shim/index.ts)
- [packages/tap/src/standalone-shim/jsx-dev-runtime.ts](packages/tap/src/standalone-shim/jsx-dev-runtime.ts)
- [packages/tap/src/standalone-shim/jsx-runtime.ts](packages/tap/src/standalone-shim/jsx-runtime.ts)
- [packages/tap/src/standalone-shim/standalone-shim.behavior.test.ts](packages/tap/src/standalone-shim/standalone-shim.behavior.test.ts)
- [packages/tap/src/standalone-shim/standalone-shim.graph.test.ts](packages/tap/src/standalone-shim/standalone-shim.graph.test.ts)
- [packages/tap/vitest.config.ts](packages/tap/vitest.config.ts)
- [packages/x-buildutils/src/index.ts](packages/x-buildutils/src/index.ts)

</details>



The `@assistant-ui/store` package provides the foundational reactive state management system for assistant-ui. It implements a framework-agnostic state store with React bindings that power all state access patterns throughout the library. This package sits at Layer 1 of the architecture and is used by `@assistant-ui/core` and `@assistant-ui/react` to manage thread state, message state, composer state, and runtime state [packages/store/src/index.ts:1-52]().

For runtime architecture and how state is populated, see [Runtime System](3). For React-specific hooks that build on top of this store, see [React Hooks API](2.3).

---

## Architecture Overview

The store implements a centralized state management pattern with fine-grained reactivity powered by the `@assistant-ui/tap` subscription infrastructure. It uses a reactive primitives-based approach where state logic is expressed as composable resource hooks that can be rendered and subscribed within React components [packages/store/src/useAui.ts:1-20]().

State flows unidirectionally from runtime implementations through the store to React components. The store exposes `AssistantClient` abstractions, which encapsulate state containers with typed methods and metadata via module augmentation [api-surface/assistant-ui__store.ts:5-11]().

### Store Layer in System Architecture

The following diagram illustrates how the store bridges the gap between low-level reactive primitives and the high-level React UI.

**System Architecture Layers**

```mermaid
graph TB
    subgraph "Layer 1: Foundation (@assistant-ui/store)"
        Store["@assistant-ui/store"]
        Tap["@assistant-ui/tap"]
        StoreHooks["useAuiState / useAuiEvent"]
        Store -->|powers| Tap
    end

    subgraph "Layer 2: Runtime Layer (@assistant-ui/core)"
        Core["ThreadRuntime, MessageRuntime, ComposerRuntime"]
        Bindings["ThreadRuntimeCoreBinding"]
    end

    subgraph "Layer 3: React Bindings (@assistant-ui/react)"
        ReactHooks["useAui()"]
        Providers["AuiProvider"]
    end

    subgraph "External Backends"
        Backend["Backend Adapters (AI SDK, LangGraph, Custom)"]
    end

    Backend -->|"push updates"| Core
    Core -->|"writes to"| Store
    Tap -->|"subscription infrastructure"| Store
    Store -->|"subscribes"| ReactHooks
    ReactHooks -->|"used by"| Providers
    Providers -->|"provides context to"| UI
```

Sources: [packages/store/src/index.ts:1-52](), [packages/tap/src/hooks/useTapRoot.ts:160-250](), [packages/store/src/utils/react-assistant-context.tsx:30-35]().

---

## Core Concepts

### AssistantClient

The primary interface for interacting with the store is the `AssistantClient`. It provides methods for reading state slices, subscribing to updates, and executing scoped actions. `AssistantClient` is designed to be an immutable and stable reference so that its usage in React components does not induce unnecessary re-renders. Its internal type is extended by scope-specific client schemas through module augmentation for strong typing and extensibility [api-surface/assistant-ui__store.ts:5-11](), [packages/store/src/useAui.ts:125-141]().

`AssistantClientAccessor<K>` defines the shape of an accessor to a client scope `K`, combining client methods with metadata fields like `"source"`, `"query"`, and `"name"`. This accessor is a function returning methods for the scope and carries metadata for tracking event delivery and state [api-surface/assistant-ui__store.ts:13-23]().

### Scope System

The store uses a scope-based modular architecture. Different organizational pieces of application state are exposed as separate scopes, such as `thread`, `message`, and `composer`. Each scope corresponds to a client with methods to access and mutate the state for that domain.

Scopes are enumerated in the `ScopeRegistry` and typed via `ClientSchemas`. They can be standard client elements or derived elements that compute state based on other clients [api-surface/assistant-ui__store.ts:199-201](), [packages/store/src/useAui.ts:77-101]().

| Scope Name | Implementation / Source      | Purpose                            |
|------------|-----------------------------|----------------------------------|
| `thread`   | `ThreadRuntime`              | Current conversation thread state and logic |
| `message`  | `MessageRuntime`             | Individual message state and attachments     |
| `composer` | `ComposerRuntime`            | State for composing new messages and inputs  |

The `useAui()` hook automatically applies "transform scopes" to dynamically inject or modify scopes based on configured logic or dependencies. This allows clients to augment or compose their child scopes seamlessly within the assistant client tree [packages/store/src/useAui.ts:77-101]().

Sources: [api-surface/assistant-ui__store.ts:13-23](), [api-surface/assistant-ui__store.ts:199-201](), [packages/store/src/useAui.ts:77-101]().

---

## State Access Patterns

### `useAui` Hook

`useAui()` is the primary React hook for obtaining the current assistant client scoped accessors. It receives an object describing desired scopes and returns a proxied client with those scopes bound. This hook internally manages event receivers and filters delivery against the subscribing provider's committed bindings [packages/store/src/useAui.ts:125-220]().

When used without arguments, `useAui()` returns the root client from the nearest context [packages/store/src/utils/react-assistant-context.tsx:30-35](). 

The hook enforces strict subscription to scope availability and throws in development when attempting to access unavailable scopes [packages/store/src/useAui.ts:169-173]().

### `useAuiState` Hook

`useAuiState()` enables React components to subscribe to arbitrary slices of the assistant state by specifying a selector function. It leverages `useSyncExternalStore` internally to subscribe to store updates and only trigger re-renders when the selected state changes, optimizing React rendering performance [packages/store/src/useAuiState.ts:1-12]().

### `useAuiEvent` Hook

For event-driven semantics, `useAuiEvent()` subscribes to assistant events on component mount and cleans up listeners on unmount. It accepts event selectors that can scope event delivery to specific state slices or global events, leveraging the assistant client's event forwarding and filtering features [packages/store/src/useAuiEvent.ts:1-20]().

Sources: [packages/store/src/useAui.ts:125-220](), [packages/store/src/useAuiState.ts:1-12](), [packages/store/src/useAuiEvent.ts:1-20](), [packages/store/src/utils/react-assistant-context.tsx:30-35]().

---

## The Tap Framework (@assistant-ui/tap)

The `@assistant-ui/tap` package is the reactive engine powering the store state system. It is a standalone execution environment supporting composable reactive resources rendered and subscribed through fibers [packages/tap/src/core/ResourceFiber.ts:1-20]().

### Update Scheduling

Tap manages updates through an `UpdateScheduler` class which batches render updates and flushes them on a macrotask boundary using `MessageChannel` (or `setTimeout` fallback). This scheduling ensures efficient aggregation of state updates, minimizing wasted renders [packages/tap/src/core/scheduler.ts:19-59](), [packages/tap/src/core/scheduler.ts:134-155]().

### Resource Fibers

At the core is the `ResourceFiber` abstraction:
- Represents a discrete reactive computation unit with hook state [packages/tap/src/core/types.ts:90-118]().
- Manages lifecycle from render through commit, supporting concurrent render capabilities [packages/tap/src/core/ResourceFiber.ts:22-100]().
- Tracks effects and reducers for batching state updates and rollback support [packages/tap/src/core/helpers/root.ts:42-115]().

`useTapRoot` creates the root resource fiber, exposing an immutable store handle supporting subscription and re-rendering through React state hooks [packages/tap/src/hooks/useTapRoot.ts:160-250](). 

The `resource()` function wraps a hook into a resource element object used to instantiate fibers and track dependencies [packages/tap/src/core/types.ts:1-6]().

### Store Primitives

- **`useClientResource`** is a primitive hook that wraps a `ResourceElement`, providing a stable proxy that resolves to the client methods [packages/store/src/useClientResource.ts:1-12]().
- **`Derived`** creates derived client scopes by mapping a root client to new computed client scopes bound inside the main client accessor [packages/store/src/Derived.ts:1-20]().

Together, these primitives form the basis of the complex reactive binding system used by assistant-ui.

Sources: [packages/tap/src/core/scheduler.ts:19-155](), [packages/tap/src/hooks/useTapRoot.ts:160-250](), [packages/tap/src/core/types.ts:1-118](), [packages/store/src/Derived.ts:1-20]().

---

## Store Integration Map

This diagram maps the main store abstractions to their code entities and how they connect between core implementations and React consumable primitives.

**Code Entity Mapping**

```mermaid
graph LR
    subgraph "Store Interface (ScopeRegistry)"
        T["thread"]
        M["message"]
        C["composer"]
    end

    subgraph "Reactive Engine (@assistant-ui/tap)"
        TRoot["useTapRoot"]
        Sched["UpdateScheduler"]
        Res["resource()"]
    end

    subgraph "React Layer (@assistant-ui/store)"
        AP["AuiProvider"]
        UA["useAui"]
        UAS["useAuiState"]
    end

    TRoot --> Sched
    Res --> TRoot
    UA --> TRoot
    AP -- provides --> UA
    UAS -- subscribes to --> T
```

Sources: [packages/store/src/index.ts:1-52](), [packages/tap/src/core/scheduler.ts:19-59](), [packages/tap/src/hooks/useTapRoot.ts:160-250]().

---

## Context Provider: `AuiProvider`

`AuiProvider` is the React context provider component that encapsulates the assistant client context for React subtree consumers. It accepts configuration via an `AuiConfig` object or an existing `AssistantClient` value to extend.

The provider creates or extends an assistant client from the configuration and exposes it via React context to descendants using the `AssistantContext`. It supports ref forwarding to expose the underlying AssistantClient instance and handles client lifecycle management [api-surface/assistant-ui__store.ts:81-103]().

Sources: [api-surface/assistant-ui__store.ts:81-103](), [packages/store/src/AuiProvider.tsx:1-50]().

---

## Summary

- `@assistant-ui/store` supplies the foundation of reactive state management, built on top of the `@assistant-ui/tap` framework.
- It introduces `AssistantClient`s that encapsulate typed state scopes, offering stable and granular data access.
- The Tap framework provides a React-compatible hook runtime decoupled from DOM rendering, enabling optimized rerendering and batching.
- The architecture ensures that state updates from AI runtimes propagate efficiently to the UI while maintaining stable object identities to prevent unnecessary React renders.

Sources: [packages/store/src/index.ts:1-52](), [packages/tap/src/core/types.ts:1-118](), [packages/store/src/useAui.ts:1-220]().

---

# Page: Component Primitives System

# Component Primitives System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/docs/samples/chain-of-thought-primitive.tsx](apps/docs/components/docs/samples/chain-of-thought-primitive.tsx)
- [apps/docs/content/docs/(reference)/api-reference/model-context/context.mdx](apps/docs/content/docs/(reference)/api-reference/model-context/context.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/attachment.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/attachment.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/composer.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/composer.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/error.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/error.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/message-part.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/message-part.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/message.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/message.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/thread.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/thread.mdx)
- [apps/docs/content/docs/(reference)/api-reference/tools/rendering.mdx](apps/docs/content/docs/(reference)/api-reference/tools/rendering.mdx)
- [apps/docs/content/docs/guides/chain-of-thought.mdx](apps/docs/content/docs/guides/chain-of-thought.mdx)
- [apps/docs/content/docs/primitives/chain-of-thought.mdx](apps/docs/content/docs/primitives/chain-of-thought.mdx)
- [apps/docs/content/docs/primitives/composer.mdx](apps/docs/content/docs/primitives/composer.mdx)
- [apps/docs/content/docs/primitives/message.mdx](apps/docs/content/docs/primitives/message.mdx)
- [apps/docs/content/docs/ui/part-grouping.mdx](apps/docs/content/docs/ui/part-grouping.mdx)
- [apps/docs/content/docs/ui/reasoning.mdx](apps/docs/content/docs/ui/reasoning.mdx)
- [apps/docs/content/docs/ui/tool-group.mdx](apps/docs/content/docs/ui/tool-group.mdx)
- [examples/with-chain-of-thought/app/MyThread.tsx](examples/with-chain-of-thought/app/MyThread.tsx)
- [examples/with-generative-ui/components/assistant-message-gui.tsx](examples/with-generative-ui/components/assistant-message-gui.tsx)
- [packages/core/src/react/primitives/message/MessageGroupedParts.tsx](packages/core/src/react/primitives/message/MessageGroupedParts.tsx)
- [packages/core/src/react/primitives/message/MessageParts.tsx](packages/core/src/react/primitives/message/MessageParts.tsx)
- [packages/core/src/react/types/scopes/tools.ts](packages/core/src/react/types/scopes/tools.ts)
- [packages/core/src/react/utils/groupParts.ts](packages/core/src/react/utils/groupParts.ts)
- [packages/core/src/tests/groupParts.test.ts](packages/core/src/tests/groupParts.test.ts)
- [packages/react/src/context/providers/AttachmentByIndexProvider.tsx](packages/react/src/context/providers/AttachmentByIndexProvider.tsx)
- [packages/react/src/context/providers/MessageByIndexProvider.tsx](packages/react/src/context/providers/MessageByIndexProvider.tsx)
- [packages/react/src/context/providers/MessageProvider.tsx](packages/react/src/context/providers/MessageProvider.tsx)
- [packages/react/src/context/providers/PartByIndexProvider.tsx](packages/react/src/context/providers/PartByIndexProvider.tsx)
- [packages/react/src/context/providers/TextMessagePartProvider.tsx](packages/react/src/context/providers/TextMessagePartProvider.tsx)
- [packages/react/src/context/providers/ThreadListItemProvider.tsx](packages/react/src/context/providers/ThreadListItemProvider.tsx)
- [packages/react/src/legacy-runtime/AssistantRuntimeProvider.tsx](packages/react/src/legacy-runtime/AssistantRuntimeProvider.tsx)
- [packages/react/src/primitives/actionBar/ActionBarRoot.tsx](packages/react/src/primitives/actionBar/ActionBarRoot.tsx)
- [packages/react/src/primitives/branchPicker/BranchPickerCount.tsx](packages/react/src/primitives/branchPicker/BranchPickerCount.tsx)
- [packages/react/src/primitives/branchPicker/BranchPickerNumber.tsx](packages/react/src/primitives/branchPicker/BranchPickerNumber.tsx)
- [packages/react/src/primitives/composer/ComposerAttachmentDropzone.test.tsx](packages/react/src/primitives/composer/ComposerAttachmentDropzone.test.tsx)
- [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx](packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx)
- [packages/react/src/primitives/composer/ComposerAttachments.tsx](packages/react/src/primitives/composer/ComposerAttachments.tsx)
- [packages/react/src/primitives/composer/ComposerCompactContext.tsx](packages/react/src/primitives/composer/ComposerCompactContext.tsx)
- [packages/react/src/primitives/composer/ComposerInput.test.tsx](packages/react/src/primitives/composer/ComposerInput.test.tsx)
- [packages/react/src/primitives/composer/ComposerInput.tsx](packages/react/src/primitives/composer/ComposerInput.tsx)
- [packages/react/src/primitives/composer/ComposerRoot.test.tsx](packages/react/src/primitives/composer/ComposerRoot.test.tsx)
- [packages/react/src/primitives/composer/ComposerRoot.tsx](packages/react/src/primitives/composer/ComposerRoot.tsx)
- [packages/react/src/primitives/message/MessageAttachments.tsx](packages/react/src/primitives/message/MessageAttachments.tsx)
- [packages/react/src/primitives/message/MessageParts.tsx](packages/react/src/primitives/message/MessageParts.tsx)
- [packages/react/src/primitives/message/MessagePartsGrouped.tsx](packages/react/src/primitives/message/MessagePartsGrouped.tsx)
- [packages/react/src/primitives/message/MessageRoot.tsx](packages/react/src/primitives/message/MessageRoot.tsx)
- [packages/react/src/primitives/thread/ThreadMessages.tsx](packages/react/src/primitives/thread/ThreadMessages.tsx)
- [packages/react/src/primitives/thread/ThreadViewport.tsx](packages/react/src/primitives/thread/ThreadViewport.tsx)
- [packages/react/src/primitives/threadList/ThreadListItems.tsx](packages/react/src/primitives/threadList/ThreadListItems.tsx)

</details>



## Purpose and Scope

This document describes the primitive-based component architecture implemented in `@assistant-ui/react`. These component primitives provide unstyled, headless building blocks designed to expose the core UI logic and state management for AI chat experiences, enabling developers to build custom-styled interfaces while leveraging consistent behaviors and state integration.

The primitives are implemented using React and connect to reactive state from the `@assistant-ui/store` package. They encapsulate accessibility, keyboard interactions, scroll anchoring, hover states, and message composition logic, while delegating styling to the developer.

For complementary topics, see:

- [State Management (2.1)](2.1) – Reactive store integration and hooks
- [React Hooks API (2.3)](2.3) – Hook-based functional access to runtime data
- [Pre-built Components and Registry (5.6)](5.6) – Styled, ready-to-use components built on top of primitives

---

## Architecture Overview

The component primitives system is organized into logical namespaces that correspond to key UI domains within the assistant chat UI. Each namespace exports a set of headless React primitives — unstyled components exposing behavior and state integration.

The core namespaces and their responsibilities include:

- **ThreadPrimitive:** Manages thread-level concerns such as the message list viewport and scrolling.
- **MessagePrimitive:** Handles individual message rendering, including hover interactions and message parts.
- **ComposerPrimitive:** Provides components for user input and message composition, such as form containers and rich text inputs.
- **ActionBarPrimitive:** Contains UI elements related to message-level actions like copy, edit, reload.
- **ThreadListPrimitive:** Manages display and interaction with lists of threads.

These primitives use composition and ref forwarding extensively, enabling complex yet customizable UI structures.

### Package Export Hierarchy

```mermaid
graph TD
    IndexTS["packages/react/src/index.ts"]

    subgraph "Thread Primitives"
        ThreadIdx["primitives/thread/index.ts"]
        ThreadViewport["ThreadViewport.tsx"]
        ThreadMessages["ThreadMessages.tsx"]
    end

    subgraph "Message Primitives"
        MessageIdx["primitives/message/index.ts"]
        MessageRoot["MessageRoot.tsx"]
        MessageParts["MessageParts.tsx"]
        MessageGroupedParts["MessagePartsGrouped.tsx"]
    end

    subgraph "Composer Primitives"
        ComposerIdx["primitives/composer/index.ts"]
        ComposerRoot["ComposerRoot.tsx"]
        ComposerInput["ComposerInput.tsx"]
        ComposerSend["ComposerSend.tsx"]
    end

    subgraph "Action Bar Primitives"
        ActionBarIdx["primitives/actionBar/index.ts"]
        ActionBarRoot["ActionBarRoot.tsx"]
    end

    subgraph "Thread List Primitives"
        ThreadListIdx["primitives/threadList/index.ts"]
        ThreadListRoot["ThreadListRoot.tsx"]
        ThreadListNew["ThreadListNew.tsx"]
        ThreadListItemIdx["primitives/threadListItem/index.ts"]
    end

    IndexTS -->|"export * as ThreadPrimitive"| ThreadIdx
    IndexTS -->|"export * as MessagePrimitive"| MessageIdx
    IndexTS -->|"export * as ComposerPrimitive"| ComposerIdx
    IndexTS -->|"export * as ActionBarPrimitive"| ActionBarIdx
    IndexTS -->|"export * as ThreadListPrimitive"| ThreadListIdx

    ThreadIdx --> ThreadViewport
    ThreadIdx --> ThreadMessages

    MessageIdx --> MessageRoot
    MessageIdx --> MessageParts
    MessageIdx --> MessageGroupedParts

    ComposerIdx --> ComposerRoot
    ComposerIdx --> ComposerInput

    ThreadListIdx --> ThreadListRoot
    ThreadListIdx --> ThreadListNew
    ThreadListIdx --> ThreadListItemIdx
```

### Component File Organization

| Namespace            | Directory              | Key Components                         |
|----------------------|------------------------|----------------------------------------|
| `ThreadPrimitive`    | `primitives/thread/`   | `Viewport`, `Messages`, `ScrollToBottom` |
| `MessagePrimitive`   | `primitives/message/`  | `Root`, `Parts`, `GroupedParts`        |
| `ComposerPrimitive`  | `primitives/composer/` | `Root`, `Input`, `Send`, `Attachments` |
| `ActionBarPrimitive` | `primitives/actionBar/`| `Root`, `Copy`, `Edit`, `Reload`       |

### Primitive Component Pattern

The primitives follow a headless design pattern focused on behavior and state integration:

- Render semantic elements (`div`, `form`, `textarea`, etc.) wrapped with the utility `Primitive.*` helpers to normalize behavior.
- Use `useAuiState` to subscribe to reactive state selectors and `useAui` for invoking runtime actions [packages/react/src/primitives/message/MessageRoot.tsx:11-12]().
- Implement detailed features like hover tracking [packages/react/src/primitives/message/MessageRoot.tsx:24-55](), keyboard event handling [packages/react/src/primitives/composer/ComposerInput.tsx:159-215](), automatic scrolling [packages/react/src/primitives/thread/ThreadViewport.tsx:164-169](), and scroll anchoring.
- Use `useComposedRefs` to compose multiple refs for native DOM element manipulation [packages/react/src/primitives/composer/ComposerInput.tsx:194]().

Example: `MessagePrimitive.Root` tracks hover state and conditional registration as a “top-anchor” for scroll anchoring based on viewport config [packages/react/src/primitives/message/MessageRoot.tsx:200-218]().

---

## Core Concepts

### What Are Primitives?

Primitives are unstyled react components exposing essential UI state and behavior—but no styles. They tie tightly into the runtime's reactive store system to reflect live data and enable interactions.

| Feature                   | Component / Hook                         | Description                                |
|---------------------------|-----------------------------------------|--------------------------------------------|
| **Read state**             | `useAuiState((s) => s.message.id)`      | Selectively read state for re-rendering [packages/react/src/primitives/message/MessageRoot.tsx:135]()   |
| **Write state**            | `const aui = useAui(); aui.message.setIsHovering(true)` | Mutate state to trigger UI updates [packages/react/src/primitives/message/MessageRoot.tsx:31]()    |
| **Hover tracking**         | `useIsHoveringRef()`                     | Track mouse hover status on message container [packages/react/src/primitives/message/MessageRoot.tsx:24]() |
| **Auto scroll**            | `useThreadViewportAutoScroll()`         | Auto scroll viewport when new messages arrive [packages/react/src/primitives/thread/ThreadViewport.tsx:164]() |
| **Keyboard management**    | `ComposerPrimitiveInput` handlers        | Submit messages on various key combos [packages/react/src/primitives/composer/ComposerInput.tsx:179-190]()      |

---

### State Integration Overview

```mermaid
graph TD
    Component["Primitive Component<br>(e.g., MessagePrimitiveRoot)"]

    subgraph "Read State Path"
      useAuiState["useAuiState(selector)"]
      Selector["Selector Function<br>(e.g., s => s.message.id)"]
      AssistantState["Assistant Reactive State"]
    end

    subgraph "Write State Path"
      useAui["useAui()"]
      AuiClient["AssistantClient"]
      RuntimeMethod["MessageClient Methods<br>(e.g., setIsHovering)"]
    end
    
    subgraph "State System"
      Store["Reactive Store (Zustand)"]
      ThreadRuntime["ThreadRuntime"]
      MessageRuntime["MessageRuntime"]
    end

    Component -->|"read"| useAuiState
    useAuiState --> Selector
    Selector --> AssistantState
    AssistantState --> Store
    
    Component -->|"write"| useAui
    useAui --> AuiClient
    AuiClient --> RuntimeMethod
    RuntimeMethod --> MessageRuntime
    
    Store --> ThreadRuntime
    Store --> MessageRuntime
```

Example in `MessagePrimitiveRoot`:

```typescript
const messageId = useAuiState((s) => s.message.id); // [packages/react/src/primitives/message/MessageRoot.tsx:135]
```

---

## Primitive Families

### Thread Primitives

Handle the thread-level rendering context, including message list viewport and scrolling.

#### ThreadPrimitive.Viewport

- **Component:** `ThreadPrimitiveViewport`  
- **File:** `packages/react/src/primitives/thread/ThreadViewport.tsx` [211-222]()

This component is a scrollable container for messages with advanced auto-scroll behavior and scroll anchoring modes.

**Key Props:** [packages/react/src/primitives/thread/ThreadViewport.tsx:31-87]()

| Prop                         | Type                   | Default                | Description                                    |
|------------------------------|------------------------|------------------------|------------------------------------------------|
| `turnAnchor`                 | `"top" | "bottom"`     | `"bottom"`             | Controls scroll anchoring behavior; top anchors user messages for focused reading, bottom is classic chat style. |
| `autoScroll`                 | `boolean`              | Based on `turnAnchor`  | When true, auto scrolls viewport on new messages. |
| `scrollToBottomOnRunStart`   | `boolean`              | `true`                 | Scroll to bottom when a new AI run starts.    |
| `scrollToBottomOnInitialize` | `boolean`              | `true`                 | Scroll at first thread load.                   |
| `scrollToBottomOnThreadSwitch` | `boolean`            | `true`                 | Scroll on switching threads.                   |
| `topAnchorMessageClamp`      | Object                 | `{ tallerThan: "10em", visibleHeight: "6em" }` | Clamps tall user messages in top-anchor mode. |

**Implementation Overview:**

```mermaid
graph TD
    ThreadViewport["ThreadPrimitiveViewport Component"]
    ViewportProvider["ThreadPrimitiveViewportProvider Context"]
    ViewportScrollable["ThreadPrimitiveViewportScrollable Component"]
    AutoScrollRef["useThreadViewportAutoScroll Hook"]
    ViewportSizeRef["useViewportSizeRef Hook"]
    ViewportElementRef["useViewportElementRef Hook"]
    ThreadViewportStore["useThreadViewportStore (Zustand)"]
    PrimitiveDiv["Primitive.div (Base Element)"]

    ThreadViewport --> ViewportProvider
    ViewportProvider --> ViewportScrollable
    ViewportScrollable --> AutoScrollRef
    ViewportScrollable --> ViewportSizeRef
    ViewportScrollable --> ViewportElementRef
    ViewportScrollable --> PrimitiveDiv
    ViewportSizeRef --> ThreadViewportStore
```

This component handles the intricacies of scroll anchoring, viewport size tracking, and auto-scroll triggers, making thread message display smooth and responsive [packages/react/src/primitives/thread/ThreadViewport.tsx:149-190]().

---

#### ThreadPrimitive.Messages

- **Re-export:** from `@assistant-ui/core/react`
- **File:** `packages/react/src/primitives/thread/ThreadMessages.tsx` [1-9]()

Renders the sequence of messages within the thread.

---

### Message Primitives

Control individual message rendering and interaction.

#### MessagePrimitive.Root

- **Component:** `MessagePrimitiveRoot`
- **File:** `packages/react/src/primitives/message/MessageRoot.tsx` [200-221]()

`MessagePrimitive.Root` is the root container for each message. It manages hover state for UI interactions (e.g., showing actions) [packages/react/src/primitives/message/MessageRoot.tsx:24-55]() and coordinates with the thread viewport for scroll anchoring in `"top"` turnAnchor mode [packages/react/src/primitives/message/MessageRoot.tsx:140-175]().

**Core responsibilities:**

- Tracks whether the message is hovered to toggle visibility of action bars [packages/react/src/primitives/message/MessageRoot.tsx:31-34]().
- Registers DOM nodes as anchor or target points in the viewport scroll anchoring system [packages/react/src/primitives/message/MessageRoot.tsx:81-118]().
- Adds data attributes for message id and top-anchor status [packages/react/src/primitives/message/MessageRoot.tsx:170-172]().

```mermaid
graph TD
    MessagePrimitiveRoot["MessagePrimitive.Root Component"]
    useIsHoveringRef["useIsHoveringRef() - tracks mouse hover state"]
    ThreadViewportStore["useThreadViewportStore() - viewport state management"]
    useTopAnchorUserRef["Registers as top-anchor user message when applicable"]
    useTopAnchorTargetRef["Registers as top-anchor assistant message when applicable"]
```

It conditionally renders different internal implementations depending on whether `turnAnchor="top"` is active [packages/react/src/primitives/message/MessageRoot.tsx:208-218]().

---

#### MessagePrimitive.Parts

- **Component:** `MessagePrimitiveParts`
- **File:** `packages/react/src/primitives/message/MessageParts.tsx` [34-73]() (Web wrapper), `packages/core/src/react/primitives/message/MessageParts.tsx` [198-250]() (Core)

Renders individual parts of a message such as text, images, tool calls, and reasoning.

- Provides sensible web defaults (e.g., text with newline preservation and in-progress indicators) [packages/react/src/primitives/message/MessageParts.tsx:14-25]().
- Supports customizable components by allowing users to pass a partial component map [packages/react/src/primitives/message/MessageParts.tsx:43-72]().
- Supports both preset and custom renderers for tool calls, images, files, and other part types [packages/core/src/react/primitives/message/MessageParts.tsx:206-233]().
- Allows children as a render function, accepting the message part directly for inline branching and dynamic content rendering [packages/core/src/react/primitives/message/MessageParts.tsx:240-249]().

---

#### MessagePrimitive.GroupedParts

- **Component:** `MessagePrimitiveGroupedParts`
- **File:** `packages/core/src/react/primitives/message/MessageGroupedParts.tsx` [1-132]() (Internal logic in `packages/core/src/react/primitives/message/MessageParts.tsx` [112-171]())

An advanced component enabling message parts grouping using arbitrary keying functions.

- Supports grouping by part type (tool calls, reasoning) [packages/core/src/react/primitives/message/MessageParts.tsx:134-156]().
- The `children` prop is a render function invoked for each group node or individual part.
- Supports "Chain of Thought" grouping where tool calls and reasoning are grouped together [packages/core/src/react/primitives/message/MessageParts.tsx:119-133]().

---

### Composer Primitives

User interface components for composing and sending messages.

#### ComposerPrimitive.Input

- **Component:** `ComposerPrimitiveInput`
- **File:** `packages/react/src/primitives/composer/ComposerInput.tsx` [148-215]()

A rich textarea input with features:

- Auto-resizing textarea via `react-textarea-autosize` [packages/react/src/primitives/composer/ComposerInput.tsx:18-21]().
- Configurable submit modes: `"enter"`, `"ctrlEnter"`, `"none"` [packages/react/src/primitives/composer/ComposerInput.tsx:85-109]().
- Handles IME composition properly to avoid input reset [packages/react/src/primitives/composer/ComposerInput.tsx:196]().
- Supports paste to attach file uploads [packages/react/src/primitives/composer/ComposerInput.tsx:169]().
- Integrates knowledge of touch devices to conditionally insert newline on Enter [packages/react/src/primitives/composer/ComposerInput.tsx:181-189]().
- Focus management hooks to auto-focus on run start, scroll-to-bottom, and thread switches [packages/react/src/primitives/composer/ComposerInput.tsx:58-69]().

---

#### ComposerPrimitive.Root

- **Component:** `ComposerPrimitiveRoot`
- **File:** `packages/react/src/primitives/composer/ComposerRoot.tsx` [80-136]()

Wraps the composer input inside a `form` element that:

- Intercepts submission and invokes the composer's `send()` action [packages/react/src/primitives/composer/ComposerRoot.tsx:99-104]().
- Supports a compact mode that reduces UI height when input is single line and no attachments/quotes are present [packages/react/src/primitives/composer/ComposerRoot.tsx:88-97]().
- Focuses the input on click anywhere in the form, except on interactive child elements [packages/react/src/primitives/composer/ComposerRoot.tsx:106-123]().

---

#### ComposerPrimitive.AttachmentDropzone

- **Component:** `ComposerPrimitiveAttachmentDropzone`
- **File:** `packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx` [26-132]()

A drag-and-drop zone for attaching files to the composer.

- Prevents default browser drop navigation [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:35-47]().
- Handles drag enter, drag over, drag leave, and drop event lifecycles [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:102-114]().
- Checks runtime capabilities for attachments, disabling drop if unsupported [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:40-43]().
- Calls `aui.composer.addAttachment()` for each dropped file [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:88]().

---

### Action Bar Primitives

Message action UI elements such as copy, edit, and reload buttons.

#### ActionBarPrimitive.Root

- **Component:** `ActionBarPrimitiveRoot`
- **File:** `packages/react/src/primitives/actionBar/ActionBarRoot.tsx` [67-110]()

Manages visibility state of message action bars.

- Can hide the bar when the thread is running (`hideWhenRunning`) [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:27]().
- Supports auto-hide modes (`always`, `not-last`, `never`) [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:35]().
- Supports floating mode behavior to float action bars when hidden but focused [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:43]().
- Uses an interaction lock system to keep bars visible during user interaction [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:73-88]().

---

## Composition Patterns

### Typical Component Hierarchy

A typical assembly of primitives in an application looks like:

```mermaid
graph TD
    AssistantRuntimeProvider["AssistantRuntimeProvider"]
    ThreadRoot["ThreadPrimitive.Root"]
    ThreadViewport["ThreadPrimitive.Viewport"]
    ThreadMessages["ThreadPrimitive.Messages"]
    MessageRoot["MessagePrimitive.Root"]
    MessageParts["MessagePrimitive.Parts"]
    ComposerRoot["ComposerPrimitive.Root"]
    ComposerInput["ComposerPrimitive.Input"]

    AssistantRuntimeProvider --> ThreadRoot
    ThreadRoot --> ThreadViewport
    ThreadViewport --> ThreadMessages
    ThreadMessages --> MessageRoot
    MessageRoot --> MessageParts
    ThreadViewport --> ComposerRoot
    ComposerRoot --> ComposerInput
```

This order provides a smooth data flow from runtime through thread, message list, individual messages, down to message parts and the composer input. Each primitive subscribes to only the relevant slices of reactive state.

---

## Summary

The `@assistant-ui/react` Component Primitives system delivers a comprehensive headless component architecture, offering:

- **ThreadPrimitive:** Controls thread viewport, message scrolling, and anchoring [packages/react/src/primitives/thread/ThreadViewport.tsx:211]().
- **MessagePrimitive:** Provides individual message containers and sophisticated part rendering [packages/react/src/primitives/message/MessageRoot.tsx:200]().
- **ComposerPrimitive:** Supplies input forms, rich text inputs, and attachment UI [packages/react/src/primitives/composer/ComposerRoot.tsx:80]().
- **ActionBarPrimitive:** Creates context-aware action bars with advanced visibility controls [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:67]().

All primitives tightly couple to the reactive store system (`@assistant-ui/store`), exposing stable behaviors and interaction hooks.

---

# Additional Visualization: Natural Language to Code Entities

```mermaid
graph TD
    NL_ThreadViewport["Thread Viewport UI Concept"]
    NL_MessageRoot["Individual Message Container"]
    NL_ComposerInput["Message Composition Input"]

    Code_ThreadPrimitiveViewport["ThreadPrimitiveViewport (primitives/thread/ThreadViewport.tsx)"]
    Code_MessagePrimitiveRoot["MessagePrimitiveRoot (primitives/message/MessageRoot.tsx)"]
    Code_ComposerPrimitiveInput["ComposerPrimitiveInput (primitives/composer/ComposerInput.tsx)"]

    NL_ThreadViewport --> Code_ThreadPrimitiveViewport
    NL_MessageRoot --> Code_MessagePrimitiveRoot
    NL_ComposerInput --> Code_ComposerPrimitiveInput
```

```mermaid
graph TD
    System_Store["Reactive Assistant Store (zustand)"]
    System_Runtime["Runtime Actions and Methods"]

    Code_useAuiState["useAuiState(selector) - read state"]
    Code_useAui["useAui() - invoke actions"]

    Component_Primitives["Component Primitives (Thread, Message, Composer)"]

    System_Store --> Code_useAuiState
    System_Runtime --> Code_useAui

    Component_Primitives --> Code_useAuiState
    Component_Primitives --> Code_useAui
```

---

**Sources:**  
- [packages/react/src/primitives/thread/ThreadViewport.tsx]()  
- [packages/react/src/primitives/thread/ThreadMessages.tsx]()  
- [packages/react/src/primitives/message/MessageRoot.tsx]()  
- [packages/core/src/react/primitives/message/MessageParts.tsx]()  
- [packages/react/src/primitives/message/MessageParts.tsx]()
- [packages/react/src/primitives/composer/ComposerRoot.tsx]()  
- [packages/react/src/primitives/composer/ComposerInput.tsx]()  
- [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx]()  
- [packages/react/src/primitives/actionBar/ActionBarRoot.tsx]()  
- [packages/react/src/legacy-runtime/AssistantRuntimeProvider.tsx:50-63]()  
- [packages/react/src/context/providers/MessageProvider.tsx:10-20]()

---

# Page: React Hooks API

# React Hooks API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/assistant-frame-tool-cancellation.md](.changeset/assistant-frame-tool-cancellation.md)
- [.changeset/thread-root-escape-jsdoc.md](.changeset/thread-root-escape-jsdoc.md)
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
- [apps/docs/app/(docs)/docs/layout.tsx](apps/docs/app/(docs)/docs/layout.tsx)
- [apps/docs/components/docs/contexts/sidebar.tsx](apps/docs/components/docs/contexts/sidebar.tsx)
- [apps/docs/components/docs/fumadocs/card.tsx](apps/docs/components/docs/fumadocs/card.tsx)
- [apps/docs/components/docs/fumadocs/install/package-manager-tabs.tsx](apps/docs/components/docs/fumadocs/install/package-manager-tabs.tsx)
- [apps/docs/components/docs/layout/docs-footer.tsx](apps/docs/components/docs/layout/docs-footer.tsx)
- [apps/docs/components/docs/layout/docs-root-layout.tsx](apps/docs/components/docs/layout/docs-root-layout.tsx)
- [apps/docs/components/docs/layout/sidebar-content.tsx](apps/docs/components/docs/layout/sidebar-content.tsx)
- [apps/docs/components/docs/primitives-type-table-client.tsx](apps/docs/components/docs/primitives-type-table-client.tsx)
- [apps/docs/content/docs/(reference)/api-reference/external-store/runtime.mdx](apps/docs/content/docs/(reference)/api-reference/external-store/runtime.mdx)
- [apps/docs/content/docs/(reference)/api-reference/hooks/primitives.mdx](apps/docs/content/docs/(reference)/api-reference/hooks/primitives.mdx)
- [apps/docs/content/docs/(reference)/api-reference/tools/status.mdx](apps/docs/content/docs/(reference)/api-reference/tools/status.mdx)
- [apps/docs/content/docs/(reference)/api-reference/voice/session.mdx](apps/docs/content/docs/(reference)/api-reference/voice/session.mdx)
- [apps/docs/lib/docs-neighbours.ts](apps/docs/lib/docs-neighbours.ts)
- [apps/docs/styles/fumadocs.css](apps/docs/styles/fumadocs.css)
- [packages/core/src/model-context/frame/host.test.ts](packages/core/src/model-context/frame/host.test.ts)
- [packages/core/src/model-context/frame/host.ts](packages/core/src/model-context/frame/host.ts)
- [packages/core/src/model-context/frame/provider.test.ts](packages/core/src/model-context/frame/provider.test.ts)
- [packages/core/src/model-context/frame/provider.ts](packages/core/src/model-context/frame/provider.ts)
- [packages/core/src/model-context/frame/types.ts](packages/core/src/model-context/frame/types.ts)
- [packages/core/src/model-context/registry.test.ts](packages/core/src/model-context/registry.test.ts)
- [packages/core/src/model-context/registry.ts](packages/core/src/model-context/registry.ts)
- [packages/core/src/runtime/branch/external-thread-branch-adapter.ts](packages/core/src/runtime/branch/external-thread-branch-adapter.ts)
- [packages/core/src/subscribable/subscribable.test.ts](packages/core/src/subscribable/subscribable.test.ts)
- [packages/core/src/subscribable/subscribable.ts](packages/core/src/subscribable/subscribable.ts)
- [packages/core/src/utils/composite-context-provider.test.ts](packages/core/src/utils/composite-context-provider.test.ts)
- [packages/core/src/utils/composite-context-provider.ts](packages/core/src/utils/composite-context-provider.ts)
- [packages/react/src/primitives/actionBar/ActionBarCopy.tsx](packages/react/src/primitives/actionBar/ActionBarCopy.tsx)
- [packages/react/src/primitives/actionBar/ActionBarStopSpeaking.tsx](packages/react/src/primitives/actionBar/ActionBarStopSpeaking.tsx)
- [packages/react/src/primitives/branchPicker/BranchPickerRoot.tsx](packages/react/src/primitives/branchPicker/BranchPickerRoot.tsx)
- [packages/react/src/primitives/thread/ThreadRoot.test.tsx](packages/react/src/primitives/thread/ThreadRoot.test.tsx)
- [packages/react/src/primitives/thread/ThreadRoot.tsx](packages/react/src/primitives/thread/ThreadRoot.tsx)
- [packages/react/src/utils/createActionButton.test.tsx](packages/react/src/utils/createActionButton.test.tsx)
- [packages/react/src/utils/createActionButton.tsx](packages/react/src/utils/createActionButton.tsx)

</details>



This page documents the React hooks API provided by the `@assistant-ui/react` package. These hooks enable initialization of assistant runtimes, reactive state subscriptions, tool registration, and integration with different runtime feature sets. They bridge the headless reactive store (`@assistant-ui/store`) and core runtime (`@assistant-ui/core`) with the React UI layer, providing both reactive state hooks and imperative action hooks tailored to various runtime implementations.

---

## Hook Categories

All hooks are exported from `@assistant-ui/react`. They are grouped into categories by their role within the assistant chat lifecycle, from runtime setup to state queries, tool usage, and specialized integrations.

| Category               | Hook                              | Purpose                                                                                  | Source Reference                              |
|------------------------|----------------------------------|------------------------------------------------------------------------------------------|-----------------------------------------------|
| **Runtime Setup**       | `useLocalRuntime`                 | Initialize a local, self-contained runtime within the React app.                         | [api-surface/assistant-ui__react.ts:1614]()           |
|                        | `useExternalStoreRuntime`        | Connect to an external reactive store runtime (e.g., Vercel AI SDK).                     | [api-surface/assistant-ui__react.ts:1598]()           |
|                        | `useChatRuntime`                 | Specifically for AI SDK `useChat` integration.                                           | [api-surface/assistant-ui__react-ai-sdk.ts:13]()      |
| **State Access**        | `useAuiState`                    | Reactive state selector hook with subscription to assistant state slices.                | [api-surface/assistant-ui__react.ts:1546]()           |
|                        | `useAui`                        | Imperative access to the assistant client API instance, for performing actions.          | [api-surface/assistant-ui__react.ts:1543]()           |
| **Primitive-Scoped**    | `useThread`                      | Access the current thread runtime and state.                                             | [api-surface/assistant-ui__react.ts:1568]()           |
|                        | `useMessage`                     | Access the current message runtime and state.                                            | [api-surface/assistant-ui__react.ts:1571]()           |
|                        | `useComposer`                    | Access the current composer runtime and state.                                           | [api-surface/assistant-ui__react.ts:1574]()           |
| **Tool Integration**   | `useAssistantTool`               | Register and interact with assistant tools, including execute functions & UI rendering. | [api-surface/assistant-ui__react.ts:1640]()           |
|                        | `useAssistantToolUI`             | UI-only tool hook for rendering custom tool UIs.                                        | [api-surface/assistant-ui__react.ts:1642]()           |

### React Hooks and Code Entities Association

This diagram maps user intentions expressed in natural language to the actual React hooks and underlying code entities in the repository.

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    NL_StateAccess["Query chat state"]
    NL_SendActions["Send or reload message"]
    NL_ToolUI["Render custom tool user interface"]
    NL_RuntimeInit["Setup and initialize runtime"]
  end

  subgraph "Code_Entities"
    Hook_useAuiState["useAuiState()"]:::hook
    Hook_useAui["useAui()"]:::hook
    Hook_useAssistantTool["useAssistantTool()"]:::hook
    Hook_useLocalRuntime["useLocalRuntime()"]:::hook
    Hook_useExternalStoreRuntime["useExternalStoreRuntime()"]:::hook
    Hook_useThread["useThread()"]:::hook

    Provider_AuiProvider["AuiProvider React context"]:::provider
    Client_AssistantClient["AssistantClient"]:::client
    Runtime_ThreadRuntime["ThreadRuntime"]:::runtime
  end

  NL_StateAccess --> Hook_useAuiState
  NL_SendActions --> Hook_useAui
  NL_ToolUI --> Hook_useAssistantTool
  NL_RuntimeInit --> Hook_useLocalRuntime
  NL_RuntimeInit --> Hook_useExternalStoreRuntime

  Hook_useAuiState & Hook_useAui --> Client_AssistantClient
  Hook_useThread --> Runtime_ThreadRuntime
  Hook_useLocalRuntime & Hook_useExternalStoreRuntime --> Provider_AuiProvider

  classDef hook fill:#f9f,stroke:#333,stroke-width:2px;
  classDef provider fill:#eee,stroke:#333,stroke-dasharray: 5 5;
  classDef client fill:#afa,stroke:#333,stroke-width:2px;
  classDef runtime fill:#ccf,stroke:#333,stroke-width:2px;
```

Sources: [api-surface/assistant-ui__react.ts:1543-1642](), [api-surface/assistant-ui__core.ts:83-101]()

---

## Core State Access Hooks

These foundational hooks provide reactive and imperative access to the global assistant state, derived from the `@assistant-ui/store` package.

### `useAuiState`

The primary hook to subscribe to slices of assistant state reactively. Components pass in a selector function that extracts the state data needed; components re-render only when this selected data changes. It uses the `AssistantClient` to access the underlying store.

[api-surface/assistant-ui__react.ts:1546-1549]()

### `useAui`

Provides an imperative handle to the `AssistantClient`. It allows invoking actions imperatively without triggering React re-renders. The `AssistantClient` contains scopes for `threads`, `messages`, `composers`, and more.

[api-surface/assistant-ui__react.ts:1543-1545](), [api-surface/assistant-ui__core.ts:83-89]()

---

## Primitive-Scoped Hooks

The assistant-ui system scopes runtime access according to the UI hierarchical context defined by UI primitives like `ThreadRoot`, `MessageRoot`, and `ComposerRoot`.

| Hook                     | Purpose                                                              | Source Reference                            |
|--------------------------|----------------------------------------------------------------------|---------------------------------------------|
| `useThread`              | Access the `ThreadRuntime` and state for the current thread scope.   | [api-surface/assistant-ui__react.ts:1568]() |
| `useMessage`             | Access the `MessageRuntime` and state for the current message scope. | [api-surface/assistant-ui__react.ts:1571]() |
| `useComposer`            | Access the `ComposerRuntime` and state for the composer scope.       | [api-surface/assistant-ui__react.ts:1574]() |
| `useAttachment`          | Access state for a specific attachment in a composer or message.     | [api-surface/assistant-ui__react.ts:1580]() |

### Scoped Runtime Context Hierarchy

The data context hierarchy reflects nested scopes in the UI. Each scope provides access to its runtime and state through `SubscribableWithState` bindings.

```mermaid
graph TD
    subgraph Thread_Scope["Thread Scope"]
      TR["ThreadRuntime"]
      subgraph Message_Scope["Message Scope"]
        MR["MessageRuntime"]
        subgraph Part_Scope["Message Part Scope"]
          PR["PartRuntime"]
        end
      end
      subgraph Composer_Scope["Composer Scope"]
        CR["ComposerRuntime"]
      end
    end

    TR --> MR
    TR --> CR
    MR --> PR

    style TR stroke-width:4px
    style MR stroke-width:4px
    style CR stroke-width:4px
```

Sources: [api-surface/assistant-ui__core.ts:5-18](), [packages/core/src/subscribable/subscribable.ts:11-14]()

---

## Specialized Runtime and Integration Hooks

### `useChatRuntime` ([`@assistant-ui/react-ai-sdk` integration])

This hook connects the Vercel AI SDK `useChat` helpers to an `AssistantRuntime`. It maps `UIMessage` objects and chat status to the assistant-ui state model.

[api-surface/assistant-ui__react-ai-sdk.ts:13-23]()

### `useLocalRuntime`

Initializes a runtime that manages state locally. It takes a `ChatModelAdapter` which defines how messages are sent to an LLM.

[api-surface/assistant-ui__react.ts:1614-1617]()

---

## Tooling Hooks

### `useAssistantTool`

Registers a custom assistant tool with the runtime. This hook allows the UI to respond to tool calls generated by the model.

- `toolName`: Unique identifier for the tool.
- `parameters`: Schema for tool arguments (often using `StandardSchemaV1`).
- `execute`: Logic to run when the tool is called.
- `render`: Optional React component to display the tool's progress or result.

[api-surface/assistant-ui__react.ts:1640]()

### `useAssistantToolUI`

A variant of tool registration that focuses solely on the UI rendering aspect, often used when the tool logic is handled elsewhere (e.g., on the backend) but needs a custom frontend representation.

[api-surface/assistant-ui__react.ts:1642]()

---

## Data Flow and Subscription Implementation

The hooks utilize a `Subscribable` pattern to minimize re-renders. `BaseSubject` and `ShallowMemoizeSubject` ensure that React components only update when the specific slice of state they are watching changes.

```mermaid
sequenceDiagram
    participant UI as React Component
    participant Hook as useAuiState
    participant Subject as ShallowMemoizeSubject
    participant Store as AuiStore

    UI->>Hook: useAuiState(selector)
    Hook->>Subject: subscribe(callback)
    Subject->>Store: subscribe(internalCallback)
    Note over Store, Subject: State Update occurs
    Store->>Subject: internalCallback()
    Subject->>Subject: shallowEqual(old, new)
    alt State Changed
        Subject->>Hook: callback()
        Hook->>UI: trigger re-render
    else No Change
        Note over Subject: Skip Update
    end
```

Sources: [packages/core/src/subscribable/subscribable.ts:103-187](), [api-surface/assistant-ui__react.ts:1546-1549]()

---

## Voice and Audio Hooks

For runtimes supporting voice, specialized hooks provide access to audio sessions and volume levels.

- `useVoiceState`: Returns `VoiceState` (e.g., `isSpeaking`, `isTranscribing`).
- `useVoiceVolume`: Returns the current volume level as a number for visualizations.

[api-surface/assistant-ui__react.ts:67-68]()

---

# Page: Runtime System

# Runtime System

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
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.retry.test.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.retry.test.tsx)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.running.test.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.running.test.tsx)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.test.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.test.tsx)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.tsx)
- [packages/core/src/react/runtimes/RuntimeAdapterProvider.tsx](packages/core/src/react/runtimes/RuntimeAdapterProvider.tsx)
- [packages/core/src/react/runtimes/remote-thread-hook-on-tap.test.ts](packages/core/src/react/runtimes/remote-thread-hook-on-tap.test.ts)
- [packages/core/src/react/runtimes/useExternalStoreRuntime.lifecycle.test.tsx](packages/core/src/react/runtimes/useExternalStoreRuntime.lifecycle.test.tsx)
- [packages/core/src/runtime/api/thread-list-item-runtime.ts](packages/core/src/runtime/api/thread-list-item-runtime.ts)
- [packages/core/src/runtime/base/base-thread-runtime-core.test.ts](packages/core/src/runtime/base/base-thread-runtime-core.test.ts)
- [packages/core/src/runtime/base/base-thread-runtime-core.ts](packages/core/src/runtime/base/base-thread-runtime-core.ts)
- [packages/core/src/runtime/utils/message-repository.ts](packages/core/src/runtime/utils/message-repository.ts)
- [packages/core/src/runtimes/external-store/external-store-thread-list-runtime-core.ts](packages/core/src/runtimes/external-store/external-store-thread-list-runtime-core.ts)
- [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts](packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts)
- [packages/core/src/runtimes/local/local-thread-runtime-core.test.ts](packages/core/src/runtimes/local/local-thread-runtime-core.test.ts)
- [packages/core/src/runtimes/local/local-thread-runtime-core.ts](packages/core/src/runtimes/local/local-thread-runtime-core.ts)
- [packages/core/src/tests/MessageRepository.test.ts](packages/core/src/tests/MessageRepository.test.ts)
- [packages/core/src/tests/append-interactable-snapshots.test.ts](packages/core/src/tests/append-interactable-snapshots.test.ts)
- [packages/core/src/tests/external-store-thread-list-runtime-core.test.ts](packages/core/src/tests/external-store-thread-list-runtime-core.test.ts)
- [packages/core/src/tests/external-store-thread-runtime-core-adapter.test.ts](packages/core/src/tests/external-store-thread-runtime-core-adapter.test.ts)
- [packages/core/src/tests/external-store-thread-runtime-core.test.ts](packages/core/src/tests/external-store-thread-runtime-core.test.ts)
- [packages/react/src/tests/RemoteThreadListRuntime.adapterProvider.test.tsx](packages/react/src/tests/RemoteThreadListRuntime.adapterProvider.test.tsx)
- [packages/react/src/tests/RemoteThreadListRuntime.deferredProvider.test.tsx](packages/react/src/tests/RemoteThreadListRuntime.deferredProvider.test.tsx)
- [packages/react/src/tests/RemoteThreadListRuntime.reloadMainThread.test.tsx](packages/react/src/tests/RemoteThreadListRuntime.reloadMainThread.test.tsx)
- [packages/react/src/tests/remote-thread-list-test-helpers.ts](packages/react/src/tests/remote-thread-list-test-helpers.ts)

</details>



The **Runtime System** is the foundational layer in `assistant-ui` that connects AI backends with the user interface components. It standardizes how chat state, message histories, streaming updates, and user interactions are managed consistently across different platforms—including React for web, React Native, and React Ink for terminal interfaces—and integrates with various backend frameworks such as the Vercel AI SDK, LangGraph, and Google ADK.

---

## Architecture Overview

At its core, the runtime is structured as a modular hierarchy orchestrated by the `AssistantRuntime` class. This class coordinates sub-runtimes that focus on specific aspects of the chat experience, allowing clear separation of concerns and extensible design.

### Core Runtime Components

| Component | Responsibility |
|---|---|
| **`AssistantRuntime`** | The top-level runtime managing overall AI interactions and state coordination [api-surface/assistant-ui__react-opencode.ts:69-73]() |
| **`ThreadRuntime`** | Manages the state, message stream, and interactions of a single conversation thread [api-surface/assistant-ui__react-opencode.ts:71]() |
| **`MessageRuntime`** | Handles individual message lifecycle events such as editing, reloading, and cancellations [api-surface/assistant-ui__react-opencode.ts:109-112]() |
| **`ComposerRuntime`** | Governs the input composer state, including text, attachments, dictation, and sending logic [api-surface/assistant-ui__react-opencode.ts:150-164]() |
| **`ThreadListRuntime`** | Manages collections of threads for thread switching, persistence, and list synchronization [api-surface/assistant-ui__react-opencode.ts:70]() |

These components follow a **Core/Binding pattern**, where core runtime classes (like `BaseThreadRuntimeCore`) encapsulate platform-independent logic [packages/core/src/runtime/base/base-thread-runtime-core.ts](), and specific bindings adapt this logic to platform UI frameworks like React. This enables a headless runtime model that can easily plug into multiple frontends.

### Runtime Architecture Diagram (Core/Binding Pattern)

```mermaid
flowchart TB
  AR["AssistantRuntime\n(api-surface/assistant-ui__react-opencode.ts:69-73)"]
  subgraph "Core Runtimes"
    TR["ThreadRuntimeCore\n(packages/core/src/runtime/interfaces/thread-runtime-core.ts)"]
    MR["MessageRuntime\n(api-surface/assistant-ui__react-opencode.ts:109-112)"]
    CR["ComposerRuntime\n(api-surface/assistant-ui__react-opencode.ts:150-164)"]
    TLR["ThreadListRuntime\n(api-surface/assistant-ui__react-opencode.ts:70)"]
  end

  AR --> TR
  TR --> MR
  TR --> CR
  AR --> TLR

  style AR stroke-width:2px,stroke-dasharray: 5 5
```

For detailed exploration of these classes, threading lifecycles, and platform bindings, see the [Runtime Architecture](#3.1) child page.

**Sources:**
- [api-surface/assistant-ui__react-opencode.ts:69-73]()
- [api-surface/assistant-ui__react-opencode.ts:109-112]()
- [api-surface/assistant-ui__react-opencode.ts:150-164]()
- [packages/core/src/runtime/base/base-thread-runtime-core.ts]()

---

## Runtime Implementations

`assistant-ui` supports several pluggable runtime implementations to connect frontend state with different AI backends or state stores. These runtime cores expose consistent interfaces while adapting to backend or state management specifics:

- **LocalRuntime**: Maintains thread and message state entirely on the client. It uses `LocalThreadRuntimeCore` to manage runs, history persistence, and message queueing [packages/core/src/runtimes/local/local-thread-runtime-core.ts:52-71]().
- **ExternalStoreRuntime**: Wraps an externally managed store (such as Zustand or AI SDK `useChat` state) using an `ExternalStoreAdapter`. The `ExternalStoreThreadRuntimeCore` performs message format conversions and tracks runtime capabilities like `switchToBranch` or `reload` based on the adapter's features [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:80-103]().
- **AssistantTransportRuntime**: Uses a transport protocol optimized for full AI assistant state sync. Implements backends like `AssistantChatTransport` for remote runtime integrations [api-surface/assistant-ui__react-ai-sdk.ts:75-82]().
- **Google ADK Runtime**: Specifically designed to handle the Google ADK event stream, accumulating events like `THOUGHT`, `TOOL_CALL`, and `CODE_RESULT` into the internal message format [api-surface/assistant-ui__react-google-adk.ts:144-155]().

For comprehensive documentation and examples, including hooks such as `useLocalRuntime` and `useExternalStoreRuntime`, see [Runtime Implementations](#3.2).

**Sources:**
- [packages/core/src/runtimes/local/local-thread-runtime-core.ts:52-71]()
- [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:80-103]()
- [api-surface/assistant-ui__react-ai-sdk.ts:75-82]()
- [api-surface/assistant-ui__react-google-adk.ts:144-155]()

---

## Message Format and Conversion

To integrate AI backends with different native message formats and protocols, the runtime system standardizes messages internally.

- **`ThreadMessage`** is the core internal message format representing a chat turn, containing `role`, `content` parts, and optional `status` or `metadata` [api-surface/assistant-ui__core.ts:29]().
- **`ThreadMessageLike`** is a loose interface used for conversions of messages from various upstream formats (e.g., AI SDK `UIMessage`) into the internal schema [packages/core/src/runtime/utils/thread-message-like.ts]().
- **`ThreadMessageConverter`** handles the logic of mapping external state to internal `ThreadMessage` objects, ensuring consistency in how tool calls and reasoning parts are rendered [packages/core/src/runtimes/external-store/thread-message-converter.ts]().

See [Message Format and Conversion](#3.3) for detailed format specifications and conversion utilities.

**Sources:**
- [api-surface/assistant-ui__core.ts:29]()
- [packages/core/src/runtime/utils/thread-message-like.ts]()
- [packages/core/src/runtimes/external-store/thread-message-converter.ts]()

---

## Tool Execution and Human-in-the-Loop (HITL) System

The runtime system provides a comprehensive tool invocation framework that translates user natural language prompts into executable tool calls, including support for human approvals.

### Tool Execution Flow: From Natural Language to Tool Results

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UserPrompt["User input: 'Run the search tool'"]
    AIResponse["Model emits ToolCallPart\n(api-surface/assistant-ui__core.ts:41)"]
  end

  subgraph "CodeEntitySpace"
    ToolCallPart["ToolCallPart\n(api-surface/assistant-ui__core.ts:34-42)"]
    AddToolResult["AddToolResultCommand\n(api-surface/assistant-ui__core.ts:34-42)"]
    ToolTracker["ToolInvocationTracker\n(packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts)"]
    Approval["RespondToToolApprovalOptions\n(packages/core/src/runtime/interfaces/thread-runtime-core.ts)"]
  end

  UserPrompt --> AIResponse
  AIResponse --> ToolCallPart
  ToolCallPart --> AddToolResult
  AddToolResult --> ToolTracker
  ToolTracker --> Approval
```

This system integrates with hooks such as `useToolInvocations` to control tool lifecycle and support interrupt/resume APIs. For full details, see [Tool Execution and HITL System](#3.4).

**Sources:**
- [api-surface/assistant-ui__core.ts:34-42]()
- [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts]()
- [packages/core/src/runtime/interfaces/thread-runtime-core.ts]()

---

## Attachment and Adapter Systems

Extensibility is a key feature of the runtime architecture, enabled primarily through an adapter system that modularizes capabilities:

- **AttachmentAdapter**: Manages file uploads and lifecycle of attachments in conversations [api-surface/assistant-ui__react-opencode.ts:79-86]().
- **DictationAdapter** & **RealtimeVoiceAdapter**: Support speech input and voice synthesis.
- **FeedbackAdapter**: Handles user feedback (positive/negative) for assistant messages.

### Runtime Core and React Hook Connections

```mermaid
graph LR
  ExtStore["ExternalStoreAdapter\n(packages/core/src/runtimes/external-store/external-store-adapter.ts)"]
  AttachAdapter["AttachmentAdapter\n(api-surface/assistant-ui__react-opencode.ts:79)"]
  Composer["ComposerClient\n(api-surface/assistant-ui__core.ts:11)"]

  HookExternal["useExternalStoreRuntime()\n(api-surface/assistant-ui__react-ai-sdk.ts:13)"]
  HookAui["useAui()\n(packages/react/src/tests/external-thread-parity.test.tsx:9)"]

  ExtStore --- HookExternal
  AttachAdapter --- HookExternal
  Composer --- HookAui
```

For an exhaustive overview of available adapters, refer to [Attachment and Adapter Systems](#3.5).

**Sources:**
- [api-surface/assistant-ui__react-opencode.ts:79-86]()
- [api-surface/assistant-ui__react-ai-sdk.ts:13]()
- [packages/react/src/tests/external-thread-parity.test.tsx:9]()

---

# Summary

The **Runtime System** is the backbone of `assistant-ui`'s chat infrastructure, providing a modular framework that:
- Defines core runtime abstractions for threads, messages, and composers.
- Supports diverse implementations (Local, ExternalStore, Transport) to connect frontend UI with backends.
- Facilitates sophisticated tool invocation lifecycles including human-in-the-loop approvals.
- Leverages an adapter pattern for flexible attachment, speech, and feedback support.

For deeper technical information, please consult the child pages:
- [Runtime Architecture](#3.1)
- [Runtime Implementations](#3.2)
- [Message Format and Conversion](#3.3)
- [Tool Execution and HITL System](#3.4)
- [Attachment and Adapter Systems](#3.5)

---

# Page: Runtime Architecture

# Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/inert-thread-base.md](.changeset/inert-thread-base.md)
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
- [apps/docs/content/docs/tools/interactables.mdx](apps/docs/content/docs/tools/interactables.mdx)
- [packages/core/src/react/RuntimeAdapter.ts](packages/core/src/react/RuntimeAdapter.ts)
- [packages/core/src/react/client/Interactables.test.ts](packages/core/src/react/client/Interactables.test.ts)
- [packages/core/src/react/client/Interactables.ts](packages/core/src/react/client/Interactables.ts)
- [packages/core/src/react/client/Tools.ts](packages/core/src/react/client/Tools.ts)
- [packages/core/src/react/interactables-legacy/Interactables.test.ts](packages/core/src/react/interactables-legacy/Interactables.test.ts)
- [packages/core/src/react/interactables-legacy/Interactables.ts](packages/core/src/react/interactables-legacy/Interactables.ts)
- [packages/core/src/react/model-context/useAssistantTool.ts](packages/core/src/react/model-context/useAssistantTool.ts)
- [packages/core/src/react/model-context/useAssistantToolUI.ts](packages/core/src/react/model-context/useAssistantToolUI.ts)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.retry.test.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.retry.test.tsx)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.running.test.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.running.test.tsx)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.test.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.test.tsx)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.tsx)
- [packages/core/src/react/runtimes/RuntimeAdapterProvider.tsx](packages/core/src/react/runtimes/RuntimeAdapterProvider.tsx)
- [packages/core/src/react/runtimes/remote-thread-hook-on-tap.test.ts](packages/core/src/react/runtimes/remote-thread-hook-on-tap.test.ts)
- [packages/core/src/react/runtimes/useExternalStoreRuntime.lifecycle.test.tsx](packages/core/src/react/runtimes/useExternalStoreRuntime.lifecycle.test.tsx)
- [packages/core/src/runtime/api/thread-list-item-runtime.ts](packages/core/src/runtime/api/thread-list-item-runtime.ts)
- [packages/core/src/runtime/base/base-thread-runtime-core.test.ts](packages/core/src/runtime/base/base-thread-runtime-core.test.ts)
- [packages/core/src/runtime/base/base-thread-runtime-core.ts](packages/core/src/runtime/base/base-thread-runtime-core.ts)
- [packages/core/src/runtime/interfaces/thread-runtime-core.ts](packages/core/src/runtime/interfaces/thread-runtime-core.ts)
- [packages/core/src/runtime/utils/message-repository.ts](packages/core/src/runtime/utils/message-repository.ts)
- [packages/core/src/runtimes/external-store/external-store-adapter.ts](packages/core/src/runtimes/external-store/external-store-adapter.ts)
- [packages/core/src/runtimes/external-store/external-store-thread-list-runtime-core.ts](packages/core/src/runtimes/external-store/external-store-thread-list-runtime-core.ts)
- [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts](packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts)
- [packages/core/src/runtimes/inert/InertThreadRuntimeCore.test.ts](packages/core/src/runtimes/inert/InertThreadRuntimeCore.test.ts)
- [packages/core/src/runtimes/inert/InertThreadRuntimeCore.ts](packages/core/src/runtimes/inert/InertThreadRuntimeCore.ts)
- [packages/core/src/runtimes/local/local-thread-runtime-core.test.ts](packages/core/src/runtimes/local/local-thread-runtime-core.test.ts)
- [packages/core/src/runtimes/local/local-thread-runtime-core.ts](packages/core/src/runtimes/local/local-thread-runtime-core.ts)
- [packages/core/src/runtimes/readonly/ReadonlyThreadRuntimeCore.ts](packages/core/src/runtimes/readonly/ReadonlyThreadRuntimeCore.ts)
- [packages/core/src/runtimes/remote-thread-list/empty-thread-core.ts](packages/core/src/runtimes/remote-thread-list/empty-thread-core.ts)
- [packages/core/src/tests/MessageRepository.test.ts](packages/core/src/tests/MessageRepository.test.ts)
- [packages/core/src/tests/append-interactable-snapshots.test.ts](packages/core/src/tests/append-interactable-snapshots.test.ts)
- [packages/core/src/tests/empty-thread-core.test.ts](packages/core/src/tests/empty-thread-core.test.ts)
- [packages/core/src/tests/external-store-thread-list-runtime-core.test.ts](packages/core/src/tests/external-store-thread-list-runtime-core.test.ts)
- [packages/core/src/tests/external-store-thread-runtime-core-adapter.test.ts](packages/core/src/tests/external-store-thread-runtime-core-adapter.test.ts)
- [packages/core/src/tests/external-store-thread-runtime-core.test.ts](packages/core/src/tests/external-store-thread-runtime-core.test.ts)
- [packages/core/src/tests/interactables-toolui-migration.test.tsx](packages/core/src/tests/interactables-toolui-migration.test.tsx)
- [packages/core/src/tests/tools-scope-migration.test.tsx](packages/core/src/tests/tools-scope-migration.test.tsx)
- [packages/react/src/tests/RemoteThreadListRuntime.adapterProvider.test.tsx](packages/react/src/tests/RemoteThreadListRuntime.adapterProvider.test.tsx)
- [packages/react/src/tests/RemoteThreadListRuntime.deferredProvider.test.tsx](packages/react/src/tests/RemoteThreadListRuntime.deferredProvider.test.tsx)
- [packages/react/src/tests/RemoteThreadListRuntime.reloadMainThread.test.tsx](packages/react/src/tests/RemoteThreadListRuntime.reloadMainThread.test.tsx)
- [packages/react/src/tests/remote-thread-list-test-helpers.ts](packages/react/src/tests/remote-thread-list-test-helpers.ts)

</details>



This page documents the core runtime architecture powering the assistant-ui system. It details the foundational `RuntimeAdapter` base class, the hierarchy of runtime cores including `ThreadRuntime`, `MessageRuntime`, and `ComposerRuntime`, and their respective responsibilities. Furthermore, it explains the Core/Binding pattern that cleanly separates framework-agnostic business logic from React integration, connecting headless logic to React rendering through reactive state management.

---

## Core Runtime Abstraction

The runtime is designed with a **layered architecture** that splits the responsibilities of business logic, state synchronization, UI logic, and external backend interactions.

### Architecture Layers

The diagram below maps the system's layers from the **Natural Language Space** of user/UI interaction toward the **Code Entity Space** of runtime implementation entities.

**Layered System Overview**
```mermaid
graph TD
    subgraph "Layer 1: UI Components (React)"
        ThreadPrimitive["ThreadPrimitive<br/>(UI for threads)"]
        MessagePrimitive["MessagePrimitive<br/>(UI for messages)"]
        ComposerPrimitive["ComposerPrimitive<br/>(UI for input composition)"]
        Hooks["React Hooks<br/>`useThread()`, `useMessage()`, `useComposer()`"]
    end

    subgraph "Layer 2: State Management (@assistant-ui/store)"
        ExternalThread["ExternalThread Client<br/>MessageClient, ComposerClient"]
        AuiProvider["AuiProvider<br/>React state bridge"]
    end

    subgraph "Layer 3: Runtime Cores (@assistant-ui/core)"
        RuntimeAdapter["RuntimeAdapter Base Class"]
        ThreadRuntimeCore["ThreadRuntimeCore<br/>(conversational thread state)"]
        MessageRuntimeCore["MessageRuntimeCore<br/>(individual message logic)"]
        ComposerRuntimeCore["ComposerRuntimeCore<br/>(input composition logic)"]
    end

    subgraph "Layer 4: Runtime Implementations"
        LocalRuntime["LocalRuntimeCore<br/>(Local AI adapter/runtime)"]
        ExternalStoreRuntime["ExternalStoreThreadRuntimeCore<br/>(sync with external store)"]
        RemoteThreadListRuntime["useRemoteThreadListRuntime<br/>(thread listing)"]
    end

    subgraph "Layer 5: External Systems"
        AIBackends["AI Providers and<br/>AssistantStream Protocol"]
    end

    ThreadPrimitive --> Hooks
    MessagePrimitive --> Hooks
    ComposerPrimitive --> Hooks
    Hooks --> AuiProvider
    AuiProvider --> ExternalThread
    ExternalThread --> ThreadRuntimeCore
    ThreadRuntimeCore --> RuntimeAdapter
    ThreadRuntimeCore --> LocalRuntime
    ThreadRuntimeCore --> ExternalStoreRuntime
    RemoteThreadListRuntime --> ThreadRuntimeCore
    RuntimeAdapter --> AIBackends
```

This illustrates how runtime cores (middle layers) bridge between external AI systems and React-driven UI components, with state management (`@assistant-ui/store`) acting as a reactive synchronization layer.

**Sources:**
- [api-surface/assistant-ui__react.ts:2120-2130]()
- [api-surface/assistant-ui__react-ai-sdk.ts:13-23]()
- [api-surface/assistant-ui__react-langgraph.ts:1-10]()
- [packages/core/src/runtimes/local/local-thread-runtime-core.ts:52-71]()

---

### RuntimeAdapter Base Class

At the foundation lies the `RuntimeAdapter` abstraction which encapsulates the core interface for all runtime implementations. It manages:

- Lifecycle methods for initialization and disposal.
- Subscription management for notifying clients about state changes.
- Providing reactive state and capability flags (e.g., `edit`, `reload`, `cancel`).
- Abstract APIs to implement message sending and cancellation.

All concrete runtimes such as `ThreadRuntime`, `MessageRuntime`, and `ComposerRuntime` interact with these core base classes to specialize behaviors.

**Sources:**
- [packages/core/src/react/RuntimeAdapter.ts:1-20]()
- [packages/core/src/runtime/base/base-thread-runtime-core.ts:1-50]()

---

## Runtime Core Hierarchy and Responsibilities

The runtime core hierarchy models the conversational UI at various granularity levels:

### ThreadRuntime

The **ThreadRuntime** manages the conversational "thread":

- **Message Sequence**: Oversees the sequence of messages using a `MessageRepository` [packages/core/src/runtime/utils/message-repository.ts:1-10]().
- **Operations**: Handles `append` [packages/core/src/runtimes/local/local-thread-runtime-core.ts:220-224](), `reload`, and `cancel` [packages/core/src/runtimes/local/local-thread-runtime-core.ts:63-63]().
- **Capabilities**: Tracks what the backend supports, such as `switchToBranch` or `attachments` [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:84-99]().
- **State**: Manages `isLoading` and `isRunning` flags [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:108-114]().

A key implementation is `ExternalStoreThreadRuntimeCore`, which synchronizes with external state via an `ExternalStoreAdapter` [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:80-83]().

**Sources:**
- [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:80-135]()
- [packages/core/src/runtimes/local/local-thread-runtime-core.ts:52-71]()

---

### MessageRuntime

The **MessageRuntime** manages individual message logic:

- **Content Tracking**: Tracks text, tool calls, and reasoning parts.
- **Status**: Monitors if a message is `complete`, `in-progress`, or `requires-action` (for tools) [packages/core/src/runtimes/local/local-thread-runtime-core.ts:111-111]().
- **Actions**: Handles message-level actions like `deleteMessage` [packages/core/src/tests/external-store-thread-runtime-core.test.ts:166-170]() or submitting feedback.

**Sources:**
- [api-surface/assistant-ui__core.ts:9-9]()
- [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:157-162]()

---

### ComposerRuntime

The **ComposerRuntime** governs input composition:

- **Input State**: Manages the current `text` and `attachments`.
- **Validation**: Controls `isSendDisabled` and `isDisabled` states [packages/core/src/runtimes/local/local-thread-runtime-core.ts:119-120]().
- **Suggestions**: Manages `ThreadSuggestion` items to assist user input [packages/core/src/runtimes/local/local-thread-runtime-core.ts:127-131]().

**Sources:**
- [packages/core/src/runtime/base/base-composer-runtime-core.ts:1-50]()
- [api-surface/assistant-ui__react.ts:149-160]()

---

### Bridging Natural Language Concepts to Code Entities

#### Diagram: Mapping User Interaction to Runtime Core Entities

This diagram illustrates the flow from user input and actions through the core runtime logic.

```mermaid
graph TD
    UserInput["User Input / Composer Text"]
    Attachments["Attachments & Media"]
    
    ComposerRuntimeCore["ComposerRuntimeCore<br/>(BaseComposerRuntimeCore)"]
    
    ThreadRuntimeCore["ThreadRuntimeCore<br/>(LocalThreadRuntimeCore / ExternalStoreThreadRuntimeCore)"]
    
    MessageRepo["MessageRepository<br/>(packages/core/src/runtime/utils/message-repository.ts)"]
    
    AIModels["ChatModelAdapter<br/>(packages/core/src/runtime/utils/chat-model-adapter.ts)"]

    UserInput --> ComposerRuntimeCore
    Attachments --> ComposerRuntimeCore
    ComposerRuntimeCore -- "append()" --> ThreadRuntimeCore
    ThreadRuntimeCore --> MessageRepo
    ThreadRuntimeCore --> AIModels
```

**Sources:**
- [packages/core/src/runtimes/local/local-thread-runtime-core.ts:220-224]()
- [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:183-190]()

---

#### Diagram: React UI Layer to Runtime Binding Entities

This diagram maps from React UI primitives down to the runtime core binding and state clients.

```mermaid
graph TD
    ThreadPrimitive["ThreadPrimitive.Root"]
    MessagePrimitive["MessagePrimitive.Root"]
    ComposerPrimitive["ComposerPrimitive.Root"]

    ReactHooks["useThread, useMessage, useComposer"]
    AuiProvider["AuiProvider / RuntimeAdapterProvider"]
    
    ClientScopes["ThreadClient / MessageClient / ComposerClient"]
    
    RuntimeCore["LocalThreadRuntimeCore / ExternalStoreThreadRuntimeCore"]

    ThreadPrimitive --> ReactHooks
    MessagePrimitive --> ReactHooks
    ComposerPrimitive --> ReactHooks

    ReactHooks --> AuiProvider
    AuiProvider --> ClientScopes
    ClientScopes --> RuntimeCore
```

The `AuiProvider` (or `RuntimeAdapterProvider`) serves as the bridge between React context and the runtime core. `ClientScopes` (like `ThreadClient`) provide the reactive API surface that UI hooks consume [api-surface/assistant-ui__core.ts:83-89]().

**Sources:**
- [api-surface/assistant-ui__react.ts:2120-2130]()
- [api-surface/assistant-ui__core.ts:5-18]()
- [packages/core/src/react/runtimes/RuntimeAdapterProvider.tsx]()

---

## Data Flow and Key Functions

### Tool Execution and HITL Flow

The runtime architecture specifically handles Human-In-The-Loop (HITL) scenarios:

1. **Requires Action**: When a model emits a tool call, the message status becomes `requires-action` [packages/core/src/runtimes/local/local-thread-runtime-core.ts:111-111]().
2. **Tool Invocation Tracking**: `ToolInvocationTracker` manages the lifecycle of these calls [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:155-155]().
3. **Result Submission**: The `addToolResult` function is used to resume the run with external data [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:4-4]().

**Sources:**
- [packages/core/src/runtimes/local/local-thread-runtime-core.test.ts:70-76]()
- [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:42-42]()

### Optimistic Updates

The `ExternalStoreThreadRuntimeCore` performs **optimistic message reconciliation**. It can track messages with `isOptimistic: true` metadata, allowing the UI to reflect user input immediately before the backend confirms the message [packages/core/src/tests/external-store-thread-runtime-core.test.ts:214-226]().

**Sources:**
- [packages/core/src/tests/external-store-thread-runtime-core.test.ts:214-226]()

---

## Summary Table: Runtime Roles

| Entity | Responsibility |
| :--- | :--- |
| `RuntimeAdapter` | Base class for framework-agnostic runtime logic. |
| `LocalThreadRuntimeCore` | Manages state locally; drives AI via `ChatModelAdapter`. |
| `ExternalStoreThreadRuntimeCore` | Synchronizes with an external state store (e.g., Redux, AI SDK). |
| `MessageRepository` | Handles the tree structure of messages and branching logic. |
| `ThreadMessageClient` | Reactive client providing state to React components. |

**Sources:**
- [packages/core/src/runtime/utils/message-repository.ts:39-40]()
- [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:80-83]()
- [packages/core/src/runtimes/local/local-thread-runtime-core.ts:52-55]()

---

# Page: Runtime Implementations

# Runtime Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/cloud-adapter-archived-threads.md](.changeset/cloud-adapter-archived-threads.md)
- [.changeset/external-thread-isempty-isloading.md](.changeset/external-thread-isempty-isloading.md)
- [.changeset/remote-thread-adapter-reset.md](.changeset/remote-thread-adapter-reset.md)
- [apps/docs/components/icons/claude.tsx](apps/docs/components/icons/claude.tsx)
- [apps/docs/content/docs/cloud/meta.json](apps/docs/content/docs/cloud/meta.json)
- [apps/docs/content/docs/guides/suggestions.mdx](apps/docs/content/docs/guides/suggestions.mdx)
- [apps/docs/content/docs/integrations/meta.json](apps/docs/content/docs/integrations/meta.json)
- [apps/docs/content/docs/primitives/meta.json](apps/docs/content/docs/primitives/meta.json)
- [apps/docs/content/docs/primitives/suggestion.mdx](apps/docs/content/docs/primitives/suggestion.mdx)
- [apps/docs/content/docs/runtimes/a2a/client-and-hooks.mdx](apps/docs/content/docs/runtimes/a2a/client-and-hooks.mdx)
- [apps/docs/content/docs/runtimes/ai-sdk/meta.json](apps/docs/content/docs/runtimes/ai-sdk/meta.json)
- [apps/docs/content/docs/runtimes/claude-managed-agents.mdx](apps/docs/content/docs/runtimes/claude-managed-agents.mdx)
- [apps/docs/content/docs/runtimes/concepts/threads.mdx](apps/docs/content/docs/runtimes/concepts/threads.mdx)
- [apps/docs/content/docs/runtimes/custom/external-store.mdx](apps/docs/content/docs/runtimes/custom/external-store.mdx)
- [apps/docs/content/docs/runtimes/custom/meta.json](apps/docs/content/docs/runtimes/custom/meta.json)
- [apps/docs/content/docs/runtimes/meta.json](apps/docs/content/docs/runtimes/meta.json)
- [apps/docs/content/docs/runtimes/pick-a-runtime.mdx](apps/docs/content/docs/runtimes/pick-a-runtime.mdx)
- [apps/docs/contexts/ArtifactsRuntimeProvider.tsx](apps/docs/contexts/ArtifactsRuntimeProvider.tsx)
- [examples/with-assistant-transport/package.json](examples/with-assistant-transport/package.json)
- [packages/core/src/react/client/RemoteThreadList.test.ts](packages/core/src/react/client/RemoteThreadList.test.ts)
- [packages/core/src/react/client/RemoteThreadList.ts](packages/core/src/react/client/RemoteThreadList.ts)
- [packages/core/src/react/client/interactable-model-context.ts](packages/core/src/react/client/interactable-model-context.ts)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.title.test.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.title.test.tsx)
- [packages/core/src/react/runtimes/RemoteThreadListThreadListRuntimeCore.tsx](packages/core/src/react/runtimes/RemoteThreadListThreadListRuntimeCore.tsx)
- [packages/core/src/react/runtimes/RemoteThreadResource.test.ts](packages/core/src/react/runtimes/RemoteThreadResource.test.ts)
- [packages/core/src/react/runtimes/RemoteThreadResource.ts](packages/core/src/react/runtimes/RemoteThreadResource.ts)
- [packages/core/src/react/runtimes/cloud/CloudFileAttachmentAdapter.test.ts](packages/core/src/react/runtimes/cloud/CloudFileAttachmentAdapter.test.ts)
- [packages/core/src/react/runtimes/cloud/CloudFileAttachmentAdapter.ts](packages/core/src/react/runtimes/cloud/CloudFileAttachmentAdapter.ts)
- [packages/core/src/react/runtimes/cloud/useCloudThreadListAdapter.test.tsx](packages/core/src/react/runtimes/cloud/useCloudThreadListAdapter.test.tsx)
- [packages/core/src/react/runtimes/cloud/useCloudThreadListAdapter.tsx](packages/core/src/react/runtimes/cloud/useCloudThreadListAdapter.tsx)
- [packages/core/src/react/runtimes/useExternalStoreRuntime.suggestions.test.tsx](packages/core/src/react/runtimes/useExternalStoreRuntime.suggestions.test.tsx)
- [packages/core/src/react/runtimes/useLocalRuntime.test.tsx](packages/core/src/react/runtimes/useLocalRuntime.test.tsx)
- [packages/core/src/runtime/api/composer-runtime.ts](packages/core/src/runtime/api/composer-runtime.ts)
- [packages/core/src/runtime/api/thread-runtime.ts](packages/core/src/runtime/api/thread-runtime.ts)
- [packages/core/src/runtime/base/default-edit-composer-runtime-core.ts](packages/core/src/runtime/base/default-edit-composer-runtime-core.ts)
- [packages/core/src/runtime/base/default-thread-composer-runtime-core.ts](packages/core/src/runtime/base/default-thread-composer-runtime-core.ts)
- [packages/core/src/runtime/interfaces/composer-runtime-core.ts](packages/core/src/runtime/interfaces/composer-runtime-core.ts)
- [packages/core/src/runtimes/remote-thread-list/adapter-changed.ts](packages/core/src/runtimes/remote-thread-list/adapter-changed.ts)
- [packages/core/src/runtimes/remote-thread-list/optimistic-state.test.ts](packages/core/src/runtimes/remote-thread-list/optimistic-state.test.ts)
- [packages/core/src/runtimes/remote-thread-list/optimistic-state.ts](packages/core/src/runtimes/remote-thread-list/optimistic-state.ts)
- [packages/core/src/runtimes/remote-thread-list/types.ts](packages/core/src/runtimes/remote-thread-list/types.ts)
- [packages/core/src/store/clients/external-thread.ts](packages/core/src/store/clients/external-thread.ts)
- [packages/core/src/store/clients/runtime-adapter.ts](packages/core/src/store/clients/runtime-adapter.ts)
- [packages/core/src/store/clients/single-thread-list.ts](packages/core/src/store/clients/single-thread-list.ts)
- [packages/core/src/store/clients/suggestions.ts](packages/core/src/store/clients/suggestions.ts)
- [packages/core/src/store/runtime-clients/composer-runtime-client.ts](packages/core/src/store/runtime-clients/composer-runtime-client.ts)
- [packages/core/src/store/runtime-clients/thread-runtime-client.ts](packages/core/src/store/runtime-clients/thread-runtime-client.ts)
- [packages/core/src/store/scopes/composer.ts](packages/core/src/store/scopes/composer.ts)
- [packages/core/src/store/scopes/suggestions.ts](packages/core/src/store/scopes/suggestions.ts)
- [packages/core/src/store/scopes/thread.ts](packages/core/src/store/scopes/thread.ts)
- [packages/core/src/tests/RemoteThreadListThreadListRuntimeCore-loadMore.test.ts](packages/core/src/tests/RemoteThreadListThreadListRuntimeCore-loadMore.test.ts)
- [packages/core/src/tests/composer-can-cancel.test.ts](packages/core/src/tests/composer-can-cancel.test.ts)
- [packages/core/src/tests/default-edit-composer-runtime-core.test.ts](packages/core/src/tests/default-edit-composer-runtime-core.test.ts)
- [packages/core/src/tests/external-thread-attachments.test.tsx](packages/core/src/tests/external-thread-attachments.test.tsx)
- [packages/core/src/tests/external-thread-isEmpty.test.tsx](packages/core/src/tests/external-thread-isEmpty.test.tsx)
- [packages/core/src/tests/external-thread-parity.test.tsx](packages/core/src/tests/external-thread-parity.test.tsx)
- [packages/core/src/tests/external-thread-refetch.test.tsx](packages/core/src/tests/external-thread-refetch.test.tsx)
- [packages/core/src/tests/useRemoteThreadListRuntime-controlled.test.tsx](packages/core/src/tests/useRemoteThreadListRuntime-controlled.test.tsx)
- [packages/react-a2a/README.md](packages/react-a2a/README.md)
- [packages/react-a2a/src/index.ts](packages/react-a2a/src/index.ts)
- [packages/react-a2a/src/types.ts](packages/react-a2a/src/types.ts)
- [packages/react-a2a/src/useA2ARuntime.ts](packages/react-a2a/src/useA2ARuntime.ts)
- [packages/react-a2a/vitest.config.ts](packages/react-a2a/vitest.config.ts)
- [packages/react/src/tests/in-memory-thread-list.test.tsx](packages/react/src/tests/in-memory-thread-list.test.tsx)

</details>



This page documents the concrete runtime implementations in the `assistant-ui` ecosystem: `LocalRuntime`, `ExternalStoreRuntime`, `AssistantTransportRuntime`, and thread list runtimes. These implementations bridge backend AI logic with the reactive state management system.

## Overview

The runtime system is built on a layered architecture where React hooks initialize core logic and bind it to the `@assistant-ui/store` for reactive UI updates.

| Runtime | Implementation Hook | Use Case |
|---------|---------------------|----------|
| **Local** | `useLocalRuntime` | Recommended for most custom backends; manages state internally via `ChatModelAdapter`. [packages/core/src/react/runtimes/useLocalRuntime.tsx:47-49]() |
| **External Store** | `useExternalStoreRuntime` | Integration with existing state managers like Redux, Zustand, or TanStack Query. [packages/core/src/store/clients/external-thread.ts:75-118]() |
| **Assistant Transport** | `AssistantChatTransport` | High-performance streaming protocol with support for commands and tool results. [packages/core/src/react/client/RemoteThreadList.ts:33-33]() |
| **Remote Thread List** | `useRemoteThreadListRuntime` | Managing multiple threads with remote persistence and pagination. [packages/core/src/react/runtimes/RemoteThreadListThreadListRuntimeCore.tsx:94-97]() |

**Sources:**
[packages/core/src/react/runtimes/useLocalRuntime.tsx:47-49](),
[packages/core/src/store/clients/external-thread.ts:75-118](),
[packages/core/src/react/runtimes/RemoteThreadListThreadListRuntimeCore.tsx:94-97]()

---

## LocalRuntime

`LocalRuntime` is the primary entry point for developers building custom AI integrations. It manages the lifecycle of a single thread, including message history, attachments, and model execution.

### Architecture and Data Flow

```mermaid
graph TD
    subgraph "React Space"
        HOOK["useLocalRuntime()"]
        PROV["AssistantRuntimeProvider"]
    end

    subgraph "Core Entity Space"
        IMPL["AssistantRuntimeImpl"]
        THREAD["LocalThreadRuntimeCore"]
        ADAPTER["ChatModelAdapter"]
    end

    subgraph "State Space (@assistant-ui/store)"
        STORE["StoreClient"]
        AUI["useAui()"]
    end

    HOOK --> PROV
    PROV --> IMPL
    IMPL --> THREAD
    THREAD --> STORE
    STORE --> AUI
    THREAD -.->|invokes| ADAPTER
```

The `useLocalRuntime` hook accepts a `ChatModelAdapter` and configuration options such as `initialMessages` [packages/core/src/react/runtimes/useLocalRuntime.test.tsx:197-205](). It can also be integrated with `AssistantCloud` to provide managed persistence and file uploads [packages/core/src/react/runtimes/useLocalRuntime.test.tsx:99-116]().

**Sources:** [packages/core/src/react/runtimes/useLocalRuntime.test.tsx:46-62](), [packages/core/src/react/runtimes/useLocalRuntime.test.tsx:99-116]()

---

## ExternalStoreRuntime

`ExternalStoreRuntime` is designed for applications that already have a state management solution (Redux, Zustand, etc.) and wish to use `assistant-ui` as a headless UI layer.

### Implementation Details

The `useExternalStoreRuntime` hook bridges external state via the `ExternalThreadProps` interface [packages/core/src/store/clients/external-thread.ts:75-118]().

| Property | Description |
|----------|-------------|
| `messages` | The source of truth for thread messages. [packages/core/src/store/clients/external-thread.ts:76-76]() |
| `onNew` | Callback for when the user sends a new message. [packages/core/src/store/clients/external-thread.ts:92-92]() |
| `onEdit` | Callback for message edits. [packages/core/src/store/clients/external-thread.ts:93-93]() |
| `onReload` | Callback to trigger a regeneration. [packages/core/src/store/clients/external-thread.ts:94-94]() |
| `onRefetchThread` | Refetches the thread state in place. [packages/core/src/store/clients/external-thread.ts:104-104]() |

### Message Conversion

Because external stores often use custom message formats, the runtime supports a `convertMessage` callback to map external objects to the internal `ThreadMessageLike` format [apps/docs/content/docs/runtimes/custom/external-store.mdx:88-91](). For advanced use cases, `useExternalMessageConverter` provides a `joinStrategy` to merge adjacent assistant message chunks [apps/docs/content/docs/runtimes/custom/external-store.mdx:180-195]().

### Architecture for External Stores

```mermaid
graph TD
    subgraph "User Application"
        STATE["Zustand / Redux Store"]
        HANDLERS["onNew / onEdit Handlers"]
    end

    subgraph "Assistant-UI Bridge"
        ADAPTER["ExternalStoreAdapter"]
        CONV["useExternalMessageConverter"]
        RUNTIME["useExternalStoreRuntime"]
    end

    subgraph "UI Layer"
        COMP["Assistant-UI Components"]
    end

    STATE -->|messages| CONV
    CONV --> ADAPTER
    ADAPTER --> RUNTIME
    RUNTIME --> COMP
    COMP -->|user actions| HANDLERS
    HANDLERS -->|dispatch| STATE
```

**Sources:** [packages/core/src/store/clients/external-thread.ts:75-159](), [apps/docs/content/docs/runtimes/custom/external-store.mdx:180-198]()

---

## Thread List Runtimes

Managing multiple threads requires a specialized runtime that handles thread metadata (titles, status, timestamps) and pagination.

### RemoteThreadListThreadListRuntimeCore

This class implements the `ThreadListRuntimeCore` interface [packages/core/src/react/runtimes/RemoteThreadListThreadListRuntimeCore.tsx:94-97](). It maintains an `OptimisticState` of the thread list [packages/core/src/react/runtimes/RemoteThreadListThreadListRuntimeCore.tsx:112-114]().

### RemoteThreadListAdapter

Developers must provide a `RemoteThreadListAdapter` to define how the runtime interacts with the backend database [packages/core/src/runtimes/remote-thread-list/types.ts:45-95]().

Key methods include:
- `list()`: Fetches a page of threads with optional cursor [packages/core/src/runtimes/remote-thread-list/types.ts:46-46]().
- `initialize()`: Called when a new local thread needs to be persisted [packages/core/src/runtimes/remote-thread-list/types.ts:56-56]().
- `generateTitle()`: Returns an `AssistantStream` that streams a generated title for a thread [packages/core/src/runtimes/remote-thread-list/types.ts:57-60]().

### Managed Cloud Implementation

The `useCloudThreadListAdapter` is the canonical implementation of the adapter for `AssistantCloud` [packages/core/src/react/runtimes/cloud/useCloudThreadListAdapter.tsx:99-101](). It handles complex logic like:
- **Pagination Parsing**: Converting JSON cursors for active and archived threads [packages/core/src/react/runtimes/cloud/useCloudThreadListAdapter.tsx:54-74]().
- **Dual-List Loading**: Fetching both regular and archived threads in parallel [packages/core/src/react/runtimes/cloud/useCloudThreadListAdapter.tsx:143-158]().

### Thread List Data Flow

```mermaid
graph TD
    subgraph "Code Entities"
        CORE["RemoteThreadListThreadListRuntimeCore"]
        STATE["OptimisticState<RemoteThreadState>"]
        ADAP["RemoteThreadListAdapter"]
        HOOK_MGR["RemoteThreadListHookInstanceManager"]
    end

    subgraph "Natural Language Space"
        LIST["Thread Sidebar"]
        SWITCH["Switch Conversation"]
        ARCHIVE["Archive Thread"]
    end

    LIST --> CORE
    CORE --> STATE
    CORE -->|list/fetch| ADAP
    SWITCH -->|switchTo| HOOK_MGR
    ARCHIVE -->|archive| ADAP
    ADAP -->|update status| STATE
```

**Sources:**
[packages/core/src/react/runtimes/RemoteThreadListThreadListRuntimeCore.tsx:156-220](),
[packages/core/src/runtimes/remote-thread-list/types.ts:45-95](),
[packages/core/src/react/runtimes/cloud/useCloudThreadListAdapter.tsx:124-210]()

---

## AssistantTransportRuntime

The `AssistantTransportRuntime` (often used via framework adapters like `react-ai-sdk`) implements a high-performance protocol for streaming agent states.

It uses an `AssistantMessageAccumulator` to merge incoming chunks into a cohesive message state [packages/core/src/react/runtimes/RemoteThreadListThreadListRuntimeCore.tsx:35-35](). This runtime is preferred for complex agents that return more than just text, such as tool calls, reasoning steps, and state snapshots [apps/docs/content/docs/runtimes/pick-a-runtime.mdx:118-118]().

**Sources:**
[apps/docs/content/docs/runtimes/pick-a-runtime.mdx:111-120](),
[packages/core/src/react/runtimes/RemoteThreadListThreadListRuntimeCore.tsx:35-35]()

---

## Summary of Implementations

| Feature | LocalRuntime | ExternalStoreRuntime | RemoteThreadList |
|---------|--------------|----------------------|------------------|
| **State Ownership** | Internal (AUI) | External (User) | Managed (Database) |
| **Persistence** | Session/History Adapter | User-defined | Adapter-driven |
| **Multi-thread** | Single (default) | Via `ExternalThreadProps` | Native Support |
| **Complexity** | Low | Medium | High |

**Sources:**
[apps/docs/content/docs/runtimes/concepts/threads.mdx:18-22](),
[packages/core/src/store/clients/external-thread.ts:75-118](),
[packages/core/src/react/runtimes/RemoteThreadListThreadListRuntimeCore.tsx:94-114]()

---

# Page: Message Format and Conversion

# Message Format and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.retry.test.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.retry.test.tsx)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.running.test.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.running.test.tsx)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.test.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.test.tsx)
- [packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.tsx](packages/core/src/react/runtimes/RemoteThreadListHookInstanceManager.tsx)
- [packages/core/src/react/runtimes/RuntimeAdapterProvider.tsx](packages/core/src/react/runtimes/RuntimeAdapterProvider.tsx)
- [packages/core/src/react/runtimes/remote-thread-hook-on-tap.test.ts](packages/core/src/react/runtimes/remote-thread-hook-on-tap.test.ts)
- [packages/core/src/react/runtimes/useExternalStoreRuntime.lifecycle.test.tsx](packages/core/src/react/runtimes/useExternalStoreRuntime.lifecycle.test.tsx)
- [packages/core/src/react/types/MessagePartComponentTypes.ts](packages/core/src/react/types/MessagePartComponentTypes.ts)
- [packages/core/src/runtime/api/thread-list-item-runtime.ts](packages/core/src/runtime/api/thread-list-item-runtime.ts)
- [packages/core/src/runtime/base/base-thread-runtime-core.test.ts](packages/core/src/runtime/base/base-thread-runtime-core.test.ts)
- [packages/core/src/runtime/base/base-thread-runtime-core.ts](packages/core/src/runtime/base/base-thread-runtime-core.ts)
- [packages/core/src/runtime/utils/message-repository.ts](packages/core/src/runtime/utils/message-repository.ts)
- [packages/core/src/runtime/utils/thread-message-like.ts](packages/core/src/runtime/utils/thread-message-like.ts)
- [packages/core/src/runtimes/external-store/external-store-thread-list-runtime-core.ts](packages/core/src/runtimes/external-store/external-store-thread-list-runtime-core.ts)
- [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts](packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts)
- [packages/core/src/runtimes/local/local-thread-runtime-core.test.ts](packages/core/src/runtimes/local/local-thread-runtime-core.test.ts)
- [packages/core/src/runtimes/local/local-thread-runtime-core.ts](packages/core/src/runtimes/local/local-thread-runtime-core.ts)
- [packages/core/src/tests/MessageRepository.test.ts](packages/core/src/tests/MessageRepository.test.ts)
- [packages/core/src/tests/append-interactable-snapshots.test.ts](packages/core/src/tests/append-interactable-snapshots.test.ts)
- [packages/core/src/tests/external-store-thread-list-runtime-core.test.ts](packages/core/src/tests/external-store-thread-list-runtime-core.test.ts)
- [packages/core/src/tests/external-store-thread-runtime-core-adapter.test.ts](packages/core/src/tests/external-store-thread-runtime-core-adapter.test.ts)
- [packages/core/src/tests/external-store-thread-runtime-core.test.ts](packages/core/src/tests/external-store-thread-runtime-core.test.ts)
- [packages/core/src/tests/thread-message-like.test.ts](packages/core/src/tests/thread-message-like.test.ts)
- [packages/core/src/types/message.ts](packages/core/src/types/message.ts)
- [packages/core/src/utils/id.ts](packages/core/src/utils/id.ts)
- [packages/react/src/tests/RemoteThreadListRuntime.adapterProvider.test.tsx](packages/react/src/tests/RemoteThreadListRuntime.adapterProvider.test.tsx)
- [packages/react/src/tests/RemoteThreadListRuntime.deferredProvider.test.tsx](packages/react/src/tests/RemoteThreadListRuntime.deferredProvider.test.tsx)
- [packages/react/src/tests/RemoteThreadListRuntime.reloadMainThread.test.tsx](packages/react/src/tests/RemoteThreadListRuntime.reloadMainThread.test.tsx)
- [packages/react/src/tests/remote-thread-list-test-helpers.ts](packages/react/src/tests/remote-thread-list-test-helpers.ts)

</details>



This document explains how the system converts between external message formats (from AI backends like LangChain and AI SDK) and the internal `ThreadMessage` format used throughout the runtime. This conversion layer enables the runtime to work with multiple backend providers while presenting a consistent interface to UI components.

For information about the streaming protocol and chunk parsing, see [Stream Protocol and Message Chunks](4.1). For information about how messages flow through the runtime system, see [Runtime Architecture](3.1).

---

## Message Format Overview

The system maintains a clear separation between external backend formats and the internal representation.

### Internal Format: ThreadMessage

All messages within the runtime use the `ThreadMessage` format. When interacting with external stores or custom state, the library uses `ThreadMessageLike` as a flexible input type that is converted to the strict `ThreadMessage` format by the runtime via `fromThreadMessageLike`.

| Message Role | Type | Purpose |
|--------------|------|---------|
| `user` | `ThreadUserMessage` | User-generated messages with content and attachments. |
| `assistant` | `ThreadAssistantMessage` | AI-generated responses with content, tool calls, and reasoning. |
| `system` | `ThreadSystemMessage` | System instructions and context. |

Sources: [packages/core/src/types/message.ts:14-250](), [packages/core/src/runtime/utils/thread-message-like.ts:39-100]()

### External Formats

The system supports multiple external message formats through specialized adapters and converters:

| Format | Package | Backend Integration |
|--------|---------|---------------------|
| `UIMessage` | `@assistant-ui/react-ai-sdk` | Vercel AI SDK |
| `LangChainBaseMessage` | `@assistant-ui/react-langchain` | LangChain / LangGraph |
| `AppendMessage` | `@assistant-ui/core` | Internal structure for new message submission |
| `ThreadMessageLike` | `@assistant-ui/core` | External store integration |
| `AuiV0Message` | `@assistant-ui/core` | Assistant Cloud persistence format |

Sources: [packages/core/src/runtime/utils/thread-message-like.ts:39-100](), [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:23-25]()

---

## Message Conversion Architecture

The conversion layer bridges "Natural Language Space" (messages, reasoning, tool results) to "Code Entity Space" (Runtimes, Repositories, Adapters).

```mermaid
graph TD
    subgraph "External_Formats"
        ThreadMessageLike["ThreadMessageLike<br/>(thread-message-like.ts)"]
        AuiV0["AuiV0Message<br/>(auiV0.ts)"]
    end
    
    subgraph "Conversion_Entities"
        FromThreadMessageLike["fromThreadMessageLike<br/>(thread-message-like.ts)"]
        TMConverter["ThreadMessageConverter<br/>(thread-message-converter.ts)"]
    end
    
    subgraph "Runtime_Entities"
        ESTRTC["ExternalStoreThreadRuntimeCore<br/>(external-store-thread-runtime-core.ts)"]
        Repo["MessageRepository<br/>(message-repository.ts)"]
        Accumulator["AssistantMessageAccumulator<br/>(assistant-message-accumulator.ts)"]
    end
    
    ThreadMessageLike --> FromThreadMessageLike
    FromThreadMessageLike --> ESTRTC
    ESTRTC -- "uses" --> TMConverter
    
    ESTRTC -- "manages" --> Repo
    
    Stream["AssistantStreamChunk"] --> Accumulator
    Accumulator -- "accumulates into" --> ThreadMessage["AssistantMessage / ThreadMessage"]
```

**Diagram: Message Conversion Pipeline**

Sources: [packages/core/src/runtime/utils/thread-message-like.ts:113-216](), [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:137-137](), [packages/core/src/runtime/utils/message-repository.ts:110-112]()

---

## ThreadMessageLike Conversion

The `fromThreadMessageLike` utility function converts flexible external objects into strict internal `ThreadMessage` objects.

### Conversion Logic

The function `fromThreadMessageLike` [packages/core/src/runtime/utils/thread-message-like.ts:113-216]() performs the following:
- **ID Generation**: Assigns a `fallbackId` if the input lacks one [packages/core/src/runtime/utils/thread-message-like.ts:120]().
- **Role Validation**: Enforces that attachments are `user`-only [packages/core/src/runtime/utils/thread-message-like.ts:144-145]() and `status`/`steps` are `assistant`-only [packages/core/src/runtime/utils/thread-message-like.ts:147-151]().
- **Data Part Conversion**: Supports `data-*` prefixed types, converting them to standard `data` parts [packages/core/src/runtime/utils/thread-message-like.ts:102-108]().
- **Part Sanitization**:
    - **Text/Reasoning**: Filters out empty strings or parts with no renderable content [packages/core/src/runtime/utils/thread-message-like.ts:162-169]().
    - **Images**: Validates data URLs and protocol schemes (https, blob) [packages/core/src/runtime/utils/thread-message-like.ts:129-142]().
    - **Tool Calls**: Normalizes `args` and `argsText`. If `args` is provided, it generates `argsText`; otherwise, it parses `argsText` into `args` [packages/core/src/runtime/utils/thread-message-like.ts:184-205]().

Sources: [packages/core/src/runtime/utils/thread-message-like.ts:102-216]()

---

## Message Repository and Branching

The `MessageRepository` is the central authority for managing the message tree, supporting branching and optimistic updates.

### Key Implementation Details
- **Tree Structure**: Messages are stored as a linked tree using `RepositoryMessage` nodes, each containing `prev`, `next`, and `children` pointers [packages/core/src/runtime/utils/message-repository.ts:75-79]().
- **Canonical Head**: The repository tracks a `head` message. The `canonicalHeadId` excludes optimistic messages, providing the nearest persisted ancestor [packages/core/src/runtime/utils/message-repository.ts:198-206]().
- **Branch Management**: `addOrUpdateMessage` handles linking new messages to parents. If a message is added to a parent that already has children, it creates a new branch [packages/core/src/runtime/utils/message-repository.ts:231-250]().
- **Exporting**: `ExportedMessageRepository` provides utilities to convert arrays of `ThreadMessageLike` into branchable repository structures [packages/core/src/runtime/utils/message-repository.ts:23-68]().

Sources: [packages/core/src/runtime/utils/message-repository.ts:8-250]()

---

## External Store Reconciliation

The `ExternalStoreThreadRuntimeCore` manages the reconciliation between the UI state and an external state provider (e.g., a database or a third-party state hook).

### Implementation and Data Flow
- **Adapter Binding**: The runtime uses `__internal_setAdapter` to connect to an `ExternalStoreAdapter`. It derives capabilities (edit, reload, cancel) based on the presence of callback functions in the adapter [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:172-216]().
- **Message Syncing**: It uses `ThreadMessageConverter` to transform messages from the adapter's format into `ThreadMessage`. It performs optimistic reconciliation, matching incoming messages by ID or content to resolve local pending states [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:137-140](), [packages/core/src/tests/external-store-thread-runtime-core.test.ts:214-226]().
- **Thread List Management**: `ExternalStoreThreadListRuntimeCore` manages multiple threads, handling switching between threads and creating new thread instances via a `threadFactory` [packages/core/src/runtimes/external-store/external-store-thread-list-runtime-core.ts:27-158]().

```mermaid
graph TD
    subgraph "External_Store_Runtime"
        Runtime["ExternalStoreThreadRuntimeCore<br/>(external-store-thread-runtime-core.ts)"]
        Converter["ThreadMessageConverter<br/>(thread-message-converter.ts)"]
    end

    subgraph "Adapter_Interface"
        Adapter["ExternalStoreAdapter<br/>(external-store-adapter.ts)"]
    end

    Adapter -- "provides raw messages" --> Runtime
    Runtime -- "calls" --> Converter
    Converter -- "returns ThreadMessage" --> Runtime
    Runtime -- "updates" --> Repository["MessageRepository<br/>(message-repository.ts)"]
```

**Diagram: External Store Reconciliation**

Sources: [packages/core/src/runtimes/external-store/external-store-thread-runtime-core.ts:80-216](), [packages/core/src/runtimes/external-store/external-store-thread-list-runtime-core.ts:27-173]()

---

# Page: Tool Execution and HITL System

# Tool Execution and HITL System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-surface/assistant-ui__metro.ts](api-surface/assistant-ui__metro.ts)
- [api-surface/assistant-ui__next.ts](api-surface/assistant-ui__next.ts)
- [api-surface/assistant-ui__vite.ts](api-surface/assistant-ui__vite.ts)
- [api-surface/assistant-ui__x-generative-compiler.ts](api-surface/assistant-ui__x-generative-compiler.ts)
- [apps/docs/content/docs/tools/defining-tools.mdx](apps/docs/content/docs/tools/defining-tools.mdx)
- [apps/docs/content/docs/tools/interactables.mdx](apps/docs/content/docs/tools/interactables.mdx)
- [packages/assistant-stream/src/core/converters/toGenericMessages.test.ts](packages/assistant-stream/src/core/converters/toGenericMessages.test.ts)
- [packages/assistant-stream/src/core/converters/toGenericMessages.ts](packages/assistant-stream/src/core/converters/toGenericMessages.ts)
- [packages/assistant-stream/src/core/modules/tool-call.ts](packages/assistant-stream/src/core/modules/tool-call.ts)
- [packages/assistant-stream/src/core/tool/ToolCallReader.test.ts](packages/assistant-stream/src/core/tool/ToolCallReader.test.ts)
- [packages/assistant-stream/src/core/tool/ToolCallReader.ts](packages/assistant-stream/src/core/tool/ToolCallReader.ts)
- [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts](packages/assistant-stream/src/core/tool/ToolExecutionStream.ts)
- [packages/assistant-stream/src/core/tool/ToolResponse.ts](packages/assistant-stream/src/core/tool/ToolResponse.ts)
- [packages/assistant-stream/src/core/tool/schema-utils.test.ts](packages/assistant-stream/src/core/tool/schema-utils.test.ts)
- [packages/assistant-stream/src/core/tool/schema-utils.ts](packages/assistant-stream/src/core/tool/schema-utils.ts)
- [packages/assistant-stream/src/core/tool/tool-types.ts](packages/assistant-stream/src/core/tool/tool-types.ts)
- [packages/assistant-stream/src/core/tool/toolResultStream.test.ts](packages/assistant-stream/src/core/tool/toolResultStream.test.ts)
- [packages/assistant-stream/src/core/tool/toolResultStream.ts](packages/assistant-stream/src/core/tool/toolResultStream.ts)
- [packages/assistant-stream/src/core/tool/type-path-utils.ts](packages/assistant-stream/src/core/tool/type-path-utils.ts)
- [packages/core/src/react/RuntimeAdapter.ts](packages/core/src/react/RuntimeAdapter.ts)
- [packages/core/src/react/client/Interactables.test.ts](packages/core/src/react/client/Interactables.test.ts)
- [packages/core/src/react/client/Interactables.ts](packages/core/src/react/client/Interactables.ts)
- [packages/core/src/react/client/Tools.ts](packages/core/src/react/client/Tools.ts)
- [packages/core/src/react/interactables-legacy/Interactables.test.ts](packages/core/src/react/interactables-legacy/Interactables.test.ts)
- [packages/core/src/react/interactables-legacy/Interactables.ts](packages/core/src/react/interactables-legacy/Interactables.ts)
- [packages/core/src/react/model-context/define-toolkit.ts](packages/core/src/react/model-context/define-toolkit.ts)
- [packages/core/src/react/model-context/toolbox.ts](packages/core/src/react/model-context/toolbox.ts)
- [packages/core/src/react/model-context/useAssistantTool.ts](packages/core/src/react/model-context/useAssistantTool.ts)
- [packages/core/src/react/model-context/useAssistantToolUI.ts](packages/core/src/react/model-context/useAssistantToolUI.ts)
- [packages/core/src/runtimes/tool-invocations/EDGE_CASES.md](packages/core/src/runtimes/tool-invocations/EDGE_CASES.md)
- [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.test.ts](packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.test.ts)
- [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts](packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts)
- [packages/core/src/tests/interactables-toolui-migration.test.tsx](packages/core/src/tests/interactables-toolui-migration.test.tsx)
- [packages/core/src/tests/tools-scope-migration.test.tsx](packages/core/src/tests/tools-scope-migration.test.tsx)
- [packages/metro/src/index.ts](packages/metro/src/index.ts)
- [packages/metro/src/transformer.ts](packages/metro/src/transformer.ts)
- [packages/next/src/loader.ts](packages/next/src/loader.ts)
- [packages/next/src/with-aui.test.ts](packages/next/src/with-aui.test.ts)
- [packages/next/src/with-aui.ts](packages/next/src/with-aui.ts)
- [packages/react-data-stream/src/converters/toLanguageModelMessages.test.ts](packages/react-data-stream/src/converters/toLanguageModelMessages.test.ts)
- [packages/react-data-stream/src/converters/toLanguageModelMessages.ts](packages/react-data-stream/src/converters/toLanguageModelMessages.ts)
- [packages/react-data-stream/src/index.ts](packages/react-data-stream/src/index.ts)
- [packages/react-data-stream/src/useCloudRuntime.ts](packages/react-data-stream/src/useCloudRuntime.ts)
- [packages/react-data-stream/src/useDataStreamRuntime.test.ts](packages/react-data-stream/src/useDataStreamRuntime.test.ts)
- [packages/react-data-stream/src/useDataStreamRuntime.ts](packages/react-data-stream/src/useDataStreamRuntime.ts)
- [packages/react-generative-ui/src/defineGenerativeComponents.ts](packages/react-generative-ui/src/defineGenerativeComponents.ts)
- [packages/vite/src/index.ts](packages/vite/src/index.ts)

</details>



## Purpose and Scope

This document describes the tool execution infrastructure and human-in-the-loop (HITL) system in `assistant-ui`. It covers the tool invocation lifecycle, the `"use generative"` compiler system, the `ToolCallReader` for streaming arguments, and human-in-the-loop patterns. The system supports cross-platform execution (Web, React Native, Ink) and provides specialized hooks for managing tool state and rendering.

---

## Tool Invocation Architecture

### Overview

The tool system bridges the gap between structured model outputs and executable code. It manages the transition from streaming JSON fragments to validated function arguments and finally to rendered UI components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        AssistantMsg["Assistant Message"]
    end

    subgraph "Code Entity Space"
        StreamChunk["AssistantStreamChunk<br/>(type: 'tool-call')"]
        ToolExecutionStream["ToolExecutionStream"]
        ToolCallReader["ToolCallReader"]
        UnstableRunPendingTools["unstable_runPendingTools"]
        ToolResponse["ToolResponse"]
        ToolInvocationTracker["ToolInvocationTracker"]
        GenerativeCompiler["x-generative-compiler"]
    end

    AssistantMsg -->|"contains"| StreamChunk
    StreamChunk --> ToolExecutionStream
    ToolExecutionStream -->|"manages"| ToolCallReader
    ToolExecutionStream -->|"produces"| ToolResponse
    UnstableRunPendingTools -->|"uses"| ToolExecutionStream
    ToolInvocationTracker -->|"coordinates"| ToolExecutionStream
    GenerativeCompiler -->|"splits"| ToolInvocationTracker
```
**Diagram: Tool Invocation Flow**

Sources: [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:121-124](), [packages/assistant-stream/src/core/tool/toolResultStream.ts:204-209](), [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts:116-120](), [packages/assistant-stream/src/core/tool/ToolResponse.ts:8-12]()

### Tool Definition and Schemas

Tools are defined using `defineToolkit`, which accepts a map of tool definitions. Parameters are defined using `JSONSchema7` or `StandardSchemaV1` (e.g., Zod). [apps/docs/content/docs/tools/defining-tools.mdx:7-10](), [packages/assistant-stream/src/core/tool/toolResultStream.ts:1-6]().

| Tool Type | Field | Role |
|-----------|-------|------|
| `frontend` | `execute` | Function that runs in the browser (marked with `"use client"` in generative files). [apps/docs/content/docs/tools/defining-tools.mdx:111-111]() |
| `backend` | `execute` | Function that runs on the server (default in generative files). [apps/docs/content/docs/tools/defining-tools.mdx:184-184]() |
| `human` | `execute` | Initialized via `humanTool()`. Execution is paused for manual intervention. [apps/docs/content/docs/tools/defining-tools.mdx:186-186]() |
| `provider` | `execute` | Initialized via `providerTool()`. Forwards config directly to model providers. [apps/docs/content/docs/tools/defining-tools.mdx:188-188]() |
| `mcp` | `server` | External tool provided via Model Context Protocol server. [apps/docs/content/docs/tools/defining-tools.mdx:21-24]() |

The system uses `isStandardSchemaV1` to detect and validate arguments against modern schema libraries before execution. [packages/assistant-stream/src/core/tool/toolResultStream.ts:54-63](). If validation fails, the `experimental_onSchemaValidationError` handler is invoked. [packages/assistant-stream/src/core/tool/toolResultStream.ts:96-104]().

Sources: [packages/assistant-stream/src/core/tool/toolResultStream.ts:65-181](), [apps/docs/content/docs/tools/defining-tools.mdx:7-10](), [packages/assistant-stream/src/core/tool/schema-utils.ts:3-6]()

---

## The Generative Compiler (`"use generative"`)

The compiler allows developers to co-locate schemas, executors, and renderers in a single file. The compiler splits this file into client and server bundles. [apps/docs/content/docs/tools/defining-tools.mdx:33-34]().

### Build Target Logic
- **Server Build:** Keeps schemas and backend `execute` functions. Strips `render` logic. [apps/docs/content/docs/tools/defining-tools.mdx:184-184]()
- **Client Build:** Keeps schemas, `render` logic, and frontend `execute` functions. [apps/docs/content/docs/tools/defining-tools.mdx:185-185]()

### Marker Functions
In a generative file, certain markers are used to declare tool behavior without providing a runtime implementation in the same file:
- `humanTool()`: Marks a human-in-the-loop tool. [apps/docs/content/docs/tools/defining-tools.mdx:186-186]()
- `stubTool()`: Marks a tool whose executor is supplied later at runtime. [apps/docs/content/docs/tools/defining-tools.mdx:187-187]()
- `externalTool()`: Marks a backend tool defined elsewhere (e.g., in a separate MCP server). [apps/docs/content/docs/tools/defining-tools.mdx:189-189]()

Sources: [apps/docs/content/docs/tools/defining-tools.mdx:11-34](), [apps/docs/content/docs/tools/defining-tools.mdx:176-190]()

---

## Tool Execution Lifecycle

### Streaming and Parsing

As an LLM generates tool arguments, `ToolCallReader` processes incoming text deltas. It provides real-time access to partially generated arguments. [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:158-164]().

```mermaid
sequenceDiagram
    participant LLM as "Language Model"
    participant Decoder as "ToolExecutionStream"
    participant Controller as "ToolCallStreamController"
    participant ReaderImpl as "ToolCallReaderImpl"
    participant ToolExecute as "Tool.execute()"
    
    LLM->>Decoder: "text-delta (JSON fragment)"
    Decoder->>ReaderImpl: "appendArgsTextDelta(delta)"
    ReaderImpl->>ToolExecute: "reader.args -> partial object"
    LLM->>Decoder: "tool-call-args-text-finish"
    Decoder->>Controller: "setResponse(result)"
    Controller->>ToolExecute: "execute(parsedArgs, context)"
```
**Diagram: Tool Argument Streaming and Execution**

Sources: [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:175-189](), [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:190-209](), [packages/assistant-stream/src/core/modules/tool-call.ts:19-25]()

### Tool Invocation Tracking

The `ToolInvocationTracker` (internal state tracker) owns the `assistant-stream` pipeline that drives client-side execution. [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts:116-120]().

- **Exactly-Once Contract:** It ensures `streamCall` and `execute` fire exactly once per logical `toolCallId`, even if the host's `argsText` mutates or regresses mid-stream. [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts:125-130]().
- **Pipeline Resilience:** If the stream pipeline fails, the tracker attempts recovery to prevent duplicate side effects. [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts:143-152]().

Sources: [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts:116-215](), [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.test.ts:78-86]()

---

## Human-in-the-Loop (HITL) and Interrupts

### Interrupt Pattern
The HITL system allows tools to request data from the user during execution. The `ToolExecutionContext` provides a `human` callback that tools can invoke to pause and await a payload. [packages/assistant-stream/src/core/tool/toolResultStream.ts:133-139]().

- **Human Callback:** `human(payload: unknown)` resolves with the payload supplied by the UI. [packages/assistant-stream/src/core/tool/toolResultStream.ts:197-198]().
- **Tool Status:** When a tool requests human input, its status transitions to `requires-action`. [packages/assistant-stream/src/core/tool/toolResultStream.ts:208-209]().
- **Abort Handling:** The system implements a race between the execution promise and an abort promise to ensure cancellation is respected even if the tool function hangs. [packages/assistant-stream/src/core/tool/toolResultStream.ts:107-130]().

### Tool Responses and Artifacts
When a tool finishes, its result is wrapped in a `ToolResponse`. [packages/assistant-stream/src/core/tool/ToolResponse.ts:8-12]().
- **Artifacts:** Data intended for UI rendering but hidden from the model's conversation history. [packages/assistant-stream/src/core/tool/toolResultStream.ts:158-158]().
- **Model Output:** `toModelOutput` allows tools to transform their raw execution result into a specific format for the model's next turn. [packages/assistant-stream/src/core/tool/toolResultStream.ts:145-162]().

Sources: [packages/assistant-stream/src/core/tool/ToolResponse.ts:1-15](), [packages/assistant-stream/src/core/tool/toolResultStream.ts:65-181](), [packages/assistant-stream/src/core/tool/tool-types.ts:53-62]()

---

## Technical Implementation Details

### ToolCallStreamController
The `ToolCallStreamController` manages the lifecycle of a single tool call within an `AssistantStream`. It bridges the `argsText` text stream to the final tool result chunk. [packages/assistant-stream/src/core/modules/tool-call.ts:19-66]().

### ToolResultStream
`unstable_runPendingTools` is a utility for executing all "pending" tool calls within a message. It filters for `tool-call` parts, executes them in parallel, and returns an updated message containing the results. [packages/assistant-stream/src/core/tool/toolResultStream.ts:204-235]().

### Interactables System
The `Interactables` system provides a mechanism for persisting tool-generated UI state. It uses a `ModelContext` to register interactable definitions and an optional `Unstable_InteractablePersistenceAdapter` for cross-session state recovery. [packages/core/src/react/client/Interactables.ts:76-117]().

Sources: [packages/assistant-stream/src/core/modules/tool-call.ts:8-139](), [packages/assistant-stream/src/core/tool/toolResultStream.ts:204-235](), [packages/core/src/react/client/Interactables.ts:1-201]()

---

# Page: Attachment and Adapter Systems

# Attachment and Adapter Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/voice-aborted-signal-5982.md](.changeset/voice-aborted-signal-5982.md)
- [.changeset/voice-disconnect-cancelled-6085.md](.changeset/voice-disconnect-cancelled-6085.md)
- [apps/docs/content/docs/ink/adapters.mdx](apps/docs/content/docs/ink/adapters.mdx)
- [apps/docs/content/docs/ink/custom-backend.mdx](apps/docs/content/docs/ink/custom-backend.mdx)
- [examples/with-a2a/app/page.tsx](examples/with-a2a/app/page.tsx)
- [packages/core/src/adapters/attachment.test.ts](packages/core/src/adapters/attachment.test.ts)
- [packages/core/src/adapters/attachment.ts](packages/core/src/adapters/attachment.ts)
- [packages/core/src/adapters/speech.test.ts](packages/core/src/adapters/speech.test.ts)
- [packages/core/src/adapters/speech.ts](packages/core/src/adapters/speech.ts)
- [packages/core/src/adapters/voice.test.ts](packages/core/src/adapters/voice.test.ts)
- [packages/core/src/adapters/voice.ts](packages/core/src/adapters/voice.ts)
- [packages/core/src/runtime/base/base-composer-runtime-core.ts](packages/core/src/runtime/base/base-composer-runtime-core.ts)
- [packages/core/src/tests/attachment-adapters.test.ts](packages/core/src/tests/attachment-adapters.test.ts)
- [packages/core/src/tests/base-composer-runtime-core-addAttachment.test.ts](packages/core/src/tests/base-composer-runtime-core-addAttachment.test.ts)
- [packages/core/src/tests/base-composer-runtime-core-send.test.ts](packages/core/src/tests/base-composer-runtime-core-send.test.ts)
- [packages/core/src/tests/base-composer-runtime-core.test.ts](packages/core/src/tests/base-composer-runtime-core.test.ts)
- [packages/core/src/types/attachment.ts](packages/core/src/types/attachment.ts)
- [packages/core/src/utils/notify-event-listeners.ts](packages/core/src/utils/notify-event-listeners.ts)
- [packages/react-ink/src/adapters/FileStorage.test.ts](packages/react-ink/src/adapters/FileStorage.test.ts)
- [packages/react-ink/src/adapters/FileStorage.ts](packages/react-ink/src/adapters/FileStorage.ts)

</details>



## Purpose and Scope

This page documents the runtime adapter interfaces in `assistant-ui` that extend a runtime's UI capabilities: `AttachmentAdapter`, `SpeechSynthesisAdapter`, `DictationAdapter`, and `RealtimeVoiceAdapter`. It covers each interface's contract, built-in implementations, and the data flow between the UI primitives and these pluggable capabilities.

These are **runtime-level adapters for UI features**, not backend AI service adapters. For backend integration packages (Vercel AI SDK, LangGraph, etc.), see [6. Backend Integration Packages](). For the UI primitives enabled by these adapters, see [5.4. Composer and Input Components]() and [5.5. Action Bars and Toolbars]().

Sources: [packages/core/src/adapters/attachment.ts:9-16](), [packages/core/src/adapters/voice.ts:40-44](), [packages/core/src/adapters/speech.ts:22-24](), [packages/core/src/adapters/speech.ts:51-54]()

---

## Adapter System Overview

Adapters are provided as part of the runtime configuration (e.g., via `useChatRuntime` or `useLocalRuntime`). The presence of an adapter enables corresponding UI primitives. If no adapter is configured, those primitives render nothing or remain disabled.

### Code Entity Space: Adapter Interfaces

The following diagram maps natural language capabilities to the specific code entities and interfaces that implement them.

**Natural Language to Code Entity Space**
```mermaid
classDiagram
    class "AttachmentAdapter" {
        <<interface>>
        +accept: string
        +add(state: {file: File}) Promise~PendingAttachment~ | AsyncGenerator
        +send(attachment: PendingAttachment) Promise~CompleteAttachment~
        +remove(attachment: Attachment) Promise~void~
    }
    class "RealtimeVoiceAdapter" {
        <<interface>>
        +connect(options: {abortSignal?: AbortSignal}) Session
    }
    class "DictationAdapter" {
        <<interface>>
        +listen() Session
        +disableInputDuringDictation?: boolean
    }
    class "SpeechSynthesisAdapter" {
        <<interface>>
        +speak(text: string) Utterance
    }

    "AttachmentAdapter" <|.. "SimpleImageAttachmentAdapter"
    "AttachmentAdapter" <|.. "SimpleTextAttachmentAdapter"
    "AttachmentAdapter" <|.. "CompositeAttachmentAdapter"
    "RealtimeVoiceAdapter" ..> "RealtimeVoiceAdapter.Session" : creates
    "DictationAdapter" ..> "DictationAdapter.Session" : creates
```

Sources: [packages/core/src/adapters/attachment.ts:9-16](), [packages/core/src/adapters/voice.ts:4-38](), [packages/core/src/adapters/speech.ts:4-24](), [packages/core/src/adapters/speech.ts:26-54]()

---

## Attachment System

The attachment system handles the lifecycle of files within the `ComposerRuntime` and their display in `MessageRuntime`. It uses a descriptor pattern where files transition from a raw `File` to `PendingAttachment` and finally `CompleteAttachment`.

### Attachment Lifecycle and Adapters

The `AttachmentAdapter` defines how files are processed:
*   **`accept`**: A string (e.g., `image/*` or `.pdf`) that defines which files the adapter handles [packages/core/src/adapters/attachment.ts:10]().
*   **`add`**: Takes a `File` and returns a `PendingAttachment` object or an `AsyncGenerator` for multi-step processes like uploads [packages/core/src/adapters/attachment.ts:11-13]().
*   **`remove`**: Removes an attachment from the composer or storage [packages/core/src/adapters/attachment.ts:14]().
*   **`send`**: Finalizes the attachment, typically converting it into a `CompleteAttachment` containing `ThreadUserMessagePart`s [packages/core/src/adapters/attachment.ts:15]().

### Built-in Implementations
*   **`SimpleImageAttachmentAdapter`**: Handles `image/*`, providing base64 data URLs via `getFileDataURL` [packages/core/src/adapters/attachment.ts:18-50]().
*   **`SimpleTextAttachmentAdapter`**: Handles various text types, wrapping content in `<attachment>` tags [packages/core/src/adapters/attachment.ts:86-119]().
*   **`CompositeAttachmentAdapter`**: Groups multiple adapters and routes files to the first child adapter whose `accept` criteria matches the file type via `fileMatchesAccept` [packages/core/src/adapters/attachment.ts:234-263]().

### The CreateAttachment Pattern
The `addAttachment` method in `BaseComposerRuntimeCore` also supports a `CreateAttachment` descriptor. This allows adding attachments from external sources (like a drag-and-drop from a sidebar) that already have content, bypassing the `AttachmentAdapter.add` step [packages/core/src/runtime/base/base-composer-runtime-core.ts:264-278]().

**Attachment Data Flow**
```mermaid
flowchart TD
    User["User (Paste/Drop/Picker)"] --> CP["ComposerPrimitive.Root"]
    CP -- "File" --> CR["BaseComposerRuntimeCore.addAttachment()"]
    CR -- "File" --> AA["AttachmentAdapter.add({ file })"]
    AA -- "PendingAttachment" --> PA["PendingAttachment (status: 'running' | 'requires-action')"]
    PA --> CS["BaseComposerRuntimeCore.send()"]
    CS -- "PendingAttachment" --> AAS["AttachmentAdapter.send(attachment)"]
    AAS -- "CompleteAttachment" --> CA["CompleteAttachment (status: 'complete')"]
    CA --> TMP["ThreadUserMessagePart"]
    
    CR -- "CreateAttachment" --> CA_EXT["CompleteAttachment (Direct)"]
```

Sources: [packages/core/src/adapters/attachment.ts:9-16](), [packages/core/src/runtime/base/base-composer-runtime-core.ts:264-338](), [packages/core/src/runtime/base/base-composer-runtime-core.ts:232-250]()

---

## Voice and Speech Adapters

### RealtimeVoiceAdapter
This adapter enables low-latency, bidirectional voice interactions. It manages the lifecycle of a `RealtimeVoiceAdapter.Session` [packages/core/src/adapters/voice.ts:23-37]().
*   **`connect`**: Initiates a session. It supports an `AbortSignal` for cancellation [packages/core/src/adapters/voice.ts:41-43]().
*   **Session State**: Tracks `status` (`starting`, `running`, `ended`), `isMuted`, and `transcript` items [packages/core/src/adapters/voice.ts:5-21]().
*   **`createVoiceSession`**: A utility for implementers that handles listener notification and state synchronization [packages/core/src/adapters/voice.ts:61-64]().

### DictationAdapter
Enables Speech-to-Text (STT) specifically for composer input.
*   **`listen()`**: Starts a dictation session [packages/core/src/adapters/speech.ts:52]().
*   **Interim Text**: `BaseComposerRuntimeCore` manages "interim" vs "final" transcripts to provide smooth UI updates while dictating [packages/core/src/runtime/base/base-composer-runtime-core.ts:427-463]().
*   **Rebasing**: If the user types while dictating, the runtime calls `_rebaseDictation` to ensure the next transcript doesn't overwrite the manual edits [packages/core/src/runtime/base/base-composer-runtime-core.ts:129-136]().

### SpeechSynthesisAdapter
Enables Text-to-Speech (TTS) for assistant messages.
*   **`speak(text)`**: Returns a `SpeechSynthesisAdapter.Utterance` [packages/core/src/adapters/speech.ts:23]().
*   **Web Implementation**: `WebSpeechSynthesisAdapter` uses the browser's native `window.speechSynthesis` API [packages/core/src/adapters/speech.ts:56-103]().

Sources: [packages/core/src/adapters/voice.ts:4-44](), [packages/core/src/adapters/speech.ts:22-54](), [packages/core/src/runtime/base/base-composer-runtime-core.ts:427-463](), [packages/core/src/runtime/base/base-composer-runtime-core.ts:129-136]()

---

## Thread Persistence Adapters

In non-browser environments (like `react-ink` for terminals), adapters are used to bridge thread state to the filesystem.

### FileStorage Adapter
The `FileStorage` class implements an `AsyncStorageLike` interface to persist thread data to JSON files [packages/react-ink/src/adapters/FileStorage.ts:24-66]().
*   **`createFileStorageAdapter`**: Wraps `FileStorage` with a `RemoteThreadListAdapter` to enable thread listing, renaming, and archiving in CLI tools [packages/react-ink/src/adapters/FileStorage.ts:106-116]().
*   **Concurrency**: Uses unique temporary files and `rename` operations to ensure atomic writes during concurrent thread updates [packages/react-ink/src/adapters/FileStorage.ts:48-61]().

Sources: [packages/react-ink/src/adapters/FileStorage.ts:24-66](), [packages/react-ink/src/adapters/FileStorage.ts:106-116]()

---

# Page: Streaming Infrastructure (assistant-stream)

# Streaming Infrastructure (assistant-stream)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-surface/assistant-stream.ts](api-surface/assistant-stream.ts)
- [packages/assistant-stream/CHANGELOG.md](packages/assistant-stream/CHANGELOG.md)
- [packages/assistant-stream/package.json](packages/assistant-stream/package.json)
- [packages/assistant-stream/src/core/AssistantStream.ts](packages/assistant-stream/src/core/AssistantStream.ts)
- [packages/assistant-stream/src/core/accumulators/AssistantMessageStream.test.ts](packages/assistant-stream/src/core/accumulators/AssistantMessageStream.test.ts)
- [packages/assistant-stream/src/core/accumulators/AssistantMessageStream.ts](packages/assistant-stream/src/core/accumulators/AssistantMessageStream.ts)
- [packages/assistant-stream/src/core/modules/text.ts](packages/assistant-stream/src/core/modules/text.ts)
- [packages/assistant-stream/src/core/utils/stream/AssistantTransformStream.ts](packages/assistant-stream/src/core/utils/stream/AssistantTransformStream.ts)

</details>



The `assistant-stream` package provides framework-agnostic streaming utilities for processing AI assistant responses. It sits between backend adapters (AI SDK, LangGraph, Python FastAPI) and the assistant-ui runtime, handling message accumulation, throttling, tool call lifecycle management, and wire format encoding/decoding. This package enables smooth streaming experiences by buffering chunks, managing complex multi-step tool executions, and providing resumable stream capabilities.

For runtime integration patterns that consume these streams, see [Runtime System](#3). For backend-specific message conversion before streaming, see [Backend Integration Packages](#6).

**Sources:** [packages/assistant-stream/package.json:1-13]()

---

## Package Overview

The `assistant-stream` package exports several primary entry points for both TypeScript and Python environments:

| Export Path (TS) | Purpose |
|-------------|---------|
| `.` | Core streaming infrastructure: `AssistantMessageAccumulator`, `AssistantStream`, and wire format types. [packages/assistant-stream/package.json:18-21]() |
| `./utils` | Framework-agnostic utilities: `toToolsJSONSchema`, `toGenericMessages` for converting between AI framework formats. [packages/assistant-stream/package.json:22-25]() |
| `./resumable` | Utilities for persisting and replaying in-flight streams after disconnects. [packages/assistant-stream/package.json:26-29]() |
| `./resumable/redis` | Redis adapters for resumable stream persistence using the `redis` library. [packages/assistant-stream/package.json:30-33]() |
| `./resumable/ioredis` | Redis adapters for resumable stream persistence using the `ioredis` library. [packages/assistant-stream/package.json:34-37]() |

The package manages structured content via `AssistantStreamChunk`, supporting text, reasoning, tool calls, and results. Recent updates include support for `reasoning` parts with summaries [packages/assistant-stream/CHANGELOG.md:49-49]() and `strict: false` mode for reconciling malformed stream input [packages/assistant-stream/CHANGELOG.md:63-63]().

**Sources:** [packages/assistant-stream/package.json:17-40](), [packages/assistant-stream/CHANGELOG.md:49-63]()

---

## Architecture Position in Stream Pipeline

The `assistant-stream` package is a crucial intermediary in the data flow. It processes raw stream data, decodes it into structured chunks, and accumulates these chunks into complete, renderable messages.

**Data flow through the streaming pipeline (code entities):**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
    LLM["LLM Response\n(Tokens)"]
    end

    subgraph "Code Entity Space"
    PythonRunController["RunController\n(python/assistant-stream/src/assistant_stream/create_run.py)"]
    TSDataStreamEncoder["DataStreamEncoder\n(packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts)"]
    TSDataStreamDecoder["DataStreamDecoder\n(packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts)"]
    TSAccumulator["AssistantMessageAccumulator\n(packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts)"]
    Runtime["ThreadRuntime\n(@assistant-ui/react)"]
    
    LLM --> PythonRunController
    PythonRunController -->|"HTTP Stream (Wire Format)"| TSDataStreamDecoder
    TSDataStreamDecoder --> TSAccumulator
    TSAccumulator -->|"AssistantMessage"| Runtime

    subgraph "Alternative Frontend Path"
    TSAssistantStreamController["AssistantStreamController\n(packages/assistant-stream/src/core/modules/assistant-stream.ts)"]
    TSAssistantStreamController --> TSDataStreamEncoder
    TSDataStreamEncoder -->|"HTTP Stream (Wire Format)"| TSDataStreamDecoder
    end
```

**Sources:** [packages/assistant-stream/package.json:2-12](), [packages/assistant-stream/src/core/AssistantStream.ts:27-39](), [packages/assistant-stream/src/core/accumulators/AssistantMessageStream.ts:6-17]()

**Key entities and their roles:**

| Entity | Role |
|-------|------|
| `AssistantStreamController` | Imperative writer for constructing an `AssistantStream`, handling part boundaries like `appendText` or `addToolCallPart`. [api-surface/assistant-stream.ts:196-210]() |
| `AssistantMessageAccumulator` | Aggregates `AssistantStreamChunk`s into a complete `AssistantMessage`, handling part updates and `parentId` preservation. [api-surface/assistant-stream.ts:55-62]() |
| `AssistantStream` | Normalized internal stream format (`ReadableStream<AssistantStreamChunk>`) used by encoders and decoders. [packages/assistant-stream/src/core/AssistantStream.ts:11-11]() |
| `AssistantMessageStream` | Wraps a message stream, providing utilities like `unstable_result()` to await the final message state. [packages/assistant-stream/src/core/accumulators/AssistantMessageStream.ts:6-19]() |
| `AssistantTransformStream` | Base class for creating custom stream transformers that output `AssistantStreamChunk`s. [packages/assistant-stream/src/core/utils/stream/AssistantTransformStream.ts:27-30]() |

---

## Wire Format and Stream Decoding

The `assistant-stream` package defines a normalized protocol where chunks are transmitted as a stream of bytes. It provides multiple encoders and decoders to handle different wire formats.

**Protocol Mapping (DataStream serialization):**
```mermaid
graph TD
    Chunk["AssistantStreamChunk\n(packages/assistant-stream/src/core/AssistantStreamChunk.ts)"]
    TSEncoder["AssistantStreamEncoder\n(packages/assistant-stream/src/core/AssistantStream.ts)"]
    
    Chunk -- "text-delta" --> TSEncoder
    TSEncoder -- "0:{...}\n" --> WireFormat["Wire Format\n(text/plain)"]

    Chunk -- "part-start (tool-call)" --> TSEncoder
    TSEncoder -- "b:{...}\n" --> WireFormat

    Chunk -- "result" --> TSEncoder
    TSEncoder -- "a:{...}\n" --> WireFormat

    Chunk -- "update-state" --> TSEncoder
    TSEncoder -- "aui-state:{...}\n" --> WireFormat

    WireFormat --> TSDataStreamDecoder["AssistantStream.fromResponse\n(packages/assistant-stream/src/core/AssistantStream.ts)"]
    TSDataStreamDecoder --> ParsedChunk["AssistantStreamChunk\n(Parsed)"]
```

The system supports standard `PlainText`, `AssistantTransport` (for resumable streams), and `DataStream` formats. Decoders use `secure-json-parse` to prevent prototype pollution [packages/assistant-stream/package.json:59-59](). The encoder now emits a reasoning part-start frame to carry `unstable_summary` fields over the data stream [packages/assistant-stream/CHANGELOG.md:49-49]().

**Sources:** [packages/assistant-stream/src/core/AssistantStream.ts:27-56](), [packages/assistant-stream/CHANGELOG.md:49-49]()

---

## Message Accumulation and State Management

The `AssistantMessageAccumulator` maintains the state of an `AssistantMessage` as chunks arrive. It handles `text-delta` by appending to existing parts and `tool-call` by initializing `ToolCallPart` with metadata. The accumulator is designed to be resilient, featuring an opt-in `strict: false` mode to reconcile malformed stream input instead of throwing [packages/assistant-stream/CHANGELOG.md:63-63]().

For an in-depth explanation of how `AssistantMessageAccumulator` works, refer to [Message Accumulation and Throttling](#4.2).

**Sources:** [packages/assistant-stream/CHANGELOG.md:63-63](), [api-surface/assistant-stream.ts:55-62]()

---

## Tool Call Streaming

Tool calls are managed through the streaming controller. Recent fixes ensure that streamed tool arguments are preserved even when other content (like text deltas) is interleaved [packages/assistant-stream/CHANGELOG.md:47-47](). The system also isolates overlapping tool executions that reuse a `toolCallId` to prevent state leakage [packages/assistant-stream/CHANGELOG.md:21-21]().

To understand the intricacies of tool call lifecycle management, see [Tool Call Streaming](#4.3).

**Sources:** [packages/assistant-stream/CHANGELOG.md:21-21](), [packages/assistant-stream/CHANGELOG.md:47-47]()

---

## Backend Integration Utilities

Utilities provided in the `utils` export path facilitate integration with various AI frameworks. The package also includes a `resumable` stream system, which allows a `store` (like Redis or ioredis) to capture an `AssistantStream` so it can be replayed if a client reloads or disconnects.

Key utility updates:
- `toGenericMessages`: Now carries `filename` fields for file and image parts to ensure model providers receive proper context [packages/assistant-stream/CHANGELOG.md:71-73]().
- `Resumable Reader`: Now awaits cleanup during cancellation and releases readers after failures to ensure resource stability [packages/assistant-stream/CHANGELOG.md:25-25](), [packages/assistant-stream/CHANGELOG.md:57-57]().
- `Redis Store`: Prevents stale data from leaking into reacquired Redis streams [packages/assistant-stream/CHANGELOG.md:27-27]().

For details on schema conversion and Python integration, see [Backend Integration Utilities](#4.4).

**Sources:** [packages/assistant-stream/CHANGELOG.md:25-27](), [packages/assistant-stream/CHANGELOG.md:57-57](), [packages/assistant-stream/CHANGELOG.md:71-73]()

---

## Child Pages
- [Stream Protocol and Message Chunks](#4.1) — Details on `AssistantStreamChunk` types, `DataStream` serialization, and `AssistantTransport`.
- [Message Accumulation and Throttling](#4.2) — Explanation of `AssistantMessageAccumulator`, `parentId` grouping, and error reconciliation.
- [Tool Call Streaming](#4.3) — Documentation on `argsText` management, parallel execution, and lifecycle handling.
- [Backend Integration Utilities](#4.4) — Details on `toToolsJSONSchema`, `toGenericMessages`, and the resumable stream system (Redis/InMemory).

---

# Page: Stream Protocol and Message Chunks

# Stream Protocol and Message Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/assistant-stream/CHANGELOG.md](packages/assistant-stream/CHANGELOG.md)
- [packages/assistant-stream/package.json](packages/assistant-stream/package.json)
- [packages/assistant-stream/src/core/AssistantStreamChunk.ts](packages/assistant-stream/src/core/AssistantStreamChunk.ts)
- [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.test.ts](packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.test.ts)
- [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts](packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts)
- [packages/assistant-stream/src/core/modules/assistant-stream.test.ts](packages/assistant-stream/src/core/modules/assistant-stream.test.ts)
- [packages/assistant-stream/src/core/modules/assistant-stream.ts](packages/assistant-stream/src/core/modules/assistant-stream.ts)
- [packages/assistant-stream/src/core/modules/tool-call.test.ts](packages/assistant-stream/src/core/modules/tool-call.test.ts)
- [packages/assistant-stream/src/core/serialization/assistant-transport/AssistantTransport.test.ts](packages/assistant-stream/src/core/serialization/assistant-transport/AssistantTransport.test.ts)
- [packages/assistant-stream/src/core/serialization/assistant-transport/AssistantTransport.ts](packages/assistant-stream/src/core/serialization/assistant-transport/AssistantTransport.ts)
- [packages/assistant-stream/src/core/serialization/data-stream/DataStream.test.ts](packages/assistant-stream/src/core/serialization/data-stream/DataStream.test.ts)
- [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts](packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts)
- [packages/assistant-stream/src/core/serialization/data-stream/chunk-types.ts](packages/assistant-stream/src/core/serialization/data-stream/chunk-types.ts)
- [packages/assistant-stream/src/core/serialization/ui-message-stream/UIMessageStream.test.ts](packages/assistant-stream/src/core/serialization/ui-message-stream/UIMessageStream.test.ts)
- [packages/assistant-stream/src/core/serialization/ui-message-stream/UIMessageStream.ts](packages/assistant-stream/src/core/serialization/ui-message-stream/UIMessageStream.ts)
- [packages/assistant-stream/src/core/serialization/ui-message-stream/chunk-types.ts](packages/assistant-stream/src/core/serialization/ui-message-stream/chunk-types.ts)
- [packages/assistant-stream/src/core/utils/stream/LineDecoderStream.test.ts](packages/assistant-stream/src/core/utils/stream/LineDecoderStream.test.ts)
- [packages/assistant-stream/src/core/utils/stream/LineDecoderStream.ts](packages/assistant-stream/src/core/utils/stream/LineDecoderStream.ts)
- [packages/assistant-stream/src/core/utils/stream/SSE.test.ts](packages/assistant-stream/src/core/utils/stream/SSE.test.ts)
- [packages/assistant-stream/src/core/utils/stream/SSE.ts](packages/assistant-stream/src/core/utils/stream/SSE.ts)
- [packages/assistant-stream/src/core/utils/stream/SSEEventDecoderStream.test.ts](packages/assistant-stream/src/core/utils/stream/SSEEventDecoderStream.test.ts)
- [packages/assistant-stream/src/core/utils/stream/SSEEventDecoderStream.ts](packages/assistant-stream/src/core/utils/stream/SSEEventDecoderStream.ts)
- [packages/assistant-stream/src/core/utils/stream/merge.test.ts](packages/assistant-stream/src/core/utils/stream/merge.test.ts)
- [packages/assistant-stream/src/core/utils/stream/merge.ts](packages/assistant-stream/src/core/utils/stream/merge.ts)
- [packages/assistant-stream/src/core/utils/types.ts](packages/assistant-stream/src/core/utils/types.ts)
- [packages/assistant-stream/src/index.ts](packages/assistant-stream/src/index.ts)
- [packages/assistant-stream/src/resumable/createResumableAssistantStreamResponse.test.ts](packages/assistant-stream/src/resumable/createResumableAssistantStreamResponse.test.ts)

</details>



## Purpose and Scope

The `assistant-stream` package defines a cross-language streaming protocol designed for delivering AI assistant responses in real-time. It serves as a unified streaming format used across diverse backends and frontends within the `assistant-ui` ecosystem. This protocol:

- Abstracts the complexities of various streaming implementations.
- Enables fine-grained streaming of assistant responses, including text, tool calls, results, and metadata.
- Supports multiple concurrent parts within a message via path addressing or `parentId` grouping.
- Integrates with assistant UI components to render streaming chat UIs seamlessly.

This page covers the specification and key components of this streaming protocol, including its fundamental types (`AssistantStreamChunk`), serialization formats (`DataStream` and `AssistantTransport`), chunk types (text, tool calls, updates, errors), and how events flow through the system.

Sources: [packages/assistant-stream/package.json:2-12](), [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts:21-28](), [packages/assistant-stream/src/core/modules/assistant-stream.ts:36-42]()

---

## AssistantStreamChunk Data Model

At the heart of the streaming protocol is the `AssistantStreamChunk` type, a discriminated union that represents discrete streaming events or fragments within an assistant response.

Each chunk has:
- A `type` field to identify the kind of chunk/event.
- A `path` (an array of numbers) to indicate the positional hierarchy within the message, allowing multiple independent parts to stream concurrently.
- Other fields related to the specific chunk type.

### AssistantStreamChunk Type Hierarchy

Title: AssistantStreamChunk Structure
```mermaid
graph TB
    AssistantStreamChunk["AssistantStreamChunk<br/>(discriminated union)"]
    
    subgraph ContentChunks["Content Chunks"]
        TextDelta["text-delta<br/>textDelta:string"]
        PartStart["part-start<br/>part: PartInit"]
        PartFinish["part-finish"]
        ResultChunk["result<br/>result, artifact?, isError"]
        ToolArgsFinish["tool-call-args-text-finish"]
    end
    
    subgraph LifecycleChunks["Lifecycle Chunks"]
        StepStart["step-start<br/>messageId:string"]
        StepFinish["step-finish<br/>finishReason, usage, isContinued"]
        MsgFinish["message-finish<br/>finishReason, usage"]
    end
    
    subgraph MetadataChunks["Metadata Chunks"]
        Annotations["annotations<br/>annotations: ReadonlyJSONValue[]"]
        Data["data<br/>data: ReadonlyJSONValue[]"]
        UpdateState["update-state<br/>operations: AssistantTransportStateOperation[]"]
        Error["error<br/>error:string"]
    end
    
    AssistantStreamChunk --> ContentChunks
    AssistantStreamChunk --> LifecycleChunks
    AssistantStreamChunk --> MetadataChunks
```

### Chunk Type Summary Table

| Chunk Type                  | Purpose                                    | Key Properties                                   | Wire Mapping (DataStream) |
|-----------------------------|--------------------------------------------|--------------------------------------------------|---------------------------|
| `text-delta`                | Append incremental text                     | `textDelta: string`                              | `0:` or `aui-text-delta:` |
| `part-start`                | Open a new content part                     | `part: PartInit`                                 | `b:`, `h:`, `aui-data:`, etc. |
| `part-finish`               | Close the current part at path              | `path: number[]`                                 | Implicit or `SSE`         |
| `tool-call-args-text-finish`| Mark tool argument text as complete         | `path: number[]`                                 | `c: (isFinal: true)`      |
| `result`                    | Tool execution result                      | `result`, `artifact?`, `isError`                 | `a:`                      |
| `step-start`                | Start of a model generation step            | `messageId`                                      | `f:`                      |
| `step-finish`               | End of a model step with usage              | `finishReason`, `usage`                          | `e:`                      |
| `message-finish`            | Final message completion                    | `finishReason`, `usage`                          | `d:`                      |
| `update-state`              | Apply delta operations to state            | `operations: AssistantTransportStateOperation[]` | `aui-state:`              |
| `error`                     | Emit stream-level error                    | `error: string`                                  | `3:`                      |

Sources: [packages/assistant-stream/src/core/AssistantStreamChunk.ts:55-148](), [packages/assistant-stream/src/core/serialization/data-stream/chunk-types.ts:28-51]()

---

## DataStream Wire Format

`DataStream` is a line-delimited text serialization format optimized for HTTP streaming. It is compatible with the Vercel AI SDK's "data stream" format (version v1) but extended with `aui-` prefixed types for `assistant-ui` specific features like hierarchical `parentId` support and app-authored reasoning summaries.

The format encodes chunks as single-line messages: `<type-code>:<json-encoded-payload>\n`.

### DataStream Encoding Logic

The `DataStreamEncoder` maps internal chunks to specific wire codes:

- **Text**: `0:"text"` or `aui-text-delta:{"textDelta":"...", "parentId":"..."}` [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts:115-131]().
- **Reasoning**: `g:"reasoning"` or `aui-reasoning-delta:{"reasoningDelta":"...", "parentId":"..."}` [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts:133-147]().
- **Reasoning Start**: `aui-reasoning-part-start:{"unstable_summary":"..."}`. This frame is emitted when a reasoning part carries an app-authored summary [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts:96-109]().
- **Tool Calls**: `b:` for start, `c:` for deltas, and `a:` for results [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts:69-76](), [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts:149-160](), [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts:168-185]().
- **State**: `aui-state:` for Gorp-compatible state synchronization operations [packages/assistant-stream/src/core/serialization/data-stream/chunk-types.ts:46-46]().

### Tool Call Argument Finalization
The encoder ensures that tool call arguments are valid JSON by appending an empty object `{}` if no arguments were streamed before the tool call was closed [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts:48-51](). It also marks the final frame with `isFinal: true` to help decoders settle the argument text [packages/assistant-stream/src/core/serialization/data-stream/chunk-types.ts:71-71]().

Sources: [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts:60-186](), [packages/assistant-stream/src/core/serialization/data-stream/chunk-types.ts:28-51]()

---

## AssistantTransport Wire Format

The `AssistantTransport` protocol uses Server-Sent Events (SSE) to deliver the full `AssistantStreamChunk` object as a JSON payload. It is the primary wire format for the `AssistantTransportRuntime`.

### Wire Structure
- **Event**: `data: <JSON_CHUNK>\n\n` [packages/assistant-stream/src/core/serialization/assistant-transport/AssistantTransport.test.ts:86-88]()
- **Termination**: `data: [DONE]\n\n` [packages/assistant-stream/src/core/serialization/assistant-transport/AssistantTransport.test.ts:90-90]()

The `AssistantTransportEncoder` sets specific headers to ensure proper streaming behavior in browser environments:
- `Content-Type: text/event-stream`
- `Cache-Control: no-cache`
- `Connection: keep-alive`

Sources: [packages/assistant-stream/src/core/serialization/assistant-transport/AssistantTransport.ts:25-29](), [packages/assistant-stream/src/core/serialization/assistant-transport/AssistantTransport.test.ts:82-91]()

---

## Tool Call Streaming Lifecycle

Tool calls are handled via specialized controllers to manage their multi-stage lifecycle, including argument streaming and parallel execution.

### Lifecycle Diagram: Code Entity Space

Title: Tool Call Streaming Lifecycle
```mermaid
graph TD
    subgraph "Backend/Controller"
        ASC["AssistantStreamController (assistant-stream.ts)"]
        TCSC["ToolCallStreamController (tool-call.ts)"]
        ASC -- "addToolCallPart()" --> TCSC
        TCSC -- "part-start (tool-call)" --> Merger["createMergeStream"]
        TCSC -- "text-delta (args)" --> Merger
        TCSC -- "tool-call-args-text-finish" --> Merger
        TCSC -- "result" --> Merger
    end

    subgraph "Wire Protocol"
        Merger -- "DataStreamEncoder" --> Wire["HTTP Stream (b:, c:, a:)"]
    end

    subgraph "Frontend Accumulation"
        Wire -- "DataStreamDecoder" --> Accumulator["AssistantMessageAccumulator"]
        Accumulator -- "updatePartForPath" --> Msg["AssistantMessage (ToolCallPart)"]
    end
```

### Key Controller Operations
1. **`addToolCallPart(options)`**: Generates a `toolCallId` (if not provided) and emits a `part-start` chunk [packages/assistant-stream/src/core/modules/assistant-stream.ts:233-242]().
2. **`argsText.append(delta)`**: Streams raw JSON fragments of the arguments via the `TextStreamController` [packages/assistant-stream/src/core/modules/tool-call.ts:39-41]().
3. **`setResponse(response)`**: Emits the final `result` chunk [packages/assistant-stream/src/core/modules/tool-call.ts:47-59]().
4. **`close()`**: Closes the argument text stream and emits `tool-call-args-text-finish` [packages/assistant-stream/src/core/modules/tool-call.ts:63-71]().

Sources: [packages/assistant-stream/src/core/modules/assistant-stream.ts:233-242](), [packages/assistant-stream/src/core/modules/tool-call.ts:16-72](), [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:100-118]()

---

## Message Accumulation and Timing

The `AssistantMessageAccumulator` is a `TransformStream` that consumes `AssistantStreamChunk`s and produces `AssistantMessage` objects. It maintains the state of the message as it grows.

### Timing Tracking
The accumulator uses a `TimingTracker` to record performance metrics during the stream [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:18-18]().
- **`firstTokenTime`**: Time taken until the first `text-delta` arrives [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.test.ts:228-228]().
- **`totalStreamTime`**: Duration from the first chunk to the `message-finish` [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.test.ts:101-102]().
- **`tokenCount`**: Estimated or reported number of tokens generated [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.test.ts:99-99]().

### Reasoning Summaries
When a reasoning part starts, it can carry an `unstable_summary`. The accumulator preserves this summary on the resulting `ReasoningPart` in the message state [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:87-90]().

Sources: [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:44-245](), [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.test.ts:69-103]()

---

## Implementation Details: AssistantStreamController

The `AssistantStreamController` is the primary imperative writer for constructing an `AssistantStream`. It handles task orchestration, path management, and merging.

### Mapping Actions to Code Entities

Title: AssistantStreamController Data Flow
```mermaid
graph LR
    Dev["Developer Code"] -- "appendText()" --> ASC["AssistantStreamControllerImpl"]
    Dev -- "addToolCallPart()" --> TCSC["ToolCallStreamController"]
    Dev -- "merge(stream)" --> Merger["createMergeStream"]
    
    ASC -- "enqueue()" --> Merger
    TCSC -- "enqueue()" --> Merger
    Merger -- "readable" --> Output["AssistantStream"]
```

- **`appendText(textDelta)`**: Appends a text delta, automatically opening a text part if one isn't active [packages/assistant-stream/src/core/modules/assistant-stream.ts:209-222]().
- **`withParentId(parentId)`**: Returns a new controller instance that attaches `parentId` to all new parts it creates [packages/assistant-stream/src/core/modules/assistant-stream.ts:258-261]().
- **`merge(stream)`**: Uses a `PathMergeEncoder` to interleave another `AssistantStream` into the current one, remapping paths to avoid collisions [packages/assistant-stream/src/core/modules/assistant-stream.ts:202-207]().
- **`close()`**: Closes any active text/reasoning parts and seals the underlying merger [packages/assistant-stream/src/core/modules/assistant-stream.ts:244-252]().

Sources: [packages/assistant-stream/src/core/modules/assistant-stream.ts:128-262](), [packages/assistant-stream/src/core/utils/stream/merge.ts:10-144]()

---

# Page: Message Accumulation and Throttling

# Message Accumulation and Throttling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/smooth-completion-drain.md](.changeset/smooth-completion-drain.md)
- [api-surface/assistant-stream.ts](api-surface/assistant-stream.ts)
- [packages/assistant-stream/src/core/AssistantStream.ts](packages/assistant-stream/src/core/AssistantStream.ts)
- [packages/assistant-stream/src/core/AssistantStreamChunk.ts](packages/assistant-stream/src/core/AssistantStreamChunk.ts)
- [packages/assistant-stream/src/core/accumulators/AssistantMessageStream.test.ts](packages/assistant-stream/src/core/accumulators/AssistantMessageStream.test.ts)
- [packages/assistant-stream/src/core/accumulators/AssistantMessageStream.ts](packages/assistant-stream/src/core/accumulators/AssistantMessageStream.ts)
- [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.test.ts](packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.test.ts)
- [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts](packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts)
- [packages/assistant-stream/src/core/modules/assistant-stream.test.ts](packages/assistant-stream/src/core/modules/assistant-stream.test.ts)
- [packages/assistant-stream/src/core/modules/assistant-stream.ts](packages/assistant-stream/src/core/modules/assistant-stream.ts)
- [packages/assistant-stream/src/core/modules/text.ts](packages/assistant-stream/src/core/modules/text.ts)
- [packages/assistant-stream/src/core/modules/tool-call.test.ts](packages/assistant-stream/src/core/modules/tool-call.test.ts)
- [packages/assistant-stream/src/core/serialization/data-stream/DataStream.test.ts](packages/assistant-stream/src/core/serialization/data-stream/DataStream.test.ts)
- [packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts](packages/assistant-stream/src/core/serialization/data-stream/DataStream.ts)
- [packages/assistant-stream/src/core/serialization/data-stream/chunk-types.ts](packages/assistant-stream/src/core/serialization/data-stream/chunk-types.ts)
- [packages/assistant-stream/src/core/utils/stream/AssistantTransformStream.ts](packages/assistant-stream/src/core/utils/stream/AssistantTransformStream.ts)
- [packages/assistant-stream/src/core/utils/stream/merge.test.ts](packages/assistant-stream/src/core/utils/stream/merge.test.ts)
- [packages/assistant-stream/src/core/utils/stream/merge.ts](packages/assistant-stream/src/core/utils/stream/merge.ts)
- [packages/assistant-stream/src/core/utils/types.ts](packages/assistant-stream/src/core/utils/types.ts)
- [packages/assistant-stream/src/index.ts](packages/assistant-stream/src/index.ts)
- [packages/assistant-stream/src/resumable/createResumableAssistantStreamResponse.test.ts](packages/assistant-stream/src/resumable/createResumableAssistantStreamResponse.test.ts)
- [packages/react-markdown/src/memoization.tsx](packages/react-markdown/src/memoization.tsx)
- [packages/react-markdown/src/overrides/CodeBlock.tsx](packages/react-markdown/src/overrides/CodeBlock.tsx)
- [packages/react-markdown/src/overrides/CodeOverride.test.tsx](packages/react-markdown/src/overrides/CodeOverride.test.tsx)
- [packages/react-markdown/src/overrides/CodeOverride.tsx](packages/react-markdown/src/overrides/CodeOverride.tsx)
- [packages/react-markdown/src/overrides/defaultComponents.tsx](packages/react-markdown/src/overrides/defaultComponents.tsx)
- [packages/react-markdown/src/overrides/types.ts](packages/react-markdown/src/overrides/types.ts)
- [packages/react-markdown/src/primitives/MarkdownText.tsx](packages/react-markdown/src/primitives/MarkdownText.tsx)
- [packages/react-markdown/styles/dot.css](packages/react-markdown/styles/dot.css)
- [packages/react-markdown/vitest.config.ts](packages/react-markdown/vitest.config.ts)
- [packages/react/src/primitives/messagePart/MessagePartText.tsx](packages/react/src/primitives/messagePart/MessagePartText.tsx)
- [packages/react/src/utils/hooks/useMediaQuery.ts](packages/react/src/utils/hooks/useMediaQuery.ts)
- [packages/react/src/utils/smooth/useSmooth.test.tsx](packages/react/src/utils/smooth/useSmooth.test.tsx)
- [packages/react/src/utils/smooth/useSmooth.ts](packages/react/src/utils/smooth/useSmooth.ts)

</details>



This page covers how the `assistant-ui` streaming infrastructure assembles a sequence of low-level `AssistantStreamChunk` values into a complete, progressively-updating `AssistantMessage`. The core mechanism is the `AssistantMessageAccumulator`, which processes streaming chunks, provides throttling for smooth UI updates, and tracks timing metadata.

For the upstream pipeline that converts raw bytes into typed chunks, see **Stream Protocol and Message Chunks (4.1)**. For tool call streaming specifics (argsText accumulation, artifact support), see **Tool Call Streaming (4.3)**.

---

## Overview

AI backend responses arrive as a stream of granular events representing partial text, tool calls, results, step markers, errors, and metadata updates, each encoded as an `AssistantStreamChunk` [[packages/assistant-stream/src/core/AssistantStreamChunk.ts:55-148](). The `AssistantMessageAccumulator` is a key `TransformStream` that consumes these chunk events and immutably merges them into a growing `AssistantMessage` snapshot [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:285-296]().

On every new chunk, the accumulator emits the updated message downstream, allowing UI layers to render incrementally updated assistant replies.

```mermaid
flowchart LR
    BE["AI Backend\n(HTTP/SSE)"]
    LDS["LineDecoderStream"]
    DSD["DataStreamDecoder"]
    AMA["AssistantMessageAccumulator\n(chunk → message)"]
    TS["Thread State\n(Store / React State)"]

    BE --> LDS --> DSD --> AMA --> TS
```

**Sources:** [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:1-39](), [packages/assistant-stream/src/core/AssistantStreamChunk.ts:55-148]()

---

## AssistantMessage Data Model

The `AssistantMessage` is the accumulator's output type and represents the complete assistant response at a given point in the stream.

| Field | Type | Description |
| --- | --- | --- |
| `role` | `"assistant"` | Always the assistant role [[api-surface/assistant-stream.ts:41-41]()] |
| `status` | `AssistantMessageStatus` | Current lifecycle state of the message [[api-surface/assistant-stream.ts:42-42]()] |
| `parts` | `AssistantMessagePart[]` | Ordered list of modular parts that compose the message body [[api-surface/assistant-stream.ts:43-43]()] |
| `metadata.steps` | `AssistantMessageStepMetadata[]` | Metadata for generation steps and substeps [[api-surface/assistant-stream.ts:49-49]()] |
| `metadata.unstable_state` | `ReadonlyJSONValue` | Arbitrary server-managed state [[api-surface/assistant-stream.ts:46-46]()] |
| `metadata.timing` | `AssistantMessageTiming` | Performance and timing statistics [[api-surface/assistant-stream.ts:51-51]()] |

### AssistantMessageStatus

The message progresses through lifecycle states as chunks arrive [[api-surface/assistant-stream.ts:66-78]().

- `running`: Message is actively streaming.
- `requires-action`: Waiting for tool interaction (e.g., tool call result required).
- `complete`: Streaming completed normally (reason: `stop` or `unknown`).
- `incomplete`: Stream ended with cancellation, length limits, or error.

```mermaid
stateDiagram-v2
    [*] --> running: "createInitialMessage()"
    running --> complete: "message-finish (stop / unknown)"
    running --> requires_action: "message-finish (tool-calls)"
    running --> incomplete: "message-finish (length / error / etc)"
    running --> incomplete: "error chunk"
    requires_action --> [*]
    complete --> [*]
    incomplete --> [*]
```

**Sources:** [api-surface/assistant-stream.ts:66-78](), [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:20-38]()

### AssistantMessagePart Types

Messages consist of parts representing heterogeneous content [[api-surface/assistant-stream.ts:64-64]():

| Part Type | Key Fields | Description |
|---|---|---|
| `TextPart` | `text`, `status` | Standard text content [[packages/assistant-stream/src/core/utils/types.ts:24-29]()] |
| `ReasoningPart` | `text`, `unstable_summary` | Assistant's internal thought process [[packages/assistant-stream/src/core/utils/types.ts:31-37]()] |
| `ToolCallPart` | `toolName`, `argsText`, `state` | Tool invocation lifecycle [[packages/assistant-stream/src/core/utils/types.ts:70-99]()] |
| `SourcePart` | `sourceType`, `url` | Citation and reference metadata [[packages/assistant-stream/src/core/utils/types.ts:101-108]()] |
| `FilePart` | `data`, `mimeType` | Binary or file attachments [[packages/assistant-stream/src/core/utils/types.ts:110-115]()] |
| `DataPart` | `name`, `data` | Structured application data [[packages/assistant-stream/src/core/utils/types.ts:117-122]()] |

---

## AssistantMessageAccumulator Implementation

The `AssistantMessageAccumulator` class implements the `TransformStream` interface [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:285-285]().

### Core Chunk Handling Logic

Each `AssistantStreamChunk` maps to a specific handler that immutably updates the `AssistantMessage` [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:300-349]().

- **handlePartStart**: Appends a new part to `message.parts` based on the `part.type` [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:76-183]().
- **handleTextDelta**: Appends text to `TextPart` or `ReasoningPart`. For `ToolCallPart`, it appends to `argsText` and attempts to parse partial JSON into `args` using `parsePartialJsonObject` [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:223-238]().
- **handleToolCallArgsTextFinish**: Transitions a tool call from `partial-call` to `call` state [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:185-210]().
- **handleResult**: Attaches `result` and `artifact` to a tool call, transitioning it to `result` state [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:240-248]().
- **handleMessageFinish**: Finalizes the message status and usage stats [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:250-264]().

### Path-Based Updates

The accumulator uses `updatePartForPath` to target specific parts within the `parts` array [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:44-74](). The `chunk.path` array (usually `[index]`) determines which part is updated.

**Sources:** [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:44-264]()

---

## Timing and Throttling

The accumulator tracks performance via the `TimingTracker` [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:18-18]().

- **Timing Metadata**: Captures `streamStartTime`, `firstTokenTime`, `totalStreamTime`, and `tokenCount` [[api-surface/assistant-stream.ts:108-116]().
- **Throttling**: The accumulator can batch updates to prevent excessive UI re-renders. It tracks the number of chunks processed and emits the full message snapshot periodically [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:335-348]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        AMA["AssistantMessageAccumulator"]
        TT["TimingTracker"]
        TCP["ToolCallPart"]
        TMPL["ThreadMessageLike"]
    end

    subgraph "Natural Language Space"
        Acc["Accumulation Logic"]
        Time["Timing Stats"]
        TCall["Tool Call State"]
        Conv["Message Conversion"]
    end

    AMA --> TT
    TT --> Time
    AMA --> TCP
    TCP --> TCall
    TMPL --> Conv
```

**Sources:** [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:18-18](), [api-surface/assistant-stream.ts:108-116]()

---

## Smooth Streaming

To provide a high-quality "typing" effect, `assistant-ui` uses a `TextStreamAnimator` [[packages/react/src/utils/smooth/useSmooth.ts:50-124](). This works in conjunction with the accumulator to reveal text at a consistent rate, even if tokens arrive in bursts.

- **useSmooth Hook**: Animates `TextMessagePart` or `ReasoningMessagePart` text [[packages/react/src/utils/smooth/useSmooth.ts:156-159]().
- **Tuning**: Options like `drainMs` (target time to clear backlog) and `maxCharIntervalMs` (slowest reveal rate) allow developers to customize the feel [[packages/react/src/utils/smooth/useSmooth.ts:19-45]().
- **Markdown Integration**: The `MarkdownText` primitive uses `useSmooth` to ensure that markdown parsing happens on the revealed text prefix [[packages/react-markdown/src/primitives/MarkdownText.tsx:110-110]().

**Sources:** [packages/react/src/utils/smooth/useSmooth.ts:19-159](), [packages/react-markdown/src/primitives/MarkdownText.tsx:110-110]()

---

## Parent ID Grouping and Errors

### Grouping by parentId
Content parts can be associated via a `parentId` [[packages/assistant-stream/src/core/AssistantStreamChunk.ts:14-46](). This is preserved during accumulation [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:91-154]() and used by UI components to group related parts (e.g., tool results under their call).

### Error State Preservation
If an `error` chunk is received, the message status is set to `incomplete` with the error details [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:266-271](). The accumulator ensures that subsequent chunks do not overwrite this error state if the stream terminates abnormally [[packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:252-254]().

**Sources:** [packages/assistant-stream/src/core/accumulators/assistant-message-accumulator.ts:91-271](), [packages/assistant-stream/src/core/AssistantStreamChunk.ts:14-46]()

---

# Page: Tool Call Streaming

# Tool Call Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/assistant-stream/CHANGELOG.md](packages/assistant-stream/CHANGELOG.md)
- [packages/assistant-stream/package.json](packages/assistant-stream/package.json)
- [packages/assistant-stream/src/core/modules/tool-call.ts](packages/assistant-stream/src/core/modules/tool-call.ts)
- [packages/assistant-stream/src/core/tool/ToolCallReader.test.ts](packages/assistant-stream/src/core/tool/ToolCallReader.test.ts)
- [packages/assistant-stream/src/core/tool/ToolCallReader.ts](packages/assistant-stream/src/core/tool/ToolCallReader.ts)
- [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts](packages/assistant-stream/src/core/tool/ToolExecutionStream.ts)
- [packages/assistant-stream/src/core/tool/ToolResponse.ts](packages/assistant-stream/src/core/tool/ToolResponse.ts)
- [packages/assistant-stream/src/core/tool/toolResultStream.test.ts](packages/assistant-stream/src/core/tool/toolResultStream.test.ts)
- [packages/assistant-stream/src/core/tool/toolResultStream.ts](packages/assistant-stream/src/core/tool/toolResultStream.ts)
- [packages/assistant-stream/src/core/tool/type-path-utils.ts](packages/assistant-stream/src/core/tool/type-path-utils.ts)
- [packages/core/src/runtimes/tool-invocations/EDGE_CASES.md](packages/core/src/runtimes/tool-invocations/EDGE_CASES.md)
- [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.test.ts](packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.test.ts)
- [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts](packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts)

</details>



This page provides a detailed technical overview of tool call streaming within the `assistant-ui` system. It covers how tool call chunks are processed, how arguments are streamed and parsed incrementally, parallel execution of tools, artifact handling, and the lifecycle of tool calls within the streaming pipeline implemented in the `assistant-stream` package.

---

## Tool Call Lifecycle

Tool calls progress through a defined state machine as they flow through the stream. These states are reflected by the types of chunks processed and emitted.

### ToolCallPart State Machine

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "partial-call" : "part-start (type=tool-call)"
    "partial-call" --> "partial-call" : "text-delta (argsText accumulation)"
    "partial-call" --> "call" : "tool-call-args-text-finish"
    "partial-call" --> "result" : "result (from stream or execution)"
    "call" --> "result" : "Tool execution complete"
    "result" --> [*]
```

- **part-start (type=tool-call)** begins a partial tool call, initializing argument streaming [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:154-173]().
- **text-delta** chunks accumulate JSON string fragments (`argsText`) [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:175-189]().
- **tool-call-args-text-finish** marks the complete argument payload, triggering frontend tool execution unless a backend result is already present [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:210-226]().
- **result** chunks may arrive from backend or frontend execution, marking the tool call as complete [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:190-209]().

Sources: [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:121-230](), [packages/assistant-stream/src/core/tool/toolResultStream.ts:204-232]()

---

## Argument Streaming and Parsing

Tool arguments are streamed incrementally as JSON fragments, which allows UI components to progressively render or react to partial argument values.

### ToolCallArgsReader Interface

`ToolCallArgsReader` offers asynchronous APIs for clients to read and await specific argument fields or receive streaming updates:

| Method | Description |
|---|---|
| `get(...fieldPath)` | Returns a promise that resolves once the targeted field in the args is fully available [packages/assistant-stream/src/core/tool/ToolCallReader.ts:285-298](). |
| `streamValues(...fieldPath)` | Returns an async iterable emitting partial values of an array field as they stream in [packages/assistant-stream/src/core/tool/ToolCallReader.ts:300-312](). |
| `streamText(...fieldPath)` | Returns a string delta stream for string fields, useful for live text updates [packages/assistant-stream/src/core/tool/ToolCallReader.ts:314-326](). |
| `forEach(...fieldPath)` | Iterates over array items when each item is complete [packages/assistant-stream/src/core/tool/ToolCallReader.ts:328-340](). |

### ToolCallReaderImpl Implementation

The `ToolCallReaderImpl` class manages:

- **Text accumulation**: Incrementally appends JSON fragment `argsText` chunks via `appendArgsTextDelta` [packages/assistant-stream/src/core/tool/ToolCallReader.ts:347-353]().
- **Partial JSON parsing**: Uses `parsePartialJsonObject` to maintain a best-effort JSON object representation while incomplete [packages/assistant-stream/src/core/tool/ToolCallReader.ts:272-272]().
- **Handle notification**: Updates registered async handles (`GetHandle`, `StreamValuesHandle`, etc.) when new data arrives [packages/assistant-stream/src/core/tool/ToolCallReader.ts:39-264]().
- **Deadlock avoidance**: Ensures promises for optional fields resolve to `undefined` once the argument stream finishes [packages/assistant-stream/src/core/tool/ToolCallReader.ts:355-370]().

Sources: [packages/assistant-stream/src/core/tool/ToolCallReader.ts:22-197](), [packages/assistant-stream/src/core/tool/ToolCallReader.ts:267-345](), [packages/assistant-stream/src/core/tool/ToolCallReader.ts:347-370]()

---

## Tool Execution Infrastructure

The `ToolExecutionStream` implements tool call detection, argument accumulation, and triggers tool execution within a streaming transform.

### Overview of ToolExecutionStream

- It extends `PipeableTransformStream` converting `AssistantStreamChunk` to `AssistantStreamChunk` [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:121-124]().
- Maintains maps tracking tool calls by `executionId` (a unique symbol) and controllers like `ToolCallReaderImpl` [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:127-133]().

### ToolExecutionStream Processing Flow

```mermaid
flowchart TD
    chunk["AssistantStreamChunk"] --> checkType{Chunk Type?}
    checkType -- "part-start" --> startHandler["Create ToolCallReaderImpl"]
    startHandler --> streamCall["Invoke streamCall() callback"]
    checkType -- "text-delta" --> appendArgs["Append delta to ToolCallReader argsText"]
    checkType -- "tool-call-args-text-finish" --> finishArgs["Finish argsText, parse args JSON"]
    finishArgs --> execCallback["Invoke execute() callback for frontend tool execution"]
    execCallback --> onStart["Call onExecutionStart()"]
    execCallback --> enqueueResult["Enqueue 'result' chunk with tool result"]
    checkType -- "result (remote)" --> setResp["Set response on ToolCallReader"]
    checkType -- other --> enqueuePass["Pass chunk downstream"]
```

- On receiving a `"part-start"` chunk of type `"tool-call"`, it creates a new `ToolCallReaderImpl` and assigns a unique `executionId` [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:157-172]().
- `"text-delta"` chunks append to the args text stream via the controller [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:175-189]().
- When `"tool-call-args-text-finish"` arrives, it parses JSON and attempts frontend execution via `internalOptions.execute` [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:210-226]().

Sources: [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:121-230]()

### Tool Execution Functionality

- `getToolResponse` runs frontend tool execution:
  - Validates arguments against `StandardSchemaV1` [packages/assistant-stream/src/core/tool/toolResultStream.ts:92-105]().
  - Resolves an abort promise race with the tool execution promise [packages/assistant-stream/src/core/tool/toolResultStream.ts:110-177]().
  - Supports conversion to model-specific output using `toModelOutput` [packages/assistant-stream/src/core/tool/toolResultStream.ts:145-169]().
  
- `unstable_runPendingTools` runs multiple tool calls in parallel by filtering message parts for `"tool-call"` types and awaiting all promises concurrently [packages/assistant-stream/src/core/tool/toolResultStream.ts:204-232]().

Sources: [packages/assistant-stream/src/core/tool/toolResultStream.ts:65-181](), [packages/assistant-stream/src/core/tool/toolResultStream.ts:204-245]()

---

## Parallel Execution of Tool Calls

The system concurrently executes multiple outstanding tool calls from a single message to minimize overall latency.

- Tool calls are identified and mapped to concurrent execution promises [packages/assistant-stream/src/core/tool/toolResultStream.ts:210-232]().
- The results update the original message, marking each tool call with its `result` and error states [packages/assistant-stream/src/core/tool/toolResultStream.ts:234-245]().
- Parallelism is validated in tests observing overlapping execution times [packages/assistant-stream/src/core/tool/toolResultStream.test.ts:202-252]().

Sources: [packages/assistant-stream/src/core/tool/toolResultStream.ts:204-245](), [packages/assistant-stream/src/core/tool/toolResultStream.test.ts:201-252]()

---

## Artifact Support

Tool executions can return rich artifact data alongside the main `result`. This allows the UI to render specialized content linked to the tool’s output.

| Property    | Type                     | Description                                                                                   |
|-------------|--------------------------|-----------------------------------------------------------------------------------------------|
| `result`    | `TResult`                | UI-visible tool result value [packages/assistant-stream/src/core/tool/ToolResponse.ts:61-61](). |
| `artifact`  | `ReadonlyJSONValue`      | Optional UI-only artifact associated with the result [packages/assistant-stream/src/core/tool/ToolResponse.ts:60-60](). |
| `isError`   | `boolean`                | Marks the tool result as an error result [packages/assistant-stream/src/core/tool/ToolResponse.ts:62-62](). |
| `modelContent` | `ToolModelContentPart[]` | Explicit model-visible content to send back [packages/assistant-stream/src/core/tool/ToolResponse.ts:63-63](). |

When a tool response includes an artifact, it is incorporated into the streaming protocol's result chunks [packages/assistant-stream/src/core/modules/tool-call.ts:85-87]().

Sources: [packages/assistant-stream/src/core/tool/ToolResponse.ts:55-83](), [packages/assistant-stream/src/core/modules/tool-call.ts:74-98]()

---

## Tool Call Streaming Data Flow Diagram

```mermaid
flowchart TD
    subgraph Natural_Language_Space
        UI["User/Model Interaction"]
        Model["LLM generates Tool Call JSON fragments"]
    end

    subgraph Stream_Protocol_Space
        StreamChunks["Stream of AssistantStreamChunks"]
        ToolExecStream["ToolExecutionStream (Transform)"]
        ToolCallReader["ToolCallReaderImpl (argsText)"]
    end

    subgraph Code_Entity_Space
        ExecuteCallback["ToolExecutionOptions.execute()"]
        StreamCallCallback["ToolExecutionOptions.streamCall()"]
        ToolResponseClass["ToolResponse"]
        RunPendingTools["unstable_runPendingTools()"]
    end

    UI --> Model --> StreamChunks
    StreamChunks --> ToolExecStream
    ToolExecStream --> ToolCallReader
    ToolExecStream -->|calls| StreamCallCallback
    ToolCallReader -->|exposes args via| ExecuteCallback
    ExecuteCallback --> ToolResponseClass --> ToolExecStream
    RunPendingTools --> ExecuteCallback
    RunPendingTools --> ToolResponseClass
```

Sources: [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:121-230](), [packages/assistant-stream/src/core/tool/ToolCallReader.ts:267-370](), [packages/assistant-stream/src/core/tool/toolResultStream.ts:65-181]()

---

## ArgsText Management

- Incremental `argsText` strings are transmitted as `text-delta` chunks [packages/assistant-stream/src/core/modules/tool-call.ts:40-43]().
- `ToolCallReaderImpl` appends these deltas and parses partial JSON progressively [packages/assistant-stream/src/core/tool/ToolCallReader.ts:347-353]().
- When `tool-call-args-text-finish` arrives, the accumulated `argsText` is finalized for parsing [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:210-216]().
- `ToolInvocationTracker` ensures that even if `argsText` regresses mid-stream, the "exactly once" contract for `streamCall` is maintained [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.test.ts:78-88]().
- The `ToolInvocationTracker` logs a warning if `argsText` regresses, ensuring that the `streamCall` is not re-fired with divergent data [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts:145-148]().

Sources: [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:175-189](), [packages/assistant-stream/src/core/tool/ToolCallReader.ts:267-370](), [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts:94-115](), [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.test.ts:145-148]()

---

## Summary Mermaid Diagram Linking Natural Language to Code Entities

```mermaid
flowchart TD
    Model["LLM Model Output (JSON chunks)"]
    Stream["AssistantStreamChunk Stream"]
    ToolStream["ToolExecutionStream"]
    ToolReader["ToolCallReaderImpl"]
    CallExecute["execute() callback"]
    RunTools["unstable_runPendingTools()"]
    ToolResponse["ToolResponse (result & artifact)"]

    Model --> Stream
    Stream --> ToolStream
    ToolStream --> ToolReader
    ToolStream --> CallExecute
    CallExecute --> ToolResponse
    RunTools --> CallExecute
    RunTools --> ToolResponse
```

Sources: [packages/assistant-stream/src/core/tool/toolResultStream.ts:65-181](), [packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:121-230](), [packages/assistant-stream/src/core/tool/ToolCallReader.ts:267-370]()

---

# References

- `ToolExecutionStream` is defined in `packages/assistant-stream/src/core/tool/ToolExecutionStream.ts` [121-230]()
- `ToolCallReaderImpl` is implemented in `packages/assistant-stream/src/core/tool/ToolCallReader.ts` [267-370]()
- `ToolCallStreamController` manages `argsText` in `packages/assistant-stream/src/core/modules/tool-call.ts` [8-17]()
- `ToolInvocationTracker` handles logical tool call execution state in `@assistant-ui/core` [packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts:116-215]()
- `ToolResponse` class wraps UI and model output in `packages/assistant-stream/src/core/tool/ToolResponse.ts` [55-108]()

Sources:  
[packages/assistant-stream/src/core/tool/ToolExecutionStream.ts:1-230](),  
[packages/assistant-stream/src/core/tool/ToolCallReader.ts:1-370](),  
[packages/assistant-stream/src/core/tool/toolResultStream.ts:1-245](),  
[packages/assistant-stream/src/core/tool/ToolResponse.ts:1-108](),  
[packages/core/src/runtimes/tool-invocations/ToolInvocationTracker.ts:1-215]()

---

# Page: Backend Integration Utilities

# Backend Integration Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/assistant-stream/CHANGELOG.md](packages/assistant-stream/CHANGELOG.md)
- [packages/assistant-stream/package.json](packages/assistant-stream/package.json)
- [packages/assistant-stream/src/core/converters/toGenericMessages.test.ts](packages/assistant-stream/src/core/converters/toGenericMessages.test.ts)
- [packages/assistant-stream/src/core/converters/toGenericMessages.ts](packages/assistant-stream/src/core/converters/toGenericMessages.ts)
- [packages/assistant-stream/src/core/serialization/PlainText.test.ts](packages/assistant-stream/src/core/serialization/PlainText.test.ts)
- [packages/assistant-stream/src/core/serialization/PlainText.ts](packages/assistant-stream/src/core/serialization/PlainText.ts)
- [packages/assistant-stream/src/core/tool/schema-utils.test.ts](packages/assistant-stream/src/core/tool/schema-utils.test.ts)
- [packages/assistant-stream/src/core/tool/schema-utils.ts](packages/assistant-stream/src/core/tool/schema-utils.ts)
- [packages/assistant-stream/src/core/tool/tool-types.ts](packages/assistant-stream/src/core/tool/tool-types.ts)
- [packages/core/src/react/model-context/define-toolkit.ts](packages/core/src/react/model-context/define-toolkit.ts)
- [packages/core/src/react/model-context/toolbox.ts](packages/core/src/react/model-context/toolbox.ts)
- [packages/react-data-stream/src/converters/toLanguageModelMessages.test.ts](packages/react-data-stream/src/converters/toLanguageModelMessages.test.ts)
- [packages/react-data-stream/src/converters/toLanguageModelMessages.ts](packages/react-data-stream/src/converters/toLanguageModelMessages.ts)
- [packages/react-data-stream/src/index.ts](packages/react-data-stream/src/index.ts)
- [packages/react-data-stream/src/useCloudRuntime.ts](packages/react-data-stream/src/useCloudRuntime.ts)
- [packages/react-data-stream/src/useDataStreamRuntime.test.ts](packages/react-data-stream/src/useDataStreamRuntime.test.ts)
- [packages/react-data-stream/src/useDataStreamRuntime.ts](packages/react-data-stream/src/useDataStreamRuntime.ts)
- [packages/react-generative-ui/src/defineGenerativeComponents.ts](packages/react-generative-ui/src/defineGenerativeComponents.ts)
- [python/assistant-stream/pyproject.toml](python/assistant-stream/pyproject.toml)
- [python/assistant-stream/src/assistant_stream/assistant_stream_chunk.py](python/assistant-stream/src/assistant_stream/assistant_stream_chunk.py)
- [python/assistant-stream/src/assistant_stream/create_run.py](python/assistant-stream/src/assistant_stream/create_run.py)
- [python/assistant-stream/src/assistant_stream/modules/tool_call.py](python/assistant-stream/src/assistant_stream/modules/tool_call.py)
- [python/assistant-stream/src/assistant_stream/serialization/assistant_stream_response.py](python/assistant-stream/src/assistant_stream/serialization/assistant_stream_response.py)
- [python/assistant-stream/src/assistant_stream/serialization/assistant_transport.py](python/assistant-stream/src/assistant_stream/serialization/assistant_transport.py)
- [python/assistant-stream/src/assistant_stream/serialization/data_stream.py](python/assistant-stream/src/assistant_stream/serialization/data_stream.py)
- [python/assistant-stream/src/assistant_stream/serialization/heartbeat.py](python/assistant-stream/src/assistant_stream/serialization/heartbeat.py)
- [python/assistant-stream/src/assistant_stream/serialization/openai_stream.py](python/assistant-stream/src/assistant_stream/serialization/openai_stream.py)
- [python/assistant-stream/src/assistant_stream/serialization/stream_encoder.py](python/assistant-stream/src/assistant_stream/serialization/stream_encoder.py)
- [python/assistant-stream/tests/test_assistant_transport.py](python/assistant-stream/tests/test_assistant_transport.py)
- [python/assistant-stream/tests/test_data_stream.py](python/assistant-stream/tests/test_data_stream.py)
- [python/assistant-stream/tests/test_heartbeat.py](python/assistant-stream/tests/test_heartbeat.py)
- [python/assistant-stream/uv.lock](python/assistant-stream/uv.lock)
- [python/assistant-transport-backend-langgraph/uv.lock](python/assistant-transport-backend-langgraph/uv.lock)
- [python/assistant-transport-backend/uv.lock](python/assistant-transport-backend/uv.lock)

</details>



## Purpose and Scope

This document covers the utility functions and libraries provided for integrating AI backends with `assistant-ui`. This includes the `assistant-stream` TypeScript package for frontend and Node.js environments, and the `assistant-stream` Python library for FastAPI and LangGraph backends. These utilities handle tool schema conversion, message normalization, and the implementation of the Assistant Transport and Data Stream protocols.

**Sources:** [python/assistant-stream/pyproject.toml:5-21](), [packages/assistant-stream/package.json:1-12]()

---

## Overview

Backend integration utilities solve the problem of data impedance between the UI and various AI providers. They ensure that complex agent states, tool definitions, and message histories are correctly formatted for transmission and execution across different language stacks.

| Utility / Library | Environment | Key Functionality |
|-------------------|-------------|-------------------|
| `toToolsJSONSchema` | TS / JS | Converts Zod/Standard Schema tools to JSON Schema for LLM providers. |
| `AssistantMessageAccumulator` | TS / JS | Reconstructs complete messages from incoming protocol chunks. |
| `assistant-stream` (Py) | Python | `RunController` for streaming state and `DataStreamResponse` for FastAPI. |
| `toGenericMessages` | TS / JS | Normalizes provider-specific message formats into a common intermediate representation. |
| `DataStreamEncoder` | Cross | Protocol for syncing arbitrary JSON state snapshots and text deltas. |

---

## Python Backend Integration (`assistant-stream`)

The Python `assistant-stream` library allows developers to build backends that speak the `assistant-ui` streaming protocol. It is defined in `python/assistant-stream/pyproject.toml` [python/assistant-stream/pyproject.toml:6-7]().

### `RunController`

The `RunController` class [python/assistant-stream/src/assistant_stream/create_run.py:42-197]() is the primary interface for emitting `AssistantStreamChunk`s from a Python backend. It manages the asynchronous queue for chunks and provides methods to append various types of content to the stream.

#### Key Methods of `RunController`

- `append_text(text_delta: str)`: Appends a text delta to the stream. [python/assistant-stream/src/assistant_stream/create_run.py:64-67]()
- `add_reasoning_part(unstable_summary: str)`: Opens a reasoning part carrying an app-authored summary. [python/assistant-stream/src/assistant_stream/create_run.py:69-78]()
- `append_reasoning(reasoning_delta: str)`: Appends a reasoning delta to the stream. [python/assistant-stream/src/assistant_stream/create_run.py:80-83]()
- `append_state_text(path: Sequence[Union[str, int]], text_delta: str)`: Appends a text delta at a specific state path using an append-text operation. [python/assistant-stream/src/assistant_stream/create_run.py:85-89]()
- `add_tool_call(tool_name: str, tool_call_id: str = None) -> ToolCallController`: Adds a tool call and returns a `ToolCallController`. [python/assistant-stream/src/assistant_stream/create_run.py:95-106]()
- `add_tool_result(tool_call_id: str, result: Any)`: Adds a tool result to the stream. [python/assistant-stream/src/assistant_stream/create_run.py:108-114]()
- `add_stream(stream: AsyncGenerator[AssistantStreamChunk, None])`: Merges a substream into the main stream. [python/assistant-stream/src/assistant_stream/create_run.py:116-124]()
- `add_data(data: Any)`: Emits an arbitrary data event. [python/assistant-stream/src/assistant_stream/create_run.py:126-129]()
- `add_error(error: str)`: Emits an error event. [python/assistant-stream/src/assistant_stream/create_run.py:131-134]()
- `add_source(id: str, url: str, title: Optional[str] = None)`: Adds a source citation. [python/assistant-stream/src/assistant_stream/create_run.py:136-144]()
- `add_file(data: str, mime_type: str)`: Adds a file to the stream. [python/assistant-stream/src/assistant_stream/create_run.py:146-153]()
- `add_step_start(message_id: str)`: Starts a model generation step. [python/assistant-stream/src/assistant_stream/create_run.py:160-163]()
- `add_step_finish(...)`: Finishes a model generation step and reports usage. [python/assistant-stream/src/assistant_stream/create_run.py:165-179]()
- `state`: A property providing a `StateManager` proxy for making state updates, which are translated into `UpdateStateChunk`s. [python/assistant-stream/src/assistant_stream/create_run.py:48-48](), [python/assistant-stream/src/assistant_stream/create_run.py:198-199]()

#### `ToolCallController`

The `ToolCallController` [python/assistant-stream/src/assistant_stream/modules/tool_call.py:21-83]() is used to manage the lifecycle of a single tool call within the stream.

- `append_args_text(args_text_delta: str)`: Appends text to the tool call's arguments. [python/assistant-stream/src/assistant_stream/modules/tool_call.py:36-42]()
- `set_response(result: Any, *, artifact: Any | None = None, is_error: bool = False)`: Sets the final result and closes the tool call. [python/assistant-stream/src/assistant_stream/modules/tool_call.py:59-72]()
- `close()`: Finalizes the tool call by emitting a `ToolCallArgsTextFinishChunk`. [python/assistant-stream/src/assistant_stream/modules/tool_call.py:73-83]()

### Protocol Encoders

Python backends support two main wire formats:
1. **`DataStreamEncoder`**: Serializes chunks into prefixed lines (e.g., `0:` for text, `b:` for tool calls) for `text/plain` streaming. [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:30-102]()
2. **`AssistantTransportEncoder`**: Serializes chunks into Server-Sent Events (SSE) using the `data: ` prefix, typically for `text/event-stream`. [python/assistant-stream/src/assistant_stream/serialization/assistant_transport.py:218-220]()

#### Diagram: Python Streaming Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Python Backend Logic"
        "Protocol Chunks"
        "HTTP Response"
    end

    subgraph "Code Entity Space (assistant-stream Python)"
        RC["RunController"]
        ASC["AssistantStreamChunk"]
        DSE["DataStreamEncoder"]
        ATE["AssistantTransportEncoder"]
        TCB["ToolCallBeginChunk"]
        TCC["ToolCallController"]
    end

    "Python Backend Logic" --> RC
    RC -- "generates" --> ASC
    RC -- "spawns" --> TCC
    TCC -- "emits" --> TCB
    ASC --> DSE
    ASC --> ATE
    DSE -- "text/plain" --> "HTTP Response"
    ATE -- "text/event-stream" --> "HTTP Response"
```
**Sources:** [python/assistant-stream/src/assistant_stream/create_run.py:42-51](), [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:30-102](), [python/assistant-stream/src/assistant_stream/serialization/assistant_transport.py:218-220]()

---

## Message Accumulation (TypeScript)

The `@assistant-ui/assistant-stream` package provides the `AssistantMessageAccumulator` to reconstruct complete messages from incoming protocol chunks.

### `AssistantMessageAccumulator`

This utility is a `TransformStream` that takes `AssistantStreamChunk` objects and outputs an `AssistantMessage` state. It is used within the `useDataStreamRuntime` pipeline. [packages/react-data-stream/src/useDataStreamRuntime.ts:17-22]()

- **Throttling and Smoothing**: The accumulator ensures that rapid bursts of chunks are processed smoothly for the UI.
- **Parent ID Grouping**: Chunks include a `parentId` to associate content deltas with specific message parts or reasoning traces. [python/assistant-stream/src/assistant_stream/assistant_stream_chunk.py:10-10]()

---

## Data Stream Runtime Integration

The `useDataStreamRuntime` hook [packages/react-data-stream/src/useDataStreamRuntime.ts:68-87]() connects the UI to backends implementing the Data Stream protocol.

### `DataStreamRuntimeAdapter`

The `DataStreamRuntimeAdapter` [packages/react-data-stream/src/useDataStreamRuntime.ts:100-107]() implements the `ChatModelAdapter` interface to handle the request/response lifecycle.

- **Request Conversion**: It uses `toLanguageModelMessages` to format message history [packages/react-data-stream/src/useDataStreamRuntime.ts:152-155]() and `toToolsJSONSchema` to convert runtime tool definitions into JSON Schema for the backend. [packages/react-data-stream/src/useDataStreamRuntime.ts:156-158]()
- **Response Decoding**: It detects the protocol (Data Stream or UI Message Stream) via `resolveDataStreamProtocol` [packages/react-data-stream/src/useDataStreamRuntime.ts:202-205]() and uses `DataStreamDecoder` or `UIMessageStreamDecoder` to parse the body. [packages/react-data-stream/src/useDataStreamRuntime.ts:216-231]()

#### Diagram: Data Stream Integration Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Assistant UI State"
        "HTTP POST Request"
        "Streamed UI"
    end

    subgraph "Code Entity Space (@assistant-ui/react-data-stream)"
        UDR["useDataStreamRuntime"]
        DRA["DataStreamRuntimeAdapter"]
        TTJS["toToolsJSONSchema()"]
        TLMM["toLanguageModelMessages()"]
        DSD["DataStreamDecoder"]
        AMA["AssistantMessageAccumulator"]
    end

    "Assistant UI State" --> UDR
    UDR --> DRA
    DRA -- "tools" --> TTJS
    DRA -- "messages" --> TLMM
    TLMM --> "HTTP POST Request"
    "HTTP POST Request" -- "Response Stream" --> DSD
    DSD -- "AssistantStreamChunks" --> AMA
    AMA -- "AssistantMessage" --> "Streamed UI"
```
**Sources:** [packages/react-data-stream/src/useDataStreamRuntime.ts:100-230](), [packages/react-data-stream/src/useDataStreamRuntime.ts:156-158](), [packages/assistant-stream/package.json:17-25]()

---

## Schema and Message Utilities

### `toToolsJSONSchema`
Converts a dictionary of runtime tools into the JSON Schema format expected by most LLM APIs. It supports `@standard-schema/spec` compliant schemas, objects with `toJSONSchema()` methods, and plain `JSONSchema7`. [packages/assistant-stream/src/core/tool/schema-utils.ts:14-16](), [packages/assistant-stream/src/core/tool/schema-utils.test.ts:10-71]()

### `toLanguageModelMessages`
Normalizes `assistant-ui` `ThreadMessage` objects into a standard language model message format, handling text parts, tool calls, and tool results. [packages/react-data-stream/src/converters/toLanguageModelMessages.ts:5-10](), [packages/react-data-stream/src/useDataStreamRuntime.ts:152-155]()

### `toGenericMessages`
Normalizes various provider-specific message formats into a common intermediate representation. It handles content parts like text and files, including MIME types and filenames. [packages/assistant-stream/src/core/converters/toGenericMessages.ts:10-25](), [packages/assistant-stream/CHANGELOG.md:71-73]()

---

## Resumable Stream System

The `assistant-stream` package includes a resumable stream system that allows AI interactions to be paused and resumed across network reconnections. This is supported by store adapters for Redis and in-memory storage. [packages/assistant-stream/package.json:26-37]()

- **Redis Store**: Provides an adapter for the standard `redis` package. [packages/assistant-stream/package.json:30-33]()
- **IoRedis Store**: Provides an adapter for `ioredis` (v5 and v6). [packages/assistant-stream/package.json:34-37](), [packages/assistant-stream/CHANGELOG.md:33-33]()
- **Cleanup**: The system handles reader cleanup during cancellation and stream failures to prevent memory leaks. [packages/assistant-stream/CHANGELOG.md:9-11](), [packages/assistant-stream/CHANGELOG.md:25-25]()

**Sources:** [packages/assistant-stream/package.json:17-38](), [packages/assistant-stream/CHANGELOG.md:3-63](), [packages/assistant-stream/src/core/tool/tool-types.ts:65-116]()

---

# Page: UI Components and Styling

# UI Components and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/docs/samples/accordion.radix.tsx](apps/docs/components/docs/samples/accordion.radix.tsx)
- [apps/docs/components/docs/samples/assistant-modal.radix.tsx](apps/docs/components/docs/samples/assistant-modal.radix.tsx)
- [apps/docs/components/docs/samples/attachment.radix.tsx](apps/docs/components/docs/samples/attachment.radix.tsx)
- [apps/docs/components/docs/samples/attachment.tsx](apps/docs/components/docs/samples/attachment.tsx)
- [apps/docs/components/docs/samples/badge.radix.tsx](apps/docs/components/docs/samples/badge.radix.tsx)
- [apps/docs/components/docs/samples/model-selector.tsx](apps/docs/components/docs/samples/model-selector.tsx)
- [apps/docs/components/examples/base.tsx](apps/docs/components/examples/base.tsx)
- [apps/docs/components/examples/clone-thread-shell.tsx](apps/docs/components/examples/clone-thread-shell.tsx)
- [apps/docs/content/docs/runtimes/eve/quickstart.mdx](apps/docs/content/docs/runtimes/eve/quickstart.mdx)
- [apps/docs/content/docs/ui/meta.json](apps/docs/content/docs/ui/meta.json)
- [apps/docs/content/docs/ui/model-selector.mdx](apps/docs/content/docs/ui/model-selector.mdx)
- [apps/docs/lib/xulux/demo-downloads/create-demo-zip.ts](apps/docs/lib/xulux/demo-downloads/create-demo-zip.ts)
- [apps/docs/lib/xulux/demo-downloads/manifest.test.ts](apps/docs/lib/xulux/demo-downloads/manifest.test.ts)
- [apps/docs/lib/xulux/demo-downloads/manifest.ts](apps/docs/lib/xulux/demo-downloads/manifest.ts)
- [apps/docs/lib/xulux/demo-downloads/package-versions.ts](apps/docs/lib/xulux/demo-downloads/package-versions.ts)
- [apps/registry/app/globals.css](apps/registry/app/globals.css)
- [apps/registry/scripts/build-registry.test.mjs](apps/registry/scripts/build-registry.test.mjs)
- [apps/registry/scripts/build-registry.ts](apps/registry/scripts/build-registry.ts)
- [apps/registry/src/registry.ts](apps/registry/src/registry.ts)
- [apps/registry/src/schema.ts](apps/registry/src/schema.ts)
- [apps/registry/templates/eve/app/page.tsx](apps/registry/templates/eve/app/page.tsx)
- [packages/ui/src/components/assistant-ui/attachment.radix.tsx](packages/ui/src/components/assistant-ui/attachment.radix.tsx)
- [packages/ui/src/components/assistant-ui/attachment.tsx](packages/ui/src/components/assistant-ui/attachment.tsx)
- [packages/ui/src/components/assistant-ui/logos.tsx](packages/ui/src/components/assistant-ui/logos.tsx)
- [packages/ui/src/components/assistant-ui/model-selector.radix.tsx](packages/ui/src/components/assistant-ui/model-selector.radix.tsx)
- [packages/ui/src/components/assistant-ui/model-selector.tsx](packages/ui/src/components/assistant-ui/model-selector.tsx)
- [packages/ui/src/components/assistant-ui/thread.tsx](packages/ui/src/components/assistant-ui/thread.tsx)
- [packages/ui/src/components/ui/base/popover.tsx](packages/ui/src/components/ui/base/popover.tsx)
- [packages/ui/src/components/ui/radix/popover.tsx](packages/ui/src/components/ui/radix/popover.tsx)
- [templates/minimal/components/assistant-ui/attachment.tsx](templates/minimal/components/assistant-ui/attachment.tsx)
- [templates/minimal/components/assistant-ui/thread.tsx](templates/minimal/components/assistant-ui/thread.tsx)

</details>



The UI layer of `assistant-ui` is designed with a "headless-first" philosophy, providing a clear separation between state logic and visual representation. It consists of a primitive component system for building custom interfaces from scratch and a pre-built component registry for rapid development using a `shadcn/ui`-inspired workflow. This architecture extends across platforms, including web (React), terminal (React Ink), and mobile (React Native).

## Component Hierarchy

The UI is organized into three distinct tiers:

1.  **Primitives**: Headless components in `@assistant-ui/react` that manage state, accessibility, and event handling without providing styles [packages/ui/src/components/assistant-ui/thread.tsx:29-45]().
2.  **Pre-built Components**: Styled implementations of these primitives (e.g., `Thread`, `Message`, `Composer`) available via the component registry [apps/docs/content/docs/ui/meta.json:1-38]().
3.  **Theming**: A CSS variable-based system for customizing the look and feel across all components [packages/ui/src/components/assistant-ui/thread.tsx:148-153]().

### Visual to Code Mapping

The following diagram maps common chat UI elements to their corresponding code entities in the primitive system.

**Chat UI Entity Mapping**
```mermaid
graph TD
    subgraph "Visual UI Space"
        V_Thread["Chat Window"]
        V_Message["Chat Bubble"]
        V_Input["Text Input Area"]
        V_Actions["Copy/Reload Buttons"]
        V_Reasoning["AI Thinking Process"]
        V_Model["Model Selector"]
        V_Attachment["Attachment Preview"]
    end

    subgraph "Code Entity Space (@assistant-ui/react & UI)"
        ThreadRoot["ThreadPrimitive.Root"]
        ThreadViewport["ThreadPrimitive.Viewport"]
        MessageRoot["MessagePrimitive.Root"]
        GroupedParts["MessagePrimitive.GroupedParts"]
        ComposerRoot["ComposerPrimitive.Root"]
        ComposerInput["ComposerPrimitive.Input"]
        ActionBarRoot["ActionBarPrimitive.Root"]
        ModelSelector["ModelSelector"]
        AttachmentRoot["AttachmentPrimitive.Root"]
    end

    V_Thread --> ThreadRoot
    V_Thread --> ThreadViewport
    V_Message --> MessageRoot
    V_Message --> GroupedParts
    V_Input --> ComposerRoot
    V_Input --> ComposerInput
    V_Actions --> ActionBarRoot
    V_Reasoning --> GroupedParts
    V_Model --> ModelSelector
    V_Attachment --> AttachmentRoot
```
Sources: [packages/ui/src/components/assistant-ui/thread.tsx:146-159](), [packages/ui/src/components/assistant-ui/thread.tsx:202-211](), [templates/minimal/components/assistant-ui/thread.tsx:194-205](), [packages/ui/src/components/assistant-ui/model-selector.tsx:179-241](), [packages/ui/src/components/assistant-ui/attachment.tsx:178-186]()

## Primitive Component Architecture
Primitives are the building blocks of the library. They use a namespaced pattern (e.g., `ThreadPrimitive.*`, `MessagePrimitive.*`) and typically support the `asChild` prop for slot-based composition [templates/minimal/components/assistant-ui/thread.tsx:146-156](). These primitives connect directly to the runtime state via the `useAuiState` hook [packages/ui/src/components/assistant-ui/thread.tsx:44-45]().

For details, see [Primitive Component Architecture](#5.1).

## Thread Display Components
The `ThreadPrimitive` namespace handles the high-level chat container, including the scrollable viewport, message list rendering, and auto-scroll behavior [packages/ui/src/components/assistant-ui/thread.tsx:146-199](). It manages viewport anchors and "scroll to bottom" affordances [packages/ui/src/components/assistant-ui/thread.tsx:156-189]().

For details, see [Thread Display Components](#5.2).

## Message Display Components
`MessagePrimitive` components are responsible for rendering individual chat turns. They handle the logic of rendering message "parts," such as text, tool calls, and reasoning steps [packages/ui/src/components/assistant-ui/thread.tsx:30-45](). The system supports advanced grouping of adjacent parts via `MessagePrimitive.GroupedParts` and the `groupPartByType` utility [packages/ui/src/components/assistant-ui/thread.tsx:37-38]().

**Message Content Rendering Logic**
```mermaid
graph TD
    subgraph "Logic Layer"
        GP["groupPartByType()"]
        MGP["MessagePrimitive.GroupedParts"]
    end

    subgraph "Part Components"
        TP["MarkdownText"]
        TCP["ToolFallback"]
        RP["Reasoning"]
        GUI["GenerativeUIRender"]
    end

    MGP -->|groupBy| GP
    MGP -->|case 'text'| TP
    MGP -->|case 'tool-call'| TCP
    MGP -->|case 'reasoning'| RP
    MGP -->|case 'generative-ui'| GUI
```
Sources: [packages/ui/src/components/assistant-ui/thread.tsx:11-24](), [packages/ui/src/components/assistant-ui/thread.tsx:37-45]()

For details, see [Message Display Components](#5.3).

## Composer and Input Components
The `ComposerPrimitive` provides the interface for user input, including text areas, file attachments, and submission controls [templates/minimal/components/assistant-ui/thread.tsx:194-205](). It includes `ComposerPrimitive.AttachmentDropzone` for handling drag-and-drop interactions [templates/minimal/components/assistant-ui/thread.tsx:197-200]() and components for handling file attachments in the composer [packages/ui/src/components/assistant-ui/attachment.tsx:138-141]().

For details, see [Composer and Input Components](#5.4).

## Action Bars and Toolbars
`ActionBarPrimitive` and `BranchPickerPrimitive` provide contextual interactions such as "Copy," "Reload," and "Edit," as well as UI for navigating between AI response branches [packages/ui/src/components/assistant-ui/thread.tsx:30-34]().

For details, see [Action Bars and Toolbars](#5.5).

## Pre-built Components and Registry
`assistant-ui` provides a registry of pre-styled components that can be added via the CLI [apps/docs/content/docs/ui/model-selector.mdx:24](). The registry build process handles transforming internal monorepo imports to standard `@/*` paths for external projects [apps/registry/scripts/build-registry.ts:66-71]().

| Component | Purpose | Registry Item Name |
| :--- | :--- | :--- |
| `Thread` | Full chat interface | `thread` [apps/docs/content/docs/ui/meta.json:9]() |
| `MarkdownText` | Styled markdown renderer | `markdown` [apps/docs/content/docs/ui/meta.json:21]() |
| `Reasoning` | Collapsible "thought" chain | `reasoning` [apps/docs/content/docs/ui/meta.json:26]() |
| `ModelSelector` | Model picker with reasoning effort levels | `model-selector` [apps/docs/content/docs/ui/meta.json:24]() |
| `Attachment` | File upload/preview UI | `attachment` [apps/docs/content/docs/ui/meta.json:13]() |
| `Reasoning panel` | Collapsible trace of reasoning steps | `elements-reasoning-panel` [apps/registry/src/registry.ts:127-135]() |
| `Streaming text` | Tokens landing softly in the UI | `elements-streaming-text` [apps/registry/src/registry.ts:137-143]() |

Sources: [apps/docs/content/docs/ui/meta.json:9-37](), [apps/registry/src/registry.ts:79-226](), [apps/docs/content/docs/ui/model-selector.mdx:24]()

For details, see [Pre-built Components and Registry](#5.6).

## Styling and Theming
The styling system uses CSS variables and Tailwind CSS. Components define layout variables like `--thread-max-width` and `--composer-bg` for easy customization [packages/ui/src/components/assistant-ui/thread.tsx:148-153](). The library also provides shared design language recipes for "surfaces," "ink," and "motion" [apps/registry/src/registry.ts:80-97]().

For details, see [Styling and Theming](#5.7).

---

# Page: Primitive Component Architecture

# Primitive Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/thread-root-escape-jsdoc.md](.changeset/thread-root-escape-jsdoc.md)
- [packages/react/src/context/providers/AttachmentByIndexProvider.tsx](packages/react/src/context/providers/AttachmentByIndexProvider.tsx)
- [packages/react/src/context/providers/MessageByIndexProvider.tsx](packages/react/src/context/providers/MessageByIndexProvider.tsx)
- [packages/react/src/context/providers/MessageProvider.tsx](packages/react/src/context/providers/MessageProvider.tsx)
- [packages/react/src/context/providers/PartByIndexProvider.tsx](packages/react/src/context/providers/PartByIndexProvider.tsx)
- [packages/react/src/context/providers/TextMessagePartProvider.tsx](packages/react/src/context/providers/TextMessagePartProvider.tsx)
- [packages/react/src/context/providers/ThreadListItemProvider.tsx](packages/react/src/context/providers/ThreadListItemProvider.tsx)
- [packages/react/src/legacy-runtime/AssistantRuntimeProvider.tsx](packages/react/src/legacy-runtime/AssistantRuntimeProvider.tsx)
- [packages/react/src/primitives/actionBar/ActionBarCopy.tsx](packages/react/src/primitives/actionBar/ActionBarCopy.tsx)
- [packages/react/src/primitives/actionBar/ActionBarRoot.tsx](packages/react/src/primitives/actionBar/ActionBarRoot.tsx)
- [packages/react/src/primitives/actionBar/ActionBarStopSpeaking.tsx](packages/react/src/primitives/actionBar/ActionBarStopSpeaking.tsx)
- [packages/react/src/primitives/branchPicker/BranchPickerCount.tsx](packages/react/src/primitives/branchPicker/BranchPickerCount.tsx)
- [packages/react/src/primitives/branchPicker/BranchPickerNumber.tsx](packages/react/src/primitives/branchPicker/BranchPickerNumber.tsx)
- [packages/react/src/primitives/branchPicker/BranchPickerRoot.tsx](packages/react/src/primitives/branchPicker/BranchPickerRoot.tsx)
- [packages/react/src/primitives/composer/ComposerCompactContext.tsx](packages/react/src/primitives/composer/ComposerCompactContext.tsx)
- [packages/react/src/primitives/composer/ComposerRoot.test.tsx](packages/react/src/primitives/composer/ComposerRoot.test.tsx)
- [packages/react/src/primitives/composer/ComposerRoot.tsx](packages/react/src/primitives/composer/ComposerRoot.tsx)
- [packages/react/src/primitives/message/MessageRoot.tsx](packages/react/src/primitives/message/MessageRoot.tsx)
- [packages/react/src/primitives/thread/ThreadMessages.tsx](packages/react/src/primitives/thread/ThreadMessages.tsx)
- [packages/react/src/primitives/thread/ThreadRoot.test.tsx](packages/react/src/primitives/thread/ThreadRoot.test.tsx)
- [packages/react/src/primitives/thread/ThreadRoot.tsx](packages/react/src/primitives/thread/ThreadRoot.tsx)
- [packages/react/src/primitives/thread/ThreadViewport.tsx](packages/react/src/primitives/thread/ThreadViewport.tsx)
- [packages/react/src/utils/createActionButton.test.tsx](packages/react/src/utils/createActionButton.test.tsx)
- [packages/react/src/utils/createActionButton.tsx](packages/react/src/utils/createActionButton.tsx)

</details>



## Purpose and Scope

This document explains the primitive component architecture implemented in the `assistant-ui` React library. It delves into the primitive component pattern, the use of namespacing conventions such as `ActionBarPrimitive.*` and `MessagePrimitive.*`, and the composition approach adopted in the codebase. The document also covers the vital "headless/styled" split in the design and how primitives connect to the underlying runtime state for state-driven UI rendering.

---

## Overview

The `assistant-ui` React package adopts a **primitive component pattern**, delivering low-level, unstyled components ("primitives") focused on behavior rather than appearance. These primitives encapsulate complex UI logic, accessibility, and state management while allowing consumers full control over styling and layout. This pattern leads to:

- **Complete styling freedom**: No forced default styles, allowing any CSS framework usage.
- **Rich composability**: Small primitives can be combined flexibly per application needs.
- **Headless design**: Behavior and state management are isolated from visual rendering.
- **Strong typing**: Namespaced types enhance TypeScript support and developer DX.

The primitive pattern also applies a **namespacing convention** that groups related primitive components under namespaces such as `ActionBarPrimitive.*` and `MessagePrimitive.*`. Each namespace typically contains multiple components (e.g., `ActionBarPrimitive.Root`, `ActionBarPrimitive.Copy`) designed to act together.

---

## Core Architectural Principles

### Primitive Component Pattern and Namespacing

Primitive components expose **namespaces with types and elements**, enabling tight type safety and better intellisense. For example, `ThreadPrimitiveViewport` declares:

- `ThreadPrimitiveViewport.Element` — the underlying DOM element type [packages/react/src/primitives/thread/ThreadViewport.tsx:30]().
- `ThreadPrimitiveViewport.Props` — the accepted properties interface [packages/react/src/primitives/thread/ThreadViewport.tsx:31-87]().

This pattern applies uniformly in the codebase for all primitives including:

- `ThreadPrimitive.*` [packages/react/src/primitives/thread/ThreadViewport.tsx:29]()
- `MessagePrimitive.*` [packages/react/src/primitives/message/MessageRoot.tsx:120]()
- `ComposerPrimitive.*` [packages/react/src/primitives/composer/ComposerRoot.tsx:41]()
- `ActionBarPrimitive.*` [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:20]()

### Headless vs Styled Split

The primitives are **headless**, i.e., they do not impose any styling or layout. They render semantic HTML with minimal markup and `data-*` attributes reflecting UI states such as hovering, selecting, or active anchors.

For example, `MessagePrimitive.Root` adds `data-aui-top-anchor-user` and `data-aui-top-anchor-target` attributes when top-anchoring is active [packages/react/src/primitives/message/MessageRoot.tsx:171-172](). Similarly, `ComposerPrimitive.Root` renders a `data-compact` attribute when in compact mode [packages/react/src/primitives/composer/ComposerRoot.tsx:129]().

---

## Composition Approach

The primitives are designed to be **composable as React JSX trees**. 

- `MessagePrimitive.Root` provides the foundational wrapper that handles hover and top-anchor registration [packages/react/src/primitives/message/MessageRoot.tsx:178-198]().
- `ThreadPrimitive.Messages` acts as a container, mapping over messages provided by the core logic [packages/react/src/primitives/thread/ThreadMessages.tsx:3-8]().
- `ActionBarPrimitive.Root` provides intelligence for visibility and floating behavior [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:48-66]().

This allows flexibility such as:

```tsx
<MessagePrimitive.Root>
  <MessagePrimitive.Content />
  <ActionBarPrimitive.Root>
    <ActionBarPrimitive.Copy />
    <ActionBarPrimitive.Edit />
  </ActionBarPrimitive.Root>
</MessagePrimitive.Root>
```

Internally, these primitives use React context and hooks to connect to runtime state, which drives behavior and rendering.

---

## Connection to Runtime State

Primitives are tightly coupled to the runtime through the centralized `@assistant-ui/store` state and `useAuiState` hooks. They reflect live runtime data to update UI reactively:

- **State Selection**: Primitives use `useAuiState` to subscribe to specific slices of state, such as `s.message.branchCount` [packages/react/src/primitives/branchPicker/BranchPickerCount.tsx:7]() or `s.composer.attachments` [packages/react/src/primitives/composer/ComposerRoot.tsx:90]().
- **Provider Injection**: Primitives often wrap content in providers like `MessageProvider` which extends the current `AssistantClient` with message-specific configuration [packages/react/src/context/providers/MessageProvider.tsx:10-20]().
- **Context Coordination**: `ThreadPrimitive.Viewport` uses `ThreadPrimitiveViewportProvider` to coordinate viewport-wide settings like `turnAnchor` [packages/react/src/primitives/thread/ThreadViewport.tsx:211-222]().

**Data Flow from Runtime to Primitives**

Title: "Runtime to Primitive Data Flow"
```mermaid
graph TB
    subgraph "Runtime Layer"
        Runtime["AssistantRuntime"]
    end

    subgraph "State Layer"
        Store["@assistant-ui/store"]
        useAuiState["useAuiState()"]
    end

    subgraph "Primitive Layer"
        MessageRoot["MessagePrimitive.Root"]
        ComposerRoot["ComposerPrimitive.Root"]
        BranchCount["BranchPickerPrimitive.Count"]
    end

    Runtime -->|Dispatches| Store
    Store -->|Subscribes| useAuiState
    useAuiState -->|s.message.id| MessageRoot
    useAuiState -->|s.composer.text| ComposerRoot
    useAuiState -->|s.message.branchCount| BranchCount
```
Sources: [packages/react/src/primitives/message/MessageRoot.tsx:135](), [packages/react/src/primitives/composer/ComposerRoot.tsx:88-95](), [packages/react/src/primitives/branchPicker/BranchPickerCount.tsx:7]().

---

## Detailed Example: `MessagePrimitive.Root`

`MessagePrimitive.Root` is a headless wrapper rendering a `Primitive.div`. Features include:

- **Hover Tracking**: Uses `useIsHoveringRef` to attach event listeners to the DOM element, updating `message.setIsHovering` in the store [packages/react/src/primitives/message/MessageRoot.tsx:24-55]().
- **Top Anchoring**: When `turnAnchor="top"` is configured on the viewport, it registers itself as an anchor user or target using `useTopAnchorUserRef` and `useTopAnchorTargetRef` [packages/react/src/primitives/message/MessageRoot.tsx:148-163]().
- **Variant Selection**: It dynamically switches between `MessagePrimitiveRootDefault` and `MessagePrimitiveRootTopAnchor` based on the viewport context [packages/react/src/primitives/message/MessageRoot.tsx:203-218]().

---

## Specialized Behavior in Primitives

### Viewport Auto-scrolling: `ThreadPrimitive.Viewport`

`ThreadPrimitive.Viewport` implements automatic scrolling behavior:

- **Scroll Management**: Uses `useThreadViewportAutoScroll` to handle scrolling logic for new messages, run starts, and thread switches [packages/react/src/primitives/thread/ThreadViewport.tsx:164-169]().
- **Top Anchoring**: Implements a "reading focus" mode where new user messages anchor at the top of the viewport [packages/react/src/primitives/thread/ThreadViewport.tsx:41-45]().
- **Context Provider**: Wraps children in `ThreadPrimitiveViewportProvider` to share viewport state like `turnAnchor` and `topAnchorMessageClamp` [packages/react/src/primitives/thread/ThreadViewport.tsx:216-222]().

### Composer Form Logic: `ComposerPrimitive.Root`

This component provides a form wrapper for message composition:

- **Click-to-Focus**: Clicking blank space in the form automatically focuses the composer input (textarea or contenteditable) [packages/react/src/primitives/composer/ComposerRoot.tsx:106-123]().
- **Compact Mode**: Supports a `compact` prop that renders a `data-compact` attribute when specific conditions are met (no attachments, no quotes, single-line text) [packages/react/src/primitives/composer/ComposerRoot.tsx:88-97]().
- **Submission**: Prevents default form submission and triggers `useComposerSend` [packages/react/src/primitives/composer/ComposerRoot.tsx:99-104]().

### Action Bar: `ActionBarPrimitive.Root`

Action bars render message controls (copy, edit, reload).

- **Floating Status**: Uses `useActionBarFloatStatus` to determine if the bar should be hidden or floating based on `autohide` and `hideWhenRunning` props [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:90-95]().
- **Interaction Locking**: Provides `ActionBarInteractionContext` to nested buttons, allowing them to "lock" the bar into a visible state during active interactions [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:73-88]().

### Global Thread Logic: `ThreadPrimitive.Root`

The `ThreadPrimitive.Root` provides foundational context and handles global events:

- **Escape Key Handling**: While mounted, an unhandled "Escape" keydown stops active speech synthesis [packages/react/src/primitives/thread/ThreadRoot.tsx:47-71]().
- **Speech Control**: It checks the thread state via `aui.thread.getState().speech` and calls `aui.thread.stopSpeaking()` if necessary [packages/react/src/primitives/thread/ThreadRoot.tsx:51-54]().

---

## Technical Summary Table of Key Primitives

| Namespace | Component | Description | Key Behavior |
| :--- | :--- | :--- | :--- |
| `ThreadPrimitive` | `Root` | Foundational wrapper | Global Escape-to-stop-speech [packages/react/src/primitives/thread/ThreadRoot.tsx:41-74]() |
| `ThreadPrimitive` | `Viewport` | Scroll container | `turnAnchor`, `autoScroll`, `scrollToBottomOnRunStart` [packages/react/src/primitives/thread/ThreadViewport.tsx:31-87]() |
| `MessagePrimitive` | `Root` | Message wrapper | `useIsHoveringRef`, `useTopAnchorUserRef` [packages/react/src/primitives/message/MessageRoot.tsx:24-118]() |
| `ComposerPrimitive` | `Root` | Form container | `compact` mode, click-to-focus [packages/react/src/primitives/composer/ComposerRoot.tsx:47-57]() |
| `ActionBarPrimitive` | `Root` | Action container | `autohide`, `autohideFloat`, `interactionCount` [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:22-44]() |
| `BranchPickerPrimitive`| `Count` | Branching text | Renders `s.message.branchCount` [packages/react/src/primitives/branchPicker/BranchPickerCount.tsx:32-37]() |

---

## Natural Language Concepts to Key Code Entities

Title: "Mapping Concepts to Code Entities"
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        nl_scroll["Automatic Scrolling"]
        nl_hover["Message Hovering"]
        nl_compact["Compact Input UI"]
        nl_branch["Branch Counting"]
        nl_speech["Stop Speaking with Escape"]
    end

    subgraph "Code Entity Space"
        ce_scroll["useThreadViewportAutoScroll"]
        ce_hover["useIsHoveringRef"]
        ce_compact["ComposerPrimitiveRoot"]
        ce_branch["BranchPickerPrimitiveCount"]
        ce_threadroot["ThreadPrimitiveRoot"]
    end

    nl_scroll --> ce_scroll
    nl_hover --> ce_hover
    nl_compact --> ce_compact
    nl_branch --> ce_branch
    nl_speech --> ce_threadroot

    ce_scroll -.->|"used in"| ThreadPrimitiveViewport
    ce_hover -.->|"used in"| MessagePrimitiveRoot
    ce_compact -.->|"implements data-compact"| ComposerPrimitiveRoot
    ce_branch -.->|"renders text"| BranchPickerPrimitiveCount
    ce_threadroot -.->|"calls"| stopSpeaking
```
Sources: [packages/react/src/primitives/thread/ThreadViewport.tsx:164](), [packages/react/src/primitives/message/MessageRoot.tsx:24](), [packages/react/src/primitives/composer/ComposerRoot.tsx:88](), [packages/react/src/primitives/branchPicker/BranchPickerCount.tsx:32](), [packages/react/src/primitives/thread/ThreadRoot.tsx:54]().

---

## Sources
- [packages/react/src/primitives/thread/ThreadViewport.tsx:1-224]()
- [packages/react/src/primitives/thread/ThreadMessages.tsx:3-8]()
- [packages/react/src/primitives/thread/ThreadRoot.tsx:41-74]()
- [packages/react/src/primitives/message/MessageRoot.tsx:1-220]()
- [packages/react/src/primitives/composer/ComposerRoot.tsx:1-138]()
- [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:1-112]()
- [packages/react/src/primitives/branchPicker/BranchPickerCount.tsx:1-39]()
- [packages/react/src/context/providers/MessageProvider.tsx:1-20]()
- [packages/react/src/legacy-runtime/AssistantRuntimeProvider.tsx:50-63]()

---

# Page: Thread Display Components

# Thread Display Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/docs/samples/accordion.radix.tsx](apps/docs/components/docs/samples/accordion.radix.tsx)
- [apps/docs/components/docs/samples/assistant-modal.radix.tsx](apps/docs/components/docs/samples/assistant-modal.radix.tsx)
- [apps/docs/components/docs/samples/attachment.radix.tsx](apps/docs/components/docs/samples/attachment.radix.tsx)
- [apps/docs/components/docs/samples/attachment.tsx](apps/docs/components/docs/samples/attachment.tsx)
- [apps/docs/components/docs/samples/badge.radix.tsx](apps/docs/components/docs/samples/badge.radix.tsx)
- [apps/docs/components/examples/base.tsx](apps/docs/components/examples/base.tsx)
- [apps/docs/components/examples/clone-thread-shell.tsx](apps/docs/components/examples/clone-thread-shell.tsx)
- [apps/docs/content/docs/guides/virtualization.mdx](apps/docs/content/docs/guides/virtualization.mdx)
- [apps/docs/content/docs/primitives/thread.mdx](apps/docs/content/docs/primitives/thread.mdx)
- [apps/docs/lib/xulux/demo-downloads/create-demo-zip.ts](apps/docs/lib/xulux/demo-downloads/create-demo-zip.ts)
- [apps/docs/lib/xulux/demo-downloads/manifest.test.ts](apps/docs/lib/xulux/demo-downloads/manifest.test.ts)
- [apps/docs/lib/xulux/demo-downloads/manifest.ts](apps/docs/lib/xulux/demo-downloads/manifest.ts)
- [apps/docs/lib/xulux/demo-downloads/package-versions.ts](apps/docs/lib/xulux/demo-downloads/package-versions.ts)
- [examples/with-virtualized-thread/README.md](examples/with-virtualized-thread/README.md)
- [examples/with-virtualized-thread/app/VirtualizedThread.tsx](examples/with-virtualized-thread/app/VirtualizedThread.tsx)
- [packages/core/src/react/primitive-hooks/useThreadMessageIds.ts](packages/core/src/react/primitive-hooks/useThreadMessageIds.ts)
- [packages/core/src/react/primitives/generativeUI/GenerativeUI.tsx](packages/core/src/react/primitives/generativeUI/GenerativeUI.tsx)
- [packages/core/src/react/primitives/thread/ThreadMessages.tsx](packages/core/src/react/primitives/thread/ThreadMessages.tsx)
- [packages/core/src/react/providers/MessageByIdProvider.tsx](packages/core/src/react/providers/MessageByIdProvider.tsx)
- [packages/react-ink/src/primitives/thread.ts](packages/react-ink/src/primitives/thread.ts)
- [packages/react-native/src/primitives/thread/ThreadMessages.test.tsx](packages/react-native/src/primitives/thread/ThreadMessages.test.tsx)
- [packages/react-native/src/primitives/thread/ThreadMessages.tsx](packages/react-native/src/primitives/thread/ThreadMessages.tsx)
- [packages/react/src/primitives/actionBar/ActionBarRoot.tsx](packages/react/src/primitives/actionBar/ActionBarRoot.tsx)
- [packages/react/src/primitives/branchPicker/BranchPickerCount.tsx](packages/react/src/primitives/branchPicker/BranchPickerCount.tsx)
- [packages/react/src/primitives/branchPicker/BranchPickerNumber.tsx](packages/react/src/primitives/branchPicker/BranchPickerNumber.tsx)
- [packages/react/src/primitives/composer/ComposerCompactContext.tsx](packages/react/src/primitives/composer/ComposerCompactContext.tsx)
- [packages/react/src/primitives/composer/ComposerRoot.test.tsx](packages/react/src/primitives/composer/ComposerRoot.test.tsx)
- [packages/react/src/primitives/composer/ComposerRoot.tsx](packages/react/src/primitives/composer/ComposerRoot.tsx)
- [packages/react/src/primitives/message/MessageRoot.tsx](packages/react/src/primitives/message/MessageRoot.tsx)
- [packages/react/src/primitives/thread.ts](packages/react/src/primitives/thread.ts)
- [packages/react/src/primitives/thread/ThreadMessages.tsx](packages/react/src/primitives/thread/ThreadMessages.tsx)
- [packages/react/src/primitives/thread/ThreadViewport.tsx](packages/react/src/primitives/thread/ThreadViewport.tsx)
- [packages/react/src/tests/DataRenderers.test.tsx](packages/react/src/tests/DataRenderers.test.tsx)
- [packages/react/src/tests/generative-ui.test.tsx](packages/react/src/tests/generative-ui.test.tsx)
- [packages/react/src/tests/threadMessageById.test.tsx](packages/react/src/tests/threadMessageById.test.tsx)
- [packages/ui/src/components/assistant-ui/attachment.radix.tsx](packages/ui/src/components/assistant-ui/attachment.radix.tsx)
- [packages/ui/src/components/assistant-ui/attachment.tsx](packages/ui/src/components/assistant-ui/attachment.tsx)
- [packages/ui/src/components/assistant-ui/thread.tsx](packages/ui/src/components/assistant-ui/thread.tsx)
- [templates/minimal/components/assistant-ui/attachment.tsx](templates/minimal/components/assistant-ui/attachment.tsx)
- [templates/minimal/components/assistant-ui/thread.tsx](templates/minimal/components/assistant-ui/thread.tsx)

</details>



This page documents the `ThreadPrimitive` components responsible for rendering and managing the scrollable thread viewport, message iteration, and scroll behavior. These components provide the foundational layout and interaction logic for displaying conversation threads.

For individual message rendering and content display, see [Message Display Components](5.3). For composer and input handling, see [Composer and Input Components](5.4). For action bars and branch navigation, see [Action Bars and Toolbars](5.5).

---

## Overview

Thread display components handle key UI concerns for conversation threads, including:

- **Viewport Management**: Provides a scrollable container with auto-scroll capabilities, supporting both bottom-anchored or top-anchored turn-based scrolling [packages/react/src/primitives/thread/ThreadViewport.tsx:29-87]().
- **Message Iteration**: Renders all messages in a thread via the `ThreadPrimitive.Messages` component with performance optimizations and proper context [packages/react/src/primitives/thread/ThreadMessages.tsx:3-8]().
- **Manual Scroll Controls**: Includes a `ScrollToBottom` button to quickly jump to the latest message in the thread [packages/ui/src/components/assistant-ui/thread.tsx:213-225]().
- **Thread Root & Footer**: Encapsulates the overall thread UI including viewport, message groups, suggestions, and composer input in one cohesive layout [packages/ui/src/components/assistant-ui/thread.tsx:142-199]().
- **Thread Suggestions**: Displays prompt suggestion buttons when the thread is empty and the composer input is empty, helping guide the user early on [packages/ui/src/components/assistant-ui/thread.tsx:237-245]().

The thread display layer acts as the bridge between the runtime system that manages message data/state and the message display components that render individual messages.

**Sources:** [packages/react/src/primitives/thread/ThreadViewport.tsx:29-87](), [packages/react/src/primitives/thread/ThreadMessages.tsx:3-8](), [packages/ui/src/components/assistant-ui/thread.tsx:132-245]()

---

## Component Architecture

The following diagram maps natural language concepts of chat threads and scrolling behavior to the key `ThreadPrimitive` components and their utility functions/hooks.

### Thread Display System Map
```mermaid
graph TB
    subgraph "Natural Language Concepts"
        Thread["Conversation Thread"]
        Scroll["Automatic Scroll Behavior"]
        History["Message History"]
        Footer["Sticky Input / Suggestions"]
    end

    subgraph "Code Entity Space (@assistant-ui/react & @assistant-ui/ui)"
        TRoot["ThreadPrimitive.Root"]
        TViewport["ThreadPrimitive.Viewport"]
        TMessages["ThreadPrimitive.Messages"]
        TScrollBottom["ThreadPrimitive.ScrollToBottom"]
        TViewportFooter["ThreadPrimitive.ViewportFooter"]
        TSuggestions["ThreadPrimitive.Suggestions"]

        subgraph "State & Hooks"
            UseAuiState["useAuiState"]
            UseThreadAutoscroll["useThreadViewportAutoScroll"]
            IsNewChat["isNewChatView"]
        end
    end

    Thread --- TRoot
    Scroll --- TViewport
    Scroll --- TScrollBottom
    History --- TMessages
    Footer --- TViewportFooter
    Footer --- TSuggestions

    TRoot --> TViewport
    TViewport --> TMessages
    TViewport --> TScrollBottom
    TViewport --> TViewportFooter
    TViewportFooter --> TSuggestions
    TRoot --- IsNewChat
    TViewport --- UseThreadAutoscroll
```

This diagram shows the layered architecture where:

- `ThreadPrimitive.Root` is the container for the entire thread UI [packages/ui/src/components/assistant-ui/thread.tsx:142-199]().
- `ThreadPrimitive.Viewport` manages the scrollable message window with auto-scroll behavior [packages/react/src/primitives/thread/ThreadViewport.tsx:211-222]().
- `ThreadPrimitive.Messages` renders the message components [packages/react/src/primitives/thread/ThreadMessages.tsx:4-8]().
- The footer area contains suggestions and the composer input [packages/ui/src/components/assistant-ui/thread.tsx:182-195]().
- Various hooks like `useAuiState` and `useThreadViewportAutoScroll` provide state and scroll management [packages/react/src/primitives/thread/ThreadViewport.tsx:13-169]().

**Sources:** [packages/react/src/primitives/thread/ThreadViewport.tsx:29-87](), [packages/react/src/primitives/thread/ThreadMessages.tsx:3-8](), [packages/ui/src/components/assistant-ui/thread.tsx:132-245]()

---

## ThreadPrimitive.Viewport

`ThreadPrimitive.Viewport` is a scrollable container that displays the list of thread messages and supports configurable scroll anchoring and auto-scroll behavior.

### Key Features and Props

- `turnAnchor`: Controls scroll anchoring mode — `"bottom"` (default) or `"top"` [packages/react/src/primitives/thread/ThreadViewport.tsx:40-45]().
- `autoScroll`: Enables automatic scrolling to the bottom when new messages arrive. Defaults to `true` except when `turnAnchor` is `"top"` [packages/react/src/primitives/thread/ThreadViewport.tsx:31-38]().
- `topAnchorMessageClamp`: Config object to clamp tall user messages when `turnAnchor="top"`, to ensure assistant responses stay in view [packages/react/src/primitives/thread/ThreadViewport.tsx:52-65]().
- Scroll triggers on run start, thread load initialization, or thread switches can be configured independently [packages/react/src/primitives/thread/ThreadViewport.tsx:68-86]().

### Implementation Details

- Uses multiple refs composed together to bind DOM scroll container (`useManagedRef`), handle size changes (`useSizeHandle`), and manage auto-scroll (`useThreadViewportAutoScroll`) [packages/react/src/primitives/thread/ThreadViewport.tsx:90-102]().
- Manages top-anchor turn state derived from currently active user message and assistant response messages, validating the anchor turn and clearing if invalid [packages/react/src/primitives/thread/ThreadViewport.tsx:104-147]().
- Integrates `useTopAnchorReserve` to reserve space in the viewport for the anchored message ensuring smooth visual reading [packages/react/src/primitives/thread/ThreadViewport.tsx:176]().
- The internal scroll container (`Primitive.div`) receives the composed ref to handle scroll events and size tracking [packages/react/src/primitives/thread/ThreadViewport.tsx:185-187]().

### Usage Example

```tsx
<ThreadPrimitive.Viewport turnAnchor="top" autoScroll>
  <ThreadPrimitive.Messages>
    {() => <MyMessageRenderer />}
  </ThreadPrimitive.Messages>
</ThreadPrimitive.Viewport>
```

This example anchors new user messages at the top and auto scrolls appropriately.

**Sources:** [packages/react/src/primitives/thread/ThreadViewport.tsx:29-87](), [packages/react/src/primitives/thread/ThreadViewport.tsx:149-222]()

---

## ThreadPrimitive.Messages

The `ThreadPrimitive.Messages` component iterates over the messages in the current thread and renders their contents. This primitive encapsulates the message list logic and passes context down to individual message primitives.

This component is re-exported from the core package [packages/react/src/primitives/thread/ThreadMessages.tsx:3-8]() and usually used inside `ThreadPrimitive.Viewport`. It supports rendering by index or by ID [packages/react/src/primitives/thread/ThreadMessages.tsx:6-7]().

**Sources:** [packages/react/src/primitives/thread/ThreadMessages.tsx:3-8]()

---

## ThreadPrimitive.ScrollToBottom

The `ScrollToBottom` primitive provides a clickable trigger to scroll the viewport directly to the last message.

- Often rendered as a floating button above the viewport to improve UX for long conversations [packages/ui/src/components/assistant-ui/thread.tsx:189]().
- Integrates with viewport scroll tracking logic to auto-hide when already at the bottom.

Example usage wraps the button with an `asChild` prop to seamlessly pass props:

```tsx
<ThreadPrimitive.ScrollToBottom asChild>
  <Button aria-label="Scroll to bottom">↓</Button>
</ThreadPrimitive.ScrollToBottom>
```

**Sources:** [packages/ui/src/components/assistant-ui/thread.tsx:213-225]()

---

## ThreadRoot, ThreadMessages, ThreadSuggestions Components

The `ThreadRoot` component orchestrates the thread UI composition:

- Provides the root container `ThreadPrimitive.Root` with styling and CSS variables controlling max width and composer appearance [packages/ui/src/components/assistant-ui/thread.tsx:146-154]().
- Renders `ThreadPrimitive.Viewport` with `turnAnchor="top"` to use top anchoring behavior [packages/ui/src/components/assistant-ui/thread.tsx:155-159]().
- Contains the messages list inside a scrollable div [packages/ui/src/components/assistant-ui/thread.tsx:173-180]().
- Includes a `ViewportFooter` for the sticky composer input, scroll-to-bottom button, and follow-up suggestions [packages/ui/src/components/assistant-ui/thread.tsx:182-195]().
- Shows a welcome message when the thread is empty, using the `isNewChatView` state derived from runtime state (thread is empty and not loading) [packages/ui/src/components/assistant-ui/thread.tsx:100-102]().

The `ThreadMessage` component determines which message renderer to use based on role and editing state [packages/ui/src/components/assistant-ui/thread.tsx:202-211]().

`ThreadSuggestions` shows prompt suggestions below the composer when the thread is new and composer input is empty, enabling quick message composition triggers [packages/ui/src/components/assistant-ui/thread.tsx:237-245]().

### Simplified JSX structure for ThreadRoot

```tsx
<ThreadPrimitive.Root className="aui-thread-root" style={...}>
  <ThreadPrimitive.Viewport turnAnchor="top" className="aui-thread-viewport">
    <div className="message-container">
      {isNewChatView && <Welcome />}
      <ThreadPrimitive.Messages>{() => <ThreadMessage />}</ThreadPrimitive.Messages>
    </div>

    <ThreadPrimitive.ViewportFooter className="aui-thread-viewport-footer">
      <ThreadScrollToBottom />
      <ThreadFollowupSuggestions />
      <Composer />
      {isNewChatView && composerIsEmpty && <ThreadSuggestions />}
    </ThreadPrimitive.ViewportFooter>
  </ThreadPrimitive.Viewport>
</ThreadPrimitive.Root>
```

**Sources:** [packages/ui/src/components/assistant-ui/thread.tsx:142-199](), [apps/docs/components/examples/base.tsx:218-268]()

---

## Viewport Auto-Scroll Behavior

The thread viewport includes smart scroll management supporting:

- **Auto-scroll**: Scrolls to bottom when new messages arrive or a new run starts, unless the user has manually scrolled away [packages/react/src/primitives/thread/ThreadViewport.tsx:31-38]().
- **Scroll anchors**: Supports bottom anchoring (classic chat style) or top anchoring, where the prior user message anchors the viewport top and assistant response expands beneath it [packages/react/src/primitives/thread/ThreadViewport.tsx:40-45]().
- **Triggers for scroll**: Auto-scroll triggers on run start, thread initialization, and thread switching events [packages/react/src/primitives/thread/ThreadViewport.tsx:68-86]().
- **Top anchor reservation**: Reserves space so that tall user messages do not push assistant responses out of view in top anchoring mode [packages/react/src/primitives/thread/ThreadViewport.tsx:176]().

This behavior is encapsulated in the `useThreadViewportAutoScroll` hook used inside `ThreadPrimitiveViewportScrollable` [packages/react/src/primitives/thread/ThreadViewport.tsx:164-169](), which manages scroll event listeners, conditionally sets scroll position, and coordinates with thread state.

---

# Summary

The Thread Display Components provide a rich, robust foundation for displaying chat threads inside assistant-ui:

| Component                  | Description                                           | File / Lines                          |
|----------------------------|-------------------------------------------------------|-------------------------------------|
| `ThreadPrimitive.Root`     | Root container for the thread                         | [packages/ui/src/components/assistant-ui/thread.tsx:146-198]() |
| `ThreadPrimitive.Viewport` | Scrollable viewport with auto-scroll and scroll anchor support | [packages/react/src/primitives/thread/ThreadViewport.tsx:29-222]()|
| `ThreadPrimitive.Messages` | Iterates and renders all messages in the thread      | [packages/react/src/primitives/thread/ThreadMessages.tsx:3-8]()  |
| `ThreadPrimitive.ScrollToBottom` | Button to scroll viewport to latest message      | [packages/ui/src/components/assistant-ui/thread.tsx:213-225]()  |
| `ThreadPrimitive.Suggestions` | Render prompt suggestion buttons when composer is empty | [packages/ui/src/components/assistant-ui/thread.tsx:237-245]()  |

---

# Cross-Platform Support (React Native)

The `@assistant-ui/react-native` package provides specialized primitives for mobile environments, using `FlatList` for efficient message rendering.

### Native Thread Component Map
```mermaid
graph LR
    subgraph "React Native Space"
        RN_TMessages["ThreadMessages (FlatList)"]
        RN_AutoScroll["useThreadMessagesFlatListAutoScroll"]
    end

    subgraph "Core Store Space"
        Core_MProvider["MessageByIndexProvider"]
        Core_AuiState["useAuiState"]
    end

    RN_TMessages --> RN_AutoScroll
    RN_TMessages --> Core_MProvider
    RN_TMessages --- Core_AuiState
```

Features implemented:
- **FlatList Integration**: Uses React Native's `FlatList` for high-performance scrolling of large threads [packages/react-native/src/primitives/thread/ThreadMessages.tsx:61-70]().
- **Native Auto-Scroll**: Custom logic to maintain scroll position at the bottom using `onContentSizeChange` and `onLayout` [packages/react-native/src/primitives/thread/ThreadMessages.tsx:206-237]().
- **Dynamic Component Selection**: Selects message or edit composer components based on the message role and editing state [packages/react-native/src/primitives/thread/ThreadMessages.tsx:78-129]().

**Sources:** [packages/react-native/src/primitives/thread/ThreadMessages.tsx:1-237]()

---

# Page: Message Display Components

# Message Display Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/docs/samples/chain-of-thought-primitive.tsx](apps/docs/components/docs/samples/chain-of-thought-primitive.tsx)
- [apps/docs/components/docs/samples/tool-fallback.tsx](apps/docs/components/docs/samples/tool-fallback.tsx)
- [apps/docs/components/tool-ui/notepad.tsx](apps/docs/components/tool-ui/notepad.tsx)
- [apps/docs/components/xulux/chat/XuluxToolCall.tsx](apps/docs/components/xulux/chat/XuluxToolCall.tsx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/message-part.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/message-part.mdx)
- [apps/docs/content/docs/guides/chain-of-thought.mdx](apps/docs/content/docs/guides/chain-of-thought.mdx)
- [apps/docs/content/docs/primitives/chain-of-thought.mdx](apps/docs/content/docs/primitives/chain-of-thought.mdx)
- [apps/docs/content/docs/primitives/message.mdx](apps/docs/content/docs/primitives/message.mdx)
- [apps/docs/content/docs/ui/part-grouping.mdx](apps/docs/content/docs/ui/part-grouping.mdx)
- [apps/docs/content/docs/ui/reasoning.mdx](apps/docs/content/docs/ui/reasoning.mdx)
- [apps/docs/content/docs/ui/tool-fallback.mdx](apps/docs/content/docs/ui/tool-fallback.mdx)
- [apps/docs/content/docs/ui/tool-group.mdx](apps/docs/content/docs/ui/tool-group.mdx)
- [apps/docs/contexts/DocsRuntimeProvider.tsx](apps/docs/contexts/DocsRuntimeProvider.tsx)
- [apps/docs/lib/docs-toolkit.tsx](apps/docs/lib/docs-toolkit.tsx)
- [apps/docs/lib/tool-trace.tsx](apps/docs/lib/tool-trace.tsx)
- [examples/with-chain-of-thought/app/MyThread.tsx](examples/with-chain-of-thought/app/MyThread.tsx)
- [examples/with-generative-ui/components/assistant-message-gui.tsx](examples/with-generative-ui/components/assistant-message-gui.tsx)
- [packages/core/src/react/primitives/message/MessageGroupedParts.tsx](packages/core/src/react/primitives/message/MessageGroupedParts.tsx)
- [packages/core/src/react/primitives/message/MessageParts.tsx](packages/core/src/react/primitives/message/MessageParts.tsx)
- [packages/core/src/react/types/scopes/tools.ts](packages/core/src/react/types/scopes/tools.ts)
- [packages/core/src/react/utils/groupParts.ts](packages/core/src/react/utils/groupParts.ts)
- [packages/core/src/tests/groupParts.test.ts](packages/core/src/tests/groupParts.test.ts)
- [packages/react/src/primitives/composer/ComposerAttachments.tsx](packages/react/src/primitives/composer/ComposerAttachments.tsx)
- [packages/react/src/primitives/message/MessageAttachments.tsx](packages/react/src/primitives/message/MessageAttachments.tsx)
- [packages/react/src/primitives/message/MessageParts.tsx](packages/react/src/primitives/message/MessageParts.tsx)
- [packages/react/src/primitives/message/MessagePartsGrouped.tsx](packages/react/src/primitives/message/MessagePartsGrouped.tsx)
- [packages/react/src/primitives/threadList/ThreadListItems.tsx](packages/react/src/primitives/threadList/ThreadListItems.tsx)
- [packages/ui/src/components/assistant-ui/reasoning.tsx](packages/ui/src/components/assistant-ui/reasoning.tsx)
- [packages/ui/src/components/assistant-ui/tool-fallback.tsx](packages/ui/src/components/assistant-ui/tool-fallback.tsx)
- [packages/ui/src/components/assistant-ui/tool-group.tsx](packages/ui/src/components/assistant-ui/tool-group.tsx)
- [templates/minimal/components/assistant-ui/tool-fallback.tsx](templates/minimal/components/assistant-ui/tool-fallback.tsx)

</details>



## Purpose and Scope

This document covers the `MessagePrimitive` components responsible for rendering individual messages within the assistant-ui. These primitives provide the foundation for displaying message content (text, tool calls, reasoning, data), attachments, and interactive elements. Message display components handle message-level visibility logic, part grouping (including adjacent grouping and `parentId` grouping), and in-progress streaming indicators.

For information about the overall thread container, see [Thread Display Components](5.2). For action bars, see [Action Bars and Toolbars](5.5).

---

## Message Component Architecture

The message display system follows a primitive-based architecture where messages are rendered as units that manage their own content parts and metadata.

### Component Hierarchy and Data Flow

The following diagram bridges the "Natural Language Space" (User/Assistant messages) to the "Code Entity Space" (Primitives and Store).

```mermaid
graph TB
    subgraph "Thread Container"
        ThreadMessages["ThreadPrimitive.Messages"]
        MessageByIndex["ThreadPrimitive.MessageByIndex"]
    end

    subgraph "Message Entity Space"
        MessageRoot["MessagePrimitive.Root"]
        MessageParts["MessagePrimitive.Parts"]
        GroupedParts["MessagePrimitive.GroupedParts"]
        Unstable_PartsGrouped["MessagePrimitive.Unstable_PartsGrouped"]
        MessagePartText["MessagePartPrimitive.Text"]
        MessagePartInProgress["MessagePartPrimitive.InProgress"]
    end

    subgraph "State & Context"
        AuiStore["@assistant-ui/store (useAuiState)"]
        PartByIndexProvider["PartByIndexProvider"]
        TextMessagePartProvider["TextMessagePartProvider"]
    end

    ThreadMessages -->|"maps over"| MessageByIndex [packages/ui/src/components/assistant-ui/thread.tsx:146-148]()
    MessageByIndex --> MessageRoot [packages/ui/src/components/assistant-ui/thread.tsx:226-226]()
    MessageRoot --> MessageParts [packages/react/src/primitives/message/MessageParts.tsx:34-36]()
    MessageRoot --> GroupedParts [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:164-185]()
    MessageRoot --> Unstable_PartsGrouped [packages/react/src/primitives/message/MessagePartsGrouped.tsx:87-132]()
    
    MessageParts -->|"renders"| MessagePartText [packages/react/src/primitives/message/MessageParts.tsx:16-18]()
    MessagePartText -->|"wraps"| MessagePartInProgress [packages/react/src/primitives/message/MessageParts.tsx:19-21]()
    
    Unstable_PartsGrouped -->|"provides"| PartByIndexProvider [packages/react/src/primitives/message/MessagePartsGrouped.tsx:11-11]()
    Unstable_PartsGrouped -->|"provides"| TextMessagePartProvider [packages/react/src/primitives/message/MessagePartsGrouped.tsx:12-12]()
    
    GroupedParts -.->|"selects s.message.parts"| AuiStore [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:4-4]()

    style MessageRoot stroke-width:2px
    style AuiStore stroke-dasharray: 5 5
```

**Sources:** [packages/core/src/react/primitives/message/MessageParts.tsx:1-155](), [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:1-185](), [packages/react/src/primitives/message/MessageParts.tsx:1-81](), [packages/ui/src/components/assistant-ui/thread.tsx:146-148](), [packages/ui/src/components/assistant-ui/thread.tsx:226-226](), [packages/react/src/primitives/message/MessagePartsGrouped.tsx:11-12](), [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:4-4]()

---

## Message Content Rendering

Message content is composed of "parts" (text, images, tool calls, reasoning, data, audio). These are managed via `MessagePrimitive.Parts` and advanced grouping primitives.

### MessagePrimitive.Parts

`MessagePrimitive.Parts` renders the content array of a message. On the web, it includes default styling for text and in-progress indicators.

| Feature | Implementation Detail |
|:---|:---|
| **Text Rendering** | Uses `MessagePartPrimitiveText` with `whiteSpace: "pre-line"`. [packages/react/src/primitives/message/MessageParts.tsx:17-18]() |
| **Streaming Indicator** | Appends a `●` symbol via `MessagePartPrimitiveInProgress` when a text part is active. [packages/react/src/primitives/message/MessageParts.tsx:19-21]() |
| **Component Overrides** | Accepts a `components` prop to override `Text`, `Image`, `Reasoning`, `Source`, `File`, `data`, etc. [packages/react/src/primitives/message/MessageParts.tsx:43-71]() |
| **Generative UI** | Supports `generativeUI` component registry for same-realm rendering of agent JSON specs via `GenerativeUIRender`. [packages/core/src/react/primitives/message/MessageParts.tsx:35-40]() |

**Sources:** [packages/react/src/primitives/message/MessageParts.tsx:14-25](), [packages/react/src/primitives/message/MessageParts.tsx:43-71](), [packages/core/src/react/primitives/message/MessageParts.tsx:35-40]()

---

## Message Part Grouping

The library provides multiple grouping mechanisms to organize complex message content like reasoning steps and parallel tool calls.

### Adjacent Grouping (MessagePrimitive.GroupedParts)

`MessagePrimitive.GroupedParts` is the recommended approach for grouping consecutive parts of the same type (e.g., multiple reasoning parts or tool calls).

- **`groupBy` Function**: Receives each part and returns a group-key path (e.g., `["group-reasoning"]`). Adjacent parts sharing a prefix coalesce into the same group. [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:108-111]()
- **Synthetic Groups**: Group keys must start with `group-` so your render function can distinguish synthetic group nodes from real part types. [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:84-86]()
- **Indicator Mode**: Emits a synthetic `IndicatorPart` (type: `"indicator"`) while the message is running. Modes include `"never"`, `"empty"`, `"no-text"`, and `"always"`. [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:59-59]()
- **Render Logic**: The `renderNode` function handles recursive rendering. Leaf parts receive an `EnrichedPartState` (including `toolUI`, `addResult`, etc.). [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:178-183]()

**Sources:** [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:20-136](), [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:138-162](), [apps/docs/content/docs/primitives/message.mdx:111-113]()

### Grouping Logic and Trees

Grouping is implemented by building a structural tree of nodes where parts are leaves and groups are internal nodes.

```mermaid
graph TD
    subgraph "GroupNode Structure"
        Root["GroupNode (root)"]
        G1["GroupNode (type: 'group-thought')"]
        G2["GroupNode (type: 'group-tool')"]
        P1["PartNode (index: 0)"]
        P2["PartNode (index: 1)"]
        P3["PartNode (index: 2)"]
    end

    Root --> G1
    Root --> P3
    G1 --> G2
    G1 --> P1
    G2 --> P2

    style Root stroke-dasharray: 5 5
```

**Sources:** [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:178-183](), [packages/core/src/react/primitives/message/MessageParts.tsx:112-171]()

### Parent ID Grouping

For content that shares the same parent relationship (e.g., tool calls initiated by a specific sub-process), grouping can be performed using `parentId`.

- **Implementation**: `groupMessagePartsByParentId` maps parts sharing a `parentId` into the same `MessagePartGroup`. Parts without a `parentId` are assigned unique IDs to maintain chronological order. [packages/react/src/primitives/message/MessagePartsGrouped.tsx:43-72]()
- **Unstable Primitive**: `MessagePrimitive.Unstable_PartsGrouped` uses a `groupingFunction` to return an array of `MessagePartGroup` objects. It provides `PartByIndexProvider` for children. [packages/react/src/primitives/message/MessagePartsGrouped.tsx:87-132]()
- **Tool Name Grouping**: Developers can also group by `toolName` or other metadata by providing a custom `GroupingFunction`. [packages/react/src/primitives/message/MessagePartsGrouped.tsx:112-129]()

**Sources:** [packages/react/src/primitives/message/MessagePartsGrouped.tsx:43-132]()

---

## Specialized Content Primitives

### Reasoning Components
The `Reasoning` system provides a collapsible UI for AI thinking steps, typically used with `GroupedParts`.

- **`ReasoningRoot`**: A collapsible container that manages open/closed state via `Collapsible`. It handles auto-opening during streaming via the `streaming` prop, which pins a live preview to the bottom. [packages/ui/src/components/assistant-ui/reasoning.tsx:66-132]()
- **`ReasoningTrigger`**: A button that toggles visibility, displaying a `BrainIcon` and an optional duration shimmer when `active={true}`. [packages/ui/src/components/assistant-ui/reasoning.tsx:172-223]()
- **`ReasoningContent`**: Animated wrapper for the content that uses `animate-collapsible-down` and `animate-collapsible-up`. [packages/ui/src/components/assistant-ui/reasoning.tsx:225-245]()
- **`ReasoningText`**: A container for the reasoning text that applies slide-in and fade-in animations to the children. [packages/ui/src/components/assistant-ui/reasoning.tsx:247-268]()

**Sources:** [packages/ui/src/components/assistant-ui/reasoning.tsx:66-268](), [apps/docs/content/docs/ui/reasoning.mdx:27-84]()

### Tool and Data Rendering
Tool calls and data parts resolve through a priority pipeline:
1. **Toolkit Registry**: Tools registered via `defineToolkit` and `Tools({ toolkit })`. [apps/docs/lib/docs-toolkit.tsx:170-222](), [apps/docs/contexts/DocsRuntimeProvider.tsx:59-60]()
2. **Tool Fallback**: A default UI (`ToolFallbackRoot`, `ToolFallbackTrigger`, `ToolFallbackContent`) used when no specific tool UI is registered. It includes `useToolCallElapsed` for duration tracking. [packages/ui/src/components/assistant-ui/tool-fallback.tsx:41-194]()
3. **Data Renderers**: Configuration for rendering `data` parts by `name` or using a `Fallback`. [packages/core/src/react/primitives/message/MessageParts.tsx:199-204]()

**Sources:** [apps/docs/lib/docs-toolkit.tsx:170-222](), [packages/ui/src/components/assistant-ui/tool-fallback.tsx:41-194](), [packages/core/src/react/primitives/message/MessageParts.tsx:199-204]()

---

## Summary Table of Message Primitives

| Component | Purpose | Source |
|:---|:---|:---|
| `MessagePrimitive.Root` | Main container for a single message; tracks hover state and provides context. | [packages/ui/src/components/assistant-ui/thread.tsx:226-226]() |
| `MessagePrimitive.Parts` | Iterates over content parts and renders them using default or custom components. | [packages/react/src/primitives/message/MessageParts.tsx:34-34]() |
| `MessagePrimitive.GroupedParts` | Advanced grouping of adjacent parts based on custom prefixes (e.g., `group-reasoning`). | [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:78-135]() |
| `MessagePartPrimitive.InProgress` | Renders a streaming indicator (e.g., `●`) while a part is active. | [packages/react/src/primitives/message/MessageParts.tsx:19-21]() |
| `MessagePartPrimitive.Text` | Headless primitive that renders the text content of a message part. | [packages/react/src/primitives/message/MessageParts.tsx:16-18]() |
| `MessagePrimitive.Unstable_PartsGrouped` | Groups message parts based on a `groupingFunction` (default is `parentId`). | [packages/react/src/primitives/message/MessagePartsGrouped.tsx:87-132]() |

**Sources:** [packages/react/src/primitives/message/MessageParts.tsx:1-81](), [packages/core/src/react/primitives/message/MessageGroupedParts.tsx:20-136](), [packages/ui/src/components/assistant-ui/thread.tsx:226-226](), [packages/react/src/primitives/message/MessagePartsGrouped.tsx:87-132]()

---

# Page: Composer and Input Components

# Composer and Input Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/docs/samples/composer-trigger-popover.tsx](apps/docs/components/docs/samples/composer-trigger-popover.tsx)
- [apps/docs/components/docs/samples/directive-text.tsx](apps/docs/components/docs/samples/directive-text.tsx)
- [apps/docs/content/docs/(reference)/api-reference/model-context/context.mdx](apps/docs/content/docs/(reference)/api-reference/model-context/context.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/attachment.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/attachment.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/composer.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/composer.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/error.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/error.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/message.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/message.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/thread.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/thread.mdx)
- [apps/docs/content/docs/(reference)/api-reference/tools/rendering.mdx](apps/docs/content/docs/(reference)/api-reference/tools/rendering.mdx)
- [apps/docs/content/docs/guides/mentions.mdx](apps/docs/content/docs/guides/mentions.mdx)
- [apps/docs/content/docs/primitives/composer.mdx](apps/docs/content/docs/primitives/composer.mdx)
- [apps/docs/content/docs/ui/composer-trigger-popover.mdx](apps/docs/content/docs/ui/composer-trigger-popover.mdx)
- [apps/docs/content/docs/ui/directive-text.mdx](apps/docs/content/docs/ui/directive-text.mdx)
- [packages/core/src/adapters/trigger.ts](packages/core/src/adapters/trigger.ts)
- [packages/core/src/types/trigger.ts](packages/core/src/types/trigger.ts)
- [packages/react/src/primitives/composer/ComposerAttachmentDropzone.test.tsx](packages/react/src/primitives/composer/ComposerAttachmentDropzone.test.tsx)
- [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx](packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx)
- [packages/react/src/primitives/composer/ComposerInput.test.tsx](packages/react/src/primitives/composer/ComposerInput.test.tsx)
- [packages/react/src/primitives/composer/ComposerInput.tsx](packages/react/src/primitives/composer/ComposerInput.tsx)
- [packages/react/src/primitives/composer/ComposerInputPluginContext.tsx](packages/react/src/primitives/composer/ComposerInputPluginContext.tsx)
- [packages/react/src/primitives/composer/trigger/TriggerPopover.tsx](packages/react/src/primitives/composer/trigger/TriggerPopover.tsx)
- [packages/react/src/primitives/composer/trigger/TriggerPopoverCategories.tsx](packages/react/src/primitives/composer/trigger/TriggerPopoverCategories.tsx)
- [packages/react/src/primitives/composer/trigger/TriggerPopoverItems.tsx](packages/react/src/primitives/composer/trigger/TriggerPopoverItems.tsx)
- [packages/react/src/primitives/composer/trigger/TriggerPopoverResource.ts](packages/react/src/primitives/composer/trigger/TriggerPopoverResource.ts)
- [packages/react/src/primitives/composer/trigger/TriggerPopoverRootContext.test.tsx](packages/react/src/primitives/composer/trigger/TriggerPopoverRootContext.test.tsx)
- [packages/react/src/primitives/composer/trigger/TriggerPopoverRootContext.tsx](packages/react/src/primitives/composer/trigger/TriggerPopoverRootContext.tsx)
- [packages/react/src/primitives/composer/trigger/triggerKeyboardResource.test.ts](packages/react/src/primitives/composer/trigger/triggerKeyboardResource.test.ts)
- [packages/react/src/primitives/composer/trigger/triggerKeyboardResource.ts](packages/react/src/primitives/composer/trigger/triggerKeyboardResource.ts)
- [packages/react/src/unstable/useLiveCompletionAdapter.test.tsx](packages/react/src/unstable/useLiveCompletionAdapter.test.tsx)
- [packages/react/src/unstable/useLiveCompletionAdapter.ts](packages/react/src/unstable/useLiveCompletionAdapter.ts)
- [packages/react/src/unstable/useMentionAdapter.ts](packages/react/src/unstable/useMentionAdapter.ts)
- [packages/ui/src/components/assistant-ui/composer-trigger-popover.tsx](packages/ui/src/components/assistant-ui/composer-trigger-popover.tsx)
- [packages/ui/src/components/assistant-ui/directive-text.tsx](packages/ui/src/components/assistant-ui/directive-text.tsx)

</details>



This page documents the composer primitives that enable users to input and submit messages. These components provide a form-based interface with text input, keyboard shortcuts, attachment handling, and intelligent focus management. The composer system integrates with the runtime via the `ComposerRuntime` interface to manage message composition and submission.

For information about the overall primitive architecture pattern, see [Primitive Component Architecture](5.1). For action bars and toolbars that complement the composer, see [Action Bars and Toolbars](5.5).

## Architecture Overview

The composer primitive system is composed of the following key components:

- `ComposerPrimitive.Root`: The root form wrapper that manages message submission and click-to-focus behavior.
- `ComposerPrimitive.Input`: The main text input area supporting autosizing, keyboard handling, and attachment pasting.
- `ComposerPrimitive.Attachments`: UI and state management for composer attachments (files, images).
- `ComposerPrimitive.Send` and `ComposerPrimitive.Cancel`: UI controls to send or cancel message drafts.
- `ComposerPrimitive.AttachmentDropzone`: An optional drag-and-drop target to add attachments.

These components connect closely to the core composer runtime state via `useAuiState` and `useAui()`, and operate under the `BaseComposerRuntimeCore` API to set text, add attachments, send messages, and cancel composing.

**Title: Composer Component Architecture**
```mermaid
graph TB
    Root["ComposerPrimitive.Root<br/>(ComposerRoot.tsx)"]
    Input["ComposerPrimitive.Input<br/>(ComposerInput.tsx)"]
    Attachments["ComposerPrimitive.Attachments<br/>(composer.mdx)"]
    Send["ComposerPrimitive.Send<br/>(ComposerSend.tsx)"]
    Dropzone["ComposerPrimitive.AttachmentDropzone<br/>(ComposerAttachmentDropzone.tsx)"]
    
    subgraph "State Integration"
        AuiState["useAuiState()<br/>composer.text, isEditing"]
        ComposerRuntime["BaseComposerRuntimeCore<br/>setText(), send(), addAttachment()"]
    end
    
    subgraph "Focus Management"
        RunStart["unstable_focusOnRunStart"]
        ScrollBottom["unstable_focusOnScrollToBottom"]
        ThreadSwitch["unstable_focusOnThreadSwitched"]
        Focus["Auto-focus Logic"]
    end
    
    subgraph "Keyboard Handling"
        EnterKey["Enter Key<br/>(submitMode=enter)"]
        CtrlEnter["Ctrl/Cmd+Enter<br/>(submitMode=ctrlEnter)"]
        EscKey["Escape Key<br/>(cancelOnEscape)"]
        PluginKey["Plugin Key<br/>(Mention/Slash)"]
    end
    
    Root --> Input
    Root --> Attachments
    Root --> Send
    Root --> Dropzone
    
    Input --> AuiState
    Input --> ComposerRuntime
    Input --> Focus
    Input --> EnterKey
    Input --> CtrlEnter
    Input --> EscKey
    Input --> PluginKey
```
Sources: [packages/react/src/primitives/composer/ComposerInput.tsx:148-174](), [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:17-117](), [apps/docs/content/docs/primitives/composer.mdx:155-166]()

---

## ComposerPrimitive.Root

`ComposerPrimitive.Root` is the root form container for message composition. It wraps child components including input and attachments in a `<form>` element and manages submission, focus, and compact mode.

Key features:
- Submits messages when the form is submitted (e.g., via Enter or the Send button).
- Prevents native form submission and delegates sending to the composer core.
- **Click-to-focus**: Clicking blank form space focuses the first input element inside (`textarea` or `[contenteditable]`), but interactive children don't propagate this.
- **Compact Mode**: When the `compact` prop is enabled and specific state conditions hold (no attachments, no quote, no queue, no dictation, and single-line text), it adds a `data-compact` attribute for styling [apps/docs/content/docs/primitives/composer.mdx:168-180]().

**Title: Form Submission Logic**
```mermaid
sequenceDiagram
    participant User
    participant Form as ComposerPrimitive.Root
    participant Handler as handleSubmit
    participant Hook as useComposerSend
    participant Runtime as BaseComposerRuntimeCore
    
    User->>Form: Submit form<br/>(Enter key or button click)
    Form->>Handler: onSubmit event
    Handler->>Handler: e.preventDefault()
    Handler->>Hook: send()
    Hook->>Runtime: handleSend()
```
Sources: [apps/docs/content/docs/primitives/composer.mdx:157-180](), [packages/react/src/primitives/composer/ComposerInput.tsx:242-255]()

---

## ComposerPrimitive.Input

`ComposerPrimitive.Input` is a versatile text input component for composing messages. It builds upon `react-textarea-autosize` to provide automatic resizing of the textarea based on content [packages/react/src/primitives/composer/ComposerInput.tsx:18-21](), [packages/react/src/primitives/composer/ComposerInput.tsx:114-119]().

### Key Features
- Supports keyboard shortcuts for submission and newline insertion, controlled by the `submitMode` prop [packages/react/src/primitives/composer/ComposerInput.tsx:85-109]().
- Handles paste events with file support, allowing files to be automatically added as attachments [packages/react/src/primitives/composer/ComposerInput.tsx:169]().
- Supports cancellation of message composition on Escape key press [packages/react/src/primitives/composer/ComposerInput.tsx:198-212]().
- Implements auto-focus behaviors triggered on run start, scroll-to-bottom events, and thread switches [packages/react/src/primitives/composer/ComposerInput.tsx:55-69]().
- Integrates with a plugin registry to support mention, slash command, and other compositional extensions [packages/react/src/primitives/composer/ComposerInput.tsx:206-210]().

### Props and Configuration

| Prop | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `submitMode` | `"enter" \| "ctrlEnter" \| "none"` | `"enter"` | Controls Enter key behavior [packages/react/src/primitives/composer/ComposerInput.tsx:87-94](). |
| `cancelOnEscape` | `boolean` | `true` | Whether Escape key cancels composition [packages/react/src/primitives/composer/ComposerInput.tsx:54](). |
| `unstable_focusOnRunStart` | `boolean` | `true` | Auto-focus on new execute run [packages/react/src/primitives/composer/ComposerInput.tsx:59](). |
| `unstable_insertNewlineOnTouchEnter` | `boolean` | `false` | Enter inserts newline on touch devices [packages/react/src/primitives/composer/ComposerInput.tsx:77](). |
| `addAttachmentOnPaste` | `boolean` | `true` | Automatically add pasted files [packages/react/src/primitives/composer/ComposerInput.tsx:82](). |

Sources: [packages/react/src/primitives/composer/ComposerInput.tsx:40-111]()

---

## Mention and Trigger Popover System

Composer includes a system for character-triggered popovers (e.g., `@` for mentions, `/` for slash commands) [apps/docs/content/docs/primitives/composer.mdx:114-116]().

### Trigger Popover Architecture
The system relies on an adapter-based pattern to fetch and display items:
1.  **Trigger Detection**: The input watches for a trigger character (e.g., `@`) [apps/docs/content/docs/guides/mentions.mdx:18]().
2.  **Adapter**: A `Unstable_TriggerAdapter` provides categories and items synchronously [apps/docs/content/docs/guides/mentions.mdx:34-36]().
3.  **Live Completion**: For async sources, `unstable_useLiveCompletionAdapter` provides debouncing and stale-request cancellation [packages/react/src/unstable/useLiveCompletionAdapter.ts:64-67]().

**Title: Trigger Popover Data Flow**
```mermaid
graph LR
    Input["ComposerPrimitive.Input"] -->|Detect '@'| Root["TriggerPopoverRoot"]
    Root -->|Query| Adapter["Unstable_TriggerAdapter"]
    Adapter -->|Items| Popover["TriggerPopoverItems"]
    Popover -->|Select| Directive["TriggerPopover.Directive"]
    Directive -->|Insert| Input
```
Sources: [apps/docs/content/docs/guides/mentions.mdx:11-22](), [packages/react/src/unstable/useLiveCompletionAdapter.ts:170-191]()

### Keyboard Navigation
The `TriggerKeyboardResource` handles specialized keyboard interactions when a popover is open:
- **ArrowDown/Up**: Moves highlight through the `navigableList` [packages/react/src/primitives/composer/trigger/triggerKeyboardResource.test.ts:107-147]().
- **Tab/Enter**: Selects the highlighted item [packages/react/src/primitives/composer/trigger/triggerKeyboardResource.test.ts:49-59](), [packages/react/src/primitives/composer/trigger/triggerKeyboardResource.test.ts:160-169]().
- **Backspace**: Drills back to category view if the query is empty [packages/react/src/primitives/composer/trigger/triggerKeyboardResource.test.ts:193-205]().

---

## Attachment Handling

Attachments are managed via `ComposerPrimitive.Attachments` and `AttachmentPrimitive`.

### Dropzone and Paste Logic
The `ComposerPrimitive.AttachmentDropzone` handles file drag-and-drop events. It claims file drags via `preventDefault` to prevent browser navigation [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:35-47]().
- When files are dropped, it calls `aui.composer.addAttachment(file)` for each file [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:76-94]().
- It tracks dragging state via `isDragging` to apply `data-dragging="true"` for CSS styling [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:30](), [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:100]().

**Title: Attachment Interaction**
```mermaid
graph TD
    Dropzone["ComposerPrimitive.AttachmentDropzone"]
    Input["ComposerPrimitive.Input"]
    Core["Composer Runtime"]
    UI["AttachmentUI"]

    Dropzone -- "onDrop (Files)" --> Core
    Input -- "onPaste (Files)" --> Core
    Core -- "Update State" --> UI
    UI -- "AttachmentPrimitive.Remove" --> Core
```
Sources: [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:76-97](), [packages/react/src/primitives/composer/ComposerAttachmentDropzone.test.tsx:77-105]()

---

## Lexical Integration

For rich-text editing requirements, `@assistant-ui/react-lexical` provides a Lexical-based composer integration [packages/react-lexical/package.json:2-9](). This allows for more complex input scenarios like inline chip rendering for mentions and advanced text formatting while remaining compatible with the `ComposerRuntime` state.

---

## Summary Diagram: From Natural Language Features to Code Entities

```mermaid
graph TD
  UserInput["User Input"]
  KeyboardHandling["Keyboard Handling"]
  AttachmentHandling["Attachment Handling"]
  MentionTrigger["Mention/Trigger Popover System"]
  RichText["Rich Text (Lexical)"]

  UserInput --> KeyboardHandling
  UserInput --> AttachmentHandling
  UserInput --> MentionTrigger
  UserInput --> RichText

  subgraph ComposerPrimitive Components
    Root[ComposerPrimitive.Root<br/>(ComposerRoot.tsx)]
    Input[ComposerPrimitive.Input<br/>(ComposerInput.tsx)]
    AttachDropzone[ComposerPrimitive.AttachmentDropzone<br/>(ComposerAttachmentDropzone.tsx)]
    Lexical[Composer (Lexical)<br/>(@assistant-ui/react-lexical)]
  end

  subgraph State Management
    AuiStore[useAui / useAuiState<br/>(@assistant-ui/store)]
    ComposerRuntime[ComposerRuntime API<br/>setText, addAttachment, send]
  end

  UserInput -->|Triggers| Root
  Root --> Input
  Root --> AttachDropzone
  Root --> Lexical

  Input -->|setText/send| AuiStore
  AuiStore --> ComposerRuntime
  AttachDropzone -->|addAttachment| ComposerRuntime
```
Sources: [packages/react/src/primitives/composer/ComposerInput.tsx:148-174](), [packages/react/src/primitives/composer/ComposerAttachmentDropzone.tsx:26-29](), [packages/react-lexical/package.json:1-9]()

---

# Page: Action Bars and Toolbars

# Action Bars and Toolbars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/handle-markdown-export-errors.md](.changeset/handle-markdown-export-errors.md)
- [.changeset/thread-root-escape-jsdoc.md](.changeset/thread-root-escape-jsdoc.md)
- [apps/docs/content/docs/ui/file.mdx](apps/docs/content/docs/ui/file.mdx)
- [apps/docs/content/docs/ui/image.mdx](apps/docs/content/docs/ui/image.mdx)
- [packages/react-devtools/src/views/attachments/formatBytes.ts](packages/react-devtools/src/views/attachments/formatBytes.ts)
- [packages/react-devtools/src/views/attachments/parseAttachment.test.ts](packages/react-devtools/src/views/attachments/parseAttachment.test.ts)
- [packages/react-devtools/src/views/attachments/parseAttachment.ts](packages/react-devtools/src/views/attachments/parseAttachment.ts)
- [packages/react-devtools/src/views/message/parse.test.ts](packages/react-devtools/src/views/message/parse.test.ts)
- [packages/react-devtools/src/views/message/parse.ts](packages/react-devtools/src/views/message/parse.ts)
- [packages/react/src/primitives/actionBar/ActionBarCopy.tsx](packages/react/src/primitives/actionBar/ActionBarCopy.tsx)
- [packages/react/src/primitives/actionBar/ActionBarExportMarkdown.test.tsx](packages/react/src/primitives/actionBar/ActionBarExportMarkdown.test.tsx)
- [packages/react/src/primitives/actionBar/ActionBarExportMarkdown.tsx](packages/react/src/primitives/actionBar/ActionBarExportMarkdown.tsx)
- [packages/react/src/primitives/actionBar/ActionBarStopSpeaking.tsx](packages/react/src/primitives/actionBar/ActionBarStopSpeaking.tsx)
- [packages/react/src/primitives/branchPicker/BranchPickerRoot.tsx](packages/react/src/primitives/branchPicker/BranchPickerRoot.tsx)
- [packages/react/src/primitives/thread/ThreadRoot.test.tsx](packages/react/src/primitives/thread/ThreadRoot.test.tsx)
- [packages/react/src/primitives/thread/ThreadRoot.tsx](packages/react/src/primitives/thread/ThreadRoot.tsx)
- [packages/react/src/utils/createActionButton.test.tsx](packages/react/src/utils/createActionButton.test.tsx)
- [packages/react/src/utils/createActionButton.tsx](packages/react/src/utils/createActionButton.tsx)
- [packages/ui/src/components/assistant-ui/file.tsx](packages/ui/src/components/assistant-ui/file.tsx)
- [packages/ui/src/components/assistant-ui/image.tsx](packages/ui/src/components/assistant-ui/image.tsx)

</details>



This document covers the action bar and toolbar primitive components in assistant-ui. These components provide contextual actions for messages and text selection, with intelligent visibility management and floating behaviors.

Action bars appear alongside messages to provide actions like copy, edit, reload, and feedback. Toolbars appear on text selection to enable quoting or other text-based actions. Both systems include sophisticated visibility logic and interaction locking to ensure smooth user experiences.

For information about message display components that contain action bars, see [Message Display Components](5.3). For pre-built action bar implementations, see [Pre-built Components and Registry](5.6).

## System Architecture

Action bars and toolbars are primitive components that provide contextual UI elements with automatic visibility management. They integrate with the state management system to respond to message state, hover events, and user interactions.

### Component Relationship Diagram

This diagram bridges the "Natural Language Space" (User Actions) to the "Code Entity Space" (Primitive Components).

Title: Interaction to Primitive Mapping
```mermaid
graph TB
    subgraph "User Interaction Space"
        HOVER["Hover over Message"]
        SELECT["Select Message Text"]
        NAV["Navigate Branches"]
        FEEDBACK["Provide Feedback"]
        COPY["Copy Message Content"]
        RELOAD["Reload Message"]
        SPEAK["Speak Message"]
        EDIT["Edit Message"]
        EXPORT["Export Markdown"]
    end
    
    subgraph "Code Entity Space: @assistant-ui/react"
        AB_ROOT["ActionBarPrimitive.Root"]
        BP_ROOT["BranchPickerPrimitive.Root"]
        AB_COPY["ActionBarPrimitive.Copy"]
        AB_SPEAK["ActionBarPrimitive.StopSpeaking"]
        AB_EXPORT["ActionBarPrimitive.ExportMarkdown"]
        
        subgraph "Logic & Context"
            FLOAT_LOGIC["useActionBarFloatStatus"]
            INT_CTX["ActionBarInteractionContext"]
            USE_COPY["useActionBarPrimitiveCopy"]
            CREATE_BTN["createActionButton"]
        end
    end
    
    subgraph "Code Entity Space: @assistant-ui/store"
        MSG_STATE["Message State"]
        AUI_STATE["useAuiState"]
    end
    
    HOVER --> AB_ROOT
    NAV --> BP_ROOT
    COPY --> AB_COPY
    SPEAK --> AB_SPEAK
    EXPORT --> AB_EXPORT
    
    AB_ROOT --> FLOAT_LOGIC
    AB_ROOT --> INT_CTX
    
    BP_ROOT --> AUI_STATE
    AUI_STATE --> MSG_STATE
    
    AB_COPY --> USE_COPY
    AB_COPY --> CREATE_BTN
```

**Sources:** [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:1-112](), [packages/react/src/primitives/branchPicker/BranchPickerRoot.tsx:1-51](), [packages/react/src/primitives/actionBar/ActionBarCopy.tsx:75-95](), [packages/react/src/primitives/actionBar/ActionBarExportMarkdown.tsx:52-73]()

---

## ActionBarPrimitive.Root

`ActionBarPrimitive.Root` is the container component for action bar elements shown adjacent to messages. It provides intelligent visibility and floating behavior driven by the message's state, hover status, and configured props [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:47-52]().

### Core Props

| Prop            | Type                                         | Default   | Description                                                                                  |
|-----------------|----------------------------------------------|-----------|----------------------------------------------------------------------------------------------|
| `hideWhenRunning` | `boolean \| undefined`                     | `false`   | Hides the action bar when the parent thread is running [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:24-27]() |
| `autohide`      | `"always" \| "not-last" \| "never"`          | `"never"` | Controls the auto-hide behavior of the action bar [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:29-35]() |
| `autohideFloat` | `"always" \| "single-branch" \| "never"`     | `"never"` | Controls floating behavior of the action bar when hidden [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:36-43]() |

### Autohide Behavior

The `autohide` prop determines the conditions under which the action bar hides [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:29-35]():

- `"never"`: The action bar is always visible.  
- `"not-last"`: Only visible on the last message in the thread.  
- `"always"`: Always hidden unless the message is hovered.

### Floating Mode

When the action bar is auto-hidden, it can optionally float as a separate UI element near the message using the `data-floating` attribute [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:102-104]():

- `"never"`: No floating. Action bar is fully hidden when autohide conditions are met.  
- `"single-branch"`: Float only for messages with a single branch (replies).  
- `"always"`: Always float when auto-hidden.

### Visibility Logic Flow

The component uses hook `useActionBarFloatStatus()` to determine display status (visible, hidden, floating) based on the current message state and props [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:90-95](). It also tracks active user interactions to lock visibility.

Title: Action Bar Visibility Logic
```mermaid
graph TD
    subgraph "ActionBarPrimitiveRoot Logic"
        START["Render Called"]
        LOCK_CHECK["interactionCount > 0?"]
        FLOAT_HOOK["useActionBarFloatStatus()"]
        STATUS_DECIDE{"Status?"}
        RETURN_NULL["Return null (hidden)"]
        RENDER_DIV["Render Primitive.div"]
    end
    
    START --> LOCK_CHECK
    LOCK_CHECK --> FLOAT_HOOK
    FLOAT_HOOK --> STATUS_DECIDE
    
    STATUS_DECIDE -- "Hidden" --> RETURN_NULL
    STATUS_DECIDE -- "Visible" --> RENDER_DIV
    STATUS_DECIDE -- "Floating" --> RENDER_DIV
```

**Sources:** [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:90-110]()

---

## Interaction Lock Mechanism

To prevent sudden hiding of the action bar during user interactions (e.g., dropdown menus), an interaction lock system is implemented via `ActionBarInteractionContext` [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:16-16]().

### Implementation Details

- `interactionCount` state variable tracks the number of active interaction locks [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:71-71]().  
- `acquireInteractionLock()` increments `interactionCount` and returns a release function to decrement it later [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:73-83]().  
- While `interactionCount > 0`, the action bar remains visible regardless of autohide settings [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:94-95]().

This pattern is used to enable subcomponents, like dropdown menus, to ensure the action bar does not disappear during interaction.

**Sources:** [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:70-95]()

---

## Specialized Actions

### Action Buttons

Action bar buttons are created using the reusable `createActionButton` utility [packages/react/src/utils/createActionButton.tsx:21-25](). This utility wraps `Primitive.button` and manages the underlying `onClick` callback binding, ensuring buttons are disabled if the hook-provided callback is null [packages/react/src/utils/createActionButton.tsx:41-49]().

### Copy Action

`ActionBarPrimitive.Copy` provides clipboard functionality. It uses `useActionBarCopy` from the core library to handle the logic [packages/react/src/primitives/actionBar/ActionBarCopy.tsx:39-47]().

- It renders with a `data-copied` attribute when `s.message.isCopied` is true in the store [packages/react/src/primitives/actionBar/ActionBarCopy.tsx:79-84]().
- It is disabled when there is no copyable content available [packages/react/src/primitives/actionBar/ActionBarCopy.tsx:87-87]().

### Export Markdown

`ActionBarPrimitive.ExportMarkdown` allows users to download message content as a `.md` file [packages/react/src/primitives/actionBar/ActionBarExportMarkdown.tsx:52-54]().

- **Logic**: It checks if the message has exportable text parts and is not currently running [packages/react/src/primitives/actionBar/ActionBarExportMarkdown.tsx:17-23]().
- **Customization**: Supports an `onExport` prop to override the default browser download behavior [packages/react/src/primitives/actionBar/ActionBarExportMarkdown.tsx:29-32]().

### Speech Controls

`ActionBarPrimitive.StopSpeaking` provides a way to interrupt active speech synthesis for a message [packages/react/src/primitives/actionBar/ActionBarStopSpeaking.tsx:20-22](). 

- Additionally, `ThreadPrimitive.Root` includes a global `Escape` key listener that calls `aui.thread.stopSpeaking()` if speech is active, even if the action bar is unmounted [packages/react/src/primitives/thread/ThreadRoot.test.tsx:103-127]().

### Branch Navigation

Branch picker components allow selecting between alternative AI response branches:

- `BranchPickerPrimitive.Root`: Container that can be hidden when only one branch exists via `hideWhenSingleBranch` [packages/react/src/primitives/branchPicker/BranchPickerRoot.tsx:40-49]().
- `BranchPickerPrimitive.Number`: Displays the current branch index using `s.message.branchNumber` from the store [packages/react/src/primitives/branchPicker/BranchPickerNumber.tsx:6-9]().  
- `BranchPickerPrimitive.Count`: Displays total available branches using `s.message.branchCount` [packages/react/src/primitives/branchPicker/BranchPickerCount.tsx:6-9]().

**Sources:** [packages/react/src/utils/createActionButton.tsx:1-56](), [packages/react/src/primitives/actionBar/ActionBarCopy.tsx:1-95](), [packages/react/src/primitives/actionBar/ActionBarExportMarkdown.tsx:1-73](), [packages/react/src/primitives/actionBar/ActionBarStopSpeaking.tsx:1-39](), [packages/react/src/primitives/branchPicker/BranchPickerRoot.tsx:1-51]()

---

## Media Action Components

While technically message parts, `File` and `Image` components include built-in action buttons for common interactions like downloading or zooming.

### File Actions
The `File` component provides a `File.Download` sub-component [packages/ui/src/components/assistant-ui/file.tsx:170-175]().
- It automatically handles base64 data URIs or external URLs [packages/ui/src/components/assistant-ui/file.tsx:187-190]().
- It renders nothing if the source type is an `id` that cannot be resolved in the browser [packages/ui/src/components/assistant-ui/file.tsx:188-189]().

### Image Actions
The `Image` component includes advanced interaction features [packages/ui/src/components/assistant-ui/image.tsx:21-24]():
- **Zoom**: `Image.Zoom` provides a medium-style overlay that expands on click and closes on `Escape` [packages/ui/src/components/assistant-ui/image.tsx:247-265]().
- **Download/Copy**: Utility functions `downloadImagePart` and `copyImagePart` handle browser-level media interactions [packages/ui/src/components/assistant-ui/image.tsx:62-98]().

**Sources:** [packages/ui/src/components/assistant-ui/file.tsx:1-265](), [packages/ui/src/components/assistant-ui/image.tsx:1-270](), [apps/docs/content/docs/ui/file.mdx:111-118]()

---

## Contextual Integration

The action bar is typically composed inside the `MessagePrimitive.Root` component, which tracks hover state on messages to control the action bar's visibility.

### Hover Tracking

`MessagePrimitive.Root` implements hover state tracking using an internal hook `useIsHoveringRef` [packages/react/src/primitives/message/MessageRoot.tsx:24-24]():

- Attaches `mouseenter` and `mouseleave` listeners to the root element [packages/react/src/primitives/message/MessageRoot.tsx:37-38]().
- Updates the message's hover state in the store via `message.setIsHovering(true | false)` [packages/react/src/primitives/message/MessageRoot.tsx:31-34]().
- This triggers re-rendering of action bars with appropriate visibility via `useActionBarFloatStatus`.

### Top Anchor Integration

When `ThreadPrimitive.Viewport` is configured with `turnAnchor="top"`, `MessagePrimitive.Root` coordinates with the viewport store to register anchors and targets [packages/react/src/primitives/message/MessageRoot.tsx:208-216]():

- The user message is registered as an anchor via `registerAnchorElement` [packages/react/src/primitives/message/MessageRoot.tsx:88-88]().
- The assistant response is registered as a target via `registerAnchorTargetElement`, including clamping logic for tall messages [packages/react/src/primitives/message/MessageRoot.tsx:109-112]().

Title: Viewport Anchoring Data Flow
```mermaid
graph LR
    subgraph "ThreadPrimitive.Viewport"
        VP_STORE["ThreadViewportStore"]
        AUTO_SCROLL["useThreadViewportAutoScroll"]
    end
    
    subgraph "MessagePrimitive.Root"
        MSG_ROOT["MessagePrimitiveRoot"]
        ANCHOR_REF["useTopAnchorUserRef"]
        TARGET_REF["useTopAnchorTargetRef"]
    end
    
    MSG_ROOT -- "registerAnchorElement" --> VP_STORE
    MSG_ROOT -- "registerAnchorTargetElement" --> VP_STORE
    VP_STORE -- "scrollTo" --> AUTO_SCROLL
```

**Sources:** [packages/react/src/primitives/message/MessageRoot.tsx:24-55](), [packages/react/src/primitives/message/MessageRoot.tsx:200-218](), [packages/react/src/primitives/thread/ThreadViewport.tsx:173-183]()

---

## Summary

Action bars and toolbars provide the interactive surface for AI messages. By using `ActionBarPrimitive.Root`, developers get sophisticated visibility logic (autohide, floating, and interaction locking) out of the box. These components integrate with the core store to provide features like branch navigation, clipboard copying, markdown export, and media interaction for a polished chat experience.

**Sources:**
- [packages/react/src/primitives/actionBar/ActionBarRoot.tsx:1-112]()
- [packages/react/src/primitives/actionBar/ActionBarCopy.tsx:1-95]()
- [packages/react/src/primitives/actionBar/ActionBarExportMarkdown.tsx:1-73]()
- [packages/react/src/primitives/branchPicker/BranchPickerRoot.tsx:1-51]()
- [packages/react/src/primitives/message/MessageRoot.tsx:178-218]()
- [packages/react/src/primitives/thread/ThreadViewport.tsx:29-88]()
- [packages/ui/src/components/assistant-ui/file.tsx:1-265]()

---

# Page: Pre-built Components and Registry

# Pre-built Components and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/docs/samples/accordion.radix.tsx](apps/docs/components/docs/samples/accordion.radix.tsx)
- [apps/docs/components/docs/samples/assistant-modal.radix.tsx](apps/docs/components/docs/samples/assistant-modal.radix.tsx)
- [apps/docs/components/docs/samples/attachment.radix.tsx](apps/docs/components/docs/samples/attachment.radix.tsx)
- [apps/docs/components/docs/samples/attachment.tsx](apps/docs/components/docs/samples/attachment.tsx)
- [apps/docs/components/docs/samples/badge.radix.tsx](apps/docs/components/docs/samples/badge.radix.tsx)
- [apps/docs/components/docs/samples/model-selector.tsx](apps/docs/components/docs/samples/model-selector.tsx)
- [apps/docs/components/examples/base.tsx](apps/docs/components/examples/base.tsx)
- [apps/docs/components/examples/clone-thread-shell.tsx](apps/docs/components/examples/clone-thread-shell.tsx)
- [apps/docs/content/docs/runtimes/eve/quickstart.mdx](apps/docs/content/docs/runtimes/eve/quickstart.mdx)
- [apps/docs/content/docs/ui/meta.json](apps/docs/content/docs/ui/meta.json)
- [apps/docs/content/docs/ui/model-selector.mdx](apps/docs/content/docs/ui/model-selector.mdx)
- [apps/docs/content/docs/ui/streamdown.mdx](apps/docs/content/docs/ui/streamdown.mdx)
- [apps/docs/lib/xulux/demo-downloads/create-demo-zip.ts](apps/docs/lib/xulux/demo-downloads/create-demo-zip.ts)
- [apps/docs/lib/xulux/demo-downloads/manifest.test.ts](apps/docs/lib/xulux/demo-downloads/manifest.test.ts)
- [apps/docs/lib/xulux/demo-downloads/manifest.ts](apps/docs/lib/xulux/demo-downloads/manifest.ts)
- [apps/docs/lib/xulux/demo-downloads/package-versions.ts](apps/docs/lib/xulux/demo-downloads/package-versions.ts)
- [apps/docs/styles/globals.css](apps/docs/styles/globals.css)
- [apps/registry/app/globals.css](apps/registry/app/globals.css)
- [apps/registry/scripts/build-registry.test.mjs](apps/registry/scripts/build-registry.test.mjs)
- [apps/registry/scripts/build-registry.ts](apps/registry/scripts/build-registry.ts)
- [apps/registry/src/registry.ts](apps/registry/src/registry.ts)
- [apps/registry/src/schema.ts](apps/registry/src/schema.ts)
- [apps/registry/templates/eve/app/page.tsx](apps/registry/templates/eve/app/page.tsx)
- [packages/react-streamdown/README.md](packages/react-streamdown/README.md)
- [packages/react-streamdown/src/__tests__/StreamdownText.test.tsx](packages/react-streamdown/src/__tests__/StreamdownText.test.tsx)
- [packages/react-streamdown/src/__tests__/StreamdownTextSanitizeFallback.test.tsx](packages/react-streamdown/src/__tests__/StreamdownTextSanitizeFallback.test.tsx)
- [packages/react-streamdown/src/__tests__/remend.test.ts](packages/react-streamdown/src/__tests__/remend.test.ts)
- [packages/react-streamdown/src/index.ts](packages/react-streamdown/src/index.ts)
- [packages/react-streamdown/src/primitives/StreamdownText.tsx](packages/react-streamdown/src/primitives/StreamdownText.tsx)
- [packages/react-streamdown/src/remend.ts](packages/react-streamdown/src/remend.ts)
- [packages/react-streamdown/src/types.ts](packages/react-streamdown/src/types.ts)
- [packages/react/src/primitives/threadListItem/ThreadListItemTitle.test.tsx](packages/react/src/primitives/threadListItem/ThreadListItemTitle.test.tsx)
- [packages/ui/src/components/assistant-ui/attachment.radix.tsx](packages/ui/src/components/assistant-ui/attachment.radix.tsx)
- [packages/ui/src/components/assistant-ui/attachment.tsx](packages/ui/src/components/assistant-ui/attachment.tsx)
- [packages/ui/src/components/assistant-ui/logos.tsx](packages/ui/src/components/assistant-ui/logos.tsx)
- [packages/ui/src/components/assistant-ui/model-selector.radix.tsx](packages/ui/src/components/assistant-ui/model-selector.radix.tsx)
- [packages/ui/src/components/assistant-ui/model-selector.tsx](packages/ui/src/components/assistant-ui/model-selector.tsx)
- [packages/ui/src/components/assistant-ui/thread-list.tsx](packages/ui/src/components/assistant-ui/thread-list.tsx)
- [packages/ui/src/components/assistant-ui/thread.tsx](packages/ui/src/components/assistant-ui/thread.tsx)
- [packages/ui/src/components/ui/base/popover.tsx](packages/ui/src/components/ui/base/popover.tsx)
- [packages/ui/src/components/ui/radix/popover.tsx](packages/ui/src/components/ui/radix/popover.tsx)
- [templates/minimal/components/assistant-ui/attachment.tsx](templates/minimal/components/assistant-ui/attachment.tsx)
- [templates/minimal/components/assistant-ui/thread.tsx](templates/minimal/components/assistant-ui/thread.tsx)

</details>



This page documents the shadcn/ui-style component registry system used to distribute pre-built UI components, the structure of registry items, and the catalog of production-ready components available in `@assistant-ui/ui`. It covers the installation method, registry build process, and describes key pre-built components such as `Thread`, `AssistantModal`, `AssistantSidebar`, and `MarkdownText`. For details on the primitive components and their composition patterns, see [Component Primitives System](). For the CLI and build system behind the registry, see [Component Registry System]().

## Overview

The **Assistant UI component registry** implements a **copy-on-install** model inspired by shadcn/ui. Instead of relying on installed npm packages, developers apply a CLI tool (`npx assistant-ui add ...`) to copy the raw source files of components, ready for customization, styling tweaks, or complete replacement. This approach offers:

- Quick adoption: instantly deploy and run production-ready UI like `<Thread />` without configuring styling or runtime integration manually.
- Full control: access component source files for modification or extension; no black-box dependencies.
- A modular ecosystem: components are organized by functionality and dependency complexity.

The hosted registry is reachable at `https://r.assistant-ui.com`, where components, their dependencies, styles, and documentation are published as JSON manifests and source files.

Sources: [apps/registry/src/registry.ts:45-153](), [apps/docs/content/docs/ui/meta.json:1-38]()

---

## Registry Distribution Architecture

The registry pipeline transforms monorepo components and styles into discrete, standalone source files plus manifest JSON metadata designed for straightforward CLI installation into consumer projects.

### Registry Distribution Pipeline

```mermaid
graph TB
    subgraph "Source: Monorepo"
        UIPkg["@assistant-ui/ui (packages/ui/)"]
        RegistryDef["registry.ts (apps/registry/src/registry.ts)"]
    end

    subgraph "Build Process (build-registry.ts)"
        BuildScript["createRegistryPayload()"]
        TransformImports["transformImports() (Converts internal imports)"]
        Validator["validateBaseVariantContent() & hygiene checks"]
    end

    subgraph "Distribution"
        RegistryJSON["registry.json (Component index)"]
        ComponentJSON["thread.json, markdown-text.json, ..."]
    end

    subgraph "Developer Project"
        CLI["assistant-ui CLI (e.g. 'npx assistant-ui add thread')"]
        ProjectFiles["components/assistant-ui/thread.tsx, ..."]
    end

    UIPkg --> RegistryDef
    RegistryDef --> BuildScript
    BuildScript --> TransformImports
    TransformImports --> RegistryJSON
    TransformImports --> ComponentJSON

    RegistryJSON --> CLI
    ComponentJSON --> CLI
    CLI --> ProjectFiles
```

**Key pipeline stages**:

1. **Registry Definition**: The `registry.ts` file declares registry items, their metadata, dependencies, and component source file locations [apps/registry/src/registry.ts:45-77]().
2. **Build Script**: `build-registry.ts` reads source files, applies transformations to imports, and validates the output under schema rules [apps/registry/scripts/build-registry.ts:1-220]().
3. **Import Transformation**: Internal monorepo import paths from `@assistant-ui/react-ui/*` are converted to project-relative aliases like `@/lib/` or `@/components/ui/` for standalone compatibility [apps/registry/scripts/build-registry.ts:66-71]().
4. **Variants and Hygiene Checks**: The pipeline supports `.radix.tsx` variants for Radix UI users [apps/registry/scripts/build-registry.ts:98-102](), while enforcing forbidden patterns like `data-[state=...]` or `asChild` usage in "base" variant files to enable a minimal, consistent base UI [apps/registry/scripts/build-registry.ts:23-28, 111-141]().
5. **JSON Manifest & Source Files**: Outputs `registry.json` (index of all items) and individual `.json` manifests per component that include inlined source and meta for the CLI to consume.
6. **CLI Installation**: Developers install components locally with `npx assistant-ui add <component-name>`, copying sources for direct use and customization.

Sources: [apps/registry/src/registry.ts:45-251](), [apps/registry/scripts/build-registry.ts:1-220](), [apps/registry/src/schema.ts:1-59]()

---

## Component Categories

The registry organizes its components into categories based on runtime dependencies and usage goals.

| Category      | Runtime Dependency         | Example Components                                            | Use Case                                    |
|---------------|----------------------------|--------------------------------------------------------------|---------------------------------------------|
| Functional    | `@assistant-ui/react`       | `thread`, `assistant-modal`, `assistant-sidebar`             | Core chat interface components              |
| Add-ons       | `@assistant-ui/react`       | `attachment`, `markdown-text`, `reasoning`, `tool-fallback`  | Extensions for message display               |
| Standalone    | None                       | `badge`, `select`, `tabs`, `accordion`                        | Generic reusable UI components               |
| Experimental | `@assistant-ui/react`       | `message-timing`, `part-grouping`                             | Early preview components with evolving API  |

Sources: [apps/docs/content/docs/ui/meta.json:8-38]()

---

## Functional Components

Functional components embody full chat surface features, combining thread displays, composers, action bars, and branch selectors.

### Thread Component

- The `thread` registry item exports a comprehensive chat interface component with message lists, composer, following suggestions, and viewport controls.
- The default exported `Thread` React component wraps `ThreadPrimitive.Root`, providing layout, theme styling, and message group rendering [packages/ui/src/components/assistant-ui/thread.tsx:146-154]().
- It accepts an optional `components` prop for overriding internal rendering slots such as `AssistantMessage`, `Welcome`, and fallback UI for tools or reasoning groups [packages/ui/src/components/assistant-ui/thread.tsx:77-87]().
- **Viewport Management**: The `ThreadPrimitive.Viewport` uses `turnAnchor="top"` and handles smooth scrolling to the bottom of the chat history [packages/ui/src/components/assistant-ui/thread.tsx:155-159]().
- **State Handling**: It uses `useAuiState` to detect if the view is a new chat [packages/ui/src/components/assistant-ui/thread.tsx:100-102]() or if history is still loading to show a `ThreadHistorySkeleton` [packages/ui/src/components/assistant-ui/thread.tsx:105-109, 111-130]().

### Other Functional Components

- **assistant-modal** and **assistant-sidebar**: These components provide chat UI as modal dialogs or resizable side panels, typically wrapping a `Thread` component for chat rendering [apps/docs/content/docs/ui/meta.json:10-11]().
- **thread-list**: Manages multiple conversation threads with date grouping (Today, Yesterday, Earlier), allowing users to switch context across chat histories [packages/ui/src/components/assistant-ui/thread-list.tsx:112-121, 126-209]().

Sources: [packages/ui/src/components/assistant-ui/thread.tsx:72-168](), [packages/ui/src/components/assistant-ui/thread-list.tsx:35-209](), [apps/docs/content/docs/ui/meta.json:9-11]()

---

## Add-on Components

These enhance message rendering or provide auxiliary UI related to chat messages.

### Markdown Text

- The `markdown-text` component renders markdown content inside chat messages. It is imported and used as the default text renderer in the pre-built `Thread` [packages/ui/src/components/assistant-ui/thread.tsx:11]().
- It supports standard markdown syntax and is typically placed within `MessagePrimitive.Parts` or `MessagePrimitive.GroupedParts`.

### Reasoning and Thinking

- The registry includes specific elements for reasoning: `reasoning-panel` provides a collapsible trace that streams reasoning steps, and `thinking-indicator` names the agent's current activity [apps/registry/src/registry.ts:120-135]().
- **Reasoning UI**: Composable pieces like `ReasoningRoot`, `ReasoningTrigger`, and `ReasoningContent` allow for collapsible "thinking" blocks that auto-open during streaming [packages/ui/src/components/assistant-ui/thread.tsx:12-18]().

### Attachments

- **attachment**: Provides UI for file and image uploads, including `ComposerAttachments` and `UserMessageAttachments` [packages/ui/src/components/assistant-ui/attachment.tsx:1-218]().
- It includes logic for object URL management via `useFileSrc` [packages/ui/src/components/assistant-ui/attachment.tsx:41-59]() and specialized previews for images using `AttachmentPreviewDialog` [packages/ui/src/components/assistant-ui/attachment.tsx:97-119]().

Sources: [apps/registry/src/registry.ts:120-135](), [packages/ui/src/components/assistant-ui/attachment.tsx:1-218](), [packages/ui/src/components/assistant-ui/thread.tsx:3-18]()

---

## Featured Component: Model Selector

`ModelSelector` is a sophisticated, composable picker that lets users switch AI models and configure "thinking" effort levels, seamlessly integrating with assistant-ui’s runtime system.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Model["AI Model"]
        Thinking["Thinking Level"]
        Search["Search/Filter"]
    end

    subgraph "Code Entity Space (model-selector.tsx)"
        MSRoot["ModelSelectorRoot"]
        MOption["ModelOption (Interface)"]
        MEffort["ModelSelectorEffortOption"]
        USEffort["useModelSelectorEfforts()"]
        ControllableState["useControllableState()"]
    end

    Model -- "configures" --> MOption
    Thinking -- "controlled by" --> USEffort
    Search -- "uses" --> MSRoot
    MSRoot -- "manages state with" --> ControllableState
    USEffort -- "provides access to" --> MEffort
```

**Implementation Highlights**:

- **Effort Levels & Sticky Selection**: Models may declare configurable reasoning efforts (`Low`, `Medium`, `High` or custom levels) [packages/ui/src/components/assistant-ui/model-selector.tsx:41-45](). The `resolveModelEffort` function maintains the current effort selection sticky across model changes [packages/ui/src/components/assistant-ui/model-selector.tsx:83-92]().
- **Controllable State Hook**: Implements `useControllableState` to support both internal and parent-controlled props for model and effort selections [packages/ui/src/components/assistant-ui/model-selector.tsx:94-120]().
- **Context Provider**: `ModelSelectorRoot` exposes a `ModelSelectorContext` with model, effort, setter methods, and UI open state for all children components [packages/ui/src/components/assistant-ui/model-selector.tsx:208-241]().
- **Backend Integration**: The selected model name and effort are typically sent in the request `config`, allowing backend routes to adapt AI provider API calls (e.g., Vercel AI SDK `reasoningEffort`) [apps/docs/content/docs/ui/model-selector.mdx:61-78]().

Sources: [packages/ui/src/components/assistant-ui/model-selector.tsx:83-241](), [apps/docs/content/docs/ui/model-selector.mdx:1-105]()

---

## Registry Item Schema

Registry entries follow a strict schema (defined in `apps/registry/src/schema.ts`) to ensure compatibility with the CLI and the shadcn/ui registry ecosystem.

```mermaid
graph LR
    subgraph "RegistryItem (schema.ts)"
        Name["name: string"]
        Type["type: registryItemTypeSchema"]
        Files["files: registryItemFileSchema[]"]
        Deps["dependencies: string[]"]
        RegDeps["registryDependencies: string[]"]
        CSS["css: Record<string, any>"]
        CSSVars["cssVars: registryItemCssVarsSchema"]
        Meta["meta: Record<string, any>"]
        Docs["docs?: string"]
    end

    subgraph "RegistryItemFile"
        Path["path: string"]
        SPath["sourcePath?: string"]
        Content["content?: string"]
        Target["target?: string"]
    end

    subgraph "RegistryItemType"
        Style["registry:style"]
        Lib["registry:lib"]
        Component["registry:component"]
        Page["registry:page"]
    end

    Files --> RegistryItemFile
    Type --> RegistryItemType
```

**Key schema details**:

- Each **RegistryItem** includes:
  - `name` (component or item id)
  - `type` (enum such as `registry:component`, `registry:style`) [apps/registry/src/schema.ts:3-15]()
  - `dependencies` and `registryDependencies` (npm or registry-based) [apps/registry/src/schema.ts:46-48]()
  - `files`: list of source files with paths, original source paths, and inlined content [apps/registry/src/schema.ts:17-23]()
  - `cssVars` and `css` objects for theming and animations [apps/registry/src/schema.ts:35-39, 56]()

- **RegistryItemFile** describes individual source files with:
  - `path`: destination path in user projects [apps/registry/src/schema.ts:18]()
  - `sourcePath`: original monorepo source location [apps/registry/src/schema.ts:19]()
  - `content`: optional embedded file content [apps/registry/src/schema.ts:20]()

Sources: [apps/registry/src/schema.ts:1-59](), [apps/registry/src/registry.ts:55-77]()

---

# Summary

The pre-built component registry in `assistant-ui` provides a flexible, copy-on-install system distributing fully styled, ready-to-use React components for AI chat UX. It offers:

- A rich catalog from core chat threads to markdown message rendering and model selection interfaces.
- A robust build and validation pipeline ensuring component integrity and hygiene.
- Flexible composability via component override props and context.
- Tight integration with runtime state and backend APIs.
- Compatibility with shadcn/ui’s component registry conventions and CLI tooling.

Developers can bootstrap complex AI chat UIs rapidly and customize deeply with source-level access.

---

# References

- Registry definitions: `apps/registry/src/registry.ts` [1-251]()
- Thread component: `packages/ui/src/components/assistant-ui/thread.tsx` [1-200]()
- Registry build pipeline: `apps/registry/scripts/build-registry.ts` [1-220]()
- Registry schema: `apps/registry/src/schema.ts` [1-61]()
- Model Selector: `packages/ui/src/components/assistant-ui/model-selector.tsx` [1-241]()
- Model Selector Docs: `apps/docs/content/docs/ui/model-selector.mdx` [1-105]()
- Attachment UI: `packages/ui/src/components/assistant-ui/attachment.tsx` [1-218]()
- UI meta overview: `apps/docs/content/docs/ui/meta.json` [1-46]()

---

# Page: Styling and Theming

# Styling and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/docs/app/(docs)/docs/layout.tsx](apps/docs/app/(docs)/docs/layout.tsx)
- [apps/docs/components/assistant-ui/markdown-text.tsx](apps/docs/components/assistant-ui/markdown-text.tsx)
- [apps/docs/components/docs/contexts/sidebar.tsx](apps/docs/components/docs/contexts/sidebar.tsx)
- [apps/docs/components/docs/fumadocs/card.tsx](apps/docs/components/docs/fumadocs/card.tsx)
- [apps/docs/components/docs/fumadocs/install/package-manager-tabs.tsx](apps/docs/components/docs/fumadocs/install/package-manager-tabs.tsx)
- [apps/docs/components/docs/layout/docs-footer.tsx](apps/docs/components/docs/layout/docs-footer.tsx)
- [apps/docs/components/docs/layout/docs-root-layout.tsx](apps/docs/components/docs/layout/docs-root-layout.tsx)
- [apps/docs/components/docs/layout/sidebar-content.tsx](apps/docs/components/docs/layout/sidebar-content.tsx)
- [apps/docs/components/docs/primitives-type-table-client.tsx](apps/docs/components/docs/primitives-type-table-client.tsx)
- [apps/docs/content/docs/(reference)/api-reference/external-store/runtime.mdx](apps/docs/content/docs/(reference)/api-reference/external-store/runtime.mdx)
- [apps/docs/content/docs/(reference)/api-reference/hooks/primitives.mdx](apps/docs/content/docs/(reference)/api-reference/hooks/primitives.mdx)
- [apps/docs/content/docs/(reference)/api-reference/tools/status.mdx](apps/docs/content/docs/(reference)/api-reference/tools/status.mdx)
- [apps/docs/content/docs/(reference)/api-reference/voice/session.mdx](apps/docs/content/docs/(reference)/api-reference/voice/session.mdx)
- [apps/docs/lib/docs-neighbours.ts](apps/docs/lib/docs-neighbours.ts)
- [apps/docs/styles/fumadocs.css](apps/docs/styles/fumadocs.css)
- [apps/docs/tsconfig.json](apps/docs/tsconfig.json)
- [packages/core/src/runtime/branch/external-thread-branch-adapter.ts](packages/core/src/runtime/branch/external-thread-branch-adapter.ts)
- [packages/ui/src/components/assistant-ui/markdown-text.tsx](packages/ui/src/components/assistant-ui/markdown-text.tsx)
- [templates/minimal/components/assistant-ui/markdown-text.tsx](templates/minimal/components/assistant-ui/markdown-text.tsx)
- [turbo.json](turbo.json)

</details>



This page documents the CSS theming system, CSS variables, dark mode support, and customization approaches in the assistant-ui codebase. It covers the technical implementation of the styling infrastructure, focusing on the `@assistant-ui/styles` package, the Tailwind CSS plugin system (including `tw-shimmer` and `tw-glass` utilities), and how these enable adaptive, performant UI theming with both Tailwind and vanilla CSS.

---

## Styling Architecture Overview

Assistant-ui uses two primary styling approaches:

1.  **Tailwind CSS + Class Variance Authority (CVA):**  
    The primary recommended approach uses Tailwind v4 utility classes combined with `cva()` functions for variant-based styling. This approach is employed by the main UI package (`@assistant-ui/ui`) whose components form the basis of the registry-distributed components.
2.  **`@assistant-ui/styles` Package:**  
    For projects not using Tailwind, this package provides a consistent theming basis while enabling customization via CSS variables and direct CSS usage.

Both approaches rely on a shared system of CSS variables (e.g., `--color-primary`, `--background`) for theme coordination and enable compatibility with shadcn/ui style tokens.

Title: Styling Architecture Data Flow
```mermaid
graph TB
    stylesPackage["@assistant-ui/styles"]
    uiPackage["@assistant-ui/ui<br/>packages/ui"]
    registry["apps/registry<br/>Component registry"]
    twShimmer["tw-shimmer<br/>Animation utilities"]
    twGlass["tw-glass<br/>Refraction utilities"]
    tailwind["tailwindcss v4"]
    cva["class-variance-authority<br/>cva()"]

    stylesPackage -->|"compiles from"| uiPackage
    registry -->|"transforms imports"| uiPackage
    uiPackage --> tailwind
    uiPackage --> cva
    uiPackage --> twShimmer
    uiPackage --> twGlass
```

Sources: [turbo.json:5-35](), [apps/docs/tsconfig.json:4-38]()

---

## CSS Theming System and Variables

The assistant-ui theming system is based on CSS custom properties managed globally via root selectors and can be overridden per component or context.

### Theme Variable Schema

The documentation and UI components utilize a structured set of variables to manage layout and appearance. For instance, the documentation layout defines specific dimensions and heights:

- `--docs-header-height`: Sets the global header height [apps/docs/styles/fumadocs.css:2-2]().
- `--docs-article-width`: Defines the maximum width for article content [apps/docs/styles/fumadocs.css:3-3]().
- `--fd-background`: The primary background variable for sidebar and layout [apps/docs/styles/fumadocs.css:53-53]().

### Dark Mode Support

Dark mode is supported by toggling a CSS class (typically `.dark`) on the document root. This allows variables to be re-assigned. In the documentation styles, active states and accents transition between light and dark modes using `var(--fd-accent)` and `var(--fd-foreground)` [apps/docs/styles/fumadocs.css:70-74]().

### Component-Level Customization

Components are designed to be "prose-aware" and adapt their styling based on the surrounding context. For example, the `MarkdownText` component applies specific styles for headers (`aui-md-h1`, `aui-md-h2`) and code blocks (`aui-md-pre`) using the `cn` utility to merge base styles with user-provided classes [apps/docs/components/assistant-ui/markdown-text.tsx:82-90](), [packages/ui/src/components/assistant-ui/markdown-text.tsx:238-245]().

Sources: [apps/docs/styles/fumadocs.css:1-58](), [apps/docs/components/assistant-ui/markdown-text.tsx:80-256](), [packages/ui/src/components/assistant-ui/markdown-text.tsx:79-256]()

---

## Markdown and Content Styling

Styling for generated content (Markdown) is handled via `@assistant-ui/react-markdown`. This includes specialized styles for streaming text and syntax highlighting.

### Syntax Highlighting

The system uses `SyntaxHighlighter` (often powered by Shiki in the docs) to style code blocks. A `CodeHeader` component provides the language label and a copy-to-clipboard button [apps/docs/components/assistant-ui/markdown-text.tsx:32-54]().

### Streaming Indicators

A specialized CSS file, `dot.css`, is imported to handle the visual representation of "in-progress" streaming text, ensuring the UI feels responsive while the AI is generating [apps/docs/components/assistant-ui/markdown-text.tsx:3-3]().

| Element | CSS Class | Purpose |
| :--- | :--- | :--- |
| **Markdown Root** | `aui-md` | Base styles for markdown content [apps/docs/components/assistant-ui/markdown-text.tsx:23-23]() |
| **Inline Code** | `aui-md-inline-code` | Background and padding for backticked text [packages/ui/src/components/assistant-ui/markdown-text.tsx:250-251]() |
| **Code Header** | `aui-code-header-root` | Container for language and copy button [packages/ui/src/components/assistant-ui/markdown-text.tsx:39-39]() |
| **Blockquote** | `aui-md-blockquote` | Left-border and muted text for quotes [packages/ui/src/components/assistant-ui/markdown-text.tsx:154-159]() |

Sources: [apps/docs/components/assistant-ui/markdown-text.tsx:1-256](), [packages/ui/src/components/assistant-ui/markdown-text.tsx:1-256]()

---

## Specialized Utilities: tw-shimmer and tw-glass

Assistant-ui extends standard styling with custom utilities for AI-specific UI states.

### tw-shimmer

The `tw-shimmer` package (and associated styles) provides shimmer animations used for:
- **Thinking Indicators:** Showing that a tool is running or the model is processing [apps/docs/content/docs/(reference)/api-reference/hooks/primitives.mdx:165-180]().
- **Skeleton States:** Placeholder UI for message parts that haven't arrived yet.

### tw-glass

The `tw-glass` utility is used for "glassmorphism" effects, particularly in overlays, popovers, and sidebars to maintain context while showing new information.

Title: Natural Language to Code Entity Mapping
```mermaid
graph TD
    NL_Theme["Natural Language Theme Concepts"]
    Code_Theme["Codebase Theming Entities"]

    NL_Theme -->| "Light/Dark Variables" | CSSVars["apps/docs/styles/fumadocs.css"]
    NL_Theme -->| "Markdown Styles" | MarkdownImpl["MarkdownTextPrimitive<br/>@assistant-ui/react-markdown"]
    NL_Theme -->| "Loading States" | Shimmer["unstable_useMessageStallDetection<br/>(Thinking Indicators)"]
    NL_Theme -->| "Syntax Highlighting" | Shiki["SyntaxHighlighter<br/>shiki-highlighter.tsx"]

    CSSVars -->| "defines" | RootVars[":root / .dark variables"]
    MarkdownImpl -->| "applies" | AuiMdClasses["aui-md-* CSS classes"]
    Shimmer -->| "triggers" | StallUI["Stall Detection UI"]
    Shiki -->| "renders" | CodeBlocks["Themed Code Blocks"]

    style NL_Theme fill:none,stroke:none
    style Code_Theme fill:none,stroke:none
```

Sources: [apps/docs/content/docs/(reference)/api-reference/hooks/primitives.mdx:165-180](), [apps/docs/components/assistant-ui/markdown-text.tsx:19-28](), [apps/docs/styles/fumadocs.css:1-100]()

---

## Layout and Transition Components

The UI package includes specialized hooks and components to handle the visual flow of chat interfaces, such as auto-scrolling and scroll locking.

### Scroll Management

- `useScrollLock`: Prevents page jumps during collapsible or height animations [apps/docs/content/docs/(reference)/api-reference/hooks/primitives.mdx:69-80]().
- `useThreadViewportAutoScroll`: Manages the "stick to bottom" behavior common in chat applications [apps/docs/content/docs/(reference)/api-reference/hooks/primitives.mdx:99-101]().

### Collapsible Components

The `TypeTableClient` utilizes `@base-ui/react/collapsible` to handle expanding and collapsing property documentation, using animations like `animate-fd-collapsible-down` [apps/docs/components/docs/primitives-type-table-client.tsx:97-123]().

Sources: [apps/docs/content/docs/(reference)/api-reference/hooks/primitives.mdx:69-107](), [apps/docs/components/docs/primitives-type-table-client.tsx:3-185]()

---

# Page: Backend Integration Packages

# Backend Integration Packages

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
- [packages/react-a2a/package.json](packages/react-a2a/package.json)
- [packages/react-ag-ui/package.json](packages/react-ag-ui/package.json)
- [packages/react-ai-sdk/CHANGELOG.md](packages/react-ai-sdk/CHANGELOG.md)
- [packages/react-ai-sdk/package.json](packages/react-ai-sdk/package.json)
- [packages/react-data-stream/package.json](packages/react-data-stream/package.json)
- [packages/react-hook-form/CHANGELOG.md](packages/react-hook-form/CHANGELOG.md)
- [packages/react-hook-form/package.json](packages/react-hook-form/package.json)
- [packages/react-langgraph/CHANGELOG.md](packages/react-langgraph/CHANGELOG.md)
- [packages/react-langgraph/package.json](packages/react-langgraph/package.json)
- [packages/react-markdown/CHANGELOG.md](packages/react-markdown/CHANGELOG.md)
- [packages/react-markdown/package.json](packages/react-markdown/package.json)
- [packages/react-syntax-highlighter/CHANGELOG.md](packages/react-syntax-highlighter/CHANGELOG.md)
- [packages/react-syntax-highlighter/package.json](packages/react-syntax-highlighter/package.json)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/react/package.json](packages/react/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Backend integration packages provide adapters that connect the `@assistant-ui/react` core library to external AI frameworks, services, and protocols. They implement the adapter pattern to translate between framework-specific message formats and assistant-ui's internal `ThreadMessage` format, enabling seamless integration with various AI backends while maintaining a consistent frontend React API. [packages/react/package.json:4-4]()

For information about the core runtime system that these adapters integrate with, see [Runtime System](#3). For specific integration implementations, see [AI SDK Integration (@assistant-ui/react-ai-sdk)](#6.1), [LangGraph Integration (@assistant-ui/react-langgraph)](#6.2), and other subsections.

## Architecture Overview

Backend integration packages sit between the `@assistant-ui/react` runtime layer and external AI services. They provide runtime implementations and message converters that enable bidirectional communication.

```mermaid
%% Title: Backend Integration Architecture
graph TB
    subgraph "Frontend Application"
        ["React Application"]
        ["AssistantRuntimeProvider"]
    end
    
    subgraph "Core Runtime API (@assistant-ui/core)"
        ["AssistantRuntime"]
        ["ThreadRuntime"]
        ["useExternalStoreRuntime"]
    end
    
    subgraph "Backend Integration Layer"
        AI_SDK_ADAPTER["@assistant-ui/react-ai-sdk\nuseChatRuntime"]
        LANGGRAPH_ADAPTER["@assistant-ui/react-langgraph\nuseLangGraphRuntime"]
        OPENCODE_ADAPTER["@assistant-ui/react-opencode\nuseOpenCodeRuntime"]
        AGUI_ADAPTER["@assistant-ui/react-ag-ui\nuseAgUiRuntime"]
        PI_ADAPTER["@assistant-ui/react-pi\nusePiRuntime"]
        EVE_ADAPTER["@assistant-ui/react-eve\nuseEveAgentRuntime"]
    end
    
    subgraph "External Services"
        VERCEL_AI["Vercel AI SDK"]
        LANGGRAPH_CLOUD["LangGraph API"]
        OPENCODE_SDK["OpenCode SDK"]
        AGUI_CLIENT["@ag-ui/client"]
        PI_CLIENT["@earendil-works/pi-coding-agent"]
        EVE_RUNTIME["eve"]
    end
    
    ["React Application"] -->|"uses"| ["AssistantRuntimeProvider"]
    ["AssistantRuntimeProvider"] -->|"provides"| ["AssistantRuntime"]
    ["AssistantRuntime"] -->|"manages"| ["ThreadRuntime"]
    ["ThreadRuntime"] -->|"uses"| ["useExternalStoreRuntime"]
    
    ["useExternalStoreRuntime"] -->|"implemented by"| AI_SDK_ADAPTER
    ["useExternalStoreRuntime"] -->|"implemented by"| LANGGRAPH_ADAPTER
    ["useExternalStoreRuntime"] -->|"implemented by"| OPENCODE_ADAPTER
    ["useExternalStoreRuntime"] -->|"implemented by"| AGUI_ADAPTER
    ["useExternalStoreRuntime"] -->|"implemented by"| PI_ADAPTER
    ["useExternalStoreRuntime"] -->|"implemented by"| EVE_ADAPTER
    
    AI_SDK_ADAPTER -->|"calls"| VERCEL_AI
    LANGGRAPH_ADAPTER -->|"calls"| LANGGRAPH_CLOUD
    OPENCODE_ADAPTER -->|"calls"| OPENCODE_SDK
    AGUI_ADAPTER -->|"calls"| AGUI_CLIENT
    PI_ADAPTER -->|"calls"| PI_CLIENT
    EVE_ADAPTER -->|"calls"| EVE_RUNTIME
```

Sources: [packages/react-ai-sdk/package.json:2-4](), [packages/react-langgraph/package.json:2-4](), [pnpm-lock.yaml:41-43](), [pnpm-lock.yaml:47-52](), [pnpm-lock.yaml:68-70](), [pnpm-lock.yaml:86-88]()

## Adapter Pattern

All backend integration packages follow a consistent adapter pattern consisting of three core responsibilities:

### Runtime Hook

Each integration provides a primary hook that creates an `AssistantRuntime` configured for the specific backend:

- **AI SDK**: `useChatRuntime` and `useAssistantRuntime` hooks provide integration with the Vercel AI SDK, establishing chat runtime and transport bindings. [packages/react-ai-sdk/package.json:4-4](), [packages/react/CHANGELOG.md:11-11]()
- **LangGraph**: `useLangGraphRuntime` hook integrates with LangGraph's SDK and manages streaming, checkpointing, and HITL interrupts. [packages/react-langgraph/package.json:4-4]()
- **OpenCode**: Provides `useOpenCodeRuntime` to connect with OpenCode AI services via `@opencode-ai/sdk`. [pnpm-lock.yaml:68-70]()
- **Pi**: `usePiRuntime` connects with the Pi coding-agent runtime for AI coding assistants via `@earendil-works/pi-coding-agent`. [pnpm-lock.yaml:50-52]()
- **Eve**: `useEveAgentRuntime` connects with the Eve AI agent runtime environment. [pnpm-lock.yaml:86-88]()
- **Google ADK**: Supplies `useAdkRuntime` for Google ADK AI runtime integration. [pnpm-lock.yaml:41-43]()

These hooks internally leverage `useExternalStoreRuntime` from the core runtime API and provide backend-specific configuration. [packages/react/CHANGELOG.md:11-11]()

### Message Converter

Each adapter supplies message converter functionality to translate AI backend-specific message formats to and from the internal normalized `ThreadMessage` format. This involves preserving fine-grained part metadata such as `providerMetadata` on text and tool-call parts.

```mermaid
%% Title: Message Conversion Flow
graph LR
    subgraph "External Format"
        EXTERNAL_MSG["Backend Messages\n(UIMessage / LangChainMessage / AdkMessage)"]
    end
    
    subgraph "Conversion Layer (@assistant-ui/core)"
        CONVERTER["Message Converter\n(convertToModelMessages / toGenericMessages)"]
    end
    
    subgraph "Internal Format"
        THREAD_MSG["ThreadMessage[]"]
    end
    
    EXTERNAL_MSG -->|"processed by"| CONVERTER
    CONVERTER -->|"outputs"| THREAD_MSG
```

This layer converts API-specific messages (from AI SDK, LangGraph, etc.) into the core format used by the UI. [packages/react-ai-sdk/CHANGELOG.md:37-39](), [packages/react-langgraph/CHANGELOG.md:19-19]()

### Stream Handler

Adapters manage the bidirectional streaming lifecycle with the AI backends, handling new incoming events, cancellations, reloads, and error handling.

| Component                   | Responsibility                                                                                              |
|-----------------------------|------------------------------------------------------------------------------------------------------------|
| **Stream callback**          | Framework-specific streaming function (e.g., AI SDK's `useChat` or LangChain's `useStream`).               |
| **Message Queuing**          | Serialization and queuing of message runs to keep composer usable during long-running backend calls.      |
| **Throttle Control**         | Smooth streaming reveal rate via `assistant-stream` utilities.                                             |
| **Resumable Streams**        | Support for resuming streams after network interruptions or page reloads.                                 |

These features optimize message streaming and user interactivity. [packages/react-ai-sdk/CHANGELOG.md:41-41](), [packages/react-langgraph/CHANGELOG.md:17-17]()

## Content Rendering Extensions

Rendering capabilities are extended via specialized packages focusing on markdown rendering, syntax highlighting, and streaming content:

- **Markdown**: Uses `react-markdown` for flexible markdown rendering in AI chat messages via `@assistant-ui/react-markdown`. [packages/react-markdown/package.json:2-9]()
- **Syntax Highlighting**: Implements code highlighting via `@assistant-ui/react-syntax-highlighter`. [packages/react-syntax-highlighter/package.json:2-9]()
- **Streamdown**: Integrates `streamdown` for optimized streaming text rendering. [pnpm-lock.yaml:128-130]()

For details, see [Content Rendering Extensions](#6.3).

## Assistant Cloud Integration

Assistant Cloud support is provided optionally to enable chat history persistence, analytics, and thread observability:

- **AssistantCloud API**: The `AssistantCloud` class manages threads, projects, auth, and runs. [api-surface/assistant-ui__core.ts:103-113]()
- **Remote Thread Lists**: The library supports hosting cloud thread lists via `RemoteThreadList` and `AISDKThreads`. [packages/react/CHANGELOG.md:7-9]()
- **Observability**: Supports telemetry and reporting of run statuses (completed, error, incomplete) to the cloud. [api-surface/assistant-ui__core.ts:204-228]()

For a comprehensive view, see [Assistant Cloud Integration](#6.5).

Sources:
- [packages/react/package.json:4-4, 76-76]()
- [packages/react-ai-sdk/package.json:2-4, 40-42]()
- [packages/react-langgraph/package.json:2-4, 36-41]()
- [packages/react-markdown/package.json:2-9, 41-45]()
- [packages/react-syntax-highlighter/package.json:2-9, 39-46]()
- [packages/react/CHANGELOG.md:7-11, 19-21]()
- [packages/react-ai-sdk/CHANGELOG.md:13-17, 37-41, 51-53]()
- [packages/react-langgraph/CHANGELOG.md:7-11, 17-19]()
- [api-surface/assistant-ui__core.ts:103-122, 204-228]()
- [pnpm-lock.yaml:41-94, 128-130]()

---

# Page: AI SDK Integration (@assistant-ui/react-ai-sdk)

# AI SDK Integration (@assistant-ui/react-ai-sdk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/clear-stale-cloud-thread-selection.md](.changeset/clear-stale-cloud-thread-selection.md)
- [api-surface/assistant-ui__ai-sdk.ts](api-surface/assistant-ui__ai-sdk.ts)
- [apps/docs/content/docs/(reference)/api-reference/integrations/react-ai-sdk.mdx](apps/docs/content/docs/(reference)/api-reference/integrations/react-ai-sdk.mdx)
- [apps/docs/content/docs/cloud/ai-sdk-assistant-ui.mdx](apps/docs/content/docs/cloud/ai-sdk-assistant-ui.mdx)
- [apps/docs/content/docs/cloud/ai-sdk.mdx](apps/docs/content/docs/cloud/ai-sdk.mdx)
- [apps/docs/content/docs/cloud/index.mdx](apps/docs/content/docs/cloud/index.mdx)
- [examples/with-cloud-standalone/app/api/chat/route.ts](examples/with-cloud-standalone/app/api/chat/route.ts)
- [packages/ai-sdk/src/runtime/AISDKChat.ts](packages/ai-sdk/src/runtime/AISDKChat.ts)
- [packages/ai-sdk/src/runtime/AISDKThreads.cloud.test.ts](packages/ai-sdk/src/runtime/AISDKThreads.cloud.test.ts)
- [packages/ai-sdk/src/runtime/AISDKThreads.test.ts](packages/ai-sdk/src/runtime/AISDKThreads.test.ts)
- [packages/ai-sdk/src/runtime/AISDKThreads.ts](packages/ai-sdk/src/runtime/AISDKThreads.ts)
- [packages/ai-sdk/src/runtime/useExternalHistory.test.ts](packages/ai-sdk/src/runtime/useExternalHistory.test.ts)
- [packages/ai-sdk/src/runtime/useExternalHistory.ts](packages/ai-sdk/src/runtime/useExternalHistory.ts)
- [packages/cloud-ai-sdk/src/__tests__/contract/formatConsistency.test.ts](packages/cloud-ai-sdk/src/__tests__/contract/formatConsistency.test.ts)
- [packages/cloud-ai-sdk/src/__tests__/contract/persistence.test.ts](packages/cloud-ai-sdk/src/__tests__/contract/persistence.test.ts)
- [packages/cloud-ai-sdk/src/__tests__/contract/threadLifecycle.test.ts](packages/cloud-ai-sdk/src/__tests__/contract/threadLifecycle.test.ts)
- [packages/cloud-ai-sdk/src/__tests__/contract/titlePolicy.test.ts](packages/cloud-ai-sdk/src/__tests__/contract/titlePolicy.test.ts)
- [packages/cloud-ai-sdk/src/chat/ChatRegistry.ts](packages/cloud-ai-sdk/src/chat/ChatRegistry.ts)
- [packages/cloud-ai-sdk/src/chat/MessagePersistence.ts](packages/cloud-ai-sdk/src/chat/MessagePersistence.ts)
- [packages/cloud-ai-sdk/src/chat/useChatRegistry.test.ts](packages/cloud-ai-sdk/src/chat/useChatRegistry.test.ts)
- [packages/cloud-ai-sdk/src/chat/useChatRegistry.ts](packages/cloud-ai-sdk/src/chat/useChatRegistry.ts)
- [packages/cloud-ai-sdk/src/chat/useCloudChat.switch.test.ts](packages/cloud-ai-sdk/src/chat/useCloudChat.switch.test.ts)
- [packages/cloud-ai-sdk/src/chat/useCloudChat.test.ts](packages/cloud-ai-sdk/src/chat/useCloudChat.test.ts)
- [packages/cloud-ai-sdk/src/chat/useCloudChat.ts](packages/cloud-ai-sdk/src/chat/useCloudChat.ts)
- [packages/cloud-ai-sdk/src/core/CloudChatCore.test.ts](packages/cloud-ai-sdk/src/core/CloudChatCore.test.ts)
- [packages/cloud-ai-sdk/src/core/CloudChatCore.ts](packages/cloud-ai-sdk/src/core/CloudChatCore.ts)
- [packages/cloud-ai-sdk/src/core/CloudTelemetryReporter.test.ts](packages/cloud-ai-sdk/src/core/CloudTelemetryReporter.test.ts)
- [packages/cloud-ai-sdk/src/core/CloudTelemetryReporter.ts](packages/cloud-ai-sdk/src/core/CloudTelemetryReporter.ts)
- [packages/cloud-ai-sdk/src/core/TitlePolicy.ts](packages/cloud-ai-sdk/src/core/TitlePolicy.ts)
- [packages/cloud-ai-sdk/src/core/extractRunTelemetry.test.ts](packages/cloud-ai-sdk/src/core/extractRunTelemetry.test.ts)
- [packages/cloud-ai-sdk/src/core/extractRunTelemetry.ts](packages/cloud-ai-sdk/src/core/extractRunTelemetry.ts)
- [packages/cloud-ai-sdk/src/threads/useThreads.test.ts](packages/cloud-ai-sdk/src/threads/useThreads.test.ts)
- [packages/cloud-ai-sdk/src/threads/useThreads.ts](packages/cloud-ai-sdk/src/threads/useThreads.ts)
- [packages/cloud/src/instrumentMcpSampling.ts](packages/cloud/src/instrumentMcpSampling.ts)
- [packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.test.tsx](packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.test.tsx)
- [packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.ts](packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.ts)
- [packages/react-a2a/package.json](packages/react-a2a/package.json)
- [packages/react-ag-ui/package.json](packages/react-ag-ui/package.json)
- [packages/react-ai-sdk/CHANGELOG.md](packages/react-ai-sdk/CHANGELOG.md)
- [packages/react-ai-sdk/package.json](packages/react-ai-sdk/package.json)
- [packages/react-data-stream/package.json](packages/react-data-stream/package.json)
- [packages/react-hook-form/CHANGELOG.md](packages/react-hook-form/CHANGELOG.md)
- [packages/react-hook-form/package.json](packages/react-hook-form/package.json)
- [packages/react-langgraph/CHANGELOG.md](packages/react-langgraph/CHANGELOG.md)
- [packages/react-langgraph/package.json](packages/react-langgraph/package.json)
- [packages/react-markdown/CHANGELOG.md](packages/react-markdown/CHANGELOG.md)
- [packages/react-markdown/package.json](packages/react-markdown/package.json)
- [packages/react-syntax-highlighter/CHANGELOG.md](packages/react-syntax-highlighter/CHANGELOG.md)
- [packages/react-syntax-highlighter/package.json](packages/react-syntax-highlighter/package.json)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/react/package.json](packages/react/package.json)
- [packages/react/src/legacy-runtime/cloud/AssistantCloudThreadHistoryAdapter.ts](packages/react/src/legacy-runtime/cloud/AssistantCloudThreadHistoryAdapter.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents the `@assistant-ui/react-ai-sdk` package, which provides the integration layer between the **Vercel AI SDK** and `@assistant-ui/react`. It explains the runtime hooks `useChatRuntime` and `useAISDKRuntime`, the message conversion system, the transport mechanism (`AssistantChatTransport`), and support for AI SDK v6 message formats. This bridge is essential for building production-grade AI chat experiences using the Vercel AI SDK backend and the `assistant-ui` frontend primitives and state management.

For details on the core runtime abstraction layer underlying all integrations, see [3 - Runtime System](). For additional service integrations on top, see [6.5 - Assistant Cloud Integration]().

---

## Package Overview

`@assistant-ui/react-ai-sdk` exports the key hooks and classes to enable AI SDK integration:

| Export | Description |
|--------|-------------|
| `useChatRuntime` | Primary hook to create a runtime for Vercel AI SDK chats, relying on `useRemoteThreadListRuntime` [packages/react-ai-sdk/package.json:2-3](). |
| `useAISDKRuntime` | Advanced hook wrapping an existing Vercel AI SDK `useChat` instance into an `ExternalStoreRuntime` [packages/react-ai-sdk/package.json:2-3](). |
| `AISDKThreads` | Component/Utility to host assistant-cloud thread lists via `RemoteThreadList` [packages/react-ai-sdk/CHANGELOG.md:7-9](). |
| `frontendTools` | Utility to pass frontend tool definitions dynamically to backend toolkits [packages/react-ai-sdk/package.json:18-27](). |

Sources: [packages/react-ai-sdk/package.json:1-46](), [packages/react-ai-sdk/CHANGELOG.md:1-13]()

---

## Architecture Overview

### Integration Mapping: Natural Language Concepts to Code Entities

This diagram visualizes the key components of the AI SDK integration layer, mapping user-facing concepts like "chat runtime" and "message conversion" to their corresponding code entities.

```mermaid
flowchart TD
    subgraph "react-ai-sdk (@assistant-ui/react-ai-sdk)"
        useChatRuntime["useChatRuntime"]
        useAISDKRuntime["useAISDKRuntime"]
        AISDKThreads["AISDKThreads"]
        AISDKMessageConverter["AISDKMessageConverter"]
        toCreateMessage["toCreateMessage"]
    end

    subgraph "Vercel AI SDK (@ai-sdk/react / ai)"
        UIMessage["UIMessage"]
        useChat["useChat"]
        streamText["streamText"]
    end

    subgraph "@assistant-ui/core"
        useRemoteThreadListRuntime["useRemoteThreadListRuntime"]
        useExternalStoreRuntime["useExternalStoreRuntime"]
        RemoteThreadList["RemoteThreadList"]
        ThreadMessage["ThreadMessage"]
        ExternalStoreAdapter["ExternalStoreAdapter"]
    end

    useChatRuntime --> useRemoteThreadListRuntime
    useAISDKRuntime --> useExternalStoreRuntime
    AISDKThreads -- "uses" --> RemoteThreadList
    AISDKMessageConverter -- "Converts UIMessage to" --> ThreadMessage
    toCreateMessage -- "Converts AppendMessage to" --> UIMessage
    useAISDKRuntime -- "Wraps" --> useChat
```

Sources: [packages/react-ai-sdk/CHANGELOG.md:7-13](), [packages/react-ai-sdk/package.json:40-42]()

---

## Runtime Hooks and Components

### `useChatRuntime`

`useChatRuntime` is the recommended hook to create a runtime environment tightly coupled with the AI SDK `useChat` React hook.

- **Thread State Management**: Integrates with `useRemoteThreadListRuntime` from `@assistant-ui/core` to maintain thread and message state in sync with a remote backend [packages/react-ai-sdk/CHANGELOG.md:7-9]().  
- **Resumability**: Supports automatic stream resumption. The hook can detect a pending stream ID discovered after the chat runtime mounts and reattach to the session [packages/react-ai-sdk/CHANGELOG.md:41-42]().
- **Scoped Storage**: Allows the resumable stream ID storage key to be derived lazily from a getter, enabling apps to scope persistence per thread [packages/react-ai-sdk/CHANGELOG.md:57-58]().

Sources: [packages/react-ai-sdk/CHANGELOG.md:7-9, 41-42, 57-58]()

### `AISDKThreads`

A newer component that facilitates hosting **Assistant Cloud** thread lists.

- **Cloud Integration**: `AISDKThreads({ cloud })` uses `RemoteThreadList` and remounts each thread similarly to `useChatRuntime` [packages/react-ai-sdk/CHANGELOG.md:7-9]().
- **Persistence**: Resolves persistence per call, allowing one adapter to serve multiple threads efficiently [packages/react-ai-sdk/CHANGELOG.md:7-9]().
- **History Loading**: Uses `useExternalHistory` to wait for `threadListItem.remoteId` instead of latching on the first empty paint, ensuring consistent state during history restoration [packages/react-ai-sdk/CHANGELOG.md:7-9]().

Sources: [packages/react-ai-sdk/CHANGELOG.md:7-9]()

---

## Message Conversion and Format Support

### AI SDK V6 and Message Parts

The integration includes robust support for modern Vercel AI SDK features, including the v6 message format.

- **Part Handling**: 
    - **Audio Parts**: Audio message parts are automatically forwarded as `file` parts to ensure compatibility with AI SDK providers instead of being dropped [packages/react-ai-sdk/CHANGELOG.md:35]().
    - **Base64 Resolution**: Bare base64 file and image payloads are wrapped in a `data:` URL envelope (detecting media types like JPEG, GIF, WebP, and PNG) before being sent to the AI SDK [packages/react-ai-sdk/CHANGELOG.md:37-45]().
- **Media Type Detection**: Uses `detectMediaType` from `@ai-sdk/provider-utils` to sniff leading bytes of raw base64 data to ensure the provider receives the correct mime-type [packages/react-ai-sdk/CHANGELOG.md:43-48]().

Sources: [packages/react-ai-sdk/CHANGELOG.md:35-48, 59-61]()

---

## Data Flow Diagram: Message Processing Pipeline

This diagram shows how data flows from the UI through the AI SDK integration layer to the backend.

```mermaid
sequenceDiagram
    participant UI as "Assistant UI (React)"
    participant ADAPTER as "@assistant-ui/react-ai-sdk"
    participant SDK as "Vercel AI SDK (@ai-sdk/react)"
    participant BE as "Backend API"

    UI->>ADAPTER: appendMessage(AppendMessage)
    Note over ADAPTER: convertToModelMessages()
    Note over ADAPTER: detectMediaType (if base64)
    ADAPTER->>SDK: useChat.append(UIMessage)
    SDK->>BE: POST /api/chat (Stream)
    BE-->>SDK: DataStream / UIMessageStream
    SDK-->>ADAPTER: onFinish / onResponse
    ADAPTER-->>UI: Update ThreadState
```

Sources: [packages/react-ai-sdk/CHANGELOG.md:37-48](), [packages/react-ai-sdk/package.json:2-13]()

---

## Integration Utilities

### Resumable Fetch Wrapper

The package includes a resumable fetch wrapper to handle unstable network conditions.

- **Error Prevention**: It correctly passes through null-body-status responses (204, 205, 304) instead of reconstructing them, which avoids `TypeError` issues specifically on WebKit-based browsers (Safari/iOS) [packages/react-ai-sdk/CHANGELOG.md:55-56]().

### `frontendTools`

A utility used to synchronize client-side tool definitions with the backend, ensuring the AI SDK is aware of interactive tools defined in the React layer [packages/react-ai-sdk/package.json:18-27]().

Sources: [packages/react-ai-sdk/CHANGELOG.md:55-56](), [packages/react-ai-sdk/package.json:1-68]()

---

# Page: LangGraph Integration (@assistant-ui/react-langgraph)

# LangGraph Integration (@assistant-ui/react-langgraph)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/6036-langchain-first-message.md](.changeset/6036-langchain-first-message.md)
- [apps/docs/content/docs/runtimes/langchain.mdx](apps/docs/content/docs/runtimes/langchain.mdx)
- [apps/docs/content/docs/runtimes/langgraph/streaming.mdx](apps/docs/content/docs/runtimes/langgraph/streaming.mdx)
- [examples/with-langgraph/app/MyRuntimeProvider.tsx](examples/with-langgraph/app/MyRuntimeProvider.tsx)
- [packages/react-langchain/README.md](packages/react-langchain/README.md)
- [packages/react-langchain/src/__tests__/langChainTestUtils.ts](packages/react-langchain/src/__tests__/langChainTestUtils.ts)
- [packages/react-langchain/src/convertMessages.test.ts](packages/react-langchain/src/convertMessages.test.ts)
- [packages/react-langchain/src/convertMessages.ts](packages/react-langchain/src/convertMessages.ts)
- [packages/react-langchain/src/groupUIMessagesByParent.test.ts](packages/react-langchain/src/groupUIMessagesByParent.test.ts)
- [packages/react-langchain/src/hooks.ts](packages/react-langchain/src/hooks.ts)
- [packages/react-langchain/src/index.ts](packages/react-langchain/src/index.ts)
- [packages/react-langchain/src/types.ts](packages/react-langchain/src/types.ts)
- [packages/react-langchain/src/useLangChainState.test.tsx](packages/react-langchain/src/useLangChainState.test.tsx)
- [packages/react-langchain/src/useStreamRuntime.test.tsx](packages/react-langchain/src/useStreamRuntime.test.tsx)
- [packages/react-langchain/src/useStreamRuntime.ts](packages/react-langchain/src/useStreamRuntime.ts)
- [packages/react-langgraph/src/LangGraphMessageAccumulator.test.ts](packages/react-langgraph/src/LangGraphMessageAccumulator.test.ts)
- [packages/react-langgraph/src/LangGraphMessageAccumulator.ts](packages/react-langgraph/src/LangGraphMessageAccumulator.ts)
- [packages/react-langgraph/src/appendLangChainChunk.test.ts](packages/react-langgraph/src/appendLangChainChunk.test.ts)
- [packages/react-langgraph/src/appendLangChainChunk.ts](packages/react-langgraph/src/appendLangChainChunk.ts)
- [packages/react-langgraph/src/convertLangChainMessages.test.ts](packages/react-langgraph/src/convertLangChainMessages.test.ts)
- [packages/react-langgraph/src/convertLangChainMessages.ts](packages/react-langgraph/src/convertLangChainMessages.ts)
- [packages/react-langgraph/src/hooks.ts](packages/react-langgraph/src/hooks.ts)
- [packages/react-langgraph/src/index.ts](packages/react-langgraph/src/index.ts)
- [packages/react-langgraph/src/messageHelpers.test.ts](packages/react-langgraph/src/messageHelpers.test.ts)
- [packages/react-langgraph/src/messageHelpers.ts](packages/react-langgraph/src/messageHelpers.ts)
- [packages/react-langgraph/src/types.ts](packages/react-langgraph/src/types.ts)
- [packages/react-langgraph/src/useLangGraphMessages.test.ts](packages/react-langgraph/src/useLangGraphMessages.test.ts)
- [packages/react-langgraph/src/useLangGraphMessages.ts](packages/react-langgraph/src/useLangGraphMessages.ts)
- [packages/react-langgraph/src/useLangGraphRuntime.test.tsx](packages/react-langgraph/src/useLangGraphRuntime.test.tsx)
- [packages/react-langgraph/src/useLangGraphRuntime.ts](packages/react-langgraph/src/useLangGraphRuntime.ts)

</details>



The `@assistant-ui/react-langgraph` package provides a full-featured integration between the assistant-ui React runtime and LangGraph Cloud, allowing development of rich agentic conversational workflows with advanced capabilities such as human-in-the-loop (HITL) interrupts, stateful graph execution, streaming lifecycle management, and message conversion.

This document covers the architecture and technical details of the LangGraph integration, describing the `useLangGraphRuntime` hook, message conversion between LangChain format and assistant-ui's internal format, stream event accumulation, checkpoint management, and interrupt handling. Additionally, it covers the alternative, lighter-weight `@assistant-ui/react-langchain` package, which wraps LangChain's `useStream` hook for conventional LangChain streaming use cases.

---

## Package Overview

This package exports a collection of hooks, utilities, and types that enable reactive connection to LangGraph Cloud and management of complex runtime state:

| Export | Description |
|--------|-------------|
| `useLangGraphRuntime` | Core React hook that creates an AssistantRuntime instance connected to LangGraph Cloud backend, managing streaming, tools, checkpoints, and message accumulation. [packages/react-langgraph/src/useLangGraphRuntime.ts:70-350]() |
| `useLangGraphMessages` | Hook managing the streaming event subscription and message accumulation from the LangGraph async generator `stream` callback. [packages/react-langgraph/src/useLangGraphMessages.ts:214-355]() |
| `useLangGraphSend` | Imperative send API to submit LangChain-format messages or commands to LangGraph. [packages/react-langgraph/src/hooks.ts:18-24]() |
| `useLangGraphSendCommand` | Hook providing functions to send custom commands (like run resumption) to LangGraph. [packages/react-langgraph/src/hooks.ts:26-34]() |
| `useLangGraphInterruptState` | Hook and state for accessing human-in-the-loop interrupt info, used for pause/resume interactions. [packages/react-langgraph/src/hooks.ts:36-41]() |
| `convertLangChainMessages` | Converts LangChain protocol messages to assistant-ui `ThreadMessage` format with rich part types (text, tool-call, reasoning, UI data). [packages/react-langgraph/src/convertLangChainMessages.ts:245-420]() |
| `LangGraphMessageAccumulator` | Helper for incrementally merging streaming chunks and partial messages into coherent full messages. [packages/react-langgraph/src/LangGraphMessageAccumulator.ts:15-147]() |
| `appendLangChainChunk` | Function to merge incremental LangChain message chunks onto existing messages during streaming. [packages/react-langgraph/src/appendLangChainChunk.ts:23-104]() |

Key integration responsibilities include message format translation, streaming event parsing (various event types like `messages/partial`, `values`, `updates`, `error`), stateful message accumulation, HITL interrupt tracking, and checkpoint support for workflow resumption.

**Sources:** [packages/react-langgraph/src/useLangGraphRuntime.ts:70-350](), [packages/react-langgraph/src/useLangGraphMessages.ts:214-355](), [packages/react-langgraph/src/hooks.ts:1-55](), [packages/react-langgraph/src/convertLangChainMessages.ts:245-420]()

---

## Runtime Architecture

The runtime is layered and modular, connecting natural language interactions streamed from LangGraph Cloud to assistant-ui's internal reactive state.

**LangGraph Integration Architecture**
```mermaid
graph TB
    subgraph "Application Layer"
        App["React Application"]
        Provider["AssistantRuntimeProvider"]
        MyProvider["MyRuntimeProvider.tsx"]
    end
    
    subgraph "react-langgraph Integration Layer"
        RuntimeHook["useLangGraphRuntime.ts"]
        MessagesHook["useLangGraphMessages.ts"]
        MsgAccumulator["LangGraphMessageAccumulator"]
        Converter["convertLangChainMessages.ts"]
        ChunkAppender["appendLangChainChunk.ts"]
        Buffer["bufferToolResults.ts"]
    end
    
    subgraph "Core Runtime Binding Layer"
        ExtStoreRuntime["useExternalStoreRuntime"]
        ExternalMsgConverter["useExternalMessageConverter"]
    end
    
    subgraph "LangGraph Cloud Backend"
        LGClient["@langchain/langgraph-sdk Client"]
        LangGraphAPI["LangGraph API Server"]
    end
    
    App --> Provider
    MyProvider --> RuntimeHook
    Provider --> MyProvider
    
    RuntimeHook --> MessagesHook
    RuntimeHook --> ExtStoreRuntime
    RuntimeHook --> ExternalMsgConverter

    MessagesHook --> MsgAccumulator
    MessagesHook --> LGClient

    ExtStoreRuntime --> ExternalMsgConverter
    ExternalMsgConverter --> Converter
    MsgAccumulator --> ChunkAppender
    RuntimeHook --> Buffer["bufferToolResult"]

    LGClient --> LangGraphAPI
```

**Detailed layer roles:**

- **Application Layer**: Defines React components and wraps UI inside `AssistantRuntimeProvider` with a runtime created by `useLangGraphRuntime`, typically within a project-specific `MyRuntimeProvider`. [examples/with-langgraph/app/MyRuntimeProvider.tsx:18-34]()
- **Integration Layer**: The `useLangGraphRuntime` hook coordinates the LangGraph Cloud streaming pipeline by subscribing via `useLangGraphMessages` to message events, handles Generative UI renderer registration, manages tool call buffer, and controls interrupt state. [packages/react-langgraph/src/useLangGraphRuntime.ts:166-184]()
- **Streaming and Messaging**: `useLangGraphMessages` subscribes to the language graph streaming async generator, accumulates messages and UI events, manages interrupts, and parses diverse streaming events. [packages/react-langgraph/src/useLangGraphMessages.ts:246-340]()
- **Message Conversion**: `convertLangChainMessages` converts LangChain protocol messages to assistant-ui's internal `ThreadMessage` representation with richer part structures. [packages/react-langgraph/src/convertLangChainMessages.ts:245-420]()
- **Runtime Binding**: `useExternalStoreRuntime` and `useExternalMessageConverter` connect the LangGraph integration to the core assistant-ui runtime lifecycle and UI state system. [packages/react-langgraph/src/useLangGraphRuntime.ts:28-30]()

**Sources:** [packages/react-langgraph/src/useLangGraphRuntime.ts:70-350](), [packages/react-langgraph/src/useLangGraphMessages.ts:214-355](), [examples/with-langgraph/app/MyRuntimeProvider.tsx:7-34]()

---

## Message Format Conversion

LangGraph uses LangChain style message formats. Assistant-ui requires conversion to its internal `ThreadMessage` format with rich parts.

**Message Transformation Flow**
```mermaid
graph LR
    subgraph "LangChain Message Types"
        HumanMsg["LangChainMessage (human)"]
        AIMsg["LangChainMessage (ai)"]
        ToolMsg["LangChainMessage (tool)"]
        AIChunk["LangChainMessageChunk"]
    end

    subgraph "Conversion Pipeline"
        Converter["convertLangChainMessages.ts"]
        Accumulator["LangGraphMessageAccumulator"]
        ChunkAppender["appendLangChainChunk.ts"]
        ToolBuffer["bufferToolResults.ts"]
    end

    subgraph "Assistant-UI Messages"
        ThreadUser["ThreadUserMessage"]
        ThreadAssistant["ThreadAssistantMessage"]
        PartText["Text Part"]
        PartToolCall["ToolCall Part"]
        PartReasoning["Reasoning Part"]
    end

    HumanMsg --> Converter
    AIMsg --> Converter
    ToolMsg --> ToolBuffer
    ToolBuffer --> Converter
    AIChunk --> ChunkAppender
    ChunkAppender --> AIMsg

    Converter --> ThreadUser
    Converter --> ThreadAssistant
    ThreadUser --> PartText
    ThreadAssistant --> PartToolCall
    ThreadAssistant --> PartReasoning
```

### Summary of Key Transformations:

- **System messages**: Mapped to `system` role with text content. [packages/react-langgraph/src/convertLangChainMessages.ts:249-258]()
- **Human messages**: Mapped to `ThreadUserMessage` array of message parts (text, images, file attachments). [packages/react-langgraph/src/convertLangChainMessages.ts:260-269]()
- **AI messages**: Complex content including text, tool-calls, reasoning, and thinking parts merged into `ThreadAssistantMessage`. [packages/react-langgraph/src/convertLangChainMessages.ts:271-332]()
- **Tool messages**: Buffered and merged into parent AI messages as tool call results. [packages/react-langgraph/src/convertLangChainMessages.ts:334-343]()
- **Streaming message chunks**: Partial `LangChainMessageChunk`s are appended to existing AI messages via `appendLangChainChunk`. [packages/react-langgraph/src/appendLangChainChunk.ts:23-104]()
- **Stable tool argument key order caching**: Converter uses `trackToolArgsKeyOrder` to maintain consistent serialization order of tool arguments across streaming updates. [packages/react-langgraph/src/convertLangChainMessages.ts:82-86]()

**Sources:** [packages/react-langgraph/src/convertLangChainMessages.ts:245-420](), [packages/react-langgraph/src/appendLangChainChunk.ts:23-104](), [packages/react-langgraph/src/useLangGraphRuntime.ts:41-43]()

---

## Stream Protocol and Event Handling

LangGraph yields events defined in `LangGraphKnownEventTypes`. The package handles these categories:

| Event Type           | Purpose                                | Code Reference                                       |
|----------------------|--------------------------------------|-----------------------------------------------------|
| `messages/partial`   | Incremental streaming message chunks | [packages/react-langgraph/src/useLangGraphMessages.ts:265-270]() |
| `messages/complete`  | Final complete messages               | [packages/react-langgraph/src/useLangGraphMessages.ts:265-270]() |
| `messages`           | Tuple event mode: message + metadata | [packages/react-langgraph/src/useLangGraphMessages.ts:280-301]() |
| `updates`            | Graph state partial updates           | [packages/react-langgraph/src/useLangGraphMessages.ts:303-311]() |
| `values`             | Full graph state values               | [packages/react-langgraph/src/useLangGraphMessages.ts:346-364]() |
| `metadata`           | Run metadata                         | [packages/react-langgraph/src/useLangGraphMessages.ts:365-368]() |
| `error`              | Error events                         | [packages/react-langgraph/src/useLangGraphMessages.ts:373-376]() |

**Sources:** [packages/react-langgraph/src/useLangGraphMessages.ts:246-376](), [packages/react-langgraph/src/types.ts:75-84]()

---

## Interrupt System (Human-in-the-Loop)

LangGraph supports a human-in-the-loop interrupt system which pauses execution for approval or resolution.

### Interrupt State Object

The current interrupt status is exposed as `LangGraphInterruptState`. [packages/react-langgraph/src/useLangGraphMessages.ts:116-121]()

```ts
export type LangGraphInterruptState = {
  value?: any;
  resumable?: boolean;
  when?: string;
  ns?: string[];
};
```

### Usage:

- **Read State**: Use `useLangGraphInterruptState()` to access the current interrupt in the UI. [packages/react-langgraph/src/hooks.ts:36-41]()
- **Resume**: Use `useLangGraphSendCommand()` to send commands, e.g., `{ resume: "..." }` to resume execution. [packages/react-langgraph/src/hooks.ts:26-34]()
- **Parsing**: Interrupts are parsed from the `__interrupt__` key in `updates` events within graph state. [packages/react-langgraph/src/useLangGraphMessages.ts:303-311]()

**Sources:** [packages/react-langgraph/src/hooks.ts:26-41](), [packages/react-langgraph/src/useLangGraphMessages.ts:303-311]()

---

## Alternative Runtime: @assistant-ui/react-langchain

The `@assistant-ui/react-langchain` package is a lighter adapter for LangChain integration focusing on use cases that utilize `@langchain/react`'s `useStream` hook.

### Key Characteristics

- Wraps `@langchain/react`'s `useStream` hook to connect with assistant-ui runtime lifecycle. [packages/react-langchain/src/useStreamRuntime.ts:155-157]()
- Uses `useExternalStoreRuntime` for state management and reactive rendering. [packages/react-langchain/src/useStreamRuntime.ts:237-256]()
- Supports Generative UI messages via `foldUIUpdates` and `mergeUIMessages` accumulation. [packages/react-langchain/src/useStreamRuntime.ts:32]()

**react-langchain Architecture**
```mermaid
graph TB
    subgraph "react-langchain Package"
        StreamRuntime["useStreamRuntime.ts"]
        ConvertMessages["convertMessages.ts"]
        UIMessageGrouping["groupUIMessagesByParent"]
    end

    subgraph "LangChain React Hooks"
        LangStream["useStream (from @langchain/react)"]
        LangChannel["useChannel (from @langchain/react)"]
    end

    subgraph "Core Assistant-UI Runtimes"
        ExtStore["useExternalStoreRuntime"]
        ExtMsgConv["useExternalMessageConverter"]
    end

    StreamRuntime --> LangStream
    StreamRuntime --> LangChannel
    StreamRuntime --> ExtStore
    StreamRuntime --> ExtMsgConv
    ExtMsgConv --> ConvertMessages
    ConvertMessages --> UIMessageGrouping
```

### When to Use `react-langchain`

- When scaffolding via `npx create-assistant-ui -t langchain`. [apps/docs/content/docs/runtimes/langchain.mdx:14]()
- When your app already depends on `@langchain/react`. [apps/docs/content/docs/runtimes/langchain.mdx:15]()
- When you prefer a thin wrapper pinned closely to upstream LangChain behavior. [apps/docs/content/docs/runtimes/langchain.mdx:17]()
- If you need full LangGraph graph state control and HITL interrupts, prefer `react-langgraph`.

**Sources:** [packages/react-langchain/src/useStreamRuntime.ts:138-256](), [apps/docs/content/docs/runtimes/langchain.mdx:1-62]()

---

## Summary

The LangGraph integration in `@assistant-ui/react-langgraph` is a comprehensive bridge linking LangGraph Cloud's stateful execution with assistant-ui's React runtime infrastructure. It supports full streaming lifecycle, incremental message chunk accumulation, tool call buffering, checkpoint resumption, and HITL interrupts.

For simpler LangChain streaming use cases without custom graph or interrupt management, the newer `@assistant-ui/react-langchain` package wraps LangChain's upstream React hooks with a lighter runtime implementation.

**Sources:** [packages/react-langgraph/src/useLangGraphRuntime.ts:70-350](), [packages/react-langchain/src/useStreamRuntime.ts:138-256]()

---

# Page: Content Rendering Extensions

# Content Rendering Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/smooth-completion-drain.md](.changeset/smooth-completion-drain.md)
- [apps/docs/content/docs/ui/streamdown.mdx](apps/docs/content/docs/ui/streamdown.mdx)
- [apps/docs/styles/globals.css](apps/docs/styles/globals.css)
- [packages/react-markdown/src/memoization.tsx](packages/react-markdown/src/memoization.tsx)
- [packages/react-markdown/src/overrides/CodeBlock.tsx](packages/react-markdown/src/overrides/CodeBlock.tsx)
- [packages/react-markdown/src/overrides/CodeOverride.test.tsx](packages/react-markdown/src/overrides/CodeOverride.test.tsx)
- [packages/react-markdown/src/overrides/CodeOverride.tsx](packages/react-markdown/src/overrides/CodeOverride.tsx)
- [packages/react-markdown/src/overrides/defaultComponents.tsx](packages/react-markdown/src/overrides/defaultComponents.tsx)
- [packages/react-markdown/src/overrides/types.ts](packages/react-markdown/src/overrides/types.ts)
- [packages/react-markdown/src/primitives/MarkdownText.tsx](packages/react-markdown/src/primitives/MarkdownText.tsx)
- [packages/react-markdown/styles/dot.css](packages/react-markdown/styles/dot.css)
- [packages/react-markdown/vitest.config.ts](packages/react-markdown/vitest.config.ts)
- [packages/react-streamdown/README.md](packages/react-streamdown/README.md)
- [packages/react-streamdown/package.json](packages/react-streamdown/package.json)
- [packages/react-streamdown/src/__tests__/StreamdownText.test.tsx](packages/react-streamdown/src/__tests__/StreamdownText.test.tsx)
- [packages/react-streamdown/src/__tests__/StreamdownTextSanitizeFallback.test.tsx](packages/react-streamdown/src/__tests__/StreamdownTextSanitizeFallback.test.tsx)
- [packages/react-streamdown/src/__tests__/remend.test.ts](packages/react-streamdown/src/__tests__/remend.test.ts)
- [packages/react-streamdown/src/index.ts](packages/react-streamdown/src/index.ts)
- [packages/react-streamdown/src/primitives/StreamdownText.tsx](packages/react-streamdown/src/primitives/StreamdownText.tsx)
- [packages/react-streamdown/src/remend.ts](packages/react-streamdown/src/remend.ts)
- [packages/react-streamdown/src/types.ts](packages/react-streamdown/src/types.ts)
- [packages/react/src/primitives/messagePart/MessagePartText.tsx](packages/react/src/primitives/messagePart/MessagePartText.tsx)
- [packages/react/src/primitives/threadListItem/ThreadListItemTitle.test.tsx](packages/react/src/primitives/threadListItem/ThreadListItemTitle.test.tsx)
- [packages/react/src/utils/hooks/useMediaQuery.ts](packages/react/src/utils/hooks/useMediaQuery.ts)
- [packages/react/src/utils/smooth/useSmooth.test.tsx](packages/react/src/utils/smooth/useSmooth.test.tsx)
- [packages/react/src/utils/smooth/useSmooth.ts](packages/react/src/utils/smooth/useSmooth.ts)
- [packages/ui/src/components/assistant-ui/thread-list.tsx](packages/ui/src/components/assistant-ui/thread-list.tsx)

</details>



This document covers the packages that extend assistant-ui's content rendering capabilities, specifically focusing on markdown parsing, syntax highlighting, streamdown-based streaming markdown rendering, and terminal-specific markdown rendering.

## Overview

Content rendering extensions bridge the gap between raw message data (often streamed incrementally) and rich formatted UI. These packages integrate with the core `@assistant-ui/react` primitives to provide formatted text, code blocks with syntax highlighting, and performance-optimized streaming integration that supports smooth text animations.

### System Architecture: Content Rendering Extensions

```mermaid
graph TB
    subgraph CoreReact["@assistant-ui/react Core"]
        A["MessagePrimitive.Parts"] --> B["useMessagePartText()"]
        A --> C["INTERNAL (useSmooth hooks)"]
    end
    
    subgraph ReactMarkdownExtension["@assistant-ui/react-markdown"]
        D["MarkdownTextPrimitive"] --> E["ReactMarkdown Wrapper"]
        D --> F["CodeOverride"]
    end

    subgraph ReactStreamdown["@assistant-ui/react-streamdown"]
        G["StreamdownTextPrimitive"] --> H["streamdown"]
        G --> I["tailBoundedRemend"]
    end

    subgraph CodeEntities["Code Entities"]
        B1["MarkdownText.tsx"]
        F1["CodeOverride.tsx"]
        CB1["CodeBlock.tsx"]
        SD1["StreamdownText.tsx"]
        RM1["remend.ts"]
    end

    B --> B1
    D --> B1
    F --> F1
    F --> CB1
    G --> SD1
    G --> RM1
```

**Sources:**
[packages/react-markdown/src/primitives/MarkdownText.tsx:1-186](),
[packages/react-markdown/src/overrides/CodeOverride.tsx:1-122](),
[packages/react-markdown/src/overrides/CodeBlock.tsx:1-42](),
[packages/react-streamdown/src/primitives/StreamdownText.tsx:1-240](),
[packages/react-streamdown/src/remend.ts:1-50]()

---

## Markdown Rendering Package (`@assistant-ui/react-markdown`)

### Overview
The `@assistant-ui/react-markdown` package provides a markdown rendering primitive tailored for AI chat messages. It leverages `react-markdown` but adds streaming-specific features.

### `MarkdownTextPrimitive`
This component reads the current message text via `useMessagePartText()` [packages/react-markdown/src/primitives/MarkdownText.tsx:99]() and applies progressive text animation.

**Key Props:**
| Prop | Type | Description |
|------|------|-------------|
| `smooth` | `boolean \| SmoothOptions` | Enables smooth reveal animation. Defaults to `true` [packages/react-markdown/src/primitives/MarkdownText.tsx:75](). |
| `defer` | `boolean` | Uses `useDeferredValue` to prevent markdown parsing from blocking urgent work like scrolling [packages/react-markdown/src/primitives/MarkdownText.tsx:84](). |
| `preprocess` | `(text: string) => string` | Transform text before markdown processing [packages/react-markdown/src/primitives/MarkdownText.tsx:88](). |
| `componentsByLanguage` | `Record<string, ...>` | Language-specific component overrides (e.g., Mermaid) [packages/react-markdown/src/primitives/MarkdownText.tsx:59-67](). |

**Sources:**
[packages/react-markdown/src/primitives/MarkdownText.tsx:42-113]()

### Code Block Overrides
The system overrides default `<pre>` and `<code>` tags to inject rich features:
- **`PreOverride`**: Provides context for code blocks via `PreContext` [packages/react-markdown/src/overrides/CodeOverride.tsx:8]().
- **`CodeOverride`**: Detects language via regex `language-([^\s]+)` [packages/react-markdown/src/overrides/CodeOverride.tsx:45]() and chooses between `SyntaxHighlighter` and `CodeHeader`.
- **`DefaultCodeBlock`**: Orchestrates the rendering of the `CodeHeader` and the `SyntaxHighlighter` [packages/react-markdown/src/overrides/CodeBlock.tsx:23-42]().

**Sources:**
[packages/react-markdown/src/overrides/CodeOverride.tsx:21-78](),
[packages/react-markdown/src/overrides/CodeBlock.tsx:23-42]()

---

## Streamdown Integration (`@assistant-ui/react-streamdown`)

### Overview
The `@assistant-ui/react-streamdown` package is an alternative optimized for high-performance streaming using the `streamdown` library [apps/docs/content/docs/ui/streamdown.mdx:16-19]().

### `StreamdownTextPrimitive`
Unlike the standard markdown primitive, this uses a block-based rendering engine and supports "remending" incomplete markdown [packages/react-streamdown/src/primitives/StreamdownText.tsx:87-88]().

**Key Features:**
- **Remending**: Automatically closes unclosed links, bold markers, or code blocks during streaming using `tailBoundedRemend` [packages/react-streamdown/src/primitives/StreamdownText.tsx:182-188]().
- **Security**: Integrates `rehype-harden` to restrict URL/image prefixes. It builds a security schema via `buildSecuritySanitizeSchema` [packages/react-streamdown/src/primitives/StreamdownText.tsx:41-59]().
- **Plugins**: Supports `code` (Shiki), `math` (KaTeX), and `mermaid` diagrams [packages/react-streamdown/package.json:45-48]().

**Sources:**
[packages/react-streamdown/src/primitives/StreamdownText.tsx:121-240](),
[packages/react-streamdown/package.json:45-51](),
[apps/docs/content/docs/ui/streamdown.mdx:73-88]()

---

## Smooth Text Streaming Animation

The `useSmooth` hook (exported via `INTERNAL` from `@assistant-ui/react`) provides the typewriter effect [packages/react-markdown/src/primitives/MarkdownText.tsx:37](). It uses a `TextStreamAnimator` class to manage a reveal backlog and animation frames [packages/react/src/utils/smooth/useSmooth.ts:50-124]().

### Animation Logic
The reveal rate is determined by `drainMs` (target time to clear backlog) and `maxCharIntervalMs` [packages/react/src/utils/smooth/useSmooth.ts:88-91](). It auto-disables under `prefers-reduced-motion: reduce` [packages/react/src/utils/smooth/useSmooth.ts:161-164]().

```mermaid
sequenceDiagram
    participant U as User/Runtime
    participant S as useSmooth Hook
    participant A as TextStreamAnimator
    participant M as MarkdownTextPrimitive

    U->>S: New text chunk arrives
    S->>A: Update targetText
    A->>A: requestAnimationFrame()
    loop Every Frame
        A->>A: Calculate charsToAdd based on drainMs
        A->>S: setText(currentText + chars)
        S->>M: Re-render with partial text
    end
    Note over A,M: data-status="running" during animation
    A->>S: Final text committed
    S->>M: data-status="complete"
```

**Sources:**
[packages/react/src/utils/smooth/useSmooth.ts:19-124](),
[packages/react-markdown/src/primitives/MarkdownText.tsx:110-171]()

---

## Data Flow: Text to Rendered Markdown

The flow involves fetching the text part, optionally smoothing it, and passing it to the markdown engine.

```mermaid
graph LR
    subgraph State["State Management"]
        T["useMessagePartText()"]
    end
    
    subgraph Transform["Transformation Layer"]
        P["preprocess()"]
        S["useSmooth()"]
        D["useDeferredValue()"]
    end
    
    subgraph Engine["Markdown Engine"]
        RM["ReactMarkdown / Streamdown"]
    end
    
    T --> P
    P --> S
    S --> D
    D --> RM
```

**Sources:**
[packages/react-markdown/src/primitives/MarkdownText.tsx:99-150](),
[packages/react-streamdown/src/primitives/StreamdownText.tsx:163-188]()

---

## Summary of Content Packages

| Package | Base Library | Primary Use Case |
|---------|--------------|------------------|
| `@assistant-ui/react-markdown` | `react-markdown` | Standard web-based markdown with high customizability [packages/react-markdown/src/primitives/MarkdownText.tsx:20](). |
| `@assistant-ui/react-streamdown` | `streamdown` | High-performance streaming with built-in Shiki/Mermaid/Math [apps/docs/content/docs/ui/streamdown.mdx:16-19](). |
| `@assistant-ui/react-ink-markdown` | `markdansi` | Terminal-based rendering for CLI assistants. |

**Sources:**
[apps/docs/content/docs/ui/streamdown.mdx:16-19](),
[packages/react-markdown/src/primitives/MarkdownText.tsx:20]()

---

# Page: Additional Integration Packages

# Additional Integration Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/6077-ag-ui-export.md](.changeset/6077-ag-ui-export.md)
- [.changeset/contain-sandbox-render-errors.md](.changeset/contain-sandbox-render-errors.md)
- [.changeset/react-pi-stream-event-validation.md](.changeset/react-pi-stream-event-validation.md)
- [.changeset/red-pandas-invite.md](.changeset/red-pandas-invite.md)
- [api-surface/assistant-ui__eve.ts](api-surface/assistant-ui__eve.ts)
- [api-surface/assistant-ui__react-generative-ui.ts](api-surface/assistant-ui__react-generative-ui.ts)
- [api-surface/assistant-ui__react-mcp.ts](api-surface/assistant-ui__react-mcp.ts)
- [apps/docs/content/docs/(reference)/api-reference/generative-ui/slack.mdx](apps/docs/content/docs/(reference)/api-reference/generative-ui/slack.mdx)
- [apps/docs/content/docs/(reference)/api-reference/generative-ui/teams.mdx](apps/docs/content/docs/(reference)/api-reference/generative-ui/teams.mdx)
- [apps/docs/content/docs/(reference)/api-reference/integrations/eve.mdx](apps/docs/content/docs/(reference)/api-reference/integrations/eve.mdx)
- [apps/docs/content/docs/runtimes/ag-ui/runtime-options.mdx](apps/docs/content/docs/runtimes/ag-ui/runtime-options.mdx)
- [apps/docs/content/docs/runtimes/opencode/hooks.mdx](apps/docs/content/docs/runtimes/opencode/hooks.mdx)
- [apps/docs/content/docs/tools/generative-ui-slack.mdx](apps/docs/content/docs/tools/generative-ui-slack.mdx)
- [apps/docs/content/docs/tools/generative-ui-teams.mdx](apps/docs/content/docs/tools/generative-ui-teams.mdx)
- [apps/docs/content/docs/tools/mcp-apps.mdx](apps/docs/content/docs/tools/mcp-apps.mdx)
- [apps/docs/content/docs/tools/user-managed-mcp.mdx](apps/docs/content/docs/tools/user-managed-mcp.mdx)
- [examples/with-mcp/server/server.ts](examples/with-mcp/server/server.ts)
- [packages/core/src/internal.ts](packages/core/src/internal.ts)
- [packages/core/src/utils/data-url.test.ts](packages/core/src/utils/data-url.test.ts)
- [packages/core/src/utils/data-url.ts](packages/core/src/utils/data-url.ts)
- [packages/eve/package.json](packages/eve/package.json)
- [packages/eve/src/convertEveMessages.test.ts](packages/eve/src/convertEveMessages.test.ts)
- [packages/eve/src/convertEveMessages.ts](packages/eve/src/convertEveMessages.ts)
- [packages/eve/src/eveExtras.ts](packages/eve/src/eveExtras.ts)
- [packages/eve/src/hooks.test.tsx](packages/eve/src/hooks.test.tsx)
- [packages/eve/src/hooks.ts](packages/eve/src/hooks.ts)
- [packages/eve/src/index.ts](packages/eve/src/index.ts)
- [packages/eve/src/useEveAgentRuntime.test.tsx](packages/eve/src/useEveAgentRuntime.test.tsx)
- [packages/eve/src/useEveAgentRuntime.ts](packages/eve/src/useEveAgentRuntime.ts)
- [packages/react-a2a/src/A2AClient.test.ts](packages/react-a2a/src/A2AClient.test.ts)
- [packages/react-a2a/src/A2AClient.ts](packages/react-a2a/src/A2AClient.ts)
- [packages/react-a2a/src/A2AThreadRuntimeCore.test.ts](packages/react-a2a/src/A2AThreadRuntimeCore.test.ts)
- [packages/react-a2a/src/A2AThreadRuntimeCore.ts](packages/react-a2a/src/A2AThreadRuntimeCore.ts)
- [packages/react-a2a/src/conversions.test.ts](packages/react-a2a/src/conversions.test.ts)
- [packages/react-a2a/src/conversions.ts](packages/react-a2a/src/conversions.ts)
- [packages/react-a2a/src/useA2ARuntime.test.tsx](packages/react-a2a/src/useA2ARuntime.test.tsx)
- [packages/react-ag-ui/src/index.ts](packages/react-ag-ui/src/index.ts)
- [packages/react-ag-ui/src/runtime/AgUiThreadRuntimeCore.ts](packages/react-ag-ui/src/runtime/AgUiThreadRuntimeCore.ts)
- [packages/react-ag-ui/src/runtime/adapter/conversions.content.test.ts](packages/react-ag-ui/src/runtime/adapter/conversions.content.test.ts)
- [packages/react-ag-ui/src/runtime/adapter/conversions.ts](packages/react-ag-ui/src/runtime/adapter/conversions.ts)
- [packages/react-ag-ui/src/runtime/adapter/run-aggregator.ts](packages/react-ag-ui/src/runtime/adapter/run-aggregator.ts)
- [packages/react-ag-ui/src/runtime/adapter/subscriber.ts](packages/react-ag-ui/src/runtime/adapter/subscriber.ts)
- [packages/react-ag-ui/src/runtime/event-parser.ts](packages/react-ag-ui/src/runtime/event-parser.ts)
- [packages/react-ag-ui/src/runtime/types.ts](packages/react-ag-ui/src/runtime/types.ts)
- [packages/react-ag-ui/src/useAgUiRuntime.queue.test.tsx](packages/react-ag-ui/src/useAgUiRuntime.queue.test.tsx)
- [packages/react-ag-ui/src/useAgUiRuntime.ts](packages/react-ag-ui/src/useAgUiRuntime.ts)
- [packages/react-ag-ui/test/ag-ui-thread-runtime-core.spec.ts](packages/react-ag-ui/test/ag-ui-thread-runtime-core.spec.ts)
- [packages/react-ag-ui/test/branch-flows.spec.ts](packages/react-ag-ui/test/branch-flows.spec.ts)
- [packages/react-ag-ui/test/conversions.spec.ts](packages/react-ag-ui/test/conversions.spec.ts)
- [packages/react-ag-ui/test/event-parser.spec.ts](packages/react-ag-ui/test/event-parser.spec.ts)
- [packages/react-ag-ui/test/run-aggregator.spec.ts](packages/react-ag-ui/test/run-aggregator.spec.ts)
- [packages/react-ag-ui/test/subscriber.spec.ts](packages/react-ag-ui/test/subscriber.spec.ts)
- [packages/react-generative-ui/src/JSONGenerativeUI.shared.ts](packages/react-generative-ui/src/JSONGenerativeUI.shared.ts)
- [packages/react-generative-ui/src/a2ui/convert.ts](packages/react-generative-ui/src/a2ui/convert.ts)
- [packages/react-generative-ui/src/actionRegistry.test.ts](packages/react-generative-ui/src/actionRegistry.test.ts)
- [packages/react-generative-ui/src/actionRegistry.ts](packages/react-generative-ui/src/actionRegistry.ts)
- [packages/react-generative-ui/src/index.shared.ts](packages/react-generative-ui/src/index.shared.ts)
- [packages/react-generative-ui/src/ir.test.ts](packages/react-generative-ui/src/ir.test.ts)
- [packages/react-generative-ui/src/ir.ts](packages/react-generative-ui/src/ir.ts)
- [packages/react-generative-ui/src/renderGenerativeUI.tsx](packages/react-generative-ui/src/renderGenerativeUI.tsx)
- [packages/react-generative-ui/src/slack.ts](packages/react-generative-ui/src/slack.ts)
- [packages/react-generative-ui/src/slack/constants.ts](packages/react-generative-ui/src/slack/constants.ts)
- [packages/react-generative-ui/src/slack/fromSlackBlocks.test.ts](packages/react-generative-ui/src/slack/fromSlackBlocks.test.ts)
- [packages/react-generative-ui/src/slack/fromSlackBlocks.ts](packages/react-generative-ui/src/slack/fromSlackBlocks.ts)
- [packages/react-generative-ui/src/slack/toSlackBlocks.test.ts](packages/react-generative-ui/src/slack/toSlackBlocks.test.ts)
- [packages/react-generative-ui/src/slack/toSlackBlocks.ts](packages/react-generative-ui/src/slack/toSlackBlocks.ts)
- [packages/react-generative-ui/src/slack/types.ts](packages/react-generative-ui/src/slack/types.ts)
- [packages/react-generative-ui/src/teams/constants.ts](packages/react-generative-ui/src/teams/constants.ts)
- [packages/react-generative-ui/src/teams/toAdaptiveCard.test.ts](packages/react-generative-ui/src/teams/toAdaptiveCard.test.ts)
- [packages/react-generative-ui/src/teams/toAdaptiveCard.ts](packages/react-generative-ui/src/teams/toAdaptiveCard.ts)
- [packages/react-generative-ui/src/teams/toTeamsAttachments.test.ts](packages/react-generative-ui/src/teams/toTeamsAttachments.test.ts)
- [packages/react-generative-ui/src/teams/toTeamsAttachments.ts](packages/react-generative-ui/src/teams/toTeamsAttachments.ts)
- [packages/react-generative-ui/src/teams/types.ts](packages/react-generative-ui/src/teams/types.ts)
- [packages/react-generative-ui/src/types.ts](packages/react-generative-ui/src/types.ts)
- [packages/react-generative-ui/src/vocabulary/data.test.tsx](packages/react-generative-ui/src/vocabulary/data.test.tsx)
- [packages/react-generative-ui/src/vocabulary/data.tsx](packages/react-generative-ui/src/vocabulary/data.tsx)
- [packages/react-generative-ui/src/vocabulary/form.tsx](packages/react-generative-ui/src/vocabulary/form.tsx)
- [packages/react-generative-ui/src/vocabulary/index.test.ts](packages/react-generative-ui/src/vocabulary/index.test.ts)
- [packages/react-generative-ui/src/vocabulary/index.ts](packages/react-generative-ui/src/vocabulary/index.ts)
- [packages/react-generative-ui/src/vocabulary/interactive.dispatch.test.tsx](packages/react-generative-ui/src/vocabulary/interactive.dispatch.test.tsx)
- [packages/react-generative-ui/src/vocabulary/interactive.tsx](packages/react-generative-ui/src/vocabulary/interactive.tsx)
- [packages/react-google-adk/src/AdkClient.test.ts](packages/react-google-adk/src/AdkClient.test.ts)
- [packages/react-google-adk/src/AdkClient.ts](packages/react-google-adk/src/AdkClient.ts)
- [packages/react-google-adk/src/AdkEventAccumulator.test.ts](packages/react-google-adk/src/AdkEventAccumulator.test.ts)
- [packages/react-google-adk/src/AdkEventAccumulator.ts](packages/react-google-adk/src/AdkEventAccumulator.ts)
- [packages/react-google-adk/src/AdkSessionAdapter.test.ts](packages/react-google-adk/src/AdkSessionAdapter.test.ts)
- [packages/react-google-adk/src/AdkSessionAdapter.ts](packages/react-google-adk/src/AdkSessionAdapter.ts)
- [packages/react-google-adk/src/adkToolApproval.test.ts](packages/react-google-adk/src/adkToolApproval.test.ts)
- [packages/react-google-adk/src/adkToolApproval.ts](packages/react-google-adk/src/adkToolApproval.ts)
- [packages/react-google-adk/src/convertAdkMessages.test.ts](packages/react-google-adk/src/convertAdkMessages.test.ts)
- [packages/react-google-adk/src/convertAdkMessages.ts](packages/react-google-adk/src/convertAdkMessages.ts)
- [packages/react-google-adk/src/hooks.ts](packages/react-google-adk/src/hooks.ts)
- [packages/react-google-adk/src/index.ts](packages/react-google-adk/src/index.ts)
- [packages/react-google-adk/src/parseAdkEvent.ts](packages/react-google-adk/src/parseAdkEvent.ts)
- [packages/react-google-adk/src/types.ts](packages/react-google-adk/src/types.ts)
- [packages/react-google-adk/src/useAdkMessages.test.ts](packages/react-google-adk/src/useAdkMessages.test.ts)
- [packages/react-google-adk/src/useAdkMessages.ts](packages/react-google-adk/src/useAdkMessages.ts)
- [packages/react-google-adk/src/useAdkRuntime.test.ts](packages/react-google-adk/src/useAdkRuntime.test.ts)
- [packages/react-google-adk/src/useAdkRuntime.ts](packages/react-google-adk/src/useAdkRuntime.ts)
- [packages/react-mcp/SPEC.md](packages/react-mcp/SPEC.md)
- [packages/react-mcp/src/auth/createOAuthProvider.test.ts](packages/react-mcp/src/auth/createOAuthProvider.test.ts)
- [packages/react-mcp/src/auth/createOAuthProvider.ts](packages/react-mcp/src/auth/createOAuthProvider.ts)
- [packages/react-mcp/src/auth/types.ts](packages/react-mcp/src/auth/types.ts)
- [packages/react-mcp/src/mcp-scope.ts](packages/react-mcp/src/mcp-scope.ts)
- [packages/react-mcp/src/primitives/elicitation.ts](packages/react-mcp/src/primitives/elicitation.ts)
- [packages/react-mcp/src/primitives/elicitation/McpElicitationPrimitiveItems.tsx](packages/react-mcp/src/primitives/elicitation/McpElicitationPrimitiveItems.tsx)
- [packages/react-mcp/src/primitives/elicitation/prepareElicitationContent.test.ts](packages/react-mcp/src/primitives/elicitation/prepareElicitationContent.test.ts)
- [packages/react-mcp/src/primitives/elicitation/prepareElicitationContent.ts](packages/react-mcp/src/primitives/elicitation/prepareElicitationContent.ts)
- [packages/react-mcp/src/resources/McpManagerResource.test.ts](packages/react-mcp/src/resources/McpManagerResource.test.ts)
- [packages/react-mcp/src/resources/McpManagerResource.ts](packages/react-mcp/src/resources/McpManagerResource.ts)
- [packages/react-mcp/src/resources/McpServerResource.test.ts](packages/react-mcp/src/resources/McpServerResource.test.ts)
- [packages/react-mcp/src/resources/McpServerResource.ts](packages/react-mcp/src/resources/McpServerResource.ts)
- [packages/react-mcp/src/resources/storage/McpLocalStorage.test.ts](packages/react-mcp/src/resources/storage/McpLocalStorage.test.ts)
- [packages/react-mcp/src/resources/storage/McpLocalStorage.ts](packages/react-mcp/src/resources/storage/McpLocalStorage.ts)
- [packages/react-mcp/src/resources/validateElicitationContent.test.ts](packages/react-mcp/src/resources/validateElicitationContent.test.ts)
- [packages/react-opencode/src/OpenCodeEventSource.test.ts](packages/react-opencode/src/OpenCodeEventSource.test.ts)
- [packages/react-opencode/src/OpenCodeEventSource.ts](packages/react-opencode/src/OpenCodeEventSource.ts)
- [packages/react-opencode/src/OpenCodeThreadController.test.ts](packages/react-opencode/src/OpenCodeThreadController.test.ts)
- [packages/react-opencode/src/OpenCodeThreadController.ts](packages/react-opencode/src/OpenCodeThreadController.ts)
- [packages/react-opencode/src/index.ts](packages/react-opencode/src/index.ts)
- [packages/react-opencode/src/openCodeMessageProjection.test.ts](packages/react-opencode/src/openCodeMessageProjection.test.ts)
- [packages/react-opencode/src/openCodeMessageProjection.ts](packages/react-opencode/src/openCodeMessageProjection.ts)
- [packages/react-opencode/src/openCodeThreadState.test.ts](packages/react-opencode/src/openCodeThreadState.test.ts)
- [packages/react-opencode/src/openCodeThreadState.ts](packages/react-opencode/src/openCodeThreadState.ts)
- [packages/react-opencode/src/serializeUserParts.ts](packages/react-opencode/src/serializeUserParts.ts)
- [packages/react-opencode/src/types.ts](packages/react-opencode/src/types.ts)
- [packages/react-opencode/src/useOpenCodeRuntime.ts](packages/react-opencode/src/useOpenCodeRuntime.ts)
- [packages/react-opencode/src/useOpenCodeRuntimeApproval.test.tsx](packages/react-opencode/src/useOpenCodeRuntimeApproval.test.tsx)
- [packages/react-opencode/src/useOpenCodeStreamingTiming.test.ts](packages/react-opencode/src/useOpenCodeStreamingTiming.test.ts)
- [packages/react-pi/src/client/eventSource.test.ts](packages/react-pi/src/client/eventSource.test.ts)
- [packages/react-pi/src/client/eventSource.ts](packages/react-pi/src/client/eventSource.ts)
- [packages/react-pi/src/client/httpClient.test.ts](packages/react-pi/src/client/httpClient.test.ts)
- [packages/react-pi/src/client/httpClient.ts](packages/react-pi/src/client/httpClient.ts)
- [packages/react-pi/src/client/validation.ts](packages/react-pi/src/client/validation.ts)
- [packages/react-pi/src/eventTypes.ts](packages/react-pi/src/eventTypes.ts)
- [packages/react-pi/src/runtime/ThreadController.ts](packages/react-pi/src/runtime/ThreadController.ts)
- [packages/react/src/mcp-apps/McpAppRenderer.test.tsx](packages/react/src/mcp-apps/McpAppRenderer.test.tsx)
- [packages/react/src/mcp-apps/McpAppRenderer.tsx](packages/react/src/mcp-apps/McpAppRenderer.tsx)
- [packages/react/src/mcp-apps/McpAppsRemoteHost.test.ts](packages/react/src/mcp-apps/McpAppsRemoteHost.test.ts)
- [packages/react/src/mcp-apps/McpAppsRemoteHost.ts](packages/react/src/mcp-apps/McpAppsRemoteHost.ts)
- [packages/react/src/mcp-apps/app-frame.tsx](packages/react/src/mcp-apps/app-frame.tsx)
- [packages/react/src/mcp-apps/bridge.test.ts](packages/react/src/mcp-apps/bridge.test.ts)
- [packages/react/src/mcp-apps/bridge.ts](packages/react/src/mcp-apps/bridge.ts)
- [packages/react/src/mcp-apps/types.ts](packages/react/src/mcp-apps/types.ts)
- [packages/react/src/mcp-apps/utils.ts](packages/react/src/mcp-apps/utils.ts)
- [packages/react/src/sandbox-host/SandboxHost.test.tsx](packages/react/src/sandbox-host/SandboxHost.test.tsx)
- [packages/react/src/sandbox-host/SandboxHost.tsx](packages/react/src/sandbox-host/SandboxHost.tsx)
- [packages/react/src/utils/invokeCallbackSafely.ts](packages/react/src/utils/invokeCallbackSafely.ts)

</details>



This page documents additional integration packages that extend the `assistant-ui` functionality beyond the core AI SDK and LangGraph adapters. These packages enable form handling, custom streaming protocols, cross-platform support, and specialized agentic framework integrations like AG-UI, A2A, Google ADK, and OpenCode. It also covers adapters for observability, voice, dictation, user-facing configuration, runtime adapters for coding agents, state sync, and tooling support such as Vite plugins.

---

## Package Overview

The `assistant-ui` ecosystem includes several specialized adapter and integration packages:

| Package                         | Purpose                                                                                      | Key Dependencies                        |
|--------------------------------|----------------------------------------------------------------------------------------------|---------------------------------------|
| `@assistant-ui/react-ag-ui`     | AG-UI protocol adapter (compatible with CopilotKit and custom AG-UI agents)                  | `@ag-ui/client`, `assistant-stream`  |
| `@assistant-ui/react-a2a`       | Agent-to-Agent (A2A) v1.0 protocol adapter                                                   | `@assistant-ui/core`, `assistant-stream` |
| `@assistant-ui/react-google-adk`| Google Agent Development Kit (ADK) adapter                                                  | `@assistant-ui/core`, `uuid`          |
| `@assistant-ui/react-opencode`  | OpenCode coding-agent server integration                                                    | `@opencode-ai/sdk`                    |
| `@assistant-ui/react-pi`        | Pi coding-agent runtime adapter                                                             | `@assistant-ui/core`, `@assistant-ui/react` |
| `@assistant-ui/react-o11y`      | Observability and tracing primitives                                                        | `@assistant-ui/store`, `@assistant-ui/tap` |
| `@assistant-ui/react-mcp`       | User-facing Model Context Protocol (MCP) server configuration primitives                     | `@modelcontextprotocol/sdk`, `@assistant-ui/core` |
| `@assistant-ui/react-data-stream`| Generic data stream protocol integration                                                  | `assistant-stream`                    |
| `assistant-eve`                 | Eve runtime adapter and message converters                                                  | `@assistant-ui/core`, `eve/react`     |
| `@assistant-ui/vite`            | Vite plugin supporting the `'use generative'` directive                                    | `vite`                               |
| `@assistant-ui/gorp`            | State-sync primitive for real-time state synchronization                                    | `@assistant-ui/core`                  |

These packages also include new example integrations such as `with-livekit`, `with-tanstack-query`, `with-react-router`, `with-elevenlabs-conversational`, `with-elevenlabs-scribe`, `with-opencode`, `with-resumable-stream`, `with-pi`, and `with-eve`.

---

## AG-UI Integration

### Package: `@assistant-ui/react-ag-ui`

The `@assistant-ui/react-ag-ui` package provides a runtime for the AG-UI protocol, designed for compatibility with CopilotKit servers and custom AG-UI backends.

#### Implementation and Data Flow

- The core class, `AgUiThreadRuntimeCore`, manages the thread state, message repository, and agent runs. It handles operations like `append`, `edit`, `reload`, and `cancel` [packages/react-ag-ui/src/runtime/AgUiThreadRuntimeCore.ts:150-235]().
- AG-UI events (`AgUiEvent`) include streaming text, reasoning, tool calls, interrupts, and state snapshots [packages/react-ag-ui/src/runtime/types.ts:130-193]().
- `RunAggregator` collects these events into incremental snapshots (`ChatModelRunResult`), combining message parts, tool call results, and interrupt states [packages/react-ag-ui/src/runtime/adapter/run-aggregator.ts:78-175]().
- Conversion functions transform between `assistant-ui`'s `ThreadMessage` format and AG-UI's protocol messages: `toAgUiMessages` serializes internal messages to AG-UI format [packages/react-ag-ui/src/runtime/adapter/conversions.ts:474-579](), and `fromAgUiMessages` deserializes AG-UI messages into `assistant-ui` `ThreadMessage` parts [packages/react-ag-ui/src/runtime/adapter/conversions.ts:355-472]().
- The `useAgUiRuntime` hook wraps this runtime core and exposes an `AssistantRuntime` interface integrated with React's external store system [packages/react-ag-ui/src/useAgUiRuntime.ts:58-200]().
- Supports Human-In-The-Loop (HITL) interrupts with explicit reasoning and response collection [packages/react-ag-ui/src/runtime/types.ts:92-100]().

#### Diagram: AG-UI Integration Data Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    UserMsg["User message (ThreadMessage)"]
    AssistantResp["Assistant Response (ThreadMessage)"]
  end

  subgraph "Code Entity Space (@assistant-ui/react-ag-ui)"
    AgUiCore["AgUiThreadRuntimeCore"]
    RunAgg["RunAggregator"]
    Conv["adapter/conversions.ts"]
    Subscriber["adapter/subscriber.ts"]
    AgUiExtras["agUiExtras"]
  end

  subgraph "External AG-UI Space (@ag-ui/client)"
    Agent["AbstractAgent.runAgent()"]
    AgUiEvents["AgUiEvent stream"]
    SnapshotMsgs["MESSAGES_SNAPSHOT data"]
  end

  UserMsg --> |"toAgUiMessages()"| Conv
  Conv --> Agent
  Agent --> |"stream AgUiEvent"| AgUiEvents
  AgUiEvents --> Subscriber
  Subscriber --> AgUiCore
  AgUiCore --> RunAgg
  RunAgg --> AgUiCore
  AgUiCore --> |"fromAgUiMessages()"| Conv
  AgUiCore --> AgUiExtras
  AgUiCore --> AssistantResp
```

**Sources:** [packages/react-ag-ui/src/runtime/AgUiThreadRuntimeCore.ts:150-235](), [packages/react-ag-ui/src/runtime/adapter/run-aggregator.ts:78-175](), [packages/react-ag-ui/src/runtime/adapter/conversions.ts:355-579](), [packages/react-ag-ui/src/useAgUiRuntime.ts:58-200](), [packages/react-ag-ui/src/runtime/types.ts:130-193]()

---

## Eve Runtime Integration

### Package: `assistant-eve`

The `assistant-eve` package connects the Eve agent framework (designed for filesystem-durable agents) to the `assistant-ui` runtime.

#### Implementation Details

- `useEveAgentRuntime` bridges Eve's `useEveAgent` hook to the `assistant-ui` runtime contract [packages/eve/src/useEveAgentRuntime.ts:51-182]().
- It tracks execution status, mapping Eve's internal status (`submitted`, `streaming`) and client-side tool executions to the runtime's `isRunning` state [packages/eve/src/useEveAgentRuntime.ts:184-205]().
- **Message Conversion:** `convertEveMessages` transforms Eve's `EveMessageData` into `assistant-ui` `ThreadMessage` objects, ensuring timestamps and roles are correctly mapped [packages/eve/src/convertEveMessages.ts:12-48]().
- **Client Context:** The runtime forwards `runConfig.custom` from `assistant-ui` as Eve `clientContext` during message sending [packages/eve/src/useEveAgentRuntime.ts:109-114]().
- **Error Handling:** It maps session-level errors onto the active assistant message to provide visual feedback for interrupted runs [packages/eve/src/useEveAgentRuntime.ts:98-110]().

#### Diagram: Eve Integration Data Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    Input["User Input (AppendMessage)"]
    Output["Assistant Thread (ThreadMessage[])"]
  end

  subgraph "Code Entity Space (assistant-eve)"
    UseEveRuntime["useEveAgentRuntime.ts"]
    ConvEve["convertEveMessages.ts"]
    EveExtras["eveExtras.ts"]
  end

  subgraph "Eve Framework (eve/react)"
    UseEveAgent["useEveAgent()"]
    EveData["EveMessageData"]
    EveSession["Eve Session (send/respond)"]
  end

  Input --> |"append()"| UseEveRuntime
  UseEveRuntime --> |"clientContext"| EveSession
  EveSession --> UseEveAgent
  UseEveAgent --> |"reactive update"| EveData
  EveData --> ConvEve
  ConvEve --> UseEveRuntime
  UseEveRuntime --> EveExtras
  UseEveRuntime --> Output
```

**Sources:** [packages/eve/src/useEveAgentRuntime.ts:51-205](), [packages/eve/src/convertEveMessages.ts:12-48](), [packages/eve/src/useEveAgentRuntime.test.tsx:148-169]()

---

## Agent-to-Agent (A2A) Integration

### Package: `@assistant-ui/react-a2a`

The A2A package provides a client and runtime for the Agent-to-Agent v1.0 protocol, enabling standardized communication between different agentic systems.

- **A2AClient:** A low-level client for interacting with A2A servers, handling SSE event decoding, key normalization (snake_case to camelCase), and ProtoJSON enum mapping [packages/react-a2a/src/A2AClient.ts:37-106]().
- **Normalization:** The client handles "opaque fields" (metadata, data, params) where key structures must be preserved exactly as sent by the model [packages/react-a2a/src/A2AClient.ts:58-78]().
- **Runtime Core:** `A2AThreadRuntimeCore` manages the lifecycle of A2A tasks, converting `ThreadMessage` parts into A2A message roles (`ROLE_USER`, `ROLE_AGENT`) and task states [packages/react-a2a/src/A2AClient.ts:109-121]().

**Sources:** [packages/react-a2a/src/A2AClient.ts:37-121](), [packages/react-a2a/src/A2AThreadRuntimeCore.ts:1-50]()

---

## Google ADK Integration

### Package: `@assistant-ui/react-google-adk`

This package provides integration with the Google Agent Development Kit (ADK), enabling `assistant-ui` to connect to Google ADK-based agents.

- **useAdkRuntime:** A React hook offering an `AssistantRuntime` interface that streams ADK message events into `assistant-ui` state [packages/react-google-adk/src/useAdkRuntime.ts:167-215]().
- **Tool Handling:** Automatically cancels pending tool calls when a new user turn is initiated, unless the tool is a specific HITL interrupt like `adk_request_confirmation` [packages/react-google-adk/src/useAdkRuntime.ts:124-142]().
- **Content Mapping:** Flattens multimodal parts (images, files, audio) into ADK-compatible formats using `getMessageContent` [packages/react-google-adk/src/useAdkRuntime.ts:41-97]().

**Sources:** [packages/react-google-adk/src/useAdkRuntime.ts:41-215]()

---

## OpenCode Integration

### Package: `@assistant-ui/react-opencode`

- Provides integration for the OpenCode coding-agent server.
- `OpenCodeThreadController` manages session state, subtask hierarchies, and synchronization with the OpenCode server [packages/react-opencode/src/OpenCodeThreadController.ts:219-240]().
- Includes special HITL dialog flows for permissions (`PermissionRequest`) and question handling (`QuestionRequest`) [packages/react-opencode/src/OpenCodeThreadController.ts:129-194]().

**Sources:** [packages/react-opencode/src/OpenCodeThreadController.ts:129-240]()

---

## Specialized Observability and Configuration

### Observability (@assistant-ui/react-o11y)
Provides primitives for tracing and monitoring AI interactions using the `Tap` and `Store` infrastructure.

### MCP Configuration (@assistant-ui/react-mcp)
- Provides UI for user-managed Model Context Protocol (MCP) server configuration.
- `McpServerResource` manages the connection lifecycle, including authentication and tool discovery [packages/react-mcp/src/resources/McpServerResource.ts:15-50]().

### Pi Coding-Agent (@assistant-ui/react-pi)
- Runtime adapter for interactive coding agents based on the Pi framework.
- Uses `EventSource` for real-time updates from the coding agent runtime [packages/react-pi/src/client/eventSource.ts:1-40]().

---

## Voice and Dictation Adapters

- **LiveKit voice adapter:** Demonstrates real-time voice sessions integration for multi-agent conversations.
- **ElevenLabs adapters:** Enable high-fidelity text-to-speech conversational voicing and dictation support via `RealtimeVoiceAdapter` and `DictationAdapter` implementations.

---

## Vite and State Sync

- **@assistant-ui/vite:** A Vite plugin that processes the `'use generative'` directive to optimize React components for generative UI rendering.
- **@assistant-ui/gorp:** A state-sync primitive (`GorpClient`) for real-time synchronization of structured state across clients and servers.

**Sources:** [packages/react-ag-ui/src/runtime/AgUiThreadRuntimeCore.ts:150-235](), [packages/eve/src/useEveAgentRuntime.ts:51-205](), [packages/react-a2a/src/A2AClient.ts:37-121](), [packages/react-google-adk/src/useAdkRuntime.ts:167-215]()

---

# Page: Assistant Cloud Integration

# Assistant Cloud Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/clear-stale-cloud-thread-selection.md](.changeset/clear-stale-cloud-thread-selection.md)
- [api-surface/assistant-ui__ai-sdk.ts](api-surface/assistant-ui__ai-sdk.ts)
- [apps/docs/components/icons/a2a.tsx](apps/docs/components/icons/a2a.tsx)
- [apps/docs/components/icons/adk.tsx](apps/docs/components/icons/adk.tsx)
- [apps/docs/components/icons/cloudflare.tsx](apps/docs/components/icons/cloudflare.tsx)
- [apps/docs/components/icons/helicone.tsx](apps/docs/components/icons/helicone.tsx)
- [apps/docs/components/icons/langfuse.tsx](apps/docs/components/icons/langfuse.tsx)
- [apps/docs/components/icons/mcp.tsx](apps/docs/components/icons/mcp.tsx)
- [apps/docs/content/docs/(reference)/api-reference/integrations/react-ai-sdk.mdx](apps/docs/content/docs/(reference)/api-reference/integrations/react-ai-sdk.mdx)
- [apps/docs/content/docs/cloud/ai-sdk-assistant-ui.mdx](apps/docs/content/docs/cloud/ai-sdk-assistant-ui.mdx)
- [apps/docs/content/docs/cloud/ai-sdk.mdx](apps/docs/content/docs/cloud/ai-sdk.mdx)
- [apps/docs/content/docs/cloud/authorization.mdx](apps/docs/content/docs/cloud/authorization.mdx)
- [apps/docs/content/docs/cloud/index.mdx](apps/docs/content/docs/cloud/index.mdx)
- [apps/docs/content/docs/cloud/langgraph.mdx](apps/docs/content/docs/cloud/langgraph.mdx)
- [apps/docs/content/docs/integrations/frameworks/ai-sdk.mdx](apps/docs/content/docs/integrations/frameworks/ai-sdk.mdx)
- [apps/docs/content/docs/integrations/gateways/index.mdx](apps/docs/content/docs/integrations/gateways/index.mdx)
- [apps/docs/content/docs/integrations/index.mdx](apps/docs/content/docs/integrations/index.mdx)
- [apps/docs/content/docs/integrations/observability/langfuse.mdx](apps/docs/content/docs/integrations/observability/langfuse.mdx)
- [apps/docs/content/docs/integrations/observability/langsmith.mdx](apps/docs/content/docs/integrations/observability/langsmith.mdx)
- [apps/docs/content/docs/runtimes/a2a/quickstart.mdx](apps/docs/content/docs/runtimes/a2a/quickstart.mdx)
- [apps/docs/content/docs/runtimes/ag-ui/quickstart.mdx](apps/docs/content/docs/runtimes/ag-ui/quickstart.mdx)
- [apps/docs/content/docs/runtimes/google-adk/quickstart.mdx](apps/docs/content/docs/runtimes/google-adk/quickstart.mdx)
- [apps/docs/content/docs/runtimes/langgraph/overview.mdx](apps/docs/content/docs/runtimes/langgraph/overview.mdx)
- [apps/docs/content/examples/index.mdx](apps/docs/content/examples/index.mdx)
- [examples/with-cloud-standalone/app/api/chat/route.ts](examples/with-cloud-standalone/app/api/chat/route.ts)
- [packages/ai-sdk/src/runtime/AISDKChat.ts](packages/ai-sdk/src/runtime/AISDKChat.ts)
- [packages/ai-sdk/src/runtime/AISDKThreads.cloud.test.ts](packages/ai-sdk/src/runtime/AISDKThreads.cloud.test.ts)
- [packages/ai-sdk/src/runtime/AISDKThreads.test.ts](packages/ai-sdk/src/runtime/AISDKThreads.test.ts)
- [packages/ai-sdk/src/runtime/AISDKThreads.ts](packages/ai-sdk/src/runtime/AISDKThreads.ts)
- [packages/ai-sdk/src/runtime/useExternalHistory.test.ts](packages/ai-sdk/src/runtime/useExternalHistory.test.ts)
- [packages/ai-sdk/src/runtime/useExternalHistory.ts](packages/ai-sdk/src/runtime/useExternalHistory.ts)
- [packages/cloud-ai-sdk/src/threads/useThreads.test.ts](packages/cloud-ai-sdk/src/threads/useThreads.test.ts)
- [packages/cloud-ai-sdk/src/threads/useThreads.ts](packages/cloud-ai-sdk/src/threads/useThreads.ts)
- [packages/cloud/src/AssistantCloudAPI.ts](packages/cloud/src/AssistantCloudAPI.ts)
- [packages/cloud/src/AssistantCloudAuthStrategy.ts](packages/cloud/src/AssistantCloudAuthStrategy.ts)
- [packages/cloud/src/AssistantCloudRuns.ts](packages/cloud/src/AssistantCloudRuns.ts)
- [packages/cloud/src/AssistantCloudThreadMessages.test.ts](packages/cloud/src/AssistantCloudThreadMessages.test.ts)
- [packages/cloud/src/AssistantCloudThreadMessages.ts](packages/cloud/src/AssistantCloudThreadMessages.ts)
- [packages/cloud/src/AssistantCloudThreads.test.ts](packages/cloud/src/AssistantCloudThreads.test.ts)
- [packages/cloud/src/AssistantCloudThreads.ts](packages/cloud/src/AssistantCloudThreads.ts)
- [packages/cloud/src/cloudResponse.test.ts](packages/cloud/src/cloudResponse.test.ts)
- [packages/cloud/src/cloudResponse.ts](packages/cloud/src/cloudResponse.ts)
- [packages/cloud/src/tests/AssistantCloudAPI.test.ts](packages/cloud/src/tests/AssistantCloudAPI.test.ts)
- [packages/cloud/src/tests/AssistantCloudAuthStrategy.test.ts](packages/cloud/src/tests/AssistantCloudAuthStrategy.test.ts)
- [packages/cloud/src/tests/AssistantCloudRuns.test.ts](packages/cloud/src/tests/AssistantCloudRuns.test.ts)
- [packages/cloud/src/tests/setup.ts](packages/cloud/src/tests/setup.ts)
- [packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.test.tsx](packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.test.tsx)
- [packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.ts](packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.ts)

</details>



Assistant Cloud is an optional managed service integration for the `assistant-ui` ecosystem that provides production-grade chat persistence, thread management, analytics, telemetry, and deep observability. It enables developers to offload durable data storage, telemetry reporting, thread history, and analytics tooling to a scalable cloud backend.

---

## Core Architecture and API

The Assistant Cloud integration revolves around the `AssistantCloud` client class, which aggregates scoped service clients for interacting with threads, messages, telemetry, runs, and files.

### AssistantCloud API Components

- **`AssistantCloud`**: The primary SDK client that applications instantiate.
- **`AssistantCloudAPI`**: Handles REST API requests, including header management, query serialization, and error handling [packages/cloud/src/AssistantCloudAPI.ts:73-170]().
- **`AssistantCloudAuthStrategy`**: Interface abstracting authentication strategies for JWT tokens, API keys, and anonymous access [packages/cloud/src/AssistantCloudAuthStrategy.ts:7-11]().

```mermaid
classDiagram
    class AssistantCloud {
        +threads: AssistantCloudThreads
        +runs: AssistantCloudRuns
        +files: AssistantCloudFiles
        +telemetry: AssistantCloudTelemetryConfig
    }
    class AssistantCloudAPI {
        -_auth: AssistantCloudAuthStrategy
        -_baseUrl: string
        +makeRawRequest(endpoint, options)
        +makeRequest(endpoint, options)
        +initializeAuth()
    }
    class AssistantCloudAuthStrategy {
        <<interface>>
        +getAuthHeaders()
        +readAuthHeaders(headers)
    }
    AssistantCloud *-- AssistantCloudAPI
    AssistantCloudAPI *-- AssistantCloudAuthStrategy
    AssistantCloudAuthStrategy <|-- AssistantCloudJWTAuthStrategy
    AssistantCloudAuthStrategy <|-- AssistantCloudAPIKeyAuthStrategy
    AssistantCloudAuthStrategy <|-- AssistantCloudAnonymousAuthStrategy
```

The API client performs asynchronous request header attachment for auth data, merges configurations, and transparently handles response headers for token refresh [packages/cloud/src/AssistantCloudAPI.ts:108-138]().

Sources: [packages/cloud/src/AssistantCloudAPI.ts:73-170](), [packages/cloud/src/AssistantCloudAuthStrategy.ts:1-6]()

---

## Thread and Message Persistence

### AssistantCloudThreads

The `AssistantCloudThreads` class manages thread lifecycle APIs, supporting listing, retrieving, creating, updating, and deleting threads. These operations map directly to the `/threads` REST endpoints [packages/cloud/src/AssistantCloudThreads.ts:78-138]().

- **`list`**: Retrieves a collection of threads, supporting filters for `is_archived` [packages/cloud/src/AssistantCloudThreads.ts:88-106]().
- **`create`**: Initializes a new thread record with optional `external_id` and `metadata` [packages/cloud/src/AssistantCloudThreads.ts:117-121]().

### AssistantCloudThreadMessages

Within a thread, messages are managed by `AssistantCloudThreadMessages`. This sub-client supports creating new messages with optional branching via `parent_id`, enabling conversational tree structures [packages/cloud/src/AssistantCloudThreads.ts:85]().

### Message Format (`aui/v0`)

Assistant Cloud stores messages in the standardized `aui/v0` format. This schema ensures consistent data structures for chat persistence across different runtimes. Conversion is handled by `auiV0Encode` and `auiV0Decode` [packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.ts:15]().

**Diagram: Conversion from ThreadMessage to AuiV0Message**

```mermaid
graph TD
    A["ThreadMessage (@assistant-ui/core)"] --> B["auiV0Encode()"]
    B --> C["AuiV0Message (Cloud Storage)"]

    subgraph "AuiV0Message Structure"
        C -- "role" --> C_role["'user' | 'assistant' | 'system'"]
        C -- "content" --> C_content["Array<AuiV0MessagePart>"]
        C -- "attachments" --> C_attachments["Array<AuiV0Attachment>"]
        C -- "metadata" --> C_metadata["Object (usage, modelId)"]
    end

    subgraph "Part Types"
        C_content --> C_text["type: 'text'"]
        C_content --> C_reasoning["type: 'reasoning'"]
        C_content --> C_tool["type: 'tool-call'"]
    end
```

Sources: [packages/cloud/src/AssistantCloudAPI.ts:104-155](), [packages/cloud/src/AssistantCloudThreads.ts:53-76](), [packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.ts:142-156]()

---

## AI SDK Integration (`@assistant-ui/cloud-ai-sdk`)

The `@assistant-ui/cloud-ai-sdk` package provides React hooks and core classes to integrate Assistant Cloud persistence with Vercel AI SDK chat applications.

### `useThreads` Hook

The `useThreads` hook provides a reactive interface for managing cloud threads. It handles fetching the thread list, creating new threads, and managing archival states [packages/cloud-ai-sdk/src/threads/useThreads.ts:37-250]().

- **`refresh`**: Fetches the latest threads from `cloud.threads.list`. It supports atomic updates and preserves the list on failure [packages/cloud-ai-sdk/src/threads/useThreads.ts:121-211]().
- **`create`**: Initiates a new thread via `cloud.threads.create` [packages/cloud-ai-sdk/src/threads/useThreads.ts:285-305]().
- **`deleteThread`**: Removes a thread and updates local selection state [packages/cloud-ai-sdk/src/threads/useThreads.ts:307-327]().

### `CloudChatCore`

`CloudChatCore` manages the bridge between the AI SDK's `Chat` instance and Assistant Cloud persistence [packages/cloud-ai-sdk/src/core/CloudChatCore.ts:26-226]().

- **`persistChatMessages`**: Saves messages to the cloud after a chat completion or user input [packages/cloud-ai-sdk/src/core/CloudChatCore.ts:90-124]().
- **`onFinish` Wrapping**: Intercepts the AI SDK's `onFinish` callback to trigger persistence and telemetry reporting [packages/cloud-ai-sdk/src/core/CloudChatCore.ts:197-207]().
- **`ensureThreadId`**: Lazily creates a cloud thread if one does not exist for the current session [packages/cloud-ai-sdk/src/core/CloudChatCore.ts:52-71]().

Sources: [packages/cloud-ai-sdk/src/threads/useThreads.ts:37-250](), [packages/cloud-ai-sdk/src/core/CloudChatCore.ts:26-226]()

---

## Telemetry and Observability

Assistant Cloud includes telemetry for performance monitoring and usage analytics without capturing sensitive message content.

### Run Reporting

Telemetry data is automatically reported after assistant messages are saved. This is managed by the `AssistantCloudThreadHistoryAdapter` in the core runtime [packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.ts:115-131](). It extracts run metadata including:
- **Run Status**: Success, error, or incomplete.
- **Token Usage**: Captured from message metadata.
- **Tool Calls**: Metadata about tools invoked during the run [packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.ts:193-217]().

### Telemetry Configuration

Developers can filter or enrich reports using the `beforeReport` hook in `AssistantCloudConfig` [packages/cloud/src/AssistantCloudAPI.ts:9-19]().

```ts
// packages/cloud/src/AssistantCloudAPI.ts:9-19
export type AssistantCloudTelemetryConfig = {
  enabled?: boolean;
  beforeReport?: (
    report: AssistantCloudRunReport,
  ) => AssistantCloudRunReport | null;
};
```

Sources: [packages/cloud/src/AssistantCloudAPI.ts:9-49](), [packages/core/src/react/runtimes/cloud/AssistantCloudThreadHistoryAdapter.ts:153-156]()

---

## Authorization Strategies

Assistant Cloud supports multiple authentication modes via `AssistantCloudAuthStrategy` [packages/cloud/src/AssistantCloudAPI.ts:77-98]().

| Strategy | Config Key | Use Case |
| :--- | :--- | :--- |
| **JWT** | `authToken` | Authenticated browser apps (Clerk, Auth0) [packages/cloud/src/AssistantCloudAPI.ts:78-80](). |
| **API Key** | `apiKey` | Server-to-server communication [packages/cloud/src/AssistantCloudAPI.ts:81-89](). |
| **Anonymous** | `anonymous` | Session-based persistence for public demos. Uses `localStorage` to persist refresh tokens [packages/cloud/src/AssistantCloudAuthStrategy.ts:250-320](). |

### Authorization Flow

```mermaid
sequenceDiagram
    participant App as "React Application"
    participant API as "AssistantCloudAPI"
    participant Auth as "AssistantCloudAuthStrategy"
    participant Cloud as "Assistant Cloud Backend"

    App->>API: makeRawRequest('/threads')
    API->>Auth: getAuthHeaders()
    Auth-->>API: { Authorization: 'Bearer ...', 'Aui-User-Id': '...' }
    API->>Cloud: fetch(url, { headers })
    Cloud-->>API: HTTP 200 (JSON)
    API->>Auth: readAuthHeaders(response.headers)
    API-->>App: Parsed Data
```

Sources: [packages/cloud/src/AssistantCloudAPI.ts:73-116](), [packages/cloud/src/AssistantCloudAuthStrategy.ts:93-250](), [packages/cloud/src/tests/AssistantCloudAuthStrategy.test.ts:78-88]()

---

# Page: Developer Tools and CLI

# Developer Tools and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/create-assistant-ui/CHANGELOG.md](packages/create-assistant-ui/CHANGELOG.md)
- [packages/create-assistant-ui/package.json](packages/create-assistant-ui/package.json)
- [packages/react-devtools/package.json](packages/react-devtools/package.json)

</details>



This section documents the developer tooling ecosystem that supports the assistant-ui framework, including the CLI for project scaffolding and component installation, codemods for version migrations, the registry system for distributing components, and evaluation harnesses for agent guidance.

For detailed usage of specific CLI commands, see [CLI Tool (assistant-ui)](#7.1). For migration workflows, see [Codemods and Migration Tools](#7.2). For registry architecture details, see [Component Registry System](#7.3). For the browser extension and documentation server, see [DevTools and MCP Docs Server](#7.4). For the prompt evaluation framework and agent skills, see [Prompt Evals and Agent Guidance](#7.5).

## Overview

The developer tools ecosystem consists of five main components:

| Component           | Package                           | Purpose                                                     |
|---------------------|---------------------------------|-------------------------------------------------------------|
| **CLI Tool**        | `assistant-ui`                  | Project scaffolding, component installation, MCP setup, agent launcher, and diagnostics [packages/cli/package.json:2-19]() |
| **Create Wrapper**  | `create-assistant-ui`           | Convenience wrapper that delegates to `assistant-ui create` [packages/create-assistant-ui/package.json:2-31]() |
| **Component Registry** | `apps/registry`                | shadcn/ui-style component distribution system [packages/cli/CHANGELOG.md:65-67]() |
| **DevTools**        | `@assistant-ui/react-devtools`  | Browser extension and React components for state inspection [packages/react-devtools/package.json:2-10]() |
| **Agent Launcher**  | `@assistant-ui/agent-launcher`  | Logic for launching coding agents with specialized skills [packages/cli/package.json:35-35]() |

This suite equips developers to scaffold new projects, add components easily, migrate codebases, inspect runtime state via DevTools, configure MCP servers, and author or test specialized agent behaviors (skills).

Sources: [packages/cli/package.json:1-73](), [packages/create-assistant-ui/package.json:1-51](), [packages/react-devtools/package.json:1-11]()

## CLI Architecture

The `assistant-ui` CLI is the primary command-line interface tool that coordinates project scaffolding, initialization in existing projects, component installation, code upgrades, diagnostics, and agent launching. It is implemented using the `commander` framework [packages/cli/package.json:39-39]() for declarative command definitions and enables both interactive and non-interactive workflows.

### From Natural Language Command to Code Entities

```mermaid
graph TB
    subgraph "Entry Points"
        MainCLI["assistant-ui CLI<br/>bin/assistant-ui.js"]
    end
    
    subgraph "CLI Commands (Commander)"
        CreateCmd["'create' command<br/>Scaffolding"]
        InitCmd["'init' command<br/>Project setup"]
        AddCmd["'add' command<br/>Component install"]
        MCPCmd["'mcp' command<br/>MCP server config"]
        AgentCmd["'agent' command<br/>Claude Code launcher"]
        UpdateCmd["'update' command<br/>Pkg updates"]
        UpgradeCmd["'upgrade' command<br/>Codemods"]
        InfoCmd["'info' command<br/>Diagnostics"]
    end
    
    subgraph "Core Utilities & Dependencies"
        Giget["'giget'<br/>Template download"]
        Clack["'@clack/prompts'<br/>Interactive UI"]
        JSCodeshift["'jscodeshift'<br/>AST transforms"]
        DetectPM["'detect-package-manager'<br/>PM detection"]
        CrossSpawn["'cross-spawn'<br/>Process execution"]
    end
    
    subgraph "External Integrations"
        Registry["'apps/registry'<br/>Component source"]
        GitHub["GitHub monorepo<br/>Source of truth"]
        AgentLauncher["'@assistant-ui/agent-launcher'<br/>Agent logic"]
    end
    
    MainCLI --> CreateCmd
    MainCLI --> InitCmd
    MainCLI --> AddCmd
    MainCLI --> MCPCmd
    MainCLI --> AgentCmd
    MainCLI --> UpdateCmd
    MainCLI --> UpgradeCmd
    MainCLI --> InfoCmd
    
    CreateCmd --> Giget
    CreateCmd --> Clack
    InitCmd --> Giget
    InitCmd --> Clack
    AddCmd --> Registry
    MCPCmd --> Clack
    AgentCmd --> AgentLauncher
    UpdateCmd --> Registry
    UpgradeCmd --> JSCodeshift
    
    CreateCmd --> DetectPM
    InitCmd --> DetectPM
    
    CreateCmd --> CrossSpawn
    InitCmd --> CrossSpawn
    
    Giget --> GitHub
```

- The CLI binary entry point `bin/assistant-ui.js` [packages/cli/package.json:18-18]() coordinates all commands.
- Commands like `create` and `init` use `giget` [packages/cli/package.json:43-43]() to download templates/examples from the GitHub monorepo.
- Interactive prompts use `@clack/prompts` [packages/cli/package.json:36-36]() for UI appeal and usability.
- `cross-spawn` [packages/cli/package.json:40-40]() handles sub-processes for package installs or scaffolding tasks.
- `jscodeshift` [packages/cli/package.json:45-45]() supports codemod `upgrade` commands to migrate codebases, such as the `v0-15/aui-accessor-calls-to-properties` transform [packages/cli/CHANGELOG.md:38-38]().
- The `agent` command launches AI coding agents via `@assistant-ui/agent-launcher` [packages/cli/package.json:35-35]().

Sources: [packages/cli/package.json:34-48](), [packages/cli/CHANGELOG.md:21-79]()

## Command Overview

### Command Matrix

The `assistant-ui` CLI provides a comprehensive suite of commands for building, maintaining, and debugging assistant-ui projects.

| Command   | Purpose                                  | Interactive | Reference |
|-----------|------------------------------------------|-------------|-----------|
| `create`  | Scaffold new project from templates/examples | ✓           | [packages/cli/CHANGELOG.md:9-9]() |
| `init`    | Initialize assistant-ui in existing projects | ✓           | [packages/cli/CHANGELOG.md:65-65]() |
| `add`     | Install components from the registry      | ✓           | [packages/cli/CHANGELOG.md:67-67]() |
| `mcp`     | Configure MCP server for IDE integration  | ✓           | [packages/cli/CHANGELOG.md:73-73]() |
| `agent`   | Launch specialized coding agents          | ✓           | [packages/cli/package.json:35-35]() |
| `update`  | Update assistant-ui packages and validate | —           | [packages/cli/CHANGELOG.md:13-13]() |
| `upgrade` | Run migration codemods using jscodeshift  | —           | [packages/cli/CHANGELOG.md:38-38]() |
| `info`    | Print environment and version info        | —           | [packages/cli/CHANGELOG.md:21-21]() |

Sources: [packages/cli/package.json:1-73](), [packages/cli/CHANGELOG.md:7-80]()

### Template and Example Scaffolding

Templates and examples are sourced from the monorepo via the `giget` downloader.

```mermaid
graph LR
    subgraph "CLI Scaffolding"
        CreateCmd["'create' / 'init'"]
        Giget["'giget' downloader"]
    end
    
    subgraph "Template Sources"
        Templates["Templates<br/>(Core starters)"]
        Examples["Examples<br/>(Feature demos)"]
    end
    
    subgraph "Available Examples"
        WithResumable["'with-resumable-stream'"]
        WithOpenUI["'with-openui'"]
        WithVoice["'voice' & 'interactables'"]
    end
    
    subgraph "Monorepo Code Space"
        RepoDir["GitHub: assistant-ui/assistant-ui"]
    end
    
    CreateCmd --> Templates
    CreateCmd --> Examples
    
    Examples --> WithResumable
    Examples --> WithOpenUI
    Examples --> WithVoice
    
    Templates --> Giget
    Examples --> Giget
    
    Giget --> RepoDir
```

- The CLI supports various styles including `base-` flavored registry components during `init` [packages/cli/CHANGELOG.md:65-67]().
- Examples such as `with-resumable-stream` [packages/cli/CHANGELOG.md:75-75]() and `with-openui` [packages/cli/CHANGELOG.md:9-9]() showcase specific integrations.
- To support usage outside the monorepo, workspace path aliases (like `@/components/ui/base/*`) are stripped during project materialization to prevent dangling references [packages/cli/CHANGELOG.md:77-79]().
- The `create` flow handles `tsconfig` sanitization and accepts JSONC syntax for configuration files [packages/cli/CHANGELOG.md:50-50], [packages/cli/CHANGELOG.md:80-80]().

Sources: [packages/cli/CHANGELOG.md:9-80](), [packages/cli/package.json:43-46]()

## Diagnostics and DevTools

- The CLI helps diagnose duplicate package installations and validates peer dependency versions using proper SemVer rules [packages/cli/CHANGELOG.md:52-54], [packages/cli/CHANGELOG.md:71-71]().
- The `info` command includes the running CLI version and identifies declared `assistant-ui` packages in the project [packages/cli/CHANGELOG.md:44-44], [packages/cli/CHANGELOG.md:69-69]().
- The CLI includes enhanced error messaging for MCP installation/configuration parsing to guide users in setup [packages/cli/CHANGELOG.md:73-73]().
- `@assistant-ui/react-devtools` provides specialized React development tools for debugging and state inspection [packages/react-devtools/package.json:2-10]().

Sources: [packages/cli/CHANGELOG.md:7-80](), [packages/react-devtools/package.json:1-80]()

## Related Documentation

- For command-line usage and user-focused examples, see [CLI Tool (assistant-ui)](#7.1)
- For code migration workflows and codemod usage, see [Codemods and Migration Tools](#7.2)
- For registry insights and component packaging, see [Component Registry System](#7.3)
- For development tooling including the DevTools browser extension and MCP server, see [DevTools and MCP Docs Server](#7.4)
- For evaluation of agent guidance and prompt testing, see [Prompt Evals and Agent Guidance](#7.5)

---

This page provides a high-level view of the developer tooling landscape for assistant-ui, enabling developers to efficiently bootstrap projects, migrate codebases, inspect running state, distribute components, and test AI agent skills.

Sources:  
[packages/cli/package.json:1-73](),  
[packages/create-assistant-ui/package.json:1-51](),  
[packages/cli/CHANGELOG.md:7-80](),
[packages/react-devtools/package.json:1-80]()

---

# Page: CLI Tool (assistant-ui)

# CLI Tool (assistant-ui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-surface/assistant-ui.ts](api-surface/assistant-ui.ts)
- [api-surface/create-assistant-ui.ts](api-surface/create-assistant-ui.ts)
- [apps/docs/content/docs/tools/openui.mdx](apps/docs/content/docs/tools/openui.mdx)
- [examples/with-openui/README.md](examples/with-openui/README.md)
- [examples/with-openui/package.json](examples/with-openui/package.json)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/plugin/skills/assistant-ui/SKILL.md](packages/cli/plugin/skills/assistant-ui/SKILL.md)
- [packages/cli/src/commands/add.ts](packages/cli/src/commands/add.ts)
- [packages/cli/src/commands/create.ts](packages/cli/src/commands/create.ts)
- [packages/cli/src/commands/doctor.ts](packages/cli/src/commands/doctor.ts)
- [packages/cli/src/commands/info.ts](packages/cli/src/commands/info.ts)
- [packages/cli/src/commands/init.ts](packages/cli/src/commands/init.ts)
- [packages/cli/src/commands/update.ts](packages/cli/src/commands/update.ts)
- [packages/cli/src/lib/create-project.ts](packages/cli/src/lib/create-project.ts)
- [packages/cli/src/lib/utils/package-json.ts](packages/cli/src/lib/utils/package-json.ts)
- [packages/cli/src/lib/utils/registry.test.ts](packages/cli/src/lib/utils/registry.test.ts)
- [packages/cli/src/lib/utils/registry.ts](packages/cli/src/lib/utils/registry.ts)
- [packages/cli/src/lib/utils/workspace.ts](packages/cli/src/lib/utils/workspace.ts)
- [packages/cli/test/commands/add.test.ts](packages/cli/test/commands/add.test.ts)
- [packages/cli/test/commands/create.test.ts](packages/cli/test/commands/create.test.ts)
- [packages/cli/test/commands/doctor.test.ts](packages/cli/test/commands/doctor.test.ts)
- [packages/cli/test/commands/info.test.ts](packages/cli/test/commands/info.test.ts)
- [packages/cli/test/commands/init.test.ts](packages/cli/test/commands/init.test.ts)
- [packages/cli/test/commands/update.test.ts](packages/cli/test/commands/update.test.ts)
- [packages/cli/test/lib/create-project.test.ts](packages/cli/test/lib/create-project.test.ts)
- [packages/cli/vitest.config.ts](packages/cli/vitest.config.ts)
- [packages/create-assistant-ui/CHANGELOG.md](packages/create-assistant-ui/CHANGELOG.md)
- [packages/create-assistant-ui/README.md](packages/create-assistant-ui/README.md)
- [packages/create-assistant-ui/package.json](packages/create-assistant-ui/package.json)
- [packages/create-assistant-ui/src/index.ts](packages/create-assistant-ui/src/index.ts)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This page documents the `assistant-ui` CLI package (`packages/cli`), which provides a comprehensive toolkit for managing `assistant-ui` projects via the command line. It supports project scaffolding, template and example selection, component installation, dependency updates, diagnostics, and MCP server configuration for IDE integrations. The CLI aims to streamline developer workflows around assistant-ui apps.

For related developer tooling, see [Codemods and Migration Tools (7.2)]() and [Component Registry System (7.3)]().

---

## Overview

The CLI is distributed as the npm package `assistant-ui` [packages/cli/package.json:2-19](). It is designed for easy invocation without global installation, commonly via `npx`:

```bash
npx assistant-ui@latest <command> [options]
```

The entry point script is `bin/assistant-ui.js`, launching the core program built in `src/index.ts` [packages/cli/package.json:17-19]().

| Command    | Description                                                  |
|------------|--------------------------------------------------------------|
| `create`   | Scaffold a new project from templates or examples            |
| `init`     | Initialize assistant-ui in existing projects or forward to `create`|
| `add`      | Add specific UI components via the shadcn registry           |
| `mcp`      | Configure MCP server integration for IDEs                    |
| `agent`    | Launch configured AI agents such as Claude Code              |
| `update`   | Upgrade installed `@assistant-ui/*` package dependencies     |
| `info`     | Print environment and dependency information                  |
| `doctor`   | Diagnose package duplicates and version conflicts             |

This page explains each command in detail.

---

## CLI Command Architecture

The CLI is structured in a modular fashion:

- Command handlers are defined under `src/commands`, each exporting a `commander` command.
- Shared logic like project scaffolding, package manager detection, and component management resides in `src/lib`.
- Execution often involves invoking `shadcn` commands (`init`, `add`) as subprocesses for UI component installation.
- Package manager commands are normalized for cross-platform compatibility via utility functions.

### Diagram: CLI Commands and Core Code Entities

```mermaid
graph TD
    subgraph CLI_Entry["CLI Entry"]
        index["index.ts (runCli)"]
    end

    subgraph Commands["Command Handlers"]
        create_cmd["commands/create.ts (create)"]
        init_cmd["commands/init.ts (init)"]
        add_cmd["commands/add.ts (add)"]
        mcp_cmd["commands/mcp.ts (mcp)"]
        agent_cmd["commands/agent.ts (agent)"]
        update_cmd["commands/update.ts (update)"]
        info_cmd["commands/info.ts (info)"]
        doctor_cmd["commands/doctor.ts (doctor)"]
    end

    subgraph Lib["Library Logic"]
        create_proj["lib/create-project.ts (transformProject, downloadProject, scaffoldProject)"]
        run_spawn["lib/run-spawn.ts (runSpawn)"]
        logger_lib["lib/utils/logger.ts (logger)"]
        pkg_manager["lib/create-project.ts (resolvePackageManager, dlxCommand)"]
        registry_utils["lib/utils/registry.ts (resolveRegistryItemUrl)"]
        agent_skill["lib/agent-skill.ts (buildSkillsAddCommand)"]
        workspace_utils["lib/utils/workspace.ts (findWorkspaceRoot)"]
    end

    index --> create_cmd
    index --> init_cmd
    index --> add_cmd
    index --> mcp_cmd
    index --> agent_cmd
    index --> update_cmd
    index --> info_cmd
    index --> doctor_cmd

    create_cmd --> create_proj
    create_cmd --> run_spawn
    create_cmd --> agent_skill

    init_cmd --> create_cmd
    init_cmd --> run_spawn
    init_cmd --> registry_utils
    init_cmd --> pkg_manager

    add_cmd --> run_spawn
    add_cmd --> pkg_manager
    add_cmd --> registry_utils

    info_cmd --> workspace_utils
    info_cmd --> logger_lib

    doctor_cmd --> workspace_utils
    doctor_cmd --> logger_lib
```

**Sources:**  
[packages/cli/package.json:2-19](),  
[packages/cli/src/commands/create.ts:32-263](),  
[packages/cli/src/commands/init.ts:43-146](),  
[packages/cli/src/lib/create-project.ts:16-255](),  
[packages/cli/src/lib/run-spawn.ts:1-10](),  
[packages/cli/src/lib/utils/registry.ts:1-43](),  
[packages/cli/src/lib/utils/workspace.ts:1-34](),  
[packages/cli/src/commands/info.ts:1-250](),
[packages/cli/CHANGELOG.md:3-80]()

---

## `create` — Project Scaffolding and Template Selection

The `create` command scaffolds a new project by downloading templates or example apps from the assistant-ui GitHub repository. It automates fetching the scaffold, transforming configs, and installing dependencies.

### Command Usage

```bash
npx assistant-ui create [project-directory] [options]
```

### Templates and Examples

The CLI maintains a curated list of templates and examples under the `PROJECT_METADATA` array [packages/cli/src/commands/create.ts:32-263]():

| Category | Name          | Description                                   |
|----------|---------------|-----------------------------------------------|
| Template | `default`     | Default template with Vercel AI SDK           |
| Template | `minimal`     | Bare-bones starting point                      |
| Template | `cloud`       | Cloud-backed persistence starter               |
| Template | `cloud-clerk` | Cloud starter with Clerk authentication        |
| Template | `langchain`   | LangGraph starter with react-langchain adapter |
| Template | `mcp`         | MCP Tools and MCP Apps renderer starter        |
| Template | `eve`         | Eve agent + Next.js starter                     |
| Example  | `with-ai-sdk-v7` | Vercel AI SDK v7 integration example         |
| Example  | `with-livekit`| Realtime voice with LiveKit                    |
| Example  | `with-resumable-stream` | Resumable LLM stream example            |
| Example  | `with-expo`   | Expo / React Native example                     |

The user may specify the template or example via flags:

- `-t, --template <name>`
- `-e, --example <name>`
- Or use a preset string: `-p, --preset <name-or-url>` [packages/cli/src/commands/create.ts:1-263]().

### Scaffolding Process

1. **Resolving Project Source**:  
   Using the selected template or example metadata, the CLI downloads the scaffold from GitHub (optionally pinned to a release tag resolved by `resolveLatestReleaseRef()`) [packages/cli/src/lib/create-project.ts:80-95, 99-146]().
2. **Local Copy or GitHub Download**:  
   If running locally in the repository, the scaffold is copied from the local filesystem excluding artifact directories like `node_modules` or `.next` [packages/cli/src/lib/create-project.ts:148-186]().
3. **Transformations**:  
   - The `package.json` is transformed to rename the project and convert workspace dependencies to resolved versions [packages/cli/src/lib/create-project.ts:222]().  
   - TypeScript config (supporting JSONC) and CSS files are adjusted [packages/cli/src/lib/create-project.ts:225-226]().
   - Dependency installation is performed using the detected package manager [packages/cli/src/lib/create-project.ts:239-241]().
4. **Component Installation**:  
   If the scaffold uses components fetched from the registry, the CLI runs `shadcn add` commands to fetch and install required components matching the project's style [packages/cli/src/lib/create-project.ts:231-252]().
5. **Agent Skills Prompt**:  
   After scaffolding, the CLI optionally offers to install agent skills via the `buildSkillsAddCommand` [packages/cli/src/commands/create.ts:18-21]().

---

## `init` — Initialize assistant-ui in an Existing Project

The `init` command sets up assistant-ui in an existing codebase.

### Core Behavior

- Detects the target directory and checks if a `package.json` is present [packages/cli/src/commands/init.ts:80-81]().
- If no `package.json` is found or `--preset` is specified, it forwards to the `create` command [packages/cli/src/commands/init.ts:83-99]().
- If an existing project is detected, it runs a two-step plan:
  1. Run `shadcn@latest init` with flags.
  2. Run `shadcn@latest add <registry-url>` to install default components [packages/cli/src/commands/init.ts:22-35, 123-132]().

### Diagram: init Command Logic Space to Code Space

```mermaid
graph LR
    subgraph Logic["Natural Language Logic"]
        Setup["1. Setup shadcn base"]
        InstallAUI["2. Install assistant-ui components"]
        Forward["3. Handle new project"]
    end

    subgraph Code["Code Entity Space"]
        init_func["init (src/commands/init.ts)"]
        plan_func["createExistingProjectInitPlan"]
        create_cmd["create (src/commands/create.ts)"]
        spawn_util["runSpawn (src/lib/run-spawn.ts)"]
        reg_util["resolveQuickStartRegistryUrl"]
    end

    Setup --> plan_func
    plan_func --> spawn_util
    InstallAUI --> reg_util
    reg_util --> spawn_util
    Forward --> create_cmd
    init_func --> plan_func
    init_func --> create_cmd
```

**Sources:**  
[packages/cli/src/commands/init.ts:1-146](),  
[packages/cli/src/lib/run-spawn.ts:1-10](),  
[packages/cli/src/lib/utils/registry.ts:1-43]()

---

## `add` — Add Components to Existing Project

The `add` command installs individual shadcn-style UI components to an existing assistant-ui project.

### Usage

```bash
npx assistant-ui add <component> [<component> ...] [options]
```

### Key Features

- Resolves registry URLs for the components [packages/cli/src/lib/utils/registry.ts:6-7]().
- Runs `shadcn@latest add` CLI under the hood to perform installation [packages/cli/src/commands/add.ts:37-38]().
- Supports skipping prompts (`--yes`) and overwriting files (`--overwrite`) [packages/cli/src/commands/add.ts:54-55]().

---

## `mcp` — MCP Server Configuration for IDEs

The `mcp` command configures the Model Context Protocol (MCP) server, integrating AI capabilities into IDEs like Cursor or VSCode.

- MCP allows IDEs to communicate with multi-agent systems.
- The command handles parsing and validating MCP install configurations, emitting helpful error messages for common issues [packages/cli/CHANGELOG.md:73]().

---

## `agent` — AI Agent Launcher

The `agent` command serves as a launcher for AI agents powered by assistant-ui skills.

- It employs the `@assistant-ui/agent-launcher` package [packages/cli/package.json:35]().
- Supports advanced capabilities via skills definition, leveraging the assistant-ui skill infrastructure [packages/cli/CHANGELOG.md:15-16]().

---

## `update` — Upgrade `@assistant-ui` Packages

The `update` command assists developers in keeping their `@assistant-ui/*` dependencies up to date.

- Scans the project's `package.json` for installed assistant-ui packages.
- Resolves latest versions and updates ranges.
- Provides error diagnostics if `package.json` is invalid [packages/cli/CHANGELOG.md:21]().

---

## `info` — Environment and Package Diagnostics

The `info` command outputs detailed diagnostics helpful for bug reports.

### Information Collected

- CLI, Node.js, and OS details [packages/cli/src/commands/info.ts:161-196]().
- Framework detection (Next.js, Expo, Vite, etc.) [packages/cli/src/commands/info.ts:137-159]().
- Installed `@assistant-ui/*` packages and requested ranges [packages/cli/src/commands/info.ts:105-113]().
- Discourages direct installation of internal packages like `@assistant-ui/core` [packages/cli/src/commands/info.ts:61-65]().
- Verifies peer dependency compatibility using semver [packages/cli/src/commands/info.ts:210-222]().

---

## `doctor` — Diagnostics and Troubleshooting

The `doctor` command diagnoses package duplication and version conflicts.

- Detects multiple versions of the same package installed.
- Flags outdated packages relative to latest versions.
- Handles pre-release version comparison using full SemVer rules [packages/cli/src/commands/info.ts:210-222]().
- Recognizes monorepo hoisting patterns to avoid false positives [packages/cli/CHANGELOG.md:52-54]().

---

## Implementation Highlights

### Cross-Platform Execution

- The CLI uses `runSpawn` to execute shell commands reliably across platforms [packages/cli/src/lib/run-spawn.ts:1-10]().

### Package Manager Resolution

- Determines preference via flags (`--use-npm`), then `npm_config_user_agent`, then filesystem detection via `detect-package-manager` [packages/cli/src/lib/create-project.ts:56-67, 189-211]().

### Release Tag Resolution

- Fetches the latest GitHub release tag with authenticated API requests using environment tokens (`GIGET_AUTH`, `GITHUB_TOKEN`, `GH_TOKEN`) [packages/cli/src/lib/create-project.ts:69-95]().

**Sources:**  
[packages/cli/package.json:1-73](),  
[packages/cli/src/commands/create.ts:1-263](),  
[packages/cli/src/commands/init.ts:1-146](),  
[packages/cli/src/commands/info.ts:1-250](),  
[packages/cli/src/commands/add.ts:1-105](),  
[packages/cli/src/lib/create-project.ts:1-255](),  
[packages/cli/src/lib/run-spawn.ts:1-10](),  
[packages/cli/src/lib/utils/registry.ts:1-43](),  
[packages/cli/CHANGELOG.md:1-80]()

---

# Page: Codemods and Migration Tools

# Codemods and Migration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/(reference)/meta.json](apps/docs/content/docs/(reference)/meta.json)
- [apps/docs/content/docs/guides/context-api.mdx](apps/docs/content/docs/guides/context-api.mdx)
- [apps/docs/content/docs/guides/editing.mdx](apps/docs/content/docs/guides/editing.mdx)
- [apps/docs/content/docs/guides/latex.mdx](apps/docs/content/docs/guides/latex.mdx)
- [apps/docs/content/docs/guides/message-timing.mdx](apps/docs/content/docs/guides/message-timing.mdx)
- [apps/docs/content/docs/guides/quoting.mdx](apps/docs/content/docs/guides/quoting.mdx)
- [apps/docs/content/docs/guides/speech.mdx](apps/docs/content/docs/guides/speech.mdx)
- [apps/docs/content/docs/migrations/deprecation-policy.mdx](apps/docs/content/docs/migrations/deprecation-policy.mdx)
- [apps/docs/content/docs/migrations/index.mdx](apps/docs/content/docs/migrations/index.mdx)
- [apps/docs/content/docs/migrations/meta.json](apps/docs/content/docs/migrations/meta.json)
- [apps/docs/content/docs/migrations/react-compatibility.mdx](apps/docs/content/docs/migrations/react-compatibility.mdx)
- [apps/docs/content/docs/migrations/react-langgraph-v0-7.mdx](apps/docs/content/docs/migrations/react-langgraph-v0-7.mdx)
- [apps/docs/content/docs/migrations/v0-11.mdx](apps/docs/content/docs/migrations/v0-11.mdx)
- [apps/docs/content/docs/migrations/v0-12.mdx](apps/docs/content/docs/migrations/v0-12.mdx)
- [apps/docs/content/docs/migrations/v0-14.mdx](apps/docs/content/docs/migrations/v0-14.mdx)
- [packages/cli/src/codemods/v0-8/ui-package-split.ts](packages/cli/src/codemods/v0-8/ui-package-split.ts)
- [packages/cli/src/commands/upgrade.ts](packages/cli/src/commands/upgrade.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/install-ai-sdk-lib.ts](packages/cli/src/lib/install-ai-sdk-lib.ts)
- [packages/cli/src/lib/install-edge-lib.ts](packages/cli/src/lib/install-edge-lib.ts)
- [packages/cli/src/lib/transform.ts](packages/cli/src/lib/transform.ts)
- [packages/cli/src/lib/upgrade.ts](packages/cli/src/lib/upgrade.ts)
- [packages/cli/src/run.test.ts](packages/cli/src/run.test.ts)
- [packages/cli/src/run.ts](packages/cli/src/run.ts)
- [packages/cli/test/commands/upgrade.test.ts](packages/cli/test/commands/upgrade.test.ts)
- [packages/cli/test/lib/upgrade.test.ts](packages/cli/test/lib/upgrade.test.ts)

</details>



This document explains the codemod system in `assistant-ui`, which provides automated code transformations for migrating between major versions and refactoring codebases to use newer API patterns. Codemods help developers update their code when breaking changes are introduced across releases.

---

## Overview

The `assistant-ui` CLI includes a codemod system built on `jscodeshift`, a toolkit for running transformations over JavaScript/TypeScript codebases. The system is designed to minimize manual refactoring by parsing code into Abstract Syntax Trees (ASTs) and applying precise modifications.

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **AST-based transformations** | Parses code into ASTs for precise modifications using `jscodeshift` [packages/cli/src/lib/transform.ts:57-65](). |
| **Version migrations** | Automates breaking API changes from v0.7 through v0.15 [packages/cli/src/lib/upgrade.ts:9-16](). |
| **Dependency Management** | Automatically prompts to install new packages like `@assistant-ui/react-ai-sdk` if new imports are detected after transformation [packages/cli/src/lib/upgrade.ts:82-85](). |
| **Filtered Processing** | Optimizes performance by only processing files containing the string "assistant-ui" [packages/cli/src/lib/transform.ts:19-40](). |

**Sources:** [packages/cli/src/lib/transform.ts:19-65](), [packages/cli/src/lib/upgrade.ts:9-85]()

---

## Codemod System Architecture

The codemod system is integrated into the `assistant-ui` CLI and coordinated by the `upgrade` function.

### System Components

Title: "Codemod System Architecture"
```mermaid
graph TB
    subgraph "CLI Entry Points"
        UpgradeCmd["upgradeCommand"]
        CodemodCmd["codemodCommand"]
    end
    
    subgraph "Execution Logic"
        UpgradeFn["upgrade() function"]
        TransformFn["transform() function"]
        GetFiles["getRelevantFiles()"]
    end
    
    subgraph "Transformation Engine"
        JSCodeshift["npx jscodeshift"]
        Bundle["bundle List"]
    end
    
    subgraph "Post-Processors"
        EdgeInstaller["installEdgeLib"]
        AiSdkInstaller["installAiSdkLib"]
    end

    UpgradeCmd --> UpgradeFn
    CodemodCmd --> TransformFn
    
    UpgradeFn --> GetFiles
    UpgradeFn --> Bundle
    Bundle --> TransformFn
    
    TransformFn --> JSCodeshift
    
    UpgradeFn --> EdgeInstaller
    UpgradeFn --> AiSdkInstaller
```

The `upgrade` function uses `cli-progress` to display real-time status as it iterates through the `bundle` [packages/cli/src/lib/upgrade.ts:41-50](). It captures `jscodeshift` output via `spawnSync` to count processed files and parse any transformation errors using `parseErrors` [packages/cli/src/lib/transform.ts:138-160](), [packages/cli/src/lib/transform.ts:92-107]().

**Sources:** [packages/cli/src/lib/upgrade.ts:38-71](), [packages/cli/src/lib/transform.ts:138-160](), [packages/cli/src/lib/transform.ts:19-43]()

---

## Available Codemods

The CLI maintains a `bundle` of transformations that are applied sequentially during an upgrade [packages/cli/src/lib/upgrade.ts:9-16]().

### Migration Bundle

| Version | Codemod Path | Description |
|---------|--------------|-------------|
| **v0.9** | `v0-9/edge-package-split` | Migrates edge runtime components to separate packages [packages/cli/src/lib/upgrade.ts:10](). |
| **v0.11** | `v0-11/content-part-to-message-part` | Renames `ContentPart` to `MessagePart` [packages/cli/src/lib/upgrade.ts:11](). |
| **v0.12** | `v0-12/assistant-api-to-aui` | Renames core hooks (e.g., `useAssistantApi` to `useAui`) [packages/cli/src/lib/upgrade.ts:12](). |
| **v0.12** | `v0-12/event-names-to-camelcase` | Normalizes event names to camelCase [packages/cli/src/lib/upgrade.ts:13](). |
| **v0.12** | `v0-12/primitive-if-to-aui-if` | Migrates primitive `.If` components to `AuiIf` [packages/cli/src/lib/upgrade.ts:14](). |
| **v0.15** | `v0-15/aui-accessor-calls-to-properties` | Updates `aui` accessor calls to property access [packages/cli/src/lib/upgrade.ts:15](). |

### v0.11: ContentPart to MessagePart
**Purpose:** Renames all `ContentPart` related types, hooks, and components to `MessagePart` for semantic clarity [apps/docs/content/docs/migrations/v0-11.mdx:6-9]().
**Transformations:**
- Renames core types (e.g., `TextContentPart` → `TextMessagePart`) [apps/docs/content/docs/migrations/v0-11.mdx:16-24]().
- Renames hooks (e.g., `useContentPart` → `useMessagePart`) [apps/docs/content/docs/migrations/v0-11.mdx:38-45]().
- Renames primitives (e.g., `ContentPartPrimitive.Text` → `MessagePartPrimitive.Text`) [apps/docs/content/docs/migrations/v0-11.mdx:79-82]().
- Renames `MessagePrimitive.Content` to `MessagePrimitive.Parts` [apps/docs/content/docs/migrations/v0-11.mdx:84-86]().

**Sources:** [apps/docs/content/docs/migrations/v0-11.mdx:1-172](), [packages/cli/src/lib/upgrade.ts:11]()

### v0.12: Unified State API and AuiNaming
**Purpose:** Migrates code to the new unified state API and standardizes naming conventions [apps/docs/content/docs/migrations/v0-12.mdx:6-9]().

**1. Hook Renaming:**
- `useAssistantApi` → `useAui` [apps/docs/content/docs/migrations/v0-12.mdx:26]().
- `useAssistantState` → `useAuiState` [apps/docs/content/docs/migrations/v0-12.mdx:27]().
- `useAssistantEvent` → `useAuiEvent` [apps/docs/content/docs/migrations/v0-12.mdx:28]().
- `AssistantIf` → `AuiIf` [apps/docs/content/docs/migrations/v0-12.mdx:29]().

**2. Event Name Normalization:**
- Converts kebab-case events to camelCase (e.g., `thread.run-start` → `thread.runStart`) [apps/docs/content/docs/migrations/v0-12.mdx:227-234]().

**3. Primitive.If to AuiIf:**
- Migrates usage of `ThreadPrimitive.If`, `MessagePrimitive.If`, and `ComposerPrimitive.If` to the unified `<AuiIf>` component [packages/cli/src/lib/upgrade.ts:14]().

**Sources:** [apps/docs/content/docs/migrations/v0-12.mdx:1-240](), [packages/cli/src/lib/upgrade.ts:12-14]()

---

## Running Codemods

### Command Syntax

The primary way to run all migrations is via the `upgrade` command:
```bash
npx assistant-ui@latest upgrade
```
[apps/docs/content/docs/migrations/v0-12.mdx:86](), [packages/cli/src/lib/upgrade.ts:27-29]()

To run a specific codemod manually:
```bash
npx assistant-ui@latest codemod <codemod-name> <source-path>
```
[apps/docs/content/docs/migrations/v0-11.mdx:107](), [packages/cli/src/commands/upgrade.ts:27-32]()

### Options
The `TransformOptions` interface defines available flags:
- `-d, --dry`: Dry run (no changes made) [packages/cli/src/lib/transform.ts:67-69]().
- `-p, --print`: Print transformed files to stdout [packages/cli/src/lib/transform.ts:71-73]().
- `--verbose`: Show verbose output [packages/cli/src/lib/transform.ts:75-77]().
- `-j, --jscodeshift <options>`: Pass options directly to `jscodeshift` [packages/cli/src/lib/transform.ts:79-81]().

**Sources:** [packages/cli/src/lib/transform.ts:67-84](), [packages/cli/src/lib/upgrade.ts:27-89](), [packages/cli/src/commands/upgrade.ts:16-25]()

---

## Implementation Details

### Transform Execution Flow

Title: "Migration Execution Flow"
```mermaid
sequenceDiagram
    participant CLI as upgrade()
    participant Utils as getRelevantFiles()
    participant JSC as jscodeshift
    participant FS as File System
    
    CLI->>Utils: Find files containing "assistant-ui"
    Utils-->>CLI: relevantFiles[]
    
    loop For each Codemod in Bundle
        CLI->>JSC: spawnSync(npx jscodeshift -t codemodPath relevantFiles[])
        JSC->>FS: Read/Write files
        JSC-->>CLI: stdout (Processing file...)
        CLI->>CLI: Update Progress Bar
    end
    
    CLI->>FS: Check for new imports
    CLI->>CLI: Prompt for package installation
```

The `upgrade` function uses `cli-progress` to display real-time status as it iterates through the `bundle` [packages/cli/src/lib/upgrade.ts:41-50](). It captures `jscodeshift` output via `spawnSync` to count processed files and parse any transformation errors using `parseErrors` [packages/cli/src/lib/transform.ts:138-160](), [packages/cli/src/lib/transform.ts:92-107]().

**Sources:** [packages/cli/src/lib/upgrade.ts:38-71](), [packages/cli/src/lib/transform.ts:138-160](), [packages/cli/src/lib/transform.ts:19-43]()

### Dependency Auto-Installation
After transformations complete, the CLI checks if the codebase now requires additional packages. It uses `installPackageIfNeeded` to look for specific import patterns:
- **@assistant-ui/react-ai-sdk**: Checks for `useChatRuntime`, `@assistant-ui/react-edge`, or `@assistant-ui/react-ai-sdk` imports [packages/cli/src/lib/install-edge-lib.ts:3-17](), [packages/cli/src/lib/install-ai-sdk-lib.ts:3-13]().

**Sources:** [packages/cli/src/lib/upgrade.ts:82-85](), [packages/cli/src/lib/install-edge-lib.ts:3-17](), [packages/cli/src/lib/install-ai-sdk-lib.ts:3-13]()

---

## Codemod Development

### Mapping Logic

Title: "Natural Language to Code Entity Mapping (Migration Logic)"
```mermaid
graph LR
    subgraph "Natural Language Concept"
        "Rename Hook"
        "Update Event Name"
        "Upgrade Accessors"
    end

    subgraph "Code Entity Space"
        "j.ImportSpecifier"
        "useAuiEvent call site"
        "aui.thread().getState()"
        "transform() function"
    end

    "Rename Hook" --> "j.ImportSpecifier"
    "Update Event Name" --> "useAuiEvent call site"
    "Upgrade Accessors" --> "aui.thread().getState()"
    "j.ImportSpecifier" --> "transform() function"
    "aui.thread().getState()" --> "transform() function"
```

Title: "Codemod Error Handling Logic"
```mermaid
graph TD
    subgraph "Error Parsing (parseErrors)"
        Output["jscodeshift stdout"]
        Regex["errorRegex: ERR Transformation error"]
        SyntaxRegex["syntaxErrorRegex: SyntaxError"]
        TransformErrors["TransformErrors Object"]
    end

    subgraph "CLI Logging"
        ErrorLog["error(debug)"]
        UpgradeAllErrors["allErrors Array"]
    end

    Output --> Regex
    Regex --> SyntaxRegex
    SyntaxRegex --> TransformErrors
    TransformErrors --> ErrorLog
    TransformErrors --> UpgradeAllErrors
```

**Sources:** [packages/cli/src/lib/transform.ts:92-108](), [packages/cli/src/lib/upgrade.ts:75-80](), [packages/cli/src/lib/transform.ts:151-159]()

---

# Page: Component Registry System

# Component Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/docs/samples/model-selector.tsx](apps/docs/components/docs/samples/model-selector.tsx)
- [apps/docs/content/docs/runtimes/eve/quickstart.mdx](apps/docs/content/docs/runtimes/eve/quickstart.mdx)
- [apps/docs/content/docs/ui/meta.json](apps/docs/content/docs/ui/meta.json)
- [apps/docs/content/docs/ui/model-selector.mdx](apps/docs/content/docs/ui/model-selector.mdx)
- [apps/registry/app/ai-sdk/assistant.tsx](apps/registry/app/ai-sdk/assistant.tsx)
- [apps/registry/app/api/chat/route.ts](apps/registry/app/api/chat/route.ts)
- [apps/registry/app/globals.css](apps/registry/app/globals.css)
- [apps/registry/scripts/build-registry.test.mjs](apps/registry/scripts/build-registry.test.mjs)
- [apps/registry/scripts/build-registry.ts](apps/registry/scripts/build-registry.ts)
- [apps/registry/src/registry.ts](apps/registry/src/registry.ts)
- [apps/registry/src/schema.ts](apps/registry/src/schema.ts)
- [apps/registry/templates/eve/app/page.tsx](apps/registry/templates/eve/app/page.tsx)
- [examples/with-ffmpeg/app/MyRuntimeProvider.tsx](examples/with-ffmpeg/app/MyRuntimeProvider.tsx)
- [examples/with-ffmpeg/app/api/chat/route.ts](examples/with-ffmpeg/app/api/chat/route.ts)
- [examples/with-react-hook-form/.env.example](examples/with-react-hook-form/.env.example)
- [examples/with-react-hook-form/app/MyRuntimeProvider.tsx](examples/with-react-hook-form/app/MyRuntimeProvider.tsx)
- [examples/with-react-hook-form/app/api/chat/route.ts](examples/with-react-hook-form/app/api/chat/route.ts)
- [examples/with-react-hook-form/app/globals.css](examples/with-react-hook-form/app/globals.css)
- [examples/with-react-hook-form/app/layout.tsx](examples/with-react-hook-form/app/layout.tsx)
- [examples/with-react-hook-form/app/page.tsx](examples/with-react-hook-form/app/page.tsx)
- [examples/with-react-hook-form/components.json](examples/with-react-hook-form/components.json)
- [examples/with-react-hook-form/components/SignupForm.tsx](examples/with-react-hook-form/components/SignupForm.tsx)
- [packages/ui/src/components/assistant-ui/logos.tsx](packages/ui/src/components/assistant-ui/logos.tsx)
- [packages/ui/src/components/assistant-ui/model-selector.radix.tsx](packages/ui/src/components/assistant-ui/model-selector.radix.tsx)
- [packages/ui/src/components/assistant-ui/model-selector.tsx](packages/ui/src/components/assistant-ui/model-selector.tsx)
- [packages/ui/src/components/ui/base/popover.tsx](packages/ui/src/components/ui/base/popover.tsx)
- [packages/ui/src/components/ui/radix/popover.tsx](packages/ui/src/components/ui/radix/popover.tsx)

</details>



The Component Registry System is a shadcn/ui-inspired component distribution mechanism that enables developers to install pre-built UI components directly into their projects as copyable code. This system defines component metadata, dependencies, styling requirements, and file mappings that the `assistant-ui` CLI uses to install and configure components.

For information about the CLI commands that consume this registry, see [CLI Tool (7.1)](). For the actual pre-built components distributed through this system, see [Pre-built Components and Registry (5.6)]().

---

## System Architecture

The registry system consists of the registry definition, a build pipeline that prepares components for distribution, and a schema validation layer.

### Registry Build Pipeline

The registry infrastructure transforms internal monorepo components into standalone registry items. The build script `apps/registry/scripts/build-registry.ts` processes the registry array and outputs JSON payloads to a `dist` directory [apps/registry/scripts/build-registry.ts:13-16](). A critical step is `transformImports`, which converts internal monorepo paths (e.g., `@assistant-ui/react-ui/lib/`) to standard project paths (e.g., `@/lib/`) to ensure compatibility with a user's local `shadcn` setup [apps/registry/scripts/build-registry.ts:66-71]().

The pipeline handles the generation of **Base UI** and **Radix UI** variants. For components that have a `.radix.tsx` version, the builder creates a separate "radix" registry entry while treating the standard file as the "base" version [apps/registry/scripts/build-registry.ts:98-102](). The pipeline includes validation steps to ensure "specifier hygiene," preventing internal monorepo paths from leaking into the distributed JSON [apps/registry/scripts/build-registry.ts:161-175]().

Title: Registry Build and Transformation Pipeline
```mermaid
graph TB
    "registry.ts[registry: RegistryItem[]]" -- "Validated by" --> "schema.ts[registrySchema: ZodSchema]"
    "SourceFiles[packages/ui/src/components/*]" -- "Referenced by sourcePath" --> "registry.ts[registry: RegistryItem[]]"
    "registry.ts[registry: RegistryItem[]]" -- "Processed by build-registry.ts" --> "transformImports()[Path Transformation]"
    "transformImports()[Path Transformation]" -- "Generates" --> "JSON_Output[dist/*.json Registry Payloads]"
    "SourceFiles" -- "Checks for .radix.tsx" --> "RadixVariant[Radix UI Variant Generation]"
    "RadixVariant" -- "Generates" --> "RadixJSON[dist/radix/*.json]"
```

Sources: [apps/registry/src/registry.ts:79-111](), [apps/registry/src/schema.ts:61-63](), [apps/registry/scripts/build-registry.ts:66-71](), [apps/registry/scripts/build-registry.ts:177-227]()

---

## Registry Item Schema

Each registry item is a strongly-typed object defined via `zod` that describes a distributable component, style, or page template.

### Core Schema Structure

The `RegistryItem` interface associates system metadata with specific code entities and file locations.

Title: RegistryItem Schema Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Metadata_Space"
        "Name[name: string]"
        "Desc[description?: string]"
        "Type[registryItemTypeSchema]"
    end

    subgraph "Code_Entity_Space"
        "Files[registryItemFileSchema[]]"
        "Deps[dependencies: string[]]"
        "RegDeps[registryDependencies: string[]]"
        "CSS[registryItemCssVarsSchema / registryItemTailwindSchema]"
    end

    "Name[name: string]" --- "Files[registryItemFileSchema[]]"
    "Type[registryItemTypeSchema]" --- "Deps[dependencies: string[]]"
    "Desc[description?: string]" --- "CSS[registryItemCssVarsSchema / registryItemTailwindSchema]"
```

Sources: [apps/registry/src/schema.ts:3-15](), [apps/registry/src/schema.ts:41-59]()

### Schema Definitions

| Schema | Type | Purpose |
|--------|------|---------|
| `registryItemTypeSchema` | `z.enum` | Defines valid item types: `registry:component`, `registry:page`, `registry:style`, `registry:ui`, `registry:hook`, etc. [apps/registry/src/schema.ts:3-15]() |
| `registryItemFileSchema` | `z.object` | Describes individual files with `path`, `sourcePath` (internal), and `target` (user project destination). [apps/registry/src/schema.ts:17-23]() |
| `registryItemTailwindSchema` | `z.object` | Tailwind configuration to merge (content, theme, plugins). [apps/registry/src/schema.ts:25-33]() |
| `registryItemCssVarsSchema` | `z.object` | CSS variables for `light`, `dark`, and `theme`. [apps/registry/src/schema.ts:35-39]() |
| `registryItemSchema` | `z.object` | The root definition for a registry entry, including `dependencies` and `registryDependencies`. [apps/registry/src/schema.ts:41-59]() |

Sources: [apps/registry/src/schema.ts:3-59]()

---

## Distribution and Path Transformation

A critical function of the registry is ensuring that components developed within the monorepo's `@assistant-ui/ui` package are converted to use the standard `@/` alias commonly used in Next.js and shadcn/ui projects.

### CLI Installation Logic

The `assistant-ui` CLI handles the resolution of registry URLs based on the user's project style (e.g., Radix vs Base). It resolves component JSON payloads from `https://r.assistant-ui.com/`.

Title: CLI Component Installation Flow
```mermaid
graph TD
    User["User runs 'assistant-ui add <component-name>'"] --> CLI["assistant-ui CLI"]
    CLI -- "Resolves component URL" --> ResolveURL["Registry URL Resolution"]
    ResolveURL -- "Fetches component JSON" --> RegistryAPI["https://r.assistant-ui.com/<component>.json"]
    RegistryAPI -- "Processes Files & Deps" --> Install["File System Write & npm install"]
    Install -- "Writes files to user project" --> UserProject["User's Project Files"]
```

Sources: [apps/registry/scripts/build-registry.ts:13-20]()

### Path Mapping Rules

The `assistant-ui` build pipeline uses the `sourcePath` to locate files within the monorepo during the build step, and `path` to determine the destination in the user's project. The `build-registry.ts` script reads from `sourcePath` but excludes it from the final JSON payload [apps/registry/scripts/build-registry.ts:184-215]().

| Internal Monorepo Path | Transformed Registry Path |
|-------------------------|---------------------------|
| `../../packages/ui/src/components/elements/` | `components/elements/` [apps/registry/src/registry.ts:65]() |
| `@assistant-ui/react-ui/lib/` | `@/lib/` [apps/registry/scripts/build-registry.ts:68]() |
| `@assistant-ui/react-ui/components/ui/` | `@/components/ui/` [apps/registry/scripts/build-registry.ts:69]() |

Sources: [apps/registry/src/registry.ts:65-66](), [apps/registry/scripts/build-registry.ts:66-71]()

---

## Styling and Theming Integration

Registry items can inject global styles, Tailwind configuration, and CSS keyframes. The registry definition includes shared design language for "elements" such as surface and ink class recipes [apps/registry/src/registry.ts:85-86]().

### CSS and Keyframes Distribution
Registry items define complex CSS objects, including animations for collapsible panels and accordions.

```typescript
// apps/registry/src/registry.ts:7-26
const collapsibleStateCss = {
  '@custom-variant data-open (&:where([data-state="open"], [data-open]:not([data-open="false"])))':
    {},
  "@keyframes collapsible-down": {
    from: { height: "0" },
    to: {
      height:
        "var(--radix-collapsible-content-height, var(--collapsible-panel-height, auto))",
    },
  },
  // ...
};
```

Sources: [apps/registry/src/registry.ts:7-43](), [apps/registry/src/registry.ts:94-96]()

---

## Component Examples

### Elements: Reasoning Panel
A collapsible trace that streams reasoning steps along a timeline, then settles into a summary.

- **Type**: `registry:component` [apps/registry/src/registry.ts:59]()
- **Dependencies**: `lucide-react` [apps/registry/src/registry.ts:132]()
- **Registry Dependencies**: `elements-surfaces.json`, `collapsible`, `elements-range.json` [apps/registry/src/registry.ts:69-75]().

Sources: [apps/registry/src/registry.ts:127-135]()

### Model Selector
A composable model picker with reasoning effort levels and runtime integration. It utilizes `ModelSelectorRoot` and `ModelSelectorContext` to manage state across its internal sub-components [packages/ui/src/components/assistant-ui/model-selector.tsx:136-241]().

- **Source File**: `packages/ui/src/components/assistant-ui/model-selector.tsx` [packages/ui/src/components/assistant-ui/model-selector.tsx:1]()
- **Architecture**: Uses a `ModelSelectorContext` to share state between `Root`, `Trigger`, `Content`, and `Effort` sub-components [packages/ui/src/components/assistant-ui/model-selector.tsx:136-148]().
- **Variants**: Includes a `.radix.tsx` variant that uses `radix-ui` primitives instead of `base-ui` [packages/ui/src/components/assistant-ui/model-selector.radix.tsx:33](), [packages/ui/src/components/assistant-ui/model-selector.tsx:33-34]().
- **Runtime Integration**: The `ModelSelector` integrates with `ModelContext` to send `config.modelName` and `config.reasoningEffort` to the backend [apps/docs/content/docs/ui/model-selector.mdx:57-80]().

Sources: [packages/ui/src/components/assistant-ui/model-selector.tsx:1-241](), [apps/docs/content/docs/ui/model-selector.mdx:1-105]()

### Elements Surfaces
Shared design language for the elements family, including shimmer utilities.

- **Name**: `elements-surfaces` [apps/registry/src/registry.ts:81]()
- **Dependencies**: `tw-shimmer` [apps/registry/src/registry.ts:93]()
- **CSS**: Injects `@import "tw-shimmer"` [apps/registry/src/registry.ts:95]().

Sources: [apps/registry/src/registry.ts:80-97]()

---

# Page: DevTools and MCP Docs Server

# DevTools and MCP Docs Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/app/(docs)/docs/[[...slug]]/page.tsx](apps/docs/app/(docs)/docs/[[...slug]]/page.tsx)
- [apps/docs/app/(home)/blog/llms.md/[slug]/route.ts](apps/docs/app/(home)/blog/llms.md/[slug]/route.ts)
- [apps/docs/app/(home)/llms-full.txt/route.ts](apps/docs/app/(home)/llms-full.txt/route.ts)
- [apps/docs/app/(home)/llms.mdx/[[...slug]]/route.ts](apps/docs/app/(home)/llms.mdx/[[...slug]]/route.ts)
- [apps/docs/app/(home)/llms.mdx/examples/[[...slug]]/route.ts](apps/docs/app/(home)/llms.mdx/examples/[[...slug]]/route.ts)
- [apps/docs/app/(home)/llms.txt/route.ts](apps/docs/app/(home)/llms.txt/route.ts)
- [apps/docs/app/(home)/pricing.md/route.ts](apps/docs/app/(home)/pricing.md/route.ts)
- [apps/docs/app/(home)/tap-llms.mdx/[[...slug]]/route.ts](apps/docs/app/(home)/tap-llms.mdx/[[...slug]]/route.ts)
- [apps/docs/app/(products)/tap/docs/[[...slug]]/page.tsx](apps/docs/app/(products)/tap/docs/[[...slug]]/page.tsx)
- [apps/docs/app/api/mcp/normalize-mcp-headers.integration.test.ts](apps/docs/app/api/mcp/normalize-mcp-headers.integration.test.ts)
- [apps/docs/app/api/mcp/normalize-mcp-headers.test.ts](apps/docs/app/api/mcp/normalize-mcp-headers.test.ts)
- [apps/docs/app/api/mcp/normalize-mcp-headers.ts](apps/docs/app/api/mcp/normalize-mcp-headers.ts)
- [apps/docs/app/api/mcp/route.ts](apps/docs/app/api/mcp/route.ts)
- [apps/docs/app/api/search/route.ts](apps/docs/app/api/search/route.ts)
- [apps/docs/app/static.json/route.ts](apps/docs/app/static.json/route.ts)
- [apps/docs/lib/get-llm-text.tsx](apps/docs/lib/get-llm-text.tsx)
- [apps/docs/lib/llms-index.ts](apps/docs/lib/llms-index.ts)
- [apps/docs/next.config.ts](apps/docs/next.config.ts)
- [packages/cloud/package.json](packages/cloud/package.json)
- [packages/mcp-docs-server/package.json](packages/mcp-docs-server/package.json)
- [packages/react-devtools/package.json](packages/react-devtools/package.json)

</details>



Developer tooling in `assistant-ui` facilitates the inspection of internal state, the integration of UI components into existing React applications, and the provisioning of documentation to AI agents via the Model Context Protocol (MCP). This includes the browser-based DevTools for state inspection and the MCP Docs Server for AI-assisted development.

## State Inspection and DevTools

The `assistant-ui` DevTools ecosystem allows developers to visualize the runtime state, message history, and internal store values. This is primarily achieved through the `@assistant-ui/react-devtools` package [[packages/react-devtools/package.json:2-4]]().

### Package Architecture
The DevTools package is designed as a modular React utility that integrates with the core library and the state management layer (`@assistant-ui/tap`).

*   **Exports**: The package provides a standard entry point for integration into React applications [[packages/react-devtools/package.json:15-22]]().
*   **Dependencies**: It relies on `@assistant-ui/react` and `@assistant-ui/tap` as peer dependencies to ensure it inspects the same state instances used by the host application [[packages/react-devtools/package.json:38-40]]().
*   **Styling**: The package includes a custom CSS build step using Tailwind CSS [[packages/react-devtools/package.json:30-31]]().

### DevTools Components and Context
The DevTools UI is built around a panel and modal system that consumes runtime data and provides a snapshot of the current state.

*   **DevToolsPanel**: The main container for the inspector UI, supporting custom plugins and theming.
*   **DevToolsTabContext**: Provides access to the specific `apiId`, the serialized state (containing messages, logs, and model context), and methods to switch threads or clear events.
*   **State Visualization**: Renders the internal store values from `@assistant-ui/tap`, allowing developers to debug reactive updates and stream accumulation.

Title: "DevTools State Transformation and Redaction"
```mermaid
graph TD
    subgraph "Code Entity Space"
        RuntimeState["Runtime State (@assistant-ui/react)"]
        Store["Store (@assistant-ui/tap)"]
        SFM["sanitizeForMessage()"]
        RS["redactSensitive()"]
    end

    subgraph "Natural Language Space"
        UI["DevTools Inspector UI"]
        SafeData["Safe, Serialized State"]
        Redacted["[redacted] Labels"]
    end

    RuntimeState --> Store
    Store --> SFM
    SFM --> RS
    RS --> SafeData
    SafeData --> UI
    RS -- "Matches SENSITIVE_KEYS" --> Redacted
```
Sources: [[packages/react-devtools/package.json:2-4]](), [[packages/react-devtools/package.json:30-45]](), [[packages/react-devtools/package.json:15-22]]()

## MCP Docs Server

The `assistant-ui` ecosystem provides documentation to AI agents through the Model Context Protocol (MCP). This is implemented via the `@assistant-ui/mcp-docs-server` package for local use, and an integrated HTTP MCP server in the documentation site [[packages/mcp-docs-server/package.json:2-4]]() [[apps/docs/app/api/mcp/route.ts:3-7]]().

### Documentation Site MCP Endpoint
The `apps/docs` application exposes a Web Standard Streamable HTTP Server Transport for MCP at `/api/mcp` [[apps/docs/app/api/mcp/route.ts:6-7]](). This endpoint allows AI agents to query the documentation tree and content directly via HTTP rewrites for `/.well-known/mcp` [[apps/docs/next.config.ts:148-150]]().

The server implements several key tool definitions [[apps/docs/app/api/mcp/route.ts:22-42]]():
- `list_pages`: Lists documentation pages with optional path filtering.
- `get_navigation`: Returns the full navigation tree of the docs, examples, and standalone components.
- `search_docs`: Searches titles, descriptions, and URLs.
- `read_page`: Retrieves page content as markdown via `getLLMText`.

### Markdown and LLM Text Rendering
To serve AI agents effectively, the system converts MDX documentation into clean markdown. 
- **LLM Text Conversion**: The `getLLMText` utility parses MDX/React nodes and transforms them into markdown using `unified`, `rehype-remark`, and `remark-stringify` [[apps/docs/lib/get-llm-text.tsx:18-26]]().
- **Direct Markdown Access**: Every documentation page can be accessed as markdown by appending `.md` or `.mdx` to the URL [[apps/docs/app/(docs)/docs/[[...slug]]/page.tsx:48]]() [[apps/docs/app/(home)/llms.txt/route.ts:7-13]]().

### Standalone MCP Server Implementation
For local development, the `@assistant-ui/mcp-docs-server` package provides a bridge between static content and MCP-compatible IDEs.

*   **Transport**: It provides a binary `assistant-ui-mcp` that operates over a `stdio` transport [[packages/mcp-docs-server/package.json:24-26]]().
*   **Preparation**: The `prepare-docs` script processes source documentation in `.docs` into the `dist` folder for the server [[packages/mcp-docs-server/package.json:30-36]]().

Title: "MCP Docs Server Architecture and Data Flow"
```mermaid
graph TD
    subgraph "External AI Client"
        MCP_Client["Claude / Cursor / Zed"]
    end

    subgraph "MCP Infrastructure (Code Entity Space)"
        API_MCP["apps/docs/app/api/mcp/route.ts"]
        Stdio["mcp-docs-server/dist/stdio.js"]
        LLM_Text["lib/get-llm-text.tsx"]
        McpServer["@modelcontextprotocol/server"]
    end

    subgraph "Content Sources"
        MDX_Pages["Fumadocs source.getPages()"]
        DocsDir[".docs/ folder"]
    end

    MDX_Pages --> LLM_Text
    LLM_Text --> API_MCP
    DocsDir --> Stdio
    MCP_Client -- "HTTP" --> API_MCP
    MCP_Client -- "stdio" --> Stdio
    API_MCP --> McpServer
    Stdio --> McpServer
```
Sources: [[apps/docs/app/api/mcp/route.ts:3-42]](), [[packages/mcp-docs-server/package.json:24-36]](), [[apps/docs/lib/get-llm-text.tsx:18-26]](), [[apps/docs/next.config.ts:143-158]]()

## Cloud Integration Utilities

The `assistant-cloud` package provides the infrastructure to connect local runtimes to the Assistant Cloud service [[packages/cloud/package.json:2-4]]().

*   **Stream Handling**: Integrates with `assistant-stream` to handle cloud-based AI responses [[packages/cloud/package.json:35]]().
*   **Persistence & Observability**: Provides the plumbing for remote DevTools, allowing state inspection and thread history synchronization.

Sources: [[packages/cloud/package.json:1-12]](), [[packages/cloud/package.json:34-36]]()

---

# Page: Prompt Evals and Agent Guidance

# Prompt Evals and Agent Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/assets/components.png](.github/assets/components.png)
- [.github/assets/header-dark.svg](.github/assets/header-dark.svg)
- [.github/assets/header.svg](.github/assets/header.svg)
- [.github/assets/perplexity.gif](.github/assets/perplexity.gif)
- [.github/workflows/autofix.yaml](.github/workflows/autofix.yaml)
- [.github/workflows/changeset-semver-check.yaml](.github/workflows/changeset-semver-check.yaml)
- [.github/workflows/changeset.yaml](.github/workflows/changeset.yaml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/code-quality.yaml](.github/workflows/code-quality.yaml)
- [.github/workflows/npm-publish.yaml](.github/workflows/npm-publish.yaml)
- [.github/workflows/pypi-publish.yaml](.github/workflows/pypi-publish.yaml)
- [.github/workflows/python-tests.yaml](.github/workflows/python-tests.yaml)
- [.github/workflows/registry.yaml](.github/workflows/registry.yaml)
- [.github/workflows/traction.yaml](.github/workflows/traction.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/docs/content/docs/(reference)/api-reference/primitives/assistant-if.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/assistant-if.mdx)
- [apps/docs/content/docs/(reference)/api-reference/primitives/composition.mdx](apps/docs/content/docs/(reference)/api-reference/primitives/composition.mdx)
- [packages/react/README.md](packages/react/README.md)
- [packages/store/src/AuiIf.ts](packages/store/src/AuiIf.ts)
- [packages/store/src/__tests__/AuiIf.test.tsx](packages/store/src/__tests__/AuiIf.test.tsx)
- [packages/x-changelog/index.mjs](packages/x-changelog/index.mjs)
- [packages/x-changelog/package.json](packages/x-changelog/package.json)
- [scripts/generate-api-surface.mjs](scripts/generate-api-surface.mjs)
- [scripts/generate-api-surface.test.mjs](scripts/generate-api-surface.test.mjs)
- [scripts/sync-templates.sh](scripts/sync-templates.sh)

</details>



The `assistant-ui` repository includes a sophisticated system for managing and validating AI agent behavior. This system comprises high-level guidance files (`AGENTS.md`), IDE-specific skills (`.claude/`), and automated review protocols (Claude Code Review) to ensure consistency across AI coding assistants like Claude Code, Cursor, and GitHub Copilot.

Sources: [AGENTS.md:1-13](), [CONTRIBUTING.md:1-8](), [.github/workflows/claude-code-review.yml:1-13]()

## Agent Guidance System

Agent behavior is governed by a hierarchy of instructions that ensure architectural integrity and project conventions are maintained during automated code generation.

### Core Guidance (AGENTS.md)
The `AGENTS.md` file serves as the "source of truth" for agent behavior within the monorepo. It defines:
*   **Monorepo Architecture**: Maps packages to their roles, such as `@assistant-ui/tap` for reactive primitives and `@assistant-ui/core` for the framework-agnostic runtime. [AGENTS.md:3-13]()
*   **Adapter Orchestration**: Prescribes the file structure for new framework adapters, including `use<Name>Runtime.ts` for orchestration, `hooks.ts` for accessors, and pure `convertMessages.ts` for data mapping. [AGENTS.md:25-33]()
*   **Migration Discipline**: Directs agents to use the new `createRuntimeExtras` pattern instead of legacy `Symbol` branding or `notifyUpdate` re-render hacks. [AGENTS.md:30-30](), [AGENTS.md:37-39]()
*   **Defensive Programming**: Requires converters and content-block renderers to never throw on missing fields (like `summary` or `text`) or unavailable platform APIs (like `FileReader` in Node). [AGENTS.md:43-44]()

### IDE Skills and Review Protocols
The repository provides structured protocols for implementing changes and maintaining code quality through specific agent instructions and automated reviews.

*   **Public Surface Integrity**: The public API surface of any published package is strictly **append-only**. Agents are instructed never to remove an export, even if it appears unused in-repo, as it may break npm consumers. [AGENTS.md:20-22]()
*   **Claude Code Review**: An automated high-effort review process using `claude-opus-5` evaluates PRs for correctness, security, and adherence to `AGENTS.md`. It utilizes specialized tools like `WebSearch` to verify provider behavior against upstream documentation. [.github/workflows/claude-code-review.yml:48-68]()
*   **API Reference Ownership**: Documentation under `api-reference/` is auto-generated. Agents are warned that hand edits inside generated blocks will be destroyed by the `generate:api-reference` script. [AGENTS.md:67-71]()

**Agent Instruction Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        MonorepoRules["Monorepo Conventions"]
        RuntimeRules["Adapter Implementation"]
        StabilityRules["API Stability Policy"]
        ReviewVerdict["Claude Review Verdict"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        AGENTS_MD["AGENTS.md"]
        CLAUDE_WORKFLOW[".github/workflows/claude-code-review.yml"]
        CORE_RUNTIME["packages/core/src/react"]
        GEN_API_SCRIPT["apps/docs/scripts/generate-api-reference.mts"]
    end

    MonorepoRules --> AGENTS_MD
    StabilityRules --> AGENTS_MD
    RuntimeRules --> AGENTS_MD
    AGENTS_MD --> CORE_RUNTIME
    CLAUDE_WORKFLOW -->|Enforces| AGENTS_MD
    ReviewVerdict --> CLAUDE_WORKFLOW
    GEN_API_SCRIPT --> AGENTS_MD
```
Sources: [AGENTS.md:1-71](), [.github/workflows/claude-code-review.yml:48-74]()

## Implementation Patterns for Agents

Agents follow specific code patterns when extending the library, particularly for runtime adapters and UI primitives.

### Runtime Extras Pattern
Instead of exposing internal state directly, adapters use `createRuntimeExtras` from `@assistant-ui/core/internal`. This standardizes how provider-specific state is accessed across different runtimes.
*   **Standard Files**: Adapters must include `use<Name>Runtime.ts`, `<name>Extras.ts`, and `hooks.ts`. [AGENTS.md:31-31]()
*   **Parity Requirement**: When a capability (e.g., `isDisabled`, `dynamic suggestions`) is added to one runtime, agents must expose it on every other runtime that supports the concept to maintain cross-runtime parity. [AGENTS.md:41-42]()

### UI Primitive Composition
Agents building new UI components must follow the primitive composition pattern using `asChild` for Radix compatibility.
*   **Composition**: Primitives should forward props, merge classes, and chain event handlers. [apps/docs/content/docs/(reference)/api-reference/primitives/composition.mdx:8-9]()
*   **Conditional Rendering**: Agents are directed to use `AuiIf` for conditional UI. `AuiIf` uses `useAuiState` to subscribe to a slice of `AssistantState`. [packages/store/src/AuiIf.ts:19-22](), [packages/store/src/useAuiState.ts:41-45]()

**Runtime Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        UserPrompt["User Message"]
        ToolCall["Model Tool Invocation"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        RUNTIME_HOOK["use<Name>Runtime.ts"]
        CONVERTER["convertMessages.ts"]
        EXTRAS_FACTORY["createRuntimeExtras"]
        CORE_INTERNAL["@assistant-ui/core/internal"]
        AUI_IF["AuiIf.ts"]
        AUI_STATE_HOOK["useAuiState.ts"]
    end

    UserPrompt --> RUNTIME_HOOK
    RUNTIME_HOOK --> CONVERTER
    CONVERTER -->|Converts| UserPrompt
    RUNTIME_HOOK --> EXTRAS_FACTORY
    EXTRAS_FACTORY --> CORE_INTERNAL
    AUI_IF --> AUI_STATE_HOOK
    AUI_STATE_HOOK -->|Selects| CORE_INTERNAL
```
Sources: [AGENTS.md:25-44](), [packages/store/src/AuiIf.ts:1-24](), [packages/store/src/useAuiState.ts:1-65]()

## Quality Enforcement and Evals

The repository uses automated checks, changeset validation, and evaluation harnesses to ensure code meets project standards.

### Changeset and Semver Validation
Every PR changing a published package must include a changeset. The `Changeset Semver Check` workflow ensures that bump types do not accidentally break consumer caret ranges.
*   **Caret Range Safety**: For `0.x` packages, minor bumps are range-breaking. The `isOutsideCaretRange` helper in the CI workflow detects these violations. [.github/workflows/changeset-semver-check.yaml:49-62]()
*   **Cascade Detection**: The system computes dependency cascades to identify when a patch in one package necessitates a patch in a dependent package to maintain compatibility. [.github/workflows/changeset-semver-check.yaml:64-101]()

### Template Synchronization
Agents must maintain byte-equality between the canonical UI components and the `minimal` template. The `scripts/sync-templates.sh` script enforces this via normalized import comparisons.
*   **Check Script**: `scripts/sync-templates.sh` detects drift between `packages/ui` and `templates/minimal`. [scripts/sync-templates.sh:17-34]()
*   **Normalization**: The script squashes imports to whitespace-free tokens using a custom Node.js script (`NORMALIZE_JS`) to avoid layout-sensitive drift. [scripts/sync-templates.sh:84-123]()

### Evaluation Harness and Tests
Agent-generated logic is validated through unit tests using `jsdom`.
*   **AuiIf Testing**: `packages/store/src/__tests__/AuiIf.test.tsx` ensures components mount/unmount correctly based on `AssistantState` changes. [packages/store/src/__tests__/AuiIf.test.tsx:37-70]()
*   **API Surface Audit**: The `api-surface:check` task ensures that the public surface of packages remains stable and append-only as required by `AGENTS.md`. [.github/workflows/code-quality.yaml:140-149]()

**Code Quality Workflow**
```mermaid
graph TD
    subgraph "Monorepo Scripts"
        SYNC_TEMPLATES["scripts/sync-templates.sh"]
        SEMVER_CHECK[".github/workflows/changeset-semver-check.yaml"]
        QUALITY_WORKFLOW[".github/workflows/code-quality.yaml"]
    end

    subgraph "Codebase Artifacts"
        AGENTS_MD_FILE["AGENTS.md"]
        CHANGESET_FILES[".changeset/*.md"]
        PACKAGE_JSON["packages/*/package.json"]
        UI_PACKAGE["packages/ui"]
        AUI_IF_TEST["packages/store/src/__tests__/AuiIf.test.tsx"]
    end

    SYNC_TEMPLATES --> UI_PACKAGE
    SEMVER_CHECK -->|Validates| CHANGESET_FILES
    QUALITY_WORKFLOW -->|Checks API Surface| PACKAGE_JSON
    AUI_IF_TEST --> AGENTS_MD_FILE
```
Sources: [CONTRIBUTING.md:43-75](), [.github/workflows/changeset-semver-check.yaml:1-133](), [scripts/sync-templates.sh:1-125](), [.github/workflows/code-quality.yaml:140-151]()

---

# Page: Documentation and Examples

# Documentation and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/app/(home)/layout.tsx](apps/docs/app/(home)/layout.tsx)
- [apps/docs/app/(home)/page.tsx](apps/docs/app/(home)/page.tsx)
- [apps/docs/app/layout.tsx](apps/docs/app/layout.tsx)
- [apps/docs/components/docs/layout/docs-header.tsx](apps/docs/components/docs/layout/docs-header.tsx)
- [apps/docs/components/home/hero.tsx](apps/docs/components/home/hero.tsx)
- [apps/docs/components/shared/footer.tsx](apps/docs/components/shared/footer.tsx)
- [apps/docs/components/shared/header.tsx](apps/docs/components/shared/header.tsx)
- [apps/docs/components/shared/more-dropdown.tsx](apps/docs/components/shared/more-dropdown.tsx)
- [apps/docs/components/shared/nav-items.tsx](apps/docs/components/shared/nav-items.tsx)
- [apps/docs/components/shared/sub-project-layout.tsx](apps/docs/components/shared/sub-project-layout.tsx)
- [apps/docs/lib/constants.ts](apps/docs/lib/constants.ts)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/registry/package.json](apps/registry/package.json)
- [examples/with-cloud/package.json](examples/with-cloud/package.json)
- [examples/with-external-store/package.json](examples/with-external-store/package.json)
- [examples/with-ffmpeg/package.json](examples/with-ffmpeg/package.json)
- [examples/with-langgraph/package.json](examples/with-langgraph/package.json)
- [examples/with-react-hook-form/package.json](examples/with-react-hook-form/package.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This page provides an overview of the documentation infrastructure and example projects included in the `assistant-ui` repository. It covers the Next.js and Fumadocs-based documentation site, the interactive example showcase, and the catalog of projects demonstrating various integration patterns across web, mobile, and terminal environments.

The documentation is organized into two primary sections:
1.  **Docs**: Technical guides, API references, and conceptual overviews.
2.  **Examples**: Interactive demonstrations and code samples for specific use cases.

For details on the documentation site's technical implementation, see [Documentation Site Architecture](#8.1). For an in-depth catalog of example projects, see [Example Projects](#8.2).

---

## Documentation Infrastructure

The documentation site is a Next.js application located in `apps/docs` [apps/docs/package.json:2](). It serves as the primary hub for the ecosystem, featuring comprehensive guides and an integrated AI assistant to help developers navigate the library.

### Site Architecture and Navigation
The site utilizes `Fumadocs` for content management and navigation [apps/docs/package.json:61-63](). The build process involves generating reference documentation and source snapshots via specialized scripts including `generate:type-docs` (via `tsx ./scripts/generate-type-docs.mts`) and `generate:source-snapshot` (via `tsx ./scripts/generate-source-snapshot.mts`) [apps/docs/package.json:8-11](). The site is structured using the Next.js App Router, supporting dynamic MDX rendering and page tree navigation.

The site includes a landing page with feature highlights and an `ExampleShowcase` [apps/docs/app/(home)/page.tsx:12,24](). A persistent header provides access to site-wide search and an "Ask AI" assistant powered by the library's own components [apps/docs/components/shared/header.tsx:143-157]().

**Core Documentation Stack:**
| Component / Tool | Role |
|---------|------|
| `Fumadocs` | MDX processing, page tree generation, and UI components [apps/docs/package.json:61-63]() |
| `Next.js` | Application framework [apps/docs/package.json:70]() |
| `Tailwind CSS` | Styling system [apps/docs/package.json:116]() |
| `AI SDK` | Backend for the docs assistant and examples [apps/docs/package.json:17-19,48]() |

### AI-Powered Docs Assistant
The documentation features a specialized `AskAIButton` integrated into the `DocsHeader` [apps/docs/components/docs/layout/docs-header.tsx:35-53](). This is supported by a `source-snapshot.json` generated during the build process to provide the LLM with context about the repository [apps/docs/package.json:11](). The site also exposes a documentation index for AI agents at `/llms.txt` [apps/docs/app/layout.tsx:104-111](). 

**Documentation Site Architecture**

The diagram below bridges the physical file structure to the logical documentation rendering pipeline and the site's structural layout.

```mermaid
graph TD
    subgraph "Natural Language & Content Space"
        ["Docs Content<br/>(apps/docs/content)"]
        ["Reference Docs<br/>(apps/docs/generated)"]
    end

    subgraph "Code Entity Space"
        ["generate-type-docs.mts<br/>(apps/docs/scripts)"]
        ["generate-source-snapshot.mts<br/>(apps/docs/scripts)"]
        ["Layout<br/>(apps/docs/app/layout.tsx)"]
        ["AskAIButton<br/>(apps/docs/components/docs/layout/docs-header.tsx)"]
        ["useAssistantPanel<br/>(apps/docs/components/docs/assistant/context)"]
    end

    subgraph "Next.js App Runtime"
        ["Docs Page Router<br/>(apps/docs/app/docs)"]
        ["pnpm build<br/>(apps/docs/package.json)"]
        ["fumadocs-core<br/>(node_modules)"]
    end

    ["Docs Content<br/>(apps/docs/content)"] --> ["Docs Page Router<br/>(apps/docs/app/docs)"]
    ["pnpm build<br/>(apps/docs/package.json)"] --> ["generate-type-docs.mts<br/>(apps/docs/scripts)"]
    ["pnpm build<br/>(apps/docs/package.json)"] --> ["generate-source-snapshot.mts<br/>(apps/docs/scripts)"]
    ["generate-type-docs.mts<br/>(apps/docs/scripts)"] --> ["Reference Docs<br/>(apps/docs/generated)"]
    ["Reference Docs<br/>(apps/docs/generated)"] --> ["Docs Page Router<br/>(apps/docs/app/docs)"]
    ["generate-source-snapshot.mts<br/>(apps/docs/scripts)"] --> ["Docs Page Router<br/>(apps/docs/app/docs)"]
    ["AskAIButton<br/>(apps/docs/components/docs/layout/docs-header.tsx)"] --> ["useAssistantPanel<br/>(apps/docs/components/docs/assistant/context)"]
    ["useAssistantPanel<br/>(apps/docs/components/docs/assistant/context)"] --> ["Layout<br/>(apps/docs/app/layout.tsx)"]
    ["fumadocs-core<br/>(node_modules)"] --> ["Docs Page Router<br/>(apps/docs/app/docs)"]
```
**Sources:** [apps/docs/package.json:8-13](), [apps/docs/app/layout.tsx:104-112](), [apps/docs/components/docs/layout/docs-header.tsx:35-53]()

---

## Example Projects

The `assistant-ui` monorepo includes a wide variety of example applications located in the `examples/*` directory. These serve as reference implementations and templates for developers.

### Catalog of Integration Examples

| Example | Integration Target | Key Feature |
|-----------|-------------------|------------------|
| `with-ai-sdk` | Vercel AI SDK | Standard integration using `@assistant-ui/react-ai-sdk` [apps/docs/package.json:23]() |
| `with-langgraph` | LangGraph | Agentic workflows using `@assistant-ui/react-langchain` [examples/with-langgraph/package.json:13-17]() |
| `with-react-hook-form` | React Hook Form | Connecting AI chat to form state via `@assistant-ui/react-hook-form` [examples/with-react-hook-form/package.json:15]() |
| `with-external-store` | Custom State | Synchronizing with non-library state using `useExternalStoreRuntime` [examples/with-external-store/package.json:12]() |
| `with-ffmpeg` | WASM / FFmpeg | Client-side media processing tool execution [examples/with-ffmpeg/package.json:17-18]() |

For a complete list including `with-expo`, `with-livekit`, `with-pi`, and `with-eve`, see [Example Projects](#8.2).

### Example Runtime Integration

This diagram illustrates how an example project bridges high-level UI components to the library runtimes and external AI frameworks.

```mermaid
graph LR
    subgraph "Example App Space"
        ["Example App<br/>(examples/with-*)"]
        ["UI Components<br/>(@assistant-ui/ui)"]
    end

    subgraph "Package Entity Space"
        ["@assistant-ui/react"]
        ["@assistant-ui/react-ai-sdk"]
        ["@assistant-ui/react-langchain"]
    end

    subgraph "External Providers"
        ["ai (Vercel AI SDK)"]
        ["@langchain/langgraph-sdk"]
    end

    ["Example App<br/>(examples/with-*)"] --> ["UI Components<br/>(@assistant-ui/ui)"]
    ["UI Components<br/>(@assistant-ui/ui)"] --> ["@assistant-ui/react"]
    ["Example App<br/>(examples/with-*)"] --> ["@assistant-ui/react-ai-sdk"]
    ["Example App<br/>(examples/with-*)"] --> ["@assistant-ui/react-langchain"]
    ["@assistant-ui/react-ai-sdk"] --> ["ai (Vercel AI SDK)"]
    ["@assistant-ui/react-langchain"] --> ["@langchain/langgraph-sdk"]
```
**Sources:** [examples/with-langgraph/package.json:12-17](), [examples/with-react-hook-form/package.json:13-17](), [apps/registry/package.json:16-20]()

---

## Showcase and Discovery

The repository provides multiple entry points for discovery:
- **Registry**: Pre-built components are distributed via a registry system in `apps/registry` that allows for easy installation into existing projects using `tsx ./scripts/build-registry.ts` [apps/registry/package.json:7-8]().
- **Monorepo Scripts**: The root `package.json` provides scripts to manage the documentation and templates, including `docs:dev` (Turborepo filtered) and `sync-templates` [package.json:9,22]().
- **Global Build**: Turborepo orchestrates the build process across all packages, examples, and documentation to ensure type safety and consistency [package.json:12,38]().

**Sources:** [package.json:7-29](), [apps/registry/package.json:1-8](), [apps/docs/app/(home)/page.tsx:12-28]()

---

# Page: Documentation Site Architecture

# Documentation Site Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/calm-frames-trust.md](.changeset/calm-frames-trust.md)
- [SECURITY.md](SECURITY.md)
- [apps/docs/app/(docs)/docs/[[...slug]]/page.tsx](apps/docs/app/(docs)/docs/[[...slug]]/page.tsx)
- [apps/docs/app/(home)/blog/llms.md/[slug]/route.ts](apps/docs/app/(home)/blog/llms.md/[slug]/route.ts)
- [apps/docs/app/(home)/layout.tsx](apps/docs/app/(home)/layout.tsx)
- [apps/docs/app/(home)/llms-full.txt/route.ts](apps/docs/app/(home)/llms-full.txt/route.ts)
- [apps/docs/app/(home)/llms.mdx/[[...slug]]/route.ts](apps/docs/app/(home)/llms.mdx/[[...slug]]/route.ts)
- [apps/docs/app/(home)/llms.mdx/examples/[[...slug]]/route.ts](apps/docs/app/(home)/llms.mdx/examples/[[...slug]]/route.ts)
- [apps/docs/app/(home)/llms.txt/route.ts](apps/docs/app/(home)/llms.txt/route.ts)
- [apps/docs/app/(home)/page.tsx](apps/docs/app/(home)/page.tsx)
- [apps/docs/app/(home)/pricing.md/route.ts](apps/docs/app/(home)/pricing.md/route.ts)
- [apps/docs/app/(home)/pricing/page.tsx](apps/docs/app/(home)/pricing/page.tsx)
- [apps/docs/app/(home)/pricing/pricing-data.ts](apps/docs/app/(home)/pricing/pricing-data.ts)
- [apps/docs/app/(home)/pricing/pricing-plan-card.tsx](apps/docs/app/(home)/pricing/pricing-plan-card.tsx)
- [apps/docs/app/(home)/tap-llms.mdx/[[...slug]]/route.ts](apps/docs/app/(home)/tap-llms.mdx/[[...slug]]/route.ts)
- [apps/docs/app/(products)/tap/docs/[[...slug]]/page.tsx](apps/docs/app/(products)/tap/docs/[[...slug]]/page.tsx)
- [apps/docs/app/api/chat/route.ts](apps/docs/app/api/chat/route.ts)
- [apps/docs/app/api/doc/chat/route.ts](apps/docs/app/api/doc/chat/route.ts)
- [apps/docs/app/api/mcp/normalize-mcp-headers.integration.test.ts](apps/docs/app/api/mcp/normalize-mcp-headers.integration.test.ts)
- [apps/docs/app/api/mcp/normalize-mcp-headers.test.ts](apps/docs/app/api/mcp/normalize-mcp-headers.test.ts)
- [apps/docs/app/api/mcp/normalize-mcp-headers.ts](apps/docs/app/api/mcp/normalize-mcp-headers.ts)
- [apps/docs/app/api/mcp/route.ts](apps/docs/app/api/mcp/route.ts)
- [apps/docs/app/api/search/route.ts](apps/docs/app/api/search/route.ts)
- [apps/docs/app/api/xulux/chat/handler.ts](apps/docs/app/api/xulux/chat/handler.ts)
- [apps/docs/app/api/xulux/chat/resolve-model.test.ts](apps/docs/app/api/xulux/chat/resolve-model.test.ts)
- [apps/docs/app/api/xulux/chat/resolve-model.ts](apps/docs/app/api/xulux/chat/resolve-model.ts)
- [apps/docs/app/api/xulux/learn/preview-agent.ts](apps/docs/app/api/xulux/learn/preview-agent.ts)
- [apps/docs/app/layout.tsx](apps/docs/app/layout.tsx)
- [apps/docs/app/static.json/route.ts](apps/docs/app/static.json/route.ts)
- [apps/docs/components/builder/share-button.tsx](apps/docs/components/builder/share-button.tsx)
- [apps/docs/components/docs/assistant/assistant-action-bar.tsx](apps/docs/components/docs/assistant/assistant-action-bar.tsx)
- [apps/docs/components/docs/assistant/composer.tsx](apps/docs/components/docs/assistant/composer.tsx)
- [apps/docs/components/docs/assistant/context.tsx](apps/docs/components/docs/assistant/context.tsx)
- [apps/docs/components/docs/assistant/floating-composer.tsx](apps/docs/components/docs/assistant/floating-composer.tsx)
- [apps/docs/components/docs/assistant/footer.tsx](apps/docs/components/docs/assistant/footer.tsx)
- [apps/docs/components/docs/assistant/messages.tsx](apps/docs/components/docs/assistant/messages.tsx)
- [apps/docs/components/docs/assistant/panel.tsx](apps/docs/components/docs/assistant/panel.tsx)
- [apps/docs/components/docs/assistant/thread.tsx](apps/docs/components/docs/assistant/thread.tsx)
- [apps/docs/components/docs/layout/docs-header.tsx](apps/docs/components/docs/layout/docs-header.tsx)
- [apps/docs/components/docs/layout/docs-layout.tsx](apps/docs/components/docs/layout/docs-layout.tsx)
- [apps/docs/components/docs/platform/tree.ts](apps/docs/components/docs/platform/tree.ts)
- [apps/docs/components/home/hero.tsx](apps/docs/components/home/hero.tsx)
- [apps/docs/components/shared/footer.tsx](apps/docs/components/shared/footer.tsx)
- [apps/docs/components/shared/header.tsx](apps/docs/components/shared/header.tsx)
- [apps/docs/components/shared/more-dropdown.tsx](apps/docs/components/shared/more-dropdown.tsx)
- [apps/docs/components/shared/nav-items.tsx](apps/docs/components/shared/nav-items.tsx)
- [apps/docs/components/shared/search-dialog.tsx](apps/docs/components/shared/search-dialog.tsx)
- [apps/docs/components/shared/sub-project-layout.tsx](apps/docs/components/shared/sub-project-layout.tsx)
- [apps/docs/constants/model.ts](apps/docs/constants/model.ts)
- [apps/docs/content/docs/copilots/assistant-frame.mdx](apps/docs/content/docs/copilots/assistant-frame.mdx)
- [apps/docs/content/docs/copilots/make-assistant-visible.mdx](apps/docs/content/docs/copilots/make-assistant-visible.mdx)
- [apps/docs/content/docs/copilots/meta.json](apps/docs/content/docs/copilots/meta.json)
- [apps/docs/content/docs/copilots/model-context.mdx](apps/docs/content/docs/copilots/model-context.mdx)
- [apps/docs/content/docs/copilots/motivation.mdx](apps/docs/content/docs/copilots/motivation.mdx)
- [apps/docs/content/docs/copilots/use-assistant-instructions.mdx](apps/docs/content/docs/copilots/use-assistant-instructions.mdx)
- [apps/docs/content/docs/meta.json](apps/docs/content/docs/meta.json)
- [apps/docs/contexts/AssistantRuntimeProvider.tsx](apps/docs/contexts/AssistantRuntimeProvider.tsx)
- [apps/docs/instrumentation.ts](apps/docs/instrumentation.ts)
- [apps/docs/lib/ai/provider.ts](apps/docs/lib/ai/provider.ts)
- [apps/docs/lib/ai/telemetry.test.ts](apps/docs/lib/ai/telemetry.test.ts)
- [apps/docs/lib/ai/telemetry.ts](apps/docs/lib/ai/telemetry.ts)
- [apps/docs/lib/analytics.test.ts](apps/docs/lib/analytics.test.ts)
- [apps/docs/lib/analytics.ts](apps/docs/lib/analytics.ts)
- [apps/docs/lib/assistant-analytics-helpers.test.ts](apps/docs/lib/assistant-analytics-helpers.test.ts)
- [apps/docs/lib/assistant-analytics-helpers.ts](apps/docs/lib/assistant-analytics-helpers.ts)
- [apps/docs/lib/assistant-metrics.test.ts](apps/docs/lib/assistant-metrics.test.ts)
- [apps/docs/lib/assistant-metrics.ts](apps/docs/lib/assistant-metrics.ts)
- [apps/docs/lib/constants.ts](apps/docs/lib/constants.ts)
- [apps/docs/lib/get-llm-text.tsx](apps/docs/lib/get-llm-text.tsx)
- [apps/docs/lib/llms-index.ts](apps/docs/lib/llms-index.ts)
- [apps/docs/lib/validate-input.ts](apps/docs/lib/validate-input.ts)
- [apps/docs/lib/xulux/learn/courses/build-generative-ui-assistant/stages/S1/project/app/api/chat/route.ts](apps/docs/lib/xulux/learn/courses/build-generative-ui-assistant/stages/S1/project/app/api/chat/route.ts)
- [apps/docs/lib/xulux/learn/courses/build-generative-ui-assistant/stages/S3/project/app/api/chat/route.ts](apps/docs/lib/xulux/learn/courses/build-generative-ui-assistant/stages/S3/project/app/api/chat/route.ts)
- [apps/docs/next.config.ts](apps/docs/next.config.ts)
- [apps/docs/public/icons/kimi.svg](apps/docs/public/icons/kimi.svg)
- [packages/react/src/model-context/frame/SPEC_AssistantFrame.md](packages/react/src/model-context/frame/SPEC_AssistantFrame.md)
- [packages/react/tsconfig.json](packages/react/tsconfig.json)
- [python/assistant-transport-backend/setup.py](python/assistant-transport-backend/setup.py)
- [scripts/cleanup-monorepo.sh](scripts/cleanup-monorepo.sh)
- [templates/cloud-clerk/proxy.ts](templates/cloud-clerk/proxy.ts)

</details>



This document describes the architecture of the documentation website located at `apps/docs/`. The site serves as the primary documentation portal for assistant-ui, providing technical guides, API references, examples, and an AI-powered documentation assistant.

## Purpose and Scope

The documentation site is a Next.js application built with **Fumadocs**, a specialized documentation framework. It serves as a unified platform for:

- **Technical Documentation**: MDX-based guides and API references organized via a page tree [apps/docs/components/docs/layout/docs-header.tsx:6-9]().
- **AI-Powered Docs Chat**: A specialized assistant trained on the documentation and repository source code using the Vercel AI SDK [apps/docs/app/api/doc/chat/route.ts:233-240]().
- **Developer Resource Discovery**: Specialized routes for LLM consumption (e.g., `llms.txt`) and MCP tool integration [apps/docs/next.config.ts:142-162]().
- **Interactive Demonstrations**: Integrated playgrounds and Generative UI examples [apps/docs/app/(home)/page.tsx:22-26]().

## Technology Stack

The documentation site uses the following core technologies:

| Technology | Purpose |
|------------|---------|
| **Next.js** | React framework using the App Router [apps/docs/next.config.ts:60-65](). |
| **Fumadocs** | Framework for content collections, navigation trees, and MDX processing [apps/docs/next.config.ts:1-1](). |
| **assistant-ui** | Powers the interactive "Ask AI" documentation chat [apps/docs/components/docs/assistant/thread.tsx:1-8](). |
| **Vercel AI SDK** | Backend streaming and tool execution for the Docs Chat [apps/docs/app/api/doc/chat/route.ts:18-26](). |
| **Vector** | Integration for AI-powered site-wide search and support [apps/docs/app/layout.tsx:87-95](). |
| **Umami** | Privacy-focused analytics integration [apps/docs/app/layout.tsx:81-86](). |

**Sources:** [apps/docs/next.config.ts:1-65](), [apps/docs/app/layout.tsx:81-95](), [apps/docs/app/api/doc/chat/route.ts:1-26]()

## Application Structure and Content Organization

The application is structured to separate marketing concerns from technical documentation content, utilizing Fumadocs for content management.

### System Components Diagram
The following diagram bridges the high-level site structure with specific code entities and configurations.

Title: Documentation Site Component Architecture
```mermaid
graph TD
    subgraph "apps/docs (Next.js App)"
        Config["next.config.ts<br/>(Fumadocs & AUI Config)"]
        ModelConst["constants/model.ts<br/>(LLM Definitions)"]
        
        subgraph "App Router (app/)"
            Layout["app/layout.tsx<br/>Root Layout"]
            Home["(home)/page.tsx<br/>Marketing Home"]
            ChatAPI["app/api/doc/chat/route.ts<br/>Docs AI Backend"]
            GeneralChat["app/api/chat/route.ts<br/>General AI Backend"]
        end
        
        subgraph "Components"
            Header["components/shared/header.tsx<br/>Global Header"]
            DocsHeader["components/docs/layout/docs-header.tsx<br/>Docs Header"]
            AssistantThread["components/docs/assistant/thread.tsx<br/>Ask AI UI"]
        end
    end

    Config --> Layout
    Layout --> Provider["app/provider.tsx"]
    AssistantThread --> ModelConst
    ChatAPI --> RepoTools["createRepoTools()"]
    RepoTools --> SourceSnapshot["generated/source-snapshot.json"]
    GeneralChat --> AISDKToolkit["AISDKToolkit"]
```

**Sources:** [apps/docs/app/layout.tsx:75-118](), [apps/docs/app/api/doc/chat/route.ts:31-60](), [apps/docs/components/docs/assistant/thread.tsx:1-20](), [apps/docs/app/api/chat/route.ts:22-23]()

### Content Collections and MDX
Fumadocs manages the content via a structured page tree. The order of main documentation sections is defined in the metadata configuration [apps/docs/content/docs/meta.json:1-18]().
- **Page Organization**: Sections include `getting-started`, `guides`, `tools`, `primitives`, `ui`, `runtimes`, and `integrations` [apps/docs/content/docs/meta.json:3-9]().
- **Specialized Content**: The site hosts documentation for cross-platform targets like `react-native` and `ink` [apps/docs/content/docs/meta.json:10-11]().
- **Rewrites**: `next.config.ts` handles complex rewrites for legacy paths and LLM-specific markdown endpoints [apps/docs/next.config.ts:91-253]().

**Sources:** [apps/docs/content/docs/meta.json:1-18](), [apps/docs/next.config.ts:91-253]()

## AI-Powered Documentation Assistant

The documentation site features an integrated AI assistant ("Ask AI") that helps users navigate the library and the codebase.

### Frontend Implementation (`components/docs/assistant`)
The documentation assistant is built using `assistant-ui` primitives:
- **AssistantThread**: The main chat interface, utilizing `ThreadPrimitive.Root` and `ThreadPrimitive.Viewport` [apps/docs/components/docs/assistant/thread.tsx:95-118]().
- **AskAIButton**: A global trigger button in the header that toggles the assistant panel, accessible via `⌘I` shortcut [apps/docs/components/docs/layout/docs-header.tsx:35-53]().
- **Model Selection**: Supports various models including `GPT-5.6 Luna` and `Gemini 3.1 Flash Lite` defined in the models constant [apps/docs/constants/model.ts:1-49]().

### Backend Implementation (`app/api/doc/chat`)
The chat backend uses the Vercel AI SDK to provide a RAG-enhanced experience:
- **Repo Tools**: The `createRepoTools` function provides the LLM with `bash` and `readFile` tools to inspect the actual repository source code, powered by a `source-snapshot.json` generated during build time [apps/docs/app/api/doc/chat/route.ts:183-232]().
- **Source Resolution**: The `resolveDocPage` function maps slugs to Fumadocs pages to inject relevant documentation context into the prompt [apps/docs/app/api/doc/chat/route.ts:149-162]().
- **Message Pruning**: Uses `pruneMessages` with `DOC_CHAT_PRUNE_OPTIONS` to manage context window limits [apps/docs/app/api/doc/chat/route.ts:166-181]().

**Sources:** [apps/docs/app/api/doc/chat/route.ts:1-240](), [apps/docs/components/docs/assistant/thread.tsx:1-206](), [apps/docs/constants/model.ts:1-49](), [apps/docs/components/docs/layout/docs-header.tsx:35-53]()

## LLM and Search Optimization

The site is optimized for both human readers and AI agents (LLMs).

### LLM-Friendly Content Exposure
Next.js rewrites and routes provide raw markdown versions of pages for LLMs:
- **Markdown Rewrites**: The `next.config.ts` handles rewrites based on the `accept: text/markdown` header, directing requests to `llms.mdx` routes [apps/docs/next.config.ts:224-253]().
- **llms.txt**: A documentation index is served at `/llms.txt`, providing a structured index for AI agents [apps/docs/app/layout.tsx:104-111]().
- **MCP Integration**: The site serves Model Context Protocol (MCP) endpoints at `/api/mcp` and `/.well-known/mcp` to allow IDEs and AI agents to discover documentation tools [apps/docs/next.config.ts:143-158]().

**Sources:** [apps/docs/next.config.ts:143-253](), [apps/docs/app/layout.tsx:104-111]()

## Navigation and Layout Architecture

The site uses a layered layout system to handle different sections (Docs, Home, API).

### Navigation Logic Diagram

Title: Documentation Navigation and Data Flow
```mermaid
graph TD
    subgraph "Navigation Components"
        DocsHeader["components/docs/layout/docs-header.tsx"]
        Header["components/shared/header.tsx"]
        Footer["components/shared/footer.tsx"]
    end

    subgraph "Data Entities"
        NAV_ITEMS["lib/constants.ts<br/>(NAV_ITEMS)"]
        MODELS["constants/model.ts<br/>(MODELS)"]
        FOOTER_LINKS["components/shared/footer.tsx<br/>(FOOTER_LINKS)"]
    end

    Header --> NAV_ITEMS
    DocsHeader --> NAV_ITEMS
    Footer --> FOOTER_LINKS
    DocsHeader -.-> AskAIButton
    AskAIButton -.-> MODELS
```

**Sources:** [apps/docs/components/docs/layout/docs-header.tsx:9-9](), [apps/docs/components/shared/footer.tsx:16-63](), [apps/docs/lib/constants.ts:124-237](), [apps/docs/constants/model.ts:1-49]()

### Specialized Layouts
- **DocsHeader**: Handles documentation-specific navigation, search via `fumadocs-ui`, and the "Ask AI" panel trigger [apps/docs/components/docs/layout/docs-header.tsx:129-221]().
- **HeaderSearch**: A specialized button that opens the Fumadocs search context [apps/docs/components/docs/layout/docs-header.tsx:55-77]().
- **Footer**: Organized into Product, Resources, Open Source, Company, and Legal categories using `FOOTER_LINKS` [apps/docs/components/shared/footer.tsx:16-63]().

**Sources:** [apps/docs/components/docs/layout/docs-header.tsx:55-221](), [apps/docs/components/shared/footer.tsx:16-63]()

---

# Page: Example Projects

# Example Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/builder/create-dialog.tsx](apps/docs/components/builder/create-dialog.tsx)
- [apps/docs/components/docs/demo-iframe.tsx](apps/docs/components/docs/demo-iframe.tsx)
- [apps/docs/components/examples/chatgpt.tsx](apps/docs/components/examples/chatgpt.tsx)
- [apps/docs/components/examples/claude.tsx](apps/docs/components/examples/claude.tsx)
- [apps/docs/components/examples/gemini.tsx](apps/docs/components/examples/gemini.tsx)
- [apps/docs/components/examples/grok.tsx](apps/docs/components/examples/grok.tsx)
- [apps/docs/components/examples/perplexity.tsx](apps/docs/components/examples/perplexity.tsx)
- [apps/docs/components/home/copy-command-button.tsx](apps/docs/components/home/copy-command-button.tsx)
- [apps/docs/components/home/example-showcase.tsx](apps/docs/components/home/example-showcase.tsx)
- [apps/docs/content/examples/ai-sdk.mdx](apps/docs/content/examples/ai-sdk.mdx)
- [apps/docs/content/examples/chatgpt.mdx](apps/docs/content/examples/chatgpt.mdx)
- [apps/docs/content/examples/claude.mdx](apps/docs/content/examples/claude.mdx)
- [apps/docs/content/examples/form-demo.mdx](apps/docs/content/examples/form-demo.mdx)
- [apps/docs/content/examples/gemini.mdx](apps/docs/content/examples/gemini.mdx)
- [apps/docs/content/examples/grok.mdx](apps/docs/content/examples/grok.mdx)
- [apps/docs/content/examples/mem0.mdx](apps/docs/content/examples/mem0.mdx)
- [apps/docs/content/examples/modal.mdx](apps/docs/content/examples/modal.mdx)
- [apps/docs/content/examples/perplexity.mdx](apps/docs/content/examples/perplexity.mdx)
- [apps/docs/content/examples/stockbroker.mdx](apps/docs/content/examples/stockbroker.mdx)
- [apps/docs/lib/examples.ts](apps/docs/lib/examples.ts)
- [apps/docs/mdx-components.tsx](apps/docs/mdx-components.tsx)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/docs/public/screenshot/examples/grok.png](apps/docs/public/screenshot/examples/grok.png)
- [apps/docs/styles/animate.css](apps/docs/styles/animate.css)
- [apps/registry/app/ai-sdk/assistant.tsx](apps/registry/app/ai-sdk/assistant.tsx)
- [apps/registry/app/api/chat/route.ts](apps/registry/app/api/chat/route.ts)
- [apps/registry/package.json](apps/registry/package.json)
- [examples/with-ag-ui/package.json](examples/with-ag-ui/package.json)
- [examples/with-artifacts/package.json](examples/with-artifacts/package.json)
- [examples/with-chain-of-thought/package.json](examples/with-chain-of-thought/package.json)
- [examples/with-cloud-standalone/package.json](examples/with-cloud-standalone/package.json)
- [examples/with-cloud/package.json](examples/with-cloud/package.json)
- [examples/with-custom-thread-list/package.json](examples/with-custom-thread-list/package.json)
- [examples/with-elevenlabs-scribe/package.json](examples/with-elevenlabs-scribe/package.json)
- [examples/with-external-store/package.json](examples/with-external-store/package.json)
- [examples/with-ffmpeg/app/MyRuntimeProvider.tsx](examples/with-ffmpeg/app/MyRuntimeProvider.tsx)
- [examples/with-ffmpeg/app/api/chat/route.ts](examples/with-ffmpeg/app/api/chat/route.ts)
- [examples/with-ffmpeg/package.json](examples/with-ffmpeg/package.json)
- [examples/with-generative-ui/app/globals.css](examples/with-generative-ui/app/globals.css)
- [examples/with-generative-ui/app/layout.tsx](examples/with-generative-ui/app/layout.tsx)
- [examples/with-generative-ui/components.json](examples/with-generative-ui/components.json)
- [examples/with-generative-ui/components/chart-tool-ui.tsx](examples/with-generative-ui/components/chart-tool-ui.tsx)
- [examples/with-generative-ui/components/contact-form-tool-ui.tsx](examples/with-generative-ui/components/contact-form-tool-ui.tsx)
- [examples/with-generative-ui/components/date-picker-tool-ui.tsx](examples/with-generative-ui/components/date-picker-tool-ui.tsx)
- [examples/with-generative-ui/components/location-tool-ui.tsx](examples/with-generative-ui/components/location-tool-ui.tsx)
- [examples/with-langgraph/package.json](examples/with-langgraph/package.json)
- [examples/with-react-hook-form/.env.example](examples/with-react-hook-form/.env.example)
- [examples/with-react-hook-form/app/MyRuntimeProvider.tsx](examples/with-react-hook-form/app/MyRuntimeProvider.tsx)
- [examples/with-react-hook-form/app/api/chat/route.ts](examples/with-react-hook-form/app/api/chat/route.ts)
- [examples/with-react-hook-form/app/globals.css](examples/with-react-hook-form/app/globals.css)
- [examples/with-react-hook-form/app/layout.tsx](examples/with-react-hook-form/app/layout.tsx)
- [examples/with-react-hook-form/app/page.tsx](examples/with-react-hook-form/app/page.tsx)
- [examples/with-react-hook-form/components.json](examples/with-react-hook-form/components.json)
- [examples/with-react-hook-form/components/SignupForm.tsx](examples/with-react-hook-form/components/SignupForm.tsx)
- [examples/with-react-hook-form/package.json](examples/with-react-hook-form/package.json)
- [package.json](package.json)

</details>



This document catalogs the example applications in the `examples/` and `apps/` directories of the assistant-ui monorepo. These projects serve as reference implementations for various integration patterns, including backend adapters, specialized UI frameworks, and cross-framework bridges like Vue and Svelte.

## Overview

The example ecosystem is designed to demonstrate how `@assistant-ui/react` and its underlying `@assistant-ui/store` interact with external ecosystems like the Vercel AI SDK, LangGraph, and cross-platform frameworks like Expo or React Ink.

### Key Integration Categories

| Category | Key Examples | Primary Packages |
|:---|:---|:---|
| **AI Frameworks** | `with-ai-sdk`, `with-langgraph`, `with-artifacts`, `with-opencode`, `with-pi`, `with-eve` | `@assistant-ui/react-ai-sdk`, `@assistant-ui/react-langgraph`, `@assistant-ui/react-pi`, `@assistant-ui/eve` |
| **Form & Data** | `with-react-hook-form`, `with-ag-ui`, `with-tanstack` | `@assistant-ui/react-hook-form` |
| **Cross-Platform** | `with-expo`, `with-react-router`, `with-react-ink`, `with-vue`, `with-svelte` | `@assistant-ui/react-native`, `@assistant-ui/react-ink`, `@assistant-ui/vue`, `@assistant-ui/svelte` |
| **State & Storage** | `with-external-store`, `with-store`, `with-tap-runtime`, `with-resumable-stream` | `@assistant-ui/react`, `@assistant-ui/store`, `assistant-stream` |
| **Generative UI** | `with-generative-ui`, `with-interactables`, `with-artifacts` | `@assistant-ui/react`, `@assistant-ui/react-generative-ui` |
| **Voice & Speech** | `with-livekit`, `with-elevenlabs-conversational`, `with-elevenlabs-scribe` | `livekit-client`, `@assistant-ui/react-elevenlabs` |

Sources: [apps/docs/package.json:17-32](), [examples/with-react-hook-form/package.json:12-17](), [examples/with-elevenlabs-scribe/package.json:9-13](), [examples/with-custom-thread-list/package.json:13-18]()

## Core Example Projects

### with-langgraph
Demonstrates integration with LangGraph, focusing on complex agentic workflows and human-in-the-loop (HITL) patterns.

*   **Implementation**: Uses `@assistant-ui/react-langchain` to bridge LangGraph's streaming SDK with the assistant-ui runtime [examples/with-langgraph/package.json:13-17]().
*   **Backend Connectivity**: Utilizes `@langchain/langgraph-sdk` for server-side state management and checkpointing [examples/with-langgraph/package.json:16-16]().
*   **UI Layer**: Implements a standard chat interface with Markdown support via `@assistant-ui/react-markdown` [examples/with-langgraph/package.json:14-15]().

Sources: [examples/with-langgraph/package.json:1-38]()

### with-ai-sdk
Showcases chat persistence and model management using the Vercel AI SDK.

*   **Implementation**: Uses `useChatRuntime` from `@assistant-ui/react-ai-sdk` to integrate with `ai` and `@ai-sdk/openai` [apps/docs/package.json:17-23]().
*   **Tool Support**: Demonstrates frontend tool execution via `frontendTools` helper in the API route [apps/registry/app/api/chat/route.ts:2-25]().
*   **Persistence**: Demonstrates chat persistence and integration with Vercel's `ai` package [examples/with-custom-thread-list/package.json:12-17]().

Sources: [apps/docs/package.json:17-23](), [apps/registry/app/api/chat/route.ts:1-31](), [examples/with-custom-thread-list/package.json:11-27]()

### with-vue & with-nuxt
The primary examples for Vue.js integration, demonstrating the framework-agnostic nature of the store layer.

*   **Bridges**: Uses `@assistant-ui/vue` to bridge the `@assistant-ui/store` into Vue via `<AuiProvider>`, `useAui`, and `useAuiState`.
*   **Architecture**: Relies on a standalone shim to resolve shared runtime code without a React dependency.

Sources: [apps/docs/lib/examples.ts:1-154]()

### with-svelte & with-sveltekit
Demonstrates Svelte integration using the `@assistant-ui/svelte` package.

*   **Primitives**: Uses Svelte-native builders like `threadMessages()`, `composerInput()`, and `threadViewport()`.
*   **State Management**: Utilizes `useAuiState` to track thread status and assistant responses.
*   **Directives**: Employs framework-specific bindings to connect the scroll viewport to the runtime.

Sources: [apps/docs/package.json:1-124]()

### with-artifacts
Demonstrates a Claude-style "Artifacts" interface where the AI generates and previews code/websites in a side panel.

*   **Implementation**: Open source implementation of Claude Artifacts where users ask the bot to generate websites [apps/docs/lib/examples.ts:92-99]().
*   **Data Flow**: The UI monitors tool calls to trigger the artifacts preview window.

Sources: [apps/docs/lib/examples.ts:92-99]()

## Showcase & Clones

The documentation includes high-fidelity clones of popular AI interfaces to demonstrate the styling flexibility of the primitive system.

| Clone | Component Path | Key UI Features |
|:---|:---|:---|
| **ChatGPT** | `chatgpt.tsx` | `rounded-[28px]` composer, 4-state primary action (Cancel/Stop/Send/Dictate) [apps/docs/components/examples/chatgpt.tsx:90-190](). |
| **Perplexity** | `perplexity.tsx` | Search/Research mode picker and specialized empty state layout [apps/docs/components/home/example-showcase.tsx:85-93](). |
| **Claude** | `claude.tsx` | High-fidelity reproduction of Anthropic's Claude interface [apps/docs/components/examples/claude.tsx:1-20](). |
| **Gemini** | `gemini.tsx` | Google Gemini-inspired UI with specialized prompt suggestions [apps/docs/components/examples/gemini.tsx:9-82](). |

Sources: [apps/docs/components/examples/chatgpt.tsx:43-125](), [apps/docs/components/home/example-showcase.tsx:28-99](), [apps/docs/components/examples/gemini.tsx:9-82]()

## Technical Architecture: Example Data Flow

**React Hook Form Integration Flow**

Title: Form-AI Integration Architecture
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UserMsg["'Help me sign up as John Doe'"]
        AIResponse["'I've filled the form for you'"]
    end

    subgraph "Code Entity Space (@assistant-ui/react-hook-form)"
        SignupForm["SignupForm.tsx"]
        RHF["react-hook-form"]
        AuiRHF["useAssistantForm"]
        Runtime["useChatRuntime"]
        ChatRoute["api/chat/route.ts"]
    end

    UserMsg --> Runtime
    Runtime --> ChatRoute
    ChatRoute --> AIResponse
    AIResponse -- "Tool Call: set_form_value" --> AuiRHF
    AuiRHF --> RHF
    RHF --> SignupForm
```

Sources: [examples/with-react-hook-form/package.json:11-26](), [examples/with-react-hook-form/components/SignupForm.tsx:1-30](), [examples/with-react-hook-form/app/api/chat/route.ts:1-20]()

**ChatGPT Action State Machine**

Title: ChatGPT Composer Action Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Typing["User is typing..."]
        Running["AI is responding..."]
        Voice["User is speaking..."]
    end

    subgraph "Code Entity Space (chatgpt.tsx)"
        CompRoot["ComposerPrimitive.Root"]
        CompSend["ComposerPrimitive.Send"]
        CompCancel["ComposerPrimitive.Cancel"]
        CompDictate["ComposerPrimitive.Dictate"]
        ThreadState["s.thread.isRunning"]
        DictState["s.composer.dictation"]
    end

    Typing -- "isRunning=false, dictation=null" --> CompSend
    Running -- "isRunning=true" --> CompCancel
    Voice -- "dictation!=null" --> CompDictate
```

Sources: [apps/docs/components/examples/chatgpt.tsx:127-190](), [apps/docs/components/examples/chatgpt.tsx:90-123]()

## Specialized Integration Examples

### with-react-hook-form
Integrates assistant-ui with standard React form libraries to allow AI-assisted form completion.
*   **Implementation**: Uses `@assistant-ui/react-hook-form` to sync AI tool calls with form state [examples/with-react-hook-form/package.json:15-15]().
*   **Components**: Features a `SignupForm` component that responds to AI instructions [examples/with-react-hook-form/components/SignupForm.tsx:1-30]().

Sources: [examples/with-react-hook-form/package.json:1-40](), [examples/with-react-hook-form/app/MyRuntimeProvider.tsx:1-18]()

### with-ffmpeg
Demonstrates client-side heavy tool execution by running FFmpeg in the browser.
*   **Implementation**: Uses `@ffmpeg/ffmpeg` and `@ffmpeg/util` within the assistant runtime [examples/with-ffmpeg/package.json:17-18]().
*   **Data Flow**: The AI generates shell commands or parameters which are executed locally via the FFmpeg WASM binary.

Sources: [examples/with-ffmpeg/package.json:1-41]()

### with-generative-ui
Showcases the ability to render rich React components (charts, date pickers) directly in the chat stream.
*   **Components**: Includes `chart-tool-ui.tsx` and `date-picker-tool-ui.tsx` [examples/with-generative-ui/components/chart-tool-ui.tsx:1-20]().
*   **Framework**: Relies on `@assistant-ui/react-generative-ui` to manage the lifecycle of interactive components within the thread.

Sources: [apps/docs/package.json:26-26](), [examples/with-generative-ui/components/chart-tool-ui.tsx:1-20]()

### with-pi (Pi coding-agent)
Demonstrates the integration with the Pi coding agent runtime, using specialized adapters to handle coding tasks and repository interactions.
*   **Package**: Utilizes `@assistant-ui/react-pi` (internal workspace package).

Sources: [apps/docs/package.json:1-124]()

---

# Page: Cross-Platform and Framework Support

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

# Page: React Native Support

# React Native Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/bright-queues-6115.md](.changeset/bright-queues-6115.md)
- [.changeset/threadlistitem-active-state.md](.changeset/threadlistitem-active-state.md)
- [.changeset/threadlistnew-active-state.md](.changeset/threadlistnew-active-state.md)
- [apps/docs/content/docs/guides/virtualization.mdx](apps/docs/content/docs/guides/virtualization.mdx)
- [apps/docs/content/docs/ink/hooks.mdx](apps/docs/content/docs/ink/hooks.mdx)
- [apps/docs/content/docs/migrations/toolkit-tools.mdx](apps/docs/content/docs/migrations/toolkit-tools.mdx)
- [apps/docs/content/docs/primitives/thread.mdx](apps/docs/content/docs/primitives/thread.mdx)
- [apps/docs/content/docs/react-native/adapters.mdx](apps/docs/content/docs/react-native/adapters.mdx)
- [apps/docs/content/docs/react-native/custom-backend.mdx](apps/docs/content/docs/react-native/custom-backend.mdx)
- [apps/docs/content/docs/react-native/hooks.mdx](apps/docs/content/docs/react-native/hooks.mdx)
- [apps/docs/content/docs/react-native/index.mdx](apps/docs/content/docs/react-native/index.mdx)
- [apps/docs/content/docs/react-native/meta.json](apps/docs/content/docs/react-native/meta.json)
- [apps/docs/content/docs/react-native/migration.mdx](apps/docs/content/docs/react-native/migration.mdx)
- [apps/docs/content/docs/react-native/primitives.mdx](apps/docs/content/docs/react-native/primitives.mdx)
- [apps/docs/content/docs/tools/backend.mdx](apps/docs/content/docs/tools/backend.mdx)
- [apps/docs/content/docs/tools/mcp.mdx](apps/docs/content/docs/tools/mcp.mdx)
- [apps/docs/content/docs/tools/tool-ui.mdx](apps/docs/content/docs/tools/tool-ui.mdx)
- [examples/with-virtualized-thread/README.md](examples/with-virtualized-thread/README.md)
- [examples/with-virtualized-thread/app/VirtualizedThread.tsx](examples/with-virtualized-thread/app/VirtualizedThread.tsx)
- [packages/core/src/react/model-context/external-tool.ts](packages/core/src/react/model-context/external-tool.ts)
- [packages/core/src/react/primitive-hooks/useThreadMessageIds.ts](packages/core/src/react/primitive-hooks/useThreadMessageIds.ts)
- [packages/core/src/react/primitives/generativeUI/GenerativeUI.tsx](packages/core/src/react/primitives/generativeUI/GenerativeUI.tsx)
- [packages/core/src/react/primitives/thread/ThreadMessages.tsx](packages/core/src/react/primitives/thread/ThreadMessages.tsx)
- [packages/core/src/react/providers/MessageByIdProvider.tsx](packages/core/src/react/providers/MessageByIdProvider.tsx)
- [packages/react-ink/src/hooks/notification-channels.ts](packages/react-ink/src/hooks/notification-channels.ts)
- [packages/react-ink/src/hooks/useNotification.ts](packages/react-ink/src/hooks/useNotification.ts)
- [packages/react-ink/src/primitives/thread.ts](packages/react-ink/src/primitives/thread.ts)
- [packages/react-ink/src/primitives/threadList/ThreadListNew.test.tsx](packages/react-ink/src/primitives/threadList/ThreadListNew.test.tsx)
- [packages/react-ink/src/primitives/threadList/ThreadListNew.tsx](packages/react-ink/src/primitives/threadList/ThreadListNew.tsx)
- [packages/react-ink/src/primitives/threadListItem/ThreadListItemTrigger.test.tsx](packages/react-ink/src/primitives/threadListItem/ThreadListItemTrigger.test.tsx)
- [packages/react-ink/src/primitives/threadListItem/ThreadListItemTrigger.tsx](packages/react-ink/src/primitives/threadListItem/ThreadListItemTrigger.tsx)
- [packages/react-ink/src/tests/useNotification.test.tsx](packages/react-ink/src/tests/useNotification.test.tsx)
- [packages/react-ink/src/toolkit.test.ts](packages/react-ink/src/toolkit.test.ts)
- [packages/react-ink/src/toolkit.ts](packages/react-ink/src/toolkit.ts)
- [packages/react-native/src/primitives/accessibilityRole.test.tsx](packages/react-native/src/primitives/accessibilityRole.test.tsx)
- [packages/react-native/src/primitives/branchPicker/BranchPickerNext.tsx](packages/react-native/src/primitives/branchPicker/BranchPickerNext.tsx)
- [packages/react-native/src/primitives/branchPicker/BranchPickerPrevious.tsx](packages/react-native/src/primitives/branchPicker/BranchPickerPrevious.tsx)
- [packages/react-native/src/primitives/composer.ts](packages/react-native/src/primitives/composer.ts)
- [packages/react-native/src/primitives/composer/ComposerQueue.test.tsx](packages/react-native/src/primitives/composer/ComposerQueue.test.tsx)
- [packages/react-native/src/primitives/composer/ComposerQueue.tsx](packages/react-native/src/primitives/composer/ComposerQueue.tsx)
- [packages/react-native/src/primitives/composer/ComposerQuote.test.tsx](packages/react-native/src/primitives/composer/ComposerQuote.test.tsx)
- [packages/react-native/src/primitives/composer/ComposerQuote.tsx](packages/react-native/src/primitives/composer/ComposerQuote.tsx)
- [packages/react-native/src/primitives/composer/ComposerQuoteDismiss.tsx](packages/react-native/src/primitives/composer/ComposerQuoteDismiss.tsx)
- [packages/react-native/src/primitives/composer/ComposerQuoteText.tsx](packages/react-native/src/primitives/composer/ComposerQuoteText.tsx)
- [packages/react-native/src/primitives/queueItem/QueueItemRemove.tsx](packages/react-native/src/primitives/queueItem/QueueItemRemove.tsx)
- [packages/react-native/src/primitives/queueItem/QueueItemSteer.tsx](packages/react-native/src/primitives/queueItem/QueueItemSteer.tsx)
- [packages/react-native/src/primitives/suggestion/SuggestionTrigger.tsx](packages/react-native/src/primitives/suggestion/SuggestionTrigger.tsx)
- [packages/react-native/src/primitives/thread/ThreadMessages.test.tsx](packages/react-native/src/primitives/thread/ThreadMessages.test.tsx)
- [packages/react-native/src/primitives/thread/ThreadMessages.tsx](packages/react-native/src/primitives/thread/ThreadMessages.tsx)
- [packages/react-native/src/primitives/thread/ThreadSuggestion.tsx](packages/react-native/src/primitives/thread/ThreadSuggestion.tsx)
- [packages/react-native/src/primitives/threadList/ThreadListNew.test.tsx](packages/react-native/src/primitives/threadList/ThreadListNew.test.tsx)
- [packages/react-native/src/primitives/threadList/ThreadListNew.tsx](packages/react-native/src/primitives/threadList/ThreadListNew.tsx)
- [packages/react-native/src/primitives/threadListItem/ThreadListItemArchive.tsx](packages/react-native/src/primitives/threadListItem/ThreadListItemArchive.tsx)
- [packages/react-native/src/primitives/threadListItem/ThreadListItemDelete.tsx](packages/react-native/src/primitives/threadListItem/ThreadListItemDelete.tsx)
- [packages/react-native/src/primitives/threadListItem/ThreadListItemTrigger.test.tsx](packages/react-native/src/primitives/threadListItem/ThreadListItemTrigger.test.tsx)
- [packages/react-native/src/primitives/threadListItem/ThreadListItemTrigger.tsx](packages/react-native/src/primitives/threadListItem/ThreadListItemTrigger.tsx)
- [packages/react-native/src/primitives/threadListItem/ThreadListItemUnarchive.tsx](packages/react-native/src/primitives/threadListItem/ThreadListItemUnarchive.tsx)
- [packages/react/src/primitives/thread.ts](packages/react/src/primitives/thread.ts)
- [packages/react/src/tests/DataRenderers.test.tsx](packages/react/src/tests/DataRenderers.test.tsx)
- [packages/react/src/tests/generative-ui.test.tsx](packages/react/src/tests/generative-ui.test.tsx)
- [packages/react/src/tests/threadMessageById.test.tsx](packages/react/src/tests/threadMessageById.test.tsx)

</details>



The `@assistant-ui/react-native` package provides a first-class integration for building AI chat interfaces on mobile platforms using React Native and Expo. It shares the same core runtime logic as the web-based `@assistant-ui/react` package while providing native-specific primitives built on standard React Native components like `View`, `Text`, `TextInput`, and `FlatList` [[apps/docs/content/docs/react-native/primitives.mdx:6-8]]().

## Overview

The React Native implementation is designed for high code reuse between web and mobile. The "Natural Language Space" (the conversation logic) is managed by the shared `@assistant-ui/core` runtime, while the UI layer is specialized for the native environment. This allows developers to reuse existing runtime setups, tool definitions, and model adapters across platforms [[apps/docs/content/docs/react-native/index.mdx:113-115]]().

### System Architecture: Web vs. Native

The following diagram illustrates how the core runtime remains constant while the UI layer adapts to the platform.

**Diagram: Cross-Platform Runtime Sharing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (@assistant-ui/core)"
        AuiRuntime["AssistantRuntime"]
        RuntimeAdapter["RuntimeAdapter"]
        ThreadHistoryAdapter["ThreadHistoryAdapter"]
    end

    subgraph "CodeEntitySpace (Web)"
        AuiReact["@assistant-ui/react"]
        W_T["ThreadPrimitive.Root"]
        W_C["ComposerPrimitive.Root"]
    end

    subgraph "CodeEntitySpace (Native)"
        AuiReactNative["@assistant-ui/react-native"]
        N_T["ThreadPrimitive.Root (View)"]
        N_M["ThreadPrimitive.MessagesFlatList (FlatList)"]
        N_C["ComposerPrimitive.Input (TextInput)"]
    end

    AuiRuntime --> AuiReact
    AuiRuntime --> AuiReactNative
    AuiReact --> W_T
    AuiReact --> W_C
    AuiReactNative --> N_T
    AuiReactNative --> N_M
    AuiReactNative --> N_C
    RuntimeAdapter -.-> AuiRuntime
```
Sources: [[apps/docs/content/docs/react-native/primitives.mdx:6-10]](), [[apps/docs/content/docs/react-native/index.mdx:143-149]](), [[packages/react-native/src/primitives/thread/ThreadMessages.tsx:61-70]]()

## Core Primitives

Primitives in React Native are thin wrappers around React Native components that integrate with the assistant-ui runtime. They accept standard React Native props and add runtime-aware behavior [[apps/docs/content/docs/react-native/primitives.mdx:6-8]]().

### UI Components
*   **`AssistantRuntimeProvider`**: The top-level provider that injects the runtime into the component tree [[apps/docs/content/docs/react-native/index.mdx:256-258]]().
*   **`ThreadPrimitive.MessagesFlatList`**: The canonical React Native message viewport backed by `FlatList`. It handles `autoScroll`, `scrollToBottomOnRunStart`, and manages message context so that hooks work inside children [[apps/docs/content/docs/react-native/primitives.mdx:60-78]]().
*   **`ThreadPrimitive.MessageByIndex`**: Renders a single message at a specific index, providing context for `useAuiState((s) => s.message)` [[apps/docs/content/docs/react-native/primitives.mdx:82-84]]().
*   **`ComposerPrimitive.Input`**: A `TextInput` wired to the composer runtime. Value and cursor-aware editing are managed automatically [[apps/docs/content/docs/react-native/primitives.mdx:242-244]]().
*   **`AuiIf`**: Conditional rendering primitive based on the assistant state (e.g., `s.thread.isRunning`), replacing deprecated `If` and `Empty` components [[apps/docs/content/docs/react-native/primitives.mdx:177-191]]().
*   **`ThreadListNew`**: A `Pressable` component that triggers the creation of a new thread and tracks its `isActive` state [[packages/react-native/src/primitives/threadList/ThreadListNew.tsx:21-43]]().

Sources: [[apps/docs/content/docs/react-native/primitives.mdx:6-244]](), [[packages/react-native/src/primitives/thread/ThreadMessages.tsx:61-70]](), [[packages/react-native/src/primitives/threadList/ThreadListNew.tsx:21-43]]()

## Runtime and State Hooks

The React Native package leverages the framework-agnostic `AssistantRuntime` which coordinates `ThreadRuntime`, `MessageRuntime`, and `ComposerRuntime`.

### State and Action Hooks
*   **`useAuiState`**: The primary hook for accessing reactive state (Thread, Composer, Message, etc.) with selector support [[apps/docs/content/docs/react-native/hooks.mdx:8-10]]().
*   **`useAui`**: Accesses store methods for imperative actions like `aui.composer.send()` [[apps/docs/content/docs/react-native/hooks.mdx:34-45]]().
*   **`useAuiEvent`**: Subscribes to events like `thread.modelContextUpdate` without causing re-renders [[apps/docs/content/docs/react-native/hooks.mdx:51-60]]().
*   **`useLocalRuntime`**: Creates an `AssistantRuntime` with a `ChatModelAdapter` [[apps/docs/content/docs/react-native/hooks.mdx:65-72]]().
*   **`useRemoteThreadListRuntime`**: Creates an `AssistantRuntime` with a persistent thread list managed via a `RemoteThreadListAdapter` [[apps/docs/content/docs/react-native/hooks.mdx:96-107]]().

### Tool Call Rendering
React Native support includes a specialized system for rendering tool results using native components. The `defineToolkit` API allows defining tools with a `render` function that uses native `View` and `Text` components [[apps/docs/content/docs/react-native/hooks.mdx:130-154]]().

**Diagram: Native Tool Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LLM["LLM (e.g. GPT-4o)"]
        TC["ToolCall (e.g. get_weather)"]
    end

    subgraph "CodeEntitySpace (@assistant-ui/react-native)"
        DT["defineToolkit"]
        UR["useInlineRender"]
        TR["ThreadPrimitive.MessagesFlatList"]
        TC_UI["Tool Render (View/Text)"]
    end

    LLM -- "requests" --> TC
    TC -- "mapped by" --> DT
    DT -- "renders via" --> UR
    UR -- "displayed in" --> TR
    TR -- "contains" --> TC_UI
```
Sources: [[apps/docs/content/docs/react-native/hooks.mdx:130-154]](), [[apps/docs/content/docs/react-native/hooks.mdx:204-216]](), [[packages/react-native/src/primitives/thread/ThreadMessages.tsx:141-152]]()

## Custom Backend Adapters

For production apps, developers can implement custom adapters to manage thread persistence and streaming on their own servers.

| Adapter Type | Responsibility | Hook / Component |
| :--- | :--- | :--- |
| **Chat Transport** | Handles streaming communication with the backend API [[apps/docs/content/docs/react-native/index.mdx:123-133]]() | `AssistantChatTransport` |
| **Thread List** | Backend adapter for listing, creating, and archiving threads [[apps/docs/content/docs/react-native/hooks.mdx:103-106]]() | `RemoteThreadListAdapter` |
| **History** | Load and save thread message history [[apps/docs/content/docs/react-native/hooks.mdx:89-89]]() | `ThreadHistoryAdapter` |
| **Attachments** | Handle file and attachment uploads [[apps/docs/content/docs/react-native/hooks.mdx:90-90]]() | `AttachmentAdapter` |

### Auto-Scroll Logic
The `ThreadPrimitive.MessagesFlatList` implements sophisticated auto-scroll behavior. It tracks `contentHeight`, `viewportHeight`, and `scrollY` to determine if the user is at the bottom of the list, automatically scrolling when new messages arrive if `autoScroll` is enabled [[packages/react-native/src/primitives/thread/ThreadMessages.tsx:206-236]]().

Sources: [[apps/docs/content/docs/react-native/index.mdx:123-133]](), [[apps/docs/content/docs/react-native/hooks.mdx:96-107]](), [[packages/react-native/src/primitives/thread/ThreadMessages.tsx:206-236]]()

---

# Page: Terminal UI (React Ink)

# Terminal UI (React Ink)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/blog/2026-03-launch-week/index.mdx](apps/docs/content/blog/2026-03-launch-week/index.mdx)
- [apps/docs/content/docs/ink/adapters.mdx](apps/docs/content/docs/ink/adapters.mdx)
- [apps/docs/content/docs/ink/custom-backend.mdx](apps/docs/content/docs/ink/custom-backend.mdx)
- [apps/docs/content/docs/ink/primitives.mdx](apps/docs/content/docs/ink/primitives.mdx)
- [apps/docs/content/docs/utilities/heat-graph.mdx](apps/docs/content/docs/utilities/heat-graph.mdx)
- [apps/docs/content/docs/utilities/tw-shimmer.mdx](apps/docs/content/docs/utilities/tw-shimmer.mdx)
- [apps/docs/public/images/cloud-dashboard.png](apps/docs/public/images/cloud-dashboard.png)
- [packages/core/src/adapters/attachment.test.ts](packages/core/src/adapters/attachment.test.ts)
- [packages/core/src/adapters/attachment.ts](packages/core/src/adapters/attachment.ts)
- [packages/core/src/runtime/base/base-composer-runtime-core.ts](packages/core/src/runtime/base/base-composer-runtime-core.ts)
- [packages/core/src/tests/attachment-adapters.test.ts](packages/core/src/tests/attachment-adapters.test.ts)
- [packages/core/src/tests/base-composer-runtime-core-addAttachment.test.ts](packages/core/src/tests/base-composer-runtime-core-addAttachment.test.ts)
- [packages/core/src/tests/base-composer-runtime-core-send.test.ts](packages/core/src/tests/base-composer-runtime-core-send.test.ts)
- [packages/core/src/tests/base-composer-runtime-core.test.ts](packages/core/src/tests/base-composer-runtime-core.test.ts)
- [packages/core/src/types/attachment.ts](packages/core/src/types/attachment.ts)
- [packages/react-ink/README.md](packages/react-ink/README.md)
- [packages/react-ink/src/adapters/FileStorage.test.ts](packages/react-ink/src/adapters/FileStorage.test.ts)
- [packages/react-ink/src/adapters/FileStorage.ts](packages/react-ink/src/adapters/FileStorage.ts)
- [packages/react-ink/src/primitives/composer/ComposerInput.tsx](packages/react-ink/src/primitives/composer/ComposerInput.tsx)
- [packages/react-ink/src/primitives/textInput/TextInput.tsx](packages/react-ink/src/primitives/textInput/TextInput.tsx)
- [packages/react-ink/src/primitives/textInput/useTextBuffer.ts](packages/react-ink/src/primitives/textInput/useTextBuffer.ts)
- [packages/react-ink/src/tests/ComposerInput.test.tsx](packages/react-ink/src/tests/ComposerInput.test.tsx)
- [packages/react-ink/src/tests/TextInput.test.tsx](packages/react-ink/src/tests/TextInput.test.tsx)
- [packages/react-ink/src/tests/useTextBuffer.test.ts](packages/react-ink/src/tests/useTextBuffer.test.ts)

</details>



The `@assistant-ui/react-ink` package provides React bindings for [Ink](https://github.com/vadimdemedes/ink), allowing developers to build terminal-based AI chat interfaces using the same runtime and primitive patterns as the web and mobile versions of `assistant-ui`. It leverages the framework-agnostic core to enable cross-platform rendering of message threads, tool calls, and streaming content within a command-line environment [packages/react-ink/package.json:2-11]().

## Overview and Architecture

The package acts as a bridge between the `@assistant-ui/core` runtime and the Ink rendering engine. By re-exporting core types and providing specialized terminal primitives, it allows for a consistent development experience across different platforms [apps/docs/content/docs/ink/primitives.mdx:6-11]().

### System Architecture: Core to Terminal

The following diagram illustrates how the terminal-specific entities relate to the core runtime and state management.

**Terminal UI Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Terminal)"
        "CLI_Input"["User Terminal Input"]
        "CLI_Output"["Terminal Message Stream"]
    end

    subgraph "CodeEntitySpace (@assistant-ui/react-ink)"
        direction TB
        "ThreadMessages"["ThreadPrimitive.Messages [apps/docs/content/docs/ink/primitives.mdx:32]"]
        "ThreadRoot"["ThreadPrimitive.Root [apps/docs/content/docs/ink/primitives.mdx:18]"]
        "ComposerInput"["ComposerInput [packages/react-ink/src/primitives/composer/ComposerInput.tsx:15]"]
        "LoadingPrimitive"["LoadingPrimitive.Root [apps/docs/content/docs/ink/primitives.mdx:183]"]
        "TextInput"["TextInput [packages/react-ink/src/primitives/textInput/TextInput.tsx:21]"]
    end

    subgraph "CoreStoreSpace (@assistant-ui/core / @assistant-ui/store)"
        "AssistantRuntimeProvider"["AssistantRuntimeProvider [packages/react-ink/src/index.ts:103]"]
        "useAui"["useAui [packages/react-ink/src/index.ts:88]"]
        "useAuiState"["useAuiState [packages/react-ink/src/index.ts:89]"]
    end

    "CLI_Input" --> "ComposerInput"
    "ComposerInput" --> "TextInput"
    "TextInput" --> "useAui"
    "useAui" --> "AssistantRuntimeProvider"
    "AssistantRuntimeProvider" --> "ThreadRoot"
    "ThreadRoot" --> "ThreadMessages"
    "ThreadMessages" --> "useAuiState"
    "useAuiState" --> "CLI_Output"
    "CLI_Output" -.-> "LoadingPrimitive"
```
**Sources:** `[apps/docs/content/docs/ink/primitives.mdx:6-241]()`, `[packages/react-ink/src/index.ts:88-103]()`, `[packages/react-ink/src/primitives/composer/ComposerInput.tsx:15-24]()`

## Package Composition

`@assistant-ui/react-ink` provides a specialized UI layer using Ink's `Box` and `Text` components while maintaining full compatibility with the core runtime [apps/docs/content/docs/ink/primitives.mdx:6-10]().

| Package | Purpose |
| --- | --- |
| `@assistant-ui/react-ink` | Core terminal primitives, hooks, and runtime bindings for Ink [packages/react-ink/package.json:2-4](). |
| `react-ink-markdown` | Terminal markdown rendering with Shiki-powered syntax highlighting in terminal [apps/docs/content/blog/2026-03-launch-week/index.mdx:51-52](). |

**Sources:** `[packages/react-ink/package.json:2-49]()`, `[apps/docs/content/docs/ink/primitives.mdx:6-10]()`, `[apps/docs/content/blog/2026-03-launch-week/index.mdx:51-52]()`

## Terminal Primitives

The package provides primitives optimized for terminal layouts. These are organized into namespaces mirroring the `@assistant-ui/react` web package [apps/docs/content/docs/ink/primitives.mdx:8-10]().

### Thread Messages (`ThreadPrimitive.Messages`)

The `ThreadMessages` component renders the message list with automatic runtime integration [apps/docs/content/docs/ink/primitives.mdx:32-34]().

*   **Message Role Handling**: Developers can provide custom renderers based on the message role via the `components` prop [apps/docs/content/docs/ink/primitives.mdx:42-45]().
*   **Context Scoping**: Each message is wrapped in a scoped context so that `useAuiState((s) => s.message)` works inside the message component [apps/docs/content/docs/ink/primitives.mdx:32-35]().
*   **Granular Control**: Components like `ThreadPrimitive.MessageByIndex` and `ThreadPrimitive.SuggestionByIndex` allow for low-level manual orchestration of the message list [apps/docs/content/docs/ink/primitives.mdx:103-143]().

**Message Rendering Flow**
```mermaid
graph TD
    subgraph "Thread Component"
        "Thread_Root"["ThreadPrimitive.Root [apps/docs/content/docs/ink/primitives.mdx:18]"]
        "Thread_Messages"["ThreadPrimitive.Messages [apps/docs/content/docs/ink/primitives.mdx:32]"]
    end

    subgraph "Message Routing"
        "Role_Check"["useAuiState(s => s.message.role) [apps/docs/content/docs/ink/primitives.mdx:34]"]
        "User_Msg"["UserMessage Renderer"]
        "Asst_Msg"["AssistantMessage Renderer"]
    end

    subgraph "Content Components"
        "MarkdownText"["MarkdownText (Ink) [apps/docs/content/docs/ink/primitives.mdx:51]"]
        "DiffView"["DiffView [apps/docs/content/blog/2026-03-launch-week/index.mdx:52]"]
    end

    "Thread_Root" --> "Thread_Messages"
    "Thread_Messages" --> "Role_Check"
    "Role_Check" -- "user" --> "User_Msg"
    "Role_Check" -- "assistant" --> "Asst_Msg"
    "Asst_Msg" --> "MarkdownText"
    "Asst_Msg" --> "DiffView"
```
**Sources:** `[apps/docs/content/docs/ink/primitives.mdx:32-45]()`, `[apps/docs/content/blog/2026-03-launch-week/index.mdx:51-53]()`

### Composer Input (`ComposerInput`)

The `ComposerInput` component provides a terminal line editor wired to the composer runtime [packages/react-ink/src/primitives/composer/ComposerInput.tsx:15]().

*   **Text Synchronization**: It uses `useAuiState` to sync the terminal input value with the `composer.text` in the core store [packages/react-ink/src/primitives/composer/ComposerInput.tsx:24]().
*   **Submission Logic**: The `submit` function checks if the thread `isRunning` and whether the runtime supports `queue` capabilities before calling `aui.composer.send()` [packages/react-ink/src/primitives/composer/ComposerInput.tsx:26-36]().
*   **Buffer Management**: Internally utilizes `useTextBuffer` to manage cursor offsets, insertions, and deletions for a smooth CLI editing experience [packages/react-ink/src/tests/ComposerInput.test.tsx:77-127]().

### Conditional Rendering (`AuiIf`)

The `AuiIf` component is the standard for conditional rendering based on runtime state (e.g., `thread.isEmpty` or `thread.isRunning`), replacing deprecated `If` and `Empty` primitives [apps/docs/content/docs/ink/primitives.mdx:46-64]().

## Adapters and Persistence

Terminal interfaces often require local persistence to maintain state across process restarts.

### File Storage Adapter

The `createFileStorageAdapter` function returns a `RemoteThreadListAdapter` that persists threads and messages to a local directory [packages/react-ink/src/adapters/FileStorage.ts:106-116]().

*   **Implementation**: It uses a `FileStorage` class which implements `AsyncStorageLike`, performing atomic writes using unique temporary files and `rename` to prevent corruption [packages/react-ink/src/adapters/FileStorage.ts:24-61]().
*   **Path Normalization**: Handles concurrent mutations across different adapters pointing to the same directory by normalizing paths (resolving symlinks) and using a `FinalizationRegistry` to cache storage instances [packages/react-ink/src/adapters/FileStorage.ts:68-104]().
*   **Title Generation**: Supports a `TitleGenerationAdapter` to produce thread titles from message history [packages/react-ink/src/adapters/FileStorage.ts:12-16]().

**File Storage Data Flow**
```mermaid
graph LR
    subgraph "Runtime"
        "RT_List"["RemoteThreadListRuntime"]
    end

    subgraph "Storage Adapter"
        "FSA"["createFileStorageAdapter [packages/react-ink/src/adapters/FileStorage.ts:106]"]
        "FS"["FileStorage [packages/react-ink/src/adapters/FileStorage.ts:24]"]
    end

    subgraph "FileSystem"
        "JSON"["Encoded JSON Files [packages/react-ink/src/adapters/FileStorage.ts:32]"]
    end

    "RT_List" --> "FSA"
    "FSA" --> "FS"
    "FS" -- "writeFile/rename" --> "JSON"
    "JSON" -- "readFile" --> "FS"
```
**Sources:** `[packages/react-ink/src/adapters/FileStorage.ts:24-116]()`, `[packages/react-ink/src/adapters/FileStorage.test.ts:95-118]()`

## Specialized Terminal Features

### Loading and Status
Composable loading UI for active runs. `LoadingPrimitive.Root` only renders while the current thread is running [apps/docs/content/docs/ink/primitives.mdx:168-171]().
*   **Spinner**: Supports variants like `spinner`, `dots`, `pulse`, `bar`, and `bounce`. The `spinner` variant uses `ink-spinner` presets [apps/docs/content/docs/ink/primitives.mdx:193-203]().
*   **ElapsedTime**: Displays run duration using message timing metadata with local timer fallbacks [apps/docs/content/docs/ink/primitives.mdx:215-224]().

### Attachment Support
While terminal-based, the core supports `AttachmentAdapter` implementations that can handle file operations.
*   **SimpleTextAttachmentAdapter**: Reads file contents and wraps them in `<attachment>` tags for the LLM [packages/core/src/adapters/attachment.ts:86-114]().
*   **SimpleImageAttachmentAdapter**: Converts image files to base64 data URLs [packages/core/src/adapters/attachment.ts:18-45]().

**Sources:** `[apps/docs/content/docs/ink/primitives.mdx:162-224]()`, `[packages/core/src/adapters/attachment.ts:18-114]()`, `[packages/react-ink/src/primitives/composer/ComposerInput.tsx:1-50]()`

---

# Page: Vue Support (@assistant-ui/vue)

# Vue Support (@assistant-ui/vue)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/with-vue/package.json](examples/with-vue/package.json)
- [examples/with-vue/src/App.vue](examples/with-vue/src/App.vue)
- [examples/with-vue/src/Message.vue](examples/with-vue/src/Message.vue)
- [examples/with-vue/src/Root.vue](examples/with-vue/src/Root.vue)
- [examples/with-vue/src/ThreadItem.vue](examples/with-vue/src/ThreadItem.vue)
- [examples/with-vue/src/main.ts](examples/with-vue/src/main.ts)
- [examples/with-vue/src/runtime.ts](examples/with-vue/src/runtime.ts)
- [examples/with-vue/src/styles.css](examples/with-vue/src/styles.css)
- [examples/with-vue/vite.config.ts](examples/with-vue/vite.config.ts)
- [packages/ai-sdk/package.json](packages/ai-sdk/package.json)
- [packages/ai-sdk/src/__tests__/standalone.e2e.ts](packages/ai-sdk/src/__tests__/standalone.e2e.ts)
- [packages/ai-sdk/vitest.config.ts](packages/ai-sdk/vitest.config.ts)
- [packages/tap/src/__tests__/basic/use.thenable.test.ts](packages/tap/src/__tests__/basic/use.thenable.test.ts)
- [packages/tap/src/__tests__/lifecycle/createTapRoot.suspense.test.ts](packages/tap/src/__tests__/lifecycle/createTapRoot.suspense.test.ts)
- [packages/tap/src/__tests__/react-dispatcher.test.ts](packages/tap/src/__tests__/react-dispatcher.test.ts)
- [packages/tap/src/__tests__/react/react-shim.test.tsx](packages/tap/src/__tests__/react/react-shim.test.tsx)
- [packages/tap/src/__tests__/react/useTapRoot.suspense.test.tsx](packages/tap/src/__tests__/react/useTapRoot.suspense.test.tsx)
- [packages/tap/src/__tests__/strictmode/compiled-memo-identity.test.tsx](packages/tap/src/__tests__/strictmode/compiled-memo-identity.test.tsx)
- [packages/tap/src/core/context.ts](packages/tap/src/core/context.ts)
- [packages/tap/src/core/helpers/thenable.ts](packages/tap/src/core/helpers/thenable.ts)
- [packages/tap/src/core/react-dispatcher.ts](packages/tap/src/core/react-dispatcher.ts)
- [packages/tap/src/react-hooks/index.ts](packages/tap/src/react-hooks/index.ts)
- [packages/tap/src/react-hooks/use.ts](packages/tap/src/react-hooks/use.ts)
- [packages/tap/src/react-hooks/useMemoCache.ts](packages/tap/src/react-hooks/useMemoCache.ts)
- [packages/tap/src/react-shim/compiler-runtime.ts](packages/tap/src/react-shim/compiler-runtime.ts)
- [packages/tap/src/react-shim/index.ts](packages/tap/src/react-shim/index.ts)
- [packages/tap/src/react-shim/useReactEffectEvent.ts](packages/tap/src/react-shim/useReactEffectEvent.ts)
- [packages/tap/src/react-shim/useReactMemoCache.ts](packages/tap/src/react-shim/useReactMemoCache.ts)
- [packages/tap/src/standalone-shim/index.ts](packages/tap/src/standalone-shim/index.ts)
- [packages/tap/src/standalone-shim/jsx-dev-runtime.ts](packages/tap/src/standalone-shim/jsx-dev-runtime.ts)
- [packages/tap/src/standalone-shim/jsx-runtime.ts](packages/tap/src/standalone-shim/jsx-runtime.ts)
- [packages/tap/src/standalone-shim/standalone-shim.behavior.test.ts](packages/tap/src/standalone-shim/standalone-shim.behavior.test.ts)
- [packages/tap/src/standalone-shim/standalone-shim.graph.test.ts](packages/tap/src/standalone-shim/standalone-shim.graph.test.ts)
- [packages/tap/vitest.config.ts](packages/tap/vitest.config.ts)
- [packages/vue/README.md](packages/vue/README.md)
- [packages/vue/src/__tests__/primitives-actionbar.test.ts](packages/vue/src/__tests__/primitives-actionbar.test.ts)
- [packages/vue/src/__tests__/primitives-content.test.ts](packages/vue/src/__tests__/primitives-content.test.ts)
- [packages/vue/src/__tests__/primitives-threadlist.test.ts](packages/vue/src/__tests__/primitives-threadlist.test.ts)
- [packages/vue/src/index.ts](packages/vue/src/index.ts)
- [packages/vue/src/primitives/MessagePrimitiveParts.ts](packages/vue/src/primitives/MessagePrimitiveParts.ts)
- [packages/vue/src/primitives/ThreadPrimitiveViewport.ts](packages/vue/src/primitives/ThreadPrimitiveViewport.ts)
- [packages/vue/src/primitives/actionBar.ts](packages/vue/src/primitives/actionBar.ts)
- [packages/vue/src/primitives/branchPicker.ts](packages/vue/src/primitives/branchPicker.ts)
- [packages/x-buildutils/src/index.ts](packages/x-buildutils/src/index.ts)

</details>



The `@assistant-ui/vue` package provides Vue bindings for the `assistant-ui` ecosystem, bridging the framework-neutral `@assistant-ui/store` layer into Vue applications. It offers a set of headless primitives and composables for building highly customizable AI chat interfaces while leveraging the same runtime architecture as the React implementation.

> [!IMPORTANT]
> This package is currently in preview/private and is intended for early adopters and repository development [packages/vue/README.md:3]().

## Architecture and Integration

The Vue bridge connects to the framework-agnostic store layer. Because the core runtime logic (`@assistant-ui/tap`) is headless, it can run without React. However, much of the shared runtime code assumes a React-like environment. To resolve this, `@assistant-ui/vue` utilizes a **standalone-shim** provided by `@assistant-ui/tap` [packages/vue/README.md:7-8]().

### Standalone Shim Configuration

The `standalone-shim` routes standard React hooks (like `useState`, `useEffect`, `useMemo`) to their `tap` counterparts when executed inside a `createTapRoot` [packages/tap/src/standalone-shim/index.ts:3-21](). The shim also provides unrenderable but loadable versions of React-specific APIs like `Fragment`, `Suspense`, and `forwardRef` to ensure that modules importing from `react` do not crash during the loading phase in a Vue environment [packages/tap/src/standalone-shim/index.ts:93-104]().

To use `@assistant-ui/vue` in a Vite environment, you must alias `react` to the standalone shim in your bundler configuration so that shared packages like `@assistant-ui/store` can resolve their React dependencies without the actual React library installed [packages/vue/README.md:9-19]().

```ts
// vite.config.ts
export default defineConfig({
  resolve: {
    alias: {
      "react/compiler-runtime": "@assistant-ui/tap/standalone-shim/compiler-runtime",
      react: "@assistant-ui/tap/standalone-shim",
    },
  },
});
```
*Source: [packages/vue/README.md:9-19]()*

### Data Flow Diagram

The following diagram illustrates how Vue components interact with the framework-neutral store via the Vue Bridge.

**Vue Bridge Data Flow**
```mermaid
graph TD
    subgraph "Vue Application Space"
        A["Vue Component"] -- "useAuiState()" --> B["Computed Ref"]
        A -- "useAui()" --> C["AssistantClient Facade"]
        D["AuiProvider"] -- "provide()" --> A
    end

    subgraph "assistant-ui Store Layer (@assistant-ui/store)"
        E["AssistantClient"] -- "getState()" --> B
        C -- "Dispatch Action" --> E
        E -- "Subscribe" --> B
        H["createAssistantClient"] -- "mounts" --> E
    end

    subgraph "Runtime Layer (@assistant-ui/tap)"
        F["RuntimeAdapter"] -- "Sync State" --> E
        E -- "Trigger Effects" --> F
        I["createTapRoot"] -- "hosts" --> H
        J["standalone-shim"] -- "redirects hooks" --> I
    end

    subgraph "External AI Backend"
        G["AI SDK / LangGraph / Custom"] <--> F
    end
```
*Sources: [packages/vue/README.md:5-7](), [packages/vue/src/index.ts:43-55](), [packages/tap/src/standalone-shim/index.ts:3-21]()*

## Core Composables

The package exports primary composables to interact with the assistant state and actions:

| Composable | Purpose |
| :--- | :--- |
| `useAui()` | Returns a stable client facade whose scope accessors (e.g., `aui.thread.send()`) always resolve to the provider's current client [packages/vue/README.md:55](). |
| `useAuiState(selector)` | Returns a computed ref that updates when the selected slice of the `AssistantState` changes (checked via `Object.is`) [packages/vue/README.md:55](). |
| `useAuiEvent(eventName, callback)` | Subscribes to assistant events (like `thread.runStart`) for the lifetime of the current Vue effect scope [packages/vue/README.md:55](). |

*Sources: [packages/vue/src/index.ts:3-5](), [packages/vue/README.md:44-55]()*

## Primitives System

`@assistant-ui/vue` provides headless primitives that mirror the React primitives, allowing developers to build custom UIs by composing these components.

### Thread Primitives
*   `ThreadPrimitiveMessages`: Renders its default slot once per thread message. It automatically scopes each instance through a `MessageByIndexProvider` [packages/vue/README.md:61]().
*   `ThreadPrimitiveViewport`: A scroll container that manages auto-scroll behavior, pinning to the bottom during message generation [packages/vue/src/primitives/ThreadPrimitiveViewport.ts:33-52]().
*   `ThreadPrimitiveScrollToBottom`: A button that appears when the user scrolls up and allows jumping back to the bottom [packages/vue/README.md:64]().
*   `ThreadPrimitiveSuggestions`: Renders the default slot once per configured suggestion, scoped through `SuggestionByIndexProvider` [packages/vue/README.md:68]().

### Composer Primitives
*   `ComposerPrimitiveInput`: A textarea bound to the composer state. It handles `Enter` for submission and `Shift+Enter` for newlines [packages/vue/README.md:62]().
*   `ComposerPrimitiveSend` / `ComposerPrimitiveCancel`: Buttons wired to the composer's send and cancel actions with appropriate disabled semantics [packages/vue/README.md:63]().

### Message and Part Primitives
*   `MessagePrimitiveParts`: Renders the current message's content parts. It allows overriding specific part types (e.g., `tool-call`) via named slots [packages/vue/src/index.ts:12]().
*   `BranchPickerPrimitive*`: Components for navigating through message branches (`Previous`, `Next`, `Number`, `Count`) [packages/vue/src/index.ts:16-21]().
*   `ActionBarPrimitive*`: Standard message actions like `Edit`, `Reload`, and `Copy` [packages/vue/src/index.ts:22-26]().

### Entity Mapping: Primitives to Store

This diagram bridges the Vue component entities to the underlying `AssistantClient` domains.

**Code Entity Mapping: Primitives to Domains**
```mermaid
graph LR
    subgraph "Vue Primitives (@assistant-ui/vue)"
        TPM["ThreadPrimitiveMessages"]
        CPI["ComposerPrimitiveInput"]
        MPP["MessagePrimitiveParts"]
        TLI["ThreadListPrimitiveItems"]
        TPV["ThreadPrimitiveViewport"]
    end

    subgraph "Store Domains (@assistant-ui/store)"
        TD["thread domain"]
        CD["composer domain"]
        MD["message domain"]
        TLD["threads (list) domain"]
        SD["state domain"]
    end

    TPM -- "reads s.thread.messages" --> TD
    CPI -- "calls aui.composer.send()" --> CD
    MPP -- "reads s.message.content" --> MD
    TLI -- "reads s.threads.items" --> TLD
    TPV -- "listens to thread.runStart" --> SD
```
*Sources: [packages/vue/src/primitives/ThreadPrimitiveViewport.ts:170-173](), [packages/vue/README.md:51-69](), [packages/vue/src/index.ts:7-40]()*

## Implementation Details

### Scoping and Providers
The library uses a "Provider" pattern to inject context down the component tree.
*   `AuiProvider`: The root provider that initializes the `AssistantClient` using an `AuiConfig` [packages/vue/src/index.ts:1]().
*   `MessageByIndexProvider`: Scopes a subtree to a specific message by index [packages/vue/src/index.ts:7]().
*   `PartByIndexProvider`: Scopes a subtree to a specific message part [packages/vue/src/index.ts:8]().
*   `SuggestionByIndexProvider`: Scopes a subtree to a specific suggestion [packages/vue/src/index.ts:28]().
*   `ThreadListItemByIndexProvider`: Scopes a subtree to a specific thread in the thread list [packages/vue/src/index.ts:35]().

### Viewport Management
The `ThreadPrimitiveViewport` implements complex scroll logic [packages/vue/src/primitives/ThreadPrimitiveViewport.ts:22-32]():
1.  **Auto-scroll**: Follows content growth if the user is at the bottom (`isAtBottom.value`) [packages/vue/src/primitives/ThreadPrimitiveViewport.ts:124-126]().
2.  **Run Start**: Schedules a scroll to bottom when a new run begins via `useAuiEvent("thread.runStart", ...)` [packages/vue/src/primitives/ThreadPrimitiveViewport.ts:170-173]().
3.  **User Intent**: Unpins from the bottom if the user manually scrolls up, detected by `isUserScrollUp` [packages/vue/src/primitives/ThreadPrimitiveViewport.ts:94-102]().
4.  **Content Observation**: Uses `observeContentResize` to trigger scroll updates when the message list grows [packages/vue/src/primitives/ThreadPrimitiveViewport.ts:146]().

### Example: Basic Thread Implementation

```vue
<script setup lang="ts">
import { 
  AuiProvider, 
  AuiConfig,
  ThreadPrimitiveMessages,
  ComposerPrimitiveInput,
  ComposerPrimitiveSend 
} from "@assistant-ui/vue";
import { RuntimeAdapter } from "@assistant-ui/core/store";
import { myRuntime } from "./runtime";

const config = AuiConfig({
  thread: RuntimeAdapter(myRuntime)
});
</script>

<template>
  <AuiProvider :config="config">
    <ThreadPrimitiveMessages>
      <!-- Scoped by MessageByIndexProvider internally -->
      <MyMessage />
    </ThreadPrimitiveMessages>
    
    <ComposerPrimitiveInput placeholder="Type a message..." />
    <ComposerPrimitiveSend>Send</ComposerPrimitiveSend>
  </AuiProvider>
</template>
```
*Sources: [packages/vue/README.md:23-39](), [examples/with-vue/src/App.vue:82-97]()*

## Build Infrastructure

The `x-buildutils` package handles the complex aliasing required to make the Vue bridge work. It identifies packages that depend on `@assistant-ui/tap` but not on `react` as "reactless" [packages/x-buildutils/src/index.ts:21-29](). For these packages, it automatically remaps `react` imports to `@assistant-ui/tap/standalone-shim` during the build process [packages/x-buildutils/src/index.ts:30-52]().

## Examples and Reference
*   **with-vue**: A complete Vite setup demonstrating a local runtime with Tailwind CSS styling [examples/with-vue/src/App.vue:1-112]().
*   **with-nuxt**: Demonstrates streaming AI responses from a Nitro server route using the Vue bridge [packages/vue/README.md:95]().
*   **AuiIf**: A utility component that renders its slot conditionally based on a state selector [packages/vue/src/index.ts:2]().

Sources:
- `packages/vue/README.md`
- `packages/vue/src/index.ts`
- `packages/vue/src/primitives/ThreadPrimitiveViewport.ts`
- `packages/tap/src/standalone-shim/index.ts`
- `packages/x-buildutils/src/index.ts`
- `examples/with-vue/src/App.vue`

---

# Page: Svelte Support (@assistant-ui/svelte)

# Svelte Support (@assistant-ui/svelte)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/with-svelte/package.json](examples/with-svelte/package.json)
- [examples/with-svelte/src/App.svelte](examples/with-svelte/src/App.svelte)
- [examples/with-svelte/src/Message.svelte](examples/with-svelte/src/Message.svelte)
- [examples/with-sveltekit/src/lib/Message.svelte](examples/with-sveltekit/src/lib/Message.svelte)
- [examples/with-sveltekit/src/lib/ToolPart.svelte](examples/with-sveltekit/src/lib/ToolPart.svelte)
- [packages/ai-sdk/package.json](packages/ai-sdk/package.json)
- [packages/ai-sdk/src/__tests__/standalone.e2e.ts](packages/ai-sdk/src/__tests__/standalone.e2e.ts)
- [packages/ai-sdk/vitest.config.ts](packages/ai-sdk/vitest.config.ts)
- [packages/store/src/utils/viewport-scroll.test.ts](packages/store/src/utils/viewport-scroll.test.ts)
- [packages/store/src/utils/viewport-scroll.ts](packages/store/src/utils/viewport-scroll.ts)
- [packages/svelte/package.json](packages/svelte/package.json)
- [packages/svelte/src/__tests__/clients.ts](packages/svelte/src/__tests__/clients.ts)
- [packages/svelte/src/__tests__/fixtures/SpreadProbe.svelte](packages/svelte/src/__tests__/fixtures/SpreadProbe.svelte)
- [packages/svelte/src/__tests__/primitives-actionbar.test.ts](packages/svelte/src/__tests__/primitives-actionbar.test.ts)
- [packages/svelte/src/__tests__/primitives-composer.test.ts](packages/svelte/src/__tests__/primitives-composer.test.ts)
- [packages/svelte/src/__tests__/primitives-messages.test.ts](packages/svelte/src/__tests__/primitives-messages.test.ts)
- [packages/svelte/src/__tests__/primitives-parts.test.ts](packages/svelte/src/__tests__/primitives-parts.test.ts)
- [packages/svelte/src/__tests__/primitives-viewport.test.ts](packages/svelte/src/__tests__/primitives-viewport.test.ts)
- [packages/svelte/src/context.ts](packages/svelte/src/context.ts)
- [packages/svelte/src/index.ts](packages/svelte/src/index.ts)
- [packages/svelte/src/primitives/actionBar.ts](packages/svelte/src/primitives/actionBar.ts)
- [packages/svelte/src/primitives/branchPicker.ts](packages/svelte/src/primitives/branchPicker.ts)
- [packages/svelte/src/primitives/composer.ts](packages/svelte/src/primitives/composer.ts)
- [packages/svelte/src/primitives/messageParts.ts](packages/svelte/src/primitives/messageParts.ts)
- [packages/svelte/src/primitives/observedItem.ts](packages/svelte/src/primitives/observedItem.ts)
- [packages/svelte/src/primitives/threadList.ts](packages/svelte/src/primitives/threadList.ts)
- [packages/svelte/src/primitives/threadMessages.ts](packages/svelte/src/primitives/threadMessages.ts)
- [packages/svelte/src/primitives/threadViewport.ts](packages/svelte/src/primitives/threadViewport.ts)
- [packages/svelte/src/useAuiState.ts](packages/svelte/src/useAuiState.ts)
- [packages/tap/src/__tests__/basic/use.thenable.test.ts](packages/tap/src/__tests__/basic/use.thenable.test.ts)
- [packages/tap/src/__tests__/lifecycle/createTapRoot.suspense.test.ts](packages/tap/src/__tests__/lifecycle/createTapRoot.suspense.test.ts)
- [packages/tap/src/__tests__/react-dispatcher.test.ts](packages/tap/src/__tests__/react-dispatcher.test.ts)
- [packages/tap/src/__tests__/react/react-shim.test.tsx](packages/tap/src/__tests__/react/react-shim.test.tsx)
- [packages/tap/src/__tests__/react/useTapRoot.suspense.test.tsx](packages/tap/src/__tests__/react/useTapRoot.suspense.test.tsx)
- [packages/tap/src/__tests__/strictmode/compiled-memo-identity.test.tsx](packages/tap/src/__tests__/strictmode/compiled-memo-identity.test.tsx)
- [packages/tap/src/core/context.ts](packages/tap/src/core/context.ts)
- [packages/tap/src/core/helpers/thenable.ts](packages/tap/src/core/helpers/thenable.ts)
- [packages/tap/src/core/react-dispatcher.ts](packages/tap/src/core/react-dispatcher.ts)
- [packages/tap/src/react-hooks/index.ts](packages/tap/src/react-hooks/index.ts)
- [packages/tap/src/react-hooks/use.ts](packages/tap/src/react-hooks/use.ts)
- [packages/tap/src/react-hooks/useMemoCache.ts](packages/tap/src/react-hooks/useMemoCache.ts)
- [packages/tap/src/react-shim/compiler-runtime.ts](packages/tap/src/react-shim/compiler-runtime.ts)
- [packages/tap/src/react-shim/index.ts](packages/tap/src/react-shim/index.ts)
- [packages/tap/src/react-shim/useReactEffectEvent.ts](packages/tap/src/react-shim/useReactEffectEvent.ts)
- [packages/tap/src/react-shim/useReactMemoCache.ts](packages/tap/src/react-shim/useReactMemoCache.ts)
- [packages/tap/src/standalone-shim/index.ts](packages/tap/src/standalone-shim/index.ts)
- [packages/tap/src/standalone-shim/jsx-dev-runtime.ts](packages/tap/src/standalone-shim/jsx-dev-runtime.ts)
- [packages/tap/src/standalone-shim/jsx-runtime.ts](packages/tap/src/standalone-shim/jsx-runtime.ts)
- [packages/tap/src/standalone-shim/standalone-shim.behavior.test.ts](packages/tap/src/standalone-shim/standalone-shim.behavior.test.ts)
- [packages/tap/src/standalone-shim/standalone-shim.graph.test.ts](packages/tap/src/standalone-shim/standalone-shim.graph.test.ts)
- [packages/tap/vitest.config.ts](packages/tap/vitest.config.ts)
- [packages/x-buildutils/src/index.ts](packages/x-buildutils/src/index.ts)

</details>



The `@assistant-ui/svelte` package provides Svelte bindings for the `assistant-ui` ecosystem. It allows developers to build high-performance AI chat interfaces using Svelte's reactive primitives while leveraging the framework-agnostic core logic and state management layers.

## Overview and Architecture

The Svelte bridge connects Svelte components to the `@assistant-ui/store` layer. It uses a "headless" primitive approach where the library provides data, state, and event handlers, while the developer remains in full control of the DOM structure and styling [packages/svelte/src/index.ts:7-33]().

### The Svelte Bridge Pattern

The integration relies on three main pillars:
1.  **Context Management**: `provideAui` and `getAuiContext` manage the `AssistantClient` instance within the Svelte component tree [packages/svelte/src/context.ts:1-25](), [packages/svelte/src/provideAui.ts:1-10]().
2.  **Reactivity Bridge**: `useAuiState` converts the internal store state into Svelte-native reactive objects using a `.current` property for access [packages/svelte/src/useAuiState.ts:1-20]().
3.  **Scoped Primitives**: Specialized builders (e.g., `threadMessages`, `composerInput`) that provide pre-bound props and state for specific UI parts [packages/svelte/src/index.ts:7-33]().

### Framework-Agnostic Core via Tap Standalone Shim

To run without a React dependency, `@assistant-ui/svelte` utilizes the `@assistant-ui/tap/standalone-shim`. This shim allows the `tap` framework (which powers the store layer) to operate in a non-React environment by routing React-like hook calls (`useState`, `useEffect`, etc.) to a framework-neutral implementation [packages/tap/src/standalone-shim/index.ts:3-28]().

#### Data Flow: Core to Svelte UI

```mermaid
graph TD
    subgraph "Code Entity Space"
        RuntimeAdapter["RuntimeAdapter (Core)"]
        Store["@assistant-ui/store"]
        TapShim["@assistant-ui/tap/standalone-shim"]
        SvelteBridge["@assistant-ui/svelte"]
        SvelteApp["Svelte Component (App.svelte)"]
    end

    RuntimeAdapter -->|Updates| Store
    Store -->|Reactive State| TapShim
    TapShim -->|Hooks Bridge| SvelteBridge
    SvelteBridge -->|useAuiState / Primitives| SvelteApp
    SvelteApp -->|Action (e.g., onclick)| SvelteBridge
    SvelteBridge -->|Methods| Store
    Store -->|Triggers| RuntimeAdapter
```
**Sources:** [packages/svelte/src/index.ts:1-48](), [packages/tap/src/standalone-shim/index.ts:3-28](), [packages/svelte/src/useAuiState.ts:1-10]()

---

## Core Composables

### `provideAui`
Initializes the `AssistantClient` and provides it to the Svelte context. This is typically called in the root component of the chat interface [packages/svelte/src/provideAui.ts:1-10]().

### `useAuiState`
A Svelte-native hook to subscribe to the assistant's state. It returns a reactive object where the `.current` property holds the latest state value [packages/svelte/src/useAuiState.ts:1-20]().
*   **Usage:** `const isRunning = useAuiState((s) => s.thread.isRunning);` [examples/with-svelte/src/App.svelte:24-24]()

### `useAui`
Accesses the `AssistantClient` methods directly for imperative actions [packages/svelte/src/useAui.ts:1-10]().

---

## Component Primitives

The package exports several "builders" that return state and props to be spread onto Svelte elements.

### Thread and Message Primitives

| Builder | Purpose | Key Exports |
| :--- | :--- | :--- |
| `threadMessages` | Manages the list of messages in a thread. | `items`, `item(index)` |
| `messageParts` | Handles individual parts (text, tool-calls) of a message. | `items`, `item(index)` |
| `threadViewport` | Manages the scrollable area of the chat. | `attach` (action) |
| `threadScrollToBottom` | Provides props for a "Scroll to Bottom" button. | `props` |
| `threadList` | Manages the list of available chat threads. | `ids`, `item(index)` |

**Sources:** [packages/svelte/src/primitives/threadMessages.ts:91-109](), [packages/svelte/src/primitives/threadViewport.ts:1-20](), [packages/svelte/src/primitives/threadList.ts:29-33](), [packages/svelte/src/index.ts:22-33]()

### Composer Primitives

These primitives power the user input area:
*   `composerInput`: Provides `props` (value, oninput, onkeydown) for a `<textarea>` or `<input>` [packages/svelte/src/primitives/composer.ts:1-15]().
*   `composerSend`: Provides `props` for the send button, including `onclick` and `disabled` state [packages/svelte/src/primitives/composer.ts:20-30]().
*   `composerCancel`: Provides `props` to stop an in-progress generation [packages/svelte/src/primitives/composer.ts:35-40]().

---

## Implementation Detail: Message Index Scoping

Svelte support uses a per-index scoping pattern for lists. The `threadMessages` builder provides a `MessageItem` for each index, which scopes `useAuiState` to that specific message via `Derived` queries [packages/svelte/src/primitives/threadMessages.ts:33-69]().

```mermaid
sequenceDiagram
    participant C as App.svelte
    participant B as threadMessages()
    participant I as MessageItem
    participant S as useAuiState

    C->>B: Call threadMessages()
    B-->>C: Returns { items, item(index) }
    C->>C: {#each messages.items as _, index}
    C->>B: item(index)
    B->>I: createObservedItem(context, index)
    I-->>C: Returns scoped item (MessageItem)
    C->>S: useAuiState(s => s.message.role, { item })
    S-->>C: Returns reactive role
```
**Sources:** [packages/svelte/src/primitives/threadMessages.ts:33-69](), [packages/svelte/src/primitives/observedItem.ts:1-15]()

---

## Standalone Shim Alias Pattern

The build system for Svelte packages uses `aui-build` which internally uses `tsdown` to remap React imports to the `standalone-shim` if the package depends on `@assistant-ui/tap` but not `react` [packages/x-buildutils/src/index.ts:21-32]().

### Build-Time Mapping
The `x-buildutils` package handles the aliasing of `react` to `@assistant-ui/tap/standalone-shim` during the build process for reactless packages [packages/x-buildutils/src/index.ts:45-50](). This ensures that code originally written for React hooks can run in Svelte environments without a React runtime.

### Standalone Shim Behavior
The `standalone-shim` provides `useState`, `useEffect`, and other hooks that throw an error if called outside a `createTapRoot` [packages/tap/src/standalone-shim/index.ts:24-31](). Inside a tap resource, they route to the framework-neutral `tap` implementation [packages/tap/src/standalone-shim/index.ts:30-76]().

**Sources:** [packages/x-buildutils/src/index.ts:17-32](), [packages/tap/src/standalone-shim/index.ts:1-90](), [packages/tap/src/standalone-shim/standalone-shim.behavior.test.ts:1-85]()

---

## Example Usage

In a Svelte component (`App.svelte`), primitives are initialized during component setup and their `props` or `state` are used in the template.

```svelte
<script lang="ts">
  import { 
    threadMessages, 
    composerInput, 
    composerSend, 
    useAuiState 
  } from "@assistant-ui/svelte";

  const messages = threadMessages();
  const input = composerInput();
  const send = composerSend();
  const isRunning = useAuiState((s) => s.thread.isRunning);
</script>

<div class="chat-container">
  {#each messages.items as message, index}
    <div class="message">
      {message.role}: {message.content[0].text}
    </div>
  {/each}

  <textarea {...input.props} />
  <button {...send.props} disabled={isRunning.current}>
    Send
  </button>
</div>
```
**Sources:** [examples/with-svelte/src/App.svelte:1-33](), [examples/with-svelte/src/App.svelte:90-115]()

---

# Page: Python Backend Libraries

# Python Backend Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/assistant-stream/src/core/serialization/PlainText.test.ts](packages/assistant-stream/src/core/serialization/PlainText.test.ts)
- [packages/assistant-stream/src/core/serialization/PlainText.ts](packages/assistant-stream/src/core/serialization/PlainText.ts)
- [python/assistant-stream/pyproject.toml](python/assistant-stream/pyproject.toml)
- [python/assistant-stream/src/assistant_stream/assistant_stream_chunk.py](python/assistant-stream/src/assistant_stream/assistant_stream_chunk.py)
- [python/assistant-stream/src/assistant_stream/create_run.py](python/assistant-stream/src/assistant_stream/create_run.py)
- [python/assistant-stream/src/assistant_stream/modules/tool_call.py](python/assistant-stream/src/assistant_stream/modules/tool_call.py)
- [python/assistant-stream/src/assistant_stream/serialization/assistant_stream_response.py](python/assistant-stream/src/assistant_stream/serialization/assistant_stream_response.py)
- [python/assistant-stream/src/assistant_stream/serialization/assistant_transport.py](python/assistant-stream/src/assistant_stream/serialization/assistant_transport.py)
- [python/assistant-stream/src/assistant_stream/serialization/data_stream.py](python/assistant-stream/src/assistant_stream/serialization/data_stream.py)
- [python/assistant-stream/src/assistant_stream/serialization/heartbeat.py](python/assistant-stream/src/assistant_stream/serialization/heartbeat.py)
- [python/assistant-stream/src/assistant_stream/serialization/openai_stream.py](python/assistant-stream/src/assistant_stream/serialization/openai_stream.py)
- [python/assistant-stream/src/assistant_stream/serialization/stream_encoder.py](python/assistant-stream/src/assistant_stream/serialization/stream_encoder.py)
- [python/assistant-stream/tests/test_assistant_transport.py](python/assistant-stream/tests/test_assistant_transport.py)
- [python/assistant-stream/tests/test_data_stream.py](python/assistant-stream/tests/test_data_stream.py)
- [python/assistant-stream/tests/test_heartbeat.py](python/assistant-stream/tests/test_heartbeat.py)
- [python/assistant-stream/uv.lock](python/assistant-stream/uv.lock)
- [python/assistant-transport-backend-langgraph/uv.lock](python/assistant-transport-backend-langgraph/uv.lock)
- [python/assistant-transport-backend/uv.lock](python/assistant-transport-backend/uv.lock)

</details>



The `assistant-ui` ecosystem provides a set of Python libraries designed to bridge the gap between Python-based AI agents (e.g., LangGraph, custom FastAPI backends) and the React frontend components. These libraries implement the **Assistant Transport** protocol, enabling real-time state streaming, tool call management, and seamless integration with the `assistant-stream` protocol.

## 1. assistant-stream (Python)

The `assistant-stream` Python package is the core library for generating streaming responses that the `assistant-ui` frontend can consume. It provides the `RunController` for managing stream state and the `create_run` utility for wrapping agent execution.

### Key Classes and Functions

| Entity | Role |
| :--- | :--- |
| `RunController` | The primary interface for backends to push updates (text, tools, state) to the stream. [python/assistant-stream/src/assistant_stream/create_run.py:42-42]() |
| `create_run` | An asynchronous generator that initializes a `RunController` and executes a callback to produce a stream of chunks. [python/assistant-stream/src/assistant_stream/create_run.py:221-225]() |
| `AssistantStreamResponse` | A base class for stream responses, extended by protocol-specific encoders. [python/assistant-stream/src/assistant_stream/serialization/assistant_stream_response.py:7-7]() |
| `StateManager` | Internal class used by `RunController` to track state changes and generate `UpdateStateChunk` operations. [python/assistant-stream/src/assistant_stream/state_manager.py:11-18]() |

### Data Flow: Backend to Frontend
The following diagram illustrates how a Python backend uses `create_run` and `RunController` to communicate with the React frontend via the `DataStreamEncoder`.

**Python Streaming Lifecycle**
```mermaid
sequenceDiagram
    participant FE as "@assistant-ui/react"
    participant BE as "FastAPI / Python BE"
    participant RC as "RunController"
    participant SE as "DataStreamEncoder"

    FE->>BE: "POST /api/chat (messages, state)"
    BE->>BE: "create_run(callback, state=request.state)"
    activate BE
    BE->>RC: "callback(controller)"
    RC->>RC: "append_text('Hello')"
    RC->>SE: "encode_chunk(TextDeltaChunk)"
    SE-->>BE: "yield '0:\"Hello\"\n'"
    BE->>FE: "HTTP Stream Response"
    deactivate BE
```
Sources: [python/assistant-stream/src/assistant_stream/create_run.py:221-225](), [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:30-31](), [python/assistant-stream/src/assistant_stream/create_run.py:64-67]()

---

## 2. RunController Implementation

The `RunController` is responsible for accumulating deltas and managing the lifecycle of a single "run" (a turn in the conversation).

### Core Methods
- `append_text(text_delta)`: Sends a text fragment to the UI. [python/assistant-stream/src/assistant_stream/create_run.py:64-67]()
- `append_reasoning(reasoning_delta)`: Appends a reasoning delta (chain-of-thought) to the stream. [python/assistant-stream/src/assistant_stream/create_run.py:80-83]()
- `add_tool_call(tool_name, ...)`: Initiates a tool call, returning a `ToolCallController` for streaming arguments. [python/assistant-stream/src/assistant_stream/create_run.py:95-106]()
- `add_tool_result(tool_call_id, result)`: Sends the output of a tool execution back to the frontend. [python/assistant-stream/src/assistant_stream/create_run.py:108-114]()
- `state`: A proxy property that allows direct manipulation of the agent's state via `StateManager`. [python/assistant-stream/src/assistant_stream/create_run.py:198-208]()
- `add_source(id, url, title)`: Adds a source/citation to the stream. [python/assistant-stream/src/assistant_stream/create_run.py:136-144]()
- `add_data(data)`: Sends structured data to the stream. [python/assistant-stream/src/assistant_stream/create_run.py:126-129]()
- `add_error(error)`: Emits an error chunk. [python/assistant-stream/src/assistant_stream/create_run.py:131-134]()

### Cancellation Support
The library supports cooperative cancellation via `ReadOnlyCancellationSignal`. If a user cancels the request in the UI, the backend can detect this via `controller.is_cancelled` or by awaiting `controller.cancelled_signal.wait()`. [python/assistant-stream/src/assistant_stream/create_run.py:29-39](), [python/assistant-stream/src/assistant_stream/create_run.py:51-51]()

Sources: [python/assistant-stream/src/assistant_stream/create_run.py:42-219]()

---

## 3. Streaming Protocol (Python)

The Python implementation mirrors the TypeScript protocol, ensuring that chunks are correctly typed and serialized for the frontend.

### Chunk Types and Encodings
The `DataStreamEncoder` maps Python dataclasses defined in `assistant_stream_chunk.py` to specific protocol prefixes.

| Chunk Class | Protocol Prefix | Description |
| :--- | :--- | :--- |
| `TextDeltaChunk` | `0:` or `aui-text-delta:` | Incremental text content. [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:32-36]() |
| `ReasoningDeltaChunk` | `g:` or `aui-reasoning-delta:` | Chain-of-thought tokens. [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:47-51]() |
| `ToolCallBeginChunk` | `b:` | Signals the start of a tool invocation. [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:52-56]() |
| `ToolCallDeltaChunk` | `c:` | Incremental updates to tool arguments. [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:57-58]() |
| `ToolResultChunk` | `a:` | The final result of a tool execution. [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:61-67]() |
| `UpdateStateChunk` | `aui-state:` | Operations to update the client-side state. [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:83-84]() |
| `SourceChunk` | `h:` | Citations or external links. [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:72-82]() |

**Code Entity Mapping: Python Chunks to Wire Format**
```mermaid
graph TD
    subgraph "Python Code Space (assistant_stream_chunk.py)"
        TDC["TextDeltaChunk"]
        RDC["ReasoningDeltaChunk"]
        TRC["ToolResultChunk"]
        USC["UpdateStateChunk"]
        SCC["SourceChunk"]
        DC["DataChunk"]
    end

    subgraph "Wire Protocol (DataStreamEncoder.encode_chunk)"
        P0["'0:' (Text)"]
        PG["'g:' (Reasoning)"]
        PA["'a:' (Tool Result)"]
        PS["'aui-state:' (State Update)"]
        PH["'h:' (Source)"]
        P2["'2:' (Data)"]
    end

    TDC -->|serialize| P0
    RDC -->|serialize| PG
    TRC -->|serialize| PA
    USC -->|serialize| PS
    SCC -->|serialize| PH
    DC -->|serialize| P2
```
Sources: [python/assistant-stream/src/assistant_stream/assistant_stream_chunk.py:7-148](), [python/assistant-stream/src/assistant_stream/serialization/data_stream.py:30-102]()

---

## 4. State Management via StateProxy

The `StateProxy` class allows Python developers to interact with the frontend state using standard dictionary and list syntax. It tracks the path of modification and generates `ObjectStreamOperation` chunks.

### Implementation Details
- `__getitem__`: Navigates the state tree, returning a new `StateProxy` for collections or the primitive value directly. [python/assistant-stream/src/assistant_stream/state_proxy.py:12]()
- `__setitem__`: Triggers a `"set"` operation at the specified path. It also detects string extensions to emit `"append-text"` deltas. [python/assistant-stream/src/assistant_stream/state_proxy.py:12]()
- `__iadd__`: Supports `+=` for string concatenation (via `"append-text"`) and list extension. [python/assistant-stream/src/assistant_stream/state_proxy.py:12]()

Sources: [python/assistant-stream/src/assistant_stream/state_proxy.py:9-12](), [python/assistant-stream/src/assistant_stream/state_manager.py:11-64]()

---

## 5. Tool Call Streaming

Tool calls are managed via `ToolCallController`, which handles the lifecycle from initiation to result submission.

### Lifecycle Methods
- `append_args_text(delta)`: Streams JSON arguments incrementally. [python/assistant-stream/src/assistant_stream/modules/tool_call.py:36-42]()
- `set_response(result, artifact, is_error)`: Finalizes the tool call with a result and optional artifact for the UI. [python/assistant-stream/src/assistant_stream/modules/tool_call.py:59-71]()
- `close()`: Terminates the internal tool stream and sends `ToolCallArgsTextFinishChunk`. [python/assistant-stream/src/assistant_stream/modules/tool_call.py:73-83]()

Sources: [python/assistant-stream/src/assistant_stream/modules/tool_call.py:21-83]()

---

## 6. Assistant Transport Serialization

The `AssistantTransportEncoder` implements the canonical wire shape for the `assistant-transport` protocol. It uses a `_Canonicalizer` to translate flat chunks into framed content parts (e.g., `part-start`, `part-finish`) required by the TypeScript `AssistantMessageAccumulator`.

### Canonicalization Logic
- **Content Framing**: Content parts are framed by `part-start` and `part-finish` at allocated `path` indices. [python/assistant-stream/src/assistant_stream/serialization/assistant_transport.py:42-50]()
- **Delta Routing**: Text and reasoning deltas flow as `text-delta` into the currently open part. [python/assistant-stream/src/assistant_stream/serialization/assistant_transport.py:97-117]()
- **Tool Call Mapping**: Tool calls open a `tool-call` part and close with a `result` chunk followed by `tool-call-args-text-finish` and `part-finish`. [python/assistant-stream/src/assistant_stream/serialization/assistant_transport.py:119-158]()

Sources: [python/assistant-stream/src/assistant_stream/serialization/assistant_transport.py:41-197](), [python/assistant-stream/tests/test_assistant_transport.py:173-184]()

---

## 7. LangGraph Integration

The `assistant-stream` package includes optional LangGraph support to simplify folding LangGraph's native streaming events into the `assistant-ui` state.

### LangGraph Backend
The `assistant-transport-backend-langgraph` package provides specialized integration. It facilitates Human-In-The-Loop (HITL) workflows and checkpointing. Dependencies include `langchain-core` for message handling. [python/assistant-stream/pyproject.toml:24-24]()

Sources: [python/assistant-stream/pyproject.toml:24-24](), [python/assistant-transport-backend-langgraph/uv.lock:54-69]()

---

## 8. FastAPI Integration Patterns

Integration typically involves a POST endpoint that returns a `DataStreamResponse` (aliased from `AssistantStreamResponse` with `DataStreamEncoder`).

### Implementation Example
```python
from assistant_stream import RunController, create_run
from assistant_stream.serialization.data_stream import DataStreamEncoder
from assistant_stream.serialization.assistant_stream_response import AssistantStreamResponse

@app.post("/api/chat")
async def chat_endpoint(request: Request):
    body = await request.json()
    initial_state = body.get("state")

    async def run_callback(controller: RunController):
        # Update state via proxy
        controller.state["status"] = "processing"
        
        # Stream text
        controller.append_text("Hello! I am processing your request.")
        
        # Stream tool call
        tool = await controller.add_tool_call("get_weather")
        tool.append_args_text('{"location": "London"}')
        tool.set_response({"temp": 15, "unit": "celsius"})

    # create_run returns an AsyncGenerator of chunks
    chunks = create_run(run_callback, state_data=initial_state)
    return AssistantStreamResponse(chunks, encoder=DataStreamEncoder())
```
Sources: [python/assistant-stream/src/assistant_stream/create_run.py:221-225](), [python/assistant-stream/src/assistant_stream/serialization/assistant_stream_response.py:7-14](), [python/assistant-stream/src/assistant_stream/modules/tool_call.py:36-71]()

---

## 9. Client SDK and Transport Backends

The repository includes libraries for connecting to the Assistant Cloud sync server and specialized framework integrations.

### assistant-ui-sync-server-api
The `assistant-ui-sync-server-api` package provides a Python client SDK for interacting with the assistant-ui sync server, providing typed interfaces for thread and message management.

### Specialized Transport Backends
The following packages provide higher-level abstractions:

*   **assistant-transport-backend**: Provides base classes and utilities for building transport-compliant backends. [python/assistant-transport-backend/uv.lock:75-84]()
*   **assistant-transport-backend-langgraph**: A specialized integration for LangGraph agents, mapping between LangChain messages and the Assistant Transport protocol. [python/assistant-transport-backend-langgraph/uv.lock:54-69]()

**System Integration Map**
```mermaid
graph LR
    subgraph "Python Backend"
        LG["LangGraph Agent"]
        ATBLG["assistant-transport-backend-langgraph"]
        AS["assistant-stream"]
    end

    subgraph "Infrastructure"
        DB[("Postgres Checkpointer")]
    end

    LG --> ATBLG
    ATBLG --> AS
    ATBLG --> DB
    AS -->|AssistantStreamResponse| ReactUI["@assistant-ui/react"]
```

Sources: [python/assistant-stream/pyproject.toml:1-30](), [python/assistant-transport-backend-langgraph/uv.lock:1-101]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/workflows/autofix.yaml](.github/workflows/autofix.yaml)
- [.github/workflows/changeset-semver-check.yaml](.github/workflows/changeset-semver-check.yaml)
- [.github/workflows/changeset.yaml](.github/workflows/changeset.yaml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/code-quality.yaml](.github/workflows/code-quality.yaml)
- [.github/workflows/npm-publish.yaml](.github/workflows/npm-publish.yaml)
- [.github/workflows/pypi-publish.yaml](.github/workflows/pypi-publish.yaml)
- [.github/workflows/python-tests.yaml](.github/workflows/python-tests.yaml)
- [.github/workflows/registry.yaml](.github/workflows/registry.yaml)
- [.github/workflows/traction.yaml](.github/workflows/traction.yaml)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/registry/package.json](apps/registry/package.json)
- [examples/with-cloud/package.json](examples/with-cloud/package.json)
- [examples/with-external-store/package.json](examples/with-external-store/package.json)
- [examples/with-ffmpeg/package.json](examples/with-ffmpeg/package.json)
- [examples/with-langgraph/package.json](examples/with-langgraph/package.json)
- [examples/with-react-hook-form/package.json](examples/with-react-hook-form/package.json)
- [package.json](package.json)
- [packages/x-changelog/index.mjs](packages/x-changelog/index.mjs)
- [packages/x-changelog/package.json](packages/x-changelog/package.json)
- [scripts/generate-api-surface.mjs](scripts/generate-api-surface.mjs)
- [scripts/generate-api-surface.test.mjs](scripts/generate-api-surface.test.mjs)

</details>



This document provides an overview of the development infrastructure that supports the assistant-ui monorepo, including the repository structure, build orchestration, and automated deployment pipelines. The infrastructure is designed to support multiple packages, applications, and examples while maintaining efficient build times and code quality.

For detailed information about specific subsystems:
- Monorepo organization and dependency management: see [Monorepo Structure and Package Management](#10.1)
- Build configuration and task execution: see [Build System (Turborepo)](#10.2)
- Automated workflows and publishing: see [CI/CD Pipeline](#10.3)

---

## Repository Architecture

The repository follows a `pnpm` workspace-based monorepo pattern [package.json:41](). It enforces a strict build pipeline using Turborepo [package.json:38]() and maintains a clear separation between core library logic, framework-specific adapters, and documentation. The infrastructure includes specialized tools for API surface monitoring [package.json:13-16]() and resource memoization checks for the React Compiler via `check:resource-memo` [package.json:18]().

### Monorepo Logical Structure

The following diagram maps the physical directory structure to the logical package ecosystem, highlighting key dependencies and the role of the documentation and registry apps.

```mermaid
graph TB
    subgraph "Repository_Root"
        RootPkg["package.json"]
        TurboConfig["turbo.json"]
        PNPMWS["pnpm-workspace.yaml"]
    end
    
    subgraph "packages_Libraries"
        React["packages/react (@assistant-ui/react)"]
        UI["packages/ui (@assistant-ui/ui)"]
        Stream["packages/assistant-stream (assistant-stream)"]
        AISDK["packages/react-ai-sdk (@assistant-ui/react-ai-sdk)"]
        LangGraph["packages/react-langgraph (@assistant-ui/react-langgraph)"]
        Store["packages/store (@assistant-ui/store)"]
    end
    
    subgraph "apps_Internal_Apps"
        Docs["apps/docs (@assistant-ui/docs)"]
        Registry["apps/registry (@assistant-ui/shadcn-registry)"]
    end
    
    subgraph "examples_Templates"
        ExLangGraph["examples/with-langgraph"]
        ExHookForm["examples/with-react-hook-form"]
        ExExternalStore["examples/with-external-store"]
        ExFFMPEG["examples/with-ffmpeg"]
    end
    
    RootPkg -->|manages| React
    RootPkg -->|manages| Docs
    
    Docs -."workspace:*" .-> React
    Docs -."workspace:*" .-> Stream
    Docs -."workspace:*" .-> AISDK
    Docs -."workspace:*" .-> UI
    Docs -."workspace:*" .-> Store
    
    Registry -."workspace:*" .-> UI
    Registry -."workspace:*" .-> React
    
    ExLangGraph -."workspace:*" .-> React
    ExHookForm -."workspace:*" .-> React
    ExExternalStore -."workspace:*" .-> React
    ExFFMPEG -."workspace:*" .-> React
```

Sources: [apps/docs/package.json:20-34](), [apps/registry/package.json:16-20](), [examples/with-react-hook-form/package.json:13-17](), [examples/with-langgraph/package.json:12-15](), [package.json:1-41]()

---

## Build System Overview

The build system uses **Turborepo** to orchestrate tasks across the monorepo with dependency-aware execution and caching.

### Task Orchestration

The `turbo.json` file defines the primary task pipeline. The `build` task is configured to depend on the build of its dependencies (`^build`) and produces artifacts in `dist/**`, `.next/**`, and `generated/**` directories. It also manages environment variables for specific integrations like `OPENAI_*` and `ASSISTANT_*`.

```mermaid
graph LR
    subgraph "Turbo_Task_Pipeline"
        Build["build"]
        Lint["lint"]
        Test["test"]
        TestRC["test:react-compiler"]
    end
    
    Build -->|dependsOn| DepBuild["^build"]
    Test -->|dependsOn| Build
    TestRC -->|dependsOn| Build
    Lint -->|uses| Oxlint["oxlint"]
```

Sources: [package.json:12](), [package.json:17](), [package.json:23-24]()

### Build Configuration Details

| Task | Command | Description |
|------|---------|-------------|
| `build` | `turbo build` | Compiles all packages and apps with output caching [package.json:12](). |
| `lint` | `pnpm exec oxlint` | Runs high-performance linting using `oxlint` and `oxfmt` [package.json:17-20](). |
| `test` | `turbo test` | Runs unit tests, including specialized `test:react-compiler` runs [package.json:23-24](). |
| `api-surface` | `node scripts/generate-api-surface.mjs` | Generates/checks public API surface to prevent breaking changes [package.json:13-16](). |
| `docs:dev` | `turbo run dev --filter=@assistant-ui/docs` | Runs the documentation site in development mode [package.json:9](). |

---

## CI/CD Pipeline Overview

The repository utilizes GitHub Actions to manage the lifecycle of the codebase, from quality checks to automated releases and AI-assisted reviews.

### Workflow Event Flow

This diagram bridges high-level CI/CD concepts with specific scripts and tools used to maintain quality and release velocity.

```mermaid
graph TD
    subgraph "GitHub_Actions_Workflows"
        ChangesetWorkflow[".github/workflows/changeset.yaml"]
        CodeQuality[".github/workflows/code-quality.yaml"]
        ClaudeCodeReview[".github/workflows/claude-code-review.yml"]
        NPMPublish[".github/workflows/npm-publish.yaml"]
    end

    subgraph "Triggers"
        PushMain[("Push to main branch")]
        PullRequest[("Pull Request events")]
        DispatchNPM[("repository_dispatch: npm-publish")]
    end

    subgraph "Key_Tools_and_Scripts"
        ChangesetsCLI["changeset version / publish"]
        OxlintOxfmt["oxlint / oxfmt"]
        ClaudeAI["Claude Code Review"]
        APICheck["scripts/check-api-surface.mjs"]
        ReactCompCheck["pnpm check:resource-memo"]
    end

    PushMain --> ChangesetWorkflow
    PushMain --> CodeQuality

    PullRequest --> CodeQuality
    PullRequest --> ClaudeCodeReview

    DispatchNPM --> NPMPublish

    ChangesetWorkflow --> ChangesetsCLI
    CodeQuality --> OxlintOxfmt
    CodeQuality --> APICheck
    CodeQuality --> ReactCompCheck
    ClaudeCodeReview --> ClaudeAI
```

Sources: [package.json:10-11](), [package.json:17-21](), [.github/workflows/changeset.yaml:1-50](), [.github/workflows/code-quality.yaml:1-72](), [.github/workflows/claude-code-review.yml:1-68]()

### Key Release & Quality Workflows
1.  **Release Management**: Uses **Changesets** to manage semver. The `ci:version` script handles versioning and lockfile updates [.github/workflows/changeset.yaml:47](), [package.json:10]().
2.  **Automated Publishing**: The `ci:publish` script builds packages and publishes to npm via Changesets [package.json:11]().
3.  **Code Quality**: Uses `oxlint` for linting and `oxfmt` for formatting to ensure high-speed feedback loops [.github/workflows/code-quality.yaml:67-68]().
4.  **AI Code Review**: A sophisticated Claude-powered review system (`claude-code-review.yml`) enforces implementation standards (correctness, security, performance) and `AGENTS.md` conventions [.github/workflows/claude-code-review.yml:48-61]().
5.  **Template Synchronization**: The `sync-templates.sh` script ensures that example templates remain consistent with core library changes [.github/workflows/code-quality.yaml:96](), [package.json:22]().
6.  **Dependency Maintenance**: The `deps:update` script automates major dependency upgrades, deduplication, and generates corresponding changesets [package.json:28]().
7.  **Monorepo Health**: The `cleanup-monorepo.sh` script provides a utility for resetting the workspace state [package.json:8]().

Sources: [package.json:7-29](), [.github/workflows/changeset.yaml:1-138](), [.github/workflows/code-quality.yaml:1-152](), [.github/workflows/claude-code-review.yml:1-75]()

---

# Page: Monorepo Structure and Package Management

# Monorepo Structure and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-surface/assistant-ui.ts](api-surface/assistant-ui.ts)
- [api-surface/create-assistant-ui.ts](api-surface/create-assistant-ui.ts)
- [apps/docs/content/docs/tools/openui.mdx](apps/docs/content/docs/tools/openui.mdx)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/registry/package.json](apps/registry/package.json)
- [examples/with-cloud/package.json](examples/with-cloud/package.json)
- [examples/with-external-store/package.json](examples/with-external-store/package.json)
- [examples/with-ffmpeg/package.json](examples/with-ffmpeg/package.json)
- [examples/with-langgraph/package.json](examples/with-langgraph/package.json)
- [examples/with-openui/README.md](examples/with-openui/README.md)
- [examples/with-openui/package.json](examples/with-openui/package.json)
- [examples/with-react-hook-form/package.json](examples/with-react-hook-form/package.json)
- [package.json](package.json)
- [packages/x-buildutils/package.json](packages/x-buildutils/package.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This page documents the organizational structure of the assistant-ui monorepo, including workspace layout, package categorization, dependency management patterns, and utility scripts. For build system details (Turborepo, build utilities), see [Build System (Turborepo)](). For CI/CD workflows, see [CI/CD Pipeline]().

---

## Monorepo Overview

The assistant-ui repository is a **TypeScript/JavaScript monorepo** with companion Python package ecosystem. It uses **pnpm** with workspaces for package management, as configured in the root `package.json` [package.json:1-41]() and `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-6]().

### Workspace Configuration

The monorepo is managed by pnpm (version 11.10.0) as specified in the root `package.json` [package.json:41]().

*   **Node.js Requirements**: The monorepo requires Node.js version 24 or higher [package.json:5]().
*   **Workspace Resolution**: The monorepo includes all packages in `packages/*`, applications in `apps/*`, examples in `examples/*`, and templates in `templates/*` [pnpm-workspace.yaml:1-6]().
*   **Release Management**: Release management is handled via Changesets. The `ci:version` script triggers `changeset version` and updates the lockfile [package.json:10]().
*   **Release Age Policies**: The workspace enforces a `minimumReleaseAge` of 1440 minutes, with specific exclusions for core packages like `@assistant-ui/*`, `assistant-stream`, and `eve` [pnpm-workspace.yaml:17-34]().

### Workspace Structure

The monorepo is organized into several top-level directory groups to separate publishable libraries from internal tooling and examples.

**Diagram: Monorepo Directory Structure**

```mermaid
graph TB
    root["assistant-ui/\n(monorepo root)"]

    subgraph workspace_groups["Workspace Groups"]
        packages["packages/*\n(Publishable Libraries)"]
        apps["apps/*\n(Internal Applications)"]
        examples["examples/*\n(Example Projects)"]
        templates["templates/*\n(Scaffolding Templates)"]
    end

    subgraph pkg_categories["packages/ Categories"]
        core["Core Runtime\n@assistant-ui/react"]
        adapters["Backend Adapters\n@assistant-ui/react-ai-sdk\n@assistant-ui/react-langgraph"]
        ui_enh["UI Enhancements\n@assistant-ui/react-markdown\n@assistant-ui/react-lexical"]
        tools["Internal Tooling\n@assistant-ui/x-buildutils\n@assistant-ui/x-changelog"]
        stream["Streaming\nassistant-stream"]
    end

    subgraph apps_list["apps/ Contents"]
        docs["docs/\n(Documentation Site)"]
        registry["registry/\n(Shadcn Registry Builder)"]
    end

    root --> workspace_groups
    packages --> pkg_categories
    apps --> apps_list
```

Sources: [package.json:2-39](), [pnpm-workspace.yaml:1-6](), [apps/docs/package.json:2-31](), [apps/registry/package.json:2-5]()

| Directory | Publishable | Purpose |
|-----------|-------------|---------|
| `packages/` | Yes | Core libraries, adapters, and tools published to npm. |
| `apps/` | No | Internal applications like the documentation site (`@assistant-ui/docs`) and registry builder (`@assistant-ui/shadcn-registry`). |
| `examples/` | No | Example projects demonstrating specific integrations (e.g., `with-langgraph`, `with-ai-sdk`). |
| `templates/` | No | Base templates used by the CLI for project initialization [pnpm-workspace.yaml:6](). |

---

## Package Ecosystem

The monorepo contains a diverse set of packages organized into functional categories. All publishable packages use the `@assistant-ui/*` npm scope, except for primary entry points like `assistant-stream`.

### Core Library and Integration

The system relies on a layered architecture where the core runtime is decoupled from specific AI backends. Integration packages bridge the gap between the UI and various SDKs.

**Diagram: Code Entity Dependency Mapping**

```mermaid
graph LR
    subgraph "Internal Apps (apps/)"
        DOCS["apps/docs\n(@assistant-ui/docs)"]
        REG["apps/registry\n(@assistant-ui/shadcn-registry)"]
    end

    subgraph "Core Libraries (packages/)"
        REACT["packages/react\n(@assistant-ui/react)"]
        STORE["packages/store\n(@assistant-ui/store)"]
        STREAM["packages/assistant-stream\n(assistant-stream)"]
    end

    subgraph "Adapters & Extensions (packages/)"
        AISDK["packages/react-ai-sdk\n(@assistant-ui/react-ai-sdk)"]
        LG["packages/react-langgraph\n(@assistant-ui/react-langgraph)"]
        MARKDOWN["packages/react-markdown\n(@assistant-ui/react-markdown)"]
        SYNTAXHIGHLIGHTER["packages/react-syntax-highlighter\n(@assistant-ui/react-syntax-highlighter)"]
        LEXICAL["packages/react-lexical\n(@assistant-ui/react-lexical)"]
        EVE["packages/eve\n(@assistant-ui/eve)"]
    end

    subgraph "Build Utilities (packages/)"
        XBUILDUTILS["packages/x-buildutils\n(@assistant-ui/x-buildutils)"]
    end

    DOCS -- "workspace:*" --> REACT
    DOCS -- "workspace:*" --> AISDK
    DOCS -- "workspace:*" --> LG
    DOCS -- "workspace:*" --> MARKDOWN
    DOCS -- "workspace:*" --> LEXICAL

    REG -- "workspace:*" --> REACT
    REG -- "workspace:*" --> AISDK
    REG -- "workspace:*" --> EVE

    REACT -- "dependency" --> STORE
    REACT -- "dependency" --> STREAM

    AISDK -- "dependency" --> STORE
    AISDK -- "dependency" --> STREAM

    LG -- "dependency" --> STORE
    LG -- "dependency" --> STREAM
```

Sources: [apps/docs/package.json:19-33](), [apps/registry/package.json:15-20](), [examples/with-langgraph/package.json:12-15](), [examples/with-react-hook-form/package.json:13-17]()

### Key Package Categories

| Package | Purpose |
|---------|---------|
| `@assistant-ui/react` | Main React library providing primitives, hooks, and context providers. |
| `@assistant-ui/store` | Reactive state management system [apps/docs/package.json:33](). |
| `assistant-stream` | Core streaming protocol handling and chunk parsing [apps/docs/package.json:49](). |
| `@assistant-ui/react-ai-sdk` | Integration for Vercel AI SDK [apps/docs/package.json:23](). |
| `@assistant-ui/react-langgraph` | Integration for LangChain/LangGraph [apps/docs/package.json:27](). |
| `@assistant-ui/react-markdown` | Markdown rendering extensions [apps/docs/package.json:29](). |
| `@assistant-ui/react-syntax-highlighter` | Code block highlighting support [apps/docs/package.json:32](). |
| `@assistant-ui/x-buildutils` | Internal build orchestration using `rolldown` and `tsdown` [packages/x-buildutils/package.json:31-32](). |

---

## Dependency Management

### Workspace Protocol

The monorepo strictly uses the `workspace:*` protocol for inter-package dependencies. This ensures that packages always resolve to the local version within the monorepo during development, preventing version mismatch issues.

*   **Example**: `@assistant-ui/docs` depends on `@assistant-ui/react` via `"workspace:*"` [apps/docs/package.json:22]().
*   **Example**: `with-react-hook-form` example depends on `@assistant-ui/react-hook-form` via `"workspace:*"` [examples/with-react-hook-form/package.json:15]().

### Utility Scripts and Automation

The root `package.json` defines specialized scripts for maintaining monorepo health and managing the release lifecycle:

1.  **Cleanup**: `pnpm cleanup` runs `bash scripts/cleanup-monorepo.sh` to purge `node_modules` and build artifacts across all workspaces [package.json:8]().
2.  **Dependency Updates**: `pnpm deps:update` automates major version updates using `taze`. It handles Expo-specific fixes, clears caches, regenerates the lockfile, and triggers `bash scripts/generate-deps-changeset.sh` to document the updates [package.json:28]().
3.  **Linting/Formatting**: High-performance checks using `oxlint` and `oxfmt` are integrated into the root workflow and `lint-staged` [package.json:17-21, 42-47]().
4.  **API Surface Management**: `pnpm api-surface` tracks public API changes to prevent accidental breaking changes in the library's surface area [package.json:13-16]().
5.  **Release Flow**: `pnpm ci:version` prepares releases via `changeset version`, while `pnpm ci:publish` builds packages and publishes them using `changeset publish` [package.json:10-11]().

### Build-Time React Compiler Integration

A critical part of package management is the integration of the React Compiler. The `@assistant-ui/x-buildutils` package includes `babel-plugin-react-compiler` [packages/x-buildutils/package.json:29](). The root `package.json` includes a specific test suite `test:react-compiler` to verify compatibility across `@assistant-ui/ai-sdk`, `@assistant-ui/core`, and `@assistant-ui/store` [package.json:24]().

**Diagram: Build Utility Flow**

```mermaid
graph TD
    A["Source Code (packages/*)"] --> B["aui-build\n(@assistant-ui/x-buildutils/bin/aui-build.js)"]
    B --> C["React Compiler\n(babel-plugin-react-compiler)"]
    C --> D["Bundler\n(rolldown / tsdown)"]
    D --> E["Output (dist/)"]
```

Sources: [packages/x-buildutils/package.json:22-34](), [package.json:24]()

---

## Documentation and Registry Infrastructure

### Documentation Site (`apps/docs`)

The documentation site is a Next.js application that serves as the primary integration testbed.

*   **Build Pipeline**: Includes scripts to generate type documentation (`generate:type-docs`), source snapshots (`generate:source-snapshot`), and api references [apps/docs/package.json:8-11]().
*   **Post-install**: Triggers `fumadocs-mdx` to process the documentation content [apps/docs/package.json:14]().

### Component Registry (`apps/registry`)

The registry manages the distribution of shadcn/ui-style components.

*   **Registry Build**: The script `tsx ./scripts/build-registry.ts` builds the component registry [apps/registry/package.json:7]().
*   **CLI Integration**: Components in the registry are consumed by the CLI to allow users to install pre-built UI components like `Thread` or `AssistantModal` into their own projects.

Sources: [package.json:1-54](), [apps/docs/package.json:1-124](), [apps/registry/package.json:1-46](), [pnpm-workspace.yaml:1-48]()

---

# Page: Build System (Turborepo)

# Build System (Turborepo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/docs/components/assistant-ui/markdown-text.tsx](apps/docs/components/assistant-ui/markdown-text.tsx)
- [apps/docs/tsconfig.json](apps/docs/tsconfig.json)
- [packages/ai-sdk/package.json](packages/ai-sdk/package.json)
- [packages/ai-sdk/src/__tests__/standalone.e2e.ts](packages/ai-sdk/src/__tests__/standalone.e2e.ts)
- [packages/ai-sdk/vitest.config.ts](packages/ai-sdk/vitest.config.ts)
- [packages/tap/src/__tests__/basic/use.thenable.test.ts](packages/tap/src/__tests__/basic/use.thenable.test.ts)
- [packages/tap/src/__tests__/lifecycle/createTapRoot.suspense.test.ts](packages/tap/src/__tests__/lifecycle/createTapRoot.suspense.test.ts)
- [packages/tap/src/__tests__/react-dispatcher.test.ts](packages/tap/src/__tests__/react-dispatcher.test.ts)
- [packages/tap/src/__tests__/react/react-shim.test.tsx](packages/tap/src/__tests__/react/react-shim.test.tsx)
- [packages/tap/src/__tests__/react/useTapRoot.suspense.test.tsx](packages/tap/src/__tests__/react/useTapRoot.suspense.test.tsx)
- [packages/tap/src/__tests__/strictmode/compiled-memo-identity.test.tsx](packages/tap/src/__tests__/strictmode/compiled-memo-identity.test.tsx)
- [packages/tap/src/core/context.ts](packages/tap/src/core/context.ts)
- [packages/tap/src/core/helpers/thenable.ts](packages/tap/src/core/helpers/thenable.ts)
- [packages/tap/src/core/react-dispatcher.ts](packages/tap/src/core/react-dispatcher.ts)
- [packages/tap/src/react-hooks/index.ts](packages/tap/src/react-hooks/index.ts)
- [packages/tap/src/react-hooks/use.ts](packages/tap/src/react-hooks/use.ts)
- [packages/tap/src/react-hooks/useMemoCache.ts](packages/tap/src/react-hooks/useMemoCache.ts)
- [packages/tap/src/react-shim/compiler-runtime.ts](packages/tap/src/react-shim/compiler-runtime.ts)
- [packages/tap/src/react-shim/index.ts](packages/tap/src/react-shim/index.ts)
- [packages/tap/src/react-shim/useReactEffectEvent.ts](packages/tap/src/react-shim/useReactEffectEvent.ts)
- [packages/tap/src/react-shim/useReactMemoCache.ts](packages/tap/src/react-shim/useReactMemoCache.ts)
- [packages/tap/src/standalone-shim/index.ts](packages/tap/src/standalone-shim/index.ts)
- [packages/tap/src/standalone-shim/jsx-dev-runtime.ts](packages/tap/src/standalone-shim/jsx-dev-runtime.ts)
- [packages/tap/src/standalone-shim/jsx-runtime.ts](packages/tap/src/standalone-shim/jsx-runtime.ts)
- [packages/tap/src/standalone-shim/standalone-shim.behavior.test.ts](packages/tap/src/standalone-shim/standalone-shim.behavior.test.ts)
- [packages/tap/src/standalone-shim/standalone-shim.graph.test.ts](packages/tap/src/standalone-shim/standalone-shim.graph.test.ts)
- [packages/tap/vitest.config.ts](packages/tap/vitest.config.ts)
- [packages/ui/src/components/assistant-ui/markdown-text.tsx](packages/ui/src/components/assistant-ui/markdown-text.tsx)
- [packages/x-buildutils/src/index.ts](packages/x-buildutils/src/index.ts)
- [templates/minimal/components/assistant-ui/markdown-text.tsx](templates/minimal/components/assistant-ui/markdown-text.tsx)
- [turbo.json](turbo.json)

</details>



This document covers the Turborepo build system configuration for the assistant-ui monorepo, including task definitions, dependency orchestration, caching strategies, and the specialized build utilities used to compile packages. For information about package management and workspace structure, see [10.1 Monorepo Structure and Package Management](). For CI/CD automation that leverages this build system, see [10.3 CI/CD Pipeline]().

## Overview

The assistant-ui monorepo uses Turborepo as its build orchestration system. Turborepo provides intelligent caching, parallel task execution, and dependency-aware build scheduling across the packages, applications, and examples in the repository. The configuration is defined in `turbo.json` at the repository root [turbo.json:1-51]().

**Sources**: [turbo.json:1-51]()

## Task Pipeline Architecture

Turborepo organizes work into a task pipeline where each task can declare dependencies on other tasks. The system automatically determines the optimal execution order and parallelizes independent tasks.

Title: Task Dependency and Execution Pipeline
```mermaid
graph TB
    subgraph "Primary_Tasks_[turbo.json]"
        build["build [line 6]"]
        lint["lint [line 36]"]
        test["test [line 37]"]
        dev["dev [line 46]"]
        deploy["deploy [line 43]"]
    end
    
    subgraph "Dependency_Relationships"
        upstream_build["^build<br/>(Upstream Dependencies)"]
    end
    
    subgraph "Execution_Order_Logic"
        step1["1. Build Upstream Packages"]
        step2["2. Build Current Package"]
        step3["3. Parallel Lint & Test"]
        step4["4. Deploy"]
    end
    
    build --> upstream_build
    test --> upstream_build
    deploy --> build
    deploy --> lint
    deploy --> test
    
    upstream_build --> step1
    step1 --> step2
    step2 --> step3
    step3 --> step4
    
    dev -.->|"cache: false [line 47]"| step2
```

**Task Definition Summary**:

| Task | Dependencies (`dependsOn`) | Caching | Purpose |
|------|-------------|---------|---------|
| `build` | `^build` [turbo.json:7]() | Enabled | Compile packages and generate artifacts |
| `lint` | None [turbo.json:36]() | Enabled | Run static analysis and linting |
| `test` | `^build` [turbo.json:38]() | Enabled | Execute unit and integration tests |
| `test:react-compiler`| `build` [turbo.json:41]() | Enabled | Test React Compiler compatibility |
| `deploy` | `build`, `lint`, `test` [turbo.json:44]() | Enabled | Orchestrate production deployment |
| `dev` | None [turbo.json:46]() | Disabled | Persistent development server |

**Sources**: [turbo.json:5-50]()

## Package Compilation (@assistant-ui/x-buildutils)

Most packages in the monorepo are compiled using `@assistant-ui/x-buildutils`, an internal build utility package that wraps `tsdown` [packages/x-buildutils/src/index.ts:3, 35]().

### Build Execution Flow
The build logic is centralized in `packages/x-buildutils/src/index.ts`. It performs the following key actions:
1. **Entry Point Discovery**: It automatically builds all TypeScript files in the `src/` directory while excluding tests and spec files [packages/x-buildutils/src/index.ts:36-40]().
2. **React Tap Shim**: If a package depends on `@assistant-ui/tap`, the build system automatically remaps `react` and `react/compiler-runtime` imports to a tap shim [packages/x-buildutils/src/index.ts:21-28](). 
    - For Reactless packages (like `@assistant-ui/vue` or `@assistant-ui/svelte` examples), it uses `@assistant-ui/tap/standalone-shim` [packages/x-buildutils/src/index.ts:29-32]().
    - For React-integrated packages, it uses `@assistant-ui/tap/react-shim` [packages/x-buildutils/src/index.ts:32]().
3. **React Compiler Integration**: Packages depending on `tap` and declaring a `react` dependency have the `reactCompiler()` plugin applied during build [packages/x-buildutils/src/index.ts:65-66]().
4. **Post-Build Cleanup**: After building, the utility iterates through the `dist` folder to revert the `shimBase` specifiers back to real `react` in `.d.ts` files [packages/x-buildutils/src/index.ts:73-98](). This ensures that published type declarations remain clean and do not force consumers to use the internal shim.

Title: Build Utility Code Entity Mapping
```mermaid
graph TD
    subgraph "Build_Process_[packages/x-buildutils]"
        build_fn["build() [src/index.ts:35]"]
        shim_logic["remapReactToShim [src/index.ts:28]"]
        cleanup["Cleanup Logic [src/index.ts:73-98]"]
    end

    subgraph "Target_Packages"
        core["@assistant-ui/core"]
        tap["@assistant-ui/tap"]
        react_pkg["@assistant-ui/react"]
    end

    subgraph "Output_Artifacts"
        dist_js["dist/*.js (Shimmed via outputOptions.paths)"]
        dist_dts["dist/*.d.ts (Cleaned via .replaceAll)"]
    end

    build_fn --> core
    build_fn --> tap
    build_fn --> react_pkg
    
    shim_logic -->|"Routes 'react' to"| tap_shim["shimBase [src/index.ts:30-32]"]
    tap_shim --> dist_js
    
    dist_js --> cleanup
    cleanup --> dist_dts
```

**Sources**: [packages/x-buildutils/src/index.ts:1-98](), [packages/tap/src/react-shim/index.ts:1-134](), [packages/tap/src/standalone-shim/index.ts:1-165]()

## Build Task Configuration

The `build` task is the core compilation step. It uses input filtering to ensure cache hits are accurate and output tracking to capture all build artifacts.

### Input and Output Tracking

Title: Build Input/Output Flow and Cache Strategy
```mermaid
graph LR
    subgraph "Inputs_[turbo.json:8-13]"
        all_files["$TURBO_DEFAULT$<br/>(Source Code)"]
        excludes["Exclusions:<br/>!**/*.test.ts<br/>!**/__tests__/**"]
    end
    
    subgraph "Build_Orchestration"
        turbo_build["turbo run build"]
        cache_check["Hash Check"]
        execute["pnpm run build"]
    end
    
    subgraph "Outputs_[turbo.json:14-22]"
        dist["dist/** [line 15]"]
        next_dir[".next/** [line 16]"]
        gen["generated/** [line 19]"]
        nitro[".output/** [line 20]"]
        generic["build/** [line 21]"]
    end
    
    all_files --> cache_check
    excludes --> cache_check
    cache_check -->|"Cache Miss"| execute
    cache_check -->|"Cache Hit"| restore["Restore Artifacts"]
    
    execute --> dist
    execute --> next_dir
    execute --> gen
    execute --> nitro
    execute --> generic
    
    restore -.-> dist
    restore -.-> next_dir
```

**Inputs** (`inputs` array [turbo.json:8-13]()):
- `$TURBO_DEFAULT$`: Includes standard source files [turbo.json:9]().
- `!**/*.test.{ts,tsx}` and `!**/__tests__/**`: Excludes test files from the build input hash to prevent unnecessary rebuilds when only tests change [turbo.json:10-12]().

**Outputs** (`outputs` array [turbo.json:14-22]()):
- `dist/**`: Standard distribution folder for packages [turbo.json:15]().
- `.next/**` (excluding cache/dev): Next.js application builds [turbo.json:16-18]().
- `generated/**`: Code generated by scripts, such as documentation artifacts or registry items [turbo.json:19]().
- `.output/**`: Nitro/Nuxt-style deployment outputs [turbo.json:20]().
- `build/**`: Generic build directories [turbo.json:21]().

**Sources**: [turbo.json:6-22](), [.gitignore:35-69]()

## Environment Variable Handling

The build task explicitly declares environment variable dependencies. If any of these variables change, Turborepo invalidates the cache for that task [turbo.json:23-34]().

**Tracked Prefixes**:
- `OPENAI_*`: API keys for OpenAI integrations [turbo.json:24]().
- `ASSISTANT_*`: Configuration for Assistant Cloud and backend integrations [turbo.json:25, 32]().
- `NEXT_PUBLIC_*`: Client-side variables used in Next.js apps [turbo.json:28]().
- `JWT_*`, `KV_*`, `REDIS_*`: Backend connection and session strings [turbo.json:26, 29, 31]().
- `ENTELLIGENCE_*`: Configuration for documentation search [turbo.json:27]().
- `AUIX_*`: Experimental or internal flags [turbo.json:33]().

**Sources**: [turbo.json:23-34]()

## Development Workflow

The `dev` task is optimized for interactive use and fast iteration.

- **Cache Disabled**: `"cache": false` ensures that file watchers and Hot Module Replacement (HMR) work correctly [turbo.json:47]().
- **Persistence**: `"persistent": true` identifies long-running processes [turbo.json:48]().
- **UI Mode**: The repository uses `"ui": "tui"` (Terminal UI) for dashboard-style monitoring of multiple package watchers [turbo.json:3]().
- **OnSuccess Script**: In `x-buildutils`, if a package has a `start` script, it is automatically re-run after successful rebuilds during `dev` mode [packages/x-buildutils/src/index.ts:13-15](). This is passed to the `tsdown` build config [packages/x-buildutils/src/index.ts:62]().

**Sources**: [turbo.json:3, 46-49](), [packages/x-buildutils/src/index.ts:7-15, 62]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/workflows/autofix.yaml](.github/workflows/autofix.yaml)
- [.github/workflows/changeset-semver-check.yaml](.github/workflows/changeset-semver-check.yaml)
- [.github/workflows/changeset.yaml](.github/workflows/changeset.yaml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/code-quality.yaml](.github/workflows/code-quality.yaml)
- [.github/workflows/npm-publish.yaml](.github/workflows/npm-publish.yaml)
- [.github/workflows/pypi-publish.yaml](.github/workflows/pypi-publish.yaml)
- [.github/workflows/python-tests.yaml](.github/workflows/python-tests.yaml)
- [.github/workflows/registry.yaml](.github/workflows/registry.yaml)
- [.github/workflows/traction.yaml](.github/workflows/traction.yaml)
- [packages/x-changelog/index.mjs](packages/x-changelog/index.mjs)
- [packages/x-changelog/package.json](packages/x-changelog/package.json)
- [scripts/generate-api-surface.mjs](scripts/generate-api-surface.mjs)
- [scripts/generate-api-surface.test.mjs](scripts/generate-api-surface.test.mjs)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the assistant-ui monorepo. The pipeline is implemented using GitHub Actions workflows that handle code quality checks, version management, package publishing, and deployments. It automates the release lifecycle from pull request to npm and PyPI distribution, incorporating AI-powered code reviews and semver enforcement.

**Sources:** [.github/workflows/changeset.yaml:1-11](), [.github/workflows/code-quality.yaml:1-27](), [.github/workflows/npm-publish.yaml:1-18]()

---

## Workflow Architecture

The CI/CD system consists of several specialized GitHub Actions workflows that coordinate the development and release lifecycle.

### Workflow Trigger Overview

```mermaid
graph TB
    subgraph "Code Changes"
        PushMain["Push to main"]
        PullRequest["Pull Request"]
    end
    
    subgraph "Release Events"
        DispatchNPM["repository_dispatch<br/>(npm-publish)"]
        DispatchPyPI["repository_dispatch<br/>(pypi-publish)"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Quality Workflows"
        CodeQuality["code-quality.yaml<br/>Jobs: lint, build, test"]
        SemverCheck["changeset-semver-check.yaml<br/>Job: analyze"]
        ClaudeReview["claude-code-review.yml<br/>Job: claude-review"]
        Autofix["autofix.yaml<br/>Job: autofix"]
        PythonTests["python-tests.yaml<br/>Job: test"]
    end
    
    subgraph "Release Workflows"
        Changeset["changeset.yaml<br/>Job: version"]
        NpmPublish["npm-publish.yaml<br/>Jobs: publish"]
        PyPiPublish["pypi-publish.yaml<br/>Jobs: publish"]
    end
    
    subgraph "Deployment Workflows"
        Registry["registry.yaml<br/>Job: deploy-production"]
    end
    
    PushMain --> CodeQuality
    PushMain --> Changeset
    PushMain --> Registry
    PushMain --> PythonTests
    PullRequest --> CodeQuality
    PullRequest --> SemverCheck
    PullRequest --> ClaudeReview
    PullRequest --> Autofix
    PullRequest --> PythonTests
    
    Changeset -->|creates dispatch| DispatchNPM
    Manual --> NpmPublish
    DispatchNPM --> NpmPublish
    Manual --> DispatchPyPI
    DispatchPyPI --> PyPiPublish
```

**Sources:** [.github/workflows/changeset.yaml:3-6](), [.github/workflows/code-quality.yaml:3-23](), [.github/workflows/npm-publish.yaml:3-11](), [.github/workflows/changeset-semver-check.yaml:3-6](), [.github/workflows/claude-code-review.yml:3-11](), [.github/workflows/registry.yaml:3-10](), [.github/workflows/autofix.yaml:3-3](), [.github/workflows/pypi-publish.yaml:3-11](), [.github/workflows/python-tests.yaml:3-13]()

### Workflow Summary

| Workflow | Trigger | Purpose | Concurrency Control |
|----------|---------|---------|-------------------|
| `code-quality.yaml` | Push/PR on main | Lint (Oxlint/Oxfmt), build, test changed packages | Per PR/Ref (cancel-in-progress) |
| `changeset-semver-check.yaml` | PR to main | Validate semver bump types against `^` ranges | Per PR number |
| `claude-code-review.yml` | PR events | Automated AI code review & simplification agent | Per PR number |
| `changeset.yaml` | Push to main | Create version PR or trigger npm publish | Per workflow+ref |
| `npm-publish.yaml` | repository_dispatch, workflow_dispatch | Publish JS packages to npm via OIDC | Sequential (approval + exec) |
| `pypi-publish.yaml` | repository_dispatch, workflow_dispatch | Publish Python packages to PyPI via OIDC | Sequential (approval + exec) |
| `registry.yaml` | Push to main | Deploy shadcn/ui component registry to Vercel | Per workflow+ref |
| `autofix.yaml` | PR events | Automated lint fixing via autofix.ci | Per PR number |
| `python-tests.yaml` | Push/PR on main | Run pytest for Python packages via `uv` | Per ref (cancel-in-progress) |

**Sources:** [.github/workflows/changeset.yaml:12-14](), [.github/workflows/code-quality.yaml:40-42](), [.github/workflows/npm-publish.yaml:23-25](), [.github/workflows/claude-code-review.yml:85-87](), [.github/workflows/registry.yaml:15-17](), [.github/workflows/autofix.yaml:7-9](), [.github/workflows/pypi-publish.yaml:25-27](), [.github/workflows/python-tests.yaml:18-20]()

---

## Code Quality Pipeline

The `code-quality.yaml` workflow runs on every push to `main` and every pull request affecting source directories. It performs parallel jobs using Turborepo's dependency-aware execution.

### Pipeline Jobs

```mermaid
graph LR
    subgraph "Trigger"
        Push["Push/PR<br/>triggers"]
    end
    
    subgraph "code-quality.yaml"
        Checkout["Checkout<br/>fetch-depth: 0"]
        
        subgraph "Job: lint"
            RunOxlint["pnpm lint<br/>(Oxlint + Oxfmt)"]
            CheckMemo["pnpm check:resource-memo<br/>(React Compiler)"]
        end
        
        subgraph "Job: template-sync"
            SyncScript["bash scripts/sync-templates.sh"]
        end
        
        subgraph "Job: build"
            TurboBuild["pnpm turbo build<br/>--filter=[...BASE]"]
            APISurface["pnpm run api-surface:check"]
        end
        
        subgraph "Job: build-apps"
            TurboBuildApps["pnpm turbo build<br/>--filter=[...BASE] --filter=!packages/*"]
        end
    end
    
    Push --> Checkout
    Checkout --> RunOxlint
    Checkout --> CheckMemo
    Checkout --> SyncScript
    Checkout --> TurboBuild
    Checkout --> TurboBuildApps
    TurboBuild --> APISurface
```

**Sources:** [.github/workflows/code-quality.yaml:45-196]()

### Job Details

#### Lint Job
The `lint` job runs Oxlint and Oxfmt for fast code analysis and formatting across the monorepo using the `pnpm lint` command [.github/workflows/code-quality.yaml:68](). It also includes a `check:resource-memo` step to validate React Compiler memoization [.github/workflows/code-quality.yaml:71]().

**Sources:** [.github/workflows/code-quality.yaml:45-72]()

#### Build and Test Jobs
The `build` and `build-apps` jobs compile and verify changed packages and applications.
- **Filter Strategy (PR):** `--filter="...[origin/${{ github.base_ref }}]"` (builds packages changed vs base branch) [.github/workflows/code-quality.yaml:134](), [.github/workflows/code-quality.yaml:191]().
- **Filter Strategy (Push):** `--filter="...[HEAD^1]"` (builds packages changed in last commit) [.github/workflows/code-quality.yaml:137](), [.github/workflows/code-quality.yaml:194]().
- **API Surface Validation:** The `build` job includes a step to verify the public API surface of changed packages using `scripts/check-api-surface.mjs` [.github/workflows/code-quality.yaml:144-148](). This ensures no accidental breaking changes to the exported types.

**Sources:** [.github/workflows/code-quality.yaml:98-196](), [scripts/generate-api-surface.mjs:1-23]()

#### Template Sync Check
The `template-sync` job verifies that the pre-built templates match the `packages/ui` source code by executing `scripts/sync-templates.sh` [.github/workflows/code-quality.yaml:96]().

**Sources:** [.github/workflows/code-quality.yaml:73-97]()

---

## Version Management and Changesets

The repository uses [Changesets](https://github.com/changesets/changesets) for versioning. Every PR that modifies published packages must include a changeset file in the `.changeset` directory.

### Changeset Workflow (`changeset.yaml`)

This workflow manages the creation of Version PRs and triggers the final npm publication.

```mermaid
sequenceDiagram
    participant Main as "main branch"
    participant Workflow as "changeset.yaml"
    participant Action as "changesets/action"
    participant NPM as "npm-publish.yaml"
    participant PyPI as "pypi-publish.yaml"
    
    Main->>Workflow: Push to main
    Workflow->>Action: Run pnpm ci:version
    
    alt Has Changesets
        Action->>Main: Create/update Version PR
    else No Changesets (Version PR merged)
        Workflow->>Workflow: Detect release packages (JS script)
        alt Has JS Release Packages
            Workflow->>NPM: Trigger repository_dispatch (npm-publish)
        end
        Workflow->>Workflow: Trigger PyPI dispatch
        Workflow->>PyPI: Trigger repository_dispatch (pypi-publish)
    end
```

**Sources:** [.github/workflows/changeset.yaml:19-138](), [.changeset/config.json:1-16](), [.github/workflows/pypi-publish.yaml:1-5]()

### Release Detection Logic
When no changesets are found (indicating a Version PR was merged), the workflow executes a `github-script` to detect release candidates by diffing `package.json` files [.github/workflows/changeset.yaml:52-126](). It filters out private packages [.github/workflows/changeset.yaml:105]() and identifies version changes [.github/workflows/changeset.yaml:115-118](). If candidates exist, it triggers an `npm-publish` event via `github.rest.repos.createDispatchEvent` [.github/workflows/changeset.yaml:132-138]().

**Sources:** [.github/workflows/changeset.yaml:51-138]()

---

## Semver Enforcement

### Semver Check Workflow (`changeset-semver-check.yaml`)

This workflow validates that changeset bump types are appropriate for the current package versions and analyzes downstream impact.

#### Semver Validation Rules
The workflow enforces rules based on `^` (caret) range behavior. Because `0.x` packages in semver treat minor updates as breaking changes, the script implements custom range logic in `isOutsideCaretRange`:
- **0.0.x:** Exact match only. Any bump is flagged as breaking [.github/workflows/changeset-semver-check.yaml:53-55]().
- **0.x.y:** Matches same major and minor. Minor/Major bumps are flagged as breaking [.github/workflows/changeset-semver-check.yaml:57-59]().
- **1.x.y+:** Matches same major. Major bumps are flagged as breaking [.github/workflows/changeset-semver-check.yaml:61]().

**Sources:** [.github/workflows/changeset-semver-check.yaml:49-62]()

#### Cascade Impact Analysis
The `computeCascade` function builds a reverse dependency graph [.github/workflows/changeset-semver-check.yaml:64-101](). If a package bump breaks the `^` range of an internal consumer, that consumer receives a cascade patch bump, which is then recursively checked for further downstream breaks [.github/workflows/changeset-semver-check.yaml:95-97]().

**Sources:** [.github/workflows/changeset-semver-check.yaml:64-101](), [.github/workflows/changeset-semver-check.yaml:137-172]()

---

## AI-Assisted Code Review

### Claude Code Review Workflow (`claude-code-review.yml`)

This workflow provides automated analysis of pull requests using Anthropic's Claude AI (specifically the `claude-opus-5` model with high effort) [.github/workflows/claude-code-review.yml:68](), [.github/workflows/claude-code-review.yml:73]().

#### Review Architecture

```mermaid
graph TD
    subgraph "Claude Review Pipeline"
        Start["PR Event Trigger"]
        Context["Gather Context<br/>(PR Metadata, Diff, CI Status)"]
        Review["Core Review<br/>(Quality, Security, Performance, Tests, Docs, Conventions)"]
        Inline["mcp__github_inline_comment__create_inline_comment"]
        Final["Overall Verdict<br/>(Sticky Comment / PR Body)"]
    end

    Start --> Context
    Context --> Review
    Review --> Inline
    Review --> Final
```

The workflow uses Anthropic's Claude to perform a comprehensive review:
1. **Context Gathering:** The `REVIEW_PROMPT` environment variable provides Claude with PR metadata (title, body, author, commit SHA) and instructions on how to interpret the diff and existing CI status [.github/workflows/claude-code-review.yml:39-46](). It also uses tools like `WebSearch`, `WebFetch`, and `Bash(gh ...)` to gather external information and GitHub PR details [.github/workflows/claude-code-review.yml:68](). For fork PRs, a more restricted set of `mcp__github__*` tools is used to ensure security [.github/workflows/claude-code-review.yml:73]().
2. **Comprehensive Analysis:** Claude is instructed to review as a maintainer, focusing on correctness, security, performance, tests, and documentation, enforcing repository conventions (e.g., `AGENTS.md`) [.github/workflows/claude-code-review.yml:48-55](). It's explicitly told to prioritize the premise of a change and identify workarounds, regressions, and recurring defects [.github/workflows/claude-code-review.yml:50-55]().
3. **Reporting:** Posts line-anchored findings inline via `mcp__github_inline_comment__create_inline_comment` and an overall verdict in a sticky comment or as the final response for external PRs [.github/workflows/claude-code-review.yml:61-62](). The `REVIEW_MODEL_NOTE` variable ensures the model that served the review is recorded, including any fallback scenarios [.github/workflows/claude-code-review.yml:26-32]().

**Sources:** [.github/workflows/claude-code-review.yml:1-105](), [.github/prompts/simplify-review.md]()

---

## Publishing Pipelines

### JS/TS (npm)
The `npm-publish.yaml` workflow handles the final distribution of packages to npm using OIDC trusted publishing.
- **Approval & SHA Resolution:** Resolves the correct commit SHA for the release from dispatch payloads or manual inputs [.github/workflows/npm-publish.yaml:30-90]().
- **Stale Run Cancellation:** Includes a `cancel_pending` job to cancel older queued publish runs to prevent race conditions, provided they are not already in the "Publish to npm" stage [.github/workflows/npm-publish.yaml:92-198]().
- **OIDC Trusted Publishing:** The `publish` job uses `actions/setup-node` with `registry-url: https://registry.npmjs.org/` to configure npm for OIDC-based authentication, eliminating the need for long-lived npm tokens [.github/workflows/npm-publish.yaml:220-226]().

**Sources:** [.github/workflows/npm-publish.yaml:1-260]()

### Python (PyPI)
The `pypi-publish.yaml` workflow handles the distribution of Python packages to PyPI.
- **Approval & SHA Resolution:** Similar to npm, it resolves the release commit SHA from dispatch or manual inputs [.github/workflows/pypi-publish.yaml:32-92]().
- **Target Validation:** Checks that the release commit is an ancestor of the default branch and verifies the version in `pyproject.toml` is a stable version not already on PyPI [.github/workflows/pypi-publish.yaml:111-197]().
- **OIDC Trusted Publishing:** The `publish` job uses `pypa/gh-action-pypi-publish` to publish packages to PyPI using OIDC [.github/workflows/pypi-publish.yaml:219-225]().

**Sources:** [.github/workflows/pypi-publish.yaml:1-267]()

---

## Deployment Pipelines

### Vercel Deployments
The repository contains workflows for deploying the shadcn/ui component registry to Vercel.

| Target | Workflow | Trigger Path |
|--------|----------|--------------|
| Shadcn Registry | `registry.yaml` | `apps/registry/**`, `packages/ui/**` |

These workflows use the Vercel CLI to `pull`, `build`, and `deploy` artifacts [.github/workflows/registry.yaml:57-67](). They use `blacksmith-4vcpu-ubuntu-2404` runners for optimized build performance [.github/workflows/registry.yaml:26]().

**Sources:** [.github/workflows/registry.yaml:1-67]()

---

## Maintenance Workflows

### Autofix
The `autofix.yaml` workflow runs on every pull request to automate tedious tasks [.github/workflows/autofix.yaml:4]().
1. **Lint Fix:** Runs `pnpm lint:fix` to resolve formatting and simple lint errors [.github/workflows/autofix.yaml:36]().
2. **API Surface Snapshots:** Updates API surface snapshots using `pnpm api-surface` [.github/workflows/autofix.yaml:39]().
3. **Commit:** Uses the `autofix-ci/action` to commit these changes back to the PR branch [.github/workflows/autofix.yaml:41]().

**Sources:** [.github/workflows/autofix.yaml:1-41]()

### API Surface Generator
The script `scripts/generate-api-surface.mjs` is a critical part of the CI infrastructure. It uses `tsdown` to bundle declaration files and generate a single-file representation of each package's public API [.scripts/generate-api-surface.mjs:27]().
- **Package Collection:** Filters for non-private packages within the `packages/` directory [.scripts/generate-api-surface.mjs:117-138]().
- **Entry Point Mapping:** Maps `package.json` exports to their corresponding `.d.ts` declaration files [.scripts/generate-api-surface.mjs:177-197]().
- **Sanitization:** Cleans identifiers to ensure valid TypeScript output [.scripts/generate-api-surface.mjs:224-227]().

**Sources:** [scripts/generate-api-surface.mjs:1-237]()

### Traction Chart
The `traction.yaml` workflow runs on a weekly schedule to update the project's traction chart in the README [.github/workflows/traction.yaml:4-5]().
- **Data Collection:** Fetches download statistics from `npm-stat.com` for `@assistant-ui/react` and star history from the GitHub API [.github/workflows/traction.yaml:60-146]().
- **Chart Generation:** Uses the `sharp` library to generate a visual chart of growth trends [.github/workflows/traction.yaml:33-41]().

**Sources:** [.github/workflows/traction.yaml:1-157]()

### Python Tests
The `python-tests.yaml` workflow ensures the stability of Python packages (`assistant-stream`, `assistant-ui-sync-server-api`) [.github/workflows/python-tests.yaml:30-33]().
- **Execution:** Uses `uv` for high-performance dependency installation and test execution via `pytest` [.github/workflows/python-tests.yaml:41-51]().
- **Matrix:** Tests against Python 3.10 and 3.12 [.github/workflows/python-tests.yaml:33]().

**Sources:** [.github/workflows/python-tests.yaml:1-51]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/6077-ag-ui-export.md](.changeset/6077-ag-ui-export.md)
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
- [apps/docs/content/docs/runtimes/ag-ui/runtime-options.mdx](apps/docs/content/docs/runtimes/ag-ui/runtime-options.mdx)
- [apps/docs/content/docs/runtimes/langgraph/streaming.mdx](apps/docs/content/docs/runtimes/langgraph/streaming.mdx)
- [examples/with-langgraph/app/MyRuntimeProvider.tsx](examples/with-langgraph/app/MyRuntimeProvider.tsx)
- [packages/assistant-stream/CHANGELOG.md](packages/assistant-stream/CHANGELOG.md)
- [packages/assistant-stream/package.json](packages/assistant-stream/package.json)
- [packages/core/src/react/AssistantRuntimeProvider.test.tsx](packages/core/src/react/AssistantRuntimeProvider.test.tsx)
- [packages/core/src/store/runtime-clients/attachment-runtime-client.test.ts](packages/core/src/store/runtime-clients/attachment-runtime-client.test.ts)
- [packages/core/src/store/runtime-clients/attachment-runtime-client.ts](packages/core/src/store/runtime-clients/attachment-runtime-client.ts)
- [packages/core/src/store/runtime-clients/handle-thread-list-action.test.ts](packages/core/src/store/runtime-clients/handle-thread-list-action.test.ts)
- [packages/core/src/store/runtime-clients/handle-thread-list-action.ts](packages/core/src/store/runtime-clients/handle-thread-list-action.ts)
- [packages/core/src/store/runtime-clients/message-part-runtime-client.ts](packages/core/src/store/runtime-clients/message-part-runtime-client.ts)
- [packages/core/src/store/runtime-clients/thread-list-item-runtime-client.ts](packages/core/src/store/runtime-clients/thread-list-item-runtime-client.ts)
- [packages/core/src/tests/thread-switch-events.test.tsx](packages/core/src/tests/thread-switch-events.test.tsx)
- [packages/react-ag-ui/src/index.ts](packages/react-ag-ui/src/index.ts)
- [packages/react-ag-ui/src/runtime/AgUiThreadRuntimeCore.ts](packages/react-ag-ui/src/runtime/AgUiThreadRuntimeCore.ts)
- [packages/react-ag-ui/src/runtime/adapter/conversions.content.test.ts](packages/react-ag-ui/src/runtime/adapter/conversions.content.test.ts)
- [packages/react-ag-ui/src/runtime/adapter/conversions.ts](packages/react-ag-ui/src/runtime/adapter/conversions.ts)
- [packages/react-ag-ui/src/runtime/adapter/run-aggregator.ts](packages/react-ag-ui/src/runtime/adapter/run-aggregator.ts)
- [packages/react-ag-ui/src/runtime/adapter/subscriber.ts](packages/react-ag-ui/src/runtime/adapter/subscriber.ts)
- [packages/react-ag-ui/src/runtime/event-parser.ts](packages/react-ag-ui/src/runtime/event-parser.ts)
- [packages/react-ag-ui/src/runtime/types.ts](packages/react-ag-ui/src/runtime/types.ts)
- [packages/react-ag-ui/src/useAgUiRuntime.queue.test.tsx](packages/react-ag-ui/src/useAgUiRuntime.queue.test.tsx)
- [packages/react-ag-ui/src/useAgUiRuntime.ts](packages/react-ag-ui/src/useAgUiRuntime.ts)
- [packages/react-ag-ui/test/ag-ui-thread-runtime-core.spec.ts](packages/react-ag-ui/test/ag-ui-thread-runtime-core.spec.ts)
- [packages/react-ag-ui/test/branch-flows.spec.ts](packages/react-ag-ui/test/branch-flows.spec.ts)
- [packages/react-ag-ui/test/conversions.spec.ts](packages/react-ag-ui/test/conversions.spec.ts)
- [packages/react-ag-ui/test/event-parser.spec.ts](packages/react-ag-ui/test/event-parser.spec.ts)
- [packages/react-ag-ui/test/run-aggregator.spec.ts](packages/react-ag-ui/test/run-aggregator.spec.ts)
- [packages/react-ag-ui/test/subscriber.spec.ts](packages/react-ag-ui/test/subscriber.spec.ts)
- [packages/react-langgraph/src/LangGraphMessageAccumulator.test.ts](packages/react-langgraph/src/LangGraphMessageAccumulator.test.ts)
- [packages/react-langgraph/src/LangGraphMessageAccumulator.ts](packages/react-langgraph/src/LangGraphMessageAccumulator.ts)
- [packages/react-langgraph/src/appendLangChainChunk.test.ts](packages/react-langgraph/src/appendLangChainChunk.test.ts)
- [packages/react-langgraph/src/appendLangChainChunk.ts](packages/react-langgraph/src/appendLangChainChunk.ts)
- [packages/react-langgraph/src/convertLangChainMessages.test.ts](packages/react-langgraph/src/convertLangChainMessages.test.ts)
- [packages/react-langgraph/src/convertLangChainMessages.ts](packages/react-langgraph/src/convertLangChainMessages.ts)
- [packages/react-langgraph/src/hooks.ts](packages/react-langgraph/src/hooks.ts)
- [packages/react-langgraph/src/index.ts](packages/react-langgraph/src/index.ts)
- [packages/react-langgraph/src/messageHelpers.test.ts](packages/react-langgraph/src/messageHelpers.test.ts)
- [packages/react-langgraph/src/messageHelpers.ts](packages/react-langgraph/src/messageHelpers.ts)
- [packages/react-langgraph/src/types.ts](packages/react-langgraph/src/types.ts)
- [packages/react-langgraph/src/useLangGraphMessages.test.ts](packages/react-langgraph/src/useLangGraphMessages.test.ts)
- [packages/react-langgraph/src/useLangGraphMessages.ts](packages/react-langgraph/src/useLangGraphMessages.ts)
- [packages/react-langgraph/src/useLangGraphRuntime.test.tsx](packages/react-langgraph/src/useLangGraphRuntime.test.tsx)
- [packages/react-langgraph/src/useLangGraphRuntime.ts](packages/react-langgraph/src/useLangGraphRuntime.ts)
- [packages/store/README.md](packages/store/README.md)
- [packages/store/SPEC.md](packages/store/SPEC.md)
- [packages/store/src/Derived.ts](packages/store/src/Derived.ts)
- [packages/store/src/__tests__/attachTransformScopes.test.tsx](packages/store/src/__tests__/attachTransformScopes.test.tsx)
- [packages/store/src/__tests__/aui-provider-isolation.test.tsx](packages/store/src/__tests__/aui-provider-isolation.test.tsx)
- [packages/store/src/__tests__/events.test.tsx](packages/store/src/__tests__/events.test.tsx)
- [packages/store/src/__tests__/renderBoundAui.test.tsx](packages/store/src/__tests__/renderBoundAui.test.tsx)
- [packages/store/src/__tests__/useAuiHost.test.tsx](packages/store/src/__tests__/useAuiHost.test.tsx)
- [packages/store/src/__tests__/useClientList.test.tsx](packages/store/src/__tests__/useClientList.test.tsx)
- [packages/store/src/types/client.ts](packages/store/src/types/client.ts)
- [packages/store/src/useAui.ts](packages/store/src/useAui.ts)
- [packages/store/src/utils/NotificationManager.ts](packages/store/src/utils/NotificationManager.ts)
- [packages/store/src/utils/react-assistant-context.tsx](packages/store/src/utils/react-assistant-context.tsx)
- [packages/store/src/utils/tap-assistant-context.ts](packages/store/src/utils/tap-assistant-context.ts)
- [packages/tap/src/__tests__/bench/hosts.bench.tsx](packages/tap/src/__tests__/bench/hosts.bench.tsx)
- [packages/tap/src/__tests__/bench/tree.bench.tsx](packages/tap/src/__tests__/bench/tree.bench.tsx)
- [packages/tap/src/__tests__/lifecycle/render-abort.test.ts](packages/tap/src/__tests__/lifecycle/render-abort.test.ts)
- [packages/tap/src/__tests__/react/concurrent-version-replay.test.tsx](packages/tap/src/__tests__/react/concurrent-version-replay.test.tsx)
- [packages/tap/src/__tests__/react/useTapHost.test.tsx](packages/tap/src/__tests__/react/useTapHost.test.tsx)
- [packages/tap/src/__tests__/root.test.ts](packages/tap/src/__tests__/root.test.ts)
- [packages/tap/src/core/ResourceFiber.ts](packages/tap/src/core/ResourceFiber.ts)
- [packages/tap/src/core/helpers/root.ts](packages/tap/src/core/helpers/root.ts)
- [packages/tap/src/core/types.ts](packages/tap/src/core/types.ts)
- [packages/tap/src/hooks/useResource.ts](packages/tap/src/hooks/useResource.ts)
- [packages/tap/src/hooks/useResources.ts](packages/tap/src/hooks/useResources.ts)
- [packages/tap/src/hooks/useTapRoot.ts](packages/tap/src/hooks/useTapRoot.ts)
- [packages/tap/src/hooks/utils/useRenderMemo.ts](packages/tap/src/hooks/utils/useRenderMemo.ts)
- [packages/tap/src/hooks/utils/useResourceFiberHostUtils.ts](packages/tap/src/hooks/utils/useResourceFiberHostUtils.ts)
- [packages/tap/src/react-hooks/useReducer.ts](packages/tap/src/react-hooks/useReducer.ts)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the `assistant-ui` repository. It serves as a technical reference for onboarding engineers to understand the relationships between conceptual names and their implementation in code.

## Core System Concepts

### Runtime
The **Runtime** is the central engine that manages the lifecycle of a chat thread. It acts as the bridge between the UI components and the AI backend (e.g., Vercel AI SDK, LangGraph, or a custom API). It handles message sending, streaming accumulation, and tool execution state.

*   **RuntimeAdapter**: The base class for all runtime implementations, providing a unified interface for thread and message management [api-surface/assistant-ui__core.ts:246-249]().
*   **LocalRuntime**: A runtime that manages state entirely on the client side, often used for simple demos or local-first apps [api-surface/assistant-ui__core.ts:468-472]().
*   **ExternalStoreRuntime**: Used when the chat state is mastered by an external state management system. It includes a client-side tool-invocations pipeline [api-surface/assistant-ui__core.ts:327-330]().
*   **AssistantTransportRuntime**: A runtime implementation designed to work with the standardized `AssistantTransport` wire format [packages/assistant-stream/package.json:2-4]().
*   **ThreadListRuntime**: Manages a collection of threads, supporting operations like switching, loading, and creating new threads [api-surface/assistant-ui__core.ts:705-709]().
*   **useLangGraphRuntime**: A specialized hook that connects the UI to a LangGraph backend, managing state keys, checkpoint IDs, and stream callbacks [packages/react-langgraph/src/useLangGraphRuntime.ts:70-82]().
*   **useStreamRuntime**: A lighter-weight runtime alternative provided by `@assistant-ui/react-langchain` for wrapping `@langchain/react`'s `useStream` [api-surface/assistant-ui__react-langchain.ts:187-190]().
*   **Eve Runtime Adapter**: A specialized runtime adapter for the Eve agent framework [api-surface/assistant-ui__core.ts:246]().
*   **react-pi**: A specialized adapter for the Pi coding-agent runtime, utilizing the `PiClient` [api-surface/assistant-ui__react-pi.ts:32-34]().

### ThreadMessage
The internal data structure used to represent a message within a thread. It is designed to be format-agnostic, allowing the UI to render messages regardless of whether they originated from OpenAI, Anthropic, or LangChain [api-surface/assistant-ui__core.ts:654-663]().

*   **MessagePart**: A message is composed of multiple "parts," such as `text`, `tool-call`, `tool-result`, `reasoning`, or `file` [api-surface/assistant-ui__core.ts:503-512]().
*   **ToolCallPart**: A specific message part representing a request for tool execution. It includes arguments (`args`), raw JSON (`argsText`), and execution status [packages/react-ag-ui/src/runtime/adapter/conversions.ts:97-108]().
*   **ReasoningPart**: A message part containing the AI's internal thought process (chain-of-thought), often extracted from `thinking` or `reasoning` fields in external formats [packages/react-langgraph/src/convertLangChainMessages.ts:184-191]().
*   **GenerativeUI**: A first-class primitive for rendering agent-described React UI from a JSON spec [api-surface/assistant-ui__react.ts:563-565]().

### Accumulator
A utility that takes a stream of message chunks (deltas) and merges them into a complete, stable message object.

*   **AssistantMessageAccumulator**: Found in `assistant-stream`, this class handles the logic of appending new chunks and managing state [packages/assistant-stream/package.json:2-4]().
*   **LangGraphMessageAccumulator**: Specialized accumulator for LangGraph events including values, updates, and subgraph events [packages/react-langgraph/src/LangGraphMessageAccumulator.ts:1-20]().

Sources: [api-surface/assistant-ui__core.ts:246-709](), [packages/react-langgraph/src/useLangGraphRuntime.ts:70-82](), [api-surface/assistant-ui__react-langchain.ts:187-190](), [packages/assistant-stream/package.json:2-4](), [packages/react-ag-ui/src/runtime/adapter/conversions.ts:97-108](), [packages/react-langgraph/src/convertLangChainMessages.ts:184-191]().

---

## Technical Mapping: Natural Language to Code Entity

The following diagrams bridge conceptual "Chat Experience" terms to the specific classes and packages that implement them.

**Diagram: System Architecture Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["'The Chat Window'"] --> A1["ThreadPrimitive.Root"]
        ["'The AI is typing...'"] --> B1["AssistantMessageAccumulator"]
        ["'Running a Tool'"] --> C1["useExternalStoreRuntime"]
        ["'Message History'"] --> D1["AssistantClient"]
        ["'UI Controls the AI'"] --> E1["unstable_interactables"]
    end

    subgraph "CodeEntitySpace"
        A1["api-surface/assistant-ui__react.ts:1330"]
        B1["packages/assistant-stream/package.json:2"]
        C1["api-surface/assistant-ui__core.ts:29"]
        D1["api-surface/assistant-ui__core.ts:83"]
        E1["api-surface/assistant-ui__core.ts:24"]
    end
```
Sources: [api-surface/assistant-ui__react.ts:1330-1335](), [packages/assistant-stream/package.json:2-4](), [api-surface/assistant-ui__core.ts:24-83]().

**Diagram: Generative UI & State Flow**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ["'Interactive Widget'"] --> G1["GenerativeUI"]
        ["'AI updates UI state'"] --> G2["GroupedParts"]
        ["'UI Persistence'"] --> G3["ResumableStream"]
    end

    subgraph "CodeEntitySpace"
        G1["api-surface/assistant-ui__react.ts:563"]
        G2["api-surface/assistant-ui__core.ts:403"]
        G3["packages/assistant-stream/package.json:26"]
    end

    G1 -.-> |"part of"| F1["@assistant-ui/react"]
    G2 -.-> |"part of"| F2["@assistant-ui/core"]
    G3 -.-> |"part of"| F3["assistant-stream"]
```
Sources: [api-surface/assistant-ui__react.ts:563-565](), [api-surface/assistant-ui__core.ts:403-405](), [packages/assistant-stream/package.json:26-29]().

---

## Package Ecosystem Jargon

| Term | Description | Relevant Code |
| :--- | :--- | :--- |
| **Tap** | Reactive state management framework running React hooks as headless resources. | `packages/tap/src/core/types.ts:76` |
| **Gorp** | State-sync primitive for real-time state synchronization (`GorpClient`). | `packages/assistant-stream/CHANGELOG.md:7` |
| **Primitives** | Headless React components for logic and accessibility. | `ThreadPrimitive`, `MessagePrimitive` [api-surface/assistant-ui__react.ts:1-1000] |
| **Interactables** | Components allowing AI to control UI via auto-generated tools. | `InteractablesClientSchema` [api-surface/assistant-ui__core.ts:23-25] |
| **Aui** | Standardized prefix for state management hooks and providers. | `useAui`, `AuiProvider` [packages/store/src/useAui.ts:31] |
| **Resumable Stream** | Protocol for reconnecting to in-flight streams via Redis/memory stores. | `assistant-stream/resumable` [packages/assistant-stream/package.json:26-37] |
| **react-mcp** | User-facing configuration for Model Context Protocol (MCP) servers. | `defineMcpToolkit` [api-surface/assistant-ui__react.ts:390-395] |
| **standalone-shim** | Alias pattern for running Tap without React in Svelte or Vue environments. | `packages/svelte/src/index.ts:1-5` |
| **Svelte Bridge** | Bridge architecture for Svelte support using `provideAui` and `useAuiState`. | `packages/svelte/src/index.ts:1-20` |

Sources: [packages/tap/src/core/types.ts:76-88](), [packages/assistant-stream/CHANGELOG.md:7](), [api-surface/assistant-ui__react.ts:1-1335](), [api-surface/assistant-ui__core.ts:23-25](), [packages/store/src/useAui.ts:31](), [packages/assistant-stream/package.json:26-37](), [packages/svelte/src/index.ts:1-20]().

---

## Runtime Implementation Flow

The runtime system follows a hierarchy to ensure backend state changes are reflected in the UI.

**Diagram: Data Flow and Entity Interaction**
```mermaid
sequenceDiagram
    participant U as "ComposerPrimitive"
    participant R as "AgUiThreadRuntimeCore"
    participant S as "@assistant-ui/tap"
    participant B as "AssistantStream"

    U->>R: "append(AppendMessage)"
    R->>B: "AssistantCloudRuns.stream()"
    B-->>R: "AssistantStreamChunk"
    loop "Accumulation"
        R->>R: "RunAggregator"
        R->>S: "notifyUpdate()"
    end
    S-->>U: "useAuiState(selector)"
```
Sources: [packages/react-ag-ui/src/runtime/AgUiThreadRuntimeCore.ts:150-192](), [packages/react-ag-ui/src/runtime/adapter/run-aggregator.ts:40](), [api-surface/assistant-ui__core.ts:225-230]().

---

## Specialized Terminology

### Tool Execution & HITL
*   **Tool Call**: A request from AI to execute a specific function [api-surface/assistant-ui__core.ts:678-687]().
*   **HITL (Human-In-The-Loop)**: Pattern where execution pauses for user approval [api-surface/assistant-ui__core.ts:392-395]().
*   **AddToolResult**: Command to provide the result of a tool execution back to the runtime [api-surface/assistant-ui__core.ts:34-42]().
*   **ToolCallTiming**: Tracking metadata (`startedAt`, `completedAt`) for tool execution duration [packages/assistant-stream/CHANGELOG.md:53]().

### Branching & Checkpoints
*   **Checkpoint ID**: Identifier used by LangGraph to track and resume conversation states [packages/react-langgraph/src/useLangGraphRuntime.ts:78]().
*   **parentId**: Used to group related message parts (e.g., text and reasoning) or UI updates written through a specific controller [api-surface/assistant-ui__core.ts:30]().

### Generative Compilation
*   **'use generative'**: A directive used to opt a module into the generative compiler, which strips backend execution logic for the frontend build.
*   **Vite Plugin**: Integration for bundlers to handle structural splitting of generative modules.

### Voice & Realtime
*   **VoiceOrb**: UI component for visualizing real-time voice sessions [api-surface/assistant-ui__react.ts:1612-1615]().
*   **ElevenLabs Adapters**: Specialized adapters for ElevenLabs Conversational and Scribe APIs [api-surface/assistant-ui__react.ts:398-405]().
*   **TriggerPopover**: A composer primitive for surfacing async completions/triggers [api-surface/assistant-ui__react.ts:251-255]().

### Other Terms
*   **AuiProvider**: Context provider for the assistant-ui store and runtime [packages/store/src/utils/react-assistant-context.tsx:31]().
*   **OpenCode**: Integration package for AI-powered code generation [api-surface/assistant-ui__react-opencode.ts:20-25]().
*   **heat-graph**: Visualization utility for AI response metrics and heatmaps.
*   **Changeset**: Monorepo mechanism for managing package versions and changelogs [packages/assistant-stream/CHANGELOG.md:5]().
*   **ModelContext**: The registry of tools, instructions, and providers in which an AI model operates [api-surface/assistant-ui__core.ts:13]().
*   **AssistantCloud**: Cloud service for persistence, analytics, and thread history [api-surface/assistant-ui__core.ts:103-113]().
*   **GroupedParts**: A primitive to organize message parts by type or `parentId` [api-surface/assistant-ui__core.ts:403-405]().
*   **DataStream**: A serialization format for AI SDK and assistant-stream data [packages/assistant-stream/CHANGELOG.md:49]().
*   **Store**: The reactive state container built on `zustand` and `tap` [api-surface/assistant-ui__react.ts:11]().
*   **AttachmentAdapter**: Interface for handling file uploads and attachments [packages/react-langgraph/src/useLangGraphRuntime.ts:73]().
*   **butflow**: Internal term related to branch-flow management in AG-UI [packages/react-ag-ui/test/branch-flows.spec.ts:1-10]().

Sources: [api-surface/assistant-ui__core.ts:13-709](), [api-surface/assistant-ui__react.ts:251-1615](), [packages/assistant-stream/CHANGELOG.md:5-53](), [packages/react-langgraph/src/useLangGraphRuntime.ts:73-78](), [packages/store/src/utils/react-assistant-context.tsx:31](), [packages/react-ag-ui/src/runtime/AgUiThreadRuntimeCore.ts:150-192]().