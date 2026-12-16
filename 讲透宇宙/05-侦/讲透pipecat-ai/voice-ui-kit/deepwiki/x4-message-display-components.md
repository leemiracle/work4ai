<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page Message Display Components · fetched 2026-11-25 -->

# Message Display Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/TextInput.mdx](docs/content/docs/components/TextInput.mdx)
- [package/src/components/elements/Conversation.tsx](package/src/components/elements/Conversation.tsx)
- [package/src/components/elements/MessageContainer.tsx](package/src/components/elements/MessageContainer.tsx)
- [package/src/components/elements/MessageContent.tsx](package/src/components/elements/MessageContent.tsx)
- [package/src/components/elements/MessageRole.tsx](package/src/components/elements/MessageRole.tsx)
- [package/src/components/elements/TextInput.tsx](package/src/components/elements/TextInput.tsx)
- [package/src/components/elements/index.ts](package/src/components/elements/index.ts)
- [package/src/components/panels/ConversationPanel.tsx](package/src/components/panels/ConversationPanel.tsx)

</details>



## Purpose and Scope

This document describes the low-level components used to render individual messages within conversation interfaces. These components (`MessageContainer`, `MessageContent`, and `MessageRole`) provide the building blocks for displaying message history with role labels, content, timestamps, and thinking indicators. They are primarily consumed by the `Conversation` component (see [Conversation](#4.4.1)) but can also be used directly for custom message display implementations.

For text input functionality, see [TextInput](#4.4.2). For real-time transcription overlays, see [TranscriptOverlay](#4.4.3).

**Sources:** [package/src/components/elements/MessageContainer.tsx](), [package/src/components/elements/MessageContent.tsx](), [package/src/components/elements/MessageRole.tsx]()

---

## Component Architecture

The message display system consists of three hierarchical components that work together to render a complete message. `MessageContainer` is the top-level component that orchestrates the display, while `MessageRole` and `MessageContent` handle specific rendering responsibilities.

### Component Hierarchy

```mermaid
graph TB
    Conversation["Conversation Component<br/>(from 4.4.1)"]
    
    MessageContainer["MessageContainer<br/>package/src/components/elements/MessageContainer.tsx"]
    MessageRole["MessageRole<br/>package/src/components/elements/MessageRole.tsx"]
    MessageContent["MessageContent<br/>package/src/components/elements/MessageContent.tsx"]
    Thinking["Thinking Component<br/>package/src/components/elements/Thinking.tsx"]
    
    ConversationMessage["ConversationMessage<br/>(from @/types/conversation)"]
    ConversationMessagePart["ConversationMessagePart<br/>(part.text, part.final, part.createdAt)"]
    
    Conversation -->|"maps messages.map((message, index) =>"| MessageContainer
    MessageContainer -->|receives| ConversationMessage
    MessageContainer -->|renders| MessageRole
    MessageContainer -->|renders| MessageContent
    
    MessageRole -->|displays| RoleLabel["Role Label<br/>(user/assistant/system)"]
    MessageContent -->|iterates| ConversationMessagePart
    MessageContent -->|conditionally renders| Thinking
    MessageContent -->|renders| Timestamp["Timestamp<br/>(createdAt)"]
    
    ConversationMessage -.->|contains array of| ConversationMessagePart
```

**Sources:** [package/src/components/elements/Conversation.tsx:186-200](), [package/src/components/elements/MessageContainer.tsx]()

### Data Flow

```mermaid
sequenceDiagram
    participant Store as ConversationStore
    participant Conv as Conversation
    participant MC as MessageContainer
    participant MR as MessageRole
    participant MCont as MessageContent
    participant Think as Thinking
    
    Store->>Conv: messages[]
    Conv->>Conv: messages.map((message, index) => ...)
    
    loop For each message
        Conv->>MC: Render with message, labels, classNames
        MC->>MR: Render with role, assistantLabel, clientLabel, systemLabel
        MR-->>MC: Role label element
        MC->>MCont: Render with message.parts[], classNames
        MCont->>MCont: Iterate message.parts
        
        alt parts.length === 0 OR all parts empty
            MCont->>Think: Render thinking indicator
            Think-->>MCont: Thinking animation
        else parts have content
            MCont-->>MCont: Render text parts
        end
        
        MCont->>MCont: Render timestamp from message.createdAt
        MCont-->>MC: Content element
        MC-->>Conv: Complete message element
    end
```

**Sources:** [package/src/components/elements/Conversation.tsx:186-200](), [package/src/components/elements/MessageContainer.tsx:60-79](), [package/src/components/elements/MessageContent.tsx:33-61]()

---

## MessageContainer

`MessageContainer` serves as the wrapper component that combines role display and message content into a single message element. It accepts a `ConversationMessage` object and delegates rendering to `MessageRole` and `MessageContent`.

### Props Interface

| Prop | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `message` | `ConversationMessage` | Yes | - | The message object containing role, parts, and metadata |
| `assistantLabel` | `string` | No | `"assistant"` | Custom label for assistant role |
| `clientLabel` | `string` | No | `"user"` | Custom label for user role |
| `systemLabel` | `string` | No | `"system"` | Custom label for system role |
| `classNames` | `object` | No | `{}` | CSS class overrides for styling |
| `classNames.container` | `string` | No | - | Classes for the container wrapper |
| `classNames.messageContent` | `string` | No | - | Classes passed to MessageContent |
| `classNames.role` | `string` | No | - | Classes passed to MessageRole |
| `classNames.thinking` | `string` | No | - | Classes for thinking indicator |
| `classNames.time` | `string` | No | - | Classes for timestamp display |

**Sources:** [package/src/components/elements/MessageContainer.tsx:6-51]()

### Implementation Structure

The component renders a flexbox container with vertical layout (`flex flex-col gap-2`) that stacks the role label above the content:

```mermaid
graph TB
    Container["div.flex.flex-col.gap-2<br/>(classNames.container)"]
    Role["MessageRole<br/>(role, labels, classNames.role)"]
    Content["MessageContent<br/>(message, classNames)"]
    
    Container --> Role
    Container --> Content
```

**Sources:** [package/src/components/elements/MessageContainer.tsx:60-79]()

### Usage Context

`MessageContainer` is invoked by the `Conversation` component when mapping over the messages array:

```
messages.map((message, index) => (
  <MessageContainer
    key={index}
    message={message}
    assistantLabel={assistantLabel}
    clientLabel={clientLabel}
    systemLabel={systemLabel}
    classNames={{...}}
  />
))
```

**Sources:** [package/src/components/elements/Conversation.tsx:186-201]()

---

## MessageContent

`MessageContent` handles the rendering of message text parts, manages the thinking indicator for empty or pending messages, and displays timestamps. It processes the `message.parts` array to render text content and shows visual feedback when the bot is processing a response.

### Props Interface

| Prop | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `message` | `ConversationMessage` | Yes | - | Message object with parts and createdAt |
| `classNames` | `object` | No | `{}` | CSS class overrides |
| `classNames.messageContent` | `string` | No | - | Classes for content wrapper |
| `classNames.thinking` | `string` | No | - | Classes for thinking indicator |
| `classNames.time` | `string` | No | - | Classes for timestamp |

**Sources:** [package/src/components/elements/MessageContent.tsx:9-31]()

### Message Parts Processing

The component iterates over `message.parts` array where each part contains:
- `text`: The text content (string)
- `final`: Whether this part is complete
- `createdAt`: Timestamp for the part

The rendering logic checks if consecutive parts are both text to insert spacing:

```
parts.map((part, idx) => {
  const nextPart = parts?.[idx + 1] ?? null;
  const isText = typeof part.text === "string";
  const nextIsText = nextPart && typeof nextPart.text === "string";
  return (
    <Fragment key={idx}>
      {isText ? part.text : part.text}
      {isText && nextIsText ? " " : null}
    </Fragment>
  );
})
```

**Sources:** [package/src/components/elements/MessageContent.tsx:37-47]()

### Thinking Indicator Logic

A thinking indicator appears when:
1. The parts array is empty (`parts.length === 0`), OR
2. All parts have empty text content

This provides visual feedback that the bot is processing a response:

```
{parts.length === 0 || parts.every(part => typeof part.text === "string" && part.text.trim() === "") ? (
  <Thinking className={classNames.thinking} />
) : null}
```

**Sources:** [package/src/components/elements/MessageContent.tsx:48-53]()

### Timestamp Display

The component displays a formatted timestamp using the message's `createdAt` field with `toLocaleTimeString()`:

```
<div className={cn("self-end text-xs text-gray-500 mb-1", classNames.time)}>
  {new Date(message.createdAt).toLocaleTimeString()}
</div>
```

The timestamp is positioned at the bottom-right of the message content using `self-end` alignment.

**Sources:** [package/src/components/elements/MessageContent.tsx:54-58]()

---

## MessageRole

`MessageRole` displays the role label (user, assistant, or system) for each message with customizable text and styling. It maps role identifiers to display labels and applies role-specific CSS classes.

### Props Interface

| Prop | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `role` | `"user" \| "assistant" \| "system"` | Yes | - | The message role to display |
| `assistantLabel` | `string` | No | `"assistant"` | Display label for assistant role |
| `clientLabel` | `string` | No | `"user"` | Display label for user role |
| `systemLabel` | `string` | No | `"system"` | Display label for system role |
| `className` | `string` | No | - | Additional CSS classes |

**Sources:** [package/src/components/elements/MessageRole.tsx:4-28]()

### Role Label Mapping

The component uses a memoized map to convert role identifiers to display labels:

```typescript
const roleLabelMap = useMemo(
  () => ({
    user: clientLabel,
    assistant: assistantLabel,
    system: systemLabel,
  }),
  [assistantLabel, clientLabel, systemLabel]
);
```

This allows customization of role labels without changing the underlying role identifiers in the message data structure.

**Sources:** [package/src/components/elements/MessageRole.tsx:51-58]()

### Role-Based Styling

The component applies conditional CSS classes based on the role type:

| Role | CSS Class | Purpose |
|------|-----------|---------|
| `user` | `text-client` | Client/user message color |
| `assistant` | `text-agent` | Assistant/bot message color |
| `system` | `text-subtle` | System message color (de-emphasized) |

Base styles include `font-semibold font-mono text-xs leading-6 w-max` to create a compact, monospace label.

**Sources:** [package/src/components/elements/MessageRole.tsx:60-74]()

---

## Integration with Conversation Component

The message display components are integrated into the `Conversation` component through a mapping operation over the messages array. This section describes the data flow and rendering process.

### Message Rendering Flow

```mermaid
graph LR
    Store["conversationStore.messages[]"]
    Hook["usePipecatConversation({textMode})"]
    Conv["Conversation Component"]
    Map["messages.map((message, index) => ...)"]
    MC["MessageContainer"]
    
    Store -->|Zustand state| Hook
    Hook -->|returns {messages}| Conv
    Conv -->|iterates| Map
    Map -->|for each message| MC
    
    MC -->|props: message, labels, classNames| Render["Rendered Message DOM"]
```

**Sources:** [package/src/components/elements/Conversation.tsx:133](), [package/src/components/elements/Conversation.tsx:186-201]()

### Props Propagation

The `Conversation` component accepts label customization props and class names, which it forwards to each `MessageContainer` instance:

| Conversation Prop | MessageContainer Prop | MessageRole/MessageContent |
|-------------------|----------------------|---------------------------|
| `assistantLabel` | `assistantLabel` | Passed to `MessageRole` |
| `clientLabel` | `clientLabel` | Passed to `MessageRole` |
| `systemLabel` | `systemLabel` | Passed to `MessageRole` |
| `classNames.message` | `classNames.container` | Container styling |
| `classNames.messageContent` | `classNames.messageContent` | Passed to `MessageContent` |
| `classNames.role` | `classNames.role` | Passed to `MessageRole` |
| `classNames.thinking` | `classNames.thinking` | Passed to `MessageContent` |
| `classNames.time` | `classNames.time` | Passed to `MessageContent` |

**Sources:** [package/src/components/elements/Conversation.tsx:12-62](), [package/src/components/elements/Conversation.tsx:186-201]()

### Export Structure

All message display components are exported from the elements index:

```typescript
export * from "./MessageContainer";
export * from "./MessageContent";
export * from "./MessageRole";
```

This allows consumers to import them individually for custom implementations:

```typescript
import { MessageContainer, MessageContent, MessageRole } from "@pipecat-ai/voice-ui-kit";
```

**Sources:** [package/src/components/elements/index.ts:10-12]()

---

