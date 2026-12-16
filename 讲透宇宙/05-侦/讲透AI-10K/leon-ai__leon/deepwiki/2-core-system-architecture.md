<!-- source: DeepWiki mcp.deepwiki.com · repo leon-ai/leon · page 2 Core System Architecture · fetched 2026-11-19 -->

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

