<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/ai · page 4 UI Framework Integrations · fetched 2026-11-19 -->

# UI Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/01-next/73-mcp-tools.mdx](content/cookbook/01-next/73-mcp-tools.mdx)
- [content/cookbook/05-node/54-mcp-tools.mdx](content/cookbook/05-node/54-mcp-tools.mdx)
- [content/docs/02-getting-started/01-navigating-the-library.mdx](content/docs/02-getting-started/01-navigating-the-library.mdx)
- [content/docs/03-ai-sdk-core/17-mcp-apps.mdx](content/docs/03-ai-sdk-core/17-mcp-apps.mdx)
- [content/docs/04-ai-sdk-ui/01-overview.mdx](content/docs/04-ai-sdk-ui/01-overview.mdx)
- [content/docs/04-ai-sdk-ui/50-stream-protocol.mdx](content/docs/04-ai-sdk-ui/50-stream-protocol.mdx)
- [content/docs/07-reference/01-ai-sdk-core/24-mcp-stdio-transport.mdx](content/docs/07-reference/01-ai-sdk-core/24-mcp-stdio-transport.mdx)
- [content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx](content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx](content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/48-mcp-app-renderer.mdx](content/docs/07-reference/02-ai-sdk-ui/48-mcp-app-renderer.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/index.mdx](content/docs/07-reference/02-ai-sdk-ui/index.mdx)
- [examples/ai-e2e-next/app/chat/mcp-apps/page.tsx](examples/ai-e2e-next/app/chat/mcp-apps/page.tsx)
- [examples/ai-functions/src/types/tool-output-error-ui-part.ts](examples/ai-functions/src/types/tool-output-error-ui-part.ts)
- [examples/mcp/src/mcp-prompts/client.ts](examples/mcp/src/mcp-prompts/client.ts)
- [examples/mcp/src/stdio/client.ts](examples/mcp/src/stdio/client.ts)
- [packages/ai/src/generate-text/to-response-messages.test.ts](packages/ai/src/generate-text/to-response-messages.test.ts)
- [packages/ai/src/generate-text/to-response-messages.ts](packages/ai/src/generate-text/to-response-messages.ts)
- [packages/ai/src/ui-message-stream/ui-message-chunks.ts](packages/ai/src/ui-message-stream/ui-message-chunks.ts)
- [packages/ai/src/ui/chat.test.ts](packages/ai/src/ui/chat.test.ts)
- [packages/ai/src/ui/chat.ts](packages/ai/src/ui/chat.ts)
- [packages/ai/src/ui/convert-to-model-messages.test.ts](packages/ai/src/ui/convert-to-model-messages.test.ts)
- [packages/ai/src/ui/convert-to-model-messages.ts](packages/ai/src/ui/convert-to-model-messages.ts)
- [packages/ai/src/ui/index.ts](packages/ai/src/ui/index.ts)
- [packages/ai/src/ui/process-ui-message-stream.test.ts](packages/ai/src/ui/process-ui-message-stream.test.ts)
- [packages/ai/src/ui/process-ui-message-stream.ts](packages/ai/src/ui/process-ui-message-stream.ts)
- [packages/ai/src/ui/ui-messages.test-d.ts](packages/ai/src/ui/ui-messages.test-d.ts)
- [packages/ai/src/ui/ui-messages.test.ts](packages/ai/src/ui/ui-messages.test.ts)
- [packages/ai/src/ui/ui-messages.ts](packages/ai/src/ui/ui-messages.ts)
- [packages/ai/src/ui/validate-ui-messages.test.ts](packages/ai/src/ui/validate-ui-messages.test.ts)
- [packages/ai/src/ui/validate-ui-messages.ts](packages/ai/src/ui/validate-ui-messages.ts)
- [packages/angular/src/lib/chat.ng.test.ts](packages/angular/src/lib/chat.ng.test.ts)
- [packages/angular/src/lib/chat.ng.ts](packages/angular/src/lib/chat.ng.ts)
- [packages/mcp/src/tool/mcp-stdio/index.ts](packages/mcp/src/tool/mcp-stdio/index.ts)
- [packages/provider/src/language-model/v4/language-model-v4-stream-part.ts](packages/provider/src/language-model/v4/language-model-v4-stream-part.ts)
- [packages/provider/src/language-model/v4/language-model-v4-tool-call.ts](packages/provider/src/language-model/v4/language-model-v4-tool-call.ts)
- [packages/react/src/mcp-apps/index.ts](packages/react/src/mcp-apps/index.ts)
- [packages/react/src/use-chat.ts](packages/react/src/use-chat.ts)
- [packages/react/src/use-chat.ui.test.tsx](packages/react/src/use-chat.ui.test.tsx)
- [packages/svelte/src/chat.svelte.test.ts](packages/svelte/src/chat.svelte.test.ts)
- [packages/svelte/src/chat.svelte.ts](packages/svelte/src/chat.svelte.ts)
- [packages/vue/src/TestChatComponent.vue](packages/vue/src/TestChatComponent.vue)
- [packages/vue/src/TestChatReloadComponent.vue](packages/vue/src/TestChatReloadComponent.vue)
- [packages/vue/src/TestChatTextStreamComponent.vue](packages/vue/src/TestChatTextStreamComponent.vue)
- [packages/vue/src/TestChatToolInvocationsComponent.vue](packages/vue/src/TestChatToolInvocationsComponent.vue)
- [packages/vue/src/chat.vue.ui.test.tsx](packages/vue/src/chat.vue.ui.test.tsx)
- [packages/vue/src/use-chat.ts](packages/vue/src/use-chat.ts)

