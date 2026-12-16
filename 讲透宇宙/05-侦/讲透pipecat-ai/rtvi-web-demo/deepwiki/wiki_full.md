# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [index.html](index.html)
- [package.json](package.json)
- [public/social.png](public/social.png)
- [src/components/Setup/Configure.tsx](src/components/Setup/Configure.tsx)
- [src/components/ui/header.tsx](src/components/ui/header.tsx)

</details>



The RTVI Web Demo is a browser-based application that showcases Real-Time Voice Inference (RTVI) technology, providing a platform for natural voice conversations with AI assistants. This demonstration implements a complete voice processing pipeline from microphone input to AI-generated voice responses with minimal latency.

## What is RTVI?

RTVI (Real-Time Voice [and Video] Inference) is an open standard for creating interactive, real-time voice conversations with AI systems. The web demo implements this standard as a client application that:

1. Captures user speech through the microphone
2. Detects voice activity to determine when users are speaking
3. Streams audio to a backend service for processing
4. Receives and plays AI-generated responses
5. Provides performance metrics to demonstrate real-time capabilities

```mermaid
flowchart TD
    subgraph "User Interface"
        splash["Splash Component"]
        config["Configure Component"]
        session["Session Component"]
    end

    subgraph "Core Client"
        rtviClient["RTVIClient"]
        vadSystem["Voice Activity Detection"]
        audioProcessing["Audio Processing"]
    end

    subgraph "Backend Service"
        llmProcessing["LLM Processing"]
        tts["Text-to-Speech Engine"]
    end

    splash -->|"User clicks 'Try demo'"| config
    config -->|"User configures settings"| session
    session -->|"Captures audio"| rtviClient
    rtviClient -->|"Processes audio"| vadSystem
    vadSystem -->|"Detects speaking"| audioProcessing
    audioProcessing -->|"Streams to backend"| llmProcessing
    llmProcessing -->|"Generates response"| tts
    tts -->|"Audio response"| session

    classDef default stroke-width:1px;
```

Sources: [index.html:10-12](), [package.json:15-30]()

## System Architecture

The RTVI Web Demo follows a client-centric architecture where the browser application handles user interaction, audio capture, and communication with a backend service.

```mermaid
flowchart TD
    main["main.tsx"] -->|"initializes"| rtvi["RTVIClient"]
    main -->|"renders"| app["App Component"]
    
    app -->|"initial view"| splash["Splash Screen"]
    app -->|"user configuring"| configure["Configure Component"]
    app -->|"transport ready"| session["Session Component"]
    
    session -->|"renders"| agent["Agent Component"]
    session -->|"renders"| userMic["UserMicBubble"]
    session -->|"shows"| latency["Latency Component"]
    
    rtvi -->|"manages connection"| backend["RTVI Backend API"]
    rtvi -->|"handles events"| agent
    rtvi -->|"reports metrics"| latency
    rtvi -->|"controls"| userMic
    
    vad["web-vad Library"] -->|"provides"| vadSystem["Voice Activity Detection"]
    vadSystem -->|"signals"| rtvi
    
    backend -->|"processes with"| llm["Large Language Model"]
    backend -->|"generates audio via"| tts["Text-to-Speech"]
    
    classDef default stroke-width:1px;
```

Sources: [src/components/Setup/Configure.tsx:1-40](), [env.example:1]()

## Key Components

The RTVI Web Demo consists of several key components that work together to create the voice conversation experience:

1. **RTVIClient**: Core client that manages the connection to the backend RTVI service
2. **App Component**: Main React component that orchestrates the user experience
3. **Session Component**: Manages the active conversation session 
4. **Agent Component**: Represents the AI assistant in the conversation
5. **Voice Activity Detection**: Detects when the user is speaking
6. **Configuration System**: Allows customization of models, voices and audio settings

### Component Hierarchy

```mermaid
graph TD
    root["DOM Root"] --> app["App Component"]
    app --> splash["Splash Screen"]
    app -->|"if configuring"| configure["Configure Component"]
    app -->|"if connected"| session["Session Component"]
    
    configure --> deviceSelect["DeviceSelect"]
    configure --> configuration["Configuration Component"]
    configuration --> modelSelect["ModelSelect"]
    configuration --> voiceSelect["VoiceSelect"]
    
    session --> agent["Agent Component"]
    session --> userMic["UserMicBubble"]
    session --> rtviAudio["RTVIClientAudio"]
    session --> buttons["Session Controls"]
    
    agent --> avatar["Avatar"]
    agent --> modelBadge["ModelBadge"]
    agent --> latency["Latency Component"]
    
    latency --> statsAgg["StatsAggregator"]
    
    classDef default stroke-width:1px;
```

Sources: [src/components/ui/header.tsx:1-16](), [src/components/Setup/Configure.tsx:1-40]()

## User Flow

The typical user flow in the RTVI Web Demo follows these steps:

1. **Initial Splash Screen**: Users start at a splash screen that requires interaction before requesting microphone access
2. **Device Configuration**: Users configure microphone and other settings
3. **Session Initiation**: Users start a conversation session with the AI assistant
4. **Voice Conversation**: Users speak with the AI in real-time, with voice activity detection managing turn-taking
5. **Session End**: Users can end the session and return to the configuration or splash screen

```mermaid
sequenceDiagram
    participant User
    participant Splash
    participant Configure
    participant Session
    participant RTVIClient
    participant Backend

    User->>Splash: Click "Try demo"
    Splash->>Configure: Show configuration screen
    User->>Configure: Select microphone, model, voice
    Configure->>RTVIClient: Initialize with settings
    RTVIClient->>Backend: Establish connection
    Configure->>Session: Start conversation session
    
    loop Conversation
        User->>Session: Speak into microphone
        Session->>RTVIClient: Stream audio
        RTVIClient->>Backend: Process audio
        Backend->>RTVIClient: Return AI response
        RTVIClient->>Session: Play response audio
    end
    
    User->>Session: End conversation
    Session->>Splash: Return to splash screen
    
```

Sources: [src/components/Setup/Configure.tsx:1-40](), [README.md:36-38]()

## Audio Processing Pipeline

The audio processing pipeline is a key component of the RTVI Web Demo, handling the capture, processing, and playback of audio:

```mermaid
flowchart LR
    mic["Browser Microphone API"] -->|"raw audio"| vad["Voice Activity Detection"]
    vad -->|"speech segments"| rtviClient["RTVIClient"]
    rtviClient -->|"audio stream"| backend["RTVI Backend API"]
    backend -->|"processes with"| llm["Large Language Model"]
    llm -->|"generated text"| tts["Text-to-Speech"]
    tts -->|"audio response"| audioPlayer["Browser Audio API"]
    
    classDef default stroke-width:1px;
```

Sources: [package.json:15-30]()

## Performance Monitoring

The RTVI Web Demo includes comprehensive performance monitoring to track metrics like latency, which are critical for real-time voice interactions:

```mermaid
flowchart TD
    session["Session Component"] -->|"sends events to"| latency["Latency Component"]
    rtviClient["RTVIClient"] -->|"reports metrics to"| statsAgg["StatsAggregator"]
    latency -->|"displays"| metrics["Latency Metrics Display"]
    statsAgg -->|"provides data to"| latency
    
    classDef default stroke-width:1px;
```

Sources: [src/components/ui/header.tsx:1-3]()

## Technology Stack

The RTVI Web Demo uses a modern web technology stack:

| Category | Technologies |
|----------|--------------|
| Frontend Framework | React, Vite |
| Styling | Tailwind CSS |
| UI Components | Radix UI |
| Audio Processing | web-vad |
| AI Integration | realtime-ai, realtime-ai-react |
| Communication | WebRTC (via @daily-co libraries) |
| Machine Learning | onnxruntime-web |

Sources: [package.json:14-30](), [README.md:41-52]()

## Getting Started

