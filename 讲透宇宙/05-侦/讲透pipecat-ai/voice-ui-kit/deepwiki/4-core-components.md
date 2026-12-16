<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · page 4 Core Components · fetched 2026-11-25 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package/package.json](package/package.json)
- [package/src/components/elements/MessageContainer.tsx](package/src/components/elements/MessageContainer.tsx)
- [package/src/components/elements/MessageContent.tsx](package/src/components/elements/MessageContent.tsx)
- [package/src/components/elements/MessageRole.tsx](package/src/components/elements/MessageRole.tsx)
- [package/src/components/elements/index.ts](package/src/components/elements/index.ts)

</details>



This page provides an overview of the Voice UI Kit component library architecture, explaining the categorization system that distinguishes between templates, connected components, headless components, and UI primitives. It describes how these component types serve different integration needs and work together to provide flexible voice UI implementations.

For detailed documentation of individual components, see the subsections: [Templates](#4.1), [PipecatAppBase](#4.2), [Media Device Components](#4.3), [Conversation Components](#4.4), [Panel Components](#4.5), [Visualizers](#4.6), and [UI Primitives](#4.7). For information about the integration patterns that use these components, see [Integration Patterns](#3.1). For styling and theming capabilities, see [Styling & Theming](#6).

## Component Architecture

The Voice UI Kit organizes components into a layered architecture where higher-level abstractions build upon lower-level primitives. This design enables developers to choose their preferred level of abstraction, from complete pre-built templates to granular headless components.

### Layered Component Structure

```mermaid
graph TB
    subgraph "Layer 1: Templates"
        ConsoleTemplate["ConsoleTemplate"]
        WidgetTemplate["WidgetTemplate"]
    end
    
    subgraph "Layer 2: Connected Components"
        UserAudioControl["UserAudioControl"]
        UserVideoControl["UserVideoControl"]
        UserScreenControl["UserScreenControl"]
        Conversation["Conversation"]
        TextInput["TextInput"]
        TranscriptOverlay["TranscriptOverlay"]
    end
    
    subgraph "Layer 3: Headless Components"
        UserAudioComponent["UserAudioComponent"]
        UserVideoComponent["UserVideoComponent"]
        UserScreenComponent["UserScreenComponent"]
        TextInputComponent["TextInputComponent"]
    end
    
    subgraph "Layer 4: UI Primitives"
        Button["Button"]
        Card["Card"]
        Badge["Badge"]
        Dialog["Dialog"]
        Progress["Progress"]
        LED["LED"]
    end
    
    subgraph "Integration Dependencies"
        PipecatClientProvider["PipecatClientProvider"]
        ConversationStore["conversationStore"]
        Hooks["usePipecatConnectionState<br/>usePipecatConversation"]
    end
    
    ConsoleTemplate --> UserAudioControl
    ConsoleTemplate --> UserVideoControl
    ConsoleTemplate --> Conversation
    ConsoleTemplate --> Button
    ConsoleTemplate --> Card
    
    WidgetTemplate --> UserAudioControl
    WidgetTemplate --> Conversation
    
    UserAudioControl --> PipecatClientProvider
    UserVideoControl --> PipecatClientProvider
    Conversation --> ConversationStore
    Conversation --> Hooks
    
    UserAudioComponent -.->|"state via props"| UserAudioControl
    UserVideoComponent -.->|"state via props"| UserVideoControl
    TextInputComponent -.->|"state via props"| TextInput
    
    UserAudioControl --> Button
    Conversation --> Card
    TextInput --> Button
```

**Sources:** [CHANGELOG.md:1-112](), [package/src/components/elements/index.ts:1-22]()

### Component Categories

The library provides four distinct component categories, each serving a different integration pattern:

| Category | Integration Level | Pipecat Dependency | State Management | Example Components |
|----------|------------------|-------------------|-----------------|-------------------|
| **Templates** | Highest | Required via `PipecatAppBase` | Fully managed | `ConsoleTemplate`, `WidgetTemplate` |
| **Connected Components** | High | Required via `PipecatClientProvider` | Automatic via hooks | `UserAudioControl`, `Conversation`, `TextInput` |
| **Headless Components** | Low | None | Manual via props | `UserAudioComponent`, `UserVideoComponent`, `TextInputComponent` |
| **UI Primitives** | Lowest | None | Self-contained | `Button`, `Card`, `Badge`, `Dialog`, `Progress`, `LED` |

**Sources:** [CHANGELOG.md:14-22](), [CHANGELOG.md:62-79]()

## Component Taxonomy

The following diagram maps component categories to their actual exported names in the codebase, showing the complete component taxonomy and file organization.

```mermaid
graph TB
    subgraph "package/src/components"
        subgraph "templates/"
            CT["ConsoleTemplate.tsx"]
            WT["WidgetTemplate.tsx"]
        end
        
        subgraph "elements/"
            subgraph "Media Controls"
                UAC["UserAudioControl.tsx"]
                UVC["UserVideoControl.tsx"]
                USC["UserScreenControl.tsx"]
                UAOC["UserAudioOutputControl.tsx"]
            end
            
            subgraph "Conversation"
                Conv["Conversation.tsx"]
                TI["TextInput.tsx"]
                TO["TranscriptOverlay.tsx"]
                MC["MessageContainer.tsx"]
                MCont["MessageContent.tsx"]
                MR["MessageRole.tsx"]
            end
            
            subgraph "Panels"
                CP["ConversationPanel.tsx"]
                IP["InfoPanel.tsx"]
            end
            
            subgraph "Visualization"
                VV["VoiceVisualizer.tsx"]
            end
            
            subgraph "Support Elements"
                CB["ConnectButton.tsx"]
                CS["ClientStatus.tsx"]
                SI["SessionInfo.tsx"]
                DD["DeviceDropDown.tsx"]
                DS["DeviceSelect.tsx"]
                T["Thinking.tsx"]
            end
        end
        
        subgraph "ui/"
            Button["button.tsx"]
            Card["card.tsx"]
            Badge["badge.tsx"]
            Dialog["dialog.tsx"]
            Progress["progress.tsx"]
            LED["led.tsx"]
            Select["select.tsx"]
            DropDown["dropdown-menu.tsx"]
        end
        
        subgraph "webgl/"
            PV["PlasmaVisualizer.tsx"]
        end
        
        PipecatAppBase["PipecatAppBase.tsx"]
    end
    
    Index["package/src/index.ts"]
    WebGLIndex["package/src/webgl.ts"]
    
    CT --> Index
    WT --> Index
    UAC --> Index
    UVC --> Index
    USC --> Index
    Conv --> Index
    TI --> Index
    TO --> Index
    MC --> Index
    MCont --> Index
    MR --> Index
    VV --> Index
    Button --> Index
    Card --> Index
    Badge --> Index
    PipecatAppBase --> Index
    
    PV --> WebGLIndex
```

**Sources:** [package/src/components/elements/index.ts:1-22](), [package/package.json:23-40]()

## Connected vs Headless Component Pattern

Voice UI Kit implements a dual-component pattern for media controls and input components. Each functional component exists in two variants:

### Connected Components

Connected components automatically integrate with the Pipecat Client SDK through React Context. They require `PipecatClientProvider` to be present in the component tree and directly consume client state via hooks.

**Naming Convention:** Standard component name (e.g., `UserAudioControl`, `TextInput`)

**Key Characteristics:**
- Automatic state management via `usePipecatClient()` hook
- Direct access to RTVI event streams
- Simplified API with minimal required props
- Context dependency via `PipecatClientProvider`

**Example Pattern:**
```typescript
// Connected component internally uses hooks
const UserAudioControl = (props) => {
  const client = usePipecatClient();
  const { isMicEnabled } = usePipecatTracks();
  // Component logic uses client directly
};
```

### Headless Components

Headless components accept all state and handlers as props, making them framework-agnostic and fully controllable. They contain no Pipecat SDK dependencies and can be integrated into any state management system.

**Naming Convention:** Component name with `Component` suffix (e.g., `UserAudioComponent`, `TextInputComponent`)

**Key Characteristics:**
- All state passed via props
- No React Context dependencies
- Complete control over state and behavior
- Suitable for custom integration scenarios

**Example Pattern:**
```typescript
// Headless component accepts state as props
const UserAudioComponent = ({
  isMicEnabled,
  onToggleMic,
  devices,
  selectedDevice,
  // ... all state as props
}) => {
  // Component logic uses only props
};
```

**Sources:** [CHANGELOG.md:62-65](), [CHANGELOG.md:76-78]()

## Component Prop Patterns

### Common Prop Patterns

Voice UI Kit components follow consistent prop naming conventions across the library:

| Prop Pattern | Purpose | Example Components |
|--------------|---------|-------------------|
| `no{Feature}` | Feature suppression flags | `noTextInput`, `noMicrophones`, `noSpeakers`, `noIcon`, `noInject` |
| `{feature}Label` | Customizable text labels | `assistantLabel`, `clientLabel`, `microphoneLabel`, `speakerLabel` |
| `classNames` | Granular styling control | Object with keys for sub-elements |
| `on{Action}` | Event callbacks | `onSend`, `onClick`, `onToggle` |
| `deviceDropDownProps` | Nested component configuration | Pass-through props to child components |
| `activeText` / `inactiveText` | State-dependent labels | Toggle button labels |

**Sources:** [CHANGELOG.md:14-22](), [CHANGELOG.md:48-56](), [CHANGELOG.md:76-78]()

### Styling Props Pattern

Most components accept `classNames` as an object for granular styling control of sub-elements:

```typescript
interface ClassNamesPattern {
  container?: string;      // Outer wrapper
  messageContent?: string; // Content area
  role?: string;          // Role label
  thinking?: string;      // Loading state
  time?: string;          // Timestamp
}
```

**Sources:** [package/src/components/elements/MessageContainer.tsx:6-51](), [package/src/components/elements/MessageContent.tsx:9-31]()

## Component Integration Flow

The following diagram illustrates how components integrate with the Pipecat SDK and state management systems, showing the actual hook names and store implementations used in the codebase.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Template as "ConsoleTemplate or<br/>WidgetTemplate"
    participant Connected as "Connected Component<br/>(e.g., UserAudioControl)"
    participant Provider as "PipecatClientProvider"
    participant Hooks as "usePipecatClient()<br/>usePipecatTracks()<br/>usePipecatConnectionState()"
    participant Store as "conversationStore<br/>(Zustand)"
    participant Client as "PipecatClient"
    
    App->>Template: "Render with config"
    Template->>Connected: "Compose components"
    Connected->>Provider: "Access via useContext"
    Provider->>Hooks: "Provide client instance"
    Hooks->>Client: "Subscribe to state"
    Client-->>Hooks: "State updates"
    Hooks-->>Connected: "Re-render with new state"
    
    alt Conversation Components
        Connected->>Store: "Subscribe via useConversationStore"
        Client->>Store: "Update on RTVI events"
        Store-->>Connected: "New messages"
    end
    
    Connected->>Client: "User actions<br/>(toggleMic, sendText)"
    Client->>App: "Execute commands"
```

**Sources:** [package/src/components/elements/UserAudioControl.tsx:1-300](), [package/src/components/elements/Conversation.tsx:1-200](), [package/src/components/elements/TextInput.tsx:1-200]()

## Component Module Exports

The Voice UI Kit exports components through multiple entry points, each serving different needs:

### Main Entry Point (`./dist/index.js`)

The primary export includes all core components:

- **Templates:** `ConsoleTemplate`, `WidgetTemplate`
- **Integration:** `PipecatAppBase`
- **Media Controls:** `UserAudioControl`, `UserVideoControl`, `UserScreenControl`, `UserAudioOutputControl`
- **Conversation:** `Conversation`, `TextInput`, `TranscriptOverlay`, `MessageContainer`, `MessageContent`, `MessageRole`
- **Panels:** `ConversationPanel`, `InfoPanel`
- **Visualizers:** `VoiceVisualizer`
- **UI Elements:** `Button`, `Card`, `Badge`, `Dialog`, `Progress`, `LED`, `Select`, `DropdownMenu`, `Tabs`, `Tooltip`
- **Support:** `ConnectButton`, `ClientStatus`, `SessionInfo`, `DeviceDropDown`, `DeviceSelect`, `Thinking`

### WebGL Entry Point (`./dist/webgl.js`)

Separate export for WebGL-dependent components:

- **Advanced Visualizers:** `PlasmaVisualizer`

This separation prevents bundling the `three` library for applications that don't use WebGL features.

**Sources:** [package/package.json:23-40](), [package/src/components/elements/index.ts:1-22]()

## Component Dependencies

### Internal Dependencies

Components depend on each other in a hierarchical structure:

```mermaid
graph LR
    MessageContainer["MessageContainer"] --> MessageRole["MessageRole"]
    MessageContainer --> MessageContent["MessageContent"]
    MessageContent --> Thinking["Thinking"]
    
    Conversation["Conversation"] --> MessageContainer
    
    UserAudioControl["UserAudioControl"] --> DeviceDropDown["DeviceDropDown"]
    UserAudioControl --> Button["Button"]
    UserAudioControl --> VoiceVisualizer["VoiceVisualizer"]
    
    ConsoleTemplate["ConsoleTemplate"] --> ConversationPanel["ConversationPanel"]
    ConsoleTemplate --> InfoPanel["InfoPanel"]
    
    ConversationPanel --> Conversation
    ConversationPanel --> TextInput["TextInput"]
    
    InfoPanel --> UserAudioControl
    InfoPanel --> UserVideoControl["UserVideoControl"]
    InfoPanel --> UserScreenControl["UserScreenControl"]
```

**Sources:** [package/src/components/elements/MessageContainer.tsx:1-80](), [package/src/components/elements/MessageContent.tsx:1-62]()

### External Dependencies

Components rely on several external libraries:

| Dependency | Purpose | Used By |
|------------|---------|---------|
| `@pipecat-ai/client-js` | Pipecat Client SDK core | Connected components, hooks |
| `@pipecat-ai/client-react` | React integration hooks | `PipecatAppBase`, connected components |
| `@radix-ui/react-*` | Accessible UI primitives | `Dialog`, `Select`, `DropdownMenu`, `Progress`, `Tooltip`, `Tabs` |
| `zustand` | State management | `conversationStore` |
| `lucide-react` | Icon library | UI components |
| `class-variance-authority` | Style variants | UI primitives |
| `tailwind-merge` | Class merging | `cn()` utility |
| `three` | WebGL rendering | `PlasmaVisualizer` (optional) |

**Sources:** [package/package.json:47-80](), [package/package.json:90-107]()

## Component Feature Flags

Many components support feature flags to control their behavior and appearance:

### UserAudioControl Flags

```typescript
interface UserAudioControlProps {
  noMicrophones?: boolean;    // Hide microphone dropdown section
  noSpeakers?: boolean;        // Hide speaker dropdown section
  noIcon?: boolean;            // Hide microphone icon
  noDropdown?: boolean;        // Hide device selection dropdown
  dropdownMenuLabel?: string;  // Customize main dropdown label
}
```

### Conversation Component Flags

```typescript
interface ConversationProps {
  noTextInput?: boolean;  // Hide text input controls
}
```

### TextInput Flags

```typescript
interface TextInputProps {
  noInject?: boolean;  // Prevent auto-injection into conversation state
}
```

### Template Flags

```typescript
interface ConsoleTemplateProps {
  noTextInput?: boolean;     // Hide text input in conversation
  noAudioOutput?: boolean;   // Disable audio output controls
}
```

**Sources:** [CHANGELOG.md:14-22](), [CHANGELOG.md:48-56]()

## Component Lifecycle

Components follow standard React lifecycle patterns with additional considerations for Pipecat Client integration:

### Initialization Sequence

1. **Provider Setup:** `PipecatClientProvider` wraps component tree
2. **Client Creation:** Pipecat Client instance created (via `PipecatAppBase` or manual setup)
3. **Device Initialization:** Media device enumeration and permission requests
4. **Component Mount:** Connected components subscribe to client state
5. **State Synchronization:** Initial state populated from client

### Cleanup Sequence

1. **Component Unmount:** Unsubscribe from client events
2. **Client Disconnect:** Close transport connections
3. **Device Release:** Release media device handles
4. **State Reset:** Clear conversation and connection state

**Sources:** [CHANGELOG.md:26-27](), [CHANGELOG.md:34-37]()

---

