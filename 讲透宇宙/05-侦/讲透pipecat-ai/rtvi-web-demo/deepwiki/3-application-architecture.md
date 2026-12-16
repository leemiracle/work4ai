<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/rtvi-web-demo · page 3 Application Architecture · fetched 2026-11-25 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.tsx](src/App.tsx)
- [src/config.ts](src/config.ts)
- [src/main.tsx](src/main.tsx)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the RTVI Web Demo architecture. It details the key components, their interactions, and the data flow throughout the system. We focus on explaining how the client application is structured, how it connects to the backend services, and how various subsystems work together.

For information about the detailed lifecycle of core components, see [Core Component Lifecycle](#3.1).
For specifics on state management approaches, see [State Management](#3.2).

## High-Level Architecture Overview

The RTVI Web Demo is built as a client-centric React application that communicates with a backend real-time voice inference service. The system enables real-time voice conversations with an AI agent, complete with performance monitoring and configurability.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Client Application"
        main["main.tsx"]
        rtviClient["RTVIClient"]
        transport["DailyTransport"]
        llmHelper["LLMHelper"]
        app["App Component"]
        splash["Splash Screen"]
        session["Session Component"]
        configure["Configure Component"]
        audio["RTVIClientAudio"]
    end

    subgraph "Backend Services"
        backend["RTVI Backend API"]
        llm["Large Language Model"]
        tts["Text-to-Speech"]
    end

    main -->|"initializes"| rtviClient
    main -->|"renders"| splash
    splash -->|"user ready"| app
    
    rtviClient -->|"uses"| transport
    rtviClient -->|"registers"| llmHelper
    
    app -->|"uses"| rtviClient
    app -->|"when configuring"| configure
    app -->|"when connected"| session
    main -->|"renders"| audio
    
    transport -->|"connects to"| backend
    backend -->|"processes with"| llm
    backend -->|"generates audio with"| tts
```

Sources: [src/main.tsx:19-40](), [src/App.tsx:21-56]()

## Core Components

### RTVIClient Initialization

The `RTVIClient` is the central component that handles communication with the backend API, audio processing, and event management. It's initialized in `main.tsx` with configuration parameters and a transport layer.

```mermaid
graph LR
    subgraph "RTVIClient Initialization"
        main["main.tsx"]
        rtviClient["RTVIClient"]
        transport["DailyTransport"]
        llmHelper["LLMHelper"]
        config["defaultConfig"]
    end
    
    main -->|"creates"| rtviClient
    main -->|"passes"| transport
    main -->|"passes"| config
    main -->|"creates"| llmHelper
    main -->|"registers with"| rtviClient
```

The initialization code sets up the client with the necessary parameters:

1. Transport layer (DailyTransport)
2. API endpoints and base URL
3. Default configuration for services like LLM
4. Initial audio settings

Sources: [src/main.tsx:19-40]()

### Component Hierarchy and Navigation Flow

The application follows a logical flow from splash screen to configuration to active session:

```mermaid
graph TD
    subgraph "Application Flow"
        root["DOM Root"]
        layout["Layout Component"]
        splash["Splash Screen"]
        app["App Component"]
        configure["Configure Component"]
        session["Session Component"]
        agent["Agent Component"]
        userMic["UserMicBubble"]
    end
    
    root -->|"renders"| layout
    layout -->|"initial render"| splash
    splash -->|"user clicks 'Try demo'"| app
    app -->|"transport state: initialized"| configure
    configure -->|"user configures and starts"| app
    app -->|"transport state: connected"| session
    session -->|"renders"| agent
    session -->|"renders"| userMic
```

Sources: [src/main.tsx:42-63](), [src/App.tsx:21-145]()

## Application State Management

The App component handles application state transitions based on the RTVI client's transport state:

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> ready: rtviClient initialized
    ready --> connecting: user clicks Start
    connecting --> connected: connection established
    connected --> idle: user leaves session
```

State handling in the App component:

1. The app subscribes to transport state changes using `useRTVIClientTransportState`
2. Transport states are mapped to application states (`idle`, `ready`, `connecting`, `connected`)
3. The UI renders different components based on current application state

Sources: [src/App.tsx:24-56]()

## Configuration System

The application uses a flexible configuration system defined in `config.ts` to customize:

- LLM models
- TTS voices
- VAD parameters (Voice Activity Detection)
- Default prompts and timeouts

```mermaid
graph TD
    subgraph "Configuration System"
        configFile["config.ts"]
        defaultConfig["defaultConfig"]
        appConfig["Application Components"]
        rtviClient["RTVIClient"]
    end
    
    configFile -->|"defines constants"| appConfig
    configFile -->|"exports"| defaultConfig
    defaultConfig -->|"used in"| rtviClient
    configFile -->|"defines VAD parameters"| appConfig
```

The configuration system includes:

| Configuration Type | Examples |
|-------------------|----------|
| System Parameters | `BOT_READY_TIMEOUT`, `LATENCY_MIN`, `LATENCY_MAX` |
| VAD Configuration | `VAD_POSITIVE_SPEECH_THRESHOLD`, `VAD_MIN_SPEECH_FRAMES` |
| Voice Options | TTS voice definitions with IDs and labels |
| LLM Options | Available language models and their identifiers |
| Default Prompts | System prompts to initialize the LLM |

Sources: [src/config.ts:7-82](), [src/main.tsx:27-28]()

## Session and Connection Flow

The session connection process follows several steps managed by the App component:

```mermaid
sequenceDiagram
    participant User
    participant App as "App Component"
    participant RTVIClient
    participant Backend as "RTVI Backend"
    
    User->>App: Click "Start" button
    App->>RTVIClient: enableMic(false)
    App->>RTVIClient: connect()
    RTVIClient->>Backend: Request connection
    Backend->>RTVIClient: Connection established
    RTVIClient->>App: Transport state: "connected"
    App->>User: Render Session component
    
    Note over App,RTVIClient: BOT_READY_TIMEOUT monitoring
    
    User->>App: Click "Leave"
    App->>RTVIClient: disconnect()
    App->>User: Page reload
```

The App component sets a timeout to handle failed connections:

```javascript
setTimeout(() => {
  if (rtviClient.state !== "ready") {
    setError(
      "Bot failed to join or enter ready state. Server may be busy. Please try again later."
    );
    rtviClient.disconnect();
  }
}, BOT_READY_TIMEOUT);
```

Sources: [src/App.tsx:58-92]()

## Error Handling

The application includes error handling for various scenarios:

1. Connection failures
2. Rate limiting (status 429)
3. Bot ready timeout
4. Authentication issues

Error messages are displayed to the user via an Alert component when errors occur during connection or session initialization.

Sources: [src/App.tsx:75-84](), [src/App.tsx:94-100]()

## Conclusion

The RTVI Web Demo architecture is designed with a clear separation between UI components, core client functionality, and backend services. This architecture enables:

1. Responsive real-time voice conversations
2. Flexible configuration of voice and language model options
3. Clear separation of concerns between components
4. Robust error handling and state management

The primary workflow moves users from a splash screen through configuration to an active conversation session, with appropriate state transitions and UI updates along the way.

The React component hierarchy and RTVIClient work together to create a cohesive user experience, with the client managing the low-level communication with the backend while the React components handle user interactions and UI rendering.

---

