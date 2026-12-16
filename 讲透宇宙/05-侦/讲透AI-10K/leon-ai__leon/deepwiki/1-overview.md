<!-- source: DeepWiki mcp.deepwiki.com · repo leon-ai/leon · page 1 Overview · fetched 2026-11-19 -->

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

