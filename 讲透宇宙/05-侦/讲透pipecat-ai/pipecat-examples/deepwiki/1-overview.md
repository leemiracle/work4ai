<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-examples · page 1 Overview · fetched 2026-11-25 -->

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

