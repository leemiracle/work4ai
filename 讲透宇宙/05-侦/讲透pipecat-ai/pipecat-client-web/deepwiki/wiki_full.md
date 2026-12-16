# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/package.json](client-js/package.json)
- [client-react/README.md](client-react/README.md)
- [client-react/package.json](client-react/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



The Pipecat Client Web repository provides a client-side SDK for building web applications that interact with Pipecat's real-time AI services. The repository contains TypeScript libraries for managing communication with Pipecat servers, handling media streams, and building UI components.

For detailed information about architecture specifics, see [Architecture](1.1). For a breakdown of individual packages, see [Packages](1.2).

## Repository Structure

The Pipecat Client Web codebase is organized as a monorepo containing two primary packages:

```mermaid
graph TD
    Root["pipecat-client-web (Monorepo)"]
    ClientJS["@pipecat-ai/client-js (Core Library)"]
    ClientReact["@pipecat-ai/client-react (React Components)"]
    
    Root --> ClientJS
    Root --> ClientReact
    ClientReact -.->|"peer dependency"| ClientJS
```

Sources: [package.json:1-21](), [README.md:10-16]()

| Package | Description | Purpose |
|---------|-------------|---------|
| `@pipecat-ai/client-js` | Core JavaScript SDK | Provides the foundational client for communicating with Pipecat servers |
| `@pipecat-ai/client-react` | React component library | Offers React components and hooks for building UI interfaces |

## Core Components

The system revolves around several key components with the `RTVIClient` at its center:

```mermaid
graph TD
    RTVIClient["RTVIClient"]
    Transport["Transport (Abstract)"]
    MessageDispatcher["MessageDispatcher"]
    EventSystem["RTVIEvent System"]
    Config["RTVIClientConfigOption"]
    
    RTVIClient --> Transport
    RTVIClient --> MessageDispatcher
    RTVIClient --> EventSystem
    RTVIClient --> Config
    
    subgraph "@pipecat-ai/client-js"
        RTVIClient
        Transport
        MessageDispatcher
        EventSystem
        Config
        Helpers["LLM/TTS Helpers"]
    end
    
    RTVIClient --> Helpers
```

Sources: [README.md:17-56](), [CHANGELOG.md:10-90]()

The `RTVIClient` class provides methods for:
- Connecting to Pipecat servers
- Managing media streams (audio/video)
- Sending actions to bots
- Handling bot responses
- Managing configuration

## Communication Flow

This diagram illustrates the communication flow between the client application, Pipecat Client SDK, and server:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "RTVIClient"
    participant Trans as "Transport"
    participant Server as "Pipecat Server"
    participant AI as "AI Services"
    
    App->>Client: "new RTVIClient(options)"
    App->>Client: "connect()"
    Client->>Server: "HTTP Connect Request"
    Server-->>Client: "Auth Bundle"
    Client->>Trans: "connect(authBundle)"
    Trans->>Server: "Establish connection"
    Trans->>Server: "sendReadyMessage()"
    Server-->>Trans: "BOT_READY message"
    Trans-->>Client: "Message events"
    Client-->>App: "onBotReady callback/event"
    
    App->>Client: "action(actionData)"
    Client->>Trans: "sendMessage(actionMessage)"
    Trans->>Server: "Send action"
    Server->>AI: "Process with AI"
    AI-->>Server: "AI Response"
    Server-->>Trans: "ACTION_RESPONSE"
    Trans-->>Client: "handleMessage(ACTION_RESPONSE)"
    Client-->>App: "Return action response"
```

Sources: [README.md:77-173](), [client-js/README.md:16-105]()

## Transport System

The SDK requires a transport implementation to handle communication with the server. The transport abstraction is responsible for:

- Establishing and maintaining connections
- Sending and receiving messages
- Managing media streams

```mermaid
graph LR
    Client["RTVIClient"]
    AbstractTransport["Transport (Abstract Class)"]
    DailyTransport["DailyTransport"]
    CustomTransport["CustomTransport"]
    
    Client --> AbstractTransport
    AbstractTransport <|-- DailyTransport
    AbstractTransport <|-- CustomTransport
```

Sources: [README.md:38-56](), [CHANGELOG.md:35-44]()

## React Components and Hooks

The `@pipecat-ai/client-react` package provides React components and hooks for integrating with the SDK:

```mermaid
graph TD
    Provider["RTVIClientProvider"]
    
    Video["RTVIClientVideo"]
    Audio["RTVIClientAudio"]
    MicToggle["RTVIClientMicToggle"]
    CamToggle["RTVIClientCamToggle"]
    Visualizer["VoiceVisualizer"]
    
    UseClient["useRTVIClient"]
    UseEvent["useRTVIClientEvent"]
    UseDevices["useRTVIClientMediaDevices"]
    UseTrack["useRTVIClientMediaTrack"]
    UseTransport["useRTVIClientTransportState"]
    
    Provider --> UseClient
    
    Video --> UseTrack
    Audio --> UseTrack
    
    subgraph "Components"
        Provider
        Video
        Audio
        MicToggle
        CamToggle
        Visualizer
    end
    
    subgraph "Hooks"
        UseClient
        UseEvent
        UseDevices
        UseTrack
        UseTransport
    end
```

Sources: [client-react/README.md:46-234]()

## Event System

The SDK provides a comprehensive event system through the `RTVIEvent` enum:

| Event | Description |
|-------|-------------|
| `RTVIEvent.Connected` | User connected to the session |
| `RTVIEvent.Disconnected` | User disconnected from the session |
| `RTVIEvent.BotConnected` | Bot connected to the session |
| `RTVIEvent.BotDisconnected` | Bot disconnected from the session |
| `RTVIEvent.BotReady` | Bot is ready to interact |
| `RTVIEvent.TransportStateChanged` | Transport state has changed |
| `RTVIEvent.TrackStarted` | Media track has started |
| `RTVIEvent.TrackStopped` | Media track has stopped |
| `RTVIEvent.BotLlmStarted` | Bot LLM response started |
| `RTVIEvent.BotLlmStopped` | Bot LLM response stopped |
| `RTVIEvent.BotTtsStarted` | Bot TTS response started |
| `RTVIEvent.BotTtsStopped` | Bot TTS response stopped |

Sources: [CHANGELOG.md:121-129](), [client-js/README.md:94-105]()

## Basic Usage

To get started with the Pipecat Client Web SDK:

1. Install the required packages:

```bash
npm install @pipecat-ai/client-js
# For React applications
npm install @pipecat-ai/client-react
# Install a transport implementation
npm install @pipecat-ai/daily-transport
```

2. Initialize the client and connect to a bot:

```typescript
import { RTVIClient, RTVIEvent } from "@pipecat-ai/client-js";
import { DailyTransport } from "@pipecat-ai/daily-transport";

const dailyTransport = new DailyTransport();
const rtviClient = new RTVIClient({
  transport: dailyTransport,
  params: {
    baseUrl: "https://your-server-endpoint",
    services: {
      llm: "together",
      tts: "cartesia",
    },
    // Configuration options...
  },
  enableMic: true,
  enableCam: false,
  callbacks: {
    onBotReady: () => {
      console.log("Bot is ready to chat!");
    },
    // Other callbacks...
  },
});

// Connect to the bot
await rtviClient.connect();

// Listen for events
rtviClient.on(RTVIEvent.BotReady, () => {
  console.log("Bot is ready");
});
```

Sources: [README.md:77-173](), [client-js/README.md:16-105]()

3. For React applications, use the provided components and hooks:

```jsx
import { RTVIClientProvider, RTVIClientAudio, useRTVIClient } from "@pipecat-ai/client-react";

function App() {
  return (
    <RTVIClientProvider client={rtviClient}>
      <MyComponent />
      <RTVIClientAudio />
    </RTVIClientProvider>
  );
}

function MyComponent() {
  const client = useRTVIClient();
  return <button onClick={() => client.connect()}>Connect</button>;
}
```

Sources: [client-react/README.md:14-44]()

## Recent Changes

Recent notable changes to the library include:

- Added screen sharing methods (`startScreenShare` and `stopScreenShare`) - [CHANGELOG.md:36-39]()
- The library was renamed from RTVI to Pipecat, with updated package names - [CHANGELOG.md:54-58]()
- Added methods to get and control the underlying transport - [CHANGELOG.md:12-14]()
- Added support for handling fatal transport errors - [CHANGELOG.md:14-15]()

Sources: [CHANGELOG.md:10-60]()

## Related Documentation

For more detailed information about specific aspects of the SDK, refer to the following wiki pages:

- [Architecture](1.1) - Detailed architecture overview
- [Packages](1.2) - Information about the packages in the monorepo
- [Build Process](1.3) - How to build and use the libraries
- [Core JavaScript Client](2) - Documentation of the `@pipecat-ai/client-js` package
- [React Components](3) - Documentation of the `@pipecat-ai/client-react` package
- [Usage Guides](4) - Practical guides for using the library

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/client/logger.ts](client-js/client/logger.ts)
- [client-js/client/rest_helpers.ts](client-js/client/rest_helpers.ts)
- [client-js/client/transport.ts](client-js/client/transport.ts)
- [client-js/package.json](client-js/package.json)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/README.md](client-react/README.md)
- [client-react/package.json](client-react/package.json)
- [package-lock.json](package-lock.json)

</details>



This document describes the high-level architecture of the pipecat-client-web repository, explaining how the core JavaScript client, transport abstraction, RTVI protocol layer, and React integration components work together to enable real-time voice and video AI applications.

For detailed information about individual packages, see [Packages](#1.2). For build system details, see [Build Process](#1.3). For protocol-level message formats, see [RTVI Protocol](#2.4).

## Monorepo Structure

The repository is organized as an npm workspace-based monorepo containing two published packages and shared build infrastructure:

```mermaid
graph TB
    subgraph Root["Root Package (@pipecat-ai/client-web)"]
        RootPkg["package.json<br/>workspaces configuration"]
        BuildTools["Shared Build Tools<br/>- Parcel<br/>- TypeScript<br/>- ESLint"]
    end
    
    subgraph ClientJS["@pipecat-ai/client-js"]
        JSEntry["index.ts"]
        ClientClass["PipecatClient"]
        TransportAbs["Transport (abstract)"]
        MessageDisp["MessageDispatcher"]
        RTVIProto["RTVI Protocol Types"]
    end
    
    subgraph ClientReact["@pipecat-ai/client-react"]
        ReactIndex["src/index.ts"]
        Provider["PipecatClientProvider"]
        Hooks["React Hooks"]
        Components["React Components"]
    end
    
    subgraph External["External (User-Provided)"]
        TransportImpl["Transport Implementation<br/>(e.g., DailyTransport)"]
        BotServer["Pipecat Bot Server<br/>(Python)"]
    end
    
    RootPkg -->|manages| ClientJS
    RootPkg -->|manages| ClientReact
    BuildTools -.->|builds| ClientJS
    BuildTools -.->|builds| ClientReact
    
    ClientReact -->|peer dependency| ClientJS
    ClientReact -->|imports| ClientClass
    
    ClientJS -->|requires at runtime| TransportImpl
    ClientClass -->|uses| TransportAbs
    TransportImpl -.->|implements| TransportAbs
    
    ClientClass <-->|RTVI messages| BotServer
    TransportImpl <-->|media streams| BotServer
```

**Sources:** [package.json:7-12](), [client-js/package.json:1-48](), [client-react/package.json:1-45]()

## Core Client Architecture

The `@pipecat-ai/client-js` package provides the framework-agnostic foundation. Its architecture centers around the `PipecatClient` facade class, which coordinates multiple subsystems:

```mermaid
graph TB
    subgraph UserCode["User Application Code"]
        App["Application<br/>instantiates and calls"]
    end
    
    subgraph PipecatClientClass["PipecatClient Class<br/>(client-js/client/client.ts)"]
        Constructor["constructor()<br/>line 165-361"]
        ConnMethods["Connection Methods<br/>- startBot() line 384<br/>- connect() line 427<br/>- startBotAndConnect() line 461<br/>- disconnect() line 478"]
        DeviceMethods["Device Methods<br/>- initDevices() line 372<br/>- getAllMics/Cams/Speakers()<br/>- updateMic/Cam/Speaker()<br/>- enableMic/Cam() line 553,561"]
        MsgMethods["Messaging Methods<br/>- sendClientMessage() line 590<br/>- sendClientRequest() line 607<br/>- sendText() line 651<br/>- registerFunctionCallHandler() line 622"]
        HandleMsg["handleMessage()<br/>line 670-805"]
    end
    
    subgraph Subsystems["Internal Subsystems"]
        TransportInst["_transport: Transport<br/>line 157"]
        TransportWrapper["_transportWrapper<br/>TransportWrapper line 158"]
        MsgDispatcher["_messageDispatcher<br/>MessageDispatcher line 159"]
        EventEmitter["TypedEmitter<RTVIEvents><br/>extends line 152"]
        Callbacks["_options.callbacks<br/>RTVIEventCallbacks line 155"]
    end
    
    subgraph External["External Components"]
        TransportImpl["Transport Implementation<br/>(user-provided)"]
        BotEndpoint["Bot API Endpoint<br/>/connect"]
        BotWS["Bot WebSocket/WebRTC"]
    end
    
    App -->|creates with| Constructor
    App -->|calls| ConnMethods
    App -->|calls| DeviceMethods
    App -->|calls| MsgMethods
    App -->|listens via .on()| EventEmitter
    
    Constructor -->|instantiates| TransportWrapper
    Constructor -->|wraps callbacks| Callbacks
    ConnMethods -->|uses| TransportInst
    ConnMethods -->|HTTP POST| BotEndpoint
    DeviceMethods -->|delegates to| TransportInst
    MsgMethods -->|queues via| MsgDispatcher
    
    TransportInst -->|implements| TransportImpl
    TransportImpl <-->|streams| BotWS
    TransportImpl -->|calls back| HandleMsg
    HandleMsg -->|resolves| MsgDispatcher
    HandleMsg -->|triggers| Callbacks
    HandleMsg -->|emits| EventEmitter
    
    MsgDispatcher -->|sends via| TransportInst
```

**Sources:** [client-js/client/client.ts:154-808](), [client-js/client/transport.ts:28-179](), [client-js/client/dispatcher.ts]()

### Key Classes and Their Responsibilities

#### PipecatClient

The `PipecatClient` class ([client-js/client/client.ts:154-808]()) serves as the main entry point and facade for all client functionality. It:

- Manages connection lifecycle through `startBot()`, `connect()`, and `disconnect()` methods
- Delegates device access to the Transport implementation
- Dispatches messages through the `MessageDispatcher`
- Implements dual callback/event emission pattern (both `callbacks` object and EventEmitter `.on()` methods)
- Handles incoming RTVI protocol messages via `handleMessage()`

#### Transport (Abstract)

The `Transport` abstract class ([client-js/client/transport.ts:28-128]()) defines the interface for media streaming implementations. It declares methods for:

- Device initialization: `initDevices()`
- Connection management: `connect()`, `disconnect()`
- Device control: `getAllMics()`, `updateMic()`, `enableMic()`, etc.
- Message passing: `sendMessage()`
- Track access: `tracks()`

The `TransportWrapper` ([client-js/client/transport.ts:130-179]()) provides a proxy that prevents direct calls to lifecycle methods, ensuring all state management flows through `PipecatClient`.

#### MessageDispatcher

The `MessageDispatcher` class manages asynchronous request-response correlation for RTVI messages. It:

- Assigns unique IDs to outbound messages
- Maintains a map of pending promises
- Resolves promises when matching responses arrive
- Handles timeouts for requests that don't receive responses
- Supports function call result handling

**Sources:** [client-js/client/client.ts:154-808](), [client-js/client/transport.ts:28-179](), [client-js/client/dispatcher.ts]()

## RTVI Protocol Layer

The RTVI (Real-Time Voice Interface) protocol provides the message format for client-server communication:

```mermaid
graph LR
    subgraph Messages["RTVI Message Types<br/>(client-js/rtvi/messages.ts)"]
        RTVIMsg["RTVIMessage class<br/>line 218-248"]
        MsgType["RTVIMessageType enum<br/>line 21-70"]
        DataTypes["Typed Data Structures<br/>- BotReadyData line 74<br/>- ClientReadyData line 96<br/>- TranscriptData line 117<br/>- LLMFunctionCallData line 170"]
    end
    
    subgraph Events["RTVI Events<br/>(client-js/rtvi/events.ts)"]
        RTVIEvent["RTVIEvent enum"]
        RTVIEvents["RTVIEvents interface"]
    end
    
    subgraph Errors["Error Hierarchy<br/>(client-js/rtvi/errors.ts)"]
        RTVIError["RTVIError"]
        StartBotError["StartBotError"]
        DeviceError["DeviceError"]
        TransportError["TransportError"]
    end
    
    RTVIMsg -->|has type from| MsgType
    RTVIMsg -->|carries| DataTypes
    MsgType -.->|triggers| RTVIEvent
    RTVIError -->|base for| StartBotError
    RTVIError -->|base for| DeviceError
    RTVIError -->|base for| TransportError
```

The protocol defines:
- **Outbound messages**: `CLIENT_READY`, `CLIENT_MESSAGE`, `SEND_TEXT`, `LLM_FUNCTION_CALL_RESULT`
- **Inbound messages**: `BOT_READY`, `SERVER_RESPONSE`, `BOT_LLM_TEXT`, `BOT_TTS_TEXT`, `USER_TRANSCRIPTION`
- **Bidirectional patterns**: Request-response correlation via message IDs

**Sources:** [client-js/rtvi/messages.ts:1-249](), [client-js/rtvi/events.ts](), [client-js/rtvi/errors.ts]()

## Connection and Authentication Flow

The client implements a two-phase connection pattern that separates authentication from transport establishment:

```mermaid
sequenceDiagram
    participant App as Application
    participant PC as PipecatClient
    participant RH as rest_helpers.makeRequest()
    participant API as Bot API<br/>/connect endpoint
    participant Trans as Transport
    participant Bot as Bot Server
    
    Note over App,Bot: Phase 1: Authentication
    App->>PC: startBot(APIRequest)
    PC->>PC: set state = "authenticating"
    PC->>RH: makeRequest(endpoint, data)
    RH->>API: POST with credentials
    API-->>RH: TransportConnectionParams
    RH-->>PC: connection params
    PC->>PC: set state = "authenticated"
    PC->>PC: emit BotStarted event
    
    Note over App,Bot: Phase 2: Transport Connection
    App->>PC: connect(connectionParams)
    PC->>Trans: initDevices()
    Trans-->>PC: devices ready
    PC->>Trans: connect(params)
    Trans->>Bot: WebRTC/WebSocket handshake
    Bot-->>Trans: connection established
    Trans-->>PC: onTrackStarted callbacks
    PC->>Trans: sendReadyMessage()
    Trans->>Bot: CLIENT_READY message
    Bot-->>Trans: BOT_READY message
    Trans-->>PC: handleMessage(BOT_READY)
    PC->>PC: resolve connect() promise
    PC->>PC: emit BotReady event
    
    Note over App,Bot: Alternative: Single Call
    App->>PC: startBotAndConnect(APIRequest)
    Note over PC: internally calls startBot()<br/>then connect()
```

**Sources:** [client-js/client/client.ts:384-472](), [client-js/client/rest_helpers.ts:39-89]()

## Device Management Delegation

Device access is fully delegated to the Transport implementation to support platform-specific media APIs:

```mermaid
graph TB
    subgraph ClientAPI["PipecatClient Device API"]
        InitDev["initDevices()<br/>line 372"]
        GetDevs["getAllMics()<br/>getAllCams()<br/>getAllSpeakers()<br/>lines 517-527"]
        SelectDev["updateMic(id)<br/>updateCam(id)<br/>updateSpeaker(id)<br/>lines 541-551"]
        EnableDev["enableMic(bool)<br/>enableCam(bool)<br/>enableScreenShare(bool)<br/>lines 553-575"]
        DevProps["selectedMic<br/>selectedCam<br/>selectedSpeaker<br/>isMicEnabled<br/>isCamEnabled<br/>lines 529-579"]
    end
    
    subgraph TransportAPI["Transport Abstract Interface"]
        TInitDev["initDevices()"]
        TGetDevs["getAllMics()<br/>getAllCams()<br/>getAllSpeakers()"]
        TSelectDev["updateMic(id)<br/>updateCam(id)<br/>updateSpeaker(id)"]
        TEnableDev["enableMic(bool)<br/>enableCam(bool)<br/>enableScreenShare(bool)"]
        TDevProps["selectedMic<br/>selectedCam<br/>selectedSpeaker<br/>isMicEnabled<br/>isCamEnabled"]
    end
    
    subgraph Implementation["Transport Implementation<br/>(e.g., DailyTransport)"]
        MediaDevices["navigator.mediaDevices"]
        GetUserMedia["getUserMedia()"]
        EnumerateDevices["enumerateDevices()"]
        GetDisplayMedia["getDisplayMedia()"]
        TrackMgmt["MediaStreamTrack<br/>management"]
    end
    
    InitDev -->|delegates| TInitDev
    GetDevs -->|delegates| TGetDevs
    SelectDev -->|delegates| TSelectDev
    EnableDev -->|delegates| TEnableDev
    DevProps -->|reads from| TDevProps
    
    TInitDev -.->|implements| MediaDevices
    TGetDevs -.->|implements| EnumerateDevices
    TSelectDev -.->|implements| GetUserMedia
    TEnableDev -.->|implements| TrackMgmt
    TDevProps -.->|tracks state| TrackMgmt
    
    TrackMgmt -->|triggers| Callbacks["Transport callbacks<br/>onAvailableMicsUpdated<br/>onMicUpdated<br/>onCamUpdated"]
    Callbacks -.->|flow back to| ClientAPI
```

**Sources:** [client-js/client/client.ts:372-579](), [client-js/client/transport.ts:28-128]()

## React Integration Layer

The `@pipecat-ai/client-react` package provides React-specific abstractions on top of the core client:

```mermaid
graph TB
    subgraph Providers["Context Providers"]
        PCProvider["PipecatClientProvider<br/>RTVIClientProvider.tsx<br/>Provides client instance"]
        StateProvider["PipecatClientStateProvider<br/>PipecatClientState.tsx<br/>Manages reactive state"]
    end
    
    subgraph StateAtoms["Jotai Atoms<br/>(PipecatClientState.tsx)"]
        TransportAtom["transportStateAtom"]
        MicAtom["isMicEnabledAtom"]
        CamAtom["isCamEnabledAtom"]
        DeviceAtoms["availableMicsAtom<br/>availableCamsAtom<br/>selectedMicAtom<br/>selectedCamAtom"]
        TrackAtoms["localAudioTrackAtom<br/>localVideoTrackAtom<br/>botAudioTrackAtom<br/>botVideoTrackAtom"]
    end
    
    subgraph Hooks["React Hooks<br/>(src/hooks/)"]
        UseClient["usePipecatClient()"]
        UseEvent["useRTVIClientEvent()"]
        UseTransport["usePipecatClientTransportState()"]
        UseMicControl["usePipecatClientMicControl()"]
        UseCamControl["usePipecatClientCamControl()"]
        UseDevices["usePipecatClientMediaDevices()"]
        UseTrack["usePipecatClientMediaTrack()"]
    end
    
    subgraph Components["React Components<br/>(src/components/)"]
        Audio["PipecatClientAudio"]
        Video["PipecatClientVideo"]
        MicToggle["PipecatClientMicToggle"]
        CamToggle["PipecatClientCamToggle"]
        ScreenToggle["PipecatClientScreenShareToggle"]
        Visualizer["VoiceVisualizer"]
    end
    
    PCProvider -->|provides context| UseClient
    PCProvider -->|enables| UseEvent
    StateProvider -->|provides atoms| TransportAtom
    StateProvider -->|provides atoms| MicAtom
    StateProvider -->|provides atoms| DeviceAtoms
    StateProvider -->|provides atoms| TrackAtoms
    
    UseTransport -->|reads| TransportAtom
    UseMicControl -->|reads/writes| MicAtom
    UseCamControl -->|reads/writes| CamAtom
    UseDevices -->|reads/writes| DeviceAtoms
    UseTrack -->|reads| TrackAtoms
    
    Audio -->|uses| UseTrack
    Video -->|uses| UseTrack
    MicToggle -->|uses| UseMicControl
    CamToggle -->|uses| UseCamControl
    ScreenToggle -->|uses| StateProvider
    Visualizer -->|uses| UseTrack
```

The React integration follows these patterns:

1. **Provider hierarchy**: `PipecatClientProvider` wraps the application and provides the `PipecatClient` instance via React Context
2. **State synchronization**: `PipecatClientStateProvider` subscribes to RTVI events and updates Jotai atoms
3. **Hooks**: Custom hooks provide typed access to state atoms and client methods
4. **Components**: Pre-built components consume hooks for common UI patterns

**Sources:** [client-react/src/RTVIClientProvider.tsx](), [client-react/src/PipecatClientState.tsx](), [client-react/src/index.ts]()

## Message Dispatch and Correlation

The `MessageDispatcher` implements request-response correlation for asynchronous messaging:

```mermaid
graph TB
    subgraph Client["PipecatClient"]
        SendReq["sendClientRequest()<br/>client.ts line 607"]
    end
    
    subgraph Dispatcher["MessageDispatcher<br/>(dispatcher.ts)"]
        DispatchMethod["dispatch(data, type, timeout)<br/>creates promise"]
        PendingMap["_pending Map<br/>messageId -> resolver"]
        ResolveMethod["resolve(message)<br/>finds and resolves promise"]
        RejectMethod["reject(message)<br/>finds and rejects promise"]
        TimeoutHandler["timeout handler<br/>auto-rejects after N ms"]
    end
    
    subgraph Transport["Transport"]
        SendMsg["sendMessage(RTVIMessage)"]
    end
    
    subgraph Bot["Bot Server"]
        ProcessMsg["processes message"]
        SendResp["sends response<br/>with matching ID"]
    end
    
    SendReq -->|calls| DispatchMethod
    DispatchMethod -->|generates ID| RTVIMsg["RTVIMessage with ID"]
    DispatchMethod -->|stores resolver| PendingMap
    DispatchMethod -->|schedules| TimeoutHandler
    DispatchMethod -->|sends via| SendMsg
    SendMsg -->|transmits| ProcessMsg
    ProcessMsg -->|returns| SendResp
    SendResp -.->|received by| HandleMsg["client.handleMessage()"]
    HandleMsg -->|type=SERVER_RESPONSE| ResolveMethod
    HandleMsg -->|type=ERROR_RESPONSE| RejectMethod
    ResolveMethod -->|looks up ID in| PendingMap
    ResolveMethod -->|resolves| Promise["Promise returned to app"]
    RejectMethod -->|looks up ID in| PendingMap
    RejectMethod -->|rejects| Promise
```

**Sources:** [client-js/client/dispatcher.ts](), [client-js/client/client.ts:607-620]()

## Build and Distribution

The monorepo uses a centralized build system:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **npm workspaces** | Package management | [package.json:9-12]() |
| **Parcel** | Bundling and transpilation | [package.json:14-16](), `.parcelrc` |
| **TypeScript** | Type checking | `tsconfig.json` in each package |
| **Jest** | Testing (client-js only) | [client-js/package.json:24-27]() |
| **ESLint** | Code quality | `eslint.config.js` in root |

Each package outputs three formats:
- **CommonJS** (`dist/index.js`): For Node.js and older bundlers
- **ES Modules** (`dist/index.module.js`): For modern bundlers and tree-shaking
- **TypeScript declarations** (`dist/index.d.ts`): For type safety

The build command `npm run build --workspaces` executes tests and builds both packages in dependency order.

**Sources:** [package.json:1-21](), [client-js/package.json:5-7,18-22](), [client-react/package.json:5-7,18-21]()

---

# Page: Packages

# Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/package.json](client-js/package.json)
- [client-react/README.md](client-react/README.md)
- [client-react/package.json](client-react/package.json)
- [package-lock.json](package-lock.json)

</details>



This document describes the two npm packages that comprise the pipecat-client-web monorepo: `@pipecat-ai/client-js` and `@pipecat-ai/client-react`. It covers their purposes, dependency structures, build configurations, and how they relate to each other within the workspace.

For information about the overall architecture and how these packages fit together, see [Architecture](#1.1). For details on the build system, see [Build Process](#1.3).

---

## Monorepo Structure

The pipecat-client-web repository is organized as an npm workspace containing two publishable packages. The root package is private and manages shared build tooling, while the two workspace packages are published to the npm registry.

```mermaid
graph TB
    subgraph Root["Root Package (Private)"]
        RootPkg["@pipecat-ai/client-web<br/>package.json<br/>- workspaces: ['client-js', 'client-react']<br/>- private: true"]
    end
    
    subgraph ClientJS["client-js/"]
        JSPkg["@pipecat-ai/client-js<br/>v1.5.0<br/>package.json"]
        JSSrc["index.ts<br/>(entry point)"]
        JSBuild["dist/<br/>- index.js (CJS)<br/>- index.module.js (ESM)<br/>- index.d.ts (Types)"]
    end
    
    subgraph ClientReact["client-react/"]
        ReactPkg["@pipecat-ai/client-react<br/>v1.1.0<br/>package.json"]
        ReactSrc["src/index.ts<br/>(entry point)"]
        ReactBuild["dist/<br/>- index.js (CJS)<br/>- index.module.js (ESM)<br/>- index.d.ts (Types)"]
    end
    
    RootPkg -->|"workspace"| JSPkg
    RootPkg -->|"workspace"| ReactPkg
    
    JSPkg -->|"source"| JSSrc
    JSSrc -->|"builds to"| JSBuild
    
    ReactPkg -->|"source"| ReactSrc
    ReactSrc -->|"builds to"| ReactBuild
    
    ReactPkg -.->|"peerDependencies<br/>devDependencies"| JSPkg
```

**Sources:** [package-lock.json:7-22](), [client-js/package.json:1-8](), [client-react/package.json:1-8](), [README.md:10-15]()

---

## @pipecat-ai/client-js

The `@pipecat-ai/client-js` package is the core JavaScript/TypeScript SDK for building Pipecat applications. It is framework-agnostic and provides the foundational client implementation, RTVI protocol support, and device management.

### Package Configuration

| Property | Value |
|----------|-------|
| Package Name | `@pipecat-ai/client-js` |
| Version | `1.5.0` |
| License | `BSD-2-Clause` |
| Entry Point (Source) | `index.ts` |
| Main (CJS) | `dist/index.js` |
| Module (ESM) | `dist/index.module.js` |
| Types | `dist/index.d.ts` |

**Sources:** [client-js/package.json:2-8]()

### Dependencies

The client-js package has a focused set of runtime dependencies that provide essential functionality:

| Dependency | Purpose |
|------------|---------|
| `events` | Event emitter polyfill for browser environments |
| `typed-emitter` | Type-safe event emitter wrapper |
| `uuid` | Unique identifier generation for message correlation |
| `bowser` | Browser detection and capability checking |
| `clone-deep` | Deep cloning of configuration objects |
| `@types/events` | TypeScript types for events module |

**Sources:** [client-js/package.json:40-46]()

### Development Dependencies

Development tooling includes testing and linting infrastructure:

```mermaid
graph LR
    ClientJS["@pipecat-ai/client-js"]
    
    Jest["jest<br/>jest-environment-jsdom<br/>ts-jest<br/>@jest/globals<br/>@types/jest"]
    
    ESLint["eslint<br/>eslint-config-prettier<br/>eslint-plugin-simple-import-sort"]
    
    ClientJS -->|"testing"| Jest
    ClientJS -->|"linting"| ESLint
```

**Sources:** [client-js/package.json:28-45]()

### Build Outputs

The package produces three output formats to support different consumption patterns:

1. **CommonJS** (`dist/index.js`) - For Node.js and older bundlers
2. **ES Modules** (`dist/index.module.js`) - For modern bundlers and tree-shaking
3. **Type Declarations** (`dist/index.d.ts`) - For TypeScript consumers

**Sources:** [client-js/package.json:5-7](), [README.md:148-161]()

### Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `jest --silent --passWithNoTests && parcel build --no-cache` | Run tests and build distribution files |
| `dev` | `parcel watch` | Watch mode for development |
| `lint` | `eslint . --report-unused-disable-directives --max-warnings 0` | Lint source files |
| `test` | `jest` | Run test suite |

**Sources:** [client-js/package.json:18-23]()

### Published Files

The npm package includes only essential files:

- `dist/` - Compiled JavaScript and type definitions
- `package.json` - Package metadata
- `README.md` - Documentation

**Sources:** [client-js/package.json:13-17]()

---

## @pipecat-ai/client-react

The `@pipecat-ai/client-react` package wraps the core client-js library with React-specific patterns, providing components, hooks, and context providers for React applications.

### Package Configuration

| Property | Value |
|----------|-------|
| Package Name | `@pipecat-ai/client-react` |
| Version | `1.1.0` |
| License | `BSD-2-Clause` |
| Entry Point (Source) | `src/index.ts` |
| Main (CJS) | `dist/index.js` |
| Module (ESM) | `dist/index.module.js` |
| Types | `dist/index.d.ts` |

**Sources:** [client-react/package.json:2-8]()

### Dependencies

The React package has a minimal dependency footprint:

| Dependency | Purpose |
|------------|---------|
| `jotai` | Atom-based state management for React |

**Sources:** [client-react/package.json:42-44]()

### Peer Dependencies

The package requires both the core client and React to be installed by consumers:

| Peer Dependency | Version Requirement |
|----------------|---------------------|
| `@pipecat-ai/client-js` | `*` (any version) |
| `react` | `>=18` |
| `react-dom` | `>=18` |

**Sources:** [client-react/package.json:37-41]()

### Development Dependencies

```mermaid
graph TB
    ClientReact["@pipecat-ai/client-react"]
    
    ClientJS["@pipecat-ai/client-js<br/>(workspace dependency)"]
    
    React["react<br/>react-dom<br/>@types/react<br/>@types/react-dom"]
    
    ESLint["eslint<br/>eslint-config-prettier<br/>eslint-plugin-react-hooks<br/>eslint-plugin-simple-import-sort<br/>@typescript-eslint/eslint-plugin"]
    
    Build["parcel<br/>typescript"]
    
    ClientReact -->|"devDependencies"| ClientJS
    ClientReact -->|"devDependencies"| React
    ClientReact -->|"linting"| ESLint
    ClientReact -->|"build tooling"| Build
```

**Sources:** [client-react/package.json:23-36]()

### Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `parcel build --no-cache` | Build distribution files |
| `dev` | `parcel watch` | Watch mode for development |
| `lint` | `eslint . --report-unused-disable-directives --max-warnings 0 --ignore-pattern 'dist/'` | Lint source files |

**Sources:** [client-react/package.json:18-22]()

### Published Files

Similar to client-js, the package includes only distribution artifacts:

- `dist/` - Compiled JavaScript and type definitions
- `package.json` - Package metadata
- `README.md` - Documentation

**Sources:** [client-react/package.json:13-17]()

---

## Package Relationships

The two packages have a well-defined dependency relationship where client-react builds upon client-js without creating circular dependencies.

```mermaid
graph TB
    subgraph "External Dependencies"
        NPM["npm Registry"]
        React["react / react-dom<br/>(v18+)"]
    end
    
    subgraph "Workspace Packages"
        ClientJS["@pipecat-ai/client-js<br/><br/>Runtime Dependencies:<br/>- events<br/>- typed-emitter<br/>- uuid<br/>- bowser<br/>- clone-deep"]
        
        ClientReact["@pipecat-ai/client-react<br/><br/>Runtime Dependencies:<br/>- jotai<br/><br/>Peer Dependencies:<br/>- @pipecat-ai/client-js<br/>- react<br/>- react-dom"]
    end
    
    subgraph "Consumer Application"
        UserApp["User Application"]
    end
    
    ClientJS -.->|"published to"| NPM
    ClientReact -.->|"published to"| NPM
    
    ClientReact -->|"peerDependencies"| ClientJS
    ClientReact -->|"peerDependencies"| React
    
    UserApp -->|"imports from"| ClientReact
    UserApp -->|"imports from"| ClientJS
    UserApp -->|"must install"| React
```

**Sources:** [package-lock.json:23-74](), [client-react/package.json:37-44]()

### Dependency Management Strategy

The monorepo uses a specific strategy for managing the relationship between packages:

1. **Workspace Reference**: In [client-react/package.json:24](), the devDependency on `@pipecat-ai/client-js` uses `"*"` to reference the local workspace package during development.

2. **Peer Dependency**: In [client-react/package.json:38-40](), client-js is declared as a peer dependency, requiring consumers to explicitly install both packages.

3. **Version Compatibility**: The `"*"` version specifier for the peer dependency allows any version of client-js to satisfy the requirement, giving consumers flexibility.

**Sources:** [client-react/package.json:24](), [client-react/package.json:37-41]()

---

## Build Configuration

Both packages share a consistent build configuration using Parcel as the bundler.

### Build Targets

Each package generates three outputs:

```mermaid
graph LR
    Source["TypeScript Source<br/>index.ts or src/index.ts"]
    
    Parcel["Parcel Bundler<br/>+ TypeScript Compiler"]
    
    CJS["dist/index.js<br/>(CommonJS)"]
    ESM["dist/index.module.js<br/>(ES Modules)"]
    Types["dist/index.d.ts<br/>(Type Definitions)"]
    
    Source -->|"processed by"| Parcel
    Parcel -->|"generates"| CJS
    Parcel -->|"generates"| ESM
    Parcel -->|"generates"| Types
```

**Sources:** [client-js/package.json:5-8](), [client-react/package.json:5-8]()

### Package.json Entry Points

Both packages declare the same entry point structure:

| Field | Purpose | client-js Value | client-react Value |
|-------|---------|----------------|-------------------|
| `source` | Original TypeScript entry point | `index.ts` | `src/index.ts` |
| `main` | CommonJS entry point | `dist/index.js` | `dist/index.js` |
| `module` | ES Modules entry point | `dist/index.module.js` | `dist/index.module.js` |
| `types` | TypeScript definitions | `dist/index.d.ts` | `dist/index.d.ts` |

**Sources:** [client-js/package.json:5-8](), [client-react/package.json:5-8]()

---

## Version Management

The packages follow independent versioning:

| Package | Current Version | Changelog Location |
|---------|----------------|-------------------|
| `@pipecat-ai/client-js` | `1.5.0` | `client-js/CHANGELOG.md` |
| `@pipecat-ai/client-react` | `1.1.0` | `client-react/CHANGELOG.md` |

The version numbers indicate that client-js is more mature (higher minor version), while client-react has had fewer releases since its initial publication.

**Sources:** [client-js/package.json:3](), [client-react/package.json:3]()

---

## Repository Metadata

Both packages share common repository configuration:

```json
"repository": {
  "type": "git",
  "url": "git+https://github.com/pipecat-ai/pipecat-client-web.git"
}
```

This configuration enables npm to link to the source repository and allows tools to navigate to the package's home on GitHub.

**Sources:** [client-js/package.json:9-12](), [client-react/package.json:9-12]()

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.parcelrc](.parcelrc)
- [client-js/package.json](client-js/package.json)
- [client-react/package.json](client-react/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page documents the build system for the pipecat-client-web monorepo, including the tools, configuration, scripts, and output artifacts used to compile and package the `@pipecat-ai/client-js` and `@pipecat-ai/client-react` npm packages. For information about the overall repository structure, see [Packages](#1.2). For details on the source code architecture, see [Architecture](#1.1).

## Monorepo Structure

The repository uses **npm workspaces** to manage multiple packages from a single root. The root `package.json` defines two workspace packages:

```json
"workspaces": [
  "client-js",
  "client-react"
]
```

The root package is marked as `private: true` and serves only as a build orchestrator. It does not publish to npm. All build tooling dependencies are installed at the root level to ensure consistency across packages.

**Sources:** [package.json:1-20]()

## Build Tools

The build system uses the following primary tools:

| Tool | Version | Purpose | Scope |
|------|---------|---------|-------|
| **Parcel** | 2.13.2 (root), 2.12.0 (client-react) | Bundling and code generation | All packages |
| **TypeScript** | 5.8.3 (root), 5.2.2 (client-react) | Type checking and transpilation | All packages |
| **Jest** | 29.7.0 | Unit testing | client-js only |
| **ESLint** | 9.11.1 | Code linting | All packages |

Parcel is configured with specialized transformers for TypeScript:
- `@parcel/transformer-typescript-tsc` - Uses the TypeScript compiler for transpilation
- `@parcel/transformer-typescript-types` - Generates `.d.ts` declaration files
- `@parcel/packager-ts` - Packages TypeScript declaration files

**Sources:** [package.json:11-19](), [client-js/package.json:28-38](), [client-react/package.json:23-35]()

## Build Configuration

### Parcel Configuration

The `.parcelrc` file configures Parcel to use the TypeScript compiler for all TypeScript files:

```json
{
  "extends": "@parcel/config-default",
  "transformers": {
    "*.{ts,tsx}": [
      "@parcel/transformer-typescript-tsc"
    ]
  }
}
```

This configuration ensures that TypeScript compilation uses `tsc` rather than alternative transpilers, providing full type checking during the build.

**Sources:** [.parcelrc:1-8]()

### Package Configuration

Each package's `package.json` specifies build inputs and outputs:

#### client-js Configuration

```json
{
  "main": "dist/index.js",           // CommonJS entry
  "module": "dist/index.module.js",  // ES Module entry
  "types": "dist/index.d.ts",        // TypeScript declarations
  "source": "index.ts"               // Source entry point
}
```

#### client-react Configuration

```json
{
  "main": "dist/index.js",
  "module": "dist/index.module.js",
  "types": "dist/index.d.ts",
  "source": "src/index.ts"
}
```

Both packages publish only the `dist` directory, `package.json`, and `README.md` to npm.

**Sources:** [client-js/package.json:5-8](), [client-react/package.json:5-8](), [client-js/package.json:13-17](), [client-react/package.json:13-17]()

## Build Process Flow

```mermaid
graph TB
    subgraph "Root Workspace"
        RootBuild["npm run build<br/>(root)"]
    end
    
    subgraph "client-js Package"
        JestTests["jest --silent<br/>--passWithNoTests"]
        JSSource["index.ts<br/>(source)"]
        ParcelJS["parcel build<br/>--no-cache"]
        JSOutputs["dist/<br/>- index.js<br/>- index.module.js<br/>- index.d.ts"]
    end
    
    subgraph "client-react Package"
        ReactSource["src/index.ts<br/>(source)"]
        ParcelReact["parcel build<br/>--no-cache"]
        ReactOutputs["dist/<br/>- index.js<br/>- index.module.js<br/>- index.d.ts"]
    end
    
    subgraph "Build Tools"
        TSC["TypeScript Compiler<br/>(@parcel/transformer-typescript-tsc)"]
        TypeGen["Type Generator<br/>(@parcel/transformer-typescript-types)"]
    end
    
    RootBuild -->|"npm run build --workspaces"| JestTests
    RootBuild -->|"npm run build --workspaces"| ParcelReact
    
    JestTests --> ParcelJS
    JSSource --> ParcelJS
    ReactSource --> ParcelReact
    
    ParcelJS --> TSC
    ParcelReact --> TSC
    
    TSC --> TypeGen
    
    ParcelJS --> JSOutputs
    ParcelReact --> ReactOutputs
    
    TypeGen -.->|"generates"| JSOutputs
    TypeGen -.->|"generates"| ReactOutputs
```

**Build Execution Flow:**

1. **Root Build Command:** Running `npm run build` at the root executes the build script in all workspaces
2. **client-js Build:** 
   - First runs Jest tests (fails build if tests fail)
   - Then runs `parcel build --no-cache` on `index.ts`
3. **client-react Build:**
   - Directly runs `parcel build --no-cache` on `src/index.ts`
   - No test step (client-react has no test configuration)
4. **Parcel Processing:**
   - Reads the source file specified in `source` field
   - Applies TypeScript transformation via `@parcel/transformer-typescript-tsc`
   - Generates type declarations via `@parcel/transformer-typescript-types`
   - Outputs three files to `dist/` directory

The `--no-cache` flag ensures clean builds by preventing Parcel from using cached artifacts.

**Sources:** [package.json:9](), [client-js/package.json:19](), [client-react/package.json:19]()

## Output Artifacts

Each package generates three build artifacts in its `dist/` directory:

### CommonJS Module (`index.js`)

The primary entry point for Node.js and bundlers that don't support ES modules. Referenced by the `main` field in `package.json`.

### ES Module (`index.module.js`)

The modern module format for tree-shaking and static analysis. Referenced by the `module` field in `package.json`.

### TypeScript Declarations (`index.d.ts`)

Type definitions for TypeScript consumers. Referenced by the `types` field in `package.json`.

```mermaid
graph LR
    subgraph "Source Files"
        JSSource["client-js/index.ts"]
        ReactSource["client-react/src/index.ts"]
    end
    
    subgraph "Parcel Build Pipeline"
        Transform["@parcel/transformer-typescript-tsc"]
        TypesGen["@parcel/transformer-typescript-types"]
        Packager["@parcel/packager-ts"]
    end
    
    subgraph "client-js Artifacts"
        JSCJS["dist/index.js<br/>(CommonJS)"]
        JSESM["dist/index.module.js<br/>(ES Module)"]
        JSDTS["dist/index.d.ts<br/>(Types)"]
    end
    
    subgraph "client-react Artifacts"
        ReactCJS["dist/index.js<br/>(CommonJS)"]
        ReactESM["dist/index.module.js<br/>(ES Module)"]
        ReactDTS["dist/index.d.ts<br/>(Types)"]
    end
    
    JSSource --> Transform
    ReactSource --> Transform
    
    Transform --> TypesGen
    TypesGen --> Packager
    
    Packager --> JSCJS
    Packager --> JSESM
    Packager --> JSDTS
    Packager --> ReactCJS
    Packager --> ReactESM
    Packager --> ReactDTS
```

The dual module format (CommonJS + ES Module) ensures compatibility with different JavaScript environments:
- Node.js can use the CommonJS format
- Modern bundlers (Webpack, Rollup, Vite) can use the ES Module format for tree-shaking
- TypeScript projects get full type information from the `.d.ts` files

**Sources:** [client-js/package.json:5-7](), [client-react/package.json:5-7]()

## Development Workflow

### Watch Mode

Both packages provide a `dev` script for active development:

```bash
# Root level - watches all packages
npm run dev --workspaces

# Individual package
cd client-js && npm run dev
cd client-react && npm run dev
```

The `parcel watch` command monitors source files and rebuilds automatically on changes without clearing the cache.

**Sources:** [client-js/package.json:20](), [client-react/package.json:20]()

### Build Scripts Reference

| Script | Package | Command | Purpose |
|--------|---------|---------|---------|
| `build` | root | `npm run build --workspaces` | Build all packages |
| `build` | client-js | `jest --silent --passWithNoTests && parcel build --no-cache` | Test and build client-js |
| `build` | client-react | `parcel build --no-cache` | Build client-react |
| `dev` | client-js | `parcel watch` | Watch mode for client-js |
| `dev` | client-react | `parcel watch` | Watch mode for client-react |
| `lint` | client-js | `eslint . --report-unused-disable-directives --max-warnings 0` | Lint client-js |
| `lint` | client-react | `eslint . --report-unused-disable-directives --max-warnings 0 --ignore-pattern 'dist/'` | Lint client-react |
| `test` | client-js | `jest` | Run tests |

**Sources:** [package.json:8-9](), [client-js/package.json:18-22](), [client-react/package.json:18-21]()

## Testing

Testing is configured only for the `client-js` package using Jest with the following configuration:

### Jest Configuration

```json
{
  "preset": "ts-jest",
  "testEnvironment": "jsdom"
}
```

- **preset: "ts-jest"** - Enables TypeScript support via `ts-jest` transformer
- **testEnvironment: "jsdom"** - Provides a browser-like DOM environment for testing client-side code

### Test Execution

The `build` script for `client-js` includes test execution:

```bash
jest --silent --passWithNoTests && parcel build --no-cache
```

The build fails if any tests fail. The `--passWithNoTests` flag prevents failure when no test files exist, and `--silent` suppresses console output.

The `client-react` package has no test configuration or test files.

**Sources:** [client-js/package.json:19](), [client-js/package.json:24-27]()

## Linting

Both packages use ESLint with TypeScript and code quality plugins:

### Shared ESLint Configuration

- **eslint** (9.11.1) - Core linting engine
- **eslint-config-prettier** (9.1.0) - Disables ESLint rules that conflict with Prettier
- **eslint-plugin-simple-import-sort** (12.1.1) - Enforces consistent import ordering

### Package-Specific Plugins

**client-react** adds:
- **@typescript-eslint/eslint-plugin** (8.32.0) - TypeScript-specific rules
- **eslint-plugin-react-hooks** (5.2.0) - Enforces React Hooks rules

### Linting Commands

Both packages run ESLint with strict settings:

```bash
# client-js
eslint . --report-unused-disable-directives --max-warnings 0

# client-react
eslint . --report-unused-disable-directives --max-warnings 0 --ignore-pattern 'dist/'
```

The `--max-warnings 0` flag treats warnings as errors, and `--report-unused-disable-directives` flags unnecessary eslint-disable comments. The client-react configuration explicitly ignores the `dist/` directory.

**Sources:** [client-js/package.json:28-38](), [client-react/package.json:23-35](), [client-js/package.json:21](), [client-react/package.json:21]()

## Dependency Management

```mermaid
graph TB
    subgraph "Root Dependencies"
        RootParcel["parcel: ^2.13.2"]
        RootTS["typescript: ^5.8.3"]
        ParcelPlugins["@parcel/transformer-typescript-tsc<br/>@parcel/transformer-typescript-types<br/>@parcel/packager-ts<br/>@parcel/validator-typescript"]
    end
    
    subgraph "client-js Dependencies"
        JSRuntime["Runtime Dependencies:<br/>- events<br/>- typed-emitter<br/>- uuid<br/>- bowser<br/>- clone-deep"]
        JSDev["Dev Dependencies:<br/>- jest<br/>- ts-jest<br/>- jest-environment-jsdom<br/>- eslint + plugins"]
    end
    
    subgraph "client-react Dependencies"
        ReactRuntime["Runtime:<br/>- jotai"]
        ReactPeer["Peer Dependencies:<br/>- @pipecat-ai/client-js<br/>- react >=18<br/>- react-dom >=18"]
        ReactDev["Dev Dependencies:<br/>- @pipecat-ai/client-js<br/>- parcel: ^2.12.0<br/>- typescript: ^5.2.2<br/>- eslint + plugins<br/>- @types/react<br/>- @types/react-dom"]
    end
    
    RootParcel -.->|"shared tooling"| JSDev
    RootParcel -.->|"shared tooling"| ReactDev
    RootTS -.->|"shared tooling"| JSDev
    RootTS -.->|"shared tooling"| ReactDev
    ParcelPlugins -.->|"used by"| JSDev
    ParcelPlugins -.->|"used by"| ReactDev
```

### Workspace Dependency Resolution

The `client-react` package declares `@pipecat-ai/client-js` as both a dev dependency and a peer dependency:

- **devDependency:** `"@pipecat-ai/client-js": "*"` - Resolves to the local workspace package during development
- **peerDependency:** `"@pipecat-ai/client-js": "*"` - Requires consumers to install client-js separately

The wildcard version (`*`) in the dev dependency instructs npm to use the local workspace version, enabling monorepo development without publishing.

**Sources:** [package-lock.json:1-74](), [client-react/package.json:37-41](), [client-react/package.json:24]()

---

# Page: Core JavaScript Client

# Core JavaScript Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/package.json](client-js/package.json)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/README.md](client-react/README.md)
- [client-react/package.json](client-react/package.json)
- [package-lock.json](package-lock.json)

</details>



The `@pipecat-ai/client-js` package is the foundation JavaScript/TypeScript client library for connecting to and interacting with Pipecat bot servers. It provides a framework-agnostic API for managing real-time voice and video conversations, handling device access, sending messages, and processing bot responses. This client is designed to work with any transport implementation (such as WebRTC via Daily) and can be used standalone or as the base for framework-specific wrappers like `@pipecat-ai/client-react`.

This document provides an overview of the package architecture and its main components. For detailed information about specific subsystems, see:
- [PipecatClient Class](#2.1) - Main client interface and methods
- [Connection Lifecycle](#2.2) - Starting bots and establishing connections
- [Transport Layer](#2.3) - Media streaming abstraction
- [RTVI Protocol](#2.4) - Message types and communication patterns
- [Device Management](#2.5) - Camera, microphone, and speaker control
- [Event System](#2.6) - Event types and subscription patterns

## Package Structure

The `@pipecat-ai/client-js` package is organized into several key directories and modules:

```mermaid
graph TB
    Package["@pipecat-ai/client-js<br/>Package Root"]
    Index["index.ts<br/>Public API Exports"]
    
    subgraph "Client Layer"
        Client["client/client.ts<br/>PipecatClient class"]
        Dispatcher["client/dispatcher.ts<br/>MessageDispatcher class"]
        Transport["client/transport.ts<br/>Transport interface"]
        RestHelpers["client/rest_helpers.ts<br/>API request utilities"]
        Decorators["client/decorators.ts<br/>Method decorators"]
        Logger["client/logger.ts<br/>Logging utilities"]
    end
    
    subgraph "RTVI Protocol"
        Messages["rtvi/messages.ts<br/>RTVIMessage classes"]
        Events["rtvi/events.ts<br/>RTVIEvent enum"]
        Errors["rtvi/errors.ts<br/>Error types"]
    end
    
    Package --> Index
    Index --> Client
    Index --> Messages
    Index --> Events
    Index --> Errors
    
    Client --> Dispatcher
    Client --> Transport
    Client --> RestHelpers
    Client --> Decorators
    Client --> Logger
    Client --> Messages
    
    Dispatcher --> Messages
    Transport --> Messages
```

**Sources:** [client-js/package.json:1-48](), [client-js/client/client.ts:1-809](), [client-js/rtvi/messages.ts:1-249]()

## Core Architecture

The client library follows a layered architecture where `PipecatClient` acts as the primary facade, coordinating between the transport layer, message dispatcher, and RTVI protocol handlers:

```mermaid
graph TB
    App["Application Code"]
    
    subgraph "PipecatClient Facade"
        PC["PipecatClient<br/>client/client.ts:154"]
        Options["PipecatClientOptions<br/>client/client.ts:119-150"]
        Callbacks["RTVIEventCallbacks<br/>client/client.ts:60-117"]
    end
    
    subgraph "Core Subsystems"
        TW["TransportWrapper<br/>client/transport.ts"]
        T["Transport<br/>(user-provided)"]
        MD["MessageDispatcher<br/>client/dispatcher.ts"]
        RH["REST Helpers<br/>client/rest_helpers.ts"]
    end
    
    subgraph "Protocol Layer"
        RM["RTVIMessage<br/>rtvi/messages.ts:218"]
        RE["RTVIEvent<br/>rtvi/events.ts"]
        ERR["RTVIError<br/>rtvi/errors.ts"]
    end
    
    App -->|creates with| Options
    App -->|uses| PC
    
    PC -->|wraps| T
    PC -->|creates| TW
    PC -->|creates| MD
    PC -->|uses| RH
    PC -->|emits| RE
    PC -->|handles| RM
    PC -->|throws| ERR
    
    Options -->|contains| Callbacks
    Options -->|requires| T
    
    MD -->|sends via| T
    TW -->|proxies| T
    T -->|delivers| RM
```

**Sources:** [client-js/client/client.ts:154-361](), [client-js/client/transport.ts:1-100](), [client-js/client/dispatcher.ts:1-150]()

## Main Components

### PipecatClient Class

The `PipecatClient` class [client-js/client/client.ts:154-809]() is the central entry point for all client operations. It extends `EventEmitter` to provide both callback-based and event-based APIs for handling bot interactions.

| Responsibility | Implementation |
|---------------|----------------|
| Connection Management | `startBot()`, `connect()`, `startBotAndConnect()`, `disconnect()` methods |
| Device Control | `initDevices()`, `getAllMics()`, `enableMic()`, etc. |
| Message Sending | `sendClientMessage()`, `sendClientRequest()`, `sendText()` |
| Event Emission | Extends `TypedEmitter<RTVIEvents>` |
| Callback Delegation | Wraps user callbacks with event emission |

**Key Properties:**
- `_transport: Transport` - The transport implementation instance [client-js/client/client.ts:157]()
- `_messageDispatcher: MessageDispatcher` - Handles async request/response correlation [client-js/client/client.ts:159]()
- `_functionCallCallbacks: Record<string, FunctionCallCallback>` - Registered function handlers [client-js/client/client.ts:160]()
- `_options: PipecatClientOptions` - Configuration and callbacks [client-js/client/client.ts:155]()

### Transport Abstraction

The transport layer is provided by the user via the `transport` option in `PipecatClientOptions`. The `Transport` interface defines methods for:
- Device access (`initDevices()`, `getAllMics()`, etc.)
- Connection establishment (`connect()`, `disconnect()`)
- Message transmission (`sendMessage()`)
- Track management (`tracks()`)

The client wraps the transport in a `TransportWrapper` to provide controlled access and prevent direct manipulation of internal state.

### MessageDispatcher

The `MessageDispatcher` [client-js/client/dispatcher.ts]() manages asynchronous request-response patterns:

```mermaid
sequenceDiagram
    participant C as PipecatClient
    participant MD as MessageDispatcher
    participant T as Transport
    participant Bot as Pipecat Bot
    
    Note over C,Bot: Request-Response Pattern
    C->>MD: dispatch(msgData, type, timeout)
    MD->>MD: Create Promise with requestId
    MD->>T: sendMessage(RTVIMessage)
    T->>Bot: WebSocket/WebRTC message
    
    Bot->>T: Response message
    T->>C: handleMessage(response)
    C->>MD: resolve(response)
    MD->>MD: Match requestId
    MD->>C: Return response data
    
    Note over MD: Timeout handling
    MD->>MD: setTimeout(timeout)
    MD->>C: Reject if no response
```

**Sources:** [client-js/client/client.ts:606-620](), [client-js/client/dispatcher.ts:1-150]()

## Initialization Flow

The client initialization and connection process involves several distinct phases:

```mermaid
graph TB
    Start["new PipecatClient(options)"]
    
    subgraph "Constructor Phase"
        SetAbout["setAboutClient()<br/>rtvi/messages.ts:205"]
        WrapTransport["new TransportWrapper()<br/>client/transport.ts"]
        WrapCallbacks["Wrap callbacks<br/>with event emission<br/>client/client.ts:175-345"]
        Initialize["_initialize()<br/>client/client.ts:487"]
    end
    
    subgraph "Initialization Phase"
        TransportInit["transport.initialize()<br/>Bind message handler"]
        CreateDispatcher["new MessageDispatcher()<br/>client/client.ts:491"]
    end
    
    subgraph "Connection Phase"
        InitDevices["transport.initDevices()<br/>Get media permissions"]
        StartBot["startBot(apiRequest)<br/>client/client.ts:384"]
        Connect["connect(params)<br/>client/client.ts:427"]
        SendReady["transport.sendReadyMessage()<br/>Send CLIENT_READY"]
    end
    
    subgraph "Ready State"
        BotReady["Receive BOT_READY<br/>client/client.ts:674"]
        Resolve["Resolve connect() Promise<br/>client/client.ts:685"]
    end
    
    Start --> SetAbout
    SetAbout --> WrapTransport
    WrapTransport --> WrapCallbacks
    WrapCallbacks --> Initialize
    
    Initialize --> TransportInit
    Initialize --> CreateDispatcher
    
    CreateDispatcher --> InitDevices
    InitDevices --> StartBot
    StartBot --> Connect
    Connect --> SendReady
    
    SendReady --> BotReady
    BotReady --> Resolve
```

**Sources:** [client-js/client/client.ts:165-361](), [client-js/client/client.ts:384-472](), [client-js/client/client.ts:487-494]()

## Message Handling Pipeline

When the transport receives a message from the bot, it flows through the client's message handling pipeline:

```mermaid
graph TB
    Transport["Transport receives message"]
    HandleMessage["PipecatClient.handleMessage()<br/>client/client.ts:670"]
    
    subgraph "Message Routing"
        TypeSwitch["Switch on message.type<br/>client/client.ts:673"]
        
        BotReady["BOT_READY<br/>client/client.ts:674"]
        Error["ERROR<br/>client/client.ts:689"]
        ServerResponse["SERVER_RESPONSE<br/>client/client.ts:692"]
        ErrorResponse["ERROR_RESPONSE<br/>client/client.ts:696"]
        Speaking["SPEAKING events<br/>client/client.ts:701-711"]
        Transcript["TRANSCRIPTION events<br/>client/client.ts:713-725"]
        LLM["LLM events<br/>client/client.ts:726-733"]
        TTS["TTS events<br/>client/client.ts:735-742"]
        FunctionCall["LLM_FUNCTION_CALL<br/>client/client.ts:753"]
        Metrics["METRICS<br/>client/client.ts:744"]
        ServerMsg["SERVER_MESSAGE<br/>client/client.ts:748"]
    end
    
    subgraph "Handlers"
        ResolveConnect["Resolve connect()<br/>Promise"]
        CallbackError["callbacks.onError()"]
        DispatcherResolve["MessageDispatcher.resolve()"]
        DispatcherReject["MessageDispatcher.reject()"]
        CallbackInvoke["Invoke registered callback"]
        FunctionHandler["Execute function handler<br/>Send FUNCTION_CALL_RESULT"]
        EmitEvent["Emit RTVIEvent"]
    end
    
    Transport --> HandleMessage
    HandleMessage --> TypeSwitch
    
    TypeSwitch --> BotReady
    TypeSwitch --> Error
    TypeSwitch --> ServerResponse
    TypeSwitch --> ErrorResponse
    TypeSwitch --> Speaking
    TypeSwitch --> Transcript
    TypeSwitch --> LLM
    TypeSwitch --> TTS
    TypeSwitch --> FunctionCall
    TypeSwitch --> Metrics
    TypeSwitch --> ServerMsg
    
    BotReady --> ResolveConnect
    BotReady --> CallbackInvoke
    
    Error --> CallbackError
    Error --> EmitEvent
    
    ServerResponse --> DispatcherResolve
    ErrorResponse --> DispatcherReject
    
    Speaking --> CallbackInvoke
    Speaking --> EmitEvent
    
    Transcript --> CallbackInvoke
    Transcript --> EmitEvent
    
    LLM --> CallbackInvoke
    LLM --> EmitEvent
    
    TTS --> CallbackInvoke
    TTS --> EmitEvent
    
    FunctionCall --> FunctionHandler
    FunctionCall --> EmitEvent
    
    Metrics --> EmitEvent
    ServerMsg --> EmitEvent
```

**Sources:** [client-js/client/client.ts:670-805]()

## Public API Surface

The `PipecatClient` exposes the following categories of public methods:

### Connection Methods
- `startBot(startBotParams: APIRequest): Promise<unknown>` [client-js/client/client.ts:384-412]()
- `connect(connectParams?: TransportConnectionParams): Promise<BotReadyData>` [client-js/client/client.ts:427-458]()
- `startBotAndConnect(startBotParams: APIRequest): Promise<BotReadyData>` [client-js/client/client.ts:461-472]()
- `disconnect(): Promise<void>` [client-js/client/client.ts:478-481]()

### Device Methods
- `initDevices(): Promise<void>` [client-js/client/client.ts:372-375]()
- `getAllMics(): Promise<MediaDeviceInfo[]>` [client-js/client/client.ts:517-519]()
- `getAllCams(): Promise<MediaDeviceInfo[]>` [client-js/client/client.ts:521-523]()
- `getAllSpeakers(): Promise<MediaDeviceInfo[]>` [client-js/client/client.ts:525-527]()
- `updateMic(micId: string): void` [client-js/client/client.ts:541-543]()
- `updateCam(camId: string): void` [client-js/client/client.ts:545-547]()
- `updateSpeaker(speakerId: string): void` [client-js/client/client.ts:549-551]()
- `enableMic(enable: boolean): void` [client-js/client/client.ts:553-555]()
- `enableCam(enable: boolean): void` [client-js/client/client.ts:561-563]()
- `enableScreenShare(enable: boolean): void` [client-js/client/client.ts:573-575]()

### Messaging Methods
- `sendClientMessage(msgType: string, data?: unknown): void` [client-js/client/client.ts:590-597]()
- `sendClientRequest(msgType: string, data: unknown, timeout?: number): Promise<unknown>` [client-js/client/client.ts:607-620]()
- `sendText(content: string, options?: SendTextOptions): Promise<void>` [client-js/client/client.ts:651-658]()
- `registerFunctionCallHandler(functionName: string, callback: FunctionCallCallback): void` [client-js/client/client.ts:622-627]()

### State Accessors
- `get connected(): boolean` [client-js/client/client.ts:499-501]()
- `get state(): TransportState` [client-js/client/client.ts:507-509]()
- `get transport(): Transport` [client-js/client/client.ts:503-505]()
- `get selectedMic(): MediaDeviceInfo` [client-js/client/client.ts:529-531]()
- `get selectedCam(): MediaDeviceInfo` [client-js/client/client.ts:533-535]()
- `get selectedSpeaker(): MediaDeviceInfo` [client-js/client/client.ts:537-539]()
- `get isMicEnabled(): boolean` [client-js/client/client.ts:557-559]()
- `get isCamEnabled(): boolean` [client-js/client/client.ts:565-567]()
- `get isSharingScreen(): boolean` [client-js/client/client.ts:577-579]()

**Sources:** [client-js/client/client.ts:154-809]()

## Callback and Event Duality

The client provides both callback-based and event-based APIs for maximum flexibility. During construction, user-provided callbacks are wrapped to emit corresponding events:

```mermaid
graph LR
    UserCallback["User Callback<br/>onBotReady"]
    Wrapper["Wrapped Callback<br/>client/client.ts:271"]
    
    subgraph "Dual Invocation"
        InvokeOriginal["options.callbacks<br/>.onBotReady?.(data)"]
        EmitEvent["this.emit<br/>(RTVIEvent.BotReady, data)"]
    end
    
    UserCallback --> Wrapper
    Wrapper --> InvokeOriginal
    Wrapper --> EmitEvent
    
    EmitEvent -->|triggers| EventListener["client.on() listeners"]
    InvokeOriginal -->|invokes| OriginalCallback["Original callback"]
```

This pattern allows users to choose between:
- **Callbacks**: Pass handlers in `PipecatClientOptions.callbacks` [client-js/client/client.ts:128]()
- **Events**: Use `.on(RTVIEvent.*, handler)` after instantiation

**Sources:** [client-js/client/client.ts:175-345](), [client-js/client/client.ts:60-117]()

## Dependencies

The package has minimal runtime dependencies:

| Package | Purpose | Usage |
|---------|---------|-------|
| `events` | Event emitter polyfill | Base class for PipecatClient |
| `typed-emitter` | TypeScript event typing | Type-safe event emission |
| `uuid` | Unique ID generation | Message ID generation in RTVIMessage |
| `bowser` | Browser detection | Client identification in `learnAboutClient()` |
| `clone-deep` | Deep object cloning | Configuration handling |

**Sources:** [client-js/package.json:40-46]()

## Build Output

The package is built using Parcel and outputs three distribution formats:

| Format | File | Target |
|--------|------|--------|
| CommonJS | `dist/index.js` | Node.js and legacy bundlers |
| ES Modules | `dist/index.module.js` | Modern bundlers and native ESM |
| TypeScript Declarations | `dist/index.d.ts` | Type information |

**Sources:** [client-js/package.json:5-7]()

## Version Information

The client reports its version in two contexts:

1. **Client Metadata**: Included in `CLIENT_READY` message via `AboutClientData` [client-js/rtvi/messages.ts:88-94]()
2. **Public Accessor**: Available via `client.version` property [client-js/client/client.ts:511-513]()

The version is read from `package.json` during build time [client-js/rtvi/messages.ts:10-12]().

**Sources:** [client-js/package.json:3](), [client-js/client/client.ts:511-513](), [client-js/rtvi/messages.ts:88-94]()

---

# Page: PipecatClient Class

# PipecatClient Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/CHANGELOG.md](client-js/CHANGELOG.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/README.md](client-react/README.md)

</details>



The `PipecatClient` class is the main entry point for the `@pipecat-ai/client-js` package. It manages connections to Pipecat bots, handles media devices, dispatches messages, and emits events for real-time voice and video AI interactions.

For information about integrating the client in React applications, see section 3.

## Overview

`PipecatClient` serves as a facade that coordinates multiple subsystems including transport management, message dispatching, device control, and event emission. Applications interact primarily with this class to control bot sessions.

**PipecatClient Architecture**

```mermaid
graph TB
    App["Application Code"]
    
    subgraph PipecatClient["PipecatClient (client-js/client/client.ts)"]
        Constructor["Constructor<br/>- Initialize options<br/>- Wrap callbacks<br/>- Setup transport"]
        ConnectionMethods["Connection Methods<br/>- startBot()<br/>- connect()<br/>- startBotAndConnect()<br/>- disconnect()"]
        DeviceMethods["Device Methods<br/>- getAllMics/Cams/Speakers()<br/>- updateMic/Cam/Speaker()<br/>- enableMic/Cam()"]
        MessageMethods["Message Methods<br/>- sendClientMessage()<br/>- sendClientRequest()<br/>- sendText()"]
        Properties["Properties<br/>- connected<br/>- state<br/>- transport<br/>- version"]
    end
    
    Transport["Transport<br/>(injected)"]
    MessageDispatcher["MessageDispatcher"]
    EventEmitter["RTVIEventEmitter<br/>(extends EventEmitter)"]
    
    App --> Constructor
    App --> ConnectionMethods
    App --> DeviceMethods
    App --> MessageMethods
    App --> Properties
    
    PipecatClient --> Transport
    PipecatClient --> MessageDispatcher
    PipecatClient -.inherits.-> EventEmitter
```

Sources: [client-js/client/client.ts:154-808]()

## Constructor

The `PipecatClient` constructor accepts a `PipecatClientOptions` object and initializes the client, transport, and message dispatcher.

### PipecatClientOptions Interface

**PipecatClientOptions Structure**

```mermaid
classDiagram
    class PipecatClientOptions {
        +Transport transport
        +RTVIEventCallbacks callbacks
        +boolean enableMic
        +boolean enableCam
        +boolean enableScreenShare
    }
    
    class RTVIEventCallbacks {
        +onConnected()
        +onDisconnected()
        +onBotReady()
        +onBotStarted()
        +onError()
        +onTransportStateChanged()
        +onBotLlmText()
        +onBotTtsText()
        +...30+ more callbacks
    }
    
    class Transport {
        <<interface>>
        +connect()
        +disconnect()
        +sendMessage()
        +initDevices()
    }
    
    PipecatClientOptions --> RTVIEventCallbacks
    PipecatClientOptions --> Transport
```

| Property | Type | Description | Default |
|----------|------|-------------|---------|
| `transport` | `Transport` | Transport implementation for media streaming and messaging | Required |
| `callbacks` | `RTVIEventCallbacks` | Optional event callback functions | `undefined` |
| `enableMic` | `boolean` | Enable microphone on initialization | `true` |
| `enableCam` | `boolean` | Enable camera on initialization | `false` |
| `enableScreenShare` | `boolean` | Enable screen sharing capability | `false` |

Sources: [client-js/client/client.ts:119-150](), [client-js/client/client.ts:60-117]()

### Constructor Behavior

The constructor performs the following initialization steps:

1. Sets client metadata using `setAboutClient()` and `learnAboutClient()`
2. Wraps the transport in a `TransportWrapper` for safe access
3. Wraps all provided callbacks to also emit events (dual callback/event pattern)
4. Applies default values for `enableMic`, `enableCam`, `enableScreenShare`
5. Calls `_initialize()` to setup transport and message dispatcher

Sources: [client-js/client/client.ts:165-361]()

### Basic Initialization Example

```typescript
import { PipecatClient } from "@pipecat-ai/client-js";
import { DailyTransport } from "@pipecat-ai/daily-transport";

const client = new PipecatClient({
  transport: new DailyTransport(),
  enableMic: true,
  enableCam: false,
  callbacks: {
    onBotReady: (data) => {
      console.log("Bot is ready", data);
    },
    onBotLlmText: (data) => {
      console.log("Bot text:", data.text);
    }
  }
});
```

Sources: [client-js/client/client.ts:165-361](), [README.md:86-114]()

## Key Properties

`PipecatClient` exposes several read-only properties for querying client state.

| Property | Type | Description |
|----------|------|-------------|
| `connected` | `boolean` | Whether client is connected and ready (state is "connected" or "ready") |
| `state` | `TransportState` | Current transport state: "disconnected", "authenticating", "authenticated", "connecting", "connected", "ready", "disconnecting" |
| `transport` | `Transport` | The wrapped transport instance (safeguarded to prevent direct connect/disconnect calls) |
| `version` | `string` | Client library version from package.json |
| `selectedMic` | `MediaDeviceInfo` | Currently selected microphone device |
| `selectedCam` | `MediaDeviceInfo` | Currently selected camera device |
| `selectedSpeaker` | `MediaDeviceInfo` | Currently selected speaker device |
| `isMicEnabled` | `boolean` | Whether microphone is currently enabled |
| `isCamEnabled` | `boolean` | Whether camera is currently enabled |
| `isSharingScreen` | `boolean` | Whether screen sharing is active |

Sources: [client-js/client/client.ts:499-579]()

## Core Methods

`PipecatClient` provides methods organized into several categories: connection management, device management, and messaging.

### Connection Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `initDevices()` | `async initDevices(): Promise<void>` | Initialize local media devices (calls transport) |
| `startBot()` | `async startBot(params: APIRequest): Promise<unknown>` | POST to server endpoint to start bot process, returns connection parameters |
| `connect()` | `async connect(params?: TransportConnectionParams): Promise<BotReadyData>` | Connect transport with provided params and await bot-ready signal |
| `startBotAndConnect()` | `async startBotAndConnect(params: APIRequest): Promise<BotReadyData>` | Convenience method that calls startBot() then connect() |
| `disconnect()` | `async disconnect(): Promise<void>` | Disconnect transport and reset message dispatcher |
| `disconnectBot()` | `disconnectBot(): void` | Send message to disconnect bot but keep session alive |

Sources: [client-js/client/client.ts:372-481](), [client-js/client/client.ts:664-668]()

### Device Management Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `getAllMics()` | `async getAllMics(): Promise<MediaDeviceInfo[]>` | Get list of available microphone devices |
| `getAllCams()` | `async getAllCams(): Promise<MediaDeviceInfo[]>` | Get list of available camera devices |
| `getAllSpeakers()` | `async getAllSpeakers(): Promise<MediaDeviceInfo[]>` | Get list of available speaker devices |
| `updateMic()` | `updateMic(micId: string): void` | Switch to specified microphone |
| `updateCam()` | `updateCam(camId: string): void` | Switch to specified camera |
| `updateSpeaker()` | `updateSpeaker(speakerId: string): void` | Switch to specified speaker |
| `enableMic()` | `enableMic(enable: boolean): void` | Enable or disable microphone |
| `enableCam()` | `enableCam(enable: boolean): void` | Enable or disable camera |
| `enableScreenShare()` | `enableScreenShare(enable: boolean): void` | Enable or disable screen sharing |
| `tracks()` | `tracks(): Tracks` | Get all media tracks (local and bot) |

Sources: [client-js/client/client.ts:517-579]()

### Messaging Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `sendClientMessage()` | `sendClientMessage(msgType: string, data?: unknown): void` | Send fire-and-forget message to bot |
| `sendClientRequest()` | `async sendClientRequest(msgType: string, data: unknown, timeout?: number): Promise<unknown>` | Send message and wait for response |
| `sendText()` | `async sendText(content: string, options?: SendTextOptions): Promise<void>` | Send text to bot with options for immediate response and audio |
| `appendToContext()` | `async appendToContext(context: LLMContextMessage): Promise<boolean>` | Deprecated - append message to LLM context |

**Function Call Handlers**

| Method | Signature | Description |
|--------|-----------|-------------|
| `registerFunctionCallHandler()` | `registerFunctionCallHandler(name: string, callback: FunctionCallCallback): void` | Register handler for LLM function calls |
| `unregisterFunctionCallHandler()` | `unregisterFunctionCallHandler(name: string): void` | Unregister a function call handler |
| `unregisterAllFunctionCallHandlers()` | `unregisterAllFunctionCallHandlers(): void` | Unregister all function call handlers |

Sources: [client-js/client/client.ts:589-658]()

### Other Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `setLogLevel()` | `setLogLevel(level: LogLevel): void` | Set logging verbosity level |

Sources: [client-js/client/client.ts:363-365]()

## Internal Architecture

`PipecatClient` coordinates several internal subsystems to provide its functionality.

**Internal Component Interaction**

```mermaid
graph TB
    subgraph "PipecatClient Instance"
        Options["_options<br/>(PipecatClientOptions)"]
        TransportRef["_transport<br/>(Transport)"]
        Wrapper["_transportWrapper<br/>(TransportWrapper)"]
        Dispatcher["_messageDispatcher<br/>(MessageDispatcher)"]
        FunctionCallbacks["_functionCallCallbacks<br/>(Record)"]
    end
    
    TransportImpl["Transport Implementation<br/>(e.g., DailyTransport)"]
    EventEmitter["EventEmitter<br/>(inherited)"]
    
    TransportRef --> TransportImpl
    Wrapper --> TransportRef
    Dispatcher --> TransportImpl
    
    Options -.callbacks.-> EventEmitter
    FunctionCallbacks -.llm-function-call.-> Dispatcher
```

### Transport Integration

The transport is wrapped in a `TransportWrapper` that prevents direct calls to sensitive methods like `connect()` and `disconnect()`. This ensures the client maintains control over connection lifecycle.

Sources: [client-js/client/client.ts:154-172](), [client-js/client/transport.ts:135-162]()

### Message Handling Flow

**Message Processing Architecture**

```mermaid
sequenceDiagram
    participant Transport
    participant Client as PipecatClient
    participant Dispatcher as MessageDispatcher
    participant Callbacks
    participant Events
    
    Transport->>Client: handleMessage(RTVIMessage)
    
    alt Message requires correlation
        Client->>Dispatcher: resolve() or reject()
        Dispatcher-->>Client: Promise settled
    end
    
    alt Message triggers callback
        Client->>Callbacks: Execute callback
    end
    
    Client->>Events: emit(event, data)
```

When the transport receives a message, it calls `PipecatClient.handleMessage()`. This method:

1. Logs the message
2. Routes the message based on `RTVIMessageType`
3. For request-response messages (SERVER_RESPONSE, ERROR_RESPONSE), notifies the `MessageDispatcher` to resolve/reject promises
4. For event messages, invokes the appropriate callback and emits the corresponding event
5. Handles special cases like function calls, which trigger registered handlers

Sources: [client-js/client/client.ts:670-805]()

### Callback and Event Dual Pattern

`PipecatClient` implements a dual pattern where every event can be handled via either:
- Callbacks provided in constructor options
- Event listeners using `.on()` / `.off()`

The constructor wraps all callbacks to also emit events, ensuring both mechanisms stay synchronized.

Sources: [client-js/client/client.ts:175-345]()

### Function Call Handling

When an `LLM_FUNCTION_CALL` message is received, the client:

1. Checks for a registered handler in `_functionCallCallbacks`
2. If found, invokes the handler with function name and arguments
3. If the handler returns a result, automatically sends an `LLM_FUNCTION_CALL_RESULT` message back to the bot
4. Also emits the `LLMFunctionCall` event for generic listeners

Sources: [client-js/client/client.ts:753-792]()

## Message System

The `RTVIClient` uses a message system to communicate with the bot through the transport. Messages are dispatched and handled through the `MessageDispatcher` class.

### Message Types

Some key message types include:

| Message Type | Direction | Description |
|--------------|-----------|-------------|
| `CLIENT_READY` | Outbound | Client is ready |
| `BOT_READY` | Inbound | Bot is ready |
| `UPDATE_CONFIG` | Outbound | Update configuration |
| `CONFIG` | Inbound | Current configuration |
| `ACTION` | Outbound | Dispatch an action |
| `ACTION_RESPONSE` | Inbound | Action response |
| `ERROR` | Inbound | Error notification |
| `BOT_LLM_TEXT` | Inbound | Text from the LLM |
| `BOT_TTS_TEXT` | Inbound | Text from TTS |

Sources: [client-js/src/messages.ts:16-55](), [client-js/src/messages.ts:134-180]()

### Message Handling

The client's `handleMessage` method processes incoming messages and triggers appropriate callbacks and events based on the message type:

```mermaid
flowchart TD
    message["Incoming Message"]
    client["RTVIClient.handleMessage()"]
    messageDispatcher["MessageDispatcher"]
    callbacks["Callbacks"]
    events["Events"]
    helpers["Helpers"]
    
    message --> client
    client --> messageDispatcher
    client --> callbacks
    client --> events
    client --> helpers
    
    subgraph "Message Processing"
        messageDispatcher -- "resolve()" --> messageDispatcher
        messageDispatcher -- "reject()" --> messageDispatcher
    end
```

Sources: [client-js/src/client.ts:929-1043](), [client-js/src/messages.ts:205-338]()

## Event System

The `RTVIClient` implements a comprehensive event system that allows applications to respond to various events that occur during operation. Events can be handled using callbacks or event listeners.

### Event Categories

| Category | Examples | Description |
|----------|----------|-------------|
| Connection | `Connected`, `Disconnected` | Connection state changes |
| Transport | `TransportStateChanged` | Transport state updates |
| Configuration | `Config`, `ConfigDescribe` | Configuration events |
| Participants | `ParticipantConnected`, `ParticipantLeft` | Participant management |
| Media | `TrackStarted`, `TrackStopped` | Media track events |
| Devices | `AvailableMicsUpdated`, `MicUpdated` | Device changes |
| Bot | `BotReady`, `BotStartedSpeaking` | Bot state events |
| Content | `BotLlmText`, `BotTtsText` | Content from the bot |
| Errors | `Error`, `MessageError` | Error notifications |

```mermaid
classDiagram
    class "RTVIClient" {
        +on(event, handler)
        +off(event, handler)
        +emit(event, ...args)
    }
    
    class "RTVIEventEmitter" {
        +on()
        +off()
        +emit()
    }
    
    class "RTVIEvents" {
        +connected()
        +disconnected()
        +transportStateChanged()
        +config()
        +botReady()
        +botLlmText()
        +error()
        +...()
    }
    
    "RTVIClient" --|> "RTVIEventEmitter"
    "RTVIEventEmitter" --> "RTVIEvents"
```

Sources: [client-js/src/client.ts:180-181](), [client-js/src/events.ts:21-80](), [client-js/src/events.ts:82-142]()

### Event Handling

Events can be handled either through callbacks in the options object or through event listeners:

```typescript
// Using callbacks
const client = new RTVIClient({
  // ...
  callbacks: {
    onBotReady: (data) => {
      console.log("Bot is ready", data);
    },
    onBotLlmText: (data) => {
      console.log("Bot text:", data.text);
    }
  }
});

// Using event listeners
client.on(RTVIEvent.BotReady, (data) => {
  console.log("Bot is ready", data);
});

client.on(RTVIEvent.BotLlmText, (data) => {
  console.log("Bot text:", data.text);
});
```

Sources: [client-js/src/client.ts:123-178](), [client-js/src/client.ts:208-377]()

## Helper System

The `RTVIClient` includes a helper system that allows for modular extensions of functionality. Helpers can register to handle specific message types and provide service-specific methods.

### Helper Registration

```typescript
const llmHelper = new LLMHelper({
  client: client,
  service: "llm"
});

client.registerHelper("llm", llmHelper);

// Using the helper
await llmHelper.getContext();
```

The built-in `LLMHelper` provides methods for interacting with the LLM service, such as managing context, appending messages, and handling function calls.

Sources: [client-js/src/client.ts:1045-1067](), [client-js/src/helpers/llm.ts:70-259]()

## Conclusion

The `RTVIClient` is the central component of the Pipecat Client Web SDK, providing a comprehensive interface for connecting to and interacting with Pipecat's real-time AI services. It manages connection lifecycle, media devices, configuration, actions, messages, and events, while offering extensibility through the helper system.

For more information on using the client with React components, see [React Components](#3).

---

# Page: Connection Lifecycle

# Connection Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-js/CHANGELOG.md](client-js/CHANGELOG.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/client/logger.ts](client-js/client/logger.ts)
- [client-js/client/rest_helpers.ts](client-js/client/rest_helpers.ts)
- [client-js/client/transport.ts](client-js/client/transport.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)

</details>



This document describes the connection lifecycle in the Pipecat JavaScript client, covering the sequence of operations from initiating a bot to establishing a ready communication channel. It explains the state transitions, message exchange patterns, and the separation between authentication and transport connection phases.

For information about the Transport abstraction layer, see [Transport Layer](#2.3). For details on the RTVI message protocol exchanged during connection, see [RTVI Protocol](#2.4). For error handling patterns during connection, see [Error Handling](#2.7).

## Overview

The connection lifecycle in PipecatClient follows a two-phase approach that separates bot initialization from transport connection. This design prevents client-side exposure of secrets by requiring server-side bot initialization through an API endpoint, which then returns connection parameters for the transport layer.

```mermaid
stateDiagram-v2
    [*] --> disconnected: "new PipecatClient()"
    disconnected --> authenticating: "startBot()"
    authenticating --> authenticated: "API success"
    authenticating --> disconnected: "API error (fatal)"
    authenticated --> connecting: "connect()"
    disconnected --> connecting: "connect() (with params)"
    connecting --> connected: "transport connected"
    connecting --> disconnected: "connection failed"
    connected --> ready: "bot-ready received"
    ready --> disconnected: "disconnect()"
    connected --> disconnected: "disconnect()"
    authenticated --> disconnected: "disconnect()"
```

**Sources:** [client-js/client/client.ts:383-472](), [client-js/client/transport.ts:33-104]()

## Connection Methods

The PipecatClient provides three primary methods for establishing connections, each serving different use cases in the connection lifecycle.

### startBot()

The `startBot()` method initiates a bot process by making a POST request to a server-side endpoint. This method handles the authentication phase and optionally returns connection parameters.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "PipecatClient"
    participant Helper as "makeRequest()"
    participant API as "Server API Endpoint"
    
    App->>Client: "startBot(APIRequest)"
    Client->>Client: "set state = 'authenticating'"
    Client->>Client: "create AbortController"
    Client->>Helper: "makeRequest(startBotParams)"
    Helper->>API: "POST with requestData"
    API-->>Helper: "response (TransportConnectionParams)"
    Helper-->>Client: "return response"
    Client->>Client: "set state = 'authenticated'"
    Client->>App: "onBotStarted(response)"
    Client-->>App: "return response"
```

The method accepts an `APIRequest` object containing:
- `endpoint`: The URL to POST to
- `headers`: Optional HTTP headers
- `requestData`: JSON-serializable data to send
- `timeout`: Optional timeout in milliseconds

If the request fails, the method triggers the `onError` callback with `fatal: true` and throws a `StartBotError`.

**Sources:** [client-js/client/client.ts:377-412](), [client-js/client/rest_helpers.ts:11-89](), [client-js/CHANGELOG.md:50-51]()

### connect()

The `connect()` method establishes a transport session using pre-obtained connection parameters. It handles device initialization, transport connection, and waits for the bot-ready signal.

```mermaid
flowchart TD
    A["connect(connectParams)"] --> B{"Transport state?"}
    B -->|"disconnected"| C["initDevices()"]
    B -->|"other"| D["Skip device init"]
    C --> E["transport.connect(connectParams)"]
    D --> E
    E --> F["transport.sendReadyMessage()"]
    F --> G["Wait for bot-ready"]
    G -->|"Success"| H["Resolve promise with BotReadyData"]
    G -->|"Error"| I["disconnect()"]
    I --> J["Reject promise"]
```

The method returns a Promise that resolves when the `bot-ready` message is received. The promise resolves with `BotReadyData` containing the bot's protocol version and optional metadata.

**Sources:** [client-js/client/client.ts:414-458](), [client-js/client/transport.ts:44-70]()

### startBotAndConnect()

The `startBotAndConnect()` method combines both authentication and connection phases into a single operation. This is the recommended approach for most applications.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "PipecatClient"
    participant Transport as "Transport"
    participant API as "Server API"
    participant Bot as "Pipecat Bot"
    
    App->>Client: "startBotAndConnect(APIRequest)"
    
    rect rgb(240, 240, 240)
    Note over Client,API: "Authentication Phase"
    Client->>Client: "initDevices() (if disconnected)"
    Client->>API: "startBot()"
    API-->>Client: "TransportConnectionParams"
    end
    
    rect rgb(240, 240, 240)
    Note over Client,Bot: "Connection Phase"
    Client->>Transport: "connect(params)"
    Transport->>Bot: "WebRTC/WebSocket handshake"
    Bot-->>Transport: "Track started"
    Transport->>Bot: "CLIENT_READY message"
    Bot-->>Transport: "BOT_READY message"
    Transport-->>Client: "handleMessage(BOT_READY)"
    end
    
    Client-->>App: "Promise resolves with BotReadyData"
```

This method handles device initialization before starting the bot, ensuring that media devices are ready before establishing the connection.

**Sources:** [client-js/client/client.ts:460-472](), [client-js/CHANGELOG.md:74-78]()

## Transport State Transitions

The Transport maintains a state machine that tracks the connection lifecycle. The `TransportState` type defines the following states:

| State | Description | Entry Point |
|-------|-------------|-------------|
| `disconnected` | Initial state, no connection | Constructor, after disconnect |
| `authenticating` | Performing API authentication | `startBot()` called |
| `authenticated` | API auth complete, not yet connected | `startBot()` completed |
| `connecting` | Establishing transport connection | `connect()` called |
| `connected` | Transport connected, awaiting bot-ready | Transport handshake complete |
| `ready` | Bot ready, full duplex communication | `BOT_READY` message received |

State changes trigger the `onTransportStateChanged` callback and emit the `TransportStateChanged` event.

**Sources:** [client-js/client/client.ts:203-206](), [client-js/client/transport.ts:33]()

## Message Exchange During Connection

The connection establishes bidirectional communication through a specific message exchange sequence. This exchange validates protocol compatibility and synchronizes client and bot readiness.

### Client-Ready Message

Once the transport connection is established and tracks are started, the client sends a `CLIENT_READY` message:

```mermaid
graph LR
    A["Transport.sendReadyMessage()"] --> B["RTVIMessage.clientReady()"]
    B --> C["Create CLIENT_READY message"]
    C --> D["Include version: RTVI_PROTOCOL_VERSION"]
    C --> E["Include about: AboutClientData"]
    E --> F["library: package name"]
    E --> G["library_version: package version"]
    E --> H["platform details (browser, etc)"]
    D --> I["Transport.sendMessage()"]
    H --> I
```

The `AboutClientData` is populated by calling `setAboutClient()` in the client constructor, which gathers information about the client library, platform, browser, and other environment details.

**Sources:** [client-js/rtvi/messages.ts:86-99](), [client-js/rtvi/messages.ts:231-239](), [client-js/client/client.ts:168]()

### Bot-Ready Message

The bot responds with a `BOT_READY` message containing its protocol version:

```mermaid
graph TD
    A["Bot sends BOT_READY"] --> B["Transport.handleMessage()"]
    B --> C["PipecatClient.handleMessage()"]
    C --> D{"Message type?"}
    D -->|"BOT_READY"| E["Extract BotReadyData"]
    E --> F["Parse version (major.minor.patch)"]
    F --> G{"Version < 1.0.0?"}
    G -->|"Yes"| H["Log compatibility warning"]
    G -->|"No"| I["Continue"]
    H --> J["Resolve _connectResolve promise"]
    I --> J
    J --> K["Call onBotReady callback"]
    K --> L["Emit BotReady event"]
```

The client validates the bot's version to ensure compatibility. Versions below 1.0.0 trigger a warning about potential incompatibilities.

**Sources:** [client-js/client/client.ts:674-687](), [client-js/rtvi/messages.ts:74-77]()

## Device Initialization

Device initialization is a critical part of the connection lifecycle, as it prepares the user's microphone, camera, and speakers for media streaming.

```mermaid
flowchart LR
    A["Initialization Triggers"] --> B["Manual: initDevices()"]
    A --> C["Automatic: connect() flow"]
    
    B --> D["Transport.initDevices()"]
    C --> E{"state == 'disconnected'?"}
    E -->|"Yes"| D
    E -->|"No"| F["Skip initialization"]
    
    D --> G["Request media permissions"]
    G --> H["Enumerate devices"]
    H --> I["Trigger device update events"]
```

The initialization can occur in three scenarios:
1. Explicitly via `PipecatClient.initDevices()`
2. Automatically during `connect()` if state is `disconnected`
3. Automatically during `startBotAndConnect()` before bot start

**Sources:** [client-js/client/client.ts:372-375](), [client-js/client/client.ts:442-444](), [client-js/client/client.ts:465-468]()

## Decorator Guards

The client uses TypeScript decorators to enforce connection state requirements on methods. Two key decorators protect the connection lifecycle:

### @transportAlreadyStarted

This decorator prevents calling connection methods when already connected:

```mermaid
graph TD
    A["Method called"] --> B["@transportAlreadyStarted check"]
    B --> C{"State in ['connecting', 'connected', 'ready']?"}
    C -->|"Yes"| D["Throw BotAlreadyStartedError"]
    C -->|"No"| E["Execute method"]
```

Applied to: `startBot()`, `connect()`, `startBotAndConnect()`

### @transportReady

This decorator ensures methods are only called when the bot is ready:

```mermaid
graph TD
    A["Method called"] --> B["@transportReady check"]
    B --> C{"State == 'ready'?"}
    C -->|"No"| D["Throw error"]
    C -->|"Yes"| E["Execute method"]
```

Applied to: `sendClientMessage()`, `sendClientRequest()`, `sendText()`, `appendToContext()`, `disconnectBot()`

**Sources:** [client-js/client/decorators.ts]() (referenced in [client-js/client/client.ts:34]()), [client-js/CHANGELOG.md:64-66]()

## Disconnection

The `disconnect()` method terminates the connection and cleans up resources. It can be called at any point in the lifecycle.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "PipecatClient"
    participant Dispatcher as "MessageDispatcher"
    participant Transport as "Transport"
    
    App->>Client: "disconnect()"
    Client->>Transport: "disconnect()"
    Transport->>Transport: "abort pending requests"
    Transport->>Transport: "_disconnect() (impl-specific)"
    Transport->>Transport: "stop media tracks"
    Transport->>Transport: "close connections"
    Transport->>Transport: "set state = 'disconnected'"
    Transport-->>Client: "onDisconnected callback"
    Client->>Dispatcher: "disconnect()"
    Dispatcher->>Dispatcher: "reject pending messages"
    Client-->>App: "Promise resolves"
```

The disconnect process:
1. Aborts any pending API requests via `AbortController`
2. Calls transport-specific disconnect logic
3. Cleans up the message dispatcher queue
4. Triggers `onDisconnected` callback and `Disconnected` event
5. Resets state to `disconnected`

**Sources:** [client-js/client/client.ts:478-481](), [client-js/client/transport.ts:94-99]()

## Error Handling During Connection

Errors during the connection lifecycle are handled through the error callback system. Fatal errors automatically trigger disconnection.

```mermaid
flowchart TD
    A["Error Occurs"] --> B{"Error Source"}
    B -->|"startBot() API call"| C["StartBotError thrown"]
    B -->|"Invalid connect params"| D["InvalidTransportParamsError"]
    B -->|"Transport connection"| E["Transport-specific error"]
    
    C --> F["onError(fatal: true)"]
    D --> G["onError called"]
    E --> G
    
    F --> H["disconnect() called"]
    G --> I["Promise rejected"]
    H --> I
```

**Error Types:**
- `StartBotError`: API request failed during `startBot()`
- `InvalidTransportParamsError`: Connection parameters are invalid
- `BotAlreadyStartedError`: Attempted to connect when already connected
- Fatal transport errors: Trigger automatic disconnection

All errors trigger the `onError` callback and emit the `Error` event. Fatal errors (`fatal: true` in error data) cause automatic disconnection.

**Sources:** [client-js/client/client.ts:389-408](), [client-js/client/client.ts:181-194](), [client-js/CHANGELOG.md:63-66]()

## Connection Lifecycle Example

A typical connection flow in application code:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant PC as "PipecatClient instance"
    participant Transport as "Transport implementation"
    participant Server as "Server endpoints"
    
    Note over App,PC: "Setup"
    App->>PC: "new PipecatClient({ transport, callbacks })"
    
    Note over App,Server: "Connection"
    App->>PC: "startBotAndConnect({ endpoint, requestData })"
    PC->>Server: "POST /connect"
    Server-->>PC: "{ room_url, token }"
    PC->>Transport: "connect(params)"
    Transport->>Transport: "join room, start media"
    Transport->>PC: "CLIENT_READY message sent"
    Server-->>PC: "BOT_READY message received"
    PC-->>App: "onBotReady callback fired"
    
    Note over App,Server: "Communication"
    App->>PC: "sendText('Hello')"
    PC->>Server: "SEND_TEXT message"
    Server-->>PC: "BOT_OUTPUT, BOT_LLM_TEXT messages"
    PC-->>App: "onBotOutput callbacks"
    
    Note over App,Server: "Teardown"
    App->>PC: "disconnect()"
    PC->>Transport: "leave room, stop tracks"
    PC-->>App: "onDisconnected callback"
```

**Sources:** [client-js/client/client.ts:154-361](), [client-js/CHANGELOG.md:16-56]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/logger.ts](client-js/client/logger.ts)
- [client-js/client/rest_helpers.ts](client-js/client/rest_helpers.ts)
- [client-js/client/transport.ts](client-js/client/transport.ts)
- [client-js/tests/client.spec.ts](client-js/tests/client.spec.ts)
- [client-js/tests/stubs/transport.ts](client-js/tests/stubs/transport.ts)
- [client-react/README.md](client-react/README.md)

</details>



The Transport Layer provides an abstraction for media streaming and communication with Pipecat servers. It separates the concerns of media device access, WebRTC/WebSocket connections, and message passing from the higher-level client logic. This layer must be implemented by provider-specific packages (such as `@pipecat-ai/daily-transport`) and cannot be used directly from this repository.

For information about the PipecatClient that uses transports, see [PipecatClient Class](#2.1). For details on the RTVI messages that transports send and receive, see [RTVI Protocol](#2.4).

## Overview

The Transport Layer acts as a pluggable interface between the `PipecatClient` and the actual media transport implementation. The client delegates all media operations, device management, and low-level communication to the transport, while maintaining control over the connection lifecycle and business logic.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Client Layer"
        PC["PipecatClient"]
        TW["TransportWrapper<br/>(Proxy)"]
    end
    
    subgraph "Transport Interface"
        TB["Transport<br/>(Abstract Base Class)"]
    end
    
    subgraph "Transport Implementations"
        DT["DailyTransport<br/>(@pipecat-ai/daily-transport)"]
        CT["CustomTransport<br/>(User-defined)"]
    end
    
    subgraph "Browser APIs"
        MD["navigator.mediaDevices"]
        WS["WebSocket/WebRTC"]
    end
    
    App -->|uses| PC
    PC -->|wraps| TW
    TW -->|proxies| TB
    DT -.->|implements| TB
    CT -.->|implements| TB
    DT -->|calls| MD
    DT -->|connects via| WS
    CT -->|calls| MD
    CT -->|connects via| WS
```

**Sources**: [client-js/client/transport.ts:28-129](), [README.md:25-54]()

## Transport Abstract Class

The `Transport` abstract class defines the contract that all transport implementations must fulfill. It is located at [client-js/client/transport.ts]() and provides method signatures for device management, connection handling, and message passing.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `_options` | `PipecatClientOptions` | Configuration options passed from PipecatClient |
| `_onMessage` | `(ev: RTVIMessage) => void` | Message handler callback from PipecatClient |
| `_callbacks` | `RTVIEventCallbacks` | Event callbacks for state changes |
| `_abortController` | `AbortController \| undefined` | Controller for aborting async operations |
| `_state` | `TransportState` | Current transport state |
| `_startBotParams` | `APIRequest \| undefined` | Parameters used to start the bot |

**Sources**: [client-js/client/transport.ts:28-35]()

### Required Abstract Methods

All transport implementations must provide concrete implementations of the following methods:

```mermaid
graph LR
    subgraph "Lifecycle Methods"
        Init["initialize()<br/>Wire up callbacks"]
        InitD["initDevices()<br/>Setup cam/mic"]
        Connect["_connect()<br/>Establish connection"]
        Disconnect["_disconnect()<br/>Teardown connection"]
        Ready["sendReadyMessage()<br/>Signal ready state"]
    end
    
    subgraph "Device Management"
        GetM["getAllMics()"]
        GetC["getAllCams()"]
        GetS["getAllSpeakers()"]
        UpdateM["updateMic(id)"]
        UpdateC["updateCam(id)"]
        UpdateS["updateSpeaker(id)"]
        EnableM["enableMic(bool)"]
        EnableC["enableCam(bool)"]
        EnableSS["enableScreenShare(bool)"]
    end
    
    subgraph "State & Communication"
        State["state getter/setter"]
        Validate["_validateConnectionParams()"]
        Send["sendMessage()"]
        Tracks["tracks()"]
    end
```

**Sources**: [client-js/client/transport.ts:39-128]()

## Transport Lifecycle

The transport follows a structured lifecycle managed by the `PipecatClient`. The client calls transport methods in a specific order to ensure proper initialization and connection.

```mermaid
sequenceDiagram
    participant PC as PipecatClient
    participant T as Transport
    participant Browser as Browser APIs
    participant Server as Pipecat Server
    
    Note over PC,Server: Construction Phase
    PC->>T: new Transport()
    PC->>T: initialize(options, messageHandler)
    T->>T: Store callbacks and options
    T->>T: Set state = "disconnected"
    
    Note over PC,Server: Device Initialization
    PC->>T: initDevices()
    T->>T: Set state = "initializing"
    T->>Browser: getUserMedia() for devices
    Browser-->>T: MediaStream
    T->>T: Set state = "initialized"
    T-->>PC: resolve()
    
    Note over PC,Server: Connection Phase
    PC->>T: connect(connectParams)
    T->>T: _validateConnectionParams()
    T->>T: Create AbortController
    T->>T: _connect(validatedParams)
    T->>T: Set state = "connecting"
    T->>Server: WebRTC/WebSocket handshake
    Server-->>T: Connection established
    T->>T: Set state = "connected"
    T->>T: sendReadyMessage()
    T->>T: Set state = "ready"
    T-->>PC: resolve()
    
    Note over PC,Server: Disconnection Phase
    PC->>T: disconnect()
    T->>T: Abort pending operations
    T->>T: _disconnect()
    T->>T: Set state = "disconnecting"
    T->>Server: Close connection
    T->>T: Set state = "disconnected"
    T-->>PC: resolve()
```

**Sources**: [client-js/client/transport.ts:38-104](), [client-js/tests/stubs/transport.ts:26-86]()

### Connection Methods

#### `initialize(options, messageHandler)`
Called once during `PipecatClient` construction to wire up callbacks and store the message handler. [client-js/client/transport.ts:39-42]()

#### `initDevices()`
Initializes camera and microphone access. Called either explicitly via `PipecatClient.initDevices()` or automatically during `PipecatClient.connect()` if not already called. [client-js/client/transport.ts:43-49]()

#### `connect(connectParams)`
Public method that validates parameters and establishes the connection. The actual connection logic is delegated to `_connect()`. [client-js/client/transport.ts:58-70]()

#### `_connect(connectParams)`
Abstract method where transport implementations establish their actual connection (WebRTC, WebSocket, etc.). [client-js/client/transport.ts:89]()

#### `disconnect()`
Aborts any pending operations and calls `_disconnect()` to tear down the connection. [client-js/client/transport.ts:94-99]()

#### `sendReadyMessage()`
Signals that the transport is ready to receive messages. Implementations should send a client-ready message to the bot. [client-js/client/transport.ts:101]()

**Sources**: [client-js/client/transport.ts:38-101]()

## Device Management Interface

The transport is responsible for all interactions with browser media APIs. The `PipecatClient` delegates device operations to the transport, which then handles the actual `getUserMedia()` calls and device enumeration.

### Device Enumeration Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getAllMics()` | `Promise<MediaDeviceInfo[]>` | Lists all available microphone devices |
| `getAllCams()` | `Promise<MediaDeviceInfo[]>` | Lists all available camera devices |
| `getAllSpeakers()` | `Promise<MediaDeviceInfo[]>` | Lists all available audio output devices |

**Sources**: [client-js/client/transport.ts:106-108]()

### Device Selection Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `updateMic(micId)` | `micId: string` | Switches to the specified microphone |
| `updateCam(camId)` | `camId: string` | Switches to the specified camera |
| `updateSpeaker(speakerId)` | `speakerId: string` | Switches to the specified audio output |

**Sources**: [client-js/client/transport.ts:110-112]()

### Device State Properties

| Property | Type | Description |
|----------|------|-------------|
| `selectedMic` | `MediaDeviceInfo \| Record<string, never>` | Currently selected microphone |
| `selectedCam` | `MediaDeviceInfo \| Record<string, never>` | Currently selected camera |
| `selectedSpeaker` | `MediaDeviceInfo \| Record<string, never>` | Currently selected audio output |

**Sources**: [client-js/client/transport.ts:114-116]()

### Device Enable/Disable Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `enableMic(enable)` | `enable: boolean` | Mutes or unmutes the microphone |
| `enableCam(enable)` | `enable: boolean` | Disables or enables the camera |
| `enableScreenShare(enable)` | `enable: boolean` | Starts or stops screen sharing |
| `isCamEnabled` | getter | Returns whether camera is enabled |
| `isMicEnabled` | getter | Returns whether microphone is enabled |
| `isSharingScreen` | getter | Returns whether screen share is active |

**Sources**: [client-js/client/transport.ts:118-123]()

## Message Handling

Transports are responsible for sending and receiving RTVI protocol messages. The transport receives a message handler during initialization and uses it to pass incoming messages to the client.

```mermaid
graph LR
    subgraph "Outbound Flow"
        PC1["PipecatClient<br/>sendMessage()"]
        MD["MessageDispatcher<br/>dispatch()"]
        T1["Transport<br/>sendMessage()"]
        S1["Pipecat Server"]
        
        PC1 --> MD
        MD --> T1
        T1 -->|WebRTC/WebSocket| S1
    end
    
    subgraph "Inbound Flow"
        S2["Pipecat Server"]
        T2["Transport<br/>_onMessage callback"]
        PC2["PipecatClient<br/>handleMessage()"]
        
        S2 -->|WebRTC/WebSocket| T2
        T2 --> PC2
    end
```

### `sendMessage(message: RTVIMessage)`
Sends an RTVI message to the bot. Implementations should serialize the message appropriately for their transport protocol. [client-js/client/transport.ts:125]()

### `_onMessage` Callback
A function provided during initialization that transports must call when receiving messages from the server. [client-js/client/transport.ts:30]()

**Sources**: [client-js/client/transport.ts:30](), [client-js/client/transport.ts:125](), [client-js/tests/stubs/transport.ts:40](), [client-js/tests/stubs/transport.ts:145-152]()

## Media Tracks Management

Transports manage both local (user's camera/microphone) and remote (bot's) media tracks. The `tracks()` method provides access to these tracks.

### Tracks Type Definition

```typescript
export type Tracks = {
  local: {
    audio?: MediaStreamTrack;
    video?: MediaStreamTrack;
    screenAudio?: MediaStreamTrack;
    screenVideo?: MediaStreamTrack;
  };
  bot?: {
    audio?: MediaStreamTrack;
    screenAudio?: undefined;
    screenVideo?: undefined;
    video?: MediaStreamTrack;
  };
};
```

The `tracks()` method returns the current state of all media tracks. React components and hooks use this to access tracks for rendering. [client-js/client/transport.ts:11-24](), [client-js/client/transport.ts:127]()

**Sources**: [client-js/client/transport.ts:11-24](), [client-js/client/transport.ts:127](), [client-js/tests/stubs/transport.ts:165-167]()

## Transport State Management

Transports maintain a `TransportState` that reflects the current stage of the connection lifecycle. The state must be updated by the transport implementation and triggers callbacks when changed.

### TransportState Values

| State | Description |
|-------|-------------|
| `"disconnected"` | Not connected to server |
| `"initializing"` | Initializing media devices |
| `"initialized"` | Devices ready, not connected |
| `"connecting"` | Establishing connection |
| `"connected"` | Connection established |
| `"ready"` | Ready to send/receive messages |
| `"disconnecting"` | Tearing down connection |

### State Getter and Setter

The transport must implement both a getter and setter for the `state` property. The setter typically triggers the `onTransportStateChanged` callback. [client-js/client/transport.ts:103-104]()

Example from TransportStub:
```typescript
private set state(state: TransportState) {
  if (this._state === state) return;
  
  this._state = state;
  this._callbacks.onTransportStateChanged?.(state);
}
```

**Sources**: [client-js/client/transport.ts:103-104](), [client-js/tests/stubs/transport.ts:154-163]()

## TransportWrapper Proxy

The `TransportWrapper` class creates a proxy around transport instances to prevent direct access to lifecycle methods. This ensures that the `PipecatClient` maintains control over the connection state and properly coordinates async operations.

```mermaid
graph TB
    subgraph "Application Code"
        App["App calls<br/>transport.enableMic()"]
    end
    
    subgraph "TransportWrapper Proxy"
        Proxy["Proxy Intercept"]
        Check{"Is method<br/>lifecycle-related?"}
        Block["Throw Error"]
        Forward["Forward to<br/>actual transport"]
    end
    
    subgraph "Actual Transport"
        Transport["Transport Implementation"]
    end
    
    App --> Proxy
    Proxy --> Check
    Check -->|Yes:<br/>initialize, connect,<br/>disconnect, etc.| Block
    Check -->|No:<br/>enableMic, updateCam,<br/>etc.| Forward
    Forward --> Transport
```

### Disabled Methods

The following methods are intercepted and blocked by the proxy:

| Method | Error Message |
|--------|---------------|
| `initialize()` | "Direct calls to initialize() are disabled and used internally by the PipecatClient." |
| `initDevices()` | "Direct calls to initDevices() are disabled. Please use the PipecatClient.initDevices() wrapper or let PipecatClient.connect() call it for you." |
| `sendReadyMessage()` | "Direct calls to sendReadyMessage() are disabled and used internally by the PipecatClient." |
| `connect()` | "Direct calls to connect() are disabled. Please use the PipecatClient.connect() wrapper." |
| `disconnect()` | "Direct calls to disconnect() are disabled. Please use the PipecatClient.disconnect() wrapper." |

All other methods and properties are forwarded to the underlying transport instance. [client-js/client/transport.ts:130-179]()

**Sources**: [client-js/client/transport.ts:130-179]()

## Connection Parameter Validation

Transports must implement `_validateConnectionParams()` to validate and potentially transform connection parameters before attempting to connect. This method is called by the base `connect()` implementation.

```typescript
abstract _validateConnectionParams(connectParams?: unknown): unknown;
```

If validation fails, the method should throw an error. The error will be wrapped in an `RTVIError` by the base class. [client-js/client/transport.ts:58-70](), [client-js/client/transport.ts:87]()

**Sources**: [client-js/client/transport.ts:58-70](), [client-js/client/transport.ts:87]()

## Bot Startup Parameters

Transports can track how the bot was started through the `startBotParams` property. This is useful for transports that need to know whether the bot was started via the REST API or through another mechanism.

```typescript
get startBotParams(): APIRequest | undefined
set startBotParams(startBotParams: APIRequest)
```

The `PipecatClient` sets this property when using `startBotAndConnect()`. [client-js/client/transport.ts:74-85]()

**Sources**: [client-js/client/transport.ts:74-85]()

## Implementing a Custom Transport

To create a custom transport implementation:

1. **Extend the Transport class**:
   ```typescript
   import { Transport } from "@pipecat-ai/client-js";
   
   export class MyTransport extends Transport {
     // Implementation
   }
   ```

2. **Implement all abstract methods** as documented above

3. **Manage transport state** by updating the `_state` property and triggering callbacks

4. **Handle media streams** by obtaining `getUserMedia()` tracks and managing them

5. **Wire up message handling** by calling `this._onMessage()` when receiving messages

6. **Implement connection logic** in `_connect()` and `_disconnect()`

Example stub implementation: [client-js/tests/stubs/transport.ts:14-171]()

**Sources**: [client-js/tests/stubs/transport.ts:14-171](), [README.md:40-54]()

## Using Transport Implementations

Applications do not directly instantiate transports but rather pass them to the `PipecatClient` constructor:

```typescript
import { PipecatClient } from "@pipecat-ai/client-js";
import { DailyTransport } from "@pipecat-ai/daily-transport";

const client = new PipecatClient({
  transport: new DailyTransport(),
  enableMic: true,
  enableCam: false,
});
```

After construction, the transport is available via `client.transport` but is wrapped in a `TransportWrapper` proxy. Applications can access non-lifecycle methods (like `enableMic()`) but cannot directly control connection state. [README.md:43-50]()

**Sources**: [README.md:43-50](), [README.md:86-114](), [client-js/README.md:21-48]()

## REST Helpers for Bot Startup

While not part of the transport itself, the REST helpers module provides utilities for making HTTP requests to bot startup endpoints. These are used in conjunction with transports during the `startBotAndConnect()` flow.

### APIRequest Interface

```typescript
export interface APIRequest {
  endpoint: string | URL | globalThis.Request;
  headers?: Headers;
  requestData?: Serializable;
  timeout?: number;
}
```

The `makeRequest()` function sends a POST request to the specified endpoint and returns the connection parameters needed by the transport. [client-js/client/rest_helpers.ts:11-89]()

**Sources**: [client-js/client/rest_helpers.ts:11-89]()

---

# Page: RTVI Protocol

# RTVI Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-js/CHANGELOG.md](client-js/CHANGELOG.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)

</details>



The RTVI (Real-Time Voice Interface) protocol defines the standardized message format and communication patterns used between Pipecat clients and servers. It provides a structured, bidirectional messaging protocol that supports real-time voice and video interactions, LLM processing, TTS generation, and custom application logic. This document describes the protocol specification, message types, communication patterns, and versioning.

For information about the transport layer that delivers RTVI messages, see page 2.3. For details on how messages are dispatched and correlated, see page 2.8.

## Protocol Versioning

The RTVI protocol follows semantic versioning. The current protocol version is defined in [client-js/rtvi/messages.ts:14]():

```typescript
export const RTVI_PROTOCOL_VERSION = "1.1.0";
export const RTVI_MESSAGE_LABEL = "rtvi-ai";
```

### Version History

| Version | Key Changes |
|---------|-------------|
| 1.1.0 | Added `send-text` and `bot-output` messages; deprecated `append-to-context` and `bot-transcription` |
| 1.0.0 | Initial stable release with client-ready/bot-ready handshake, removal of action/config messages |
| 0.2.x | Beta releases with action and configuration support (now removed) |

The protocol version is exchanged during the connection handshake. The client sends its version in the `client-ready` message, and the server responds with its version in the `bot-ready` message. If the server version is less than 1.0.0, the client logs a compatibility warning ([client-js/client/client.ts:680-684]()).

Sources: [client-js/rtvi/messages.ts:14-15](), [client-js/CHANGELOG.md:10-15](), [client-js/client/client.ts:674-687]()

## Message Structure

The RTVI protocol uses the `RTVIMessage` class to represent all communication between client and server. Each message follows a consistent structure:

**RTVIMessage Structure**
```mermaid
classDiagram
    class RTVIMessage {
        +string id
        +string label
        +string type
        +unknown data
        +constructor(type, data, id?)
        +static clientReady() RTVIMessage
        +static disconnectBot() RTVIMessage
        +static error(message, fatal) RTVIMessage
    }
```

Every `RTVIMessage` contains four fields:
- **id**: Unique identifier for the message, generated as a UUID slice (8 characters)
- **label**: Standard protocol label, always `"rtvi-ai"`
- **type**: Message type from the `RTVIMessageType` enum
- **data**: Message payload, structure varies by message type

Sources: [client-js/rtvi/messages.ts:218-248]()

## Message Types

The `RTVIMessageType` enum defines all message types in the protocol. Message types are organized by direction (client-to-server vs server-to-client) and purpose.

**RTVI Message Type Hierarchy**
```mermaid
graph TB
    subgraph "Client-to-Server Messages"
        CR["CLIENT_READY"]
        DB["DISCONNECT_BOT"]
        CM["CLIENT_MESSAGE"]
        ST["SEND_TEXT"]
        ATC["APPEND_TO_CONTEXT<br/>(deprecated)"]
    end
    
    subgraph "Server-to-Client Messages"
        subgraph "Connection & Control"
            BR["BOT_READY"]
            ERR["ERROR"]
            MET["METRICS"]
        end
        
        subgraph "Responses"
            SR["SERVER_RESPONSE"]
            ER["ERROR_RESPONSE"]
        end
        
        subgraph "Transcription"
            UT["USER_TRANSCRIPTION"]
            BO["BOT_OUTPUT"]
            BT["BOT_TRANSCRIPTION<br/>(deprecated)"]
        end
        
        subgraph "Speech Events"
            USS["USER_STARTED_SPEAKING"]
            UST["USER_STOPPED_SPEAKING"]
            BSS["BOT_STARTED_SPEAKING"]
            BST["BOT_STOPPED_SPEAKING"]
        end
        
        subgraph "LLM Events"
            ULT["USER_LLM_TEXT"]
            BLT["BOT_LLM_TEXT"]
            BLS["BOT_LLM_STARTED"]
            BLST["BOT_LLM_STOPPED"]
            LFC["LLM_FUNCTION_CALL"]
            BLSR["BOT_LLM_SEARCH_RESPONSE"]
        end
        
        subgraph "TTS Events"
            BTT["BOT_TTS_TEXT"]
            BTS["BOT_TTS_STARTED"]
            BTST["BOT_TTS_STOPPED"]
        end
    end
    
    subgraph "Bidirectional"
        SM["SERVER_MESSAGE"]
        LFCR["LLM_FUNCTION_CALL_RESULT"]
    end
```

### Message Categories

| Category | Direction | Message Types |
|----------|-----------|---------------|
| **Control** | Client → Server | `CLIENT_READY`, `DISCONNECT_BOT` |
| | Server → Client | `BOT_READY`, `ERROR`, `METRICS` |
| **Custom Messaging** | Client → Server | `CLIENT_MESSAGE`, `SEND_TEXT` |
| | Server → Client | `SERVER_RESPONSE`, `ERROR_RESPONSE`, `SERVER_MESSAGE` |
| **Transcription** | Server → Client | `USER_TRANSCRIPTION`, `BOT_OUTPUT` |
| **Speech Status** | Server → Client | `USER_STARTED_SPEAKING`, `USER_STOPPED_SPEAKING`, `BOT_STARTED_SPEAKING`, `BOT_STOPPED_SPEAKING` |
| **LLM Processing** | Server → Client | `USER_LLM_TEXT`, `BOT_LLM_TEXT`, `BOT_LLM_STARTED`, `BOT_LLM_STOPPED`, `BOT_LLM_SEARCH_RESPONSE` |
| **Function Calls** | Server → Client | `LLM_FUNCTION_CALL` |
| | Client → Server | `LLM_FUNCTION_CALL_RESULT` |
| **TTS Processing** | Server → Client | `BOT_TTS_TEXT`, `BOT_TTS_STARTED`, `BOT_TTS_STOPPED` |
| **Deprecated** | Various | `APPEND_TO_CONTEXT`, `BOT_TRANSCRIPTION` |

Sources: [client-js/rtvi/messages.ts:21-70](), [client-js/CHANGELOG.md:12-14]()

## Protocol Communication Patterns

The RTVI protocol supports several communication patterns for different use cases.

### Connection Handshake

The connection handshake establishes protocol compatibility between client and server:

**Connection Handshake Sequence**
```mermaid
sequenceDiagram
    participant Client as PipecatClient
    participant Transport
    participant Server as Pipecat Bot
    
    Note over Client,Server: Transport Connection Established
    
    Client->>Transport: sendReadyMessage()
    Transport->>Server: CLIENT_READY<br/>{version, about}
    
    Server->>Transport: BOT_READY<br/>{version, about}
    Transport->>Client: handleMessage(BOT_READY)
    
    Note over Client: Connection ready for messages
```

The `CLIENT_READY` message includes:
- Protocol version (`RTVI_PROTOCOL_VERSION`)
- Client information (`AboutClientData`) including library name, version, platform details

The `BOT_READY` message includes:
- Server protocol version
- Optional server information

Sources: [client-js/rtvi/messages.ts:231-239](), [client-js/client/client.ts:674-687]()

### Request-Response Pattern

Custom client-server messaging uses a request-response pattern with message correlation:

**Request-Response Flow**
```mermaid
sequenceDiagram
    participant App as Application
    participant Client as PipecatClient
    participant Dispatcher as MessageDispatcher
    participant Server as Bot
    
    App->>Client: sendClientRequest(msgType, data)
    Client->>Dispatcher: dispatch(msgData, CLIENT_MESSAGE)
    Dispatcher->>Server: CLIENT_MESSAGE<br/>{id, t: msgType, d: data}
    
    Server->>Dispatcher: SERVER_RESPONSE<br/>{id, d: result}
    Dispatcher->>Client: resolve(response)
    Client-->>App: Return result data
```

The dispatcher correlates responses with requests using the message `id` field. For more details on message dispatching, see page 2.8.

Sources: [client-js/client/client.ts:606-620](), [client-js/rtvi/messages.ts:218-228]()

### Event Notifications

Many messages are event notifications that flow from server to client without requiring a response:

**Event Notification Examples**
```mermaid
sequenceDiagram
    participant Server as Bot
    participant Client as PipecatClient
    participant App as Application
    
    Server->>Client: BOT_LLM_STARTED
    Client->>App: onBotLlmStarted()
    
    Server->>Client: BOT_LLM_TEXT<br/>{text: "Hello"}
    Client->>App: onBotLlmText({text})
    
    Server->>Client: BOT_LLM_STOPPED
    Client->>App: onBotLlmStopped()
    
    Server->>Client: BOT_TTS_STARTED
    Client->>App: onBotTtsStarted()
    
    Server->>Client: BOT_OUTPUT<br/>{text, spoken, aggregated_by}
    Client->>App: onBotOutput(data)
```

Sources: [client-js/client/client.ts:726-743]()

### Function Call Pattern

The protocol supports bidirectional function calling, where the LLM can invoke client-side functions:

**Function Call Protocol Flow**
```mermaid
sequenceDiagram
    participant Server as Bot/LLM
    participant Client as PipecatClient
    participant Handler as Registered Handler
    
    Server->>Client: LLM_FUNCTION_CALL<br/>{function_name, tool_call_id, args}
    
    Client->>Handler: functionCallback(params)
    Handler-->>Client: Return result
    
    Client->>Server: LLM_FUNCTION_CALL_RESULT<br/>{function_name, tool_call_id, args, result}
```

Function call handlers are registered via `registerFunctionCallHandler()`. When an `LLM_FUNCTION_CALL` message is received, the client automatically invokes the registered handler and sends the result back to the server.

Sources: [client-js/client/client.ts:753-792](), [client-js/rtvi/messages.ts:170-183]()

## Message Handling

The `RTVIClient` processes incoming messages through its `handleMessage` method, which:

1. Routes messages to appropriate handlers based on type
2. Triggers callbacks configured in the client options
3. Emits events for listeners
4. Resolves or rejects promises for messages in the queue

```mermaid
flowchart TD
    A["handleMessage()"] -->|"switch on message.type"| B{Message Type}
    B -->|"BOT_READY"| C["Clear timeout\nResolve connection\nTrigger onBotReady"]
    B -->|"CONFIG, ACTION_RESPONSE"| D["Resolve message\nTrigger callbacks"]
    B -->|"ERROR_RESPONSE"| E["Reject message\nTrigger onMessageError"]
    B -->|"Status messages"| F["Trigger appropriate callbacks"]
    B -->|"Custom/Helper messages"| G["Route to registered helpers"]
```

Sources: [client-js/src/client.ts:929-1042]()

### Message Event System

Messages trigger both callbacks and events, allowing for flexible integration patterns:

```mermaid
flowchart LR
    A["RTVIClient.handleMessage()"] -->|"message received"| B["Process message"]
    B -->|"trigger callback"| C["this._options.callbacks?.on[EventName]?()"]
    B -->|"emit event"| D["this.emit(RTVIEvent.[EventName])"]
```

Sources: [client-js/src/client.ts:210-377](), [client-js/src/events.ts:21-80]()

The event system provides both callback-style and event-emitter style interfaces, with a rich set of event types corresponding to message types:

```typescript
// Callback style
const client = new RTVIClient({
  callbacks: {
    onBotLlmText: (data) => console.log('Bot LLM text:', data)
  }
});

// Event emitter style
client.on(RTVIEvent.BotLlmText, (data) => {
  console.log('Bot LLM text:', data);
});
```

Sources: [client-js/src/client.ts:123-178](), [client-js/src/events.ts:82-142]()

## Action Messages

Action messages are a special type that allow the client to request specific operations from the server. They follow a standardized format:

```mermaid
classDiagram
    class RTVIActionRequest {
        +id: string
        +label: string
        +type: "action"
        +data: RTVIActionRequestData
    }
    
    class RTVIActionRequestData {
        +service: string
        +action: string
        +arguments?: Array~{name: string, value: unknown}~
    }
    
    class RTVIActionResponse {
        +id: string
        +label: string
        +type: "action-response"
        +data: {result: unknown}
    }
    
    RTVIActionRequest --|> RTVIMessage
    RTVIActionRequest --> RTVIActionRequestData
```

Sources: [client-js/src/messages.ts:184-201]()

Actions have two key features that differentiate them:

1. **Structured Format**: They follow a consistent service/action/arguments pattern
2. **Disconnected Operation**: They can work in both connected and disconnected states

### Connected vs. Disconnected Action Handling

```mermaid
flowchart TD
    A["client.action()"] -->|"call"| B["messageDispatcher.dispatchAction()"]
    B -->|"check state"| C{Client Connected?}
    
    C -->|"Yes"| D["transport.sendMessage(action)"]
    D -->|"await response"| E["Resolve promise"]
    
    C -->|"No"| F["HTTP POST to action endpoint"]
    F -->|"await response"| G["Call onMessage with response"]
    G -->|"process"| E
```

Sources: [client-js/src/messages.ts:242-294](), [client-js/src/client.ts:879-885]()

In the disconnected state, actions are sent via HTTP to the configured action endpoint, allowing for stateless operations without requiring a persistent WebSocket/WebRTC connection.

## Integration with Transport Layer

The message system relies on the transport layer for message delivery:

```mermaid
flowchart TD
    A["RTVIClient"] -->|"creates"| B["MessageDispatcher"]
    A -->|"initializes"| C["Transport"]
    
    B -->|"dispatch(message)"| D["sendMessage(message)"]
    D -->|"calls"| E["transport.sendMessage()"]
    
    C -->|"on message"| F["handleMessage callback"]
    F -->|"routes to"| G["client.handleMessage()"]
    G -->|"resolves via"| B
```

Sources: [client-js/src/client.ts:572-591](), [client-js/src/transport.ts:84]()

The transport layer is responsible for the actual delivery mechanism (WebSocket, WebRTC, etc.), while the message system handles the structure, correlation, and processing of messages.

## Common Message Patterns

The message system supports several common communication patterns:

### Request-Response

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: GET_CONFIG
    Server-->>Client: CONFIG
```

Example:
```typescript
// Request bot configuration
const config = await client.getConfig();
```

Sources: [client-js/src/client.ts:672-677]()

### Commands

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: UPDATE_CONFIG
    Server-->>Client: CONFIG
```

Example:
```typescript
// Update configuration
await client.updateConfig(newConfig);
```

Sources: [client-js/src/client.ts:686-696]()

### Events

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Server->>Client: BOT_STARTED_SPEAKING
    Note over Client: Triggers callback/event
    Server->>Client: BOT_STOPPED_SPEAKING
    Note over Client: Triggers callback/event
```

Sources: [client-js/src/client.ts:966-976]()

## Summary

The Message System is the communication backbone of the Pipecat client, providing:

1. **Standardized Message Format**: Structured messages with consistent properties
2. **Asynchronous Request-Response**: Promise-based API for sending messages and receiving responses
3. **Rich Event System**: Both callback and event-emitter interfaces for handling messages
4. **Action Interface**: Structured way to execute operations on the server
5. **Transport Independence**: Abstraction from the underlying transport mechanism

This architecture enables flexible, reliable communication between the client and server components of the Pipecat system.

Sources: [client-js/src/messages.ts](), [client-js/src/client.ts:929-1042]()

---

# Page: Device Management

# Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/rtvi/errors.ts](client-js/rtvi/errors.ts)
- [client-js/rtvi/events.ts](client-js/rtvi/events.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/README.md](client-react/README.md)
- [client-react/src/PipecatClientAudio.tsx](client-react/src/PipecatClientAudio.tsx)
- [client-react/src/PipecatClientCamToggle.tsx](client-react/src/PipecatClientCamToggle.tsx)
- [client-react/src/PipecatClientMicToggle.tsx](client-react/src/PipecatClientMicToggle.tsx)

</details>



## Purpose and Scope

This document covers the media device management system in the Pipecat client libraries. Device management encompasses enumerating available cameras, microphones, and speakers; selecting specific devices; enabling or disabling media streams; accessing media tracks; and handling screen sharing. The system follows a three-tier architecture where the `PipecatClient` provides a high-level API, delegates to the `Transport` layer for browser API interaction, and propagates state changes through events.

For information about the Transport abstraction and its role in media streaming, see [Transport Layer](#2.3). For information about device-related events and callbacks, see [Event System](#2.6). For React-specific device control components and hooks, see [Control Components](#3.4) and [Hooks](#3.5).

## Architecture Overview

The device management system separates concerns across three layers: the application layer interacts with the `PipecatClient` API, which delegates to the `Transport` implementation, which in turn interfaces with browser `MediaDevices` APIs. State changes flow upward through events.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        ReactHooks["React Hooks<br/>usePipecatClientCamControl<br/>usePipecatClientMicControl<br/>usePipecatClientMediaDevices"]
    end
    
    subgraph "PipecatClient API"
        InitDevices["initDevices()"]
        GetDevices["getAllMics()<br/>getAllCams()<br/>getAllSpeakers()"]
        SelectDevices["updateMic(micId)<br/>updateCam(camId)<br/>updateSpeaker(speakerId)"]
        EnableDevices["enableMic(enable)<br/>enableCam(enable)<br/>enableScreenShare(enable)"]
        GetState["selectedMic<br/>selectedCam<br/>selectedSpeaker<br/>isMicEnabled<br/>isCamEnabled<br/>isSharingScreen"]
        GetTracks["tracks()"]
    end
    
    subgraph "Transport Layer"
        TransportDevices["Transport Device Methods<br/>Concrete implementation<br/>of device access"]
    end
    
    subgraph "Browser APIs"
        MediaDevices["navigator.mediaDevices<br/>getUserMedia()<br/>enumerateDevices()<br/>getDisplayMedia()"]
    end
    
    subgraph "Event Propagation"
        Events["RTVIEvent<br/>AvailableMicsUpdated<br/>MicUpdated<br/>CamUpdated<br/>DeviceError<br/>TrackStarted<br/>ScreenShareError"]
    end
    
    App -->|calls| InitDevices
    App -->|calls| GetDevices
    App -->|calls| SelectDevices
    App -->|calls| EnableDevices
    App -->|reads| GetState
    App -->|calls| GetTracks
    ReactHooks -->|wraps| GetDevices
    ReactHooks -->|wraps| SelectDevices
    ReactHooks -->|wraps| EnableDevices
    
    InitDevices -->|delegates| TransportDevices
    GetDevices -->|delegates| TransportDevices
    SelectDevices -->|delegates| TransportDevices
    EnableDevices -->|delegates| TransportDevices
    GetState -->|reads from| TransportDevices
    GetTracks -->|delegates| TransportDevices
    
    TransportDevices -->|calls| MediaDevices
    
    TransportDevices -.->|triggers| Events
    Events -.->|notifies| App
    Events -.->|notifies| ReactHooks
```

**Sources:** [client-js/client/client.ts:372-579](), [client-react/src/PipecatClientMicToggle.tsx](), [client-react/src/PipecatClientCamToggle.tsx]()

## Device Initialization

Before using media devices, the application must initialize them by calling `initDevices()`. This method triggers the transport to request permissions and prepare device access. Initialization typically occurs during the connection flow but can be called explicitly.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "PipecatClient"
    participant Transport as "Transport"
    participant Browser as "navigator.mediaDevices"
    
    App->>Client: initDevices()
    Client->>Transport: initDevices()
    Transport->>Browser: getUserMedia()
    Browser-->>Transport: MediaStream
    Transport-->>Client: void
    Client-->>App: Promise<void>
    
    Note over Transport,Browser: Transport implementation<br/>requests permissions<br/>and initializes devices
```

**Method Signature:**

[client-js/client/client.ts:372-375]()
```typescript
public async initDevices() {
  await this._transport.initDevices();
}
```

The `initDevices()` method is automatically called during `connect()` if the transport state is `"disconnected"` [client-js/client/client.ts:442-444](). Applications can also call it explicitly before connection to request permissions earlier in the user flow.

**Sources:** [client-js/client/client.ts:372-375](), [client-js/client/client.ts:442-444](), [client-js/client/client.ts:466-468]()

## Device Enumeration

The client provides methods to enumerate available media devices. These methods return arrays of `MediaDeviceInfo` objects containing device identifiers and labels.

### Enumeration Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `getAllMics()` | `Promise<MediaDeviceInfo[]>` | Lists all available microphones |
| `getAllCams()` | `Promise<MediaDeviceInfo[]>` | Lists all available cameras |
| `getAllSpeakers()` | `Promise<MediaDeviceInfo[]>` | Lists all available speakers (output devices) |

**Implementation:**

[client-js/client/client.ts:517-527]()
```typescript
public async getAllMics(): Promise<MediaDeviceInfo[]> {
  return await this._transport.getAllMics();
}

public async getAllCams(): Promise<MediaDeviceInfo[]> {
  return await this._transport.getAllCams();
}

public async getAllSpeakers(): Promise<MediaDeviceInfo[]> {
  return await this._transport.getAllSpeakers();
}
```

Each method delegates to the corresponding transport method, which queries `navigator.mediaDevices.enumerateDevices()` and filters by device kind.

### Device List Updates

When the available device list changes (e.g., a device is plugged in or unplugged), the transport emits update events:

- `onAvailableCamsUpdated` / `RTVIEvent.AvailableCamsUpdated`
- `onAvailableMicsUpdated` / `RTVIEvent.AvailableMicsUpdated`
- `onAvailableSpeakersUpdated` / `RTVIEvent.AvailableSpeakersUpdated`

**Sources:** [client-js/client/client.ts:517-527](), [client-js/client/client.ts:79-81](), [client-js/rtvi/events.ts:83-85]()

## Device Selection

Applications can query the currently selected device and update the selection at runtime. The client maintains state for the selected microphone, camera, and speaker.

### Current Selection

The client exposes getters for the currently selected device:

[client-js/client/client.ts:529-539]()
```typescript
public get selectedMic() {
  return this._transport.selectedMic;
}

public get selectedCam() {
  return this._transport.selectedCam;
}

public get selectedSpeaker() {
  return this._transport.selectedSpeaker;
}
```

Each getter returns a `MediaDeviceInfo` object or `undefined` if no device is selected.

### Updating Selection

To change the selected device, call the update methods with the desired device ID:

[client-js/client/client.ts:541-551]()
```typescript
public updateMic(micId: string) {
  this._transport.updateMic(micId);
}

public updateCam(camId: string) {
  this._transport.updateCam(camId);
}

public updateSpeaker(speakerId: string) {
  this._transport.updateSpeaker(speakerId);
}
```

When a device is successfully updated, the transport emits update events:

- `onCamUpdated` / `RTVIEvent.CamUpdated`
- `onMicUpdated` / `RTVIEvent.MicUpdated`
- `onSpeakerUpdated` / `RTVIEvent.SpeakerUpdated`

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "PipecatClient"
    participant Transport as "Transport"
    participant Browser as "navigator.mediaDevices"
    
    App->>Client: updateMic("device-id-123")
    Client->>Transport: updateMic("device-id-123")
    Transport->>Browser: getUserMedia({deviceId: "device-id-123"})
    Browser-->>Transport: MediaStream
    Transport-->>Client: onMicUpdated callback
    Client-->>App: RTVIEvent.MicUpdated
```

**Sources:** [client-js/client/client.ts:529-551](), [client-js/client/client.ts:82-84](), [client-js/rtvi/events.ts:86-88]()

## Device Control

The client provides methods to enable or disable microphone, camera, and screen sharing. These methods control whether media is actively being captured and transmitted.

### Enable/Disable Methods

[client-js/client/client.ts:553-579]()
```typescript
public enableMic(enable: boolean) {
  this._transport.enableMic(enable);
}

public get isMicEnabled(): boolean {
  return this._transport.isMicEnabled;
}

public enableCam(enable: boolean) {
  this._transport.enableCam(enable);
}

public get isCamEnabled(): boolean {
  return this._transport.isCamEnabled;
}

public enableScreenShare(enable: boolean) {
  return this._transport.enableScreenShare(enable);
}

public get isSharingScreen(): boolean {
  return this._transport.isSharingScreen;
}
```

### State Properties

| Property | Type | Description |
|----------|------|-------------|
| `isMicEnabled` | `boolean` | Whether the microphone is actively capturing audio |
| `isCamEnabled` | `boolean` | Whether the camera is actively capturing video |
| `isSharingScreen` | `boolean` | Whether screen sharing is active |

### Initial Configuration

The initial enabled state for microphone and camera can be specified in `PipecatClientOptions`:

[client-js/client/client.ts:119-150]()
```typescript
export interface PipecatClientOptions {
  transport: Transport;
  callbacks?: RTVIEventCallbacks;
  
  /**
   * Enable user mic input
   * Default to true
   */
  enableMic?: boolean;

  /**
   * Enable user cam input
   * Default to false
   */
  enableCam?: boolean;

  /**
   * Enable screen sharing
   * Default to false
   */
  enableScreenShare?: boolean;
}
```

Default values are applied in the constructor [client-js/client/client.ts:348-354]():
- `enableMic`: `true`
- `enableCam`: `false`
- `enableScreenShare`: `false`

**Sources:** [client-js/client/client.ts:119-150](), [client-js/client/client.ts:348-354](), [client-js/client/client.ts:553-579]()

## Media Tracks

The client provides access to the underlying `MediaStreamTrack` objects for both local and remote participants. Tracks represent the actual media streams being captured or received.

### Accessing Tracks

The `tracks()` method returns a `Tracks` object containing all available tracks:

[client-js/client/client.ts:569-571]()
```typescript
public tracks(): Tracks {
  return this._transport.tracks();
}
```

The `Tracks` type is defined in the transport interface [client-js/client/transport.ts]() and typically includes:

| Track Type | Description |
|------------|-------------|
| Local audio | Microphone input track |
| Local video | Camera input track |
| Bot audio | Audio received from the bot |
| Bot video | Video received from the bot (if applicable) |
| Screen audio | Audio from screen share |
| Screen video | Video from screen share |

### Track Events

The transport emits events when tracks start or stop:

- `onTrackStarted` / `RTVIEvent.TrackStarted` - Fired when a media track begins
- `onTrackStopped` / `RTVIEvent.TrackStopped` - Fired when a media track ends
- `onScreenTrackStarted` / `RTVIEvent.ScreenTrackStarted` - Fired when a screen share track begins
- `onScreenTrackStopped` / `RTVIEvent.ScreenTrackStopped` - Fired when a screen share track ends

```mermaid
graph LR
    subgraph "Local Tracks"
        LocalMic["Local Audio<br/>(microphone)"]
        LocalCam["Local Video<br/>(camera)"]
        ScreenAudio["Screen Audio"]
        ScreenVideo["Screen Video"]
    end
    
    subgraph "Remote Tracks"
        BotAudio["Bot Audio"]
        BotVideo["Bot Video"]
    end
    
    subgraph "Track Events"
        TrackStarted["TrackStarted"]
        TrackStopped["TrackStopped"]
        ScreenTrackStarted["ScreenTrackStarted"]
        ScreenTrackStopped["ScreenTrackStopped"]
    end
    
    LocalMic -.->|triggers| TrackStarted
    LocalCam -.->|triggers| TrackStarted
    BotAudio -.->|triggers| TrackStarted
    BotVideo -.->|triggers| TrackStarted
    
    ScreenAudio -.->|triggers| ScreenTrackStarted
    ScreenVideo -.->|triggers| ScreenTrackStarted
```

**Sources:** [client-js/client/client.ts:569-571](), [client-js/client/client.ts:86-95](), [client-js/rtvi/events.ts:73-77]()

## Screen Sharing

Screen sharing functionality allows users to share their screen, application window, or browser tab with the bot.

### Enabling Screen Share

Call `enableScreenShare()` with `true` to initiate screen sharing:

[client-js/client/client.ts:573-575]()
```typescript
public enableScreenShare(enable: boolean) {
  return this._transport.enableScreenShare(enable);
}
```

When called with `true`, the transport invokes `navigator.mediaDevices.getDisplayMedia()`, which prompts the user to select what to share. When called with `false`, it stops any active screen share.

### Screen Share State

Query the current screen sharing state:

[client-js/client/client.ts:577-579]()
```typescript
public get isSharingScreen(): boolean {
  return this._transport.isSharingScreen;
}
```

### Screen Share Events

Screen sharing generates specific track events:

- `onScreenTrackStarted` / `RTVIEvent.ScreenTrackStarted` - Screen share track begins [client-js/client/client.ts:88-91]()
- `onScreenTrackStopped` / `RTVIEvent.ScreenTrackStopped` - Screen share track ends [client-js/client/client.ts:92-95]()
- `onScreenShareError` / `RTVIEvent.ScreenShareError` - Screen share error occurs [client-js/client/client.ts:96]()

The `ScreenShareError` event is fired when the user cancels the screen share prompt or when browser permissions prevent screen capture.

**Sources:** [client-js/client/client.ts:573-579](), [client-js/client/client.ts:88-96](), [client-js/rtvi/events.ts:75-77]()

## Error Handling

Device-related errors are reported through the `DeviceError` class and associated events. Errors can occur during device initialization, permission requests, or when devices become unavailable.

### DeviceError Class

[client-js/rtvi/errors.ts:92-107]()
```typescript
export class DeviceError extends RTVIError {
  readonly devices: DeviceArray;
  readonly type: DeviceErrorType;
  readonly details: DeviceErrorDetails | undefined;
  
  constructor(
    devices: DeviceArray,
    type: DeviceErrorType,
    message?: string,
    details?: DeviceErrorDetails
  ) {
    super(message ?? `Device error for ${devices.join(", ")}: ${type}`);
    this.devices = devices;
    this.type = type;
    this.details = details;
  }
}
```

### Device Error Types

[client-js/rtvi/errors.ts:79-90]()

| Type | Description |
|------|-------------|
| `"in-use"` | Device is already in use by another application |
| `"permissions"` | User denied permission to access the device |
| `"undefined-mediadevices"` | `navigator.mediaDevices` is not available (non-HTTPS context) |
| `"not-found"` | Requested device was not found |
| `"constraints"` | Device constraints could not be satisfied |
| `"unknown"` | An unknown error occurred |

```typescript
export type DeviceArray = Array<"cam" | "mic" | "speaker">;

export type DeviceErrorType =
  | "in-use"
  | "permissions"
  | "undefined-mediadevices"
  | "not-found"
  | "constraints"
  | "unknown";

export type DeviceErrorDetails = Record<
  string,
  string | boolean | number | Error
>;
```

### Device Error Events

When a device error occurs, the transport emits:

- `onDeviceError` callback [client-js/client/client.ts:85]()
- `RTVIEvent.DeviceError` event [client-js/rtvi/events.ts:89]()

Applications should subscribe to these events to handle device errors gracefully:

```mermaid
sequenceDiagram
    participant Transport as "Transport"
    participant Browser as "Browser API"
    participant Client as "PipecatClient"
    participant App as "Application"
    
    Transport->>Browser: getUserMedia()
    Browser-->>Transport: Error (NotAllowedError)
    Transport->>Transport: Create DeviceError
    Transport->>Client: onDeviceError callback
    Client->>App: RTVIEvent.DeviceError
    
    Note over App: Handle error:<br/>- Show permission prompt<br/>- Disable device control<br/>- Display error message
```

**Sources:** [client-js/rtvi/errors.ts:79-107](), [client-js/client/client.ts:85](), [client-js/client/client.ts:259-262](), [client-js/rtvi/events.ts:89]()

## Event System Integration

Device management integrates with the client's event system through both callbacks and event emission. This dual pattern allows applications to choose between functional callbacks or event listeners.

### Device-Related Callbacks

The `RTVIEventCallbacks` interface defines optional callbacks for device events [client-js/client/client.ts:79-96]():

```typescript
export type RTVIEventCallbacks = Partial<{
  onAvailableCamsUpdated: (cams: MediaDeviceInfo[]) => void;
  onAvailableMicsUpdated: (mics: MediaDeviceInfo[]) => void;
  onAvailableSpeakersUpdated: (speakers: MediaDeviceInfo[]) => void;
  onCamUpdated: (cam: MediaDeviceInfo) => void;
  onMicUpdated: (mic: MediaDeviceInfo) => void;
  onSpeakerUpdated: (speaker: MediaDeviceInfo) => void;
  onDeviceError: (error: RTVIErrors.DeviceError) => void;
  onTrackStarted: (track: MediaStreamTrack, participant?: Participant) => void;
  onTrackStopped: (track: MediaStreamTrack, participant?: Participant) => void;
  onScreenTrackStarted: (track: MediaStreamTrack, participant?: Participant) => void;
  onScreenTrackStopped: (track: MediaStreamTrack, participant?: Participant) => void;
  onScreenShareError: (errorMessage: string) => void;
}>;
```

### Event Wrapping

The client wraps transport callbacks with event emission [client-js/client/client.ts:235-262]():

```typescript
onAvailableCamsUpdated: (cams) => {
  options?.callbacks?.onAvailableCamsUpdated?.(cams);
  this.emit(RTVIEvent.AvailableCamsUpdated, cams);
},
onAvailableMicsUpdated: (mics) => {
  options?.callbacks?.onAvailableMicsUpdated?.(mics);
  this.emit(RTVIEvent.AvailableMicsUpdated, mics);
},
// ... similar for all device callbacks
```

This architecture allows applications to use either pattern:

**Callback approach:**
```typescript
const client = new PipecatClient({
  transport: new DailyTransport(),
  callbacks: {
    onMicUpdated: (mic) => {
      console.log("Microphone updated:", mic.label);
    }
  }
});
```

**Event listener approach:**
```typescript
client.on(RTVIEvent.MicUpdated, (mic) => {
  console.log("Microphone updated:", mic.label);
});
```

**Sources:** [client-js/client/client.ts:79-96](), [client-js/client/client.ts:235-262](), [client-js/rtvi/events.ts:83-90]()

## React Integration

The React client library provides hooks and components that wrap device management functionality with React-specific patterns.

### Device Control Hooks

#### usePipecatClientMicControl

Provides microphone control functionality:

```typescript
const { enableMic, isMicEnabled } = usePipecatClientMicControl();
```

#### usePipecatClientCamControl

Provides camera control functionality:

```typescript
const { enableCam, isCamEnabled } = usePipecatClientCamControl();
```

#### usePipecatClientMediaDevices

Provides device enumeration and selection:

```typescript
const {
  availableCams,
  availableMics,
  availableSpeakers,
  selectedCam,
  selectedMic,
  selectedSpeaker,
  updateCam,
  updateMic,
  updateSpeaker
} = usePipecatClientMediaDevices();
```

### Headless Control Components

React provides headless components for device control that handle state management internally:

#### PipecatClientMicToggle

[client-react/src/PipecatClientMicToggle.tsx:31-55]()
```typescript
<PipecatClientMicToggle
  onMicEnabledChanged={(enabled) => console.log("Mic:", enabled)}
  disabled={false}
>
  {({ disabled, isMicEnabled, onClick }) => (
    <button disabled={disabled} onClick={onClick}>
      {isMicEnabled ? "Mute" : "Unmute"}
    </button>
  )}
</PipecatClientMicToggle>
```

#### PipecatClientCamToggle

[client-react/src/PipecatClientCamToggle.tsx:31-55]()
```typescript
<PipecatClientCamToggle
  onCamEnabledChanged={(enabled) => console.log("Cam:", enabled)}
  disabled={false}
>
  {({ disabled, isCamEnabled, onClick }) => (
    <button disabled={disabled} onClick={onClick}>
      {isCamEnabled ? "Turn off" : "Turn on"}
    </button>
  )}
</PipecatClientCamToggle>
```

### React Device Management Flow

```mermaid
graph TB
    subgraph "React Component"
        Component["React Component"]
        Hook["usePipecatClientMicControl"]
        ToggleComponent["PipecatClientMicToggle"]
    end
    
    subgraph "React Context"
        Provider["PipecatClientProvider"]
        StateProvider["PipecatClientStateProvider"]
    end
    
    subgraph "Core Client"
        Client["PipecatClient"]
        EnableMic["enableMic(enable)"]
        IsMicEnabled["isMicEnabled"]
    end
    
    Component -->|uses| Hook
    Component -->|renders| ToggleComponent
    Hook -->|reads from| StateProvider
    ToggleComponent -->|uses| Hook
    
    StateProvider -->|provides| Client
    Hook -->|calls| EnableMic
    Hook -->|reads| IsMicEnabled
    
    EnableMic -->|updates| IsMicEnabled
    IsMicEnabled -.->|triggers| StateProvider
    StateProvider -.->|updates| Hook
```

**Sources:** [client-react/src/PipecatClientMicToggle.tsx](), [client-react/src/PipecatClientCamToggle.tsx](), [client-react/README.md:200-268]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/rtvi/errors.ts](client-js/rtvi/errors.ts)
- [client-js/rtvi/events.ts](client-js/rtvi/events.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/README.md](client-react/README.md)
- [client-react/src/PipecatClientAudio.tsx](client-react/src/PipecatClientAudio.tsx)
- [client-react/src/PipecatClientCamToggle.tsx](client-react/src/PipecatClientCamToggle.tsx)
- [client-react/src/PipecatClientMicToggle.tsx](client-react/src/PipecatClientMicToggle.tsx)

</details>



## Purpose and Scope

This document describes the event system in `@pipecat-ai/client-js`, which provides notification of state changes, bot messages, and media events throughout the client lifecycle. The event system supports both callback functions and event listener patterns for maximum flexibility.

For information about the message protocol that triggers these events, see [RTVI Protocol](#2.4). For device-specific events, see [Device Management](#2.5).

## Event System Architecture

The `PipecatClient` implements a dual callback/event emission pattern using Node.js EventEmitter with TypeScript type safety.

```mermaid
graph TB
    subgraph "Event System Core"
        RTVIEventEmitter["RTVIEventEmitter<br/>(extends EventEmitter)"]
        PipecatClient["PipecatClient<br/>(extends RTVIEventEmitter)"]
        TypedEmitter["TypedEmitter&lt;RTVIEvents&gt;<br/>(Type-safe event typing)"]
    end
    
    subgraph "Event Sources"
        Transport["Transport<br/>(media & connection events)"]
        HandleMessage["handleMessage()<br/>(bot message events)"]
        MessageDispatcher["MessageDispatcher<br/>(request/response events)"]
    end
    
    subgraph "Event Consumers"
        Callbacks["RTVIEventCallbacks<br/>(callback functions)"]
        Listeners["Event Listeners<br/>(.on / .off methods)"]
        ReactHooks["React Hooks<br/>(useRTVIClientEvent)"]
    end
    
    TypedEmitter -.->|"provides typing"| RTVIEventEmitter
    RTVIEventEmitter -.->|"inherited by"| PipecatClient
    
    Transport -->|"triggers callbacks"| PipecatClient
    HandleMessage -->|"triggers callbacks"| PipecatClient
    MessageDispatcher -->|"triggers callbacks"| PipecatClient
    
    PipecatClient -->|"calls"| Callbacks
    PipecatClient -->|"emits to"| Listeners
    PipecatClient -->|"emits to"| ReactHooks
```

**Sources**: [client-js/client/client.ts:7-9](), [client-js/client/client.ts:152-154]()

### Core Components

| Component | Description | Location |
|-----------|-------------|----------|
| `RTVIEventEmitter` | Base class extending Node's EventEmitter with TypeScript typing | [client-js/client/client.ts:152]() |
| `RTVIEvents` | Type definition for all event signatures | [client-js/rtvi/events.ts:92-162]() |
| `RTVIEvent` | Enum of all event names | [client-js/rtvi/events.ts:21-90]() |
| `RTVIEventCallbacks` | Interface for callback functions | [client-js/client/client.ts:60-117]() |

**Sources**: [client-js/client/client.ts:152-154](), [client-js/rtvi/events.ts:21-162](), [client-js/client/client.ts:60-117]()

## Event Categories and Types

Events are organized into functional categories, each corresponding to different aspects of the client lifecycle.

### Connection State Events

| Event | Callback | Triggered When | Data Type |
|-------|----------|----------------|-----------|
| `RTVIEvent.Connected` | `onConnected` | User transport connection established | none |
| `RTVIEvent.Disconnected` | `onDisconnected` | User transport connection closed | none |
| `RTVIEvent.TransportStateChanged` | `onTransportStateChanged` | Transport state changes | `TransportState` |

**Sources**: [client-js/rtvi/events.ts:22-25](), [client-js/client/client.ts:195-206]()

### Bot Lifecycle Events

| Event | Callback | Triggered When | Data Type |
|-------|----------|----------------|-----------|
| `RTVIEvent.BotStarted` | `onBotStarted` | Bot initialization endpoint returns | `unknown` |
| `RTVIEvent.BotConnected` | `onBotConnected` | Bot joins transport session | `Participant` |
| `RTVIEvent.BotReady` | `onBotReady` | Bot sends ready message | `BotReadyData` |
| `RTVIEvent.BotDisconnected` | `onBotDisconnected` | Bot leaves transport session | `Participant` |

**Sources**: [client-js/rtvi/events.ts:28-31](), [client-js/client/client.ts:263-278]()

### Media Events

| Event | Callback | Triggered When | Data Type |
|-------|----------|----------------|-----------|
| `RTVIEvent.TrackStarted` | `onTrackStarted` | Media track starts | `MediaStreamTrack, Participant?` |
| `RTVIEvent.TrackStopped` | `onTrackStopped` | Media track stops | `MediaStreamTrack, Participant?` |
| `RTVIEvent.ScreenTrackStarted` | `onScreenTrackStarted` | Screen share track starts | `MediaStreamTrack, Participant?` |
| `RTVIEvent.ScreenTrackStopped` | `onScreenTrackStopped` | Screen share track stops | `MediaStreamTrack, Participant?` |
| `RTVIEvent.ScreenShareError` | `onScreenShareError` | Screen share fails | `string` |
| `RTVIEvent.LocalAudioLevel` | `onLocalAudioLevel` | Local audio level updates | `number` |
| `RTVIEvent.RemoteAudioLevel` | `onRemoteAudioLevel` | Remote audio level updates | `number, Participant` |

**Sources**: [client-js/rtvi/events.ts:73-80](), [client-js/client/client.ts:215-234]()

### Device Events

| Event | Callback | Triggered When | Data Type |
|-------|----------|----------------|-----------|
| `RTVIEvent.AvailableCamsUpdated` | `onAvailableCamsUpdated` | Camera list changes | `MediaDeviceInfo[]` |
| `RTVIEvent.AvailableMicsUpdated` | `onAvailableMicsUpdated` | Microphone list changes | `MediaDeviceInfo[]` |
| `RTVIEvent.AvailableSpeakersUpdated` | `onAvailableSpeakersUpdated` | Speaker list changes | `MediaDeviceInfo[]` |
| `RTVIEvent.CamUpdated` | `onCamUpdated` | Selected camera changes | `MediaDeviceInfo` |
| `RTVIEvent.MicUpdated` | `onMicUpdated` | Selected microphone changes | `MediaDeviceInfo` |
| `RTVIEvent.SpeakerUpdated` | `onSpeakerUpdated` | Selected speaker changes | `MediaDeviceInfo` |
| `RTVIEvent.DeviceError` | `onDeviceError` | Device access error occurs | `DeviceError` |

**Sources**: [client-js/rtvi/events.ts:83-89](), [client-js/client/client.ts:235-262]()

### Voice Activity Events

| Event | Callback | Triggered When | Data Type |
|-------|----------|----------------|-----------|
| `RTVIEvent.BotStartedSpeaking` | `onBotStartedSpeaking` | Bot begins speaking | none |
| `RTVIEvent.BotStoppedSpeaking` | `onBotStoppedSpeaking` | Bot stops speaking | none |
| `RTVIEvent.UserStartedSpeaking` | `onUserStartedSpeaking` | User begins speaking | none |
| `RTVIEvent.UserStoppedSpeaking` | `onUserStoppedSpeaking` | User stops speaking | none |

**Sources**: [client-js/rtvi/events.ts:43-46](), [client-js/client/client.ts:279-303]()

### Transcription Events

| Event | Callback | Triggered When | Data Type |
|-------|----------|----------------|-----------|
| `RTVIEvent.UserTranscript` | `onUserTranscript` | User speech transcribed | `TranscriptData` |
| `RTVIEvent.BotOutput` | `onBotOutput` | Bot produces output text | `BotOutputData` |
| `RTVIEvent.BotTranscript` | `onBotTranscript` | Bot text transcribed (deprecated) | `BotLLMTextData` |

**Sources**: [client-js/rtvi/events.ts:49-52](), [client-js/client/client.ts:303-320]()

### LLM Events

| Event | Callback | Triggered When | Data Type |
|-------|----------|----------------|-----------|
| `RTVIEvent.BotLlmText` | `onBotLlmText` | LLM streams text token | `BotLLMTextData` |
| `RTVIEvent.BotLlmStarted` | `onBotLlmStarted` | LLM inference begins | none |
| `RTVIEvent.BotLlmStopped` | `onBotLlmStopped` | LLM inference ends | none |
| `RTVIEvent.LLMFunctionCall` | `onLLMFunctionCall` | LLM requests function execution | `LLMFunctionCallData` |
| `RTVIEvent.BotLlmSearchResponse` | `onBotLlmSearchResponse` | LLM search results available | `BotLLMSearchResponseData` |

**Sources**: [client-js/rtvi/events.ts:55-61](), [client-js/client/client.ts:321-344]()

### TTS Events

| Event | Callback | Triggered When | Data Type |
|-------|----------|----------------|-----------|
| `RTVIEvent.BotTtsText` | `onBotTtsText` | TTS word spoken | `BotTTSTextData` |
| `RTVIEvent.BotTtsStarted` | `onBotTtsStarted` | TTS speech begins | none |
| `RTVIEvent.BotTtsStopped` | `onBotTtsStopped` | TTS speech ends | none |

**Sources**: [client-js/rtvi/events.ts:64-66](), [client-js/client/client.ts:333-343]()

### Server Messaging Events

| Event | Callback | Triggered When | Data Type |
|-------|----------|----------------|-----------|
| `RTVIEvent.Error` | `onError` | Error message received | `RTVIMessage` |
| `RTVIEvent.MessageError` | `onMessageError` | Request error response received | `RTVIMessage` |
| `RTVIEvent.ServerMessage` | `onServerMessage` | Custom server message received | `any` |
| `RTVIEvent.Metrics` | `onMetrics` | Bot reports metrics | `PipecatMetricsData` |

**Sources**: [client-js/rtvi/events.ts:32-40](), [client-js/client/client.ts:177-194]()

## Dual Callback/Event Pattern

The `PipecatClient` supports two ways to receive event notifications: callback functions passed during initialization, and event listeners added via `.on()` / `.off()` methods.

### Pattern Implementation

```mermaid
sequenceDiagram
    participant Transport
    participant Client as PipecatClient
    participant Callback as Callback Function
    participant Listener as Event Listener
    
    Transport->>Client: onTrackStarted(track, participant)
    
    Note over Client: Wrapped callback invoked
    
    Client->>Callback: options.callbacks.onTrackStarted?.(track, participant)
    Client->>Client: emit(RTVIEvent.TrackStarted, track, participant)
    Client->>Listener: event handler(track, participant)
    
    Note over Client: Both patterns notified
```

**Sources**: [client-js/client/client.ts:173-345]()

### Callback Wrapping

When the `PipecatClient` is constructed, it wraps all provided callbacks to also emit events. This ensures both patterns work simultaneously.

```typescript
// Example from constructor
const wrappedCallbacks: RTVIEventCallbacks = {
  ...options.callbacks,
  onTrackStarted: (track, p) => {
    options?.callbacks?.onTrackStarted?.(track, p);
    this.emit(RTVIEvent.TrackStarted, track, p);
  },
  // ... other callbacks
};
```

**Sources**: [client-js/client/client.ts:175-345]()

### Callback Function Usage

Callbacks are passed via `PipecatClientOptions.callbacks`:

```typescript
const client = new PipecatClient({
  transport: myTransport,
  callbacks: {
    onBotReady: (data: BotReadyData) => {
      console.log("Bot ready:", data.version);
    },
    onUserTranscript: (data: TranscriptData) => {
      console.log("User said:", data.text);
    },
  }
});
```

**Sources**: [README.md:90-114](), [client-js/client/client.ts:119-128]()

### Event Listener Usage

Event listeners are added using Node.js EventEmitter methods:

```typescript
// Subscribe to events
client.on(RTVIEvent.BotReady, (data: BotReadyData) => {
  console.log("Bot ready:", data.version);
});

client.on(RTVIEvent.UserTranscript, (data: TranscriptData) => {
  console.log("User said:", data.text);
});

// Unsubscribe
client.off(RTVIEvent.BotReady, handler);
```

**Sources**: [README.md:122-135](), [client-js/client/client.ts:152-154]()

### Pattern Comparison

| Aspect | Callbacks | Event Listeners |
|--------|-----------|-----------------|
| **Setup** | Passed in constructor | Added via `.on()` after construction |
| **Removal** | Cannot be removed | Can be removed via `.off()` |
| **Typing** | TypeScript interfaces | TypeScript generic types |
| **Use Case** | Initial configuration | Dynamic subscription |
| **Multiple Handlers** | Single handler | Multiple handlers possible |

**Sources**: [client-js/client/client.ts:119-128](), [client-js/rtvi/events.ts:164-166]()

## Event Emission Flow

Events are triggered from three primary sources: transport callbacks, message handling, and internal state changes.

```mermaid
graph LR
    subgraph "Event Sources"
        TransportCB["Transport Callbacks<br/>(onTrackStarted, etc)"]
        HandleMsg["handleMessage()<br/>(bot messages)"]
        Internal["Internal Methods<br/>(device changes, etc)"]
    end
    
    subgraph "PipecatClient Event Processing"
        WrapCB["Wrapped Callbacks<br/>(lines 175-345)"]
        EmitEvent["emit(RTVIEvent, data)"]
    end
    
    subgraph "Consumers"
        UserCB["User Callbacks"]
        UserListeners["Event Listeners"]
    end
    
    TransportCB -->|"delegate to"| WrapCB
    HandleMsg -->|"switch statement"| WrapCB
    Internal -->|"direct call"| WrapCB
    
    WrapCB -->|"invoke"| UserCB
    WrapCB -->|"emit"| EmitEvent
    EmitEvent -->|"notify"| UserListeners
```

**Sources**: [client-js/client/client.ts:175-345](), [client-js/client/client.ts:670-805]()

### Transport-Triggered Events

The transport layer triggers events for connection state, media tracks, devices, and participants.

```mermaid
sequenceDiagram
    participant T as Transport
    participant C as PipecatClient
    participant U as User Code
    
    Note over T,C: Track Started Flow
    
    T->>C: callbacks.onTrackStarted(track, participant)
    C->>U: options.callbacks?.onTrackStarted?.(track, p)
    C->>C: emit(RTVIEvent.TrackStarted, track, p)
    C->>U: .on(TrackStarted) listeners notified
    
    Note over T,C: Device Updated Flow
    
    T->>C: callbacks.onMicUpdated(mic)
    C->>U: options.callbacks?.onMicUpdated?.(mic)
    C->>C: emit(RTVIEvent.MicUpdated, mic)
    C->>U: .on(MicUpdated) listeners notified
```

**Sources**: [client-js/client/client.ts:215-262]()

### Message-Triggered Events

The `handleMessage()` method processes incoming `RTVIMessage` instances and triggers corresponding events based on message type.

```mermaid
graph TB
    RTVIMsg["RTVIMessage<br/>(from bot)"]
    HandleMsg["handleMessage(ev: RTVIMessage)"]
    
    BotReady["RTVIMessageType.BOT_READY"]
    UserSpeaking["RTVIMessageType.USER_STARTED_SPEAKING"]
    LLMText["RTVIMessageType.BOT_LLM_TEXT"]
    FuncCall["RTVIMessageType.LLM_FUNCTION_CALL"]
    
    EmitReady["emit(RTVIEvent.BotReady, data)"]
    EmitSpeaking["emit(RTVIEvent.UserStartedSpeaking)"]
    EmitLLM["emit(RTVIEvent.BotLlmText, data)"]
    EmitFunc["emit(RTVIEvent.LLMFunctionCall, data)"]
    
    RTVIMsg -->|"switch(ev.type)"| HandleMsg
    HandleMsg -->|"case BOT_READY"| BotReady
    HandleMsg -->|"case USER_STARTED_SPEAKING"| UserSpeaking
    HandleMsg -->|"case BOT_LLM_TEXT"| LLMText
    HandleMsg -->|"case LLM_FUNCTION_CALL"| FuncCall
    
    BotReady --> EmitReady
    UserSpeaking --> EmitSpeaking
    LLMText --> EmitLLM
    FuncCall --> EmitFunc
```

**Sources**: [client-js/client/client.ts:670-805]()

### Message Type to Event Mapping

The `handleMessage()` method maps `RTVIMessageType` values to events:

| Message Type | Event Triggered | Lines |
|--------------|----------------|-------|
| `BOT_READY` | `RTVIEvent.BotReady` | [client-js/client/client.ts:674-687]() |
| `ERROR` | `RTVIEvent.Error` | [client-js/client/client.ts:689-691]() |
| `ERROR_RESPONSE` | `RTVIEvent.MessageError` | [client-js/client/client.ts:696-699]() |
| `USER_STARTED_SPEAKING` | `RTVIEvent.UserStartedSpeaking` | [client-js/client/client.ts:701-702]() |
| `USER_STOPPED_SPEAKING` | `RTVIEvent.UserStoppedSpeaking` | [client-js/client/client.ts:704-705]() |
| `BOT_STARTED_SPEAKING` | `RTVIEvent.BotStartedSpeaking` | [client-js/client/client.ts:707-708]() |
| `BOT_STOPPED_SPEAKING` | `RTVIEvent.BotStoppedSpeaking` | [client-js/client/client.ts:710-711]() |
| `USER_TRANSCRIPTION` | `RTVIEvent.UserTranscript` | [client-js/client/client.ts:713-716]() |
| `BOT_OUTPUT` | `RTVIEvent.BotOutput` | [client-js/client/client.ts:718-720]() |
| `BOT_LLM_TEXT` | `RTVIEvent.BotLlmText` | [client-js/client/client.ts:726-727]() |
| `BOT_LLM_STARTED` | `RTVIEvent.BotLlmStarted` | [client-js/client/client.ts:729-730]() |
| `BOT_LLM_STOPPED` | `RTVIEvent.BotLlmStopped` | [client-js/client/client.ts:732-733]() |
| `BOT_TTS_TEXT` | `RTVIEvent.BotTtsText` | [client-js/client/client.ts:735-736]() |
| `BOT_TTS_STARTED` | `RTVIEvent.BotTtsStarted` | [client-js/client/client.ts:738-739]() |
| `BOT_TTS_STOPPED` | `RTVIEvent.BotTtsStopped` | [client-js/client/client.ts:741-742]() |
| `METRICS` | `RTVIEvent.Metrics` | [client-js/client/client.ts:744-746]() |
| `SERVER_MESSAGE` | `RTVIEvent.ServerMessage` | [client-js/client/client.ts:748-751]() |
| `LLM_FUNCTION_CALL` | `RTVIEvent.LLMFunctionCall` | [client-js/client/client.ts:753-792]() |
| `BOT_LLM_SEARCH_RESPONSE` | `RTVIEvent.BotLlmSearchResponse` | [client-js/client/client.ts:794-798]() |

**Sources**: [client-js/client/client.ts:670-805]()

## Using Events

### Subscription Patterns

**Basic Event Listener**:
```typescript
client.on(RTVIEvent.BotReady, (data: BotReadyData) => {
  console.log(`Bot version ${data.version} ready`);
});
```

**Once Listener** (auto-unsubscribes after first trigger):
```typescript
client.once(RTVIEvent.Connected, () => {
  console.log("Connected - this will only fire once");
});
```

**Removing Listeners**:
```typescript
function onTranscript(data: TranscriptData) {
  console.log(data.text);
}

client.on(RTVIEvent.UserTranscript, onTranscript);
// Later...
client.off(RTVIEvent.UserTranscript, onTranscript);
```

**Sources**: [client-js/client/client.ts:152-154]()

### Type Safety

Event handlers receive properly typed data based on the event type:

```typescript
// TypeScript infers correct parameter types
client.on(RTVIEvent.BotLlmText, (data: BotLLMTextData) => {
  // data.text is string
});

client.on(RTVIEvent.TrackStarted, (track: MediaStreamTrack, p?: Participant) => {
  // track is MediaStreamTrack, p is optional Participant
});

client.on(RTVIEvent.DeviceError, (error: DeviceError) => {
  // error has devices[], type, details properties
});
```

**Sources**: [client-js/rtvi/events.ts:92-162](), [client-js/rtvi/events.ts:164-166]()

### Event Data Types

Events carry typed data structures:

| Data Type | Used By Events | Properties |
|-----------|----------------|------------|
| `BotReadyData` | `BotReady` | `version: string`, `about?: unknown` |
| `TranscriptData` | `UserTranscript` | `text: string`, `final: boolean`, `timestamp: string`, `user_id: string` |
| `BotOutputData` | `BotOutput` | `text: string`, `spoken: boolean`, `aggregated_by?: string` |
| `BotLLMTextData` | `BotLlmText`, `BotTranscript` | `text: string` |
| `BotTTSTextData` | `BotTtsText` | `text: string` |
| `LLMFunctionCallData` | `LLMFunctionCall` | `function_name: string`, `tool_call_id: string`, `args: Record<string, unknown>` |
| `PipecatMetricsData` | `Metrics` | `processing?: PipecatMetricData[]`, `ttfb?: PipecatMetricData[]`, `characters?: PipecatMetricData[]` |
| `DeviceError` | `DeviceError` | `devices: DeviceArray`, `type: DeviceErrorType`, `details?: DeviceErrorDetails` |
| `Participant` | Various media/connection events | Defined by transport implementation |
| `TransportState` | `TransportStateChanged` | String union type |

**Sources**: [client-js/rtvi/messages.ts:74-200](), [client-js/rtvi/errors.ts:79-107]()

## React Integration

The `@pipecat-ai/client-react` package provides hooks for subscribing to events in React components.

### useRTVIClientEvent Hook

The `useRTVIClientEvent` hook manages event subscription lifecycle automatically:

```typescript
import { useCallback } from "react";
import { RTVIEvent, TranscriptData } from "@pipecat-ai/client-js";
import { useRTVIClientEvent } from "@pipecat-ai/client-react";

function TranscriptDisplay() {
  useRTVIClientEvent(
    RTVIEvent.UserTranscript,
    useCallback((data: TranscriptData) => {
      console.log("User said:", data.text);
    }, [])
  );
  
  useRTVIClientEvent(
    RTVIEvent.BotLlmText,
    useCallback((data: BotLLMTextData) => {
      console.log("Bot thinking:", data.text);
    }, [])
  );
  
  return <div>Listening...</div>;
}
```

**Sources**: [client-react/README.md:175-198]()

### Hook Implementation Pattern

The `useRTVIClientEvent` hook wraps `.on()` and `.off()` with proper cleanup:

```mermaid
sequenceDiagram
    participant Component as React Component
    participant Hook as useRTVIClientEvent
    participant Client as PipecatClient
    
    Note over Component,Client: Component Mounts
    
    Component->>Hook: useRTVIClientEvent(event, handler)
    Hook->>Client: client.on(event, handler)
    
    Note over Component,Client: Component Updates
    
    Component->>Hook: useRTVIClientEvent(event, newHandler)
    Hook->>Client: client.off(event, oldHandler)
    Hook->>Client: client.on(event, newHandler)
    
    Note over Component,Client: Component Unmounts
    
    Component->>Hook: cleanup
    Hook->>Client: client.off(event, handler)
```

**Sources**: [client-react/README.md:175-198]()

### Event-Driven State Updates

React components can update state in response to events:

```typescript
function BotStatus() {
  const [isReady, setIsReady] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  
  useRTVIClientEvent(
    RTVIEvent.BotReady,
    useCallback(() => setIsReady(true), [])
  );
  
  useRTVIClientEvent(
    RTVIEvent.BotStartedSpeaking,
    useCallback(() => setIsSpeaking(true), [])
  );
  
  useRTVIClientEvent(
    RTVIEvent.BotStoppedSpeaking,
    useCallback(() => setIsSpeaking(false), [])
  );
  
  return (
    <div>
      Status: {isReady ? "Ready" : "Not Ready"}
      {isSpeaking && " (Speaking)"}
    </div>
  );
}
```

**Sources**: [client-react/README.md:175-198]()

### Component Integration Examples

React components like `PipecatClientAudio` use events internally:

```typescript
// PipecatClientAudio subscribes to speaker changes
useRTVIClientEvent(
  RTVIEvent.SpeakerUpdated,
  useCallback((speaker: MediaDeviceInfo) => {
    if (!botAudioRef.current) return;
    botAudioRef.current.setSinkId(speaker.deviceId);
  }, [])
);
```

**Sources**: [client-react/src/PipecatClientAudio.tsx:28-35]()

## Best Practices

### Use Callbacks for Initial Setup
```typescript
// Good: Use callbacks for initial configuration
const client = new PipecatClient({
  transport: myTransport,
  callbacks: {
    onBotReady: () => {
      // Essential startup logic
    },
    onError: (message) => {
      // Critical error handling
    },
  }
});
```

### Use Event Listeners for Dynamic Behavior
```typescript
// Good: Use events for features that can be added/removed
function enableTranscriptLogging() {
  client.on(RTVIEvent.UserTranscript, logHandler);
}

function disableTranscriptLogging() {
  client.off(RTVIEvent.UserTranscript, logHandler);
}
```

### Wrap Handlers with useCallback in React
```typescript
// Good: Prevents unnecessary re-subscriptions
useRTVIClientEvent(
  RTVIEvent.BotLlmText,
  useCallback((data) => {
    // Handler logic
  }, [/* dependencies */])
);

// Bad: Creates new handler every render
useRTVIClientEvent(
  RTVIEvent.BotLlmText,
  (data) => {
    // This re-subscribes on every render
  }
);
```

### Handle Fatal Errors
```typescript
client.on(RTVIEvent.Error, (message: RTVIMessage) => {
  const errorData = message.data as ErrorData;
  if (errorData.fatal) {
    // Client will automatically disconnect
    // Perform cleanup and show user notification
  }
});
```

**Sources**: [client-js/client/client.ts:189-193]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-js/CHANGELOG.md](client-js/CHANGELOG.md)
- [client-js/rtvi/errors.ts](client-js/rtvi/errors.ts)
- [client-js/rtvi/events.ts](client-js/rtvi/events.ts)
- [client-react/src/PipecatClientAudio.tsx](client-react/src/PipecatClientAudio.tsx)
- [client-react/src/PipecatClientCamToggle.tsx](client-react/src/PipecatClientCamToggle.tsx)
- [client-react/src/PipecatClientMicToggle.tsx](client-react/src/PipecatClientMicToggle.tsx)

</details>



This document describes the error handling system in the `@pipecat-ai/client-js` package. It covers the error class hierarchy, specific error types, error propagation mechanisms, and recommended error handling patterns for building robust Pipecat client applications.

For information about the event system that propagates errors, see [Event System](#2.6). For connection lifecycle details, see [Connection Lifecycle](#2.2).

---

## Error Class Hierarchy

The Pipecat client uses a typed error hierarchy based on the `RTVIError` base class. All errors extend this base class and may include additional context-specific properties.

```mermaid
classDiagram
    class RTVIError {
        +string message
        +number|undefined status
        +constructor(message, status)
    }
    
    class ConnectionTimeoutError {
        +constructor(message)
    }
    
    class StartBotError {
        +string error
        +constructor(message, status)
    }
    
    class TransportStartError {
        +constructor(message)
    }
    
    class InvalidTransportParamsError {
        +constructor(message)
    }
    
    class BotNotReadyError {
        +constructor(message)
    }
    
    class BotAlreadyStartedError {
        +constructor(message)
    }
    
    class UnsupportedFeatureError {
        +string feature
        +constructor(feature, source, message)
    }
    
    class DeviceError {
        +DeviceArray devices
        +DeviceErrorType type
        +DeviceErrorDetails|undefined details
        +constructor(devices, type, message, details)
    }
    
    RTVIError <|-- ConnectionTimeoutError
    RTVIError <|-- StartBotError
    RTVIError <|-- TransportStartError
    RTVIError <|-- InvalidTransportParamsError
    RTVIError <|-- BotNotReadyError
    RTVIError <|-- BotAlreadyStartedError
    RTVIError <|-- UnsupportedFeatureError
    RTVIError <|-- DeviceError
```

**Sources:** [client-js/rtvi/errors.ts:1-108]()

---

## Connection and Lifecycle Errors

### ConnectionTimeoutError

Thrown when the bot does not enter the ready state within the configured timeout period. This error occurs during connection establishment when the bot fails to respond with a `bot-ready` message.

**Definition:** [client-js/rtvi/errors.ts:16-23]()

**Default message:** `"Bot did not enter ready state within the specified timeout period."`

**Typical scenario:** The bot process started successfully, but failed to complete initialization or send the ready signal before the timeout expired.

---

### StartBotError

Thrown when the REST API call to start the bot fails. This error includes an HTTP status code and indicates problems with authentication or the bot initialization endpoint.

**Definition:** [client-js/rtvi/errors.ts:25-33]()

**Properties:**
- `error`: Always set to `"invalid-request-error"`
- `status`: HTTP status code (default: 500)

**Default message:** `"Failed to connect / invalid auth bundle from base url"`

**Typical scenarios:**
- Invalid API credentials
- Bot initialization endpoint unreachable
- Server-side errors during bot creation

**Sources:** [client-js/rtvi/errors.ts:25-33](), [client-js/CHANGELOG.md:50]()

---

### TransportStartError

Thrown when the transport layer fails to establish a connection. This occurs after the bot has been started but the media/messaging connection cannot be established.

**Definition:** [client-js/rtvi/errors.ts:35-39]()

**Default message:** `"Unable to connect to transport"`

**Typical scenarios:**
- WebRTC connection failures
- Network connectivity issues
- Transport service unavailable

---

### InvalidTransportParamsError

Thrown when the `connect()` method receives invalid or incomplete transport connection parameters.

**Definition:** [client-js/rtvi/errors.ts:41-45]()

**Default message:** `"Invalid transport connection parameters"`

**Typical scenarios:**
- Missing required connection parameters
- Malformed transport configuration
- Incompatible parameter types

**Sources:** [client-js/rtvi/errors.ts:41-45](), [client-js/CHANGELOG.md:65]()

---

### BotAlreadyStartedError

Thrown when attempting to call `startBot()`, `connect()`, or `startBotAndConnect()` on a client that has already been started or connected.

**Definition:** [client-js/rtvi/errors.ts:56-63]()

**Default message:** `"Pipecat client has already been started. Please call disconnect() before starting again."`

**Recovery:** Call `disconnect()` before attempting to reconnect.

**Sources:** [client-js/rtvi/errors.ts:56-63](), [client-js/CHANGELOG.md:64]()

---

### BotNotReadyError

Thrown when attempting to call transport-dependent methods before the connection is established or after it has been terminated.

**Definition:** [client-js/rtvi/errors.ts:47-54]()

**Default message:** `"Attempt to call action on transport when not in 'ready' state."`

**Typical scenarios:**
- Calling `sendMessage()` before connection is ready
- Attempting device operations while disconnected
- Using transport features during connection setup

---

## Device Errors

The `DeviceError` class represents errors related to media device access and management. Device errors include additional metadata about which devices are affected and the specific type of failure.

```mermaid
classDiagram
    class DeviceError {
        +DeviceArray devices
        +DeviceErrorType type
        +DeviceErrorDetails details
    }
    
    class DeviceArray {
        <<type>>
        Array~"cam"|"mic"|"speaker"~
    }
    
    class DeviceErrorType {
        <<enumeration>>
        "in-use"
        "permissions"
        "undefined-mediadevices"
        "not-found"
        "constraints"
        "unknown"
    }
    
    class DeviceErrorDetails {
        <<Record>>
        string|boolean|number|Error
    }
    
    DeviceError --> DeviceArray
    DeviceError --> DeviceErrorType
    DeviceError --> DeviceErrorDetails
```

**Sources:** [client-js/rtvi/errors.ts:79-107]()

---

### Device Error Types

| Error Type | Description | Common Causes |
|------------|-------------|---------------|
| `"in-use"` | Device is already in use by another application or tab | Multiple tabs accessing the same device, other applications using the device |
| `"permissions"` | User denied device access or permissions not granted | User clicked "Block" on permission prompt, browser permissions revoked |
| `"undefined-mediadevices"` | `navigator.mediaDevices` API is not available | Insecure context (non-HTTPS), browser doesn't support the API |
| `"not-found"` | Requested device not found | Device disconnected, invalid device ID, device enumeration changed |
| `"constraints"` | Device constraints cannot be satisfied | Unsupported resolution/framerate, invalid audio settings |
| `"unknown"` | Unclassified device error | Catch-all for unexpected device failures |

**Definition:** [client-js/rtvi/errors.ts:80-86]()

---

### Device Error Properties

The `DeviceError` class includes three key properties:

**`devices: DeviceArray`**
An array of affected device types (`"cam"`, `"mic"`, `"speaker"`). Multiple devices may be affected by a single error.

**`type: DeviceErrorType`**
The specific category of device error (see table above).

**`details: DeviceErrorDetails | undefined`**
Optional key-value pairs providing additional error context. May include:
- Original `Error` objects from browser APIs
- Device IDs
- Constraint details
- Browser-specific error codes

**Sources:** [client-js/rtvi/errors.ts:92-107](), [client-js/CHANGELOG.md:82]()

---

## Feature Support Errors

### UnsupportedFeatureError

Transport implementations may throw this error when a requested feature is not implemented or cannot be supported by the underlying transport service.

**Definition:** [client-js/rtvi/errors.ts:65-77]()

**Properties:**
- `feature`: Name of the unsupported feature

**Constructor parameters:**
- `feature`: Feature identifier
- `source` (optional): Transport or service name
- `message` (optional): Additional context

**Example messages:**
- `"screenShare not supported"`
- `"DailyTransport does not support deviceEnumeration: API not available"`

**Sources:** [client-js/rtvi/errors.ts:65-77](), [client-js/CHANGELOG.md:110]()

---

## Error Propagation

Errors propagate through the client using both synchronous exceptions and asynchronous event callbacks. This dual mechanism ensures errors can be handled at the appropriate level of the application.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Client as "PipecatClient"
    participant Dispatcher as "MessageDispatcher"
    participant Transport as "Transport"
    participant EventEmitter as "Event Emitter"
    
    Note over App,EventEmitter: Fatal Connection Error Flow
    
    App->>Client: startBotAndConnect()
    Client->>Client: startBot() REST call
    
    alt StartBot fails
        Client-->>App: throw StartBotError
    end
    
    Client->>Transport: connect()
    
    alt Transport connection fails
        Transport-->>Client: throw TransportStartError
        Client->>EventEmitter: emit("error", { fatal: true })
        EventEmitter-->>App: onError callback
        Client-->>App: throw error
    end
    
    Note over App,EventEmitter: Runtime Device Error Flow
    
    App->>Client: updateMic()
    Client->>Transport: updateMic()
    Transport->>Transport: getUserMedia() fails
    Transport->>Client: onDeviceError callback
    Client->>EventEmitter: emit("deviceError", DeviceError)
    EventEmitter-->>App: onDeviceError callback
    
    Note over App,EventEmitter: Message Error Flow
    
    App->>Client: sendClientRequest()
    Client->>Dispatcher: dispatch()
    Dispatcher->>Transport: sendMessage()
    Transport-->>Dispatcher: error-response message
    Dispatcher-->>Client: Promise rejection
    Client->>EventEmitter: emit("messageError", RTVIMessage)
    EventEmitter-->>App: onMessageError callback
    Client-->>App: rejected Promise
```

**Sources:** [client-js/rtvi/events.ts:1-167](), [client-js/CHANGELOG.md:50-51, 82, 132]()

---

## Error Events

The client emits several error-related events through the `RTVIEvent` enumeration:

### RTVIEvent.Error

Emitted for general errors, particularly fatal connection errors. The callback receives an `RTVIMessage` with error details.

**Event name:** `"error"`
**Callback signature:** `(message: RTVIMessage) => void`

**Fatal errors:** Errors with `fatal: true` in the message data indicate the connection has been terminated and cannot be recovered without calling `disconnect()` and reconnecting.

**Definition:** [client-js/rtvi/events.ts:32, 103]()

---

### RTVIEvent.DeviceError

Emitted when device access or management fails. The callback receives a `DeviceError` instance with full error details.

**Event name:** `"deviceError"`
**Callback signature:** `(error: DeviceError) => void`

**Definition:** [client-js/rtvi/events.ts:89, 161]()

---

### RTVIEvent.MessageError

Emitted when a message-level error occurs during client-server communication. The callback receives the error message.

**Event name:** `"messageError"`
**Callback signature:** `(message: RTVIMessage) => void`

**Definition:** [client-js/rtvi/events.ts:37, 110]()

---

### RTVIEvent.ScreenShareError

Emitted when screen sharing fails to start or encounters an error during operation.

**Event name:** `"screenShareError"`
**Callback signature:** `(errorMessage: string) => void`

**Definition:** [client-js/rtvi/events.ts:77, 149]()

**Sources:** [client-js/rtvi/events.ts:21-167]()

---

## Error Handling Patterns

### Try-Catch Pattern

Use try-catch blocks for synchronous errors during connection and lifecycle operations:

```typescript
import { PipecatClient, StartBotError, BotAlreadyStartedError } from '@pipecat-ai/client-js';

async function connectToBot(client: PipecatClient, apiRequest: APIRequest) {
  try {
    await client.startBotAndConnect(apiRequest);
  } catch (error) {
    if (error instanceof StartBotError) {
      // Handle authentication or bot initialization failure
      console.error('Failed to start bot:', error.message, 'Status:', error.status);
      // Show user-friendly error message
    } else if (error instanceof BotAlreadyStartedError) {
      // Client already connected - disconnect first
      await client.disconnect();
      await client.startBotAndConnect(apiRequest);
    } else if (error instanceof TransportStartError) {
      // Handle transport connection failure
      console.error('Transport connection failed:', error.message);
      // Possibly retry or show network error
    } else {
      // Unexpected error
      throw error;
    }
  }
}
```

---

### Event Listener Pattern

Use event listeners for runtime and asynchronous errors:

```typescript
import { PipecatClient, RTVIEvent, DeviceError } from '@pipecat-ai/client-js';

function setupErrorHandlers(client: PipecatClient) {
  // Fatal errors
  client.on(RTVIEvent.Error, (message: RTVIMessage) => {
    if (message.data?.fatal) {
      console.error('Fatal error - connection terminated:', message);
      // Trigger UI to show reconnection option
      showReconnectDialog();
    } else {
      console.warn('Non-fatal error:', message);
    }
  });

  // Device errors
  client.on(RTVIEvent.DeviceError, (error: DeviceError) => {
    console.error(`Device error [${error.type}] for ${error.devices.join(', ')}`);
    
    switch (error.type) {
      case 'permissions':
        showPermissionRequestDialog(error.devices);
        break;
      case 'in-use':
        showDeviceInUseWarning(error.devices);
        break;
      case 'not-found':
        // Device disconnected - refresh device list
        client.initDevices();
        break;
    }
  });

  // Message errors
  client.on(RTVIEvent.MessageError, (message: RTVIMessage) => {
    console.error('Message error:', message);
    // Handle specific message failures
  });
}
```

---

### Callback Pattern

Configure error callbacks during client initialization:

```typescript
import { PipecatClient, PipecatClientOptions } from '@pipecat-ai/client-js';

const options: PipecatClientOptions = {
  transport: myTransport,
  callbacks: {
    onError: (message) => {
      // Same as RTVIEvent.Error listener
      if (message.data?.fatal) {
        handleFatalError(message);
      }
    },
    onDeviceError: (error) => {
      // Same as RTVIEvent.DeviceError listener
      handleDeviceError(error);
    },
    onMessageError: (message) => {
      // Same as RTVIEvent.MessageError listener
      handleMessageError(message);
    }
  }
};

const client = new PipecatClient(options);
```

**Note:** Callbacks and event listeners can be used simultaneously. Callbacks are invoked first, followed by event listeners.

---

### React Error Handling

In React applications, combine error handling with state management:

```typescript
import { usePipecatClient } from '@pipecat-ai/client-react';
import { RTVIEvent, DeviceError } from '@pipecat-ai/client-js';
import { useEffect, useState } from 'react';

function VoiceApp() {
  const client = usePipecatClient();
  const [error, setError] = useState<string | null>(null);
  const [deviceError, setDeviceError] = useState<DeviceError | null>(null);

  useEffect(() => {
    if (!client) return;

    const handleError = (message: RTVIMessage) => {
      if (message.data?.fatal) {
        setError('Connection lost. Please reconnect.');
      }
    };

    const handleDeviceError = (err: DeviceError) => {
      setDeviceError(err);
      // Clear after showing to user
      setTimeout(() => setDeviceError(null), 5000);
    };

    client.on(RTVIEvent.Error, handleError);
    client.on(RTVIEvent.DeviceError, handleDeviceError);

    return () => {
      client.off(RTVIEvent.Error, handleError);
      client.off(RTVIEvent.DeviceError, handleDeviceError);
    };
  }, [client]);

  if (error) {
    return <ErrorDisplay message={error} onRetry={handleReconnect} />;
  }

  if (deviceError) {
    return <DeviceErrorBanner error={deviceError} />;
  }

  return <VoiceInterface />;
}
```

**Sources:** [client-react/src/PipecatClientAudio.tsx:1-44](), [client-react/src/PipecatClientMicToggle.tsx:1-58]()

---

## Recovery Strategies

### Connection Recovery

| Error Type | Recovery Strategy |
|------------|-------------------|
| `ConnectionTimeoutError` | Increase timeout value, verify bot is starting correctly, check network connectivity |
| `StartBotError` | Verify API credentials, check endpoint URL, review server logs |
| `TransportStartError` | Retry connection with exponential backoff, check firewall/network settings |
| `BotAlreadyStartedError` | Call `disconnect()` then reconnect, or maintain single connection instance |
| `BotNotReadyError` | Wait for `onBotReady` callback before calling methods, check connection state |

---

### Device Recovery

| Error Type | Recovery Strategy |
|------------|-------------------|
| `"permissions"` | Request permissions explicitly with `initDevices()`, guide user through browser permission settings |
| `"in-use"` | Close other tabs/applications using the device, switch to alternative device |
| `"not-found"` | Re-enumerate devices with `initDevices()`, prompt user to select different device |
| `"constraints"` | Reduce quality constraints (resolution, framerate), use default constraints |
| `"undefined-mediadevices"` | Verify HTTPS connection, check browser compatibility, show unsupported browser message |

---

### Retry Logic Example

```typescript
async function connectWithRetry(
  client: PipecatClient,
  apiRequest: APIRequest,
  maxRetries: number = 3
): Promise<void> {
  let attempt = 0;
  
  while (attempt < maxRetries) {
    try {
      await client.startBotAndConnect(apiRequest);
      return; // Success
    } catch (error) {
      attempt++;
      
      if (error instanceof TransportStartError && attempt < maxRetries) {
        // Exponential backoff
        const delay = Math.min(1000 * Math.pow(2, attempt), 10000);
        console.log(`Retry attempt ${attempt} after ${delay}ms`);
        await new Promise(resolve => setTimeout(resolve, delay));
      } else {
        // Non-retryable error or max retries exceeded
        throw error;
      }
    }
  }
}
```

**Sources:** [client-js/rtvi/errors.ts:1-108](), [client-js/CHANGELOG.md:1-378]()

---

## Error Message Structure

Error messages in the RTVI protocol follow a consistent structure when transmitted as `RTVIMessage` objects:

```typescript
interface RTVIMessage {
  type: "error" | "error-response";
  data?: {
    fatal?: boolean;          // Indicates connection termination
    message?: string;         // Human-readable error description
    code?: string;           // Machine-readable error code
    [key: string]: unknown;  // Additional error context
  };
}
```

**Fatal errors:** When `data.fatal === true`, the connection is terminated and must be re-established by calling `disconnect()` followed by `connect()` or `startBotAndConnect()`.

**Non-fatal errors:** Errors without the `fatal` flag indicate recoverable issues that don't require disconnection.

**Sources:** [client-js/rtvi/events.ts:103](), [client-js/CHANGELOG.md:50-51, 132]()

---

# Page: Message Dispatching

# Message Dispatching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-js/CHANGELOG.md](client-js/CHANGELOG.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)

</details>



## Purpose and Scope

This document describes the message dispatching system in `@pipecat-ai/client-js`, which manages asynchronous request-response patterns for RTVI protocol messages exchanged between the client and bot. The `MessageDispatcher` correlates outgoing requests with incoming responses, handles timeouts, and manages promise-based API surfaces for client-server communication.

For information about the underlying RTVI protocol message types and structure, see [RTVI Protocol](#2.4). For details on the event system that handles one-way notifications, see [Event System](#2.6).

## Architecture Overview

The message dispatching system sits between the `PipecatClient` and the `Transport` layer, providing a mechanism to send messages and asynchronously wait for responses. It transforms the bidirectional message stream into a promise-based API that developers can use with `async/await`.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "PipecatClient"
        ClientAPI["Client Methods<br/>- sendClientMessage()<br/>- sendClientRequest()<br/>- Function handlers"]
        MessageHandler["handleMessage()"]
    end
    
    subgraph "Message Dispatcher"
        Dispatcher["MessageDispatcher<br/>- dispatch()<br/>- resolve()<br/>- reject()<br/>- disconnect()"]
        PromiseMap["Promise Registry<br/>Map<messageId, Promise>"]
        TimeoutMap["Timeout Registry<br/>Map<messageId, Timeout>"]
    end
    
    subgraph "Transport Layer"
        SendMsg["transport.sendMessage()"]
        ReceiveMsg["Incoming RTVIMessage"]
    end
    
    App -->|"sendClientRequest()"| ClientAPI
    ClientAPI -->|"dispatch()"| Dispatcher
    Dispatcher -->|"store promise"| PromiseMap
    Dispatcher -->|"set timeout"| TimeoutMap
    Dispatcher -->|"sendMessage()"| SendMsg
    
    ReceiveMsg -->|"handleMessage()"| MessageHandler
    MessageHandler -->|"resolve() / reject()"| Dispatcher
    Dispatcher -->|"resolve/reject"| PromiseMap
    Dispatcher -->|"clear"| TimeoutMap
    PromiseMap -.->|"response data"| App
```

**Sources**: [client-js/client/client.ts:35](), [client-js/client/client.ts:159](), [client-js/client/client.ts:491-493]()

## MessageDispatcher Class

The `MessageDispatcher` class is instantiated by `PipecatClient` during initialization. It is constructed with a reference to the transport's `sendMessage()` method, allowing it to dispatch messages through the established transport connection.

### Instantiation

The dispatcher is created in the `PipecatClient._initialize()` method:

```typescript
this._messageDispatcher = new MessageDispatcher(
  this._transport.sendMessage.bind(this._transport)
);
```

**Sources**: [client-js/client/client.ts:491-493]()

### Core Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Message Correlation** | Associates outgoing messages with incoming responses using unique message IDs |
| **Promise Management** | Creates and resolves/rejects promises for async request-response patterns |
| **Timeout Handling** | Enforces timeout limits on requests and rejects promises that exceed them |
| **Lifecycle Management** | Cleans up pending requests on disconnect |

**Sources**: [client-js/client/client.ts:35](), [client-js/CHANGELOG.md:1-80]()

## Request-Response Correlation

The RTVI protocol uses message IDs to correlate requests with responses. When a client sends a `CLIENT_MESSAGE`, the server responds with a `SERVER_RESPONSE` that includes the same message ID. The `MessageDispatcher` uses this ID to match responses to their originating requests.

### Message Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "PipecatClient"
    participant Dispatcher as "MessageDispatcher"
    participant Transport as "Transport"
    participant Bot as "Bot"
    
    Note over App,Bot: Request-Response Pattern
    App->>Client: sendClientRequest("action", data)
    Client->>Dispatcher: dispatch(msgData, CLIENT_MESSAGE, timeout)
    Dispatcher->>Dispatcher: Generate message ID
    Dispatcher->>Dispatcher: Create Promise<br/>Store in registry
    Dispatcher->>Dispatcher: Set timeout timer
    Dispatcher->>Transport: sendMessage(RTVIMessage)
    Transport->>Bot: CLIENT_MESSAGE<br/>{id, type, data}
    
    Note over Bot: Process request
    
    Bot->>Transport: SERVER_RESPONSE<br/>{id, data}
    Transport->>Client: handleMessage(RTVIMessage)
    Client->>Dispatcher: resolve(message)
    Dispatcher->>Dispatcher: Find Promise by ID
    Dispatcher->>Dispatcher: Clear timeout
    Dispatcher->>Dispatcher: Resolve Promise
    Dispatcher-->>App: Return response data
```

**Sources**: [client-js/client/client.ts:606-620](), [client-js/client/client.ts:692-694]()

### Message ID Generation

Each outgoing message is assigned a unique ID by the `RTVIMessage` constructor. This ID is used throughout the message lifecycle:

```typescript
// From RTVIMessage constructor
this.id = id || uuidv4().slice(0, 8);
```

The truncated UUID (8 characters) provides sufficient uniqueness for the duration of a session while keeping message payloads compact.

**Sources**: [client-js/rtvi/messages.ts:224-228]()

## Message Types and Dispatch Patterns

The client supports three distinct message dispatch patterns, each serving different communication needs.

### Fire-and-Forget Pattern

The `sendClientMessage()` method sends a message without waiting for a response. This is used for notifications or commands where the client doesn't need confirmation.

```typescript
@transportReady
public sendClientMessage(msgType: string, data?: unknown): void {
  this._transport.sendMessage(
    new RTVIMessage(RTVIMessageType.CLIENT_MESSAGE, {
      t: msgType,
      d: data,
    } as ClientMessageData)
  );
}
```

**Use Cases**:
- Sending notifications to the bot
- Triggering actions without waiting for results
- Broadcasting state changes

**Sources**: [client-js/client/client.ts:589-597]()

### Request-Response Pattern

The `sendClientRequest()` method dispatches a message and returns a promise that resolves with the server's response. The `MessageDispatcher` manages the promise lifecycle.

```typescript
@transportReady
public async sendClientRequest(
  msgType: string,
  data: unknown,
  timeout?: number
) {
  const msgData: ClientMessageData = { t: msgType, d: data };
  const response = await this._messageDispatcher.dispatch(
    msgData,
    RTVIMessageType.CLIENT_MESSAGE,
    timeout
  );
  const ret_data = response.data as ClientMessageData;
  return ret_data.d;
}
```

**Use Cases**:
- Querying bot state
- Requesting data from the server
- Executing commands that require acknowledgment
- Custom client-server messaging

**Sources**: [client-js/client/client.ts:606-620]()

### Comparison

| Pattern | Method | Returns | Waits for Response | Timeout Support |
|---------|--------|---------|-------------------|----------------|
| **Fire-and-Forget** | `sendClientMessage()` | `void` | No | N/A |
| **Request-Response** | `sendClientRequest()` | `Promise<unknown>` | Yes | Yes (optional) |

**Sources**: [client-js/client/client.ts:589-620]()

## Response Handling

The `PipecatClient.handleMessage()` method processes all incoming messages from the transport. For response messages, it delegates to the `MessageDispatcher` to resolve or reject the corresponding promise.

### Success Path

When a `SERVER_RESPONSE` message is received, the dispatcher resolves the waiting promise:

```typescript
case RTVIMessageType.SERVER_RESPONSE: {
  this._messageDispatcher.resolve(ev);
  break;
}
```

The `resolve()` method:
1. Extracts the message ID from the response
2. Looks up the stored promise in its registry
3. Clears any associated timeout
4. Resolves the promise with the response data
5. Removes the promise from the registry

**Sources**: [client-js/client/client.ts:692-694]()

### Error Path

When an `ERROR_RESPONSE` message is received, the dispatcher rejects the waiting promise:

```typescript
case RTVIMessageType.ERROR_RESPONSE: {
  const resp = this._messageDispatcher.reject(ev);
  this._options.callbacks?.onMessageError?.(resp as RTVIMessage);
  break;
}
```

The `reject()` method:
1. Extracts the message ID from the error response
2. Looks up the stored promise
3. Clears any associated timeout
4. Rejects the promise with error data
5. Removes the promise from the registry
6. Returns the response for callback notification

**Sources**: [client-js/client/client.ts:696-699]()

## Timeout Handling

The `MessageDispatcher` supports optional timeouts for request-response operations. When a timeout is specified, the dispatcher sets a timer that will reject the promise if no response is received within the timeout period.

### Timeout Flow

```mermaid
graph TB
    Start["dispatch() called<br/>with timeout"]
    CreatePromise["Create Promise"]
    SetTimer["Set setTimeout()"]
    StorePromise["Store in registry"]
    SendMsg["Send message"]
    
    Response{{"Response<br/>received?"}}
    TimeoutExpired{{"Timeout<br/>expired?"}}
    
    Resolve["resolve()<br/>Clear timer<br/>Resolve promise"]
    Reject["reject()<br/>Clear timer<br/>Reject promise"]
    TimeoutReject["Timer callback<br/>Reject promise<br/>Remove from registry"]
    
    End["Promise settled"]
    
    Start --> CreatePromise
    CreatePromise --> SetTimer
    SetTimer --> StorePromise
    StorePromise --> SendMsg
    SendMsg --> Response
    
    Response -->|"Yes, success"| Resolve
    Response -->|"Yes, error"| Reject
    Response -->|"No"| TimeoutExpired
    
    TimeoutExpired -->|"Yes"| TimeoutReject
    TimeoutExpired -->|"No"| Response
    
    Resolve --> End
    Reject --> End
    TimeoutReject --> End
```

**Sources**: [client-js/client/client.ts:606-620]()

### Default Timeout Behavior

When no timeout is specified in `sendClientRequest()`, the dispatcher may use a default timeout or wait indefinitely, depending on the implementation. Applications should generally specify timeouts for robustness.

**Sources**: [client-js/client/client.ts:606-620]()

## Function Call Handling

Function calls represent a special case of bidirectional messaging where the bot invokes client-side handlers and expects results. The `MessageDispatcher` doesn't directly handle function calls, but they follow a similar correlation pattern.

### Function Call Flow

```mermaid
sequenceDiagram
    participant Bot as "Bot"
    participant Transport as "Transport"
    participant Client as "PipecatClient"
    participant Handler as "Registered Handler"
    participant Dispatcher as "MessageDispatcher"
    
    Note over Bot,Dispatcher: Inbound Function Call
    Bot->>Transport: LLM_FUNCTION_CALL<br/>{function_name, args, tool_call_id}
    Transport->>Client: handleMessage()
    Client->>Client: Lookup registered handler
    
    alt Handler Registered
        Client->>Handler: Execute callback(params)
        Handler-->>Client: Return result
        Client->>Dispatcher: sendMessage(LLM_FUNCTION_CALL_RESULT)
        Dispatcher->>Transport: Send result message
        Transport->>Bot: LLM_FUNCTION_CALL_RESULT<br/>{function_name, tool_call_id, result}
    end
    
    Client->>Client: Emit LLMFunctionCall event
```

**Sources**: [client-js/client/client.ts:753-792]()

### Registration and Invocation

Handlers are registered with `registerFunctionCallHandler()`:

```typescript
public registerFunctionCallHandler(
  functionName: string,
  callback: FunctionCallCallback
) {
  this._functionCallCallbacks[functionName] = callback;
}
```

When a `LLM_FUNCTION_CALL` message arrives, the client:
1. Checks for a registered handler by function name
2. If found, invokes the handler with the function parameters
3. Awaits the handler's promise
4. If the handler returns a result (not `null` or `undefined`), sends an `LLM_FUNCTION_CALL_RESULT` message
5. Emits a generic `LLMFunctionCall` event regardless of handler registration

**Sources**: [client-js/client/client.ts:622-635](), [client-js/client/client.ts:753-792]()

### Automatic Result Sending

The client automatically constructs and sends result messages when handlers return values:

```typescript
fc(params).then((result) => {
  if (result == undefined) {
    return;
  }
  this._transport.sendMessage(
    new RTVIMessage(RTVIMessageType.LLM_FUNCTION_CALL_RESULT, {
      function_name: data.function_name,
      tool_call_id: data.tool_call_id,
      arguments: data.args,
      result,
    })
  );
});
```

**Sources**: [client-js/client/client.ts:770-783]()

## Disconnect and Cleanup

When the client disconnects, the `MessageDispatcher` must clean up any pending promises to prevent memory leaks and ensure proper error handling.

### Cleanup Process

The `disconnect()` method on the dispatcher is called during client disconnection:

```typescript
public async disconnect(): Promise<void> {
  await this._transport.disconnect();
  this._messageDispatcher.disconnect();
}
```

The dispatcher's `disconnect()` method should:
1. Iterate through all pending promises in the registry
2. Reject each promise with a disconnect error
3. Clear all timeouts
4. Empty the promise registry
5. Reset internal state

This ensures that any code waiting on `sendClientRequest()` receives a proper rejection rather than hanging indefinitely.

**Sources**: [client-js/client/client.ts:478-481]()

## Integration with PipecatClient

The `MessageDispatcher` is tightly integrated with the `PipecatClient` lifecycle and is used exclusively for client-initiated request-response messaging.

### Initialization

The dispatcher is created in the `_initialize()` private method, which is called from the constructor:

```typescript
private _initialize() {
  this._transport.initialize(this._options, this.handleMessage.bind(this));
  
  // Create a new message dispatch queue for async message handling
  this._messageDispatcher = new MessageDispatcher(
    this._transport.sendMessage.bind(this._transport)
  );
}
```

**Sources**: [client-js/client/client.ts:487-494]()

### Message Routing

All incoming messages from the transport are routed through `handleMessage()`, which switches on the message type. Only `SERVER_RESPONSE` and `ERROR_RESPONSE` types are forwarded to the dispatcher:

```typescript
protected handleMessage(ev: RTVIMessage): void {
  logger.debug("[RTVI Message]", ev);
  
  switch (ev.type) {
    // ... other cases ...
    case RTVIMessageType.SERVER_RESPONSE: {
      this._messageDispatcher.resolve(ev);
      break;
    }
    case RTVIMessageType.ERROR_RESPONSE: {
      const resp = this._messageDispatcher.reject(ev);
      this._options.callbacks?.onMessageError?.(resp as RTVIMessage);
      break;
    }
    // ... other cases ...
  }
}
```

**Sources**: [client-js/client/client.ts:670-805]()

### Decorator Pattern

The `@transportReady` decorator ensures that dispatch methods can only be called when the transport is in a ready state:

```typescript
@transportReady
public async sendClientRequest(
  msgType: string,
  data: unknown,
  timeout?: number
) {
  // ...
}
```

This prevents attempts to dispatch messages before the connection is established, which would result in lost messages or errors.

**Sources**: [client-js/client/client.ts:606-620](), [client-js/client/decorators.ts]()

## Message Types Summary

The following RTVI message types are involved in the dispatching system:

| Message Type | Direction | Purpose | Dispatcher Involvement |
|--------------|-----------|---------|----------------------|
| `CLIENT_READY` | Outbound | Signal client is ready | Direct send (no dispatch) |
| `CLIENT_MESSAGE` | Outbound | Generic client request | Dispatched with correlation |
| `SEND_TEXT` | Outbound | Send text to bot | Direct send (no dispatch) |
| `SERVER_RESPONSE` | Inbound | Response to CLIENT_MESSAGE | Resolves dispatched promise |
| `ERROR_RESPONSE` | Inbound | Error response | Rejects dispatched promise |
| `LLM_FUNCTION_CALL` | Inbound | Bot requests function execution | Handler invocation (not dispatched) |
| `LLM_FUNCTION_CALL_RESULT` | Outbound | Function execution result | Direct send (no dispatch) |

**Sources**: [client-js/rtvi/messages.ts:21-70](), [client-js/client/client.ts:670-805]()

## Error Scenarios

The dispatching system handles several error conditions:

### Transport Not Ready

If a dispatch method is called before the transport is ready, the `@transportReady` decorator throws an error. Applications should wait for the `onBotReady` callback before making requests.

**Sources**: [client-js/client/decorators.ts]()

### Timeout Expiration

If a response is not received within the specified timeout, the dispatcher rejects the promise with a timeout error. Applications should handle this appropriately:

```typescript
try {
  const result = await client.sendClientRequest("query", { key: "value" }, 5000);
  // Handle result
} catch (error) {
  // Handle timeout or other errors
}
```

**Sources**: [client-js/client/client.ts:606-620]()

### Message Errors

When the server sends an `ERROR_RESPONSE`, the dispatcher rejects the promise and the `onMessageError` callback is invoked, allowing for centralized error handling.

**Sources**: [client-js/client/client.ts:696-699]()

### Connection Loss

If the transport disconnects while requests are pending, the dispatcher's `disconnect()` method rejects all pending promises, ensuring no requests are left hanging.

**Sources**: [client-js/client/client.ts:478-481]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/client/logger.ts](client-js/client/logger.ts)
- [client-js/client/rest_helpers.ts](client-js/client/rest_helpers.ts)
- [client-js/client/transport.ts](client-js/client/transport.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/README.md](client-react/README.md)

</details>



This page documents the `PipecatClientOptions` interface and its properties used to initialize a PipecatClient instance. The configuration includes the required transport layer, optional event callbacks, and media device settings.

For information about connecting to a bot, see page 2.2 (Connection Lifecycle). For runtime bot service configuration (LLM, TTS, etc.), see page 4.6 (Advanced Configuration).

## PipecatClientOptions Interface

The `PipecatClientOptions` interface defines all configuration options passed to the `PipecatClient` constructor:

```mermaid
classDiagram
    class PipecatClientOptions {
        +Transport transport
        +RTVIEventCallbacks? callbacks
        +boolean? enableMic
        +boolean? enableCam
        +boolean? enableScreenShare
    }
    
    class Transport {
        <<abstract>>
        +initialize()
        +connect()
        +disconnect()
        +sendMessage()
    }
    
    class RTVIEventCallbacks {
        +onConnected?()
        +onDisconnected?()
        +onBotReady?()
        +onError?()
        +40+ other callbacks
    }
    
    PipecatClientOptions --> Transport : requires
    PipecatClientOptions --> RTVIEventCallbacks : optional
```

Sources: [client-js/client/client.ts:119-150]()

## Constructor Initialization

When a PipecatClient is instantiated, the options are processed and defaults are applied:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Constructor as "PipecatClient Constructor"
    participant Options as "_options"
    participant Transport as "_transport"
    
    App->>Constructor: new PipecatClient(options)
    Constructor->>Constructor: Wrap callbacks with event emitters
    Constructor->>Options: Set defaults (enableMic=true, etc.)
    Constructor->>Transport: Initialize transport
    Constructor->>Constructor: Create MessageDispatcher
    Constructor-->>App: PipecatClient instance
```

The constructor performs the following initialization steps:

1. Wraps all provided callbacks with event emission logic (dual callback/event pattern)
2. Applies default values for optional properties
3. Initializes the transport with the processed options
4. Creates a MessageDispatcher for asynchronous messaging

Sources: [client-js/client/client.ts:165-361]()

## Configuration Management

The Pipecat client follows an important architectural principle: **the bot is the single source of truth for configuration**. The client does not maintain its own configuration state but provides methods to interact with the bot's configuration.

### Getting Configuration

To retrieve the current bot configuration:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "RTVIClient"
    participant Dispatcher as "MessageDispatcher"
    participant Bot as "Pipecat Bot"
    
    App->>Client: getConfig()
    Client->>Dispatcher: dispatch(RTVIMessage.getBotConfig())
    Dispatcher->>Bot: GET_CONFIG message
    Bot->>Dispatcher: CONFIG message with current config
    Dispatcher->>Client: Return config data
    Client->>App: Return RTVIClientConfigOption[]
```

Sources: [client-js/src/client.ts:672-677](), [client-js/src/messages.ts:164-167]()

### Updating Configuration

To update the bot configuration:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "RTVIClient"
    participant Dispatcher as "MessageDispatcher"
    participant Bot as "Pipecat Bot"
    
    App->>Client: updateConfig(newConfig, interrupt)
    Client->>Dispatcher: dispatch(RTVIMessage.updateConfig())
    Dispatcher->>Bot: UPDATE_CONFIG message
    Bot->>Bot: Apply configuration changes
    Bot->>Dispatcher: CONFIG message with updated config
    Dispatcher->>Client: Return updated config
    Client->>App: Return RTVIMessage
```

The `interrupt` parameter determines whether the bot should interrupt its current processing to apply the changes immediately.

Sources: [client-js/src/client.ts:686-696](), [client-js/src/messages.ts:151-159]()

## Configuration Helper Methods

The client provides several helper methods for working with configuration:

### Service Option Methods

```mermaid
flowchart LR
    subgraph "Helper Methods"
        GetServiceOptions["getServiceOptionsFromConfig(serviceKey, config?)"]
        GetOptionValue["getServiceOptionValueFromConfig(serviceKey, option, config?)"]
        SetOption["setServiceOptionInConfig(serviceKey, option, config?)"]
        SetOptions["setConfigOptions(configOptions, config?)"]
    end
    
    subgraph "Configuration Objects"
        ServiceConfig["Service Configuration"]
        OptionValue["Option Value"]
        UpdatedConfig["Updated Configuration"]
    end
    
    GetServiceOptions --> ServiceConfig
    GetOptionValue --> OptionValue
    SetOption --> UpdatedConfig
    SetOptions --> UpdatedConfig
```

These methods help you:
1. Retrieve options for a specific service
2. Get a specific option value
3. Update a service option while preserving other options
4. Update multiple service options at once

Sources: [client-js/src/client.ts:713-872]()

## Common Configuration Patterns

### Configuring LLM Service

The Large Language Model service typically accepts options like:

| Option | Description | Example Value |
|--------|-------------|---------------|
| model | Model identifier | "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo" |
| messages | Initial conversation context | [{"role": "system", "content": "You are a helpful assistant"}] |
| temperature | Controls response randomness | 0.7 |

### Configuring TTS Service

The Text-to-Speech service typically accepts:

| Option | Description | Example Value |
|--------|-------------|---------------|
| voice | Voice identifier | "79a125e8-cd45-4c13-8a67-188112f4dd22" |
| rate | Speaking rate | 1.0 |
| pitch | Voice pitch | 1.0 |

### Example: Updating LLM Configuration

```javascript
// Get current configuration
const config = await rtviClient.getConfig();

// Update LLM model
const updatedConfig = await rtviClient.setServiceOptionInConfig(
  "llm", 
  { name: "model", value: "meta-llama/Meta-Llama-3.1-70B-Instruct" }
);

// Send updated configuration to bot
await rtviClient.updateConfig(updatedConfig);
```

Sources: [README.md:92-127]()

## Configuration Lifecycle

The configuration lifecycle in Pipecat follows this pattern:

```mermaid
stateDiagram-v2
    [*] --> InitialConfig: Set in client constructor
    InitialConfig --> ServerProcessed: Sent to server during connect()
    ServerProcessed --> BotConfiguration: Bot initializes with config
    BotConfiguration --> RuntimeUpdates: Client can query/update
    RuntimeUpdates --> BotConfiguration: Changes applied by bot
    BotConfiguration --> [*]: Session ends
```

Sources: [client-js/src/client.ts:429-540](), [CHANGELOG.md:98-101]()

## Best Practices

1. **Bot as Single Source of Truth**: Always query the bot for the current configuration before making changes.
2. **Service-Specific Updates**: Use the helper methods to update specific service options rather than replacing the entire configuration.
3. **Consider Interruption**: Use the `interrupt` parameter wisely - set to `true` for immediate changes, `false` to wait for the bot's current processing to complete.
4. **Validate Configuration**: Use the `describeConfig()` method to understand what options are available for each service.
5. **Error Handling**: Configuration updates can fail if options are invalid, so always handle potential errors.

Sources: [CHANGELOG.md:98-101](), [client-js/src/client.ts:686-696]()

## Advanced Usage

### Describing Configuration

To discover what configuration options are available:

```javascript
const configDescription = await rtviClient.describeConfig();
```

This returns a description of available configuration options, which can be useful for building dynamic configuration interfaces.

Sources: [client-js/src/client.ts:702-705](), [client-js/src/messages.ts:161-163]()

### Bulk Configuration Updates

For updating multiple service options at once:

```javascript
const newConfig = await rtviClient.setConfigOptions([
  {
    service: "llm",
    options: [
      { name: "temperature", value: 0.8 },
      { name: "max_tokens", value: 1024 }
    ]
  },
  {
    service: "tts",
    options: [
      { name: "voice", value: "new-voice-id" }
    ]
  }
]);

await rtviClient.updateConfig(newConfig);
```

Sources: [client-js/src/client.ts:855-872]()

## Historical Context

In version 0.2.0 of the library, client-side configuration management was significantly changed. Prior to this version, the client maintained its own configuration state. This was removed to ensure that the bot is always the single source of truth for configuration, making the client "stateless" with respect to configuration management.

Sources: [CHANGELOG.md:98-105]()

---

# Page: React Client

# React Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/package.json](client-js/package.json)
- [client-react/README.md](client-react/README.md)
- [client-react/package.json](client-react/package.json)
- [client-react/src/index.ts](client-react/src/index.ts)
- [package-lock.json](package-lock.json)

</details>



The `@pipecat-ai/client-react` package provides React-specific abstractions, components, and hooks for building voice and video AI applications with Pipecat. It wraps the core `@pipecat-ai/client-js` functionality with React patterns including Context API, custom hooks, and pre-built UI components.

This page covers the architecture and components of the React client. For detailed information about:
- Setting up providers and context, see [Provider Setup](#3.1)
- Managing device and connection state, see [State Management](#3.2)  
- Rendering audio and video, see [Media Components](#3.3)
- Headless control components, see [Control Components](#3.4)
- Custom hooks for accessing client functionality, see [Hooks](#3.5)
- The underlying JavaScript client, see [Core JavaScript Client](#2)

## Package Structure

The React client is published as `@pipecat-ai/client-react` and has peer dependencies on `@pipecat-ai/client-js`, `react` (>=18), and `react-dom` (>=18). It uses Jotai for reactive state management.

```
@pipecat-ai/client-react
├── PipecatClientProvider      (Root context provider)
├── Components                  (UI components)
│   ├── PipecatClientAudio
│   ├── PipecatClientVideo
│   ├── PipecatClientCamToggle
│   ├── PipecatClientMicToggle
│   ├── PipecatClientScreenShareToggle
│   └── VoiceVisualizer
└── Hooks                       (Custom React hooks)
    ├── usePipecatClient
    ├── usePipecatClientCamControl
    ├── usePipecatClientMicControl
    ├── usePipecatClientMediaDevices
    ├── usePipecatClientMediaTrack
    ├── usePipecatClientScreenShareControl
    ├── usePipecatClientTransportState
    └── useRTVIClientEvent
```

**Sources:** [client-react/package.json:1-45](), [client-react/src/index.ts:1-40](), [client-react/README.md:1-299]()

## Relationship to Core Client

The React client is a thin wrapper around `PipecatClient` from `@pipecat-ai/client-js`. It does not reimplement client functionality, but instead provides React-friendly access patterns to the underlying client instance.

### Core Client Wrapping Pattern

```mermaid
graph TB
    subgraph "Application Layer"
        App["React Application"]
    end
    
    subgraph "@pipecat-ai/client-react"
        Provider["PipecatClientProvider"]
        Hooks["Custom Hooks<br/>- usePipecatClient<br/>- usePipecatClientMicControl<br/>- usePipecatClientMediaDevices<br/>etc."]
        Components["React Components<br/>- PipecatClientAudio<br/>- PipecatClientVideo<br/>- PipecatClientCamToggle<br/>etc."]
    end
    
    subgraph "@pipecat-ai/client-js"
        Client["PipecatClient"]
        Events["RTVIEvent System"]
    end
    
    App -->|"provides client instance"| Provider
    Provider -->|"React.Context"| Hooks
    Provider -->|"React.Context"| Components
    
    Hooks -->|"access & control"| Client
    Components -->|"access & control"| Client
    
    Client -->|"emits"| Events
    Events -->|"useRTVIClientEvent"| Hooks
    Events -->|"subscription"| Components
    
    style Provider fill:#ffe1f5
    style Client fill:#e1f5ff
```

**Sources:** [README.md:12-15](), [client-react/README.md:1-299]()

## Architecture Overview

The React client follows a provider-consumer pattern with centralized state management. The architecture consists of three main layers:

### React Client Layer Architecture

```mermaid
graph TB
    subgraph "Provider Layer"
        PCP["PipecatClientProvider<br/>(client-react/src/PipecatClientProvider)"]
        PCSP["PipecatClientStateProvider<br/>(client-react/src/PipecatClientState)"]
        RTVICP["RTVIEventContext<br/>(client-react/src/RTVIClientProvider)"]
    end
    
    subgraph "State Layer - Jotai Atoms"
        MicAtom["micEnabledAtom"]
        CamAtom["camEnabledAtom"]
        ScreenAtom["screenShareEnabledAtom"]
        TransportAtom["transportStateAtom"]
        DeviceAtoms["Device State Atoms<br/>- availableMicsAtom<br/>- availableCamsAtom<br/>- selectedMicAtom<br/>etc."]
    end
    
    subgraph "Consumer Layer"
        HooksLayer["React Hooks<br/>- usePipecatClient<br/>- usePipecatClientMicControl<br/>- usePipecatClientMediaDevices<br/>- useRTVIClientEvent<br/>etc."]
        ComponentsLayer["React Components<br/>- PipecatClientAudio<br/>- PipecatClientVideo<br/>- PipecatClientCamToggle<br/>- PipecatClientMicToggle<br/>etc."]
    end
    
    subgraph "Core Client"
        PCClient["PipecatClient<br/>(@pipecat-ai/client-js)"]
    end
    
    PCP -->|"wraps"| PCClient
    PCP -->|"provides"| RTVICP
    PCSP -->|"manages"| MicAtom
    PCSP -->|"manages"| CamAtom
    PCSP -->|"manages"| ScreenAtom
    PCSP -->|"manages"| TransportAtom
    PCSP -->|"manages"| DeviceAtoms
    
    RTVICP -->|"event subscriptions"| PCClient
    PCSP -->|"syncs with"| PCClient
    
    HooksLayer -->|"useContext"| RTVICP
    HooksLayer -->|"useAtom"| MicAtom
    HooksLayer -->|"useAtom"| CamAtom
    HooksLayer -->|"useAtom"| DeviceAtoms
    
    ComponentsLayer -->|"uses"| HooksLayer
    ComponentsLayer -->|"accesses"| PCClient
```

**Sources:** [client-react/src/index.ts:1-40](), [package-lock.json:48-73]()

## Provider System

The React client uses a hierarchical provider system to make the `PipecatClient` instance and related state available throughout the component tree.

### Provider Hierarchy

| Provider | Purpose | Context Provided |
|----------|---------|------------------|
| `PipecatClientProvider` | Root provider that wraps the `PipecatClient` instance | Client instance access |
| `PipecatClientStateProvider` | Manages device and connection state using Jotai | Reactive device state atoms |
| `RTVIEventContext` | Enables event subscription throughout the tree | Event handler registration |

### Typical Provider Setup

Applications must wrap their component tree with `PipecatClientProvider` and pass a `PipecatClient` instance:

```
<PipecatClientProvider client={pcClient}>
  <App />
  <PipecatClientAudio />
</PipecatClientProvider>
```

The provider automatically sets up:
- React Context for client access
- Event subscription infrastructure
- Jotai atoms for reactive state
- Cleanup on unmount

**Sources:** [client-react/README.md:47-59](), [README.md:27-36]()

## Component Categories

The React client provides two categories of components:

### Media Rendering Components

These components handle audio and video track rendering:

| Component | Purpose | Track Source |
|-----------|---------|--------------|
| `PipecatClientAudio` | Renders bot audio track to `<audio>` element | Bot audio from transport |
| `PipecatClientVideo` | Renders video track to `<video>` element | Bot or local camera |
| `VoiceVisualizer` | Renders audio level visualization to `<canvas>` | Bot or local audio |

### Control Components (Headless)

These are headless components that provide state and handlers via render props:

| Component | Purpose | State Exposed |
|-----------|---------|---------------|
| `PipecatClientCamToggle` | Camera enable/disable control | `isCamEnabled`, `onClick`, `disabled` |
| `PipecatClientMicToggle` | Microphone enable/disable control | `isMicEnabled`, `onClick`, `disabled` |
| `PipecatClientScreenShareToggle` | Screen share enable/disable control | `isScreenShareEnabled`, `onClick`, `disabled` |

**Sources:** [client-react/README.md:45-160](), [client-react/src/index.ts:7-12]()

## Hook System

The React client exposes custom hooks for accessing client functionality and state. All hooks must be used within a `PipecatClientProvider`.

### Hook Categories and Mapping

```mermaid
graph LR
    subgraph "Client Access"
        UseClient["usePipecatClient"]
    end
    
    subgraph "Device Control"
        UseMic["usePipecatClientMicControl"]
        UseCam["usePipecatClientCamControl"]
        UseScreen["usePipecatClientScreenShareControl"]
        UseDevices["usePipecatClientMediaDevices"]
    end
    
    subgraph "Media Tracks"
        UseTrack["usePipecatClientMediaTrack"]
    end
    
    subgraph "State & Events"
        UseTransport["usePipecatClientTransportState"]
        UseEvent["useRTVIClientEvent"]
    end
    
    UseClient -->|"returns"| ClientInstance["PipecatClient instance"]
    
    UseMic -->|"controls"| MicState["enableMic, isMicEnabled"]
    UseCam -->|"controls"| CamState["enableCam, isCamEnabled"]
    UseScreen -->|"controls"| ScreenState["enableScreenShare, isScreenShareEnabled"]
    UseDevices -->|"provides"| DeviceState["availableMics, availableCams,<br/>selectedMic, selectedCam,<br/>updateMic, updateCam"]
    
    UseTrack -->|"returns"| Track["MediaStreamTrack | null"]
    
    UseTransport -->|"returns"| TransportState["TransportState enum"]
    UseEvent -->|"subscribes to"| EventEmitter["RTVIEvent emissions"]
```

**Sources:** [client-react/README.md:161-299](), [client-react/src/index.ts:13-20]()

## State Management with Jotai

The React client uses Jotai for reactive state management. Jotai atoms track:

- Microphone enabled state (`micEnabledAtom`)
- Camera enabled state (`camEnabledAtom`)
- Screen share enabled state (`screenShareEnabledAtom`)
- Transport connection state (`transportStateAtom`)
- Available and selected media devices (various device atoms)

Hooks access these atoms using `useAtom` and `useAtomValue`, providing automatic re-renders when state changes. The `PipecatClientStateProvider` synchronizes these atoms with the underlying `PipecatClient` instance by subscribing to relevant events.

**Sources:** [package-lock.json:52-53](), [client-react/package.json:42-44]()

## Integration Pattern

### Typical Integration Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Provider as "PipecatClientProvider"
    participant Hook as "Custom Hook<br/>(e.g., usePipecatClient)"
    participant Client as "PipecatClient"
    participant Transport as "Transport"
    
    App->>Client: new PipecatClient({ transport })
    App->>Provider: <PipecatClientProvider client={client}>
    Provider->>Provider: Setup React Context
    Provider->>Provider: Initialize Jotai atoms
    Provider->>Client: Subscribe to events
    
    Note over App,Transport: User interaction
    App->>Hook: const client = usePipecatClient()
    Hook->>Provider: useContext()
    Provider-->>Hook: client instance
    Hook-->>App: client
    
    App->>Client: client.startBotAndConnect()
    Client->>Transport: connect()
    Transport-->>Client: Connected
    Client->>Provider: Emit RTVIEvent.Connected
    Provider->>Provider: Update Jotai atoms
    Provider-->>App: Re-render consumers
```

**Sources:** [README.md:86-135](), [client-react/README.md:14-43]()

## Type Safety

The React client maintains full TypeScript type safety by re-exporting types from `@pipecat-ai/client-js`. Components and hooks are fully typed, including:

- Generic parameters for hook return types
- Strongly-typed event handlers
- Typed render prop parameters
- MediaStreamTrack types for video and audio tracks

This ensures compile-time safety when using the React client with TypeScript applications.

**Sources:** [client-react/package.json:35-36](), [client-js/package.json:1-48]()

---

# Page: Provider Setup

# Provider Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-react/README.md](client-react/README.md)
- [client-react/src/PipecatClientProvider.tsx](client-react/src/PipecatClientProvider.tsx)
- [client-react/src/PipecatClientState.tsx](client-react/src/PipecatClientState.tsx)
- [client-react/src/RTVIEventContext.ts](client-react/src/RTVIEventContext.ts)
- [client-react/src/usePipecatClientCamControl.ts](client-react/src/usePipecatClientCamControl.ts)
- [client-react/src/usePipecatClientMediaDevices.ts](client-react/src/usePipecatClientMediaDevices.ts)
- [client-react/src/usePipecatClientMicControl.ts](client-react/src/usePipecatClientMicControl.ts)
- [client-react/src/usePipecatClientTransportState.ts](client-react/src/usePipecatClientTransportState.ts)
- [client-react/src/useRTVIClientEvent.ts](client-react/src/useRTVIClientEvent.ts)

</details>



This page documents the React context provider hierarchy required to use the `@pipecat-ai/client-react` package. It covers `PipecatClientProvider`, `RTVIEventContext`, and the nested context structure that enables React components and hooks to access the Pipecat client instance and subscribe to events.

For information about state management within the providers, see [State Management](#3.2). For information about using hooks and components that consume these contexts, see [Hooks](#3.5).

## Provider Architecture Overview

The React client uses a multi-layered context provider architecture to expose the core `PipecatClient` instance and manage event subscriptions:

```mermaid
graph TB
    App["Application Root"]
    JotaiProvider["JotaiProvider<br/>(from jotai/react)"]
    ClientContext["PipecatClientContext<br/>Context.Provider"]
    EventContext["RTVIEventContext<br/>Context.Provider"]
    StateProvider["PipecatClientStateProvider"]
    Children["Application Components"]
    
    App -->|wraps| PipecatClientProvider
    PipecatClientProvider -->|creates| JotaiProvider
    JotaiProvider -->|creates| ClientContext
    ClientContext -->|creates| EventContext
    EventContext -->|creates| StateProvider
    StateProvider -->|renders| Children
    
    ClientContext -.->|provides client instance| Children
    EventContext -.->|provides on/off methods| Children
    StateProvider -.->|provides media state| Children
```

**Diagram: Provider hierarchy and nesting structure**

Sources: [client-react/src/PipecatClientProvider.tsx:115-123](), [client-react/src/PipecatClientState.tsx:103-119]()

## PipecatClientProvider Component

`PipecatClientProvider` is the root component that must wrap all other Pipecat React components and hooks. It accepts a `PipecatClient` instance and makes it available throughout the component tree.

### Props

| Prop | Type | Required | Description |
|------|------|----------|-------------|
| `client` | `PipecatClient` | Yes | Singleton instance of PipecatClient from `@pipecat-ai/client-js` |
| `jotaiStore` | `Store` | No | Custom Jotai store for state management. If not provided, a default store is created |
| `children` | `ReactNode` | Yes | Child components to be wrapped by the provider |

### Basic Usage

```typescript
import { PipecatClient } from "@pipecat-ai/client-js";
import { PipecatClientProvider } from "@pipecat-ai/client-react";
import { DailyTransport } from "@pipecat-ai/daily-transport";

const client = new PipecatClient({
  transport: new DailyTransport(),
  enableMic: true,
  enableCam: false,
});

function App() {
  return (
    <PipecatClientProvider client={client}>
      <YourComponents />
    </PipecatClientProvider>
  );
}
```

Sources: [client-react/README.md:16-31](), [client-react/src/PipecatClientProvider.tsx:24-27]()

## Context Definitions

The provider hierarchy exposes multiple React contexts that can be consumed by hooks and components:

```mermaid
graph LR
    subgraph "Contexts Created"
        ClientCtx["PipecatClientContext<br/>{client?: PipecatClient}"]
        EventCtx["RTVIEventContext<br/>{on, off}"]
        CamCtx["PipecatClientCamStateContext<br/>{enableCam, isCamEnabled}"]
        MicCtx["PipecatClientMicStateContext<br/>{enableMic, isMicEnabled}"]
        ScreenCtx["PipecatClientScreenShareStateContext<br/>{enableScreenShare, isScreenShareEnabled}"]
        TransportCtx["PipecatClientTransportStateContext<br/>TransportState"]
    end
    
    subgraph "Hooks That Consume"
        UseClient["usePipecatClient()"]
        UseEvent["useRTVIClientEvent()"]
        UseCam["usePipecatClientCamControl()"]
        UseMic["usePipecatClientMicControl()"]
        UseTransport["usePipecatClientTransportState()"]
    end
    
    ClientCtx -.->|consumed by| UseClient
    EventCtx -.->|consumed by| UseEvent
    CamCtx -.->|consumed by| UseCam
    MicCtx -.->|consumed by| UseMic
    TransportCtx -.->|consumed by| UseTransport
```

**Diagram: Context to hook relationships**

Sources: [client-react/src/PipecatClientProvider.tsx:31-33](), [client-react/src/RTVIEventContext.ts:9-15](), [client-react/src/PipecatClientState.tsx:13-47]()

### PipecatClientContext

Provides access to the core `PipecatClient` instance. Created in [client-react/src/PipecatClientProvider.tsx:31-33]().

```typescript
export const PipecatClientContext = createContext<{ client?: PipecatClient }>({});
```

### RTVIEventContext

Provides `on` and `off` methods for event subscription. These methods manage an internal event handler registry that forwards events from the client to React components. Created in [client-react/src/RTVIEventContext.ts:9-15]().

```typescript
export const RTVIEventContext = createContext<{
  on: <E extends RTVIEvent>(event: E, handler: RTVIEventHandler<E>) => void;
  off: <E extends RTVIEvent>(event: E, handler: RTVIEventHandler<E>) => void;
}>({ on: () => {}, off: () => {} });
```

Sources: [client-react/src/RTVIEventContext.ts:1-16]()

### State Contexts

The `PipecatClientStateProvider` creates four additional contexts for managing media device and connection state. These are documented in detail in [State Management](#3.2).

Sources: [client-react/src/PipecatClientState.tsx:13-47]()

## Event Subscription Model

`PipecatClientProvider` implements a centralized event subscription system that bridges the core client's event emitter with React's component lifecycle:

```mermaid
sequenceDiagram
    participant Provider as PipecatClientProvider
    participant Map as eventHandlersMap
    participant Client as PipecatClient
    participant Component as React Component
    
    Note over Provider,Client: Provider Initialization
    Provider->>Provider: Create eventHandlersMap ref
    Provider->>Client: Get all RTVIEvent values
    loop For each event type
        Provider->>Client: client.on(event, handler)
    end
    
    Note over Provider,Component: Component Subscribes
    Component->>Provider: RTVIEventContext.on(event, handler)
    Provider->>Map: Add handler to Set for event
    
    Note over Client,Component: Event Occurs
    Client->>Provider: Emit event
    Provider->>Map: Get handlers for event
    Map-->>Provider: Set<Handler>
    loop For each handler
        Provider->>Component: Call handler with payload
    end
    
    Note over Provider,Component: Component Unsubscribes
    Component->>Provider: RTVIEventContext.off(event, handler)
    Provider->>Map: Remove handler from Set
```

**Diagram: Event subscription and dispatch flow**

### Implementation Details

The provider uses a ref to maintain an `EventHandlersMap` that maps each `RTVIEvent` to a `Set` of handlers:

```typescript
type EventHandlersMap = {
  [E in RTVIEvent]?: Set<RTVIEventHandler<E>>;
};

const eventHandlersMap = useRef<EventHandlersMap>({});
```

During initialization, the provider subscribes to all RTVI events on the client [client-react/src/PipecatClientProvider.tsx:51-96](). When an event fires, the provider's handler looks up all registered component handlers in the map and invokes them [client-react/src/PipecatClientProvider.tsx:72-84]().

The `on` and `off` methods provided by `RTVIEventContext` add and remove handlers from the internal map [client-react/src/PipecatClientProvider.tsx:98-113]().

Sources: [client-react/src/PipecatClientProvider.tsx:35-96]()

## Provider Initialization

When `PipecatClientProvider` mounts, it performs the following initialization steps:

| Step | Code Location | Purpose |
|------|---------------|---------|
| 1. Set client metadata | [client-react/src/PipecatClientProvider.tsx:42-47]() | Identifies the library name and version to the server |
| 2. Initialize event map | [client-react/src/PipecatClientProvider.tsx:49]() | Creates the ref for storing event handlers |
| 3. Subscribe to all events | [client-react/src/PipecatClientProvider.tsx:51-96]() | Registers a handler for each RTVIEvent on the client |
| 4. Provide contexts | [client-react/src/PipecatClientProvider.tsx:115-123]() | Wraps children with Jotai, client, and event contexts |

The provider also cleans up by unsubscribing from all events when the client changes or the component unmounts [client-react/src/PipecatClientProvider.tsx:91-95]().

Sources: [client-react/src/PipecatClientProvider.tsx:39-124]()

## Jotai Integration

`PipecatClientProvider` uses [Jotai](https://jotai.org/) for atomic state management. A Jotai store is created or provided at the top of the provider hierarchy [client-react/src/PipecatClientProvider.tsx:29]():

```typescript
const defaultStore = createStore();

export const PipecatClientProvider: React.FC<React.PropsWithChildren<Props>> = 
  ({ children, client, jotaiStore = defaultStore }) => {
    // ...
    return (
      <JotaiProvider store={jotaiStore}>
        {/* Other providers */}
      </JotaiProvider>
    );
  };
```

This Jotai store is used by `usePipecatClientMediaDevices` and other hooks to manage device state using atoms [client-react/src/usePipecatClientMediaDevices.ts:16-21]().

### Custom Store Usage

Applications can provide their own Jotai store to integrate Pipecat state with other application state:

```typescript
import { createStore } from "jotai";
import { PipecatClientProvider } from "@pipecat-ai/client-react";

const myStore = createStore();

<PipecatClientProvider client={client} jotaiStore={myStore}>
  <App />
</PipecatClientProvider>
```

Sources: [client-react/src/PipecatClientProvider.tsx:13-14, 26, 29, 116]()

## Complete Provider Hierarchy

The full nesting structure created by `PipecatClientProvider` is:

```mermaid
graph TB
    Root["PipecatClientProvider<br/>(Component)"]
    Jotai["JotaiProvider<br/>store={jotaiStore}"]
    Client["PipecatClientContext.Provider<br/>value={{client}}"]
    Event["RTVIEventContext.Provider<br/>value={{on, off}}"]
    State["PipecatClientStateProvider<br/>(Component)"]
    Cam["PipecatClientCamStateContext.Provider"]
    Mic["PipecatClientMicStateContext.Provider"]
    Screen["PipecatClientScreenShareStateContext.Provider"]
    Transport["PipecatClientTransportStateContext.Provider"]
    Children["children"]
    
    Root --> Jotai
    Jotai --> Client
    Client --> Event
    Event --> State
    State --> Transport
    Transport --> Cam
    Cam --> Mic
    Mic --> Screen
    Screen --> Children
```

**Diagram: Complete context provider nesting from root to children**

Sources: [client-react/src/PipecatClientProvider.tsx:115-124](), [client-react/src/PipecatClientState.tsx:103-120]()

## Usage in Components

Once the provider is set up, child components can access the client and subscribe to events using hooks:

```typescript
import { usePipecatClient, useRTVIClientEvent } from "@pipecat-ai/client-react";
import { RTVIEvent } from "@pipecat-ai/client-js";

function MyComponent() {
  const client = usePipecatClient();
  
  useRTVIClientEvent(RTVIEvent.BotReady, () => {
    console.log("Bot is ready!");
  });
  
  return <button onClick={() => client.startBotAndConnect(...)}>Connect</button>;
}
```

The `usePipecatClient` hook accesses `PipecatClientContext` [client-react/src/usePipecatClient.ts](), while `useRTVIClientEvent` uses `RTVIEventContext` to register event handlers [client-react/src/useRTVIClientEvent.ts:10-24]().

Sources: [client-react/README.md:163-198](), [client-react/src/useRTVIClientEvent.ts:1-25]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-react/src/PipecatClientProvider.tsx](client-react/src/PipecatClientProvider.tsx)
- [client-react/src/PipecatClientState.tsx](client-react/src/PipecatClientState.tsx)
- [client-react/src/RTVIEventContext.ts](client-react/src/RTVIEventContext.ts)
- [client-react/src/usePipecatClientCamControl.ts](client-react/src/usePipecatClientCamControl.ts)
- [client-react/src/usePipecatClientMediaDevices.ts](client-react/src/usePipecatClientMediaDevices.ts)
- [client-react/src/usePipecatClientMicControl.ts](client-react/src/usePipecatClientMicControl.ts)
- [client-react/src/usePipecatClientTransportState.ts](client-react/src/usePipecatClientTransportState.ts)
- [client-react/src/useRTVIClientEvent.ts](client-react/src/useRTVIClientEvent.ts)

</details>



## Purpose and Scope

This document explains how the `@pipecat-ai/client-react` package manages state for real-time media interactions. The React client wraps the core JavaScript client with React-specific state management patterns, making it easy to build reactive UIs that respond to connection state, media device changes, and user controls.

State management in the React client covers:
- Media device state (camera, microphone, screen sharing enabled/disabled)
- Transport connection state
- Available and selected media devices
- Event-driven state synchronization with the underlying `PipecatClient`

For information about the core client's event system that drives these state updates, see [Event System](#2.6). For information about the provider setup and context hierarchy, see [Provider Setup](#3.1). For information about the hooks that consume this state, see [Hooks](#3.5).

## State Management Architecture

The React client uses a dual-layered state management architecture combining React Context and Jotai atoms:

```mermaid
graph TB
    subgraph "Provider Hierarchy"
        JotaiProvider["JotaiProvider<br/>(jotai/react)"]
        PipecatClientContext["PipecatClientContext<br/>Provides: PipecatClient instance"]
        RTVIEventContext["RTVIEventContext<br/>Provides: on/off event handlers"]
        StateProvider["PipecatClientStateProvider<br/>Main state orchestrator"]
    end
    
    subgraph "Context-Based State"
        CamContext["PipecatClientCamStateContext<br/>{ enableCam, isCamEnabled }"]
        MicContext["PipecatClientMicStateContext<br/>{ enableMic, isMicEnabled }"]
        ScreenContext["PipecatClientScreenShareStateContext<br/>{ enableScreenShare, isScreenShareEnabled }"]
        TransportContext["PipecatClientTransportStateContext<br/>TransportState"]
    end
    
    subgraph "Jotai-Based State"
        DeviceAtoms["Device Atoms<br/>availableMicsAtom<br/>availableCamsAtom<br/>availableSpeakersAtom<br/>selectedMicAtom<br/>selectedCamAtom<br/>selectedSpeakerAtom"]
    end
    
    subgraph "Event Sources"
        ClientEvents["PipecatClient Events<br/>TransportStateChanged<br/>ScreenTrackStarted<br/>ScreenTrackStopped<br/>AvailableMicsUpdated<br/>CamUpdated<br/>etc."]
    end
    
    JotaiProvider --> PipecatClientContext
    PipecatClientContext --> RTVIEventContext
    RTVIEventContext --> StateProvider
    
    StateProvider --> CamContext
    StateProvider --> MicContext
    StateProvider --> ScreenContext
    StateProvider --> TransportContext
    
    StateProvider -.->|"manages via useRTVIClientEvent"| CamContext
    StateProvider -.->|"manages via useRTVIClientEvent"| MicContext
    StateProvider -.->|"manages via useRTVIClientEvent"| ScreenContext
    StateProvider -.->|"manages via useRTVIClientEvent"| TransportContext
    
    ClientEvents -.->|"triggers updates"| StateProvider
    
    JotaiProvider -->|"provides store for"| DeviceAtoms
    ClientEvents -.->|"updates via useAtomCallback"| DeviceAtoms
```

**Sources**: [client-react/src/PipecatClientProvider.tsx:1-126](), [client-react/src/PipecatClientState.tsx:1-121](), [client-react/src/usePipecatClientMediaDevices.ts:1-138]()

## Context-Based State

The `PipecatClientStateProvider` manages four separate React Contexts for simple boolean and enum state:

### Camera State Context

The `PipecatClientCamStateContext` tracks whether the local camera is enabled:

```typescript
{
  enableCam: (enabled: boolean) => void;
  isCamEnabled: boolean;
}
```

State is managed in [client-react/src/PipecatClientState.tsx:13-23, 53, 68-74]():
- Initially set to `false`
- Updated when `TransportStateChanged` event fires with state `"initialized"` by reading `client.isCamEnabled`
- Updated optimistically when `enableCam()` is called, which also calls `client.enableCam()`

### Microphone State Context

The `PipecatClientMicStateContext` tracks whether the local microphone is enabled:

```typescript
{
  enableMic: (enabled: boolean) => void;
  isMicEnabled: boolean;
}
```

State is managed in [client-react/src/PipecatClientState.tsx:24-34, 54, 76-82]():
- Initially set to `false`
- Updated when `TransportStateChanged` event fires with state `"initialized"` by reading `client.isMicEnabled`
- Updated optimistically when `enableMic()` is called, which also calls `client.enableMic()`

### Screen Share State Context

The `PipecatClientScreenShareStateContext` tracks whether screen sharing is active:

```typescript
{
  enableScreenShare: (enabled: boolean) => void;
  isScreenShareEnabled: boolean;
}
```

State is managed in [client-react/src/PipecatClientState.tsx:35-45, 55, 84-101]():
- Initially set to `false`
- Updated when `TransportStateChanged` event fires with state `"initialized"` by reading `client.isSharingScreen`
- Updated when `ScreenTrackStarted` event fires with `participant.local === true`
- Updated when `ScreenTrackStopped` event fires with `participant.local === true`
- `enableScreenShare()` delegates directly to `client.enableScreenShare()` without optimistic updates

### Transport State Context

The `PipecatClientTransportStateContext` tracks the transport connection state:

```typescript
type TransportState = "disconnected" | "initializing" | "initialized" | "authenticating" | "connecting" | "connected" | "ready" | "disconnecting" | "error";
```

State is managed in [client-react/src/PipecatClientState.tsx:46-47, 56-66]():
- Initially set to `"disconnected"`
- Updated directly from `TransportStateChanged` events
- Used to trigger re-synchronization of media state when transport reaches `"initialized"`

**Sources**: [client-react/src/PipecatClientState.tsx:13-120]()

## Jotai-Based State

Media device state uses Jotai atoms for more complex list and selection management. This approach provides efficient updates and fine-grained reactivity.

### Device Atoms

Six atoms track available and selected devices:

| Atom | Type | Purpose |
|------|------|---------|
| `availableMicsAtom` | `MediaDeviceInfo[]` | List of available microphones |
| `availableCamsAtom` | `MediaDeviceInfo[]` | List of available cameras |
| `availableSpeakersAtom` | `MediaDeviceInfo[]` | List of available speakers |
| `selectedMicAtom` | `MediaDeviceInfo \| {}` | Currently selected microphone |
| `selectedCamAtom` | `MediaDeviceInfo \| {}` | Currently selected camera |
| `selectedSpeakerAtom` | `MediaDeviceInfo \| {}` | Currently selected speaker |

Defined in [client-react/src/usePipecatClientMediaDevices.ts:16-21]().

### Initialization

Device atoms are initialized on mount via `initDevices()`:

1. Calls `client.getAllMics()`, `client.getAllCams()`, `client.getAllSpeakers()`
2. Calls `useAtomCallback()` to set available device atoms
3. Reads `client.selectedMic`, `client.selectedCam`, `client.selectedSpeaker`
4. Calls `useAtomCallback()` to set selected device atoms

Implementation in [client-react/src/usePipecatClientMediaDevices.ts:33-56]().

### Event-Driven Updates

Device atoms are updated by listening to client events using `useRTVIClientEvent()` and `useAtomCallback()`:

| Event | Action |
|-------|--------|
| `AvailableCamsUpdated` | Update `availableCamsAtom` |
| `AvailableMicsUpdated` | Update `availableMicsAtom` |
| `AvailableSpeakersUpdated` | Update `availableSpeakersAtom` |
| `CamUpdated` | Update `selectedCamAtom` |
| `MicUpdated` | Update `selectedMicAtom` |
| `SpeakerUpdated` | Update `selectedSpeakerAtom` |

Event handlers in [client-react/src/usePipecatClientMediaDevices.ts:58-105]().

### Imperative Updates

The `usePipecatClientMediaDevices()` hook provides imperative update functions that delegate to the client:

```typescript
{
  updateCam: (id: string) => void;    // calls client.updateCam(id)
  updateMic: (id: string) => void;    // calls client.updateMic(id)
  updateSpeaker: (id: string) => void; // calls client.updateSpeaker(id)
}
```

Implementation in [client-react/src/usePipecatClientMediaDevices.ts:107-124]().

**Sources**: [client-react/src/usePipecatClientMediaDevices.ts:1-138]()

## State Synchronization

State synchronization between the core client and React state follows an event-driven model:

```mermaid
sequenceDiagram
    participant User as "User Action"
    participant Hook as "Control Hook"
    participant Context as "React Context"
    participant Client as "PipecatClient"
    participant Transport as "Transport"
    participant Event as "RTVIEvent"
    
    Note over User,Event: Imperative Control Flow
    User->>Hook: "enableMic(true)"
    Hook->>Context: "setIsMicEnabled(true)"
    Note over Context: "Optimistic update"
    Hook->>Client: "client.enableMic(true)"
    Client->>Transport: "Update media stream"
    
    Note over User,Event: Event-Driven Synchronization
    Transport-->>Client: "Track state changed"
    Client->>Event: "emit(MicUpdated)"
    Event-->>Context: "useRTVIClientEvent handler"
    Context->>Context: "Re-sync if needed"
    
    Note over User,Event: Transport State Changes
    Transport-->>Client: "State: initialized"
    Client->>Event: "emit(TransportStateChanged)"
    Event-->>Context: "useRTVIClientEvent handler"
    Context->>Context: "setTransportState('initialized')"
    Context->>Client: "Read client.isCamEnabled"
    Context->>Client: "Read client.isMicEnabled"
    Context->>Context: "Update all media state"
```

### Synchronization Patterns

**Optimistic Updates**: For camera and microphone state, the React context is updated immediately when control functions are called, before the client completes the operation. This provides immediate UI feedback.

Implementation in [client-react/src/PipecatClientState.tsx:68-82]():
```typescript
const enableCam = useCallback((enabled: boolean) => {
  setIsCamEnabled(enabled);  // Optimistic update
  client?.enableCam?.(enabled);  // Delegate to client
}, [client]);
```

**Event-Driven Re-Sync**: When the transport reaches the `"initialized"` state, all media state is re-synchronized from the client to ensure consistency:

Implementation in [client-react/src/PipecatClientState.tsx:59-66]():
```typescript
useRTVIClientEvent(RTVIEvent.TransportStateChanged, (state) => {
  setTransportState(state);
  if (state === "initialized" && client) {
    setIsCamEnabled(client.isCamEnabled ?? false);
    setIsMicEnabled(client.isMicEnabled ?? false);
    setIsScreenShareEnabled(client.isSharingScreen ?? false);
  }
});
```

**Track-Based Updates**: Screen share state is updated by listening to track start/stop events rather than optimistic updates:

Implementation in [client-react/src/PipecatClientState.tsx:91-101]():
```typescript
useRTVIClientEvent(RTVIEvent.ScreenTrackStarted, (_track, participant) => {
  if (participant?.local) {
    setIsScreenShareEnabled(true);
  }
});

useRTVIClientEvent(RTVIEvent.ScreenTrackStopped, (_track, participant) => {
  if (participant?.local) {
    setIsScreenShareEnabled(false);
  }
});
```

**Sources**: [client-react/src/PipecatClientState.tsx:59-101]()

## Consuming State

State is consumed through specialized hooks that access the appropriate contexts:

### Control Hooks

These hooks provide both state and control functions:

| Hook | Context | Returns |
|------|---------|---------|
| `usePipecatClientCamControl` | `PipecatClientCamStateContext` | `{ enableCam, isCamEnabled }` |
| `usePipecatClientMicControl` | `PipecatClientMicStateContext` | `{ enableMic, isMicEnabled }` |

Implementations in [client-react/src/usePipecatClientCamControl.ts:13-14]() and [client-react/src/usePipecatClientMicControl.ts:14-15]().

### State-Only Hooks

These hooks provide read-only state:

| Hook | Context | Returns |
|------|---------|---------|
| `usePipecatClientTransportState` | `PipecatClientTransportStateContext` | `TransportState` |

Implementation in [client-react/src/usePipecatClientTransportState.ts:11-12]().

### Device Management Hook

The `usePipecatClientMediaDevices()` hook provides comprehensive device state and controls:

```typescript
{
  availableCams: MediaDeviceInfo[];
  availableMics: MediaDeviceInfo[];
  availableSpeakers: MediaDeviceInfo[];
  selectedCam: MediaDeviceInfo | {};
  selectedMic: MediaDeviceInfo | {};
  selectedSpeaker: MediaDeviceInfo | {};
  updateCam: (id: string) => void;
  updateMic: (id: string) => void;
  updateSpeaker: (id: string) => void;
}
```

Implementation in [client-react/src/usePipecatClientMediaDevices.ts:126-137]().

### Event Subscription Hook

The `useRTVIClientEvent()` hook allows components to subscribe to specific events:

```typescript
useRTVIClientEvent(RTVIEvent.BotReady, (botData) => {
  console.log('Bot is ready:', botData);
});
```

Implementation in [client-react/src/useRTVIClientEvent.ts:12-24]().

**Sources**: [client-react/src/usePipecatClientCamControl.ts:1-15](), [client-react/src/usePipecatClientMicControl.ts:1-16](), [client-react/src/usePipecatClientTransportState.ts:1-13](), [client-react/src/usePipecatClientMediaDevices.ts:126-137](), [client-react/src/useRTVIClientEvent.ts:12-24]()

## Complete State Flow

The following diagram shows the complete state management flow from user interaction to UI updates:

```mermaid
graph TB
    subgraph "User Layer"
        Component["React Component"]
        UserAction["User Action<br/>(button click)"]
    end
    
    subgraph "Hook Layer"
        ControlHook["usePipecatClientCamControl<br/>usePipecatClientMicControl"]
        DeviceHook["usePipecatClientMediaDevices"]
        EventHook["useRTVIClientEvent"]
    end
    
    subgraph "State Layer"
        ContextState["Context State<br/>useState<br/>setIsCamEnabled<br/>setIsMicEnabled<br/>setTransportState"]
        JotaiState["Jotai Atoms<br/>availableMicsAtom<br/>selectedCamAtom<br/>etc."]
    end
    
    subgraph "Event Layer"
        EventContext["RTVIEventContext<br/>on/off methods"]
        EventHandlers["Event Handler Map<br/>eventHandlersMap.current"]
    end
    
    subgraph "Client Layer"
        Client["PipecatClient<br/>enableMic()<br/>updateCam()<br/>getAllMics()"]
        ClientState["Client Internal State<br/>isMicEnabled<br/>selectedCam"]
    end
    
    subgraph "Transport Layer"
        Transport["Transport<br/>getUserMedia()<br/>Media Streams"]
    end
    
    UserAction -->|"triggers"| Component
    Component -->|"calls"| ControlHook
    Component -->|"reads"| DeviceHook
    Component -->|"subscribes via"| EventHook
    
    ControlHook -->|"updates"| ContextState
    ControlHook -->|"calls"| Client
    
    DeviceHook -->|"reads"| JotaiState
    DeviceHook -->|"calls"| Client
    
    EventHook -->|"registers with"| EventContext
    EventContext -->|"manages"| EventHandlers
    
    Client -->|"delegates to"| Transport
    Client -->|"emits events"| EventHandlers
    
    Transport -.->|"triggers"| ClientState
    
    EventHandlers -.->|"notifies"| ContextState
    EventHandlers -.->|"updates via useAtomCallback"| JotaiState
    
    ContextState -.->|"re-renders"| Component
    JotaiState -.->|"re-renders"| Component
    
    ClientState -.->|"read during sync"| ContextState
```

**Key State Flow Characteristics:**

1. **Dual Update Paths**: State can be updated both imperatively (user calls control function) and reactively (events from client)

2. **Two State Systems**: Simple boolean/enum state uses React Context with `useState`, while complex device lists use Jotai atoms

3. **Optimistic Updates**: UI updates immediately for camera/mic controls, then events confirm the change

4. **Centralized Events**: All events flow through a single `EventHandlers` map managed by `PipecatClientProvider`

5. **Automatic Sync**: Transport state transitions trigger re-synchronization of all media state from the client

**Sources**: [client-react/src/PipecatClientProvider.tsx:49-96](), [client-react/src/PipecatClientState.tsx:49-120](), [client-react/src/usePipecatClientMediaDevices.ts:23-137](), [client-react/src/useRTVIClientEvent.ts:12-24]()

---

# Page: Media Components

# Media Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/rtvi/errors.ts](client-js/rtvi/errors.ts)
- [client-js/rtvi/events.ts](client-js/rtvi/events.ts)
- [client-react/README.md](client-react/README.md)
- [client-react/src/PipecatClientAudio.tsx](client-react/src/PipecatClientAudio.tsx)
- [client-react/src/PipecatClientCamToggle.tsx](client-react/src/PipecatClientCamToggle.tsx)
- [client-react/src/PipecatClientMicToggle.tsx](client-react/src/PipecatClientMicToggle.tsx)
- [client-react/src/index.ts](client-react/src/index.ts)

</details>



## Introduction

This document covers the media rendering components available in the `@pipecat-ai/client-react` package. These components provide React interfaces for displaying and visualizing audio and video streams in applications built with the Pipecat SDK. The components work with the `PipecatClient` from the `@pipecat-ai/client-js` package to handle media playback and visualization.

For information about media device control components like microphone and camera toggles, see [Control Components](3.4).

## Component Overview

The Pipecat React library provides three media rendering components:

| Component | Purpose | Track Type |
|-----------|---------|------------|
| `PipecatClientAudio` | Plays bot audio output | Bot audio track |
| `PipecatClientVideo` | Displays video from local user or bot | Video or screen video tracks |
| `VoiceVisualizer` | Visualizes audio levels on a canvas | Audio tracks (local or bot) |

These components rely on the `usePipecatClientMediaTrack` hook to access the underlying `MediaStreamTrack` objects managed by the `PipecatClient`.

**Media Components Architecture**

```mermaid
graph TB
    subgraph "Media Components"
        Audio["PipecatClientAudio"]
        Video["PipecatClientVideo"]
        Visualizer["VoiceVisualizer"]
    end
    
    subgraph "Hooks"
        useTrack["usePipecatClientMediaTrack"]
        useEvent["useRTVIClientEvent"]
    end
    
    subgraph "Core Client"
        Client["PipecatClient"]
        Provider["PipecatClientProvider"]
    end
    
    Audio -->|"uses"| useTrack
    Audio -->|"uses"| useEvent
    Video -->|"uses"| useTrack
    Visualizer -->|"uses"| useTrack
    useTrack -->|"accesses tracks"| Client
    useEvent -->|"subscribes to events"| Client
    Provider -->|"provides context"| Client
```

Sources: [client-react/src/index.ts:1-40](), [client-react/README.md:45-159]()

## PipecatClientAudio Component

The `PipecatClientAudio` component creates an `<audio>` element for playing the bot's audio output. It is a zero-configuration component that automatically handles audio playback.

### Props

This component accepts no props. It automatically manages the bot's audio track.

### Implementation Details

The `PipecatClientAudio` component implementation:

1. Uses `usePipecatClientMediaTrack("audio", "bot")` to retrieve the bot's audio track
2. Creates a `MediaStream` containing the audio track and sets it as the `srcObject` of an audio element
3. Listens for `RTVIEvent.SpeakerUpdated` events to dynamically update the audio output device using `setSinkId()`
4. Enables `autoPlay` to start audio automatically when the track becomes available

The component checks for duplicate track IDs before updating the `srcObject` to prevent unnecessary re-renders.

**PipecatClientAudio Track Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Audio as "PipecatClientAudio"
    participant Hook as "usePipecatClientMediaTrack"
    participant Client as "PipecatClient"
    participant Element as "HTMLAudioElement"

    App->>Audio: Render component
    Audio->>Hook: Get track("audio", "bot")
    Hook->>Client: Access bot audio track
    Client-->>Hook: Return MediaStreamTrack
    Hook-->>Audio: Return botAudioTrack
    Audio->>Audio: Create MediaStream([botAudioTrack])
    Audio->>Element: Set srcObject
    Element-->>Element: Auto-play audio
    
    Note over Audio,Element: On speaker change
    Client-->>Audio: RTVIEvent.SpeakerUpdated
    Audio->>Element: setSinkId(deviceId)
```

Sources: [client-react/src/PipecatClientAudio.tsx:1-44]()

### Usage Example

```jsx
import { PipecatClientAudio } from "@pipecat-ai/client-react";

// Simply include this component anywhere in your app
// that's wrapped in a PipecatClientProvider
<PipecatClientAudio />
```

Sources: [client-react/README.md:62-71]()

## PipecatClientVideo Component

The `PipecatClientVideo` component renders a `<video>` element that displays video from either the local user or the bot. It supports both regular camera video and screen share video tracks.

### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `participant` | `"local"` \| `"bot"` | required | Specifies which participant's video to display |
| `fit` | `"contain"` \| `"cover"` | `"contain"` | Defines how the video should fit within the element bounds |
| `mirror` | `boolean` | optional | Forces the video to be horizontally mirrored |
| `onResize` | `(dimensions: object) => void` | optional | Callback triggered when video dimensions change, returns `{width, height, aspectRatio}` |

The component also accepts all standard HTML video element attributes.

**PipecatClientVideo Implementation Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Video as "PipecatClientVideo"
    participant Hook as "usePipecatClientMediaTrack"
    participant Client as "PipecatClient"
    participant Element as "HTMLVideoElement"

    App->>Video: Render with props
    Video->>Hook: Get track("video", participant)
    Hook->>Client: Access video track
    Client-->>Hook: Return MediaStreamTrack
    Hook-->>Video: Return track
    Video->>Video: Create MediaStream([track])
    Video->>Element: Set srcObject
    Element-->>Element: Auto-play video
    Video->>App: onResize({width, height, aspectRatio})
```

Sources: [client-react/README.md:73-93]()

### Usage Example

```jsx
import { PipecatClientVideo } from "@pipecat-ai/client-react";

// Display local video with mirroring
<PipecatClientVideo
  participant="local"
  fit="cover"
  mirror
  onResize={({ aspectRatio, height, width }) => {
    console.log("Video dimensions changed:", { aspectRatio, height, width });
  }}
/>

// Display bot video
<PipecatClientVideo
  participant="bot"
  fit="contain"
/>
```

Sources: [client-react/README.md:85-93]()

## VoiceVisualizer Component

The `VoiceVisualizer` component renders a visual representation of audio input levels on a `<canvas>` element. The visualization consists of animated vertical bars that respond to audio amplitude.

### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `participantType` | `string` | required | The participant type to visualize audio for (`"local"` or `"bot"`) |
| `backgroundColor` | `string` | `"transparent"` | The background color of the canvas |
| `barColor` | `string` | `"black"` | The color of the audio level bars |
| `barCount` | `number` | `5` | The number of bars to render |
| `barGap` | `number` | `12` | The gap between bars in pixels |
| `barLineCap` | `"round"` \| `"square"` | `"round"` | The line cap style for each bar |
| `barOrigin` | `"bottom"` \| `"center"` \| `"top"` | `"center"` | The origin from where bars grow to full height |
| `barWidth` | `number` | `30` | The width of each bar in pixels |
| `barMaxHeight` | `number` | `120` | The maximum height of bars at full volume in pixels |

### Implementation Details

The `VoiceVisualizer` component:

1. Uses `usePipecatClientMediaTrack("audio", participantType)` to access the audio track
2. Analyzes the audio data using the Web Audio API
3. Draws vertical bars on a canvas that animate based on audio amplitude
4. Updates the visualization in real-time using `requestAnimationFrame`

**VoiceVisualizer Audio Analysis Flow**

```mermaid
graph LR
    Track["MediaStreamTrack"] --> AudioContext["AudioContext"]
    AudioContext --> MediaStream["MediaStreamSource"]
    MediaStream --> Analyser["AnalyserNode"]
    Analyser --> FreqData["Frequency Data"]
    FreqData --> Canvas["Canvas Rendering"]
    Canvas --> Bars["Animated Bars"]
```

Sources: [client-react/README.md:133-159]()

### Usage Example

```jsx
import { VoiceVisualizer } from "@pipecat-ai/client-react";

// Minimal usage
<VoiceVisualizer participantType="local" />

// Customized visualization
<VoiceVisualizer
  participantType="local"
  backgroundColor="white"
  barColor="black"
  barGap={1}
  barWidth={4}
  barMaxHeight={24}
  barCount={10}
  barOrigin="bottom"
/>
```

Sources: [client-react/README.md:150-159]()

## Media Track Management

The `usePipecatClientMediaTrack` hook is central to all media components, providing access to the `MediaStreamTrack` objects managed by the `PipecatClient`. The hook accepts two parameters:

- `trackType`: `"audio"` | `"video"` | `"screenAudio"` | `"screenVideo"`
- `participantType`: `"bot"` | `"local"`

The hook internally listens to `RTVIEvent.TrackStarted` and `RTVIEvent.ScreenTrackStarted` events to update track references when media streams change.

**usePipecatClientMediaTrack Hook Parameters**

```mermaid
graph TB
    Hook["usePipecatClientMediaTrack(trackType, participantType)"]
    
    subgraph "Track Types"
        Audio["audio"]
        Video["video"]
        ScreenAudio["screenAudio"]
        ScreenVideo["screenVideo"]
    end
    
    subgraph "Participant Types"
        Local["local"]
        Bot["bot"]
    end
    
    subgraph "Returned Tracks"
        LocalAudio["Local Audio Track"]
        LocalVideo["Local Video Track"]
        LocalScreenA["Local Screen Audio"]
        LocalScreenV["Local Screen Video"]
        BotAudio["Bot Audio Track"]
        BotVideo["Bot Video Track"]
    end
    
    Audio --> Hook
    Video --> Hook
    ScreenAudio --> Hook
    ScreenVideo --> Hook
    Local --> Hook
    Bot --> Hook
    
    Hook --> LocalAudio
    Hook --> LocalVideo
    Hook --> LocalScreenA
    Hook --> LocalScreenV
    Hook --> BotAudio
    Hook --> BotVideo
```

Sources: [client-react/README.md:270-286]()

## Media Flow Architecture

The following diagram illustrates the complete media flow through the Pipecat system, from transport layer to React components:

**Complete Media Flow**

```mermaid
graph TB
    subgraph "React Application"
        App["Application Code"]
        Provider["PipecatClientProvider"]
        AudioComp["PipecatClientAudio"]
        VideoComp["PipecatClientVideo"]
        Visualizer["VoiceVisualizer"]
    end
    
    subgraph "React Hooks"
        MediaTrack["usePipecatClientMediaTrack"]
        EventHook["useRTVIClientEvent"]
    end
    
    subgraph "Core Client (client-js)"
        Client["PipecatClient"]
        Events["RTVIEvent"]
        Tracks["MediaStreamTrack Storage"]
    end
    
    subgraph "Transport Layer"
        Transport["Transport Implementation<br/>(e.g., DailyTransport)"]
        BrowserAPI["Browser Media APIs"]
    end
    
    App -->|"renders"| Provider
    App -->|"renders"| AudioComp
    App -->|"renders"| VideoComp
    App -->|"renders"| Visualizer
    
    AudioComp -->|"uses"| MediaTrack
    AudioComp -->|"uses"| EventHook
    VideoComp -->|"uses"| MediaTrack
    Visualizer -->|"uses"| MediaTrack
    
    Provider -->|"provides context"| Client
    MediaTrack -->|"accesses"| Tracks
    EventHook -->|"subscribes to"| Events
    
    Client -->|"manages"| Tracks
    Client -->|"emits"| Events
    Client -->|"delegates to"| Transport
    
    Transport -->|"calls"| BrowserAPI
    BrowserAPI -->|"provides"| Tracks
```

Sources: [client-react/src/PipecatClientAudio.tsx:1-44](), [client-react/src/index.ts:1-40](), [README.md:17-24]()

## Best Practices

### Video Display

1. **Local Video Mirroring**: It's generally recommended to set `mirror={true}` for the local participant's video to provide a more natural self-view experience (similar to a mirror).

2. **Aspect Ratio Management**: Use the `onResize` callback to adapt your UI to the actual dimensions of the video, especially when designing responsive layouts.

3. **Fit Mode Selection**: 
   - Use `fit="contain"` when showing the entire video is important
   - Use `fit="cover"` when filling the container is more important than showing the entire video

### Audio Handling

1. **Single Audio Component**: In most cases, you only need a single `RTVIClientAudio` component in your application to handle the bot's audio output.

2. **Auto-play Limitations**: Be aware that some browsers restrict auto-playing of audio. The component attempts to handle this by enabling controls if auto-play fails.

## Troubleshooting

### Common Issues

1. **Video not displaying**:
   - Check that camera permissions have been granted
   - Verify that `enableCam` is set to `true` in the RTVIClient configuration
   - Ensure the video track is available by logging the result of `useRTVIClientMediaTrack`

2. **Audio not playing**:
   - Check that audio auto-play is allowed in the browser
   - Verify that the bot's audio track is available
   - Consider adding a user interaction before playing audio to satisfy browser auto-play policies

3. **Poor video performance**:
   - Reduce the size of the video element
   - Consider only rendering video components when necessary

## Related Pages

- For information about the RTVIClientProvider, see [Client Provider](#3.1)
- For information about camera and microphone control components, see [Control Components](#3.3)
- For information about React hooks for client integration, see [Hooks](#3.4)

---

# Page: Control Components

# Control Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/rtvi/errors.ts](client-js/rtvi/errors.ts)
- [client-js/rtvi/events.ts](client-js/rtvi/events.ts)
- [client-react/README.md](client-react/README.md)
- [client-react/src/PipecatClientAudio.tsx](client-react/src/PipecatClientAudio.tsx)
- [client-react/src/PipecatClientCamToggle.tsx](client-react/src/PipecatClientCamToggle.tsx)
- [client-react/src/PipecatClientMicToggle.tsx](client-react/src/PipecatClientMicToggle.tsx)
- [client-react/src/index.ts](client-react/src/index.ts)

</details>



The Control Components in the `@pipecat-ai/client-react` package provide headless UI controls for managing media devices (microphone and camera) in Pipecat applications. These components handle the underlying device control logic while allowing for complete UI customization through render props.

For information about components that handle media rendering, see [Media Components](#3.2).

## Architecture Overview

Control Components act as an intermediary layer between your React application and the RTVIClient instance, providing a React-friendly way to toggle media devices on and off.

```mermaid
graph TD
    A["React Application"] --> P["RTVIClientProvider"]
    A --> C1["RTVIClientMicToggle"]
    A --> C2["RTVIClientCamToggle"]
    
    C1 --> H1["useRTVIClientMicControl"]
    C2 --> H2["useRTVIClientCamControl"]
    
    H1 --> UC["useRTVIClient"]
    H2 --> UC
    
    UC --> R["RTVIClient"]
    P --> R
    
    R --> M1["client.enableMic()"]
    R --> M2["client.enableCam()"]
```

Sources: [client-react/src/RTVIClientMicToggle.tsx](), [client-react/src/RTVIClientCamToggle.tsx](), [client-react/src/useRTVIClientMicControl.ts](), [client-react/src/useRTVIClientCamControl.ts]()

## Component Structure

The control components system consists of two main components and their associated hooks:

```mermaid
classDiagram
    class RTVIClientMicToggle {
        +onMicEnabledChanged(boolean): void
        +disabled: boolean
        +children(props): ReactNode
    }
    
    class RTVIClientCamToggle {
        +onCamEnabledChanged(boolean): void
        +disabled: boolean
        +children(props): ReactNode
    }
    
    class useRTVIClientMicControl {
        +isMicEnabled: boolean
        +enableMic(boolean): void
    }
    
    class useRTVIClientCamControl {
        +isCamEnabled: boolean
        +enableCam(boolean): void
    }
    
    RTVIClientMicToggle --> useRTVIClientMicControl: uses
    RTVIClientCamToggle --> useRTVIClientCamControl: uses
```

Sources: [client-react/src/index.ts:1-35]()

## RTVIClientMicToggle Component

The `RTVIClientMicToggle` component provides a headless control for toggling the microphone state. It uses the `useRTVIClientMicControl` hook internally to manage microphone state.

### Props

| Prop | Type | Required | Description |
|------|------|----------|-------------|
| `onMicEnabledChanged` | `(enabled: boolean) => void` | No | Callback fired when microphone state changes |
| `disabled` | `boolean` | No | When true, disables the mic toggle functionality (default: `false`) |
| `children` | Render function | Yes | Render prop that provides state and handlers |

The `children` render prop receives the following parameters:

```typescript
{
  disabled?: boolean;
  isMicEnabled: boolean;
  onClick: () => void;
}
```

### Implementation Details

The component manages microphone state through the `useRTVIClientMicControl` hook and provides a toggle function that:

1. Checks if the component is disabled
2. Toggles the microphone state
3. Calls the optional callback with the new state

Sources: [client-react/src/RTVIClientMicToggle.tsx:1-57]()

## RTVIClientCamToggle Component

The `RTVIClientCamToggle` component provides a headless control for toggling the camera state, using the `useRTVIClientCamControl` hook internally.

### Props

| Prop | Type | Required | Description |
|------|------|----------|-------------|
| `onCamEnabledChanged` | `(enabled: boolean) => void` | No | Callback fired when camera state changes |
| `disabled` | `boolean` | No | When true, disables the camera toggle functionality (default: `false`) |
| `children` | Render function | Yes | Render prop that provides state and handlers |

The `children` render prop receives the following parameters:

```typescript
{
  disabled?: boolean;
  isCamEnabled: boolean;
  onClick: () => void;
}
```

### Implementation Details

Similar to the microphone toggle, this component:
1. Uses the `useRTVIClientCamControl` hook to access camera state
2. Provides a toggle function that checks if disabled before changing state
3. Uses a render prop pattern to allow UI customization

Sources: [client-react/src/RTVIClientCamToggle.tsx:1-57]()

## Related Hooks

The Control Components leverage two hooks that can also be used independently in your applications.

### useRTVIClientMicControl

This hook provides access to the microphone state and control functions:

```typescript
const { isMicEnabled, enableMic } = useRTVIClientMicControl();
```

- `isMicEnabled`: Boolean indicating if the microphone is currently enabled
- `enableMic(enabled: boolean)`: Function to enable or disable the microphone

The hook syncs with the RTVIClient instance to maintain accurate state, as shown in the implementation:

```typescript
useEffect(() => {
  if (!client) return;
  setIsMicEnabled(client.isMicEnabled);
}, [client]);
```

Sources: [client-react/src/useRTVIClientMicControl.ts:1-34]()

### useRTVIClientCamControl

This hook provides access to the camera state and control functions:

```typescript
const { isCamEnabled, enableCam } = useRTVIClientCamControl();
```

- `isCamEnabled`: Boolean indicating if the camera is currently enabled
- `enableCam(enabled: boolean)`: Function to enable or disable the camera

Like the microphone hook, this hook syncs with the RTVIClient instance to maintain consistent state.

Sources: [client-react/src/useRTVIClientCamControl.ts:1-34]()

## Usage Examples

### Basic Implementation

Here's an example of how to implement both control components with custom UI:

```jsx
import { 
  RTVIClientMicToggle, 
  RTVIClientCamToggle 
} from '@pipecat-ai/client-react';

const MediaControls = () => {
  return (
    <div className="controls">
      <RTVIClientMicToggle>
        {({ isMicEnabled, onClick }) => (
          <button onClick={onClick}>
            {isMicEnabled ? "Mute" : "Unmute"}
          </button>
        )}
      </RTVIClientMicToggle>
      
      <RTVIClientCamToggle>
        {({ isCamEnabled, onClick }) => (
          <button onClick={onClick}>
            {isCamEnabled ? "Camera Off" : "Camera On"}
          </button>
        )}
      </RTVIClientCamToggle>
    </div>
  );
};
```

### With Disabled State and Callbacks

```jsx
import { 
  RTVIClientMicToggle, 
  RTVIClientCamToggle 
} from '@pipecat-ai/client-react';

const AdvancedControls = ({ isLoading }) => {
  return (
    <div className="controls">
      <RTVIClientMicToggle 
        disabled={isLoading}
        onMicEnabledChanged={(enabled) => console.log(`Mic: ${enabled}`)}
      >
        {({ isMicEnabled, onClick, disabled }) => (
          <button 
            onClick={onClick}
            disabled={disabled}
          >
            {isMicEnabled ? "Mute" : "Unmute"} {disabled ? "(Disabled)" : ""}
          </button>
        )}
      </RTVIClientMicToggle>
      
      <RTVIClientCamToggle 
        disabled={isLoading}
        onCamEnabledChanged={(enabled) => console.log(`Camera: ${enabled}`)}
      >
        {({ isCamEnabled, onClick, disabled }) => (
          <button 
            onClick={onClick}
            disabled={disabled}
          >
            {isCamEnabled ? "Camera Off" : "Camera On"} {disabled ? "(Disabled)" : ""}
          </button>
        )}
      </RTVIClientCamToggle>
    </div>
  );
};
```

### Using the Hooks Directly

For more advanced use cases, you can use the hooks directly:

```jsx
import { 
  useRTVIClientMicControl, 
  useRTVIClientCamControl 
} from '@pipecat-ai/client-react';

const CustomMediaControls = () => {
  const { isMicEnabled, enableMic } = useRTVIClientMicControl();
  const { isCamEnabled, enableCam } = useRTVIClientCamControl();
  
  // Toggle both devices simultaneously
  const toggleBoth = () => {
    const newState = !isMicEnabled && !isCamEnabled;
    enableMic(newState);
    enableCam(newState);
  };
  
  return (
    <div>
      <button onClick={() => enableMic(!isMicEnabled)}>
        Toggle Mic: {isMicEnabled ? 'On' : 'Off'}
      </button>
      
      <button onClick={() => enableCam(!isCamEnabled)}>
        Toggle Camera: {isCamEnabled ? 'On' : 'Off'}
      </button>
      
      <button onClick={toggleBoth}>
        Toggle Both
      </button>
    </div>
  );
};
```

## Best Practices

1. **Use the render prop pattern**: The control components are designed to be UI-agnostic. Define your own UI while leveraging the components' logic.

2. **Handle disabled states**: Always account for the `disabled` prop in your UI to provide visual feedback to users when controls are unavailable.

3. **Provide user feedback**: Use the `onMicEnabledChanged` and `onCamEnabledChanged` callbacks to provide feedback when device states change.

4. **Consider accessibility**: Ensure your custom UI elements have appropriate ARIA labels for accessibility.

5. **Error handling**: Implement error handling for cases where device access might be denied by the browser or user.

Sources: [client-react/src/RTVIClientMicToggle.tsx](), [client-react/src/RTVIClientCamToggle.tsx]()

---

# Page: Hooks

# Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-react/README.md](client-react/README.md)
- [client-react/src/PipecatClientProvider.tsx](client-react/src/PipecatClientProvider.tsx)
- [client-react/src/PipecatClientState.tsx](client-react/src/PipecatClientState.tsx)
- [client-react/src/index.ts](client-react/src/index.ts)
- [client-react/src/usePipecatClientCamControl.ts](client-react/src/usePipecatClientCamControl.ts)
- [client-react/src/usePipecatClientMediaDevices.ts](client-react/src/usePipecatClientMediaDevices.ts)
- [client-react/src/usePipecatClientMicControl.ts](client-react/src/usePipecatClientMicControl.ts)
- [client-react/src/usePipecatClientTransportState.ts](client-react/src/usePipecatClientTransportState.ts)

</details>



React hooks in the `@pipecat-ai/client-react` package provide a consistent way to interact with the RTVIClient from React components. These hooks handle state management, media control, device selection, and event handling while maintaining proper React lifecycle patterns.

For information about React components that use these hooks, see [React Components](#3).

## Overview

The hooks in `@pipecat-ai/client-react` follow a hierarchical structure where most hooks depend on the core `useRTVIClient` hook, which provides access to the RTVIClient instance.

### Hook Hierarchy

```mermaid
graph TD
    useClient["useRTVIClient"]
    useEvent["useRTVIClientEvent"]
    useMediaTrack["useRTVIClientMediaTrack"]
    useMediaDevices["useRTVIClientMediaDevices"]
    useMicControl["useRTVIClientMicControl"]
    useCamControl["useRTVIClientCamControl"]
    useTransportState["useRTVIClientTransportState"]
    
    useClient --> Client["RTVIClient Instance"]
    
    useEvent --> useClient
    useMediaTrack --> useClient
    useMediaTrack --> useEvent
    useMediaDevices --> useClient
    useMicControl --> useClient
    useCamControl --> useClient
    useTransportState --> useClient
```

Sources: [client-react/src/index.ts:12-18]()

## Core Hooks

### useRTVIClient

This foundational hook provides access to the RTVIClient instance that was passed to the RTVIClientProvider.

**Return Value:**
- `RTVIClient | null` - The RTVIClient instance or null if not available

**Example:**
```jsx
import { useRTVIClient } from "@pipecat-ai/client-react";

function ConnectButton() {
  const client = useRTVIClient();
  return <button onClick={() => client.connect()}>Connect</button>;
}
```

### useRTVIClientEvent

Provides a way to subscribe to RTVIClient events within React components. The hook automatically handles subscription cleanup when the component unmounts.

**Parameters:**
- `event: RTVIEvent` - The event to subscribe to
- `handler: Function` - The callback function to execute when the event occurs

**Example:**
```jsx
import { useCallback } from "react";
import { RTVIEvent } from "@pipecat-ai/client-js";
import { useRTVIClientEvent } from "@pipecat-ai/client-react";

function ConnectionMonitor() {
  useRTVIClientEvent(
    RTVIEvent.TransportStateChanged,
    useCallback((state) => {
      console.log("Transport state changed to:", state);
    }, [])
  );
  return <div>Monitoring connection...</div>;
}
```

## Media Control Hooks

### useRTVIClientMediaTrack

Provides access to media tracks (audio/video) for both the local user and the bot. Uses Jotai atoms internally for state management.

**Parameters:**
- `trackType: "audio" | "video" | "screenAudio" | "screenVideo"` - The type of track to access
- `participantType: "local" | "bot"` - The participant whose track to access

**Return Value:**
- `MediaStreamTrack | null` - The requested media track or null if not available

**Implementation Details:**
The hook:
1. Registers track event listeners with useRTVIClientEvent
2. Updates track state when tracks change
3. Maintains separate atom states for different track types

**Example:**
```jsx
import { useRTVIClientMediaTrack } from "@pipecat-ai/client-react";

function AudioAnalyzer() {
  const localAudioTrack = useRTVIClientMediaTrack("audio", "local");
  // Use track for audio analysis
}
```

Sources: [client-react/src/useRTVIClientMediaTrack.ts:45-110]()

### useRTVIClientMediaDevices

Manages available media devices and provides functions to select specific devices.

**Return Value:**
- `availableCams: MediaDeviceInfo[]` - List of available cameras
- `availableMics: MediaDeviceInfo[]` - List of available microphones
- `selectedCam: MediaDeviceInfo | null` - Currently selected camera
- `selectedMic: MediaDeviceInfo | null` - Currently selected microphone
- `updateCam: (deviceId: string) => void` - Function to change the selected camera
- `updateMic: (deviceId: string) => void` - Function to change the selected microphone

**Example:**
```jsx
import { useRTVIClientMediaDevices } from "@pipecat-ai/client-react";

function DeviceSelector() {
  const {
    availableCams,
    availableMics,
    selectedCam,
    selectedMic,
    updateCam,
    updateMic,
  } = useRTVIClientMediaDevices();

  return (
    <>
      <select 
        value={selectedMic?.deviceId} 
        onChange={(e) => updateMic(e.target.value)}
      >
        {availableMics.map(mic => (
          <option key={mic.deviceId} value={mic.deviceId}>
            {mic.label}
          </option>
        ))}
      </select>
    </>
  );
}
```

### useRTVIClientMicControl

Provides functions and state for controlling the microphone.

**Return Value:**
- `isMicEnabled: boolean` - Whether the microphone is currently enabled
- `enableMic: (enabled: boolean) => void` - Function to enable/disable the microphone

**Implementation Details:**
The hook:
1. Gets the initial mic state from the client
2. Maintains a local state that mirrors the client state
3. Provides a function that updates both local state and client state

**Example:**
```jsx
import { useRTVIClientMicControl } from "@pipecat-ai/client-react";

function MuteButton() {
  const { isMicEnabled, enableMic } = useRTVIClientMicControl();
  return (
    <button onClick={() => enableMic(!isMicEnabled)}>
      {isMicEnabled ? "Mute" : "Unmute"}
    </button>
  );
}
```

Sources: [client-react/src/useRTVIClientMicControl.ts:8-33]()

### useRTVIClientCamControl

Provides functions and state for controlling the camera.

**Return Value:**
- `isCamEnabled: boolean` - Whether the camera is currently enabled
- `enableCam: (enabled: boolean) => void` - Function to enable/disable the camera

**Implementation Details:**
Similar to the mic control hook, this hook manages camera state and provides a toggle function.

**Example:**
```jsx
import { useRTVIClientCamControl } from "@pipecat-ai/client-react";

function CameraToggle() {
  const { isCamEnabled, enableCam } = useRTVIClientCamControl();
  return (
    <button onClick={() => enableCam(!isCamEnabled)}>
      {isCamEnabled ? "Disable Camera" : "Enable Camera"}
    </button>
  );
}
```

Sources: [client-react/src/useRTVIClientCamControl.ts:8-33]()

### useRTVIClientTransportState

Returns the current transport state.

**Return Value:**
- `TransportState` - The current state of the transport

**Example:**
```jsx
import { useRTVIClientTransportState } from "@pipecat-ai/client-react";

function ConnectionStatus() {
  const transportState = useRTVIClientTransportState();
  return <div>Status: {transportState}</div>;
}
```

## Integration with Components

The React components in the library are built using these hooks, creating a cohesive architecture:

```mermaid
graph TD
    Provider["RTVIClientProvider"]
    
    Video["RTVIClientVideo"]
    Audio["RTVIClientAudio"]
    MicToggle["RTVIClientMicToggle"]
    CamToggle["RTVIClientCamToggle"]
    
    useClient["useRTVIClient"]
    useTrack["useRTVIClientMediaTrack"]
    useMicControl["useRTVIClientMicControl"]
    useCamControl["useRTVIClientCamControl"]
    
    Provider --> useClient
    
    Video --> useTrack
    Audio --> useTrack
    MicToggle --> useMicControl
    CamToggle --> useCamControl
```

Sources: [client-react/src/RTVIClientVideo.tsx:43-196](), [client-react/src/RTVIClientMicToggle.tsx:31-57](), [client-react/src/RTVIClientCamToggle.tsx:31-57]()

## Data Flow

The hook system creates a unidirectional data flow between components and the RTVIClient:

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Hook as "React Hook"
    participant Client as "RTVIClient"
    participant Transport as "Transport"
    participant Server as "Pipecat Server"
    
    Component->>Hook: Use hook (e.g., useRTVIClientMicControl)
    Hook->>Client: Get initial state
    Client-->>Hook: Return state
    Hook-->>Component: Return state and control functions
    
    Component->>Hook: Call control function (e.g., enableMic(true))
    Hook->>Client: Call client method (enableMic)
    Client->>Transport: Update media tracks
    Transport->>Server: Send media configuration
    
    Server-->>Transport: Acknowledge changes
    Transport-->>Client: State updated
    Client-->>Hook: State change event
    Hook-->>Component: Re-render with new state
```

Sources: [client-react/src/useRTVIClientMicControl.ts:8-33](), [client-react/src/useRTVIClientCamControl.ts:8-33]()

## Hook Reference Table

| Hook | Purpose | Return Value |
|------|---------|--------------|
| `useRTVIClient` | Access the RTVIClient instance | `RTVIClient \| null` |
| `useRTVIClientEvent` | Subscribe to client events | (void) |
| `useRTVIClientMediaTrack` | Access media tracks | `MediaStreamTrack \| null` |
| `useRTVIClientMediaDevices` | Manage media devices | Device lists and update functions |
| `useRTVIClientMicControl` | Control microphone state | Mic state and control function |
| `useRTVIClientCamControl` | Control camera state | Camera state and control function |
| `useRTVIClientTransportState` | Access transport state | `TransportState` |

Sources: [client-react/src/index.ts:12-18]()

## Best Practices

When using these hooks, follow these best practices:

1. **Provider Setup**: Always use `RTVIClientProvider` at the top level of your application
2. **Event Handlers**: Use `useCallback` with event handlers to prevent unnecessary re-renders
3. **Null Checking**: Handle cases where the client might not be initialized yet
4. **Custom Hooks**: Combine hooks to create custom behavior when needed

**Example of a custom composite hook:**

```jsx
import { useRTVIClientMicControl, useRTVIClientCamControl } from "@pipecat-ai/client-react";

function useMediaControls() {
  const { isMicEnabled, enableMic } = useRTVIClientMicControl();
  const { isCamEnabled, enableCam } = useRTVIClientCamControl();
  
  const toggleAll = useCallback((enabled) => {
    enableMic(enabled);
    enableCam(enabled);
  }, [enableMic, enableCam]);
  
  return {
    isMicEnabled,
    isCamEnabled,
    enableMic,
    enableCam,
    toggleAll
  };
}
```

Sources: [client-react/src/useRTVIClientMicControl.ts:8-33](), [client-react/src/useRTVIClientCamControl.ts:8-33]()

---

# Page: Usage Guides

# Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/README.md](client-react/README.md)

</details>



This page provides practical guides for using the Pipecat Client Web libraries to build applications that interact with Pipecat's real-time AI services. These guides cover basic setup, configuration, authentication, and common usage patterns to help you effectively integrate Pipecat into your web applications. For detailed API reference information, see [Core JavaScript Client](#2) and [React Components](#3).

## Client Setup Flow

```mermaid
flowchart TD
    A["Install Packages"] --> B["Create Transport"]
    B --> C["Initialize RTVIClient"]
    C --> D["Configure Client"]
    D --> E["Setup Event Handlers"]
    E --> F["Connect to Service"]
    F --> G["Interact with Bot"]
    
    style A stroke-width:2px
    style G stroke-width:2px
```

Sources: [README.md:56-76](), [client-js/README.md:17-105]()

## Getting Started

### Installation

To use Pipecat Client Web, you need to install the necessary packages:

```bash
# Install core JavaScript client
npm install @pipecat-ai/client-js

# For React applications
npm install @pipecat-ai/client-react

# Install a transport implementation
npm install @pipecat-ai/daily-transport  # Example transport
```

The Pipecat Client Web system requires three main components:

1. **Core JS Client**: Provides the foundation for connecting to Pipecat services
2. **React Components** (optional): Simplifies integration in React applications
3. **Transport Implementation**: Handles the underlying media connections

Sources: [README.md:56-76](), [client-react/README.md:8-12](), [client-js/README.md:8-14]()

### Basic Client Setup

The standard setup involves creating an `RTVIClient` instance with appropriate configuration:

```javascript
import { RTVIClient } from "@pipecat-ai/client-js";
import { DailyTransport } from "@pipecat-ai/daily-transport";

// Create transport instance
const dailyTransport = new DailyTransport();

// Initialize client with configuration
const rtviClient = new RTVIClient({
  transport: dailyTransport,
  params: {
    baseUrl: "https://your-server-endpoint",
    services: {
      llm: "together",
      tts: "cartesia"
    }
  },
  enableMic: true,
  enableCam: false,
  timeout: 15000
});

// Connect to the service
try {
  await rtviClient.connect();
  console.log("Connected successfully");
} catch (error) {
  console.error("Connection failed:", error);
}
```

Sources: [README.md:83-158](), [client-js/README.md:20-91]()

### React Integration

For React applications, use the provided components and hooks:

```jsx
import { RTVIClient } from "@pipecat-ai/client-js";
import { RTVIClientProvider, RTVIClientAudio, useRTVIClient } from "@pipecat-ai/client-react";

// Create client instance
const client = new RTVIClient({
  /* configuration */
});

// App component
function App() {
  return (
    <RTVIClientProvider client={client}>
      <ConversationControls />
      <RTVIClientAudio /> {/* Handles bot audio automatically */}
    </RTVIClientProvider>
  );
}

// Component using the client
function ConversationControls() {
  const client = useRTVIClient();
  
  const handleStart = async () => {
    try {
      await client.connect();
    } catch (error) {
      console.error("Failed to connect:", error);
    }
  };
  
  return (
    <button onClick={handleStart}>Start Conversation</button>
  );
}
```

Sources: [client-react/README.md:14-44]()

## Authentication and Connection

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant Client as "RTVIClient"
    participant Server as "Your Server"
    participant Pipecat as "Pipecat Server"
    
    App->>Client: "connect()"
    Client->>Server: "HTTP Connect Request"
    Server->>Pipecat: "Authentication Request"
    Pipecat-->>Server: "Auth Bundle"
    Server-->>Client: "Auth Bundle"
    Client->>Client: "transport.connect(authBundle)"
    Client->>Pipecat: "Establish connection"
    Client->>Pipecat: "sendReadyMessage()"
    Pipecat-->>Client: "BOT_READY message"
    Client-->>App: "onBotReady callback"
```

The connection process involves:

1. Client calls `connect()`
2. A request is sent to your server endpoint
3. Your server authenticates with Pipecat and returns an auth bundle
4. The client uses this bundle to establish a connection through the transport
5. Once the bot is ready, callbacks are triggered

Sources: [CHANGELOG.md:98-117](), [README.md:83-105]()

## Media Management

### Microphone and Camera Controls

The `RTVIClient` provides methods for controlling media devices:

```javascript
// Enable/disable microphone
await client.setMicEnabled(true);  // Enable microphone
await client.setMicEnabled(false); // Disable microphone

// Enable/disable camera
await client.setCameraEnabled(true);  // Enable camera
await client.setCameraEnabled(false); // Disable camera

// Check current state
const isMicEnabled = client.isMicEnabled;
const isCameraEnabled = client.isCameraEnabled;
```

For React applications, you can use dedicated hooks and components:

```jsx
import { useRTVIClientMicControl, useRTVIClientCamControl } from "@pipecat-ai/client-react";

function MediaControls() {
  const { isMicEnabled, setMicEnabled } = useRTVIClientMicControl();
  const { isCameraEnabled, setCameraEnabled } = useRTVIClientCamControl();
  
  return (
    <div>
      <button onClick={() => setMicEnabled(!isMicEnabled)}>
        {isMicEnabled ? 'Mute' : 'Unmute'}
      </button>
      <button onClick={() => setCameraEnabled(!isCameraEnabled)}>
        {isCameraEnabled ? 'Turn Off Camera' : 'Turn On Camera'}
      </button>
    </div>
  );
}
```

Sources: [client-react/README.md:205-234]()

### Device Selection

You can list and select specific media devices using React hooks:

```jsx
import { useRTVIClientMediaDevices } from "@pipecat-ai/client-react";

function DeviceSelectors() {
  const {
    availableMics,
    availableCams,
    selectedMic,
    selectedCam,
    updateMic,
    updateCam
  } = useRTVIClientMediaDevices();
  
  return (
    <div>
      <select 
        value={selectedMic?.deviceId || ''} 
        onChange={e => updateMic(e.target.value)}
      >
        {availableMics.map(mic => (
          <option key={mic.deviceId} value={mic.deviceId}>
            {mic.label}
          </option>
        ))}
      </select>
      
      <select 
        value={selectedCam?.deviceId || ''} 
        onChange={e => updateCam(e.target.value)}
      >
        {availableCams.map(cam => (
          <option key={cam.deviceId} value={cam.deviceId}>
            {cam.label}
          </option>
        ))}
      </select>
    </div>
  );
}
```

Sources: [client-react/README.md:160-204]()

### Screen Sharing

The client supports screen sharing functionality:

```javascript
// Start screen sharing
try {
  await client.startScreenShare();
  console.log("Screen sharing started");
} catch (error) {
  console.error("Failed to start screen sharing:", error);
}

// Stop screen sharing
await client.stopScreenShare();

// Check if currently sharing screen
const isSharing = client.isSharingScreen;
```

Sources: [CHANGELOG.md:32-39]()

## Event Handling

```mermaid
graph LR
    A["RTVIClient"] --> B["Event System"]
    A --> C["Callbacks"]
    
    B --> D["client.on(RTVIEvent.X, handler)"]
    B --> E["client.off(RTVIEvent.X, handler)"]
    
    C --> F["callbacks: { onX: handler }"]
    
    G["React Hooks"] --> H["useRTVIClientEvent(RTVIEvent.X, handler)"]
```

The `RTVIClient` provides two ways to handle events:

### Using Callbacks

Callbacks are specified when creating the client:

```javascript
const client = new RTVIClient({
  // Other options...
  callbacks: {
    onConnected: () => console.log("Connected"),
    onDisconnected: () => console.log("Disconnected"),
    onBotConnected: () => console.log("Bot joined"),
    onBotReady: () => console.log("Bot is ready"),
    onTransportStateChanged: (state) => console.log("Transport state:", state),
    onBotLlmText: (text) => console.log("Bot text:", text),
    // Other callbacks...
  }
});
```

### Using the Event System

```javascript
import { RTVIEvent } from "@pipecat-ai/client-js";

// Subscribe to events
client.on(RTVIEvent.Connected, () => console.log("Connected"));
client.on(RTVIEvent.BotReady, () => console.log("Bot is ready"));
client.on(RTVIEvent.BotLlmText, (text) => console.log("Bot text:", text));

// Unsubscribe when needed
const handler = () => console.log("Bot is ready");
client.on(RTVIEvent.BotReady, handler);
client.off(RTVIEvent.BotReady, handler);
```

### Using React Hooks

```jsx
import { useCallback } from "react";
import { RTVIEvent } from "@pipecat-ai/client-js";
import { useRTVIClientEvent } from "@pipecat-ai/client-react";

function EventListener() {
  const handleBotReady = useCallback(() => {
    console.log("Bot is ready to interact");
  }, []);
  
  useRTVIClientEvent(RTVIEvent.BotReady, handleBotReady);
  
  // ...
}
```

Sources: [README.md:132-172](), [client-react/README.md:135-158]()

## Common Event Types

| Event Type | Description | Data |
|------------|-------------|------|
| `RTVIEvent.Connected` | User connected to the service | None |
| `RTVIEvent.Disconnected` | User disconnected from the service | None |
| `RTVIEvent.BotConnected` | Bot joined the session | None |
| `RTVIEvent.BotDisconnected` | Bot left the session | None |
| `RTVIEvent.BotReady` | Bot is ready to interact | None |
| `RTVIEvent.TransportStateChanged` | Transport state changed | TransportState |
| `RTVIEvent.BotLlmStarted` | Bot's LLM response started | None |
| `RTVIEvent.BotLlmStopped` | Bot's LLM response stopped | None |
| `RTVIEvent.BotLlmText` | Bot's LLM generated text | BotLLMTextData |
| `RTVIEvent.BotTtsStarted` | Bot's TTS response started | None |
| `RTVIEvent.BotTtsStopped` | Bot's TTS response stopped | None |
| `RTVIEvent.BotTtsText` | Bot's TTS text output | BotTTSTextData |
| `RTVIEvent.BotStartedSpeaking` | Bot started speaking | None |
| `RTVIEvent.BotStoppedSpeaking` | Bot stopped speaking | None |
| `RTVIEvent.Config` | Configuration received | RTVIClientConfigOption[] |

Sources: [CHANGELOG.md:120-129](), [CHANGELOG.md:85-91]()

## Advanced Configuration

### Client Configuration Options

The `RTVIClient` constructor accepts various configuration options:

```javascript
const client = new RTVIClient({
  // Required: Transport implementation
  transport: new DailyTransport(),
  
  // Optional: Media settings
  enableMic: true,
  enableCam: false,
  
  // Optional: Connection timeout in milliseconds
  timeout: 15000,
  
  // Optional: Event callbacks
  callbacks: {
    // Event callbacks...
  },
  
  // Optional: Advanced parameters
  params: {
    // Detailed configuration...
  }
});
```

Sources: [README.md:93-151](), [client-js/README.md:26-84]()

### Connection Parameters

The `params` object allows for detailed configuration:

```javascript
const client = new RTVIClient({
  // Other options...
  params: {
    // Server endpoint URL (required)
    baseUrl: "https://your-server-endpoint",
    
    // Custom HTTP headers
    headers: {
      "X-Custom-Header": "value"
    },
    
    // Custom endpoint paths (relative to baseUrl)
    endpoints: {
      connect: "custom-connect",
      action: "custom-action"
    },
    
    // Additional request data
    requestData: {
      clientId: "user-123"
    },
    
    // Service configuration
    services: {
      llm: "together",
      tts: "cartesia"
    },
    
    // Detailed configuration options
    config: [
      {
        service: "tts",
        options: [
          { name: "voice", value: "79a125e8-cd45-4c13-8a67-188112f4dd22" }
        ]
      },
      {
        service: "llm",
        options: [
          { name: "model", value: "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo" },
          {
            name: "messages",
            value: [
              {
                role: "system",
                content: "You are a helpful assistant..."
              }
            ]
          }
        ]
      }
    ]
  }
});
```

Sources: [README.md:95-127](), [CHANGELOG.md:106-117]()

## Performing Actions

You can perform actions using the `action` method:

```javascript
// Send a custom action to the bot
try {
  const response = await client.action({
    type: "custom-action",
    data: {
      // Action-specific data
      query: "What's the weather like today?",
      location: "San Francisco"
    }
  });
  
  console.log("Action response:", response);
} catch (error) {
  console.error("Action failed:", error);
}
```

Actions can be performed in both connected and disconnected states. When disconnected, the action is sent to the server-side endpoint.

Sources: [CHANGELOG.md:119-126]()

## Common Usage Patterns

### Basic Chat Interface in React

```jsx
import { useState, useCallback } from "react";
import { RTVIClient, RTVIEvent } from "@pipecat-ai/client-js";
import { 
  RTVIClientProvider, 
  RTVIClientAudio,
  useRTVIClient,
  useRTVIClientEvent,
  useRTVIClientMicControl
} from "@pipecat-ai/client-react";

// Create client instance
const client = new RTVIClient({
  // Configuration...
});

function ChatApp() {
  return (
    <RTVIClientProvider client={client}>
      <ChatInterface />
      <RTVIClientAudio />
    </RTVIClientProvider>
  );
}

function ChatInterface() {
  const client = useRTVIClient();
  const { isMicEnabled, setMicEnabled } = useRTVIClientMicControl();
  const [messages, setMessages] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  
  // Handle connection events
  useRTVIClientEvent(RTVIEvent.Connected, useCallback(() => {
    setIsConnected(true);
  }, []));
  
  useRTVIClientEvent(RTVIEvent.Disconnected, useCallback(() => {
    setIsConnected(false);
  }, []));
  
  // Handle bot messages
  useRTVIClientEvent(RTVIEvent.BotLlmText, useCallback((text) => {
    setMessages(prev => [...prev, { sender: 'bot', text }]);
  }, []));
  
  // Connect to the service
  const handleConnect = async () => {
    try {
      await client.connect();
    } catch (error) {
      console.error("Connection failed:", error);
    }
  };
  
  // Disconnect from the service
  const handleDisconnect = async () => {
    await client.disconnect();
  };
  
  return (
    <div>
      <div className="controls">
        {!isConnected ? (
          <button onClick={handleConnect}>Start Conversation</button>
        ) : (
          <>
            <button onClick={handleDisconnect}>End Conversation</button>
            <button onClick={() => setMicEnabled(!isMicEnabled)}>
              {isMicEnabled ? 'Mute' : 'Unmute'}
            </button>
          </>
        )}
      </div>
      
      <div className="messages">
        {messages.map((msg, index) => (
          <div key={index} className={`message ${msg.sender}`}>
            {msg.text}
          </div>
        ))}
      </div>
    </div>
  );
}
```

Sources: [client-react/README.md:14-44](), [README.md:83-172]()

### Updating Bot Configuration

```javascript
// Update bot configuration at runtime
try {
  await client.updateConfig([
    {
      service: "llm",
      options: [
        { name: "model", value: "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo" },
        { name: "temperature", value: 0.7 }
      ]
    },
    {
      service: "tts",
      options: [
        { name: "voice", value: "new-voice-id" },
        { name: "speed", value: 1.2 }
      ]
    }
  ]);
  
  console.log("Configuration updated successfully");
} catch (error) {
  console.error("Failed to update configuration:", error);
}
```

Sources: [CHANGELOG.md:98-117]()

### Disconnecting the Bot

You can disconnect just the bot while keeping the client connected:

```javascript
// Disconnect only the bot from the session
await client.disconnectBot();

// Later reconnect by sending a new action
await client.action({ type: "start-conversation" });
```

Sources: [CHANGELOG.md:71-76]()

## Transport System Architecture

```mermaid
graph TD
    A["RTVIClient"] --> B["Transport Interface"]
    B --> C["Transport Implementation<br>(e.g., DailyTransport)"]
    
    A --> D["MessageDispatcher"]
    D --> E["RTVIMessage"]
    
    A --> F["Event System"]
    F --> G["RTVIEvent"]
    
    C --> H["Media Streams"]
    H --> I["Audio Track"]
    H --> J["Video Track"]
    H --> K["Screen Share Track"]
```

The Transport system is an abstraction that handles the actual communication with Pipecat servers. The `RTVIClient` communicates with this layer through a defined interface, allowing different transport implementations to be used.

Sources: [README.md:39-55](), [CHANGELOG.md:32-42]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/package.json](client-js/package.json)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/README.md](client-react/README.md)
- [client-react/package.json](client-react/package.json)
- [package-lock.json](package-lock.json)

</details>



This guide walks you through installing the Pipecat client libraries, setting up a basic connection to a Pipecat bot, and sending your first message. By the end, you'll have a working client that can interact with a Pipecat server.

## Prerequisites

Before starting, you should have:

- Node.js and npm (or yarn) installed
- A Pipecat server endpoint (typically set up server-side to handle authentication)
- A transport provider account (e.g., Daily.co for WebRTC transport)

## Installation

The Pipecat client requires three packages: the core client library, a transport implementation, and optionally the React library if you're building a React application.

```bash
# Install core JavaScript client
npm install @pipecat-ai/client-js

# Install a transport implementation (required)
npm install @pipecat-ai/daily-transport

# Optional: Install React components and hooks
npm install @pipecat-ai/client-react
```

**Package Dependencies**

| Package | Purpose | Required |
|---------|---------|----------|
| `@pipecat-ai/client-js` | Core client functionality | Yes |
| `@pipecat-ai/daily-transport` (or other) | Media transport layer | Yes |
| `@pipecat-ai/client-react` | React components and hooks | Only for React apps |

Sources: [README.md:57-74](), [client-js/package.json:1-48](), [client-react/package.json:1-45]()

## Step 1: Create a PipecatClient Instance

The `PipecatClient` class is the main entry point for interacting with Pipecat servers. You instantiate it with a transport and configuration options.

**Basic Client Creation**

```javascript
import { PipecatClient, RTVIEvent } from "@pipecat-ai/client-js";
import { DailyTransport } from "@pipecat-ai/daily-transport";

const client = new PipecatClient({
  transport: new DailyTransport(),
  enableMic: true,
  enableCam: false,
  callbacks: {
    onBotReady: () => {
      console.log("Bot is ready to chat!");
    },
    onConnected: () => {
      console.log("Connected to transport");
    },
    onDisconnected: () => {
      console.log("Disconnected from transport");
    },
  },
});
```

**Key Constructor Options**

| Option | Type | Description |
|--------|------|-------------|
| `transport` | `Transport` | Transport implementation instance (required) |
| `enableMic` | `boolean` | Enable microphone input (default: `true`) |
| `enableCam` | `boolean` | Enable camera input (default: `false`) |
| `callbacks` | `RTVIEventCallbacks` | Optional event callbacks |

Sources: [client-js/client/client.ts:119-150](), [client-js/client/client.ts:154-361](), [README.md:86-120]()

## Step 2: Connect to the Bot

Pipecat uses a two-phase connection process:
1. **Authentication**: Call a server-side endpoint to start the bot and receive connection parameters
2. **Transport connection**: Use those parameters to establish the media session

**Connection Flow Diagram**

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant PipecatClient as "PipecatClient"
    participant ServerAPI as "Server API Endpoint"
    participant Transport as "Transport (Daily)"
    participant Bot as "Pipecat Bot"
    
    App->>PipecatClient: startBotAndConnect(endpoint)
    PipecatClient->>ServerAPI: POST /connect
    ServerAPI-->>PipecatClient: Connection params
    PipecatClient->>Transport: connect(params)
    Transport->>Bot: Establish WebRTC
    Bot-->>Transport: Media tracks
    PipecatClient->>Bot: CLIENT_READY message
    Bot-->>PipecatClient: BOT_READY message
    PipecatClient-->>App: Promise resolves
```

**Using startBotAndConnect()**

The `startBotAndConnect()` method combines both phases into a single call:

```javascript
try {
  await client.startBotAndConnect({
    endpoint: "https://your-server-side-url/connect",
  });
  console.log("Successfully connected to bot");
} catch (error) {
  console.error("Connection failed:", error.message);
}
```

Sources: [client-js/client/client.ts:460-472](), [client-js/client/client.ts:383-412](), [client-js/client/client.ts:426-458]()

**Alternative: Separate startBot() and connect()**

You can also call `startBot()` and `connect()` separately if you need to perform actions between authentication and connection:

```javascript
// Step 1: Authenticate and start bot
const connectionParams = await client.startBot({
  endpoint: "https://your-server-side-url/connect",
});

// Perform any setup needed...

// Step 2: Connect using the returned parameters
await client.connect(connectionParams);
```

Sources: [client-js/client/client.ts:383-412](), [client-js/client/client.ts:426-458]()

## Step 3: Handle Connection Events

The client emits events throughout the connection lifecycle. You can listen for these events using either callback functions or event listeners.

**Event Subscription Diagram**

```mermaid
graph LR
    PipecatClient["PipecatClient"]
    EventEmitter["EventEmitter"]
    Callbacks["Callback Functions"]
    Listeners["Event Listeners"]
    
    PipecatClient -->|"extends"| EventEmitter
    PipecatClient -->|"invokes"| Callbacks
    PipecatClient -->|"emits to"| Listeners
    
    Callbacks -->|"onConnected()"| App1["App Handler"]
    Callbacks -->|"onBotReady()"| App2["App Handler"]
    
    Listeners -->|"RTVIEvent.Connected"| App3["App Handler"]
    Listeners -->|"RTVIEvent.BotReady"| App4["App Handler"]
```

**Using Event Listeners**

```javascript
// Subscribe to events using .on()
client.on(RTVIEvent.Connected, () => {
  console.log("Transport connected");
});

client.on(RTVIEvent.BotReady, (botReadyData) => {
  console.log("Bot is ready. Version:", botReadyData.version);
});

client.on(RTVIEvent.Disconnected, () => {
  console.log("Disconnected from bot");
});

client.on(RTVIEvent.TransportStateChanged, (state) => {
  console.log("Transport state:", state);
});
```

Sources: [client-js/client/client.ts:152-361](), [client-js/client/client.ts:195-343](), [README.md:122-135]()

**Key Connection Events**

| Event | Trigger | Data |
|-------|---------|------|
| `RTVIEvent.Connected` | Transport connection established | None |
| `RTVIEvent.BotReady` | Bot is ready to receive messages | `BotReadyData` |
| `RTVIEvent.Disconnected` | Transport disconnected | None |
| `RTVIEvent.TransportStateChanged` | Transport state changes | `TransportState` string |

Sources: [client-js/rtvi/messages.ts:74-77](), [client-js/client/client.ts:60-117]()

## Step 4: Send Your First Message

Once the bot is ready, you can send text messages using the `sendText()` method. This is the primary way to interact with the bot.

**Basic Message Sending**

```javascript
// Wait for bot ready event
client.on(RTVIEvent.BotReady, async () => {
  // Send a text message to the bot
  await client.sendText("Hello, how are you today?");
});
```

**Send Text with Options**

The `sendText()` method accepts optional parameters:

```javascript
await client.sendText("Tell me a joke", {
  run_immediately: true,  // Process immediately vs. queuing
  audio_response: true,   // Request audio response (default: true)
});
```

Sources: [client-js/client/client.ts:650-658](), [client-js/rtvi/messages.ts:185-188]()

## Step 5: Receive Bot Responses

The bot sends various types of responses as it processes your message. You can subscribe to these events to handle the responses.

**Bot Response Flow**

```mermaid
sequenceDiagram
    participant App as "Your App"
    participant Client as "PipecatClient"
    participant Bot as "Pipecat Bot"
    
    App->>Client: sendText("Hello")
    Client->>Bot: SEND_TEXT message
    
    Bot-->>Client: BOT_LLM_STARTED
    Client-->>App: onBotLlmStarted()
    
    Bot-->>Client: BOT_LLM_TEXT (chunk 1)
    Client-->>App: onBotLlmText(data)
    
    Bot-->>Client: BOT_LLM_TEXT (chunk 2)
    Client-->>App: onBotLlmText(data)
    
    Bot-->>Client: BOT_LLM_STOPPED
    Client-->>App: onBotLlmStopped()
    
    Bot-->>Client: BOT_TTS_STARTED
    Client-->>App: onBotTtsStarted()
    
    Bot-->>Client: BOT_OUTPUT (aggregated)
    Client-->>App: onBotOutput(data)
    
    Bot-->>Client: BOT_STARTED_SPEAKING
    Client-->>App: onBotStartedSpeaking()
```

**Handling Bot Responses**

```javascript
// Listen for LLM text streaming
client.on(RTVIEvent.BotLlmText, (data) => {
  console.log("Bot is thinking:", data.text);
});

// Listen for aggregated output
client.on(RTVIEvent.BotOutput, (data) => {
  console.log("Bot output:", data.text);
  console.log("Is spoken:", data.spoken);
});

// Listen for speaking state
client.on(RTVIEvent.BotStartedSpeaking, () => {
  console.log("Bot started speaking");
});

client.on(RTVIEvent.BotStoppedSpeaking, () => {
  console.log("Bot stopped speaking");
});
```

Sources: [client-js/client/client.ts:670-804](), [client-js/rtvi/messages.ts:21-70](), [client-js/rtvi/messages.ts:129-141]()

**Common Bot Response Events**

| Event | Description | Data Type |
|-------|-------------|-----------|
| `RTVIEvent.BotLlmStarted` | LLM processing begins | None |
| `RTVIEvent.BotLlmText` | Streamed LLM token | `BotLLMTextData` |
| `RTVIEvent.BotLlmStopped` | LLM processing complete | None |
| `RTVIEvent.BotOutput` | Aggregated bot output | `BotOutputData` |
| `RTVIEvent.BotStartedSpeaking` | Bot begins audio output | None |
| `RTVIEvent.BotStoppedSpeaking` | Bot finishes audio output | None |

Sources: [client-js/rtvi/messages.ts:21-70]()

## Complete Example: Vanilla JavaScript

Here's a complete working example that ties everything together:

```javascript
import { PipecatClient, RTVIEvent } from "@pipecat-ai/client-js";
import { DailyTransport } from "@pipecat-ai/daily-transport";

// Create client
const client = new PipecatClient({
  transport: new DailyTransport(),
  enableMic: true,
  enableCam: false,
  callbacks: {
    onBotReady: () => {
      console.log("Bot is ready!");
    },
  },
});

// Set up event listeners
client.on(RTVIEvent.Connected, () => {
  console.log("Connected to transport");
});

client.on(RTVIEvent.BotLlmText, (data) => {
  console.log("Bot thinking:", data.text);
});

client.on(RTVIEvent.BotOutput, (data) => {
  console.log("Bot says:", data.text);
});

client.on(RTVIEvent.Disconnected, () => {
  console.log("Disconnected");
});

// Connect and send message
async function start() {
  try {
    // Connect to bot
    await client.startBotAndConnect({
      endpoint: "https://your-server-url/connect",
    });
    
    // Send first message
    await client.sendText("Hello! How can you help me today?");
    
  } catch (error) {
    console.error("Error:", error);
  }
}

// Start the conversation
start();

// Later: disconnect
// await client.disconnect();
```

Sources: [README.md:86-135](), [client-js/README.md:18-69]()

## Complete Example: React

For React applications, wrap your app with `PipecatClientProvider` and use the provided hooks and components:

```jsx
import { PipecatClient, RTVIEvent } from "@pipecat-ai/client-js";
import { 
  PipecatClientProvider, 
  PipecatClientAudio,
  usePipecatClient 
} from "@pipecat-ai/client-react";
import { DailyTransport } from "@pipecat-ai/daily-transport";
import { useState } from "react";

// Create client instance
const client = new PipecatClient({
  transport: new DailyTransport(),
  enableMic: true,
});

function App() {
  return (
    <PipecatClientProvider client={client}>
      <ChatInterface />
      <PipecatClientAudio />
    </PipecatClientProvider>
  );
}

function ChatInterface() {
  const client = usePipecatClient();
  const [connected, setConnected] = useState(false);
  const [message, setMessage] = useState("");
  const [botResponse, setBotResponse] = useState("");

  // Set up event listeners
  useEffect(() => {
    const handleBotOutput = (data) => {
      setBotResponse(data.text);
    };
    
    client.on(RTVIEvent.BotOutput, handleBotOutput);
    
    return () => {
      client.off(RTVIEvent.BotOutput, handleBotOutput);
    };
  }, [client]);

  const handleConnect = async () => {
    try {
      await client.startBotAndConnect({
        endpoint: "https://your-server-url/connect",
      });
      setConnected(true);
    } catch (error) {
      console.error("Connection failed:", error);
    }
  };

  const handleSendMessage = async () => {
    if (message.trim()) {
      await client.sendText(message);
      setMessage("");
    }
  };

  return (
    <div>
      {!connected ? (
        <button onClick={handleConnect}>Connect</button>
      ) : (
        <>
          <input
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Type a message..."
          />
          <button onClick={handleSendMessage}>Send</button>
          <div>Bot: {botResponse}</div>
        </>
      )}
    </div>
  );
}
```

Sources: [client-react/README.md:16-43](), [client-react/README.md:163-173]()

## Next Steps

Now that you have the Pipecat client web SDK set up, you can:

- Learn more about [Authentication](#4.2) for securing your connections
- Explore [Advanced Configuration](#4.3) for customizing your client
- Study [Common Patterns](#4.4) for typical usage scenarios
- Understand the [Message System](#2.3) for processing bot responses
- Discover additional [React Hooks](#3.4) for advanced React integration

For detailed API reference, see the [RTVIClient documentation](#2.1).

Sources: [README.md:174-185](), [client-js/README.md:108-110](), [client-react/README.md:45-121]()

---

# Page: Connection and Authentication

# Connection and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/CHANGELOG.md](client-js/CHANGELOG.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/logger.ts](client-js/client/logger.ts)
- [client-js/client/rest_helpers.ts](client-js/client/rest_helpers.ts)
- [client-js/client/transport.ts](client-js/client/transport.ts)
- [client-react/README.md](client-react/README.md)

</details>



This document explains the connection and authentication process in the Pipecat Client Web SDK. The system separates bot initialization from transport connection, allowing flexible deployment patterns while maintaining security. The recommended approach involves a server-side endpoint that handles bot startup and returns connection parameters to the client, which then uses these parameters to establish a media connection through the transport layer.

## Connection Flow

The Pipecat client supports three connection methods: `startBot()`, `connect()`, and `startBotAndConnect()`. The recommended approach is `startBotAndConnect()`, which combines bot initialization with transport connection in a single call.

### Complete Connection Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "PipecatClient"
    participant RestHelpers as "rest_helpers.makeRequest()"
    participant Server as "Server /connect Endpoint"
    participant Transport as "Transport"
    participant Bot as "Pipecat Bot"
    
    App->>Client: "new PipecatClient({ transport })"
    App->>Client: "startBotAndConnect(apiRequest)"
    
    Note over Client: "Calls startBot() first"
    Client->>RestHelpers: "makeRequest(apiRequest)"
    RestHelpers->>Server: "POST /connect"
    Note over Server: "Starts bot process<br/>Returns connection params"
    Server-->>RestHelpers: "TransportConnectionParams"
    RestHelpers-->>Client: "params"
    
    Note over Client: "Stores params,<br/>calls onBotStarted"
    
    Note over Client: "Then calls connect()"
    Client->>Transport: "connect(params)"
    Transport->>Bot: "Establish connection"
    Bot-->>Transport: "onTrackStarted"
    
    Transport->>Client: "sendReadyMessage()"
    Client->>Bot: "client-ready message"
    Bot-->>Transport: "bot-ready message"
    Transport-->>Client: "handleMessage(bot-ready)"
    
    Client-->>App: "onBotReady callback"
    Client-->>App: "Promise resolves"
```

Sources: [client-js/client/rest_helpers.ts:39-89](), [client-js/CHANGELOG.md:72-78]()

## Connection Methods

The SDK provides three methods for connecting to a Pipecat bot, each serving different use cases.

### startBotAndConnect (Recommended)

The `startBotAndConnect()` method combines bot initialization and transport connection in a single call. This is the recommended approach for most applications.

```javascript
import { PipecatClient } from "@pipecat-ai/client-js";
import { DailyTransport } from "@pipecat-ai/daily-transport";

const pcClient = new PipecatClient({
  transport: new DailyTransport(),
  enableMic: true,
});

try {
  await pcClient.startBotAndConnect({
    endpoint: "https://your-server.com/connect",
    headers: new Headers({
      "Authorization": "Bearer your-token"
    }),
    requestData: {
      userId: "user-123",
      config: { model: "gpt-4" }
    },
    timeout: 15000
  });
} catch (e) {
  console.error("Connection failed:", e.message);
}
```

The `startBotAndConnect()` method:
1. Calls your server endpoint to start the bot process
2. Receives `TransportConnectionParams` from the server
3. Passes these parameters to `transport.connect()`
4. Waits for the bot to be ready

Sources: [client-js/CHANGELOG.md:72-78](), [README.md:86-120]()

### startBot and connect (Separate Steps)

For more control, you can separate bot initialization from connection:

```javascript
// Start the bot and get connection parameters
const connectionParams = await pcClient.startBot({
  endpoint: "https://your-server.com/connect",
  requestData: { config: { model: "gpt-4" } }
});

// Later, connect using those parameters
await pcClient.connect(connectionParams);
```

This pattern is useful when you need to:
- Perform actions between bot startup and connection
- Handle connection parameters in a custom way
- Implement retry logic with different strategies

Sources: [client-js/CHANGELOG.md:72-78]()

### Direct Connection (Development Only)

For local development or when you already have connection parameters, you can call `connect()` directly:

```javascript
// Directly connect with known parameters
await pcClient.connect({
  roomUrl: "https://daily.co/your-room",
  token: "your-token"
});
```

**Warning**: This approach bypasses server-side authentication and should only be used in development. Never expose API keys or secrets in client code.

Sources: [client-js/CHANGELOG.md:72-78]()

## APIRequest Structure

The `APIRequest` interface defines the parameters for bot initialization requests.

### APIRequest Type Definition

```mermaid
classDiagram
    class APIRequest {
        +endpoint: string | URL | Request
        +headers?: Headers
        +requestData?: Serializable
        +timeout?: number
    }
    
    class PipecatClient {
        +startBot(apiRequest: APIRequest)
        +connect(params?: TransportConnectionParams)
        +startBotAndConnect(apiRequest: APIRequest)
    }
    
    class makeRequest {
        <<function>>
        +makeRequest(apiRequest, abortController?)
    }
    
    PipecatClient --> APIRequest : "uses"
    PipecatClient --> makeRequest : "calls"
    makeRequest --> APIRequest : "accepts"
```

Sources: [client-js/client/rest_helpers.ts:11-21]()

### APIRequest Parameters

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `endpoint` | `string \| URL \| Request` | The server endpoint to call | Yes |
| `headers` | `Headers` | Custom HTTP headers for authentication | No |
| `requestData` | `Serializable` | Data to send in the request body | No |
| `timeout` | `number` | Request timeout in milliseconds | No |

The `requestData` field accepts any JSON-serializable data:

```typescript
type Serializable =
  | string
  | number
  | boolean
  | null
  | Serializable[]
  | { [key: string]: Serializable };
```

Sources: [client-js/client/rest_helpers.ts:3-16]()

### Example APIRequest

```javascript
const apiRequest = {
  endpoint: "https://your-server.com/connect",
  headers: new Headers({
    "Authorization": "Bearer your-api-token",
    "X-User-ID": "user-123"
  }),
  requestData: {
    config: {
      llm: { model: "gpt-4" },
      tts: { voice: "alloy" }
    },
    services: ["llm", "tts"],
    metadata: {
      sessionId: "session-456",
      language: "en"
    }
  },
  timeout: 15000
};

await pcClient.startBotAndConnect(apiRequest);
```

Sources: [client-js/client/rest_helpers.ts:11-21]()

## Error Handling

The connection process includes comprehensive error handling for various failure scenarios.

### Connection Errors

| Error Type | Description | Thrown By |
|------------|-------------|-----------|
| `BotAlreadyStartedError` | Bot has already been started | `startBot()`, `startBotAndConnect()` |
| `InvalidTransportParamsError` | Invalid connection parameters | `connect()` |
| `RTVIError` | General connection failures | Various methods |
| `Timeout` | Request exceeded timeout limit | `makeRequest()` |

Sources: [client-js/CHANGELOG.md:63-66](), [client-js/client/transport.ts:58-69]()

### Timeout Handling

The `makeRequest()` function in `rest_helpers.ts` implements timeout handling:

```javascript
const apiRequest = {
  endpoint: "https://your-server.com/connect",
  timeout: 15000 // 15 seconds
};

try {
  await pcClient.startBotAndConnect(apiRequest);
} catch (e) {
  if (e.message === "Timed out") {
    console.error("Connection request timed out");
  }
}
```

When a timeout is specified, an `AbortController` is used to cancel the request if it exceeds the timeout duration.

Sources: [client-js/client/rest_helpers.ts:46-54]()

### Error Handling Flow

```mermaid
flowchart TD
    Start["startBotAndConnect()"] --> CheckState{"Bot already<br/>started?"}
    CheckState -->|"Yes"| ThrowBotError["Throw BotAlreadyStartedError"]
    CheckState -->|"No"| CallStartBot["Call startBot()"]
    
    CallStartBot --> MakeRequest["makeRequest()"]
    MakeRequest --> SetTimeout{"Timeout<br/>specified?"}
    SetTimeout -->|"Yes"| StartTimer["Start timeout timer"]
    SetTimeout -->|"No"| FetchAPI["fetch() API call"]
    StartTimer --> FetchAPI
    
    FetchAPI --> CheckResponse{"Response<br/>ok?"}
    CheckResponse -->|"No"| RejectResponse["reject(response)"]
    CheckResponse -->|"Yes"| ParseJSON["Parse JSON"]
    
    ParseJSON --> CallConnect["Call connect(params)"]
    CallConnect --> ValidateParams["Transport validates params"]
    ValidateParams --> ParamsValid{"Params<br/>valid?"}
    
    ParamsValid -->|"No"| ThrowInvalidParams["Throw InvalidTransportParamsError"]
    ParamsValid -->|"Yes"| EstablishConnection["Establish connection"]
    
    EstablishConnection --> Success["Connection successful"]
    
    ThrowBotError --> CatchError["Catch and handle error"]
    RejectResponse --> CatchError
    ThrowInvalidParams --> CatchError
```

Sources: [client-js/client/rest_helpers.ts:39-89](), [client-js/client/transport.ts:58-69](), [client-js/CHANGELOG.md:63-66]()

## Server-Side Implementation

The server-side `/connect` endpoint is responsible for bot initialization and returning connection parameters.

### Server Endpoint Responsibilities

```mermaid
flowchart TD
    ClientRequest["Client POST Request"] --> ServerEndpoint["/connect Endpoint"]
    ServerEndpoint --> AuthCheck{"Validate<br/>Authorization"}
    
    AuthCheck -->|"Invalid"| Return401["Return 401 Unauthorized"]
    AuthCheck -->|"Valid"| ParseBody["Parse request body"]
    
    ParseBody --> StartBot["Start Pipecat bot process"]
    StartBot --> BotStarted{"Bot started<br/>successfully?"}
    
    BotStarted -->|"No"| Return500["Return 500 Error"]
    BotStarted -->|"Yes"| GenerateParams["Generate TransportConnectionParams"]
    
    GenerateParams --> ReturnParams["Return connection params"]
    ReturnParams --> ClientConnect["Client calls connect(params)"]
```

Sources: [client-js/client/rest_helpers.ts:57-77](), [README.md:77-81]()

### Server Implementation Pattern

Your server endpoint should:

1. **Authenticate the request** - Validate authorization headers or tokens
2. **Start the bot process** - Initialize a Pipecat bot with the requested configuration
3. **Generate connection parameters** - Create transport-specific parameters
4. **Return the parameters** - Send JSON response to the client

Example server implementation:

```javascript
app.post('/connect', async (req, res) => {
  // 1. Authenticate
  const authToken = req.headers.authorization;
  if (!isValidToken(authToken)) {
    return res.status(401).json({ error: 'Unauthorized' });
  }
  
  // 2. Start bot process
  const { config, userId } = req.body;
  const botProcess = await startPipecatBot({
    llmModel: config.llm?.model,
    ttsVoice: config.tts?.voice,
    userId: userId
  });
  
  // 3. Generate connection parameters (transport-specific)
  const connectionParams = {
    roomUrl: botProcess.roomUrl,
    token: botProcess.token
  };
  
  // 4. Return parameters
  res.json(connectionParams);
});
```

Sources: [README.md:77-81](), [client-js/client/rest_helpers.ts:57-77]()

### TransportConnectionParams

The return type from your server is `TransportConnectionParams`, which is defined by your transport implementation. Each transport expects different parameters:

**Daily Transport Example:**
```json
{
  "roomUrl": "https://daily.co/room-name",
  "token": "eyJhbGc...",
  "subscribeToTracks": true
}
```

**WebSocket Transport Example:**
```json
{
  "url": "wss://your-server.com/ws",
  "token": "auth-token"
}
```

The transport validates these parameters in its `_validateConnectionParams()` method.

Sources: [client-js/client/transport.ts:26-27](), [client-js/client/transport.ts:87-88]()

## Transport Connection

The `PipecatClient` delegates connection establishment to the `Transport` implementation.

### Transport Connection Process

```mermaid
sequenceDiagram
    participant Client as "PipecatClient"
    participant Transport as "Transport"
    participant Validate as "_validateConnectionParams()"
    participant Connect as "_connect()"
    participant Media as "Media Server"
    
    Client->>Transport: "connect(connectionParams)"
    Transport->>Transport: "Create AbortController"
    Transport->>Validate: "Validate params"
    
    alt "Invalid params"
        Validate-->>Transport: "Throw error"
        Transport-->>Client: "RTVIError"
    else "Valid params"
        Validate-->>Transport: "Return validated params"
        Transport->>Connect: "Call _connect(params)"
        Connect->>Media: "Establish connection"
        Media-->>Connect: "Connection established"
        Connect->>Transport: "Update state"
        Transport-->>Client: "Promise resolves"
    end
```

Sources: [client-js/client/transport.ts:58-69]()

### Transport State Management

The `Transport` maintains a `_state` property that tracks the connection lifecycle:

```javascript
protected _state: TransportState = "disconnected";
```

Valid states: `"disconnected"`, `"initializing"`, `"initialized"`, `"authenticating"`, `"connecting"`, `"connected"`, `"ready"`, `"disconnecting"`, `"error"`

The transport updates this state during the connection process, and the `PipecatClient` monitors state changes through callbacks.

Sources: [client-js/client/transport.ts:33-34]()

### Bot Startup Parameters

The transport can access the parameters used to start the bot via the `startBotParams` property:

```javascript
get startBotParams(): APIRequest | undefined {
  return this._startBotParams;
}
```

This allows transports to access information about how the bot was initialized, which can be useful for debugging or custom transport logic.

Sources: [client-js/client/transport.ts:74-86](), [client-js/CHANGELOG.md:44-45]()

## Connection Lifecycle

Understanding the connection lifecycle helps with debugging and implementing proper error handling.

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> disconnected
    
    disconnected --> initializing : "initDevices()"
    initializing --> initialized : "devices ready"
    
    initialized --> authenticating : "startBot()"
    authenticating --> authenticated : "bot started"
    
    authenticated --> connecting : "connect()"
    connecting --> connected : "transport connected"
    
    connected --> ready : "bot-ready received"
    
    ready --> disconnecting : "disconnect()"
    disconnecting --> disconnected : "cleanup complete"
    
    authenticating --> error : "startBot() failed"
    connecting --> error : "connect() failed"
    error --> disconnected : "disconnect()"
    
    disconnected --> connecting : "startBotAndConnect()"
    
    note right of authenticating
        POST to server endpoint
        Returns connection params
    end note
    
    note right of connecting
        Transport establishes
        media connection
    end note
    
    note right of ready
        Bot ready to interact
        Can send messages
    end note
```

Sources: [client-js/client/transport.ts:33-34]()

### Callbacks and Events

The `PipecatClient` emits events and calls callbacks at each stage of the connection lifecycle:

| Lifecycle Stage | Callback | Event |
|----------------|----------|-------|
| Bot started | `onBotStarted` | `RTVIEvent.BotStarted` |
| Connection established | `onConnected` | `RTVIEvent.Connected` |
| Bot ready | `onBotReady` | `RTVIEvent.BotReady` |
| State change | `onTransportStateChanged` | `RTVIEvent.TransportStateChanged` |
| Error | `onError` | `RTVIEvent.Error` |
| Disconnection | `onDisconnected` | `RTVIEvent.Disconnected` |

Sources: [README.md:94-114](), [client-js/CHANGELOG.md:50-51]()

## Best Practices

1. **Server-side authentication**: Keep API keys and secrets on your server, not in client code.
2. **Set reasonable timeouts**: Prevent hanging connections with appropriate timeout values (typically 10-15 seconds).
3. **Error handling**: Implement proper error handling for authentication failures in your application.
4. **Token refresh**: For long sessions, implement token refresh mechanisms if your transport supports it.
5. **Secure connections**: Always use HTTPS for production environments.
6. **Validation**: Validate all authentication requests on your server before generating auth bundles.
7. **Custom headers**: Use custom headers for additional authentication information when needed.

Sources: [client-js/src/client.ts:422-555](), [README.md:27-28]()

---

# Page: Working with Media Devices

# Working with Media Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/rtvi/errors.ts](client-js/rtvi/errors.ts)
- [client-js/rtvi/events.ts](client-js/rtvi/events.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/README.md](client-react/README.md)
- [client-react/src/PipecatClientAudio.tsx](client-react/src/PipecatClientAudio.tsx)
- [client-react/src/PipecatClientCamToggle.tsx](client-react/src/PipecatClientCamToggle.tsx)
- [client-react/src/PipecatClientMicToggle.tsx](client-react/src/PipecatClientMicToggle.tsx)

</details>



This guide explains how to manage cameras, microphones, and speakers in Pipecat client applications. It covers device enumeration, selection, enabling/disabling, permissions handling, and screen sharing.

For information about the Transport abstraction that underlies device access, see [Transport Layer](#2.3). For React-specific integration patterns, see [React Integration Patterns](#4.5).

## Device Management Architecture

The Pipecat client provides a three-tier architecture for device management. The `PipecatClient` class exposes high-level device APIs, which delegate to the Transport implementation for actual browser media access. The Transport interfaces with the browser's `MediaDevices` API to enumerate devices and obtain `MediaStream` tracks.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        ReactHooks["React Hooks<br/>usePipecatClientMediaDevices<br/>usePipecatClientCamControl<br/>usePipecatClientMicControl"]
    end
    
    subgraph "PipecatClient"
        ClientAPI["Device API Methods<br/>initDevices()<br/>getAllMics/Cams/Speakers()<br/>updateMic/Cam/Speaker()<br/>enableMic/Cam()<br/>enableScreenShare()"]
        ClientProps["Device Properties<br/>selectedMic<br/>selectedCam<br/>selectedSpeaker<br/>isMicEnabled<br/>isCamEnabled<br/>isSharingScreen"]
        EventCallbacks["Device Event Callbacks<br/>onAvailableMicsUpdated<br/>onMicUpdated<br/>onCamUpdated<br/>onDeviceError"]
    end
    
    subgraph "Transport Layer"
        TransportImpl["Transport Implementation<br/>Actual MediaStream access<br/>getUserMedia() calls<br/>Device enumeration<br/>Track management"]
    end
    
    subgraph "Browser APIs"
        MediaDevices["navigator.mediaDevices<br/>getUserMedia()<br/>enumerateDevices()<br/>getDisplayMedia()"]
    end
    
    App -->|calls| ClientAPI
    App -->|reads| ClientProps
    App -->|subscribes to| EventCallbacks
    ReactHooks -->|wraps| ClientAPI
    ReactHooks -->|wraps| ClientProps
    
    ClientAPI -->|delegates to| TransportImpl
    ClientProps -->|reads from| TransportImpl
    EventCallbacks -->|triggered by| TransportImpl
    
    TransportImpl -->|calls| MediaDevices
    MediaDevices -.->|returns MediaStreams| TransportImpl
```

**Sources:** [client-js/client/client.ts:372-579](), [client-js/client/transport.ts]()

## Device Lifecycle

### Initialization

Device initialization must occur before connecting to a bot. The `initDevices()` method triggers permission requests and enumerates available devices.

[client-js/client/client.ts:372-375]() shows the initialization API:
```typescript
public async initDevices() {
  logger.debug("[Pipecat Client] Initializing devices...");
  await this._transport.initDevices();
}
```

During connection, `initDevices()` is called automatically if the transport state is `disconnected` [client-js/client/client.ts:443-444]().

**Sources:** [client-js/client/client.ts:372-375](), [client-js/client/client.ts:443-444](), [client-js/client/client.ts:466-468]()

### Device Enumeration Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Client as PipecatClient
    participant Transport as Transport
    participant Browser as navigator.mediaDevices
    
    App->>Client: initDevices()
    Client->>Transport: initDevices()
    Transport->>Browser: getUserMedia({audio:true, video:enableCam})
    Browser-->>Transport: MediaStream (permission granted)
    Transport->>Browser: enumerateDevices()
    Browser-->>Transport: MediaDeviceInfo[]
    Transport-->>Client: onAvailableMicsUpdated(mics)
    Transport-->>Client: onAvailableCamsUpdated(cams)
    Transport-->>Client: onAvailableSpeakersUpdated(speakers)
    Client-->>App: callbacks fired
    App->>Client: getAllMics()
    Client->>Transport: getAllMics()
    Transport-->>Client: MediaDeviceInfo[]
    Client-->>App: MediaDeviceInfo[]
```

**Sources:** [client-js/client/client.ts:372-375](), [client-js/client/client.ts:517-527]()

## Enumerating Devices

Three methods retrieve available devices:

| Method | Purpose | Returns |
|--------|---------|---------|
| `getAllMics()` | Get available microphones | `Promise<MediaDeviceInfo[]>` |
| `getAllCams()` | Get available cameras | `Promise<MediaDeviceInfo[]>` |
| `getAllSpeakers()` | Get available speakers | `Promise<MediaDeviceInfo[]>` |

Implementation at [client-js/client/client.ts:517-527]():

The client delegates enumeration to the transport, which maintains the current list of devices and triggers update callbacks when the device list changes [client-js/client/client.ts:235-246]().

**Sources:** [client-js/client/client.ts:517-527](), [client-js/client/client.ts:235-246]()

## Selecting Devices

### Current Device Selection

Three properties expose the currently selected devices:

- `selectedMic` - Currently selected microphone [client-js/client/client.ts:529-531]()
- `selectedCam` - Currently selected camera [client-js/client/client.ts:533-535]()
- `selectedSpeaker` - Currently selected speaker [client-js/client/client.ts:537-539]()

### Changing Device Selection

Three methods update device selection:

- `updateMic(micId: string)` [client-js/client/client.ts:541-543]()
- `updateCam(camId: string)` [client-js/client/client.ts:545-547]()
- `updateSpeaker(speakerId: string)` [client-js/client/client.ts:549-551]()

When a device is updated, the corresponding callback is triggered [client-js/client/client.ts:247-258]().

**Device Selection Pattern:**

```mermaid
graph LR
    App["Application"]
    Client["PipecatClient"]
    Transport["Transport"]
    Browser["Browser MediaDevices"]
    
    App -->|"updateMic(deviceId)"| Client
    Client -->|"updateMic(deviceId)"| Transport
    Transport -->|"getUserMedia({deviceId})"| Browser
    Browser -.->|"new MediaStream"| Transport
    Transport -.->|"onMicUpdated(deviceInfo)"| Client
    Client -.->|"event callback"| App
```

**Sources:** [client-js/client/client.ts:529-551](), [client-js/client/client.ts:247-258]()

## Enabling and Disabling Devices

### Microphone Control

The microphone can be enabled or disabled without changing device selection:

- `enableMic(enable: boolean)` - Enable/disable the microphone [client-js/client/client.ts:553-555]()
- `isMicEnabled` - Current microphone state [client-js/client/client.ts:557-559]()

### Camera Control

Similarly for the camera:

- `enableCam(enable: boolean)` - Enable/disable the camera [client-js/client/client.ts:561-563]()
- `isCamEnabled` - Current camera state [client-js/client/client.ts:565-567]()

### Initial Device State

The initial enabled state is controlled via `PipecatClientOptions`:

[client-js/client/client.ts:131-149]() defines the options:
- `enableMic?: boolean` - Default: `true`
- `enableCam?: boolean` - Default: `false`
- `enableScreenShare?: boolean` - Default: `false`

The defaults are applied at [client-js/client/client.ts:348-354]().

**Sources:** [client-js/client/client.ts:553-567](), [client-js/client/client.ts:131-149](), [client-js/client/client.ts:348-354]()

## Screen Sharing

Screen sharing is managed through two members:

- `enableScreenShare(enable: boolean)` - Start/stop screen sharing [client-js/client/client.ts:573-575]()
- `isSharingScreen` - Current screen sharing state [client-js/client/client.ts:577-579]()

Screen share events are distinct from regular camera/mic tracks:

- `onScreenTrackStarted` - Screen track started [client-js/client/client.ts:88-91](), [client-js/client/client.ts:223-226]()
- `onScreenTrackStopped` - Screen track stopped [client-js/client/client.ts:92-95](), [client-js/client/client.ts:227-230]()
- `onScreenShareError` - Screen sharing error [client-js/client/client.ts:96](), [client-js/client/client.ts:231-234]()

**Sources:** [client-js/client/client.ts:573-579](), [client-js/client/client.ts:88-96](), [client-js/client/client.ts:223-234]()

## Media Tracks

The `tracks()` method returns all current media tracks:

[client-js/client/client.ts:569-571]()

The `Tracks` type includes:
- Local audio/video tracks (user's microphone and camera)
- Bot audio/video tracks (remote participant)
- Screen share tracks

Track lifecycle events notify when tracks start or stop:

- `onTrackStarted` - Track started [client-js/client/client.ts:86](), [client-js/client/client.ts:215-218]()
- `onTrackStopped` - Track stopped [client-js/client/client.ts:87](), [client-js/client/client.ts:219-222]()

**Sources:** [client-js/client/client.ts:569-571](), [client-js/client/client.ts:86-87](), [client-js/client/client.ts:215-222]()

## Device Permissions and Errors

### Device Error Types

The `DeviceError` class categorizes device access failures [client-js/rtvi/errors.ts:79-107]():

| Error Type | Description |
|------------|-------------|
| `in-use` | Device is being used by another application |
| `permissions` | User denied device permissions |
| `undefined-mediadevices` | MediaDevices API not available (non-HTTPS context) |
| `not-found` | Requested device not found |
| `constraints` | Device constraints could not be satisfied |
| `unknown` | Unclassified device error |

### Error Handling Pattern

Device errors are reported via the `onDeviceError` callback [client-js/client/client.ts:85](), [client-js/client/client.ts:259-262]():

The `DeviceError` includes:
- `devices: DeviceArray` - Which devices are affected (`cam`, `mic`, `speaker`)
- `type: DeviceErrorType` - Error classification
- `message: string` - Human-readable error description
- `details?: DeviceErrorDetails` - Additional error context

**Sources:** [client-js/rtvi/errors.ts:79-107](), [client-js/client/client.ts:85](), [client-js/client/client.ts:259-262]()

## Device Event Reference

All device-related events and their callback signatures:

| Event Callback | Triggered When | Data Type |
|----------------|----------------|-----------|
| `onAvailableCamsUpdated` | Camera list changes | `MediaDeviceInfo[]` |
| `onAvailableMicsUpdated` | Microphone list changes | `MediaDeviceInfo[]` |
| `onAvailableSpeakersUpdated` | Speaker list changes | `MediaDeviceInfo[]` |
| `onCamUpdated` | Selected camera changes | `MediaDeviceInfo` |
| `onMicUpdated` | Selected microphone changes | `MediaDeviceInfo` |
| `onSpeakerUpdated` | Selected speaker changes | `MediaDeviceInfo` |
| `onDeviceError` | Device access error occurs | `DeviceError` |
| `onTrackStarted` | Media track starts | `MediaStreamTrack, Participant?` |
| `onTrackStopped` | Media track stops | `MediaStreamTrack, Participant?` |
| `onScreenTrackStarted` | Screen share track starts | `MediaStreamTrack, Participant?` |
| `onScreenTrackStopped` | Screen share track stops | `MediaStreamTrack, Participant?` |
| `onScreenShareError` | Screen share fails | `string` |
| `onLocalAudioLevel` | Local audio level changes | `number` |
| `onRemoteAudioLevel` | Remote audio level changes | `number, Participant` |

**Sources:** [client-js/client/client.ts:79-98](), [client-js/rtvi/events.ts:82-90](), [client-js/rtvi/events.ts:154-162]()

## React Integration

### Device Control Hooks

The React client provides hooks for device control:

**`usePipecatClientMediaDevices`** - Complete device management [client-react/README.md:224-268]():
```typescript
const {
  availableCams,      // MediaDeviceInfo[]
  availableMics,      // MediaDeviceInfo[]
  availableSpeakers,  // MediaDeviceInfo[]
  selectedCam,        // MediaDeviceInfo | null
  selectedMic,        // MediaDeviceInfo | null
  selectedSpeaker,    // MediaDeviceInfo | null
  updateCam,          // (deviceId: string) => void
  updateMic,          // (deviceId: string) => void
  updateSpeaker,      // (deviceId: string) => void
} = usePipecatClientMediaDevices();
```

**`usePipecatClientCamControl`** - Camera enable/disable [client-react/README.md:200-210]():
```typescript
const { enableCam, isCamEnabled } = usePipecatClientCamControl();
```

**`usePipecatClientMicControl`** - Microphone enable/disable [client-react/README.md:212-222]():
```typescript
const { enableMic, isMicEnabled } = usePipecatClientMicControl();
```

### Device Control Components

**`PipecatClientCamToggle`** - Headless camera toggle component [client-react/src/PipecatClientCamToggle.tsx:28-57](), [client-react/README.md:96-112]():

Provides render props with `isCamEnabled`, `onClick`, and `disabled` properties.

**`PipecatClientMicToggle`** - Headless microphone toggle component [client-react/src/PipecatClientMicToggle.tsx:28-57](), [client-react/README.md:114-131]():

Provides render props with `isMicEnabled`, `onClick`, and `disabled` properties.

**Sources:** [client-react/README.md:200-268](), [client-react/src/PipecatClientCamToggle.tsx:28-57](), [client-react/src/PipecatClientMicToggle.tsx:28-57]()

## Common Patterns

### Pattern: Device Initialization on Connect

```mermaid
graph TB
    Start["Application Start"]
    CreateClient["Create PipecatClient<br/>with enableMic/enableCam options"]
    Connect["Call startBotAndConnect()"]
    AutoInit["Transport state is 'disconnected'"]
    InitDevices["initDevices() called automatically"]
    EnumDevices["Devices enumerated"]
    Connected["Connection established"]
    
    Start --> CreateClient
    CreateClient --> Connect
    Connect --> AutoInit
    AutoInit --> InitDevices
    InitDevices --> EnumDevices
    EnumDevices --> Connected
```

The client automatically calls `initDevices()` during connection [client-js/client/client.ts:443-444](), [client-js/client/client.ts:466-468]().

**Sources:** [client-js/client/client.ts:443-444](), [client-js/client/client.ts:466-468]()

### Pattern: Pre-Connection Device Setup

For device selection before connecting:

```mermaid
sequenceDiagram
    participant App
    participant Client as PipecatClient
    participant Transport
    
    App->>Client: new PipecatClient(options)
    App->>Client: initDevices()
    Client->>Transport: initDevices()
    Transport-->>Client: onAvailableMicsUpdated(mics)
    Transport-->>Client: onAvailableCamsUpdated(cams)
    Client-->>App: callbacks triggered
    
    App->>Client: getAllMics()
    Client-->>App: MediaDeviceInfo[]
    App->>App: User selects preferred device
    App->>Client: updateMic(selectedDeviceId)
    Client->>Transport: updateMic(selectedDeviceId)
    Transport-->>Client: onMicUpdated(deviceInfo)
    
    App->>Client: startBotAndConnect(params)
```

This pattern allows device selection UI before establishing the bot connection.

**Sources:** [client-js/client/client.ts:372-375](), [client-js/client/client.ts:541-543]()

### Pattern: Runtime Device Switching

Device changes during an active session trigger immediate updates:

[client-js/client/client.ts:541-551]() show the update methods that can be called while connected.

The transport handles the media stream replacement, and callbacks notify the application of the change [client-js/client/client.ts:247-258]().

**Sources:** [client-js/client/client.ts:541-551](), [client-js/client/client.ts:247-258]()

### Pattern: Error Recovery

When device errors occur, applications should handle them via the `onDeviceError` callback:

[client-js/client/client.ts:259-262]() shows the error callback integration.

Recovery strategies depend on the error type [client-js/rtvi/errors.ts:80-86]():
- **`permissions`**: Prompt user to grant permissions
- **`in-use`**: Ask user to close other applications
- **`not-found`**: Display device selector with available devices
- **`undefined-mediadevices`**: Inform user HTTPS is required

**Sources:** [client-js/client/client.ts:259-262](), [client-js/rtvi/errors.ts:80-107]()

## Troubleshooting

### Devices Not Enumerated

If device lists are empty:
1. Ensure `initDevices()` was called or connection was established
2. Check browser permissions (browsers hide device labels until permission granted)
3. Verify HTTPS is used (required for `navigator.mediaDevices`)

### Device Selection Not Working

If `updateMic()` or `updateCam()` doesn't work:
1. Verify the device ID matches an enumerated device
2. Check that the device isn't in use by another application
3. Listen for `onDeviceError` events for failure details

### Audio Not Playing

If bot audio isn't heard:
1. Check that `PipecatClientAudio` component is rendered (React) or audio element is connected to bot track
2. Verify speaker selection with `selectedSpeaker` property
3. Check browser audio permissions and speaker output device

**Sources:** [client-react/src/PipecatClientAudio.tsx:13-43](), [client-js/client/client.ts:537-539]()

---

# Page: Handling Events and Messages

# Handling Events and Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-js/CHANGELOG.md](client-js/CHANGELOG.md)
- [client-js/client/client.ts](client-js/client/client.ts)
- [client-js/rtvi/errors.ts](client-js/rtvi/errors.ts)
- [client-js/rtvi/events.ts](client-js/rtvi/events.ts)
- [client-js/rtvi/messages.ts](client-js/rtvi/messages.ts)
- [client-react/src/PipecatClientAudio.tsx](client-react/src/PipecatClientAudio.tsx)
- [client-react/src/PipecatClientCamToggle.tsx](client-react/src/PipecatClientCamToggle.tsx)
- [client-react/src/PipecatClientMicToggle.tsx](client-react/src/PipecatClientMicToggle.tsx)

</details>



This document explains how to subscribe to events, handle messages from the bot, and send messages to the bot using the Pipecat client libraries. It covers the event system architecture, message types, and common patterns for building reactive applications that respond to bot interactions.

For information about the connection lifecycle and authentication flow, see [Connection and Authentication](#4.2). For details about the RTVI protocol message structure, see [RTVI Protocol](#2.4).

---

## Overview

The Pipecat client uses a bidirectional communication pattern:

- **Events** flow from the bot to your application (e.g., transcription updates, TTS output, state changes)
- **Messages** can be sent from your application to the bot (e.g., text input, custom commands)
- **Function Calls** allow the bot to invoke client-side handlers and receive results

The event system supports two patterns:
1. **Callback-based**: Pass handler functions in `PipecatClientOptions.callbacks`
2. **Event emitter-based**: Use `.on()` and `.off()` for dynamic subscriptions

Both patterns are functionally equivalent and can be used interchangeably or together.

**Sources:** [client-js/client/client.ts:154-361](), [client-js/rtvi/events.ts:1-167]()

---

## Event System Architecture

The `PipecatClient` extends an event emitter and wraps all callbacks to emit events simultaneously. This dual pattern allows both functional programming (callbacks) and reactive programming (event listeners).

### Dual Callback and Event Pattern

```mermaid
flowchart TB
    Transport["Transport Layer"]
    HandleMessage["handleMessage()"]
    Callback["Callback Function<br/>(e.g., onBotReady)"]
    EventEmit["EventEmitter.emit()<br/>(e.g., RTVIEvent.BotReady)"]
    AppCallback["Application Callback"]
    AppListener["Application Event Listener"]
    
    Transport -->|"RTVIMessage"| HandleMessage
    HandleMessage -->|"processes"| Callback
    HandleMessage -->|"processes"| EventEmit
    
    Callback --> AppCallback
    EventEmit --> AppListener
    
    AppCallback -.->|"same data"| AppListener
```

**Sources:** [client-js/client/client.ts:154-361](), [client-js/rtvi/events.ts:21-90]()

### Event Flow Through PipecatClient

```mermaid
sequenceDiagram
    participant T as Transport
    participant C as PipecatClient
    participant D as MessageDispatcher
    participant CB as Callback Handler
    participant EE as EventEmitter
    participant App as Application
    
    T->>C: handleMessage(RTVIMessage)
    C->>C: switch on message.type
    
    alt Message Type Routing
        C->>CB: callbacks.onBotReady?.(data)
        CB->>App: invoke callback
        C->>EE: emit(RTVIEvent.BotReady, data)
        EE->>App: notify listeners
    else Request/Response Pattern
        C->>D: resolve(message) or reject(message)
        D->>App: resolve Promise
    else Function Call
        C->>C: _functionCallCallbacks[name]
        C->>App: invoke registered handler
        C->>CB: callbacks.onLLMFunctionCall?.(data)
        C->>EE: emit(RTVIEvent.LLMFunctionCall, data)
    end
```

**Sources:** [client-js/client/client.ts:670-805](), [client-js/client/client.ts:175-345]()

---

## Event Categories

Events are organized into categories based on their purpose. The `RTVIEvent` enum defines all available events.

| Category | Events | Data Type |
|----------|--------|-----------|
| **Connection State** | `Connected`, `Disconnected`, `TransportStateChanged` | `TransportState` |
| **Bot Lifecycle** | `BotStarted`, `BotConnected`, `BotReady`, `BotDisconnected` | `BotReadyData`, `Participant` |
| **Voice Activity** | `UserStartedSpeaking`, `UserStoppedSpeaking`, `BotStartedSpeaking`, `BotStoppedSpeaking` | none |
| **Transcription** | `UserTranscript`, `BotOutput`, `BotTranscript` (deprecated) | `TranscriptData`, `BotOutputData` |
| **LLM** | `BotLlmText`, `BotLlmStarted`, `BotLlmStopped`, `LLMFunctionCall`, `BotLlmSearchResponse` | `BotLLMTextData`, `LLMFunctionCallData` |
| **TTS** | `BotTtsText`, `BotTtsStarted`, `BotTtsStopped` | `BotTTSTextData` |
| **Media Tracks** | `TrackStarted`, `TrackStopped`, `ScreenTrackStarted`, `ScreenTrackStopped` | `MediaStreamTrack`, `Participant` |
| **Media Devices** | `AvailableCamsUpdated`, `MicUpdated`, `CamUpdated`, `SpeakerUpdated`, `DeviceError` | `MediaDeviceInfo[]`, `DeviceError` |
| **Audio Levels** | `LocalAudioLevel`, `RemoteAudioLevel` | `number` |
| **Messages** | `ServerMessage`, `MessageError`, `Error` | `any`, `RTVIMessage` |
| **Metrics** | `Metrics` | `PipecatMetricsData` |

**Sources:** [client-js/rtvi/events.ts:21-90](), [client-js/client/client.ts:60-117]()

---

## Subscribing to Events

### Using Callbacks (Constructor)

Pass callback functions when creating the client:

```typescript
const client = new PipecatClient({
  transport: myTransport,
  callbacks: {
    onBotReady: (data: BotReadyData) => {
      console.log('Bot ready:', data.version);
    },
    onUserTranscript: (data: TranscriptData) => {
      console.log('User said:', data.text);
    },
    onBotLlmText: (data: BotLLMTextData) => {
      console.log('Bot thinking:', data.text);
    },
    onBotOutput: (data: BotOutputData) => {
      console.log('Bot output:', data.text, 'Spoken:', data.spoken);
    },
    onError: (message: RTVIMessage) => {
      const errorData = message.data as ErrorData;
      console.error('Error:', errorData.message);
      if (errorData.fatal) {
        // Handle fatal errors
      }
    }
  }
});
```

**Sources:** [client-js/client/client.ts:119-150](), [client-js/client/client.ts:165-361]()

### Using Event Listeners

Subscribe dynamically using the event emitter pattern:

```typescript
// Subscribe to events
client.on(RTVIEvent.BotReady, (data: BotReadyData) => {
  console.log('Bot ready:', data.version);
});

client.on(RTVIEvent.BotOutput, (data: BotOutputData) => {
  console.log('Bot output:', data.text);
});

// Unsubscribe
const handler = (data: BotLLMTextData) => {
  console.log(data.text);
};
client.on(RTVIEvent.BotLlmText, handler);
client.off(RTVIEvent.BotLlmText, handler);
```

**Sources:** [client-js/client/client.ts:154-361](), [client-js/rtvi/events.ts:92-162]()

### In React Components

Use the `useRTVIClientEvent` hook to subscribe within React components:

```typescript
import { RTVIEvent } from '@pipecat-ai/client-js';
import { useRTVIClientEvent } from '@pipecat-ai/client-react';

function MyComponent() {
  useRTVIClientEvent(RTVIEvent.BotOutput, (data: BotOutputData) => {
    console.log('Bot output:', data.text);
  });

  useRTVIClientEvent(RTVIEvent.BotStartedSpeaking, () => {
    console.log('Bot started speaking');
  });

  return <div>...</div>;
}
```

The hook automatically handles subscription and cleanup.

**Sources:** [client-react/src/PipecatClientAudio.tsx:28-35]()

---

## Message Types and Handlers

The `handleMessage()` method routes incoming messages based on their type. Each `RTVIMessageType` triggers specific callbacks and events.

### Message Type Routing

```mermaid
flowchart LR
    subgraph "Message Handler Switch"
        HandleMsg["handleMessage(RTVIMessage)"]
        
        HandleMsg -->|"BOT_READY"| BotReady["onBotReady callback<br/>RTVIEvent.BotReady"]
        HandleMsg -->|"BOT_OUTPUT"| BotOutput["onBotOutput callback<br/>RTVIEvent.BotOutput"]
        HandleMsg -->|"BOT_LLM_TEXT"| LlmText["onBotLlmText callback<br/>RTVIEvent.BotLlmText"]
        HandleMsg -->|"BOT_TTS_TEXT"| TtsText["onBotTtsText callback<br/>RTVIEvent.BotTtsText"]
        HandleMsg -->|"USER_TRANSCRIPTION"| UserTx["onUserTranscript callback<br/>RTVIEvent.UserTranscript"]
        HandleMsg -->|"LLM_FUNCTION_CALL"| FuncCall["registerFunctionCallHandler<br/>onLLMFunctionCall<br/>RTVIEvent.LLMFunctionCall"]
        HandleMsg -->|"SERVER_RESPONSE"| ServerResp["MessageDispatcher.resolve()"]
        HandleMsg -->|"ERROR_RESPONSE"| ErrorResp["MessageDispatcher.reject()<br/>onMessageError"]
        HandleMsg -->|"ERROR"| Error["onError callback<br/>RTVIEvent.Error<br/>(disconnect if fatal)"]
    end
```

**Sources:** [client-js/client/client.ts:670-805]()

### Common Message Handlers

#### Bot Ready

Fired when the bot signals it is ready to receive messages:

```typescript
// Message type: RTVIMessageType.BOT_READY
onBotReady: (data: BotReadyData) => {
  console.log('Bot version:', data.version);
  console.log('Bot info:', data.about);
}
```

**Sources:** [client-js/client/client.ts:674-687]()

#### Bot Output (New in v1.5.0)

The preferred way to receive bot output. Provides aggregated text with metadata:

```typescript
// Message type: RTVIMessageType.BOT_OUTPUT
onBotOutput: (data: BotOutputData) => {
  console.log('Text:', data.text);
  console.log('Was spoken:', data.spoken);
  console.log('Aggregated by:', data.aggregated_by); // "sentence" | "word"
}
```

The `botOutput` event provides:
- `text`: The output text
- `spoken`: Whether the text was actually spoken (may be false if TTS is skipped)
- `aggregated_by`: How the text was aggregated (e.g., "sentence", "word", or custom values like "code", "url")

**Sources:** [client-js/CHANGELOG.md:20-29](), [client-js/client/client.ts:718-720](), [client-js/rtvi/messages.ts:129-133]()

#### Bot Transcription (Deprecated)

```typescript
// Message type: RTVIMessageType.BOT_TRANSCRIPTION
// DEPRECATED: Use onBotOutput instead
onBotTranscript: (data: BotLLMTextData) => {
  console.log('Bot transcript:', data.text);
}
```

**Sources:** [client-js/CHANGELOG.md:32-34](), [client-js/client/client.ts:311-320]()

#### LLM Text Streaming

Receive individual tokens as they are generated:

```typescript
// Message type: RTVIMessageType.BOT_LLM_TEXT
onBotLlmText: (data: BotLLMTextData) => {
  // Stream each token
  process.stdout.write(data.text);
}
```

**Sources:** [client-js/client/client.ts:726-728]()

#### TTS Text Output

Receive words as they are spoken:

```typescript
// Message type: RTVIMessageType.BOT_TTS_TEXT
onBotTtsText: (data: BotTTSTextData) => {
  console.log('Speaking word:', data.text);
}
```

**Sources:** [client-js/client/client.ts:735-737]()

#### User Transcription

```typescript
// Message type: RTVIMessageType.USER_TRANSCRIPTION
onUserTranscript: (data: TranscriptData) => {
  console.log('User said:', data.text);
  console.log('Is final:', data.final);
  console.log('Timestamp:', data.timestamp);
}
```

**Sources:** [client-js/client/client.ts:713-716]()

#### Error Handling

```typescript
// Message type: RTVIMessageType.ERROR
onError: (message: RTVIMessage) => {
  const data = message.data as ErrorData;
  console.error('Error:', data.message);
  
  if (data.fatal) {
    // Fatal errors trigger automatic disconnect
    // Handle cleanup here
  }
}
```

**Sources:** [client-js/client/client.ts:181-194](), [client-js/client/client.ts:689-691]()

---

## Sending Messages to the Bot

### Send and Forget (Client Message)

Use `sendClientMessage()` to send a message without waiting for a response:

```typescript
// Message type: RTVIMessageType.CLIENT_MESSAGE
client.sendClientMessage('custom-action', {
  param1: 'value1',
  param2: 42
});
```

**Sources:** [client-js/client/client.ts:589-597]()

### Request and Response (Client Request)

Use `sendClientRequest()` to send a message and await a response:

```typescript
// Message type: RTVIMessageType.CLIENT_MESSAGE with response
try {
  const response = await client.sendClientRequest(
    'get-data',
    { query: 'user-info' },
    5000 // optional timeout in ms
  );
  console.log('Response:', response);
} catch (error) {
  console.error('Request failed:', error);
}
```

The response is handled by the `MessageDispatcher` which correlates requests with responses.

**Sources:** [client-js/client/client.ts:606-620]()

### Send Text (Preferred for User Input)

Use `sendText()` to send user text input to the bot:

```typescript
// Message type: RTVIMessageType.SEND_TEXT
await client.sendText('Hello, bot!', {
  run_immediately: true,    // Process immediately (default: true)
  audio_response: true      // Generate audio response (default: true)
});
```

This method replaces the deprecated `appendToContext()` method.

**Sources:** [client-js/CHANGELOG.md:51-55](), [client-js/client/client.ts:650-658]()

### Deprecated: Append to Context

```typescript
// DEPRECATED: Use sendText() instead
await client.appendToContext({
  role: 'user',
  content: 'Hello, bot!',
  run_immediately: true
});
```

**Sources:** [client-js/client/client.ts:637-648]()

---

## Function Call Pattern

The function call pattern enables the bot to invoke client-side handlers and receive results automatically.

### Function Call Flow

```mermaid
sequenceDiagram
    participant Bot as Bot (Server)
    participant Transport as Transport
    participant Client as PipecatClient
    participant Handler as Registered Handler
    participant Generic as Generic Listener
    
    Bot->>Transport: LLM_FUNCTION_CALL message
    Transport->>Client: handleMessage()
    
    rect rgb(240, 240, 240)
        Note over Client: Check for registered handler
        Client->>Handler: fc(params).then()
        Handler-->>Client: return result
        
        alt Result is defined
            Client->>Transport: LLM_FUNCTION_CALL_RESULT
            Transport->>Bot: Send result
        else Result is null/undefined
            Note over Client: No result message sent
        end
    end
    
    rect rgb(240, 240, 240)
        Note over Client: Emit generic event
        Client->>Generic: onLLMFunctionCall(data)
        Client->>Generic: emit(RTVIEvent.LLMFunctionCall)
    end
```

**Sources:** [client-js/client/client.ts:753-792]()

### Registering Function Handlers

```typescript
// Register a handler for a specific function
client.registerFunctionCallHandler('get_weather', async (params) => {
  console.log('Function:', params.functionName);
  console.log('Arguments:', params.arguments);
  
  // Perform the function logic
  const weather = await fetchWeather(params.arguments.location);
  
  // Return result (will be sent automatically)
  return {
    temperature: weather.temp,
    conditions: weather.conditions
  };
});

// Register another handler
client.registerFunctionCallHandler('calculate', async (params) => {
  const { operation, a, b } = params.arguments;
  
  switch (operation) {
    case 'add': return { result: a + b };
    case 'multiply': return { result: a * b };
    default: return { error: 'Unknown operation' };
  }
});
```

**Sources:** [client-js/client/client.ts:622-627]()

### Function Call Data Structure

```typescript
// Inbound: RTVIMessageType.LLM_FUNCTION_CALL
type LLMFunctionCallData = {
  function_name: string;
  tool_call_id: string;
  args: Record<string, unknown>;
};

// Outbound: RTVIMessageType.LLM_FUNCTION_CALL_RESULT
type LLMFunctionCallResultResponse = {
  function_name: string;
  tool_call_id: string;
  args: Record<string, unknown>;
  result: Record<string, unknown> | string;
};
```

**Sources:** [client-js/rtvi/messages.ts:170-183]()

### Generic Function Call Listener

For cases where you need full control or don't want automatic result handling:

```typescript
// This receives ALL function calls, regardless of registration
client.on(RTVIEvent.LLMFunctionCall, (data: LLMFunctionCallData) => {
  console.log('Function call:', data.function_name);
  
  // Manual result handling
  client.sendClientMessage('llm-function-call-result', {
    function_name: data.function_name,
    tool_call_id: data.tool_call_id,
    arguments: data.args,
    result: { /* your result */ }
  });
});
```

**Sources:** [client-js/client/client.ts:785-791]()

### Unregistering Handlers

```typescript
// Unregister a specific handler
client.unregisterFunctionCallHandler('get_weather');

// Unregister all handlers
client.unregisterAllFunctionCallHandlers();
```

**Sources:** [client-js/client/client.ts:629-635]()

---

## Request/Response Correlation

The `MessageDispatcher` handles asynchronous request/response patterns by correlating messages based on their IDs.

### Message Dispatcher Architecture

```mermaid
flowchart TB
    subgraph "MessageDispatcher"
        Dispatch["dispatch(data, type, timeout)"]
        Queue["Pending Request Queue<br/>Map&lt;id, Promise&gt;"]
        Resolve["resolve(message)"]
        Reject["reject(message)"]
    end
    
    subgraph "Client"
        SendReq["sendClientRequest()"]
        HandleMsg["handleMessage()"]
    end
    
    SendReq -->|"creates Promise"| Dispatch
    Dispatch -->|"stores"| Queue
    Dispatch -->|"sends"| Transport["transport.sendMessage()"]
    
    Transport -->|"SERVER_RESPONSE"| HandleMsg
    Transport -->|"ERROR_RESPONSE"| HandleMsg
    
    HandleMsg -->|"message.id match"| Resolve
    HandleMsg -->|"message.id match"| Reject
    
    Resolve -->|"fulfills"| Queue
    Reject -->|"rejects"| Queue
    
    Queue -->|"returns"| SendReq
```

**Sources:** [client-js/client/dispatcher.ts]() (referenced), [client-js/client/client.ts:491-493]()

### Timeout Handling

Each request can have a custom timeout. If no response is received within the timeout period, the promise is rejected:

```typescript
try {
  const response = await client.sendClientRequest(
    'slow-operation',
    { data: 'xyz' },
    10000 // 10 second timeout
  );
} catch (error) {
  // Timeout or error response
  console.error('Request failed:', error);
}
```

**Sources:** [client-js/client/client.ts:606-620]()

---

## React Integration Patterns

### Using Events in React Components

The `useRTVIClientEvent` hook simplifies event handling in React:

```typescript
import { RTVIEvent } from '@pipecat-ai/client-js';
import { useRTVIClientEvent } from '@pipecat-ai/client-react';
import { useState } from 'react';

function TranscriptDisplay() {
  const [transcript, setTranscript] = useState('');
  
  useRTVIClientEvent(
    RTVIEvent.BotOutput,
    (data: BotOutputData) => {
      if (data.aggregated_by === 'sentence') {
        setTranscript(prev => prev + data.text + ' ');
      }
    }
  );
  
  return <div>{transcript}</div>;
}
```

**Sources:** [client-react/src/PipecatClientAudio.tsx:28-35]()

### Example: Audio Player Component

The `PipecatClientAudio` component demonstrates event-driven audio handling:

```typescript
export const PipecatClientAudio = () => {
  const botAudioRef = useRef<HTMLAudioElement>(null);
  const botAudioTrack = usePipecatClientMediaTrack("audio", "bot");

  // Update audio track
  useEffect(() => {
    if (!botAudioRef.current || !botAudioTrack) return;
    botAudioRef.current.srcObject = new MediaStream([botAudioTrack]);
  }, [botAudioTrack]);

  // Handle speaker changes
  useRTVIClientEvent(
    RTVIEvent.SpeakerUpdated,
    useCallback((speaker: MediaDeviceInfo) => {
      if (!botAudioRef.current) return;
      if (typeof botAudioRef.current.setSinkId !== "function") return;
      botAudioRef.current.setSinkId(speaker.deviceId);
    }, [])
  );

  return <audio ref={botAudioRef} autoPlay />;
};
```

**Sources:** [client-react/src/PipecatClientAudio.tsx:13-43]()

---

## Common Event Handling Patterns

### Pattern: Conversation State Machine

Track conversation state based on events:

```typescript
enum ConversationState {
  IDLE = 'idle',
  LISTENING = 'listening',
  THINKING = 'thinking',
  SPEAKING = 'speaking'
}

let state = ConversationState.IDLE;

client.on(RTVIEvent.UserStartedSpeaking, () => {
  state = ConversationState.LISTENING;
});

client.on(RTVIEvent.UserStoppedSpeaking, () => {
  state = ConversationState.IDLE;
});

client.on(RTVIEvent.BotLlmStarted, () => {
  state = ConversationState.THINKING;
});

client.on(RTVIEvent.BotStartedSpeaking, () => {
  state = ConversationState.SPEAKING;
});

client.on(RTVIEvent.BotStoppedSpeaking, () => {
  state = ConversationState.IDLE;
});
```

**Sources:** [client-js/rtvi/events.ts:21-67]()

### Pattern: Streaming LLM Display

Display LLM output as it streams:

```typescript
let currentText = '';

client.on(RTVIEvent.BotLlmStarted, () => {
  currentText = '';
  updateDisplay('');
});

client.on(RTVIEvent.BotLlmText, (data: BotLLMTextData) => {
  currentText += data.text;
  updateDisplay(currentText);
});

client.on(RTVIEvent.BotLlmStopped, () => {
  console.log('Final text:', currentText);
});
```

**Sources:** [client-js/client/client.ts:726-733]()

### Pattern: Karaoke-style Word Highlighting

Use `BotOutput` events with word-level aggregation:

```typescript
const sentences: string[] = [];
let currentWordIndex = 0;

client.on(RTVIEvent.BotOutput, (data: BotOutputData) => {
  if (data.aggregated_by === 'sentence') {
    // Add complete sentence
    sentences.push(data.text);
    renderSentences(sentences);
  } else if (data.aggregated_by === 'word') {
    // Highlight current word being spoken
    highlightWord(currentWordIndex);
    currentWordIndex++;
  }
});
```

**Sources:** [client-js/CHANGELOG.md:20-29]()

### Pattern: Error Recovery

Handle errors gracefully:

```typescript
client.on(RTVIEvent.Error, (message: RTVIMessage) => {
  const data = message.data as ErrorData;
  
  if (data.fatal) {
    // Fatal error - connection will be dropped
    showErrorDialog('Connection lost: ' + data.message);
    // Optionally attempt reconnection
    setTimeout(() => reconnect(), 5000);
  } else {
    // Non-fatal error - show warning
    showWarning(data.message);
  }
});

client.on(RTVIEvent.DeviceError, (error: DeviceError) => {
  if (error.type === 'permissions') {
    showPermissionDialog(error.devices);
  } else if (error.type === 'in-use') {
    showDeviceInUseWarning(error.devices);
  }
});
```

**Sources:** [client-js/client/client.ts:181-194](), [client-js/rtvi/errors.ts:92-107]()

### Pattern: Metrics Monitoring

Track bot performance:

```typescript
client.on(RTVIEvent.Metrics, (data: PipecatMetricsData) => {
  if (data.ttfb) {
    // Time to first byte metrics
    data.ttfb.forEach(metric => {
      console.log(`${metric.processor}: ${metric.value}ms`);
    });
  }
  
  if (data.processing) {
    // Processing time metrics
    data.processing.forEach(metric => {
      console.log(`${metric.processor}: ${metric.value}ms`);
    });
  }
  
  if (data.characters) {
    // Character count metrics
    data.characters.forEach(metric => {
      console.log(`${metric.processor}: ${metric.value} chars`);
    });
  }
});
```

**Sources:** [client-js/client/client.ts:744-747](), [client-js/rtvi/messages.ts:106-115]()

---

## Server Messages

Custom server-to-client messaging:

```typescript
// Receive custom messages from the bot
client.on(RTVIEvent.ServerMessage, (data: any) => {
  console.log('Custom message from server:', data);
  
  // Handle custom message types
  if (data.type === 'notification') {
    showNotification(data.message);
  } else if (data.type === 'state-update') {
    updateApplicationState(data.state);
  }
});
```

**Sources:** [client-js/client/client.ts:748-751]()

---

## Summary

The event and message system provides:

- **Dual patterns**: Callbacks or event listeners for flexibility
- **Comprehensive events**: Connection, lifecycle, transcription, LLM, TTS, media, and device events
- **Bidirectional messaging**: Send messages with or without responses
- **Function calling**: Automatic handler invocation and result sending
- **React integration**: Hooks for easy component integration
- **Error handling**: Fatal and non-fatal error patterns

This architecture enables building reactive, real-time voice and video applications with clear separation of concerns and flexible integration patterns.

**Sources:** [client-js/client/client.ts:154-805](), [client-js/rtvi/events.ts:1-167](), [client-js/rtvi/messages.ts:1-249]()

---

# Page: React Integration Patterns

# React Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-react/README.md](client-react/README.md)
- [client-react/src/PipecatClientProvider.tsx](client-react/src/PipecatClientProvider.tsx)
- [client-react/src/PipecatClientState.tsx](client-react/src/PipecatClientState.tsx)
- [client-react/src/index.ts](client-react/src/index.ts)
- [client-react/src/usePipecatClientCamControl.ts](client-react/src/usePipecatClientCamControl.ts)
- [client-react/src/usePipecatClientMediaDevices.ts](client-react/src/usePipecatClientMediaDevices.ts)
- [client-react/src/usePipecatClientMicControl.ts](client-react/src/usePipecatClientMicControl.ts)
- [client-react/src/usePipecatClientTransportState.ts](client-react/src/usePipecatClientTransportState.ts)

</details>



This page documents best practices and common patterns when using the `@pipecat-ai/client-react` library. It covers component hierarchy, state management, custom hooks, performance optimization, and common implementation patterns for building React applications with Pipecat.

## Provider Setup and Component Hierarchy

The React client uses a provider-based architecture to make the `PipecatClient` instance and event system available throughout your component tree.

### Provider Architecture

Title: PipecatClientProvider Architecture

```mermaid
graph TB
    subgraph "Application Root"
        App["Application"]
    end
    
    subgraph "Provider Layer"
        PipecatProvider["PipecatClientProvider<br/>(client instance)"]
        JotaiProvider["JotaiProvider<br/>(state management)"]
        EventContext["RTVIEventContext<br/>(event system)"]
        StateProvider["PipecatClientStateProvider<br/>(media & transport state)"]
    end
    
    subgraph "State Contexts"
        ClientContext["PipecatClientContext"]
        CamContext["PipecatClientCamStateContext"]
        MicContext["PipecatClientMicStateContext"]
        ScreenContext["PipecatClientScreenShareStateContext"]
        TransportContext["PipecatClientTransportStateContext"]
    end
    
    subgraph "Consumer Components"
        CustomComp["Custom Components<br/>(hooks)"]
        Audio["PipecatClientAudio"]
        Video["PipecatClientVideo"]
        Controls["Control Components"]
    end
    
    App --> PipecatProvider
    PipecatProvider --> JotaiProvider
    JotaiProvider --> ClientContext
    ClientContext --> EventContext
    EventContext --> StateProvider
    StateProvider --> CamContext
    StateProvider --> MicContext
    StateProvider --> ScreenContext
    StateProvider --> TransportContext
    
    CamContext --> CustomComp
    MicContext --> CustomComp
    ScreenContext --> CustomComp
    TransportContext --> CustomComp
    ClientContext --> CustomComp
    
    CamContext --> Audio
    MicContext --> Video
    TransportContext --> Controls
```

Sources: [client-react/src/PipecatClientProvider.tsx:39-124](), [client-react/src/PipecatClientState.tsx:49-120]()

### Basic Provider Setup

The minimal setup requires creating a `PipecatClient` instance and wrapping your application with `PipecatClientProvider`:

```typescript
import { PipecatClient } from "@pipecat-ai/client-js";
import { PipecatClientProvider, PipecatClientAudio } from "@pipecat-ai/client-react";
import { DailyTransport } from "@pipecat-ai/daily-transport";

// Create client instance
const client = new PipecatClient({
  transport: new DailyTransport(),
  enableMic: true,
  enableCam: false,
});

// Wrap application
function App() {
  return (
    <PipecatClientProvider client={client}>
      <MyApplication />
      <PipecatClientAudio />
    </PipecatClientProvider>
  );
}
```

Sources: [client-react/README.md:18-32](), [README.md:86-114]()

### Custom Jotai Store Configuration

The provider accepts an optional Jotai store for advanced state management scenarios:

```typescript
import { createStore } from "jotai";
import { PipecatClientProvider } from "@pipecat-ai/client-react";

const customStore = createStore();

function App() {
  return (
    <PipecatClientProvider client={client} jotaiStore={customStore}>
      <MyApplication />
    </PipecatClientProvider>
  );
}
```

Sources: [client-react/src/PipecatClientProvider.tsx:24-27](), [client-react/src/PipecatClientProvider.tsx:41]()

## State Management Patterns

The React client provides multiple context providers for managing different aspects of application state.

### State Provider Architecture

Title: PipecatClientStateProvider Internal Architecture

```mermaid
graph TB
    subgraph "PipecatClientStateProvider"
        Component["PipecatClientStateProvider<br/>React.FC"]
        
        subgraph "State Hooks"
            CamState["useState<br/>(isCamEnabled)"]
            MicState["useState<br/>(isMicEnabled)"]
            ScreenState["useState<br/>(isScreenShareEnabled)"]
            TransportState["useState<br/>(transportState)"]
        end
        
        subgraph "Event Listeners"
            TransportEvent["useRTVIClientEvent<br/>(TransportStateChanged)"]
            ScreenStartEvent["useRTVIClientEvent<br/>(ScreenTrackStarted)"]
            ScreenStopEvent["useRTVIClientEvent<br/>(ScreenTrackStopped)"]
        end
        
        subgraph "Callbacks"
            EnableCam["enableCam(enabled)"]
            EnableMic["enableMic(enabled)"]
            EnableScreen["enableScreenShare(enabled)"]
        end
    end
    
    Component --> CamState
    Component --> MicState
    Component --> ScreenState
    Component --> TransportState
    
    TransportEvent --> TransportState
    TransportEvent --> CamState
    TransportEvent --> MicState
    TransportEvent --> ScreenState
    
    ScreenStartEvent --> ScreenState
    ScreenStopEvent --> ScreenState
    
    EnableCam --> CamState
    EnableMic --> MicState
    EnableScreen --> ScreenState
```

Sources: [client-react/src/PipecatClientState.tsx:49-120]()

### Context Providers and Their Responsibilities

The React client exposes multiple contexts for different aspects of state:

| Context | Purpose | Provided Values |
|---------|---------|----------------|
| `PipecatClientContext` | Core client instance | `{ client?: PipecatClient }` |
| `RTVIEventContext` | Event subscription system | `{ on, off }` |
| `PipecatClientCamStateContext` | Camera control state | `{ enableCam, isCamEnabled }` |
| `PipecatClientMicStateContext` | Microphone control state | `{ enableMic, isMicEnabled }` |
| `PipecatClientScreenShareStateContext` | Screen share state | `{ enableScreenShare, isScreenShareEnabled }` |
| `PipecatClientTransportStateContext` | Transport connection state | `TransportState` |

Sources: [client-react/src/PipecatClientState.tsx:13-47](), [client-react/src/PipecatClientProvider.tsx:31-33]()

### Jotai Integration for Device State

The React client uses Jotai atoms for managing media device state. This allows for efficient, granular state updates:

```typescript
// Internal atom definitions in usePipecatClientMediaDevices
const availableMicsAtom = atom<MediaDeviceInfo[]>([]);
const availableCamsAtom = atom<MediaDeviceInfo[]>([]);
const availableSpeakersAtom = atom<MediaDeviceInfo[]>([]);
const selectedMicAtom = atom<OptionalMediaDeviceInfo>({});
const selectedCamAtom = atom<OptionalMediaDeviceInfo>({});
const selectedSpeakerAtom = atom<OptionalMediaDeviceInfo>({});
```

These atoms are automatically updated via event listeners in `usePipecatClientMediaDevices`:

Sources: [client-react/src/usePipecatClientMediaDevices.ts:16-21](), [client-react/src/usePipecatClientMediaDevices.ts:58-105]()

## Hook Usage Patterns

The React client provides several hooks for accessing client functionality and state.

### Core Hooks Overview

Title: Hook Dependencies and Usage

```mermaid
graph TB
    subgraph "Core Hooks"
        UseClient["usePipecatClient()"]
        UseEvent["useRTVIClientEvent(event, handler)"]
    end
    
    subgraph "State Hooks"
        UseCam["usePipecatClientCamControl()"]
        UseMic["usePipecatClientMicControl()"]
        UseScreen["usePipecatClientScreenShareControl()"]
        UseTransport["usePipecatClientTransportState()"]
    end
    
    subgraph "Media Hooks"
        UseDevices["usePipecatClientMediaDevices()"]
        UseTrack["usePipecatClientMediaTrack(type, participant)"]
    end
    
    UseClient -.->|"provides client to"| UseDevices
    UseClient -.->|"enables"| UseEvent
    
    UseCam -.->|"uses"| PipecatClientCamStateContext
    UseMic -.->|"uses"| PipecatClientMicStateContext
    UseScreen -.->|"uses"| PipecatClientScreenShareStateContext
    UseTransport -.->|"uses"| PipecatClientTransportStateContext
    
    PipecatClientCamStateContext["PipecatClientCamStateContext"]
    PipecatClientMicStateContext["PipecatClientMicStateContext"]
    PipecatClientScreenShareStateContext["PipecatClientScreenShareStateContext"]
    PipecatClientTransportStateContext["PipecatClientTransportStateContext"]
```

Sources: [client-react/src/index.ts:1-39]()

### usePipecatClient Hook

This hook provides access to the core `PipecatClient` instance. It should be used when you need direct access to client methods:

```typescript
import { usePipecatClient } from "@pipecat-ai/client-react";

function MyComponent() {
  const client = usePipecatClient();
  
  const handleConnect = async () => {
    await client?.startBotAndConnect({
      endpoint: "https://your-server.com/connect"
    });
  };
  
  return <button onClick={handleConnect}>Connect</button>;
}
```

Sources: [client-react/README.md:163-173]()

### useRTVIClientEvent Hook

This hook subscribes to RTVI events. Always wrap handlers with `useCallback` to prevent unnecessary re-subscriptions:

```typescript
import { useCallback } from "react";
import { RTVIEvent, TransportState } from "@pipecat-ai/client-js";
import { useRTVIClientEvent } from "@pipecat-ai/client-react";

function EventListener() {
  useRTVIClientEvent(
    RTVIEvent.TransportStateChanged,
    useCallback((transportState: TransportState) => {
      console.log("Transport state changed to", transportState);
    }, [])
  );
  
  useRTVIClientEvent(
    RTVIEvent.BotReady,
    useCallback(() => {
      console.log("Bot is ready!");
    }, [])
  );
}
```

Sources: [client-react/README.md:175-198]()

### Media Control Hooks

Title: Media Control Hook Usage

```mermaid
graph LR
    subgraph "Component"
        UseCam["usePipecatClientCamControl()"]
        UseMic["usePipecatClientMicControl()"]
    end
    
    subgraph "Returned Values"
        CamEnabled["isCamEnabled: boolean"]
        CamEnable["enableCam(enabled)"]
        MicEnabled["isMicEnabled: boolean"]
        MicEnable["enableMic(enabled)"]
    end
    
    subgraph "State Contexts"
        CamContext["PipecatClientCamStateContext"]
        MicContext["PipecatClientMicStateContext"]
    end
    
    UseCam --> CamEnabled
    UseCam --> CamEnable
    UseMic --> MicEnabled
    UseMic --> MicEnable
    
    CamContext -.->|"provides"| CamEnabled
    CamContext -.->|"provides"| CamEnable
    MicContext -.->|"provides"| MicEnabled
    MicContext -.->|"provides"| MicEnable
```

Sources: [client-react/src/usePipecatClientCamControl.ts:1-14](), [client-react/src/usePipecatClientMicControl.ts:1-15]()

Example usage:

```typescript
import { usePipecatClientCamControl, usePipecatClientMicControl } from "@pipecat-ai/client-react";

function MediaControls() {
  const { enableCam, isCamEnabled } = usePipecatClientCamControl();
  const { enableMic, isMicEnabled } = usePipecatClientMicControl();
  
  return (
    <div>
      <button onClick={() => enableCam(!isCamEnabled)}>
        {isCamEnabled ? "Disable" : "Enable"} Camera
      </button>
      <button onClick={() => enableMic(!isMicEnabled)}>
        {isMicEnabled ? "Mute" : "Unmute"} Microphone
      </button>
    </div>
  );
}
```

Sources: [client-react/README.md:200-222]()

## Custom Hook Patterns

Creating custom hooks allows you to encapsulate common patterns and share logic across components.

### Building a Connection Management Hook

A custom hook that manages connection state and provides connection control:

```typescript
import { useState, useCallback } from "react";
import { usePipecatClient } from "@pipecat-ai/client-react";
import { useRTVIClientEvent } from "@pipecat-ai/client-react";
import { RTVIEvent, TransportState } from "@pipecat-ai/client-js";

function useConnection() {
  const client = usePipecatClient();
  const [state, setState] = useState<TransportState>("disconnected");
  const [error, setError] = useState<string | null>(null);
  
  useRTVIClientEvent(
    RTVIEvent.TransportStateChanged,
    useCallback((newState: TransportState) => {
      setState(newState);
    }, [])
  );
  
  const connect = useCallback(async () => {
    if (!client) return;
    try {
      setError(null);
      await client.startBotAndConnect({
        endpoint: "https://your-server.com/connect"
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Connection failed");
    }
  }, [client]);
  
  const disconnect = useCallback(async () => {
    if (!client) return;
    try {
      await client.disconnect();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Disconnect failed");
    }
  }, [client]);
  
  return {
    state,
    error,
    connect,
    disconnect,
    isConnected: state === "ready",
    isConnecting: state === "connecting" || state === "authenticating",
  };
}
```

Sources: [client-react/src/usePipecatClientTransportState.ts:1-12]()

### Building a Transcript Hook

A custom hook for managing conversation transcripts:

```typescript
import { useState, useCallback } from "react";
import { useRTVIClientEvent } from "@pipecat-ai/client-react";
import { RTVIEvent } from "@pipecat-ai/client-js";

interface TranscriptEntry {
  speaker: "user" | "bot";
  text: string;
  timestamp: number;
}

function useTranscript() {
  const [transcript, setTranscript] = useState<TranscriptEntry[]>([]);
  
  useRTVIClientEvent(
    RTVIEvent.UserTranscript,
    useCallback((data) => {
      if (data.final) {
        setTranscript(prev => [...prev, {
          speaker: "user",
          text: data.text,
          timestamp: Date.now(),
        }]);
      }
    }, [])
  );
  
  useRTVIClientEvent(
    RTVIEvent.BotLlmText,
    useCallback((data) => {
      setTranscript(prev => [...prev, {
        speaker: "bot",
        text: data.text,
        timestamp: Date.now(),
      }]);
    }, [])
  );
  
  const clearTranscript = useCallback(() => {
    setTranscript([]);
  }, []);
  
  return { transcript, clearTranscript };
}
```

Sources: [client-react/README.md:175-198]()

### Combining Multiple Hooks

Custom hooks can combine multiple primitive hooks for complex functionality:

```typescript
import { usePipecatClient, useRTVIClientEvent } from "@pipecat-ai/client-react";
import { useState, useCallback } from "react";
import { RTVIEvent } from "@pipecat-ai/client-js";

function useBotActivity() {
  const client = usePipecatClient();
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isThinking, setIsThinking] = useState(false);
  
  useRTVIClientEvent(
    RTVIEvent.BotStartedSpeaking,
    useCallback(() => setIsSpeaking(true), [])
  );
  
  useRTVIClientEvent(
    RTVIEvent.BotStoppedSpeaking,
    useCallback(() => setIsSpeaking(false), [])
  );
  
  useRTVIClientEvent(
    RTVIEvent.BotLlmStarted,
    useCallback(() => setIsThinking(true), [])
  );
  
  useRTVIClientEvent(
    RTVIEvent.BotLlmStopped,
    useCallback(() => setIsThinking(false), [])
  );
  
  return {
    isSpeaking,
    isThinking,
    isActive: isSpeaking || isThinking,
  };
}
```

Sources: [client-react/README.md:175-198]()

## Component Patterns

The React client provides both pre-built components and patterns for building custom components.

### Headless Component Pattern

The headless component pattern provides functionality without imposing UI. `PipecatClientCamToggle` and `PipecatClientMicToggle` are examples:

```typescript
import { PipecatClientMicToggle } from "@pipecat-ai/client-react";

function CustomMicButton() {
  return (
    <PipecatClientMicToggle>
      {({ disabled, isMicEnabled, onClick }) => (
        <button
          disabled={disabled}
          onClick={onClick}
          className={isMicEnabled ? "active" : "inactive"}
        >
          {isMicEnabled ? "🎤" : "🔇"}
        </button>
      )}
    </PipecatClientMicToggle>
  );
}
```

Sources: [client-react/README.md:114-131]()

### Media Component Usage

Title: Media Component Architecture

```mermaid
graph TB
    subgraph "Media Components"
        Audio["PipecatClientAudio"]
        Video["PipecatClientVideo"]
        Visualizer["VoiceVisualizer"]
    end
    
    subgraph "Hooks Used"
        TrackHook["usePipecatClientMediaTrack()"]
        EventHook["useRTVIClientEvent()"]
    end
    
    subgraph "Browser Elements"
        AudioElement["<audio> element"]
        VideoElement["<video> element"]
        CanvasElement["<canvas> element"]
    end
    
    Audio --> TrackHook
    Audio --> EventHook
    Audio --> AudioElement
    
    Video --> TrackHook
    Video --> VideoElement
    
    Visualizer --> TrackHook
    Visualizer --> CanvasElement
```

Sources: [client-react/README.md:62-93](), [client-react/README.md:133-159]()

The `PipecatClientVideo` component supports both local and bot video:

```typescript
import { PipecatClientVideo } from "@pipecat-ai/client-react";

function VideoDisplay() {
  return (
    <div className="video-container">
      <PipecatClientVideo
        participant="local"
        fit="cover"
        mirror={true}
        onResize={({ width, height, aspectRatio }) => {
          console.log("Video dimensions:", width, height, aspectRatio);
        }}
      />
      <PipecatClientVideo
        participant="bot"
        fit="contain"
      />
    </div>
  );
}
```

Sources: [client-react/README.md:73-93]()

### Device Selector Pattern

Building a device selector using `usePipecatClientMediaDevices`:

```typescript
import { usePipecatClientMediaDevices } from "@pipecat-ai/client-react";

function DeviceSelector() {
  const {
    availableCams,
    availableMics,
    selectedCam,
    selectedMic,
    updateCam,
    updateMic,
  } = usePipecatClientMediaDevices();

  return (
    <div>
      <label>
        Microphone:
        <select
          value={selectedMic?.deviceId || ""}
          onChange={(e) => updateMic(e.target.value)}
        >
          {availableMics.map((mic) => (
            <option key={mic.deviceId} value={mic.deviceId}>
              {mic.label}
            </option>
          ))}
        </select>
      </label>
      
      <label>
        Camera:
        <select
          value={selectedCam?.deviceId || ""}
          onChange={(e) => updateCam(e.target.value)}
        >
          {availableCams.map((cam) => (
            <option key={cam.deviceId} value={cam.deviceId}>
              {cam.label}
            </option>
          ))}
        </select>
      </label>
    </div>
  );
}
```

Sources: [client-react/README.md:224-267](), [client-react/src/usePipecatClientMediaDevices.ts:23-137]()

## Event Handling in React

Proper event handling is crucial for building responsive React applications.

### Event Subscription Lifecycle

Title: Event Subscription Flow in PipecatClientProvider

```mermaid
sequenceDiagram
    participant Component as "Component"
    participant Hook as "useRTVIClientEvent"
    participant EventContext as "RTVIEventContext"
    participant Provider as "PipecatClientProvider"
    participant Client as "PipecatClient"
    
    Note over Component,Client: Component Mount
    Component->>Hook: useRTVIClientEvent(event, handler)
    Hook->>EventContext: on(event, handler)
    EventContext->>EventContext: Add to eventHandlersMap
    
    Note over Component,Client: Event Occurs
    Client->>Provider: emit(event, ...args)
    Provider->>Provider: Get handlers from eventHandlersMap
    Provider->>EventContext: Call all registered handlers
    EventContext->>Hook: handler(...args)
    Hook->>Component: Execute callback
    
    Note over Component,Client: Component Unmount
    Hook->>EventContext: off(event, handler)
    EventContext->>EventContext: Remove from eventHandlersMap
```

Sources: [client-react/src/PipecatClientProvider.tsx:49-96](), [client-react/src/RTVIEventContext.tsx:1-15]()

### useCallback Requirements

All event handlers passed to `useRTVIClientEvent` must be wrapped with `useCallback` to prevent unnecessary re-subscriptions:

```typescript
import { useCallback } from "react";
import { useRTVIClientEvent } from "@pipecat-ai/client-react";
import { RTVIEvent } from "@pipecat-ai/client-js";

function MyComponent() {
  // ❌ Bad: Creates new function on every render
  useRTVIClientEvent(RTVIEvent.BotReady, () => {
    console.log("Bot ready");
  });
  
  // ✅ Good: Memoized function
  useRTVIClientEvent(
    RTVIEvent.BotReady,
    useCallback(() => {
      console.log("Bot ready");
    }, [])
  );
  
  // ✅ Good: With dependencies
  const [count, setCount] = useState(0);
  useRTVIClientEvent(
    RTVIEvent.BotLlmText,
    useCallback((data) => {
      setCount(prev => prev + 1);
      console.log(`Received ${count} messages`);
    }, [count])
  );
}
```

Sources: [client-react/README.md:175-198]()

### Event Cleanup

The `useRTVIClientEvent` hook automatically handles cleanup when the component unmounts or dependencies change:

```typescript
// Internal implementation pattern
useEffect(() => {
  const handler = (...args) => {
    // Execute user's callback
  };
  
  eventContext.on(event, handler);
  
  return () => {
    eventContext.off(event, handler);
  };
}, [event, callback]);
```

Sources: [client-react/src/useRTVIClientEvent.ts:1-27]()

## React Integration Patterns

When using the React library, there are several common patterns to follow.

### Provider and Hooks Pattern

```mermaid
flowchart TD
    subgraph "Application Setup"
        CreateClient["Create RTVIClient"]
        SetupProvider["Setup RTVIClientProvider"]
        CreateClient --> SetupProvider
    end
    
    subgraph "Component Tree"
        Provider["RTVIClientProvider"]
        
        subgraph "Media Components"
            AudioComp["RTVIClientAudio"]
            VideoComp["RTVIClientVideo"]
            ControlComp["RTVIClientMicToggle/CamToggle"]
        end
        
        subgraph "Custom Components"
            UseClient["useRTVIClient Hook"]
            UseEvent["useRTVIClientEvent Hook"]
            UseMedia["useRTVIClientMediaDevices Hook"]
        end
        
        Provider --> AudioComp
        Provider --> VideoComp
        Provider --> ControlComp
        Provider --> UseClient
        UseClient --> UseEvent
        UseClient --> UseMedia
    end
    
    SetupProvider --> Provider
```

Sources: [client-react/README.md:18-44]()

### Common React Component Pattern

A typical pattern for React components using Pipecat hooks:

```javascript
import { 
  useRTVIClient, 
  useRTVIClientEvent, 
  useRTVIClientMediaTrack 
} from '@pipecat-ai/client-react';
import { RTVIEvent } from '@pipecat-ai/client-js';
import { useCallback, useEffect, useState } from 'react';

function ConversationUI() {
  const rtviClient = useRTVIClient();
  const [transcript, setTranscript] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  
  // Handle connection state
  useRTVIClientEvent(RTVIEvent.TransportStateChanged, useCallback((state) => {
    setIsConnected(state === 'ready');
  }, []));
  
  // Handle user transcripts
  useRTVIClientEvent(RTVIEvent.UserTranscript, useCallback((data) => {
    if (data.final) {
      setTranscript(prev => [...prev, { speaker: 'user', text: data.text }]);
    }
  }, []));
  
  // Handle bot responses
  useRTVIClientEvent(RTVIEvent.BotLlmText, useCallback((data) => {
    setTranscript(prev => [...prev, { speaker: 'bot', text: data.text }]);
  }, []));
  
  // Connect when button is clicked
  const handleConnect = useCallback(async () => {
    try {
      await rtviClient.connect();
    } catch (error) {
      console.error('Connection failed:', error);
    }
  }, [rtviClient]);
  
  return (
    <div>
      <button onClick={handleConnect} disabled={isConnected}>
        {isConnected ? 'Connected' : 'Connect'}
      </button>
      
      <div className="transcript">
        {transcript.map((item, index) => (
          <div key={index} className={`message ${item.speaker}`}>
            {item.text}
          </div>
        ))}
      </div>
    </div>
  );
}
```

Sources: [client-react/README.md:146-158]()

## Conclusion

These common patterns provide a foundation for building robust applications with the Pipecat Client Web libraries. By following these established patterns, you can ensure your application handles connection lifecycle, events, configuration, media, actions, and helpers in a consistent and reliable manner.

For more specific implementation details, refer to the [Getting Started](#4.1) guide and the [Advanced Configuration](#4.3) documentation.

Sources: [client-js/src/client.ts](), [README.md]()

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-js/client/logger.ts](client-js/client/logger.ts)
- [client-js/client/rest_helpers.ts](client-js/client/rest_helpers.ts)
- [client-js/client/transport.ts](client-js/client/transport.ts)
- [client-js/tests/client.spec.ts](client-js/tests/client.spec.ts)
- [client-js/tests/stubs/transport.ts](client-js/tests/stubs/transport.ts)
- [package.json](package.json)

</details>



This document provides a comprehensive guide to advanced configuration options and techniques for the Pipecat Client Web library. While basic setup is covered in [Getting Started](#4.1), this guide delves into deeper customization capabilities, runtime configuration management, service-specific options, and advanced transport configuration.

## Configuration Architecture

The Pipecat Client Web configuration system is designed with flexibility as a core principle. Configuration flows between the client and server in a bidirectional manner, with initial settings provided during client initialization and dynamic updates possible during runtime.

### Configuration Flow Diagram

```mermaid
graph TB
    Client["RTVIClient"]
    Config["Configuration Options"]
    Services["Service Configuration"]
    Transport["Transport"]
    Server["Pipecat Server"]
    
    Config -->|"Initialization"| Client
    Services -->|"Service Config"| Config
    Transport -->|"Transport Config"| Client
    Client -->|"Connect Request with Config"| Server
    Server -->|"BOT_READY + Config"| Client
    Client -->|"Update Config"| Server
    Server -->|"CONFIG Response"| Client
```

Sources: [client-js/src/client.ts:422-555](), [client-js/src/client.ts:671-696]()

### Configuration Object Structure

The configuration system consists of several nested objects with specific roles:

```mermaid
classDiagram
    class RTVIClientOptions {
        params: RTVIClientParams
        transport: Transport
        callbacks?: RTVIEventCallbacks
        timeout?: number
        enableMic?: boolean
        enableCam?: boolean
        customConnectHandler?: function
    }
    
    class RTVIClientParams {
        baseUrl?: string|null
        headers?: Headers
        endpoints?: object
        requestData?: object
        config?: RTVIClientConfigOption[]
    }
    
    class RTVIClientConfigOption {
        service: string
        options: ConfigOption[]
    }
    
    class ConfigOption {
        name: string
        value: unknown
    }
    
    RTVIClientOptions --> RTVIClientParams
    RTVIClientParams --> RTVIClientConfigOption
    RTVIClientConfigOption --> ConfigOption
```

Sources: [client-js/src/client.ts:42-68](), [client-js/src/client.ts:70-121]()

## Client Initialization Options

When creating a new `RTVIClient` instance, you have numerous configuration options to customize its behavior.

### Core Client Options

The `RTVIClientOptions` interface provides these fundamental configuration options:

```typescript
{
  // Params for HTTP requests and configuration
  params: RTVIClientParams;
  
  // Transport implementation for media streaming
  transport: Transport;
  
  // Optional event callbacks
  callbacks?: RTVIEventCallbacks;
  
  // Handshake timeout in milliseconds
  timeout?: number;
  
  // Enable microphone by default (true if not specified)
  enableMic?: boolean;
  
  // Enable camera by default (false if not specified)
  enableCam?: boolean;
  
  // Custom authentication handler
  customConnectHandler?: (params, timeout, abortController) => Promise<void>;
}
```

### Request Parameters

The `params` object within `RTVIClientOptions` is particularly important as it contains HTTP request configuration and initial service settings:

```typescript
{
  // Base URL for API requests
  baseUrl?: string | null;
  
  // Custom HTTP headers
  headers?: Headers;
  
  // Custom endpoint paths
  endpoints?: {
    connect?: string | null;
    action?: string | null;
  };
  
  // Additional request data
  requestData?: object;
  
  // Initial service configurations
  config?: RTVIClientConfigOption[];
  
  // Any additional parameters
  [key: string]: unknown;
}
```

The default endpoints are `/connect` for authentication and `/action` for disconnected actions.

Sources: [client-js/src/client.ts:54-68](), [client-js/src/client.ts:193-203]()

## Runtime Configuration Management

One of the most powerful features of Pipecat Client Web is the ability to dynamically update configuration at runtime, allowing you to modify AI service behavior on-the-fly.

### Configuration Update Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "RTVIClient"
    participant Server as "Pipecat Server"
    
    App->>Client: updateConfig(config, interrupt)
    Client->>Server: RTVIMessage.updateConfig
    Server->>Server: Process Config Update
    Server-->>Client: CONFIG Message
    Client-->>App: Return Promise<RTVIMessage>
```

Sources: [client-js/src/client.ts:685-696](), [client-js/src/messages.ts:151-159]()

### Configuration Methods

The `RTVIClient` class provides these methods for working with configuration:

#### Retrieving Configuration

```typescript
// Get the complete current configuration from the bot
getConfig(): Promise<RTVIClientConfigOption[]>

// Get configuration options for a specific service
getServiceOptionsFromConfig(
  serviceKey: string, 
  config?: RTVIClientConfigOption[]
): Promise<RTVIClientConfigOption | undefined>

// Get a specific configuration option value
getServiceOptionValueFromConfig(
  serviceKey: string, 
  option: string, 
  config?: RTVIClientConfigOption[]
): Promise<unknown | undefined>
```

#### Updating Configuration

```typescript
// Update the complete configuration
updateConfig(
  config: RTVIClientConfigOption[], 
  interrupt: boolean = false
): Promise<RTVIMessage>

// Set a specific service option and return updated config
setServiceOptionInConfig(
  serviceKey: string, 
  option: ConfigOption | ConfigOption[], 
  config?: RTVIClientConfigOption[]
): Promise<RTVIClientConfigOption[] | undefined>

// Set multiple service options and return updated config
setConfigOptions(
  configOptions: RTVIClientConfigOption[], 
  config?: RTVIClientConfigOption[]
): Promise<RTVIClientConfigOption[]>
```

#### Describing Configuration

```typescript
// Get descriptions of available configuration options
describeConfig(): Promise<unknown>
```

Sources: [client-js/src/client.ts:671-705](), [client-js/src/client.ts:713-872]()

### Working with Configuration Examples

Here are examples of common configuration operations:

#### Getting Configuration

```javascript
// Get complete configuration
const config = await rtviClient.getConfig();

// Get LLM service configuration
const llmConfig = await rtviClient.getServiceOptionsFromConfig("llm");

// Get specific LLM model setting
const model = await rtviClient.getServiceOptionValueFromConfig("llm", "model");
```

#### Updating Configuration

```javascript
// Update temperature for LLM without modifying other settings
const updatedConfig = await rtviClient.setServiceOptionInConfig(
  "llm", 
  { name: "temperature", value: 0.8 }
);
await rtviClient.updateConfig(updatedConfig);

// Update multiple options at once
const multiConfig = await rtviClient.setConfigOptions([
  {
    service: "llm",
    options: [
      { name: "temperature", value: 0.7 },
      { name: "maxTokens", value: 2000 }
    ]
  },
  {
    service: "tts",
    options: [
      { name: "voice", value: "alternate-voice-id" }
    ]
  }
]);
await rtviClient.updateConfig(multiConfig);

// Update with interruption (stops current processing)
await rtviClient.updateConfig(multiConfig, true);
```

## Service-Specific Configuration

Pipecat supports various AI services, each with its own configuration options structure.

### Service Configuration Architecture

```mermaid
graph TB
    Config["RTVIClientConfigOption[]"]
    
    LLM["LLM Service"]
    TTS["TTS Service"] 
    STT["STT Service"]
    
    LLMOptions["LLM Options:
    - model
    - messages
    - temperature
    - tools"]
    
    TTSOptions["TTS Options:
    - voice
    - rate
    - pitch"]
    
    STTOptions["STT Options:
    - language
    - model"]
    
    Config --> LLM
    Config --> TTS
    Config --> STT
    
    LLM --> LLMOptions
    TTS --> TTSOptions
    STT --> STTOptions
```

Sources: [client-js/src/helpers/llm.ts:17-33](), [README.md:97-127]()

### Common Service Configurations

#### LLM (Large Language Model)

```javascript
{
  service: "llm",
  options: [
    // The model to use
    { name: "model", value: "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo" },
    
    // Conversation context (system prompt and message history)
    { name: "messages", value: [
      {
        role: "system",
        content: "You are a helpful assistant."
      }
    ]},
    
    // Response randomness (0.0-1.0)
    { name: "temperature", value: 0.7 },
    
    // Maximum response length
    { name: "maxTokens", value: 2000 }
  ]
}
```

The LLM helper class (`LLMHelper`) provides additional methods for managing LLM context:

```javascript
// Get the current LLM context
const context = await llmHelper.getContext();

// Set a new LLM context
await llmHelper.setContext({
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "What's the weather like?" }
  ]
});

// Add a message to the existing context
await llmHelper.appendToMessages({
  role: "user", 
  content: "Tell me more about that."
});

// Trigger the LLM to process the current context
await llmHelper.run();
```

Sources: [client-js/src/helpers/llm.ts:85-196]()

#### TTS (Text-to-Speech)

```javascript
{
  service: "tts",
  options: [
    // Voice identifier
    { name: "voice", value: "79a125e8-cd45-4c13-8a67-188112f4dd22" },
    
    // Speech rate (1.0 is normal speed)
    { name: "rate", value: 1.0 },
    
    // Voice pitch adjustment
    { name: "pitch", value: 0.0 }
  ]
}
```

#### STT (Speech-to-Text)

```javascript
{
  service: "stt",
  options: [
    // Recognition language
    { name: "language", value: "en-US" },
    
    // Speech recognition model
    { name: "model", value: "whisper-large-v3" },
    
    // Whether to enable interim results
    { name: "interimResults", value: true }
  ]
}
```

## Transport Configuration

The transport layer handles the connection between the client and server, including media streaming. Transport configuration is specific to the transport implementation you're using.

### Transport Interface

The `Transport` abstract class defines the interface that all transport implementations must follow:

```mermaid
classDiagram
    class Transport {
        <<abstract>>
        +initialize(options, messageHandler)
        +initDevices()
        +connect(authBundle, abortController)
        +disconnect()
        +sendReadyMessage()
        +getAllMics()
        +getAllCams()
        +getAllSpeakers()
        +updateMic(micId)
        +updateCam(camId)
        +updateSpeaker(speakerId)
        +enableMic(enable)
        +enableCam(enable)
        +enableScreenShare(enable)
        +sendMessage(message)
        +tracks()
        +state
    }
    
    class TransportWrapper {
        +proxy
    }
    
    TransportWrapper --> Transport
```

Sources: [client-js/src/transport.ts:42-94](), [client-js/src/transport.ts:96-144]()

### Transport States

The transport can be in one of the following states:

```typescript
type TransportState =
  | "disconnected"   // Initial state
  | "initializing"   // Setting up media devices
  | "initialized"    // Media devices ready
  | "authenticating" // Authenticating with server
  | "connecting"     // Establishing connection
  | "connected"      // Connection established
  | "ready"          // Bot is ready for interaction
  | "disconnecting"  // Ending connection
  | "error";         // Error state
```

Sources: [client-js/src/transport.ts:10-19]()

### Accessing Transport

You can access the transport instance through the `RTVIClient` with:

```javascript
const transport = rtviClient.transport;
```

Note that the returned transport is a protected proxy that prevents direct calls to lifecycle methods, which should only be called through the `RTVIClient` to maintain state consistency.

Sources: [client-js/src/client.ts:587-589](), [client-js/src/transport.ts:96-144]()

## Authentication Configuration

Pipecat Client Web provides flexible authentication options to meet different security requirements.

### Standard Authentication Flow

By default, authentication follows this sequence:

1. Client calls `connect()`
2. Client sends HTTP POST to `baseUrl + endpoints.connect` with configuration
3. Server responds with an authentication bundle
4. Client passes authentication bundle to transport
5. Transport establishes connection using the bundle
6. Transport sends ready message
7. Server responds with BOT_READY message
8. Client resolves the connect promise

### Custom Authentication Handler

For more complex authentication scenarios, you can provide a `customConnectHandler` function:

```javascript
const rtviClient = new RTVIClient({
  // Other options...
  customConnectHandler: async (params, timeout, abortController) => {
    // Custom authentication logic
    const response = await fetch("https://auth.example.com/token", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ /* auth data */ }),
      signal: abortController.signal
    });
    
    if (!response.ok) {
      throw new Error("Authentication failed");
    }
    
    return await response.json(); // Return auth bundle
  }
});
```

This handler gives you complete control over the authentication process while still integrating with the client's connection flow.

### Direct Connection

For local development or testing, you can bypass the handshake by omitting `baseUrl` and `endpoints.connect`:

```javascript
const rtviClient = new RTVIClient({
  transport: new SomeTransport(),
  params: {
    // No baseUrl or endpoints.connect
    config: [/* your config */]
  }
});
```

Note: This is not recommended for production use as it may expose sensitive API keys.

Sources: [client-js/src/client.ts:469-476]()

## Logging Configuration

Pipecat Client Web includes a configurable logging system for troubleshooting and debugging.

### Setting Log Level

You can control logging verbosity with the `setLogLevel` method:

```javascript
import { LogLevel } from "@pipecat-ai/client-js";

// Enable verbose logging
rtviClient.setLogLevel(LogLevel.DEBUG);

// Show only errors
rtviClient.setLogLevel(LogLevel.ERROR);

// Disable all logging
rtviClient.setLogLevel(LogLevel.SILENT);
```

The available log levels are `DEBUG`, `INFO`, `WARN`, `ERROR`, and `SILENT`.

Sources: [client-js/src/client.ts:404-406](), [CHANGELOG.md:75-76]()

## Best Practices

### Configuration Management

1. **Initialize with sensible defaults**:
   ```javascript
   const config = [
     {
       service: "llm",
       options: [
         { name: "temperature", value: 0.7 }, // Balanced creativity
         { name: "model", value: "meta-llama/Meta-Llama-3.1-8B-Instruct" } // Good balance of quality and speed
       ]
     }
   ];
   ```

2. **Batch configuration changes** to minimize updates:
   ```javascript
   // Instead of multiple separate updates:
   await rtviClient.setConfigOptions([
     {
       service: "llm",
       options: [
         { name: "temperature", value: 0.7 },
         { name: "maxTokens", value: 2000 }
       ]
     },
     {
       service: "tts",
       options: [
         { name: "voice", value: "new-voice-id" }
       ]
     }
   ]);
   ```

3. **Use the `interrupt` parameter judiciously**:
   - Set to `true` when immediate change is needed
   - Set to `false` (default) to let current processing complete

4. **Error handling for configuration updates**:
   ```javascript
   try {
     const newConfig = await rtviClient.setServiceOptionInConfig(
       "llm", 
       { name: "temperature", value: 0.8 }
     );
     await rtviClient.updateConfig(newConfig);
   } catch (error) {
     console.error("Configuration update failed:", error);
     // Implement fallback strategy
   }
   ```

5. **Cache configuration objects** when making multiple related changes:
   ```javascript
   // Get current config once
   const currentConfig = await rtviClient.getConfig();
   
   // Make multiple changes to the same config object
   const configWithTTS = await rtviClient.setServiceOptionInConfig(
     "tts", 
     { name: "voice", value: "voice-id" },
     currentConfig
   );
   
   const finalConfig = await rtviClient.setServiceOptionInConfig(
     "llm", 
     { name: "temperature", value: 0.8 },
     configWithTTS
   );
   
   // Apply all changes at once
   await rtviClient.updateConfig(finalConfig);
   ```

Sources: [CHANGELOG.md:99-103](), [client-js/src/client.ts:855-872]()

## Conclusion

Advanced configuration in Pipecat Client Web provides powerful options for customizing the behavior of your AI applications. By leveraging the configuration methods described in this document, you can create tailored experiences and modify behavior at runtime to meet your specific requirements.

The architecture supports both static configuration at initialization and dynamic updates during operation, giving you flexibility to adapt to changing user needs and preferences.

Remember to test configuration changes thoroughly in your development environment before deploying to production, as changes to AI service settings can significantly impact user experience.