</details>



This document describes the UI Framework Layer of the AI SDK, which provides reactive chat interfaces for React, Vue, Svelte, Angular, Solid, and React Server Components. These packages build on the Core SDK (see [Core SDK Functionality](#2)) to deliver framework-specific hooks, composables, and classes for building conversational AI applications.

The UI Framework Layer uses a transport-based architecture that separates business logic (chat state management) from communication concerns [packages/ai/src/ui/chat.ts:238-260]().

Sources: [packages/ai/src/ui/chat.ts:238-260]()

---

## Architecture Overview

All framework integrations share a common foundation defined in the core `ai` package. This architecture bridges the "Natural Language Space" (user prompts, assistant replies, tool calls) to the "Code Entity Space" (reactive states, `AbstractChat`, `processUIMessageStream`).

### Natural Language Space to Code Entity Space

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_CHAT["ConversationalChatSession"]
        NL_STREAM["StreamingAssistantResponse"]
    end
    
    subgraph "CodeEntitySpace"
        REACT_HOOK["useChat packages/react/src/use-chat.ts"]
        CORE_CHAT["AbstractChat packages/ai/src/ui/chat.ts"]
        PROCESSOR["processUIMessageStream packages/ai/src/ui/process-ui-message-stream.ts"]
    end
    
    NL_CHAT --> REACT_HOOK
    NL_STREAM --> PROCESSOR
    REACT_HOOK --> CORE_CHAT
    CORE_CHAT --> PROCESSOR
```

Sources: [packages/react/src/use-chat.ts:1-10](), [packages/ai/src/ui/chat.ts:238-260](), [packages/ai/src/ui/process-ui-message-stream.ts:117-150]()

---

## AbstractChat Foundation

The `AbstractChat` class [packages/ai/src/ui/chat.ts:238]() is the base for all framework-specific chat implementations. It manages the lifecycle of a conversation, including message history, streaming status, and tool interactions by delegating I/O to `ChatTransport` [packages/ai/src/ui/chat.ts:13]().

### AbstractChat State and Transport Binding

```mermaid
classDiagram
    class AbstractChat["AbstractChat packages/ai/src/ui/chat.ts"] {
        +string id
        +ChatStatus status
        +UIMessage[] messages
        +sendMessage(message, options)
        +regenerate(options)
        +stop()
    }
    
    class ChatState["ChatState packages/ai/src/ui/chat.ts"] {
        +pushMessage(message)
        +replaceMessage(index, message)
    }
    
    class DefaultChatTransport["DefaultChatTransport packages/ai/src/ui/default-chat-transport.ts"] {
        +sendMessages(params)
        +reconnectToStream(params)
    }

    AbstractChat --> ChatState : "updates"
    AbstractChat --> DefaultChatTransport : "delegates"
```

Sources: [packages/ai/src/ui/chat.ts:12-15](), [packages/ai/src/ui/chat.ts:152-163](), [packages/ai/src/ui/chat.ts:238-260]()

### Key Components

- `ChatState`: Interface for managing the reactive message list and status [packages/ai/src/ui/chat.ts:152-163]().
- `ChatTransport`: Abstraction for sending messages and receiving streams [packages/ai/src/ui/chat.ts:13]().
- `processUIMessageStream`: Utility that parses incoming `UIMessageChunk` events and updates message parts [packages/ai/src/ui/process-ui-message-stream.ts:117-150]().
- `SerialJobExecutor`: Ensures state updates are processed in order without race conditions [packages/ai/src/ui/chat.ts:10]().

For details, see [Framework-Agnostic Chat Architecture](#4.1).

Sources: [packages/ai/src/ui/chat.ts:10-15](), [packages/ai/src/ui/chat.ts:152-163](), [packages/ai/src/ui/process-ui-message-stream.ts:117-150]()

---

## Framework-Specific Implementations

### React Integration (@ai-sdk/react)

The React integration centers around the `useChat` hook [packages/react/src/use-chat.ts:189](). It utilizes `useSyncExternalStore` to connect the framework-agnostic `Chat` instance to React's rendering lifecycle.

- **Key Features**: Support for `experimental_throttle` (and `throttle`) to limit UI re-renders during high-frequency streaming [packages/react/src/use-chat.ts:52](), file attachments, `sendAutomaticallyWhen` hooks, and automatic stream resumption.
- **Peer Dependencies**: Requires matching React versions.

For details, see [React Integration (@ai-sdk/react)](#4.2).

Sources: [packages/react/src/use-chat.ts:44-63](), [packages/react/src/use-chat.ts:189-195]()

### Vue and Svelte Integrations

- **Vue**: Provides a `useChat` composable via the `@ai-sdk/vue` package [packages/vue/src/use-chat.ts:1](). It uses `shallowRef` and custom throttling logic to manage reactive message state efficiently [packages/vue/src/use-chat.ts:83-100]().
- **Svelte**: Implements a `Chat` class that leverages Svelte 5 `$state` runes for fine-grained reactivity, handling streaming responses and error states natively.

For details, see [Vue and Svelte Integrations](#4.3).

Sources: [packages/vue/src/use-chat.ts:1-20](), [packages/vue/src/use-chat.ts:83-100]()

### Angular and Solid Integrations

- **Angular**: Integrates with Angular Signals and Dependency Injection, providing structured-object helpers and chat management classes.
- **Solid**: Uses Solid's reactive primitives (signals and stores) to synchronize chat state without heavy re-renders.

For details, see [Angular and Solid Integrations](#4.4).

Sources: [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx:20-41]()

### React Server Components (@ai-sdk/rsc)

The `@ai-sdk/rsc` package enables streaming UI components and values directly from the server. This allows developers to move complex logic to the server while maintaining a responsive client-side experience using Next.js App Router features like Server Actions and `createStreamableUI`.

For details, see [React Server Components (@ai-sdk/rsc)](#4.5).

Sources: [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx:1-10]()

---

## Versioning and Dependencies

The UI framework packages are part of a monorepo and are kept in sync with the core `ai` package.

| Package | Peer Dependency | Internal Dependency |
|---------|-----------------|---------------------|
| `@ai-sdk/react` | `react ^18 \|\| ~19.0.1` | `ai: workspace:*` |
| `@ai-sdk/vue` | `vue ^3.3.4` | `ai: workspace:*` |
| `@ai-sdk/svelte` | `svelte ^5.31.0` | `ai: workspace:*` |
| `@ai-sdk/rsc` | `react ^18 \|\| ~19.0.1` | `ai: workspace:*` |

Sources: [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx:20-41]()

---

