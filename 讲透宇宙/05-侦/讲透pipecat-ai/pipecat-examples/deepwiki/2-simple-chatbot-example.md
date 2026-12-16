<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-examples · page 2 Simple Chatbot Example · fetched 2026-11-25 -->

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

