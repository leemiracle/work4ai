<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page Conversation · fetched 2026-11-25 -->

# Conversation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/TextInput.mdx](docs/content/docs/components/TextInput.mdx)
- [docs/content/docs/hooks/usePipecatConversation.mdx](docs/content/docs/hooks/usePipecatConversation.mdx)
- [package/src/components/ConversationProvider.tsx](package/src/components/ConversationProvider.tsx)
- [package/src/components/elements/Conversation.tsx](package/src/components/elements/Conversation.tsx)
- [package/src/components/elements/TextInput.tsx](package/src/components/elements/TextInput.tsx)
- [package/src/components/panels/ConversationPanel.tsx](package/src/components/panels/ConversationPanel.tsx)
- [package/src/hooks/usePipecatConversation.ts](package/src/hooks/usePipecatConversation.ts)
- [package/src/index.ts](package/src/index.ts)
- [package/src/stores/conversationStore.ts](package/src/stores/conversationStore.ts)
- [package/src/types/conversation.ts](package/src/types/conversation.ts)

</details>



The `Conversation` component displays real-time conversation history between users and AI assistants. It integrates with the Pipecat Client SDK to automatically render messages as they stream in from RTVI events, handling both LLM text generation and TTS speech output. The component provides built-in auto-scrolling, connection state displays, and an optional text input field.

