<!-- source: DeepWiki mcp.deepwiki.com · repo wangrongding/wechat-bot · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [sponsors/server.jpg](sponsors/server.jpg)

</details>



## Purpose and Scope

The wechat-bot is a versatile chat bot system that integrates WeChat messaging capabilities with various AI language models. Built on the foundation of `wechaty` framework and supporting multiple AI services, the system allows for automatic responses to WeChat messages in both private and group conversations.

This document provides a high-level overview of the wechat-bot system architecture, key components, and operational flow. For detailed installation instructions, see [Installation and Setup](#2), and for configuration options, refer to [Configuration](#3).

Sources: [README.md:5-7]()

## System Architecture

The wechat-bot system consists of several key components working together to provide an intelligent chat interface through WeChat. The following diagram illustrates the high-level architecture:

```mermaid
graph TD
    subgraph "External_Services"
        WeChat["WeChat Platform"]
        LLMs["AI Language Models"]
    end
    
    subgraph "WeChat_Bot_System"
        WechatyFramework["wechaty Framework"]
        Core["Core Bot System"]
        MessageHandler["sendMessage.js"]
        AIRouter["serve.js (AI Router)"]
        Config["Environment Configuration"]
        
        subgraph "AI_Service_Implementations"
            OpenAI["ChatGPT/OpenAI"]
            Xunfei["Xunfei"]
            Kimi["Kimi"]
            DeepSeek["DeepSeek"]
            Dify["Dify"]
            Ollama["Ollama"]
            Tongyi["Tongyi Qianwen"]
            Claude["Claude"]
            Other["Other AI Services"]
        end
    end
    
    WeChat <--> WechatyFramework
    WechatyFramework <--> Core
    Core <--> MessageHandler
    MessageHandler <--> AIRouter
    AIRouter <--> AI_Service_Implementations
    AI_Service_Implementations <--> LLMs
    Config --> Core
    Config --> AI_Service_Implementations
```

Sources: [README.md:5-7](), [package.json:30-46]()

## Key Components

### 1. Wechaty Framework

The system uses the `wechaty` library as the foundation for interacting with WeChat. It handles the core messaging capabilities, user authentication, and event management.

### 2. Core Bot System

Manages the overall operation of the bot, including initialization, event handling, and message routing. The core system integrates with the Wechaty framework and coordinates interactions between different components.

### 3. Message Handler

Located in `sendMessage.js`, this component processes incoming messages, applies filtering rules (whitelist, mentions), and orchestrates the generation of responses through AI services.

### 4. AI Service Router

Implemented in `serve.js`, this component dynamically selects the appropriate AI service based on configuration and routes requests accordingly. It provides an abstraction layer between the messaging system and various AI service implementations.

### 5. AI Service Implementations

The system supports integration with multiple AI services:

| Service | Description | Configuration Key |
|---------|-------------|------------------|
| DeepSeek | AI platform with free tier | `DEEPSEEK_FREE_TOKEN` |
| ChatGPT/OpenAI | OpenAI's GPT models | `OPENAI_API_KEY` |
| Tongyi Qianwen | Aliyun's AI service | `TONGYI_API_KEY` |
| Xunfei | iFlytek's AI service | `XUNFEI_*` keys |
| Kimi | Moonshot's AI service | `KIMI_API_KEY` |
| Dify | Configurable AI platform | `DIFY_API_KEY` |
| Ollama | Local AI service | `OLLAMA_URL`, `OLLAMA_MODEL` |
| 302.AI | AI aggregation platform | `_302AI_API_KEY` |
| Claude | Anthropic's AI assistant | `CLAUDE_API_KEY` |

### 6. Configuration System

Uses environment variables loaded from a `.env` file to configure all aspects of the system, including API keys, model selection, and bot behavior settings.

Sources: [README.md:25-125](), [package.json:30-46]()

## Message Flow

The following diagram illustrates how messages flow through the system:

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant WeChat as "WeChat Platform"
    participant Wechaty as "wechaty Framework"
    participant Bot as "Core Bot System"
    participant Handler as "sendMessage.js"
    participant Router as "serve.js"
    participant AI as "AI Service"
    participant LLM as "LLM API"

    User->>WeChat: Send message
    WeChat->>Wechaty: Message event
    Wechaty->>Bot: onMessage event
    Bot->>Handler: Process message
    
    Handler->>Handler: Check whitelist/filters
    alt Message passes filters
        Handler->>Router: getServe(serviceType)
        Router->>AI: Select appropriate service
        AI->>LLM: Send prompt
        LLM->>AI: Return response
        AI->>Handler: Return processed response
        Handler->>Wechaty: Send response
        Wechaty->>WeChat: Send to platform
        WeChat->>User: Deliver response
    else Message fails filters
        Handler->>Bot: Ignore message
    end
```

Sources: [README.md:212-231]()

## AI Service Integration

The system uses a flexible architecture to integrate with multiple AI services through a centralized router:

```mermaid
graph TD
    subgraph "AI_Router"
        getServe["serve.js: getServe()"]
    end
    
    subgraph "AI_Services"
        ChatGPT["OpenAI/ChatGPT"]
        Xunfei["Xunfei"]
        Kimi["Kimi"]
        DeepSeek["DeepSeek"]
        DeepSeekFree["DeepSeek Free"]
        AI302["302AI"]
        Dify["Dify"]
        Ollama["Ollama"]
        Tongyi["Tongyi Qianwen"]
        Claude["Claude"]
    end
    
    getServe -->|"serviceType='ChatGPT'"| ChatGPT
    getServe -->|"serviceType='Xunfei'"| Xunfei
    getServe -->|"serviceType='Kimi'"| Kimi
    getServe -->|"serviceType='deepseek'"| DeepSeek
    getServe -->|"serviceType='deepseek-free'"| DeepSeekFree
    getServe -->|"serviceType='302AI'"| AI302
    getServe -->|"serviceType='dify'"| Dify
    getServe -->|"serviceType='ollama'"| Ollama
    getServe -->|"serviceType='tongyi'"| Tongyi
    getServe -->|"serviceType='claude'"| Claude
```

Sources: [README.md:25-125]()

## Configuration Options

The system uses a `.env` file for configuration, with the following key options:

| Category | Configuration Key | Description |
|----------|------------------|-------------|
| Bot Settings | `BOT_NAME` | Name of the bot (e.g., "@可乐") |
| | `ALIAS_WHITELIST` | Comma-separated list of contact names allowed to trigger the bot |
| | `ROOM_WHITELIST` | Comma-separated list of group chat names allowed to trigger the bot |
| | `AUTO_REPLY_PREFIX` | Optional prefix to trigger automatic replies |
| AI Service | `OPENAI_API_KEY`, etc. | API keys for various AI services |
| | `OPENAI_MODEL`, etc. | Model selection for AI services |
| | `SERVICE_TYPE` | Default AI service to use |

Sources: [README.md:212-231]()

## Technical Requirements

To run the wechat-bot system, you need:

- Node.js >= v18.0 (LTS version recommended)
- API keys for at least one supported AI service
- Internet connection with appropriate proxy settings if accessing restricted APIs
- Optional: Docker for containerized deployment

Sources: [README.md:163-164](), [README.md:291-300]()

## Deployment Options

The system supports two main deployment methods:

1. **Local Deployment**: Run directly on your local machine using Node.js
2. **Docker Deployment**: Run in a Docker container (see [Docker Deployment](#2.1) for details)

For both deployment methods, proper configuration of environment variables is essential.

Sources: [README.md:161-187](), [README.md:291-300]()

## Security Considerations

The system interacts with both WeChat and external AI services, requiring careful consideration of:

- WeChat account security (risk of warnings or bans with certain protocols)
- API key protection for AI services
- Message content privacy and data handling

Users should be aware that recent WeChat updates have increased scrutiny on bots, and appropriate protocols should be used to minimize risks.

Sources: [README.md:23-23](), [README.md:238-244]()

---

