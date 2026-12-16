<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page ConsoleTemplate · fetched 2026-11-25 -->

# ConsoleTemplate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/01-console/.gitignore](examples/01-console/.gitignore)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/01-console/env.example](examples/01-console/env.example)
- [examples/01-console/eslint.config.mjs](examples/01-console/eslint.config.mjs)
- [examples/01-console/next.config.ts](examples/01-console/next.config.ts)
- [examples/01-console/src/app/page.tsx](examples/01-console/src/app/page.tsx)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [package/src/components/elements/UserScreenControl.tsx](package/src/components/elements/UserScreenControl.tsx)
- [package/src/components/elements/UserVideoControl.tsx](package/src/components/elements/UserVideoControl.tsx)
- [package/src/components/panels/InfoPanel.tsx](package/src/components/panels/InfoPanel.tsx)
- [package/src/templates/Console/index.tsx](package/src/templates/Console/index.tsx)

</details>



The `ConsoleTemplate` is a pre-built, full-featured UI component that provides a complete debugging and development interface for voice AI applications. It integrates all major features of the Voice UI Kit into a single, configurable component suitable for testing, benchmarking, and showcasing Pipecat applications.

For building custom UIs with individual components, see [Media Device Components](#4.3). For the underlying client lifecycle manager, see [PipecatAppBase](#4.2). For the compact alternative template, see [WidgetTemplate](#4.1.2).

---

## Component Architecture

The `ConsoleTemplate` follows a wrapper-renderer pattern where it wraps `PipecatAppBase` and renders a complete UI based on the connection state.

```mermaid
graph TB
    App["Application Code"]
    CT["ConsoleTemplate"]
    PAB["PipecatAppBase"]
    CUI["ConsoleUI"]
    
    subgraph "Panel Components"
        BotAudioPanel["BotAudioPanel"]
        BotVideoPanel["BotVideoPanel"]
        ConversationPanel["ConversationPanel"]
        InfoPanel["InfoPanel"]
        EventsPanel["EventsPanel"]
    end
    
    subgraph "Media Controls"
        UserAudioControl["UserAudioControl"]
        UserVideoControl["UserVideoControl"]
        UserScreenControl["UserScreenControl"]
    end
    
    subgraph "UI Elements"
        ConnectButton["ConnectButton"]
        ClientStatus["ClientStatus"]
        SessionInfo["SessionInfo"]
        ThemeModeToggle["ThemeModeToggle"]
    end
    
    App -->|"renders with props"| CT
    CT -->|"wraps and configures"| PAB
    PAB -->|"render props: {client, error, handleConnect, handleDisconnect}"| CUI
    
    CUI --> BotAudioPanel
    CUI --> BotVideoPanel
    CUI --> ConversationPanel
    CUI --> InfoPanel
    CUI --> EventsPanel
    
    InfoPanel --> UserAudioControl
    InfoPanel --> UserVideoControl
    InfoPanel --> UserScreenControl
    InfoPanel --> ClientStatus
    InfoPanel --> SessionInfo
    
    CUI --> ConnectButton
    CUI --> ThemeModeToggle
```

**Sources:** [package/src/templates/Console/index.tsx:176-219](), [package/src/templates/Console/index.tsx:228-580]()

---

## Component Structure

### Top-Level Wrapper

The `ConsoleTemplate` component accepts configuration props and passes them to `PipecatAppBase`, which handles client initialization, device management, and connection lifecycle.

```mermaid
graph LR
    ConsoleTemplate["ConsoleTemplate<br/>(lines 176-219)"]
    PipecatAppBase["PipecatAppBase<br/>(lines 190-202)"]
    RenderProp["render function<br/>(lines 203-218)"]
    ConsoleUI["ConsoleUI<br/>(lines 228-580)"]
    SpinLoader["SpinLoader<br/>(loading state)"]
    
    ConsoleTemplate -->|"wraps with config"| PipecatAppBase
    PipecatAppBase -->|"children as function"| RenderProp
    RenderProp -->|"if !client"| SpinLoader
    RenderProp -->|"if client"| ConsoleUI
```

**Sources:** [package/src/templates/Console/index.tsx:176-219]()

### Layout Structure

The `ConsoleUI` component renders different layouts for desktop and mobile devices:

#### Desktop Layout (sm breakpoint and above)

```mermaid
graph TB
    Header["Header<br/>Logo, Title, Theme Toggle, Connect Button"]
    Banner["Error Banner<br/>(conditional)"]
    
    subgraph "Vertical Split (ResizablePanelGroup)"
        Top["Top Panel (70% default)"]
        Bottom["Bottom Panel (EventsPanel)"]
    end
    
    subgraph "Top Panel - Horizontal Split"
        BotArea["Bot Media Panel<br/>BotAudioPanel + BotVideoPanel<br/>(26% default, collapsible)"]
        ConvArea["Conversation Panel<br/>ConversationPanel<br/>(47% default)"]
        InfoArea["Info Panel<br/>InfoPanel<br/>(27% default, collapsible)"]
    end
    
    Header --> Banner
    Banner --> Top
    Top --> Bottom
    Top --> BotArea
    Top --> ConvArea
    Top --> InfoArea
```

#### Mobile Layout (below sm breakpoint)

```mermaid
graph TB
    Header["Header<br/>Logo, Theme Toggle, Connect Button"]
    Banner["Error Banner<br/>(conditional)"]
    
    subgraph "Tabs Component"
        TabsList["Tab Navigation Bar<br/>Bot | Conversation | Info | Events"]
        BotTab["Bot Tab<br/>BotAudioPanel + BotVideoPanel"]
        ConvTab["Conversation Tab<br/>ConversationPanel"]
        InfoTab["Info Tab<br/>InfoPanel"]
        EventsTab["Events Tab<br/>EventsPanel"]
    end
    
    Header --> Banner
    Banner --> TabsList
    TabsList --> BotTab
    TabsList --> ConvTab
    TabsList --> InfoTab
    TabsList --> EventsTab
```

**Sources:** [package/src/templates/Console/index.tsx:369-516]() (desktop), [package/src/templates/Console/index.tsx:517-576]() (mobile)

---

## Props Interface

The `ConsoleTemplateProps` interface extends `PipecatBaseProps` and provides extensive configuration options organized into several categories:

### Core Functionality Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `noRTVI` | `boolean` | `false` | Disables RTVI-related functionality |
| `serverRTVIVersion` | `string \| null` | `null` | Specifies RTVI version used by server |
| `noUserAudio` | `boolean` | `false` | Disables user audio input entirely |
| `noUserVideo` | `boolean` | `false` | Disables user video input entirely |
| `noScreenControl` | `boolean` | `false` | Disables screen sharing control |
| `noTextInput` | `boolean` | `false` | Disables text input in conversation |
| `noAudioOutput` | `boolean` | `false` | Disables audio output for bot |
| `noBotAudio` | `boolean` | `false` | Disables audio visualization for bot |
| `noBotVideo` | `boolean` | `true` | Disables video visualization for bot |
| `noAutoInitDevices` | `boolean` | `false` | Disables automatic device initialization |

**Sources:** [package/src/templates/Console/index.tsx:59-81]()

### UI Configuration Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `theme` | `string` | `"system"` | Theme to use for UI |
| `noThemeSwitch` | `boolean` | `false` | Disables theme switcher in header |
| `noLogo` | `boolean` | `false` | Disables logo in header |
| `noSessionInfo` | `boolean` | `false` | Disables session info panel |
| `noStatusInfo` | `boolean` | `false` | Disables status info panel |
| `logoComponent` | `React.ReactNode` | - | Custom logo component for header |

**Sources:** [package/src/templates/Console/index.tsx:82-137]()

### Text Label Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `titleText` | `string` | `"Pipecat Playground"` | Title displayed in header |
| `assistantLabelText` | `string` | `"assistant"` | Label for assistant messages |
| `userLabelText` | `string` | `"user"` | Label for user messages |
| `systemLabelText` | `string` | `"system"` | Label for system messages |

**Sources:** [package/src/templates/Console/index.tsx:93-100]()

### Panel Collapse Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `collapseInfoPanel` | `boolean` | `false` | Collapses info panel by default |
| `collapseMediaPanel` | `boolean` | `false` | Collapses media panel by default |

**Sources:** [package/src/templates/Console/index.tsx:102-105]()

### Advanced Configuration Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `audioCodec` | `string` | `"default"` | Audio codec (SmallWebRTC only) |
| `videoCodec` | `string` | `"default"` | Video codec (SmallWebRTC only) |
| `noConversation` | `boolean` | `false` | Disables conversation panel |
| `noMetrics` | `boolean` | `false` | Disables metrics panel |
| `conversationElementProps` | `Partial<ConversationProps>` | - | Props for Conversation component |
| `onInjectMessage` | `function` | - | Callback receiving injectMessage function |
| `onServerMessage` | `function` | - | Callback receiving server messages |

**Sources:** [package/src/templates/Console/index.tsx:107-166]()

---

## Integrated Panels

### BotAudioPanel

Displays bot audio output with voice visualization. Located in the left panel on desktop.

```mermaid
graph LR
    BotAudioPanel["BotAudioPanel"]
    VoiceVisualizer["VoiceVisualizer"]
    BotAudioTrack["bot audio track"]
    
    BotAudioPanel -->|"renders"| VoiceVisualizer
    VoiceVisualizer -->|"visualizes"| BotAudioTrack
```

**Sources:** [package/src/templates/Console/index.tsx:385-392](), [package/src/templates/Console/index.tsx:529]()

### BotVideoPanel

Displays bot video output when enabled. Located in the left panel below audio on desktop.

**Sources:** [package/src/templates/Console/index.tsx:393-400](), [package/src/templates/Console/index.tsx:530]()

### ConversationPanel

Displays message history and optionally metrics, with text input for sending messages.

```mermaid
graph TB
    ConversationPanel["ConversationPanel"]
    Conversation["Conversation<br/>(message display)"]
    TextInput["TextInput<br/>(send messages)"]
    
    ConversationPanel --> Conversation
    ConversationPanel --> TextInput
```

**Sources:** [package/src/templates/Console/index.tsx:414-424](), [package/src/templates/Console/index.tsx:538-542]()

### InfoPanel

Aggregates status, device controls, and session information. Collapsible on desktop, separate tab on mobile.

```mermaid
graph TB
    InfoPanel["InfoPanel"]
    
    subgraph "Status Section"
        ClientStatus["ClientStatus<br/>(connection state)"]
    end
    
    subgraph "Devices Section"
        UserAudioControl["UserAudioControl"]
        UserVideoControl["UserVideoControl"]
        UserScreenControl["UserScreenControl"]
    end
    
    subgraph "Session Section"
        SessionInfo["SessionInfo<br/>(participant & session IDs)"]
    end
    
    InfoPanel --> ClientStatus
    InfoPanel --> UserAudioControl
    InfoPanel --> UserVideoControl
    InfoPanel --> UserScreenControl
    InfoPanel --> SessionInfo
```

**Sources:** [package/src/templates/Console/index.tsx:491-499](), [package/src/components/panels/InfoPanel.tsx:24-76]()

### EventsPanel

Displays real-time RTVI events for debugging. Located in bottom panel on desktop (collapsible), separate tab on mobile.

**Sources:** [package/src/templates/Console/index.tsx:506-514](), [package/src/templates/Console/index.tsx:554-556]()

---

## Responsive Layout Behavior

### Desktop Layout (≥640px)

The desktop layout uses `ResizablePanelGroup` components to create adjustable panel sizes:

```mermaid
graph TB
    Outer["ResizablePanelGroup<br/>direction='vertical'"]
    TopPanel["ResizablePanel<br/>defaultSize=70, minSize=50"]
    BottomPanel["ResizablePanel<br/>(EventsPanel)<br/>collapsible, minSize=7"]
    
    Inner["ResizablePanelGroup<br/>direction='horizontal'"]
    BotMedia["ResizablePanel<br/>defaultSize=26, minSize=10<br/>collapsible, collapsedSize=8"]
    Conversation["ResizablePanel<br/>defaultSize=47, minSize=30"]
    Info["ResizablePanel<br/>defaultSize=27, minSize=15<br/>collapsible, collapsedSize=4"]
    
    Outer --> TopPanel
    Outer --> BottomPanel
    TopPanel --> Inner
    Inner --> BotMedia
    Inner --> Conversation
    Inner --> Info
```

**Collapse Behavior:**
- When `BotMedia` panel collapses, only icons are shown ([package/src/templates/Console/index.tsx:382-383]())
- When `Info` panel collapses, popover buttons provide access to status, devices, and session info ([package/src/templates/Console/index.tsx:441-489]())
- `EventsPanel` can collapse to hide debug information ([package/src/templates/Console/index.tsx:510-511]())

**Sources:** [package/src/templates/Console/index.tsx:369-516]()

### Mobile Layout (<640px)

The mobile layout uses a `Tabs` component to switch between different views:

| Tab Value | Icon | Content |
|-----------|------|---------|
| `"bot"` | `BotIcon` | BotAudioPanel + BotVideoPanel |
| `"conversation"` | `MessagesSquareIcon` | ConversationPanel |
| `"info"` | `InfoIcon` | InfoPanel |
| `"events"` | `ChevronsLeftRightEllipsisIcon` | EventsPanel |

**Default Tab Selection Logic:**
- If `noBotArea` is true: defaults to `"conversation"` or `"info"`
- Otherwise: defaults to `"bot"`

**Sources:** [package/src/templates/Console/index.tsx:517-576]()

---

## Event Handling

The `ConsoleUI` component subscribes to several RTVI events to maintain state:

```mermaid
graph LR
    RTVI["RTVI Event Stream"]
    
    ParticipantConnected["RTVIEvent.ParticipantConnected"]
    TrackStarted["RTVIEvent.TrackStarted"]
    ServerMessage["RTVIEvent.ServerMessage"]
    BotStarted["RTVIEvent.BotStarted"]
    
    State1["participantId state"]
    State2["sessionId state"]
    Callback["onServerMessage callback"]
    
    RTVI --> ParticipantConnected
    RTVI --> TrackStarted
    RTVI --> ServerMessage
    RTVI --> BotStarted
    
    ParticipantConnected -->|"p.local && p.id"| State1
    TrackStarted -->|"p?.local && p?.id"| State1
    ServerMessage --> Callback
    BotStarted -->|"data.sessionId"| State2
```

**Sources:** [package/src/templates/Console/index.tsx:294-308]()

---

## Usage Examples

### Basic Usage

```tsx
import { ConsoleTemplate, ThemeProvider } from '@pipecat-ai/voice-ui-kit';

export default function App() {
  return (
    <ThemeProvider>
      <div className="w-full h-dvh bg-background">
        <ConsoleTemplate
          transportType="smallwebrtc"
          connectParams={{
            webrtcUrl: '/api/offer',
          }}
        />
      </div>
    </ThemeProvider>
  );
}
```

**Sources:** [examples/01-console/src/app/page.tsx:9-23]()

### Audio-Only Configuration

```tsx
<ConsoleTemplate
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: '/api/offer' }}
  noUserVideo
  noBotVideo
/>
```

**Sources:** [examples/01-console/src/app/page.tsx:13-19]()

### Collapsed Panels by Default

```tsx
<ConsoleTemplate
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: '/api/offer' }}
  collapseInfoPanel
  collapseMediaPanel
/>
```

### Custom Branding

```tsx
<ConsoleTemplate
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: '/api/offer' }}
  titleText="My Voice App"
  logoComponent={<MyCustomLogo />}
  noThemeSwitch
/>
```

### Message Injection Callback

```tsx
function App() {
  const handleInjectMessage = (injectMessage) => {
    // Store reference to inject custom messages
    window.injectMessage = injectMessage;
  };

  return (
    <ConsoleTemplate
      transportType="smallwebrtc"
      connectParams={{ webrtcUrl: '/api/offer' }}
      onInjectMessage={handleInjectMessage}
    />
  );
}
```

**Sources:** [package/src/templates/Console/index.tsx:148-153](), [package/src/templates/Console/index.tsx:284-287]()

---

## Conditional Rendering Logic

The component implements several conditional rendering patterns based on props:

### Panel Visibility

```mermaid
graph TD
    CheckBot["noBotAudio && noBotVideo"]
    CheckConv["noConversation && noMetrics"]
    CheckDevices["noUserAudio && noUserVideo && noScreenControl"]
    CheckInfo["noStatusInfo && noDevices && noSessionInfo"]
    
    RenderBot{"Render Bot Area?"}
    RenderConv{"Render Conversation Panel?"}
    RenderInfo{"Render Info Panel?"}
    
    CheckBot -->|"true: noBotArea=true"| RenderBot
    CheckBot -->|"false"| RenderBot
    CheckConv -->|"true: noConversationPanel=true"| RenderConv
    CheckConv -->|"false"| RenderConv
    CheckDevices -->|"true: noDevices=true"| CheckInfo
    CheckInfo -->|"true: noInfoPanel=true"| RenderInfo
    
    RenderBot -->|"false"| ShowBotPanels["Show BotAudioPanel + BotVideoPanel"]
    RenderBot -->|"true"| HideBotPanels["Hide entire bot area"]
    
    RenderConv -->|"false"| ShowConvPanel["Show ConversationPanel"]
    RenderConv -->|"true"| HideConvPanel["Hide conversation panel"]
    
    RenderInfo -->|"false"| ShowInfoPanel["Show InfoPanel"]
    RenderInfo -->|"true"| HideInfoPanel["Hide info panel"]
```

**Sources:** [package/src/templates/Console/index.tsx:289-292]()

### Collapsed State Popovers

When the `InfoPanel` is collapsed on desktop, individual sections are accessible via popovers:

| Section | Icon | Condition | Content |
|---------|------|-----------|---------|
| Status | `ChevronsLeftRightEllipsisIcon` | `!noStatusInfo` | ClientStatus |
| Devices | `MicIcon` | `!noDevices` | UserAudioControl, UserVideoControl, UserScreenControl |
| Session | `InfoIcon` | `!noSessionInfo` | SessionInfo |

**Sources:** [package/src/templates/Console/index.tsx:441-489]()

---

## Transport-Specific Configuration

### SmallWebRTC Codec Settings

When using `transportType="smallwebrtc"`, the component renders a `SmallWebRTCCodecSetter` to configure audio and video codecs:

```tsx
{transportType === "smallwebrtc" && (
  <SmallWebRTCCodecSetter
    audioCodec={audioCodec}
    transportType={transportType}
    videoCodec={videoCodec}
  />
)}
```

**Sources:** [package/src/templates/Console/index.tsx:312-318]()

---

## Default Configuration

The component defines default configurations for client and transport options:

```typescript
const defaultClientOptions: Partial<PipecatClientOptions> = {
  enableCam: false,
  enableMic: true,
};

const defaultTransportOptions: React.ComponentProps<
  typeof PipecatAppBase
>["transportOptions"] = {};
```

**Sources:** [package/src/templates/Console/index.tsx:168-174]()

These defaults are merged with props passed by the user:

```typescript
const {
  clientOptions = defaultClientOptions,
  transportOptions = defaultTransportOptions,
  transportType = "smallwebrtc",
  // ... other props
} = props;
```

**Sources:** [package/src/templates/Console/index.tsx:177-187]()

---