For information on setting up and running the RTVI Web Demo locally, see the [Getting Started](#2) guide.

For more detailed information about the application architecture, refer to the [Application Architecture](#3) page.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [package.json](package.json)
- [src/Splash.tsx](src/Splash.tsx)
- [src/components/Setup/Configure.tsx](src/components/Setup/Configure.tsx)
- [src/components/ui/header.tsx](src/components/ui/header.tsx)
- [yarn.lock](yarn.lock)

</details>



This document provides instructions for setting up and running the RTVI (Real-Time Voice Inference) web demo locally. This web application demonstrates voice-to-voice conversations with an AI agent powered by Groq, Llama 3.1, and Daily's RTVI framework. For information about the overall architecture of the application, see [Application Architecture](#3).

## Prerequisites

Before setting up the RTVI web demo, ensure you have the following installed:

- [Node.js](https://nodejs.org/) (v16 or higher recommended)
- [Yarn](https://yarnpkg.com/) package manager
- A modern web browser (Chrome, Firefox, Safari, or Edge)
- A microphone (built-in or external)

## Installation

To get started with the RTVI web demo, follow these steps:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Configure Environment"]
    C --> D["Run Development Server"]
    D --> E["Access Application"]

    class A,B,C,D,E node
```

1. **Clone the repository**:
   ```bash
   git clone https://github.com/pipecat-ai/rtvi-web-demo.git
   cd rtvi-web-demo
   ```

2. **Install dependencies**:
   ```bash
   yarn
   ```

3. **Configure environment variables**:
   ```bash
   cp env.example .env.local
   ```

4. **Start the development server**:
   ```bash
   yarn dev
   ```

5. **Access the application**:
   Navigate to the URL shown in your terminal (typically http://localhost:5173/).

Sources: [README.md:15-20](), [package.json:7-12]()

## Environment Configuration

The application requires an environment variable to specify the backend API endpoint:

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_BASE_URL` | The URL of the RTVI backend service | https://rtvi.pipecat.bot/ |

You can modify the `.env.local` file to point to your own backend if needed. Note that if you're targeting a non-localhost URL, the server must support HTTPS as browsers require secure connections for accessing media devices.

Sources: [README.md:24-30](), [env.example:1]()

## Application Initialization Flow

When you first access the application, it follows a specific initialization sequence to ensure proper functionality:

```mermaid
sequenceDiagram
    participant User
    participant Splash as "Splash Screen"
    participant VAD as "Voice Activity Detection"
    participant App as "Main Application"
    participant Config as "Configuration UI"
    
    User->>Splash: Access application
    Splash->>VAD: Precache VAD models
    Note over VAD: Downloads and caches "silero_vad.onnx"
    VAD-->>Splash: Models ready
    Splash->>User: Display "Try demo" button
    User->>Splash: Click "Try demo"
    Splash->>App: handleReady()
    App->>Config: Show configuration UI
    User->>Config: Set devices and preferences
    User->>App: Start conversation
```

### Initial Splash Screen

The application starts with a splash screen that serves two important purposes:

1. Downloading and caching the Voice Activity Detection (VAD) model
2. Getting user intent (required by browsers before accessing media devices)

The splash screen will show a "Downloading assets..." message until the VAD model is cached, then a "Try demo" button becomes available.

Sources: [src/Splash.tsx:11-38](), [README.md:36-38]()

## Configuration Options

Before starting the conversation, you'll be presented with configuration options:

```mermaid
graph TD
    config["Configuration Screen"]
    devices["Device Selection"]
    audio["Audio Settings"]
    model["Model Settings"]
    voice["Voice Selection"]
    
    config --> devices
    config --> model
    config --> voice
    config --> audio
    
    devices --> mic["Microphone Input"]
    devices --> speaker["Speaker Output"]
    audio --> muted["Start with Mic Muted"]
```

### Device Selection

You can select your preferred audio input (microphone) and output (speakers) devices from the available devices on your system.

### Audio Settings

You can configure whether to join the conversation with your microphone initially muted. This can be toggled later during the conversation.

### Model and Voice Selection

The application allows you to select different LLM models and TTS voices to customize your experience with the AI agent.

Sources: [src/components/Setup/Configure.tsx:10-40](), [README.md:24-30]()

## Starting a Conversation

After configuring your settings, you can start a conversation with the AI agent. The application will:

1. Connect to the RTVI backend service
2. Initialize the voice processing pipeline
3. Display the conversation interface with the agent avatar and your microphone control

```mermaid
graph TD
    start["Start Conversation"]
    connect["Connect to RTVI Backend"]
    initialize["Initialize Voice Processing"]
    interface["Display Conversation Interface"]
    
    start --> connect
    connect --> initialize
    initialize --> interface
    
    interface --> speak["User Speaks"]
    interface --> listen["AI Responds"]
    interface --> controls["Conversation Controls"]
    
    controls --> mute["Toggle Microphone"]
    controls --> leave["End Conversation"]
```

### Voice Processing Pipeline

When you speak into your microphone, the application:

1. Captures audio through the selected input device
2. Uses Voice Activity Detection (VAD) to determine when you're speaking
3. Sends your speech to the RTVI backend for processing
4. Receives the AI response as audio
5. Plays the response through your selected output device

### Important Note on Hot Module Reloading

When developing locally, be aware that the WebRTC dependencies can throw errors if they are reinitialized during hot module reloading. If you encounter issues after code changes, check your console for warnings and consider refreshing the page.

Sources: [README.md:32-34]()

## Troubleshooting

If you encounter issues while setting up or running the RTVI web demo, consider the following:

- **Microphone access denied**: Ensure you've granted the necessary permissions in your browser
- **No sound output**: Check your selected audio output device and volume settings
- **Connection errors**: Verify your internet connection and the validity of the `VITE_BASE_URL`
- **Development errors**: Look for error messages in your terminal or browser console

If the application doesn't initialize properly, try refreshing the page or restarting the development server with `yarn dev`.

Sources: [README.md:32-38]()

---

# Page: Application Architecture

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

# Page: Core Component Lifecycle

# Core Component Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.tsx](src/App.tsx)
- [src/Splash.tsx](src/Splash.tsx)
- [src/main.tsx](src/main.tsx)

</details>



This page documents the initialization, connection, and interaction lifecycle of the core components in the RTVI web demo application. It focuses on how the main application bootstraps, how the RTVIClient is configured and connected, and how the different states of the application flow from one to another.

For details on the state management implementation, see [State Management](#3.2). For information about the Session system, see [Session System](#4).

## Initialization Phase

The RTVI web demo follows a specific initialization sequence to bootstrap the application and prepare the core components.

### Application Bootstrap

The application initialization begins in the main entry point, where the RTVIClient is instantiated, configured, and provided to the React component tree.

```mermaid
sequenceDiagram
    participant "main.tsx" as Main
    participant "RTVIClient" as Client
    participant "LLMHelper" as LLM
    participant "Layout" as Layout
    participant "Splash" as Splash
    
    Main->>Client: "new RTVIClient()"
    Main->>LLM: "new LLMHelper()"
    Main->>Client: "registerHelper('llm', llmHelper)"
    Main->>Layout: "Render Layout component"
    Layout->>Splash: "Render initial Splash screen"
    Splash-->>Layout: "handleReady() when user clicks 'Try demo'"
    Layout->>Main: "Render RTVIClientProvider with client"
```

Sources: [src/main.tsx:19-40](), [src/main.tsx:42-63]()

### RTVIClient Initialization

The RTVIClient is the core component managing the communication with the RTVI backend. It's initialized with:
- A transport layer (DailyTransport)
- API endpoints configuration
- Default configuration parameters
- Initial mic and camera settings

```mermaid
graph TD
    subgraph "RTVIClient Initialization"
        main["main.tsx"]
        rtvi["RTVIClient"]
        daily["DailyTransport"]
        llm["LLMHelper"]
        config["defaultConfig"]
        
        main -->|"creates"| rtvi
        main -->|"creates"| daily
        main -->|"provides"| config
        rtvi -->|"uses"| daily
        main -->|"creates"| llm
        main -->|"registers helper"| rtvi
    end
```

Sources: [src/main.tsx:19-40]()

### Splash Screen and Precaching

Before the main application starts, the Splash screen is shown while the Voice Activity Detection (VAD) model is precached.

```mermaid
sequenceDiagram
    participant Splash
    participant VAD
    participant Layout
    
    Splash->>Splash: "useState(isReady: false)"
    Splash->>VAD: "precacheModels('silero_vad.onnx')"
    VAD-->>Splash: "Download complete"
    Splash->>Splash: "setIsReady(true)"
    Note over Splash: "Try demo button becomes enabled"
    Splash->>Layout: "handleReady() when button clicked"
    Layout->>Layout: "setShowSplash(false)"
```

Sources: [src/Splash.tsx:11-20](), [src/main.tsx:42-47]()

## Configuration Phase

Once the application initializes, it enters a configuration phase where devices are initialized and the user can adjust settings.

### Device Initialization

The App component automatically initializes audio devices when it loads:

```mermaid
sequenceDiagram
    participant App
    participant RTVIClient
    
    App->>App: "useRTVIClient() hook"
    App->>App: "useRTVIClientTransportState() hook"
    App->>App: "useEffect() for device initialization"
    Note over App: "Check if transportState === 'disconnected'"
    App->>RTVIClient: "initDevices()"
```

Sources: [src/App.tsx:31-35]()

### App State Management

The App component maintains its own state that maps the more granular transport states to simpler UI states:

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> ready: "transportState === 'initialized'"
    ready --> connecting: "transportState === 'authenticating' || 'connecting'"
    connecting --> connected: "transportState === 'connected' || 'ready'"
    connected --> idle: "disconnect()"
```

Sources: [src/App.tsx:37-56](), [src/App.tsx:88-92]()

## Connection Phase

When the user initiates a connection after configuration, the application enters the connection phase.

### Connection Flow

```mermaid
sequenceDiagram
    participant User
    participant App
    participant RTVIClient
    participant Backend
    
    User->>App: "Click Start button"
    App->>App: "start() function"
    App->>RTVIClient: "enableMic(false)"
    App->>RTVIClient: "connect()"
    RTVIClient->>Backend: "Connect to backend"
    Backend-->>RTVIClient: "Connection established"
    RTVIClient-->>App: "Transport state updates"
    App->>App: "Update appState based on transport state"
    Note over App: "Set timeout to check if bot joins"
    
    alt Bot fails to join
        App->>App: "setError() if timeout occurs"
        App->>RTVIClient: "disconnect()"
    else Connection error
        RTVIClient-->>App: "Throw RTVIError"
        App->>App: "Handle error and set message"
    else Success
        App->>App: "Render Session component"
    end
```

Sources: [src/App.tsx:58-86](), [src/App.tsx:102-109]()

## Session Lifecycle

Once connected, the application transitions to the Session component, which manages the active conversation.

### Session Rendering and Disconnection

```mermaid
sequenceDiagram
    participant App
    participant Session
    participant RTVIClient
    
    App->>Session: "Render when appState === 'connected'"
    Session->>Session: "Handle conversation"
    
    Note over Session: "User clicks 'Leave'"
    Session->>App: "onLeave() callback"
    App->>RTVIClient: "disconnect()"
    App->>App: "window.location.reload()"
```

Sources: [src/App.tsx:88-92](), [src/App.tsx:102-109]()

## Component Hierarchy and Lifecycle

The following diagram shows the complete component hierarchy and lifecycle flow, mapping components to their implementation files:

```mermaid
graph TD
    subgraph "Component Hierarchy"
        main["main.tsx: Root Initialization"]
        layout["main.tsx: Layout"]
        splash["Splash.tsx: Splash Screen"]
        provider["RTVIClientProvider"]
        app["App.tsx: App Component"]
        configure["Configure Component"]
        session["Session Component"]
        
        main -->|"initializes"| layout
        layout -->|"initial render"| splash
        splash -->|"handleReady()"| layout
        layout -->|"when !showSplash"| provider
        provider -->|"provides client"| app
        app -->|"appState === 'ready'"| configure
        app -->|"appState === 'connected'"| session
        session -->|"onLeave()"| app
    end
```

Sources: [src/main.tsx:42-63](), [src/App.tsx:21-145]()

## Transport State to UI State Mapping

The application uses multiple states to manage the UI based on transport state:

| Transport State | App State | UI Rendering | User Action Available |
|----------------|-----------|--------------|------------------------|
| disconnected | idle | Loading screen | None |
| initializing | idle | Loading screen | None |
| initialized | ready | Configuration UI | Configure and Start |
| authenticating | connecting | Connecting screen | None |
| connecting | connecting | Connecting screen | None |
| connected | connected | Session UI | Conversation and Leave |
| ready | connected | Session UI | Conversation and Leave |

Sources: [src/App.tsx:13-19](), [src/App.tsx:37-56](), [src/App.tsx:102-144]()

## Error Handling

The application includes error handling for common connection issues:

```mermaid
graph TD
    subgraph "Error Handling"
        start["start() function"]
        timeout["Timeout check"]
        connect["connect()"]
        error["RTVIError"]
        uiError["Error UI"]
        
        start -->|"setTimeout"| timeout
        start -->|"try"| connect
        connect -->|"catch"| error
        timeout -->|"bot not ready"| uiError
        error -->|"status 429"| uiError
        error -->|"other errors"| uiError
    end
```

Sources: [src/App.tsx:58-86](), [src/App.tsx:94-100]()

## Summary

The Core Component Lifecycle in the RTVI web demo follows these main phases:
1. **Initialization**: Bootstrap application, initialize RTVIClient, precache VAD models
2. **Configuration**: Initialize devices, allow user to configure settings
3. **Connection**: Connect to backend, manage state transitions, handle errors
4. **Session**: Handle active conversation, provide disconnect functionality

The application uses a combination of React component state and transport state from the RTVIClient to manage UI transitions and error handling throughout this lifecycle.

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.tsx](src/App.tsx)
- [src/components/Session/index.tsx](src/components/Session/index.tsx)
- [src/main.tsx](src/main.tsx)

</details>



This document details the state management approaches used in the RTVI Web Demo application. It covers how the application manages state across different components, handles transport state transitions, and coordinates between the core RTVI client and React components.

## Overview

The RTVI Web Demo uses a hybrid state management approach that combines:

1. RTVIClient state - Core state for voice transport, connection, and processing
2. React component state - UI and user interaction state  
3. Specialized helpers - For specific state domains like LLM conversation and metrics

```mermaid
flowchart TD
    subgraph "Client State"
        rtviClient["RTVIClient"]
        transportState["Transport State"]
        clientEvents["Client Events"]
    end

    subgraph "React Component State"
        appState["App State"]
        sessionState["Session State"]
        configState["Configuration State"]
    end

    subgraph "Helper State"
        llmHelper["LLMHelper"]
        statsAggregator["StatsAggregator"]
    end

    rtviClient --> transportState
    rtviClient --> clientEvents
    
    transportState --> appState
    clientEvents --> sessionState
    
    rtviClient --> llmHelper
    clientEvents --> statsAggregator
    
    sessionState --> statsAggregator
```

Sources: [src/main.tsx:1-75](), [src/App.tsx:1-145](), [src/components/Session/index.tsx:1-216]()

## RTVIClient State

The foundation of the application's state is the `RTVIClient` which is initialized in `main.tsx` and provided to all components through React context.

### Transport State

The RTVIClient maintains a transport state that represents the connection lifecycle:

```mermaid
stateDiagram-v2
    [*] --> disconnected
    disconnected --> initializing: initDevices()
    initializing --> initialized: devices ready
    initialized --> authenticating: connect()
    authenticating --> connecting: authenticated
    connecting --> connected: connection established
    connected --> ready: bot ready
    
    ready --> disconnected: disconnect()
    connected --> disconnected: disconnect()
    connecting --> disconnected: error/disconnect
    authenticating --> disconnected: error/disconnect
    
    disconnected --> error: initialization error
    authenticating --> error: authentication error
    connecting --> error: connection error
    connected --> error: session error
    
    error --> disconnected: reset
```

Sources: [src/App.tsx:22-56](), [src/App.tsx:58-92]()

### Accessing Transport State

The application accesses the transport state using the `useRTVIClientTransportState` hook:

```tsx
const transportState = useRTVIClientTransportState();
```

The transport state determines the overall application state and drives UI transitions between configuration, connection, and active session states.

Sources: [src/App.tsx:24](), [src/App.tsx:37-56]()

### Client Events

The RTVIClient emits events that components can listen to using the `useRTVIClientEvent` hook:

```mermaid
flowchart LR
    rtviClient["RTVIClient"]
    
    subgraph "Events"
        botReady["RTVIEvent.BotReady"]
        metrics["RTVIEvent.Metrics"]
        botStarted["RTVIEvent.BotStartedSpeaking"]
        botStopped["RTVIEvent.BotStoppedSpeaking"]
        userTranscript["RTVIEvent.UserTranscript"]
        botTranscript["RTVIEvent.BotTranscript"]
    end
    
    rtviClient --> botReady
    rtviClient --> metrics
    rtviClient --> botStarted
    rtviClient --> botStopped
    rtviClient --> userTranscript
    rtviClient --> botTranscript
    
    botReady --> |"triggers greeting"| llmHelper["LLMHelper"]
    metrics --> |"captures metrics"| statsAgg["StatsAggregator"]
    botStopped --> |"updates session state"| hasStarted["hasStarted state"]
```

Sources: [src/components/Session/index.tsx:42-69]()

## React Component State

The application uses React's `useState` hook to manage UI state across several key components.

### App Component State

The App component maps the transport state to a simpler app state model:

```tsx
const [appState, setAppState] = useState<
  "idle" | "ready" | "connecting" | "connected"
>("idle");
```

Other key states include:
- `error`: Tracks error messages
- `startAudioOff`: Controls initial microphone state

Sources: [src/App.tsx:24-29](), [src/App.tsx:37-56]()

### Session Component State

The Session component manages several UI-specific states:

```tsx
const [hasStarted, setHasStarted] = useState(false);
const [showDevices, setShowDevices] = useState(false);
const [showStats, setShowStats] = useState(false);
const [muted, setMuted] = useState(startAudioOff);
```

These states control:
- Session activity status
- UI modals for device configuration and statistics
- Microphone mute state

Sources: [src/components/Session/index.tsx:35-39](), [src/components/Session/index.tsx:109-112]()

## State Synchronization

A critical aspect of the application is how it synchronizes between the RTVIClient state and the React component state.

```mermaid
sequenceDiagram
    participant User
    participant App
    participant RTVIClient
    participant Session
    
    User->>App: Enter application
    App->>RTVIClient: initDevices()
    RTVIClient-->>App: Transport state: initialized
    App->>App: setAppState("ready")
    
    User->>App: Click Start
    App->>RTVIClient: connect()
    RTVIClient-->>App: Transport state: connecting
    App->>App: setAppState("connecting")
    
    RTVIClient-->>App: Transport state: connected
    App->>App: setAppState("connected")
    App->>Session: Render Session component
    
    RTVIClient-->>Session: RTVIEvent.BotReady
    Session->>RTVIClient: LLMHelper.appendToMessages()
    
    RTVIClient-->>Session: RTVIEvent.BotStoppedSpeaking
    Session->>Session: setHasStarted(true)
    Session->>RTVIClient: enableMic(true)
    
    User->>Session: Toggle microphone
    Session->>RTVIClient: enableMic(muted)
    Session->>Session: setMuted(!muted)
    
    User->>Session: Click End
    Session->>RTVIClient: disconnect()
    Session->>App: onLeave()
    App->>App: window.location.reload()
```

Sources: [src/App.tsx:31-56](), [src/App.tsx:58-92](), [src/components/Session/index.tsx:35-95]()

## Specialized Helper State

The application uses specialized helpers to manage specific state domains.

### LLMHelper

The `LLMHelper` manages conversation state for the language model:
- Registered with RTVIClient in main.tsx
- Accessed in Session component via `rtviClient.getHelper<LLMHelper>("llm")`
- Used to append messages to the conversation when the bot is ready

Sources: [src/main.tsx:33-40](), [src/components/Session/index.tsx:34](), [src/components/Session/index.tsx:44-52]()

### StatsAggregator

The `StatsAggregator` manages performance metrics:
- Created when Session component mounts
- Updated via RTVIEvent.Metrics events
- Provides data for the Stats component

Sources: [src/components/Session/index.tsx:54-61](), [src/components/Session/index.tsx:84-87]()

## Error State Management

The application handles errors at multiple levels:

1. Connection errors in App component:
   - Rate limit errors (429)
   - Authentication failures
   - Bot join failures

2. Session errors:
   - Monitoring transport state for "error"
   - Automatically leaving session on error

```mermaid
flowchart TD
    subgraph "App Error Handling"
        connect["connect()"]
        timeout["setTimeout(BOT_READY_TIMEOUT)"]
        
        connect --> |"RTVIError"| errorState["setError()"]
        timeout --> |"bot not ready"| errorState
    end
    
    subgraph "Session Error Handling"
        transportState["transport state"]
        transportState --> |"=== 'error'"| leaveSession["onLeave()"]
    end
    
    errorState --> renderError["Render error alert"]
    leaveSession --> disconnect["rtviClient.disconnect()"]
```

Sources: [src/App.tsx:58-92](), [src/App.tsx:94-100](), [src/components/Session/index.tsx:89-95]()

## State Flow During Application Lifecycle

The complete state flow through the application lifecycle can be summarized as:

1. **Initialization**:
   - RTVIClient created in main.tsx
   - LLMHelper registered with client
   - Initial App state set to "idle"

2. **Device Setup**:
   - RTVIClient.initDevices() called
   - Transport state transitions to "initialized"
   - App state changes to "ready"

3. **Connection**:
   - User clicks Start
   - RTVIClient.connect() called
   - App state changes to "connecting"
   - On success, transport state becomes "connected" then "ready"
   - App state changes to "connected"
   - Session component renders

4. **Active Session**:
   - RTVIEvent.BotReady triggers greeting
   - RTVIEvent.BotStoppedSpeaking sets hasStarted to true
   - User interactions (mic toggle, etc.) update session state
   - Metrics events update StatsAggregator

5. **Session End**:
   - User clicks End
   - RTVIClient.disconnect() called
   - Page reloads to reset application state

Sources: [src/main.tsx:19-40](), [src/App.tsx:31-92](), [src/components/Session/index.tsx:31-112]()

---

# Page: Session System

# Session System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Session/Agent/index.tsx](src/components/Session/Agent/index.tsx)
- [src/components/Session/index.tsx](src/components/Session/index.tsx)

</details>



The Session System is the core component that manages the active conversation between the user and the AI agent in the RTVI Web Demo. This page documents how the Session component orchestrates the interaction between user inputs, the agent's responses, and the various UI elements that facilitate this conversation.

For information about the Agent component specifically, see [Agent Component](#4.1). For details about user input handling, see [User Input Interface](#4.2).

## Overview

The Session System activates after the user completes configuration and connects to the RTVI backend. It provides the conversational interface, microphone controls, real-time performance metrics, and session management options. The Session component serves as the orchestrator of the conversation experience, coordinating between the user interface elements and the underlying RTVI client.

```mermaid
graph TD
    subgraph "Session System"
        session["Session Component"]
        agent["Agent Component"]
        userMic["UserMicBubble"]
        dialogConfig["Configuration Dialog"]
        statsTray["Stats Panel"]
        controlBar["Session Controls"]
    end

    subgraph "External Components"
        rtviClient["RTVIClient"]
        llmHelper["LLM Helper"]
        statsAggregator["StatsAggregator"]
    end

    session -->|"renders"| agent
    session -->|"renders"| userMic
    session -->|"renders"| controlBar
    session -->|"conditionally shows"| dialogConfig
    session -->|"conditionally shows"| statsTray
    
    session -->|"uses"| rtviClient
    session -->|"retrieves"| llmHelper
    session -->|"creates"| statsAggregator
    
    agent -->|"uses"| statsAggregator
    agent -->|"updates from"| rtviClient
    userMic -->|"controls"| rtviClient

    controlBar -->|"interrupt"| rtviClient
    controlBar -->|"configure"| dialogConfig
    controlBar -->|"show stats"| statsTray
    controlBar -->|"end session"| session
```

Sources: [src/components/Session/index.tsx:31-216](). [src/components/Session/Agent/index.tsx:15-71]()

## Key Components

The Session System consists of several interconnected components that work together to provide a seamless conversation experience:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Session | Main container that orchestrates the conversation | `Session` component in index.tsx |
| Agent | Visual representation of the AI assistant | `Agent` component in Agent/index.tsx |
| UserMicBubble | Controls for user microphone input | External component used by Session |
| Configuration Dialog | Modal for adjusting settings mid-session | Rendered conditionally within Session |
| Stats Panel | Shows performance metrics | Rendered conditionally within Session |
| Session Controls | Buttons for managing the session | Footer section in Session component |

Sources: [src/components/Session/index.tsx:127-211](). [src/components/Session/Agent/index.tsx:15-69]()

## Session Lifecycle

The Session component manages a complete lifecycle from initialization to termination of a conversation with the AI agent.

```mermaid
sequenceDiagram
    participant User
    participant Session
    participant RTVIClient
    participant Agent
    
    Session->>Session: Initialize (hasStarted=false, muted=startAudioOff)
    Session->>RTVIClient: Get LLM Helper
    Session->>Session: Create StatsAggregator
    
    RTVIClient->>Session: BotReady event
    Session->>RTVIClient: llmHelper.appendToMessages("Greet the user")
    RTVIClient->>Agent: Start speaking (greeting)
    RTVIClient->>Session: BotStoppedSpeaking event
    Session->>Session: setHasStarted(true)
    
    alt If not startAudioOff
        Session->>RTVIClient: enableMic(true)
    end
    
    Note over User,Agent: Active conversation
    
    User->>Session: Toggle Mic Button
    Session->>RTVIClient: enableMic(muted)
    Session->>Session: setMuted(!muted)
    
    User->>Session: Interrupt Button
    Session->>RTVIClient: action({service:"tts", action:"interrupt"})
    
    User->>Session: Show Stats Button
    Session->>Session: setShowStats(true)
    Session->>User: Display Stats Panel
    
    User->>Session: Configure Button
    Session->>Session: setShowDevices(true)
    Session->>User: Display Configuration Dialog
    
    User->>Session: End Button
    Session->>Session: onLeave()
    Session->>RTVIClient: disconnect()
```

Sources: [src/components/Session/index.tsx:42-95](). [src/components/Session/index.tsx:109-125]()

## State Management

The Session component manages several pieces of state that control the conversation flow and user interface:

| State Variable | Purpose | Initialization | Updates |
|----------------|---------|---------------|---------|
| hasStarted | Tracks if conversation has begun | `false` | Set to `true` after bot finishes first utterance |
| showDevices | Controls configuration dialog visibility | `false` | Toggled by settings button |
| showStats | Controls statistics panel visibility | `false` | Toggled by stats button |
| muted | Tracks microphone mute status | `startAudioOff` prop | Toggled by microphone button |

The component also responds to the transport state passed as a prop, and automatically triggers the leave action if an error occurs.

Sources: [src/components/Session/index.tsx:35-38](). [src/components/Session/index.tsx:63-69](). [src/components/Session/index.tsx:89-94]()

## Event Handling

The Session component listens for several events from the RTVI client and responds accordingly:

```mermaid
graph TD
    subgraph "RTVI Events"
        botReady["RTVIEvent.BotReady"]
        metrics["RTVIEvent.Metrics"]
        botStoppedSpeaking["RTVIEvent.BotStoppedSpeaking"]
    end

    subgraph "Session Handlers"
        greetUser["Prompt bot to greet user"]
        collectMetrics["Collect performance metrics"]
        markStarted["Mark conversation as started"]
    end

    botReady -->|"triggers"| greetUser
    metrics -->|"triggers"| collectMetrics
    botStoppedSpeaking -->|"triggers"| markStarted

    greetUser -->|"calls"| llmHelper["llmHelper.appendToMessages()"]
    collectMetrics -->|"calls"| statsAggregator["statsAggregator.addStat()"]
    markStarted -->|"calls"| setHasStarted["setHasStarted(true)"]
```

Sources: [src/components/Session/index.tsx:44-69]()

## User Interface Components

The Session UI consists of several key elements arranged to provide an intuitive conversation experience:

1. **Agent Display Area**: Shows the AI agent avatar, model badge, and latency information
2. **User Microphone Bubble**: Provides visual feedback and control of the user's microphone
3. **Control Bar**: Contains buttons for interrupting the bot, viewing statistics, configuring settings, and ending the session
4. **Modal Dialogs**: Configuration dialog and statistics panel that appear when activated

```mermaid
graph TB
    subgraph "Session UI Structure"
        sessionContainer["Session Container"]
        dialogModal["Configuration Dialog Modal"]
        statsPortal["Stats Portal"]
        
        agentSection["Agent Section"]
        micBubble["User Mic Bubble"]
        footerControls["Footer Controls"]
        
        agentCard["Agent Card"]
        interruptBtn["Interrupt Button"]
        statsBtn["Stats Button"]
        configBtn["Configure Button"]
        endBtn["End Button"]
    end
    
    sessionContainer -->|"contains"| dialogModal
    sessionContainer -->|"portal to #tray"| statsPortal
    sessionContainer -->|"contains"| agentSection
    sessionContainer -->|"contains"| footerControls
    
    agentSection -->|"contains"| agentCard
    agentSection -->|"contains"| micBubble
    
    agentCard -->|"renders"| agent["Agent Component"]
    
    footerControls -->|"contains"| interruptBtn
    footerControls -->|"contains"| statsBtn
    footerControls -->|"contains"| configBtn
    footerControls -->|"contains"| endBtn
```

Sources: [src/components/Session/index.tsx:127-211]()

## Interaction with the Agent Component

The Session component acts as a container for the Agent component, which represents the AI assistant in the conversation. It passes down key properties:

- `isReady`: Derived from the transport state to indicate if the backend connection is ready
- `statsAggregator`: For tracking and displaying performance metrics

The Agent component handles its own internal state for showing the AI's status (initializing, connected, or disconnected) and renders the visual representation of the AI.

Sources: [src/components/Session/index.tsx:154-160](). [src/components/Session/Agent/index.tsx:15-69]()

## Microphone Management

The Session component provides a dedicated UserMicBubble component for controlling the user's microphone. This component:

1. Shows when the conversation has started (`active` prop)
2. Displays the current mute status (`muted` prop)
3. Allows the user to toggle mute state via the `handleMute` callback

The Session component handles the actual microphone logic by:
- Maintaining the muted state variable
- Calling `rtviClient.enableMic()` to toggle the microphone
- Automatically enabling the microphone when the conversation starts (if not explicitly muted)

Sources: [src/components/Session/index.tsx:73-82](). [src/components/Session/index.tsx:109-112](). [src/components/Session/index.tsx:162-166]()

## Conversation Controls

The Session component provides several controls for managing the conversation:

1. **Interrupt Button**: Sends a command to the TTS service to stop the current utterance
2. **Stats Button**: Toggles the visibility of the performance statistics panel
3. **Configure Button**: Opens the configuration dialog to adjust settings
4. **End Button**: Terminates the session and returns to the previous screen

These controls are implemented as buttons in the footer section of the component.

Sources: [src/components/Session/index.tsx:114-125](). [src/components/Session/index.tsx:169-208]()

## Performance Monitoring

The Session component creates and maintains a StatsAggregator instance to track performance metrics throughout the conversation. This aggregator:

1. Is initialized when the Session component mounts
2. Collects metrics from the RTVI client's Metrics events
3. Is passed to the Agent component and Stats panel for display

This enables real-time monitoring of system performance, particularly focusing on time-to-first-byte (TTFB) metrics that indicate responsiveness.

Sources: [src/components/Session/index.tsx:54-61](). [src/components/Session/index.tsx:84-87]()

## Integration with RTVI Client

The Session system integrates closely with the RTVI client to manage the communication with the backend services:

1. Accesses the client via the `useRTVIClient` hook
2. Retrieves the LLM helper to send prompts to the language model
3. Registers event listeners for key events (BotReady, Metrics, BotStoppedSpeaking)
4. Controls the microphone state via the client
5. Sends interrupt commands to the TTS service

This integration allows the Session system to serve as the bridge between the user interface and the underlying voice AI technology.

Sources: [src/components/Session/index.tsx:33-34](). [src/components/Session/index.tsx:44-69](). [src/components/Session/index.tsx:114-125]()

---

# Page: Agent Component

# Agent Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierrc](.prettierrc)
- [package-lock.json](package-lock.json)
- [src/components/Session/Agent/index.tsx](src/components/Session/Agent/index.tsx)
- [src/components/Session/Agent/model.tsx](src/components/Session/Agent/model.tsx)

</details>



The Agent Component represents the AI assistant in the RTVI web demo, providing the visual interface and status indicators for the conversational agent. This component is responsible for displaying the AI agent's state, model information, and performance metrics during an active session.

## Purpose and Scope

The Agent Component serves as the primary visual representation of the AI in the conversation interface. It sits within the Session component and handles:

- Displaying the AI assistant's visual representation (avatar)
- Showing the current LLM model in use 
- Presenting latency and performance metrics
- Managing the agent's visual state based on connection status

For information about user input and microphone controls, see [User Input Interface](#4.2).

## Component Architecture

The Agent Component follows a simple but effective architecture that connects the RTVI client events to the visual representation:

```mermaid
flowchart TD
    subgraph "Agent Component"
        Agent["Agent Component"]
        ModelBadge["ModelBadge Component"]
        Avatar["Avatar Component"]
        Latency["Latency Component"]
        
        Agent --> ModelBadge
        Agent --> Avatar
        Agent --> Latency
    end
    
    subgraph "External Dependencies"
        RTVIClient["RTVI Client"]
        StatsAgg["StatsAggregator"]
        Session["Session Component"]
    end
    
    Session -->|"props: isReady,\nstatsAggregator"| Agent
    RTVIClient -->|"RTVIEvent.BotDisconnected"| Agent
    RTVIClient -->|"getServiceOptionValueFromConfig"| ModelBadge
    RTVIClient -->|"RTVIEvent.Config"| ModelBadge
    Agent -->|"passes statsAggregator"| Latency
    StatsAgg -.->|"provides metrics"| Latency
```

Sources:
- [src/components/Session/Agent/index.tsx:15-69]()
- [src/components/Session/Agent/model.tsx:7-34]()

## State Management

The Agent Component manages two key pieces of state:

1. `hasStarted`: Indicates whether the agent is active and ready
2. `botStatus`: Tracks the connection status of the agent (initializing, connected, disconnected)

```mermaid
stateDiagram-v2
    [*] --> "initializing"
    "initializing" --> "connected": isReady = true
    "connected" --> "disconnected": RTVIEvent.BotDisconnected
    "disconnected" --> [*]: Component unmount
```

Sources:
- [src/components/Session/Agent/index.tsx:20-23]()
- [src/components/Session/Agent/index.tsx:25-41]()

## Component Breakdown

The Agent component is composed of several smaller components that work together to provide the complete agent experience:

### Main Agent Component

The primary container component that orchestrates the other components and manages state.

```typescript
export const Agent: React.FC<{
  isReady: boolean;
  statsAggregator: StatsAggregator;
}> = memo(
  ({ isReady, statsAggregator }) => {
    // State management and event handling
    // ...

    return (
      <div className={styles.agent}>
        <div className={cx}>
          <ModelBadge />
          {!hasStarted ? (
            <span className={styles.loader}>
              <Loader2 size={32} className="animate-spin" />
            </span>
          ) : (
            <Avatar />
          )}
        </div>
        <footer className={styles.agentFooter}>
          <Latency
            started={hasStarted}
            botStatus={botStatus}
            statsAggregator={statsAggregator}
          />
        </footer>
      </div>
    );
  }
);
```

Sources:
- [src/components/Session/Agent/index.tsx:15-69]()

### ModelBadge Component

Displays the current LLM model being used by the agent. It queries the RTVI client for the current model configuration and updates when configuration changes occur.

```typescript
const ModelBadge: React.FC = () => {
  const rtviClient = useRTVIClient()!;
  const [model, setModel] = React.useState<string | undefined>();

  // Get initial model value
  React.useEffect(() => {
    const getInitialModel = async () => {
      const modelValue = await rtviClient.getServiceOptionValueFromConfig(
        "llm",
        "model"
      );
      setModel(modelValue as string);
    };
    getInitialModel();
  }, [rtviClient]);

  // Update model when config changes
  useRTVIClientEvent(
    RTVIEvent.Config,
    useCallback((config: RTVIClientConfigOption[]) => {
      const llmConfig = config.find((c) => c.service === "llm");
      const modelOption = llmConfig?.options.find(
        (opt) => opt.name === "model"
      );
      setModel(modelOption?.value as string);
    }, [])
  );

  return <div className={styles.modelBadge}>{model}</div>;
};
```

Sources:
- [src/components/Session/Agent/model.tsx:7-34]()

### Avatar Component

Provides the visual representation of the AI agent. This component is imported from "./avatar" but not fully shown in the provided code snippets.

Sources:
- [src/components/Session/Agent/index.tsx:10]()
- [src/components/Session/Agent/index.tsx:54]()

### Latency Component

Displays performance metrics for the agent, such as response times and processing speeds. It receives the `statsAggregator` from the Agent component and uses it to display performance information.

Sources:
- [src/components/Session/Agent/index.tsx:7]()
- [src/components/Session/Agent/index.tsx:59-63]()

## Event Flow and Lifecycle

The Agent component follows a specific lifecycle and event flow that determines its behavior:

```mermaid
sequenceDiagram
    participant S as Session Component
    participant A as Agent Component
    participant RC as RTVI Client
    participant M as ModelBadge
    participant AV as Avatar
    participant L as Latency

    S->>A: Render with isReady=false
    A->>M: Render ModelBadge
    M->>RC: getServiceOptionValueFromConfig("llm", "model")
    RC-->>M: Return current model
    A->>L: Render with started=false
    
    note over S,A: When session is ready
    S->>A: Update isReady=true
    A->>A: setHasStarted(true)
    A->>A: setBotStatus("connected")
    A->>AV: Render Avatar
    A->>L: Update started=true
    
    note over RC,A: When bot disconnects
    RC->>A: RTVIEvent.BotDisconnected
    A->>A: setHasStarted(false)
    A->>A: setBotStatus("disconnected")
    A->>L: Update botStatus="disconnected"
    
    note over A: On component unmount
    A->>A: setHasStarted(false)
```

Sources:
- [src/components/Session/Agent/index.tsx:25-41]()
- [src/components/Session/Agent/model.tsx:11-30]()

## Visual States

The Agent component has three main visual states:

| State | Conditions | Visual Representation |
|-------|------------|----------------------|
| Initializing | `!hasStarted && botStatus === "initializing"` | Loading spinner |
| Connected | `hasStarted && botStatus === "connected"` | Avatar visible |
| Disconnected | `botStatus === "disconnected"` | Latency component shows disconnected status |

Sources:
- [src/components/Session/Agent/index.tsx:43-56]()
- [src/components/Session/Agent/index.tsx:59-63]()

## Integration with RTVI Client

The Agent component integrates closely with the RTVI (Realtime Voice Inference) client through React hooks:

- `useRTVIClient`: Used by ModelBadge to access the client instance
- `useRTVIClientEvent`: Used to listen for events from the client

This integration allows the Agent to respond to changes in the RTVI client's state and to display relevant information about the current conversation.

```mermaid
flowchart TB
    subgraph "Agent Component Integration"
        Agent["Agent Component"]
        MB["ModelBadge"]
        Latency["Latency Component"]
    end
    
    subgraph "RTVI System"
        RC["RTVI Client"]
        LLM["LLM Helper"]
        SA["StatsAggregator"]
    end
    
    RC -->|"BotDisconnected event"| Agent
    RC -->|"Config event"| MB
    RC -->|"getServiceOptionValueFromConfig"| MB
    
    SA -->|"Provides metrics"| Latency
    
    Agent -->|"Renders"| MB
    Agent -->|"Renders"| Latency
    
    LLM -.->|"Affects model"| RC
```

Sources:
- [src/components/Session/Agent/index.tsx:32-38]()
- [src/components/Session/Agent/model.tsx:8-30]()

## Performance Considerations

The Agent component is wrapped in a `React.memo` higher-order component to optimize rendering performance. This prevents unnecessary re-renders when the parent component changes but the `isReady` prop remains the same.

```typescript
export const Agent: React.FC<{
  isReady: boolean;
  statsAggregator: StatsAggregator;
}> = memo(
  ({ isReady, statsAggregator }) => {
    // Component implementation
  },
  (p, n) => p.isReady === n.isReady
);
```

This optimization ensures that the Agent component only re-renders when the `isReady` prop changes, improving the overall performance of the application.

Sources:
- [src/components/Session/Agent/index.tsx:15-69]()

## Summary

The Agent component serves as the visual representation of the AI assistant in the RTVI web demo. It manages the display of the agent's status, the current model being used, and performance metrics. By integrating with the RTVI client, it responds to changes in the conversation state and provides real-time feedback to the user about the status of their interaction with the AI assistant.

---

# Page: User Input Interface

# User Input Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Session/Agent/avatar.tsx](src/components/Session/Agent/avatar.tsx)
- [src/components/Session/ExpiryTimer/index.tsx](src/components/Session/ExpiryTimer/index.tsx)
- [src/components/Session/TranscriptOverlay/index.tsx](src/components/Session/TranscriptOverlay/index.tsx)
- [src/components/Setup/DeviceSelect.tsx](src/components/Setup/DeviceSelect.tsx)
- [src/components/UserMicBubble/index.tsx](src/components/UserMicBubble/index.tsx)
- [src/components/UserMicBubble/styles.module.css](src/components/UserMicBubble/styles.module.css)

</details>



This document details the components and system responsible for capturing and visually representing user audio input in the RTVI web demo. The User Input Interface primarily consists of the microphone selection component and the visual feedback elements that show microphone status and audio levels.

For information about how the audio is processed after capture, see [Voice Processing Pipeline](#6).

## System Overview

The User Input Interface provides several key functions:
- Microphone device selection
- Visual feedback on microphone status (active, muted)
- Audio level visualization
- User control for toggling microphone state

```mermaid
flowchart TD
    subgraph "User Input System"
        userMic["UserMicBubble"]
        deviceSelect["DeviceSelect"]
        audioIndicator["AudioIndicatorBar"]
    end
    
    userMic -->|"toggle mute"| rtviClient["RTVIClient"]
    deviceSelect -->|"update mic selection"| rtviClient
    rtviClient -->|"LocalAudioLevel event"| userMic
    rtviClient -->|"provides device list"| deviceSelect
    deviceSelect -->|"includes"| audioIndicator
    
    subgraph "Session Component"
        session["Session Component"]
        session -->|"renders"| userMic
        session -->|"controls mic state"| userMic
    end
    
    subgraph "Configuration Component"
        config["Configuration"]
        config -->|"renders"| deviceSelect
    end
```

Sources: [src/components/UserMicBubble/index.tsx](), [src/components/Setup/DeviceSelect.tsx]()

## Components

### Device Selection

The `DeviceSelect` component allows users to choose which microphone to use during the conversation. It's used during the setup/configuration phase of the application.

```mermaid
flowchart TD
    deviceSelect["DeviceSelect Component"]
    mediaDevicesHook["useRTVIClientMediaDevices Hook"]
    selectUI["Select UI Component"]
    audioMeter["AudioIndicatorBar"]
    
    deviceSelect -->|"uses"| mediaDevicesHook
    mediaDevicesHook -->|"provides"| deviceData["Data:
    - availableMics
    - selectedMic
    - updateMic"]
    
    deviceSelect -->|"renders"| selectUI
    deviceSelect -->|"renders"| audioMeter
    
    selectUI -->|"onChange"| updateMic["updateMic(deviceId)"]
    updateMic -->|"updates"| rtviClient["RTVIClient"]
```

Sources: [src/components/Setup/DeviceSelect.tsx]()

The `DeviceSelect` component uses the `useRTVIClientMediaDevices` hook from the realtime-ai-react library to:
1. Retrieve a list of available microphone devices
2. Get the currently selected microphone
3. Update the selected microphone when the user makes a change

Key implementation details:
- The component renders a dropdown select list of available microphones
- It includes an optional audio level meter to provide visual feedback
- When a new device is selected, it calls `updateMic()` to notify the RTVIClient

Code reference: [src/components/Setup/DeviceSelect.tsx:13-64]()

### User Microphone Bubble

The `UserMicBubble` component provides a visual representation of the microphone state and audio level. It serves both as an indicator and as a control for muting/unmuting the microphone.

```mermaid
flowchart TD
    userMicBubble["UserMicBubble Component"]
    audioIndicator["AudioIndicatorBubble"]
    rtviClient["RTVIClient"]
    
    subgraph "Visual States"
        active["Active State"]
        muted["Muted State"]
        blocked["Blocked State"]
    end
    
    userMicBubble -->|"renders"| audioIndicator
    userMicBubble -->|"onClick"| toggleMute["handleMute()"]
    rtviClient -->|"LocalAudioLevel event"| audioIndicator
    
    userMicBubble -->|"conditionally applies"| active
    userMicBubble -->|"conditionally applies"| muted
    userMicBubble -->|"conditionally applies"| blocked
```

Sources: [src/components/UserMicBubble/index.tsx](), [src/components/UserMicBubble/styles.module.css]()

The `UserMicBubble` has three primary states:
1. **Active (canTalk)**: Microphone is active and user can speak
2. **Muted**: Microphone is connected but muted
3. **Blocked**: Microphone is not available or disabled

Each state has distinct visual styling that provides clear feedback to the user about their current microphone status.

#### Audio Level Visualization

Inside the `UserMicBubble`, the `AudioIndicatorBubble` component renders a visual representation of the audio level:

```typescript
const AudioIndicatorBubble: React.FC = () => {
  const volRef = useRef<HTMLDivElement>(null);

  useRTVIClientEvent(
    RTVIEvent.LocalAudioLevel,
    useCallback((volume: number) => {
      if (volRef.current) {
        const v = Number(volume) * 1.75;
        volRef.current.style.transform = `scale(${Math.max(0.1, v)})`;
      }
    }, [])
  );

  return <div ref={volRef} className={styles.volume} />;
};
```

Sources: [src/components/UserMicBubble/index.tsx:9-23]()

The audio level visualization works by:
1. Listening for `LocalAudioLevel` events from the RTVIClient
2. Scaling an inner div element proportionally to the audio level
3. Using CSS transitions to create a smooth visual effect

## Microphone State Management

The User Input Interface manages several states for the microphone system:

```mermaid
stateDiagram-v2
    [*] --> Configuring
    Configuring --> Connected: Device selected
    Connected --> Active: Session starts
    
    state Active {
        [*] --> Unmuted
        Unmuted --> Muted: User clicks mic
        Muted --> Unmuted: User clicks mic
    }
    
    Active --> Blocked: Session ends/paused
    Blocked --> Active: Session resumes
    Active --> [*]: Session terminated
```

Sources: [src/components/UserMicBubble/index.tsx]()

The microphone state is controlled through props passed to the `UserMicBubble` component:

```typescript
interface Props {
  active: boolean;  // Is the session active and can take input
  muted: boolean;   // Is the microphone currently muted
  handleMute: () => void;  // Function to toggle mute state
}
```

Sources: [src/components/UserMicBubble/index.tsx:25-29]()

The parent Session component is responsible for:
1. Tracking the overall session state (active/inactive)
2. Managing the mute state
3. Providing the handler for toggling the mute state

## Visual Design System

The `UserMicBubble` uses a sophisticated visual design system to communicate state to the user:

| State | Visual Appearance | CSS Classes | Purpose |
|-------|-------------------|-------------|---------|
| Active & Unmuted | Green pulsing circle with mic icon | `canTalk` | Indicates user can speak |
| Active & Muted | Red circle with mic-off icon | `muted` | Indicates microphone is muted |
| Inactive | Grey circle with pause icon | `blocked` | Indicates session is paused/inactive |

Sources: [src/components/UserMicBubble/styles.module.css]()

Key visual elements include:
- Circle border animations for different states
- Pulsing effects for the muted state
- Audio level visualization for the active state
- Clear iconography (Mic, MicOff, Pause) to indicate state

The CSS module implements these effects through:
- CSS animations for pulsing effects
- CSS transitions for smooth state changes
- Dynamic scaling based on audio input
- Carefully chosen colors for different states

Code reference: [src/components/UserMicBubble/styles.module.css:1-173]()

## User Input Interface Integration

The User Input Interface integrates with other components in the system as follows:

```mermaid
flowchart LR
    subgraph "User Input Interface"
        deviceSelect["DeviceSelect"]
        userMicBubble["UserMicBubble"]
    end
    
    subgraph "Application Components"
        config["Configuration Component"]
        session["Session Component"]
        rtviClient["RTVIClient"]
    end
    
    config -->|"renders during setup"| deviceSelect
    session -->|"renders during conversation"| userMicBubble
    
    deviceSelect -->|"updateMic(deviceId)"| rtviClient
    rtviClient -->|"availableMics"| deviceSelect
    
    userMicBubble -->|"handleMute()"| session
    session -->|"enableMic(status)"| rtviClient
    rtviClient -->|"LocalAudioLevel event"| userMicBubble
```

Sources: [src/components/UserMicBubble/index.tsx](), [src/components/Setup/DeviceSelect.tsx]()

## Usage Flow

The typical usage flow for the User Input Interface is:

1. **Setup Phase**:
   - User accesses the application
   - `DeviceSelect` component renders as part of configuration
   - User selects preferred microphone
   - Configuration is saved to RTVIClient

2. **Conversation Phase**:
   - Session begins and `UserMicBubble` renders
   - User can toggle mute state by clicking the bubble
   - Audio level visualization provides feedback when speaking
   - Visual state changes indicate current microphone status

This provides a seamless and intuitive interface for users to control their audio input during the conversation with the AI agent.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Configuration/ModelSelect.tsx](src/components/Configuration/ModelSelect.tsx)
- [src/components/Configuration/VoiceSelect.tsx](src/components/Configuration/VoiceSelect.tsx)
- [src/components/Configuration/index.tsx](src/components/Configuration/index.tsx)
- [src/config.ts](src/config.ts)

</details>



The Configuration System in the RTVI Web Demo provides a framework for customizing and controlling the behavior of the voice conversation experience. This system allows users to select different language models, voices, and adjust other parameters that affect how the AI agent communicates and responds.

## Purpose and Scope

This document covers the configuration architecture, components, and update mechanisms that enable runtime customization of the RTVI demo. The configuration system primarily focuses on:

- Selecting and configuring the Large Language Model (LLM)
- Configuring Text-to-Speech (TTS) voices
- Managing default settings and predefined options
- Handling runtime configuration updates

For information about the Voice Activity Detection (VAD) settings, see [Voice Activity Detection](#6.1).

## Configuration Architecture

The configuration system consists of three main parts:

1. **Configuration Definitions**: Constants, types, and default values defined in the config file
2. **Configuration UI Components**: React components that provide user interfaces for changing settings
3. **Configuration Update Mechanism**: Logic to apply configuration changes to the RTVI client

```mermaid
flowchart TD
    subgraph "Configuration Definitions"
        configFile["config.ts"]
        llmModels["LLM Models"]
        ttsVoices["TTS Voices"]
        defaultConfig["Default Config"]
    end
    
    subgraph "Configuration UI Components"
        configComponent["Configuration Component"]
        modelSelect["ModelSelect Component"]
        voiceSelect["VoiceSelect Component"]
    end
    
    subgraph "RTVI Client"
        client["RTVIClient"]
        llmHelper["LLMHelper"]
    end
    
    configFile --> llmModels
    configFile --> ttsVoices
    configFile --> defaultConfig
    
    llmModels --> modelSelect
    ttsVoices --> voiceSelect
    
    modelSelect --> configComponent
    voiceSelect --> configComponent
    
    configComponent -- "updateConfig()" --> client
    client -- "getHelper()" --> llmHelper
    llmHelper -- "appendToMessages()" --> client
```

Sources:
- [src/config.ts:1-83]()
- [src/components/Configuration/index.tsx:1-74]()
- [src/components/Configuration/ModelSelect.tsx:1-30]()
- [src/components/Configuration/VoiceSelect.tsx:1-30]()

## Configuration Data Structure

The configuration system uses several key data structures to represent configuration options:

```mermaid
classDiagram
    class Voice {
        +string label
        +string id
    }
    
    class LLMModel {
        +string label
        +string id
    }
    
    class Language {
        +string language
        +string model_id
        +string code
        +string voice
    }
    
    class RTVIClientConfigOption {
        +string service
        +array options
    }
    
    RTVIClientConfigOption -- LLMModel: configures
    RTVIClientConfigOption -- Voice: configures
    Language -- Voice: references
```

### Configuration Types

| Type | Description | Properties | Example |
|------|-------------|------------|---------|
| `Voice` | Represents a TTS voice option | `label`, `id` | `{ label: "Default", id: "79a125e8-cd45-4c13-8a67-188112f4dd22" }` |
| `LLMModel` | Represents an LLM model option | `label`, `id` | `{ label: "LLama3 70b", id: "llama-3.1-70b-versatile" }` |
| `Language` | Represents a supported language | `language`, `model_id`, `code`, `voice` | `{ language: "English", model_id: "sonic-english", code: "en", voice: "79a125e8-cd45-4c13-8a67-188112f4dd22" }` |

Sources:
- [src/config.ts:16-31]()
- [src/config.ts:33-58]()

## Configuration Constants

The configuration system defines several important constants:

### System Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `BOT_READY_TIMEOUT` | 30 seconds | Maximum time to wait for the bot to become ready |
| `LATENCY_MIN` | 300ms | Minimum latency threshold for metrics |
| `LATENCY_MAX` | 3000ms | Maximum latency threshold for metrics |

### Voice Activity Detection Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `VAD_POSITIVE_SPEECH_THRESHOLD` | 0.8 | Threshold to determine speech detection |
| `VAD_NEGATIVE_SPEECH_THRESHOLD` | 0.65 | Threshold to determine speech end |
| `VAD_MIN_SPEECH_FRAMES` | 5 | Minimum frames required to trigger speech detection |
| `VAD_REDEMPTION_FRAMES` | 3 | Frames to wait before ending speech detection |
| `VAD_PRESPEECH_PAD_FRAMES` | 1 | Frames to include before speech start |

Sources:
- [src/config.ts:7-14]()

## Default Configuration

The system provides default configuration values for the LLM service:

```mermaid
flowchart TD
    subgraph "Default Configuration"
        defaultConfig["defaultConfig"]
        llmService["Service: llm"]
        modelOption["Option: model\nValue: meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo"]
        messagesOption["Option: initial_messages\nValue: system prompt"]
        runOnConfig["Option: run_on_config\nValue: true"]
    end
    
    defaultConfig --> llmService
    llmService --> modelOption
    llmService --> messagesOption
    llmService --> runOnConfig
```

The default LLM prompt sets up the AI assistant's persona and behavior guidelines:

```
You are a assistant called ExampleBot. You can ask me anything.
Keep responses brief and legible.
Your responses will converted to audio. Please do not include any special characters in your response other than '!' or '?'.
Start by briefly introducing yourself.
```

Sources:
- [src/config.ts:60-82]()

## Configuration Components

The configuration UI is built using three main React components:

1. **Configuration**: The parent component that coordinates configuration changes
2. **ModelSelect**: Component for selecting the LLM model
3. **VoiceSelect**: Component for selecting the TTS voice

### Configuration Component

The main `Configuration` component manages the user interface for changing configuration settings and handles the logic for applying those changes to the RTVI client. It takes a `showAllOptions` prop to conditionally display advanced options.

Key responsibilities:
- Accessing the RTVI client and LLM helper
- Providing methods to update configuration
- Rendering model and voice selection components
- Optionally triggering immediate LLM responses after configuration changes

Sources:
- [src/components/Configuration/index.tsx:10-71]()

### ModelSelect Component

The `ModelSelect` component renders a dropdown for selecting the LLM model. It:
- Receives an `onSelect` callback function
- Renders options based on the `llmModels` array from the configuration
- Triggers the callback when a selection is made

Sources:
- [src/components/Configuration/ModelSelect.tsx:12-27]()

### VoiceSelect Component

The `VoiceSelect` component renders a dropdown for selecting the TTS voice. It:
- Receives an `onSelect` callback function
- Renders options based on the `ttsVoices` array from the configuration
- Triggers the callback when a selection is made

Sources:
- [src/components/Configuration/VoiceSelect.tsx:12-27]()

## Configuration Update Flow

The configuration update process is a key functionality that allows runtime changes to the RTVI system behavior:

```mermaid
sequenceDiagram
    participant User
    participant ConfigUI as "Configuration UI"
    participant RTVIClient
    participant LLMHelper
    participant Backend as "RTVI Backend"
    
    User->>ConfigUI: Select new model/voice
    ConfigUI->>RTVIClient: updateConfig(serviceConfig, shouldInterrupt)
    Note over RTVIClient: Determine if interrupt needed
    RTVIClient->>Backend: Send configuration update
    
    alt Configuration change with immediate response
        ConfigUI->>LLMHelper: appendToMessages(message, runImmediately)
        LLMHelper->>RTVIClient: Process message
        RTVIClient->>Backend: Execute LLM request
        Backend->>RTVIClient: LLM response
        RTVIClient->>User: Audio/visual response
    end
```

The configuration update process follows these steps:

1. User selects a new model or voice in the UI
2. The relevant handler method (`handleModelChange` or `handleVoiceChange`) is called
3. The `updateConfig` method constructs a configuration object and sends it to the RTVI client
4. If appropriate, an immediate LLM response is triggered to acknowledge the change

For model changes, the system:
- Updates the LLM service configuration with the new model ID
- If the client is in "ready" state, sends a message to the LLM to acknowledge the change

For voice changes, the system:
- Updates the TTS service configuration with the new voice ID
- Prompts the LLM to ask the user about the new voice

Sources:
- [src/components/Configuration/index.tsx:16-61]()

## Integration with Application Flow

The Configuration system is part of the initial setup phase of the application:

```mermaid
flowchart LR
    splash["Splash Screen"] --> configure["Configure Component"]
    configure --> session["Session Component"]
    
    subgraph "Configure Component"
        deviceSelect["Device Selection"]
        configComponent["Configuration Component"]
        connectButton["Connect Button"]
    end
    
    deviceSelect --> configComponent
    configComponent --> connectButton
    connectButton --> session
```

The configuration UI is shown during the setup phase, before the user connects to the RTVI backend and starts a conversation. Once the user has configured the settings and clicked "Connect", the application transitions to the Session phase where the conversation with the AI agent takes place.

Sources:
- [src/components/Configuration/index.tsx:10-71]()

## Summary

The Configuration System provides a flexible framework for customizing the RTVI Web Demo experience. Through a combination of predefined options and UI components, users can select different LLM models and TTS voices, and the system handles applying these changes to the RTVI client, potentially with immediate feedback from the AI assistant to acknowledge the changes.

This system enables seamless customization without requiring application restarts, enhancing the interactive nature of the demo while maintaining a clean separation between configuration definition, UI representation, and runtime application.

---

# Page: Voice Processing Pipeline

# Voice Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Latency/index.tsx](src/components/Latency/index.tsx)
- [src/config.ts](src/config.ts)

</details>



This document details the voice processing pipeline in the RTVI Web Demo, explaining how audio input is captured, processed, and transmitted to generate AI responses. For information about Voice Activity Detection specifically, see [Voice Activity Detection](#6.1). For details on performance measurement, see [Performance Monitoring](#7).

## Pipeline Overview

The voice processing pipeline is the core system that enables real-time voice conversations with the AI agent. It handles the complete journey of audio - from capturing user speech through the microphone to delivering the AI's spoken response.

```mermaid
flowchart LR
    subgraph "Client-Side Processing"
        mic["Microphone Input"]
        vad["Voice Activity Detection (VAD)"]
        client["RTVIClient"]
        audioOut["Audio Output"]
    end

    subgraph "Backend Processing"
        backend["RTVI Backend API"]
        llm["Large Language Model"]
        tts["Text-to-Speech"]
    end

    mic --> vad
    vad -->|"Speech Events"| client
    client -->|"Audio Stream"| backend
    backend --> llm
    llm -->|"Generated Text"| tts
    tts -->|"Synthesized Audio"| client
    client --> audioOut
```

Sources: [src/components/Latency/index.tsx:145-178](). [src/config.ts:10-14]()

## Pipeline Components

### 1. Microphone Input Capture

The pipeline begins with capturing audio from the user's microphone. The system obtains the user's media track and creates a MediaStream for processing.

```mermaid
flowchart TD
    userMic["User Microphone"]
    mediaTrack["MediaTrack (local audio)"]
    mediaStream["MediaStream"]
    
    userMic -->|"Captured by browser"| mediaTrack
    mediaTrack -->|"Added to"| mediaStream
    mediaStream -->|"Processed by"| vad["VAD System"]
```

Sources: [src/components/Latency/index.tsx:36](). [src/components/Latency/index.tsx:149]()

### 2. Voice Activity Detection

The VAD component analyzes the audio stream to determine when the user is speaking. It's configured with thresholds for speech detection and manages state transitions.

```mermaid
flowchart LR
    subgraph "VAD Configuration"
        posThreshold["Positive Speech Threshold: 0.8"]
        negThreshold["Negative Speech Threshold: 0.65"]
        minFrames["Min Speech Frames: 5"]
        redemption["Redemption Frames: 3"]
        padFrames["Pre-speech Pad Frames: 1"]
    end

    subgraph "VAD States"
        silent["Silent State"]
        speaking["Speaking State"]
    end

    mediaStream["MediaStream"] --> vad["VAD Processor"]
    
    posThreshold --> vad
    negThreshold --> vad
    minFrames --> vad
    redemption --> vad
    padFrames --> vad
    
    vad -->|"onSpeechStart"| speaking
    vad -->|"onSpeechEnd\nonVADMisfire"| silent
    
    speaking -->|"Triggers"| userSpeaking["UserStartedSpeaking Event"]
```

Sources: [src/components/Latency/index.tsx:151-168](). [src/config.ts:10-14]()

### 3. Client-Server Communication

Once speech is detected and processed, the RTVIClient handles communication with the backend services.

```mermaid
sequenceDiagram
    participant User
    participant VAD as Voice Activity Detection
    participant Client as RTVIClient
    participant Backend as RTVI Backend
    participant LLM
    participant TTS as Text-to-Speech

    User->>VAD: Speaks into microphone
    VAD->>Client: onSpeechStart event
    Client->>Client: Set state to Speaking
    Client->>Backend: Stream audio data
    Backend->>LLM: Process audio transcription
    LLM->>TTS: Generate response text
    TTS->>Backend: Synthesize speech
    Backend->>Client: Stream audio response
    Client->>User: Play audio response
    Client->>Client: Emit BotStartedSpeaking event
```

Sources: [src/components/Latency/index.tsx:102-106](). [src/components/Latency/index.tsx:95-100]()

## Speech State Management

The pipeline continuously tracks the speech state of both the user and the AI agent, which is essential for proper turn-taking in the conversation.

### User Speech State

```mermaid
stateDiagram-v2
    [*] --> Silent
    Silent --> Speaking: VAD.onSpeechStart
    Speaking --> Silent: VAD.onSpeechEnd
    Speaking --> Silent: VAD.onVADMisfire
```

Sources: [src/components/Latency/index.tsx:159-167]()

### Bot Speech State

```mermaid
stateDiagram-v2
    [*] --> Undefined
    Undefined --> Speaking: BotStartedSpeaking
    Speaking --> Silent: BotStoppedSpeaking
    Silent --> Speaking: BotStartedSpeaking
```

Sources: [src/components/Latency/index.tsx:95-106]()

## VAD Configuration Parameters

Voice Activity Detection is configured with several parameters that control its sensitivity and responsiveness:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| VAD_POSITIVE_SPEECH_THRESHOLD | 0.8 | Threshold for detecting speech |
| VAD_NEGATIVE_SPEECH_THRESHOLD | 0.65 | Threshold for detecting silence |
| VAD_MIN_SPEECH_FRAMES | 5 | Minimum frames needed to consider as speech |
| VAD_REDEMPTION_FRAMES | 3 | Frames to wait before finalizing speech end |
| VAD_PRESPEECH_PAD_FRAMES | 1 | Frames to include before speech start |

Sources: [src/config.ts:10-14](). [src/components/Latency/index.tsx:154-158]()

## Latency Measurement

The pipeline includes a sophisticated system for measuring and displaying the latency between user input and AI response.

```mermaid
flowchart TD
    userEnd["User Finishes Speaking"]
    startTimer["Start Timer"]
    botStart["Bot Starts Speaking"]
    stopTimer["Stop Timer"]
    calcLatency["Calculate Latency"]
    displayMetrics["Display Metrics"]
    
    userEnd -->|"VAD.onSpeechEnd"| startTimer
    startTimer --> waitState["Waiting for Response"]
    waitState --> botStart
    botStart -->|"BotStartedSpeaking Event"| stopTimer
    stopTimer --> calcLatency
    calcLatency -->|"lastDelta + median"| displayMetrics
```

Sources: [src/components/Latency/index.tsx:52-80](). [src/components/Latency/index.tsx:130-141]()

The latency measurement works as follows:
1. When the user stops speaking, a timer is started
2. When the bot begins speaking, the timer is stopped
3. The time difference is calculated and displayed
4. Values outside configured bounds (300ms-3000ms) are ignored
5. Both the latest latency and a running median are tracked

## Events and State Transitions

The pipeline relies on a series of events to coordinate state transitions between different components:

| Event | Source | Effect |
|-------|--------|--------|
| onSpeechStart | VAD | Sets user state to Speaking |
| onSpeechEnd | VAD | Sets user state to Silent, starts latency timer |
| onVADMisfire | VAD | Sets user state to Silent (false positive detection) |
| BotStartedSpeaking | RTVI Event | Sets bot state to Speaking, stops latency timer |
| BotStoppedSpeaking | RTVI Event | Sets bot state to Silent |
| UserStartedSpeaking | RTVI Event | Tracks that user has spoken at least once |
| RemoteAudioLevel | RTVI Event | Used to detect when bot is actually producing audio |

Sources: [src/components/Latency/index.tsx:83-116](). [src/components/Latency/index.tsx:159-167]()

## Integration with UI Components

The voice processing pipeline integrates with UI components to provide visual feedback on the conversation state:

```mermaid
flowchart TD
    subgraph "Voice Processing Pipeline"
        vad["VAD"]
        rtviClient["RTVIClient"]
    end
    
    subgraph "UI Components"
        latency["Latency Component"]
        userMicBubble["UserMicBubble"]
        agent["Agent Component"]
    end
    
    vad -->|"Speech Events"| latency
    rtviClient -->|"Bot Events"| latency
    rtviClient -->|"Events"| agent
    rtviClient -->|"Mic Control"| userMicBubble
    
    latency -->|"Display Status"| ui["UI Status Indicators"]
```

Sources: [src/components/Latency/index.tsx:193-214](). [src/components/Latency/index.tsx:215-253]()

## Summary

The Voice Processing Pipeline is the central nervous system of the RTVI Web Demo, handling the complete journey of voice data through the system. It combines Voice Activity Detection, real-time communication with backend services, and careful state management to create a seamless conversational experience with minimal latency.

---

# Page: Voice Activity Detection

# Voice Activity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Splash.tsx](src/Splash.tsx)
- [src/components/Latency/index.tsx](src/components/Latency/index.tsx)
- [src/config.ts](src/config.ts)

</details>



## Purpose and Scope

This document details the Voice Activity Detection (VAD) system used in the RTVI web demo. VAD is a critical component that detects when a user is speaking, enabling the application to determine when to start processing speech and when to measure response latency. This page focuses on how VAD is implemented, configured, and integrated with other components of the application.

For information about the broader Voice Processing Pipeline, see [Voice Processing Pipeline](#6).

## Overview

Voice Activity Detection in the RTVI web demo is implemented using the "web-vad" library, which provides real-time speech detection capabilities in the browser. The application uses the Silero VAD model to accurately detect speech segments in the audio stream from the user's microphone.

```mermaid
flowchart TD
    subgraph "VAD System"
        micro["Microphone Input"] --> vadProcessor["Voice Activity Detector"]
        vadProcessor --> events["Speech Events"]
        
        events --> |"onSpeechStart"| speakingState["State: SPEAKING"]
        events --> |"onSpeechEnd"| silentState["State: SILENT"]
        events --> |"onVADMisfire"| silentState
        
        speakingState --> |"Triggers"| userSpeaking["UserStartedSpeaking Event"]
        silentState --> |"Starts"| latencyTimer["Latency Timer"]
        
        config["VAD Configuration"] --> vadProcessor
    end
```

Sources: [src/components/Latency/index.tsx:151-168](), [src/config.ts:10-14]()

## VAD Initialization and Lifecycle

### Precaching Models

The VAD model is precached during application startup to ensure smooth operation once the user enters the session:

```mermaid
sequenceDiagram
    participant "Splash Component" as splash
    participant "VAD Library" as vad
    participant "Browser Cache" as cache
    
    splash->>vad: "precacheModels('silero_vad.onnx')"
    vad->>cache: "Download and store model"
    cache-->>vad: "Model cached"
    vad-->>splash: "Set isReady state to true"
    splash->>splash: "Enable 'Try demo' button"
```

Sources: [src/Splash.tsx:14-20]()

### Initialization in the Latency Component

When the Latency component receives the local media track, it initializes the VAD:

```mermaid
sequenceDiagram
    participant "Latency Component" as latency
    participant "VAD Library" as vad
    participant "MediaStream" as stream
    
    latency->>latency: "Check if mounted or has track"
    latency->>stream: "Create MediaStream from track"
    latency->>vad: "Create new VAD instance"
    latency->>vad: "Configure with threshold parameters"
    latency->>vad: "Register speech event callbacks"
    latency->>vad: "init()"
    vad-->>latency: "Initialization complete"
    latency->>vad: "start()"
    latency->>latency: "Set vadInstance state"
```

Sources: [src/components/Latency/index.tsx:143-178]()

## VAD Configuration Parameters

The VAD is configured with several parameters that control its sensitivity and behavior:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `VAD_POSITIVE_SPEECH_THRESHOLD` | 0.8 | Confidence threshold to consider audio as speech |
| `VAD_NEGATIVE_SPEECH_THRESHOLD` | 0.65 | Threshold to stop considering audio as speech |
| `VAD_MIN_SPEECH_FRAMES` | 5 | Minimum consecutive frames classified as speech |
| `VAD_REDEMPTION_FRAMES` | 3 | Frames to wait before finalizing speech end |
| `VAD_PRESPEECH_PAD_FRAMES` | 1 | Frames to include before detected speech beginning |

These parameters allow fine-tuning of the VAD's behavior to balance between sensitivity (detecting all speech) and specificity (avoiding false positives).

Sources: [src/config.ts:10-14](), [src/components/Latency/index.tsx:154-158]()

## VAD State Management

The VAD system manages two main states:

```mermaid
stateDiagram-v2
    [*] --> "SILENT"
    "SILENT" --> "SPEAKING": "onSpeechStart"
    "SPEAKING" --> "SILENT": "onSpeechEnd"
    "SPEAKING" --> "SILENT": "onVADMisfire"
```

These states drive the UI components and the latency measurement system:

- **SILENT**: The user is not speaking; the application may be waiting for user input or processing the previous input
- **SPEAKING**: The user is actively speaking; the application captures this speech for processing

Sources: [src/components/Latency/index.tsx:23-26](), [src/components/Latency/index.tsx:159-166]()

## VAD Integration with Latency Measurement

A key function of the VAD in this application is to help measure the latency between user input and bot response:

```mermaid
sequenceDiagram
    participant "User" as user
    participant "VAD System" as vad
    participant "Latency Component" as latency
    participant "RTVI Client" as rtvi
    
    user->>vad: "Speaks into microphone"
    vad->>latency: "onSpeechStart (State = SPEAKING)"
    latency->>rtvi: "UserStartedSpeaking event"
    latency->>latency: "setHasSpokenOnce(true)"
    
    user->>vad: "Stops speaking"
    vad->>latency: "onSpeechEnd (State = SILENT)"
    latency->>latency: "startTimer()"
    
    rtvi->>latency: "RemoteAudioLevel > threshold"
    latency->>latency: "stopTimer()"
    latency->>latency: "Calculate and store latency"
    latency->>latency: "Update median latency"
```

The latency timer starts when:
1. The user has spoken at least once
2. The VAD state changes from SPEAKING to SILENT
3. The VAD is in listening state

The timer stops when:
1. The bot begins responding (detected via audio level)
2. The measured latency is within reasonable bounds (300-3000ms)

Sources: [src/components/Latency/index.tsx:51-80](), [src/components/Latency/index.tsx:130-141](), [src/config.ts:8-9]()

## VAD Cleanup

When the Latency component unmounts or when dependencies change, the VAD instance is properly cleaned up:

```typescript
// Cleanup VAD
useEffect(
  () => () => {
    if (vadInstance && vadInstance.state !== VADState.destroyed) {
      setVadInstance(null);
      vadInstance?.destroy();
    }
  },
  [vadInstance]
);
```

This ensures that audio processing resources are properly released when no longer needed.

Sources: [src/components/Latency/index.tsx:180-189]()

## Technical Implementation Details

The VAD is implemented using an AudioWorklet, which allows for efficient audio processing directly in the browser:

```mermaid
flowchart LR
    subgraph "Browser"
        mic["Microphone"] --> mediaStream["MediaStream"]
        mediaStream --> audioWorklet["AudioWorklet"]
        audioWorklet --> vadProcessor["VAD Processor"]
        vadProcessor --> sileroModel["Silero ONNX Model"]
        vadProcessor --> callbacks["Event Callbacks"]
        callbacks --> latencyComponent["Latency Component"]
    end
```

The VAD processor runs in a separate thread, analyzing audio frames in real-time without blocking the main UI thread. The use of the ONNX format allows the Silero model to run efficiently in the browser environment.

Sources: [src/components/Latency/index.tsx:6-7](), [src/components/Latency/index.tsx:152]()

## Integration with User Interface

The VAD state directly affects the UI by controlling the visual indicators for the user's speaking status:

```typescript
const userCx = clsx(
  styles.statusColumn,
  currentState === State.SPEAKING && styles.speaking
);

const userStatusCx = clsx(
  styles.status,
  currentState === State.SPEAKING && styles.statusSpeaking
);
```

This provides immediate visual feedback to the user about whether the system is detecting their speech.

Sources: [src/components/Latency/index.tsx:193-206](), [src/components/Latency/index.tsx:217-227]()

## Summary

The Voice Activity Detection system in the RTVI web demo provides accurate real-time detection of user speech, which is crucial for a natural conversation flow. It uses the Silero VAD model, precaches it during startup, and integrates with the latency measurement system to provide metrics on application performance. The configurable parameters allow for fine-tuning the balance between sensitivity and accuracy for optimal user experience.

---

# Page: Performance Monitoring

# Performance Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Latency/index.tsx](src/components/Latency/index.tsx)
- [src/components/Latency/styles.module.css](src/components/Latency/styles.module.css)
- [src/components/Session/Agent/styles.module.css](src/components/Session/Agent/styles.module.css)
- [src/components/Stats/index.tsx](src/components/Stats/index.tsx)

</details>



This document details the performance monitoring systems in the RTVI Web Demo, which track, analyze, and display real-time metrics related to conversation latency and system responsiveness. The monitoring system provides both immediate feedback through UI indicators and comprehensive statistical tracking for analysis.

For information about the specific metrics collected, see [Statistics and Metrics](#7.1).

## Overview of Performance Monitoring System

The RTVI Web Demo includes built-in performance monitoring capabilities that track various aspects of the conversation flow, including:

1. **User-to-Bot Latency** - The time between when a user stops speaking and when the bot begins responding
2. **Service Response Times** - Time to First Byte (TTFB) for various system components
3. **Speaking Status** - Real-time indicators showing whether the user or bot is currently speaking
4. **Statistical Aggregation** - Accumulation of metrics over time with statistical analysis

```mermaid
flowchart TD
    subgraph "Performance Monitoring Components"
        latency["Latency Component"]
        stats["Stats Component"]
        statsAgg["StatsAggregator"]
    end

    subgraph "Data Sources"
        vadEvents["VAD Events"]
        rtviEvents["RTVI Client Events"]
        audioLevels["Audio Level Events"]
    end

    subgraph "Metrics Displayed"
        currentLatency["Current Latency"]
        avgLatency["Average Latency"]
        ttfbMetrics["Service TTFB Metrics"]
        speakingStatus["Speaking Status Indicators"]
    end

    vadEvents --> latency
    rtviEvents --> latency
    audioLevels --> latency
    
    latency --> statsAgg
    statsAgg --> stats
    
    latency --> currentLatency
    latency --> avgLatency
    latency --> speakingStatus
    
    stats --> ttfbMetrics
```

Sources: [src/components/Latency/index.tsx:1-260](), [src/components/Stats/index.tsx:1-162]()

## Latency Monitoring System

The latency monitoring system measures the time between user speech ending and bot response beginning. This is implemented in the `Latency` component, which integrates with Voice Activity Detection (VAD) and RTVI client events.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "VAD" as vad
    participant "LatencyComponent" as latency
    participant "RTVIClient" as rtvi
    participant "StatsAggregator" as stats

    user->>vad: Speech Input
    vad->>latency: onSpeechEnd()
    Note over latency: Start Timer
    latency->>+latency: startTimer()
    rtvi->>latency: RemoteAudioLevel Event
    latency->>-latency: stopTimer()
    Note over latency: Calculate Latency
    latency->>latency: Update UI
    latency->>stats: Report Metrics
```

The latency component uses:

1. **Voice Activity Detection (VAD)** to detect when the user starts and stops speaking
2. **Timer mechanisms** to measure elapsed time
3. **RTVI Client events** to detect when the bot starts speaking
4. **Statistical calculations** to determine median latency over time

Key timing logic is implemented in the `startTimer` and `stopTimer` functions:

Sources: [src/components/Latency/index.tsx:52-80]()

### Latency Component UI

The Latency component displays:

1. **User status** - Shows whether the user is speaking or silent
2. **Bot status** - Shows whether the bot is speaking, silent, initializing, or disconnected
3. **Latest latency** - The most recent measured latency in milliseconds
4. **Average latency** - The median of all measured latencies in the current session

The UI includes visual indicators that change color based on speaking status:

Sources: [src/components/Latency/index.tsx:192-254](), [src/components/Latency/styles.module.css:1-110]()

## Detailed Statistics Tracking

The Stats component provides more comprehensive performance metrics through the `StatsAggregator` system. It displays:

1. **Session information** - Number of conversation turns
2. **Service performance** - Time to First Byte (TTFB) for each service
3. **Statistical breakdowns** - High, median, and low values for each metric
4. **Time series visualization** - Sparkline charts showing performance trends

```mermaid
classDiagram
    class StatsAggregator {
        +turns: number
        +statsMap: StatsMap
        +recordMetric(service, metricType, value)
        +getStats(): StatsMap
    }
    
    class StatsMap {
        +[serviceName]: ServiceStats
    }
    
    class ServiceStats {
        +ttfb: TTFBStats
    }
    
    class TTFBStats {
        +timeseries: number[]
        +latest: number
        +median: number
        +high: number
        +low: number
    }
    
    StatsAggregator --> StatsMap
    StatsMap --> ServiceStats
    ServiceStats --> TTFBStats
```

Sources: [src/components/Stats/index.tsx:1-162]()

### Statistics Component UI

The Stats component UI is organized into sections:

1. **Session Statistics** - Shows overall conversation metrics including number of turns
2. **Service Statistics** - Shows detailed metrics for each service including:
   - Latest TTFB value
   - Sparkline chart of recent values
   - High, median, and low values

The component automatically refreshes at regular intervals (every 2.5 seconds) to show the latest metrics.

Sources: [src/components/Stats/index.tsx:25-158]()

## Integration with RTVI Client Events

The performance monitoring system integrates with RTVI client events to track conversation flow and timing:

```mermaid
flowchart TD
    subgraph "RTVI Client Events"
        remoteAudio["RTVIEvent.RemoteAudioLevel"]
        botStarted["RTVIEvent.BotStartedSpeaking"]
        botStopped["RTVIEvent.BotStoppedSpeaking"]
        userStarted["RTVIEvent.UserStartedSpeaking"]
    end

    subgraph "Latency Component"
        timer["Timer Management"]
        state["State Management"]
        ui["UI Updates"]
    end

    remoteAudio --> timer
    botStarted --> state
    botStopped --> state
    userStarted --> state
    
    timer --> ui
    state --> ui
```

Key event handlers include:

1. **RemoteAudioLevel** - Used to detect when the bot starts producing audio and stop the latency timer
2. **BotStartedSpeaking/BotStoppedSpeaking** - Updates UI indicators for bot speaking status
3. **UserStartedSpeaking** - Tracks when the user first speaks in a session

Sources: [src/components/Latency/index.tsx:82-116]()

## Voice Activity Detection Integration

The Latency component integrates with the Voice Activity Detection (VAD) system to accurately detect when a user starts and stops speaking:

```mermaid
flowchart TD
    subgraph "VAD System"
        vadInit["VAD Initialization"]
        vadEvents["VAD Events"]
    end

    subgraph "Latency Component"
        loadVad["loadVad()"]
        stateManagement["State Management"]
        timerControl["Timer Control"]
    end

    loadVad --> vadInit
    vadInit --> vadEvents
    
    vadEvents -->|"onSpeechStart"| stateManagement
    vadEvents -->|"onSpeechEnd"| stateManagement
    vadEvents -->|"onVADMisfire"| stateManagement
    
    stateManagement -->|"State.SILENT"| timerControl
```

The VAD is configured with specific parameters to balance accuracy and responsiveness:

- **Positive/Negative Speech Thresholds** - Determine sensitivity of speech detection
- **Minimum Speech Frames** - Prevent false positives from brief sounds
- **Redemption Frames** - Allow for brief pauses without ending speech detection
- **Pre-speech Pad Frames** - Include frames before speech is detected to capture full utterances

Sources: [src/components/Latency/index.tsx:143-178]()

## Data Flow in Performance Monitoring

The overall data flow in the performance monitoring system can be visualized as:

```mermaid
flowchart LR
    subgraph "Input Sources"
        mic["User Microphone"]
        rtviEvents["RTVI Client Events"]
    end
    
    subgraph "Processing"
        vad["Voice Activity Detection"]
        timer["Latency Timer"]
        aggregator["StatsAggregator"]
    end
    
    subgraph "Output Displays"
        latencyUI["Latency Component UI"]
        statsUI["Stats Component UI"]
    end
    
    mic --> vad
    vad -->|"Speech State"| timer
    rtviEvents -->|"Bot Events"| timer
    
    timer -->|"Latency Measurements"| aggregator
    timer -->|"Latest Values"| latencyUI
    
    aggregator -->|"Statistical Data"| statsUI
    aggregator -->|"Median Values"| latencyUI
```

Sources: [src/components/Latency/index.tsx:1-260](), [src/components/Stats/index.tsx:1-162]()

## Using the Performance Monitoring System

The performance monitoring components are automatically integrated into the RTVI Web Demo interface:

1. **Latency Display** - Always visible during an active session, showing real-time latency and speaking status
2. **Detailed Stats** - Available as an expandable panel showing comprehensive metrics

These tools help developers and users:

1. **Identify bottlenecks** in the conversation flow
2. **Monitor system health** in real-time
3. **Track performance trends** over time
4. **Compare configurations** to optimize performance

Sources: [src/components/Latency/index.tsx:215-254](), [src/components/Stats/index.tsx:71-156]()

## Summary

The Performance Monitoring system in the RTVI Web Demo provides comprehensive tracking of conversation latency and system responsiveness. Through the integration of Voice Activity Detection, RTVI client events, and statistical aggregation, the system offers both real-time feedback and detailed performance analytics to help optimize the user experience.

---

# Page: Statistics and Metrics

# Statistics and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Stats/index.tsx](src/components/Stats/index.tsx)
- [src/components/Stats/styles.module.css](src/components/Stats/styles.module.css)

</details>



This document explains the statistics and performance metrics tracking system in the RTVI Web Demo application. The system monitors various performance aspects of the voice conversation with the AI agent, such as response latency and turn counts, providing real-time feedback on system performance.

For information about the overall performance monitoring approach, see [Performance Monitoring](#7).

## Overview of the Statistics System

The RTVI Web Demo implements a comprehensive statistics tracking system to monitor the performance of real-time voice interactions. This system primarily focuses on tracking latency metrics to ensure optimal conversational experience.

```mermaid
flowchart TD
    subgraph "User Session"
        session["Session Component"]
        agent["Agent Component"]
        turnCounter["Turn Counter"]
    end

    subgraph "Metrics Collection"
        statsAgg["StatsAggregator"]
        latency["Latency Component"]
    end

    subgraph "Metrics Display"
        statsUI["Stats Component"]
        sparklines["Sparklines Charts"]
    end

    session -->|"reports events"| statsAgg
    agent -->|"reports service latency"| statsAgg
    latency -->|"measures response times"| statsAgg
    turnCounter -->|"counts conversation turns"| statsAgg
    
    statsAgg -->|"provides metrics data"| statsUI
    statsUI -->|"visualizes timeseries"| sparklines
```

Sources: [src/components/Stats/index.tsx:19-50](). The diagram shows how metrics flow from various components to the StatsAggregator and ultimately to the Stats UI component.

## Core Components

### StatsAggregator

The StatsAggregator is the central component that collects, processes, and provides access to all performance metrics in the system.

```mermaid
classDiagram
    class StatsAggregator {
        +statsMap: StatsMap
        +turns: number
        +recordLatency(service, value)
        +getStats()
    }
    
    class StatsMap {
        +[serviceName]: ServiceStats
    }
    
    class ServiceStats {
        +ttfb: TTFBStats
    }
    
    class TTFBStats {
        +latest: number
        +timeseries: number[]
        +high: number
        +median: number
        +low: number
    }
    
    StatsAggregator --> StatsMap : maintains
    StatsMap --> ServiceStats : contains per service
    ServiceStats --> TTFBStats : tracks TTFB metrics
```

Sources: [src/components/Stats/index.tsx:26-28](), [src/components/Stats/index.tsx:49-52]()

The StatsAggregator maintains a map of statistics organized by service name and provides methods for recording new latency values and retrieving the current state of all metrics.

### Stats Component

The Stats component visualizes performance metrics using charts and numerical displays. It periodically updates the displayed metrics by fetching the latest data from the StatsAggregator.

```mermaid
flowchart TD
    subgraph "Stats Component"
        statsProps["Props: statsAggregator, handleClose"]
        statsState["State: currentStats"]
        updateInterval["Interval: 2500ms"]
        
        sessionStats["Session Stats Section"]
        servicesStats["Services Stats Section"]
    end
    
    subgraph "Service Stat Visualization"
        header["Service Name + TTFB"]
        latestValue["Latest Value Display"]
        sparklineChart["Sparkline Chart"]
        metrics["High/Median/Low Values"]
    end
    
    statsProps -->|"provides data source"| updateInterval
    updateInterval -->|"refreshes"| statsState
    statsState -->|"populates"| sessionStats
    statsState -->|"populates"| servicesStats
    
    servicesStats -->|"for each service"| header
    servicesStats -->|"for each service"| latestValue
    servicesStats -->|"for each service"| sparklineChart
    servicesStats -->|"for each service"| metrics
```

Sources: [src/components/Stats/index.tsx:24-160]()

## Data Collection Process

The stats collection process involves recording latency metrics from various services throughout the conversation lifecycle.

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Services
    participant StatsAggregator
    participant StatsComponent

    User->>Agent: Speak to agent
    Agent->>Services: Process user input
    Services-->>StatsAggregator: Record service TTFB
    Services->>Agent: Generate response
    Agent->>User: Deliver response
    Agent-->>StatsAggregator: Increment turn counter
    
    loop Every 2.5 seconds
        StatsComponent->>StatsAggregator: getStats()
        StatsAggregator-->>StatsComponent: Return current metrics
        StatsComponent->>StatsComponent: Update display
    end
```

Sources: [src/components/Stats/index.tsx:42-56]()

## Metrics Visualization

The Stats component renders performance metrics in a well-organized panel with several key sections:

1. **Session Statistics** - Displays the number of conversation turns
2. **Service Statistics** - For each service, shows:
   - Time to First Byte (TTFB) metrics
   - Latest value
   - Historical trend chart
   - High, median, and low values

```mermaid
flowchart TD
    subgraph "Stats UI Component"
        direction TB
        header["Header with Close Button"]
        content["Content Container"]
        
        subgraph "Session Section"
            turnCounter["Turn Counter"]
        end
        
        subgraph "Services Section"
            direction TB
            servicesList["List of Services"]
            
            subgraph "Service Item"
                direction TB
                serviceHeader["Service Name + TTFB"]
                latest["Latest Value"]
                chart["Sparkline Chart"]
                footer["High/Median/Low Values"]
            end
        end
    end
    
    header --> content
    content --> turnCounter
    content --> servicesList
    servicesList --> serviceItem
    serviceItem --> serviceHeader
    serviceItem --> latest
    serviceItem --> chart
    serviceItem --> footer
```

Sources: [src/components/Stats/index.tsx:71-156](), [src/components/Stats/styles.module.css:1-194]()

## Key Metrics Tracked

The system primarily tracks these performance metrics:

| Metric | Description | Visualization |
|--------|-------------|---------------|
| Turn Count | Number of conversation exchanges between user and agent | Numerical display |
| TTFB (Time to First Byte) | Time elapsed until the first response byte is received from a service | Latest value, sparkline chart, high/median/low values |

Service latency metrics are categorized by service name and provide a comprehensive view of system performance throughout the conversation.

Sources: [src/components/Stats/index.tsx:86-90](), [src/components/Stats/index.tsx:96-153]()

## Implementation Details

### Stats Component Rendering

The Stats component uses a React.memo wrapper with a constant return value for the comparison function, which means it will only re-render when its props change:

```jsx
export const Stats = React.memo(
  ({ statsAggregator, handleClose }: StatsProps) => {
    // Component implementation
  },
  () => true
);
```

This optimization ensures that the Stats component maintains consistent performance regardless of the frequency of parent component re-renders.

Sources: [src/components/Stats/index.tsx:24-160]()

### Metrics Update Cycle

The Stats component updates its display at regular intervals:

1. An interval is set to run every 2.5 seconds (2500ms)
2. During each interval, it fetches the latest metrics from the StatsAggregator
3. The component state is updated with the new metrics, triggering a re-render
4. The interval is properly cleaned up when the component unmounts

Sources: [src/components/Stats/index.tsx:42-56]()

### Visualization Components

The system uses the Sparklines library to render compact charts of historical performance data:

```jsx
<Sparklines data={data.ttfb?.timeseries} limit={20} height={80} svgHeight={80}>
  <SparklinesBars style={{ fill: "#41c3f9", fillOpacity: ".25" }} />
  <SparklinesLine style={{ stroke: "#41c3f9", fill: "none" }} />
  <SparklinesReferenceLine type="mean" />
</Sparklines>
```

These charts provide visual feedback on performance trends, making it easier to identify patterns or anomalies in service response times.

Sources: [src/components/Stats/index.tsx:113-126]()

## Integration with the Application

```mermaid
flowchart TD
    subgraph "Application Components"
        app["App Component"]
        session["Session Component"]
        agent["Agent Component"]
    end
    
    subgraph "Performance Monitoring"
        statsAgg["StatsAggregator"]
        latency["Latency Component"]
        stats["Stats Component"]
    end
    
    app -->|"creates"| statsAgg
    session -->|"passes to"| agent
    session -->|"passes to"| stats
    agent -->|"reports metrics to"| statsAgg
    latency -->|"reports latency to"| statsAgg
    statsAgg -->|"provides data to"| stats
```

Sources: [src/components/Stats/index.tsx:19-22]()

The Statistics system is integrated into the main application flow, with the StatsAggregator collecting metrics from various components and the Stats component displaying these metrics in a user-friendly manner.

---

# Page: UI Framework and Styling

# UI Framework and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/color-wash-bg.png](public/color-wash-bg.png)
- [src/components/ui/button.tsx](src/components/ui/button.tsx)
- [src/components/ui/helptip.tsx](src/components/ui/helptip.tsx)
- [src/components/ui/select.tsx](src/components/ui/select.tsx)
- [src/global.css](src/global.css)
- [src/types/stats_aggregator.d.ts](src/types/stats_aggregator.d.ts)
- [src/utils/stats_aggregator.ts](src/utils/stats_aggregator.ts)
- [tailwind.config.js](tailwind.config.js)

</details>



This document outlines the UI framework and styling approach used in the RTVI Web Demo application. It covers the core styling technology, component system, design tokens, and utility functions that form the foundation of the application's visual interface.

## Core Styling Technology

The RTVI Web Demo uses Tailwind CSS as its primary styling framework, combined with a component-based UI architecture. This approach provides a balance between design consistency and developer flexibility.

```mermaid
flowchart TD
    A["Tailwind CSS"] --> B["global.css"]
    A --> C["tailwind.config.js"]
    B --> D["Base Application Styles"]
    C --> E["Theme Customization"]
    E --> F["Colors"]
    E --> G["Typography"]
    E --> H["Component Styles"]
    D --> I["App-wide Styles"]
    I --> J["Layout"]
    I --> K["Animations"]
    B & C --> L["UI Components"]
    L --> M["Button"]
    L --> N["Select"]
    L --> O["HelpTip"]
```

Sources: [src/global.css](), [tailwind.config.js]()

### Tailwind Configuration

The application extends Tailwind's default theme with custom design tokens defined in `tailwind.config.js`. Key customizations include:

- **Colors**: A primary color palette based on gray tones with customized foreground colors
- **Typography**: Custom font families (Inter for sans-serif, Space Mono for monospace)
- **Shadows**: Custom box shadow definitions for different elevation levels
- **Animations**: Custom animation definitions like "wiggle" and "appear"

```mermaid
flowchart LR
    subgraph "tailwind.config.js"
        A["Theme Extension"]
        A --> B["colors"]
        A --> C["fontFamily"]
        A --> D["boxShadow"]
        A --> E["animation"]
        A --> F["backgroundImage"]
        
        B --> B1["primary (gray palette)"]
        B --> B2["ring"]
        
        C --> C1["sans: Inter"]
        C --> C2["mono: Space Mono"]
        
        D --> D1["short"]
        D --> D2["mid"]
        D --> D3["long"]
        D --> D4["stats"]
        
        E --> E1["wiggle"]
        E --> E2["appear"]
        
        F --> F1["colorWash"]
        F --> F2["cardBorder"]
        F --> F3["selectArrow"]
    end
```

Sources: [tailwind.config.js]()

### Global Styles

The `global.css` file establishes base styling for the application and includes:

- CSS variables for responsive sizing (font sizes, padding, layout dimensions)
- Base element styling for HTML, body, and focus states
- App layout styling for root container and main content areas
- Animation keyframes for UI transitions
- Utility classes for special styling needs

Notable CSS variables include:

```
--default-font-size: theme(fontSize.sm);
--app-padding: 12px;
--layout-aside-width: 100%;
```

These variables adapt to different screen sizes using media queries.

Sources: [src/global.css:5-18]()

## Component System

The application uses a component-based UI system built on React with composition patterns and variant support. Components are designed to be reusable, customizable, and follow consistent patterns.

### Component Architecture

```mermaid
flowchart TD
    A["React Components"] --> B["UI Base Components"]
    A --> C["Feature Components"]
    
    B --> D["Button"]
    B --> E["Select"]
    B --> F["HelpTip"]
    B --> G["Tooltip"]
    
    D & E --> H["CVA Variants"]
    
    subgraph "Component Structure"
        I["Props Interface"] --> J["Component Logic"]
        J --> K["Render Function"]
        K --> L["className Composition"]
        L --> M["HTML Elements"]
    end
    
    H --> L
```

Sources: [src/components/ui/button.tsx](), [src/components/ui/select.tsx](), [src/components/ui/helptip.tsx]()

### Component Variants

Components use Class Variance Authority (CVA) to define and manage style variants. This pattern allows components to have different visual styles while maintaining a consistent API. For example, the `Button` component has the following variants:

- **primary**: Default solid button style
- **ghost**: Subtle button with a light border
- **outline**: Button with only an outline
- **light**: Transparent button with hover effect
- **icon**: Icon-only button with no border

It also supports different sizes:
- **default**: Standard size
- **sm**: Small size
- **lg**: Large size
- **icon**: Square icon button
- **iconSm**: Small square icon button

```mermaid
flowchart TD
    A["Button Component"] --> B["Variants"]
    A --> C["Sizes"]
    
    B --> B1["primary"]
    B --> B2["ghost"]
    B --> B3["outline"]
    B --> B4["light"]
    B --> B5["icon"]
    
    C --> C1["default"]
    C --> C2["sm"]
    C --> C3["lg"]
    C --> C4["icon"]
    C --> C5["iconSm"]
    
    A --> D["Props Interface"]
    D --> D1["variant: VariantProps"]
    D --> D2["size: VariantProps"]
    D --> D3["fullWidthMobile?: boolean"]
    D --> D4["asChild?: boolean"]
    D --> D5["...HTMLButtonAttributes"]
```

Sources: [src/components/ui/button.tsx:7-33]()

### Utility Function

The `cn` utility function is imported from `@/utils/tailwind` and used throughout the component system for conditional class name composition. This function allows for merging Tailwind classes with proper precedence handling.

Example usage:
```tsx
className={cn(
  buttonVariants({ variant, size }),
  fullWidthMobile ? "w-full md:w-auto" : "",
  className
)}
```

Sources: [src/components/ui/button.tsx:51-55](), [src/components/ui/select.tsx:43-47](), [src/components/ui/helptip.tsx:19]()

## Theme and Design Tokens

Design tokens are managed through Tailwind's theming system and are accessible through utility classes. The application defines several key design token categories:

### Color System

The primary color palette is based on the gray scale with defined roles:

- **primary**: Base colors derived from gray scale
- **primary.foreground**: White for text on primary backgrounds
- **primary.hairline**: Light gray for subtle dividers
- **ring**: Gray for focus rings

### Typography System

The application uses two main font families:
- **Inter**: Primary sans-serif font for general text
- **Space Mono**: Monospace font for code and technical text

### Spacing and Layout

The layout system uses CSS variables for responsive adjustments:
- Base padding scales from 12px on mobile to 1rem on larger screens
- Sidebar width scales from 100% on mobile to fixed widths on larger screens

### Animations

Custom animations defined in both Tailwind config and CSS:
- **appear**: Fade-in animation for elements entering the view
- **wiggle**: Motion effect for error states or attention

## Usage Examples

### Button Component

The Button component can be used with different variants and sizes:

```tsx
// Primary button (default)
<Button onClick={handleClick}>Submit</Button>

// Ghost button with icon
<Button variant="ghost" size="sm">
  <Icon /> Cancel
</Button>

// Icon-only button
<Button variant="icon" aria-label="Settings">
  <SettingsIcon />
</Button>
```

### Form Elements

The Select component combines Tailwind styling with custom icons:

```tsx
<Select 
  icon={<MicrophoneIcon />} 
  value={selectedDevice} 
  onChange={handleDeviceChange}
>
  <option value="">Select a microphone</option>
  {devices.map(device => (
    <option key={device.id} value={device.id}>
      {device.label}
    </option>
  ))}
</Select>
```

## Best Practices

1. **Use the component system**: Prefer existing UI components over creating new styles
2. **Leverage Tailwind utilities**: Use Tailwind classes directly for one-off styling needs
3. **Follow the variant pattern**: When creating new components, use CVA for consistent variant implementation
4. **Responsive design**: Use the responsive utilities in Tailwind (`md:`, `lg:`, etc.) for adaptive layouts
5. **Maintain theme consistency**: Use the defined design tokens rather than arbitrary values

Sources: [src/components/ui/button.tsx](), [src/components/ui/select.tsx](), [src/global.css]()

---

# Page: Deployment and Integration

# Deployment and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [env.example](env.example)
- [package.json](package.json)
- [src/actions.ts](src/actions.ts)
- [src/assets/logo.svg](src/assets/logo.svg)
- [src/components/Setup/Configure.tsx](src/components/Setup/Configure.tsx)
- [src/components/ui/header.tsx](src/components/ui/header.tsx)

</details>



## Purpose and Scope

This document covers the deployment process for the RTVI Web Demo and its integration points with external services. It provides instructions for deploying the client-side application and configuring connections to the RTVI backend API. For information about the overall architecture, see [Application Architecture](#3).

## Deployment Options

### Local Development

To set up and run the application locally:

1. Clone the repository
2. Configure environment variables:
   ```
   cp env.example .env.local
   ```
3. Install dependencies:
   ```
   yarn
   ```
4. Start the development server:
   ```
   yarn dev
   ```
5. Navigate to the URL shown in your terminal (typically http://localhost:5173)

Sources: [README.md:5-20](), [package.json:7-12]()

### Production Deployment

For production deployment:

1. Build the application:
   ```
   yarn build
   ```
2. Deploy the contents of the `dist` directory to a static file hosting service or web server
3. Ensure your hosting environment supports HTTPS, which is required for browser media access

Sources: [README.md:26-31](), [package.json:9]()

## Environment Configuration

The application requires proper environment configuration to connect to backend services:

| Variable | Purpose | Default |
|----------|---------|---------|
| VITE_BASE_URL | URL of the RTVI backend API | https://rtvi.pipecat.bot/ |

For local development, set these in `.env.local`. For production, configure according to your hosting provider's environment variable system.

Sources: [README.md:24-30](), [env.example:1]()

## Deployment Architecture Diagram

The following diagram illustrates the deployment workflow for the RTVI Web Demo:

```mermaid
flowchart TB
    dev["Development Environment"]
    build["Build Process"]
    deploy["Production Deployment"]
    
    dev -->|"yarn build"| build
    build -->|"Static Files"| deploy
    
    subgraph "Environment Configuration"
        env[".env.local"]
        env -->|"VITE_BASE_URL"| dev
    end
    
    subgraph "Build Process"
        tsc["TypeScript Compilation"]
        vite["Vite Bundling"]
        
        build --> tsc
        tsc --> vite
    end
    
    subgraph "Deployment Artifacts"
        html["HTML"]
        js["JavaScript Bundles"]
        css["CSS"]
        assets["Static Assets"]
        
        vite --> html
        vite --> js
        vite --> css
        vite --> assets
    end
    
    subgraph "Hosting Requirements"
        https["HTTPS Support"]
        static["Static File Hosting"]
        
        deploy --> static
        https -->|"Required for Media Access"| static
    end
```

Sources: [package.json:7-12](), [README.md:30-31]()

## Integration Points

### RTVI Backend API Integration

The application integrates with an RTVI backend API specified by `VITE_BASE_URL`. Key integration points include:

1. Agent initialization through the `fetch_start_agent` function
2. WebRTC communication for audio streaming
3. Real-time AI processing

```mermaid
flowchart LR
    client["RTVIClient"]
    actions["actions.ts"]
    backend["RTVI Backend API"]
    
    client -->|"Call"| actions
    actions -->|"fetch_start_agent()"| backend
    backend -->|"JSON Response"| actions
    actions -->|"Return Data"| client
```

Sources: [actions.ts:1-19](), [env.example:1]()

### WebRTC and Real-time AI Integration

The application leverages several libraries for real-time communication:

- `@daily-co/daily-js`: For WebRTC functionality
- `@daily-co/realtime-ai-daily`: For Daily.co integration with real-time AI
- `realtime-ai` and `realtime-ai-react`: For React components and real-time AI support
- `web-vad`: For Voice Activity Detection

Sources: [package.json:15-30]()

## Integration Architecture

The following diagram illustrates how the RTVI Web Demo integrates with external services:

```mermaid
flowchart TB
    user["User Browser"]
    
    subgraph "RTVI Web Demo"
        splash["Splash Screen"]
        app["App Component"]
        rtviClient["RTVIClient"]
        session["Session Component"]
        configure["Configure Component"]
        agent["Agent Component"]
    end
    
    subgraph "External Services"
        backend["RTVI Backend API"]
        webrtc["WebRTC Services"]
        tts["Text-to-Speech"]
        llm["Large Language Model"]
    end
    
    user -->|"Access"| splash
    splash -->|"User Ready"| app
    app -->|"Configuring"| configure
    app -->|"Transport Ready"| session
    session --> agent
    
    rtviClient -->|"API Requests"| backend
    rtviClient -->|"Audio Streaming"| webrtc
    backend --> llm
    llm --> tts
    tts -->|"Audio Response"| user
    
    subgraph "Integration Configuration"
        actions["actions.ts"]
        env["Environment Variables"]
        models["Model Selection"]
        voices["Voice Selection"]
    end
    
    env -->|"VITE_BASE_URL"| actions
    actions -->|"Initialize Agent"| backend
    configure --> models
    configure --> voices
```

Sources: [actions.ts:1-19](), [components/Setup/Configure.tsx:1-40]()

## API Communication Flow

This sequence diagram illustrates the communication between the RTVI Web Demo and the backend API:

```mermaid
sequenceDiagram
    participant User
    participant App as RTVI Web Demo
    participant API as RTVI Backend API
    
    User->>App: Click "Try demo"
    App->>App: Configure settings
    App->>API: POST to VITE_BASE_URL
    Note right of App: Payload: { room_url: roomUrl }
    API->>App: Return session data
    App->>User: Initialize session UI
    
    User->>App: Toggle microphone
    App->>App: Enable mic
    User->>App: Speak
    App->>API: Stream audio data
    API->>App: Return AI responses
    App->>User: Play audio response
```

Sources: [actions.ts:1-19]()

## Browser Requirements

For proper integration with media devices, the application has specific browser requirements:

- **HTTPS Required**: Browsers require HTTPS when accessing media devices (except on localhost)
- **User Intent**: Browser security requires user interaction before accessing media devices
- **WebRTC Support**: Modern browser with WebRTC capabilities is required

Sources: [README.md:30-31](), [README.md:36-38]()

## Troubleshooting Integration Issues

Common integration issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Media access denied | Not using HTTPS | Ensure your site is served over HTTPS |
| API connection failed | Incorrect VITE_BASE_URL | Verify the backend URL in your environment configuration |
| WebRTC errors | Browser compatibility | Ensure you're using a modern browser with WebRTC support |
| Hot module replacement issues | WebRTC reinitialization | Check console for warnings; you may need to refresh the page |

Sources: [README.md:32-34]()

## CI/CD Pipeline for Deployment

The recommended CI/CD pipeline for deploying the RTVI Web Demo:

```mermaid
flowchart TB
    dev["Development Environment"]
    staging["Staging Environment"]
    prod["Production Environment"]
    
    dev -->|"yarn build"| build["Build Process"]
    build -->|"Deploy"| staging
    staging -->|"Testing"| prod
    
    subgraph "Local Development"
        local_env[".env.local"]
        local_server["Vite Dev Server"]
        
        local_env -->|"Configure"| local_server
        dev -->|"yarn dev"| local_server
    end
    
    subgraph "Build Pipeline"
        tsc["TypeScript Compilation"]
        vite["Vite Build"]
        optimization["Asset Optimization"]
        
        build --> tsc
        tsc --> vite
        vite --> optimization
    end
    
    subgraph "Deployment"
        dist["dist/ Directory"]
        static_host["Static File Host"]
        cdn["CDN (Optional)"]
        
        optimization --> dist
        dist -->|"Upload"| static_host
        static_host -->|"Cache"| cdn
    end
    
    subgraph "Environment Configuration"
        dev_env["Development"]
        staging_env["Staging"]
        prod_env["Production"]
        
        dev_env -->|"VITE_BASE_URL"| dev
        staging_env -->|"VITE_BASE_URL"| staging
        prod_env -->|"VITE_BASE_URL"| prod
    end
```

Sources: [package.json:7-12](), [env.example:1]()