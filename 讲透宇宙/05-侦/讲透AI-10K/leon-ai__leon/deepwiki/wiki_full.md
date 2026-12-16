# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.sample](.env.sample)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/BUG.md](.github/ISSUE_TEMPLATE/BUG.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [package.json](package.json)
- [scripts/check.js](scripts/check.js)
- [scripts/commit-msg.js](scripts/commit-msg.js)
- [scripts/setup/setup.js](scripts/setup/setup.js)
- [server/src/constants.ts](server/src/constants.ts)
- [server/src/index.ts](server/src/index.ts)
- [test/unit/server/core/asr.spec.js](test/unit/server/core/asr.spec.js)

</details>



Leon is an open-source personal assistant that runs on your server, designed to help users accomplish tasks through natural language interactions while maintaining privacy through offline operation capabilities.

## What is Leon?

Leon serves as a comprehensive AI assistant framework with modular architecture supporting both text and voice interactions. The system is built around a skill-based execution model that enables extensible functionality through community-developed capabilities.

**Core Capabilities:**
- **Natural Language Understanding**: Multi-approach NLU using traditional NLP models and LLM integration
- **Voice Processing**: Complete offline speech-to-text and text-to-speech pipeline via dedicated Python TCP server
- **Skill Execution**: Modular task framework supporting Node.js and Python implementations
- **LLM Integration**: Local and cloud-based large language model support for advanced language processing
- **Privacy-First Design**: Full offline operation capability with local model execution

**Current Version:** `1.0.0-beta.10+dev` (Leon is in active development with significant architectural improvements)

The system requires Node.js ≥ 22.13.1 and supports Linux, macOS, and Windows platforms. For detailed setup instructions, see [Setup & Configuration](#6).

Sources: [README.md:79-115](), [package.json:2-3](), [README.md:33-48]()

## System Architecture Overview

```mermaid
graph TD
    subgraph "Frontend Layer"
        WebApp["Web Application<br/>React/Vite Client"]
        ChatbotInterface["Chatbot Interface<br/>Socket.io Communication"]
    end
    
    subgraph "Core Leon Server (Node.js)"
        BrainOrchestrator["Brain Orchestrator<br/>NLU Processing & Skill Execution"]
        SocketServer["WebSocket Server<br/>Real-time Communication"]
        HTTPServer["HTTP Server<br/>REST API & Widget Endpoints"]
        LLMManager["LLM Manager<br/>Local & Cloud LLM Integration"]
        STT["Speech-to-Text<br/>Multiple Providers"]
        TTS["Text-to-Speech<br/>Multiple Providers"]
    end
    
    subgraph "Python TCP Server Process"
        TCPServer["TCP Server<br/>Audio Processing Hub"]
        ASR["Automatic Speech Recognition<br/>Whisper Models"]
        TTSModels["TTS Neural Models<br/>Voice Synthesis"]
        WakeWord["Wake Word Detection<br/>OpenWakeWord"]
        SpaCyNLP["spaCy NLP<br/>Entity Extraction"]
    end
    
    subgraph "Skill System"
        SkillBridges["Skill Bridges<br/>Node.js & Python SDKs"]
        SkillActions["Skill Actions<br/>Modular Capabilities"]
        SkillWidgets["Interactive Widgets<br/>Aurora UI Components"]
        SkillMemory["Skill Memory<br/>Persistent State"]
    end
    
    WebApp --> SocketServer
    WebApp --> HTTPServer
    ChatbotInterface --> BrainOrchestrator
    
    BrainOrchestrator --> LLMManager
    BrainOrchestrator --> SkillBridges
    BrainOrchestrator --> STT
    BrainOrchestrator --> TTS
    
    SocketServer --> TCPServer
    STT --> TCPServer
    TTS --> TCPServer
    
    TCPServer --> ASR
    TCPServer --> TTSModels
    TCPServer --> WakeWord
    TCPServer --> SpaCyNLP
    
    SkillBridges --> SkillActions
    SkillActions --> SkillWidgets
    SkillActions --> SkillMemory
```

Leon's architecture follows a modular design centered around the Brain Orchestrator, which coordinates all system interactions. The system consists of four main layers:

1. **Frontend Layer**: React/Vite web application with Socket.io communication
2. **Core Leon Server**: Node.js-based orchestration with HTTP/WebSocket servers and LLM integration
3. **Python TCP Server**: Dedicated process for audio processing, speech recognition, and NLP
4. **Skill System**: Modular framework supporting both Node.js and Python skill implementations

The architecture enables real-time communication, offline voice processing, and extensible skill development while maintaining clear separation of concerns.

Sources: [server/src/index.ts:1-212](), [server/src/constants.ts:1-349](), [package.json:1-167]()

## Core Components

### Brain & NLU

The Brain Orchestrator (`Brain`) is the central component that coordinates all Leon operations:
- Processes user utterances through the NLU pipeline
- Determines user intent via `ActionRecognitionLLMDuty` or traditional NLP
- Routes execution to appropriate skill bridges
- Orchestrates response generation and delivery

**NLU Processing Pipeline**

```mermaid
flowchart TD
    UserUtterance["User Utterance"] --> Brain["Brain Orchestrator"]
    Brain --> NLUPipeline["NLU Processing"]
    
    subgraph "Intent Recognition"
        NLUPipeline --> LLMActionRecognition["ActionRecognitionLLMDuty"]
        NLUPipeline --> TraditionalNLP["Main NLP Model<br/>leon-main-model.nlp"]
        LLMActionRecognition --> LLMActionsClassifier["LLM Actions Classifier<br/>leon-llm-actions-classifier.json"]
    end
    
    subgraph "Entity Extraction"
        NLUPipeline --> SpaCyNER["spaCy NER via TCP Server"]
        NLUPipeline --> CustomNERLLMDuty["CustomNERLLMDuty"]
        SpaCyNER --> GlobalResolvers["Global Resolvers Model<br/>leon-global-resolvers-model.nlp"]
        SpaCyNER --> SkillsResolvers["Skills Resolvers Model<br/>leon-skills-resolvers-model.nlp"]
    end
    
    LLMActionsClassifier --> SkillSelection["Skill Selection"]
    TraditionalNLP --> SkillSelection
    GlobalResolvers --> EntityData["Entity Data"]
    SkillsResolvers --> EntityData
    CustomNERLLMDuty --> EntityData
    
    SkillSelection --> SkillExecution["Skill Bridge Execution"]
    EntityData --> SkillExecution
```

Leon maintains three core NLP models stored in `MODELS_PATH`:
1. **Main NLP Model** (`MAIN_NLP_MODEL_PATH`): Primary intent classification
2. **Global Resolvers Model** (`GLOBAL_RESOLVERS_NLP_MODEL_PATH`): Cross-domain entity resolution  
3. **Skills Resolvers Model** (`SKILLS_RESOLVERS_NLP_MODEL_PATH`): Skill-specific entity resolution

Sources: [server/src/constants.ts:232-245](), [scripts/check.js:356-441]()

### Server System

Leon uses two server components for communication:

1. **HTTP Server**: Provides REST API endpoints for web clients
2. **Socket Server**: Enables real-time bidirectional communication

These servers allow Leon to communicate with various clients, including the web application. The communication is secured with an HTTP API key.

Sources: [server/src/index.ts:147-159](), [server/src/constants.ts:25-29](), [.env.sample:7-9](), [.env.sample:42-47]()

### LLM Integration

Leon integrates Large Language Models through the `LLMManager` and `LLMProvider` classes:

**LLM System Architecture**

```mermaid
flowchart TD
    LLMManager["LLM_MANAGER"] --> loadLLM["loadLLM()"]
    loadLLM --> LLMProvider["LLM_PROVIDER"]
    
    subgraph "LLM Provider Initialization"
        LLMProvider --> CheckVRAM["Check VRAM Requirements<br/>LLM_MINIMUM_FREE_VRAM"]
        CheckVRAM --> InitProvider["Initialize Provider"]
        InitProvider --> LocalProvider["Local Provider<br/>node-llama-cpp"]
        InitProvider --> GroqProvider["Groq Provider<br/>Cloud API"]
    end
    
    subgraph "LLM Duties System"
        LLMManager --> ActionRecognitionLLMDuty["ActionRecognitionLLMDuty"]
        LLMManager --> CustomNERLLMDuty["CustomNERLLMDuty"]
        LLMManager --> ParaphraseLLMDuty["ParaphraseLLMDuty"]
        LLMManager --> ConversationLLMDuty["ConversationLLMDuty"]
        LLMManager --> TranslationLLMDuty["TranslationLLMDuty"]
        LLMManager --> SummarizationLLMDuty["SummarizationLLMDuty"]
    end
    
    subgraph "Model Configuration"
        LocalProvider --> LLMPath["LLM_PATH<br/>models/llm/{LLM_FILE_NAME}"]
        LocalProvider --> LLMConfig["LLM_NAME_WITH_VERSION<br/>Model Metadata"]
    end
```

**LLM Configuration Options:**

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `LEON_LLM` | Enable/disable LLM | `false` |
| `LEON_LLM_PROVIDER` | Provider selection | `local` |
| `LEON_LLM_NLG` | Natural language generation | `false` |
| `LEON_LLM_ACTION_RECOGNITION` | Intent classification via LLM | `false` |
| `LEON_WARM_UP_LLM_DUTIES` | Pre-load LLM on startup | Development only |

The system supports local LLMs via `node-llama-cpp` (requires `LLM_MINIMUM_FREE_VRAM` = 8GB) and remote providers like Groq for cloud-based processing.

Sources: [server/src/constants.ts:247-339](), [server/src/index.ts:82-92](), [.env.sample:11-21]()

## Skill System

The skill system is Leon's modular framework for executing tasks. Skills can be implemented in either Node.js or Python.

```mermaid
flowchart TD
    Brain --> SkillExecution["Skill Execution"]
    
    SkillExecution --> NodeJSBridge["Node.js Bridge"]
    SkillExecution --> PythonBridge["Python Bridge"]
    
    NodeJSBridge --> NodeJSAction["Action Function (run)"]
    PythonBridge --> PythonAction["Python Action Function"]
    
    subgraph "Skill Structure"
        SkillJSON["skill.json"] --- ConfigJSON["config/{lang}.json"]
        ConfigJSON --- Actions["src/actions/{action}.ts/.py"]
        Actions --- Widgets["src/widgets/{widget}.ts/.py"]
        Actions --- Memory["memory/{name}.json"]
    end
    
    NodeJSAction --> ExecuteSkill["Execute Skill Logic"]
    PythonAction --> ExecuteSkill
    ExecuteSkill --> GenerateResponse["Generate Response"]
    GenerateResponse --> WidgetSystem["Widget System"]
```

Each skill consists of:
- Configuration files defining intents and utterances
- Action implementations (JavaScript/TypeScript or Python)
- Optional widget definitions for rich UI responses
- Memory files for persistent storage

The bridge components facilitate communication between the core system and skills, ensuring seamless execution regardless of the implementation language.

Sources: [README.md:99-115](), [scripts/check.js:219-285]()

## Voice Processing

Voice processing is handled through a dedicated Python TCP Server process that communicates with the main Leon server via `PYTHON_TCP_CLIENT`:

**Voice Processing Architecture**

```mermaid
flowchart TD
    subgraph "Leon Core Server"
        PYTHON_TCP_CLIENT["PYTHON_TCP_CLIENT<br/>TCP Communication"]
        STT["STT Provider<br/>Speech-to-Text Abstraction"]
        TTS["TTS Provider<br/>Text-to-Speech Abstraction"]
    end
    
    subgraph "Python TCP Server Process"
        TCPServer["TCP Server<br/>PYTHON_TCP_SERVER_BIN_PATH"]
        ASRModule["ASR Module<br/>faster-distil-whisper-large-v3"]
        TTSModule["TTS Module<br/>PYTHON_TCP_SERVER_TTS_MODEL_PATH"]
        WakeWordModule["Wake Word Detection<br/>OpenWakeWord"]
        SpaCyNLP["spaCy NLP<br/>EN_SPACY_MODEL_NAME<br/>FR_SPACY_MODEL_NAME"]
    end
    
    PYTHON_TCP_CLIENT <--> TCPServer
    STT --> PYTHON_TCP_CLIENT
    TTS --> PYTHON_TCP_CLIENT
    
    TCPServer --> ASRModule
    TCPServer --> TTSModule
    TCPServer --> WakeWordModule
    TCPServer --> SpaCyNLP
    
    ASRModule --> ASRModels["ASR Models<br/>PYTHON_TCP_SERVER_ASR_MODEL_DIR_PATH"]
    TTSModule --> TTSModels["TTS Models<br/>PYTHON_TCP_SERVER_TTS_MODEL_DIR_PATH"]
    TTSModule --> BERTModels["BERT Models<br/>bert-base-uncased<br/>bert-base-french-europeana-cased"]
```

**Voice Provider Configuration:**

| Provider Type | STT Options | TTS Options |
|--------------|-------------|-------------|
| **Offline** | Faster Whisper via TCP Server | VITS neural TTS via TCP Server |
| **Cloud** | Google Cloud STT, Watson STT | Amazon Polly, Google Cloud TTS, Watson TTS |

The TCP server runs as a separate process (`global.pythonTCPServerProcess`) and is spawned on startup with the configured language (`LangHelper.getShortCode(LEON_LANG)`). Communication occurs over `PYTHON_TCP_SERVER_HOST:PYTHON_TCP_SERVER_PORT`.

**Key Constants:**
- `PYTHON_TCP_SERVER_BIN_PATH`: Compiled binary location
- `PYTHON_TCP_SERVER_TTS_MODEL_HF_DOWNLOAD_URL`: HuggingFace model download
- `EN_SPACY_MODEL_NAME`/`FR_SPACY_MODEL_NAME`: spaCy models for entity extraction

Sources: [server/src/constants.ts:85-121](), [server/src/constants.ts:192-226](), [server/src/index.ts:56-77](), [.env.sample:32-40]()

## Deployment and Environment

Leon is designed to run across different environments:

```mermaid
flowchart TD
    LeonCLI["Leon CLI\n@leon-ai/cli"] --> InstallLeon["Install Leon"]
    
    InstallLeon --> ServerSetup["Server Setup"]
    InstallLeon --> VoiceSetup["Voice Setup"]
    InstallLeon --> SkillsSetup["Skills Setup"]
    
    ServerSetup --> StartLeon["Start Leon"]
    StartLeon --> WebApp["Web App\n(http://localhost:1337)"]
    
    subgraph "Environment Modes"
        Development["Development Mode\nLEON_NODE_ENV=development"]
        Production["Production Mode\nLEON_NODE_ENV=production"]
        Testing["Testing Mode\nLEON_NODE_ENV=testing"]
    end
```

Key environment considerations:
- Requires Node.js ≥ 22.13.1 and npm ≥ 10.9.2
- Supported on Linux, macOS, and Windows
- Minimum 4GB RAM required
- Additional VRAM required for local LLM usage

Sources: [README.md:125-156](), [package.json:20-26](), [server/src/constants.ts:11-28](), [scripts/check.js:155-180]()

## Development and Testing

Leon has a comprehensive development and testing pipeline:

| Component | Tool/Method | Purpose |
|-----------|-------------|---------|
| Linting | ESLint | Enforce code quality and style |
| Unit Testing | Jest | Test individual components |
| E2E Testing | Jest | Test complete workflows |
| JSON Testing | Jest | Validate configuration files |
| HTTP Testing | Jest | Test API endpoints |
| Continuous Integration | GitHub Actions | Automate testing and builds |

The project follows semantic versioning and has a structured commit message format to maintain clear development history.

Sources: [.github/workflows/lint.yml:1-37](), [.github/workflows/tests.yml:1-52](), [.github/workflows/build.yml:1-40](), [.github/CONTRIBUTING.md:80-126]()

## Conclusion

Leon represents a comprehensive open-source personal assistant framework with a modular architecture. Its design balances flexibility, privacy, and power through a combination of traditional NLP techniques and modern LLM capabilities. The system can be extended through skills and configured to run in various environments based on user needs.

For detailed information about specific components, refer to the dedicated wiki pages linked in this overview.

---

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [scripts/check.js](scripts/check.js)
- [scripts/setup/setup.js](scripts/setup/setup.js)
- [server/src/constants.ts](server/src/constants.ts)
- [server/src/core/index.ts](server/src/core/index.ts)
- [server/src/core/llm-manager/llm-provider.ts](server/src/core/llm-manager/llm-provider.ts)
- [server/src/core/llm-manager/llm-providers/groq-llm-provider.ts](server/src/core/llm-manager/llm-providers/groq-llm-provider.ts)
- [server/src/core/llm-manager/llm-providers/local-llm-provider.ts](server/src/core/llm-manager/llm-providers/local-llm-provider.ts)
- [server/src/core/llm-manager/persona.ts](server/src/core/llm-manager/persona.ts)
- [server/src/core/stt/stt.ts](server/src/core/stt/stt.ts)
- [server/src/core/tcp-client.ts](server/src/core/tcp-client.ts)
- [server/src/core/tts/tts.ts](server/src/core/tts/tts.ts)
- [server/src/helpers/skill-domain-helper.ts](server/src/helpers/skill-domain-helper.ts)
- [server/src/index.ts](server/src/index.ts)

</details>



This document details the main server components, initialization flow, and core service orchestration that form Leon's runtime architecture. It covers the Node.js server process, Python TCP server integration, and the coordination between major subsystems.

For information about the Brain's NLU processing pipeline, see [Brain & NLU Processing](#2.1). For details on skill execution and domain organization, see [Skill System](#3). For voice processing components, see [Voice Processing](#4).

## System Overview

Leon operates as a multi-process architecture with two primary runtime components: a Node.js main server and a Python TCP server process. The Node.js server acts as the central orchestrator, managing HTTP/WebSocket communication, skill execution, and coordination with the Python TCP server for audio processing and NLP tasks.

```mermaid
graph TB
    subgraph MainProcess["Leon Main Process (Node.js)"]
        MainEntry["index.ts<br/>Main Entry Point"]
        CoreSingletons["core/index.ts<br/>Core Singletons"]
        
        subgraph ServerComponents["Server Components"]
            HTTPServer["HTTP_SERVER<br/>Fastify Server"]
            SocketServer["SOCKET_SERVER<br/>Socket.io Server"]
            TCPClient["PYTHON_TCP_CLIENT<br/>TCP Client"]
        end
        
        subgraph ProcessingComponents["Processing Components"]
            Brain["BRAIN<br/>Main Orchestrator"]
            LLMManager["LLM_MANAGER<br/>Language Models"]
            STT["STT<br/>Speech-to-Text"]
            TTS["TTS<br/>Text-to-Speech"]
            NLU["NLU<br/>Natural Language Understanding"]
        end
    end
    
    subgraph PythonProcess["Python TCP Server Process"]
        TCPServer["tcp_server/src/main.py<br/>Python TCP Server"]
        AudioProcessing["Audio Processing<br/>ASR, TTS, Wake Word"]
        SpaCyNLP["spaCy NLP<br/>Entity Extraction"]
    end
    
    subgraph ExternalClients["External Clients"]
        WebApp["Web Application<br/>React Client"]
        HTTPClient["HTTP API Client"]
    end
    
    MainEntry --> CoreSingletons
    CoreSingletons --> ServerComponents
    CoreSingletons --> ProcessingComponents
    
    TCPClient -.->|"TCP Communication"| TCPServer
    HTTPServer --> WebApp
    SocketServer --> WebApp
    HTTPServer --> HTTPClient
    
    Brain --> LLMManager
    Brain --> STT
    Brain --> TTS
    STT --> TCPClient
    TTS --> TCPClient
    
    style MainProcess fill:#f9f9f9,stroke:#333
    style PythonProcess fill:#fff3e0,stroke:#e65100
    style ExternalClients fill:#e8f5e8,stroke:#2e7d32
```

**Sources:** [server/src/index.ts:1-212](), [server/src/core/index.ts:1-88](), [server/src/constants.ts:1-350]()

## Initialization Sequence

The system follows a specific startup sequence to ensure proper component initialization and inter-process communication.

```mermaid
sequenceDiagram
    participant Main as "index.ts"
    participant PythonTCP as "Python TCP Server"
    participant TCPClient as "PYTHON_TCP_CLIENT"
    participant LLM as "LLM_PROVIDER/LLM_MANAGER"
    participant HTTP as "HTTP_SERVER"
    participant Socket as "SOCKET_SERVER"
    participant Telemetry as "Telemetry/Updater"
    
    Main->>Main: "Kill existing Leon processes"
    Main->>PythonTCP: "spawn(PYTHON_TCP_SERVER_BIN_PATH)"
    
    Main->>TCPClient: "connect()"
    TCPClient-->>PythonTCP: "Establish TCP connection"
    
    Main->>LLM: "LLM_PROVIDER.init()"
    Main->>LLM: "LLM_MANAGER.loadLLM()"
    
    Main->>HTTP: "HTTP_SERVER.init()"
    HTTP-->>HTTP: "Start Fastify server on HOST:PORT"
    
    Main->>Socket: "SOCKET_SERVER.init()"
    Socket-->>Socket: "Initialize Socket.io server"
    
    alt Production Environment
        Main->>Telemetry: "Updater.checkForUpdates()"
        Main->>Telemetry: "Telemetry.start()"
    end
    
    Main->>Main: "Setup process exit handlers"
```

The initialization process handles process cleanup, inter-process communication setup, and service orchestration. The system uses environment variables from the `.env` file and constants defined in `constants.ts` to configure each component.

**Sources:** [server/src/index.ts:31-212](), [server/src/constants.ts:25-228]()

## Core Singletons

Leon uses a singleton pattern for major system components, exported from the core module. These singletons provide centralized access to key services throughout the application.

| Singleton | Class | Purpose |
|-----------|-------|---------|
| `PYTHON_TCP_CLIENT` | `TCPClient` | Communication with Python TCP server |
| `HTTP_SERVER` | `HTTPServer` | REST API and static file serving |
| `SOCKET_SERVER` | `SocketServer` | WebSocket communication with clients |
| `BRAIN` | `Brain` | Main orchestrator for NLU and skill execution |
| `LLM_PROVIDER` | `LLMProvider` | LLM provider abstraction layer |
| `LLM_MANAGER` | `LLMManager` | LLM lifecycle and context management |
| `STT` | `SpeechToText` | Speech-to-text processing |
| `TTS` | `TextToSpeech` | Text-to-speech synthesis |
| `NLU` | `NaturalLanguageUnderstanding` | Intent recognition and entity extraction |
| `MODEL_LOADER` | `ModelLoader` | NLP model loading and management |

```mermaid
graph LR
    subgraph CoreModule["server/src/core/index.ts"]
        subgraph Communication["Communication Layer"]
            PYTHON_TCP_CLIENT["PYTHON_TCP_CLIENT<br/>TCPClient"]
            HTTP_SERVER["HTTP_SERVER<br/>HTTPServer"]
            SOCKET_SERVER["SOCKET_SERVER<br/>SocketServer"]
        end
        
        subgraph Processing["Processing Layer"]
            BRAIN["BRAIN<br/>Brain"]
            LLM_PROVIDER["LLM_PROVIDER<br/>LLMProvider"]
            LLM_MANAGER["LLM_MANAGER<br/>LLMManager"]
        end
        
        subgraph Speech["Speech Processing"]
            STT["STT<br/>SpeechToText"]
            TTS["TTS<br/>TextToSpeech"]
            ASR["ASR<br/>AutomaticSpeechRecognition"]
        end
        
        subgraph NLP["NLP Components"]
            NLU["NLU<br/>NaturalLanguageUnderstanding"]
            NER["NER<br/>NamedEntityRecognition"]
            MODEL_LOADER["MODEL_LOADER<br/>ModelLoader"]
        end
        
        subgraph Utilities["Utility Services"]
            EVENT_EMITTER["EVENT_EMITTER<br/>EventEmitter"]
            CONVERSATION_LOGGER["CONVERSATION_LOGGER<br/>ConversationLogger"]
            PERSONA["PERSONA<br/>Persona"]
        end
    end
    
    Communication --> Processing
    Processing --> Speech
    Processing --> NLP
    Speech --> Utilities
    NLP --> Utilities
```

**Sources:** [server/src/core/index.ts:40-88](), [server/src/core/tcp-client.ts:22-155]()

## Environment Configuration

The system relies heavily on environment variables for configuration, managed through the `constants.ts` file and `.env` configuration.

### Key Configuration Categories

```mermaid
graph TB
    subgraph EnvConfig["Environment Configuration"]
        subgraph Runtime["Runtime Environment"]
            NODE_ENV["LEON_NODE_ENV<br/>production|development|testing"]
            HOST_PORT["LEON_HOST / LEON_PORT<br/>Server binding"]
            LANG["LEON_LANG<br/>Language configuration"]
        end
        
        subgraph Features["Feature Toggles"]
            LLM_CONFIG["LEON_LLM<br/>LEON_LLM_PROVIDER"]
            STT_CONFIG["LEON_STT<br/>LEON_STT_PROVIDER"]
            TTS_CONFIG["LEON_TTS<br/>LEON_TTS_PROVIDER"]
            TELEMETRY["LEON_TELEMETRY"]
        end
        
        subgraph TCPServer["Python TCP Server"]
            TCP_HOST["LEON_PY_TCP_SERVER_HOST"]
            TCP_PORT["LEON_PY_TCP_SERVER_PORT"]
            LD_LIBRARY_PATH["LD_LIBRARY_PATH<br/>CUDA libraries"]
        end
        
        subgraph Paths["File System Paths"]
            SKILLS_PATH["skills/<br/>Skill domains"]
            MODELS_PATH["core/data/models/<br/>NLP and LLM models"]
            BIN_PATH["bin/<br/>Binary executables"]
            TMP_PATH["server/src/tmp/<br/>Temporary files"]
        end
    end
```

The configuration system supports multiple deployment environments and provider abstractions for extensibility.

**Sources:** [server/src/constants.ts:25-350](), [scripts/setup/setup.js:1-53]()

## Process Management

Leon manages multiple processes and handles graceful shutdown through process signal handling.

### Process Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Starting
    Starting --> ProcessCleanup : Kill existing processes
    ProcessCleanup --> PythonTCPStart : Spawn Python TCP server
    PythonTCPStart --> TCPConnection : Connect TCP client
    TCPConnection --> ServiceInit : Initialize services
    ServiceInit --> Running : All services ready
    
    Running --> Shutdown : Process signal received
    Shutdown --> ProcessKill : Kill Python TCP server
    ProcessKill --> TelemetryStop : Stop telemetry
    TelemetryStop --> [*]
    
    ServiceInit --> Error : Service initialization fails
    Error --> [*]
```

The system handles multiple exit signals (`SIGINT`, `SIGTERM`, `SIGHUP`, etc.) and ensures proper cleanup of child processes.

**Sources:** [server/src/index.ts:35-47](), [server/src/index.ts:191-211]()

## TCP Communication Architecture

Communication between the Node.js server and Python TCP server uses JSON message passing over TCP sockets.

```mermaid
graph LR
    subgraph NodeProcess["Node.js Process"]
        TCPClient["TCPClient<br/>tcp-client.ts"]
        STTService["STT Service"]
        TTSService["TTS Service"]
        BrainService["Brain Service"]
    end
    
    subgraph PythonProcess["Python TCP Server"]
        TCPServer["TCP Server<br/>main.py"]
        ASRProcessor["ASR Processor"]
        TTSProcessor["TTS Processor"]
        NLPProcessor["spaCy NLP"]
        WakeWordDetector["Wake Word Detection"]
    end
    
    TCPClient -.->|"JSON Messages<br/>{topic, data}"| TCPServer
    
    STTService --> TCPClient
    TTSService --> TCPClient
    BrainService --> TCPClient
    
    TCPServer --> ASRProcessor
    TCPServer --> TTSProcessor
    TCPServer --> NLPProcessor
    TCPServer --> WakeWordDetector
```

### Message Protocol

The TCP communication uses a structured message format:

```typescript
interface ChunkData {
  topic: string
  data: Record<string, unknown>
}
```

Topics include `asr-*` for speech recognition, `tts-*` for synthesis, and `spacy-*` for NLP processing.

**Sources:** [server/src/core/tcp-client.ts:16-155](), [server/src/core/stt/stt.ts:70-76]()

## Service Dependencies

The core services have specific initialization dependencies and runtime relationships.

```mermaid
graph TD
    subgraph InitPhase["Initialization Phase"]
        Constants["constants.ts<br/>Environment loading"]
        ProcessCleanup["Process cleanup"]
        PythonTCPServer["Python TCP server spawn"]
    end
    
    subgraph CoreServices["Core Services"]
        TCPClient["PYTHON_TCP_CLIENT.connect()"]
        LLMProvider["LLM_PROVIDER.init()"]
        LLMManager["LLM_MANAGER.loadLLM()"]
        HTTPServer["HTTP_SERVER.init()"]
        SocketServer["SOCKET_SERVER.init()"]
    end
    
    subgraph RuntimeServices["Runtime Services"]
        Brain["BRAIN orchestration"]
        STTService["STT processing"]
        TTSService["TTS processing"]
        SkillExecution["Skill execution"]
    end
    
    Constants --> ProcessCleanup
    ProcessCleanup --> PythonTCPServer
    PythonTCPServer --> TCPClient
    TCPClient --> LLMProvider
    LLMProvider --> LLMManager
    LLMManager --> HTTPServer
    HTTPServer --> SocketServer
    
    SocketServer --> Brain
    Brain --> STTService
    Brain --> TTSService
    Brain --> SkillExecution
```

**Sources:** [server/src/index.ts:80-160](), [server/src/core/index.ts:1-88]()

---

# Page: Brain & NLU Processing

# Brain & NLU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/core/brain/brain.ts](server/src/core/brain/brain.ts)
- [server/src/core/http-server/api/info/get.ts](server/src/core/http-server/api/info/get.ts)
- [server/src/core/http-server/http-server.ts](server/src/core/http-server/http-server.ts)
- [server/src/core/nlp/conversation.ts](server/src/core/nlp/conversation.ts)
- [server/src/core/nlp/nlu/action-loop.ts](server/src/core/nlp/nlu/action-loop.ts)
- [server/src/core/nlp/nlu/ner.ts](server/src/core/nlp/nlu/ner.ts)
- [server/src/core/nlp/nlu/nlu.ts](server/src/core/nlp/nlu/nlu.ts)
- [server/src/core/nlp/nlu/slot-filling.ts](server/src/core/nlp/nlu/slot-filling.ts)
- [server/src/core/nlp/types.ts](server/src/core/nlp/types.ts)
- [server/src/core/socket-server.ts](server/src/core/socket-server.ts)
- [skills/social_communication/mbti/config/en.json](skills/social_communication/mbti/config/en.json)

</details>



This document details the central intelligence processing components of Leon: the Brain and Natural Language Understanding (NLU) system. Together, these components form the cognitive core that interprets user requests, determines appropriate actions, and orchestrates responses.

For information about how Leon integrates with Large Language Models, see [LLM Integration](#2.3).

## Overview

The Brain acts as Leon's central orchestrator, while the NLU system is responsible for understanding and processing natural language inputs. Together they form the processing pathway from user utterances to skill execution and response generation.

```mermaid
graph TD
    subgraph "NLU Processing Pipeline"
        utterance["User Utterance"] --> nluProcess["NLU.process()"]
        nluProcess --> mergeSpacy["NER.mergeSpacyEntities()"]
        mergeSpacy --> matchAction["NLU.matchAction()"]
        matchAction --> extractEntities["NER.extractEntities()"]
        extractEntities --> setNLUResult["NLU.setNLUResult()"]
    end

    subgraph "Brain Orchestration"
        setNLUResult --> brainExecute["Brain.execute()"]
        brainExecute --> executeLogicAction["executeLogicActionSkill()"]
        brainExecute --> executeDialogAction["Dialog Action Processing"]
        executeLogicAction --> handleSkillOutput["handleLogicActionSkillProcessOutput()"]
        executeDialogAction --> brainTalk["Brain.talk()"]
        handleSkillOutput --> brainTalk
    end

    subgraph "Response Delivery"
        brainTalk --> answerQueue["AnswerQueue.push()"]
        answerQueue --> processQueue["processAnswerQueue()"]
        processQueue --> socketEmit["SOCKET_SERVER.socket.emit('answer')"]
        processQueue --> ttsAdd["TTS.add()"]
    end
```

Sources: [server/src/core/brain/brain.ts:52-855](), [server/src/core/nlp/nlu/nlu.ts:61-574]()

## Brain Component

The Brain is implemented as a singleton class that serves as the central coordinator of Leon's cognitive functions. It manages skill execution, response generation, and communication with other system components.

### Core Responsibilities

1. **Skill Execution**: Executes the appropriate skill identified by the NLU
2. **Response Management**: Coordinates response generation and delivery  
3. **Language Management**: Handles language switching and multilingual capabilities
4. **Dialog Flow**: Controls conversation flow and context
5. **TTS Coordination**: Manages text-to-speech functionality when enabled

```mermaid
classDiagram
    class Brain {
        -static instance: Brain
        -_lang: ShortLanguageCode
        -_isTalkingWithVoice: boolean
        -answerQueue: AnswerQueue~SkillAnswerConfigSchema~
        -broca: GlobalAnswersSchema
        -skillProcess: ChildProcessWithoutNullStreams
        -domainFriendlyName: string
        -skillFriendlyName: string
        +skillOutput: string
        +isMuted: boolean
        +execute(nluResult: NLUResult): Promise~BrainProcessResult~
        +talk(answer: SkillAnswerConfigSchema, end: boolean): Promise~void~
        +wernicke(type: string, key: string, obj: Record): string
        +setIsTalkingWithVoice(isTalkingWithVoice: boolean, options: IsTalkingWithVoiceOptions): void
        -executeLogicActionSkill(nluResult, skillBridge, utteranceID, intentObjectPath): Promise~void~
        -handleLogicActionSkillProcessOutput(data: Buffer): Promise~Error~
        -handleLogicActionSkillProcessError(data: Buffer, intentObjectPath: string): Error
        -createIntentObject(nluResult, utteranceID, slots): IntentObject
        -processAnswerQueue(end: boolean): Promise~void~
        -shouldAskToRepeat(nluResult: NLUResult): boolean
        -handleAskToRepeat(nluResult: NLUResult): void
        -speakSkillError(): void
    }
```

Sources: [server/src/core/brain/brain.ts:52-855]()

### Response Generation Pipeline

The Brain manages a sophisticated response generation pipeline through the `AnswerQueue` class. This ensures responses are properly sequenced and delivered with natural timing.

```mermaid
sequenceDiagram
    participant skillProcess as "Child Process (Skill)"
    participant Brain as "Brain"
    participant answerQueue as "AnswerQueue"
    participant SOCKET_SERVER as "SOCKET_SERVER"
    participant LLM_MANAGER as "LLM_MANAGER"
    participant TTS as "TTS"
    participant ParaphraseLLMDuty as "ParaphraseLLMDuty"
    
    skillProcess->>Brain: "handleLogicActionSkillProcessOutput(data)"
    Brain->>Brain: "talk(answer, end)"
    Brain->>answerQueue: "push(answer)"
    Brain->>Brain: "processAnswerQueue(end)"
    
    loop "For each answer in queue"
        Brain->>SOCKET_SERVER: "socket.emit('is-typing', true)"
        Brain->>answerQueue: "pop()"
        
        alt "LLM NLG enabled && !isLLMNLGDisabled && !hasLoopConfig"
            Brain->>ParaphraseLLMDuty: "new ParaphraseLLMDuty({input})"
            Brain->>ParaphraseLLMDuty: "init()"
            Brain->>ParaphraseLLMDuty: "execute({shouldEmitOnToken})"
            ParaphraseLLMDuty->>Brain: "paraphraseResult.output"
        end
        
        alt "HAS_TTS"
            Brain->>TTS: "add(speech, end)"
        end
        
        Brain->>SOCKET_SERVER: "socket.emit('answer', textAnswer)"
        Brain->>SOCKET_SERVER: "socket.emit('is-typing', false)"
    end
```

Sources: [server/src/core/brain/brain.ts:167-304](), [server/src/core/brain/brain.ts:329-355](), [server/src/core/brain/brain.ts:445-491]()

### Executing Skills

The Brain executes skills through either the logical or dialog approach:

1. **Logic Action**: Scripts executed through a bridge (Node.js or Python)
2. **Dialog Action**: Simple predefined responses with optional entity substitution

```mermaid
graph TD
    Brain --> shouldExecute{"Should Ask To Repeat?"}
    shouldExecute -->|Yes| askToRepeat["Handle Ask To Repeat"]
    shouldExecute -->|No| checkActionType{"Action Type?"}
    
    checkActionType -->|Logic| logicSkill["Execute Logic Action Skill"]
    checkActionType -->|Dialog| dialogSkill["Execute Dialog Action Skill"]
    
    logicSkill --> createIntentObj["Create Intent Object"]
    createIntentObj --> spawnProcess["Spawn Child Process"]
    spawnProcess --> handleOutput["Handle Process Output"]
    
    dialogSkill --> findAnswer["Find Matching Answer"]
    findAnswer --> substituteEntities["Substitute Entities"]
    substituteEntities --> deliverResponse["Deliver Response"]
```

Sources: [server/src/core/brain/brain.ts:576-598](), [server/src/core/brain/brain.ts:598-847]()

## NLU System

The Natural Language Understanding (NLU) system interprets user inputs to determine the user's intent and extract relevant information. It serves as the bridge between natural language and Leon's internal representation of commands.

### Core Responsibilities

1. **Utterance Processing**: Analyzing and processing user inputs
2. **Intent Classification**: Determining what the user wants to accomplish
3. **Entity Extraction**: Identifying relevant entities in the input
4. **Context Management**: Maintaining conversation context

```mermaid
classDiagram
    class NLU {
        -static instance: NLU
        -_nluResult: NLUResult
        +conversation: Conversation
        +nluResult: NLUResult
        +process(utterance: NLPUtterance): Promise~NLUProcessResult~
        +setNLUResult(newNLUResult: NLUResult): Promise~void~
        -matchAction(utterance: NLPUtterance): Promise~MatchActionResult~
        -fallback(fallbacks: Language['fallbacks']): NLUResult
        -shouldBreakActionLoop(utterance: NLPUtterance): boolean
        -switchLanguage(utterance: NLPUtterance, locale: ShortLanguageCode): Promise~void~
    }
    
    class NLUResult {
        +utterance: NLPUtterance
        +newUtterance: NLPUtterance
        +currentEntities: NEREntity[]
        +entities: NEREntity[]
        +currentResolvers: NLUResolver[]
        +resolvers: NLUResolver[]
        +slots: NLUSlots
        +skillConfigPath: string
        +answers: {answer: string}[]
        +sentiment: {vote?: string, score?: number}
        +classification: NLUClassification
        +actionConfig: SkillConfigSchema['actions'][NLPAction]
    }
    
    class NLUClassification {
        +domain: NLPDomain
        +skill: NLPSkill
        +action: NLPAction
        +confidence: number
    }
    
    class MatchActionResult {
        +locale: ShortLanguageCode
        +sentiment: object
        +answers: {answer: string}[]
        +intent: string
        +domain: NLPDomain
        +score: number
    }
    
    NLU -- NLUResult
    NLU -- MatchActionResult
    NLUResult -- NLUClassification
```

Sources: [server/src/core/nlp/nlu/nlu.ts:61-574](), [server/src/core/nlp/types.ts:82-99](), [server/src/core/nlp/nlu/nlu.ts:36-39]()

### NLU Processing Flow

The NLU processing pipeline follows a sophisticated flow to analyze and interpret user utterances:

```mermaid
flowchart TD
    subgraph "NLU Processing"
        start([Start]) --> checkModels{"NLP Models Loaded?"}
        checkModels -->|No| handleError["Return Error"]
        checkModels -->|Yes| checkActionLoop{"Should Break Action Loop?"}
        
        checkActionLoop -->|Yes| cleanContext["Clean Active Context"]
        cleanContext --> sendResponse["Send Action Loop Stopped"]
        
        checkActionLoop -->|No| mergeSpacyEntities["Merge spaCy Entities"]
        
        mergeSpacyEntities --> checkActiveContext{"Has Active Context?"}
        checkActiveContext -->|Yes, In Action Loop| handleActionLoop["ActionLoop.handle()"]
        checkActiveContext -->|Yes, Has Slots| handleSlotFilling["SlotFilling.handle()"]
        checkActiveContext -->|No| matchAction["matchAction()"]
        
        handleActionLoop --> end([End])
        handleSlotFilling --> end
        
        matchAction --> intentFound{"Intent Found?"}
        intentFound -->|No| handleFallback["fallback()"]
        intentFound -->|Yes| extractEntities["NER.extractEntities()"]
        
        handleFallback --> fallbackFound{"Fallback Found?"}
        fallbackFound -->|No| unknownIntent["Send Unknown Intent Response"]
        fallbackFound -->|Yes| extractEntities
        
        extractEntities --> checkSlots{"Needs Slot Filling?"}
        checkSlots -->|Yes| routeSlotFilling["SlotFilling.route()"]
        checkSlots -->|No| executeSkill["BRAIN.execute()"]
        
        routeSlotFilling --> handleNextAction["Handle Next Action"]
        executeSkill --> handleNextAction
        
        handleNextAction --> end
    end
```

Sources: [server/src/core/nlp/nlu/nlu.ts:314-536]()

### Action Recognition

The `NLU.matchAction()` method uses two different approaches for recognizing actions:

1. **LLM Action Recognition**: Uses `ActionRecognitionLLMDuty` for intelligent action determination
2. **Classical NLP**: Uses `MODEL_LOADER.mainNLPContainer.process()` for statistical matching

```mermaid
graph TD
    matchAction["matchAction()"] --> checkLLMEnabled{"LLM_MANAGER.isLLMActionRecognitionEnabled?"}
    
    checkLLMEnabled -->|true| llmBranch["LLM Action Recognition"]
    checkLLMEnabled -->|false| classicBranch["Classic NLP Processing"]
    
    llmBranch --> createActionRecognitionDuty["new ActionRecognitionLLMDuty(dutyParams)"]
    createActionRecognitionDuty --> initDuty["actionRecognitionDuty.init()"]
    initDuty --> executeDuty["actionRecognitionDuty.execute()"]
    executeDuty --> checkFoundAction{"foundAction exists?"}
    
    checkFoundAction -->|No/Long/ChitChat| setSocialConversation["domain = 'social_communication'<br/>intent = 'conversation.converse'"]
    checkFoundAction -->|Yes| validateActionExists["SkillDomainHelper.actionExists()"]
    validateActionExists -->|false| setSocialConversation
    validateActionExists -->|true| parseFoundAction["Parse foundAction.split('.')<br/>Set domain, intent"]
    
    classicBranch --> processWithNLP["MODEL_LOADER.mainNLPContainer.process()"]
    processWithNLP --> checkActiveContext{"conversation.hasActiveContext()?"}
    checkActiveContext -->|true| checkClassifications["Iterate classifications<br/>Check context match"]
    checkActiveContext -->|false| useTopResult["Use top scoring result"]
    
    parseFoundAction --> returnMatchResult["Return MatchActionResult"]
    setSocialConversation --> returnMatchResult
    checkClassifications --> returnMatchResult
    useTopResult --> returnMatchResult
```

Sources: [server/src/core/nlp/nlu/nlu.ts:169-306](), [server/src/core/llm-manager/llm-duties/action-recognition-llm-duty.ts:32-34]()

## Named Entity Recognition (NER)

The Named Entity Recognition system extracts and identifies entities from user utterances. It supports both built-in entity types and custom entities configured within skills.

### Entity Types

Leon's NER system supports multiple entity types:

| Category | Types | Description |
|----------|-------|-------------|
| Built-in | number, ip, date, time, currency, etc. | Standard entity types provided by NLP.js |
| Custom | regex | Entities matched by regular expressions |
| Custom | trim | Entities extracted by trimming text between markers |
| Custom | enum | Entities from enumerated lists with synonyms |
| Custom | llm | Entities extracted using LLM capabilities |
| spaCy | location:country, location:city, person, organization | Entities extracted by spaCy NLP |

Sources: [server/src/core/nlp/nlu/ner.ts:25-41](), [server/src/core/nlp/types.ts:106-154]()

### Entity Extraction Process

```mermaid
flowchart TD
    extractEntities["NER.extractEntities()"] --> getSkillConfig["SkillDomainHelper.getSkillConfig()"]
    getSkillConfig --> getActionEntities["actions[action]?.entities"]
    
    getActionEntities --> loopActionEntities["For each actionEntityConfig"]
    loopActionEntities --> checkEntityType{"actionEntityConfig.type?"}
    
    checkEntityType -->|"regex"| injectRegexEntity["injectRegexEntity()<br/>MODEL_LOADER.mainNLPContainer.addNerRegexRule()"]
    checkEntityType -->|"trim"| injectTrimEntity["injectTrimEntity()<br/>MODEL_LOADER.mainNLPContainer[conditionMethod]()"]
    checkEntityType -->|"enum"| injectEnumEntity["injectEnumEntity()<br/>MODEL_LOADER.mainNLPContainer.addNerRuleOptionTexts()"]
    checkEntityType -->|"llm"| checkLLMEnabled{"LLM_MANAGER.isLLMEnabled?"}
    
    checkLLMEnabled -->|true| injectLLMEntity["injectLLMEntity()<br/>new CustomNERLLMDuty()"]
    checkLLMEnabled -->|false| warnLLMDisabled["LogHelper.warning()<br/>BRAIN.talk(wernicke('llm_not_enabled'))"]
    
    injectRegexEntity --> processMainNLP["MODEL_LOADER.mainNLPContainer.ner.process()"]
    injectTrimEntity --> processMainNLP
    injectEnumEntity --> processMainNLP
    injectLLMEntity --> processMainNLP
    warnLLMDisabled --> returnEmptyEntities["resolve([])"]
    
    processMainNLP --> normalizeEntities["Normalize entities:<br/>- trim sourceText/utteranceText<br/>- add resolution property<br/>- set entity.type<br/>- map spaCy data"]
    normalizeEntities --> checkEntitiesLength{"entities.length > 0?"}
    
    checkEntitiesLength -->|true| logExtraction["NER.logExtraction(entities)"]
    checkEntitiesLength -->|false| logNoEntities["LogHelper.info('No entity found')"]
    
    logExtraction --> returnEntities["resolve(entities)"]
    logNoEntities --> returnEntities
```

Sources: [server/src/core/nlp/nlu/ner.ts:109-234](), [server/src/core/nlp/nlu/ner.ts:296-412]()

## Conversation Management

The Conversation class maintains the state of ongoing conversations, including context, entities, and slot values.

### Active Context

The active context represents the current state of the conversation, including:

- Domain, skill, and action information
- Entities extracted from the utterance
- Slots being filled
- Action loop status
- Original and new utterances

```mermaid
classDiagram
    class Conversation {
        +id: string
        -previousContexts: ConversationPreviousContext
        -activeContext: ConversationContext
        +hasActiveContext(): boolean
        +setActiveContext(nluContext): Promise~void~
        +setSlots(lang, entities, slots): void
        +getNotFilledSlot(): NLUSlot
        +areSlotsAllFilled(): boolean
        +cleanActiveContext(): void
    }
    
    class ConversationContext {
        +name: string
        +domain: string
        +intent: string
        +currentEntities: NEREntity[]
        +entities: NEREntity[]
        +slots: NLUSlots
        +isInActionLoop: boolean
        +nextAction: string
        +originalUtterance: string
        +newUtterance: string
        +activatedAt: number
        +skillConfigPath: string
        +actionName: string
        +lang: ShortLanguageCode
    }
    
    Conversation -- ConversationContext
```

Sources: [server/src/core/nlp/conversation.ts:13-48](), [server/src/core/nlp/conversation.ts:50-300]()

## Slot Filling System

The Slot Filling system collects required information through interactive dialog with the user. When a skill requires specific information to proceed, the slot filling mechanism manages this conversational flow.

```mermaid
sequenceDiagram
    participant User
    participant NLU
    participant SlotFilling
    participant Brain
    participant Skill
    
    User->>NLU: Initial utterance
    NLU->>SlotFilling: route(intent, utterance)
    
    SlotFilling->>NLU: Set active context with slots
    
    alt Missing required slot
        SlotFilling->>Brain: Request missing information
        Brain->>User: Ask for slot value
        User->>NLU: Provide information
        NLU->>SlotFilling: handle(utterance)
        SlotFilling->>NLU: Update slot values
        
        alt Still missing slots
            SlotFilling->>Brain: Request next missing information
            Brain->>User: Ask for next slot
        else All slots filled
            SlotFilling->>Brain: Execute skill with filled slots
            Brain->>Skill: Execute with complete data
            Skill->>Brain: Return result
            Brain->>User: Provide response
        end
    else All slots already filled
        SlotFilling->>Brain: Execute skill with filled slots
        Brain->>Skill: Execute with complete data
        Skill->>Brain: Return result
        Brain->>User: Provide response
    end
```

Sources: [server/src/core/nlp/nlu/slot-filling.ts:13-47](), [server/src/core/nlp/nlu/slot-filling.ts:159-202]()

## Action Loop System

The Action Loop system handles repeated interactions within the same context, allowing for skills that process multiple inputs sequentially.

### Action Loop Workflow

```mermaid
flowchart TD
    start([User Input]) --> inActionLoop{"Is In Action Loop?"}
    inActionLoop -->|No| normalProcess["Normal NLU Processing"]
    inActionLoop -->|Yes| getExpectedItem["Get Expected Item Type"]
    
    getExpectedItem -->|utterance| markMatching["Mark Utterance as Matching"]
    getExpectedItem -->|entity| checkEntity["Check for Expected Entity"]
    getExpectedItem -->|resolver| processResolver["Process with Resolver NLP"]
    
    checkEntity --> isEntityPresent{"Entity Present?"}
    processResolver --> isResolverFound{"Resolver Found?"}
    
    isEntityPresent -->|No| cleanContext["Clean Context"]
    isResolverFound -->|No| cleanContext
    cleanContext --> reprocess["Reprocess Utterance"]
    
    isEntityPresent -->|Yes| executeSkill["Execute Skill"]
    isResolverFound -->|Yes| resolveResolver["Resolve Resolver"]
    markMatching --> executeSkill
    resolveResolver --> executeSkill
    
    executeSkill --> checkRestart{"Skill Requests Restart?"}
    checkRestart -->|Yes| restartProcess["Restart with Original Utterance"]
    
    checkRestart -->|No| checkNextAction{"Has Next Action?"}
    checkNextAction -->|No| checkStopLoop{"Stop Loop?"}
    checkStopLoop -->|Yes| cleanContextEnd["Clean Context"]
    
    checkNextAction -->|Yes| prepareNextAction["Prepare Next Action"]
    checkStopLoop -->|No| returnResult["Return to Continue Loop"]
```

Sources: [server/src/core/nlp/nlu/action-loop.ts:20-192]()

## Integration with Socket Server

The Brain and NLU integrate with `SOCKET_SERVER` to provide real-time responses to clients. The `SocketServer` class handles utterance events and coordinates with the NLU pipeline.

```mermaid
sequenceDiagram
    participant client as "Web Client"
    participant SOCKET_SERVER as "SOCKET_SERVER"
    participant NLU as "NLU"
    participant BRAIN as "BRAIN"
    participant skillProcess as "Child Process"
    
    client->>SOCKET_SERVER: "socket.on('utterance', {client, value})"
    SOCKET_SERVER->>SOCKET_SERVER: "socket.emit('is-typing', true)"
    SOCKET_SERVER->>BRAIN: "setIsTalkingWithVoice(false, {shouldInterrupt: true})"
    SOCKET_SERVER->>NLU: "process(utterance)"
    
    NLU->>BRAIN: "execute(nluResult)"
    
    alt "Logic Action"
        BRAIN->>skillProcess: "spawn(PYTHON_BRIDGE_BIN_PATH | NODEJS_BRIDGE_BIN_PATH)"
        skillProcess-->>BRAIN: "stdout.on('data')"
        BRAIN->>BRAIN: "handleLogicActionSkillProcessOutput(data)"
    else "Dialog Action"
        BRAIN->>BRAIN: "Process dialog answers"
    end
    
    BRAIN->>SOCKET_SERVER: "socket.emit('answer', textAnswer)"
    
    alt "Has Widget"
        BRAIN->>SOCKET_SERVER: "socket.emit('widget', JSON.stringify(skillAnswer.output.widget))"
    end
    
    alt "Has Suggestions" 
        BRAIN->>SOCKET_SERVER: "socket.emit('suggest', action.suggestions)"
    end
    
    BRAIN->>SOCKET_SERVER: "socket.emit('is-typing', false)"
```

Sources: [server/src/core/socket-server.ts:146-171](), [server/src/core/brain/brain.ts:457-471](), [server/src/core/brain/brain.ts:680-691]()

## Model Loading and NLP Containers

Leon's NLU capabilities depend on trained models loaded through the `MODEL_LOADER` system. The models are managed through different NLP containers:

| Container | Purpose | Usage |
|-----------|---------|-------|
| `mainNLPContainer` | Primary intent classification and entity extraction | `MODEL_LOADER.mainNLPContainer.process()` |
| `globalResolversNLPContainer` | Global resolver processing | Used in action loops for resolver matching |
| `skillsResolversNLPContainer` | Skill-specific resolver processing | Used in action loops for skill resolvers |

### Model Loading Process

```mermaid
flowchart TD
    initModels["MODEL_LOADER.loadNLPModels()"] --> checkHasModels{"MODEL_LOADER.hasNlpModels()?"}
    checkHasModels -->|false| rejectMissingModel["Reject: 'NLP model missing'<br/>LogHelper.error()"]
    checkHasModels -->|true| continueProcessing["Continue NLU Processing"]
    
    continueProcessing --> mergeSpacyEntities["NER.mergeSpacyEntities()"]
    mergeSpacyEntities --> processUtterance["mainNLPContainer.process(utterance)"]
    processUtterance --> extractEntities["NER.extractEntities()"]
    extractEntities --> executeSkill["BRAIN.execute()"]
```

Sources: [server/src/core/socket-server.ts:87-90](), [server/src/core/nlp/nlu/nlu.ts:322-330](), [server/src/core/nlp/nlu/action-loop.ts:73-78]()

## Complex Interaction Example: MBTI Personality Quiz

The MBTI skill demonstrates advanced NLU features including action loops and skill resolvers. The skill configuration shows how the Brain and NLU handle multi-step interactions:

### Skill Configuration Structure

```mermaid
graph TD
    subgraph "MBTI Skill Actions"
        setup["'setup' action<br/>type: 'logic'<br/>next_action: 'quiz'"]
        quiz["'quiz' action<br/>type: 'logic'<br/>loop.expected_item.type: 'skill_resolver'<br/>loop.expected_item.name: 'form'"]
    end
    
    subgraph "Form Resolver Intents"
        resolver["resolvers.form.intents"]
        resolver --> intent1a["'1_a': 'Interact with many'"]
        resolver --> intent1b["'1_b': 'Interact with a few'"]
        resolver --> intent2a["'2_a': 'See how others are useful'"]
        resolver --> moreIntents["... (up to 20_b)"]
    end
    
    subgraph "Processing Flow"
        userStart["User: 'Start MBTI quiz'"] --> nluProcess["NLU.process()"]
        nluProcess --> matchSetup["Match 'setup' action"]
        matchSetup --> brainExecute["BRAIN.execute()"]
        brainExecute --> setActiveContext["Set active context for 'quiz'"]
        setActiveContext --> actionLoop["ActionLoop.handle()"]
        actionLoop --> processResolver["Process with skillsResolversNLPContainer"]
        processResolver --> collectAnswers["Collect quiz responses"]
    end
```

### Action Loop Processing

The quiz uses `ActionLoop.handle()` to process each user response:

1. **Expected Item Check**: Validates the response matches `expected_item.type: 'skill_resolver'`
2. **Resolver Processing**: Uses `MODEL_LOADER.skillsResolversNLPContainer.process()` to match user input
3. **Intent Resolution**: Maps matched intent to resolver value (e.g., `'1_a'` → `"1_a"`)
4. **Context Persistence**: Maintains active context until all questions are answered

Sources: [skills/social_communication/mbti/config/en.json:1-267](), [server/src/core/nlp/nlu/action-loop.ts:72-134]()

## Summary

The Brain and NLU system form the core cognitive functions of Leon:

- **Brain**: Orchestrates skill execution, manages responses, and controls speech
- **NLU**: Processes natural language, identifies intents, and extracts entities
- **NER**: Recognizes named entities in user utterances
- **Slot Filling**: Gathers missing information through interactive dialog
- **Action Loop**: Manages conversational loops for multi-step interactions
- **Conversation Management**: Maintains context and state across interactions

Together, these components enable Leon to understand user requests, execute the appropriate skills, and respond naturally in a conversational manner.

---

# Page: HTTP & Socket Servers

# HTTP & Socket Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/js/chatbot.js](app/src/js/chatbot.js)
- [bridges/nodejs/src/sdk/toolbox.ts](bridges/nodejs/src/sdk/toolbox.ts)
- [core/skills-endpoints.json](core/skills-endpoints.json)
- [server/src/core/brain/brain.ts](server/src/core/brain/brain.ts)
- [server/src/core/http-server/api/fetch-widget/get.ts](server/src/core/http-server/api/fetch-widget/get.ts)
- [server/src/core/http-server/api/info/get.ts](server/src/core/http-server/api/info/get.ts)
- [server/src/core/http-server/http-server.ts](server/src/core/http-server/http-server.ts)
- [server/src/core/nlp/conversation.ts](server/src/core/nlp/conversation.ts)
- [server/src/core/nlp/nlu/action-loop.ts](server/src/core/nlp/nlu/action-loop.ts)
- [server/src/core/nlp/nlu/ner.ts](server/src/core/nlp/nlu/ner.ts)
- [server/src/core/nlp/nlu/nlu.ts](server/src/core/nlp/nlu/nlu.ts)
- [server/src/core/nlp/nlu/slot-filling.ts](server/src/core/nlp/nlu/slot-filling.ts)
- [server/src/core/nlp/types.ts](server/src/core/nlp/types.ts)
- [server/src/core/socket-server.ts](server/src/core/socket-server.ts)
- [skills/social_communication/mbti/config/en.json](skills/social_communication/mbti/config/en.json)
- [skills/utilities/timer/config/en.json](skills/utilities/timer/config/en.json)
- [skills/utilities/timer/src/actions/check_timer.ts](skills/utilities/timer/src/actions/check_timer.ts)
- [skills/utilities/timer/src/actions/set_timer.ts](skills/utilities/timer/src/actions/set_timer.ts)
- [skills/utilities/timer/src/lib/memory.ts](skills/utilities/timer/src/lib/memory.ts)
- [skills/utilities/timer/src/widgets/timer-widget.ts](skills/utilities/timer/src/widgets/timer-widget.ts)

</details>



This document covers Leon's HTTP and Socket server implementations, which handle client-server communication through both REST API endpoints and real-time WebSocket connections. The HTTP server manages stateless operations like skill execution and widget fetching, while the Socket server enables real-time bidirectional communication for conversational interactions and live updates.

For information about the Brain orchestrator that processes requests from these servers, see [Brain & NLU Processing](#2.1). For details about the client application that connects to these servers, see [Client Application](#5).

## Server Architecture Overview

Leon implements a dual-server architecture with an HTTP server for REST operations and a Socket server for real-time communication. Both servers work together to provide a complete conversational AI experience.

```mermaid
graph TB
    subgraph "Client Layer"
        WebApp["Web Application<br/>React Frontend"]
        RestClient["REST Client<br/>External Applications"]
    end
    
    subgraph "Server Layer"
        HTTPServer["HTTPServer<br/>Fastify Instance"]
        SocketServer["SocketServer<br/>Socket.IO Instance"]
        HTTPSvr["httpServer<br/>Node.js HTTP Server"]
    end
    
    subgraph "API Layer"
        InfoAPI["infoPlugin<br/>/api/v1/info"]
        RunActionAPI["runActionPlugin<br/>/api/v1/run-action"]
        FetchWidgetAPI["fetchWidgetPlugin<br/>/api/v1/fetch-widget"]
        UtteranceAPI["utterancePlugin<br/>/api/v1/utterance"]
        LLMInferenceAPI["llmInferencePlugin<br/>/api/v1/llm-inference"]
        SkillsAPI["Skill Endpoints<br/>Auto-generated Routes"]
    end
    
    subgraph "Core Services"
        Brain["BRAIN<br/>Request Processor"]
        NLU["NLU<br/>Language Understanding"]
        SocketEmitter["Socket Event Emitter"]
    end
    
    WebApp --> SocketServer
    RestClient --> HTTPServer
    
    HTTPServer --> HTTPSvr
    SocketServer --> HTTPSvr
    
    HTTPServer --> InfoAPI
    HTTPServer --> RunActionAPI
    HTTPServer --> FetchWidgetAPI
    HTTPServer --> UtteranceAPI
    HTTPServer --> LLMInferenceAPI
    HTTPServer --> SkillsAPI
    
    InfoAPI --> Brain
    RunActionAPI --> Brain
    FetchWidgetAPI --> Brain
    UtteranceAPI --> NLU
    
    SocketServer --> Brain
    SocketServer --> NLU
    Brain --> SocketEmitter
```

Sources: [server/src/core/http-server/http-server.ts:1-141](), [server/src/core/socket-server.ts:1-235]()

## HTTP Server Implementation

The `HTTPServer` class uses Fastify as the web framework and provides both static file serving and REST API endpoints.

### Core Configuration

The HTTP server initializes with essential middleware and configuration:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `corsMidd` | Handle CORS headers | [server/src/core/http-server/plugins/cors.ts]() |
| `otherMidd` | General middleware setup | [server/src/core/http-server/plugins/other.ts]() |
| `keyMidd` | API key validation | [server/src/core/http-server/plugins/key.ts]() |
| `fastifyStatic` | Serve web application files | [server/src/core/http-server/http-server.ts:93-99]() |

### API Endpoints

The HTTP server registers several plugin-based API endpoints:

```mermaid
graph LR
    HTTPServer["HTTPServer.bootstrap()"] --> RunAction["runActionPlugin<br/>/api/v1/run-action"]
    HTTPServer --> FetchWidget["fetchWidgetPlugin<br/>/api/v1/fetch-widget"]
    HTTPServer --> Info["infoPlugin<br/>/api/v1/info"]
    HTTPServer --> LLMInference["llmInferencePlugin<br/>/api/v1/llm-inference"]
    
    subgraph "HAS_OVER_HTTP Conditional"
        HTTPServer --> Utterance["utterancePlugin<br/>/api/v1/utterance"]
        HTTPServer --> SkillRoutes["Skill Routes<br/>Auto-generated"]
    end
    
    RunAction --> "POST skill execution"
    FetchWidget --> "GET widget data"
    Info --> "GET system info"
    LLMInference --> "POST LLM queries"
    Utterance --> "POST text processing"
    SkillRoutes --> "Dynamic skill endpoints"
```

Sources: [server/src/core/http-server/http-server.ts:101-117]()

### Skill Endpoints Generation

Leon automatically generates HTTP endpoints for skill actions based on the skills configuration:

```mermaid
graph TB
    SkillConfig["Skill Configuration<br/>skills/*/config/*.json"] --> Generator["Endpoint Generator"]
    Generator --> SkillsEndpoints["skills-endpoints.json<br/>Generated Endpoints"]
    
    subgraph "Generated Endpoint Structure"
        Method["HTTP Method<br/>GET|POST"]
        Route["Route Pattern<br/>/api/action/{domain}/{skill}/{action}"]
        Params["Parameters<br/>Entity extractions"]
        EntitiesType["Entity Processing<br/>trim|builtIn"]
    end
    
    SkillsEndpoints --> Method
    SkillsEndpoints --> Route
    SkillsEndpoints --> Params
    SkillsEndpoints --> EntitiesType
    
    Route --> HTTPRouter["HTTP Router<br/>Fastify Routes"]
```

Sources: [core/skills-endpoints.json:1-295]()

## Socket Server Implementation

The `SocketServer` class manages real-time WebSocket communication using Socket.IO for bidirectional client-server interaction.

### Connection Lifecycle

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Socket as "SocketServer"
    participant Brain as "BRAIN"
    participant NLU as "NLU"
    participant TTS as "TTS"
    
    Client->>Socket: connect()
    Socket->>Socket: connection event
    Client->>Socket: init(clientType)
    Socket->>Client: init-client-core-server-handshake
    
    alt Python TCP Connected
        Socket->>Client: ready
        Socket->>Client: init-tcp-server-boot
    else Wait for TCP
        Socket->>Socket: wait for PYTHON_TCP_CLIENT.connected
        Socket->>Client: ready
    end
    
    opt LLM Enabled
        Socket->>Client: init-llm
    end
    
    opt LLM Warmup Required
        Socket->>Socket: check LLM_MANAGER.areLLMDutiesWarmedUp
        Socket->>Client: warmup-llm-duties
    end
```

Sources: [server/src/core/socket-server.ts:92-135]()

### Event Handling

The Socket server processes multiple event types for different interaction modes:

| Event | Direction | Purpose | Handler |
|-------|-----------|---------|---------|
| `utterance` | Client → Server | Process text input | [server/src/core/socket-server.ts:146-171]() |
| `recognize` | Client → Server | Process audio data | [server/src/core/socket-server.ts:179-187]() |
| `widget-event` | Client → Server | Handle widget interactions | [server/src/core/socket-server.ts:190-225]() |
| `hotword-detected` | Client → Server | Wake word activation | [server/src/core/socket-server.ts:138-143]() |
| `asr-start-record` | Client → Server | Start voice recording | [server/src/core/socket-server.ts:174-176]() |
| `answer` | Server → Client | Send response text | [server/src/core/brain/brain.ts:272]() |
| `widget` | Server → Client | Send widget data | [server/src/core/brain/brain.ts:459-461]() |
| `is-typing` | Server → Client | Typing indicator | [server/src/core/brain/brain.ts:184]() |
| `suggest` | Server → Client | Send suggestions | [server/src/core/brain/brain.ts:684-690]() |

### Widget Event Processing

Widget events enable interactive UI components to trigger server actions:

```mermaid
graph TB
    WidgetEvent["widget-event<br/>From Client"] --> EventData["WidgetDataEvent<br/>{ method, data }"]
    
    EventData --> MethodCheck{"method.methodName"}
    
    MethodCheck -->|"send_utterance"| SendUtterance["BRAIN.talk()<br/>or emit widget-send-utterance"]
    MethodCheck -->|"run_skill_action"| RunAction["HTTP POST to<br/>/api/v1/run-action"]
    
    SendUtterance --> FromCheck{"method.methodParams.from"}
    FromCheck -->|"leon"| BrainTalk["BRAIN.talk(utterance)"]
    FromCheck -->|"user"| EmitUtterance["socket.emit('widget-send-utterance')"]
    
    RunAction --> SkillExecution["Execute Skill Action<br/>via HTTP API"]
```

Sources: [server/src/core/socket-server.ts:190-225]()

## Communication Flow Patterns

Leon implements different communication patterns depending on the interaction type and client requirements.

### Real-time Conversation Flow

```mermaid
sequenceDiagram
    participant Client as "Chatbot Client"
    participant Socket as "SocketServer"
    participant Brain as "BRAIN"
    participant NLU as "NLU"
    participant Skill as "Skill Bridge"
    
    Client->>Socket: utterance event
    Socket->>Socket: emit('is-typing', true)
    Socket->>Brain: setIsTalkingWithVoice(false)
    Socket->>NLU: process(utterance)
    
    NLU->>NLU: Extract entities
    NLU->>NLU: Classify intent
    NLU->>Brain: execute(nluResult)
    
    Brain->>Skill: spawn skill process
    Skill-->>Brain: skill output
    Brain->>Brain: talk(answer)
    Brain->>Socket: emit('answer', text)
    Brain->>Socket: emit('widget', widgetData)
    Brain->>Socket: emit('is-typing', false)
    
    Socket-->>Client: answer event
    Socket-->>Client: widget event
```

Sources: [server/src/core/socket-server.ts:146-171](), [server/src/core/brain/brain.ts:582-854]()

### HTTP Skill Execution Flow

```mermaid
sequenceDiagram
    participant Client as "External Client"
    participant HTTP as "HTTPServer"
    participant Brain as "BRAIN"
    participant Skill as "Skill Action"
    
    Client->>HTTP: POST /api/v1/run-action
    HTTP->>HTTP: Parse skill_action & params
    HTTP->>Brain: isMuted = true
    HTTP->>Brain: execute(nluResult)
    
    Brain->>Skill: Execute skill with params
    Skill-->>Brain: Return result
    Brain-->>HTTP: Skill output
    HTTP-->>Client: JSON response
```

Sources: [server/src/core/http-server/api/run-action/]()

### Widget Fetching Flow

Widget fetching allows client applications to retrieve persistent widget states:

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant HTTP as "HTTPServer"
    participant Brain as "BRAIN"
    participant Skill as "Widget Skill"
    
    Client->>HTTP: GET /api/v1/fetch-widget?skill_action=domain:skill:action&widget_id=xyz
    HTTP->>HTTP: Parse query parameters
    HTTP->>Brain: isMuted = true
    HTTP->>Brain: execute() with widgetid entity
    
    Brain->>Skill: Execute action with widget ID
    Skill-->>Brain: Return widget component tree
    Brain-->>HTTP: skillOutput with widget
    HTTP->>HTTP: Parse JSON output
    HTTP-->>Client: Widget component tree
```

Sources: [server/src/core/http-server/api/fetch-widget/get.ts:1-126](), [app/src/js/chatbot.js:131-160]()

## Integration with Core Systems

The HTTP and Socket servers integrate closely with Leon's core processing systems.

### Brain Integration

Both servers utilize the `BRAIN` singleton for request processing:

```mermaid
graph TB
    subgraph "Server Layer"
        HTTPEndpoints["HTTP Endpoints"]
        SocketEvents["Socket Events"]
    end
    
    subgraph "Brain Interface"
        BrainExecute["BRAIN.execute()<br/>Process NLU Result"]
        BrainTalk["BRAIN.talk()<br/>Queue Response"]
        BrainMuted["BRAIN.isMuted<br/>Control Output"]
    end
    
    subgraph "Response Channels"
        HTTPResponse["HTTP JSON Response"]
        SocketEmission["Socket Event Emission"]
        AnswerQueue["Answer Queue<br/>Processing"]
    end
    
    HTTPEndpoints --> BrainExecute
    HTTPEndpoints --> BrainMuted
    SocketEvents --> BrainExecute
    SocketEvents --> BrainTalk
    
    BrainExecute --> HTTPResponse
    BrainTalk --> AnswerQueue
    AnswerQueue --> SocketEmission
```

Sources: [server/src/core/brain/brain.ts:329-355](), [server/src/core/brain/brain.ts:167-304]()

### NLU Processing Integration

Socket events trigger NLU processing for natural language understanding:

```mermaid
graph LR
    SocketUtterance["socket.on('utterance')"] --> NLUProcess["NLU.process(utterance)"]
    NLUProcess --> BrainExecute["BRAIN.execute(nluResult)"]
    
    BrainExecute --> SkillExecution["Skill Execution"]
    BrainExecute --> AnswerGeneration["Answer Generation"]
    
    AnswerGeneration --> SocketEmit["socket.emit('answer')"]
    SkillExecution --> WidgetEmit["socket.emit('widget')"]
```

Sources: [server/src/core/socket-server.ts:160](), [server/src/core/nlp/nlu/nlu.ts:314-537]()

## Error Handling and Reliability

Both servers implement comprehensive error handling and reliability measures:

### HTTP Server Error Handling

| Error Type | Response Code | Handling Strategy |
|------------|---------------|-------------------|
| Missing Parameters | 400 | Validation in route handlers |
| Invalid Skill Action | 400 | Format validation |
| Skill Execution Error | 500 | Try-catch with error response |
| Widget Fetch Error | 500 | Graceful fallback |

### Socket Server Error Handling

The Socket server handles errors through event-based error propagation and client notification:

```mermaid
graph TB
    SocketError["Socket Processing Error"] --> ErrorCheck{"Error Type"}
    
    ErrorCheck -->|"NLU Error"| NLUFallback["Fallback Response<br/>wernicke('random_errors')"]
    ErrorCheck -->|"Brain Error"| BrainFallback["Error Logging<br/>+ is-typing: false"]
    ErrorCheck -->|"Skill Error"| SkillFallback["Skill Error Speech<br/>+ Process Cleanup"]
    
    NLUFallback --> ClientNotification["Client Error Notification"]
    BrainFallback --> ClientNotification
    SkillFallback --> ClientNotification
```

Sources: [server/src/core/socket-server.ts:168-170](), [server/src/core/brain/brain.ts:497-506]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/conversation-logger.ts](server/src/conversation-logger.ts)
- [server/src/core/http-server/api/llm-inference/post.ts](server/src/core/http-server/api/llm-inference/post.ts)
- [server/src/core/llm-manager/llm-duties/action-recognition-llm-duty.ts](server/src/core/llm-manager/llm-duties/action-recognition-llm-duty.ts)
- [server/src/core/llm-manager/llm-duties/conversation-llm-duty.ts](server/src/core/llm-manager/llm-duties/conversation-llm-duty.ts)
- [server/src/core/llm-manager/llm-duties/custom-ner-llm-duty.ts](server/src/core/llm-manager/llm-duties/custom-ner-llm-duty.ts)
- [server/src/core/llm-manager/llm-duties/paraphrase-llm-duty.ts](server/src/core/llm-manager/llm-duties/paraphrase-llm-duty.ts)
- [server/src/core/llm-manager/llm-duty.ts](server/src/core/llm-manager/llm-duty.ts)
- [server/src/core/llm-manager/llm-manager.ts](server/src/core/llm-manager/llm-manager.ts)
- [server/src/core/llm-manager/types.ts](server/src/core/llm-manager/types.ts)
- [server/src/core/llm-manager/warm-up-llm-duties.ts](server/src/core/llm-manager/warm-up-llm-duties.ts)

</details>



This document explains how Leon integrates with Large Language Models (LLMs) to provide advanced natural language processing capabilities. The LLM integration enables Leon to perform tasks such as intent recognition, named entity extraction, conversation management, and text paraphrasing.

## Architecture Overview

The LLM system in Leon follows a modular design that allows it to work with both local and remote LLM providers while maintaining a consistent interface for different language processing tasks.

### LLM Integration Architecture

```mermaid
graph TD
    subgraph "Core Classes"
        Brain["Brain"]
        LLMManager["LLMManager"]
        LLMProvider["LLM_PROVIDER"]
        Persona["PERSONA"]
    end
    
    subgraph "Provider Implementations"
        LocalProvider["LocalLLMProvider\n(node-llama-cpp)"]
        GroqProvider["GroqLLMProvider"]
    end
    
    subgraph "LLM Duty Classes"
        ActionRecognitionDuty["ActionRecognitionLLMDuty"]
        CustomNERDuty["CustomNERLLMDuty"]
        ParaphraseDuty["ParaphraseLLMDuty"]
        ConversationDuty["ConversationLLMDuty"]
        CustomDuty["CustomLLMDuty"]
    end
    
    subgraph "HTTP API"
        LLMInferenceAPI["POST /api/v1/llm-inference"]
    end
    
    Brain --> LLMManager
    LLMManager --> LLMProvider
    LLMProvider --> LocalProvider
    LLMProvider --> GroqProvider
    
    LLMManager --> ActionRecognitionDuty
    LLMManager --> CustomNERDuty
    LLMManager --> ParaphraseDuty
    LLMManager --> ConversationDuty
    
    Persona --> ActionRecognitionDuty
    Persona --> ParaphraseDuty
    Persona --> ConversationDuty
    
    LLMInferenceAPI --> ActionRecognitionDuty
    LLMInferenceAPI --> CustomNERDuty
    LLMInferenceAPI --> ParaphraseDuty
    LLMInferenceAPI --> ConversationDuty
    LLMInferenceAPI --> CustomDuty
```

Sources:
- [server/src/core/llm-manager/llm-manager.ts:59-380]()
- [server/src/core/llm-manager/llm-duties/action-recognition-llm-duty.ts:23-169]()
- [server/src/core/llm-manager/llm-duties/custom-ner-llm-duty.ts:21-121]()
- [server/src/core/llm-manager/llm-duties/paraphrase-llm-duty.ts:26-172]()
- [server/src/core/llm-manager/llm-duties/conversation-llm-duty.ts:29-214]()
- [server/src/core/http-server/api/llm-inference/post.ts:29-107]()

## LLM Manager

The `LLMManager` class is the central component responsible for initializing, loading, and managing LLM operations. It determines whether to use local or remote LLM providers based on hardware capabilities and configuration settings.

### LLMManager Class Implementation

The `LLMManager` follows a singleton pattern and manages the lifecycle of LLM operations:

```mermaid
sequenceDiagram
    participant Brain
    participant LLMManager
    participant SystemHelper
    participant nodeLibrary["node-llama-cpp"]
    participant warmUpLlmDuties
    
    Brain->>LLMManager: loadLLM()
    
    alt "LLM_PROVIDER === LLMProviders.Local"
        LLMManager->>SystemHelper: getFreeVRAM()
        LLMManager->>SystemHelper: getTotalVRAM()
        SystemHelper-->>LLMManager: VRAM values
        
        alt "Sufficient VRAM Available"
            LLMManager->>nodeLibrary: getLlama()
            LLMManager->>LLMManager: "_llama.loadModel({modelPath: LLM_PATH})"
            LLMManager->>LLMManager: "_model.createContext()"
            LLMManager->>LLMManager: "_isLLMEnabled = true"
        else "Insufficient VRAM"
            LLMManager-->>Brain: "LLM Not Enabled (Hardware Constraint)"
        end
    else "Remote Provider"
        LLMManager->>LLMManager: "_isLLMEnabled = true"
    end
    
    LLMManager->>LLMManager: postCheck()
    LLMManager->>LLMManager: singleLoad()
    
    opt "_shouldWarmUpLLMDuties === true"
        LLMManager->>warmUpLlmDuties: "warmUpLlmDuties(_coreLLMDuties)"
    end
```

### Key LLMManager Properties and Methods

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `_isLLMEnabled` | `boolean` | Whether LLM functionality is enabled |
| `_isLLMNLGEnabled` | `boolean` | Whether Natural Language Generation is enabled |
| `_isLLMActionRecognitionEnabled` | `boolean` | Whether action recognition is enabled |
| `_llama` | `Llama` | The main llama instance from node-llama-cpp |
| `_model` | `LlamaModel` | The loaded LLM model |
| `_context` | `LlamaContext` | The LLM context for core duties |
| `loadLLM()` | `Promise<void>` | Main initialization method |
| `warmUpLLMDuties()` | `Promise<void>` | Warms up LLM duties for better performance |
| `loadHistory()` | `Promise<ChatHistoryItem[]>` | Loads conversation history for sessions |

### Core LLM Duties Context Management

The `LLMManager` creates a shared context for core LLM duties that require less context:

```typescript
const CORE_LLM_DUTIES: LLMDuties[] = [
  LLMDuties.CustomNER,
  LLMDuties.ActionRecognition, 
  LLMDuties.Paraphrase
]
```

The context is created with dynamic sequence allocation based on enabled duties:

```mermaid
graph TD
    LLMManager --> ContextCreation["_model.createContext()"]
    ContextCreation --> SequenceAllocation["sequences: _coreLLMDuties.length"]
    ContextCreation --> ThreadAllocation["threads: LLM_THREADS (6)"]
    ContextCreation --> ContextSize["contextSize: min 2048, max 2048"]
    
    SequenceAllocation --> CustomNERSequence["CustomNERLLMDuty sequence"]
    SequenceAllocation --> ActionRecognitionSequence["ActionRecognitionLLMDuty sequence"] 
    SequenceAllocation --> ParaphraseSequence["ParaphraseLLMDuty sequence"]
```

### Hardware Requirements Check

The `LLMManager` checks hardware capabilities before loading local models:

| Constant | Purpose |
|----------|---------|
| `LLM_MINIMUM_FREE_VRAM` | Minimum free VRAM required to load model |
| `LLM_MINIMUM_TOTAL_VRAM` | Minimum total VRAM required on system |
| `LLM_THREADS` | Number of threads to use (set to 6) |

Sources:
- [server/src/core/llm-manager/llm-manager.ts:59-340]()
- [server/src/core/llm-manager/llm-manager.ts:49-53]()
- [server/src/core/llm-manager/llm-manager.ts:183-214]()
- [server/src/core/llm-manager/llm-manager.ts:258-265]()

## LLM Providers

Leon supports multiple LLM providers through the `LLM_PROVIDER` abstraction that standardizes the interface for different implementations.

### Provider Types and Configuration

| Provider | Enum Value | Environment Variable | Description |
|----------|------------|---------------------|-------------|
| Local | `LLMProviders.Local` | `LLM_PROVIDER=local` | Uses node-llama-cpp to run LLMs locally |
| Groq | `LLMProviders.Groq` | `LLM_PROVIDER=groq` | Connects to Groq's cloud API service |

### Provider Interface and Methods

The LLM providers implement a common interface for `prompt()` calls:

```mermaid
graph TD
    CompletionParams["CompletionParams"] --> dutyType["dutyType: LLMDuties"]
    CompletionParams --> systemPrompt["systemPrompt: string"]
    CompletionParams --> maxTokens["maxTokens?: number"]
    CompletionParams --> temperature["temperature?: number"]
    CompletionParams --> session["session?: LlamaChatSession"]
    CompletionParams --> data["data?: Record<string, unknown>"]
    CompletionParams --> onToken["onToken?: (tokens: Token[]) => void"]
    
    LLMProvider["LLM_PROVIDER.prompt()"] --> CompletionParams
    LLMProvider --> CompletionResult["CompletionResult"]
    
    CompletionResult --> output["output: string | Record<string, unknown>"]
    CompletionResult --> usedInputTokens["usedInputTokens: number"]
    CompletionResult --> usedOutputTokens["usedOutputTokens: number"]
```

### Local Provider Implementation

The Local Provider uses `node-llama-cpp` for on-device inference:

**Key Features:**
- Runs models locally using GPU/CPU
- Supports real-time token streaming via `onToken` callbacks
- Uses `LlamaJsonSchemaGrammar` for structured JSON outputs
- Manages `LlamaChatSession` instances for conversation context
- Requires model files downloaded to `LLM_PATH`

**Token Streaming Implementation:**
```typescript
onToken: (chunk) => {
  const detokenizedChunk = LLM_PROVIDER.cleanUpResult(
    LLM_MANAGER.model.detokenize(chunk)
  )
  SOCKET_SERVER.socket?.emit('llm-token', {
    token: detokenizedChunk,
    generationId
  })
}
```

### Remote Provider (Groq) Implementation

The Groq Provider connects to Groq's cloud API:

**Key Features:**
- No local hardware requirements
- Requires `LEON_LLM_PROVIDER_API_KEY` environment variable
- Handles conversation history through `MessageLog[]` arrays
- Supports various Groq-hosted models
- Returns structured JSON when `data` schema is provided

**Environment Configuration:**
- `LLM_PROVIDER=groq`
- `LEON_LLM_PROVIDER_API_KEY=your_api_key`

Sources:
- [server/src/core/llm-manager/types.ts:19-36]()
- [server/src/core/llm-manager/llm-duties/paraphrase-llm-duty.ts:136-155]()
- [server/src/core/llm-manager/llm-duties/conversation-llm-duty.ts:169-192]()

## LLM Duties

LLM Duties are specific tasks that utilize LLMs to perform language-related functions. Each duty is implemented as a class extending the abstract `LLMDuty` base class and follows a singleton pattern.

### LLM Duty Class Hierarchy

```mermaid
classDiagram
    class LLMDuty {
        <<abstract>>
        #name: string
        #systemPrompt: string
        #input: string
        +init(params: LLMDutyInitParams): Promise~void~
        +execute(params: LLMDutyExecuteParams): Promise~LLMDutyResult~
    }
    
    class ActionRecognitionLLMDuty {
        -static instance: ActionRecognitionLLMDuty
        -static session: LlamaChatSession
        -data: {existingContextName: string | null}
        +execute(): Promise~LLMDutyResult~
    }
    
    class CustomNERLLMDuty {
        -static instance: CustomNERLLMDuty
        -static session: LlamaChatSession
        -data: {schema: T}
        +execute(): Promise~LLMDutyResult~
    }
    
    class ParaphraseLLMDuty {
        -static instance: ParaphraseLLMDuty
        -static session: LlamaChatSession
        -static finalSystemPrompt: string
        +execute(params: LLMDutyExecuteParams): Promise~LLMDutyResult~
    }
    
    class ConversationLLMDuty {
        -static instance: ConversationLLMDuty
        -static context: LlamaContext
        -static session: LlamaChatSession
        -static messagesHistoryForNonLocalProvider: MessageLog[]
        +execute(params: LLMDutyExecuteParams): Promise~LLMDutyResult~
    }
    
    LLMDuty <|-- ActionRecognitionLLMDuty
    LLMDuty <|-- CustomNERLLMDuty
    LLMDuty <|-- ParaphraseLLMDuty
    LLMDuty <|-- ConversationLLMDuty
```

### Core LLM Duties Implementation

| Duty Enum | Class | Purpose | Key Methods |
|-----------|-------|---------|-------------|
| `LLMDuties.ActionRecognition` | `ActionRecognitionLLMDuty` | Maps utterances to `{domain}.{skill}.{action}` intents | Uses `LLM_MANAGER.llmActionsClassifierContent` |
| `LLMDuties.CustomNER` | `CustomNERLLMDuty<T>` | Extracts structured data using JSON schemas | Generic class with schema validation |
| `LLMDuties.Paraphrase` | `ParaphraseLLMDuty` | Generates personality-based response variations | Uses `PERSONA.getDutySystemPrompt()` |
| `LLMDuties.Conversation` | `ConversationLLMDuty` | Manages open-ended chat with history | Uses dedicated `LlamaContext` |
| `LLMDuties.Custom` | `CustomLLMDuty` | Generic duty for arbitrary prompts | For skill-specific use cases |

### ActionRecognitionLLMDuty Implementation

The `ActionRecognitionLLMDuty` identifies user intents by matching utterances to trained skill actions:

**Key Features:**
- Loads action classifier content from `LLM_ACTIONS_CLASSIFIER_PATH`
- Returns JSON with `intent_name` key
- Uses conversation history for context (8 recent logs)
- Maps to format: `{domain}.{skill}.{action}` or `"not_found"`

**System Prompt Structure:**
```typescript
this.systemPrompt = `INTENT MATCHING PROMPT:
...
INTENT LIST:
${LLM_MANAGER.llmActionsClassifierContent}
...
RESPONSE GUIDELINES:
* If the utterance matches one of the intents, respond with the corresponding intent...
* If the utterance does not match any of the intents, respond with { "${JSON_KEY_RESPONSE}": "not_found" }...`
```

### CustomNERLLMDuty Implementation

The `CustomNERLLMDuty<T>` extracts structured data based on provided JSON schemas:

**Generic Implementation:**
- Uses TypeScript generics for type-safe schema handling
- Accepts `data.schema` parameter defining expected JSON structure
- Returns extracted entities matching the schema format

**Example Usage:**
```typescript
const customNERDuty = new CustomNERLLMDuty({
  input: "Add apples, 1L of milk, orange juice and tissues to the shopping list",
  data: {
    schema: {
      items: { type: 'array', items: { type: 'string' } },
      list_name: { type: 'string' }
    }
  }
})
```

### ParaphraseLLMDuty Implementation

The `ParaphraseLLMDuty` generates personality-based response variations:

**Key Features:**
- Integrates with `PERSONA` system for mood-based responses  
- Listens to `EVENT_EMITTER` for persona changes (`persona_new-mood-set`, `persona_new-info-set`)
- Uses `PERSONA.getDutySystemPrompt()` to inject personality
- Supports real-time token streaming with `onToken` callbacks

**Temperature Settings:**
- Uses `temperature: 0.8` for creative but consistent paraphrasing
- Emits `llm-token` events to `SOCKET_SERVER` for real-time UI updates

### ConversationLLMDuty Implementation

The `ConversationLLMDuty` manages extended conversations with context preservation:

**Context Management:**
- Creates dedicated `LlamaContext` separate from core duties
- Uses `LOOP_CONVERSATION_LOGGER` for session-based history
- Falls back to `CONVERSATION_LOGGER` for persistent history
- Supports `useLoopHistory` parameter to control history source

**History Loading:**
```typescript
const history = await LLM_MANAGER.loadHistory(
  conversationLogger,
  ConversationLLMDuty.session
)
ConversationLLMDuty.session.setChatHistory(history)
```

**Temperature Settings:**
- Uses `temperature: 1.3` for more creative conversational responses
- Logs both user and assistant messages to conversation history

Sources:
- [server/src/core/llm-manager/llm-duty.ts:54-63]()
- [server/src/core/llm-manager/llm-duties/action-recognition-llm-duty.ts:23-169]()
- [server/src/core/llm-manager/llm-duties/custom-ner-llm-duty.ts:21-121]()
- [server/src/core/llm-manager/llm-duties/paraphrase-llm-duty.ts:26-172]()
- [server/src/core/llm-manager/llm-duties/conversation-llm-duty.ts:29-214]()
- [server/src/core/llm-manager/types.ts:5-17]()

## LLM Warm-Up System

Leon implements an LLM warm-up system to improve initial response times by pre-loading and exercising the LLM duties during startup.

### Warm-Up Process Flow

```mermaid
sequenceDiagram
    participant LLMManager
    participant warmUpLlmDuties
    participant CustomNERDuty
    participant ActionRecognitionDuty
    participant ParaphraseDuty
    
    LLMManager->>LLMManager: "_shouldWarmUpLLMDuties = true"
    LLMManager->>warmUpLlmDuties: "warmUpLlmDuties(_coreLLMDuties)"
    
    warmUpLlmDuties->>CustomNERDuty: "new CustomNERLLMDuty(sampleInput)"
    warmUpLlmDuties->>CustomNERDuty: "init()"
    warmUpLlmDuties->>CustomNERDuty: "execute()"
    
    opt "LLMDuties.ActionRecognition in duties"
        warmUpLlmDuties->>ActionRecognitionDuty: "new ActionRecognitionLLMDuty(sampleInput)"
        warmUpLlmDuties->>ActionRecognitionDuty: "init()"
        warmUpLlmDuties->>ActionRecognitionDuty: "execute()"
    end
    
    opt "LLMDuties.Paraphrase in duties"
        warmUpLlmDuties->>ParaphraseDuty: "new ParaphraseLLMDuty(sampleInput)"
        warmUpLlmDuties->>ParaphraseDuty: "init()"
        warmUpLlmDuty->>ParaphraseDuty: "execute({isWarmingUp: true})"
    end
    
    warmUpLlmDuties-->>LLMManager: "Warm-up complete"
```

### Warm-Up Configuration

The warm-up system activates when:
- `IS_PRODUCTION_ENV === true` OR `HAS_WARM_UP_LLM_DUTIES === true`
- `LLM_PROVIDER === LLMProviders.Local`
- `_isLLMEnabled === true`

### Sample Inputs for Warm-Up

The warm-up uses predefined sample inputs to exercise each duty type:

| Duty | Sample Input | Purpose |
|------|--------------|---------|
| `CustomNERLLMDuty` | `"Add apples, 1L of milk, orange juice and tissues to the shopping list"` | Tests schema-based entity extraction |
| `ActionRecognitionLLMDuty` | `"Hi there"` | Tests intent classification |
| `ParaphraseLLMDuty` | `"We have a wonderful planet."` | Tests personality-based paraphrasing |

Sources:
- [server/src/core/llm-manager/warm-up-llm-duties.ts:7-66]()
- [server/src/core/llm-manager/llm-manager.ts:293-320]()

## HTTP API Integration

Leon exposes an HTTP API endpoint for LLM inference, allowing external systems to utilize the LLM capabilities.

### LLM Inference API Endpoint

The `postLLMInference` handler provides access to all LLM duties:

```mermaid
graph TD
    HTTPRequest["POST /api/v1/llm-inference"] --> Validation["Request Validation"]
    Validation --> LLMEnabledCheck["LLM_MANAGER.isLLMEnabled"]
    LLMEnabledCheck --> DutyTypeCheck["LLM_DUTIES_MAP[params.dutyType]"]
    
    DutyTypeCheck --> ConversationBranch{"dutyType === LLMDuties.Conversation?"}
    
    ConversationBranch -- "Yes" --> ConversationDuty["new ConversationLLMDuty()"]
    ConversationBranch -- "No" --> GenericDuty["new LLM_DUTIES_MAP[dutyType](params)"]
    
    ConversationDuty --> ConversationInit["chitChatLLMDuty.init()"]
    GenericDuty --> GenericInit["duty.init()"]
    
    ConversationInit --> ConversationExecute["chitChatLLMDuty.execute()"]
    GenericInit --> GenericExecute["duty.execute()"]
    
    ConversationExecute --> Response["Success Response"]
    GenericExecute --> Response
```

### API Request Schema

The endpoint expects a `PostLLMInferenceSchema` request body:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `dutyType` | `LLMDuties` | Yes | The type of LLM duty to execute |
| `systemPrompt` | `string` | Yes | System prompt for the LLM |
| `input` | `string` | Yes | The text input to process |
| `data` | `Record<string, unknown>` | Yes | Additional data (schema, options, etc.) |

### LLM Duties Mapping

The API uses `LLM_DUTIES_MAP` to instantiate the appropriate duty class:

```typescript
const LLM_DUTIES_MAP = {
  [LLMDuties.ActionRecognition]: ActionRecognitionLLMDuty,
  [LLMDuties.CustomNER]: CustomNERLLMDuty,
  [LLMDuties.Paraphrase]: ParaphraseLLMDuty,
  [LLMDuties.Conversation]: ConversationLLMDuty,
  [LLMDuties.Custom]: CustomLLMDuty
}
```

### API Response Format

**Success Response:**
```json
{
  "success": true,
  "status": 200,
  "code": "llm_duty_executed",
  "message": "LLM duty executed.",
  "output": "...",
  "usedInputTokens": 42,
  "usedOutputTokens": 18
}
```

**Error Responses:**
- `llm_not_enabled`: When `LLM_MANAGER.isLLMEnabled` is false
- `llm_duty_not_supported`: When `dutyType` is not in `LLM_DUTIES_MAP`
- `llm_duty_execution_error`: When duty execution fails

### Special Handling for ConversationLLMDuty

The `ConversationLLMDuty` has special initialization logic:

```typescript
if (params.dutyType === LLMDuties.Conversation) {
  const chitChatLLMDuty = new ConversationLLMDuty()
  
  if (params.data && params.data['useLoopHistory'] !== undefined) {
    await chitChatLLMDuty.init({
      useLoopHistory: params.data['useLoopHistory'] as boolean
    })
  } else {
    await chitChatLLMDuty.init()
  }
  
  llmResult = await chitChatLLMDuty.execute()
}
```

Sources:
- [server/src/core/http-server/api/llm-inference/post.ts:29-107]()
- [server/src/core/http-server/api/llm-inference/post.ts:12-27]()
- [server/src/core/http-server/api/llm-inference/post.ts:68-86]()

## Environment Configuration

The LLM system uses several environment variables and constants for configuration:

| Environment Variable | Constant | Purpose | Default |
|---------------------|----------|---------|---------|
| `LLM_PROVIDER` | `LLM_PROVIDER` | Provider type (local/groq) | `local` |
| `LEON_LLM_PROVIDER_API_KEY` | N/A | API key for remote providers | N/A |
| `HAS_LLM` | `HAS_LLM` | Enable/disable LLM functionality | `true` |
| `HAS_LLM_NLG` | `HAS_LLM_NLG` | Enable/disable natural language generation | `true` |
| `HAS_LLM_ACTION_RECOGNITION` | `HAS_LLM_ACTION_RECOGNITION` | Enable/disable action recognition | `true` |
| `HAS_WARM_UP_LLM_DUTIES` | `HAS_WARM_UP_LLM_DUTIES` | Enable warm-up in development | `false` |

### LLM Path Configuration

| Constant | Description |
|----------|-------------|
| `LLM_PATH` | Path to the local LLM model file |
| `LLM_ACTIONS_CLASSIFIER_PATH` | Path to the action classifier training data |
| `LLM_NAME_WITH_VERSION` | Human-readable model name and version |

Sources:
- [server/src/core/llm-manager/llm-manager.ts:11-22]()

## Summary

The LLM integration in Leon provides a flexible and powerful natural language processing system that can work with both local and remote LLM providers. The modular design with separate duties allows for specialized handling of different language tasks, while the Persona system adds personality and context awareness to responses.

This architecture enables Leon to provide intelligent responses that adapt to user context and maintain consistent personality traits, making interactions more natural and engaging.

---

# Page: Skill System

# Skill System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/core/index.ts](server/src/core/index.ts)
- [server/src/core/llm-manager/llm-provider.ts](server/src/core/llm-manager/llm-provider.ts)
- [server/src/core/llm-manager/llm-providers/groq-llm-provider.ts](server/src/core/llm-manager/llm-providers/groq-llm-provider.ts)
- [server/src/core/llm-manager/llm-providers/local-llm-provider.ts](server/src/core/llm-manager/llm-providers/local-llm-provider.ts)
- [server/src/core/llm-manager/persona.ts](server/src/core/llm-manager/persona.ts)
- [server/src/core/stt/stt.ts](server/src/core/stt/stt.ts)
- [server/src/core/tcp-client.ts](server/src/core/tcp-client.ts)
- [server/src/core/tts/tts.ts](server/src/core/tts/tts.ts)
- [server/src/helpers/skill-domain-helper.ts](server/src/helpers/skill-domain-helper.ts)
- [server/src/pre-check.ts](server/src/pre-check.ts)
- [server/src/schemas/global-data-schemas.ts](server/src/schemas/global-data-schemas.ts)
- [server/src/schemas/skill-schemas.ts](server/src/schemas/skill-schemas.ts)
- [server/src/schemas/voice-config-schemas.ts](server/src/schemas/voice-config-schemas.ts)
- [skills/utilities/speed_test/skill.json](skills/utilities/speed_test/skill.json)

</details>



The Skill System is Leon's modular architecture for extending functionality through discrete, domain-organized capabilities. Built on TypeScript schema validation and bridge-based execution, this system enables developers to add new functionalities without modifying the core codebase. For detailed implementation guides, see [Skill Architecture](#3.1), [Node.js Bridge](#3.2), [Python Bridge](#3.3), [Widget System](#3.4), and [Skill Examples](#3.5).

## Overview

Skills are schema-validated units of functionality organized into domains, executing through bridge SDKs and supporting rich interactions via widgets and memory persistence. The system is built around the `SkillDomainHelper` class and validated through comprehensive schema checking.

**Schema-Based Architecture**
```mermaid
graph TD
    subgraph "Schema Validation Layer"
        domainSchemaObject["domainSchemaObject"]
        skillSchemaObject["skillSchemaObject"] 
        skillConfigSchemaObject["skillConfigSchemaObject"]
    end
    
    subgraph "Domain Organization"
        SkillDomainHelper["SkillDomainHelper.getSkillDomains()"]
        getSkillInfo["SkillDomainHelper.getSkillInfo()"]
        getSkillConfig["SkillDomainHelper.getSkillConfig()"]
    end
    
    subgraph "Execution Layer"
        SkillBridges["SkillBridges.NodeJS | SkillBridges.Python"]
        actionExists["SkillDomainHelper.actionExists()"]
        runAction["bridge.run(action)"]
    end
    
    domainSchemaObject --> SkillDomainHelper
    skillSchemaObject --> getSkillInfo
    skillConfigSchemaObject --> getSkillConfig
    
    SkillDomainHelper --> SkillBridges
    getSkillConfig --> actionExists
    actionExists --> runAction
```

**Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Processing"
        userUtterance["User Utterance"]
        nluProcessing["NLU Intent Recognition"]
        actionRecognition["LLM Action Recognition"]
    end
    
    subgraph "Skill System Core"
        validateSchema["validateSchema() pre-check"]
        skillDomains["Map<string, SkillDomain>"]
        skillExecution["Skill Action Execution"]
        bridgeSDK["Bridge SDK (nodejs/python)"]
    end
    
    subgraph "Response Generation"
        actionResponse["Action Response"]
        widgetRendering["Widget Rendering"]
        memoryPersistence["Memory Persistence"]
    end
    
    userUtterance --> nluProcessing
    nluProcessing --> actionRecognition
    actionRecognition --> validateSchema
    validateSchema --> skillDomains
    skillDomains --> skillExecution
    skillExecution --> bridgeSDK
    bridgeSDK --> actionResponse
    actionResponse --> widgetRendering
    actionResponse --> memoryPersistence
```

Sources:
- [server/src/schemas/skill-schemas.ts:129-173]()
- [server/src/helpers/skill-domain-helper.ts:40-99]()
- [server/src/pre-check.ts:207-271]()
- [server/src/core/llm-manager/persona.ts:134-139]()

## Domain Organization and Skill Structure

Skills are organized using the `SkillDomainHelper` class which manages hierarchical domain structures validated through TypeScript schemas.

**Domain Discovery and Management**
```mermaid
graph TD
    subgraph "SkillDomainHelper Operations"
        SKILLS_PATH["/skills directory"]
        getSkillDomains["getSkillDomains(): Map<string, SkillDomain>"]
        getSkillInfo["getSkillInfo(domain, skill): SkillSchema"]
        getSkillConfig["getSkillConfig(configPath, lang): SkillConfigWithGlobalEntities"]
        getSkillMemory["getSkillMemory(domain, skill, memory): Record<string, unknown>"]
    end
    
    subgraph "Schema Types"
        DomainSchema["DomainSchema: {name: string}"]
        SkillSchema["SkillSchema: {name, bridge, version, description, author}"]
        SkillConfigSchema["SkillConfigSchema: {variables, actions, answers, entities, resolvers}"]
    end
    
    subgraph "Bridge Integration"
        SkillBridges["SkillBridges.NodeJS | SkillBridges.Python | null"]
        actionExists["actionExists(lang, 'domain.skill.action'): boolean"]
    end
    
    SKILLS_PATH --> getSkillDomains
    getSkillDomains --> DomainSchema
    getSkillDomains --> SkillSchema
    getSkillConfig --> SkillConfigSchema
    SkillSchema --> SkillBridges
    SkillConfigSchema --> actionExists
```

**File Structure and Schema Validation**
```mermaid
graph TD
    subgraph "Directory Structure"
        skillsPath["skills/{domain}/{skill}/"]
        domainJson["domain.json: DomainSchema"]
        skillJson["skill.json: SkillSchema"] 
        configDir["config/{lang}.json: SkillConfigSchema"]
        memoryDir["memory/{name}.json: Skill Memory"]
        srcDir["src/: Implementation Files"]
    end
    
    subgraph "Validation Process"
        validateSchema["validateSchema() in pre-check.ts"]
        domainValidation["Domain Schema Validation"]
        skillValidation["Skill Schema Validation"]
        configValidation["Config Schema Validation"]
    end
    
    skillsPath --> domainJson
    skillsPath --> skillJson
    skillsPath --> configDir
    skillsPath --> memoryDir
    skillsPath --> srcDir
    
    domainJson --> domainValidation
    skillJson --> skillValidation
    configDir --> configValidation
    validateSchema --> domainValidation
    validateSchema --> skillValidation
    validateSchema --> configValidation
```

### Schema-Defined Configuration Structure

| Schema Component | Type Definition | Purpose |
|------------------|----------------|---------|
| `DomainSchema` | `{name: string}` | Domain metadata |
| `SkillSchema` | `{name, bridge, version, description, author}` | Skill metadata and bridge assignment |
| `SkillConfigSchema` | `{variables, actions, answers, entities, resolvers}` | Language-specific skill configuration |
| `SkillBridgeSchema` | `SkillBridges.NodeJS \| Python \| null` | Bridge type for execution |

Sources:
- [server/src/helpers/skill-domain-helper.ts:15-32]()
- [server/src/schemas/skill-schemas.ts:129-316]()
- [server/src/pre-check.ts:212-271]()
- [skills/utilities/speed_test/skill.json:1-11]()

## Skill Execution Framework

The execution framework integrates NLU processing, LLM-based action recognition, and bridge-based skill execution with comprehensive validation and memory management.

**Core Execution Pipeline**
```mermaid
sequenceDiagram
    participant User
    participant BRAIN as "BRAIN (core/brain/brain)"
    participant LLM_MANAGER as "LLM_MANAGER"
    participant SkillDomainHelper as "SkillDomainHelper"
    participant PYTHON_TCP_CLIENT as "PYTHON_TCP_CLIENT"
    participant Bridge as "Bridge SDK"
    participant Action as "Action.run()"
    participant Memory as "SkillDomainHelper.getSkillMemory()"
    participant SOCKET_SERVER as "SOCKET_SERVER"
    
    User->>BRAIN: "Input utterance"
    BRAIN->>LLM_MANAGER: "Action recognition + NER"
    LLM_MANAGER-->>BRAIN: "Classified action + entities"
    
    BRAIN->>SkillDomainHelper: "actionExists(lang, 'domain.skill.action')"
    SkillDomainHelper-->>BRAIN: "boolean"
    
    alt Valid Action
        BRAIN->>Bridge: "Execute skill action"
        Bridge->>Action: "run({lang, utterance, entities, resolvers, slots})"
        
        opt Memory Access
            Action->>Memory: "getSkillMemory(domain, skill, memory)"
            Memory-->>Action: "Record<string, unknown>"
        end
        
        opt Widget Response
            Action->>Action: "leon.answer({key, data, widget})"
        end
        
        Action-->>Bridge: "Response object"
        Bridge-->>BRAIN: "Formatted response"
        BRAIN->>SOCKET_SERVER: "Emit answer/widget events"
        SOCKET_SERVER-->>User: "Response display"
    end
```

**Skill Resolution and Validation**
```mermaid
graph TD
    subgraph "Pre-execution Validation"
        preCheck["validateSchema() in pre-check.ts"]
        domainDiscovery["SkillDomainHelper.getSkillDomains()"]
        skillValidation["Skill schema validation"]
        configValidation["Config schema validation"]
    end
    
    subgraph "Runtime Execution"
        actionLookup["SkillDomainHelper.actionExists()"]
        bridgeSelection["Bridge type from SkillSchema.bridge"]
        contextBuilding["Build execution context"]
        actionExecution["Bridge SDK action execution"]
    end
    
    subgraph "Response Processing"
        memoryOperations["Memory read/write operations"]
        widgetGeneration["Widget component generation"]
        answerFormatting["Answer formatting and delivery"]
    end
    
    preCheck --> domainDiscovery
    domainDiscovery --> skillValidation
    skillValidation --> configValidation
    configValidation --> actionLookup
    actionLookup --> bridgeSelection
    bridgeSelection --> contextBuilding
    contextBuilding --> actionExecution
    actionExecution --> memoryOperations
    actionExecution --> widgetGeneration
    memoryOperations --> answerFormatting
    widgetGeneration --> answerFormatting
```

Sources:
- [server/src/helpers/skill-domain-helper.ts:238-271]()
- [server/src/core/index.ts:40-87]()
- [server/src/pre-check.ts:208-271]()
- [server/src/core/llm-manager/persona.ts:134-139]()

## Action Types and Entity Configuration

Leon supports multiple action types and entity recognition systems defined through the skill configuration schema.

**Action Type System**
```mermaid
graph TD
    subgraph "SkillConfigSchema Action Types"
        logicAction["type: 'logic' - Business logic via code execution"]
        dialogAction["type: 'dialog' - Template responses without code"]
    end
    
    subgraph "Action Configuration"
        actionConfig["actions: Record<string, ActionConfig>"]
        utteranceSamples["utterance_samples: string[] - NLU training data"]
        answers["answers: Array<answerTypes> - Response templates"]
        slots["slots: Array<SlotConfig> - Information gathering"]
        loops["loop: LoopConfig - Continuous action execution"]
    end
    
    subgraph "Entity Types"
        enumEntity["skillCustomEnumEntityType - Bag of words + synonyms"]
        regexEntity["skillCustomRegexEntityType - Regex pattern matching"]
        trimEntity["skillCustomTrimEntityType - Conditional text extraction"]
        llmEntity["skillCustomLLMEntityType - LLM-based JSON schema extraction"]
    end
    
    logicAction --> actionConfig
    dialogAction --> actionConfig
    actionConfig --> utteranceSamples
    actionConfig --> answers
    actionConfig --> slots
    actionConfig --> loops
    
    actionConfig --> enumEntity
    actionConfig --> regexEntity
    actionConfig --> trimEntity
    actionConfig --> llmEntity
```

**Entity Configuration Examples**

| Entity Type | Schema Definition | Use Case |
|-------------|------------------|----------|
| `enum` | `{type: 'enum', name: string, options: Record<string, {synonyms: string[]}>}` | Predefined vocabulary with synonyms |
| `regex` | `{type: 'regex', name: string, regex: string}` | Pattern-based extraction |
| `trim` | `{type: 'trim', name: string, conditions: TrimCondition[]}` | Conditional text parsing |
| `llm` | `{type: 'llm', schema: JsonSchema}` | LLM-powered structured extraction |

**Action Execution Context**
```mermaid
graph TD
    subgraph "Action Runtime"
        bridgeSDK["Bridge SDK"]
        actionParams["ActionParams: {lang, utterance, entities, resolvers, slots}"]
        skillMemory["SkillDomainHelper.getSkillMemory()"]
        leonAnswer["leon.answer({key, data, widget})"]
    end
    
    subgraph "Configuration Resolution"
        getSkillConfig["getSkillConfig(configPath, lang)"]
        globalEntities["GlobalEntitySchema integration"]
        resolverResolution["Resolver value conversion"]
        slotFilling["Slot-based information gathering"]
    end
    
    bridgeSDK --> actionParams
    getSkillConfig --> globalEntities
    globalEntities --> resolverResolution
    resolverResolution --> slotFilling
    actionParams --> skillMemory
    slotFilling --> leonAnswer
```

Sources:
- [server/src/schemas/skill-schemas.ts:12-127]()
- [server/src/schemas/skill-schemas.ts:174-311]()
- [server/src/helpers/skill-domain-helper.ts:163-204]()
- [server/src/schemas/global-data-schemas.ts:4-55]()

## Memory System

The Memory System allows skills to store and retrieve persistent data:

```mermaid
graph TD
    Skill["Skill Action"] --> CreateMemory["new Memory({name, defaultMemory})"]
    CreateMemory --> ReadOperation["memory.read()"]
    CreateMemory --> WriteOperation["memory.write(data)"]
    CreateMemory --> ClearOperation["memory.clear()"]
    
    ReadOperation --> MemoryFile["JSON file in skill's memory directory"]
    WriteOperation --> MemoryFile
    ClearOperation --> MemoryFile
    
    CrossSkillMemory["Cross-Skill Memory Access:\nnew Memory({name: 'domain:skill:memoryName'})"] --> ReadOnlyAccess["Read-only access to other skill's memory"]
```

Sources:
- [bridges/nodejs/src/sdk/memory.ts:11-100]()
- [skills/utilities/timer/src/lib/memory.ts:11-55]()

A skill can:
1. Create memory objects with a name and default value
2. Read from memory files
3. Write to memory files
4. Access other skills' memory (read-only) using `domain:skill:memoryName` syntax

## Widget System

The Widget System enables skills to create rich, interactive UI components for responses:

```mermaid
graph TD
    ActionFunction["Action Function"] --> CreateWidget["Create Widget with params"]
    CreateWidget --> RenderWidget["widget.render() → WidgetComponent"]
    RenderWidget --> ReturnWidget["Return in leon.answer({widget})"]
    
    ReturnWidget --> ClientReceivesWidget["Client receives widget definition"]
    ClientReceivesWidget --> ClientRendersWidget["Client renders React component"]
    
    ClientRendersWidget --> UserInteracts["User interacts with widget"]
    UserInteracts --> EventTriggered["Event triggered"]
    EventTriggered --> ServerReceivesEvent["Server receives event"]
    ServerReceivesEvent --> SkillHandlesEvent["Skill handles event"]
```

Sources:
- [skills/utilities/timer/src/widgets/timer-widget.ts:13-53]() 
- [skills/utilities/timer/src/actions/set_timer.ts:26-35]()
- [app/src/js/chatbot.js:195-242]()
- [server/src/core/http-server/api/fetch-widget/get.ts:9-126]()

Widgets:
1. Are created with parameters that control their appearance and behavior
2. Can define supported events that communicate back to the server
3. Are rendered in the client using Aurora UI components
4. Can be fetched and updated via HTTP endpoints

## Skill Endpoints

For more complex interactions, skills can define HTTP endpoints that the client can call directly:

```mermaid
graph TD
    Client["Client"] --> HTTPRequest["HTTP Request to /api/action/{domain}/{skill}/{action}"]
    HTTPRequest --> SkillEndpoint["Skill Endpoint Handler"]
    SkillEndpoint --> ActionExecution["Action Execution"]
    ActionExecution --> Response["Response to Client"]
```

Sources:
- [core/skills-endpoints.json:1-295]()

These endpoints allow direct communication with skills for stateful interactions like:
- Game state management (Akinator, Guess the Number)
- To-do list operations
- Multi-turn conversations

## Development Workflow

To create a new skill:

1. Create appropriate directories in the skills folder
2. Define configuration in `config/{lang}.json`
3. Implement actions in `src/actions/{action}.ts`
4. Optionally create widgets in `src/widgets/{widget}.ts`
5. Optionally use memory for persistence

The skill will then be automatically integrated into Leon's NLU system based on the utterance samples defined in the configuration.

Sources:
- [skills/tsconfig.json]()
- [bridges/nodejs/tsconfig.json]()
- [tsconfig.json]()

---

# Page: Skill Architecture

# Skill Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/core/index.ts](server/src/core/index.ts)
- [server/src/core/llm-manager/llm-provider.ts](server/src/core/llm-manager/llm-provider.ts)
- [server/src/core/llm-manager/llm-providers/groq-llm-provider.ts](server/src/core/llm-manager/llm-providers/groq-llm-provider.ts)
- [server/src/core/llm-manager/llm-providers/local-llm-provider.ts](server/src/core/llm-manager/llm-providers/local-llm-provider.ts)
- [server/src/core/llm-manager/persona.ts](server/src/core/llm-manager/persona.ts)
- [server/src/core/stt/stt.ts](server/src/core/stt/stt.ts)
- [server/src/core/tcp-client.ts](server/src/core/tcp-client.ts)
- [server/src/core/tts/tts.ts](server/src/core/tts/tts.ts)
- [server/src/helpers/skill-domain-helper.ts](server/src/helpers/skill-domain-helper.ts)
- [server/src/pre-check.ts](server/src/pre-check.ts)
- [server/src/schemas/global-data-schemas.ts](server/src/schemas/global-data-schemas.ts)
- [server/src/schemas/skill-schemas.ts](server/src/schemas/skill-schemas.ts)
- [server/src/schemas/voice-config-schemas.ts](server/src/schemas/voice-config-schemas.ts)
- [skills/utilities/speed_test/skill.json](skills/utilities/speed_test/skill.json)

</details>



This document explains Leon's modular skill system architecture, including skill domains, configuration schemas, action types, entities, and the skill lifecycle. This covers the structural organization and configuration of skills, but not their runtime execution. For information about skill execution bridges, see [Node.js Bridge](#3.2) and [Python Bridge](#3.3). For interactive components, see [Widget System](#3.4).

## Domain and Skill Organization

Leon organizes capabilities into a hierarchical structure of domains and skills, stored in the filesystem under the `skills/` directory.

```mermaid
graph TD
    SkillsDir["skills/"]
    Domain1["Domain: leon/"]
    Domain2["Domain: utilities/"]
    Domain3["Domain: games/"]
    
    Skill1["Skill: introduction/"]
    Skill2["Skill: speed_test/"]
    Skill3["Skill: akinator/"]
    
    Config1["config/"]
    Config2["memory/"]
    Config3["skill.json"]
    Config4["src/"]
    
    LangFiles["en.json, fr.json"]
    MemoryFiles["owner.json"]
    ActionFiles["main.py, main.js"]
    
    SkillsDir --> Domain1
    SkillsDir --> Domain2
    SkillsDir --> Domain3
    
    Domain1 --> Skill1
    Domain2 --> Skill2
    Domain3 --> Skill3
    
    Skill1 --> Config1
    Skill1 --> Config2
    Skill1 --> Config3
    Skill1 --> Config4
    
    Config1 --> LangFiles
    Config2 --> MemoryFiles
    Config4 --> ActionFiles
```

### Domain Structure

Each domain is a directory containing a `domain.json` file and skill subdirectories. The domain configuration follows the `domainSchemaObject` schema:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Human-readable domain name |

**Sources:** [server/src/schemas/skill-schemas.ts:129-133](), [server/src/helpers/skill-domain-helper.ts:44-99]()

### Skill Structure

Each skill contains multiple files defining its capabilities:

| File/Directory | Purpose |
|----------------|---------|
| `skill.json` | Skill metadata and bridge configuration |
| `config/{lang}.json` | Language-specific actions, entities, and responses |
| `memory/` | Persistent skill state storage |
| `src/` | Implementation code (Python or Node.js) |

**Sources:** [server/src/schemas/skill-schemas.ts:134-173](), [server/src/helpers/skill-domain-helper.ts:121-131]()

## Skill Configuration Schema

### Skill Metadata

The `skill.json` file defines core skill properties using the `skillSchemaObject` schema:

```mermaid
graph LR
    SkillJSON["skill.json"]
    Name["name"]
    Bridge["bridge"]
    Version["version"] 
    Description["description"]
    Author["author"]
    
    BridgeTypes["python | nodejs | null"]
    AuthorInfo["name, email, url"]
    
    SkillJSON --> Name
    SkillJSON --> Bridge
    SkillJSON --> Version
    SkillJSON --> Description
    SkillJSON --> Author
    
    Bridge --> BridgeTypes
    Author --> AuthorInfo
```

**Sources:** [server/src/schemas/skill-schemas.ts:134-173](), [skills/utilities/speed_test/skill.json:1-11]()

### Action Configuration

The language-specific configuration files define actions using the `skillConfigSchemaObject` schema:

```mermaid
graph TB
    SkillConfig["Skill Configuration"]
    
    Variables["variables"]
    Actions["actions"]
    Answers["answers"]
    Entities["entities"]
    Resolvers["resolvers"]
    Widgets["widget_contents"]
    
    ActionTypes["Logic Actions | Dialog Actions"]
    EntityTypes["Enum | Regex | Trim | LLM"]
    
    SkillConfig --> Variables
    SkillConfig --> Actions
    SkillConfig --> Answers
    SkillConfig --> Entities
    SkillConfig --> Resolvers
    SkillConfig --> Widgets
    
    Actions --> ActionTypes
    Entities --> EntityTypes
```

**Sources:** [server/src/schemas/skill-schemas.ts:174-312]()

## Action Types and Lifecycle

Leon supports two primary action types, each with different execution characteristics:

### Action Type Definitions

| Type | Purpose | Execution |
|------|---------|-----------|
| `logic` | Business logic implementation | Executes code via bridge |
| `dialog` | Template-based responses | No code execution required |

```mermaid
sequenceDiagram
    participant User
    participant Brain
    participant SkillBridge
    participant ActionCode
    participant ResponseTemplate
    
    User->>Brain: "run speed test"
    Brain->>Brain: "Classify action type"
    
    alt Logic Action
        Brain->>SkillBridge: "Execute action"
        SkillBridge->>ActionCode: "Run implementation"
        ActionCode-->>SkillBridge: "Result + Widget"
        SkillBridge-->>Brain: "Response"
    else Dialog Action
        Brain->>ResponseTemplate: "Select template"
        ResponseTemplate-->>Brain: "Pre-defined response"
    end
    
    Brain-->>User: "Final response"
```

### Action Configuration Properties

Each action in the configuration can include:

| Property | Type | Purpose |
|----------|------|---------|
| `type` | `logic \| dialog` | Execution type |
| `disable_llm_nlg` | boolean | Disable LLM natural language generation |
| `loop` | object | Enable action loops for iterative execution |
| `http_api` | object | HTTP endpoint configuration |
| `utterance_samples` | string[] | Training examples for NLU |
| `answers` | string[] | Response templates |
| `slots` | object[] | Required information gathering |
| `entities` | object[] | Custom entity definitions |
| `next_action` | string | Chain to subsequent action |

**Sources:** [server/src/schemas/skill-schemas.ts:177-287]()

## Entity System

Leon's entity system extracts structured data from natural language using multiple extraction methods:

### Entity Types

```mermaid
graph TD
    EntitySystem["Entity System"]
    
    EnumEntity["Enum Entity"]
    RegexEntity["Regex Entity"] 
    TrimEntity["Trim Entity"]
    LLMEntity["LLM Entity"]
    GlobalEntity["Global Entity"]
    
    EnumDef["Predefined options + synonyms"]
    RegexDef["Pattern matching"]
    TrimDef["Conditional text extraction"]
    LLMDef["JSON schema-based extraction"]
    GlobalDef["Shared across skills"]
    
    EntitySystem --> EnumEntity
    EntitySystem --> RegexEntity
    EntitySystem --> TrimEntity
    EntitySystem --> LLMEntity
    EntitySystem --> GlobalEntity
    
    EnumEntity --> EnumDef
    RegexEntity --> RegexDef
    TrimEntity --> TrimDef
    LLMEntity --> LLMDef
    GlobalEntity --> GlobalDef
```

### Entity Type Specifications

| Type | Schema | Use Case |
|------|--------|----------|
| `enum` | `skillCustomEnumEntityType` | Predefined vocabulary with synonyms |
| `regex` | `skillCustomRegexEntityType` | Pattern-based extraction |
| `trim` | `skillCustomTrimEntityType` | Positional text extraction |
| `llm` | `skillCustomLLMEntityType` | LLM-powered structured extraction |

**Sources:** [server/src/schemas/skill-schemas.ts:34-127]()

### Trim Entity Conditions

The trim entity type supports sophisticated text extraction patterns:

| Condition Type | Purpose |
|----------------|---------|
| `between` | Extract text between two markers |
| `after` | Extract text after first occurrence |
| `after_first` | Extract text after first occurrence |
| `after_last` | Extract text after last occurrence |
| `before` | Extract text before first occurrence |
| `before_first` | Extract text before first occurrence |
| `before_last` | Extract text before last occurrence |

**Sources:** [server/src/schemas/skill-schemas.ts:64-103]()

## Skill Discovery and Validation

Leon provides comprehensive skill discovery and validation through the `SkillDomainHelper` class:

```mermaid
graph LR
    SkillDomainHelper["SkillDomainHelper"]
    
    Discovery["getSkillDomains()"]
    Metadata["getSkillInfo()"]
    Configuration["getSkillConfig()"]
    Memory["getSkillMemory()"]
    Validation["actionExists()"]
    
    FileSystem["skills/ directory"]
    SchemaValidation["Schema Validation"]
    GlobalEntities["Global Entity Loading"]
    
    SkillDomainHelper --> Discovery
    SkillDomainHelper --> Metadata
    SkillDomainHelper --> Configuration
    SkillDomainHelper --> Memory
    SkillDomainHelper --> Validation
    
    Discovery --> FileSystem
    Configuration --> GlobalEntities
    Validation --> SchemaValidation
```

### Schema Validation Process

The pre-check system validates all skill configurations against their schemas:

1. **Domain Validation** - Validates `domain.json` against `domainSchemaObject`
2. **Skill Validation** - Validates `skill.json` against `skillSchemaObject`  
3. **Config Validation** - Validates `config/{lang}.json` against `skillConfigSchemaObject`

**Sources:** [server/src/helpers/skill-domain-helper.ts:40-272](), [server/src/pre-check.ts:206-271]()

## Bridge Integration

Skills execute through bridge systems that abstract the underlying implementation language:

### Bridge Types

| Bridge | Value | Purpose |
|--------|-------|---------|
| Python | `"python"` | Python-based skill implementation |
| Node.js | `"nodejs"` | TypeScript/JavaScript implementation |
| None | `null` | Dialog-only skills without code |

```mermaid
graph TD
    SkillDefinition["Skill Definition"]
    BridgeSelector["Bridge Selector"]
    
    PythonBridge["Python Bridge"]
    NodeJSBridge["Node.js Bridge"]
    NoBridge["No Bridge"]
    
    PythonExecution["Python SDK Execution"]
    NodeJSExecution["TypeScript SDK Execution"]
    TemplateResponse["Template Response"]
    
    SkillDefinition --> BridgeSelector
    
    BridgeSelector -->|"bridge: python"| PythonBridge
    BridgeSelector -->|"bridge: nodejs"| NodeJSBridge
    BridgeSelector -->|"bridge: null"| NoBridge
    
    PythonBridge --> PythonExecution
    NodeJSBridge --> NodeJSExecution
    NoBridge --> TemplateResponse
```

**Sources:** [server/src/schemas/skill-schemas.ts:7-11](), [server/src/core/brain/types.ts]()

---

# Page: Node.js Bridge

# Node.js Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/commit-msg](.husky/commit-msg)
- [.husky/pre-commit](.husky/pre-commit)
- [app/src/js/render-aurora-component.js](app/src/js/render-aurora-component.js)
- [bridges/nodejs/package.json](bridges/nodejs/package.json)
- [bridges/nodejs/src/constants.ts](bridges/nodejs/src/constants.ts)
- [bridges/nodejs/src/main.ts](bridges/nodejs/src/main.ts)
- [bridges/nodejs/src/sdk/leon.ts](bridges/nodejs/src/sdk/leon.ts)
- [bridges/nodejs/src/sdk/memory.ts](bridges/nodejs/src/sdk/memory.ts)
- [bridges/nodejs/src/sdk/packages/lodash.ts](bridges/nodejs/src/sdk/packages/lodash.ts)
- [bridges/nodejs/src/sdk/types.ts](bridges/nodejs/src/sdk/types.ts)
- [bridges/nodejs/src/sdk/widget-component.ts](bridges/nodejs/src/sdk/widget-component.ts)
- [bridges/nodejs/src/sdk/widget.ts](bridges/nodejs/src/sdk/widget.ts)
- [bridges/nodejs/tsconfig.json](bridges/nodejs/tsconfig.json)
- [server/src/core/brain/types.ts](server/src/core/brain/types.ts)
- [skills/leon/age/src/actions/run.ts](skills/leon/age/src/actions/run.ts)
- [skills/tsconfig.json](skills/tsconfig.json)
- [skills/unknown/widget-playground/src/widgets/playground-test.ts](skills/unknown/widget-playground/src/widgets/playground-test.ts)
- [tsconfig.json](tsconfig.json)

</details>



The Node.js Bridge is a crucial component in Leon's architecture that enables communication between Leon's core system and skills implemented using Node.js/TypeScript. This document details how the bridge works, its architecture, and how it allows skill developers to access Leon's capabilities.

For information about Python-based skills, see [Python Bridge](#3.3).

## 1. Purpose and Overview

The Node.js Bridge serves as a communication layer between Leon's core brain and Node.js/TypeScript skills. It provides a standardized SDK that enables skill developers to:

- Execute actions in response to user intents
- Access and manipulate persistent memory
- Generate responses for the user
- Create interactive widgets for rich UI responses

```mermaid
flowchart TD
    subgraph "Core Server System"
        Brain["Brain"]
        SkillExecution["Skill Execution"]
    end
    
    subgraph "Node.js Bridge"
        BridgeMain["Bridge Main"]
        SDKLayer["SDK Layer"]
    end
    
    subgraph "Node.js Skills"
        SkillAction["Skill Action Functions"]
        SkillMemory["Skill Memory Files"]
        SkillWidgets["Skill Widgets"]
    end
    
    Brain --> SkillExecution
    SkillExecution --> BridgeMain
    BridgeMain --> SkillAction
    SDKLayer --> SkillAction
    SkillAction --> SkillMemory
    SkillAction --> SkillWidgets
    SDKLayer --> SkillMemory
    SDKLayer --> SkillWidgets
```

Sources: [bridges/nodejs/src/main.ts](), [bridges/nodejs/src/constants.ts](), [bridges/nodejs/src/sdk/types.ts]()

## 2. Bridge Architecture

The Node.js Bridge consists of several interconnected components that work together to execute skills and communicate with the core system.

```mermaid
classDiagram
    class IntentObject {
        +domain: string
        +skill: string
        +action: string
        +lang: string
        +utterance: string
        +entities: NEREntity[]
        +slots: Record<string, any>
        +extra_context_data: object
    }
    
    class ActionFunction {
        <<interface>>
        +function(params: ActionParams): Promise<void>
    }
    
    class BridgeMain {
        +process(IntentObject): void
        +importActionModule(): Promise<ActionFunction>
        +executeAction(params: ActionParams): Promise<void>
    }
    
    class Memory {
        +read(): Promise<T>
        +write(data: T): Promise<T>
        +clear(): Promise<void>
    }
    
    class Leon {
        +answer(input: AnswerInput): Promise<void>
        +setAnswerData(key: string, data: object): AnswerConfig
    }
    
    class Widget {
        <<abstract>>
        +render(): WidgetComponent
        #sendUtterance(key: string): WidgetEventMethod
        #runSkillAction(action: string, params: object): WidgetEventMethod
        #content(key: string, data?: object): string
    }
    
    BridgeMain --> ActionFunction: executes
    ActionFunction --> Leon: uses
    ActionFunction --> Memory: uses
    ActionFunction --> Widget: creates
    IntentObject --> BridgeMain: provides context
```

Sources: [bridges/nodejs/src/main.ts](), [bridges/nodejs/src/sdk/types.ts](), [bridges/nodejs/src/sdk/leon.ts](), [bridges/nodejs/src/sdk/memory.ts](), [bridges/nodejs/src/sdk/widget.ts]()

### 2.1 Core Components

The Node.js Bridge has the following key components:

1. **Main Entry Point**: Located in [bridges/nodejs/src/main.ts](), it parses the intent, imports the appropriate skill module, and executes the action.

2. **Constants**: Defined in [bridges/nodejs/src/constants.ts](), it loads configuration data and maintains paths to various resources.

3. **SDK Layer**: A collection of modules that provide functionality to skill developers:
   - Leon API: For generating responses
   - Memory API: For persistent data storage
   - Widget API: For creating interactive UI components

4. **Type Definitions**: Comprehensive TypeScript definitions that ensure type safety and provide developer hints.

Sources: [bridges/nodejs/src/main.ts](), [bridges/nodejs/src/constants.ts](), [bridges/nodejs/src/sdk/types.ts]()

## 3. Skill Execution Process

The Node.js Bridge executes skills based on the intent determined by Leon's NLU engine. The process involves several steps:

```mermaid
sequenceDiagram
    participant Brain as "Leon Brain"
    participant Bridge as "Node.js Bridge"
    participant Skill as "Skill Action Module"
    participant SDK as "SDK Components"
    
    Brain->>Bridge: Send IntentObject
    activate Bridge
    Bridge->>Bridge: Parse IntentObject
    Bridge->>Bridge: Extract ActionParams
    Bridge->>Skill: Import Action Module
    activate Skill
    Bridge->>Skill: Execute ActionFunction(params)
    Skill->>SDK: Use Memory API
    Skill->>SDK: Use Leon API
    Skill->>SDK: Create Widgets (optional)
    SDK-->>Brain: Send Response
    deactivate Skill
    deactivate Bridge
```

Sources: [bridges/nodejs/src/main.ts:4-51](), [bridges/nodejs/src/sdk/types.ts:18]()

### 3.1 Intent Object and Parameters

When the bridge is invoked, it receives an `IntentObject` containing all the context needed to execute the skill:

| Parameter | Description |
|-----------|-------------|
| `domain` | The skill domain (e.g., "leon") |
| `skill` | The skill name (e.g., "age") |
| `action` | The action to execute (e.g., "run") |
| `lang` | The language code (e.g., "en") |
| `utterance` | The original user input |
| `entities` | Named entities recognized in the utterance |
| `slots` | Extracted slot values |
| `extra_context_data` | Additional context like date, time, etc. |

These parameters are extracted and passed to the skill's action function.

Sources: [bridges/nodejs/src/constants.ts:26-28](), [bridges/nodejs/src/main.ts:5-31]()

### 3.2 Dynamic Skill Loading

The bridge dynamically imports the appropriate skill action module based on the domain, skill, and action from the intent object:

```javascript
const actionModule = await import(
  path.join(
    process.cwd(),
    'skills',
    domain,
    skill,
    'src',
    'actions',
    `${action}.ts`
  )
)
const actionFunction: ActionFunction = actionModule.run
```

This allows Leon to execute different skill actions without having to restart or reload the entire system.

Sources: [bridges/nodejs/src/main.ts:34-47]()

## 4. SDK Components

The Node.js Bridge provides a comprehensive SDK for skill developers, with several key components.

### 4.1 Leon API

The Leon API provides methods for generating responses to send back to the user:

```mermaid
flowchart TD
    subgraph "Leon API"
        answer["leon.answer()"]
        setAnswerData["leon.setAnswerData()"]
    end
    
    answer --> setAnswerData
    setAnswerData --> SkillConfig["Skill Config (answers)"]
    answer --> CoreResponse["Response to Core"]
    answer --> WidgetResponse["Widget Response (optional)"]
```

The `leon.answer()` method is the primary way to send responses back to the user. It supports:

- Text responses using answer keys from skill configuration
- Variable substitution in responses
- Including widgets for interactive responses
- Setting core data like whether to restart or show suggestions

Sources: [bridges/nodejs/src/sdk/leon.ts:107-151]()

### 4.2 Memory API

The Memory API allows skills to read from and write to JSON files for persistent storage:

```mermaid
flowchart TD
    subgraph "Memory API"
        MemoryClass["Memory Class"]
        read["memory.read()"]
        write["memory.write()"]
        clear["memory.clear()"]
    end
    
    MemoryClass --> read
    MemoryClass --> write
    MemoryClass --> clear
    read --> FileSystem["File System (JSON)"]
    write --> FileSystem
    clear --> FileSystem
```

Key features of the Memory API include:

- Reading and writing to JSON files specific to the skill
- Cross-skill memory access (read-only)
- Default memory initialization
- Type-safe access with TypeScript generics

Sources: [bridges/nodejs/src/sdk/memory.ts:11-100]()

### 4.3 Widget System

The Widget System allows skills to create interactive UI components for rich responses:

```mermaid
flowchart TD
    subgraph "Widget System"
        WidgetClass["Widget Abstract Class"]
        render["widget.render()"]
        sendUtterance["widget.sendUtterance()"]
        runSkillAction["widget.runSkillAction()"]
        content["widget.content()"]
    end
    
    WidgetClass --> render
    WidgetClass --> sendUtterance
    WidgetClass --> runSkillAction
    WidgetClass --> content
    render --> AuroraComponents["Aurora UI Components"]
    sendUtterance --> EventSystem["Widget Event System"]
    runSkillAction --> EventSystem
    content --> SkillConfig["Skill Config (widget_contents)"]
```

Widgets provide:

- Interactive UI components using the Aurora component library
- Event handling (clicks, form submissions, etc.)
- Content localization from skill configuration
- Client-server communication via widget events

Sources: [bridges/nodejs/src/sdk/widget.ts:36-138](), [bridges/nodejs/src/sdk/widget-component.ts:1-51]()

## 5. Implementation Examples

### 5.1 Basic Skill Action

The following example shows a basic skill action implementation:

```typescript
import type { ActionFunction } from '@sdk/types'
import { leon } from '@sdk/leon'

export const run: ActionFunction = async function (params) {
  // Extract data from params
  const { lang } = params
  
  // Perform skill logic
  
  // Send response
  await leon.answer({
    key: 'response_key',
    data: {
      // Variable data to include in the response
      variable1: 'value1',
      variable2: 'value2'
    }
  })
}
```

Real-world example from the "age" skill:

```typescript
export const run: ActionFunction = async function (params) {
  const answers = ['alive_for', 'magical_day', 'commemorate'] as const
  const answer = answers[Math.floor(Math.random() * answers.length)]
  
  // Different answer paths based on random selection
  if (answer === 'magical_day') {
    return leon.answer({
      key: 'magical_day',
      data: {
        weekday: LEON_BIRTH_DATE.toLocaleString(params.lang, {
          weekday: 'long'
        }),
        // Other date formatting...
      }
    })
  }
  
  // ...additional logic...
}
```

Sources: [skills/leon/age/src/actions/run.ts:8-51]()

### 5.2 Using Widgets

Skills can create interactive widgets by implementing the abstract `Widget` class:

```typescript
import { Widget, type WidgetOptions } from '@sdk/widget'
import { Button, List, ListItem } from '@sdk/aurora'

export class MyWidget extends Widget<MyParams> {
  constructor(options: WidgetOptions<MyParams>) {
    super(options)
  }
  
  public render() {
    return new List({
      children: [
        new ListItem({
          children: new Button({
            children: 'Click Me',
            onClick: () => this.sendUtterance('button_clicked')
          })
        })
      ]
    })
  }
}
```

Sources: [skills/unknown/widget-playground/src/widgets/playground-test.ts:19-106]()

## 6. Communication with Client Application

When a widget is rendered, it's sent to the client application and displayed to the user:

```mermaid
sequenceDiagram
    participant Skill as "Skill Action"
    participant Bridge as "Node.js Bridge"
    participant Brain as "Leon Brain"
    participant Client as "Client Application"
    participant Aurora as "Aurora Components"
    
    Skill->>Bridge: Create Widget
    Bridge->>Brain: Send Widget Response
    Brain->>Client: Send Widget Data
    Client->>Aurora: Render Widget Components
    Aurora->>Client: Display to User
    Client->>Brain: Widget Event (e.g., button click)
    Brain->>Bridge: Handle Widget Event
    Bridge->>Skill: Run Widget Event Handler
```

The client application transforms the widget component tree received from the bridge into React components using the Aurora UI library.

Sources: [app/src/js/render-aurora-component.js:1-51]()

## 7. Summary

The Node.js Bridge is a powerful component that enables skill developers to create rich, interactive skills for Leon using Node.js and TypeScript. It provides a comprehensive SDK with APIs for:

- Sending responses to users
- Accessing persistent memory
- Creating interactive UI widgets
- Handling events from widgets

By serving as the communication layer between Leon's core and Node.js skills, the bridge ensures a consistent development experience and enables Leon to support a wide range of capabilities.

---

# Page: Python Bridge

# Python Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [bridges/python/src/sdk/aurora/button.py](bridges/python/src/sdk/aurora/button.py)
- [bridges/python/src/sdk/aurora/widget_wrapper.py](bridges/python/src/sdk/aurora/widget_wrapper.py)
- [bridges/python/src/sdk/leon.py](bridges/python/src/sdk/leon.py)
- [bridges/python/src/sdk/types.py](bridges/python/src/sdk/types.py)
- [bridges/python/src/sdk/widget.py](bridges/python/src/sdk/widget.py)
- [bridges/python/src/sdk/widget_component.py](bridges/python/src/sdk/widget_component.py)
- [skills/leon/introduction/skill.json](skills/leon/introduction/skill.json)
- [skills/leon/introduction/src/actions/introduce_leon.py](skills/leon/introduction/src/actions/introduce_leon.py)
- [skills/leon/introduction/src/actions/remember.py](skills/leon/introduction/src/actions/remember.py)
- [skills/leon/introduction/src/lib/memory.py](skills/leon/introduction/src/lib/memory.py)
- [skills/leon/random_number/src/actions/run.py](skills/leon/random_number/src/actions/run.py)
- [skills/leon/random_number/src/widgets/number_widget.py](skills/leon/random_number/src/widgets/number_widget.py)
- [skills/productivity/todo_list/config/fr.json](skills/productivity/todo_list/config/fr.json)
- [skills/productivity/todo_list/src/actions/view_lists.py](skills/productivity/todo_list/src/actions/view_lists.py)
- [skills/productivity/todo_list/src/widgets/list_of_lists_widget.py](skills/productivity/todo_list/src/widgets/list_of_lists_widget.py)

</details>



The Python Bridge provides a Software Development Kit (SDK) for implementing Leon skills in Python. This system enables Python-based skills to integrate with Leon's core Node.js architecture through a standardized interface for action execution, response generation, widget rendering, and memory management.

For information about Node.js skill development, see [Node.js Bridge](#3.2). For widget component details and UI interaction patterns, see [Widget System](#3.4).

## Leon SDK Core

The Python Bridge centers around the `Leon` class, which provides the primary interface for skill actions to communicate with Leon's core system. The SDK follows a singleton pattern and handles answer formatting, widget integration, and data serialization.

```mermaid
graph TB
    subgraph "Python Skill Action"
        SkillAction["run(params: ActionParams)"]
        LeonInstance["leon.answer()"]
    end
    
    subgraph "Leon SDK"
        LeonClass["Leon"]
        SetAnswerData["set_answer_data()"]
        AnswerMethod["answer()"]
    end
    
    subgraph "Core Communication"
        StdoutJSON["sys.stdout JSON"]
        CoreReceiver["Node.js Core"]
    end
    
    SkillAction --> LeonInstance
    LeonInstance --> LeonClass
    LeonClass --> SetAnswerData
    LeonClass --> AnswerMethod
    AnswerMethod --> StdoutJSON
    StdoutJSON --> CoreReceiver
```

The `Leon` class implements answer processing and template interpolation through the `set_answer_data` method, which handles variable substitution and answer randomization from skill configuration files.

**Sources:** [bridges/python/src/sdk/leon.py:13-114]()

## Answer System Architecture

The answer system processes responses from Python skills and formats them for core consumption. Answers can include text responses, data interpolation, and interactive widgets.

```mermaid
graph TD
    subgraph "Answer Input Processing"
        AnswerInput["AnswerInput"]
        KeyParam["key: str"]
        DataParam["data: AnswerData"]
        WidgetParam["widget: Widget"]
    end
    
    subgraph "Answer Processing Pipeline"
        SetAnswerData["set_answer_data()"]
        TemplateInterpolation["Template Interpolation"]
        VariableSubstitution["Variable Substitution"]
        RandomSelection["Random Answer Selection"]
    end
    
    subgraph "Output Generation"
        OutputObject["output object"]
        JSONSerialization["JSON Serialization"]
        StdoutWrite["sys.stdout.write()"]
    end
    
    AnswerInput --> SetAnswerData
    KeyParam --> SetAnswerData
    DataParam --> TemplateInterpolation
    WidgetParam --> OutputObject
    
    SetAnswerData --> TemplateInterpolation
    TemplateInterpolation --> VariableSubstitution
    VariableSubstitution --> RandomSelection
    RandomSelection --> OutputObject
    
    OutputObject --> JSONSerialization
    JSONSerialization --> StdoutWrite
```

The system supports both simple string answers and complex answer configurations with separate text and speech content through the `AnswerConfig` type definition.

**Sources:** [bridges/python/src/sdk/leon.py:21-63](), [bridges/python/src/sdk/types.py:43-53]()

## Widget System Integration

Python skills can create interactive UI components using the widget system, which integrates with Leon's Aurora UI component library. Widgets are rendered as component trees and support event handling for user interactions.

```mermaid
graph TB
    subgraph "Widget Definition"
        WidgetClass["Widget[T]"]
        WidgetOptions["WidgetOptions[T]"]
        RenderMethod["render(): WidgetComponent"]
    end
    
    subgraph "Widget Components"
        WidgetComponent["WidgetComponent[T]"]
        AuroraComponents["Aurora Components"]
        ComponentTree["Component Tree"]
    end
    
    subgraph "Event System"
        WidgetEvents["Widget Events"]
        SendUtterance["send_utterance()"]
        RunSkillAction["run_skill_action()"]
    end
    
    subgraph "Core Integration"
        WidgetWrapper["WidgetWrapper"]
        ComponentSerialization["Component Serialization"]
        CoreRendering["Core Widget Rendering"]
    end
    
    WidgetClass --> WidgetOptions
    WidgetClass --> RenderMethod
    RenderMethod --> WidgetComponent
    WidgetComponent --> AuroraComponents
    AuroraComponents --> ComponentTree
    
    WidgetComponent --> WidgetEvents
    WidgetEvents --> SendUtterance
    WidgetEvents --> RunSkillAction
    
    ComponentTree --> WidgetWrapper
    WidgetWrapper --> ComponentSerialization
    ComponentSerialization --> CoreRendering
```

Widget components support standardized event types including `onClick`, `onSubmit`, `onChange`, `onStart`, and `onEnd`, enabling rich user interactions through the Aurora UI system.

**Sources:** [bridges/python/src/sdk/widget.py:45-120](), [bridges/python/src/sdk/widget_component.py:26-77](), [bridges/python/src/sdk/aurora/widget_wrapper.py:1-7]()

## Action Execution Flow

Python skill actions follow a standardized execution pattern that receives structured parameters, processes the request, and returns formatted responses to Leon's core system.

```mermaid
sequenceDiagram
    participant Core as "Leon Core"
    participant Bridge as "Python Bridge"
    participant Skill as "Skill Action"
    participant Leon as "Leon SDK"
    participant Memory as "Memory System"
    
    Core->>Bridge: "Execute skill action"
    Bridge->>Skill: "run(ActionParams)"
    
    alt "Memory Operation"
        Skill->>Memory: "read/write data"
        Memory-->>Skill: "data response"
    end
    
    alt "Widget Response"
        Skill->>Leon: "leon.answer({widget: Widget})"
        Leon->>Leon: "render widget tree"
    else "Simple Response"
        Skill->>Leon: "leon.answer({key: 'answer_key'})"
        Leon->>Leon: "set_answer_data()"
    end
    
    Leon->>Leon: "serialize output"
    Leon->>Bridge: "sys.stdout.write(json)"
    Bridge-->>Core: "JSON response"
```

The `ActionParams` type provides comprehensive context including language, utterance, entities, slots, and extra contextual data for skill processing.

**Sources:** [bridges/python/src/sdk/types.py:21-31](), [skills/leon/random_number/src/actions/run.py:10-27]()

## Memory System Integration

Python skills can persist data using Leon's memory system, which provides JSON-based storage with skill-specific namespacing and type-safe interfaces.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Memory` | Persistent JSON storage | `read()`, `write()` |
| Skill Memory | Namespaced skill data | skill-specific memory modules |
| Type Safety | TypedDict definitions | structured data schemas |

Python skills typically implement memory modules that wrap the core `Memory` class with skill-specific operations and type definitions.

**Sources:** [skills/leon/introduction/src/lib/memory.py:1-21](), [skills/leon/introduction/src/actions/remember.py:6-24]()

## Communication Protocol

The Python Bridge communicates with Leon's core through a JSON-based protocol over standard output, enabling seamless integration between Python skills and the Node.js runtime.

```mermaid
graph LR
    subgraph "Python Process"
        SkillExecution["Skill Execution"]
        LeonSDK["Leon SDK"]
        JSONOutput["JSON Output"]
    end
    
    subgraph "Protocol Format"
        IntentObject["INTENT_OBJECT"]
        OutputStructure["output structure"]
        WidgetData["widget data"]
    end
    
    subgraph "Core Process"
        StdinReceiver["stdin receiver"]
        ResponseProcessor["Response Processor"]
        WidgetRenderer["Widget Renderer"]
    end
    
    SkillExecution --> LeonSDK
    LeonSDK --> JSONOutput
    JSONOutput --> IntentObject
    IntentObject --> OutputStructure
    OutputStructure --> WidgetData
    
    WidgetData --> StdinReceiver
    StdinReceiver --> ResponseProcessor
    ResponseProcessor --> WidgetRenderer
```

The protocol includes intent metadata, answer content, and optional widget component trees, all serialized as JSON and transmitted through stdout with proper buffering and flush operations.

**Sources:** [bridges/python/src/sdk/leon.py:95-104](), [bridges/python/src/constants.py]()

## Practical Examples

### Simple Answer Response

The most basic Python skill action returns a templated answer with data interpolation:

```python
def run(params: ActionParams) -> None:
    leon.answer({
        'key': 'success_message',
        'data': {'user_name': 'John'}
    })
```

### Widget-Based Response

Skills can create interactive widgets using Aurora components:

```python
def run(params: ActionParams) -> None:
    widget_options: WidgetOptions[NumberWidgetParams] = WidgetOptions(
        params={'random_number': 42}
    )
    number_widget = NumberWidget(widget_options)
    
    leon.answer({
        'widget': number_widget,
        'key': 'number_generated'
    })
```

### Memory-Persistent Response

Skills can store and retrieve data using the memory system:

```python
def run(params: ActionParams) -> None:
    owner_data = memory.get_owner()
    if owner_data:
        leon.answer({'key': 'welcome_back'})
    else:
        leon.answer({'key': 'first_time_user'})
```

**Sources:** [skills/leon/random_number/src/actions/run.py:10-27](), [skills/productivity/todo_list/src/actions/view_lists.py:9-28](), [skills/leon/introduction/src/actions/introduce_leon.py:6-15]()

---

# Page: Widget System

# Widgets System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/js/render-aurora-component.js](app/src/js/render-aurora-component.js)
- [bridges/nodejs/src/sdk/aurora/button.ts](bridges/nodejs/src/sdk/aurora/button.ts)
- [bridges/nodejs/src/sdk/aurora/form.ts](bridges/nodejs/src/sdk/aurora/form.ts)
- [bridges/nodejs/src/sdk/aurora/index.ts](bridges/nodejs/src/sdk/aurora/index.ts)
- [bridges/nodejs/src/sdk/aurora/input.ts](bridges/nodejs/src/sdk/aurora/input.ts)
- [bridges/nodejs/src/sdk/aurora/range-slider.ts](bridges/nodejs/src/sdk/aurora/range-slider.ts)
- [bridges/nodejs/src/sdk/aurora/tab-content.ts](bridges/nodejs/src/sdk/aurora/tab-content.ts)
- [bridges/nodejs/src/sdk/aurora/tab-group.ts](bridges/nodejs/src/sdk/aurora/tab-group.ts)
- [bridges/nodejs/src/sdk/aurora/tab-list.ts](bridges/nodejs/src/sdk/aurora/tab-list.ts)
- [bridges/nodejs/src/sdk/aurora/tab.ts](bridges/nodejs/src/sdk/aurora/tab.ts)
- [bridges/nodejs/src/sdk/aurora/text.ts](bridges/nodejs/src/sdk/aurora/text.ts)
- [bridges/nodejs/src/sdk/leon.ts](bridges/nodejs/src/sdk/leon.ts)
- [bridges/nodejs/src/sdk/widget-component.ts](bridges/nodejs/src/sdk/widget-component.ts)
- [bridges/nodejs/src/sdk/widget.ts](bridges/nodejs/src/sdk/widget.ts)
- [server/src/core/brain/types.ts](server/src/core/brain/types.ts)
- [skills/unknown/widget-playground/src/widgets/playground-test.ts](skills/unknown/widget-playground/src/widgets/playground-test.ts)

</details>



The Leon AI Widgets System provides an interactive user interface framework that enables skills to deliver rich, dynamic content beyond simple text responses. This page documents the architecture, components, and usage of the widget system for technical users who wish to understand or develop widgets for Leon AI skills.

## Overview

Widgets in Leon AI are interactive UI components that skills can create to enhance user experience. Unlike static text responses, widgets can include buttons, forms, progress indicators, and other visual elements that users can interact with. These interactions can trigger events that the skill can respond to, enabling multi-turn conversations with persistent visual state.

```mermaid
graph TD
    subgraph "Client Side"
        User((User)) --> ClientApp["Web Client"]
        ClientApp --> ChatUI["Chat UI"]
        ChatUI --> WidgetRenderer["Widget Renderer"]
        WidgetRenderer --> ReactComponents["React Aurora Components"]
    end
    
    subgraph "Server Side"
        Brain --> SkillExecution["Skill Execution"]
        SkillExecution --> WidgetCreation["Widget Creation"]
        WidgetCreation --> Serialization["Widget Serialization"]
        Serialization --> ClientApp
        
        ClientApp -- "Widget Events" --> EventHandling["Event Handling"]
        EventHandling --> SkillExecution
    end
    
    subgraph "Widget SDK"
        WidgetBaseClass["Widget<T>"]
        WidgetComponentClass["WidgetComponent<T>"]
        AuroraComponents["Aurora Components"]
    end
```

Sources: [bridges/nodejs/src/sdk/widget.ts](), [app/src/js/chatbot.js](), [bridges/nodejs/src/sdk/widget-component.ts]()

## Widget Architecture

The widget system is built on three primary abstractions that work together to create interactive UIs:

1. **Widget**: A class that skills extend to create custom widgets
2. **WidgetComponent**: Base class for individual UI elements 
3. **Aurora Components**: Concrete UI components that extend WidgetComponent

```mermaid
classDiagram
    class Widget {
        +string id
        +string widget
        +wrapperProps
        +params
        +render() WidgetComponent
        #sendUtterance() WidgetEventMethod
        #runSkillAction() WidgetEventMethod
        #content() string
    }
    
    class WidgetComponent {
        +string component
        +string id
        +props
        +events
        -parseEvents() WidgetEvent[]
    }
    
    Widget --* WidgetComponent : creates
    
    WidgetComponent <|-- Button
    WidgetComponent <|-- Form
    WidgetComponent <|-- Text
    WidgetComponent <|-- List
    WidgetComponent <|-- Input
    
    class AuroraComponents {
        <<interface>>
    }
    
    Button --|> AuroraComponents
    Form --|> AuroraComponents
    Text --|> AuroraComponents
    List --|> AuroraComponents
    Input --|> AuroraComponents
```

Sources: [bridges/nodejs/src/sdk/widget.ts](), [bridges/nodejs/src/sdk/widget-component.ts](), [bridges/nodejs/src/sdk/aurora/index.ts]()

### Widget Base Class

The `Widget<T>` class is the foundation for creating custom widgets. Skills extend this class to define how the widget should be rendered and behave.

Key properties and methods:
- `id`: Unique identifier for the widget
- `widget`: Name of the widget (derived from class name)
- `params`: Type-safe parameters passed to the widget
- `render()`: Abstract method that must return a WidgetComponent
- `sendUtterance()`: Helper method to trigger utterances
- `runSkillAction()`: Helper method to execute skill actions
- `content()`: Method to retrieve localized text

Sources: [bridges/nodejs/src/sdk/widget.ts:36-138]()

### Widget Component Class

The `WidgetComponent<T>` class is the base for all UI components. Aurora components extend this class to provide specific UI elements.

Key properties and methods:
- `component`: Name of the component (derived from class name)
- `id`: Unique identifier for the component instance
- `props`: Type-safe properties for the component
- `events`: Array of events supported by the component
- `parseEvents()`: Internal method to extract event handlers

Sources: [bridges/nodejs/src/sdk/widget-component.ts:19-51]()

### Aurora Components

Aurora components are the building blocks for widget UIs. Each extends WidgetComponent to provide specific UI functionality.

Available components include:
- Button
- Card
- Checkbox
- CircularProgress
- Flexbox
- Form
- Icon/IconButton
- Image
- Input
- Link
- List/ListItem/ListHeader
- Radio/RadioGroup
- RangeSlider
- Select/SelectOption
- Status
- Switch
- Tab/TabGroup/TabContent
- Text
- WidgetWrapper

Sources: [bridges/nodejs/src/sdk/aurora/index.ts:1-30]()

## Widget Lifecycle

Widgets follow a specific lifecycle from creation to interaction:

```mermaid
sequenceDiagram
    participant Skill as Skill Code
    participant Widget as Widget Class
    participant Brain as Leon Brain
    participant Client as Web Client
    participant User as User
    
    Skill->>Widget: Create widget instance
    Widget->>Widget: Build component tree
    Skill->>Brain: leon.answer({ widget: myWidget })
    Brain->>Client: Send widget JSON
    Client->>Client: Render widget using React
    User->>Client: Interact with widget
    Client->>Brain: Send event (onClick, onSubmit, etc.)
    Brain->>Skill: Process event
    Skill->>Widget: Create new/updated widget
    Widget->>Brain: Send updated widget
    Brain->>Client: Update widget UI
```

Sources: [bridges/nodejs/src/sdk/leon.ts:107-152](), [app/src/js/chatbot.js:195-242]()

### Widget Creation

Skills create widgets by:
1. Extending the `Widget` class
2. Implementing the `render()` method to return a component tree
3. Passing the widget to `leon.answer()` to send it to the client

Example from the Timer widget:

```typescript
export class TimerWidget extends Widget<Params> {
  constructor(options: WidgetOptions<Params>) {
    super(options)
  }

  public render(): WidgetComponent {
    // Build widget UI
    return new Timer({
      // Component properties
      onEnd: (): WidgetEventMethod => {
        return this.sendUtterance('times_up', {
          from: 'leon'
        })
      }
    })
  }
}
```

Sources: [skills/utilities/timer/src/widgets/timer-widget.ts:13-53](), [skills/utilities/timer/src/actions/set_timer.ts:26-43]()

### Widget Rendering

On the client side, widgets are:
1. Received as JSON in the Leon response
2. Parsed to extract component structure and events
3. Rendered into React components
4. Added to the chat interface

The client maintains a cache of previously rendered widgets to restore them when loading the chat history.

Sources: [app/src/js/chatbot.js:81-162](), [app/src/js/render-aurora-component.js:1-51]()

### Widget Events

Widgets support several event types:
- `onClick`: Triggered when clicking elements
- `onSubmit`: Triggered when submitting forms
- `onChange`: Triggered when input values change
- `onStart`: Triggered when starting processes
- `onEnd`: Triggered when processes complete

When a user interacts with a widget, the event is sent to the server where it can trigger:
1. Sending a new utterance to the chat
2. Running a skill action
3. Other custom behavior defined by the skill

Sources: [bridges/nodejs/src/sdk/widget-component.ts:7-13](), [skills/unknown/widget-playground/src/widgets/playground-test.ts:30-36]()

## Widget Event Methods

Widgets can respond to user interactions through two primary methods:

### 1. SendUtterance

This method simulates a user or Leon saying something, which is processed by the NLU system:

```typescript
protected sendUtterance(
  key: string,
  options?: SendUtteranceOptions
): WidgetEventMethod {
  // Implementation
}
```

### 2. RunSkillAction

This method directly executes a skill action, bypassing NLU processing:

```typescript
protected runSkillAction(
  actionName: string,
  params: Record<string, unknown>
): WidgetEventMethod {
  // Implementation
}
```

Sources: [bridges/nodejs/src/sdk/widget.ts:75-108](), [skills/unknown/widget-playground/src/widgets/playground-test.ts:56-58]()

## Widget Persistence

Widgets can maintain state between sessions or implement persistence through:

1. **Widget IDs**: Each widget has a unique ID that can be used to fetch it later
2. **Memory API**: Skills can store widget data in the Memory system
3. **onFetch Property**: Defines how a widget can be re-fetched later

For example, the Timer widget stores its state in memory:

```typescript
await Promise.all([
  createTimerMemory(timerWidget.id, seconds, interval),
  leon.answer({
    widget: timerWidget,
    key: 'timer_set'
  })
])
```

When checking the timer later, it retrieves this state:

```typescript
const widgetId = getWidgetId()
const timerMemory = widgetId
  ? await getTimerMemoryByWidgetId(widgetId)
  : await getNewestTimerMemory()
```

Sources: [skills/utilities/timer/src/actions/set_timer.ts:37-43](), [skills/utilities/timer/src/actions/check_timer.ts:9-12](), [bridges/nodejs/src/sdk/toolbox.ts:7-13]()

## Widget API Endpoint

Leon provides an API endpoint to fetch widget data:

```
GET /api/v1/fetch-widget?skill_action={domain}:{skill}:{action}&widget_id={id}
```

This endpoint:
1. Loads the specified skill
2. Executes the action (passing the widget ID as an entity)
3. Returns the new widget state

This is used by the client to restore widget state after page reload or when loading chat history.

Sources: [server/src/core/http-server/api/fetch-widget/get.ts:9-126](), [app/src/js/chatbot.js:131-156]()

## Example: Timer Widget

The Timer widget demonstrates a complete widget implementation:

```mermaid
graph TD
    subgraph "Timer Skill"
        SetTimerAction["set_timer.ts"]
        CheckTimerAction["check_timer.ts"]
        CancelTimerAction["cancel_timer.ts"]
        MemoryLib["memory.ts"]
        TimerWidget["timer-widget.ts"]
        TimerComponent["timer.ts (component)"]
    end
    
    User((User)) -- "Set a timer for 5 minutes" --> SetTimerAction
    SetTimerAction --> CreateWidget["Create TimerWidget"]
    CreateWidget --> StoreMemory["Store in Memory"]
    CreateWidget --> DisplayWidget["Display Widget"]
    
    User -- "Check timer" --> CheckTimerAction
    CheckTimerAction --> FetchMemory["Fetch from Memory"]
    FetchMemory --> UpdateWidget["Update Widget"]
    
    User -- "Cancel timer" --> CancelTimerAction
    CancelTimerAction --> DeleteMemory["Delete from Memory"]
    
    TimerWidget --- TimerComponent
    TimerWidget --- MemoryLib
```

Sources: [skills/utilities/timer/src/actions/set_timer.ts](), [skills/utilities/timer/src/actions/check_timer.ts](), [skills/utilities/timer/src/widgets/timer-widget.ts](), [skills/utilities/timer/src/lib/memory.ts]()

### Timer Widget Implementation

1. **Widget Definition**: `TimerWidget` class extends `Widget`
2. **Render Method**: Creates a Timer component with progress tracking
3. **Event Handling**: Defines what happens when the timer ends
4. **Persistence**: Stores timer state in memory
5. **Localization**: Uses widget content keys for text elements

Sources: [skills/utilities/timer/src/widgets/timer-widget.ts:13-53](), [skills/utilities/timer/config/en.json:48-55]()

## Widget Content Localization

Widgets support localized content through the `content()` method and JSON configuration files:

```typescript
// In widget code
totalTimeContent = this.content('total_time', {
  value: totalTime,
  unit: totalTime > 1 ? secondsUnitContent : secondUnitContent
})
```

```json
// In skill config JSON file
"widget_contents": {
  "second_unit": "second",
  "seconds_unit": "seconds",
  "total_time": "Total %value% %unit%",
  "times_up": ["Time's up!", "The timer is up!", "The timer has ended!"]
}
```

This allows widgets to display text in the user's language while maintaining consistent functionality.

Sources: [skills/utilities/timer/src/widgets/timer-widget.ts:24-39](), [skills/utilities/timer/config/en.json:48-55]()

## Creating a Widget

To create a widget for a skill:

1. Create a widget class that extends `Widget`
2. Implement the `render()` method to build your UI
3. Define events and their handlers
4. Send the widget to the client using `leon.answer()`

Here's a simplified example:

```typescript
export class MyWidget extends Widget<MyParams> {
  constructor(options: WidgetOptions<MyParams>) {
    super(options)
  }
  
  public render(): WidgetComponent {
    return new Flexbox({
      children: [
        new Button({
          children: this.content('button_text'),
          onClick: (): WidgetEventMethod => {
            return this.sendUtterance('button_clicked')
          }
        })
      ]
    })
  }
}

// In skill action
await leon.answer({
  widget: new MyWidget({
    params: { /* your params */ }
  }),
  key: 'response_text'
})
```

Sources: [skills/unknown/widget-playground/src/widgets/playground-test.ts:19-106](), [skills/utilities/timer/src/actions/set_timer.ts:26-43]()

## Conclusion

The Widgets System provides a powerful way to extend Leon's capabilities beyond simple text responses. With widgets, skills can create complex, interactive experiences that maintain state between interactions and respond to user inputs in sophisticated ways.

Key takeaways:
- Widgets use a component-based architecture similar to React
- Events allow bidirectional communication between widgets and skills
- Persistence mechanisms keep widget state between sessions
- Localization support enables multilingual widgets
- The system provides a rich set of UI components through Aurora

---

# Page: Skill Examples

# Skill Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridges/python/src/sdk/memory.py](bridges/python/src/sdk/memory.py)
- [skills/games/guess_the_number/config/en.json](skills/games/guess_the_number/config/en.json)
- [skills/games/guess_the_number/src/actions/guess.py](skills/games/guess_the_number/src/actions/guess.py)
- [skills/games/guess_the_number/src/actions/replay.py](skills/games/guess_the_number/src/actions/replay.py)
- [skills/games/guess_the_number/src/actions/setup.py](skills/games/guess_the_number/src/actions/setup.py)
- [skills/games/guess_the_number/src/lib/memory.py](skills/games/guess_the_number/src/lib/memory.py)
- [skills/leon/introduction/skill.json](skills/leon/introduction/skill.json)
- [skills/leon/introduction/src/actions/introduce_leon.py](skills/leon/introduction/src/actions/introduce_leon.py)
- [skills/leon/introduction/src/actions/remember.py](skills/leon/introduction/src/actions/remember.py)
- [skills/leon/introduction/src/lib/memory.py](skills/leon/introduction/src/lib/memory.py)

</details>



This page provides concrete examples of skill implementation in Leon, demonstrating practical patterns for action development, memory management, and skill orchestration. These examples illustrate how the skill system components work together in real scenarios, complementing the theoretical architecture covered in [Skill Architecture](#3.1), [Node.js Bridge](#3.2), [Python Bridge](#3.3), and [Widget System](#3.4).

## Guess the Number Game Skill

The `guess_the_number` skill demonstrates a complete multi-action game implementation with persistent memory, action loops, and conditional flow control.

### Skill Structure

```mermaid
graph TD
    SetupAction["setup.py"] --> GuessAction["guess.py"]
    GuessAction --> ReplayAction["replay.py"]
    ReplayAction --> SetupAction
    
    GameMemory["game memory"] --> SetupAction
    GameMemory --> GuessAction
    GameMemory --> ReplayAction
    
    ConfigEN["config/en.json"] --> SetupAction
    ConfigEN --> GuessAction
    ConfigEN --> ReplayAction
    
    MemoryLib["lib/memory.py"] --> GameMemory
```

**Sources:** [skills/games/guess_the_number/src/actions/setup.py:1-13](), [skills/games/guess_the_number/src/actions/guess.py:1-43](), [skills/games/guess_the_number/src/actions/replay.py:1-34](), [skills/games/guess_the_number/config/en.json:1-53]()

### Action Implementation Flow

The game implements a three-action cycle with memory persistence:

| Action | Purpose | Memory Operations | Next Action |
|--------|---------|-------------------|-------------|
| `setup` | Initialize new game | Create game with random number | `guess` |
| `guess` | Process user guesses | Read/update counter | `replay` (on win) or loop |
| `replay` | Handle game restart | Clear memory or continue | `setup` (restart) or end |

### Setup Action

The `setup` action initializes a new game by generating a random number and storing it in memory:

```python
# skills/games/guess_the_number/src/actions/setup.py
number_to_guess = randint(1, 100)
memory.create_new_game(number_to_guess)
leon.answer({'key': 'ready'})
```

This action uses the `create_new_game()` function from the memory library to persist the game state with a `Game` TypedDict structure containing `number`, `counter`, and `created_at` fields.

**Sources:** [skills/games/guess_the_number/src/actions/setup.py:8-12](), [skills/games/guess_the_number/src/lib/memory.py:14-21]()

### Guess Action with Loop Logic

The `guess` action demonstrates entity extraction, memory access, and conditional response logic:

```mermaid
flowchart TD
    StartGuess["guess action starts"]
    ExtractEntity["Extract number entity"]
    CheckEntity{"Entity found?"}
    ReadMemory["Read game memory"]
    CompareNumbers{"Compare numbers"}
    UpdateCounter["Increment counter"]
    
    AnswerGuessed["Answer: guessed"]
    AnswerSmaller["Answer: smaller"] 
    AnswerBigger["Answer: bigger"]
    AnswerNoEntity["Answer: no speech"]
    
    StartGuess --> ExtractEntity
    ExtractEntity --> CheckEntity
    CheckEntity -->|No| AnswerNoEntity
    CheckEntity -->|Yes| ReadMemory
    ReadMemory --> CompareNumbers
    CompareNumbers --> UpdateCounter
    UpdateCounter -->|Equal| AnswerGuessed
    UpdateCounter -->|Too High| AnswerSmaller
    UpdateCounter -->|Too Low| AnswerBigger
```

**Sources:** [skills/games/guess_the_number/src/actions/guess.py:7-43]()

The action extracts the `number` entity from user input, compares it with the stored target number, and provides appropriate feedback while tracking attempt count.

### Memory Management Pattern

The game skill uses a dedicated memory module that encapsulates game state operations:

```python
# skills/games/guess_the_number/src/lib/memory.py
game_memory = Memory({'name': 'game', 'default_memory': None})

class Game(TypedDict):
    number: int
    counter: int
    created_at: str
```

The memory module provides three key functions: `create_new_game()`, `get_new_game()`, and `set_counter()`, demonstrating encapsulated memory access patterns.

**Sources:** [skills/games/guess_the_number/src/lib/memory.py:1-34]()

### Action Loop Configuration

The skill configuration defines action loops for continuous interaction:

```json
{
  "guess": {
    "type": "logic",
    "loop": {
      "expected_item": {
        "type": "entity",
        "name": "number"
      }
    },
    "next_action": "replay"
  }
}
```

This configuration keeps the `guess` action active until the user wins, then transitions to the `replay` action for game continuation decisions.

**Sources:** [skills/games/guess_the_number/config/en.json:14-23]()

## Leon Introduction Skill

The `introduction` skill demonstrates simpler memory operations and conditional responses based on stored user data.

### Owner Memory Pattern

```mermaid
graph LR
    IntroduceAction["introduce_leon.py"] --> CheckMemory["Check owner memory"]
    CheckMemory -->|Empty| QuestionResponse["Ask for information"]
    CheckMemory -->|Exists| SimpleIntro["Simple introduction"]
    
    RememberAction["remember.py"] --> SaveOwner["Save owner data"]
    SaveOwner --> OwnerMemory["owner.json"]
    OwnerMemory --> CheckMemory
```

**Sources:** [skills/leon/introduction/src/actions/introduce_leon.py:1-15](), [skills/leon/introduction/src/actions/remember.py:1-24]()

### Conditional Response Logic

The `introduce_leon` action checks for existing user data and responds accordingly:

```python
# skills/leon/introduction/src/actions/introduce_leon.py
owner = memory.get_owner()
is_owner_saved = owner is not None

if not is_owner_saved:
    return leon.answer({'key': 'leon_introduction_with_question'})

return leon.answer({'key': 'leon_introduction'})
```

This demonstrates how skills can provide different responses based on memory state, creating personalized interactions.

**Sources:** [skills/leon/introduction/src/actions/introduce_leon.py:6-14]()

### Slot-based Data Extraction

The `remember` action shows how to extract and store slot data from user input:

```python
# skills/leon/introduction/src/actions/remember.py
slots = params['slots']
owner_name = slots['owner_name']['resolution']['value']
owner_birth_date = slots['owner_birth_date']['resolution']['timex']

owner: memory.Owner = {
    'name': owner_name,
    'birth_date': owner_birth_date
}
memory.upsert_owner(owner)
```

This pattern demonstrates structured data extraction from NLU slots and persistence using TypedDict for type safety.

**Sources:** [skills/leon/introduction/src/actions/remember.py:6-16]()

## Memory System Patterns

### Cross-Skill Memory Access

The Python Memory SDK supports accessing memory from other skills using a colon-separated naming convention:

```python
# bridges/python/src/sdk/memory.py
if ':' in self.name and self.name.count(':') == 2:
    self.__is_from_another_skill = True
    domain_name, skill_name, memory_name = self.name.split(':')
    self.memory_path = os.path.join(
        SKILLS_PATH,
        domain_name,
        skill_name,
        'memory',
        memory_name + '.json'
    )
```

This allows skills to read from other skills' memory using the format `domain:skill:memory_name`, enabling skill composition and data sharing.

**Sources:** [bridges/python/src/sdk/memory.py:24-33]()

### Memory Operations Security

The Memory class implements write protection for cross-skill access:

| Operation | Same Skill | Cross-Skill | Behavior |
|-----------|------------|-------------|----------|
| `read()` | ✅ Allowed | ✅ Allowed | Returns data or raises error if not exists |
| `write()` | ✅ Allowed | ❌ Blocked | Raises `ValueError` for cross-skill writes |
| `clear()` | ✅ Allowed | ❌ Blocked | Raises `ValueError` for cross-skill clears |

This security model prevents skills from corrupting other skills' data while allowing read access for composition.

**Sources:** [bridges/python/src/sdk/memory.py:35-76]()

### Memory File Organization

```mermaid
graph TD
    SkillPath["SKILL_PATH"] --> MemoryDir["memory/"]
    MemoryDir --> LocalMemory["skill_memory.json"]
    
    SkillsPath["SKILLS_PATH"] --> DomainDir["domain/"]
    DomainDir --> SkillDir["skill/"]
    SkillDir --> CrossMemory["memory/name.json"]
    
    MemoryClass["Memory class"] --> LocalMemory
    MemoryClass --> CrossMemory
```

Memory files are stored in JSON format within each skill's `memory/` directory, with the Memory class handling path resolution for both local and cross-skill access patterns.

**Sources:** [bridges/python/src/sdk/memory.py:17-33]()

---

# Page: Voice Processing

# Voice Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/data/models/audio/wake_word/embedding.onnx](core/data/models/audio/wake_word/embedding.onnx)
- [tcp_server/settings.json](tcp_server/settings.json)
- [tcp_server/src/lib/asr/api.py](tcp_server/src/lib/asr/api.py)
- [tcp_server/src/lib/constants.py](tcp_server/src/lib/constants.py)
- [tcp_server/src/lib/tcp_server.py](tcp_server/src/lib/tcp_server.py)
- [tcp_server/src/lib/tts/api.py](tcp_server/src/lib/tts/api.py)
- [tcp_server/src/lib/tts/attentions.py](tcp_server/src/lib/tts/attentions.py)
- [tcp_server/src/lib/tts/commons.py](tcp_server/src/lib/tts/commons.py)
- [tcp_server/src/lib/tts/modules.py](tcp_server/src/lib/tts/modules.py)
- [tcp_server/src/lib/utils.py](tcp_server/src/lib/utils.py)
- [tcp_server/src/lib/wake_word/api.py](tcp_server/src/lib/wake_word/api.py)

</details>



This document covers Leon's voice processing capabilities, including speech recognition, text-to-speech synthesis, and wake word detection. The voice processing system enables Leon to interact with users through natural speech, converting spoken input to text and generating audio responses.

For information about the Node.js core server and NLU processing, see [Core System Architecture](#2). For details about the client interface and voice mode, see [Client Application](#5).

## Overview

Leon's voice processing operates through a dedicated Python TCP server that manages three primary audio components: Automatic Speech Recognition (ASR), Text-to-Speech (TTS), and wake word detection. This architecture separates computationally intensive audio processing from the main Node.js server while maintaining real-time communication through TCP sockets.

```mermaid
graph TB
    subgraph "Node.js Core Server"
        Brain["Brain"]
        SocketServer["Socket Server"]
    end
    
    subgraph "Python TCP Server"
        TCPServer["TCPServer"]
        ASR["ASR (Whisper)"]
        TTS["TTS (Neural Models)"]
        WakeWord["WakeWord (OpenWakeWord)"]
        SpaCy["spaCy NLP"]
    end
    
    subgraph "Audio Hardware"
        Microphone["Microphone"]
        Speakers["Speakers"]
    end
    
    Brain --> SocketServer
    SocketServer <--> TCPServer
    TCPServer --> ASR
    TCPServer --> TTS
    TCPServer --> WakeWord
    TCPServer --> SpaCy
    
    ASR <--> Microphone
    TTS --> Speakers
    WakeWord <--> Microphone
```

**Voice Processing System Architecture**

Sources: [tcp_server/src/lib/tcp_server.py:1-266](), [tcp_server/src/lib/asr/api.py:1-218](), [tcp_server/src/lib/tts/api.py:1-200](), [tcp_server/src/lib/wake_word/api.py:1-92]()

## TCP Server Orchestration

The `TCPServer` class serves as the central orchestrator for all voice processing components. It manages initialization, coordinates audio streams, and handles communication with the Node.js core server.

### Server Initialization

The TCP server initializes voice components based on environment variables and configuration settings:

| Component | Environment Variable | Default State |
|-----------|---------------------|---------------|
| TTS | `LEON_TTS` | Enabled |
| ASR | `LEON_STT` | Enabled |
| Wake Word | `LEON_WAKE_WORD` | Enabled |

```mermaid
sequenceDiagram
    participant Core as "Node.js Core"
    participant TCP as "TCPServer"
    participant ASR as "ASR"
    participant TTS as "TTS"
    participant Wake as "WakeWord"
    
    Core->>TCP: Connect via socket
    TCP->>TTS: init_tts()
    TTS->>TCP: Model loaded
    TCP->>ASR: init_asr()
    ASR->>Wake: Initialize wake word
    Wake->>ASR: start_listening()
    TCP->>Core: Ready for commands
```

**TCP Server Initialization Flow**

### Communication Protocol

The TCP server implements a JSON-based message protocol for communication with the Node.js core:

- **Incoming**: Commands from core server (e.g., `tts-synthesize`, `asr-start-recording`)
- **Outgoing**: Status updates and results (e.g., `asr-new-speech`, `tts-audio-streaming`)

Sources: [tcp_server/src/lib/tcp_server.py:27-180](), [tcp_server/src/lib/constants.py:23-31]()

## Speech Recognition (ASR)

Leon uses the Whisper model for automatic speech recognition, implemented through the `faster-whisper` library for optimal performance.

### ASR Architecture

The `ASR` class manages the complete speech recognition pipeline:

```mermaid
graph LR
    AudioStream["Audio Stream"] --> VAD["Voice Activity Detection"]
    VAD --> Buffer["Audio Buffer"]
    Buffer --> Silence["Silence Detection"]
    Silence --> Whisper["Whisper Model"]
    Whisper --> Transcription["Text Output"]
    
    VAD --> Interrupt["interrupt_leon_speech_callback()"]
    Silence --> EndSpeech["end_of_owner_speech_callback()"]
```

**ASR Processing Pipeline**

### Voice Activity Detection

The ASR system uses RMS (Root Mean Square) analysis for voice activity detection:

- **RMS Threshold**: Configurable via `settings.json` (`rms_mic_threshold`)
- **Silence Duration**: Configurable timeout for end-of-speech detection
- **Active Listening Duration**: Maximum time to remain active after Leon speaks

### Model Configuration

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `device` | Processing device (auto/cpu/cuda) | `auto` |
| `compute_type` | Precision type | `float16` (GPU), `int8_float32` (CPU) |
| `beam_size` | Search beam size | `5` |
| `language` | Recognition language | `en` |

Sources: [tcp_server/src/lib/asr/api.py:12-218](), [tcp_server/settings.json:2-7]()

## Text-to-Speech (TTS)

Leon's TTS system uses neural voice synthesis models to generate natural-sounding speech responses.

### TTS Model Architecture

The `TTS` class implements a neural synthesizer based on the SynthesizerTrn model:

```mermaid
graph TB
    TextInput["Text Input"] --> TextProcessor["Text Processing"]
    TextProcessor --> Phonemes["Phoneme Conversion"]
    Phonemes --> BERT["BERT Embeddings"]
    BERT --> Synthesizer["SynthesizerTrn Model"]
    Synthesizer --> Audio["Audio Output"]
    
    SpeakerID["Speaker ID"] --> Synthesizer
    Speed["Speed Control"] --> Synthesizer
```

**TTS Synthesis Pipeline**

### Speaker Support

Leon supports multiple voice styles through speaker embeddings:

- **Primary Speaker**: `EN-Leon-V1_1` (default Leon voice)
- **Future Enhancement**: Planned support for emotional styles (joyful, sad, angry, tired)

### Audio Generation Process

The TTS system processes text through several stages:

1. **Text Normalization**: Clean up punctuation and emojis
2. **Sentence Splitting**: Break text into manageable segments
3. **Phoneme Conversion**: Convert text to phonetic representation
4. **Neural Synthesis**: Generate audio using the trained model
5. **Audio Concatenation**: Combine segments with proper spacing

Sources: [tcp_server/src/lib/tts/api.py:18-200](), [tcp_server/src/lib/tts/models.py](), [tcp_server/src/lib/tts/split_utils.py]()

## Wake Word Detection

Leon implements wake word detection using the OpenWakeWord library to enable hands-free activation.

### Wake Word Implementation

The `WakeWord` class provides continuous listening for the trigger phrase "Hey Leon":

```mermaid
stateDiagram-v2
    [*] --> Listening: start_listening()
    Listening --> Processing: Audio chunk received
    Processing --> Listening: Below threshold
    Processing --> Detected: Above detection_threshold
    Detected --> ASRActive: Trigger ASR
    ASRActive --> [*]: Recording complete
    ASRActive --> Listening: reset_model_state()
```

**Wake Word Detection State Machine**

### Model Configuration

| Setting | Purpose | Default Value |
|---------|---------|---------------|
| `model_file_name` | ONNX model file | `Hey_Leon.onnx` |
| `device` | Processing device | `cpu` |
| `detection_threshold` | Sensitivity threshold | `0.5` |

### Integration with ASR

When a wake word is detected:

1. Wake word detection stops temporarily
2. ASR recording begins automatically
3. User speech is transcribed
4. Wake word detection resumes after processing

Sources: [tcp_server/src/lib/wake_word/api.py:8-92](), [tcp_server/settings.json:12-16]()

## Audio Pipeline Data Flow

The complete voice interaction flow demonstrates how all components work together:

```mermaid
sequenceDiagram
    participant User
    participant Wake as "WakeWord"
    participant ASR as "ASR"
    participant TCP as "TCPServer"
    participant Core as "Node.js Core"
    participant TTS as "TTS"
    
    User->>Wake: "Hey Leon"
    Wake->>TCP: Wake word detected
    TCP->>ASR: start_recording()
    User->>ASR: Spoken command
    ASR->>TCP: asr-new-speech
    TCP->>Core: Speech text
    Core->>TCP: tts-synthesize
    TCP->>TTS: Generate audio
    TTS->>TCP: Audio file path
    TCP->>Core: tts-audio-streaming
    Core->>User: Audio response
    TCP->>Wake: Resume listening
```

**Complete Voice Interaction Flow**

### Audio Stream Management

The system carefully manages shared audio resources:

- **Microphone Access**: Shared between ASR and wake word detection
- **Stream Coordination**: Wake word detection pauses during ASR recording
- **Buffer Management**: Audio buffers are managed to prevent conflicts

### Callback System

The voice processing system uses callbacks for event coordination:

- `interrupt_leon_speech_callback`: Stops Leon's speech when user speaks
- `transcribed_callback`: Delivers speech recognition results
- `end_of_owner_speech_callback`: Signals completion of user utterance
- `active_listening_disabled_callback`: Notifies when listening times out

Sources: [tcp_server/src/lib/tcp_server.py:73-128](), [tcp_server/src/lib/asr/api.py:106-111]()

## Configuration Management

Voice processing configuration is centralized in `settings.json` with device-specific optimizations:

### Configuration Structure

```json
{
  "asr": {
    "rms_mic_threshold": 196,
    "device": "auto",
    "silence_duration": 1,
    "active_listening_duration": 10
  },
  "tts": {
    "model_file_name": "EN-Leon-V1_1-G_600000.pth",
    "device": "auto"
  },
  "wake_word": {
    "model_file_name": "Hey_Leon.onnx", 
    "device": "cpu",
    "detection_threshold": 0.5
  }
}
```

### Device Detection

The system automatically selects optimal processing devices:

- **CUDA**: Used when available for TTS and ASR
- **MPS**: Apple Metal Performance Shaders (with limitations)
- **CPU**: Fallback for all components

### Platform Optimizations

| Platform | TTS Device | ASR Compute Type | Notes |
|----------|------------|------------------|-------|
| CUDA GPU | `cuda` | `float16` | Optimal performance |
| Apple Silicon | `cpu` | `int8_float32` | MPS disabled due to memory leaks |
| CPU Only | `cpu` | `int8_float32` | Multi-threaded processing |

Sources: [tcp_server/settings.json:1-17](), [tcp_server/src/lib/utils.py:20-36](), [tcp_server/src/lib/constants.py:1-32]()

---

# Page: TCP Server Architecture

# TCP Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/data/models/audio/wake_word/embedding.onnx](core/data/models/audio/wake_word/embedding.onnx)
- [tcp_server/settings.json](tcp_server/settings.json)
- [tcp_server/src/lib/asr/api.py](tcp_server/src/lib/asr/api.py)
- [tcp_server/src/lib/constants.py](tcp_server/src/lib/constants.py)
- [tcp_server/src/lib/tcp_server.py](tcp_server/src/lib/tcp_server.py)
- [tcp_server/src/lib/tts/api.py](tcp_server/src/lib/tts/api.py)
- [tcp_server/src/lib/tts/attentions.py](tcp_server/src/lib/tts/attentions.py)
- [tcp_server/src/lib/tts/commons.py](tcp_server/src/lib/tts/commons.py)
- [tcp_server/src/lib/tts/modules.py](tcp_server/src/lib/tts/modules.py)
- [tcp_server/src/lib/utils.py](tcp_server/src/lib/utils.py)
- [tcp_server/src/lib/wake_word/api.py](tcp_server/src/lib/wake_word/api.py)

</details>



## Purpose and Scope

The TCP Server Architecture is Leon's Python-based audio processing hub that orchestrates speech recognition, text-to-speech synthesis, and wake word detection. This system operates as a separate process from the main Node.js core, communicating via TCP sockets to provide real-time voice interaction capabilities.

For HTTP and WebSocket server architecture, see [HTTP & Socket Servers](#2.2). For speech processing provider abstractions, see [Speech Processing](#4.2).

## Architecture Overview

The TCP server implements a centralized audio processing architecture where a single Python process manages multiple AI models and coordinates their interactions. The system follows an event-driven communication pattern with the Node.js core server.

### System Components

```mermaid
graph TB
    subgraph "TCP Server Process"
        TCPServer["TCPServer<br/>(tcp_server.py)"]
        ASR["ASR<br/>(asr/api.py)"]
        TTS["TTS<br/>(tts/api.py)"]
        WakeWord["WakeWord<br/>(wake_word/api.py)"]
        NLP["spaCy NLP<br/>(lib/nlp.py)"]
    end
    
    subgraph "AI Models"
        WhisperModel["Whisper Model<br/>(faster-whisper)"]
        TTSModel["TTS Neural Model<br/>(SynthesizerTrn)"]
        WakeWordModel["OpenWakeWord Model<br/>(*.onnx)"]
        SpaCyModel["spaCy Models<br/>(EN/FR)"]
    end
    
    subgraph "Node.js Core"
        Brain["Brain Core"]
        SocketServer["Socket Server"]
    end
    
    TCPServer <--> Brain
    TCPServer --> ASR
    TCPServer --> TTS
    TCPServer --> NLP
    ASR --> WakeWord
    ASR --> WhisperModel
    TTS --> TTSModel
    WakeWord --> WakeWordModel
    NLP --> SpaCyModel
    
    Brain <--> SocketServer
```

Sources: [tcp_server/src/lib/tcp_server.py:27-266](), [tcp_server/src/lib/asr/api.py:12-218](), [tcp_server/src/lib/tts/api.py:18-200](), [tcp_server/src/lib/wake_word/api.py:8-92]()

## Core Components

### TCPServer Class

The `TCPServer` class serves as the main orchestrator for all audio processing operations. It manages TCP connections, initializes AI components, and routes messages between the Node.js core and various audio processing modules.

```mermaid
graph LR
    subgraph "TCPServer Methods"
        init["init()"]
        init_tts["init_tts()"]
        init_asr["init_asr()"]
        send_tcp_message["send_tcp_message()"]
        get_spacy_entities["get_spacy_entities()"]
        asr_start_recording["asr_start_recording()"]
        tts_synthesize["tts_synthesize()"]
        leon_speech_audio_ended["leon_speech_audio_ended()"]
    end
    
    subgraph "Component Instances"
        tts_instance["self.tts: TTS"]
        asr_instance["self.asr: ASR"]
        wake_word_instance["self.wake_word: WakeWord"]
        tcp_socket["self.tcp_socket"]
        conn["self.conn"]
    end
    
    init --> init_tts
    init --> init_asr
    init_tts --> tts_instance
    init_asr --> asr_instance
    init_asr --> wake_word_instance
    send_tcp_message --> tcp_socket
    send_tcp_message --> conn
```

Sources: [tcp_server/src/lib/tcp_server.py:27-38](), [tcp_server/src/lib/tcp_server.py:130-180]()

### ASR (Automatic Speech Recognition)

The `ASR` class handles real-time speech recognition using the Whisper model. It manages voice activity detection, audio buffering, and transcription with support for wake word integration.

| Property | Description | Configuration Source |
|----------|-------------|---------------------|
| `model` | WhisperModel instance | [tcp_server/src/lib/asr/api.py:94]() |
| `device` | Processing device (auto/cpu/cuda) | [tcp_server/settings.json:4]() |
| `rms_threshold` | Voice activity threshold | [tcp_server/settings.json:3]() |
| `silence_duration` | Silence detection time | [tcp_server/settings.json:5]() |
| `active_listening_duration` | Listening timeout | [tcp_server/settings.json:6]() |

### Voice Activity Detection Pipeline

```mermaid
sequenceDiagram
    participant MIC as "Microphone"
    participant ASR as "ASR.start_recording()"
    participant VAD as "Voice Activity Detection"
    participant WHISPER as "WhisperModel"
    participant TCP as "TCPServer"
    
    MIC->>ASR: "Audio frames (1024 samples)"
    ASR->>VAD: "Calculate RMS"
    
    alt RMS >= threshold
        VAD->>ASR: "Voice detected"
        ASR->>TCP: "interrupt_leon_speech_callback()"
        ASR->>ASR: "Append to buffer"
    else RMS < threshold
        VAD->>ASR: "Silence detected"
        ASR->>ASR: "Increment silence_frames_count"
        
        alt Silence threshold reached
            ASR->>WHISPER: "Transcribe buffered audio"
            WHISPER->>ASR: "Transcription text"
            ASR->>TCP: "transcribed_callback(text)"
            ASR->>TCP: "end_of_owner_speech_callback(text)"
        end
    end
```

Sources: [tcp_server/src/lib/asr/api.py:112-185](), [tcp_server/src/lib/asr/api.py:126-182]()

### TTS (Text-to-Speech)

The `TTS` class synthesizes speech using neural voice models. It supports multiple speakers and handles text preprocessing for natural-sounding output.

```mermaid
graph TB
    subgraph "TTS Pipeline"
        input["Text Input"]
        preprocess["Text Preprocessing<br/>(format speech)"]
        split["Sentence Splitting<br/>(split_sentence)"]
        synthesis["Neural Synthesis<br/>(SynthesizerTrn.infer)"]
        output["Audio File Output"]
    end
    
    subgraph "TTS Configuration"
        speaker_id["Speaker ID<br/>(EN-Leon-V1_1)"]
        device["Device<br/>(auto/cpu/cuda/mps)"]
        model_path["Model Path<br/>(*.pth file)"]
        config_path["Config Path<br/>(config.json)"]
    end
    
    input --> preprocess
    preprocess --> split
    split --> synthesis
    synthesis --> output
    
    speaker_id --> synthesis
    device --> synthesis
    model_path --> synthesis
    config_path --> synthesis
```

Sources: [tcp_server/src/lib/tts/api.py:171-196](), [tcp_server/src/lib/tts/api.py:111-165](), [tcp_server/src/lib/tcp_server.py:206-248]()

### Wake Word Detection

The `WakeWord` class provides always-listening capabilities using OpenWakeWord models. It integrates seamlessly with ASR to transition from passive listening to active speech recognition.

```mermaid
stateDiagram-v2
    [*] --> Listening: "start_listening()"
    
    Listening --> Listening: "audio < threshold"
    Listening --> Detected: "prediction > detection_threshold"
    Listening --> Error: "Exception"
    
    Detected --> Recording: "asr.start_recording()"
    Recording --> Listening: "asr.stop_recording()"
    
    Error --> [*]
```

Sources: [tcp_server/src/lib/wake_word/api.py:53-83](), [tcp_server/src/lib/wake_word/api.py:28-44]()

## Communication Protocol

The TCP server implements a JSON-based message protocol for communication with the Node.js core. Messages follow a standardized topic-data structure.

### Message Topics and Handlers

| Topic | Handler Method | Purpose |
|-------|----------------|---------|
| `get-spacy-entities` | `get_spacy_entities()` | Extract named entities |
| `asr-start-recording` | `asr_start_recording()` | Begin speech recording |
| `tts-synthesize` | `tts_synthesize()` | Generate speech audio |
| `leon-speech-audio-ended` | `leon_speech_audio_ended()` | Update listening duration |

### Message Flow

```mermaid
sequenceDiagram
    participant CORE as "Node.js Core"
    participant TCP as "TCPServer"
    participant ASR as "ASR Component"
    participant TTS as "TTS Component"
    
    CORE->>TCP: "{'topic': 'asr-start-recording', 'data': {}}"
    TCP->>ASR: "start_recording()"
    ASR->>TCP: "Voice activity detected"
    TCP->>CORE: "{'topic': 'asr-new-speech', 'data': {'text': '...'}}"
    
    CORE->>TCP: "{'topic': 'tts-synthesize', 'data': 'Hello world'}"
    TCP->>TTS: "tts_to_file()"
    TTS->>TCP: "Audio file path"
    TCP->>CORE: "{'topic': 'tts-audio-streaming', 'data': {'outputPath': '...'}}"
```

Sources: [tcp_server/src/lib/tcp_server.py:158-176](), [tcp_server/src/lib/tcp_server.py:43-48]()

## Configuration System

The TCP server uses a centralized configuration system that manages device settings, model parameters, and processing thresholds.

### Settings Structure

```mermaid
graph LR
    subgraph "settings.json"
        asr_config["asr:<br/>rms_mic_threshold: 196<br/>device: 'auto'<br/>silence_duration: 1<br/>active_listening_duration: 10"]
        tts_config["tts:<br/>model_file_name: 'EN-Leon-V1_1-G_600000.pth'<br/>device: 'auto'"]
        wake_word_config["wake_word:<br/>model_file_name: 'Hey_Leon.onnx'<br/>device: 'cpu'<br/>detection_threshold: 0.5"]
    end
    
    subgraph "Constants"
        paths["Model Paths:<br/>ASR_MODEL_PATH<br/>TTS_MODEL_FOLDER_PATH<br/>WAKE_WORD_MODEL_FOLDER_PATH"]
        flags["Feature Flags:<br/>IS_ASR_ENABLED<br/>IS_TTS_ENABLED<br/>IS_WAKE_WORD_ENABLED"]
    end
    
    asr_config --> paths
    tts_config --> paths
    wake_word_config --> paths
    paths --> flags
```

Sources: [tcp_server/settings.json:1-17](), [tcp_server/src/lib/constants.py:14-32](), [tcp_server/src/lib/utils.py:32-36]()

## Audio Processing Pipeline

The complete audio processing pipeline coordinates multiple components to provide seamless voice interaction.

### End-to-End Flow

```mermaid
flowchart TD
    subgraph "Input"
        MIC["Microphone Input"]
        WAKE["Wake Word: 'Hey Leon'"]
    end
    
    subgraph "Detection Phase"
        WWD["WakeWord.start_listening()"]
        DETECT["prediction > threshold"]
    end
    
    subgraph "Recognition Phase"
        ASR_START["ASR.start_recording()"]
        VAD["Voice Activity Detection"]
        TRANSCRIBE["WhisperModel.transcribe()"]
    end
    
    subgraph "Processing Phase"
        ENTITIES["get_spacy_entities()"]
        CORE_PROCESS["Node.js Core Processing"]
        TTS_SYNTH["TTS.tts_to_file()"]
    end
    
    subgraph "Output"
        AUDIO_OUT["Audio Output"]
        DURATION["leon_speech_audio_ended()"]
    end
    
    MIC --> WWD
    WAKE --> WWD
    WWD --> DETECT
    DETECT --> ASR_START
    ASR_START --> VAD
    VAD --> TRANSCRIBE
    TRANSCRIBE --> ENTITIES
    ENTITIES --> CORE_PROCESS
    CORE_PROCESS --> TTS_SYNTH
    TTS_SYNTH --> AUDIO_OUT
    AUDIO_OUT --> DURATION
    DURATION --> WWD
```

Sources: [tcp_server/src/lib/tcp_server.py:113-129](), [tcp_server/src/lib/asr/api.py:112-185](), [tcp_server/src/lib/wake_word/api.py:53-83](), [tcp_server/src/lib/tcp_server.py:181-189]()

---

# Page: Speech Processing

# Speech Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/data/models/audio/wake_word/embedding.onnx](core/data/models/audio/wake_word/embedding.onnx)
- [server/src/core/index.ts](server/src/core/index.ts)
- [server/src/core/llm-manager/llm-provider.ts](server/src/core/llm-manager/llm-provider.ts)
- [server/src/core/llm-manager/llm-providers/groq-llm-provider.ts](server/src/core/llm-manager/llm-providers/groq-llm-provider.ts)
- [server/src/core/llm-manager/llm-providers/local-llm-provider.ts](server/src/core/llm-manager/llm-providers/local-llm-provider.ts)
- [server/src/core/llm-manager/persona.ts](server/src/core/llm-manager/persona.ts)
- [server/src/core/stt/stt.ts](server/src/core/stt/stt.ts)
- [server/src/core/tcp-client.ts](server/src/core/tcp-client.ts)
- [server/src/core/tts/tts.ts](server/src/core/tts/tts.ts)
- [server/src/helpers/skill-domain-helper.ts](server/src/helpers/skill-domain-helper.ts)
- [tcp_server/settings.json](tcp_server/settings.json)
- [tcp_server/src/lib/asr/api.py](tcp_server/src/lib/asr/api.py)
- [tcp_server/src/lib/constants.py](tcp_server/src/lib/constants.py)
- [tcp_server/src/lib/tcp_server.py](tcp_server/src/lib/tcp_server.py)
- [tcp_server/src/lib/tts/api.py](tcp_server/src/lib/tts/api.py)
- [tcp_server/src/lib/tts/attentions.py](tcp_server/src/lib/tts/attentions.py)
- [tcp_server/src/lib/tts/commons.py](tcp_server/src/lib/tts/commons.py)
- [tcp_server/src/lib/tts/modules.py](tcp_server/src/lib/tts/modules.py)
- [tcp_server/src/lib/utils.py](tcp_server/src/lib/utils.py)
- [tcp_server/src/lib/wake_word/api.py](tcp_server/src/lib/wake_word/api.py)

</details>



This document covers Leon's speech processing capabilities, including Speech-to-Text (STT), Text-to-Speech (TTS), voice activity detection, and audio processing pipelines. Leon's speech processing operates through a Python TCP server that handles neural models and audio processing, with provider abstractions supporting multiple STT/TTS services.

For information about the TCP server architecture that orchestrates these components, see [TCP Server Architecture](#4.1). For details about the client-side voice interface, see [Client Application](#5).

## Architecture Overview

Leon's speech processing system operates through a distributed architecture where a Python TCP server handles computationally intensive audio processing while the Node.js server manages provider abstractions and client communication.

```mermaid
graph TB
    subgraph "Node.js Server"
        STT["STT Class<br/>stt/stt.ts"]
        TTS_Manager["TTS Class<br/>tts/tts.ts"]
        TCP_Client["TCPClient<br/>tcp-client.ts"]
    end
    
    subgraph "Python TCP Server"
        TCP_Server["TCPServer<br/>tcp_server.py"]
        ASR_Engine["ASR Class<br/>asr/api.py"]
        TTS_Engine["TTS Class<br/>tts/api.py"]
        Wake_Word["WakeWord Class<br/>wake_word/api.py"]
    end
    
    subgraph "Audio Models"
        Whisper["WhisperModel<br/>ASR Models"]
        Neural_TTS["SynthesizerTrn<br/>TTS Models"]
        OpenWake["OpenWakeWord<br/>Wake Models"]
    end
    
    subgraph "Audio Hardware"
        Microphone["Microphone Input"]
        Speakers["Audio Output"]
    end
    
    STT --> TCP_Client
    TTS_Manager --> TCP_Client
    TCP_Client <--> TCP_Server
    
    TCP_Server --> ASR_Engine
    TCP_Server --> TTS_Engine
    TCP_Server --> Wake_Word
    
    ASR_Engine --> Whisper
    TTS_Engine --> Neural_TTS
    Wake_Word --> OpenWake
    
    ASR_Engine <--> Microphone
    TTS_Engine --> Speakers
    Wake_Word <--> Microphone
```

Sources: [tcp_server/src/lib/tcp_server.py:27-266](), [server/src/core/stt/stt.ts:19-153](), [server/src/core/tts/tts.ts:27-193](), [tcp_server/src/lib/asr/api.py:12-218](), [tcp_server/src/lib/tts/api.py:18-200]()

## Speech-to-Text Processing

Leon's STT system uses a two-tier architecture with provider abstraction on the Node.js side and Whisper-based ASR processing on the Python side for local speech recognition.

### STT Provider System

The Node.js `STT` class manages multiple speech recognition providers through a plugin system:

```mermaid
graph TD
    STT_Class["STT Class"]
    STT_Class --> Local_Parser["Local STT Parser"]
    STT_Class --> Google_Parser["GoogleCloudSTT Parser"] 
    STT_Class --> Watson_Parser["WatsonSTT Parser"]
    STT_Class --> Coqui_Parser["CoquiSTT Parser"]
    
    Local_Parser --> TCP_Communication["TCP Communication"]
    TCP_Communication --> ASR_Engine["ASR Engine"]
    
    STT_Class --> transcribe["transcribe()"]
    STT_Class --> forward["forward()"]
    STT_Class --> deleteAudios["deleteAudios()"]
```

The STT system initializes providers dynamically based on the `STT_PROVIDER` configuration and handles audio file transcription and real-time streaming.

Sources: [server/src/core/stt/stt.ts:12-25](), [server/src/core/stt/stt.ts:44-95]()

### ASR Engine Implementation

The Python `ASR` class provides the core speech recognition functionality using Faster Whisper:

```mermaid
graph TD
    ASR_Init["ASR.__init__()"] --> Model_Load["WhisperModel Loading"]
    Model_Load --> Device_Setup["Device Selection<br/>(CPU/CUDA/MPS)"]
    Device_Setup --> Mic_Stream["Microphone Stream Setup"]
    
    Start_Recording["start_recording()"] --> Voice_Detection["Voice Activity Detection"]
    Voice_Detection --> RMS_Check["RMS Threshold Check"]
    RMS_Check --> Buffer_Audio["Audio Buffer Management"]
    Buffer_Audio --> Silence_Detection["Silence Detection"]
    Silence_Detection --> Transcribe_Audio["Whisper Transcription"]
    Transcribe_Audio --> Callback["transcribed_callback()"]
    
    Callback --> TCP_Send["Send to TCP Client"]
    TCP_Send --> STT_Forward["STT.forward()"]
```

The ASR engine handles voice activity detection using RMS (Root Mean Square) energy thresholds and manages silence detection for utterance segmentation.

Sources: [tcp_server/src/lib/asr/api.py:22-100](), [tcp_server/src/lib/asr/api.py:112-185]()

### Voice Activity Detection

Voice activity detection operates through configurable RMS thresholds and silence duration parameters:

| Parameter | Setting Key | Default | Description |
|-----------|-------------|---------|-------------|
| RMS Threshold | `asr.rms_mic_threshold` | 196 | Minimum audio energy for voice detection |
| Silence Duration | `asr.silence_duration` | 1s | Silence time before utterance completion |
| Active Listening Duration | `asr.active_listening_duration` | 10s | Maximum continuous listening time |

Sources: [tcp_server/settings.json:2-7](), [tcp_server/src/lib/asr/api.py:69-77]()

## Text-to-Speech Processing

Leon's TTS system provides neural voice synthesis through custom trained models with speaker-specific voice characteristics and emotional variation support.

### TTS Provider Architecture

The Node.js `TTS` class manages speech synthesis providers and queuing:

```mermaid
graph TD
    TTS_Manager["TTS Class"] --> Provider_Init["Provider Initialization"]
    Provider_Init --> Local_TTS["Local TTS Synthesizer"]
    Provider_Init --> Cloud_TTS["Cloud TTS Providers"]
    
    TTS_Manager --> Speech_Queue["speeches: Speech[]"]
    Speech_Queue --> add["add(text, isFinalAnswer)"]
    add --> forward["forward(speech)"]
    forward --> Synthesizer["synthesizer.synthesize()"]
    
    Synthesizer --> Audio_File["Audio File Generation"]
    Audio_File --> Socket_Emit["SOCKET_SERVER.emit()"]
    Socket_Emit --> Client_Playback["Client Audio Playback"]
```

The TTS manager maintains a speech queue to handle multiple synthesis requests and coordinates with the socket server for audio delivery.

Sources: [server/src/core/tts/tts.ts:27-43](), [server/src/core/tts/tts.ts:169-192]()

### Neural TTS Engine

The Python `TTS` class implements neural speech synthesis using a custom SynthesizerTrn model:

```mermaid
graph TD
    TTS_Init["TTS.__init__()"] --> Model_Load["Load SynthesizerTrn Model"]
    Model_Load --> Config_Load["Load HParams Config"]
    Config_Load --> Speaker_Setup["Speaker ID Mapping"]
    Speaker_Setup --> Device_Config["Device Configuration"]
    
    tts_synthesize["tts_synthesize()"] --> Text_Preprocessing["Text Preprocessing"]
    Text_Preprocessing --> Emoji_Cleanup["Emoji Removal"]
    Emoji_Cleanup --> Punctuation_Fix["Punctuation Normalization"]
    Punctuation_Fix --> Speaker_Select["Speaker Selection"]
    Speaker_Select --> Neural_Synthesis["Neural Audio Generation"]
    Neural_Synthesis --> Audio_Output["WAV File Output"]
```

The neural TTS engine preprocesses text by removing emojis, normalizing punctuation, and applying speaker-specific voice characteristics through the trained model.

Sources: [tcp_server/src/lib/tts/api.py:18-92](), [tcp_server/src/lib/tcp_server.py:206-248]()

### Voice Model Configuration

Leon's TTS system supports multiple speakers and voice styles:

| Component | Configuration | Description |
|-----------|---------------|-------------|
| Model File | `tts.model_file_name` | EN-Leon-V1_1-G_600000.pth |
| Speaker ID | `EN-Leon-V1_1` | Primary Leon voice character |
| Device | `tts.device` | Processing device (auto/cpu/cuda/mps) |
| Speed Control | `speed` parameter | Voice playback rate adjustment |

Future voice style variations are planned for emotional states (joyful, sad, angry, tired) through additional speaker models.

Sources: [tcp_server/settings.json:8-11](), [tcp_server/src/lib/tcp_server.py:218-240]()

## Wake Word Detection

Leon implements always-on wake word detection using OpenWakeWord for hands-free voice activation with the phrase "Hey Leon".

### Wake Word Integration

```mermaid
graph TD
    Wake_Init["WakeWord.__init__()"] --> Model_Setup["OpenWakeWord Model Setup"]
    Model_Setup --> Melspec_Load["Melspectrogram Model"]
    Melspec_Load --> Embedding_Load["Embedding Model"]
    Embedding_Load --> Custom_Model["Hey_Leon.onnx Model"]
    
    start_listening["start_listening()"] --> Audio_Capture["Continuous Audio Capture"]
    Audio_Capture --> Model_Predict["model.predict()"]
    Model_Predict --> Threshold_Check["Detection Threshold Check"]
    Threshold_Check --> Wake_Detected["Wake Word Detected"]
    Wake_Detected --> ASR_Trigger["ASR Recording Start"]
    
    ASR_Trigger --> stop_listening["stop_listening()"]
    stop_listening --> reset_model_state["reset_model_state()"]
```

The wake word system continuously monitors audio input and triggers ASR recording when detection confidence exceeds the configured threshold.

Sources: [tcp_server/src/lib/wake_word/api.py:8-45](), [tcp_server/src/lib/wake_word/api.py:53-83]()

### Wake Word Configuration

| Parameter | Setting | Value | Description |
|-----------|---------|-------|-------------|
| Model File | `wake_word.model_file_name` | Hey_Leon.onnx | Custom trained wake word model |
| Device | `wake_word.device` | cpu | Processing device for wake word detection |
| Threshold | `wake_word.detection_threshold` | 0.5 | Minimum confidence for activation |

Sources: [tcp_server/settings.json:12-16](), [tcp_server/src/lib/wake_word/api.py:9-18]()

## Audio Processing Pipeline

Leon's audio processing pipeline manages the complete flow from microphone input through voice activity detection to speech recognition and synthesis.

### Audio Stream Management

```mermaid
graph TD
    Mic_Stream["Microphone Stream"] --> Audio_Buffer["Audio Buffer<br/>(bytearray)"]
    Audio_Buffer --> RMS_Analysis["RMS Energy Analysis"]
    RMS_Analysis --> Voice_Check{"Voice Activity?"}
    
    Voice_Check -->|Yes| Voice_Detected["is_voice_activity_detected = True"]
    Voice_Check -->|No| Silence_Count["silence_frames_count++"]
    
    Voice_Detected --> Buffer_Extend["buffer.extend(data)"]
    Buffer_Extend --> Interrupt_Callback["interrupt_leon_speech_callback()"]
    
    Silence_Count --> Silence_Threshold{"Silence Threshold<br/>Reached?"}
    Silence_Threshold -->|Yes| Process_Buffer["Process Audio Buffer"]
    Silence_Threshold -->|No| Continue_Recording["Continue Recording"]
    
    Process_Buffer --> Whisper_Transcribe["Whisper Transcription"]
    Whisper_Transcribe --> Text_Output["Transcribed Text"]
```

The audio pipeline uses frame-based processing with configurable silence detection and voice activity thresholds for optimal speech segmentation.

Sources: [tcp_server/src/lib/asr/api.py:126-182]()

### Energy-Based Voice Detection

Voice activity detection relies on RMS energy calculation with adaptive thresholds:

```python
# Voice activity detection logic
rms = audioop.rms(data, 2)  # width=2 for paInt16 format
if rms >= self.rms_threshold:
    if not self.is_voice_activity_detected:
        self.is_active_listening_enabled = True
        self.is_voice_activity_detected = True
```

The system maintains state for voice activity, active listening duration, and silence frame counting to optimize speech processing accuracy.

Sources: [tcp_server/src/lib/asr/api.py:130-142]()

## Provider Abstraction System

Leon supports multiple STT and TTS providers through a unified abstraction layer that allows switching between local and cloud-based services.

### STT Provider Mapping

```mermaid
graph TD
    STT_Provider["STT_PROVIDER Config"] --> Provider_Check{"Provider Type"}
    Provider_Check -->|Local| Local_STT["Local STT Parser"]
    Provider_Check -->|GoogleCloudSTT| Google_STT["Google Cloud STT Parser"]
    Provider_Check -->|WatsonSTT| Watson_STT["Watson STT Parser"] 
    Provider_Check -->|CoquiSTT| Coqui_STT["Coqui STT Parser"]
    
    Local_STT --> TCP_ASR["TCP ASR Engine"]
    Google_STT --> Cloud_API["Google Cloud API"]
    Watson_STT --> Watson_API["Watson API"]
    Coqui_STT --> Coqui_Engine["Coqui Engine"]
```

The provider system uses dynamic imports to load the appropriate parser based on configuration, enabling flexible deployment scenarios.

Sources: [server/src/core/stt/stt.ts:12-17](), [server/src/core/stt/stt.ts:75-85]()

### TTS Provider Configuration

```mermaid
graph TD
    TTS_Provider["TTS_PROVIDER Config"] --> TTS_Check{"Provider Type"}
    TTS_Check -->|Local| Local_TTS["Local TTS Synthesizer"]
    TTS_Check -->|GoogleCloudTTS| Google_TTS["Google Cloud TTS"]
    TTS_Check -->|WatsonTTS| Watson_TTS["Watson TTS"]
    TTS_Check -->|AmazonPolly| Polly_TTS["Amazon Polly"]
    TTS_Check -->|Flite| Flite_TTS["Flite TTS"]
    
    Local_TTS --> Neural_Engine["Neural TTS Engine"]
    Google_TTS --> Google_API["Google Cloud API"]
    Watson_TTS --> Watson_API["Watson API"]
    Polly_TTS --> AWS_API["AWS Polly API"]
    Flite_TTS --> Flite_Engine["Flite Engine"]
```

Each TTS provider implements a common synthesizer interface with provider-specific initialization and synthesis methods.

Sources: [server/src/core/tts/tts.ts:19-25](), [server/src/core/tts/tts.ts:81-94]()

## Configuration and Settings

Leon's speech processing system uses a centralized configuration approach with environment variables and JSON settings for fine-tuning audio processing parameters.

### Core Settings Configuration

The speech processing configuration is managed through `tcp_server/settings.json`:

```json
{
  "asr": {
    "rms_mic_threshold": 196,
    "device": "auto", 
    "silence_duration": 1,
    "active_listening_duration": 10
  },
  "tts": {
    "model_file_name": "EN-Leon-V1_1-G_600000.pth",
    "device": "auto"
  },
  "wake_word": {
    "model_file_name": "Hey_Leon.onnx",
    "device": "cpu",
    "detection_threshold": 0.5
  }
}
```

### Environment Variable Controls

Speech processing components are controlled through environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `LEON_STT` | true | Enable/disable speech-to-text processing |
| `LEON_TTS` | true | Enable/disable text-to-speech synthesis |
| `LEON_WAKE_WORD` | true | Enable/disable wake word detection |

### Device and Model Configuration

Leon automatically detects available hardware acceleration and configures processing devices:

- **ASR Device Selection**: Automatically chooses CUDA > CPU with fallback support
- **TTS Device Selection**: Supports CUDA, MPS (Metal), and CPU with automatic selection
- **Wake Word Processing**: Primarily uses CPU for consistent low-power operation
- **Model Paths**: Configurable paths for ASR, TTS, and wake word models

Sources: [tcp_server/settings.json:1-17](), [tcp_server/src/lib/constants.py:23-31](), [tcp_server/src/lib/asr/api.py:25-44](), [tcp_server/src/lib/tts/api.py:31-52]()

---

# Page: Client Application

# Client Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/css/style.scss](app/src/css/style.scss)
- [app/src/index.html](app/src/index.html)
- [app/src/js/chatbot.js](app/src/js/chatbot.js)
- [app/src/js/client.js](app/src/js/client.js)
- [app/src/js/constants.js](app/src/js/constants.js)
- [app/src/js/main.js](app/src/js/main.js)
- [app/vite.config.js](app/vite.config.js)
- [bridges/nodejs/src/sdk/toolbox.ts](bridges/nodejs/src/sdk/toolbox.ts)
- [core/skills-endpoints.json](core/skills-endpoints.json)
- [server/src/core/http-server/api/fetch-widget/get.ts](server/src/core/http-server/api/fetch-widget/get.ts)
- [skills/unknown/widget-playground/src/actions/run.ts](skills/unknown/widget-playground/src/actions/run.ts)
- [skills/utilities/timer/config/en.json](skills/utilities/timer/config/en.json)
- [skills/utilities/timer/src/actions/check_timer.ts](skills/utilities/timer/src/actions/check_timer.ts)
- [skills/utilities/timer/src/actions/set_timer.ts](skills/utilities/timer/src/actions/set_timer.ts)
- [skills/utilities/timer/src/lib/memory.ts](skills/utilities/timer/src/lib/memory.ts)
- [skills/utilities/timer/src/widgets/timer-widget.ts](skills/utilities/timer/src/widgets/timer-widget.ts)

</details>



This document provides a technical overview of Leon's web-based client application, which serves as the primary user interface for interacting with Leon AI. The client application provides a chat interface with support for both text and voice interaction, as well as dynamic widget rendering for rich, interactive responses.

For information about the server components that power Leon, see [Core System](#2) and its subpages.

## Architecture Overview

The client application is a single-page web application built with HTML, CSS, and JavaScript. It communicates with the Leon server through WebSockets (Socket.io) for real-time events and HTTP APIs for skill-specific interactions.

### Client Application Components

```mermaid
graph TD
    User((User)) <--> ClientApp[Client Application]
    ClientApp -- "socket.io" --> SocketServer[Socket Server]
    ClientApp -- "HTTP APIs" --> HTTPServer[HTTP API Server]
    
    subgraph "Client App Components"
        ClientClass["Client class\n(app controller)"]
        ChatbotClass["Chatbot class\n(UI renderer)"]
        VoiceEnergyClass["VoiceEnergy class\n(voice visualization)"]
        
        ClientClass --> ChatbotClass
        ClientClass --> VoiceEnergyClass
    end
    
    subgraph "Server Components"
        SocketServer --> Brain["Brain"]
        HTTPServer --> Brain
        Brain --> Skills["Skill Execution"]
    end
```

Sources: [app/src/js/client.js](), [app/src/js/chatbot.js](), [app/src/js/main.js]()

### Key Components

1. **Client Class**: Central controller that:
   - Manages WebSocket communication with the server
   - Orchestrates UI components
   - Handles speech recognition and synthesis
   - Manages application state

2. **Chatbot Class**: Manages the chat interface:
   - Creates and displays message bubbles
   - Handles widget rendering
   - Manages conversation history storage
   - Controls typing indicators

3. **VoiceEnergy Class**: Visualizes voice interaction:
   - Displays the voice energy visualization
   - Indicates the current voice state (listening, processing, talking)

## Communication Flow

The client communicates with the Leon server primarily through Socket.io events. Here's the sequence of interactions for a typical conversation:

```mermaid
sequenceDiagram
    participant User
    participant Client as "Client (client.js)"
    participant Server as "Leon Server"
    
    User->>Client: Enters text or uses voice
    Client->>Server: socket.emit("utterance", {value: text})
    Server->>Client: socket.emit("is-typing", true)
    Note over Client: Shows typing indicator

    alt LLM Streaming Enabled
        loop Token Stream
            Server->>Client: socket.emit("llm-token", {token, generationId})
            Client->>Client: Renders token with animation
        end
    else Standard Response
        Server->>Client: socket.emit("answer", responseText)
    end
    
    opt Widget Response
        Server->>Client: socket.emit("widget", widgetData)
        Client->>Client: Renders interactive widget
    end
    
    opt Suggestions
        Server->>Client: socket.emit("suggest", suggestionArray)
        Client->>Client: Displays clickable suggestions
    end
    
    Server->>Client: socket.emit("is-typing", false)
    Note over Client: Hides typing indicator
```

Sources: [app/src/js/client.js:95-341]()

### Socket Events

The client listens for various socket events from the server:

| Event | Purpose |
|-------|---------|
| `ready` | Server is ready to handle requests |
| `answer` | Text response from Leon |
| `is-typing` | Controls typing indicator |
| `widget` | Interactive widget response |
| `suggest` | Clickable suggestions |
| `llm-token` | Streaming tokens for real-time responses |
| `new-mood` | Updates Leon's current mood |
| `asr-speech` | Real-time speech transcription |
| `asr-end-of-owner-speech` | Signals end of user speech |
| `tts-stream` | Audio data for speech synthesis |

Sources: [app/src/js/client.js:98-294]()

## User Interface Components

The client application's UI is organized into several key areas:

```mermaid
graph TD
    subgraph "Client UI Structure"
        TopContainer["Top Container\n#top-container\n(mood & info)"]
        Feed["Feed\n#feed\n(conversation history)"]
        Suggestions["Suggestions\n#suggestions-container"]
        TypingIndicator["Typing Indicator\n#is-typing"]
        InputContainer["Input Container\n#input-container"]
        VoiceOverlay["Voice Overlay\n#voice-overlay-bg"]
    end
    
    TopContainer --> Feed
    Feed --> Suggestions
    Suggestions --> TypingIndicator
    TypingIndicator --> InputContainer
    VoiceOverlay -. "Appears during\nvoice mode" .-> Feed
```

Sources: [app/src/index.html:12-345](), [app/src/css/style.scss:154-495]()

### Chat Bubbles

Messages are displayed as "bubbles" in the feed container, with different styling for user messages and Leon's responses:

- User messages: Right-aligned with blue background
- Leon messages: Left-aligned with dark background
- Widgets: Rendered within Leon's message bubbles

The `Chatbot.createBubble()` method handles creating these message bubbles and supports both text and widget content.

Sources: [app/src/js/chatbot.js:165-248](), [app/src/css/style.scss:357-404]()

### Local Storage

The client application uses local storage to persist:

1. Chat history (bubbles) - Limited to the most recent 62 messages
2. User input history - Limited to the most recent 32 inputs

This allows conversations to persist between browser sessions.

Sources: [app/src/js/chatbot.js:251-263](), [app/src/js/client.js:375-398]()

## Voice Interaction

The client application supports voice interaction through a dedicated voice mode interface. When activated, a circular visualization appears that indicates the current voice state.

### Voice Mode States

```mermaid
stateDiagram-v2
    [*] --> idle: "Initial state"
    idle --> listening: "asrStartRecording()"
    listening --> processing: "asr-end-of-owner-speech"
    processing --> talking: "tts-stream"
    talking --> listening: "tts-end-of-speech"
    listening --> idle: "disableVoiceMode()"
```

Sources: [app/src/js/client.js:80-93](), [app/src/js/client.js:237-296](), [app/src/js/client.js:417-451]()

### Voice Interface

The voice interface includes:

1. Visual energy level indicator (concentric circles)
2. Status indicator text
3. Live transcription display
4. Tips for better voice experience

When voice mode is activated, the UI transitions to emphasize the voice interaction while still showing the conversation history.

Sources: [app/src/index.html:14-298]()

## Widget System

The client application supports interactive widgets as responses from Leon. Widgets provide rich, interactive experiences beyond text-based communication.

### Widget Rendering Flow

```mermaid
graph TD
    Server["Leon Server"] -- "1. socket.emit('widget')" --> Client["Client.js"]
    Client -- "2. createBubble()" --> Chatbot["Chatbot.js"]
    Chatbot -- "3. Parse widget JSON" --> WidgetDetection["Detect widget data"]
    WidgetDetection -- "4. renderAuroraComponent()" --> ReactRoot["Create React root"]
    ReactRoot -- "5. Render" --> AuroraComponents["Aurora UI components"]
    
    User["User"] -- "6. Interact with widget" --> AuroraComponents
    AuroraComponents -- "7. Event handler" --> SocketEvent["socket.emit()"]
    SocketEvent -- "8. Send to server" --> Server
    
    subgraph "Widget Fetching (for persisted widgets)"
        LoadFeed["loadFeed()"] -- "A. Find widgets to fetch" --> WidgetFetch["Fetch Widget API"]
        WidgetFetch -- "B. GET /api/v1/fetch-widget" --> ServerFetch["Server"]
        ServerFetch -- "C. Return widget data" --> RenderWidget["Render fetched widget"]
    end
```

Sources: [app/src/js/chatbot.js:81-163](), [app/src/js/chatbot.js:192-248](), [server/src/core/http-server/api/fetch-widget/get.ts]()

### Widget Examples

Widgets are defined by skills and rendered using the Aurora UI component library. Examples include:

1. **Timer Widget**: Displays a countdown timer with progress bar
   - Source: [skills/utilities/timer/src/widgets/timer-widget.ts]()

2. **Playground Widget**: Test widget with various UI elements
   - Source: [skills/unknown/widget-playground/src/actions/run.ts:213-223]()

When a user reloads the page, previously displayed widgets are fetched from the server using the `/api/v1/fetch-widget` endpoint, which reloads the widget state.

Sources: [server/src/core/http-server/api/fetch-widget/get.ts:9-126]()

## Skill API Integration

The client can directly interact with Leon's skills through HTTP API endpoints defined in the skills-endpoints.json file. This allows for direct interaction with specific skill functionalities.

```mermaid
graph LR
    Client["Client App"] -- "HTTP POST/GET request" --> SkillEndpoint["Skill Endpoint\n/api/action/{domain}/{skill}/{action}"]
    SkillEndpoint -- "Execute skill action" --> Skill["Skill Implementation"]
    Skill -- "Response with data" --> Client
```

Sources: [core/skills-endpoints.json]()

Examples of skill endpoints:

| Method | Route | Purpose |
|--------|-------|---------|
| POST | `/api/action/games/akinator/choose_thematic` | Choose Akinator game theme |
| GET | `/api/action/utilities/timer/set_timer` | Create a countdown timer |
| GET | `/api/action/productivity/todo_list/view_lists` | View todo lists |

Sources: [core/skills-endpoints.json:1-294]()

## Client Initialization

When the client loads, it follows this initialization sequence:

1. Load environment configuration from server
2. Create Client instance and connect to WebSocket server
3. Initialize Chatbot and VoiceEnergy components
4. Set up event listeners for user input
5. Check for and restore previous conversation history
6. Send initial welcome messages

The server also sends initialization status events to the client during startup, which the client uses to display loading states for various components.

Sources: [app/src/js/main.js:24-173](), [app/src/js/client.js:95-117]()

## Configuration and Deployment

The client application is configured through environment variables and built using Vite.

### Environment Variables

| Variable | Purpose |
|----------|---------|
| LEON_NODE_ENV | Environment (development/production) |
| LEON_HOST | Host address for Leon server |
| LEON_PORT | Port for Leon server |

Sources: [app/vite.config.js:11-14]()

### Build Process

The client application is built using Vite, which:
1. Processes HTML, CSS (SCSS), and JavaScript files
2. Bundles dependencies
3. Generates optimized static assets
4. Outputs to the app/dist directory

The resulting static files can be served by any web server or directly by the Leon HTTP server.

Sources: [app/vite.config.js:15-26]()

---

# Page: Setup & Configuration

# Setup & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.sample](.env.sample)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/BUG.md](.github/ISSUE_TEMPLATE/BUG.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [package.json](package.json)
- [scripts/check.js](scripts/check.js)
- [scripts/commit-msg.js](scripts/commit-msg.js)
- [scripts/setup/setup.js](scripts/setup/setup.js)
- [server/src/constants.ts](server/src/constants.ts)
- [server/src/index.ts](server/src/index.ts)
- [test/unit/server/core/asr.spec.js](test/unit/server/core/asr.spec.js)

</details>



This document covers the complete installation, configuration, and initial setup process for Leon AI. It explains the prerequisites, environment configuration, setup components, and validation procedures required to get Leon running on your system.

For information about post-installation development workflows, see [Development & Operations](#7). For specific model training procedures, see [Model Training](#6.4).

## Prerequisites and System Requirements

Leon requires specific system dependencies and hardware resources to function properly. The system performs comprehensive validation during setup to ensure compatibility.

### Core System Requirements

| Component | Requirement | Validation |
|-----------|-------------|------------|
| Node.js | >= 22.13.1 | [scripts/check.js:40-41]() |
| npm | >= 10.9.2 | [scripts/check.js:41]() |
| RAM | >= 4GB free | [scripts/check.js:158-162]() |
| LLM VRAM | >= 8GB (if enabled) | [server/src/constants.ts:301-302]() |
| OS | Linux, macOS, Windows | [README.md:130]() |

### Python Environment Requirements

Leon uses Python components for NLP processing and audio handling, requiring specific Python and Pipenv versions:

- Python: 3.11.9
- Pipenv: 2024.0.1

Sources: [.github/CONTRIBUTING.md:181-185](), [package.json:56-57]()

## Installation Process Overview

The installation follows a structured multi-phase approach orchestrated by the main setup script. Each phase handles specific aspects of the system configuration.

### Setup Flow Architecture

```mermaid
graph TD
    Start["npm install / postinstall"] --> SetupDotenv["setupDotenv()"]
    SetupDotenv --> SetupCore["setupCore()"]
    SetupCore --> SetupSkills["setupSkills()"]
    SetupSkills --> SetupLLM["setupLLM()"]
    SetupLLM --> SetupBinaries["setupBinaries()"]
    SetupBinaries --> SetupModels["setupTCPServerModels()"]
    SetupModels --> GenerateAPI["generateHTTPAPIKey()"]
    GenerateAPI --> GenerateSchemas["generateJSONSchemas()"]
    GenerateSchemas --> Train["train()"]
    Train --> SetPermissions["setFfprobePermissions()"]
    SetPermissions --> CreateID["createInstanceID()"]
    CreateID --> Complete["Setup Complete"]
    
    SetupLLM -.-> SkipCI["Skip in CI"]
    SkipCI --> SetupBinaries
```

### Installation Methods

#### Standard Installation (Recommended)
```bash
# Install Leon CLI globally
npm install --global @leon-ai/cli

# Create new Leon instance
leon create birth
# OR from develop branch
leon create birth --develop

# Verify installation
leon check

# Start Leon
leon start
```

#### Development Installation
```bash
# Clone repository
git clone https://github.com/leon-ai/leon.git
cd leon

# Install dependencies (triggers setup)
npm install

# Check setup
npm run check

# Run development servers
npm run dev:server  # Core server
npm run dev:app     # Web application
```

Sources: [README.md:134-156](), [.github/CONTRIBUTING.md:60-78](), [scripts/setup/setup.js:23-52]()

## Environment Configuration

Leon's behavior is controlled through environment variables defined in `.env` files. The system provides a comprehensive template and validation system.

### Environment Configuration Structure

```mermaid
graph LR
    EnvSample[".env.sample"] --> EnvFile[".env"]
    EnvFile --> Constants["constants.ts"]
    Constants --> CoreSystems["Core Systems"]
    
    subgraph "Configuration Categories"
        BasicConfig["Basic Settings<br/>LEON_LANG<br/>LEON_HOST<br/>LEON_PORT"]
        LLMConfig["LLM Configuration<br/>LEON_LLM<br/>LEON_LLM_PROVIDER<br/>LEON_LLM_NLG"]
        VoiceConfig["Voice Settings<br/>LEON_STT<br/>LEON_TTS<br/>LEON_WAKE_WORD"]
        HTTPConfig["HTTP API<br/>LEON_OVER_HTTP<br/>LEON_HTTP_API_KEY"]
        TCPConfig["TCP Server<br/>LEON_PY_TCP_SERVER_HOST<br/>LEON_PY_TCP_SERVER_PORT"]
    end
    
    Constants --> BasicConfig
    Constants --> LLMConfig
    Constants --> VoiceConfig
    Constants --> HTTPConfig
    Constants --> TCPConfig
```

### Core Environment Variables

| Category | Variable | Default | Purpose |
|----------|----------|---------|---------|
| Language | `LEON_LANG` | `en-US` | UI and processing language |
| Server | `LEON_HOST` | `http://localhost` | Server host URL |
| Server | `LEON_PORT` | `1337` | Server port |
| LLM | `LEON_LLM` | `false` | Enable LLM features |
| LLM | `LEON_LLM_PROVIDER` | `local` | LLM provider (local/groq) |
| Voice | `LEON_STT` | `false` | Enable speech-to-text |
| Voice | `LEON_TTS` | `false` | Enable text-to-speech |
| HTTP API | `LEON_OVER_HTTP` | `true` | Enable HTTP API access |
| Telemetry | `LEON_TELEMETRY` | `true` | Enable usage telemetry |

Sources: [.env.sample:1-61](), [server/src/constants.ts:203-229]()

## Setup Components and Dependencies

The setup process involves multiple specialized components, each handling specific aspects of Leon's functionality.

### Core Setup Components

```mermaid
graph TB
    subgraph "Setup Components"
        DotenvSetup["setupDotenv"]
        CoreSetup["setupCore"]
        SkillsSetup["setupSkills"]
        LLMSetup["setupLLM"]
        BinariesSetup["setupBinaries"]
        ModelsSetup["setupTCPServerModels"]
    end
    
    subgraph "Generated Assets"
        HTTPKey["HTTP API Key"]
        JSONSchemas["JSON Schemas"]
        NLPModels["NLP Models"]
        InstanceID["Instance ID"]
    end
    
    subgraph "Binary Components"
        NodeJSBridge["nodejs-bridge"]
        PythonBridge["python-bridge"]
        TCPServer["tcp-server"]
    end
    
    subgraph "Model Components"
        SpaCyModels["spaCy Models<br/>en_core_web_trf<br/>fr_core_news_md"]
        LLMModels["LLM Models<br/>GGUF Format"]
        AudioModels["Audio Models<br/>ASR, TTS, Wake Word"]
    end
    
    DotenvSetup --> CoreSetup
    CoreSetup --> SkillsSetup
    SkillsSetup --> LLMSetup
    LLMSetup --> BinariesSetup
    BinariesSetup --> ModelsSetup
    
    BinariesSetup --> NodeJSBridge
    BinariesSetup --> PythonBridge
    BinariesSetup --> TCPServer
    
    ModelsSetup --> SpaCyModels
    ModelsSetup --> AudioModels
    LLMSetup --> LLMModels
    
    CoreSetup --> HTTPKey
    CoreSetup --> JSONSchemas
    CoreSetup --> NLPModels
    CoreSetup --> InstanceID
```

### Binary Setup and Distribution

Leon uses pre-compiled binaries for Python components to ensure consistent execution across platforms:

| Binary | Purpose | Source Path | Dist Path |
|--------|---------|-------------|-----------|
| `nodejs-bridge` | Node.js skill execution | [bridges/nodejs/src]() | [bridges/nodejs/dist]() |
| `python-bridge` | Python skill execution | [bridges/python/src]() | [bridges/python/dist]() |
| `tcp-server` | Audio processing server | [tcp_server/src]() | [tcp_server/dist]() |

### Model Requirements and Downloads

Leon automatically downloads required models during setup:

```mermaid
graph TD
    subgraph "NLP Models"
        SpaCyEN["en_core_web_trf v3.4.0"]
        SpaCyFR["fr_core_news_md v3.4.0"]
        MainNLP["leon-main-model.nlp"]
        GlobalResolvers["leon-global-resolvers-model.nlp"]
        SkillsResolvers["leon-skills-resolvers-model.nlp"]
    end
    
    subgraph "LLM Models"
        LocalLLM["Llama-3-8B-Lexi-Uncensored<br/>Q5_K_S quantization<br/>~5.4GB"]
    end
    
    subgraph "Audio Models"
        ASRModel["faster-distil-whisper-large-v3<br/>HuggingFace"]
        TTSModel["Voice-EN-Leon-V1<br/>Neural TTS"]
        BERTFrench["bert-base-french-europeana-cased"]
        BERTBase["bert-base-uncased"]
    end
    
    subgraph "Storage Paths"
        ModelsPath["core/data/models/"]
        AudioPath["core/data/models/audio/"]
        LLMPath["core/data/models/llm/"]
    end
    
    SpaCyEN --> ModelsPath
    SpaCyFR --> ModelsPath
    MainNLP --> ModelsPath
    GlobalResolvers --> ModelsPath
    SkillsResolvers --> ModelsPath
    
    LocalLLM --> LLMPath
    
    ASRModel --> AudioPath
    TTSModel --> AudioPath
    BERTFrench --> AudioPath
    BERTBase --> AudioPath
```

Sources: [server/src/constants.ts:195-245](), [server/src/constants.ts:321-322](), [scripts/setup/setup.js:23-52]()

## System Validation and Health Checks

Leon includes a comprehensive validation system to verify proper installation and configuration. The `check` command performs extensive testing of all system components.

### Validation Categories

```mermaid
graph TB
    subgraph "Environment Validation"
        NodeVersion["Node.js Version Check"]
        NPMVersion["npm Version Check"]
        RAMCheck["Memory Validation"]
        OSInfo["Operating System Info"]
    end
    
    subgraph "Component Validation"
        BridgeTest["Bridge Execution Tests"]
        TCPServerTest["TCP Server Startup"]
        NLPModelCheck["NLP Model Validation"]
    end
    
    subgraph "Feature Validation"
        STTCheck["Speech-to-Text Config"]
        TTSCheck["Text-to-Speech Config"]
        LLMCheck["LLM Availability"]
        HTTPCheck["HTTP API Config"]
    end
    
    subgraph "Report Generation"
        LocalReport["Console Output"]
        RemoteReport["Cloud Report URL"]
    end
    
    NodeVersion --> BridgeTest
    NPMVersion --> BridgeTest
    RAMCheck --> TCPServerTest
    OSInfo --> TCPServerTest
    
    BridgeTest --> NLPModelCheck
    TCPServerTest --> NLPModelCheck
    
    NLPModelCheck --> STTCheck
    NLPModelCheck --> TTSCheck
    NLPModelCheck --> LLMCheck
    NLPModelCheck --> HTTPCheck
    
    STTCheck --> LocalReport
    TTSCheck --> LocalReport
    LLMCheck --> LocalReport
    HTTPCheck --> LocalReport
    
    LocalReport --> RemoteReport
```

### Check Command Report Structure

The validation system generates detailed reports covering:

| Check Type | Validation Target | Error Level |
|------------|------------------|-------------|
| `can_run` | Basic system requirements | Error |
| `can_run_skill` | Bridge execution | Error |
| `can_text` | NLP models and core functionality | Error |
| `can_start_python_tcp_server` | TCP server startup | Error |
| `can_amazon_polly_tts` | Amazon Polly configuration | Warning |
| `can_google_cloud_tts` | Google Cloud TTS/STT | Warning |
| `can_watson_tts` | Watson TTS configuration | Warning |
| `can_offline_tts` | Offline TTS (Flite) | Warning |
| `can_offline_stt` | Offline STT (Coqui) | Warning |

### Bridge Execution Testing

The validation system tests both bridge components with sample skill executions:

```mermaid
sequenceDiagram
    participant Check as "check.js"
    participant NodeBridge as "nodejs-bridge"
    participant PythonBridge as "python-bridge"
    participant TCPServer as "tcp-server"
    
    Check->>NodeBridge: Execute sample intent
    NodeBridge-->>Check: Execution result + timing
    
    Check->>PythonBridge: Execute sample intent
    PythonBridge-->>Check: Execution result + timing
    
    Check->>TCPServer: Start with language param
    TCPServer-->>Check: Startup confirmation
    Note over TCPServer: Timeout after 3 minutes
    
    Check->>Check: Generate report
    Check->>Check: Send to cloud analytics
```

Sources: [scripts/check.js:220-352](), [scripts/check.js:488-600]()

## Advanced Configuration Options

### Python Environment Setup for Development

For contributors working on Python bridges or the TCP server, specific environment setup is required:

```bash
# Install Python version manager
pyenv install 3.11.9 --force
pyenv global 3.11.9

# Install specific Pipenv version
pip install pipenv==2024.0.1

# Setup individual components
npm run setup:python-bridge
npm run setup:tcp-server

# Build components
npm run build:python-bridge
npm run build:tcp-server
```

### Offline Voice Processing Setup

Leon supports offline voice processing with dedicated setup commands:

```bash
# Setup offline speech-to-text
npm run setup:offline-stt

# Setup offline text-to-speech
npm run setup:offline-tts

# Setup wake word detection
npm run setup:offline-hotword
```

### Development vs Production Configuration

| Aspect | Development | Production |
|--------|-------------|------------|
| Server Path | `server/src` | `server/dist` |
| Environment | `LEON_NODE_ENV=development` | `LEON_NODE_ENV=production` |
| Process Management | Detached TCP server | Managed processes |
| Model Warming | Optional LLM warmup | Optimized startup |
| Auto-restart | TSC watch mode | Single execution |

Sources: [.github/CONTRIBUTING.md:150-212](), [package.json:41-47](), [server/src/constants.ts:45-49]()

---

# Page: Installation Process

# Installation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.sample](.env.sample)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/BUG.md](.github/ISSUE_TEMPLATE/BUG.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [package.json](package.json)
- [scripts/check.js](scripts/check.js)
- [scripts/commit-msg.js](scripts/commit-msg.js)
- [scripts/setup/setup.js](scripts/setup/setup.js)
- [server/src/constants.ts](server/src/constants.ts)
- [server/src/index.ts](server/src/index.ts)
- [test/unit/server/core/asr.spec.js](test/unit/server/core/asr.spec.js)

</details>



This document covers the complete installation process for Leon AI, including prerequisites, setup procedures, and post-installation verification. The installation process encompasses environment setup, dependency management, model downloads, and system configuration.

For information about Python environment management, see [Python Environment Setup](#6.2). For LLM-specific installation procedures, see [LLM Setup](#6.3). For model training processes, see [Model Training](#6.4).

## Prerequisites and System Requirements

Leon AI requires specific system prerequisites and hardware resources to function properly. The installation process validates these requirements during setup.

### Hardware Requirements

| Component | Minimum Requirement | Notes |
|-----------|-------------------|-------|
| RAM | 4 GB free | Validated in [scripts/check.js:158-167]() |
| Storage | Variable | Depends on models and skills installed |
| CPU | Modern multi-core | No specific requirement defined |
| GPU | Optional | Required for LLM acceleration |

### Software Prerequisites

The system requires specific software versions as defined in [package.json:20-26]():

| Software | Minimum Version | Validation Location |
|----------|----------------|-------------------|
| Node.js | 22.13.1 | [scripts/check.js:40,190-198]() |
| npm | 10.9.2 | [scripts/check.js:41,199-208]() |
| Python | 3.11.9 | Bridge and TCP server requirements |
| Pipenv | 2024.0.1 | Python environment management |

### Supported Operating Systems

Leon supports multiple operating systems as referenced in [scripts/check.js:146-176]():
- Linux (various distributions)
- macOS 
- Windows

**Sources:** [package.json:20-26](), [scripts/check.js:40-41,146-176,190-208](), [server/src/constants.ts:344]()

## Installation Methods

Leon AI provides two primary installation approaches: using the Leon CLI or manual installation.

### Installation Flow Diagram

```mermaid
flowchart TD
    Start["Installation Start"]
    
    subgraph "Prerequisites Check"
        CheckNode["Node.js >= 22.13.1"]
        CheckNpm["npm >= 10.9.2"]
        CheckRAM["RAM >= 4GB"]
        CheckOS["Supported OS"]
    end
    
    subgraph "Installation Methods"
        CLIMethod["Leon CLI Method<br/>npm install -g @leon-ai/cli<br/>leon create birth"]
        ManualMethod["Manual Method<br/>git clone + npm install"]
    end
    
    subgraph "Setup Process (scripts/setup/setup.js)"
        PreInstall["preinstall.js"]
        PostInstall["postinstall → setup.js"]
        SetupDotenv["setupDotenv()"]
        SetupCore["setupCore()"]
        SetupSkills["setupSkills()"]
        SetupLLM["setupLLM()"]
        SetupBinaries["setupBinaries()"]
        SetupTCPModels["setupTCPServerModels()"]
        GenerateKeys["generateHTTPAPIKey()"]
        GenerateSchemas["generateJSONSchemas()"]
        TrainModels["train()"]
        SetPermissions["setFfprobePermissions()"]
        CreateID["createInstanceID()"]
    end
    
    subgraph "Verification"
        CheckScript["scripts/check.js"]
        ValidateBridges["Validate Node.js & Python Bridges"]
        ValidateTCP["Validate TCP Server"]
        ValidateModels["Validate NLP Models"]
    end
    
    Start --> CheckNode
    CheckNode --> CheckNpm
    CheckNpm --> CheckRAM
    CheckRAM --> CheckOS
    
    CheckOS --> CLIMethod
    CheckOS --> ManualMethod
    
    CLIMethod --> PreInstall
    ManualMethod --> PreInstall
    
    PreInstall --> PostInstall
    PostInstall --> SetupDotenv
    SetupDotenv --> SetupCore
    SetupCore --> SetupSkills
    SetupSkills --> SetupLLM
    SetupLLM --> SetupBinaries
    SetupBinaries --> SetupTCPModels
    SetupTCPModels --> GenerateKeys
    GenerateKeys --> GenerateSchemas
    GenerateSchemas --> TrainModels
    TrainModels --> SetPermissions
    SetPermissions --> CreateID
    
    CreateID --> CheckScript
    CheckScript --> ValidateBridges
    ValidateBridges --> ValidateTCP
    ValidateTCP --> ValidateModels
```

**Sources:** [scripts/setup/setup.js:23-52](), [package.json:47-48](), [README.md:136-156]()

### Leon CLI Installation

The recommended installation method uses the official Leon CLI:

```bash
# Install the Leon CLI globally
npm install --global @leon-ai/cli

# Create new Leon instance
leon create birth
# OR install from develop branch
leon create birth --develop
```

### Manual Installation

For development or custom setups, manual installation is available:

```bash
# Clone repository
git clone https://github.com/leon-ai/leon.git
cd leon

# Install dependencies (triggers setup automatically)
npm install

# Verify installation
npm run check
```

**Sources:** [README.md:136-156](), [.github/CONTRIBUTING.md:60-78]()

## Core Setup Process

The installation process executes through a series of setup functions orchestrated by the main setup script. Each function handles specific system components.

### Setup Process Components

```mermaid
flowchart LR
    subgraph "Environment Setup"
        DotenvSetup["setupDotenv()<br/>.env file creation"]
        CoreSetup["setupCore()<br/>Core dependencies"]
        SkillsSetup["setupSkills()<br/>Skill initialization"]
    end
    
    subgraph "AI/ML Components"
        LLMSetup["setupLLM()<br/>LLM configuration"]
        BinariesSetup["setupBinaries()<br/>Python/Node bridges"]
        TCPModels["setupTCPServerModels()<br/>ASR/TTS models"]
    end
    
    subgraph "System Configuration"
        HTTPKeys["generateHTTPAPIKey()<br/>API authentication"]
        JSONSchemas["generateJSONSchemas()<br/>Validation schemas"]
        Training["train()<br/>NLP model training"]
    end
    
    subgraph "Finalization"
        Permissions["setFfprobePermissions()<br/>Audio processing"]
        InstanceID["createInstanceID()<br/>Unique identifier"]
    end
    
    DotenvSetup --> CoreSetup
    CoreSetup --> SkillsSetup
    SkillsSetup --> LLMSetup
    LLMSetup --> BinariesSetup
    BinariesSetup --> TCPModels
    TCPModels --> HTTPKeys
    HTTPKeys --> JSONSchemas
    JSONSchemas --> Training
    Training --> Permissions
    Permissions --> InstanceID
```

The setup process is defined in [scripts/setup/setup.js:23-52]() and includes conditional logic for different environments. GitHub Actions skips LLM setup as shown in [scripts/setup/setup.js:30-34]().

**Sources:** [scripts/setup/setup.js:23-52](), [server/src/constants.ts:1-2]()

## Environment Configuration

Leon uses environment variables for configuration management. The setup process creates a `.env` file from the sample template.

### Environment Variables

Key environment variables are defined in [.env.sample:1-61]():

| Category | Variables | Purpose |
|----------|-----------|---------|
| Core | `LEON_LANG`, `LEON_HOST`, `LEON_PORT` | Basic system configuration |
| LLM | `LEON_LLM`, `LEON_LLM_PROVIDER` | Large Language Model settings |
| Speech | `LEON_STT`, `LEON_TTS`, `LEON_STT_PROVIDER` | Speech processing |
| TCP Server | `LEON_PY_TCP_SERVER_HOST`, `LEON_PY_TCP_SERVER_PORT` | Python TCP server |
| Security | `LEON_HTTP_API_KEY` | API authentication |

### Configuration Loading

Environment configuration is loaded through [server/src/constants.ts:9]() using the `dotenv` package. The constants file defines all system paths, versions, and configuration values used throughout the application.

**Sources:** [.env.sample:1-61](), [server/src/constants.ts:9,203-229]()

## Binary Setup and Bridges

Leon uses pre-compiled binaries for the Python bridge and TCP server components. The setup process handles binary installation and configuration.

### Binary Components

```mermaid
flowchart TB
    subgraph "Bridge Binaries"
        NodeBridge["nodejs-bridge<br/>NODEJS_BRIDGE_BIN_PATH"]
        PythonBridge["python-bridge<br/>PYTHON_BRIDGE_BIN_PATH"]
        TCPServer["tcp-server<br/>PYTHON_TCP_SERVER_BIN_PATH"]
    end
    
    subgraph "Binary Paths (constants.ts)"
        NodePath["NODEJS_BRIDGE_DIST_PATH<br/>bridges/nodejs/dist"]
        PythonPath["PYTHON_BRIDGE_DIST_PATH<br/>bridges/python/dist"]
        TCPPath["PYTHON_TCP_SERVER_DIST_PATH<br/>tcp_server/dist"]
    end
    
    subgraph "Setup Scripts"
        SetupPython["setup:python-bridge"]
        SetupTCP["setup:tcp-server"]
        BuildBinaries["setupBinaries()"]
    end
    
    NodeBridge --> NodePath
    PythonBridge --> PythonPath
    TCPServer --> TCPPath
    
    SetupPython --> PythonBridge
    SetupTCP --> TCPServer
    BuildBinaries --> NodeBridge
    BuildBinaries --> PythonBridge
    BuildBinaries --> TCPServer
```

Binary versions are tracked in separate version files:
- Node.js bridge: [bridges/nodejs/src/version.ts]()
- Python bridge: [bridges/python/src/version.py]()
- TCP server: [tcp_server/src/version.py]()

The version extraction logic is implemented in [server/src/constants.ts:134-142]().

**Sources:** [server/src/constants.ts:66-188](), [package.json:45-46,63-65]()

## Installation Verification

The verification process ensures all components are properly installed and configured. The `check` script performs comprehensive system validation.

### Verification Process Flow

```mermaid
flowchart TD
    subgraph "System Checks (scripts/check.js)"
        VersionCheck["Leon Version<br/>LEON_VERSION"]
        EnvCheck["Environment Check<br/>OS, RAM, Node.js, npm"]
        BridgeCheck["Bridge Execution<br/>nodejs-bridge, python-bridge"]
        TCPCheck["TCP Server Startup<br/>python-tcp-server"]
        ModelCheck["NLP Model Validation<br/>main, resolvers models"]
        ServiceCheck["TTS/STT Configuration<br/>Amazon, Google, Watson"]
    end
    
    subgraph "Validation Results"
        ReportGen["Generate Report<br/>reportDataInput object"]
        ReportSend["Send to getleon.ai/api/report"]
        ReportURL["Display Report URL"]
    end
    
    subgraph "Error Categories"
        ErrorType["Error (red)<br/>Critical failures"]
        WarningType["Warning (yellow)<br/>Optional features"]
        SuccessType["Success (green)<br/>Working components"]
    end
    
    VersionCheck --> EnvCheck
    EnvCheck --> BridgeCheck
    BridgeCheck --> TCPCheck
    TCPCheck --> ModelCheck
    ModelCheck --> ServiceCheck
    
    ServiceCheck --> ReportGen
    ReportGen --> ReportSend
    ReportSend --> ReportURL
    
    EnvCheck --> ErrorType
    BridgeCheck --> ErrorType
    TCPCheck --> ErrorType
    ModelCheck --> WarningType
    ServiceCheck --> WarningType
```

### Check Script Components

The verification script [scripts/check.js:38-604]() validates multiple system aspects:

1. **System Information**: OS details, RAM, Node.js/npm versions
2. **Bridge Testing**: Executes sample skills through both bridges
3. **TCP Server**: Starts Python TCP server and validates functionality
4. **Model Validation**: Checks NLP model files and integrity
5. **Service Configuration**: Validates TTS/STT provider settings

The check process generates a detailed report that is optionally sent to Leon's telemetry service for analysis.

**Sources:** [scripts/check.js:38-604](), [server/src/constants.ts:189,345-347]()

## Development Installation

For development work, additional setup steps are required to enable hot reloading and development tools.

### Development Scripts

Key development commands from [package.json:49-51]():

```bash
# Start development server with hot reload
npm run dev:server

# Start development web application
npm run dev:app

# Development server without linting
npm run dev:server:no-lint
```

### Development Dependencies

Development-specific setup includes:
- TypeScript compilation with `tsc-watch`
- Hot reloading with `nodemon`
- Skill endpoint generation
- LLM duty warm-up for faster development iteration

The development environment is detected through [server/src/constants.ts:25-28]() and affects various system behaviors.

**Sources:** [package.json:49-51](), [server/src/constants.ts:25-28](), [.github/CONTRIBUTING.md:58-78]()

## Post-Installation Tasks

After successful installation, several tasks ensure the system is ready for use:

### Required Post-Installation Steps

1. **Environment Validation**: Run `npm run check` to verify setup
2. **API Key Generation**: HTTP API key is auto-generated during setup
3. **Model Training**: NLP models are trained automatically
4. **Permission Setting**: Audio processing permissions are configured

### Optional Configuration

- **TTS/STT Providers**: Configure cloud service credentials
- **LLM Settings**: Enable and configure large language models
- **Skill Installation**: Add additional skills beyond defaults
- **Voice Configuration**: Set up wake word detection and voice models

### First Run

After installation, start Leon with:

```bash
# Production start
npm start

# Development start
npm run dev:server
```

The system will be available at `http://localhost:1337` by default.

**Sources:** [package.json:67,75-76](), [scripts/setup/setup.js:45-47](), [README.md:147-156]()

---

# Page: Python Environment Setup

# Python Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-release-python-bridge.yml](.github/workflows/pre-release-python-bridge.yml)
- [.github/workflows/pre-release-tcp-server.yml](.github/workflows/pre-release-tcp-server.yml)
- [.gitignore](.gitignore)
- [bridges/python/dist/.gitkeep](bridges/python/dist/.gitkeep)
- [bridges/python/src/Pipfile](bridges/python/src/Pipfile)
- [bridges/python/src/setup.py](bridges/python/src/setup.py)
- [bridges/python/src/version.py](bridges/python/src/version.py)
- [scripts/setup/setup-python-dev-env.js](scripts/setup/setup-python-dev-env.js)
- [tcp_server/src/Pipfile](tcp_server/src/Pipfile)
- [tcp_server/src/setup.py](tcp_server/src/setup.py)
- [tcp_server/src/version.py](tcp_server/src/version.py)

</details>



Leon AI uses Python for two core components: the Python Bridge for executing Python skills and the TCP Server for voice processing. This document explains how to set up the necessary Python environments for developing and running these components. For information about the installation process of Leon as a whole, see [Installation Process](#6.1).

## Python Components Overview

Leon's architecture includes two main Python components that require specific environment setup:

```mermaid
graph TD
    Brain["Leon Brain"] --> PythonBridge["Python Bridge"]
    Brain --> PYTHON_TCP_CLIENT["Python TCP Client"]
    PYTHON_TCP_CLIENT --> TCPServer["Python TCP Server"]
    
    subgraph "Python Bridge Environment"
        PythonBridge --> PythonSkills["Python Skills"]
    end
    
    subgraph "TCP Server Environment"
        TCPServer --> ASR["ASR (faster-whisper)"]
        TCPServer --> TTS["Text-to-Speech"]
        TCPServer --> WakeWord["Wake Word Detection"]
        TCPServer --> SpaCy["spaCy NLP Processing"]
    end
```

Sources: [scripts/setup/setup-python-dev-env.js:45-59]()

## Requirements

Before setting up the Python environments, ensure you have:

1. **Python 3.11.9** - The specific version required by both components
2. **Pipenv** - Used for Python package and virtual environment management
3. **Node.js** - Required to run the setup scripts

The setup process uses Pipenv to create isolated virtual environments for each component with their specific dependencies.

Sources: [bridges/python/src/Pipfile:6-7](), [tcp_server/src/Pipfile:6-7]()

## Setup Process

Leon provides a setup script that handles the installation and configuration of Python environments. The setup process performs the following steps:

```mermaid
flowchart TD
    Start["Start Setup"] --> VerifyPython["1. Verify Python Environment"]
    VerifyPython --> CheckPipenv["2. Check Pipenv Installation"]
    CheckPipenv --> TargetEnv["3. Verify Target Environment Status"]
    TargetEnv --> NeedsUpdate{"Up-to-date?"}
    NeedsUpdate -->|"No"| DeleteOldEnv["4. Delete Outdated Environment"]
    DeleteOldEnv --> InstallPackages["5. Install Python Packages"]
    NeedsUpdate -->|"Yes"| Done["Environment Ready"]
    InstallPackages --> IsTCPServer{"Is TCP Server?"}
    IsTCPServer -->|"Yes"| InstallPyTorch["6. Install PyTorch"]
    InstallPyTorch --> InstallNLTK["7. Download NLTK Data"]
    InstallNLTK --> InstallSpaCy["8. Install spaCy Models"]
    InstallSpaCy --> Done
    IsTCPServer -->|"No"| Done
```

Sources: [scripts/setup/setup-python-dev-env.js:19-26](), [scripts/setup/setup-python-dev-env.js:93-123]()

### Running the Setup

Use the following npm commands to set up the Python environments:

```bash
# For Python Bridge
npm run setup:python-bridge

# For TCP Server
npm run setup:tcp-server
```

The setup script will:
1. Verify your Python environment
2. Install necessary packages
3. Install additional components based on the target

Sources: [scripts/setup/setup-python-dev-env.js:69-123]()

## Python Bridge Environment

The Python Bridge allows Leon to execute Python skills. Its environment requires fewer dependencies than the TCP Server.

### Dependencies

| Category | Packages |
|----------|----------|
| Setup | setuptools, wheel |
| Build | cx-freeze (7.1.1) |
| HTTP | requests (2.32.3) |
| HTML Parsing | beautifulsoup4 (4.7.1) |

Sources: [bridges/python/src/Pipfile:9-15]()

### Environment Configuration

The Python Bridge environment is configured with the following settings:

- Python version: 3.11.9
- Virtual environment: Created in `bridges/python/src/.venv`
- Configuration file: `bridges/python/src/Pipfile`

The build process uses cx_Freeze to create a standalone executable that includes common dependencies for Python skills.

Sources: [bridges/python/src/setup.py:1-32]()

## TCP Server Environment

The TCP Server handles voice processing, including speech recognition, text-to-speech, and wake word detection. It requires more dependencies than the Python Bridge.

### Dependencies

| Category | Packages |
|----------|----------|
| Setup | setuptools, wheel |
| Build | cx-freeze (7.1.1) |
| NLP | spacy (3.5.4), geonamescache (2.0.0) |
| TTS | transformers (4.27.4), g2p-en (2.1.0), gruut (2.2.3), inflect (7.0.0), tqdm (4.66.4), soundfile (0.12.1), numba (0.59.1) |
| ASR | faster-whisper (1.1.1) |
| Wake Word | numpy (1.26.4), openwakeword (0.6.0) |
| Audio | pyaudio (0.2.14) |
| ML | PyTorch (2.5.1) - installed separately |

Sources: [tcp_server/src/Pipfile:9-38]()

### Special Components

The TCP Server setup includes additional components:

1. **PyTorch Installation**:
   - Non-macOS: Installed with CUDA support
   - macOS: Installed without CUDA support

2. **NLTK Data**:
   - Downloads specific NLTK data for MeloTTS
   - Required packages: cmudict, averaged_perceptron_tagger_eng

3. **spaCy Models**:
   - English: en_core_web_trf
   - French: fr_core_news_md

Sources: [scripts/setup/setup-python-dev-env.js:164-197](), [scripts/setup/setup-python-dev-env.js:203-224](), [scripts/setup/setup-python-dev-env.js:362-408]()

## OS-Specific Considerations

The setup process handles different operating systems and architectures differently:

### macOS

```mermaid
flowchart TD
    macOS["macOS Setup"] --> IsMacOSARM64{"Is ARM64?"}
    IsMacOSARM64 -->|"Yes"| RustCheck["Check Rust Installation"]
    RustCheck --> RustInstalled{"Rust Installed?"}
    RustInstalled -->|"No"| InstallRust["Install Rust"]
    RustInstalled -->|"Yes"| Skip["Skip Rust Installation"]
    InstallRust --> Continue["Continue Setup"]
    Skip --> Continue
    IsMacOSARM64 -->|"No"| Continue
    Continue --> InstallPyTorch["Install PyTorch (no CUDA)"]
```

- No CUDA support for PyTorch
- ARM64 architecture requires Rust for the "tokenizers" package
- PyTorch installed without CUDA support

Sources: [scripts/setup/setup-python-dev-env.js:241-286]()

### Linux

- PyTorch installed with CUDA support (for GPU acceleration)
- May require PortAudio for the pyaudio package
- Command to install PortAudio: `sudo apt install portaudio19-dev`

Sources: [scripts/setup/setup-python-dev-env.js:303-307]()

### Windows

- PyTorch installed with CUDA support
- May require Microsoft C++ Build Tools
- May encounter hash mismatch issues with Pipenv

Sources: [scripts/setup/setup-python-dev-env.js:309-316]()

## Troubleshooting Common Issues

### PortAudio Issues on Linux/macOS

If you encounter errors related to PortAudio:

```bash
# On Ubuntu/Debian
sudo apt install portaudio19-dev

# On macOS
brew install portaudio
```

Sources: [scripts/setup/setup-python-dev-env.js:303-307]()

### Microsoft C++ Build Tools on Windows

If you encounter build errors on Windows, you may need to install Microsoft C++ Build Tools. See this Stack Overflow post for more details: https://stackoverflow.com/a/64262038/1768162

Sources: [scripts/setup/setup-python-dev-env.js:309-316]()

### Pipenv Hash Mismatch on Windows

If you encounter hash mismatch issues with Pipenv on Windows, try installing Pipenv 2024.0.1:

```bash
pip install pipenv==2024.0.1
```

Sources: [scripts/setup/setup-python-dev-env.js:314-315]()

## Building Python Components

After setting up the Python environments, you can build the components using:

```bash
# Build Python Bridge
npm run build:python-bridge

# Build TCP Server
npm run build:tcp-server
```

The build process uses cx_Freeze to create standalone executables:

- Python Bridge: `bridges/python/dist/leon-python-bridge`
- TCP Server: `tcp_server/dist/leon-tcp-server`

Sources: [bridges/python/src/setup.py:20-32](), [tcp_server/src/setup.py:65-77]()

## Environment Structure

After setup, each component will have its own isolated virtual environment:

```mermaid
graph TD
    PythonEnvs["Python Environments"] --> BridgeEnv["Python Bridge Environment"]
    PythonEnvs --> TCPEnv["TCP Server Environment"]
    
    BridgeEnv --> BridgeVenv[".venv in bridges/python/src"]
    BridgeEnv --> BridgePipfile["Pipfile"]
    BridgeEnv --> BridgeDeps["Simple Dependencies<br>(requests, beautifulsoup4)"]
    
    TCPEnv --> TCPVenv[".venv in tcp_server/src"]
    TCPEnv --> TCPPipfile["Pipfile"]
    TCPEnv --> TCPDeps["Complex Dependencies<br>(PyTorch, spaCy, ASR, TTS)"]
    TCPEnv --> SpaCyModels["spaCy Language Models"]
    TCPEnv --> NLTKData["NLTK Data"]
```

Sources: [.gitignore:10](), [scripts/setup/setup-python-dev-env.js:45-59]()

## Version Information

Current component versions:

| Component | Version |
|-----------|---------|
| Python Bridge | 1.3.0 |
| TCP Server | 1.1.0 |
| Python | 3.11.9 |
| Pipenv | 2024.0.1 (recommended) |

Sources: [bridges/python/src/version.py:1](), [tcp_server/src/version.py:1](), [.github/workflows/pre-release-python-bridge.yml:34]()

---

# Page: LLM Setup

# LLM Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build-binaries.js](scripts/build-binaries.js)
- [scripts/setup/setup-binaries.js](scripts/setup/setup-binaries.js)
- [scripts/setup/setup-llm.js](scripts/setup/setup-llm.js)
- [scripts/setup/setup-tcp-server-models.js](scripts/setup/setup-tcp-server-models.js)
- [server/src/helpers/file-helper.ts](server/src/helpers/file-helper.ts)
- [server/src/helpers/network-helper.ts](server/src/helpers/network-helper.ts)

</details>



This document covers the Large Language Model (LLM) installation process in Leon, including hardware requirements validation, VRAM checks, model downloads from Hugging Face, and version management. The LLM setup is a critical component that enables Leon's natural language processing capabilities through local model execution.

For information about LLM integration and runtime usage, see [LLM Integration](#2.3). For general installation procedures, see [Installation Process](#6.1). For Python environment configuration required by LLM processing, see [Python Environment Setup](#6.2).

## Hardware Requirements Validation

The LLM setup process begins with comprehensive hardware validation to ensure the system can support local LLM execution. The `checkMinimumHardwareRequirements()` function performs multi-stage hardware detection and validation.

```mermaid
flowchart TD
    start["LLM Setup Start"] --> import_llama["Import node-llama-cpp"]
    import_llama --> gpu_check["SystemHelper.hasGPU()"]
    gpu_check --> gpu_found{GPU Detected?}
    
    gpu_found -->|No| setup_fail["Setup Failed: No GPU"]
    gpu_found -->|Yes| get_gpu_info["Get GPU Information"]
    
    get_gpu_info --> gpu_name["SystemHelper.getGPUDeviceNames()"]
    gpu_name --> compute_api["SystemHelper.getGraphicsComputeAPI()"]
    compute_api --> vram_check["SystemHelper.getTotalVRAM()"]
    
    vram_check --> vram_sufficient{VRAM >= LLM_MINIMUM_TOTAL_VRAM?}
    vram_sufficient -->|No| vram_warning["Log VRAM Warning"]
    vram_sufficient -->|Yes| proceed_download["Proceed to Download"]
    
    vram_warning --> continue_without["Continue Without LLM"]
    proceed_download --> download_process["downloadLLM()"]
```

The hardware validation process uses the `node-llama-cpp` library to detect GPU capabilities and measure available VRAM. The system checks against `LLM_MINIMUM_TOTAL_VRAM` to determine if the hardware can support the target LLM model.

**Sources:** [scripts/setup/setup-llm.js:29-54]()

## Download and Version Management

The LLM download process implements intelligent version management with manifest-based tracking. The system maintains version consistency and handles updates through the `downloadLLM()` function.

```mermaid
flowchart TD
    download_start["downloadLLM() Called"] --> manifest_check["Check LLM_MANIFEST_PATH"]
    manifest_check --> manifest_exists{Manifest Exists?}
    
    manifest_exists -->|Yes| read_manifest["Read Current Version"]
    manifest_exists -->|No| set_manifest_null["manifest = null"]
    
    read_manifest --> version_compare{manifest.version === LLM_VERSION?}
    set_manifest_null --> version_compare
    
    version_compare -->|No| delete_existing["Delete Existing LLM_PATH"]
    version_compare -->|Yes| already_current["Already Latest Version"]
    
    delete_existing --> set_hf_url["NetworkHelper.setHuggingFaceURL()"]
    set_hf_url --> download_file["FileHelper.downloadFile()"]
    download_file --> create_manifest["FileHelper.createManifestFile()"]
    create_manifest --> download_complete["Download Complete"]
    
    already_current --> setup_complete["Setup Complete"]
    download_complete --> setup_complete
```

The manifest file stores metadata including the model name, version, setup date, and optional `llamaCPPVersion` information. This enables the system to track model versions and avoid unnecessary re-downloads.

**Sources:** [scripts/setup/setup-llm.js:56-107]()

## Network Connectivity and Mirrors

The LLM setup system implements robust network handling with automatic fallback to Hugging Face mirrors for regions with restricted access. The `NetworkHelper` class manages this connectivity intelligence.

| Network Component | Purpose | Implementation |
|------------------|---------|----------------|
| `canAccessHuggingFace()` | Tests connectivity to Hugging Face | HTTP HEAD request to `https://huggingface.co` |
| `setHuggingFaceURL()` | Selects appropriate download URL | Switches to `https://hf-mirror.com` if needed |
| `LLM_HF_DOWNLOAD_URL` | Base download URL constant | Configured in constants file |

The system automatically detects network accessibility and switches to mirror URLs when the primary Hugging Face service is unreachable, ensuring reliable model downloads across different network environments.

**Sources:** [server/src/helpers/network-helper.ts:1-36](), [scripts/setup/setup-llm.js:75-82]()

## File Management and Manifest System

The LLM setup system uses a sophisticated file management approach with manifest tracking for version control and integrity verification.

```mermaid
graph TD
    subgraph "File Structure"
        llm_dir["LLM_DIR_PATH"] --> llm_file["LLM_PATH (Model File)"]
        llm_dir --> manifest["LLM_MANIFEST_PATH"]
    end
    
    subgraph "Manifest Contents"
        manifest --> name_field["name: LLM_NAME"]
        manifest --> version_field["version: LLM_VERSION"]
        manifest --> setup_date["setupDate: timestamp"]
        manifest --> extra_data["llamaCPPVersion: optional"]
    end
    
    subgraph "File Operations"
        file_helper["FileHelper"] --> download_op["downloadFile()"]
        file_helper --> manifest_op["createManifestFile()"]
        download_op --> ipull["ipull library"]
        manifest_op --> json_write["JSON.stringify()"]
    end
    
    llm_file --> download_op
    manifest --> manifest_op
```

The `FileHelper.downloadFile()` method uses the `ipull` library with configurable options for CLI progress display, parallel streams, and skip-existing functionality. Downloads are performed with 3 parallel streams by default for optimal performance.

**Sources:** [server/src/helpers/file-helper.ts:21-43](), [server/src/helpers/file-helper.ts:52-66]()

## Setup Integration Flow

The LLM setup process integrates with Leon's broader setup system and can operate in degraded modes when hardware requirements are not met.

```mermaid
sequenceDiagram
    participant Setup as "Main Setup Process"
    participant LLMSetup as "setup-llm.js"
    participant Hardware as "SystemHelper"
    participant Network as "NetworkHelper"
    participant FileOps as "FileHelper"
    
    Setup->>LLMSetup: Call setup-llm export
    LLMSetup->>Hardware: checkMinimumHardwareRequirements()
    Hardware->>Hardware: Import node-llama-cpp
    Hardware->>Hardware: Check GPU availability
    Hardware->>Hardware: Measure VRAM
    Hardware-->>LLMSetup: Hardware capability result
    
    alt Hardware Insufficient
        LLMSetup->>LLMSetup: Log VRAM warning
        LLMSetup-->>Setup: Continue without LLM
    else Hardware Sufficient
        LLMSetup->>Network: setHuggingFaceURL()
        Network->>Network: Test HF connectivity
        Network-->>LLMSetup: Download URL
        LLMSetup->>FileOps: downloadFile()
        FileOps-->>LLMSetup: Model downloaded
        LLMSetup->>FileOps: createManifestFile()
        FileOps-->>LLMSetup: Manifest created
        LLMSetup-->>Setup: LLM ready
    end
```

The setup process gracefully handles insufficient hardware by issuing warnings but allowing Leon to continue operation without LLM capabilities. This ensures the system remains functional even on hardware that cannot support local LLM execution.

**Sources:** [scripts/setup/setup-llm.js:109-128]()

## Constants and Configuration

The LLM setup system relies on a comprehensive set of constants that define model specifications, paths, and requirements:

| Constant | Purpose | Usage |
|----------|---------|-------|
| `LLM_NAME` | Model identifier | Logging and manifest creation |
| `LLM_VERSION` | Target model version | Version comparison and downloads |
| `LLM_NAME_WITH_VERSION` | Combined identifier | User-facing messages |
| `LLM_MINIMUM_TOTAL_VRAM` | Hardware requirement (GB) | VRAM validation threshold |
| `LLM_DIR_PATH` | Model storage directory | File system organization |
| `LLM_PATH` | Complete model file path | Download destination |
| `LLM_HF_DOWNLOAD_URL` | Hugging Face download URL | Source location |

These constants are imported from a centralized constants file and provide configuration flexibility while maintaining consistent behavior across the setup process.

**Sources:** [scripts/setup/setup-llm.js:4-12]()

## Error Handling and Graceful Degradation

The LLM setup implements comprehensive error handling with informative logging and graceful degradation capabilities. When hardware requirements are not met, the system provides detailed feedback about current vs. required VRAM and continues operation without LLM functionality.

Download failures are caught and logged with specific error messages, and the process exits cleanly to prevent partial installations. The manifest system ensures that incomplete downloads are properly cleaned up on subsequent setup attempts.

**Sources:** [scripts/setup/setup-llm.js:103-106](), [scripts/setup/setup-llm.js:121-123]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/train/train.js](scripts/train/train.js)

</details>



This document covers Leon's NLP model training system, which prepares the natural language understanding models used by the Brain orchestrator for intent recognition, entity extraction, and skill resolution. The training process creates multiple specialized models optimized for different aspects of language understanding.

For information about how these trained models are used during runtime, see [Brain & NLU Processing](#2.1). For LLM model setup and downloads, see [LLM Setup](#6.3).

## Training Overview

Leon's training system generates four distinct types of NLP models, each serving specific purposes in the natural language understanding pipeline:

| Model Type | Purpose | Domain Training | File Location |
|------------|---------|----------------|---------------|
| Global Resolvers | Cross-domain entity resolution | No | `GLOBAL_RESOLVERS_NLP_MODEL_PATH` |
| Skills Resolvers | Skill-specific entity resolution | Yes | `SKILLS_RESOLVERS_NLP_MODEL_PATH` |
| Main NLP | Action classification and NER | Yes | `MAIN_NLP_MODEL_PATH` |
| LLM Actions Classifier | LLM-based action recognition | N/A | Training data for LLM duties |

The training system is built on NLP.js and processes training data for all supported languages simultaneously.

Sources: [scripts/train/train.js:1-152]()

## Training Pipeline Architecture

```mermaid
flowchart TD
    TrainScript["train.js<br/>Main Training Script"]
    
    subgraph "NLP Containers"
        GlobalContainer["globalResolversContainer<br/>Global Resolvers NLP"]
        SkillsContainer["skillsResolversContainer<br/>Skills Resolvers NLP"]
        MainContainer["mainContainer<br/>Main NLP"]
    end
    
    subgraph "Training Modules"
        TrainGlobalResolvers["trainGlobalResolvers<br/>Global entity training"]
        TrainSkillsResolvers["trainSkillsResolvers<br/>Skill entity training"]
        TrainGlobalEntities["trainGlobalEntities<br/>Global NER training"]
        TrainSkillsActions["trainSkillsActions<br/>Action classification training"]
        TrainLLMClassifier["trainLLMActionsClassifier<br/>LLM classifier training"]
    end
    
    subgraph "Language Processing"
        LangHelper["LangHelper.getShortCodes()<br/>Supported languages"]
        LanguageLoop["Language iteration loop<br/>Process each language"]
    end
    
    subgraph "Output Models"
        GlobalModel["Global Resolvers Model<br/>GLOBAL_RESOLVERS_NLP_MODEL_PATH"]
        SkillsModel["Skills Resolvers Model<br/>SKILLS_RESOLVERS_NLP_MODEL_PATH"]
        MainModel["Main NLP Model<br/>MAIN_NLP_MODEL_PATH"]
    end
    
    TrainScript --> GlobalContainer
    TrainScript --> SkillsContainer
    TrainScript --> MainContainer
    
    TrainScript --> LangHelper
    LangHelper --> LanguageLoop
    
    LanguageLoop --> TrainGlobalResolvers
    LanguageLoop --> TrainSkillsResolvers
    LanguageLoop --> TrainGlobalEntities
    LanguageLoop --> TrainSkillsActions
    
    GlobalContainer --> TrainGlobalResolvers
    SkillsContainer --> TrainSkillsResolvers
    MainContainer --> TrainGlobalEntities
    MainContainer --> TrainSkillsActions
    
    TrainGlobalResolvers --> GlobalModel
    TrainSkillsResolvers --> SkillsModel
    TrainGlobalEntities --> MainModel
    TrainSkillsActions --> MainModel
    
    TrainScript --> TrainLLMClassifier
```

Sources: [scripts/train/train.js:27-152]()

## Model Configuration Details

Each NLP model container is configured with specific settings optimized for its intended use case:

### Global Resolvers Configuration

The global resolvers model handles cross-domain entity resolution without domain-specific training:

```javascript
// Configuration from train.js lines 33-46
globalResolversNluManager.settings.log = false
globalResolversNluManager.settings.trainByDomain = false
globalResolversNlp.settings.modelFileName = GLOBAL_RESOLVERS_NLP_MODEL_PATH
globalResolversNlp.settings.threshold = 0.8
```

### Skills Resolvers Configuration

The skills resolvers model processes skill-specific entities with domain-based training:

```javascript
// Configuration from train.js lines 51-64
skillsResolversNluManager.settings.log = false
skillsResolversNluManager.settings.trainByDomain = true
skillsResolversNlp.settings.modelFileName = SKILLS_RESOLVERS_NLP_MODEL_PATH
skillsResolversNlp.settings.threshold = 0.8
```

### Main NLP Configuration

The main model handles action classification and named entity recognition with advanced features:

```javascript
// Configuration from train.js lines 69-85
mainNluManager.settings.log = false
mainNluManager.settings.trainByDomain = true
mainNlp.settings.forceNER = true
mainNlp.settings.calculateSentiment = true
mainNlp.settings.modelFileName = MAIN_NLP_MODEL_PATH
mainNlp.settings.threshold = 0.8
```

Sources: [scripts/train/train.js:33-85]()

## Training Data Flow

```mermaid
sequenceDiagram
    participant TrainScript as "train.js"
    participant LangHelper as "LangHelper"
    participant GlobalTrainer as "trainGlobalResolvers"
    participant SkillsTrainer as "trainSkillsResolvers"
    participant EntitiesTrainer as "trainGlobalEntities"
    participant ActionsTrainer as "trainSkillsActions"
    participant LLMTrainer as "trainLLMActionsClassifier"
    participant NLPContainers as "NLP Containers"
    
    TrainScript->>LangHelper: getShortCodes()
    LangHelper-->>TrainScript: ["en", "fr", ...]
    
    loop For each language
        TrainScript->>GlobalTrainer: trainGlobalResolvers(lang, globalResolversNlp)
        GlobalTrainer-->>TrainScript: Training data added
        
        TrainScript->>SkillsTrainer: trainSkillsResolvers(lang, skillsResolversNlp)
        SkillsTrainer-->>TrainScript: Training data added
        
        TrainScript->>EntitiesTrainer: trainGlobalEntities(lang, mainNlp)
        EntitiesTrainer-->>TrainScript: Training data added
        
        TrainScript->>ActionsTrainer: trainSkillsActions(lang, mainNlp)
        ActionsTrainer-->>TrainScript: Training data added
    end
    
    TrainScript->>NLPContainers: globalResolversNlp.train()
    NLPContainers-->>TrainScript: Global model saved
    
    TrainScript->>NLPContainers: skillsResolversNlp.train()
    NLPContainers-->>TrainScript: Skills model saved
    
    TrainScript->>NLPContainers: mainNlp.train()
    NLPContainers-->>TrainScript: Main model saved
    
    TrainScript->>LLMTrainer: trainLLMActionsClassifier()
    LLMTrainer-->>TrainScript: LLM classifier trained
```

Sources: [scripts/train/train.js:90-147]()

## Training Execution Process

The training process follows a systematic approach that handles multiple models and languages:

### Language Iteration

The system processes all supported languages defined by `LangHelper.getShortCodes()`. For each language, it:

1. Adds the language to each NLP container using `addLanguage(lang)`
2. Trains global resolvers with `trainGlobalResolvers(lang, globalResolversNlp)`
3. Trains skills resolvers with `trainSkillsResolvers(lang, skillsResolversNlp)`
4. Trains global entities with `trainGlobalEntities(lang, mainNlp)`
5. Trains skills actions with `trainSkillsActions(lang, mainNlp)`

### Model Training and Persistence

After all training data is loaded, each model is trained and saved:

| Training Phase | Method Call | Success Message | Error Handling |
|---------------|-------------|-----------------|----------------|
| Global Resolvers | `globalResolversNlp.train()` | "Global resolvers NLP model saved in {path}" | Logs failure and rejects |
| Skills Resolvers | `skillsResolversNlp.train()` | "Skills resolvers NLP model saved in {path}" | Logs failure and rejects |
| Main NLP | `mainNlp.train()` | "Main NLP model saved in {path}" | Logs failure and rejects |
| LLM Classifier | `trainLLMActionsClassifier()` | "LLM actions classifier trained" | Logs failure and rejects |

### Error Handling

Each training phase includes comprehensive error handling with `LogHelper.error()` logging and promise rejection to ensure training failures are properly reported.

Sources: [scripts/train/train.js:90-152]()

## Training Command

The training system is executed via npm script:

```bash
npm run train [en or fr]
```

The script accepts an optional language parameter, though the implementation processes all supported languages regardless of the parameter.

Sources: [scripts/train/train.js:25-26]()

## Integration with Leon's NLU Pipeline

The trained models integrate directly with Leon's Brain orchestrator and NLU processing system. The model files are referenced by constants:

- `MAIN_NLP_MODEL_PATH` - Used by the main NLU pipeline for action classification
- `GLOBAL_RESOLVERS_NLP_MODEL_PATH` - Used for cross-domain entity resolution
- `SKILLS_RESOLVERS_NLP_MODEL_PATH` - Used for skill-specific entity resolution

These models are loaded during Leon's initialization and used by the Brain component for processing user utterances and determining appropriate skill actions.

Sources: [scripts/train/train.js:7-10]()

---

# Page: Development & Operations

# Development & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/release/pre-release-binaries.js](scripts/release/pre-release-binaries.js)
- [scripts/setup/setup-dotenv.js](scripts/setup/setup-dotenv.js)
- [server/src/helpers/log-helper.ts](server/src/helpers/log-helper.ts)
- [server/src/helpers/system-helper.ts](server/src/helpers/system-helper.ts)
- [server/src/telemetry.ts](server/src/telemetry.ts)

</details>



This document provides comprehensive information for developers and operators working with the Leon AI project. It covers the development workflow, testing methodologies, build processes, deployment strategies, and operational monitoring. For information about installing Leon for use, see [Setup & Configuration](#6).

## Development Environment Setup

Leon provides multiple options for setting up a development environment, allowing developers to choose the most convenient approach for their workflow.

### Prerequisites

Before starting development, ensure you have the following requirements:

- Node.js >= 22.13.1
- npm >= 10.9.2
- Supported operating systems: Linux, macOS, and Windows

### Development Environment Options

#### Method 1: Single-Click with Gitpod

Gitpod provides an automated environment setup with a single click:

[![Open in Gitpod](https://gitpod.io/button/open-in-gitpod.svg)](https://gitpod.io/#https://github.com/leon-ai/leon)

#### Method 2: Local Development Setup

```bash
# Clone the repository
git clone https://github.com/leon-ai/leon.git leon

# Go to the project root
cd leon

# Install dependencies
npm install

# Check the setup went well
npm run check

# Run the development server
npm run dev:server

# Run the development web app
npm run dev:app
```

### Environment Configuration

Leon uses environment variables for configuration management. The setup process creates a `.env` file from the sample template:

```bash
# Environment file creation handled by setup scripts
npm run setup:dotenv
```

The `SetupDotenv` process automatically handles environment file creation and provides options for overwriting existing configurations.

Sources: [README.md:142-155](), [.github/CONTRIBUTING.md:58-78](), [scripts/setup/setup-dotenv.js:10-40]()

### Python Environment Setup

Contributing to the Python Bridge or TCP Server components requires a specific Python environment:

```bash
# Install Python 3.11.9 with Pyenv (recommended)
pyenv install 3.11.9 --force
pyenv global 3.11.9

# Install specific Pipenv version
pip install pipenv==2024.0.1

# Set up the Python bridge environment
npm run setup:python-bridge

# Set up the TCP server environment
npm run setup:tcp-server
```

Sources: [.github/CONTRIBUTING.md:152-186]()

## Development Workflow

### Complete Development and Operations Pipeline

```mermaid
flowchart TD
    subgraph "Development Phase"
        Setup["setup-dotenv"] --> Install["npm install"]
        Install --> Check["SystemHelper.getInformation()"]
        Check --> DevServer["npm run dev:server"]
        DevServer --> DevApp["npm run dev:app"]
        DevApp --> Code["Write code"]
    end
    
    subgraph "Quality Assurance"
        Code --> Lint["npm run lint"]
        Lint --> TestJSON["JSON schema validation"]
        TestJSON --> TestUnit["Unit tests"]
        TestUnit --> TestE2E["E2E tests"]
    end
    
    subgraph "Build & Release"
        TestE2E --> BuildTargets["nodejs-bridge, python-bridge, tcp-server"]
        BuildTargets --> PreRelease["pre-release-binaries.js"]
        PreRelease --> GitHubWorkflow["GitHub Actions workflow"]
    end
    
    subgraph "Operations & Monitoring"
        GitHubWorkflow --> Deploy["Deployment"]
        Deploy --> TelemetryStart["Telemetry.start()"]
        TelemetryStart --> Heartbeat["Telemetry.heartbeat()"]
        Heartbeat --> ErrorTracking["LogHelper.error()"]
        ErrorTracking --> SystemMonitoring["SystemHelper monitoring"]
    end
```

### Git Workflow Standards

- Development should not target the `master` branch directly
- The `master` branch contains the latest stable release
- Pull requests should be discussed via issues or other communication channels
- Follow commit message conventions for automated changelog generation

Sources: [.github/CONTRIBUTING.md:30-32](), [.github/CONTRIBUTING.md:23-29](), [scripts/setup/setup-dotenv.js:14-40](), [server/src/helpers/system-helper.ts:49-77]()

## Coding Standards and Commit Conventions

### Coding Standards

Leon uses ESLint for enforcing coding standards. You can check your code against these standards by running:

```bash
npm run lint
```

The linting configuration is defined in `.eslintrc.json`.

Sources: [.github/CONTRIBUTING.md:33-38]()

### Commit Message Conventions

Leon follows a specific commit message format adapted from the AngularJS Git Commit Guidelines:

```
<type>(<scope>): <subject>
```

#### Types

| Type | Description |
|------|-------------|
| BREAKING | Changes including breaking changes |
| build | New build version |
| chore | Changes to build process or auxiliary tools |
| ci | Changes related to continuous integration |
| docs | Documentation-only changes |
| feat | A new feature |
| fix | A bug fix |
| perf | A code change that improves performance |
| refactor | A code change that neither fixes a bug nor adds a feature |
| style | Formatting changes |
| test | Adding or correcting tests |

#### Scopes

Scopes define high-level components of Leon:

- bridge/python
- bridge/nodejs
- hotword
- scripts
- server
- tcp server
- web app
- skill/skill_name

#### Examples

```
feat(server): awesome new server feature
docs(skill/leon): fix spelling
chore: split training script into awesome blocks
```

Sources: [.github/CONTRIBUTING.md:84-126](), [scripts/commit-msg.js:11-36]()

## Testing & Validation

Leon implements a comprehensive testing strategy to ensure code quality and system reliability. For detailed information about testing methodologies and validation processes, see [Testing & Validation](#7.2).

### Testing Overview

```bash
# Run all tests
npm test

# Run specific test suites
npm run test:json        # JSON schema validation
npm run test:unit        # Unit tests
npm run test:e2e         # End-to-end tests
npm run test:over-http   # HTTP API tests
```

Sources: [test/unit/unit.jest.json:1-26](), [test/e2e/nlp-modules.spec.js:1-90](), [test/json/json.jest.json:1-10]()

## Building & Releasing

Leon uses a sophisticated build system to create binaries for multiple platforms and components. For comprehensive information about the build process and release management, see [Building & Releasing](#7.3).

### Build Targets and Components

```mermaid
flowchart TD
    subgraph "Build System"
        BuildTargets["BUILD_TARGETS Map"] --> NodeJSBridge["nodejs-bridge"]
        BuildTargets --> PythonBridge["python-bridge"]
        BuildTargets --> TCPServer["tcp-server"]
    end
    
    subgraph "Version Management"
        NodeJSBridge --> NodeVersion["NODEJS_BRIDGE_SRC_PATH/version.ts"]
        PythonBridge --> PythonVersion["PYTHON_BRIDGE_SRC_PATH/version.py"]
        TCPServer --> TCPVersion["PYTHON_TCP_SERVER_SRC_PATH/version.py"]
    end
    
    subgraph "Release Process"
        NodeVersion --> GitHubWorkflow["GitHub Actions Workflows"]
        PythonVersion --> GitHubWorkflow
        TCPVersion --> GitHubWorkflow
        GitHubWorkflow --> PreRelease["pre-release-nodejs-bridge.yml"]
        GitHubWorkflow --> PreReleasePython["pre-release-python-bridge.yml"]
        GitHubWorkflow --> PreReleaseTCP["pre-release-tcp-server.yml"]
    end
```

### Build Process Overview

The build system manages three primary components:

| Component | Workflow File | Version File |
|-----------|---------------|--------------|
| Node.js Bridge | `pre-release-nodejs-bridge.yml` | `bridges/nodejs/src/version.ts` |
| Python Bridge | `pre-release-python-bridge.yml` | `bridges/python/src/version.py` |
| TCP Server | `pre-release-tcp-server.yml` | `tcp_server/src/version.py` |

```bash
# Build specific components
npm run build:python-bridge
npm run build:tcp-server
npm run build
```

### Pre-Release Process

The `pre-release-binaries.js` script orchestrates the release workflow:

1. Prompts for version bump confirmation
2. Triggers appropriate GitHub workflow
3. Manages multi-platform binary generation
4. Coordinates pre-release distribution

Sources: [scripts/release/pre-release-binaries.js:20-85]()

## Configuration Management

Leon uses comprehensive configuration schemas to ensure system reliability and validate all configuration files. For detailed information about schema definitions and validation processes, see [Configuration Schemas](#7.1).

### Configuration Validation

```bash
# Validate all JSON configuration files
npm run test:json
```

The configuration system validates:
- Environment configuration files
- Skill definitions and metadata
- Language expressions and entities
- Answer templates and responses
- System settings and parameters

Sources: [test/json/json.jest.json:1-10]()

## Deployment & Operations

### System Requirements and Platform Support

Leon's `SystemHelper` class provides comprehensive platform detection and hardware monitoring capabilities:

```typescript
// Platform detection and system information
SystemHelper.getInformation()
SystemHelper.getBinariesFolderName()
SystemHelper.getNumberOfCPUCores()
SystemHelper.getTotalRAM()
SystemHelper.getFreeRAM()
```

### Supported Platforms

| Platform | Architecture | Binary Folder Name |
|----------|-------------|-------------------|
| Linux | x86_64 | `linux-x86_64` |
| Linux | ARM64 | `linux-aarch64` |
| macOS | Intel | `macosx-x86_64` |
| macOS | Apple Silicon | `macosx-arm64` |
| Windows | x64 | `win-amd64` |

### Hardware Monitoring

The system provides real-time hardware monitoring for operational oversight:

```typescript
// Memory monitoring
SystemHelper.getTotalRAM()     // Total system RAM in GB
SystemHelper.getFreeRAM()      // Available RAM in GB
SystemHelper.getUsedVRAM()     // Used GPU memory in GB
SystemHelper.getTotalVRAM()    // Total GPU memory in GB

// GPU detection and capabilities
SystemHelper.hasGPU()                    // GPU availability
SystemHelper.getGPUDeviceNames()         // GPU device enumeration
SystemHelper.getGraphicsComputeAPI()     // Graphics API (CUDA, Metal, Vulkan)
```

Sources: [server/src/helpers/system-helper.ts:49-288]()

## Issue Reporting

When reporting bugs or issues, please use the provided issue templates and include:

- Leon version
- OS or browser version
- Node.js version
- Output of `leon check` or `npm run check`
- Details about the expected and actual behavior
- Steps to reproduce the issue

Sources: [.github/ISSUE_TEMPLATE/BUG.md:1-27]()

---

# Page: Configuration Schemas

# Configuration Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/pre-check.ts](server/src/pre-check.ts)
- [server/src/schemas/global-data-schemas.ts](server/src/schemas/global-data-schemas.ts)
- [server/src/schemas/skill-schemas.ts](server/src/schemas/skill-schemas.ts)
- [server/src/schemas/voice-config-schemas.ts](server/src/schemas/voice-config-schemas.ts)
- [skills/utilities/speed_test/skill.json](skills/utilities/speed_test/skill.json)

</details>



## Purpose and Scope

Leon's configuration schema system provides comprehensive JSON schema definitions and validation for all configuration files across the codebase. This system ensures data integrity, prevents runtime errors from malformed configurations, and provides clear structural contracts for skill developers and system administrators.

This page covers the schema definition system, validation processes, and schema types. For information about the actual installation and setup processes that use these schemas, see [Installation Process](#6.1). For details about skill development that relies on these schemas, see [Skill Architecture](#3.1).

## Schema System Overview

Leon uses TypeBox with AJV for runtime JSON schema validation across multiple configuration domains. The system validates all configuration files during startup through a pre-flight check process, ensuring system integrity before Leon begins operation.

```mermaid
graph TB
    subgraph "Schema Definitions"
        SkillSchemas["skill-schemas.ts<br/>Skill & Domain validation"]
        GlobalSchemas["global-data-schemas.ts<br/>Entities, Resolvers, Answers"]
        VoiceSchemas["voice-config-schemas.ts<br/>Voice provider configs"]
    end
    
    subgraph "Configuration Files"
        SkillJSON["skill.json<br/>Skill metadata"]
        SkillConfig["config/*.json<br/>Skill configurations"]
        DomainJSON["domain.json<br/>Domain metadata"]
        GlobalData["Global Data<br/>entities, resolvers, answers"]
        VoiceConfig["Voice Configs<br/>provider credentials"]
    end
    
    subgraph "Validation System"
        PreCheck["pre-check.ts<br/>Startup validation"]
        AJV["AJV Validator<br/>Runtime schema checking"]
        TypeBox["TypeBox<br/>Schema definition library"]
    end
    
    SkillSchemas --> PreCheck
    GlobalSchemas --> PreCheck
    VoiceSchemas --> PreCheck
    
    PreCheck --> AJV
    AJV --> TypeBox
    
    PreCheck --> SkillJSON
    PreCheck --> SkillConfig
    PreCheck --> DomainJSON
    PreCheck --> GlobalData
    PreCheck --> VoiceConfig
    
    style PreCheck fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style TypeBox fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

**Sources:** [server/src/schemas/skill-schemas.ts:1-331](), [server/src/pre-check.ts:1-274](), [server/src/schemas/global-data-schemas.ts:1-56](), [server/src/schemas/voice-config-schemas.ts:1-47]()

## Schema Types and Structure

The schema system defines validation rules for four primary configuration domains:

| Schema Domain | Files Validated | Key Purpose |
|---------------|----------------|-------------|
| **Skill Schemas** | `skill.json`, `config/*.json`, `domain.json` | Skill metadata, actions, entities, and domain structure |
| **Global Data Schemas** | `entities/*.json`, `resolvers/*.json`, `answers.json` | Shared language processing data |
| **Voice Config Schemas** | `amazon.json`, `google-cloud.json`, `watson-*.json` | Voice provider authentication |
| **System Schemas** | Various system configuration files | Core system settings and parameters |

### Schema Hierarchy

```mermaid
graph TD
    subgraph "Skill Domain Schemas"
        DomainSchema["domainSchemaObject<br/>Domain metadata validation"]
        SkillSchema["skillSchemaObject<br/>Skill metadata validation"]
        SkillConfigSchema["skillConfigSchemaObject<br/>Action & entity validation"]
    end
    
    subgraph "Global Data Schemas"
        GlobalEntitySchema["globalEntitySchemaObject<br/>Entity definition validation"]
        GlobalResolverSchema["globalResolverSchemaObject<br/>Resolver intent validation"]
        GlobalAnswersSchema["globalAnswersSchemaObject<br/>Answer template validation"]
    end
    
    subgraph "Voice Provider Schemas"
        AmazonSchema["amazonVoiceConfiguration<br/>AWS credentials"]
        GoogleSchema["googleCloudVoiceConfiguration<br/>GCP service account"]
        WatsonSchema["watsonVoiceConfiguration<br/>IBM Watson credentials"]
    end
    
    subgraph "Complex Types"
        SkillActionTypes["skillActionTypes<br/>logic | dialog"]
        SkillDataTypes["skillDataTypes<br/>skill_resolver | global_resolver | entity | utterance"]
        EntityTypes["skillCustomEntityTypes<br/>enum | regex | trim | llm"]
    end
    
    SkillConfigSchema --> SkillActionTypes
    SkillConfigSchema --> SkillDataTypes
    SkillConfigSchema --> EntityTypes
    
    style SkillConfigSchema fill:#e8f5e8,stroke:#2e7d32,stroke-width:3px
    style EntityTypes fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Sources:** [server/src/schemas/skill-schemas.ts:7-26](), [server/src/schemas/skill-schemas.ts:129-311](), [server/src/schemas/global-data-schemas.ts:4-51](), [server/src/schemas/voice-config-schemas.ts:4-32]()

## Validation Process Flow

The validation system operates through a comprehensive pre-flight check that runs during Leon's startup sequence, ensuring all configuration files conform to their respective schemas before system initialization.

### Validation Execution Flow

```mermaid
sequenceDiagram
    participant Startup as "Leon Startup"
    participant PreCheck as "pre-check.ts"
    participant ValidateSchema as "validateSchema()"
    participant AJV as "AJV Compiler"
    participant FileSystem as "Configuration Files"
    
    Startup->>PreCheck: "Initialize pre-flight checks"
    
    PreCheck->>PreCheck: "Check system requirements"
    
    loop "For each schema domain"
        PreCheck->>FileSystem: "Read configuration files"
        PreCheck->>ValidateSchema: "validate(schemaName, schema, content)"
        ValidateSchema->>AJV: "compile(schema)"
        AJV-->>ValidateSchema: "validator function"
        ValidateSchema->>ValidateSchema: "Check $schema key validity"
        ValidateSchema->>AJV: "validate(content)"
        
        alt "Validation Success"
            AJV-->>ValidateSchema: "true"
            ValidateSchema-->>PreCheck: "continue"
        else "Validation Failure"
            AJV-->>ValidateSchema: "false + errors"
            ValidateSchema->>ValidateSchema: "AggregateAjvError"
            ValidateSchema-->>PreCheck: "LogHelper.error + process.exit(1)"
        end
    end
    
    PreCheck-->>Startup: "All schemas valid"
```

**Sources:** [server/src/pre-check.ts:44-69](), [server/src/pre-check.ts:91-274]()

## Schema Component Details

### Skill Configuration Schema Structure

The `skillConfigSchemaObject` defines the most complex validation rules, supporting Leon's modular skill architecture:

#### Core Skill Configuration Elements

| Element | Type | Purpose |
|---------|------|---------|
| `actions` | `Type.Record<string, ActionObject>` | Skill action definitions with type, slots, entities |
| `variables` | `Type.Optional<Type.Record<string, string>>` | Environment-specific configuration values |
| `entities` | `Type.Optional<Type.Record<string, string>>` | Custom entity definitions |
| `resolvers` | `Type.Optional<Type.Record<string, ResolverObject>>` | Utterance-to-value conversion rules |
| `answers` | `Type.Optional<Type.Record<string, AnswerArray>>` | Response template collections |

#### Skill Action Configuration

Actions represent the core executable units within skills, with comprehensive validation for their configuration:

```mermaid
graph LR
    subgraph "Skill Action Schema"
        ActionType["type: 'logic' | 'dialog'<br/>Execution strategy"]
        Loop["loop.expected_item<br/>Continuous execution config"]
        HttpAPI["http_api.entities<br/>REST endpoint mapping"]
        Utterances["utterance_samples<br/>NLU training data"]
        Slots["slots[]<br/>Information gathering"]
        Entities["entities[]<br/>Custom entity definitions"]
        Answers["answers[]<br/>Response templates"]
        NextAction["next_action<br/>Action chaining"]
    end
    
    ActionType --> Loop
    ActionType --> HttpAPI
    ActionType --> Utterances
    ActionType --> Slots
    ActionType --> Entities
    ActionType --> Answers
    ActionType --> NextAction
    
    style ActionType fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style Slots fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style Entities fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

**Sources:** [server/src/schemas/skill-schemas.ts:174-311](), [server/src/schemas/skill-schemas.ts:177-287]()

### Custom Entity Types

Leon supports four distinct custom entity types for flexible data extraction:

#### Entity Type Definitions

| Entity Type | Schema Object | Use Case |
|-------------|---------------|----------|
| **Enum** | `skillCustomEnumEntityType` | Predefined vocabulary with synonyms |
| **Regex** | `skillCustomRegexEntityType` | Pattern-based text matching |
| **Trim** | `skillCustomTrimEntityType` | Conditional text extraction |
| **LLM** | `skillCustomLLMEntityType` | AI-powered entity recognition |

#### Trim Entity Condition Types

The trim entity type supports sophisticated text extraction through conditional parsing:

```mermaid
graph TD
    subgraph "Trim Entity Conditions"
        Between["'between'<br/>Extract text between two patterns"]
        After["'after'<br/>Extract text after pattern"]
        AfterFirst["'after_first'<br/>Extract after first occurrence"]
        AfterLast["'after_last'<br/>Extract after last occurrence"]
        Before["'before'<br/>Extract text before pattern"]
        BeforeFirst["'before_first'<br/>Extract before first occurrence"]
        BeforeLast["'before_last'<br/>Extract before last occurrence"]
    end
    
    TrimCondition["Trim Condition Type"] --> Between
    TrimCondition --> After
    TrimCondition --> AfterFirst
    TrimCondition --> AfterLast
    TrimCondition --> Before
    TrimCondition --> BeforeFirst
    TrimCondition --> BeforeLast
    
    style TrimCondition fill:#e1f5fe,stroke:#01579b,stroke-width:3px
```

**Sources:** [server/src/schemas/skill-schemas.ts:64-103](), [server/src/schemas/skill-schemas.ts:74-82]()

### Global Data Schema Components

Global data schemas provide shared language processing resources across all skills:

#### Global Entity Structure

```mermaid
graph TB
    subgraph "Global Entity Schema"
        Options["options: Record<string, EntityOption><br/>Entity value definitions"]
        EntityOption["EntityOption<br/>synonyms + optional data"]
        Synonyms["synonyms: string[]<br/>Alternative expressions"]
        Data["data?: Record<string, string[]><br/>Associated metadata"]
    end
    
    Options --> EntityOption
    EntityOption --> Synonyms
    EntityOption --> Data
    
    style Options fill:#e8f5e8,stroke:#2e7d32,stroke-width:3px
    style EntityOption fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Sources:** [server/src/schemas/global-data-schemas.ts:4-25]()

## Schema Validation Error Handling

The validation system provides detailed error reporting through the `AggregateAjvError` system, offering precise feedback for configuration issues:

### Error Processing Flow

```mermaid
graph LR
    subgraph "Error Handling Process"
        ValidationFail["Validation Failure<br/>AJV returns false"]
        SchemaKeyCheck["$schema Key Validation<br/>Verify schema reference"]
        ErrorAggregation["AggregateAjvError<br/>Collect validation errors"]
        ErrorLogging["LogHelper.error<br/>Output detailed messages"]
        ProcessExit["process.exit(1)<br/>Halt startup"]
    end
    
    ValidationFail --> SchemaKeyCheck
    SchemaKeyCheck --> ErrorAggregation
    ErrorAggregation --> ErrorLogging
    ErrorLogging --> ProcessExit
    
    style ValidationFail fill:#ffebee,stroke:#c62828,stroke-width:3px
    style ProcessExit fill:#ffebee,stroke:#c62828,stroke-width:2px
```

**Sources:** [server/src/pre-check.ts:56-69](), [server/src/pre-check.ts:4]()

The schema system ensures Leon maintains configuration integrity across its complex modular architecture, providing clear contracts for skill developers while preventing runtime failures from malformed configuration data.

---

# Page: Testing & Validation

# Testing & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/json/punctuation.spec.js](test/json/punctuation.spec.js)

</details>



This document covers Leon's comprehensive testing and validation framework, including JSON configuration validation, content quality checks, and automated testing processes. The testing system ensures data integrity, configuration correctness, and system reliability across all components.

For information about configuration schemas and structure definitions, see [Configuration Schemas](#7.1). For build processes and CI/CD workflows, see [Building & Releasing](#7.3).

## Test Framework Overview

Leon implements a multi-layered testing approach that validates both code functionality and configuration data integrity. The testing system is built primarily using Jest and covers JSON schema validation, content formatting rules, and system integration testing.

```mermaid
graph TB
    subgraph "Testing Pipeline"
        TestRunner["Test Runner<br/>Jest Framework"]
        JSONValidation["JSON Validation<br/>Configuration Tests"]
        ContentValidation["Content Validation<br/>Punctuation & Format Tests"]
        UnitTests["Unit Tests<br/>Component Testing"]
        IntegrationTests["Integration Tests<br/>System Testing"]
    end
    
    subgraph "Validation Targets"
        SkillConfigs["Skill Configurations<br/>packages/*/data/"]
        AnswerFiles["Answer Files<br/>answers/*.json"]
        EntityFiles["Entity Files<br/>entities/*.json"]
        GlobalData["Global Data<br/>global-data/"]
    end
    
    subgraph "Quality Checks"
        PunctuationCheck["Punctuation Validation<br/>Answer String Format"]
        SchemaValidation["Schema Validation<br/>JSON Structure"]
        ContentRules["Content Rules<br/>Formatting Standards"]
    end
    
    TestRunner --> JSONValidation
    TestRunner --> ContentValidation
    TestRunner --> UnitTests
    TestRunner --> IntegrationTests
    
    JSONValidation --> SkillConfigs
    JSONValidation --> AnswerFiles
    JSONValidation --> EntityFiles
    JSONValidation --> GlobalData
    
    ContentValidation --> PunctuationCheck
    JSONValidation --> SchemaValidation
    ContentValidation --> ContentRules
```

**Sources:** [test/json/punctuation.spec.js:1-52]()

## JSON Configuration Validation

The testing framework includes comprehensive validation for all JSON configuration files within the Leon ecosystem. This ensures that skill configurations, answer templates, and entity definitions maintain proper structure and formatting.

### Punctuation Validation System

Leon enforces strict punctuation rules for all answer strings to maintain consistent user experience. The punctuation validation system automatically scans all answer files and validates that response text follows proper formatting conventions.

```mermaid
graph LR
    subgraph "Punctuation Test Flow"
        ScanPackages["scanPackages()<br/>packages/ directory"]
        FindAnswerFiles["findAnswerFiles()<br/>data/answers/*.json"]
        ParseJSON["parseJSON()<br/>Load answer content"]
        ValidatePunctuation["validatePunctuation()<br/>Check ending punctuation"]
        GenerateTests["generateTests()<br/>Jest test cases"]
    end
    
    subgraph "Validation Rules"
        RequiredPunctuations["Required Punctuations<br/>['.', ';', ':', '?', '!', '>']"]
        StringValidation["String Validation<br/>findPunctuation()"]
        TestGeneration["Test Generation<br/>Individual test cases"]
    end
    
    ScanPackages --> FindAnswerFiles
    FindAnswerFiles --> ParseJSON
    ParseJSON --> ValidatePunctuation
    ValidatePunctuation --> GenerateTests
    
    ValidatePunctuation --> RequiredPunctuations
    ValidatePunctuation --> StringValidation
    GenerateTests --> TestGeneration
```

The punctuation validation process operates through these key functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `findPunctuation()` | Checks if string ends with valid punctuation | [test/json/punctuation.spec.js:7]() |
| `findString()` | Recursively traverses JSON objects to find strings | [test/json/punctuation.spec.js:8-24]() |
| `list()` | Scans directories for answer JSON files | [test/json/punctuation.spec.js:25-46]() |

**Sources:** [test/json/punctuation.spec.js:4-51]()

### Answer File Structure Testing

The testing system validates answer files located in `data/answers` directories across all skill packages. Each answer string must end with one of the approved punctuation marks to ensure consistent conversational flow.

```mermaid
graph TB
    subgraph "Answer File Discovery"
        PackagesDir["packages/<br/>Root packages directory"]
        SkillDirs["Skill Directories<br/>Individual skill packages"]
        DataDirs["data/ Subdirectories<br/>Configuration data"]
        AnswerFiles["answers/*.json<br/>Response template files"]
    end
    
    subgraph "Validation Process"
        FileRead["fs.readFileSync()<br/>Load JSON content"]
        JSONParse["JSON.parse()<br/>Parse configuration"]
        StringExtraction["String Extraction<br/>Extract response text"]
        PunctuationTest["Punctuation Test<br/>Validate ending punctuation"]
    end
    
    PackagesDir --> SkillDirs
    SkillDirs --> DataDirs
    DataDirs --> AnswerFiles
    
    AnswerFiles --> FileRead
    FileRead --> JSONParse
    JSONParse --> StringExtraction
    StringExtraction --> PunctuationTest
```

The validation process specifically targets files matching the pattern `data/answers` and ensures each response string follows the punctuation requirements defined in the `punctuations` array.

**Sources:** [test/json/punctuation.spec.js:34-44]()

## Test Execution Framework

Leon's testing framework is built on Jest and provides automated validation across multiple dimensions of the system. The framework generates individual test cases for each validation rule, ensuring comprehensive coverage of configuration data.

### Dynamic Test Generation

The testing system dynamically generates test cases based on the content found in configuration files. This approach ensures that all answer strings are validated without requiring manual test case creation.

```mermaid
graph LR
    subgraph "Test Generation Flow"
        DiscoverFiles["File Discovery<br/>Recursive directory scan"]
        LoadContent["Content Loading<br/>JSON file parsing"]
        ExtractStrings["String Extraction<br/>Recursive object traversal"]
        CreateTests["Test Creation<br/>Dynamic Jest test generation"]
    end
    
    subgraph "Test Types"
        PunctuationTests["Punctuation Tests<br/>Individual string validation"]
        StructureTests["Structure Tests<br/>JSON format validation"]
        ContentTests["Content Tests<br/>Answer quality checks"]
    end
    
    DiscoverFiles --> LoadContent
    LoadContent --> ExtractStrings
    ExtractStrings --> CreateTests
    
    CreateTests --> PunctuationTests
    CreateTests --> StructureTests
    CreateTests --> ContentTests
```

### Test Case Structure

Each punctuation test follows a consistent pattern that validates individual answer strings:

```javascript
test(`has punctuation at the end of "${s}"`, () => {
  expect(found).toBe(true)
})
```

This structure provides clear test output that identifies specific strings failing validation, making it easy to locate and fix content issues.

**Sources:** [test/json/punctuation.spec.js:19-21]()

## Quality Assurance Integration

The testing and validation framework integrates with Leon's broader quality assurance processes, ensuring that configuration changes maintain system integrity and user experience consistency.

### Configuration File Coverage

The testing system comprehensively covers all configuration files within the `packages` directory structure:

| File Type | Location Pattern | Validation Focus |
|-----------|------------------|------------------|
| Answer Files | `packages/*/data/answers/*.json` | Punctuation and formatting |
| Entity Files | `packages/*/data/entities/*.json` | Structure and content |
| Configuration Files | `packages/*/data/*.json` | Schema compliance |
| Global Data | `global-data/**/*.json` | Cross-skill consistency |

### Continuous Validation

The testing framework supports continuous validation through automated test execution, ensuring that configuration changes are immediately validated against established quality standards.

**Sources:** [test/json/punctuation.spec.js:5-6](), [test/json/punctuation.spec.js:35-36]()

---

# Page: Building & Releasing

# Building & Releasing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridges/python/src/Pipfile](bridges/python/src/Pipfile)
- [bridges/python/src/setup.py](bridges/python/src/setup.py)
- [bridges/python/src/version.py](bridges/python/src/version.py)
- [scripts/release/pre-release-binaries.js](scripts/release/pre-release-binaries.js)
- [scripts/setup/setup-dotenv.js](scripts/setup/setup-dotenv.js)
- [server/src/helpers/log-helper.ts](server/src/helpers/log-helper.ts)
- [tcp_server/src/Pipfile](tcp_server/src/Pipfile)
- [tcp_server/src/setup.py](tcp_server/src/setup.py)
- [tcp_server/src/version.py](tcp_server/src/version.py)

</details>



This page documents the process of building and releasing binaries for Leon AI's key components. It covers how the various components are packaged, built, and released for different platforms. For information about setting up development environments, see [Setup & Configuration](#6) and for details on testing the system, see [Testing Framework](#7.2).

## 1. Overview of Binary Components

Leon AI has several key components that are built and released as standalone binaries:

1. **Python Bridge**: Provides communication between Leon's core and Python-based skills
2. **TCP Server**: Handles voice processing capabilities including speech recognition and synthesis
3. **Node.js Bridge**: Connects Leon's core with Node.js-based skills

Each component has its own build and release process, managed through automated workflows.

Sources: [scripts/release/pre-release-binaries.js:20-33]()

## 2. Build and Release Architecture

The following diagram illustrates how the building and releasing process is structured in Leon:

```mermaid
flowchart TB
    subgraph "Development Environment"
        DevCode["Source Code"]
        VersionUpdate["Version Update"]
        DevEnvSetup["Dev Environment Setup"]
    end

    subgraph "Build Process"
        Trigger["Pre-release Trigger"] --> GHA["GitHub Actions"]
        GHA --> BuildMatrix["Build Matrix<br>(Multi-platform)"]
        BuildMatrix --> BuildPython["Python Bridge Build"]
        BuildMatrix --> BuildTCP["TCP Server Build"]
        BuildMatrix --> BuildNodeJS["Node.js Bridge Build"]
    end

    subgraph "Release Process"
        BuildPython --> BinariesArtifact["Binary Artifacts"]
        BuildTCP --> BinariesArtifact
        BuildNodeJS --> BinariesArtifact
        BinariesArtifact --> DraftRelease["GitHub Draft Release"]
        DraftRelease --> FinalRelease["Final Release"]
    end

    DevCode --> VersionUpdate
    VersionUpdate --> Trigger
    DevEnvSetup --> BuildMatrix
```

The process begins with updating version numbers in the source code, then triggering pre-release workflows that build binaries across multiple platforms. The resulting artifacts are packaged into GitHub draft releases for verification before final publishing.

Sources: [scripts/release/pre-release-binaries.js:1-85](), [.github/workflows/pre-release-python-bridge.yml:1-95](), [.github/workflows/pre-release-tcp-server.yml:1-94]()

## 3. Setting Up Build Environments

Before building any components, the appropriate development environments must be set up. Each component has specific requirements.

### 3.1 Python Environment Setup

Both the Python Bridge and TCP Server require a properly configured Python environment. The setup process is automated through the `setup-python-dev-env.js` script.

```mermaid
flowchart TD
    Start["Initialize Setup"] --> CheckTarget["Check Setup Target<br>(python-bridge or tcp-server)"]
    CheckTarget --> PipenvCheck["Verify Pipenv Installation"]
    PipenvCheck --> CheckVenv["Check Virtual Environment"]
    
    CheckVenv -->|"Exists but outdated"| DeleteVenv["Delete Existing .venv"]
    CheckVenv -->|"Doesn't exist"| InstallPackages["Install Python Packages"]
    DeleteVenv --> InstallPackages
    
    subgraph "TCP Server Only"
        InstallPackages --> InstallPyTorch["Install PyTorch<br>(With CUDA on non-Mac)"]
        InstallPyTorch --> DownloadNLTK["Download NLTK Data"]
        DownloadNLTK --> InstallSpacy["Install spaCy Models"]
    end
    
    InstallPackages --> End["Setup Complete"]
    InstallSpacy --> End
```

The setup script handles:
- Creating isolated Python environments using Pipenv
- Installing Python dependencies based on Pipfiles
- Setting up platform-specific dependencies (like PyTorch with CUDA support)
- Installing NLP models for spaCy (for the TCP Server)
- Ensuring NLTK data is downloaded (for MeloTTS)

Sources: [scripts/setup/setup-python-dev-env.js:19-411]()

## 4. Building Binaries

The actual building of binaries is handled by GitHub Actions workflows that create platform-specific executables.

### 4.1 Build Matrix

Leon uses a build matrix to create binaries for multiple platforms:

| Component | Platforms |
|-----------|-----------|
| Python Bridge | ubuntu-20.04, macos-12 |
| TCP Server | ubuntu-20.04, macos-12, windows-latest |
| Node.js Bridge | ubuntu-20.04, macos-12, windows-latest |

*Note: Windows support for the Python Bridge is temporarily disabled in current builds.*

Sources: [.github/workflows/pre-release-python-bridge.yml:15-20](), [.github/workflows/pre-release-tcp-server.yml:15-18]()

### 4.2 Building Process

The following diagram illustrates how a component is built for release:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Script as "pre-release-binaries.js"
    participant GH as "GitHub Actions"
    participant Runner as "Runner (OS-specific)"
    
    Dev->>Script: Invoke with target<br>(e.g., python-bridge)
    Script->>Dev: Prompt for version bump confirmation
    Dev->>Script: Confirm version was updated
    Script->>GH: Trigger workflow
    GH->>Runner: Schedule builds on matrix
    
    loop For each platform
        Runner->>Runner: Clone repository
        Runner->>Runner: Setup Python 3.11.9
        Runner->>Runner: Install Pipenv
        Runner->>Runner: Setup Node.js
        Runner->>Runner: Extract version from source
        Runner->>Runner: Install Leon core
        Runner->>Runner: Setup environment
        Runner->>Runner: Build binary
        Runner->>GH: Upload artifact (.zip)
    end
    
    GH->>GH: Collect all artifacts
    GH->>GH: Create draft release
```

The build process uses `cx_Freeze` for Python components to package the applications as standalone executables, bundling all necessary dependencies.

Sources: [scripts/release/pre-release-binaries.js:34-85](), [.github/workflows/pre-release-python-bridge.yml:54-62](), [.github/workflows/pre-release-tcp-server.yml:54-60]()

## 5. Release Management

### 5.1 Version Management

Each component has its own version file:

| Component | Version File |
|-----------|-------------|
| Python Bridge | `bridges/python/src/version.py` |
| TCP Server | `tcp_server/src/version.py` |
| Node.js Bridge | `bridges/nodejs/src/version.ts` |

Before triggering a release, the version must be manually updated in the appropriate file.

Sources: [scripts/release/pre-release-binaries.js:24-32]()

### 5.2 Pre-Release Workflow

The pre-release process follows these steps:

1. Developer updates the version number in the component's version file
2. Developer runs the pre-release script with the target component
3. The script triggers the appropriate GitHub Actions workflow
4. The workflow builds the binaries for all platforms
5. The workflow creates a draft release on GitHub
6. Developer reviews the draft release and publishes it

```mermaid
flowchart LR
    subgraph "Developer Actions"
        UpdateVersion["Update Version"] --> RunScript["Run Pre-release Script"]
        RunScript --> ReviewDraft["Review Draft"]
        ReviewDraft --> Publish["Publish Release"]
    end
    
    subgraph "Automated Process"
        RunScript --> TriggerWorkflow["Trigger GitHub Workflow"]
        TriggerWorkflow --> BuildBinaries["Build Binaries"]
        BuildBinaries --> CreateDraft["Create Draft Release"]
        CreateDraft --> ReviewDraft
    end
```

Sources: [scripts/release/pre-release-binaries.js:44-76](), [.github/workflows/pre-release-python-bridge.yml:64-95](), [.github/workflows/pre-release-tcp-server.yml:63-93]()

## 6. Release Artifacts

The build process produces ZIP archives containing the binaries for each platform. The naming convention for releases follows this pattern:

- Python Bridge: `python-bridge_v{version}`
- TCP Server: `tcp-server_v{version}`
- Node.js Bridge: `nodejs-bridge_v{version}`

These archives contain all necessary files to run the component on the target platform.

Sources: [.github/workflows/pre-release-python-bridge.yml:88-94](), [.github/workflows/pre-release-tcp-server.yml:87-93]()

## 7. Runtime Integration

After being built and released, these binaries must be made available to Leon's core system. The following diagram shows how the components integrate at runtime:

```mermaid
flowchart TB
    subgraph "Leon Core"
        Brain["Brain"]
        NLU["NLU Engine"]
        SkillExecution["Skill Execution"]
    end
    
    subgraph "Python Components"
        PythonBridge["Python Bridge<br>(bridges/python/dist)"]
        TCPServer["TCP Server<br>(tcp_server/dist)"]
    end
    
    subgraph "Node.js Components"
        NodeJSBridge["Node.js Bridge<br>(bridges/nodejs/dist)"]
    end
    
    Brain --> SkillExecution
    SkillExecution --> PythonBridge
    SkillExecution --> NodeJSBridge
    
    Brain --> TCPClient["TCP Client"]
    TCPClient <--> TCPServer
    
    TCPServer --> TTS["Text-to-Speech"]
    TCPServer --> ASR["Automatic Speech Recognition"]
```

The built components are standalone executables that communicate with Leon's core through established protocols.

Sources: [server/src/core/tcp-client.ts:1-155](), [server/src/core/stt/stt.ts:1-152](), [server/src/core/tts/tts.ts:1-192]()

## 8. Platform-Specific Considerations

When building for different platforms, there are several considerations to keep in mind:

### 8.1 macOS Specifics

- On macOS ARM64 (M1/M2), Rust is required for building certain Python packages
- PyTorch is installed without CUDA support on macOS
- The "cold start" of the TCP server can take longer on macOS

### 8.2 Linux Specifics

- PortAudio development libraries (`portaudio19-dev`) are required for the `pyaudio` package
- PyTorch is installed with CUDA support if available

### 8.3 Windows Specifics

- Microsoft C++ Build Tools are required for building certain Python packages
- There may be hash mismatch issues with Pipenv; using version 2024.0.1 is recommended

Sources: [scripts/setup/setup-python-dev-env.js:165-196](), [scripts/setup/setup-python-dev-env.js:303-316]()

## 9. Troubleshooting Common Build Issues

| Issue | Platform | Solution |
|-------|----------|----------|
| PortAudio not found | Linux/macOS | Install `portaudio19-dev` (Linux) or `portaudio` (macOS) |
| Microsoft C++ Build Tools missing | Windows | Install Microsoft C++ Build Tools |
| Hash mismatch with Pipenv | Windows | Use Pipenv version 2024.0.1 |
| Rust compiler not found | macOS ARM64 | Install Rust using the provided script |
| CUDA issues | Linux | Ensure NVIDIA drivers and CUDA Toolkit are properly installed |

Sources: [scripts/setup/setup-python-dev-env.js:303-316](), [scripts/setup/setup-python-dev-env.js:254-286]()

## 10. Conclusion

The building and releasing process for Leon's components is automated through GitHub Actions workflows, which handle the complex task of creating cross-platform binaries. By updating version numbers and triggering the appropriate workflow, developers can reliably build and release new versions of each component with minimal manual intervention.

---

# Page: Telemetry & Monitoring

# Telemetry & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/helpers/system-helper.ts](server/src/helpers/system-helper.ts)
- [server/src/telemetry.ts](server/src/telemetry.ts)

</details>



This document covers Leon's telemetry and monitoring capabilities, including system metrics collection, event tracking, performance monitoring, and operational insights. The telemetry system provides anonymous usage analytics and system health data to help improve Leon's performance and reliability.

For information about configuration schemas and validation, see [Configuration Schemas](#7.1). For details about testing and validation processes, see [Testing & Validation](#7.2).

## Overview

Leon includes an optional telemetry system that collects anonymous usage data and system metrics. The telemetry infrastructure is built around the `Telemetry` class and `SystemHelper` utilities, providing comprehensive monitoring of system performance, user interactions, and operational health.

## Telemetry Architecture

The telemetry system operates as a background service that collects and transmits data to a remote telemetry service. All data collection respects user privacy through anonymization and can be completely disabled.

```mermaid
graph TB
    subgraph "Leon Server"
        Brain["Brain"] --> TelemetryClass["Telemetry Class"]
        SkillExecution["Skill Execution"] --> TelemetryClass
        HTTPServer["HTTP Server"] --> TelemetryClass
        ErrorHandling["Error Handling"] --> TelemetryClass
    end
    
    subgraph "System Monitoring"
        SystemHelper["SystemHelper"] --> TelemetryClass
        OSInfo["OS Information"] --> SystemHelper
        MemoryInfo["Memory Information"] --> SystemHelper
        HardwareInfo["Hardware Information"] --> SystemHelper
        VersionInfo["Version Information"] --> SystemHelper
    end
    
    subgraph "Data Processing"
        TelemetryClass --> DataAnonymization["Data Anonymization"]
        DataAnonymization --> EventFormatting["Event Formatting"]
        EventFormatting --> DataTransmission["Data Transmission"]
    end
    
    subgraph "Remote Service"
        DataTransmission --> TelemetryService["telemetry.getleon.ai"]
        TelemetryService --> Analytics["Analytics Dashboard"]
        TelemetryService --> Insights["Usage Insights"]
    end
    
    subgraph "Event Types"
        PostInstallEvent["PostInstall Event"]
        StartEvent["Start Event"]
        UtteranceEvent["Utterance Event"]
        ErrorEvent["Error Event"]
        HeartbeatEvent["Heartbeat Event"]
        StopEvent["Stop Event"]
    end
    
    TelemetryClass --> PostInstallEvent
    TelemetryClass --> StartEvent
    TelemetryClass --> UtteranceEvent
    TelemetryClass --> ErrorEvent
    TelemetryClass --> HeartbeatEvent
    TelemetryClass --> StopEvent
```

**Sources:** [server/src/telemetry.ts:1-264](), [server/src/helpers/system-helper.ts:1-288]()

## System Information Collection

The `SystemHelper` class provides comprehensive system monitoring capabilities, collecting hardware, software, and performance metrics for telemetry and operational monitoring.

```mermaid
graph TD
    subgraph "SystemHelper Methods"
        GetInformation["getInformation()"] --> OSDetails["OS Details"]
        GetBinariesFolder["getBinariesFolderName()"] --> PlatformInfo["Platform Info"]
        GetCPUCores["getNumberOfCPUCores()"] --> HardwareMetrics["Hardware Metrics"]
        GetRAM["getTotalRAM() / getFreeRAM()"] --> MemoryMetrics["Memory Metrics"]
        GetVersions["getNodeJSVersion() / getNPMVersion()"] --> SoftwareVersions["Software Versions"]
        GetGPUInfo["getGPUDeviceNames() / hasGPU()"] --> GPUMetrics["GPU Metrics"]
        GetVRAM["getUsedVRAM() / getTotalVRAM()"] --> VRAMMetrics["VRAM Metrics"]
        SanitizeUsername["sanitizeUsername()"] --> PrivacyProtection["Privacy Protection"]
    end
    
    subgraph "Collected Data"
        OSDetails --> OSType["OS Type"]
        OSDetails --> OSName["OS Name"]
        OSDetails --> CPUArch["CPU Architecture"]
        OSDetails --> Platform["Platform"]
        
        HardwareMetrics --> CPUCores["CPU Cores"]
        MemoryMetrics --> TotalRAM["Total RAM (GB)"]
        MemoryMetrics --> FreeRAM["Free RAM (GB)"]
        
        GPUMetrics --> GPUDevices["GPU Device Names"]
        GPUMetrics --> HasGPU["Has GPU"]
        GPUMetrics --> ComputeAPI["Graphics Compute API"]
        VRAMMetrics --> UsedVRAM["Used VRAM (GB)"]
        VRAMMetrics --> TotalVRAM["Total VRAM (GB)"]
        
        SoftwareVersions --> NodeVersion["Node.js Version"]
        SoftwareVersions --> NPMVersion["NPM Version"]
    end
    
    subgraph "Binary Platform Detection"
        PlatformInfo --> Linux64["linux-x86_64"]
        PlatformInfo --> LinuxARM["linux-aarch64"]
        PlatformInfo --> MacOS64["macosx-x86_64"]
        PlatformInfo --> MacOSARM["macosx-arm64"]
        PlatformInfo --> Windows64["win-amd64"]
    end
```

**Sources:** [server/src/helpers/system-helper.ts:42-288]()

## Event Types and Data Collection

Leon's telemetry system tracks several types of events throughout the application lifecycle, each providing specific insights into system behavior and performance.

### Event Categories

| Event Type | Trigger | Data Collected | Purpose |
|------------|---------|----------------|---------|
| `PostInstall` | After installation | Instance ID, Gitpod status | Track new installations |
| `Start` | Server startup | System info, versions, environment | Monitor deployment environments |
| `Utterance` | User interaction | NLU results, processing times, skill info | Analyze usage patterns and performance |
| `Error` | Exception occurrence | Sanitized error messages | Track system reliability |
| `Heartbeat` | Periodic intervals | Instance activity | Monitor system health |
| `Stop` | Server shutdown | Instance lifecycle | Track session duration |

**Sources:** [server/src/telemetry.ts:37-40](), [server/src/telemetry.ts:51-263]()

### Utterance Event Data Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Brain as "Brain"
    participant NLU as "NLU Processing"
    participant SkillExecution as "Skill Execution"
    participant TelemetryClass as "Telemetry"
    participant Anonymizer as "anonymizeEntities()"
    participant TelemetryService as "telemetry.getleon.ai"
    
    User->>Brain: "User utterance"
    Brain->>NLU: "Process utterance"
    NLU-->>Brain: "NLUProcessResult"
    Brain->>SkillExecution: "Execute skill action"
    SkillExecution-->>Brain: "Skill result"
    Brain->>TelemetryClass: "utterance(processedData)"
    
    TelemetryClass->>Anonymizer: "anonymizeEntities(utterance, entities)"
    Anonymizer-->>TelemetryClass: "Anonymized utterance"
    
    TelemetryClass->>TelemetryService: "POST /on-utterance"
    Note over TelemetryService: "Data: domain, skill, action, probability,<br/>processing times, anonymized utterance"
```

**Sources:** [server/src/telemetry.ts:134-190](), [server/src/telemetry.ts:254-263]()

## Privacy and Data Anonymization

The telemetry system implements privacy protection measures to ensure user data is anonymized before transmission.

### Anonymization Methods

| Data Type | Method | Implementation |
|-----------|--------|----------------|
| User entities | Entity replacement | `anonymizeEntities()` replaces detected entities with placeholders |
| Usernames | Username sanitization | `SystemHelper.sanitizeUsername()` replaces usernames with `{username}` |
| Utterances | Entity anonymization | Named entities are replaced with `{entityType}` patterns |

### Privacy Controls

- **Telemetry Toggle**: Controlled by `IS_TELEMETRY_ENABLED` constant
- **Development Mode**: Enhanced error logging in development environments
- **Data Minimization**: Only essential metrics are collected
- **No Personal Data**: All personally identifiable information is anonymized

**Sources:** [server/src/telemetry.ts:254-263](), [server/src/helpers/system-helper.ts:157-165]()

## Performance Monitoring

The telemetry system tracks multiple performance metrics to provide insights into system efficiency and user experience.

### Processing Time Metrics

```mermaid
graph LR
    subgraph "Utterance Processing Pipeline"
        UtteranceInput["User Utterance"] --> NLUProcessing["NLU Processing"]
        NLUProcessing --> SkillExecution["Skill Execution"]
        SkillExecution --> ResponseGeneration["Response Generation"]
    end
    
    subgraph "Timing Metrics"
        NLUTime["nluProcessingTime"] --> NLUProcessing
        ProcessingTime["processingTime"] --> UtteranceInput
        ExecutionTime["executionTime"] --> SkillExecution
        TotalTime["Total Response Time"] --> ResponseGeneration
    end
    
    subgraph "Telemetry Data"
        NLUTime --> TelemetryPayload["Telemetry Payload"]
        ProcessingTime --> TelemetryPayload
        ExecutionTime --> TelemetryPayload
        SkillVersion["triggeredSkillVersion"] --> TelemetryPayload
        SkillBridge["triggeredSkillBridge"] --> TelemetryPayload
        Confidence["probability"] --> TelemetryPayload
    end
```

**Sources:** [server/src/telemetry.ts:162-169]()

### System Resource Monitoring

The system continuously monitors hardware resources and reports them during startup and heartbeat events.

| Metric Category | Collected Data | Update Frequency |
|-----------------|----------------|------------------|
| Memory | Total RAM, Free RAM, Used VRAM, Total VRAM | Startup |
| CPU | Number of cores, Architecture | Startup |
| GPU | Device names, Compute API, GPU availability | Startup |
| Software | Leon version, Bridge versions, Node.js/NPM versions | Startup |
| Environment | OS details, Platform, Production/Development mode | Startup |

**Sources:** [server/src/telemetry.ts:68-94](), [server/src/helpers/system-helper.ts:118-287]()

## Telemetry Configuration

### Environment Variables

The telemetry system behavior is controlled through several environment constants:

- `IS_TELEMETRY_ENABLED`: Master switch for telemetry collection
- `INSTANCE_ID`: Unique identifier for the Leon instance
- `IS_GITPOD`: Gitpod environment detection
- `IS_DEVELOPMENT_ENV`: Development environment flag
- `IS_PRODUCTION_ENV`: Production environment flag

### Service Configuration

```typescript
// Telemetry service configuration
private static readonly serviceURL = 'https://telemetry.getleon.ai'
private static readonly axios = axios.create({
  baseURL: this.serviceURL,
  timeout: 7_000
})
```

**Sources:** [server/src/telemetry.ts:43-49](), [server/src/telemetry.ts:15-26]()

## Error Handling and Resilience

The telemetry system is designed to fail gracefully without impacting core Leon functionality.

### Error Handling Strategy

- **Silent Failures**: Telemetry errors don't affect main application flow
- **Development Warnings**: Detailed error logging in development mode
- **Timeout Protection**: 7-second timeout for telemetry requests
- **Exception Isolation**: Try-catch blocks prevent telemetry failures from crashing Leon

### Monitoring Reliability

```mermaid
graph TD
    subgraph "Error Scenarios"
        NetworkFailure["Network Failure"] --> GracefulFailure["Graceful Failure"]
        ServiceUnavailable["Service Unavailable"] --> GracefulFailure
        InvalidData["Invalid Data"] --> GracefulFailure
        Timeout["Request Timeout"] --> GracefulFailure
    end
    
    subgraph "Failure Handling"
        GracefulFailure --> LogWarning["Log Warning (Dev Mode)"]
        GracefulFailure --> ContinueExecution["Continue Normal Execution"]
        LogWarning --> NoImpact["No Impact on Leon Core"]
        ContinueExecution --> NoImpact
    end
    
    subgraph "Resilience Features"
        AxiosTimeout["7s Timeout"] --> PreventHanging["Prevent Hanging"]
        TryCatchBlocks["Try-Catch Blocks"] --> IsolateFailures["Isolate Failures"]
        ConditionalLogging["Conditional Logging"] --> DevFriendly["Development-Friendly"]
    end
```

**Sources:** [server/src/telemetry.ts:59-62](), [server/src/telemetry.ts:108-115](), [server/src/telemetry.ts:123-130]()