# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-helper/.gitignore](code-helper/.gitignore)
- [code-helper/README.md](code-helper/README.md)
- [code-helper/client/index.html](code-helper/client/index.html)
- [code-helper/client/package-lock.json](code-helper/client/package-lock.json)
- [code-helper/client/package.json](code-helper/client/package.json)
- [code-helper/client/src/app.js](code-helper/client/src/app.js)
- [code-helper/client/src/config.js](code-helper/client/src/config.js)
- [code-helper/client/src/style.css](code-helper/client/src/style.css)
- [code-helper/server/.env.example](code-helper/server/.env.example)
- [code-helper/server/bot.py](code-helper/server/bot.py)
- [code-helper/server/pyproject.toml](code-helper/server/pyproject.toml)
- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)
- [p2p-webrtc/pipecat-cloud/.gitignore](p2p-webrtc/pipecat-cloud/.gitignore)
- [p2p-webrtc/pipecat-cloud/bot.py](p2p-webrtc/pipecat-cloud/bot.py)
- [p2p-webrtc/pipecat-cloud/client/README.md](p2p-webrtc/pipecat-cloud/client/README.md)
- [p2p-webrtc/pipecat-cloud/client/env.example](p2p-webrtc/pipecat-cloud/client/env.example)
- [p2p-webrtc/pipecat-cloud/client/index.html](p2p-webrtc/pipecat-cloud/client/index.html)
- [p2p-webrtc/pipecat-cloud/client/package-lock.json](p2p-webrtc/pipecat-cloud/client/package-lock.json)
- [p2p-webrtc/pipecat-cloud/client/package.json](p2p-webrtc/pipecat-cloud/client/package.json)
- [p2p-webrtc/pipecat-cloud/client/src/app.ts](p2p-webrtc/pipecat-cloud/client/src/app.ts)
- [p2p-webrtc/pipecat-cloud/client/src/style.css](p2p-webrtc/pipecat-cloud/client/src/style.css)
- [p2p-webrtc/pipecat-cloud/pyproject.toml](p2p-webrtc/pipecat-cloud/pyproject.toml)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift](simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift)

</details>



## Purpose and Scope

The `pipecat-examples` repository is a collection of reference implementations demonstrating Pipecat's voice AI capabilities across different platforms, transports, and deployment scenarios. These examples bridge the gap between basic tutorials and production applications, showcasing real-world patterns for building conversational AI systems with speech-to-text (STT), large language models (LLM), and text-to-speech (TTS) services.

The repository is organized into three primary categories:

- **Telephony Integration Examples**: Voice AI over traditional phone networks using Twilio and Daily PSTN
- **Cloud Deployment Examples**: Production deployment patterns for AWS AgentCore and Pipecat Cloud
- **Multi-Platform Client Examples**: Client implementations across web, iOS, Android, and React Native

This overview provides a high-level map of the repository's structure and common architectural patterns. For setup instructions, see [Getting Started](page:1.1). For detailed repository organization, see [Repository Structure](page:1.2). For common patterns shared across examples, see [Common Architecture Patterns](page:1.3).

## Repository Organization

**High-Level Example Categories**

The repository demonstrates three primary integration patterns, each with distinct transport mechanisms and deployment requirements:

```mermaid
graph TB
    subgraph "Telephony Integration"
        TwilioIn["twilio-chatbot/<br/>Inbound calls"]
        TwilioOut["twilio-chatbot/<br/>Outbound calls"]
        PhonePSTN["phone-chatbot/<br/>Daily PSTN dial-in"]
    end
    
    subgraph "Cloud Deployment"
        AWSWebSocket["deployment/aws-agentcore-websocket/<br/>AgentCore + WebSocket"]
        AWSPipeline["deployment/aws-agentcore-pipeline/<br/>AgentCore + Pipeline"]
        P2PCloud["p2p-webrtc/pipecat-cloud/<br/>SmallWebRTC + Pipecat Cloud"]
    end
    
    subgraph "Multi-Platform Clients"
        SimpleChatIOS["simple-chatbot/client/ios/<br/>Swift + PipecatClientIOSDaily"]
        SimpleChatAndroid["simple-chatbot/client/android/<br/>Kotlin + Daily Transport"]
        SimpleChatRN["simple-chatbot/client/react-native/<br/>React Native + Daily"]
        SimpleChatWeb["simple-chatbot/client/web/<br/>TypeScript + Daily"]
        CodeHelper["code-helper/<br/>Custom text processing"]
        VideoTransform["video-transform-android/<br/>Video + SmallWebRTC"]
    end
    
    subgraph "Backend Services"
        BotPy["bot.py<br/>Pipecat pipeline"]
        AgentPy["agent.py<br/>BedrockAgentCoreApp"]
        ServerPy["server.py<br/>FastAPI endpoints"]
    end
    
    TwilioIn --> BotPy
    TwilioOut --> BotPy
    PhonePSTN --> BotPy
    
    AWSWebSocket --> AgentPy
    AWSWebSocket --> ServerPy
    AWSPipeline --> AgentPy
    P2PCloud --> BotPy
    
    SimpleChatIOS --> BotPy
    SimpleChatAndroid --> BotPy
    SimpleChatRN --> BotPy
    SimpleChatWeb --> BotPy
    CodeHelper --> BotPy
    VideoTransform --> BotPy
```

**Sources:** [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:1-720](), [deployment/aws-agentcore-websocket/README.md:1-173](), [p2p-webrtc/pipecat-cloud/bot.py:1-150](), [code-helper/server/bot.py:1-251]()

## Core Pipeline Architecture

**Standard STT → LLM → TTS Pipeline**

All examples implement variations of a standard Pipecat pipeline that processes audio input through speech recognition, language model inference, and speech synthesis:

```mermaid
graph LR
    Client["Client<br/>(Web/iOS/Android/Phone)"]
    Transport["Transport<br/>DailyTransport<br/>FastAPIWebsocketTransport<br/>SmallWebRTCTransport"]
    
    subgraph Pipeline["Pipeline()"]
        Input["transport.input()"]
        RTVI["RTVIProcessor"]
        STT["DeepgramSTTService"]
        UserCtx["context_aggregator.user()"]
        LLM["OpenAILLMService<br/>AWSBedrockLLMService"]
        TTS["CartesiaTTSService"]
        Output["transport.output()"]
        AssistCtx["context_aggregator.assistant()"]
    end
    
    Task["PipelineTask<br/>PipelineRunner"]
    
    Client --> Transport
    Transport --> Input
    Input --> RTVI
    RTVI --> STT
    STT --> UserCtx
    UserCtx --> LLM
    LLM --> TTS
    TTS --> Output
    Output --> AssistCtx
    Output --> Transport
    Transport --> Client
    
    Pipeline --> Task
```

**Key Pipeline Components:**

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Transport Input | `transport.input()` | Receives audio frames from client |
| STT Service | `DeepgramSTTService` | Converts speech to text transcripts |
| Context Aggregator | `LLMContextAggregatorPair` | Manages conversation history |
| LLM Service | `OpenAILLMService`, `AWSBedrockLLMService` | Generates conversational responses |
| TTS Service | `CartesiaTTSService` | Synthesizes speech from text |
| Transport Output | `transport.output()` | Sends audio frames to client |
| RTVI Processor | `RTVIProcessor` | Handles real-time voice interface events |

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:30-110](), [deployment/aws-agentcore-websocket/agent/agent.py:46-155](), [code-helper/server/bot.py:67-224]()

## Transport and Deployment Patterns

**Transport Implementations**

The examples demonstrate three primary transport mechanisms for real-time audio communication:

| Transport | Code Class | Use Case | Examples |
|-----------|------------|----------|----------|
| Daily WebRTC | `DailyTransport` | Browser/mobile clients with Daily.co | `simple-chatbot/` |
| SmallWebRTC | `SmallWebRTCTransport` | P2P WebRTC without Daily | `p2p-webrtc/`, `code-helper/` |
| FastAPI WebSocket | `FastAPIWebsocketTransport` | Custom WebSocket servers | `deployment/aws-agentcore-websocket/` |
| Twilio Media Streams | (via WebSocket) | PSTN telephony | `twilio-chatbot/` |

**Deployment Architectures**

```mermaid
graph TB
    subgraph Local["Local Development"]
        LocalBot["bot.py<br/>localhost:7860"]
        Ngrok["ngrok tunnel"]
        LocalClient["Local client"]
    end
    
    subgraph Cloud["Pipecat Cloud"]
        CloudAPI["api.pipecat.daily.co"]
        DockerBot["Dockerized bot.py<br/>pipecat-base image"]
        CloudClient["Web/mobile client"]
    end
    
    subgraph AWS["AWS AgentCore"]
        ServerPy["server.py<br/>URL generator"]
        AgentCorePy["agent.py<br/>BedrockAgentCoreApp"]
        BedrockRuntime["Bedrock AgentCore Runtime"]
        AWSClient["Client application"]
    end
    
    LocalClient --> Ngrok
    Ngrok --> LocalBot
    
    CloudClient --> CloudAPI
    CloudAPI --> DockerBot
    
    AWSClient --> ServerPy
    ServerPy -.generates signed URL.-> BedrockRuntime
    AWSClient --> BedrockRuntime
    BedrockRuntime --> AgentCorePy
```

**Sources:** [deployment/aws-agentcore-websocket/README.md:1-173](), [deployment/aws-agentcore-websocket/agent/agent.py:157-180](), [deployment/aws-agentcore-websocket/server/server.py:42-87](), [p2p-webrtc/pipecat-cloud/bot.py:113-144]()

## Client Technology Stack

**Multi-Platform Client Support**

The repository includes client implementations across all major platforms, each using platform-specific Pipecat SDKs:

```mermaid
graph TB
    subgraph Web["Web Clients (TypeScript)"]
        PCClientJS["@pipecat-ai/client-js"]
        SmallWebRTC["@pipecat-ai/small-webrtc-transport"]
        DailyTransportJS["@pipecat-ai/daily-transport"]
        WSTransport["@pipecat-ai/websocket-transport"]
        ViteReact["Vite + React<br/>Vanilla JS"]
    end
    
    subgraph iOS["iOS Clients (Swift)"]
        PCDaily["PipecatClientIOSDaily<br/>v1.1.3"]
        PCiOS["pipecat-client-ios"]
        DailyiOS["daily-client-ios<br/>v0.35.0"]
        SwiftUI["SwiftUI + Swift Package Manager"]
    end
    
    subgraph Android["Android Clients (Kotlin)"]
        PCDailyAndroid["ai.pipecat:daily-transport<br/>v1.0.3-1.1.0"]
        SmallWebRTCAndroid["ai.pipecat:small-webrtc-transport"]
        JetpackCompose["Jetpack Compose<br/>Gradle"]
    end
    
    subgraph ReactNative["React Native Clients"]
        PCDailyRN["@pipecat-ai/react-native-daily-transport<br/>v1.4.0"]
        DailyRN["@daily-co/react-native-daily-js<br/>v0.82.0"]
        Expo["Expo SDK 54.0.21"]
    end
    
    ViteReact --> PCClientJS
    PCClientJS --> SmallWebRTC
    PCClientJS --> DailyTransportJS
    PCClientJS --> WSTransport
    
    SwiftUI --> PCDaily
    PCDaily --> PCiOS
    PCDaily --> DailyiOS
    
    JetpackCompose --> PCDailyAndroid
    JetpackCompose --> SmallWebRTCAndroid
    
    Expo --> PCDailyRN
    PCDailyRN --> DailyRN
```

**Client Example Locations:**

| Platform | Directory | Key Files |
|----------|-----------|-----------|
| iOS | `simple-chatbot/client/ios/` | `CallContainerModel.swift`, `SimpleChatbot.xcodeproj` |
| Android | `simple-chatbot/client/android/` | `VoiceClientManager.kt` |
| React Native | `simple-chatbot/client/react-native/` | `VoiceClientContext.tsx` |
| Web | `simple-chatbot/client/web/`, `code-helper/client/` | `app.js`, `config.js` |

**Sources:** [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:1-720](), [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:1-34](), [code-helper/client/src/app.js:1-420](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:1-187]()

## Learning Progression

The repository is designed for users who have completed basic Pipecat tutorials and are ready for intermediate to advanced implementations. The recommended learning path progresses from simple client-server examples to complex production deployments:

1. **Foundation:** Start with basic examples in the main Pipecat repository
2. **Intermediate:** Explore `simple-chatbot/` for client-server architecture
3. **Advanced:** Implement production features with `twilio-chatbot/` or `aws-strands/`
4. **Production:** Deploy using examples in `deployment/` with monitoring from `open-telemetry/`

**Sources:** [README.md:9-21](), [README.md:30-36]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)
- [p2p-webrtc/pipecat-cloud/.gitignore](p2p-webrtc/pipecat-cloud/.gitignore)
- [p2p-webrtc/pipecat-cloud/bot.py](p2p-webrtc/pipecat-cloud/bot.py)
- [p2p-webrtc/pipecat-cloud/client/README.md](p2p-webrtc/pipecat-cloud/client/README.md)
- [p2p-webrtc/pipecat-cloud/client/env.example](p2p-webrtc/pipecat-cloud/client/env.example)
- [p2p-webrtc/pipecat-cloud/client/index.html](p2p-webrtc/pipecat-cloud/client/index.html)
- [p2p-webrtc/pipecat-cloud/client/package-lock.json](p2p-webrtc/pipecat-cloud/client/package-lock.json)
- [p2p-webrtc/pipecat-cloud/client/package.json](p2p-webrtc/pipecat-cloud/client/package.json)
- [p2p-webrtc/pipecat-cloud/client/src/app.ts](p2p-webrtc/pipecat-cloud/client/src/app.ts)
- [p2p-webrtc/pipecat-cloud/client/src/style.css](p2p-webrtc/pipecat-cloud/client/src/style.css)
- [p2p-webrtc/pipecat-cloud/pyproject.toml](p2p-webrtc/pipecat-cloud/pyproject.toml)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift](simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift)

</details>



This guide walks through the initial setup required to run examples in the pipecat-examples repository. It covers prerequisites, environment configuration, and running your first voice AI bot. For information about the repository's organization and example categories, see [Repository Structure](#1.2). For details on the common architectural patterns used across examples, see [Common Architecture Patterns](#1.3).

## Prerequisites

### Required Accounts

All examples require API keys from AI service providers. At minimum, you need accounts with:

| Service | Purpose | Sign-up URL |
|---------|---------|-------------|
| **Deepgram** | Speech-to-Text (STT) | https://deepgram.com |
| **OpenAI** or **Google** | Language Model (LLM) | https://openai.com or https://ai.google.dev |
| **Cartesia** | Text-to-Speech (TTS) | https://cartesia.ai |

Additional services required for specific examples:

| Service | Required For | Sign-up URL |
|---------|--------------|-------------|
| **Daily.co** | WebRTC examples, Simple Chatbot | https://daily.co |
| **Twilio** | Telephony examples | https://twilio.com |
| **AWS** | AgentCore deployment examples | https://aws.amazon.com |

### Development Tools

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| **Python** | 3.10+ | Bot server runtime |
| **uv** | Latest | Python package manager |
| **Node.js** | 18+ | Web client development |
| **npm** or **yarn** | Latest | JavaScript package management |

Platform-specific tools:

- **iOS**: Xcode 15.4+, Swift 5.0+, iOS 17.5+ target
- **Android**: Android SDK 26-35, Kotlin, Gradle
- **React Native**: Expo SDK 54+, React Native 0.81.5+

**Sources:** [deployment/aws-agentcore-websocket/README.md:5-12](), [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:464](), [p2p-webrtc/pipecat-cloud/pyproject.toml:5]()

## Configuration Pattern

All examples follow a consistent configuration pattern using environment variables stored in `.env` files. The pattern establishes the connection between API credentials and service initialization in the bot code.

```mermaid
flowchart TD
    envExample["env.example<br/>(Template file)"]
    dotEnv[".env<br/>(Local credentials)"]
    
    subgraph "Environment Variables"
        deepgramKey["DEEPGRAM_API_KEY"]
        openaiKey["OPENAI_API_KEY"]
        cartesiaKey["CARTESIA_API_KEY"]
        dailyKey["DAILY_API_KEY"]
    end
    
    subgraph "Bot Code Initialization"
        loadDotenv["load_dotenv()"]
        sttInit["DeepgramSTTService(api_key=os.getenv('DEEPGRAM_API_KEY'))"]
        llmInit["OpenAILLMService(api_key=os.getenv('OPENAI_API_KEY'))"]
        ttsInit["CartesiaTTSService(api_key=os.getenv('CARTESIA_API_KEY'))"]
    end
    
    envExample -.copy.-> dotEnv
    dotEnv --> deepgramKey
    dotEnv --> openaiKey
    dotEnv --> cartesiaKey
    dotEnv --> dailyKey
    
    loadDotenv --> dotEnv
    loadDotenv --> sttInit
    loadDotenv --> llmInit
    loadDotenv --> ttsInit
```

**Sources:** [deployment/aws-agentcore-websocket/agent/env.example:1-5](), [p2p-webrtc/pipecat-cloud/bot.py:9-10](), [p2p-webrtc/pipecat-cloud/bot.py:41-46]()

### Setting Up Environment Variables

Each example directory contains an `env.example` file listing required variables:

```bash
# Navigate to an example directory
cd p2p-webrtc/pipecat-cloud

# Copy the example file
cp env.example .env

# Edit .env with your API keys
# DEEPGRAM_API_KEY=your_key_here
# OPENAI_API_KEY=your_key_here
# CARTESIA_API_KEY=your_key_here
```

The bot code loads these variables using `load_dotenv(override=True)` at startup, making them available to service constructors via `os.getenv()`.

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:27](), [deployment/aws-agentcore-websocket/agent/agent.py:35]()

## Running Your First Example: P2P WebRTC

The P2P WebRTC example demonstrates the core Pipecat flow with minimal setup. It consists of a Python bot server and a TypeScript web client.

### Bot Server Setup

```bash
# Navigate to the example
cd p2p-webrtc/pipecat-cloud

# Install Python dependencies
uv sync

# Configure environment (see previous section)
cp env.example .env
# Edit .env with your API keys

# Run the bot server
uv run pipecat-cloud run --local
```

The `bot.py` file defines the bot entry point in the `bot()` function. The server uses `SmallWebRTCTransport` for WebRTC communication and constructs a pipeline with `DeepgramSTTService`, `OpenAILLMService`, and `CartesiaTTSService`.

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:113-143](), [p2p-webrtc/pipecat-cloud/pyproject.toml:1-9]()

### Web Client Setup

```bash
# Navigate to the client directory
cd client

# Install JavaScript dependencies
npm install

# Configure client environment
cp env.example .env
# Set VITE_PIPECAT_BASE_URL and VITE_PIPECAT_PUBLIC_API

# Start the development server
npm run dev
```

Open http://localhost:5173 in your browser. The client initializes a `PipecatClient` with `SmallWebRTCTransport` and connects to the bot server.

**Sources:** [p2p-webrtc/pipecat-cloud/client/README.md:1-28](), [p2p-webrtc/pipecat-cloud/client/package.json:1-24]()

## Connection Flow and Event System

When you click "Connect" in the web client, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Browser as "Web Browser<br/>app.ts:WebRTCApp"
    participant PipecatClient as "PipecatClient<br/>@pipecat-ai/client-js"
    participant Transport as "SmallWebRTCTransport"
    participant Server as "Bot Server<br/>bot.py:bot()"
    participant Pipeline as "Pipeline<br/>[STT→LLM→TTS]"
    
    Browser->>PipecatClient: start()
    PipecatClient->>PipecatClient: initDevices()
    PipecatClient->>Server: POST /start (startBotAndConnect)
    Server-->>PipecatClient: WebRTC connection params
    
    PipecatClient->>Transport: connect()
    Transport->>Server: Establish WebRTC connection
    Server->>Pipeline: on_client_connected()
    
    Pipeline-->>Browser: onConnected callback
    Pipeline-->>Browser: onBotReady callback
    
    Note over Browser,Pipeline: Bot ready for conversation
    
    Browser->>Transport: Audio input (microphone)
    Transport->>Pipeline: Audio frames
    Pipeline->>Pipeline: DeepgramSTTService processes audio
    Pipeline-->>Browser: onUserTranscript(transcript)
    
    Pipeline->>Pipeline: OpenAILLMService generates response
    Pipeline-->>Browser: onBotTranscript(text)
    
    Pipeline->>Pipeline: CartesiaTTSService synthesizes audio
    Pipeline->>Transport: Audio output frames
    Transport-->>Browser: Bot audio (speaker)
    
    Browser->>PipecatClient: stop()
    PipecatClient->>Transport: disconnect()
    Transport->>Server: Close connection
    Server->>Pipeline: on_client_disconnected()
    Pipeline-->>Browser: onDisconnected callback
```

The web client defines event callbacks in the `PipecatClientOptions.callbacks` object:

- `onConnected`: Fired when WebRTC connection establishes
- `onBotReady`: Fired when bot pipeline is initialized
- `onUserTranscript`: Receives user speech transcription
- `onBotTranscript`: Receives bot LLM response text
- `onBotStartedSpeaking` / `onBotStoppedSpeaking`: Track bot audio state
- `onDisconnected`: Fired on connection termination

**Sources:** [p2p-webrtc/pipecat-cloud/client/src/app.ts:40-97](), [p2p-webrtc/pipecat-cloud/bot.py:92-106]()

## Service Initialization in Bot Code

The bot's `run_bot()` function demonstrates how Pipecat services are instantiated and configured:

```mermaid
flowchart LR
    subgraph "Service Construction"
        STT["DeepgramSTTService<br/>api_key from env"]
        LLM["OpenAILLMService<br/>api_key from env<br/>model='gpt-4o'"]
        TTS["CartesiaTTSService<br/>api_key from env<br/>voice_id='71a7ad14...'"]
    end
    
    subgraph "Context Setup"
        Messages["messages = [...]<br/>system prompt"]
        Tools["tools = NOT_GIVEN"]
        LLMContext["LLMContext(messages, tools)"]
        Aggregator["LLMContextAggregatorPair(context)"]
    end
    
    subgraph "Pipeline Assembly"
        RTVI["RTVIProcessor<br/>(client events)"]
        PipelineConstruct["Pipeline([<br/>  transport.input(),<br/>  rtvi,<br/>  stt,<br/>  context_aggregator.user(),<br/>  llm,<br/>  tts,<br/>  transport.output(),<br/>  context_aggregator.assistant()<br/>])"]
    end
    
    STT --> PipelineConstruct
    LLM --> PipelineConstruct
    TTS --> PipelineConstruct
    RTVI --> PipelineConstruct
    Aggregator --> PipelineConstruct
    LLMContext --> Aggregator
    Messages --> LLMContext
    Tools --> LLMContext
```

The `Pipeline` class receives a list of processors that form the voice AI processing chain. Audio flows from `transport.input()` through each processor to `transport.output()`. The `LLMContextAggregatorPair` maintains conversation history, splitting into `user()` and `assistant()` components to update context before and after LLM processing.

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:30-80](), [p2p-webrtc/pipecat-cloud/bot.py:82-90]()

## iOS Client Example

For mobile examples, the setup follows a similar pattern but uses platform-specific SDKs. The iOS Simple Chatbot example uses Swift Package Manager:

```mermaid
flowchart TD
    subgraph "iOS Project Setup"
        Xcode["Xcode Project<br/>SimpleChatbot.xcodeproj"]
        SPM["Swift Package Manager<br/>Package.resolved"]
        
        subgraph "Dependencies"
            PipecatDaily["PipecatClientIOSDaily<br/>v1.1.3"]
            PipecatIOS["pipecat-client-ios<br/>v1.1.3"]
            DailyIOS["daily-client-ios<br/>v0.35.0"]
        end
    end
    
    subgraph "Application Code"
        App["SimpleChatbotApp.swift"]
        Model["CallContainerModel.swift<br/>@ObservableObject"]
        View["PreJoinView.swift<br/>MeetingView.swift"]
    end
    
    Xcode --> SPM
    SPM --> PipecatDaily
    PipecatDaily --> PipecatIOS
    PipecatDaily --> DailyIOS
    
    App --> Model
    App --> View
    Model --> PipecatDaily
```

The `CallContainerModel` class instantiates `PipecatClient` with `DailyTransport` and implements `PipecatClientDelegate` to receive callbacks like `onTransportStateChanged`, `onBotReady`, `onUserTranscript`, and `onBotTranscript`.

**Sources:** [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:709-716](), [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:1-33](), [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:6-75]()

## Next Steps

After successfully running your first example:

1. **Explore Different Examples**: Try telephony integration ([Twilio Inbound Chatbot](#3.1)), cloud deployment ([AWS AgentCore](#4.1)), or advanced features ([Code Helper](#5.1))

2. **Customize Bot Behavior**: Modify the system prompt in `messages`, add function calling with `FunctionSchema` and `ToolsSchema`, or swap service providers (e.g., use `GoogleLLMService` instead of `OpenAILLMService`)

3. **Deploy to Production**: Follow deployment guides for [Pipecat Cloud](#4.3) or [AWS AgentCore](#4.1) to make your bot publicly accessible

4. **Build Custom Clients**: Implement clients for your platform using the appropriate Pipecat SDK ([iOS](#2.1), [Android](#2.2), [React Native](#2.3), or web)

For a comprehensive understanding of the patterns and components used across examples, see [Common Architecture Patterns](#1.3). For deployment-specific configuration, see [Deployment Configurations](#6.3).

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:48-62](), [deployment/aws-agentcore-websocket/README.md:89-172]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-helper/.gitignore](code-helper/.gitignore)
- [code-helper/README.md](code-helper/README.md)
- [code-helper/client/index.html](code-helper/client/index.html)
- [code-helper/client/package-lock.json](code-helper/client/package-lock.json)
- [code-helper/client/package.json](code-helper/client/package.json)
- [code-helper/client/src/app.js](code-helper/client/src/app.js)
- [code-helper/client/src/config.js](code-helper/client/src/config.js)
- [code-helper/client/src/style.css](code-helper/client/src/style.css)
- [code-helper/server/.env.example](code-helper/server/.env.example)
- [code-helper/server/bot.py](code-helper/server/bot.py)
- [code-helper/server/pyproject.toml](code-helper/server/pyproject.toml)
- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift](simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift)
- [twilio-chatbot/outbound/Dockerfile](twilio-chatbot/outbound/Dockerfile)
- [twilio-chatbot/outbound/README.md](twilio-chatbot/outbound/README.md)
- [twilio-chatbot/outbound/bot.py](twilio-chatbot/outbound/bot.py)
- [twilio-chatbot/outbound/env.example](twilio-chatbot/outbound/env.example)
- [twilio-chatbot/outbound/pcc-deploy.toml](twilio-chatbot/outbound/pcc-deploy.toml)
- [twilio-chatbot/outbound/pyproject.toml](twilio-chatbot/outbound/pyproject.toml)
- [twilio-chatbot/outbound/server.py](twilio-chatbot/outbound/server.py)
- [twilio-chatbot/outbound/server_utils.py](twilio-chatbot/outbound/server_utils.py)

</details>



## Purpose and Scope

This document describes the organization and structure of the pipecat-examples repository. It covers the high-level directory layout, common patterns across examples, and the organization of platform-specific code. For information about the architectural patterns used within individual examples, see [Common Architecture Patterns](#1.3). For setup and configuration details, see [Getting Started](#1.1) and [Configuration and Setup](#6).

## Repository Organization

The repository is organized into three main categories of examples, each demonstrating different aspects of Pipecat's capabilities:

```mermaid
graph TB
    Root["pipecat-examples/"]
    
    subgraph "Telephony Examples"
        TI["twilio-chatbot/inbound/"]
        TO["twilio-chatbot/outbound/"]
        PD["phone-chatbot/"]
    end
    
    subgraph "Multi-Platform Examples"
        SC["simple-chatbot/"]
        CH["code-helper/"]
        VT["video-transform-android/"]
    end
    
    subgraph "Cloud Deployment"
        AWS["deployment/aws-agentcore-websocket/"]
        P2P["deployment/p2p-webrtc/"]
    end
    
    Root --> TI
    Root --> TO
    Root --> PD
    Root --> SC
    Root --> CH
    Root --> VT
    Root --> AWS
    Root --> P2P
    
    TI --> TIServer["server.py + bot.py"]
    TO --> TOServer["server.py + bot.py + server_utils.py"]
    
    SC --> SCServer["server/bot.py"]
    SC --> SCClients["client/ios/ + client/android/ + client/react-native/"]
    
    CH --> CHServer["server/bot.py"]
    CH --> CHClient["client/src/app.js"]
    
    AWS --> AWSAgent["agent/agent.py"]
    AWS --> AWSServer["server/server.py"]
    AWS --> AWSClient["client/"]
```

**Categories:**

| Category | Purpose | Example Directories |
|----------|---------|-------------------|
| **Telephony Integration** | Phone call handling via PSTN/SIP | `twilio-chatbot/`, `phone-chatbot/` |
| **Multi-Platform Clients** | Cross-platform client implementations | `simple-chatbot/`, `code-helper/`, `video-transform-android/` |
| **Cloud Deployment** | Production hosting patterns | `deployment/aws-agentcore-websocket/`, `deployment/p2p-webrtc/` |

Sources: Repository overview from high-level diagrams, [code-helper/README.md](), [deployment/aws-agentcore-websocket/README.md](), [twilio-chatbot/outbound/README.md]()

## Common Directory Patterns

### Server-Only Examples

Examples that focus on telephony integration typically contain only server-side code:

```mermaid
graph LR
    Example["twilio-chatbot/outbound/"]
    
    Example --> BotPy["bot.py<br/>Pipeline & conversation logic"]
    Example --> ServerPy["server.py<br/>FastAPI endpoints"]
    Example --> Utils["server_utils.py<br/>Helper functions"]
    Example --> PyProject["pyproject.toml<br/>Dependencies"]
    Example --> EnvExample["env.example<br/>Configuration template"]
    Example --> Dockerfile["Dockerfile<br/>Container image"]
    Example --> Deploy["pcc-deploy.toml<br/>Pipecat Cloud config"]
```

**Key files:**
- `bot.py` - Contains the Pipecat pipeline implementation with STT, LLM, and TTS services
- `server.py` - FastAPI application with HTTP endpoints and WebSocket handlers
- `pyproject.toml` - Python dependencies using `uv` package manager
- `env.example` - Template for required environment variables

Sources: [twilio-chatbot/outbound/bot.py](), [twilio-chatbot/outbound/server.py](), [twilio-chatbot/outbound/pyproject.toml](), [twilio-chatbot/outbound/env.example]()

### Client-Server Examples

Examples demonstrating multi-platform clients follow a split structure:

```mermaid
graph TB
    Example["simple-chatbot/"]
    
    subgraph "Server"
        ServerDir["server/"]
        BotPy["bot.py"]
        ServerPyProject["pyproject.toml"]
        ServerEnv[".env.example"]
        
        ServerDir --> BotPy
        ServerDir --> ServerPyProject
        ServerDir --> ServerEnv
    end
    
    subgraph "iOS Client"
        IOSDir["client/ios/"]
        XcodeProj["SimpleChatbot.xcodeproj"]
        SwiftFiles["*.swift files"]
        PackageResolved["Package.resolved"]
        
        IOSDir --> XcodeProj
        IOSDir --> SwiftFiles
        IOSDir --> PackageResolved
    end
    
    subgraph "Android Client"
        AndroidDir["client/android/"]
        BuildGradle["build.gradle.kts"]
        KotlinFiles["*.kt files"]
        
        AndroidDir --> BuildGradle
        AndroidDir --> KotlinFiles
    end
    
    subgraph "React Native Client"
        RNDir["client/react-native/"]
        PackageJson["package.json"]
        AppFiles["App.tsx"]
        
        RNDir --> PackageJson
        RNDir --> AppFiles
    end
    
    Example --> ServerDir
    Example --> IOSDir
    Example --> AndroidDir
    Example --> RNDir
```

Sources: [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj](), Directory structure from file paths

### Web Client Examples

Web-based examples like `code-helper` organize client code separately:

```
code-helper/
├── server/
│   ├── bot.py                    # Pipecat pipeline with LLMTextProcessor
│   ├── pyproject.toml            # Server dependencies
│   └── .env.example              # Server configuration
├── client/
│   ├── src/
│   │   ├── app.js                # VoiceChatClient class
│   │   ├── config.js             # Transport configuration
│   │   └── style.css             # UI styling
│   ├── index.html                # Entry point
│   ├── package.json              # Client dependencies
│   └── package-lock.json         # Dependency lock file
└── README.md                     # Setup instructions
```

**Client dependencies** (from [code-helper/client/package.json:11-15]()):
- `@pipecat-ai/client-js` - Core Pipecat client SDK
- `@pipecat-ai/daily-transport` - Daily.co transport layer
- `@pipecat-ai/small-webrtc-transport` - Small WebRTC transport
- `highlight.js` - Syntax highlighting for code snippets

Sources: [code-helper/README.md:90-106](), [code-helper/client/package.json](), [code-helper/client/src/app.js]()

## AWS AgentCore Deployment Structure

The AWS AgentCore example demonstrates a three-component architecture:

```mermaid
graph TB
    Root["deployment/aws-agentcore-websocket/"]
    
    subgraph "Agent Component"
        AgentDir["agent/"]
        AgentPy["agent.py<br/>BedrockAgentCoreApp"]
        AgentPyProject["pyproject.toml<br/>bedrock-agentcore + pipecat-ai"]
        AgentEnv[".env<br/>AWS_* + DEEPGRAM + CARTESIA"]
        
        AgentDir --> AgentPy
        AgentDir --> AgentPyProject
        AgentDir --> AgentEnv
    end
    
    subgraph "Server Component"
        ServerDir["server/"]
        ServerPy["server.py<br/>/start endpoint"]
        ServerPyProject["pyproject.toml"]
        ServerEnv[".env<br/>AWS credentials + AGENT_RUNTIME_ARN"]
        
        ServerDir --> ServerPy
        ServerDir --> ServerPyProject
        ServerDir --> ServerEnv
    end
    
    subgraph "Client Component"
        ClientDir["client/"]
        ClientCode["Client implementation"]
        
        ClientDir --> ClientCode
    end
    
    subgraph "Tooling"
        Scripts["scripts/launch.sh<br/>Deployment automation"]
        RootPyProject["pyproject.toml<br/>bedrock-agentcore-starter-toolkit"]
    end
    
    Root --> AgentDir
    Root --> ServerDir
    Root --> ClientDir
    Root --> Scripts
    Root --> RootPyProject
```

**Component responsibilities:**

| Component | Purpose | Key File | Deployment Target |
|-----------|---------|----------|-------------------|
| `agent/` | Bot pipeline logic | `agent.py` with `@app.websocket` decorator | AWS Bedrock AgentCore Runtime |
| `server/` | WebSocket URL generation | `server.py` with `/start` endpoint | Any server (EC2, local, etc.) |
| `client/` | User interface | Platform-specific | User's device |
| `scripts/` | Deployment automation | `launch.sh` | Developer machine |

**Agent entry point** ([deployment/aws-agentcore-websocket/agent/agent.py:157-174]()):
```python
@app.websocket
async def agentcore_bot(websocket, context):
    """Bot entry point for running on Amazon Bedrock AgentCore Runtime."""
    await websocket.accept()
    
    transport = FastAPIWebsocketTransport(
        websocket=websocket,
        params=FastAPIWebsocketParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            add_wav_header=False,
            vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.2)),
            turn_analyzer=LocalSmartTurnAnalyzerV3(),
            serializer=ProtobufFrameSerializer(),
        ),
    )
    
    await run_bot(transport, RunnerArguments())
```

Sources: [deployment/aws-agentcore-websocket/README.md](), [deployment/aws-agentcore-websocket/agent/agent.py](), [deployment/aws-agentcore-websocket/server/server.py](), [deployment/aws-agentcore-websocket/scripts/launch.sh]()

## Platform-Specific Client Structure

### iOS Client Organization

iOS clients use Swift Package Manager for dependencies and follow a standard Xcode project structure:

```mermaid
graph TB
    IOSRoot["client/ios/SimpleChatbot/"]
    
    subgraph "Application"
        App["SimpleChatbotApp.swift<br/>@main entry point"]
    end
    
    subgraph "Views"
        Views["views/"]
        PreJoin["PreJoinView.swift"]
        Meeting["MeetingView.swift"]
        Settings["settings/SettingsView.swift"]
        Components["components/<br/>WaveformView, MicrophoneView"]
        
        Views --> PreJoin
        Views --> Meeting
        Views --> Settings
        Views --> Components
    end
    
    subgraph "Model"
        Model["model/"]
        CallModel["CallContainerModel.swift<br/>PipecatClientDelegate"]
        Mock["MockCallContainerModel.swift"]
        
        Model --> CallModel
        Model --> Mock
    end
    
    subgraph "Resources"
        Assets["Assets.xcassets"]
        Info["Info.plist"]
    end
    
    subgraph "Dependencies"
        Resolved["Package.resolved<br/>PipecatClientIOSDaily v1.1.3"]
        XcProj["SimpleChatbot.xcodeproj"]
    end
    
    IOSRoot --> App
    IOSRoot --> Views
    IOSRoot --> Model
    IOSRoot --> Assets
    IOSRoot --> Info
    IOSRoot --> Resolved
    IOSRoot --> XcProj
```

**Core model class** ([simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:6-40]()):
- `CallContainerModel` - Main view model implementing `PipecatClientDelegate`
- `pipecatClientIOS: PipecatClient?` - Client instance
- Published properties for UI state: `voiceClientStatus`, `isInCall`, `isBotReady`, `isMicEnabled`
- Audio level monitoring: `remoteAudioLevel`, `localAudioLevel`

**Swift Package Dependencies** ([simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:4-30]()):
- `PipecatClientIOSDaily` v1.1.3
- `pipecat-client-ios` (dependency of above)
- `daily-client-ios` v0.35.0 (WebRTC infrastructure)

Sources: [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj](), [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift](), [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved]()

### Web Client Organization

Web clients use modern JavaScript tooling with Vite for development:

```mermaid
graph LR
    WebClient["client/"]
    
    subgraph "Entry Points"
        Index["index.html<br/>DOM structure"]
        AppJS["src/app.js<br/>VoiceChatClient class"]
    end
    
    subgraph "Configuration"
        Config["src/config.js<br/>AVAILABLE_TRANSPORTS<br/>createTransport()"]
    end
    
    subgraph "Styling"
        CSS["src/style.css<br/>UI components"]
    end
    
    subgraph "Dependencies"
        PkgJson["package.json<br/>@pipecat-ai packages"]
        PkgLock["package-lock.json"]
    end
    
    WebClient --> Index
    WebClient --> AppJS
    WebClient --> Config
    WebClient --> CSS
    WebClient --> PkgJson
    WebClient --> PkgLock
```

**Transport configuration** ([code-helper/client/src/config.js:6-15]()):
```javascript
export const AVAILABLE_TRANSPORTS = ['smallwebrtc'];
export const DEFAULT_TRANSPORT = 'smallwebrtc';

export const TRANSPORT_CONFIG = {
  daily: { endpoint: 'http://localhost:7860/start' },
  smallwebrtc: {
    webrtcRequestParams: { endpoint: 'http://localhost:7860/api/offer' },
  },
};
```

**Main client class** ([code-helper/client/src/app.js:20-29]()):
- `VoiceChatClient` - Manages connection and UI state
- `PipecatClient` - Core SDK instance
- Event handlers: `onConnected`, `onUserTranscript`, `onBotOutput`, `onError`
- Transport selection: SmallWebRTC or Daily

Sources: [code-helper/client/src/app.js](), [code-helper/client/src/config.js](), [code-helper/client/index.html](), [code-helper/client/package.json]()

## Dependency Management Patterns

### Python Dependencies (Server/Agent)

All Python examples use `uv` for dependency management with `pyproject.toml`:

**Example dependency specification** ([code-helper/server/pyproject.toml:1-14]()):
```toml
[project]
name = "code-helper"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "pipecat-ai[deepgram,cartesia,elevenlabs,local-smart-turn-v3,openai,runner,silero,webrtc]>=0.0.96",
]

[dependency-groups]
dev = [
    "pyright>=1.1.404,<2",
    "ruff>=0.12.11,<1",
]
```

**Common Pipecat extras:**

| Extra | Purpose | Used By |
|-------|---------|---------|
| `deepgram` | Deepgram STT service | Most examples |
| `cartesia` | Cartesia TTS service | Most examples |
| `openai` | OpenAI LLM service | Simple chatbot, Code helper |
| `google` | Google/Gemini LLM service | Twilio examples |
| `aws` | AWS Bedrock services | AgentCore examples |
| `silero` | Silero VAD analyzer | Examples with voice activity detection |
| `websocket` | WebSocket transport | AgentCore, Twilio examples |
| `webrtc` | WebRTC transport (Daily) | Simple chatbot, Code helper |
| `runner` | Pipecat runner utilities | All examples |

Sources: [code-helper/server/pyproject.toml](), [deployment/aws-agentcore-websocket/agent/pyproject.toml](), [twilio-chatbot/outbound/pyproject.toml]()

### iOS Dependencies (Swift Package Manager)

iOS clients declare dependencies in Xcode project files, resolved in `Package.resolved`:

**Package declaration** ([simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:14-30]()):
```json
{
  "identity" : "pipecat-client-ios-daily",
  "kind" : "remoteSourceControl",
  "location" : "https://github.com/pipecat-ai/pipecat-client-ios-daily",
  "state" : {
    "revision" : "ea7d75a6a8b14bbbdad94d1b328af40be516f467",
    "version" : "1.1.3"
  }
}
```

Sources: [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved]()

### JavaScript Dependencies (npm)

Web clients use npm/yarn with standard `package.json`:

**Client SDK dependencies** ([code-helper/client/package.json:11-15]()):
```json
"dependencies": {
  "@pipecat-ai/client-js": "^1.5.0",
  "@pipecat-ai/daily-transport": "^1.5.0",
  "@pipecat-ai/small-webrtc-transport": "^1.8.0",
  "highlight.js": "^11.11.1"
}
```

Sources: [code-helper/client/package.json]()

## Configuration File Patterns

### Environment Variables

All examples include an `env.example` file as a template:

**Twilio outbound example** ([twilio-chatbot/outbound/env.example:1-14]()):
```bash
# Service keys
GOOGLE_API_KEY=
DEEPGRAM_API_KEY=
CARTESIA_API_KEY=

# Twilio credentials
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=

# Environment configuration
ENV=local
AGENT_NAME=twilio-chatbot-dial-out
ORGANIZATION_NAME=
LOCAL_SERVER_URL=https://your-url.ngrok.io
```

**AWS AgentCore example** ([deployment/aws-agentcore-websocket/agent/env.example:1-5]()):
```bash
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=...
DEEPGRAM_API_KEY=...
CARTESIA_API_KEY=...
```

**Environment variable categories:**

| Category | Variables | Purpose |
|----------|-----------|---------|
| AI Services | `DEEPGRAM_API_KEY`, `OPENAI_API_KEY`, `CARTESIA_API_KEY`, `GOOGLE_API_KEY` | STT, LLM, TTS services |
| Cloud Platforms | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `DAILY_API_KEY` | AWS, Daily.co authentication |
| Telephony | `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` | Twilio integration |
| Deployment | `ENV`, `AGENT_NAME`, `ORGANIZATION_NAME`, `LOCAL_SERVER_URL` | Environment-specific configuration |

Sources: [twilio-chatbot/outbound/env.example](), [deployment/aws-agentcore-websocket/agent/env.example](), [code-helper/server/.env.example]()

### Deployment Configuration

#### Pipecat Cloud Deployment

Examples deployable to Pipecat Cloud include a `pcc-deploy.toml` file:

**Configuration format** ([twilio-chatbot/outbound/pcc-deploy.toml:1-7]()):
```toml
agent_name = "twilio-chatbot-dial-out"
image = "your_username/twilio-chatbot-dial-out:0.1"
image_credentials = "your_dockerhub_image_pull_secret"
secret_set = "twilio-chatbot"

[scaling]
    min_agents = 1
```

Sources: [twilio-chatbot/outbound/pcc-deploy.toml]()

#### Docker Configuration

Docker-deployable examples include a `Dockerfile`:

**Standard Pipecat Dockerfile** ([twilio-chatbot/outbound/Dockerfile:1-16]()):
```dockerfile
FROM dailyco/pipecat-base:latest

# Enable bytecode compilation
ENV UV_COMPILE_BYTECODE=1

# Copy from the cache instead of linking since it's a mounted volume
ENV UV_LINK_MODE=copy

# Install the project's dependencies using the lockfile and settings
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev

# Copy the application code
COPY ./bot.py bot.py
```

Sources: [twilio-chatbot/outbound/Dockerfile]()

## Summary Table: Example Organization Patterns

| Example Type | Server Language | Client Platform(s) | Dependency Manager | Typical File Count |
|--------------|----------------|-------------------|-------------------|-------------------|
| Telephony-only | Python | N/A (phone) | `uv` | 5-8 files |
| Web client | Python | JavaScript | `uv` + `npm` | 10-15 files |
| iOS client | Python | Swift | `uv` + SPM | 15-20 files |
| Android client | Python | Kotlin | `uv` + Gradle | 15-20 files |
| React Native | Python | TypeScript/RN | `uv` + `yarn` | 15-20 files |
| AWS AgentCore | Python | Any | `uv` | 10+ files across 3 dirs |

Sources: Aggregate analysis of all provided file paths and configurations

---

# Page: Common Architecture Patterns

# Common Architecture Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [aws-agentcore/.gitignore](aws-agentcore/.gitignore)
- [aws-agentcore/README.md](aws-agentcore/README.md)
- [aws-agentcore/agents/.dockerignore](aws-agentcore/agents/.dockerignore)
- [aws-agentcore/agents/code_agent.py](aws-agentcore/agents/code_agent.py)
- [aws-agentcore/agents/dummy_agent.py](aws-agentcore/agents/dummy_agent.py)
- [aws-agentcore/agents/requirements.txt](aws-agentcore/agents/requirements.txt)
- [aws-agentcore/bot.py](aws-agentcore/bot.py)
- [aws-agentcore/env.example](aws-agentcore/env.example)
- [aws-agentcore/pyproject.toml](aws-agentcore/pyproject.toml)
- [p2p-webrtc/pipecat-cloud/.gitignore](p2p-webrtc/pipecat-cloud/.gitignore)
- [p2p-webrtc/pipecat-cloud/bot.py](p2p-webrtc/pipecat-cloud/bot.py)
- [p2p-webrtc/pipecat-cloud/client/README.md](p2p-webrtc/pipecat-cloud/client/README.md)
- [p2p-webrtc/pipecat-cloud/client/env.example](p2p-webrtc/pipecat-cloud/client/env.example)
- [p2p-webrtc/pipecat-cloud/client/index.html](p2p-webrtc/pipecat-cloud/client/index.html)
- [p2p-webrtc/pipecat-cloud/client/package-lock.json](p2p-webrtc/pipecat-cloud/client/package-lock.json)
- [p2p-webrtc/pipecat-cloud/client/package.json](p2p-webrtc/pipecat-cloud/client/package.json)
- [p2p-webrtc/pipecat-cloud/client/src/app.ts](p2p-webrtc/pipecat-cloud/client/src/app.ts)
- [p2p-webrtc/pipecat-cloud/client/src/style.css](p2p-webrtc/pipecat-cloud/client/src/style.css)
- [p2p-webrtc/pipecat-cloud/pyproject.toml](p2p-webrtc/pipecat-cloud/pyproject.toml)
- [simple-chatbot/client/android/gradle/libs.versions.toml](simple-chatbot/client/android/gradle/libs.versions.toml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Color.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Color.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Type.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Type.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/send.xml](simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/send.xml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/three_dots.xml](simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/three_dots.xml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/font/robotomono.ttf](simple-chatbot/client/android/simple-chatbot-client/src/main/res/font/robotomono.ttf)
- [twilio-chatbot/inbound/Dockerfile](twilio-chatbot/inbound/Dockerfile)
- [twilio-chatbot/inbound/README.md](twilio-chatbot/inbound/README.md)
- [twilio-chatbot/inbound/bot.py](twilio-chatbot/inbound/bot.py)
- [twilio-chatbot/inbound/env.example](twilio-chatbot/inbound/env.example)
- [twilio-chatbot/inbound/pcc-deploy.toml](twilio-chatbot/inbound/pcc-deploy.toml)
- [twilio-chatbot/inbound/pyproject.toml](twilio-chatbot/inbound/pyproject.toml)

</details>



This page documents the architectural patterns shared across all examples in the pipecat-examples repository. These patterns define how voice AI applications are structured, how components communicate, and how state flows through the system. For details about specific example implementations, see the individual example pages ([2](#2), [3](#3), [4](#4), [5](#5)).

## Core Pipeline Architecture

All Pipecat examples follow a consistent server-side pipeline pattern that processes audio through a series of stages. The `Pipeline` class orchestrates the flow of frames through processors in a defined order.

### Standard Pipeline Flow

```mermaid
graph LR
    TransportInput["transport.input()"]
    STT["DeepgramSTTService"]
    ContextUser["context_aggregator.user()"]
    LLM["LLM Service<br/>(OpenAILLMService,<br/>GoogleLLMService,<br/>AWSAgentCoreProcessor)"]
    TTS["TTS Service<br/>(CartesiaTTSService)"]
    TransportOutput["transport.output()"]
    ContextAssistant["context_aggregator.assistant()"]
    
    TransportInput --> STT
    STT --> ContextUser
    ContextUser --> LLM
    LLM --> TTS
    TTS --> TransportOutput
    TransportOutput --> ContextAssistant
```

**Core Pipeline Components**

| Component | Class | Purpose |
|-----------|-------|---------|
| **Pipeline** | `Pipeline` | Orchestrates frame flow through processors |
| **PipelineTask** | `PipelineTask` | Wraps pipeline with execution parameters |
| **PipelineRunner** | `PipelineRunner` | Manages task lifecycle and execution |
| **PipelineParams** | `PipelineParams` | Configuration (sample rates, metrics, interruptions) |

Sources: [p2p-webrtc/pipecat-cloud/bot.py:69-80](), [twilio-chatbot/inbound/bot.py:124-135](), [aws-agentcore/bot.py:89-101]()

### Pipeline Construction Pattern

All examples instantiate the pipeline using the same pattern:

```python
pipeline = Pipeline([
    transport.input(),           # Audio/text input from transport
    stt,                        # Speech-to-Text processor
    context_aggregator.user(),  # Aggregate user messages into context
    llm,                        # Language model processor
    tts,                        # Text-to-Speech processor
    transport.output(),         # Audio/text output to transport
    context_aggregator.assistant()  # Aggregate assistant responses
])

task = PipelineTask(
    pipeline,
    params=PipelineParams(
        allow_interruptions=True,
        enable_metrics=True,
        enable_usage_metrics=True
    )
)
```

The `PipelineParams` object configures cross-cutting concerns like audio sample rates, interruption handling, and metrics collection.

Sources: [p2p-webrtc/pipecat-cloud/bot.py:69-90](), [twilio-chatbot/inbound/bot.py:124-145]()

## Transport Layer Patterns

The transport layer abstracts communication mechanisms, allowing the same pipeline to work with different client types. All transports implement the `BaseTransport` interface and provide `input()` and `output()` processors.

### Transport Implementations

```mermaid
graph TB
    BaseTransport["BaseTransport<br/>(Abstract)"]
    
    SmallWebRTCTransport["SmallWebRTCTransport"]
    FastAPIWebsocketTransport["FastAPIWebsocketTransport"]
    DailyTransport["DailyTransport<br/>(via DailyParams)"]
    
    TransportParams["TransportParams"]
    FastAPIWebsocketParams["FastAPIWebsocketParams"]
    DailyParams["DailyParams"]
    
    BaseTransport -.implements.-> SmallWebRTCTransport
    BaseTransport -.implements.-> FastAPIWebsocketTransport
    BaseTransport -.implements.-> DailyTransport
    
    TransportParams --> SmallWebRTCTransport
    FastAPIWebsocketParams --> FastAPIWebsocketTransport
    DailyParams --> DailyTransport
```

**Transport Configuration Table**

| Transport | Use Case | Key Classes | Configuration |
|-----------|----------|-------------|---------------|
| **SmallWebRTC** | P2P WebRTC without Daily rooms | `SmallWebRTCTransport`, `SmallWebRTCConnection` | `TransportParams` with `SmallWebRTCConnection` |
| **Daily** | WebRTC via Daily.co infrastructure | Transport via `DailyParams` | `DailyParams` with room URL |
| **FastAPI WebSocket** | Twilio, custom WebSocket clients | `FastAPIWebsocketTransport` | `FastAPIWebsocketParams` with serializer |

Sources: [p2p-webrtc/pipecat-cloud/bot.py:125-133](), [twilio-chatbot/inbound/bot.py:191-200](), [aws-agentcore/bot.py:37-56]()

### Transport Parameters Pattern

All transports accept a parameters object that configures audio processing and VAD:

```python
params = TransportParams(
    audio_in_enabled=True,
    audio_out_enabled=True,
    vad_analyzer=SileroVADAnalyzer(),
    turn_analyzer=LocalSmartTurnAnalyzerV3()
)
```

Common transport parameters include:
- `audio_in_enabled` / `audio_out_enabled`: Enable/disable audio streams
- `vad_analyzer`: Voice Activity Detection (typically `SileroVADAnalyzer`)
- `turn_analyzer`: Turn-taking detection (e.g., `LocalSmartTurnAnalyzerV3`)
- `serializer`: Frame serialization (e.g., `TwilioFrameSerializer` for Twilio)

Sources: [p2p-webrtc/pipecat-cloud/bot.py:125-132](), [twilio-chatbot/inbound/bot.py:191-200](), [aws-agentcore/bot.py:40-55]()

## Event System Architecture

The event system enables bidirectional communication between clients and servers through callback-based handlers. Events flow through transports and processors.

### Server-Side Event Handlers

```mermaid
sequenceDiagram
    participant Transport
    participant Pipeline
    participant Task
    participant Application
    
    Transport->>Application: on_client_connected
    Application->>Task: queue_frames([LLMRunFrame()])
    Task->>Pipeline: Process frames
    Pipeline-->>Transport: Audio/text output
    Transport->>Application: on_client_disconnected
    Application->>Task: cancel()
```

**Standard Transport Event Handlers**

```python
@transport.event_handler("on_client_connected")
async def on_client_connected(transport, client):
    # Initialize conversation
    await task.queue_frames([LLMRunFrame()])

@transport.event_handler("on_client_disconnected")
async def on_client_disconnected(transport, client):
    # Cleanup
    await task.cancel()
```

Sources: [p2p-webrtc/pipecat-cloud/bot.py:97-106](), [twilio-chatbot/inbound/bot.py:147-157](), [aws-agentcore/bot.py:112-121]()

### Client-Side Event Callbacks

Client SDKs provide callback-based event handling through a unified interface across platforms.

**Web/TypeScript Client Callbacks**

```mermaid
graph LR
    PipecatClient["PipecatClient"]
    
    Callbacks["PipecatClientOptions.callbacks"]
    
    onTransportStateChanged["onTransportStateChanged"]
    onConnected["onConnected"]
    onBotReady["onBotReady"]
    onUserTranscript["onUserTranscript"]
    onBotTranscript["onBotTranscript"]
    onBotStartedSpeaking["onBotStartedSpeaking"]
    onBotStoppedSpeaking["onBotStoppedSpeaking"]
    onDisconnected["onDisconnected"]
    
    PipecatClient --> Callbacks
    Callbacks --> onTransportStateChanged
    Callbacks --> onConnected
    Callbacks --> onBotReady
    Callbacks --> onUserTranscript
    Callbacks --> onBotTranscript
    Callbacks --> onBotStartedSpeaking
    Callbacks --> onBotStoppedSpeaking
    Callbacks --> onDisconnected
```

Sources: [p2p-webrtc/pipecat-cloud/client/src/app.ts:45-89]()

**Android/Kotlin Client Callbacks**

In Android clients, callbacks are defined by extending `PipecatEventCallbacks`:

```kotlin
val callbacks = object : PipecatEventCallbacks() {
    override fun onTransportStateChanged(state: TransportState) { }
    override fun onBotReady(data: BotReadyData) { }
    override fun onUserTranscript(data: Transcript) { }
    override fun onBotTranscript(text: String) { }
    override fun onBotStartedSpeaking() { }
    override fun onBotStoppedSpeaking() { }
    override fun onDisconnected() { }
}
```

Sources: [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:78-188]()

## Context Management and State Flow

Context aggregation manages conversation history and ensures the LLM has access to previous messages. The `LLMContext` object stores messages, and `LLMContextAggregatorPair` provides processors to update it.

### Context Aggregator Pattern

```mermaid
graph TB
    UserMessage["User Message<br/>(from STT)"]
    ContextUser["context_aggregator.user()"]
    LLMContext["LLMContext<br/>(messages list)"]
    LLM["LLM Service"]
    ContextAssistant["context_aggregator.assistant()"]
    AssistantMessage["Assistant Message<br/>(from LLM)"]
    
    UserMessage --> ContextUser
    ContextUser --> LLMContext
    LLMContext --> LLM
    LLM --> AssistantMessage
    AssistantMessage --> ContextAssistant
    ContextAssistant --> LLMContext
```

**Context Initialization Pattern**

```python
messages = [
    {
        "role": "system",
        "content": "You are a helpful assistant..."
    }
]

context = LLMContext(messages)
context_aggregator = LLMContextAggregatorPair(context)
```

The `context_aggregator.user()` processor captures user transcripts and appends them to the context, while `context_aggregator.assistant()` captures LLM responses.

Sources: [p2p-webrtc/pipecat-cloud/bot.py:48-62](), [twilio-chatbot/inbound/bot.py:110-118](), [aws-agentcore/bot.py:82-87]()

### Client-Side State Management

Client applications maintain UI state derived from server events. Android clients use Compose state observables, while web clients use direct DOM manipulation or framework state.

**Android State Pattern**

```kotlin
class VoiceClientManager {
    val state = mutableStateOf<TransportState?>(null)
    val botReady = mutableStateOf(false)
    val botIsTalking = mutableStateOf(false)
    val userIsTalking = mutableStateOf(false)
    val botAudioLevel = mutableFloatStateOf(0f)
    val userAudioLevel = mutableFloatStateOf(0f)
    val chatHistory = SnapshotStateList<ChatHistoryElement>()
}
```

These observables automatically trigger UI recomposition when updated by event callbacks.

Sources: [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:33-55]()

## Service Integration Patterns

Services (STT, LLM, TTS) are instantiated with API keys and inserted into the pipeline. All services follow a consistent instantiation pattern.

### Service Configuration

```mermaid
graph LR
    EnvVars["Environment Variables"]
    
    DeepgramSTT["DeepgramSTTService<br/>(DEEPGRAM_API_KEY)"]
    OpenAILLM["OpenAILLMService<br/>(OPENAI_API_KEY)"]
    GoogleLLM["GoogleLLMService<br/>(GOOGLE_API_KEY)"]
    CartesiaTTS["CartesiaTTSService<br/>(CARTESIA_API_KEY)"]
    AWSAgent["AWSAgentCoreProcessor<br/>(AWS_AGENT_ARN)"]
    
    EnvVars --> DeepgramSTT
    EnvVars --> OpenAILLM
    EnvVars --> GoogleLLM
    EnvVars --> CartesiaTTS
    EnvVars --> AWSAgent
```

**Standard Service Instantiation**

```python
stt = DeepgramSTTService(api_key=os.getenv("DEEPGRAM_API_KEY"))

llm = OpenAILLMService(
    api_key=os.getenv("OPENAI_API_KEY"),
    model="gpt-4o"
)

tts = CartesiaTTSService(
    api_key=os.getenv("CARTESIA_API_KEY"),
    voice_id="71a7ad14-091c-4e8e-a314-022ece01c121"
)
```

Services are configured via environment variables and support provider-specific options (model IDs, voice IDs, etc.).

Sources: [p2p-webrtc/pipecat-cloud/bot.py:41-46](), [twilio-chatbot/inbound/bot.py:100-108](), [aws-agentcore/bot.py:62-67]()

### Configuration Sources by Deployment Type

| Deployment | Configuration Source | Access Pattern |
|------------|---------------------|----------------|
| **Local Development** | `.env` file | `load_dotenv()`, `os.getenv()` |
| **Pipecat Cloud** | Secret sets in `pcc-deploy.toml` | `os.getenv()` (injected by platform) |
| **AWS AgentCore** | AWS Secrets Manager or environment | `os.getenv()` (configured during `agentcore launch`) |

Sources: [p2p-webrtc/pipecat-cloud/bot.py:27](), [twilio-chatbot/inbound/bot.py:37](), [aws-agentcore/bot.py:31]()

## Client Initialization Patterns

Client SDKs follow a consistent initialization pattern across platforms, using transport-specific implementations with common callback interfaces.

### Web Client Initialization

```mermaid
graph TB
    PipecatClientOptions["PipecatClientOptions"]
    Transport["SmallWebRTCTransport<br/>or WebSocket"]
    Callbacks["callbacks: {...}"]
    
    PipecatClient["PipecatClient"]
    
    StartBotAndConnect["startBotAndConnect()"]
    APIRequest["APIRequest<br/>(endpoint, requestData)"]
    
    PipecatClientOptions --> Transport
    PipecatClientOptions --> Callbacks
    PipecatClientOptions --> PipecatClient
    PipecatClient --> StartBotAndConnect
    APIRequest --> StartBotAndConnect
```

**Web Client Pattern**

```typescript
const opts: PipecatClientOptions = {
    transport: new SmallWebRTCTransport(),
    enableMic: true,
    enableCam: true,
    callbacks: {
        onTransportStateChanged: (state) => { },
        onConnected: () => { },
        onBotReady: () => { },
        // ... additional callbacks
    }
};

const client = new PipecatClient(opts);

await client.startBotAndConnect({
    endpoint: startUrl,
    headers: headers,
    requestData: { /* config */ }
});
```

Sources: [p2p-webrtc/pipecat-cloud/client/src/app.ts:40-96](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:158-178]()

### Android Client Initialization

```kotlin
val options = PipecatClientOptions(callbacks = callbacks)
val client = PipecatClient(DailyTransport(context), options)

client.startBotAndConnect(
    APIRequest(
        endpoint = url,
        requestData = Value.Object()
    )
)
```

Sources: [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:190-205]()

## Bot Entry Point Pattern

All server-side examples implement a standard entry point compatible with Pipecat's runner system. The `bot()` function receives `RunnerArguments` and creates the appropriate transport.

### Standard Bot Entry Point

```python
async def bot(runner_args: RunnerArguments):
    """Main bot entry point compatible with Pipecat Cloud."""
    # Parse connection details from runner_args
    transport = await create_transport(runner_args, transport_params)
    
    # Run the bot
    await run_bot(transport, runner_args)

if __name__ == "__main__":
    from pipecat.runner.run import main
    main()
```

The `RunnerArguments` object provides:
- `handle_sigint`: Whether to handle keyboard interrupts
- `body`: Custom request data from client
- `websocket`: WebSocket connection (for telephony/WebSocket transports)
- `webrtc_connection`: WebRTC connection (for SmallWebRTC transport)

Sources: [p2p-webrtc/pipecat-cloud/bot.py:113-149](), [twilio-chatbot/inbound/bot.py:172-209](), [aws-agentcore/bot.py:128-137]()

### Transport Creation Utilities

The `create_transport()` utility function (used in some examples) or custom logic selects the appropriate transport based on command-line arguments or runner configuration.

```python
transport_params = {
    "daily": lambda: DailyParams(...),
    "twilio": lambda: FastAPIWebsocketParams(...),
    "webrtc": lambda: TransportParams(...)
}

transport = await create_transport(runner_args, transport_params)
```

Sources: [aws-agentcore/bot.py:37-56](), [aws-agentcore/bot.py:128-131]()

## Frame-Based Communication

Pipecat uses frames as the atomic unit of communication within pipelines. Frames flow between processors and carry different types of data.

### Common Frame Types

| Frame Type | Purpose | Example Usage |
|------------|---------|---------------|
| `LLMRunFrame` | Trigger LLM execution | `await task.queue_frames([LLMRunFrame()])` |
| `AudioRawFrame` | Raw audio data | Internal audio processing |
| `TranscriptionFrame` | Text transcripts | STT → LLM flow |
| `TextFrame` | LLM-generated text | LLM → TTS flow |
| `MetricsFrame` | Usage metrics | Pipeline metrics |

Frames are queued explicitly (e.g., to start a conversation) or generated implicitly by processors:

```python
@transport.event_handler("on_client_connected")
async def on_client_connected(transport, client):
    # Queue an LLMRunFrame to kick off the conversation
    await task.queue_frames([LLMRunFrame()])
```

Sources: [p2p-webrtc/pipecat-cloud/bot.py:100-101](), [twilio-chatbot/inbound/bot.py:152-153](), [aws-agentcore/bot.py:116]()

---

# Page: Simple Chatbot Example

# Simple Chatbot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [simple-chatbot/client/android/gradle/libs.versions.toml](simple-chatbot/client/android/gradle/libs.versions.toml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Color.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Color.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Type.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Type.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/send.xml](simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/send.xml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/three_dots.xml](simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/three_dots.xml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/font/robotomono.ttf](simple-chatbot/client/android/simple-chatbot-client/src/main/res/font/robotomono.ttf)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift](simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift)
- [simple-chatbot/client/react-native/app.json](simple-chatbot/client/react-native/app.json)
- [simple-chatbot/client/react-native/env.example](simple-chatbot/client/react-native/env.example)
- [simple-chatbot/client/react-native/package.json](simple-chatbot/client/react-native/package.json)
- [simple-chatbot/client/react-native/src/components/MicrophoneView.tsx](simple-chatbot/client/react-native/src/components/MicrophoneView.tsx)
- [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx](simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx)
- [simple-chatbot/client/react-native/src/settings/SettingsManager.ts](simple-chatbot/client/react-native/src/settings/SettingsManager.ts)
- [simple-chatbot/client/react-native/src/theme/Colors.ts](simple-chatbot/client/react-native/src/theme/Colors.ts)
- [simple-chatbot/client/react-native/src/views/MeetingView.tsx](simple-chatbot/client/react-native/src/views/MeetingView.tsx)
- [simple-chatbot/client/react-native/yarn.lock](simple-chatbot/client/react-native/yarn.lock)

</details>



## Purpose and Scope

This document covers the Simple Chatbot example, which demonstrates a complete client-server architecture for building conversational AI applications using the Pipecat framework. The example showcases multiple AI backend integrations and various client implementation patterns across web, mobile, and desktop platforms.

For information about advanced multi-step reasoning capabilities, see [AWS Strands Integration](#2.2). For development tools and testing approaches, see [Testing and Debugging](#3.2).

## Architecture Overview

The Simple Chatbot implements a server-client architecture where Python-based bot servers handle AI processing, while multiple client types provide user interfaces across different platforms and frameworks.

### System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        DailyPrebuilt["Daily Prebuilt<br/>Quick Demo"]
        JavaScript["JavaScript Client<br/>Vanilla JS + Pipecat SDK"]
        React["React Client<br/>React + Pipecat React SDK"]
        ReactNative["React Native Client<br/>RN + Pipecat RN SDK"]
        Android["Android Client<br/>Kotlin + Pipecat Android SDK"]
        iOS["iOS Client<br/>Swift + Pipecat iOS SDK"]
    end
    
    subgraph "Transport Layer"
        DailyTransport["Daily.co WebRTC<br/>Real-time Audio/Video"]
        WebRTCStreams["WebRTC Media Streams<br/>Bidirectional Audio"]
    end
    
    subgraph "Bot Server Layer"
        OpenAIBot["bot-openai.py<br/>GPT-4o Integration"]
        GeminiBot["bot-gemini.py<br/>Gemini Multimodal Live"]
        
        subgraph "Core Components"
            DailyTransportServer["DailyTransport<br/>Server-side WebRTC"]
            STTProcessor["Speech-to-Text<br/>DeepgramSTTService"]
            LLMProcessor["LLM Integration<br/>OpenAILLMService"]
            TTSProcessor["Text-to-Speech<br/>ElevenLabsTTSService"]
            AnimationProcessor["TalkingAnimation<br/>Visual Feedback"]
        end
    end
    
    subgraph "External Services"
        DailyAPI["Daily.co API<br/>Room Management"]
        OpenAIAPI["OpenAI API<br/>GPT-4o + Whisper"]
        GeminiAPI["Google Gemini API<br/>Multimodal Live"]
        ElevenLabsAPI["ElevenLabs API<br/>Voice Synthesis"]
        DeepgramAPI["Deepgram API<br/>Speech Recognition"]
    end
    
    DailyPrebuilt --> DailyTransport
    JavaScript --> DailyTransport
    React --> DailyTransport
    ReactNative --> DailyTransport
    Android --> DailyTransport
    iOS --> DailyTransport
    
    DailyTransport --> WebRTCStreams
    WebRTCStreams --> DailyTransportServer
    
    DailyTransportServer --> OpenAIBot
    DailyTransportServer --> GeminiBot
    
    OpenAIBot --> STTProcessor
    OpenAIBot --> LLMProcessor
    OpenAIBot --> TTSProcessor
    OpenAIBot --> AnimationProcessor
    
    GeminiBot --> GeminiAPI
    
    STTProcessor --> DeepgramAPI
    LLMProcessor --> OpenAIAPI
    TTSProcessor --> ElevenLabsAPI
    
    OpenAIBot --> DailyAPI
    GeminiBot --> DailyAPI
```

**Sources:** [simple-chatbot/README.md:1-96](), [simple-chatbot/server/README.md:1-79]()

## Server Implementation Architecture

The server layer implements two distinct bot architectures, each optimized for different AI backend capabilities and use cases.

### Bot Server Code Architecture

```mermaid
graph TB
    subgraph "bot-openai.py Implementation"
        OpenAIMain["main()<br/>Entry point + arg parsing"]
        OpenAIBotFactory["BotFactory()<br/>Pipeline construction"]
        
        subgraph "OpenAI Pipeline Components"
            DailyTransportComp["DailyTransport<br/>transport = DailyTransport()"]
            DeepgramSTT["DeepgramSTTService<br/>stt = DeepgramSTTService()"]
            OpenAIContext["OpenAILLMContext<br/>context = OpenAILLMContext()"]
            OpenAILLM["OpenAILLMService<br/>llm = OpenAILLMService()"]
            ElevenLabsTTS["ElevenLabsTTSService<br/>tts = ElevenLabsTTSService()"]
            TalkingAnim["TalkingAnimation<br/>animation = TalkingAnimation()"]
        end
        
        OpenAIPipeline["Pipeline Assembly<br/>transport.input() → stt → context → llm → tts → animation → transport.output()"]
    end
    
    subgraph "bot-gemini.py Implementation"
        GeminiMain["main()<br/>Entry point + arg parsing"]
        GeminiBotFactory["BotFactory()<br/>Simplified pipeline"]
        
        subgraph "Gemini Pipeline Components"
            GeminiDailyTransport["DailyTransport<br/>transport = DailyTransport()"]
            GeminiLive["GeminiMultimodalLiveLLMService<br/>llm = GeminiMultimodalLiveLLMService()"]
            GeminiAnim["TalkingAnimation<br/>animation = TalkingAnimation()"]
        end
        
        GeminiPipeline["Simplified Pipeline<br/>transport.input() → llm → animation → transport.output()"]
    end
    
    subgraph "Shared Infrastructure"
        AssetsModule["assets.py<br/>Animation sprites + config"]
        EnvConfig[".env Configuration<br/>API keys + settings"]
        RequirementsTxt["requirements.txt<br/>Dependencies"]
    end
    
    OpenAIMain --> OpenAIBotFactory
    OpenAIBotFactory --> DailyTransportComp
    OpenAIBotFactory --> DeepgramSTT
    OpenAIBotFactory --> OpenAIContext
    OpenAIBotFactory --> OpenAILLM
    OpenAIBotFactory --> ElevenLabsTTS
    OpenAIBotFactory --> TalkingAnim
    OpenAIBotFactory --> OpenAIPipeline
    
    GeminiMain --> GeminiBotFactory
    GeminiBotFactory --> GeminiDailyTransport
    GeminiBotFactory --> GeminiLive
    GeminiBotFactory --> GeminiAnim
    GeminiBotFactory --> GeminiPipeline
    
    OpenAIBotFactory -.-> AssetsModule
    GeminiBotFactory -.-> AssetsModule
    OpenAIMain -.-> EnvConfig
    GeminiMain -.-> EnvConfig
```

**Sources:** [simple-chatbot/server/bot-openai.py](), [simple-chatbot/server/bot-gemini.py](), [simple-chatbot/server/assets.py](), [simple-chatbot/server/requirements.txt]()

### Key Server Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **DailyTransport** | WebRTC transport layer | Manages room creation and media streaming |
| **DeepgramSTTService** | Speech-to-text processing | Converts audio to text (OpenAI bot only) |
| **OpenAILLMContext** | Conversation context | Manages chat history and system prompts |
| **OpenAILLMService** | Language model processing | GPT-4o integration for responses |
| **GeminiMultimodalLiveLLMService** | Multimodal AI processing | Direct Gemini Live API integration |
| **ElevenLabsTTSService** | Text-to-speech synthesis | Converts responses to audio |
| **TalkingAnimation** | Visual feedback | Sprite-based talking animations |

The OpenAI implementation follows a traditional pipeline architecture with separate STT, LLM, and TTS services, while the Gemini implementation uses an integrated multimodal approach that handles audio input and output natively.

**Sources:** [simple-chatbot/server/README.md:7-22]()

## Client Implementation Matrix

The Simple Chatbot supports six different client implementations, each targeting specific platforms and development approaches.

### Client Architecture Overview

```mermaid
graph LR
    subgraph "Web Clients"
        DailyPrebuiltClient["Daily Prebuilt<br/>client/prebuilt/<br/>Direct room connection"]
        JavaScriptClient["JavaScript Client<br/>client/javascript/<br/>Pipecat JS SDK"]
        ReactClient["React Client<br/>client/react/<br/>Pipecat React SDK"]
    end
    
    subgraph "Mobile Clients"
        ReactNativeClient["React Native<br/>client/react-native/<br/>Pipecat RN SDK"]
        AndroidClient["Android Client<br/>client/android/<br/>Pipecat Android SDK"]
        iOSClient["iOS Client<br/>client/ios/<br/>Pipecat iOS SDK"]
    end
    
    subgraph "Common Integration Pattern"
        PipecatSDK["Pipecat Client SDKs<br/>WebRTC + UI Components"]
        DailyWebRTC["Daily.co WebRTC<br/>Transport Layer"]
        BotServer["Bot Server<br/>Python Pipecat Pipeline"]
    end
    
    JavaScriptClient --> PipecatSDK
    ReactClient --> PipecatSDK
    ReactNativeClient --> PipecatSDK
    AndroidClient --> PipecatSDK
    iOSClient --> PipecatSDK
    
    PipecatSDK --> DailyWebRTC
    DailyPrebuiltClient --> DailyWebRTC
    DailyWebRTC --> BotServer
```

**Sources:** [simple-chatbot/README.md:18-48](), [simple-chatbot/README.md:80-96]()

### Client Implementation Details

| Client Type | Framework | Key Features | Use Case |
|-------------|-----------|--------------|----------|
| **Daily Prebuilt** | None | Direct Daily room connection | Quick testing and demos |
| **JavaScript** | Vanilla JS + Pipecat JS SDK | Basic implementation | Learning fundamentals |
| **React** | React + Pipecat React SDK | Component-based UI | Web applications |
| **React Native** | RN + Pipecat RN SDK | Cross-platform mobile | Mobile apps |
| **Android** | Kotlin + Pipecat Android SDK | Native Android | Android applications |
| **iOS** | Swift + Pipecat iOS SDK | Native iOS | iOS applications |

Each client implementation demonstrates the same core pattern:
1. Initialize Pipecat client SDK
2. Connect to Daily.co room
3. Handle audio/video streams
4. Manage UI state and user interactions

**Sources:** [simple-chatbot/README.md:58-63]()

## Configuration and Setup

### Environment Configuration

The server requires specific environment variables for API integration and service configuration.

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `DAILY_API_KEY` | Daily.co room management | Both bots |
| `OPENAI_API_KEY` | GPT-4o and Whisper access | OpenAI bot |
| `GOOGLE_API_KEY` | Gemini API access | Gemini bot |
| `ELEVENLABS_API_KEY` | Voice synthesis | OpenAI bot |
| `DAILY_API_URL` | Custom Daily API endpoint | Optional |
| `DAILY_SAMPLE_ROOM_URL` | Fixed room for development | Optional |

**Sources:** [simple-chatbot/server/README.md:35-45]()

### Deployment Flow

```mermaid
graph TD
    subgraph "Development Setup"
        EnvExample["env.example<br/>Template configuration"]
        EnvFile[".env<br/>Local API keys"]
        VirtualEnv["Python Virtual Environment<br/>python -m venv .venv"]
        Dependencies["Install Dependencies<br/>pip install -r requirements.txt"]
    end
    
    subgraph "Server Startup"
        BotSelection["Select Bot Implementation<br/>bot-openai.py or bot-gemini.py"]
        TransportArg["Specify Transport<br/>--transport daily"]
        ServerStart["Server Running<br/>Listening for connections"]
    end
    
    subgraph "Client Connection"
        ClientSetup["Client Setup<br/>Platform-specific configuration"]
        ClientStart["Client Application<br/>Connect to bot server"]
        ActiveSession["Active Chat Session<br/>Real-time conversation"]
    end
    
    EnvExample --> EnvFile
    EnvFile --> VirtualEnv
    VirtualEnv --> Dependencies
    Dependencies --> BotSelection
    BotSelection --> TransportArg
    TransportArg --> ServerStart
    ServerStart --> ClientSetup
    ClientSetup --> ClientStart
    ClientStart --> ActiveSession
```

**Sources:** [simple-chatbot/server/README.md:24-65]()

### System Requirements

- **Python 3.10+** for server implementation
- **Node.js 16+** for JavaScript and React clients
- **Modern browser with WebRTC support** for web clients
- **Platform-specific development tools** for mobile clients
- **Valid API keys** for all integrated services

The server must be running before any client connections can be established, as clients connect directly to the bot server through Daily.co's WebRTC infrastructure.

**Sources:** [simple-chatbot/README.md:68-76]()

---

# Page: iOS Client

# iOS Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift](simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift)

</details>



## Purpose and Scope

This document describes the iOS client implementation for the Simple Chatbot example. The iOS client is built using Swift and SwiftUI, demonstrating voice-based AI conversation capabilities on iOS devices using the `PipecatClientIOSDaily` framework for WebRTC transport via Daily.co.

The iOS client connects to the backend server (documented in [2.4](#2.4)) to establish voice conversations with an AI bot. For Android implementation details, see [2.2](#2.2). For React Native implementation, see [2.3](#2.3).

## Architecture Overview

The iOS client follows an MVVM (Model-View-ViewModel) architecture pattern, with `CallContainerModel` serving as the central ViewModel that manages the `PipecatClient` instance and bridges between the UI layer and the Pipecat SDK.

```mermaid
graph TB
    subgraph "View Layer"
        SimpleChatbotApp["SimpleChatbotApp.swift<br/>@main App Entry"]
        PreJoinView["PreJoinView<br/>Connection Setup"]
        MeetingView["MeetingView<br/>Active Call UI"]
        SettingsView["SettingsView<br/>Configuration"]
        
        subgraph "UI Components"
            WaveformView["WaveformView<br/>Audio Visualization"]
            MicrophoneView["MicrophoneView<br/>Mic Toggle Button"]
            ToastModifier["ToastModifier<br/>Error Display"]
        end
    end
    
    subgraph "ViewModel Layer"
        CallContainerModel["CallContainerModel<br/>@ObservableObject<br/>PipecatClientDelegate"]
        MockCallContainerModel["MockCallContainerModel<br/>Preview Support"]
    end
    
    subgraph "Model/Settings Layer"
        SettingsManager["SettingsManager<br/>UserDefaults Persistence"]
        SettingsPreference["SettingsPreference<br/>Data Model"]
    end
    
    subgraph "SDK Layer"
        PipecatClient["PipecatClient<br/>from PipecatClientIOSDaily"]
        DailyTransport["DailyTransport<br/>WebRTC Implementation"]
    end
    
    SimpleChatbotApp --> PreJoinView
    PreJoinView --> MeetingView
    MeetingView --> SettingsView
    
    MeetingView --> WaveformView
    MeetingView --> MicrophoneView
    MeetingView --> ToastModifier
    
    PreJoinView --> CallContainerModel
    MeetingView --> CallContainerModel
    SettingsView --> CallContainerModel
    
    CallContainerModel --> SettingsManager
    SettingsManager --> SettingsPreference
    
    CallContainerModel --> PipecatClient
    PipecatClient --> DailyTransport
    
    MockCallContainerModel -.preview only.-> PreJoinView
    MockCallContainerModel -.preview only.-> MeetingView
```

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:133-219]()
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:1-238]()

## Project Structure

The Xcode project is organized into distinct functional groups:

| Group | Contents | Purpose |
|-------|----------|---------|
| `model/` | `CallContainerModel.swift`<br/>`MockCallContainerModel.swift` | State management and business logic |
| `views/` | `PreJoinView.swift`<br/>`MeetingView.swift` | Main screen implementations |
| `views/components/` | `WaveformView.swift`<br/>`MicrophoneView.swift`<br/>`ToastModifier.swift` | Reusable UI components |
| `views/settings/` | `SettingsView.swift`<br/>`SettingsPreference.swift`<br/>`SettingsManager.swift` | Settings functionality |
| `views/extensions/` | `CustomColors.swift` | SwiftUI color extensions |

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:112-219]()

## Dependency Management

The project uses Swift Package Manager (SPM) to manage dependencies. The primary dependency is `PipecatClientIOSDaily`, which provides the complete client SDK for Pipecat with Daily transport.

```mermaid
graph LR
    SimpleChatbot["SimpleChatbot.app"]
    
    subgraph "Direct Dependencies"
        PCDaily["PipecatClientIOSDaily<br/>v1.1.3"]
    end
    
    subgraph "Transitive Dependencies"
        PCiOS["pipecat-client-ios<br/>v1.1.3"]
        DailyiOS["daily-client-ios<br/>v0.35.0"]
    end
    
    SimpleChatbot --> PCDaily
    PCDaily --> PCiOS
    PCDaily --> DailyiOS
```

### Package Resolution

The resolved package versions are locked in `Package.resolved`:

| Package | Repository | Version |
|---------|-----------|---------|
| `pipecat-client-ios-daily` | `github.com/pipecat-ai/pipecat-client-ios-daily` | 1.1.3 |
| `pipecat-client-ios` | `github.com/pipecat-ai/pipecat-client-ios.git` | 1.1.3 |
| `daily-client-ios` | `github.com/daily-co/daily-client-ios.git` | 0.35.0 |

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:1-34]()
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:708-757]()

## CallContainerModel: Core State Management

`CallContainerModel` is the central component that manages the Pipecat client lifecycle, connection state, and event handling. It conforms to `ObservableObject` for SwiftUI reactive updates and implements `PipecatClientDelegate` to receive SDK events.

```mermaid
graph TB
    subgraph "CallContainerModel State"
        Published["@Published Properties"]
        
        voiceClientStatus["voiceClientStatus: String<br/>TransportState description"]
        isInCall["isInCall: Bool<br/>Connection status"]
        isBotReady["isBotReady: Bool<br/>Bot initialization status"]
        isMicEnabled["isMicEnabled: Bool<br/>Microphone state"]
        timerCount["timerCount: Int<br/>Call duration"]
        toastMessage["toastMessage: String?<br/>Error display"]
        showToast["showToast: Bool<br/>Toast visibility"]
        remoteAudioLevel["remoteAudioLevel: Float<br/>Bot audio level"]
        localAudioLevel["localAudioLevel: Float<br/>User audio level"]
        selectedMic["selectedMic: MediaDeviceId?<br/>Active microphone"]
        availableMics["availableMics: [MediaDeviceInfo]<br/>Available devices"]
    end
    
    subgraph "Core Instance"
        pipecatClient["pipecatClientIOS: PipecatClient?<br/>SDK instance"]
    end
    
    subgraph "Private State"
        meetingTimer["meetingTimer: Timer?<br/>Duration tracking"]
    end
    
    Published --> voiceClientStatus
    Published --> isInCall
    Published --> isBotReady
    Published --> isMicEnabled
    Published --> timerCount
    Published --> toastMessage
    Published --> showToast
    Published --> remoteAudioLevel
    Published --> localAudioLevel
    Published --> selectedMic
    Published --> availableMics
```

### Key Methods

**Connection Management:**

- `connect(backendURL: String)` [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:42-76](): Initializes `PipecatClient` with `DailyTransport`, configures options from `SettingsManager`, and calls `startBotAndConnect()` with a start endpoint
- `disconnect()` [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:78-83](): Asynchronously disconnects and releases the client instance

**Audio Device Management:**

- `selectMic(_ mic: MediaDeviceId)` [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:130-134](): Updates the active microphone and persists selection to settings
- `toggleMicInput()` [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:95-105](): Enables or disables microphone input

**UI Feedback:**

- `showError(message: String)` [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:85-93](): Displays error toast for 5 seconds
- `startTimer()` / `stopTimer()` [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:107-121](): Manage call duration tracking

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:6-135]()

## PipecatClient Integration and Event Flow

The iOS client integrates with `PipecatClient` through a delegate pattern. The connection flow and event handling demonstrate the complete lifecycle of a voice conversation session.

```mermaid
sequenceDiagram
    participant UI as PreJoinView/MeetingView
    participant CCM as CallContainerModel
    participant PC as PipecatClient
    participant Backend as Backend /start Endpoint
    participant Daily as Daily.co Room
    
    Note over UI,Daily: Connection Phase
    UI->>CCM: connect(backendURL)
    CCM->>CCM: Load SettingsManager settings
    CCM->>PC: init(options: PipecatClientOptions)
    CCM->>PC: pipecatClientIOS.delegate = self
    CCM->>PC: startBotAndConnect(startBotParams)
    PC->>Backend: POST /start
    Backend-->>PC: DailyTransportConnectionParams
    PC->>Daily: Join room with credentials
    PC->>CCM: onTransportStateChanged(.connecting)
    CCM->>UI: voiceClientStatus = "connecting"
    PC->>CCM: onTransportStateChanged(.connected)
    PC->>CCM: onConnected()
    CCM->>CCM: isMicEnabled = isMicEnabled
    CCM->>PC: getAllMics()
    PC-->>CCM: [MediaDeviceInfo]
    CCM->>UI: availableMics updated
    PC->>CCM: onBotReady(botReadyData)
    CCM->>CCM: startTimer()
    CCM->>UI: isBotReady = true
    
    Note over UI,Daily: Conversation Phase
    UI->>CCM: User speaks
    PC->>CCM: onLocalAudioLevel(level)
    CCM->>UI: localAudioLevel updated
    PC->>CCM: onUserTranscript(data)
    Note over CCM: if data.final == true
    CCM->>CCM: handleEvent("onUserTranscript")
    PC->>CCM: onBotTranscript(data)
    CCM->>CCM: handleEvent("onBotTranscript")
    PC->>CCM: onRemoteAudioLevel(level)
    CCM->>UI: remoteAudioLevel updated
    
    Note over UI,Daily: Microphone Management
    UI->>CCM: toggleMicInput()
    CCM->>PC: enableMic(enable: !isMicEnabled)
    PC-->>CCM: Result<Void, Error>
    CCM->>UI: isMicEnabled updated
    
    Note over UI,Daily: Device Selection
    UI->>CCM: selectMic(micId)
    CCM->>CCM: Save to SettingsManager
    CCM->>PC: updateMic(micId)
    PC->>CCM: onMicUpdated(mic)
    CCM->>UI: selectedMic updated
    
    Note over UI,Daily: Error Handling
    PC->>CCM: onError(message)
    CCM->>CCM: showError(message.data)
    CCM->>UI: toastMessage, showToast
    
    Note over UI,Daily: Disconnection Phase
    UI->>CCM: disconnect()
    CCM->>PC: disconnect()
    CCM->>PC: release()
    PC->>CCM: onDisconnected()
    CCM->>CCM: stopTimer()
    CCM->>UI: isBotReady = false
```

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:42-83]()
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:137-237]()

## PipecatClientDelegate Implementation

`CallContainerModel` implements the `PipecatClientDelegate` protocol to receive events from the SDK. Each delegate method updates the published state properties and triggers UI updates.

### Transport State Events

```swift
func onTransportStateChanged(state: TransportState)
```
[simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:146-152]()

Updates `voiceClientStatus` with the state description and sets `isInCall` to true for connecting, connected, ready, or authenticating states.

### Bot Lifecycle Events

```swift
func onBotReady(botReadyData: BotReadyData)
func onConnected()
func onDisconnected()
```
[simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:154-173]()

- `onBotReady`: Sets `isBotReady = true` and starts the call duration timer
- `onConnected`: Synchronizes `isMicEnabled` state with the client
- `onDisconnected`: Stops the timer and resets `isBotReady`

### Audio Level Events

```swift
func onRemoteAudioLevel(level: Float, participant: Participant)
func onLocalAudioLevel(level: Float)
```
[simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:175-185]()

Updates `remoteAudioLevel` and `localAudioLevel` respectively for UI visualization.

### Transcript Events

```swift
func onUserTranscript(data: Transcript)
func onBotTranscript(data: BotLLMText)
```
[simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:187-199]()

Logs transcript data to console. User transcripts are only logged when `data.final == true`.

### Device Management Events

```swift
func onAvailableMicsUpdated(mics: [MediaDeviceInfo])
func onMicUpdated(mic: MediaDeviceInfo?)
```
[simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:220-230]()

Updates `availableMics` list and `selectedMic` when device configuration changes.

### Error Handling

```swift
func onError(message: RTVIMessageInbound)
```
[simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:201-206]()

Displays error messages via the toast notification system.

### Media Track Events

```swift
func onTrackStarted(track: MediaStreamTrack, participant: Participant?)
func onTrackStopped(track: MediaStreamTrack, participant: Participant?)
```
[simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:208-218]()

Logs track lifecycle events for debugging purposes.

### Metrics Events

```swift
func onMetrics(data: PipecatMetrics)
```
[simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:232-236]()

Receives performance metrics from the SDK.

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:137-237]()

## Settings Management

The iOS client implements persistent settings using `UserDefaults` through a dedicated settings subsystem.

```mermaid
graph TB
    subgraph "Settings Architecture"
        SettingsPreference["SettingsPreference<br/>Codable Struct"]
        SettingsManager["SettingsManager<br/>Static Methods"]
        UserDefaults["UserDefaults.standard"]
    end
    
    subgraph "SettingsPreference Properties"
        backendURL["backendURL: String<br/>Server endpoint"]
        enableMic["enableMic: Bool<br/>Default mic state"]
        selectedMic["selectedMic: String?<br/>Persisted device ID"]
    end
    
    CallContainerModel --> SettingsManager
    SettingsManager --> UserDefaults
    SettingsManager --> SettingsPreference
    
    SettingsPreference --> backendURL
    SettingsPreference --> enableMic
    SettingsPreference --> selectedMic
    
    SettingsView --> SettingsManager
```

### SettingsPreference Structure

The `SettingsPreference` struct (defined in [simple-chatbot/client/ios/SimpleChatbot/views/settings/SettingsPreference.swift]()) is a `Codable` data model containing:

- `backendURL`: The backend server URL (defaults to production or local URL)
- `enableMic`: Whether microphone should be enabled on connection (defaults to `true`)
- `selectedMic`: The persisted microphone device ID for automatic selection

### SettingsManager Operations

`SettingsManager` (defined in [simple-chatbot/client/ios/SimpleChatbot/views/settings/SettingsManager.swift]()) provides static methods for settings persistence:

- `getSettings() -> SettingsPreference`: Loads settings from UserDefaults with fallback to defaults
- `updateSettings(settings: SettingsPreference)`: Encodes and saves settings to UserDefaults

### Settings Integration Points

Settings are accessed at multiple points in the application lifecycle:

1. **Connection Initialization** [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:50-71](): Loads settings to configure `PipecatClientOptions` and apply microphone preferences
2. **Credential Persistence** [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:123-128](): Saves `backendURL` after successful connection
3. **Device Selection** [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:27-34](): Persists selected microphone ID via `didSet` observer
4. **Settings UI** [simple-chatbot/client/ios/SimpleChatbot/views/settings/SettingsView.swift](): Provides user interface for modifying preferences

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:27-34]()
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:50-71]()
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:123-128]()

## View Components

The iOS client implements three main screens and several reusable components for the user interface.

### Main Views

| View | File | Purpose |
|------|------|---------|
| `SimpleChatbotApp` | [simple-chatbot/client/ios/SimpleChatbot/SimpleChatbotApp.swift]() | App entry point, root view configuration |
| `PreJoinView` | [simple-chatbot/client/ios/SimpleChatbot/views/PreJoinView.swift]() | Pre-connection UI with backend URL input |
| `MeetingView` | [simple-chatbot/client/ios/SimpleChatbot/views/MeetingView.swift]() | Active call interface with controls |
| `SettingsView` | [simple-chatbot/client/ios/SimpleChatbot/views/settings/SettingsView.swift]() | Settings configuration screen |

### UI Components

| Component | File | Purpose |
|-----------|------|---------|
| `WaveformView` | [simple-chatbot/client/ios/SimpleChatbot/views/components/WaveformView.swift]() | Audio level visualization bars |
| `MicrophoneView` | [simple-chatbot/client/ios/SimpleChatbot/views/components/MicrophoneView.swift]() | Microphone toggle button |
| `ToastModifier` | [simple-chatbot/client/ios/SimpleChatbot/views/components/ToastModifier.swift]() | Error message overlay |

### Extensions

| Extension | File | Purpose |
|-----------|------|---------|
| `CustomColors` | [simple-chatbot/client/ios/SimpleChatbot/views/extensions/CustomColors.swift]() | Custom color definitions |

### View State Binding

All views use `@ObservedObject` or `@StateObject` to bind to `CallContainerModel`, ensuring reactive UI updates when state changes. The `MockCallContainerModel` provides a test double for SwiftUI previews.

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:171-219]()

## Build Configuration

The Xcode project is configured with standard iOS build settings for both Debug and Release configurations.

### Deployment Target

- **Minimum iOS Version**: 17.5 [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:464]()
- **Target Devices**: iPhone and iPad (Universal) [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:557]()

### Build Settings

| Setting | Value |
|---------|-------|
| Swift Version | 5.0 |
| Bundle Identifier | `co.daily.SimpleChatbot` |
| Development Team | EEBGKV9N3N |
| Code Sign Style | Automatic |
| Supported Orientations (iPhone) | Portrait, Landscape Left, Landscape Right |
| Supported Orientations (iPad) | All orientations |

### Info.plist Configuration

The app includes an `Info.plist` file [simple-chatbot/client/ios/SimpleChatbot/Info.plist]() with required privacy and capability declarations for microphone access and network communication.

### Test Targets

The project includes two test targets:

- `SimpleChatbotTests`: Unit test bundle [simple-chatbot/client/ios/SimpleChatbotTests/SimpleChatbotTests.swift]()
- `SimpleChatbotUITests`: UI test bundle with launch tests [simple-chatbot/client/ios/SimpleChatbotUITests/]()

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj:411-666]()

## SDK Initialization and Configuration

The `PipecatClient` is initialized with specific options that configure transport, media, and behavior settings.

```mermaid
graph LR
    subgraph "Initialization Flow"
        Settings["SettingsManager.getSettings()"]
        Options["PipecatClientOptions"]
        Transport["DailyTransport()"]
        Client["PipecatClient"]
    end
    
    Settings -->|enableMic| Options
    Transport -->|transport| Options
    Options -->|init| Client
    Client -->|delegate| CallContainerModel
```

### PipecatClientOptions Configuration

The client is initialized in `CallContainerModel.connect()` [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:51-58]():

```swift
let pipecatClientOptions = PipecatClientOptions.init(
    transport: DailyTransport.init(),
    enableMic: currentSettings.enableMic,
    enableCam: false,
)
```

**Configuration Parameters:**

- `transport`: Set to `DailyTransport()` for WebRTC via Daily.co
- `enableMic`: Loaded from persisted settings (default: true)
- `enableCam`: Hardcoded to `false` as this is audio-only

### Log Level Configuration

The SDK log level is configured globally in the initializer [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:38-40]():

```swift
init() {
    PipecatClientIOS.setLogLevel(.warn)
}
```

This reduces console noise by only showing warnings and errors.

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:37-76]()

## Connection Flow Details

The connection process involves coordination between the iOS client, backend server, and Daily.co infrastructure.

### Backend API Request

The client calls `startBotAndConnect()` with an `APIRequest` targeting the `/start` endpoint [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:60-74]():

```swift
let startBotParams = APIRequest.init(endpoint: URL(string: baseUrl + "/start")!)
self.pipecatClientIOS?.startBotAndConnect(startBotParams: startBotParams) { 
    (result: Result<DailyTransportConnectionParams, AsyncExecutionError>) in
    // Handle result
}
```

The backend returns `DailyTransportConnectionParams` containing:
- Daily.co room URL
- Authentication token
- Room configuration

### Post-Connection Setup

After successful connection, the client:

1. Applies persisted microphone selection if available [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:67-70]()
2. Populates the available microphones list [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:72]()
3. Persists the backend URL for future sessions [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:75]()

### Error Handling

Connection errors are caught in the completion handler and displayed via the toast system [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:63-65]():

```swift
case .failure(let error):
    self.showError(message: error.localizedDescription)
    self.pipecatClientIOS = nil
```

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:42-76]()

## Audio Device Management

The iOS client provides comprehensive microphone selection and management capabilities, allowing users to switch between available audio input devices during a call.

### Device Discovery

Available microphones are retrieved from the `PipecatClient` instance [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:72]():

```swift
self.availableMics = self.pipecatClientIOS?.getAllMics() ?? []
```

The `availableMics` array is also updated automatically via the delegate callback `onAvailableMicsUpdated()` [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:220-224]() when device availability changes (e.g., headphones connected/disconnected).

### Device Selection Persistence

The selected microphone is persisted to settings via a property observer [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:27-34]():

```swift
@Published var selectedMic: MediaDeviceId? = nil {
    didSet {
        guard let selectedMic else { return }
        var settings = SettingsManager.getSettings()
        settings.selectedMic = selectedMic.id
        SettingsManager.updateSettings(settings: settings)
    }
}
```

This ensures the user's preferred microphone is automatically selected on subsequent connections.

### Runtime Device Switching

Users can switch microphones during an active call via `selectMic()` [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:130-134]():

```swift
func selectMic(_ mic: MediaDeviceId) {
    self.selectedMic = mic  // Triggers persistence via didSet
    self.pipecatClientIOS?.updateMic(micId: mic, completion: nil)
}
```

The `onMicUpdated()` delegate callback [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:226-230]() confirms the change and updates the UI.

**Sources:**
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:27-34]()
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:67-73]()
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:130-134]()
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:220-230]()

---

# Page: Android Client

# Android Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [simple-chatbot/client/android/gradle/libs.versions.toml](simple-chatbot/client/android/gradle/libs.versions.toml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Color.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Color.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Type.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Type.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/send.xml](simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/send.xml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/three_dots.xml](simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/three_dots.xml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/font/robotomono.ttf](simple-chatbot/client/android/simple-chatbot-client/src/main/res/font/robotomono.ttf)

</details>



## Purpose and Scope

This document describes the Android client implementation for the Simple Chatbot example. The Android client is built with Kotlin and Jetpack Compose, utilizing the `ai.pipecat:daily-transport` SDK to enable voice and video conversations with Pipecat bots over WebRTC. For information about other Simple Chatbot client platforms, see [iOS Client](#2.1) and [React Native Client](#2.3). For details about the backend server that this client connects to, see [Server Implementation](#2.4).

The Android client demonstrates:
- Integration of `PipecatClientDaily` with Daily WebRTC transport
- Reactive state management using Jetpack Compose state primitives
- Real-time audio/video streaming with visual indicators
- Chat history display and text message sending
- Camera and microphone control with permission handling

## Architecture Overview

The Android client follows a single-manager architecture pattern where `VoiceClientManager` serves as the central orchestrator for all Pipecat client operations, state management, and UI bindings.

```mermaid
graph TB
    MainActivity["MainActivity"]
    VoiceClientManager["VoiceClientManager"]
    PipecatClientDaily["PipecatClientDaily"]
    DailyTransport["DailyTransport"]
    
    subgraph "UI Layer (Jetpack Compose)"
        PreCallActivity["PreCallActivity<br/>(URL input)"]
        InCallLayout["InCallLayout"]
        BotIndicator["BotIndicator"]
        UserMicButton["UserMicButton"]
        UserCamButton["UserCamButton"]
        InCallFooter["InCallFooter<br/>(chat + controls)"]
    end
    
    subgraph "State Layer"
        ComposeState["Compose State Objects<br/>mutableStateOf<br/>mutableStateListOf<br/>mutableFloatStateOf"]
    end
    
    subgraph "SDK Layer"
        PipecatEventCallbacks["PipecatEventCallbacks"]
        Tracks["Tracks"]
        TransportState["TransportState"]
    end
    
    subgraph "Server"
        BotServer["Bot Server<br/>/start endpoint"]
    end
    
    MainActivity --> PreCallActivity
    PreCallActivity --> VoiceClientManager
    VoiceClientManager --> PipecatClientDaily
    VoiceClientManager --> ComposeState
    PipecatClientDaily --> DailyTransport
    PipecatClientDaily --> PipecatEventCallbacks
    VoiceClientManager --> PipecatEventCallbacks
    
    InCallLayout --> VoiceClientManager
    BotIndicator --> ComposeState
    UserMicButton --> ComposeState
    UserCamButton --> ComposeState
    InCallFooter --> ComposeState
    
    DailyTransport --> BotServer
```

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:1-237]()

## VoiceClientManager

`VoiceClientManager` is the core class responsible for managing the Pipecat client lifecycle, handling events, and exposing reactive state to the UI layer.

### Class Structure and State Management

```mermaid
classDiagram
    class VoiceClientManager {
        -Context context
        -MutableState~PipecatClientDaily~ client
        +MutableState~TransportState~ state
        +SnapshotStateList~Error~ errors
        +MutableState~Boolean~ botReady
        +MutableState~Boolean~ botIsTalking
        +MutableState~Boolean~ userIsTalking
        +MutableFloatState botAudioLevel
        +MutableFloatState userAudioLevel
        +MutableState~Boolean~ mic
        +MutableState~Boolean~ camera
        +MutableState~Tracks~ tracks
        +SnapshotStateList~ChatHistoryElement~ chatHistory
        +start(baseUrl: String)
        +stop()
        +enableCamera(enabled: Boolean)
        +enableMic(enabled: Boolean)
        +toggleCamera()
        +toggleMic()
        +flipCamera()
        +sendText(text: String, options: SendTextOptions)
    }
    
    class PipecatClientDaily {
        +startBotAndConnect(request: APIRequest)
        +disconnect()
        +enableCam(enabled: Boolean)
        +enableMic(enabled: Boolean)
        +updateCam(camId: String)
        +getAllCams()
        +sendText(text: String, options: SendTextOptions)
    }
    
    class PipecatEventCallbacks {
        +onTransportStateChanged(state: TransportState)
        +onBackendError(message: String)
        +onBotReady(data: BotReadyData)
        +onUserTranscript(data: Transcript)
        +onBotTranscript(text: String)
        +onBotStartedSpeaking()
        +onBotStoppedSpeaking()
        +onUserStartedSpeaking()
        +onUserStoppedSpeaking()
        +onTracksUpdated(tracks: Tracks)
        +onInputsUpdated(camera: Boolean, mic: Boolean)
        +onDisconnected()
        +onUserAudioLevel(level: Float)
        +onRemoteAudioLevel(level: Float, participant: Participant)
    }
    
    VoiceClientManager --> PipecatClientDaily
    VoiceClientManager --> PipecatEventCallbacks
```

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:33-237]()

### State Properties

The `VoiceClientManager` exposes the following reactive state properties using Compose state primitives:

| Property | Type | Purpose |
|----------|------|---------|
| `state` | `MutableState<TransportState?>` | Current WebRTC transport connection state |
| `errors` | `SnapshotStateList<Error>` | List of error messages for display |
| `botReady` | `MutableState<Boolean>` | Whether the bot has completed initialization |
| `botIsTalking` | `MutableState<Boolean>` | Real-time indicator of bot speech |
| `userIsTalking` | `MutableState<Boolean>` | Real-time indicator of user speech |
| `botAudioLevel` | `MutableFloatState` | Bot's audio volume level (0.0-1.0) |
| `userAudioLevel` | `MutableFloatState` | User's audio volume level (0.0-1.0) |
| `mic` | `MutableState<Boolean>` | Microphone enabled state |
| `camera` | `MutableState<Boolean>` | Camera enabled state |
| `tracks` | `MutableState<Tracks?>` | Current audio/video track information |
| `chatHistory` | `SnapshotStateList<ChatHistoryElement>` | Conversation transcript |

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:41-55]()

### Connection Flow

The connection sequence demonstrates how the Android client initializes and connects to the Pipecat bot server:

```mermaid
sequenceDiagram
    participant UI as "PreCallActivity"
    participant VCM as "VoiceClientManager"
    participant PC as "PipecatClientDaily"
    participant DT as "DailyTransport"
    participant Server as "Bot Server<br/>/start"
    participant Bot as "Bot Pipeline"
    
    UI->>VCM: start(baseUrl)
    VCM->>VCM: Clear chatHistory
    VCM->>VCM: Set state = Disconnected
    VCM->>VCM: Create PipecatEventCallbacks
    VCM->>PC: new PipecatClient(DailyTransport, options)
    VCM->>PC: startBotAndConnect(APIRequest)
    PC->>Server: POST /start
    Server-->>PC: Daily room URL + token
    PC->>DT: connect(DailyTransportConnectParams)
    DT->>Bot: Establish WebRTC connection
    
    Note over VCM,Bot: Event Flow
    PC->>VCM: onTransportStateChanged(Authenticating)
    PC->>VCM: onTransportStateChanged(Connected)
    PC->>VCM: onConnected()
    PC->>VCM: onBotConnected(participant)
    Bot->>PC: Bot initialization complete
    PC->>VCM: onBotReady(data)
    VCM->>VCM: Set botReady = true
    VCM->>VCM: chatHistory.appendLog("Bot is ready")
```

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:62-206]()

### Event Callback Implementation

The `VoiceClientManager` creates a custom `PipecatEventCallbacks` object that implements the complete event interface:

```mermaid
graph LR
    subgraph "Event Sources"
        TransportEvents["Transport Events<br/>onTransportStateChanged<br/>onConnected<br/>onDisconnected"]
        ParticipantEvents["Participant Events<br/>onBotConnected<br/>onBotDisconnected<br/>onParticipantJoined<br/>onParticipantLeft"]
        AudioEvents["Audio Events<br/>onUserAudioLevel<br/>onRemoteAudioLevel<br/>onBotStartedSpeaking<br/>onBotStoppedSpeaking<br/>onUserStartedSpeaking<br/>onUserStoppedSpeaking"]
        TranscriptEvents["Transcript Events<br/>onUserTranscript<br/>onBotTranscript"]
        MediaEvents["Media Events<br/>onTracksUpdated<br/>onInputsUpdated"]
        StatusEvents["Status Events<br/>onBotReady<br/>onBackendError<br/>onServerMessage<br/>onMetrics"]
    end
    
    subgraph "State Updates"
        StateVars["Compose State Variables<br/>state.value<br/>botReady.value<br/>botIsTalking.value<br/>userIsTalking.value<br/>botAudioLevel.floatValue<br/>userAudioLevel.floatValue<br/>mic.value<br/>camera.value<br/>tracks.value"]
        ChatHistory["chatHistory<br/>SnapshotStateList"]
        ErrorList["errors<br/>SnapshotStateList"]
    end
    
    TransportEvents --> StateVars
    ParticipantEvents --> ChatHistory
    AudioEvents --> StateVars
    TranscriptEvents --> ChatHistory
    MediaEvents --> StateVars
    StatusEvents --> StateVars
    StatusEvents --> ChatHistory
    StatusEvents --> ErrorList
```

The callback implementation at [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:78-188]() demonstrates the following patterns:

- **State synchronization**: Each event directly updates corresponding Compose state variables
- **Chat history management**: Transcripts and logs are appended to `chatHistory` using extension functions
- **Error handling**: Backend errors are logged and added to the `errors` list for UI display
- **Cleanup on disconnect**: The `onDisconnected()` callback resets all state and releases the client

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:78-188]()

### Error Handling Pattern

The `VoiceClientManager` implements a centralized error handling pattern using Kotlin extension functions:

```mermaid
graph TB
    FutureOperation["Future~E, RTVIError~<br/>from SDK operations"]
    DisplayErrors["displayErrors()"]
    WithErrorCallback["withErrorCallback<br/>(closure)"]
    LogError["Log.e(TAG, message, exception)"]
    AddToErrors["errors.add(Error(description))"]
    CustomHandler["Custom error handler<br/>(optional)"]
    
    FutureOperation --> DisplayErrors
    DisplayErrors --> WithErrorCallback
    WithErrorCallback --> LogError
    WithErrorCallback --> AddToErrors
    WithErrorCallback --> CustomHandler
```

The pattern is implemented at [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:57-60]() and used throughout the class to ensure all SDK operations display errors appropriately.

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:57-60](), [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:201-202](), [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:209](), [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:213](), [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:230]()

## UI Components

The Android client uses Jetpack Compose for its UI implementation, following a composable function hierarchy that observes `VoiceClientManager` state.

### InCallLayout Structure

The main call interface is defined in `InCallLayout`, which organizes the UI into three vertical sections:

```mermaid
graph TB
    InCallLayout["InCallLayout"]
    
    subgraph "Top Section"
        InCallHeader["InCallHeader<br/>(timer display)"]
    end
    
    subgraph "Center Section (weighted)"
        BotIndicator["BotIndicator<br/>(avatar, audio level)"]
        ControlRow["Row"]
        UserMicButton["UserMicButton<br/>(mic toggle, audio level)"]
        UserCamButton["UserCamButton<br/>(camera toggle/flip, video preview)"]
    end
    
    subgraph "Bottom Section"
        InCallFooter["InCallFooter<br/>(chat history, text input, end button)"]
    end
    
    InCallLayout --> InCallHeader
    InCallLayout --> BotIndicator
    InCallLayout --> ControlRow
    ControlRow --> UserMicButton
    ControlRow --> UserCamButton
    InCallLayout --> InCallFooter
```

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt:20-74]()

### Component Responsibilities

#### BotIndicator

Displays the bot's status and audio activity using the following state bindings:
- `voiceClientManager.botReady.value` - Controls visual ready state
- `voiceClientManager.botIsTalking` - Triggers speaking animation
- `voiceClientManager.botAudioLevel` - Drives volume visualization

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt:39-44]()

#### UserMicButton

Provides microphone control with visual feedback:
- `onClick = voiceClientManager::toggleMic` - Toggles microphone on/off
- `micEnabled = voiceClientManager.mic.value` - Visual state indicator
- `isTalking = voiceClientManager.userIsTalking` - Speaking animation
- `audioLevel = voiceClientManager.userAudioLevel` - Volume visualization

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt:49-55]()

#### UserCamButton

Handles camera control with video preview integration:

```mermaid
graph TB
    UserCamButton["UserCamButton"]
    CamTrack["localCam = tracks.value?.local?.video"]
    VideoView["VoiceClientVideoView<br/>(Daily SDK component)"]
    IconDisplay["Camera icon<br/>(video/video_off)"]
    
    OnClick["onClick: toggleCamera()"]
    OnLongClick["onLongClick: flipCamera()"]
    
    UserCamButton --> CamTrack
    CamTrack -->|if not null| VideoView
    CamTrack -->|if null| IconDisplay
    UserCamButton --> OnClick
    UserCamButton --> OnLongClick
```

The component integrates the Daily SDK's `VoiceClientVideoView` at [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt:65-73]() to display the local camera feed when a video track is available.

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt:32-94](), [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt:22](), [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt:57-64]()

#### InCallFooter

The footer component combines multiple functions:

```mermaid
graph TB
    InCallFooter["InCallFooter"]
    
    subgraph "Chat History Display"
        LazyColumn["LazyColumn<br/>(scrollable transcript)"]
        ChatItems["ChatHistoryElement items<br/>(Bot/User/Log)"]
        AutoScroll["LaunchedEffect<br/>(auto-scroll to bottom)"]
    end
    
    subgraph "Text Input Controls"
        TextField["TextField<br/>(message input)"]
        OptionsButton["Options Button<br/>(SendTextOptions)"]
        DropdownMenu["DropdownMenu<br/>(runImmediately, audioResponse)"]
        SendButton["Send Button"]
    end
    
    subgraph "Call Control"
        EndButton["End Button"]
    end
    
    InCallFooter --> LazyColumn
    LazyColumn --> ChatItems
    LazyColumn --> AutoScroll
    InCallFooter --> TextField
    InCallFooter --> OptionsButton
    OptionsButton --> DropdownMenu
    InCallFooter --> SendButton
    InCallFooter --> EndButton
    
    SendButton --> OnSubmitText["onSubmitChatText(text, options)"]
    EndButton --> OnClickEnd["onClickEnd()"]
```

The chat history display at [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt:114-157]() uses a `LazyColumn` with automatic scrolling to the latest message. Text messages can be sent with configurable options via the dropdown menu at [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt:210-269]().

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt:104-303]()

## Chat History Management

The `ChatHistoryElement` data class and extension functions provide a structured approach to managing conversation history:

```mermaid
classDiagram
    class ChatHistoryElement {
        +Type type
        +String text
    }
    
    class Type {
        <<enumeration>>
        Bot
        User
        Log
    }
    
    class ExtensionFunctions {
        +append(type, text)
        +appendOrUpdate(type, text)
        +appendLog(text)
        +appendOrUpdateUser(text)
        +appendOrUpdateBot(text)
    }
    
    ChatHistoryElement --> Type
    SnapshotStateList --> ChatHistoryElement
    SnapshotStateList --> ExtensionFunctions
```

The `appendOrUpdate` pattern at [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt:23-35]() allows incremental transcript updates to be appended to the last message of the same type, creating a smooth streaming text effect.

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt:1-47]()

## SDK Integration

The Android client integrates the Pipecat Daily transport SDK through Gradle dependencies:

### Dependency Configuration

The version catalog at [simple-chatbot/client/android/gradle/libs.versions.toml]() defines the SDK version:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `ai.pipecat:daily-transport` | 1.0.3 | Pipecat client with Daily WebRTC transport |
| Kotlin | 2.0.20 | Language runtime |
| Compose BOM | 2024.12.01 | Jetpack Compose UI framework |
| Android Gradle Plugin | 8.7.3 | Build tooling |

**Sources:** [simple-chatbot/client/android/gradle/libs.versions.toml:1-35]()

### Transport Initialization

The `DailyTransport` is instantiated at [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:194]() with the Android context:

```kotlin
val client = PipecatClient(DailyTransport(context), options)
```

This creates a `PipecatClient` instance that uses Daily's WebRTC infrastructure for media streaming. The transport handles:
- WebRTC peer connection establishment
- Audio/video track management
- Network adaptation and quality control
- Participant state synchronization

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:190-194]()

## Configuration

The Android client requires minimal configuration beyond the server URL:

### Server Connection

The `start()` method at [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:62-75]() constructs the API endpoint:

```kotlin
val url = if (baseUrl.endsWith("/")) {
    baseUrl
} else {
    "$baseUrl/"
} + "start"
```

The URL is typically provided by the user through a pre-call activity and should point to the bot server's `/start` endpoint.

### API Request Format

The connection request at [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:196-201]() sends an empty JSON object:

```kotlin
client.startBotAndConnect(
    APIRequest(
        endpoint = url,
        requestData = Value.Object()
    )
)
```

The server responds with Daily room credentials, which the SDK uses to establish the WebRTC connection.

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:62-75](), [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:196-201]()

### Build Configuration

The Android client targets the following platform specifications:

- **Minimum SDK**: 26 (Android 8.0)
- **Target SDK**: 35 (Android 15)
- **Compile SDK**: 35
- **Kotlin Version**: 2.0.20
- **Compose Compiler**: Kotlin 2.0.20

These values are configured in the project's build files, with dependencies managed through the Gradle version catalog system.

**Sources:** [simple-chatbot/client/android/gradle/libs.versions.toml:1-35]()

## Conversation Flow

The complete conversation flow through the Android client follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Compose UI"
    participant VCM as "VoiceClientManager"
    participant SDK as "PipecatClientDaily"
    participant Server as "Bot Server"
    
    Note over User,Server: Audio Input
    User->>UI: Speaks into microphone
    UI->>SDK: Audio frames captured
    SDK->>Server: WebRTC audio stream
    Server->>SDK: onUserAudioLevel(level)
    SDK->>VCM: onUserStartedSpeaking()
    VCM->>VCM: userIsTalking = true
    VCM->>UI: State update triggers recomposition
    UI->>UI: Display speaking indicator
    
    Server->>SDK: onUserTranscript(data)
    SDK->>VCM: onUserTranscript(data)
    VCM->>VCM: chatHistory.appendOrUpdateUser(text)
    VCM->>UI: Chat history updated
    
    Note over User,Server: Bot Response
    Server->>SDK: onBotTranscript(text)
    SDK->>VCM: onBotTranscript(text)
    VCM->>VCM: chatHistory.appendOrUpdateBot(text)
    VCM->>UI: Chat history updated
    
    Server->>SDK: onBotStartedSpeaking()
    SDK->>VCM: onBotStartedSpeaking()
    VCM->>VCM: botIsTalking = true
    VCM->>UI: State update triggers recomposition
    
    Server->>SDK: WebRTC audio stream
    SDK->>UI: Audio frames played
    UI->>User: Bot speech audio output
    
    Server->>SDK: onRemoteAudioLevel(level, participant)
    SDK->>VCM: onRemoteAudioLevel(level, participant)
    VCM->>VCM: botAudioLevel = level
    VCM->>UI: Visual level indicator updates
    
    Server->>SDK: onBotStoppedSpeaking()
    SDK->>VCM: onBotStoppedSpeaking()
    VCM->>VCM: botIsTalking = false
    VCM->>UI: State update triggers recomposition
    
    Note over User,Server: Text Message
    User->>UI: Types text message
    UI->>VCM: sendText(text, options)
    VCM->>VCM: chatHistory.appendOrUpdateUser(text)
    VCM->>SDK: sendText(text, options)
    SDK->>Server: Text message with options
    Server->>SDK: Process and respond
```

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:78-188](), [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:233-236]()

---

# Page: React Native Client

# React Native Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simple-chatbot/client/react-native/app.json](simple-chatbot/client/react-native/app.json)
- [simple-chatbot/client/react-native/env.example](simple-chatbot/client/react-native/env.example)
- [simple-chatbot/client/react-native/package.json](simple-chatbot/client/react-native/package.json)
- [simple-chatbot/client/react-native/src/components/MicrophoneView.tsx](simple-chatbot/client/react-native/src/components/MicrophoneView.tsx)
- [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx](simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx)
- [simple-chatbot/client/react-native/src/settings/SettingsManager.ts](simple-chatbot/client/react-native/src/settings/SettingsManager.ts)
- [simple-chatbot/client/react-native/src/theme/Colors.ts](simple-chatbot/client/react-native/src/theme/Colors.ts)
- [simple-chatbot/client/react-native/src/views/MeetingView.tsx](simple-chatbot/client/react-native/src/views/MeetingView.tsx)
- [simple-chatbot/client/react-native/yarn.lock](simple-chatbot/client/react-native/yarn.lock)

</details>



## Purpose and Scope

This document covers the React Native client implementation within the Simple Chatbot example. The React Native client provides a cross-platform mobile application for iOS and Android that connects to the Pipecat voice bot server using the Daily.co WebRTC transport. For server-side bot implementation details, see [Server Implementation](#2.4). For platform-specific native implementations, see [iOS Client](#2.1) and [Android Client](#2.2).

The React Native client is built with Expo SDK 54 and uses the `@pipecat-ai/react-native-daily-transport` package to establish real-time voice communication with the Pipecat pipeline.

**Sources:** [simple-chatbot/client/react-native/package.json:1-41](), [simple-chatbot/client/react-native/app.json:1-71]()

---

## Architecture Overview

The React Native client follows a centralized state management pattern using React Context, with the `VoiceClientContext` serving as the primary interface to the Pipecat voice client. The architecture separates UI components from business logic, with the context layer managing all WebRTC connection state and audio/video stream handling.

### Component Hierarchy and Data Flow

```mermaid
graph TB
    App["App<br/>(Root)"]
    VoiceClientProvider["VoiceClientProvider<br/>(Context Provider)"]
    NavigationStack["Navigation Stack"]
    
    HomeView["HomeView<br/>(Connection Screen)"]
    MeetingView["MeetingView<br/>(Call Screen)"]
    
    VoiceClientContext["VoiceClientContext<br/>State Management"]
    PipecatClient["PipecatClient<br/>(@pipecat-ai/client-js)"]
    RNDailyTransport["RNDailyTransport<br/>(@pipecat-ai/react-native-daily-transport)"]
    
    MicrophoneView["MicrophoneView<br/>(Audio Visualization)"]
    WaveformView["WaveformView<br/>(Bot Audio Visualization)"]
    SettingsManager["SettingsManager<br/>(Persistent Settings)"]
    
    App --> VoiceClientProvider
    VoiceClientProvider --> VoiceClientContext
    VoiceClientProvider --> NavigationStack
    
    NavigationStack --> HomeView
    NavigationStack --> MeetingView
    
    HomeView --> SettingsManager
    HomeView -.uses.-> VoiceClientContext
    
    MeetingView --> MicrophoneView
    MeetingView --> WaveformView
    MeetingView -.uses.-> VoiceClientContext
    
    VoiceClientContext --> PipecatClient
    PipecatClient --> RNDailyTransport
    
    MicrophoneView -.reads.-> VoiceClientContext
    WaveformView -.reads.-> VoiceClientContext
```

**Sources:** [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:1-189](), [simple-chatbot/client/react-native/src/views/MeetingView.tsx:1-116](), [simple-chatbot/client/react-native/src/components/MicrophoneView.tsx:1-97]()

---

## VoiceClientContext State Management

The `VoiceClientContext` encapsulates all voice client state and operations. It manages the lifecycle of the `PipecatClient` instance and provides a consistent interface to UI components throughout the application.

### State Properties and Methods

| Property/Method | Type | Purpose |
|----------------|------|---------|
| `voiceClient` | `PipecatClient \| null` | The active Pipecat client instance |
| `inCall` | `boolean` | Whether currently in an active call |
| `currentState` | `TransportState` | Current WebRTC transport state |
| `botReady` | `boolean` | Whether the bot is ready to receive audio |
| `localAudioLevel` | `number` | User's microphone audio level (0-1) |
| `remoteAudioLevel` | `number` | Bot's audio output level (0-1) |
| `isMicEnabled` | `boolean` | Microphone enable state |
| `isCamEnabled` | `boolean` | Camera enable state |
| `videoTrack` | `MediaStreamTrack?` | Local video track if camera enabled |
| `start(url)` | `Promise<void>` | Initialize and connect to bot server |
| `leave()` | `void` | Disconnect and cleanup |
| `toggleMicInput()` | `void` | Toggle microphone on/off |
| `toggleCamInput()` | `void` | Toggle camera on/off |

**Sources:** [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:8-23]()

### Client Initialization and Connection Flow

```mermaid
sequenceDiagram
    participant UI as "HomeView/MeetingView"
    participant Context as "VoiceClientContext"
    participant Create as "createVoiceClient()"
    participant Client as "PipecatClient"
    participant Transport as "RNDailyTransport"
    participant Server as "Bot Server<br/>/start endpoint"
    participant Settings as "SettingsManager"
    
    Note over UI,Settings: User Initiates Connection
    UI->>Context: start(url)
    Context->>Create: createVoiceClient()
    Create->>Client: new PipecatClient({...})
    Create->>Transport: new RNDailyTransport()
    Client-->>Create: client instance
    Create-->>Context: client
    
    Context->>Client: initDevices()
    Client-->>Context: devices ready
    
    Context->>Client: startBotAndConnect({endpoint})
    Client->>Server: POST /start
    Server-->>Client: connection details
    Client->>Transport: connect(roomURL, token)
    Transport-->>Client: connected
    
    Client->>Context: onTransportStateChanged("connected")
    Context->>Context: setInCall(true)
    Client->>Context: onBotReady()
    Context->>Context: setBotReady(true)
    
    Context->>Settings: updateSettings({backendURL})
    Settings-->>Context: saved
    
    Context-->>UI: connection complete
```

**Sources:** [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:104-119](), [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:53-102]()

### Callback Registration and Event Handling

The `VoiceClientContext` registers comprehensive callbacks during client creation to track connection state, audio levels, and bot activity. The callback configuration is defined in [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:59-99]():

| Callback | State Updates | Purpose |
|----------|---------------|---------|
| `onTransportStateChanged` | `currentState`, `inCall` | Tracks WebRTC connection lifecycle |
| `onError` | Shows Toast | Displays errors to user |
| `onBotReady` | `botReady` | Signals bot is ready for conversation |
| `onDisconnected` | `botReady`, `isMicEnabled`, `isCamEnabled` | Resets state on disconnect |
| `onLocalAudioLevel` | `localAudioLevel` | Updates user's mic volume |
| `onRemoteAudioLevel` | `remoteAudioLevel` | Updates bot's speech volume (when speaking) |
| `onBotStartedSpeaking` | `botSpeakingRef` | Tracks when bot begins speaking |
| `onBotStoppedSpeaking` | `botSpeakingRef`, `remoteAudioLevel` | Resets audio level when bot stops |
| `onConnected` | `isMicEnabled`, `isCamEnabled` | Syncs device states on connection |
| `onTrackStarted` | `videoTrack` | Captures local video track |

**Sources:** [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:60-98]()

---

## Expo Configuration and Build Setup

The React Native client uses Expo for streamlined development and build processes. The Expo configuration defines platform-specific settings, permissions, and build plugins.

### Expo Configuration Structure

The [simple-chatbot/client/react-native/app.json:1-71]() file defines:

```mermaid
graph TB
    subgraph "Expo Configuration (app.json)"
        AppConfig["App Metadata<br/>name: 'RN Simple Chatbot'<br/>slug: 'simple-chatbot-demo'<br/>version: 1.0.0"]
        
        iOSConfig["iOS Configuration<br/>bundleIdentifier:<br/>co.daily.SimpleChatbot"]
        AndroidConfig["Android Configuration<br/>package:<br/>co.daily.SimpleChatbot"]
        
        iOSBG["iOS Background Modes<br/>UIBackgroundModes: ['voip']"]
        AndroidPerms["Android Permissions<br/>RECORD_AUDIO<br/>CAMERA<br/>INTERNET<br/>FOREGROUND_SERVICE_*"]
        
        Plugins["Expo Plugins"]
        DailyPlugin["@daily-co/config-plugin-rn-daily-js"]
        BuildProps["expo-build-properties<br/>minSdkVersion: 24<br/>iOS deploymentTarget: 15.1"]
    end
    
    AppConfig --> iOSConfig
    AppConfig --> AndroidConfig
    
    iOSConfig --> iOSBG
    AndroidConfig --> AndroidPerms
    
    AppConfig --> Plugins
    Plugins --> DailyPlugin
    Plugins --> BuildProps
```

**Sources:** [simple-chatbot/client/react-native/app.json:1-71]()

### Platform-Specific Permissions

**iOS Permissions** [simple-chatbot/client/react-native/app.json:21-29]():
- `UIBackgroundModes: ["voip"]` - Enables background audio for VoIP calls
- Bitcode disabled for Daily.co WebRTC compatibility

**Android Permissions** [simple-chatbot/client/react-native/app.json:31-51]():
- `RECORD_AUDIO` - Required for microphone access
- `CAMERA` - Required for optional video features
- `INTERNET` - Network communication
- `MODIFY_AUDIO_SETTINGS` - Audio routing control
- `FOREGROUND_SERVICE_MICROPHONE` - Background audio service (Android 14+)
- `FOREGROUND_SERVICE_CAMERA` - Background camera service (Android 14+)
- `POST_NOTIFICATIONS` - User notifications

**Sources:** [simple-chatbot/client/react-native/app.json:21-51]()

---

## Dependency Stack and Transport Layer

The React Native client uses a layered dependency stack for WebRTC communication and Pipecat integration.

### Core Dependencies

The [simple-chatbot/client/react-native/package.json:11-28]() defines the dependency hierarchy:

```mermaid
graph TB
    subgraph "Application Layer"
        App["React Native App<br/>React 19.1.0<br/>React Native 0.81.5"]
        Expo["Expo SDK<br/>~54.0.21"]
    end
    
    subgraph "Pipecat Client Layer"
        PipecatTransport["@pipecat-ai/react-native-daily-transport<br/>v1.4.0"]
        ClientJS["@pipecat-ai/client-js<br/>(peer dependency)"]
    end
    
    subgraph "WebRTC Layer"
        DailyJS["@daily-co/react-native-daily-js<br/>v0.82.0"]
        DailyWebRTC["@daily-co/react-native-webrtc<br/>v124.0.6-daily.1"]
    end
    
    subgraph "Platform Support"
        AsyncStorage["@react-native-async-storage/async-storage<br/>v1.24.0"]
        Navigation["@react-navigation/native<br/>v7.1.19"]
        Toast["react-native-toast-message<br/>v2.3.3"]
    end
    
    App --> Expo
    App --> PipecatTransport
    App --> AsyncStorage
    App --> Navigation
    App --> Toast
    
    PipecatTransport --> ClientJS
    PipecatTransport --> DailyJS
    
    DailyJS --> DailyWebRTC
    
    style PipecatTransport fill:#e1f5ff
    style ClientJS fill:#e1f5ff
```

**Sources:** [simple-chatbot/client/react-native/package.json:11-28]()

### Transport Layer: RNDailyTransport

The `RNDailyTransport` class from `@pipecat-ai/react-native-daily-transport` provides the WebRTC transport implementation. It is instantiated in [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:56]():

```typescript
transport: new RNDailyTransport()
```

This transport handles:
- Daily.co room connection using `@daily-co/react-native-daily-js`
- WebRTC peer connection management via `@daily-co/react-native-webrtc`
- Audio/video track routing to Pipecat client
- Media stream capture and playback

**Sources:** [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:53-102](), [simple-chatbot/client/react-native/package.json:26]()

---

## UI Components and Visualization

The client provides real-time audio visualization components that respond to voice client state changes.

### MicrophoneView Component

The `MicrophoneView` [simple-chatbot/client/react-native/src/components/MicrophoneView.tsx:1-97]() displays the user's microphone status with visual feedback:

```mermaid
graph TB
    subgraph "MicrophoneView Component"
        Container["View Container<br/>(responsive sizing)"]
        OuterCircle["Outer Circle<br/>Border: buttonsBorder"]
        InnerCircle["Inner Circle<br/>backgroundCircle or disabledMic"]
        AudioCircle["Audio Level Circle<br/>Size: audioLevel * width * 0.95<br/>Color: micVolume"]
        Icon["MaterialIcons<br/>'mic' or 'mic-off'"]
    end
    
    Context["VoiceClientContext"]
    
    Container --> OuterCircle
    OuterCircle --> InnerCircle
    OuterCircle --> AudioCircle
    OuterCircle --> Icon
    
    Context -->|isMicEnabled| InnerCircle
    Context -->|isMicEnabled| Icon
    Context -->|localAudioLevel| AudioCircle
```

**Visual States:**
- **Enabled**: Inner circle color `#374151`, animated audio circle with `localAudioLevel`
- **Disabled**: Inner circle color `#ee6b6e` (red), no audio visualization
- **Audio Circle**: Scales from 0 to 95% of container width based on audio level

**Sources:** [simple-chatbot/client/react-native/src/components/MicrophoneView.tsx:11-71](), [simple-chatbot/client/react-native/src/theme/Colors.ts:1-26]()

### MeetingView Layout

The `MeetingView` [simple-chatbot/client/react-native/src/views/MeetingView.tsx:1-116]() organizes the call interface:

| Section | Components | Purpose |
|---------|-----------|---------|
| Header | Bot image | Visual branding |
| Main Panel | `WaveformView`, `MicrophoneView` | Audio visualization and mic control |
| Bottom Panel | End button | Call termination |

User interactions:
- Tap `MicrophoneView` to call `toggleMicInput()` [simple-chatbot/client/react-native/src/views/MeetingView.tsx:36]()
- Tap End button to call `leave()` [simple-chatbot/client/react-native/src/views/MeetingView.tsx:49]()

**Sources:** [simple-chatbot/client/react-native/src/views/MeetingView.tsx:22-115]()

---

## Settings and Persistence

The `SettingsManager` class provides persistent storage for user preferences using AsyncStorage.

### Settings Schema

The settings interface [simple-chatbot/client/react-native/src/settings/SettingsManager.ts:3-7]() defines:

```typescript
interface SettingsManager {
  enableCam: boolean;
  enableMic: boolean;
  backendURL: string;
}
```

**Default Values** [simple-chatbot/client/react-native/src/settings/SettingsManager.ts:10-14]():
- `enableCam`: `false`
- `enableMic`: `true`
- `backendURL`: Environment variable `EXPO_PUBLIC_SIMPLE_CHATBOT_SERVER` or empty string

### Settings Operations

```mermaid
graph LR
    subgraph "SettingsManager (Static Class)"
        GetSettings["getSettings()<br/>Returns: Promise<SettingsManager>"]
        UpdateSettings["updateSettings(settings)<br/>Returns: Promise<void>"]
    end
    
    AsyncStorage["AsyncStorage<br/>Key: 'settingsPreference'"]
    EnvVar["Environment Variable<br/>EXPO_PUBLIC_SIMPLE_CHATBOT_SERVER"]
    
    GetSettings -->|read| AsyncStorage
    UpdateSettings -->|write| AsyncStorage
    
    GetSettings -.fallback.-> EnvVar
    
    VoiceClientContext["VoiceClientContext.start()"]
    VoiceClientContext -->|after successful connection| UpdateSettings
```

The `backendURL` is automatically saved after successful connection in [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:112-115]():

```typescript
const newSettings = await SettingsManager.getSettings();
newSettings.backendURL = url
await SettingsManager.updateSettings(newSettings)
```

**Sources:** [simple-chatbot/client/react-native/src/settings/SettingsManager.ts:16-41](), [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:112-115]()

---

## Environment Configuration

The client requires environment variables for server connection configuration.

### Required Environment Variables

The [simple-chatbot/client/react-native/env.example:1]() template shows:

```
EXPO_PUBLIC_SIMPLE_CHATBOT_SERVER=http://$YOUR_IP:7860
```

**Variable Details:**
- **Name**: `EXPO_PUBLIC_SIMPLE_CHATBOT_SERVER`
- **Format**: Full URL including protocol and port
- **Example**: `http://192.168.1.100:7860`
- **Usage**: Used as default `backendURL` in `SettingsManager` [simple-chatbot/client/react-native/src/settings/SettingsManager.ts:13]()
- **Note**: The `EXPO_PUBLIC_` prefix makes this variable available to the Expo client at build time

**Sources:** [simple-chatbot/client/react-native/env.example:1](), [simple-chatbot/client/react-native/src/settings/SettingsManager.ts:13]()

---

## Cross-Platform Considerations

The React Native client handles platform-specific behaviors through Expo's configuration system and the Daily.co SDK's native modules.

### Build Configuration Requirements

**iOS** [simple-chatbot/client/react-native/app.json:21-29]():
- Minimum deployment target: iOS 15.1 [simple-chatbot/client/react-native/app.json:65]()
- Bitcode must be disabled for WebRTC compatibility [simple-chatbot/client/react-native/app.json:23]()
- VoIP background mode enables audio during background state

**Android** [simple-chatbot/client/react-native/app.json:31-51]():
- Minimum SDK version: 24 (Android 7.0) [simple-chatbot/client/react-native/app.json:62]()
- Extensive foreground service permissions required for Android 14+ background audio
- Adaptive icon configuration for launcher

### Expo Plugins

The build process uses two critical plugins [simple-chatbot/client/react-native/app.json:56-69]():

1. **`@daily-co/config-plugin-rn-daily-js`**: Configures native iOS and Android projects for Daily.co WebRTC SDK
2. **`expo-build-properties`**: Sets minimum SDK/deployment target versions

**Sources:** [simple-chatbot/client/react-native/app.json:56-69]()

### Package Scripts

The [simple-chatbot/client/react-native/package.json:4-9]() defines platform-specific commands:

| Command | Description |
|---------|-------------|
| `yarn start` | Start Expo development server with custom dev client |
| `yarn android` | Build and run on connected Android device |
| `yarn ios` | Build and run on connected iOS device |
| `yarn web` | Run web version (limited WebRTC support) |

**Note**: The custom `update` script copies local `rtvi-client-react-native-daily` changes during development [simple-chatbot/client/react-native/package.json:9]().

**Sources:** [simple-chatbot/client/react-native/package.json:4-9]()

---

## Error Handling and User Feedback

Error handling is centralized in the `VoiceClientContext` with user-facing Toast notifications.

### Error Handling Flow

The `handleError` callback [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:44-51]() processes errors from:
- WebRTC connection failures
- Bot server connection issues
- Media device access errors
- Microphone/camera toggle failures

Errors are displayed using `react-native-toast-message` [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:47-50]():

```typescript
Toast.show({
  type: 'error',
  text1: errorMessage,
})
```

Error sources include:
- `onError` callback from `PipecatClient` [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:64-66]()
- `try-catch` blocks in `start()` [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:116-118]()
- Media control operations [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:134-136](), [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:146-148]()

**Sources:** [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:44-51](), [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx:64-66](), [simple-chatbot/client/react-native/package.json:28]()

---

# Page: Server Implementation

# Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [simple-chatbot/client/android/gradle/libs.versions.toml](simple-chatbot/client/android/gradle/libs.versions.toml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Color.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Color.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Type.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Type.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/send.xml](simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/send.xml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/three_dots.xml](simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/three_dots.xml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/font/robotomono.ttf](simple-chatbot/client/android/simple-chatbot-client/src/main/res/font/robotomono.ttf)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift](simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift)

</details>



## Purpose and Scope

This document describes the backend server implementation for the Simple Chatbot example. The server provides a FastAPI-based bot that orchestrates voice AI interactions using the Pipecat framework. It connects clients via Daily.co WebRTC transport and processes audio through a STT → LLM → TTS pipeline.

For client-specific implementations, see [iOS Client](#2.1), [Android Client](#2.2), and [React Native Client](#2.3). For environment configuration and API keys, see [Configuration and Dependencies](#2.5).

---

## Server Architecture Overview

The Simple Chatbot server follows Pipecat's standard bot architecture pattern: a FastAPI application that creates Daily.co rooms on demand and initializes Pipecat pipelines for each connected client.

### High-Level Server Components

```mermaid
graph TB
    subgraph "FastAPI Server"
        StartEndpoint["/start Endpoint"]
        RoomManager["Daily Room Manager"]
        BotRunner["Bot Runner"]
    end
    
    subgraph "Pipecat Pipeline"
        DailyTransport["DailyTransport"]
        STT["DeepgramSTTService"]
        LLM["OpenAI/Google LLM"]
        TTS["CartesiaTTSService"]
        Context["LLMContextAggregator"]
    end
    
    subgraph "External Services"
        DailyAPI["Daily.co API"]
        DeepgramAPI["Deepgram API"]
        OpenAIAPI["OpenAI/Google API"]
        CartesiaAPI["Cartesia API"]
    end
    
    Client["Mobile/Web Client"]
    
    Client -->|"POST /start"| StartEndpoint
    StartEndpoint --> RoomManager
    RoomManager -->|"Create room"| DailyAPI
    DailyAPI -->|"Room URL + token"| StartEndpoint
    StartEndpoint -->|"Connection params"| Client
    
    Client -->|"WebRTC"| DailyTransport
    BotRunner --> DailyTransport
    
    DailyTransport --> STT
    STT --> DeepgramAPI
    STT --> Context
    Context --> LLM
    LLM --> OpenAIAPI
    LLM --> TTS
    TTS --> CartesiaAPI
    TTS --> DailyTransport
```

**Sources:** High-level architecture diagrams (Diagram 2, Diagram 3)

---

## Entry Point and Endpoints

### FastAPI Application Structure

The server is typically implemented as a FastAPI application that exposes a `/start` endpoint. This endpoint is called by all clients during initialization.

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "/start Endpoint"
    participant DailyAPI as "Daily.co API"
    participant Bot as "Bot Runner"
    
    Client->>FastAPI: POST /start
    FastAPI->>DailyAPI: Create room
    DailyAPI-->>FastAPI: room_url, token
    FastAPI->>Bot: Initialize pipeline
    Bot->>Bot: Setup STT/LLM/TTS
    FastAPI-->>Client: {"room_url", "token"}
    Client->>Bot: Connect via WebRTC
    Bot->>Client: Audio stream begins
```

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:62-75](), [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:43-76]()

### Endpoint Implementation Pattern

The `/start` endpoint typically:

1. **Creates a Daily.co room** using the Daily REST API
2. **Generates a meeting token** with appropriate permissions
3. **Spawns a bot runner** that joins the room and initializes the pipeline
4. **Returns connection parameters** to the client

| Step | Action | Purpose |
|------|--------|---------|
| 1 | Create Daily room | Provides isolated WebRTC space for conversation |
| 2 | Generate token | Authenticates bot and client access |
| 3 | Initialize bot | Spawns Pipecat pipeline with configured services |
| 4 | Return parameters | Allows client to connect via DailyTransport |

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:196-203]()

---

## Pipeline Configuration

### Service Initialization

The Pipecat pipeline is configured with AI services for speech processing:

```mermaid
graph LR
    subgraph "Pipeline Services"
        Transport["DailyTransport<br/>WebRTC I/O"]
        STT["DeepgramSTTService<br/>Speech-to-Text"]
        VAD["SileroVADAnalyzer<br/>Voice Activity"]
        LLM["LLM Service<br/>OpenAI/Google"]
        TTS["CartesiaTTSService<br/>Text-to-Speech"]
    end
    
    Transport -->|"Audio frames"| STT
    STT -->|"Transcripts"| VAD
    VAD -->|"User speech"| LLM
    LLM -->|"Response text"| TTS
    TTS -->|"Audio frames"| Transport
```

**Sources:** High-level architecture diagram (Diagram 2)

### Core Pipeline Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `DailyTransport` | WebRTC transport layer | Room URL, token, audio settings |
| `DeepgramSTTService` | Speech recognition | API key, model, language |
| `SileroVADAnalyzer` | Voice activity detection | Sensitivity parameters |
| `LLMContext` | Conversation context | System prompt, message history |
| LLM Service | Language model inference | API key, model selection, temperature |
| `CartesiaTTSService` | Speech synthesis | Voice ID, audio format, sample rate |

### Pipeline Assembly Pattern

The typical pipeline construction follows this pattern:

```mermaid
graph TB
    subgraph "Pipeline Construction"
        Init["Initialize Services"]
        Transport["Create DailyTransport"]
        Processors["Configure Processors"]
        Link["Link Pipeline Frames"]
        Events["Register Event Handlers"]
    end
    
    Init --> Transport
    Transport --> Processors
    Processors --> Link
    Link --> Events
    
    Events -->|"on_client_connected"| ClientConnect["Start conversation"]
    Events -->|"on_client_disconnected"| ClientDisconnect["Cleanup resources"]
```

**Sources:** High-level architecture diagrams (Diagram 2, Diagram 5)

---

## AI Service Integration

### Service Configuration Requirements

Each AI service requires specific configuration loaded from environment variables:

| Service | Environment Variable | Purpose |
|---------|---------------------|---------|
| Deepgram | `DEEPGRAM_API_KEY` | STT authentication |
| OpenAI | `OPENAI_API_KEY` | LLM inference |
| Google | `GOOGLE_API_KEY` | Alternative LLM option |
| Cartesia | `CARTESIA_API_KEY` | TTS synthesis |
| Daily.co | `DAILY_API_KEY` | Room creation |

**Sources:** High-level architecture diagrams (Diagram 6)

### LLM Context Management

The server uses `LLMContextAggregator` to maintain conversation state:

```mermaid
graph LR
    subgraph "Context Flow"
        System["System Instructions"]
        UserMsg["User Transcripts"]
        BotMsg["Bot Responses"]
        Context["LLMContextAggregator"]
    end
    
    System -->|"Initialize"| Context
    UserMsg -->|"Append"| Context
    Context -->|"Full context"| LLM["LLM Service"]
    LLM -->|"Generate"| BotMsg
    BotMsg -->|"Append"| Context
```

The context aggregator:
- Stores system instructions (bot personality, guidelines)
- Accumulates user transcripts from STT
- Records bot responses from LLM
- Maintains message history for coherent conversations
- Manages context window limits

**Sources:** High-level architecture diagram (Diagram 2)

---

## Event Handlers and Lifecycle

### Connection Lifecycle Management

The server implements handlers for the complete connection lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: Client calls /start
    Connecting --> Connected: WebRTC established
    Connected --> Ready: Bot joins room
    Ready --> Conversing: STT/LLM/TTS active
    Conversing --> Disconnecting: Client leaves
    Disconnecting --> Disconnected: Cleanup complete
    Disconnected --> [*]
```

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:78-188](), [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:137-237]()

### Key Event Handlers

| Event | Handler Responsibility | Client Notification |
|-------|------------------------|---------------------|
| `on_client_connected` | Initialize pipeline, start services | Transport state change |
| `on_first_participant_joined` | Trigger bot greeting | Bot ready event |
| `on_participant_left` | Pause processing | Participant left event |
| `on_client_disconnected` | Save transcripts, cleanup | Disconnected event |

### Real-Time Metrics and Events

The server emits events that clients listen for:

| Event Type | Data | Client Handler |
|------------|------|----------------|
| `onBotReady` | Bot version, config | Display "Bot ready" |
| `onUserTranscript` | Text, final flag | Update chat history |
| `onBotTranscript` | Generated text | Display bot response |
| `onBotStartedSpeaking` | Timestamp | Show speaking indicator |
| `onBotStoppedSpeaking` | Timestamp | Hide speaking indicator |
| `onUserAudioLevel` | Level (0-1) | Update waveform |
| `onRemoteAudioLevel` | Level, participant | Update bot indicator |
| `onMetrics` | Performance data | Log/display stats |

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:78-188](), [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:137-237]()

---

## Bot Runner Implementation

### Asynchronous Bot Execution

The bot runner spawns a background task that:

1. **Joins the Daily room** using the DailyTransport
2. **Initializes the pipeline** with all configured services
3. **Processes frames** in an event loop
4. **Handles errors** and reconnection attempts
5. **Cleans up** on disconnection

```mermaid
graph TB
    subgraph "Bot Runner Task"
        Join["Join Daily Room"]
        Init["Initialize Pipeline"]
        Loop["Event Loop<br/>Process Frames"]
        Error["Error Handler"]
        Cleanup["Cleanup Resources"]
    end
    
    Join --> Init
    Init --> Loop
    Loop -->|"Exception"| Error
    Error -->|"Recoverable"| Loop
    Error -->|"Fatal"| Cleanup
    Loop -->|"Disconnect event"| Cleanup
    Cleanup --> End["Task Complete"]
```

### Frame Processing Pipeline

Audio and control frames flow through the pipeline:

| Frame Type | Direction | Processing |
|------------|-----------|------------|
| Audio Input | Transport → STT | Converted to text transcripts |
| Transcript | STT → LLM | Appended to context |
| LLM Response | LLM → TTS | Synthesized to audio |
| Audio Output | TTS → Transport | Sent to client |
| Control Frames | Bidirectional | State management, metrics |

**Sources:** High-level architecture diagrams (Diagram 2, Diagram 5)

---

## Transport Configuration

### DailyTransport Parameters

The `DailyTransport` is configured with:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `room_url` | string | Daily.co room to join |
| `token` | string | Authentication token |
| `bot_name` | string | Display name in room |
| `audio_in_enabled` | boolean | Enable microphone input |
| `audio_out_enabled` | boolean | Enable speaker output |
| `transcription_enabled` | boolean | Enable Daily transcription |
| `vad_enabled` | boolean | Enable voice activity detection |

### Audio Configuration

Audio settings for optimal voice quality:

| Setting | Value | Rationale |
|---------|-------|-----------|
| Sample rate | 16kHz | Balance quality/bandwidth |
| Channels | 1 (mono) | Voice is mono source |
| Format | PCM16 | Standard for STT services |
| Frame duration | 20ms | Low latency for conversation |

**Sources:** High-level architecture diagram (Diagram 2)

---

## Error Handling and Recovery

### Error Propagation

```mermaid
graph LR
    subgraph "Error Handling"
        ServiceError["Service API Error"]
        PipelineError["Pipeline Error"]
        TransportError["Transport Error"]
    end
    
    subgraph "Error Handlers"
        Log["Log Error"]
        Notify["Notify Client"]
        Retry["Retry Logic"]
        Abort["Abort Connection"]
    end
    
    ServiceError --> Log
    PipelineError --> Log
    TransportError --> Log
    
    Log --> Notify
    Notify --> Retry
    Retry -->|"Max retries"| Abort
    Retry -->|"Success"| Resume["Resume Pipeline"]
```

### Common Error Scenarios

| Error Type | Client Notification | Recovery Strategy |
|------------|---------------------|-------------------|
| API key invalid | `onBackendError` | Log error, disconnect |
| Rate limit exceeded | `onBackendError` | Exponential backoff |
| Network timeout | Connection state change | Auto-reconnect |
| STT service failure | `onError` | Skip frame, continue |
| LLM timeout | `onError` | Retry with timeout increase |
| TTS failure | `onError` | Send text-only response |

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:83-89](), [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift:201-206]()

---

## Deployment Patterns

### Local Development

For local testing:
- Server runs on `localhost:7860`
- Uses `ngrok` for public HTTPS endpoint (required by Daily.co)
- Loads environment variables from `.env` file

### Production Deployment

Production options:
- **Pipecat Cloud**: Containerized deployment with managed infrastructure
- **AWS/GCP/Azure**: Custom VM or container deployment
- **Serverless**: Function-based invocation (with cold start considerations)

**Sources:** High-level architecture diagram (Diagram 3), Configuration diagram (Diagram 6)

---

## Configuration File Structure

### Environment Variables Template

The server requires the following environment configuration:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DAILY_API_KEY` | Yes | - | Daily.co account API key |
| `DEEPGRAM_API_KEY` | Yes | - | Deepgram STT service key |
| `OPENAI_API_KEY` | Yes* | - | OpenAI LLM service key |
| `GOOGLE_API_KEY` | Yes* | - | Google Gemini LLM key |
| `CARTESIA_API_KEY` | Yes | - | Cartesia TTS service key |
| `HOST` | No | `0.0.0.0` | FastAPI bind address |
| `PORT` | No | `7860` | FastAPI listen port |

*Either OpenAI or Google API key required

**Sources:** Configuration diagram (Diagram 6), [.gitignore:29-30]()

---

## Integration Points

### Client Connection Flow

The complete connection sequence from client perspective:

```mermaid
sequenceDiagram
    participant Client
    participant Server as "/start Endpoint"
    participant Bot as "Bot Pipeline"
    participant Services as "AI Services"
    
    Client->>Server: POST /start
    Server->>Server: Create Daily room
    Server->>Bot: Spawn bot runner
    Bot->>Services: Initialize STT/LLM/TTS
    Server-->>Client: room_url, token
    
    Client->>Bot: Connect WebRTC
    Bot-->>Client: onConnected
    Bot-->>Client: onBotReady
    
    Client->>Bot: Audio input
    Bot->>Services: STT request
    Services-->>Bot: Transcript
    Bot-->>Client: onUserTranscript
    
    Bot->>Services: LLM request
    Services-->>Bot: Response text
    Bot-->>Client: onBotTranscript
    
    Bot->>Services: TTS request
    Services-->>Bot: Audio output
    Bot-->>Client: Audio stream
    Bot-->>Client: onBotStartedSpeaking
    Bot-->>Client: onBotStoppedSpeaking
    
    Client->>Bot: Disconnect
    Bot->>Bot: Cleanup
    Bot-->>Client: onDisconnected
```

**Sources:** [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt:62-206](), High-level architecture diagram (Diagram 5)

---

## Summary

The Simple Chatbot server implementation provides:

1. **FastAPI endpoint** (`/start`) for client initialization
2. **Daily.co room management** for WebRTC connectivity
3. **Pipecat pipeline** with STT → LLM → TTS processing
4. **Event-driven architecture** for real-time client updates
5. **Error handling** with graceful degradation
6. **Flexible deployment** options (local, cloud, containerized)

The server acts as the orchestration layer that connects clients to AI services, manages conversation state, and ensures reliable real-time voice interactions.

**Sources:** All diagrams and client code files referenced throughout this document

---

# Page: Configuration and Dependencies

# Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [simple-chatbot/client/android/gradle/libs.versions.toml](simple-chatbot/client/android/gradle/libs.versions.toml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ChatHistoryElement.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/VoiceClientManager.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallFooter.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/InCallLayout.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/UserCamButton.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Color.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Color.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Type.kt](simple-chatbot/client/android/simple-chatbot-client/src/main/java/ai/pipecat/simple_chatbot_client/ui/theme/Type.kt)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/send.xml](simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/send.xml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/three_dots.xml](simple-chatbot/client/android/simple-chatbot-client/src/main/res/drawable/three_dots.xml)
- [simple-chatbot/client/android/simple-chatbot-client/src/main/res/font/robotomono.ttf](simple-chatbot/client/android/simple-chatbot-client/src/main/res/font/robotomono.ttf)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.pbxproj)
- [simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](simple-chatbot/client/ios/SimpleChatbot.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift](simple-chatbot/client/ios/SimpleChatbot/model/CallContainerModel.swift)
- [simple-chatbot/client/react-native/app.json](simple-chatbot/client/react-native/app.json)
- [simple-chatbot/client/react-native/env.example](simple-chatbot/client/react-native/env.example)
- [simple-chatbot/client/react-native/package.json](simple-chatbot/client/react-native/package.json)
- [simple-chatbot/client/react-native/src/components/MicrophoneView.tsx](simple-chatbot/client/react-native/src/components/MicrophoneView.tsx)
- [simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx](simple-chatbot/client/react-native/src/context/VoiceClientContext.tsx)
- [simple-chatbot/client/react-native/src/settings/SettingsManager.ts](simple-chatbot/client/react-native/src/settings/SettingsManager.ts)
- [simple-chatbot/client/react-native/src/theme/Colors.ts](simple-chatbot/client/react-native/src/theme/Colors.ts)
- [simple-chatbot/client/react-native/src/views/MeetingView.tsx](simple-chatbot/client/react-native/src/views/MeetingView.tsx)
- [simple-chatbot/client/react-native/yarn.lock](simple-chatbot/client/react-native/yarn.lock)

</details>



This document covers the configuration setup and dependency management for the simple-chatbot example. It details the required environment variables, API keys, Python dependencies, and bot implementation options needed to run the server-side components.

For information about the server implementation details, see [Server Implementation](#2.1.1). For client-side setup, see [Client Applications](#2.1.2). For broader environment setup across all examples, see [Environment Variables and API Keys](#4.2).

## Configuration Overview

The simple-chatbot example requires configuration for multiple external services and bot implementation selection. The configuration is managed through environment variables that specify API credentials and operational parameters.

## Dependency Architecture

The simple-chatbot server relies on the Pipecat framework with multiple optional service integrations:

```mermaid
graph TB
    subgraph "simple-chatbot Dependencies"
        PipecatCore["pipecat-ai>=0.0.77"]
        
        subgraph "Service Integrations"
            DailyExtra["[daily]<br/>Daily.co transport"]
            OpenAIExtra["[openai]<br/>OpenAI LLM/STT"]
            GoogleExtra["[google]<br/>Gemini integration"]
            ElevenLabsExtra["[elevenlabs]<br/>TTS service"]
            SileroExtra["[silero]<br/>VAD/local TTS"]
            RunnerExtra["[runner]<br/>Development tools"]
        end
        
        subgraph "External Services"
            DailyAPI["Daily.co API"]
            OpenAIAPI["OpenAI API"]
            GeminiAPI["Google Gemini API"]
            ElevenLabsAPI["ElevenLabs API"]
        end
    end
    
    PipecatCore --> DailyExtra
    PipecatCore --> OpenAIExtra
    PipecatCore --> GoogleExtra
    PipecatCore --> ElevenLabsExtra
    PipecatCore --> SileroExtra
    PipecatCore --> RunnerExtra
    
    DailyExtra -.-> DailyAPI
    OpenAIExtra -.-> OpenAIAPI
    GoogleExtra -.-> GeminiAPI
    ElevenLabsExtra -.-> ElevenLabsAPI
```

Sources: [simple-chatbot/server/requirements.txt:1]()

## Environment Variables Configuration

The configuration system uses environment variables to manage API credentials and bot behavior:

```mermaid
graph LR
    subgraph "Environment Configuration"
        EnvFile[".env file"]
        
        subgraph "Daily Transport Config"
            DAILY_SAMPLE_ROOM_URL["DAILY_SAMPLE_ROOM_URL"]
            DAILY_SAMPLE_ROOM_TOKEN["DAILY_SAMPLE_ROOM_TOKEN"]
            DAILY_API_KEY["DAILY_API_KEY"]
        end
        
        subgraph "AI Service APIs"
            OPENAI_API_KEY["OPENAI_API_KEY"]
            GOOGLE_API_KEY["GOOGLE_API_KEY"]
            ELEVENLABS_API_KEY["ELEVENLABS_API_KEY"]
        end
        
        subgraph "Bot Selection"
            BOT_IMPLEMENTATION["BOT_IMPLEMENTATION"]
        end
        
        subgraph "Bot Implementations"
            OpenAIBot["'openai' bot"]
            GeminiBot["'gemini' bot"]
        end
    end
    
    EnvFile --> DAILY_SAMPLE_ROOM_URL
    EnvFile --> DAILY_SAMPLE_ROOM_TOKEN
    EnvFile --> DAILY_API_KEY
    EnvFile --> OPENAI_API_KEY
    EnvFile --> GOOGLE_API_KEY
    EnvFile --> ELEVENLABS_API_KEY
    EnvFile --> BOT_IMPLEMENTATION
    
    BOT_IMPLEMENTATION --> OpenAIBot
    BOT_IMPLEMENTATION --> GeminiBot
    
    DAILY_API_KEY --> OpenAIBot
    DAILY_API_KEY --> GeminiBot
    OPENAI_API_KEY --> OpenAIBot
    GOOGLE_API_KEY --> GeminiBot
    ELEVENLABS_API_KEY --> OpenAIBot
    ELEVENLABS_API_KEY --> GeminiBot
```

Sources: [simple-chatbot/server/env.example:1-7]()

### Required Environment Variables

| Variable | Purpose | Required For | Example Value |
|----------|---------|--------------|---------------|
| `DAILY_API_KEY` | Daily.co service authentication | All bots | `7df...` |
| `OPENAI_API_KEY` | OpenAI service access | OpenAI bot | `sk-PL...` |
| `GOOGLE_API_KEY` | Google Gemini service access | Gemini bot | `AIza...` |
| `ELEVENLABS_API_KEY` | ElevenLabs TTS service | Both bots | `aeb...` |
| `BOT_IMPLEMENTATION` | Bot type selection | Bot selection | `'openai'` or `'gemini'` |

### Optional Environment Variables

| Variable | Purpose | Default Behavior |
|----------|---------|------------------|
| `DAILY_SAMPLE_ROOM_URL` | Fixed room for development | Creates new room per session |
| `DAILY_SAMPLE_ROOM_TOKEN` | Room access token | Uses room without token |

Sources: [simple-chatbot/server/env.example:1-7]()

## Python Dependencies

The server requires a single primary dependency with multiple service extras:

### Core Dependency

```
pipecat-ai[daily,elevenlabs,openai,silero,google,runner]>=0.0.77
```

### Service Extras Breakdown

| Extra | Services Enabled | Used For |
|-------|------------------|----------|
| `daily` | Daily.co transport | WebRTC transport layer |
| `elevenlabs` | ElevenLabs TTS | Text-to-speech synthesis |
| `openai` | OpenAI API client | LLM, STT via GPT and Whisper |
| `silero` | Silero VAD/TTS | Voice activity detection |
| `google` | Google AI services | Gemini Live API integration |
| `runner` | Development tools | Local development utilities |

Sources: [simple-chatbot/server/requirements.txt:1]()

## Bot Implementation Selection

The `BOT_IMPLEMENTATION` environment variable controls which AI backend is used:

```mermaid
graph TD
    subgraph "Bot Selection Flow"
        BotImpl["BOT_IMPLEMENTATION env var"]
        
        subgraph "OpenAI Implementation"
            OpenAIChoice["'openai'"]
            OpenAIServices["OpenAI GPT-4<br/>OpenAI Whisper STT<br/>ElevenLabs TTS"]
        end
        
        subgraph "Gemini Implementation"
            GeminiChoice["'gemini'"]
            GeminiServices["Google Gemini Live<br/>Built-in STT/TTS"]
        end
        
        subgraph "Required APIs"
            OpenAIAPIs["OPENAI_API_KEY<br/>ELEVENLABS_API_KEY<br/>DAILY_API_KEY"]
            GeminiAPIs["GOOGLE_API_KEY<br/>DAILY_API_KEY"]
        end
    end
    
    BotImpl --> OpenAIChoice
    BotImpl --> GeminiChoice
    
    OpenAIChoice --> OpenAIServices
    GeminiChoice --> GeminiServices
    
    OpenAIServices --> OpenAIAPIs
    GeminiServices --> GeminiAPIs
```

### Implementation Options

- **`'openai'`**: Uses OpenAI GPT-4 for language modeling, OpenAI Whisper for speech-to-text, and ElevenLabs for text-to-speech
- **`'gemini'`**: Uses Google Gemini Live API with integrated speech-to-text and text-to-speech capabilities

Sources: [simple-chatbot/server/env.example:7]()

## Setup Verification

To verify proper configuration, ensure all required environment variables are set based on your chosen bot implementation:

### For OpenAI Bot
- `DAILY_API_KEY`
- `OPENAI_API_KEY` 
- `ELEVENLABS_API_KEY`
- `BOT_IMPLEMENTATION='openai'`

### For Gemini Bot
- `DAILY_API_KEY`
- `GOOGLE_API_KEY`
- `BOT_IMPLEMENTATION='gemini'`

The server will fail to start if required API keys for the selected implementation are missing.

Sources: [simple-chatbot/server/env.example:1-7]()

---

# Page: Telephony Examples

# Telephony Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [phone-chatbot/daily-pstn-dial-in/Dockerfile](phone-chatbot/daily-pstn-dial-in/Dockerfile)
- [phone-chatbot/daily-pstn-dial-in/README.md](phone-chatbot/daily-pstn-dial-in/README.md)
- [phone-chatbot/daily-pstn-dial-in/bot.py](phone-chatbot/daily-pstn-dial-in/bot.py)
- [phone-chatbot/daily-pstn-dial-in/env.example](phone-chatbot/daily-pstn-dial-in/env.example)
- [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml](phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml)
- [phone-chatbot/daily-pstn-dial-in/pyproject.toml](phone-chatbot/daily-pstn-dial-in/pyproject.toml)
- [twilio-chatbot/inbound/Dockerfile](twilio-chatbot/inbound/Dockerfile)
- [twilio-chatbot/inbound/README.md](twilio-chatbot/inbound/README.md)
- [twilio-chatbot/inbound/bot.py](twilio-chatbot/inbound/bot.py)
- [twilio-chatbot/inbound/env.example](twilio-chatbot/inbound/env.example)
- [twilio-chatbot/inbound/pcc-deploy.toml](twilio-chatbot/inbound/pcc-deploy.toml)
- [twilio-chatbot/inbound/pyproject.toml](twilio-chatbot/inbound/pyproject.toml)
- [twilio-chatbot/outbound/Dockerfile](twilio-chatbot/outbound/Dockerfile)
- [twilio-chatbot/outbound/README.md](twilio-chatbot/outbound/README.md)
- [twilio-chatbot/outbound/bot.py](twilio-chatbot/outbound/bot.py)
- [twilio-chatbot/outbound/env.example](twilio-chatbot/outbound/env.example)
- [twilio-chatbot/outbound/pcc-deploy.toml](twilio-chatbot/outbound/pcc-deploy.toml)
- [twilio-chatbot/outbound/pyproject.toml](twilio-chatbot/outbound/pyproject.toml)
- [twilio-chatbot/outbound/server.py](twilio-chatbot/outbound/server.py)
- [twilio-chatbot/outbound/server_utils.py](twilio-chatbot/outbound/server_utils.py)

</details>



This page provides an overview of the telephony integration examples that demonstrate how to build voice AI applications over traditional phone networks (PSTN). These examples show three distinct approaches to handling phone calls: receiving inbound calls via Twilio, making outbound calls via Twilio, and receiving calls through Daily's PSTN capabilities.

For multi-platform client examples using WebRTC, see [Simple Chatbot Example](#2). For cloud deployment patterns, see [Cloud Deployment Examples](#4).

## Overview of Telephony Integration Types

The repository contains three telephony examples, each demonstrating a different integration pattern:

| Example | Direction | Transport | Primary Use Case |
|---------|-----------|-----------|------------------|
| **Twilio Inbound** | Inbound | Twilio Media Streams → FastAPI WebSocket | Customer support hotlines, IVR systems |
| **Twilio Outbound** | Outbound | FastAPI server initiates call → Twilio Media Streams | Appointment reminders, surveys, proactive notifications |
| **Daily PSTN Dial-in** | Inbound | Daily telephony → Daily room with SIP | Conference lines, dial-in meetings |

Sources: [twilio-chatbot/inbound/README.md:1-24](), [twilio-chatbot/outbound/README.md:1-22](), [phone-chatbot/daily-pstn-dial-in/README.md:1-14]()

## Common Architecture Patterns

All telephony examples share a common Pipecat pipeline structure but differ in their transport and call initiation mechanisms:

### Telephony Call Flow Comparison

```mermaid
graph TB
    subgraph "Twilio Inbound Flow"
        TI1["Caller dials<br/>Twilio number"]
        TI2["Twilio fetches TwiML<br/>from TwiML Bin"]
        TI3["TwiML instructs:<br/>Connect to WebSocket"]
        TI4["Twilio Media Streams<br/>establishes WebSocket"]
        TI5["bot.py (FastAPIWebsocketTransport)<br/>handles call"]
        
        TI1 --> TI2
        TI2 --> TI3
        TI3 --> TI4
        TI4 --> TI5
    end
    
    subgraph "Twilio Outbound Flow"
        TO1["POST /dialout<br/>with to_number"]
        TO2["server.py calls<br/>Twilio REST API"]
        TO3["Twilio initiates call<br/>to recipient"]
        TO4["Twilio fetches TwiML<br/>from POST /twiml"]
        TO5["TwiML instructs:<br/>Connect to WebSocket"]
        TO6["Twilio Media Streams<br/>establishes WebSocket"]
        TO7["bot.py (FastAPIWebsocketTransport)<br/>handles call"]
        
        TO1 --> TO2
        TO2 --> TO3
        TO3 --> TO4
        TO4 --> TO5
        TO5 --> TO6
        TO6 --> TO7
    end
    
    subgraph "Daily PSTN Flow"
        DP1["Caller dials<br/>Daily number"]
        DP2["Daily calls webhook<br/>/daily-dialin-webhook"]
        DP3["Webhook creates<br/>Daily room with SIP"]
        DP4["Caller on hold<br/>with music"]
        DP5["bot.py (DailyTransport)<br/>joins room"]
        DP6["Daily forwards call<br/>to room"]
        
        DP1 --> DP2
        DP2 --> DP3
        DP3 --> DP4
        DP4 --> DP5
        DP5 --> DP6
    end
```

Sources: [twilio-chatbot/inbound/README.md:16-23](), [twilio-chatbot/outbound/README.md:6-15](), [phone-chatbot/daily-pstn-dial-in/README.md:6-14]()

## Pipeline Configuration for Telephony

All telephony examples use specialized pipeline configurations optimized for phone networks:

### Audio Sample Rate

Telephony networks use 8 kHz audio sampling, which all examples configure explicitly:

```python
PipelineParams(
    audio_in_sample_rate=8000,
    audio_out_sample_rate=8000,
    enable_metrics=True,
    enable_usage_metrics=True,
)
```

This contrasts with WebRTC examples that typically use 16 kHz or higher.

Sources: [twilio-chatbot/inbound/bot.py:138-144](), [twilio-chatbot/outbound/bot.py:73-79](), [phone-chatbot/daily-pstn-dial-in/bot.py:84-92]()

### Standard Pipeline Structure

All telephony examples follow the same pipeline pattern:

```mermaid
graph LR
    A["transport.input()"] --> B["DeepgramSTTService"]
    B --> C["LLMContextAggregatorPair.user()"]
    C --> D["LLM Service<br/>(OpenAI/Google)"]
    D --> E["CartesiaTTSService"]
    E --> F["transport.output()"]
    F --> G["LLMContextAggregatorPair.assistant()"]
```

Sources: [twilio-chatbot/inbound/bot.py:124-135](), [twilio-chatbot/outbound/bot.py:60-69](), [phone-chatbot/daily-pstn-dial-in/bot.py:72-82]()

## Transport Layer Components

### Twilio Examples: TwilioFrameSerializer

Both Twilio examples use `TwilioFrameSerializer` to handle Twilio's Media Streams protocol:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `TwilioFrameSerializer` | Serializes/deserializes audio frames for Twilio's WebSocket protocol | `stream_sid`, `call_sid`, `account_sid`, `auth_token` |
| `FastAPIWebsocketTransport` | WebSocket transport for Twilio Media Streams | `audio_in_enabled`, `audio_out_enabled`, `add_wav_header=False` |
| `SileroVADAnalyzer` | Voice activity detection for interruption handling | Default parameters |

The serializer initialization pattern:

```python
serializer = TwilioFrameSerializer(
    stream_sid=call_data["stream_id"],
    call_sid=call_data["call_id"],
    account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
    auth_token=os.getenv("TWILIO_AUTH_TOKEN", ""),
)
```

Sources: [twilio-chatbot/inbound/bot.py:184-189](), [twilio-chatbot/outbound/bot.py:111-116]()

### Daily PSTN Example: DailyDialinSettings

The Daily PSTN example uses `DailyDialinSettings` to configure SIP dial-in capabilities:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `DailyDialinSettings` | Configures Daily's SIP dial-in integration | `call_id`, `call_domain` |
| `DailyTransport` | WebRTC transport with dial-in support | `api_key`, `api_url`, `dialin_settings` |
| `DailyDialinRequest` | Type-safe representation of dial-in webhook data | `dialin_settings`, `daily_api_key`, `daily_api_url` |

The dial-in configuration pattern:

```python
request = DailyDialinRequest.model_validate(runner_args.body)

daily_dialin_settings = DailyDialinSettings(
    call_id=request.dialin_settings.call_id,
    call_domain=request.dialin_settings.call_domain,
)

transport = DailyTransport(
    runner_args.room_url,
    runner_args.token,
    "Daily PSTN Dial-in Bot",
    params=DailyParams(
        api_key=request.daily_api_key,
        api_url=request.daily_api_url,
        dialin_settings=daily_dialin_settings,
        # ... additional params
    ),
)
```

Sources: [phone-chatbot/daily-pstn-dial-in/bot.py:129-150]()

## Call Metadata and Personalization

All telephony examples provide access to call metadata that can be used to personalize conversations:

### Twilio Inbound: REST API Lookup

The inbound example demonstrates fetching call information via Twilio's REST API:

```python
async def get_call_info(call_sid: str) -> dict:
    """Fetch call information from Twilio REST API"""
    # Returns: from_number, to_number, status, etc.
```

This allows looking up customer information based on the caller's phone number.

Sources: [twilio-chatbot/inbound/bot.py:40-80](), [twilio-chatbot/inbound/bot.py:177-182]()

### Twilio Outbound: TwiML Parameters

The outbound example passes call metadata via TwiML stream parameters:

```python
# In server_utils.py generate_twiml():
stream.parameter(name="to_number", value=twiml_request.to_number)
stream.parameter(name="from_number", value=twiml_request.from_number)

# In bot.py:
body_data = call_data.get("body", {})
to_number = body_data.get("to_number")
from_number = body_data.get("from_number")
```

Sources: [twilio-chatbot/outbound/server_utils.py:189-192](), [twilio-chatbot/outbound/bot.py:105-109]()

### Daily PSTN: Dial-in Request

The Daily example receives caller information in the dial-in webhook request:

```python
request = DailyDialinRequest.model_validate(runner_args.body)
if request.dialin_settings.From:
    logger.info(f"Handling call from: {request.dialin_settings.From}")
```

Sources: [phone-chatbot/daily-pstn-dial-in/bot.py:129-155]()

## Deployment Patterns

### Telephony Deployment Architecture

```mermaid
graph TB
    subgraph "Local Development"
        LD1["ngrok tunnel<br/>port 7860"]
        LD2["Local server<br/>bot.py + FastAPI"]
        LD3["TwiML Bin points to<br/>ngrok URL"]
        
        LD1 --> LD2
        LD3 -.configures.-> LD1
    end
    
    subgraph "Pipecat Cloud - Twilio"
        PC1["TwiML Bin<br/>wss://api.pipecat.daily.co/ws/twilio"]
        PC2["Pipecat Cloud<br/>WebSocket router"]
        PC3["Dockerized bot<br/>AGENT_NAME.ORGANIZATION_NAME"]
        PC4["Parameter:<br/>_pipecatCloudServiceHost"]
        
        PC1 --> PC4
        PC4 --> PC2
        PC2 --> PC3
    end
    
    subgraph "Pipecat Cloud - Daily PSTN"
        PD1["Daily phone number<br/>webhook config"]
        PD2["Pipecat Cloud<br/>/v1/public/webhooks/{org}/{agent}/dialin"]
        PD3["Pipecat Cloud<br/>creates Daily room"]
        PD4["Dockerized bot<br/>joins room"]
        
        PD1 --> PD2
        PD2 --> PD3
        PD3 --> PD4
    end
    
    subgraph "Hybrid - Outbound"
        HO1["server.py deployed<br/>on Cloud Run/EC2"]
        HO2["POST /dialout<br/>initiates call"]
        HO3["Twilio API<br/>makes call"]
        HO4["Bot on Pipecat Cloud<br/>or local server"]
        
        HO1 --> HO2
        HO2 --> HO3
        HO3 --> HO4
    end
```

Sources: [twilio-chatbot/inbound/README.md:79-117](), [twilio-chatbot/inbound/README.md:134-165](), [twilio-chatbot/outbound/README.md:129-161](), [phone-chatbot/daily-pstn-dial-in/README.md:119-142]()

### Key Deployment Differences

| Aspect | Twilio Inbound/Outbound | Daily PSTN |
|--------|-------------------------|------------|
| **Local Testing** | ngrok + TwiML Bin configuration | ngrok + webhook endpoint |
| **Production Bot** | Pipecat Cloud or self-hosted | Pipecat Cloud or self-hosted |
| **Production Server** | Outbound needs separate server deployment | Webhook handled by Pipecat Cloud |
| **Configuration** | `_pipecatCloudServiceHost` parameter in TwiML | Webhook URL in Daily phone number config |
| **Transport Setup** | `parse_telephony_websocket()` detects Twilio | `DailyDialinRequest` from runner args |

Sources: [twilio-chatbot/inbound/README.md:64-80](), [twilio-chatbot/outbound/README.md:66-80](), [phone-chatbot/daily-pstn-dial-in/README.md:85-117]()

## Environment Configuration

All telephony examples require similar environment variables but with different platform-specific credentials:

### Common AI Service Keys

| Variable | Service | Used For |
|----------|---------|----------|
| `DEEPGRAM_API_KEY` | Deepgram | Speech-to-text (STT) |
| `CARTESIA_API_KEY` | Cartesia | Text-to-speech (TTS) |
| `OPENAI_API_KEY` or `GOOGLE_API_KEY` | OpenAI or Google | Language model (LLM) |

### Platform-Specific Credentials

**Twilio Examples:**
- `TWILIO_ACCOUNT_SID` - Account identifier
- `TWILIO_AUTH_TOKEN` - Authentication token
- `LOCAL_SERVER_URL` (outbound only) - ngrok or deployed server URL

**Daily PSTN Example:**
- `DAILY_API_KEY` - Daily API credentials

Sources: [twilio-chatbot/inbound/env.example:1-6](), [twilio-chatbot/outbound/env.example:1-14](), [phone-chatbot/daily-pstn-dial-in/env.example:1-7]()

## Event Handlers

All telephony examples implement event handlers to manage call lifecycle:

### Twilio Event Handlers

```python
@transport.event_handler("on_client_connected")
async def on_client_connected(transport, client):
    # Twilio inbound: Start recording and initiate conversation
    await audiobuffer.start_recording()
    messages.append({"role": "system", "content": "Please introduce yourself to the user."})
    await task.queue_frames([LLMRunFrame()])

@transport.event_handler("on_client_disconnected")
async def on_client_disconnected(transport, client):
    # Clean up and cancel task
    await task.cancel()
```

Sources: [twilio-chatbot/inbound/bot.py:147-157](), [twilio-chatbot/outbound/bot.py:82-90]()

### Daily PSTN Event Handlers

```python
@transport.event_handler("on_first_participant_joined")
async def on_first_participant_joined(transport, participant):
    logger.debug(f"First participant joined: {participant['id']}")
    await task.queue_frames([LLMRunFrame()])

@transport.event_handler("on_dialin_error")
async def on_dialin_error(transport, data):
    logger.error(f"Dial-in error: {data}")
    await task.cancel()
```

Sources: [phone-chatbot/daily-pstn-dial-in/bot.py:94-107]()

## Code Entity Reference

### Key Classes and Functions by Example

**Twilio Inbound ([twilio-chatbot/inbound/bot.py]()):
- `get_call_info()` [40-80]() - Fetches call metadata from Twilio REST API
- `run_bot()` [99-169]() - Main bot runtime with FastAPI WebSocket transport
- `bot()` [172-203]() - Entry point using Pipecat runner

**Twilio Outbound ([twilio-chatbot/outbound/]()):
- `server.py`:
  - `/dialout` endpoint [34-57]() - Initiates outbound call via Twilio API
  - `/twiml` endpoint [60-80]() - Generates TwiML for WebSocket connection
  - `/ws` endpoint [83-105]() - WebSocket handler for bot
- `server_utils.py`:
  - `DialoutRequest` [16-28]() - Request model for outbound calls
  - `make_twilio_call()` [88-122]() - Calls Twilio REST API
  - `generate_twiml()` [168-205]() - Creates TwiML with stream parameters
  - `get_websocket_url()` [145-165]() - Environment-aware URL generation
- `bot.py`:
  - `run_bot()` [36-94]() - Bot runtime implementation
  - `bot()` [97-131]() - Entry point with metadata extraction

**Daily PSTN ([phone-chatbot/daily-pstn-dial-in/bot.py]()):
- `run_bot()` [36-110]() - Bot runtime with Daily transport
- `bot()` [113-161]() - Entry point with dial-in request parsing

Sources: All file paths cited above

## Dependencies and Package Requirements

All telephony examples use the Pipecat framework with telephony-specific extensions:

### Common Dependencies

```toml
pipecat-ai[websocket,cartesia,deepgram,runner]>=0.0.91
```

### Platform-Specific Dependencies

**Twilio Examples:**
- `twilio` package for REST API calls (outbound only)
- `silero` for voice activity detection
- `google` or `openai` for LLM service

**Daily PSTN Example:**
- `pipecat-ai[daily,...]` for Daily transport
- `local-smart-turn-v3` for turn-taking analysis
- `openai` for LLM service

Sources: [twilio-chatbot/inbound/pyproject.toml:7-8](), [twilio-chatbot/outbound/pyproject.toml:7-11](), [phone-chatbot/daily-pstn-dial-in/pyproject.toml:6-9]()

---

# Page: Twilio Inbound Chatbot

# Twilio Inbound Chatbot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [twilio-chatbot/inbound/Dockerfile](twilio-chatbot/inbound/Dockerfile)
- [twilio-chatbot/inbound/README.md](twilio-chatbot/inbound/README.md)
- [twilio-chatbot/inbound/bot.py](twilio-chatbot/inbound/bot.py)
- [twilio-chatbot/inbound/env.example](twilio-chatbot/inbound/env.example)
- [twilio-chatbot/inbound/pcc-deploy.toml](twilio-chatbot/inbound/pcc-deploy.toml)
- [twilio-chatbot/inbound/pyproject.toml](twilio-chatbot/inbound/pyproject.toml)

</details>



This document covers the Twilio inbound call handling system that processes incoming phone calls through Twilio Media Streams and routes them to a Pipecat-based voice AI bot. The system accepts calls to a Twilio phone number, establishes a WebSocket connection for bidirectional audio streaming, and processes the conversation through Speech-to-Text, Language Model, and Text-to-Speech services.

For outbound calling where the bot initiates calls, see [Twilio Outbound Chatbot](#3.2). For other telephony integration approaches using Daily.co PSTN, see [Daily PSTN Dial-in](#3.3).

---

## System Architecture

The Twilio inbound chatbot operates as a WebSocket server that receives real-time audio streams from Twilio's Media Streams infrastructure. When a caller dials the configured Twilio phone number, Twilio executes a TwiML document that opens a WebSocket connection to the bot. The bot parses Twilio's WebSocket messages, extracts call metadata, and routes audio through a Pipecat pipeline for processing.

```mermaid
graph TB
    subgraph "Caller"
        Phone["Phone<br/>(PSTN/Mobile)"]
    end
    
    subgraph "Twilio Infrastructure"
        TwilioNumber["Twilio Phone Number"]
        TwiMLBin["TwiML Bin<br/>(XML Configuration)"]
        MediaStreams["Twilio Media Streams<br/>(WebSocket Protocol)"]
        RESTAPI["Twilio REST API<br/>(Call Information)"]
    end
    
    subgraph "Bot Server"
        WSEndpoint["WebSocket Endpoint<br/>/ws"]
        ParseTelephony["parse_telephony_websocket()<br/>Extract call_id, stream_id"]
        GetCallInfo["get_call_info()<br/>Fetch caller details"]
        Serializer["TwilioFrameSerializer<br/>Media Streams protocol"]
        Transport["FastAPIWebsocketTransport<br/>Audio I/O"]
    end
    
    subgraph "Pipecat Pipeline"
        STT["DeepgramSTTService<br/>8kHz audio"]
        LLM["GoogleLLMService<br/>Conversation logic"]
        TTS["CartesiaTTSService<br/>8kHz audio"]
        AudioBuffer["AudioBufferProcessor<br/>Record conversation"]
    end
    
    Phone -->|"Dial"| TwilioNumber
    TwilioNumber -->|"Execute TwiML"| TwiMLBin
    TwiMLBin -->|"Open WebSocket"| MediaStreams
    MediaStreams <==>|"wss://"| WSEndpoint
    WSEndpoint --> ParseTelephony
    ParseTelephony -->|"call_id"| GetCallInfo
    GetCallInfo -.->|"HTTP Request"| RESTAPI
    ParseTelephony --> Serializer
    Serializer --> Transport
    
    Transport -->|"Input audio"| STT
    STT --> LLM
    LLM --> TTS
    TTS -->|"Output audio"| Transport
    Transport --> AudioBuffer
```

**Sources:** [twilio-chatbot/inbound/bot.py:1-209](), [twilio-chatbot/inbound/README.md:16-24]()

---

## WebSocket Connection and Message Parsing

The bot receives WebSocket connections at the `/ws` endpoint, which is handled by the Pipecat runner framework. Twilio sends WebSocket messages containing call metadata and audio data in a specific format that must be parsed before the pipeline can process it.

### Connection Initialization

When a WebSocket connection is established, the `bot()` function receives `RunnerArguments` containing the websocket object. The function calls `parse_telephony_websocket()` to extract Twilio-specific metadata from the initial connection messages.

| Step | Function/Class | Purpose |
|------|---------------|---------|
| 1 | `bot(runner_args: RunnerArguments)` | Entry point for WebSocket connection |
| 2 | `parse_telephony_websocket(runner_args.websocket)` | Parse Twilio connection messages |
| 3 | Extract `call_data` dictionary | Contains `stream_id` and `call_id` |
| 4 | `get_call_info(call_data["call_id"])` | Fetch caller details from REST API |
| 5 | Create `TwilioFrameSerializer` | Configure Media Streams protocol handler |
| 6 | Create `FastAPIWebsocketTransport` | Initialize bidirectional audio transport |

The `call_data` dictionary extracted from `parse_telephony_websocket()` contains:
- `stream_id`: Unique identifier for the Media Streams connection
- `call_id`: Twilio Call SID for REST API lookups

**Sources:** [twilio-chatbot/inbound/bot.py:172-202]()

---

## TwiML Configuration

TwiML (Twilio Markup Language) XML documents control how Twilio handles incoming calls. The `<Connect>` and `<Stream>` verbs establish a WebSocket connection to the bot server.

### Local Development TwiML

For local development with ngrok tunneling:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Connect>
    <Stream url="wss://your-url.ngrok.io/ws" />
  </Connect>
</Response>
```

The `url` attribute points directly to the ngrok tunnel URL, which forwards to the local development server running on port 7860.

### Production TwiML with Pipecat Cloud

For production deployment using Pipecat Cloud:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Connect>
    <Stream url="wss://api.pipecat.daily.co/ws/twilio">
      <Parameter name="_pipecatCloudServiceHost"
         value="AGENT_NAME.ORGANIZATION_NAME"/>
    </Stream>
  </Connect>
</Response>
```

The production configuration routes through Pipecat Cloud's infrastructure using:
- `url="wss://api.pipecat.daily.co/ws/twilio"`: Pipecat Cloud's Twilio endpoint
- `_pipecatCloudServiceHost` parameter: Specifies deployed agent name and organization

```mermaid
graph LR
    subgraph "Local Development"
        TwiML1["TwiML Bin<br/>&lt;Stream url='ngrok.io/ws'&gt;"]
        Ngrok["ngrok tunnel<br/>:7860"]
        LocalBot["bot.py<br/>localhost:7860"]
    end
    
    subgraph "Production"
        TwiML2["TwiML Bin<br/>&lt;Stream url='api.pipecat.daily.co'&gt;<br/>&lt;Parameter name='_pipecatCloudServiceHost'&gt;"]
        CloudAPI["Pipecat Cloud API<br/>api.pipecat.daily.co"]
        CloudBot["Deployed Agent<br/>AGENT_NAME.ORGANIZATION_NAME"]
    end
    
    TwiML1 --> Ngrok
    Ngrok --> LocalBot
    
    TwiML2 --> CloudAPI
    CloudAPI --> CloudBot
```

**Sources:** [twilio-chatbot/inbound/README.md:92-107](), [twilio-chatbot/inbound/README.md:141-162]()

---

## Twilio Frame Serializer

The `TwilioFrameSerializer` handles the Twilio Media Streams protocol, which uses a specific JSON message format for audio data exchange. This serializer converts between Twilio's message format and Pipecat's internal frame representation.

### Initialization Parameters

The serializer is created with metadata extracted from the WebSocket connection:

```python
serializer = TwilioFrameSerializer(
    stream_sid=call_data["stream_id"],
    call_sid=call_data["call_id"],
    account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
    auth_token=os.getenv("TWILIO_AUTH_TOKEN", "")
)
```

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `stream_sid` | `call_data["stream_id"]` | Media Streams connection identifier |
| `call_sid` | `call_data["call_id"]` | Twilio Call SID for the active call |
| `account_sid` | Environment variable | Twilio account identifier |
| `auth_token` | Environment variable | Twilio authentication token |

The serializer is passed to `FastAPIWebsocketTransport` via the `params.serializer` parameter, enabling it to decode incoming Twilio audio messages and encode outgoing audio for transmission back to the caller.

**Sources:** [twilio-chatbot/inbound/bot.py:184-189]()

---

## Transport Configuration

The `FastAPIWebsocketTransport` manages bidirectional audio streaming over the WebSocket connection. It is configured with Twilio-specific parameters to handle the 8kHz sample rate used by Twilio Media Streams.

### Transport Parameters

```python
transport = FastAPIWebsocketTransport(
    websocket=runner_args.websocket,
    params=FastAPIWebsocketParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        add_wav_header=False,
        vad_analyzer=SileroVADAnalyzer(),
        serializer=serializer,
    ),
)
```

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `audio_in_enabled` | `True` | Enable incoming audio from caller |
| `audio_out_enabled` | `True` | Enable outgoing audio to caller |
| `add_wav_header` | `False` | Twilio handles raw audio, no WAV headers |
| `vad_analyzer` | `SileroVADAnalyzer()` | Voice activity detection for turn-taking |
| `serializer` | `TwilioFrameSerializer` | Twilio Media Streams protocol handler |

The transport is used in the pipeline as both input and output nodes, connecting the WebSocket to the processing stages.

**Sources:** [twilio-chatbot/inbound/bot.py:191-200]()

---

## Pipeline Structure

The Pipecat pipeline processes audio through a series of connected stages, from speech recognition through language model inference to speech synthesis.

```mermaid
graph LR
    Input["transport.input()<br/>Incoming audio frames<br/>8kHz Twilio audio"]
    STT["DeepgramSTTService<br/>Speech recognition"]
    UserAgg["context_aggregator.user()<br/>Add transcript to context"]
    LLM["GoogleLLMService<br/>Generate response"]
    TTS["CartesiaTTSService<br/>voice_id='71a7ad14...'<br/>8kHz output"]
    Output["transport.output()<br/>Outgoing audio frames"]
    Buffer["AudioBufferProcessor<br/>Record conversation"]
    AssistantAgg["context_aggregator.assistant()<br/>Add response to context"]
    
    Input --> STT
    STT --> UserAgg
    UserAgg --> LLM
    LLM --> TTS
    TTS --> Output
    Output --> Buffer
    Buffer --> AssistantAgg
```

### Pipeline Component Configuration

The pipeline is constructed with specific components for the telephony use case:

| Component | Configuration | Notes |
|-----------|--------------|-------|
| `DeepgramSTTService` | API key from environment | Handles 8kHz Twilio audio |
| `GoogleLLMService` | API key from environment | Teacher persona with short responses |
| `CartesiaTTSService` | `voice_id="71a7ad14-091c-4e8e-a314-022ece01c121"` | British Reading Lady voice |
| `LLMContextAggregatorPair` | Wraps `LLMContext` | Manages conversation history |
| `AudioBufferProcessor` | No buffer size limit | Records entire conversation |

### Pipeline Task Parameters

```python
task = PipelineTask(
    pipeline,
    params=PipelineParams(
        audio_in_sample_rate=8000,
        audio_out_sample_rate=8000,
        enable_metrics=True,
        enable_usage_metrics=True,
    ),
)
```

The 8kHz sample rate matches Twilio's Media Streams specification for µ-law encoded audio.

**Sources:** [twilio-chatbot/inbound/bot.py:99-145]()

---

## Call Information Retrieval

The `get_call_info()` function queries Twilio's REST API to fetch metadata about the active call, including the caller's phone number. This information can be used to personalize the bot's behavior based on caller identity.

### REST API Request Flow

```mermaid
sequenceDiagram
    participant Bot as "bot()<br/>Main function"
    participant GetInfo as "get_call_info()<br/>Function"
    participant HTTP as "aiohttp.ClientSession"
    participant Twilio as "Twilio REST API<br/>api.twilio.com"
    
    Bot->>GetInfo: Call with call_sid
    GetInfo->>GetInfo: Load TWILIO_ACCOUNT_SID<br/>Load TWILIO_AUTH_TOKEN
    GetInfo->>HTTP: Create session with BasicAuth
    HTTP->>Twilio: GET /Accounts/{account_sid}/Calls/{call_sid}.json
    Twilio-->>HTTP: JSON response with call data
    HTTP-->>GetInfo: Parse response
    GetInfo->>GetInfo: Extract from_number, to_number
    GetInfo-->>Bot: Return call_info dict
    Bot->>Bot: Log caller information<br/>Optionally personalize bot
```

### Call Information Structure

The `get_call_info()` function returns a dictionary with the following structure:

```python
{
    "from_number": "+1234567890",  # Caller's phone number
    "to_number": "+0987654321"     # Twilio number that was called
}
```

This information can be used to:
- Look up caller details in a customer database
- Personalize greetings based on caller identity
- Route calls to different bot configurations
- Log call metadata for analytics

**Sources:** [twilio-chatbot/inbound/bot.py:40-81](), [twilio-chatbot/inbound/bot.py:177-182]()

---

## Audio Recording

The `AudioBufferProcessor` captures all audio flowing through the pipeline, enabling conversation recording and analysis. The bot saves audio to WAV files upon disconnection.

### Recording Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Connected: on_client_connected
    Connected --> Recording: audiobuffer.start_recording()
    Recording --> Recording: Audio flows through pipeline
    Recording --> Saving: on_client_disconnected
    Saving --> FileWritten: save_audio()
    FileWritten --> [*]
    
    note right of Recording
        AudioBufferProcessor
        accumulates all audio
        in memory
    end note
    
    note right of Saving
        save_audio() writes
        WAV file with timestamp
        recording_YYYYMMDD_HHMMSS.wav
    end note
```

### Audio Buffer Configuration and Event Handlers

The `AudioBufferProcessor` is created without a buffer size limit, meaning it accumulates the entire conversation in memory:

```python
audiobuffer = AudioBufferProcessor()
```

Event handlers control the recording lifecycle:

```python
@transport.event_handler("on_client_connected")
async def on_client_connected(transport, client):
    await audiobuffer.start_recording()
    messages.append({"role": "system", "content": "Please introduce yourself to the user."})
    await task.queue_frames([LLMRunFrame()])

@audiobuffer.event_handler("on_audio_data")
async def on_audio_data(buffer, audio, sample_rate, num_channels):
    await save_audio(audio, sample_rate, num_channels)
```

The `save_audio()` function writes the buffered audio to a WAV file with 8kHz sample rate and 16-bit samples.

**Sources:** [twilio-chatbot/inbound/bot.py:122-122](), [twilio-chatbot/inbound/bot.py:147-161](), [twilio-chatbot/inbound/bot.py:83-96]()

---

## Event-Driven Control Flow

The bot uses Pipecat's event system to coordinate actions at connection lifecycle milestones. Event handlers respond to transport and processor events asynchronously.

### Event Handler Registration and Execution

| Event | Handler Location | Purpose |
|-------|-----------------|---------|
| `on_client_connected` | Transport event | Start audio recording, initiate greeting |
| `on_client_disconnected` | Transport event | Cancel pipeline task |
| `on_audio_data` | AudioBufferProcessor event | Save recorded conversation to file |

The `on_client_connected` handler performs two critical initialization steps:
1. Starts audio recording via `audiobuffer.start_recording()`
2. Triggers the bot's initial greeting by appending a system message and queueing an `LLMRunFrame`

The use of `LLMRunFrame` is essential—it signals the LLM service to generate a response based on the current context, even without user input. This enables the bot to proactively greet the caller.

**Sources:** [twilio-chatbot/inbound/bot.py:147-161]()

---

## Deployment Configuration

The inbound chatbot supports two deployment modes: local development with ngrok tunneling and production deployment to Pipecat Cloud.

### Local Development Configuration

Local development uses the Pipecat runner framework to start a FastAPI server:

```bash
uv run bot.py --transport twilio --proxy your_ngrok_url
```

| Command Argument | Purpose |
|-----------------|---------|
| `--transport twilio` | Initialize for Twilio WebSocket protocol |
| `--proxy your_ngrok_url` | Configure ngrok tunnel URL |

The runner starts a FastAPI server on port 7860 (default) that handles incoming WebSocket connections at `/ws`.

### Production Deployment

Production deployment requires building a Docker image and deploying to Pipecat Cloud:

**Dockerfile Configuration:**

The Dockerfile uses the `dailyco/pipecat-base:latest` image and installs dependencies via uv:

```dockerfile
FROM dailyco/pipecat-base:latest
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev
COPY ./bot.py bot.py
```

**Pipecat Cloud Configuration (pcc-deploy.toml):**

```toml
agent_name = "twilio-chatbot-dial-in"
image = "your_username/twilio-chatbot-dial-in:0.1"
image_credentials = "your_dockerhub_image_pull_secret"
secret_set = "twilio-chatbot"

[scaling]
min_agents = 1
```

| Configuration Key | Purpose |
|------------------|---------|
| `agent_name` | Identifier for the deployed agent |
| `image` | Docker image reference |
| `secret_set` | Name of secret set containing API keys |
| `min_agents` | Minimum number of agent instances |

**Sources:** [twilio-chatbot/inbound/README.md:79-124](), [twilio-chatbot/inbound/README.md:133-165](), [twilio-chatbot/inbound/Dockerfile:1-16](), [twilio-chatbot/inbound/pcc-deploy.toml:1-8]()

---

## Environment Variables and Dependencies

The bot requires API credentials for multiple services, configured via environment variables.

### Required Environment Variables

| Variable | Service | Purpose |
|----------|---------|---------|
| `GOOGLE_API_KEY` | Google AI | LLM inference (Gemini models) |
| `DEEPGRAM_API_KEY` | Deepgram | Speech-to-text transcription |
| `CARTESIA_API_KEY` | Cartesia | Text-to-speech synthesis |
| `TWILIO_ACCOUNT_SID` | Twilio | Account identifier for REST API |
| `TWILIO_AUTH_TOKEN` | Twilio | Authentication for REST API |

These are loaded from a `.env` file during local development via `python-dotenv`. In production, they are configured as a secret set in Pipecat Cloud.

### Python Dependencies

The project uses `pyproject.toml` to define dependencies:

```toml
[project]
requires-python = ">=3.10"
dependencies = [
  "pipecat-ai[websocket,cartesia,google,silero,deepgram,runner]>=0.0.91",
  "pipecatcloud>=0.2.7",
]
```

Key dependency extras:
- `[websocket]`: FastAPI WebSocket transport
- `[cartesia]`: Cartesia TTS integration
- `[google]`: Google LLM integration  
- `[silero]`: Silero VAD analyzer
- `[deepgram]`: Deepgram STT integration
- `[runner]`: Pipecat runner framework for development

**Sources:** [twilio-chatbot/inbound/env.example:1-6](), [twilio-chatbot/inbound/pyproject.toml:1-11]()

---

## Testing Without Phone Calls

The example includes test clients that simulate Twilio's WebSocket protocol, enabling automated testing without making actual phone calls. These clients are located in the `client/python` and `client/typescript` subdirectories.

The Python test client can be used for automated integration testing, while the TypeScript client provides a manual testing interface. Both clients implement the Twilio Media Streams WebSocket protocol, sending audio frames and receiving responses from the bot.

**Sources:** [twilio-chatbot/inbound/README.md:174-179]()

---

# Page: Twilio Outbound Chatbot

# Twilio Outbound Chatbot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [twilio-chatbot/outbound/Dockerfile](twilio-chatbot/outbound/Dockerfile)
- [twilio-chatbot/outbound/README.md](twilio-chatbot/outbound/README.md)
- [twilio-chatbot/outbound/bot.py](twilio-chatbot/outbound/bot.py)
- [twilio-chatbot/outbound/env.example](twilio-chatbot/outbound/env.example)
- [twilio-chatbot/outbound/pcc-deploy.toml](twilio-chatbot/outbound/pcc-deploy.toml)
- [twilio-chatbot/outbound/pyproject.toml](twilio-chatbot/outbound/pyproject.toml)
- [twilio-chatbot/outbound/server.py](twilio-chatbot/outbound/server.py)
- [twilio-chatbot/outbound/server_utils.py](twilio-chatbot/outbound/server_utils.py)

</details>



## Purpose and Scope

This document describes the Twilio Outbound Chatbot example, which demonstrates how to programmatically initiate phone calls using Twilio's REST API and handle conversations through Pipecat pipelines. The system consists of a FastAPI server that initiates calls and serves TwiML responses, and a bot that processes the voice conversation via Twilio Media Streams.

This example covers **outbound** calling scenarios where the bot initiates calls to phone numbers. For handling **inbound** calls where users dial into the bot, see [Twilio Inbound Chatbot](#3.1). For PSTN integration using Daily.co infrastructure, see [Daily PSTN Dial-in](#3.3).

## System Architecture

### High-Level Call Flow

```mermaid
graph TB
    Client["Client Application<br/>(curl/web interface)"]
    DialoutEP["POST /dialout<br/>FastAPI endpoint"]
    TwilioAPI["Twilio REST API<br/>calls.create()"]
    TwilioPhone["Twilio Phone Network"]
    Recipient["Recipient Phone"]
    
    TwimlEP["POST /twiml<br/>FastAPI endpoint"]
    WebSocketEP["WebSocket /ws<br/>FastAPI endpoint"]
    BotFunc["bot() function<br/>bot.py"]
    Pipeline["Pipecat Pipeline<br/>STT → LLM → TTS"]
    
    Client -->|"1. POST request<br/>{to_number, from_number}"| DialoutEP
    DialoutEP -->|"2. Initiate call"| TwilioAPI
    TwilioAPI -->|"3. Dial number"| TwilioPhone
    TwilioPhone -->|"4. Ring"| Recipient
    
    Recipient -->|"5. Answer"| TwilioPhone
    TwilioPhone -->|"6. Fetch TwiML"| TwimlEP
    TwimlEP -->|"7. TwiML with Stream URL"| TwilioPhone
    TwilioPhone -->|"8. WebSocket connection"| WebSocketEP
    WebSocketEP -->|"9. Accept & run bot"| BotFunc
    BotFunc -->|"10. Process conversation"| Pipeline
    Pipeline -->|"11. Audio stream"| TwilioPhone
    TwilioPhone -->|"12. Voice communication"| Recipient
```

**Diagram: Outbound Call Initiation and Connection Flow**

The system operates in three distinct phases: (1) **Call Initiation** where the `/dialout` endpoint triggers Twilio's REST API to place a call, (2) **TwiML Response** where Twilio fetches connection instructions from `/twiml` when the call is answered, and (3) **WebSocket Conversation** where audio streams through the Pipecat pipeline for real-time voice interaction.

Sources: [twilio-chatbot/outbound/server.py:1-113](), [twilio-chatbot/outbound/README.md:5-21]()

### Complete Call Sequence

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI Server<br/>server.py"
    participant Utils as "server_utils.py"
    participant TwilioAPI as "Twilio REST API"
    participant TwilioMS as "Twilio Media Streams"
    participant Bot as "bot.py"
    participant Pipeline as "Pipecat Pipeline"
    
    Note over Client,Pipeline: Phase 1: Call Initiation
    Client->>FastAPI: POST /dialout<br/>{to_number, from_number}
    FastAPI->>Utils: dialout_request_from_request()
    Utils-->>FastAPI: DialoutRequest
    FastAPI->>Utils: make_twilio_call(DialoutRequest)
    Utils->>TwilioAPI: client.calls.create(to, from, url)
    TwilioAPI-->>Utils: Call object with SID
    Utils-->>FastAPI: TwilioCallResult
    FastAPI-->>Client: DialoutResponse<br/>{call_sid, status, to_number}
    
    Note over Client,Pipeline: Phase 2: TwiML Generation
    TwilioAPI->>FastAPI: POST /twiml (form data: To, From)
    FastAPI->>Utils: parse_twiml_request()
    Utils-->>FastAPI: TwimlRequest
    FastAPI->>Utils: generate_twiml(TwimlRequest)
    Utils->>Utils: get_websocket_url()
    Utils->>Utils: Create VoiceResponse with Stream
    Utils-->>FastAPI: TwiML XML string
    FastAPI-->>TwilioAPI: HTMLResponse (TwiML)
    
    Note over Client,Pipeline: Phase 3: WebSocket Conversation
    TwilioMS->>FastAPI: WebSocket connection to /ws
    FastAPI->>FastAPI: websocket.accept()
    FastAPI->>Bot: bot(WebSocketRunnerArguments)
    Bot->>Bot: parse_telephony_websocket()
    Bot->>Bot: Extract to_number, from_number
    Bot->>Bot: Create TwilioFrameSerializer
    Bot->>Bot: Create FastAPIWebsocketTransport
    Bot->>Bot: run_bot(transport)
    Bot->>Pipeline: Create Pipeline with STT/LLM/TTS
    Bot->>Pipeline: PipelineRunner.run(task)
    
    loop Conversation
        TwilioMS->>Pipeline: Audio frames (μ-law)
        Pipeline->>Pipeline: STT → LLM → TTS
        Pipeline->>TwilioMS: Audio frames (μ-law)
    end
    
    TwilioMS->>Bot: Disconnect
    Bot->>Pipeline: task.cancel()
```

**Diagram: Complete Sequence from Call Initiation to Conversation**

This sequence shows all three phases in detail. The `/dialout` endpoint uses the `make_twilio_call()` function from `server_utils.py` to initiate calls. When answered, Twilio requests TwiML from `/twiml`, which calls `generate_twiml()` to produce XML containing the WebSocket URL. The WebSocket connection triggers the `bot()` function, which uses `parse_telephony_websocket()` to extract call metadata before setting up the pipeline.

Sources: [twilio-chatbot/outbound/server.py:34-106](), [twilio-chatbot/outbound/server_utils.py:88-206](), [twilio-chatbot/outbound/bot.py:97-131]()

## FastAPI Server Implementation

### Server Endpoints

The FastAPI application in `server.py` provides three HTTP endpoints:

| Endpoint | Method | Purpose | Request Format | Response Format |
|----------|--------|---------|----------------|-----------------|
| `/dialout` | POST | Initiates outbound call via Twilio API | JSON: `{to_number, from_number}` | JSON: `DialoutResponse` |
| `/twiml` | POST | Returns TwiML connection instructions | Form data: `To`, `From` | XML: TwiML response |
| `/ws` | WebSocket | Handles Twilio Media Streams connection | WebSocket upgrade | WebSocket frames |

Sources: [twilio-chatbot/outbound/server.py:34-106]()

### Call Initiation Endpoint

The `/dialout` endpoint at [server.py:34-57]() handles the initiation of outbound calls:

```mermaid
graph LR
    Request["POST /dialout<br/>JSON body"]
    Handler["handle_dialout_request()"]
    Parse["dialout_request_from_request()"]
    Validate["DialoutRequest.model_validate()"]
    MakeCall["make_twilio_call()"]
    TwilioClient["TwilioClient.calls.create()"]
    Response["DialoutResponse"]
    
    Request --> Handler
    Handler --> Parse
    Parse --> Validate
    Validate --> MakeCall
    MakeCall --> TwilioClient
    TwilioClient --> Response
```

**Diagram: /dialout Endpoint Processing Flow**

The endpoint uses Pydantic models for validation. The `DialoutRequest` model at [server_utils.py:16-28]() defines the required fields (`to_number`, `from_number`). The `make_twilio_call()` function at [server_utils.py:88-122]() creates a Twilio client and uses the REST API to initiate the call. The call is configured to fetch TwiML from the `/twiml` endpoint specified in the `twiml_url` variable.

Sources: [twilio-chatbot/outbound/server.py:34-57](), [twilio-chatbot/outbound/server_utils.py:16-122]()

### TwiML Generation Endpoint

The `/twiml` endpoint at [server.py:60-80]() returns TwiML instructions when Twilio makes a webhook request after the call is answered:

```mermaid
graph TB
    TwilioWebhook["Twilio Webhook<br/>Form data: To, From"]
    TwimlEndpoint["POST /twiml"]
    ParseRequest["parse_twiml_request()"]
    GenerateTwiml["generate_twiml()"]
    GetWSURL["get_websocket_url()"]
    EnvCheck{ENV variable?}
    LocalURL["LOCAL_SERVER_URL<br/>wss://ngrok.url/ws"]
    ProdURL["Pipecat Cloud<br/>wss://api.pipecat.daily.co/ws/twilio"]
    CreateTwiml["VoiceResponse + Connect + Stream"]
    AddParams["stream.parameter()<br/>to_number, from_number"]
    TwimlXML["TwiML XML Response"]
    
    TwilioWebhook --> TwimlEndpoint
    TwimlEndpoint --> ParseRequest
    ParseRequest --> GenerateTwiml
    GenerateTwiml --> GetWSURL
    GetWSURL --> EnvCheck
    EnvCheck -->|"ENV=local"| LocalURL
    EnvCheck -->|"ENV=production"| ProdURL
    LocalURL --> CreateTwiml
    ProdURL --> CreateTwiml
    CreateTwiml --> AddParams
    AddParams --> TwimlXML
    TwimlXML --> TwilioWebhook
```

**Diagram: TwiML Generation with Environment-Based Routing**

The `generate_twiml()` function at [server_utils.py:168-205]() creates a `VoiceResponse` object using Twilio's Python library. It calls `get_websocket_url()` at [server_utils.py:145-165]() to determine the WebSocket URL based on the `ENV` environment variable. Call metadata (`to_number`, `from_number`) is added as stream parameters using `stream.parameter()` at [server_utils.py:191-192](), making this data accessible to the bot through the WebSocket `start` message.

Sources: [twilio-chatbot/outbound/server.py:60-80](), [twilio-chatbot/outbound/server_utils.py:145-205]()

### WebSocket Connection Endpoint

The `/ws` endpoint at [server.py:83-105]() accepts WebSocket connections from Twilio Media Streams:

```mermaid
graph TB
    TwilioMS["Twilio Media Streams<br/>WebSocket connection"]
    WSEndpoint["websocket_endpoint(websocket)"]
    Accept["websocket.accept()"]
    ImportBot["from bot import bot"]
    CreateArgs["WebSocketRunnerArguments"]
    CallBot["await bot(runner_args)"]
    ErrorHandler["Exception handler"]
    CloseWS["websocket.close()"]
    
    TwilioMS --> WSEndpoint
    WSEndpoint --> Accept
    Accept --> ImportBot
    ImportBot --> CreateArgs
    CreateArgs --> CallBot
    CallBot -->|"Exception"| ErrorHandler
    ErrorHandler --> CloseWS
```

**Diagram: WebSocket Endpoint Handler**

The endpoint immediately accepts the WebSocket connection, then creates a `WebSocketRunnerArguments` object and passes it to the `bot()` function from `bot.py`. The bot import at [server.py:94]() is done within the handler function rather than at module level, allowing the bot to be loaded only when needed. Error handling at [server.py:100-105]() ensures the WebSocket is properly closed if exceptions occur.

Sources: [twilio-chatbot/outbound/server.py:83-105]()

## Bot Implementation

### Bot Entry Point and Transport Setup

The `bot()` function at [bot.py:97-131]() serves as the main entry point and is compatible with both local execution and Pipecat Cloud deployment:

```mermaid
graph TB
    BotFunc["bot(runner_args)"]
    ParseWS["parse_telephony_websocket()"]
    DetectTransport["Auto-detect transport type"]
    ExtractMeta["Extract call_data from WebSocket"]
    GetBody["body_data = call_data.get('body')"]
    GetNumbers["to_number, from_number"]
    CreateSerializer["TwilioFrameSerializer"]
    SerializerParams["stream_sid, call_sid<br/>account_sid, auth_token"]
    CreateTransport["FastAPIWebsocketTransport"]
    TransportParams["audio_in_enabled<br/>audio_out_enabled<br/>add_wav_header=False<br/>vad_analyzer: SileroVADAnalyzer<br/>serializer"]
    RunBot["run_bot(transport, handle_sigint)"]
    
    BotFunc --> ParseWS
    ParseWS --> DetectTransport
    ParseWS --> ExtractMeta
    ExtractMeta --> GetBody
    GetBody --> GetNumbers
    GetNumbers --> CreateSerializer
    CreateSerializer --> SerializerParams
    SerializerParams --> CreateTransport
    CreateTransport --> TransportParams
    TransportParams --> RunBot
```

**Diagram: Bot Initialization and Transport Configuration**

The `parse_telephony_websocket()` function at [bot.py:99]() auto-detects the transport type and extracts call metadata including stream parameters passed from TwiML. The `TwilioFrameSerializer` at [bot.py:111-116]() handles conversion between Twilio's μ-law audio format and Pipecat's internal frame format. The `FastAPIWebsocketTransport` at [bot.py:118-127]() is configured with `audio_in_sample_rate=8000` and `audio_out_sample_rate=8000` (set in PipelineParams) to match Twilio's telephony audio format, with `add_wav_header=False` since Twilio expects raw audio data.

Sources: [twilio-chatbot/outbound/bot.py:97-131]()

### Pipeline Configuration

The `run_bot()` function at [bot.py:36-94]() creates and runs the Pipecat pipeline:

```mermaid
graph LR
    TransportInput["transport.input()"]
    STT["DeepgramSTTService"]
    UserAgg["context_aggregator.user()"]
    LLM["GoogleLLMService"]
    TTS["CartesiaTTSService<br/>voice_id: 71a7ad14..."]
    TransportOutput["transport.output()"]
    AssistantAgg["context_aggregator.assistant()"]
    
    TransportInput -->|"Audio frames"| STT
    STT -->|"Transcript text"| UserAgg
    UserAgg -->|"Updated context"| LLM
    LLM -->|"Response text"| TTS
    TTS -->|"Audio frames"| TransportOutput
    TransportOutput -.->|"Context update"| AssistantAgg
```

**Diagram: Pipecat Pipeline Architecture**

The pipeline at [bot.py:60-70]() follows the standard STT → LLM → TTS pattern. The `LLMContextAggregatorPair` at [bot.py:58]() manages conversation context, with the `.user()` aggregator processing user input before the LLM and the `.assistant()` aggregator capturing LLM outputs after TTS for context retention.

### AI Service Configuration

| Service | Class | Configuration | Purpose |
|---------|-------|---------------|---------|
| STT | `DeepgramSTTService` | API key from `DEEPGRAM_API_KEY` | Converts incoming audio to text |
| LLM | `GoogleLLMService` | API key from `GOOGLE_API_KEY` | Generates conversational responses |
| TTS | `CartesiaTTSService` | API key: `CARTESIA_API_KEY`, voice_id: `71a7ad14...` | Synthesizes bot speech |
| VAD | `SileroVADAnalyzer` | Integrated in transport | Detects voice activity |

The system message at [bot.py:46-54]() instructs the LLM to produce phone-appropriate responses that are concise and conversational, avoiding special characters that don't translate well to speech.

Sources: [bot.py:36-94]()

### Event Handlers

The bot registers two event handlers on the transport:

```mermaid
stateDiagram-v2
    [*] --> Connected: on_client_connected
    Connected --> Processing: User speaks
    Processing --> Speaking: Bot responds
    Speaking --> Processing: User speaks again
    Processing --> Disconnected: on_client_disconnected
    Speaking --> Disconnected: on_client_disconnected
    Disconnected --> [*]: task.cancel()
```

**Diagram: Bot Lifecycle State Machine**

The `on_client_connected` handler at [bot.py:82-85]() logs the connection start. The `on_client_disconnected` handler at [bot.py:87-90]() cancels the pipeline task, ensuring proper cleanup when the call ends.

Sources: [bot.py:82-90]()

## Data Models and Utilities

### Request and Response Models

The `server_utils.py` module defines Pydantic models for type safety and validation:

```mermaid
classDiagram
    class DialoutRequest {
        +str to_number
        +str from_number
    }
    
    class TwilioCallResult {
        +str call_sid
        +str to_number
    }
    
    class DialoutResponse {
        +str call_sid
        +str status
        +str to_number
    }
    
    class TwimlRequest {
        +str to_number
        +str from_number
    }
    
    DialoutRequest --> TwilioCallResult : make_twilio_call()
    TwilioCallResult --> DialoutResponse : transform
    TwimlRequest --> str : generate_twiml()
```

**Diagram: Data Model Relationships**

The `DialoutRequest` at [server_utils.py:16-28]() accepts incoming API requests and can be extended with additional fields (customer info, campaign data) for customized conversations. The `TwimlRequest` at [server_utils.py:57-66]() captures call metadata from Twilio's webhook for TwiML generation.

Sources: [twilio-chatbot/outbound/server_utils.py:16-66]()

### TwiML Stream Parameters

Stream parameters are passed from TwiML to the bot through the WebSocket connection:

| Parameter | Source | Destination | Purpose |
|-----------|--------|-------------|---------|
| `to_number` | TwiML generation | `call_data['body']['to_number']` | Phone number being called |
| `from_number` | TwiML generation | `call_data['body']['from_number']` | Twilio phone number |
| `_pipecatCloudServiceHost` | TwiML generation (production only) | Pipecat Cloud routing | Routes to specific agent deployment |

The parameters are added at [server_utils.py:191-192]() using `stream.parameter()`. They become available to the bot at [bot.py:105-109]() through the `body_data` dictionary extracted from `call_data`. This mechanism enables the bot to access call context and customize its behavior based on the recipient's information.

Sources: [twilio-chatbot/outbound/server_utils.py:189-199](), [twilio-chatbot/outbound/bot.py:105-109]()

## Environment Configuration

### Configuration Variables

The system uses environment variables for configuration, with different requirements based on deployment mode:

| Variable | Required When | Purpose | Example |
|----------|---------------|---------|---------|
| `GOOGLE_API_KEY` | Always | LLM inference | `AIza...` |
| `DEEPGRAM_API_KEY` | Always | Speech-to-text | `abc123...` |
| `CARTESIA_API_KEY` | Always | Text-to-speech | `xyz789...` |
| `TWILIO_ACCOUNT_SID` | Always | Twilio authentication | `AC...` |
| `TWILIO_AUTH_TOKEN` | Always | Twilio authentication | `...` |
| `ENV` | Always | Deployment mode | `local` or `production` |
| `LOCAL_SERVER_URL` | ENV=local | WebSocket routing | `https://abc.ngrok.io` |
| `AGENT_NAME` | ENV=production | Pipecat Cloud routing | `twilio-chatbot-dial-out` |
| `ORGANIZATION_NAME` | ENV=production | Pipecat Cloud routing | `your-org-name` |
| `PORT` | Optional | Server port | `7860` (default) |

Sources: [twilio-chatbot/outbound/env.example:1-14](), [twilio-chatbot/outbound/server_utils.py:145-165]()

### Deployment Modes

```mermaid
graph TB
    EnvVar{ENV variable}
    
    subgraph "Local Mode (ENV=local)"
        LocalNgrok["ngrok tunnel<br/>https://abc.ngrok.io"]
        LocalServer["FastAPI server.py<br/>localhost:7860"]
        LocalBot["bot.py<br/>Local execution"]
        LocalWS["WebSocket URL<br/>wss://abc.ngrok.io/ws"]
        
        LocalNgrok --> LocalServer
        LocalServer --> LocalBot
        LocalWS -.-> LocalServer
    end
    
    subgraph "Production Mode (ENV=production)"
        ProdServer["FastAPI server.py<br/>Deployed server"]
        PipecatCloud["Pipecat Cloud<br/>api.pipecat.daily.co"]
        ProdBot["bot.py in container<br/>Agent runtime"]
        ProdWS["WebSocket URL<br/>wss://api.pipecat.daily.co/ws/twilio"]
        ProdParams["Stream parameter<br/>_pipecatCloudServiceHost"]
        
        ProdServer --> ProdWS
        ProdWS --> PipecatCloud
        PipecatCloud --> ProdBot
        ProdParams -.routes to.-> ProdBot
    end
    
    EnvVar -->|"local"| LocalMode
    EnvVar -->|"production"| ProdMode
```

**Diagram: Environment-Based Deployment Architecture**

In **local mode**, the `get_websocket_url()` function at [server_utils.py:157-163]() converts the `LOCAL_SERVER_URL` from `https://` to `wss://` and appends `/ws`. The server and bot run in the same process, with ngrok providing external access.

In **production mode**, `get_websocket_url()` at [server_utils.py:164-165]() returns the Pipecat Cloud WebSocket URL. The `generate_twiml()` function at [server_utils.py:195-199]() adds the `_pipecatCloudServiceHost` parameter composed of `AGENT_NAME` and `ORGANIZATION_NAME`, enabling Pipecat Cloud to route the WebSocket connection to the correct deployed agent.

Sources: [twilio-chatbot/outbound/server_utils.py:145-205](), [twilio-chatbot/outbound/README.md:66-80]()

## Deployment

### Local Development Setup

For local development using ngrok:

1. Run the server: `uv run server.py` (starts on port 7860)
2. Expose via ngrok: `ngrok http 7860`
3. Set `LOCAL_SERVER_URL` in `.env` to the ngrok URL
4. No Twilio webhook configuration needed (server makes direct API calls)

The server at [server.py:108-112]() reads the port from the `PORT` environment variable with a default of 7860.

Sources: [twilio-chatbot/outbound/README.md:82-104](), [twilio-chatbot/outbound/server.py:108-112]()

### Pipecat Cloud Deployment

For production deployment:

1. **Deploy the bot** to Pipecat Cloud using the configuration in [pcc-deploy.toml:1-7]()
2. **Deploy the server** separately (to any cloud provider) since it handles call initiation and TwiML generation
3. Set `ENV=production`, `AGENT_NAME`, and `ORGANIZATION_NAME` in the server's environment
4. The server automatically routes WebSocket connections to the Pipecat Cloud agent

The `Dockerfile` at [Dockerfile:1-16]() uses the `dailyco/pipecat-base` image and copies only `bot.py`, as the server runs separately. Dependencies specified in [pyproject.toml:1-11]() include Pipecat with required extras (`websocket`, `cartesia`, `google`, `silero`, `deepgram`, `runner`), along with `pipecatcloud` and `twilio` packages.

Sources: [twilio-chatbot/outbound/README.md:127-161](), [twilio-chatbot/outbound/pcc-deploy.toml:1-7](), [twilio-chatbot/outbound/Dockerfile:1-16](), [twilio-chatbot/outbound/pyproject.toml:1-11]()

### Making Outbound Calls

To initiate an outbound call, send a POST request to the `/dialout` endpoint:

```
POST /dialout
Content-Type: application/json

{
  "to_number": "+15551234567",
  "from_number": "+15559876543"
}
```

The `from_number` must be a Twilio phone number owned by your account. The response contains the call SID and status:

```json
{
  "call_sid": "CA...",
  "status": "call_initiated",
  "to_number": "+15551234567"
}
```

Sources: [twilio-chatbot/outbound/README.md:106-125]()

## Extensibility

### Custom Call Data

The `DialoutRequest` model at [server_utils.py:16-28]() can be extended with additional fields to pass custom data through the system. For example, adding customer information or campaign context:

```python
class DialoutRequest(BaseModel):
    to_number: str
    from_number: str
    customer_id: str  # Custom field
    campaign_name: str  # Custom field
```

These fields can then be added as stream parameters in `generate_twiml()` at [server_utils.py:191-192]() and accessed in the bot at [bot.py:105-109]() to personalize conversations based on recipient context.

Sources: [twilio-chatbot/outbound/server_utils.py:16-28](), [twilio-chatbot/outbound/README.md:163-167]()

### Pipeline Customization

The pipeline created at [bot.py:60-70]() can be customized by:

- Replacing `GoogleLLMService` with other LLM providers (OpenAI, Anthropic)
- Changing TTS voices by modifying the `voice_id` parameter at [bot.py:43]()
- Adding custom processors between pipeline stages
- Modifying the system message at [bot.py:46-54]() for different conversation styles
- Adjusting `PipelineParams` at [bot.py:73-79]() for different audio configurations or metrics

Sources: [twilio-chatbot/outbound/bot.py:36-94]()

---

# Page: Daily PSTN Dial-in

# Daily PSTN Dial-in

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [phone-chatbot/daily-pstn-dial-in/Dockerfile](phone-chatbot/daily-pstn-dial-in/Dockerfile)
- [phone-chatbot/daily-pstn-dial-in/README.md](phone-chatbot/daily-pstn-dial-in/README.md)
- [phone-chatbot/daily-pstn-dial-in/bot.py](phone-chatbot/daily-pstn-dial-in/bot.py)
- [phone-chatbot/daily-pstn-dial-in/env.example](phone-chatbot/daily-pstn-dial-in/env.example)
- [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml](phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml)
- [phone-chatbot/daily-pstn-dial-in/pyproject.toml](phone-chatbot/daily-pstn-dial-in/pyproject.toml)

</details>



This page documents the Daily PSTN dial-in example, which demonstrates how to receive inbound phone calls through Daily's PSTN capabilities and conduct voice conversations using Pipecat. The system handles incoming calls from traditional phone networks by routing them through Daily's infrastructure to a Pipecat bot.

This example is distinct from the Twilio-based telephony examples (see [3.1](#3.1) for Twilio Inbound and [3.2](#3.2) for Twilio Outbound). The Daily PSTN approach uses Daily.co's native PSTN integration rather than Twilio Media Streams, and leverages Pipecat's runner infrastructure for webhook handling and room management.

## System Architecture

The Daily PSTN dial-in system consists of three main components: Daily's PSTN gateway, Pipecat's runner infrastructure (which handles webhooks and room creation), and the bot implementation that conducts the conversation.

```mermaid
graph TB
    subgraph "Phone Network"
        Caller["Phone Caller<br/>(PSTN)"]
    end
    
    subgraph "Daily Infrastructure"
        PSTN["Daily PSTN Gateway"]
        Room["Daily Room<br/>(SIP-enabled)"]
    end
    
    subgraph "Pipecat Runner Infrastructure"
        Webhook["Webhook Endpoint<br/>/daily-dialin-webhook"]
        RoomCreator["Room Creator<br/>configure()"]
        BotStarter["Bot Starter"]
    end
    
    subgraph "Bot Process"
        EntryPoint["bot()<br/>runner entry point"]
        RunBot["run_bot()<br/>pipeline setup"]
        
        subgraph "Pipeline Components"
            DailyTransport["DailyTransport<br/>DailyDialinSettings"]
            DeepgramSTT["DeepgramSTTService"]
            ContextAgg["LLMContextAggregatorPair"]
            OpenAILLM["OpenAILLMService"]
            CartesiaTTS["CartesiaTTSService"]
        end
        
        EventHandlers["Event Handlers<br/>on_first_participant_joined<br/>on_client_disconnected<br/>on_dialin_error"]
    end
    
    Caller -->|"Dials phone number"| PSTN
    PSTN -->|"Webhook POST<br/>call_id, From"| Webhook
    Webhook --> RoomCreator
    RoomCreator -->|"Creates SIP room"| Room
    Webhook --> BotStarter
    BotStarter -->|"DailyDialinRequest"| EntryPoint
    EntryPoint --> RunBot
    RunBot --> DailyTransport
    RunBot --> DeepgramSTT
    RunBot --> ContextAgg
    RunBot --> OpenAILLM
    RunBot --> CartesiaTTS
    DailyTransport -->|"Joins room"| Room
    Room -->|"Forwards call"| DailyTransport
    DailyTransport --> EventHandlers
    
    PSTN -.->|"Hold music"| Caller
    Room <-->|"Audio stream"| Caller
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:1-168](), [phone-chatbot/daily-pstn-dial-in/README.md:1-218]()

## Call Flow Sequence

The following sequence diagram illustrates the complete flow from when a caller dials the phone number to when the conversation begins.

```mermaid
sequenceDiagram
    participant Caller as "Phone Caller"
    participant DailyPSTN as "Daily PSTN<br/>Gateway"
    participant Webhook as "/daily-dialin-webhook<br/>Endpoint"
    participant Runner as "Pipecat Runner"
    participant Bot as "bot() Entry Point"
    participant Transport as "DailyTransport"
    participant Room as "Daily Room<br/>(SIP)"
    
    Note over Caller,Room: Call Initiation Phase
    Caller->>DailyPSTN: Dials phone number
    DailyPSTN->>Webhook: POST webhook<br/>call_id, call_domain, From
    Webhook->>Runner: configure(sip_caller_phone=From)
    Runner->>Room: Create room with SIP settings<br/>sip_mode="dial-in", num_endpoints=1
    Room-->>Runner: room_url, token
    Runner->>Bot: Start bot<br/>DailyDialinRequest(dialin_settings)
    DailyPSTN->>Caller: Play hold music
    
    Note over Caller,Room: Bot Initialization Phase
    Bot->>Bot: Parse DailyDialinRequest
    Bot->>Transport: Create DailyTransport<br/>DailyDialinSettings(call_id, call_domain)
    Bot->>Bot: Setup Pipeline<br/>STT → LLM → TTS
    Bot->>Bot: Register event handlers
    Transport->>Room: Join room
    Transport->>Room: Signal ready
    
    Note over Caller,Room: Call Connection Phase
    Room->>DailyPSTN: Bot ready signal
    DailyPSTN->>Room: Forward call from PSTN
    Room->>Transport: on_first_participant_joined
    Transport->>Bot: Event callback
    Bot->>Bot: Queue LLMRunFrame()
    
    Note over Caller,Room: Conversation Phase
    Room-->>Caller: Stop hold music
    Caller->>Room: Audio input
    Room->>Transport: Audio frames
    Transport->>Bot: Process through pipeline
    Bot->>Room: Response audio
    Room->>Caller: Bot audio output
    
    Note over Caller,Room: Disconnection Phase
    Caller->>DailyPSTN: Hang up
    DailyPSTN->>Room: Call ended
    Room->>Transport: on_client_disconnected
    Transport->>Bot: Event callback
    Bot->>Bot: task.cancel()
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:5-14](), [phone-chatbot/daily-pstn-dial-in/bot.py:94-110]()

## Bot Entry Point and Request Handling

The bot uses a runner-compatible entry point that receives `RunnerArguments` and parses them into a `DailyDialinRequest` structure.

### bot() Function

The `bot()` function at [phone-chatbot/daily-pstn-dial-in/bot.py:113-162]() serves as the main entry point compatible with Pipecat Cloud. It performs the following operations:

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Parse dial-in request | `DailyDialinRequest.model_validate(runner_args.body)` |
| 2 | Extract call details | `request.dialin_settings.call_id`, `call_domain` |
| 3 | Create dial-in settings | `DailyDialinSettings(call_id, call_domain)` |
| 4 | Configure transport | `DailyTransport` with `DailyDialinSettings` |
| 5 | Log caller information | `request.dialin_settings.From` |
| 6 | Run bot pipeline | `await run_bot(transport, handle_sigint)` |

### DailyDialinRequest Structure

The `DailyDialinRequest` type from `pipecat.runner.types` provides type-safe access to dial-in data:

```python
# From bot.py:129
request = DailyDialinRequest.model_validate(runner_args.body)
```

Key fields accessed in the implementation:
- `request.dialin_settings.call_id` - Unique identifier for the incoming call
- `request.dialin_settings.call_domain` - Daily domain handling the call
- `request.dialin_settings.From` - Caller's phone number in E.164 format
- `request.daily_api_key` - Daily API key for the bot's transport
- `request.daily_api_url` - Daily API URL for transport configuration

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:113-162](), [phone-chatbot/daily-pstn-dial-in/README.md:149-172]()

## Transport Configuration

The `DailyTransport` is configured specifically for dial-in operation using `DailyDialinSettings`.

```mermaid
graph LR
    subgraph "DailyTransport Configuration"
        DT["DailyTransport<br/>constructor"]
        
        subgraph "DailyParams"
            DialinSettings["dialin_settings<br/>DailyDialinSettings"]
            APIKey["api_key<br/>from request"]
            APIURL["api_url<br/>from request"]
            VAD["vad_analyzer<br/>SileroVADAnalyzer"]
            Turn["turn_analyzer<br/>LocalSmartTurnAnalyzerV3"]
            AudioIn["audio_in_enabled=True"]
            AudioOut["audio_out_enabled=True"]
        end
        
        subgraph "DailyDialinSettings"
            CallID["call_id"]
            CallDomain["call_domain"]
        end
    end
    
    DT --> DialinSettings
    DT --> APIKey
    DT --> APIURL
    DT --> VAD
    DT --> Turn
    DT --> AudioIn
    DT --> AudioOut
    DialinSettings --> CallID
    DialinSettings --> CallDomain
```

The transport configuration at [phone-chatbot/daily-pstn-dial-in/bot.py:137-150]() includes:

- **Room URL and Token:** Provided by `runner_args.room_url` and `runner_args.token`
- **Bot Name:** "Daily PSTN Dial-in Bot"
- **API Configuration:** Uses `request.daily_api_key` and `request.daily_api_url`
- **Dial-in Settings:** `DailyDialinSettings` with `call_id` and `call_domain`
- **Audio Configuration:** Both input and output enabled for bidirectional conversation
- **VAD:** `SileroVADAnalyzer` with `stop_secs=0.2` for voice activity detection
- **Turn Analysis:** `LocalSmartTurnAnalyzerV3` for conversation turn management

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:137-150]()

## Pipeline Structure

The `run_bot()` function at [phone-chatbot/daily-pstn-dial-in/bot.py:36-111]() creates a standard Pipecat pipeline for voice conversation.

### Service Initialization

```mermaid
graph TB
    subgraph "Service Configuration"
        STT["DeepgramSTTService<br/>DEEPGRAM_API_KEY"]
        LLM["OpenAILLMService<br/>OPENAI_API_KEY"]
        TTS["CartesiaTTSService<br/>CARTESIA_API_KEY<br/>voice_id: b7d50908-b17c-442d-ad8d-810c63997ed9"]
        
        Context["LLMContext<br/>System prompt"]
        ContextAgg["LLMContextAggregatorPair"]
        
        Context --> ContextAgg
    end
    
    subgraph "Pipeline Flow"
        Input["transport.input()"]
        Output["transport.output()"]
        UserAgg["context_aggregator.user()"]
        AssistantAgg["context_aggregator.assistant()"]
        
        Input --> STT
        STT --> UserAgg
        UserAgg --> LLM
        LLM --> TTS
        TTS --> Output
        Output --> AssistantAgg
    end
```

### System Prompt Configuration

The bot is initialized with a system prompt designed for phone conversations at [phone-chatbot/daily-pstn-dial-in/bot.py:57-66]():

```
"You are a friendly phone assistant. Your responses will be read aloud, 
so keep them concise and conversational. Avoid special characters or 
formatting. Begin by greeting the caller and asking how you can help them today."
```

### Pipeline Parameters

The `PipelineTask` at [phone-chatbot/daily-pstn-dial-in/bot.py:84-92]() is configured with:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `enable_metrics` | `True` | Enable pipeline performance metrics |
| `enable_usage_metrics` | `True` | Track service usage statistics |
| `audio_in_sample_rate` | `8000` | PSTN telephony standard sample rate |
| `audio_out_sample_rate` | `8000` | PSTN telephony standard sample rate |

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:36-92]()

## Event Handler System

The bot registers three event handlers to manage the call lifecycle.

```mermaid
stateDiagram-v2
    [*] --> BotStarted: Bot initializes
    BotStarted --> WaitingForCaller: Transport joins room
    WaitingForCaller --> CallerConnected: on_first_participant_joined
    CallerConnected --> ConversationActive: Queue LLMRunFrame()
    ConversationActive --> CallEnded: on_client_disconnected
    CallEnded --> [*]: task.cancel()
    
    ConversationActive --> ErrorState: on_dialin_error
    ErrorState --> [*]: task.cancel()
```

### Event Handler Implementations

#### on_first_participant_joined

Registered at [phone-chatbot/daily-pstn-dial-in/bot.py:94-97](), this handler triggers when the caller successfully connects to the room:

```python
@transport.event_handler("on_first_participant_joined")
async def on_first_participant_joined(transport, participant):
    logger.debug(f"First participant joined: {participant['id']}")
    await task.queue_frames([LLMRunFrame()])
```

The `LLMRunFrame()` initiates the conversation by triggering the LLM to generate its greeting based on the system prompt.

#### on_client_disconnected

Registered at [phone-chatbot/daily-pstn-dial-in/bot.py:99-102](), this handler cleanly terminates the bot when the caller hangs up:

```python
@transport.event_handler("on_client_disconnected")
async def on_client_disconnected(transport, client):
    logger.info(f"Client disconnected")
    await task.cancel()
```

#### on_dialin_error

Registered at [phone-chatbot/daily-pstn-dial-in/bot.py:104-107](), this handler handles dial-in specific errors:

```python
@transport.event_handler("on_dialin_error")
async def on_dialin_error(transport, data):
    logger.error(f"Dial-in error: {data}")
    await task.cancel()
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:94-110]()

## Runner Infrastructure and Webhook Handling

The example uses Pipecat's runner infrastructure, which automatically provides webhook handling when the `--dialin` flag is used.

### Local Development Setup

When running locally with the command:

```bash
uv run bot.py -t daily --dialin
```

The runner:
1. Starts a FastAPI server on port 7860
2. Registers the `/daily-dialin-webhook` endpoint automatically
3. Handles incoming webhook POST requests from Daily
4. Creates Daily rooms with SIP configuration
5. Starts bot instances with `DailyDialinRequest` arguments

### Webhook Flow

```mermaid
graph TB
    subgraph "Daily PSTN Gateway"
        IncomingCall["Incoming Call"]
    end
    
    subgraph "Runner FastAPI Server :7860"
        WebhookEndpoint["/daily-dialin-webhook<br/>POST endpoint"]
        Configure["configure()<br/>Creates SIP room"]
        StartBot["Start bot instance"]
    end
    
    subgraph "Bot Instance"
        BotFunction["bot(runner_args)"]
        ParseRequest["Parse DailyDialinRequest"]
        SetupTransport["Configure DailyTransport"]
        RunPipeline["run_bot()"]
    end
    
    IncomingCall -->|"POST<br/>call_id, From, call_domain"| WebhookEndpoint
    WebhookEndpoint --> Configure
    Configure -->|"room_url, token"| StartBot
    StartBot -->|"RunnerArguments"| BotFunction
    BotFunction --> ParseRequest
    ParseRequest --> SetupTransport
    SetupTransport --> RunPipeline
```

### SIP Room Configuration

The runner's `configure()` function automatically creates rooms with these settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `display_name` | Caller's phone number (From field) | Identify the caller in the room |
| `video` | `False` | Audio-only call (no video) |
| `sip_mode` | `"dial-in"` | Room configured to receive calls |
| `num_endpoints` | `1` | One SIP endpoint for incoming caller |

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:17-25](), [phone-chatbot/daily-pstn-dial-in/README.md:202-217]()

## Environment Configuration

The example requires four API keys for operation.

### Required Environment Variables

From [phone-chatbot/daily-pstn-dial-in/env.example:1-7]():

| Variable | Service | Purpose |
|----------|---------|---------|
| `DAILY_API_KEY` | Daily.co | Room creation and SIP capabilities |
| `DEEPGRAM_API_KEY` | Deepgram | Speech-to-text transcription |
| `OPENAI_API_KEY` | OpenAI | LLM inference for conversation |
| `CARTESIA_API_KEY` | Cartesia | Text-to-speech synthesis |

### Service Integration Points

```mermaid
graph LR
    subgraph "Bot Services"
        STTService["DeepgramSTTService"]
        LLMService["OpenAILLMService"]
        TTSService["CartesiaTTSService"]
    end
    
    subgraph "External APIs"
        Deepgram["Deepgram API<br/>Speech-to-text"]
        OpenAI["OpenAI API<br/>GPT models"]
        Cartesia["Cartesia API<br/>Voice synthesis"]
    end
    
    subgraph "Transport"
        DailyAPI["Daily API<br/>Room management"]
        DailyTransport["DailyTransport"]
    end
    
    STTService -->|"DEEPGRAM_API_KEY"| Deepgram
    LLMService -->|"OPENAI_API_KEY"| OpenAI
    TTSService -->|"CARTESIA_API_KEY<br/>voice_id: b7d50908..."| Cartesia
    DailyTransport -->|"DAILY_API_KEY"| DailyAPI
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:47-54](), [phone-chatbot/daily-pstn-dial-in/env.example:1-7]()

## Caller Information and Personalization

The bot receives caller information through the `DailyDialinRequest`, enabling personalized conversations.

### Accessing Caller Data

The caller's phone number is available at [phone-chatbot/daily-pstn-dial-in/bot.py:154-155]():

```python
if request.dialin_settings.From:
    logger.info(f"Handling call from: {request.dialin_settings.From}")
```

### Personalization Pattern

The README at [phone-chatbot/daily-pstn-dial-in/README.md:146-172]() demonstrates how to use caller information for customization:

```python
# Get caller's phone number
caller_phone = request.dialin_settings.From

# Look up customer information from your database
customer = await get_customer_by_phone(caller_phone)

# Customize the system prompt
messages = [
    {
        "role": "system",
        "content": f"You are a helpful assistant for {customer.name}. "
                  f"Their account status is {customer.status}. "
                  "Keep responses concise and conversational."
    }
]
```

This pattern allows the bot to:
- Recognize returning callers
- Access customer history or account information
- Personalize greetings and responses
- Route calls based on caller identity

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:154-155](), [phone-chatbot/daily-pstn-dial-in/README.md:146-172]()

## Deployment Options

The example supports two deployment patterns: local development with ngrok and production deployment to Pipecat Cloud.

### Local Development Deployment

For local testing, the following architecture is used:

```mermaid
graph TB
    subgraph "Internet"
        DailyPSTN["Daily PSTN<br/>Phone number"]
        Ngrok["ngrok Tunnel<br/>https://xxx.ngrok.io"]
    end
    
    subgraph "Local Machine"
        Runner["Pipecat Runner<br/>localhost:7860"]
        Bot["bot.py<br/>Bot instances"]
        EnvFile[".env<br/>API keys"]
    end
    
    DailyPSTN -->|"Webhook POST"| Ngrok
    Ngrok -->|"Forward to<br/>localhost:7860"| Runner
    Runner --> Bot
    Bot --> EnvFile
```

Setup steps from [phone-chatbot/daily-pstn-dial-in/README.md:86-117]():

1. **Start bot with dial-in support:** `uv run bot.py -t daily --dialin`
2. **Expose via ngrok:** `ngrok http 7860`
3. **Configure phone number webhook:** Point `room_creation_api` to `https://your-ngrok-url.ngrok.io/daily-dialin-webhook`
4. **Test by calling:** Dial the configured phone number

### Pipecat Cloud Deployment

Production deployment uses the Pipecat Cloud infrastructure:

```mermaid
graph TB
    subgraph "Internet"
        Caller["Phone Caller"]
        DailyPSTN["Daily PSTN<br/>Gateway"]
    end
    
    subgraph "Pipecat Cloud"
        WebhookAPI["Webhook API<br/>/v1/public/webhooks/<br/>{org_id}/{agent_name}/dialin"]
        CloudRunner["Pipecat Cloud Runner"]
        BotContainer["Docker Container<br/>dailyco/pipecat-base"]
        BotProcess["bot.py<br/>Process"]
    end
    
    subgraph "Configuration"
        DeployConfig["pcc-deploy.toml<br/>agent_name<br/>image<br/>secret_set"]
        SecretSet["Secret Set<br/>daily-pstn-secrets"]
    end
    
    Caller --> DailyPSTN
    DailyPSTN -->|"Webhook POST"| WebhookAPI
    WebhookAPI --> CloudRunner
    CloudRunner --> BotContainer
    BotContainer --> BotProcess
    BotProcess --> SecretSet
    DeployConfig -.configures.-> CloudRunner
    DeployConfig -.references.-> SecretSet
```

Deployment configuration from [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:1-9]():

| Field | Value | Purpose |
|-------|-------|---------|
| `agent_name` | `"daily-pstn-dial-in"` | Name used in webhook URL |
| `image` | User's Docker image | Containerized bot application |
| `secret_set` | `"daily-pstn-secrets"` | References environment variables |
| `agent_profile` | `"agent-1x"` | Compute resources allocation |
| `scaling.min_agents` | `1` | Keep at least one instance ready |

The webhook URL format in production:
```
https://api.pipecat.daily.co/v1/public/webhooks/{organization_id}/{agent_name}/dialin
```

Pipecat Cloud automatically:
- Receives webhook requests
- Creates Daily rooms with SIP configuration
- Starts bot instances with dial-in settings
- Passes caller information via `DailyDialinRequest`
- Manages container lifecycle

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:119-143](), [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:1-9](), [phone-chatbot/daily-pstn-dial-in/Dockerfile:1-17]()

## Dependencies

The project dependencies are defined in [phone-chatbot/daily-pstn-dial-in/pyproject.toml:1-24]().

### Core Dependencies

```
pipecat-ai[daily,deepgram,cartesia,openai,silero,local-smart-turn-v3,runner]>=0.0.98
pipecatcloud>=0.2.15
```

The Pipecat extras include:
- `daily` - Daily.co transport with dial-in support
- `deepgram` - Deepgram STT service integration
- `cartesia` - Cartesia TTS service integration
- `openai` - OpenAI LLM service integration
- `silero` - Silero VAD for voice activity detection
- `local-smart-turn-v3` - Turn analysis for conversation management
- `runner` - Runner infrastructure for webhook handling

### Development Dependencies

```
pre-commit~=4.2.0
ruff~=0.12.1
python-dotenv>=1.0.1,<2.0.0
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/pyproject.toml:1-24]()

---

# Page: Cloud Deployment Examples

# Cloud Deployment Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aws-agentcore/.gitignore](aws-agentcore/.gitignore)
- [aws-agentcore/README.md](aws-agentcore/README.md)
- [aws-agentcore/agents/.dockerignore](aws-agentcore/agents/.dockerignore)
- [aws-agentcore/agents/code_agent.py](aws-agentcore/agents/code_agent.py)
- [aws-agentcore/agents/dummy_agent.py](aws-agentcore/agents/dummy_agent.py)
- [aws-agentcore/agents/requirements.txt](aws-agentcore/agents/requirements.txt)
- [aws-agentcore/bot.py](aws-agentcore/bot.py)
- [aws-agentcore/env.example](aws-agentcore/env.example)
- [aws-agentcore/pyproject.toml](aws-agentcore/pyproject.toml)
- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)
- [p2p-webrtc/pipecat-cloud/.gitignore](p2p-webrtc/pipecat-cloud/.gitignore)
- [p2p-webrtc/pipecat-cloud/bot.py](p2p-webrtc/pipecat-cloud/bot.py)
- [p2p-webrtc/pipecat-cloud/client/README.md](p2p-webrtc/pipecat-cloud/client/README.md)
- [p2p-webrtc/pipecat-cloud/client/env.example](p2p-webrtc/pipecat-cloud/client/env.example)
- [p2p-webrtc/pipecat-cloud/client/index.html](p2p-webrtc/pipecat-cloud/client/index.html)
- [p2p-webrtc/pipecat-cloud/client/package-lock.json](p2p-webrtc/pipecat-cloud/client/package-lock.json)
- [p2p-webrtc/pipecat-cloud/client/package.json](p2p-webrtc/pipecat-cloud/client/package.json)
- [p2p-webrtc/pipecat-cloud/client/src/app.ts](p2p-webrtc/pipecat-cloud/client/src/app.ts)
- [p2p-webrtc/pipecat-cloud/client/src/style.css](p2p-webrtc/pipecat-cloud/client/src/style.css)
- [p2p-webrtc/pipecat-cloud/pyproject.toml](p2p-webrtc/pipecat-cloud/pyproject.toml)

</details>



This section documents production deployment patterns for Pipecat voice AI applications. It covers two primary deployment approaches: **AWS Bedrock AgentCore** for hosting agents with WebSocket connectivity, and **Pipecat Cloud** for managed P2P WebRTC deployments. For telephony-specific cloud deployment patterns, see [Telephony Examples](#3).

The examples demonstrate complete end-to-end deployments including bot packaging, credential management, client connectivity, and runtime configuration. Each approach offers different trade-offs in terms of infrastructure management, scalability, and integration complexity.

Sources: [deployment/aws-agentcore-websocket/README.md:1-173](), [p2p-webrtc/pipecat-cloud/bot.py:1-150](), [aws-agentcore/README.md:1-133]()

## Deployment Architecture Comparison

```mermaid
graph TB
    subgraph AWS_AgentCore["AWS AgentCore Deployment"]
        AC_Client["Web/Mobile Client<br/>(JavaScript/Swift/Kotlin)"]
        AC_Server["FastAPI Server<br/>(server.py)"]
        AC_Runtime["Bedrock AgentCore Runtime"]
        AC_Agent["BedrockAgentCoreApp<br/>(agent.py)"]
        
        AC_Client -->|"POST /start"| AC_Server
        AC_Server -->|"Returns signed WS URL"| AC_Client
        AC_Client -->|"WebSocket<br/>(ProtobufFrameSerializer)"| AC_Runtime
        AC_Runtime -->|"Invokes"| AC_Agent
    end
    
    subgraph Pipecat_Cloud["Pipecat Cloud Deployment"]
        PC_Client["Web Client<br/>(SmallWebRTCTransport)"]
        PC_API["Pipecat Cloud API<br/>(api.pipecat.daily.co)"]
        PC_Infra["Pipecat Cloud Infrastructure"]
        PC_Bot["Dockerized Bot<br/>(bot.py with runner)"]
        
        PC_Client -->|"POST /start<br/>(with API key)"| PC_API
        PC_API -->|"Provisions instance"| PC_Infra
        PC_Infra -->|"Executes"| PC_Bot
        PC_Client <-->|"P2P WebRTC<br/>(SmallWebRTCConnection)"| PC_Bot
    end
    
    subgraph Shared_Services["AI Services"]
        STT["DeepgramSTTService"]
        LLM["OpenAI / AWS Bedrock"]
        TTS["CartesiaTTSService"]
    end
    
    AC_Agent --> STT
    AC_Agent --> LLM
    AC_Agent --> TTS
    
    PC_Bot --> STT
    PC_Bot --> LLM
    PC_Bot --> TTS
```

**Deployment Architecture Comparison**

The repository demonstrates two distinct cloud deployment architectures. AWS AgentCore follows a three-tier pattern where a FastAPI server generates signed WebSocket URLs, clients connect directly to AWS infrastructure, and agents run as `BedrockAgentCoreApp` instances. Pipecat Cloud uses a managed infrastructure approach where clients authenticate via API keys, the platform provisions containerized bot instances, and clients establish P2P WebRTC connections. Both architectures integrate with the same AI service providers for STT/LLM/TTS functionality.

Sources: [deployment/aws-agentcore-websocket/README.md:1-25](), [p2p-webrtc/pipecat-cloud/bot.py:113-144](), [deployment/aws-agentcore-websocket/server/server.py:42-87]()

## AWS AgentCore Deployment Pattern

### Component Architecture

```mermaid
graph TB
    subgraph Agent_Component["Agent Component (agent/)"]
        AgentPy["agent.py<br/>@app.websocket decorator"]
        BedrockApp["BedrockAgentCoreApp"]
        Transport["FastAPIWebsocketTransport"]
        Pipeline["Pipeline with<br/>STT → LLM → TTS"]
        
        AgentPy -->|"Instantiates"| BedrockApp
        AgentPy -->|"async def agentcore_bot"| Transport
        AgentPy -->|"await run_bot"| Pipeline
    end
    
    subgraph Server_Component["Server Component (server/)"]
        ServerPy["server.py<br/>@app.post('/start')"]
        SigV4["SigV4QueryAuth"]
        AWSRequest["AWSRequest"]
        
        ServerPy -->|"Creates signed URL"| SigV4
        SigV4 -->|"Signs"| AWSRequest
    end
    
    subgraph CLI_Tools["CLI Deployment Tools"]
        AgentCore["agentcore CLI"]
        LaunchScript["scripts/launch.sh"]
        
        LaunchScript -->|"uv run agentcore launch"| AgentCore
        LaunchScript -->|"Reads agent/.env"| AgentPy
        LaunchScript -->|"Updates AGENT_RUNTIME_ARN"| ServerPy
    end
    
    subgraph AWS_Infrastructure["AWS Infrastructure"]
        Runtime["Bedrock AgentCore Runtime"]
        Logs["CloudWatch Logs"]
        IAM["IAM Policies<br/>(BedrockAgentCoreFullAccess)"]
        
        AgentCore -->|"Deploys to"| Runtime
        Runtime -->|"Writes to"| Logs
        IAM -->|"Controls access"| Runtime
    end
    
    AgentPy -->|"Deployed as"| Runtime
    ServerPy -.->|"Generates URL for"| Runtime
```

**AWS AgentCore Component Architecture**

The AWS AgentCore deployment consists of three primary components. The agent component (`agent.py`) defines a `@app.websocket` decorated function `agentcore_bot` that instantiates `BedrockAgentCoreApp` and runs a Pipecat pipeline with `FastAPIWebsocketTransport`. The server component (`server.py`) provides a `/start` endpoint that uses `SigV4QueryAuth` to generate signed WebSocket URLs pointing to the AgentCore runtime. Deployment is managed via the `agentcore` CLI tool, invoked by `scripts/launch.sh`, which reads environment variables from `agent/.env` and updates the `AGENT_RUNTIME_ARN` in `server/.env`.

Sources: [deployment/aws-agentcore-websocket/agent/agent.py:157-179](), [deployment/aws-agentcore-websocket/server/server.py:42-87](), [deployment/aws-agentcore-websocket/scripts/launch.sh:1-95]()

### Agent Implementation Details

| Component | Implementation | Purpose |
|-----------|---------------|----------|
| Application Framework | `BedrockAgentCoreApp()` | Wraps agent as AgentCore-compatible service |
| Entry Point | `@app.websocket async def agentcore_bot(websocket, context)` | Accepts WebSocket connections from AgentCore runtime |
| Transport | `FastAPIWebsocketTransport(websocket, params=FastAPIWebsocketParams(...))` | Handles bidirectional audio/data streaming |
| Serialization | `ProtobufFrameSerializer()` | Encodes/decodes frames for WebSocket transmission |
| VAD | `SileroVADAnalyzer(params=VADParams(stop_secs=0.2))` | Detects speech boundaries |
| Turn Detection | `LocalSmartTurnAnalyzerV3()` | Determines conversation turn completion |
| Pipeline | `Pipeline([transport.input(), rtvi, stt, context_aggregator.user(), llm, tts, transport.output(), context_aggregator.assistant()])` | Standard Pipecat processing chain |

Sources: [deployment/aws-agentcore-websocket/agent/agent.py:33-179]()

### Deployment Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Script as "launch.sh"
    participant CLI as "agentcore CLI"
    participant AWS as "AWS AgentCore Runtime"
    participant Server as "server.py"
    
    Dev->>Script: ./scripts/launch.sh
    Script->>Script: Read agent/.env
    Script->>CLI: uv run agentcore launch<br/>--env KEY=VALUE
    CLI->>AWS: Deploy agent.py
    AWS-->>CLI: Return AGENT_RUNTIME_ARN
    CLI-->>Script: Print ARN
    Script->>CLI: uv run agentcore status
    CLI-->>Script: Extract Agent ARN
    Script->>Server: Update server/.env<br/>AGENT_RUNTIME_ARN=...
    Script-->>Dev: Deployment complete
    
    Note over Dev,Server: Server can now generate<br/>signed URLs
```

**AWS AgentCore Deployment Workflow**

The deployment process is automated through `scripts/launch.sh`. The script reads environment variables from `agent/.env`, constructs an `agentcore launch` command with `--env` flags for each variable, and deploys the agent to AWS. After deployment, it extracts the `AGENT_RUNTIME_ARN` from `agentcore status` output and updates `server/.env`, enabling the server to generate signed WebSocket URLs for client connections.

Sources: [deployment/aws-agentcore-websocket/scripts/launch.sh:1-95](), [deployment/aws-agentcore-websocket/README.md:102-113]()

### Server Implementation

The server component generates signed WebSocket URLs for client authentication:

**Key Functions:**
- `@app.post("/start")` → Entry point returning `{"ws_url": "wss://..."}`
- `Credentials(access_key_id, secret_access_key)` → AWS credential object
- `AWSRequest(method="GET", url=ws_url)` → Request object for signing
- `SigV4QueryAuth(credentials, "bedrock-agentcore", region).add_auth(aws_request)` → Adds SigV4 signature to query string
- `LOCAL_AGENT=1` environment variable → Bypass AWS and return `ws://localhost:8080/ws` for local testing

Sources: [deployment/aws-agentcore-websocket/server/server.py:42-87](), [deployment/aws-agentcore-websocket/server/README.md:38-45]()

## AWS AgentCore Pipeline Integration

The `aws-agentcore/` example demonstrates integrating AgentCore-hosted agents directly into Pipecat pipelines using `AWSAgentCoreProcessor`.

### Agent Types

| Agent File | Framework | Capabilities | Model |
|------------|-----------|--------------|-------|
| `dummy_agent.py` | `BedrockAgentCoreApp` | Simulates long-running tasks with progress reporting | N/A |
| `code_agent.py` | Strands Agent | Writes and executes Python code via `AgentCoreCodeInterpreter` | `us.anthropic.claude-3-7-sonnet-20250219-v1:0` |

Sources: [aws-agentcore/agents/dummy_agent.py:1-30](), [aws-agentcore/agents/code_agent.py:1-57]()

### Pipeline Integration Pattern

```mermaid
graph LR
    Input["transport.input()"]
    STT["DeepgramSTTService"]
    Transcript["TranscriptProcessor.user()"]
    ContextUser["context_aggregator.user()"]
    Agent["AWSAgentCoreProcessor<br/>(agentArn=AWS_AGENT_ARN)"]
    TTS["CartesiaTTSService"]
    Output["transport.output()"]
    TranscriptAsst["TranscriptProcessor.assistant()"]
    ContextAsst["context_aggregator.assistant()"]
    
    Input --> STT
    STT --> Transcript
    Transcript --> ContextUser
    ContextUser --> Agent
    Agent --> TTS
    TTS --> Output
    Output --> TranscriptAsst
    TranscriptAsst --> ContextAsst
```

**AgentCore Pipeline Integration**

The `bot.py` implementation uses `AWSAgentCoreProcessor(agentArn=os.getenv("AWS_AGENT_ARN"))` as a drop-in replacement for traditional LLM services. User transcripts flow through `DeepgramSTTService` → `TranscriptProcessor.user()` → `context_aggregator.user()` → `AWSAgentCoreProcessor` → `CartesiaTTSService`. The agent receives only the last user message by default and manages its own memory internally via AgentCore capabilities.

Sources: [aws-agentcore/bot.py:59-126](), [aws-agentcore/README.md:1-11]()

### Code Agent Implementation

The code agent uses the Strands framework with the AgentCore Code Interpreter tool:

**Key Components:**
- `AgentCoreCodeInterpreter(region=REGION, auto_create=True)` → Tool for executing Python code
- `Agent(model=MODEL_ID, system_prompt=..., tools=[code_interpreter.code_interpreter])` → Strands agent configuration
- `async for event in agent.stream_async(payload.get("prompt", ""))` → Streams responses as they arrive
- `yield {"response": chunk}` → Returns text chunks for real-time TTS
- `yield {"done": True}` → Signals completion

The system prompt instructs the agent to use plain language suitable for TTS output, avoiding special formatting like bullet points or numbered lists.

Sources: [aws-agentcore/agents/code_agent.py:1-57](), [aws-agentcore/README.md:54-61]()

## Pipecat Cloud P2P WebRTC Deployment

### Deployment Architecture

```mermaid
graph TB
    subgraph Bot_Package["Bot Package"]
        BotPy["bot.py<br/>async def bot(runner_args)"]
        RunnerArgs["RunnerArguments<br/>(webrtc_connection, body)"]
        SmallWebRTCTransport["SmallWebRTCTransport<br/>(webrtc_connection=...)"]
        Pipeline["Pipeline<br/>(STT → LLM → TTS)"]
        
        BotPy -->|"Receives"| RunnerArgs
        RunnerArgs -->|"Contains"| SmallWebRTCTransport
        BotPy -->|"Creates"| Pipeline
    end
    
    subgraph Config["Deployment Configuration"]
        PyProject["pyproject.toml<br/>dependencies"]
        EnvFile[".env<br/>API keys"]
        PCCDeploy["pcc-deploy.toml<br/>(not in repo)"]
        
        PyProject -.->|"Specifies"| BotPy
        EnvFile -.->|"Loaded by"| BotPy
    end
    
    subgraph Client_App["Client Application"]
        AppTS["app.ts<br/>PipecatClient"]
        SmallWebRTCClientTransport["SmallWebRTCTransport<br/>(client-side)"]
        StartURL["POST baseUrl/start<br/>(Authorization: Bearer)"]
        
        AppTS -->|"Instantiates"| SmallWebRTCClientTransport
        AppTS -->|"startBotAndConnect"| StartURL
    end
    
    subgraph Pipecat_Cloud["Pipecat Cloud"]
        API["api.pipecat.daily.co"]
        Infrastructure["Cloud Infrastructure"]
        Container["Docker Container<br/>(pipecat-base image)"]
        
        StartURL -->|"Authenticates"| API
        API -->|"Provisions"| Infrastructure
        Infrastructure -->|"Spawns"| Container
        Container -->|"Executes"| BotPy
    end
    
    SmallWebRTCClientTransport <-->|"P2P WebRTC"| SmallWebRTCTransport
```

**Pipecat Cloud P2P WebRTC Architecture**

Pipecat Cloud deployment uses a runner-compatible bot entry point (`async def bot(runner_args)`) that receives a `RunnerArguments` object containing a `webrtc_connection`. The bot creates a `SmallWebRTCTransport` from this connection and runs the pipeline. Clients use the `@pipecat-ai/client-js` SDK with `SmallWebRTCTransport` to call `startBotAndConnect`, which posts to the Pipecat Cloud API with an API key. The platform provisions a Docker container running the bot, establishing a P2P WebRTC connection between client and bot.

Sources: [p2p-webrtc/pipecat-cloud/bot.py:113-144](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:158-179]()

### Bot Implementation

The bot entry point follows the Pipecat runner pattern:

**Entry Point Signature:**
```python
async def bot(runner_args: RunnerArguments):
    webrtc_connection: SmallWebRTCConnection = runner_args.webrtc_connection
```

**Transport Creation:**
```python
transport = SmallWebRTCTransport(
    webrtc_connection=webrtc_connection,
    params=TransportParams(
        audio_in_enabled=True,
        audio_in_filter=krisp_filter,  # Optional noise cancellation
        audio_out_enabled=True,
        vad_analyzer=SileroVADAnalyzer(),
    ),
)
```

**Runner Compatibility:**
The bot is compatible with the Pipecat runner via:
```python
if __name__ == "__main__":
    from pipecat.runner.run import main
    main()
```

This allows both local execution (`uv run python bot.py`) and cloud deployment.

Sources: [p2p-webrtc/pipecat-cloud/bot.py:113-150]()

### Client Implementation

The web client uses the Pipecat JavaScript SDK:

**Client Initialization:**
```typescript
const opts: PipecatClientOptions = {
  transport: new SmallWebRTCTransport(),
  enableMic: true,
  enableCam: true,
  callbacks: {
    onConnected: () => { ... },
    onBotReady: () => { ... },
    onUserTranscript: (transcript: TranscriptData) => { ... },
    onBotTranscript: (data: BotLLMTextData) => { ... },
    onTrackStarted: (track: MediaStreamTrack, participant?: Participant) => { ... }
  }
};
this.pcClient = new PipecatClient(opts);
```

**Connection Flow:**
```typescript
await this.pcClient.startBotAndConnect({
  endpoint: this.startUrl,  // e.g., "https://api.pipecat.daily.co/v1/public/${AGENT_NAME}/start"
  headers: headers,  // Authorization: Bearer ${apiKey}
  requestData: {
    createDailyRoom: false,
    enableDefaultIceServers: true,
    transport: "webrtc"
  }
});
```

Sources: [p2p-webrtc/pipecat-cloud/client/src/app.ts:40-179]()

### Configuration and Dependencies

**Python Dependencies (`pyproject.toml`):**
```toml
dependencies = [
    "pipecat-ai[cartesia,daily,deepgram,openai,runner,silero,webrtc]>=0.0.91",
    "pipecatcloud>=0.2.10",
]
```

**JavaScript Dependencies (`package.json`):**
```json
"dependencies": {
  "@pipecat-ai/client-js": "^1.4.1",
  "@pipecat-ai/small-webrtc-transport": "^1.7.1"
}
```

**Environment Variables:**
- Bot: `DEEPGRAM_API_KEY`, `OPENAI_API_KEY`, `CARTESIA_API_KEY` (loaded via `python-dotenv`)
- Client: `VITE_PIPECAT_BASE_URL`, `VITE_PIPECAT_PUBLIC_API` (Vite environment variables)

Sources: [p2p-webrtc/pipecat-cloud/pyproject.toml:1-19](), [p2p-webrtc/pipecat-cloud/client/package.json:1-24](), [p2p-webrtc/pipecat-cloud/client/env.example:1-2]()

## Deployment Comparison Matrix

| Aspect | AWS AgentCore WebSocket | AWS AgentCore Pipeline | Pipecat Cloud P2P WebRTC |
|--------|-------------------------|------------------------|--------------------------|
| **Bot Entry Point** | `@app.websocket async def agentcore_bot` | Standard pipeline with `AWSAgentCoreProcessor` | `async def bot(runner_args)` |
| **Transport** | `FastAPIWebsocketTransport` with `ProtobufFrameSerializer` | Daily/WebSocket/WebRTC | `SmallWebRTCTransport` with `SmallWebRTCConnection` |
| **Client Protocol** | WebSocket to AWS endpoint | Varies (Daily/WebSocket/WebRTC) | P2P WebRTC via Daily infrastructure |
| **Deployment Tool** | `agentcore` CLI via `scripts/launch.sh` | `agentcore` CLI | Pipecat runner / cloud platform |
| **Infrastructure** | AWS Bedrock AgentCore Runtime | AWS Bedrock AgentCore Runtime | Pipecat Cloud managed containers |
| **Agent Location** | Replaces entire pipeline | Replaces LLM only | Standard Pipecat pipeline |
| **Memory Management** | Agent-managed (internal) | Agent-managed (internal) | Context aggregator in pipeline |
| **Authentication** | SigV4 signed URLs | Standard AWS credentials | Bearer token API keys |
| **Use Case** | Full agent hosting with custom transport | Agent as reasoning engine in pipeline | Managed hosting with P2P connectivity |

Sources: [deployment/aws-agentcore-websocket/agent/agent.py:157-179](), [aws-agentcore/bot.py:59-126](), [p2p-webrtc/pipecat-cloud/bot.py:113-144]()

## Configuration Management

### AWS AgentCore Configuration

**Agent Environment Variables (`agent/.env`):**
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` → For Bedrock LLM access
- `DEEPGRAM_API_KEY` → Speech-to-text service
- `CARTESIA_API_KEY` → Text-to-speech service

**Server Environment Variables (`server/.env`):**
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` → For generating signed URLs
- `AGENT_RUNTIME_ARN` → Populated by `launch.sh` after deployment
- `LOCAL_AGENT=1` → Optional flag to bypass AWS and use local agent at `ws://localhost:8080/ws`

The `launch.sh` script reads `agent/.env`, passes variables to `agentcore launch --env KEY=VALUE`, then updates `server/.env` with the deployed agent's ARN.

Sources: [deployment/aws-agentcore-websocket/agent/env.example:1-6](), [deployment/aws-agentcore-websocket/server/README.md:1-59](), [deployment/aws-agentcore-websocket/scripts/launch.sh:4-95]()

### Pipecat Cloud Configuration

**Bot Configuration:**
Environment variables loaded via `python-dotenv`:
- `DEEPGRAM_API_KEY`, `OPENAI_API_KEY`, `CARTESIA_API_KEY` → AI service credentials
- `ENV` → Set to non-"local" for cloud deployment to enable `KrispFilter`

**Client Configuration:**
Vite environment variables in `.env`:
- `VITE_PIPECAT_BASE_URL` → API endpoint (e.g., `https://api.pipecat.daily.co/v1/public/${AGENT_NAME}`)
- `VITE_PIPECAT_PUBLIC_API` → API key for authentication

These are loaded via `import.meta.env` in TypeScript and passed in the `Authorization: Bearer` header.

Sources: [p2p-webrtc/pipecat-cloud/bot.py:27-28](), [p2p-webrtc/pipecat-cloud/client/env.example:1-2](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:34-38]()

## Local Development and Testing

### AWS AgentCore Local Testing

To test agent logic locally before deploying to AgentCore:

1. Run the agent locally:
```bash
cd agent
uv run python agent.py
```
This makes the agent reachable at `ws://localhost:8080/ws`.

2. Run the server with `LOCAL_AGENT=1`:
```bash
LOCAL_AGENT=1 uv run python server.py
```
The `/start` endpoint returns `ws://localhost:8080/ws` instead of a signed AWS URL.

3. Run the client normally to connect to the local agent.

Sources: [deployment/aws-agentcore-websocket/README.md:126-146](), [deployment/aws-agentcore-websocket/server/server.py:50-52]()

### Pipecat Cloud Local Testing

The bot can be run locally using the Pipecat runner:

```bash
uv run python bot.py
```

This launches a local server compatible with the SmallWebRTC transport, allowing client connections without cloud deployment.

Sources: [p2p-webrtc/pipecat-cloud/bot.py:146-150]()

## Detailed Documentation

For comprehensive information on each deployment approach:

- **AWS AgentCore WebSocket Deployment**: See [AWS AgentCore WebSocket Deployment](#4.1) for detailed setup, agent implementation, server configuration, and client integration
- **AWS AgentCore Pipeline Integration**: See [AWS AgentCore Pipeline Integration](#4.2) for integrating AgentCore-hosted agents into Pipecat pipelines using `AWSAgentCoreProcessor`
- **Pipecat Cloud P2P WebRTC**: See [Pipecat Cloud P2P WebRTC](#4.3) for bot packaging, runner integration, and managed deployment

Sources: All files in [deployment/aws-agentcore-websocket/](), [aws-agentcore/](), [p2p-webrtc/pipecat-cloud/]()

---

# Page: AWS AgentCore WebSocket Deployment

# AWS AgentCore WebSocket Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/aws-agentcore-websocket/.gitignore](deployment/aws-agentcore-websocket/.gitignore)
- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/client/README.md](deployment/aws-agentcore-websocket/client/README.md)
- [deployment/aws-agentcore-websocket/client/index.html](deployment/aws-agentcore-websocket/client/index.html)
- [deployment/aws-agentcore-websocket/client/package-lock.json](deployment/aws-agentcore-websocket/client/package-lock.json)
- [deployment/aws-agentcore-websocket/client/package.json](deployment/aws-agentcore-websocket/client/package.json)
- [deployment/aws-agentcore-websocket/client/src/app.ts](deployment/aws-agentcore-websocket/client/src/app.ts)
- [deployment/aws-agentcore-websocket/client/src/style.css](deployment/aws-agentcore-websocket/client/src/style.css)
- [deployment/aws-agentcore-websocket/client/tsconfig.json](deployment/aws-agentcore-websocket/client/tsconfig.json)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)

</details>



This page documents the deployment pattern for hosting Pipecat bots on **Amazon Bedrock AgentCore Runtime** using WebSocket communication. This approach separates the agent runtime (hosted on AWS) from a lightweight proxy server that generates signed WebSocket URLs for client connections.

**Scope**: This page covers the WebSocket-based AgentCore deployment architecture. For information about integrating Pipecat pipelines directly with AgentCore agents, see [AWS AgentCore Pipeline Integration](#4.2). For general cloud deployment patterns, see [Cloud Deployment Examples](#4).

**Sources**: [deployment/aws-agentcore-websocket/README.md:1-173]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        WebClient["Web Client<br/>client/src/app.ts"]
        Browser["Browser<br/>localhost:5173"]
    end
    
    subgraph "Server Layer"
        FastAPI["FastAPI Server<br/>server/server.py<br/>localhost:7860"]
        StartEndpoint["/start endpoint<br/>Generates signed URL"]
    end
    
    subgraph "AWS Bedrock AgentCore Runtime"
        AgentCoreRuntime["AgentCore Runtime<br/>wss://bedrock-agentcore.<region>.amazonaws.com"]
        Agent["BedrockAgentCoreApp<br/>agent/agent.py"]
        Pipeline["Pipecat Pipeline<br/>STT → LLM → TTS"]
    end
    
    subgraph "External Services"
        Deepgram["Deepgram STT"]
        Bedrock["AWS Bedrock LLM<br/>Nova 2 Lite"]
        Cartesia["Cartesia TTS"]
    end
    
    Browser --> WebClient
    WebClient -->|"1. POST /start"| StartEndpoint
    StartEndpoint -->|"2. Signed WS URL"| WebClient
    WebClient -->|"3. WebSocket connect"| AgentCoreRuntime
    AgentCoreRuntime --> Agent
    Agent --> Pipeline
    Pipeline --> Deepgram
    Pipeline --> Bedrock
    Pipeline --> Cartesia
    
    FastAPI --> StartEndpoint
```

**Diagram: Three-tier deployment architecture**

The architecture consists of three independent components:

1. **Client**: Web application using `PipecatClient` with `WebSocketTransport`
2. **Server**: FastAPI application that generates AWS SigV4-signed WebSocket URLs
3. **Agent**: Pipecat bot running as a `BedrockAgentCoreApp` on AWS infrastructure

This separation allows the agent to scale independently on AWS while the server remains lightweight and stateless.

**Sources**: [deployment/aws-agentcore-websocket/README.md:1-173](), [deployment/aws-agentcore-websocket/agent/agent.py:1-180](), [deployment/aws-agentcore-websocket/server/server.py:1-94]()

---

## Agent Implementation

### BedrockAgentCoreApp Entry Point

The agent is implemented as a `BedrockAgentCoreApp` application in [agent/agent.py:1-180](). The key entry point is the `agentcore_bot` WebSocket handler:

```mermaid
graph LR
    App["BedrockAgentCoreApp<br/>line 33"]
    Decorator["@app.websocket<br/>line 157"]
    Handler["agentcore_bot()<br/>line 158"]
    Transport["FastAPIWebsocketTransport<br/>line 162"]
    RunBot["run_bot()<br/>line 46"]
    
    App --> Decorator
    Decorator --> Handler
    Handler --> Transport
    Handler --> RunBot
```

**Diagram: BedrockAgentCoreApp handler registration**

The `agentcore_bot` function at [agent/agent.py:157-174]() serves as the WebSocket endpoint when running on AgentCore Runtime. It accepts incoming WebSocket connections, creates a `FastAPIWebsocketTransport` with Protobuf serialization, and invokes the `run_bot` function.

**Sources**: [agent/agent.py:33-180]()

### Pipeline Configuration

| Component | Class/Service | Configuration |
|-----------|---------------|---------------|
| **Speech-to-Text** | `DeepgramSTTService` | API key from environment |
| **Text-to-Speech** | `CartesiaTTSService` | Voice ID: `71a7ad14-091c-4e8e-a314-022ece01c121` (British Reading Lady) |
| **Language Model** | `AWSBedrockLLMService` | Model: `us.amazon.nova-2-lite-v1:0`, Temperature: 0.8 |
| **VAD** | `SileroVADAnalyzer` | Stop threshold: 0.2 seconds |
| **Turn Detection** | `LocalSmartTurnAnalyzerV3` | Enabled for conversation flow |
| **Serialization** | `ProtobufFrameSerializer` | Binary protocol for efficiency |

The pipeline at [agent/agent.py:113-124]() follows the standard Pipecat flow:

```
transport.input() → rtvi → stt → context_aggregator.user() → llm → tts → transport.output() → context_aggregator.assistant()
```

**Sources**: [agent/agent.py:46-155]()

### Function Calling Implementation

The agent demonstrates function calling with two registered functions:

```mermaid
graph TB
    LLM["AWSBedrockLLMService<br/>line 57"]
    
    subgraph "Registered Functions"
        Weather["get_current_weather<br/>line 64"]
        Restaurant["get_restaurant_recommendation<br/>line 65"]
    end
    
    subgraph "Function Implementations"
        WeatherImpl["fetch_weather_from_api<br/>line 38"]
        RestaurantImpl["fetch_restaurant_recommendation<br/>line 42"]
    end
    
    subgraph "Event Handler"
        Handler["on_function_calls_started<br/>line 67"]
        TTSSpeak["TTSSpeakFrame<br/>'Let me check on that.'"]
    end
    
    LLM --> Weather
    LLM --> Restaurant
    Weather --> WeatherImpl
    Restaurant --> RestaurantImpl
    LLM --> Handler
    Handler --> TTSSpeak
```

**Diagram: Function calling registration and event handling**

Functions are defined using `FunctionSchema` at [agent/agent.py:71-98]() and registered with the LLM service. When function calls begin, the `on_function_calls_started` event handler at [agent/agent.py:67-69]() queues a `TTSSpeakFrame` to provide immediate feedback to the user.

**Sources**: [agent/agent.py:38-98]()

### Transport Configuration

The `FastAPIWebsocketTransport` is configured with specific parameters at [agent/agent.py:162-172]():

- `audio_in_enabled=True`: Accept audio input from client
- `audio_out_enabled=True`: Send audio output to client
- `add_wav_header=False`: Raw audio frames without WAV headers
- `vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.2))`: Voice activity detection
- `turn_analyzer=LocalSmartTurnAnalyzerV3()`: Smart turn-taking
- `serializer=ProtobufFrameSerializer()`: Binary serialization for efficiency

**Sources**: [agent/agent.py:162-172]()

---

## Server Implementation

### URL Generation Server

The server at [server/server.py:1-94]() is a minimal FastAPI application with a single purpose: generating signed WebSocket URLs for clients to connect to the AgentCore-hosted agent.

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Server as "FastAPI Server<br/>server.py"
    participant AWS as "AWS SigV4Auth"
    
    Client->>Server: POST /start
    Server->>Server: Load AWS credentials<br/>from environment
    Server->>Server: Construct WebSocket URL<br/>wss://bedrock-agentcore...
    Server->>AWS: Create AWSRequest
    Server->>AWS: SigV4QueryAuth.add_auth()
    AWS-->>Server: Signed URL with query params
    Server-->>Client: {"ws_url": "wss://...&X-Amz-Signature=..."}
```

**Diagram: Signed URL generation flow**

**Sources**: [server/server.py:42-87]()

### Start Endpoint Implementation

The `/start` endpoint at [server/server.py:42-87]() implements the following logic:

| Step | Code Location | Description |
|------|---------------|-------------|
| **1. Check Local Mode** | [server/server.py:50-52]() | If `LOCAL_AGENT=1`, return `ws://localhost:8080/ws` |
| **2. Load Environment** | [server/server.py:54-64]() | Validate `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AGENT_RUNTIME_ARN`, `AWS_REGION` |
| **3. Construct URL** | [server/server.py:68]() | Build WebSocket URL with URL-encoded ARN |
| **4. Create Credentials** | [server/server.py:71]() | Create `Credentials` object from access key and secret |
| **5. Sign Request** | [server/server.py:74-77]() | Use `SigV4QueryAuth` to add signature to query string |
| **6. Return URL** | [server/server.py:82]() | Return signed URL in response |

The signed URL includes AWS SigV4 authentication parameters in the query string, allowing the client to connect directly to AgentCore without storing AWS credentials client-side.

**Sources**: [server/server.py:42-87]()

### Local Development Mode

When `LOCAL_AGENT=1` is set, the server bypasses AWS URL generation and returns `ws://localhost:8080/ws`, enabling local testing of agent logic before deployment. This is documented at [deployment/aws-agentcore-websocket/README.md:126-145]().

**Sources**: [server/server.py:50-52](), [server/README.md:38-45]()

---

## Client Implementation

### PipecatClient Setup

The TypeScript client at [client/src/app.ts:1-245]() uses the Pipecat JavaScript SDK to establish a WebSocket connection through the server proxy.

```mermaid
graph TB
    subgraph "WebsocketClientApp Class"
        Constructor["constructor()<br/>line 31"]
        SetupDOM["setupDOMElements()<br/>line 45"]
        SetupListeners["setupEventListeners()<br/>line 59"]
        Connect["connect()<br/>line 146"]
        Disconnect["disconnect()<br/>line 214"]
    end
    
    subgraph "PipecatClient Dependencies"
        PCClient["PipecatClient<br/>@pipecat-ai/client-js"]
        WSTransport["WebSocketTransport<br/>@pipecat-ai/websocket-transport"]
    end
    
    subgraph "Media Handling"
        SetupTracks["setupMediaTracks()<br/>line 95"]
        SetupTrackListeners["setupTrackListeners()<br/>line 107"]
        SetupAudioTrack["setupAudioTrack()<br/>line 130"]
    end
    
    Constructor --> SetupDOM
    Constructor --> SetupListeners
    Connect --> PCClient
    Connect --> WSTransport
    Connect --> SetupTracks
    Connect --> SetupTrackListeners
    SetupTracks --> SetupAudioTrack
```

**Diagram: Client class structure and initialization flow**

**Sources**: [client/src/app.ts:23-244]()

### Connection Flow

The `connect` method at [client/src/app.ts:146-209]() implements the following sequence:

1. **Initialize Devices**: Call `pcClient.initDevices()` to request microphone access
2. **Start Bot**: Call `pcClient.startBotAndConnect()` with endpoint `http://localhost:7860/start`
3. **WebSocket Connection**: The SDK fetches the signed URL from `/start` and connects
4. **Setup Callbacks**: Register event handlers for connection, transcripts, and errors
5. **Setup Media**: Configure audio tracks when bot becomes ready

**Sources**: [client/src/app.ts:146-209]()

### Event Callbacks

| Callback | Location | Purpose |
|----------|----------|---------|
| `onConnected` | [client/src/app.ts:156-160]() | Update UI state and enable disconnect button |
| `onDisconnected` | [client/src/app.ts:161-166]() | Reset UI state and enable connect button |
| `onBotReady` | [client/src/app.ts:167-170]() | Setup media tracks when agent is ready |
| `onUserTranscript` | [client/src/app.ts:171-175]() | Log final user transcripts |
| `onBotTranscript` | [client/src/app.ts:176]() | Log bot responses |
| `onMessageError` | [client/src/app.ts:177]() | Handle message-level errors |
| `onError` | [client/src/app.ts:178]() | Handle connection errors |

**Sources**: [client/src/app.ts:156-178]()

### Track Handling

The client implements two approaches to handling audio tracks:

1. **Initial Setup**: `setupMediaTracks()` at [client/src/app.ts:95-101]() checks for available tracks when bot becomes ready
2. **Dynamic Updates**: `setupTrackListeners()` at [client/src/app.ts:107-124]() registers handlers for `RTVIEvent.TrackStarted` and `RTVIEvent.TrackStopped`

When an audio track is detected, `setupAudioTrack()` at [client/src/app.ts:130-140]() creates a `MediaStream` and assigns it to the `HTMLAudioElement` for playback.

**Sources**: [client/src/app.ts:95-140]()

---

## Deployment Process

### AgentCore CLI Workflow

```mermaid
graph TB
    Configure["agentcore configure<br/>-e agent/agent.py"]
    Launch["scripts/launch.sh"]
    Status["agentcore status"]
    Destroy["agentcore destroy"]
    
    subgraph "Launch Script Steps"
        ReadEnv["Read agent/.env<br/>line 24"]
        BuildCmd["Build launch command<br/>line 19"]
        ExecLaunch["Execute agentcore launch<br/>line 64"]
        ExtractARN["Extract Agent ARN<br/>line 73"]
        UpdateServerEnv["Update server/.env<br/>line 87"]
    end
    
    Configure --> Launch
    Launch --> ReadEnv
    ReadEnv --> BuildCmd
    BuildCmd --> ExecLaunch
    ExecLaunch --> ExtractARN
    ExtractARN --> UpdateServerEnv
    UpdateServerEnv --> Status
    Status --> Destroy
```

**Diagram: Deployment workflow using agentcore CLI and launch script**

**Sources**: [scripts/launch.sh:1-95](), [README.md:79-112]()

### Launch Script Details

The [scripts/launch.sh:1-95]() script automates three critical steps:

**Step 1: Launch Agent** ([scripts/launch.sh:8-64]())
- Reads environment variables from `agent/.env`
- Skips `PIPECAT_LOCAL_DEV` variable
- Builds `agentcore launch` command with `--env` flags for each variable
- Executes with `--auto-update-on-conflict` flag

**Step 2: Extract Agent ARN** ([scripts/launch.sh:67-75]())
- Runs `agentcore status` command
- Parses output to extract Agent ARN
- Removes box formatting characters

**Step 3: Update Server Environment** ([scripts/launch.sh:78-94]())
- Updates `AGENT_RUNTIME_ARN` in `server/.env`
- Creates or replaces existing value
- Enables server to generate correct signed URLs

**Sources**: [scripts/launch.sh:1-95]()

### Configuration Commands

| Command | Purpose | Reference |
|---------|---------|-----------|
| `agentcore configure -e agent/agent.py` | Initialize agent configuration | [README.md:82-87]() |
| `agentcore configure list` | List all configured agents | [README.md:94]() |
| `agentcore configure set-default <name>` | Set default agent for operations | [README.md:96-97]() |
| `./scripts/launch.sh` | Deploy agent to AgentCore Runtime | [README.md:106-112]() |
| `agentcore status` | View agent status and logs | [README.md:158-160]() |
| `agentcore destroy` | Delete agent from AgentCore | [README.md:165-167]() |

**Sources**: [README.md:79-168]()

---

## Environment Configuration

### Agent Environment Variables

The agent requires the following environment variables in `agent/.env`:

| Variable | Purpose | Used In |
|----------|---------|---------|
| `AWS_ACCESS_KEY_ID` | AWS credentials for Bedrock LLM | [agent/agent.py:56-60]() |
| `AWS_SECRET_ACCESS_KEY` | AWS credentials for Bedrock LLM | [agent/agent.py:56-60]() |
| `AWS_REGION` | AWS region for Bedrock service | [agent/agent.py:56-60]() |
| `DEEPGRAM_API_KEY` | Speech-to-text service credentials | [agent/agent.py:49]() |
| `CARTESIA_API_KEY` | Text-to-speech service credentials | [agent/agent.py:51-54]() |

These variables are automatically passed to the AgentCore Runtime by the launch script at [scripts/launch.sh:22-52]().

**Sources**: [agent/env.example:1-6](), [README.md:43-56]()

### Server Environment Variables

The server requires the following environment variables in `server/.env`:

| Variable | Purpose | Used In |
|----------|---------|---------|
| `AWS_ACCESS_KEY_ID` | Credentials for signing WebSocket URLs | [server/server.py:55]() |
| `AWS_SECRET_ACCESS_KEY` | Credentials for signing WebSocket URLs | [server/server.py:56]() |
| `AWS_REGION` | Region for AgentCore endpoint | [server/server.py:58]() |
| `AGENT_RUNTIME_ARN` | ARN of deployed agent (auto-populated by launch script) | [server/server.py:57]() |
| `LOCAL_AGENT` | Set to `1` to use local agent instead | [server/server.py:51]() |

The `AGENT_RUNTIME_ARN` is automatically populated by the launch script at [scripts/launch.sh:87-91]() after deployment.

**Sources**: [server/README.md:7-19](), [server/server.py:50-64]()

### IAM Permissions

The AWS IAM user requires these managed policies:

- `BedrockAgentCoreFullAccess`: For agent management operations
- Custom policy for CLI permissions as specified in [Amazon Bedrock AgentCore Runtime Permissions](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-permissions.html#runtime-permissions-starter-toolkit)

**Sources**: [README.md:16-23]()

---

## Local Development Mode

### Testing Agent Locally

To test agent logic before deploying to AgentCore:

**Terminal 1 - Agent** ([README.md:130-135]()):
```bash
cd agent
uv run python agent.py
```

This runs the agent locally, making it reachable at `ws://localhost:8080/ws`. The agent uses the same code but runs in local mode instead of being invoked by the `@app.websocket` decorator.

**Terminal 2 - Server** ([README.md:139-143]()):
```bash
LOCAL_AGENT=1 uv run python server.py
```

Setting `LOCAL_AGENT=1` causes the server to return `ws://localhost:8080/ws` instead of generating AWS signed URLs.

**Terminal 3 - Client**:
```bash
cd client
npm run dev
```

The client connects through the server as usual, but traffic routes to the local agent instead of AWS.

**Sources**: [README.md:126-145](), [server/README.md:38-45]()

### Local Mode Flow

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant Server as "Local Server<br/>LOCAL_AGENT=1"
    participant Agent as "Local Agent<br/>ws://localhost:8080"
    
    Client->>Server: POST /start
    Server-->>Client: {"ws_url": "ws://localhost:8080/ws"}
    Client->>Agent: WebSocket connect
    Agent->>Agent: FastAPIWebsocketTransport
    Agent->>Agent: run_bot()
    Agent-->>Client: Audio and transcripts
```

**Diagram: Local development connection flow**

This mode enables rapid iteration without deploying to AWS for each change.

**Sources**: [README.md:126-145](), [server/server.py:50-52]()

---

## Dependencies and Requirements

### Agent Dependencies

The agent project at [agent/pyproject.toml:1-10]() requires:

- `bedrock-agentcore`: AWS SDK for AgentCore Runtime integration
- `pipecat-ai[aws,cartesia,daily,deepgram,runner,silero,websocket,local-smart-turn-v3]`: Pipecat framework with required service integrations

Python version: `>=3.10`

**Sources**: [agent/pyproject.toml:1-10]()

### Server Dependencies

The server uses standard Python packages (installed via `uv sync`):
- `fastapi`: Web framework for `/start` endpoint
- `uvicorn`: ASGI server
- `botocore`: AWS request signing utilities
- `python-dotenv`: Environment variable loading

**Sources**: [server/server.py:7-19]()

### Client Dependencies

The client at [client/package.json:1-25]() requires:

| Package | Version | Purpose |
|---------|---------|---------|
| `@pipecat-ai/client-js` | ^1.5.0 | Core Pipecat client SDK |
| `@pipecat-ai/websocket-transport` | ^1.5.0 | WebSocket transport implementation |
| `protobufjs` | ^7.4.0 | Protobuf message handling |
| `typescript` | ^5.8.3 | TypeScript compilation |
| `vite` | ^6.3.5 | Development server and build tool |

**Sources**: [client/package.json:1-25]()

---

## Logging and Monitoring

### Agent Logs

Agent logs are available through AWS CloudWatch Logs. The launch script provides a tail command at [scripts/launch.sh:109-112]() that follows this pattern:

```bash
aws logs tail /aws/bedrock-agentcore/runtimes/<runtime-id> \
  --log-stream-name-prefix "2025/11/19/[runtime-logs]" \
  --follow
```

The `agentcore status` command at [README.md:158-160]() also displays this tail command.

**Sources**: [README.md:147-160]()

### Client Debug Log

The client includes a debug panel at [client/index.html:24-27]() that displays timestamped events:

- Connection status updates
- User transcripts (blue)
- Bot transcripts (green)
- Error messages

The logging implementation at [client/src/app.ts:67-79]() appends entries with ISO timestamps and color-coding based on message type.

**Sources**: [client/src/app.ts:67-79](), [client/src/style.css:77-98]()

---

## Key Architectural Decisions

| Decision | Rationale | Implementation |
|----------|-----------|----------------|
| **Separate Server for URL Generation** | Keeps AWS credentials off client; enables client-side connection | [server/server.py:42-87]() |
| **Protobuf Serialization** | Reduces bandwidth for real-time audio streaming | [agent/agent.py:170]() |
| **SigV4 Query String Auth** | WebSocket-compatible authentication method | [server/server.py:77]() |
| **Local Development Mode** | Enables testing without AWS deployment | [server/server.py:50-52]() |
| **Automatic ARN Update** | Streamlines deployment workflow | [scripts/launch.sh:78-94]() |
| **Function Call Feedback** | Improves UX during function execution | [agent/agent.py:67-69]() |

**Sources**: [README.md:1-173](), [agent/agent.py:1-180](), [server/server.py:1-94]()

---

# Page: AWS AgentCore Pipeline Integration

# AWS AgentCore Pipeline Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aws-agentcore/.gitignore](aws-agentcore/.gitignore)
- [aws-agentcore/README.md](aws-agentcore/README.md)
- [aws-agentcore/agents/.dockerignore](aws-agentcore/agents/.dockerignore)
- [aws-agentcore/agents/code_agent.py](aws-agentcore/agents/code_agent.py)
- [aws-agentcore/agents/dummy_agent.py](aws-agentcore/agents/dummy_agent.py)
- [aws-agentcore/agents/requirements.txt](aws-agentcore/agents/requirements.txt)
- [aws-agentcore/bot.py](aws-agentcore/bot.py)
- [aws-agentcore/env.example](aws-agentcore/env.example)
- [aws-agentcore/pyproject.toml](aws-agentcore/pyproject.toml)

</details>



## Purpose and Scope

This document describes the integration of AWS Bedrock AgentCore-hosted agents into Pipecat pipelines. In this architecture pattern, an agent deployed to AWS AgentCore Runtime takes the place of a traditional LLM service in the Pipecat pipeline. User speech is transcribed to text and sent to the AgentCore agent, which performs agentic work (such as code execution, tool calling, or multi-step reasoning) and streams responses back to be synthesized as speech.

This differs from the WebSocket deployment pattern documented in [AWS AgentCore WebSocket Deployment](#4.1), where a separate FastAPI server acts as a WebSocket proxy to AgentCore. In the pipeline integration pattern, the Pipecat bot directly invokes the AgentCore agent through the `AWSAgentCoreProcessor`.

The example implementation is located in the `aws-agentcore/` directory and demonstrates both simple and complex agent patterns.

Sources: [aws-agentcore/README.md:1-6]()

## Architecture Overview

The AgentCore pipeline integration follows a three-component architecture:

```mermaid
graph TB
    subgraph "Client Layer"
        Client["Client<br/>(Web/Mobile/Phone)"]
    end
    
    subgraph "Pipecat Pipeline"
        Transport["Transport<br/>(Daily/WebRTC/WebSocket)"]
        STT["DeepgramSTTService"]
        TranscriptUser["TranscriptProcessor.user()"]
        ContextUser["LLMContextAggregatorPair.user()"]
        AgentCore["AWSAgentCoreProcessor<br/>agentArn=AWS_AGENT_ARN"]
        TTS["CartesiaTTSService"]
        TranscriptAssistant["TranscriptProcessor.assistant()"]
        ContextAssistant["LLMContextAggregatorPair.assistant()"]
    end
    
    subgraph "AWS Bedrock AgentCore Runtime"
        AgentRuntime["AgentCore Runtime"]
        AgentApp["BedrockAgentCoreApp"]
        AgentLogic["Agent Logic<br/>(dummy_agent.py or code_agent.py)"]
    end
    
    Client --> Transport
    Transport --> STT
    STT --> TranscriptUser
    TranscriptUser --> ContextUser
    ContextUser --> AgentCore
    AgentCore --> AgentRuntime
    AgentRuntime --> AgentApp
    AgentApp --> AgentLogic
    AgentLogic --> AgentApp
    AgentApp --> AgentRuntime
    AgentRuntime --> AgentCore
    AgentCore --> TTS
    TTS --> Transport
    Transport --> TranscriptAssistant
    TranscriptAssistant --> ContextAssistant
    ContextAssistant --> Transport
```

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `bot.py` | Pipecat pipeline orchestration | [aws-agentcore/bot.py:59-126]() |
| `AWSAgentCoreProcessor` | Pipecat service for invoking AgentCore | [aws-agentcore/bot.py:69]() |
| `BedrockAgentCoreApp` | AgentCore application wrapper | [aws-agentcore/agents/dummy_agent.py:5]() |
| Agent implementations | Business logic (dummy or code) | [aws-agentcore/agents/]() |

Unlike traditional LLM integrations, the agent receives only the last user message by default, not the full conversation context. Agent implementations can manage their own memory using AgentCore's built-in memory capabilities.

Sources: [aws-agentcore/bot.py:59-126](), [aws-agentcore/README.md:5-7]()

## Agent Implementation Structure

### BedrockAgentCoreApp Framework

AgentCore agents are built using the `BedrockAgentCoreApp` framework, which provides a standardized entry point for agent invocation:

```mermaid
graph LR
    subgraph "Agent File Structure"
        App["BedrockAgentCoreApp<br/>app = BedrockAgentCoreApp()"]
        Entrypoint["@app.entrypoint<br/>async def invoke(payload, context)"]
        Logic["Agent Logic<br/>(async generator or return)"]
        Run["app.run()<br/>(for local testing)"]
    end
    
    App --> Entrypoint
    Entrypoint --> Logic
    Logic --> Entrypoint
    Run --> App
```

All agent implementations follow this pattern:

1. **Instantiate the app**: `app = BedrockAgentCoreApp()`
2. **Define the entrypoint**: Decorate an async function with `@app.entrypoint`
3. **Process the payload**: Extract `prompt` or other data from the payload dictionary
4. **Yield or return responses**: Stream with `yield` or return single response
5. **Support local testing**: Include `if __name__ == "__main__": app.run()`

Sources: [aws-agentcore/agents/dummy_agent.py:1-30](), [aws-agentcore/agents/code_agent.py:14-56]()

### Dummy Agent: Simulated Processing

The dummy agent demonstrates the basic streaming pattern for long-running tasks:

```mermaid
sequenceDiagram
    participant Runtime as "AgentCore Runtime"
    participant Agent as "dummy_agent.invoke()"
    
    Runtime->>Agent: "invoke({'prompt': 'user request'})"
    Agent->>Runtime: "yield {'response': 'Handling...'}"
    Note over Agent: await asyncio.sleep(5)
    Agent->>Runtime: "yield {'response': 'Still working...'}"
    Note over Agent: await asyncio.sleep(5)
    Agent->>Runtime: "yield {'response': 'Finished!'}"
```

The dummy agent at [aws-agentcore/agents/dummy_agent.py:8-26]() shows:
- How to extract the `prompt` from the payload
- Progressive yielding for streaming responses
- Simulated async processing with `asyncio.sleep()`
- Optional non-streamed response (commented out)

This agent is useful for testing the integration without requiring external dependencies or complex logic.

Sources: [aws-agentcore/agents/dummy_agent.py:1-30]()

### Code Agent: Strands Framework Integration

The code agent demonstrates production-ready agentic capabilities using AWS's Strands framework:

```mermaid
graph TB
    subgraph "Code Agent Components"
        Entrypoint["@app.entrypoint invoke()"]
        StrandsAgent["Strands Agent<br/>model=claude-3-7-sonnet"]
        CodeInterpreter["AgentCoreCodeInterpreter<br/>region=AWS_REGION"]
        SystemPrompt["System Prompt<br/>(TTS-optimized)"]
    end
    
    subgraph "Agent Capabilities"
        AlgoSolving["Algorithmic Problem Solving"]
        CodeExec["Python Code Execution"]
        Streaming["Real-time Streaming"]
        TTS["TTS-Friendly Output"]
    end
    
    Entrypoint --> StrandsAgent
    StrandsAgent --> CodeInterpreter
    StrandsAgent --> SystemPrompt
    StrandsAgent --> AlgoSolving
    AlgoSolving --> CodeExec
    CodeExec --> Streaming
    SystemPrompt --> TTS
```

The code agent at [aws-agentcore/agents/code_agent.py:14-56]() implements:

**Agent Configuration:**
- **Model**: `us.anthropic.claude-3-7-sonnet-20250219-v1:0` [aws-agentcore/agents/code_agent.py:18]()
- **Tools**: `AgentCoreCodeInterpreter` for executing Python code [aws-agentcore/agents/code_agent.py:29]()
- **System Prompt**: Optimized for voice with TTS-friendly formatting [aws-agentcore/agents/code_agent.py:33-40]()

**Streaming Pattern:**
```
async for event in agent.stream_async(prompt):
    if "data" in event:
        yield {"response": event["data"]}
    elif "result" in event:
        yield {"done": True}
```

The system prompt specifically instructs the agent to avoid numbered lists and special formatting since output will be spoken aloud via TTS.

Sources: [aws-agentcore/agents/code_agent.py:1-56](), [aws-agentcore/README.md:53-61]()

## AWSAgentCoreProcessor in the Pipeline

### Processor Instantiation and Configuration

The `AWSAgentCoreProcessor` serves as the bridge between the Pipecat pipeline and the AgentCore Runtime:

```mermaid
graph LR
    subgraph "Pipeline Flow"
        ContextUser["context_aggregator.user()"]
        Processor["AWSAgentCoreProcessor<br/>agentArn=AWS_AGENT_ARN"]
        TTS["CartesiaTTSService"]
    end
    
    subgraph "Processor Behavior"
        InputFrame["LLMRunFrame or<br/>User message"]
        InvokeAgent["Invoke agent with<br/>last user message"]
        StreamResponse["Stream response<br/>chunks"]
    end
    
    ContextUser --> Processor
    Processor --> InputFrame
    InputFrame --> InvokeAgent
    InvokeAgent --> StreamResponse
    StreamResponse --> TTS
```

The processor is instantiated with the agent ARN:

```python
agent = AWSAgentCoreProcessor(agentArn=os.getenv("AWS_AGENT_ARN"))
```

This ARN identifies the deployed agent in AgentCore Runtime and is obtained during the agent deployment process.

Sources: [aws-agentcore/bot.py:69]()

### Context Management Differences

Unlike traditional LLM services that typically receive the full conversation history, the `AWSAgentCoreProcessor` sends only the last user message to the agent:

| Traditional LLM | AWSAgentCoreProcessor |
|-----------------|------------------------|
| Receives full `LLMContext` with all messages | Sends only last user message as `prompt` |
| Context managed by Pipecat | Agent manages its own memory (optional) |
| Stateless between turns | Can maintain state via AgentCore memory |

The pipeline still uses `LLMContextAggregatorPair` at [aws-agentcore/bot.py:87]() to record both user and assistant messages for transcript purposes, but the agent itself does not automatically receive this history.

Sources: [aws-agentcore/bot.py:82-100](), [aws-agentcore/README.md:7-8]()

### Pipeline Structure

The complete pipeline at [aws-agentcore/bot.py:89-101]() demonstrates the standard Pipecat pattern with the AgentCore processor:

```mermaid
graph TD
    Input["transport.input()"]
    STT["DeepgramSTTService"]
    TranscriptUser["transcript.user()"]
    ContextUser["context_aggregator.user()"]
    Agent["AWSAgentCoreProcessor"]
    TTS["CartesiaTTSService"]
    Output["transport.output()"]
    TranscriptAssistant["transcript.assistant()"]
    ContextAssistant["context_aggregator.assistant()"]
    
    Input --> STT
    STT --> TranscriptUser
    TranscriptUser --> ContextUser
    ContextUser --> Agent
    Agent --> TTS
    TTS --> Output
    Output --> TranscriptAssistant
    TranscriptAssistant --> ContextAssistant
```

**Pipeline Components:**
1. **Input Stream**: Audio frames from client
2. **STT**: Speech-to-text via Deepgram
3. **User Transcript**: Records user speech
4. **User Context**: Aggregates user messages
5. **Agent**: Invokes AgentCore with user message
6. **TTS**: Synthesizes agent response
7. **Output Stream**: Audio to client
8. **Assistant Transcript**: Records agent speech
9. **Assistant Context**: Aggregates agent responses

Sources: [aws-agentcore/bot.py:89-101]()

## Agent Deployment Workflow

### Prerequisites and Dependencies

The deployment process requires specific dependencies and AWS configuration:

**Dependencies** (from [aws-agentcore/pyproject.toml:6-17]()):
- `pipecat-ai[aws]` - Includes `AWSAgentCoreProcessor`
- `strands-agents` - AWS agentic framework (dev dependency)
- `strands-agents-tools` - Pre-built tools like Code Interpreter (dev dependency)
- `bedrock-agentcore-starter-toolkit>=0.1.25` - CLI tools (dev dependency)

**IAM Policies Required**:
- `BedrockAgentCoreFullAccess`
- Custom policy for CLI operations (see [aws-agentcore/README.md:66-71]())

**AWS Environment Variables**:
```
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=...
```

Sources: [aws-agentcore/pyproject.toml:1-23](), [aws-agentcore/README.md:64-81]()

### Deployment Commands

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "agentcore CLI"
    participant AWS as "AWS Bedrock AgentCore"
    
    Note over Dev,AWS: Configuration Phase
    Dev->>CLI: "uv run agentcore configure -e code_agent.py"
    CLI->>Dev: Interactive prompts
    Dev->>CLI: Accept defaults or customize
    CLI->>CLI: Write .bedrock_agentcore.yaml
    
    Note over Dev,AWS: Deployment Phase
    Dev->>CLI: "uv run agentcore launch"
    CLI->>AWS: Build and deploy agent
    AWS->>AWS: Create/update agent runtime
    AWS->>CLI: Return agent ARN
    CLI->>Dev: Display ARN
    
    Note over Dev,AWS: Validation Phase
    Dev->>CLI: "uv run agentcore invoke '{\"prompt\": \"test\"}'"
    CLI->>AWS: Test invocation
    AWS->>CLI: Return response
    CLI->>Dev: Display response
    
    Note over Dev,AWS: Status Check
    Dev->>CLI: "uv run agentcore status"
    CLI->>AWS: Query agent status
    AWS->>CLI: Return status and ARN
    CLI->>Dev: Display status
```

**Workflow Steps:**

1. **Navigate to agent directory**: `cd agents/`
2. **Configure agent**: `uv run agentcore configure -e code_agent.py` 
3. **Deploy agent**: `uv run agentcore launch`
4. **Copy ARN**: Save the output ARN to `.env` as `AWS_AGENT_ARN`
5. **Validate**: `uv run agentcore invoke '{"prompt": "test message"}'`
6. **Check status**: `uv run agentcore status` (to retrieve ARN later)

The configuration step creates a `.bedrock_agentcore.yaml` file that is used during deployment. This file is excluded from version control via [aws-agentcore/.gitignore:1]().

Sources: [aws-agentcore/README.md:84-120]()

### Agent ARN and Environment Configuration

The agent ARN uniquely identifies the deployed agent and must be configured in the bot environment:

**env.example structure** ([aws-agentcore/env.example:1-7]()):
```
AWS_AGENT_ARN=arn:aws:bedrock-agentcore:...
DEEPGRAM_API_KEY=...
CARTESIA_API_KEY=...
DAILY_API_KEY=... (optional, for Daily transport)
```

The ARN format follows AWS naming conventions: `arn:aws:bedrock-agentcore:region:account:agent/agent-id`

The bot loads this via `os.getenv("AWS_AGENT_ARN")` at [aws-agentcore/bot.py:69]().

Sources: [aws-agentcore/env.example:1-7](), [aws-agentcore/bot.py:69]()

## Data Flow Through the System

### Complete Request-Response Cycle

```mermaid
sequenceDiagram
    participant Client
    participant Transport
    participant STT as "DeepgramSTTService"
    participant Transcript as "TranscriptProcessor"
    participant Context as "LLMContextAggregator"
    participant Processor as "AWSAgentCoreProcessor"
    participant AgentCore as "AWS AgentCore Runtime"
    participant Agent as "Agent (code_agent.py)"
    participant TTS as "CartesiaTTSService"
    
    Note over Client,Agent: Connection Phase
    Client->>Transport: Connect
    Transport->>Transport: on_client_connected
    Transport->>Processor: LLMRunFrame
    
    Note over Client,Agent: User Input Phase
    Client->>Transport: Audio input (speech)
    Transport->>STT: Audio frames
    STT->>Transcript: Transcription text
    Transcript->>Transcript: Log user transcript
    Transcript->>Context: User message
    Context->>Context: Aggregate to LLMContext
    Context->>Processor: Last user message
    
    Note over Client,Agent: Agent Processing Phase
    Processor->>AgentCore: Invoke with payload={'prompt': 'user text'}
    AgentCore->>Agent: invoke(payload, context)
    Agent->>Agent: Process with Strands/tools
    
    loop Streaming Response
        Agent->>AgentCore: yield {'response': 'chunk'}
        AgentCore->>Processor: Response chunk
        Processor->>TTS: Text chunk
        TTS->>Transport: Audio frames
        Transport->>Client: Bot audio (speaker)
    end
    
    Agent->>AgentCore: yield {'done': True}
    
    Note over Client,Agent: Transcript Recording
    Transport->>Transcript: Bot response text
    Transcript->>Transcript: Log assistant transcript
    Transcript->>Context: Assistant message
    Context->>Context: Update LLMContext
```

**Frame Flow Details:**

1. **Initial Trigger**: `LLMRunFrame` queued at [aws-agentcore/bot.py:116]() after client connection
2. **User Speech**: Audio → STT → `TranscriptionMessage`
3. **Context Update**: User message added to `LLMContext`
4. **Agent Invocation**: Last message extracted and sent to AgentCore
5. **Streaming Response**: Agent yields response chunks
6. **Audio Synthesis**: Each chunk converted to speech via TTS
7. **Context Recording**: Assistant response added to `LLMContext`

Sources: [aws-agentcore/bot.py:59-126]()

### Event Handlers and Lifecycle

The bot implements standard Pipecat event handlers:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Connected: on_client_connected
    Connected --> Processing: LLMRunFrame queued
    Processing --> Processing: User speaks → Agent responds
    Processing --> Disconnected: on_client_disconnected
    Disconnected --> [*]: task.cancel()
    
    note right of Connected
        await task.queue_frames([LLMRunFrame()])
    end note
    
    note right of Processing
        Transcript events logged:
        - on_transcript_update
        - User and assistant messages
    end note
    
    note right of Disconnected
        Cleanup:
        - Cancel pipeline task
        - Save transcripts
    end note
```

**Event Handler Implementation:**

**on_client_connected** ([aws-agentcore/bot.py:112-116]()):
- Logs connection
- Queues `LLMRunFrame` to start conversation

**on_client_disconnected** ([aws-agentcore/bot.py:118-121]()):
- Logs disconnection
- Cancels pipeline task

**on_transcript_update** ([aws-agentcore/bot.py:74-80]()):
- Processes `TranscriptionMessage` frames
- Logs formatted transcript lines with timestamps
- Records both user and assistant messages

Sources: [aws-agentcore/bot.py:74-121]()

### Transport Support

The bot supports multiple transport types through the runner framework:

```mermaid
graph TB
    subgraph "Transport Configuration"
        Daily["DailyParams<br/>audio_in/out enabled<br/>Silero VAD<br/>LocalSmartTurnAnalyzerV3"]
        Twilio["FastAPIWebsocketParams<br/>audio_in/out enabled<br/>Silero VAD<br/>LocalSmartTurnAnalyzerV3"]
        WebRTC["TransportParams<br/>audio_in/out enabled<br/>Silero VAD<br/>LocalSmartTurnAnalyzerV3"]
    end
    
    subgraph "Common Features"
        VAD["SileroVADAnalyzer<br/>stop_secs=0.2"]
        Turn["LocalSmartTurnAnalyzerV3<br/>SmartTurnParams()"]
    end
    
    Daily --> VAD
    Daily --> Turn
    Twilio --> VAD
    Twilio --> Turn
    WebRTC --> VAD
    WebRTC --> Turn
```

The `transport_params` dictionary at [aws-agentcore/bot.py:37-56]() defines three transport configurations:

| Transport | Key | Use Case |
|-----------|-----|----------|
| Daily | `"daily"` | WebRTC rooms via Daily.co |
| Twilio | `"twilio"` | Phone calls via Twilio Media Streams |
| WebRTC | `"webrtc"` | Direct WebRTC (SmallWebRTC) |

All transports share:
- **VAD**: `SileroVADAnalyzer` with 0.2s stop threshold
- **Turn Detection**: `LocalSmartTurnAnalyzerV3` for conversation management
- **Audio**: Bidirectional audio enabled

The transport is selected via command-line arguments and instantiated by `create_transport()` at [aws-agentcore/bot.py:130]().

Sources: [aws-agentcore/bot.py:37-56]()

## Running the Bot

### Command-Line Execution

**SmallWebRTC Transport (default)**:
```bash
uv run python bot.py
```

**Daily Transport**:
```bash
uv run python bot.py -t daily -d
```

**Additional Options**:
- `-t <transport>` - Select transport type (daily, twilio, webrtc)
- `-d` - Enable Daily-specific features
- `--pipeline-idle-timeout-secs N` - Set idle timeout

The bot entry point at [aws-agentcore/bot.py:128-137]() follows the standard Pipecat runner pattern:
1. Accept `RunnerArguments` via the `bot()` async function
2. Create transport via `create_transport()`
3. Run the bot via `run_bot()`
4. Use `main()` from `pipecat.runner.run` for CLI execution

Sources: [aws-agentcore/bot.py:128-137](), [aws-agentcore/README.md:122-133]()

### Pipeline Metrics

The pipeline task is configured with metrics enabled:

```python
task = PipelineTask(
    pipeline,
    params=PipelineParams(
        enable_metrics=True,
        enable_usage_metrics=True,
    ),
)
```

This provides:
- Processing latency metrics
- Usage statistics for AI services
- Frame throughput measurements

Sources: [aws-agentcore/bot.py:103-110]()

## Configuration Reference

### Required Dependencies

**Core Runtime** ([aws-agentcore/pyproject.toml:6-8]()):
```toml
dependencies = [
    "pipecat-ai[cartesia,daily,deepgram,local-smart-turn-v3,openai,runner,silero,webrtc,aws]"
]
```

**Development Tools** ([aws-agentcore/pyproject.toml:11-17]()):
```toml
[dependency-groups]
dev = [
    "strands-agents",
    "strands-agents-tools",
    "bedrock-agentcore-starter-toolkit>=0.1.25",
    "pyright>=1.1.404,<2",
    "ruff>=0.12.11,<1",
]
```

**Agent Dependencies** ([aws-agentcore/agents/requirements.txt:1-4]()):
```
bedrock-agentcore
strands-agents
strands-agents-tools
```

Sources: [aws-agentcore/pyproject.toml:1-23](), [aws-agentcore/agents/requirements.txt:1-4]()

### Environment Variables Summary

| Variable | Purpose | Required | Example |
|----------|---------|----------|---------|
| `AWS_AGENT_ARN` | AgentCore agent identifier | Yes | `arn:aws:bedrock-agentcore:us-east-1:...` |
| `DEEPGRAM_API_KEY` | Speech-to-text service | Yes | API key |
| `CARTESIA_API_KEY` | Text-to-speech service | Yes | API key |
| `DAILY_API_KEY` | Daily.co rooms (if using Daily) | No | API key |
| `DAILY_SAMPLE_ROOM_URL` | Pre-created Daily room | No | `https://...daily.co/...` |
| `AWS_ACCESS_KEY_ID` | AWS credentials (for CLI) | Yes | AWS key |
| `AWS_SECRET_ACCESS_KEY` | AWS credentials (for CLI) | Yes | AWS secret |
| `AWS_REGION` | AWS region | Yes | `us-east-1` |

Sources: [aws-agentcore/env.example:1-7]()

### Docker Configuration

The agent deployment process uses Docker internally. The `.dockerignore` file at [aws-agentcore/agents/.dockerignore:1-70]() specifies exclusions:

**Excluded Items:**
- Build artifacts and Python cache
- Virtual environments and `.env` files
- Testing and development files
- IDEs and version control
- AgentCore runtime files (`.bedrock_agentcore/`)

The `.bedrock_agentcore.yaml` configuration file is excluded but the agent code and `requirements.txt` are included for deployment.

Sources: [aws-agentcore/agents/.dockerignore:1-70]()

---

# Page: Pipecat Cloud P2P WebRTC

# Pipecat Cloud P2P WebRTC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p2p-webrtc/pipecat-cloud/.gitignore](p2p-webrtc/pipecat-cloud/.gitignore)
- [p2p-webrtc/pipecat-cloud/bot.py](p2p-webrtc/pipecat-cloud/bot.py)
- [p2p-webrtc/pipecat-cloud/client/README.md](p2p-webrtc/pipecat-cloud/client/README.md)
- [p2p-webrtc/pipecat-cloud/client/env.example](p2p-webrtc/pipecat-cloud/client/env.example)
- [p2p-webrtc/pipecat-cloud/client/index.html](p2p-webrtc/pipecat-cloud/client/index.html)
- [p2p-webrtc/pipecat-cloud/client/package-lock.json](p2p-webrtc/pipecat-cloud/client/package-lock.json)
- [p2p-webrtc/pipecat-cloud/client/package.json](p2p-webrtc/pipecat-cloud/client/package.json)
- [p2p-webrtc/pipecat-cloud/client/src/app.ts](p2p-webrtc/pipecat-cloud/client/src/app.ts)
- [p2p-webrtc/pipecat-cloud/client/src/style.css](p2p-webrtc/pipecat-cloud/client/src/style.css)
- [p2p-webrtc/pipecat-cloud/pyproject.toml](p2p-webrtc/pipecat-cloud/pyproject.toml)

</details>



## Purpose and Scope

This document describes the peer-to-peer (P2P) WebRTC deployment pattern for Pipecat bots using Pipecat Cloud infrastructure. In this architecture, the bot is packaged and deployed to Pipecat Cloud, where it runs in a managed containerized environment. Clients connect directly to bot instances via WebRTC using the `SmallWebRTCTransport`, establishing peer-to-peer media connections without requiring separate Daily.co room creation. This deployment model simplifies infrastructure management while maintaining low-latency real-time communication.

For information about deploying to AWS cloud environments, see [AWS AgentCore WebSocket Deployment](#4.1) and [AWS AgentCore Pipeline Integration](#4.2). For local development setup with ngrok tunneling, see [Local Development Setup](#6.2).

---

## Architecture Overview

The P2P WebRTC deployment on Pipecat Cloud consists of three main components: the Pipecat Cloud API that manages bot lifecycle, the containerized bot runtime with `SmallWebRTCConnection` handling, and the web client that establishes direct WebRTC connections.

### System Components

```mermaid
graph TB
    subgraph "Client Environment"
        WebClient["Web Client<br/>(TypeScript)"]
        PCClient["PipecatClient"]
        SMWRTCClient["SmallWebRTCTransport"]
    end
    
    subgraph "Pipecat Cloud Infrastructure"
        CloudAPI["Pipecat Cloud API<br/>api.pipecat.daily.co"]
        BotManager["Bot Manager"]
        ContainerRuntime["Docker Container<br/>pipecat-base image"]
    end
    
    subgraph "Bot Runtime Container"
        BotEntry["bot() function"]
        RunnerArgs["RunnerArguments"]
        WebRTCConn["SmallWebRTCConnection"]
        SMWRTCTransport["SmallWebRTCTransport"]
        Pipeline["Pipeline<br/>STT → LLM → TTS"]
    end
    
    subgraph "External Services"
        Deepgram["Deepgram STT"]
        OpenAI["OpenAI LLM"]
        Cartesia["Cartesia TTS"]
    end
    
    WebClient --> PCClient
    PCClient --> SMWRTCClient
    
    SMWRTCClient -->|"POST /start<br/>Authorization: Bearer {API_KEY}"| CloudAPI
    CloudAPI --> BotManager
    BotManager -->|"spawns"| ContainerRuntime
    ContainerRuntime -->|"executes"| BotEntry
    
    BotEntry --> RunnerArgs
    RunnerArgs -->|"provides"| WebRTCConn
    WebRTCConn --> SMWRTCTransport
    SMWRTCTransport -->|"P2P WebRTC connection"| SMWRTCClient
    
    SMWRTCTransport --> Pipeline
    Pipeline --> Deepgram
    Pipeline --> OpenAI
    Pipeline --> Cartesia
```

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:1-150](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:1-187]()

### Key Architectural Properties

| Property | Description |
|----------|-------------|
| **Transport Layer** | `SmallWebRTCTransport` with peer-to-peer media channels |
| **Bot Entry Point** | `bot(runner_args: RunnerArguments)` async function |
| **Connection Object** | `SmallWebRTCConnection` provided by Pipecat Cloud runner |
| **API Endpoint** | `https://api.pipecat.daily.co/v1/public/{AGENT_NAME}/start` |
| **Authentication** | Bearer token in Authorization header |
| **Room Management** | No Daily.co room creation (`createDailyRoom: false`) |
| **Deployment Package** | `pipecatcloud>=0.2.10` for runner integration |

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:113-149](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:34-37,158-179](), [p2p-webrtc/pipecat-cloud/pyproject.toml:1-19]()

---

## Bot Implementation

### Runner Entry Point

The bot must implement a specific function signature compatible with Pipecat Cloud's runner system. The `bot()` function receives `RunnerArguments` which contains the `SmallWebRTCConnection` object and custom request data from the client.

```mermaid
graph LR
    Runner["Pipecat Cloud Runner"] -->|"calls"| BotFunc["bot(runner_args)"]
    BotFunc -->|"extracts"| WebRTCConn["runner_args.webrtc_connection"]
    BotFunc -->|"reads"| Body["runner_args.body"]
    WebRTCConn -->|"passed to"| Transport["SmallWebRTCTransport"]
    Transport -->|"used in"| Pipeline["Pipeline"]
```

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:113-144]()

The bot entry point at [p2p-webrtc/pipecat-cloud/bot.py:113-144]() demonstrates the required structure:

- **Function Signature**: `async def bot(runner_args: RunnerArguments)` is the entry point
- **Connection Extraction**: `webrtc_connection: SmallWebRTCConnection = runner_args.webrtc_connection` at line 116
- **Custom Data Access**: `runner_args.body` contains client-provided request data (line 37, 115)
- **Environment Detection**: Checks `os.environ.get("ENV") != "local"` to conditionally enable Krisp audio filtering (line 118)

### Transport Configuration

The `SmallWebRTCTransport` is configured with the connection object provided by the runner and transport parameters including audio filters and VAD.

```mermaid
graph TB
    WebRTCConn["SmallWebRTCConnection<br/>from runner_args"]
    TransportParams["TransportParams"]
    KrispFilter["KrispFilter<br/>(cloud only)"]
    SileroVAD["SileroVADAnalyzer"]
    Transport["SmallWebRTCTransport"]
    
    WebRTCConn -->|"webrtc_connection"| Transport
    TransportParams -->|"params"| Transport
    KrispFilter -->|"audio_in_filter"| TransportParams
    SileroVAD -->|"vad_analyzer"| TransportParams
    
    TransportParams -->|"audio_in_enabled: True"| Transport
    TransportParams -->|"audio_out_enabled: True"| Transport
```

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:118-133]()

Key configuration at [p2p-webrtc/pipecat-cloud/bot.py:125-133]():

- **WebRTC Connection**: Passed as `webrtc_connection` parameter to `SmallWebRTCTransport`
- **Audio Input**: `audio_in_enabled=True` with optional `KrispFilter` for noise suppression in cloud environments
- **Audio Output**: `audio_out_enabled=True` for TTS playback
- **VAD**: `SileroVADAnalyzer()` for voice activity detection

### Pipeline and Services

The bot follows the standard Pipecat pipeline pattern with STT, LLM, and TTS services, plus RTVI processor for client UI state management.

| Component | Implementation | Configuration |
|-----------|---------------|---------------|
| **STT** | `DeepgramSTTService` | API key from `DEEPGRAM_API_KEY` env var |
| **LLM** | `OpenAILLMService` | Model: `gpt-4o`, API key from `OPENAI_API_KEY` |
| **TTS** | `CartesiaTTSService` | Voice: `71a7ad14-091c-4e8e-a314-022ece01c121` (British Reading Lady) |
| **Context** | `LLMContextAggregatorPair` | Manages conversation history |
| **RTVI** | `RTVIProcessor` | Handles client state events |

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:30-111]()

The pipeline structure at [p2p-webrtc/pipecat-cloud/bot.py:69-80]() is:

```
transport.input() → rtvi → stt → context_aggregator.user() → llm → tts → transport.output() → context_aggregator.assistant()
```

### Event Handlers

Three critical event handlers manage the bot lifecycle:

**RTVI Client Ready** ([p2p-webrtc/pipecat-cloud/bot.py:92-95]()):
```python
@rtvi.event_handler("on_client_ready")
async def on_client_ready(rtvi):
    await rtvi.set_bot_ready()
```

**Client Connected** ([p2p-webrtc/pipecat-cloud/bot.py:97-101]()):
```python
@transport.event_handler("on_client_connected")
async def on_client_connected(transport, client):
    await task.queue_frames([LLMRunFrame()])  # Start conversation
```

**Client Disconnected** ([p2p-webrtc/pipecat-cloud/bot.py:103-106]()):
```python
@transport.event_handler("on_client_disconnected")
async def on_client_disconnected(transport, participant):
    await task.cancel()  # Clean shutdown
```

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:92-106]()

---

## Client Implementation

### Client Initialization

The web client uses `@pipecat-ai/client-js` and `@pipecat-ai/small-webrtc-transport` packages to establish connections. The `WebRTCApp` class manages the connection lifecycle and event handling.

```mermaid
graph TB
    WebRTCApp["WebRTCApp<br/>constructor()"]
    EnvSetup["setupEnvironmentVariables()"]
    DOMSetup["setupDOMElements()"]
    EventSetup["setupDOMEventListeners()"]
    PipecatInit["initializePipecatClient()"]
    
    WebRTCApp --> EnvSetup
    WebRTCApp --> DOMSetup
    WebRTCApp --> EventSetup
    WebRTCApp --> PipecatInit
    
    EnvSetup -->|"baseUrl"| APIURL["VITE_PIPECAT_BASE_URL"]
    EnvSetup -->|"apiKey"| APIKey["VITE_PIPECAT_PUBLIC_API"]
    
    PipecatInit --> Opts["PipecatClientOptions"]
    Opts -->|"transport"| SMWTransport["SmallWebRTCTransport"]
    Opts -->|"enableMic: true"| Opts
    Opts -->|"enableCam: true"| Opts
    Opts -->|"callbacks"| Callbacks["Event Callbacks"]
    
    Opts --> PCClient["PipecatClient"]
```

**Sources:** [p2p-webrtc/pipecat-cloud/client/src/app.ts:12-96]()

The initialization at [p2p-webrtc/pipecat-cloud/client/src/app.ts:40-96]() creates a `PipecatClient` instance with:

- **Transport**: `new SmallWebRTCTransport()` for P2P WebRTC connections
- **Media Devices**: `enableMic: true` and `enableCam: true` for microphone and camera access
- **Event Callbacks**: Comprehensive handlers for connection state, transcripts, and audio levels

### Environment Configuration

The client reads configuration from environment variables set in `.env`:

| Variable | Purpose | Example |
|----------|---------|---------|
| `VITE_PIPECAT_BASE_URL` | Base API endpoint | `https://api.pipecat.daily.co/v1/public/${AGENT_NAME}` |
| `VITE_PIPECAT_PUBLIC_API` | Authentication API key | Your Pipecat Cloud API key |

**Sources:** [p2p-webrtc/pipecat-cloud/client/env.example:1-2](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:34-37]()

### Connection Establishment

The connection flow is triggered by the connect button and involves device initialization, API authentication, and bot startup.

```mermaid
sequenceDiagram
    participant User
    participant ConnectBtn as "Connect Button"
    participant PCClient as "PipecatClient"
    participant API as "Pipecat Cloud API"
    participant Bot as "Bot Container"
    
    User->>ConnectBtn: Click connect
    ConnectBtn->>PCClient: start()
    PCClient->>PCClient: initDevices()
    Note over PCClient: Request microphone/camera permissions
    
    PCClient->>API: POST /start<br/>Authorization: Bearer {apiKey}
    Note over PCClient,API: Request data:<br/>{createDailyRoom: false,<br/>enableDefaultIceServers: true,<br/>transport: "webrtc"}
    
    API->>Bot: Spawn container
    Bot->>Bot: bot(runner_args)
    Bot-->>API: WebRTC connection ready
    
    API-->>PCClient: Connection details
    PCClient->>Bot: Establish P2P WebRTC
    Note over PCClient,Bot: Direct media channels
    
    Bot->>PCClient: onConnected callback
    Bot->>PCClient: onBotReady callback
    PCClient->>User: UI updated (Connected)
```

**Sources:** [p2p-webrtc/pipecat-cloud/client/src/app.ts:158-179]()

The connection logic at [p2p-webrtc/pipecat-cloud/client/src/app.ts:158-179]():

1. **Device Initialization**: `await this.pcClient.initDevices()` requests media permissions
2. **API Call**: `pcClient.startBotAndConnect()` with endpoint and authentication headers
3. **Request Data**: Specifies `createDailyRoom: false`, `enableDefaultIceServers: true`, and `transport: "webrtc"`
4. **Error Handling**: Catches connection failures and calls `stop()` for cleanup

### Event Callback System

The client implements comprehensive event handlers for all stages of the conversation lifecycle.

| Callback | Purpose | Implementation |
|----------|---------|----------------|
| `onTransportStateChanged` | Track WebRTC connection state | Log state changes |
| `onConnected` | Bot connection established | Enable disconnect button, update status |
| `onBotReady` | Bot pipeline ready | Log ready state |
| `onDisconnected` | Connection terminated | Enable connect button, update status |
| `onUserStartedSpeaking` | User VAD detection | Log speaking start |
| `onUserStoppedSpeaking` | User VAD detection | Log speaking stop |
| `onBotStartedSpeaking` | Bot TTS start | Log bot speaking |
| `onBotStoppedSpeaking` | Bot TTS end | Log bot speaking |
| `onUserTranscript` | STT results from user | Display final transcripts |
| `onBotTranscript` | LLM text output | Display bot responses |
| `onTrackStarted` | Media track available | Attach bot audio to `<audio>` element |

**Sources:** [p2p-webrtc/pipecat-cloud/client/src/app.ts:45-88]()

### Audio Track Handling

When the bot's audio track becomes available, it is attached to the HTML audio element for playback:

[p2p-webrtc/pipecat-cloud/client/src/app.ts:152-156]() implements `onBotTrackStarted()`:
- Checks if track kind is `'audio'`
- Creates a new `MediaStream` with the track
- Assigns to `botAudioElement.srcObject` for automatic playback

**Sources:** [p2p-webrtc/pipecat-cloud/client/src/app.ts:78-85,152-156]()

---

## Deployment Process

### Package Dependencies

The deployment requires specific packages defined in the project configuration:

```mermaid
graph LR
    PyProject["pyproject.toml"]
    PipecatAI["pipecat-ai[cartesia,daily,<br/>deepgram,openai,runner,<br/>silero,webrtc]>=0.0.91"]
    PipecatCloud["pipecatcloud>=0.2.10"]
    Ruff["ruff~=0.12.1<br/>(dev)"]
    
    PyProject --> PipecatAI
    PyProject --> PipecatCloud
    PyProject --> Ruff
    
    PipecatAI -->|"core framework"| BotCode["bot.py"]
    PipecatCloud -->|"runner integration"| BotCode
```

**Sources:** [p2p-webrtc/pipecat-cloud/pyproject.toml:1-19]()

Key dependencies at [p2p-webrtc/pipecat-cloud/pyproject.toml:6-9]():

- **pipecat-ai**: Core framework with extras for Cartesia TTS, Daily.co, Deepgram STT, OpenAI LLM, runner integration, Silero VAD, and WebRTC transport
- **pipecatcloud**: Version >=0.2.10 provides the runner infrastructure and `RunnerArguments` type

### Deployment Configuration

Pipecat Cloud deployments are typically configured using a `pcc-deploy.toml` file (not present in this example but referenced in the codebase structure). The deployment process involves:

1. **Bot Packaging**: The bot code is containerized using the `pipecat-base` Docker image
2. **API Key Management**: Secrets are configured via the Pipecat Cloud dashboard or CLI
3. **Agent Naming**: An agent name is assigned, which becomes part of the API endpoint URL
4. **Runner Integration**: The bot's `bot()` function is registered as the entry point

**Sources:** Based on [p2p-webrtc/pipecat-cloud/bot.py:113-149]() and standard Pipecat Cloud deployment patterns

### Environment Variables in Cloud

When deployed to Pipecat Cloud, the bot requires the following environment variables to be configured as secrets:

| Variable | Service | Purpose |
|----------|---------|---------|
| `DEEPGRAM_API_KEY` | Deepgram | Speech-to-text transcription |
| `OPENAI_API_KEY` | OpenAI | Language model inference |
| `CARTESIA_API_KEY` | Cartesia | Text-to-speech synthesis |
| `ENV` | Runtime | Set to non-"local" to enable cloud features (e.g., Krisp filter) |

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:41-46,118-123]()

---

## Connection Flow Details

### Complete Connection Sequence

The following diagram illustrates the complete lifecycle from user action to active conversation:

```mermaid
sequenceDiagram
    participant User
    participant Browser as "Web Browser"
    participant PCClient as "PipecatClient"
    participant CloudAPI as "Pipecat Cloud API<br/>api.pipecat.daily.co"
    participant Container as "Bot Container"
    participant Bot as "bot() function"
    participant Pipeline as "Pipeline"
    participant Services as "AI Services"
    
    User->>Browser: Click "Connect"
    Browser->>PCClient: start()
    PCClient->>Browser: Request mic/camera permissions
    Browser->>User: Permission dialog
    User->>Browser: Grant permissions
    
    PCClient->>CloudAPI: POST /v1/public/{AGENT}/start<br/>Headers: Authorization Bearer
    Note over PCClient,CloudAPI: Body: {createDailyRoom: false,<br/>enableDefaultIceServers: true,<br/>transport: "webrtc"}
    
    CloudAPI->>Container: Spawn Docker container
    Container->>Bot: Execute bot(runner_args)
    Bot->>Bot: Extract webrtc_connection
    Bot->>Pipeline: Create SmallWebRTCTransport
    Bot->>Pipeline: Build pipeline with STT/LLM/TTS
    Bot->>Pipeline: Create PipelineTask
    
    Bot-->>CloudAPI: Bot ready
    CloudAPI-->>PCClient: Connection details + ICE servers
    
    PCClient->>Pipeline: Establish P2P WebRTC connection
    Note over PCClient,Pipeline: Direct peer-to-peer media channels
    
    Pipeline->>PCClient: onConnected event
    Pipeline->>PCClient: onBotReady event
    Pipeline->>Pipeline: Queue LLMRunFrame
    Pipeline->>Services: Request LLM completion
    Services-->>Pipeline: Initial greeting text
    Pipeline->>Services: Request TTS audio
    Services-->>Pipeline: Audio frames
    Pipeline->>PCClient: onBotTranscript event
    Pipeline->>PCClient: onBotStartedSpeaking event
    Pipeline->>PCClient: Audio track
    
    Note over User,Services: Conversation loop begins
    
    User->>Browser: Speak into microphone
    Browser->>PCClient: Audio input
    PCClient->>Pipeline: Audio frames
    Pipeline->>Services: STT request
    Services-->>Pipeline: Transcript
    Pipeline->>PCClient: onUserTranscript event
    Pipeline->>Services: LLM request
    Services-->>Pipeline: Response text
    Pipeline->>Services: TTS request
    Services-->>Pipeline: Audio frames
    Pipeline->>PCClient: onBotTranscript event
    Pipeline->>PCClient: Audio output
    
    User->>Browser: Click "Disconnect"
    Browser->>PCClient: stop()
    PCClient->>Pipeline: Disconnect
    Pipeline->>Bot: on_client_disconnected event
    Bot->>Pipeline: task.cancel()
    Pipeline->>PCClient: onDisconnected event
```

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:30-111](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:40-179]()

### Key Connection Properties

**No Daily.co Room Creation**: The request explicitly sets `createDailyRoom: false` at [p2p-webrtc/pipecat-cloud/client/src/app.ts:170](), indicating that P2P WebRTC connections are established directly without intermediate Daily.co room infrastructure.

**Default ICE Servers**: The `enableDefaultIceServers: true` parameter at [p2p-webrtc/pipecat-cloud/client/src/app.ts:171]() ensures STUN/TURN servers are available for NAT traversal when direct connections aren't possible.

**Transport Type**: The `transport: "webrtc"` parameter at [p2p-webrtc/pipecat-cloud/client/src/app.ts:172]() explicitly specifies the WebRTC-based transport layer.

**Sources:** [p2p-webrtc/pipecat-cloud/client/src/app.ts:166-174]()

---

## Client UI Structure

### HTML Structure

The client interface is minimal, consisting of a status bar with connection controls and a debug log panel.

```mermaid
graph TB
    Container[".container"]
    StatusBar[".status-bar"]
    MainContent[".main-content"]
    
    Container --> StatusBar
    Container --> MainContent
    
    StatusBar --> StatusDiv[".status<br/>Status: <span id='connection-status'>"]
    StatusBar --> Controls[".controls"]
    Controls --> ConnectBtn["#connect-btn"]
    Controls --> DisconnectBtn["#disconnect-btn"]
    
    MainContent --> BotContainer[".bot-container"]
    MainContent --> DebugPanel[".debug-panel"]
    
    BotContainer --> BotAudio["audio#bot-audio<br/>(autoplay)"]
    DebugPanel --> DebugLog["#debug-log"]
```

**Sources:** [p2p-webrtc/pipecat-cloud/client/index.html:1-36]()

Key DOM elements referenced in the TypeScript code:

- **Connect Button** (`#connect-btn`): Initiates connection at [p2p-webrtc/pipecat-cloud/client/src/app.ts:100-102]()
- **Disconnect Button** (`#disconnect-btn`): Terminates connection at [p2p-webrtc/pipecat-cloud/client/src/app.ts:104-105]()
- **Connection Status** (`#connection-status`): Updated at [p2p-webrtc/pipecat-cloud/client/src/app.ts:133-137]()
- **Bot Audio** (`#bot-audio`): Receives audio track at [p2p-webrtc/pipecat-cloud/client/src/app.ts:108,152-156]()
- **Debug Log** (`#debug-log`): Displays events at [p2p-webrtc/pipecat-cloud/client/src/app.ts:116-127]()

**Sources:** [p2p-webrtc/pipecat-cloud/client/index.html:9-34](), [p2p-webrtc/pipecat-cloud/client/src/app.ts:99-109]()

### Debug Logging

The debug log provides real-time visibility into connection events, transcripts, and state changes. The `log()` method at [p2p-webrtc/pipecat-cloud/client/src/app.ts:116-127]() applies color coding:

- **User messages**: Blue color (`#2196F3`) for messages starting with "User: "
- **Bot messages**: Green color (`#4CAF50`) for messages starting with "Bot: "
- **System messages**: Default color for status updates

**Sources:** [p2p-webrtc/pipecat-cloud/client/src/app.ts:116-127]()

---

## Build and Development

### Client Build Configuration

The client uses Vite for development and production builds, with TypeScript compilation.

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `vite` | Start development server on port 5173 |
| `build` | `tsc && vite build` | Compile TypeScript and bundle for production |
| `preview` | `vite preview` | Preview production build locally |

**Sources:** [p2p-webrtc/pipecat-cloud/client/package.json:5-8]()

### Client Dependencies

The client package at [p2p-webrtc/pipecat-cloud/client/package.json:20-23]() depends on:

- `@pipecat-ai/client-js`: ^1.4.1 - Core Pipecat client SDK
- `@pipecat-ai/small-webrtc-transport`: ^1.7.1 - WebRTC transport implementation

Development dependencies include TypeScript 5.7.3, Vite 6.3.6, and React SWC plugin for fast builds.

**Sources:** [p2p-webrtc/pipecat-cloud/client/package.json:1-24]()

### Local Development vs. Cloud

The bot code includes environment detection to conditionally enable cloud-specific features:

[p2p-webrtc/pipecat-cloud/bot.py:118-123]() checks `os.environ.get("ENV") != "local"`:
- **Cloud environment**: Enables `KrispFilter` for advanced noise suppression
- **Local environment**: Skips Krisp filter (sets `krisp_filter = None`)

This allows the same codebase to run locally for testing without requiring cloud-specific dependencies, while enabling enhanced features when deployed to Pipecat Cloud infrastructure.

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:118-133]()

---

# Page: Advanced Examples

# Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-helper/.gitignore](code-helper/.gitignore)
- [code-helper/README.md](code-helper/README.md)
- [code-helper/client/index.html](code-helper/client/index.html)
- [code-helper/client/package-lock.json](code-helper/client/package-lock.json)
- [code-helper/client/package.json](code-helper/client/package.json)
- [code-helper/client/src/app.js](code-helper/client/src/app.js)
- [code-helper/client/src/config.js](code-helper/client/src/config.js)
- [code-helper/client/src/style.css](code-helper/client/src/style.css)
- [code-helper/server/.env.example](code-helper/server/.env.example)
- [code-helper/server/bot.py](code-helper/server/bot.py)
- [code-helper/server/pyproject.toml](code-helper/server/pyproject.toml)
- [p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml](p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts](p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt](p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/Preferences.kt](p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/Preferences.kt)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt](p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt)

</details>



This page covers examples that demonstrate advanced Pipecat features beyond basic STT-LLM-TTS pipelines. These examples showcase custom processors, specialized text handling, and video transformation capabilities that enable sophisticated conversational AI applications.

For basic multi-platform chatbot implementations, see [Simple Chatbot Example](#2). For production deployment patterns, see [Cloud Deployment Examples](#4).

## Purpose and Scope

The advanced examples demonstrate:

- **Custom text processing** with `LLMTextProcessor` for categorizing and transforming LLM output
- **Pattern-based aggregation** using `PatternPairAggregator` to identify special text segments
- **Differential handling** where the same content is processed differently for TTS versus client display
- **Video transformation** capabilities using SmallWebRTC transport on Android
- **Sensitive data management** through custom transformers and obfuscation

These examples are production-ready patterns for applications requiring special handling of code snippets, URLs, credit card numbers, or other structured content within conversational flows.

## Architecture Overview

The advanced examples extend the standard Pipecat pipeline with specialized processors that intercept and transform data at specific points in the processing chain.

### Advanced Pipeline Architecture

```mermaid
graph TB
    subgraph "Standard Pipeline"
        STT["DeepgramSTTService"]
        LLM["OpenAILLMService"]
        TTS["CartesiaTTSService"]
        Transport["Transport<br/>(WebRTC/SmallWebRTC)"]
    end
    
    subgraph "Advanced Components"
        LLMTextProc["LLMTextProcessor<br/>Categorizes text segments"]
        PatternAgg["PatternPairAggregator<br/>Identifies patterns"]
        TextTransform["Text Transformers<br/>Modify text per type"]
        RTVIObserver["RTVIObserver<br/>Modifies client output"]
    end
    
    subgraph "Processing Flow"
        STT --> LLM
        LLM --> LLMTextProc
        LLMTextProc --> PatternAgg
        PatternAgg --> TextTransform
        TextTransform --> TTS
        LLMTextProc --> RTVIObserver
        TTS --> Transport
        RTVIObserver --> Transport
    end
    
    style LLMTextProc fill:#f9f9f9
    style PatternAgg fill:#f9f9f9
    style TextTransform fill:#f9f9f9
    style RTVIObserver fill:#f9f9f9
```

**Sources:** [code-helper/server/bot.py:1-251]()

### Data Transformation Flow

```mermaid
sequenceDiagram
    participant LLM as OpenAILLMService
    participant Processor as LLMTextProcessor
    participant Aggregator as PatternPairAggregator
    participant TTS as CartesiaTTSService
    participant RTVI as RTVIObserver
    participant Client as Client Application
    
    Note over LLM,Client: Text Generation Phase
    LLM->>Processor: LLMTextFrame with raw text
    Processor->>Aggregator: Analyze for patterns
    Aggregator->>Aggregator: Match start/end tags
    Aggregator-->>Processor: Type identified (code/link/card)
    
    Note over Processor,Client: Parallel Processing
    par TTS Path
        Processor->>TTS: Text with type metadata
        TTS->>TTS: Apply text transformers
        Note over TTS: Skip code blocks<br/>Spell out credit cards<br/>Strip URL protocols
        TTS->>Client: Audio output
    and RTVI Path
        Processor->>RTVI: BotOutput with type
        RTVI->>RTVI: Apply bot output transformers
        Note over RTVI: Obfuscate credit cards<br/>Preserve code/links
        RTVI->>Client: Structured bot-output message
    end
```

**Sources:** [code-helper/server/bot.py:77-186](), [code-helper/client/src/app.js:149-159]()

## Custom Text Processing Components

The code-helper example demonstrates a complete custom text processing system for handling different types of content.

### LLMTextProcessor and Pattern Aggregation

The `LLMTextProcessor` uses a `PatternPairAggregator` to identify and categorize text segments based on start/end patterns.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `LLMTextProcessor` | Intercepts LLM output frames for categorization | Created with custom `PatternPairAggregator` |
| `PatternPairAggregator` | Identifies text patterns using start/end tags | Supports code, credit_card, link types |
| Text Transformers | Modify text for TTS based on type | Registered with `tts.add_text_transformer()` |
| Bot Output Transformers | Modify text for client display | Registered with `rtvi_observer.add_bot_output_transformer()` |

**Sources:** [code-helper/server/bot.py:77-100]()

### Pattern Configuration

```mermaid
graph LR
    subgraph "PatternPairAggregator Configuration"
        Config["PatternPairAggregator()"]
        
        CodePattern["Pattern: code<br/>start: &lt;code&gt;<br/>end: &lt;/code&gt;<br/>action: AGGREGATE"]
        CardPattern["Pattern: credit_card<br/>start: &lt;card&gt;<br/>end: &lt;/card&gt;<br/>action: AGGREGATE"]
        LinkPattern["Pattern: link<br/>start: &lt;link&gt;<br/>end: &lt;/link&gt;<br/>action: AGGREGATE"]
        
        Config --> CodePattern
        Config --> CardPattern
        Config --> LinkPattern
    end
    
    subgraph "System Prompt Instruction"
        Prompt["System Prompt:<br/>Wrap code in &lt;code&gt;&lt;/code&gt;<br/>Wrap credit cards in &lt;card&gt;&lt;/card&gt;<br/>Wrap URLs in &lt;link&gt;&lt;/link&gt;"]
    end
    
    Prompt -.instructs.-> LLMOutput["LLM Output"]
    LLMOutput --> Config
```

**Sources:** [code-helper/server/bot.py:71-99]()

### Text Transformation Pipeline

The system applies different transformations depending on the destination (TTS or client).

#### TTS Transformers

[code-helper/server/bot.py:106-134]() defines transformers that modify text before speech synthesis:

```python
# Skip code blocks entirely - they're not spoken
tts = CartesiaTTSService(
    skip_aggregator_types=["code"]
)

# Spell out credit card numbers digit by digit
async def spell_out_text(text: str, type: str) -> str:
    return CartesiaTTSService.SPELL(text)
tts.add_text_transformer(spell_out_text, "credit_card")

# Strip protocols from URLs for cleaner speech
async def strip_url_protocol(text: str, type: str) -> str:
    # Removes http://, https://, www. prefixes
    ...
tts.add_text_transformer(strip_url_protocol, "link")
```

**Sources:** [code-helper/server/bot.py:106-134]()

#### RTVI Transformers

[code-helper/server/bot.py:162-169]() defines transformers that modify text sent to clients:

```python
# Obfuscate credit card numbers for display
async def obfuscate_credit_card(text: str, type: str) -> str:
    return "XXXX-XXXX-XXXX-" + text[-4:]

rtvi_observer = RTVIObserver(rtvi)
rtvi_observer.add_bot_output_transformer(obfuscate_credit_card, "credit_card")
```

**Sources:** [code-helper/server/bot.py:162-169]()

### Transformation Matrix

| Content Type | TTS Behavior | Client Display Behavior |
|--------------|--------------|------------------------|
| `code` | **Skipped** - Not spoken | Rendered with syntax highlighting |
| `credit_card` | **Spelled out** - Each digit spoken separately | **Obfuscated** - Shows XXXX-XXXX-XXXX-1234 |
| `link` | **Protocol stripped** - "google.com" instead of "https://www.google.com" | Full URL rendered as clickable link |
| `sentence` (default) | Spoken normally | Displayed as text with word-by-word bolding |

**Sources:** [code-helper/server/bot.py:106-169](), [code-helper/client/src/app.js:286-327]()

## Client-Side Rendering

The code-helper client implements sophisticated rendering that responds to the categorized text types.

### Aggregation Type Handling

```mermaid
graph TB
    subgraph "Client Rendering Logic"
        BotOutput["onBotOutput callback<br/>receives BotOutputData"]
        
        CheckType{"data.aggregated_by"}
        
        Word["AggregationType.WORD<br/>emboldenBotWord()"]
        Code["type: code<br/>createBotBubbleElement()"]
        Link["type: link<br/>createBotBubbleElement()"]
        Sentence["type: sentence<br/>createBotBubbleElement()"]
        
        BotOutput --> CheckType
        CheckType -->|WORD| Word
        CheckType -->|Other| Code
        CheckType -->|Other| Link
        CheckType -->|Other| Sentence
        
        WordRendering["Find word in transcript<br/>Embolden up to word<br/>Track position"]
        CodeRendering["Create &lt;pre&gt;&lt;code&gt;<br/>Apply syntax highlighting<br/>hljs.highlightElement()"]
        LinkRendering["Create &lt;a&gt; element<br/>Set href and target<br/>Display as link"]
        TextRendering["Create &lt;span&gt;<br/>Handle line breaks<br/>Track for emboldening"]
        
        Word --> WordRendering
        Code --> CodeRendering
        Link --> LinkRendering
        Sentence --> TextRendering
    end
```

**Sources:** [code-helper/client/src/app.js:149-327]()

### Rendering Components

[code-helper/client/src/app.js:286-327]() implements the `createBotBubbleElement()` method that creates different DOM elements based on type:

| Element Type | DOM Structure | Special Handling |
|--------------|---------------|------------------|
| `code` | `<pre><code>` with highlight.js | Syntax highlighted using highlight.js library |
| `link` | `<a target="_blank">` | Clickable link that opens in new tab |
| Default text | `<span>` with `<br>` tags | Tracked in `botSpans` array for word emboldening |

**Sources:** [code-helper/client/src/app.js:286-327]()

### Word-by-Word Emboldening

The client implements real-time word emboldening as the bot speaks, using the `WORD` aggregation type.

```mermaid
stateDiagram-v2
    [*] --> WaitingForWord
    
    WaitingForWord --> SearchWord: Receive WORD aggregation
    SearchWord --> MatchFound: Word found in current span
    SearchWord --> NextSpan: Word not found
    
    MatchFound --> UpdateHTML: Wrap text up to word in <strong>
    UpdateHTML --> UpdateIndex: Track new position
    UpdateIndex --> WaitingForWord
    
    NextSpan --> MarkComplete: Mark current span as "spoken"
    MarkComplete --> IncrementSpan: Move to next span
    IncrementSpan --> SearchWord
```

**Sources:** [code-helper/client/src/app.js:233-283]()

The `emboldenBotWord()` method [code-helper/client/src/app.js:233-283]() maintains state across invocations:

- `this.botSpans[]` - Array of text span elements
- `this.curBotSpan` - Current span index being processed
- `this.lastBotWordIndex` - Character position within current span

## Video Transformation Example

The video-transform example demonstrates using SmallWebRTC transport with camera/video capabilities on Android.

### Android Video Client Architecture

```mermaid
graph TB
    subgraph "Android Application"
        MainActivity["MainActivity<br/>Activity lifecycle"]
        VCManager["VoiceClientManager<br/>State management"]
        ConnectSettings["ConnectSettings composable<br/>Backend URL + API key input"]
        InCallLayout["InCallLayout composable<br/>Video rendering + controls"]
    end
    
    subgraph "Pipecat Client SDK"
        PCClient["PipecatClientSmallWebRTC<br/>Main client instance"]
        Transport["SmallWebRTCTransport<br/>WebRTC transport layer"]
        Callbacks["PipecatEventCallbacks<br/>Event handlers"]
    end
    
    subgraph "Client State"
        State["TransportState<br/>Disconnected/Connecting/Connected"]
        Tracks["Tracks<br/>Audio + Video MediaStreamTrack"]
        CamState["camera: Boolean"]
        MicState["mic: Boolean"]
        AudioLevels["botAudioLevel<br/>userAudioLevel"]
    end
    
    MainActivity --> VCManager
    VCManager --> PCClient
    PCClient --> Transport
    PCClient --> Callbacks
    
    Callbacks --> State
    Callbacks --> Tracks
    Callbacks --> CamState
    Callbacks --> MicState
    Callbacks --> AudioLevels
    
    State --> ConnectSettings
    State --> InCallLayout
    Tracks --> InCallLayout
```

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:1-285](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:1-187]()

### VoiceClientManager Implementation

The `VoiceClientManager` class [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:32-187]() encapsulates all client logic:

#### Key Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `start()` | Initialize and connect client | `baseUrl: String, apiKey: String` |
| `enableCamera()` | Enable/disable camera | `enabled: Boolean` |
| `enableMic()` | Enable/disable microphone | `enabled: Boolean` |
| `toggleCamera()` | Toggle camera state | None |
| `toggleMic()` | Toggle microphone state | None |
| `stop()` | Disconnect and cleanup | None |

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:62-187]()

#### Client Configuration

[p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:149-171]() shows client initialization:

```kotlin
val options = PipecatClientOptions(
    enableMic = true,
    enableCam = true,  // Camera enabled for video
    callbacks = callbacks
)

val client = PipecatClient(
    transport = SmallWebRTCTransport(context),
    options = options
)

client.startBotAndConnect(APIRequest(
    endpoint = baseUrl,
    requestData = Value.Object(),
    headers = mapOf("Authorization" to "Bearer $apiKey")
))
```

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:149-171]()

### Event Callbacks

The `PipecatEventCallbacks` implementation [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:70-147]() handles real-time events:

| Callback | Triggered When | State Updated |
|----------|----------------|---------------|
| `onTransportStateChanged()` | Connection state changes | `state.value` |
| `onBotReady()` | Bot initialization complete | `botReady.value = true` |
| `onBotStartedSpeaking()` | Bot begins speaking | `botIsTalking.value = true` |
| `onBotStoppedSpeaking()` | Bot finishes speaking | `botIsTalking.value = false` |
| `onUserStartedSpeaking()` | User begins speaking | `userIsTalking.value = true` |
| `onUserStoppedSpeaking()` | User finishes speaking | `userIsTalking.value = false` |
| `onTracksUpdated()` | Media tracks change | `tracks.value` |
| `onInputsUpdated()` | Camera/mic state changes | `camera.value, mic.value` |
| `onUserAudioLevel()` | User audio level update | `userAudioLevel.floatValue` |
| `onRemoteAudioLevel()` | Bot audio level update | `botAudioLevel.floatValue` |

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:70-147]()

### Dependencies

The Android example uses the following Pipecat SDK:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `ai.pipecat:small-webrtc-transport` | 1.1.0 | SmallWebRTC transport implementation |
| `androidx.compose.*` | 2024.12.01 | UI framework |
| `com.google.accompanist:accompanist-permissions` | 0.34.0 | Runtime permissions handling |

**Sources:** [p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml:1-35](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts:59-76]()

## Key Implementation Patterns

### Pattern 1: Dual Transformation Paths

Advanced examples use parallel processing paths where the same content is transformed differently for different outputs:

```mermaid
graph LR
    subgraph "Single Source"
        LLMOutput["LLM generates:<br/>&lt;card&gt;1234-5678-9012-3456&lt;/card&gt;"]
    end
    
    subgraph "TTS Path"
        TTSTransform["Text Transformer<br/>spell_out_text()"]
        TTSResult["Spoken: '1 2 3 4 5 6 7 8...'"]
    end
    
    subgraph "RTVI Path"
        RTVITransform["Bot Output Transformer<br/>obfuscate_credit_card()"]
        RTVIResult["Sent to client:<br/>XXXX-XXXX-XXXX-3456"]
    end
    
    LLMOutput --> TTSTransform
    LLMOutput --> RTVITransform
    TTSTransform --> TTSResult
    RTVITransform --> RTVIResult
```

This pattern ensures sensitive information is handled appropriately for each context while maintaining a single source of truth.

**Sources:** [code-helper/server/bot.py:106-186]()

### Pattern 2: Type-Based Aggregation

The `PatternPairAggregator` enables type-based processing by identifying text segments during LLM streaming:

1. LLM outputs text with XML-like tags: `<code>function example() { }</code>`
2. `PatternPairAggregator` detects start tag `<code>` and buffers subsequent text
3. When end tag `</code>` is detected, emits aggregated text with type `"code"`
4. Downstream processors handle the text based on its type

**Sources:** [code-helper/server/bot.py:81-100]()

### Pattern 3: Real-Time Media Control

The video-transform example demonstrates toggling media inputs during an active session:

```kotlin
// User toggles camera
voiceClientManager.toggleCamera()
  ↓
VoiceClientManager.enableCamera(!camera.value)
  ↓
client.enableCam(enabled)
  ↓
SmallWebRTCTransport updates local media stream
  ↓
onInputsUpdated callback fired
  ↓
UI reflects new camera state
```

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:173-182]()

## Configuration Requirements

### Code Helper Configuration

The code-helper example requires:

| Service | Environment Variable | Purpose |
|---------|---------------------|---------|
| Deepgram | `DEEPGRAM_API_KEY` | Speech-to-text |
| OpenAI | `OPENAI_API_KEY` | Language model |
| Cartesia | `CARTESIA_API_KEY` | Text-to-speech |

**Sources:** [code-helper/server/.env.example:1-15]()

### Video Transform Configuration

The Android video example requires:

- Backend URL (configured in app UI)
- Optional API key for authentication
- Camera and microphone permissions (requested at runtime)

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:126-242]()

## Integration Points

### Code Helper Integration

The code-helper demonstrates integration between:

1. **Server-side processing** - [code-helper/server/bot.py:1-251]()
2. **Client-side rendering** - [code-helper/client/src/app.js:1-421]()
3. **Syntax highlighting** - [code-helper/client/src/app.js:13-18]() using highlight.js
4. **RTVI protocol** - For structured bot-output messages with type metadata

**Sources:** [code-helper/server/bot.py:1-251](), [code-helper/client/src/app.js:1-421]()

### Video Transform Integration

The video-transform demonstrates integration between:

1. **Android SDK** - SmallWebRTC transport with camera support
2. **Jetpack Compose UI** - Reactive state management for media controls
3. **Runtime permissions** - Camera and microphone access
4. **WebRTC signaling** - Through SmallWebRTC protocol

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:1-187](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:1-285]()

---

# Page: Code Helper with Custom Text Processing

# Code Helper with Custom Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-helper/.gitignore](code-helper/.gitignore)
- [code-helper/README.md](code-helper/README.md)
- [code-helper/client/index.html](code-helper/client/index.html)
- [code-helper/client/package-lock.json](code-helper/client/package-lock.json)
- [code-helper/client/package.json](code-helper/client/package.json)
- [code-helper/client/src/app.js](code-helper/client/src/app.js)
- [code-helper/client/src/config.js](code-helper/client/src/config.js)
- [code-helper/client/src/style.css](code-helper/client/src/style.css)
- [code-helper/server/.env.example](code-helper/server/.env.example)
- [code-helper/server/bot.py](code-helper/server/bot.py)
- [code-helper/server/pyproject.toml](code-helper/server/pyproject.toml)

</details>



This document describes the Code Helper example, which demonstrates advanced text categorization and custom handling of LLM output using `LLMTextProcessor`. The example shows how to identify specific text segments (code snippets, credit card numbers, URLs) in the LLM's response and process them differently for TTS speech synthesis and client UI rendering. For basic Pipecat pipeline architecture, see [Common Architecture Patterns](#1.3). For information about other client examples, see [Simple Chatbot Example](#2).

## Purpose and Scope

The Code Helper example illustrates three key capabilities:

1. **Custom LLM text processing** using `PatternPairAggregator` to categorize output text by wrapping specific segments in XML-like tags
2. **Differentiated TTS handling** where certain text types are skipped, spelled out, or transformed before speech synthesis
3. **Rich client rendering** that displays code blocks with syntax highlighting, formats links, and provides word-by-word speech tracking

This example uses a cascade pipeline (STT → LLM → TTS) with SmallWebRTC transport and demonstrates both voice and text input modes.

**Sources:** [code-helper/README.md:1-29](), [code-helper/server/bot.py:7-26]()

## System Architecture Overview

The Code Helper system consists of a Python server running the Pipecat pipeline and a vanilla JavaScript web client. The server processes LLM output through custom text aggregators before sending to both TTS and the client, enabling different handling for different text types.

```mermaid
graph TB
    subgraph Client["Web Client (Vanilla JS)"]
        UI["VoiceChatClient"]
        PCC["PipecatClient"]
        Renderer["Text Renderer"]
        Highlighter["highlight.js"]
    end
    
    subgraph Server["Python Server (bot.py)"]
        STT["DeepgramSTTService"]
        LLM["OpenAILLMService"]
        LLMTextProc["LLMTextProcessor"]
        Aggregator["PatternPairAggregator"]
        TTS["CartesiaTTSService"]
        RTVI["RTVIProcessor"]
    end
    
    subgraph Processing["Text Processing Flow"]
        Patterns["Pattern Matching<br/>code/card/link"]
        TTSTransform["TTS Transformers<br/>spell_out_text<br/>strip_url_protocol"]
        RTVITransform["RTVI Transformers<br/>obfuscate_credit_card"]
    end
    
    UI --> PCC
    PCC -->|Audio/Text Input| STT
    STT --> LLM
    LLM --> LLMTextProc
    LLMTextProc --> Aggregator
    Aggregator --> Patterns
    
    Patterns -->|Typed Segments| TTS
    Patterns -->|Typed Segments| RTVI
    
    TTS --> TTSTransform
    TTSTransform -->|Audio| PCC
    
    RTVI --> RTVITransform
    RTVITransform -->|bot-output events| PCC
    
    PCC -->|onBotOutput| Renderer
    Renderer -->|Code Blocks| Highlighter
    
    style LLMTextProc fill:#f9f9f9
    style Aggregator fill:#f9f9f9
    style Patterns fill:#f9f9f9
```

**Diagram: Code Helper System Architecture**

The system processes text through multiple stages, with the `LLMTextProcessor` serving as the central text categorization component that enables both TTS transformations and client-side rendering logic.

**Sources:** [code-helper/server/bot.py:67-244](), [code-helper/client/src/app.js:20-176]()

## Server-Side Text Processing Pipeline

### LLMTextProcessor and PatternPairAggregator

The server uses `LLMTextProcessor` with a `PatternPairAggregator` to identify and categorize special text segments in the LLM's response. The LLM is prompted to wrap specific content types in XML-like tags, which the aggregator then identifies and processes.

```mermaid
graph LR
    subgraph System_Prompt["System Prompt"]
        Instructions["Wrap code in code tags<br/>Wrap credit cards in card tags<br/>Wrap URLs in link tags"]
    end
    
    subgraph LLM_Output["LLM Text Output"]
        Raw["Mixed text with<br/>code/code<br/>card/card<br/>link/link tags"]
    end
    
    subgraph PatternPairAggregator["PatternPairAggregator"]
        P1["Pattern: code<br/>start: code<br/>end: /code<br/>action: AGGREGATE"]
        P2["Pattern: credit_card<br/>start: card<br/>end: /card<br/>action: AGGREGATE"]
        P3["Pattern: link<br/>start: link<br/>end: /link<br/>action: AGGREGATE"]
    end
    
    subgraph Output["Typed Frames"]
        CodeFrame["LLMTextFrame<br/>type=code"]
        CardFrame["LLMTextFrame<br/>type=credit_card"]
        LinkFrame["LLMTextFrame<br/>type=link"]
        TextFrame["LLMTextFrame<br/>type=sentence"]
    end
    
    Instructions --> Raw
    Raw --> PatternPairAggregator
    P1 --> CodeFrame
    P2 --> CardFrame
    P3 --> LinkFrame
    PatternPairAggregator --> TextFrame
```

**Diagram: Pattern-Based Text Categorization**

The pattern configuration is defined in [code-helper/server/bot.py:81-99]():

| Pattern Type | Start Tag | End Tag | Action | Purpose |
|--------------|-----------|---------|--------|---------|
| `code` | `<code>` | `</code>` | `AGGREGATE` | Identify code snippets for syntax highlighting |
| `credit_card` | `<card>` | `</card>` | `AGGREGATE` | Identify sensitive card data for obfuscation |
| `link` | `<link>` | `</link>` | `AGGREGATE` | Identify URLs for protocol stripping |

**Sources:** [code-helper/server/bot.py:71-100]()

### TTS Text Transformers

The `CartesiaTTSService` is configured with text transformers that modify specific text types before speech synthesis. This allows the bot to skip reading code blocks entirely, spell out credit card numbers digit-by-digit, and clean up URL protocols for natural speech.

```mermaid
graph TB
    subgraph TTS_Config["CartesiaTTSService Configuration"]
        SkipTypes["skip_aggregator_types=['code']"]
        T1["add_text_transformer<br/>strip_url_protocol<br/>type=link"]
        T2["add_text_transformer<br/>spell_out_text<br/>type=credit_card"]
    end
    
    subgraph Input["Typed Text Segments"]
        Code["type=code<br/>text=def foo():"]
        Card["type=credit_card<br/>text=1234-5678-9012-3456"]
        Link["type=link<br/>text=https://example.com"]
        Text["type=sentence<br/>text=Hello there"]
    end
    
    subgraph Processing["TTS Processing"]
        Skip["SKIPPED"]
        Spell["SPELL1234...SPELL"]
        Strip["example.com"]
        Normal["Hello there"]
    end
    
    subgraph Output["Audio Output"]
        Silent["(no audio)"]
        CardAudio["One two three four..."]
        LinkAudio["example dot com"]
        TextAudio["Hello there"]
    end
    
    Code --> SkipTypes --> Skip --> Silent
    Card --> T2 --> Spell --> CardAudio
    Link --> T1 --> Strip --> LinkAudio
    Text --> Normal --> TextAudio
```

**Diagram: TTS Text Transformation Pipeline**

The transformer functions are defined in [code-helper/server/bot.py:115-126]() and configured in [code-helper/server/bot.py:132-133]():

- **`spell_out_text`**: Wraps text in Cartesia's `SPELL` tag to pronounce each character individually
- **`strip_url_protocol`**: Removes `http://`, `https://`, and `www.` prefixes from URLs for cleaner speech

**Sources:** [code-helper/server/bot.py:106-133]()

### RTVI Output Transformers

The `RTVIObserver` applies transformers to bot output before sending to the client. This enables privacy protection by obfuscating sensitive data in the client-facing transcript while keeping the full data in server logs.

```mermaid
graph LR
    subgraph Server["Server Processing"]
        LLMOut["LLM Output<br/>card=1234-5678-9012-3456"]
        RTVIObserver["RTVIObserver"]
        Transformer["obfuscate_credit_card<br/>return XXXX-XXXX-XXXX- + text[-4:]"]
    end
    
    subgraph Client["Client Rendering"]
        BotOutput["bot-output event<br/>text=XXXX-XXXX-XXXX-3456<br/>type=credit_card"]
        UI["User sees:<br/>XXXX-XXXX-XXXX-3456"]
    end
    
    LLMOut --> RTVIObserver
    RTVIObserver --> Transformer
    Transformer --> BotOutput
    BotOutput --> UI
```

**Diagram: RTVI Output Transformation**

The obfuscation transformer is defined in [code-helper/server/bot.py:164-165]() and registered in [code-helper/server/bot.py:169]():

```python
async def obfuscate_credit_card(text: str, type: str) -> str:
    return "XXXX-XXXX-XXXX-" + text[-4:]

rtvi_observer.add_bot_output_transformer(obfuscate_credit_card, "credit_card")
```

**Sources:** [code-helper/server/bot.py:162-169]()

### Function Calling Integration

The example includes a function call implementation for retrieving credit card information, demonstrating how sensitive data can be fetched via LLM function calls and then processed through the text transformation pipeline.

The function is defined in [code-helper/server/bot.py:61-64]() and registered with the LLM in [code-helper/server/bot.py:136-137]():

```python
async def fetch_credit_card_info(params: FunctionCallParams):
    await params.result_callback({
        "card_number": "1234-5678-9012-3456",
        "expiration_date": "12/24",
        "cvv": "123"
    })
```

The function schema is defined in [code-helper/server/bot.py:147-153]() and added to the LLM context.

**Sources:** [code-helper/server/bot.py:58-154]()

## Client-Side Rendering System

### VoiceChatClient Architecture

The client implements a `VoiceChatClient` class that manages the `PipecatClient` connection and handles rendering of different text types. The rendering logic differentiates between user messages (simple text) and bot messages (which may contain code, links, or other special segments).

```mermaid
graph TB
    subgraph VoiceChatClient["VoiceChatClient Class"]
        Client["PipecatClient instance"]
        Callbacks["Callback Handlers"]
        Renderer["Rendering Logic"]
        State["UI State Management"]
    end
    
    subgraph Callbacks_Detail["Key Callbacks"]
        OnBotOutput["onBotOutput<br/>handles bot-output events"]
        OnUserTranscript["onUserTranscript<br/>handles user transcripts"]
        CheckAgg["Check aggregation_type"]
    end
    
    subgraph Rendering_Detail["Rendering Methods"]
        AddMessage["addConversationMessage"]
        CreateBubble["createConversationBubble"]
        AddToLast["addToLastBubble"]
        CreateElement["createBotBubbleElement"]
    end
    
    subgraph Element_Types["Element Creation"]
        Code["type=code<br/>→ pre + code<br/>+ hljs.highlightElement"]
        Link["type=link<br/>→ a href target=_blank"]
        Text["type=sentence/word<br/>→ span with newlines"]
    end
    
    subgraph Word_Tracking["Word-by-Word Tracking"]
        EmboldenWord["emboldenBotWord"]
        Spans["botSpans array"]
        Index["lastBotWordIndex"]
    end
    
    Client --> Callbacks
    OnBotOutput --> CheckAgg
    CheckAgg -->|WORD| EmboldenWord
    CheckAgg -->|Other| AddMessage
    
    AddMessage --> CreateBubble
    AddMessage --> AddToLast
    AddToLast --> CreateElement
    
    CreateElement --> Code
    CreateElement --> Link
    CreateElement --> Text
    
    Text --> Spans
    EmboldenWord --> Spans
    EmboldenWord --> Index
```

**Diagram: Client Rendering Architecture**

**Sources:** [code-helper/client/src/app.js:20-420]()

### Bot Output Processing

The client receives bot output through the `onBotOutput` callback, which includes an `aggregated_by` field indicating the aggregation type. The system handles `AggregationType.WORD` specially for speech tracking, while other types trigger text rendering.

The main processing logic is in [code-helper/client/src/app.js:149-159]():

```javascript
onBotOutput: (data) => {
  if (data.aggregated_by === AggregationType.WORD) {
    this.emboldenBotWord(data.text);
    return;
  } else {
    this.addConversationMessage(data.text, 'bot', data.aggregated_by);
  }
}
```

**Sources:** [code-helper/client/src/app.js:149-159]()

### Element Creation by Type

The `createBotBubbleElement` method creates different DOM elements based on the text type. This method is called from [code-helper/client/src/app.js:286-327]():

| Type | Element | Processing | Purpose |
|------|---------|------------|---------|
| `code` | `<pre><code>` | `hljs.highlightElement(codeDiv)` | Syntax-highlighted code blocks |
| `link` | `<div><a>` | `link.href = text; link.target = '_blank'` | Clickable URLs |
| default | `<span>` | Convert `\n` to `<br>`, add to `botSpans` array | Regular text with speech tracking |

The code element creation is in [code-helper/client/src/app.js:289-297]():

```javascript
case 'code':
  newElement = document.createElement('pre');
  const codeDiv = document.createElement('code');
  codeDiv.textContent = text;
  hljs.highlightElement(codeDiv);
  newElement.appendChild(codeDiv);
  break;
```

**Sources:** [code-helper/client/src/app.js:286-327]()

### Word-by-Word Speech Tracking

The client implements word-by-word emboldening to visually track which word the bot is currently speaking. This is accomplished through the `emboldenBotWord` method, which maintains state about the current span and text position.

```mermaid
graph TB
    subgraph State["Tracking State"]
        BotSpans["botSpans: Array<HTMLSpanElement>"]
        CurSpan["curBotSpan: number"]
        LastIndex["lastBotWordIndex: number"]
    end
    
    subgraph WordEvent["WORD Event"]
        WordData["data.text = hello"]
        CallEmbolden["emboldenBotWord(hello)"]
    end
    
    subgraph Processing["Emboldening Logic"]
        GetSpan["Get current span from botSpans"]
        GetInner["Get innerHTML without strong tags"]
        Split["Split into emboldened/yet-to-embolden"]
        FindWord["Find word in yet-to-embolden"]
        Replace["Replace word with word/strong"]
        Update["Update innerHTML with strong wrapping"]
    end
    
    subgraph Result["Visual Result"]
        Before["Hello there"]
        After["Hello there"]
    end
    
    WordData --> CallEmbolden
    CallEmbolden --> GetSpan
    GetSpan --> GetInner
    GetInner --> Split
    Split --> FindWord
    FindWord --> Replace
    Replace --> Update
    
    Update --> After
    Update --> LastIndex
    
    style After fill:#f9f9f9
```

**Diagram: Word-by-Word Emboldening Process**

The implementation is in [code-helper/client/src/app.js:233-283](). The algorithm:

1. Maintains an array of text spans (`botSpans`) and current span index (`curBotSpan`)
2. On each word event, finds the word in the current span's text
3. Wraps all text up to and including that word in `<strong>` tags
4. Updates the last word index to track position
5. If word not found in current span, moves to next span

**Sources:** [code-helper/client/src/app.js:233-283](), [code-helper/client/src/app.js:38-40]()

### Text Input Mode

The client supports sending text input to the LLM with an optional audio response flag. This allows users to interact with the bot via typing instead of speaking.

The text input handler is in [code-helper/client/src/app.js:96-116]():

```javascript
const sendTextToLLM = () => {
  if (this.client && this.isConnected) {
    const text = userInput.value.trim();
    const audioResponse = document.getElementById('audio-response').checked;
    if (text.length > 0) {
      this.client.sendText(text, { audio_response: audioResponse });
      this.addConversationMessage(text, 'user');
    }
    userInput.value = '';
  }
};
```

When text is sent with `audio_response: false`, the bot processes it through the LLM but skips TTS, responding only via RTVI bot-output events.

**Sources:** [code-helper/client/src/app.js:95-116](), [code-helper/client/index.html:35-46]()

## Pipeline Configuration

### Server Pipeline Structure

The server pipeline follows the standard cascade pattern with the addition of `LLMTextProcessor` between the LLM and TTS. This placement allows the processor to categorize text before it reaches both the TTS service and the RTVI observer.

The pipeline is constructed in [code-helper/server/bot.py:173-187]():

```python
pipeline = Pipeline([
    transport.input(),
    rtvi,
    stt,
    transcript_processor.user(),
    context_aggregator.user(),
    llm,
    llm_text_processor,  # Pre-aggregate LLMTextFrames for custom segment handling
    tts,
    transport.output(),
    transcript_processor.assistant(),
    context_aggregator.assistant(),
])
```

The task is created with an RTVI observer attached in [code-helper/server/bot.py:189-196]():

```python
task = PipelineTask(
    pipeline,
    params=PipelineParams(
        enable_metrics=True,
        enable_usage_metrics=True,
    ),
    observers=[rtvi_observer],
)
```

**Sources:** [code-helper/server/bot.py:173-196]()

### Transport Configuration

The server uses SmallWebRTC transport with Silero VAD and LocalSmartTurnAnalyzerV3 for turn detection. The transport parameters are defined in [code-helper/server/bot.py:233-239]():

```python
transport_params = {
    "webrtc": lambda: TransportParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.2)),
        turn_analyzer=LocalSmartTurnAnalyzerV3(),
    ),
}
```

The client connects to the server at `http://localhost:7860/api/offer` as configured in [code-helper/client/src/config.js:10-15]().

**Sources:** [code-helper/server/bot.py:233-244](), [code-helper/client/src/config.js:10-15]()

## Dependencies and Setup

### Server Dependencies

The server requires the following Pipecat packages and services, as specified in [code-helper/server/pyproject.toml:6-8]():

| Dependency | Purpose |
|------------|---------|
| `pipecat-ai[deepgram]` | Deepgram STT service |
| `pipecat-ai[cartesia]` | Cartesia TTS service |
| `pipecat-ai[openai]` | OpenAI LLM service |
| `pipecat-ai[local-smart-turn-v3]` | LocalSmartTurnAnalyzerV3 for turn detection |
| `pipecat-ai[silero]` | Silero VAD analyzer |
| `pipecat-ai[webrtc]` | SmallWebRTC transport |

Required API keys in [code-helper/server/.env.example:1-14]():
- `DEEPGRAM_API_KEY`
- `CARTESIA_API_KEY` (note: README mentions ElevenLabs but code uses Cartesia)
- `OPENAI_API_KEY`

**Sources:** [code-helper/server/pyproject.toml:1-20](), [code-helper/server/.env.example:1-14]()

### Client Dependencies

The client uses vanilla JavaScript with the following npm packages, as specified in [code-helper/client/package.json:11-16]():

| Package | Version | Purpose |
|---------|---------|---------|
| `@pipecat-ai/client-js` | ^1.5.0 | Core Pipecat client SDK |
| `@pipecat-ai/daily-transport` | ^1.5.0 | Daily.co transport (not used in this example) |
| `@pipecat-ai/small-webrtc-transport` | ^1.8.0 | SmallWebRTC transport implementation |
| `highlight.js` | ^11.11.1 | Syntax highlighting for code blocks |

The client is built with Vite (^7.1.7) as the development server and build tool.

**Sources:** [code-helper/client/package.json:1-21]()

### Syntax Highlighting Configuration

The client imports and configures highlight.js with specific languages in [code-helper/client/src/app.js:13-18]():

```javascript
import hljs from 'highlight.js/lib/core';
import 'highlight.js/styles/dark.css';
import javascript from 'highlight.js/lib/languages/javascript';
import python from 'highlight.js/lib/languages/python';
hljs.registerLanguage('javascript', javascript);
hljs.registerLanguage('python', python);
```

This configuration enables syntax highlighting for JavaScript and Python code blocks with a dark theme.

**Sources:** [code-helper/client/src/app.js:13-18]()

## Running the Example

### Server Setup

1. Navigate to `code-helper/server/`
2. Install dependencies: `uv sync`
3. Copy `.env.example` to `.env` and configure API keys
4. Run the bot: `uv run bot.py`

The server starts on `http://localhost:7860` by default.

**Sources:** [code-helper/README.md:42-64]()

### Client Setup

1. Navigate to `code-helper/client/`
2. Install dependencies: `npm install`
3. Run development server: `npm run dev`
4. Open browser to `http://localhost:5173`

The client UI includes:
- Transport selector (disabled if only one transport available)
- Connect/Disconnect button
- Microphone toggle
- Conversation log with speech tracking
- Text input area with audio response option
- Events log for debugging

**Sources:** [code-helper/README.md:66-88](), [code-helper/client/index.html:1-60]()

## Summary of Key Patterns

This example demonstrates three integrated patterns:

1. **Server-side text categorization** via `PatternPairAggregator` identifying segments wrapped in XML-like tags
2. **Differential TTS handling** through text transformers that modify or skip specific text types before speech synthesis
3. **Rich client rendering** with syntax highlighting, link formatting, and word-by-word speech tracking

These patterns enable sophisticated handling of complex bot responses where different content types require different treatment for speech and display, while maintaining privacy through output transformation.

**Sources:** [code-helper/README.md:18-28](), [code-helper/server/bot.py:1-251](), [code-helper/client/src/app.js:1-421]()

---

# Page: Video Transform Android

# Video Transform Android

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml](p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts](p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt](p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/Preferences.kt](p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/Preferences.kt)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt](p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt)

</details>



This page documents the Android client implementation for the Video Transform example, which demonstrates video streaming capabilities using the SmallWebRTC transport. This example showcases camera video transmission alongside audio conversation with a Pipecat bot.

**Scope**: This page covers the Android-specific client implementation located in `p2p-webrtc/video-transform/client/android/small-webrtc-client/`. For the Simple Chatbot Android client that uses Daily transport instead of SmallWebRTC, see [Android Client](#2.2). For general P2P WebRTC deployment patterns, see [Pipecat Cloud P2P WebRTC](#4.3).

## Purpose and Key Features

The Video Transform Android example demonstrates:

- **SmallWebRTC Transport**: Integration with `PipecatClientSmallWebRTC` for lightweight WebRTC video/audio streaming
- **Video Capabilities**: Camera capture and transmission alongside voice conversation
- **Direct API Connection**: Connects directly to a backend WebRTC server endpoint via HTTP API
- **Jetpack Compose UI**: Modern Android UI implementation with reactive state management

This example differs from the Simple Chatbot Android client by using SmallWebRTC transport for video support rather than Daily.co's infrastructure.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:1-187](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts:1-76]()

## Architecture Overview

```mermaid
graph TB
    subgraph "UI Layer"
        MA[MainActivity]
        CS[ConnectSettings]
        ICL[InCallLayout]
        PS[PermissionScreen]
    end
    
    subgraph "State Management"
        VCM[VoiceClientManager]
        Prefs[Preferences]
        States["State Objects<br/>transportState<br/>botReady<br/>camera/mic<br/>tracks"]
    end
    
    subgraph "Pipecat Client Layer"
        PCC[PipecatClient]
        SWRTC[SmallWebRTCTransport]
        Callbacks[PipecatEventCallbacks]
    end
    
    subgraph "Backend Connection"
        API[Backend API Endpoint]
        Pipeline[Pipecat Pipeline]
    end
    
    MA --> CS
    MA --> ICL
    MA --> PS
    MA --> VCM
    CS --> VCM
    CS --> Prefs
    ICL --> VCM
    
    VCM --> States
    VCM --> PCC
    VCM --> Callbacks
    PCC --> SWRTC
    
    SWRTC -- "HTTP API Request" --> API
    API --> Pipeline
    SWRTC <-- "WebRTC Media" --> Pipeline
    
    Callbacks -- "State Updates" --> States
    States -- "Compose Observation" --> MA
```

**Architecture Diagram: Component Relationships**

The architecture follows a three-tier pattern: UI layer built with Jetpack Compose, state management through `VoiceClientManager`, and client layer using `PipecatClient` with `SmallWebRTCTransport`.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:53-122](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:32-171]()

## VoiceClientManager

The `VoiceClientManager` class serves as the central coordinator for client functionality, managing connection lifecycle, state, and event handling.

### Core Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Client instantiation | Creates `PipecatClient` with `SmallWebRTCTransport` |
| Connection management | Handles `startBotAndConnect()` and `disconnect()` |
| State synchronization | Maintains Compose-observable state objects |
| Event routing | Routes `PipecatEventCallbacks` to UI state |
| Input control | Manages camera and microphone enable/disable |

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:32-61]()

### State Properties

The `VoiceClientManager` exposes multiple reactive state properties that the UI observes:

```mermaid
graph LR
    subgraph "Connection State"
        TS[state: TransportState?]
        BR[botReady: Boolean]
        EX[expiryTime: Timestamp?]
        ERR[errors: List<Error>]
    end
    
    subgraph "Conversation State"
        BT[botIsTalking: Boolean]
        UT[userIsTalking: Boolean]
        BAL[botAudioLevel: Float]
        UAL[userAudioLevel: Float]
    end
    
    subgraph "Media State"
        MIC[mic: Boolean]
        CAM[camera: Boolean]
        TRK[tracks: Tracks?]
    end
    
    VCM[VoiceClientManager]
    VCM --> TS
    VCM --> BR
    VCM --> EX
    VCM --> ERR
    VCM --> BT
    VCM --> UT
    VCM --> BAL
    VCM --> UAL
    VCM --> MIC
    VCM --> CAM
    VCM --> TRK
```

**State Properties Diagram**

All state properties use Compose's `mutableStateOf` or `mutableFloatStateOf` for reactive UI updates.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:38-56]()

### Connection Initialization

The connection process involves several steps:

```mermaid
sequenceDiagram
    participant UI as UI/ConnectSettings
    participant VCM as VoiceClientManager
    participant PC as PipecatClient
    participant SWRTC as SmallWebRTCTransport
    participant API as Backend API
    
    UI->>VCM: start(baseUrl, apiKey)
    VCM->>VCM: Create PipecatEventCallbacks
    VCM->>VCM: Create PipecatClientOptions<br/>enableMic=true, enableCam=true
    VCM->>SWRTC: new SmallWebRTCTransport(context)
    VCM->>PC: new PipecatClient(transport, options)
    VCM->>PC: startBotAndConnect(APIRequest)
    PC->>SWRTC: Establish WebRTC connection
    SWRTC->>API: HTTP POST with headers
    API-->>SWRTC: WebRTC session details
    SWRTC-->>PC: Connection established
    PC-->>VCM: onTransportStateChanged(Connected)
    VCM-->>UI: state.value = Connected
```

**Connection Sequence Diagram**

The connection is initiated via `start()` method at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:62-171](). The method:

1. Checks if client already exists (prevents duplicate connections)
2. Sets initial state to `Disconnected`
3. Creates `PipecatEventCallbacks` with handlers for all lifecycle events
4. Configures `PipecatClientOptions` with both microphone and camera enabled
5. Instantiates `SmallWebRTCTransport` with Android context
6. Creates `PipecatClient` with the transport and options
7. Calls `startBotAndConnect()` with `APIRequest` containing endpoint URL and authorization headers

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:62-171]()

### Event Callback Handling

The `PipecatEventCallbacks` implementation routes events to state properties:

| Callback Method | State Update |
|----------------|--------------|
| `onTransportStateChanged(state)` | Updates `state.value` |
| `onBackendError(message)` | Adds to `errors` list |
| `onBotReady(data)` | Sets `botReady.value = true` |
| `onBotStartedSpeaking()` | Sets `botIsTalking.value = true` |
| `onBotStoppedSpeaking()` | Sets `botIsTalking.value = false` |
| `onUserStartedSpeaking()` | Sets `userIsTalking.value = true` |
| `onUserStoppedSpeaking()` | Sets `userIsTalking.value = false` |
| `onTracksUpdated(tracks)` | Updates `tracks.value` |
| `onInputsUpdated(camera, mic)` | Updates `camera.value` and `mic.value` |
| `onUserAudioLevel(level)` | Updates `userAudioLevel.floatValue` |
| `onRemoteAudioLevel(level, participant)` | Updates `botAudioLevel.floatValue` |
| `onDisconnected()` | Resets all state and releases client |

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:70-147]()

### Media Control Methods

The `VoiceClientManager` provides methods for controlling camera and microphone:

- `enableCamera(enabled: Boolean)` - Calls `client.enableCam(enabled)` at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:173-175]()
- `enableMic(enabled: Boolean)` - Calls `client.enableMic(enabled)` at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:177-179]()
- `toggleCamera()` - Toggles camera state at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:181]()
- `toggleMic()` - Toggles microphone state at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:182]()
- `stop()` - Disconnects client at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:184-186]()

Each method includes error handling via the `displayErrors()` extension.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:173-186]()

## UI Components and Layout

The application uses Jetpack Compose for UI rendering with three main screens:

### MainActivity Structure

```mermaid
graph TB
    MA[MainActivity]
    SC[Scaffold]
    BOX[Box Container]
    
    subgraph "Conditional Rendering"
        PS[PermissionScreen<br/>Always shown for permissions]
        CS[ConnectSettings<br/>Shown when state == null]
        ICL[InCallLayout<br/>Shown when state != null]
        AD[AlertDialog<br/>Shown when errors exist]
    end
    
    MA --> SC
    SC --> BOX
    BOX --> PS
    BOX --> CS
    BOX --> ICL
    BOX --> AD
    
    CS -.calls.-> VCM[VoiceClientManager.start]
    ICL -.observes.-> VCM
    AD -.dismisses.-> VCM
```

**MainActivity Component Hierarchy**

The `MainActivity` at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:53-122]() instantiates `VoiceClientManager` and renders different screens based on connection state.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:53-122]()

### ConnectSettings Component

The `ConnectSettings` composable provides the pre-connection configuration UI:

**Input Fields:**
- **Backend URL**: Text field for the WebRTC server endpoint URL
- **API Key**: Text field for optional bearer token authorization

The component reads/writes values from `Preferences.backendUrl` and `Preferences.apiKey` (persistent storage). When the "Connect" button is pressed, it calls `voiceClientManager.start()` with these values.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:125-242]()

### Error Handling

Error display is managed through an `AlertDialog` that shows the first error from `voiceClientManager.errors`:

```mermaid
stateDiagram-v2
    [*] --> NoError: errors.isEmpty()
    NoError --> ShowDialog: error added to list
    ShowDialog --> NoError: User clicks OK / dismiss
    
    state ShowDialog {
        [*] --> Display
        Display --> RemoveFirst: Dismiss action
    }
```

**Error Handling State Machine**

Errors are added by the `onBackendError` callback and can be dismissed by the user, which removes them from the list.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:80-117]()

## SmallWebRTC Transport Integration

The Video Transform example uses `SmallWebRTCTransport` rather than Daily's transport, providing a lightweight WebRTC implementation.

### Transport Instantiation

The `SmallWebRTCTransport` is created at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:155-158]():

```kotlin
val client = PipecatClient(
    transport = SmallWebRTCTransport(context),
    options = options
)
```

The transport requires an Android `Context` for accessing system resources (camera, microphone, network).

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:155-158]()

### API Request Configuration

Connection is initiated via `startBotAndConnect()` with an `APIRequest`:

```mermaid
graph LR
    subgraph "APIRequest Configuration"
        EP[endpoint<br/>Backend URL]
        RD[requestData<br/>Empty Object]
        HD[headers<br/>Authorization Bearer]
    end
    
    subgraph "HTTP Layer"
        POST[HTTP POST Request]
    end
    
    subgraph "WebRTC Layer"
        SDP[SDP Offer/Answer]
        ICE[ICE Candidates]
    end
    
    EP --> POST
    RD --> POST
    HD --> POST
    POST --> SDP
    POST --> ICE
```

**API Request Flow**

The request at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:160-168]() includes:
- `endpoint`: The backend server URL
- `requestData`: Empty JSON object
- `headers`: Optional authorization bearer token

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:160-168]()

### Video and Audio Enablement

The `PipecatClientOptions` enables both audio and video at creation:

```kotlin
val options = PipecatClientOptions(
    enableMic = true,
    enableCam = true,
    callbacks = callbacks
)
```

This differs from audio-only examples that set `enableCam = false`.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:149-153]()

## Video Handling and Tracks

The application manages video tracks through the `onTracksUpdated` callback:

### Track State Management

```mermaid
graph TB
    subgraph "Track Updates"
        CB[onTracksUpdated Callback]
        TS[tracks State]
    end
    
    subgraph "Tracks Object"
        LOCAL[local: MediaStreamTrack?<br/>User's camera]
        BOT[bot: Map<String, MediaStreamTrack><br/>Bot video tracks]
    end
    
    subgraph "UI Rendering"
        VV[VideoView Components]
        ICL[InCallLayout]
    end
    
    CB --> TS
    TS --> LOCAL
    TS --> BOT
    LOCAL --> VV
    BOT --> VV
    VV --> ICL
```

**Video Track Flow**

The `tracks` state property stores `Tracks` objects containing local and remote video tracks. The UI layer (`InCallLayout`) renders these tracks using appropriate video view components.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:119-121](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:55]()

### Camera Control

Camera state is managed independently from tracks:

- **State tracking**: `camera` boolean at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:54]()
- **Update callback**: `onInputsUpdated(camera, mic)` at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:123-126]()
- **Control methods**: `enableCamera()` and `toggleCamera()` at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:173-182]()

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:54](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:123-126](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:173-182]()

## Preferences Management

The `Preferences` singleton provides persistent storage for connection settings:

### Storage Architecture

```mermaid
graph LR
    subgraph "Preferences Object"
        BU[backendUrl: StringPref]
        AK[apiKey: StringPref]
    end
    
    subgraph "StringPref Implementation"
        MS[mutableStateOf<String?>]
        SP[SharedPreferences]
        LIS[ChangeListener]
    end
    
    subgraph "UI Layer"
        TF[TextField Components]
        CS[ConnectSettings]
    end
    
    BU --> MS
    AK --> MS
    MS <--> SP
    SP --> LIS
    LIS --> MS
    
    TF --> BU
    TF --> AK
    CS --> BU
    CS --> AK
```

**Preferences Architecture**

The `Preferences` object at [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/Preferences.kt:11-77]() uses:
- **SharedPreferences**: Android's persistent key-value storage
- **StringPref wrapper**: Reactive wrapper that exposes Compose `mutableStateOf`
- **Change listeners**: Automatically sync state when preferences change

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/Preferences.kt:11-77]()

### Stored Values

| Preference Key | Property | Description |
|---------------|----------|-------------|
| `backend_url` | `Preferences.backendUrl` | WebRTC server endpoint URL |
| `api_key` | `Preferences.apiKey` | Optional bearer token for authorization |

Values persist across app restarts and are automatically loaded on initialization.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/Preferences.kt:13-14](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/Preferences.kt:75-76]()

## Build Configuration and Dependencies

### Gradle Configuration

The `build.gradle.kts` at [p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts:1-76]() specifies:

**Android Configuration:**
- `namespace`: `ai.pipecat.small_webrtc_client`
- `compileSdk`: 35
- `minSdk`: 26
- `targetSdk`: 35
- **Java Version**: 11

**Build Features:**
- Jetpack Compose enabled
- BuildConfig generation enabled

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts:8-56]()

### Key Dependencies

```mermaid
graph TB
    subgraph "Pipecat Dependencies"
        PCSWRTC[ai.pipecat:small-webrtc-transport<br/>v1.1.0]
    end
    
    subgraph "Android Jetpack"
        CORE[androidx.core:core-ktx]
        LIFECYCLE[androidx.lifecycle:lifecycle-runtime-ktx]
        ACTIVITY[androidx.activity:activity-compose]
        COMPOSE[androidx.compose:compose-bom]
    end
    
    subgraph "UI Components"
        M3[androidx.material3]
        PERM[accompanist-permissions]
        CONST[constraintlayout-compose]
    end
    
    subgraph "Serialization"
        KJSON[kotlinx-serialization-json]
    end
    
    APP[Application]
    APP --> PCSWRTC
    APP --> CORE
    APP --> LIFECYCLE
    APP --> ACTIVITY
    APP --> COMPOSE
    APP --> M3
    APP --> PERM
    APP --> CONST
    APP --> KJSON
```

**Dependency Graph**

The primary Pipecat dependency is `ai.pipecat:small-webrtc-transport` at version 1.1.0, specified in [p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml:5]() and [p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml:18]().

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts:59-74](), [p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml:1-35]()

### Version Catalog

The `libs.versions.toml` manages versions:

| Dependency | Version |
|-----------|---------|
| `pipecatClient` | 1.1.0 |
| `kotlin` | 2.0.20 |
| `composeBom` | 2024.12.01 |
| `accompanistPermissions` | 0.34.0 |
| `kotlinxSerializationJson` | 1.7.1 |

Sources: [p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml:1-35]()

## Comparison with Simple Chatbot Android

The Video Transform Android client differs from the Simple Chatbot Android client in several key ways:

| Aspect | Video Transform | Simple Chatbot (Page 2.2) |
|--------|----------------|---------------------------|
| **Transport** | `SmallWebRTCTransport` | `DailyTransport` |
| **Video Support** | Enabled (`enableCam = true`) | Disabled |
| **Connection Method** | Direct API endpoint | Daily.co room |
| **Authentication** | Bearer token in headers | Daily.co room token/credentials |
| **Room Management** | Server-side only | Client creates Daily rooms |
| **Package** | `ai.pipecat:small-webrtc-transport` | `ai.pipecat:daily-transport` |
| **UI Focus** | Camera/video controls prominent | Audio-only controls |

The Video Transform example provides a more direct WebRTC integration suitable for custom backends, while Simple Chatbot uses Daily.co's managed infrastructure.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:149-158]()

## Complete Data Flow

```mermaid
sequenceDiagram
    participant UI as MainActivity/UI
    participant VCM as VoiceClientManager
    participant PCC as PipecatClient
    participant SWRTC as SmallWebRTCTransport
    participant BE as Backend Server
    
    Note over UI,BE: Initialization Phase
    UI->>VCM: start(baseUrl, apiKey)
    VCM->>PCC: Create with SmallWebRTCTransport
    VCM->>PCC: startBotAndConnect(APIRequest)
    PCC->>SWRTC: Initialize connection
    SWRTC->>BE: HTTP POST with auth headers
    BE-->>SWRTC: WebRTC session config
    SWRTC-->>PCC: Connection established
    PCC-->>VCM: onTransportStateChanged(Connected)
    VCM-->>UI: state.value updated
    
    Note over UI,BE: Media Setup Phase
    SWRTC->>SWRTC: Enumerate camera/mic devices
    SWRTC->>PCC: Request permissions
    PCC-->>VCM: onInputsUpdated(camera, mic)
    VCM-->>UI: camera/mic state updated
    SWRTC->>BE: Send local video/audio tracks
    BE-->>SWRTC: Send bot video/audio tracks
    SWRTC-->>VCM: onTracksUpdated(tracks)
    VCM-->>UI: tracks.value updated
    
    Note over UI,BE: Conversation Phase
    SWRTC->>BE: User audio stream
    BE-->>SWRTC: Bot audio stream
    BE-->>SWRTC: onUserStartedSpeaking event
    SWRTC-->>VCM: onUserStartedSpeaking()
    VCM-->>UI: userIsTalking = true
    BE-->>SWRTC: onBotStartedSpeaking event
    SWRTC-->>VCM: onBotStartedSpeaking()
    VCM-->>UI: botIsTalking = true
    
    loop Audio Level Updates
        SWRTC-->>VCM: onUserAudioLevel(level)
        SWRTC-->>VCM: onRemoteAudioLevel(level)
        VCM-->>UI: Audio levels updated
    end
    
    Note over UI,BE: User Control
    UI->>VCM: toggleCamera()
    VCM->>PCC: enableCam(!camera)
    PCC->>SWRTC: Update local tracks
    SWRTC-->>VCM: onInputsUpdated(camera, mic)
    VCM-->>UI: camera state updated
    
    Note over UI,BE: Disconnection
    UI->>VCM: stop()
    VCM->>PCC: disconnect()
    PCC->>SWRTC: Close connection
    SWRTC->>BE: Terminate session
    SWRTC-->>VCM: onDisconnected()
    VCM->>VCM: Reset all state
    VCM->>PCC: release()
    VCM-->>UI: state.value = null
```

**Complete Application Data Flow**

This sequence illustrates the full lifecycle from connection through conversation to disconnection, showing how state flows from the backend through the transport and client layers to the UI.

Sources: [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:62-186](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:53-122]()

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)
- [phone-chatbot/daily-pstn-dial-in/Dockerfile](phone-chatbot/daily-pstn-dial-in/Dockerfile)
- [phone-chatbot/daily-pstn-dial-in/README.md](phone-chatbot/daily-pstn-dial-in/README.md)
- [phone-chatbot/daily-pstn-dial-in/bot.py](phone-chatbot/daily-pstn-dial-in/bot.py)
- [phone-chatbot/daily-pstn-dial-in/env.example](phone-chatbot/daily-pstn-dial-in/env.example)
- [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml](phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml)
- [phone-chatbot/daily-pstn-dial-in/pyproject.toml](phone-chatbot/daily-pstn-dial-in/pyproject.toml)
- [twilio-chatbot/outbound/Dockerfile](twilio-chatbot/outbound/Dockerfile)
- [twilio-chatbot/outbound/README.md](twilio-chatbot/outbound/README.md)
- [twilio-chatbot/outbound/bot.py](twilio-chatbot/outbound/bot.py)
- [twilio-chatbot/outbound/env.example](twilio-chatbot/outbound/env.example)
- [twilio-chatbot/outbound/pcc-deploy.toml](twilio-chatbot/outbound/pcc-deploy.toml)
- [twilio-chatbot/outbound/pyproject.toml](twilio-chatbot/outbound/pyproject.toml)
- [twilio-chatbot/outbound/server.py](twilio-chatbot/outbound/server.py)
- [twilio-chatbot/outbound/server_utils.py](twilio-chatbot/outbound/server_utils.py)

</details>



This document covers configuration and setup patterns across all examples in the pipecat-examples repository. Each example requires proper configuration of environment variables, API keys, and deployment settings. The repository supports multiple deployment targets including local development, Pipecat Cloud, AWS AgentCore, and various telephony integrations.

## Configuration Patterns Overview

The repository follows standardized configuration patterns across examples, with variations based on deployment target and transport layer. All examples use environment variables for API keys and service credentials, with different loading mechanisms for local development versus production deployment.

### Configuration File Types

**Title: Configuration Files by Deployment Target**

```mermaid
graph TB
    subgraph "Local Development"
        envExample["env.example<br/>Template file"]
        dotEnv[".env<br/>Local secrets"]
        pyproject["pyproject.toml<br/>Dependencies"]
    end
    
    subgraph "Pipecat Cloud Deployment"
        pccDeploy["pcc-deploy.toml<br/>Deployment config"]
        secretSet["Secret sets<br/>Cloud platform"]
        dockerfile["Dockerfile<br/>Container image"]
    end
    
    subgraph "AWS AgentCore Deployment"
        agentEnv["agent/.env<br/>Agent secrets"]
        serverEnv["server/.env<br/>Server config"]
        launchScript["scripts/launch.sh<br/>Deployment script"]
    end
    
    subgraph "Twilio Integration"
        twilioEnv[".env<br/>ENV variable"]
        localMode["ENV=local<br/>ngrok URL"]
        prodMode["ENV=production<br/>Pipecat Cloud"]
    end
    
    envExample --> dotEnv
    dotEnv --> pyproject
    
    pccDeploy --> secretSet
    pccDeploy --> dockerfile
    
    agentEnv --> launchScript
    serverEnv --> launchScript
    
    twilioEnv --> localMode
    twilioEnv --> prodMode
```

**Sources:** [deployment/aws-agentcore-websocket/README.md:14-78](), [twilio-chatbot/outbound/README.md:66-80](), [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:1-9]()

### Common Configuration Elements

All examples share common configuration requirements regardless of deployment target:

| Element | Purpose | Examples |
|---------|---------|----------|
| **AI Service Keys** | Authentication for STT, LLM, TTS services | `DEEPGRAM_API_KEY`, `OPENAI_API_KEY`, `CARTESIA_API_KEY` |
| **Transport Keys** | WebRTC and telephony platform credentials | `DAILY_API_KEY`, `TWILIO_ACCOUNT_SID` |
| **Cloud Provider Keys** | AWS, Google Cloud authentication | `AWS_ACCESS_KEY_ID`, `GOOGLE_API_KEY` |
| **Python Version** | Minimum runtime version | `>=3.10` |
| **Dependency Manager** | Package installation tool | `uv` |

**Sources:** [deployment/aws-agentcore-websocket/agent/env.example:1-6](), [phone-chatbot/daily-pstn-dial-in/env.example:1-7](), [twilio-chatbot/outbound/env.example:1-14]()

## Environment Variables and API Keys

Environment variables provide the primary configuration mechanism for API keys, service credentials, and deployment settings. Each example includes an `env.example` template file that documents required variables.

### AI Service Credentials

**Title: AI Service API Keys and Usage**

```mermaid
graph TB
    subgraph "Speech-to-Text Services"
        deepgramKey["DEEPGRAM_API_KEY"]
        deepgramService["DeepgramSTTService"]
    end
    
    subgraph "Language Model Services"
        openaiKey["OPENAI_API_KEY"]
        googleKey["GOOGLE_API_KEY"]
        awsKeys["AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY<br/>AWS_REGION"]
        openaiService["OpenAILLMService"]
        googleService["GoogleLLMService"]
        awsService["AWSBedrockLLMService"]
    end
    
    subgraph "Text-to-Speech Services"
        cartesiaKey["CARTESIA_API_KEY"]
        cartesiaService["CartesiaTTSService"]
    end
    
    deepgramKey --> deepgramService
    openaiKey --> openaiService
    googleKey --> googleService
    awsKeys --> awsService
    cartesiaKey --> cartesiaService
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:47](), [twilio-chatbot/outbound/bot.py:37-44](), [deployment/aws-agentcore-websocket/agent/agent.py:49-60]()

### Core AI Service Variables

Each example requires API keys for speech processing and language model services:

| Variable | Service | Usage in Code | Required By |
|----------|---------|---------------|-------------|
| `DEEPGRAM_API_KEY` | Deepgram STT | `DeepgramSTTService(api_key=os.getenv("DEEPGRAM_API_KEY"))` | All voice examples |
| `OPENAI_API_KEY` | OpenAI LLM | `OpenAILLMService(api_key=os.getenv("OPENAI_API_KEY"))` | Most examples |
| `GOOGLE_API_KEY` | Google Gemini | `GoogleLLMService(api_key=os.getenv("GOOGLE_API_KEY"))` | Twilio outbound |
| `CARTESIA_API_KEY` | Cartesia TTS | `CartesiaTTSService(api_key=os.getenv("CARTESIA_API_KEY"))` | Most examples |
| `AWS_ACCESS_KEY_ID` | AWS Bedrock | `AWSBedrockLLMService()` (uses env vars automatically) | AgentCore examples |
| `AWS_SECRET_ACCESS_KEY` | AWS Bedrock | `AWSBedrockLLMService()` (uses env vars automatically) | AgentCore examples |
| `AWS_REGION` | AWS services | Used by boto3 clients | AgentCore examples |

**Sources:** [phone-chatbot/daily-pstn-dial-in/env.example:4-7](), [twilio-chatbot/outbound/env.example:2-4](), [deployment/aws-agentcore-websocket/agent/env.example:1-5]()

### Transport and Platform Credentials

**Title: Transport Layer Authentication**

```mermaid
graph LR
    subgraph "WebRTC Transport"
        dailyKey["DAILY_API_KEY"]
        dailyTransport["DailyTransport"]
        dailyParams["DailyParams<br/>api_key parameter"]
    end
    
    subgraph "Telephony Transport"
        twilioSid["TWILIO_ACCOUNT_SID"]
        twilioToken["TWILIO_AUTH_TOKEN"]
        twilioSerializer["TwilioFrameSerializer"]
        twilioClient["TwilioClient"]
    end
    
    subgraph "AWS AgentCore"
        agentArn["AGENT_RUNTIME_ARN"]
        wsUrl["WebSocket URL<br/>generation"]
        sigV4["SigV4QueryAuth"]
    end
    
    dailyKey --> dailyParams
    dailyParams --> dailyTransport
    
    twilioSid --> twilioSerializer
    twilioToken --> twilioSerializer
    twilioSid --> twilioClient
    twilioToken --> twilioClient
    
    agentArn --> wsUrl
    wsUrl --> sigV4
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:142](), [twilio-chatbot/outbound/bot.py:112-116](), [deployment/aws-agentcore-websocket/server/server.py:57-68]()

### Transport Configuration Variables

Platform-specific credentials enable different transport layers:

| Variable | Purpose | Usage Pattern | Example Location |
|----------|---------|---------------|------------------|
| `DAILY_API_KEY` | Daily.co room creation | `DailyParams(api_key=request.daily_api_key)` | [phone-chatbot/daily-pstn-dial-in/bot.py:142]() |
| `TWILIO_ACCOUNT_SID` | Twilio authentication | `TwilioFrameSerializer(account_sid=os.getenv("TWILIO_ACCOUNT_SID"))` | [twilio-chatbot/outbound/bot.py:114]() |
| `TWILIO_AUTH_TOKEN` | Twilio authentication | `TwilioClient(account_sid, auth_token)` | [twilio-chatbot/outbound/server_utils.py:119]() |
| `AGENT_RUNTIME_ARN` | AWS AgentCore runtime | Generated by `launch.sh` script | [deployment/aws-agentcore-websocket/server/server.py:57]() |

**Sources:** [phone-chatbot/daily-pstn-dial-in/env.example:2](), [twilio-chatbot/outbound/env.example:6-8]()

### Environment Variable Loading

**Title: Environment Variable Loading Pattern**

```mermaid
graph TD
    subgraph "Local Development"
        envFile[".env file"]
        dotenvLoad["load_dotenv(override=True)"]
        osGetenv["os.getenv('VAR_NAME')"]
        serviceInit["Service initialization"]
    end
    
    subgraph "Pipecat Cloud"
        secretSet["Secret set<br/>in pcc-deploy.toml"]
        cloudPlatform["Pipecat Cloud platform"]
        containerEnv["Container environment"]
    end
    
    subgraph "AWS AgentCore"
        agentEnv["agent/.env"]
        launchScript["launch.sh --env"]
        runtimeEnv["AgentCore runtime<br/>environment"]
    end
    
    envFile --> dotenvLoad
    dotenvLoad --> osGetenv
    osGetenv --> serviceInit
    
    secretSet --> cloudPlatform
    cloudPlatform --> containerEnv
    containerEnv --> osGetenv
    
    agentEnv --> launchScript
    launchScript --> runtimeEnv
    runtimeEnv --> osGetenv
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:33](), [twilio-chatbot/outbound/bot.py:30](), [deployment/aws-agentcore-websocket/scripts/launch.sh:20-64]()

The standard pattern uses `python-dotenv` for local development:

```python
from dotenv import load_dotenv
import os

load_dotenv(override=True)

# Access variables
api_key = os.getenv("DEEPGRAM_API_KEY")
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:15,33](), [twilio-chatbot/outbound/bot.py:10,30]()

## Local Development Setup

Local development requires Python 3.10+, the `uv` package manager, and proper environment configuration. Most examples can be tested locally using ngrok for webhook tunneling before deploying to production.

### Development Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | >=3.10 | Runtime environment |
| `uv` | Latest | Package manager |
| ngrok | Latest | Local webhook tunneling |
| Docker | Latest | Container builds (optional) |

**Sources:** [deployment/aws-agentcore-websocket/README.md:11-12](), [phone-chatbot/daily-pstn-dial-in/README.md:38-43]()

### Local Setup Workflow

**Title: Local Development Environment Setup**

```mermaid
graph TD
    subgraph "Initial Setup"
        clone["Clone repository"]
        navExample["cd to example directory"]
        copyEnv["cp env.example .env"]
        editEnv["Edit .env with API keys"]
    end
    
    subgraph "Dependency Installation"
        uvSync["uv sync"]
        installDeps["Install dependencies"]
    end
    
    subgraph "Local Execution"
        runBot["uv run bot.py"]
        startNgrok["ngrok http 7860"]
        configWebhook["Configure webhook URL"]
    end
    
    subgraph "Testing"
        testConnection["Test bot connection"]
        verifyServices["Verify API services"]
    end
    
    clone --> navExample
    navExample --> copyEnv
    copyEnv --> editEnv
    editEnv --> uvSync
    uvSync --> installDeps
    installDeps --> runBot
    runBot --> startNgrok
    startNgrok --> configWebhook
    configWebhook --> testConnection
    testConnection --> verifyServices
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:47-60](), [twilio-chatbot/outbound/README.md:46-63]()

### Environment File Configuration

The setup process for each example follows a consistent pattern:

1. **Copy template**: `cp env.example .env`
2. **Add API keys**: Edit `.env` with service credentials
3. **Install dependencies**: `uv sync`
4. **Run locally**: `uv run bot.py` or `uv run server.py`

**Example: Daily PSTN Dial-in Setup**

```bash
cd phone-chatbot/daily-pstn-dial-in
cp env.example .env
# Edit .env with your API keys
uv sync
uv run bot.py -t daily --dialin
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:47-60]()

### ngrok Tunneling for Local Development

**Title: ngrok Local Webhook Flow**

```mermaid
graph LR
    subgraph "External Service"
        twilio["Twilio/Daily<br/>Service"]
        webhook["Webhook request"]
    end
    
    subgraph "ngrok Tunnel"
        ngrokUrl["https://abc123.ngrok.io"]
        tunnel["Secure tunnel"]
    end
    
    subgraph "Local Machine"
        localhost["localhost:7860"]
        botServer["Bot server<br/>FastAPI"]
    end
    
    twilio --> webhook
    webhook --> ngrokUrl
    ngrokUrl --> tunnel
    tunnel --> localhost
    localhost --> botServer
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:97-103](), [twilio-chatbot/outbound/README.md:92-100]()

Most examples run on port 7860 by default. To expose locally:

```bash
# Start your bot
uv run bot.py

# In separate terminal
ngrok http 7860

# Optional: use custom subdomain
ngrok http 7860 --subdomain your-subdomain
```

The ngrok URL must be configured in the external service (Twilio webhook, Daily dial-in config, etc.).

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:97-99](), [twilio-chatbot/outbound/README.md:94-100]()

### Local Testing Modes

**AWS AgentCore Local Testing**

The AWS AgentCore example supports local agent testing:

```bash
# Terminal 1: Run agent locally
cd deployment/aws-agentcore-websocket/agent
uv run python agent.py

# Terminal 2: Run server with LOCAL_AGENT flag
cd ../server
LOCAL_AGENT=1 uv run python server.py
```

This routes connections to `ws://localhost:8080/ws` instead of AWS.

**Sources:** [deployment/aws-agentcore-websocket/README.md:126-145](), [deployment/aws-agentcore-websocket/server/server.py:50-52]()

### Dependency Management with UV

Each example includes a `pyproject.toml` defining its dependencies:

**Example: Daily PSTN Dependencies**

```toml
[project]
name = "daily-pstn-dial-in"
requires-python = ">=3.10"
dependencies = [
    "pipecat-ai[daily,deepgram,cartesia,openai,silero,local-smart-turn-v3,runner]>=0.0.98",
    "pipecatcloud>=0.2.15",
]
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/pyproject.toml:1-9]()

The `pipecat-ai` package uses optional dependencies (extras) to include only needed services:
- `daily`: Daily transport
- `deepgram`: Deepgram STT
- `cartesia`: Cartesia TTS
- `openai`: OpenAI LLM
- `silero`: Silero VAD
- `runner`: Development runner
- `websocket`: WebSocket transport
- `aws`: AWS Bedrock services

**Sources:** [phone-chatbot/daily-pstn-dial-in/pyproject.toml:7](), [deployment/aws-agentcore-websocket/agent/pyproject.toml:8]()

## Local Development Environment

Setting up a local development environment requires Python 3.10+, environment variable configuration, and proper API key setup for the services you plan to use.

### Setup Process

```mermaid
graph TD
    subgraph "Environment Setup"
        python["Python 3.10+<br/>Installation"]
        clone["Repository Clone<br/>git clone"]
        envFile["Environment File<br/>Copy env.example to .env"]
        apiKeys["API Key Configuration<br/>Service registration"]
    end
    
    subgraph "Development Tools"
        uv["UV Installation<br/>Package manager"]
        preCommit["Pre-commit Setup<br/>git hooks"]
        deps["Dependency Installation<br/>Example-specific"]
    end
    
    subgraph "Validation"
        runExample["Run Example<br/>Verify configuration"]
        testConnection["Test Service Connections<br/>API key validation"]
    end
    
    python --> clone
    clone --> envFile
    envFile --> apiKeys
    apiKeys --> uv
    uv --> preCommit
    preCommit --> deps
    deps --> runExample
    runExample --> testConnection
```

**Sources:** [pyproject.toml:6](), [runner-examples/env.example:1-15]()

---

# Page: Environment Variables and API Keys

# Environment Variables and API Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)
- [phone-chatbot/daily-pstn-dial-in/Dockerfile](phone-chatbot/daily-pstn-dial-in/Dockerfile)
- [phone-chatbot/daily-pstn-dial-in/README.md](phone-chatbot/daily-pstn-dial-in/README.md)
- [phone-chatbot/daily-pstn-dial-in/bot.py](phone-chatbot/daily-pstn-dial-in/bot.py)
- [phone-chatbot/daily-pstn-dial-in/env.example](phone-chatbot/daily-pstn-dial-in/env.example)
- [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml](phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml)
- [phone-chatbot/daily-pstn-dial-in/pyproject.toml](phone-chatbot/daily-pstn-dial-in/pyproject.toml)
- [twilio-chatbot/inbound/Dockerfile](twilio-chatbot/inbound/Dockerfile)
- [twilio-chatbot/inbound/README.md](twilio-chatbot/inbound/README.md)
- [twilio-chatbot/inbound/bot.py](twilio-chatbot/inbound/bot.py)
- [twilio-chatbot/inbound/env.example](twilio-chatbot/inbound/env.example)
- [twilio-chatbot/inbound/pcc-deploy.toml](twilio-chatbot/inbound/pcc-deploy.toml)
- [twilio-chatbot/inbound/pyproject.toml](twilio-chatbot/inbound/pyproject.toml)
- [twilio-chatbot/outbound/Dockerfile](twilio-chatbot/outbound/Dockerfile)
- [twilio-chatbot/outbound/README.md](twilio-chatbot/outbound/README.md)
- [twilio-chatbot/outbound/bot.py](twilio-chatbot/outbound/bot.py)
- [twilio-chatbot/outbound/env.example](twilio-chatbot/outbound/env.example)
- [twilio-chatbot/outbound/pcc-deploy.toml](twilio-chatbot/outbound/pcc-deploy.toml)
- [twilio-chatbot/outbound/pyproject.toml](twilio-chatbot/outbound/pyproject.toml)
- [twilio-chatbot/outbound/server.py](twilio-chatbot/outbound/server.py)
- [twilio-chatbot/outbound/server_utils.py](twilio-chatbot/outbound/server_utils.py)

</details>



This document provides a comprehensive guide to configuring environment variables and API keys required for running the various examples in the pipecat-examples repository. These environment variables enable integration with external AI services, communication platforms, and monitoring tools that power the Pipecat pipeline components.

For information about project-level configuration files and dependency management, see [Project Configuration](#4.1). For local development environment setup, see [Local Development Setup](#4.3).

## Environment Variable Categories

The pipecat-examples repository requires environment variables across several service categories, each serving different pipeline components. The variables are categorized by their role in the Pipecat processing pipeline.

```mermaid
graph TB
    subgraph "Environment Variables by Service Category"
        subgraph "Core AI Services"
            OpenAI["OPENAI_API_KEY"]
            Deepgram["DEEPGRAM_API_KEY"] 
            Cartesia["CARTESIA_API_KEY"]
        end
        
        subgraph "Communication Platforms"
            Daily["DAILY_API_KEY"]
            TwilioSID["TWILIO_ACCOUNT_SID"]
            TwilioToken["TWILIO_AUTH_TOKEN"]
            Telnyx["TELNYX_API_KEY"]
            PlivoID["PLIVO_AUTH_ID"]
            PlivoToken["PLIVO_AUTH_TOKEN"]
        end
        
        subgraph "Pipeline Components"
            STTProcessor["Speech-to-Text Processor"]
            LLMProcessor["Language Model Processor"]
            TTSProcessor["Text-to-Speech Processor"]
            TransportLayer["Transport Layer"]
        end
        
        subgraph "Example Applications"
            SimpleChat["simple-chatbot"]
            PhoneBot["phone-chatbot"]
            WebSocket["websocket examples"]
        end
    end
    
    OpenAI --> LLMProcessor
    Deepgram --> STTProcessor
    Cartesia --> TTSProcessor
    Daily --> TransportLayer
    TwilioSID --> TransportLayer
    TwilioToken --> TransportLayer
    Telnyx --> TransportLayer
    PlivoID --> TransportLayer
    PlivoToken --> TransportLayer
    
    STTProcessor --> SimpleChat
    LLMProcessor --> SimpleChat
    TTSProcessor --> SimpleChat
    TransportLayer --> SimpleChat
    TransportLayer --> PhoneBot
    TransportLayer --> WebSocket
```

Sources: [runner-examples/env.example:1-14]()

## Core AI Service Keys

The following environment variables are required for the core AI processing pipeline components used across most examples.

### Required AI Service Variables

| Variable | Service | Component | Purpose |
|----------|---------|-----------|---------|
| `OPENAI_API_KEY` | OpenAI | LLM Processor | Language model inference and chat completion |
| `DEEPGRAM_API_KEY` | Deepgram | STT Processor | Real-time speech-to-text transcription |
| `CARTESIA_API_KEY` | Cartesia | TTS Processor | High-quality text-to-speech synthesis |

These three variables form the core AI processing stack and are marked as "Required for all examples" in the environment configuration.

```mermaid
graph LR
    subgraph "Core AI Pipeline Flow"
        AudioInput["Audio Input"] --> DeepgramSTT["Deepgram STT<br/>DEEPGRAM_API_KEY"]
        DeepgramSTT --> OpenAILLM["OpenAI LLM<br/>OPENAI_API_KEY"]
        OpenAILLM --> CartesiaTTS["Cartesia TTS<br/>CARTESIA_API_KEY"]
        CartesiaTTS --> AudioOutput["Audio Output"]
    end
```

Sources: [runner-examples/env.example:2-4]()

## Communication Platform Keys

Communication platform environment variables enable different transport mechanisms for connecting clients to Pipecat bots. Each platform requires specific authentication credentials.

### Daily.co Integration

```
DAILY_API_KEY=your_daily_key
```

The `DAILY_API_KEY` enables integration with Daily.co's video/audio room infrastructure, used by examples that require WebRTC transport capabilities.

### Telephony Service Integration

Telephony services require multiple authentication parameters:

| Service | Environment Variables | Usage |
|---------|----------------------|-------|
| Twilio | `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` | PSTN/SIP phone integration |
| Telnyx | `TELNYX_API_KEY` | Alternative telephony provider |
| Plivo | `PLIVO_AUTH_ID`, `PLIVO_AUTH_TOKEN` | Alternative telephony provider |

```mermaid
graph TB
    subgraph "Telephony Integration Architecture"
        PhoneNetwork["PSTN/SIP Network"] --> TelephonyGateway["Telephony Gateway"]
        
        subgraph "Service Options"
            TwilioAuth["Twilio<br/>TWILIO_ACCOUNT_SID<br/>TWILIO_AUTH_TOKEN"]
            TelnyxAuth["Telnyx<br/>TELNYX_API_KEY"]
            PlivoAuth["Plivo<br/>PLIVO_AUTH_ID<br/>PLIVO_AUTH_TOKEN"]
        end
        
        TelephonyGateway --> TwilioAuth
        TelephonyGateway --> TelnyxAuth
        TelephonyGateway --> PlivoAuth
        
        TwilioAuth --> PipecatBot["Pipecat Bot Instance"]
        TelnyxAuth --> PipecatBot
        PlivoAuth --> PipecatBot
    end
```

Sources: [runner-examples/env.example:6-14]()

## Environment Variable Setup

### Basic Configuration File

The repository provides a template environment file that can be copied and customized:

```bash
# Copy the example environment file
cp runner-examples/env.example .env

# Edit the file with your API keys
vim .env
```

The example file structure follows this pattern:
- Required services are listed first
- Optional services are grouped by category
- Comments indicate which examples require specific keys

### Service Account Setup

Each service requires account creation and API key generation:

1. **OpenAI**: Create account at OpenAI platform, generate API key in dashboard
2. **Deepgram**: Sign up for Deepgram account, obtain API key from console
3. **Cartesia**: Register for Cartesia service, generate API credentials
4. **Daily.co**: Create Daily developer account, obtain room API key
5. **Telephony Services**: Register with chosen provider, obtain authentication credentials

Sources: [runner-examples/env.example:1-14]()

## Advanced Service Integration

Beyond the core AI services, additional environment variables may be required for specific examples or advanced features.

### Monitoring and Observability

Examples that include monitoring capabilities may require additional environment variables for:

- **Langfuse**: LLM observability and tracing
- **OpenTelemetry**: Distributed tracing configuration  
- **Sentry**: Error monitoring and alerting

### Alternative AI Services

Some examples support alternative AI service providers:

- **Google Gemini**: For multimodal and Gemini Live examples
- **AWS Bedrock**: For AWS Strands integration
- **ElevenLabs**: Alternative text-to-speech provider
- **Silero**: Local VAD and TTS capabilities

### Cloud Deployment Services

Production deployment examples may require:

- **Fly.io**: Application deployment platform
- **Modal**: Serverless deployment
- **Cerebrium**: GPU-accelerated inference
- **Pipecat Cloud**: Managed Pipecat hosting

Sources: [runner-examples/env.example:1-14](), [runner-examples/requirements.txt:1]()

## Security Best Practices

### Environment Variable Management

1. **Never commit API keys to version control**
2. **Use separate environment files for different deployment stages**
3. **Rotate API keys regularly according to service recommendations**
4. **Implement least-privilege access for service accounts**

### Local Development Security

```bash
# Add .env to .gitignore
echo ".env" >> .gitignore

# Set restrictive permissions on environment files
chmod 600 .env
```

### Production Deployment Security

For production deployments, use secure secret management:

- Cloud provider secret managers (AWS Secrets Manager, GCP Secret Manager)
- Kubernetes secrets for containerized deployments
- Environment variable injection at runtime
- Encrypted configuration management tools

Sources: [runner-examples/env.example:1-14]()

## Example-Specific Requirements

Different examples in the repository have varying environment variable requirements based on their functionality.

### Minimal Requirements

Basic examples like `simple-chatbot` require only the core AI service keys:
- `OPENAI_API_KEY`
- `DEEPGRAM_API_KEY` 
- `CARTESIA_API_KEY`
- `DAILY_API_KEY`

### Telephony Examples

Phone-based examples (`phone-chatbot`, `twilio-chatbot`) additionally require telephony service credentials.

### Advanced AI Examples

Examples with specialized AI capabilities may require additional service keys:
- AWS Strands examples need AWS credentials
- Multimodal examples may need Google Gemini keys
- Translation examples might require additional language service APIs

Sources: [runner-examples/env.example:1-14]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)
- [phone-chatbot/daily-pstn-dial-in/Dockerfile](phone-chatbot/daily-pstn-dial-in/Dockerfile)
- [phone-chatbot/daily-pstn-dial-in/README.md](phone-chatbot/daily-pstn-dial-in/README.md)
- [phone-chatbot/daily-pstn-dial-in/bot.py](phone-chatbot/daily-pstn-dial-in/bot.py)
- [phone-chatbot/daily-pstn-dial-in/env.example](phone-chatbot/daily-pstn-dial-in/env.example)
- [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml](phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml)
- [phone-chatbot/daily-pstn-dial-in/pyproject.toml](phone-chatbot/daily-pstn-dial-in/pyproject.toml)
- [twilio-chatbot/outbound/Dockerfile](twilio-chatbot/outbound/Dockerfile)
- [twilio-chatbot/outbound/README.md](twilio-chatbot/outbound/README.md)
- [twilio-chatbot/outbound/bot.py](twilio-chatbot/outbound/bot.py)
- [twilio-chatbot/outbound/env.example](twilio-chatbot/outbound/env.example)
- [twilio-chatbot/outbound/pcc-deploy.toml](twilio-chatbot/outbound/pcc-deploy.toml)
- [twilio-chatbot/outbound/pyproject.toml](twilio-chatbot/outbound/pyproject.toml)
- [twilio-chatbot/outbound/server.py](twilio-chatbot/outbound/server.py)
- [twilio-chatbot/outbound/server_utils.py](twilio-chatbot/outbound/server_utils.py)

</details>



This page describes the procedures and tools for running Pipecat bots locally during development. Local development enables rapid iteration, debugging, and testing of bot logic before deployment to production environments. For information about environment variables and API keys required for local development, see [Environment Variables and API Keys](#6.1). For deployment-specific configurations, see [Deployment Configurations](#6.3).

## Prerequisites

Local development requires the following system components:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.10+ | Runtime for Pipecat bots |
| `uv` | Latest | Package management and virtual environment creation |
| ngrok | Latest | HTTP/WebSocket tunneling for webhook testing |
| Git | Latest | Repository cloning |

All examples in the repository use `uv` as the package manager. Installation instructions for `uv` are available at https://docs.astral.sh/uv/.

## Virtual Environment Setup

Each example directory contains a `pyproject.toml` file that defines dependencies. The standard setup procedure uses `uv sync` to create a virtual environment and install dependencies:

```bash
cd <example-directory>
uv sync
```

This command reads [pyproject.toml]() and creates a virtual environment with all required dependencies installed. For examples with development dependencies, `uv sync` automatically includes them when `[dependency-groups]` sections exist in the project file.

### Example: Daily PSTN Dial-in

```bash
cd phone-chatbot/daily-pstn-dial-in
uv sync
```

Dependencies are defined in [phone-chatbot/daily-pstn-dial-in/pyproject.toml:6-9]() and include `pipecat-ai` with transport-specific extras.

### Example: AWS AgentCore WebSocket Agent

```bash
cd deployment/aws-agentcore-websocket/agent
uv sync
```

Dependencies for the agent are defined in [deployment/aws-agentcore-websocket/agent/pyproject.toml:6-9]() and include `bedrock-agentcore` and Pipecat services.

**Sources:** [phone-chatbot/daily-pstn-dial-in/pyproject.toml:1-24](), [deployment/aws-agentcore-websocket/agent/pyproject.toml:1-10](), [twilio-chatbot/outbound/pyproject.toml:1-12]()

## Local Bot Execution Patterns

### FastAPI WebSocket Bots

Bots that use FastAPI WebSocket transports run directly as Python applications. The `uv run` command executes the bot within the virtual environment:

```bash
uv run python bot.py
```

The bot starts a FastAPI server, typically on port 7860, and listens for WebSocket connections. This pattern is used in:
- Twilio chatbot examples [twilio-chatbot/outbound/server.py:109-112]()
- AWS AgentCore agents when testing locally [deployment/aws-agentcore-websocket/README.md:130-135]()

### Daily Transport Bots with Runner

Bots using Daily transport can leverage Pipecat's runner with the `-t daily` flag:

```bash
uv run bot.py -t daily --dialin
```

The `--dialin` flag enables webhook handling for PSTN dial-in functionality. The runner automatically creates a FastAPI server with the `/daily-dialin-webhook` endpoint on port 7860 [phone-chatbot/daily-pstn-dial-in/README.md:87-93]().

### Server-Agent Split Architecture

Some examples separate the HTTP server from the bot agent. The AWS AgentCore WebSocket example demonstrates this pattern:

1. Run the agent locally:
```bash
cd agent
uv run python agent.py
```

2. Run the server with local agent mode enabled:
```bash
cd server
LOCAL_AGENT=1 uv run python server.py
```

The `LOCAL_AGENT=1` environment variable instructs the server to return `ws://localhost:8080/ws` instead of generating AWS-signed URLs [deployment/aws-agentcore-websocket/server/server.py:50-52]().

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:87-100](), [twilio-chatbot/outbound/README.md:84-90](), [deployment/aws-agentcore-websocket/README.md:126-146]()

## Local Development Architecture

```mermaid
graph TB
    subgraph "Local Machine"
        Bot["bot.py<br/>FastAPI + Pipecat Pipeline<br/>Port 7860"]
        Ngrok["ngrok process<br/>HTTP/WS tunnel"]
        EnvFile[".env file<br/>API keys & config"]
    end
    
    subgraph "External Services"
        Twilio["Twilio<br/>Webhooks & Media Streams"]
        Daily["Daily<br/>WebRTC & PSTN"]
        AIServices["AI Services<br/>Deepgram, OpenAI, Cartesia"]
    end
    
    subgraph "Internet"
        NgrokURL["ngrok URL<br/>https://abc123.ngrok.io"]
    end
    
    Bot --> Ngrok
    Ngrok --> NgrokURL
    NgrokURL --> Twilio
    NgrokURL --> Daily
    Bot --> AIServices
    EnvFile -.loads into.-> Bot
    Twilio -.webhooks.-> NgrokURL
    Daily -.webhooks.-> NgrokURL
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:5-14](), [twilio-chatbot/outbound/README.md:17-21]()

## ngrok Tunneling

ngrok creates secure tunnels from public URLs to localhost, enabling webhook testing without deploying to production infrastructure. The standard invocation exposes a local port:

```bash
ngrok http 7860
```

ngrok generates a temporary public URL (e.g., `https://abc123.ngrok-free.app`) that forwards to `localhost:7860`. This URL must be configured in external service webhooks.

### Persistent Subdomains

For reusable URLs across development sessions, ngrok supports custom subdomains (requires ngrok account):

```bash
ngrok http 7860 --subdomain your-subdomain
```

This generates `https://your-subdomain.ngrok.io`, which remains stable across ngrok restarts [phone-chatbot/daily-pstn-dial-in/README.md:103]().

### Configuration Updates

After starting ngrok, update the `LOCAL_SERVER_URL` environment variable with the ngrok URL:

```bash
# In .env file
LOCAL_SERVER_URL=https://abc123.ngrok-free.app
```

This URL is used by server components to generate webhook URLs and WebSocket endpoints [twilio-chatbot/outbound/README.md:100]().

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:96-103](), [twilio-chatbot/outbound/README.md:92-100]()

## Local vs Production Configuration

### Environment Variable Switching

Examples that support both local and production deployment use the `ENV` environment variable to control behavior:

| ENV Value | Behavior | WebSocket URL Generation |
|-----------|----------|--------------------------|
| `local` | Uses ngrok URL from `LOCAL_SERVER_URL` | Converts https to wss from local URL |
| `production` | Uses Pipecat Cloud infrastructure | Routes to `wss://api.pipecat.daily.co` |

Implementation in [twilio-chatbot/outbound/server_utils.py:145-166]():

```python
def get_websocket_url() -> str:
    if os.getenv("ENV", "local").lower() == "local":
        local_server_url = os.getenv("LOCAL_SERVER_URL")
        ws_url = local_server_url.replace("https://", "wss://")
        return f"{ws_url}/ws"
    else:
        return "wss://api.pipecat.daily.co/ws/twilio"
```

### Local Agent Mode (AWS AgentCore)

The AWS AgentCore WebSocket server supports a `LOCAL_AGENT` flag that bypasses AWS URL signing:

```bash
LOCAL_AGENT=1 uv run python server.py
```

When set, the `/start` endpoint returns `ws://localhost:8080/ws` instead of generating AWS Bedrock AgentCore URLs [deployment/aws-agentcore-websocket/server/server.py:50-52]().

**Sources:** [twilio-chatbot/outbound/server_utils.py:145-166](), [deployment/aws-agentcore-websocket/README.md:126-146](), [deployment/aws-agentcore-websocket/server/server.py:42-87]()

## Webhook Configuration Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Bot as bot.py<br/>localhost:7860
    participant Ngrok as ngrok
    participant Service as External Service<br/>(Twilio/Daily)
    
    Dev->>Bot: uv run bot.py
    Note over Bot: Server starts on<br/>port 7860
    
    Dev->>Ngrok: ngrok http 7860
    Note over Ngrok: Generates public URL<br/>https://abc123.ngrok.io
    
    Dev->>Dev: Copy ngrok URL
    Dev->>Dev: Update .env with<br/>LOCAL_SERVER_URL
    
    Dev->>Service: Configure webhook URL<br/>https://abc123.ngrok.io/webhook
    
    Note over Service,Bot: Test webhook flow
    Service->>Ngrok: POST webhook data
    Ngrok->>Bot: Forward to localhost:7860
    Bot->>Ngrok: Response
    Ngrok->>Service: Forward response
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:96-117](), [twilio-chatbot/outbound/README.md:84-105]()

## Example-Specific Local Development

### Daily PSTN Dial-in Local Testing

1. Start the bot with dial-in support:
```bash
uv run bot.py -t daily --dialin
```

2. Expose via ngrok:
```bash
ngrok http 7860
```

3. Configure Daily phone number webhook to `https://<ngrok-url>.ngrok.io/daily-dialin-webhook`

4. Call the phone number to test

The bot implementation in [phone-chatbot/daily-pstn-dial-in/bot.py:113-162]() parses `DailyDialinRequest` from `runner_args.body` to access caller information.

### Twilio Outbound Local Testing

1. Start the server:
```bash
uv run server.py
```

2. Expose via ngrok:
```bash
ngrok http 7860
```

3. Update `LOCAL_SERVER_URL` in `.env` with ngrok URL

4. Initiate test call:
```bash
curl -X POST https://<ngrok-url>.ngrok.io/dialout \
  -H "Content-Type: application/json" \
  -d '{"to_number": "+15551234567", "from_number": "+15559876543"}'
```

The server in [twilio-chatbot/outbound/server.py:34-106]() handles the `/dialout` endpoint and generates TwiML that connects to the `/ws` WebSocket endpoint.

### AWS AgentCore Local Testing

1. Start the agent locally:
```bash
cd agent
uv run python agent.py
```

The agent creates a WebSocket server on port 8080 [deployment/aws-agentcore-websocket/agent/agent.py:177-179]().

2. Start the server with local agent mode:
```bash
cd server
LOCAL_AGENT=1 uv run python server.py
```

3. Client connects to server's `/start` endpoint, which returns `ws://localhost:8080/ws`

This workflow tests the agent pipeline without AWS infrastructure.

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:86-117](), [twilio-chatbot/outbound/README.md:82-126](), [deployment/aws-agentcore-websocket/README.md:126-146]()

## Local Development Port Mappings

```mermaid
graph LR
    subgraph "Standard Ports"
        Port7860["Port 7860<br/>FastAPI Servers"]
        Port8080["Port 8080<br/>AgentCore Agents"]
    end
    
    subgraph "Services"
        DailyBot["Daily PSTN Bot<br/>bot.py -t daily --dialin"]
        TwilioServer["Twilio Server<br/>server.py"]
        AgentCoreAgent["AgentCore Agent<br/>agent.py"]
        AgentCoreServer["AgentCore Server<br/>server.py"]
    end
    
    DailyBot --> Port7860
    TwilioServer --> Port7860
    AgentCoreServer --> Port7860
    AgentCoreAgent --> Port8080
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:93](), [twilio-chatbot/outbound/server.py:110](), [deployment/aws-agentcore-websocket/README.md:137](), [deployment/aws-agentcore-websocket/server/server.py:91]()

## Environment File Management

Each example provides an `env.example` template that must be copied to `.env` for local development:

```bash
cp env.example .env
```

Edit `.env` to add API keys and configuration. The `.env` file is loaded by bot code using `python-dotenv`:

```python
from dotenv import load_dotenv
load_dotenv(override=True)
```

This pattern appears in [phone-chatbot/daily-pstn-dial-in/bot.py:33](), [twilio-chatbot/outbound/bot.py:30](), and [deployment/aws-agentcore-websocket/agent/agent.py:35]().

### Required Variables for Local Development

| Variable | Examples Using | Purpose |
|----------|---------------|---------|
| `DEEPGRAM_API_KEY` | All | Speech-to-text service |
| `OPENAI_API_KEY` | Daily PSTN | LLM inference |
| `GOOGLE_API_KEY` | Twilio outbound | LLM inference |
| `CARTESIA_API_KEY` | All | Text-to-speech service |
| `DAILY_API_KEY` | Daily PSTN | Daily room creation |
| `TWILIO_ACCOUNT_SID` | Twilio | Twilio API authentication |
| `TWILIO_AUTH_TOKEN` | Twilio | Twilio API authentication |
| `LOCAL_SERVER_URL` | Twilio | ngrok URL for webhooks |

**Sources:** [phone-chatbot/daily-pstn-dial-in/env.example:1-7](), [twilio-chatbot/outbound/env.example:1-14](), [deployment/aws-agentcore-websocket/agent/env.example:1-6]()

## Testing Against Production Services

Local bots connect directly to production AI services (Deepgram, OpenAI, Cartesia) using API keys from `.env` files. This enables testing the complete pipeline locally before deployment.

```mermaid
graph TB
    subgraph "Local Development"
        LocalBot["bot.py<br/>localhost:7860"]
        LocalEnv[".env<br/>Production API keys"]
    end
    
    subgraph "Production AI Services"
        Deepgram["Deepgram STT<br/>api.deepgram.com"]
        OpenAI["OpenAI LLM<br/>api.openai.com"]
        Cartesia["Cartesia TTS<br/>api.cartesia.ai"]
    end
    
    LocalEnv --> LocalBot
    LocalBot --> Deepgram
    LocalBot --> OpenAI
    LocalBot --> Cartesia
```

Service initialization patterns in bot code:
- `DeepgramSTTService(api_key=os.getenv("DEEPGRAM_API_KEY"))` [phone-chatbot/daily-pstn-dial-in/bot.py:47]()
- `OpenAILLMService(api_key=os.getenv("OPENAI_API_KEY"))` [phone-chatbot/daily-pstn-dial-in/bot.py:54]()
- `CartesiaTTSService(api_key=os.getenv("CARTESIA_API_KEY"))` [phone-chatbot/daily-pstn-dial-in/bot.py:49-52]()

**Sources:** [phone-chatbot/daily-pstn-dial-in/bot.py:36-54](), [twilio-chatbot/outbound/bot.py:36-44]()

## Common Development Commands

### Standard Development Workflow

```bash
# Navigate to example directory
cd <example-directory>

# Create virtual environment and install dependencies
uv sync

# Copy environment template and configure
cp env.example .env
# Edit .env with API keys

# Start the bot
uv run python bot.py

# In separate terminal: expose with ngrok
ngrok http 7860
```

### AgentCore Specific Workflow

```bash
# Configure agent with AgentCore
uv run agentcore configure -e agent/agent.py

# Test locally
cd agent
uv run python agent.py

# In separate terminal: run server in local mode
cd server
LOCAL_AGENT=1 uv run python server.py
```

**Sources:** [deployment/aws-agentcore-websocket/README.md:72-146]()

## Troubleshooting Local Development

### Port Already in Use

If port 7860 is already bound, the bot fails to start. Identify the process using the port:

```bash
lsof -i :7860
```

Terminate the process or use a different port by setting the `PORT` environment variable [twilio-chatbot/outbound/server.py:110]().

### ngrok Connection Refused

If ngrok shows connection refused errors, verify:
1. The bot is running on the expected port (default 7860)
2. The ngrok command specifies the correct port
3. Firewall rules allow localhost connections

### Environment Variables Not Loaded

Verify `.env` file exists in the correct directory and contains valid syntax. The `load_dotenv(override=True)` call loads variables when the bot starts [phone-chatbot/daily-pstn-dial-in/bot.py:33]().

### Webhook Not Receiving Requests

Common causes:
1. ngrok URL not updated in external service configuration
2. ngrok tunnel expired (free tier has time limits)
3. Webhook endpoint path mismatch (e.g., `/daily-dialin-webhook` vs `/webhook`)

Check ngrok's web interface at `http://localhost:4040` to inspect incoming requests.

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:176-200](), [twilio-chatbot/outbound/server.py:108-112]()

---

# Page: Deployment Configurations

# Deployment Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/aws-agentcore-websocket/README.md](deployment/aws-agentcore-websocket/README.md)
- [deployment/aws-agentcore-websocket/agent/agent.py](deployment/aws-agentcore-websocket/agent/agent.py)
- [deployment/aws-agentcore-websocket/agent/env.example](deployment/aws-agentcore-websocket/agent/env.example)
- [deployment/aws-agentcore-websocket/agent/pyproject.toml](deployment/aws-agentcore-websocket/agent/pyproject.toml)
- [deployment/aws-agentcore-websocket/pyproject.toml](deployment/aws-agentcore-websocket/pyproject.toml)
- [deployment/aws-agentcore-websocket/scripts/launch.sh](deployment/aws-agentcore-websocket/scripts/launch.sh)
- [deployment/aws-agentcore-websocket/server/README.md](deployment/aws-agentcore-websocket/server/README.md)
- [deployment/aws-agentcore-websocket/server/server.py](deployment/aws-agentcore-websocket/server/server.py)
- [p2p-webrtc/pipecat-cloud/.gitignore](p2p-webrtc/pipecat-cloud/.gitignore)
- [p2p-webrtc/pipecat-cloud/bot.py](p2p-webrtc/pipecat-cloud/bot.py)
- [p2p-webrtc/pipecat-cloud/client/README.md](p2p-webrtc/pipecat-cloud/client/README.md)
- [p2p-webrtc/pipecat-cloud/client/env.example](p2p-webrtc/pipecat-cloud/client/env.example)
- [p2p-webrtc/pipecat-cloud/client/index.html](p2p-webrtc/pipecat-cloud/client/index.html)
- [p2p-webrtc/pipecat-cloud/client/package-lock.json](p2p-webrtc/pipecat-cloud/client/package-lock.json)
- [p2p-webrtc/pipecat-cloud/client/package.json](p2p-webrtc/pipecat-cloud/client/package.json)
- [p2p-webrtc/pipecat-cloud/client/src/app.ts](p2p-webrtc/pipecat-cloud/client/src/app.ts)
- [p2p-webrtc/pipecat-cloud/client/src/style.css](p2p-webrtc/pipecat-cloud/client/src/style.css)
- [p2p-webrtc/pipecat-cloud/pyproject.toml](p2p-webrtc/pipecat-cloud/pyproject.toml)
- [phone-chatbot/daily-pstn-dial-in/Dockerfile](phone-chatbot/daily-pstn-dial-in/Dockerfile)
- [phone-chatbot/daily-pstn-dial-in/README.md](phone-chatbot/daily-pstn-dial-in/README.md)
- [phone-chatbot/daily-pstn-dial-in/bot.py](phone-chatbot/daily-pstn-dial-in/bot.py)
- [phone-chatbot/daily-pstn-dial-in/env.example](phone-chatbot/daily-pstn-dial-in/env.example)
- [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml](phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml)
- [phone-chatbot/daily-pstn-dial-in/pyproject.toml](phone-chatbot/daily-pstn-dial-in/pyproject.toml)

</details>



## Purpose and Scope

This document covers deployment-specific configuration files and processes for running Pipecat bots in production environments. It focuses on three primary deployment targets: **Pipecat Cloud**, **AWS Bedrock AgentCore**, and **Docker-based deployments**. For information about environment variables and API keys used across all environments, see [Environment Variables and API Keys](#6.1). For local development setup including ngrok tunneling, see [Local Development Setup](#6.2).

---

## Deployment Configuration Overview

The repository demonstrates three distinct deployment configurations, each with its own set of configuration files and deployment workflows:

```mermaid
graph TB
    subgraph "Configuration Files"
        PCC["pcc-deploy.toml<br/>Pipecat Cloud config"]
        Docker["Dockerfile<br/>Container image"]
        Launch["launch.sh<br/>AWS deployment script"]
        PyProject["pyproject.toml<br/>Dependencies"]
        EnvExample["env.example<br/>Environment template"]
    end
    
    subgraph "Deployment Targets"
        PipecatCloud["Pipecat Cloud<br/>Managed platform"]
        AWSAgentCore["AWS Bedrock AgentCore<br/>Agent runtime"]
        CustomDocker["Custom Docker<br/>Self-hosted"]
    end
    
    subgraph "Runtime Configuration"
        SecretSets["Secret Sets<br/>Pipecat Cloud secrets"]
        AgentEnv["Agent Environment<br/>AWS runtime vars"]
        ContainerEnv["Container Environment<br/>Docker env vars"]
    end
    
    PCC --> PipecatCloud
    Docker --> PipecatCloud
    Docker --> CustomDocker
    Launch --> AWSAgentCore
    PyProject --> PipecatCloud
    PyProject --> AWSAgentCore
    
    PipecatCloud --> SecretSets
    AWSAgentCore --> AgentEnv
    CustomDocker --> ContainerEnv
    
    EnvExample -.template.-> SecretSets
    EnvExample -.template.-> AgentEnv
    EnvExample -.template.-> ContainerEnv
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:1-9](), [phone-chatbot/daily-pstn-dial-in/Dockerfile:1-17](), [deployment/aws-agentcore-websocket/scripts/launch.sh:1-95](), [deployment/aws-agentcore-websocket/README.md:1-173]()

---

## Pipecat Cloud Deployment Configuration

### pcc-deploy.toml Structure

Pipecat Cloud deployments use a `pcc-deploy.toml` configuration file to specify deployment parameters:

| Field | Type | Description |
|-------|------|-------------|
| `agent_name` | string | Unique identifier for the agent |
| `image` | string | Docker image reference (username/image:tag) |
| `image_credentials` | string | Docker registry pull secret name |
| `secret_set` | string | Name of the secret set containing API keys |
| `agent_profile` | string | Resource allocation profile (e.g., "agent-1x") |
| `[scaling]` | section | Scaling configuration |
| `scaling.min_agents` | integer | Minimum number of agent instances |

**Example Configuration:**

```toml
agent_name = "daily-pstn-dial-in"
image = "your_username/daily-pstn-dial-in:0.1"
image_credentials = "your_dockerhub_image_pull_secret"
secret_set = "daily-pstn-secrets"
agent_profile = "agent-1x"

[scaling]
    min_agents = 1
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:1-9](), [deployment/aws-agentcore-websocket/README.md:102-118]()

### Pipecat Cloud Deployment Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Docker as "Docker Registry"
    participant PCC as "Pipecat Cloud CLI<br/>(pcc)"
    participant Platform as "Pipecat Cloud Platform"
    participant Agent as "Running Agent"
    
    Note over Dev,Agent: Build Phase
    Dev->>Dev: "Build Docker image<br/>docker build -t image:tag ."
    Dev->>Docker: "docker push image:tag"
    
    Note over Dev,Agent: Configuration Phase
    Dev->>Dev: "Create pcc-deploy.toml"
    Dev->>PCC: "Configure secret set<br/>(DEEPGRAM_API_KEY, etc.)"
    
    Note over Dev,Agent: Deployment Phase
    Dev->>PCC: "pcc deploy"
    PCC->>Platform: "Submit deployment<br/>with pcc-deploy.toml"
    Platform->>Docker: "Pull image"
    Platform->>Platform: "Inject secret_set vars"
    Platform->>Agent: "Start agent container"
    Agent->>Agent: "bot(runner_args) executed"
    
    Note over Dev,Agent: Runtime Phase
    Platform->>Agent: "Provide runner_args<br/>(room_url, token, body)"
    Agent->>Platform: "WebRTC/WebSocket connection"
```

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:113-149](), [phone-chatbot/daily-pstn-dial-in/README.md:119-143](), [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:1-9]()

### Secret Sets

Secret sets in Pipecat Cloud provide secure environment variable injection without exposing credentials in configuration files. They are referenced by the `secret_set` field in `pcc-deploy.toml` and managed through the Pipecat Cloud CLI or dashboard.

**Typical Secret Set Contents:**
- `DEEPGRAM_API_KEY` - Speech-to-text service
- `OPENAI_API_KEY` or `GOOGLE_API_KEY` - LLM inference
- `CARTESIA_API_KEY` - Text-to-speech service
- `DAILY_API_KEY` - WebRTC room creation (for telephony examples)

**Sources:** [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:4](), [phone-chatbot/daily-pstn-dial-in/env.example:1-7](), [deployment/aws-agentcore-websocket/README.md:50-56]()

---

## Docker Configuration

### Dockerfile Structure

Docker-based deployments use a standardized `Dockerfile` based on the `dailyco/pipecat-base` image, which includes Python, UV package manager, and common dependencies:

```dockerfile
FROM dailyco/pipecat-base:latest

# Enable bytecode compilation
ENV UV_COMPILE_BYTECODE=1

# Copy from the cache instead of linking since it's a mounted volume
ENV UV_LINK_MODE=copy

# Install the project's dependencies using the lockfile and settings
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev

# Copy the application code
COPY ./bot.py bot.py
```

**Key Components:**

| Component | Purpose |
|-----------|---------|
| `FROM dailyco/pipecat-base:latest` | Base image with Python, UV, and system dependencies |
| `UV_COMPILE_BYTECODE=1` | Enable Python bytecode compilation for faster startup |
| `UV_LINK_MODE=copy` | Copy dependencies instead of symlinking for container compatibility |
| `--mount=type=cache` | Use Docker BuildKit cache for faster rebuilds |
| `uv sync --locked --no-install-project --no-dev` | Install production dependencies only |

**Sources:** [phone-chatbot/daily-pstn-dial-in/Dockerfile:1-17]()

### Build and Push Process

```mermaid
graph LR
    subgraph "Local Development"
        PyProject["pyproject.toml<br/>Dependencies"]
        UVLock["uv.lock<br/>Locked versions"]
        BotPy["bot.py<br/>Agent code"]
    end
    
    subgraph "Docker Build"
        BaseImage["dailyco/pipecat-base:latest"]
        BuildCache["BuildKit Cache<br/>/root/.cache/uv"]
        UVSync["uv sync --locked<br/>--no-install-project<br/>--no-dev"]
        AppImage["your_username/agent:tag"]
    end
    
    subgraph "Container Registry"
        Registry["Docker Hub / ECR"]
    end
    
    subgraph "Deployment Target"
        PCC["Pipecat Cloud"]
        Custom["Custom Platform"]
    end
    
    PyProject --> UVSync
    UVLock --> UVSync
    BaseImage --> UVSync
    BuildCache --> UVSync
    UVSync --> AppImage
    BotPy --> AppImage
    
    AppImage --> Registry
    Registry --> PCC
    Registry --> Custom
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/Dockerfile:1-17](), [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:2-3]()

---

## AWS Bedrock AgentCore Deployment

### AgentCore Architecture

AWS AgentCore deployments consist of three components: the agent runtime hosted on AWS, a server that generates WebSocket URLs, and the client application:

```mermaid
graph TB
    subgraph "Deployment Process"
        LocalEnv["agent/.env<br/>Environment variables"]
        LaunchScript["scripts/launch.sh<br/>Deployment automation"]
        AgentCore["agentcore CLI<br/>bedrock-agentcore-starter-toolkit"]
    end
    
    subgraph "AWS Infrastructure"
        AgentRuntime["Bedrock AgentCore Runtime<br/>Agent ARN"]
        CloudWatch["CloudWatch Logs<br/>/aws/bedrock-agentcore/runtimes/*"]
        WSSURL["WebSocket URL<br/>wss://bedrock-agentcore.{region}.amazonaws.com"]
    end
    
    subgraph "Server Component"
        ServerEnv["server/.env<br/>AGENT_RUNTIME_ARN"]
        FastAPIServer["server.py<br/>POST /start endpoint"]
        SigV4Auth["SigV4QueryAuth<br/>Signed URL generation"]
    end
    
    subgraph "Client Application"
        Client["client/index.html"]
        Transport["FastAPIWebsocketTransport<br/>ProtobufFrameSerializer"]
    end
    
    LocalEnv --> LaunchScript
    LaunchScript --> AgentCore
    AgentCore --> AgentRuntime
    AgentRuntime --> CloudWatch
    
    LaunchScript --> ServerEnv
    ServerEnv --> FastAPIServer
    AgentRuntime --> WSSURL
    WSSURL --> FastAPIServer
    FastAPIServer --> SigV4Auth
    
    Client --> FastAPIServer
    SigV4Auth --> Client
    Client --> Transport
    Transport --> WSSURL
```

**Sources:** [deployment/aws-agentcore-websocket/README.md:1-173](), [deployment/aws-agentcore-websocket/scripts/launch.sh:1-95](), [deployment/aws-agentcore-websocket/server/server.py:1-94](), [deployment/aws-agentcore-websocket/agent/agent.py:157-179]()

### launch.sh Deployment Script

The `launch.sh` script automates the AgentCore deployment process by loading environment variables from the agent's `.env` file and passing them to the `agentcore launch` command:

**Script Workflow:**

1. **Load Environment Variables** - Reads `agent/.env` file [deployment/aws-agentcore-websocket/scripts/launch.sh:23-52]()
2. **Build Launch Command** - Constructs `agentcore launch --auto-update-on-conflict --env KEY="VALUE"` for each variable [deployment/aws-agentcore-websocket/scripts/launch.sh:19-64]()
3. **Execute Deployment** - Runs the launch command to deploy the agent [deployment/aws-agentcore-websocket/scripts/launch.sh:61-64]()
4. **Extract Agent ARN** - Retrieves the deployed agent's ARN from `agentcore status` [deployment/aws-agentcore-websocket/scripts/launch.sh:70-75]()
5. **Update Server Config** - Writes `AGENT_RUNTIME_ARN` to `server/.env` [deployment/aws-agentcore-websocket/scripts/launch.sh:78-95]()

**Key Features:**

| Feature | Implementation |
|---------|----------------|
| Environment variable filtering | Skips `PIPECAT_LOCAL_DEV` variable [deployment/aws-agentcore-websocket/scripts/launch.sh:39-42]() |
| Auto-conflict resolution | Uses `--auto-update-on-conflict` flag [deployment/aws-agentcore-websocket/scripts/launch.sh:19]() |
| Value quoting | Preserves special characters in values [deployment/aws-agentcore-websocket/scripts/launch.sh:47]() |
| ARN extraction | Parses `agentcore status` output to get Agent ARN [deployment/aws-agentcore-websocket/scripts/launch.sh:73]() |

**Sources:** [deployment/aws-agentcore-websocket/scripts/launch.sh:1-95]()

### AgentCore Configuration Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Script as "launch.sh"
    participant CLI as "agentcore CLI"
    participant AWS as "AWS Bedrock AgentCore"
    participant Server as "server/.env"
    
    Note over Dev,Server: Pre-deployment Setup
    Dev->>Dev: "Create agent/.env with API keys"
    Dev->>CLI: "agentcore configure -e agent/agent.py"
    CLI->>Dev: "Agent configured"
    
    Note over Dev,Server: Deployment
    Dev->>Script: "./scripts/launch.sh"
    Script->>Script: "Read agent/.env variables"
    Script->>CLI: "agentcore launch --env KEY1=val1 --env KEY2=val2 ..."
    CLI->>AWS: "Deploy agent with environment"
    AWS->>CLI: "Agent deployed"
    
    Note over Dev,Server: Post-deployment
    Script->>CLI: "agentcore status"
    CLI->>Script: "Agent ARN: arn:aws:bedrock-agentcore:..."
    Script->>Server: "Write AGENT_RUNTIME_ARN to server/.env"
    
    Note over Dev,Server: Server Startup
    Dev->>Server: "uv run python server.py"
    Server->>Server: "Load AGENT_RUNTIME_ARN from .env"
    Server->>Server: "Start FastAPI on port 7860"
```

**Sources:** [deployment/aws-agentcore-websocket/scripts/launch.sh:1-95](), [deployment/aws-agentcore-websocket/README.md:79-118]()

### AgentCore Agent Entry Point

The agent code uses the `BedrockAgentCoreApp` and defines a WebSocket entry point decorated with `@app.websocket`:

```python
from bedrock_agentcore import BedrockAgentCoreApp

app = BedrockAgentCoreApp()

@app.websocket
async def agentcore_bot(websocket, context):
    """Bot entry point for running on Amazon Bedrock AgentCore Runtime."""
    await websocket.accept()
    
    transport = FastAPIWebsocketTransport(
        websocket=websocket,
        params=FastAPIWebsocketParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            add_wav_header=False,
            vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.2)),
            turn_analyzer=LocalSmartTurnAnalyzerV3(),
            serializer=ProtobufFrameSerializer(),
        ),
    )
    
    await run_bot(transport, RunnerArguments())

if __name__ == "__main__":
    # Running on AgentCore Runtime
    app.run()
```

**Sources:** [deployment/aws-agentcore-websocket/agent/agent.py:157-179]()

### Server WebSocket URL Generation

The server component generates signed WebSocket URLs for clients to connect directly to the AgentCore runtime:

**Key Server Components:**

| Component | Function |
|-----------|----------|
| `POST /start` endpoint | Returns signed WebSocket URL for client connection [deployment/aws-agentcore-websocket/server/server.py:42-87]() |
| `AGENT_RUNTIME_ARN` | Agent identifier from `server/.env` [deployment/aws-agentcore-websocket/server/server.py:57]() |
| `SigV4QueryAuth` | AWS signature version 4 authentication [deployment/aws-agentcore-websocket/server/server.py:77]() |
| `LOCAL_AGENT=1` mode | Returns `ws://localhost:8080/ws` for local testing [deployment/aws-agentcore-websocket/server/server.py:50-52]() |

**URL Construction:**

```python
ws_url = f"wss://bedrock-agentcore.{region}.amazonaws.com/runtimes/{quote(agent_runtime_arn, safe='')}/ws"
```

**Sources:** [deployment/aws-agentcore-websocket/server/server.py:42-87](), [deployment/aws-agentcore-websocket/server/README.md:1-59]()

---

## Environment Variable Management in Production

### Deployment-Specific Environment Variables

Different deployment targets require different sets of environment variables:

**Pipecat Cloud (via Secret Sets):**
- Service API keys (Deepgram, OpenAI, Cartesia)
- Daily API key (for telephony examples)
- No AWS credentials needed (managed by platform)

**AWS AgentCore (via agent/.env and launch.sh):**
- `AWS_ACCESS_KEY_ID` - For Bedrock LLM access [deployment/aws-agentcore-websocket/agent/env.example:1]()
- `AWS_SECRET_ACCESS_KEY` - For Bedrock LLM access [deployment/aws-agentcore-websocket/agent/env.example:2]()
- `AWS_REGION` - AWS region for Bedrock [deployment/aws-agentcore-websocket/agent/env.example:3]()
- `DEEPGRAM_API_KEY` - STT service [deployment/aws-agentcore-websocket/agent/env.example:4]()
- `CARTESIA_API_KEY` - TTS service [deployment/aws-agentcore-websocket/agent/env.example:5]()

**AWS AgentCore Server (via server/.env):**
- `AWS_ACCESS_KEY_ID` - For generating signed URLs [deployment/aws-agentcore-websocket/server/README.md:15-16]()
- `AWS_SECRET_ACCESS_KEY` - For generating signed URLs [deployment/aws-agentcore-websocket/server/README.md:17]()
- `AWS_REGION` - AWS region [deployment/aws-agentcore-websocket/server/README.md:18]()
- `AGENT_RUNTIME_ARN` - Deployed agent ARN (auto-populated by launch.sh) [deployment/aws-agentcore-websocket/scripts/launch.sh:86-91]()

**Sources:** [deployment/aws-agentcore-websocket/agent/env.example:1-6](), [deployment/aws-agentcore-websocket/server/README.md:1-59](), [phone-chatbot/daily-pstn-dial-in/env.example:1-7]()

### Environment Variable Flow

```mermaid
graph TB
    subgraph "Development"
        EnvExample1["agent/env.example<br/>Template"]
        EnvExample2["server/env.example<br/>Template"]
        AgentEnv["agent/.env<br/>Deployment config"]
        ServerEnv["server/.env<br/>Runtime config"]
    end
    
    subgraph "Deployment Process"
        LaunchSh["launch.sh<br/>Reads agent/.env"]
        AgentCoreCmd["agentcore launch<br/>--env KEY=VALUE"]
    end
    
    subgraph "AWS AgentCore Runtime"
        RuntimeEnv["Agent Runtime Environment<br/>Injected variables"]
        AgentProcess["agent.py<br/>os.getenv()"]
    end
    
    subgraph "Server Runtime"
        ServerProcess["server.py<br/>os.getenv('AGENT_RUNTIME_ARN')"]
        SignedURL["Signed WebSocket URL<br/>wss://bedrock-agentcore..."]
    end
    
    EnvExample1 -.template.-> AgentEnv
    EnvExample2 -.template.-> ServerEnv
    
    AgentEnv --> LaunchSh
    LaunchSh --> AgentCoreCmd
    AgentCoreCmd --> RuntimeEnv
    RuntimeEnv --> AgentProcess
    
    LaunchSh --> ServerEnv
    ServerEnv --> ServerProcess
    ServerProcess --> SignedURL
```

**Sources:** [deployment/aws-agentcore-websocket/scripts/launch.sh:1-95](), [deployment/aws-agentcore-websocket/agent/agent.py:46-60](), [deployment/aws-agentcore-websocket/server/server.py:42-87]()

---

## Deployment-Specific Considerations

### Resource Profiles and Scaling

**Pipecat Cloud Agent Profiles:**

The `agent_profile` field in `pcc-deploy.toml` determines the compute resources allocated to each agent instance:

- `agent-1x` - Base resource allocation
- Custom profiles may be available depending on subscription tier

The `[scaling]` section controls agent instance count:

```toml
[scaling]
    min_agents = 1  # Minimum running instances
```

**Sources:** [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:5-8]()

### Telephony Webhook Configuration

For telephony examples (Daily PSTN dial-in), the webhook endpoint differs between local and production deployments:

**Local Development:**
```
https://your-ngrok-url.ngrok.io/daily-dialin-webhook
```

**Pipecat Cloud Production:**
```
https://api.pipecat.daily.co/v1/public/webhooks/{organization_id}/{agent_name}/dialin
```

The Pipecat Cloud platform automatically provides the `/dialin` webhook endpoint when deploying telephony agents, eliminating the need to manually configure webhook handling.

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:76-135]()

### Local Testing Before Deployment

Both AWS AgentCore and Pipecat Cloud deployments support local testing:

**AWS AgentCore Local Testing:**

Run the agent locally on port 8080:
```bash
cd agent
uv run python agent.py
```

Run the server with `LOCAL_AGENT=1`:
```bash
LOCAL_AGENT=1 uv run python server.py
```

The server returns `ws://localhost:8080/ws` when `LOCAL_AGENT=1` is set.

**Sources:** [deployment/aws-agentcore-websocket/README.md:126-145](), [deployment/aws-agentcore-websocket/server/server.py:50-52]()

**Pipecat Cloud Local Testing:**

Run bot with the development runner:
```bash
uv run bot.py -t daily --dialin
```

Expose with ngrok and configure the webhook to point to your ngrok URL.

**Sources:** [phone-chatbot/daily-pstn-dial-in/README.md:86-117]()

### Docker Image Credentials

When deploying to Pipecat Cloud with private Docker registries, the `image_credentials` field specifies a pull secret name configured in the Pipecat Cloud platform:

```toml
image_credentials = "your_dockerhub_image_pull_secret"
```

This allows the platform to authenticate with Docker Hub, AWS ECR, or other container registries to pull private images.

**Sources:** [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml:3]()

### Bot Entry Point Signature

All deployment targets expect a consistent bot entry point signature:

```python
async def bot(runner_args: RunnerArguments):
    """Main bot entry point compatible with Pipecat Cloud."""
    # Access deployment-specific data:
    # - runner_args.room_url (for Daily transport)
    # - runner_args.token (for Daily transport)
    # - runner_args.body (custom data, e.g., DailyDialinRequest)
    # - runner_args.handle_sigint (signal handling flag)
```

For AWS AgentCore, the entry point uses the `@app.websocket` decorator instead:

```python
@app.websocket
async def agentcore_bot(websocket, context):
    # WebSocket-based entry point
```

**Sources:** [p2p-webrtc/pipecat-cloud/bot.py:113-149](), [phone-chatbot/daily-pstn-dial-in/bot.py:113-162](), [deployment/aws-agentcore-websocket/agent/agent.py:157-179]()