<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page TranscriptOverlay · fetched 2026-11-25 -->

# TranscriptOverlay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/01-console/src/app/api/start/route.ts](examples/01-console/src/app/api/start/route.ts)
- [examples/02-components/src/app/components/App.tsx](examples/02-components/src/app/components/App.tsx)
- [examples/02-components/src/app/page.tsx](examples/02-components/src/app/page.tsx)
- [package/package.json](package/package.json)

</details>



The `TranscriptOverlay` component displays real-time speech transcription as an overlay on the UI. It captures and renders speech-to-text output from either the user or the remote bot participant during an active voice conversation session.

This component is part of the conversation UI layer. For displaying full conversation history, see [Conversation](#4.4.1). For text input functionality, see [TextInput](#4.4.2).

**Sources**: [CHANGELOG.md:1-112](), [examples/02-components/src/app/components/App.tsx:1-72]()

---

## Component Overview

`TranscriptOverlay` is a presentation component designed to overlay transcription text on top of other UI elements, typically used to show what the bot or user is saying in real-time during a conversation. The component automatically manages the display and animation of transcript text, fading in new transcriptions and fading them out after a configurable duration.

The component integrates with the Pipecat Client SDK through React hooks to receive real-time transcription events from the RTVI event stream.

```mermaid
graph TB
    subgraph "Component Layer"
        TO["TranscriptOverlay"]
    end
    
    subgraph "Integration Layer"
        Hooks["usePipecatConversation<br/>usePipecatEventStream"]
        Context["PipecatClientProvider"]
    end
    
    subgraph "State Management"
        Store["ConversationStore<br/>(Zustand)"]
    end
    
    subgraph "Pipecat SDK"
        Client["PipecatClient"]
        Events["RTVI Events<br/>UserTranscript<br/>BotTranscript"]
    end
    
    TO --> Hooks
    Hooks --> Context
    Context --> Client
    Client --> Events
    Events --> Store
    Store --> Hooks
    
    TO -.->|renders| Display["Animated Text Overlay"]
```

**Sources**: [examples/02-components/src/app/components/App.tsx:1-72](), [CHANGELOG.md:48]()

---

## Props and Configuration

The `TranscriptOverlay` component accepts the following props:

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `participant` | `"local" \| "remote"` | - | Specifies whether to display transcripts from the local user or the remote bot participant |
| `className` | `string` | - | Additional CSS classes for styling the overlay container |
| `inDuration` | `number` | - | Animation duration in milliseconds for text fade-in (configurable as of v0.3.0) |
| `outDuration` | `number` | - | Animation duration in milliseconds for text fade-out (configurable as of v0.3.0) |
| `displayDuration` | `number` | - | Duration in milliseconds to display the transcript before fading out |

**Sources**: [CHANGELOG.md:48](), [examples/02-components/src/app/components/App.tsx:36-40]()

---

## Usage Patterns

### Basic Usage

The simplest usage displays remote participant (bot) transcripts:

```tsx
import { TranscriptOverlay } from "@pipecat-ai/voice-ui-kit";

<TranscriptOverlay participant="remote" />
```

### Positioned Overlay

The component is typically positioned absolutely or fixed within a container to overlay other UI elements:

```tsx
<div className="relative w-full h-full">
  <PlasmaVisualizer />
  <div className="absolute w-full h-full flex items-center justify-center">
    <TranscriptOverlay
      participant="remote"
      className="max-w-md"
    />
  </div>
</div>
```

This pattern is demonstrated in the components example where the overlay is centered on screen above a plasma visualizer background.

**Sources**: [examples/02-components/src/app/components/App.tsx:29-40]()

### Custom Animation Timing

Developers can control animation behavior by specifying custom durations:

```tsx
<TranscriptOverlay
  participant="remote"
  inDuration={300}
  outDuration={500}
  displayDuration={3000}
/>
```

**Sources**: [CHANGELOG.md:48]()

---

## Integration with Pipecat Client

`TranscriptOverlay` is a connected component that requires the `PipecatClientProvider` context to be present in the component tree. It automatically subscribes to transcript events from the Pipecat Client SDK.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant Client as "PipecatClient"
    participant Hooks as "React Hooks"
    participant Store as "ConversationStore"
    participant TO as "TranscriptOverlay"
    
    Backend->>Client: "UserTranscript Event"
    Backend->>Client: "BotTranscript Event"
    Client->>Hooks: "Event stream update"
    Hooks->>Store: "Update conversation state"
    Store->>TO: "State change"
    TO->>TO: "Trigger fade-in animation"
    
    Note over TO: Display transcript text
    
    TO->>TO: "After displayDuration"
    TO->>TO: "Trigger fade-out animation"
```

The component must be wrapped in `PipecatAppBase` or have `PipecatClientProvider` available in the component tree:

```tsx
import { PipecatAppBase, TranscriptOverlay } from "@pipecat-ai/voice-ui-kit";

<PipecatAppBase transportType="smallwebrtc" connectParams={{...}}>
  {({ client }) => (
    <div>
      <TranscriptOverlay participant="remote" />
    </div>
  )}
</PipecatAppBase>
```

**Sources**: [examples/02-components/src/app/page.tsx:1-38](), [examples/02-components/src/app/components/App.tsx:1-72]()

---

## Participant Selection

The `participant` prop determines which transcript source to display:

### Remote Participant (Bot)

```tsx
<TranscriptOverlay participant="remote" />
```

Displays transcripts of what the bot is saying. This is typically used to show real-time bot speech output, particularly useful when the bot is speaking and you want users to see what's being said before it completes.

### Local Participant (User)

```tsx
<TranscriptOverlay participant="local" />
```

Displays transcripts of what the user is saying. This provides visual feedback of speech recognition as the user speaks into their microphone.

**Sources**: [examples/02-components/src/app/components/App.tsx:36-40]()

---

## Styling and Customization

### Layout and Positioning

The component accepts standard React `className` props for styling. It's designed to be positioned as an overlay:

```tsx
<TranscriptOverlay
  participant="remote"
  className="max-w-md text-center px-4"
/>
```

Common positioning patterns include:
- Centering within a container using flexbox
- Constraining maximum width for readability
- Adding padding for proper spacing

### Responsive Design

The component works well with responsive utility classes:

```tsx
<TranscriptOverlay
  participant="remote"
  className="max-w-sm md:max-w-md lg:max-w-lg"
/>
```

**Sources**: [examples/02-components/src/app/components/App.tsx:36-40]()

---

## Animation Behavior

The component implements a three-phase animation lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Hidden: "Component mounted"
    Hidden --> FadingIn: "New transcript received"
    FadingIn --> Visible: "inDuration elapsed"
    Visible --> FadingOut: "displayDuration elapsed"
    FadingOut --> Hidden: "outDuration elapsed"
    Hidden --> FadingIn: "New transcript received"
```

1. **Fade In**: New transcript text fades in over `inDuration` milliseconds
2. **Display**: Text remains fully visible for `displayDuration` milliseconds
3. **Fade Out**: Text fades out over `outDuration` milliseconds

These durations became configurable in version 0.3.0, allowing developers to fine-tune the visual behavior to match their application's design requirements.

**Sources**: [CHANGELOG.md:48]()

---

## Integration with Other Components

`TranscriptOverlay` is commonly used in combination with other voice UI components:

### With Visualizers

```tsx
<div className="relative h-full">
  <PlasmaVisualizer />
  <div className="absolute inset-0 flex items-center justify-center">
    <TranscriptOverlay participant="remote" className="max-w-md" />
  </div>
</div>
```

### With Control Bars

```tsx
<main className="flex flex-col h-full">
  <div className="relative flex-1">
    <TranscriptOverlay participant="remote" />
  </div>
  <ControlBar>
    <UserAudioControl />
  </ControlBar>
</main>
```

**Sources**: [examples/02-components/src/app/components/App.tsx:29-52]()

---

## State Management

The component derives its state from the `ConversationStore`, which is updated by RTVI events flowing through the Pipecat Client SDK. The store maintains separate streams for different types of text content, and `TranscriptOverlay` subscribes to the relevant stream based on the `participant` prop.

```mermaid
graph LR
    subgraph "RTVI Events"
        UT["UserTranscript"]
        BT["BotTranscript"]
    end
    
    subgraph "ConversationStore"
        UTStream["User Transcript<br/>Stream"]
        BTStream["Bot Transcript<br/>Stream"]
    end
    
    subgraph "Components"
        TOLocal["TranscriptOverlay<br/>participant='local'"]
        TORemote["TranscriptOverlay<br/>participant='remote'"]
    end
    
    UT --> UTStream
    BT --> BTStream
    
    UTStream --> TOLocal
    BTStream --> TORemote
```

**Sources**: [CHANGELOG.md:48-56]()

---

## Version History

- **v0.3.0**: Added configurable animation durations (`inDuration`, `outDuration`, `displayDuration` props)
- Initial release: Component introduced with fixed animation timings

**Sources**: [CHANGELOG.md:48]()

---

