<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-client-web · page 2 Core JavaScript Client · fetched 2026-11-25 -->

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

