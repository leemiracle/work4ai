<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/rtvi-web-demo · page 2 Getting Started · fetched 2026-11-25 -->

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

