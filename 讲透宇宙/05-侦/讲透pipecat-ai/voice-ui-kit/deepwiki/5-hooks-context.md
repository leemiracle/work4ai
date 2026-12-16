<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · page 5 Hooks & Context · fetched 2026-11-25 -->

# Hooks & Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/LiveComponent.tsx](docs/components/LiveComponent.tsx)
- [docs/content/docs/hooks/PipecatAppBase.mdx](docs/content/docs/hooks/PipecatAppBase.mdx)
- [docs/content/docs/hooks/usePipecatConversation.mdx](docs/content/docs/hooks/usePipecatConversation.mdx)
- [docs/content/docs/primitives/banner.mdx](docs/content/docs/primitives/banner.mdx)
- [package/src/components/ConversationProvider.tsx](package/src/components/ConversationProvider.tsx)
- [package/src/components/ui/buttonVariants.ts](package/src/components/ui/buttonVariants.ts)
- [package/src/hooks/usePipecatConnectionState.ts](package/src/hooks/usePipecatConnectionState.ts)
- [package/src/hooks/usePipecatConversation.ts](package/src/hooks/usePipecatConversation.ts)
- [package/src/index.ts](package/src/index.ts)
- [package/src/stores/conversationStore.ts](package/src/stores/conversationStore.ts)
- [package/src/templates/Widget/index.tsx](package/src/templates/Widget/index.tsx)
- [package/src/types/conversation.ts](package/src/types/conversation.ts)

</details>



This document provides an overview of the React hooks and context providers that enable integration with the Pipecat Client SDK and manage application state in the Voice UI Kit. These abstractions simplify access to connection state, conversation data, and theme configuration.

