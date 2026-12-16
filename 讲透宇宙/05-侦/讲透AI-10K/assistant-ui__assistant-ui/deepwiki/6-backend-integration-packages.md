<!-- source: DeepWiki mcp.deepwiki.com · repo assistant-ui/assistant-ui · page 6 Backend Integration Packages · fetched 2026-11-19 -->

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