For information about the underlying state management, see [Conversation Store](#5.3). For the hook that processes conversation data, see [Conversation Hooks](#5.2). For sending text messages, see [TextInput](#4.4.2).

---

## Component Architecture

The `Conversation` component is a connected component that must be used within a `PipecatClientProvider` and `ConversationProvider` context. It subscribes to conversation state updates and renders them in a scrollable container.

```mermaid
graph TB
    subgraph "Component Layer"
        Conversation["Conversation<br/>(package/src/components/elements/Conversation.tsx)"]
        MessageContainer["MessageContainer<br/>(Individual message renderer)"]
        TextInput["TextInput<br/>(Optional text input field)"]
    end
    
    subgraph "Hook Layer"
        usePipecatConversation["usePipecatConversation<br/>(package/src/hooks/usePipecatConversation.ts)"]
        usePipecatClientTransportState["usePipecatClientTransportState<br/>(@pipecat-ai/client-react)"]
    end
    
    subgraph "State Layer"
        ConversationStore["ConversationStore<br/>(package/src/stores/conversationStore.ts)"]
        ConversationProvider["ConversationProvider<br/>(package/src/components/ConversationProvider.tsx)"]
    end
    
    subgraph "SDK Layer"
        RTVIEvents["RTVI Events<br/>(BotLlmText, UserTranscript, etc.)"]
    end
    
    Conversation -->|"uses"| usePipecatConversation
    Conversation -->|"uses"| usePipecatClientTransportState
    Conversation -->|"renders"| MessageContainer
    Conversation -->|"optionally renders"| TextInput
    
    usePipecatConversation -->|"reads from"| ConversationStore
    usePipecatConversation -->|"provides injectMessage"| ConversationProvider
    
    ConversationProvider -->|"listens to"| RTVIEvents
    ConversationProvider -->|"updates"| ConversationStore
```

**Sources:** [package/src/components/elements/Conversation.tsx:1-264](), [package/src/hooks/usePipecatConversation.ts:1-130](), [package/src/stores/conversationStore.ts:1-473](), [package/src/components/ConversationProvider.tsx:1-144]()

---

## Props Interface

The `Conversation` component accepts a `ConversationProps` interface that configures its behavior and appearance.

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `classNames` | `object` | `{}` | Custom CSS classes for different parts of the component |
| `classNames.container` | `string` | `undefined` | CSS classes for the main container |
| `classNames.message` | `string` | `undefined` | CSS classes for individual message containers |
| `classNames.messageContent` | `string` | `undefined` | CSS classes for message content area |
| `classNames.role` | `string` | `undefined` | CSS classes for role labels |
| `classNames.time` | `string` | `undefined` | CSS classes for timestamp elements |
| `classNames.thinking` | `string` | `undefined` | CSS classes for thinking indicator |
| `noAutoscroll` | `boolean` | `false` | Disable automatic scrolling to bottom when new messages arrive |
| `assistantLabel` | `string` | `"assistant"` | Custom label for assistant messages |
| `clientLabel` | `string` | `"user"` | Custom label for user/client messages |
| `systemLabel` | `string` | `"system"` | Custom label for system messages |
| `textMode` | `"llm" \| "tts"` | `"llm"` | Text mode for displaying assistant messages |
| `noTextInput` | `boolean` | `false` | Disable the text input field at the bottom of the conversation |

**Sources:** [package/src/components/elements/Conversation.tsx:12-62]()

---

## Text Mode: LLM vs TTS

The `textMode` prop controls which text stream is displayed for assistant messages. This is critical because the Pipecat backend generates two separate text streams:

### LLM Mode (`textMode="llm"`)

Displays text as it is generated by the Large Language Model. This provides the fastest user feedback, showing words as the AI generates them, even before they are spoken.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant Provider as "ConversationProvider"
    participant Store as "ConversationStore"
    participant Hook as "usePipecatConversation"
    participant Conversation as "Conversation Component"
    
    Backend->>Provider: "RTVIEvent.BotLlmStarted"
    Provider->>Store: "startAssistantLlmStream()"
    Store->>Store: "Create/update assistant message"
    
    loop "LLM streaming"
        Backend->>Provider: "RTVIEvent.BotLlmText {text: '...'}"
        Provider->>Store: "updateAssistantText(text, false, 'llm')"
        Store->>Store: "Append to llmTextStreams map"
    end
    
    Backend->>Provider: "RTVIEvent.BotLlmStopped"
    Provider->>Store: "finalizeLastMessage('assistant')"
    
    Hook->>Store: "Read llmTextStreams"
    Hook->>Conversation: "messages with LLM text"
    Conversation->>Conversation: "Render messages"
```

### TTS Mode (`textMode="tts"`)

Displays text as it is spoken by the Text-to-Speech system. This stream may lag behind the LLM stream but shows exactly what the user is hearing.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant Provider as "ConversationProvider"
    participant Store as "ConversationStore"
    participant Hook as "usePipecatConversation"
    participant Conversation as "Conversation Component"
    
    Backend->>Provider: "RTVIEvent.BotTtsStarted"
    Provider->>Store: "addMessage({role: 'assistant', ...})"
    
    loop "TTS streaming"
        Backend->>Provider: "RTVIEvent.BotTtsText {text: '...'}"
        Provider->>Store: "updateAssistantText(text, false, 'tts')"
        Store->>Store: "Append to ttsTextStreams map with separator"
    end
    
    Backend->>Provider: "RTVIEvent.BotTtsStopped"
    Provider->>Store: "finalizeLastMessage('assistant')"
    
    Hook->>Store: "Read ttsTextStreams"
    Hook->>Conversation: "messages with TTS text"
    Conversation->>Conversation: "Render messages"
```

The `ConversationStore` maintains separate maps for each stream: `llmTextStreams` and `ttsTextStreams`. The `usePipecatConversation` hook selects the appropriate stream based on the `textMode` parameter.

**Sources:** [package/src/components/elements/Conversation.tsx:50-56](), [package/src/stores/conversationStore.ts:10-12](), [package/src/hooks/usePipecatConversation.ts:84-117](), [package/src/components/ConversationProvider.tsx:42-90](), [package/src/types/conversation.ts:17-20]()

---

## Message Display

The `Conversation` component renders messages using the `MessageContainer` component. Each message is processed through the conversation store's merging and filtering logic before being displayed.

```mermaid
graph LR
    subgraph "Message Processing Pipeline"
        Raw["Raw Messages<br/>from RTVI events"]
        Sort["sortByCreatedAt<br/>(conversationStore.ts:46-51)"]
        Filter["filterEmptyMessages<br/>(conversationStore.ts:61-74)"]
        Merge["mergeMessages<br/>(conversationStore.ts:76-111)"]
        TextStreams["Add Text Streams<br/>(usePipecatConversation.ts:86-109)"]
        Render["Render via<br/>MessageContainer"]
    end
    
    Raw --> Sort
    Sort --> Filter
    Filter --> Merge
    Merge --> TextStreams
    TextStreams --> Render
```

### Message Structure

Messages conform to the `ConversationMessage` interface:

```typescript
interface ConversationMessage {
  role: "user" | "assistant" | "system";
  final?: boolean;
  parts: ConversationMessagePart[];
  createdAt: string;
  updatedAt?: string;
}

interface ConversationMessagePart {
  text: string | ReactNode;
  final: boolean;
  createdAt: string;
}
```

### Rendering Logic

The component maps over the processed messages and renders each one with the `MessageContainer`:

```typescript
// From Conversation.tsx:186-201
{messages.map((message, index) => (
  <MessageContainer
    key={index}
    message={message}
    assistantLabel={assistantLabel}
    clientLabel={clientLabel}
    systemLabel={systemLabel}
    classNames={{...}}
  />
))}
```

**Sources:** [package/src/components/elements/Conversation.tsx:186-201](), [package/src/types/conversation.ts:3-15](), [package/src/stores/conversationStore.ts:46-111](), [package/src/hooks/usePipecatConversation.ts:84-117]()

---

## Auto-Scroll Behavior

The `Conversation` component implements intelligent auto-scrolling that respects user intent. If a user scrolls up to read previous messages, the component will not interrupt them by auto-scrolling to new messages.

```mermaid
graph TB
    subgraph "Auto-Scroll System"
        ScrollRef["scrollRef<br/>(useRef&lt;HTMLDivElement&gt;)"]
        IsScrolledToBottom["isScrolledToBottom<br/>(useRef&lt;boolean&gt;)"]
        
        UpdateScrollState["updateScrollState()<br/>(Conversation.tsx:125-131)"]
        MaybeScrollToBottom["maybeScrollToBottom()<br/>(Conversation.tsx:111-119)"]
        
        ScrollListener["Scroll Event Listener<br/>(Conversation.tsx:149-160)"]
        MessagesEffect["useEffect on messages<br/>(Conversation.tsx:142-146)"]
    end
    
    ScrollRef -->|"tracks scroll container"| UpdateScrollState
    UpdateScrollState -->|"updates"| IsScrolledToBottom
    
    IsScrolledToBottom -->|"checked by"| MaybeScrollToBottom
    MaybeScrollToBottom -->|"scrolls if true"| ScrollRef
    
    ScrollListener -->|"calls on scroll"| UpdateScrollState
    MessagesEffect -->|"calls when messages change"| MaybeScrollToBottom
```

### Implementation Details

The auto-scroll system uses two refs:

1. **`scrollRef`**: References the scrollable div container
2. **`isScrolledToBottom`**: Tracks whether the user is currently viewing the bottom of the conversation

The `updateScrollState` function calculates if the user is at the bottom:

```typescript
// From Conversation.tsx:125-131
const updateScrollState = useCallback(() => {
  if (!scrollRef.current || noAutoscroll) return;
  isScrolledToBottom.current =
    Math.ceil(
      scrollRef.current.scrollHeight - scrollRef.current.scrollTop,
    ) <= Math.ceil(scrollRef.current.clientHeight);
}, [noAutoscroll]);
```

The `maybeScrollToBottom` function only scrolls if the user is already at the bottom:

```typescript
// From Conversation.tsx:111-119
const maybeScrollToBottom = useCallback(() => {
  if (!scrollRef.current) return;
  if (isScrolledToBottom.current) {
    scrollRef.current.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: "smooth",
    });
  }
}, []);
```

### Disabling Auto-Scroll

Set `noAutoscroll={true}` to completely disable auto-scrolling:

```tsx
<Conversation noAutoscroll={true} />
```

**Sources:** [package/src/components/elements/Conversation.tsx:104-160]()

---

## Connection State Display

The `Conversation` component displays different UI states based on the Pipecat client transport state. It prioritizes showing messages over connection states.

```mermaid
stateDiagram-v2
    [*] --> CheckMessages: "Component renders"
    
    CheckMessages --> ShowMessages: "messages.length > 0"
    CheckMessages --> CheckConnecting: "messages.length === 0"
    
    CheckConnecting --> ShowConnecting: "isConnecting === true"
    CheckConnecting --> CheckConnected: "isConnecting === false"
    
    CheckConnected --> ShowNotConnected: "isConnected === false"
    CheckConnected --> ShowWaiting: "isConnected === true"
    
    ShowMessages: "Display message list<br/>+ TextInput"
    ShowConnecting: "Display 'Connecting to agent...'<br/>+ TextInput"
    ShowNotConnected: "Display 'Not connected'<br/>+ TextInput"
    ShowWaiting: "Display 'Waiting for messages...'<br/>+ TextInput"
```

### State Definitions

The component derives connection states from the transport state:

```typescript
// From Conversation.tsx:136-140
const isConnecting =
  transportState === "authenticating" || transportState === "connecting";
const isConnected =
  transportState === "connected" || transportState === "ready";
```

### Priority Order

The component renders UI in this priority order:

1. **Messages exist**: Always show messages if any exist, regardless of connection state [package/src/components/elements/Conversation.tsx:173-207]()
2. **Connecting**: Show "Connecting to agent..." [package/src/components/elements/Conversation.tsx:210-223]()
3. **Not connected**: Show "Not connected to agent" with explanation [package/src/components/elements/Conversation.tsx:225-243]()
4. **Waiting**: Show "Waiting for messages..." [package/src/components/elements/Conversation.tsx:245-256]()

### TextInput Visibility

The optional `TextInput` component is included in all states, allowing users to send messages even when disconnected (though they won't be transmitted until connected).

**Sources:** [package/src/components/elements/Conversation.tsx:102-103](), [package/src/components/elements/Conversation.tsx:136-256]()

---

## Data Flow: RTVI Events to UI

This diagram shows how RTVI events flow from the Pipecat backend through the system to update the Conversation component.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant SDK as "@pipecat-ai/client-js"
    participant Provider as "ConversationProvider"
    participant Store as "ConversationStore<br/>(Zustand)"
    participant Hook as "usePipecatConversation"
    participant Conversation as "Conversation"
    
    Note over Backend,Conversation: "User starts speaking"
    Backend->>SDK: "RTVIEvent.UserStartedSpeaking"
    SDK->>Provider: "useRTVIClientEvent listener"
    Provider->>Provider: "clearTimeout(userStoppedTimeout)"
    
    Backend->>SDK: "RTVIEvent.UserTranscript {text, final}"
    SDK->>Provider: "useRTVIClientEvent listener"
    Provider->>Store: "upsertUserTranscript(text, final)"
    Store->>Store: "Update/create user message"
    Hook->>Store: "Subscribe to messages"
    Store->>Hook: "Filtered & merged messages"
    Hook->>Conversation: "Re-render with new messages"
    
    Note over Backend,Conversation: "Bot responds"
    Backend->>SDK: "RTVIEvent.BotLlmStarted"
    SDK->>Provider: "useRTVIClientEvent listener"
    Provider->>Store: "startAssistantLlmStream()"
    Store->>Store: "Create assistant message placeholder"
    
    Backend->>SDK: "RTVIEvent.BotLlmText {text}"
    SDK->>Provider: "useRTVIClientEvent listener"
    Provider->>Store: "updateAssistantText(text, false, 'llm')"
    Store->>Store: "Append to llmTextStreams map"
    Hook->>Store: "Subscribe to llmTextStreams"
    Store->>Hook: "Messages with LLM text stream"
    Hook->>Conversation: "Re-render with streaming text"
    
    Backend->>SDK: "RTVIEvent.BotLlmStopped"
    SDK->>Provider: "useRTVIClientEvent listener"
    Provider->>Store: "finalizeLastMessage('assistant')"
    Store->>Store: "Mark message as final"
    Hook->>Store: "Subscribe to messages"
    Store->>Hook: "Final message state"
    Hook->>Conversation: "Re-render with final message"
```

### Event Handlers

The `ConversationProvider` registers event handlers for all relevant RTVI events:

| Event | Handler | Action |
|-------|---------|--------|
| `RTVIEvent.Connected` | [ConversationProvider.tsx:38-40]() | `clearMessages()` |
| `RTVIEvent.BotLlmStarted` | [ConversationProvider.tsx:42-46]() | `startAssistantLlmStream()` |
| `RTVIEvent.BotLlmText` | [ConversationProvider.tsx:48-50]() | `updateAssistantText(text, false, "llm")` |
| `RTVIEvent.BotLlmStopped` | [ConversationProvider.tsx:52-54]() | `finalizeLastMessage("assistant")` |
| `RTVIEvent.BotTtsStarted` | [ConversationProvider.tsx:56-74]() | `addMessage()` if needed |
| `RTVIEvent.BotTtsText` | [ConversationProvider.tsx:76-78]() | `updateAssistantText(text, false, "tts")` |
| `RTVIEvent.BotTtsStopped` | [ConversationProvider.tsx:80-90]() | `finalizeLastMessage("assistant")` |
| `RTVIEvent.UserStartedSpeaking` | [ConversationProvider.tsx:92-95]() | Clear timeout |
| `RTVIEvent.UserTranscript` | [ConversationProvider.tsx:97-104]() | `upsertUserTranscript(text, final)` |
| `RTVIEvent.UserStoppedSpeaking` | [ConversationProvider.tsx:106-121]() | Finalize or remove empty message |

**Sources:** [package/src/components/ConversationProvider.tsx:38-121](), [package/src/stores/conversationStore.ts:1-473](), [package/src/hooks/usePipecatConversation.ts:52-123]()

---

## Styling and Customization

The `Conversation` component provides extensive styling customization through the `classNames` prop and uses Tailwind CSS for default styling.

### Default Class Structure

```mermaid
graph TB
    Container["Container<br/>className: 'relative h-full flex flex-col'"]
    ScrollContainer["Scroll Container<br/>className: 'relative flex-1 overflow-y-auto p-4'"]
    MessageWrapper["Message Wrapper<br/>className: 'flex flex-col gap-2'"]
    MessageContainer["MessageContainer<br/>(individual message component)"]
    TextInputWrapper["TextInput Wrapper<br/>className: 'p-3 border-t'"]
    TextInput["TextInput<br/>className: 'items-center'"]
    
    Container --> ScrollContainer
    Container --> TextInputWrapper
    ScrollContainer --> MessageWrapper
    MessageWrapper --> MessageContainer
    TextInputWrapper --> TextInput
```

### Customization Example

```tsx
<Conversation
  classNames={{
    container: "bg-gray-50 rounded-lg shadow-lg",
    message: "p-4 hover:bg-gray-100 transition-colors",
    messageContent: "text-base font-medium",
    role: "text-xs uppercase tracking-wide text-gray-500",
    time: "text-xs text-gray-400",
    thinking: "animate-pulse text-blue-500",
  }}
/>
```

### Custom Labels

Customize the role labels displayed for each message type:

```tsx
<Conversation
  assistantLabel="AI Assistant"
  clientLabel="You"
  systemLabel="System Notice"
/>
```

### Disable Text Input

Remove the text input field from the bottom of the conversation:

```tsx
<Conversation noTextInput={true} />
```

**Sources:** [package/src/components/elements/Conversation.tsx:12-29](), [package/src/components/elements/Conversation.tsx:176-204](), [package/src/components/elements/Conversation.tsx:162-170]()

---

## Usage Examples

### Basic Usage

```tsx
import { Conversation } from "@pipecat-ai/voice-ui-kit";

function MyApp() {
  return (
    <div className="h-96 border rounded-lg">
      <Conversation />
    </div>
  );
}
```

### With Custom Labels and Text Mode

```tsx
<Conversation
  assistantLabel="AI Coach"
  clientLabel="User"
  textMode="tts"
/>
```

### Disabled Auto-Scroll

```tsx
<Conversation
  noAutoscroll={true}
  assistantLabel="Bot"
/>
```

### Custom Styling

```tsx
<Conversation
  classNames={{
    container: "bg-gradient-to-b from-white to-gray-50",
    message: "px-6 py-4 border-b border-gray-200",
    messageContent: "prose prose-sm max-w-none",
    role: "font-bold text-primary-600",
    time: "text-xs italic text-gray-400",
  }}
/>
```

### Without Text Input

```tsx
<Conversation
  noTextInput={true}
  assistantLabel="Assistant"
/>
```

### Integration with ConversationPanel

The `ConversationPanel` component wraps `Conversation` with additional features like metrics and text mode toggle:

```tsx
import { ConversationPanel } from "@pipecat-ai/voice-ui-kit";

<ConversationPanel
  textMode="llm"
  conversationElementProps={{
    assistantLabel: "AI",
    clientLabel: "You",
    classNames: {
      container: "h-full",
    },
  }}
/>
```

**Sources:** [package/src/components/elements/Conversation.tsx:71-82](), [package/src/components/panels/ConversationPanel.tsx:1-113]()

---

## Component Lifecycle

The `Conversation` component is memoized using `React.memo` to prevent unnecessary re-renders when parent components update but props haven't changed.

```mermaid
graph TB
    Mount["Component Mount"]
    Subscribe["Subscribe to Hooks"]
    SetupScroll["Setup Scroll Listeners"]
    Render["Initial Render"]
    
    Update["Props/State Update"]
    CheckMemo["React.memo Check"]
    Rerender["Re-render Component"]
    UpdateScroll["Update Scroll Position"]
    
    Unmount["Component Unmount"]
    Cleanup["Cleanup Scroll Listeners"]
    
    Mount --> Subscribe
    Subscribe --> SetupScroll
    SetupScroll --> Render
    
    Render --> Update
    Update --> CheckMemo
    CheckMemo -->|"Props changed"| Rerender
    CheckMemo -->|"Props unchanged"| Update
    Rerender --> UpdateScroll
    UpdateScroll --> Update
    
    Update --> Unmount
    Unmount --> Cleanup
```

### Optimization

The component uses several optimization strategies:

1. **Memoization**: The entire component is wrapped in `React.memo` [package/src/components/elements/Conversation.tsx:92]()
2. **Callback Memoization**: `maybeScrollToBottom` and `updateScrollState` are wrapped in `useCallback` [package/src/components/elements/Conversation.tsx:111-131]()
3. **Ref-based Tracking**: Uses refs instead of state for scroll position to avoid re-renders [package/src/components/elements/Conversation.tsx:104-105]()

**Sources:** [package/src/components/elements/Conversation.tsx:92-258]()

---