For detailed documentation of individual components, see:
- Connection state management: [Connection State Hooks](#5.1)
- Conversation stream processing: [Conversation Hooks](#5.2)
- State storage implementation: [Conversation Store](#5.3)
- Context provider configuration: [Context Providers](#5.4)
- UI primitive components: [UI Primitives](#4.7)
- Application setup: [PipecatAppBase](#4.2)

## Provider Hierarchy

The Voice UI Kit organizes contexts in a hierarchical structure, with each provider supplying specific functionality to descendant components.

```mermaid
graph TB
    App["Application Root"]
    PAB["PipecatAppBase<br/>(Optional Wrapper)"]
    TP["ThemeProvider<br/>package/src/components/ThemeProvider.tsx"]
    PCP["PipecatClientProvider<br/>@pipecat-ai/client-react"]
    CP["ConversationProvider<br/>package/src/components/ConversationProvider.tsx"]
    Children["Component Tree"]
    
    App --> PAB
    PAB --> TP
    TP --> PCP
    PCP --> CP
    CP --> Children
    
    App -.->|"direct setup<br/>(alternative)"| TP
    
    note1["Provides: theme, setTheme"]
    note2["Provides: PipecatClient instance"]
    note3["Provides: messages, injectMessage<br/>Listens to: RTVI events"]
    
    TP -.-> note1
    PCP -.-> note2
    CP -.-> note3
```

**Provider Hierarchy**: When using `PipecatAppBase`, all required providers are automatically configured. The `ThemeProvider` manages light/dark mode and theme persistence. The `PipecatClientProvider` (from `@pipecat-ai/client-react`) exposes the client instance to descendant components. The `ConversationProvider` subscribes to RTVI events and manages conversation state through the Zustand store.

**Sources**: [package/src/components/PipecatAppBase.tsx](), [package/src/components/ConversationProvider.tsx:1-144](), [package/src/components/ThemeProvider.tsx]()

## Hook Categories

The Voice UI Kit provides three categories of hooks for different integration scenarios.

| Hook | Category | Purpose | Data Source | Return Type |
|------|----------|---------|-------------|-------------|
| `usePipecatConnectionState` | Connection | Simplified transport state | `PipecatClient` via `usePipecatClient` | `{ state, isConnected, isConnecting, isDisconnected }` |
| `usePipecatConversation` | Conversation | Processed message stream | `useConversationStore` | `{ messages, injectMessage }` |
| `useConversationStore` | State | Direct store access | Zustand store | Store state + actions |
| `usePipecatClient` | SDK | Client instance access | `PipecatClientProvider` | `PipecatClient \| null` |
| `useRTVIClientEvent` | SDK | Event subscription | `PipecatClient` | `void` |
| `useTheme` | Theme | Theme state | `ThemeProvider` | `{ theme, setTheme }` |

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:1-97](), [package/src/hooks/usePipecatConversation.ts:1-130](), [package/src/stores/conversationStore.ts:1-473]()

## Data Flow Architecture

The following diagram illustrates how data flows from RTVI events through hooks and stores to UI components.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant Client as "PipecatClient"
    participant Provider as "ConversationProvider"
    participant Store as "useConversationStore"
    participant Hook as "usePipecatConversation"
    participant Component as "UI Component"
    
    Backend->>Client: RTVI Event<br/>(BotLlmText)
    Client->>Provider: useRTVIClientEvent
    Provider->>Store: updateAssistantText()
    Store->>Store: Update state<br/>(messages, llmTextStreams)
    
    Component->>Hook: usePipecatConversation()
    Hook->>Store: Subscribe to state
    Store-->>Hook: messages, streams
    Hook->>Hook: Process messages<br/>(merge, filter, apply textMode)
    Hook-->>Component: { messages, injectMessage }
    Component->>Component: Re-render
    
    Note over Provider,Store: ConversationProvider listens to:<br/>- BotLlmStarted/Text/Stopped<br/>- BotTtsStarted/Text/Stopped<br/>- UserTranscript<br/>- UserStarted/StoppedSpeaking
```

**Data Flow**: The `ConversationProvider` subscribes to RTVI events using `useRTVIClientEvent` from `@pipecat-ai/client-react`. Each event triggers an action on the `useConversationStore`, which updates the Zustand state. Components use `usePipecatConversation` to access processed messages, which applies filtering, merging, and text mode selection before returning the final message array.

**Sources**: [package/src/components/ConversationProvider.tsx:22-144](), [package/src/hooks/usePipecatConversation.ts:52-124](), [package/src/stores/conversationStore.ts:127-472]()

## State Management Flow

```mermaid
graph TB
    subgraph "RTVI Event Handlers"
        E1["RTVIEvent.BotLlmText"]
        E2["RTVIEvent.BotTtsText"]
        E3["RTVIEvent.UserTranscript"]
        E4["RTVIEvent.Connected"]
    end
    
    subgraph "ConversationProvider Actions"
        A1["updateAssistantText(text, final, 'llm')"]
        A2["updateAssistantText(text, final, 'tts')"]
        A3["upsertUserTranscript(text, final)"]
        A4["clearMessages()"]
    end
    
    subgraph "useConversationStore State"
        S1["messages: ConversationMessage[]"]
        S2["llmTextStreams: Map<string, string>"]
        S3["ttsTextStreams: Map<string, string>"]
    end
    
    subgraph "Processing Functions"
        P1["filterEmptyMessages()"]
        P2["mergeMessages()"]
        P3["sortByCreatedAt()"]
    end
    
    subgraph "Hook Output"
        H1["usePipecatConversation"]
        H2["textMode: 'llm' | 'tts'"]
        H3["messages (processed)"]
    end
    
    E1 --> A1
    E2 --> A2
    E3 --> A3
    E4 --> A4
    
    A1 --> S1
    A1 --> S2
    A2 --> S1
    A2 --> S3
    A3 --> S1
    A4 --> S1
    A4 --> S2
    A4 --> S3
    
    S1 --> H1
    S2 --> H1
    S3 --> H1
    H2 --> H1
    
    H1 --> P3
    P3 --> P1
    P1 --> P2
    P2 --> H3
```

**State Management**: The `ConversationProvider` maps RTVI events to store actions. The store maintains three key data structures: a `messages` array for conversation history, and two `Map` instances (`llmTextStreams` and `ttsTextStreams`) for accumulating streaming text. The `usePipecatConversation` hook retrieves this state and applies processing functions (`sortByCreatedAt`, `filterEmptyMessages`, `mergeMessages`) to produce a clean message array. The `textMode` parameter determines whether to display LLM-generated or TTS-spoken text.

**Sources**: [package/src/components/ConversationProvider.tsx:38-121](), [package/src/stores/conversationStore.ts:46-111](), [package/src/hooks/usePipecatConversation.ts:84-117]()

## Connection State Mapping

```mermaid
graph LR
    subgraph "TransportState (RTVI)"
        T1["'ready'"]
        T2["'authenticating'"]
        T3["'authenticated'"]
        T4["'connecting'"]
        T5["'connected'"]
        T6["'disconnected'"]
        T7["'error'"]
    end
    
    subgraph "PipecatConnectionState (Simplified)"
        S1["'connected'"]
        S2["'connecting'"]
        S3["'disconnected'"]
    end
    
    subgraph "Boolean Flags"
        B1["isConnected: true"]
        B2["isConnecting: true"]
        B3["isDisconnected: true"]
    end
    
    T1 --> S1
    T2 --> S2
    T3 --> S2
    T4 --> S2
    T5 --> S2
    T6 --> S3
    T7 --> S3
    
    S1 --> B1
    S2 --> B2
    S3 --> B3
```

**Connection State Mapping**: The `usePipecatConnectionState` hook simplifies the complex `TransportState` enum from the Pipecat SDK into three states: `"connected"`, `"connecting"`, and `"disconnected"`. The `deriveState` function at [package/src/hooks/usePipecatConnectionState.ts:30-42]() performs this mapping. The hook also provides boolean flags (`isConnected`, `isConnecting`, `isDisconnected`) for convenient UI control.

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:30-96]()

## Hook Integration Patterns

The Voice UI Kit supports multiple integration patterns depending on developer requirements.

### Pattern 1: Using PipecatAppBase

When using `PipecatAppBase`, all providers are automatically configured:

```tsx
// All providers configured automatically
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: "/api/offer" }}
>
  <YourComponent />
</PipecatAppBase>

// Inside YourComponent:
const { isConnected } = usePipecatConnectionState();
const { messages } = usePipecatConversation();
```

**Sources**: [package/src/components/PipecatAppBase.tsx](), [docs/content/docs/hooks/PipecatAppBase.mdx:28-102]()

### Pattern 2: Manual Provider Setup

For advanced scenarios requiring custom configuration:

```tsx
// Manual provider hierarchy
<ThemeProvider>
  <PipecatClientProvider client={customClient}>
    <ConversationProvider>
      <YourComponent />
    </ConversationProvider>
  </PipecatClientProvider>
</ThemeProvider>
```

**Sources**: [package/src/components/ConversationProvider.tsx:22-133]()

### Pattern 3: Direct Store Access

For components requiring direct store manipulation:

```tsx
const { messages, addMessage, clearMessages } = useConversationStore();
```

**Sources**: [package/src/stores/conversationStore.ts:127-472]()

## Hook Reference Summary

### usePipecatConnectionState

Provides simplified connection state derived from transport state.

| Export | Description | Location |
|--------|-------------|----------|
| `usePipecatConnectionState()` | Hook function | [package/src/hooks/usePipecatConnectionState.ts:76-96]() |
| `PipecatConnectionState` | Type: `"disconnected" \| "connecting" \| "connected"` | [package/src/hooks/usePipecatConnectionState.ts:11-14]() |
| `PipecatConnectionStateResult` | Return type interface | [package/src/hooks/usePipecatConnectionState.ts:19-28]() |

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:1-97]()

### usePipecatConversation

Provides processed conversation messages and message injection capability.

| Export | Description | Location |
|--------|-------------|----------|
| `usePipecatConversation(options?)` | Hook function | [package/src/hooks/usePipecatConversation.ts:52-124]() |
| `TextMode` | Type: `"llm" \| "tts"` | [package/src/hooks/usePipecatConversation.ts:14]() |
| `useConversation` | Deprecated alias | [package/src/hooks/usePipecatConversation.ts:128]() |

**Sources**: [package/src/hooks/usePipecatConversation.ts:1-130]()

### useConversationStore

Zustand store for conversation state management.

| Export | Description | Location |
|--------|-------------|----------|
| `useConversationStore` | Zustand store hook | [package/src/stores/conversationStore.ts:127]() |
| `ConversationState` | State interface | [package/src/stores/conversationStore.ts:7-44]() |
| Helper functions | `sortByCreatedAt`, `isMessageEmpty`, `filterEmptyMessages`, `mergeMessages` | [package/src/stores/conversationStore.ts:46-111]() |

**Sources**: [package/src/stores/conversationStore.ts:1-473]()

## RTVI Event Mapping

The `ConversationProvider` subscribes to RTVI events and maps them to store actions:

| RTVI Event | Store Action | Purpose |
|------------|--------------|---------|
| `RTVIEvent.Connected` | `clearMessages()` | Reset conversation on new connection |
| `RTVIEvent.BotLlmStarted` | `startAssistantLlmStream()` | Initialize new assistant message |
| `RTVIEvent.BotLlmText` | `updateAssistantText(text, false, "llm")` | Accumulate LLM text |
| `RTVIEvent.BotLlmStopped` | `finalizeLastMessage("assistant")` | Mark LLM stream complete |
| `RTVIEvent.BotTtsStarted` | `addMessage()` (if needed) | Initialize TTS message |
| `RTVIEvent.BotTtsText` | `updateAssistantText(text, false, "tts")` | Accumulate TTS text |
| `RTVIEvent.BotTtsStopped` | `finalizeLastMessage("assistant")` | Mark TTS stream complete |
| `RTVIEvent.UserTranscript` | `upsertUserTranscript(text, final)` | Add/update user message |
| `RTVIEvent.UserStartedSpeaking` | Clear timeout | Cancel empty message cleanup |
| `RTVIEvent.UserStoppedSpeaking` | Schedule cleanup | Remove empty placeholders after 3s |

**Sources**: [package/src/components/ConversationProvider.tsx:38-121]()

## Text Mode Behavior

The `usePipecatConversation` hook supports two text modes for displaying assistant messages:

| Text Mode | Source | Use Case |
|-----------|--------|----------|
| `"llm"` (default) | `llmTextStreams` Map | Display text as generated by LLM, shows complete thoughts |
| `"tts"` | `ttsTextStreams` Map | Display text as spoken by TTS, synchronized with audio |

The text mode determines which stream to render for assistant messages at [package/src/hooks/usePipecatConversation.ts:86-106](). Both streams are maintained simultaneously, allowing real-time switching between modes without data loss.

**Sources**: [package/src/hooks/usePipecatConversation.ts:14-117](), [package/src/types/conversation.ts:14-21]()

## Message Callback System

The conversation store implements a callback registration system for components that need to respond to message updates:

```mermaid
graph LR
    C1["Component 1<br/>registerMessageCallback(id, callback)"]
    C2["Component 2<br/>registerMessageCallback(id, callback)"]
    Store["useConversationStore<br/>messageCallbacks: Map"]
    Action["Store Action<br/>(addMessage, updateLastMessage, etc.)"]
    Notify["callAllMessageCallbacks(callbacks, message)"]
    
    C1 --> Store
    C2 --> Store
    Store --> Action
    Action --> Notify
    Notify --> C1
    Notify --> C2
```

**Callback System**: Components register callbacks using a unique ID (generated via React's `useId`). When any store action modifies messages, the `callAllMessageCallbacks` function at [package/src/stores/conversationStore.ts:114-125]() invokes all registered callbacks with the updated message. The `usePipecatConversation` hook automatically handles registration and cleanup at [package/src/hooks/usePipecatConversation.ts:64-77]().

**Sources**: [package/src/stores/conversationStore.ts:9-18](), [package/src/stores/conversationStore.ts:114-125](), [package/src/stores/conversationStore.ts:133-145](), [package/src/hooks/usePipecatConversation.ts:60-77]()

## Integration with Pipecat SDK

The Voice UI Kit hooks integrate with the Pipecat Client SDK through the following dependencies:

| Package | Purpose | Usage in Voice UI Kit |
|---------|---------|----------------------|
| `@pipecat-ai/client-js` | Core client, RTVI types | `RTVIEvent` enum, `TransportState` type |
| `@pipecat-ai/client-react` | React integration | `usePipecatClient`, `useRTVIClientEvent`, `PipecatClientProvider` |

The `usePipecatConnectionState` hook uses `usePipecatClient` to access the client instance at [package/src/hooks/usePipecatConnectionState.ts:77]() and `useRTVIClientEvent` to subscribe to state changes at [package/src/hooks/usePipecatConnectionState.ts:83-88](). The `ConversationProvider` uses `useRTVIClientEvent` throughout [package/src/components/ConversationProvider.tsx:38-121]() to listen for conversation events.

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:1-3](), [package/src/components/ConversationProvider.tsx:1-8]()

## Export Structure

All hooks and context providers are exported from the main package entry point:

```typescript
// From package/src/index.ts
export * from "@/hooks";  // Exports all hooks
export * from "@/components/ConversationProvider";
export * from "@/components/ThemeProvider";
```

Available hooks exported via `@/hooks`:
- `usePipecatConnectionState` from [package/src/hooks/usePipecatConnectionState.ts]()
- `usePipecatConversation` (and deprecated `useConversation` alias) from [package/src/hooks/usePipecatConversation.ts]()

**Sources**: [package/src/index.ts:1-26]()

---

