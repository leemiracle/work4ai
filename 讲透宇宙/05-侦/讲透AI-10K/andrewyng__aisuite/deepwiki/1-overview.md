<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/client/test_client.py](tests/client/test_client.py)

</details>



## Purpose and Scope

`aisuite` is a lightweight Python library (with a parallel TypeScript implementation) designed to provide a uniform access layer for Large Language Models (LLMs) and Automatic Speech Recognition (ASR) services. It abstracts the complexities of individual provider SDKs into a unified interface that follows OpenAI’s API conventions, enabling developers to switch between providers like OpenAI, Anthropic, Google, and AWS by simply changing a model string. [README.md:24-45](), [pyproject.toml:1-5]()

Beyond simple completions, `aisuite` includes an **Agents API** for building multi-turn AI agents with state management, tool calling, and tracing capabilities. [README.md:102-105](), [aisuite/client.py:116-118]()

**Key Features:**
- **Unified Chat API**: One interface for 13+ LLM providers. [README.md:43-43]()
- **Unified Audio API**: Consistent ASR interface for OpenAI, Deepgram, and Google. [examples/asr_example.ipynb:8-12]()
- **Automatic Tool Calling**: Converts Python functions to tool schemas and executes them automatically in multi-turn loops. [README.md:107-133]()
- **MCP Support**: Native integration with the Model Context Protocol for external tool access. [README.md:211-215]()
- **Agents Framework**: High-level `Agent` and `Runner` classes for structured agentic workflows. [README.md:137-154]()

Sources: [README.md:1-46](), [pyproject.toml:1-5](), [aisuite/client.py:23-56]()

---

## High-Level Architecture

The architecture of `aisuite` is centered around the `Client` class, which acts as a router. It uses a dynamic `ProviderFactory` to lazily instantiate provider-specific adapters based on the requested model string. [aisuite/client.py:51-78](), [aisuite/provider.py:34-40]()

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Application Space"
        App["User Application"]
    end

    subgraph "aisuite Core [Code Entity Space]"
        Client["Client (aisuite/client.py)"]
        Chat["Chat / Completions"]
        Audio["Audio / Transcriptions"]
        Factory["ProviderFactory (aisuite/provider.py)"]
        Tools["Tools (aisuite/utils/tools.py)"]
    end

    subgraph "Provider Adapters"
        OAI["OpenaiProvider"]
        ANT["AnthropicProvider"]
        AWS["AwsProvider"]
        DG["DeepgramProvider"]
        GCP["GoogleProvider"]
    end

    subgraph "Natural Language Space (External)"
        LLM_API["LLM Provider APIs (OpenAI, Anthropic, etc.)"]
        ASR_API["ASR Provider APIs (Deepgram, Google, etc.)"]
    end

    App -->|"model='openai:gpt-4o'"| Client
    Client --> Chat
    Client --> Audio
    
    Chat -->|"create_provider()"| Factory
    Audio -->|"create_provider()"| Factory
    
    Factory -->|"Dynamic Import"| OAI
    Factory -->|"Dynamic Import"| ANT
    Factory -->|"Dynamic Import"| DG
    
    Chat -->|"Schema Generation"| Tools
    
    OAI --> LLM_API
    ANT --> LLM_API
    DG --> ASR_API
```
Sources: [aisuite/client.py:23-113](), [aisuite/provider.py:34-58](), [aisuite/providers/openai_provider.py:14-38]()

---

## Core Components

### 1. The Client and API Surfaces
The `Client` class is the primary entry point. It manages `provider_configs` and lazily initializes provider instances. [aisuite/client.py:24-53]()
- **`client.chat.completions`**: Handles LLM requests. It supports a `max_turns` parameter which triggers an automatic tool-execution loop. [aisuite/client.py:116-133](), [README.md:128-129]()
- **`client.audio.transcriptions`**: Provides unified ASR access, supporting both standard and streaming transcription. [aisuite/client.py:98-102](), [aisuite/provider.py:74-85]()

### 2. Provider System and Factory
`aisuite` uses a dynamic loading mechanism to keep the core library lightweight. [aisuite/provider.py:34-40]()
- **`ProviderFactory`**: Scans the `aisuite/providers/` directory and loads modules on demand using `importlib`. [aisuite/provider.py:39-58]()
- **`Provider` Base Class**: An abstract base class that all LLM adapters (e.g., `OpenaiProvider`, `AnthropicProvider`) must implement. [aisuite/provider.py:23-31]()
- **Message Converters**: Each provider typically uses a `MessageConverter` (like `OpenAICompliantMessageConverter`) to transform the unified message format into the specific format required by the underlying SDK. [aisuite/providers/openai_provider.py:33-33](), [aisuite/providers/message_converter.py]()

### 3. Tool and MCP Integration
`aisuite` simplifies tool usage by allowing models to call Python code directly. [README.md:103-105]()
- **`Tools` Class**: Introspects Python functions to generate JSON schemas for LLMs and handles the invocation of those functions with validated arguments. [aisuite/utils/tools.py](), [aisuite/client.py:144-171]()
- **`MCPClient`**: Connects to external servers via the Model Context Protocol (stdio or HTTP). It wraps MCP tools so they appear as standard Python callables to the LLM. [aisuite/mcp/client.py](), [aisuite/client.py:184-209]()

Sources: [aisuite/client.py:13-20](), [aisuite/provider.py:1-68](), [aisuite/providers/openai_provider.py:1-38]()

---

## Data Flow: Chat Completion with Tools

The following diagram illustrates the flow from a user request to tool execution and back.

```mermaid
sequenceDiagram
    participant User
    participant Client as "aisuite.Client"
    participant Tools as "aisuite.utils.Tools"
    participant Provider as "aisuite.providers.OpenaiProvider"
    participant LLM as "LLM API (e.g. GPT-4o)"

    User->>Client: chat.completions.create(model="openai:gpt-4o", tools=[my_func], max_turns=2)
    Client->>Tools: Generate Schema for my_func
    Tools-->>Client: JSON Tool Schema
    Client->>Provider: chat_completions_create(messages, tools)
    Provider->>LLM: POST /v1/chat/completions
    LLM-->>Provider: Response (tool_call: my_func)
    Provider-->>Client: Message(tool_calls=[...])
    
    Note over Client: max_turns > 0 detected
    
    Client->>Tools: call(tool_call)
    Tools->>Tools: Execute my_func(**args)
    Tools-->>Client: Tool Result Content
    
    Client->>Provider: chat_completions_create(messages + tool_result)
    Provider->>LLM: POST /v1/chat/completions
    LLM-->>Provider: Final Answer
    Provider-->>Client: Final Message
    Client-->>User: Final Response
```
Sources: [aisuite/client.py:293-356](), [aisuite/providers/openai_provider.py:39-51](), [README.md:107-133]()

---

## Supported Providers and Extras

`aisuite` uses Poetry extras to manage provider-specific dependencies, ensuring users only install what they need. [pyproject.toml:34-52]()

| Provider Category | Key Providers | Install Extra |
| :--- | :--- | :--- |
| **LLM** | OpenAI, Anthropic, Google Vertex, AWS Bedrock, Mistral, Groq, Cerebras | `pip install 'aisuite[all]'` |
| **ASR** | OpenAI (Whisper), Deepgram, Google Speech | `pip install 'aisuite[deepgram,google]'` |
| **Local** | Ollama, LM Studio | `pip install 'aisuite[openai]'` |
| **Infrastructure** | MCP (Model Context Protocol), Postgres (State Store) | `pip install 'aisuite[mcp,postgres]'` |

Sources: [pyproject.toml:34-52](), [README.md:53-59]()

---

