<!-- source: DeepWiki mcp.deepwiki.com · repo assistant-ui/assistant-ui · page 1 Overview · fetched 2026-11-19 -->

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

