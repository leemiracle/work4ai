<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [kirara_ai/ioc/container.py](kirara_ai/ioc/container.py)
- [kirara_ai/llm/format/request.py](kirara_ai/llm/format/request.py)
- [kirara_ai/llm/format/response.py](kirara_ai/llm/format/response.py)
- [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py](kirara_ai/plugins/llm_preset_adapters/claude_adapter.py)
- [pyproject.toml](pyproject.toml)

</details>



Kirara AI is a multi-platform chatbot framework that integrates large language models (LLMs) with instant messaging platforms through a flexible workflow-based automation system [README.md:1-266](). The system provides a unified interface for deploying AI-powered conversational agents across platforms like Telegram, QQ, Discord, and WeChat, while supporting multiple LLM providers including OpenAI, Claude, Gemini, and local models [README.md:1-266](). 

This document provides a high-level summary of the system purpose, capabilities, and architecture. For installation, configuration, and setup, see [Getting Started](#1.1). For system design details, see [Architecture](#1.2). For bootstrap sequences and container initialization using `DependencyContainer` and `ScopedContainer`, see [Application Bootstrap and Dependency Injection](#1.3).

Sources: [README.md:1-266](), [kirara_ai/ioc/container.py:6-141]()

## System Purpose

Kirara AI serves as a comprehensive chatbot framework that abstracts the complexity of integrating multiple chat platforms with various AI models [README.md:1-266](). The system enables users to:

- Deploy conversational AI agents across multiple messaging platforms simultaneously [README.md:82]()
- Configure custom workflows for automated message processing and response generation [README.md:92]()
- Manage AI model providers through a unified adapter architecture [README.md:84]()
- Handle multimedia content including images, audio, and documents via `MediaManager` [README.md:78-89]()
- Maintain conversational context and memory across sessions [README.md:90]()
- Administer the entire system through a web management interface [README.md:93]()

Sources: [README.md:77-95](), [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-154]()

## High-Level Architecture & Code Mapping

The system relies on an Inversion of Control (IoC) container (`DependencyContainer` and `ScopedContainer`) defined in `kirara_ai/ioc/container.py` to manage global and scoped services [kirara_ai/ioc/container.py:6-141](). The following diagram maps high-level system functions to their respective code entities.

Diagram: System Architecture Component Mapping
```mermaid
graph TB
    subgraph "External Interfaces"
        TG["TelegramBot"]
        QQ["QQBot"] 
        HTTP["HttpLegacyServer"]
        WEB["WebUI"]
    end
    
    subgraph "IoC and Bootstrap"
        DC["DependencyContainer"]
        SC["ScopedContainer"]
    end
    
    subgraph "Core Engines"
        WD["WorkflowDispatcher"]
        WE["WorkflowExecutor"]
        MM["MediaManager"]
        MEM["MemoryManager"]
    end
    
    subgraph "Backend Adapters"
        LLMA["LLMBackendAdapter"]
        CA["ClaudeAdapter"]
        OA["OpenAIAdapter"]
    end
    
    TG --> WD
    QQ --> WD
    HTTP --> WD
    WEB --> DC
    
    DC --> SC
    SC --> WD
    SC --> WE
    SC --> MM
    SC --> MEM
    
    WE --> LLMA
    LLMA --> CA
    LLMA --> OA
```
Sources: [kirara_ai/ioc/container.py:6-141](), [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-154]()

## Message Processing Flow

When an incoming message arrives from an instant messaging platform, it is routed through platform-specific adapters, matched against dispatch rules, and executed via the workflow engine [README.md:1-266]().

Diagram: Message Processing Execution Flow
```mermaid
sequenceDiagram
    participant User as "ChatUser"
    participant IM as "IMAdapter"
    participant Dispatcher as "WorkflowDispatcher"
    participant Executor as "WorkflowExecutor"
    participant LLM as "LLMBackendAdapter"
    participant Memory as "MemoryManager"
    
    User->>IM: "SendMessage"
    IM->>Dispatcher: "IMMessage"
    Dispatcher->>Executor: "ExecuteWorkflow"
    Executor->>Memory: "QueryChatHistory"
    Memory-->>Executor: "ContextData"
    Executor->>LLM: "LLMChatRequest"
    LLM-->>Executor: "LLMChatResponse"
    Executor-->>Dispatcher: "WorkflowResults"
    Dispatcher-->>IM: "ResponseIMMessage"
    IM-->>User: "FormattedReply"
```
Sources: [README.md:1-266](), [kirara_ai/llm/format/request.py:11-37]()

## Key Capabilities

### Multi-Platform Support

The system supports major messaging platforms through dedicated adapter implementations [README.md:96-108]():

| Platform | Group Chat | Private Chat | Media Support | Voice Reply |
|----------|------------|--------------|---------------|-------------|
| Telegram | Supported | Supported | Supported | Supported |
| QQ Bot | Supported | Supported | Supported | Unsupported |
| Discord | Refactoring | Refactoring | Refactoring | Refactoring |
| WeChat Enterprise | Supported | Supported | Supported | Supported |
| WeChat Public | Supported | Supported | Supported | Supported |

Sources: [README.md:100-108]()

### LLM Provider Support

The system integrates with multiple AI model providers through the `LLMBackendAdapter` protocol [README.md:84](), [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-154]():
- **OpenAI GPT Models** [README.md:84]()
- **Anthropic Claude** [README.md:84](), [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-154]()
- **Google Gemini** [README.md:84]()
- **Local Models (Ollama)** [README.md:84]()
- **Chinese Providers** (DeepSeek, Qwen, Minimax, Kimi, Doubao) [README.md:84]()

Sources: [README.md:84](), [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-154]()

### Workflow Automation

Workflows are managed via declarative configurations and executed by the workflow engine, supporting conditional routing, variable stores, and block-based processing [README.md:77-95]().

Sources: [README.md:77-95]()

## Core Subsystems Overview

For deep technical dives into specific areas, consult the child pages:
- **[Getting Started](#1.1)** — Installation, data directory layouts, and first run.
- **[Architecture](#1.2)** — High-level system design and subsystem boundaries.
- **[Application Bootstrap and Dependency Injection](#1.3)** — Startup sequence, configuration loading, and IoC containers (`DependencyContainer`, `ScopedContainer`).

Sources: [README.md:1-266](), [kirara_ai/ioc/container.py:6-141]()

---

