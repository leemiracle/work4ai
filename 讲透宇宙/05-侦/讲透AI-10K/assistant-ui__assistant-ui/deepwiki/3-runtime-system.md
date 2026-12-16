<!-- source: DeepWiki mcp.deepwiki.com · repo assistant-ui/assistant-ui · page 3 Runtime System · fetched 2026-11-19 -->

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

