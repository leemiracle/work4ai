<!-- source: DeepWiki mcp.deepwiki.com · repo GaiZhenbiao/ChuanhuChatGPT · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [readme/README_en.md](readme/README_en.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_ru.md](readme/README_ru.md)

</details>



This document provides a comprehensive overview of Chuanhu Chat, a web-based interface system for Large Language Models (LLMs). Chuanhu Chat serves as a unified frontend for multiple LLM providers, offering advanced features like knowledge base integration, AI agents, and multi-user support.

For detailed information about specific subsystems, see [Main Application Architecture](#2) for the core application structure, [Model System](#4) for LLM integration details, [Configuration and State Management](#6) for setup and configuration, and [User Interface System](#3) for frontend implementation details.

## System Purpose and Capabilities

Chuanhu Chat is designed to provide a lightweight, feature-rich web interface that abstracts the complexity of working with multiple LLM providers. The system supports both API-based models (OpenAI, Claude, Gemini) and locally deployed models (LLaMA, ChatGLM), while offering advanced capabilities like document-based question answering, web search integration, and autonomous AI agents.

### Core System Architecture

The following diagram illustrates the high-level system architecture and how major components interact:

```mermaid
graph TB
    subgraph "Frontend Layer"
        ChuanhuChatbot["ChuanhuChatbot.py<br/>Main Application"]
        GradioUI["Gradio Interface<br/>Web Components"]
        CustomCSS["Custom CSS/JS<br/>assets/ folder"]
        PWA["PWA Support<br/>Offline capabilities"]
    end
    
    subgraph "Core Processing Layer"
        Utils["modules/utils.py<br/>predict() function"]
        ConfigSystem["modules/config.py<br/>Configuration management"]
        SharedState["modules/shared.py<br/>Global state"]
    end
    
    subgraph "Model Abstraction"
        ModelFactory["modules/models/models.py<br/>get_model()"]
        BaseLLMModel["modules/models/base_model.py<br/>BaseLLMModel class"]
        ModelClients["Model Client Implementations<br/>OpenAI, Claude, Local models"]
    end
    
    subgraph "Advanced Features"
        KnowledgeBase["Knowledge Base<br/>Document indexing"]
        ChuanhuAgent["modules/models/ChuanhuAgent.py<br/>Tool integration"]
        WebSearch["Web search capabilities"]
    end
    
    subgraph "External Systems"
        LLMAPIs["LLM API Providers<br/>OpenAI, Anthropic, Google"]
        LocalModels["Local Model Files<br/>LLaMA, ChatGLM"]
        FileSystem["File Storage<br/>History, configs, documents"]
    end
    
    ChuanhuChatbot --> GradioUI
    ChuanhuChatbot --> Utils
    GradioUI --> CustomCSS
    GradioUI --> PWA
    
    Utils --> ConfigSystem
    Utils --> SharedState
    Utils --> ModelFactory
    
    ModelFactory --> BaseLLMModel
    BaseLLMModel --> ModelClients
    
    Utils --> KnowledgeBase
    Utils --> ChuanhuAgent
    Utils --> WebSearch
    
    ModelClients --> LLMAPIs
    ModelClients --> LocalModels
    ConfigSystem --> FileSystem
    KnowledgeBase --> FileSystem
```

Sources: [README.md:1-200](), [readme/README_en.md:1-196]()

### Key System Components

The system is organized into several key layers, each responsible for specific functionality:

| Component | File Location | Primary Responsibility |
|-----------|---------------|----------------------|
| Main Application | `ChuanhuChatbot.py` | Entry point, Gradio interface setup |
| Utilities Layer | `modules/utils.py` | Request processing, model delegation |
| Model Factory | `modules/models/models.py` | Model instantiation and selection |
| Base Model Interface | `modules/models/base_model.py` | Abstract interface for all LLM clients |
| Configuration System | `modules/config.py` | Settings, API keys, system configuration |
| Shared State | `modules/shared.py` | Global variables and state management |

### Supported Model Types

The system provides unified access to a wide range of LLM providers through its abstraction layer:

```mermaid
graph TB
    subgraph "API-Based Models"
        OpenAI["OpenAI Family<br/>GPT-4, GPT-5, o1"]
        Azure["Azure OpenAI<br/>Enterprise deployment"]
        Claude["Anthropic Claude<br/>Claude 3 Opus/Sonnet"]
        Gemini["Google Gemini<br/>Gemini Pro"]
        Others["Other APIs<br/>MiniMax, XunFei, etc."]
    end
    
    subgraph "Local Models"
        LLaMA["LLaMA Family<br/>llama.cpp integration"]
        ChatGLM["ChatGLM<br/>Chinese LLM"]
        Qwen["Alibaba Qwen<br/>Multilingual"]
        StableLM["Stability AI<br/>StableLM"]
    end
    
    subgraph "Specialized Models"
        DALLE["DALL-E 3<br/>Image generation"]
        Midjourney["Midjourney<br/>Image generation"]
        ChuanhuAgent["ChuanhuAgent<br/>Tool-augmented LLM"]
    end
    
    ModelFactory["get_model() function<br/>modules/models/models.py"] --> OpenAI
    ModelFactory --> Azure
    ModelFactory --> Claude
    ModelFactory --> Gemini
    ModelFactory --> Others
    
    ModelFactory --> LLaMA
    ModelFactory --> ChatGLM
    ModelFactory --> Qwen
    ModelFactory --> StableLM
    
    ModelFactory --> DALLE
    ModelFactory --> Midjourney
    ModelFactory --> ChuanhuAgent
```

Sources: [README.md:67-81](), [readme/README_en.md:63-77]()

## Installation and Quick Start

### System Requirements

Chuanhu Chat requires Python 3.7+ and can be deployed in multiple ways:

- **Standalone Installation**: Direct Python execution
- **Docker Deployment**: Containerized deployment
- **Cloud Deployment**: Hugging Face Spaces, cloud servers
- **PWA Installation**: Progressive Web App for mobile/desktop

### Basic Installation Process

The installation process involves cloning the repository, installing dependencies, and configuring API keys:

```bash
git clone https://github.com/GaiZhenbiao/ChuanhuChatGPT.git
cd ChuanhuChatGPT
pip install -r requirements.txt
```

Configuration requires copying `config_example.json` to `config.json` and filling in API keys and settings. The main application is launched via:

```bash
python ChuanhuChatbot.py
```

This starts the Gradio web server, typically accessible at `http://localhost:7860`.

### Advanced Features Overview

Beyond basic chat functionality, Chuanhu Chat provides several advanced capabilities:

- **Knowledge Base Integration**: Upload documents for context-aware question answering
- **AI Agent System**: Autonomous problem-solving with external tool access
- **Web Search**: Real-time information retrieval and integration
- **Multi-user Support**: User authentication and conversation isolation
- **Fine-tuning**: Custom model training for GPT-3.5
- **Internationalization**: Support for multiple languages and locales

Sources: [README.md:127-151](), [readme/README_en.md:127-148]()

### System Data Flow

The following diagram shows how user requests flow through the system:

```mermaid
sequenceDiagram
    participant User
    participant ChuanhuChatbot as "ChuanhuChatbot.py"
    participant Utils as "modules/utils.py"
    participant ModelFactory as "get_model()"
    participant LLMClient as "LLM Client"
    participant ExternalAPI as "External API/Model"
    
    User->>ChuanhuChatbot: "Submit message"
    ChuanhuChatbot->>Utils: "predict() function call"
    Utils->>ModelFactory: "get_model(model_name, api_key)"
    ModelFactory->>LLMClient: "Instantiate specific client"
    
    Utils->>LLMClient: "get_answer_stream_iter()"
    LLMClient->>ExternalAPI: "API request or local inference"
    ExternalAPI-->>LLMClient: "Response stream"
    LLMClient-->>Utils: "Processed response"
    Utils-->>ChuanhuChatbot: "Update UI components"
    ChuanhuChatbot-->>User: "Display response"
```

Sources: [README.md:82-125](), [readme/README_en.md:78-121]()

This overview establishes the foundation for understanding Chuanhu Chat's architecture and capabilities. The subsequent sections will dive deeper into each component and subsystem.

---

