<!-- source: DeepWiki mcp.deepwiki.com · repo leon-ai/leon · page 6 Setup & Configuration · fetched 2026-11-19 -->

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

