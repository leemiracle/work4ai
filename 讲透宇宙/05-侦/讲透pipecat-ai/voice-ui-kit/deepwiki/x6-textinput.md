<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page TextInput · fetched 2026-11-25 -->

# TextInput

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/content/docs/components/TextInput.mdx](docs/content/docs/components/TextInput.mdx)
- [package/package.json](package/package.json)
- [package/src/components/elements/Conversation.tsx](package/src/components/elements/Conversation.tsx)
- [package/src/components/elements/TextInput.tsx](package/src/components/elements/TextInput.tsx)
- [package/src/components/panels/ConversationPanel.tsx](package/src/components/panels/ConversationPanel.tsx)

</details>



The TextInput component provides a user interface for entering and sending text messages to the Pipecat AI bot. It includes both a connected variant that automatically integrates with the Pipecat Client SDK and a headless variant that accepts all state and callbacks as props for framework-agnostic usage.

For information about displaying received messages, see [Conversation](#4.4.1). For information about real-time transcription display, see [TranscriptOverlay](#4.4.3).

---

## Component Architecture

The TextInput system provides two component variants that share common UI implementation but differ in their integration approach.

```mermaid
graph TB
    subgraph "Component Variants"
        TextInput["TextInput<br/>(Connected Variant)"]
        TextInputComponent["TextInputComponent<br/>(Headless Variant)"]
    end
    
    subgraph "Integration Layer"
        usePipecatConnectionState["usePipecatConnectionState<br/>Connection State Hook"]
        usePipecatClient["usePipecatClient<br/>Client Access Hook"]
        ConversationContext["useConversationContext<br/>Message Injection"]
    end
    
    subgraph "UI Layer"
        InputComponent["Input/Textarea<br/>UI Primitives"]
        Button["Button<br/>Send Button"]
        State["Local State<br/>message, isSending"]
    end
    
    subgraph "External Systems"
        PipecatClient["PipecatClient<br/>sendText()"]
        ConversationStore["ConversationStore<br/>injectMessage()"]
    end
    
    TextInput --> usePipecatConnectionState
    TextInput --> usePipecatClient
    TextInput --> ConversationContext
    TextInput --> TextInputComponent
    
    TextInputComponent --> InputComponent
    TextInputComponent --> Button
    TextInputComponent --> State
    
    usePipecatClient --> PipecatClient
    ConversationContext --> ConversationStore
    
    TextInput -.->|"provides onSend callback"| TextInputComponent
    
    style TextInput fill:#f9f9f9
    style TextInputComponent fill:#f9f9f9
```

**Sources**: [package/src/components/elements/TextInput.tsx:1-211]()

---

## Component Variants

### TextInput (Connected Variant)

The `TextInput` component is the connected variant that automatically integrates with the Pipecat Client SDK. It must be used within a `PipecatClientProvider` context.

**Implementation**: [package/src/components/elements/TextInput.tsx:154-211]()

The connected variant performs the following operations:

1. **Connection State Management**: Uses `usePipecatConnectionState` to determine if the client is connected
2. **Client Access**: Retrieves the Pipecat client instance via `usePipecatClient`
3. **Message Injection**: Accesses `injectMessage` from `useConversationContext` to add user messages to the conversation store
4. **Message Sending**: Calls `client.sendText()` with the message and optional `SendTextOptions`

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `debounceTime` | `number` | `300` | Time in milliseconds to debounce input changes |
| `disabled` | `boolean` | `false` | Whether the input is disabled |
| `sendTextOptions` | `SendTextOptions` | `undefined` | Options for the sendText API call |
| `noInject` | `boolean` | `false` | Prevent user text messages from being injected into conversation state |
| `noConnectedPlaceholder` | `string` | `"Connect to send"` | Placeholder text shown when not connected |
| `onSend` | `(message: string) => void` | `undefined` | Optional callback called after successful send |

**Sources**: [package/src/components/elements/TextInput.tsx:154-211](), [CHANGELOG.md:19-20]()

#### SendTextOptions Interface

The `sendTextOptions` prop accepts an object with the following properties:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `run_immediately` | `boolean` | `true` | Whether to immediately run the bot with the updated context |
| `audio_response` | `boolean` | `true` | Whether the bot should respond with audio (TTS) or text only |

**Sources**: [package/src/components/elements/TextInput.tsx:149-152](), [docs/content/docs/components/TextInput.mdx:123-143]()

### TextInputComponent (Headless Variant)

The `TextInputComponent` is the headless variant that accepts all callbacks and state as props. This allows framework-agnostic usage without requiring Pipecat SDK integration.

**Implementation**: [package/src/components/elements/TextInput.tsx:33-147]()

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `debounceTime` | `number` | `300` | Time in milliseconds to debounce input changes |
| `onSend` | `(message: string) => Promise<void> \| void` | `undefined` | Callback function called when a message is sent |
| `disabled` | `boolean` | `false` | Whether the input is disabled |
| `multiline` | `boolean` | `false` | Whether to use a Textarea instead of Input |
| `buttonLabel` | `React.ReactNode` | `undefined` | Custom label for the send button |
| `buttonIcon` | `React.ReactNode` | `<SendIcon />` | Custom icon for the send button |
| `buttonProps` | `ButtonProps` | `undefined` | Props to pass to the send button |
| `inputProps` | `InputProps` | `undefined` | Props to pass to the input field |
| `classNames` | `object` | `undefined` | Custom CSS classes for container, input, and button |
| `placeholder` | `string` | `"Type message..."` | Placeholder text for the input field |
| `size` | `"sm" \| "md" \| "lg" \| "xl"` | `"md"` | Size of the input and button components |

**Sources**: [package/src/components/elements/TextInput.tsx:15-31](), [package/src/components/elements/TextInput.tsx:33-147]()

---

## Message Flow and State Management

The following diagram illustrates how messages flow from user input through the component to the Pipecat backend and conversation store.

```mermaid
sequenceDiagram
    participant User
    participant TextInput
    participant TextInputComponent
    participant ConversationStore
    participant PipecatClient
    participant Backend
    
    User->>TextInput: Type message
    TextInput->>TextInputComponent: onChange event
    TextInputComponent->>TextInputComponent: Update local state
    
    User->>TextInput: Press Enter
    TextInput->>TextInputComponent: handleKeyDown
    TextInputComponent->>TextInputComponent: Clear debounce timer
    
    TextInputComponent->>TextInput: onSend callback
    
    alt noInject = false
        TextInput->>ConversationStore: injectMessage()<br/>{role: "user", parts: [{text, final: true}]}
        ConversationStore-->>ConversationStore: Update messages array
    end
    
    TextInput->>PipecatClient: sendText(message, options)
    PipecatClient->>Backend: Send text via WebRTC
    Backend-->>PipecatClient: Acknowledgment
    
    TextInput->>TextInput: Optional onSend callback
    TextInput->>TextInputComponent: Clear message state
    TextInputComponent->>TextInputComponent: Refocus input
```

**Sources**: [package/src/components/elements/TextInput.tsx:172-200](), [package/src/components/elements/TextInput.tsx:50-75]()

---

## Input Handling and Debouncing

The TextInputComponent implements debouncing and focus management to optimize user experience.

```mermaid
graph TB
    subgraph "Input Event Handling"
        onChange["onChange Event"]
        updateState["Update message state"]
        startDebounce["Start/Reset debounce timer"]
        
        onChange --> updateState
        updateState --> startDebounce
    end
    
    subgraph "Send Trigger Events"
        enterKey["Enter Key Press"]
        buttonClick["Send Button Click"]
        clearDebounce["Clear debounce timer"]
        
        enterKey --> clearDebounce
        buttonClick --> clearDebounce
    end
    
    subgraph "Send Process"
        validate["Validate:<br/>- Message not empty<br/>- Not already sending<br/>- Not disabled"]
        setSending["Set isSending = true"]
        callOnSend["Call onSend callback"]
        clearMessage["Clear message state"]
        refocus["Refocus input"]
        resetSending["Set isSending = false"]
        
        clearDebounce --> validate
        validate -->|valid| setSending
        setSending --> callOnSend
        callOnSend -->|success| clearMessage
        clearMessage --> resetSending
        resetSending --> refocus
        callOnSend -->|error| resetSending
    end
    
    style validate fill:#f9f9f9
    style callOnSend fill:#f9f9f9
```

**Implementation Details**:

- **Debounce Timer**: A timeout reference is maintained at [package/src/components/elements/TextInput.tsx:47]() and reset on every input change [package/src/components/elements/TextInput.tsx:77-93]()
- **Enter Key Handling**: When Enter is pressed (without Shift in multiline mode), the debounce timer is immediately cleared and the message is sent [package/src/components/elements/TextInput.tsx:101-112]()
- **Focus Management**: After a successful send, the input is automatically refocused [package/src/components/elements/TextInput.tsx:68-75]()
- **Error Handling**: If the send operation fails, the message remains in the input field and the user can retry [package/src/components/elements/TextInput.tsx:58-61]()

**Sources**: [package/src/components/elements/TextInput.tsx:47-112]()

---

## Integration with Pipecat Client SDK

The connected `TextInput` variant integrates with the Pipecat Client SDK through hooks and context providers.

```mermaid
graph TB
    subgraph "TextInput Component"
        TextInput["TextInput"]
        handleSend["handleSend Function"]
    end
    
    subgraph "Hooks"
        usePipecatConnectionState["usePipecatConnectionState<br/>→ isConnected"]
        usePipecatClient["usePipecatClient<br/>→ client"]
        useConversationContext["useConversationContext<br/>→ injectMessage"]
    end
    
    subgraph "Context Providers"
        PipecatClientProvider["PipecatClientProvider<br/>Wraps App"]
        ConversationProvider["ConversationProvider<br/>Provides Conversation State"]
    end
    
    subgraph "External Systems"
        PipecatClient["PipecatClient Instance"]
        ConversationStore["ConversationStore<br/>Zustand Store"]
    end
    
    TextInput --> usePipecatConnectionState
    TextInput --> usePipecatClient
    TextInput --> useConversationContext
    
    usePipecatConnectionState --> PipecatClientProvider
    usePipecatClient --> PipecatClientProvider
    useConversationContext --> ConversationProvider
    
    PipecatClientProvider --> PipecatClient
    ConversationProvider --> ConversationStore
    
    handleSend -->|"1. Validate isConnected"| usePipecatConnectionState
    handleSend -->|"2. Inject message (if !noInject)"| useConversationContext
    handleSend -->|"3. client.sendText()"| usePipecatClient
    handleSend -->|"4. Call onSend callback"| TextInput
```

**Connection State Handling**: The component automatically disables the input when not connected and displays a custom placeholder [package/src/components/elements/TextInput.tsx:205-207]().

**Message Injection**: By default, user messages are injected into the conversation store before being sent to the backend. This can be disabled with the `noInject` prop [package/src/components/elements/TextInput.tsx:180-191]().

**Sources**: [package/src/components/elements/TextInput.tsx:167-200](), [CHANGELOG.md:19]()

---

## UI Components and Rendering

The TextInputComponent renders different UI primitives based on configuration:

```mermaid
graph LR
    subgraph "TextInputComponent"
        Container["Container div<br/>flex flex-row gap-2"]
        InputField["Input Field"]
        SendButton["Send Button"]
    end
    
    subgraph "Input Field Variants"
        Input["Input<br/>(multiline = false)"]
        Textarea["Textarea<br/>(multiline = true)"]
    end
    
    subgraph "Button States"
        ButtonIdle["Icon Only<br/>(default SendIcon)"]
        ButtonLabel["With Label<br/>(custom buttonLabel)"]
        ButtonLoading["Loading State<br/>(isSending = true)"]
    end
    
    Container --> InputField
    Container --> SendButton
    
    InputField -->|"multiline prop"| Input
    InputField -->|"multiline prop"| Textarea
    
    SendButton --> ButtonIdle
    SendButton --> ButtonLabel
    SendButton --> ButtonLoading
    
    Input -->|"size prop"| SizeClasses["sm, md, lg, xl"]
    Textarea -->|"size prop"| SizeClasses
    SendButton -->|"size prop"| SizeClasses
```

**Component Selection**: The input type is dynamically selected based on the `multiline` prop [package/src/components/elements/TextInput.tsx:116]().

**Button Configuration**:
- If no `buttonLabel` is provided, the button renders in icon-only mode with `isIcon={true}` [package/src/components/elements/TextInput.tsx:139]()
- The send icon is hidden when `buttonLabel` is present or when in loading state [package/src/components/elements/TextInput.tsx:142-143]()
- The button is disabled when the message is empty, already sending, or the component is disabled [package/src/components/elements/TextInput.tsx:114]()

**Sources**: [package/src/components/elements/TextInput.tsx:116-145]()

---

## Usage Within Templates

The TextInput component is integrated into the Conversation component and templates.

```mermaid
graph TB
    subgraph "Templates"
        ConsoleTemplate["ConsoleTemplate"]
    end
    
    subgraph "Panels"
        ConversationPanel["ConversationPanel"]
    end
    
    subgraph "Components"
        Conversation["Conversation Component"]
        TextInput["TextInput Component"]
    end
    
    ConsoleTemplate -->|"noTextInput prop"| ConversationPanel
    ConversationPanel -->|"noTextInput prop"| Conversation
    Conversation -->|"conditional render"| TextInput
    
    Conversation -->|"renders if !noTextInput"| TextInputWrapper["div.p-3.border-t"]
    TextInputWrapper --> TextInput
```

**Conditional Rendering**: The Conversation component conditionally renders the TextInput based on the `noTextInput` prop [package/src/components/elements/Conversation.tsx:162-170]().

**Styling**: The TextInput is wrapped in a container with padding and a top border [package/src/components/elements/Conversation.tsx:163-169]().

**Prop Cascading**: The `noTextInput` prop cascades from ConsoleTemplate → ConversationPanel → Conversation [package/src/components/panels/ConversationPanel.tsx:42](), [package/src/components/panels/ConversationPanel.tsx:94-96]().

**Sources**: [package/src/components/elements/Conversation.tsx:162-170](), [package/src/components/panels/ConversationPanel.tsx:42](), [package/src/components/panels/ConversationPanel.tsx:94-96](), [CHANGELOG.md:18]()

---

## Keyboard Interaction

The component implements keyboard shortcuts for efficient message sending:

| Key Combination | Behavior | Mode |
|----------------|----------|------|
| `Enter` | Send message | Single-line input |
| `Enter` | Send message | Multiline input |
| `Shift + Enter` | Insert newline | Multiline input only |

**Implementation**: The `handleKeyDown` function checks for Enter key presses. When Enter is pressed without Shift, it prevents the default behavior and sends the message [package/src/components/elements/TextInput.tsx:101-112]().

**Sources**: [package/src/components/elements/TextInput.tsx:101-112]()

---

## Customization Options

The component provides extensive customization through props:

### CSS Class Customization

```typescript
classNames={{
  container: "custom-container-classes",
  input: "custom-input-classes",
  button: "custom-button-classes"
}}
```

The `classNames` prop accepts custom CSS classes for three elements [package/src/components/elements/TextInput.tsx:24-28]():
- `container`: The outer flex container
- `input`: The input or textarea element
- `button`: The send button

### Button Customization

The send button can be customized in multiple ways:
- **Custom Icon**: Replace the default SendIcon with any React node [package/src/components/elements/TextInput.tsx:40]()
- **Custom Label**: Display text instead of or alongside the icon [package/src/components/elements/TextInput.tsx:39]()
- **Button Props**: Pass additional props to the button via `buttonProps` [package/src/components/elements/TextInput.tsx:22]()

### Size Variants

The component supports four size variants that apply to both the input and button [package/src/components/elements/TextInput.tsx:30]():
- `sm`: Small size
- `md`: Medium size (default)
- `lg`: Large size
- `xl`: Extra large size

**Sources**: [package/src/components/elements/TextInput.tsx:15-31](), [package/src/components/elements/TextInput.tsx:118-145]()

---

## Version History

Key changes to the TextInput component across releases:

| Version | Changes |
|---------|---------|
| 0.6.0 | Added `noInject` prop and `onSend` callback to TextInput |
| 0.3.0 | Added message injection capabilities via `injectMessage` function |
| 0.2.2 | Initial addition of `TextInputComponent` and `TextInput` |

**Sources**: [CHANGELOG.md:19-20](), [CHANGELOG.md:54](), [CHANGELOG.md:63]()

---

